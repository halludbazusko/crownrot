shader_type spatial;
// Terrain-projected effects and telegraphs. custom: start, life, seed, pattern   COLOR: ramp row/16, intensity, param, alpha
render_mode unshaded, blend_premul_alpha, depth_test_disabled, depth_draw_never, cull_front, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D nr_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;
varying flat mat4 inv; varying flat vec4 ic; varying flat vec4 cu; varying flat vec2 sc;
void vertex() {
	float a = (fx_time - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y; cu = INSTANCE_CUSTOM; cu.y = a; ic = COLOR; inv = inverse(MODEL_MATRIX); sc = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
	if (a < 0.0 || a >= 1.0) VERTEX = vec3(0.0);
}
float ringv(float r, float at, float w) { return smoothstep(w, 0.0, abs(r - at)); }
float seg(vec2 p, vec2 a, vec2 b) { vec2 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0.0, 1.0)); }
void fragment() {
	float z = texture(depth_tex, SCREEN_UV).r; vec4 v4 = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); vec3 w = (INV_VIEW_MATRIX * vec4(v4.xyz / v4.w, 1.0)).xyz;
	vec3 l = (inv * vec4(w, 1.0)).xyz; if (any(greaterThan(abs(l), vec3(0.5)))) discard;
	vec3 wn = (INV_VIEW_MATRIX * vec4(texture(nr_tex, SCREEN_UV).xyz * 2.0 - 1.0, 0.0)).xyz; if (wn.y < 0.55) discard;
	vec2 res = sc * 14.0; vec2 p = (floor((l.xz + 0.5) * res) + 0.5) / res * 2.0 - 1.0;
	float a = cu.y, r = length(p), an = atan(p.y, p.x), seed = cu.z, v = 0.0, o = 0.35; int k = int(cu.w + 0.5); vec2 wp = p * sc * 0.5; float n = nz(wp * 0.16 + seed).r; float px = 2.0 / res.x;
	float fade = smoothstep(1.0, 0.7, a);
	if (k == 0) { float e = 1.0 - pow(1.0 - a, 3.0); v = ringv(r, e * 0.94, 0.05 + 0.13 * (1.0 - a)) * (1.0 - a) * 1.3 - (n - 0.35) * 0.6 * a; v += smoothstep(e, e - 0.5, r) * step(r, e) * 0.22 * (1.0 - a) * n * 2.0; }                                      // shockwave
	else if (k == 1) { v = (smoothstep(1.0, 0.25, r) + (n - 0.5) * 1.1) - 0.35; float hot = max(0.0, 1.0 - a * 3.5); if (v > 0.0) { float g = nz(wp * 0.3 + seed * 2.0).g; vec3 c = ramp(0.35 + g * 0.8 * hot, floor(ic.r * 16.0 + 0.5)) * hot * step(0.25, g + hot * 0.4) * ic.g; ALBEDO = c; ALPHA = min(0.78, v * 1.9) * fade * ic.a; } else discard; v = -1.0; }  // scorch
	else if (k == 2) {                                                                                                                                                                     // ground cracks, glowing
		float s = floor(an / TAU * 9.0 + seed), bend = (nz(vec2(r * 0.55 + s * 0.31, seed)).r - 0.5) * 0.9; float da = abs(fract(an / TAU * 9.0 + seed + bend) - 0.5); float len = 0.55 + 0.45 * h11(s + seed); float grow = min(1.0, a * 9.0) * len;
		float cr = smoothstep(0.075 * (1.0 - r * 0.7), 0.0, da * r * 0.9 + 0.0) * step(r, grow); v = cr * (1.15 - a * 1.1) * (1.2 - r); o = cr * 1.0 * fade; if (cr > 0.05 && v < 0.06) v = 0.06; }
	else if (k == 3) {                                                                                                                                                                     // rune circle
		float t = fx_time * 0.55; float open = smoothstep(0.0, 0.16, a); float R = r / open; v = ringv(R, 0.95, px * 1.4) + ringv(R, 0.80, px) + ringv(R, 0.42, px) * 0.8;
		float gl = fract((an + t) / TAU * 16.0), gi = floor((an + t) / TAU * 16.0); vec2 g = vec2(gl - 0.5, (R - 0.875) * 9.0); if (R > 0.82 && R < 0.93) { float h = h11(gi + 3.0); v += (step(abs(g.x), 0.07) + step(abs(g.x - (h - 0.5) * 0.5), 0.22) * step(abs(g.y - (h - 0.5) * 0.6), 0.14)) * 0.8; }
		for (int i = 0; i < 3; i++) { for (int j = 0; j < 2; j++) { float b = float(i) * TAU / 3.0 - t * 1.3 + float(j) * PI; vec2 A = vec2(cos(b), sin(b)) * 0.78, B = vec2(cos(b + TAU / 3.0), sin(b + TAU / 3.0)) * 0.78; v += smoothstep(px * 1.1, 0.0, seg(p / open, A, B)) * 0.7; } }
		v = min(v, 1.1) * fade * (0.75 + 0.25 * sin(fx_time * 12.0)); v += smoothstep(1.0, 0.3, r) * 0.10 * fade; }
	else if (k == 4) { float e = min(1.0, a * 5.0); float vo = nz(wp * 0.22 + seed).b; v = (smoothstep(e, e - 0.35, r) * (0.42 + (1.0 - vo) * 0.75)) - (n - 0.4) * 0.5 - smoothstep(0.55, 1.0, a) * 0.9; if (v > 0.0) o = 0.62 * min(1.0, v * 3.0); v *= 0.75; }                     // frost
	else if (k == 5) { float s = nz(vec2(an / TAU * 2.0 + fx_time * 0.5 + r * 1.3, r * 0.7 - fx_time * 0.25)).r; float e = smoothstep(0.0, 0.12, a) * fade; v = smoothstep(e, e * 0.72, r) * (0.10 + 0.95 * pow(r / max(e, 0.01), 3.0) * s * 1.5); o = smoothstep(e, e * 0.8, r) * 0.93; }                 // void pool
	else if (k == 6) { float vv = smoothstep(1.0, 0.75, r) * (0.10 + 0.20 * n) + ringv(r, 0.955, px * 2.0) * 0.9; float fill = step(r, a) * 0.22 + ringv(r, a, px * 2.5) * 0.7; v = (vv + fill) * step(r, 0.985); v *= smoothstep(0.0, 0.08, a); o = 0.42 * step(r, 0.985); v += step(0.86, a) * 0.35 * step(r, 0.985); }          // telegraph circle
	else if (k == 7) { vec2 q = abs(p); float ex = px * 2.0, ez = 4.0 / res.y; float edge = max(step(1.0 - ex, q.x), step(1.0 - ez, q.y)); float ch = step(0.72, fract(p.y * sc.y * 0.28 - abs(p.x) * 0.5 - fx_time * 1.6)); v = 0.13 + 0.12 * n + edge * 0.75 + ch * 0.16 + step((p.y + 1.0) * 0.5, a) * 0.20; v *= smoothstep(0.0, 0.08, a); v += step(0.88, a) * 0.35; o = 0.40; }   // telegraph lane (+z forward)
	else if (k == 8) { float half_a = ic.b * PI; float fa = abs(atan(p.x, p.y)); if (fa > half_a || r > 1.0) discard; float edge = max(ringv(r, 0.97, px * 2.0), smoothstep(px * 2.0, 0.0, (half_a - fa) * r)); v = 0.13 + 0.12 * n + edge * 0.8 + step(r, a) * 0.22; v *= smoothstep(0.0, 0.08, a); v += step(0.86, a) * 0.35; o = 0.42; }            // telegraph cone (param = half angle / PI)
	else if (k == 9) { vec2 q = vec2(p.x + (nz(vec2(p.y * sc.y * 0.06, seed)).r - 0.5) * 0.9, p.y); float w0 = 0.42 * (1.0 - pow(abs(p.y), 3.0)); float e = step((p.y + 1.0) * 0.5, a * 7.0); float c = smoothstep(w0, w0 * 0.35, abs(q.x)) * e; v = c * (1.1 - a * 1.25) + 0.05 * c; o = c * fade; }                 // straight fissure
	else if (k == 10) { v = smoothstep(1.0, 0.0, r) * 0.55 * fade * smoothstep(0.0, 0.1, a); v *= v * 1.6; o = v * 0.2; }                                                                      // soft light pool
	if (k >= 6 && k <= 8) { o = mix(o, min(1.0, o * 1.75), fx_crowd); v -= 0.20 * fx_crowd * step(0.86, a) * step(0.3, v); }      // in a crowd a warning darkens the ground it lies on
	if (k != 1) { if (v < 0.035) discard; ALBEDO = ramp(v, floor(ic.r * 16.0 + 0.5)) * ic.g * min(1.0, 0.25 + v * 1.4) * ic.a; ALPHA = clamp(o * ic.a, 0.0, 1.0); }
}
