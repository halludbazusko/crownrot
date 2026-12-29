class_name Ground
## Height field and obstacle field. All movement in the game resolves against this instead of a physics engine.
const CELL := 4.0; const HALF := 96.0; const HN := 193
var h := PackedFloat32Array(); var grid := {}; var obs: Array[Dictionary] = []; var bound := 62.0; var centre := Vector2.ZERO

func height(x: float, z: float) -> float:
	var fx := clampf(x + HALF, 0.0, HN - 1.001); var fz := clampf(z + HALF, 0.0, HN - 1.001)
	var i := int(fx); var j := int(fz); var u := fx - i; var v := fz - j; var k := j * HN + i
	return lerpf(lerpf(h[k], h[k + 1], u), lerpf(h[k + HN], h[k + HN + 1], u), v)

func circle(x: float, z: float, r: float) -> void: _put({"c": Vector2(x, z), "r": r}, r, r)

## yaw follows Node3D.rotation.y
func box(x: float, z: float, hx: float, hz: float, yaw: float) -> void:
	var e := Vector2(hx, hz).length(); _put({"c": Vector2(x, z), "e": Vector2(hx, hz), "ax": Vector2(cos(yaw), -sin(yaw)), "az": Vector2(sin(yaw), cos(yaw))}, e, e)

func _put(o: Dictionary, ex: float, ez: float) -> void:
	var id := obs.size(); obs.append(o); var c: Vector2 = o.c
	for i in range(floori((c.x - ex - 2.0) / CELL), floori((c.x + ex + 2.0) / CELL) + 1):
		for j in range(floori((c.y - ez - 2.0) / CELL), floori((c.y + ez + 2.0) / CELL) + 1):
			var k := (i + 64) * 128 + j + 64
			if not grid.has(k): grid[k] = PackedInt32Array()
			var a: PackedInt32Array = grid[k]; a.append(id); grid[k] = a

## Push a disc out of every obstacle and back inside the arena.
func resolve(p: Vector2, r: float) -> Vector2:
	var k := (floori(p.x / CELL) + 64) * 128 + floori(p.y / CELL) + 64
	if grid.has(k):
		for id: int in grid[k]:
			var o := obs[id]; var d: Vector2 = p - o.c
			if o.has("r"):
				var m: float = o.r + r; var l2 := d.length_squared()
				if l2 < m * m: var l := sqrt(l2); p = o.c + (d / l if l > 0.001 else Vector2.RIGHT) * m
			else:
				var lx := d.dot(o.ax); var lz := d.dot(o.az); var ex: float = o.e.x + r; var ez: float = o.e.y + r
				if absf(lx) < ex and absf(lz) < ez:
					if ex - absf(lx) < ez - absf(lz): lx = ex * signf(lx)
					else: lz = ez * signf(lz)
					p = o.c + o.ax * lx + o.az * lz
	var c := p - centre; var q := c.length()
	if q > bound: p = centre + c * (bound / q)
	return p

func blocked(p: Vector2, r := 0.1) -> bool:
	var k := (floori(p.x / CELL) + 64) * 128 + floori(p.y / CELL) + 64
	if not grid.has(k): return false
	for id: int in grid[k]:
		var o := obs[id]; var d: Vector2 = p - o.c
		if o.has("r"):
			if d.length_squared() < (o.r + r) * (o.r + r): return true
		elif absf(d.dot(o.ax)) < o.e.x + r and absf(d.dot(o.az)) < o.e.y + r: return true
	return false
