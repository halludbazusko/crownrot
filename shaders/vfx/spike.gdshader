shader_type spatial;
// Solid eruptions (ice, bone, stone). Opaque on purpose: they belong to the world and take the pixel pass. custom.w: 0 crystal, 1 rock
render_mode cull_back, diffuse_burley;
#include "res://shaders/vfx/fx.gdshaderinc"
varying vec4 vd; varying vec4 ic; varying vec3 lp;
void vertex() {
	float a = (fx_time - INSTANCE_CUSTOM.x) / INSTANCE_CUSTOM.y; ic = COLOR; vd = vec4(a, INSTANCE_CUSTOM.z, INSTANCE_CUSTOM.w, 0.0); lp = VERTEX;
	if (a < 0.0 || a >= 1.0) VERTEX = vec3(0.0);
	else { float up = min(1.0, a * INSTANCE_CUSTOM.y / 0.09); up = 1.0 + 0.18 * sin(up * PI) - pow(1.0 - up, 2.0); VERTEX.y = VERTEX.y * up - (1.0 - up) * 0.5; VERTEX.y -= smoothstep(0.82, 1.0, a) * 1.1; }
}
void fragment() {
	float k = nz(lp.xy * 0.5 + lp.z * 0.3 + vd.y).r; float cut = smoothstep(0.72, 1.0, vd.x); if (k < cut * 0.95) discard; float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.7); float row = floor(ic.r * 16.0 + 0.5);
	if (vd.z < 0.5) { ALBEDO = ramp(0.42 + k * 0.25, row) * 0.55; EMISSION = ramp(0.30 + f * 0.7, row) * (0.35 + f * 0.9) * ic.g * (1.0 + 2.0 * max(0.0, 1.0 - vd.x * 7.0)); ROUGHNESS = 0.12; SPECULAR = 0.8; }
	else { ALBEDO = vec3(0.16, 0.15, 0.15) * (0.5 + k); EMISSION = ramp(0.8, row) * smoothstep(0.35, 0.0, lp.y) * max(0.0, 1.0 - vd.x * 1.6) * ic.g; ROUGHNESS = 0.9; }
	vec2 dp = floor(FRAGCOORD.xy / 3.0); if (thin(ic.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD) + 0.35 < fract(dot(dp, vec2(0.7549, 0.5698))) * 1.02) discard;
}
