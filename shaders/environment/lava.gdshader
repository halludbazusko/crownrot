shader_type spatial;
// The lake. A flat sheet; it swells when the Colossus moves and goes grey when it dies.
render_mode unshaded, cull_back;
global uniform sampler2D fx_noise : filter_linear, repeat_enable;
global uniform float fx_time;
#include "res://shaders/environment/molten.gdshaderinc"
uniform float heat = 0.0;
uniform float dead = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += 0.10 * sin(fx_time * 1.1 + wp.x * 0.5) + 0.08 * sin(fx_time * 0.8 + wp.z * 0.7); }
void fragment() { vec4 M = molten(floor(wp.xz * 8.0) / 8.0 * 0.7, fx_time, heat); float n = texture(fx_noise, wp.xz * 0.05).r; ALBEDO = mix(M.rgb, vec3(0.10, 0.095, 0.10) * (0.5 + n), smoothstep(0.0, 0.35, dead * 1.35 - n)); }
