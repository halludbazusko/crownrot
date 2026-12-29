extends Node3D
## Development tool: renders bestiary portraits from the live models. Run scenes/portraits.tscn once after changing a creature.
func _ready() -> void:
	RenderingServer.global_shader_parameter_set("px_size", 1.0)
	for s: Array in [["s", 34], ["l", 96]]:
		var L := {}
		for k in DB.enemies: L[k] = ["res://assets/enemies/%s.glb" % DB.enemies[k].model, "move", float(DB.enemies[k].h)]
		for k in DB.bosses: L[k] = [DB.bosses[k].model, "idle", {"hollow_king": 5.0, "mother_of_thorns": 9.6}.get(k, 15.0)]
		L["lamprey"][1] = "attack"      # it is under the ash the rest of the time
		for k: String in L:
			var v := SubViewport.new(); v.size = Vector2i(s[1], s[1]); v.transparent_bg = true; v.own_world_3d = true; v.render_target_update_mode = SubViewport.UPDATE_ALWAYS; v.msaa_3d = Viewport.MSAA_4X; add_child(v); var h: float = L[k][2]
			var m: Node3D = (load(L[k][0]) as PackedScene).instantiate(); v.add_child(m); m.rotation.y = -0.45; (Assets.find(m, "MeshInstance3D") as MeshInstance3D).material_override = Assets.bind(Assets.shader_mat("res://shaders/characters/actor.gdshader", {"rim": 1.2, "glow": 2.5, "rim_col": Color("#8fb4ee")})); var ap := Assets.find(m, "AnimationPlayer") as AnimationPlayer; ap.play(L[k][1]); ap.seek(1.6 if L[k][1] == "attack" else 0.2, true); ap.pause()
			var a := DirectionalLight3D.new(); a.rotation_degrees = Vector3(-35, -30, 0); a.light_energy = 2.6; a.light_color = Color("#ffe0b8"); v.add_child(a); var b := DirectionalLight3D.new(); b.rotation_degrees = Vector3(-10, 130, 0); b.light_energy = 1.6; b.light_color = Color("#7fa8ff"); v.add_child(b)
			var c := Camera3D.new(); c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = h * 3.0; v.add_child(c); c.look_at_from_position(Vector3(0, h * 0.52 + 1.6, 30), Vector3(0, h * 0.52, 0)); c.make_current()
			for i in 4: await get_tree().process_frame
			await RenderingServer.frame_post_draw; var u := v.get_texture().get_image().get_used_rect(); var px := c.size / float(s[1]); var mid: Vector2 = Vector2(u.get_center()) - Vector2.ONE * s[1] * 0.5      # measure once, then frame it
			c.position += c.basis.x * mid.x * px - c.basis.y * mid.y * px; c.size = maxf(u.size.x, u.size.y) * px * 1.06
			for i in 3: await get_tree().process_frame
			await RenderingServer.frame_post_draw; v.get_texture().get_image().save_png("res://assets/ui/portraits/%s_%s.png" % [k, s[0]]); v.queue_free()
	print("portraits written"); get_tree().quit()
