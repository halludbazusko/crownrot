shader_type spatial;
// Undertow. custom: start, life, seed, mode (0 swirl on the floor, 1 the point itself, facing the lens)
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
global uniform float fx_time;
varying flat vec3 tm; varying flat float mode;
void vertex() {
	float t = fx_time - INSTANCE_CUSTOM.x, l = INSTANCE_CUSTOM.y - t; tm = vec3(t, l, INSTANCE_CUSTOM.z); mode = INSTANCE_CUSTOM.w; if (t < 0.0 || l <= 0.0) VERTEX = vec3(0.0);
	else if (mode > 0.5) { float s = length(MODEL_MATRIX[0].xyz); MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]); }
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p), a = atan(p.y, p.x); float k = smoothstep(0.0, 0.5, tm.x) * smoothstep(0.0, 0.25, tm.y); if (r > 1.0 || k <= 0.0) discard;
	if (mode < 0.5) {
		float s = texture(fx_noise, vec2(a * 0.4775 + r * 0.55 + fx_time * 0.10, r * 0.8 + fx_time * 0.42) + tm.z).r; float arm = texture(fx_noise, vec2(a * 0.31831 * 2.0 + log(r + 0.05) * 1.1 - fx_time * 0.25, r * 0.5 + fx_time * 0.8)).g;
		float f = smoothstep(1.0, 0.72, r) * k; float dark = smoothstep(0.75, 0.05, r) * 0.80; vec3 c = mix(vec3(0.42, 0.16, 1.0), vec3(1.0, 0.10, 0.22), smoothstep(0.55, 0.15, r)) * arm * (1.3 - r) * 0.55 + vec3(0.9, 0.05, 0.10) * smoothstep(0.03, 0.0, abs(r - 0.97)) * 1.2;
		ALBEDO = c * f; ALPHA = clamp(dark * (0.6 + 0.5 * s) * f + arm * f * 0.25, 0.0, 1.0);
	} else {
		float R = 0.34 * k * (1.0 + 0.05 * sin(fx_time * 21.0)); float core = smoothstep(R, R - 0.03, r); float ring = smoothstep(0.10, 0.0, abs(r - R - 0.02)) * (0.6 + 0.7 * texture(fx_noise, vec2(a * 0.4775 + fx_time * 0.8, 0.2)).r); float disc = smoothstep(0.07, 0.0, abs(p.y * 4.0 + p.x * 0.7)) * smoothstep(1.0, 0.35, r) * step(p.y + 0.05, 0.2);
		vec3 c = vec3(1.0, 0.72, 0.86) * ring * 2.4 + vec3(0.65, 0.25, 1.0) * disc * 1.8 * (1.0 - core * step(0.0, p.y)) + vec3(0.35, 0.10, 0.8) * exp(-max(r - R, 0.0) * 6.0) * 0.6 * smoothstep(1.0, 0.6, r) * (1.0 - core); ALBEDO = c * k; ALPHA = clamp(max(core, ring * 0.6) * k, 0.0, 1.0);
	}
}
