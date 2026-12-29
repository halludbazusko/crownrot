class_name Assets
## Shared materials and mesh extraction. Every painted model uses the same detail texture arrays.
const DETAIL := ["d_cloth", "d_metal", "d_bone", "d_bone", "d_wood", "d_stone"]
static var _tex: Texture2DArray; static var _nrm: Texture2DArray; static var _mats := {}

static func _arr(suffix: String) -> Texture2DArray:
	var im: Array[Image] = []
	for d in DETAIL:
		var i: Image = (load("res://assets/textures/%s%s.png" % [d, suffix]) as Texture2D).get_image(); i.decompress(); i.convert(Image.FORMAT_RGB8); i.generate_mipmaps(suffix == "_n"); im.append(i)
	var a := Texture2DArray.new(); a.create_from_images(im); return a

static func bind(m: ShaderMaterial) -> ShaderMaterial:
	if _tex == null: _tex = _arr(""); _nrm = _arr("_n")
	m.set_shader_parameter("detail_tex", _tex); m.set_shader_parameter("detail_nrm", _nrm); return m

static func shader_mat(path: String, params := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load(path)
	for k in params: m.set_shader_parameter(k, params[k])
	return m

static func prop(wind := 0.0) -> ShaderMaterial:
	if not _mats.has(wind): _mats[wind] = bind(shader_mat("res://shaders/environment/prop.gdshader", {"wind": wind}))
	return _mats[wind]

static func find(n: Node, type: String) -> Node:
	if n.is_class(type): return n
	for c in n.get_children():
		var r := find(c, type)
		if r: return r
	return null

static func mesh_of(path: String) -> Mesh:
	var s: Node = (load(path) as PackedScene).instantiate(); var mi := find(s, "MeshInstance3D") as MeshInstance3D; var m := mi.mesh; s.free(); return m
