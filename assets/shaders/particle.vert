#version 330 core

// Per-particle attributes
in vec2  in_position;
in vec4  in_color_start;
in vec4  in_color_end;
in float in_size;
in float in_life_frac;
in float in_rotation;
in int   in_type;

uniform vec2 u_resolution;

out vec4  v_color;
out float v_life_frac;
out float v_rotation;
flat out int v_type;

void main() {
    vec2 ndc = (in_position / u_resolution) * 2.0 - 1.0;
    ndc.y = -ndc.y;

    gl_Position = vec4(ndc, 0.0, 1.0);

    float t = in_life_frac;
    float size_curve;

    // Type 8 (Blooming Flower) and Type 10 (Lotus) grow dynamically as they bloom
    if (in_type == 8 || in_type == 10) {
        if (t < 0.28) {
            // Buds start small (0.4x) and expand to full size as petals open!
            size_curve = 0.40 + 0.60 * (t / 0.28);
        } else if (t < 0.78) {
            // Full bloom plateau
            size_curve = 1.0;
        } else {
            // Graceful fade
            size_curve = 1.0 - smoothstep(0.78, 1.0, t) * 0.85;
        }
    } else {
        if (t < 0.08) {
            size_curve = t / 0.08;
        } else if (t < 0.75) {
            size_curve = 1.0;
        } else {
            size_curve = 1.0 - smoothstep(0.75, 1.0, t) * 0.90;
        }
    }

    // Size multipliers per particle type:
    // Type 10 (Celestial Lotus): 1.8x boost
    // Type 8 (Blooming Flower): 1.55x boost
    // Type 4 (3D Petal): 1.30x boost
    // Type 9 (Emerald Leaf): 1.25x boost
    float size_mult = 1.0;
    if      (in_type == 10) size_mult = 1.80;
    else if (in_type == 8)  size_mult = 1.55;
    else if (in_type == 4)  size_mult = 1.30;
    else if (in_type == 9)  size_mult = 1.25;

    gl_PointSize = max(in_size * size_curve * size_mult, 1.0);

    // Dynamic color transition over life
    vec4 birth_flash = mix(in_color_start, vec4(1.0), 0.30);
    v_color = t < 0.06
        ? mix(birth_flash, in_color_start, t / 0.06)
        : mix(in_color_start, in_color_end, (t - 0.06) / 0.94);

    v_life_frac = in_life_frac;
    v_rotation  = in_rotation;
    v_type      = in_type;
}
