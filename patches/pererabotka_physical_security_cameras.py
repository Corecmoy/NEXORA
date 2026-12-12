#!/usr/bin/env python3
"""Add physical, placed security-camera props and bind the live CCTV feed to them."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
game_path = root / "scripts/game.gd"
game = game_path.read_text(encoding="utf-8")

if "func _build_security_camera_nodes()" in game:
    print("Physical security cameras already installed.")
    raise SystemExit(0)

marker = "var camera_feed_viewport: SubViewport\n"
if marker not in game:
    raise SystemExit("Cannot find camera state declarations.")
game = game.replace(marker, marker + "var security_camera_nodes: Array[Camera3D] = []\n", 1)

build_marker = "\t_build_restroom()\n"
if build_marker not in game:
    raise SystemExit("Cannot find restroom build call.")
game = game.replace(build_marker, build_marker + "\t_build_security_camera_nodes()\n", 1)

update_marker = '\tvar cam_data: Array = positions[camera_channel - 1]\n\tcamera_feed_camera.global_position = cam_data[0]\n\tcamera_feed_camera.look_at(cam_data[1], Vector3.UP)\n'
if update_marker not in game:
    raise SystemExit("Cannot find CCTV feed camera transform block.")
update_replacement = '''\tvar cam_data: Array = positions[camera_channel - 1]
\tif security_camera_nodes.size() == positions.size() and is_instance_valid(security_camera_nodes[camera_channel - 1]):
\t\tcamera_feed_camera.global_transform = security_camera_nodes[camera_channel - 1].global_transform
\telse:
\t\tcamera_feed_camera.global_position = cam_data[0]
\t\tcamera_feed_camera.look_at(cam_data[1], Vector3.UP)
'''
game = game.replace(update_marker, update_replacement, 1)

function = r'''
func _build_security_camera_nodes() -> void:
\t# Ten physical CCTV units are mounted in the exact rooms shown by the monitor.
\t# Their transforms are also the source of the live SubViewport camera feeds.
\tvar specs := [
\t\t{"name":"CAM-01 Reception", "position":Vector3(-11, 2.45, -12.4), "target":Vector3(-11, 1.0, -7.0)},
\t\t{"name":"CAM-02 Security", "position":Vector3(-1.5, 2.45, -11.8), "target":Vector3(-1.5, 1.0, -5.0)},
\t\t{"name":"CAM-03 Archive", "position":Vector3(12.5, 2.45, -12.5), "target":Vector3(12.0, 1.0, -6.0)},
\t\t{"name":"CAM-04 Server", "position":Vector3(12.5, 2.45, 0.0), "target":Vector3(9.0, 1.0, 1.0)},
\t\t{"name":"CAM-05 Accounting", "position":Vector3(-8.0, 2.45, 1.5), "target":Vector3(-11.0, 1.0, 4.0)},
\t\t{"name":"CAM-06 Director", "position":Vector3(12.0, 2.45, 9.0), "target":Vector3(9.0, 1.0, 7.0)},
\t\t{"name":"CAM-07 Storage", "position":Vector3(15.0, 2.45, 7.0), "target":Vector3(12.0, 1.0, 3.0)},
\t\t{"name":"CAM-08 Corridor", "position":Vector3(0.0, 2.45, 1.0), "target":Vector3(0.0, 1.0, -5.0)},
\t\t{"name":"CAM-09 Elevator", "position":Vector3(0.0, 2.45, 12.5), "target":Vector3(0.0, 1.0, 7.0)},
\t\t{"name":"CAM-10 Room 404", "position":Vector3(0.0, 2.45, -12.5), "target":Vector3(0.0, 1.0, -7.0)},
\t\t{"name":"CAM-11 Generator Shed", "position":Vector3(0.0, 3.35, 52.8), "target":Vector3(0.0, 1.0, 58.5)}
\t]
\tvar camera_scene: PackedScene = load("res://models/props/security_camera.glb") as PackedScene
\tfor spec in specs:
\t\tvar mount := Node3D.new()
\t\tmount.name = str(spec.name).replace(" ", "_")
\t\tmount.position = spec.position
\t\tadd_child(mount)
\t\tmount.look_at(spec.target, Vector3.UP)
\t\tif camera_scene != null:
\t\t\tvar visual := camera_scene.instantiate() as Node3D
\t\t\tif visual != null:
\t\t\t\tmount.add_child(visual)
\t\telse:
\t\t\t# Safe fallback if a Blender model fails to import: a recognizable
\t\t\t# metal CCTV housing and glass lens, not a gameplay placeholder.
\t\t\tvar housing := MeshInstance3D.new()
\t\t\tvar housing_mesh := BoxMesh.new()
\t\t\thousing_mesh.size = Vector3(0.34, 0.22, 0.48)
\t\t\thousing.mesh = housing_mesh
\t\t\tvar housing_mat := StandardMaterial3D.new()
\t\t\thousing_mat.albedo_color = Color("30383a")
\t\t\thousing_mat.metallic = 0.72
\t\t\thousing_mat.roughness = 0.38
\t\t\thousing.material_override = housing_mat
\t\t\thousing.position = Vector3(0, 0, 0.08)
\t\t\tmount.add_child(housing)
\t\t\tvar lens := MeshInstance3D.new()
\t\t\tvar lens_mesh := CylinderMesh.new()
\t\t\tlens_mesh.top_radius = 0.085
\t\t\tlens_mesh.bottom_radius = 0.085
\t\t\tlens_mesh.height = 0.07
\t\t\tlens.mesh = lens_mesh
\t\t\tlens.rotation.x = PI * 0.5
\t\t\tlens.position = Vector3(0, 0, -0.19)
\t\t\tvar lens_mat := StandardMaterial3D.new()
\t\t\tlens_mat.albedo_color = Color("142c32")
\t\t\tlens_mat.metallic = 0.55
\t\t\tlens_mat.roughness = 0.12
\t\t\tlens_mat.emission_enabled = true
\t\t\tlens_mat.emission = Color("244a4b")
\t\t\tlens.material_override = lens_mat
\t\t\tmount.add_child(lens)
\t\tvar live_camera := Camera3D.new()
\t\tlive_camera.name = "LiveCCTV"
\t\tlive_camera.fov = 72.0
\t\tlive_camera.near = 0.08
\t\tlive_camera.far = 42.0
\t\tlive_camera.current = false
\t\tmount.add_child(live_camera)
\t\tsecurity_camera_nodes.append(live_camera)

'''
# Convert escaped tabs in the raw function to actual indentation.
function = function.replace("\\t", "\t")
insert_at = "func _build_death_layer(layer: CanvasLayer) -> void:\n"
if insert_at not in game:
    raise SystemExit("Cannot locate safe insertion point for camera builder.")
game = game.replace(insert_at, function + "\n" + insert_at, 1)

# Extend the monitor with an eleventh physical camera inside the detached generator shed.
game = game.replace("wrapi(camera_channel + step - 1, 0, 10)", "wrapi(camera_channel + step - 1, 0, 11)")
old_names = 'var names := ["РЕСЕПШЕН", "ПОСТ ОХРАНЫ", "АРХИВ", "СЕРВЕРНАЯ", "БУХГАЛТЕРИЯ", "КАБИНЕТ ДИРЕКТОРА", "СКЛАД", "КОРИДОР", "ЛИФТ", "КОМНАТА 404"]'
new_names = 'var names := ["РЕСЕПШЕН", "ПОСТ ОХРАНЫ", "АРХИВ", "СЕРВЕРНАЯ", "БУХГАЛТЕРИЯ", "КАБИНЕТ ДИРЕКТОРА", "СКЛАД", "КОРИДОР", "ЛИФТ", "КОМНАТА 404", "ГЕНЕРАТОРНАЯ"]'
if old_names not in game:
    raise SystemExit("Cannot find CCTV channel names")
game = game.replace(old_names, new_names, 1)
old_camera = '\t\t[Vector3(0.0, 2.45, -12.5), Vector3(0.0, 1.0, -7.0)]'
new_camera = old_camera + ',\n\t\t[Vector3(0.0, 3.35, 52.8), Vector3(0.0, 1.0, 58.5)]'
if old_camera not in game:
    raise SystemExit("Cannot find final CCTV camera position")
game = game.replace(old_camera, new_camera, 1)

game_path.write_text(game, encoding="utf-8")
print("Installed eleven physical CCTV mounts and connected each monitor channel to its placed camera.")
