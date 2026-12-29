// Shared painted-surface response. COLOR.rgb = painted albedo, COLOR.a = material id / 5
uniform sampler2DArray detail_tex : filter_nearest_mipmap, repeat_enable;
uniform sampler2DArray detail_nrm : filter_nearest_mipmap, repeat_enable, hint_normal;
uniform float detail_scale = 1.0;
uniform float normal_depth = 1.0;
const int LAYER[6] = { 0, 1, 2, 3, 0, 4 };         // cloth metal bone flesh glow wood
const float ROUGH[6] = { 0.95, 0.42, 0.72, 0.66, 0.6, 0.85 };
const float METALLIC_[6] = { 0.0, 0.72, 0.0, 0.0, 0.0, 0.0 };
