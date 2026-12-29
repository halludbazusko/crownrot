class_name EndScreen extends Control
var game: Node; var t := 0.0; var menu: MenuList
func _ready() -> void:
	Kit.init(); set_anchors_and_offsets_preset(PRESET_FULL_RECT); menu = MenuList.new(); add_child(menu); var L: Array[Dictionary] = [{"text": "Swear it again", "cb": func() -> void: get_tree().change_scene_to_file("res://scenes/game.tscn")}, {"text": "Return to the bell", "cb": func() -> void: get_tree().change_scene_to_file("res://scenes/main_menu.tscn")}]; menu.setup(L, 1)
func _process(dt: float) -> void: t += dt; menu.position = Vector2(size.x * 0.5 - 150, size.y - 84); queue_redraw()
func _draw() -> void:
	var W := size.x; var st: RunStats = game.st; var a := minf(1.0, t * 1.5); draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.012, 0.03, 0.86 * a)); var won: bool = st.won
	Kit.text(self, Kit.title, Vector2(W * 0.5, 22), ["", "The First Bell Is Yours", "Two Bells Are Yours", "Three Bells Are Yours", "The Last Bell"][4 if game.map_i == DB.maps.size() - 1 else st.bells] if won else "Released from Service", Color(Kit.GOLD.lightened(0.3) if won else Color("#c8242c"), a), 1); Kit.rule(self, Vector2(W * 0.5, 82), 420, Color(Kit.GOLD, a))
	Kit.text(self, Kit.body, Vector2(W * 0.5, 92), _line(), Color(Kit.DIM, a), 1)
	var x := W * 0.5 - 350; var y := 124.0; Kit.frame(self, Rect2(x, y, 220, 290), Color(Kit.LINE, a)); var k := 0
	for q in [["Survived", Kit.clock(st.past + st.time)], ["Level", str(st.level)], ["Slain", str(st.kills)], ["Total damage", _n(st.damage)], ["Best single hit", _n(st.best_hit)], ["Bells silenced", str(st.bells)], ["Relics", str(st.relics.size())], ["Boons", str(st.boons.size())], ["Synergies", str(game.weapons.synergies.size())]]:
		if t > 0.25 + k * 0.1: Kit.text(self, Kit.body, Vector2(x + 18, y + 20 + k * 29), q[0], Kit.DIM); Kit.text(self, Kit.num, Vector2(x + 202, y + 15 + k * 29), q[1], Kit.PALE, 2)
		k += 1
	var rx := x + 240; Kit.frame(self, Rect2(rx, y, 460, 290), Color(Kit.LINE, a)); Kit.text(self, Kit.head, Vector2(rx + 230, y + 8), "What the weapons remember", Color(Kit.PALE, a), 1); var L: Array = game.weapons.owned.duplicate(); if game.weapons.proc.total > 0: L.append(game.weapons.proc)
	L.sort_custom(func(p: Weapons.W, q: Weapons.W) -> bool: return p.total > q.total); var top: float = maxf(1.0, L[0].total if not L.is_empty() else 1.0); var sum := 0.0; for q: Weapons.W in L: sum += q.total
	var i := 0
	for w: Weapons.W in L:
		var yy := y + 46 + i * 39; if t < 0.4 + i * 0.12: break
		Kit.icon(self, w.id if Kit.idx.has(w.id) else "chain_reaction", Vector2(rx + 14, yy)); Kit.text(self, Kit.body, Vector2(rx + 56, yy + 2), w.d.name + ("" if w.id == "proc" or w.d.has("from") else "  %d" % w.level), Kit.PALE); Kit.text(self, Kit.body, Vector2(rx + 440, yy + 2), "%s  (%d%%)" % [Kit.kilo(w.total), roundi(w.total / maxf(sum, 1.0) * 100)], Kit.GOLD, 2); Kit.bar(self, Rect2(rx + 56, yy + 20, 384, 6), w.total / top * minf(1.0, (t - 0.4 - i * 0.12) * 2.0), Kit.EL.get(w.d.elem, Kit.GOLD)); i += 1

func _line() -> String:
	var st: RunStats = game.st; var b: Dictionary = DB.bosses[game.map.boss]
	if st.won and game.map_i == DB.maps.size() - 1: return "Four bells, and nobody left to ring them for. The oath is over. You may put the sword down."
	if st.won: return "%s is dead. The road to %s is not built yet: for now, the run ends here." % [b.name, DB.maps[game.map_i + 1].name if game.map_i + 1 < DB.maps.size() else "the end"]
	return b.kept if game.boss_on else "You fell in %s, %s before the bell." % [game.map.name, Kit.clock(maxf(0.0, float(game.map.duration) - st.time))]

func _n(x: float) -> String:   # grouped digits: the numeral face has no letters
	var t := str(int(x)); var o := ""
	for i in t.length(): o += t[i] + ("," if (t.length() - 1 - i) % 3 == 0 and i < t.length() - 1 else "")
	return o
