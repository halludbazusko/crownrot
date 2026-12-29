shader_type spatial;
// Skeletal actors: the hero and the map lords.
render_mode cull_disabled, diffuse_burley;
#include "res://shaders/characters/actor.gdshaderinc"
uniform float flash = 0.0;
uniform vec3 flash_col : source_color = vec3(1.0);
uniform float dissolve = 0.0;
uniform vec3 dissolve_col : source_color = vec3(0.4, 0.8, 1.0);
uniform float ghost = 0.0;
uniform float wither = 0.0;   // greys the bark from the hands inward
varying vec4 vc; varying vec3 lp;
void vertex() { vc = COLOR; lp = VERTEX; }
void fragment() {
	vec3 a, e; float r, me; vec3 n = FRONT_FACING ? NORMAL : -NORMAL; NORMAL = n;
	shade(vc, UV, (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz, (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz, a, r, me, e);
	if (wither > 0.0) { float k = clamp(wither * 1.9 - (1.0 - clamp(length(lp.xz) / 4.0, 0.0, 1.0)) - texture(fx_noise, lp.xy * 0.2).r * 0.4, 0.0, 1.0); a = mix(a, vec3(dot(a, vec3(0.35, 0.5, 0.15))) * vec3(1.05, 1.0, 0.92) + 0.05, k); e *= 1.0 - k * 0.9; }
	if (dissolve > 0.0) {
		float k = texture(fx_noise, lp.xy * 0.35 + lp.z * 0.2).r * 0.8 + 0.2 - dissolve * 1.15;
		if (k < 0.0) discard; e += dissolve_col * smoothstep(0.10, 0.0, k) * 6.0;
	}
	ALBEDO = a; ROUGHNESS = r; METALLIC = me; EMISSION = mix(e, flash_col * 2.2, flash) + rim_col * ghost * 1.4;
	NORMAL_MAP = texture(detail_nrm, vec3(UV * detail_scale, float(LAYER[int(vc.a * 5.0 + 0.5)]))).xyz; NORMAL_MAP_DEPTH = normal_depth;
}
