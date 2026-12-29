shader_type spatial;
// Procedural lightning between basis origin and origin + basis.y. UV2 = (branch id, t). custom.w = width
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
varying vec4 vd; varying vec4 ic;
float j(float t, float s) { float f = 0.0, amp = 1.0; for (int i = 0; i < 4; i++) { float x = t * (3.0 * pow(2.1, float(i))) + s * 17.0; float k = floor(x); f += (mix(h11(k + s), h11(k + 1.0 + s), fract(x)) - 0.5) * amp; amp *= 0.52; } return f; }
vec3 path0(float t, vec3 o, vec3 ax, vec3 u, vec3 v, float L, float s) { return o + ax * t + (u * j(t, s) + v * j(t, s + 5.3)) * (L * 0.16 + 0.22) * min(1.0, min(t, 1.0 - t) * 6.0); }
vec3 path(float t, float b, vec3 o, vec3 ax, vec3 u, vec3 v, float L, float s) {
	float am = L * 0.16 + 0.22; float env = min(1.0, min(t, 1.0 - t) * 6.0);
	if (b < 0.5) return o + ax * t + (u * j(t, s) + v * j(t, s + 5.3)) * am * env;
	float t0 = 0.12 + 0.68 * h11(b + s); vec3 p0 = path0(t0, o, ax, u, v, L, s); float an = h11(b * 3.1 + s) * TAU; vec3 d = ax * 0.22 + (u * cos(an) + v * sin(an)) * L * 0.24; return p0 + d * t + (u * j(t, s + b * 9.0) + v * j(t, s + b * 4.0)) * am * 0.7 * min(1.0, t * 5.0);
}
void vertex() {
	float a = (fx_time - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y; ic = COLOR; vd = vec4(a, UV2.x, UV2.y, 0.0);
	if (a < 0.0 || a >= 1.0) VERTEX = vec3(0.0, -9999.0, 0.0);
	else {
		vec3 o = MODEL_MATRIX[3].xyz, ax = MODEL_MATRIX[1].xyz; float L = length(ax); vec3 d = ax / max(L, 0.001); vec3 u = normalize(cross(d, abs(d.y) > 0.9 ? vec3(1, 0, 0) : vec3(0, 1, 0))), v = cross(d, u);
		float s = floor(INSTANCE_CUSTOM.z * 97.0 + floor(fx_time * 26.0) * 3.0); vec3 p = path(UV2.y, UV2.x, o, ax, u, v, L, s), q = path(UV2.y + 0.02, UV2.x, o, ax, u, v, L, s);
		vec3 side = normalize(cross(q - p + 1e-4, CAMERA_POSITION_WORLD - p)); float w = INSTANCE_CUSTOM.w * (UV2.x < 0.5 ? 1.0 : 0.5 * (1.0 - UV2.y)) * (1.0 - a * 0.5); VERTEX = p + side * (UV.y - 0.5) * w;
	}
}
void fragment() {
	float d = abs(floor(UV.y * 9.0) / 8.0 * 2.0 - 1.0); float fl = 0.75 + 0.25 * step(0.4, h11(floor(fx_time * 30.0) + ic.b * 9.0)); float v = pow(1.0 - d, 1.5) * 1.35 * (1.0 - vd.x * vd.x) * fl; if (v < 0.05) discard;
	ALBEDO = ramp(v, floor(ic.r * 16.0 + 0.5)) * ic.g * ic.a * min(1.0, v * 2.2); ALPHA = clamp(v * 0.5 * ic.a, 0.0, 0.7);
	float th = thin(ic.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); ALBEDO *= th; ALPHA *= th;
}
