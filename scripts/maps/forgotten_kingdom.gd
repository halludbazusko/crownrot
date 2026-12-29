class_name ForgottenKingdom extends MapBase
## Map 1. Landmarks are placed by hand and tell one story: the ninth bell fell, the king stayed, everyone else is buried here.
const THRONE := Vector3(0, 0, -46)

func build() -> void:
	kit = "res://assets/environments/forgotten_kingdom/"; big_pieces = ["cathedral", "tower", "aqueduct", "cliff_a", "cliff_b"]; windy = {"banner": 1.0}; flat = ["rubble_b", "candles", "bones"]; boss_at = THRONE
	_rng.seed = 90; _n.seed = 4; _n.frequency = 0.022; _n.fractal_octaves = 3; _n2.seed = 9; _n2.frequency = 0.05
	_heights(); _terrain(); _landmarks(); _dressing(); _perimeter(); _flush(); _grass(); _light()

func road(x: float, z: float) -> float:   # 1 on masonry
	var a := smoothstep(5.2, 3.6, absf(x + 1.2 * sin(z * 0.06))) * smoothstep(66.0, 60.0, absf(z))
	var b := smoothstep(16.5, 13.0, Vector2(x, z).length()); var c := smoothstep(15.0, 12.0, Vector2(x, z + 45.0).length())
	var d := smoothstep(4.0, 2.6, absf(z - 6.0 - 2.0 * sin(x * 0.07))) * smoothstep(58.0, 50.0, absf(x)) * 0.8
	var hall := smoothstep(12.0, 10.0, absf(x + 34.0)) * smoothstep(9.5, 8.0, absf(z + 20.0))
	return maxf(maxf(maxf(a, b), maxf(c, d)), hall)

func _heights() -> void:
	ground.h.resize(Ground.HN * Ground.HN)
	for j in Ground.HN:
		for i in Ground.HN:
			var x := i - Ground.HALF; var z := j - Ground.HALF; var r := Vector2(x, z).length(); var m := road(x, z)
			var y := _n.get_noise_2d(x, z) * 2.6 * (1.0 - m * 0.9)
			y -= 1.5 * smoothstep(26.0, 8.0, Vector2(x - 34, z - 30).length())              # the battlefield hollow
			y += 1.1 * smoothstep(-24.0, -38.0, z) * smoothstep(40.0, 24.0, absf(x))           # the throne terrace
			y += 1.3 * smoothstep(20.0, 8.0, Vector2(x - 32, z + 27).length())               # the burial mound
			y += 9.0 * smoothstep(64.0, 88.0, r) + _n2.get_noise_2d(x, z) * 0.18 * (1.0 - m)
			ground.h[j * Ground.HN + i] = y

func _terrain() -> void:
	_mesh_ground(func(x: float, z: float) -> Color:
		var m := road(x, z); var k := _n2.get_noise_2d(x * 0.7, z * 0.7)
		var plaza := maxf(smoothstep(15.0, 12.5, Vector2(x, z).length()), maxf(smoothstep(14.0, 11.5, Vector2(x, z + 45.0).length()), smoothstep(11.0, 9.5, absf(x + 34.0)) * smoothstep(9.0, 7.5, absf(z + 20.0))))
		var mud := clampf(0.32 + k * 1.2 + 0.6 * smoothstep(24.0, 10.0, Vector2(x - 34, z - 30).length()), 0.0, 1.0)
		return Color(m * (1.0 - plaza), plaza, mud * (1.0 - m * 0.6), (1.0 - mud) * (1.0 - m * 0.6)), {"road": "cobble", "flag": "flagstone", "mud": "mud", "grass": "deadgrass"})

func fire(x: float, z: float, big := 1.0, shadow := false) -> void:
	put("brazier", x, z, _rng.randf() * 360.0, big, 0.6); fires.append({"p": Vector3(x, ground.height(x, z) + 1.62 * big, z), "s": big})
	var l := OmniLight3D.new(); l.position = Vector3(x, ground.height(x, z) + 2.5 * big, z); l.light_color = Color("#ff8b3a"); l.light_energy = 5.0 * big; l.omni_range = 13.0 * big; l.omni_attenuation = 1.3
	l.shadow_enabled = shadow; l.light_volumetric_fog_energy = 2.2; l.distance_fade_enabled = true; l.distance_fade_begin = 48.0; add_child(l); fires[-1]["l"] = l

func _landmarks() -> void:
	# The Drowned Cathedral closes the north axis; the throne has been dragged out onto its steps.
	put("cathedral", 0, -70, 0, 1.25, 0.0, 0.6); put("throne", THRONE.x, THRONE.z - 6.0, 0, 1.15, 3.2)
	for s in [-1, 1]: put("banner", s * 6.5, -50, -s * 14.0, 1.35, 0.3); fire(s * 9.0, -43, 1.35, s == 1); put("candles", s * 4.8, -47.5, 0, 1.6); put("candles", s * 5.6, -48.6, 90, 1.2)
	# Processional road: grave-saints and columns, more broken the closer they stand to the throne.
	for i in 5:
		var z := 48.0 - i * 9.0 if i < 3 else -14.0 - (i - 3) * 11.0
		put("saint" if i in [0, 2, 3] else "saint_broken", 7.6, z, -90, 1.0, 1.1); put("saint" if i in [1, 4] else "saint_broken", -7.6, z, 90, 1.0, 1.1)
	for z in [43.5, 34.5, -19.5, -30.5]:
		put("pillar" if z > 0 else "pillar_broken", 8.4, z, _rng.randf() * 90, 1.0, 0.9); put("pillar_broken" if z != 34.5 else "pillar", -8.4, z, _rng.randf() * 90, 1.0, 0.9)
	put("gate", 0, 55, 0, 1.25, 0.0); for s in [-1, 1]: ground.box(s * 4.6, 55, 1.3, 1.4, 0.0); put("wall_broken", s * 10.0, 55.5, s * 6.0, 1.2, Vector2(3.5, 0.6)); fire(s * 7.0, 51, 1.0)
	# The Ninth Bell, where it fell.
	put("bell", -9.5, -9.0, 40, 1.15, 2.4); put("rubble_a", -12.5, -6.5, 30, 1.1); put("rubble_b", -6.6, -11.6, 0, 1.2)
	for a in [0.6, 2.2, 3.9, 5.3]: fire(cos(a) * 13.5, sin(a) * 13.5, 1.0, a == 0.6)
	# Burial mound, north-east.
	for r in 5:
		for c in 6:
			var x := 22.0 + c * 3.9 + _rng.randf_range(-0.5, 0.5) + (r % 2) * 1.3; var z := -39.0 + r * 5.0 + _rng.randf_range(-0.5, 0.5)
			if _rng.randf() < 0.14: continue
			put(["grave_a", "grave_b", "grave_c"][_rng.randi() % 3], x, z, _rng.randf_range(-14, 14), _rng.randf_range(0.9, 1.25), 0.55, 0.08, Vector2(_rng.randf_range(-0.14, 0.10), _rng.randf_range(-0.12, 0.12)))
	put("tomb", 33, -26.5, 24, 1.2, Vector2(0.8, 1.5)); put("tomb", 41, -31, -50, 1.1, Vector2(0.8, 1.5)); put("tree_a", 27.5, -30, 70, 1.15, 0.8); put("roots", 27.5, -30, 0, 1.0); put("saint", 45, -20, -120, 1.15, 1.1); fire(35, -21, 0.9)
	for i in 7: put("fence", 19.5, -40.0 + i * 3.5, 90, 1.0, Vector2(1.7, 0.12)) if i != 3 else null
	for i in 6: put("fence", 22.0 + i * 3.6, -15.5 + sin(i) * 0.4, 3.0 * sin(i * 2.0), 1.0, Vector2(1.7, 0.12)) if i != 2 else null
	# Collapsed hall, north-west.
	for r in 2:
		for c in 5: put(["pillar", "pillar_broken", "pillar", "pillar_broken", "pillar"][(c + r) % 5], -43.5 + c * 4.8, -25.0 + r * 10.0, c * 20, 1.0, 0.9)
	put("pillar_fallen", -36, -19.5, 62, 1.0, Vector2(0.7, 2.9)); put("pillar_fallen", -29.5, -22, -30, 1.0, Vector2(0.7, 2.9)); put("rubble_a", -40, -21, 0, 1.2, 1.0); fire(-34, -27.5, 1.0, true)
	for i in 4: put(["wall_window", "wall_window", "wall_broken", "wall_window"][i], -44.0 + i * 7.0, -30.5, 0, 1.0, Vector2(3.5, 0.6))
	put("wall_window", -48.8, -24, 90, 1.0, Vector2(3.5, 0.6)); put("wall_broken", -48.8, -16.5, 90, 1.0, Vector2(3.5, 0.6)); put("banner", -47.3, -20.5, 90, 1.0)
	# Aqueduct and watchtower, west and south-west.
	put("aqueduct", -31, 17, 78, 1.0); ground.box(-31 + cos(deg_to_rad(78)) * 5.0, 17 - sin(deg_to_rad(78)) * 5.0, 1.5, 1.6, deg_to_rad(78)); ground.box(-31 - cos(deg_to_rad(78)) * 5.0, 17 + sin(deg_to_rad(78)) * 5.0, 1.5, 1.6, deg_to_rad(78))
	put("tower", -42, 37, 35, 1.0, 4.9); put("rubble_a", -36, 41, 90, 1.3, 1.2); put("tree_b", -26, 38, 0, 1.2, 0.7); fire(-34.5, 33, 1.0)
	# The last battlefield, south-east: swords instead of graves.
	for i in 26:
		var a := i * 2.399; var d := 2.6 + 1.95 * sqrt(float(i) * 2.2); put("sword_grave", 34 + cos(a) * d, 30 + sin(a) * d, _rng.randf() * 360, _rng.randf_range(0.85, 1.35), 0.3, 0.1, Vector2(_rng.randf_range(-0.2, 0.2), _rng.randf_range(-0.2, 0.2)))
	for p in [[27, 24, 20], [41, 27, -50], [33, 40, 160], [44, 37, 90]]: put("banner", p[0], p[1], p[2], _rng.randf_range(0.9, 1.15), 0.25, 0.2, Vector2(_rng.randf_range(-0.16, 0.16), _rng.randf_range(-0.2, 0.2)))
	for p in [[30, 33], [38, 34], [36, 24], [28, 28], [43, 31]]: put("bones", p[0], p[1], _rng.randf() * 360, 1.4)
	put("tree_a", 24, 40, 200, 1.0, 0.8); fire(34, 30, 1.1, true)

func _dressing() -> void:
	# Scatter obeys the place: rubble gathers near masonry, rocks and trees keep off the roads.
	var hard := []
	for n in ["pillar_broken", "wall_broken", "wall_window", "saint_broken", "tower", "aqueduct"]:
		for t: Transform3D in _batch.get(n, []): hard.append(t.origin)
	for p: Vector3 in hard:
		for k in 2: var a := _rng.randf() * TAU; var d := _rng.randf_range(1.6, 3.8); put("rubble_b", p.x + cos(a) * d, p.z + sin(a) * d, _rng.randf() * 360, _rng.randf_range(0.5, 1.1), 0.0, 0.1)
	var placed: Array[Vector2] = []; var tries := 0
	while placed.size() < 58 and tries < 3000:
		tries += 1; var a := _rng.randf() * TAU; var r := sqrt(_rng.randf()) * 60.0; var p := Vector2(cos(a) * r, sin(a) * r)
		if road(p.x, p.y) > 0.05 or ground.blocked(p, 2.2) or p.length() < 18.0: continue
		var ok := true
		for q in placed:
			if q.distance_to(p) < 5.5: ok = false; break
		if not ok: continue
		placed.append(p); var k := _rng.randf()
		if k < 0.16:
			put("tree_a" if k < 0.08 else "tree_b", p.x, p.y, _rng.randf() * 360, _rng.randf_range(0.8, 1.25), 0.65)
			if k < 0.05: put("roots", p.x, p.y, 0, 0.8)
		elif k < 0.42: put("rock_a", p.x, p.y, _rng.randf() * 360, _rng.randf_range(0.6, 1.2), 1.25, 0.35)
		elif k < 0.62: put("rock_b", p.x, p.y, _rng.randf() * 360, _rng.randf_range(0.7, 1.3), 0.6, 0.15)
		elif k < 0.78: put("wall_low", p.x, p.y, _rng.randf() * 360, 0.9, Vector2(3.0, 0.5), 0.15)
		elif k < 0.90: put("rubble_a", p.x, p.y, _rng.randf() * 360, _rng.randf_range(0.7, 1.0), 0.9)
		else: put("bones", p.x, p.y, _rng.randf() * 360, 1.3)

func _perimeter() -> void:
	for i in 30:
		var a := i * TAU / 30.0 + 0.06; var r := 71.0 + 3.0 * sin(i * 2.7); var x := cos(a) * r; var z := sin(a) * r
		if z < -56 and absf(x) < 30: continue
		put("cliff_a" if i % 2 else "cliff_b", x, z, rad_to_deg(-a) + 90 + _rng.randf_range(-20, 20), _rng.randf_range(1.0, 1.6), 0.0, 1.5)
	for i in 22:
		var a := i * TAU / 22.0; var x := cos(a) * 63.5; var z := sin(a) * 63.5
		if absf(x) < 12: continue
		put(["wall_window", "wall_broken", "wall_broken", "wall_low"][i % 4], x, z, rad_to_deg(-a) + 90, 1.25, 0.0, 0.2)
	for p in [[-88, -58, 1.5], [84, -72, 1.9], [92, 34, 1.4], [-92, 40, 1.7]]: put("tower", p[0], p[1], p[2] * 90, p[2], 0.0, 3.0)
	put("aqueduct", 78, -20, 100, 1.7, 0.0, 2.0); put("aqueduct", 80, 6, 96, 1.7, 0.0, 2.0)

func _grass() -> void:
	_cover(26000, ["grass_a", "grass_b", "grass_c"], func(x: float, z: float) -> bool: return _rng.randf() >= road(x, z) * 0.985 and _n2.get_noise_2d(x * 0.7, z * 0.7) + _n.get_noise_2d(x * 3.0, z * 3.0) * 0.6 <= _rng.randf_range(-0.05, 0.35), Vector2(0.6, 1.15))

func _light() -> void:
	sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, 157, 0); sun.light_color = Color("#b4c9ea"); sun.light_energy = 1.7; sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 62.0; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.shadow_bias = 0.05; sun.shadow_normal_bias = 1.4; sun.light_volumetric_fog_energy = 1.2; sun.light_angular_distance = 0.4; add_child(sun)
	var e := Environment.new(); var sky := Sky.new(); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/environment/sky.gdshader"); sky.sky_material = sm; sky.radiance_size = Sky.RADIANCE_SIZE_128; sky.process_mode = Sky.PROCESS_MODE_QUALITY
	e.background_mode = Environment.BG_SKY; e.sky = sky; e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("#7688a3"); e.ambient_light_energy = 0.62; e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_ACES; e.tonemap_exposure = 1.12; e.tonemap_white = 5.0
	e.ssao_enabled = true; e.ssao_radius = 1.4; e.ssao_intensity = 2.4
	e.glow_enabled = true; e.glow_normalized = false; e.glow_intensity = 0.42; e.glow_strength = 1.0; e.glow_bloom = 0.02; e.glow_hdr_threshold = 1.15; e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	for i in 7: e.set_glow_level(i, [0.0, 0.7, 0.9, 0.7, 0.4, 0.0, 0.0][i])
	e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("#2a3a4c"); e.fog_light_energy = 1.0; e.fog_depth_begin = 26.0; e.fog_depth_end = 150.0; e.fog_depth_curve = 1.1; e.fog_density = 0.92; e.fog_sky_affect = 0.12
	e.volumetric_fog_enabled = true; e.volumetric_fog_density = 0.008; e.volumetric_fog_albedo = Color("#9fb0bf"); e.volumetric_fog_length = 72.0; e.volumetric_fog_ambient_inject = 0.25; e.volumetric_fog_anisotropy = 0.35
	env = WorldEnvironment.new(); env.environment = e; add_child(env); apply_settings(); Settings.changed.connect(apply_settings)
	for p in [[34, 30, 34], [32, -27, 30], [-34, -20, 26], [0, -48, 34], [-34, 30, 34]]:      # mist pools in the low and holy places
		var f := FogVolume.new(); f.size = Vector3(p[2], 5.0, p[2]); f.position = Vector3(p[0], ground.height(p[0], p[1]) + 0.6, p[1]); f.shape = RenderingServer.FOG_VOLUME_SHAPE_ELLIPSOID
		var m := FogMaterial.new(); m.density = 0.07; m.albedo = Color("#9db0c0"); m.height_falloff = 1.0; m.edge_fade = 0.7; f.material = m; add_child(f)

func _process(_dt: float) -> void:
	var t := Time.get_ticks_msec() * 0.001
	for i in fires.size():
		var f := fires[i]; f.l.light_energy = 5.0 * f.s * (0.82 + 0.13 * sin(t * 9.0 + i * 2.1) + 0.10 * sin(t * 17.3 + i) + 0.06 * sin(t * 31.0 + i * 5.0))
