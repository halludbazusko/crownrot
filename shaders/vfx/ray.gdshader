shader_type spatial;
// A straight ray that turns its flat side to the lens. x across, y along. custom: start, life, seed
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
varying flat vec4 k; varying flat vec2 c;
void vertex() {
	float t = fx_time - INSTANCE_CUSTOM.x, q = t / INSTANCE_CUSTOM.y; k = vec4(t, q, INSTANCE_CUSTOM.z, length(MODEL_MATRIX[1].xyz)); c = COLOR.rg;
	if (t < 0.0 || q >= 1.0) VERTEX = vec3(0.0);
	else { vec3 y = MODEL_MATRIX[1].xyz, p = MODEL_MATRIX[3].xyz + y * VERTEX.y; vec3 side = normalize(cross(y, CAMERA_POSITION_WORLD - p)) * length(MODEL_MATRIX[0].xyz); float w = smoothstep(0.0, 0.12, q) * (1.0 - smoothstep(0.55, 1.0, q)); VERTEX = (inverse(MODEL_MATRIX) * vec4(p + side * VERTEX.x * 2.2 * max(w, 0.05), 1.0)).xyz; }
}
void fragment() {
	float x = abs(UV.x * 2.0 - 1.0); float n = nz(vec2(UV.y * k.w * 0.06 - fx_time * 1.7, UV.x * 0.35 + k.z)).r; float core = smoothstep(0.30, 0.12, x + (n - 0.5) * 0.16), halo = pow(max(0.0, 1.0 - x), 2.2) * (0.35 + 0.9 * n); float ends = smoothstep(0.0, 0.03, UV.y) * smoothstep(1.0, 0.94, UV.y);
	ALBEDO = (ramp(0.97, c.r * 16.0) * core * 1.9 + ramp(0.35 + 0.4 * n, c.r * 16.0) * halo) * c.g * ends * (1.0 - smoothstep(0.6, 1.0, k.y));
}
