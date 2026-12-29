shader_type canvas_item;
// Final grade at native resolution: shockwave refraction, split-tone, vignette, damage and low-health response.
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform vec4 shocks[4];   // xy screen uv, z radius, w strength
uniform float hurt = 0.0;
uniform float low = 0.0;
uniform float flash = 0.0;
uniform vec3 flash_col : source_color = vec3(1.0);
uniform float desat = 0.0;
uniform vec3 shadow_tint = vec3(0.90, 0.98, 1.12);
uniform vec3 light_tint = vec3(1.06, 1.01, 0.92);
uniform float vig = 0.55;

void fragment() {
	vec2 uv = SCREEN_UV; float asp = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
	vec2 off = vec2(0.0);
	for (int i = 0; i < 4; i++) {
		if (shocks[i].w > 0.0) {
			vec2 dl = (uv - shocks[i].xy) * vec2(asp, 1.0); float r = length(dl);
			float k = 1.0 - smoothstep(0.0, 0.07, abs(r - shocks[i].z));
			off -= normalize(dl + 1e-5) / vec2(asp, 1.0) * k * shocks[i].w;
		}
	}
	vec2 e = uv - 0.5; float ed = dot(e, e);
	vec2 ca = e * ed * (0.004 + hurt * 0.025) + off * 0.25;
	vec3 c = vec3(texture(screen, uv + off + ca).r, texture(screen, uv + off).g, texture(screen, uv + off - ca).b);
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	c *= mix(shadow_tint, light_tint, smoothstep(0.05, 0.65, l));
	c = mix(c, c * c * (3.0 - 2.0 * c), 0.35);
	c = mix(c, vec3(l) * vec3(0.8, 0.86, 1.0), desat);
	float v = smoothstep(0.18, 0.62, ed);
	c *= 1.0 - v * vig;
	float pulse = 0.6 + 0.4 * sin(TIME * 5.0);
	c = mix(c, vec3(0.42, 0.01, 0.03), clamp(v * (hurt * 0.75 + low * 0.50 * pulse), 0.0, 0.85));
	c = mix(c, flash_col, flash);
	COLOR = vec4(c, 1.0);
}
