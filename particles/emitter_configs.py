"""
Emitter configuration dataclasses for the MGE particle system.
Each spell type has pre-defined EmitterConfigs with cinematic-quality parameters.

Particle type indices (must match particle.frag):
  0 = soft volumetric glow   (fire, smoke core)
  1 = spark needle           (lightning, embers)
  2 = ring / shockwave
  3 = star / magic dust (6-armed)
  4 = petal (organic lobe)
  5 = snowflake (crystalline 6-armed)
  6 = circle / water bubble  (fresnel highlight)
  7 = diamond (sharp 4-pointed)
"""

from dataclasses import dataclass
from typing import Tuple
import math

_PI  = math.pi
_UP  = -_PI / 2   # -π/2 = upward in screen coords


@dataclass
class EmitterConfig:
    """Configuration for a single particle emitter."""
    color_start:    Tuple[float, float, float, float]
    color_end:      Tuple[float, float, float, float]
    size_min:       float
    size_max:       float
    speed_min:      float
    speed_max:      float
    spread:         float          # radians; π = hemisphere, 2π = radial
    direction:      float          # radians; 0=right, -π/2=up
    gravity:        float          # pixels/s² positive=down
    drag:           float          # [0,1]; closer to 1 = less drag
    lifetime_min:   float
    lifetime_max:   float
    particle_type:  int
    burst_count:    int
    turbulence:     float = 0.0
    rotation_speed: float = 0.0


# ─── Fire ─────────────────────────────────────────────────────────────────────

FIRE_CONFIG = EmitterConfig(
    color_start=(1.0, 0.52, 0.04, 1.0),
    color_end  =(0.7, 0.10, 0.0,  0.0),
    size_min=22.0, size_max=56.0,
    speed_min=70.0, speed_max=210.0,
    spread=0.75, direction=_UP,
    gravity=-40.0,
    drag=0.970,
    lifetime_min=0.7, lifetime_max=1.6,
    particle_type=0, burst_count=25,
    turbulence=50.0
)

EMBER_CONFIG = EmitterConfig(
    color_start=(1.0, 0.85, 0.2, 1.0),
    color_end  =(0.9, 0.15, 0.0, 0.0),
    size_min=3.0, size_max=11.0,
    speed_min=140.0, speed_max=340.0,
    spread=_PI, direction=0.0,
    gravity=55.0,
    drag=0.978,
    lifetime_min=0.5, lifetime_max=1.6,
    particle_type=1, burst_count=35,
    turbulence=25.0
)

SMOKE_CONFIG = EmitterConfig(
    color_start=(0.30, 0.26, 0.26, 0.45),
    color_end  =(0.55, 0.55, 0.55, 0.0),
    size_min=30.0, size_max=75.0,
    speed_min=18.0, speed_max=55.0,
    spread=0.5, direction=_UP,
    gravity=-12.0,
    drag=0.996,
    lifetime_min=1.2, lifetime_max=3.0,
    particle_type=0, burst_count=8,
    turbulence=10.0, rotation_speed=0.4
)

# Brilliant white-yellow fire core
CORE_FIRE_CONFIG = EmitterConfig(
    color_start=(1.0, 0.98, 0.6, 1.0),
    color_end  =(1.0, 0.28, 0.0, 0.0),
    size_min=10.0, size_max=28.0,
    speed_min=100.0, speed_max=320.0,
    spread=_PI, direction=0.0,
    gravity=-90.0,
    drag=0.965,
    lifetime_min=0.3, lifetime_max=0.9,
    particle_type=0, burst_count=28,
    turbulence=65.0
)

# Shockwave rings
SHOCKWAVE_CONFIG = EmitterConfig(
    color_start=(1.0, 0.55, 0.08, 0.95),
    color_end  =(1.0, 0.08, 0.0,  0.0),
    size_min=28.0, size_max=60.0,
    speed_min=200.0, speed_max=300.0,
    spread=_PI, direction=0.0,
    gravity=0.0,
    drag=0.980,
    lifetime_min=0.25, lifetime_max=0.65,
    particle_type=2, burst_count=22,
    turbulence=0.0
)

# ─── Lightning ────────────────────────────────────────────────────────────────

LIGHTNING_SPARK_CONFIG = EmitterConfig(
    color_start=(0.85, 0.92, 1.0, 1.0),
    color_end  =(0.35, 0.45, 1.0, 0.0),
    size_min=3.0, size_max=14.0,
    speed_min=220.0, speed_max=560.0,
    spread=_PI, direction=0.0,
    gravity=75.0,
    drag=0.955,
    lifetime_min=0.12, lifetime_max=0.50,
    particle_type=1, burst_count=45,
    turbulence=70.0
)

LIGHTNING_ORB_CONFIG = EmitterConfig(
    color_start=(0.55, 0.82, 1.0, 0.95),
    color_end  =(1.0,  1.0,  1.0, 0.0),
    size_min=9.0, size_max=24.0,
    speed_min=35.0, speed_max=100.0,
    spread=_PI, direction=0.0,
    gravity=0.0,
    drag=0.990,
    lifetime_min=0.30, lifetime_max=0.85,
    particle_type=2, burst_count=18,
    turbulence=32.0
)

PLASMA_CONFIG = EmitterConfig(
    color_start=(0.92, 0.97, 1.0, 1.0),
    color_end  =(0.25, 0.55, 1.0, 0.0),
    size_min=7.0, size_max=24.0,
    speed_min=18.0, speed_max=75.0,
    spread=_PI, direction=0.0,
    gravity=0.0,
    drag=0.991,
    lifetime_min=0.28, lifetime_max=0.95,
    particle_type=2, burst_count=16,
    turbulence=18.0
)

THUNDER_SHOCK_CONFIG = EmitterConfig(
    color_start=(0.78, 0.92, 1.0,  0.98),
    color_end  =(0.35, 0.50, 1.0,  0.0),
    size_min=30.0, size_max=70.0,
    speed_min=220.0, speed_max=380.0,
    spread=_PI, direction=0.0,
    gravity=0.0,
    drag=0.970,
    lifetime_min=0.18, lifetime_max=0.50,
    particle_type=2, burst_count=35,
    turbulence=0.0
)

# ─── Water ────────────────────────────────────────────────────────────────────

WATER_DROPLET_CONFIG = EmitterConfig(
    color_start=(0.18, 0.58, 1.0, 1.0),
    color_end  =(0.55, 0.88, 1.0, 0.0),
    size_min=5.0, size_max=20.0,
    speed_min=90.0, speed_max=250.0,
    spread=1.3, direction=0.0,
    gravity=160.0,
    drag=0.970,
    lifetime_min=0.4, lifetime_max=1.3,
    particle_type=6, burst_count=22,
    turbulence=18.0
)

WATER_MIST_CONFIG = EmitterConfig(
    color_start=(0.65, 0.88, 1.0, 0.55),
    color_end  =(0.85, 0.97, 1.0, 0.0),
    size_min=22.0, size_max=55.0,
    speed_min=8.0, speed_max=38.0,
    spread=_PI, direction=_UP,
    gravity=-8.0,
    drag=0.998,
    lifetime_min=0.9, lifetime_max=2.2,
    particle_type=0, burst_count=9,
    turbulence=6.0
)

BUBBLE_CONFIG = EmitterConfig(
    color_start=(0.72, 0.92, 1.0, 0.88),
    color_end  =(1.0,  1.0,  1.0, 0.0),
    size_min=7.0, size_max=22.0,
    speed_min=25.0, speed_max=95.0,
    spread=_PI, direction=_UP,
    gravity=-25.0,
    drag=0.991,
    lifetime_min=0.85, lifetime_max=2.8,
    particle_type=2, burst_count=14,
    turbulence=14.0
)

OCEAN_CONFIG = EmitterConfig(
    color_start=(0.04, 0.32, 0.72, 1.0),
    color_end  =(0.38, 0.72, 1.0,  0.0),
    size_min=22.0, size_max=60.0,
    speed_min=160.0, speed_max=340.0,
    spread=0.55, direction=0.0,
    gravity=65.0,
    drag=0.972,
    lifetime_min=0.5, lifetime_max=1.6,
    particle_type=0, burst_count=28,
    turbulence=22.0
)

# ─── Flower ───────────────────────────────────────────────────────────────────

PETAL_CONFIG = EmitterConfig(
    color_start=(1.0, 0.42, 0.72, 1.0),
    color_end  =(1.0, 0.82, 0.90, 0.0),
    size_min=11.0, size_max=30.0,
    speed_min=45.0, speed_max=130.0,
    spread=_PI, direction=_UP,
    gravity=28.0,
    drag=0.994,
    lifetime_min=1.6, lifetime_max=4.0,
    particle_type=4, burst_count=28,
    turbulence=9.0, rotation_speed=1.8
)

BIG_PETAL_CONFIG = EmitterConfig(
    color_start=(1.0, 0.38, 0.68, 1.0),
    color_end  =(1.0, 0.78, 0.90, 0.0),
    size_min=20.0, size_max=48.0,
    speed_min=65.0, speed_max=220.0,
    spread=_PI, direction=0.0,
    gravity=38.0,
    drag=0.993,
    lifetime_min=2.2, lifetime_max=5.0,
    particle_type=4, burst_count=32,
    turbulence=14.0, rotation_speed=2.8
)

POLLEN_CONFIG = EmitterConfig(
    color_start=(1.0, 0.95, 0.30, 1.0),
    color_end  =(1.0, 0.80, 0.0,  0.0),
    size_min=3.0, size_max=9.0,
    speed_min=22.0, speed_max=85.0,
    spread=_PI, direction=0.0,
    gravity=6.0,
    drag=0.999,
    lifetime_min=1.0, lifetime_max=4.5,
    particle_type=3, burst_count=45,
    turbulence=18.0
)

NATURE_LIGHT_CONFIG = EmitterConfig(
    color_start=(0.78, 1.0, 0.48, 0.95),
    color_end  =(1.0,  1.0, 1.0,  0.0),
    size_min=7.0, size_max=22.0,
    speed_min=35.0, speed_max=110.0,
    spread=0.85, direction=_UP,
    gravity=-55.0,
    drag=0.990,
    lifetime_min=0.5, lifetime_max=1.6,
    particle_type=3, burst_count=18,
    turbulence=22.0
)

GOLDEN_AURA_CONFIG = EmitterConfig(
    color_start=(1.0, 0.90, 0.28, 1.0),
    color_end  =(1.0, 0.68, 0.0,  0.0),
    size_min=6.0, size_max=20.0,
    speed_min=42.0, speed_max=140.0,
    spread=_PI, direction=_UP,
    gravity=-62.0,
    drag=0.982,
    lifetime_min=0.6, lifetime_max=1.9,
    particle_type=3, burst_count=22,
    turbulence=28.0, rotation_speed=2.2
)

# ── Real Blooming 5-Petal Flowers (Type 8) ───────────────────────────────────
FULL_BLOOM_FLOWER_CONFIG = EmitterConfig(
    color_start=(1.0, 0.38, 0.70, 1.0),   # rich sakura magenta-pink
    color_end  =(1.0, 0.90, 0.96, 0.0),   # delicate blush white
    size_min=48.0, size_max=82.0,         # large, crisp, blooming flowers
    speed_min=12.0, speed_max=55.0,
    spread=_PI, direction=_UP,
    gravity=-12.0,                        # gently floats upward
    drag=0.995,
    lifetime_min=3.5, lifetime_max=6.5,
    particle_type=8, burst_count=6,
    turbulence=4.0, rotation_speed=1.0    # majestic slow rotation
)

# ── Radiant Golden Celestial Lotus (Type 10) ────────────────────────────────
CELESTIAL_LOTUS_CONFIG = EmitterConfig(
    color_start=(1.0, 0.30, 0.60, 1.0),   # vibrant celestial lotus
    color_end  =(1.0, 0.92, 0.80, 0.0),   # golden sunlight glow
    size_min=75.0, size_max=130.0,        # massive multi-tier blossom
    speed_min=20.0, speed_max=90.0,
    spread=_PI, direction=0.0,
    gravity=-18.0,
    drag=0.992,
    lifetime_min=4.0, lifetime_max=7.0,
    particle_type=10, burst_count=8,
    turbulence=5.0, rotation_speed=0.6
)

# ── Giant Lotus / Solar Bloom (Type 8 / 10) ──────────────────────────────────
LOTUS_BLOOM_CONFIG = EmitterConfig(
    color_start=(1.0, 0.35, 0.65, 1.0),
    color_end  =(1.0, 0.92, 0.98, 0.0),
    size_min=65.0, size_max=115.0,
    speed_min=18.0, speed_max=75.0,
    spread=_PI, direction=0.0,
    gravity=-16.0,
    drag=0.993,
    lifetime_min=3.5, lifetime_max=6.5,
    particle_type=10, burst_count=8,
    turbulence=4.0, rotation_speed=0.7
)

# ── 3D Tumbling Realistic Rose/Sakura Petals (Type 4) ────────────────────────
SWIRLING_PETAL_CONFIG = EmitterConfig(
    color_start=(1.0, 0.45, 0.75, 1.0),   # rose pink
    color_end  =(1.0, 0.92, 0.96, 0.0),   # blush white
    size_min=25.0, size_max=48.0,         # large fluttering petals
    speed_min=25.0, speed_max=90.0,
    spread=_PI, direction=_UP,
    gravity=10.0,
    drag=0.997,
    lifetime_min=3.0, lifetime_max=6.0,
    particle_type=4, burst_count=8,
    turbulence=6.0, rotation_speed=2.5    # 3D tumbling in wind
)

# ── Emerald Swirling Leaves (Type 9) ─────────────────────────────────────────
EMERALD_LEAF_CONFIG = EmitterConfig(
    color_start=(0.20, 0.82, 0.30, 1.0),  # vibrant emerald green
    color_end  =(0.55, 0.96, 0.45, 0.0),
    size_min=22.0, size_max=38.0,
    speed_min=30.0, speed_max=100.0,
    spread=_PI, direction=_UP,
    gravity=12.0,
    drag=0.996,
    lifetime_min=2.5, lifetime_max=5.5,
    particle_type=9, burst_count=5,
    turbulence=8.0, rotation_speed=2.8
)

# ── Sprouting Vine Nodes (Type 9) ────────────────────────────────────────────
SPROUTING_VINE_CONFIG = EmitterConfig(
    color_start=(0.30, 0.90, 0.38, 0.95), # glowing jade vine
    color_end  =(0.60, 1.0,  0.50, 0.0),
    size_min=16.0, size_max=28.0,
    speed_min=5.0,  speed_max=20.0,
    spread=0.3, direction=_UP,
    gravity=-8.0,
    drag=0.998,
    lifetime_min=2.0, lifetime_max=4.5,
    particle_type=9, burst_count=3,
    turbulence=2.0, rotation_speed=1.5
)

# ── Orbital Petals ───────────────────────────────────────────────────────────
ORBITAL_PETAL_CONFIG = EmitterConfig(
    color_start=(1.0, 0.35, 0.65, 1.0),
    color_end  =(1.0, 0.80, 0.92, 0.0),
    size_min=26.0, size_max=52.0,
    speed_min=10.0, speed_max=40.0,
    spread=0.4, direction=_UP,
    gravity=5.0,
    drag=0.998,
    lifetime_min=3.0, lifetime_max=6.0,
    particle_type=4, burst_count=4,
    turbulence=3.0, rotation_speed=2.0
)

# ── Cherry blossom petals (Type 4) ──────────────────────────────────────────
CHERRY_PETAL_CONFIG = EmitterConfig(
    color_start=(1.0, 0.55, 0.78, 1.0),
    color_end  =(1.0, 0.96, 0.98, 0.0),
    size_min=20.0, size_max=38.0,
    speed_min=20.0, speed_max=70.0,
    spread=0.5, direction=_UP,
    gravity=14.0,
    drag=0.996,
    lifetime_min=2.5, lifetime_max=5.0,
    particle_type=4, burst_count=4,
    turbulence=5.0, rotation_speed=3.0
)

# ── Spirit orbs ─────────────────────────────────────────────────────────────
SPIRIT_ORB_CONFIG = EmitterConfig(
    color_start=(0.60, 1.0, 0.58, 0.9),
    color_end  =(1.0,  1.0, 0.85, 0.0),
    size_min=8.0, size_max=22.0,
    speed_min=30.0, speed_max=90.0,
    spread=_PI, direction=_UP,
    gravity=-40.0,
    drag=0.993,
    lifetime_min=1.0, lifetime_max=2.5,
    particle_type=0, burst_count=6,
    turbulence=20.0
)

# ── Petal nova: fast radial explosion of whole flowers & petals ───────────────
PETAL_NOVA_CONFIG = EmitterConfig(
    color_start=(1.0, 0.35, 0.70, 1.0),
    color_end  =(1.0, 0.92, 0.96, 0.0),
    size_min=35.0, size_max=80.0,
    speed_min=220.0, speed_max=500.0,
    spread=_PI, direction=0.0,
    gravity=25.0,
    drag=0.982,
    lifetime_min=2.0, lifetime_max=4.5,
    particle_type=8, burst_count=12,
    turbulence=15.0, rotation_speed=4.0
)



# ─── Wind ─────────────────────────────────────────────────────────────────────

LEAF_CONFIG = EmitterConfig(
    color_start=(0.28, 0.72, 0.18, 1.0),
    color_end  =(0.58, 0.42, 0.08, 0.0),
    size_min=9.0, size_max=22.0,
    speed_min=90.0, speed_max=220.0,
    spread=_PI, direction=0.0,
    gravity=22.0,
    drag=0.994,
    lifetime_min=1.0, lifetime_max=2.8,
    particle_type=4, burst_count=22,
    turbulence=35.0, rotation_speed=3.5
)

DUST_CONFIG = EmitterConfig(
    color_start=(0.82, 0.82, 0.68, 0.65),
    color_end  =(0.92, 0.92, 0.82, 0.0),
    size_min=4.0, size_max=16.0,
    speed_min=55.0, speed_max=175.0,
    spread=_PI, direction=0.0,
    gravity=12.0,
    drag=0.990,
    lifetime_min=0.5, lifetime_max=1.7,
    particle_type=0, burst_count=28,
    turbulence=55.0
)

WIND_STREAK_CONFIG = EmitterConfig(
    color_start=(0.88, 0.95, 1.0, 0.85),
    color_end  =(0.70, 0.85, 1.0, 0.0),
    size_min=5.0, size_max=14.0,
    speed_min=250.0, speed_max=520.0,
    spread=0.3, direction=0.0,
    gravity=0.0,
    drag=0.975,
    lifetime_min=0.15, lifetime_max=0.5,
    particle_type=1, burst_count=20,
    turbulence=10.0
)

# ─── Shadow ───────────────────────────────────────────────────────────────────

SHADOW_CONFIG = EmitterConfig(
    color_start=(0.38, 0.0, 0.58, 1.0),
    color_end  =(0.10, 0.0, 0.22, 0.0),
    size_min=18.0, size_max=50.0,
    speed_min=32.0, speed_max=110.0,
    spread=_PI, direction=0.0,
    gravity=-22.0,
    drag=0.994,
    lifetime_min=0.9, lifetime_max=2.2,
    particle_type=0, burst_count=22,
    turbulence=28.0, rotation_speed=1.2
)

DARK_ENERGY_CONFIG = EmitterConfig(
    color_start=(0.72, 0.0, 1.0, 1.0),
    color_end  =(0.28, 0.0, 0.5, 0.0),
    size_min=5.0, size_max=16.0,
    speed_min=90.0, speed_max=220.0,
    spread=_PI, direction=0.0,
    gravity=0.0,
    drag=0.970,
    lifetime_min=0.28, lifetime_max=0.85,
    particle_type=1, burst_count=35,
    turbulence=45.0
)

VOID_RING_CONFIG = EmitterConfig(
    color_start=(0.55, 0.0, 0.85, 0.9),
    color_end  =(0.1,  0.0, 0.35, 0.0),
    size_min=25.0, size_max=65.0,
    speed_min=80.0, speed_max=180.0,
    spread=_PI, direction=0.0,
    gravity=0.0,
    drag=0.985,
    lifetime_min=0.5, lifetime_max=1.2,
    particle_type=2, burst_count=18,
    turbulence=0.0
)

# ─── Ice ──────────────────────────────────────────────────────────────────────

SNOW_CONFIG = EmitterConfig(
    color_start=(0.88, 0.96, 1.0, 1.0),
    color_end  =(1.0,  1.0,  1.0, 0.0),
    size_min=6.0, size_max=18.0,
    speed_min=18.0, speed_max=85.0,
    spread=_PI, direction=0.0,
    gravity=42.0,
    drag=0.999,
    lifetime_min=1.6, lifetime_max=4.5,
    particle_type=5, burst_count=22,
    turbulence=22.0, rotation_speed=0.6
)

ICE_CRYSTAL_CONFIG = EmitterConfig(
    color_start=(0.48, 0.82, 1.0, 1.0),
    color_end  =(0.82, 0.97, 1.0, 0.0),
    size_min=9.0, size_max=28.0,
    speed_min=110.0, speed_max=300.0,
    spread=_PI, direction=0.0,
    gravity=65.0,
    drag=0.960,
    lifetime_min=0.4, lifetime_max=1.3,
    particle_type=7, burst_count=35,      # diamond shape for crystals
    turbulence=12.0, rotation_speed=2.5
)

ICE_SHARD_CONFIG = EmitterConfig(
    color_start=(0.75, 0.95, 1.0, 1.0),
    color_end  =(1.0,  1.0,  1.0, 0.0),
    size_min=4.0, size_max=12.0,
    speed_min=200.0, speed_max=420.0,
    spread=_PI, direction=0.0,
    gravity=80.0,
    drag=0.955,
    lifetime_min=0.25, lifetime_max=0.85,
    particle_type=1, burst_count=40,
    turbulence=8.0, rotation_speed=4.0
)
