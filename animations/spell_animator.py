"""
Timeline Keyframe Spell Animator for Mythic Gesture Engine.
Supports keyframe sequencing and easing functions.
"""

from typing import Callable, List, Tuple
from utils.math_utils import ease_in_out, ease_elastic, ease_bounce, lerp


class Keyframe:
    """Single keyframe in a spell timeline."""
    def __init__(self, time_s: float, value: float, easing: Callable[[float], float] = ease_in_out) -> None:
        self.time_s = time_s
        self.value = value
        self.easing = easing


class Timeline:
    """Sequence of keyframes evaluated over time."""
    def __init__(self, keyframes: List[Keyframe]) -> None:
        self.keyframes = sorted(keyframes, key=lambda k: k.time_s)

    def evaluate(self, t: float) -> float:
        if not self.keyframes:
            return 0.0
        if t <= self.keyframes[0].time_s:
            return self.keyframes[0].value
        if t >= self.keyframes[-1].time_s:
            return self.keyframes[-1].value

        # Find segment
        for i in range(len(self.keyframes) - 1):
            k1 = self.keyframes[i]
            k2 = self.keyframes[i + 1]
            if k1.time_s <= t <= k2.time_s:
                duration = k2.time_s - k1.time_s
                if duration <= 0:
                    return k2.value
                norm_t = (t - k1.time_s) / duration
                eased_t = k2.easing(norm_t)
                return lerp(k1.value, k2.value, eased_t)
        return self.keyframes[-1].value
