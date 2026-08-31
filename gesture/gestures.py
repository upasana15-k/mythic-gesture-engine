"""
Gesture definitions for Mythic Gesture Engine.
Intuitive, ultra-reliable discrete finger sign system for Single-Hand & Dual-Hand Casting.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class GestureDefinition:
    """Immutable descriptor for a single gesture type."""
    name: str
    display_name: str
    confidence_threshold: float  # [0, 1]
    activation_delay_ms: int     # ms before triggering
    cooldown_ms: int             # ms before same gesture can re-trigger
    description: str
    emoji: str = "✨"


# ─── Single Hand Gestures ───────────────────────────────────────────────────

# 0 fingers up: ✊ Closed Fist
CLOSED_FIST = GestureDefinition(
    name="CLOSED_FIST",
    display_name="Closed Fist",
    confidence_threshold=0.60,
    activation_delay_ms=60,
    cooldown_ms=1000,
    description="All fingers curled into a fist (0 fingers)",
    emoji="🔥"
)

# 1 finger up: 👆 Index Point
FINGER_POINT = GestureDefinition(
    name="FINGER_POINT",
    display_name="Finger Point",
    confidence_threshold=0.60,
    activation_delay_ms=60,
    cooldown_ms=1000,
    description="Only index finger pointing up (1 finger)",
    emoji="⚡"
)

# 2 fingers up: ✌️ Peace Sign
PEACE_SIGN = GestureDefinition(
    name="PEACE_SIGN",
    display_name="Peace Sign",
    confidence_threshold=0.60,
    activation_delay_ms=60,
    cooldown_ms=1000,
    description="Index and middle fingers up (2 fingers)",
    emoji="❄️"
)

# 3 fingers up: 3️⃣ Three Fingers
THREE_FINGERS = GestureDefinition(
    name="THREE_FINGERS",
    display_name="Three Fingers",
    confidence_threshold=0.60,
    activation_delay_ms=60,
    cooldown_ms=1000,
    description="Index, middle, and ring fingers up (3 fingers)",
    emoji="🌀"
)

# 4/5 fingers up: 🖐️ Open Palm
OPEN_PALM = GestureDefinition(
    name="OPEN_PALM",
    display_name="Open Palm",
    confidence_threshold=0.60,
    activation_delay_ms=60,
    cooldown_ms=1000,
    description="All fingers open and spread out (4-5 fingers)",
    emoji="🌸"
)

# 👍 Thumbs Up
THUMBS_UP = GestureDefinition(
    name="THUMBS_UP",
    display_name="Thumbs Up",
    confidence_threshold=0.60,
    activation_delay_ms=60,
    cooldown_ms=1000,
    description="Thumb pointing up with fist closed (Thumbs Up)",
    emoji="🌑"
)

# 👈 Finger Gun
GUN_SIGN = GestureDefinition(
    name="GUN_SIGN",
    display_name="Finger Gun",
    confidence_threshold=0.60,
    activation_delay_ms=60,
    cooldown_ms=1000,
    description="Thumb and index finger pointing (L-shape / Gun)",
    emoji="💧"
)

# 🤙 Shaka
SHAKA = GestureDefinition(
    name="SHAKA",
    display_name="Shaka Sign",
    confidence_threshold=0.60,
    activation_delay_ms=60,
    cooldown_ms=1000,
    description="Thumb and pinky extended, middle 3 curled (Hang Loose)",
    emoji="✨"
)

# ─── Dual Hand Combo Gestures ───────────────────────────────────────────────

# 👐 Lotus
LOTUS = GestureDefinition(
    name="LOTUS",
    display_name="Lotus Transcendence",
    confidence_threshold=0.60,
    activation_delay_ms=80,
    cooldown_ms=1200,
    description="Both hands open with palms or wrists close together",
    emoji="🌸"
)

# 👆👆 Dual Points (Connecting Lightning Beam)
DUAL_POINTS = GestureDefinition(
    name="DUAL_POINTS",
    display_name="Twin Arc Lightning",
    confidence_threshold=0.60,
    activation_delay_ms=80,
    cooldown_ms=1200,
    description="Both hands pointing — creates a lightning arc connecting both index tips",
    emoji="⚡"
)

# ✊✊ Dual Fists (Meteor Cataclysm)
DUAL_FISTS = GestureDefinition(
    name="DUAL_FISTS",
    display_name="Meteor Cataclysm",
    confidence_threshold=0.60,
    activation_delay_ms=80,
    cooldown_ms=1200,
    description="Both hands closed into fists — twin inferno explosion",
    emoji="🔥"
)

# ✌️✌️ Dual Peace (Absolute Zero Blizzard)
DUAL_PEACE = GestureDefinition(
    name="DUAL_PEACE",
    display_name="Absolute Zero",
    confidence_threshold=0.60,
    activation_delay_ms=80,
    cooldown_ms=1200,
    description="Both hands peace signs — screen-wide glacial storm",
    emoji="❄️"
)

# 🖐️🖐️ Dual Palms (Solar Flare Nova)
DUAL_PALMS = GestureDefinition(
    name="DUAL_PALMS",
    display_name="Solar Flare Nova",
    confidence_threshold=0.60,
    activation_delay_ms=80,
    cooldown_ms=1200,
    description="Both hands open spread wide — twin solar blossom nova",
    emoji="🌸"
)


# Registry: name → definition
ALL_GESTURES = {
    g.name: g for g in [
        CLOSED_FIST, FINGER_POINT, PEACE_SIGN, THREE_FINGERS,
        OPEN_PALM, THUMBS_UP, GUN_SIGN, SHAKA,
        LOTUS, DUAL_POINTS, DUAL_FISTS, DUAL_PEACE, DUAL_PALMS
    ]
}
