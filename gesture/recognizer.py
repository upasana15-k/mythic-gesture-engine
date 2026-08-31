"""
Gesture recognizer for Mythic Gesture Engine — v6 ADAPTIVE.

Core approach: palm-relative projection (orientation-independent).
Thresholds are LEARNED from user's personal calibration data.
Falls back to sensible defaults if no calibration exists.

Press C in the main window to run the calibration wizard.
"""

import math
from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from gesture.gestures import ALL_GESTURES
from gesture.hand_tracker import (
    HandData,
    WRIST, THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP,
    INDEX_MCP, MIDDLE_MCP, RING_MCP, PINKY_MCP,
    INDEX_PIP, MIDDLE_PIP, RING_PIP, PINKY_PIP,
    THUMB_IP, THUMB_MCP,
)
from utils.logger import get_logger

logger = get_logger(__name__)

_HISTORY_LEN  = 5
_COMMIT_VOTES = 3
_HOLD_VOTES   = 2

# ── Default thresholds (used until calibration runs) ─────────────────────────
# These are the palm-relative projection ratios:
#   ratio = project(MCP→TIP onto palm_axis) / palm_length
# Higher ratio = finger more extended.
_DEFAULT_THRESHOLDS = {
    "index_ext_thresh":  0.55,
    "middle_ext_thresh": 0.55,
    "ring_ext_thresh":   0.50,
    "pinky_ext_thresh":  0.45,
    "thumb_dist_thresh": 0.55,   # thumb_tip↔index_mcp distance / palm_len
    "thumb_proj_thresh": 0.80,   # thumb projection along palm axis / palm_len (thumbs-up)
    "gun_angle_thresh":  48.0,   # degrees between thumb and index vectors
}


@dataclass
class GestureResult:
    gesture_name: str
    confidence: float
    hold_progress: float
    triggered: bool
    hands_used: int
    hand_idx: Optional[int] = 0
    origin_px: Tuple[float, float] = (640.0, 360.0)
    target_px: Optional[Tuple[float, float]] = None


class GestureRecognizer:
    """Adaptive gesture recognizer — learns from personal calibration data."""

    def __init__(self, calibration: Optional[Dict] = None) -> None:
        self._hold_timers: Dict[str, float] = {n: 0.0 for n in ALL_GESTURES}
        self._cooldowns:   Dict[str, float] = {n: 0.0 for n in ALL_GESTURES}
        self._last_results: List[GestureResult] = []
        self._history:   Dict[int, deque] = {}
        self._committed: Dict[int, str]   = {}
        self._slot_wrist_px: Dict[int, np.ndarray] = {}

        # Load personal thresholds or use defaults
        self._thresh = dict(_DEFAULT_THRESHOLDS)
        if calibration:
            self.apply_calibration(calibration)

    def apply_calibration(self, calib: Dict) -> None:
        """Update thresholds from calibration data."""
        keys = ["index_ext_thresh", "middle_ext_thresh", "ring_ext_thresh",
                "pinky_ext_thresh", "thumb_dist_thresh", "thumb_proj_thresh",
                "gun_angle_thresh"]
        for k in keys:
            if k in calib:
                self._thresh[k] = float(calib[k])
        logger.info("Applied personal gesture calibration — thresholds updated.")

    # ── Public ────────────────────────────────────────────────────────────────

    def update(self, hands: List[HandData], dt: float) -> List[GestureResult]:
        dt_ms = dt * 1000.0

        for n in list(self._cooldowns):
            if self._cooldowns[n] > 0:
                self._cooldowns[n] = max(0.0, self._cooldowns[n] - dt_ms)

        if not hands:
            self._hold_timers  = {n: 0.0 for n in ALL_GESTURES}
            self._history.clear(); self._committed.clear(); self._slot_wrist_px.clear()
            self._last_results = []
            return []

        slots = self._assign_slots(hands)

        # Dual-combo uses voted stable states
        if len(hands) >= 2:
            v0 = self._vote(slots[0], self._classify(hands[0]))
            v1 = self._vote(slots[1], self._classify(hands[1]))
            dual = self._dual_combo(hands, v0, v1, dt_ms)
            if dual:
                self._last_results = [dual]
                return [dual]

        results = []
        for i, hand in enumerate(hands[:2]):
            r = self._process_hand(hand, slots[i], dt_ms)
            if r:
                results.append(r)

        self._last_results = results
        return results

    def get_cooldown_fraction(self, name: str) -> float:
        defn = ALL_GESTURES.get(name)
        if not defn:
            return 0.0
        t = float(defn.cooldown_ms)
        return self._cooldowns.get(name, 0.0) / t if t > 0 else 0.0

    # ── Slot assignment ───────────────────────────────────────────────────────

    def _assign_slots(self, hands: List[HandData]) -> List[int]:
        if not self._slot_wrist_px:
            for i, h in enumerate(hands[:2]):
                self._slot_wrist_px[i] = h.landmarks_px[WRIST].copy()
            return list(range(len(hands[:2])))

        if len(hands) == 1:
            w = hands[0].landmarks_px[WRIST]
            s = min(self._slot_wrist_px,
                    key=lambda k: float(np.linalg.norm(w - self._slot_wrist_px[k])))
            self._slot_wrist_px[s] = w.copy()
            return [s]

        w0, w1 = hands[0].landmarks_px[WRIST], hands[1].landmarks_px[WRIST]
        prev = list(self._slot_wrist_px.keys())[:2]
        while len(prev) < 2:
            prev.append(len(prev))
        p0 = self._slot_wrist_px.get(prev[0], w0)
        p1 = self._slot_wrist_px.get(prev[1], w1)
        if (np.linalg.norm(w0 - p0) + np.linalg.norm(w1 - p1) <=
                np.linalg.norm(w0 - p1) + np.linalg.norm(w1 - p0)):
            asgn = [prev[0], prev[1]]
        else:
            asgn = [prev[1], prev[0]]
        self._slot_wrist_px[asgn[0]] = w0.copy()
        self._slot_wrist_px[asgn[1]] = w1.copy()
        return asgn

    # ── Palm geometry ─────────────────────────────────────────────────────────

    @staticmethod
    def _palm_axis(lms: np.ndarray) -> np.ndarray:
        """Unit vector from WRIST toward MIDDLE_MCP — hand's 'up' direction."""
        v = lms[MIDDLE_MCP, :2] - lms[WRIST, :2]
        n = float(np.linalg.norm(v))
        return v / max(n, 1e-6)

    @staticmethod
    def _palm_len(lms: np.ndarray) -> float:
        dx = lms[MIDDLE_MCP, 0] - lms[WRIST, 0]
        dy = lms[MIDDLE_MCP, 1] - lms[WRIST, 1]
        return max(math.sqrt(dx * dx + dy * dy), 1e-4)

    @staticmethod
    def _proj(lms: np.ndarray, a: int, b: int, axis: np.ndarray) -> float:
        return float(np.dot(lms[b, :2] - lms[a, :2], axis))

    @staticmethod
    def _dist(lms: np.ndarray, a: int, b: int) -> float:
        return float(np.linalg.norm(lms[a, :2] - lms[b, :2]))

    # ── Finger state detection (uses learned thresholds) ──────────────────────

    def _finger_up(self, lms: np.ndarray, mcp: int, tip: int,
                   axis: np.ndarray, palm_len: float, thresh_key: str) -> bool:
        """Finger is extended when its palm-relative projection ratio exceeds learned threshold."""
        ratio = self._proj(lms, mcp, tip, axis) / palm_len
        return ratio > self._thresh[thresh_key]

    def _thumb_up(self, lms: np.ndarray, palm_len: float) -> bool:
        """Thumb is extended when tip is far enough from index MCP (learned threshold)."""
        d = self._dist(lms, THUMB_TIP, INDEX_MCP) / palm_len
        return d > self._thresh["thumb_dist_thresh"]

    def _get_states(self, hand: HandData):
        """Returns (thumb, idx, mid, rng, pnk, palm_len, axis)."""
        lms      = hand.landmarks_norm
        axis     = self._palm_axis(lms)
        palm_len = self._palm_len(lms)

        thm = self._thumb_up(lms, palm_len)
        idx = self._finger_up(lms, INDEX_MCP,  INDEX_TIP,  axis, palm_len, "index_ext_thresh")
        mid = self._finger_up(lms, MIDDLE_MCP, MIDDLE_TIP, axis, palm_len, "middle_ext_thresh")
        rng = self._finger_up(lms, RING_MCP,   RING_TIP,   axis, palm_len, "ring_ext_thresh")
        pnk = self._finger_up(lms, PINKY_MCP,  PINKY_TIP,  axis, palm_len, "pinky_ext_thresh")
        return thm, idx, mid, rng, pnk, palm_len, axis

    # ── Classification ────────────────────────────────────────────────────────

    def _classify(self, hand: HandData) -> str:
        lms = hand.landmarks_norm
        thm, idx, mid, rng, pnk, palm_len, axis = self._get_states(hand)
        n = int(idx) + int(mid) + int(rng) + int(pnk)

        # 0 fingers
        if n == 0:
            if thm and pnk:
                return "SHAKA"
            if thm:
                proj_thumb = self._proj(lms, WRIST, THUMB_TIP, axis) / palm_len
                if proj_thumb > self._thresh["thumb_proj_thresh"]:
                    return "THUMBS_UP"
            return "CLOSED_FIST"

        # 1 finger (index only)
        if n == 1 and idx and not mid and not rng and not pnk:
            if thm:
                vt = lms[THUMB_TIP, :2] - lms[WRIST, :2]
                vi = lms[INDEX_TIP, :2]  - lms[WRIST, :2]
                nt, ni = float(np.linalg.norm(vt)), float(np.linalg.norm(vi))
                if nt > 1e-5 and ni > 1e-5:
                    cos_a = float(np.dot(vt, vi) / (nt * ni))
                    angle = math.degrees(math.acos(max(-1.0, min(1.0, cos_a))))
                    if angle > self._thresh["gun_angle_thresh"]:
                        return "GUN_SIGN"
            return "FINGER_POINT"

        # 2 fingers (index + middle only)
        if n == 2 and idx and mid and not rng and not pnk:
            return "PEACE_SIGN"

        # 3 fingers
        if n == 3:
            if idx and mid and rng and not pnk:
                return "THREE_FINGERS"
            if mid and rng and pnk and not idx:
                return "THREE_FINGERS"

        # 4 fingers
        if n == 4:
            return "OPEN_PALM"

        return "OPEN_PALM" if n >= 3 else "CLOSED_FIST"

    # ── Voting / hysteresis ───────────────────────────────────────────────────

    def _vote(self, slot: int, raw: str) -> str:
        if slot not in self._history:
            self._history[slot]   = deque(maxlen=_HISTORY_LEN)
            self._committed[slot] = raw

        self._history[slot].append(raw)

        counts: Dict[str, int] = {}
        for g in self._history[slot]:
            counts[g] = counts.get(g, 0) + 1

        current = self._committed[slot]
        best    = max(counts, key=counts.get)

        if best == current:
            if counts.get(current, 0) >= _HOLD_VOTES:
                return current
        else:
            if counts[best] >= _COMMIT_VOTES:
                self._committed[slot] = best
                return best
        return current

    def _process_hand(self, hand: HandData, slot: int, dt_ms: float) -> Optional[GestureResult]:
        raw  = self._classify(hand)
        name = self._vote(slot, raw)

        defn = ALL_GESTURES.get(name)
        if not defn:
            return None

        origin = hand.palm_center_px
        if name in ("FINGER_POINT", "GUN_SIGN"):
            origin = hand.index_tip_px
        elif name == "PEACE_SIGN":
            pi = hand.tip_px(INDEX_TIP); pm = hand.tip_px(MIDDLE_TIP)
            origin = ((pi[0] + pm[0]) * 0.5, (pi[1] + pm[1]) * 0.5)

        key = f"{name}_{slot}"
        if key not in self._hold_timers:
            self._hold_timers[key] = 0.0

        if self._cooldowns.get(name, 0.0) > 0:
            self._hold_timers[key] = 0.0
            return GestureResult(gesture_name=name, confidence=1.0, hold_progress=1.0,
                                 triggered=False, hands_used=1, hand_idx=slot, origin_px=origin)

        self._hold_timers[key] += dt_ms
        elapsed  = self._hold_timers[key]
        delay    = float(defn.activation_delay_ms)
        progress = min(elapsed / max(delay, 1.0), 1.0)

        triggered = False
        if elapsed >= delay:
            triggered = True
            self._hold_timers[key] = 0.0
            self._cooldowns[name]  = float(defn.cooldown_ms)
            logger.info("Slot %d TRIGGERED: %s", slot, name)

        return GestureResult(gesture_name=name, confidence=1.0, hold_progress=progress,
                             triggered=triggered, hands_used=1, hand_idx=slot, origin_px=origin)

    # ── Dual combos ───────────────────────────────────────────────────────────

    def _dual_combo(self, hands: List[HandData], v0: str, v1: str,
                    dt_ms: float) -> Optional[GestureResult]:
        h0, h1 = hands[0], hands[1]
        lms0, lms1 = h0.landmarks_norm, h1.landmarks_norm
        wdist = float(np.linalg.norm(lms0[WRIST, :2] - lms1[WRIST, :2]))

        dual: Optional[str] = None
        if   v0 == "OPEN_PALM"    and v1 == "OPEN_PALM":
            dual = "LOTUS" if wdist < 0.35 else "DUAL_PALMS"
        elif v0 == "FINGER_POINT" and v1 == "FINGER_POINT": dual = "DUAL_POINTS"
        elif v0 == "CLOSED_FIST"  and v1 == "CLOSED_FIST":  dual = "DUAL_FISTS"
        elif v0 == "PEACE_SIGN"   and v1 == "PEACE_SIGN":   dual = "DUAL_PEACE"

        if not dual:
            return None
        defn = ALL_GESTURES.get(dual)
        if not defn:
            return None

        p0 = h0.index_tip_px if "POINT" in dual else h0.palm_center_px
        p1 = h1.index_tip_px if "POINT" in dual else h1.palm_center_px
        ctr = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)

        if self._cooldowns.get(dual, 0.0) > 0:
            self._hold_timers[dual] = 0.0
            return GestureResult(gesture_name=dual, confidence=1.0, hold_progress=1.0,
                                 triggered=False, hands_used=2, hand_idx=None,
                                 origin_px=ctr, target_px=p1 if "POINT" in dual else None)

        self._hold_timers[dual] = self._hold_timers.get(dual, 0.0) + dt_ms
        elapsed  = self._hold_timers[dual]
        delay    = float(defn.activation_delay_ms)
        progress = min(elapsed / max(delay, 1.0), 1.0)

        triggered = False
        if elapsed >= delay:
            triggered = True
            self._hold_timers[dual] = 0.0
            self._cooldowns[dual]   = float(defn.cooldown_ms)
            logger.info("DUAL TRIGGERED: %s", dual)

        return GestureResult(gesture_name=dual, confidence=1.0, hold_progress=progress,
                             triggered=triggered, hands_used=2, hand_idx=None,
                             origin_px=ctr, target_px=p1 if "POINT" in dual else None)
