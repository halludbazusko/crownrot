shader_type spatial;
// Blade arc. Mesh is a polar grid: UV.x along the swing, UV.y from hilt to edge. COLOR.b = span / TAU, custom.w = direction * (1 + tilt)
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
varying vec4 vd; varying vec4 ic;
void vertex() {
	float a = (fx_time - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y; ic = COLOR; float dir = sign(INSTANCE_CUSTOM.w); vd = vec4(a, INSTANCE_CUSTOM.z, dir, 0.0);
	if (a < 0.0 || a >= 1.0) VERTEX = vec3(0.0);
	else { float an = (UV.x - 0.5) * COLOR.b * TAU * dir; float r = mix(0.38, 1.0, UV.y) * (0.92 + 0.08 * a); VERTEX = vec3(sin(an) * r, (1.0 - UV.y) * 0.05 + sin(an) * 0.10 * (abs(INSTANCE_CUSTOM.w) - 1.0) * dir * 6.0, cos(an) * r); }
}
void fragment() {
	float a = vd.x, row = floor(ic.r * 16.0 + 0.5); vec2 uv = vec2(floor(UV.x * 90.0) / 90.0, (floor(UV.y * 16.0) + 0.5) / 16.0);
	float head = 1.0 - pow(1.0 - min(1.0, a * 1.9), 2.5); float back = head - uv.x; if (back < 0.0) discard;
	float tail = 1.0 - smoothstep(0.0, 0.85 - a * 0.35, back); float n = nz(vec2(uv.x * 0.35 - a * 0.3 + vd.y, uv.y * 1.1)).a, m = nz(vec2(uv.x * 0.7 + vd.y, uv.y * 0.5 - a)).r;
	float edge = pow(uv.y, 2.2); float v = (edge * 1.05 + 0.12) * tail * (0.55 + n * 0.75) + smoothstep(0.90, 0.99, uv.y) * tail * 0.8 + smoothstep(0.10, 0.0, back) * edge * 0.6;
	v -= smoothstep(0.35, 1.0, a) * (0.35 + m * 1.1); v *= smoothstep(1.0, 0.965, UV.y + 0.02 * n) + 0.25; if (v < 0.07) discard;
	ALBEDO = ramp(v, row) * ic.g * ic.a; ALPHA = clamp(v * 0.55 * ic.a, 0.0, 0.8);
	float th = thin(ic.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); ALBEDO *= th; ALPHA *= th;
}
