shader_type spatial;
// Metal lying on the ground for a while. custom: start, life, seed, 0
render_mode unshaded, blend_premul_alpha, depth_test_disabled, depth_draw_never, cull_front, fog_disabled, shadows_disabled;
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
global uniform float fx_time;
#include "res://shaders/environment/molten.gdshaderinc"
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D nr_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;
varying flat mat4 inv; varying flat vec2 tm; varying flat float seed;
void vertex() { float t = fx_time - INSTANCE_CUSTOM.x; tm = vec2(t, INSTANCE_CUSTOM.y - t); seed = INSTANCE_CUSTOM.z; inv = inverse(MODEL_MATRIX); if (t < 0.0 || tm.y <= 0.0) VERTEX = vec3(0.0); }
void fragment() {
	float z = texture(depth_tex, SCREEN_UV).r; vec4 v4 = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); vec3 w = (INV_VIEW_MATRIX * vec4(v4.xyz / v4.w, 1.0)).xyz;
	vec3 l = (inv * vec4(w, 1.0)).xyz; if (any(greaterThan(abs(l), vec3(0.5)))) discard;
	vec3 wn = (INV_VIEW_MATRIX * vec4(texture(nr_tex, SCREEN_UV).xyz * 2.0 - 1.0, 0.0)).xyz; if (wn.y < 0.55) discard;
	vec2 p = floor(w.xz * 14.0) / 14.0; float n = texture(fx_noise, p * 0.14 + seed).r; float r = length(l.xz) * 2.0 + (n - 0.5) * 0.36; float e = smoothstep(0.0, 0.18, tm.x) * smoothstep(0.0, 1.1, tm.y);
	float in_ = step(r, 0.90 * e), rim = step(r, 1.0 * e + 0.02) * (1.0 - in_); if (in_ + rim < 0.5) discard;
	float cool = smoothstep(2.2, 0.0, tm.y) * 0.7 + quenched(w.xz); vec4 M = molten(p + seed * 13.0, fx_time * 2.0, 0.55 - cool);
	ALBEDO = mix(M.rgb * 1.1 * max(0.0, 1.0 - cool * 0.8), vec3(0.95, 0.06, 0.04) * 1.3 * max(0.0, 1.0 - cool), rim); ALPHA = 0.96;
}
