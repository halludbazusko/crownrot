shader_type spatial;
// Standing flames for braziers and burning ground: one camera-facing quad per fire. custom: seed, intensity
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
varying vec4 cu; varying vec4 ic;
void vertex() { cu = INSTANCE_CUSTOM; ic = COLOR; vec3 o = MODEL_MATRIX[3].xyz; vec3 r = normalize(cross(vec3(0, 1, 0), CAMERA_POSITION_WORLD - o)); VERTEX = o + r * (UV.x - 0.5) * length(MODEL_MATRIX[0].xyz) + vec3(0, 1, 0) * (1.0 - UV.y) * length(MODEL_MATRIX[1].xyz); }
void fragment() {
	vec2 uv = (floor(UV * vec2(18.0, 26.0)) + 0.5) / vec2(18.0, 26.0); float h = 1.0 - uv.y; float n = nz(vec2(uv.x * 0.42 + cu.x, uv.y * 0.42 + fx_time * 0.95)).r, m = nz(vec2(uv.x * 0.9 - cu.x, uv.y * 0.8 + fx_time * 1.7)).r;
	float x = abs(uv.x * 2.0 - 1.0 + (n - 0.5) * h * 1.4); float v = (1.0 - x * 1.25) * (1.0 - h * 0.55) * 1.25 + (n - 0.5) * 1.1 + (m - 0.5) * 0.5 - h * h * 1.05; v *= smoothstep(0.0, 0.08, h); if (v < 0.09) discard;
	ALBEDO = ramp(v * 0.95, floor(ic.r * 16.0 + 0.5)) * ic.g * ic.a; ALPHA = 0.55 * ic.a;
}
