"""
Real-time Cinematic Color Grader for Mythic Gesture Engine.
Dynamically transforms the live camera feed into distinct mythological realms
based on the active elemental spell school (Fire, Lightning, Ice, Nature, Shadow, Water, Wind).
Uses fast vectorized color matrix and gamma/contrast curves with smooth cross-fading.
"""

import cv2
import numpy as np
from typing import Dict, Optional, Tuple
from utils.logger import get_logger

logger = get_logger(__name__)


class CinematicColorGrader:
    """
    Applies per-element mythological color grading to the camera background in real time.
    Seamlessly interpolates between neutral and active elemental color profiles.
    """

    def __init__(self, transition_speed: float = 2.5) -> None:
        self._transition_speed = transition_speed  # Rate of transition per second
        self._current_factor = 0.0                # Current blend weight [0.0 (neutral) to 1.0 (full grade)]
        self._current_preset_name = "neutral"
        self._target_preset_name = "neutral"

        # Current interpolated color transformation parameters
        # (r_gain, g_gain, b_gain, contrast, brightness, saturation, tint_bgr)
        self._current_params = np.array([1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0], dtype=np.float32)

        # Preset definitions:
        # [R_gain, G_gain, B_gain, contrast, brightness, saturation, tint_B, tint_G, tint_R]
        self._presets: Dict[str, np.ndarray] = {
            "neutral": np.array([1.02, 1.0, 0.98, 1.08, 2.0, 1.05, 0.0, 0.0, 0.0], dtype=np.float32),

            # 🔥 Fire: Solar Phoenix Realm (Warm ember red, gold solar gain, crushed cold blues)
            "fire": np.array([1.35, 1.08, 0.65, 1.25, 6.0, 1.30, -10.0, 8.0, 32.0], dtype=np.float32),

            # ⚡ Lightning: Raiden Tempest Realm (High-contrast electric cyan/blue, desaturated reds)
            "lightning": np.array([0.70, 1.15, 1.45, 1.35, 8.0, 1.20, 35.0, 20.0, -15.0], dtype=np.float32),

            # ❄️ Ice: Glacial Blizzard Realm (Cold arctic cyan, frosty exposure, reduced red)
            "ice": np.array([0.65, 1.10, 1.40, 1.20, 12.0, 1.10, 30.0, 15.0, -20.0], dtype=np.float32),

            # 🌸 Nature: Yggdrasil Bloom Realm (Lush mystical emerald greens and warm golden sunlight)
            "flower": np.array([1.10, 1.32, 0.85, 1.18, 5.0, 1.35, -5.0, 28.0, 12.0], dtype=np.float32),

            # 🌑 Shadow: Eclipse Void Realm (Deep cosmic purple, heavy shadow crush, void desaturation)
            "shadow": np.array([1.15, 0.60, 1.35, 1.45, -12.0, 0.75, 25.0, -15.0, 18.0], dtype=np.float32),

            # 💧 Water: Leviathan Torrent Realm (Deep oceanic azure & marine teal luminescence)
            "water": np.array([0.70, 1.18, 1.38, 1.22, 4.0, 1.25, 32.0, 18.0, -12.0], dtype=np.float32),

            # 🌀 Wind: Anemoi Cyclone Realm (Ethereal silver gale & pale aeromancy cyan)
            "wind": np.array([0.90, 1.15, 1.25, 1.15, 10.0, 0.90, 18.0, 15.0, -5.0], dtype=np.float32),
        }

        # Fast precomputed CLAHE filter for rich base clarity
        self._clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))

    def update(self, dt: float, active_spell_name: Optional[str]) -> None:
        """Advance color grading transitions toward the target elemental preset."""
        # Determine target preset
        target_name = "neutral"
        if active_spell_name:
            # Map spell name to preset
            name_lower = active_spell_name.lower()
            for key in self._presets:
                if key != "neutral" and key in name_lower:
                    target_name = key
                    break

        self._target_preset_name = target_name
        target_params = self._presets.get(target_name, self._presets["neutral"])

        # Smooth exponential approach towards target preset parameters
        alpha = min(1.0, dt * self._transition_speed)
        self._current_params += (target_params - self._current_params) * alpha

    def apply(self, bgr_frame: np.ndarray, dt: float, active_spell_name: Optional[str]) -> np.ndarray:
        """
        Apply real-time cinematic environment color grading directly to the camera frame.
        """
        self.update(dt, active_spell_name)

        r_g, g_g, b_g, contrast, bright, sat, tint_b, tint_g, tint_r = self._current_params

        # Step 1: Base luminance enhancement via fast CLAHE in LAB space
        try:
            lab = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            l_enh = self._clahe.apply(l)
            graded = cv2.cvtColor(cv2.merge((l_enh, a, b)), cv2.COLOR_LAB2BGR).astype(np.float32)
        except Exception:
            graded = bgr_frame.astype(np.float32)

        # Step 2: Channel gains (RGB/BGR elemental shift)
        # Note: graded is in BGR format: index 0 is Blue, index 1 is Green, index 2 is Red
        graded[:, :, 0] *= b_g
        graded[:, :, 1] *= g_g
        graded[:, :, 2] *= r_g

        # Step 3: Contrast & Brightness curve
        if contrast != 1.0 or bright != 0.0:
            graded = (graded - 128.0) * contrast + 128.0 + bright

        # Step 4: Elemental Ambient Tint
        if tint_b != 0.0:
            graded[:, :, 0] += tint_b
        if tint_g != 0.0:
            graded[:, :, 1] += tint_g
        if tint_r != 0.0:
            graded[:, :, 2] += tint_r

        # Step 5: Saturation adjustment in HSV if sat != 1.0
        graded = np.clip(graded, 0, 255).astype(np.uint8)
        if abs(sat - 1.0) > 0.02:
            try:
                hsv = cv2.cvtColor(graded, cv2.COLOR_BGR2HSV).astype(np.float32)
                hsv[:, :, 1] = np.clip(hsv[:, :, 1] * sat, 0, 255)
                graded = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
            except Exception:
                pass

        return graded
