from pathlib import Path
import os
import re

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
	var model_file := "boris" if action_id == "npc_boris" else "asya"
	var packed := load("res://models/characters/" + model_file + ".glb") as PackedScene
	if packed == null:
		push_error("Missing Blender human model: " + model_file)
		body.queue_free()
		return
	var model := packed.instantiate()
	visual.add_child(model)
	var animation_player := model.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if animation_player != null:
		var idle_name := "idle"
		if not animation_player.has_animation(idle_name):
			for candidate in animation_player.get_animation_list():
				if candidate.to_lower().contains("idle"):
					idle_name = candidate
					break
		if animation_player.has_animation(idle_name):
			animation_player.get_animation(idle_name).loop_mode = Animation.LOOP_LINEAR
			animation_player.play(idle_name)
	body.set_meta("npc_visual", visual)
	day_npcs.append(body)
	day_npc_visuals.append(visual)
	add_child(body)
	body.visible = false'''
replace_function(game_path, "func _add_day_npc(", npc, "func _set_day_npcs_active(")

mascot_path = root / "scripts/mascot.gd"
mascot = mascot_path.read_text(encoding="utf-8")
# Declare the AnimationPlayer reference at class scope. The previous substring
# guard could be satisfied by a comment and silently skip the actual declaration.
if not re.search(r"(?m)^var blender_animation_player\s*:", mascot):
    class_line = re.search(r"(?m)^class_name\s+[^\n]+", mascot)
    if class_line:
        insert_at = class_line.end()
    else:
        extends_line = re.search(r"(?m)^extends\s+[^\n]+", mascot)
        if not extends_line:
            raise SystemExit("Cannot find GDScript class header for Blender animation field")
        insert_at = extends_line.end()
    mascot = mascot[:insert_at] + "\n\nvar blender_animation_player: AnimationPlayer" + mascot[insert_at:]
    mascot_path.write_text(mascot, encoding="utf-8")

build = r'''func _build_character() -> void:
	root_visual = Node3D.new()
	add_child(root_visual)
	eye_nodes.clear()
	arm_nodes.clear()
	leg_nodes.clear()
	ear_nodes.clear()
	art_secondary_nodes.clear()
	var model_file := mascot_id.to_lower().replace(" ", "_")
	var packed := load("res://models/characters/" + model_file + ".glb") as PackedScene
	if packed == null:
		push_error("Missing Blender animatronic model: " + model_file)
		return
	var model := packed.instantiate()
	root_visual.add_child(model)
	blender_animation_player = model.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if blender_animation_player == null:
		push_error("Blender model has no AnimationPlayer: " + model_file)
'''
replace_function(mascot_path, "func _build_character() -> void:", build, "func _build_art_surface_details(")
mascot = mascot_path.read_text(encoding="utf-8")

if "BLENDER_GLTF_ANIMATION_DRIVER" not in mascot:
    signature = "func _process(delta: float) -> void:\n"
    if signature not in mascot:
        raise SystemExit("Mascot _process animation hook not found")
    driver = r'''func _process(delta: float) -> void:
	# BLENDER_GLTF_ANIMATION_DRIVER: play authored rig actions exported from Blender.
	if blender_animation_player != null:
		var wanted := "idle"
		if state == "chase":
			wanted = "chase"
		elif state == "jumpscare" or state == "attack":
			wanted = "jumpscare"
		elif Vector2(velocity.x, velocity.z).length() > 0.18:
			wanted = "walk"
		var clip := wanted
		if not blender_animation_player.has_animation(clip):
			clip = ""
			for candidate in blender_animation_player.get_animation_list():
				if candidate.to_lower().ends_with(wanted):
					clip = candidate
					break
		if clip != "":
			var authored_animation: Animation = blender_animation_player.get_animation(clip)
			if wanted != "jumpscare":
				authored_animation.loop_mode = Animation.LOOP_LINEAR
			if blender_animation_player.current_animation != clip:
				blender_animation_player.play(clip)
'''
    mascot = mascot.replace(signature, driver, 1)
mascot_path.write_text(mascot, encoding="utf-8")
print("Connected Blender-rigged human and animatronic GLB scenes to Godot, including authored idle/walk/chase/jumpscare clips.")
