#!/usr/bin/env python3
"""Install FNAF-style powered security shutters and a detached petrol generator outbuilding."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
game_path = root / "scripts/game.gd"
game = game_path.read_text(encoding="utf-8")
if "func _build_powered_office_and_generator()" in game:
    print("Powered office and generator outbuilding already installed.")
    raise SystemExit(0)

marker = "var architecture_doors: Dictionary = {}\n"
if marker not in game:
    raise SystemExit("Architecture door state marker not found")
state = """var security_shutters: Dictionary = {}
var security_lights: Dictionary = {}
var generator_running := false
var generator_fuel_seconds := 0.0
var fuel_canisters_held := 0
var generator_visual: Node3D
var generator_status_label: Label
"""
game = game.replace(marker, marker + state, 1)

marker = "\t_build_room_404()\n"
if marker not in game:
    raise SystemExit("Room 404 build call not found")
game = game.replace(marker, marker + "\t_build_powered_office_and_generator()\n", 1)

old = "\t\tm.visible = m.active_nights.has(number)\n"
if old not in game:
    raise SystemExit("Night mascot activation line not found")
game = game.replace(old, "\t\tm.visible = number >= 2 and m.active_nights.has(number)\n", 1)
game = game.replace("player.global_position = Vector3(-13, 0.0, 9.8)", "player.global_position = Vector3(-1.55, 0.0, -6.2)", 1)

old = "\t\tpower = maxf(0.0, power - delta * (0.055 + (0.025 if player.flashlight_on else 0.0) + (0.035 if camera_open else 0.0)))\n"
new = """\t\tvar power_drain := 0.055 + (0.025 if player.flashlight_on else 0.0) + (0.035 if camera_open else 0.0)
\t\tfor shutter_state in security_shutters.values():
\t\t\tif bool(shutter_state.get("closed", false)):
\t\t\t\tpower_drain += 0.135
\t\tfor light_state in security_lights.values():
\t\t\tif bool(light_state.get("on", false)):
\t\t\t\tpower_drain += 0.085
\t\tif generator_running and generator_fuel_seconds > 0.0:
\t\t\tgenerator_fuel_seconds = maxf(0.0, generator_fuel_seconds - delta)
\t\t\tpower = clampf(power + delta * 0.30 - delta * power_drain, 0.0, 100.0)
\t\t\tif generator_fuel_seconds <= 0.0:
\t\t\t\tgenerator_running = false
\t\t\t\t_set_generator_animation(false)
\t\t\t\t_play_sfx("power")
\t\telse:
\t\t\tpower = maxf(0.0, power - delta * power_drain)
\t\tif power <= 0.0:
\t\t\t_power_failure_open_all()
"""
if old not in game:
    raise SystemExit("Power drain line not found")
game = game.replace(old, new, 1)

old = '\tpower_label.text = "ПИТАНИЕ  %d%%" % int(power)\n'
new = """\tvar generator_state := "ВКЛ" if generator_running else "ВЫКЛ"
\tpower_label.text = "ПИТАНИЕ %d%%  •  ГЕН %s" % [int(power), generator_state]
"""
if old not in game:
    raise SystemExit("HUD power label assignment not found")
game = game.replace(old, new, 1)

marker = '\tif action_id == "guard_remains":\n'
handlers = """\tif action_id == "security_door_left" or action_id == "security_door_right":
\t\t_toggle_security_shutter(action_id.trim_prefix("security_door_"))
\t\treturn
\tif action_id == "security_light_left" or action_id == "security_light_right":
\t\t_toggle_security_light(action_id.trim_prefix("security_light_"))
\t\treturn
\tif action_id == "fuel_canister":
\t\tif not source.used:
\t\t\tfuel_canisters_held += 1
\t\t\tsource.used = true
\t\t\tsource.visible = false
\t\t\tsource.collision_layer = 0
\t\t\tsource.collision_mask = 0
\t\t\t_refresh_inventory()
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Канистра с бензином. Подойдёт для резервного генератора за служебным выходом."}])
\t\treturn
\tif action_id == "generator_control":
\t\tif generator_fuel_seconds <= 1.0 and fuel_canisters_held > 0:
\t\t\tfuel_canisters_held -= 1
\t\t\tgenerator_fuel_seconds += 180.0
\t\t\t_refresh_inventory()
\t\tif generator_fuel_seconds <= 1.0:
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Бензин закончился. Нужна канистра из запаса."}])
\t\telif generator_running:
\t\t\tgenerator_running = false
\t\t\t_set_generator_animation(false)
\t\t\t_play_sfx("power")
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Генератор заглушен. Топливо сохранится до следующего запуска."}])
\t\telse:
\t\t\tgenerator_running = true
\t\t\t_set_generator_animation(true)
\t\t\t_play_sfx("power")
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Генератор запущен. Он подаёт питание на щит офиса, но бензин быстро расходуется."}])
\t\t_update_hud()
\t\treturn
"""
if marker not in game:
    raise SystemExit("Story interaction insertion point not found")
game = game.replace(marker, handlers + marker, 1)

old = '\tlines.append("СОБРАНО УЛИК: %d / 4" % clues.size())\n'
new = '\tlines.append("КАНИСТРЫ БЕНЗИНА: %d" % fuel_canisters_held)\n\tlines.append("ТОПЛИВО В ГЕНЕРАТОРЕ: %d с" % int(generator_fuel_seconds))\n\tlines.append("СОБРАНО УЛИК: %d / 4" % clues.size())\n'
if old not in game:
    raise SystemExit("Inventory summary insertion point not found")
game = game.replace(old, new, 1)

functions = r'''
func _spawn_power_interactable(action_id: String, prompt: String, position: Vector3, model_path: String, collision_size: Vector3) -> StaticBody3D:
\tvar body := StaticBody3D.new()
\tbody.set_script(InteractableScript)
\tbody.action_id = action_id
\tbody.prompt = prompt
\tbody.position = position
\tbody.add_to_group("interactable")
\tvar collision := CollisionShape3D.new()
\tvar shape := BoxShape3D.new()
\tshape.size = collision_size
\tcollision.shape = shape
\tbody.add_child(collision)
\tvar scene := load(model_path) as PackedScene
\tif scene != null:
\t\tvar visual := scene.instantiate() as Node3D
\t\tif visual != null:
\t\t\tbody.add_child(visual)
\tadd_child(body)
\treturn body

func _build_security_shutter(side: String, position: Vector3) -> void:
\tvar root := Node3D.new()
\troot.name = "FNAF_Powered_Shutter_" + side
\troot.position = position
\tadd_child(root)
\tvar frame_mat := _mat(Color("30393b"), 0.42, 0.72)
\tvar warning_mat := _mat(Color("a64b37"), 0.56, 0.2)
\t_box_mesh(root, Vector3(0.24, 2.78, 0.24), Vector3(0, 1.39, -1.28), frame_mat, false)
\t_box_mesh(root, Vector3(0.24, 2.78, 0.24), Vector3(0, 1.39, 1.28), frame_mat, false)
\t_box_mesh(root, Vector3(0.24, 0.22, 2.80), Vector3(0, 2.78, 0), frame_mat, false)
\t_box_mesh(root, Vector3(0.34, 0.07, 2.84), Vector3(0, 2.91, 0), warning_mat, false)
\tvar panel_root := Node3D.new()
\tpanel_root.name = "MovingShutterAndCollision"
\troot.add_child(panel_root)
\tvar panel_body := StaticBody3D.new()
\tpanel_body.collision_layer = 1
\tpanel_body.collision_mask = 1
\tvar panel_collision := CollisionShape3D.new()
\tvar panel_shape := BoxShape3D.new()
\tpanel_shape.size = Vector3(0.18, 2.48, 2.34)
\tpanel_collision.shape = panel_shape
\tpanel_collision.position.y = 1.24
\tpanel_body.position.y = 2.85
\tpanel_body.add_child(panel_collision)
\tpanel_root.add_child(panel_body)
\tvar visual_root := Node3D.new()
\tvisual_root.name = "BlenderShutterVisual"
\tpanel_root.add_child(visual_root)
\tvar visual_scene := load("res://models/props/security_door_leaf.glb") as PackedScene
\tif visual_scene != null:
\t\tvar visual := visual_scene.instantiate() as Node3D
\t\tif visual != null:
\t\t\tvisual.rotation.y = PI * 0.5
\t\t\tvisual_root.add_child(visual)
\telse:
\t\t_box_mesh(visual_root, Vector3(0.18, 2.42, 2.28), Vector3(0, 1.21, 0), _mat(Color("77766b"), 0.72, 0.45), false)
\t\tvisual_root.position.y = 2.85
\tvar startup_players := visual_root.find_children("*", "AnimationPlayer", true, false)
\tif not startup_players.is_empty() and (startup_players[0] as AnimationPlayer).has_animation("door_slide"):
\t\t(startup_players[0] as AnimationPlayer).play("door_slide")
\telse:
\t\tvisual_root.position.y = 2.85
\tvar indicator := OmniLight3D.new()
\tindicator.name = "DoorStatusLight"
\tindicator.position = Vector3(0.35, 2.45, 0)
\tindicator.light_color = Color("5d9878")
\tindicator.light_energy = 0.5
\tindicator.omni_range = 1.8
\tindicator.shadow_enabled = false
\troot.add_child(indicator)
\tsecurity_shutters[side] = {"root": panel_root, "panel": panel_body, "visual": visual_root, "closed": false, "indicator": indicator}
\tvar control_pos := Vector3(-3.9, 0.95, -5.8) if side == "left" else Vector3(0.8, 0.95, -5.8)
\t_add_interactable("security_door_" + side, "ОПУСТИТЬ / ПОДНЯТЬ ДВЕРЬ " + ("ЛЕВАЯ" if side == "left" else "ПРАВАЯ"), control_pos, Color("9a5940"))
\t_add_interactable("security_light_" + side, "ВКЛЮЧИТЬ СВЕТ " + ("СЛЕВА" if side == "left" else "СПРАВА"), control_pos + Vector3(0, 0, 0.72), Color("b49b58"))

func _toggle_security_shutter(side: String) -> void:
\tif not security_shutters.has(side):
\t\treturn
\tif power <= 0.0:
\t\tshow_dialogue([{"speaker":"ИВАН","text":"Нет питания. Электропривод двери не отвечает."}])
\t\treturn
\tvar state: Dictionary = security_shutters[side]
\tvar panel := state["panel"] as Node3D
\tvar visual := state["visual"] as Node3D
\tvar closed := not bool(state["closed"])
\tstate["closed"] = closed
\tsecurity_shutters[side] = state
\tvar target_y := 0.0 if closed else 2.85
\tvar tween := create_tween()
\ttween.tween_property(panel, "position:y", target_y, 0.62).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
\tvar indicator := state["indicator"] as OmniLight3D
\tindicator.light_color = Color("d05b42") if closed else Color("5d9878")
\tindicator.light_energy = 0.5
\t_play_sfx("door_rattle")
\tvar players := visual.find_children("*", "AnimationPlayer", true, false)
\tvar used_blender_animation := false
\tif not players.is_empty():
\t\tvar anim := players[0] as AnimationPlayer
\t\tif anim.has_animation("door_slide"):
\t\t\tused_blender_animation = true
\t\t\tif closed:
\t\t\t\tanim.play_backwards("door_slide")
\t\t\telse:
\t\t\t\tanim.play("door_slide")
\tif not used_blender_animation:
\t\tvar visual_tween := create_tween()
\t\tvisual_tween.tween_property(visual, "position:y", target_y, 0.62).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)

func _toggle_security_light(side: String) -> void:
\tif not security_shutters.has(side) or power <= 0.0:
\t\treturn
\tvar state: Dictionary = security_shutters[side]
\tvar root := state["root"] as Node3D
\tvar light := root.get_node_or_null("DoorStatusLight") as OmniLight3D
\tvar on := not bool(security_lights.get(side, {}).get("on", false))
\tsecurity_lights[side] = {"on": on}
\tif light != null:
\t\tlight.light_energy = 1.7 if on else 0.5
\t\tlight.light_color = Color("d8c99a") if on else (Color("d05b42") if bool(state["closed"]) else Color("5d9878"))
\t_play_sfx("power")

func _power_failure_open_all() -> void:
\t# The backup generator must keep running even when office battery reaches zero.
\tfor side in security_shutters.keys():
\t\tvar state: Dictionary = security_shutters[side]
\t\tif bool(state.get("closed", false)):
\t\t\tstate["closed"] = false
\t\t\tvar panel := state["panel"] as Node3D
\t\t\tvar visual := state["visual"] as Node3D
\t\t\tvar tween := create_tween()
\t\t\ttween.tween_property(panel, "position:y", 2.85, 0.35)
\t\t\tvar visual_players := visual.find_children("*", "AnimationPlayer", true, false)
\t\t\tif not visual_players.is_empty() and (visual_players[0] as AnimationPlayer).has_animation("door_slide"):
\t\t\t\t(visual_players[0] as AnimationPlayer).play("door_slide")
\t\t\telse:
\t\t\t\tvar visual_tween := create_tween()
\t\t\t\tvisual_tween.tween_property(visual, "position:y", 2.85, 0.35)
\t\t\tsecurity_shutters[side] = state
\t\t\tvar indicator := state["indicator"] as OmniLight3D
\t\t\tindicator.light_energy = 0.0
\tfor side in security_lights.keys():
\t\tsecurity_lights[side] = {"on": false}
\t\tif security_shutters.has(side):
\t\t\tvar root := security_shutters[side]["root"] as Node3D
\t\t\tvar light := root.get_node_or_null("DoorStatusLight") as OmniLight3D
\t\t\tif light != null:
\t\t\t\tlight.light_energy = 0.0

func _set_generator_animation(running: bool) -> void:
\tif generator_visual == null:
\t\treturn
\tvar players := generator_visual.find_children("*", "AnimationPlayer", true, false)
\tif players.is_empty():
\t\treturn
\tvar anim := players[0] as AnimationPlayer
\tif not anim.has_animation("generator_running"):
\t\treturn
\tanim.get_animation("generator_running").loop_mode = Animation.LOOP_LINEAR
\tif running:
\t\tanim.play("generator_running")
\telse:
\t\tanim.stop()

func _build_powered_office_and_generator() -> void:
\t# Two independently powered FNAF-style shutters protect the security office.
\t_build_security_shutter("left", Vector3(-5.3, 0.0, -5.2))
\t_build_security_shutter("right", Vector3(2.2, 0.0, -5.2))
\tvar desk_scene := load("res://models/props/desk.glb") as PackedScene
\tif desk_scene != null:
\t\tvar desk := desk_scene.instantiate() as Node3D
\t\tif desk != null:
\t\t\tdesk.position = Vector3(-1.55, 0.0, -6.2)
\t\t\tdesk.scale = Vector3(0.82, 0.82, 0.82)
\t\t\tadd_child(desk)
\t_box_mesh(self, Vector3(0.10, 1.05, 2.4), Vector3(-1.55, 1.35, -8.0), _mat(Color("333a3b"), 0.48, 0.7), false)
\t_add_sign("ПОСТ ОХРАНЫ  /  РЕЗЕРВНОЕ ПИТАНИЕ", Vector3(-1.55, 2.72, -8.1))
\t# The generator is detached from the office and reached by a fenced service road.
\tvar road_mat := _mat(Color("343a39"), 0.98, 0.08)
\t_box_mesh(self, Vector3(6.4, 0.12, 27.0), Vector3(0, -0.10, 39.5), road_mat, false)
\t_architecture_static_box(self, Vector3(6.4, 0.35, 27.0), Vector3(0, -0.22, 39.5))
\tvar fence_mat := _mat(Color("3b4443"), 0.62, 0.72)
\tfor side in [-1.0, 1.0]:
\t\t_box_mesh(self, Vector3(0.12, 1.7, 26.0), Vector3(side * 3.35, 0.85, 39.5), fence_mat, false)
\t\tfor z in [29.0, 34.0, 39.0, 44.0, 49.0]:
\t\t\t_box_mesh(self, Vector3(0.22, 1.9, 0.22), Vector3(side * 3.35, 0.95, z), fence_mat, false)
\tfor z in [33.0, 44.0]:
\t\tvar lamp := OmniLight3D.new()
\t\tlamp.position = Vector3(0, 3.0, z)
\t\tlamp.light_color = Color("c9b58a")
\t\tlamp.light_energy = 0.42
\t\tlamp.omni_range = 6.0
\t\tlamp.shadow_enabled = false
\t\tadd_child(lamp)
\t\tflicker_lights.append(lamp)
\tvar shed := Node3D.new()
\tshed.name = "DetachedPetrolGeneratorShed"
\tshed.position = Vector3(0, 0, 58.0)
\tadd_child(shed)
\tvar shed_scene := load("res://models/props/generator_shed.glb") as PackedScene
\tif shed_scene != null:
\t\tvar shed_visual := shed_scene.instantiate() as Node3D
\t\tif shed_visual != null:
\t\t\tshed.add_child(shed_visual)
\t_architecture_static_box(shed, Vector3(14.0, 0.25, 11.0), Vector3(0, -0.10, 0))
\t_architecture_static_box(shed, Vector3(0.35, 3.8, 10.5), Vector3(-6.82, 1.9, 0))
\t_architecture_static_box(shed, Vector3(0.35, 3.8, 10.5), Vector3(6.82, 1.9, 0))
\t_architecture_static_box(shed, Vector3(14.0, 3.8, 0.35), Vector3(0, 1.9, 5.25))
\t_architecture_static_box(shed, Vector3(14.0, 0.28, 11.0), Vector3(0, 4.0, 0))
\tvar gen_scene := load("res://models/props/generator.glb") as PackedScene
\tvar gen_body := StaticBody3D.new()
\tgen_body.set_script(InteractableScript)
\tgen_body.action_id = "generator_control"
\tgen_body.prompt = "ЗАПРАВИТЬ / ЗАПУСТИТЬ БЕНЗИНОВЫЙ ГЕНЕРАТОР"
\tgen_body.position = Vector3(0, 0.0, 59.2)
\tgen_body.add_to_group("interactable")
\tvar gen_collision := CollisionShape3D.new()
\tvar gen_shape := BoxShape3D.new()
\tgen_shape.size = Vector3(2.6, 1.8, 1.6)
\tgen_collision.shape = gen_shape
\tgen_collision.position.y = 0.9
\tgen_body.add_child(gen_collision)
\tif gen_scene != null:
\t\tgenerator_visual = gen_scene.instantiate() as Node3D
\t\tif generator_visual != null:
\t\t\tgen_body.add_child(generator_visual)
\tadd_child(gen_body)
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(-5.45, 0.0, 53.8), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(-5.45, 0.0, 55.4), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(-5.45, 0.0, 57.0), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(-5.45, 0.0, 58.6), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(-5.45, 0.0, 60.2), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(-5.45, 0.0, 61.8), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(5.45, 0.0, 53.8), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(5.45, 0.0, 55.4), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(5.45, 0.0, 57.0), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(5.45, 0.0, 58.6), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(5.45, 0.0, 60.2), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_spawn_power_interactable("fuel_canister", "ВЗЯТЬ КАНИСТРУ БЕНЗИНА", Vector3(5.45, 0.0, 61.8), "res://models/props/fuel_canister.glb", Vector3(0.9, 1.1, 0.7))
\t_add_sign("БЕНЗОГЕНЕРАТОР  /  ТОЛЬКО ДЛЯ ПЕРСОНАЛА", Vector3(0, 3.15, 52.75))

'''
functions = functions.replace("\\t", "\t")
marker = "func _build_player() -> void:\n"
if marker not in game:
    raise SystemExit("Could not find function insertion point")
game = game.replace(marker, functions + marker, 1)

mascot_path = root / "scripts/mascot.gd"
mascot = mascot_path.read_text(encoding="utf-8")
old_ai_gate = 'if game == null or player == null or game.mode != "night" or not active_nights.has(game.night_number):'
new_ai_gate = 'if game == null or player == null or game.mode != "night" or game.night_number < 2 or not active_nights.has(game.night_number):'
if old_ai_gate not in mascot:
    raise SystemExit("Cannot find animatronic night activation gate")
mascot = mascot.replace(old_ai_gate, new_ai_gate, 1)
mascot_path.write_text(mascot, encoding="utf-8")

game_path.write_text(game, encoding="utf-8")
print("Installed powered FNAF shutters, detached petrol generator shed and night-one safe mode.")
