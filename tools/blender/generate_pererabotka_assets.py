"""Build original PERERABOTKA production meshes in Blender and export GLB assets.
Run with: blender --background --python tools/blender/generate_pererabotka_assets.py -- --output PROJECT_DIR/models
"""
import bpy
import math
import os
import sys
from mathutils import Vector

def arg_after(flag, default):
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return args[args.index(flag) + 1] if flag in args else default

OUT = os.path.abspath(arg_after("--output", "models"))
os.makedirs(os.path.join(OUT, "characters"), exist_ok=True)
os.makedirs(os.path.join(OUT, "props"), exist_ok=True)

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    # Actions from the previous exported character must not leak into the next GLB
    # or receive Blender's .001/.002 suffixes.
    for action in list(bpy.data.actions):
        action.use_fake_user = False
        bpy.data.actions.remove(action)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.armatures):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

def mat(name, color, metallic=0.0, rough=0.65):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    return m

SKIN = mat("Skin | warm natural", (0.53, 0.34, 0.25), 0.0, 0.78)
SKIN_LIGHT = mat("Skin | highlights", (0.67, 0.47, 0.36), 0.0, 0.74)
HAIR_DARK = mat("Hair | deep brown", (0.075, 0.047, 0.034), 0.0, 0.92)
HAIR_LIGHT = mat("Hair | chestnut", (0.19, 0.105, 0.055), 0.0, 0.86)
EYE_WHITE = mat("Eyes | ivory", (0.82, 0.78, 0.68), 0.0, 0.34)
EYE_DARK = mat("Eyes | dark glass", (0.018, 0.025, 0.028), 0.12, 0.18)
METAL = mat("Endoskeleton | aged steel", (0.31, 0.35, 0.34), 0.82, 0.32)
DARK_METAL = mat("Endoskeleton | graphite", (0.045, 0.055, 0.057), 0.72, 0.44)
RUBBER = mat("Rubber | matte black", (0.018, 0.022, 0.023), 0.0, 0.96)
IVORY = mat("Paint | aged ivory", (0.66, 0.61, 0.51), 0.04, 0.82)
RED = mat("Paint | faded warning red", (0.38, 0.075, 0.052), 0.08, 0.76)
GOLD = mat("Hardware | tarnished brass", (0.42, 0.29, 0.12), 0.7, 0.42)
BLUE = mat("Uniform | faded blue", (0.075, 0.13, 0.17), 0.0, 0.9)
GREEN = mat("Uniform | service green", (0.16, 0.20, 0.16), 0.0, 0.9)
FABRIC = mat("Fabric | dusty charcoal", (0.12, 0.12, 0.105), 0.0, 0.96)
WHITE = mat("Paint | dirty cream", (0.72, 0.69, 0.59), 0.0, 0.86)
GLASS = mat("Glass | smoked", (0.035, 0.085, 0.09), 0.35, 0.18)
WOOD = mat("Wood | old varnish", (0.20, 0.12, 0.07), 0.0, 0.82)

def finish(obj, name, material, bevel=0.0, smooth=True):
    obj.name = name
    if material:
        obj.data.materials.append(material)
    if obj.type == "MESH":
        if smooth:
            for poly in obj.data.polygons:
                poly.use_smooth = True
        if bevel:
            mod = obj.modifiers.new("Soft manufactured edges", "BEVEL")
            mod.width = bevel
            mod.segments = 3
            mod.limit_method = "ANGLE"
            # Blender 3.0 requires Auto Smooth for Weighted Normal to evaluate.
            if hasattr(obj.data, "use_auto_smooth"):
                obj.data.use_auto_smooth = True
            mod2 = obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def sphere(name, loc, scale, material, bone=None, seg=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, name, material)

def cube(name, loc, scale, material, bevel=0.035, bone=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, name, material, bevel, False)

def cyl(name, loc, radius, depth, material, rotation=(0,0,0), bone=None, vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rotation)
    return finish(bpy.context.object, name, material, 0.012)

def torus(name, loc, major, minor, material, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=32, minor_segments=10, location=loc, rotation=rotation)
    return finish(bpy.context.object, name, material)

def capsule(name, a, b, radius, material):
    av, bv = Vector(a), Vector(b)
    mid = (av + bv) * 0.5
    direction = bv - av
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=mid)
    o = bpy.context.object
    o.scale = (radius, radius, direction.length * 0.5 + radius)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = direction.to_track_quat("Z", "Y")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, name, material)

def loft(name, rings, material, bevel=0.015):
    # Each ring: (z, rx, ry, center_x, center_y). Creates a closed quad loft.
    verts, faces = [], []
    n = 20
    for z, rx, ry, cx, cy in rings:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((cx + math.cos(a)*rx, cy + math.sin(a)*ry, z))
    for r in range(len(rings)-1):
        for i in range(n):
            a = r*n+i
            b = r*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(n-1,-1,-1)))
    faces.append(tuple((len(rings)-1)*n+i for i in range(n)))
    mesh = bpy.data.meshes.new(name+"Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return finish(obj, name, material, bevel)

def create_rig(prefix):
    arm_data = bpy.data.armatures.new(prefix+" | skeleton")
    rig = bpy.data.objects.new(prefix+" | rig", arm_data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = {
        "Root": ((0,0,0.05),(0,0,0.35),None),
        "Pelvis": ((0,0,0.78),(0,0,1.02),"Root"),
        "Spine": ((0,0,1.02),(0,0,1.52),"Pelvis"),
        "Neck": ((0,0,1.52),(0,0,1.72),"Spine"),
        "Head": ((0,0,1.72),(0,0,2.12),"Neck"),
        "UpperArm.L": ((0.28,0,1.48),(0.52,0,1.18),"Spine"),
        "Forearm.L": ((0.52,0,1.18),(0.49,0,0.90),"UpperArm.L"),
        "Hand.L": ((0.49,0,0.90),(0.49,-0.02,0.76),"Forearm.L"),
        "UpperArm.R": ((-0.28,0,1.48),(-0.52,0,1.18),"Spine"),
        "Forearm.R": ((-0.52,0,1.18),(-0.49,0,0.90),"UpperArm.R"),
        "Hand.R": ((-0.49,0,0.90),(-0.49,-0.02,0.76),"Forearm.R"),
        "Thigh.L": ((0.15,0,0.88),(0.16,0,0.48),"Pelvis"),
        "Shin.L": ((0.16,0,0.48),(0.16,0,0.12),"Thigh.L"),
        "Foot.L": ((0.16,0,0.12),(0.16,-0.22,0.08),"Shin.L"),
        "Thigh.R": ((-0.15,0,0.88),(-0.16,0,0.48),"Pelvis"),
        "Shin.R": ((-0.16,0,0.48),(-0.16,0,0.12),"Thigh.R"),
        "Foot.R": ((-0.16,0,0.12),(-0.16,-0.22,0.08),"Shin.R"),
    }
    for name,(head,tail,parent) in bones.items():
        b = arm_data.edit_bones.new(name)
        b.head, b.tail = head, tail
        if parent:
            b.parent = arm_data.edit_bones[parent]
            b.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.show_in_front = True
    rig.select_set(False)
    return rig

def bind(obj, rig, bone):
    if not bone or obj.type != "MESH":
        return obj
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    mod = obj.modifiers.new("Character skeleton", "ARMATURE")
    mod.object = rig
    obj.parent = rig
    return obj

def add_part(rig, fn, *args, bone=None, **kwargs):
    obj = fn(*args, **kwargs)
    if bone:
        bind(obj, rig, bone)
    return obj

def animate_rig(rig, prefix):
    specs = {
      "idle": ([(1,0.0),(12,0.035),(24,0.0),(36,-0.025),(48,0.0)], 48),
      "walk": ([(1,-0.36),(7,0.0),(13,0.36),(19,0.0),(25,-0.36)], 25),
      "chase": ([(1,-0.62),(6,0.0),(11,0.62),(16,0.0),(21,-0.62)], 21),
      "jumpscare": ([(1,0.0),(5,-0.32),(10,0.18),(16,-0.08)], 16),
    }
    for action_name,(keys,end_frame) in specs.items():
        rig.animation_data_create()
        rig.animation_data.action = bpy.data.actions.new(name=action_name)
        bpy.ops.object.select_all(action="DESELECT")
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="POSE")
        for p in rig.pose.bones:
            p.rotation_mode = "XYZ"
        for frame, swing in keys:
            bpy.context.scene.frame_set(frame)
            for name in ("Spine","Head"):
                p = rig.pose.bones.get(name)
                if p:
                    p.rotation_euler[0] = swing * (0.25 if name == "Head" else 0.18)
                    p.rotation_euler[2] = math.sin(frame*0.22) * (0.05 if name=="Head" else 0.025)
                    p.keyframe_insert(data_path="rotation_euler", frame=frame, group=name)
            for side, sign in (("L",1),("R",-1)):
                arm = rig.pose.bones.get("UpperArm."+side)
                fore = rig.pose.bones.get("Forearm."+side)
                thigh = rig.pose.bones.get("Thigh."+side)
                shin = rig.pose.bones.get("Shin."+side)
                if arm:
                    arm.rotation_euler[0] = (0.15 if action_name=="idle" else swing*sign)
                    arm.rotation_euler[1] = 0.0
                    arm.rotation_euler[2] = (0.10 if action_name=="jumpscare" else 0.0)
                    arm.keyframe_insert(data_path="rotation_euler", frame=frame, group=arm.name)
                if fore:
                    fore.rotation_euler[0] = -0.12 if action_name=="idle" else abs(swing)*0.45
                    fore.keyframe_insert(data_path="rotation_euler", frame=frame, group=fore.name)
                if thigh:
                    thigh.rotation_euler[0] = 0.0 if action_name=="idle" else -swing*sign*0.75
                    thigh.keyframe_insert(data_path="rotation_euler", frame=frame, group=thigh.name)
                if shin:
                    shin.rotation_euler[0] = max(0.0, swing*sign)*0.55
                    shin.keyframe_insert(data_path="rotation_euler", frame=frame, group=shin.name)
        bpy.ops.object.mode_set(mode="OBJECT")
        action = rig.animation_data.action
        if action:
            action.name = action_name
            action.use_fake_user = True
    bpy.context.scene.frame_set(1)

def join_rig_meshes():
    rigs = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    for rig in rigs:
        for bone in rig.data.bones:
            candidates = [
                obj for obj in bpy.context.scene.objects
                if obj.type == "MESH" and obj.parent == rig
                and any(group.name == bone.name for group in obj.vertex_groups)
            ]
            if len(candidates) < 2:
                continue
            bpy.ops.object.select_all(action="DESELECT")
            for obj in candidates:
                obj.select_set(True)
                bpy.context.view_layer.objects.active = obj
                for modifier in list(obj.modifiers):
                    if modifier.type != "ARMATURE":
                        bpy.ops.object.modifier_apply(modifier=modifier.name)
            bpy.context.view_layer.objects.active = candidates[0]
            bpy.ops.object.join()
            bpy.context.view_layer.objects.active.name = "Skinned_" + bone.name.replace(".", "_")
    bpy.ops.object.select_all(action="DESELECT")

def export_selected(path):
    join_rig_meshes()
    bpy.ops.object.select_all(action="SELECT")
    selected = bpy.context.selected_objects
    rigs = [obj for obj in selected if obj.type == "ARMATURE"]
    bpy.context.view_layer.objects.active = rigs[0] if rigs else selected[0]
    # Blender's bundled glTF exporter API differs between distro releases.
    # Build kwargs from the operator's registered RNA properties so CI does not
    # fail when an optional newer flag is unavailable.
    available = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    options = {
        "filepath": path,
        "export_format": "GLB",
        "use_selection": True,
        "export_animations": True,
        "export_skins": True,
        "export_materials": "EXPORT",
    }
    if "export_animation_mode" in available:
        options["export_animation_mode"] = "ACTIONS"
    if "export_apply" in available:
        options["export_apply"] = True
    if "export_animation_mode" not in available and "export_nla_strips" in available:
        # Blender 3.0's bundled exporter predates ACTIONS mode. Convert each
        # authored action into its own NLA strip so all four clips survive GLB.
        for obj in selected:
            if obj.animation_data is None:
                continue
            active_action = obj.animation_data.action
            if obj.type == "ARMATURE":
                obj.animation_data.action = None
                for action_name in ("idle", "walk", "chase", "jumpscare"):
                    action = bpy.data.actions.get(action_name)
                    if action is None:
                        continue
                    track = obj.animation_data.nla_tracks.new()
                    track.name = action_name
                    track.strips.new(action_name, int(action.frame_range[0]), action)
            elif active_action is not None:
                track = obj.animation_data.nla_tracks.new()
                track.name = active_action.name
                track.strips.new(active_action.name, int(active_action.frame_range[0]), active_action)
                obj.animation_data.action = None
        options["export_nla_strips"] = True
    bpy.ops.export_scene.gltf(**options)
    bpy.ops.object.select_all(action="DESELECT")

def character_human(name, female=False):
    clear_scene()
    rig = create_rig(name)
    if name == "Player":
        coat = FABRIC
        trousers = DARK_METAL
    else:
        coat = BLUE if not female else GREEN
        trousers = FABRIC if not female else WOOD
    # Tailored torso and waist with anatomical taper.
    add_part(rig, loft, "Jacket torso", [(0.92,0.24,0.15,0,0),(1.12,0.31,0.17,0,0),(1.42,0.37,0.17,0,0),(1.56,0.30,0.14,0,0)], coat, bone="Spine")
    add_part(rig, loft, "Trouser waist", [(0.78,0.23,0.15,0,0),(0.98,0.25,0.16,0,0)], trousers, bone="Pelvis")
    for side, suffix in ((1,"L"),(-1,"R")):
        add_part(rig, capsule, "Upper leg "+suffix, (side*0.15,0,0.87),(side*0.16,0,0.49),0.125,trousers,bone="Thigh."+suffix)
        add_part(rig, capsule, "Lower leg "+suffix, (side*0.16,0,0.49),(side*0.16,0,0.13),0.095,trousers,bone="Shin."+suffix)
        add_part(rig, cube, "Leather shoe "+suffix, (side*0.16,-0.105,0.095),(0.22,0.38,0.16),RUBBER,0.055,bone="Foot."+suffix)
        add_part(rig, sphere, "Shoe cap "+suffix,(side*0.16,-0.25,0.13),(0.105,0.12,0.065),WOOD,bone="Foot."+suffix)
        add_part(rig, capsule, "Upper sleeve "+suffix,(side*0.30,0,1.48),(side*0.52,0,1.18),0.12,coat,bone="UpperArm."+suffix)
        add_part(rig, sphere, "Elbow joint "+suffix,(side*0.52,0,1.18),(0.105,0.105,0.105),METAL,bone="Forearm."+suffix)
        add_part(rig, capsule, "Lower sleeve "+suffix,(side*0.52,0,1.18),(side*0.49,-0.01,0.90),0.085,coat,bone="Forearm."+suffix)
        add_part(rig, sphere, "Hand "+suffix,(side*0.49,-0.02,0.82),(0.075,0.055,0.095),SKIN,bone="Hand."+suffix)
        for f in range(4):
            x=side*(0.45+f*0.024)
            add_part(rig,capsule,"Finger %s %d"%(suffix,f),(x,-0.035,0.80),(x,-0.045,0.735),0.014,SKIN,bone="Hand."+suffix)
        add_part(rig, sphere, "Shoulder seam "+suffix,(side*0.31,0,1.48),(0.16,0.16,0.16),coat,bone="Spine")
    add_part(rig, capsule, "Neck",(0,0,1.53),(0,0,1.77),0.085,SKIN,bone="Neck")
    add_part(rig, sphere, "Head",(0,-0.015,1.91),(0.205,0.18,0.25),SKIN,bone="Head")
    add_part(rig, sphere, "Ear_L",(0.205,0,1.91),(0.045,0.055,0.07),SKIN_LIGHT,bone="Head")
    add_part(rig, sphere, "Ear_R",(-0.205,0,1.91),(0.045,0.055,0.07),SKIN_LIGHT,bone="Head")
    hair = HAIR_DARK if not female else HAIR_LIGHT
    add_part(rig, sphere, "Hair cap",(0,0.005,2.095),(0.212,0.185,0.105),hair,bone="Head")
    if female:
        for side in (-1,1):
            add_part(rig,capsule,"Hair lock "+str(side),(side*0.17,0.005,2.02),(side*0.19,0.02,1.78),0.06,hair,bone="Head")
    else:
        add_part(rig,cube,"Side-part hair",(0.04,0.01,2.13),(0.25,0.18,0.06),hair,0.035,bone="Head")
    if name == "Player":
        # Distinct night-shift protagonist: worn charcoal hooded work jacket,
        # reinforced cuffs, utility belt and a practical shoulder strap.
        add_part(rig, capsule, "Raised hood rear",
                 (-0.01, 0.075, 1.57), (-0.01, 0.12, 1.98),
                 0.19, DARK_METAL, bone="Head")
        add_part(rig, cube, "Hood opening shadow", (0, -0.145, 1.91),
                 (0.28, 0.025, 0.22), HAIR_DARK, 0.025, bone="Head")
        add_part(rig, capsule, "Diagonal utility strap",
                 (-0.22, -0.17, 1.48), (0.22, -0.17, 1.08),
                 0.035, GOLD, bone="Spine")
        add_part(rig, cube, "Utility belt", (0, -0.015, 0.91),
                 (0.50, 0.34, 0.075), DARK_METAL, 0.025, bone="Pelvis")
        add_part(rig, cube, "Shift ID badge", (0.19, -0.205, 1.31),
                 (0.105, 0.025, 0.14), IVORY, 0.012, bone="Spine")
        for side in (-1, 1):
            add_part(rig, cube, "Reinforced cuff " + str(side),
                     (side * 0.49, -0.015, 0.92), (0.18, 0.17, 0.075),
                     DARK_METAL, 0.018, bone="Forearm." + ("L" if side > 0 else "R"))
    for side,suffix in ((1,"L"),(-1,"R")):
        add_part(rig,sphere,"Eye white "+suffix,(side*0.078,-0.177,1.95),(0.043,0.025,0.025),EYE_WHITE,bone="Head")
        add_part(rig,sphere,"Eye pupil "+suffix,(side*0.078,-0.2,1.95),(0.018,0.012,0.019),EYE_DARK,bone="Head")
        add_part(rig,capsule,"Eyebrow "+suffix,(side*0.045,-0.18,2.005),(side*0.12,-0.17,2.01),0.012,hair,bone="Head")
    add_part(rig,sphere,"Nose",(0,-0.20,1.89),(0.028,0.035,0.04),SKIN_LIGHT,bone="Head")
    add_part(rig,cube,"Mouth",(0,-0.194,1.835),(0.07,0.012,0.014),HAIR_DARK,0.005,bone="Head")
    # Lapels, buttons, badge and belt make each human read as a real employee.
    add_part(rig,cube,"Left lapel",(0.105,-0.16,1.48),(0.12,0.035,0.22),coat,0.018,bone="Spine")
    add_part(rig,cube,"Right lapel",(-0.105,-0.16,1.48),(0.12,0.035,0.22),coat,0.018,bone="Spine")
    for i in range(4):
        add_part(rig,sphere,"Jacket button %d"%i,(0,-0.178,1.08+i*0.105),(0.018,0.012,0.018),GOLD,bone="Spine")
    add_part(rig,cube,"Employee badge",(0.21,-0.18,1.34),(0.095,0.022,0.12),GOLD,0.012,bone="Spine")
    if not female:
        add_part(rig,cube,"Supervisor tie",(0,-0.19,1.36),(0.075,0.025,0.31),RED,0.018,bone="Spine")
    else:
        add_part(rig,cube,"Collar",(0,-0.17,1.55),(0.28,0.035,0.09),WHITE,0.018,bone="Spine")
    # Adult human proportions and restrained facial planes; avoid mascot-like faces.
    for side, suffix in ((1, "L"), (-1, "R")):
        add_part(rig, loft, "Natural cheekbone " + suffix, [
            (1.86, 0.045, 0.035, side * 0.105, -0.16),
            (1.91, 0.075, 0.045, side * 0.105, -0.16),
            (1.96, 0.05, 0.035, side * 0.105, -0.15)
        ], SKIN_LIGHT, bone="Head")
        add_part(rig, capsule, "Brow ridge " + suffix,
                 (side * 0.035, -0.183, 2.005), (side * 0.13, -0.17, 2.015),
                 0.022, hair, bone="Head")
    add_part(rig, loft, "Nose bridge", [
        (1.86, 0.022, 0.025, 0, -0.205),
        (1.91, 0.027, 0.035, 0, -0.22),
        (1.96, 0.018, 0.022, 0, -0.19)
    ], SKIN, bone="Head")
    add_part(rig, capsule, "Jawline", (-0.13, -0.105, 1.82), (0.13, -0.105, 1.82),
             0.045, SKIN, bone="Head")
    animate_rig(rig,name)
    export_selected(os.path.join(OUT,"characters",name.lower()+".glb"))


def hopper_human_costume():
    """Hopper: an adult human trapped inside a damaged rabbit mascot suit.
    This is deliberately a human silhouette, not an animatronic rabbit.
    """
    clear_scene()
    rig = create_rig("Hopper")
    suit = mat("Hopper | filthy ash-grey mascot fabric", (0.31, 0.29, 0.25), 0.0, 0.98)
    suit_dark = mat("Hopper | damp fabric shadow", (0.105, 0.095, 0.082), 0.0, 1.0)
    seam = mat("Hopper | exposed torn backing", (0.16, 0.105, 0.085), 0.0, 0.95)
    bone = mat("Hopper | old costume hardware", (0.20, 0.22, 0.21), 0.78, 0.58)
    mask = mat("Hopper | cracked rabbit mask", (0.39, 0.36, 0.30), 0.03, 0.93)
    inner = mat("Hopper | stained ear lining", (0.20, 0.105, 0.09), 0.0, 0.96)
    skin = mat("Hopper | human skin beneath mask", (0.35, 0.22, 0.17), 0.0, 0.9)
    void = mat("Hopper | empty eye cavities", (0.004, 0.006, 0.006), 0.0, 0.98)
    # Human torso, waist and limbs retain ordinary adult proportions.
    add_part(rig, loft, "Hopper | padded human torso", [
        (0.91,0.25,0.16,0,0),(1.10,0.32,0.18,0,0),
        (1.40,0.36,0.18,0,0),(1.55,0.29,0.15,0,0)
    ], suit, bone="Spine")
    add_part(rig, loft, "Hopper | worn trousers", [
        (0.76,0.23,0.15,0,0),(0.96,0.25,0.16,0,0)
    ], suit_dark, bone="Pelvis")
    for side, suf in ((1,"L"),(-1,"R")):
        add_part(rig, capsule, "Hopper | human thigh "+suf,(side*.15,0,.86),(side*.16,0,.49),.125,suit_dark,bone="Thigh."+suf)
        add_part(rig, capsule, "Hopper | human shin "+suf,(side*.16,0,.49),(side*.16,0,.13),.095,suit,bone="Shin."+suf)
        add_part(rig, cube, "Hopper | oversized worn shoe "+suf,(side*.16,-.13,.09),(.25,.42,.17),suit_dark,.05,bone="Foot."+suf)
        add_part(rig, capsule, "Hopper | padded upper sleeve "+suf,(side*.30,0,1.48),(side*.52,0,1.18),.13,suit,bone="UpperArm."+suf)
        add_part(rig, capsule, "Hopper | padded forearm "+suf,(side*.52,0,1.18),(side*.49,-.01,.90),.095,suit,bone="Forearm."+suf)
        add_part(rig, sphere, "Hopper | split glove "+suf,(side*.49,-.02,.82),(.085,.065,.09),suit_dark,bone="Hand."+suf)
        for j in range(4):
            x=side*(.45+j*.024)
            add_part(rig,capsule,"Hopper | exposed human finger %s %d"%(suf,j),(x,-.06,.80),(x,-.075,.735),.014,skin,bone="Hand."+suf)
        add_part(rig, sphere, "Hopper | shoulder seam "+suf,(side*.31,0,1.48),(.16,.16,.16),suit,bone="Spine")
    add_part(rig, capsule, "Hopper | exposed human neck",(0,0,1.53),(0,0,1.78),.085,skin,bone="Neck")
    # Human head remains behind the broken mascot face; one cheek and jaw show through.
    add_part(rig, sphere, "Hopper | human head inside mask",(0,-.015,1.92),(.205,.18,.25),skin,bone="Head")
    add_part(rig, loft, "Hopper | torn rabbit hood shell",[
        (1.78,.24,.20,0,-.015),(1.91,.29,.23,0,-.015),
        (2.12,.28,.22,0,-.005),(2.20,.20,.18,0,0)
    ],mask,bone="Head")
    # Deep, asymmetrical sockets with no cute glowing pupils.
    for side,suf in ((1,"L"),(-1,"R")):
        add_part(rig, sphere, "Hopper | black recessed eye "+suf,(side*.115,-.218,1.99),(.052,.018,.064),void,bone="Head")
        add_part(rig, loft, "Hopper | heavy broken brow "+suf,[
            (2.02,.08,.05,side*.12,-.22),(2.10,.12,.06,side*.12,-.20),(2.15,.08,.05,side*.12,-.17)
        ],suit_dark,bone="Head")
        add_part(rig, capsule, "Hopper | cheek crack "+suf,(side*.22,-.20,1.91),(side*.30,-.18,1.80),.012,seam,bone="Head")
        add_part(rig, cube, "Hopper | glove tear "+suf,(side*.52,-.082,.82),(.055,.014,.10),seam,.004,bone="Hand."+suf)
    # Broken muzzle hangs unevenly, exposing the human mouth and cheek.
    add_part(rig, cube, "Hopper | split muzzle left",(.085,-.245,1.84),(.17,.075,.105),mask,.025,bone="Head")
    add_part(rig, cube, "Hopper | missing muzzle backing",(-.10,-.248,1.83),(.13,.035,.075),seam,.012,bone="Head")
    add_part(rig, capsule, "Hopper | visible human jaw",(-.10,-.20,1.78),(.10,-.20,1.78),.045,skin,bone="Head")
    # One ear is torn and folded; the other rises too straight and tall.
    add_part(rig, loft, "Hopper | rigid right rabbit ear",[
        (2.12,.105,.07,-.17,.01),(2.35,.085,.055,-.18,.01),(2.62,.055,.04,-.20,.01),(2.76,.018,.025,-.22,.01)
    ],mask,bone="Head")
    add_part(rig, loft, "Hopper | stained inner ear",[
        (2.20,.045,.018,-.17,-.045),(2.42,.035,.018,-.18,-.045),(2.65,.018,.012,-.20,-.03)
    ],inner,bone="Head")
    add_part(rig, capsule, "Hopper | collapsed left ear strut",(.17,.01,2.20),(.42,.015,2.48),.045,bone,bone="Head")
    add_part(rig, cube, "Hopper | torn ear flap",(.34,-.025,2.34),(.13,.035,.28),suit,.025,bone="Head")
    # Hanging costume seams, repair stitches, buckles and old fabric patches.
    for side in (-1,1):
        for j in range(4):
            z=1.08+j*.13
            add_part(rig,cube,"Hopper | torn torso seam %s %d"%(side,j),(side*.30,-.165,z),(.045,.018,.012),seam,.003,bone="Spine")
    add_part(rig,cube,"Hopper | cracked employee tag",(.20,-.192,1.31),(.10,.018,.14),bone,.008,bone="Spine")
    add_part(rig,cube,"Hopper | dark chest stain",(0,-.184,1.18),(.16,.012,.22),suit_dark,.015,bone="Spine")
    animate_rig(rig,"Hopper")
    export_selected(os.path.join(OUT,"characters","hopper.glb"))

def add_production_horror_details(rig, name, shell):
    """Add a restrained, production-style horror pass to every mascot.
    Avoid toy-like eye proportions: recessed sockets, heavy brows, asymmetry,
    damaged seams, exposed fasteners and species-specific facial structure.
    """
    soot = mat(name + " | soot and cavity", (0.012, 0.016, 0.017), 0.08, 0.96)
    scar = mat(name + " | chipped undercoat", (0.19, 0.16, 0.13), 0.16, 0.88)
    worn_metal = mat(name + " | oxidized exposed metal", (0.22, 0.25, 0.24), 0.82, 0.48)
    eye_glass = mat(name + " | smoked eye glass", (0.025, 0.045, 0.044), 0.3, 0.16)
    # Deep brow planes visually hood the eyes. The asymmetric heights prevent
    # the face from reading as a friendly, symmetrical plush toy.
    for side, suffix in ((1, "L"), (-1, "R")):
        brow = add_part(rig, loft, "Heavy brow " + suffix, [
            (1.99, 0.105, 0.075, side * 0.145, -0.286),
            (2.075, 0.13, 0.07, side * 0.145, -0.275),
            (2.12, 0.095, 0.06, side * 0.145, -0.25)
        ], shell, bone="Head")
        # Narrow recessed eye lens, deliberately much smaller than the socket.
        add_part(rig, sphere, "Recessed eye lens " + suffix,
                 (side * 0.145, -0.318, 2.035 + (0.012 if side > 0 else -0.018)),
                 (0.031, 0.012, 0.044), eye_glass, bone="Head", seg=20, rings=12)
        add_part(rig, sphere, "Eye catchlight " + suffix,
                 (side * 0.151, -0.331, 2.049),
                 (0.006, 0.004, 0.008), IVORY, bone="Head", seg=12, rings=8)
        # Exposed cheek fasteners and recessed seams.
        add_part(rig, cyl, "Cheek fastener " + suffix,
                 (side * 0.285, -0.263, 1.91), 0.026, 0.018,
                 worn_metal, (math.pi / 2, 0, 0), bone="Head", vertices=12)
    # A segmented jaw with a shadow gap and sparse, irregular teeth.
    add_part(rig, cube, "Jaw shadow cavity", (0, -0.322, 1.765),
             (0.29, 0.018, 0.075), soot, 0.012, bone="Head")
    for i, x in enumerate((-0.105, -0.035, 0.045, 0.118)):
        height = (0.045, 0.028, 0.052, 0.035)[i]
        add_part(rig, cube, "Uneven worn tooth %02d" % i,
                 (x, -0.337, 1.775 - height * 0.24),
                 (0.026, 0.012, height), IVORY, 0.004, bone="Head")
    # Broken paint is modelled as small irregular chips, not bright decorative dots.
    for side in (-1, 1):
        for i in range(3):
            z = 1.15 + i * 0.16 + (0.035 if side > 0 else 0.0)
            x = side * (0.29 + (i % 2) * 0.055)
            chip = add_part(rig, cube, "Paint loss %s %d" % (side, i),
                            (x, -0.232, z), (0.055, 0.012, 0.018),
                            scar, 0.004, bone="Spine")
            chip.rotation_euler.z = side * (0.12 + i * 0.045)
    # Species-specific silhouette and facial treatment.
    if name == "Hopper":
        # A human is inside this rabbit costume. Reveal skin through a torn
        # neck seam and glove split; do not turn him into a robotic rabbit.
        add_part(rig, loft, "Human throat visible through torn costume", [
            (1.66, 0.075, 0.055, 0, -0.09),
            (1.76, 0.085, 0.06, 0, -0.085),
            (1.84, 0.07, 0.055, 0, -0.075)
        ], SKIN, bone="Neck")
        add_part(rig, cube, "Torn throat fabric left", (-0.11, -0.15, 1.72),
                 (0.12, 0.035, 0.20), shell, 0.012, bone="Neck")
        add_part(rig, cube, "Torn throat fabric right", (0.12, -0.15, 1.72),
                 (0.10, 0.035, 0.16), scar, 0.008, bone="Neck")
        # One ear is partly collapsed; the other is rigid and unnaturally straight.
        add_part(rig, capsule, "Collapsed rabbit ear inner strut",
                 (0.18, 0.015, 2.36), (0.40, 0.035, 2.67),
                 0.035, worn_metal, bone="Head")
        add_part(rig, cube, "Rabbit face torn seam", (0.21, -0.355, 1.96),
                 (0.025, 0.014, 0.29), scar, 0.006, bone="Head")
        # Human fingers are visible through damaged costume gloves.
        for side, suffix in ((1, "L"), (-1, "R")):
            add_part(rig, sphere, "Human knuckle through glove " + suffix,
                     (side * 0.54, -0.09, 0.79), (0.048, 0.025, 0.035),
                     SKIN, bone="Hand." + suffix)
        # No cute glowing red pupils: the eye cavities stay almost black.
    elif name == "Miss Murr":
        # Long angular feline cheek plates and one damaged ear.
        for side in (-1, 1):
            add_part(rig, loft, "Feline cheek plate %s" % side, [
                (1.78, 0.10, 0.075, side * 0.22, -0.22),
                (1.90, 0.16, 0.08, side * 0.22, -0.23),
                (2.00, 0.10, 0.065, side * 0.20, -0.20)
            ], shell, bone="Head")
        add_part(rig, capsule, "Exposed whisker root cable",
                 (-0.08, -0.31, 1.88), (-0.42, -0.30, 1.84),
                 0.012, worn_metal, bone="Head")
    elif name == "Bublik":
        # Sagging cheek pouches and a heavy lower jaw make the hamster shape
        # unsettling rather than cute; one pouch is visibly collapsed.
        add_part(rig, loft, "Sagging left cheek", [
            (1.73, 0.10, 0.07, 0.20, -0.24),
            (1.84, 0.17, 0.09, 0.21, -0.23),
            (1.94, 0.13, 0.08, 0.20, -0.21)
        ], scar, bone="Head")
        add_part(rig, cube, "Broken incisor shadow", (0, -0.33, 1.80),
                 (0.10, 0.02, 0.075), soot, 0.006, bone="Head")
    elif name == "Madam Saldo":
        # Narrow avian eye ridge, hooked beak tip and layered feather plates.
        add_part(rig, loft, "Hooked upper beak", [
            (1.82, 0.10, 0.08, 0, -0.30),
            (1.94, 0.13, 0.10, 0, -0.34),
            (2.02, 0.085, 0.07, 0, -0.34)
        ], GOLD, bone="Head")
        for i in range(4):
            side = -1 if i % 2 == 0 else 1
            add_part(rig, capsule, "Ragged feather barb %d" % i,
                     (side * (0.22 + i * 0.025), 0.02, 2.25),
                     (side * (0.34 + i * 0.025), 0.015, 2.53 - i * 0.045),
                     0.025, scar if i == 2 else shell, bone="Head")
    elif name == "Ping":
        # The display is recessed behind a thick hood; the beak is a hard
        # industrial wedge and the belly plating is split by a service seam.
        add_part(rig, cube, "Display hood", (0, -0.285, 2.04),
                 (0.70, 0.09, 0.57), DARK_METAL, 0.075, bone="Head")
        add_part(rig, cube, "Display black glass", (0, -0.338, 2.04),
                 (0.55, 0.018, 0.40), soot, 0.035, bone="Head")
        add_part(rig, cube, "Display scan fault", (0.08, -0.352, 1.99),
                 (0.24, 0.006, 0.012), RED, 0.002, bone="Head")
        add_part(rig, cube, "Chest split seam", (0, -0.274, 1.12),
                 (0.018, 0.012, 0.48), DARK_METAL, 0.002, bone="Spine")

def mascot(name, kind):
    clear_scene()
    rig = create_rig(name)
    shell_colors = {
        "Bublik": mat("Bublik | worn caramel", (0.42,0.26,0.16),0.12,0.78),
        "Miss Murr": mat("Miss Murr | faded porcelain", (0.62,0.56,0.49),0.08,0.82),
        "Madam Saldo": mat("Madam Saldo | oxidized plum", (0.30,0.16,0.17),0.18,0.72),
        "Ping": mat("Ping | dark enamel", (0.12,0.20,0.22),0.45,0.42),
        "Hopper": mat("Hopper | aged rabbit fabric", (0.34,0.30,0.25),0.04,0.95),
    }
    shell=shell_colors[name]
    # Visible inner frame and pelvis; silhouette is character-specific.
    add_part(rig,capsule,"Exposed spine",(0,0,0.78),(0,0,1.68),0.065,METAL,bone="Spine")
    add_part(rig,sphere,"Pelvis bearing",(0,0,0.88),(0.22,0.17,0.16),DARK_METAL,bone="Pelvis")
    add_part(rig,loft,"Torso shell",[(0.88,0.25,0.17,0,0),(1.05,0.37,0.22,0,0),(1.42,0.43,0.20,0,0),(1.58,0.31,0.16,0,0)],shell,bone="Spine")
    add_part(rig,cube,"Chest access panel",(0,-0.205,1.25),(0.48,0.06,0.48),shell.lighten_color if False else shell,0.055,bone="Spine")
    for side,suffix in ((1,"L"),(-1,"R")):
        add_part(rig,cyl,"Shoulder axle",(side*0.43,0,1.49),0.13,0.20,METAL,(0,math.pi/2,0),bone="Spine")
        add_part(rig,sphere,"Shoulder bearing "+suffix,(side*0.43,0,1.49),(0.16,0.16,0.16),DARK_METAL,bone="Spine")
        add_part(rig,capsule,"Upper arm shell "+suffix,(side*0.45,0,1.43),(side*0.60,0,1.14),0.115,shell,bone="UpperArm."+suffix)
        add_part(rig,cyl,"Elbow bearing "+suffix,(side*0.60,0,1.14),0.09,0.16,METAL,(0,math.pi/2,0),bone="Forearm."+suffix)
        add_part(rig,capsule,"Forearm piston "+suffix,(side*0.60,0,1.14),(side*0.54,-0.01,0.91),0.075,DARK_METAL,bone="Forearm."+suffix)
        add_part(rig,capsule,"Forearm shell "+suffix,(side*0.60,0,1.13),(side*0.54,-0.015,0.91),0.105,shell,bone="Forearm."+suffix)
        add_part(rig,sphere,"Wrist bearing "+suffix,(side*0.54,-0.02,0.88),(0.09,0.09,0.09),METAL,bone="Hand."+suffix)
        add_part(rig,cube,"Palm "+suffix,(side*0.54,-0.03,0.79),(0.14,0.08,0.15),DARK_METAL,0.025,bone="Hand."+suffix)
        for f in range(3):
            x=side*(0.49+f*0.05)
            add_part(rig,capsule,"Finger %s %d"%(suffix,f),(x,-0.06,0.77),(x+side*0.01,-0.08,0.67),0.022,METAL,bone="Hand."+suffix)
        add_part(rig,sphere,"Hip joint "+suffix,(side*0.16,0,0.84),(0.13,0.13,0.13),METAL,bone="Pelvis")
        add_part(rig,capsule,"Thigh shell "+suffix,(side*0.16,0,0.82),(side*0.17,0,0.47),0.12,shell,bone="Thigh."+suffix)
        add_part(rig,capsule,"Shin piston "+suffix,(side*0.17,0,0.47),(side*0.17,0,0.12),0.055,METAL,bone="Shin."+suffix)
        add_part(rig,capsule,"Shin shell "+suffix,(side*0.17,0,0.47),(side*0.17,0,0.12),0.09,shell,bone="Shin."+suffix)
        add_part(rig,cube,"Heavy foot "+suffix,(side*0.17,-0.12,0.09),(0.24,0.38,0.15),RUBBER,0.045,bone="Foot."+suffix)
        for i in range(3):
            add_part(rig,sphere,"Chest rivet %s %d"%(suffix,i),(side*(0.28+i*0.035),-0.246,1.10+i*0.13),(0.025,0.018,0.025),GOLD,bone="Spine")
    add_part(rig,capsule,"Neck piston",(0,0,1.58),(0,0,1.82),0.085,METAL,bone="Neck")
    head_mat=shell
    add_part(rig,sphere,"Head",(0,0,1.99),(0.34,0.28,0.34),head_mat,bone="Head")
    add_part(rig,cube,"Jaw hinge",(0,-0.25,1.78),(0.42,0.08,0.13),DARK_METAL,0.025,bone="Head")
    add_part(rig,cube,"Mouth",(0,-0.295,1.78),(0.31,0.025,0.065),RUBBER,0.008,bone="Head")
    for side,suffix in ((1,"L"),(-1,"R")):
        add_part(rig,sphere,"Eye socket "+suffix,(side*0.145,-0.245,2.04),(0.10,0.045,0.11),DARK_METAL,bone="Head")
        add_part(rig,sphere,"Eye "+suffix,(side*0.145,-0.282,2.04),(0.055,0.025,0.06),EYE_WHITE,bone="Head")
        add_part(rig,sphere,"Pupil "+suffix,(side*0.145,-0.306,2.04),(0.026,0.012,0.032),RED if name in ("Hopper","Ping") else EYE_DARK,bone="Head")
        add_part(rig,cube,"Face cheek "+suffix,(side*0.25,-0.21,1.91),(0.14,0.08,0.18),shell,0.035,bone="Head")
    # Unique costume shapes: species identity without cartoon proportions.
    if name=="Hopper":
        for side,suffix in ((1,"L"),(-1,"R")):
            add_part(rig,capsule,"Long rabbit ear "+suffix,(side*0.15,0,2.20),(side*0.19,0,2.92),0.105,shell,bone="Head")
            add_part(rig,capsule,"Inner ear "+suffix,(side*0.15,-0.09,2.28),(side*0.19,-0.09,2.82),0.048,RED,bone="Head")
            add_part(rig,cyl,"Jaw hinge cap "+suffix,(side*0.30,-0.27,1.79),0.052,0.07,GOLD,(math.pi/2,0,0),bone="Head")
        add_part(rig,sphere,"Rabbit muzzle",(0,-0.30,1.91),(0.18,0.10,0.11),IVORY,bone="Head")
        add_part(rig,sphere,"Rabbit nose",(0,-0.39,1.94),(0.045,0.025,0.035),RED,bone="Head")
        add_part(rig,sphere,"Costume tail",(0,0.21,0.78),(0.13,0.13,0.13),IVORY,bone="Pelvis")
        add_part(rig,cube,"Chest nameplate",(0,-0.255,1.28),(0.28,0.025,0.12),GOLD,0.015,bone="Spine")
    elif name=="Miss Murr":
        for side,suffix in ((1,"L"),(-1,"R")):
            add_part(rig,capsule,"Cat ear "+suffix,(side*0.22,0,2.18),(side*0.28,0,2.52),0.10,shell,bone="Head")
            add_part(rig,capsule,"Whisker "+suffix,(side*0.10,-0.34,1.90),(side*0.46,-0.34,1.92),0.012,IVORY,bone="Head")
        add_part(rig,sphere,"Cat muzzle",(0,-0.29,1.91),(0.19,0.10,0.10),IVORY,bone="Head")
        add_part(rig,sphere,"Nose",(0,-0.39,1.95),(0.04,0.025,0.03),RED,bone="Head")
        add_part(rig,capsule,"Tail",(0,0.18,0.82),(0.05,0.38,1.12),0.07,shell,bone="Pelvis")
    elif name=="Bublik":
        for side,suffix in ((1,"L"),(-1,"R")):
            add_part(rig,sphere,"Round ear "+suffix,(side*0.24,0,2.26),(0.12,0.09,0.13),shell,bone="Head")
            add_part(rig,sphere,"Cheek pouch "+suffix,(side*0.20,-0.26,1.89),(0.15,0.10,0.13),IVORY,bone="Head")
        add_part(rig,sphere,"Muzzle",(0,-0.34,1.90),(0.15,0.08,0.09),IVORY,bone="Head")
        add_part(rig,sphere,"Nose",(0,-0.41,1.94),(0.045,0.025,0.03),RED,bone="Head")
        add_part(rig,cube,"Bib",(0,-0.24,1.16),(0.46,0.035,0.34),RED,0.025,bone="Spine")
        add_part(rig,sphere,"Bib badge",(0,-0.27,1.20),(0.075,0.025,0.075),GOLD,bone="Spine")
    elif name=="Madam Saldo":
        for i in range(5):
            x=-0.22+i*0.11
            add_part(rig,capsule,"Crest feather %d"%i,(x,0,2.23),(x+(i-2)*0.045,0,2.64+(1-abs(i-2)*0.25)*0.10),0.055,[RED,GOLD,IVORY,RED,GOLD][i],bone="Head")
        add_part(rig,cube,"Beak",(0,-0.34,1.94),(0.18,0.16,0.18),GOLD,0.035,bone="Head")
        add_part(rig,torus,"Neck collar",(0,0,1.48),0.32,0.045,GOLD)
        for i in range(7):
            a=math.pi+i*math.pi/6
            add_part(rig,sphere,"Collar pearl %d"%i,(math.cos(a)*0.34,-0.02,1.46),(0.045,0.045,0.045),IVORY,bone="Spine")
    elif name=="Ping":
        add_part(rig,cube,"Screen face",(0,-0.29,2.02),(0.52,0.06,0.43),GLASS,0.055,bone="Head")
        for i in range(4):
            add_part(rig,cube,"Screen scanline %d"%i,(0,-0.33,1.88+i*0.085),(0.38,0.008,0.012),BLUE,0.002,bone="Head")
        add_part(rig,cube,"White belly",(0,-0.23,1.13),(0.48,0.055,0.52),WHITE,0.12,bone="Spine")
        for side,suffix in ((1,"L"),(-1,"R")):
            add_part(rig,capsule,"Penguin flipper "+suffix,(side*0.49,0,1.35),(side*0.60,0,0.95),0.10,DARK_METAL,bone="UpperArm."+suffix)
    add_production_horror_details(rig, name, shell)
    animate_rig(rig,name)
    export_selected(os.path.join(OUT,"characters",name.lower().replace(" ","_")+".glb"))

def prop(name, build):
    clear_scene()
    build()
    export_selected(os.path.join(OUT,"props",name+".glb"))

def props():
    def locker():
        # 1.62 m door width, 0.82 m depth, 2 m height; front faces Blender -Y.
        cube("Locker | steel carcass",(0,0,1.0),(1.62,0.82,2.0),DARK_METAL,0.05)
        cube("Locker | inset door",(0,-0.43,1.0),(1.48,0.055,1.88),IVORY,0.035)
        for x in (-0.52,0.52):
            cube("Vent slot",(x,-0.466,1.65),(0.30,0.012,0.025),DARK_METAL,0.008)
        cube("Handle",(0.65,-0.49,1.0),(0.035,0.04,0.22),GOLD,0.012)
        for x in (-0.72,0.72):
            for z in (0.18,1.82):
                cyl("Door screw",(x,-0.47,z),0.025,0.015,METAL,(math.pi/2,0,0),vertices=12)
    def desk():
        cube("Desk top",(0,0,0.88),(2.0,0.95,0.12),WOOD,0.06)
        for x in (-0.82,0.82):
            cube("Desk pedestal",(x,0,0.43),(0.42,0.72,0.82),DARK_METAL,0.04)
            for z in (0.25,0.48,0.71):
                cube("Drawer",(x,-0.37,z),(0.36,0.025,0.17),IVORY,0.015)
                sphere("Drawer pull",(x,-0.41,z),(0.035,0.025,0.025),GOLD)
        cube("Desk modesty panel",(0,0.36,0.54),(1.45,0.07,0.50),WOOD,0.025)
    def monitor():
        cube("Monitor housing",(0,0,0.95),(0.92,0.28,0.65),DARK_METAL,0.08)
        cube("CRT glass",(0,-0.15,0.98),(0.78,0.025,0.49),GLASS,0.07)
        cyl("Stand",(0,0,0.48),0.12,0.36,METAL)
        cube("Monitor base",(0,-0.02,0.28),(0.48,0.34,0.07),DARK_METAL,0.025)
        for x in (-0.32,0.32):
            sphere("Status LED",(x,-0.17,0.72),(0.025,0.015,0.025),RED)
    def camera():
        cube("CCTV body",(0,0,0),(0.55,0.32,0.30),IVORY,0.08)
        cyl("Lens barrel",(0,-0.19,0),0.12,0.22,DARK_METAL,(math.pi/2,0,0))
        sphere("Lens glass",(0,-0.31,0),(0.075,0.02,0.075),GLASS)
        cube("Mount",(0,0.24,-0.23),(0.12,0.14,0.35),METAL,0.03)
        for x in (-0.18,0.18):
            sphere("Infrared diode",(x,-0.18,0.11),(0.025,0.015,0.025),RED)
    def door():
        cube("Door leaf",(0,0,1.1),(1.05,0.16,2.2),IVORY,0.035)
        cube("Door inset",(0,-0.09,1.1),(0.78,0.018,1.72),WOOD,0.025)
        for z in (0.25,1.95):
            for x in (-0.43,0.43):
                cyl("Hinge",(x,0,z),0.045,0.22,GOLD,(0,0,0))
        sphere("Door knob",(0.36,-0.15,1.0),(0.055,0.05,0.055),GOLD)
    def chair():
        cube("Seat",(0,0,0.58),(0.62,0.58,0.12),FABRIC,0.07)
        cube("Backrest",(0,0.24,1.02),(0.62,0.12,0.78),FABRIC,0.07)
        for x in (-0.24,0.24):
            cube("Leg",(x,0,0.28),(0.07,0.07,0.56),METAL,0.02)
        cyl("Pedestal",(0,0,0.30),0.12,0.34,METAL)
        for x in (-0.25,0.25):
            cube("Armrest",(x,0.04,0.78),(0.08,0.46,0.08),DARK_METAL,0.025)
    def radio():
        cube("Radio case",(0,0,0),(0.72,0.30,0.44),WOOD,0.06)
        cube("Speaker grille",(-0.16,-0.16,0),(0.30,0.025,0.30),DARK_METAL,0.035)
        for i in range(7):
            cube("Grille rib",(-0.28+i*0.04,-0.18,0),(0.012,0.012,0.25),METAL,0.004)
        for x in (0.18,0.29):
            cyl("Tuning knob",(x,-0.19,0.06),0.045,0.05,GOLD,(math.pi/2,0,0))
    def bench():
        cube("Bench seat",(0,0,0.52),(1.8,0.55,0.12),WOOD,0.04)
        for z in (0.82,1.04):
            cube("Bench back slat",(0,0.23,z),(1.8,0.10,0.12),WOOD,0.025)
        for x in (-0.72,0.72):
            cube("Bench leg",(x,0,0.25),(0.12,0.48,0.5),DARK_METAL,0.03)
    def terminal():
        cube("Terminal cabinet",(0,0,0.72),(0.85,0.60,1.45),DARK_METAL,0.06)
        cube("Terminal screen",(0,-0.315,1.13),(0.65,0.035,0.40),GLASS,0.04)
        cube("Keyboard deck",(0,-0.30,0.55),(0.72,0.34,0.06),METAL,0.025)
        for row in range(3):
            for col in range(10):
                cube("Key",( -0.30+col*0.067,-0.47+row*0.08,0.60),(0.045,0.045,0.018),IVORY,0.006)
    def vent():
        cube("Vent frame",(0,0,0),(0.90,0.12,0.52),DARK_METAL,0.035)
        for i in range(8):
            cube("Vent louvre",(0,-0.07,-0.20+i*0.057),(0.80,0.035,0.025),METAL,0.008)
    def flashlight():
        cyl("Flashlight barrel",(0,0,0),0.09,0.62,DARK_METAL,(math.pi/2,0,0))
        cyl("Flashlight bezel",(0,-0.32,0),0.13,0.12,GOLD,(math.pi/2,0,0))
        cyl("Lens",(0,-0.39,0),0.09,0.02,GLASS,(math.pi/2,0,0))
        cube("Grip",(0,0.04,-0.07),(0.11,0.26,0.12),RUBBER,0.025)
        cube("Switch",(0,-0.02,0.10),(0.07,0.09,0.025),RED,0.01)
    def swing():
        # Moving seat-and-chain assembly only; the fixed A-frame remains part of the park set.
        for x in (-0.38,0.38):
            capsule("Swing chain",(x,0,0.0),(x,0,-1.42),0.018,METAL)
        cube("Swing seat",(0,0,-1.48),(0.92,0.42,0.12),WOOD,0.035)
        for x in (-0.42,0.42):
            cube("Swing seat bracket",(x,0,-1.28),(0.08,0.12,0.34),GOLD,0.018)
    def poster():
        cube("Poster frame",(0,0,0),(0.86,0.06,1.18),GOLD,0.035)
        cube("Poster print",(0,-0.04,0),(0.76,0.018,1.08),IVORY,0.012)
        cube("Poster heading",(0,-0.055,0.36),(0.54,0.012,0.08),RED,0.005)
        for i in range(5):
            cube("Poster line",(0,-0.055,0.18-i*0.09),(0.54-(i%2)*0.10,0.012,0.018),DARK_METAL,0.004)
    def pipe():
        cyl("Industrial pipe",(0,0,0),0.075,2.0,METAL,(math.pi/2,0,0))
        for y in (-0.72,0,0.72):
            torus("Pipe clamp",(0,y,0),0.085,0.018,GOLD,(math.pi/2,0,0))
    def bin():
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.35, radius2=0.28, depth=0.75, location=(0,0,0.38))
        finish(bpy.context.object,"Waste bin",DARK_METAL,0.025)
        cyl("Bin rim",(0,0,0.76),0.30,0.07,METAL)
    def security_door_leaf():
        # Keep every trim piece parented to the animated slab so the whole door moves.
        before = set(bpy.data.objects)
        leaf = cube("Shutter | steel slab",(0,0,1.28),(2.28,0.16,2.48),DARK_METAL,0.045)
        leaf.animation_data_create()
        leaf.animation_data.action = bpy.data.actions.new(name="door_slide")
        leaf.location.z = 1.28
        leaf.keyframe_insert(data_path="location", frame=1, group="Vertical shutter")
        leaf.location.z = 4.12
        leaf.keyframe_insert(data_path="location", frame=16, group="Vertical shutter")
        for curve in leaf.animation_data.action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "BEZIER"
        cube("Shutter | inset face",(0,-0.09,1.28),(2.05,0.025,2.24),IVORY,0.025)
        cube("Shutter | center reinforcement",(0,-0.112,1.28),(0.10,0.025,2.18),METAL,0.012)
        for z in (0.28,0.48,2.08,2.28):
            cube("Shutter | horizontal rib",(0,-0.125,z),(2.02,0.018,0.045),METAL,0.008)
        for x in (-0.91,0.91):
            cube("Shutter | warning stripe",(x,-0.13,1.28),(0.055,0.018,2.10),RED,0.008)
        cube("Shutter | ID plate",(0,-0.145,1.90),(0.48,0.018,0.20),GOLD,0.018)
        for x in (-0.82,0.82):
            for z in (0.22,2.34):
                cyl("Shutter | bolt",(x,-0.14,z),0.035,0.018,GOLD,(math.pi/2,0,0),vertices=12)
        for obj in [obj for obj in bpy.data.objects if obj not in before and obj != leaf]:
            obj.parent = leaf
            obj.matrix_parent_inverse = leaf.matrix_world.inverted()
    def generator():
        cube("Generator | base",(0,0,0.18),(2.1,1.15,0.30),DARK_METAL,0.08)
        cube("Generator | engine block",(0,0,0.92),(1.32,0.82,1.12),METAL,0.08)
        cube("Generator | side casing",(0.79,0,0.90),(0.34,0.86,0.92),DARK_METAL,0.05)
        cube("Generator | control panel",(0,-0.43,1.10),(0.62,0.035,0.48),IVORY,0.025)
        for x in (-0.18,0.0,0.18):
            sphere("Generator | indicator",(x,-0.47,1.23),(0.035,0.018,0.035),RED if x==0 else GOLD)
        cyl("Generator | exhaust",(0.36,0.20,1.62),0.09,0.48,METAL)
        torus("Generator | exhaust rim",(0.36,0.20,1.86),0.09,0.018,GOLD)
        wheel = cyl("Generator | flywheel",(-0.88,0,0.96),0.35,0.12,GOLD,(0,math.pi/2,0))
        wheel.rotation_mode = "XYZ"
        wheel.animation_data_create()
        wheel.animation_data.action = bpy.data.actions.new(name="generator_running")
        wheel.rotation_euler[0] = 0.0
        wheel.keyframe_insert(data_path="rotation_euler", frame=1, group="Flywheel")
        wheel.rotation_euler[0] = math.tau
        wheel.keyframe_insert(data_path="rotation_euler", frame=25, group="Flywheel")
        for curve in wheel.animation_data.action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "LINEAR"
        spoke_start = set(bpy.data.objects)
        for a in range(8):
            angle=math.tau*a/8
            cube("Generator | flywheel spoke",(-0.96,math.cos(angle)*0.20,0.96+math.sin(angle)*0.20),(0.035,0.42,0.045),METAL,0.008)
        for obj in [obj for obj in bpy.data.objects if obj not in spoke_start]:
            obj.parent = wheel
            obj.matrix_parent_inverse = wheel.matrix_world.inverted()
        cube("Generator | handle",(0.0,0.55,0.80),(0.07,0.40,0.07),GOLD,0.02)
        for x in (-0.75,0.75):
            for y in (-0.42,0.42):
                cube("Generator | foot",(x,y,0.05),(0.20,0.18,0.10),METAL,0.025)
    def fuel_canister():
        cube("Fuel can | body",(0,0,0.48),(0.54,0.34,0.86),RED,0.075)
        cube("Fuel can | front panel",(0,-0.18,0.48),(0.38,0.018,0.62),RED,0.035)
        cube("Fuel can | handle bridge",(0,0,0.98),(0.34,0.10,0.12),GOLD,0.025)
        cube("Fuel can | handle opening",(0,-0.01,0.99),(0.18,0.12,0.08),DARK_METAL,0.02)
        cyl("Fuel can | cap",(0.18,-0.02,0.94),0.075,0.09,GOLD)
        cube("Fuel can | warning label",(0,-0.195,0.52),(0.25,0.018,0.22),IVORY,0.015)
        cube("Fuel can | label text",(0,-0.208,0.52),(0.18,0.012,0.045),DARK_METAL,0.004)
    def generator_shed():
        # Compact detached concrete service building, intentionally separate
        # from the office; front is Blender -Y.
        cube("Shed | slab",(0,0,0.10),(14.0,11.0,0.20),DARK_METAL,0.04)
        cube("Shed | rear wall",(0,5.25,2.0),(14.0,0.35,3.8),METAL,0.035)
        for x in (-6.82,6.82):
            cube("Shed | side wall",(x,0,2.0),(0.35,10.5,3.8),METAL,0.035)
        cube("Shed | left front pier",(-5.65,-5.25,2.0),(2.7,0.35,3.8),METAL,0.035)
        cube("Shed | right front pier",(5.65,-5.25,2.0),(2.7,0.35,3.8),METAL,0.035)
        cube("Shed | lintel",(0,-5.25,3.78),(8.6,0.35,0.28),DARK_METAL,0.035)
        cube("Shed | roof",(0,0,4.0),(14.0,11.0,0.28),DARK_METAL,0.05)
        for x in (-5.9,-3.9,3.9,5.9):
            cube("Shed | exterior rib",(x,-5.46,2.0),(0.055,0.045,3.45),GOLD,0.008)
        cube("Shed | warning sign",(0,-5.48,3.25),(2.6,0.05,0.42),RED,0.02)
    for n,b in [("locker",locker),("desk",desk),("monitor",monitor),("security_camera",camera),("office_door",door),("security_door_leaf",security_door_leaf),("generator",generator),("fuel_canister",fuel_canister),("generator_shed",generator_shed),("office_chair",chair),("radio",radio),("park_bench",bench),("terminal",terminal),("wall_vent",vent),("flashlight",flashlight),("park_swing",swing),("poster_frame",poster),("industrial_pipe",pipe),("waste_bin",bin)]:
        prop(n,b)

def main():
    character_human("Player",False)
    character_human("Boris",False)
    character_human("Asya",True)
    for n,k in [("Bublik","hamster"),("Miss Murr","cat"),("Madam Saldo","bird"),("Ping","penguin")]:
        mascot(n,k)
    hopper_human_costume()
    props()
    print("PERERABOTKA Blender asset library generated:", OUT)

if __name__ == "__main__":
    main()
