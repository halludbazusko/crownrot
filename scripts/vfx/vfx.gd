class_name Vfx extends Node3D
## Owns every effect layer, the light pool, ribbons and screen feedback. Gameplay code only calls the verbs below.
var crowd := 0.0      # how much friendly magic is on screen right now
var shown := 0.0; var L := {}; var now := 0.0; var rig: CameraRig; var ground: Ground; var density := 1.0; var quality := 2
var lights: Array[OmniLight3D] = []; var li := 0; var ribbons: Array[Dictionary] = []; var rib_mesh := ArrayMesh.new(); var grade: ShaderMaterial; var shocks: Array[Dictionary] = []; var hurt := 0.0; var over := 1.0; var flash := 0.0
const RB := 14

func _ready() -> void:
	var B := "res://shaders/vfx/burst.gdshader"
	_burst("flame", 18, 190, {"shape": 0, "size0": 0.55, "size1": 1.05, "speed": Vector2(0.8, 3.4), "drag": 2.6, "grav": 0.9, "cone": 0.18, "occl": 0.55})
	_burst("smoke", 9, 150, {"shape": 1, "size0": 0.6, "size1": 1.5, "speed": Vector2(0.4, 1.6), "drag": 2.0, "grav": 1.1, "cone": 0.3, "occl": 0.8}, -4)
	_burst("voidpuff", 14, 90, {"shape": 0, "size0": 0.8, "size1": 1.2, "speed": Vector2(0.5, 2.6), "drag": 3.0, "swirl": 2.6, "occl": 0.95})
	_burst("spark", 20, 220, {"shape": 2, "size0": 0.10, "size1": 0.05, "speed": Vector2(3.0, 9.5), "drag": 2.4, "grav": -1.5, "cone": 0.30, "stretch": 7.0, "occl": 0.1})
	_burst("mote", 22, 150, {"shape": 3, "size0": 0.10, "size1": 0.05, "speed": Vector2(0.6, 3.2), "drag": 2.4, "grav": 1.5, "swirl": 1.4, "occl": 0.1})
	_burst("shard", 14, 150, {"shape": 4, "size0": 0.30, "size1": 0.18, "speed": Vector2(2.0, 5.6), "drag": 1.6, "grav": -2.6, "cone": 0.42})
	_burst("implode", 26, 60, {"shape": 2, "size0": 0.05, "size1": 0.13, "speed": Vector2(1.2, 2.8), "implode": 1.0, "swirl": 3.2, "stretch": 5.0, "occl": 0.1})
	_burst("dust", 14, 160, {"shape": 1, "size0": 0.5, "size1": 1.25, "speed": Vector2(1.4, 3.6), "drag": 3.2, "grav": 0.25, "flat_y": 0.12, "occl": 0.65, "up0": 0.15}, -4)
	_burst("glint", 9, 110, {"shape": 5, "size0": 0.5, "size1": 0.35, "speed": Vector2(0.4, 1.9), "drag": 1.6, "grav": 0.9, "occl": 0.15}, 2)
	_layer("flash", FxLayer.quads(1), "flash", 170, 3); _layer("arc", FxLayer.grid(40, 4), "arc", 60, 2); _layer("bolt", FxLayer.bolt(), "bolt", 200, 2); _layer("beam", FxLayer.quads(1), "beam", 60, 1); _layer("spike", FxLayer.crystal(6, 1.0, 0.4, true), "spike", 260); _layer("ray", FxLayer.quads(1), "ray", 40, 2)
	var bx := BoxMesh.new(); _layer("decal", bx, "decal", 230, -20); _layer("tele", bx.duplicate(), "decal", 140, 8)     # telegraphs own a layer so that spectacle can never evict them
	L["spike"].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for i in 8: var o := OmniLight3D.new(); o.visible = false; o.omni_attenuation = 1.2; o.light_volumetric_fog_energy = 0.6; add_child(o); lights.append(o)
	var rm := MeshInstance3D.new(); rm.mesh = rib_mesh; rm.material_override = Assets.shader_mat("res://shaders/vfx/ribbon.gdshader"); rm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; rm.custom_aabb = AABB(Vector3(-200, -60, -200), Vector3(400, 160, 400)); add_child(rm)
	_apply(); Settings.changed.connect(_apply)

func _apply() -> void: density = Settings.g("particles"); quality = Settings.g("vfx_quality")
func _burst(n: String, q: int, cap: int, p: Dictionary, prio := 0) -> void: _add(n, FxLayer.make(FxLayer.quads(q), Assets.shader_mat("res://shaders/vfx/burst.gdshader", p), cap, prio))
func _layer(n: String, m: Mesh, sh: String, cap: int, prio := 0) -> void: _add(n, FxLayer.make(m, Assets.shader_mat("res://shaders/vfx/%s.gdshader" % sh), cap, prio))
func drop_layer(n: String) -> void: if L.has(n): L[n].queue_free(); L.erase(n)
func _add(n: String, l: FxLayer) -> void: l.name = n; L[n] = l; add_child(l)

## Compose a recipe at a point. `elem` supplies the ramp for layers that do not override it.
func play(id: String, pos: Vector3, sc := 1.0, elem := "steel", dir := Vector3.UP, inten := 1.0) -> void:
	if rig and pos.distance_squared_to(rig.focus) > 2900.0: return
	var al := 1.0; var skim := 0.0; var hazard := id.contains("magma")
	if elem != "hostile" and not hazard:      # the more the hero's own magic fills the screen, the thinner each piece is drawn; danger never thins
		var k := load_(); al = 1.0 - 0.35 * k; skim = 0.65 * k; inten *= 1.0 - 0.35 * k; crowd += sc; sc = minf(sc, lerpf(5.0, 2.6, k))
		if k > 0.0 and rig: al *= lerpf(1.0, clampf(pos.distance_to(rig.focus) / 4.5, 0.35, 1.0), k)
	var base: int = Recipes.RAMP[elem]; var by := _along(dir)
	for e: Array in Recipes.R[id]:
		var p: Dictionary = e[1]
		if skim > 0.0 and THICK.has(e[0]) and randf() < skim: continue
		if p.has("opt") and (quality == 0 or randf() > density): continue
		var n: String = e[0]; var s: float = p.s * sc; var r: float = (Recipes.RAMP[p.r] if p.has("r") else base) + (0.25 if hazard else 0.0); var q := pos + Vector3.UP * float(p.get("y", 0.0)) * sc
		var col := Color(r / 16.0, float(p.get("i", 1.0)) * inten, 1.0, float(p.get("a", 1.0)) * al); var t := now + float(p.get("d", 0.0)); var life: float = p.l
		if n == "decal": q.y = ground.height(q.x, q.z); L.decal.put(Transform3D(Basis(Vector3.UP, randf() * TAU).scaled(Vector3(s * 2.0, 2.6 + s * 0.25, s * 2.0)), q), col, Color(t, life, randf() * 9.0, p.p))
		elif n == "beam": q.y = ground.height(q.x, q.z) - 0.1; L.beam.put(Transform3D(Basis.from_scale(Vector3(s, float(p.h) * sc, s)), q), col, Color(t, life, randf() * 9.0, p.p))
		elif n == "flash": L.flash.put(Transform3D(Basis.from_scale(Vector3.ONE * s), q), col, Color(t, life, randf() * 9.0, p.p))
		else: L[n].put(Transform3D(by.scaled(Vector3.ONE * s), q), col, Color(t, life * (0.75 + 0.25 * minf(s, 2.0)), randf() * 40.0, 1.0))

const THICK := {"flame": 1, "smoke": 1, "dust": 1, "voidpuff": 1, "shard": 1}
## 0 while the picture is calm, 1 when the hero is a storm.
func load_() -> float: return clampf((crowd - 9.0) / 42.0, 0.0, 1.0)
## Fire that belongs to the ground or to an enemy: one lick of it, never thinned.
func lick(p: Vector3, s: float, life: float, inten := 1.2) -> void: L.flame.put(Transform3D(Basis.from_scale(Vector3.ONE * s), p), Color(0.25 / 16.0, inten, 1.0, 0.85), Color(now, life, randf() * 40.0, 1.0))

static func _along(d: Vector3) -> Basis:
	if d.y > 0.99: return Basis()
	var y := d.normalized(); var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized(); return Basis(x, y, x.cross(y))

func arc(pos: Vector3, yaw: float, radius: float, span: float, elem: String, life := 0.3, dir := 1.0, tilt := 0.0, inten := 1.2, pitch := 0.0) -> void:
	var a := 1.0 - 0.6 * load_() if elem != "hostile" else 1.0
	L.arc.put(Transform3D(Basis.from_euler(Vector3(pitch, yaw, 0)).scaled(Vector3(radius, radius, radius)), pos), Color(Recipes.RAMP[elem] / 16.0, inten, span / TAU, a), Color(now, life, randf() * 9.0, dir * (1.0 + tilt)))
func bolt(a: Vector3, b: Vector3, elem := "lightning", width := 0.55, life := 0.22, inten := 1.4) -> void:
	var y := b - a; if y.length_squared() < 0.01: return
	var x := y.cross(Vector3.UP if absf(y.normalized().y) < 0.95 else Vector3.RIGHT).normalized(); L.bolt.put(Transform3D(Basis(x, y, x.cross(y).normalized()), a), Color(Recipes.RAMP[elem] / 16.0, inten, randf(), 1.0), Color(now, life, randf() * 9.0, width))
## A straight line of light from a to b.
func ray(a: Vector3, b: Vector3, width: float, elem := "hostile", life := 0.4, inten := 1.6) -> void:
	var y := b - a; if y.length_squared() < 0.01: return
	var x := y.cross(Vector3.UP).normalized(); L.ray.put(Transform3D(Basis(x * width, y, x.cross(y).normalized()), (a + b) * 0.5), Color(Recipes.RAMP[elem] / 16.0, inten, 1.0, 1.0), Color(now, life, randf() * 9.0, 0.0))
func beam(pos: Vector3, radius: float, h: float, elem: String, life: float, erupt := false, inten := 1.2, delay := 0.0) -> void: L.beam.put(Transform3D(Basis.from_scale(Vector3(radius, h, radius)), pos), Color(Recipes.RAMP[elem] / 16.0, inten, 1.0, 1.0), Color(now + delay, life, randf() * 9.0, 1.0 if erupt else 0.0))
func spike(pos: Vector3, sc: float, elem: String, life: float, rock := false, delay := 0.0, lean := Vector3.ZERO) -> void:
	if elem != "hostile": crowd += sc * 0.5; sc = minf(sc, lerpf(2.6, 1.5, load_()))
	L.spike.put(Transform3D(Basis.from_euler(Vector3(lean.x, randf() * TAU, lean.z)).scaled(Vector3(sc * 1.15, sc * randf_range(0.85, 1.25), sc * 1.15)), pos), Color(Recipes.RAMP[elem] / 16.0, 1.0, 1.0, 1.0), Color(now + delay, life, randf() * 9.0, 1.0 if rock else 0.0))
## pattern ids: 0 shock 1 scorch 2 cracks 3 rune 4 frost 5 void 9 fissure 10 light
func decal(pos: Vector3, size: Vector2, yaw: float, pattern: int, elem: String, life: float, inten := 1.0, alpha := 1.0, delay := 0.0) -> void:
	pos.y = ground.height(pos.x, pos.z); L.decal.put(Transform3D((Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(size.x, 3.4, size.y))), pos), Color(Recipes.RAMP[elem] / 16.0, inten, 1.0, alpha), Color(now + delay, life, randf() * 9.0, pattern))
var danger: Array[Dictionary] = []      # marked ground, read by the automated player only
func reset() -> void:
	now += 30.0; shocks.clear(); danger.clear(); hurt = 0.0; flash = 0.0; ribbons.clear(); for o in lights: o.visible = false
func tele_circle(pos: Vector3, r: float, life: float) -> void:
	if Probe.on: danger.append({"p": pos, "r": r, "t": now + life})
	pos.y = ground.height(pos.x, pos.z); L.tele.put(Transform3D(Basis.from_scale(Vector3(r * 2, 4.0, r * 2)), pos), Color(7 / 16.0, 1.0, 0.0, 1.0), Color(now, life, 0, 6))
func tele_cone(pos: Vector3, yaw: float, r: float, half: float, life: float) -> void: pos.y = ground.height(pos.x, pos.z); L.tele.put(Transform3D((Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(r * 2, 4.0, r * 2))), pos), Color(7 / 16.0, 1.0, half / PI, 1.0), Color(now, life, 0, 8))
func tele_lane(pos: Vector3, yaw: float, w: float, len_: float, life: float) -> void: var c := pos + Vector3(sin(yaw), 0, cos(yaw)) * len_ * 0.5; c.y = ground.height(c.x, c.z); L.tele.put(Transform3D((Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3(w, 5.0, len_))), c), Color(7 / 16.0, 1.0, 0.0, 1.0), Color(now, life, 0, 7))

func light(pos: Vector3, col: Color, energy: float, rng: float, life: float) -> void:
	if quality == 0 or (rig and pos.distance_squared_to(rig.focus) > 1200.0): return
	var o := lights[li]; li = (li + 1) % lights.size(); o.visible = true; o.position = pos; o.light_color = col; o.omni_range = rng; o.set_meta("e", energy); o.set_meta("t", life); o.set_meta("l", life); o.light_energy = energy * (1.0 - 0.85 * shown)
func shock(pos: Vector3, strength: float, speed := 0.9) -> void:
	if quality > 0 and rig and not rig.cam.is_position_behind(pos): shocks.append({"p": pos, "a": 0.0, "s": strength, "v": speed}); if shocks.size() > 4: shocks.pop_front()

## Ribbon trails: obtain a slot, feed it points, release it to let it fade.
func ribbon(elem: String, width: float, inten := 1.0) -> Dictionary: var r := {"e": Recipes.RAMP[elem] / 16.0, "w": width, "i": inten, "pts": PackedVector3Array(), "live": true, "f": 1.0, "s": randf(), "acc": 0.0}; ribbons.append(r); return r
func _ribbons(dt: float) -> void:
	rib_mesh.clear_surfaces(); if ribbons.is_empty() or rig == null: return
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var c := PackedColorArray(); var ix := PackedInt32Array(); var cp := rig.cam.global_position; var i := ribbons.size() - 1
	while i >= 0:
		var r := ribbons[i]; i -= 1
		if not r.live:
			r.f -= dt * 4.0
			if r.f <= 0.0: ribbons.erase(r); continue
		var P: PackedVector3Array = r.pts; var n := P.size(); if n < 2: continue
		var o := v.size()
		for k in n:
			var p := P[k]; var t := (P[k - 1] - p) if k > 0 else (p - P[1]); var s := t.cross(cp - p).normalized() * float(r.w) * (1.0 - 0.55 * k / float(n)); var u := k / float(n - 1); var col := Color(r.e, r.s, float(r.i) * 0.5, r.f)
			v.append(p + s); v.append(p - s); uv.append(Vector2(u, 0)); uv.append(Vector2(u, 1)); c.append(col); c.append(col)
			if k < n - 1: var b := o + k * 2; ix.append_array([b, b + 1, b + 3, b, b + 3, b + 2])
	if v.is_empty(): return
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_INDEX] = ix; rib_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
static func feed(r: Dictionary, p: Vector3) -> void:
	var P: PackedVector3Array = r.pts
	if P.size() < 2 or P[1].distance_squared_to(p) > 0.09: P.insert(0, p)
	else: P[0] = p
	if P.size() > RB: P.resize(RB)
	r.pts = P

func tick(dt: float) -> void:
	now += dt; crowd *= exp(-dt * 3.0); shown = lerpf(shown, load_(), 1.0 - exp(-dt * 5.0)); RenderingServer.global_shader_parameter_set("fx_crowd", shown)
	# past a full screen, more magic means each piece of it gets quieter: the sum stays about the same
	over = lerpf(over, clampf(60.0 / maxf(crowd, 1.0), 0.22, 1.0), 1.0 - exp(-dt * 5.0)); RenderingServer.global_shader_parameter_set("fx_own", float(Settings.g("own_fx")) * over); RenderingServer.global_shader_parameter_set("fx_time", now)
	for o in lights:
		if o.visible: var l: float = o.get_meta("l") - dt; o.set_meta("l", l); o.visible = l > 0.0; o.light_energy = float(o.get_meta("e")) * (1.0 - 0.85 * shown) * pow(maxf(l, 0.0) / float(o.get_meta("t")), 1.4)
	_ribbons(dt); hurt = move_toward(hurt, 0.0, dt * 2.4); flash = move_toward(flash, 0.0, dt * 2.6)
	if grade:
		var S := []; S.resize(4); S.fill(Vector4.ZERO); var k := 0; var keep: Array[Dictionary] = []; var vs := get_viewport().get_visible_rect().size
		for s in shocks:
			s.a += dt * s.v
			if s.a < 0.55: keep.append(s); var q := rig.cam.unproject_position(s.p) / vs; S[k] = Vector4(q.x, q.y, s.a, s.s * (1.0 - s.a / 0.55)); k += 1
		shocks = keep; grade.set_shader_parameter("shocks", S); grade.set_shader_parameter("hurt", hurt); grade.set_shader_parameter("flash", flash)
