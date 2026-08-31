"""
Cinematic Flower Magic Spell — Mythic Gesture Engine.
Gesture: OPEN_PALM / DUAL_PALMS / LOTUS

4-Phase Cinematic Choreography:
  Phase 1  SPROUT_AND_BLOOM    (0.0 – 0.9 s) : Glowing emerald vines sprout from the palm.
                                               Closed flower buds form and dynamically unfold
                                               their petals into full bloom before your eyes.
  Phase 2  FLORAL_VORTEX       (0.9 – 3.0 s) : 3 wide concentric orbital ribbons (120px, 260px, 440px)
                                               sweep blooming sakura flowers, 3D tumbling petals, and
                                               emerald leaves in a grand vortex around your torso and shoulders.
  Phase 3  CELESTIAL_CROWN     (3.0 – 4.2 s) : A double-helix ribbon of radiant blossoms spirals upward
                                               reaching 480px above the hand, crowning the user with an
                                               ethereal floral halo and blooming Celestial Lotuses.
  Phase 4  SOLAR_SUPERNOVA     (4.2 – 5.6 s) : Solar Lotus Supernova — screen-wide shockwave bursting
                                               giant golden lotuses, blooming flowers, and a shimmering
                                               golden pollen blizzard across the entire camera view.
"""

import math
from typing import Tuple, List, Optional

from spells.base_spell import BaseSpell
from gesture.hand_tracker import HandData
from particles.particle_system import ParticleSystem
from particles.emitter_configs import (
    FULL_BLOOM_FLOWER_CONFIG, CELESTIAL_LOTUS_CONFIG, LOTUS_BLOOM_CONFIG,
    SWIRLING_PETAL_CONFIG, EMERALD_LEAF_CONFIG, SPROUTING_VINE_CONFIG,
    POLLEN_CONFIG, GOLDEN_AURA_CONFIG, SPIRIT_ORB_CONFIG, NATURE_LIGHT_CONFIG,
    PETAL_NOVA_CONFIG
)
from renderer.gl_renderer import GLRenderer

_TAU = 2.0 * math.pi


class FlowerSpell(BaseSpell):
    """
    Nature Bloom / Solar Lotus magic spell.
    Sprouts real blooming flowers that dynamically unfurl their petals
    and swirl in a majestic 3D vortex around the user.
    """

    def __init__(self) -> None:
        super().__init__(name="flower", display_name="Nature Bloom", duration=5.6)
        self.phase = "SPROUT_AND_BLOOM"
        self._orbit_angle = 0.0
        self._spiral_angle = 0.0
        self._burst_timer = 0.0
        self._vine_timer = 0.0
        self._nova_done = False

    def activate(self, origin: Tuple[float, float], hands: List[HandData],
                 hand_idx: Optional[int] = 0,
                 target_origin: Optional[Tuple[float, float]] = None) -> None:
        super().activate(origin, hands, hand_idx, target_origin)
        self.phase = "SPROUT_AND_BLOOM"
        self._orbit_angle = 0.0
        self._spiral_angle = 0.0
        self._burst_timer = 0.0
        self._vine_timer = 0.0
        self._nova_done = False

    def _get_origins(self, hands: List[HandData]) -> List[Tuple[float, float]]:
        if not hands:
            return [self.origin]

        if self.hand_idx is not None and self.hand_idx < len(hands):
            self.origin = hands[self.hand_idx].palm_center_px
            return [self.origin]
        elif len(hands) >= 2:
            origins = [hands[0].palm_center_px, hands[1].palm_center_px]
            self.origin = (
                (origins[0][0] + origins[1][0]) * 0.5,
                (origins[0][1] + origins[1][1]) * 0.5,
            )
            return origins
        else:
            self.origin = hands[0].palm_center_px
            return [self.origin]

    def update(self, dt: float, hands: List[HandData],
               particles: ParticleSystem, audio_engine, screen_fx) -> None:
        super().update(dt, hands, particles, audio_engine, screen_fx)
        if not self.active:
            return

        origins = self._get_origins(hands)
        t = self.elapsed

        self._orbit_angle  += dt * 5.8
        self._spiral_angle += dt * 9.5
        self._burst_timer  += dt
        self._vine_timer   += dt

        # Dynamic nature golden-emerald cast illumination
        if screen_fx:
            screen_fx.set_cast_illumination(0.25, 0.95, 0.45, 0.40)

        for pt in origins:
            # ─── Phase 1: SPROUT_AND_BLOOM (0.0 – 0.9 s) ─────────────────────
            if t < 0.9:
                self.phase = "SPROUT_AND_BLOOM"

                # Sprouting vine curls upward from palm
                vine_h = (t / 0.9) * 120.0
                vine_x = pt[0] + math.sin(t * 14.0) * 25.0
                vine_y = pt[1] - vine_h
                particles.emit_continuous((vine_x, vine_y), SPROUTING_VINE_CONFIG, dt, rate=30)

                # Golden pollen & glowing spirit orbs welling up
                particles.emit_continuous(pt, POLLEN_CONFIG, dt, rate=90)
                particles.emit_continuous(pt, SPIRIT_ORB_CONFIG, dt, rate=25)

                # Fresh flower buds sprout along the vine and unfurl their petals in real-time!
                if self._burst_timer >= 0.10:
                    self._burst_timer = 0.0
                    particles.emit((vine_x, vine_y), FULL_BLOOM_FLOWER_CONFIG, count_override=2)
                    particles.emit(pt, FULL_BLOOM_FLOWER_CONFIG, count_override=2)
                    particles.emit(pt, SWIRLING_PETAL_CONFIG, count_override=4)
                    particles.emit(pt, EMERALD_LEAF_CONFIG, count_override=2)

                if audio_engine and t < 0.08:
                    audio_engine.play("flower", "cast")

            # ─── Phase 2: FLORAL_VORTEX (0.9 – 3.0 s) ────────────────────────
            elif t < 3.0:
                self.phase = "FLORAL_VORTEX"
                vortex_t = t - 0.9

                # Wide rotational vortex physics: sweeps flowers in a grand tornado around the user
                particles.apply_vortex(
                    center=pt,
                    tangential_speed=460.0,
                    inward_speed=25.0,
                    vertical_lift=90.0,
                    radius=900.0,
                    dt=dt
                )

                # Emit fresh blooming flowers & 3D tumbling petals in 3 wide orbital ribbons
                if self._burst_timer >= 0.065:
                    self._burst_timer = 0.0

                    # Inner orbital ribbon: blooming 5-petal sakura flowers (100 -> 240px)
                    r1 = 100.0 + vortex_t * 70.0
                    a1 = self._orbit_angle
                    p1 = (pt[0] + math.cos(a1) * r1, pt[1] + math.sin(a1) * r1 * 0.52)
                    particles.emit(p1, FULL_BLOOM_FLOWER_CONFIG, count_override=2)

                    # Mid orbital ribbon: tumbling rose petals (200 -> 360px)
                    r2 = 200.0 + vortex_t * 80.0
                    a2 = -self._orbit_angle * 1.25 + math.pi
                    p2 = (pt[0] + math.cos(a2) * r2, pt[1] + math.sin(a2) * r2 * 0.52)
                    particles.emit(p2, SWIRLING_PETAL_CONFIG, count_override=3)

                    # Outer orbital ribbon: emerald leaves (300 -> 480px)
                    r3 = 300.0 + vortex_t * 90.0
                    a3 = self._orbit_angle * 0.80 + math.pi * 0.5
                    p3 = (pt[0] + math.cos(a3) * r3, pt[1] + math.sin(a3) * r3 * 0.52)
                    particles.emit(p3, EMERALD_LEAF_CONFIG, count_override=2)

                    # Center palm bloom: occasional fresh flower
                    if vortex_t < 1.2:
                        particles.emit(pt, FULL_BLOOM_FLOWER_CONFIG, count_override=1)

                particles.emit_continuous(pt, POLLEN_CONFIG, dt, rate=90)
                particles.emit_continuous(pt, GOLDEN_AURA_CONFIG, dt, rate=45)

            # ─── Phase 3: CELESTIAL_CROWN (3.0 – 4.2 s) ──────────────────────
            elif t < 4.2:
                self.phase = "CELESTIAL_CROWN"
                crown_t = t - 3.0

                # Strong ascending vortex wrapping around the user's upper body and head
                particles.apply_vortex(
                    center=(pt[0], pt[1] - 200.0),
                    tangential_speed=540.0,
                    inward_speed=20.0,
                    vertical_lift=200.0,
                    radius=950.0,
                    dt=dt
                )

                if self._burst_timer >= 0.055:
                    self._burst_timer = 0.0
                    # Ascending double-helix floral ribbon (reaches 480px above the hand!)
                    for strand in range(2):
                        phase = strand * math.pi
                        h = min(crown_t * 380.0, 480.0)
                        r = 120.0 + h * 0.38
                        a = self._spiral_angle + phase
                        pos = (pt[0] + math.cos(a) * r, pt[1] - h + math.sin(a) * r * 0.35)
                        particles.emit(pos, FULL_BLOOM_FLOWER_CONFIG, count_override=1)
                        particles.emit(pos, SWIRLING_PETAL_CONFIG, count_override=2)
                        particles.emit(pos, EMERALD_LEAF_CONFIG, count_override=1)

                    # Celestial Lotus forming right at the top of the crown
                    if crown_t > 0.6:
                        crown_top = (pt[0], pt[1] - 420.0)
                        particles.emit(crown_top, CELESTIAL_LOTUS_CONFIG, count_override=1)

                particles.emit_continuous(pt, NATURE_LIGHT_CONFIG, dt, rate=70)
                particles.emit_continuous(pt, POLLEN_CONFIG, dt, rate=100)

            # ─── Phase 4: SOLAR_SUPERNOVA (4.2 – 5.6 s) ──────────────────────
            else:
                if not self._nova_done:
                    self._nova_done = True
                    self.phase = "SOLAR_SUPERNOVA"

                    # Massive radial burst of Golden Lotuses, blooming flowers, petals, and pollen
                    particles.emit(pt, CELESTIAL_LOTUS_CONFIG, count_override=20)
                    particles.emit(pt, FULL_BLOOM_FLOWER_CONFIG, count_override=45)
                    particles.emit(pt, PETAL_NOVA_CONFIG, count_override=50)
                    particles.emit(pt, SWIRLING_PETAL_CONFIG, count_override=120)
                    particles.emit(pt, EMERALD_LEAF_CONFIG, count_override=50)
                    particles.emit(pt, POLLEN_CONFIG, count_override=300)
                    particles.emit(pt, GOLDEN_AURA_CONFIG, count_override=100)
                    particles.emit(pt, SPIRIT_ORB_CONFIG, count_override=50)

                    # Multi-tier radial rings of blooming flowers expanding outward
                    for tier, rad_val in [(1, 120.0), (2, 240.0), (3, 380.0)]:
                        n_blossoms = 12 * tier
                        for i in range(n_blossoms):
                            ang = i * (_TAU / n_blossoms)
                            pos = (pt[0] + math.cos(ang) * rad_val, pt[1] + math.sin(ang) * rad_val * 0.7)
                            cfg = CELESTIAL_LOTUS_CONFIG if tier == 2 else FULL_BLOOM_FLOWER_CONFIG
                            particles.emit(pos, cfg, count_override=1)

                    if screen_fx:
                        screen_fx.screen_flash(1.0, 0.88, 0.94, 0.85, duration_s=0.7)
                        screen_fx.trigger_lens_flare(0.9)
                        screen_fx.camera_shake(intensity=0.015, duration_s=0.3)
                    if audio_engine:
                        audio_engine.play("flower", "finish")

    def render(self, renderer: GLRenderer) -> None:
        pass

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Render high-definition botanical blooming lotus, living vines, and sacred runes."""
        if not self.active:
            return

        from ui.flower_renderer import FlowerRenderer

        origins = self._get_origins(hands)
        t = self.elapsed

        # Fade out smoothly near end of spell
        alpha_mult = 1.0 if t < (self.duration - 0.8) else max(0.0, (self.duration - t) / 0.8)

        for pt in origins:
            # 1. Sacred Floral Rune Ring on palm
            ring_r = min(1.0, t / 0.7) * 135.0
            FlowerRenderer.draw_floral_rune_circle(
                canvas, pt, ring_r, self._orbit_angle * 0.35, 1.0, alpha_mult * 0.85
            )

            # 2. Living Vines sprouting and curling around wrist/arm
            FlowerRenderer.draw_living_vines(
                canvas, pt, t, n_vines=3, alpha_mult=alpha_mult * 0.92
            )

            # 3. Core HD Blooming Lotus (unfurls petals outward from bud to 125px radius bloom)
            bloom_prog = min(1.0, t / 1.1)
            flower_r = min(1.0, t / 0.75) * 115.0
            FlowerRenderer.draw_hd_blooming_lotus(
                canvas, pt, flower_r, bloom_prog, self._orbit_angle * 0.5, alpha_mult
            )
