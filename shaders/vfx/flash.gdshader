shader_type spatial;
// Camera-facing burst light: hot disc, spokes and a thin ring. custom.w = spoke count (0 = soft glow)
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
varying vec4 vd; varying vec4 ic;
void vertex() {
	float a = (fx_time - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y; vd = vec4(a, INSTANCE_CUSTOM.z, INSTANCE_CUSTOM.w, 0.0); ic = COLOR;
	if (a < 0.0 || a >= 1.0) VERTEX = vec3(0.0, -9999.0, 0.0);
	else { float s = length(MODEL_MATRIX[0].xyz) * (0.55 + 0.45 * sqrt(a)) * 2.0; vec3 c = MODEL_MATRIX[3].xyz; c += normalize(CAMERA_POSITION_WORLD - c) * 0.4; VERTEX = c + (INV_VIEW_MATRIX[0].xyz * (UV.x - 0.5) + INV_VIEW_MATRIX[1].xyz * (UV.y - 0.5)) * s; }
}
void fragment() {
	vec2 p = (floor(UV * 40.0) + 0.5) / 40.0 * 2.0 - 1.0; float d = length(p), a = vd.x, an = atan(p.y, p.x) + vd.y; float v;
	if (vd.z < 0.5) { v = pow(max(0.0, 1.0 - d), 1.6) * (1.0 - a); if (v < 0.03) discard; }
	else { float sp = pow(abs(cos(an * vd.z * 0.5)), 9.0) * (0.6 + 0.4 * h11(floor(an * vd.z / TAU + 0.5) + vd.y)); float core = smoothstep(0.42 * (1.0 - a), 0.0, d); float ray = sp * smoothstep(1.0 - a * 0.3, 0.05, d); float ring = smoothstep(0.06, 0.0, abs(d - 0.35 - a * 0.55)) * 0.7; v = (core * 1.3 + ray * 0.9 + ring) * (1.0 - a * a) - a * 0.25; if (v < 0.08) discard; }
	float row = floor(ic.r * 16.0 + 0.5); vec3 c = ramp(v, row) * ic.g * ic.a; ALBEDO = c * min(1.0, v * 2.0); ALPHA = clamp(v * 0.35 * ic.a, 0.0, 1.0);
	float th = thin(ic.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); ALBEDO *= th; ALPHA *= th;
}
