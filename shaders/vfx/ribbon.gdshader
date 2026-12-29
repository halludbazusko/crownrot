shader_type spatial;
// Curved trails. COLOR: ramp row/16, seed, intensity, fade
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
void fragment() {
	vec2 uv = vec2((floor(UV.x * 40.0) + 0.5) / 40.0, (floor(UV.y * 10.0) + 0.5) / 10.0); float d = abs(uv.y * 2.0 - 1.0); float n = nz(vec2(uv.x * 0.6 - fx_time * 1.2 + COLOR.g * 7.0, uv.y * 0.4)).r;
	float v = (1.0 - d) * 1.1 * (1.0 - uv.x) + (n - 0.5) * 0.85 * uv.x - uv.x * 0.18; if (v < 0.05) discard;
	float row = floor(COLOR.r * 16.0 + 0.5); ALBEDO = ramp(v, row) * COLOR.b * 2.0 * COLOR.a; ALPHA = clamp(v * (row == 3.0 ? 1.4 : 0.6) * COLOR.a, 0.0, 0.9);
	float th = thin(COLOR.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); ALBEDO *= th; ALPHA *= th;
}
