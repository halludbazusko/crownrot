class_name Pickups extends Node3D
## Soul gems, healing embers and magnets. Batched; merges gems when the ground gets crowded.
class G:
	var p: Vector3; var v := Vector3.ZERO; var x := 0.0; var k := 0; var t := 0.0; var pull := false; var sp := 0.0; var y := 0.0
const CAP := 420
var game: Node; var list: Array[G] = []; var mm: MultiMesh; var buf := PackedFloat32Array(); var combo := 0; var combo_t := 0.0; var bank := 0.0; var heal_gap := 0.0; var hearts := 0

func _ready() -> void:
	buf.resize(CAP * 20); mm = MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = FxLayer.crystal(4, 0.8, 0.8); mm.instance_count = CAP; mm.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = Assets.shader_mat("res://shaders/vfx/solid.gdshader"); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(Vector3(-200, -60, -200), Vector3(400, 160, 400)); add_child(mi)

func _new(p: Vector3, x: float, k: int) -> void: var g := G.new(); g.p = p; g.x = x; g.k = k; g.y = 0.9; g.v = Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * 2.4; list.append(g)
func drop(p: Vector3, x: float) -> void:
	if list.size() > 330:
		bank += x
		if bank < 12.0: return
		x = bank; bank = 0.0
	if list.size() >= CAP - 20: bank += x; return
	if list.size() > 40:      # a crowded floor: new souls join one that already lies close by
		for i in 28:
			var o: G = list[-1 - i]
			if o.k == 0 and not o.pull and absf(o.p.x - p.x) < 2.2 and absf(o.p.z - p.z) < 2.2: o.x += x; o.t = minf(o.t, 0.3); x = 0.0; break
	if x > 0.0: _new(p, x, 0)
	# Healing: likelier the more you are hurt, with a pause between two so that a late horde does not make you immortal.
	if heal_gap <= 0.0 and hearts < 12 and randf() < 0.011 * (2.0 - clampf(game.player.hp / game.st.maxhp, 0.0, 1.0)): _new(p, 18.0, 1); heal_gap = 2.4
	elif randf() < 0.0012: _new(p, 0.0, 2)
func drop_heal(p: Vector3) -> void: _new(p, 30.0, 1); if randf() < 0.4: _new(p, 0.0, 2)
func drop_ember(p: Vector3) -> void: _new(p, 6.0, 1)
func vacuum() -> void: for g in list: g.pull = true

func tick(dt: float) -> void:
	var P: Player = game.player; var pp := P.pos + Vector3.UP * 0.9; var m: float = game.st.magnet; var keep: Array[G] = []; var n := 0; var wind: float = game.map.get("wind", 1e9); combo_t -= dt; heal_gap -= dt; hearts = 0; var gain := 0.0; var full: bool = P.hp >= game.st.maxhp * 0.995
	if combo_t <= 0.0: combo = 0
	for g: G in list:
		g.t += dt; var dx := pp.x - g.p.x; var dz := pp.z - g.p.z; var d2 := dx * dx + dz * dz
		if not g.pull:
			g.p += g.v * dt; g.v *= exp(-dt * 5.0)
			if g.t > 0.25 and d2 < m * m and not P.dead and not (g.k == 1 and full): g.pull = true; g.sp = -5.0
			elif g.k == 0 and g.t > wind: g.pull = true; g.sp = -2.0
		else:
			g.sp += dt * 46.0; var d := sqrt(d2)
			if d < 0.75 or g.sp * dt > d + 0.4:
				if g.k == 0: gain += g.x; combo = mini(combo + 1, 24); combo_t = 0.6; Sfx.play("xp", 0.85 + combo * 0.03, 0.0, 0.01)
				elif g.k == 1: P.heal(maxf(g.x, game.st.maxhp * g.x / 30.0 * 0.14))
				else: vacuum(); game.toast("Every soul answers", "xp"); Sfx.play("holy_cast"); game.fx.play("synergy", P.pos + Vector3.UP, 1.0, "xp")
				continue
			g.p.x += dx / maxf(d, 0.01) * minf(g.sp * dt, d); g.p.z += dz / maxf(d, 0.01) * minf(g.sp * dt, d)
		keep.append(g); if g.k == 1: hearts += 1
		if n < CAP:
			var y: float = game.ground.height(g.p.x, g.p.z) + 0.45 + 0.10 * sin(g.t * 3.0 + g.p.x) + maxf(0.0, 0.8 - g.t * 2.4) * 0.8; var s: float = (0.40 if g.x < 3 else 0.56 if g.x < 10 else 0.85) if g.k == 0 else 0.95; var a: float = g.t * 2.2 + g.p.z; var c := cos(a) * s; var q := sin(a) * s
			var row := (11 if g.x < 3 else 2 if g.x < 10 else 3) if g.k == 0 else (10 if g.k == 1 else 4)
			Projectiles.write(buf, n * 20, Vector3(c, 0, -q), Vector3(0, s * (0.8 if g.k == 0 else 0.6), 0), Vector3(q, 0, c), Vector3(g.p.x, y, g.p.z), row / 16.0, 1.35 * (1.0 - 0.4 * game.fx.shown) if g.k == 0 else 1.5, 1.0, 1.0, fmod(g.p.x, 1.0), 3.0, g.t, 0.0); n += 1
	list = keep; mm.visible_instance_count = n
	if n > 0: mm.buffer = buf
	if gain > 0.0: game.gain_xp(gain)
