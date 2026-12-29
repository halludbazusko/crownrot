shader_type sky;
// Night over the Forgotten Kingdom: a broken moon wearing a crown of its own debris.
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
uniform vec3 zenith : source_color = vec3(0.035, 0.055, 0.115);
uniform vec3 horizon : source_color = vec3(0.17, 0.23, 0.33);
uniform vec3 ember : source_color = vec3(0.42, 0.20, 0.13);
uniform vec3 moon_dir = vec3(-0.35, 0.42, -0.84);
uniform float energy = 1.0;
uniform float moon = 1.0;
uniform float coin = 0.0;       // a sun with no warmth in it, seen through ash
uniform vec3 cloud_lo : source_color = vec3(0.21, 0.235, 0.30);
uniform vec3 cloud_hi : source_color = vec3(0.527, 0.584, 0.68);
void sky() {
	vec3 d = EYEDIR; float h = max(d.y, 0.0);
	vec3 c = mix(horizon, zenith, pow(h, 0.45));
	c += ember * pow(1.0 - h, 9.0) * 0.55 * (0.4 + 0.6 * max(0.0, dot(normalize(d.xz + 1e-4), normalize(vec2(0.5, -1.0)))));
	vec3 m = normalize(moon_dir); float a = dot(d, m);
	vec3 u = normalize(cross(m, vec3(0, 1, 0))), v = cross(u, m); vec2 p = vec2(dot(d, u), dot(d, v)) / max(a, 0.01);
	if (!AT_CUBEMAP_PASS && moon > 0.5) {
		vec2 sp = floor(d.xz / (d.y + 0.35) * 210.0); float st = fract(sin(dot(sp, vec2(12.98, 78.23))) * 43758.5);
		c += step(0.9972, st) * fract(st * 917.0) * smoothstep(0.1, 0.5, h) * 0.8;
		float r = length(p);
		if (a > 0.0) {
			float t = texture(fx_noise, p * 2.2 + 0.3).r; float crack = smoothstep(0.012, 0.0, abs(p.x * 0.7 + p.y + (t - 0.5) * 0.10 - 0.02));
			float disc = smoothstep(0.118, 0.114, r) * (1.0 - crack);
			c = mix(c, vec3(0.80, 0.88, 1.0) * (0.55 + 0.75 * t), disc);
			float ring = smoothstep(0.012, 0.0, abs(length(p * vec2(1.0, 2.7) - vec2(0.0, 0.02)) - 0.215)) * step(0.45, texture(fx_noise, vec2(atan(p.y, p.x) * 0.9, 0.3)).r);
			c += vec3(0.75, 0.72, 0.62) * ring * 0.8 * (1.0 - disc * step(p.y, 0.0) * 0.0);
			c += vec3(0.35, 0.45, 0.65) * (exp(-r * 6.0) * 0.55 + exp(-r * 22.0) * 0.6);
		}
	}
	vec2 q = d.xz / (h + 0.16); float n = texture(fx_noise, q * 0.055 + TIME * 0.0016).r * 0.65 + texture(fx_noise, q * 0.17 - TIME * 0.003).r * 0.35;
	float cl = smoothstep(0.46, 0.72, n) * smoothstep(0.02, 0.22, h);
	vec3 cc = mix(cloud_lo, cloud_hi, pow(max(a, 0.0), 3.0) * 0.9 + 0.12);
	c = mix(c, cc, cl * 0.88);
	if (!AT_CUBEMAP_PASS && coin > 0.0 && a > 0.0) { float r = length(p); c = mix(c, vec3(1.0, 0.86, 0.66), smoothstep(0.075, 0.071, r) * coin); c += vec3(0.9, 0.5, 0.3) * exp(-r * 7.0) * 0.45 * coin; }
	COLOR = c * energy;
}
