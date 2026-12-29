extends Node3D
## Title screen: the hero waits at the ruined court while ash falls. Every page is live data.
var world: Node3D; var cam: Camera3D; var t := 0.0; var ui: Control; var menu: MenuList; var page := "main"; var sett: SettingsPanel; var tab := 0; var pick := 0; var hero: Node3D; var fade := 1.0; var go := -1.0; var ap: AnimationPlayer; var shift := 0.0; var stand := Vector3.ZERO; var who := 0; var cast := {}; var held := {}
const TABS := ["Weapons", "Relics", "Boons", "Synergies", "Bestiary"]
func IDS() -> Array: return DB.characters.keys()
## Bring the chosen hero to the front. Each is loaded once and then kept.
func _show_hero() -> void:
	var id: String = IDS()[who]; var c: Dictionary = DB.characters[id]
	if not cast.has(id):
		var h: Node3D = (load(c.model) as PackedScene).instantiate(); h.scale = Vector3.ONE * float(c.scale); h.position = stand; h.rotation.y = 0.35; add_child(h); (Assets.find(h, "MeshInstance3D") as MeshInstance3D).material_override = Assets.bind(Assets.shader_mat("res://shaders/characters/actor.gdshader", {"rim_col": Color(c.rim), "rim": 1.0, "glow": 4.0}))
		var q: AnimationPlayer = Assets.find(h, "AnimationPlayer"); q.get_animation("idle").loop_mode = Animation.LOOP_LINEAR; q.animation_finished.connect(func(_n: StringName) -> void: q.play("idle", 0.25)); cast[id] = h
	for k: String in cast: cast[k].visible = k == id
	hero = cast[id]; ap = Assets.find(hero, "AnimationPlayer"); ap.play("idle")
func _choose(i: int) -> void:
	if i == who: return
	who = posmod(i, IDS().size()); _show_hero(); ap.play("jump", 0.1); Sfx.play("card_hover"); SaveData.d.hero = IDS()[who]; SaveData.save()
func _ready() -> void:
	RenderingServer.global_shader_parameter_set("player_pos", Vector3(0, -1000, 0))
	Kit.init(); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; Music.play_set("menu"); world = ForgottenKingdom.new(); add_child(world); world.build()
	var p := Vector3(4.2, 0, -26.0); p.y = world.ground.height(p.x, p.z); stand = p; who = maxi(0, IDS().find(SaveData.hero())); _show_hero()
	var l := OmniLight3D.new(); l.light_color = Color("#ff9a50"); l.light_energy = 3.2; l.omni_range = 9.0; l.position = p + Vector3(1.8, 2.4, 2.2); add_child(l)
	var rig := CameraRig.new(); rig.ground = world.ground; rig.set_process_unhandled_input(false); add_child(rig); cam = rig.cam; cam.fov = 46
	var q := QuadMesh.new(); q.size = Vector2.ONE; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = world.fires.size()
	for i in world.fires.size(): var f: Dictionary = world.fires[i]; mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(1.35, 2.1, 1) * f.s), f.p + Vector3.DOWN * 0.25)); mm.set_instance_color(i, Color(0, 1.5, 0, 1)); mm.set_instance_custom_data(i, Color(randf() * 9, 0, 0, 0))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = Assets.shader_mat("res://shaders/vfx/fire.gdshader"); mi.custom_aabb = AABB(Vector3(-200, -60, -200), Vector3(400, 160, 400)); add_child(mi)
	for k in 2: var e := Ambient.make(k); e.position = p + Vector3(0, 3, 4); add_child(e)
	var cl := CanvasLayer.new(); add_child(cl); var g := ColorRect.new(); g.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); g.mouse_filter = Control.MOUSE_FILTER_IGNORE; g.material = Assets.shader_mat("res://shaders/post_processing/grade.gdshader"); var S := []; S.resize(4); S.fill(Vector4.ZERO); g.material.set_shader_parameter("shocks", S); cl.add_child(g)
	ui = Control.new(); ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); ui.mouse_filter = Control.MOUSE_FILTER_IGNORE; ui.draw.connect(_paint); cl.add_child(ui); menu = MenuList.new(); cl.add_child(menu)
	var L: Array[Dictionary] = [{"text": "New Run", "cb": func() -> void: _page("hero")}, {"text": "Codex", "cb": func() -> void: _page("codex")}, {"text": "Settings", "cb": func() -> void: _page("settings")}, {"text": "Statistics", "cb": func() -> void: _page("stats")}, {"text": "Exit Game", "cb": func() -> void: get_tree().quit()}]; held = SaveData.run(); if not held.is_empty(): L.push_front({"text": "Continue", "cb": _continue})
	menu.setup(L)
	sett = SettingsPanel.new(); sett.visible = false; cl.add_child(sett); sett.closed.connect(func() -> void: _page("main"))
	var wind := AudioStreamPlayer.new(); wind.stream = Sfx.looped("amb_wind"); wind.bus = "SFX"; wind.volume_db = -14.0; add_child(wind); wind.play()
	if Probe.sets.has("page"): _page(Probe.sets.page); tab = int(Probe.sets.get("tab", 0))
func _start() -> void: if go < 0.0: go = 0.0; Sfx.play("bell_toll", 0.8, 3)
func _continue() -> void: SaveData.resuming = true; _start()
func _page(p: String) -> void: page = p; menu.on = p == "main"; menu.visible = p == "main"; sett.visible = p == "settings"; pick = 0
func _process(dt: float) -> void:
	t += dt; fade = maxf(0.0, fade - dt * 0.7); RenderingServer.global_shader_parameter_set("fx_time", t); shift = lerpf(shift, 1.0 if page == "hero" else 0.0, minf(1.0, dt * 3.0)); var h := hero.position
	var a := h + Vector3(-2.6 + sin(t * 0.11) * 0.35, 1.75, 6.6 + cos(t * 0.09) * 0.25).lerp(Vector3(-1.5, 1.9, 4.6), shift); var b := h + Vector3(-1.9, 2.05, 0).lerp(Vector3(-1.15, 1.35, 0), shift); cam.global_transform = Transform3D(Basis.looking_at(b - a), a); menu.position = Vector2(58, ui.size.y * 0.5 - 18)
	if go >= 0.0:
		go += dt
		if go > 1.3: go = -99.0; get_tree().change_scene_to_file("res://scenes/game.tscn")
	ui.queue_redraw()
func _entries() -> Array:
	var o := []
	match tab:
		0: for k in DB.weapons: var d: Dictionary = DB.weapons[k]; o.append([k, d.name, ("Evolution of %s" % DB.weapons[d.from].name) if d.has("from") else ("%s weapon. Evolves with %s." % [d.school.capitalize(), DB.relics[d.partner].name]) if d.has("evo") else "%s weapon." % d.school.capitalize(), d.desc])
		1: for k in DB.relics: var d: Dictionary = DB.relics[k]; o.append([k, d.name, "Relic. " + Draft.relic_text(d, float(d.base)) + " per level at common.", d.desc])
		2: for k in DB.boons: var d: Dictionary = DB.boons[k]; o.append([k, d.name, DB.tuning.rarities[int(d.rarity)].name + " boon.", d.desc])
		3: for d in DB.synergies: var n := PackedStringArray(); for q in d.needs: n.append("%s %d" % [String(q).capitalize(), int(d.needs[q])]); o.append([d.id, d.name, "Needs affinity: " + ", ".join(n) + ".", d.desc, "syn_" + d.id])
		4:
			for k in DB.enemies: var d: Dictionary = DB.enemies[k]; o.append([k, d.name, "Health %d, damage %d, speed %.1f." % [d.hp, d.dmg, d.speed], d.lore, "p_" + k, true])
			for k in DB.bosses: var d: Dictionary = DB.bosses[k]; o.append([k, d.name, d.title, d.lore, "p_" + k])
	return o
func _unhandled_input(e: InputEvent) -> void:
	if page in ["main", "settings"]: return
	if e.is_action_pressed("pause") or e.is_action_pressed("ui_cancel"): Sfx.play("ui_click"); _page("main"); return
	if page == "hero":
		if Kit.accept(e): _start()
		elif Kit.key(e, "right"): _choose(who + 1)
		elif Kit.key(e, "left"): _choose(who - 1 + IDS().size())
		elif e is InputEventMouseButton and e.pressed and e.position.y < 38: var i := _tab(e.position.x); if i >= 0: _choose(i)
		elif e is InputEventMouseButton and e.pressed and e.position.x < 330 and e.position.y > ui.size.y - 110: (_start if e.position.y < ui.size.y - 68 else _page.bind("main")).call()
	elif page == "stats":
		if Kit.accept(e) or (e is InputEventMouseButton and e.pressed and e.position.y > ui.size.y - 80): _page("main")
	elif page == "codex":
		var n := _entries().size()
		if e.is_action_pressed("ui_focus_next") or e.is_action_pressed("reroll"): tab = (tab + 1) % 5; pick = 0; Sfx.play("card_hover")
		elif Kit.key(e, "right"): pick = mini(pick + 1, n - 1)
		elif Kit.key(e, "left"): pick = maxi(pick - 1, 0)
		elif Kit.key(e, "down"): pick = mini(pick + 8, n - 1)
		elif Kit.key(e, "up"): pick = maxi(pick - 8, 0)
		elif e is InputEventMouse:
			var o := _co(); var c: Vector2 = (e.position - o - Vector2(24, 84)); var i := int(c.x / 48) + int(c.y / 48) * 8
			if c.x >= 0 and c.y >= 0 and c.x < 384 and i < n: pick = i
			if e is InputEventMouseButton and e.pressed:
				if e.position.y > o.y + 40 and e.position.y < o.y + 72: tab = clampi(int((e.position.x - o.x - 20) / 136), 0, 4); pick = 0; Sfx.play("ui_click")
				elif e.position.y > o.y + 390: Sfx.play("ui_click"); _page("main")
## The row of names at the top of the character page.
func _tab(x: float) -> int: var i := int((x - 44) / 122.0); return i if x >= 44 and i < IDS().size() else -1
func _co() -> Vector2: return Vector2(ui.size.x * 0.5 - 360, ui.size.y * 0.5 - 215)
func _paint() -> void:
	var W := ui.size.x; var H := ui.size.y; var hov := Kit.EMBER
	if page == "main" or page == "settings":
		for i in 30: ui.draw_rect(Rect2(i * 14, 0, 14, H), Color(0.02, 0.012, 0.03, 0.62 * pow(1.0 - i / 30.0, 1.4)))
		Kit.text(ui, Kit.title, Vector2(56, H * 0.5 - 172), "Crownrot", Color("#f0dfb8")); Kit.rule(ui, Vector2(186, H * 0.5 - 106), 260); Kit.text(ui, Kit.body, Vector2(60, H * 0.5 - 92), "Four kingdoms. Four bells. One oath left to break.", Kit.DIM); Kit.text(ui, Kit.body, Vector2(60, H - 26), "The Forgotten Kingdom, The Cursed Forest, The Ashen Wasteland, The Ancient Abyss", Color(Kit.DIM, 0.7))
		if page == "main" and not held.is_empty(): Kit.text(ui, Kit.body, Vector2(menu.position.x + 124, menu.position.y + 12), "%s, level %d, %s" % [DB.characters[held.hero].name, int(held.level), DB.maps[int(held.map)].name], Kit.GOLD if menu.sel == 0 else Kit.DIM)
	elif page == "hero":
		for i in 30: ui.draw_rect(Rect2(i * 16, 0, 16, H), Color(0.02, 0.012, 0.03, 0.75 * pow(1.0 - i / 30.0, 1.2)))
		var c: Dictionary = DB.characters[IDS()[who]]; var mp := ui.get_local_mouse_position()
		for i in IDS().size(): var on := i == who; Kit.text(ui, Kit.body, Vector2(52 + i * 122, 16), DB.characters[IDS()[i]].name, Kit.EMBER if on else Kit.PALE if mp.y < 38 and _tab(mp.x) == i else Kit.DIM); if on: Kit.rule(ui, Vector2(98 + i * 122, 34), 100, Kit.EMBER)
		Kit.text(ui, Kit.title, Vector2(48, 38), c.name, Color("#f0dfb8")); Kit.text(ui, Kit.body, Vector2(52, 100), c.title, Kit.GOLD); Kit.para(ui, Kit.body, Vector2(52, 120), c.lore, 330, Kit.PALE.darkened(0.15), 0, 3); var y := 190.0; var s: Dictionary = c.stats
		for q in [["Health", s.hp, 160.0, "%d"], ["Speed", s.move, 10.0, "%.1f"], ["Critical", s.crit * 100, 20.0, "%d%%"], ["Regeneration", s.regen, 1.0, "%.2f"], ["Pickup range", s.magnet, 6.0, "%.1f"]]: Kit.text(ui, Kit.body, Vector2(52, y), q[0], Kit.DIM); Kit.bar(ui, Rect2(164, y + 4, 150, 6), q[1] / q[2], Kit.GOLD); Kit.text(ui, Kit.body, Vector2(364, y), q[3] % q[1], Kit.PALE, 2); y += 22
		var w: Dictionary = DB.weapons[c.weapon]; Kit.frame(ui, Rect2(52, y + 12, 312, 52)); Kit.icon(ui, c.weapon, Vector2(62, y + 22)); Kit.text(ui, Kit.body, Vector2(106, y + 22), w.name, Kit.PALE); Kit.para(ui, Kit.body, Vector2(106, y + 38), w.desc, 250, Kit.DIM); Kit.text(ui, Kit.body, Vector2(52, y + 74), c.trait.name, Kit.EMBER); Kit.para(ui, Kit.body, Vector2(52, y + 91), c.trait.desc, 330, Kit.PALE.darkened(0.15), 0, 2)
		if not held.is_empty(): Kit.text(ui, Kit.body, Vector2(216, H - 58), "This ends the run you saved.", Color("#d8705a"))
		var m := ui.get_local_mouse_position(); Kit.text(ui, Kit.head, Vector2(52, H - 104), "Begin the run", hov if m.x < 330 and m.y > H - 110 and m.y < H - 68 else Kit.PALE); Kit.text(ui, Kit.head, Vector2(52, H - 64), "Return", hov if m.x < 330 and m.y > H - 68 else Kit.DIM)
	elif page == "stats":
		var o := Vector2(W * 0.5 - 210, H * 0.5 - 190); Kit.frame(ui, Rect2(o, Vector2(420, 380)), Kit.GOLD); Kit.text(ui, Kit.head, o + Vector2(210, 14), "Statistics", Kit.PALE, 1); Kit.rule(ui, o + Vector2(210, 52), 340); var d: Dictionary = SaveData.d; var y := o.y + 72
		for q in [["Runs sworn", str(int(d.runs))], ["Bells silenced", str(int(d.wins))], ["Enemies slain", str(int(d.kills))], ["Most slain in one run", str(int(d.best_kills))], ["Longest survival", Kit.clock(d.best_time)], ["Highest level", str(int(d.best_level))], ["Map lords buried", str(int(d.bosses))], ["Damage dealt", Kit.kilo(d.damage)], ["Codex entries found", "%d" % d.found.size()]]: Kit.text(ui, Kit.body, Vector2(o.x + 40, y + 4), q[0], Kit.DIM); Kit.text(ui, Kit.body, Vector2(o.x + 380, y + 4), q[1], Kit.PALE, 2); y += 28
		Kit.text(ui, Kit.head, o + Vector2(210, 340), "Return", Kit.GOLD, 1)
	elif page == "codex":
		ui.draw_rect(Rect2(0, 0, W, H), Color(0.02, 0.012, 0.03, 0.55)); var o := _co(); Kit.frame(ui, Rect2(o, Vector2(720, 430)), Kit.GOLD); Kit.text(ui, Kit.head, o + Vector2(360, 8), "Codex", Kit.PALE, 1)
		for i in 5: Kit.text(ui, Kit.body, o + Vector2(88 + i * 136, 50), TABS[i], Kit.EMBER if i == tab else Kit.DIM, 1); if i == tab: Kit.rule(ui, o + Vector2(88 + i * 136, 70), 100, Kit.EMBER)
		var E := _entries(); var F: Dictionary = SaveData.d.found
		for i in E.size(): var p := o + Vector2(24 + (i % 8) * 48, 84 + (i / 8) * 48); var known: bool = F.has(E[i][0]) or E[i].size() > 5; Kit.frame(ui, Rect2(p + Vector2(3, 3), Vector2(38, 38)), Kit.EMBER if i == pick else Kit.LINE); Kit.icon(ui, E[i][4] if E[i].size() > 4 else E[i][0], p + Vector2(6, 6), 1.0, Color.WHITE if known else Color(0.10, 0.08, 0.13))
		var e: Array = E[mini(pick, E.size() - 1)]; var x := o.x + 436; var k: bool = F.has(e[0]) or e.size() > 5; Kit.frame(ui, Rect2(x, o.y + 88, 262, 286)); Kit.icon(ui, e[4] if e.size() > 4 else e[0], Vector2(x + 99, o.y + 104), 2.0, Color.WHITE if k else Color(0.10, 0.08, 0.13)); var y := o.y + 178
		for s in Kit.lines(Kit.head, e[1] if k else "Not yet found", 246): Kit.text(ui, Kit.head, Vector2(x + 131, y), s, Kit.PALE, 1); y += 28
		y = Kit.para(ui, Kit.body, Vector2(x + 14, y + 6), e[2], 234, Kit.GOLD, 1, 2); Kit.para(ui, Kit.body, Vector2(x + 14, y + 8), e[3] if k else "Carry it once and it will be written here.", 234, Kit.DIM, 1, 3); Kit.text(ui, Kit.head, o + Vector2(360, 392), "Return", Kit.GOLD, 1)
	var bl := maxf(fade, clampf(go * 1.1, 0.0, 1.0)); if bl > 0.0: ui.draw_rect(Rect2(0, 0, W, H), Color(0.01, 0.005, 0.015, bl))
