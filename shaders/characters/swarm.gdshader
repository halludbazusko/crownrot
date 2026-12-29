shader_type spatial;
// GPU-skinned crowd. One MultiMesh per species; clips are baked to a bone-matrix texture.
// INSTANCE_CUSTOM: x = row in the bone texture, y = hit flash, z = status + 10 * elite, w = dissolve
render_mode cull_disabled, diffuse_burley;
#include "res://shaders/characters/actor.gdshaderinc"
uniform sampler2D bones : filter_nearest, repeat_disable;
global uniform float px_size;
global uniform vec3 player_pos;
varying vec4 vc; varying flat vec4 ic; varying vec3 lp;
mat4 bone(int b, int row) {
	vec4 r0 = texelFetch(bones, ivec2(b * 3, row), 0), r1 = texelFetch(bones, ivec2(b * 3 + 1, row), 0), r2 = texelFetch(bones, ivec2(b * 3 + 2, row), 0);
	return mat4(vec4(r0.x, r1.x, r2.x, 0.0), vec4(r0.y, r1.y, r2.y, 0.0), vec4(r0.z, r1.z, r2.z, 0.0), vec4(r0.w, r1.w, r2.w, 1.0));
}
void vertex() {
	vc = COLOR; ic = INSTANCE_CUSTOM; lp = VERTEX; int row = int(ic.x);
	mat4 m = bone(int(CUSTOM0.x), row) * CUSTOM0.z + bone(int(CUSTOM0.y), row) * CUSTOM0.w;
	VERTEX = (m * vec4(VERTEX, 1.0)).xyz; NORMAL = normalize(mat3(m) * NORMAL); TANGENT = normalize(mat3(m) * TANGENT);
	VERTEX += NORMAL * ic.y * 0.03;
}
void fragment() {
	// Like scenery, a creature pressed against the lens or standing in front of the hero goes sheer.
	if (!IN_SHADOW_PASS) {
		float keep = smoothstep(2.5, 6.5, -VERTEX.z); vec3 hero = (VIEW_MATRIX * vec4(player_pos + vec3(0.0, 1.1, 0.0), 1.0)).xyz;
		if (hero.z < -1.0 && VERTEX.z > hero.z + 1.3) { vec2 off = VERTEX.xy / -VERTEX.z - hero.xy / -hero.z; keep = min(keep, mix(0.16, 1.0, smoothstep(1.0, 2.3, length(off) * -hero.z))); }
		vec2 c = floor(FRAGCOORD.xy / px_size); if (keep < 0.999 && fract(52.9829189 * fract(dot(c, vec2(0.06711056, 0.00583715)))) > keep) discard;
	}
	vec3 a, e; float r, me; vec3 n = FRONT_FACING ? NORMAL : -NORMAL; NORMAL = n;
	vec3 wn = (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz, wv = (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
	shade(vc, UV, wn, wv, a, r, me, e);
	a *= 1.45; float elite = floor(ic.z / 10.0); int st = int(ic.z - elite * 10.0 + 0.5); float f = 1.0 - clamp(dot(wn, wv), 0.0, 1.0);
	if (elite > 0.5) { e += vec3(1.0, 0.30, 0.06) * pow(f, 1.6) * (1.6 + 0.6 * sin(fx_time * 6.0)); a *= vec3(1.15, 0.8, 0.7); }
	if (st == 1) { e += vec3(1.0, 0.32, 0.05) * (0.25 + texture(fx_noise, lp.xy * 0.6 - vec2(0.0, fx_time * 0.9)).r * 0.9) * pow(f, 0.8); }          // burn
	else if (st == 2) { a = mix(a, vec3(0.42, 0.75, 0.88) * (0.5 + dot(a, vec3(0.6))), 0.55); r = 0.3; }                                              // chill
	else if (st == 3) { a = vec3(0.50, 0.82, 0.92) * (0.35 + 0.8 * texture(fx_noise, lp.xy * 0.5 + lp.z).b); r = 0.12; me = 0.1; e += vec3(0.25, 0.6, 0.8) * pow(f, 1.5); }  // frozen
	else if (st == 4) { e += vec3(0.4, 0.7, 1.0) * step(0.80, texture(fx_noise, lp.xy * 0.8 + floor(fx_time * 16.0) * 0.37).g) * 2.0; }               // shock
	else if (st == 5) { a *= 0.6; e += vec3(0.50, 0.14, 0.95) * pow(f, 1.3) * 1.3; }                                                                 // hex
	else if (st == 6) { e += vec3(1.0, 0.78, 0.30) * pow(f, 1.5) * 1.1; }                                                                            // brand
	else if (st == 7) { a *= vec3(0.7, 1.1, 0.5); e += vec3(0.35, 0.75, 0.10) * pow(f, 1.4) * 0.9; }                                                  // poison
	if (ic.w > 0.0) {
		float k = texture(fx_noise, lp.xy * 0.45 + lp.z * 0.3).r * 0.85 + 0.15 - ic.w * 1.1; if (k < 0.0) discard;
		e += vec3(1.0, 0.45, 0.15) * smoothstep(0.09, 0.0, k) * 4.0;
	}
	ALBEDO = a; ROUGHNESS = r; METALLIC = me; EMISSION = mix(e, vec3(1.0, 0.86, 0.70) * 1.15, clamp(ic.y, 0.0, 0.7));
}
