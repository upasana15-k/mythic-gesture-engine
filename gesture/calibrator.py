"""
Gesture Calibrator for Mythic Gesture Engine.

Records the user's actual hand landmark proportions for each gesture,
computes personalized thresholds, and saves/loads them from JSON.

Usage:
  Press C in the main window to start calibration.
  Hold each pose for 3 seconds as instructed on screen.
  Calibration is saved to config/gesture_calibration.json and
  auto-loaded on every future run.
"""

import json
import math
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from gesture.hand_tracker import (
    HandData,
    WRIST, THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP,
    INDEX_MCP, MIDDLE_MCP, RING_MCP, PINKY_MCP,
    INDEX_PIP, MIDDLE_PIP, RING_PIP, PINKY_PIP,
    THUMB_IP, THUMB_MCP,
)
from utils.logger import get_logger

logger = get_logger(__name__)

_CALIB_PATH = Path(__file__).parent.parent / "config" / "gesture_calibration.json"

# Calibration poses in order — (gesture_name, instruction, expected_finger_states)
# expected_finger_states: (thumb, index, middle, ring, pinky) True=extended False=curled
_CALIBRATION_POSES = [
    ("CLOSED_FIST",   "Make a FIST",                          (False, False, False, False, False)),
    ("OPEN_PALM",     "Open your PALM (all 5 fingers up)",    (True,  True,  True,  True,  True)),
    ("FINGER_POINT",  "Point with INDEX finger only",         (False, True,  False, False, False)),
    ("PEACE_SIGN",    "Show PEACE SIGN (V sign)",             (False, True,  True,  False, False)),
    ("THREE_FINGERS", "Hold up THREE fingers",                (False, True,  True,  True,  False)),
    ("THUMBS_UP",     "Give a THUMBS UP",                     (True,  False, False, False, False)),
    ("GUN_SIGN",      "Make a GUN SIGN (L-shape)",            (True,  True,  False, False, False)),
    ("SHAKA",         "Show SHAKA (thumb + pinky)",           (True,  False, False, False, True)),
]

_HOLD_SECONDS = 3.0   # seconds to hold each pose
_MIN_SAMPLES  = 45    # minimum valid frames for reliable stats


class GestureCalibrator:
    """
    Interactive calibration wizard that learns the user's hand proportions.
    Run from main loop while frames are available.
    """

    def __init__(self, width: int = 1280, height: int = 720) -> None:
        self.width  = width
        self.height = height
        self.is_active   = False
        self.is_complete = False

        self._pose_idx  = 0
        self._samples: Dict[str, List[Dict]] = {}  # gesture -> list of per-frame measurements
        self._pose_start_time = 0.0
        self._countdown = 3.0  # "get ready" countdown before recording

        # Thresholds to be learned (initialized to defaults, overwritten after calibration)
        self._thresholds: Dict = {}

    # ── Public API ────────────────────────────────────────────────────────────

    def start(self) -> None:
        self._pose_idx       = 0
        self._samples        = {}
        self._pose_start_time = time.monotonic()
        self._countdown      = 3.0
        self.is_active       = True
        self.is_complete     = False
        logger.info("Gesture calibration started.")

    def process_frame(self, frame: np.ndarray, hands: List[HandData], dt: float) -> np.ndarray:
        """
        Call every frame during calibration. Overlays calibration UI on frame.
        Returns the annotated frame.
        """
        if not self.is_active or self.is_complete:
            return frame

        overlay = frame.copy()
        pose_name, instruction, expected = _CALIBRATION_POSES[self._pose_idx]
        elapsed = time.monotonic() - self._pose_start_time

        # Darken background for readability
        cv2.rectangle(overlay, (0, 0), (self.width, self.height), (0, 0, 0), -1)
        frame = cv2.addWeighted(frame, 0.4, overlay, 0.6, 0)

        # Title
        cv2.putText(frame, "GESTURE CALIBRATION", (self.width // 2 - 220, 55),
                    cv2.FONT_HERSHEY_DUPLEX, 1.1, (220, 180, 255), 2, cv2.LINE_AA)

        # Step indicator
        step_text = f"Step {self._pose_idx + 1} / {len(_CALIBRATION_POSES)}"
        cv2.putText(frame, step_text, (self.width // 2 - 90, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (180, 200, 255), 1, cv2.LINE_AA)

        # Instruction
        cv2.putText(frame, instruction, (self.width // 2 - 280, self.height // 2 - 40),
                    cv2.FONT_HERSHEY_DUPLEX, 1.2, (255, 220, 80), 2, cv2.LINE_AA)

        hand_visible = len(hands) > 0

        if elapsed < self._countdown:
            # Countdown phase
            remaining = int(self._countdown - elapsed) + 1
            msg = f"Get ready...  {remaining}"
            cv2.putText(frame, msg, (self.width // 2 - 160, self.height // 2 + 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (120, 220, 120), 2, cv2.LINE_AA)
            if not hand_visible:
                cv2.putText(frame, "Show your hand to the camera",
                            (self.width // 2 - 200, self.height // 2 + 90),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 180, 100), 1, cv2.LINE_AA)

        else:
            # Recording phase
            record_elapsed = elapsed - self._countdown
            record_progress = min(record_elapsed / _HOLD_SECONDS, 1.0)

            if hand_visible:
                # Record sample
                self._record_sample(pose_name, hands[0])
                status = "RECORDING..."
                status_color = (80, 255, 120)
            else:
                status = "HAND NOT VISIBLE — show your hand"
                status_color = (80, 120, 255)

            cv2.putText(frame, status, (self.width // 2 - 180, self.height // 2 + 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, status_color, 2, cv2.LINE_AA)

            # Progress bar
            bar_x, bar_y, bar_w, bar_h = self.width // 2 - 250, self.height // 2 + 70, 500, 24
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (40, 40, 60), -1)
            filled = int(bar_w * record_progress)
            if filled > 0:
                cv2.rectangle(frame, (bar_x, bar_y), (bar_x + filled, bar_y + bar_h),
                              (80, 200, 255), -1)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h),
                          (160, 160, 200), 1)

            # Sample count
            n = len(self._samples.get(pose_name, []))
            cv2.putText(frame, f"Samples: {n}", (bar_x, bar_y + bar_h + 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (160, 200, 160), 1, cv2.LINE_AA)

            # Advance to next pose
            if record_elapsed >= _HOLD_SECONDS:
                self._advance()
                return frame

        # Key hint
        cv2.putText(frame, "Press ESC to cancel calibration",
                    (16, self.height - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (160, 140, 180), 1, cv2.LINE_AA)

        return frame

    def cancel(self) -> None:
        self.is_active = False
        logger.info("Calibration cancelled.")

    # ── Sample recording ──────────────────────────────────────────────────────

    def _record_sample(self, pose_name: str, hand: HandData) -> None:
        lms = hand.landmarks_norm
        palm_len = self._palm_len(lms)
        if palm_len < 0.02:
            return

        axis = self._palm_axis(lms)

        # Record projection ratios for each finger
        sample = {
            "palm_len": float(palm_len),
            "idx_proj":  self._proj(lms, INDEX_MCP,  INDEX_TIP,  axis) / palm_len,
            "mid_proj":  self._proj(lms, MIDDLE_MCP, MIDDLE_TIP, axis) / palm_len,
            "rng_proj":  self._proj(lms, RING_MCP,   RING_TIP,   axis) / palm_len,
            "pnk_proj":  self._proj(lms, PINKY_MCP,  PINKY_TIP,  axis) / palm_len,
            "thm_dist":  self._dist(lms, THUMB_TIP,  INDEX_MCP)        / palm_len,
            "thm_ip_d":  self._dist(lms, THUMB_IP,   INDEX_MCP)        / palm_len,
            "thm_proj":  self._proj(lms, WRIST,      THUMB_TIP,  axis) / palm_len,
            "gun_angle": self._thumb_index_angle(lms),
        }

        if pose_name not in self._samples:
            self._samples[pose_name] = []
        self._samples[pose_name].append(sample)

    # ── Advance to next pose / finish ─────────────────────────────────────────

    def _advance(self) -> None:
        self._pose_idx += 1
        self._pose_start_time = time.monotonic()
        self._countdown = 2.5

        if self._pose_idx >= len(_CALIBRATION_POSES):
            self._finish()

    def _finish(self) -> None:
        logger.info("Calibration recording complete. Computing thresholds...")
        thresholds = self._compute_thresholds()
        if thresholds:
            self._thresholds = thresholds
            self._save(thresholds)
            logger.info("Calibration saved to %s", _CALIB_PATH)
        self.is_active   = False
        self.is_complete = True

    # ── Threshold computation ─────────────────────────────────────────────────

    def _compute_thresholds(self) -> Optional[Dict]:
        """
        Compute personalized thresholds by finding the midpoint between
        the distribution of extended vs curled measurements for each finger.
        """
        finger_keys = ["idx_proj", "mid_proj", "rng_proj", "pnk_proj"]
        finger_names = ["index", "middle", "ring", "pinky"]

        # Extended baseline: OPEN_PALM for all fingers
        # Curled baseline: CLOSED_FIST for all fingers
        palm_samples   = self._samples.get("OPEN_PALM",    [])
        fist_samples   = self._samples.get("CLOSED_FIST",  [])
        thumbup_samples = self._samples.get("THUMBS_UP",   [])
        gun_samples    = self._samples.get("GUN_SIGN",     [])

        if len(palm_samples) < _MIN_SAMPLES or len(fist_samples) < _MIN_SAMPLES:
            logger.warning("Not enough samples for reliable calibration.")
            return None

        thresholds = {}

        # Per-finger extension threshold
        for key, name in zip(finger_keys, finger_names):
            ext_vals  = [s[key] for s in palm_samples]
            curl_vals = [s[key] for s in fist_samples]
            ext_mean  = float(np.mean(ext_vals))
            curl_mean = float(np.mean(curl_vals))
            # Threshold is 60% of the way from curl to extended
            # (biased toward extended: requires clear extension to register)
            thresh = curl_mean + 0.60 * (ext_mean - curl_mean)
            thresholds[f"{name}_ext_thresh"] = thresh
            # Also store the means for diagnostics
            thresholds[f"{name}_ext_mean"]  = ext_mean
            thresholds[f"{name}_curl_mean"] = curl_mean
            logger.debug("Finger %s: curl=%.3f ext=%.3f thresh=%.3f",
                         name, curl_mean, ext_mean, thresh)

        # Thumb extension threshold (distance from thumb tip to index MCP / palm_len)
        if thumbup_samples and fist_samples:
            thm_ext  = [s["thm_dist"] for s in thumbup_samples]
            thm_curl = [s["thm_dist"] for s in fist_samples]
            thresholds["thumb_dist_thresh"] = (float(np.mean(thm_curl)) +
                                               0.55 * (float(np.mean(thm_ext)) - float(np.mean(thm_curl))))
            # Thumb projection threshold (for THUMBS_UP detection)
            thm_proj_ext  = [s["thm_proj"] for s in thumbup_samples]
            thm_proj_curl = [s["thm_proj"] for s in fist_samples]
            thresholds["thumb_proj_thresh"] = (float(np.mean(thm_proj_curl)) +
                                               0.60 * (float(np.mean(thm_proj_ext)) - float(np.mean(thm_proj_curl))))

        # GUN_SIGN angle threshold
        if gun_samples and palm_samples:
            gun_angles  = [s["gun_angle"] for s in gun_samples]
            palm_angles = [s["gun_angle"] for s in palm_samples]
            # When making a gun, thumb-index angle is high; when palm it's lower
            thresholds["gun_angle_thresh"] = float(np.mean(gun_angles)) * 0.70

        thresholds["calibrated"] = True
        return thresholds

    # ── Persistence ───────────────────────────────────────────────────────────

    def _save(self, thresholds: Dict) -> None:
        _CALIB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(_CALIB_PATH, "w") as f:
            json.dump(thresholds, f, indent=2)

    @staticmethod
    def load() -> Optional[Dict]:
        if not _CALIB_PATH.exists():
            return None
        try:
            with open(_CALIB_PATH) as f:
                data = json.load(f)
            if data.get("calibrated"):
                logger.info("Loaded gesture calibration from %s", _CALIB_PATH)
                return data
        except Exception as e:
            logger.warning("Failed to load calibration: %s", e)
        return None

    def get_thresholds(self) -> Dict:
        return self._thresholds

    # ── Geometry helpers ──────────────────────────────────────────────────────

    @staticmethod
    def _palm_len(lms: np.ndarray) -> float:
        dx = lms[MIDDLE_MCP, 0] - lms[WRIST, 0]
        dy = lms[MIDDLE_MCP, 1] - lms[WRIST, 1]
        return math.sqrt(dx * dx + dy * dy)

    @staticmethod
    def _palm_axis(lms: np.ndarray) -> np.ndarray:
        v = lms[MIDDLE_MCP, :2] - lms[WRIST, :2]
        n = float(np.linalg.norm(v))
        return v / max(n, 1e-6)

    @staticmethod
    def _proj(lms: np.ndarray, a: int, b: int, axis: np.ndarray) -> float:
        return float(np.dot(lms[b, :2] - lms[a, :2], axis))

    @staticmethod
    def _dist(lms: np.ndarray, a: int, b: int) -> float:
        return float(np.linalg.norm(lms[a, :2] - lms[b, :2]))

    @staticmethod
    def _thumb_index_angle(lms: np.ndarray) -> float:
        vt = lms[THUMB_TIP, :2] - lms[WRIST, :2]
        vi = lms[INDEX_TIP, :2] - lms[WRIST, :2]
        nt, ni = float(np.linalg.norm(vt)), float(np.linalg.norm(vi))
        if nt < 1e-5 or ni < 1e-5:
            return 0.0
        cos_a = float(np.dot(vt, vi) / (nt * ni))
        return math.degrees(math.acos(max(-1.0, min(1.0, cos_a))))
