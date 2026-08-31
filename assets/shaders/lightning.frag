#version 330 core

// Procedural multi-bolt lightning with branching, glow corona, and electric flicker.

uniform vec2  u_p1;
uniform vec2  u_p2;
uniform vec2  u_resolution;
uniform float u_time;
uniform float u_intensity;
uniform vec4  u_color;

in vec2 v_texcoord;
out vec4 f_color;

// ─── Noise ────────────────────────────────────────────────────────────────────

float hash(float n) { return fract(sin(n) * 43758.5453); }
float hash2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float noise1d(float x) {
    float i = floor(x);
    float f = fract(x);
    f = f*f*(3.0-2.0*f);
    return mix(hash(i), hash(i+1.0), f);
}

// ─── Lightning SDF with octave displacement ───────────────────────────────────

float lightning_sdf(vec2 pixel, vec2 a, vec2 b, float seed) {
    vec2  ab   = b - a;
    float len  = max(length(ab), 0.001);
    vec2  abn  = ab / len;
    vec2  perp = vec2(-abn.y, abn.x);

    vec2  ap     = pixel - a;
    float proj   = clamp(dot(ap, abn), 0.0, len);
    float t_norm = proj / len;

    // 6-octave fractal displacement along the bolt
    float disp = 0.0;
    float amp  = len * 0.14;
    for (int i = 0; i < 6; i++) {
        float freq = pow(2.0, float(i));
        disp += noise1d(t_norm * freq * 8.0 + u_time * 5.0 + seed + float(i) * 17.3) * amp;
        amp  *= 0.48;
    }

    vec2 closest = a + abn * proj + perp * disp;
    return length(pixel - closest);
}

// ─── Bolt renderer ────────────────────────────────────────────────────────────

vec3 draw_bolt(vec2 pixel, vec2 a, vec2 b, float seed, float strength) {
    float d     = lightning_sdf(pixel, a, b, seed);
    float core  = smoothstep(2.5, 0.0, d);          // sharp white core
    float inner = smoothstep(7.0, 1.0, d) * 0.6;   // inner glow
    float outer = smoothstep(25.0, 3.0, d) * 0.18; // soft outer corona

    // Flicker
    float flicker = 0.75 + 0.25 * noise1d(u_time * 40.0 + seed);
    float total   = (core + inner + outer) * flicker * strength;

    vec3 col = u_color.rgb * total;
    col += vec3(1.0) * core * 0.8 * flicker * strength;  // white-hot core
    return col;
}

void main() {
    vec2 pixel = v_texcoord * u_resolution;

    // Main bolt
    vec3 col = draw_bolt(pixel, u_p1, u_p2, 0.0, 1.0);

    // Branch 1: from 40% along main bolt
    vec2  dir1     = normalize(u_p2 - u_p1);
    vec2  perp1    = vec2(-dir1.y, dir1.x);
    vec2  branch1a = mix(u_p1, u_p2, 0.40);
    vec2  branch1b = branch1a + perp1 * 90.0 * sin(u_time * 2.0 + 1.0)
                               + dir1  * 60.0;
    col += draw_bolt(pixel, branch1a, branch1b, 5.31, 0.55) * 0.8;

    // Branch 2: from 65% along main bolt (opposite side)
    vec2  branch2a = mix(u_p1, u_p2, 0.65);
    vec2  branch2b = branch2a - perp1 * 70.0 * sin(u_time * 3.0 + 2.7)
                               + dir1  * 45.0;
    col += draw_bolt(pixel, branch2a, branch2b, 9.17, 0.40) * 0.7;

    // Branch 3: tiny twig from 25%
    vec2 branch3a  = mix(u_p1, u_p2, 0.25);
    vec2 branch3b  = branch3a + perp1 * 40.0 * cos(u_time * 4.0)
                               + dir1  * 30.0;
    col += draw_bolt(pixel, branch3a, branch3b, 3.77, 0.30) * 0.5;

    float alpha = clamp(length(col), 0.0, 1.0) * u_intensity;
    f_color = vec4(clamp(col * u_intensity, 0.0, 1.0), alpha);
}
