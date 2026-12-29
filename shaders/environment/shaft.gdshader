shader_type spatial;
// A shaft of late light. A quad that turns about its own long axis to face the lens.
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
global uniform float fx_time;
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
uniform vec3 tint : source_color = vec3(1.0, 0.88, 0.52);
uniform float power = 0.20;
varying float seed; varying float fade;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz, ax = normalize(MODEL_MATRIX[1].xyz), to = normalize(CAMERA_POSITION_WORLD - o); vec3 sd = normalize(cross(ax, to));
	vec3 w = o + ax * VERTEX.y * length(MODEL_MATRIX[1].xyz) + sd * VERTEX.x * length(MODEL_MATRIX[0].xyz);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0); seed = fract(o.x * 0.37 + o.z * 0.71); fade = smoothstep(4.0, 13.0, distance(CAMERA_POSITION_WORLD, w));
}
void fragment() {
	float x = UV.x * 2.0 - 1.0; float n = texture(fx_noise, vec2(UV.x * 0.30 + seed * 5.0, seed + fx_time * 0.006)).r; float d = texture(fx_noise, vec2(UV.x * 0.4 + seed, UV.y * 0.8 + fx_time * 0.012)).r;
	float a = (1.0 - smoothstep(0.2, 1.0, abs(x))) * smoothstep(0.30, 0.62, n) * smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.55, UV.y) * (0.55 + 0.7 * d);
	ALBEDO = tint * a * power * fade * (0.8 + 0.2 * sin(fx_time * 0.4 + seed * 20.0)); 
}
