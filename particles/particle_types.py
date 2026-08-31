"""
Particle type constants for Mythic Gesture Engine.
These integer IDs are passed to the particle.frag shader to select
the point-sprite shape rendered for each particle.
"""

# Maps to branching logic in particle.frag
SOFT_CIRCLE = 0   # General purpose, fire, smoke, water mist
SPARK       = 1   # Lightning sparks, embers, dark energy
RING        = 2   # Shockwave rings, orbs
STAR        = 3   # Magic dust, pollen, ice crystals
PETAL       = 4   # Flower petals, leaves
SNOWFLAKE   = 5   # Ice and snow
CIRCLE      = 6   # Water droplets, bubbles

# Human-readable names for debug display
PARTICLE_TYPE_NAMES = {
    SOFT_CIRCLE: "Soft Circle",
    SPARK:       "Spark",
    RING:        "Ring",
    STAR:        "Star",
    PETAL:       "Petal",
    SNOWFLAKE:   "Snowflake",
    CIRCLE:      "Circle",
}
