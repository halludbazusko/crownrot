class_name BossBase extends Node3D
## What every map lord shares: attacks are timelines (a clip, a speed, events at clip times), with telegraphs and hit shapes.
var game: Node; var e: Enemies.E; var d: Dictionary; var ap: AnimationPlayer; var mat: ShaderMaterial; var skel: Skeleton3D
var pos: Vector3; var yaw := 0.0; var phase := 0; var state := "sleep"; var t := 0.0; var spd := 1.0; var ev: Array = []; var after := Callable(); var rest := 1.0; var last := ""; var turn := 3.0; var done := false; var flash := 0.0; var fight := 0.0; var aura: OmniLight3D; var hearts := 0

func body(id: String, look: Dictionary) -> void:
	d = DB.bosses[id].duplicate(); var b: Node3D = (load(d.model) as PackedScene).instantiate(); b.name = "Body"; add_child(b); mat = Assets.bind(Assets.shader_mat("res://shaders/characters/actor.gdshader", look)); (Assets.find(b, "MeshInstance3D") as MeshInstance3D).material_override = mat
	ap = Assets.find(b, "AnimationPlayer"); ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; skel = Assets.find(b, "Skeleton3D")

func _play(clip: String, s: float, events: Array, then := Callable()) -> void: state = "act"; t = 0.0; spd = s; ev = events; after = then; ap.play(clip, 0.12); ap.seek(0.0)
func dir_to() -> Vector3: var w: Vector3 = game.player.pos - pos; w.y = 0; return w.normalized() if w.length() > 0.05 else fwd()
func fwd() -> Vector3: return Vector3(sin(yaw), 0, cos(yaw))
func keep() -> bool: return not done
func advance(dt: float) -> void:
	if state == "dead": dying(dt)
	else: tick(dt)
func tick(_dt: float) -> void: pass
func dying(_dt: float) -> void: pass
func on_hit(_a: float) -> void:
	flash = minf(1.0, flash + 0.25)
	if phase < d.phases.size() and e.hp > 0.0 and e.hp < e.maxhp * float(d.phases[phase]): _next_phase()
	if hearts <= phase and e.hp > 0.0:      # one ember half way through every phase, as well as the one between them
		var hi := float(d.phases[phase - 1]) if phase > 0 else 1.0; var lo := float(d.phases[phase]) if phase < d.phases.size() else 0.0
		if e.hp < e.maxhp * (hi + lo) * 0.5: hearts = phase + 1; game.pickups.drop_heal(_heal_at())
func _heal_at() -> Vector3: return game.director.ring_point(6.0)
func _next_phase() -> void: pass

func _hit_cone(r: float, half: float, dmg: float) -> void:
	var w: Vector3 = game.player.pos - pos; w.y = 0
	if w.length() < r and (w.length() < 1.6 or absf(wrapf(atan2(w.x, w.z) - yaw, -PI, PI)) < half): game.player.hurt(dmg, pos)
func _hit_circle(p: Vector3, r: float, dmg: float) -> void: if Vector2(game.player.pos.x - p.x, game.player.pos.z - p.z).length() < r: game.player.hurt(dmg, p)
func _tele_cone(r: float, half: float, lead: float) -> void: turn = 0.0; game.fx.tele_cone(pos, yaw, r, half, lead); Sfx.at("telegraph", pos)
func _ring(c: Vector3, n: int, v: float, off := 0.0, turn_ := 0.0) -> void:
	for i in n: game.enemies.shoot(c + Vector3.UP * 1.1, Vector3.BACK.rotated(Vector3.UP, off + i * TAU / n) * v, e.d.dmg * 0.55, 0.42, 6.0, turn_)
	Sfx.at("enemy_shot", c, 0.8, 4)
