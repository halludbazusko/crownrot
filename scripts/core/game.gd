extends Node3D
## One run. Owns the systems, their update order, and the flow between combat, choices, boss and end.
enum { PLAY, DRAFT, PAUSED, OVER, TRAVEL }
var state := PLAY; var st := RunStats.new(); var map: Dictionary; var world: Node3D; var ground: Ground; var fx: Vfx; var rig: CameraRig; var player: Player; var enemies: Enemies; var shots: Projectiles; var weapons: Weapons; var pickups: Pickups; var numbers: Numbers; var director := Director.new(); var hud: Hud; var boss: Node3D
var tasks: Array[Dictionary] = []; var now := 0.0; var stop := 0.0; var pending := 0; var boss_on := false; var over_t := -1.0; var won := false; var hurt_log := 0.0; var bot_ang := 0.0; var bot_log := 0.0; var flames: MultiMesh; var amb: Array[AudioStreamPlayer] = []; var dodge_req := false; var jump_req := false; var hero: Dictionary; var saved := {}; var prof := {}
var map_i := 0; var sleeper: BossBase; var curtain: Curtain; var bequest := false; var leaving := 0.0; var arrive := 0.0; var props: Array[Node] = []; var warm: Array = []; var warm_names: Array[String] = []

func _ready() -> void:
	saved = SaveData.take_run(); hero = DB.characters[saved.hero if not saved.is_empty() else SaveData.hero()]; st.setup(hero); rig = CameraRig.new(); add_child(rig)
	var gl := CanvasLayer.new(); gl.layer = 1; add_child(gl); var g := ColorRect.new(); g.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); g.mouse_filter = Control.MOUSE_FILTER_IGNORE; g.material = Assets.shader_mat("res://shaders/post_processing/grade.gdshader"); gl.add_child(g)
	fx = Vfx.new(); fx.rig = rig; fx.grade = g.material; add_child(fx)
	player = Player.new(); player.game = self; add_child(player); player.hp = st.maxhp
	enemies = Enemies.new(); enemies.game = self; add_child(enemies); shots = Projectiles.new(); shots.game = self; add_child(shots); weapons = Weapons.new(); weapons.game = self; add_child(weapons); pickups = Pickups.new(); pickups.game = self; add_child(pickups)
	var ul := CanvasLayer.new(); ul.layer = 5; add_child(ul); numbers = Numbers.new(); numbers.game = self; ul.add_child(numbers); hud = Hud.new(); hud.game = self; ul.add_child(hud); curtain = Curtain.new(); ul.add_child(curtain)
	_enter(int(saved.map) if not saved.is_empty() else int(Probe.sets.get("map", 0)) if Probe.on else 0)
	if saved.is_empty(): SaveData.drop_run(); later(4.6, func() -> void: hud.toast("Space leaps over it. Shift rolls through it.", "holy")); weapons.give(hero.weapon); SaveData.discover(hero.weapon)
	else: _resume()
	rig.dist = 24.0; Sfx.play("bell_toll", 0.8); hud.banner(map.name, map.sub); if not Probe.on: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	probe_setup()

# ---------------------------------------------------------------- the run on disk
## Everything a run is made of. Written after every choice, at every crossing and on leaving; removed when the run ends.
func pack() -> Dictionary:
	var W := []; for w in weapons.owned: W.append([w.id, w.level, w.m, w.total])
	return {"hero": SaveData.hero_id(hero), "map": map_i, "time": st.time, "past": st.past, "level": st.level, "xp": st.xp, "kills": st.kills, "damage": st.damage, "bells": st.bells, "best_hit": st.best_hit, "hp": player.hp, "second": player.second, "rerolls": hud.cards.rerolls,
		"pending": pending + int(state == DRAFT), "bequest": bequest, "proc": weapons.proc.total, "relics": st.relics, "vows": st.vows, "boons": st.boons, "weapons": W}
func unpack(b: Dictionary) -> void:
	st.level = int(b.level); st.relics = b.relics; st.vows = b.get("vows", {}); for q: Dictionary in [st.relics, st.vows]: for k in q: q[k].n = int(q[k].n)
	weapons.owned.clear()
	for w: Array in b.weapons: weapons.give(w[0]); var o: Weapons.W = weapons.owned[-1]; o.level = int(w[1]); o.m = w[2]; o.total = float(w[3]) if w.size() > 3 else 0.0
	for id: String in b.boons: st.boons[id] = true; weapons.on_boon(id)
	st.fold(); player.hp = st.maxhp
func save_run() -> void:
	if player.dead: SaveData.drop_run(); return      # leaving while falling over is still dying
	if state == OVER or player.dead or st.won or over_t > 0.0 or (Probe.on and not Probe.sets.has("keep")): return
	var b := pack()
	if boss_on and boss and boss.done or state == TRAVEL:      # the lord of this map is down: the next one is where the run continues
		if map_i + 1 >= DB.maps.size(): return
		b.map = map_i + 1; b.past = st.past + st.time; b.time = 0.0
		if state != TRAVEL and not bequest and leaving <= 0.0: b.bequest = true; b.pending += 1
	elif boss_on: b.time = float(map.duration) - 4.0
	SaveData.keep_run(b)
func _resume() -> void:
	unpack(saved); st.xp = saved.xp; st.kills = int(saved.kills); st.damage = saved.damage; st.bells = int(saved.bells); st.best_hit = saved.best_hit; st.past = saved.past; st.time = saved.time; player.hp = clampf(saved.hp, 1.0, st.maxhp); player.second = saved.second; hud.cards.rerolls = int(saved.rerolls); weapons.proc.total = saved.proc
	pending = int(saved.pending); bequest = saved.bequest; enemies.kills = st.kills; director.skip(); world.resume(st.time); player.inv = 3.0; weapons.check_synergies(); hud.queue.clear(); hud.ban = {}; hud.last_lv = st.level

# ---------------------------------------------------------------- maps
## The waves are written against a ten-minute map; a map lasts `duration` seconds. clock() is the time on the written page.
func clock() -> float: return st.time * 600.0 / float(map.duration)
func prog() -> float: return clampf(st.time / float(map.duration), 0.0, 1.0)
## Build a map and hand every system over to it. The hero, the arsenal and the score carry across.
func _enter(i: int) -> void:
	if world: remove_child(world); world.queue_free()
	for n in props: n.queue_free()
	props.clear(); if sleeper: sleeper.queue_free()
	if boss: boss.queue_free()
	boss = null; sleeper = null; boss_on = false; map_i = i; map = DB.maps[i]; world = (load(map.script) as GDScript).new(); add_child(world); world.build(); ground = world.ground; rig.ground = ground; fx.ground = ground
	for k in world.grade: fx.grade.set_shader_parameter(k, world.grade[k])
	enemies.cast_for(map.foes, world.rim, world.rim_k); world.begin(self); director.setup(self, map); _fires(); _ambient(); player.pos = ground_at(world.start); player.slow = 1.0; player.mat.set_shader_parameter("rim", 0.85 * world.rim_k); rig.focus = player.pos + Vector3.UP; rig.yaw = 0.0; rig.far = 19.0
	if DB.bosses[map.boss].get("sleeps", false): sleeper = _make_boss()
	Music.play_set(map.music); Music.intensity(0.0)

func _make_boss() -> BossBase: var b: BossBase = (load(DB.bosses[map.boss].script) as GDScript).new(); add_child(b); b.setup(self, ground_at(world.boss_at)); return b
func _keep(n: Node, host: Node = self) -> void: host.add_child(n); props.append(n)
func _fires() -> void:
	if world.fires.is_empty(): return
	var q := QuadMesh.new(); q.size = Vector2.ONE; flames = MultiMesh.new(); flames.transform_format = MultiMesh.TRANSFORM_3D; flames.use_colors = true; flames.use_custom_data = true; flames.mesh = q; flames.instance_count = world.fires.size()
	for i in world.fires.size(): var f: Dictionary = world.fires[i]; flames.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(1.35, 2.1, 1) * f.s), f.p + Vector3.DOWN * 0.25)); flames.set_instance_color(i, Color(0, 1.5, 0, 1)); flames.set_instance_custom_data(i, Color(randf() * 9, 0, 0, 0))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = flames; mi.material_override = Assets.shader_mat("res://shaders/vfx/fire.gdshader"); mi.custom_aabb = AABB(Vector3(-200, -60, -200), Vector3(400, 160, 400)); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _keep(mi)

func _ambient() -> void:
	for n: Array in world.sounds: var p := AudioStreamPlayer.new(); p.stream = Sfx.looped(n[0]); p.bus = "SFX"; p.volume_db = n[1]; _keep(p); p.play()
	for k: int in world.ambient: _keep(Ambient.make(k), player)

## Pull the next map off the disk while the boss is still talking, so the crossing never stalls.
func _warm() -> void:
	if map_i + 1 >= DB.maps.size() or not DB.maps[map_i + 1].ready: return
	var m: Dictionary = DB.maps[map_i + 1]; for f: String in m.foes: warm_names.append("res://assets/enemies/%s.glb" % DB.enemies[f].model)
	warm_names.append(DB.bosses[m.boss].model); var dir := "res://assets/environments/%s/" % m.id
	for f in ResourceLoader.list_directory(dir): if f.ends_with(".glb"): warm_names.append(dir + f)
	for n in warm_names: ResourceLoader.load_threaded_request(n)

func _travel() -> void:
	state = TRAVEL; player.control = false; Sfx.play("bell_toll", 0.55, 2); curtain.cross(map.road, map.name, _swap, _arrive); if Probe.on: print("TRAVEL from %s lv=%d kills=%d hp=%.0f/%.0f" % [map.id, st.level, st.kills, player.hp, st.maxhp]); _save_build()
	save_run()
func _swap() -> void:
	var t0 := Time.get_ticks_msec(); for n in warm_names: warm.append(ResourceLoader.load_threaded_get(n))
	st.past += st.time; st.time = 0.0; tasks.clear(); shots.list = shots.list.filter(func(p: Projectiles.P) -> bool: return p.life > 1e8); weapons.zones.clear(); pickups.list.clear(); numbers.clear(); fx.reset(); stop = 0.0; now += 30.0; _enter(map_i + 1); director.on = false; warm.clear(); warm_names.clear()
	print("SWAP to %s in %d ms" % [map.id, Time.get_ticks_msec() - t0])
func _arrive() -> void:
	state = PLAY; arrive = 5.4; player.yaw = PI; player.march = Vector3(0, 0, -0.42); player.vel = Vector3.ZERO; var p := player.pos; rig.want = 13.5; rig.dist = 13.5; rig.cinema(p + Vector3(0, 2.0, -9), Vector3(-7.0, 9.0, 19.0), 5.6, Vector3(1.1, -1.05, -0.9)); rig.cine_w = 1.0
	hud.banner(map.name, map.sub); Sfx.play("bell_toll", 0.8)
func _arrived() -> void: player.control = true; player.march = Vector3.ZERO; director.on = true; save_run(); if map.has("hint"): hud.toast(map.hint, "holy")

## The horde falls when a lord wakes or dies. Nobody's blow, so it is not counted as damage dealt.
func _cull(e: Enemies.E) -> void: var d := st.damage; e.armor = 0.0; enemies.hit(e, e.hp * 4.0 + 1.0, Vector3.ZERO, 0.0); st.damage = d
func ground_at(p: Vector3) -> Vector3: return Vector3(p.x, ground.height(p.x, p.z), p.z)
func later(t: float, c: Callable) -> void: tasks.append({"t": now + t, "c": c})
func toast(s: String, el := "steel") -> void: hud.toast(s, el)

# ---------------------------------------------------------------- frame
func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("dodge") and state == PLAY: dodge_req = true
	elif e.is_action_pressed("jump") and state == PLAY: jump_req = true
	elif e.is_action_pressed("pause"):
		if state == PLAY: pause_game(true)
		elif state == PAUSED: pause_game(false)
	elif e.is_action_pressed("stats") and state == PLAY: hud.stats_open = not hud.stats_open

func pause_game(on: bool) -> void:
	state = PAUSED if on else PLAY; hud.pause(on); _mouse()
func _mouse() -> void: if not Probe.on: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if state == PLAY else Input.MOUSE_MODE_VISIBLE
func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready(): save_run()
	if w == NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready() and state == PLAY and not Probe.on: pause_game(true)

func _process(dt: float) -> void:
	if state == PLAY:
		var left := minf(dt, 0.1 if not Probe.on else 0.6)
		while left > 0.0001 and state == PLAY: var s := minf(left, 1.0 / 30.0); left -= s; step(s)
		fx.grade.set_shader_parameter("low", clampf(1.0 - player.hp / st.maxhp / 0.35, 0.0, 1.0)); fx.grade.set_shader_parameter("desat", move_toward(float(fx.grade.get_shader_parameter("desat") if fx.grade.get_shader_parameter("desat") != null else 0.0), 0.75 if player.dead else 0.0, dt * 0.5))
		if state == PLAY and pending > 0 and not player.dead and player.control and over_t < 0.0: _open_draft()
	hud.tick(dt)
	if Probe.bot and state == DRAFT: hud.bot_pick(dt)

func step(dt: float) -> void:
	if stop > 0.0: stop -= dt; dt *= 0.06
	now += dt; var i := 0
	while i < tasks.size():
		if tasks[i].t <= now: var c: Callable = tasks[i].c; tasks.remove_at(i); c.call()
		else: i += 1
	var inp := Input.get_vector("left", "right", "up", "down")
	if Probe.bot: inp = _bot(dt)
	var w := Vector3(inp.x, 0, inp.y).rotated(Vector3.UP, rig.yaw)
	player.tick(dt, Vector2(w.x, w.z), dodge_req, jump_req); dodge_req = false; jump_req = false
	if arrive > 0.0:
		arrive -= dt; if arrive <= 0.0: _arrived()
	if leaving > 0.0 and not bequest and pending == 0:
		leaving -= dt; if leaving <= 0.0: _travel(); return
	if not boss_on and over_t < 0.0 and not player.dead and player.control:
		st.time += dt
		if st.time >= float(map.duration): _boss_time()
	var t0 := Time.get_ticks_usec(); world.tick(self, dt); director.tick(dt); enemies.tick(dt); var t1 := Time.get_ticks_usec(); weapons.tick(dt); shots.tick(dt); var t2 := Time.get_ticks_usec()
	if boss: boss.advance(dt)
	elif sleeper: sleeper.advance(dt)
	RenderingServer.global_shader_parameter_set("player_pos", player.pos)
	pickups.tick(dt); fx.tick(dt); var t3 := Time.get_ticks_usec(); numbers.tick(dt); rig.follow(player.pos + Vector3.UP * player.air * 0.35 + ((boss.pos - player.pos).limit_length(12.0) * float(boss.d.get("look", 0.30)) if boss and boss.e and not boss.done else Vector3.ZERO), player.vel, dt)
	if Probe.on: prof.e = lerpf(prof.get("e", 0.0), (t1 - t0) * 0.001, 0.05); prof.w = lerpf(prof.get("w", 0.0), (t2 - t1) * 0.001, 0.05); prof.f = lerpf(prof.get("f", 0.0), (t3 - t2) * 0.001, 0.05); _report(dt)
	if not boss_on: Music.intensity(clampf(director.pressure * 0.75 + clock() / 900.0, 0.0, 1.0))
	if over_t > 0.0:
		over_t -= dt
		if over_t <= 0.0: _finish()

# ---------------------------------------------------------------- progression
func gain_xp(x: float) -> void:
	st.xp += x * 600.0 / float(map.duration)      # a shorter map pays the same wages
	while st.xp >= st.need(): st.xp -= st.need(); st.level += 1; pending += 1; _levelled()
func _levelled() -> void:
	var m := st.maxhp; st.fold(); player.hp = minf(st.maxhp, player.hp + st.maxhp - m + 4.0); fx.play("levelup", player.pos + Vector3.UP * 0.1, 1.0, "holy"); Sfx.play("levelup")
	for e in enemies.around(player.pos, 5.0): var v := (e.pos - player.pos).normalized(); e.kbx += v.x * 9.0 * e.kbr; e.kbz += v.z * 9.0 * e.kbr
func _open_draft() -> void:
	pending -= 1; state = DRAFT; var b := bequest and pending == 0; if b: bequest = false
	hud.draft(Draft.build(self, 3 if b else 0), choose, DB.bosses[map.boss].bequest if b else ""); _mouse()
func choose(c: Dictionary) -> void:
	Draft.apply(c, self); state = PLAY; player.inv = maxf(player.inv, 0.7); hud.gained(c); _mouse(); save_run()
	if Probe.on: print("CARD t=%.0f lv%d %s [%s] %s" % [st.time, st.level, c.name, DB.tuning.rarities[c.rarity].id, ", ".join(PackedStringArray(c.lines))])
func on_evolve(w: Weapons.W) -> void:
	hud.banner(w.d.name, "Weapon evolved"); fx.play("evolve", player.pos + Vector3.UP * 0.5, 1.0, w.d.elem); fx.shock(player.pos + Vector3.UP, 0.05, 0.7); fx.flash = 0.35; rig.shake(0.7); stop = 0.15; Sfx.play("evolve")
	for e in enemies.around(player.pos, 8.0): weapons.strike(e, 60.0 * st.might, w.d.elem, w, (e.pos - player.pos).normalized(), 9.0, e.pos + Vector3.UP)
func on_synergy(s: Dictionary) -> void: hud.synergy(s); fx.play("synergy", player.pos + Vector3.UP, 1.2, s.elem); Sfx.play("synergy")

# ---------------------------------------------------------------- boss and end
func _boss_time() -> void:
	if Probe.on: _save_build("/boss%d.json" % map_i)      # so a boss can be tested again with what a real run brought to it
	var B: Dictionary = DB.bosses[map.boss]; boss_on = true; director.on = false; hud.banner(B.wake[0], B.wake[1]); Sfx.play("bell_toll", 0.6, 3); Music.play_set(B.music); shots.clear_hostile(); pickups.vacuum(); world.clear_briars(); _warm()
	for e in enemies.list:
		if e.hp > 0.0 and not e.boss: e.did = true; later(randf() * 1.6, func() -> void: if e.hp > 0.0: _cull(e))
	rig.far = maxf(19.0, float(B.get("cam", 16.5))); rig.want = maxf(rig.want, float(B.get("cam", 16.5))); rig.pitch = deg_to_rad(float(B.pitch)) if B.has("pitch") else minf(rig.pitch, deg_to_rad(-38.0)); boss = sleeper if sleeper else _make_boss(); sleeper = null; later(2.4, boss.entrance)
func on_boss_dying() -> void:
	hud.boss_hide(); st.bells += 1; player.control = false; world.clear_briars()
	for e in enemies.list: if e.hp > 0.0 and not e.boss: e.armor = 0.0; e.did = true; later(randf(), func() -> void: if e.hp > 0.0: _cull(e))
func on_boss_dead() -> void:
	var B: Dictionary = DB.bosses[map.boss]; pickups.vacuum(); player.control = true; hud.banner(B.fall[0], B.fall[1]); Music.play_set("menu"); SaveData.discover(map.boss)
	if map_i + 1 < DB.maps.size() and DB.maps[map_i + 1].ready: later(3.4, func() -> void: player.heal((st.maxhp - player.hp) * 0.5); bequest = true; pending += 1; leaving = 2.4)
	else:      # there is no fifth map: a morning, two lines, and the reckoning
		won = true; st.won = true; SaveData.drop_run(); Music.play_set("dawn" if world.finale else "menu"); player.inv = 1e6; rig.far = 24.0
		later(5.5, func() -> void: player.control = false; player.yaw = PI; rig.cinema(player.pos + Vector3(0, 3.2, -8), Vector3(-2.6, 0.2, 18.5), 40.0, Vector3(0.18, 0.05, 0.10)))
		later(9.5, func() -> void: curtain.close(map.road)); over_t = 17.5
func on_player_death() -> void:
	SaveData.drop_run(); Sfx.play("gameover"); stop = 0.3; rig.want = 9.0; Music.play_set("menu"); over_t = 3.4; hud.boss_hide()
func _finish() -> void:
	state = OVER; for w in weapons.owned: SaveData.discover(w.id)
	SaveData.end_run({"won": st.won, "kills": st.kills, "damage": st.damage, "bells": st.bells, "time": st.past + st.time, "level": st.level}); hud.finish(); _mouse()
	if Probe.on: print("END won=%s map=%s bells=%d t=%.0f lv=%d kills=%d dmg=%d" % [st.won, map.id, st.bells, st.time, st.level, st.kills, st.damage])

# ---------------------------------------------------------------- automated playtest
func probe_setup() -> void:
	if not Probe.on: return
	var s: Dictionary = Probe.sets
	for k: String in s:
		if k.begins_with("opt."): var c: Variant = Settings.DEFAULTS[k.substr(4)]; Settings.v[k.substr(4)] = (String(s[k]) == "true") if c is bool else type_convert(s[k], typeof(c)); Settings.apply()
	if s.has("seed"): seed(int(s.seed))
	if s.has("god"): st.base.hp = 1e7; st.fold(); player.hp = st.maxhp
	if s.has("weapons"):
		weapons.owned.clear(); for id in String(s.weapons).split(","): weapons.give(id)
	if s.has("wlevel"): for w in weapons.owned: w.level = int(s.wlevel); w.m = {"dmg": 0.16 * w.level, "cd": 0.06 * w.level, "area": 0.05 * w.level, "count": floorf(w.level / 4.0)}
	if s.has("relics"): for id in String(s.relics).split(","): st.relics[id] = {"n": 3, "v": DB.relics[id].base * 3}
	if s.has("boons"): for id in String(s.boons).split(","): st.boons[id] = true; weapons.on_boon(id)
	if s.has("level"): st.level = int(s.level)
	st.fold(); if s.has("time"): st.time = float(s.time); while director.ev < map.events.size() and map.events[director.ev].t < clock() - 1.0: director.ev += 1
	if s.has("draft"): pending = int(s.draft)
	if s.has("zoo"): director.on = false; var i := 0; for k in map.foes: var e := enemies.spawn(k, player.pos + Vector3(-9 + i * 3, 0, -5)); e.speed = 0.0; e.cd = 1e9; i += 1
	if s.has("build"): _load_build(s.build)
	if s.has("horde"): for i in int(s.horde): enemies.spawn(director._pick(director.wave(599).mix), director.ring_point(randf_range(6, 26)))
	if s.has("kill"): later(float(s.kill), func() -> void: player.inv = 0.0; player.second = false; player.hurt(1e8, player.pos + Vector3.RIGHT))
	if s.has("win"): later(float(s.win), func() -> void: if boss and boss.e: boss.e.immune = 0.0; boss.phase = boss.d.phases.size(); enemies.hit(boss.e, 1e9, Vector3.ZERO, 0.0))
	if s.has("pause"): later(float(s.pause), func() -> void: pause_game(true))
	if s.has("phase"):      # drop the boss to the edge of a phase shortly after the fight opens
		for k in int(s.phase): later((13.5 + k * 7.0) if map_i < 3 else (16.0 + k * 9.0), func() -> void: if boss and boss.e: boss.e.immune = 0.0; enemies.hit(boss.e, boss.e.hp - boss.e.maxhp * (float(boss.d.phases[boss.phase]) - 0.01), Vector3.ZERO, 0.0))
	if s.has("at"): var q := String(s.at).split(","); player.pos = ground_at(Vector3(float(q[0]), 0, float(q[1])))
	if s.has("calm"): director.on = false
	if s.has("tide"): later(float(s.tide), func() -> void: world.call_tide())
	if s.has("yaw"): rig.yaw = float(s.yaw)
	if s.has("bosshp"): DB.bosses[map.boss].hp = float(s.bosshp); if sleeper: sleeper.d.hp = float(s.bosshp)
	weapons.check_synergies()

## Playtests can start map two from a build a real run carried out of map one.
func _save_build(to := "") -> void:
	var f := FileAccess.open(Probe.out + (to if to else "/build.json" if map_i == 0 else "/build%d.json" % map_i), FileAccess.WRITE); f.store_string(JSON.stringify(pack()))
func _load_build(path: String) -> void:
	unpack(JSON.parse_string(FileAccess.get_file_as_string(path)))

## What a hero does by touching the ground: everyone shoves the small ones away, the Lamplighter sets light to them.
func on_land() -> void:
	var fire: bool = hero.trait.id == "embers"; var r := 3.4 * sqrt(st.area) if fire else 1.7
	if fire: fx.play("ex_fire", player.pos + Vector3.UP * 0.3, r * 0.42, "fire"); fx.decal(player.pos, Vector2.ONE * r * 2.2, 0, 0, "fire", 0.45, 1.3); Sfx.play("fire_boom", 1.25, -5); world.burn(player.pos, r)
	for e in enemies.around(player.pos, r):
		var v := e.pos - player.pos; v.y = 0; v = v.normalized() if v.length_squared() > 0.01 else Vector3.BACK
		if fire: e.burn_t = 3.0; e.burn_d = maxf(e.burn_d, 6.0 * st.might * st.burnp); weapons.strike(e, 26.0 * st.might + e.maxhp * (0.0 if e.boss else 0.02 if e.elite or e.heavy else 0.13), "fire", null, v, 7.0, e.pos + Vector3.UP)
		else: e.kbx += v.x * 7.0 * e.kbr; e.kbz += v.z * 7.0 * e.kbr

func _bot(dt: float) -> Vector2:
	var f := Vector3.ZERO; var pp := player.pos
	if Probe.sets.has("lazy"):      # a careless player: wanders in a circle, never reads a telegraph
		bot_ang += dt * 0.5; f = (Vector3(cos(bot_ang), 0, sin(bot_ang)) * 13.0 - pp).limit_length(1.0).rotated(Vector3.UP, -rig.yaw); return Vector2(f.x, f.z)
	for e in enemies.around(pp, 7.5): var v := pp - e.pos; v.y = 0; var l := maxf(v.length() - e.r, 0.3); f += v.normalized() / (l * l) * (3.0 if e.heavy else 1.0)
	for p in shots.list:
		if p.hostile: var v := pp - p.pos; v.y = 0; var l := v.length(); if l < 5.0 and p.vel.dot(v) > 0: var side := Vector3(-p.vel.z, 0, p.vel.x).normalized(); f += side * signf(side.dot(v) + 0.001) * 3.0 / maxf(l, 0.5)
	var best := 1e9; var g := Vector3.ZERO
	for q in pickups.list: var d := q.p.distance_squared_to(pp); if d < best and d > 4.0: best = d; g = q.p - pp
	if best < 400.0: f += g.normalized() * 0.45
	var risk := false      # read the ground like a person would: marked circles and thorns are places to leave
	for q in fx.danger: var v: Vector3 = pp - q.p; v.y = 0; var l := v.length(); if l < q.r + 1.0: f += v.normalized() * 2.4; risk = risk or (l < q.r and q.t - fx.now < 0.35)
	fx.danger = fx.danger.filter(func(q: Dictionary) -> bool: return q.t > fx.now)
	if world is CursedForest: for b in world.briars: var v: Vector3 = pp - b.p; v.y = 0; var l := v.length(); if b.t < b.life and l < b.r + 1.2: f += v.normalized() * 1.6
	f += world.shun(pp)
	if risk and player.dodge_cd <= 0.0: dodge_req = true
	bot_ang += dt * 0.25; var o := Vector3(ground.centre.x, 0, ground.centre.y); var c := Vector3(cos(bot_ang), 0, sin(bot_ang)) * 20.0; if boss: c = boss.pos + Vector3(cos(bot_ang * 2.2), 0, sin(bot_ang * 2.2)) * float(boss.d.get("bot", 7.5))
	f += (c - pp).limit_length(1.0) * 0.28; var r := (pp - o).length(); var lim := minf(46.0, ground.bound - 2.0); if r > lim: f -= (pp - o).normalized() * (r - lim) * 0.6
	if player.dodge_cd <= 0.0 and (f.length() > 2.2 or (boss and boss.state == "act" and boss.t > 0.75 and boss.pos.distance_to(pp) < 7.0 and map_i == 0)): dodge_req = true
	elif player.air <= 0.0 and player.dodge_cd > 0.3 and f.length() > 2.0 or player.air > 0.0 and player.vy < 1.0 and player.jumps > 0 and f.length() > 2.0: jump_req = true
	f = f.rotated(Vector3.UP, -rig.yaw); return Vector2(f.x, f.z).limit_length(1.0)

func _report(dt: float) -> void:
	bot_log += dt; if bot_log < float(Probe.sets.get("every", 15.0)): return
	bot_log = 0.0; var ws := PackedStringArray()
	for w in weapons.owned: ws.append("%s%d:%dk" % [w.id, w.level, w.total / 1000.0])
	print("LOG n=%.0f real=%.0f " % [now, Probe.t] + "t=%.0f hp=%.0f/%.0f lv=%d alive=%d kills=%d press=%.2f shots=%d fps=%d fx=%.0f ms(e%.1f w%.1f f%.1f) hurt=%.0f | %s%s" % [st.time, player.hp, st.maxhp, st.level, enemies.alive, st.kills, director.pressure, shots.list.size(), Engine.get_frames_per_second(), fx.crowd, prof.get("e", 0), prof.get("w", 0), prof.get("f", 0), hurt_log, " ".join(ws), (" BOSS %.0f%% ph%d %s" % [boss.e.hp / boss.e.maxhp * 100.0, boss.phase, boss.state]) if boss and boss.e else ""]); hurt_log = 0.0
