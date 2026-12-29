shader_type spatial;
// The pavement of the Ancient Abyss: pale slabs lying on still black water with a sky in it. Parts of it can be unmade:
// there the floor is really gone (discarded) and only the broken thickness of the stone is drawn at the lip.
render_mode diffuse_burley;
uniform sampler2D t_road : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_flag : source_color, filter_nearest_mipmap_anisotropic, repeat_enable;
uniform sampler2D n_road : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D n_flag : hint_normal, filter_nearest_mipmap, repeat_enable;
uniform sampler2D cracks : filter_linear, repeat_disable;
uniform sampler2D face : source_color, filter_linear, repeat_disable;
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
global uniform float fx_time;
#include "res://shaders/environment/deep.gdshaderinc"
uniform vec4 holes[16];           // x, z, radius, how open
uniform vec4 vigils[12];          // x, z, radius, how lit
uniform vec4 sect_a = vec4(0.0); uniform vec4 sect_b = vec4(0.0);      // eight wedges of the last disc
uniform vec3 isle = vec3(0.0, -22.0, 900.0);                           // centre and radius of what is left
uniform vec4 swim = vec4(0.0, 0.0, 14.0, 0.0); uniform float swim_yaw = 0.0;
uniform float gild = 1.0; uniform float white = 0.0;
varying vec4 w; varying vec3 wp;
void vertex() { w = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; UV = wp.xz * 0.25; TANGENT = vec3(1, 0, 0); BINORMAL = vec3(0, 0, -1); }
// metres past the lip, > 0 where there is no floor
float gone(vec2 p) {
	float j = (texture(fx_noise, p * 0.09).r - 0.5) * 1.1 + (texture(fx_noise, p * 0.31).b - 0.5) * 0.35; float d = -9.0;
	for (int i = 0; i < 16; i++) if (holes[i].w > 0.002) d = max(d, holes[i].z * holes[i].w - distance(p, holes[i].xy) + j * holes[i].w * 0.8);
	vec2 q = p - isle.xy; float r = length(q);
	if (isle.z < 800.0) {
		float a = fract(atan(q.x, q.y) / 6.2831853 + 1.0) * 8.0; int s = int(a) % 8; float k = s < 4 ? sect_a[s] : sect_b[s - 4]; float f = fract(a);
		if (k > 0.002) d = max(d, min(min(f, 1.0 - f) * 0.7854 * r, r - 6.6) - 0.10 + j * 0.25 - (1.0 - k) * 6.0);
	}
	for (int i = 0; i < 12; i++) if (vigils[i].w > 0.25) d = min(d, distance(p, vigils[i].xy) - vigils[i].z);
	d = max(d, isle.z < 800.0 ? r - isle.z + j : length(p) - 63.5 + j * 2.6); return d;
}
void fragment() {
	vec3 V = normalize((INV_VIEW_MATRIX * vec4(-VIEW, 0.0)).xyz); vec2 slide = V.xz / max(-V.y, 0.12); vec2 px = floor(wp.xz * 20.0) / 20.0;
	float d = gone(wp.xz); vec3 alb, em = vec3(0.0); float rough = 0.85; NORMAL_MAP_DEPTH = 1.0;
	if (d > 0.0) {
		if (IN_SHADOW_PASS || gone(wp.xz + slide * 0.95) > 0.0) discard;
		float k = 0.0, s = 0.12; for (int i = 0; i < 6; i++) { if (gone(wp.xz + slide * s) > 0.0) k = s; s += 0.15; }      // the broken edge, seen through the gap
		alb = texture(t_flag, vec2(wp.x + wp.z, k * 2.0) * 0.35).rgb * mix(0.34, 0.10, k); alb *= vec3(0.95, 0.88, 1.15); em = vec3(0.9, 0.08, 0.10) * smoothstep(0.35, 0.0, k) * 0.10 * step(isle.z, 800.0) + vec3(0.0); NORMAL_MAP = vec3(0.5, 0.5, 1.0);
	} else {
		vec4 c = texture(cracks, px / 184.0 + 0.5); float n1 = texture(fx_noise, wp.xz * 0.021).r, n2 = texture(fx_noise, wp.xz * 0.13).r; float e = (c.r - 0.5) * 4.0 + (texture(fx_noise, px * 0.27).r - 0.5) * 0.34;      // metres from the crack
		vec3 a = texture(t_flag, UV * 0.75 + floor(c.b * 7.0) * 0.37).rgb, b = texture(t_road, UV * 0.95).rgb; float rd = smoothstep(0.35, 0.60, w.r + (n2 - 0.5) * 0.6); vec3 st = mix(a * (0.66 + 0.62 * c.b), b * 1.05, rd);
		st = (st * st + st * 0.30) * mix(vec3(0.66, 0.66, 0.76), vec3(1.10, 1.05, 0.98), n1); float slab = smoothstep(-0.02, 0.03, e); st *= 0.45 + 0.55 * smoothstep(0.0, 0.30, e); st += vec3(0.11, 0.10, 0.10) * smoothstep(0.03, 0.08, e) * smoothstep(0.17, 0.10, e);      // chipped edge catching light
		float worn = smoothstep(0.30, 0.55, texture(fx_noise, px * 0.07).r + 0.14); float au = smoothstep(0.42, 0.62, c.g + (n2 - 0.5) * 0.15) * worn * slab; st = mix(st, vec3(0.44, 0.29, 0.10), au * 0.9);
		float wave = texture(fx_noise, wp.xz * 0.05 + vec2(fx_time * 0.006, 0.0)).r - 0.5; vec3 dp = deep(wp + vec3(wave, 0.0, wave) * 0.35, slide, fx_time);
		if (swim.w > 0.001) {      // what is under there
			vec2 q = (wp.xz + slide * 7.0 - swim.xy + wave * 0.8) / swim.z; float cs = cos(swim_yaw), sn = sin(swim_yaw); q = vec2(q.x * cs - q.y * sn, q.x * sn + q.y * cs); vec4 f = texture(face, q + 0.5);
			if (max(abs(q.x), abs(q.y)) < 0.5) { dp = mix(dp, f.rgb * f.rgb * vec3(0.55, 0.62, 0.95) * (isle.z < 800.0 ? 1.7 : 1.1), f.a * swim.w); slab *= 1.0 - f.a * swim.w * (isle.z < 800.0 ? 0.85 : 0.55); }
		}
		alb = mix(vec3(0.008, 0.006, 0.02), st, slab); em = dp * (1.0 - slab) + vec3(1.0, 0.62, 0.22) * au * (0.10 + 0.35 * gild * smoothstep(0.55, 0.80, texture(fx_noise, px * 0.025 - fx_time * 0.018).r)); rough = mix(0.55, 0.78 - 0.2 * au, slab);
		float sheen = swim.w * (1.0 - smoothstep(0.30, 0.56, length(wp.xz + slide * 7.0 - swim.xy) / swim.z)); em += vec3(0.05, 0.06, 0.13) * sheen * slab * 0.8;      // stone going thin above it
		if (d > -0.42) { float red = smoothstep(-0.42, -0.02, d); em += (isle.z < 800.0 && length(wp.xz - isle.xy) > isle.z - 0.9 || length(wp.xz) > 61.5 ? vec3(0.30, 0.20, 0.75) * 0.5 : vec3(1.0, 0.05, 0.08) * 1.5) * red * red * (0.75 + 0.25 * sin(fx_time * 9.0)); }
		for (int i = 0; i < 12; i++) if (vigils[i].w > 0.02) { float q = distance(px, vigils[i].xy), R = vigils[i].z; float in_ = smoothstep(R + 0.1, R - 0.2, q), ring = smoothstep(0.16, 0.05, abs(q - R + 0.12)); em += vec3(0.18, 0.55, 1.0) * vigils[i].w * (ring * 0.75 + in_ * 0.055 * (0.6 + n2)); }
		NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), mix(texture(n_flag, UV * 0.75 + floor(c.b * 7.0) * 0.37).xyz, texture(n_road, UV * 0.95).xyz, rd), slab);
	}
	ALBEDO = alb * (1.0 - 0.38 * white); EMISSION = em; ROUGHNESS = rough; SPECULAR = 0.12;
}
