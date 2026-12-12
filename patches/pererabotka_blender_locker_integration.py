from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "scripts/game.gd"
s = path.read_text(encoding="utf-8")
if "BLENDER_LOCKER_MODEL_V1" in s:
    print("Blender locker model integration already applied.")
    raise SystemExit(0)

old = '''\t_box_mesh(locker, Vector3(0.82, 1.9, 1.62), Vector3.ZERO, steel, false)
\t_box_mesh(locker, Vector3(0.045, 1.78, 1.48), Vector3(-0.435, 0.0, 0.0), blue, false)
\t_box_mesh(locker, Vector3(0.025, 1.62, 0.035), Vector3(-0.465, 0.0, -0.57), brass, false)
\t_box_mesh(locker, Vector3(0.025, 1.62, 0.035), Vector3(-0.465, 0.0, 0.57), brass, false)
\tfor y in [0.55, 0.78, 1.0, 1.22, 1.44]:
\t\t_box_mesh(locker, Vector3(0.025, 0.025, 0.78), Vector3(-0.47, y - 0.98, 0.0), steel, false)
\t_box_mesh(locker, Vector3(0.035, 0.12, 0.08), Vector3(-0.49, 0.02, 0.55), brass, false)
\t_box_mesh(locker, Vector3(0.03, 0.06, 0.32), Vector3(-0.49, 0.70, 0.0), brass, false)
\t_box_mesh(locker, Vector3(0.03, 0.06, 0.32), Vector3(-0.49, 0.82, 0.0), brass, false)
\tvar plate := Label3D.new()
\tplate.text = "H-%02d" % (index + 1)
\tplate.position = Vector3(-0.49, 0.63, -0.40)
\tplate.rotation.y = -PI * 0.5
\tplate.font_size = 30
\tplate.pixel_size = 0.0018
\tplate.modulate = Color("d5c7a2")
\tlocker.add_child(plate)'''
new = '''\t# BLENDER_LOCKER_MODEL_V1: full steel carcass, inset door, vents, fasteners and handle.
\tvar locker_scene := load("res://models/props/locker.glb") as PackedScene
\tif locker_scene == null:
\t\tpush_error("Blender locker GLB is missing")
\telse:
\t\tvar locker_visual := locker_scene.instantiate() as Node3D
\t\tlocker_visual.rotation.y = PI * 0.5
\t\tlocker.add_child(locker_visual)'''
if s.count(old) != 1:
    raise SystemExit(f"Locker visual source block expected once, found {s.count(old)}")
s = s.replace(old, new, 1)
path.write_text(s, encoding="utf-8")
print("Replaced six procedural locker shells with the Blender-authored steel locker model.")
