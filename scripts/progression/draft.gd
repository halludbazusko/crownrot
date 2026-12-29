class_name Draft
## Builds the three-card choice: pools, weights, rarity rolls, duplicate handling and guaranteed evolutions.
const MODS := {"dmg": [0.17, "+%d%% damage"], "area": [0.12, "+%d%% area"], "cd": [0.08, "%d%% faster"], "crit": [0.05, "+%d%% critical chance"], "dur": [0.15, "+%d%% duration"], "speed": [0.13, "+%d%% speed"], "burn": [0.30, "+%d%% burning"], "chill": [0.20, "+%d%% chill"], "brand": [0.28, "+%d%% brand"], "count": [1, "+%d projectile"], "pierce": [1, "+%d pierce"], "jumps": [1, "+%d leap"]}

## Once a build is complete the hero swears vows: small, plain, and without end, so that no level is ever empty.
const VOWS := [["war_drum", "might", 0.05, "Vow of Wrath", "+%d%% damage", 100, "You said you would finish this."], ["quickening", "haste", 0.025, "Vow of Haste", "+%.1f%% attack speed", 100, "There is less time than there was."],
	["heartwood", "hp", 14.0, "Vow of Flesh", "+%d health", 1, "It has carried you this far."], ["plate", "armor", 1.0, "Vow of Iron", "+%d armour", 1, "Nothing gets in that you did not invite."],
	["censer", "regen", 0.35, "Vow of Breath", "+%.2f health per second", 1, "In. Out. Again."], ["headsman", "critd", 0.10, "Vow of Ruin", "+%d%% critical damage", 100, "Once is enough, if it is done properly."]]

static func roll_rarity(fortune: float, floor_ := 0) -> int:
	var R: Array = DB.tuning.rarities; var t := 0.0; var w: Array[float] = []
	for i in R.size(): var x: float = R[i].weight * pow(1.0 + fortune, i * float(DB.tuning.fortune_shift)) if i >= floor_ else 0.0; w.append(x); t += x
	var q := randf() * t
	for i in w.size():
		q -= w[i]
		if q <= 0.0: return i
	return 0

## floor_ > 0 is a bequest: every card is at least that rare.
static func build(game: Node, floor_ := 0) -> Array[Dictionary]:
	var st: RunStats = game.st; var ws: Weapons = game.weapons; var T: Dictionary = DB.tuning; var pool: Array[Dictionary] = []; var out: Array[Dictionary] = []; var map_luck: float = st.fortune + (minf(st.time / 600.0, 1.0) + game.map_i) * 0.5
	for w in ws.owned:
		var evo: String = w.d.get("evo", "")
		if evo != "" and w.level >= T.evolve_level and st.relics.has(w.d.partner): out.append({"type": "evolve", "id": evo, "from": w.id, "rarity": 5})
		if w.level < T.weapon_max: pool.append({"type": "weapon_up", "id": w.id, "w": 1.35})
	var early: bool = ws.owned.size() < 3
	if ws.owned.size() < T.weapon_slots:
		for id in DB.weapons:
			if not DB.weapons[id].has("from") and ws.get_w(id) == null: pool.append({"type": "weapon", "id": id, "w": 0.62 if early else 0.34})
	for id in DB.relics:
		if st.relics.has(id):
			if st.relics[id].n < T.relic_max: pool.append({"type": "relic", "id": id, "w": 0.95})
		elif st.relics.size() < T.relic_slots:
			var wanted := false; for w in ws.owned: wanted = wanted or w.d.get("partner", "") == id
			pool.append({"type": "relic", "id": id, "w": 0.75 if wanted else 0.36})
	for id in DB.boons:
		if not st.boons.has(id): var r: Dictionary = T.rarities[int(DB.boons[id].rarity)]; pool.append({"type": "boon", "id": id, "w": float(r.weight) / 60.0 * (1.0 + map_luck)})
	if floor_ > 0: pool = pool.filter(func(c: Dictionary) -> bool: return c.type in ["weapon_up", "relic"] or (c.type == "boon" and int(DB.boons[c.id].rarity) >= floor_)); for c in pool: if c.type == "boon": c.w = 0.8
	if out.size() > 3: out.resize(3)
	if st.level in [2, 4] and ws.owned.size() < T.weapon_slots: _take(pool.filter(func(c: Dictionary) -> bool: return c.type == "weapon"), pool, out)
	while out.size() < 3 and not pool.is_empty(): _take(pool, pool, out)
	if out.size() < 3:
		if game.player.hp < st.maxhp * 0.6: out.append({"type": "rest", "id": "rest", "rarity": 0})
		var vows := VOWS.duplicate(); vows.shuffle()
		while out.size() < 3: var v: Array = vows.pop_back(); out.append({"type": "vow", "id": v[0], "vow": v})
	for c in out: _dress(c, game, map_luck, floor_)
	out.shuffle(); return out

static func _take(from: Array, pool: Array[Dictionary], out: Array[Dictionary]) -> void:
	var t := 0.0; for c in from: t += c.w
	var q := randf() * t
	for c in from:
		q -= c.w
		if q <= 0.0: out.append(c.duplicate()); pool.erase(c); return

static func _dress(c: Dictionary, game: Node, luck: float, fl := 0) -> void:
	var R: Array = DB.tuning.rarities
	match c.type:
		"weapon":
			var d: Dictionary = DB.weapons[c.id]; c.rarity = 1; c.name = d.name; c.kind = "New %s weapon" % d.school; c.desc = d.desc; c.elem = d.elem; c.lines = ["%d damage every %.1fs" % [d.dmg * game.st.might, d.cd / game.st.haste]]
			if d.has("evo"): c.hint = "Evolves with %s" % DB.relics[d.partner].name
		"weapon_up":
			var w: Weapons.W = game.weapons.get_w(c.id); c.rarity = roll_rarity(luck, fl); c.name = w.d.name; c.kind = "Weapon level %d" % (w.level + 1); c.elem = w.d.elem; c.lines = []; c.mods = []; var keys: Array = w.d.mods.duplicate(); keys.shuffle(); var n: int = 1 + int(c.rarity >= 2) + int(c.rarity >= 4)
			for k: String in keys:
				if c.mods.size() >= n: break
				if k in ["count", "jumps", "pierce"]:
					if k == "count" and c.rarity < 1 and randf() < 0.6: continue
					var a := 1 + int(c.rarity >= 4); c.mods.append([k, a]); c.lines.append(MODS[k][1] % a + ("s" if a > 1 and k != "pierce" else ""))
				else: var a: float = MODS[k][0] * R[c.rarity].mult; c.mods.append([k, a]); c.lines.append(MODS[k][1] % roundi(a * 100))
			if c.mods.is_empty(): var a: float = MODS.dmg[0] * R[c.rarity].mult; c.mods.append(["dmg", a]); c.lines.append(MODS.dmg[1] % roundi(a * 100))
			c.desc = w.d.desc
			if w.d.has("evo"): c.hint = ("Ready to evolve at level %d" % DB.tuning.evolve_level) if game.st.relics.has(w.d.partner) else "Evolves with %s" % DB.relics[w.d.partner].name
		"relic":
			var d: Dictionary = DB.relics[c.id]; c.rarity = roll_rarity(luck, fl); c.v = d.base * R[c.rarity].mult; var lv: int = game.st.relics[c.id].n + 1 if game.st.relics.has(c.id) else 1; c.name = d.name; c.kind = "Relic" if lv == 1 else "Relic level %d" % lv; c.desc = d.desc; c.elem = "holy"; c.lines = [relic_text(d, c.v)]
			for w in game.weapons.owned: if w.d.get("partner", "") == c.id: c.hint = "Evolves %s" % w.d.name
		"boon": var d: Dictionary = DB.boons[c.id]; c.rarity = int(d.rarity); c.name = d.name; c.kind = "Boon"; c.desc = d.desc; c.elem = d.elem; c.lines = []
		"evolve": var d: Dictionary = DB.weapons[c.id]; c.name = d.name; c.kind = "Evolution of %s" % DB.weapons[c.from].name; c.desc = d.desc; c.elem = d.elem; c.lines = ["The weapon is transformed"]
		"vow":
			var v: Array = c.vow; c.rarity = roll_rarity(luck, fl); c.v = float(v[2]) * R[c.rarity].mult; var n: int = int(game.st.vows[v[1]].n) if game.st.vows.has(v[1]) else 0; c.name = v[3]; c.kind = "Vow" if n == 0 else "Vow, sworn %d times" % n if n > 1 else "Vow, sworn once"; c.desc = v[6]; c.elem = "holy"
			var x: float = c.v * v[5]; if v[1] == "armor" or v[1] == "hp": x = roundf(x); c.v = x
			c.lines = [String(v[4]) % x]
		"rest": c.name = "A Moment's Rest"; c.kind = "Respite"; c.desc = "The fire is low, but it is yours."; c.elem = "fire"; c.lines = ["Restore 40% health"]

static func apply(c: Dictionary, game: Node) -> void:
	var st: RunStats = game.st; if c.type != "vow": SaveData.discover(c.id)
	match c.type:
		"weapon": game.weapons.give(c.id)
		"weapon_up": game.weapons.upgrade(c.id, c.mods)
		"relic":
			if not st.relics.has(c.id): st.relics[c.id] = {"n": 0, "v": 0.0}
			st.relics[c.id].n += 1; st.relics[c.id].v += c.v; var before := st.maxhp; st.fold(); game.player.hp += maxf(0.0, st.maxhp - before)
		"vow":
			var k: String = c.vow[1]
			if not st.vows.has(k): st.vows[k] = {"n": 0, "v": 0.0}
			st.vows[k].n += 1; st.vows[k].v += c.v; var before := st.maxhp; st.fold(); game.player.hp += maxf(0.0, st.maxhp - before)
		"boon": st.boons[c.id] = true; st.fold(); game.player.hp = minf(game.player.hp, st.maxhp); game.weapons.on_boon(c.id)
		"evolve": game.weapons.evolve(c.from, c.id)
		"rest": game.player.heal(st.maxhp * 0.4)
	game.weapons.check_synergies()

## A fractional projectile is a chance, rolled every time a weapon fires, and the card has to say so.
static func relic_text(d: Dictionary, v: float) -> String:
	if not d.get("frac", false): return d.fmt % roundi(v * float(d.get("pct", 1)))
	if d.stat != "count": return d.fmt % String.num(v, 1 if v >= 1.0 else 2)
	var w := int(v); var f := roundi((v - w) * 100.0)
	if w == 0: return "%d%% chance of an extra projectile" % f
	return "+%d projectile%s, %d%% chance of another" % [w, "" if w == 1 else "s", f]
