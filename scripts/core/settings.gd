extends Node
## Player-facing options. Everything visual is applied here so that quality changes never change the art identity.
signal changed

const PATH := "user://settings.cfg"
const DEFAULTS := {
	"pixel_size": 3, "dither": 0.45, "outline": 0.72, "bloom": 1.0, "particles": 1.0, "vfx_quality": 2, "proj_bright": 1.0, "own_fx": 1.0,
	"shake": 1.0, "fog": true, "shadows": 2, "damage_numbers": true, "fullscreen": false, "vsync": true,
	"master": 0.9, "sfx": 0.85, "music": 0.7, "sensitivity": 1.0, "invert_y": false,
}
var v: Dictionary = DEFAULTS.duplicate()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_inputs()
	for b in ["SFX", "Music"]:
		AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	var lim := AudioEffectHardLimiter.new(); lim.ceiling_db = -0.5; AudioServer.add_bus_effect(0, lim)
	var c := ConfigFile.new()
	if c.load(PATH) == OK:
		for k in DEFAULTS:
			var x: Variant = c.get_value("s", k, DEFAULTS[k])
			if typeof(x) == typeof(DEFAULTS[k]) or (x is float and DEFAULTS[k] is int): v[k] = x
	apply()

func g(k: String) -> Variant: return v[k]

func put(k: String, x: Variant) -> void:
	v[k] = x; apply()
	if Probe_active() and not OS.get_cmdline_user_args().has("--saves"): return   # automated tests must never overwrite the player's options
	var c := ConfigFile.new()
	for q in v: c.set_value("s", q, v[q])
	c.save(PATH)

func apply() -> void:
	RenderingServer.global_shader_parameter_set("px_size", _px())
	RenderingServer.global_shader_parameter_set("fx_bright", float(v.proj_bright))
	RenderingServer.global_shader_parameter_set("fx_own", float(v.own_fx))
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(v.master, 0.0001)))
	AudioServer.set_bus_volume_db(1, linear_to_db(maxf(v.sfx, 0.0001)))
	AudioServer.set_bus_volume_db(2, linear_to_db(maxf(v.music, 0.0001)))
	if DisplayServer.get_name() != "headless" and not Probe_active():
		var m := DisplayServer.WINDOW_MODE_FULLSCREEN if v.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
		if (DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN) != bool(v.fullscreen): DisplayServer.window_set_mode(m)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if v.vsync else DisplayServer.VSYNC_DISABLED)
	changed.emit()

func Probe_active() -> bool: return OS.get_cmdline_user_args().has("--probe")

## Art pixels are defined at 1080p and scale with the window, so the look is the same on every display.
func _px() -> float:
	var h := float(get_window().size.y) if get_window() else 1080.0
	return maxf(1.0, roundf(float(v.pixel_size) * h / 1080.0)) if v.pixel_size > 1 else 1.0

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_SIZE_CHANGED: RenderingServer.global_shader_parameter_set("px_size", _px())

func _inputs() -> void:
	var keys := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "up": [KEY_W, KEY_UP], "down": [KEY_S, KEY_DOWN], "jump": [KEY_SPACE], "dodge": [KEY_SHIFT], "pause": [KEY_ESCAPE], "stats": [KEY_TAB], "card1": [KEY_1], "card2": [KEY_2], "card3": [KEY_3], "reroll": [KEY_R]}
	var pads := {"jump": [JOY_BUTTON_A], "dodge": [JOY_BUTTON_B, JOY_BUTTON_RIGHT_SHOULDER], "pause": [JOY_BUTTON_START], "stats": [JOY_BUTTON_BACK], "reroll": [JOY_BUTTON_Y]}
	var axes := {"left": [JOY_AXIS_LEFT_X, -1], "right": [JOY_AXIS_LEFT_X, 1], "up": [JOY_AXIS_LEFT_Y, -1], "down": [JOY_AXIS_LEFT_Y, 1], "look_left": [JOY_AXIS_RIGHT_X, -1], "look_right": [JOY_AXIS_RIGHT_X, 1], "look_up": [JOY_AXIS_RIGHT_Y, -1], "look_down": [JOY_AXIS_RIGHT_Y, 1]}
	for a in keys.keys() + axes.keys():
		if not InputMap.has_action(a): InputMap.add_action(a, 0.2)
	for a in keys:
		for k in keys[a]:
			var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
	for a in pads:
		for b in pads[a]:
			var e := InputEventJoypadButton.new(); e.button_index = b; InputMap.action_add_event(a, e)
	for a in axes:
		var e := InputEventJoypadMotion.new(); e.axis = axes[a][0]; e.axis_value = axes[a][1]; InputMap.action_add_event(a, e)
