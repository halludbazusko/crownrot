#include "res://shaders/environment/surface.gdshaderinc"
uniform vec3 rim_col : source_color = vec3(0.45, 0.6, 0.9);
uniform float rim = 0.5;
uniform float glow = 3.0;
uniform vec3 glow_tint : source_color = vec3(1.0);
global uniform sampler2D fx_noise : filter_nearest, repeat_enable;
global uniform float fx_time;

void shade(vec4 vc, vec2 uv, vec3 n, vec3 view, out vec3 alb, out float ro, out float me, out vec3 em) {
	int m = int(vc.a * 5.0 + 0.5); float d = texture(detail_tex, vec3(uv * detail_scale, float(LAYER[m]))).r * 2.0;
	alb = vc.rgb * d; ro = ROUGH[m]; me = METALLIC_[m]; em = vec3(0.0);
	float f = pow(1.0 - clamp(dot(n, view), 0.0, 1.0), 2.6);
	em += rim_col * f * rim * (0.45 + 0.55 * clamp(n.y + 0.3, 0.0, 1.0));
	if (m == 4) { alb = vec3(0.0); em = vc.rgb * glow_tint * glow * (0.9 + 0.2 * sin(fx_time * 9.0)); }
}
