shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
global uniform float fx_time;
global uniform vec3 player_pos;
varying vec3 tint;
void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0, 0, 0, 1)).xyz; float h = VERTEX.y;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w.xz += vec2(sin(fx_time * 1.7 + o.x * 0.35 + o.z * 0.2), cos(fx_time * 1.3 + o.z * 0.3)) * 0.11 * h;
	vec2 d = w.xz - player_pos.xz; float l = length(d);
	w.xz += normalize(d + 0.001) * smoothstep(1.5, 0.2, l) * h * 0.75; w.y -= smoothstep(1.4, 0.2, l) * h * 0.5;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	NORMAL = normalize(inverse(mat3(MODEL_MATRIX)) * vec3(0, 1, 0));
	tint = COLOR.rgb;
}
void fragment() { ALBEDO = tint * 0.9; ROUGHNESS = 1.0; BACKLIGHT = tint * 0.5; }
