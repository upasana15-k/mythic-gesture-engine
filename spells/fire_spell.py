"""
Fire Magic spell implementation for Mythic Gesture Engine.
Gesture: CLOSED_FIST / DUAL_FISTS
Phases: IGNITE -> FIREBALL -> FLAME_CIRCLE -> PHOENIX -> SUPERNOVA
Supports single-hand tracking, dual-fist meteor cataclysm, and Solar Phoenix Seal.
"""

import math
import random
from typing import Tuple, List, Optional
from spells.base_spell import BaseSpell
from gesture.hand_tracker import HandData
from particles.particle_system import ParticleSystem
from particles.emitter_configs import (
    FIRE_CONFIG, EMBER_CONFIG, SMOKE_CONFIG, CORE_FIRE_CONFIG, SHOCKWAVE_CONFIG
)
from renderer.gl_renderer import GLRenderer
from ui.mythic_renderer import MythicRenderer


class FireSpell(BaseSpell):
    """
    Cinematic Fire Magic Spell.
    Fast, precise, high-velocity flame burst, Solar Phoenix Seal, and phoenix wings.
    """

    def __init__(self) -> None:
        super().__init__(name="fire", display_name="Inferno Phoenix", duration=3.8)
        self.phase = "IGNITE"
        self._shockwave_timer = 0.0
        self._seal_angle = 0.0

    def activate(self, origin: Tuple[float, float], hands: List[HandData],
                 hand_idx: Optional[int] = 0,
                 target_origin: Optional[Tuple[float, float]] = None) -> None:
        super().activate(origin, hands, hand_idx, target_origin)
        self.phase = "IGNITE"
        self._shockwave_timer = 0.0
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
        self._seal_angle += dt * 120.0

        # Dynamic fiery cast illumination
        if screen_fx:
            screen_fx.set_cast_illumination(1.0, 0.45, 0.05, 0.40)

        for pt in origins:
            # ── Phase 1: IGNITE (0.0s - 0.4s) ──
            if t < 0.4:
                self.phase = "IGNITE"
                particles.emit_continuous(pt, EMBER_CONFIG, dt, rate=200)
                particles.emit_continuous(pt, CORE_FIRE_CONFIG, dt, rate=80)
                if audio_engine and t < 0.06:
                    audio_engine.play("fire", "cast")

            # ── Phase 2: FIREBALL VORTEX (0.4s - 1.5s) ──
            elif t < 1.5:
                self.phase = "FIREBALL"
                particles.emit_continuous(pt, FIRE_CONFIG,      dt, rate=260)
                particles.emit_continuous(pt, EMBER_CONFIG,     dt, rate=120)
                particles.emit_continuous(pt, CORE_FIRE_CONFIG, dt, rate=80)

                # Triple helix spinning embers
                for i in range(3):
                    a = (t - 0.4) * 16.0 + i * (2 * math.pi / 3)
                    r = 30.0 + math.sin(t * 12.0) * 15.0
                    pos = (pt[0] + math.cos(a) * r, pt[1] + math.sin(a) * r)
                    particles.emit(pos, EMBER_CONFIG,     count_override=6)
                    particles.emit(pos, CORE_FIRE_CONFIG, count_override=3)

                if screen_fx:
                    screen_fx.set_heat_distortion(0.5)

            # ── Phase 3: FLAME CIRCLE (1.5s - 2.5s) ──
            elif t < 2.5:
                self.phase = "FLAME_CIRCLE"
                ring_t = t - 1.5
                r = 40.0 + ring_t * 160.0

                for i in range(8):
                    a = ring_t * 8.0 + i * (math.pi / 4.0)
                    pos = (pt[0] + math.cos(a) * r, pt[1] + math.sin(a) * r)
                    particles.emit(pos, FIRE_CONFIG,  count_override=5)
                    particles.emit(pos, EMBER_CONFIG, count_override=6)

                self._shockwave_timer += dt
                if self._shockwave_timer >= 0.2:
                    self._shockwave_timer = 0.0
                    particles.emit(pt, SHOCKWAVE_CONFIG, count_override=20)

                if screen_fx:
                    screen_fx.set_heat_distortion(0.8)
                    screen_fx.camera_shake(intensity=0.008, duration_s=0.1)

            # ── Phase 4: PHOENIX WINGS (2.5s - 3.2s) ──
            elif t < 3.2:
                self.phase = "PHOENIX"
                wing_t = t - 2.5
                wing_span = 240.0 * (wing_t / 0.7)

                for i in range(12):
                    frac = (i + 1) / 12.0
                    curve_y = math.sin(frac * math.pi) * 85.0
                    flap = math.sin(wing_t * 10.0 + frac * math.pi) * 15.0

                    particles.emit((pt[0] + frac * wing_span, pt[1] - curve_y + flap), FIRE_CONFIG, count_override=4)
                    particles.emit((pt[0] - frac * wing_span, pt[1] - curve_y + flap), FIRE_CONFIG, count_override=4)

                particles.emit_continuous(pt, CORE_FIRE_CONFIG, dt, rate=120)

            # ── Phase 5: SUPERNOVA (3.2s - 3.8s) ──
            else:
                if self.phase != "EXPLOSION":
                    self.phase = "EXPLOSION"
                    particles.emit(pt, CORE_FIRE_CONFIG, count_override=180)
                    particles.emit(pt, EMBER_CONFIG,     count_override=200)
                    particles.emit(pt, FIRE_CONFIG,      count_override=150)
                    particles.emit(pt, SHOCKWAVE_CONFIG, count_override=40)

                    if screen_fx:
                        screen_fx.screen_flash(1.0, 0.55, 0.05, 0.95, duration_s=0.4)
                        screen_fx.camera_shake(intensity=0.028, duration_s=0.45)
                        screen_fx.trigger_lens_flare(0.8)
                    if audio_engine:
                        audio_engine.play("fire", "finish")

    def render(self, renderer: GLRenderer) -> None:
        pass

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Render mythological Solar Phoenix Mandala over the hands."""
        if not self.active:
            return
        origins = self._get_origins(hands)
        t = self.elapsed
        alpha_mult = 1.0 if t < (self.duration - 0.6) else max(0.0, (self.duration - t) / 0.6)

        for pt in origins:
            r = min(1.0, t / 0.6) * 120.0
            MythicRenderer.draw_fire_seal(canvas, pt, r, self._seal_angle, 1.0, alpha_mult)
