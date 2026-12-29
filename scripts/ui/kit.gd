class_name Kit
## Drawing vocabulary for every screen: type, frames, bars, icons. All hand-drawn in canvas code, no theme defaults.
const INK := Color("#0a080d"); const PANEL := Color(0.045, 0.036, 0.058, 0.94); const LINE := Color("#4a3b2c"); const GOLD := Color("#c99a4b"); const PALE := Color("#e8dcc0"); const DIM := Color("#96897a"); const RED := Color("#b8202c"); const EMBER := Color("#ff8a3a")
const EL := {"steel": Color("#b8cde6"), "fire": Color("#ff8a3a"), "lightning": Color("#7cc0ff"), "ice": Color("#8fe6ee"), "dark": Color("#b06af0"), "holy": Color("#ffd566"), "arcane": Color("#ff7fc4"), "hostile": Color("#ff5a4a"), "royal": Color("#7fd8ff"), "poison": Color("#9adc40"), "xp": Color("#63ecc4")}
static var title: Font; static var head: Font; static var body: Font; static var num: Font; static var big: Font; static var atlas: Texture2D; static var idx := {}
static func init() -> void:
	if title: return
	title = load("res://assets/fonts/crown_l.fnt"); head = load("res://assets/fonts/crown_m.fnt"); body = load("res://assets/fonts/clerk.fnt"); num = load("res://assets/fonts/numeral_m.fnt"); big = load("res://assets/fonts/numeral_l.fnt"); atlas = load("res://assets/ui/icons.png"); idx = JSON.parse_string(FileAccess.get_file_as_string("res://assets/ui/icons.json"))
static func sz(f: Font) -> int: return 62 if f == title else 32 if f == head else 38 if f == big else 20 if f == num else 14
static func width(f: Font, s: String) -> float: return f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz(f)).x
## align: 0 left, 1 centre, 2 right. y is the top of the line.
static func text(c: CanvasItem, f: Font, p: Vector2, s: String, col := PALE, align := 0, shadow := true) -> void:
	if align > 0: p.x -= width(f, s) * 0.5 * align
	p = Vector2(roundf(p.x), roundf(p.y + f.get_ascent(sz(f))))
	if shadow: c.draw_string(f, p + Vector2(1, 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz(f), Color(0.02, 0.01, 0.03, col.a))
	c.draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz(f), col)
static func lines(f: Font, s: String, w: float) -> PackedStringArray:
	var out := PackedStringArray(); var line := ""
	for x in s.split(" "):
		var t := x if line == "" else line + " " + x
		if width(f, t) > w and line != "": out.append(line); line = x
		else: line = t
	out.append(line); return out
static func para(c: CanvasItem, f: Font, p: Vector2, s: String, w: float, col := PALE, align := 0, lead := 0) -> float:
	for l in lines(f, s, w): text(c, f, p + Vector2(w * 0.5 * align, 0), l, col, align); p.y += sz(f) + lead
	return p.y
static var faces := {}      # portraits stay loaded; a texture freed after the draw call is drawn white
static func icon(c: CanvasItem, id: String, p: Vector2, s := 1.0, mod := Color.WHITE) -> void:
	if id.begins_with("p_"):
		var key := "%s_%s" % [id.substr(2), "s" if s <= 1.0 else "l"]
		if not faces.has(key): faces[key] = load("res://assets/ui/portraits/%s.png" % key)
		var t: Texture2D = faces[key]; c.draw_texture(t, (p + (Vector2(32, 32) * s - t.get_size()) * 0.5).round(), mod)
	elif idx.has(id): c.draw_texture_rect_region(atlas, Rect2(p.round(), Vector2(32, 32) * s), Rect2(idx[id][0], idx[id][1], 32, 32), mod)
static func frame(c: CanvasItem, r: Rect2, accent := LINE, fill := PANEL) -> void:
	r = Rect2(r.position.round(), r.size.round()); c.draw_rect(r.grow(2), Color(INK, accent.a)); c.draw_rect(r, fill); c.draw_rect(r.grow(-0.5), Color(accent, accent.a * 0.9), false, 1.0); c.draw_rect(r.grow(-3.5), Color(accent, accent.a * 0.28), false, 1.0)
	for q in 4:      # riveted corners
		var p := Vector2(r.position.x if q % 2 == 0 else r.end.x, r.position.y if q < 2 else r.end.y); var d := Vector2(1 if q % 2 == 0 else -1, 1 if q < 2 else -1)
		c.draw_colored_polygon(PackedVector2Array([p - d * 3, p + Vector2(d.x * 6, -d.y * 3), p + Vector2(d.x * 1, d.y * 1), p + Vector2(-d.x * 3, d.y * 6)]), INK); c.draw_colored_polygon(PackedVector2Array([p - d * 2, p + Vector2(d.x * 5, -d.y * 2), p + Vector2(d.x * 0.5, d.y * 0.5), p + Vector2(-d.x * 2, d.y * 5)]), Color(accent.lightened(0.25), accent.a))
static func rule(c: CanvasItem, m: Vector2, w: float, col := GOLD) -> void:
	m = m.round(); c.draw_rect(Rect2(m.x - w * 0.5, m.y, w * 0.5 - 6, 1), Color(col, col.a * 0.6)); c.draw_rect(Rect2(m.x + 6, m.y, w * 0.5 - 6, 1), Color(col, col.a * 0.6)); gem(c, m + Vector2(0, 0.5), 3.5, col)
static func gem(c: CanvasItem, m: Vector2, s: float, col: Color) -> void: if s > 0.4: c.draw_colored_polygon(PackedVector2Array([m + Vector2(0, -s), m + Vector2(s, 0), m + Vector2(0, s), m + Vector2(-s, 0)]), col); c.draw_colored_polygon(PackedVector2Array([m + Vector2(0, -s), m + Vector2(s, 0), m]), col.lightened(0.35))
static func bar(c: CanvasItem, r: Rect2, k: float, col: Color, ghost := -1.0, dark := Color("#1a1016")) -> void:
	r = Rect2(r.position.round(), r.size.round()); c.draw_rect(r.grow(2), INK); c.draw_rect(r.grow(1), LINE); c.draw_rect(r, dark); k = clampf(k, 0.0, 1.0)
	if ghost > k: c.draw_rect(Rect2(r.position, Vector2(roundf(r.size.x * minf(ghost, 1.0)), r.size.y)), Color("#e8c98a"))
	var w := roundf(r.size.x * k); if w < 1.0: return
	c.draw_rect(Rect2(r.position, Vector2(w, r.size.y)), col); var h := maxf(1.0, floorf(r.size.y * 0.3)); c.draw_rect(Rect2(r.position, Vector2(w, h)), col.lightened(0.28)); c.draw_rect(Rect2(r.position + Vector2(0, r.size.y - h), Vector2(w, h)), col.darkened(0.32)); c.draw_rect(Rect2(r.position + Vector2(w - 1, 0), Vector2(1, r.size.y)), col.lightened(0.6))
static func clock(s: float) -> String: return "%d:%02d" % [int(s) / 60, int(s) % 60]
static func kilo(x: float) -> String: return ("%.1fm" % (x / 1e6)) if x >= 1e6 else ("%.1fk" % (x / 1e3)) if x >= 1e4 else str(int(x))
static func key(e: InputEvent, dir: String) -> bool: return e.is_action_pressed(dir, true) or e.is_action_pressed("ui_" + dir, true)
static func accept(e: InputEvent) -> bool: return e.is_action_pressed("ui_accept")
