"""
MediaPipe Hands wrapper for Mythic Gesture Engine.
Optimized for real-time low-latency hand tracking (<8ms inference).
"""

import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple, Dict

import cv2
import numpy as np
import mediapipe as mp

from utils.logger import get_logger

logger = get_logger(__name__)

# Landmark indices for convenience
WRIST         = 0
THUMB_CMC     = 1;  THUMB_MCP    = 2;  THUMB_IP     = 3;  THUMB_TIP    = 4
INDEX_MCP     = 5;  INDEX_PIP    = 6;  INDEX_DIP    = 7;  INDEX_TIP    = 8
MIDDLE_MCP    = 9;  MIDDLE_PIP   = 10; MIDDLE_DIP   = 11; MIDDLE_TIP   = 12
RING_MCP      = 13; RING_PIP     = 14; RING_DIP     = 15; RING_TIP     = 16
PINKY_MCP     = 17; PINKY_PIP    = 18; PINKY_DIP    = 19; PINKY_TIP    = 20

_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
_MODEL_DIR = Path(__file__).parent.parent / "models"
_MODEL_PATH = _MODEL_DIR / "hand_landmarker.task"


@dataclass
class HandData:
    """Structured hand landmark data for a single detected hand."""
    landmarks_norm: np.ndarray  # Normalized coords [0,1] — shape (21, 3) (x, y, z)
    landmarks_px: np.ndarray    # Pixel coords — shape (21, 2) (x_px, y_px)
    handedness: str             # "Left" or "Right"
    confidence: float           # Detection confidence

    @property
    def wrist_px(self) -> Tuple[float, float]:
        return (float(self.landmarks_px[WRIST, 0]),
                float(self.landmarks_px[WRIST, 1]))

    @property
    def palm_center_px(self) -> Tuple[float, float]:
        indices = [WRIST, INDEX_MCP, MIDDLE_MCP, RING_MCP, PINKY_MCP]
        pts = self.landmarks_px[indices]
        cx, cy = float(np.mean(pts[:, 0])), float(np.mean(pts[:, 1]))
        return (cx, cy)

    @property
    def index_tip_px(self) -> Tuple[float, float]:
        return (float(self.landmarks_px[INDEX_TIP, 0]),
                float(self.landmarks_px[INDEX_TIP, 1]))

    def tip_px(self, finger_tip_index: int) -> Tuple[float, float]:
        return (float(self.landmarks_px[finger_tip_index, 0]),
                float(self.landmarks_px[finger_tip_index, 1]))


def _ensure_model_exists() -> Path:
    """Download hand_landmarker.task if not present."""
    _MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if not _MODEL_PATH.exists():
        logger.info("Downloading MediaPipe hand_landmarker.task model...")
        urllib.request.urlretrieve(_MODEL_URL, str(_MODEL_PATH))
        logger.info("Model saved to %s", _MODEL_PATH)
    return _MODEL_PATH


class HandTracker:
    """
    Wraps MediaPipe Hand Landmark detection.
    High-speed downsampled inference + EMA landmark smoothing.
    """

    def __init__(self, max_hands: int = 2,
                 min_detection_confidence: float = 0.5,
                 min_tracking_confidence: float = 0.5) -> None:
        self.max_hands = max_hands
        self.use_tasks_api = False
        self._prev_landmarks: Dict[int, np.ndarray] = {}

        # Legacy solutions API
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "hands"):
            try:
                self._mp_hands = mp.solutions.hands
                self._hands = self._mp_hands.Hands(
                    static_image_mode=False,
                    max_num_hands=max_hands,
                    min_detection_confidence=min_detection_confidence,
                    min_tracking_confidence=min_tracking_confidence,
                    model_complexity=1
                )
                logger.info("HandTracker initialized using MediaPipe Solutions API.")
                return
            except Exception as exc:
                logger.warning("Legacy solutions API failed (%s). Falling back to Tasks API.", exc)

        # Tasks API pathway
        model_path = _ensure_model_exists()
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision

        base_options = python.BaseOptions(model_asset_path=str(model_path))
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=max_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self._landmarker = vision.HandLandmarker.create_from_options(options)
        self.use_tasks_api = True
        logger.info("HandTracker initialized using MediaPipe Tasks API (%s).", model_path.name)

    def _smooth_landmarks(self, idx: int, raw_norm: np.ndarray, alpha: float = 0.85) -> np.ndarray:
        """Low-latency EMA smoothing."""
        if idx in self._prev_landmarks:
            smoothed = alpha * raw_norm + (1.0 - alpha) * self._prev_landmarks[idx]
        else:
            smoothed = raw_norm
        self._prev_landmarks[idx] = smoothed
        return smoothed

    def process(self, bgr_frame: np.ndarray) -> List[HandData]:
        """
        Processes frame with downscaled inference for maximum FPS and zero tracking lag.
        """
        h, w = bgr_frame.shape[:2]

        # Fast downscale for neural net input (e.g. 640x360)
        target_w, target_h = 640, 360
        if w > target_w or h > target_h:
            small_bgr = cv2.resize(bgr_frame, (target_w, target_h), interpolation=cv2.INTER_LINEAR)
            rgb = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2RGB)
        else:
            rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)

        hands: List[HandData] = []

        if not self.use_tasks_api:
            rgb.flags.writeable = False
            results = self._hands.process(rgb)
            rgb.flags.writeable = True

            if not results.multi_hand_landmarks:
                self._prev_landmarks.clear()
                return hands

            handedness_list = results.multi_handedness or []
            for i, hand_lms in enumerate(results.multi_hand_landmarks):
                raw_norm = np.array([[lm.x, lm.y, lm.z] for lm in hand_lms.landmark], dtype=np.float32)
                norm = self._smooth_landmarks(i, raw_norm)
                px   = norm[:, :2] * np.array([w, h], dtype=np.float32)
                side = "Right"
                conf = 1.0
                if i < len(handedness_list):
                    cls = handedness_list[i].classification[0]
                    side = cls.label
                    conf = float(cls.score)
                hands.append(HandData(landmarks_norm=norm, landmarks_px=px, handedness=side, confidence=conf))
            return hands

        # Tasks API pathway
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        results = self._landmarker.detect(mp_image)

        if not results.hand_landmarks:
            self._prev_landmarks.clear()
            return hands

        for i, hand_lms in enumerate(results.hand_landmarks):
            first = hand_lms[0]
            if hasattr(first, 'x'):
                raw_norm = np.array([[lm.x, lm.y, lm.z] for lm in hand_lms], dtype=np.float32)
            else:
                raw_norm = np.array(hand_lms, dtype=np.float32)
                if raw_norm.shape[1] == 2:
                    raw_norm = np.hstack([raw_norm, np.zeros((raw_norm.shape[0], 1), dtype=np.float32)])

            norm = self._smooth_landmarks(i, raw_norm)
            px   = norm[:, :2] * np.array([w, h], dtype=np.float32)
            side = "Right"
            conf = 1.0
            if i < len(results.handedness):
                cls = results.handedness[i][0]
                side = cls.category_name
                conf = float(cls.score)
            hands.append(HandData(landmarks_norm=norm, landmarks_px=px, handedness=side, confidence=conf))

        return hands

    def close(self) -> None:
        if self.use_tasks_api:
            self._landmarker.close()
        else:
            self._hands.close()
        logger.info("HandTracker closed.")
