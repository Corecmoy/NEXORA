from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "scripts/game.gd"
s = path.read_text(encoding="utf-8")
if "BLENDER_PARK_PROPS_V1" in s:
    print("Blender park prop integration already applied.")
    raise SystemExit(0)

def once(source, old, new, label):
    n = source.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected exactly one source anchor, found {n}")
    return source.replace(old, new, 1)

helper = r'''func _spawn_blender_prop(parent: Node3D, model_name: String, at: Vector3, yaw := 0.0) -> Node3D:
	var packed := load("res://models/props/" + model_name + ".glb") as PackedScene
	if packed == null:
		push_error("Missing Blender prop model: " + model_name)
		return null
	var instance := packed.instantiate() as Node3D
	if instance == null:
		push_error("Blender prop root is not Node3D: " + model_name)
		return null
	instance.position = at
	instance.rotation.y = yaw
	parent.add_child(instance)
	return instance

'''
s = once(s, "func _build_park_dressing() -> void:\n", helper + "func _build_park_dressing() -> void:\n", "Blender prop loader")

old_swing = '''\tpark_swing_root = Node3D.new()
\tpark_swing_root.position = Vector3(8.0, 2.72, 1.5)
\tpark_root.add_child(park_swing_root)
\tfor side in [-0.38, 0.38]:
\t\tvar chain := _park_cylinder(park_swing_root, 0.018, 1.42, Vector3(side, -0.72, 0), fence_mat)
\t\tchain.rotation.z = PI * 0.5
\t_park_box(park_swing_root, Vector3(0.92, 0.12, 0.42), Vector3(0, -1.48, 0), worn_wood)
\t_park_box(park_swing_root, Vector3(0.08, 0.36, 0.42), Vector3(-0.42, -1.26, 0), rust)
\t_park_box(park_swing_root, Vector3(0.08, 0.36, 0.42), Vector3(0.42, -1.26, 0), rust)'''
new_swing = '''\tpark_swing_root = _spawn_blender_prop(park_root, "park_swing", Vector3(8.0, 2.72, 1.5))'''
s = once(s, old_swing, new_swing, "animated Blender swing seat")

old_bench = '''\t_park_box(park_root, Vector3(2.25, 0.12, 0.48), Vector3(-10.0, 0.62, 2.8), worn_wood)
\t_park_box(park_root, Vector3(2.25, 0.13, 0.16), Vector3(-10.0, 1.02, 3.0), worn_wood)
\tfor x in [-10.8, -9.2]:
\t\t_park_box(park_root, Vector3(0.12, 0.72, 0.12), Vector3(x, 0.34, 2.8), fence_mat)'''
new_bench = '''\t_spawn_blender_prop(park_root, "park_bench", Vector3(-10.0, 0.0, 2.8), PI)'''
s = once(s, old_bench, new_bench, "Blender park bench")

old_bin = '''\t_park_cylinder(park_root, 0.25, 0.72, Vector3(3.6, 0.36, 6.1), rust)
\t_park_cylinder(park_root, 0.27, 0.06, Vector3(3.6, 0.75, 6.1), fence_mat)'''
new_bin = '''\t_spawn_blender_prop(park_root, "waste_bin", Vector3(3.6, 0.0, 6.1))'''
s = once(s, old_bin, new_bin, "Blender park waste bin")

s = s.replace("# HOPPER_PARK_DRESSING_V1: separate outdoor set dressing, kept low-poly for mobile.",
              "# HOPPER_PARK_DRESSING_V1 + BLENDER_PARK_PROPS_V1: Blender swing seat, bench and bin; fixed park frame and fence remain lightweight.")
path.write_text(s, encoding="utf-8")
print("Replaced park swing seat, bench and waste bin with Blender-authored GLB models.")
