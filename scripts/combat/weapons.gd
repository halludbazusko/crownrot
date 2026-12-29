class_name Weapons extends Node
## Automatic weapons, hit resolution, status effects, synergies and boon triggers.
class W:
	var id := ""; var d: Dictionary; var level := 1; var cd := 0.0; var m := {}; var total := 0.0; var swing := 1.0; var mini_ := false

const BOOM := {"fire": "ex_fire", "lightning": "ex_thunder", "ice": "ex_ice", "dark": "ex_void", "holy": "ex_holy", "arcane": "ex_arcane", "steel": "ex_earth", "royal": "ex_royal", "poison": "ex_poison", "hostile": "ex_royal"}
const BOOM_SND := {"fire": "fire_boom", "lightning": "thunder", "ice": "ice_shatter", "dark": "dark_implode", "holy": "holy_beam", "arcane": "arcane_cast", "steel": "great_slam", "royal": "great_slam", "poison": "die_husk"}
var game: Node; var owned: Array[W] = []; var synergies := {}; var zones: Array[Dictionary] = []
var fx_budget := 0; var eye_t := 0.0; var wrath_t := 0.0; var break_n := 0; var ember: Array = []; var proc := W.new()

func _ready() -> void:
	proc.id = "proc"; proc.d = {"name": "Boons and synergies", "school": "none", "elem": "fire", "kb": 0}

# ---------------------------------------------------------------- inventory
func get_w(id: String) -> W:
	for w in owned:
		if w.id == id: return w
	return null

func give(id: String) -> W:
	var w := W.new(); w.id = id; w.d = DB.weapons[id]; w.cd = 0.25; owned.append(w); return w

func upgrade(id: String, mods: Array) -> void:
	var w := get_w(id); w.level += 1
	for q in mods: w.m[q[0]] = float(w.m.get(q[0], 0.0)) + float(q[1])

func evolve(from: String, to: String) -> void:
	var w := get_w(from); w.id = to; w.d = DB.weapons[to]; w.level = 1; w.cd = 0.6
	for k in w.m.keys(): w.m[k] = w.m[k] * 0.5     # half of the investment carries over into the new form
	if to == "event_horizon": w.m["count"] = 0.0
	game.on_evolve(w)

func affinity() -> Dictionary:
	var a := {}
	for w in owned:
		var v := 3 if w.d.has("from") or w.level >= 7 else 2 if w.level >= 4 else 1
		a[w.d.school] = a.get(w.d.school, 0) + v
	for b in game.st.boons:
		var e: String = DB.boons[b].elem
		if e in ["fire", "lightning", "ice", "holy", "dark"]: a[e] = a.get(e, 0) + 1
	return a

func check_synergies() -> void:
	var a := affinity()
	for s in DB.synergies:
		if synergies.has(s.id): continue
		var ok := true
		for k in s.needs:
			if a.get(k, 0) < int(s.needs[k]): ok = false
		if ok: synergies[s.id] = s; SaveData.discover(s.id); game.on_synergy(s)

func on_boon(id: String) -> void:
	if id == "ember_ring":
		for i in 3:
			var p := Projectiles.P.new(); p.kind = Projectiles.ORBIT; p.elem = "fire"; p.mode = 0; p.size = 0.42; p.rad = 0.8; p.tail = 1.7; p.orbit = 2.7; p.spin = 3.0; p.ang = i * TAU / 3.0; p.life = 1e9; p.dmg = 14.0; p.rehit = 0.45; p.src = proc; p.pierce = 999; p.h = 1.1; game.shots.add(p); ember.append(p)

# ---------------------------------------------------------------- derived numbers
## The Oathless hits harder the worse it goes.
func spite() -> float: return 1.0 + 0.30 * clampf(1.0 - game.player.hp / game.st.maxhp, 0.0, 1.0) if game.hero.trait.id == "spite" else 1.0
func dmg(w: W) -> float: return w.d.dmg * game.st.might * spite() * (1.0 + w.m.get("dmg", 0.0)) * (1.0 + 0.07 * (w.level - 1))
func area(w: W) -> float: return w.d.area * game.st.area * (1.0 + w.m.get("area", 0.0))
func cooldown(w: W) -> float: return w.d.cd / (game.st.haste * (1.0 + w.m.get("cd", 0.0)))
func speed(w: W) -> float: return w.d.speed * game.st.speed * (1.0 + w.m.get("speed", 0.0))
func dur(w: W) -> float: return w.d.dur * game.st.duration * (1.0 + w.m.get("dur", 0.0))
func count(w: W) -> int:
	var c: float = w.d.count + w.m.get("count", 0.0) + game.st.count
	return int(c) + int(randf() < c - int(c))

# ---------------------------------------------------------------- loop
func tick(dt: float) -> void:
	fx_budget = 16
	for w in owned:
		w.cd -= dt
		if w.cd <= 0.0:
			if _fire(w):
				w.cd = cooldown(w)
				if game.st.boons.has("twin_oath") and randf() < 0.25: game.later(0.16, _fire.bind(w))
			else: w.cd = 0.12
	if game.st.boons.has("storm_eye"):
		eye_t -= dt
		if eye_t <= 0.0:
			eye_t = 2.5
			for e in game.enemies.some(game.player.pos, 15.0, 4): _sky(e.pos, 1.7, 34.0 * game.st.might, "lightning", proc)
	if game.st.boons.has("kings_wrath"):
		wrath_t += dt
		if wrath_t > 9.0:
			wrath_t = 0.0; game.fx.play("synergy", game.player.pos + Vector3.UP, 1.5, "royal"); game.rig.shake(0.3); Sfx.play("evolve", 1.4, -8)
			for i in 3:
				for w in owned: game.later(i * 0.14, _fire.bind(w))
	for e in ember: e.dmg = 14.0 * game.st.might
	_zones(dt)

func _aim(r := 18.0) -> Vector3:
	var e: Enemies.E = game.enemies.nearest(game.player.pos, r)
	if e == null: return Vector3.ZERO
	var d: Vector3 = e.pos - game.player.pos; d.y = 0
	return d.normalized() if d.length_squared() > 0.001 else game.player.forward()

func _shot(w: W, dir: Vector3, mode: int, kind := Projectiles.STRAIGHT) -> Projectiles.P:
	var p := Projectiles.P.new(); p.src = w; p.kind = kind; p.elem = w.d.elem; p.mode = mode; p.dmg = dmg(w); p.vel = dir * speed(w); p.life = dur(w); p.size = w.d.get("size", 0.4) * sqrt(game.st.area * (1.0 + w.m.get("area", 0.0))); p.rad = p.size + 0.25
	p.pierce = int(w.d.pierce + w.m.get("pierce", 0.0)); p.kb = w.d.kb; p.pos = game.player.pos + Vector3.UP * 1.15 + dir * 0.7; p.h = 1.1; return p

func _cast_fx(w: W, dir: Vector3) -> void:
	game.fx.play("ca_" + w.d.elem, game.player.hand() + dir * 0.3, 1.0, w.d.elem); Sfx.play(w.d.snd)

func _fire(w: W) -> bool:
	var P: Player = game.player; var fx: Vfx = game.fx; var el: String = w.d.elem
	if P.dead: return false
	match w.d.kind:
		"arc":
			var r := area(w); var d := _aim(r + 5.5)
			if d == Vector3.ZERO: return false
			P.act("slash", d, 1.0 / clampf(cooldown(w), 0.34, 1.0))
			for i in maxi(1, count(w)):
				game.later(0.09 + i * 0.11, _slash.bind(w, d.rotated(Vector3.UP, (i % 3 - (0 if count(w) < 2 else 1)) * 0.5 if i > 0 else 0.0), r, i))
		"orbit":
			var n := count(w); var r := area(w); var life := dur(w); Sfx.play("spectral")
			for i in n:
				var p := _shot(w, Vector3.BACK, -1, Projectiles.ORBIT); p.solid = 1; p.size = 1.15; p.rad = 0.95; p.orbit = r * (1.0 if i % 2 == 0 or n < 6 else 0.62); p.spin = speed(w) * (1.0 if i % 2 == 0 or n < 6 else -1.0); p.ang = i * TAU / n; p.life = life; p.rehit = 0.5; p.h = 1.05; p.inten = 1.3; p.rib = fx.ribbon(el, 0.26, 1.1); game.shots.add(p)
			if w.d.get("launch", false): game.later(life, _launch.bind(w, n, r))
		"fissure":
			var d := _aim(14.0)
			if d == Vector3.ZERO: return false
			P.act("slam", d, 1.3); game.later(0.26, _fissure.bind(w, d))
		"volley":
			var d := _aim(19.0)
			if d == Vector3.ZERO: return false
			var n := count(w); P.act("cast", d); _cast_fx(w, d)
			for i in n:
				var p := _shot(w, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * minf(0.26, 2.2 / n)), 0); p.boom = area(w); p.recipe = "ex_fire"; p.tail = 2.1; p.inten = 1.35
				if w.d.has("split"): p.tail = 3.0; p.rib = fx.ribbon(el, 0.42, 1.0)
				game.shots.add(p)
		"homing":
			var d := _aim(20.0)
			if d == Vector3.ZERO: return false
			var n := count(w); P.act("cast", d); _cast_fx(w, d)
			for i in n:
				var p := _shot(w, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.7), 0, Projectiles.HOMING); p.home = 5.5; p.tail = 1.1; p.rib = fx.ribbon(el, 0.34, 1.25); game.shots.add(p)
		"meteor":
			var any := false
			for i in count(w):
				var t: Vector3 = game.enemies.densest(P.pos, 14.0, area(w))
				if t == Vector3.INF: break
				any = true; if i > 0: t += Vector3(randf_range(-3, 3), 0, randf_range(-3, 3))
				game.later(i * 0.22, _meteor.bind(w, t, 1.0))
			if any: P.act("cast", _aim())
			return any
		"chain":
			var d := _aim(13.0)
			if d == Vector3.ZERO: return false
			P.act("cast", d); _cast_fx(w, d); var used := {}
			for i in count(w):
				var e: Enemies.E = game.enemies.nearest(P.pos, 13.0, used)
				if e == null: break
				used[e.id] = true; _chain(w, P.hand(), e, int(w.d.pierce + w.m.get("jumps", 0.0)) + (3 if synergies.has("conductor") else 0), dmg(w), used)
		"lance":
			var d := _aim(22.0)
			if d == Vector3.ZERO: return false
			var n := count(w); P.act("cast", d, 1.2); _cast_fx(w, d); game.rig.punch(-d, 0.12)
			for i in n:
				var p := _shot(w, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.2), 1); p.rad = 0.85 * area(w); p.size *= area(w); p.tail = 5.5; p.inten = 1.7; p.rib = fx.ribbon(el, 0.40, 1.6); game.shots.add(p)
		"sky":
			var T: Array[Enemies.E] = game.enemies.some(P.pos, 14.0, count(w))
			if T.is_empty(): return false
			for i in T.size(): game.later(i * 0.09, _sky.bind(T[i].pos, area(w), dmg(w), el, w))
		"fan":
			var d := _aim(15.0)
			if d == Vector3.ZERO: return false
			var n := count(w); P.act("cast", d); _cast_fx(w, d); var full: bool = w.d.get("full", false)
			for i in n:
				var a := i * TAU / n if full else (i - (n - 1) * 0.5) * minf(0.15, 1.6 / n)
				var p := _shot(w, d.rotated(Vector3.UP, a), 2); p.solid = 0; p.tail = 1.5; p.rad = 0.5; p.recipe = "im_ice"; p.inten = 1.25; game.shots.add(p)
			if full: _nova(w, area(w) * 3.4, 0.5)
		"nova":
			if game.enemies.nearest(P.pos, area(w) + 1.0) == null: return false
			for i in count(w): game.later(i * 0.34, _nova.bind(w, area(w) * (1.0 + i * 0.35), 1.0))
		"march":
			var d := _aim(15.0)
			if d == Vector3.ZERO: return false
			var n := count(w); P.act("slam", d, 1.4)
			for i in n: game.later(0.2, _march.bind(w, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.5)))
		"orb":
			var d := _aim(17.0)
			if d == Vector3.ZERO: return false
			var n := count(w); P.act("cast", d); _cast_fx(w, d)
			for i in n:
				var p := _shot(w, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.9), 3, Projectiles.ORB); p.rad = area(w) * 0.62; p.boom = area(w); p.pull = area(w) * 1.6; p.rehit = 0.33; p.tail = 0.9; p.recipe = "ex_void"; p.inten = 1.3; game.shots.add(p)
		"skull":
			var d := _aim(20.0)
			if d == Vector3.ZERO: return false
			var n := count(w); P.act("cast", d); _cast_fx(w, d)
			for i in n: _skull(w, P.pos + Vector3.UP, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.8), dmg(w), area(w))
		"sickle":
			var d := _aim(15.0)
			if d == Vector3.ZERO: return false
			var n := count(w); P.act("slash", d, 1.3); Sfx.play("sword_swing_%d" % (randi() % 3), 0.8)
			for i in n:
				var p := _shot(w, d.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.45), 3, Projectiles.BOOMERANG); p.solid = 2; p.size *= 1.1; p.rad = 1.15 * area(w); p.tail = 0.6; p.data = p.life; p.life = 4.0; p.rehit = 0.0; p.rib = fx.ribbon(el, 0.5, 1.1); game.shots.add(p)
		"beam":
			var T: Array[Enemies.E] = game.enemies.some(P.pos, 13.0, count(w))
			if T.is_empty(): return false
			P.act("cast", _aim())
			for i in T.size(): game.later(i * 0.1, _judge.bind(w, T[i].pos, area(w), dmg(w)))
		"darts":
			var d := _aim(17.0)
			if d == Vector3.ZERO: return false
			Sfx.play("arcane_cast"); var n := count(w)
			for i in n:
				var p := _shot(w, d.rotated(Vector3.UP, randf_range(-0.35, 0.35)), 5, Projectiles.HOMING); p.home = 9.0; p.tail = 1.4; p.recipe = "im_arcane"; p.pos += Vector3(randf_range(-0.5, 0.5), 0.3, randf_range(-0.5, 0.5)); game.shots.add(p)
	return true

# ---------------------------------------------------------------- weapon parts
func _slash(w: W, d: Vector3, r: float, i: int) -> void:
	var P: Player = game.player; var el: String = w.d.elem; var evo: bool = w.d.has("from"); w.swing = -w.swing; var yaw := atan2(d.x, d.z); var o := P.pos + Vector3.UP * 1.05
	game.fx.arc(o, yaw, r * 1.06, 2.7, el, 0.30, w.swing, 0.25, 1.5 if evo else 1.25, -0.12)
	if evo: game.fx.arc(o + Vector3.UP * 0.25, yaw, r * 0.78, 2.3, "royal", 0.36, -w.swing, 0.4, 1.0, 0.1)
	Sfx.play("sword_swing_%d" % (i % 3), 1.0 if not evo else 0.85); var n := 0
	for e: Enemies.E in game.enemies.around(P.pos, r):
		var v := e.pos - P.pos; v.y = 0
		if v.length() < 1.1 + e.r or v.normalized().dot(d) > 0.12: strike(e, dmg(w), el, w, v.normalized(), w.d.kb, e.pos + Vector3.UP); n += 1
	if n > 0: game.rig.punch(d, 0.05)
	var p := _shot(w, d, -1); p.solid = 2; p.size = r * (0.42 if not evo else 0.5); p.rad = p.size * 0.95; p.dmg = dmg(w) * 0.5; p.kb = 2.0; p.tail = 1.0; p.inten = 1.15; game.shots.add(p)

func _launch(w: W, n: int, r: float) -> void:
	Sfx.play("sword_wave", 0.8)
	for i in n:
		var d := Vector3(cos(i * TAU / n), 0, sin(i * TAU / n)); var p := _shot(w, d, 4, Projectiles.HOMING); p.pos = game.player.pos + d * r * 0.7 + Vector3.UP; p.vel = d * 17.0; p.home = 6.0; p.solid = 1; p.size = 1.15; p.rad = 0.8; p.pierce = 5; p.life = 1.4; p.dmg = dmg(w) * 1.3; p.tail = 2.0; p.rib = game.fx.ribbon("royal", 0.3, 1.3); game.shots.add(p)

func _fissure(w: W, d: Vector3) -> void:
	var o: Vector3 = game.player.pos; var r := area(w); var n := int(5 * sqrt(dur(w))); Sfx.play("great_slam"); game.rig.shake(0.28)
	game.fx.arc(o + Vector3.UP * 1.2, atan2(d.x, d.z), r * 1.7, 2.6, "fire", 0.3, 1.0, 0.0, 1.4, PI / 2 * 0.9)
	for k in count(w):
		var dd := d.rotated(Vector3.UP, (k - (count(w) - 1) * 0.5) * 0.55); var len_ := n * r * 0.95
		game.fx.decal(o + dd * (len_ * 0.5 + 0.8), Vector2(r * 1.5, len_ * 1.1), atan2(dd.x, dd.z), 9, "fire", 2.6, 1.5)
		for i in n: game.later(i * 0.055, func() -> void: explode(game.ground_at(o + dd * (1.4 + i * r * 0.95)), r, dmg(w), "steel", w, "ex_earth"))

func _meteor(w: W, t: Vector3, k: float) -> void:
	t = game.ground_at(t); var p := _shot(w, Vector3.DOWN, 0, Projectiles.FALL); p.tgt = t; p.pos = t + Vector3(-7, 19, -5); p.vel = (t - p.pos).normalized() * 27.0; p.boom = area(w) * k if w != proc else 2.8; p.dmg = p.dmg * k; p.size *= 1.25 * k; p.tail = 5.0; p.inten = 1.5; p.life = 9; p.recipe = "ex_meteor"; p.rib = game.fx.ribbon("fire", 0.6 * k, 1.2); game.shots.add(p); Sfx.at("meteor_fall", t); game.fx.decal(t, Vector2.ONE * p.boom * 2.0, 0, 10, "fire", 0.8, 0.8)

func _chain(w: W, from: Vector3, e: Enemies.E, left: int, d: float, used: Dictionary) -> void:
	if e.hp <= 0.0: return
	var c := e.pos + Vector3.UP * e.h * 0.55; game.fx.bolt(from, c, "lightning", 0.42 if left > 2 else 0.32, 0.24, 1.3); Sfx.at("zap", c); used[e.id] = true
	strike(e, d, "lightning", w, (c - from).normalized(), w.d.kb, c)
	if left <= 0:
		if w.d.get("sky", false): _sky(e.pos, 2.4, d * 1.2, "lightning", w)
		return
	var nx: Enemies.E = game.enemies.nearest(e.pos, w.d.get("area", 5.0) * game.st.area, used)
	if nx: used[nx.id] = true; game.later(0.045, _chain.bind(w, c, nx, left - 1, d * 0.92, used))

func _sky(p: Vector3, r: float, d: float, el: String, w: W) -> void:
	p = game.ground_at(p); game.fx.bolt(p + Vector3(randf_range(-3, 3), 17, randf_range(-3, 3)), p, el, 0.62, 0.30, 1.25); game.fx.light(p + Vector3.UP * 2, Color("#b9a4ff"), 9.0, 9.0, 0.22); explode(p, r, d, el, w, "ex_thunder")

func _nova(w: W, r: float, k: float) -> void:
	var o: Vector3 = game.player.pos; Sfx.play("ice_shatter", 0.8); game.fx.decal(o, Vector2.ONE * r * 2.3, 0, 0, "ice", 0.5, 1.2); game.fx.decal(o, Vector2.ONE * r * 2.1, randf() * 6, 4, "ice", 2.2, 0.9); game.rig.shake(0.12)
	var n := int(r * 5.0)
	for i in n:
		var a := i * TAU / n + randf() * 0.2; var q := r * (0.62 if i % 2 else 0.95); var s := game.ground_at(o + Vector3(cos(a), 0, sin(a)) * q) as Vector3; game.fx.spike(s, randf_range(1.0, 1.7) * (0.8 if i % 2 else 1.0), "ice", 0.75, false, q * 0.025, Vector3(sin(a) * 0.35, 0, -cos(a) * 0.35))
	for e: Enemies.E in game.enemies.around(o, r):
		var v := e.pos - o; v.y = 0; strike(e, dmg(w) * k, "ice", w, v.normalized(), w.d.kb, e.pos + Vector3.UP)

func _march(w: W, d: Vector3) -> void:
	var o: Vector3 = game.player.pos; var r := area(w); var n := int(dur(w)); Sfx.play("ice_cast", 0.7); game.rig.shake(0.15)
	for i in n:
		game.later(i * 0.05, func() -> void:
			var p: Vector3 = game.ground_at(o + d.rotated(Vector3.UP, sin(i * 0.9) * 0.09) * (1.5 + i * r * 0.85)); Sfx.at("ice_shatter", p, 1.0 + i * 0.02, -5)
			game.fx.spike(p, r * randf_range(1.35, 1.8), "ice", 0.95, false, 0.0, Vector3(d.z * 0.3, 0, -d.x * 0.3)); game.fx.play("im_ice", p + Vector3.UP * 0.4, 1.2, "ice"); game.fx.decal(p, Vector2.ONE * r * 2.4, randf() * 6, 4, "ice", 2.0, 0.7)
			for e: Enemies.E in game.enemies.around(p, r): strike(e, dmg(w), "ice", w, d, w.d.kb, e.pos + Vector3.UP))

func _skull(w: W, o: Vector3, d: Vector3, amount: float, r: float) -> void:
	var p := Projectiles.P.new(); p.src = w; p.kind = Projectiles.HOMING; p.elem = "dark"; p.mode = 6; p.pos = o; p.vel = d * 9.0 * game.st.speed; p.life = 3.4 * game.st.duration; p.size = 0.55; p.rad = 0.7; p.home = 3.2; p.accel = 7.0; p.tail = 1.7; p.boom = r; p.recipe = "ex_void"; p.dmg = amount; p.kb = 2; p.h = 1.3; p.inten = 1.25; p.rib = game.fx.ribbon("dark", 0.3, 0.9); game.shots.add(p)

func _judge(w: W, p: Vector3, r: float, d: float) -> void:
	p = game.ground_at(p); game.fx.decal(p, Vector2.ONE * r * 2.4, 0, 3, "holy", 0.9, 1.1); Sfx.at("holy_cast", p)
	game.later(0.24, func() -> void: game.fx.beam(p, r * 0.5, 15.0, "holy", 0.6, false, 1.0); game.fx.light(p + Vector3.UP * 2, Color("#ffe2a0"), 8.0, 8.0, 0.4); explode(p, r, d, "holy", w, "ex_holy"))

func _zones(dt: float) -> void:
	var keep: Array[Dictionary] = []
	for z in zones:
		z.t -= dt; z.k -= dt
		if z.k <= 0.0:
			z.k = 0.4
			if game.fx.quality > 0: game.fx.play("im_fire", z.p + Vector3(randf_range(-1, 1), 0.1, randf_range(-1, 1)) * z.r * 0.6, 1.2, "fire")
			for e: Enemies.E in game.enemies.around(z.p, z.r): e.burn_t = maxf(e.burn_t, 1.0); e.burn_d = maxf(e.burn_d, z.d); raw(e, z.d * 0.4, "fire", z.w)
		if z.t > 0.0: keep.append(z)
	zones = keep

# ---------------------------------------------------------------- hits
## Damage over time and secondary effects: no crits, no triggers.
func raw(e: Enemies.E, d: float, el: String, w: W = null) -> void:
	if e.hp <= 0.0: return
	game.numbers.pop(e.pos + Vector3.UP * e.h, d, false, el, e.id); if w == null: w = proc
	w.total += minf(d, e.hp); game.enemies.hit(e, d, Vector3.ZERO, 0.0)

func strike(e: Enemies.E, d: float, el: String, src: RefCounted, dir: Vector3, kb: float, at: Vector3) -> void:
	if e.hp <= 0.0 or e.immune > 0.0: return
	var w: W = src if src else proc; var st: RunStats = game.st; var sw: bool = w.d.school == "sword"; var S := synergies
	var crit := randf() < st.crit + float(w.m.get("crit", 0.0)) + float(w.d.get("crit", 0.0)) or (S.has("conductor") and el == "lightning" and e.frozen > 0.0)
	var own := d; d *= randf_range(0.92, 1.08) * (st.critd if crit else 1.0) * (1.25 if e.shock > 0.0 else 1.0) * (1.2 if e.hex > 0.0 else 1.0)
	e.last = w.d.school; var c := e.pos + Vector3.UP * e.h * 0.5
	if w != proc: own = d      # what a triggered blast hands on: a blast born of a blast never grows, or the chain runs away
	if S.has("shatterpoint") and sw and e.frozen > 0.0: d *= 2.0; e.frozen = 0.0; e.chill = 0.0; game.fx.play("ex_ice", c, 1.0, "ice"); Sfx.at("ice_shatter", c)
	if S.has("thermal") and ((el == "fire" and (e.chill > 0.3 or e.frozen > 0.0)) or (el == "ice" and e.burn_t > 0.0)): e.chill = 0.0; e.frozen = 0.0; e.burn_t = 0.0; _later_boom(e.pos, 2.4, own * 0.9 + 12.0 * st.might, "ice", "ex_ice")
	if S.has("stormfire") and el == "lightning" and e.burn_t > 0.0: e.burn_t = 0.0; _later_boom(e.pos, 2.4, own * 0.8 + 12.0 * st.might, "fire", "ex_fire")
	if S.has("eclipse") and el == "dark" and e.brand > 0.0: e.brand = 0.0; game.later(0.05, _judge.bind(proc, e.pos, 1.9, own * 1.1))
	if S.has("galvanic") and sw and crit:
		var used := {e.id: true}; var nx: Enemies.E = game.enemies.nearest(e.pos, 6.0, used)
		if nx: game.later(0.04, _chain.bind(proc, c, nx, 2, d * 0.45, used))
	if S.has("resonance") and w.id == "sigils":
		for o in owned: if o != w: o.cd -= 0.035
	# statuses
	var bk: float = (1.0 + float(w.m.get("burn", 0.0))) * st.burnp
	if w.d.has("burn"): e.burn_d = maxf(e.burn_d if e.burn_t > 0.0 else 0.0, w.d.burn * bk * st.might); e.burn_t = 3.0
	var ch: float = w.d.get("chill", 0.0)
	if ch > 0.0 and e.frozen <= 0.0:
		e.chill = minf(1.0, e.chill + ch * (1.0 + float(w.m.get("chill", 0.0))) * (0.25 if e.heavy else 1.0))
		if e.chill >= 1.0 and not e.boss: e.frozen = 1.6 if not e.heavy else 0.6; e.chill = 0.0; game.fx.play("im_ice", c, 1.4, "ice")
	if el == "lightning": e.shock = 1.6
	if el == "dark": e.hex = 2.5
	if w.d.has("brand"): e.brand = 1.8; e.brand_d = minf(e.brand_d + d * float(w.d.brand) * bk, d * 4.0)
	if st.boons.has("venom"): e.poison = mini(10, e.poison + 1); e.poison_t = 4.0; e.poison_d = 2.2 * st.might * st.burnp
	# feedback
	if fx_budget > 0:
		fx_budget -= 1
		if crit: game.fx.play("im_crit", at, 1.0, el); Sfx.at("crit", at)
		else: game.fx.play("im_" + el, at, 1.0, el, Vector3(dir.x, 0.5, dir.z).normalized())
		Sfx.at("hit_metal" if e.armor > 0.0 else "hit_flesh", at)
	game.numbers.pop(e.pos + Vector3.UP * (e.h + 0.2), d, crit, el, e.id); w.total += minf(d, e.hp); st.best_hit = maxf(st.best_hit, d); game.enemies.hit(e, d, dir, kb)

func _later_boom(p: Vector3, r: float, d: float, el: String, rec: String) -> void: game.later(0.05, explode.bind(p, r, d, el, proc, rec))

func explode(p: Vector3, r: float, d: float, el: String, src: RefCounted, rec := "") -> void:
	var w: W = src if src else proc; p = game.ground_at(p); if rec == "": rec = BOOM[el]
	game.fx.play(rec, p + Vector3.UP * 0.45, r * (0.66 if rec != "ex_meteor" else 0.5), el); Sfx.at(BOOM_SND[el], p, clampf(1.5 - r * 0.15, 0.7, 1.2))
	if el == "fire": game.world.burn(p, r)
	var near: float = p.distance_to(game.player.pos)
	if r > 2.7: game.rig.shake(clampf(0.30 - near * 0.012, 0.0, 0.3)); game.fx.light(p + Vector3.UP * 1.5, {"fire": Color("#ff9a45"), "ice": Color("#8fd8ff"), "dark": Color("#a35cff"), "lightning": Color("#b9a4ff"), "holy": Color("#ffe2a0")}.get(el, Color("#ffb070")), 7.0, 5.0 + r * 1.5, 0.35)
	if r > 3.2: game.fx.shock(p + Vector3.UP, 0.012)
	for e: Enemies.E in game.enemies.around(p, r):
		var v := e.pos - p; v.y = 0; strike(e, d, el, w, v.normalized() if v.length_squared() > 0.01 else Vector3.BACK, w.d.kb if el != "dark" else -2.0, e.pos + Vector3.UP * e.h * 0.5)
	if w.d.has("burn") and w.d.kind in ["volley", "meteor"] and zones.size() < 26 and not (rec == "ex_fire" and w.d.has("split") and randf() < 0.6): zones.append({"p": p, "r": r * 0.8, "t": 2.0 * game.st.duration, "k": 0.3, "d": w.d.burn * game.st.might * (1.0 + float(w.m.get("burn", 0.0))) * game.st.burnp, "w": w})
	if w.d.has("split") and r >= area(w) * 0.95:
		for i in int(w.d.split):
			var a := randf() * TAU; var q := Projectiles.P.new(); q.kind = Projectiles.FALL; q.elem = "fire"; q.mode = 0; q.src = w; q.size = 0.45; q.tail = 1.4; q.dmg = d * 0.45; q.boom = r * 0.6; q.recipe = "ex_fire"; q.life = 5.0; q.pos = p + Vector3.UP * 5.5; q.tgt = game.ground_at(p + Vector3(cos(a), 0, sin(a)) * r * randf_range(0.9, 1.5)); q.vel = (q.tgt - q.pos).normalized() * 15.0; q.inten = 1.3; game.shots.add(q)
	if game.st.boons.has("chain_reaction") and randf() < 0.22: game.later(0.14, explode.bind(p + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)), r * 0.85, d * 0.7, el, proc, rec))

func on_kill(e: Enemies.E, c: Vector3) -> void:
	var st: RunStats = game.st; var B := st.boons
	if B.has("bloodpact"): game.player.heal(25.0 if e.elite else 1.0, false)
	if B.has("corpse_bloom") and randf() < 0.18: game.later(0.08, explode.bind(e.pos, 2.5, 26.0 * st.might + e.maxhp * 0.12, "fire", proc, "ex_fire"))
	if synergies.has("blackflame") and e.burn_t > 0.0: game.later(0.06, explode.bind(e.pos, 2.3, 18.0 * st.might + e.maxhp * 0.1, "dark", proc, "ex_void"))
	if synergies.has("harvest") and e.last == "sword" and randf() < 0.4: _skull(proc, c, Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized(), 22.0 * st.might, 1.7)
	if synergies.has("pyre") and e.brand > 0.0 and randf() < 0.12: game.pickups.drop_ember(e.pos)
	if B.has("worldbreaker"):
		break_n += 1
		if break_n >= 90:
			break_n = 0; var w := get_w("fallen_star"); var m := w if w else W.new()
			if w == null: m.id = "fallen_star"; m.d = DB.weapons["fallen_star"]
			for i in 12:
				var a := randf() * TAU; game.later(i * 0.11, _meteor.bind(m, game.player.pos + Vector3(cos(a), 0, sin(a)) * randf_range(2.5, 11.0), 1.0))
