shader_type spatial;
// Mesh projectiles and pickups: spectral blades, crystals, crescents, soul gems. custom: seed, mode, age, param
render_mode unshaded, blend_premul_alpha, depth_draw_always, cull_disabled, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
varying vec4 cu; varying vec4 ic; varying vec3 lp;
void vertex() { cu = INSTANCE_CUSTOM; ic = COLOR; lp = VERTEX; }
void fragment() {
	float row = floor(ic.r * 16.0 + 0.5); int m = int(cu.y + 0.5); vec3 n = FRONT_FACING ? NORMAL : -NORMAL; float f = 1.0 - clamp(dot(n, VIEW), 0.0, 1.0); vec3 wn = (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz; float key = clamp(dot(wn, normalize(vec3(0.4, 0.8, 0.45))), 0.0, 1.0); float v, o;
	if (m == 0) { v = 0.34 + key * 0.38 + pow(f, 1.5) * 0.55; o = 0.80; float sp = step(0.93, nz(lp.xy * 0.7 + cu.x).b + 0.2 * key); v += sp * 0.3; }                 // crystal
	else if (m == 1) { float fl = nz(vec2(lp.z * 0.25 - cu.z * 1.1 + cu.x, lp.x * 0.5)).r; v = 0.30 + pow(f, 0.9) * 0.5 + fl * 0.42; o = 0.42 + 0.3 * f; }              // spectral steel
	else if (m == 2) { float s = nz(vec2(UV.x * 0.8 + cu.x, UV.y * 0.7 - cu.z * 0.8)).a; v = pow(UV.y, 1.8) * 1.05 + s * 0.28 - smoothstep(0.32, 0.5, abs(UV.x - 0.5)) * 1.1; o = 0.55; if (v < 0.10) discard; }                                  // crescent wave
	else { v = 0.30 + key * 0.34 + pow(f, 2.0) * 0.28 + 0.07 * sin(fx_time * 6.0 + cu.x * 40.0); o = 0.95; }                                                             // gem
	ALBEDO = ramp(v, row) * ic.g * ic.a; ALPHA = clamp(o * ic.a, 0.0, 1.0);
	float th = thin(ic.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); ALBEDO *= th; ALPHA *= th;
}
