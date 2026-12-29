extends Node
## Automated playtest driver. Inactive unless launched with `-- --probe`.
##   --shots=2,5,8   screenshot times (s)        --out=dir     --speed=4  simulation speed    --quit=10
##   --set=key:value  test hooks (see Game.probe_setup)       --bot  steer and pick cards automatically
var on := false; var shots: Array[float] = []; var out := "user://"; var quit_at := 10.0; var t := 0.0; var bot := false; var sets := {}; var speed := 1.0
var ft: Array[float] = []; var cur := Vector2.ZERO; var n := 0; var log_t := 0.0; var acts: Array = []; var holds: Array = []

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS; on = Settings.Probe_active()
	if not on: set_process(false); return
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		match kv[0]:
			"shots": for s in kv[1].split(","): shots.append(float(s))
			"out": out = kv[1]
			"quit": quit_at = float(kv[1])
			"speed": speed = float(kv[1])
			"do": for s in kv[1].split(","): acts.append(s.split(";"))      # --do=1.0;ui_accept,2.0;click;480;300,2.5;move;100;90,3;hold;up;1.5
			"bot": bot = true
			"set": var q := kv[1].split(":"); sets[q[0]] = ":".join(q.slice(1)) if q.size() > 1 else "1"
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); AudioServer.set_bus_mute(0, true)
	Engine.time_scale = speed

func _process(dt: float) -> void:
	t += dt; ft.append(Performance.get_monitor(Performance.TIME_PROCESS))
	if not shots.is_empty() and t >= shots[0]:
		var s: float = shots.pop_front(); await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/shot_%02d.png" % [out, n]); n += 1; print("SHOT %d t=%.1f fps=%d draws=%d prims=%d" % [n - 1, s, Engine.get_frames_per_second(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	while not acts.is_empty() and t >= float(acts[0][0]): _act(acts.pop_front())
	for h in holds.duplicate():
		if t >= h[1]: _press(h[0], false); holds.erase(h)
	var sc := get_tree().current_scene
	if t >= quit_at and shots.is_empty(): print("PROBE END t=%.1f state=%s sim=%s" % [t, sc.get("state") if sc else null, sc.get("now") if sc else null]); get_tree().quit()

func _press(a: String, on_: bool) -> void: var e := InputEventAction.new(); e.action = a; e.pressed = on_; e.strength = 1.0 if on_ else 0.0; Input.parse_input_event(e)
func _act(a: PackedStringArray) -> void:
	var k := get_tree().current_scene; print("DO %.1f %s  scene=%s" % [t, " ".join(a.slice(1)), k.name if k else "-"])
	if a[1] == "click" or a[1] == "move":
		var sz := Vector2(get_window().size); var p := Vector2(float(a[2]), float(a[3])) * sz / Vector2(960, 540)
		var m := InputEventMouseMotion.new(); m.position = p; m.global_position = p; Input.parse_input_event(m)
		if a[1] == "click":
			for d in [true, false]: var b := InputEventMouseButton.new(); b.button_index = MOUSE_BUTTON_LEFT; b.pressed = d; b.position = p; b.global_position = p; Input.parse_input_event(b)
	elif a[1] == "clear": sets = {}      # from here on the game runs as a player would start it
	elif a[1] == "hold": _press(a[2], true); holds.append([a[2], t + float(a[3])])
	elif a[1] == "say": var g := k; print("STATE ", g.get("state"), " pos=", g.player.pos if g.get("player") else null, " hp=", g.player.hp if g.get("player") else null, " lv=", g.st.level if g.get("st") else null, " page=", g.get("page"))
	else: _press(a[1], true); _press.call_deferred(a[1], false)
