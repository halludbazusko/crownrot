shader_type spatial;
// Vertical pillar of energy: basis.x length = radius, basis.y length = height. custom.w: 0 falls and holds, 1 erupts from the ground
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
varying vec4 vd; varying vec4 ic;
void vertex() {
	float a = (fx_time - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y; ic = COLOR; vd = vec4(a, INSTANCE_CUSTOM.z, INSTANCE_CUSTOM.w, 0.0);
	if (a < 0.0 || a >= 1.0) VERTEX = vec3(0.0, -9999.0, 0.0);
	else { vec3 o = MODEL_MATRIX[3].xyz, ax = MODEL_MATRIX[1].xyz; vec3 s = normalize(cross(ax, CAMERA_POSITION_WORLD - o)); float w = length(MODEL_MATRIX[0].xyz) * (INSTANCE_CUSTOM.w > 0.5 ? 1.0 : mix(1.25, 0.55, a)); VERTEX = o + ax * (1.0 - UV.y) + s * (UV.x - 0.5) * 2.0 * w; }
}
void fragment() {
	float a = vd.x; vec2 uv = vec2((floor(UV.x * 22.0) + 0.5) / 22.0, floor(UV.y * 90.0) / 90.0); float h = 1.0 - uv.y, x = abs(uv.x * 2.0 - 1.0); float n = nz(vec2(uv.x * 0.5 + vd.y, uv.y * 0.55 + (vd.z > 0.5 ? 1.0 : -1.0) * fx_time * 1.6)).r, s = nz(vec2(uv.x * 0.9 + vd.y, 0.3)).a; float v;
	if (vd.z > 0.5) { float H = 1.0 - pow(1.0 - min(1.0, a * 2.6), 3.0); float w = (1.0 - h * 0.75) * (0.6 + 0.55 * n); v = (1.0 - x / max(w, 0.05)) * 1.2 + (n - 0.5) * 0.9 - h / max(H, 0.01) * 0.75 - smoothstep(0.3, 1.0, a) * 1.3; }
	else { float inn = smoothstep(0.0, 0.10, a), out_ = smoothstep(0.45, 1.0, a); v = pow(1.0 - x, 1.4) * 1.5 * inn + (s - 0.4) * 0.45 * (1.0 - x) + smoothstep(0.12, 0.0, h) * (1.0 - x) * 0.6; v -= out_ * (0.5 + n * 1.0); v *= step(1.0 - h, a * 14.0) * smoothstep(1.0, 0.75, h); }
	if (v < 0.06) discard; ALBEDO = ramp(v, floor(ic.r * 16.0 + 0.5)) * ic.g * ic.a * min(1.0, v * 1.8); ALPHA = clamp(v * 0.5 * ic.a, 0.0, 0.75);
	float th = thin(ic.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); ALBEDO *= th; ALPHA *= th;
}
