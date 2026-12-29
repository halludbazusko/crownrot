class_name Cards extends Control
## The three-card choice.
const CW := 214.0; const CH := 288.0
var cards: Array = []; var cb: Callable; var t := 0.0; var sel := 1; var picked := -1; var pt := 0.0; var lift := [0.0, 0.0, 0.0]; var game: Node; var seen := [false, false, false]; var rerolls := 2; var level := 1
func _ready() -> void: Kit.init(); set_anchors_and_offsets_preset(PRESET_FULL_RECT); visible = false; mouse_filter = MOUSE_FILTER_IGNORE
var head := ""
func open(c: Array, f: Callable, lv: int, h := "") -> void: head = h; cards = c; cb = f; t = 0.0; picked = -1; sel = 1; visible = true; seen = [false, false, false]; level = lv; lift = [0.0, 0.0, 0.0]
func _x(i: int) -> float: return size.x * 0.5 + (i - 1) * (CW + 24.0) - CW * 0.5
func _y() -> float: return size.y * 0.5 - CH * 0.5 + 26
func _hit(p: Vector2) -> int:
	for i in 3: if Rect2(_x(i), _y() - 10, CW, CH + 10).has_point(p): return i
	return -1
func pick(i: int) -> void:
	if picked >= 0 or t < 0.45: return
	picked = i; sel = i; pt = 0.0; Sfx.play("card_pick", 1.0 + 0.05 * int(cards[i].rarity))
func reroll() -> void:
	if rerolls > 0 and picked < 0 and t > 0.45: rerolls -= 1; open(Draft.build(game), cb, level); Sfx.play("card_show", 0.8)
func _input(e: InputEvent) -> void:
	if not visible: return
	if e is InputEventMouseMotion:
		var i := _hit(e.position)
		if i >= 0 and i != sel and picked < 0: sel = i; Sfx.play("card_hover")
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		var i := _hit(e.position)
		if i >= 0: pick(i)
		elif rerolls > 0 and absf(e.position.x - size.x * 0.5) < 90 and e.position.y > _y() + CH + 6: reroll()
	elif Kit.key(e, "left"): sel = posmod(sel - 1, 3); Sfx.play("card_hover")
	elif Kit.key(e, "right"): sel = posmod(sel + 1, 3); Sfx.play("card_hover")
	elif e.is_action_pressed("card1"): pick(0)
	elif e.is_action_pressed("card2"): pick(1)
	elif e.is_action_pressed("card3"): pick(2)
	elif e.is_action_pressed("reroll"): reroll()
	elif Kit.accept(e): if t > 0.9: pick(sel)      # the same key jumps, and the hand is often still on it
	else: return
	get_viewport().set_input_as_handled()
func tick(dt: float) -> void:
	if not visible: return
	t += dt
	for i in 3:
		lift[i] = lerpf(lift[i], 1.0 if i == sel else 0.0, minf(1.0, dt * 14.0))
		if not seen[i] and t > 0.10 + i * 0.09: seen[i] = true; Sfx.play("card_show", 0.92 + 0.07 * i + 0.05 * int(cards[i].rarity))
	if picked >= 0:
		pt += dt
		if pt > 0.32: visible = false; cb.call(cards[picked]); return
	queue_redraw()
func _draw() -> void:
	var a := minf(1.0, t * 5.0) * (1.0 - clampf((pt - 0.15) * 6.0, 0.0, 1.0) if picked >= 0 else 1.0); draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.012, 0.03, 0.66 * a)); var m := size.x * 0.5
	Kit.text(self, Kit.head, Vector2(m, _y() - 62), head if head != "" else "Level %d" % level, Color(Kit.PALE, a), 1); Kit.text(self, Kit.body, Vector2(m, _y() - 30), "Take what it leaves you" if head != "" else "Choose what the dead will teach you", Color(Kit.DIM, a), 1)
	for i in 3: _card(i, a)
	if picked < 0:
		Kit.text(self, Kit.body, Vector2(m, _y() + CH + 14), ("R   Draw again  (%d left)" % rerolls) if rerolls > 0 else "No redraws left", Color(Kit.GOLD if rerolls > 0 else Kit.DIM, a), 1)
func _card(i: int, a: float) -> void:
	var c: Dictionary = cards[i]; var R: Dictionary = DB.tuning.rarities[int(c.rarity)]; var rc := Color(R.color); var k := clampf((t - 0.08 - i * 0.09) * 3.6, 0.0, 1.0); k = 1.0 - pow(1.0 - k, 3.0); var l: float = lift[i]
	if k <= 0.0: return
	var al := k * a; if picked >= 0 and i != picked: al *= maxf(0.0, 1.0 - pt * 6.0)
	var o := Vector2(_x(i), _y() + (1.0 - k) * 60.0 - l * 8.0).round(); if picked == i: o.y -= pt * 40.0
	var r := Rect2(o, Vector2(CW, CH)); var mid := o + Vector2(CW * 0.5, 74)
	if int(c.rarity) >= 3 or l > 0.01:      # light behind the card: stronger with rarity
		var g := (0.05 + 0.035 * int(c.rarity)) * (0.5 + 0.5 * l) * al
		for q in 5: draw_rect(r.grow(3 + q * 4), Color(rc, g * (1.0 - q * 0.18)))
	Kit.frame(self, r, Color(rc.lerp(Kit.LINE, 0.25 * (1.0 - l)), al), Color(0.050, 0.040, 0.062, 0.97 * al))
	for y in 26: draw_rect(Rect2(o.x + 5, o.y + 5 + y * 5, CW - 10, 5), Color(rc, 0.17 * al * (1.0 - y / 26.0)))      # niche wash
	if int(c.rarity) >= 2:
		for q in 12: var an := q * TAU / 12.0 + t * 0.35; var v := Vector2(cos(an), sin(an)); var n := Vector2(-v.y, v.x); var ln := 48.0 + 10.0 * sin(t * 2.0 + q * 2.0) + 4.0 * int(c.rarity); draw_colored_polygon(PackedVector2Array([mid + v * 16, mid + v * ln + n * 5, mid + v * ln - n * 5]), Color(rc, 0.10 * al))
	draw_circle(mid, 38, Color(0.03, 0.02, 0.04, 0.85 * al)); draw_arc(mid, 38, 0, TAU, 40, Color(rc, 0.9 * al), 1.5); draw_arc(mid, 34.5, 0, TAU, 40, Color(rc, 0.3 * al), 1.0)
	var id: String = c.id if Kit.idx.has(c.id) else "rest"; Kit.icon(self, id, mid - Vector2(32, 32) + Vector2(0, sin(t * 2.4 + i) * 1.5), 2.0, Color(1, 1, 1, al))
	Kit.text(self, Kit.body, o + Vector2(12, 10), str(i + 1), Color(Kit.DIM, al)); Kit.text(self, Kit.body, o + Vector2(CW - 12, 10), R.name, Color(rc, al), 2)
	var y := o.y + 122.0
	for s in Kit.lines(Kit.head, c.name, CW - 16): Kit.text(self, Kit.head, Vector2(o.x + CW * 0.5, y), s, Color(Kit.PALE, al), 1); y += 27
	Kit.text(self, Kit.body, Vector2(o.x + CW * 0.5, y + 3), c.kind, Color(rc, al), 1); y += 21; Kit.rule(self, Vector2(o.x + CW * 0.5, y + 3), CW - 40, Color(rc, al * 0.8)); y += 12
	for s: String in c.lines: Kit.text(self, Kit.body, Vector2(o.x + CW * 0.5, y), s, Color("#ffd98a", al), 1); y += 16
	y += 3; Kit.para(self, Kit.body, Vector2(o.x + 14, y), c.desc, CW - 28, Color(Kit.PALE.darkened(0.12), al), 1, 2)
	if c.has("hint"): Kit.para(self, Kit.body, Vector2(o.x + 10, o.y + CH - 14 - 15 * Kit.lines(Kit.body, c.hint, CW - 20).size() + 4), c.hint, CW - 20, Color("#ff6a4a", al * (0.75 + 0.25 * sin(t * 4.0))), 1, 1)
	if picked == i: draw_rect(r, Color(1, 0.95, 0.8, maxf(0.0, 0.7 - pt * 5.0)))
