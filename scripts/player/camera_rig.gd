class_name CameraRig extends Node3D
## Third-person orbit camera with soft follow, look-ahead, wall-free height clamp and trauma-based shake.
var cam: Camera3D; var yaw := 0.0; var pitch := deg_to_rad(-40.0); var dist := 12.5; var want := 12.5; var far := 19.0; var trauma := 0.0; var focus := Vector3.ZERO; var ahead := Vector3.ZERO
var ground: Ground; var cine := {}; var cine_w := 0.0; var kick := Vector3.ZERO; var pixel_mat: ShaderMaterial

func _ready() -> void:
	cam = Camera3D.new(); cam.fov = 52.0; cam.near = 0.15; cam.far = 420.0; add_child(cam); cam.make_current()
	var q := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2.ONE; q.mesh = m
	pixel_mat = ShaderMaterial.new(); pixel_mat.shader = load("res://shaders/post_processing/pixel_world.gdshader"); pixel_mat.render_priority = -128; q.material_override = pixel_mat
	q.extra_cull_margin = 16384.0; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.position.z = -1.0; cam.add_child(q)
	_apply(); Settings.changed.connect(_apply)

func _apply() -> void:
	pixel_mat.set_shader_parameter("dither", Settings.g("dither")); pixel_mat.set_shader_parameter("outline", Settings.g("outline"))

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var s: float = 0.0026 * Settings.g("sensitivity"); yaw -= e.relative.x * s; pitch -= e.relative.y * s * (-1.0 if Settings.g("invert_y") else 1.0)
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: want -= 1.0
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: want += 1.0
	pitch = clampf(pitch, deg_to_rad(-68), deg_to_rad(-18)); want = clampf(want, 9.0, far)

func shake(a: float) -> void: trauma = minf(1.0, trauma + a * float(Settings.g("shake")))
func punch(dir: Vector3, a: float) -> void: kick += dir * a * float(Settings.g("shake"))

## Cinematic hold: look at `target` from `offset` for `secs`, blending in and out.
func cinema(target: Vector3, offset: Vector3, secs: float, drift := Vector3.ZERO) -> void: cine = {"t": target, "o": offset, "left": secs, "d": drift, "e": 0.0}

func follow(p: Vector3, vel: Vector3, dt: float) -> void:
	var l := Vector2(Input.get_axis("look_left", "look_right"), Input.get_axis("look_up", "look_down")); yaw -= l.x * dt * 2.8; pitch = clampf(pitch - l.y * dt * 1.8, deg_to_rad(-68), deg_to_rad(-18))
	ahead = ahead.lerp(vel * 0.16, 1.0 - exp(-dt * 3.0)); focus = focus.lerp(p + Vector3.UP * 1.3 + ahead, 1.0 - exp(-dt * 11.0)); dist = lerpf(dist, want, 1.0 - exp(-dt * 6.0))
	var b := Basis.from_euler(Vector3(pitch, yaw, 0)); var pos := focus + b.z * dist
	if ground: pos.y = maxf(pos.y, ground.height(pos.x, pos.z) + 1.2)
	var xf := Transform3D(b, pos)
	if not cine.is_empty():
		cine.left -= dt; cine.e += dt; cine_w = move_toward(cine_w, 1.0 if cine.left > 0.9 else 0.0, dt / 0.9)
		var cp: Vector3 = cine.t + cine.o + cine.d * cine.e; xf = xf.interpolate_with(Transform3D(Basis.looking_at(cine.t - cp), cp), smoothstep(0.0, 1.0, cine_w))
		if cine.left <= 0.0: cine = {}; cine_w = 0.0
	trauma = maxf(0.0, trauma - dt * 1.5); kick = kick.lerp(Vector3.ZERO, 1.0 - exp(-dt * 14.0)); var s := trauma * trauma; var t := Time.get_ticks_msec() * 0.001
	xf.origin += (xf.basis.x * sin(t * 47.0) + xf.basis.y * sin(t * 39.0 + 2.0)) * s * 0.55 + kick; xf.basis = xf.basis * Basis(Vector3.FORWARD, sin(t * 43.0) * s * 0.035)
	cam.global_transform = xf
