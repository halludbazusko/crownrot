shader_type spatial;
render_mode diffuse_burley;
uniform sampler2D t_road : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_flag : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_mud : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_grass : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D n_road : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D n_flag : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D n_mud : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D n_grass : hint_normal, filter_nearest_mipmap, repeat_enable;
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float grey = 0.18;
uniform float wet = 1.0;
varying vec4 w;
varying vec3 wp;
void vertex() { w = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; UV = wp.xz * 0.25; TANGENT = vec3(1, 0, 0); BINORMAL = vec3(0, 0, -1); }
void fragment() {
	vec2 uv = UV; vec2 uv2 = mat2(vec2(0.86, 0.5), vec2(-0.5, 0.86)) * UV * 0.83;
	vec4 no = texture(fx_noise, wp.xz * 0.021); float n2 = texture(fx_noise, wp.xz * 0.11).r;
	vec3 r = texture(t_road, uv * 1.45).rgb, f = texture(t_flag, uv * 1.7).rgb, m = texture(t_mud, uv2).rgb;
	vec3 g = texture(t_grass, uv).rgb;
	// height blend: masonry keeps its stones, soil fills the joints first
	float hr = w.r * 1.35 + dot(r, vec3(0.55)) - n2 * 0.75, hf = w.g * 1.45 + dot(f, vec3(0.5)) - n2 * 0.75, hm = w.b + n2 * 0.55 + dot(m, vec3(0.5)), hg = w.a + no.r * 0.55 + dot(g, vec3(0.6));
	if (w.r < 0.02) hr = -9.0; if (w.g < 0.02) hf = -9.0;
	float mx = max(max(hr, hf), max(hm, hg)) - 0.14;
	vec4 b = max(vec4(hr, hf, hm, hg) - mx, 0.0); b /= dot(b, vec4(1.0));
	vec3 c = r * b.x + f * b.y + m * b.z + g * b.w;
	c = mix(c, vec3(dot(c, vec3(0.3333))) * vec3(0.98, 1.0, 1.03), grey) + (b.x + b.y) * 0.035; c *= 0.60 + 0.62 * no.r;
	c = mix(c, c * vec3(0.72, 0.90, 0.72), smoothstep(0.45, 0.75, no.r) * (b.x + b.y) * 0.8);
	ALBEDO = (c * c * 1.0 + c * 0.35) * tint;
	NORMAL_MAP = texture(n_road, uv * 1.45).xyz * b.x + texture(n_flag, uv * 1.7).xyz * b.y + texture(n_mud, uv2).xyz * b.z + texture(n_grass, uv).xyz * b.w;
	NORMAL_MAP_DEPTH = 1.1;
	float puddle = smoothstep(0.60, 0.66, no.b * 0.5 + no.r * 0.6 - n2 * 0.12) * (b.z + b.y * 0.5 + b.x * 0.5) * wet;
	ROUGHNESS = mix(0.88, 0.16, puddle); SPECULAR = mix(0.35, 0.7, puddle);
	ALBEDO *= 1.0 - puddle * 0.45; NORMAL_MAP_DEPTH = mix(1.1, 0.12, puddle);
}
