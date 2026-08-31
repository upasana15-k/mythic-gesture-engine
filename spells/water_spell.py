"""
Water Magic spell implementation for Mythic Gesture Engine.
Gesture: GUN_SIGN
Phases: FORM -> TORRENT -> WHIRLPOOL -> TIDAL_WAVE
Fast, precise water torrent with Leviathan Tidal Seal.
"""

import math
from typing import Tuple, List, Optional
from spells.base_spell import BaseSpell
from gesture.hand_tracker import HandData
from particles.particle_system import ParticleSystem
from particles.emitter_configs import (
    WATER_DROPLET_CONFIG, WATER_MIST_CONFIG, BUBBLE_CONFIG, OCEAN_CONFIG
)
from renderer.gl_renderer import GLRenderer
from ui.mythic_renderer import MythicRenderer


class WaterSpell(BaseSpell):
    """
    Cinematic Water Magic Spell.
    Droplets form at fingertip -> Leviathan Tidal Seal -> spiral torrent -> crashing tidal wave.
    """

    def __init__(self) -> None:
        super().__init__(name="water", display_name="Water Torrent", duration=3.6)
        self.phase = "FORM"
        self._seal_angle = 0.0

    def activate(self, origin: Tuple[float, float], hands: List[HandData],
                 hand_idx: Optional[int] = 0,
                 target_origin: Optional[Tuple[float, float]] = None) -> None:
        super().activate(origin, hands, hand_idx, target_origin)
        self.phase = "FORM"
        self._seal_angle = 0.0

    def _get_origins(self, hands: List[HandData]) -> List[Tuple[float, float]]:
        if not hands:
            return [self.origin]
        if self.hand_idx is not None and self.hand_idx < len(hands):
            self.origin = hands[self.hand_idx].index_tip_px
            return [self.origin]
        elif len(hands) >= 2:
            origins = [hands[0].index_tip_px, hands[1].index_tip_px]
            self.origin = ((origins[0][0] + origins[1][0]) * 0.5,
                           (origins[0][1] + origins[1][1]) * 0.5)
            return origins
        else:
            self.origin = hands[0].index_tip_px
            return [self.origin]

    def update(self, dt: float, hands: List[HandData],
               particles: ParticleSystem, audio_engine, screen_fx) -> None:
        super().update(dt, hands, particles, audio_engine, screen_fx)
        if not self.active:
            return

        origins = self._get_origins(hands)
        t = self.elapsed
        self._seal_angle += dt * 110.0

        # Dynamic oceanic cast illumination
        if screen_fx:
            screen_fx.set_cast_illumination(0.05, 0.45, 0.95, 0.35)

        for pt in origins:
            # ── Phase 1: FORM (0.0s - 0.4s) ──
            if t < 0.4:
                self.phase = "FORM"
                particles.emit_continuous(pt, WATER_DROPLET_CONFIG, dt, rate=130)
                particles.emit_continuous(pt, WATER_MIST_CONFIG,    dt, rate=50)
                particles.emit_continuous(pt, BUBBLE_CONFIG,        dt, rate=30)
                if audio_engine and t < 0.06:
                    audio_engine.play("water", "cast")

            # ── Phase 2: TORRENT (0.4s - 1.5s) ──
            elif t < 1.5:
                self.phase = "TORRENT"
                ribbon_t = t - 0.4

                for arm in range(2):
                    angle_offset = arm * math.pi
                    for i in range(5):
                        frac = i / 4.0
                        a = ribbon_t * 10.0 + frac * math.pi * 2 + angle_offset
                        r = 15.0 + frac * 80.0
                        pos = (pt[0] + math.cos(a) * r,
                               pt[1] + math.sin(a) * r * 0.5)
                        particles.emit(pos, WATER_DROPLET_CONFIG, count_override=3)
                        particles.emit(pos, WATER_MIST_CONFIG,    count_override=2)

                particles.emit_continuous(pt, BUBBLE_CONFIG, dt, rate=35)

            # ── Phase 3: WHIRLPOOL (1.5s - 2.5s) ──
            elif t < 2.5:
                self.phase = "WHIRLPOOL"
                vortex_t = t - 1.5
                for ring in range(2):
                    ring_r = (ring + 1) * 45.0 + vortex_t * 60.0
                    n_pts = 8 + ring * 4
                    for i in range(n_pts):
                        a = vortex_t * 12.0 + i * (2 * math.pi / n_pts)
                        pos = (pt[0] + math.cos(a) * ring_r,
                               pt[1] + math.sin(a) * ring_r * 0.4)
                        particles.emit(pos, WATER_DROPLET_CONFIG, count_override=2)

                if screen_fx:
                    screen_fx.set_chromatic_aberration(0.006)

            # ── Phase 4: TIDAL WAVE (2.5s - 3.6s) ──
            else:
                if self.phase != "TIDAL_WAVE":
                    self.phase = "TIDAL_WAVE"
                    for i in range(6):
                        x_off = (i - 3) * 55.0
                        pos = (pt[0] + x_off, pt[1])
                        particles.emit(pos, OCEAN_CONFIG,        count_override=30)
                        particles.emit(pos, WATER_DROPLET_CONFIG, count_override=20)
                        particles.emit(pos, BUBBLE_CONFIG,       count_override=10)

                    if screen_fx:
                        screen_fx.screen_flash(0.05, 0.45, 0.95, 0.6, duration_s=0.4)
                        screen_fx.camera_shake(intensity=0.022, duration_s=0.4)
                        screen_fx.trigger_lens_flare(0.65)
                    if audio_engine:
                        audio_engine.play("water", "finish")

    def render(self, renderer: GLRenderer) -> None:
        pass

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Render mythological Leviathan Tidal Seal."""
        if not self.active:
            return
        origins = self._get_origins(hands)
        t = self.elapsed
        alpha_mult = 1.0 if t < (self.duration - 0.5) else max(0.0, (self.duration - t) / 0.5)

        for pt in origins:
            r = min(1.0, t / 0.5) * 110.0
            MythicRenderer.draw_water_seal(canvas, pt, r, self._seal_angle, 1.0, alpha_mult)
