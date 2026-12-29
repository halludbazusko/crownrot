class_name AncientAbyss extends MapBase
## Map 4. The pavement of a drowned heaven. Its rules: parts of the floor stop existing and take whoever is on them, black
## points drag everything toward them, the eclipse opens and looks for you, and a lit vigil keeps all three away.
const C := Vector3(0, 0, -22); const ARENA := 20.0; const VIG_R := 5.4; const SPAN := 184.0
const VIGILS := [[-15, 27], [19, 24], [-37, -25], [38, -27], [-45, 20], [46, 14], [-10, 50], [0, 3], [-9.9, -31.9], [9.9, -31.9], [-9.9, -12.1], [9.9, -12.1]]      # the last four stand in the arena
var game: Node; var fx: Vfx; var mat: ShaderMaterial; var sky_mat: ShaderMaterial; var holes: Array[Dictionary] = []; var wells: Array[Dictionary] = []; var vigils: Array[Dictionary] = []; var rings: Array[MeshInstance3D] = []; var kit_nodes: Array[Node] = []; var debris: MultiMesh; var bell: MeshInstance3D; var debris_t := 0.0
var sect: Array[float] = [0, 0, 0, 0, 0, 0, 0, 0]; var sect_to: Array[float] = [0, 0, 0, 0, 0, 0, 0, 0]; var isle := 900.0; var isle_to := 900.0; var core := 0.0; var core_to := 0.0
var unmake_next := 16.0; var well_next := 95.0; var eye_next := 150.0; var eye := {}; var eye_open := 0.0; var eye_to := 0.0; var pool: MeshInstance3D; var shaft: MeshInstance3D; var gaze_l: OmniLight3D; var bite := 0.0; var white := 0.0; var white_to := 0.0; var dawn := 0.0; var dawn_to := 0.0; var dark := 0.0; var dark_to := 0.0; var swim_p := Vector3(0, 0, 60); var swim_k := 0.0; var swim_to := -1.0; var swim_yaw := 0.0; var swim_s := 15.0; var fallen := 0; var orb := 0.0; var seek := 0.0; var flood := 0.0; var flood_to := 0.0; var stars: Array[Dictionary] = []

func build() -> void:
	kit = "res://assets/environments/ancient_abyss/"; big_pieces = ["face", "last_bell", "orrery", "isle_a", "isle_b", "wedge_a", "wedge_b", "stair"]; flat = ["rock_b", "chips"]
	start = Vector3(0, 0, 47); boss_at = C; exit_dir = Vector3.FORWARD; ambient = [6, 7]; sounds = [["amb_abyss", -13.0]]; rim = Color("#e6d8ec"); rim_k = 1.15; glow_k = 0.46
	grade = {"shadow_tint": Vector3(0.95, 0.95, 1.08), "light_tint": Vector3(1.05, 1.00, 0.96), "vig": 0.60}
	_rng.seed = 404; _n.seed = 41; _n.frequency = 0.020; _n2.seed = 43; _n2.frequency = 0.05
	ground.h.resize(Ground.HN * Ground.HN)
	for j in Ground.HN: for i in Ground.HN: var x := i - Ground.HALF; var z := j - Ground.HALF; var a := Vector2(x - C.x, z - C.z).length(); ground.h[j * Ground.HN + i] = _n.get_noise_2d(x, z) * 1.5 * smoothstep(ARENA + 1.0, ARENA + 14.0, a) * (1.0 - 0.8 * road(x, z)) * smoothstep(64.0, 52.0, Vector2(x, z).length())
	mat = _mesh_ground(func(x: float, z: float) -> Color: return Color(maxf(road(x, z), smoothstep(ARENA - 0.5, ARENA - 1.5, Vector2(x - C.x, z - C.z).length()) * smoothstep(13.0, 13.8, Vector2(x - C.x, z - C.z).length())), 0, 0, 0), {"road": "mosaic", "flag": "drownstone"}, {}, "abyss_terrain")
	mat.set_shader_parameter("cracks", load("res://assets/textures/abyss_map.png")); mat.set_shader_parameter("face", load("res://assets/textures/god_face.png"))
	_landmarks(); _dressing(); _rim(); _flush(); _litter(); kit_nodes = get_children().filter(func(n: Node) -> bool: return n is MultiMeshInstance3D or n is OmniLight3D); _light()

func _mid(z: float) -> float: return 2.2 * sin(z * 0.07 + 0.5)
func road(x: float, z: float) -> float: return smoothstep(3.2, 2.6, absf(x - _mid(z))) * smoothstep(-4.0, 1.0, z) * smoothstep(64.0, 60.0, z)
func lamp(x: float, z: float, y: float, e: float, rng: float, col: Color) -> void:
	var l := OmniLight3D.new(); l.position = Vector3(x, ground.height(x, z) + y, z); l.light_color = col; l.light_energy = e; l.omni_range = rng; l.omni_attenuation = 1.2; l.light_volumetric_fog_energy = 1.2; l.distance_fade_enabled = true; l.distance_fade_begin = 46.0; add_child(l)
func single(n: String, p: Vector3, yaw := 0.0) -> MeshInstance3D: var m := MeshInstance3D.new(); m.mesh = Assets.mesh_of(kit + n + ".glb"); m.material_override = Assets.prop(0.0); m.position = p; m.rotation.y = yaw; add_child(m); return m

func _landmarks() -> void:
	# The Drowned Choir, west. Every one of them faces the bell.
	for i in 5: for j in 4:
		var x := -47.0 + i * 4.4 + _rng.randf_range(-0.3, 0.3); var z := -9.0 + j * 5.0 + _rng.randf_range(-0.4, 0.4); if (i * 7 + j * 3) % 11 == 4: put("rock_a", x, z, _rng.randf() * 360, 0.9, 1.0); continue
		put("choir_a" if (i + j) % 2 else "choir_b", x, z, 180.0 - rad_to_deg(atan2(x, -(z + 48.0))) + _rng.randf_range(-5, 5), _rng.randf_range(0.92, 1.12), 0.95)
	put("altar", -38.0, -14.5, 0, 1.2, Vector2(1.3, 0.7)); lamp(-38, -14.2, 2.2, 2.4, 7.0, Color("#ffc070"))
	# The Great Orrery, east. It has been keeping time for something.
	put("orrery", 40, -3, 0, 1.0, 4.4); lamp(40, -3, 5.0, 3.2, 12.0, Color("#ffcf8a")); for k in 3: var m := single("ring_%d" % k, Vector3(40, ground.height(40, -3) + 5.6, -3)); m.material_override = Assets.prop(0.0); rings.append(m)
	# The Fallen Face, south-west, and the Hand, south-east.
	put("face", -36, 40, 128, 1.0, 5.0, 0.35); put("hand", 34, 39, -35, 1.0, 3.0)
	# The Last Bell hangs over the north rim, mouth upward.
	bell = single("last_bell", Vector3(0, 0, -49)); ground.circle(0, -49, 5.4); lamp(0, -44.5, 4.0, 3.0, 13.0, Color("#ffd8a0"))
	# The processional way
	put("arch", _mid(38), 38, 0, 1.0, 0.0); put("arch", _mid(12), 12, 0, 1.0, 0.0); for z in [38, 12]: for s in [-1, 1]: ground.box(_mid(z) + s * 2.6, z, 0.66, 0.72, 0.0)
	for i in 6: var z := 57.0 - i * 9.2; for s in [-1, 1]: if absf(z - 51.0) > 3.0 and absf(z - 3.0) > 5.0: put(["column_c", "column_a", "column_b", "column_a", "column_c", "column_b"][(i + (1 if s > 0 else 0) * 2) % 6], _mid(z) + s * 5.4, z, _rng.randf() * 360, 1.0, 0.95)
	put("stair", _mid(63.5), 63.6, 0, 1.25, 0.0); put("halo", -20, -46, 30, 1.0, 0.0); ground.circle(-16.2, -48.2, 1.6); put("halo", 24, 52, 200, 0.9, 0.0); ground.circle(20.2, 53.4, 1.5)

func _dressing() -> void:
	var placed: Array[Vector2] = []; var tries := 0
	while placed.size() < 92 and tries < 6000:
		tries += 1; var a := _rng.randf() * TAU; var r := sqrt(_rng.randf()) * 59.0; var p := Vector2(cos(a) * r, sin(a) * r); var ok := true
		if road(p.x, p.y) > 0.01 or absf(p.x - _mid(p.y)) < 4.4 and p.y > -2.0 or ground.blocked(p, 2.0) or p.distance_to(Vector2(C.x, C.z)) < ARENA + 2.5 or p.distance_to(Vector2(start.x, start.z)) < 7.0: continue
		for q in placed: if q.distance_to(p) < 4.8: ok = false; break
		for q in VIGILS: if Vector2(q[0], q[1]).distance_to(p) < 4.6: ok = false; break
		if not ok: continue
		placed.append(p); var k := _rng.randf(); var y := _rng.randf() * 360.0
		if k < 0.17: put("mono_a" if _rng.randf() < 0.5 else "mono_b", p.x, p.y, y, _rng.randf_range(0.8, 1.15), 0.9)
		elif k < 0.33: put("crystal_a", p.x, p.y, y, _rng.randf_range(0.7, 1.15), 0.75)
		elif k < 0.48: put("crystal_b", p.x, p.y, y, _rng.randf_range(0.8, 1.3), 0.6)
		elif k < 0.60: put("column_b", p.x, p.y, y, _rng.randf_range(0.85, 1.1), 0.95)
		elif k < 0.70: put("column_a", p.x, p.y, y, _rng.randf_range(0.85, 1.05), 0.95)
		elif k < 0.80: put("fallen", p.x, p.y, y, _rng.randf_range(0.85, 1.05), Vector2(2.9, 0.6))
		elif k < 0.88: put("choir_a" if _rng.randf() < 0.5 else "choir_b", p.x, p.y, 180.0 + _rng.randf_range(-20, 20), _rng.randf_range(0.9, 1.1), 0.95)
		else: put("rock_a", p.x, p.y, y, _rng.randf_range(0.7, 1.1), 1.2)
		for i in 2: var b := _rng.randf() * TAU; var d := _rng.randf_range(1.8, 3.0); put("rock_b", p.x + cos(b) * d, p.y + sin(b) * d, y, _rng.randf_range(0.4, 0.8), 0.0, 0.05)

func _rim() -> void:
	for i in 34: var a := i * TAU / 34.0; var x := cos(a) * 62.6; var z := sin(a) * 62.6; if z > 40 and absf(x) < 9.0: continue
	for i in 34: var a := i * TAU / 34.0; if not (sin(a) > 0.6 and absf(cos(a)) < 0.14) and i % 5 != 2: put("wedge_a" if i % 2 else "wedge_b", cos(a) * 62.8, sin(a) * 62.8, rad_to_deg(-a) + 90, _rng.randf_range(0.7, 1.0), 0.0, 0.2)
	for i in 46:      # what floated off
		var a := i * 2.399; var r := 70.0 + 1.35 * i + _rng.randf_range(0, 6); var p := Vector3(cos(a) * r, _rng.randf_range(-13.0, 9.0), sin(a) * r); if p.z > 40 and absf(p.x) < 12: continue
		put("isle_a" if i % 3 else "isle_b", p.x, p.z, _rng.randf() * 360, _rng.randf_range(0.7, 1.7), 0.0, -p.y)
		if i % 2 == 0: put(["column_c", "arch", "choir_a", "column_a", "mono_a", "crystal_a"][(i / 2) % 6], p.x, p.z, _rng.randf() * 360, _rng.randf_range(1.0, 1.5), 0.0, -p.y)

func _litter() -> void:
	var free := func(x: float, z: float) -> bool: return Vector2(x, z).length() < 60.0 and road(x, z) < 0.05
	_cover(1500, ["lily_a", "lily_b"], func(x: float, z: float) -> bool: return free.call(x, z) and _n2.get_noise_2d(x + 9.0, z) > 0.10 and Vector2(x - C.x, z - C.z).length() > ARENA + 1.0, Vector2(0.8, 1.5))
	_cover(2400, ["chips"], func(x: float, z: float) -> bool: return free.call(x, z) and _n2.get_noise_2d(x - 30.0, z) > -0.05, Vector2(0.5, 1.2))

func _light() -> void:
	sun = DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-44, 168, 0); sun.light_color = Color("#ffe6cf"); sun.light_energy = 1.55; sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 66.0; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.shadow_bias = 0.05; sun.shadow_normal_bias = 1.4; sun.light_volumetric_fog_energy = 0.7; sun.light_angular_distance = 1.0; add_child(sun)
	var e := Environment.new(); var sky := Sky.new(); sky_mat = Assets.shader_mat("res://shaders/environment/abyss_sky.gdshader"); sky.sky_material = sky_mat; sky.radiance_size = Sky.RADIANCE_SIZE_32; sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	e.background_mode = Environment.BG_SKY; e.sky = sky; e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color("#77749c"); e.ambient_light_energy = 0.80; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_ACES; e.tonemap_exposure = 1.08; e.tonemap_white = 5.5; e.ssao_enabled = true; e.ssao_radius = 1.4; e.ssao_intensity = 2.2
	e.glow_enabled = true; e.glow_normalized = false; e.glow_intensity = 0.34; e.glow_strength = 1.0; e.glow_bloom = 0.0; e.glow_hdr_threshold = 1.35; e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	for i in 7: e.set_glow_level(i, [0.0, 0.7, 0.9, 0.7, 0.4, 0.0, 0.0][i])
	e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_light_color = Color("#16122a"); e.fog_light_energy = 1.0; e.fog_depth_begin = 44.0; e.fog_depth_end = 190.0; e.fog_depth_curve = 1.0; e.fog_density = 0.70; e.fog_sky_affect = 0.0; e.fog_sun_scatter = 0.05
	e.volumetric_fog_enabled = true; e.volumetric_fog_density = 0.004; e.volumetric_fog_albedo = Color("#9a93b8"); e.volumetric_fog_length = 72.0; e.volumetric_fog_ambient_inject = 0.15; e.volumetric_fog_anisotropy = 0.4
	env = WorldEnvironment.new(); env.environment = e; add_child(env); apply_settings(); Settings.changed.connect(apply_settings)

# ---------------------------------------------------------------- the abyss fights
func begin(g: Node) -> void:
	game = g; fx = g.fx
	for p in ["palm", "claw", "shard_up"]: fx.drop_layer(p)
	for p in ["palm", "claw"]: var l := FxLayer.make(Assets.mesh_of(kit + p + ".glb"), Assets.bind(Assets.shader_mat("res://shaders/environment/growth.gdshader", {"tall": 6.0, "heat": Color(1.0, 0.10, 0.20)})), 40); l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; fx._add(p, l)
	var gl := FxLayer.make(Assets.mesh_of(kit + "crystal_b.glb"), Assets.bind(Assets.shader_mat("res://shaders/environment/growth.gdshader", {"tall": 1.9, "heat": Color(0.8, 0.10, 0.45)})), 160); gl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; fx._add("shard_up", gl)
	fx.drop_layer("well"); fx._add("well", FxLayer.make(QuadMesh.new(), Assets.shader_mat("res://shaders/vfx/well.gdshader"), 24, 3))
	for i in VIGILS.size():
		var q: Array = VIGILS[i]; var p := Vector3(q[0], ground.height(q[0], q[1]), q[1]); var last := i >= 8; var m := single("pylon", p); ground.circle(p.x, p.z, 0.62); var f := single("vigil", p); var l := OmniLight3D.new(); l.light_color = Color("#7ed0ff"); l.omni_range = 7.5; l.position = Vector3(0, 2.7, 0); l.light_volumetric_fog_energy = 1.4; l.distance_fade_enabled = true; l.distance_fade_begin = 40.0; m.add_child(l)
		vigils.append({"p": p, "k": 1.0, "fuel": 1.0, "lit": true, "f": f, "l": l, "n": m, "last": last, "on": not last}); if last: m.visible = false; f.visible = false; vigils[-1].k = 0.0
	debris = MultiMesh.new(); debris.transform_format = MultiMesh.TRANSFORM_3D; debris.mesh = Assets.mesh_of(kit + "shard.glb"); debris.instance_count = 90; debris.visible_instance_count = 0; var di := MultiMeshInstance3D.new(); di.multimesh = debris; di.material_override = Assets.prop(0.0); di.custom_aabb = AABB(Vector3(-90, -40, -90), Vector3(180, 90, 180)); add_child(di)
	pool = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2.ONE * 2.0; pool.mesh = pm; pool.material_override = Assets.shader_mat("res://shaders/vfx/gaze.gdshader"); pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(pool); shaft = MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = 0.30; cm.bottom_radius = 1.0; cm.height = 30.0; cm.cap_top = false; cm.cap_bottom = false; shaft.mesh = cm; shaft.material_override = Assets.shader_mat("res://shaders/vfx/gaze.gdshader", {"mode": 1.0}); shaft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; shaft.position.y = 15.0; pool.add_child(shaft); gaze_l = OmniLight3D.new(); gaze_l.light_color = Color("#ff3020"); gaze_l.omni_range = 9.0; gaze_l.position.y = 3.0; pool.add_child(gaze_l); pool.visible = false; _push()

func _push() -> void:
	var h := []; h.resize(16); h.fill(Vector4.ZERO); var v := []; v.resize(12); v.fill(Vector4.ZERO); var n := 0
	if core > 0.002: h[0] = Vector4(C.x, C.z, 6.4, core); n = 1
	for q in holes: if n < 16: h[n] = Vector4(q.p.x, q.p.z, q.r, q.k); n += 1
	for i in vigils.size(): var q := vigils[i]; v[i] = Vector4(q.p.x, q.p.z, VIG_R, q.k if q.on else 0.0)
	mat.set_shader_parameter("holes", h); mat.set_shader_parameter("vigils", v); mat.set_shader_parameter("sect_a", Vector4(sect[0], sect[1], sect[2], sect[3])); mat.set_shader_parameter("sect_b", Vector4(sect[4], sect[5], sect[6], sect[7])); mat.set_shader_parameter("isle", Vector3(C.x, C.z, isle))
	mat.set_shader_parameter("swim", Vector4(swim_p.x, swim_p.z, swim_s, swim_k)); mat.set_shader_parameter("swim_yaw", swim_yaw); mat.set_shader_parameter("white", white); sky_mat.set_shader_parameter("open", eye_open); sky_mat.set_shader_parameter("white", white); sky_mat.set_shader_parameter("dawn", dawn)

func kept(p: Vector3) -> bool:
	for v in vigils: if v.on and v.k > 0.3 and Vector2(p.x - v.p.x, p.z - v.p.z).length() < VIG_R: return true
	return false
## Is there floor here? `pad` > 0 asks for solid ground some way round as well.
func gone(p: Vector3, pad := -0.35) -> bool:
	if core > 0.5 and Vector2(p.x - C.x, p.z - C.z).length() < 6.4 + pad: return true
	if holes.is_empty() and isle > 800.0: return false
	if kept(p): return false
	for h in holes: if h.k > 0.55 and Vector2(p.x - h.p.x, p.z - h.p.z).length() < h.r * h.k + pad: return true
	if isle < 800.0:
		var x := p.x - C.x; var z := p.z - C.z; var r := Vector2(x, z).length(); var a := fposmod(atan2(x, z) / TAU, 1.0) * 8.0; var s := int(a) % 8; var f := a - floorf(a); if sect[s] > 0.55 and minf(minf(f, 1.0 - f) * PI / 4.0 * r, r - 6.6) > -pad: return true
	return false

## A piece of the floor is marked, and then it is not there.
func hole(p: Vector3, r: float, lead := 1.4, hold := 5.0) -> void:
	p = game.ground_at(p); if holes.size() >= 14 or kept(p) or Vector2(p.x, p.z).length() > 60.0: return
	holes.append({"p": p, "r": r, "t": -lead, "hold": hold, "k": 0.0, "d": false}); fx.tele_circle(p, r, lead)
## One of the eight wedges of the last disc.
func wedge(i: int, lead := 1.6, hold := 6.0) -> void:
	i = posmod(i, 8); if sect_to[i] > 0.0: return
	var a := (i + 0.5) * TAU / 8.0; fx.tele_cone(C, a, isle_to, PI / 8.0, lead); if Probe.on: for r in [9.0, 13.0, 17.0]: fx.danger.append({"p": C + Vector3(sin(a), 0, cos(a)) * r, "r": 3.2 + r * 0.12, "t": fx.now + lead})
	sect_to[i] = 0.001; game.later(lead, func() -> void: if sect_to[i] > 0.0: sect_to[i] = 1.0; Sfx.at("unmake", C + Vector3(sin(a), 0, cos(a)) * 13.0, 0.8, 2); game.rig.shake(0.3); _crumble(C + Vector3(sin(a), 0, cos(a)) * 13.0, 5.0)); game.later(lead + hold, func() -> void: sect_to[i] = 0.0)
func _crumble(p: Vector3, r: float) -> void:
	for i in 7: var a := i * 0.9 + p.x; fx.play("erupt", p + Vector3(cos(a), 0, sin(a)) * r * 0.8, 0.9, "smoke")
	fx.play("ex_abyss", p, r * 0.36, "dark")
func core_hole(on: bool) -> void:
	core_to = 1.0 if on else 0.0
	if on: _crumble(C, 6.4); Sfx.play("unmake", 0.7, 5); game.rig.shake(0.7)

## A black point. Everything within r is dragged to it, and then it shuts.
func well(p: Vector3, r: float, lead := 1.1, hold := 4.5, dmg := 0.0) -> void:
	p = game.ground_at(p); if wells.size() > 5: return
	wells.append({"p": p, "r": r, "t": -lead, "hold": hold, "dmg": dmg if dmg > 0.0 else 26.0 * game.enemies.dmg_scale, "s": 0.0}); fx.L.well.put(Transform3D(Basis(Vector3.RIGHT, -PI / 2) * Basis.from_scale(Vector3(r * 2.0, r * 2.0, 1.0)), p + Vector3.UP * 0.12), Color.WHITE, Color(fx.now, lead + hold, randf(), 0)); fx.L.well.put(Transform3D(Basis.from_scale(Vector3.ONE * 4.4), p + Vector3.UP * 1.8), Color.WHITE, Color(fx.now + lead * 0.4, lead * 0.6 + hold, randf(), 1)); Sfx.at("well_open", p); fx.shock(p + Vector3.UP, 0.03, 0.4)

## The look of a pull with no point in it: for things that do their own dragging.
func swirl(p: Vector3, r: float, life: float) -> void: fx.L.well.put(Transform3D(Basis(Vector3.RIGHT, -PI / 2) * Basis.from_scale(Vector3(r * 2.0, r * 2.0, 1.0)), game.ground_at(p) + Vector3.UP * 0.14), Color.WHITE, Color(fx.now, life, randf(), 0))

func roots(p: Vector3, r: float, lead: float, dmg: float, _s := 1.0) -> void: palm(p, r, lead, dmg)
func spike(p: Vector3, s: float, life := 1.0, lean := Vector3.ZERO, delay := 0.0) -> void: p = game.ground_at(p); if not gone(p): fx.L.shard_up.put(Transform3D(Basis.from_euler(Vector3(lean.z, 0, -lean.x)) * Basis(Vector3.UP, randf() * TAU) * Basis.from_scale(Vector3(s, s, s)), p), Color.WHITE, Color(fx.now + delay, life, randf(), 7.0))
## A hand the size of a door comes up through a mark.
func palm(p: Vector3, r: float, lead: float, dmg: float, kind := "palm", size := 0.0, delay := 0.0) -> void:
	if delay > 0.0: game.later(delay, palm.bind(p, r, lead, dmg, kind, size)); return
	p = game.ground_at(p); fx.tele_circle(p, r, lead); if size <= 0.0: size = r * 0.31
	game.later(lead, func() -> void:
		fx.L[kind].put(Transform3D(Basis(Vector3.UP, randf() * TAU) * Basis.from_scale(Vector3.ONE * size), p + Vector3.UP * size * 0.6), Color.WHITE, Color(fx.now, 1.7, randf(), 6.0)); fx.play("ex_abyss", p, r * 0.42, "hostile"); Sfx.at("palm", p, randf_range(0.85, 1.1)); game.rig.shake(0.18)
		if Vector2(game.player.pos.x - p.x, game.player.pos.z - p.z).length() < r + 0.1: game.player.hurt(dmg, p))

func clear_briars() -> void:
	for h in holes: h.hold = minf(h.hold, maxf(0.0, h.t)); if h.t < 0.0: h.hold = -1.0
	wells.clear(); eye = {}; eye_to = 0.0; pool.visible = false; unmake_next = game.st.time + 1e6; well_next = unmake_next; eye_next = unmake_next; fx.L.well.multimesh.instance_count = 0; fx.L.well.multimesh.instance_count = fx.L.well.cap; for i in fx.L.well.cap: fx.L.well.multimesh.set_instance_custom_data(i, Color(-99, 0.01, 0, 0))

## Everything but one disc falls away. r <= 0: the fight is over, the disc stays.
func arena(r: float) -> void:
	if r <= 0.0: for i in 8: sect_to[i] = 0.0
	if r <= 0.0: core_to = 0.0; return
	if isle > 800.0:
		isle = r; for n in kit_nodes: n.visible = false
		for m in rings: m.visible = false
		bell.position = Vector3(-30, 5, -66); bell.rotation = Vector3(0.5, 0.4, 0.35)
		ground.grid.clear(); ground.obs.clear(); ground.centre = Vector2(C.x, C.z); holes.clear()
		for v in vigils: v.on = v.last; v.n.visible = v.last; v.f.visible = v.last; v.fuel = 1.0; v.lit = true; if v.last: ground.circle(v.p.x, v.p.z, 0.62)
	isle_to = r; Sfx.play("unmake", 0.55, 4); game.rig.shake(0.6)

func shun(pp: Vector3) -> Vector3:
	var f := Vector3.ZERO
	for h in holes: var v: Vector3 = pp - h.p; v.y = 0; if v.length() < h.r + 1.6 and h.t < h.hold: f += v.normalized() * 3.0
	for w in wells: var v: Vector3 = pp - w.p; v.y = 0; if v.length() < w.r + 1.0: f += v.normalized() * 2.4
	if not eye.is_empty(): var v: Vector3 = pp - eye.p; v.y = 0; if v.length() < 8.0: f += v.normalized() * 2.6
	if core > 0.3 or core_to > 0.0: var v := pp - C; v.y = 0; if v.length() < 8.4: f += v.normalized() * 3.0
	if isle < 800.0:
		var a := fposmod(atan2(pp.x - C.x, pp.z - C.z) / TAU, 1.0) * 8.0; var s := int(a) % 8; if sect_to[s] > 0.0 or sect[s] > 0.2 or sect_to[(s + (1 if a - s > 0.8 else 7 if a - s < 0.2 else 0)) % 8] > 0.0:
			for k in [1, -1, 2, -2, 3, -3, 4]: if sect_to[posmod(s + k, 8)] <= 0.0 and sect[posmod(s + k, 8)] < 0.2: var b := (posmod(s + k, 8) + 0.5) * TAU / 8.0; f += (C + Vector3(sin(b), 0, cos(b)) * 11.0 - pp).normalized() * 3.4; break
	if seek > 0.0: 
		var best := Vector3.INF; for v in vigils: if v.on and v.lit: var q: Vector3 = v.p - pp; if q.length() < best.length(): best = q
		if best != Vector3.INF: f += best.limit_length(1.0) * 6.0 * (1.0 if best.length() > 2.6 else 0.0)
	return f

func _unmaking() -> void:
	var P: Player = game.player; var k: float = game.prog(); var q := randf(); var a := randf() * TAU; var f := Vector3(cos(a), 0, sin(a)); var hold := 4.5 + 3.0 * k; Sfx.play("unmake_warn")
	if q < 0.34 or k < 0.1:            # it goes where you are, and where you are going
		for i in 3 + int(k * 3.0): game.later(i * 0.55, func() -> void: hole(P.pos + P.vel * (0.55 if i % 2 else 0.05), 3.0 + k, 1.35, hold - i * 0.3))
	elif q < 0.60:                      # a trench
		for i in range(-3, 4): game.later(0.12 * (i + 3), hole.bind(P.pos + f * 4.4 * i + f.cross(Vector3.UP) * (3.5 if i % 2 else 2.0), 2.9, 1.5, hold))
	elif q < 0.82:                      # an island, for a while
		for i in 8: var b := a + i * TAU / 8.0; if i != 0 and i != 4: hole(P.pos + Vector3(cos(b), 0, sin(b)) * 9.0, 3.3, 1.7, hold)
	else:                               # one great one
		hole(P.pos + f * 5.0, 6.4 + 1.5 * k, 2.0, hold + 1.0)

func call_tide(_a := 0.0, _b := 0.0) -> void: _unmaking()      # probe hook, named after the wasteland's

func resume(t: float) -> void: unmake_next = maxf(unmake_next, t + 10.0); well_next = maxf(well_next, t + 22.0); eye_next = maxf(eye_next, t + 32.0)
func tick(g: Node, dt: float) -> void:
	var pl: Player = g.player; var pp := pl.pos; var t: float = g.st.time; var k: float = g.prog(); bite -= dt; pl.slow = 1.0
	if not g.boss_on and not pl.dead and pl.control:
		if t > unmake_next: unmake_next = t + lerpf(22.0, 10.5, k) * randf_range(0.9, 1.1); _unmaking()
		if t > well_next: well_next = t + lerpf(34.0, 17.0, k) * randf_range(0.85, 1.15); var a := randf() * TAU; well(pp + pl.vel * 0.6 + Vector3(cos(a), 0, sin(a)) * 6.5, 8.0 + 2.0 * k, 1.3, 4.5 + k)
		if t > eye_next: eye_next = t + lerpf(62.0, 38.0, k) * randf_range(0.9, 1.1); look(7.0 + 3.0 * k, 4.2)
		if k > 0.283 and swim_to < 0.0: swim_to = 0.0; g.toast("Something is moving under the floor", "dark"); Sfx.play("god_below")
	_holes(g, pl, dt); _wells(g, pl, dt); _eye(g, pl, dt); _stars(g, dt); _vigils(g, pl, dt); _show(g, pl, dt); _push()

func _holes(g: Node, pl: Player, dt: float) -> void:
	var keep: Array[Dictionary] = []; core = move_toward(core, core_to, dt * 1.6)
	for h in holes:
		h.t += dt
		if h.t >= 0.0 and not h.d: h.d = true; if h.hold >= 0.0: Sfx.at("unmake", h.p, randf_range(0.85, 1.15) * 3.6 / maxf(h.r, 2.5)); g.rig.shake(0.22); _crumble(h.p, h.r)
		h.k = move_toward(h.k, 1.0 if h.t >= 0.0 and h.t < h.hold else 0.0, dt * (4.0 if h.t < h.hold else 1.8)); if h.t < h.hold or h.k > 0.0: keep.append(h)
	holes = keep; var live := not holes.is_empty() or core > 0.5
	for i in 8: sect[i] = move_toward(sect[i], 1.0 if sect_to[i] > 0.5 else 0.0, dt * (3.0 if sect_to[i] > 0.5 else 1.6)); live = live or sect[i] > 0.5
	isle = move_toward(isle, isle_to, dt * 2.2) if isle < 800.0 else isle; if isle < 800.0: ground.bound = isle - 1.0; for v in vigils: if v.last and v.on and Vector2(v.p.x - C.x, v.p.z - C.z).length() > isle - 0.9: v.on = false; v.n.visible = false; v.f.visible = false; ground.grid.clear(); ground.obs.clear()
	if not live: return
	if not pl.lifted() and pl.control and not pl.dead and gone(pl.pos): _fell(pl)
	for e: Enemies.E in g.enemies.list:
		if e.boss or e.hp <= 0.0 or e.state == Enemies.RISE or e.d.has("fly") or not gone(e.pos): continue
		if e.heavy: 
			var v := e.pos - pl.pos; v.y = 0; e.kbx += v.normalized().x * 3.0; e.kbz += v.normalized().z * 3.0; if randf() < dt * 3.0: g.weapons.raw(e, e.maxhp * (0.02 if e.elite else 0.05), "dark")
			continue
		e.armor = 0.0; e.fall = true; g.weapons.raw(e, e.hp + 1.0, "dark")

func _fell(pl: Player) -> void:
	fallen += 1; var at := pl.pos; Sfx.play("fall"); fx.play("ex_void", at, 1.6, "dark"); pl.hurt(game.st.maxhp * 0.28 + game.st.armor, at - pl.forward()); if pl.dead: return
	for r in 20:
		var best := Vector3.INF
		for i in 16: var a := i * TAU / 16.0; var q := at + Vector3(cos(a), 0, sin(a)) * (1.0 + r * 0.8); if not gone(q, 0.9) and Vector2(q.x - ground.centre.x, q.z - ground.centre.y).length() < ground.bound - 0.5 and not ground.blocked(Vector2(q.x, q.z), 0.5) and (best == Vector3.INF or q.distance_to(at) < best.distance_to(at)): best = q
		if best != Vector3.INF: pl.pos = game.ground_at(best); break
	pl.vel = Vector3.ZERO; pl.air = 0.0; pl.vy = 0.0; pl.inv = maxf(pl.inv, 1.0); fx.play("synergy", pl.pos + Vector3.UP, 1.0, "ice"); fx.beam(pl.pos, 0.7, 9.0, "ice", 0.6, false, 1.2); if fallen == 1: game.toast("The deep gives you back. Once in a while.", "ice")

func _wells(g: Node, pl: Player, dt: float) -> void:
	var keep: Array[Dictionary] = []
	for w in wells:
		w.t += dt; w.s -= dt; var p: Vector3 = w.p; var s := smoothstep(-0.4, 0.8, w.t)
		if w.t >= w.hold:
			Sfx.at("well_shut", p, 1.0, 3); g.rig.shake(0.5); fx.shock(p + Vector3.UP, 0.06, 0.9); fx.play("ex_abyss", p + Vector3.UP * 0.6, 2.4, "hostile"); fx.decal(p, Vector2.ONE * 8.0, 0, 0, "dark", 0.6, 1.8); if Vector2(pl.pos.x - p.x, pl.pos.z - p.z).length() < 3.3 and not kept(pl.pos): pl.hurt(w.dmg, p)
			for e: Enemies.E in g.enemies.around(p, 4.0): if not e.boss: g.weapons.raw(e, e.maxhp * (0.04 if e.elite else 0.10 if e.heavy else 0.40), "dark"); var v := e.pos - p; v.y = 0; e.kbx += v.normalized().x * 11.0 * e.kbr; e.kbz += v.normalized().z * 11.0 * e.kbr
			continue
		keep.append(w); if w.t < -0.3: continue
		var v: Vector3 = p - pl.pos; v.y = 0; var l := v.length()
		if l < w.r and l > 0.3 and not kept(pl.pos) and pl.dodge_t <= 0.0 and not pl.dead and pl.control: var q := ground.resolve(Vector2(pl.pos.x, pl.pos.z) + Vector2(v.x, v.z) / l * dt * s * lerpf(4.4, 2.2, l / w.r), 0.42); pl.pos = Vector3(q.x, ground.height(q.x, q.y), q.y)
		for e: Enemies.E in g.enemies.around(p, w.r): if not e.boss: var u: Vector3 = p - e.pos; u.y = 0; var m := u.length(); if m > 0.6: var f := dt * s * (26.0 if not e.heavy else 9.0); e.kbx += (u.x - u.z * 0.35) / m * f; e.kbz += (u.z + u.x * 0.35) / m * f
		for b in g.shots.list: if b.hostile: var u: Vector3 = p - b.pos; u.y = 0; var m := u.length(); if m < w.r * 1.1: b.vel = (b.vel + u / maxf(m, 0.5) * dt * 16.0 * s).limit_length(maxf(b.vel.length(), 7.0)); if m < 0.7: b.dead = true
		if w.s <= 0.0: w.s = 0.07; var a := randf() * TAU; fx.play("im_dark", p + Vector3(cos(a), randf_range(0.1, 0.4), sin(a)) * w.r * randf_range(0.3, 0.9), 0.8, "dark")
	wells = keep

## The eclipse opens and the light comes looking.
func look(secs: float, r := 4.2, speed := 4.3) -> void:
	eye = {"p": game.player.pos + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * 13.0, "t": -2.4, "T": secs, "r": r, "v": speed, "tk": 0.0}; eye_to = 1.0; Sfx.play("eye_open"); game.toast("It is looking for you", "hostile"); game.rig.shake(0.3)
func _eye(g: Node, pl: Player, dt: float) -> void:
	eye_open = move_toward(eye_open, eye_to, dt * (0.6 if eye_to > eye_open else 0.9))
	flood = move_toward(flood, flood_to, dt * 3.0)
	if flood > 0.0:
		pool.visible = true; pool.position = C + Vector3.UP * 0.2; pool.scale = Vector3(isle + 1.0, 1.0, isle + 1.0); shaft.visible = false; gaze_l.light_energy = 5.0 * flood; gaze_l.omni_range = 30.0; (pool.material_override as ShaderMaterial).set_shader_parameter("k", flood * 0.85); (pool.material_override as ShaderMaterial).set_shader_parameter("hot", 1.0); return
	if eye.is_empty(): pool.visible = false; return
	eye.t += dt; eye.tk -= dt; var k := smoothstep(-2.4, -0.4, eye.t) * smoothstep(eye.T, eye.T - 0.6, eye.t); var v: Vector3 = pl.pos - eye.p; v.y = 0; var hid := kept(pl.pos); if eye.t > -0.8 and v.length() > 0.1 and not hid: eye.p += v.normalized() * minf(eye.v * dt, v.length())
	pool.visible = true; pool.position = g.ground_at(eye.p) + Vector3.UP * 0.14; pool.scale = Vector3(eye.r, 1.0, eye.r); var hot := 1.0 if eye.t > 0.0 else 0.35; for m: MeshInstance3D in [pool, shaft]: (m.material_override as ShaderMaterial).set_shader_parameter("k", k); (m.material_override as ShaderMaterial).set_shader_parameter("hot", hot)
	gaze_l.light_energy = 7.0 * k * hot
	if eye.t > 0.0 and v.length() < eye.r and not hid and eye.tk <= 0.0: eye.tk = 0.6; pl.hurt(13.0 * g.enemies.dmg_scale, eye.p); fx.play("im_fire", pl.pos + Vector3.UP, 1.4, "hostile"); Sfx.at("gaze", pl.pos)
	for e: Enemies.E in g.enemies.around(eye.p, eye.r): if not e.boss: e.hasted = 0.5
	if eye.t >= eye.T: eye = {}; eye_to = 0.0

## A star let go of overhead: a mark, a streak coming down to it, and splinters flying off.
func star(p: Vector3, r: float, lead: float, dmg: float, n := 0, sd := 0.0) -> void: p = game.ground_at(p); fx.tele_circle(p, r, lead); stars.append({"p": p, "r": r, "t": 0.0, "T": lead, "dmg": dmg, "n": n, "sd": sd, "o": p + Vector3(randf_range(-9, 9), 30.0, -16.0), "tk": 0.0}); if stars.size() % 2: Sfx.at("star_fall", p, randf_range(0.9, 1.2))
func _stars(g: Node, dt: float) -> void:
	var keep: Array[Dictionary] = []
	for s in stars:
		s.t += dt; s.tk -= dt; var q: float = s.t / s.T
		if q < 1.0:
			keep.append(s); if s.tk <= 0.0 and q > 0.35: s.tk = 0.04; var a: float = (q - 0.35) / 0.65; var h: Vector3 = (s.o as Vector3).lerp(s.p, a * a); fx.ray(h - (s.p - s.o).normalized() * 5.0, h, 1.1, "hostile", 0.18, 1.6); fx.play("im_fire", h, 2.2, "hostile")
			continue
		fx.play("ex_meteor", s.p, s.r * 0.62, "hostile"); fx.play("ex_abyss", s.p + Vector3.UP * 0.5, s.r * 0.5, "hostile"); Sfx.at("palm", s.p, 1.3, 2); g.rig.shake(0.22); var o := randf() * TAU
		if Vector2(g.player.pos.x - s.p.x, g.player.pos.z - s.p.z).length() < s.r + 0.1: g.player.hurt(s.dmg, s.p)
		for i in s.n: g.enemies.shoot(s.p + Vector3.UP, Vector3.BACK.rotated(Vector3.UP, o + i * TAU / s.n) * 5.6, s.sd, 0.38, 3.4)
	stars = keep

func _vigils(g: Node, pl: Player, dt: float) -> void:
	for v in vigils:
		if not v.on: continue
		var d := Vector2(pl.pos.x - v.p.x, pl.pos.z - v.p.z).length(); var in_ := d < VIG_R and not pl.dead
		if v.lit: v.fuel = clampf(v.fuel - dt / 8.5 if in_ else v.fuel + dt / 40.0, 0.0, 1.0); if v.fuel <= 0.0: v.lit = false; Sfx.at("vigil_out", v.p); fx.play("im_ice", v.p + Vector3.UP * 2.6, 2.0, "smoke")
		else: v.fuel = minf(1.0, v.fuel + dt / (14.0 if g.boss_on else 22.0)); if v.fuel >= 1.0: v.lit = true; Sfx.at("vigil_light", v.p); fx.play("ex_ice", v.p + Vector3.UP * 2.6, 1.2, "ice")
		v.k = move_toward(v.k, 1.0 if v.lit else 0.0, dt * 2.0); var b: float = v.k * (0.35 + 0.65 * v.fuel) * (0.9 + 0.1 * sin(fx.now * 7.0 + v.p.x)); if v.lit and v.fuel < 0.3: b *= 0.7 + 0.3 * sin(fx.now * 24.0)
		v.l.light_energy = 4.2 * b; v.f.scale = Vector3.ONE * maxf(b * 0.72, 0.001); v.f.position.y = v.p.y + 2.6 * (1.0 - maxf(b * 0.72, 0.001)) + 0.08 * sin(fx.now * 1.7 + v.p.x)

func _show(g: Node, pl: Player, dt: float) -> void:
	orb += dt; for i in rings.size(): rings[i].rotation = Vector3(orb * [0.31, -0.42, 0.55][i] + i, orb * [0.12, 0.2, -0.3][i], i * 0.8)
	white = move_toward(white, white_to, dt * 0.5); dawn = move_toward(dawn, dawn_to, dt * 0.16); dark = move_toward(dark, dark_to, dt * 0.7); var e := env.environment
	sun.light_energy = lerpf(lerpf(1.55 * (1.0 - 0.94 * dark), 1.35, white), 1.9, dawn); sun.light_color = Color("#ffe6cf").lerp(Color("#ffc890"), dawn); e.ambient_light_energy = lerpf(0.85 * (1.0 - 0.45 * dark), 0.80, maxf(white, dawn)); e.ambient_light_color = Color("#77749c").lerp(Color("#a98f98"), maxf(white * 0.7, dawn * 0.8)); e.fog_light_color = Color("#16122a").lerp(Color("#8d7570"), white * 0.6).lerp(Color("#a0604a"), dawn)
	# what is under there
	if swim_to >= 0.0 and not g.boss_on:
		var cyc := fmod(g.st.time, 48.0); var want := 1.0 if cyc < 17.0 else 0.0; swim_k = move_toward(swim_k, want * 0.85, dt * 0.35); var to := pl.pos - swim_p; to.y = 0; if cyc > 34.0 and swim_k <= 0.0: swim_p = pl.pos + Vector3(cos(g.st.time), 0, sin(g.st.time)) * 34.0
		elif to.length() > 1.0: swim_p += to.normalized() * minf(to.length(), 9.0) * dt * 0.55; swim_yaw = lerp_angle(swim_yaw, atan2(to.x, to.z), dt * 0.6)
		swim_s = 17.0 + 7.0 * float(g.prog())
	elif g.boss_on: swim_k = move_toward(swim_k, maxf(swim_to, 0.0), dt * 1.6)
	if isle < 800.0:
		debris_t = minf(1.0, debris_t + dt * 0.4); debris.visible_instance_count = 90
		for i in 90: var a := i * 2.399 + orb * (0.05 + 0.03 * (i % 3)); var r := 24.0 + 13.0 * fmod(i * 0.618, 1.0); var y := -7.0 + 14.0 * fmod(i * 0.381, 1.0) - 3.0; y = minf(y, -2.5) - 1.5 if sin(a) > -0.1 else y; debris.set_instance_transform(i, Transform3D(Basis(Vector3(sin(i), 0.4, cos(i)).normalized(), orb * 0.2 * (1 + i % 3) + i) * Basis.from_scale(Vector3.ONE * (0.4 + 1.5 * fmod(i * 0.77, 1.0)) * debris_t), C + Vector3(cos(a) * r, y + 0.5 * sin(orb * 0.5 + i), sin(a) * r)))
