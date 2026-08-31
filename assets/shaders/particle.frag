#version 330 core

in vec4  v_color;
in float v_life_frac;
in float v_rotation;
flat in int v_type;

out vec4 f_color;

#define PI 3.14159265359

// ─── Utilities ───────────────────────────────────────────────────────────────

vec2 rotate(vec2 uv, float angle) {
    float c = cos(angle), s = sin(angle);
    return vec2(c*uv.x - s*uv.y, s*uv.x + c*uv.y);
}

// ─── Type 0: Soft Volumetric Glow Core ──────────────────────────────────────
vec4 soft_circle(vec2 uv, vec4 base_col) {
    float d = length(uv);
    float core = 1.0 - smoothstep(0.0, 0.18, d);
    float mid  = (1.0 - smoothstep(0.0, 0.36, d)) * 0.65;
    float halo = (1.0 - smoothstep(0.0, 0.50, d)) * 0.30;
    float alpha = clamp(core + mid + halo, 0.0, 1.0);
    return vec4(base_col.rgb + vec3(core * 0.3), base_col.a * alpha);
}

// ─── Type 1: Spark Needle ───────────────────────────────────────────────────
vec4 spark_shape(vec2 uv, vec4 base_col) {
    float needle = (1.0 - smoothstep(0.0, 0.48, abs(uv.y)))
                 * (1.0 - smoothstep(0.0, 0.09, abs(uv.x)));
    float tip    = 1.0 - smoothstep(0.0, 0.06, length(uv));
    float alpha  = clamp(needle + tip, 0.0, 1.0);
    return vec4(base_col.rgb + vec3(tip * 0.5), base_col.a * alpha);
}

// ─── Type 2: Expanding Ring / Shockwave ────────────────────────────────────
vec4 ring_shape(vec2 uv, vec4 base_col) {
    float d    = length(uv);
    float ring = 1.0 - smoothstep(0.0, 0.06, abs(d - 0.38));
    float glow = (1.0 - smoothstep(0.25, 0.50, d)) * 0.25;
    float alpha = clamp(ring + glow, 0.0, 1.0);
    return vec4(base_col.rgb, base_col.a * alpha);
}

// ─── Type 3: 6-Pointed Magic Star / Pollen Spark ────────────────────────────
vec4 star_shape(vec2 uv, vec4 base_col) {
    float a = atan(uv.y, uv.x);
    float r = length(uv);
    float s = 0.20 + 0.14 * cos(a * 6.0);
    float body = 1.0 - smoothstep(s, s + 0.06, r);
    float core = 1.0 - smoothstep(0.0, 0.10, r);
    float alpha = clamp(body + core * 0.8, 0.0, 1.0);
    return vec4(base_col.rgb + vec3(core * 0.4), base_col.a * alpha);
}

// ─── Type 4: 3D TUMBLING REAL ROSE/SAKURA PETAL ─────────────────────────────
// Simulates 3D fluttering/tumbling with perspective squash, veins, and edge contour
vec4 single_petal_3d(vec2 uv, vec4 base_col) {
    // 3D pitch/roll tumbling illusion
    float tumble = 0.45 + 0.55 * abs(cos(v_life_frac * 10.0 + v_rotation * 2.0));
    vec2 p = vec2(uv.x * 1.5, uv.y / tumble + 0.05);

    float r = length(p);
    if (r > 0.49) return vec4(0.0);

    float a = atan(p.y, p.x);

    // Cardioid heart petal with tip cleft
    float boundary = 0.35 * (1.0 + sin(a)) * 0.86 + 0.08;
    float cleft = 0.05 * exp(-16.0 * (a - 1.5708) * (a - 1.5708));
    boundary -= cleft;

    if (r > boundary) return vec4(0.0);

    float edge_alpha = 1.0 - smoothstep(boundary - 0.02, boundary, r);

    // Central midrib vein
    float vein = (1.0 - smoothstep(0.0, 0.024, abs(p.x))) * (1.0 - smoothstep(0.0, 0.36, p.y)) * 0.45;

    // Translucent gradient: deep rose base -> blush white tip
    float grad = clamp((p.y + 0.25) / 0.55, 0.0, 1.0);
    vec3 col = mix(base_col.rgb, vec3(1.0, 0.94, 0.97), grad * 0.70);
    col += vec3(vein * 0.35);

    // Crisp botanical border shadow for clear separation
    float border = smoothstep(boundary - 0.03, boundary - 0.01, r);
    col = mix(col, vec3(0.20, 0.05, 0.25), border * 0.65);

    // Backlight rim lighting
    float rim = smoothstep(boundary - 0.05, boundary - 0.02, r) * 0.30;
    col += vec3(rim);

    return vec4(col, base_col.a * edge_alpha);
}

// ─── Type 5: Snowflake (6-armed crystalline) ────────────────────────────────
vec4 snowflake_shape(vec2 uv, vec4 base_col) {
    float r = length(uv);
    if (r > 0.49) return vec4(0.0);

    float a = atan(uv.y, uv.x);
    float sector = mod(a, PI / 3.0);
    float da = abs(sector - (PI / 6.0));

    float arm = (1.0 - smoothstep(0.0, 0.032, da * r)) * (1.0 - smoothstep(0.0, 0.48, r));
    float br_mask = (1.0 - smoothstep(0.0, 0.024, abs(da - 0.52) * r))
                  * (1.0 - smoothstep(0.0, 0.12, abs(r - 0.26)));
    float core = 1.0 - smoothstep(0.05, 0.07, max(abs(uv.x)*0.866 + abs(uv.y)*0.5, abs(uv.y)));

    float alpha = clamp(arm + br_mask * 0.8 + core, 0.0, 1.0);
    return vec4(base_col.rgb, base_col.a * alpha);
}

// ─── Type 6: Water Droplet / Bubble ─────────────────────────────────────────
vec4 circle_shape(vec2 uv, vec4 base_col) {
    float d = length(uv);
    float body = 1.0 - smoothstep(0.35, 0.49, d);
    float rim  = smoothstep(0.28, 0.45, d) * (1.0 - smoothstep(0.45, 0.50, d)) * 0.8;
    float hl   = 1.0 - smoothstep(0.0, 0.14, length(uv - vec2(-0.10, -0.12)));
    float alpha = clamp(body * 0.4 + rim + hl * 0.7, 0.0, 1.0);
    return vec4(base_col.rgb + vec3(hl * 0.5), base_col.a * alpha);
}

// ─── Type 7: Diamond Crystal ────────────────────────────────────────────────
vec4 diamond_shape(vec2 uv, vec4 base_col) {
    float d = abs(uv.x) + abs(uv.y);
    float body = 1.0 - smoothstep(0.28, 0.46, d);
    float core = 1.0 - smoothstep(0.0, 0.09, d);
    float alpha = clamp(body + core, 0.0, 1.0);
    return vec4(base_col.rgb, base_col.a * alpha);
}

// ─── Type 8: REAL PROCEDURAL BLOOMING SAKURA / ROSE FLOWER ──────────────────
// Unfolds dynamically over its lifetime from a tight spiral bud into a full 10-petal bloom!
vec4 actual_blooming_flower(vec2 uv, vec4 base_col) {
    float r = length(uv);
    if (r > 0.49) return vec4(0.0);

    float a = atan(uv.y, uv.x);

    // 1. Organic bloom unfurling progression (0.0 = closed bud, 1.0 = full bloom)
    // Flower unfolds during the first 25% of its lifespan!
    float bloom = clamp(v_life_frac / 0.25, 0.0, 1.0);
    float bloom_ease = bloom * bloom * (3.0 - 2.0 * bloom);

    // Spiral uncurling angle: petals twist outwards as they open
    float spiral = (1.0 - bloom_ease) * 2.2;
    float a_spun = a + spiral;

    // 2. Layer 1: Outer 5 large notched petals
    float p5_outer = cos(5.0 * a_spun);
    float r_outer = 0.16 + 0.24 * bloom_ease + (0.04 + 0.08 * bloom_ease) * p5_outer - 0.02 * sin(5.0 * a_spun) * sin(5.0 * a_spun);

    if (r > r_outer) return vec4(0.0);

    float edge_alpha = 1.0 - smoothstep(r_outer - 0.02, r_outer, r);

    // 3. Layer 2: Inner 5 offset petals (nestled inside, creating realistic botanical depth)
    float p5_inner = cos(5.0 * a_spun + PI);
    float r_inner = 0.10 + 0.15 * bloom_ease + (0.02 + 0.05 * bloom_ease) * p5_inner;
    float inner_mask = smoothstep(r_inner, r_inner - 0.02, r) * bloom_ease;

    // 4. Center pistil / golden stamen core (expands and illuminates as flower opens)
    float stamen_r = 0.04 + 0.08 * bloom_ease;
    float stamen_dist = length(uv);
    float stamen_mask = (1.0 - smoothstep(stamen_r * 0.5, stamen_r, stamen_dist)) * bloom_ease;

    // 5 radial golden pollen dots
    float pollen_dots = 0.0;
    if (bloom_ease > 0.3) {
        for (int i = 0; i < 5; i++) {
            float dot_a = float(i) * (2.0 * PI / 5.0) + (PI / 5.0) + spiral * 0.5;
            vec2 dot_pos = vec2(cos(dot_a), sin(dot_a)) * (stamen_r * 0.85);
            pollen_dots += 1.0 - smoothstep(0.0, 0.022, length(uv - dot_pos));
        }
    }
    pollen_dots = clamp(pollen_dots, 0.0, 1.0) * bloom_ease;

    // Petal crease shadow between petals
    float crease = smoothstep(0.35, 1.0, -p5_outer) * (1.0 - stamen_mask) * 0.40;

    // Petal coloration: rich magenta/sakura pink body with delicate blush white tips
    float petal_grad = clamp((r - 0.08) / max(0.01, r_outer - 0.08), 0.0, 1.0);
    vec3 petal_col = mix(base_col.rgb, vec3(1.0, 0.95, 0.98), petal_grad * 0.65);
    petal_col -= vec3(crease);

    // Inner petal tier is richer/deeper in hue
    if (inner_mask > 0.05) {
        petal_col = mix(petal_col, base_col.rgb * 0.85 + vec3(0.10, 0.0, 0.05), inner_mask * 0.55);
    }

    // Glowing golden stamen center
    vec3 golden_stamen = vec3(1.0, 0.92, 0.25);
    vec3 col = mix(petal_col, golden_stamen, clamp(stamen_mask + pollen_dots, 0.0, 1.0));

    // Crisp botanical border shadow for clear separation
    float border = smoothstep(r_outer - 0.03, r_outer - 0.01, r);
    col = mix(col, vec3(0.20, 0.05, 0.25), border * 0.70);

    // Outer petal edge highlight (soft rim light)
    float rim = smoothstep(r_outer - 0.04, r_outer - 0.02, r) * 0.30;
    col += vec3(rim);

    return vec4(col, base_col.a * edge_alpha);
}

// ─── Type 9: EMERALD LEAF / VINE ────────────────────────────────────────────
vec4 emerald_leaf_shape(vec2 uv, vec4 base_col) {
    vec2 p = vec2(uv.x * 2.2, uv.y * 1.3);
    float r = length(p);
    if (r > 0.49) return vec4(0.0);

    float leaf_boundary = 0.40 * (1.0 - 1.8 * p.y * p.y);
    if (abs(p.x) > max(0.001, leaf_boundary)) return vec4(0.0);

    float edge_alpha = 1.0 - smoothstep(leaf_boundary - 0.025, leaf_boundary, abs(p.x));
    float stem = 1.0 - smoothstep(0.0, 0.03, abs(p.x));

    vec3 leaf_col = mix(vec3(0.18, 0.82, 0.28), vec3(0.60, 0.96, 0.45), (p.y + 0.3) * 1.2);
    leaf_col += vec3(stem * 0.35);

    // Dark border for leaf definition
    float border = smoothstep(leaf_boundary - 0.03, leaf_boundary - 0.01, abs(p.x));
    leaf_col = mix(leaf_col, vec3(0.05, 0.30, 0.10), border * 0.70);

    return vec4(leaf_col, base_col.a * edge_alpha);
}

// ─── Type 10: RADIANT GOLDEN CELESTIAL LOTUS ────────────────────────────────
// Massive 3-tier celestial lotus with 8 radiating petals and coronal aura!
vec4 celestial_lotus(vec2 uv, vec4 base_col) {
    float r = length(uv);
    if (r > 0.49) return vec4(0.0);

    float a = atan(uv.y, uv.x);
    float bloom = clamp(v_life_frac / 0.22, 0.0, 1.0);
    float bloom_ease = bloom * bloom * (3.0 - 2.0 * bloom);

    // 8 pointed lotus petals
    float p8 = cos(8.0 * a);
    float r_lotus = 0.18 + 0.26 * bloom_ease + (0.05 + 0.08 * bloom_ease) * p8;

    if (r > r_lotus) return vec4(0.0);

    float edge_alpha = 1.0 - smoothstep(r_lotus - 0.02, r_lotus, r);

    // Tier 2: Inner 8 petals (offset by pi/8)
    float p8_in = cos(8.0 * a + PI);
    float r_in = 0.12 + 0.18 * bloom_ease + (0.03 + 0.05 * bloom_ease) * p8_in;
    float in_mask = smoothstep(r_in, r_in - 0.02, r) * bloom_ease;

    // Glowing solar lotus core
    float core_mask = (1.0 - smoothstep(0.04, 0.14 * bloom_ease, r)) * bloom_ease;

    // Petal color: radiant rose -> brilliant golden sunlight
    float grad = clamp(r / max(0.01, r_lotus), 0.0, 1.0);
    vec3 col = mix(vec3(1.0, 0.28, 0.60), vec3(1.0, 0.95, 0.85), grad);
    col = mix(col, vec3(1.0, 0.92, 0.30), core_mask);

    if (in_mask > 0.05) {
        col += vec3(0.12, 0.05, 0.15) * in_mask;
    }

    // Border shadow
    float border = smoothstep(r_lotus - 0.03, r_lotus - 0.01, r);
    col = mix(col, vec3(0.25, 0.05, 0.15), border * 0.70);

    return vec4(col, base_col.a * edge_alpha);
}

// ─── Main ─────────────────────────────────────────────────────────────────────

void main() {
    vec2 uv = gl_PointCoord - vec2(0.5);
    uv = rotate(uv, v_rotation);

    vec4 out_col = vec4(0.0);

    if      (v_type == 0)  out_col = soft_circle(uv, v_color);
    else if (v_type == 1)  out_col = spark_shape(uv, v_color);
    else if (v_type == 2)  out_col = ring_shape(uv, v_color);
    else if (v_type == 3)  out_col = star_shape(uv, v_color);
    else if (v_type == 4)  out_col = single_petal_3d(uv, v_color);
    else if (v_type == 5)  out_col = snowflake_shape(uv, v_color);
    else if (v_type == 6)  out_col = circle_shape(uv, v_color);
    else if (v_type == 7)  out_col = diamond_shape(uv, v_color);
    else if (v_type == 8)  out_col = actual_blooming_flower(uv, v_color);
    else if (v_type == 9)  out_col = emerald_leaf_shape(uv, v_color);
    else if (v_type == 10) out_col = celestial_lotus(uv, v_color);
    else                   out_col = actual_blooming_flower(uv, v_color);

    // Fast fade in (first 4%), smooth fade out (last 15%)
    float fade_in  = smoothstep(0.0, 0.04, v_life_frac);
    float fade_out = 1.0 - smoothstep(0.85, 1.0, v_life_frac);

    f_color = vec4(out_col.rgb, out_col.a * fade_in * fade_out);
}
