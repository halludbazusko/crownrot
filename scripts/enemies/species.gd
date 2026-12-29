class_name Species
## Converts a rigged glTF into one instanced mesh plus a bone-matrix texture (30 rows per second of animation).
var mesh: ArrayMesh; var tex: ImageTexture; var clips := {}; var mat: ShaderMaterial; var mm: MultiMesh; var node: MultiMeshInstance3D; var buf := PackedFloat32Array(); var n := 0
const FPS := 30.0; const CAP := 260

static func bake(path: String, host: Node) -> Species:
	var s := Species.new(); var sc: Node3D = (load(path) as PackedScene).instantiate(); host.add_child(sc)
	var mi := Assets.find(sc, "MeshInstance3D") as MeshInstance3D; var sk := Assets.find(sc, "Skeleton3D") as Skeleton3D; var ap := Assets.find(sc, "AnimationPlayer") as AnimationPlayer; var skin := mi.skin; var nb := skin.get_bind_count()
	var bind: Array[Transform3D] = []; var bone := PackedInt32Array()
	for i in nb: bind.append(skin.get_bind_pose(i)); var b := skin.get_bind_bone(i); bone.append(b if b >= 0 else sk.find_bone(skin.get_bind_name(i)))
	var rows: Array[PackedFloat32Array] = []; ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for c in ap.get_animation_list():
		var len_ := ap.get_animation(c).length; var k := maxi(1, int(round(len_ * FPS))); s.clips[c] = Vector2i(rows.size(), k); ap.play(c)
		for f in k:
			ap.seek(f / FPS, true); var row := PackedFloat32Array(); row.resize(nb * 12)
			for i in nb:
				var m := sk.get_bone_global_pose(bone[i]) * bind[i]; var o := i * 12; var bx := m.basis
				row[o] = bx.x.x; row[o + 1] = bx.y.x; row[o + 2] = bx.z.x; row[o + 3] = m.origin.x; row[o + 4] = bx.x.y; row[o + 5] = bx.y.y; row[o + 6] = bx.z.y; row[o + 7] = m.origin.y; row[o + 8] = bx.x.z; row[o + 9] = bx.y.z; row[o + 10] = bx.z.z; row[o + 11] = m.origin.z
			rows.append(row)
	var all := PackedFloat32Array(); for r in rows: all.append_array(r)
	s.tex = ImageTexture.create_from_image(Image.create_from_data(nb * 3, rows.size(), false, Image.FORMAT_RGBAF, all.to_byte_array()))
	var a := mi.mesh.surface_get_arrays(0); var B: PackedInt32Array = a[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]; var vc: int = (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size(); var st := B.size() / vc; var cus := PackedFloat32Array(); cus.resize(vc * 4)
	for v in vc:
		var i0 := 0; var i1 := 0; var w0 := -1.0; var w1 := -1.0
		for q in st:
			var w := W[v * st + q]
			if w > w0: w1 = w0; i1 = i0; w0 = w; i0 = B[v * st + q]
			elif w > w1: w1 = w; i1 = B[v * st + q]
		var t := maxf(w0 + maxf(w1, 0.0), 0.0001); cus[v * 4] = i0; cus[v * 4 + 1] = i1; cus[v * 4 + 2] = w0 / t; cus[v * 4 + 3] = maxf(w1, 0.0) / t
	a[Mesh.ARRAY_BONES] = null; a[Mesh.ARRAY_WEIGHTS] = null; a[Mesh.ARRAY_CUSTOM0] = cus
	s.mesh = ArrayMesh.new(); s.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	s.mat = Assets.bind(Assets.shader_mat("res://shaders/characters/swarm.gdshader", {"bones": s.tex, "rim_col": Color("#7ea4dd"), "rim": 1.0, "glow": 7.0})); sc.queue_free()
	s.mm = MultiMesh.new(); s.mm.transform_format = MultiMesh.TRANSFORM_3D; s.mm.use_custom_data = true; s.mm.mesh = s.mesh; s.mm.instance_count = CAP; s.mm.visible_instance_count = 0; s.buf.resize(CAP * 16)
	s.node = MultiMeshInstance3D.new(); s.node.multimesh = s.mm; s.node.material_override = s.mat; s.node.custom_aabb = AABB(Vector3(-200, -60, -200), Vector3(400, 160, 400)); host.add_child(s.node); return s

func push(p: Vector3, yaw: float, sc: float, row: float, flash: float, st: float, dis: float, tiltx := 0.0) -> void:
	if n >= CAP: return
	var o := n * 16; n += 1; var c := cos(yaw) * sc; var s := sin(yaw) * sc
	if tiltx == 0.0: buf[o] = c; buf[o + 1] = 0; buf[o + 2] = s; buf[o + 4] = 0; buf[o + 5] = sc; buf[o + 6] = 0; buf[o + 8] = -s; buf[o + 9] = 0; buf[o + 10] = c
	else: var b := Basis.from_euler(Vector3(tiltx, yaw, 0)).scaled(Vector3.ONE * sc); buf[o] = b.x.x; buf[o + 1] = b.y.x; buf[o + 2] = b.z.x; buf[o + 4] = b.x.y; buf[o + 5] = b.y.y; buf[o + 6] = b.z.y; buf[o + 8] = b.x.z; buf[o + 9] = b.y.z; buf[o + 10] = b.z.z
	buf[o + 3] = p.x; buf[o + 7] = p.y; buf[o + 11] = p.z; buf[o + 12] = row; buf[o + 13] = flash; buf[o + 14] = st; buf[o + 15] = dis
func flush() -> void:
	mm.visible_instance_count = n
	if n > 0: mm.buffer = buf
	n = 0
