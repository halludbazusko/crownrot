class_name AshenWasteland extends MapBase
## Map 3. The kilns were never put out. Its rules: molten metal burns, the seams between the plates open with the tide and burn
## everyone standing in them, stones fall off the hill, and a cold bell quenches whatever is near it when you touch it.
const CALDERA := Vector3(0, 0, -26); const ARENA := 19.0; const LAKE_Y := -1.0; const MAP_PX := 512; const SPAN := 184.0; const OPEN := 0.55; const WET := 0.45
const BELLS := [[-8, 15], [21, 24], [-30, -8], [45, 6], [-20, 42], [30, -14], [-9.5, -21], [9.5, -21], [0, -35.5]]; const BELL_R := 6.5
var seams: Image; var bytes := PackedByteArray(); var pools: Array[Dictionary] = []; var stones: Array[Dictionary] = []; var bells: Array[Dictionary] = []; var chill: Array[Dictionary] = []; var fx: Vfx; var game: Node; var smokes: Array[Vector3] = []
var tide := 0.0; var tide_state := 0; var tide_next := 15.0; var fall_next := 24.0; var bite := 0.0; var sear := 0.0; var warn_len := 2.1; var surge_len := 3.0; var heat := 0.0; var smoke_t := 0.0
var ground_mat: ShaderMaterial; var lake_mat: ShaderMaterial; var tide_mat: ShaderMaterial; var stone_mm: MultiMesh; var ring: MultiMesh; var ring_r := 0.0; var ring_to := 0.0; var ring_on := false; var closing := 1.0; var dead_lake := 0.0; var cooling := false

func build() -> void:
	kit = "res://assets/environments/ashen_wasteland/"; big_pieces = ["cone", "crag_a", "crag_b", "great_bell", "ladle", "ribs", "chimney"]; flat = ["rock_b", "clinker"]
	start = Vector3(0, 0, 40); boss_at = CALDERA + Vector3(0, 0, -23.0); ambient = [4, 5]; sounds = [["amb_ash", -14.0], ["amb_fire", -20.0]]; rim = Color("#ffc890"); rim_k = 0.9; glow_k = 0.38
	grade = {"shadow_tint": Vector3(0.98, 0.95, 1.12), "light_tint": Vector3(1.03, 1.00, 0.95), "vig": 0.55}
	_rng.seed = 317; _n.seed = 24; _n.frequency = 0.022; _n.fractal_octaves = 3; _n2.seed = 29; _n2.frequency = 0.05
	seams = (load("res://assets/textures/wasteland_map.png") as Texture2D).get_image(); seams.convert(Image.FORMAT_RGB8); bytes = seams.get_data()
	_heights(); _terrain(); _lake(); _landmarks(); _dressing(); _perimeter(); _flush(); _litter(); _light()

# ---------------------------------------------------------------- reading the ground
func _px(x: float, z: float, ch: int) -> float:
	var i := clampi(int((x / SPAN + 0.5) * MAP_PX), 0, MAP_PX - 1); var j := clampi(int((z / SPAN + 0.5) * MAP_PX), 0, MAP_PX - 1); return bytes[(j * MAP_PX + i) * 3 + ch] / 255.0
func seam(x: float, z: float) -> float: return _px(x, z, 0)
func metal(x: float, z: float) -> float: return _px(x, z, 1)
func lake(x: float, z: float) -> float:
	var e := 1.0 - (x * x / (46.0 * 46.0) + (z + 58.0) * (z + 58.0) / (22.5 * 22.5)); return minf(e * 12.0, Vector2(x - CALDERA.x, z - CALDERA.z).length() - ARENA - 0.4)      # > 0 is lake, roughly in metres
func _mid(z: float) -> float: return 2.6 * sin(z * 0.075 + 0.9) - 1.4
func road(x: float, z: float) -> float: return smoothstep(3.6, 2.0, absf(x - _mid(z)) + _n2.get_noise_2d(x, z) * 2.4) * smoothstep(-6.0, 6.0, z) * smoothstep(70.0, 64.0, z)
func is_cold(p: Vector3) -> bool:
	for c in chill: if c.t > 0.4 and Vector2(p.x - c.p.x, p.z - c.p.z).length() < c.r: return true
	return false

func _heights() -> void:
	ground.h.resize(Ground.HN * Ground.HN)
	for j in Ground.HN:
		for i in Ground.HN:
			var x := i - Ground.HALF; var z := j - Ground.HALF; var r := Vector2(x, z).length(); var a := Vector2(x - CALDERA.x, z - CALDERA.z).length(); var m := maxf(road(x, z), smoothstep(ARENA + 7.0, ARENA - 3.0, a))
			var d := _n.get_noise_2d(x * 0.8, z * 1.5); var y := (d * 4.2 + 0.9 * absf(sin(x * 0.10 + z * 0.17 + d * 4.0)) * smoothstep(0.0, 0.4, d + 0.25)) * (1.0 - m * 0.85) + _n2.get_noise_2d(x, z) * 0.3 * (1.0 - m)
			y -= 0.45 * metal(x, z) + 0.12 * seam(x, z); var l := lake(x, z); y = lerpf(y, 0.0, smoothstep(-5.0, -0.5, l)); y -= 4.5 * smoothstep(-0.2, 2.4, l)
			y += 8.0 * smoothstep(63.0, 88.0, r) * smoothstep(2.0, -4.0, l); ground.h[j * Ground.HN + i] = y

func _terrain() -> void:
	ground_mat = _mesh_ground(func(x: float, z: float) -> Color:
		var p := road(x, z); var bas := _px(x, z, 2); var a := smoothstep(ARENA + 3.0, ARENA - 4.0, Vector2(x - CALDERA.x, z - CALDERA.z).length() + _n2.get_noise_2d(x, z) * 5.0); var k := _n2.get_noise_2d(x * 0.9 + 40.0, z * 0.9)
		bas = clampf(maxf(bas * 0.85, a * 0.9) - p, 0.0, 1.0); var cl := clampf(0.18 + k * 1.5 + smoothstep(-4.0, 0.0, lake(x, z)), 0.0, 1.0) * (1.0 - bas * 0.8) * (1.0 - p)
		return Color(p, bas, cl, clampf(1.0 - bas * 0.9 - cl * 0.6 - p * 0.5, 0.0, 1.0)), {"road": "burntbrick", "flag": "basalt", "mud": "clinker", "grass": "ashdrift"}, {"tint": Vector3(0.93, 0.97, 1.04)}, "ash_terrain")
	ground_mat.set_shader_parameter("seams", load("res://assets/textures/wasteland_map.png"))

func _lake() -> void:
	var pm := PlaneMesh.new(); pm.size = Vector2(108, 56); pm.subdivide_width = 40; pm.subdivide_depth = 24; var mi := MeshInstance3D.new(); mi.mesh = pm; lake_mat = Assets.shader_mat("res://shaders/environment/lava.gdshader"); mi.material_override = lake_mat; mi.position = Vector3(0, LAKE_Y, -62); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
	for i in 19: var a := deg_to_rad(-180.0 + i * 10.0); var x := cos(a) * (ARENA + 2.8); var z: float = CALDERA.z + sin(a) * (ARENA + 2.8); if lake(x * 1.06, CALDERA.z + (z - CALDERA.z) * 1.06) > -1.5: ground.circle(x, z, 2.7)      # the shore
	for i in range(-12, 13): for j in range(-6, 7): var x := i * 4.2; var z := -58.0 + j * 4.2; if lake(x, z) > 1.6: ground.circle(x, z, 3.0)
	for p in [[-24, -47, 9.0], [24, -47, 9.0], [0, -50, 12.0], [-10, -60, 8.0], [12, -62, 8.0]]: lamp(p[0], p[1], 3.0, 7.0, p[2] * 1.8, Color("#ff8a30"))

func lamp(x: float, z: float, y: float, e: float, rng: float, col := Color("#ff9a3c"), shadow := false) -> void:
	var l := OmniLight3D.new(); l.position = Vector3(x, maxf(ground.height(x, z), LAKE_Y) + y, z); l.light_color = col; l.light_energy = e; l.omni_range = rng; l.omni_attenuation = 1.2; l.shadow_enabled = shadow; l.light_volumetric_fog_energy = 1.4; l.distance_fade_enabled = true; l.distance_fade_begin = 46.0; add_child(l)

func _landmarks() -> void:
	# The Kilns, west: two rows with a street between them. Every door is open.
	for i in 4:
		for s in [-1, 1]:
			var x := -46.0 + i * 6.6; var z: float = 2.0 + s * 6.4 + _rng.randf_range(-0.4, 0.4); if i == 2 and s == 1: continue
			put("kiln", x, z, 0.0 if s < 0 else 180.0, _rng.randf_range(0.92, 1.08), 2.5); lamp(x, z - s * 3.4, 1.2, 3.2, 6.5)
	put("chimney", -51.5, 1.5, 20, 1.0, 2.0, 0.2); smokes.append(Vector3(-51.0, 13.0, 1.5)); put("chimney", -30.5, 15.2, 140, 0.8, 1.7, 0.2); smokes.append(Vector3(-30.3, 10.4, 15.2)); put("cart", -39, 1.2, 14, 1.0, Vector2(1.4, 1.0)); put("cart", -29.5, 0.2, 200, 1.0, Vector2(1.4, 1.0))
	for p in [[-43, 2.6], [-34.5, 3.6], [-47, 0.0], [-26, -3.4]]: put("urns", p[0], p[1], _rng.randf() * 360, 1.2, 0.9)
	# The Great Ladle, east, still pouring.
	put("ladle", 39, -4, -58, 1.0, 3.6); lamp(34.5, -0.6, 2.4, 2.6, 11.0, Color("#ff9a38"), true)
	for i in 3: put("runner", 48.5 - i * 8.0 * 0.94, -15.0 + i * 8.0 * 0.34, -20, 1.0, 0.0); var bx := 48.5 - i * 7.52; var bz := -15.0 + i * 2.72; for s in [-1, 1]: ground.circle(bx + s * 2.6 * 0.94, bz - s * 2.6 * -0.34 * -1.0, 0.95)
	put("slag_a", 46, 2.5, 30, 1.6, 2.2); put("slag_b", 30, -9, 80, 1.3, 1.9)
	# The First Casting: the road runs in at the lip and out through the crack.
	var gb := Vector2(_mid(24.0), 24.0); put("great_bell", gb.x, gb.y, 0, 1.0)
	for i in 36: var a := i * TAU / 36.0; if absf(cos(a)) > 0.40: ground.circle(gb.x + cos(a) * 4.5, gb.y + sin(a) * 4.5, 0.42)
	lamp(gb.x, gb.y, 2.4, 3.0, 7.0, Color("#ffc070"))
	# The Field of Stakes, south-west.
	for i in 17: var a := i * 2.399; var d := 2.8 * sqrt(float(i)) + 1.0; var x := -34 + cos(a) * d; var z := 38 + sin(a) * d * 0.8; if metal(x, z) < 0.1 and Vector2(x, z).length() < 60: put(["stake_a", "stake_b", "stake_c"][i % 3], x, z, _rng.randf() * 360, _rng.randf_range(0.9, 1.2), 0.35)
	# The Long Bones, south-east.
	put("ribs", 33, 38, -52, 1.15); for i in 9: var t := (-7.0 + 1.7 * i) * 1.15; var ca := cos(deg_to_rad(-52)); var sa := sin(deg_to_rad(-52)); for m in [-1, 1]: var w: float = (1.0 + 2.1 * sin((i + 1.2) / 10.4 * PI)) * 1.02 * 1.15 * m; ground.circle(33 + w * ca + -t * sa * -1.0 * -1.0, 38 - w * sa - t * ca, 0.32)
	# road lamps
	for i in 6: var z := 60.0 - i * 9.5; var s := 1.0 if i % 2 else -1.0; if absf(z - 24.0) > 6.5: put("lamp", _mid(z) + s * 3.6, z, _rng.randf() * 360, 1.0, 0.25); lamp(_mid(z) + s * 3.6, z, 2.3, 2.6, 7.0); fires.append({"p": Vector3(_mid(z) + s * 3.6, ground.height(_mid(z) + s * 3.6, z) + 2.1, z), "s": 0.55})
	# spires that stand inside the map
	for p in [["spire_c", -13, 30, 0.95, 2.4], ["spire_a", 14, 15, 1.0, 1.8], ["spire_c", 50, 24, 1.1, 2.8], ["spire_a", -48, 17, 1.2, 2.1], ["spire_b", 21, 47, 1.2, 1.6], ["spire_a", -37, -18, 1.0, 1.8], ["spire_c", 41, -30, 1.0, 2.6], ["spire_b", -17, 3, 1.0, 1.4], ["spire_a", 24, 3, 0.8, 1.5]]: put(p[0], p[1], p[2], _rng.randf() * 360, p[3], p[4])
	for q in BELLS: put("gallows", q[0], q[1], 0, 1.0); for s in [-1, 1]: ground.circle(q[0] + s * 1.42, q[1], 0.36)

func _dressing() -> void:
	var placed: Array[Vector2] = []; var tries := 0
	while placed.size() < 96 and tries < 6000:
		tries += 1; var a := _rng.randf() * TAU; var r := sqrt(_rng.randf()) * 60.0; var p := Vector2(cos(a) * r, sin(a) * r)
		if road(p.x, p.y) > 0.02 or metal(p.x, p.y) > 0.02 or lake(p.x, p.y) > -2.5 or ground.blocked(p, 1.9) or p.distance_to(Vector2(CALDERA.x, CALDERA.z)) < ARENA + 1.0 or p.distance_to(Vector2(start.x, start.z)) < 7.0 or p.distance_to(Vector2(33, 38)) < 9.0: continue
		var ok := seam(p.x, p.y) < 0.15
		for q in placed: if q.distance_to(p) < 4.6: ok = false; break
		for q in BELLS: if Vector2(q[0], q[1]).distance_to(p) < 3.8: ok = false; break
		if not ok: continue
		placed.append(p); var k := _rng.randf(); var y := _rng.randf() * 360.0
		if k < 0.20: put("obsidian_a", p.x, p.y, y, _rng.randf_range(0.7, 1.15), 0.85)
		elif k < 0.36: put("obsidian_b", p.x, p.y, y, _rng.randf_range(0.8, 1.3), 0.8)
		elif k < 0.50: put("rock_a", p.x, p.y, y, _rng.randf_range(0.6, 1.2), 1.0, 0.2)
		elif k < 0.62: put("stump_col", p.x, p.y, y, _rng.randf_range(0.7, 1.2), 1.4)
		elif k < 0.72: put("slag_a" if _rng.randf() < 0.5 else "slag_b", p.x, p.y, y, _rng.randf_range(0.6, 1.0), 1.5, 0.1)
		elif k < 0.82: put(["stake_a", "stake_b", "stake_c"][_rng.randi() % 3], p.x, p.y, y, _rng.randf_range(0.8, 1.1), 0.35)
		elif k < 0.92: put("urns", p.x, p.y, y, _rng.randf_range(0.9, 1.3), 0.7)
		else: put("spire_b", p.x, p.y, y, _rng.randf_range(0.6, 0.9), 1.4)
		for i in 2: var b := _rng.randf() * TAU; var d := _rng.randf_range(1.6, 3.0); put("rock_b", p.x + cos(b) * d, p.y + sin(b) * d, y, _rng.randf_range(0.4, 0.9), 0.0, 0.1)

func _perimeter() -> void:
	for i in 30:
		var a := i * TAU / 30.0; var x := cos(a) * 66.5; var z := sin(a) * 66.5
		if (z > 50 and absf(x) < 8) or lake(x, z) > -7.0: continue
		put("crag_a" if i % 2 else "crag_b", x, z, rad_to_deg(-a) + 90, _rng.randf_range(0.85, 1.15), 0.0, 0.3)
	for i in 22: var a := i * TAU / 22.0 + 0.1; if (absf(cos(a)) > 0.14 or sin(a) < 0) and lake(cos(a) * 72, sin(a) * 72) < -3.0: put(["spire_c", "spire_a"][i % 2], cos(a) * 73.0, sin(a) * 73.0, _rng.randf() * 360, _rng.randf_range(1.3, 2.0), 0.0, 0.5)
	for p in [[-34, -92, 1.0], [40, -98, 1.25], [4, -122, 1.7], [-88, -50, 1.1], [92, -34, 1.0], [-98, 20, 0.9], [100, 34, 1.1], [-58, 88, 0.9], [66, 84, 1.0]]: put("cone", p[0], p[1], _rng.randf() * 360, p[2], 0.0, 2.0); smokes.append(Vector3(p[0], 18.0 * p[2], p[1]))

func _litter() -> void:
	var free := func(x: float, z: float) -> bool: return lake(x, z) < -1.0 and metal(x, z) < 0.05 and seam(x, z) < 0.3
	_cover(2600, ["stubble_a", "stubble_b"], func(x: float, z: float) -> bool: return free.call(x, z) and road(x, z) < 0.2 and _n2.get_noise_2d(x + 9.0, z) > 0.02 and Vector2(x - CALDERA.x, z - CALDERA.z).length() > ARENA, Vector2(0.5, 1.0))
	_cover(2400, ["clinker"], func(x: float, z: float) -> bool: return free.call(x, z) and _n2.get_noise_2d(x - 30.0, z) > -0.05, Vector2(0.5, 1.2))

func _light() -> void:
	sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, 152, 0); sun.light_color = Color("#ffe9d2"); sun.light_energy = 1.7; sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 66.0; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.shadow_bias = 0.05; sun.shadow_normal_bias = 1.4; sun.light_volumetric_fog_energy = 0.8; sun.light_angular_distance = 1.2; add_child(sun)
	var e := Environment.new(); var sky := Sky.new(); var sm := Assets.shader_mat("res://shaders/environment/sky.gdshader", {"moon": 0.0, "coin": 1.0, "moon_dir": Vector3(-0.28, 0.40, -0.86), "zenith": Color("#4a4052"), "horizon": Color("#a5806a"), "ember": Color("#d8743c"), "energy": 0.85, "cloud_lo": Color("#3c343f"), "cloud_hi": Color("#c09a80")}); sky.sky_material = sm; sky.radiance_size = Sky.RADIANCE_SIZE_128; sky.process_mode = Sky.PROCESS_MODE_QUALITY
	e.background_mode = Environment.BG_SKY; e.sky = sky; e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("#8d80a6"); e.ambient_light_energy = 0.95; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_ACES; e.tonemap_exposure = 1.0; e.tonemap_white = 5.5; e.ssao_enabled = true; e.ssao_radius = 1.4; e.ssao_intensity = 2.2
	e.glow_enabled = true; e.glow_normalized = false; e.glow_intensity = 0.30; e.glow_strength = 1.0; e.glow_bloom = 0.0; e.glow_hdr_threshold = 1.5; e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	for i in 7: e.set_glow_level(i, [0.0, 0.7, 0.9, 0.7, 0.4, 0.0, 0.0][i])
	e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("#87777a"); e.fog_light_energy = 1.0; e.fog_depth_begin = 36.0; e.fog_depth_end = 175.0; e.fog_depth_curve = 1.0; e.fog_density = 0.86; e.fog_sky_affect = 0.30; e.fog_sun_scatter = 0.10
	e.volumetric_fog_enabled = true; e.volumetric_fog_density = 0.006; e.volumetric_fog_albedo = Color("#c0a898"); e.volumetric_fog_length = 72.0; e.volumetric_fog_ambient_inject = 0.20; e.volumetric_fog_anisotropy = 0.4
	env = WorldEnvironment.new(); env.environment = e; add_child(env); apply_settings(); Settings.changed.connect(apply_settings)

# ---------------------------------------------------------------- the wasteland fights
func begin(g: Node) -> void:
	game = g; fx = g.fx; var gl := FxLayer.make(Assets.mesh_of(kit + "jag.glb"), Assets.bind(Assets.shader_mat("res://shaders/environment/growth.gdshader", {"tall": 2.6, "heat": Color(1.0, 0.22, 0.03)})), 200); gl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; fx.drop_layer("jag"); fx._add("jag", gl)
	fx.drop_layer("pool"); fx._add("pool", FxLayer.make(BoxMesh.new(), Assets.shader_mat("res://shaders/vfx/pool.gdshader"), 90, -15))
	stone_mm = MultiMesh.new(); stone_mm.transform_format = MultiMesh.TRANSFORM_3D; stone_mm.mesh = Assets.mesh_of(kit + "bomb.glb"); stone_mm.instance_count = 96; stone_mm.visible_instance_count = 0; var si := MultiMeshInstance3D.new(); si.multimesh = stone_mm; si.material_override = Assets.prop(0.0); si.custom_aabb = AABB(Vector3(-90, -20, -90), Vector3(180, 90, 180)); add_child(si)
	var pts: Array[Vector3] = []; for j in range(0, MAP_PX, 3): for i in range(0, MAP_PX, 3): var x := (i + 0.5 + float((j * 7) % 3 - 1)) / MAP_PX * SPAN - SPAN * 0.5; var z := (j + 0.5) / MAP_PX * SPAN - SPAN * 0.5; if seam(x, z) > 0.70: pts.append(Vector3(x, ground.height(x, z) - 0.1, z))
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var q := QuadMesh.new(); q.size = Vector2.ONE; mm.mesh = q; mm.instance_count = pts.size(); tide_mat = Assets.shader_mat("res://shaders/vfx/tide.gdshader")
	for i in pts.size(): mm.set_instance_transform(i, Transform3D(Basis(), pts[i])); mm.set_instance_custom_data(i, Color(fposmod(i * 0.618, 1.0), 0, 0, 0))
	var ti := MultiMeshInstance3D.new(); ti.multimesh = mm; ti.material_override = tide_mat; ti.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; ti.custom_aabb = AABB(Vector3(-90, -20, -90), Vector3(180, 60, 180)); add_child(ti)
	var bm := Assets.mesh_of(kit + "bell_cold.glb")
	for p in BELLS:
		var m := MeshInstance3D.new(); m.mesh = bm; m.material_override = Assets.prop(0.0); m.position = Vector3(p[0], ground.height(p[0], p[1]) + 2.98, p[1]); add_child(m); var l := OmniLight3D.new(); l.light_color = Color("#8fd8f0"); l.omni_range = 5.5; l.position = Vector3(0, -1.6, 0.6); l.distance_fade_enabled = true; l.distance_fade_begin = 34.0; l.light_volumetric_fog_energy = 1.2; m.add_child(l)
		bells.append({"p": Vector3(p[0], ground.height(p[0], p[1]), p[1]), "k": 1.0, "n": m, "l": l, "sw": 0.0})
	ring = MultiMesh.new(); ring.transform_format = MultiMesh.TRANSFORM_3D; ring.mesh = Assets.mesh_of(kit + "shorewall.glb"); ring.instance_count = 18; ring.visible_instance_count = 0
	var ri := MultiMeshInstance3D.new(); ri.multimesh = ring; ri.material_override = Assets.prop(0.0); ri.custom_aabb = AABB(Vector3(-90, -20, -90), Vector3(180, 60, 180)); add_child(ri); _push_cold()

func _push_cold() -> void:
	var a := []; a.resize(8); a.fill(Vector4(0, 0, 0.01, 0))
	for i in mini(8, chill.size()): var c := chill[i]; a[i] = Vector4(c.p.x, c.p.z, c.r * smoothstep(0.0, 0.3, c.age), smoothstep(0.0, 0.8, c.t))
	for m: ShaderMaterial in [ground_mat, lake_mat, tide_mat, fx.L.pool.material_override]: m.set_shader_parameter("cold", a)

## Metal on the ground: burns whoever wades in it, except the things that were made of it.
func pool(p: Vector3, r: float, life := 7.0) -> void:
	p = game.ground_at(p); if pools.size() > 80 or lake(p.x, p.z) > 0.5: return
	fx.L.pool.put(Transform3D(Basis.from_scale(Vector3(r * 2.1, 3.0, r * 2.1)), p), Color.WHITE, Color(fx.now, life, randf(), 0)); pools.append({"p": p, "r": r, "t": 0.0, "life": life})
## Something hot and heavy on its way down. `from` INF: off the hill.
func lob(from: Vector3, to: Vector3, r: float, time: float, dmg: float, life := 5.0, size := 1.0, mark := true) -> void:
	to = game.ground_at(to); if mark: fx.tele_circle(to, r, time)
	if from == Vector3.INF: from = to + Vector3(randf_range(-9, 9), 34.0, -26.0)
	stones.append({"a": from, "b": to, "r": r, "T": time, "t": 0.0, "dmg": dmg, "life": life, "s": size, "rot": Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5).normalized(), "arc": from.y - to.y < 20.0, "tr": 0.0})
## The ground coming up under a mark.
func geyser(p: Vector3, r: float, lead: float, dmg: float, life := 0.0) -> void:
	p = game.ground_at(p); fx.tele_circle(p, r, lead)
	game.later(lead, func() -> void:
		fx.play("magma", p, r * 0.42, "fire"); fx.beam(p, r * 0.62, 5.5 + r, "fire", 0.65, true, 1.3); Sfx.at("magma", p, randf_range(0.9, 1.15)); for i in 4: var a := i * 1.7 + p.x; spike(p + Vector3(cos(a), 0, sin(a)) * r * 0.55, 0.5 + r * 0.12, 0.8, Vector3(cos(a), 0, sin(a)) * 0.3)
		if Vector2(game.player.pos.x - p.x, game.player.pos.z - p.z).length() < r + 0.1: game.player.hurt(dmg, p)
		if life > 0.0: pool(p, r * 0.8, life))
func roots(p: Vector3, r: float, lead: float, dmg: float, _s := 1.0) -> void: geyser(p, r, lead, dmg)
func spike(p: Vector3, s: float, life := 1.0, lean := Vector3.ZERO, delay := 0.0) -> void: p = game.ground_at(p); fx.L.jag.put(Transform3D(Basis.from_euler(Vector3(lean.z, 0, -lean.x)) * Basis(Vector3.UP, randf() * TAU) * Basis.from_scale(Vector3(s, s, s)), p), Color.WHITE, Color(fx.now + delay, life, randf(), 7.0))
func clear_briars() -> void:
	stones.clear(); tide_state = 0; tide = 0.0; tide_next = game.st.time + 1e6
	for p in pools: p.life = minf(p.life, p.t + 0.2)
	fx.L.pool.multimesh.instance_count = 0; fx.L.pool.multimesh.instance_count = fx.L.pool.cap; for i in fx.L.pool.cap: fx.L.pool.multimesh.set_instance_custom_data(i, Color(-99, 0.01, 0, 0))

## Open the seams now. The Colossus calls this itself.
func call_tide(lead := 2.1, hold := 3.0) -> void: if tide_state == 0: tide_state = 1; tide = 0.0; warn_len = lead; surge_len = hold; Sfx.play("tide_warn", 1.0, 0); game.rig.shake(0.22)

func arena(r: float) -> void:
	if r <= 0.0: ring_on = false; ground.centre = Vector2.ZERO; ground.bound = 62.0; Sfx.play("root_rumble", 0.6)
	else:
		if not ring_on: ring_r = r; closing = 0.0
		ring_on = true; ring_to = r; ground.centre = Vector2(CALDERA.x, CALDERA.z); Sfx.play("root_rumble", 0.7, 2); game.rig.shake(0.5)

func shun(pp: Vector3) -> Vector3:
	var f := Vector3.ZERO
	for i in 8:
		var a := i * TAU / 8.0; var d := Vector3(cos(a), 0, sin(a)); var q := pp + d * 1.5
		if metal(q.x, q.z) > WET - 0.1: f -= d * 0.9
		if tide_state > 0 and seam(q.x, q.z) > OPEN - 0.12: f -= d * 1.2
	for p in pools: var v: Vector3 = pp - p.p; v.y = 0; var l := v.length(); if p.t < p.life - 0.4 and l < p.r + 1.2: f += v.normalized() * 2.0
	if pour_t > 0.0:
		var best := Vector3.INF
		for b in bells: if b.k >= 1.0 and Vector2(b.p.x - CALDERA.x, b.p.z - CALDERA.z).length() < ring_to: var v: Vector3 = b.p - pp; if v.length() < best.length(): best = v
		for c in chill: var v: Vector3 = c.p - pp; if c.t > 1.0 and v.length() < 40.0: best = v if v.length() > c.r * 0.5 else Vector3.ZERO
		if best != Vector3.INF: f += best.limit_length(1.0) * 6.0
	return f
var pour_t := 0.0      # set by the Colossus: how long until the lake comes over the shore

func _fallout(t: float) -> void:
	var pp: Vector3 = game.player.pos; var k: float = game.prog(); var q := randf(); var a := randf() * TAU; var dmg: float = 24.0 * game.enemies.dmg_scale; var f := Vector3(cos(a), 0, sin(a)); var life := 5.0 + 3.0 * k
	if q < 0.4 or k < 0.15:            # a walk of stones that follows you
		for i in 4 + int(k * 6.0): game.later(i * 0.34, func() -> void: var P: Player = game.player; lob(Vector3.INF, P.pos + P.vel * (0.6 if i % 2 else 0.1) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)), 2.1, 1.25, dmg, life, 1.2))
	elif q < 0.7:                      # a carpet with gaps
		for i in range(-2, 3): for j in range(-2, 3): if (i + j) % 2 == 0: lob(Vector3.INF, pp + f * i * 4.4 + f.cross(Vector3.UP) * j * 4.4, 2.2, 1.5 + randf() * 0.35, dmg, life * 0.7, 1.2)
	else:                              # a ring that closes
		for r in 2: for i in 9 - r * 3: var b := i * TAU / (9 - r * 3) + a + r; game.later(r * 0.7, lob.bind(Vector3.INF, pp + Vector3(cos(b), 0, sin(b)) * (7.5 - r * 4.4), 2.0, 1.4, dmg, life * 0.8, 1.1))
	Sfx.play("hill_groan", 1.0, -6)

func resume(t: float) -> void: tide_next = maxf(tide_next, t + 9.0); fall_next = maxf(fall_next, t + 15.0)
func tick(g: Node, dt: float) -> void:
	var pl: Player = g.player; var pp := pl.pos; var t: float = g.st.time; bite -= dt; sear -= dt; pl.slow = 1.0; heat = move_toward(heat, 0.0, dt * 0.35); lake_mat.set_shader_parameter("heat", heat)
	if cooling: dead_lake = minf(1.0, dead_lake + dt * 0.16); lake_mat.set_shader_parameter("dead", dead_lake)
	if not g.boss_on and not pl.dead and pl.control:
		if t > tide_next and tide_state == 0: call_tide(); tide_next = t + lerpf(23.0, 12.5, float(g.prog())) * randf_range(0.9, 1.1)
		if t > fall_next: fall_next = t + lerpf(24.0, 10.0, float(g.prog())) * randf_range(0.85, 1.15); _fallout(t)
	_tide(g, pl, dt); _stones(g, dt); _bells(g, pl, dt)
	# standing in metal
	var burn_ := metal(pp.x, pp.z) > WET; var keep: Array[Dictionary] = []
	for p in pools:
		p.t += dt; if p.t < p.life: keep.append(p)
		if p.t > 0.25 and p.t < p.life - 0.7 and Vector2(pp.x - p.p.x, pp.z - p.p.z).length() < p.r * 0.86: burn_ = true
	pools = keep
	if burn_ and not pl.lifted() and not is_cold(pp): pl.slow = 0.6; if bite <= 0.0: bite = 0.6; fx.play("im_fire", pp + Vector3.UP * 0.3, 1.3, "hostile"); pl.hurt(10.0 * g.enemies.dmg_scale, pp - pl.vel)
	smoke_t -= dt
	if smoke_t <= 0.0: smoke_t = 0.35; var s: Vector3 = smokes.pick_random(); fx.L.smoke.put(Transform3D(Basis.from_scale(Vector3.ONE * (2.6 if s.y < 16 else 6.0)), s), Color(9 / 16.0, 0.9, 1.0, 0.7), Color(fx.now, 5.0, randf() * 40.0, 1.0))
	# the arena
	if ring_on: closing = minf(1.0, closing + dt * 0.6); ring_r = move_toward(ring_r, ring_to, dt * 1.2); ground.bound = ring_r - 0.9
	elif closing > 0.0: closing = maxf(0.0, closing - dt * 0.6)
	var c := 0
	if closing > 0.0:
		for i in 18:
			var a := i * TAU / 18.0 + 0.1; if sin(a) < -0.35: continue
			var x := CALDERA.x + cos(a) * ring_r; var z := CALDERA.z + sin(a) * ring_r; ring.set_instance_transform(c, Transform3D(Basis(Vector3.UP, -a + PI / 2) * Basis.from_scale(Vector3(ring_r / 20.0, lerpf(0.05, 1.0, smoothstep(0.0, 1.0, closing)), 1.0)), Vector3(x, ground.height(x, z) - 2.5 * (1.0 - closing), z))); c += 1
	ring.visible_instance_count = c

func _tide(g: Node, pl: Player, dt: float) -> void:
	var w := 0.0; var s := 0.0
	if tide_state > 0:
		tide += dt; w = smoothstep(0.0, 0.5, tide) if tide_state == 1 else 0.0; s = 0.0 if tide_state == 1 else smoothstep(0.0, 0.18, tide) * smoothstep(surge_len, surge_len - 0.6, tide)
		if tide_state == 1 and tide >= warn_len: tide_state = 2; tide = 0.0; sear = 0.0; Sfx.play("tide", 1.0, 0); g.rig.shake(0.55); fx.shock(pl.pos + Vector3.UP, 0.018); heat = 0.6
		elif tide_state == 2:
			if tide >= surge_len: tide_state = 0; tide = 0.0
			elif tide < surge_len - 0.5:
				if seam(pl.pos.x, pl.pos.z) > OPEN and not pl.invuln() and not pl.lifted() and not is_cold(pl.pos): pl.hurt(26.0 * g.enemies.dmg_scale, pl.pos - pl.vel - Vector3(0.01, 0, 0))
				if sear <= 0.0:
					sear = 0.25
					for e: Enemies.E in g.enemies.list:
						if e.hp > 0.0 and not e.boss and e.state != Enemies.RISE and seam(e.pos.x, e.pos.z) > OPEN - 0.10: g.weapons.raw(e, e.maxhp * (0.025 if e.elite else 0.05 if e.heavy else 0.22), "fire"); if randf() < 0.3: fx.play("im_fire", e.pos + Vector3.UP * 0.5, 1.2, "fire")
	ground_mat.set_shader_parameter("warn", w); ground_mat.set_shader_parameter("surge", s); tide_mat.set_shader_parameter("rise", s)

func _stones(g: Node, dt: float) -> void:
	var keep: Array[Dictionary] = []; var n := 0
	for s in stones:
		s.t += dt; var k: float = clampf(s.t / s.T, 0.0, 1.0); var p: Vector3 = (s.a as Vector3).lerp(s.b, k); if s.arc: p.y += 4.0 * k * (1.0 - k) * (3.5 + 0.22 * Vector2(s.a.x - s.b.x, s.a.z - s.b.z).length())
		if k >= 1.0:
			fx.play("ex_magma", s.b, s.r * 0.62, "fire"); Sfx.at("magma_hit", s.b, randf_range(0.85, 1.15) / sqrt(s.s)); g.rig.shake(0.10 * s.s); if Vector2(g.player.pos.x - s.b.x, g.player.pos.z - s.b.z).length() < s.r + 0.1: g.player.hurt(s.dmg, s.b)
			if s.life > 0.0: pool(s.b, s.r * 0.78, s.life)
			continue
		keep.append(s); s.tr -= dt
		if n < 96: stone_mm.set_instance_transform(n, Transform3D(Basis(s.rot, s.t * 7.0) * Basis.from_scale(Vector3.ONE * s.s), p)); n += 1
		if s.tr <= 0.0: s.tr = 0.045; fx.lick(p, 0.42 * s.s, 0.35)
	stones = keep; stone_mm.visible_instance_count = n

func _bells(g: Node, pl: Player, dt: float) -> void:
	for b in bells:
		var was: float = b.k; b.k = minf(1.0, b.k + dt / (20.0 if g.boss_on else 28.0)); b.sw = maxf(0.0, b.sw - dt * 0.32); b.n.rotation.x = sin(fx.now * 5.2) * 0.75 * b.sw * b.sw + 0.03 * sin(fx.now * 1.1 + b.p.x); var s := smoothstep(0.6, 1.0, b.k); b.l.light_energy = 3.0 * s * (0.8 + 0.2 * sin(fx.now * 2.0 + b.p.x))
		if was < 1.0 and b.k >= 1.0: Sfx.at("cold_bell", b.p, 1.8, -14)
		if b.k >= 1.0 and not pl.dead and Vector2(pl.pos.x - b.p.x, pl.pos.z - b.p.z).length() < 1.75: b.k = 0.0; b.sw = 1.0; _toll(b.p)
	var keep: Array[Dictionary] = []
	for c in chill: c.t -= dt; c.age += dt; if c.t > 0.0: keep.append(c)
	if not chill.is_empty(): chill = keep; _push_cold()

func _toll(p: Vector3) -> void:
	var g: Node = game; chill.append({"p": p, "r": BELL_R, "t": 6.0, "age": 0.0}); if chill.size() > 8: chill.pop_front()
	Sfx.at("cold_bell", p, 1.0, 5); g.rig.shake(0.35); fx.shock(p + Vector3.UP * 1.5, 0.04, 0.7); fx.light(p + Vector3.UP * 2, Color("#a8e4ff"), 9.0, 13.0, 1.4); fx.play("ex_ice", p + Vector3.UP * 0.6, 3.2, "ice"); fx.decal(p, Vector2.ONE * BELL_R * 2.1, 0, 0, "ice", 0.8, 1.4); fx.decal(p, Vector2.ONE * BELL_R * 2.0, 0, 4, "ice", 6.0, 0.8, 0.8)
	for i in 14: var a := i * TAU / 14.0; fx.play("im_ice", p + Vector3(cos(a), 0.12, sin(a)) * BELL_R * 0.85, 1.5, "ice")
	for e: Enemies.E in g.enemies.around(p, BELL_R + 1.0): if not e.boss: e.frozen = maxf(e.frozen, 1.4 if e.heavy or e.elite else 2.8); e.chill = 0.0; g.weapons.raw(e, e.maxhp * (0.02 if e.elite else 0.05 if e.heavy else 0.12), "ice")
	for q in pools: if Vector2(q.p.x - p.x, q.p.z - p.z).length() < BELL_R + q.r * 0.5: q.life = minf(q.life, q.t + 0.1)
	for s in g.shots.list: if s.hostile and Vector2(s.pos.x - p.x, s.pos.z - p.z).length() < BELL_R + 1.5: s.dead = true; fx.play("im_ice", s.pos, 0.7, "ice")
