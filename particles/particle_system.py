"""
High-performance NumPy-based particle simulation engine for MGE.
Uses Struct-of-Arrays (SoA) layout for fully vectorized updates.
No Python loops in the hot path.

VBO layout per particle (14 float32 values):
  [0:2]  position     (x, y) screen pixels
  [2:6]  color_start  (r, g, b, a)
  [6:10] color_end    (r, g, b, a)
  [10]   size
  [11]   life_frac    (age / lifetime)
  [12]   rotation
  [13]   type         (int as float — reinterpreted in shader)
"""

import math
import struct
import numpy as np
from typing import Optional, Tuple

from particles.emitter_configs import EmitterConfig
from utils.logger import get_logger

logger = get_logger(__name__)

_FLOATS_PER_PARTICLE = 14


class ParticleSystem:
    """
    Manages a fixed-size pool of particles using SoA numpy arrays.
    Supports multiple simultaneous emitters.
    """

    def __init__(self, max_particles: int = 20_000) -> None:
        self.max_particles = max_particles

        # ── SoA particle state ─────────────────────────────────────────────
        self.positions    = np.zeros((max_particles, 2), dtype=np.float32)
        self.velocities   = np.zeros((max_particles, 2), dtype=np.float32)
        self.colors_start = np.zeros((max_particles, 4), dtype=np.float32)
        self.colors_end   = np.zeros((max_particles, 4), dtype=np.float32)
        self.sizes        = np.zeros(max_particles, dtype=np.float32)
        self.lifetimes    = np.zeros(max_particles, dtype=np.float32)
        self.ages         = np.zeros(max_particles, dtype=np.float32)
        self.rotations    = np.zeros(max_particles, dtype=np.float32)
        self.rot_speeds   = np.zeros(max_particles, dtype=np.float32)
        self.drag         = np.ones(max_particles, dtype=np.float32)
        self.types        = np.zeros(max_particles, dtype=np.int32)
        self.active       = np.zeros(max_particles, dtype=bool)
        self.turbulences  = np.zeros(max_particles, dtype=np.float32)

        # Output VBO buffer (reused each frame)
        self._vbo_data    = np.zeros((max_particles, _FLOATS_PER_PARTICLE), dtype=np.float32)

        self._gravity = np.array([0.0, 0.0], dtype=np.float32)  # set per emit
        logger.info("ParticleSystem initialized (max=%d)", max_particles)

    # ── Emitter ───────────────────────────────────────────────────────────────

    def emit(self,
             origin: Tuple[float, float],
             config: EmitterConfig,
             direction_override: Optional[float] = None,
             count_override: Optional[int] = None) -> int:
        """
        Emit a burst of particles at the given screen-space origin.

        Args:
            origin:           (x, y) spawn position in pixels.
            config:           EmitterConfig describing particle properties.
            direction_override: Override the config's emission direction.
            count_override:   Override burst count.

        Returns:
            Number of particles actually spawned.
        """
        count = count_override if count_override is not None else config.burst_count
        if count <= 0:
            return 0

        inactive_mask = ~self.active
        inactive_idx  = np.where(inactive_mask)[0]
        actual_count  = min(count, len(inactive_idx))
        if actual_count == 0:
            return 0

        idx = inactive_idx[:actual_count]

        # Positions
        self.positions[idx, 0] = origin[0]
        self.positions[idx, 1] = origin[1]

        # Velocities — random spread around emission direction
        direction = direction_override if direction_override is not None else config.direction
        angles = np.random.uniform(
            direction - config.spread,
            direction + config.spread,
            actual_count
        ).astype(np.float32)
        speeds = np.random.uniform(
            config.speed_min, config.speed_max, actual_count
        ).astype(np.float32)
        self.velocities[idx, 0] = np.cos(angles) * speeds
        self.velocities[idx, 1] = np.sin(angles) * speeds

        # Colors
        self.colors_start[idx] = config.color_start
        self.colors_end[idx]   = config.color_end

        # Sizes
        self.sizes[idx] = np.random.uniform(
            config.size_min, config.size_max, actual_count
        ).astype(np.float32)

        # Lifetimes & ages
        self.lifetimes[idx] = np.random.uniform(
            config.lifetime_min, config.lifetime_max, actual_count
        ).astype(np.float32)
        self.ages[idx] = 0.0

        # Rotation
        self.rotations[idx] = np.random.uniform(0, math.pi * 2, actual_count).astype(np.float32)
        self.rot_speeds[idx] = config.rotation_speed * (
            np.random.choice([-1, 1], actual_count).astype(np.float32)
        )

        # Drag + turbulence
        self.drag[idx]       = config.drag
        self.turbulences[idx] = config.turbulence

        # Type
        self.types[idx] = config.particle_type

        # Activate
        self.active[idx] = True

        return actual_count

    def emit_continuous(self,
                        origin: Tuple[float, float],
                        config: EmitterConfig,
                        dt: float,
                        rate: float = 60.0,
                        direction_override: Optional[float] = None) -> int:
        """
        Emit particles at a continuous rate (particles/second).
        Call every frame with dt.
        """
        expected = rate * dt
        # Probabilistic emission for sub-frame rates
        count = int(expected) + (1 if np.random.random() < (expected % 1.0) else 0)
        return self.emit(origin, config, direction_override, count)

    # ── Simulation update ─────────────────────────────────────────────────────

    def update(self, dt: float, gravity: Tuple[float, float] = (0.0, 80.0)) -> None:
        """
        Advance all active particles by dt seconds.
        Fully vectorized — no Python loops.

        Args:
            dt:      Delta time in seconds.
            gravity: Global gravity vector (x, y) in pixels/s².
        """
        alive = self.active

        if not np.any(alive):
            return

        grav = np.array(gravity, dtype=np.float32)

        # Age particles
        self.ages[alive] += dt

        # Expire particles that have exceeded their lifetime
        expired = alive & (self.ages >= self.lifetimes)
        self.active[expired] = False
        self.velocities[expired] = 0.0

        # Work only on still-alive particles
        still_alive = self.active
        if not np.any(still_alive):
            return

        # Gravity
        self.velocities[still_alive, 0] += grav[0] * dt
        self.velocities[still_alive, 1] += grav[1] * dt

        # Turbulence
        turb = self.turbulences[still_alive]
        if np.any(turb > 0):
            n = np.count_nonzero(still_alive)
            self.velocities[still_alive, 0] += (np.random.random(n) - 0.5) * turb * dt
            self.velocities[still_alive, 1] += (np.random.random(n) - 0.5) * turb * dt

        # Drag
        drag_vals = self.drag[still_alive]
        drag_factor = np.power(drag_vals, dt * 60.0)  # frame-rate independent
        self.velocities[still_alive, 0] *= drag_factor
        self.velocities[still_alive, 1] *= drag_factor

        # Position integration
        self.positions[still_alive, 0] += self.velocities[still_alive, 0] * dt
        self.positions[still_alive, 1] += self.velocities[still_alive, 1] * dt

        # Rotation
        self.rotations[still_alive] += self.rot_speeds[still_alive] * dt

    def apply_vortex(self,
                     center: Tuple[float, float],
                     tangential_speed: float,
                     inward_speed: float = 0.0,
                     vertical_lift: float = 0.0,
                     radius: float = 800.0,
                     dt: float = 0.016) -> None:
        """
        Applies a rotational vortex force to all active particles near center.
        Spins particles tangentially, pulls/pushes radially, and lifts vertically.
        """
        alive = self.active
        if not np.any(alive):
            return

        cx, cy = center
        dx = self.positions[alive, 0] - cx
        dy = self.positions[alive, 1] - cy
        dist = np.sqrt(dx * dx + dy * dy)

        mask = (dist > 5.0) & (dist < radius)
        if not np.any(mask):
            return

        dist_m = dist[mask]
        dx_m = dx[mask] / dist_m
        dy_m = dy[mask] / dist_m

        # Tangential direction (-dy, dx)
        tx = -dy_m
        ty = dx_m

        falloff = np.clip(1.0 - (dist_m / radius), 0.15, 1.0)
        alive_idx = np.where(alive)[0][mask]

        self.velocities[alive_idx, 0] += (tx * tangential_speed - dx_m * inward_speed) * falloff * dt
        self.velocities[alive_idx, 1] += (ty * tangential_speed - dy_m * inward_speed - vertical_lift) * falloff * dt


    # ── VBO data assembly ─────────────────────────────────────────────────────

    def get_vbo_data(self) -> Tuple[np.ndarray, int]:
        """
        Assemble interleaved VBO data for all active particles.

        Returns:
            (data_array, active_count) where data_array has shape (N, 14).
        """
        alive = self.active
        count = int(np.sum(alive))
        if count == 0:
            return self._vbo_data, 0

        # life_frac for each alive particle
        life_frac = np.clip(self.ages[alive] / np.maximum(self.lifetimes[alive], 1e-6), 0.0, 1.0)

        data = self._vbo_data[:count]
        data[:, 0:2]   = self.positions[alive]
        data[:, 2:6]   = self.colors_start[alive]
        data[:, 6:10]  = self.colors_end[alive]
        data[:, 10]    = self.sizes[alive]
        data[:, 11]    = life_frac
        data[:, 12]    = self.rotations[alive]
        data[:, 13]    = self.types[alive].astype(np.float32)

        return data, count

    def clear(self) -> None:
        """Deactivate all particles."""
        self.active[:] = False

    @property
    def active_count(self) -> int:
        return int(np.sum(self.active))
