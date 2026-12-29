class_name SettingsPanel extends Control
signal closed
const ROWS := [["Pixelation", "pixel_size", [1, 2, 3, 4, 5], ["Off", "Fine", "Standard", "Bold", "Heavy"]], ["VFX quality", "vfx_quality", [0, 1, 2], ["Low", "Medium", "High"]], ["Particle density", "particles", 0.1, 1.0], ["Effect brightness", "proj_bright", 0.4, 1.4], ["Your own effects", "own_fx", 0.2, 1.0], ["Bloom", "bloom", 0.0, 1.5], ["Screen shake", "shake", 0.0, 1.5], ["Outlines", "outline", 0.0, 1.0], ["Shadows", "shadows", [0, 1, 2], ["Off", "Low", "High"]], ["Volumetric fog", "fog", [false, true], ["Off", "On"]], ["Damage numbers", "damage_numbers", [false, true], ["Off", "On"]],
	["Master volume", "master", 0.0, 1.0], ["Effects volume", "sfx", 0.0, 1.0], ["Music volume", "music", 0.0, 1.0], ["Look sensitivity", "sensitivity", 0.3, 2.5], ["Invert look", "invert_y", [false, true], ["Off", "On"]], ["Fullscreen", "fullscreen", [false, true], ["Off", "On"]], ["V-Sync", "vsync", [false, true], ["Off", "On"]]]
var sel := 0; var drag := -1; const H := 22.0; const W := 520.0; var rect: Rect2
func _ready() -> void: Kit.init(); set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_STOP
func _row(p: Vector2) -> int: var i := int((p.y - rect.position.y - 58) / H); return i if p.y > rect.position.y + 58 and i < ROWS.size() and rect.has_point(p) else -1
func _set_at(i: int, x: float) -> void:
	var r: Array = ROWS[i]; var k := clampf((x - (rect.position.x + 270)) / 180.0, 0.0, 1.0)
	if r[2] is Array: return
	Settings.put(r[1], snappedf(lerpf(r[2], r[3], k), 0.05))
func _nudge(d: int) -> void:
	var r: Array = ROWS[sel]; var v: Variant = Settings.g(r[1])
	if r[2] is Array: Settings.put(r[1], r[2][posmod(_idx(r, v) + d, r[2].size())])
	else: Settings.put(r[1], clampf(snappedf(float(v) + d * 0.1, 0.05), r[2], r[3]))
	Sfx.play("card_hover")
func _idx(r: Array, v: Variant) -> int:
	for i in r[2].size(): if r[2][i] == v: return i
	return 0
func _input(e: InputEvent) -> void:
	if not is_visible_in_tree(): return
	if e is InputEventMouseMotion:
		if drag >= 0: _set_at(drag, e.position.x)
		else: var i := _row(e.position); if i >= 0: sel = i
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if not e.pressed: drag = -1
		else:
			var i := _row(e.position)
			if i >= 0:
				sel = i
				if ROWS[i][2] is Array: _nudge(-1 if e.position.x < rect.position.x + 330 and e.position.x > rect.position.x + 250 else 1)
				else: drag = i; _set_at(i, e.position.x)
			elif Rect2(rect.position + Vector2(W * 0.5 - 60, rect.size.y - 30), Vector2(120, 26)).has_point(e.position): _close()
	elif Kit.key(e, "down"): sel = posmod(sel + 1, ROWS.size()); Sfx.play("card_hover")
	elif Kit.key(e, "up"): sel = posmod(sel - 1, ROWS.size()); Sfx.play("card_hover")
	elif Kit.key(e, "left"): _nudge(-1)
	elif Kit.key(e, "right"): _nudge(1)
	elif e.is_action_pressed("pause") or e.is_action_pressed("ui_cancel"): _close()
	else: return
	get_viewport().set_input_as_handled()
func _close() -> void: Sfx.play("ui_click"); closed.emit()
func _process(_d: float) -> void: queue_redraw()
func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.01, 0.03, 0.72)); var h := 58 + ROWS.size() * H + 38; rect = Rect2(((size - Vector2(W, h)) * 0.5).round(), Vector2(W, h)); Kit.frame(self, rect, Kit.GOLD); var o := rect.position; Kit.text(self, Kit.head, o + Vector2(W * 0.5, 12), "Settings", Kit.PALE, 1); Kit.rule(self, o + Vector2(W * 0.5, 48), W - 60)
	for i in ROWS.size():
		var r: Array = ROWS[i]; var y := o.y + 58 + i * H; var a := i == sel; if a: draw_rect(Rect2(o.x + 14, y, W - 28, H - 2), Color(0.55, 0.12, 0.08, 0.28))
		Kit.text(self, Kit.body, Vector2(o.x + 32, y + 4), r[0], Kit.PALE if a else Kit.DIM); var v: Variant = Settings.g(r[1])
		if r[2] is Array:
			Kit.text(self, Kit.body, Vector2(o.x + 360, y + 4), r[3][_idx(r, v)], Kit.EMBER if a else Kit.PALE, 1); Kit.gem(self, Vector2(o.x + 290, y + 10), 3, Kit.GOLD if a else Kit.LINE); Kit.gem(self, Vector2(o.x + 430, y + 10), 3, Kit.GOLD if a else Kit.LINE)
		else: var k: float = (float(v) - r[2]) / (r[3] - r[2]); Kit.bar(self, Rect2(o.x + 270, y + 7, 180, 6), k, Kit.EMBER if a else Kit.GOLD); Kit.text(self, Kit.body, Vector2(o.x + 494, y + 4), "%d%%" % roundi(float(v) * 100), Kit.PALE if a else Kit.DIM, 2)
	Kit.text(self, Kit.head, o + Vector2(W * 0.5, h - 34), "Return", Kit.GOLD, 1)
