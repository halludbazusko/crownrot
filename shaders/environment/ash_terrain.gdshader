shader_type spatial;
// The ground of the Ashen Wasteland: four blended layers, metal that never cools, and seams that open with the tide.
render_mode diffuse_burley;
uniform sampler2D t_road : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_flag : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_mud : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_grass : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D n_road : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D n_flag : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D n_mud : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D n_grass : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D seams : filter_linear, repeat_disable;
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
global uniform float fx_time;
#include "res://shaders/environment/molten.gdshaderinc"
uniform vec3 tint = vec3(1.0);
uniform float warn = 0.0;
uniform float surge = 0.0;
varying vec4 w; varying vec3 wp;
void vertex() { w = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; UV = wp.xz * 0.25; TANGENT = vec3(1, 0, 0); BINORMAL = vec3(0, 0, -1); }
void fragment() {
	vec2 uv = UV; vec2 uv2 = mat2(vec2(0.86, 0.5), vec2(-0.5, 0.86)) * UV * 0.83; vec2 px = floor(wp.xz * 16.0) / 16.0;
	vec4 no = texture(fx_noise, wp.xz * 0.021); float n2 = texture(fx_noise, wp.xz * 0.11).r;
	vec3 r = texture(t_road, uv * 1.2).rgb, f = texture(t_flag, uv * 0.95).rgb, m = texture(t_mud, uv2 * 1.4).rgb, g = texture(t_grass, uv2 * 0.7).rgb;
	float hr = w.r * 1.35 + dot(r, vec3(0.55)) - n2 * 0.85, hf = w.g * 1.35 + dot(f, vec3(0.5)) - n2 * 0.55, hm = w.b + n2 * 0.45 + dot(m, vec3(0.4)), hg = w.a + no.r * 0.55 + dot(g, vec3(0.22));
	if (w.r < 0.02) hr = -9.0; if (w.g < 0.02) hf = -9.0; if (w.b < 0.02) hm = -9.0;
	float mx = max(max(hr, hf), max(hm, hg)) - 0.16; vec4 b = max(vec4(hr, hf, hm, hg) - mx, 0.0); b /= dot(b, vec4(1.0));
	vec3 c = r * b.x + f * b.y + m * b.z + g * b.w; c *= 0.72 + 0.50 * no.r; vec3 alb = (c * c + c * 0.35) * tint;
	vec4 s = texture(seams, px / 184.0 + 0.5); float jag = (texture(fx_noise, px * 0.23).r - 0.5) * 0.22; float q = quenched(wp.xz);
	float lava = smoothstep(0.42, 0.47, s.g + jag * 0.6), bank = smoothstep(0.10, 0.42, s.g) * (1.0 - lava), seam = s.r + jag * 0.55; float groove = smoothstep(0.50, 0.62, seam), core = smoothstep(0.80, 0.90, seam);
	alb *= 1.0 - 0.62 * bank; alb *= 1.0 - 0.72 * groove; vec3 em = vec3(1.0, 0.30, 0.04) * bank * bank * 0.35;
	vec4 M = molten(px, fx_time, max(surge * 0.8, 0.05)); float hot = 1.0 - q;
	em = mix(em, M.rgb * hot, lava); alb = mix(alb, vec3(0.03, 0.025, 0.028) + vec3(0.05, 0.09, 0.12) * q, lava);
	float hair = smoothstep(0.93, 1.0, s.r + (texture(fx_noise, px * 0.41).g - 0.55) * 0.35) * smoothstep(0.35, 0.7, texture(fx_noise, px * 0.05 + fx_time * 0.01).r + 0.12);
	em += vec3(1.0, 0.30, 0.04) * hair * (0.55 + 0.25 * sin(fx_time * 1.3 + wp.x * 0.7 + wp.z * 0.5)) * hot * (1.0 - surge);
	float beat = 0.65 + 0.35 * sin(fx_time * 16.0); em += vec3(1.0, 0.035, 0.045) * groove * warn * (0.22 + 1.5 * core) * beat * hot * 1.4;
	em = mix(em, M.rgb * 0.62, groove * surge * hot); em += vec3(1.0, 0.05, 0.03) * smoothstep(0.42, 0.50, seam) * (1.0 - groove) * surge * hot * 1.6;
	alb = mix(alb, vec3(0.42, 0.58, 0.68) * (0.35 + 0.5 * n2), q * 0.35 * (1.0 - lava));
	ALBEDO = alb; EMISSION = em;
	NORMAL_MAP = texture(n_road, uv * 1.2).xyz * b.x + texture(n_flag, uv * 0.95).xyz * b.y + texture(n_mud, uv2 * 1.4).xyz * b.z + texture(n_grass, uv2 * 0.7).xyz * b.w; NORMAL_MAP_DEPTH = mix(1.0, 0.2, lava);
	ROUGHNESS = mix(0.95, 0.45, max(lava, q * 0.6)); SPECULAR = 0.25;
}
