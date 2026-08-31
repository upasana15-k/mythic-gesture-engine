"""
Mathematical utilities for Mythic Gesture Engine.
Pure functions — no dependencies on MGE internals.
"""

import math
import numpy as np
from typing import Tuple


# ─────────────────────────────────────────────────────────────────────────────
# Vector operations
# ─────────────────────────────────────────────────────────────────────────────

def angle_between(v1: np.ndarray, v2: np.ndarray) -> float:
    """Return the angle in radians between two 2D/3D vectors."""
    n1 = np.linalg.norm(v1)
    n2 = np.linalg.norm(v2)
    if n1 < 1e-9 or n2 < 1e-9:
        return 0.0
    cos_val = np.dot(v1, v2) / (n1 * n2)
    return float(np.arccos(np.clip(cos_val, -1.0, 1.0)))


def normalize_2d(v: np.ndarray) -> np.ndarray:
    """Return a unit-length 2D vector. Returns zero vector if input is zero."""
    mag = np.linalg.norm(v)
    if mag < 1e-9:
        return np.zeros_like(v)
    return v / mag


def distance_2d(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    """Euclidean distance between two 2D points."""
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return math.sqrt(dx * dx + dy * dy)


def perpendicular_2d(v: np.ndarray) -> np.ndarray:
    """Return the perpendicular (90° CCW) of a 2D vector."""
    return np.array([-v[1], v[0]], dtype=np.float32)


# ─────────────────────────────────────────────────────────────────────────────
# Interpolation & easing
# ─────────────────────────────────────────────────────────────────────────────

def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation."""
    return a + (b - a) * t


def smooth_lerp(current: float, target: float, speed: float, dt: float) -> float:
    """Frame-rate independent smooth approach (exponential decay)."""
    factor = 1.0 - math.exp(-speed * dt)
    return lerp(current, target, factor)


def clamp(value: float, lo: float, hi: float) -> float:
    """Clamp value to [lo, hi]."""
    return max(lo, min(hi, value))


def ease_in_out(t: float) -> float:
    """Smooth cubic ease-in-out (t in [0, 1])."""
    t = clamp(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ease_in(t: float) -> float:
    """Quadratic ease-in."""
    return clamp(t, 0.0, 1.0) ** 2


def ease_out(t: float) -> float:
    """Quadratic ease-out."""
    t = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 2


def ease_elastic(t: float) -> float:
    """Elastic overshoot ease-out."""
    t = clamp(t, 0.0, 1.0)
    if t == 0.0 or t == 1.0:
        return t
    return math.pow(2, -10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi) / 3) + 1.0


def ease_bounce(t: float) -> float:
    """Bounce ease-out."""
    t = clamp(t, 0.0, 1.0)
    if t < 1 / 2.75:
        return 7.5625 * t * t
    elif t < 2 / 2.75:
        t -= 1.5 / 2.75
        return 7.5625 * t * t + 0.75
    elif t < 2.5 / 2.75:
        t -= 2.25 / 2.75
        return 7.5625 * t * t + 0.9375
    else:
        t -= 2.625 / 2.75
        return 7.5625 * t * t + 0.984375


def pulse(t: float, frequency: float = 1.0) -> float:
    """Sinusoidal pulse (0→1→0) at given frequency (Hz). t is time in seconds."""
    return (math.sin(t * frequency * 2 * math.pi) + 1.0) * 0.5


# ─────────────────────────────────────────────────────────────────────────────
# Color utilities
# ─────────────────────────────────────────────────────────────────────────────

def lerp_color(c1: Tuple[float, float, float, float],
               c2: Tuple[float, float, float, float],
               t: float) -> Tuple[float, float, float, float]:
    """Linearly interpolate between two RGBA colors."""
    t = clamp(t, 0.0, 1.0)
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(4))


def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    """Convert hex color string '#RRGGBB' to normalized RGBA tuple."""
    hex_color = hex_color.lstrip("#")
    r = int(hex_color[0:2], 16) / 255.0
    g = int(hex_color[2:4], 16) / 255.0
    b = int(hex_color[4:6], 16) / 255.0
    return (r, g, b, alpha)


# ─────────────────────────────────────────────────────────────────────────────
# Geometry utilities
# ─────────────────────────────────────────────────────────────────────────────

def point_on_circle(cx: float, cy: float, radius: float, angle_rad: float) -> Tuple[float, float]:
    """Return a point on a circle at given angle."""
    return (cx + radius * math.cos(angle_rad), cy + radius * math.sin(angle_rad))


def screen_to_gl(x: float, y: float, w: float, h: float) -> Tuple[float, float]:
    """Convert screen pixel coords to OpenGL NDC [-1, 1]."""
    return (x / w * 2.0 - 1.0, 1.0 - y / h * 2.0)


def bezier_point(p0, p1, p2, t: float) -> np.ndarray:
    """Quadratic Bezier point at parameter t."""
    t = clamp(t, 0.0, 1.0)
    mt = 1.0 - t
    return mt * mt * np.array(p0) + 2 * mt * t * np.array(p1) + t * t * np.array(p2)
