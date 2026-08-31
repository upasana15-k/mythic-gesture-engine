"""
Spell Manager for Mythic Gesture Engine.
Maps gestures to spell classes, manages spell lifecycle and active instances.
Supports dual-hand simultaneous casting without interrupting running animations.
"""

from typing import Dict, List, Optional, Type
from spells.base_spell import BaseSpell
from spells.fire_spell import FireSpell
from spells.lightning_spell import LightningSpell
from spells.water_spell import WaterSpell
from spells.flower_spell import FlowerSpell
from spells.wind_spell import WindSpell
from spells.shadow_spell import ShadowSpell
from spells.ice_spell import IceSpell

from gesture.hand_tracker import HandData
from gesture.recognizer import GestureResult
from particles.particle_system import ParticleSystem
from renderer.gl_renderer import GLRenderer
from utils.logger import get_logger

logger = get_logger(__name__)


# ── Single-hand gesture → spell map ─────────────────────────────────────────
GESTURE_SPELL_MAP: Dict[str, Type[BaseSpell]] = {
    "CLOSED_FIST":   FireSpell,       # ✊ 0 fingers  → 🔥 Inferno Phoenix
    "FINGER_POINT":  LightningSpell,  # 👆 1 finger   → ⚡ Thunder Tempest
    "PEACE_SIGN":    IceSpell,        # ✌️ 2 fingers   → ❄️ Glacial Blizzard
    "THREE_FINGERS": WindSpell,       # 3️⃣ 3 fingers   → 🌀 Cyclone Tempest
    "OPEN_PALM":     FlowerSpell,     # 🖐️ 4-5 fingers → 🌸 Nature Bloom
    "THUMBS_UP":     ShadowSpell,     # 👍 Thumbs Up   → 🌑 Eclipse Void
    "GUN_SIGN":      WaterSpell,      # 👈 Finger Gun  → 💧 Water Torrent
    "SHAKA":         ShadowSpell,     # 🤙 Shaka       → 🌑 Eclipse Void
    # Dual-hand combos
    "LOTUS":         FlowerSpell,     # 👐 Lotus       → 🌸 Solar Lotus
    "DUAL_POINTS":   LightningSpell,  # ⚡⚡ Twin Arc Lightning
    "DUAL_FISTS":    FireSpell,       # 🔥🔥 Meteor Cataclysm
    "DUAL_PEACE":    IceSpell,        # ❄️❄️ Absolute Zero
    "DUAL_PALMS":    FlowerSpell,     # 🌸🌸 Solar Flare Nova
}


class SpellManager:
    """
    Central manager for magical spells.
    Handles multi-hand gesture triggering, active spell updates, rendering, and lifecycle.
    """

    def __init__(self) -> None:
        self.active_spells: List[BaseSpell] = []
        self.current_spell_name: Optional[str] = None
        self.last_triggered_spell: Optional[str] = None

    def handle_gestures(self, gesture_results: List[GestureResult], hands: List[HandData]) -> None:
        """
        Processes a list of GestureResults (one per hand, or dual-combo).
        Activates new spells immediately on trigger without resetting in-progress spells.
        """
        for gesture_result in gesture_results:
            if not gesture_result.triggered:
                continue
            self._activate_spell(gesture_result, hands)

    def _activate_spell(self, gesture_result: GestureResult, hands: List[HandData]) -> Optional[BaseSpell]:
        gesture_name = gesture_result.gesture_name
        spell_cls = GESTURE_SPELL_MAP.get(gesture_name)
        if not spell_cls:
            return None

        origin = gesture_result.origin_px
        h_idx = gesture_result.hand_idx

        # Prevent duplicate retriggering: if this exact spell is already actively casting
        # on this hand/slot and hasn't finished, let its animation continue uninterrupted!
        for existing in self.active_spells:
            if isinstance(existing, spell_cls) and existing.hand_idx == h_idx:
                if existing.elapsed < existing.duration * 0.8:
                    return existing

        # Evict oldest spell if we already have 3 active instances
        if len(self.active_spells) >= 3:
            old = self.active_spells.pop(0)
            old.destroy()

        spell = spell_cls()
        spell.activate(
            origin=origin,
            hands=hands,
            hand_idx=h_idx,
            target_origin=gesture_result.target_px
        )
        self.active_spells.append(spell)
        self.current_spell_name = spell.display_name
        self.last_triggered_spell = spell.display_name

        logger.info("Spell activated: %s (hand=%s) at (%.0f, %.0f)",
                    spell.display_name, h_idx, origin[0], origin[1])
        return spell

    def update(self, dt: float, hands: List[HandData],
               particles: ParticleSystem, audio_engine, screen_fx) -> None:
        """Update all active spells, remove completed ones."""
        remaining: List[BaseSpell] = []
        for spell in self.active_spells:
            spell.update(dt, hands, particles, audio_engine, screen_fx)
            if not spell.is_complete():
                remaining.append(spell)
            else:
                spell.destroy()
                logger.info("Spell completed: %s", spell.display_name)

        self.active_spells = remaining
        if not self.active_spells:
            self.current_spell_name = None

    def render(self, renderer: GLRenderer) -> None:
        """Render active spell GPU elements."""
        for spell in self.active_spells:
            spell.render(renderer)
        if not self.active_spells:
            renderer.clear_lightning()

    def draw_overlay(self, canvas, hands: List[HandData]) -> None:
        """Draw high-definition procedural visual overlays for active spells."""
        for spell in self.active_spells:
            spell.draw_overlay(canvas, hands)
