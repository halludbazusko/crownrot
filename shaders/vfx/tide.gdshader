shader_type spatial;
// Fire standing in the open seams. One static quad per metre of seam; `rise` brings them all up. custom.x: seed
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
uniform float rise = 0.0;
uniform vec4 cold[8];
varying float sd;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; sd = INSTANCE_CUSTOM.x; float q = 0.0; for (int i = 0; i < 8; i++) q = max(q, cold[i].w * step(distance(o.xz, cold[i].xy), cold[i].z));
	float k = clamp(rise * 1.6 - fract(sd * 7.3) * 0.6, 0.0, 1.0) * (1.0 - q); vec3 r = normalize(cross(vec3(0, 1, 0), CAMERA_POSITION_WORLD - o));
	VERTEX = k < 0.01 ? vec3(0.0, -900.0, 0.0) : o + r * (UV.x - 0.5) * 1.5 + vec3(0, 1, 0) * (1.0 - UV.y) * (1.3 + 1.2 * fract(sd * 3.1)) * k * (0.9 + 0.2 * sin(fx_time * 9.0 + sd * 30.0));
}
void fragment() {
	vec2 uv = (floor(UV * vec2(16.0, 22.0)) + 0.5) / vec2(16.0, 22.0); float h = 1.0 - uv.y; float n = nz(vec2(uv.x * 0.42 + sd, uv.y * 0.42 + fx_time * 1.2)).r, m = nz(vec2(uv.x * 0.9 - sd, uv.y * 0.8 + fx_time * 2.1)).r;
	float x = abs(uv.x * 2.0 - 1.0 + (n - 0.5) * h * 1.6); float v = (1.0 - x * 1.2) * (1.0 - h * 0.6) * 1.2 + (n - 0.5) * 1.2 + (m - 0.5) * 0.5 - h * h; if (v < 0.10) discard;
	ALBEDO = ramp(v * 0.9 + 0.08, 0.0) * 0.72; ALPHA = 0.45;
}
