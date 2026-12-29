shader_type sky;
// There is sky in every direction here, down included. One eclipse. It can open.
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
uniform vec3 sun_dir = vec3(-0.10, 0.165, -0.90);
uniform float open = 0.0;      // the eclipse is a lid
uniform float white = 0.0;     // the last phase
uniform float dawn = 0.0;      // afterwards
float star(vec3 d, float s, float keep) {
	vec3 a = abs(d); vec2 u = a.y > a.x && a.y > a.z ? d.xz / a.y + 3.0 * sign(d.y) : a.x > a.z ? d.zy / a.x + 9.0 * sign(d.x) : d.xy / a.z + 15.0 * sign(d.z); vec2 i = floor(u * s), f = fract(u * s) - 0.5; float h = fract(sin(dot(i, vec2(12.9898, 78.233))) * 43758.5453);
	return step(h, keep) * smoothstep(0.42, 0.1, length(f)) * fract(h * 9173.0 / keep);
}
void sky() {
	vec3 d = EYEDIR; vec3 m = normalize(sun_dir); float a = dot(d, m); vec3 u = normalize(cross(m, vec3(0, 1, 0))), v = cross(u, m); vec2 p = vec2(dot(d, u), dot(d, v)) / max(a, 0.02); float r = length(p), th = atan(p.y, p.x);
	float az = atan(d.x, d.z) * 0.15915494; float n = texture(fx_noise, vec2(az, d.y * 0.336) + 0.1).r, n2 = texture(fx_noise, vec2(az * 3.0, d.y * 0.75) + vec2(TIME * 0.0012, 0.3)).r, rg = texture(fx_noise, vec2(az * 2.0, d.y * 0.53) + 0.6).g;      // whole turns, so there is no seam
	float band = exp(-pow(d.y * 0.8 + d.x * 0.45 - 0.12, 2.0) * 5.0);
	vec3 c = mix(vec3(0.006, 0.005, 0.016), vec3(0.022, 0.014, 0.052), smoothstep(0.30, 0.75, n)); c += vec3(0.085, 0.030, 0.130) * band * smoothstep(0.42, 0.80, n2) + vec3(0.010, 0.075, 0.095) * band * smoothstep(0.50, 0.85, n) + vec3(0.15, 0.070, 0.085) * band * rg * 0.45;
	c += vec3(0.86, 0.88, 1.0) * star(d, 90.0, 0.010) * 1.6 + vec3(1.0, 0.8, 0.6) * star(d, 46.0, 0.006) * 1.8;
	if (a > 0.0 && dawn < 0.99) {
		p += vec2(-1.1, 0.28) * dawn; r = length(p); th = atan(p.y, p.x);      // at the end it moves off the sun
		float R = 0.205; float str = texture(fx_noise, vec2(th * 0.4775, 0.13 + TIME * 0.004)).r * 0.65 + texture(fx_noise, vec2(th * 1.2732, 0.61 - TIME * 0.006)).r * 0.35; float cor = exp(-(r - R) * mix(17.0, 6.5, str * str * 1.6)) * step(R, r);
		cor *= smoothstep(0.75, 0.30, r); c += vec3(1.0, 0.80, 0.52) * cor * 1.5 + vec3(0.42, 0.24, 0.34) * exp(-max(r - R, 0.0) * 5.0) * 0.32; c = mix(c, vec3(0.004, 0.002, 0.010), smoothstep(R + 0.002, R - 0.003, r)); c += vec3(1.0, 0.93, 0.80) * smoothstep(0.006, 0.0, abs(r - R - 0.002)) * 2.4;
		float acc = smoothstep(0.045, 0.0, abs(p.y * 3.4 - p.x * 0.5)) * smoothstep(0.62, 0.24, r) * step(R, r) * (0.4 + 0.9 * texture(fx_noise, vec2(r * 3.0 - TIME * 0.03, 0.8)).r); c += vec3(1.0, 0.66, 0.34) * acc * 0.8;
		if (open > 0.001) {      // two lids of night drawing back from something that was always looking
			float lid = R * 0.98 * open * sqrt(max(0.0, 1.0 - pow(p.x / (R * 0.98), 2.0))); float in_ = smoothstep(0.004, -0.004, abs(p.y) - lid) * step(r, R); float ir = texture(fx_noise, vec2(th * 2.546, r * 2.5)).g; vec3 eye = mix(vec3(1.0, 0.90, 0.72), mix(vec3(1.0, 0.35, 0.08), vec3(0.85, 0.05, 0.05), ir), smoothstep(R * 0.62, R * 0.58, r)); eye *= 1.0 - smoothstep(0.012, 0.0, length(p * vec2(3.2, 1.0)) - 0.062); c = mix(c, eye * 2.2, in_); c += vec3(0.9, 0.06, 0.06) * open * exp(-r * 2.6) * 0.45;
		}
	}
	c = mix(c, vec3(0.86, 0.74, 0.66) * (0.45 + 0.55 * n) * (0.45 + 0.75 * smoothstep(-0.8, 0.5, d.y)), white * 0.88 * (1.0 - open * smoothstep(0.23, 0.18, r) * step(0.0, a)));
	if (dawn > 0.0) { float h = d.y; vec3 s = mix(vec3(0.80, 0.33, 0.13), vec3(0.07, 0.15, 0.33), smoothstep(-0.05, 0.50, h)); s = mix(s, vec3(0.30, 0.15, 0.17), smoothstep(0.0, -0.45, h)); s += vec3(1.0, 0.52, 0.20) * exp(-max(0.0, 1.0 - a) * 11.0) * 0.8 + vec3(1.0, 0.95, 0.85) * smoothstep(0.9965, 0.9975, a) * 3.0; s = mix(s, vec3(0.95, 0.50, 0.36), smoothstep(0.50, 0.75, texture(fx_noise, vec2(az * 2.0, h * 2.6)).r) * 0.45); c = mix(c, s, dawn); }
	COLOR = c;
}
