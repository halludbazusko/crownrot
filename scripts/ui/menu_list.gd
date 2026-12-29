class_name MenuList extends Control
## Vertical blackletter menu: mouse, keyboard and pad.
var items: Array[Dictionary] = []; var sel := 0; var t := 0.0; var step := 34.0; var align := 0; var glow: Array[float] = []; var on := true
func setup(list: Array[Dictionary], al := 0) -> void: items = list; align = al; glow.resize(items.size()); glow.fill(0.0); custom_minimum_size = Vector2(300, step * items.size()); size = custom_minimum_size; Kit.init()
func _at(p: Vector2) -> int: var i := int((p.y - global_position.y) / step); return i if i >= 0 and i < items.size() and p.y >= global_position.y and p.x > global_position.x - 20 and p.x < global_position.x + size.x and not items[i].get("off", false) else -1
func _process(dt: float) -> void:
	t += dt
	for i in items.size(): glow[i] = move_toward(glow[i], 1.0 if i == sel and on else 0.0, dt * 6.0)
	queue_redraw()
func _input(e: InputEvent) -> void:
	if not on or not is_visible_in_tree(): return
	if e is InputEventMouseMotion:
		var i := _at(e.position)
		if i >= 0 and i != sel: sel = i; Sfx.play("card_hover")
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		var i := _at(e.position)
		if i >= 0: sel = i; _go()
	elif Kit.key(e, "down"): _mv(1)
	elif Kit.key(e, "up"): _mv(-1)
	elif Kit.accept(e): _go()
func _mv(d: int) -> void:
	for k in items.size():
		sel = posmod(sel + d, items.size())
		if not items[sel].get("off", false): break
	Sfx.play("card_hover")
func _go() -> void: Sfx.play("ui_click"); get_viewport().set_input_as_handled(); (items[sel].cb as Callable).call()
func _draw() -> void:
	for i in items.size():
		var g := glow[i]; var x := size.x * 0.5 * align; var c: Color = Kit.DIM.lerp(Kit.PALE, g) if not items[i].get("off", false) else Color(Kit.DIM, 0.4); var y := i * step; var w := Kit.width(Kit.head, items[i].text)
		if g > 0.0:
			var x0 := x - w * 0.5 * align; draw_rect(Rect2(x0 - 14, y + step * 0.5 - 9, (w + 28) * g, 16), Color(0.55, 0.10, 0.08, 0.30 * g)); Kit.gem(self, Vector2(x0 - 16 - 2 * sin(t * 4.0), y + step * 0.5), 4.0 * g, Kit.EMBER)
			if align > 0: Kit.gem(self, Vector2(x0 + w + 16 + 2 * sin(t * 4.0), y + step * 0.5), 4.0 * g, Kit.EMBER)
		Kit.text(self, Kit.head, Vector2(x + (6.0 * g if align == 0 else 0.0), y), items[i].text, c, align)
