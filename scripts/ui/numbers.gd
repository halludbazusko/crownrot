class_name Numbers extends Control
## Damage numbers drawn in one pass. Repeated small hits on the same target merge into one rising total.
const COL := {"steel": Color("#f3ead2"), "fire": Color("#ffae4a"), "lightning": Color("#d3c0ff"), "ice": Color("#a8ecff"), "dark": Color("#c887ff"), "holy": Color("#ffe59a"), "arcane": Color("#8fb2ff"), "royal": Color("#9fe4ff"), "poison": Color("#a8df5c"), "hostile": Color("#ff5a4a"), "heal": Color("#7ff0a0"), "xp": Color("#7ff0d0")}
var game: Node; var list: Array[Dictionary] = []; var idx := {}; var font: Font; var big: Font
func _ready() -> void: font = load("res://assets/fonts/numeral_m.fnt"); big = load("res://assets/fonts/numeral_l.fnt"); mouse_filter = MOUSE_FILTER_IGNORE; set_anchors_and_offsets_preset(PRESET_FULL_RECT)
func pop(p: Vector3, a: float, crit: bool, el: String, id: int) -> void:
	if not Settings.g("damage_numbers"): return
	if id >= 0 and not crit and idx.has(id):
		var o: Dictionary = idx[id]
		if o.t < 0.35: o.a += a; o.t = minf(o.t, 0.08); o.p = p; return
	var busy: float = game.fx.shown if id >= 0 else 0.0
	if list.size() > int(lerpf(46.0, 16.0, busy)):
		if not crit and id >= 0: return
		list.pop_front()
	var bigs := 0
	for o in list: bigs += int(o.c)
	var d := {"p": p, "a": a, "c": crit and bigs < int(lerpf(7.0, 3.0, busy)), "e": el, "t": 0.0, "x": randf_range(-10, 10), "i": id}; list.append(d)
	if id >= 0 and not crit: idx[id] = d
func clear() -> void: list.clear(); idx.clear()
func tick(dt: float) -> void:
	var k: Array[Dictionary] = []
	for d in list:
		d.t += dt
		if d.t < (0.95 if d.c else 0.7): k.append(d)
		elif idx.get(d.i) == d: idx.erase(d.i)
	list = k; queue_redraw()
func _draw() -> void:
	var cam: Camera3D = game.rig.cam
	for d in list:
		if cam.is_position_behind(d.p): continue
		var s := cam.unproject_position(d.p); var f := big if d.c else font; var t: float = d.t; var life := 0.95 if d.c else 0.7; var tx := str(maxi(1, roundi(d.a))); if d.i == -2: tx = "+" + tx
		var fs := 38 if d.c else 20; var w := f.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x; var c: Color = COL.get(d.e, Color.WHITE)
		if d.c: c = c.lerp(Color("#fff2b0"), 0.45)
		c.a = clampf((life - t) * 4.0, 0.0, 1.0); var q := Vector2(roundf(s.x - w * 0.5 + d.x), roundf(s.y - 26.0 * (1.0 - pow(1.0 - minf(1.0, t / life), 3.0)) - (6.0 * maxf(0.0, 1.0 - t * 9.0) if d.c else 0.0)))
		draw_string(f, q + Vector2(1, 1), tx, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0.03, 0.02, 0.05, c.a)); draw_string(f, q, tx, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, c)
