extends Node
## Lifetime statistics and codex discoveries.
const PATH := "user://save.json"
var d := {"runs": 0, "wins": 0, "kills": 0, "best_time": 0.0, "best_level": 0, "best_kills": 0, "damage": 0.0, "bosses": 0, "found": {}}

func _ready() -> void:
	if FileAccess.file_exists(PATH):
		var x: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if x is Dictionary:
			for k in x: d[k] = x[k]

func discover(id: String) -> bool:
	if d.found.has(id): return false
	d.found[id] = true; return true

func end_run(st: Dictionary) -> void:
	d.runs += 1; d.wins += int(st.won); d.kills += st.kills; d.damage += st.damage; d.bosses += int(st.bells)
	d.best_time = maxf(d.best_time, st.time); d.best_level = maxi(int(d.best_level), st.level); d.best_kills = maxi(int(d.best_kills), st.kills); save()

func save() -> void:
	if Settings.Probe_active() and not OS.get_cmdline_user_args().has("--saves"): return   # automated tests must never touch the player's record
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(d))
