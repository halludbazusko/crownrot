// Molten metal, shared by the lake, the runnels, the seams and the pools. Yellow on purpose: red belongs to telegraphs.
uniform vec4 cold[8];      // x, z, radius, strength: where a cold bell has just been rung
float quenched(vec2 p) { float q = 0.0; for (int i = 0; i < 8; i++) q = max(q, cold[i].w * smoothstep(cold[i].z, cold[i].z * 0.82, distance(p, cold[i].xy))); return q; }
// xyz emission, w how much is open metal (the rest is crust)
vec4 molten(vec2 p, float t, float heat) {
	vec2 f = vec2(texture(fx_noise, p * 0.017 + t * 0.004).r, texture(fx_noise, p * 0.017 + 0.5 - t * 0.003).r) * 0.6; vec2 g = floor(p * 9.0) / 9.0;
	float a = texture(fx_noise, g * 0.045 + f * 0.35 + vec2(t * 0.010, 0.0)).b, b = texture(fx_noise, g * 0.10 - f * 0.2 - vec2(0.0, t * 0.013)).g; float open = clamp(smoothstep(0.62 - heat * 0.55, 0.98, a) * 0.9 + b * 0.5 + heat * 0.32, 0.0, 1.0); open = floor(open * 11.0 + 0.5) / 11.0;
	vec3 c = mix(vec3(0.16, 0.035, 0.012), vec3(1.0, 0.36, 0.03), smoothstep(0.0, 0.45, open)); c = mix(c, vec3(1.0, 0.72, 0.20), smoothstep(0.45, 0.85, open)); return vec4(c * (0.35 + open * 1.9), open);
}
