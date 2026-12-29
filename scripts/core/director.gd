class_name Director
## Dynamic difficulty: scripted waves and events, bent by how much pressure the player is actually under.
var game: Node; var m: Dictionary; var acc := 0.0; var ev := 0; var pressure := 0.0; var on := true

func setup(g: Node, map: Dictionary) -> void: game = g; m = map; acc = 0.0; ev = 0; pressure = 0.0; on = true

## Picking a run up half way: what has already happened does not happen again.
func skip() -> void: while ev < m.events.size() and m.events[ev].t <= game.clock(): ev += 1

func ring_point(r: float, a := -1.0) -> Vector3:
	var pp: Vector3 = game.player.pos; var B: float = game.ground.bound - 2.0
	for i in 12:
		var q := a if a >= 0.0 and i == 0 else randf() * TAU; var p := pp + Vector3(cos(q), 0, sin(q)) * (r - i * 0.4)
		if Vector2(p.x, p.z).distance_to(game.ground.centre) < B and not game.ground.blocked(Vector2(p.x, p.z), 0.6): return Vector3(p.x, game.ground.height(p.x, p.z), p.z)
	var o := Vector3(game.ground.centre.x, 0, game.ground.centre.y); var c := pp + (o - pp).normalized() * minf(r, B); return Vector3(c.x, game.ground.height(c.x, c.z), c.z)

func wave(t: float) -> Dictionary:
	var w: Dictionary = m.waves[0]
	for x in m.waves: if t >= x.t: w = x
	return w

func scale_enemies(t: float) -> void:
	var T: Dictionary = DB.tuning; var k := t / 60.0; var e: Enemies = game.enemies
	var S: Dictionary = m.scale; e.hp_scale = S.hp * (1.0 + (k * T.hp_per_minute + k * k * T.hp_per_minute_sq) * float(S.get("grow", 1.0))); e.dmg_scale = S.dmg * (1.0 + k * T.damage_per_minute); e.spd_scale = S.spd * (1.0 + k * T.speed_per_minute)

func tick(dt: float) -> void:
	var t: float = game.clock(); scale_enemies(t); var e: Enemies = game.enemies; var w := wave(t); var T: Dictionary = DB.tuning.director
	pressure = lerpf(pressure, float(e.alive) / float(w.cap), 1.0 - exp(-dt * 0.8))
	if not on: return
	var rate: float = w.rate
	if pressure < T.low_pressure: rate *= T.boost            # cleared faster than expected: more, sooner
	if game.player.hp < game.st.maxhp * T.mercy_hp: rate *= T.mercy
	acc += rate * dt
	while acc >= 1.0:
		acc -= 1.0
		if e.alive < int(w.cap): e.spawn(_pick(w.mix), ring_point(randf_range(16.0, 23.0)))
	while ev < m.events.size() and t >= m.events[ev].t: _event(m.events[ev]); ev += 1

func _pick(mix: Dictionary) -> String:
	var s := 0.0
	for k in mix: s += mix[k]
	var q := randf() * s
	for k in mix:
		q -= mix[k]
		if q <= 0.0: return k
	return mix.keys()[0]

func _event(v: Dictionary) -> void:
	var e: Enemies = game.enemies; if v.has("say"): game.toast(v.say, "hostile"); Sfx.play("bell_toll", 1.0, -6)
	match v.type:
		"ring": for i in int(v.n): e.spawn(v.who, ring_point(14.5, i * TAU / v.n))
		"pack", "swarm":
			var a := randf() * TAU
			for i in int(v.n): e.spawn(v.who, ring_point(randf_range(17.0, 23.0), fposmod(a + randf_range(-0.4, 0.4), TAU)))
		"spawn": for i in int(v.n): e.spawn(v.who, ring_point(15.0))
		"elite": e.spawn(v.who, ring_point(13.0), true)
