"""
Lightning Magic spell implementation for Mythic Gesture Engine.
Gesture: FINGER_POINT / DUAL_POINTS
Phases: CHARGE -> ORB -> STRIKE -> STORM
Supports connecting dual lightning arcs and Raiden Thunder Triquetra Seal.
"""

import random
import math
from typing import Tuple, List, Optional
from spells.base_spell import BaseSpell
from gesture.hand_tracker import HandData
from particles.particle_system import ParticleSystem
from particles.emitter_configs import (
    LIGHTNING_SPARK_CONFIG, LIGHTNING_ORB_CONFIG, PLASMA_CONFIG, THUNDER_SHOCK_CONFIG
)
from renderer.gl_renderer import GLRenderer
from ui.mythic_renderer import MythicRenderer


class LightningSpell(BaseSpell):
    """
    Cinematic Lightning Magic Spell.
    Electric sparks gather at fingertip -> plasma orb -> Raiden Triquetra -> forked bolts -> thunder storm.
    """

    def __init__(self) -> None:
        super().__init__(name="lightning", display_name="Thunder Tempest", duration=3.5)
        self.phase = "CHARGE"
        self._bolt_timer = 0.0
        self._seal_angle = 0.0

    def activate(self, origin: Tuple[float, float], hands: List[HandData],
                 hand_idx: Optional[int] = 0,
                 target_origin: Optional[Tuple[float, float]] = None) -> None:
        super().activate(origin, hands, hand_idx, target_origin)
        self.phase = "CHARGE"
        self._bolt_timer = 0.0
        self._seal_angle = 0.0

    def update(self, dt: float, hands: List[HandData],
               particles: ParticleSystem, audio_engine, screen_fx) -> None:
        super().update(dt, hands, particles, audio_engine, screen_fx)
        if not self.active:
            return

        # Real-time origin update
        if hands:
            if self.hand_idx is not None and self.hand_idx < len(hands):
                self.origin = hands[self.hand_idx].index_tip_px
            elif len(hands) >= 2:
                self.origin = hands[0].index_tip_px
                self.target_origin = hands[1].index_tip_px
            else:
                self.origin = hands[0].index_tip_px

        t = self.elapsed
        self._seal_angle += dt * 160.0

        # Dynamic electric cast illumination
        if screen_fx:
            screen_fx.set_cast_illumination(0.15, 0.70, 1.0, 0.45)

        # ── Phase 1: CHARGE (0.0s - 0.4s) ──
        if t < 0.4:
            self.phase = "CHARGE"
            particles.emit_continuous(self.origin, LIGHTNING_SPARK_CONFIG, dt, rate=220)
            if self.target_origin:
                particles.emit_continuous(self.target_origin, LIGHTNING_SPARK_CONFIG, dt, rate=220)
            if audio_engine and t < 0.06:
                audio_engine.play("lightning", "cast")

        # ── Phase 2: ORB (0.4s - 1.4s) ──
        elif t < 1.4:
            self.phase = "ORB"
            particles.emit_continuous(self.origin, LIGHTNING_ORB_CONFIG,  dt, rate=110)
            particles.emit_continuous(self.origin, LIGHTNING_SPARK_CONFIG, dt, rate=150)
            particles.emit_continuous(self.origin, PLASMA_CONFIG,          dt, rate=60)
            if self.target_origin:
                particles.emit_continuous(self.target_origin, LIGHTNING_ORB_CONFIG,  dt, rate=110)
                particles.emit_continuous(self.target_origin, LIGHTNING_SPARK_CONFIG, dt, rate=150)

            if screen_fx:
                screen_fx.set_chromatic_aberration(0.008)

        # ── Phase 3: STRIKE (1.4s - 2.5s) ──
        elif t < 2.5:
            self.phase = "STRIKE"
            particles.emit_continuous(self.origin, LIGHTNING_SPARK_CONFIG, dt, rate=260)
            if self.target_origin:
                particles.emit_continuous(self.target_origin, LIGHTNING_SPARK_CONFIG, dt, rate=260)

            if audio_engine and (t - dt < 1.4):
                audio_engine.play("lightning", "finish")

            self._bolt_timer += dt
            if self._bolt_timer >= 0.15:
                self._bolt_timer = 0.0
                particles.emit(self.origin, THUNDER_SHOCK_CONFIG, count_override=25)
                if self.target_origin:
                    particles.emit(self.target_origin, THUNDER_SHOCK_CONFIG, count_override=25)

            if screen_fx:
                screen_fx.set_chromatic_aberration(0.018)
                screen_fx.camera_shake(intensity=0.018, duration_s=0.15)
                screen_fx.trigger_lens_flare(0.7)

        # ── Phase 4: STORM (2.5s - 3.5s) ──
        else:
            self.phase = "STORM"
            fade = 1.0 - (t - 2.5) / 1.0
            particles.emit_continuous(self.origin, LIGHTNING_SPARK_CONFIG, dt, rate=int(140 * fade))
            if self.target_origin:
                particles.emit_continuous(self.target_origin, LIGHTNING_SPARK_CONFIG, dt, rate=int(140 * fade))

    def render(self, renderer: GLRenderer) -> None:
        if not self.active or self.phase not in ("ORB", "STRIKE"):
            return

        if self.target_origin is not None:
            # Dual hand: connect lightning bolt directly between both fingertips!
            renderer.set_lightning_points(self.origin, self.target_origin,
                                         color=(0.3, 0.85, 1.0, 1.0), branches=5)
        else:
            # Single hand: ground discharge / sky discharge
            target = (
                self.origin[0] + random.uniform(-180.0, 180.0),
                self.origin[1] + random.uniform(150.0, 320.0),
            )
            renderer.set_lightning_points(self.origin, target,
                                         color=(0.2, 0.8, 1.0, 1.0), branches=4)

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Render mythological Raiden Thunder Triquetra Seal."""
        if not self.active:
            return
        t = self.elapsed
        alpha_mult = 1.0 if t < (self.duration - 0.5) else max(0.0, (self.duration - t) / 0.5)

        r = min(1.0, t / 0.5) * 110.0
        MythicRenderer.draw_lightning_seal(canvas, self.origin, r, self._seal_angle, 1.0, alpha_mult)
        if self.target_origin:
            MythicRenderer.draw_lightning_seal(canvas, self.target_origin, r, -self._seal_angle, 1.0, alpha_mult)
