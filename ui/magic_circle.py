"""
Procedural Magic Rune Circle drawer for Mythic Gesture Engine.
Dispatches to element-specific mythological sacred geometry mandalas (Doctor Strange / Elden Ring style)
with charging progress arcs and orbital energy nodes.
"""

import math
import cv2
import numpy as np
from typing import Tuple, Optional
from ui.mythic_renderer import MythicRenderer
from ui.flower_renderer import FlowerRenderer


def draw_magic_circle(image: np.ndarray,
                      center: Tuple[float, float],
                      radius: float,
                      angle_deg: float,
                      progress: float,
                      color_rgba: Tuple[int, int, int, int] = (255, 200, 120, 255),
                      gesture_name: Optional[str] = None) -> None:
    """
    Draw a multi-ring mythological sacred geometry rune seal customized per gesture.
    """
    cx, cy = int(center[0]), int(center[1])
    r = int(radius)
    if r < 10:
        return

    # Dispatch to dedicated element seal if recognized
    if gesture_name in ("FIST", "DUAL_FISTS"):
        MythicRenderer.draw_fire_seal(image, center, radius, angle_deg, progress)
    elif gesture_name in ("POINT", "DUAL_POINTS"):
        MythicRenderer.draw_lightning_seal(image, center, radius, angle_deg, progress)
    elif gesture_name in ("PEACE", "DUAL_PEACE"):
        MythicRenderer.draw_ice_seal(image, center, radius, angle_deg, progress)
    elif gesture_name in ("PALM", "LOTUS", "DUAL_PALMS"):
        FlowerRenderer.draw_floral_rune_circle(image, center, radius, math.radians(angle_deg * 0.4))
        bloom_r = int(radius * (0.3 + 0.7 * max(0.2, progress)))
        FlowerRenderer.draw_hd_blooming_lotus(image, center, bloom_r, max(0.2, progress), math.radians(angle_deg * 0.5))
    elif gesture_name in ("THUMB", "SHAKA"):
        MythicRenderer.draw_shadow_seal(image, center, radius, angle_deg, progress)
    elif gesture_name == "GUN":
        MythicRenderer.draw_water_seal(image, center, radius, angle_deg, progress)
    elif gesture_name == "THREE":
        MythicRenderer.draw_wind_seal(image, center, radius, angle_deg, progress)
    else:
        # Universal Sacred Geometry Mandala
        rad = math.radians(angle_deg)
        rad_inv = math.radians(-angle_deg * 1.6)

        cv2.circle(image, (cx, cy), r + 8, (color_rgba[0], color_rgba[1], color_rgba[2], 50), 3, cv2.LINE_AA)
        cv2.circle(image, (cx, cy), r, color_rgba, 2, cv2.LINE_AA)
        cv2.circle(image, (cx, cy), int(r * 0.72), color_rgba, 1, cv2.LINE_AA)

        for i in range(16):
            a = rad + i * (math.pi / 8.0)
            p1 = (int(cx + (r - 5) * math.cos(a)), int(cy + (r - 5) * math.sin(a)))
            p2 = (int(cx + (r + 5) * math.cos(a)), int(cy + (r + 5) * math.sin(a)))
            cv2.line(image, p1, p2, color_rgba, 1, cv2.LINE_AA)

        # Hexagram
        for offset in (0.0, math.pi):
            pts = []
            for i in range(3):
                a = rad + offset + i * (2 * math.pi / 3.0)
                px = int(cx + int(r * 0.72) * math.cos(a))
                py = int(cy + int(r * 0.72) * math.sin(a))
                pts.append((px, py))
            cv2.polylines(image, [np.array(pts, np.int32).reshape((-1, 1, 2))],
                          True, color_rgba, 1, cv2.LINE_AA)

        cv2.circle(image, (cx, cy), 8, (color_rgba[0], color_rgba[1], color_rgba[2], 120), -1, cv2.LINE_AA)
        cv2.circle(image, (cx, cy), 4, (255, 255, 255, 240), -1, cv2.LINE_AA)

    # Charging Arc Ring (Bright neon white charging sweep)
    if progress > 0.0:
        start_angle = -90
        end_angle = start_angle + int(360 * progress)
        cv2.ellipse(image, (cx, cy), (r + 5, r + 5), 0, start_angle, end_angle,
                    (255, 255, 255, 180), 5, cv2.LINE_AA)
        cv2.ellipse(image, (cx, cy), (r + 5, r + 5), 0, start_angle, end_angle,
                    (255, 255, 255, 255), 2, cv2.LINE_AA)
        tip_rad = math.radians(end_angle)
        tip_pt = (int(cx + (r + 5) * math.cos(tip_rad)), int(cy + (r + 5) * math.sin(tip_rad)))
        cv2.circle(image, tip_pt, 6, (255, 255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(image, tip_pt, 9, color_rgba, 2, cv2.LINE_AA)
