#version 330 core

// Multi-pass bloom: threshold → dual-pass Gaussian → lens-dirt scatter → composite.
// Also applies a subtle radial chromatic fringe on bright areas.

uniform sampler2D u_texture;
uniform sampler2D u_bloom_texture;
uniform vec2      u_resolution;
uniform int       u_pass;
uniform float     u_threshold;
uniform float     u_intensity;

in vec2 v_texcoord;
out vec4 f_color;

// ─── 13-tap Gaussian (wider than the original 9-tap) ─────────────────────────

const float WEIGHTS[7] = float[](
    0.1945946, 0.1636000, 0.1194915,
    0.0763348, 0.0423062, 0.0203849, 0.0083236
);

vec4 gaussian_blur(sampler2D tex, vec2 uv, vec2 dir) {
    vec2 step = dir / u_resolution;
    vec4 res  = texture(tex, uv) * WEIGHTS[0];
    for (int i = 1; i < 7; i++) {
        res += texture(tex, uv + step * float(i)) * WEIGHTS[i];
        res += texture(tex, uv - step * float(i)) * WEIGHTS[i];
    }
    return res;
}

float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

void main() {
    vec2 uv = v_texcoord;

    if (u_pass == 0) {
        // ── Horizontal blur + threshold extract ──────────────────────────────
        vec4 src = texture(u_texture, uv);

        // Threshold: keep only pixels brighter than cutoff
        float l = luma(src.rgb);
        vec4  bright = l > u_threshold ? src * ((l - u_threshold) / (1.0 - u_threshold + 0.001)) : vec4(0.0);

        // Horizontal Gaussian on the threshold extract
        vec4 hblur = gaussian_blur(u_texture, uv, vec2(1.0, 0.0));
        float hl   = luma(hblur.rgb);
        vec4 hbright = hl > u_threshold ? hblur : vec4(0.0);

        f_color = (bright + hbright) * 0.5;

    } else {
        // ── Vertical blur + composite ─────────────────────────────────────────
        vec4 src_full = texture(u_texture, uv);
        vec4 vblur    = gaussian_blur(u_bloom_texture, uv, vec2(0.0, 1.0));

        // Additive bloom with intensity
        vec4 bloomed = src_full + vblur * u_intensity;

        // Subtle radial color fringe on bloom highlights (lens effect)
        vec2 off_uv  = uv - 0.5;
        float dist   = length(off_uv);
        float fringe  = dist * 0.006;
        float r_bloom = gaussian_blur(u_bloom_texture, uv + off_uv * fringe, vec2(0.0, 1.0)).r;
        float b_bloom = gaussian_blur(u_bloom_texture, uv - off_uv * fringe, vec2(0.0, 1.0)).b;
        bloomed.r += r_bloom * 0.12 * u_intensity;
        bloomed.b += b_bloom * 0.12 * u_intensity;

        f_color = clamp(bloomed, 0.0, 2.0);
    }
}
