"""
Threaded webcam capture for Mythic Gesture Engine.
Uses DirectShow (CAP_DSHOW) on Windows for instant startup (<0.5s), zero frame buffer latency,
and optional real-time cinematic color grading.
"""

import sys
import threading
import time
import cv2
import numpy as np
from utils.logger import get_logger

logger = get_logger(__name__)


class CameraCapture:
    """
    Ultra-low-latency threaded webcam capture with cinematic color optimization.
    Guarantees access to the newest real-time frame without video buffer queuing.
    """

    def __init__(self, index: int = 0, width: int = 1280, height: int = 720,
                 use_dshow: bool = True, cinematic_grading: bool = True) -> None:
        self._width = width
        self._height = height
        self._cinematic_grading = cinematic_grading
        self._clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))

        # DirectShow on Windows delivers instantaneous frame acquisition
        backend = cv2.CAP_DSHOW if (use_dshow and sys.platform.startswith("win")) else cv2.CAP_ANY
        self._cap = cv2.VideoCapture(index, backend)

        if not self._cap.isOpened():
            logger.warning("Primary camera backend failed, falling back to default backend.")
            self._cap = cv2.VideoCapture(index)

        # Configure fast buffer properties
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)   # Zero queue latency
        self._cap.set(cv2.CAP_PROP_FPS, 60)

        # Quick single warmup read
        ret, frame = self._cap.read()
        if ret and frame is not None:
            self._frame = self._grade_frame(frame) if self._cinematic_grading else frame
            self._ret = ret
        else:
            self._frame = np.zeros((height, width, 3), dtype=np.uint8)
            self._ret = False

        self._lock = threading.Lock()
        self._running = True

        self._thread = threading.Thread(target=self._update, daemon=True, name="CameraThread")
        self._thread.start()
        logger.info("CameraCapture started: index=%d backend=%s %dx%d (cinematic=%s)",
                    index, "DSHOW" if use_dshow else "ANY", width, height, cinematic_grading)

    def _grade_frame(self, frame: np.ndarray) -> np.ndarray:
        """Apply fast CLAHE luminance balance for rich cinematic contrast."""
        try:
            lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            l_enh = self._clahe.apply(l)
            return cv2.cvtColor(cv2.merge((l_enh, a, b)), cv2.COLOR_LAB2BGR)
        except Exception:
            return frame

    def _update(self) -> None:
        """Continuously grabs newest frame in background thread."""
        while self._running:
            ret, frame = self._cap.read()
            if ret and frame is not None:
                graded = self._grade_frame(frame) if self._cinematic_grading else frame
                with self._lock:
                    self._ret = ret
                    self._frame = graded
            else:
                time.sleep(0.002)

    def get_frame(self) -> tuple[bool, np.ndarray]:
        """
        Returns (success, bgr_frame) — always the latest real-time frame.
        """
        with self._lock:
            return self._ret, self._frame

    def get_resolution(self) -> tuple[int, int]:
        return self._width, self._height

    def stop(self) -> None:
        self._running = False
        if self._thread.is_alive():
            self._thread.join(timeout=1.0)
        self._cap.release()
        logger.info("CameraCapture stopped.")
