"""
High-Definition Cinematic Botanical Renderer for Mythic Gesture Engine.
Renders photorealistic multi-tier blooming lotuses, growing living vines with leaves,
sacred floral rune circles, and radiant sunbeam god-rays directly over the palm and body.
"""

import math
from typing import Tuple, List
import cv2
import numpy as np


class FlowerRenderer:
    """
    Renders high-definition blooming flowers, living vines, and floral sacred mandalas.
    """

    @staticmethod
    def draw_hd_blooming_lotus(canvas: np.ndarray,
                               center: Tuple[float, float],
                               radius: float,
                               bloom_progress: float,
                               rotation_angle: float = 0.0,
                               alpha_mult: float = 1.0) -> None:
        """
        Draws a multi-tiered 3D botanical blooming flower (Lotus/Sakura).
        Visibly unfurls from a closed spiral bud into a magnificent multi-petal blossom!
        """
        cx, cy = int(center[0]), int(center[1])
        r = int(radius)
        if r < 8:
            return

        bloom = np.clip(bloom_progress, 0.0, 1.0)
        # Organic easing curve for natural blooming
        bloom_ease = bloom * bloom * (3.0 - 2.0 * bloom)
        a_mult = np.clip(alpha_mult, 0.0, 1.0)

        # ── 1. Radiant Golden Sunbeams / God-Rays ────────────────────────────
        n_rays = 12
        ray_r = int(r * (0.85 + 0.45 * bloom_ease))
        for i in range(n_rays):
            ang = rotation_angle * 0.5 + i * (2.0 * math.pi / n_rays)
            px = int(cx + ray_r * math.cos(ang))
            py = int(cy + ray_r * math.sin(ang))
            ray_alpha = int(70 * a_mult * bloom_ease)
            if ray_alpha > 0:
                cv2.line(canvas, (cx, cy), (px, py), (140, 240, 255, ray_alpha), 2, cv2.LINE_AA)

        # ── 2. Petal Tiers (Outer Tier -> Middle Tier -> Inner Tier) ──────────
        # Tiers: (n_petals, radius_frac, angle_offset, base_color_bgra, tip_color_bgra)
        tiers = [
            # Tier 1: Outer 8 large petals (deep rose/magenta base, blush white tip)
            (8, r * (0.38 + 0.62 * bloom_ease), rotation_angle,
             (180, 60, 220, int(230 * a_mult)), (240, 210, 255, int(255 * a_mult))),

            # Tier 2: Middle 8 nestled petals (rich royal magenta, rose tip)
            (8, r * 0.72 * (0.30 + 0.70 * bloom_ease), rotation_angle + (math.pi / 8.0),
             (200, 40, 180, int(240 * a_mult)), (255, 190, 250, int(255 * a_mult))),

            # Tier 3: Inner 6 bud petals (deep magenta, glowing pink tip)
            (6, r * 0.46 * (0.25 + 0.75 * bloom_ease), rotation_angle * 1.4,
             (220, 20, 140, int(250 * a_mult)), (255, 230, 255, int(255 * a_mult))),
        ]

        for n_petals, tier_r, rot_offset, col_base, col_tip in tiers:
            for i in range(n_petals):
                ang = rot_offset + i * (2.0 * math.pi / n_petals)
                pet_len = tier_r
                pet_wid = tier_r * 0.42

                # Petal center
                pcx = cx + int(pet_len * 0.54 * math.cos(ang))
                pcy = cy + int(pet_len * 0.54 * math.sin(ang))
                deg = math.degrees(ang)

                # Petal drop-shadow border for crisp botanical depth
                shadow_alpha = int(180 * a_mult)
                cv2.ellipse(canvas, (pcx, pcy), (int(pet_len * 0.55), int(pet_wid)),
                            deg, 0, 360, (30, 10, 45, shadow_alpha), -1, cv2.LINE_AA)

                # Petal body (rich gradient fill)
                cv2.ellipse(canvas, (pcx, pcy), (int(pet_len * 0.52), int(pet_wid * 0.90)),
                            deg, 0, 360, col_base, -1, cv2.LINE_AA)

                # Petal tip highlight
                hl_offset_x = int(5 * math.cos(ang))
                hl_offset_y = int(5 * math.sin(ang))
                cv2.ellipse(canvas, (pcx + hl_offset_x, pcy + hl_offset_y),
                            (int(pet_len * 0.35), int(pet_wid * 0.58)),
                            deg, 0, 360, col_tip, -1, cv2.LINE_AA)

                # Delicate petal rim light
                rim_alpha = int(200 * a_mult)
                cv2.ellipse(canvas, (pcx, pcy), (int(pet_len * 0.52), int(pet_wid * 0.90)),
                            deg, 0, 360, (255, 255, 255, rim_alpha), 1, cv2.LINE_AA)

        # ── 3. Luminous Golden Stamen Core ───────────────────────────────────
        stamen_r = int(r * 0.22 * (0.35 + 0.65 * bloom_ease))
        if stamen_r > 3:
            # Outer golden glow
            cv2.circle(canvas, (cx, cy), stamen_r + 5, (40, 180, 255, int(160 * a_mult)), -1, cv2.LINE_AA)
            # Golden anther core
            cv2.circle(canvas, (cx, cy), stamen_r, (80, 230, 255, int(255 * a_mult)), -1, cv2.LINE_AA)
            # Brilliant sun center
            cv2.circle(canvas, (cx, cy), int(stamen_r * 0.5), (220, 255, 255, int(255 * a_mult)), -1, cv2.LINE_AA)

            # 8 radial golden pollen dots on stamen tips
            for i in range(8):
                ang = rotation_angle * 0.8 + i * (math.pi / 4.0)
                sx = int(cx + (stamen_r + 5) * math.cos(ang))
                sy = int(cy + (stamen_r + 5) * math.sin(ang))
                cv2.circle(canvas, (sx, sy), 3, (80, 240, 255, int(255 * a_mult)), -1, cv2.LINE_AA)
                cv2.circle(canvas, (sx, sy), 1, (255, 255, 255, int(255 * a_mult)), -1, cv2.LINE_AA)

    @staticmethod
    def draw_living_vines(canvas: np.ndarray,
                          origin: Tuple[float, float],
                          elapsed: float,
                          n_vines: int = 3,
                          alpha_mult: float = 1.0) -> None:
        """
        Draws glowing procedural living emerald vines that curl upward and sprout leaves.
        """
        cx, cy = int(origin[0]), int(origin[1])
        t = elapsed
        a_mult = np.clip(alpha_mult, 0.0, 1.0)

        for v_i in range(n_vines):
            pts = []
            vine_len = int(min(1.0, t / 1.0) * 260)
            v_phase = v_i * (2.0 * math.pi / n_vines)

            for s in range(0, vine_len, 8):
                frac = s / 260.0
                ang = t * 2.8 + v_phase + frac * 4.2
                r_curl = 40.0 + frac * 95.0
                vx = int(cx + math.sin(ang) * r_curl)
                vy = int(cy - s * 1.5 + math.cos(ang) * 16.0)
                pts.append((vx, vy))

                # Sprout lush emerald leaves along the vine
                if s > 25 and s % 35 == 0:
                    leaf_ang = math.degrees(ang + math.pi / 2.0)
                    lx = vx + int(15 * math.cos(ang + math.pi / 2.0))
                    ly = vy + int(15 * math.sin(ang + math.pi / 2.0))
                    leaf_alpha = int(220 * a_mult)
                    cv2.ellipse(canvas, (lx, ly), (13, 7), int(leaf_ang), 0, 360,
                                (30, 180, 50, leaf_alpha), -1, cv2.LINE_AA)
                    cv2.ellipse(canvas, (lx, ly), (13, 7), int(leaf_ang), 0, 360,
                                (120, 255, 140, int(255 * a_mult)), 1, cv2.LINE_AA)

            if len(pts) > 2:
                # Vine shadow / glow border
                cv2.polylines(canvas, [np.array(pts, np.int32).reshape((-1, 1, 2))],
                              False, (20, 100, 30, int(180 * a_mult)), 4, cv2.LINE_AA)
                # Glowing jade vine core
                cv2.polylines(canvas, [np.array(pts, np.int32).reshape((-1, 1, 2))],
                              False, (90, 245, 120, int(255 * a_mult)), 2, cv2.LINE_AA)

    @staticmethod
    def draw_floral_rune_circle(canvas: np.ndarray,
                                origin: Tuple[float, float],
                                radius: float,
                                rotation_angle: float,
                                progress: float = 1.0,
                                alpha_mult: float = 1.0) -> None:
        """
        Draws an ancient floral sacred geometry mandala with rotating rune arcs.
        """
        cx, cy = int(origin[0]), int(origin[1])
        r = int(radius)
        if r < 15:
            return

        a_mult = np.clip(alpha_mult, 0.0, 1.0)

        # Concentric sacred rings
        cv2.circle(canvas, (cx, cy), r + 8, (200, 100, 240, int(70 * a_mult)), 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r,     (220, 120, 255, int(180 * a_mult)), 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.75), (240, 180, 255, int(130 * a_mult)), 1, cv2.LINE_AA)

        # 16 Radial Petal Ticks
        for i in range(16):
            ang = rotation_angle + i * (math.pi / 8.0)
            p1 = (int(cx + (r - 7) * math.cos(ang)), int(cy + (r - 7) * math.sin(ang)))
            p2 = (int(cx + (r + 7) * math.cos(ang)), int(cy + (r + 7) * math.sin(ang)))
            cv2.line(canvas, p1, p2, (255, 200, 255, int(220 * a_mult)), 1, cv2.LINE_AA)

            if i % 2 == 0:
                p_node = (int(cx + (r + 9) * math.cos(ang)), int(cy + (r + 9) * math.sin(ang)))
                cv2.circle(canvas, p_node, 3, (100, 230, 255, int(255 * a_mult)), -1, cv2.LINE_AA)
                cv2.circle(canvas, p_node, 4, (255, 255, 255, int(255 * a_mult)), 1, cv2.LINE_AA)

        # 8-Pointed Star of Nature
        for offset in (0.0, math.pi / 4.0):
            star_pts = []
            for j in range(4):
                ang = -rotation_angle * 1.2 + offset + j * (math.pi / 2.0)
                px = int(cx + int(r * 0.75) * math.cos(ang))
                py = int(cy + int(r * 0.75) * math.sin(ang))
                star_pts.append((px, py))
            cv2.polylines(canvas, [np.array(star_pts, np.int32).reshape((-1, 1, 2))],
                          True, (220, 140, 255, int(150 * a_mult)), 1, cv2.LINE_AA)
