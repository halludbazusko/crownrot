// What is under the floor: three depths of stars and the cloud they are in, sliding against each other as the camera moves.
float star_layer(vec2 p, float cell, float keep, float t) {
	vec2 q = p / cell, i = floor(q), f = fract(q); vec3 h = fract(sin(vec3(dot(i, vec2(127.1, 311.7)), dot(i, vec2(269.5, 183.3)), dot(i, vec2(419.2, 371.9)))) * 43758.5453);
	if (h.z > keep) return 0.0; vec2 c = 0.15 + 0.7 * h.xy; float r = 0.035 + 0.09 * h.z / keep; vec2 o = abs(f - c); return step(max(o.x, o.y), r) * (0.45 + 0.55 * sin(t * (0.6 + h.x * 2.0) + h.y * 40.0)) * (0.35 + h.y);
}
vec3 deep(vec3 wp, vec2 slide, float t) {
	vec2 a = wp.xz + slide * 3.0, b = wp.xz + slide * 11.0, c = wp.xz + slide * 30.0; float n = texture(fx_noise, c * 0.011).r, m = texture(fx_noise, c * 0.027 + 0.4).r, k = texture(fx_noise, b * 0.018 + 0.7).g;
	vec3 col = mix(vec3(0.004, 0.003, 0.012), vec3(0.030, 0.012, 0.070), smoothstep(0.46, 0.80, n)); col += vec3(0.002, 0.030, 0.040) * smoothstep(0.52, 0.82, m); col += vec3(0.09, 0.018, 0.055) * smoothstep(0.62, 0.86, n * 0.6 + m * 0.4) + vec3(0.008, 0.005, 0.020) * k;
	return col + vec3(0.85, 0.85, 1.0) * (star_layer(a, 0.9, 0.10, t) * 0.55 + star_layer(b, 1.1, 0.16, t) * 0.8) + vec3(1.0, 0.82, 0.62) * star_layer(c, 1.7, 0.18, t);
}
