shader_type spatial;
// Energy projectiles: a velocity-aligned tail quad and a camera-facing core quad, each drawn procedurally per element.
// basis.z = heading * tail length, basis.x length = radius. custom: seed, mode, age(s), param. COLOR: ramp row/16, intensity, tail, alpha
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, world_vertex_coords, fog_disabled, shadows_disabled;
#include "res://shaders/vfx/fx.gdshaderinc"
varying vec4 cu; varying vec4 ic; varying float part; varying float gr; varying float close;
void vertex() {
	cu = INSTANCE_CUSTOM; ic = COLOR; part = UV2.x; close = 1.0 - smoothstep(5.0, 11.0, distance(MODEL_MATRIX[3].xz, player_pos.xz)); vec3 o = MODEL_MATRIX[3].xyz, f = MODEL_MATRIX[2].xyz; float R = length(MODEL_MATRIX[0].xyz), L = length(f); vec3 d = f / max(L, 1e-4);
	gr = clamp(floor(R * 26.0), 26.0, 72.0);      // big orbs keep small pixels
	if (R < 0.001) VERTEX = vec3(0.0, -9999.0, 0.0);
	else if (UV2.x > 0.5) { vec3 c = o + normalize(CAMERA_POSITION_WORLD - o) * R * 0.35; VERTEX = c + (INV_VIEW_MATRIX[0].xyz * (UV.x - 0.5) + INV_VIEW_MATRIX[1].xyz * (0.5 - UV.y)) * R * 3.0; }
	else { vec3 s = normalize(cross(d, CAMERA_POSITION_WORLD - o)); VERTEX = o + d * R * 0.9 - d * UV.y * (L + R * 0.9) + s * (UV.x - 0.5) * R * 2.7; }
}
void fragment() {
	int m = int(cu.y + 0.5); float row = floor(ic.r * 16.0 + 0.5), v = 0.0, o = 0.5, t = cu.z; bool rim = false;
	if (part < 0.5) {
		vec2 uv = vec2((floor(UV.x * 14.0) + 0.5) / 14.0, (floor(UV.y * 30.0) + 0.5) / 30.0); float x = abs(uv.x * 2.0 - 1.0), y = uv.y; float w = sqrt(min(1.0, y * 5.0)) * pow(1.0 - y, 0.75);
		float n = nz(vec2(uv.x * 0.45 + cu.x, y * 0.42 - t * 1.7)).r, st = nz(vec2(uv.x * 0.8 + cu.x, y * 0.1 - t * 0.8)).a;
		if (m == 1) { float z = (nz(vec2(y * 0.9 + cu.x, floor(t * 28.0) * 0.17)).r - 0.5) * 1.3 * y; v = smoothstep(0.30, 0.0, abs((uv.x * 2.0 - 1.0) + z)) * (1.25 - y) + (1.0 - x) * 0.35 * (1.0 - y); }
		else if (m == 2) { v = (w - x) * 0.85 + (st - 0.45) * 0.55 - y * 0.35; o = 0.25; }
		else if (m == 3 || m == 6) { v = (w - x) * 1.1 + (n - 0.5) * 1.5 - y * 0.35; o = 0.85; v *= 0.62; }
		else if (m == 4) { v = (w * 0.7 - x) * 1.3 + (st - 0.5) * 0.4 - y * 0.2; o = 0.2; }
		else if (m == 5) { v = (w * 0.8 - x) * 1.1 - y * 0.25 + step(0.78, nz(vec2(uv.x + cu.x, y * 0.7 - t * 2.0)).b) * 0.6 * (1.0 - y); o = 0.25; }
		else if (m == 8) { v = (w * 0.75 - x) * 0.9 + (n - 0.5) * 0.6 - y * 0.3; o = 0.7; v *= 0.8; }
		else { v = (w - x) * 1.25 + (n - 0.5) * 1.55 - y * 0.42; o = 0.6; }
		v *= ic.b; if (v < 0.05) discard;
	} else {
		vec2 p = (floor(UV * gr) + 0.5) / gr * 3.0 - 1.5; float r = length(p), a = atan(p.y, p.x);
		if (m == 1) { float sp = pow(abs(cos(a * 2.0 + floor(t * 24.0) * 1.7)), 14.0) * smoothstep(1.5, 0.2, r); v = smoothstep(0.75, 0.0, r) * 1.4 + sp * 0.8; }
		else if (m == 2) { v = smoothstep(0.9, 0.0, r) * 0.55; o = 0.1; }
		else if (m == 3) { float sw = nz(vec2(a / TAU * 2.0 + t * 0.9 + r * 0.5, r * 0.5 - t * 0.3)).r; float rim = smoothstep(0.20, 0.0, abs(r - 0.86)); v = rim * (0.34 + sw * 0.62) + smoothstep(1.45, 0.9, r) * (sw - 0.35) * 0.8; if (r < 0.80) { v = max(v, 0.02 + smoothstep(0.55, 0.62, sw) * 0.35); o = 0.98; } else o = 0.5; if (r < 0.8) { ALBEDO = ramp(v, row) * ic.g; ALPHA = 0.97 * ic.a; v = -1.0; } }
		else if (m == 4) { vec2 q = abs(p); float star = max(0.0, 1.0 - (q.x * q.y * 16.0 + r * 0.75)); float c = cos(t * 5.0), s = sin(t * 5.0); vec2 e = abs(mat2(vec2(c, s), vec2(-s, c)) * p); float dia = smoothstep(0.14, 0.0, abs(e.x + e.y - 0.85)); v = star * 1.3 + dia * 0.9; o = 0.3; }
		else if (m == 5) { float c = cos(t * 9.0), s = sin(t * 9.0); vec2 e = abs(mat2(vec2(c, s), vec2(-s, c)) * p); float dd = e.x + e.y * 0.55; v = smoothstep(0.8, 0.1, dd) * 1.2 + smoothstep(0.10, 0.0, abs(max(e.x, e.y) - 0.78)) * 0.6; }
		else if (m == 6) { vec2 q = vec2(abs(p.x), p.y); float sk = max(length(q - vec2(0.0, 0.18)) - 0.78, -(length(q - vec2(0.30, 0.08)) - 0.23)); float jaw = max(abs(q.x) - 0.40, abs(p.y + 0.62) - 0.26); bool teeth = p.y < -0.55 && fract(p.x * 3.2 + 0.5) < 0.28; float b = min(sk, jaw); if (b < 0.0 && !teeth && length(q - vec2(0.0, -0.22)) > 0.13) { v = 0.62 + (p.y + 0.4) * 0.25 + step(-0.14, b) * -0.15; o = 0.95; } else { v = smoothstep(1.35, 0.4, r) * 0.55 * nz(p * 0.2 + vec2(cu.x, -t)).r * 1.6; if (length(q - vec2(0.30, 0.08)) < 0.13) v = 1.0; o = 0.6; } }
		else if (m == 8) { // white heart, red body, black rim, thin red ring: it has to read on fire, on snow and on another explosion
			float ring = step(1.20, r) * step(r, 1.36 + 0.06 * sin(t * 11.0)); v = r < 0.44 ? 1.05 : (r < 0.86 ? 0.55 + 0.12 * sin(a * 3.0 + t * 14.0) : ring * 0.62 * close); o = r < 1.20 ? 1.0 : 0.9 * ring * close; if (r >= 0.86 && r < mix(1.04, 1.20, close)) { rim = true; v = 0.06; } }
		else { float n = nz(p * 0.16 + vec2(cu.x - t * 0.5, t * 0.9)).r; v = (1.1 - r) * 1.15 + (n - 0.5) * 0.95; o = 0.75; }
		if (v < 0.05 && !(m == 3 && r < 0.8)) discard; v = max(v, 0.0);
	}
	if (v >= 0.0) { ALBEDO = ramp(v, row) * ic.g * ic.a * min(1.0, 0.4 + v * 1.5); ALPHA = clamp(o * min(1.0, v * 2.5) * ic.a, 0.0, 1.0); if (m == 3 && part > 0.5 && length(UV * 3.0 - 1.5) < 0.80) ALPHA = 0.94 * ic.a; }
	if (rim) { ALBEDO = vec3(0.012, 0.004, 0.010); ALPHA = 0.94 * ic.a; }
	float th = thin(ic.r, (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, CAMERA_POSITION_WORLD); ALBEDO *= th; ALPHA *= th;
}
