class_name Hud extends Control
var game: Node; var stats_open := false; var cards: Cards; var bt := 0.0; var t := 0.0; var toasts: Array[Dictionary] = []; var ban := {}; var gains: Array[Dictionary] = []; var hp_g := 1.0; var xp_k := 0.0; var boss_n := ""; var boss_s := ""; var boss_k := 0.0; var boss_g := 1.0; var boss_a := 0.0; var boss_t := 0.0; var lvl_f := 0.0; var last_lv := 1; var kill_f := 0.0; var last_k := 0; var pmenu: MenuList; var sett: SettingsPanel; var end: Control; var paused := false
func _ready() -> void:
	Kit.init(); set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; cards = Cards.new(); cards.game = game; add_child(cards)
	pmenu = MenuList.new(); pmenu.visible = false; add_child(pmenu); var L: Array[Dictionary] = [{"text": "Return to the fight", "cb": func() -> void: game.pause_game(false)}, {"text": "Settings", "cb": _settings}, {"text": "Save and leave", "cb": func() -> void: game.save_run(); game.get_tree().change_scene_to_file("res://scenes/main_menu.tscn")}, {"text": "Abandon the oath", "cb": func() -> void: SaveData.drop_run(); game.get_tree().change_scene_to_file("res://scenes/main_menu.tscn")}]; pmenu.setup(L, 1)
	sett = SettingsPanel.new(); sett.visible = false; add_child(sett); sett.closed.connect(func() -> void: sett.visible = false; pmenu.on = true)
func _settings() -> void: sett.visible = true; pmenu.on = false
func toast(s: String, el := "steel") -> void: toasts.append({"s": s, "c": Kit.EL.get(el, Kit.PALE), "t": 0.0}); if toasts.size() > 3: toasts.pop_front()
var queue: Array[Dictionary] = []
func _ban(d: Dictionary) -> void:
	if ban.is_empty() or not d.has("i"): ban = d
	elif queue.size() < 5: queue.append(d)
func banner(a: String, b: String) -> void: _ban({"a": a, "b": b, "t": 0.0})
func synergy(s: Dictionary) -> void: _ban({"a": s.name, "b": s.desc, "t": 0.0, "i": "syn_" + s.id, "c": Kit.EL.get(s.elem, Kit.GOLD), "k": "Synergy awakened"})
func gained(c: Dictionary) -> void: gains.append({"c": c, "t": 0.0}); if gains.size() > 4: gains.pop_front()
func pause(o: bool) -> void: paused = o; pmenu.visible = o; pmenu.on = true; pmenu.sel = 0; sett.visible = false
func boss_show(a: String, b: String) -> void: boss_n = a; boss_s = b; boss_k = 0.0; boss_g = 0.0; boss_t = 0.0; boss_a = 1.0
func boss_phase(_p: int) -> void: boss_t = 0.9
func boss_hide() -> void: boss_n = ""
func draft(c: Array, f: Callable, h := "") -> void: cards.open(c, f, game.st.level - game.pending, h); bt = 0.0
func bot_pick(d: float) -> void: bt += d; if bt > (2.2 if Probe.sets.has("draft") else 0.6): cards.pick(_best())
func _best() -> int:   # evolutions first, then new weapons, then rarity
	var b := 0; var bs := -1.0
	for i in 3: var c: Dictionary = cards.cards[i]; var s: float = float(c.rarity) + (20.0 if c.type == "evolve" else 2.0 if c.type == "weapon" else 1.0 if c.type == "weapon_up" else 0.6) + randf(); if s > bs: bs = s; b = i
	return b
func finish() -> void: end = EndScreen.new(); end.game = game; add_child(end)
func tick(dt: float) -> void:
	t += dt; cards.tick(dt); var st: RunStats = game.st; hp_g = lerpf(maxf(hp_g, game.player.hp / st.maxhp), game.player.hp / st.maxhp, minf(1.0, dt * 2.6)); xp_k = lerpf(xp_k, st.xp / st.need(), minf(1.0, dt * 10.0))
	if st.level != last_lv: last_lv = st.level; lvl_f = 1.0; xp_k = 0.0
	if st.kills != last_k: last_k = st.kills; kill_f = 1.0
	lvl_f = maxf(0.0, lvl_f - dt * 1.6); kill_f = maxf(0.0, kill_f - dt * 5.0)
	for a: Array[Dictionary] in [toasts, gains]:
		for q in a: q.t += dt
		while not a.is_empty() and a[0].t > 3.6: a.pop_front()
	if not ban.is_empty() and not cards.visible: ban.t += dt; if ban.t > (4.2 if queue.is_empty() else 1.6): ban = queue.pop_front() if not queue.is_empty() else {}
	if boss_n == "" and boss_a <= 0.0: boss_k = 0.0; boss_g = 1.0
	boss_a = move_toward(boss_a, 1.0 if boss_n != "" else 0.0, dt * 2.0); boss_t = maxf(0.0, boss_t - dt)
	if game.boss and game.boss.e: var k: float = maxf(0.0, game.boss.e.hp / game.boss.e.maxhp); boss_k = minf(k, boss_k + dt * 0.8); boss_g = lerpf(maxf(boss_g, boss_k), boss_k, minf(1.0, dt * 1.6))
	pmenu.position = Vector2(size.x * 0.5 - 150, size.y * 0.5 - 20); queue_redraw()
func _draw() -> void:
	_marker()
	if end: return
	var st: RunStats = game.st; var W := size.x; var H := size.y; var pl: Player = game.player; var cin: bool = not pl.control and not pl.dead
	if cin: var b := 44.0; draw_rect(Rect2(0, 0, W, b), Color.BLACK); draw_rect(Rect2(0, H - b, W, b), Color.BLACK); _title(W, H); return
	# ---- experience
	draw_rect(Rect2(0, 0, W, 9), Kit.INK); draw_rect(Rect2(0, 0, W, 7), Color("#0b1a1c")); var xw := roundf(W * clampf(xp_k, 0, 1)); draw_rect(Rect2(0, 0, xw, 7), Color("#1fbfa6").lerp(Color.WHITE, lvl_f * 0.7)); draw_rect(Rect2(0, 0, xw, 2), Color("#8ff5dc")); draw_rect(Rect2(xw - 2, 0, 2, 7), Color("#eafff8")); draw_rect(Rect2(0, 8, W, 1), Kit.LINE)
	# ---- clock
	if cards.visible: pass
	elif not game.boss_on:
		var left: float = maxf(0.0, float(game.map.duration) - st.time); var hot := left < 30.0; Kit.text(self, Kit.big, Vector2(W * 0.5, 14), Kit.clock(left), Color("#ff6a4a") if hot and fmod(t, 1.0) < 0.5 else Kit.PALE, 1); Kit.rule(self, Vector2(W * 0.5, 54), 210); Kit.text(self, Kit.body, Vector2(W * 0.5, 59), game.map.name, Kit.DIM, 1)
	# ---- kills
	Kit.icon(self, "soulskulls", Vector2(W - 40, 14), 1.0); Kit.text(self, Kit.num, Vector2(W - 46, 20 - kill_f * 2), str(st.kills), Kit.PALE.lerp(Kit.EMBER, kill_f), 2)
	# ---- vitals
	var o := Vector2(18, H - 34); Kit.gem(self, o + Vector2(16, 6), 21, Kit.INK); Kit.gem(self, o + Vector2(16, 6), 19, Kit.GOLD.lerp(Color.WHITE, lvl_f)); Kit.gem(self, o + Vector2(16, 6), 16, Color("#1a1218")); Kit.text(self, Kit.num, o + Vector2(16, -3), str(st.level), Kit.PALE, 1)
	var low: float = pl.hp / st.maxhp; Kit.bar(self, Rect2(o.x + 42, o.y - 1, 216, 13), low, Kit.RED.lerp(Color("#ff5a3a"), 0.5 + 0.5 * sin(t * 9.0)) if low < 0.3 else Kit.RED, hp_g); Kit.text(self, Kit.body, o + Vector2(150, -1), "%d / %d" % [ceili(pl.hp), roundi(st.maxhp)], Kit.PALE, 1)
	var dk := 1.0 - clampf(pl.dodge_cd / st.dodge, 0.0, 1.0); Kit.bar(self, Rect2(o.x + 42, o.y + 17, 90, 3), dk, Color("#6f8fb8") if dk < 1.0 else Color("#b8d8ff"))
	# ---- arsenal
	var y := H - 84.0
	for i in int(DB.tuning.weapon_slots):
		var p := Vector2(20 + i * 40, y); var have: bool = i < game.weapons.owned.size(); Kit.frame(self, Rect2(p, Vector2(34, 34)), Kit.LINE if have else Color(Kit.LINE, 0.35), Color(0.05, 0.04, 0.06, 0.8 if have else 0.35)); if not have: continue
		var w: Weapons.W = game.weapons.owned[i]; Kit.icon(self, w.id, p + Vector2(1, 1)); var cd := clampf(w.cd / game.weapons.cooldown(w), 0.0, 1.0); draw_rect(Rect2(p + Vector2(1, 1), Vector2(32, roundf(32 * cd))), Color(0.02, 0.01, 0.03, 0.45))
		if w.d.has("from"): draw_rect(Rect2(p, Vector2(34, 34)), Color(Kit.EMBER, 0.6 + 0.4 * sin(t * 4 + i)), false, 1.0)
		else: for q in w.level: draw_rect(Rect2(p.x + 2 + q * 4.5, p.y + 36, 3, 2), Kit.EMBER if q >= 5 else Kit.GOLD)
	var j := 0
	for id in st.relics: var p := Vector2(20 + j * 25, y - 28); draw_rect(Rect2(p - Vector2(1, 1), Vector2(22, 22)), Color(0.05, 0.04, 0.06, 0.75)); Kit.icon(self, id, p, 0.625); Kit.text(self, Kit.body, p + Vector2(20, 9), str(st.relics[id].n), Kit.GOLD, 2); j += 1
	j = 0
	for id in st.boons: var p := Vector2(20 + j * 25, y - 54); draw_circle(p + Vector2(10, 10), 11, Color(0.05, 0.04, 0.06, 0.75)); draw_arc(p + Vector2(10, 10), 11.5, 0, TAU, 20, Color(DB.tuning.rarities[int(DB.boons[id].rarity)].color, 0.8), 1.0); Kit.icon(self, id, p, 0.625); j += 1
	j = 0
	for id in game.weapons.synergies: Kit.icon(self, "syn_" + id, Vector2(W - 40, 52 + j * 36)); j += 1
	# ---- what was just gained
	for i in gains.size():
		var g := gains[i]; var a := minf(1.0, g.t * 6.0) * clampf((3.6 - g.t) * 2.0, 0.0, 1.0); var c: Dictionary = g.c; var rc := Color(DB.tuning.rarities[int(c.rarity)].color); var p := Vector2(20 - (1.0 - minf(1.0, g.t * 6.0)) * 30, 120 + i * 40); draw_rect(Rect2(p, Vector2(3, 32)), Color(rc, a)); Kit.icon(self, c.id, p + Vector2(8, 0), 1.0, Color(1, 1, 1, a)); Kit.text(self, Kit.body, p + Vector2(46, 2), c.name, Color(Kit.PALE, a)); Kit.text(self, Kit.body, p + Vector2(46, 17), c.lines[0] if not c.lines.is_empty() else c.kind, Color(rc, a))
	for i in 0 if cards.visible else toasts.size(): var q := toasts[i]; var a := minf(1.0, q.t * 5.0) * clampf((3.4 - q.t) * 1.6, 0.0, 1.0); Kit.text(self, Kit.head, Vector2(W * 0.5, (84 if boss_a <= 0 else 96) + i * 28 + (1.0 - minf(1.0, q.t * 5.0)) * 8), q.s, Color(q.c.lightened(0.25), a), 1)
	# ---- boss
	if boss_a > 0.0:
		var bw := minf(520.0, W - 260); var bx := W * 0.5 - bw * 0.5; Kit.text(self, Kit.head, Vector2(W * 0.5, 18), boss_n, Color(Kit.PALE, boss_a), 1); Kit.text(self, Kit.body, Vector2(W * 0.5, 66), boss_s, Color(Kit.DIM, boss_a), 1)
		if boss_a > 0.9:
			Kit.bar(self, Rect2(bx, 50, bw, 11), boss_k, Color(DB.bosses[game.map.boss].bar).lerp(Color.WHITE, boss_t), boss_g)
			for f in DB.bosses[game.map.boss].phases: draw_rect(Rect2(bx + bw * f, 47, 2, 17), Kit.INK); Kit.gem(self, Vector2(bx + bw * f + 1, 46), 4, Kit.GOLD if boss_k > f else Color("#ff4a2a"))
			for s in [-1, 1]: Kit.gem(self, Vector2(W * 0.5 + s * (bw * 0.5 + 8), 55.5), 8, Kit.GOLD); Kit.gem(self, Vector2(W * 0.5 + s * (bw * 0.5 + 8), 55.5), 4, Kit.RED)
	_banner(W, H)
	if stats_open or paused: _stats(W, H)
	if pl.dead: var a := clampf((3.2 - game.over_t) * 0.7, 0.0, 1.0); draw_rect(Rect2(0, H * 0.5 - 46, W, 92), Color(0.02, 0, 0.01, 0.75 * a)); Kit.text(self, Kit.title, Vector2(W * 0.5, H * 0.5 - 34), "The Oath Is Broken", Color("#c8242c", a), 1)
	if paused: draw_rect(Rect2(W * 0.5 - 170, H * 0.5 - 96, 340, 224), Color(0.03, 0.02, 0.04, 0.9)); Kit.frame(self, Rect2(W * 0.5 - 170, H * 0.5 - 96, 340, 224), Kit.GOLD); Kit.text(self, Kit.head, Vector2(W * 0.5, H * 0.5 - 82), "A held breath", Kit.PALE, 1); Kit.rule(self, Vector2(W * 0.5, H * 0.5 - 42), 260)
func _banner(W: float, H: float) -> void:
	if ban.is_empty() or cards.visible or paused or game.player.dead: return
	var a := clampf(ban.t * 2.5, 0.0, 1.0) * clampf((4.2 - ban.t) * 1.6, 0.0, 1.0); var y := H * (0.24 if ban.has("i") else 0.27); var c: Color = ban.get("c", Kit.GOLD); for q in 0 if ban.has("i") else 24: draw_rect(Rect2(0, y - 24 + q * 5, W, 5), Color(0.02, 0.01, 0.03, 0.5 * a * sin(PI * (q + 0.5) / 24.0)))
	if ban.has("i"): Kit.icon(self, ban.i, Vector2(W * 0.5 - 32, y - 74), 2.0, Color(1, 1, 1, a)); Kit.text(self, Kit.body, Vector2(W * 0.5, y - 6), ban.k, Color(c, a), 1)
	if ban.has("i"):      # synergies announce themselves without covering the fight
		Kit.text(self, Kit.head, Vector2(W * 0.5, y + 10), ban.a, Color(Kit.PALE, a), 1); Kit.text(self, Kit.body, Vector2(W * 0.5, y + 44), ban.b, Color(c.lightened(0.25), a), 1); return
	Kit.text(self, Kit.title, Vector2(W * 0.5, y + 6), ban.a, Color(Kit.PALE, a), 1); Kit.rule(self, Vector2(W * 0.5, y + 66), 320 * minf(1.0, ban.t * 1.5), Color(c, a)); Kit.text(self, Kit.body, Vector2(W * 0.5, y + 74), ban.b, Color(c.lightened(0.2), a), 1)
func _stats(W: float, _H: float) -> void:
	var s: RunStats = game.st; var r := Rect2(W - 224, 104, 206, 262); Kit.frame(self, r); var y := r.position.y + 12; Kit.text(self, Kit.head, Vector2(r.get_center().x, y - 4), "Measure", Kit.PALE, 1); y += 32
	for q in [["Damage", "%d%%" % roundi(s.might * 100)], ["Attack speed", "%d%%" % roundi(s.haste * 100)], ["Area", "%d%%" % roundi(s.area * 100)], ["Projectiles", "+%.1f" % s.count], ["Critical", "%d%%  x%.2f" % [roundi(s.crit * 100), s.critd]], ["Duration", "%d%%" % roundi(s.duration * 100)], ["Armor", "%.1f" % s.armor], ["Regeneration", "%.2f" % s.regen], ["Move speed", "%.1f" % s.move], ["Pickup range", "%.1f" % s.magnet], ["Fortune", "%d%%" % roundi(s.fortune * 100)], ["Total damage", Kit.kilo(s.damage)], ["Best hit", Kit.kilo(s.best_hit)]]: Kit.text(self, Kit.body, Vector2(r.position.x + 14, y), q[0], Kit.DIM); Kit.text(self, Kit.body, Vector2(r.end.x - 14, y), q[1], Kit.PALE, 2); y += 16

func _title(W: float, H: float) -> void:
	if not game.boss or game.boss.state != "act" or game.boss.phase > 0: _banner(W, H); return
	var a := clampf(game.boss.t - 0.6, 0.0, 1.0); var d: Dictionary = DB.bosses[game.map.boss]
	Kit.text(self, Kit.title, Vector2(W * 0.5, H - 142), d.name, Color(Kit.PALE, a), 1); Kit.rule(self, Vector2(W * 0.5, H - 82), 340 * a, Color(Kit.GOLD, a)); Kit.text(self, Kit.body, Vector2(W * 0.5, H - 72), d.title, Color(Kit.GOLD, a), 1)

## When the screen is full of the hero's own magic, a small gold mark says where they are.
func _marker() -> void:
	var a := clampf((game.fx.crowd - 45.0) / 60.0, 0.0, 1.0); var cam: Camera3D = game.rig.cam; var h: Vector3 = game.player.pos + Vector3.UP * 2.5
	if a <= 0.0 or game.player.dead or not game.player.control or cam.is_position_behind(h): return
	var p := (cam.unproject_position(h) * size / Vector2(get_viewport_rect().size) + Vector2(0, sin(game.now * 5.0) * 2.0)).round()
	draw_colored_polygon(PackedVector2Array([p + Vector2(-9, -11), p + Vector2(9, -11), p + Vector2(0, 3)]), Color(0.05, 0.03, 0.02, a)); draw_colored_polygon(PackedVector2Array([p + Vector2(-6, -9), p + Vector2(6, -9), p + Vector2(0, 0)]), Color(1.0, 0.86, 0.45, a))
