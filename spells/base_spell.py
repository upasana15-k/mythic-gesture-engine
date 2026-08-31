"""
Abstract Base Class for all spells in Mythic Gesture Engine.
Supports single-hand tracking and dual-hand casting.
"""

from abc import ABC, abstractmethod
from typing import Tuple, Optional, List
from gesture.hand_tracker import HandData
from particles.particle_system import ParticleSystem
from renderer.gl_renderer import GLRenderer


class BaseSpell(ABC):
    """
    Abstract Base Class defining the lifecycle of a magical spell.
    """

    def __init__(self, name: str, display_name: str, duration: float = 4.0) -> None:
        self.name = name
        self.display_name = display_name
        self.duration = duration
        self.elapsed = 0.0
        self.active = False
        self.origin: Tuple[float, float] = (640.0, 360.0)
        self.target_origin: Optional[Tuple[float, float]] = None
        self.hand_idx: Optional[int] = 0   # 0, 1, or None (dual combo)

    @abstractmethod
    def activate(self, origin: Tuple[float, float], hands: List[HandData],
                 hand_idx: Optional[int] = 0,
                 target_origin: Optional[Tuple[float, float]] = None) -> None:
        """Called once when the spell is triggered."""
        self.origin = origin
        self.target_origin = target_origin
        self.hand_idx = hand_idx
        self.elapsed = 0.0
        self.active = True

    @abstractmethod
    def update(self, dt: float, hands: List[HandData],
               particles: ParticleSystem, audio_engine, screen_fx) -> None:
        """Called every frame to advance spell logic, update particles, sounds, and camera effects."""
        if not self.active:
            return
        self.elapsed += dt

    @abstractmethod
    def render(self, renderer: GLRenderer) -> None:
        """Render any custom GL elements (lightning, shaders, etc.)."""
        pass

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Render high-definition procedural 2D/3D overlays (blooming flowers, vines, runes)."""
        pass

    def is_complete(self) -> bool:
        """True if the spell has finished its animation timeline."""
        return self.elapsed >= self.duration

    def destroy(self) -> None:
        """Cleanup when spell completes."""
        self.active = False
