shader_type spatial;
// Things that grow out of the ground, hold, and wither: briars, roots, roses. custom: start, life, seed, speed
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "res://shaders/environment/surface.gdshaderinc"
global uniform float fx_time;
global uniform sampler2D fx_noise : filter_nearest, repeat_enable;
uniform float tall = 1.5;
uniform vec3 heat : source_color = vec3(1.0, 0.10, 0.05);
varying vec4 vc; varying vec3 lp; varying vec2 st;
void vertex() {
	vc = COLOR; lp = VERTEX; float t = fx_time - INSTANCE_CUSTOM.x, left = INSTANCE_CUSTOM.y - t;
	if (t < 0.0 || left <= 0.0) VERTEX = vec3(0.0);
	else {
		float h = clamp(VERTEX.y / tall, 0.0, 1.0); float up = clamp(t * INSTANCE_CUSTOM.w - h * 0.45, 0.0, 1.0); up = up * (1.0 + 0.35 * (1.0 - up)); float dn = smoothstep(0.0, 0.7, left);
		VERTEX.xz *= mix(0.25, 1.0, up) * mix(0.7, 1.0, dn); VERTEX.y = VERTEX.y * up * mix(0.35, 1.0, dn) - (1.0 - up) * 0.5 - (1.0 - dn) * 0.7;
		VERTEX.xz += vec2(sin(fx_time * 1.6 + INSTANCE_CUSTOM.z * 7.0 + h * 2.0), cos(fx_time * 1.3 + INSTANCE_CUSTOM.z * 5.0)) * 0.05 * h;
	}
	st = vec2(max(0.0, 1.0 - t * 1.6), left);
}
void fragment() {
	int m = int(vc.a * 5.0 + 0.5); vec2 uv = UV * detail_scale; float layer = m == 2 ? 5.0 : float(LAYER[m]);
	float wilt = smoothstep(0.7, 0.0, st.y); if (texture(fx_noise, lp.xy * 0.4 + lp.z * 0.3).r < wilt * 0.8) discard;
	ALBEDO = vc.rgb * texture(detail_tex, vec3(uv, layer)).r * 2.0; NORMAL_MAP = texture(detail_nrm, vec3(uv, layer)).xyz; NORMAL_MAP_DEPTH = normal_depth; ROUGHNESS = ROUGH[m]; SPECULAR = 0.4;
	float thorn = smoothstep(1.7, 2.6, vc.r / max(vc.g, 0.02)) * step(0.06, vc.r);      // red thorns carry their own light so danger reads in the shade
	EMISSION = heat * thorn * (0.55 + 0.25 * sin(fx_time * 3.0 + lp.x * 4.0)) + heat * st.x * st.x * 0.18;
	if (m == 4) EMISSION = vc.rgb * 3.0;
}
