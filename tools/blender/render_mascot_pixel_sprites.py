#!/usr/bin/env python3
"""Bake Blender character animation into transparent pixel sprite atlases."""
import argparse, os, sys, tempfile
from pathlib import Path
import bpy
from mathutils import Vector
from PIL import Image

CHARACTERS = ("bublik", "miss_murr", "madam_saldo", "ping", "hopper")
ACTIONS = ("idle", "walk", "chase")
W, H, FRAMES = 128, 192, 8

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)

def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def setup():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    cam_data = bpy.data.cameras.new("PixelSpriteCamera")
    cam = bpy.data.objects.new("PixelSpriteCamera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 3.2
    cam.location = (0, -6.5, 1.55)
    look_at(cam, (0, 0, 1.42))
    world = bpy.data.worlds.new("PixelSpriteWorld")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.18, 0.20, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    for name, loc, energy, size in (("Key", (-3.5,-4.5,5), 520, 4), ("Rim", (2.5,1.8,3.5), 360, 3)):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.shape, data.size = energy, "DISK", size
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = loc
        look_at(obj, (0,0,1.3))

def choose_action(actions, name):
    key = name.lower()
    found = next((a for a in actions if key in a.name.lower()), None)
    if found: return found
    if key == "chase":
        return next((a for a in actions if any(k in a.name.lower() for k in ("run","attack"))), None)
    if key == "walk":
        return next((a for a in actions if any(k in a.name.lower() for k in ("move","run"))), None)
    return actions[0] if actions else None

def render_character(src, dst):
    clear_scene()
    setup()
    bpy.ops.import_scene.gltf(filepath=str(src))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes: raise RuntimeError(f"No mesh in {src}")
    corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    low = Vector((min(v.x for v in corners), min(v.y for v in corners), min(v.z for v in corners)))
    high = Vector((max(v.x for v in corners), max(v.y for v in corners), max(v.z for v in corners)))
    center = (low + high) * 0.5
    height = max(0.1, high.z-low.z)
    roots = [o for o in bpy.context.scene.objects if o.parent is None and o.type not in {"CAMERA","LIGHT"}]
    for root in roots:
        root.location.x -= center.x
        root.location.y -= center.y
        root.location.z -= low.z
    bpy.context.view_layer.update()
    cam = bpy.context.scene.camera
    cam.data.ortho_scale = max(2.65, min(3.9, height*1.24))
    cam.location.z = max(1.25, height*0.58)
    look_at(cam, (0,0,height*0.52))
    actions = list(bpy.data.actions)
    atlas = Image.new("RGBA", (W*FRAMES, H*len(ACTIONS)), (0,0,0,0))
    with tempfile.TemporaryDirectory(prefix="pererabotka_sprite_") as tmp:
        for row, action_name in enumerate(ACTIONS):
            action = choose_action(actions, action_name)
            if action:
                for arm in [o for o in bpy.context.scene.objects if o.type=="ARMATURE"]:
                    arm.animation_data_create()
                    arm.animation_data.action = action
                start, end = int(action.frame_range[0]), int(action.frame_range[1])
            else:
                start, end = 1, 8
            span = max(1, end-start)
            for col in range(FRAMES):
                bpy.context.scene.frame_set(int(round(start + span*col/FRAMES)))
                bpy.context.view_layer.update()
                frame_path = os.path.join(tmp, f"{row}_{col}.png")
                bpy.context.scene.render.filepath = frame_path
                bpy.ops.render.render(write_still=True)
                img = Image.open(frame_path).convert("RGBA")
                alpha = img.getchannel("A")
                rgb = img.convert("RGB").quantize(colors=36, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB")
                rgb.putalpha(alpha)
                atlas.alpha_composite(rgb, (col*W, row*H))
    dst.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(dst, optimize=True)
    print(f"PIXEL_SPRITE_OK {src.stem}: {dst} ({W*FRAMES}x{H*3})")

def main():
    argsv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--models", required=True); p.add_argument("--output", required=True)
    a = p.parse_args(argsv)
    model_dir, out_dir = Path(a.models), Path(a.output)
    missing=[]
    for name in CHARACTERS:
        src=model_dir/f"{name}.glb"
        if not src.is_file(): missing.append(str(src)); continue
        render_character(src, out_dir/f"{name}.png")
    if missing: raise SystemExit("Missing mascot models: "+", ".join(missing))
    print("All five 8x3 pixel sprite atlases generated.")

if __name__ == "__main__": main()
