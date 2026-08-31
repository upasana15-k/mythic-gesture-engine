"""
Wind Magic spell implementation for Mythic Gesture Engine.
Gesture: THREE_FINGERS
Phases: ZEPHYR -> EXPANDING_GALE -> TORNADO_VORTEX -> AERO_BLADES_BURST
Fast, precise cyclonic tempest with Anemoi Hurricane Gale Seal.
"""

import math
from typing import Tuple, List, Optional
from spells.base_spell import BaseSpell
from gesture.hand_tracker import HandData
from particles.particle_system import ParticleSystem
from particles.emitter_configs import (
    LEAF_CONFIG, DUST_CONFIG, WIND_STREAK_CONFIG, SHOCKWAVE_CONFIG
)
from renderer.gl_renderer import GLRenderer
from ui.mythic_renderer import MythicRenderer


class WindSpell(BaseSpell):
    """
    Cinematic Wind Magic Spell.
    Zephyr breeze -> Anemoi Cyclone Seal -> expanding gale spiral -> ascending cyclonic tornado -> aero blade explosion.
    """

    def __init__(self) -> None:
        super().__init__(name="wind", display_name="Cyclone Tempest", duration=3.6)
        self.phase = "ZEPHYR"
        self._streak_timer = 0.0
        self._seal_angle = 0.0

    def activate(self, origin: Tuple[float, float], hands: List[HandData],
                 hand_idx: Optional[int] = 0,
                 target_origin: Optional[Tuple[float, float]] = None) -> None:
        super().activate(origin, hands, hand_idx, target_origin)
        self.phase = "ZEPHYR"
        self._streak_timer = 0.0
        self._seal_angle = 0.0

    def _get_origins(self, hands: List[HandData]) -> List[Tuple[float, float]]:
        if not hands:
            return [self.origin]
        if self.hand_idx is not None and self.hand_idx < len(hands):
            self.origin = hands[self.hand_idx].palm_center_px
            return [self.origin]
        elif len(hands) >= 2:
            origins = [hands[0].palm_center_px, hands[1].palm_center_px]
            self.origin = ((origins[0][0] + origins[1][0]) * 0.5,
                           (origins[0][1] + origins[1][1]) * 0.5)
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
        self._seal_angle += dt * 180.0

        # Dynamic teal wind cast illumination
        if screen_fx:
            screen_fx.set_cast_illumination(0.50, 0.90, 0.80, 0.35)

        for pt in origins:
            # ── Phase 1: ZEPHYR (0.0s - 0.4s) ──
            if t < 0.4:
                self.phase = "ZEPHYR"
                particles.emit_continuous(pt, LEAF_CONFIG, dt, rate=90)
                particles.emit_continuous(pt, DUST_CONFIG, dt, rate=110)
                if audio_engine and t < 0.06:
                    audio_engine.play("wind", "cast")

            # ── Phase 2: EXPANDING_GALE (0.4s - 1.5s) ──
            elif t < 1.5:
                self.phase = "EXPANDING_GALE"
                gale_t = t - 0.4
                r = 25.0 + gale_t * 150.0

                for arm in range(2):
                    a = gale_t * 10.0 + arm * math.pi
                    pos = (pt[0] + math.cos(a) * r, pt[1] + math.sin(a) * r * 0.7)
                    particles.emit(pos, LEAF_CONFIG, count_override=4)
                    particles.emit(pos, DUST_CONFIG, count_override=5)

                self._streak_timer += dt
                if self._streak_timer >= 0.10:
                    self._streak_timer = 0.0
                    particles.emit(pt, WIND_STREAK_CONFIG, count_override=10)

            # ── Phase 3: TORNADO_VORTEX (1.5s - 2.5s) ──
            elif t < 2.5:
                self.phase = "TORNADO_VORTEX"
                tornado_t = t - 1.5

                for level in range(5):
                    h_offset = level * 30.0
                    r = 20.0 + level * 16.0
                    speed = 16.0 + level * 2.0
                    a = tornado_t * speed + level * (math.pi / 2.5)

                    pos = (pt[0] + math.cos(a) * r,
                           pt[1] - h_offset + math.sin(a) * r * 0.25)
                    particles.emit(pos, LEAF_CONFIG,        count_override=3)
                    particles.emit(pos, DUST_CONFIG,        count_override=4)
                    particles.emit(pos, WIND_STREAK_CONFIG, count_override=2)

                if screen_fx:
                    screen_fx.set_heat_distortion(0.35)

            # ── Phase 4: AERO_BLADES_BURST (2.5s - 3.6s) ──
            else:
                if self.phase != "AERO_BLADES_BURST":
                    self.phase = "AERO_BLADES_BURST"
                    particles.emit(pt, LEAF_CONFIG,        count_override=160)
                    particles.emit(pt, DUST_CONFIG,        count_override=180)
                    particles.emit(pt, WIND_STREAK_CONFIG, count_override=90)
                    particles.emit(pt, SHOCKWAVE_CONFIG,   count_override=35)

                    if screen_fx:
                        screen_fx.screen_flash(0.75, 0.95, 0.85, 0.85, duration_s=0.35)
                        screen_fx.camera_shake(intensity=0.025, duration_s=0.4)
                        screen_fx.trigger_lens_flare(0.7)
                    if audio_engine:
                        audio_engine.play("wind", "finish")

    def render(self, renderer: GLRenderer) -> None:
        pass

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Render mythological Anemoi Hurricane Gale Seal."""
        if not self.active:
            return
        origins = self._get_origins(hands)
        t = self.elapsed
        alpha_mult = 1.0 if t < (self.duration - 0.5) else max(0.0, (self.duration - t) / 0.5)

        for pt in origins:
            r = min(1.0, t / 0.5) * 110.0
            MythicRenderer.draw_wind_seal(canvas, pt, r, self._seal_angle, 1.0, alpha_mult)
