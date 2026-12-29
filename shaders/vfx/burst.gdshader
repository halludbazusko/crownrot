shader_type spatial;
// One instance = one whole burst. Motion of every particle is a closed-form function of its age.
// INSTANCE_CUSTOM: start, life, seed, spread multiplier   COLOR: ramp row / 16, intensity, size multiplier, alpha
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
uniform int shape = 0;            // 0 flame 1 smoke 2 spark 3 mote 4 shard 5 glint
uniform float size0 = 0.4; uniform float size1 = 0.8; uniform vec2 speed = vec2(1.0, 3.0);
uniform float drag = 2.0; uniform float grav = 0.0; uniform float cone = 0.0; uniform float flat_y = 1.0;
uniform float stretch = 0.0; uniform float occl = 0.4; uniform float implode = 0.0; uniform float swirl = 0.0; uniform float up0 = 0.0;
varying vec4 vd; varying vec4 ic;
void vertex() {
	float age = (fx_time - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y; vec3 h = h31(UV2.x * 91.7 + INSTANCE_CUSTOM.z), g = h31(UV2.x * 37.3 + INSTANCE_CUSTOM.z * 1.7 + 4.0);
	float a = age * (1.0 + h.x * 0.55); ic = COLOR; vd = vec4(a, h.y, h.z, UV2.x);
	if (age < 0.0 || a >= 1.0) { VERTEX = vec3(0.0, -9999.0, 0.0); }
	else {
		float z = g.x * 2.0 - 1.0, t = g.y * TAU; vec3 d = vec3(sqrt(1.0 - z * z) * cos(t), z, sqrt(1.0 - z * z) * sin(t));
		d = normalize(mix(d, vec3(0.0, 1.0, 0.0), cone) + 1e-4); d.y *= flat_y;
		float sp = mix(speed.x, speed.y, g.z) * INSTANCE_CUSTOM.w; float k = (1.0 - exp(-drag * a)) / drag;
		vec3 p = d * sp * k; vec3 dir = d;
		if (implode > 0.5) { p = d * mix(speed.x, speed.y, g.z) * INSTANCE_CUSTOM.w * (1.0 - a * a); dir = -d; }
		if (swirl != 0.0) { float r = swirl * a; p.xz = mat2(vec2(cos(r), sin(r)), vec2(-sin(r), cos(r))) * p.xz; }
		p.y += up0;
		float sc = length(MODEL_MATRIX[1].xyz); vec3 c = (MODEL_MATRIX * vec4(p, 1.0)).xyz; c.y += grav * a * a * sc;
		float s = mix(size0, size1, sqrt(a)) * sc * ic.b * (0.7 + 0.6 * h.z); vec2 q = UV - 0.5;
		vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
		if (stretch > 0.0) {
			vec3 v = mat3(MODEL_MATRIX) * dir * sp * exp(-drag * a) + vec3(0.0, 2.0 * grav * a * sc, 0.0); u = normalize(v + 1e-4); r = normalize(cross(u, CAMERA_POSITION_WORLD - c));
			VERTEX = c + r * q.x * s + u * q.y * s * (1.0 + stretch * (1.0 - a));
		} else {
			float ro = shape == 4 ? (h.y - 0.5) * 14.0 * a + h.x * 6.0 : (shape < 2 ? h.x * TAU : 0.0); q = mat2(vec2(cos(ro), sin(ro)), vec2(-sin(ro), cos(ro))) * q; VERTEX = c + (r * q.x + u * q.y) * s;
		}
	}
}
void fragment() {
	float a = vd.x, row = floor(ic.r * 16.0 + 0.5), v = 0.0, o = occl; float N = shape == 1 ? 14.0 : 12.0; vec2 uv = (floor(UV * N) + 0.5) / N; vec2 p = uv * 2.0 - 1.0; float d = length(p);
	if (shape == 0) { float n = nz(uv * 0.32 + vd.yz + vec2(0.0, fx_time * 0.35)).r; v = (1.0 - d) * 1.5 + (n - 0.5) * 1.5 - a * 1.25; if (v <= 0.02) discard; v = 0.22 + v * 0.95 * (1.0 - a * 0.55); o *= 1.0 - a * 0.4; }
	else if (shape == 1) { float n = nz(uv * 0.30 + vd.yz + vec2(0.0, fx_time * 0.05)).r; v = (1.0 - d) * 1.3 + (n - 0.5) * 1.2 - a * a * 1.2; if (v <= 0.04) discard; v = clamp(0.18 + n * 0.75 + p.y * -0.16, 0.0, 0.85) * (1.0 - 0.35 * a); o *= smoothstep(0.0, 0.25, v) * (1.0 - a * a) * 0.85; }
	else if (shape == 2) { v = (1.0 - abs(p.x)) * (1.0 - abs(p.y)); if (v <= 0.10) discard; v = 0.45 + v * 1.1 - a * 0.65; }
	else if (shape == 3) { vec2 q = abs(p); if (max(q.x, q.y) > 0.72 * (1.0 - a * 0.6)) discard; v = 0.95 - a * 0.7 - max(q.x, q.y) * 0.35; v *= 0.75 + 0.25 * sin(fx_time * 22.0 + vd.w * 80.0); }
	else if (shape == 4) { vec2 q = p; float e = max(abs(q.x) * 1.9 + q.y * 0.55, -q.y); if (e > 0.8) discard; v = 0.45 + (q.x > 0.0 ? 0.35 : 0.0) + (e > 0.62 ? 0.25 : 0.0) - a * 0.3; o = 0.85 * (1.0 - step(0.75, a) * 0.5); }
	else { vec2 q = abs(p); float s = 1.0 - a; v = max(0.0, 1.0 - (q.x * q.y * 26.0 + d * 1.1) / max(s, 0.05)); if (v <= 0.05) discard; v = 0.4 + v * 0.8; }
	vec3 c = ramp(v, row) * ic.g; ALBEDO = c * ic.a; ALPHA = clamp(o * ic.a, 0.0, 1.0);
	float th = thin(ic.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); ALBEDO *= th; ALPHA *= th;
}
