extends Node
## Loads every data table once. Tables are plain JSON so that balance changes need no code.
var weapons: Dictionary; var relics: Dictionary; var boons: Dictionary; var synergies: Array; var enemies: Dictionary
var maps: Array; var bosses: Dictionary; var characters: Dictionary; var tuning: Dictionary

func _ready() -> void:
	weapons = _load("weapons"); relics = _load("relics"); boons = _load("boons"); synergies = _load("synergies"); enemies = _load("enemies")
	maps = _load("maps"); bosses = _load("bosses"); characters = _load("characters"); tuning = _load("tuning")

func _load(n: String) -> Variant:
	var s := FileAccess.get_file_as_string("res://data/%s.json" % n)
	var j := JSON.new()
	if j.parse(s) != OK: push_error("data/%s.json line %d: %s" % [n, j.get_error_line(), j.get_error_message()]); return {}
	return j.data
