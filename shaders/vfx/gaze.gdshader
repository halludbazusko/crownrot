shader_type spatial;
// The light of the opened Eye where it touches the floor (mode 0) and the shaft it comes down (mode 1).
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
global uniform float fx_time;
uniform float k = 0.0; uniform float mode = 0.0; uniform float hot = 1.0;
void fragment() {
	if (mode < 0.5) {
		vec2 p = UV * 2.0 - 1.0; float r = length(p), a = atan(p.y, p.x); if (r > 1.0) discard; float ir = texture(fx_noise, vec2(a * 0.6366 + fx_time * 0.05, r * 0.6 - fx_time * 0.5)).g; float rim = smoothstep(0.05, 0.0, abs(r - 0.955)); float pu = smoothstep(0.03, 0.0, abs(length(p * vec2(2.6, 1.0)) - 0.42));
		ALBEDO = (vec3(1.0, 0.10, 0.07) * (0.22 + 0.60 * ir * smoothstep(0.2, 0.9, r)) + vec3(1.0, 0.25, 0.12) * rim * 1.6 + vec3(1.0, 0.2, 0.1) * pu * 0.5) * k * hot * smoothstep(1.0, 0.97, r);
	} else { float e = pow(clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 2.0); float s = texture(fx_noise, vec2(UV.x * 2.0 + fx_time * 0.03, UV.y * 0.2)).r; ALBEDO = vec3(1.0, 0.14, 0.10) * e * (0.25 + 0.75 * s) * k * 0.17 * hot * smoothstep(0.0, 0.5, UV.y); }
}
