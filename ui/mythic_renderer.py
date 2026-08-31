"""
Mythic Sacred Geometry & Elemental Mandala Renderer for Mythic Gesture Engine.
Doctor Strange / Elden Ring style multi-plane holographic spell arrays,
sacred geometry mandalas, ancient runic glyphs, and elemental sigils for all 7 elements.
"""

import math
from typing import Tuple, List, Optional
import cv2
import numpy as np


class MythicRenderer:
    """
    Renders high-fidelity sacred geometry seals and mythological elemental mandalas.
    """

    # ── 1. 🔥 SOLAR / INFERNO PHOENIX SEAL ─────────────────────────────────────
    @staticmethod
    def draw_fire_seal(canvas: np.ndarray,
                       center: Tuple[float, float],
                       radius: float,
                       angle_deg: float,
                       progress: float = 1.0,
                       alpha: float = 1.0) -> None:
        """Doctor Strange style Solar Sun Mandala + Phoenix Wings."""
        cx, cy = int(center[0]), int(center[1])
        r = int(radius)
        if r < 10:
            return

        rad = math.radians(angle_deg)
        rad_inv = math.radians(-angle_deg * 1.5)
        a_val = np.clip(alpha, 0.0, 1.0)
        gold = (40, 180, 255, int(220 * a_val))     # BGR(A)
        orange = (20, 100, 255, int(200 * a_val))
        fire_red = (30, 40, 255, int(240 * a_val))
        glow_core = (200, 240, 255, int(255 * a_val))

        # Outer fiery sun rays (16 radiating solar flares)
        n_rays = 16
        for i in range(n_rays):
            ang = rad + i * (math.pi * 2.0 / n_rays)
            p1 = (int(cx + (r + 4) * math.cos(ang)), int(cy + (r + 4) * math.sin(ang)))
            p2 = (int(cx + (r + 18 + math.sin(rad * 3.0 + i) * 6.0) * math.cos(ang)),
                  int(cy + (r + 18 + math.sin(rad * 3.0 + i) * 6.0) * math.sin(ang)))
            cv2.line(canvas, p1, p2, orange, 2, cv2.LINE_AA)
            if i % 2 == 0:
                cv2.circle(canvas, p2, 3, gold, -1, cv2.LINE_AA)

        # Concentric fiery dials
        cv2.circle(canvas, (cx, cy), r + 8, (20, 80, 255, int(100 * a_val)), 3, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r,     fire_red, 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.76), gold, 1, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.52), orange, 1, cv2.LINE_AA)

        # 24 Ancient Runic Dial Ticks
        for i in range(24):
            ang = rad * 0.8 + i * (math.pi / 12.0)
            p1 = (int(cx + (r - 6) * math.cos(ang)), int(cy + (r - 6) * math.sin(ang)))
            p2 = (int(cx + (r + 4) * math.cos(ang)), int(cy + (r + 4) * math.sin(ang)))
            cv2.line(canvas, p1, p2, gold, 1, cv2.LINE_AA)

        # Interlocking Solar Octagram (2 squares rotated 45 deg)
        for offset in (0.0, math.pi / 4.0):
            pts = []
            for j in range(4):
                ang = rad_inv + offset + j * (math.pi / 2.0)
                px = int(cx + int(r * 0.76) * math.cos(ang))
                py = int(cy + int(r * 0.76) * math.sin(ang))
                pts.append((px, py))
            cv2.polylines(canvas, [np.array(pts, np.int32).reshape((-1, 1, 2))],
                          True, orange, 1, cv2.LINE_AA)

        # Phoenix Wings Crest (Outer sweeping wing arcs)
        wing_span = int(r * 1.5)
        for w_side in (-1, 1):
            wing_pts = []
            for t_w in np.linspace(0.0, 1.0, 12):
                wx = int(cx + w_side * (r * 0.5 + t_w * wing_span * 0.8))
                wy = int(cy - math.sin(t_w * math.pi * 0.7) * (r * 0.9) - t_w * 20.0)
                wing_pts.append((wx, wy))
            if len(wing_pts) > 2:
                cv2.polylines(canvas, [np.array(wing_pts, np.int32).reshape((-1, 1, 2))],
                              False, gold, 2, cv2.LINE_AA)

        # Glowing Solar Core
        cv2.circle(canvas, (cx, cy), 12, orange, -1, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), 6, glow_core, -1, cv2.LINE_AA)

    # ── 2. ⚡ RAIDEN / THUNDER TEMPEST SEAL ────────────────────────────────────
    @staticmethod
    def draw_lightning_seal(canvas: np.ndarray,
                            center: Tuple[float, float],
                            radius: float,
                            angle_deg: float,
                            progress: float = 1.0,
                            alpha: float = 1.0) -> None:
        """Sacred Triquetra + Tesla Plasma Arc Mandala."""
        cx, cy = int(center[0]), int(center[1])
        r = int(radius)
        if r < 10:
            return

        rad = math.radians(angle_deg)
        rad_inv = math.radians(-angle_deg * 1.8)
        a_val = np.clip(alpha, 0.0, 1.0)
        cyan = (255, 230, 80, int(230 * a_val))     # BGR(A) electric cyan
        blue = (255, 120, 20, int(200 * a_val))
        plasma_white = (255, 255, 255, int(255 * a_val))

        # Outer Lightning Runes (12 Tesla nodes with spark connectors)
        cv2.circle(canvas, (cx, cy), r + 6, blue, 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r, cyan, 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.65), blue, 1, cv2.LINE_AA)

        n_nodes = 8
        node_pts = []
        for i in range(n_nodes):
            ang = rad + i * (math.pi * 2.0 / n_nodes)
            nx = int(cx + (r + 2) * math.cos(ang))
            ny = int(cy + (r + 2) * math.sin(ang))
            node_pts.append((nx, ny))
            cv2.circle(canvas, (nx, ny), 4, plasma_white, -1, cv2.LINE_AA)
            cv2.circle(canvas, (nx, ny), 6, cyan, 1, cv2.LINE_AA)

        # Jagged lightning arcs connecting nodes
        for i in range(n_nodes):
            p1 = node_pts[i]
            p2 = node_pts[(i + 3) % n_nodes]
            # Midpoint jitter
            mx = (p1[0] + p2[0]) // 2 + int(math.sin(rad * 5.0 + i) * 8.0)
            my = (p1[1] + p2[1]) // 2 + int(math.cos(rad * 5.0 + i) * 8.0)
            cv2.line(canvas, p1, (mx, my), cyan, 1, cv2.LINE_AA)
            cv2.line(canvas, (mx, my), p2, plasma_white, 1, cv2.LINE_AA)

        # Sacred Celtic Triquetra (3 interlocking thunder arcs)
        r_tri = int(r * 0.62)
        for i in range(3):
            ang = rad_inv + i * (2.0 * math.pi / 3.0)
            arc_cx = int(cx + int(r_tri * 0.45) * math.cos(ang))
            arc_cy = int(cy + int(r_tri * 0.45) * math.sin(ang))
            cv2.circle(canvas, (arc_cx, arc_cy), int(r_tri * 0.55), cyan, 1, cv2.LINE_AA)

        # Core Tesla Plasma Hub
        cv2.circle(canvas, (cx, cy), 10, blue, -1, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), 6, plasma_white, -1, cv2.LINE_AA)

    # ── 3. ❄️ GLACIAL / ABSOLUTE ZERO SEAL ────────────────────────────────────
    @staticmethod
    def draw_ice_seal(canvas: np.ndarray,
                      center: Tuple[float, float],
                      radius: float,
                      angle_deg: float,
                      progress: float = 1.0,
                      alpha: float = 1.0) -> None:
        """Hexagonal Crystalline Snowflake Mandala + Orbital Frost Spikes."""
        cx, cy = int(center[0]), int(center[1])
        r = int(radius)
        if r < 10:
            return

        rad = math.radians(angle_deg)
        rad_inv = math.radians(-angle_deg * 1.4)
        a_val = np.clip(alpha, 0.0, 1.0)
        frost_blue = (255, 220, 160, int(220 * a_val)) # BGR(A)
        ice_cyan = (255, 240, 200, int(240 * a_val))
        core_white = (255, 255, 255, int(255 * a_val))

        # Concentric ice rings
        cv2.circle(canvas, (cx, cy), r + 8, (255, 180, 120, int(90 * a_val)), 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r,     frost_blue, 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.70), ice_cyan, 1, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.45), frost_blue, 1, cv2.LINE_AA)

        # 6 Main Snowflake Arms with Crystalline Sub-Branches
        for i in range(6):
            ang = rad + i * (math.pi / 3.0)
            arm_len = int(r * 1.15)
            ex = int(cx + arm_len * math.cos(ang))
            ey = int(cy + arm_len * math.sin(ang))
            cv2.line(canvas, (cx, cy), (ex, ey), ice_cyan, 2, cv2.LINE_AA)
            cv2.circle(canvas, (ex, ey), 4, core_white, -1, cv2.LINE_AA)

            # Sub-branches on each arm
            for b_frac in (0.45, 0.75):
                bx = int(cx + arm_len * b_frac * math.cos(ang))
                by = int(cy + arm_len * b_frac * math.sin(ang))
                for side in (-1, 1):
                    br_ang = ang + side * (math.pi / 4.0)
                    br_len = int(r * 0.22)
                    sx = int(bx + br_len * math.cos(br_ang))
                    sy = int(by + br_len * math.sin(br_ang))
                    cv2.line(canvas, (bx, by), (sx, sy), frost_blue, 1, cv2.LINE_AA)
                    cv2.circle(canvas, (sx, sy), 2, core_white, -1, cv2.LINE_AA)

        # Hexagram (interlocking ice triangles)
        for offset in (0.0, math.pi):
            pts = []
            for j in range(3):
                ang = rad_inv + offset + j * (2.0 * math.pi / 3.0)
                px = int(cx + int(r * 0.70) * math.cos(ang))
                py = int(cy + int(r * 0.70) * math.sin(ang))
                pts.append((px, py))
            cv2.polylines(canvas, [np.array(pts, np.int32).reshape((-1, 1, 2))],
                          True, ice_cyan, 1, cv2.LINE_AA)

        # Diamond Core
        cv2.circle(canvas, (cx, cy), 8, core_white, -1, cv2.LINE_AA)

    # ── 4. 🌑 ECLIPSE VOID / SHADOW SEAL ──────────────────────────────────────
    @staticmethod
    def draw_shadow_seal(canvas: np.ndarray,
                         center: Tuple[float, float],
                         radius: float,
                         angle_deg: float,
                         progress: float = 1.0,
                         alpha: float = 1.0) -> None:
        """Gravitational Singularity + Dark Matter Accretion Seal."""
        cx, cy = int(center[0]), int(center[1])
        r = int(radius)
        if r < 10:
            return

        rad = math.radians(angle_deg)
        rad_inv = math.radians(-angle_deg * 2.0)
        a_val = np.clip(alpha, 0.0, 1.0)
        deep_purple = (180, 20, 120, int(220 * a_val))
        void_violet = (240, 60, 180, int(240 * a_val))
        dark_core   = (15, 5, 25, int(250 * a_val))

        # Concentric dark matter rings
        cv2.circle(canvas, (cx, cy), r + 10, deep_purple, 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r, void_violet, 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.65), deep_purple, 1, cv2.LINE_AA)

        # Swirling gravitational accretion spirals
        for spiral_i in range(4):
            pts = []
            s_phase = rad + spiral_i * (math.pi / 2.0)
            for s_t in np.linspace(0.2, 1.0, 16):
                ang = s_phase + s_t * math.pi * 2.2
                rad_s = int(r * s_t)
                sx = int(cx + rad_s * math.cos(ang))
                sy = int(cy + rad_s * math.sin(ang))
                pts.append((sx, sy))
            if len(pts) > 2:
                cv2.polylines(canvas, [np.array(pts, np.int32).reshape((-1, 1, 2))],
                              False, void_violet, 2, cv2.LINE_AA)

        # Event Horizon Core (Black Hole with glowing photon sphere ring)
        cv2.circle(canvas, (cx, cy), int(r * 0.35), dark_core, -1, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.35), void_violet, 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), int(r * 0.20), (255, 180, 255, int(200 * a_val)), 1, cv2.LINE_AA)

    # ── 5. 💧 LEVIATHAN / WATER SEAL ──────────────────────────────────────────
    @staticmethod
    def draw_water_seal(canvas: np.ndarray,
                        center: Tuple[float, float],
                        radius: float,
                        angle_deg: float,
                        progress: float = 1.0,
                        alpha: float = 1.0) -> None:
        """Triple Tidal Triskele + Oceanic Ring Mandala."""
        cx, cy = int(center[0]), int(center[1])
        r = int(radius)
        if r < 10:
            return

        rad = math.radians(angle_deg)
        a_val = np.clip(alpha, 0.0, 1.0)
        ocean_blue = (255, 140, 20, int(220 * a_val)) # BGR
        aqua = (255, 210, 60, int(240 * a_val))
        foam = (255, 255, 230, int(255 * a_val))

        cv2.circle(canvas, (cx, cy), r + 6, ocean_blue, 2, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r, aqua, 2, cv2.LINE_AA)

        # Triple Tidal Waves (Triskele)
        for i in range(3):
            ang = rad + i * (2.0 * math.pi / 3.0)
            for wave_step in range(8):
                w_frac = wave_step / 8.0
                w_ang = ang + w_frac * 2.2
                w_r = int(r * (0.2 + 0.7 * w_frac))
                wx = int(cx + w_r * math.cos(w_ang))
                wy = int(cy + w_r * math.sin(w_ang))
                cv2.circle(canvas, (wx, wy), int(2 + w_frac * 4), aqua, -1, cv2.LINE_AA)

        cv2.circle(canvas, (cx, cy), 10, ocean_blue, -1, cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), 5, foam, -1, cv2.LINE_AA)

    # ── 6. 🌀 ANEMOI / CYCLONE WIND SEAL ──────────────────────────────────────
    @staticmethod
    def draw_wind_seal(canvas: np.ndarray,
                       center: Tuple[float, float],
                       radius: float,
                       angle_deg: float,
                       progress: float = 1.0,
                       alpha: float = 1.0) -> None:
        """Aerodynamic Hurricane Blades + Gale Vortex Seal."""
        cx, cy = int(center[0]), int(center[1])
        r = int(radius)
        if r < 10:
            return

        rad = math.radians(angle_deg * 2.5) # fast spin
        a_val = np.clip(alpha, 0.0, 1.0)
        teal = (200, 240, 140, int(220 * a_val))
        air_white = (255, 255, 240, int(250 * a_val))

        cv2.circle(canvas, (cx, cy), r, teal, 2, cv2.LINE_AA)

        # 4 Hurricane Vortex Blades
        for i in range(4):
            b_ang = rad + i * (math.pi / 2.0)
            pts = []
            for b_t in np.linspace(0.1, 1.0, 10):
                ang = b_ang + b_t * 1.5
                rad_b = int(r * b_t)
                bx = int(cx + rad_b * math.cos(ang))
                by = int(cy + rad_b * math.sin(ang))
                pts.append((bx, by))
            if len(pts) > 2:
                cv2.polylines(canvas, [np.array(pts, np.int32).reshape((-1, 1, 2))],
                              False, air_white, 2, cv2.LINE_AA)
