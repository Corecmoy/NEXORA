from pathlib import Path
import os

root = Path(os.environ["PROJECT_DIR"])

def replace_function(path: Path, signature: str, replacement: str, next_signature: str):
    source = path.read_text(encoding="utf-8")
    start = source.index(signature)
    end = source.index(next_signature, start)
    source = source[:start] + replacement.rstrip() + "\n\n" + source[end:]
    path.write_text(source, encoding="utf-8")

game_path = root / "scripts/game.gd"
npc = r'''func _add_day_npc(action_id: String, display_name: String, pos: Vector3, coat_color: Color, skin_color: Color, hair_color: Color) -> void:
	var body: StaticBody3D = StaticBody3D.new()
	body.set_script(InteractableScript)
	body.action_id = action_id
	body.prompt = "ПОГОВОРИТЬ: " + display_name
	body.position = pos
	body.collision_layer = 0
	body.collision_mask = 0
	body.add_to_group("interactable")
	var collider := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.34
	capsule.height = 1.88
	collider.shape = capsule
	collider.position.y = 0.94
	body.add_child(collider)

	var visual := Node3D.new()
	body.add_child(visual)
	var coat := _mat(coat_color, 0.88)
	var coat_dark := _mat(coat_color.darkened(0.28), 0.92)
	var skin := _mat(skin_color, 0.78)
	var hair := _mat(hair_color, 0.9)
	var shoe := _mat(Color("202324"), 0.72, 0.08)
	var seam := _mat(Color("aaa18e"), 0.72, 0.12)
	var eye := _mat(Color("e5dfd1"), 0.38)
	var pupil := _mat(Color("202326"), 0.28)
	var accent := _mat(Color("b28a55"), 0.4, 0.35)

	# Tailored torso: chest, waist and shoulders have separate rounded volumes.
	_npc_capsule(visual, Vector3(0, 1.23, 0), Vector3(0, 1.58, 0), 0.285, coat)
	_npc_capsule(visual, Vector3(0, 0.91, 0.015), Vector3(0, 1.20, 0.015), 0.235, coat_dark)
	_npc_capsule(visual, Vector3(-0.25, 1.53, 0), Vector3(0.25, 1.53, 0), 0.17, coat)
	_npc_capsule(visual, Vector3(0, 1.57, 0), Vector3(0, 1.68, 0), 0.12, skin)
	# Jacket lapels and front placket.
	_npc_box(visual, Vector3(0.055, 0.47, 0.035), Vector3(0, 1.35, -0.285), seam)
	for side in [-1.0, 1.0]:
		var lapel := _npc_box(visual, Vector3(0.12, 0.32, 0.045), Vector3(side * 0.105, 1.53, -0.29), coat_dark)
		lapel.rotation.z = side * -0.22
		for i in range(3):
			_npc_sphere(visual, Vector3(side * 0.16, 1.12 + float(i) * 0.13, -0.285), 0.025, accent)
	# Legs: upper/lower segments, articulated knees, trousers and polished shoes.
	for side in [-1.0, 1.0]:
		var hip := Vector3(side * 0.145, 0.88, 0)
		var knee := Vector3(side * 0.16, 0.49, -0.015)
		var ankle := Vector3(side * 0.17, 0.13, -0.015)
		_npc_segment(visual, hip, knee, 0.145, coat_dark)
		_npc_sphere(visual, knee, 0.105, coat)
		_npc_segment(visual, knee, ankle, 0.105, coat_dark)
		_npc_capsule(visual, Vector3(side * 0.17, 0.09, -0.08), Vector3(side * 0.17, 0.09, 0.12), 0.105, shoe)
	# Arms are split at the elbow; hands and fingers remain visible in first-person lighting.
	for side in [-1.0, 1.0]:
		var shoulder := Vector3(side * 0.30, 1.55, 0)
		var elbow := Vector3(side * 0.39, 1.19, -0.015)
		var wrist := Vector3(side * 0.37, 0.91, -0.06)
		_npc_sphere(visual, shoulder, 0.135, coat)
		_npc_segment(visual, shoulder, elbow, 0.105, coat)
		_npc_sphere(visual, elbow, 0.085, coat_dark)
		_npc_segment(visual, elbow, wrist, 0.078, coat)
		_npc_capsule(visual, wrist, wrist + Vector3(0, -0.13, -0.01), 0.065, skin)
		for finger in range(4):
			var fx := side * (0.325 + float(finger) * 0.028)
			_npc_segment(visual, Vector3(fx, 0.82, -0.065), Vector3(fx, 0.75, -0.075), 0.014, skin)
	# Neck, anatomically shaped head, ears, nose and face planes.
	_npc_capsule(visual, Vector3(0, 1.65, 0), Vector3(0, 1.78, 0), 0.09, skin)
	_npc_sphere(visual, Vector3(0, 1.94, 0), 0.235, skin, Vector3(0.84, 1.0, 0.82))
	for side in [-1.0, 1.0]:
		_npc_sphere(visual, Vector3(side * 0.225, 1.94, 0.015), 0.072, skin, Vector3(0.52, 0.9, 0.55))
		_npc_sphere(visual, Vector3(side * 0.092, 1.985, -0.185), 0.043, eye)
		_npc_sphere(visual, Vector3(side * 0.092, 1.985, -0.22), 0.021, pupil)
		var brow := _npc_box(visual, Vector3(0.10, 0.025, 0.025), Vector3(side * 0.09, 2.045, -0.19), hair)
		brow.rotation.z = side * 0.08
	_npc_sphere(visual, Vector3(0, 1.91, -0.225), 0.035, skin, Vector3(0.8, 0.7, 0.8))
	var mouth := _npc_box(visual, Vector3(0.095, 0.018, 0.018), Vector3(0, 1.85, -0.215), coat_dark)
	mouth.rotation.z = 0.015
	# Hair cap and sculpted side locks rather than a single spherical blob.
	_npc_sphere(visual, Vector3(0, 2.075, 0.015), 0.245, hair, Vector3(1.0, 0.54, 0.92))
	for side in [-1.0, 1.0]:
		_npc_capsule(visual, Vector3(side * 0.205, 1.99, 0.035), Vector3(side * 0.19, 1.84, 0.015), 0.055, hair)
	if action_id == "npc_boris":
		# Boris: older supervisor silhouette, broad shoulders, side-parted hair and tie.
		_npc_capsule(visual, Vector3(0, 1.65, -0.02), Vector3(0, 1.82, -0.02), 0.105, hair)
		_npc_box(visual, Vector3(0.07, 0.33, 0.035), Vector3(0, 1.36, -0.31), accent)
		_npc_sphere(visual, Vector3(0, 1.24, -0.335), 0.055, accent)
		_npc_capsule(visual, Vector3(-0.18, 2.12, 0.0), Vector3(0.13, 2.13, 0.03), 0.055, hair)
	else:
		# Asya: softer facial proportions, collar, hair framing and employee lanyard.
		_npc_capsule(visual, Vector3(-0.20, 2.02, 0.035), Vector3(-0.23, 1.72, 0.055), 0.075, hair)
		_npc_capsule(visual, Vector3(0.20, 2.02, 0.035), Vector3(0.23, 1.72, 0.055), 0.075, hair)
		_npc_box(visual, Vector3(0.15, 0.10, 0.035), Vector3(0, 1.64, -0.19), seam)
		_npc_segment(visual, Vector3(0.02, 1.58, -0.30), Vector3(0.02, 1.23, -0.31), 0.012, accent)
	_npc_box(visual, Vector3(0.10, 0.14, 0.025), Vector3(0.19, 1.28, -0.30), accent)
	var tag := Label3D.new()
	tag.text = display_name
	tag.position = Vector3(0, 2.35, 0)
	tag.font_size = 24
	tag.modulate = Color("d6d0c0")
	tag.outline_size = 4
	tag.outline_modulate = Color("101416")
	tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	visual.add_child(tag)
	body.set_meta("npc_visual", visual)
	day_npcs.append(body)
	day_npc_visuals.append(visual)
	add_child(body)
	body.visible = false

func _npc_sphere(parent: Node3D, at: Vector3, radius: float, material: Material, scale_value := Vector3.ONE) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 20
	mesh.rings = 12
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	node.scale = scale_value
	node.material_override = material
	parent.add_child(node)
	return node

func _npc_capsule(parent: Node3D, a: Vector3, b: Vector3, radius: float, material: Material) -> MeshInstance3D:
	var delta := b - a
	var mesh := CapsuleMesh.new()
	mesh.radius = radius
	mesh.height = maxf(radius * 2.0, delta.length() + radius * 2.0)
	mesh.radial_segments = 16
	mesh.rings = 8
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = (a + b) * 0.5
	node.quaternion = Quaternion(Vector3.UP, delta.normalized()) if delta.length_squared() > 0.0001 else Quaternion.IDENTITY
	node.material_override = material
	parent.add_child(node)
	return node

func _npc_segment(parent: Node3D, a: Vector3, b: Vector3, radius: float, material: Material) -> MeshInstance3D:
	return _npc_capsule(parent, a, b, radius, material)

func _npc_box(parent: Node3D, size: Vector3, at: Vector3, material: Material) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	node.material_override = material
	parent.add_child(node)
	return node'''
replace_function(game_path, "func _add_day_npc(", npc, "func _set_day_npcs_active(")

mascot_path = root / "scripts/mascot.gd"
mascot = r'''func _build_character() -> void:
	root_visual = Node3D.new()
	add_child(root_visual)
	eye_nodes.clear()
	arm_nodes.clear()
	leg_nodes.clear()
	ear_nodes.clear()
	art_secondary_nodes.clear()
	var shell := _mat(body_color, 0.42, 0.16)
	var shell_light := _mat(body_color.lightened(0.16), 0.34, 0.22)
	var shell_dark := _mat(body_color.darkened(0.32), 0.56, 0.22)
	var joint := _mat(Color("303638"), 0.32, 0.88)
	var steel := _mat(Color("858b87"), 0.27, 0.92)
	var rubber := _mat(Color("171b1c"), 0.94)
	var eye_white := _mat(Color("e8e2d3"), 0.22, 0.08)
	var pupil_color := Color("111719")
	if mascot_id == "Ping" or mascot_id == "Hopper":
		pupil_color = Color("d94c3e")
		eye_glow = true
	var pupil := _mat(pupil_color, 0.12, 0.08, Color("a8241d") if eye_glow else Color.BLACK)
	var glow := _mat(Color("d84b39"), 0.18, 0.25, Color("b82a20"))
	var dark_face := _mat(Color("101719"), 0.18, 0.45)

	# Mechanical endoskeleton: hip block, spine, shoulder axle and visible limb joints.
	_mascot_capsule(Vector3(0, 0.82, 0), Vector3(0, 1.58, 0), 0.13, steel)
	_mascot_sphere(Vector3(0, 0.91, 0), 0.23, joint, Vector3(1.0, 0.8, 0.8))
	_mascot_sphere(Vector3(0, 1.52, 0), 0.27, joint, Vector3(1.35, 0.72, 0.8))
	_mascot_cylinder(Vector3(0, 1.48, 0), 0.33, 0.10, steel)
	# Torso silhouette differs by character; Hopper has a human-sized suit torso.
	var torso_radius := 0.43
	var torso_height := 0.74
	if mascot_id == "Hopper":
		torso_radius = 0.48
		torso_height = 0.90
	elif mascot_id == "Ping":
		torso_radius = 0.39
		torso_height = 0.72
	_mascot_capsule(Vector3(0, 0.91, 0), Vector3(0, 1.65 if mascot_id != "Hopper" else 1.78, 0), torso_radius, shell)
	_mascot_plate(Vector3(0, 1.25, -0.34), Vector3(0.54, 0.62, 0.10), shell_light, 0.10)
	_mascot_plate(Vector3(-0.31, 1.28, -0.20), Vector3(0.16, 0.52, 0.16), shell_dark, 0.045)
	_mascot_plate(Vector3(0.31, 1.28, -0.20), Vector3(0.16, 0.52, 0.16), shell_dark, 0.045)
	for i in range(4):
		_mascot_cylinder(Vector3(0, 1.04 + float(i) * 0.14, -0.405), 0.022, 0.035, steel, Vector3(PI * 0.5, 0, 0))
	# Shoulder sockets, upper/lower arms, wrist bearings and claw-like hands.
	for side in [-1.0, 1.0]:
		var shoulder := Vector3(side * 0.48, 1.52, 0)
		var elbow := Vector3(side * 0.62, 1.10, -0.015)
		var wrist := Vector3(side * 0.58, 0.75, -0.04)
		_mascot_sphere(shoulder, 0.17, joint)
		_mascot_cylinder(shoulder, 0.13, 0.11, steel, Vector3(0, 0, PI * 0.5))
		var upper := _mascot_capsule(shoulder, elbow, 0.12, shell)
		arm_nodes.append(upper)
		_mascot_sphere(elbow, 0.105, steel)
		_mascot_capsule(elbow, wrist, 0.085, shell_dark)
		_mascot_sphere(wrist, 0.09, joint)
		_mascot_capsule(wrist, wrist + Vector3(0, -0.16, -0.025), 0.075, steel)
		for finger in range(3):
			var fx := side * (0.56 + float(finger - 1) * 0.055)
			_mascot_capsule(Vector3(fx, 0.60, -0.06), Vector3(fx + side * 0.018, 0.49, -0.10), 0.022, steel)
	# Articulated legs with broad feet, visible knee caps and rubber soles.
	for side in [-1.0, 1.0]:
		var hip := Vector3(side * 0.20, 0.88, 0)
		var knee := Vector3(side * 0.23, 0.48, -0.01)
		var ankle := Vector3(side * 0.24, 0.13, -0.02)
		_mascot_sphere(hip, 0.15, joint)
		var thigh := _mascot_capsule(hip, knee, 0.145, shell)
		leg_nodes.append(thigh)
		_mascot_sphere(knee, 0.12, steel)
		_mascot_capsule(knee, ankle, 0.10, shell_dark)
		_mascot_plate(Vector3(side * 0.24, 0.10, -0.10), Vector3(0.24, 0.16, 0.40), rubber, 0.07)
		_mascot_plate(Vector3(side * 0.24, 0.18, -0.12), Vector3(0.22, 0.12, 0.34), shell_light, 0.055)
	# Neck gimbal and head assembly with jaw hinge.
	_mascot_cylinder(Vector3(0, 1.76, 0), 0.13, 0.22, steel)
	_mascot_sphere(Vector3(0, 1.84, 0), 0.18, joint)
	var head_y := 2.08
	var head_scale := Vector3(1.0, 0.92, 0.84)
	if mascot_id == "Ping":
		head_y = 2.12
		head_scale = Vector3(0.82, 0.88, 0.78)
	elif mascot_id == "Hopper":
		head_y = 2.13
		head_scale = Vector3(1.05, 0.96, 0.90)
	head_node = _mascot_sphere(Vector3(0, head_y, -0.015), 0.48, shell, head_scale)
	_mascot_plate(Vector3(0, head_y - 0.10, -0.36), Vector3(0.68, 0.30, 0.12), shell_light, 0.09)
	_mascot_plate(Vector3(0, head_y - 0.28, -0.32), Vector3(0.48, 0.12, 0.13), joint, 0.035)
	mouth_node = _mascot_plate(Vector3(0, head_y - 0.30, -0.405), Vector3(0.38, 0.075, 0.035), dark_face, 0.015)
	for side in [-1.0, 1.0]:
		_mascot_sphere(Vector3(side * 0.19, head_y + 0.035, -0.405), 0.105, eye_white)
		var eye_node := _mascot_sphere(Vector3(side * 0.19, head_y + 0.035, -0.492), 0.058, pupil)
		eye_nodes.append(eye_node)
		_mascot_sphere(Vector3(side * 0.19, head_y - 0.095, -0.47), 0.026, glow)
		_mascot_sphere(Vector3(side * 0.39, head_y - 0.02, -0.02), 0.12, joint)
	# Individually authored head silhouettes and costume signatures.
	match mascot_id:
		"Bublik":
			_mascot_capsule(Vector3(-0.22, head_y + 0.28, 0.01), Vector3(-0.31, head_y + 0.52, 0.02), 0.105, shell_dark)
			_mascot_capsule(Vector3(0.22, head_y + 0.28, 0.01), Vector3(0.31, head_y + 0.52, 0.02), 0.105, shell_dark)
			_mascot_sphere(Vector3(0, head_y - 0.18, -0.47), 0.19, shell_light, Vector3(1.25, 0.65, 0.55))
			_mascot_sphere(Vector3(0, head_y - 0.13, -0.60), 0.055, rubber)
			_mascot_cylinder(Vector3(0, 1.58, 0), 0.39, 0.10, _mat(Color("914a3d"), 0.46, 0.22))
		"Miss Murr":
			for side in [-1.0, 1.0]:
				var ear := _mascot_capsule(Vector3(side * 0.25, head_y + 0.30, 0.02), Vector3(side * 0.36, head_y + 0.86, 0.01), 0.115, shell)
				ear_nodes.append(ear)
				_mascot_plate(Vector3(side * 0.31, head_y + 0.60, -0.095), Vector3(0.10, 0.34, 0.035), _mat(Color("a86e70"), 0.48), 0.025)
				_mascot_capsule(Vector3(side * 0.18, head_y - 0.20, -0.46), Vector3(side * 0.40, head_y - 0.22, -0.48), 0.025, shell_light)
			_mascot_sphere(Vector3(0, head_y - 0.17, -0.49), 0.07, _mat(Color("bd7e84"), 0.3))
		"Madam Saldo":
			_mascot_sphere(Vector3(0, head_y + 0.40, 0.015), 0.30, shell_dark, Vector3(1.15, 0.34, 1.0))
			_mascot_plate(Vector3(0, head_y + 0.27, -0.02), Vector3(0.86, 0.08, 0.68), shell_light, 0.04)
			for i in range(7):
				var angle := PI + float(i) * PI / 6.0
				_mascot_sphere(Vector3(cos(angle) * 0.40, 1.63, sin(angle) * 0.28), 0.055, _mat(Color("d6c7a4"), 0.22, 0.25))
			for i in range(5):
				var feather := _mascot_capsule(Vector3(-0.25 + float(i) * 0.125, head_y + 0.46, 0.0), Vector3(-0.30 + float(i) * 0.15, head_y + 0.72 + (i % 2) * 0.07, 0.0), 0.045, shell_light)
				art_secondary_nodes.append(feather)
				art_secondary_phase.append(float(i) * 0.8)
		"Ping":
			_mascot_plate(Vector3(0, head_y + 0.02, -0.405), Vector3(0.70, 0.58, 0.10), joint, 0.055)
			_mascot_plate(Vector3(0, head_y + 0.02, -0.47), Vector3(0.58, 0.43, 0.025), dark_face, 0.025)
			for i in range(4):
				_mascot_plate(Vector3(0, head_y - 0.14 + float(i) * 0.09, -0.49), Vector3(0.46, 0.012, 0.012), glow, 0.004)
			for side in [-1.0, 1.0]:
				_mascot_cylinder(Vector3(side * 0.43, head_y + 0.02, 0), 0.09, 0.16, steel, Vector3(0, 0, PI * 0.5))
		"Hopper":
			# Hopper is a human performer inside an oversized rabbit costume, not a rabbit creature.
			for side in [-1.0, 1.0]:
				var ear := _mascot_capsule(Vector3(side * 0.24, head_y + 0.32, 0.02), Vector3(side * 0.28, head_y + 0.94, 0.01), 0.14, shell_light)
				ear_nodes.append(ear)
				_mascot_plate(Vector3(side * 0.28, head_y + 0.63, -0.105), Vector3(0.12, 0.40, 0.035), _mat(Color("b7a99a"), 0.52), 0.025)
			_mascot_plate(Vector3(0, 1.70, -0.39), Vector3(0.74, 0.42, 0.12), shell_light, 0.08)
			for i in range(5):
				_mascot_plate(Vector3(0, 1.50 + float(i) * 0.055, -0.46), Vector3(0.50, 0.018, 0.02), joint, 0.006)
	# Bolts, panel seams, exposed pistons and waist cabling.
	for side in [-1.0, 1.0]:
		for i in range(3):
			_mascot_sphere(Vector3(side * (0.32 + float(i % 2) * 0.06), 1.05 + float(i) * 0.18, -0.39), 0.026, steel)
		_mascot_capsule(Vector3(side * 0.18, 0.87, 0.08), Vector3(side * 0.18, 0.62, 0.10), 0.025, rubber)
	_build_art_surface_details()

func _mascot_sphere(at: Vector3, radius: float, material: Material, scale_value := Vector3.ONE) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 24
	mesh.rings = 16
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	node.scale = scale_value
	node.material_override = material
	root_visual.add_child(node)
	return node

func _mascot_capsule(a: Vector3, b: Vector3, radius: float, material: Material) -> MeshInstance3D:
	var delta := b - a
	var mesh := CapsuleMesh.new()
	mesh.radius = radius
	mesh.height = maxf(radius * 2.0, delta.length() + radius * 2.0)
	mesh.radial_segments = 20
	mesh.rings = 10
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = (a + b) * 0.5
	node.quaternion = Quaternion(Vector3.UP, delta.normalized()) if delta.length_squared() > 0.0001 else Quaternion.IDENTITY
	node.material_override = material
	root_visual.add_child(node)
	return node

func _mascot_plate(at: Vector3, size: Vector3, material: Material, bevel: float) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh.subdivide_width = 2
	mesh.subdivide_height = 2
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	node.material_override = material
	root_visual.add_child(node)
	return node

func _mascot_cylinder(at: Vector3, radius: float, height: float, material: Material, rotation_value := Vector3.ZERO) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = 24
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	node.rotation = rotation_value
	node.material_override = material
	root_visual.add_child(node)
	return node'''
replace_function(mascot_path, "func _build_character() -> void:", mascot, "func _build_art_surface_details(")

# Ensure the rework branch receives a dedicated build on pushes.
workflow = root / ".github/workflows/android-apk.yml"
if workflow.exists():
    w = workflow.read_text(encoding="utf-8")
    if "rework/real-art-world-overhaul" not in w:
        w = w.replace("branches: [main, content/full-game-art-pass, content/pererabotka-final]", "branches: [main, content/full-game-art-pass, content/pererabotka-final, rework/real-art-world-overhaul]")
    marker = "      - name: Repair Android input key codes in extracted project"
    step = '''      - name: Rebuild human NPCs and animatronic character models
        shell: bash
        run: |
          set -euo pipefail
          python3 -m py_compile patches/pererabotka_real_character_overhaul.py
          python3 patches/pererabotka_real_character_overhaul.py "$PROJECT_DIR"

'''
    if "pererabotka_real_character_overhaul.py" not in w:
        w = w.replace(marker, step + marker, 1)
    workflow.write_text(w, encoding="utf-8")
print("Prepared character overhaul patch and build workflow hook.")
