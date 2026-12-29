class_name Player extends Node3D
## Hero controller: movement, dodge, animation blending, damage and death.
const UPPER := ["spine", "chest", "neck", "head", "armU.L", "armL.L", "hand.L", "armU.R", "armL.R", "hand.R", "weapon"]
var game: Node; var pos := Vector3.ZERO; var vel := Vector3.ZERO; var yaw := PI; var hp := 100.0; var dead := false
var inv := 0.0; var dodge_t := 0.0; var dodge_cd := 0.0; var dodge_dir := Vector3.ZERO; var aim_t := 0.0; var aim_yaw := 0.0; var act_t := 0.0; var stepd := 0.0; var control := true; var second := true; var slow := 1.0; var march := Vector3.ZERO
var body: Node3D; var mat: ShaderMaterial; var skel: Skeleton3D; var hand_b := -1; var ap: AnimationPlayer; var tree: AnimationTree; var loco := 0.0; var act_node: AnimationNodeAnimation; var full_node: AnimationNodeAnimation; var glow: OmniLight3D; var ghosts: Array[MeshInstance3D] = []

func _ready() -> void:
	var c: Dictionary = DB.characters.oathless; body = (load(c.model) as PackedScene).instantiate(); body.scale = Vector3.ONE * c.scale; add_child(body)
	var mi := Assets.find(body, "MeshInstance3D") as MeshInstance3D; mat = Assets.bind(Assets.shader_mat("res://shaders/characters/actor.gdshader", {"rim_col": Color("#ffb877"), "rim": 0.85, "glow": 4.0})); mi.material_override = mat
	skel = Assets.find(body, "Skeleton3D"); hand_b = skel.find_bone("hand.R")
	if hand_b < 0: hand_b = skel.find_bone("hand_R")
	ap = Assets.find(body, "AnimationPlayer")
	for a in ["idle", "run"]: ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	_tree()
	glow = OmniLight3D.new(); glow.light_color = Color("#ffb070"); glow.light_energy = 1.5; glow.omni_range = 7.5; glow.position = Vector3(0, 2.6, 0); glow.light_volumetric_fog_energy = 0.25; add_child(glow)

func _anim(n: String) -> AnimationNodeAnimation: var a := AnimationNodeAnimation.new(); a.animation = n; return a

func _tree() -> void:
	var t := AnimationNodeBlendTree.new(); act_node = _anim("slash1"); full_node = _anim("dodge")
	t.add_node("idle", _anim("idle")); t.add_node("run", _anim("run")); t.add_node("rs", AnimationNodeTimeScale.new()); t.add_node("loco", AnimationNodeBlend2.new()); t.connect_node("rs", 0, "run"); t.connect_node("loco", 0, "idle"); t.connect_node("loco", 1, "rs")
	var o := AnimationNodeOneShot.new(); o.fadein_time = 0.05; o.fadeout_time = 0.16; o.filter_enabled = true; var names := {}
	for u: String in UPPER: names[u] = 1; names[u.replace(".", "_")] = 1
	var an := ap.get_animation("run")
	for i in an.get_track_count():
		var p := an.track_get_path(i)
		if p.get_subname_count() > 0 and names.has(String(p.get_subname(0))): o.set_filter_path(NodePath(p), true)
	t.add_node("act", _anim("slash1")); act_node = t.get_node("act"); t.add_node("as", AnimationNodeTimeScale.new()); t.connect_node("as", 0, "act"); t.add_node("up", o); t.connect_node("up", 0, "loco"); t.connect_node("up", 1, "as")
	var f := AnimationNodeOneShot.new(); f.fadein_time = 0.05; f.fadeout_time = 0.12; t.add_node("full", full_node); t.add_node("fs", AnimationNodeTimeScale.new()); t.connect_node("fs", 0, "full"); t.add_node("fo", f); t.connect_node("fo", 0, "up"); t.connect_node("fo", 1, "fs"); t.connect_node("output", 0, "fo")
	tree = AnimationTree.new(); tree.tree_root = t; tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.get_parent().add_child(tree); tree.anim_player = tree.get_path_to(ap); tree.root_node = tree.get_path_to(ap.get_node(ap.root_node)); tree.active = true

func forward() -> Vector3: return Vector3(sin(yaw), 0, cos(yaw))
func hand() -> Vector3: return skel.global_transform * skel.get_bone_global_pose(hand_b).origin
func invuln() -> bool: return inv > 0.0 or dead or not control

## Upper-body action: faces the aim direction briefly while the legs keep running.
func act(n: String, d: Vector3, spd := 1.0) -> void:
	if dead or dodge_t > 0.0: return
	aim_t = 0.32; aim_yaw = atan2(d.x, d.z)
	if act_t > 0.12: return
	var clip: String = n
	if n == "slash": clip = "slash2" if act_node.animation == &"slash1" else "slash1"
	act_node.animation = clip; var len_ := ap.get_animation(clip).length; var s := maxf(1.0, spd) * maxf(1.0, len_ / 0.62); act_t = len_ / s; tree.set("parameters/as/scale", s); tree.set("parameters/up/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)

func full(n: String, spd := 1.0) -> void:
	full_node.animation = n; tree.set("parameters/fs/scale", spd); tree.set("parameters/fo/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)

func tick(dt: float, input: Vector2, want_dodge: bool) -> void:
	var st: RunStats = game.st; var gr: Ground = game.ground; inv -= dt; dodge_cd -= dt; aim_t -= dt; act_t -= dt
	if dead: vel = vel.lerp(Vector3.ZERO, minf(1.0, dt * 6.0)); _place(dt); return
	if not control: input = Vector2.ZERO; want_dodge = false
	var w := Vector3(input.x, 0, input.y).limit_length(1.0) * slow
	if not control: w = march
	if want_dodge and dodge_cd <= 0.0:
		dodge_dir = w.normalized() if w.length() > 0.2 else forward(); dodge_t = 0.42; inv = maxf(inv, 0.36); dodge_cd = st.dodge; full("dodge", ap.get_animation("dodge").length / 0.46); Sfx.play("dodge"); game.fx.play("dodge", pos + Vector3.UP * 0.2, 1.0, "steel"); yaw = atan2(dodge_dir.x, dodge_dir.z)
	if dodge_t > 0.0: dodge_t -= dt; vel = dodge_dir * st.move * lerpf(1.1, 2.75, clampf(dodge_t / 0.42, 0.0, 1.0))
	else:
		vel = vel.lerp(w * st.move, 1.0 - exp(-dt * (16.0 if w.length() > 0.1 else 12.0)))
		var ty := aim_yaw if aim_t > 0.0 else (atan2(vel.x, vel.z) if vel.length() > 0.6 else yaw); yaw = lerp_angle(yaw, ty, 1.0 - exp(-dt * (22.0 if aim_t > 0.0 else 13.0)))
	var q := gr.resolve(Vector2(pos.x + vel.x * dt, pos.z + vel.z * dt), 0.42); pos = Vector3(q.x, gr.height(q.x, q.y), q.y); hp = minf(st.maxhp, hp + st.regen * dt)
	var sp := vel.length()
	if dodge_t <= 0.0:
		stepd += sp * dt
		if stepd > 2.1: stepd = 0.0; Sfx.play("step", 1.0, 0.0, 0.15); if randf() < 0.5: game.fx.play("step", pos, 1.0, "smoke")
	_place(dt)

func _place(dt: float) -> void:
	position = pos; body.rotation.y = yaw; var sp := vel.length(); loco = lerpf(loco, clampf(sp / 4.5, 0.0, 1.0), minf(1.0, dt * 12.0)); var back := -1.0 if vel.dot(forward()) < -0.8 and dodge_t <= 0.0 else 1.0
	tree.set("parameters/loco/blend_amount", loco); tree.set("parameters/rs/scale", back * clampf(sp / 6.4, 0.6, 1.7)); tree.advance(dt)
	mat.set_shader_parameter("ghost", clampf(dodge_t * 2.4, 0.0, 0.8)); mat.set_shader_parameter("flash", 0.55 if inv > 0.0 and dodge_t <= 0.0 and not dead and control and int(inv * 18.0) % 2 == 0 else 0.0)

func heal(a: float, show := true) -> void:
	if dead: return
	hp = minf(game.st.maxhp, hp + a)
	if show: game.fx.play("heal", pos + Vector3.UP, 1.2, "xp"); Sfx.play("heal"); game.numbers.pop(pos + Vector3.UP * 2.2, a, false, "heal", -2)

func hurt(d: float, from: Vector3) -> void:
	if invuln(): return
	d = maxf(1.0, d - game.st.armor); hp -= d; inv = 0.55; game.numbers.pop(pos + Vector3.UP * 2.2, d, false, "hostile", -1); game.fx.play("hurt", pos + Vector3.UP * 1.1, 1.2, "hostile"); game.fx.hurt = 1.0; Sfx.play("hurt"); game.rig.shake(0.42); game.stop = 0.045
	var k := pos - from; k.y = 0; game.rig.punch(k.normalized(), 0.25); game.hurt_log += d
	if Probe.on and game.boss_on and game.boss: print("HIT ph%d %s %.0f" % [game.boss.phase, game.boss.last, d])
	if hp <= 0.0:
		if game.st.boons.has("second_vow") and second:
			second = false; hp = game.st.maxhp * 0.5; inv = 3.0; game.toast("The Second Vow holds", "holy"); game.fx.play("evolve", pos + Vector3.UP * 0.4, 1.0, "holy"); game.weapons.explode(pos, 9.0, 260.0 * game.st.might, "holy", null, "ex_holy"); game.shots.clear_hostile(); return
		hp = 0.0; dead = true; full("death", 1.0); (tree.tree_root.get_node("fo") as AnimationNodeOneShot).fadeout_time = 0.0; game.on_player_death()
