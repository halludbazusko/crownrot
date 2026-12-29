class_name FxLayer extends MultiMeshInstance3D
## A ring buffer of effect instances. Spawning writes one slot; nothing is created or freed during play.
var cap := 0; var head := 0; var serial := 0

static func make(mesh_: Mesh, mat: Material, cap_: int, prio := 0) -> FxLayer:
	var l := FxLayer.new(); l.cap = cap_; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = mesh_; mm.instance_count = cap_
	for i in cap_: mm.set_instance_transform(i, Transform3D(Basis(), Vector3(0, -500, 0))); mm.set_instance_custom_data(i, Color(-99, 0.01, 0, 0)); mm.set_instance_color(i, Color(0, 0, 0, 0))
	l.multimesh = mm; mat.render_priority = prio; l.material_override = mat; l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; l.custom_aabb = AABB(Vector3(-200, -60, -200), Vector3(400, 160, 400)); return l

func put(xf: Transform3D, col: Color, cus: Color) -> int:
	var i := head; head = (head + 1) % cap; multimesh.set_instance_transform(i, xf); multimesh.set_instance_color(i, col); multimesh.set_instance_custom_data(i, cus); return i

static func quads(n: int) -> ArrayMesh:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var id := PackedVector2Array(); var ix := PackedInt32Array()
	for i in n:
		var b := i * 4
		for c in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]: v.append(Vector3(c.x - 0.5, c.y - 0.5, 0)); uv.append(c); id.append(Vector2(float(i) / n, 0))
		ix.append_array([b, b + 1, b + 2, b, b + 2, b + 3])
	return arr(v, uv, id, ix)

static func arr(v: PackedVector3Array, uv: PackedVector2Array, uv2: PackedVector2Array, ix: PackedInt32Array) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2; a[Mesh.ARRAY_INDEX] = ix; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

## grid strip: nu columns along UV.x, nv rows along UV.y
static func grid(nu: int, nv: int) -> ArrayMesh:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var u2 := PackedVector2Array(); var ix := PackedInt32Array()
	for j in nv + 1:
		for i in nu + 1: v.append(Vector3(float(i) / nu - 0.5, 0, float(j) / nv - 0.5)); uv.append(Vector2(float(i) / nu, float(j) / nv)); u2.append(Vector2.ZERO)
	for j in nv:
		for i in nu: var a := j * (nu + 1) + i; ix.append_array([a, a + 1, a + nu + 2, a, a + nu + 2, a + nu + 1])
	return arr(v, uv, u2, ix)

static func bolt() -> ArrayMesh:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var u2 := PackedVector2Array(); var ix := PackedInt32Array()
	for b in 5:
		var n := 22 if b == 0 else 8; var o := v.size()
		for i in n + 1:
			for s in 2: v.append(Vector3(s, i, 0)); uv.append(Vector2(0, s)); u2.append(Vector2(b, float(i) / n))
			if i < n: var k := o + i * 2; ix.append_array([k, k + 1, k + 3, k, k + 3, k + 2])
	return arr(v, uv, u2, ix)

static func crystal(sides: int, len_f: float, len_b: float, cluster := false) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(-1)
	var parts := [[Vector3.ZERO, Basis(), 1.0]] if not cluster else [[Vector3.ZERO, Basis(), 1.0], [Vector3(0.28, 0, 0.1), Basis(Vector3(0.3, 0, -1).normalized(), 0.42), 0.62], [Vector3(-0.22, 0, 0.16), Basis(Vector3(0.4, 0, 1).normalized(), 0.38), 0.52], [Vector3(0.02, 0, -0.28), Basis(Vector3(-1, 0, 0), 0.45), 0.45]]
	for p in parts:
		var s: float = p[2]; var ring: Array[Vector3] = []; var low: Array[Vector3] = []
		for i in sides: var a := TAU * i / sides; var rr := 0.17 + 0.05 * (i % 2); ring.append(Vector3(cos(a) * rr, len_f * 0.62, sin(a) * rr) * s); low.append(Vector3(cos(a) * rr * 0.9, -len_b, sin(a) * rr * 0.9) * s)
		for i in sides:
			var j := (i + 1) % sides; var top := Vector3(0.03, len_f, 0.02) * s
			for q in [ring[i], top, ring[j], low[i], ring[i], ring[j], low[i], ring[j], low[j]]: st.add_vertex(p[0] + p[1] * q)
	st.generate_normals(); return st.commit()

static func sword() -> ArrayMesh:   # points along +Z
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(-1)
	var sec := func(z: float, w: float, t: float) -> Array: return [Vector3(w, 0, z), Vector3(0, t, z), Vector3(-w, 0, z), Vector3(0, -t, z)]
	var S := [sec.call(-0.55, 0.03, 0.03), sec.call(-0.18, 0.03, 0.03), sec.call(-0.17, 0.26, 0.05), sec.call(-0.09, 0.22, 0.05), sec.call(-0.08, 0.085, 0.03), sec.call(0.85, 0.075, 0.025), sec.call(1.15, 0.004, 0.004)]
	for i in S.size() - 1:
		for k in 4: var j := (k + 1) % 4; for q in [S[i][k], S[i + 1][k], S[i + 1][j], S[i][k], S[i + 1][j], S[i][j]]: st.add_vertex(q)
	st.generate_normals(); return st.commit()

static func crescent() -> ArrayMesh:   # travels along +Z, UV.y = leading edge
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var u2 := PackedVector2Array(); var ix := PackedInt32Array(); var N := 22
	for i in N + 1:
		var u := float(i) / N; var a := (u - 0.5) * 2.5; var w := cos((u - 0.5) * PI)
		for k in 3: var r := 1.0 - (1.0 - k * 0.5) * 0.52 * w; v.append(Vector3(sin(a) * r, (1 - absi(k - 1)) * 0.06, cos(a) * r - 0.75)); uv.append(Vector2(u, k * 0.5)); u2.append(Vector2.ZERO)
	for i in N:
		for k in 2: var o := i * 3 + k; ix.append_array([o, o + 1, o + 4, o, o + 4, o + 3])
	var st := SurfaceTool.new(); st.create_from(arr(v, uv, u2, ix), 0); st.generate_normals(); return st.commit()
