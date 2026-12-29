// Shared VFX vocabulary. Colour always comes from a palette ramp row, so every element keeps one hue family.
global uniform float fx_time;
global uniform float fx_bright;
global uniform sampler2D fx_noise : filter_nearest, repeat_enable;
global uniform sampler2D fx_ramps : source_color, filter_nearest, repeat_disable;
global uniform float fx_crowd;
global uniform float fx_own;
global uniform vec3 player_pos;
const float ROWS = 12.0;

vec3 ramp(float v, float row) {
	v = clamp(v, 0.008, 0.992); vec3 c = texture(fx_ramps, vec2(v, (row + 0.5) / ROWS)).rgb;
	c = mix(vec3(dot(c, vec3(0.3, 0.5, 0.2))), c, 1.18); return max(c, vec3(0.0)) * (0.50 + v * v * 0.95) * fx_bright;
}
float h11(float n) { return fract(sin(n * 127.1) * 43758.5453); }
vec3 h31(float n) { return fract(sin(vec3(n, n + 7.31, n + 13.7) * vec3(127.1, 311.7, 74.7)) * 43758.5453); }
vec4 nz(vec2 u) { return texture(fx_noise, u); }

// How much of a friendly effect to draw here. Thins with the crowd, near the lens and in front of the hero.
// Row 7 (hostile) and hazards, whose row carries an extra quarter, are never thinned: what hurts you always shows.
float thin(float code, vec3 wp, vec3 cam) {
	float r = code * 16.0; float extra = r - floor(r + 0.05); if (abs(r - 7.0) < 0.1 || extra > 0.12) return 1.0;
	vec3 h = player_pos + vec3(0.0, 1.0, 0.0); vec3 d = normalize(h - cam); float along = dot(wp - cam, d); float off = length(wp - cam - d * along); float veil = (1.0 - smoothstep(1.0, 3.4, off)) * step(along, distance(h, cam) + 0.6);
	float near = 1.0 - smoothstep(2.2, 6.5, distance(wp.xz, player_pos.xz));      // in a crowd the ground the hero stands on is kept clear; the show goes on around it
	return smoothstep(3.0, 9.5, distance(wp, cam)) * (1.0 - 0.62 * fx_crowd) * (1.0 - veil * (0.10 + 0.72 * fx_crowd)) * (1.0 - 0.55 * near * fx_crowd) * fx_own;
}
