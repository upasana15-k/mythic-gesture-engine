"""
Fantasy HUD Overlay for Mythic Gesture Engine.
Renders UI elements, neon hand skeleton overlays, and magic rune circles onto an RGBA frame.

Enhancements v2:
  - Spell icon wheel with per-spell cooldown arc indicators
  - Color-coded hand skeleton (changes by detected gesture)
  - Animated hold-progress ring around palm
  - Gesture confidence bar with gradient coloring
  - Current gesture name popup animation
"""

import math
import cv2
import numpy as np
from typing import Optional, List, Tuple, Dict
from gesture.hand_tracker import HandData
from gesture.recognizer import GestureResult
from ui.magic_circle import draw_magic_circle

# Hand skeleton connections
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),        # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),        # Index
    (0, 9), (9, 10), (10, 11), (11, 12),   # Middle
    (0, 13), (13, 14), (14, 15), (15, 16), # Ring
    (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
    (5, 9), (9, 13), (13, 17)              # Palm cross-connects
]

FINGERTIPS = [4, 8, 12, 16, 20]

# Gesture → color mapping (BGR, A) — single-hand and dual-hand combos
GESTURE_COLORS: Dict[str, Tuple[int, int, int]] = {
    "CLOSED_FIST":   (80,  120, 255),   # orange-red (Fire)
    "FINGER_POINT":  (255, 220, 50),    # electric yellow (Lightning)
    "PEACE_SIGN":    (255, 230, 180),   # ice blue (Ice)
    "THREE_FINGERS": (180, 255, 220),   # teal (Wind)
    "OPEN_PALM":     (120, 255, 160),   # nature green (Bloom)
    "THUMBS_UP":     (160, 50,  200),   # deep purple (Shadow)
    "GUN_SIGN":      (255, 180, 60),    # ocean blue (Water)
    "SHAKA":         (255, 255, 180),   # golden
    "LOTUS":         (200, 140, 255),   # pink lotus
    "DUAL_POINTS":   (200, 255, 80),    # twin lightning (bright green-yellow)
    "DUAL_FISTS":    (60,  80,  255),   # dual inferno (deep red)
    "DUAL_PEACE":    (230, 250, 255),   # absolute zero (ice white)
    "DUAL_PALMS":    (180, 255, 200),   # solar nova (bright green)
}

# Spell icon labels — single hand row
SPELL_SLOTS = [
    ("🔥", "CLOSED_FIST",   "Fist"),
    ("⚡", "FINGER_POINT",  "Point"),
    ("❄️", "PEACE_SIGN",    "Peace"),
    ("🌀", "THREE_FINGERS", "Three"),
    ("🌸", "OPEN_PALM",     "Palm"),
    ("🌑", "THUMBS_UP",     "Thumb"),
    ("💧", "GUN_SIGN",      "Gun"),
    ("✨", "SHAKA",         "Shaka"),
]

# Dual-hand combo slots (shown above single slots when 2 hands detected)
DUAL_SPELL_SLOTS = [
    ("⚡⚡", "DUAL_POINTS",  "Twin Arc"),
    ("🔥🔥", "DUAL_FISTS",  "Meteor"),
    ("❄️❄️", "DUAL_PEACE",  "AbsZero"),
    ("🌸🌸", "DUAL_PALMS",  "Solar"),
    ("👐",   "LOTUS",       "Lotus"),
]


class HUD:
    """
    Renders fantasy HUD elements, hand skeletons, and magic rune circles into an RGBA frame.
    """

    def __init__(self, width: int = 1280, height: int = 720) -> None:
        self.width  = width
        self.height = height
        self._circle_angle = 0.0
        self._pulse_timer  = 0.0
        self._spell_popup_timer = 0.0
        self._spell_popup_name  = ""

    def render(self,
               fps: float,
               gesture_result: Optional[GestureResult],
               current_spell_name: Optional[str],
               hands: List[HandData],
               dt: float,
               recognizer=None,
               spell_manager=None) -> np.ndarray:
        """
        Generate RGBA frame with all HUD overlays, botanical magic overlays, and neon hand skeletons.
        """
        hud_frame = np.zeros((self.height, self.width, 4), dtype=np.uint8)
        self._circle_angle  += dt * 90.0   # 90 deg/sec rotation
        self._pulse_timer   += dt

        # Update spell popup timer
        if current_spell_name and current_spell_name != self._spell_popup_name:
            self._spell_popup_name  = current_spell_name
            self._spell_popup_timer = 1.8
        if self._spell_popup_timer > 0:
            self._spell_popup_timer -= dt

        # Draw active spell high-definition botanical overlays (blooming lotus, living vines, sacred runes)
        if spell_manager is not None:
            spell_manager.draw_overlay(hud_frame, hands)

        # Determine gesture color
        gest_color = (255, 200, 100)
        if gesture_result:
            gest_color = GESTURE_COLORS.get(gesture_result.gesture_name, (255, 200, 100))

        # ── 1. Glowing neon hand skeleton ──────────────────────────────────
        for hand in hands:
            pts = hand.landmarks_px.astype(int)

            # Draw bones with gesture-based color
            bone_color = (*gest_color, 180)
            for p1_idx, p2_idx in HAND_CONNECTIONS:
                p1 = tuple(pts[p1_idx])
                p2 = tuple(pts[p2_idx])
                # Thick glow pass
                cv2.line(hud_frame, p1, p2, (*gest_color, 50), 5, cv2.LINE_AA)
                # Sharp line pass
                cv2.line(hud_frame, p1, p2, bone_color, 1, cv2.LINE_AA)

            # Draw joint nodes
            for idx, pt in enumerate(pts):
                p = tuple(pt)
                if idx in FINGERTIPS:
                    # Glowing fingertip ring
                    cv2.circle(hud_frame, p, 8, (*gest_color, 60),  -1, cv2.LINE_AA)
                    cv2.circle(hud_frame, p, 5, (255, 255, 255, 230), -1, cv2.LINE_AA)
                else:
                    cv2.circle(hud_frame, p, 3, (*gest_color, 200), -1, cv2.LINE_AA)

            # ── Magic circle at palm ──
            center = hand.palm_center_px
            progress = gesture_result.hold_progress if gesture_result else 0.0

            # Pulse radius during charging
            pulse = 1.0 + math.sin(self._pulse_timer * 8.0) * 0.04 * progress
            radius = 60.0 * pulse

            draw_magic_circle(
                hud_frame,
                center=center,
                radius=radius,
                angle_deg=self._circle_angle,
                progress=progress,
                color_rgba=(*gest_color, 220),
                gesture_name=gesture_result.gesture_name if gesture_result else None
            )

        # ── 2. Spell popup banner (centered, fades out) ─────────────────────
        if self._spell_popup_timer > 0:
            fade = min(1.0, self._spell_popup_timer / 0.4)
            alpha_val = int(fade * 240)
            scale_factor = 1.0 + (1.0 - min(1.0, self._spell_popup_timer / 1.4)) * 0.15

            banner_w, banner_h = 480, 72
            bx = (self.width - banner_w) // 2
            by = self.height // 2 - 120

            overlay = np.zeros((banner_h, banner_w, 4), dtype=np.uint8)
            cv2.rectangle(overlay, (0, 0), (banner_w, banner_h), (20, 10, 40, alpha_val), -1)
            cv2.rectangle(overlay, (0, 0), (banner_w, banner_h), (*gest_color, alpha_val), 3)
            # Horizontal glow line
            cv2.line(overlay, (10, banner_h//2), (banner_w-10, banner_h//2),
                     (*gest_color, alpha_val // 3), 1)

            spell_text = f">> {self._spell_popup_name.upper()} <<"
            text_size  = cv2.getTextSize(spell_text, cv2.FONT_HERSHEY_DUPLEX, 0.85, 2)[0]
            tx = (banner_w - text_size[0]) // 2
            cv2.putText(overlay, spell_text, (tx, 46),
                        cv2.FONT_HERSHEY_DUPLEX, 0.85, (*gest_color, alpha_val), 2, cv2.LINE_AA)

            # Blend onto hud_frame
            end_x = min(bx + banner_w, self.width)
            end_y = min(by + banner_h, self.height)
            bx = max(0, bx)
            by = max(0, by)
            hud_frame[by:end_y, bx:end_x] = np.maximum(
                hud_frame[by:end_y, bx:end_x],
                overlay[:end_y-by, :end_x-bx]
            )

        # ── 3. Active spell top-left banner ────────────────────────────────
        if current_spell_name:
            cv2.rectangle(hud_frame, (16, 16), (380, 62), (15, 8, 30, 220), -1)
            cv2.rectangle(hud_frame, (16, 16), (380, 62), (*gest_color, 255), 2)
            cv2.rectangle(hud_frame, (18, 18), (378, 60), (255, 220, 100, 100), 1)
            label = f">> {current_spell_name.upper()} <<"
            cv2.putText(hud_frame, label, (30, 48),
                        cv2.FONT_HERSHEY_DUPLEX, 0.72, (*gest_color, 255), 2, cv2.LINE_AA)

        # ── 4. Bottom-left: FPS + gesture info ─────────────────────────────
        fps_text = f"FPS: {int(fps)}"
        cv2.putText(hud_frame, fps_text, (16, self.height - 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (120, 255, 180, 255), 2, cv2.LINE_AA)

        if gesture_result:
            gest_text = f"CASTING: {gesture_result.gesture_name}"
            cv2.putText(hud_frame, gest_text, (16, self.height - 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (*gest_color, 255), 2, cv2.LINE_AA)

            # Charge progress bar
            bar_max = 220
            bar_w   = int(bar_max * min(gesture_result.hold_progress, 1.0))
            bar_y   = self.height - 20
            cv2.rectangle(hud_frame, (16, bar_y), (16 + bar_max, bar_y + 10), (30, 30, 50, 180), -1)
            if bar_w > 0:
                cv2.rectangle(hud_frame, (16, bar_y), (16 + bar_w, bar_y + 10),
                               (*gest_color, 255), -1)
            cv2.rectangle(hud_frame, (16, bar_y), (16 + bar_max, bar_y + 10),
                           (180, 180, 220, 100), 1)
        elif hands:
            cv2.putText(hud_frame, "HAND TRACKED: READY FOR GESTURE", (16, self.height - 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 255, 200, 220), 1, cv2.LINE_AA)
        else:
            cv2.putText(hud_frame, "PLACE HAND IN CAMERA VIEW", (16, self.height - 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (160, 160, 180, 180), 1, cv2.LINE_AA)

        # ── Live finger state debug panel (per hand) ────────────────────────
        # Shows T/F for Thumb, Index, Middle, Ring, Pinky in real time
        if hands and recognizer is not None:
            self._draw_finger_debug(hud_frame, hands, recognizer)

        # ── 5. Bottom-right: Spell slot panel ──────────────────────────────
        self._draw_spell_slots(hud_frame, gesture_result, len(hands) >= 2)

        # ── 6. Dual-hand indicator ──────────────────────────────────────────
        if len(hands) >= 2:
            cv2.putText(hud_frame, "DUAL CAST READY", (16, self.height - 82),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (220, 200, 80, 255), 2, cv2.LINE_AA)

        # ── 7. Watermark ───────────────────────────────────────────────────
        cv2.putText(hud_frame, "MGE v2.0",
                    (self.width - 115, self.height - 12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (140, 140, 180, 160), 1, cv2.LINE_AA)

        return hud_frame

    def _draw_finger_debug(self, frame: np.ndarray, hands, recognizer) -> None:
        """Draw a live debug strip showing per-finger extension state for each hand."""
        import math
        labels = ["T", "I", "M", "R", "P"]  # Thumb, Index, Middle, Ring, Pinky

        for hi, hand in enumerate(hands[:2]):
            try:
                lms = hand.landmarks_norm
                thm, idx, mid, rng, pnk, _, _ = recognizer._get_states(hand)
                states = [thm, idx, mid, rng, pnk]
                raw = recognizer._classify(hand)
            except Exception:
                continue

            # Panel position: top-right area, stacked per hand
            panel_x = self.width - 200
            panel_y = 70 + hi * 80

            cv2.rectangle(frame, (panel_x - 6, panel_y - 22),
                          (panel_x + 174, panel_y + 50), (15, 10, 30, 200), -1)
            cv2.rectangle(frame, (panel_x - 6, panel_y - 22),
                          (panel_x + 174, panel_y + 50), (120, 100, 160, 160), 1)

            # Hand label
            hand_label = f"H{hi}: {raw}"
            cv2.putText(frame, hand_label, (panel_x, panel_y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (220, 200, 255, 255), 1, cv2.LINE_AA)

            # Per-finger indicator circles
            for fi, (label, state) in enumerate(zip(labels, states)):
                cx = panel_x + fi * 34 + 12
                cy = panel_y + 22
                color = (80, 255, 120, 255) if state else (80, 80, 120, 200)
                cv2.circle(frame, (cx, cy), 13, color, -1, cv2.LINE_AA)
                cv2.circle(frame, (cx, cy), 13, (200, 200, 220, 180), 1, cv2.LINE_AA)
                txt_color = (10, 10, 10, 255) if state else (180, 180, 200, 200)
                cv2.putText(frame, label, (cx - 5, cy + 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.42, txt_color, 1, cv2.LINE_AA)



    def _draw_spell_slots(self, frame: np.ndarray,
                          gesture_result: Optional[GestureResult],
                          dual_mode: bool = False) -> None:
        """Draw single-hand spell slots, and dual-hand combo row if two hands detected."""
        slot_w  = 65
        slot_h  = 48
        padding = 5

        active_gesture = gesture_result.gesture_name if gesture_result else ""

        # ── Single-hand row (bottom-right) ──
        n_slots = len(SPELL_SLOTS)
        panel_w = n_slots * (slot_w + padding) + padding
        panel_h = slot_h + padding * 2
        px = self.width - panel_w - 8
        py = self.height - panel_h - 8

        cv2.rectangle(frame, (px, py), (px + panel_w, py + panel_h), (15, 10, 30, 200), -1)
        cv2.rectangle(frame, (px, py), (px + panel_w, py + panel_h), (120, 100, 160, 150), 1)

        for i, (emoji, gesture_name, label) in enumerate(SPELL_SLOTS):
            sx = px + padding + i * (slot_w + padding)
            sy = py + padding
            ex = sx + slot_w
            ey = sy + slot_h
            is_active = gesture_name == active_gesture
            slot_color = GESTURE_COLORS.get(gesture_name, (180, 180, 180))

            bg_r = (30, 20, 50) if not is_active else tuple(int(c * 0.3) for c in slot_color[::-1])
            cv2.rectangle(frame, (sx, sy), (ex, ey), (*bg_r, 200 if is_active else 120), -1)
            cv2.rectangle(frame, (sx, sy), (ex, ey), (*slot_color, 255 if is_active else 90), 2 if is_active else 1)
            text_color = (*slot_color, 255) if is_active else (180, 180, 200, 160)
            cv2.putText(frame, label, (sx + 3, ey - 7), cv2.FONT_HERSHEY_SIMPLEX, 0.34, text_color, 1, cv2.LINE_AA)

            if is_active and gesture_result and gesture_result.hold_progress > 0:
                prog = gesture_result.hold_progress
                arc_radius = slot_w // 2 - 3
                cx_s = sx + slot_w // 2
                cy_s = sy + slot_h // 2 - 4
                end_a = -90 + int(360 * prog)
                cv2.ellipse(frame, (cx_s, cy_s), (arc_radius, arc_radius),
                            0, -90, end_a, (255, 255, 255, 220), 2, cv2.LINE_AA)

        # ── Dual-hand combo row (above single-hand row, shown only when 2 hands up) ──
        if dual_mode:
            nd = len(DUAL_SPELL_SLOTS)
            d_slot_w = slot_w + 4
            d_panel_w = nd * (d_slot_w + padding) + padding
            d_panel_h = slot_h + padding * 2
            dpx = self.width - d_panel_w - 8
            dpy = py - d_panel_h - 5

            cv2.rectangle(frame, (dpx, dpy), (dpx + d_panel_w, dpy + d_panel_h), (20, 15, 40, 210), -1)
            cv2.rectangle(frame, (dpx, dpy), (dpx + d_panel_w, dpy + d_panel_h), (200, 180, 80, 180), 2)
            cv2.putText(frame, "DUAL", (dpx + 3, dpy - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (220, 200, 80, 230), 1, cv2.LINE_AA)

            for i, (emoji, gesture_name, label) in enumerate(DUAL_SPELL_SLOTS):
                sx = dpx + padding + i * (d_slot_w + padding)
                sy = dpy + padding
                ex = sx + d_slot_w
                ey = sy + slot_h
                is_active = gesture_name == active_gesture
                slot_color = GESTURE_COLORS.get(gesture_name, (220, 200, 80))

                bg_r = (40, 25, 55) if not is_active else tuple(int(c * 0.3) for c in slot_color[::-1])
                cv2.rectangle(frame, (sx, sy), (ex, ey), (*bg_r, 210 if is_active else 140), -1)
                cv2.rectangle(frame, (sx, sy), (ex, ey), (*slot_color, 255 if is_active else 140), 2 if is_active else 1)
                text_color = (*slot_color, 255) if is_active else (200, 190, 100, 180)
                cv2.putText(frame, label, (sx + 3, ey - 7), cv2.FONT_HERSHEY_SIMPLEX, 0.34, text_color, 1, cv2.LINE_AA)

                if is_active and gesture_result and gesture_result.hold_progress > 0:
                    prog = gesture_result.hold_progress
                    arc_r = d_slot_w // 2 - 3
                    cx_d = sx + d_slot_w // 2
                    cy_d = sy + slot_h // 2 - 4
                    end_a = -90 + int(360 * prog)
                    cv2.ellipse(frame, (cx_d, cy_d), (arc_r, arc_r),
                                0, -90, end_a, (255, 255, 255, 220), 2, cv2.LINE_AA)

