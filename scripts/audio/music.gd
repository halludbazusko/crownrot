extends Node
## Vertical music: every stem of a set runs in sync, and intensity decides which are audible.
const SETS := {"menu": ["menu"], "map1": ["map1_pad", "map1_pulse", "map1_drums", "map1_choir"], "boss": ["boss_drive", "boss_choir"],
	"map2": ["map2_pad", "map2_pulse", "map2_drums", "map2_choir"], "boss2": ["boss2_drive", "boss2_choir"],
	"map3": ["map3_pad", "map3_pulse", "map3_drums", "map3_choir"], "boss3": ["boss3_drive", "boss3_choir"],
	"map4": ["map4_pad", "map4_pulse", "map4_drums", "map4_choir"], "boss4": ["boss4_drive", "boss4_choir"], "dawn": ["dawn"]}
var players := {}; var target := {}; var cur := ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for s in SETS:
		for n in SETS[s]:
			var st: AudioStreamWAV = load("res://assets/audio/music/%s.wav" % n)
			st.loop_mode = AudioStreamWAV.LOOP_FORWARD; st.loop_begin = 0; st.loop_end = int(st.get_length() * st.mix_rate)
			var p := AudioStreamPlayer.new(); p.stream = st; p.bus = "Music"; p.volume_db = -80.0; add_child(p); players[n] = p; target[n] = 0.0

func play_set(s: String) -> void:
	if s == cur: return
	cur = s
	for n in players: target[n] = 0.0
	for n in SETS.get(s, []): players[n].play(); target[n] = 0.8

## x: 0 calm .. 1 full score
func intensity(x: float) -> void:
	if cur.begins_with("map"): target[cur + "_pad"] = 0.75; target[cur + "_pulse"] = clampf(0.25 + x * 1.6, 0.0, 0.8); target[cur + "_drums"] = clampf((x - 0.18) * 2.4, 0.0, 0.85); target[cur + "_choir"] = clampf((x - 0.55) * 2.0, 0.0, 0.7)
	elif cur.begins_with("boss"): target[cur + "_drive"] = 0.9; target[cur + "_choir"] = clampf(0.35 + x, 0.0, 0.9)

func _process(dt: float) -> void:
	for n in players:
		var p: AudioStreamPlayer = players[n]
		var l := move_toward(db_to_linear(p.volume_db), float(target[n]), dt * 0.45); p.volume_db = linear_to_db(maxf(l, 0.0001))
		if l <= 0.0002 and p.playing and not SETS.get(cur, []).has(n): p.stop()
