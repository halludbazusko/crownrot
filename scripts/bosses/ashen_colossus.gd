class_name AshenColossus extends BossBase
## Map lord of the Ashen Wasteland. It never comes ashore: it wades along the lake, reaches in, and leaves its hands where they
## can be hit. Clips give the acting; a two-bone solver puts the hands exactly on the marks.
const F := 1.0 / 30.0; const R := 26.0; const SIZE := 1.25
class Hand extends Node:      # a hand on the shore is a target of its own, and it feels more than the hill does
	var b: AshenColossus; var e: Enemies.E
	func on_hit(a: float) -> void:
		e.hp = e.maxhp
		if b.e and b.e.hp > 0.0: var g: Node = b.game; g.st.damage -= a; g.enemies.hit(b.e, a * 1.25, Vector3.ZERO, 0.0)
	func on_death() -> void: e.hp = e.maxhp
	func keep() -> bool: return b.state != "dead" and not b.done
class Arm:
	var u := -1; var l := -1; var h := -1; var s := 1.0; var at := Vector3.ZERO; var w := 0.0; var want := 0.0; var lift := 2.6; var part: Enemies.E; var down := false
var arms := {}; var ang := 0.0; var face := 0.0; var glow := 0.5; var glow_to := 0.5; var swing := {}; var jet := {}; var pour_at := 0.0; var pours := 0; var head := -1; var sink := 0.0; var deep := 0.0; var hurt_cd := 0.0; var pour_cd := 0.0; var steam := 0.0; var leaned := false

func setup(g: Node, _p: Vector3) -> void:
	game = g; body("ashen_colossus", {"rim_col": Color("#ffc890"), "rim": 0.5, "glow": 0.5, "dissolve_col": Color("#ffb43a"), "flash_col": Color("#ffe0b0"), "detail_scale": 1.0}); $Body.scale = Vector3.ONE * SIZE; head = skel.find_bone("head")
	for a in ["idle", "sleep", "lean"]: ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	for k in ["L", "R"]:
		var a := Arm.new(); a.u = _bone("armU", k); a.l = _bone("armL", k); a.h = _bone("hand", k); a.s = 1.0 if k == "L" else -1.0; arms[k] = a
	aura = OmniLight3D.new(); aura.light_color = Color("#ff8a30"); aura.light_energy = 2.0; aura.omni_range = 26.0; aura.position = Vector3(0, 6.0, 7.0); aura.light_volumetric_fog_energy = 1.5; add_child(aura); ap.play("sleep"); ap.advance(0.01); _place()
func _bone(n: String, k: String) -> int: var i := skel.find_bone(n + "." + k); return i if i >= 0 else skel.find_bone(n + "_" + k)

func entrance() -> void:
	state = "intro"; var P: Player = game.player; P.control = false; game.shots.clear_hostile(); game.world.heat = 2.0
	for i in 9: var a := i * TAU / 9.0; game.world.spike(P.pos + Vector3(cos(a), 0, sin(a)) * 1.7, 0.7, 1.4, Vector3(cos(a), 0, sin(a)) * 0.3, i * 0.03)
	game.fx.play("magma", P.pos, 1.6, "fire"); Sfx.play("tide", 0.8, 2); game.rig.shake(0.7)
	game.curtain.blink(func() -> void:
		P.pos = game.ground_at(AshenWasteland.CALDERA + Vector3(0, 0, 9.0)); P.yaw = PI; P.vel = Vector3.ZERO; game.rig.yaw = 0.0; game.rig.focus = P.pos + Vector3.UP; game.world.arena(AshenWasteland.ARENA)
		game.rig.cinema(_o() + Vector3.UP * 8.5, Vector3(-9.0, -4.5, 25.0), 8.8, Vector3(1.3, 0.25, 0.35)); game.rig.cine_w = 1.0
		game.later(0.7, func() -> void: _play("wake", 0.82, [[8 * F, func() -> void: Sfx.play("hill_groan", 0.8, 8); game.rig.shake(0.3)], [50 * F, func() -> void: _splash(1.0); Sfx.play("root_rumble", 0.6, 3)], [96 * F, func() -> void: glow_to = 1.0; _splash(1.4); Sfx.play("colossus_fist", 0.8, -4)], [128 * F, _roar]], _begin)))
func _roar() -> void:
	Sfx.play("colossus_roar"); game.rig.shake(1.0); game.fx.shock(_mouth(), 0.06, 0.5); aura.light_energy = 14.0; glow = 4.0; game.world.heat = 1.6; _splash(1.6)
	for i in 7: game.world.lob(_back(), AshenWasteland.CALDERA + Vector3(cos(i * 0.9) * 22, 0, sin(i * 0.9) * 22), 1.0, 1.8 + i * 0.1, 0.0, 0.0, 1.2, false)
func _splash(k: float) -> void:
	for i in 9: var a := i * TAU / 9.0; var p := position + Vector3(cos(a), 0, sin(a)) * 7.0; game.fx.play("magma", p, 1.5 * k, "fire")
func _begin() -> void:
	e = game.enemies.add_boss(self, d, _hit_at()); game.player.control = true; game.hud.boss_show(d.name, d.title); state = "idle"; rest = 0.8; Music.intensity(0.2)
	for k in arms: var a: Arm = arms[k]; var h := Hand.new(); h.b = self; add_child(h); a.part = game.enemies.add_boss(h, {"hp": 1e12, "r": 2.3, "h": 3.0}, Vector3(900, 0, 900)); h.e = a.part

# ---------------------------------------------------------------- engine
func rate() -> float: return [1.0, 1.12, 1.24][phase]
func fwd() -> Vector3: return Vector3(sin(face), 0, cos(face))
func _o() -> Vector3: return AshenWasteland.CALDERA + Vector3(sin(ang), 0, -cos(ang)) * R + Vector3.UP * AshenWasteland.LAKE_Y
func _hit_at() -> Vector3: var p := pos + fwd() * 8.0; p.y = 0; return p
func _head() -> Vector3: return skel.global_transform * skel.get_bone_global_pose(head).origin
func _mouth() -> Vector3: return _head() + fwd() * 2.0
func _back() -> Vector3: return pos + Vector3.UP * 13.0 - fwd() * 2.0
func _flat(p: Vector3) -> float: var v := p - pos; return atan2(v.x, v.z)

func tick(dt: float) -> void:
	flash = maxf(0.0, flash - dt * 6.0); glow = lerpf(glow, glow_to, 1.0 - exp(-dt * 1.6)); mat.set_shader_parameter("flash", flash * 0.05); mat.set_shader_parameter("glow", glow * (1.0 + 0.18 * sin(game.now * (1.6 + phase)))); aura.light_energy = move_toward(aura.light_energy, (3.0 + phase * 2.0) if state != "sleep" else 1.6, dt * 5.0); hurt_cd -= dt
	deep = move_toward(deep, 2.4 if e else 0.0, dt * 1.5)
	if state == "sleep" or state == "intro": ap.advance(dt * (0.7 if state == "sleep" else 0.0)); if state == "sleep": _place(); return
	if state == "act":
		t += dt * spd; ap.advance(dt * spd)
		while not ev.is_empty() and t >= ev[0][0]: var c: Callable = ev.pop_front()[1]; c.call()
		if t >= ap.current_animation_length - 0.05 or not ap.is_playing(): _end()
	elif state == "idle":
		fight += dt; ap.advance(dt * rate()); rest -= dt; pour_cd -= dt; var rest_clip := "lean" if leaned else "idle"
		if ap.current_animation != rest_clip: ap.play(rest_clip, 0.35)
		if leaned: for k in arms: var a: Arm = arms[k]; if a.want < 0.5: _lay(a)
		if e:
			var want := clampf(atan2(game.player.pos.x - AshenWasteland.CALDERA.x, R), -0.72, 0.72); if absf(want - ang) > 0.06: ang = move_toward(ang, want, dt * 0.16 * rate()); steam -= dt; if steam <= 0.0: steam = 0.5; game.world.heat = 0.8; game.fx.play("im_fire", position + Vector3(randf_range(-6, 6), 0.4, 6), 4.0, "fire")
		if rest <= 0.0 and not game.player.dead and e: _choose()
	if e and e.hp > 0.0 and turn > 0.0: face = rotate_toward(face, clampf(wrapf(_flat(game.player.pos) + ang, -PI, PI), -0.6, 0.6) - ang, dt * turn * 0.5)
	_swing_tick(dt); _jet_tick(dt); _place(); _solve(dt)
func _end() -> void:
	state = "idle"; turn = 1.6; var c := after; after = Callable()
	if not leaned: for k in arms: arms[k].want = 0.0
	if c.is_valid(): c.call()
func _place() -> void:
	if state == "sleep" or state == "intro": face = -ang
	position = _o() - Vector3.UP * (sink + deep); pos = Vector3(position.x, 0, position.z); rotation.y = face
	if e: e.pos = _hit_at(); e.yaw = face
	for k in arms:
		var a: Arm = arms[k]; if a.part == null: continue
		var h: Vector3 = skel.global_transform * skel.get_bone_global_pose(a.h).origin + fwd() * 1.4; a.down = a.w > 0.75 and h.y < 6.0; a.part.pos = Vector3(h.x, game.ground.height(h.x, h.z), h.z) if a.down and state != "dead" else Vector3(900, 0, 900)
func _lay(a: Arm) -> void: var q: Vector3 = AshenWasteland.CALDERA + (pos - AshenWasteland.CALDERA).normalized() * (game.ground.bound - 3.0) + fwd().cross(Vector3.UP) * -a.s * 7.5; a.at = game.ground_at(q); a.want = 1.0; a.lift = 2.4

## Bend shoulder and elbow so the wrist lands above the mark, blended over whatever the clip is doing.
func _solve(dt: float) -> void:
	for k in arms:
		var a: Arm = arms[k]; a.w = move_toward(a.w, a.want, dt * (3.4 if a.want > a.w else 1.8))
		if a.w <= 0.001: continue
		var w := smoothstep(0.0, 1.0, a.w); var inv := skel.global_transform.affine_inverse(); var U := skel.get_bone_global_pose(a.u); var L := skel.get_bone_global_pose(a.l); var H := skel.get_bone_global_pose(a.h); var tg: Vector3 = inv * (a.at + Vector3.UP * a.lift - fwd() * 1.6)
		var la := (L.origin - U.origin).length(); var lb := (H.origin - L.origin).length(); var to := tg - U.origin; var n := to.normalized(); var dd := clampf(to.length(), absf(la - lb) + 0.2, la + lb - 0.08)
		var pole := L.origin - U.origin + Vector3(a.s * 3.0, 1.5, 0); pole = (pole - n * pole.dot(n)).normalized(); var ca := clampf((la * la + dd * dd - lb * lb) / (2.0 * la * dd), -1.0, 1.0); var el := U.origin + n * la * ca + pole * la * sqrt(1.0 - ca * ca); var wr := U.origin + n * dd
		var q1 := Quaternion.IDENTITY.slerp(Quaternion((L.origin - U.origin).normalized(), (el - U.origin).normalized()), w); _set_global(a.u, Basis(q1) * U.basis)
		L = skel.get_bone_global_pose(a.l); H = skel.get_bone_global_pose(a.h); var q2 := Quaternion.IDENTITY.slerp(Quaternion((H.origin - L.origin).normalized(), (wr - L.origin).normalized()), w); _set_global(a.l, Basis(q2) * L.basis)
func _set_global(b: int, g: Basis) -> void: var p := skel.get_bone_parent(b); skel.set_bone_pose_rotation(b, (skel.get_bone_global_pose(p).basis.inverse() * g).orthonormalized().get_rotation_quaternion())

## The nearest place to `p` a hand can actually get to.
func _within(p: Vector3, a: Arm) -> Vector3:
	var o: Vector3 = pos + fwd().cross(Vector3.UP) * -a.s * 5.0; var v := p - o; v.y = 0; return game.ground_at(o + v.limit_length(19.0))
func _side() -> String: return "L" if fwd().cross(Vector3.UP).dot(game.player.pos - pos) < 0.0 else "R"

func _choose() -> void:
	var o: Array[String] = ["fist", "fist", "sweep", "both", "spit", "heave"]
	if phase >= 1: o.append_array(["breath", "breath", "open", "geysers", "fling", "climb"]); o.erase("fist")
	if phase >= 2: o.append_array(["geysers", "breath", "both"]); o.erase("climb"); o.erase("heave")
	var k: String = o.pick_random()
	while k == last: k = o.pick_random()
	if phase >= 2 and pour_cd <= 0.0: k = "pour"
	if Probe.sets.has("atk"): k = Probe.sets.atk
	last = k; rest = [1.2, 0.8, 0.5][phase]; turn = 1.6; call("_" + k)

# ---------------------------------------------------------------- the weight
func _reach(a: Arm, p: Vector3, lift := 2.6) -> void: a.at = p; a.want = 1.0; a.lift = lift
func _slam(p: Vector3, r: float, dmg: float) -> void:
	Sfx.play("colossus_fist"); game.rig.shake(0.95); game.stop = 0.03; game.fx.shock(p + Vector3.UP, 0.04, 0.8); game.fx.play("bossland", p, r * 0.30, "fire"); game.fx.play("magma", p, r * 0.36, "fire"); game.world.heat = 0.8; _hit_circle(p, r, dmg)
	for i in 10: var a := i * TAU / 10.0; game.world.spike(p + Vector3(cos(a), 0, sin(a)) * r * 0.92, randf_range(0.45, 0.7), 1.2, Vector3(cos(a), 0, sin(a)) * 0.45, 0.015 * i)
	if phase >= 1: for i in 4: var a := i * TAU / 4.0 + 0.6; game.world.pool(p + Vector3(cos(a), 0, sin(a)) * r * 1.05, 1.3, 5.0)

func _fist() -> void:
	var k := rate(); var s := _side(); var P: Player = game.player; var a: Arm = arms[s]; var c := _within(P.pos + P.vel * 0.25, a)
	_play("fist" + s, k, [[1 * F, func() -> void: game.fx.tele_circle(c, 4.2, 35 * F / k); Sfx.at("telegraph", c, 0.7)], [18 * F, func() -> void: _reach(a, c)],
		[36 * F, func() -> void: _slam(c, 4.2, e.d.dmg); _ring(c, 12 + phase * 4, 6.0)], [90 * F, func() -> void: if not leaned: a.want = 0.0]])
func _both() -> void:
	var k := rate(); var P: Player = game.player; var side := fwd().cross(Vector3.UP); var L: Arm = arms["L"]; var Q: Arm = arms["R"]; var m := P.pos; var cl := _within(m - side * 3.6, L); var cr := _within(m + side * 3.6, Q)
	_play("both", k, [[2 * F, func() -> void: for c: Vector3 in [cl, cr]: game.fx.tele_circle(c, 4.0, 40 * F / k); Sfx.at("telegraph", m, 0.6)], [22 * F, func() -> void: _reach(L, cl); _reach(Q, cr)],
		[42 * F, func() -> void: _slam(cl, 4.0, e.d.dmg); _slam(cr, 4.0, e.d.dmg); var c := (cl + cr) * 0.5; for i in 2 + phase: game.later(i * 0.42, func() -> void: if e.hp > 0.0: _ring(c, 18, 6.6, i * TAU / 36.0))], [86 * F, func() -> void: if not leaned: L.want = 0.0; Q.want = 0.0]])
## An open palm dragged along the shore. Roll through the hand, or be further away than it is long.
func _sweep() -> void:
	var k := rate() * 0.94; var s := "L" if randf() < 0.5 else "R"; var a: Arm = arms[s]; var mid := _flat(game.player.pos); var half := 0.62; var r := 19.5; turn = 0.0; var a0: float = mid + a.s * half; var a1: float = mid - a.s * half
	_play("sweep" + s, k, [[2 * F, func() -> void: game.fx.tele_cone(pos, mid, r, half, 32 * F / k); Sfx.at("telegraph", pos, 0.7)], [10 * F, func() -> void: _reach(a, game.ground_at(pos + Vector3(sin(a0), 0, cos(a0)) * 15.0), 2.0)],
		[32 * F, func() -> void: Sfx.play("boss_swing", 0.55, 5); swing = {"a": a, "a0": a0, "a1": a1, "t": 0.0, "T": 22 * F / k, "r": r, "hit": false, "tr": 0.0}], [58 * F, func() -> void: if not leaned: a.want = 0.0]])
func _swing_tick(dt: float) -> void:
	if swing.is_empty(): return
	swing.t += dt; swing.tr -= dt; var q: float = smoothstep(0.0, 1.0, clampf(swing.t / swing.T, 0.0, 1.0)); var an: float = lerpf(swing.a0, swing.a1, q); var f := Vector3(sin(an), 0, cos(an)); var a: Arm = swing.a; a.at = game.ground_at(pos + f * 15.0); game.rig.shake(0.05)
	if swing.tr <= 0.0: swing.tr = 0.035; for r in [10.0, 13.0, 16.0, 18.6]: var p: Vector3 = game.ground_at(pos + f * r); game.fx.play("step", p, 3.6, "smoke"); game.fx.lick(p + Vector3.UP * 0.5, 1.1, 0.5, 1.1)
	var w: Vector3 = game.player.pos - pos; w.y = 0
	if not swing.hit and w.length() < swing.r and absf(wrapf(atan2(w.x, w.z) - an, -PI, PI)) < 0.13 and not game.player.invuln() and game.player.air < 1.1: swing.hit = true; game.player.hurt(e.d.dmg * 0.9, pos, 1.1)
	if swing.t >= swing.T:
		if phase >= 1: for i in 9: var b: float = lerpf(swing.a0, swing.a1, i / 8.0); game.enemies.shoot(pos + Vector3(sin(b), 0, cos(b)) * 12.0 + Vector3.UP, Vector3(sin(b), 0, cos(b)) * 7.5, e.d.dmg * 0.5, 0.42, 5.0)
		swing = {}
func _spit() -> void:
	turn = 2.4; var E := []; var j := 0
	for f in [18, 40, 62]:
		var n := 9 + phase * 2 + j % 2; j += 1
		E.append([(f - 10) * F, func() -> void: game.fx.play("ca_hostile", _mouth(), 4.0, "hostile"); Sfx.at("telegraph", _mouth())])
		E.append([f * F, func() -> void:
			var o := pos + fwd() * 7.0 + Vector3.UP; var w: Vector3 = game.player.pos - o; w.y = 0; w = w.normalized(); Sfx.play("fire_boom", 0.6, 5); game.fx.play("ex_fire", _mouth(), 2.2, "fire"); game.rig.shake(0.2)
			for i in n: game.enemies.shoot(o, w.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.135) * (9.0 + phase), e.d.dmg * 0.55, 0.52, 5.0)
			if phase >= 1: game.world.lob(_mouth(), game.player.pos, 2.4, 1.2, e.d.dmg * 0.7, 5.0, 1.3)])
	_play("spit", rate(), E)
func _heave() -> void:
	_play("heave", rate(), [[10 * F, func() -> void: Sfx.play("hill_groan", 1.2, 4)], [37 * F, func() -> void:
		Sfx.play("colossus_fist", 1.3, -4); game.rig.shake(0.4); var P: Player = game.player; var c := P.pos; for i in 11 + phase * 4: var a := i * 2.399; game.later(i * 0.07, func() -> void: game.world.lob(_back(), (P.pos if i % 4 == 0 else c + Vector3(cos(a), 0, sin(a)) * 2.6 * sqrt(float(i))), 2.3, 1.5, e.d.dmg * 0.75, 6.0, 1.7))]])

# ---------------------------------------------------------------- the crack
func _breath() -> void:
	turn = 0.0; var k := rate() * 0.95; var m := _flat(game.player.pos); var s := 1.0 if randf() < 0.5 else -1.0; var a0 := m + s * 0.55; var a1 := m - s * 0.62; var pass2 := phase >= 2
	_play("breath", k, [[4 * F, func() -> void: Sfx.play("boss_charge", 0.7, 3); game.fx.tele_lane(pos + Vector3(sin(a0), 0, cos(a0)) * 5.0, a0, 3.4, 42.0, 42 * F / k); game.fx.tele_cone(pos, (a0 + a1) * 0.5, 44.0, 0.585, 42 * F / k); glow = 3.5], [46 * F, func() -> void: Sfx.play("colossus_breath"); jet = {"a0": a0, "a1": a1, "t": 0.0, "T": 82 * F / k, "tr": 0.0, "n": 0, "back": pass2}]])
func _jet_tick(dt: float) -> void:
	if jet.is_empty(): return
	jet.t += dt; jet.tr -= dt; var q: float = clampf(jet.t / jet.T, 0.0, 1.0); if jet.back: q = clampf(q * 2.0, 0.0, 1.0) if q < 0.5 else 1.0 - (q - 0.5) * 2.0
	var an: float = lerpf(jet.a0, jet.a1, smoothstep(0.0, 1.0, q)); face = rotate_toward(face, clampf(wrapf(an + ang, -PI, PI), -0.7, 0.7) - ang, dt * 1.5); var f := Vector3(sin(an), 0, cos(an)); game.rig.shake(0.045); var m := _mouth(); glow = 3.0
	if jet.tr <= 0.0:
		jet.tr = 0.04; jet.n += 1; var land: Vector3 = game.ground_at(pos + f * 9.0) + Vector3.UP * 0.8
		for i in 4: var p := m.lerp(land, (i + randf()) / 4.0); game.fx.lick(p, randf_range(1.0, 1.5), 0.30, 1.4)
		for i in 9: var p: Vector3 = game.ground_at(pos + f * (9.0 + 3.8 * (i + randf()))); game.fx.lick(p + Vector3.UP * randf_range(0.4, 1.2), randf_range(1.1, 1.8), randf_range(0.35, 0.6), 1.3)
		if jet.n % 4 == 0: game.fx.decal(game.ground_at(pos + f * 26.0), Vector2(3.4, 36.0), an, 9, "fire", 1.8, 1.7)
		if jet.n % 9 == 0: var p: Vector3 = pos + f * randf_range(12.0, 40.0); game.world.pool(p, 1.5, 4.5)
	var w: Vector3 = game.player.pos - pos; w.y = 0
	if w.dot(f) > 4.0 and absf(w.cross(f).y) < 1.6 and hurt_cd <= 0.0 and not game.player.invuln() and not game.world.is_cold(game.player.pos): hurt_cd = 0.5; game.player.hurt(e.d.dmg * 0.8, pos)
	if jet.t >= jet.T: jet = {}
func _open() -> void:
	_play("roar", rate(), [[20 * F, func() -> void: _roar(); game.world.call_tide(1.7, 3.2); game.toast("The seams are opening", "hostile")], [44 * F, func() -> void: for i in 5 + phase * 2: game.later(i * 0.45, func() -> void: if e.hp > 0.0: game.world.geyser(game.player.pos + game.player.vel * 0.3, 2.0, 0.95, e.d.dmg * 0.65))]])
func _geysers() -> void:
	var k := rate(); var c := game.player.pos as Vector3; var o := randf() * TAU
	_play("spit", k, [[6 * F, func() -> void: Sfx.play("root_rumble", 0.8, 2); for i in 7: game.world.geyser(c + Vector3(cos(o + i * TAU / 7), 0, sin(o + i * TAU / 7)) * 5.0, 2.1, 1.3, e.d.dmg * 0.7)],
		[30 * F, func() -> void: game.world.geyser(c, 3.2, 1.1, e.d.dmg * 0.8, 5.0); for i in 11: game.world.geyser(c + Vector3(cos(o + i * TAU / 11), 0, sin(o + i * TAU / 11)) * 9.0, 2.1, 1.25, e.d.dmg * 0.7)],
		[56 * F, func() -> void: var P: Vector3 = game.player.pos; var f := Vector3(cos(o), 0, sin(o)); for i in range(-4, 5): game.world.geyser(P + f * i * 4.2, 2.1, 1.0, e.d.dmg * 0.7); game.world.geyser(P + f.cross(Vector3.UP) * i * 4.2, 2.1, 1.35, e.d.dmg * 0.7)]])
func _fling() -> void:
	var s := _side(); var a: Arm = arms[s]
	_play("fling" + s, rate(), [[2 * F, func() -> void: if leaned: a.want = 0.0; Sfx.play("pour", 1.5, -8)], [40 * F, func() -> void:
		var h: Vector3 = skel.global_transform * skel.get_bone_global_pose(a.h).origin; var m := _flat(game.player.pos); var ds: float = (game.player.pos - pos).length(); Sfx.play("magma", 0.7, 6); game.fx.play("magma", h, 2.4, "fire")
		for i in 9 + phase * 2: var an := m + (i % 5 - 2) * 0.17 + randf_range(-0.03, 0.03); game.world.lob(h, pos + Vector3(sin(an), 0, cos(an)) * (ds - 4.0 + 4.6 * (i / 5) + randf_range(-0.6, 0.6)), 2.2, 1.2 + i * 0.05, e.d.dmg * 0.65, 6.5, 1.1)]])
func _climb() -> void:
	_play("roar", rate(), [[22 * F, func() -> void:
		game.toast("Sparks climb out of the lake", "hostile"); _roar()
		for i in 18 + phase * 6: var an := lerpf(PI * 1.15, PI * 1.85, (i % 18) / 17.0); var p: Vector3 = AshenWasteland.CALDERA + Vector3(cos(an), 0, sin(an)) * (game.ground.bound - 1.5 - i / 18); game.enemies.spawn("cinderling" if i % 9 else "stakebound", game.ground_at(p)); game.fx.play("im_fire", game.ground_at(p) + Vector3.UP * 0.4, 1.8, "fire")]])

# ---------------------------------------------------------------- the casting
## The whole shore is the mark. Whoever is standing where a cold bell has just been rung keeps their feet.
func _pour() -> void:
	turn = 0.0; pours += 1; pour_cd = 21.0; var L: Arm = arms["L"]; var Q: Arm = arms["R"]; L.want = 0.0; Q.want = 0.0; var lead := 112 * F; var C := AshenWasteland.CALDERA
	_play("pour", 1.0, [[4 * F, func() -> void: Sfx.play("hill_groan", 0.7, 10); for b in game.world.bells: if Vector2(b.p.x - C.x, b.p.z - C.z).length() < game.ground.bound: b.k = 1.0],
		[18 * F, func() -> void: game.hud.banner("Ring the bell", "The lake is coming over the shore"); game.world.pour_t = lead; Sfx.play("tide_warn", 0.7, 5); game.fx.tele_circle(C, game.ground.bound + 1.0, lead); game.fx.danger.clear(); for b in game.world.bells: if b.k >= 1.0 and Vector2(b.p.x - C.x, b.p.z - C.z).length() < game.ground.bound: game.fx.beam(b.p, 0.5, 12.0, "ice", lead, false, 0.9)],
		[62 * F, func() -> void: Sfx.play("pour"); glow = 6.0; game.world.heat = 2.0; _splash(1.8)],
		[130 * F, func() -> void:
			_slam(C + (pos - C).normalized() * 12.0, 5.0, 0.0); Sfx.play("tide", 0.6, 6); game.fx.flash = 0.35; game.rig.shake(1.0); game.world.pour_t = 0.0
			for r in 6: for i in 6 + r * 4: var an := i * TAU / (6 + r * 4) + r; var p: Vector3 = game.ground_at(C + Vector3(cos(an), 0, sin(an)) * (2.0 + r * 3.0)); if not game.world.is_cold(p): game.later(0.02 * r, func() -> void: game.fx.play("im_fire", p + Vector3.UP * 0.5, 3.4, "fire"); game.world.spike(p, randf_range(0.3, 0.55), 1.0)); if (i + r) % 3 == 0: game.world.pool(p, 1.9, 3.2)
			if not game.world.is_cold(game.player.pos): game.player.hurt(e.d.dmg * 2.2, pos)
			else: game.fx.play("ex_ice", game.player.pos + Vector3.UP, 2.0, "ice"); Sfx.play("cold_bell", 1.5, -6)]], func() -> void: rest = 1.6)

# ---------------------------------------------------------------- damage
func _next_phase() -> void:
	phase += 1; e.immune = 4.2; game.pickups.drop_heal(game.director.ring_point(6.0)); turn = 0.0; swing = {}; jet = {}; game.world.pour_t = 0.0; game.shots.clear_hostile(); game.world.clear_briars(); game.stop = 0.12; Sfx.play("hill_groan", 1.3, 8); game.hud.boss_phase(phase); Music.intensity(0.45 * phase); for k in arms: arms[k].want = 0.0
	_play("stagger", 1.0, [[30 * F, func() -> void: game.fx.play("ex_magma", _mouth() - Vector3.UP * 3.0, 4.0, "fire"); Sfx.play("colossus_fist", 1.4)], [78 * F, func() -> void:
		_roar(); glow_to = [0.5, 1.25, 1.9][phase]; mat.set_shader_parameter("rim_col", Color("#ff9a50") if phase == 1 else Color("#ff5a2a"))
		if phase == 1: game.toast("The crust has split", "hostile"); _ring(pos + fwd() * 8.0, 26, 6.0)
		else: leaned = true; pour_cd = 5.0; game.world.arena(16.0); game.toast("It climbs onto the shore", "hostile"); _ring(pos + fwd() * 8.0, 30, 6.0); _ring(pos + fwd() * 8.0, 30, 4.6, 0.1)]], func() -> void: state = "idle"; turn = 1.6; rest = 0.4)

func on_death() -> void:
	state = "dead"; t = 0.0; swing = {}; jet = {}; leaned = false; game.world.pour_t = 0.0; game.shots.clear_hostile(); game.stop = 0.35; game.on_boss_dying(); game.world.cooling = true; Sfx.play("colossus_death"); ap.play("death", 0.25); game.fx.flash = 0.25
	for k in arms: var a: Arm = arms[k]; a.want = 0.0; if a.part: a.part.hp = 0.0; a.part.pos = Vector3(900, 0, 900)
	game.rig.cinema(position + Vector3.UP * 7.5, fwd() * 26.0 + Vector3(-7.0, 2.5, 0), 9.6, Vector3(0.6, 0.12, 0.2))
func dying(dt: float) -> void:
	if done: return
	var a := t; t += dt; ap.advance(dt * 0.85); _place(); _solve(dt); mat.set_shader_parameter("flash", 0.0); mat.set_shader_parameter("wither", clampf((t - 0.6) / 5.5, 0.0, 1.0)); mat.set_shader_parameter("glow", glow_to * maxf(0.0, 1.0 - t / 6.0)); aura.light_energy = maxf(0.0, 9.0 - t * 1.5); deep = lerpf(3.4, -0.6, smoothstep(3.0, 7.0, t)) if t > 0.8 else lerpf(deep, 3.4, dt * 4.0)
	for i in 8: var at := 0.4 + i * 0.7; if a < at and t >= at: game.fx.play("erupt", position + Vector3(randf_range(-6, 6), randf_range(2, 11), 4.0), 3.6, "smoke"); game.fx.play("im_ice", position + Vector3(randf_range(-6, 6), randf_range(2, 10), 5.0), 3.0, "smoke"); Sfx.play("colossus_fist", 0.7 + i * 0.07, -10); game.rig.shake(0.3)
	if a < 2.0 and t >= 2.0: game.world.arena(0.0)
	if a < 6.6 and t >= 6.6:
		game.fx.shock(position + Vector3.UP * 6, 0.07, 0.6); game.rig.shake(0.7); Sfx.play("cold_bell", 0.5, 3); Sfx.play("evolve", 0.8); game.fx.play("evolve", game.player.pos + Vector3.UP * 0.2, 1.0, "ice")
		for i in 60: game.pickups.drop(game.ground_at(AshenWasteland.CALDERA + Vector3(randf_range(-9, 9), 0, randf_range(-14, 2))), float(d.xp) / 60.0)
	if a < 8.4 and t >= 8.4: done = true; game.on_boss_dead()
