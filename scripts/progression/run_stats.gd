class_name RunStats
## Everything the hero has picked up this run, folded into final multipliers.
var base: Dictionary; var relics := {}; var vows := {}; var boons := {}; var syn := {}; var level := 1; var xp := 0.0; var kills := 0; var damage := 0.0; var time := 0.0; var won := false; var bells := 0; var past := 0.0; var best_hit := 0.0
var might := 1.0; var haste := 1.0; var area := 1.0; var count := 0.0; var speed := 1.0; var crit := 0.0; var critd := 1.8; var duration := 1.0; var burnp := 1.0; var maxhp := 100.0; var armor := 0.0; var move := 7.0; var regen := 0.0; var magnet := 3.0; var dodge := 1.5; var fortune := 0.0

func setup(c: Dictionary) -> void: base = c.stats; fold()
func amount(id: String) -> float: return float(relics[id].v) if relics.has(id) else 0.0
func _s(stat: String) -> float:
	var t := 0.0
	for id in relics:
		if DB.relics[id].stat == stat: t += float(relics[id].v)
	if vows.has(stat): t += float(vows[stat].v)
	return t
func fold() -> void:
	might = 1.0 + _s("might") + (0.65 if boons.has("glass_crown") else 0.0) + (level - 1) * 0.012; haste = 1.0 + _s("haste"); area = 1.0 + _s("area"); count = _s("count"); speed = 1.0 + _s("speed"); crit = base.crit + _s("crit"); critd = base.critd + _s("critd"); duration = 1.0 + _s("duration"); burnp = 1.0 + _s("burnp")
	maxhp = (base.hp + _s("hp") + (level - 1) * 2.0) * (0.7 if boons.has("glass_crown") else 1.0); armor = base.armor + _s("armor"); move = base.move * (1.0 + _s("move")); regen = base.regen + _s("regen"); magnet = base.magnet * (1.0 + _s("magnet")); dodge = base.dodge * maxf(0.35, 1.0 - _s("dodge")); fortune = _s("fortune")
func need() -> float: var c: Dictionary = DB.tuning.xp_curve; return c.base + c.linear * level + c.power * pow(level, c.exp)
