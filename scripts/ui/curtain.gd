class_name Curtain extends Control
## The dark between two maps. It closes, says two lines while the world changes underneath, and opens again.
var t := -1.0; var lines: Array = []; var swap := Callable(); var done := Callable(); var a := 0.0; var hold := 6.4; var swapped := false; var name_ := ""
func _ready() -> void: Kit.init(); set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
## A full crossing between maps.
func cross(l: Array, title: String, under: Callable, after: Callable) -> void: lines = l; name_ = title; swap = under; done = after; t = 0.0; swapped = false; hold = 6.4
## A blink: down, do something, up.
func blink(under: Callable) -> void: lines = []; name_ = ""; swap = under; done = Callable(); t = 0.0; swapped = false; hold = 0.75
## The last curtain: two lines over whatever is on the stage, and then the dark for good.
func close(l: Array) -> void: lines = l; name_ = ""; swap = Callable(); done = Callable(); t = 0.0; swapped = true; hold = 60.0
func _process(dt: float) -> void:
	if t < 0.0: return
	t += minf(dt, 0.05 * maxf(1.0, Engine.time_scale)); var close := 1.0 if not lines.is_empty() else 0.35; a = clampf(t / close, 0.0, 1.0) * clampf((hold - t) / (1.1 if not lines.is_empty() else 0.4) + 1.0, 0.0, 1.0)
	if not swapped and t > close + 0.15: swapped = true; swap.call()
	if done.is_valid() and t > hold: var c := done; done = Callable(); c.call()
	if t > hold + 1.1: t = -1.0; a = 0.0
	queue_redraw()
func _draw() -> void:
	if a <= 0.0: return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.012, 0.010, 0.016, smoothstep(0.0, 1.0, a))); var m := size * 0.5
	var w := a * clampf((hold - t) / 0.7, 0.0, 1.0)      # the words are gone before the next map says its name
	for i in lines.size(): Kit.text(self, Kit.body, Vector2(m.x, m.y - 30 + i * 26), lines[i], Color(Kit.PALE, clampf(t - 1.2 - i * 1.5, 0.0, 1.0) * w), 1)
	if name_ != "": Kit.rule(self, Vector2(m.x, m.y + 34), 260 * clampf((t - 1.6) / 4.0, 0.0, 1.0), Color(Kit.GOLD, clampf(t - 1.2, 0.0, 1.0) * w))
