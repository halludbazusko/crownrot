class_name CursedForest extends MapBase
## Map 2. The wood took every grave as a child. Its rules: red thorns hurt whoever stands in them, green pods hurt everyone else.
const CRADLE := Vector3(0, 0, -30); const CLEAR := 22.0; const POD_R := 5.2
const PODS := [[-13, 18], [14, 27], [-26, 34], [30, 18], [-31, 12], [-46, 8], [27, -8], [47, 6], [-27, -10], [-50, -20], [30, -42], [-24, -50], [8, 49], [44, 40], [-44, 34]]
var briars: Array[Dictionary] = []; var pods: Array[Dictionary] = []; var clouds: Array[Dictionary] = []; var next := 48.0; var bite := 0.0; var fx: Vfx; var game: Node
var ring: MultiMesh; var ring_r := 0.0; var ring_to := 0.0; var ring_on := false; var closing := 1.0

func build() -> void:
	kit = "res://assets/environments/cursed_forest/"; big_pieces = ["giant_a", "giant_b", "giant_c", "chapel", "lantern_oak", "fallen_giant"]; windy = {"lantern_oak": 0.5, "twisted_a": 0.4, "twisted_b": 0.4, "twisted_c": 0.4, "giant_a": 0.3, "giant_b": 0.3, "giant_c": 0.3}; flat = ["rock_b", "shroom_a"]
	start = Vector3(0, 0, 36); boss_at = CRADLE; ambient = [2, 3]; sounds = [["amb_forest", -13.0], ["amb_wind", -24.0]]; rim = Color("#b4e6e0"); rim_k = 1.9; glow_k = 0.50
	grade = {"shadow_tint": Vector3(0.90, 1.06, 1.02), "light_tint": Vector3(1.09, 1.03, 0.84), "vig": 0.60}
	_rng.seed = 211; _n.seed = 14; _n.frequency = 0.026; _n.fractal_octaves = 3; _n2.seed = 19; _n2.frequency = 0.05
	_heights(); _terrain(); _landmarks(); _dressing(); _perimeter(); _flush(); _undergrowth(); _light(); _canopy()

func _mid(z: float) -> float: return 3.4 * sin(z * 0.085 + 0.4) - 1.3
func road(x: float, z: float) -> float:   # one hollow road in from the south; the forest has eaten the rest
	return smoothstep(4.4, 2.2, absf(x - _mid(z)) + _n2.get_noise_2d(x, z) * 1.6) * smoothstep(2.0, 14.0, z) * smoothstep(70.0, 64.0, z)
func clearing(x: float, z: float) -> float: return smoothstep(CLEAR + 2.0, CLEAR - 5.0, Vector2(x - CRADLE.x, z - CRADLE.z).length() + _n2.get_noise_2d(x, z) * 4.0)
func paved(x: float, z: float) -> float: return maxf(smoothstep(9.5, 6.0, Vector2(x - 40, z + 6).length() + _n2.get_noise_2d(x * 2, z * 2) * 4.0), smoothstep(8.5, 6.0, Vector2(x + 38, z + 34).length() + _n2.get_noise_2d(x * 2, z * 2) * 5.0) * 0.9)

func _heights() -> void:
	ground.h.resize(Ground.HN * Ground.HN)
	for j in Ground.HN:
		for i in Ground.HN:
			var x := i - Ground.HALF; var z := j - Ground.HALF; var r := Vector2(x, z).length(); var m := maxf(road(x, z), maxf(clearing(x, z), paved(x, z)))
			var y := _n.get_noise_2d(x, z) * 3.6 * (1.0 - m * 0.8) + _n2.get_noise_2d(x, z) * 0.35 * (1.0 - m)
			y += 1.3 * smoothstep(3.6, 7.5, absf(x - _mid(z))) * smoothstep(20.0, 34.0, z) * smoothstep(26.0, 10.0, absf(x))      # the road runs in a cutting
			y -= 1.0 * smoothstep(CLEAR + 4.0, 6.0, Vector2(x - CRADLE.x, z - CRADLE.z).length())                                      # the cradle is a bowl
			y += 9.0 * smoothstep(63.0, 88.0, r); ground.h[j * Ground.HN + i] = y

func _terrain() -> void:
	_mesh_ground(func(x: float, z: float) -> Color:
		var p := paved(x, z); var c := maxf(road(x, z), clearing(x, z) * (0.95 + _n2.get_noise_2d(x * 2.0, z * 2.0) * 1.1)) * (1.0 - p); var k := _n2.get_noise_2d(x * 0.8 + 40.0, z * 0.8)
		var lit := clampf(0.50 + k * 1.7, 0.0, 1.0); return Color(clampf(c, 0.0, 1.0), p, lit * (1.0 - c * 0.7), (1.0 - lit) * (1.0 - c * 0.7)), {"road": "rootsoil", "flag": "flagstone", "mud": "leaflitter", "grass": "moss"}, {"tint": Vector3(1.10, 1.08, 0.92), "grey": 0.04, "wet": 0.75})

func lamp(x: float, z: float, y: float, e: float, rng: float, col := Color("#ffb657"), shadow := false) -> void:
	var l := OmniLight3D.new(); l.position = Vector3(x, ground.height(x, z) + y, z); l.light_color = col; l.light_energy = e; l.omni_range = rng; l.omni_attenuation = 1.2; l.shadow_enabled = shadow; l.light_volumetric_fog_energy = 2.0; l.distance_fade_enabled = true; l.distance_fade_begin = 44.0; add_child(l)

func _landmarks() -> void:
	# The Cradle: nothing stands within twenty-two metres of her but what she allows.
	for i in 9: var a := PI + 0.35 + i * (PI - 0.7) / 8.0; put("roots_big", cos(a) * 26.5, CRADLE.z + sin(a) * 26.0, rad_to_deg(-a) + 90 + _rng.randf_range(-25, 25), _rng.randf_range(1.0, 1.4), 2.4, 0.2)
	for p in [[-24.5, -20, 2], [24.8, -22, 5], [-23.6, -42, 1], [23.5, -44, 3], [-17, -9.5, 0], [17.5, -10.5, 4]]: put("briar_a", p[0], p[1], p[2] * 60, 1.5)
	# The Lantern Oak, west: hung with everything people thought might help.
	put("lantern_oak", -36, -3, 25, 1.15, 1.9); lamp(-36, -3, 5.0, 6.0, 15.0, Color("#ffb657"), true); lamp(-31, 1, 2.8, 3.0, 8.0); lamp(-41, -7, 3.0, 3.0, 8.0)
	for i in 7: var a := i * TAU / 7 + 0.4; var x := -36 + cos(a) * 9.5; var z := -3 + sin(a) * 9.0; put("lantern_post", x, z, _rng.randf() * 360, 1.0, 0.25); lamp(x, z, 2.6, 2.2, 6.0)
	# The Swallowed Chapel, east.
	put("chapel", 40, -6, -90, 1.0); ground.box(43.8, -6, 1.0, 4.6, 0.0); for s in [-1, 1]: ground.box(40.2, -6 + s * 4.3, 4.0, 0.9, 0.0)
	ground.circle(36.0, -9.6, 1.1); ground.circle(36.0, -2.4, 1.1); lamp(40, -6, 2.6, 5.5, 12.0, Color("#ff9d4a"), true); put("lantern_post", 32.5, -11, 200, 1.0, 0.25); lamp(32.5, -11, 2.6, 2.2, 6.0); put("lantern_post", 32.5, -1, 100, 1.0, 0.25); lamp(32.5, -1, 2.6, 2.2, 6.0)
	for i in 9: put("menhir_b", 30.0 + (i % 3) * 3.4, 6.5 + (i / 3) * 3.2, _rng.randf_range(-25, 25) - 90, _rng.randf_range(0.42, 0.60), 0.8, 0.1, Vector2(_rng.randf_range(-0.2, 0.2), _rng.randf_range(-0.2, 0.2)))
	# The Witch-Stones, north-west: a ring that still works.
	for i in 9: var a := i * TAU / 9 + 0.2; put("menhir_a" if i % 2 else "menhir_b", -38 + cos(a) * 7.0, -34 + sin(a) * 7.0, rad_to_deg(-a) - 90, _rng.randf_range(0.95, 1.2), 0.65, 0.0, Vector2(_rng.randf_range(-0.08, 0.08), _rng.randf_range(-0.10, 0.10)))
	put("altar", -38, -34, 30, 1.0, Vector2(1.2, 0.7)); lamp(-38, -34, 2.0, 4.0, 10.0, Color("#8ff0c8"))
	# The Fallen Giant, south-east: a trunk as long as a street. You can walk through it.
	var gy := deg_to_rad(32.0); put("fallen_giant", 32, 32, 32, 1.25)
	for s in [-1, 1]: ground.box(32 + sin(gy) * 2.35 * s, 32 + cos(gy) * 2.35 * s, 9.0, 0.45, gy)
	put("stump", 43.5, 24.5, 0, 1.5, 1.3); for p in [[24, 38.5, 1.2], [38, 26, 1.0], [40, 33, 0.8]]: put("shroom_b", p[0], p[1], _rng.randf() * 360, p[2], 0.7)
	# The road in: leaning trees and one arch of thorn that was a gate once.
	put("arch", _mid(27.0), 27, 8, 1.0); for s in [-1, 1]: ground.circle(_mid(27.0) + s * 4.6, 27, 1.0)
	for i in 5: var z := 58.0 - i * 9.0; var s := 1.0 if i % 2 else -1.0; put(["twisted_a", "twisted_c", "twisted_b"][i % 3], _mid(z) + s * 7.0, z, _rng.randf() * 360, 1.1, 0.7); put("lantern_post", _mid(z) - s * 4.2, z - 3, _rng.randf() * 360, 1.0, 0.25); lamp(_mid(z) - s * 4.2, z - 3, 2.6, 2.4, 6.5)
	# Great trees that stand inside the map.
	for p in [["giant_c", -19, 23, 0.85, 2.3], ["giant_a", 21, 6, 0.80, 2.7], ["giant_c", -52, 14, 0.95, 2.4], ["giant_b", 50, -26, 0.80, 3.1], ["giant_c", 7, 14, 0.62, 1.7], ["giant_a", -18, 47, 0.85, 2.8], ["giant_c", 49, 17, 0.9, 2.3]]: put(p[0], p[1], p[2], _rng.randf() * 360, p[3], p[4] / p[3], 0.3)
	for q in PODS: ground.circle(q[0], q[1], 0.35)

func _dressing() -> void:
	var placed: Array[Vector2] = []; var tries := 0
	while placed.size() < 92 and tries < 5000:
		tries += 1; var a := _rng.randf() * TAU; var r := sqrt(_rng.randf()) * 60.0; var p := Vector2(cos(a) * r, sin(a) * r)
		if road(p.x, p.y) > 0.02 or paved(p.x, p.y) > 0.3 or ground.blocked(p, 1.9) or p.distance_to(Vector2(CRADLE.x, CRADLE.z)) < CLEAR + 1.5 or p.distance_to(Vector2(start.x, start.z)) < 6.0: continue
		var ok := true
		for q in placed: if q.distance_to(p) < 4.4: ok = false; break
		for q in PODS: if Vector2(q[0], q[1]).distance_to(p) < 3.2: ok = false; break
		if not ok: continue
		placed.append(p); var k := _rng.randf(); var y := _rng.randf() * 360.0
		if k < 0.30: put(["twisted_a", "twisted_b", "twisted_c"][_rng.randi() % 3], p.x, p.y, y, _rng.randf_range(0.8, 1.25), 0.6)
		elif k < 0.42: put("rock_a", p.x, p.y, y, _rng.randf_range(0.7, 1.4), 1.0, 0.2)
		elif k < 0.54: put("stump", p.x, p.y, y, _rng.randf_range(0.7, 1.1), 0.9)
		elif k < 0.68: put("log", p.x, p.y, y, _rng.randf_range(0.9, 1.3), Vector2(1.8, 0.5))
		elif k < 0.80: put("shroom_b", p.x, p.y, y, _rng.randf_range(0.5, 1.0), 0.6)
		elif k < 0.87: put("shroom_c", p.x, p.y, y, _rng.randf_range(0.6, 0.95), 0.7)
		else: put("roots_big", p.x, p.y, y, _rng.randf_range(0.45, 0.7), 1.6, 0.1)
		for i in 2: var b := _rng.randf() * TAU; var d := _rng.randf_range(1.6, 3.0); put("shroom_a" if i else "rock_b", p.x + cos(b) * d, p.y + sin(b) * d, y, _rng.randf_range(0.6, 1.2), 0.0, 0.05)

func _perimeter() -> void:
	for i in 26:
		var a := i * TAU / 26.0 + 0.05; var r := 66.0 + 4.5 * sin(i * 2.7); var x := cos(a) * r; var z := sin(a) * r
		if z > 50 and absf(x) < 9: continue
		put(["giant_a", "giant_b", "giant_c"][i % 3], x, z, _rng.randf() * 360, _rng.randf_range(0.85, 1.25), 0.0, 0.8)
	for i in 20: var a := i * TAU / 20.0 + 0.2; if sin(a) < 0.9: put("bank_a" if i % 2 else "bank_b", cos(a) * 76.0, sin(a) * 76.0, rad_to_deg(-a) + 90, _rng.randf_range(1.0, 1.4), 0.0, 1.0)
	for i in 34: var a := i * TAU / 34.0; if sin(a) < 0.95: put(["twisted_a", "twisted_c", "roots_big", "briar_a"][i % 4], cos(a) * 63.5, sin(a) * 63.5, _rng.randf() * 360, _rng.randf_range(1.0, 1.4), 0.0, 0.2)

func _undergrowth() -> void:
	var soft := func(x: float, z: float) -> float: return maxf(road(x, z), maxf(paved(x, z), clearing(x, z) * 0.93))
	_cover(17000, ["tuft_a", "tuft_b"], func(x: float, z: float) -> bool: return _rng.randf() > soft.call(x, z) and _n2.get_noise_2d(x * 0.8 + 40.0, z * 0.8) + _n.get_noise_2d(x * 3.0, z * 3.0) * 0.6 <= _rng.randf_range(-0.10, 0.35), Vector2(0.45, 0.95))
	_cover(2600, ["fern_a", "fern_b"], func(x: float, z: float) -> bool: return _rng.randf() > soft.call(x, z) * 1.1 and _n2.get_noise_2d(x + 9.0, z) > -0.10, Vector2(0.55, 1.05))
	_cover(900, ["flowers"], func(x: float, z: float) -> bool: return road(x, z) < 0.2 and _n2.get_noise_2d(x - 70.0, z) > 0.12, Vector2(0.6, 0.95))

func _light() -> void:
	sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-41, 146, 0); sun.light_color = Color("#ffe0a2"); sun.light_energy = 2.0; sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 62.0; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.shadow_bias = 0.05; sun.shadow_normal_bias = 1.4; sun.light_volumetric_fog_energy = 1.25; sun.light_angular_distance = 0.6; add_child(sun)
	var e := Environment.new(); var sky := Sky.new(); var sm := Assets.shader_mat("res://shaders/environment/sky.gdshader", {"moon": 0.0, "zenith": Color("#24443f"), "horizon": Color("#5d6e50"), "ember": Color("#a87f3c"), "energy": 0.8, "cloud_lo": Color("#2c4038"), "cloud_hi": Color("#c9b878")}); sky.sky_material = sm; sky.radiance_size = Sky.RADIANCE_SIZE_128; sky.process_mode = Sky.PROCESS_MODE_QUALITY
	e.background_mode = Environment.BG_SKY; e.sky = sky; e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("#6f9486"); e.ambient_light_energy = 0.66; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_ACES; e.tonemap_exposure = 1.10; e.tonemap_white = 5.0; e.ssao_enabled = true; e.ssao_radius = 1.4; e.ssao_intensity = 2.4
	e.glow_enabled = true; e.glow_normalized = false; e.glow_intensity = 0.42; e.glow_strength = 1.0; e.glow_bloom = 0.02; e.glow_hdr_threshold = 1.15; e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	for i in 7: e.set_glow_level(i, [0.0, 0.7, 0.9, 0.7, 0.4, 0.0, 0.0][i])
	e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("#2a4a42"); e.fog_light_energy = 1.0; e.fog_depth_begin = 24.0; e.fog_depth_end = 120.0; e.fog_depth_curve = 1.0; e.fog_density = 0.94; e.fog_sky_affect = 0.35; e.fog_sun_scatter = 0.12
	e.volumetric_fog_enabled = true; e.volumetric_fog_density = 0.0075; e.volumetric_fog_albedo = Color("#a0c0ae"); e.volumetric_fog_length = 72.0; e.volumetric_fog_ambient_inject = 0.22; e.volumetric_fog_anisotropy = 0.45
	env = WorldEnvironment.new(); env.environment = e; add_child(env); apply_settings(); Settings.changed.connect(apply_settings)
	for p in [[0, -30, 40, 0.028], [-38, -34, 24, 0.07], [30, 34, 30, 0.06], [-30, 30, 30, 0.06], [40, -6, 22, 0.05]]:
		var f := FogVolume.new(); f.size = Vector3(p[2], 4.0, p[2]); f.position = Vector3(p[0], ground.height(p[0], p[1]) + 0.5, p[1]); f.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID
		var m := FogMaterial.new(); m.density = p[3]; m.albedo = Color("#9fc0a4"); m.height_falloff = 1.0; m.edge_fade = 0.7; f.material = m; add_child(f)

## The roof of leaves is felt, not seen: blots that only cast shadow, and shafts where they leave a gap.
func _canopy() -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 9: for a: float in [i * TAU / 9.0, (i + 1) * TAU / 9.0, -1.0]: var r := 0.0 if a < 0.0 else 0.72 + 0.28 * sin(roundf(a * 9.0 / TAU) * 2.4); st.add_vertex(Vector3(cos(a) * r, 0, sin(a) * r))
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = st.commit(); mm.instance_count = 170
	for i in 170: var a := _rng.randf() * TAU; var r := sqrt(_rng.randf()) * 78.0; mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3(1, 1, _rng.randf_range(0.5, 1.0)) * _rng.randf_range(2.0, 4.6)), Vector3(cos(a) * r, _rng.randf_range(19, 25), sin(a) * r)))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; var mt := StandardMaterial3D.new(); mt.cull_mode = BaseMaterial3D.CULL_DISABLED; mi.material_override = mt; add_child(mi)
	var ax := sun.basis.z; var q := QuadMesh.new(); q.size = Vector2.ONE; var sh := MultiMesh.new(); sh.transform_format = MultiMesh.TRANSFORM_3D; sh.mesh = q; var P := [[0, -30, 9.0], [-7, -36, 5.0], [8, -24, 6.0], [-36, -3, 7.0], [40, -6, 6.0], [-38, -34, 6.0], [32, 32, 7.0], [0, 24, 5.0], [2, 44, 5.0], [-10, 8, 6.0], [14, 16, 5.0], [-28, 22, 6.0], [24, -10, 5.0], [-20, -8, 5.0], [47, 28, 6.0], [-46, 38, 6.0], [12, -2, 4.5], [22, 48, 6.0]]
	sh.instance_count = P.size()
	for i in P.size(): var x := ax.cross(Vector3.UP).normalized(); sh.set_instance_transform(i, Transform3D(Basis(x * P[i][2], ax * 30.0, x.cross(ax)), Vector3(P[i][0], ground.height(P[i][0], P[i][1]), P[i][1]) + ax * 13.0))
	var si := MultiMeshInstance3D.new(); si.multimesh = sh; si.material_override = Assets.shader_mat("res://shaders/environment/shaft.gdshader"); si.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; si.custom_aabb = AABB(Vector3(-90, -20, -90), Vector3(180, 80, 180)); add_child(si)

# ---------------------------------------------------------------- the forest fights
func _growth(n: String, piece: String, cap: int, tall: float) -> void:
	var l := FxLayer.make(Assets.mesh_of(kit + piece + ".glb"), Assets.bind(Assets.shader_mat("res://shaders/environment/growth.gdshader", {"tall": tall})), cap); l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; fx.drop_layer(n); fx._add(n, l)

func begin(g: Node) -> void:
	game = g; fx = g.fx; _growth("briar", "briar_a", 300, 1.4); _growth("briar2", "briar_b", 260, 1.5); _growth("root", "root_spike", 220, 3.0); _growth("rose", "rose", 24, 0.8)
	var pm := Assets.mesh_of(kit + "pod.glb")
	for q in PODS:
		var m := MeshInstance3D.new(); m.mesh = pm; m.material_override = Assets.prop(0.0); m.position = Vector3(q[0], ground.height(q[0], q[1]) - 0.05, q[1]); m.rotation.y = q[0] * 1.7; add_child(m)
		var l := OmniLight3D.new(); l.light_color = Color("#8ff0c8"); l.omni_range = 5.5; l.position = Vector3(0, 1.4, 0); l.distance_fade_enabled = true; l.distance_fade_begin = 34.0; l.light_volumetric_fog_energy = 1.6; m.add_child(l); pods.append({"p": m.position, "k": 1.0, "n": m, "l": l})
	ring = MultiMesh.new(); ring.transform_format = MultiMesh.TRANSFORM_3D; ring.mesh = Assets.mesh_of(kit + "briar_wall.glb"); ring.instance_count = 15; ring.visible_instance_count = 0
	var ri := MultiMeshInstance3D.new(); ri.multimesh = ring; ri.material_override = Assets.prop(0.0); ri.custom_aabb = AABB(Vector3(-90, -20, -90), Vector3(180, 60, 180)); add_child(ri)

## A patch of briar: red ground for `lead` seconds, then thorns for `life`.
func briar(p: Vector3, r: float, lead := 1.1, life := 14.0) -> void:
	p = game.ground_at(p); if ground.blocked(Vector2(p.x, p.z), 0.2): return
	fx.tele_circle(p, r, lead); var ids := []; var n := maxi(3, roundi(r * r * 1.15))
	for i in n:
		var a := i * 2.399 + p.x; var d := r * 0.86 * sqrt((i + 0.35) / float(n)); var q: Vector3 = game.ground_at(p + Vector3(cos(a), 0, sin(a)) * d); var L := "briar" if i % 2 else "briar2"; var s := randf_range(0.62, 0.92)
		var xf := Transform3D(Basis(Vector3.UP, randf() * TAU).scaled(Vector3(s, s * randf_range(0.7, 1.05), s)), q); var c := Color(fx.now + lead + randf() * 0.12, life, randf(), 3.4); ids.append([L, fx.L[L].put(xf, Color.WHITE, c), c.r])
	briars.append({"p": p, "r": r, "t": -lead, "life": life, "ids": ids, "up": false})

## Tear out every patch that touches the disc.
func burn(p: Vector3, r: float, fire := true) -> int:
	var n := 0
	for b in briars:
		if b.life > b.t + 0.6 and b.t > 0.0 and Vector2(b.p.x - p.x, b.p.z - p.z).length() < r + b.r * 0.6: _wither(b, fire); n += 1
	return n
func _wither(b: Dictionary, fire: bool) -> void:
	for i in b.ids:
		var m: MultiMesh = fx.L[i[0]].multimesh; var c := m.get_instance_custom_data(i[1])
		if absf(c.r - i[2]) < 0.01: c.g = fx.now - c.r + 0.65; m.set_instance_custom_data(i[1], c)
	b.life = b.t + 0.05; fx.play("im_fire" if fire else "de_wood", b.p + Vector3.UP * 0.5, 1.6 if fire else 0.9, "fire" if fire else "smoke"); Sfx.at("fire_boom" if fire else "thorn_burst", b.p, 1.4, -8)
func clear_briars() -> void: for b in briars: if b.t < b.life - 0.7: _wither(b, false)

## Roots that come up under a marked circle.
func roots(p: Vector3, r: float, lead: float, dmg: float, scale_ := 1.0) -> void:
	p = game.ground_at(p); fx.tele_circle(p, r, lead)
	game.later(lead, func() -> void:
		for i in maxi(3, roundi(r * r * 0.8)): var a := i * 2.399; var d := r * 0.75 * sqrt(i / maxf(3.0, r * r * 0.8)); spike(p + Vector3(cos(a), 0, sin(a)) * d, randf_range(0.6, 0.85) * scale_ * (1.25 if i == 0 else 1.0), 1.0, Vector3(cos(a), 0, sin(a)) * 0.35)
		fx.play("erupt", p, r * 0.5, "hostile"); Sfx.at("root_rumble", p, randf_range(0.9, 1.15)); if Vector2(game.player.pos.x - p.x, game.player.pos.z - p.z).length() < r + 0.1: game.player.hurt(dmg, p))
func spike(p: Vector3, s: float, life := 1.0, lean := Vector3.ZERO, delay := 0.0) -> void:
	p = game.ground_at(p); fx.L.root.put(Transform3D(Basis.from_euler(Vector3(lean.z, 0, -lean.x)) * Basis(Vector3.UP, randf() * TAU) * Basis.from_scale(Vector3(s, s, s)), p), Color.WHITE, Color(fx.now + delay, life, randf(), 7.0))

## The clearing closes. radius 0 opens it again.
func arena(r: float) -> void:
	if r <= 0.0: ring_on = false; ground.centre = Vector2.ZERO; ground.bound = 62.0; Sfx.play("root_rumble", 0.6)
	else:
		if not ring_on: ring_r = r; closing = 0.0
		ring_on = true; ring_to = r; ground.centre = Vector2(CRADLE.x, CRADLE.z); Sfx.play("root_rumble", 0.7, 2); game.rig.shake(0.5)

func _pattern(t: float) -> void:
	var pp: Vector3 = game.player.pos; var k: float = game.prog(); var q := randf(); var a := randf() * TAU; var f := Vector3(cos(a), 0, sin(a)); var life := 13.0 + 3.0 * k
	if q < 0.45 or k < 0.167:       # a thicket around where you are going
		var c: Vector3 = pp + game.player.vel * 0.7
		for i in 4 + int(k * 5.0): var b := i * 2.399 + a; briar(c + Vector3(cos(b), 0, sin(b)) * (2.0 + 1.7 * sqrt(i * 2.0)), randf_range(1.2, 1.9), 1.2 + i * 0.07, life)
	elif q < 0.75:                    # a hedge across your path, one gap
		var s := f.cross(Vector3.UP); var gap := randi_range(-2, 2)
		for i in range(-5, 6): if absi(i - gap) > 0: briar(pp + f * 6.5 + s * i * 2.5 + f * sin(i * 1.3) * 0.8, 1.35, 1.0 + absi(i) * 0.08, life)
	else:                             # a ring with two ways out
		for i in 14: if i % 7 > 1: var b := i * TAU / 14.0 + a; briar(pp + Vector3(cos(b), 0, sin(b)) * 7.0, 1.35, 1.5, life * 0.75)
	Sfx.play("root_rumble", 1.2, -8)

func resume(t: float) -> void: next = maxf(next, t + 12.0)
func tick(g: Node, dt: float) -> void:
	var pl: Player = g.player; var pp := pl.pos; var t: float = g.st.time; bite -= dt; pl.slow = 1.0
	if not g.boss_on and not pl.dead and t > next: next = t + lerpf(19.0, 8.0, float(g.prog())) * randf_range(0.85, 1.15); _pattern(t)
	var keep: Array[Dictionary] = []
	for b in briars:
		b.t += dt
		if b.t > 0.0 and not b.up: b.up = true; Sfx.at("thorn_burst", b.p, randf_range(0.9, 1.2), -4)
		if b.t > 0.05 and b.t < b.life - 0.5 and Vector2(pp.x - b.p.x, pp.z - b.p.z).length() < b.r + 0.15:
			if pl.dodge_t > 0.0: _wither(b, false)
			elif pl.lifted(): pass
			else: pl.slow = 0.55; if bite <= 0.0: bite = 0.6; pl.hurt(9.0 * g.enemies.dmg_scale, b.p)
		if b.t < b.life + 0.8: keep.append(b)
	briars = keep
	for p in pods:
		var was: float = p.k; p.k = minf(1.0, p.k + dt / 26.0); var s := smoothstep(0.0, 1.0, p.k); p.n.scale = Vector3.ONE * (0.18 + 0.82 * s) * (1.0 + 0.03 * sin(t * 2.0 + p.p.x)); p.l.light_energy = 2.6 * s * s
		if was < 1.0 and p.k >= 1.0: Sfx.at("spore_pop", p.p, 1.6, -10)
		if p.k >= 1.0 and not pl.dead and Vector2(pp.x - p.p.x, pp.z - p.p.z).length() < 1.75: p.k = 0.0; _pop(p.p)
	var kc: Array[Dictionary] = []
	for c in clouds:
		c.t -= dt; c.k -= dt
		if c.k <= 0.0:
			c.k = 0.3; for i in 3: fx.play("im_poison", c.p + Vector3(randf_range(-1, 1), 0.15, randf_range(-1, 1)) * POD_R * 0.75, 2.2, "poison")
			for e: Enemies.E in g.enemies.around(c.p, POD_R): if not e.boss: g.weapons.raw(e, e.maxhp * (0.02 if e.elite else 0.05 if e.heavy else 0.14), "poison")
		if c.t > 0.0: kc.append(c)
	clouds = kc
	if ring_on: closing = minf(1.0, closing + dt * 0.7); ring_r = move_toward(ring_r, ring_to, dt * 1.3); ground.bound = ring_r - 0.9
	elif closing > 0.0: closing = maxf(0.0, closing - dt * 0.6)
	var n := 15 if closing > 0.0 else 0; ring.visible_instance_count = n
	for i in n:
		var a := i * TAU / 15.0 + 0.1; var x := CRADLE.x + cos(a) * ring_r; var z := CRADLE.z + sin(a) * ring_r; var s := 0.92 * ring_r / 22.0
		ring.set_instance_transform(i, Transform3D(Basis(Vector3.UP, -a + PI / 2) * Basis.from_scale(Vector3(s, lerpf(0.05, 1.0, smoothstep(0.0, 1.0, closing)), 1.0)), Vector3(x, ground.height(x, z) - 2.5 * (1.0 - closing), z)))
	if ring_on and closing >= 1.0 and bite <= 0.0 and Vector2(pp.x - CRADLE.x, pp.z - CRADLE.z).length() > ground.bound - 0.12: bite = 0.6; pl.hurt(8.0 * g.enemies.dmg_scale, Vector3(pp.x * 2.0, pp.y, pp.z * 2.0 - CRADLE.z))

func _pop(p: Vector3) -> void:
	clouds.append({"p": p, "t": 2.6, "k": 0.0}); fx.play("ex_poison", p + Vector3.UP * 0.6, 3.0, "poison"); fx.decal(p, Vector2.ONE * POD_R * 2.0, 0, 0, "poison", 0.9, 1.2); fx.decal(p, Vector2.ONE * POD_R * 2.0, 0, 5, "poison", 2.7, 0.9, 0.7)
	fx.shock(p + Vector3.UP, 0.02); fx.light(p + Vector3.UP * 1.5, Color("#8ff0c8"), 8.0, 11.0, 1.2); game.rig.shake(0.22); Sfx.at("spore_pop", p, 0.9, 3)
