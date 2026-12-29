class_name HollowKing extends BossBase
## Map lord of the Forgotten Kingdom: a duel.
var sword := -1; var from := Vector3.ZERO; var to := Vector3.ZERO; var lift := 0.0; var spiral := 0.0; var chain := 0; var lunge := Vector3.ZERO; var step_t := 0.0

func setup(g: Node, p: Vector3) -> void:
	game = g; pos = p; body("hollow_king", {"rim_col": Color("#ffd08a"), "rim": 0.75, "glow": 6.0, "dissolve_col": Color("#ffb03a"), "flash_col": Color("#ffe7b8"), "detail_scale": 0.5})
	for a in ["idle", "walk"]: ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	aura = OmniLight3D.new(); aura.light_color = Color("#ffb04a"); aura.light_energy = 0.0; aura.omni_range = 13.0; aura.position = Vector3(0, 4, 0); add_child(aura); ap.play("kneel"); ap.advance(0.01); position = pos; yaw = 0.0
func advance(dt: float) -> void:
	if state == "leap": leap_tick(dt)
	else: super(dt)

func entrance() -> void:
	state = "intro"; game.player.control = false; game.shots.clear_hostile(); var ph := deg_to_rad(0)
	game.rig.cinema(pos + Vector3.UP * 2.6, Vector3(5.5, 1.2, 12.5).rotated(Vector3.UP, ph), 6.4, Vector3(-0.8, 0.15, -0.35)); ap.play("kneel", 0.2); Sfx.play("bell_toll", 0.7, 2)
	game.later(1.5, func() -> void: _play("rise", 1.0, [[1.0, func() -> void: Sfx.at("boss_charge", pos); game.fx.decal(pos, Vector2(11, 11), 0, 3, "royal", 4.0, 1.2)], [2.75, _roar]], _begin))

func _roar() -> void:
	Sfx.play("boss_roar"); game.fx.play("bossland", pos + Vector3.UP * 0.3, 1.0, "royal"); game.fx.shock(pos + Vector3.UP * 4, 0.05, 0.6); game.rig.shake(0.85); aura.light_energy = 3.0
	for i in 10: game.later(i * 0.05, func() -> void: var a := i * TAU / 10; var p: Vector3 = game.ground_at(pos + Vector3(cos(a), 0, sin(a)) * 5.0); game.fx.beam(p, 0.6, 9.0, "royal", 0.9, true))

func _begin() -> void:
	e = game.enemies.add_boss(self, d, pos); e.maxhp *= 1.0; game.player.control = true; game.hud.boss_show(d.name, d.title); state = "idle"; rest = 0.4; Music.intensity(0.2)
	if pos.distance_to(game.player.pos) > 13.0: _leap()

# ---------------------------------------------------------------- engine
func rate() -> float: return [1.0, 1.14, 1.30][phase]
func tick(dt: float) -> void:
	flash = maxf(0.0, flash - dt * 6.0); mat.set_shader_parameter("flash", flash * 0.05)
	if state == "sleep" or state == "intro": ap.advance(dt); _place(); return
	if state == "act":
		t += dt * spd; ap.advance(dt * spd)
		while not ev.is_empty() and t >= ev[0][0]: var c: Callable = ev.pop_front()[1]; c.call()
		if lunge != Vector3.ZERO: _move(lunge * dt); lunge *= exp(-dt * 5.0)
		if turn > 0.0 and e and e.hp > 0.0: yaw = rotate_toward(yaw, atan2(dir_to().x, dir_to().z), dt * turn)
		if t >= ap.current_animation_length - 0.05 or not ap.is_playing():
			state = "idle"; turn = 3.0; lunge = Vector3.ZERO; var c := after; after = Callable()
			if c.is_valid(): c.call()
		_place(); return
	if state == "dead": _place(); return
	fight += dt; ap.advance(dt * rate()); rest -= dt; var w: Vector3 = game.player.pos - pos; w.y = 0; var dist := w.length(); yaw = rotate_toward(yaw, atan2(w.x, w.z), dt * 3.6)
	if dist > 4.2:
		if ap.current_animation != "walk": ap.play("walk", 0.25)
		_move(w.normalized() * float(d.speed) * rate() * dt); step_t += dt * rate()
		if step_t > 0.62: step_t = 0.0; game.rig.shake(0.10); Sfx.at("great_slam", pos, 0.6, -14); game.fx.play("im_steel", pos + fwd(), 0.1, "smoke")
	elif ap.current_animation != "idle": ap.play("idle", 0.25)
	if game.player.dead: _place(); return
	if rest <= 0.0: _choose(dist)
	_place()

func _move(v: Vector3) -> void: var q: Vector2 = game.ground.resolve(Vector2(pos.x + v.x, pos.z + v.z), 1.3); pos.x = q.x; pos.z = q.y
func _place() -> void:
	pos.y = game.ground.height(pos.x, pos.z); position = pos + Vector3.UP * lift; rotation.y = yaw
	if e: e.pos = pos; e.yaw = yaw

func _choose(dist: float) -> void:
	var o: Array[String] = []
	if dist < 7.0: o.append_array(["combo", "combo", "overhead"])
	else: o.append_array(["leap", "leap", "wave"])
	o.append_array(["fan", "plunge"])
	if phase >= 1: o.append_array(["spiral", "summon", "leap3"])
	if phase >= 2: o.append_array(["crowns", "spiral", "combo"])
	var k: String = o.pick_random()
	while k == last: k = o.pick_random()
	last = k; rest = [1.15, 0.8, 0.5][phase]; call("_" + k)

func _swing(dirn: float, r: float) -> void:
	var o := pos + Vector3.UP * 1.5; game.fx.arc(o, yaw, r, 3.0, "royal", 0.42, dirn, 0.25, 1.6); game.fx.arc(o + Vector3.UP * 0.5, yaw, r * 0.75, 2.7, "hostile", 0.5, dirn, 0.4, 1.0); Sfx.play("boss_swing"); game.rig.shake(0.28)

# ---------------------------------------------------------------- moves
func _combo() -> void:
	var r := 6.4; turn = 4.5; var k := rate()
	_play("sweepA", k, [[0.38, func() -> void: _tele_cone(r, 1.35, 0.59 / k)], [0.86, func() -> void: lunge = fwd() * 13.0], [0.94, func() -> void: _swing(1.0, r)], [1.0, func() -> void: _hit_cone(r, 1.4, e.d.dmg); _crescents(1 if phase == 0 else 3)]], func() -> void:
		turn = 5.0; _play("sweepB", k, [[0.18, func() -> void: _tele_cone(r, 1.35, 0.49 / k)], [0.55, func() -> void: lunge = fwd() * 13.0], [0.64, func() -> void: _swing(-1.0, r)], [0.70, func() -> void: _hit_cone(r, 1.4, e.d.dmg); _crescents(1 if phase == 0 else 3)]], _overhead if phase > 0 else Callable()))

func _crescents(n: int) -> void:
	for i in n:
		var a := yaw + (i - (n - 1) * 0.5) * 0.5; var v := Vector3(sin(a), 0, cos(a)); var p := Projectiles.P.new(); p.hostile = true; p.elem = "hostile"; p.mode = 8; p.solid = 2; p.size = 1.5; p.rad = 1.15; p.pos = pos + Vector3.UP * 1.1 + v * 3.0; p.vel = v * 12.0; p.life = 2.4; p.dmg = e.d.dmg * 0.7; p.tail = 1.0; p.inten = 1.4; game.shots.add(p)

func _overhead() -> void:
	turn = 4.0; var k := rate()
	_play("overhead", k, [[0.45, func() -> void: turn = 0.0; game.fx.tele_circle(pos + fwd() * 4.2, 4.0, 0.72 / k); game.fx.tele_lane(pos + fwd() * 7.0, yaw, 2.4, 16.0, 0.95 / k); Sfx.at("telegraph", pos)], [0.98, func() -> void: game.fx.arc(pos + Vector3.UP * 2.2, yaw, 6.6, 2.4, "royal", 0.36, 1.0, 0.0, 1.6, 1.45); Sfx.play("boss_swing", 0.8)], [1.17, func() -> void:
		var c := pos + fwd() * 4.2; _slam(c, 4.2, 1.2); var f := fwd(); var o := pos; game.fx.decal(o + f * 14.5, Vector2(4.0, 18.0), yaw, 9, "royal", 3.0, 1.7)
		for i in 7: game.later(0.05 + i * 0.05, func() -> void: var p: Vector3 = game.ground_at(o + f * (7.5 + i * 2.2)); game.fx.play("ex_royal", p, 1.0, "royal"); game.fx.beam(p, 0.9, 5.0, "royal", 0.5, true); _hit_circle(p, 1.6, e.d.dmg))]])

func _slam(c: Vector3, r: float, k := 1.0) -> void:
	game.fx.play("bossland", c + Vector3.UP * 0.3, r / 4.4, "royal"); game.fx.shock(c + Vector3.UP, 0.035, 0.8); game.rig.shake(0.8); Sfx.play("boss_slam"); game.fx.light(c + Vector3.UP * 2, Color("#ffb04a"), 11.0, 15.0, 0.6); _hit_circle(c, r, e.d.dmg * k)
	if phase >= 1: _ring(c, 16 + phase * 6, 6.0)

func _leap() -> void: _leap_to(1.0, Callable())
func _leap3() -> void: chain = 2; _leap_to(1.35, _again)
func _again() -> void: if chain > 0: chain -= 1; _leap_to(1.45, _again)
func _leap_to(k: float, then: Callable) -> void:
	k *= minf(rate(), 1.2); turn = 4.0; _play("leap", k, [[0.55, func() -> void:
		var pv: Vector3 = game.player.vel; from = pos; var q: Vector2 = game.ground.resolve(Vector2(game.player.pos.x + pv.x * 0.35, game.player.pos.z + pv.z * 0.35), 1.4); to = Vector3(q.x, 0, q.y); turn = 0.0; yaw = atan2(to.x - from.x, to.z - from.z); game.fx.tele_circle(to, 4.6, 0.98 / k); Sfx.at("telegraph", to); Sfx.play("boss_charge", 1.2, -4); state = "leap"]], then)

func leap_tick(dt: float) -> void:
	t += dt * spd; ap.advance(dt * spd); var a := clampf((t - 0.73) / 0.78, 0.0, 1.0); pos.x = lerpf(from.x, to.x, a); pos.z = lerpf(from.z, to.z, a); lift = sin(a * PI) * 3.5
	if a >= 1.0: lift = 0.0; state = "act"; ev = []; _slam(pos, 4.6, 1.2)
	_place()

func _plunge() -> void:
	turn = 2.0; var k := rate(); var n := 6 + phase * 2; var E := [[0.55, func() -> void: turn = 0.0; Sfx.play("boss_charge"); game.fx.decal(pos, Vector2(9, 9), 0, 3, "royal", 2.4, 1.3)], [0.87, func() -> void: _slam(pos + fwd() * 1.6, 3.2)]]
	for w in 2 + phase: var at := 0.9 + w * 0.42; var off := randf() * TAU; E.append([at, func() -> void: for i in n: _lane_burst(off + i * TAU / n, 0.75)])
	_play("plunge", minf(k, 1.15), E)

func _lane_burst(a: float, lead: float) -> void:
	var o := pos; var v := Vector3(sin(a), 0, cos(a)); game.fx.tele_lane(o + v * 1.5, a, 1.5, 17.0, lead)
	game.later(lead, func() -> void:
		if e.hp <= 0.0: return
		game.fx.decal(o + v * 10, Vector2(2.4, 18), a, 9, "royal", 1.6, 1.5); Sfx.at("fire_boom", o + v * 6, 0.8)
		for i in 5: game.fx.beam(game.ground_at(o + v * (3.0 + i * 3.4)), 0.7, 4.5, "royal", 0.5, true, 1.2, i * 0.03)
		var w: Vector3 = game.player.pos - o; w.y = 0; var al := w.dot(v)
		if al > 1.0 and al < 18.5 and absf(w.cross(v).y) < 0.95: game.player.hurt(e.d.dmg * 0.8, o, Player.FLOOR))

func _cast(events: Array, k := 1.0, then := Callable()) -> void:
	var E := [[0.3, func() -> void: Sfx.at("boss_charge", pos); game.fx.play("ca_hostile", pos + Vector3.UP * 5.6, 4.0, "hostile"); game.fx.decal(pos, Vector2(8, 8), 0, 3, "hostile", 2.0, 1.2)]]; E.append_array(events); _play("cast", k, E, then)
func _fan() -> void:
	var E := []; for w in 3 + phase: E.append([0.95 + w * 0.30, func() -> void: var n := 9 + phase * 2 + w % 2; for i in n: game.enemies.shoot(pos + Vector3.UP * 1.3 + fwd() * 1.5, dir_to().rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.17) * (8.0 + phase), e.d.dmg * 0.55, 0.42); if n > 0: Sfx.at("enemy_shot", pos)])
	_cast(E)
func _wave() -> void: _cast([[0.95, func() -> void: _crescents(5); Sfx.play("boss_swing")], [1.35, func() -> void: _crescents(4)], [1.75, func() -> void: _crescents(5)]])
func _spiral() -> void:
	var E := []; spiral = randf() * TAU; var s := 1.0 if randf() < 0.5 else -1.0
	for w in 24: E.append([0.9 + w * 0.06, func() -> void: spiral += 0.21 * s; for i in 4 + phase: game.enemies.shoot(pos + Vector3.UP * 1.3, Vector3.BACK.rotated(Vector3.UP, spiral + i * TAU / (4 + phase)) * 6.4, e.d.dmg * 0.5, 0.38, 6.0, 0.12 * s)])
	_cast(E, 0.85)
func _summon() -> void:
	_cast([[1.0, func() -> void:
		game.toast("The king calls his court", "royal")
		for i in 14 + phase * 6: game.enemies.spawn("levy" if i % 4 else "skeleton", game.director.ring_point(9.5 + i % 3, i * TAU / (14 + phase * 6)))
		if phase == 2: game.enemies.spawn("knight", game.director.ring_point(11.0), true)]])
func _crowns() -> void:   # phase three: falling crowns of fire track the player
	var E := []; for w in 7: E.append([0.7 + w * 0.22, func() -> void:
		var p: Vector3 = game.ground_at(game.player.pos + game.player.vel * 0.45 * (w % 2)); game.fx.tele_circle(p, 2.5, 0.85)
		game.later(0.85, func() -> void: if e.hp > 0.0: game.fx.beam(p, 1.7, 14.0, "royal", 0.7, true, 1.6); game.fx.play("ex_royal", p + Vector3.UP * 0.3, 1.3, "royal"); Sfx.at("fire_boom", p, 0.7); game.rig.shake(0.2); _hit_circle(p, 2.5, e.d.dmg * 0.8); _ring(p, 6, 5.0, randf() * TAU))])
	_cast(E, 0.9)

# ---------------------------------------------------------------- damage
func _next_phase() -> void:
	phase += 1; e.immune = 3.4; game.pickups.drop_heal(game.director.ring_point(6.0)); lift = 0.0; turn = 0.0; chain = 0; game.shots.clear_hostile(); game.stop = 0.12; Sfx.play("boss_death", 1.5, -6); game.hud.boss_phase(phase); Music.intensity(0.45 * phase)
	mat.set_shader_parameter("glow", 6.0 + phase * 5.0); mat.set_shader_parameter("rim_col", Color("#ff9a4a") if phase == 1 else Color("#ff4a2a")); aura.light_color = Color("#ff7a2a") if phase == 1 else Color("#ff3a1a")
	_play("stagger", 0.9, [], func() -> void: ap.play("rise", 0.2); ap.seek(2.2); state = "act"; t = 2.2; spd = 1.0; ev = [[2.8, func() -> void: _roar(); _ring(pos, 28, 6.5); _ring(pos, 28, 5.0, 0.11); game.toast(["", "The crown burns", "Nothing left to bury"][phase], "royal")]]; after = Callable())

func on_death() -> void:
	state = "dead"; t = 0.0; game.shots.clear_hostile(); game.stop = 0.35; game.on_boss_dying(); ap.play("death", 0.15); Sfx.play("boss_death"); game.fx.flash = 0.25; game.rig.cinema(pos + Vector3.UP * 2.7, fwd() * 13.5 + Vector3(3.5, 2.4, 0), 7.0, Vector3(0.1, 0.12, 0.05))

func dying(dt: float) -> void:
	var a := t; t += dt; ap.advance(dt * 0.85); lift = move_toward(lift, 0.0, dt * 9.0); _place()
	for i in 9:
		var at := 0.4 + i * 0.34
		if a < at and t >= at: var p := pos + Vector3(randf_range(-1.6, 1.6), randf_range(1.0, 4.2), randf_range(-1.6, 1.6)); game.fx.play("ex_fire", p, 1.0, "royal"); Sfx.at("fire_boom", p, 0.8 + i * 0.05); game.rig.shake(0.35)
	mat.set_shader_parameter("dissolve", clampf((t - 2.9) / 2.2, 0.0, 1.0)); aura.light_energy = 3.0 + t * 2.0 if t < 4.2 else maxf(0.0, aura.light_energy - dt * 10.0)
	if a < 4.2 and t >= 4.2:
		game.fx.play("evolve", pos + Vector3.UP, 1.1, "royal"); game.fx.play("bossland", pos + Vector3.UP * 0.5, 1.5, "royal"); game.fx.shock(pos + Vector3.UP * 2, 0.08, 0.6); game.fx.flash = 0.35; game.rig.shake(1.0); Sfx.play("evolve"); Sfx.play("boss_slam", 0.7)
		for i in 60: game.pickups.drop(pos + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3)), float(d.xp) / 60.0)
	if a < 5.4 and t >= 5.4: visible = false; done = true; game.on_boss_dead()
