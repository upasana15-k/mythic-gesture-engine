"""
Screen Effects Manager for Mythic Gesture Engine.
Manages screen shake, flash overlays, dynamic cast illumination, vignette,
chromatic aberration, heat shimmer, and anamorphic lens flares.
"""

import random
from typing import Dict, Tuple


class ScreenEffectsManager:
    """
    Manages per-frame screen post-processing parameters and dynamic mystical lighting.
    """

    def __init__(self) -> None:
        # Camera shake
        self._shake_intensity = 0.0
        self._shake_duration  = 0.0
        self._shake_offset    = (0.0, 0.0)

        # Screen flash (R, G, B, A)
        self._flash_color    = (1.0, 1.0, 1.0, 0.0)
        self._flash_duration = 0.0
        self._flash_elapsed  = 0.0

        # Dynamic cast ambient illumination (R, G, B, intensity)
        self._ambient_light = (0.0, 0.0, 0.0, 0.0)

        # Vignette intensity [0, 1]
        self._vignette = 0.15

        # Chromatic aberration amount [0, 0.03]
        self._chroma = 0.0

        # Heat distortion amount [0, 1]
        self._heat = 0.0

        # Anamorphic lens flare streak intensity [0, 1]
        self._flare_intensity = 0.0

    def camera_shake(self, intensity: float = 0.015, duration_s: float = 0.3) -> None:
        """Trigger camera shake."""
        self._shake_intensity = max(self._shake_intensity, intensity)
        self._shake_duration  = max(self._shake_duration, duration_s)

    def screen_flash(self, r: float, g: float, b: float, a: float = 0.8, duration_s: float = 0.25) -> None:
        """Trigger screen flash overlay."""
        self._flash_color    = (r, g, b, a)
        self._flash_duration = duration_s
        self._flash_elapsed  = 0.0

    def set_cast_illumination(self, r: float, g: float, b: float, intensity: float = 0.3) -> None:
        """Set dynamic ambient illumination from active spells."""
        self._ambient_light = (r, g, b, min(1.0, intensity))

    def set_vignette(self, intensity: float) -> None:
        self._vignette = max(0.1, min(1.0, intensity))

    def set_chromatic_aberration(self, amount: float) -> None:
        self._chroma = max(0.0, min(0.03, amount))

    def set_heat_distortion(self, amount: float) -> None:
        self._heat = max(0.0, min(1.0, amount))

    def trigger_lens_flare(self, intensity: float = 0.5) -> None:
        self._flare_intensity = max(self._flare_intensity, intensity)

    def update(self, dt: float) -> Dict[str, any]:
        """
        Advance effects and return uniform dict for GL program.
        """
        # Camera shake decay
        if self._shake_duration > 0:
            self._shake_duration -= dt
            dx = random.uniform(-self._shake_intensity, self._shake_intensity)
            dy = random.uniform(-self._shake_intensity, self._shake_intensity)
            self._shake_offset = (dx, dy)
            if self._shake_duration <= 0:
                self._shake_intensity = 0.0
                self._shake_offset = (0.0, 0.0)

        # Screen flash decay
        flash_alpha = 0.0
        if self._flash_duration > 0:
            self._flash_elapsed += dt
            frac = min(1.0, self._flash_elapsed / self._flash_duration)
            flash_alpha = self._flash_color[3] * (1.0 - frac)
            if frac >= 1.0:
                self._flash_duration = 0.0

        # Slow decay of continuous effects
        self._vignette = max(0.15, self._vignette * (1.0 - dt * 1.0))
        self._chroma   *= (1.0 - dt * 2.0)
        self._heat     *= (1.0 - dt * 1.8)
        self._flare_intensity *= (1.0 - dt * 2.5)

        # Ambient light decay
        amb_r, amb_g, amb_b, amb_i = self._ambient_light
        amb_i = max(0.0, amb_i - dt * 0.8)
        self._ambient_light = (amb_r, amb_g, amb_b, amb_i)

        return {
            "u_shake_offset": self._shake_offset,
            "u_flash_color":  (self._flash_color[0], self._flash_color[1], self._flash_color[2], flash_alpha),
            "u_ambient_light": self._ambient_light,
            "u_vignette":     self._vignette,
            "u_chroma":       self._chroma,
            "u_heat":         self._heat,
            "u_flare":        self._flare_intensity,
        }
