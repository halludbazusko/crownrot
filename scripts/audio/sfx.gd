extends Node
## Voice-limited sound pool. Each sound has a minimum retrigger gap so dense combat stays a texture, not a wall.
const GAP := {"hit_flesh": 0.045, "hit_metal": 0.06, "crit": 0.07, "xp": 0.035, "die_husk": 0.06, "die_bone": 0.05, "zap": 0.05, "ice_shatter": 0.07, "fire_boom": 0.07, "die_armor": 0.09, "die_beast": 0.08, "die_ghost": 0.1, "enemy_shot": 0.08, "holy_beam": 0.09, "thunder": 0.12, "dark_implode": 0.15, "arcane_cast": 0.06, "die_wood": 0.05, "thorn_burst": 0.09, "spore_pop": 0.07, "root_rumble": 0.12, "die_cinder": 0.05, "magma": 0.09, "magma_hit": 0.08, "flame_breath": 0.28, "burrow": 0.15, "die_null": 0.05, "die_porcelain": 0.06, "die_cantor": 0.1, "gaze": 0.1, "gaze_charge": 0.12, "fold": 0.08, "palm": 0.07, "choir_note": 0.05, "unmake": 0.12, "star_fall": 0.12, "well_open": 0.2}
const VOL := {"hit_flesh": -13.0, "hit_metal": -15.0, "crit": -10.0, "xp": -17.0, "sword_swing_0": -9.0, "sword_swing_1": -9.0, "sword_swing_2": -9.0, "sword_wave": -10.0, "fire_boom": -9.0, "fire_cast": -14.0, "zap": -13.0, "thunder": -9.0, "ice_cast": -16.0, "ice_shatter": -12.0, "dark_cast": -11.0, "dark_implode": -8.0, "arcane_cast": -17.0, "spectral": -15.0, "die_husk": -13.0, "die_bone": -12.0, "die_armor": -10.0, "die_ghost": -11.0, "die_beast": -13.0, "enemy_shot": -12.0, "holy_beam": -10.0, "holy_cast": -14.0, "step": -24.0, "dodge": -10.0, "jump": -13.0, "land": -15.0, "telegraph": -14.0, "amb_wind": -15.0, "amb_fire": -10.0, "card_hover": -10.0, "ui_click": -8.0, "meteor_fall": -12.0, "die_wood": -13.0, "thorn_burst": -10.0, "spore_pop": -8.0, "root_rumble": -3.0, "bloom": -5.0, "mother_wail": -3.0, "mother_death": -2.0, "die_cinder": -12.0, "magma": -9.0, "magma_hit": -9.0, "flame_breath": -10.0, "burrow": -9.0, "tide_warn": -7.0, "tide": -5.0, "hill_groan": -8.0, "cold_bell": -4.0, "amb_ash": -12.0, "colossus_roar": -1.0, "colossus_fist": -2.0, "colossus_breath": -4.0, "pour": -1.0, "colossus_death": 0.0, "die_null": -14.0, "die_porcelain": -14.0, "die_cantor": -11.0, "gaze": -10.0, "gaze_charge": -15.0, "fold": -10.0, "palm": -8.0, "choir_note": -11.0, "unmake": -6.0, "unmake_warn": -8.0, "fall": -4.0, "well_open": -9.0, "well_shut": -5.0, "eye_open": -4.0, "vigil_light": -8.0, "vigil_out": -9.0, "star_fall": -12.0, "blade": -10.0, "god_below": -4.0, "god_rise": -1.0, "god_voice": -2.0, "god_rake": -2.0, "god_spin": -7.0, "god_clap": -1.0, "god_crack": -4.0, "god_death": 0.0, "dawn": -2.0}
var lib := {}; var last := {}; var pool: Array[AudioStreamPlayer] = []; var pool3: Array[AudioStreamPlayer3D] = []; var i := 0; var j := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for f in ResourceLoader.list_directory("res://assets/audio/sfx"):
		if f.ends_with(".wav"): lib[f.get_basename()] = load("res://assets/audio/sfx/" + f)
	for k in 20:
		var p := AudioStreamPlayer.new(); p.bus = "SFX"; add_child(p); pool.append(p)
	for k in 28:
		var p := AudioStreamPlayer3D.new(); p.bus = "SFX"; p.unit_size = 16.0; p.max_distance = 70.0; p.attenuation_filter_cutoff_hz = 9000.0; add_child(p); pool3.append(p)

func _ok(n: String) -> bool:
	if not lib.has(n): push_warning("missing sfx " + n); return false
	var t := Time.get_ticks_msec() * 0.001
	if t - float(last.get(n, -9.0)) < float(GAP.get(n, 0.02)): return false
	last[n] = t; return true

func play(n: String, pitch := 1.0, db := 0.0, spread := 0.06) -> void:
	if not _ok(n): return
	var p := pool[i]; i = (i + 1) % pool.size()
	p.stream = lib[n]; p.pitch_scale = pitch * randf_range(1.0 - spread, 1.0 + spread); p.volume_db = float(VOL.get(n, -6.0)) + db; p.play()

func at(n: String, pos: Vector3, pitch := 1.0, db := 0.0, spread := 0.08) -> void:
	if not _ok(n): return
	var p := pool3[j]; j = (j + 1) % pool3.size()
	p.stream = lib[n]; p.global_position = pos; p.pitch_scale = pitch * randf_range(1.0 - spread, 1.0 + spread); p.volume_db = float(VOL.get(n, -6.0)) + db + 3.0; p.play()

func looped(n: String) -> AudioStreamWAV:
	var s: AudioStreamWAV = lib[n].duplicate(); s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_begin = 0; s.loop_end = int(s.get_length() * s.mix_rate); return s
