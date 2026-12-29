extends Node
## Lifetime statistics and codex discoveries.
const PATH := "user://save.json"
var d := {"runs": 0, "wins": 0, "kills": 0, "best_time": 0.0, "best_level": 0, "best_kills": 0, "damage": 0.0, "bosses": 0, "found": {}, "hero": "oathless"}

func _ready() -> void:
	if FileAccess.file_exists(PATH):
		var x: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if x is Dictionary:
			for k in x: d[k] = x[k]

# ---- the run in progress
const RUN := "user://run.json"
var resuming := false
func _run_path() -> String: return Probe.out + "/run.json" if Settings.Probe_active() else RUN
func hero() -> String: var h: String = Probe.sets.get("hero", d.hero); return h if DB.characters.has(h) else "oathless"
func hero_id(c: Dictionary) -> String: return DB.characters.find_key(c)
func run() -> Dictionary:
	if not FileAccess.file_exists(_run_path()): return {}
	var x: Variant = JSON.parse_string(FileAccess.get_file_as_string(_run_path()))
	return x if x is Dictionary and int(x.get("v", 0)) == 1 and DB.characters.has(x.get("hero", "")) and int(x.get("map", 99)) < DB.maps.size() else {}
## The run to continue, if that is what was asked for; asked for once.
func take_run() -> Dictionary: var y := resuming or Probe.sets.has("resume"); resuming = false; return run() if y else {}
func keep_run(b: Dictionary) -> void:      # written beside the old one and then swapped in, so a crash cannot leave half a run
	b.v = 1; var p := _run_path(); var f := FileAccess.open(p + ".new", FileAccess.WRITE); if f == null: return
	f.store_string(JSON.stringify(b)); f.close(); DirAccess.rename_absolute(ProjectSettings.globalize_path(p + ".new"), ProjectSettings.globalize_path(p))
func drop_run() -> void: if FileAccess.file_exists(_run_path()) and (not Probe.on or Probe.sets.has("keep")): DirAccess.remove_absolute(ProjectSettings.globalize_path(_run_path()))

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
