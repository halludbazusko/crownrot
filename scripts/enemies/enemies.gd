class_name Enemies extends Node3D
## The swarm. Every enemy is a plain object advanced by one loop; no nodes, no physics bodies.
class E:
	var id := 0; var key := ""; var d: Dictionary; var sp: Species; var ai := ""; var pos: Vector3; var yaw := 0.0; var hp := 1.0; var maxhp := 1.0; var r := 0.4; var h := 1.6; var scale := 1.0; var speed := 2.0; var dmg := 5.0; var armor := 0.0; var xp := 1.0; var kbr := 1.0
	var state := 0; var t := 0.0; var anim := 0.0; var did := false; var cd := 0.0; var ang := 0.0; var flash := -1.0; var kbx := 0.0; var kbz := 0.0; var heavy := false; var elite := false; var affix := ""; var boss: Node = null; var sepx := 0.0; var sepz := 0.0; var aim := Vector3.ZERO; var tilt := 0.0; var hasted := 0.0
	var burn_t := 0.0; var burn_d := 0.0; var chill := 0.0; var frozen := 0.0; var shock := 0.0; var hex := 0.0; var brand := 0.0; var brand_d := 0.0; var poison := 0; var poison_t := 0.0; var poison_d := 0.0; var tick := 0.0; var immune := 0.0; var last := ""; var guard := 1.0; var n := 0; var fall := false
enum { RISE, MOVE, ATTACK, DYING }
const CELL := 3.0
var game: Node; var list: Array[E] = []; var alive := 0; var species := {}; var grid := {}; var next_id := 1; var parity := 0; var kills := 0; var hp_scale := 1.0; var dmg_scale := 1.0; var spd_scale := 1.0; var corpses := 0; var big := 1.75; var line_t := 0.0

func _ready() -> void:
	pass
## Bake the creatures of one map and let the last map's go.
func cast_for(foes: Array, rim: Color, rim_k := 1.0) -> void:
	for k in species: species[k].node.queue_free()
	species = {}; list.clear(); grid.clear(); alive = 0; corpses = 0; big = 1.75
	for k in foes: species[k] = Species.bake("res://assets/enemies/%s.glb" % DB.enemies[k].model, self); species[k].mat.set_shader_parameter("rim_col", rim); species[k].mat.set_shader_parameter("rim", rim_k)

func _key(x: float, z: float) -> int: return (floori(x / CELL) + 512) * 1024 + floori(z / CELL) + 512

func spawn(k: String, p: Vector3, elite := false) -> E:
	var d: Dictionary = DB.enemies[k]; var e := E.new(); e.id = next_id; next_id += 1; e.key = k; e.d = d; e.sp = species[k]; e.ai = d.ai; var q: Vector2 = game.ground.resolve(Vector2(p.x, p.z), d.r); e.pos = Vector3(q.x, game.ground.height(q.x, q.y), q.y)
	e.maxhp = d.hp * hp_scale; e.r = d.r; e.h = d.h; e.scale = d.scale * randf_range(0.93, 1.07); e.speed = d.speed * spd_scale * randf_range(0.88, 1.12); e.dmg = d.dmg * dmg_scale; e.armor = d.get("armor", 0.0); e.xp = d.xp; e.kbr = d.kb; e.heavy = d.get("heavy", false); e.anim = randf() * 40.0; e.ang = randf() * TAU; e.cd = randf_range(0.2, 1.2)
	if elite:
		var t: Dictionary = DB.tuning.elite; e.elite = true; e.maxhp *= t.hp; e.scale *= t.scale; e.r *= t.scale; e.h *= t.scale; e.dmg *= t.damage; e.xp += t.xp; e.kbr *= 0.2; e.heavy = true; e.affix = (["swift", "volatile", "commander"] + game.map.get("affixes", [])).pick_random()
		if e.affix == "swift": e.speed *= 1.35
		game.fx.play("elite", e.pos, 1.0, "hostile"); Sfx.at("elite", e.pos)
	elif randf() < 0.35: game.fx.play("spawn", e.pos, 0.8, "hostile")
	e.hp = e.maxhp; var w: Vector3 = game.player.pos - e.pos; e.yaw = atan2(w.x, w.z); list.append(e); alive += 1; return e

func add_boss(b: Node, d: Dictionary, p: Vector3) -> E:
	var e := E.new(); e.id = next_id; next_id += 1; e.key = "boss"; e.d = d; e.boss = b; e.pos = p; e.maxhp = d.hp; e.hp = d.hp; e.r = d.r; e.h = d.h; e.heavy = true; e.kbr = 0.0; e.state = MOVE; big = maxf(big, e.r + 0.4); list.append(e); return e

# ---------------------------------------------------------------- queries
func around(p: Vector3, r: float) -> Array[E]:
	var out: Array[E] = []; var m := r + big
	for i in range(floori((p.x - m) / CELL), floori((p.x + m) / CELL) + 1):
		for j in range(floori((p.z - m) / CELL), floori((p.z + m) / CELL) + 1):
			var c: Variant = grid.get((i + 512) * 1024 + j + 512)
			if c == null: continue
			for e: E in c:
				var dx := e.pos.x - p.x; var dz := e.pos.z - p.z; var q := r + e.r
				if e.hp > 0.0 and dx * dx + dz * dz < q * q: out.append(e)
	return out

func nearest(p: Vector3, r: float, skip: Variant = null) -> E:
	var best: E = null; var bd := r * r
	for e in list:
		if e.hp <= 0.0 or e.state == RISE or (skip != null and skip.has(e.id)): continue
		var dx := e.pos.x - p.x; var dz := e.pos.z - p.z; var q := dx * dx + dz * dz
		if q < bd: bd = q; best = e
	return best

func some(p: Vector3, r: float, n: int) -> Array[E]:
	var c: Array[E] = []
	for e in list:
		if e.hp > 0.0 and e.state != RISE and absf(e.pos.x - p.x) < r and absf(e.pos.z - p.z) < r: c.append(e)
	c.shuffle(); return c.slice(0, n)

func densest(p: Vector3, r: float, size: float) -> Vector3:
	var best := Vector3.INF; var bn := -1
	for e in some(p, r, 7):
		var k := around(e.pos, size).size() + (12 if e.elite or e.boss else 0)
		if k > bn: bn = k; best = e.pos
	return best

# ---------------------------------------------------------------- damage
func hit(e: E, amount: float, dir: Vector3, kb: float) -> bool:
	if e.hp <= 0.0 or e.immune > 0.0: return false
	amount = maxf(amount - e.armor, amount * 0.25) * e.guard; e.hp -= amount; e.flash = 1.0 if e.flash <= -1.0 else e.flash; game.st.damage += amount
	if e.boss: e.boss.on_hit(amount)
	if kb > 0.0 and e.kbr > 0.0: var k := kb * e.kbr; e.kbx += dir.x * k; e.kbz += dir.z * k
	if e.hp <= 0.0: _die(e, dir); return true
	return false

func _die(e: E, dir: Vector3) -> void:
	if e.boss: e.boss.on_death(); return
	alive -= 1; kills += 1; game.st.kills += 1; e.state = DYING; e.t = 0.0; e.yaw = atan2(-dir.x, -dir.z) if dir.length_squared() > 0.01 else e.yaw; e.kbx *= 1.5; e.kbz *= 1.5; corpses += 1
	var c := e.pos + Vector3.UP * e.h * 0.5; game.fx.play(e.d.death, c, 1.0 + (0.9 if e.elite else 0.0), "hostile"); Sfx.at(e.d.snd, e.pos)
	game.pickups.drop(e.pos, e.xp); game.weapons.on_kill(e, c)
	if e.ai == "burst" and not e.did: game.later(0.12, _spore.bind(e.pos, 3.0, false, 0.0))
	if e.d.has("spill"): game.world.pool(e.pos, float(e.d.spill), 6.0); for i in 5: var a := i * TAU / 5.0 + e.yaw; game.world.lob(e.pos + Vector3.UP * 1.6, e.pos + Vector3(cos(a), 0, sin(a)) * 4.6, 1.6, 0.9, e.dmg * 0.6, 4.5, 0.8)
	if e.elite:
		if e.affix == "molten": for i in 5: game.world.pool(e.pos + Vector3(cos(i * TAU / 5), 0, sin(i * TAU / 5)) * 2.2, 1.5, 7.0)
		if e.affix == "thorned": for i in 5: game.world.briar(e.pos + Vector3(cos(i * TAU / 5), 0, sin(i * TAU / 5)) * 2.4, 1.5, 0.9, 9.0)
		if e.affix == "hollow": game.world.hole(e.pos, 3.4, 0.9, 6.0)
		game.pickups.drop_heal(e.pos); game.fx.shock(c, 0.03); game.rig.shake(0.35)
		if e.affix == "volatile": game.fx.tele_circle(e.pos, 3.6, 0.9); game.later(0.9, _volatile.bind(e.pos, e.dmg))

func _volatile(p: Vector3, dmg: float) -> void:
	game.fx.play("ex_meteor", p, 2.0, "hostile"); Sfx.at("fire_boom", p); if game.player.pos.distance_to(p) < 3.7: game.player.hurt(dmg, p)

## A sporecap going off. By its own choice it hurts everyone; cut down first, it only hurts its friends.
func _spore(p: Vector3, r: float, wild: bool, dmg: float) -> void:
	game.fx.play("ex_poison", p + Vector3.UP * 0.5, r * (0.62 if wild else 0.42), "hostile" if wild else "poison"); Sfx.at("spore_pop", p, 0.8 if wild else 1.2)
	if wild: game.fx.play("ex_royal", p + Vector3.UP * 0.3, r * 0.34, "hostile"); game.rig.shake(0.2); if Vector2(game.player.pos.x - p.x, game.player.pos.z - p.z).length() < r + 0.1: game.player.hurt(dmg, p)
	for o in around(p, r): if not o.boss: game.weapons.raw(o, o.maxhp * ((0.45 if wild else 0.22) if not o.heavy else 0.05), "poison")

# ---------------------------------------------------------------- simulation
func tick(dt: float) -> void:
	grid.clear(); parity = (parity + 1) % 3
	for e in list:
		if e.hp <= 0.0: continue
		var k := _key(e.pos.x, e.pos.z)
		if not grid.has(k): grid[k] = [] as Array[E]
		grid[k].append(e)
	var pl: Player = game.player; var pp := pl.pos; var gr: Ground = game.ground; var out: Array[E] = []; var rm := 0
	for e in list:
		if e.boss:
			e.immune = maxf(0.0, e.immune - dt)
			if e.hp > 0.0: _status(e, dt); e.flash = maxf(-1.0, e.flash - dt * 7.0); out.append(e)
			elif e.boss.keep(): out.append(e)
			continue
		if e.state == DYING:
			e.t += dt; e.pos.x += e.kbx * dt; e.pos.z += e.kbz * dt; e.kbx *= exp(-dt * 6.0); e.kbz *= exp(-dt * 6.0); var c: Vector2i = e.sp.clips.death; var f := mini(int(e.t * 38.0), c.y - 1); var dis := clampf((e.t - 0.75) / 0.55, 0.0, 1.0)
			e.pos.y = gr.height(e.pos.x, e.pos.z) + e.tilt * maxf(0.0, 1.0 - e.t * 3.0) - (15.0 * e.t * e.t if e.fall else 0.0)
			if e.t < 1.3: e.sp.push(e.pos, e.yaw, e.scale, c.x + f, maxf(0.0, 0.8 - e.t * 6.0), 10.0 if e.elite else 0.0, dis); out.append(e)
			else: corpses -= 1
			continue
		var w := pp - e.pos; w.y = 0; var dist := w.length()
		if dist > 46.0: var q: Vector3 = game.director.ring_point(27.0); e.pos = q; e.state = RISE; e.t = 0.0; w = pp - e.pos; dist = w.length()
		if e.burn_t > 0.0 or e.chill > 0.0 or e.frozen > 0.0 or e.shock > 0.0 or e.hex > 0.0 or e.brand > 0.0 or e.poison > 0: _status(e, dt)
		if e.hp <= 0.0: out.append(e); continue
		var slow := (1.0 - e.chill * 0.6) * (0.0 if e.frozen > 0.0 else 1.0); var ed := dt * slow * (1.3 if e.hasted > 0.0 else 1.0); e.hasted -= dt; e.t += ed; e.cd -= ed; e.flash = maxf(-1.0, e.flash - dt * 8.0); e.tilt = 0.0
		var dir := w / maxf(dist, 0.001); var mv := Vector3.ZERO; var row := 0; var c_m: Vector2i = e.sp.clips.move; e.guard = 0.4 if e.ai == "burrow" and (e.state == MOVE or (e.state == ATTACK and e.t < 0.7)) else 1.0
		if e.state == RISE:
			row = c_m.x; e.tilt = -(1.0 - minf(1.0, e.t / 0.55)) * e.h * 0.9
			if e.t > 0.55: e.state = MOVE; e.t = 0.0
		elif e.state == MOVE:
			mv = _think(e, dir, dist, ed); e.anim += ed * 30.0 * float(e.d.gait) * (e.speed / float(e.d.speed)); row = c_m.x + int(e.anim) % c_m.y
			if mv.length_squared() > 0.01: e.yaw = lerp_angle(e.yaw, atan2(mv.x, mv.z) if e.ai != "caster" and e.ai != "spew" and e.ai != "gazer" else atan2(dir.x, dir.z), minf(1.0, dt * 9.0))
			else: e.yaw = lerp_angle(e.yaw, atan2(dir.x, dir.z), minf(1.0, dt * 9.0))
		else:
			var c: Vector2i = e.sp.clips.attack; mv = _attack(e, dir, dist, ed); var tail: float = e.d.get("dash", 0.45); row = c.x + mini(int(e.t * c.y / (float(e.d.windup) + tail)), c.y - 1)
			if e.t > float(e.d.windup) + tail:
				e.state = MOVE; e.t = 0.0; e.cd = randf_range(float(e.d.rest), float(e.d.rest) * 1.6) if e.d.has("rest") else randf_range(0.5, 1.1) if e.ai != "caster" else randf_range(1.8, 3.0)
				if e.ai == "burst": e.did = true; hit(e, e.hp + e.armor + 1.0, Vector3.ZERO, 0.0)
		if dist < e.r + 0.42 and e.guard >= 1.0 and e.state != RISE and e.frozen <= 0.0 and not pl.invuln(): pl.hurt(e.dmg * 0.55, e.pos, 0.0 if e.heavy or e.elite or e.d.has("fly") else 1.0)      # bodies are dangerous too
		# separation, one third of the crowd per frame
		if (e.id + parity) % 3 == 0:
			e.sepx = 0.0; e.sepz = 0.0; var g: Variant = grid.get(_key(e.pos.x, e.pos.z)); var cnt := 0
			for o: E in g if g != null else []:
				if o == e: continue
				var dx := e.pos.x - o.pos.x; var dz := e.pos.z - o.pos.z; var m := e.r + o.r + 0.12; var q := dx * dx + dz * dz
				if q < m * m and q > 0.0001: var l := sqrt(q); var k := (m - l) / l * (0.35 if e.heavy and not o.heavy else 1.0); e.sepx += dx * k; e.sepz += dz * k
				cnt += 1; if cnt > 9: break
		var s := e.speed * slow; var nx := e.pos.x + (mv.x * s + e.kbx) * dt + e.sepx * minf(1.0, dt * 7.0); var nz := e.pos.z + (mv.z * s + e.kbz) * dt + e.sepz * minf(1.0, dt * 7.0); var df := exp(-dt * 7.0); e.kbx *= df; e.kbz *= df
		if not e.d.has("fly"): var q := gr.resolve(Vector2(nx, nz), e.r * 0.8); if (q.x - nx) * (q.x - nx) + (q.y - nz) * (q.y - nz) > 0.00001 and e.state == MOVE: var side := 1.0 if e.id % 2 else -1.0; q += Vector2(-dir.z, dir.x) * side * s * dt * 0.9; nx = q.x; nz = q.y
		e.pos.x = nx; e.pos.z = nz; e.pos.y = gr.height(nx, nz)
		var st := 3.0 if e.frozen > 0.0 else 1.0 if e.burn_t > 0.0 else 5.0 if e.hex > 0.0 else 4.0 if e.shock > 0.0 else 6.0 if e.brand > 0.0 else 7.0 if e.poison > 0 else 2.0 if e.chill > 0.08 else 0.0
		var y := e.tilt if e.state == RISE else (float(e.d.get("fly", 0.0)) + 0.15 * sin(e.anim * 0.1)) if e.d.has("fly") else 0.0
		e.sp.push(Vector3(nx, e.pos.y + y, nz), e.yaw, e.scale, row, maxf(e.flash, 0.0) * 0.14, st + (10.0 if e.elite else 0.0), 0.0); out.append(e)
	list = out
	for k in species: species[k].flush()

func _think(e: E, dir: Vector3, dist: float, _dt: float) -> Vector3:
	var reach: float = float(e.d.reach) * (e.scale / float(e.d.scale))
	if e.affix == "commander" and int(e.t * 2.0) % 2 == 0: for o in around(e.pos, 6.0): o.hasted = 0.6
	match e.ai:
		"melee", "pike", "slam", "burst":
			if dist < reach + 0.2 and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			if dist < reach * 0.7: return Vector3.ZERO
			if dist > 5.0: var a := sin(e.ang + e.t * 0.7) * 0.32; return dir.rotated(Vector3.UP, a)     # weave, so a horde has texture
			return dir
		"lunge":
			if dist < float(e.d.get("leap", 6.5)) and dist > 2.0 and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			var side := 1.0 if e.id % 2 else -1.0
			return dir.rotated(Vector3.UP, side * (0.95 if dist < 8.0 else 0.35)) if e.cd > 0.0 else dir
		"flyer":
			if dist < 5.5 and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			var side := 1.0 if e.id % 2 else -1.0; return dir.rotated(Vector3.UP, side * clampf(1.9 - dist * 0.12, 0.2, 1.5))
		"burrow":
			if dist < float(e.d.leap) and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			if e.elite and int(e.t * 3.0) != int((e.t - _dt) * 3.0): game.fx.play("step", e.pos, 2.4, "smoke")
			return dir if e.cd <= 0.0 else dir.rotated(Vector3.UP, 1.2 if e.id % 2 else -1.2)
		"bomber":
			if dist < 12.0 and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			if dist < 9.0: return -dir.rotated(Vector3.UP, 0.9 if e.id % 2 else -0.9)
			return dir.rotated(Vector3.UP, (1.25 if e.id % 2 else -1.25) if dist < 14.0 else 0.2)
		"gazer":
			if dist < reach and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			if dist < 7.0: return -dir
			return dir if dist > 11.0 else dir.rotated(Vector3.UP, PI / 2 * (1.0 if e.id % 2 else -1.0)) * 0.7
		"blink":
			if dist < float(e.d.leap) and dist > 3.0 and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			return dir if dist > 6.0 else dir.rotated(Vector3.UP, PI / 2 * (1.0 if e.id % 2 else -1.0)) * 0.7
		"well":
			if dist < float(e.d.pull) * 0.8 and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			return dir if dist > 2.0 else Vector3.ZERO
		"spew":
			if dist < reach * 0.8 and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			if dist < 4.0: return -dir * 0.7
			return dir if dist > reach * 0.7 else Vector3.ZERO
		"caster":
			if dist < reach and e.cd <= 0.0: _begin(e, dir); return Vector3.ZERO
			if dist < 8.0: return -dir
			if dist > 12.0: return dir
			return dir.rotated(Vector3.UP, PI / 2 * (1.0 if e.id % 2 else -1.0)) * 0.6
	return dir

func _begin(e: E, dir: Vector3) -> void:
	if float(e.d.get("lane", 0.0)) >= 12.0 and not e.elite:      # the ones that cross the whole room take turns, so there is always somewhere to stand
		if game.now < line_t: e.cd = randf_range(0.25, 0.7); return
		line_t = game.now + 0.42
	if e.affix == "thorned" and randf() < 0.5: game.world.briar(e.pos + dir * 2.0, 1.5, 1.0, 8.0)
	if e.affix == "molten" and randf() < 0.6: game.world.lob(e.pos + Vector3.UP * 1.5, e.pos + dir * minf(6.0, e.pos.distance_to(game.player.pos)), 1.7, 1.0, e.dmg * 0.5, 5.0, 0.8)
	if e.affix == "hollow" and randf() < 0.5: game.world.hole(game.player.pos + game.player.vel * 0.4, 2.6, 1.2, 4.0)
	e.state = ATTACK; e.t = 0.0; e.n = 0; e.did = false; e.aim = dir; e.yaw = atan2(dir.x, dir.z); var k := e.scale / float(e.d.scale); var w: float = e.d.windup
	if e.ai == "slam":
		game.fx.tele_circle(e.pos + dir * 2.2 * k, float(e.d.reach) * k, w)
		if e.d.has("star"): for i in 5: var a := e.yaw + i * TAU / 5.0; game.fx.tele_lane(e.pos + Vector3(sin(a), 0, cos(a)) * 2.0 * k, a, 1.7 * k, float(e.d.star) * k, w + 0.35)
		if e.d.has("line"): game.fx.tele_lane(e.pos + dir * 4.5 * k, e.yaw, 2.0 * k, float(e.d.line) * k, w + 0.25)
	elif e.ai == "burrow":
		var pl: Player = game.player; e.aim = game.ground_at(pl.pos + pl.vel * 0.35); if e.aim.distance_to(e.pos) > 7.0: e.aim = game.ground_at(e.pos + dir * 7.0)
		game.fx.tele_circle(e.aim, float(e.d.reach) * k, w); Sfx.at("burrow", e.pos, 0.8)
	elif e.ai == "spew": game.fx.tele_cone(e.pos, e.yaw, float(e.d.reach) * k, 0.42, w); Sfx.at("telegraph", e.pos, 0.8)
	elif e.ai == "burst": game.fx.tele_circle(e.pos, float(e.d.blast) * k, w); Sfx.at("telegraph", e.pos, 1.3)
	elif e.ai == "pike": game.fx.tele_lane(e.pos, e.yaw, 0.9 * k, float(e.d.reach) * k + 0.5, w)
	elif e.ai == "lunge": game.fx.tele_lane(e.pos, e.yaw, float(e.d.get("wide", 1.0)) * k, float(e.d.get("lane", 6.0)), w)
	elif e.ai == "gazer":
		for a in ([-0.42, 0.0, 0.42] if e.elite else [0.0]): game.fx.tele_lane(e.pos, e.yaw + a, 1.1 * k, float(e.d.lane) * k, w)
		Sfx.at("gaze_charge", e.pos)
	elif e.ai == "blink": game.fx.play("im_dark", e.pos + Vector3.UP * 1.2, 1.4, "dark"); Sfx.at("fold", e.pos)
	elif e.ai == "well": game.fx.tele_circle(e.pos, float(e.d.reach) * k, float(e.d.hit)); game.world.swirl(e.pos, float(e.d.pull) * k, float(e.d.hit)); Sfx.at("well_open", e.pos, 1.3)
	elif e.ai == "caster": game.fx.play("ca_hostile", e.pos + Vector3.UP * 1.5 * k, 1.2, "hostile"); Sfx.at("telegraph", e.pos)
	elif e.d.get("tele", false) or e.elite: game.fx.tele_cone(e.pos, e.yaw, (float(e.d.reach) + 0.4) * k, 1.0, w)

func _attack(e: E, dir: Vector3, _dist: float, _dt: float) -> Vector3:
	var k := e.scale / float(e.d.scale); var w: float = e.d.windup; var pl: Player = game.player
	if e.ai == "lunge" or e.ai == "flyer":
		if e.t > w:
			var tail: float = e.d.get("dash", 0.45); var a := (e.t - w) / tail; if not e.did and Vector2(pl.pos.x - e.pos.x, pl.pos.z - e.pos.z).length() < float(e.d.reach) * k: e.did = true; pl.hurt(e.dmg, e.pos)
			return e.aim * (3.4 * (1.0 - a * a)) * (5.6 / maxf(e.speed, 0.1)) * (float(e.d.get("lane", 6.0)) / 6.0 * 0.45 / tail)
		if e.t < w * 0.6: e.aim = dir; e.yaw = atan2(dir.x, dir.z)
		return -e.aim * 0.25
	if e.ai == "bomber":        # one straight pass overhead, dropping fire
		if e.t > w and e.n < 5 and e.t > w + e.n * 0.19: e.n += 1; game.world.lob(e.pos + Vector3.UP * 2.0, e.pos + e.aim * 1.6, 1.35 * k, 0.75, e.dmg, 3.0 if e.elite else 0.0, 0.55)
		return e.aim * (13.0 / maxf(e.speed, 0.1)) * smoothstep(0.1, w, e.t)
	if e.ai == "burrow":        # slides under the mark, comes up through it, and then has to lie there
		if e.t < w * 0.85: var q := e.aim - e.pos; q.y = 0; return q.limit_length(1.0) * minf(14.0, q.length() * 9.0) / maxf(e.speed, 0.1)
		if not e.did and e.t >= float(e.d.hit): e.did = true; game.fx.play("erupt", e.pos, 1.8 * k, "hostile"); game.fx.play("magma", e.pos, 0.8 * k, "fire"); Sfx.at("burrow", e.pos, 1.2, 3); if Vector2(pl.pos.x - e.pos.x, pl.pos.z - e.pos.z).length() < float(e.d.reach) * k: pl.hurt(e.dmg, e.pos)
		if e.did and e.elite and e.n < 1: e.n = 1; for i in 6: game.world.lob(e.pos + Vector3.UP, e.pos + Vector3(cos(i * TAU / 6), 0, sin(i * TAU / 6)) * 5.0, 1.6, 0.9, e.dmg * 0.6, 4.0, 0.7)
		return Vector3.ZERO
	if e.ai == "spew":          # a held breath, swinging slowly after you
		if e.t > w and e.t < w + 1.3:
			e.aim = e.aim.slerp(dir, minf(1.0, _dt * (2.0 if e.elite else 1.15))).normalized() if e.aim.dot(dir) > -0.95 else e.aim; e.yaw = atan2(e.aim.x, e.aim.z)
			while e.t > w + e.n * 0.075:
				if e.n % 6 == 0: Sfx.at("flame_breath", e.pos, 1.0, 0.0)
				var a := 0.34 * sin(e.n * 2.4); var v: Vector3 = e.aim.rotated(Vector3.UP, a); e.n += 1; shoot(e.pos + Vector3.UP * 0.9 + e.aim * 0.9 * k, v * 11.5, e.dmg, 0.42, float(e.d.reach) * k / 11.5)
				game.fx.lick(e.pos + Vector3.UP * 0.8 + v * (1.4 + 0.9 * (e.n % 5)) * k, 0.7 * k, 0.45, 1.1)
		elif e.t < w * 0.5: e.aim = dir; e.yaw = atan2(dir.x, dir.z)
		return Vector3.ZERO
	if e.ai == "gazer":         # it looks at you down a line, and the line lights
		if e.t < w: return Vector3.ZERO
		if e.n == 0: e.n = 1; Sfx.at("gaze", e.pos); for a in ([-0.42, 0.0, 0.42] if e.elite else [0.0]): var f := e.aim.rotated(Vector3.UP, a); game.fx.ray(e.pos + Vector3.UP * 1.3 * k + f * 0.5, e.pos + Vector3.UP * 0.7 + f * float(e.d.lane) * k, 0.9 * k, "hostile", 0.48)
		if e.t < w + 0.42 and not e.did:
			var to := pl.pos - e.pos; to.y = 0
			for a in ([-0.42, 0.0, 0.42] if e.elite else [0.0]): var f := e.aim.rotated(Vector3.UP, a); var al := to.dot(f); if al > 0.0 and al < float(e.d.lane) * k and absf(to.cross(f).y) < 0.55 * k + 0.25 and not pl.invuln(): e.did = true; pl.hurt(e.dmg, e.pos)
		return Vector3.ZERO
	if e.ai == "blink":         # folds up here, opens behind you
		if e.n == 0 and e.t > 0.34:
			e.n = 1; var f := pl.forward(); var to: Vector3 = game.ground_at(pl.pos - f * 1.9 * k); if e.elite: to = game.ground_at(pl.pos + Vector3(cos(e.ang), 0, sin(e.ang)) * 1.9)
			if not game.world.gone(to): var q: Vector2 = game.ground.resolve(Vector2(to.x, to.z), e.r); e.pos = Vector3(q.x, to.y, q.y)
			e.immune = 0.3; var v := pl.pos - e.pos; v.y = 0; e.aim = v.normalized() if v.length() > 0.1 else f; e.yaw = atan2(e.aim.x, e.aim.z); game.fx.play("im_dark", e.pos + Vector3.UP * 1.2, 1.7, "dark"); game.fx.tele_cone(e.pos, e.yaw, (float(e.d.reach) + 0.4) * k, 1.0, float(e.d.hit) - e.t); Sfx.at("fold", e.pos, 1.35)
		if e.t > 0.6: e.immune = 0.0
	if e.ai == "well" and e.t < float(e.d.hit):
		var to := e.pos - pl.pos; to.y = 0; var l := to.length(); var R: float = float(e.d.pull) * k
		if l < R and l > 1.6 * k and pl.dodge_t <= 0.0 and not pl.dead and pl.control and not game.world.kept(pl.pos): var q: Vector2 = game.ground.resolve(Vector2(pl.pos.x, pl.pos.z) + Vector2(to.x, to.z) / l * _dt * 2.9 * smoothstep(0.0, 0.4, e.t), 0.42); pl.pos = game.ground_at(Vector3(q.x, 0, q.y))
		return Vector3.ZERO
	if not e.did and e.t >= float(e.d.hit):
		e.did = true; var to := pl.pos - e.pos; to.y = 0; var reach: float = float(e.d.reach) * k
		if e.ai == "caster": _cast(e, dir); return Vector3.ZERO
		if e.ai == "burst": _spore(e.pos, float(e.d.blast) * k, true, e.dmg); return Vector3.ZERO
		if e.ai == "well":
			game.fx.play("ex_abyss", e.pos + Vector3.UP, reach * 0.62, "hostile"); game.fx.decal(e.pos, Vector2.ONE * reach * 2.4, 0, 0, "hostile", 0.5, 1.6); game.fx.shock(e.pos + Vector3.UP, 0.05); Sfx.at("well_shut", e.pos, 0.9, 2); game.rig.shake(0.35)
			if to.length() < reach + 0.2: pl.hurt(e.dmg, e.pos)
			for i in (20 if e.elite else 12): shoot(e.pos + Vector3.UP, Vector3.BACK.rotated(Vector3.UP, i * TAU / (20.0 if e.elite else 12.0) + e.ang) * 5.6, e.dmg * 0.6, 0.36, 4.5)
			return Vector3.ZERO
		if e.ai == "slam":
			var c := e.pos + e.aim * 2.2 * k; game.fx.play("ex_royal", c, 1.5 * k, "fire"); Sfx.at("great_slam", c, 0.8); game.rig.shake(0.3); if Vector2(pl.pos.x - c.x, pl.pos.z - c.z).length() < reach + 0.2: pl.hurt(e.dmg, c)
			if e.d.has("star"): for i in 5: var a := e.yaw + i * TAU / 5.0; _split(e.pos + Vector3(sin(a), 0, cos(a)) * 2.0 * k, Vector3(sin(a), 0, cos(a)), float(e.d.star) * k, e.dmg * 0.7)
			if e.d.has("line"): _roots_line(e.pos + e.aim * 4.5 * k, e.aim, float(e.d.line) * k, e.dmg * 0.7)
		elif e.ai == "pike":
			var along := to.dot(e.aim); if along > -0.3 and along < reach + 0.6 and absf(to.cross(e.aim).y) < 0.75 * k: pl.hurt(e.dmg, e.pos)
		else:
			if e.d.get("tele", false): game.fx.arc(e.pos + Vector3.UP * 1.2, e.yaw, reach + 0.4, 2.0, "hostile", 0.22, 1.0); Sfx.at("boss_swing", e.pos, 1.5, -8)
			if to.length() < reach + 0.35 and (to.length() < 0.8 or to.normalized().dot(e.aim) > 0.35): pl.hurt(e.dmg, e.pos)
	return Vector3.ZERO

func shoot(p: Vector3, vel: Vector3, dmg: float, size := 0.34, life := 5.0, turn := 0.0, accel := 0.0) -> void:
	var q := Projectiles.P.new(); q.hostile = true; q.elem = "hostile"; q.mode = 8; q.pos = p; q.vel = vel; q.dmg = dmg; q.size = size; q.rad = size * 0.8; q.life = life; q.tail = 1.0; q.turn = turn; q.accel = accel; q.h = 1.0; game.shots.add(q)

func _halo(p: Vector3, vel: Vector3, dmg: float, ret: float) -> void:
	var q := Projectiles.P.new(); q.hostile = true; q.elem = "hostile"; q.mode = 8; q.pos = p; q.vel = vel; q.dmg = dmg; q.size = 0.36; q.rad = 0.29; q.life = ret; q.ret = ret; q.tail = 0.5; q.h = 1.0; game.shots.add(q)

## Roots that run out along a line already marked on the ground.
func _roots_line(o: Vector3, f: Vector3, len_: float, dmg: float) -> void:
	for i in int(len_ / 1.7):
		game.later(0.22 + i * 0.06, func() -> void: var p: Vector3 = game.ground_at(o + f * (0.8 + i * 1.7)); game.world.spike(p, randf_range(0.6, 0.85), 0.9, f * 0.3); game.fx.play("erupt", p, 0.7, "hostile"); if Vector2(game.player.pos.x - p.x, game.player.pos.z - p.z).length() < 1.25: game.player.hurt(dmg, p, Player.FLOOR))
	Sfx.at("root_rumble", o)

## The ground splitting outward from a stamp.
func _split(o: Vector3, f: Vector3, len_: float, dmg: float) -> void:
	game.fx.decal(game.ground_at(o + f * len_ * 0.5), Vector2(2.0, len_), atan2(f.x, f.z), 9, "fire", 1.6, 1.6)
	for i in int(len_ / 1.8):
		game.later(0.10 + i * 0.07, func() -> void: var p: Vector3 = game.ground_at(o + f * (0.9 + i * 1.8)); game.world.spike(p, randf_range(0.35, 0.55), 0.7, f * 0.25); game.fx.play("im_fire", p + Vector3.UP * 0.4, 1.6, "fire"); if Vector2(game.player.pos.x - p.x, game.player.pos.z - p.z).length() < 1.15: game.player.hurt(dmg, p, Player.FLOOR))

func _cast(e: E, dir: Vector3) -> void:
	if e.d.get("cast", "") == "lob":
		var pl: Player = game.player; var o := e.pos + Vector3.UP * 2.4; Sfx.at("fire_cast", e.pos, 0.7)
		if e.elite: for i in 8: game.world.lob(o, pl.pos + Vector3(cos(i * TAU / 8), 0, sin(i * TAU / 8)) * 5.2, 1.7, 1.25, e.dmg, 5.0, 0.8)
		var side := dir.cross(Vector3.UP); for i in 3: game.world.lob(o, pl.pos + pl.vel * 0.7 * float(i == 0) + side * (i - 1) * 3.6 * float(i != 0) + side * 3.6 * float(i == 1), 1.7, 1.15 + i * 0.12, e.dmg, 4.0, 0.8)
		return
	if e.d.get("cast", "") == "roots":
		var pl: Player = game.player; for i in 3: game.later(i * 0.32, func() -> void: if e.hp > 0.0 or i == 0: game.world.roots(pl.pos + pl.vel * (0.35 * i), 1.5, 0.85, e.dmg))
		if e.elite: for i in 9: game.world.roots(pl.pos + Vector3(cos(i * TAU / 9), 0, sin(i * TAU / 9)) * 5.0, 1.5, 1.3, e.dmg)
		return
	if e.d.get("cast", "") == "halo":        # goes out, stops, comes home
		Sfx.at("choir_note", e.pos, [1.0, 1.122, 1.335][e.id % 3], 0.0, 0.0); var m := 26 if e.elite else 14
		for i in m: if i % 7 > 1 or e.elite: _halo(e.pos + Vector3.UP * 1.3, Vector3.BACK.rotated(Vector3.UP, e.yaw + i * TAU / m) * 8.5, e.dmg, 3.4)
		if e.elite: game.later(0.7, func() -> void: if e.hp > 0.0: for i in m: _halo(e.pos + Vector3.UP * 1.3, Vector3.BACK.rotated(Vector3.UP, e.yaw + (i + 0.5) * TAU / m) * 5.6, e.dmg, 3.4))
		return
	var o := e.pos + Vector3.UP * 1.3 + dir * 0.6; Sfx.at("enemy_shot", e.pos); var sp := 6.6
	if e.elite:
		for i in 18: shoot(o, Vector3.BACK.rotated(Vector3.UP, i * TAU / 18.0) * 5.4, e.dmg, 0.38, 6.0, 0.35)
		game.later(0.35, func() -> void: if e.hp > 0.0: for i in 18: shoot(e.pos + Vector3.UP * 1.3, Vector3.BACK.rotated(Vector3.UP, (i + 0.5) * TAU / 18.0) * 5.4, e.dmg, 0.38, 6.0, -0.35))
	elif e.id % 3 == 0: for i in 5: shoot(o, dir.rotated(Vector3.UP, (i - 2) * 0.24) * sp, e.dmg)
	elif e.id % 3 == 1: for i in 3: game.later(i * 0.16, func() -> void: if e.hp > 0.0: shoot(e.pos + Vector3.UP * 1.3, (game.player.pos - e.pos).normalized() * sp * 1.25, e.dmg, 0.30))
	else: for i in 8: shoot(o, Vector3.BACK.rotated(Vector3.UP, i * TAU / 8.0 + e.ang) * sp * 0.8, e.dmg, 0.32, 4.0, 0.7)

func _status(e: E, dt: float) -> void:
	e.shock -= dt; e.hex -= dt
	if e.frozen > 0.0:
		e.frozen -= dt
		if e.frozen <= 0.0: e.chill = 0.2
	else: e.chill = maxf(0.0, e.chill - dt * 0.22)
	if e.brand > 0.0:
		e.brand -= dt
		if e.brand <= 0.0 and e.brand_d > 0.0: var a := e.brand_d; e.brand_d = 0.0; game.fx.play("im_holy", e.pos + Vector3.UP, 1.4, "holy"); game.weapons.raw(e, a, "holy")
	e.burn_t -= dt; e.poison_t -= dt
	if e.poison_t <= 0.0: e.poison = 0
	if e.burn_t > 0.0 or e.poison > 0:
		e.tick -= dt
		if e.tick <= 0.0:
			e.tick = 0.4
			if e.burn_t > 0.0 and e.hp > 0.0: game.weapons.raw(e, e.burn_d * 0.4, "fire")
			if e.poison > 0 and e.hp > 0.0: game.weapons.raw(e, e.poison_d * e.poison * 0.4, "poison")
