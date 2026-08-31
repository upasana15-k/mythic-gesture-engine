"""
Rolling-average FPS counter for Mythic Gesture Engine.
"""

import time
from collections import deque


class FPSCounter:
    """Tracks frame times and exposes a smooth FPS reading."""

    def __init__(self, window: int = 60) -> None:
        """
        Args:
            window: Number of frames to average over.
        """
        self._window = window
        self._times: deque = deque(maxlen=window)
        self._last = time.perf_counter()

    def tick(self) -> float:
        """
        Call once per frame. Returns the delta time in seconds since last tick.
        """
        now = time.perf_counter()
        dt = now - self._last
        self._last = now
        self._times.append(dt)
        return dt

    @property
    def fps(self) -> float:
        """Current smoothed FPS."""
        if not self._times:
            return 0.0
        avg_dt = sum(self._times) / len(self._times)
        return 1.0 / avg_dt if avg_dt > 0 else 0.0

    @property
    def dt(self) -> float:
        """Last frame delta time in seconds."""
        return self._times[-1] if self._times else 0.016
