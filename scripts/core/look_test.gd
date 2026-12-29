extends Node3D
## Art-direction bench: a map and the hero with no gameplay. --set=map:1 picks the map, one second per view.
var rig: CameraRig; var map: MapBase; var t := 0.0
const VIEWS := [[[Vector3(0, 0, 4), 0.0, -36.0, 13.5], [Vector3(0, 0, -30), 0.0, -20.0, 14.0], [Vector3(30, 0, -24), 0.6, -30.0, 15.0], [Vector3(33, 0, 30), -2.2, -24.0, 14.0], [Vector3(-34, 0, -18), 2.6, -30.0, 15.0], [Vector3(0, 0, 44), 3.14, -20.0, 14.0]],
	[[Vector3(0, 0, 38), 0.0, -30.0, 13.5], [Vector3(0, 0, -14), 0.0, -24.0, 16.0], [Vector3(-32, 0, 3), 0.7, -26.0, 15.0], [Vector3(33, 0, -5), -1.3, -26.0, 15.0], [Vector3(-34, 0, -29), 0.7, -28.0, 14.0], [Vector3(27, 0, 38), -0.8, -26.0, 14.0], [Vector3(4, 0, 4), 2.4, -38.0, 14.0], [Vector3(-14, 0, 14), -2.0, -38.0, 14.0]],
	[[Vector3(0, 0, 40), 0.0, -30.0, 13.5], [Vector3(0, 0, -20), 0.0, -24.0, 16.0]],
	[[Vector3(0, 0, 47), 0.0, -34.0, 13.5], [Vector3(0, 0, -20), 0.0, -22.0, 17.0], [Vector3(-32, 0, 2), 0.7, -28.0, 15.0], [Vector3(31, 0, 3), -0.9, -24.0, 15.0], [Vector3(-27, 0, 33), 0.9, -28.0, 14.0], [Vector3(26, 0, 32), -0.8, -26.0, 14.0], [Vector3(10, 0, 20), 2.4, -50.0, 14.0], [Vector3(52, 0, -20), -1.6, -26.0, 14.0]]]
func _ready() -> void:
	var i := int(Probe.sets.get("map", 0)); map = (load(DB.maps[i].script) as GDScript).new(); add_child(map); map.build(); rig = CameraRig.new(); rig.ground = map.ground; add_child(rig)
	var h: Node3D = load("res://assets/characters/oathless.glb").instantiate(); h.name = "Hero"; add_child(h); (Assets.find(h, "MeshInstance3D") as MeshInstance3D).material_override = Assets.bind(Assets.shader_mat("res://shaders/characters/actor.gdshader", {"rim_col": Color("#ffcf9a"), "rim": 0.7}))
	(Assets.find(h, "AnimationPlayer") as AnimationPlayer).play("run"); for k in map.ambient: h.add_child(Ambient.make(k))
	var c := CanvasLayer.new(); add_child(c); var r := ColorRect.new(); r.set_anchors_preset(Control.PRESET_FULL_RECT); r.material = Assets.shader_mat("res://shaders/post_processing/grade.gdshader", map.grade); c.add_child(r)
func _process(dt: float) -> void:
	t += dt; RenderingServer.global_shader_parameter_set("fx_time", t); var V: Array = VIEWS[int(Probe.sets.get("map", 0))]; var v: Array = V[mini(int(t / 1.0), V.size() - 1)]; var p: Vector3 = v[0]; p.y = map.ground.height(p.x, p.z); RenderingServer.global_shader_parameter_set("player_pos", p)
	$Hero.position = p; $Hero.rotation.y = v[1] + PI - 0.5; rig.yaw = v[1]; rig.pitch = deg_to_rad(v[2]); rig.want = v[3]; rig.dist = v[3]; rig.focus = p + Vector3.UP * 1.3; rig.follow(p, Vector3.ZERO, dt)
