"""
Shadow Magic spell implementation for Mythic Gesture Engine.
Gesture: THUMBS_UP / SHAKA
Phases: DARK_MIASMA -> VOID_COLLAPSE -> SHADOW_TENDRILS -> ECLIPSE_NOVA
Fast, precise eclipse void with Gravitational Singularity Seal.
"""

import math
from typing import Tuple, List, Optional
from spells.base_spell import BaseSpell
from gesture.hand_tracker import HandData
from particles.particle_system import ParticleSystem
from particles.emitter_configs import (
    SHADOW_CONFIG, DARK_ENERGY_CONFIG, VOID_RING_CONFIG, SHOCKWAVE_CONFIG
)
from renderer.gl_renderer import GLRenderer
from ui.mythic_renderer import MythicRenderer


class ShadowSpell(BaseSpell):
    """
    Cinematic Shadow Magic Spell.
    Dark miasma gathers -> gravitational void collapse -> whipping shadow tendrils -> eclipse supernova explosion.
    """

    def __init__(self) -> None:
        super().__init__(name="shadow", display_name="Eclipse Void", duration=3.6)
        self.phase = "DARK_MIASMA"
        self._ring_timer = 0.0
        self._seal_angle = 0.0

    def activate(self, origin: Tuple[float, float], hands: List[HandData],
                 hand_idx: Optional[int] = 0,
                 target_origin: Optional[Tuple[float, float]] = None) -> None:
        super().activate(origin, hands, hand_idx, target_origin)
        self.phase = "DARK_MIASMA"
        self._ring_timer = 0.0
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
        self._seal_angle += dt * 140.0

        # Dynamic void purple cast illumination
        if screen_fx:
            screen_fx.set_cast_illumination(0.65, 0.10, 0.85, 0.45)

        for pt in origins:
            # ── Phase 1: DARK_MIASMA (0.0s - 0.4s) ──
            if t < 0.4:
                self.phase = "DARK_MIASMA"
                particles.emit_continuous(pt, SHADOW_CONFIG,      dt, rate=110)
                particles.emit_continuous(pt, DARK_ENERGY_CONFIG, dt, rate=90)
                if audio_engine and t < 0.06:
                    audio_engine.play("shadow", "cast")

            # ── Phase 2: VOID_COLLAPSE (0.4s - 1.5s) ──
            elif t < 1.5:
                self.phase = "VOID_COLLAPSE"
                collapse_t = t - 0.4

                for arm in range(3):
                    angle_base = arm * (2.0 * math.pi / 3.0)
                    for i in range(4):
                        frac = i / 3.0
                        r = max(10.0, 80.0 * (1.0 - frac) - collapse_t * 20.0)
                        a = angle_base + collapse_t * 12.0 + frac * 2.0
                        pos = (pt[0] + math.cos(a) * r, pt[1] + math.sin(a) * r)
                        particles.emit(pos, DARK_ENERGY_CONFIG, count_override=3)
                        particles.emit(pos, SHADOW_CONFIG,      count_override=2)

                self._ring_timer += dt
                if self._ring_timer >= 0.22:
                    self._ring_timer = 0.0
                    particles.emit(pt, VOID_RING_CONFIG, count_override=15)

                if screen_fx:
                    screen_fx.set_chromatic_aberration(0.008)
                    screen_fx.set_vignette(min(0.7, 0.3 + collapse_t * 0.4))

            # ── Phase 3: SHADOW_TENDRILS (1.5s - 2.5s) ──
            elif t < 2.5:
                self.phase = "SHADOW_TENDRILS"
                tendril_t = t - 1.5

                for arm in range(4):
                    base_angle = arm * (math.pi / 2.0) + tendril_t * 8.0
                    for segment in range(6):
                        frac = (segment + 1) / 6.0
                        wave = math.sin(tendril_t * 14.0 + segment * 0.8) * (18.0 * frac)
                        r = 40.0 + frac * 140.0
                        a = base_angle + frac * 1.2
                        pos = (
                            pt[0] + math.cos(a) * r - math.sin(a) * wave,
                            pt[1] + math.sin(a) * r + math.cos(a) * wave
                        )
                        particles.emit(pos, DARK_ENERGY_CONFIG, count_override=2)
                        particles.emit(pos, SHADOW_CONFIG,      count_override=2)

                if screen_fx:
                    screen_fx.set_chromatic_aberration(0.016)

            # ── Phase 4: ECLIPSE_NOVA (2.5s - 3.6s) ──
            else:
                if self.phase != "ECLIPSE_NOVA":
                    self.phase = "ECLIPSE_NOVA"
                    particles.emit(pt, DARK_ENERGY_CONFIG, count_override=160)
                    particles.emit(pt, SHADOW_CONFIG,      count_override=200)
                    particles.emit(pt, VOID_RING_CONFIG,   count_override=40)
                    particles.emit(pt, SHOCKWAVE_CONFIG,   count_override=30)

                    if screen_fx:
                        screen_fx.screen_flash(0.4, 0.05, 0.6, 0.95, duration_s=0.4)
                        screen_fx.camera_shake(intensity=0.025, duration_s=0.45)
                        screen_fx.trigger_lens_flare(0.85)
                    if audio_engine:
                        audio_engine.play("shadow", "finish")

    def render(self, renderer: GLRenderer) -> None:
        pass

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Render mythological Gravitational Singularity Seal."""
        if not self.active:
            return
        origins = self._get_origins(hands)
        t = self.elapsed
        alpha_mult = 1.0 if t < (self.duration - 0.5) else max(0.0, (self.duration - t) / 0.5)

        for pt in origins:
            r = min(1.0, t / 0.5) * 115.0
            MythicRenderer.draw_shadow_seal(canvas, pt, r, self._seal_angle, 1.0, alpha_mult)
