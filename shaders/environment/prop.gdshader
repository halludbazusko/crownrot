shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#include "res://shaders/environment/surface.gdshaderinc"
uniform float wind = 0.0;
uniform float wet = 0.35;
global uniform float fx_time;
global uniform float px_size;
global uniform vec3 player_pos;
varying vec4 vc;
varying vec3 wp;
void vertex() {
	vc = COLOR;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (wind > 0.0 && COLOR.a < 0.1) {
		float k = smoothstep(4.9, 1.8, VERTEX.y) * wind;
		VERTEX.z += sin(fx_time * 1.9 + wp.x * 0.7 + VERTEX.y * 1.6) * 0.22 * k;
		VERTEX.x += sin(fx_time * 1.3 + wp.z * 0.5 + VERTEX.y * 1.1) * 0.10 * k;
	}
}
void fragment() {
	// Scenery close to the lens, or standing between the lens and the hero, dissolves so the fight stays readable.
	if (!IN_SHADOW_PASS) {
		float keep = smoothstep(4.0, 8.0, -VERTEX.z);
		vec3 hero = (VIEW_MATRIX * vec4(player_pos + vec3(0.0, 1.1, 0.0), 1.0)).xyz;
		if (hero.z < -1.0 && VERTEX.z > hero.z + 0.9) {
			vec2 off = VERTEX.xy / -VERTEX.z - hero.xy / -hero.z;
			keep = min(keep, mix(0.12, 1.0, smoothstep(2.2, 4.2, length(off) * -hero.z)));
		}
		vec2 c = floor(FRAGCOORD.xy / px_size);
		if (keep < 0.999 && fract(52.9829189 * fract(dot(c, vec2(0.06711056, 0.00583715)))) > keep) discard;
	}
	int m = int(vc.a * 5.0 + 0.5);
	bool stone = m == 2;
	vec2 uv = UV * detail_scale;
	float layer = stone ? 5.0 : float(LAYER[m]);
	float d = texture(detail_tex, vec3(uv, layer)).r * 2.0;
	ALBEDO = vc.rgb * d;
	NORMAL_MAP = texture(detail_nrm, vec3(uv, layer)).xyz;
	NORMAL_MAP_DEPTH = normal_depth;
	vec3 wn = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	ROUGHNESS = ROUGH[m] - wet * smoothstep(0.5, 1.0, wn.y) * 0.45;
	METALLIC = METALLIC_[m]; SPECULAR = 0.45;
	if (m == 4) { ALBEDO = vec3(0.0); EMISSION = vc.rgb * (3.6 + 1.2 * sin(fx_time * 7.0 + wp.x * 3.0)); }
}
