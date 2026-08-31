#version 330 core

// Final compositing pass with cinematic mythological post-processing.
// Camera shake, dynamic cast illumination, heat shimmer, chromatic aberration,
// anamorphic lens flare streaks, mystical vignette, screen flash, film grain.

uniform sampler2D u_texture;
uniform vec2  u_shake_offset;
uniform vec4  u_flash_color;
uniform vec4  u_ambient_light;  // (R, G, B, intensity)
uniform float u_vignette;
uniform float u_chroma;
uniform float u_heat;
uniform float u_flare;
uniform float u_time;

in vec2 v_texcoord;
out vec4 f_color;

// ─── Noise ────────────────────────────────────────────────────────────────────

float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash(i),            hash(i + vec2(1,0)), f.x),
        mix(hash(i + vec2(0,1)), hash(i + vec2(1,1)), f.x),
        f.y
    );
}

float fbm(vec2 p) {
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 4; i++) {
        v += noise(p) * a;
        p  = p * 2.1 + vec2(1.7, 9.2);
        a *= 0.5;
    }
    return v;
}

// ─── Main ─────────────────────────────────────────────────────────────────────

void main() {
    vec2 uv = v_texcoord;

    // 1. Camera shake
    uv += u_shake_offset;
    uv  = clamp(uv, 0.001, 0.999);

    // 2. Heat distortion — FBM-based shimmer scrolling upward
    if (u_heat > 0.001) {
        vec2 heat_uv = uv * 5.0 + vec2(u_time * 0.2, -u_time * 0.35);
        float nx = fbm(heat_uv)              - 0.5;
        float ny = fbm(heat_uv + vec2(4.3, 2.8)) - 0.5;
        float height_bias = 1.0 - uv.y * 0.5;
        uv += vec2(nx, ny) * u_heat * 0.022 * height_bias;
        uv  = clamp(uv, 0.001, 0.999);
    }

    // Sample source VFX texture (particles + bloom)
    vec4 src = texture(u_texture, uv);

    // 3. Chromatic aberration
    vec3 col;
    if (u_chroma > 0.001) {
        vec2 center_off = (uv - 0.5);
        float dist_sq   = dot(center_off, center_off);
        vec2  dir        = center_off * u_chroma * (1.0 + dist_sq * 3.0);
        col.r = texture(u_texture, uv + dir).r;
        col.g = texture(u_texture, uv      ).g;
        col.b = texture(u_texture, uv - dir).b;
    } else {
        col = src.rgb;
    }

    // 4. Anamorphic lens flare streak (horizontal light streak across bright centers)
    if (u_flare > 0.01) {
        vec4 flare_sample = texture(u_texture, vec2(uv.x, 0.5 + (uv.y - 0.5) * 0.1));
        float flare_mask = smoothstep(0.3, 1.0, dot(flare_sample.rgb, vec3(0.333)));
        col += flare_sample.rgb * flare_mask * u_flare * 0.6;
    }

    // 5. Dynamic cast ambient illumination
    if (u_ambient_light.a > 0.001) {
        vec3 amb_col = u_ambient_light.rgb * u_ambient_light.a * 0.45;
        col += amb_col * (1.0 - src.a * 0.5);
    }

    // 6. Mystical dark vignette
    if (u_vignette > 0.001) {
        vec2 vig_uv = (uv - 0.5);
        float vig   = 1.0 - dot(vig_uv, vig_uv) * 2.8 * u_vignette;
        vig = clamp(vig, 0.0, 1.0);
        vig = vig * vig * (3.0 - 2.0 * vig);
        col *= vig;
    }

    // 7. Subtle ethereal film grain
    if (src.a > 0.01) {
        float grain = hash(uv + fract(vec2(u_time * 0.017, u_time * 0.031)));
        col += (grain - 0.5) * 0.02;
    }

    // 8. Screen flash overlay
    if (u_flash_color.a > 0.001) {
        col = mix(col, u_flash_color.rgb, u_flash_color.a);
    }

    // Calculate final alpha
    float final_alpha = src.a;
    if (u_flash_color.a > 0.001) {
        final_alpha = max(final_alpha, u_flash_color.a);
    }
    if (u_ambient_light.a > 0.001) {
        final_alpha = max(final_alpha, u_ambient_light.a * 0.25);
    }

    f_color = vec4(clamp(col, 0.0, 1.0), clamp(final_alpha, 0.0, 1.0));
}
