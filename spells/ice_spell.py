"""
Ice Magic spell implementation for Mythic Gesture Engine.
Gesture: PEACE_SIGN / DUAL_PEACE
Phases: FLURRY -> CRYSTAL_ORBIT -> GLACIAL_SPIKES -> BLIZZARD_SHATTER
Fast, precise glacial blizzard with Glacial Snowflake Mandala.
"""

import math
from typing import Tuple, List, Optional
from spells.base_spell import BaseSpell
from gesture.hand_tracker import HandData
from particles.particle_system import ParticleSystem
from particles.emitter_configs import (
    SNOW_CONFIG, ICE_CRYSTAL_CONFIG, ICE_SHARD_CONFIG, SHOCKWAVE_CONFIG
)
from renderer.gl_renderer import GLRenderer
from ui.mythic_renderer import MythicRenderer


class IceSpell(BaseSpell):
    """
    Cinematic Ice Magic Spell.
    Glacial flurry -> rotating diamond crystal vortex -> hexagonal ice spears -> blizzard shatter supernova.
    """

    def __init__(self) -> None:
        super().__init__(name="ice", display_name="Glacial Blizzard", duration=3.6)
        self.phase = "FLURRY"
        self._pulse_timer = 0.0
        self._seal_angle = 0.0

    def activate(self, origin: Tuple[float, float], hands: List[HandData],
                 hand_idx: Optional[int] = 0,
                 target_origin: Optional[Tuple[float, float]] = None) -> None:
        super().activate(origin, hands, hand_idx, target_origin)
        self.phase = "FLURRY"
        self._pulse_timer = 0.0
        self._seal_angle = 0.0

    def _get_origins(self, hands: List[HandData]) -> List[Tuple[float, float]]:
        if not hands:
            return [self.origin]
        if self.hand_idx is not None and self.hand_idx < len(hands):
            h = hands[self.hand_idx]
            p_idx = h.tip_px(8)
            p_mid = h.tip_px(12)
            self.origin = ((p_idx[0] + p_mid[0]) * 0.5, (p_idx[1] + p_mid[1]) * 0.5)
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
        self._seal_angle += dt * 100.0

        # Dynamic cyan frost cast illumination
        if screen_fx:
            screen_fx.set_cast_illumination(0.25, 0.75, 1.0, 0.35)

        for pt in origins:
            # ── Phase 1: FLURRY (0.0s - 0.5s) ──
            if t < 0.5:
                self.phase = "FLURRY"
                particles.emit_continuous(pt, SNOW_CONFIG,        dt, rate=120)
                particles.emit_continuous(pt, ICE_CRYSTAL_CONFIG, dt, rate=80)
                if audio_engine and t < 0.06:
                    audio_engine.play("ice", "cast")

            # ── Phase 2: CRYSTAL_ORBIT (0.5s - 1.5s) ──
            elif t < 1.5:
                self.phase = "CRYSTAL_ORBIT"
                particles.emit_continuous(pt, SNOW_CONFIG,        dt, rate=130)
                particles.emit_continuous(pt, ICE_CRYSTAL_CONFIG, dt, rate=110)

                vortex_t = t - 0.5
                for ring in range(2):
                    r = 30.0 + ring * 22.0
                    dir_sign = 1.0 if ring == 0 else -1.0
                    for i in range(4):
                        a = vortex_t * 11.0 * dir_sign + i * (math.pi / 2.0)
                        pos = (pt[0] + math.cos(a) * r, pt[1] + math.sin(a) * r)
                        particles.emit(pos, ICE_CRYSTAL_CONFIG, count_override=3)
                        particles.emit(pos, ICE_SHARD_CONFIG,   count_override=2)

                if screen_fx:
                    screen_fx.set_chromatic_aberration(0.005)
                    screen_fx.set_vignette(min(0.5, vortex_t * 0.5))

            # ── Phase 3: GLACIAL_SPIKES (1.5s - 2.5s) ──
            elif t < 2.5:
                self.phase = "GLACIAL_SPIKES"
                spike_t = t - 1.5

                r_spike = 35.0 + spike_t * 160.0
                for i in range(6):
                    a = i * (math.pi / 3.0) + spike_t * 2.0
                    pos = (pt[0] + math.cos(a) * r_spike, pt[1] + math.sin(a) * r_spike)
                    particles.emit(pos, ICE_CRYSTAL_CONFIG, count_override=5)
                    particles.emit(pos, ICE_SHARD_CONFIG,   count_override=6)

                self._pulse_timer += dt
                if self._pulse_timer >= 0.25:
                    self._pulse_timer = 0.0
                    particles.emit(pt, SHOCKWAVE_CONFIG, count_override=18)

                if screen_fx:
                    screen_fx.set_vignette(0.7)

            # ── Phase 4: BLIZZARD_SHATTER (2.5s - 3.6s) ──
            else:
                if self.phase != "BLIZZARD_SHATTER":
                    self.phase = "BLIZZARD_SHATTER"
                    particles.emit(pt, ICE_CRYSTAL_CONFIG, count_override=180)
                    particles.emit(pt, ICE_SHARD_CONFIG,   count_override=200)
                    particles.emit(pt, SNOW_CONFIG,        count_override=150)
                    particles.emit(pt, SHOCKWAVE_CONFIG,   count_override=45)

                    if screen_fx:
                        screen_fx.screen_flash(0.7, 0.92, 1.0, 0.95, duration_s=0.4)
                        screen_fx.camera_shake(intensity=0.028, duration_s=0.45)
                        screen_fx.trigger_lens_flare(0.75)
                    if audio_engine:
                        audio_engine.play("ice", "finish")

    def render(self, renderer: GLRenderer) -> None:
        pass

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Render mythological Glacial Snowflake Mandala over the hands."""
        if not self.active:
            return
        origins = self._get_origins(hands)
        t = self.elapsed
        alpha_mult = 1.0 if t < (self.duration - 0.5) else max(0.0, (self.duration - t) / 0.5)

        for pt in origins:
            r = min(1.0, t / 0.5) * 115.0
            MythicRenderer.draw_ice_seal(canvas, pt, r, self._seal_angle, 1.0, alpha_mult)
