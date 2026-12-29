class_name MapBase extends Node3D
## What every map shares: a height field, instanced kit pieces with colliders, ground cover and the environment node.
## A map decides where things stand and what the light does, and may add rules of its own through tick().
var kit := ""; var big_pieces: Array = []; var windy := {}; var flat: Array = []        # kit folder; never split for culling; name -> wind strength; no shadow
var ground := Ground.new(); var env: WorldEnvironment; var sun: DirectionalLight3D; var fires: Array[Dictionary] = []
var start := Vector3(0, 0, 12); var boss_at := Vector3.ZERO; var exit_dir := Vector3.FORWARD; var finale := false
var grade := {"shadow_tint": Vector3(0.90, 0.98, 1.12), "light_tint": Vector3(1.06, 1.01, 0.92), "vig": 0.55}; var ambient: Array = [0, 1]; var sounds: Array = [["amb_wind", -17.0], ["amb_fire", -28.0]]; var flame := {}
var rim := Color("#7ea4dd"); var rim_k := 1.0; var glow_k := 0.55
var _batch := {}; var _rng := RandomNumberGenerator.new(); var _n := FastNoiseLite.new(); var _n2 := FastNoiseLite.new()

func build() -> void: pass
func begin(_game: Node) -> void: pass
func tick(_game: Node, _dt: float) -> void: pass
## A run picked up at t: hazards on a timer start counting from here.
func resume(_t: float) -> void: pass
func clear_briars() -> void: pass
## Where the ground itself is dangerous, as a push away from it; read by the automated player only.
func shun(_p: Vector3) -> Vector3: return Vector3.ZERO
## True where the floor has stopped existing / where a light is keeping it. Only the last map answers yes.
func gone(_p: Vector3, _pad := 0.0) -> bool: return false
func kept(_p: Vector3) -> bool: return false
func burn(_p: Vector3, _r: float, _fire := true) -> int: return 0

## Queue a kit piece. col: 0 none, radius > 0 circle, Vector2 box half extents
func put(n: String, x: float, z: float, yaw := 0.0, s := 1.0, col: Variant = 0.0, sink := 0.0, tilt := Vector2.ZERO) -> void:
	var b := Basis.from_euler(Vector3(tilt.x, deg_to_rad(yaw), tilt.y)).scaled(Vector3.ONE * s)
	if not _batch.has(n): _batch[n] = []
	_batch[n].append(Transform3D(b, Vector3(x, ground.height(x, z) - sink, z)))
	if col is Vector2: ground.box(x, z, col.x * s, col.y * s, deg_to_rad(yaw))
	elif col > 0.0: ground.circle(x, z, col * s)

## Ground mesh with four blended layers. weights(x, z) -> Color(road, flag, mud, grass)
func _mesh_ground(weights: Callable, tex: Dictionary, params := {}, sh := "terrain") -> ShaderMaterial:
	var N := 152; var S := 184.0; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in N + 1:
		for i in N + 1:
			var x := (float(i) / N - 0.5) * S; var z := (float(j) / N - 0.5) * S; st.set_color(weights.call(x, z))
			var e := 0.6; st.set_normal(Vector3(ground.height(x - e, z) - ground.height(x + e, z), 2.0 * e, ground.height(x, z - e) - ground.height(x, z + e)).normalized())
			st.add_vertex(Vector3(x, ground.height(x, z), z))
	for j in N:
		for i in N:
			var a := j * (N + 1) + i
			for q in [a, a + 1, a + N + 2, a, a + N + 2, a + N + 1]: st.add_index(q)
	var mt := Assets.shader_mat("res://shaders/environment/%s.gdshader" % sh, params)
	for p in tex: mt.set_shader_parameter("t_" + p, load("res://assets/textures/%s.png" % tex[p])); mt.set_shader_parameter("n_" + p, load("res://assets/textures/%s_n.png" % tex[p]))
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); return mt

func _flush() -> void:
	for n: String in _batch:
		var m := Assets.mesh_of(kit + n + ".glb"); var l: Array = _batch[n]; var big := n in big_pieces
		# split into quadrants so culling still works on instanced props
		var bins := {}
		for t: Transform3D in l:
			var k := Vector2i(floori(t.origin.x / 48.0), floori(t.origin.z / 48.0)) if not big else Vector2i.ZERO
			if not bins.has(k): bins[k] = []
			bins[k].append(t)
		for k in bins:
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = m; mm.instance_count = bins[k].size()
			for i in bins[k].size(): mm.set_instance_transform(i, bins[k][i])
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = Assets.prop(float(windy.get(n, 0.0))); mi.name = "%s_%d_%d" % [n, k.x, k.y]; add_child(mi)
			if n in flat: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## Scatter ground cover. keep(x, z) -> bool, meshes picked at random.
func _cover(count: int, names: Array, keep: Callable, size: Vector2, reach := 70.0) -> void:
	var mt := Assets.shader_mat("res://shaders/environment/grass.gdshader"); var bins := {}
	for i in count:
		var x := _rng.randf_range(-reach, reach); var z := _rng.randf_range(-reach, reach)
		if Vector2(x, z).length() > reach or not keep.call(x, z) or ground.blocked(Vector2(x, z), 0.0): continue
		var key := Vector3i(floori(x / 24.0), floori(z / 24.0), _rng.randi() % names.size())
		if not bins.has(key): bins[key] = []
		var s := _rng.randf_range(size.x, size.y); bins[key].append(Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3(s * 1.5, s, s * 1.5)), Vector3(x, ground.height(x, z) - 0.03, z)))
	var ms := []; for n: String in names: ms.append(Assets.mesh_of(kit + n + ".glb"))
	for key: Vector3i in bins:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = ms[key.z]; mm.instance_count = bins[key].size()
		for i in bins[key].size(): mm.set_instance_transform(i, bins[key][i])
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 62.0; add_child(mi)

func apply_settings() -> void:
	var e := env.environment; e.volumetric_fog_enabled = Settings.g("fog"); e.glow_intensity = glow_k * Settings.g("bloom"); e.glow_enabled = Settings.g("bloom") > 0.01
	var q: int = Settings.g("shadows"); sun.shadow_enabled = q > 0; e.ssao_enabled = q > 0; RenderingServer.directional_shadow_atlas_set_size([1024, 2048, 4096][q], true)
