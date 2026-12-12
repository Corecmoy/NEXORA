import bpy
import math
import os
import sys
from mathutils import Vector

def arg_after(flag, default):
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    return argv[argv.index(flag)+1] if flag in argv and argv.index(flag)+1 < len(argv) else default

models_dir = arg_after("--models", "")
output_dir = arg_after("--output", "")
os.makedirs(output_dir, exist_ok=True)
names = ["bublik", "miss_murr", "madam_saldo", "ping", "hopper"]

for name in names:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source = os.path.join(models_dir, "characters", name + ".glb")
    if not os.path.isfile(source):
        raise RuntimeError("Missing mascot GLB: " + source)
    bpy.ops.import_scene.gltf(filepath=source)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("No mesh geometry in " + source)
    corners = []
    for obj in meshes:
        for corner in obj.bound_box:
            corners.append(obj.matrix_world @ Vector(corner))
    lo = Vector((min(v.x for v in corners), min(v.y for v in corners), min(v.z for v in corners)))
    hi = Vector((max(v.x for v in corners), max(v.y for v in corners), max(v.z for v in corners)))
    center = (lo + hi) * 0.5
    width = max(hi.x-lo.x, 0.8)
    height = max(hi.z-lo.z, 1.0)
    depth = max(hi.y-lo.y, 0.8)

    scene = bpy.context.scene
    # CI may provide Blender 3.x or 4.x; choose an engine supported by this build.
    available_engines = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
    if "BLENDER_EEVEE_NEXT" in available_engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in available_engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 320
    scene.render.resolution_y = 384
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.render.image_settings.color_depth = "8"
    available_transforms = {item.name for item in scene.view_settings.bl_rna.properties["view_transform"].enum_items}
    # Blender 3.0's minimal CI build exposes only Standard. Never select
    # a guessed fallback: assigning an unsupported enum aborts the whole APK job.
    view_transform = next((name for name in ("AgX", "Filmic", "Standard") if name in available_transforms), None)
    if view_transform is not None:
        scene.view_settings.view_transform = view_transform
    else:
        print("No selectable view transform; keeping Blender default.")
    scene.render.resolution_percentage = 100

    world = bpy.data.worlds.new("MascotWorld") if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.12,0.14,0.16,1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.22

    cam_data = bpy.data.cameras.new("SpriteCamera")
    cam = bpy.data.objects.new("SpriteCamera", cam_data)
    scene.collection.objects.link(cam)
    cam.location = center + Vector((width*0.16, -max(width, height)*2.8, height*0.06))
    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max(width*1.35, height*1.18)
    scene.camera = cam

    def area_light(name, offset, power, size, color):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = power
        data.shape = "DISK"
        data.size = size
        data.color = color
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = center + Vector(offset)
        obj.rotation_euler = (center-obj.location).to_track_quat("-Z","Y").to_euler()
    area_light("Key", (-4,-5,5), 650, 4.0, (1.0,0.82,0.68))
    area_light("Rim", (3,2,4), 900, 3.0, (0.48,0.62,0.78))
    area_light("Fill", (4,-3,0.5), 220, 3.0, (0.75,0.78,0.72))

    scene.render.filepath = os.path.join(output_dir, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("Rendered mascot sprite:", name, "bounds", tuple(lo), tuple(hi))
