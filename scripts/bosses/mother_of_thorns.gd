class_name MotherOfThorns extends BossBase
## Map lord of the Cursed Forest. She is a place, not a duel: rooted, nine metres tall, and she takes the ground away a piece at a time.
const F := 1.0 / 30.0      # clips were keyed in frames
var face := 0.0; var twist := 0.0; var hips := -1; var home := Vector3.ZERO; var under := false; var roses: Array[Dictionary] = []; var worn: Array[Node3D] = []; var worn_k := 0.0; var spin := 0.0
var arms: MultiMesh; var arm_n := 0; var arm_a := 0.0; var arm_w := 0.0; var arm_t := 0.0; var arm_hit := 0.0; var glow := 1.6; var spores := 0.0

func setup(g: Node, p: Vector3) -> void:
	game = g; pos = p; home = p; body("mother_of_thorns", {"rim_col": Color("#c6cf86"), "rim": 0.55, "glow": 1.6, "dissolve_col": Color("#ff4a5a"), "flash_col": Color("#ffd0b0"), "detail_scale": 1.0}); hips = skel.find_bone("hips")
	for a in ["idle", "sleep", "hold"]: ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	aura = OmniLight3D.new(); aura.light_color = Color("#ff4a3a"); aura.light_energy = 1.2; aura.omni_range = 15.0; aura.position = Vector3(0, 5.2, 1.6); aura.light_volumetric_fog_energy = 1.5; add_child(aura); ap.play("sleep"); ap.advance(0.01); _place()
	arms = MultiMesh.new(); arms.transform_format = MultiMesh.TRANSFORM_3D; arms.use_custom_data = true; arms.mesh = Assets.mesh_of("res://assets/environments/cursed_forest/briar_b.glb"); arms.instance_count = 64; arms.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new(); mi.multimesh = arms; mi.material_override = Assets.bind(Assets.shader_mat("res://shaders/environment/growth.gdshader", {"tall": 1.5, "heat": Color(3.2, 0.30, 0.14)})); mi.top_level = true; mi.custom_aabb = AABB(Vector3(-90, -20, -90), Vector3(180, 60, 180)); add_child(mi); for i in 64: arms.set_instance_custom_data(i, Color(-1000.0, 1e6, randf(), 4.0))
	var rm := Assets.mesh_of("res://assets/environments/cursed_forest/rose.glb")      # the roses she will wear when she blooms
	for q in [["chest", Vector3(0.95, 1.3, 0.45), 0.75], ["chest", Vector3(-1.0, 1.25, 0.40), 0.85], ["armL.L", Vector3(0, 0.3, 0.2), 0.5], ["armL.R", Vector3(0, 0.3, 0.2), 0.5], ["head", Vector3(0.35, 0.75, 0.15), 0.42], ["head", Vector3(-0.3, 0.85, 0.1), 0.5], ["base", Vector3(1.2, 1.3, 1.1), 0.9], ["base", Vector3(-1.3, 0.9, 1.0), 1.0], ["base", Vector3(0.2, 0.7, 1.7), 0.7]]:
		var i := skel.find_bone(q[0]); if i < 0: i = skel.find_bone(String(q[0]).replace(".", "_"))
		if i < 0: continue
		var at := BoneAttachment3D.new(); skel.add_child(at); at.bone_idx = i; var m := MeshInstance3D.new(); m.mesh = rm; m.material_override = Assets.prop(0.0); m.position = q[1]; m.rotation = Vector3(0.9, randf() * TAU, 0); m.scale = Vector3.ONE * 0.001; m.set_meta("s", q[2]); m.visible = false; at.add_child(m); worn.append(m)

func entrance() -> void:
	state = "intro"; var P: Player = game.player; P.control = false; game.shots.clear_hostile()
	for i in 7: var a := i * TAU / 7.0; game.world.spike(P.pos + Vector3(cos(a), 0, sin(a)) * 1.5, 1.0, 1.4, Vector3(-cos(a), 0, -sin(a)) * 0.45, i * 0.03)      # the ground takes you to her
	game.fx.play("erupt", P.pos, 2.0, "hostile"); Sfx.play("root_rumble", 0.8, 4); game.rig.shake(0.6)
	game.curtain.blink(func() -> void:
		P.pos = game.ground_at(home + Vector3(0, 0, 15.5)); P.yaw = PI; P.vel = Vector3.ZERO; game.rig.yaw = 0.0; game.rig.focus = P.pos + Vector3.UP; game.world.arena(22.0)
		game.rig.cinema(home + Vector3.UP * 4.2, Vector3(-7.0, -1.2, 16.5), 8.2, Vector3(1.0, 0.45, -0.25)); game.rig.cine_w = 1.0
		game.later(0.9, func() -> void: _play("wake", 0.78, [[24 * F, func() -> void: Sfx.play("root_rumble", 0.7, 3); game.rig.shake(0.4)], [52 * F, func() -> void: Sfx.play("root_rumble", 0.9, 2); _dust(6.0)], [84 * F, _wail]], _begin)))

func _wail() -> void:
	Sfx.play("mother_wail"); game.rig.shake(0.9); game.fx.shock(pos + Vector3.UP * 6, 0.05, 0.55); game.fx.play("bossland", pos + Vector3.UP * 0.4, 1.4, "hostile"); aura.light_energy = 5.0; glow = 6.0
	for i in 18: var a := i * TAU / 18.0; game.world.spike(pos + Vector3(cos(a), 0, sin(a)) * 6.8, 0.9, 1.8, Vector3(cos(a), 0, sin(a)) * 0.4, 0.02 * i)
func _dust(r: float) -> void: for i in 8: var a := i * TAU / 8.0; game.fx.play("step", game.ground_at(pos + Vector3(cos(a), 0, sin(a)) * r), 3.5, "smoke")
func _begin() -> void: e = game.enemies.add_boss(self, d, pos); game.player.control = true; game.hud.boss_show(d.name, d.title); state = "idle"; rest = 0.9; Music.intensity(0.2)

# ---------------------------------------------------------------- engine
func rate() -> float: return [1.0, 1.10, 1.22][phase]
func fwd() -> Vector3: return Vector3(sin(face), 0, cos(face))
func tick(dt: float) -> void:
	flash = maxf(0.0, flash - dt * 6.0); mat.set_shader_parameter("flash", flash * 0.05); mat.set_shader_parameter("glow", glow * (1.0 + 0.25 * sin(game.now * (2.0 + phase)))); aura.light_energy = move_toward(aura.light_energy, 1.2 + phase * 1.1 if state != "sleep" else 0.9, dt * 2.0)
	if state == "sleep" or state == "intro": ap.advance(dt); _place(); return
	if state == "act":
		t += dt * spd; ap.advance(dt * spd)
		while not ev.is_empty() and t >= ev[0][0]: var c: Callable = ev.pop_front()[1]; c.call()
		if t >= ap.current_animation_length - 0.05 and ap.get_animation(ap.current_animation).loop_mode == Animation.LOOP_NONE or not ap.is_playing(): _end()
	elif state == "idle":
		fight += dt; ap.advance(dt * rate()); rest -= dt
		if ap.current_animation != "idle": ap.play("idle", 0.3)
		if rest <= 0.0 and not game.player.dead: _choose()
	elif state == "hold":
		t += dt; ap.advance(dt)
		while not ev.is_empty() and t >= ev[0][0]: var c: Callable = ev.pop_front()[1]; c.call()
	_roses(dt); _arms(dt)
	if e and e.hp > 0.0 and turn > 0.0: var w := dir_to(); face = rotate_toward(face, atan2(w.x, w.z), dt * turn)
	if absf(wrapf(face - yaw, -PI, PI)) > 1.0 and not under: yaw = rotate_toward(yaw, face, dt * 0.85); spores -= dt; if spores <= 0.0: spores = 0.35; _dust(4.5); Sfx.at("root_rumble", pos, 1.3, -12)
	var P: Player = game.player; var v := P.pos - pos; v.y = 0      # nobody walks through her
	if not under and not P.dead and P.control and v.length() < 3.3: var q: Vector2 = game.ground.resolve(Vector2(pos.x, pos.z) + Vector2(v.x, v.z).normalized() * 3.3, 0.42); P.pos = game.ground_at(Vector3(q.x, 0, q.y))
	_place()
func _end() -> void:
	state = "idle"; turn = 1.6; var c := after; after = Callable()
	if c.is_valid(): c.call()
func _place() -> void:
	pos.y = game.ground.height(pos.x, pos.z); position = pos; rotation.y = yaw; twist = clampf(wrapf(face - yaw, -PI, PI), -1.7, 1.7)
	if hips >= 0 and state != "dead": skel.set_bone_pose_rotation(hips, Quaternion(Vector3.UP, twist) * skel.get_bone_pose_rotation(hips))
	if e: e.pos = pos; e.yaw = yaw
	if not worn.is_empty() and worn[0].visible and state != "dead": worn_k = minf(1.0, worn_k + 0.012); for m in worn: m.scale = Vector3.ONE * float(m.get_meta("s")) * smoothstep(0.0, 1.0, worn_k)

func _choose() -> void:
	var o: Array[String] = ["fan", "lanes", "sweep", "grasp", "call"]; var dist: float = (game.player.pos - pos).length()
	if dist < 9.0: o.append_array(["sweep", "sweep"])
	if phase >= 1: o.append_array(["bloom", "bloom", "petals", "burrow"])
	if phase >= 2: o.append_array(["clock", "clock", "petals"]); o.erase("call")
	var k: String = o.pick_random()
	while k == last: k = o.pick_random()
	last = k; rest = [1.1, 0.75, 0.45][phase]; turn = 1.6; call("_" + k)

# ---------------------------------------------------------------- the ground
func _thorn(p: Vector3, v: Vector3, dmg: float, size := 0.62, life := 5.0, curl := 0.0) -> void:
	var q := Projectiles.P.new(); q.hostile = true; q.elem = "hostile"; q.mode = 8; q.solid = 0; q.size = size; q.rad = size * 0.62; q.pos = p; q.vel = v; q.life = life; q.dmg = dmg; q.tail = 1.3; q.turn = curl; q.inten = 1.3; game.shots.add(q)
func _hand(s: float) -> Vector3: return pos + fwd() * 3.2 + fwd().cross(Vector3.UP) * -s * 2.2 + Vector3.UP * 1.2

func _fan() -> void:
	turn = 2.6; var E := []; var k := 0
	for f in [24, 44, 64]:
		var s := 1.0 if k % 2 == 0 else -1.0; var odd := k; k += 1
		E.append([(f - 12) * F, func() -> void: game.fx.play("ca_hostile", _hand(s) + Vector3.UP * 3.0, 2.6, "hostile"); Sfx.at("telegraph", pos)])
		E.append([f * F, func() -> void: var n := 7 + phase * 2 + odd % 2; var o := _hand(s); var w: Vector3 = game.player.pos - o; w.y = 0; w = w.normalized(); Sfx.play("boss_swing", 1.3); for i in n: _thorn(o, w.rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.15) * (9.5 + phase * 1.2), e.d.dmg * 0.55)])
	_play("throw", rate(), E)

func _lanes() -> void:
	turn = 0.0; var n := 3 + phase * 2; var k := rate(); var a0 := atan2(dir_to().x, dir_to().z); var L := []
	for i in n: L.append(a0 + (i - (n - 1) * 0.5) * (0.42 if phase < 2 else 0.36))
	_play("slam", k, [[10 * F, func() -> void: Sfx.at("telegraph", pos); for a: float in L: game.fx.tele_lane(pos + Vector3(sin(a), 0, cos(a)) * 3.0, a, 2.1, 22.0, 28 * F / k)],
		[38 * F, func() -> void:
			Sfx.play("boss_slam"); game.rig.shake(0.8); game.fx.shock(pos + fwd() * 5 + Vector3.UP, 0.035, 0.8); game.fx.play("bossland", pos + fwd() * 4.5, 0.9, "hostile"); _hit_circle(pos + fwd() * 4.5, 3.6, e.d.dmg)
			for a: float in L: game.enemies._roots_line(pos + Vector3(sin(a), 0, cos(a)) * 3.0, Vector3(sin(a), 0, cos(a)), 22.0, e.d.dmg * 0.8)
			if phase >= 1: for i in 3: game.world.briar(pos + Vector3(sin(a0 + i - 1), 0, cos(a0 + i - 1)) * 13.0, 2.0, 1.2, 9.0)]])

func _sweep() -> void:
	var k := rate() * 0.92; var r := 13.5; turn = 2.2
	_play("sweep", k, [[8 * F, func() -> void: turn = 0.0; game.fx.tele_cone(pos, face, r, 1.45, 31 * F / k); Sfx.at("telegraph", pos)],
		[37 * F, func() -> void: Sfx.play("boss_swing", 0.7, 3); game.rig.shake(0.5); for h in 3: game.fx.arc(pos + Vector3.UP * (0.8 + h * 0.9), face, r - h * 1.6, 3.0, "hostile", 0.45, -1.0, 0.2, 1.5)],
		[40 * F, func() -> void:
			var w: Vector3 = game.player.pos - pos; w.y = 0; if w.length() < r and absf(wrapf(atan2(w.x, w.z) - face, -PI, PI)) < 1.45: game.player.hurt(e.d.dmg, pos)
			for i in 12: var a := face - 1.4 + i * 0.255; game.fx.play("step", game.ground_at(pos + Vector3(sin(a), 0, cos(a)) * (r - 1.5)), 3.0, "smoke")
			if phase >= 1: for i in 11: var a := face - 1.4 + i * 0.28; _thorn(pos + Vector3(sin(a), 0, cos(a)) * 6.0 + Vector3.UP, Vector3(sin(a), 0, cos(a)) * 7.0, e.d.dmg * 0.5)]])

func _grasp() -> void:
	var E := []; var n := 5 + phase * 2
	for i in n: E.append([(18 + i * 48.0 / n) * F, func() -> void: var P: Player = game.player; game.world.roots(P.pos + P.vel * (0.40 if i % 2 else 0.0), 2.0, 0.85, e.d.dmg * 0.75, 1.15)])
	E.append([68 * F, func() -> void: 
		var c: Vector3 = game.player.pos; if phase > 0: game.world.roots(c, 1.7, 1.5, e.d.dmg * 0.75)
		for i in 9: game.world.roots(c + Vector3(cos(i * TAU / 9), 0, sin(i * TAU / 9)) * 4.8, 1.55, 1.15, e.d.dmg * 0.7)])
	_play("grasp", rate(), E)

func _call() -> void:
	_play("call", rate(), [[24 * F, func() -> void:
		game.toast("She calls her children", "hostile"); Sfx.play("mother_wail", 1.35, -8)
		for i in 14 + phase * 6: game.enemies.spawn("briarling" if i % 6 else "sporecap", game.ground_at(home + Vector3(cos(i * 0.9), 0, sin(i * 0.9)) * randf_range(12.0, 18.0)))
		var pp: Vector3 = game.player.pos; for i in 5 + phase: var a := i * 2.399; game.world.briar(pp + Vector3(cos(a), 0, sin(a)) * (3.0 + sqrt(i * 5.0)), 1.7, 1.3, 11.0)]])

# ---------------------------------------------------------------- bloom
func _bloom() -> void:
	_play("call", rate(), [[26 * F, func() -> void:
		Sfx.play("bloom"); var a := randf() * TAU
		for i in 3 + phase: var q: Vector3 = game.ground_at(home + Vector3(cos(a + i * TAU / (3 + phase)), 0, sin(a + i * TAU / (3 + phase))) * (13.0 if phase < 2 else 11.0)); game.fx.tele_circle(q, 1.7, 1.1); roses.append({"p": q, "t": -1.1, "k": 0.0, "a": randf() * TAU, "s": 1.0 if i % 2 else -1.0, "up": false})]])
func _roses(dt: float) -> void:
	var keep: Array[Dictionary] = []
	for r in roses:
		r.t += dt
		if r.t > 0.0 and not r.up: r.up = true; game.world.fx.L.rose.put(Transform3D(Basis(Vector3.UP, randf() * TAU).scaled(Vector3.ONE * 1.5), r.p + Vector3.UP * 0.35), Color.WHITE, Color(game.fx.now, 7.2, randf(), 2.2)); game.fx.play("petals", r.p + Vector3.UP * 0.6, 1.3, "hostile"); _hit_circle(r.p, 1.7, e.d.dmg * 0.6)
		if r.t > 0.7 and r.t < 6.2 and e and e.hp > 0.0:
			r.k -= dt
			if r.k <= 0.0: r.k = 0.26; r.a += 0.33 * r.s; for i in 2: game.enemies.shoot(r.p + Vector3.UP, Vector3.BACK.rotated(Vector3.UP, r.a + i * PI) * 4.6, e.d.dmg * 0.45, 0.40, 5.0, 0.10 * r.s)
		if r.t < 7.0: keep.append(r)
	roses = keep

func _petals() -> void:
	var s := 1.0 if randf() < 0.5 else -1.0; var n := 4 + phase
	_play("call", rate(), [[14 * F, func() -> void: Sfx.at("boss_charge", pos); game.fx.play("ca_hostile", pos + Vector3.UP * 5, 5.0, "hostile")]], func() -> void:
		state = "hold"; t = 0.0; ap.play("hold", 0.2); ev = []; spin = randf() * TAU
		for w in 40: ev.append([0.1 + w * 0.10, func() -> void: 
			spin += 0.17 * s * (1.0 if w < 20 else -1.0); if w % 5 == 0: Sfx.at("enemy_shot", pos, 0.8)
			for i in n: game.enemies.shoot(pos + Vector3.UP * 1.2 + Vector3.BACK.rotated(Vector3.UP, spin + i * TAU / n) * 2.5, Vector3.BACK.rotated(Vector3.UP, spin + i * TAU / n) * 6.0, e.d.dmg * 0.5, 0.42, 5.0)])
		ev.append([4.4, _end]))

func _burrow() -> void: _dive(Vector3.INF, Callable())
func _dive(to: Vector3, then: Callable) -> void:
	turn = 0.0; _play("down", 1.25 * rate(), [[10 * F, func() -> void: Sfx.play("root_rumble", 0.8, 4); game.rig.shake(0.5); _dust(5.0)], [40 * F, func() -> void: under = true; e.immune = 30.0; e.state = Enemies.RISE; game.fx.play("bossland", pos, 1.0, "smoke")]], func() -> void:
		state = "hold"; t = 0.0; visible = false; ev = []; var n := 3 + phase if to == Vector3.INF else 1
		for i in n: ev.append([0.2 + i * 0.5, func() -> void: var P: Player = game.player; game.world.roots(P.pos + P.vel * 0.3, 2.3, 0.75, e.d.dmg * 0.7, 1.2); game.rig.shake(0.2)])
		ev.append([0.3 + n * 0.5, func() -> void:
			var c: Vector3 = game.player.pos - home; c.y = 0; pos = game.ground_at(home + c.limit_length(maxf(2.0, game.ground.bound - 9.0)) if to == Vector3.INF else to); game.fx.tele_circle(pos, 6.0, 1.15); Sfx.at("telegraph", pos, 0.7); Sfx.play("root_rumble", 0.7, 3)])
		ev.append([0.3 + n * 0.5 + 1.0, func() -> void:
			visible = true; under = false; face = atan2(dir_to().x, dir_to().z); yaw = face; _play("up", 1.0, [[5 * F, func() -> void:
				e.immune = 0.0; e.state = Enemies.MOVE; Sfx.play("boss_slam", 0.8, 3); game.rig.shake(1.0); game.fx.play("bossland", pos, 1.6, "hostile"); game.fx.shock(pos + Vector3.UP * 2, 0.05, 0.7); _hit_circle(pos, 6.0, e.d.dmg * 1.1); _ring(pos, 16 + phase * 4, 6.5)
				for i in 14: var a := i * TAU / 14.0; game.world.spike(pos + Vector3(cos(a), 0, sin(a)) * 5.6, 0.95, 1.3, Vector3(cos(a), 0, sin(a)) * 0.4)]], then)]))

# ---------------------------------------------------------------- hunger
func _clock() -> void:
	if pos.distance_to(home) > 1.5: _dive(home, _clock); return
	turn = 0.0; var n := 3; arm_a = atan2(dir_to().x, dir_to().z) + TAU / 6.0
	_play("call", 1.0, [[12 * F, func() -> void: Sfx.at("telegraph", pos, 0.7); game.toast("Walk with it, or jump over it", "hostile"); for i in n: game.fx.tele_lane(pos, arm_a + i * TAU / n, 2.2, game.ground.bound, 1.5)],
		[57 * F, func() -> void: arm_n = n; arm_t = 0.0; arm_w = 0.0; Sfx.play("thorn_burst", 0.6, 6); Sfx.play("root_rumble", 0.7, 3); game.rig.shake(0.6)]], func() -> void:
		state = "hold"; t = 0.0; ap.play("hold", 0.2); ev = []
		for i in 5: ev.append([1.2 + i * 1.6, func() -> void: game.world.roots(game.player.pos, 1.7, 0.95, e.d.dmg * 0.7)])
		ev.append([9.2, func() -> void: arm_t = maxf(arm_t, 9.6)]); ev.append([9.9, func() -> void: turn = 1.6; _end()]))
func _arms(dt: float) -> void:
	if arm_n == 0: arms.visible_instance_count = 0; return
	arm_t += dt; var up := smoothstep(0.0, 0.5, arm_t) * smoothstep(10.2, 9.6, arm_t); var want := (0.46 if arm_t < 5.0 else -0.52) * smoothstep(0.4, 1.4, arm_t); arm_w = move_toward(arm_w, want, dt * 0.55); arm_a += arm_w * dt; arm_hit -= dt; var c := 0; var R: float = game.ground.bound + 0.6
	for i in arm_n:
		var a := arm_a + i * TAU / arm_n; var f := Vector3(sin(a), 0, cos(a)); var q := 3.4
		while q < R and c < 64:
			var p: Vector3 = game.ground_at(pos + f * q); arms.set_instance_transform(c, Transform3D(Basis(Vector3.UP, a + sin(q * 3.0) * 0.6) * Basis.from_scale(Vector3(0.85, (0.9 + 0.25 * sin(q * 2.0 + game.now * 3.0)) * maxf(up, 0.02), 0.95)), p - Vector3.UP * (1.0 - up) * 0.8)); c += 1; q += 1.15
		var w: Vector3 = game.player.pos - pos; w.y = 0; var al := w.dot(f)
		if up > 0.8 and al > 2.5 and absf(w.cross(f).y) < 0.95 and arm_hit <= 0.0 and not game.player.invuln() and game.player.air < 0.9: arm_hit = 0.5; game.player.hurt(e.d.dmg * 0.75, game.player.pos - f.cross(Vector3.UP) * signf(arm_w))
	arms.visible_instance_count = c
	if arm_t > 10.2 or (e and e.hp <= 0.0): arm_n = 0

# ---------------------------------------------------------------- damage
func _next_phase() -> void:
	phase += 1; e.immune = 4.2; e.state = Enemies.MOVE; under = false; visible = true; arm_n = 0; roses.clear(); game.pickups.drop_heal(game.director.ring_point(6.0)); turn = 0.0; game.shots.clear_hostile(); game.world.clear_briars(); game.stop = 0.12; Sfx.play("mother_wail", 0.8, 2); game.hud.boss_phase(phase); Music.intensity(0.45 * phase)
	_play("stagger", 0.95, [[60 * F, func() -> void:
		if phase == 1: for m in worn: m.visible = true
		if phase == 1: Sfx.play("bloom"); game.fx.play("petals", pos + Vector3.UP * 5, 5.0, "hostile"); game.toast("She blooms", "hostile")
		else: game.world.arena(17.0); game.toast("She is hungry", "hostile")], [78 * F, func() -> void: _wail(); glow = 6.0 + phase * 4.0; mat.set_shader_parameter("rim_col", Color("#ff9a8a") if phase == 1 else Color("#ff4a3a")); _ring(pos, 26, 6.0); _ring(pos, 26, 4.6, 0.12)]], func() -> void: state = "idle"; turn = 1.6; rest = 0.4)

func on_death() -> void:
	state = "dead"; t = 0.0; arm_n = 0; arms.visible_instance_count = 0; roses.clear(); visible = true; game.shots.clear_hostile(); game.stop = 0.35; game.on_boss_dying(); ap.play("death", 0.2); Sfx.play("mother_death"); game.fx.flash = 0.2; game.rig.cinema(pos + Vector3.UP * 4.4, fwd() * 16.0 + Vector3(-5.0, 1.6, 0), 9.4, Vector3(0.45, 0.10, 0.10))
	for m in worn: if m.visible: m.set_meta("fall", randf_range(0.8, 3.6)); m.set_meta("v", 0.0)
func dying(dt: float) -> void:
	var a := t; t += dt; ap.advance(dt * 0.92); _place(); mat.set_shader_parameter("wither", clampf((t - 0.8) / 4.2, 0.0, 1.0)); mat.set_shader_parameter("glow", glow * maxf(0.0, 1.0 - t / 5.0)); aura.light_energy = maxf(0.0, 4.0 - t * 0.8)
	for m in worn:      # the roses let go of her one at a time
		if m.visible and m.has_meta("fall") and t > float(m.get_meta("fall")): var v: float = m.get_meta("v") + dt * 9.0; m.set_meta("v", v); m.global_position.y -= v * dt; m.rotate_y(dt * 2.0); if m.global_position.y < pos.y + 0.1: m.visible = false; game.fx.play("petals", m.global_position + Vector3.UP * 0.2, 1.0, "hostile"); Sfx.at("spore_pop", pos, 0.7)
	for i in 6: var at := 0.5 + i * 0.75; if a < at and t >= at: game.fx.play("de_wood", pos + Vector3(randf_range(-2, 2), randf_range(3, 7), randf_range(-2, 2)), 3.0, "hostile"); Sfx.at("die_wood", pos, 0.6 + i * 0.05, 4); game.rig.shake(0.25)
	if a < 2.0 and t >= 2.0: game.world.arena(0.0)
	mat.set_shader_parameter("dissolve", clampf((t - 5.8) / 2.0, 0.0, 1.0))
	if a < 6.4 and t >= 6.4:
		game.fx.play("petals", pos + Vector3.UP * 3, 6.0, "hostile"); game.fx.play("evolve", pos + Vector3.UP, 1.3, "poison"); game.fx.shock(pos + Vector3.UP * 3, 0.07, 0.6); game.rig.shake(0.7); Sfx.play("evolve", 0.85)
		for i in 60: game.pickups.drop(pos + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)), float(d.xp) / 60.0)
	if a < 8.2 and t >= 8.2: visible = false; done = true; game.on_boss_dead()
