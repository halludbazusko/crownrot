shader_type spatial;
// Selective pixel pass. Drawn as the first transparent object, so it converts the finished opaque world
// (native-resolution lighting) into supersampled art-pixels, and every effect drawn later stays crisp.
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

uniform sampler2D screen : hint_screen_texture, filter_nearest, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D nr_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;
global uniform float px_size;
uniform float outline = 0.72;
uniform float crease = 0.30;
uniform float levels = 16.0;
uniform float dither = 0.45;

const float B4[16] = { 0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0 };

void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }

float ldepth(vec2 uv, mat4 inv) {
	vec4 v = inv * vec4(uv * 2.0 - 1.0, textureLod(depth_tex, uv, 0.0).r, 1.0);
	return min(-v.z / v.w, 400.0);
}
vec3 norm(vec2 uv) { return textureLod(nr_tex, uv, 0.0).xyz * 2.0 - 1.0; }

void fragment() {
	float px = max(px_size, 1.0);
	vec2 cell = floor(FRAGCOORD.xy / px);
	vec2 inv = 1.0 / VIEWPORT_SIZE;
	vec2 c = (cell + 0.5) * px * inv;
	vec2 s = px * inv;
	vec3 col = vec3(0.0);
	if (px < 1.5) { col = textureLod(screen, c, 0.0).rgb; }
	else {
		// centre-weighted: keeps speculars and eye-glows from averaging away
		col = textureLod(screen, c, 0.0).rgb * 0.36;
		col += textureLod(screen, c + s * vec2(-0.3, -0.3), 0.0).rgb * 0.16;
		col += textureLod(screen, c + s * vec2( 0.3, -0.3), 0.0).rgb * 0.16;
		col += textureLod(screen, c + s * vec2(-0.3,  0.3), 0.0).rgb * 0.16;
		col += textureLod(screen, c + s * vec2( 0.3,  0.3), 0.0).rgb * 0.16;
	}
	float d = ldepth(c, INV_PROJECTION_MATRIX);
	if (d < 380.0) {
		vec3 n = norm(c);
		float graz = clamp(n.z, 0.12, 1.0);
		float th = (0.10 + d * 0.016) / graz;
		float sil = 0.0; float cr = 0.0;
		vec2 o[4] = { vec2(1, 0), vec2(-1, 0), vec2(0, 1), vec2(0, -1) };
		for (int i = 0; i < 4; i++) {
			vec2 u = c + o[i] * s;
			float dd = ldepth(u, INV_PROJECTION_MATRIX) - d;
			sil = max(sil, smoothstep(th, th * 2.2, dd));
			if (abs(dd) < th) {
				float k = 1.0 - dot(n, norm(u));
				// light the upper lip of a crease, leave the lower one alone: reads as a chiselled edge
				cr = max(cr, smoothstep(0.18, 0.62, k) * step(0.0, dot(o[i], vec2(-0.6, 1.0))));
			}
		}
		float fade = 1.0 - smoothstep(26.0, 70.0, d);
		col *= 1.0 + cr * crease * fade * (1.0 - sil);
		col *= 1.0 - sil * outline * mix(0.35, 1.0, fade);
	}
	// luminance quantisation in perceptual space, hue preserved, ordered dither between steps
	float l = dot(col, vec3(0.2126, 0.7152, 0.0722)) + 1e-5;
	float g = pow(l, 0.4545);
	ivec2 b = ivec2(mod(cell, 4.0));
	float th4 = (B4[b.y * 4 + b.x] + 0.5) / 16.0 - 0.5;
	float q = floor(g * levels + 0.5 + th4 * dither) / levels;
	q = max(q, 0.35 / levels);
	col *= pow(q, 2.2) / l;
	ALBEDO = col;
	ALPHA = 1.0;
}
