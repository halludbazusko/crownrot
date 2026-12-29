class_name Projectiles extends Node3D
## All projectiles, friendly and hostile. Flat objects, batched rendering, collisions through the enemy grid.
class P:
	var pos: Vector3; var vel: Vector3; var age := 0.0; var life := 2.0; var rad := 0.4; var dmg := 1.0; var elem := "fire"; var ramp := 0; var mode := 0; var solid := -1; var size := 0.4; var tail := 1.6; var inten := 1.2
	var pierce := 0; var hits := {}; var hostile := false; var home := 0.0; var target: RefCounted; var boom := 0.0; var kind := 0; var src: RefCounted; var kb := 1.0; var rib := {}; var seed := 0.0; var h := 1.0; var ang := 0.0; var orbit := 0.0; var spin := 0.0; var turn := 0.0; var accel := 0.0; var boomer := 0; var tgt := Vector3.ZERO; var rehit := 0.0; var dead := false; var pull := 0.0; var recipe := ""; var data := 0.0; var ret := 0.0
enum { STRAIGHT, HOMING, BOOMERANG, ORB, FALL, ORBIT }
const COMET := 700; const THREAT := 440; const SOLID := 220
var game: Node; var list: Array[P] = []; var comet: MultiMesh; var threat: MultiMesh; var hb := PackedFloat32Array(); var solids: Array[MultiMesh] = []; var cb := PackedFloat32Array(); var sb: Array[PackedFloat32Array] = []; var hostile_n := 0

func _ready() -> void:
	var cm := FxLayer.quads(2); comet = _mm(cm, "comet", COMET, 1)
	# FxLayer.quads ids are 0 and .5; the comet shader needs 0 and 1
	var a := cm.surface_get_arrays(0); var u: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2]
	for i in u.size(): u[i].x = 1.0 if u[i].x > 0.1 else 0.0
	a[Mesh.ARRAY_TEX_UV2] = u; cm.clear_surfaces(); cm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); cb.resize(COMET * 20)
	threat = _mm(cm, "comet", THREAT, 12); hb.resize(THREAT * 20)      # enemy shots are drawn last, over every effect of the hero's own
	for m: Mesh in [_lay(FxLayer.crystal(6, 1.0, 0.45)), FxLayer.sword(), FxLayer.crescent()]: solids.append(_mm(m, "solid", SOLID, 0)); var b := PackedFloat32Array(); b.resize(SOLID * 20); sb.append(b)

func _lay(m: ArrayMesh) -> ArrayMesh:   # crystals are modelled upright; projectiles fly along +Z
	var st := SurfaceTool.new(); st.append_from(m, 0, Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3.ZERO)); return st.commit()
func _mm(m: Mesh, sh: String, n: int, prio: int) -> MultiMesh:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m; mm.instance_count = n; mm.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; var mt := Assets.shader_mat("res://shaders/vfx/%s.gdshader" % sh); mt.render_priority = prio; mi.material_override = mt; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(Vector3(-200, -60, -200), Vector3(400, 160, 400)); add_child(mi); return mm

func add(p: P) -> P:
	if p.hostile:
		if hostile_n > 420: return p
		hostile_n += 1
	p.ramp = Recipes.RAMP[p.elem]; p.seed = randf() * 9.0; list.append(p); return p

func clear_hostile() -> void:
	for p in list:
		if p.hostile and not p.dead: p.dead = true; game.fx.play("im_dark", p.pos, 0.6, "hostile")

static func write(b: PackedFloat32Array, o: int, x: Vector3, y: Vector3, z: Vector3, p: Vector3, c0: float, c1: float, c2: float, c3: float, d0: float, d1: float, d2: float, d3: float) -> void:
	b[o] = x.x; b[o + 1] = y.x; b[o + 2] = z.x; b[o + 3] = p.x; b[o + 4] = x.y; b[o + 5] = y.y; b[o + 6] = z.y; b[o + 7] = p.y; b[o + 8] = x.z; b[o + 9] = y.z; b[o + 10] = z.z; b[o + 11] = p.z
	b[o + 12] = c0; b[o + 13] = c1; b[o + 14] = c2; b[o + 15] = c3; b[o + 16] = d0; b[o + 17] = d1; b[o + 18] = d2; b[o + 19] = d3

func tick(dt: float) -> void:
	var soft: float = 1.0 - 0.55 * game.fx.load_()      # the hero's own shots thin out as the picture fills; enemy shots never do
	var en: Enemies = game.enemies; var gr: Ground = game.ground; var pl: Player = game.player; var pp := pl.pos; var n := 0; var hn := 0; var ns := [0, 0, 0]; var out: Array[P] = []; hostile_n = 0
	for p in list:
		if p.dead: _release(p); continue
		p.age += dt
		match p.kind:
			HOMING:
				if p.target == null or p.target.hp <= 0.0: p.target = en.nearest(p.pos, 16.0, p.hits)
				if p.target: var w: Vector3 = p.target.pos - p.pos; w.y = 0; var sp := p.vel.length(); p.vel = (p.vel.normalized().slerp(w.normalized(), minf(1.0, p.home * dt * (0.5 + p.age * 1.6))) if w.length_squared() > 0.01 and p.vel.normalized().dot(w.normalized()) > -0.98 else p.vel.rotated(Vector3.UP, dt * 4.0).normalized()) * sp
			BOOMERANG:
				if p.boomer == 0 and p.age > p.data: p.boomer = 1; p.hits.clear()
				if p.boomer == 1:
					var w := pp - p.pos; w.y = 0; p.vel = p.vel.lerp(w.normalized() * p.vel.length() if w.length() > 0.1 else p.vel, minf(1.0, dt * 7.0)).normalized() * minf(p.vel.length() + dt * 14.0, 26.0)
					if w.length() < 1.2: p.dead = true
			FALL:
				p.pos += p.vel * dt
				if p.pos.y <= p.tgt.y + 0.3: p.pos = p.tgt; _burst(p); p.dead = true
			ORBIT:
				p.ang += p.spin * dt; var r := p.orbit * minf(1.0, p.age * 3.0) * minf(1.0, (p.life - p.age) * 3.0 + 0.05); var q := pp + Vector3(cos(p.ang) * r, 0, sin(p.ang) * r); p.vel = Vector3(-sin(p.ang), 0, cos(p.ang)) * p.spin * maxf(r, 0.1); p.pos = Vector3(q.x, gr.height(q.x, q.z) + p.h, q.z)
		if p.kind != FALL and p.kind != ORBIT:
			if p.accel != 0.0: p.vel += p.vel.normalized() * p.accel * dt
			if p.turn != 0.0: p.vel = p.vel.rotated(Vector3.UP, p.turn * dt)
			var go := dt if p.ret <= 0.0 else dt * cos(PI * p.age / p.ret); p.pos.x += p.vel.x * go; p.pos.z += p.vel.z * go; p.pos.y = lerpf(p.pos.y, gr.height(p.pos.x, p.pos.z) + p.h, minf(1.0, dt * 9.0))
		if p.age >= p.life and not p.dead:
			p.dead = true
			if p.boom > 0.0: _burst(p)
			elif p.hostile: game.fx.play("im_dark", p.pos, 0.45, "hostile")
		if p.hostile:
			hostile_n += 1; var dx := p.pos.x - pp.x; var dz := p.pos.z - pp.z; var rr := p.rad + 0.34
			if dx * dx + dz * dz < rr * rr and pl.air < 1.25:
				if not pl.invuln(): pl.hurt(p.dmg, p.pos); p.dead = true; game.fx.play("im_dark", p.pos, 0.8, "hostile")
			elif gr.blocked(Vector2(p.pos.x, p.pos.z), 0.0): p.dead = true; game.fx.play("im_dark", p.pos, 0.5, "hostile")
		elif p.kind != FALL and not p.dead: _collide(p, en, dt)
		if p.dead: _release(p); continue
		out.append(p)
		# ---- render
		var sc := minf(1.0, p.age * 12.0) if p.kind != FALL else 1.0; var f := p.vel.normalized() if p.vel.length_squared() > 0.001 else Vector3.BACK
		if p.solid >= 0 and ns[p.solid] < SOLID:
			var x := Vector3.UP.cross(f).normalized() if absf(f.y) < 0.98 else Vector3.RIGHT; var y := f.cross(x); var s := p.size * sc
			if p.kind == BOOMERANG: x = x.rotated(Vector3.UP, p.age * 17.0); f = f.rotated(Vector3.UP, p.age * 17.0)
			write(sb[p.solid], ns[p.solid] * 20, x * s, y * s, f * s, p.pos, p.ramp / 16.0, p.inten, 1.0, minf(1.0, (p.life - p.age) * 6.0) * (1.0 if p.hostile else soft), p.seed, float(p.solid), p.age, 0.0); ns[p.solid] += 1
		if p.hostile and p.mode >= 0 and hn < THREAT:
			var s := p.size * sc * 1.08; write(hb, hn * 20, Vector3(s, 0, 0), Vector3(0, s, 0), f * p.tail * minf(1.0, p.age * 7.0 + 0.1), p.pos, p.ramp / 16.0, 1.3, 1.0, 1.0, p.seed, float(p.mode), p.age, 0.0); hn += 1
		elif not p.hostile and p.mode >= 0 and n < COMET:
			var s := p.size * sc * (1.0 if p.solid < 0 else 0.62); var br := p.inten
			write(cb, n * 20, Vector3(s, 0, 0), Vector3(0, s, 0), f * p.tail * minf(1.0, p.age * 7.0 + 0.1), p.pos, p.ramp / 16.0, br, 1.0, soft, p.seed, float(p.mode), p.age, 0.0); n += 1
		if not p.rib.is_empty(): Vfx.feed(p.rib, p.pos)
	list = out; comet.visible_instance_count = n
	if n > 0: comet.buffer = cb
	threat.visible_instance_count = hn
	if hn > 0: threat.buffer = hb
	for i in 3:
		solids[i].visible_instance_count = ns[i]
		if ns[i] > 0: solids[i].buffer = sb[i]

func _release(p: P) -> void: if not p.rib.is_empty(): p.rib.live = false; p.rib = {}

func _collide(p: P, en: Enemies, dt: float) -> void:
	if p.pull > 0.0:
		for e: Enemies.E in en.around(p.pos, p.pull):
			if not e.heavy: var w := p.pos - e.pos; w.y = 0; var d := w.length(); if d > 0.3: e.kbx += w.x / d * dt * 34.0; e.kbz += w.z / d * dt * 34.0
	for e: Enemies.E in en.around(p.pos, p.rad):
		if p.hits.has(e.id):
			if p.rehit <= 0.0 or p.age - float(p.hits[e.id]) < p.rehit: continue
		p.hits[e.id] = p.age; var d := e.pos - p.pos; d.y = 0; var dir := (p.vel.normalized() * 0.7 + d.normalized() * 0.5)
		game.weapons.strike(e, p.dmg, p.elem, p.src, dir, p.kb, p.pos.lerp(e.pos + Vector3.UP, 0.5))
		if p.boom > 0.0 and p.kind != ORB: _burst(p); p.dead = true; return
		if p.kind == ORB or p.kind == ORBIT or p.kind == BOOMERANG: continue
		p.pierce -= 1
		if p.pierce < 0:
			p.dead = true
			if p.recipe != "": game.fx.play(p.recipe, p.pos, p.size * 1.6, p.elem)
			return
	if p.kind != ORBIT and p.kind != BOOMERANG and p.kind != ORB and game.ground.blocked(Vector2(p.pos.x, p.pos.z), -0.1):
		if p.boom > 0.0: _burst(p)
		else: game.fx.play("im_" + p.elem, p.pos, 0.8, p.elem)
		p.dead = true

func _burst(p: P) -> void: game.weapons.explode(p.pos, p.boom, p.dmg * (1.0 if p.kind != ORB else 2.2), p.elem, p.src, p.recipe)
