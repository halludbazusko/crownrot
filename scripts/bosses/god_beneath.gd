class_name GodBeneath extends BossBase
## The last lord. It is not in the arena; the arena is what it has left you to stand on. Four fights: a mask that leans over the
## rim, a halo that takes the floor away in wedges, an eclipse that looks for you, and the thing that was behind the mask.
const F := 1.0 / 30.0; const SIZE := 1.12; const RIM := 6.0
const OUT := 0; const CORE := 1; const UNDER := 2; const UP := 3
var C := AncientAbyss.C; var where := OUT; var ang := 0.0; var glow := 1.6; var glow_to := 1.6; var spiral := {}; var blade := {}; var flower := {}; var gaze := {}; var head := -1; var gaze_cd := 0.0; var dive_cd := 9.0; var clap2 := false; var hiss := 0.0; var chase := 0.0

func setup(g: Node, _p: Vector3) -> void:
	game = g; body("god_beneath", {"rim_col": Color("#cdb8ff"), "rim": 0.75, "glow": 1.6, "dissolve_col": Color("#fff0d0"), "flash_col": Color("#e8dcff"), "detail_scale": 1.0}); $Body.scale = Vector3.ONE * SIZE; head = skel.find_bone("head")
	for a in ["idle", "idle2", "sleep"]: ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	aura = OmniLight3D.new(); aura.light_color = Color("#ffd9a0"); aura.light_energy = 0.0; aura.omni_range = 24.0; aura.position = Vector3(0, 9.0, 6.0); aura.light_volumetric_fog_energy = 1.2; add_child(aura); visible = false; ap.play("rise"); ap.advance(0.01); _place()

func entrance() -> void:
	state = "intro"; var P: Player = game.player; P.control = false; game.shots.clear_hostile(); Sfx.play("god_below", 1.0, 4); game.rig.shake(0.6); var w: AncientAbyss = game.world
	for i in 10: var a := i * TAU / 10.0; game.fx.tele_circle(P.pos + Vector3(cos(a), 0, sin(a)) * 7.0, 3.0, 1.0)
	Sfx.play("unmake_warn")
	game.curtain.blink(func() -> void:
		P.pos = game.ground_at(C + Vector3(0, 0, 9.0)); P.yaw = PI; P.vel = Vector3.ZERO; game.rig.yaw = 0.0; game.rig.focus = P.pos + Vector3.UP; w.arena(AncientAbyss.ARENA); w.swim_to = 1.0; w.swim_k = 1.0; w.swim_p = C + Vector3(0, 0, 19.0); w.swim_yaw = PI; w.swim_s = 24.0
		game.rig.cinema(C + Vector3(0, 1.0, -4.0), Vector3(-5.0, 23.0, 21.0), 3.0, Vector3(0.6, -0.4, -1.2)); game.rig.cine_w = 1.0; Sfx.play("god_below", 1.2, 5)
		game.later(2.4, func() -> void: w.swim_to = 0.0; Sfx.play("god_rise"); game.rig.shake(0.5))
		game.later(3.0, func() -> void:
			game.rig.cinema(_o() + Vector3.UP * 7.5, Vector3(-7.5, -5.0, 24.0), 9.0, Vector3(1.0, 0.45, 0.2)); game.rig.cine_w = 1.0; visible = true; _burst_up(0.8)
			_play("rise", 0.55, [[13 * F, func() -> void: _burst_up(1.3); game.rig.shake(0.8)]], func() -> void: _play("wake", 1.25, [[86 * F, func() -> void: aura.light_energy = 12.0; glow_to = 2.4; Sfx.play("vigil_light", 0.5, 6); game.fx.shock(_head(), 0.05, 0.5)], [132 * F, _howl]], _begin))))
func _burst_up(k: float) -> void:
	for i in 8: var a := i * TAU / 8.0; game.fx.play("erupt", pos + Vector3(cos(a) * 5.0, 0.2, sin(a) * 4.0), 1.6 * k, "smoke")
	game.fx.play("ex_abyss", pos + Vector3.UP, 4.0 * k, "dark")
func _howl() -> void: Sfx.play("god_voice"); game.rig.shake(1.0); game.fx.shock(_head(), 0.07, 0.5); aura.light_energy = 16.0; glow = 5.0
func _begin() -> void:
	e = game.enemies.add_boss(self, d, _hit_at()); game.player.control = true; game.hud.boss_show(d.name, d.title); state = "idle"; rest = 0.8; Music.intensity(0.2)

# ---------------------------------------------------------------- engine
func rate() -> float: return [1.0, 1.12, 1.18, 1.3][phase]
func dmg(k: float) -> float: return e.d.dmg * k
func _o() -> Vector3: return C if where == CORE else C + Vector3(sin(ang), 0, -cos(ang)) * (minf(game.world.isle_to, 21.0) + RIM)
func _hit_at() -> Vector3:
	if where == UNDER: return Vector3(900, 0, 900)
	if where != OUT: return pos
	var v := pos - C; return C + v.normalized() * (v.length() - RIM - 1.6)
func _head() -> Vector3: return skel.global_transform * skel.get_bone_global_pose(head).origin
func _mouth() -> Vector3: var v := pos + fwd() * 2.0 - C; v.y = 0; return C + v.limit_length(game.ground.bound - 0.8) + Vector3.UP * 1.1      # shots die outside the floor
func _shot(o: Vector3, v: Vector3, k := 0.5, size := 0.42, life := 6.0, tn := 0.0, acc := 0.0) -> void: game.enemies.shoot(o, v, dmg(k), size, life, tn, acc)
func _inside(p: Vector3) -> Vector3: var v := p - C; v.y = 0; return game.ground_at(C + v.limit_length(game.ground.bound - 1.0))

func tick(dt: float) -> void:
	flash = maxf(0.0, flash - dt * 6.0); glow = lerpf(glow, glow_to, 1.0 - exp(-dt * 1.6)); mat.set_shader_parameter("flash", flash * 0.05); mat.set_shader_parameter("glow", glow * (1.0 + 0.16 * sin(game.now * (1.4 + phase)))); aura.light_energy = move_toward(aura.light_energy, 0.0 if where == UNDER else 3.0 + phase, dt * 7.0); gaze_cd -= dt; dive_cd -= dt; hiss -= dt
	if state == "sleep": return
	if state == "intro": return
	if state == "act":
		t += dt * spd; ap.advance(dt * spd)
		while not ev.is_empty() and t >= ev[0][0]: var c: Callable = ev.pop_front()[1]; c.call()
		if t >= ap.current_animation_length - 0.05 or not ap.is_playing(): _end()
	elif state == "idle":
		fight += dt; ap.advance(dt * rate()); rest -= dt; var clip := "idle2" if phase == 3 else "idle"
		if ap.current_animation != clip: ap.play(clip, 0.35)
		if where == OUT and e: var w: Vector3 = game.player.pos - C; var want := clampf(w.x * 0.045, -0.75, 0.75); ang = move_toward(ang, want, dt * 0.12 * rate())
		if rest <= 0.0 and e and not game.player.dead: _choose()
	if e and turn > 0.0 and where != UNDER: var w := dir_to(); yaw = rotate_toward(yaw, atan2(w.x, w.z), dt * turn * 0.6)
	if e: _blade_tick(dt); _spiral_tick(dt); _flower_tick(dt); _gaze_tick(dt); _under_tick(dt)
	_place()
func _end() -> void:
	var c := after; after = Callable(); state = "idle"; turn = 1.8
	if c.is_valid(): c.call()
func _place() -> void:
	if where == OUT or where == CORE: pos = _o()
	if state == "sleep" or state == "intro": yaw = 0.0
	position = pos - Vector3.UP * [3.2, 4.2, 0.0, 2.4][where]; rotation.y = yaw
	if e: e.pos = _hit_at(); e.yaw = yaw; e.r = d.r if where != CORE else 5.6

func _choose() -> void:
	var o: Array = [["palms", "rake", "spin", "stars", "palms"], ["wedges", "wedges", "tow", "gaps", "blade", "rake", "palms", "spin"], ["blade", "tow", "gaps", "spin", "palms", "chase"], ["flower", "stars", "clap", "wedges", "clap", "rake", "flower"]][phase]
	var k: String = o.pick_random()
	while k == last: k = o.pick_random()
	if phase < 2 and dive_cd <= 0.0: k = "dive"
	if phase == 2 and gaze_cd <= 0.0: k = "gaze"
	if Probe.sets.has("atk"): k = Probe.sets.atk
	last = k; rest = [1.1, 0.8, 0.65, 0.45][phase]; turn = 1.8; call("_" + k)

# ---------------------------------------------------------------- the mask
## Hands of other sizes, coming up through the floor.
func _palms() -> void:
	var k := rate(); var P: Player = game.player; var w: AncientAbyss = game.world; var o := randf() * TAU
	_play("palms", k, [[4 * F, func() -> void: Sfx.play("unmake_warn", 1.2)],
		[8 * F, func() -> void: w.palm(_inside(P.pos + P.vel * 0.2), 2.7, 22 * F / k + 0.15, dmg(0.8)); for i in 6: w.palm(_inside(P.pos + Vector3(cos(o + i * TAU / 6), 0, sin(o + i * TAU / 6)) * 6.4), 2.3, 1.15, dmg(0.75))],
		[40 * F, func() -> void: var f := dir_to(); var c := P.pos; for i in range(-3, 4): w.palm(_inside(c + f.cross(Vector3.UP) * i * 4.3), 2.2, 0.95, dmg(0.75), "palm", 0.0, 0.05 * absi(i)); w.palm(_inside(c + f * i * 4.3 + f * 2.1), 2.2, 1.3, dmg(0.75), "palm", 0.0, 0.05 * absi(i))],
		[66 * F, func() -> void: for i in 4 + phase * 2: game.later(i * 0.34, func() -> void: if e.hp > 0.0: w.palm(_inside(P.pos + P.vel * (0.5 if i % 2 else 0.0)), 2.4, 0.85, dmg(0.75)))]])
## Five fingers, dragged across everything.
func _rake() -> void:
	var k := rate(); var s := 1.0 if randf() < 0.5 else -1.0; var L := 42.0; turn = 0.0; var o := pos - fwd() * 1.0; var a0 := yaw; var n := 5 + (2 if phase == 3 else 0)
	_play("rake" + ("L" if s > 0 else "R"), k, [[3 * F, func() -> void: Sfx.at("telegraph", game.player.pos, 0.6); for i in n: game.fx.tele_lane(o, a0 + (i - (n - 1) * 0.5) * 0.205, 2.1, L, 37 * F / k); if Probe.on: for r in range(7, 42, 3): game.fx.danger.append({"p": o + Vector3(sin(a0 + (i - (n - 1) * 0.5) * 0.205), 0, cos(a0 + (i - (n - 1) * 0.5) * 0.205)) * r, "r": 1.3, "t": game.fx.now + 37 * F / k})],
		[34 * F, func() -> void: Sfx.play("god_rake")],
		[40 * F, func() -> void:
			game.rig.shake(0.9); game.stop = 0.03; var hit := false; var v: Vector3 = game.player.pos - o; v.y = 0
			for i in n:
				var f := Vector3(sin(a0 + (i - (n - 1) * 0.5) * 0.205), 0, cos(a0 + (i - (n - 1) * 0.5) * 0.205)); hit = hit or (v.dot(f) > 2.0 and absf(v.cross(f).y) < 1.15); game.fx.decal(game.ground_at(o + f * 24.0), Vector2(2.4, 40.0), a0 + (i - (n - 1) * 0.5) * 0.205, 9, "hostile", 1.3, 1.6)
				for j in 11: var p := o + f * (6.0 + j * 3.4); if Vector2(p.x - C.x, p.z - C.z).length() < game.ground.bound: game.later(j * 0.018, func() -> void: game.fx.play("erupt", game.ground_at(p), 1.2, "hostile"); game.world.spike(p, randf_range(0.6, 1.0), 0.8, f * 0.5); if phase > 0 and j % 3 == 1: for q in [1, -1]: _shot(p + Vector3.UP, f.cross(Vector3.UP) * q * 5.5, 0.45, 0.36, 3.0))
				for j in 4: var p := o + f * (9.0 + j * 7.5 + (i % 2) * 3.0); if Vector2(p.x - C.x, p.z - C.z).length() < game.ground.bound: var sz := 0.95; game.fx.L.claw.put(Transform3D(Basis(Vector3.UP, a0) * Basis(Vector3.RIGHT, -0.5) * Basis.from_scale(Vector3.ONE * sz), game.ground_at(p) + Vector3.UP * 0.5), Color.WHITE, Color(game.fx.now + j * 0.05, 1.1, randf(), 9.0))
			if hit: game.player.hurt(dmg(0.95), o)]])
## The halo turns, and lets go of what it was holding.
func _spin() -> void:
	_play("spin", rate(), [[10 * F, func() -> void: Sfx.play("god_spin"); game.fx.play("ca_hostile", _head(), 4.0, "hostile")], [26 * F, func() -> void: spiral = {"t": 0.0, "T": 92 * F / rate(), "n": 0, "a": randf() * TAU, "arms": [3, 4, 5, 5][phase], "s": 1.0 if randf() < 0.5 else -1.0}]])
func _spiral_tick(dt: float) -> void:
	if spiral.is_empty(): return
	spiral.t += dt; while spiral.n * 0.105 < spiral.t:
		spiral.n += 1; spiral.a += 0.205 * spiral.s * (1.0 if spiral.n % 34 < 22 else -1.0); var o := _mouth(); var inn := (C - pos).normalized()
		for i in spiral.arms: var v := Vector3.BACK.rotated(Vector3.UP, spiral.a + i * TAU / spiral.arms); if where == CORE or v.dot(inn) > -0.1: _shot(o + v * (5.5 if where == CORE else 1.0), v * (7.2 + 0.3 * phase), 0.45, 0.42, 5.4)
		if spiral.n % 6 == 0: Sfx.at("enemy_shot", o, 0.8, 0)
	if spiral.t >= spiral.T: spiral = {}
## It goes under. You can see where it is. It can see where you are.
func _dive() -> void:
	dive_cd = 24.0; _play("dive", 1.15, [[16 * F, func() -> void: Sfx.play("god_below", 1.3, 2); _burst_up(1.0)]], func() -> void:
		where = UNDER; visible = false; state = "under"; t = 0.0; chase = 0.0; var w: AncientAbyss = game.world; w.swim_p = pos; w.swim_to = 1.0; w.swim_s = 22.0)
func _under_tick(dt: float) -> void:
	if state != "under": return
	var w: AncientAbyss = game.world; var P: Player = game.player; chase += dt; var v := P.pos - w.swim_p; v.y = 0; w.swim_p += v.limit_length(1.0) * minf(17.0, v.length() * 3.2) * dt; w.swim_yaw = lerp_angle(w.swim_yaw, atan2(v.x, v.z) if v.length() > 1.0 else w.swim_yaw, dt * 3.0); game.rig.shake(0.03)
	if chase > 2.1 and t < 1.0:
		t = 1.0; var p := _inside(w.swim_p); p = C + (p - C).limit_length(game.world.isle - 7.0); pos = p; var r := 5.2; game.fx.tele_circle(p, r, 1.05); Sfx.play("unmake_warn", 1.4)
		game.later(1.05, func() -> void:
			if e.hp <= 0.0: return
			where = UP; visible = true; var f := dir_to(); yaw = atan2(f.x, f.z); w.swim_to = 0.0; w.holes.append({"p": p, "r": 4.3, "t": 0.0, "hold": 5.2 / rate(), "k": 0.6, "d": true}); w._crumble(p, 5.0); Sfx.play("god_rake", 0.8, 3); _hit_circle(p, r, dmg(1.1)); game.rig.shake(1.0); game.fx.shock(p + Vector3.UP * 2, 0.07, 0.7)
			_play("rise", 1.5, [[14 * F, func() -> void: _ring(p, 20 + phase * 6, 6.2); game.later(0.4, func() -> void: if e.hp > 0.0: _ring(p, 20 + phase * 6, 6.2, TAU / 46.0))]], func() -> void:
				_play("clap", rate() * 1.1, [[12 * F, func() -> void: game.fx.tele_circle(p, 9.0, 31 * F / rate() / 1.1)], [43 * F, func() -> void: _hit_circle(p, 9.0, dmg(0.9)); _boom(p, 9.0)]], func() -> void:
					_play("dive", 1.5, [], func() -> void: where = OUT; ang = clampf(atan2(-(p.x - C.x), 14.0), -0.7, 0.7); _place(); yaw = atan2(C.x - pos.x, C.z - pos.z); _burst_up(0.9); _play("rise", 1.3, []); rest = 0.9))))
func _boom(p: Vector3, r: float) -> void:
	Sfx.play("god_clap"); game.rig.shake(1.0); game.stop = 0.04; game.fx.shock(p + Vector3.UP * 2, 0.08, 0.9); game.fx.play("ex_abyss", p + Vector3.UP, r * 0.5, "hostile"); game.fx.decal(p, Vector2.ONE * r * 2.4, 0, 0, "hostile", 0.6, 1.8)
## Stars, dropped.
func _stars() -> void:
	var w: AncientAbyss = game.world; var P: Player = game.player; var n := [7, 9, 10, 15][phase] as int
	_play("cast", rate(), [[8 * F, func() -> void: Sfx.play("god_voice", 1.5, -8)], [32 * F, func() -> void:
		for i in n: game.later(i * (0.20 if phase < 3 else 0.15), func() -> void:
			if e.hp <= 0.0: return
			var a := randf() * TAU; var p := _inside(P.pos + P.vel * 0.4 if i % 3 == 0 else P.pos + Vector3(cos(a), 0, sin(a)) * randf_range(3.5, 9.0)); w.star(p, 2.7, 1.25, dmg(0.8), 6 if phase >= 1 else 4, dmg(0.42)))]])

# ---------------------------------------------------------------- the halo
func _wedges() -> void:
	var w: AncientAbyss = game.world; var q := randi() % 3; var o := randi() % 8; var s := 1 if randf() < 0.5 else -1
	_play("cast", rate(), [[6 * F, func() -> void: Sfx.play("unmake_warn", 0.8, 3)], [14 * F, func() -> void:
		if q == 0:                         # every other piece, and then the others
			for i in 4: w.wedge(o + i * 2, 1.7, 2.3); game.later(3.3, func() -> void: if e.hp > 0.0: w.wedge(o + i * 2 + 1, 1.7, 2.6))
		elif q == 1:                       # round the clock
			for i in 13: game.later(i * 0.46, func() -> void: if e.hp > 0.0: w.wedge(o + i * s, 1.25, 1.5))
		else: for i in 5: w.wedge(o + i, 1.9, 3.4)
		game.later(2.0, func() -> void: if e.hp > 0.0: _ring(_mouth(), 22, 5.6))]])
func _tow() -> void:
	var w: AncientAbyss = game.world; var c := C if where != CORE and randf() < 0.6 else _inside(game.player.pos + Vector3(randf_range(-7, 7), 0, randf_range(-7, 7))); if where == CORE: var v := c - C; c = C + (v.normalized() if v.length() > 0.1 else Vector3.BACK) * maxf(v.length(), 12.5)
	_play("cast", rate(), [[10 * F, func() -> void: w.well(c, 15.0, 1.2, 4.2, dmg(1.0))], [40 * F, func() -> void: for j in 4: game.later(j * 0.75, func() -> void: if e.hp > 0.0: for i in 12: var a := i * TAU / 12.0 + j * 0.26; _shot(c + Vector3(cos(a), 0, sin(a)) * 13.0 + Vector3.UP, Vector3(-sin(a), 0, cos(a)) * 4.0, 0.42, 0.40, 3.4))]])
## Rings with one way through.
func _gaps() -> void:
	var g := randf() * TAU; var n := 44; var E := []; var a := randf_range(0.5, 1.0) * (1.0 if randf() < 0.5 else -1.0)
	for j in 4 + phase: E.append([(16 + j * 15) * F, func() -> void:
		var o := _mouth(); var to := dir_to(); if j == 0: g = atan2(to.x, to.z)
		else: g += a
		Sfx.at("choir_note", o, [1.0, 1.122, 1.189, 1.335, 1.498, 1.587, 1.782][j], 4.0, 0.0)
		for i in n: var b := i * TAU / n; if absf(wrapf(b - g, -PI, PI)) > 0.30: _shot(o + Vector3(sin(b), 0, cos(b)) * (5.0 if where == CORE else 0.5), Vector3(sin(b), 0, cos(b)) * 7.2, 0.5, 0.46, 5.4)])
	_play("spin", rate(), E)
## The long hand of the great clock. It goes round.
func _blade() -> void:
	var s := 1.0 if randf() < 0.5 else -1.0; var arms: int = [1, 2, 3, 3][phase]; var a := randf() * TAU; var k := rate()
	_play("spin", k, [[4 * F, func() -> void: Sfx.play("blade", 0.7); for i in arms: game.fx.tele_lane(C, a + i * TAU / arms, 1.5, game.world.isle, 34 * F / k)], [38 * F, func() -> void: Sfx.play("blade"); blade = {"a": a, "v": 0.62 * s, "n": arms, "t": 0.0, "T": 6.4 if phase == 1 else 7.6, "tr": 0.0, "hit": 0.0, "rev": phase == 2}]], func() -> void: rest = 2.2)
func _blade_tick(dt: float) -> void:
	if blade.is_empty(): return
	blade.t += dt; blade.tr -= dt; blade.hit -= dt; var v: float = blade.v * smoothstep(0.0, 0.8, blade.t); if blade.rev: v *= -1.0 if blade.t > 4.4 else smoothstep(4.4, 3.8, blade.t)
	blade.a += v * dt; var P: Vector3 = game.player.pos - C; P.y = 0; var R: float = game.world.isle - 0.5; var r0 := 6.0 if where == CORE else 0.6
	for i in blade.n:
		var f := Vector3(sin(blade.a + i * TAU / blade.n), 0, cos(blade.a + i * TAU / blade.n))
		if blade.tr <= 0.0: game.fx.ray(C + f * r0 + Vector3.UP * 1.0, C + f * R + Vector3.UP * 1.0, 1.15, "hostile", 0.12, 0.42); var p := C + f * randf_range(r0, R); game.fx.play("im_fire", game.ground_at(p) + Vector3.UP * 0.3, 1.5, "hostile")
		if blade.hit <= 0.0 and P.dot(f) > r0 and P.dot(f) < R and absf(P.cross(f).y) < 0.75 and not game.player.invuln() and game.player.air < 1.0: blade.hit = 0.6; game.player.hurt(dmg(0.8), C)
	if blade.tr <= 0.0: blade.tr = 0.045
	if hiss <= 0.0: hiss = 2.2; Sfx.play("blade", 1.0, -3)
	if blade.t >= blade.T: blade = {}

# ---------------------------------------------------------------- the eclipse
## Everything outside a lamp is seen. The lamps are the only instruction it gives.
func _gaze() -> void:
	gaze_cd = 23.0; turn = 0.0; var w: AncientAbyss = game.world; var o: Array[int] = [8, 9, 10, 11]; o.shuffle()
	_play("gaze", 0.80, [[2 * F, func() -> void:
		game.hud.banner("Do not be seen", "Stand in a blue light"); Sfx.play("eye_open", 0.85, 5); w.seek = 1.0; spiral = {}; blade = {}; w.eye_to = 1.0
		for i in 4: var v := w.vigils[o[i]]; v.lit = i < 2; v.fuel = 1.0 if i < 2 else 0.0; if i < 2: game.fx.beam(v.p, 0.7, 14.0, "ice", 2.6, false, 1.1); Sfx.at("vigil_light", v.p, 1.0, 5)],
		[52 * F, func() -> void: _howl(); gaze = {"t": 0.0, "T": 76 * F / 0.80, "hit": 0.0, "n": 0}; w.flood_to = 1.0]], func() -> void: w.seek = 0.0; rest = 0.7)
func _gaze_tick(dt: float) -> void:
	if gaze.is_empty(): return
	gaze.t += dt; gaze.hit -= dt; game.rig.shake(0.05); glow = 5.0; var w: AncientAbyss = game.world; var P: Player = game.player
	if gaze.t > 0.25 and gaze.hit <= 0.0 and not w.kept(P.pos) and not P.dead: gaze.hit = 0.42; P.inv = minf(P.inv, 0.0); P.hurt(dmg(0.5), _head()); Sfx.play("gaze"); game.fx.ray(_head(), P.pos + Vector3.UP, 0.8, "hostile", 0.35, 1.4)
	if gaze.t >= gaze.T: gaze = {}; w.flood_to = 0.0; w.eye_to = 0.35
## Palms that walk after you round the ring, and holes where they were.
func _chase() -> void:
	var w: AncientAbyss = game.world; var P: Player = game.player
	_play("palms", rate(), [[8 * F, func() -> void: for i in 13: game.later(i * 0.26, func() -> void: if e.hp > 0.0: var p := _inside(P.pos + P.vel * (0.6 if i % 3 == 2 else 0.1)); w.palm(p, 2.4, 0.85, dmg(0.75)); if i % 3 == 0: game.later(0.95, func() -> void: w.hole(p, 2.6, 0.7, 2.6)))]])

# ---------------------------------------------------------------- what was behind it
func _flower() -> void:
	_play("howl", 1.0, [[24 * F, func() -> void: _howl(); flower = {"t": 0.0, "T": 5.0, "n": 0, "a": randf() * TAU}]], func() -> void: rest = 2.4)
func _flower_tick(dt: float) -> void:
	if flower.is_empty(): return
	flower.t += dt; while flower.n * 0.17 < flower.t:
		flower.n += 1; var o := _mouth(); var q: float = flower.n * 0.17; var inn := (C - pos).normalized()
		for i in 7:
			var b: float = flower.a + i * TAU / 7.0
			for s in [1.0, -1.0]: var v := Vector3.BACK.rotated(Vector3.UP, b + s * q * 0.62); if v.dot(inn) > 0.0: _shot(o, v * (6.0 + 1.6 * sin(q * 2.6)), 0.45, 0.42, 5.4, s * 0.10)
		if flower.n % 4 == 0: Sfx.at("choir_note", o, [1.0, 1.189, 1.335, 1.587][(flower.n / 4) % 4], 0.0, 0.0)
	if flower.t >= flower.T: flower = {}
## Both hands. One line, and then the line across it.
func _clap() -> void:
	var k := rate() * 0.80; var P: Player = game.player; turn = 0.0; var ln := func(a: float, w: float, lead: float) -> void:
		var f := Vector3(sin(a), 0, cos(a)); var c := P.pos; game.fx.tele_lane(c - f * 30.0, a, w, 60.0, lead); Sfx.at("telegraph", c, 0.55); if Probe.on: for i in range(-6, 7): game.fx.danger.append({"p": c + f * i * 4.0, "r": w * 0.5 + 0.3, "t": game.fx.now + lead})
		game.later(lead, func() -> void:
			if e.hp <= 0.0: return
			_boom(_inside(c), w * 0.7); var v: Vector3 = P.pos - c; v.y = 0; if absf(v.cross(f).y) < w * 0.5: P.hurt(dmg(1.05), c - f)
			for i in 9: var p := c + f * (i - 4) * 4.2; if Vector2(p.x - C.x, p.z - C.z).length() < game.ground.bound: game.fx.play("ex_abyss", game.ground_at(p) + Vector3.UP * 0.5, 1.5, "hostile"); if i % 2 == 0: for s in [1, -1]: _shot(p + Vector3.UP, f.cross(Vector3.UP) * s * 5.2, 0.42, 0.40, 3.4))
	var a0 := yaw; _play("clap", k, [[4 * F, func() -> void: ln.call(a0, 6.2, 39 * F / k)]], func() -> void: _play("clap2", k, [[4 * F, func() -> void: ln.call(a0 + PI / 2, 6.2, 39 * F / k)]]))

# ---------------------------------------------------------------- damage
func _calm() -> void:
	spiral = {}; blade = {}; flower = {}; gaze = {}; var w: AncientAbyss = game.world; w.flood_to = 0.0; w.seek = 0.0; game.shots.clear_hostile(); w.clear_briars(); w.stars.clear(); for i in 8: w.sect_to[i] = 0.0
func _heal_at() -> Vector3: return _inside(C + (game.player.pos - C).rotated(Vector3.UP, 0.8).limit_length(12.0))
func _next_phase() -> void:
	if state == "under" or where == UP: where = OUT; game.world.swim_to = 0.0; visible = true
	phase += 1; e.immune = [0.0, 4.6, 6.2, 5.8][phase]; game.pickups.drop_heal(_heal_at()); turn = 0.0; _calm(); game.stop = 0.14; Sfx.play("god_crack", 1.0, 2); game.hud.boss_phase(phase); Music.intensity(0.3 * phase); var w: AncientAbyss = game.world
	if phase == 1: _play("stagger", 1.0, [[70 * F, func() -> void: _howl(); glow_to = 2.6; mat.set_shader_parameter("rim_col", Color("#ffd9a0")); game.toast("The halo turns, and the floor with it", "hostile"); for i in 4: w.wedge(i * 2, 1.6, 2.4); _ring(_mouth(), 26, 6.0)]], func() -> void: rest = 0.8; dive_cd = 14.0)
	elif phase == 2: _play("stagger", 1.35, [[60 * F, func() -> void: game.toast("The light goes out", "hostile"); w.dark_to = 1.0]], func() -> void:
		_play("dive", 1.5, [[2 * F, func() -> void: game.fx.tele_circle(C, 6.6, 1.5)]], func() -> void:
			where = CORE; yaw = 0.0; w.core_hole(true); _hit_circle(C, 6.6, dmg(1.0)); d.bot = 12.5; Sfx.play("god_rise", 1.5); _burst_up(1.4)
			_play("rise", 1.0, [[14 * F, func() -> void: _howl(); w.eye_to = 0.35; glow_to = 3.2; mat.set_shader_parameter("rim_col", Color("#ff5a48")); _ring(C, 30, 6.0)]], func() -> void: rest = 0.4; gaze_cd = 4.0)))
	else: _play("unmask", 1.0, [[20 * F, func() -> void: game.stop = 0.1; Sfx.play("god_crack", 0.8, 2)], [92 * F, func() -> void:
		Sfx.play("god_crack", 1.2, 5); _howl(); game.fx.flash = 0.8; w.white_to = 1.0; w.dark_to = 0.0; w.eye_to = 1.0; glow_to = 3.6; game.fx.play("ex_abyss", _head(), 5.0, "hostile"); mat.set_shader_parameter("rim_col", Color("#fff0dc")); game.toast("It was only ever a mask", "hostile")]], func() -> void:
			_play("dive", 1.6, [], func() -> void: where = OUT; ang = 0.0; d.bot = 9.0; w.core_hole(false); w.arena(16.5); _place(); yaw = 0.0; _burst_up(1.2); _play("rise", 1.2, [[14 * F, func() -> void: _ring(_mouth(), 34, 6.6); _ring(_mouth(), 34, 5.0, 0.1)]], func() -> void: rest = 0.2)))

func on_death() -> void:
	state = "dead"; t = 0.0; where = CORE if where == CORE else OUT; visible = true; _calm(); game.stop = 0.4; game.on_boss_dying(); Sfx.play("god_death"); Music.play_set(""); game.fx.flash = 0.5; ap.play("death", 0.25); var w: AncientAbyss = game.world; w.eye_to = 0.0; w.dark_to = 0.0; w.swim_to = 0.0; w.arena(0.0); w.finale = true
	game.rig.cinema(position + Vector3.UP * 8.5, fwd() * 25.0 + Vector3(-6.0, -3.0, 0), 11.5, Vector3(0.55, 0.35, 0.25))
func dying(dt: float) -> void:
	if done: return
	var a := t; t += dt; ap.advance(dt * 0.78); _place(); var w: AncientAbyss = game.world; mat.set_shader_parameter("flash", 0.0); mat.set_shader_parameter("glow", glow_to * maxf(0.0, 1.0 - t / 5.0)); aura.light_energy = maxf(0.0, 9.0 - t * 1.6)
	for i in 7: var at := 0.3 + i * 0.6; if a < at and t >= at: game.fx.play("ex_abyss", position + Vector3(randf_range(-5, 5), randf_range(3, 12), 3.0), 2.2, "holy" if i % 2 else "arcane"); game.fx.play("de_porcelain", position + Vector3(randf_range(-4, 4), randf_range(4, 12), 4.0), 3.0, "steel"); Sfx.play("god_crack", 0.8 + i * 0.07, -8); game.rig.shake(0.3)
	if a < 4.4 and t >= 4.4: w.white_to = 0.0; w.core_hole(false)
	if a < 6.4 and t >= 6.4:
		w.dawn_to = 1.0; Sfx.play("dawn"); for v in w.vigils: if v.on: v.lit = true; v.fuel = 1.0
		for i in 60: var b := randf() * TAU; game.pickups.drop(game.ground_at(C + Vector3(cos(b), 0, sin(b)) * randf_range(2, 11)), float(d.xp) / 60.0)
	if a < 10.6 and t >= 10.6: done = true; visible = false; game.on_boss_dead()
