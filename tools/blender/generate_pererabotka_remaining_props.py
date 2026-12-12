"""Generate the missing original PERERABOTKA prop GLBs in Blender."""
import bpy, math, os, sys
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out=os.path.abspath(args[args.index("--output")+1]) if "--output" in args else "models/props"
os.makedirs(out,exist_ok=True)
def reset():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0,rough=.8):
    m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough; return m
steel=mat("Worn graphite steel",(.055,.067,.07),.72); metal=mat("Aged steel",(.30,.34,.33),.8); ivory=mat("Dirty porcelain",(.68,.65,.56)); white=mat("Chipped enamel",(.78,.76,.68)); red=mat("Faded warning red",(.40,.075,.05),.1); wood=mat("Old varnished wood",(.19,.115,.065)); glass=mat("Smoked glass",(.025,.09,.10),.3,.2); gold=mat("Tarnished brass",(.42,.29,.12),.7)
def finish(o,n,m,b=.015):
    o.name=n
    if m:o.data.materials.append(m)
    if o.type=="MESH" and b:
        x=o.modifiers.new("Rounded manufactured edges","BEVEL"); x.width=b; x.segments=2; o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return o
def box(n,l,s,m,b=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=l); o=bpy.context.object; o.dimensions=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return finish(o,n,m,b)
def cyl(n,l,r,d,m,rot=(0,0,0),v=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=l,rotation=rot); return finish(bpy.context.object,n,m)
def sphere(n,l,s,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=l); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return finish(o,n,m,0)
def torus(n,l,r,t,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=t,location=l,rotation=rot); return finish(bpy.context.object,n,m,0)
def export(n,fn):
    reset(); fn(); bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=os.path.join(out,n+".glb"),export_format="GLB",use_selection=True,export_materials="EXPORT")
def toilet():
    box("Porcelain pedestal",(0,0,.23),(.52,.68,.42),white,.09); sphere("Bowl",(0,-.16,.45),(.34,.42,.19),white); torus("Seat rim",(0,-.17,.57),.29,.04,ivory); box("Flush tank",(0,.31,.94),(.58,.25,.78),white,.07); box("Tank lid",(0,.31,1.35),(.64,.30,.07),ivory); cyl("Flush button",(.18,.17,1.40),.045,.025,gold)
def sink():
    box("Pedestal",(0,.12,.46),(.28,.30,.88),white); sphere("Basin",(0,-.03,.91),(.55,.40,.15),white); torus("Basin rim",(0,-.03,.94),.39,.035,ivory); cyl("Tap base",(0,.22,1.04),.07,.08,metal); box("Tap spout",(0,.06,1.09),(.06,.32,.06),metal)
def mirror():
    box("Mirror backing",(0,0,0),(.92,.08,1.25),steel); box("Reflective glass",(0,-.05,0),(.78,.025,1.10),glass,.01)
    for x in (-.44,.44):box("Brass side trim",(x,-.065,0),(.035,.04,1.22),gold,.005)
    for z in (-.60,.60):box("Brass end trim",(0,-.065,z),(.91,.04,.035),gold,.005)
def mug():
    cyl("Ceramic mug",(0,0,.15),.13,.28,ivory,v=32); torus("Handle",(.14,0,.17),.085,.025,ivory,(math.pi/2,0,0)); cyl("Coffee",(0,0,.292),.105,.008,wood)
def bottle():
    cyl("Bottle body",(0,0,.22),.105,.40,glass); cyl("Shoulder",(0,0,.45),.07,.10,glass); cyl("Neck",(0,0,.53),.045,.12,glass); cyl("Cap",(0,0,.61),.05,.045,red); box("Paper label",(0,-.103,.22),(.14,.018,.13),ivory,.004)
def extinguisher():
    cyl("Tank",(0,0,.48),.15,.82,red); torus("Foot ring",(0,0,.08),.13,.025,steel); cyl("Valve",(0,0,.92),.07,.10,gold); box("Lever",(0,0,1.02),(.22,.05,.035),steel); box("Label",(0,-.15,.52),(.16,.018,.24),ivory,.004)
def toolbox():
    box("Toolbox body",(0,0,.22),(.66,.36,.40),red,.04); box("Lid",(0,0,.44),(.68,.38,.08),steel); box("Handle",(0,0,.55),(.28,.06,.12),gold)
def clock():
    cyl("Clock casing",(0,0,0),.34,.09,steel,(math.pi/2,0,0),48); cyl("Clock face",(0,-.052,0),.29,.012,ivory,(math.pi/2,0,0),48)
    for i in range(12):
        a=math.tau*i/12; sphere("Hour marker",(math.sin(a)*.235,-.064,math.cos(a)*.235),(.018,.009,.018),steel)
    box("Minute hand",(0,-.075,.075),(.012,.012,.17),steel,.002); box("Hour hand",(-.045,-.078,0),(.10,.012,.012),red,.002)
def lamp():
    cyl("Lamp post",(0,0,1.65),.055,3.3,steel); box("Base",(0,0,.12),(.34,.34,.22),metal); box("Lantern frame",(0,0,3.38),(.42,.42,.52),steel); box("Lantern glass",(0,-.215,3.38),(.29,.018,.34),glass); box("Cap",(0,0,3.68),(.52,.52,.10),gold)
def fence():
    for x in (-1,1):box("Fence post",(x,0,.9),(.10,.10,1.8),steel)
    for z in (.25,1.55):box("Fence rail",(0,0,z),(2,.08,.08),metal)
    for i in range(10):box("Fence picket",(i*.2-.9,0,.9),(.035,.055,1.5),steel,.005)
def switch():
    box("Switch plate",(0,0,0),(.22,.05,.32),ivory); box("Toggle",(0,-.04,.02),(.07,.035,.15),steel)
def grate():
    box("Grate frame",(0,0,0),(1,.08,.75),steel)
    for i in range(9):box("Grate bar",(i*.105-.42,-.05,0),(.025,.025,.68),metal,.004)
def curtain():
    box("Curtain fabric",(0,0,0),(1.15,.07,1.8),wood)
    for i in range(7):box("Fabric fold",(i*.16-.48,-.045,0),(.025,.02,1.72),steel,.004)
def stool():
    cyl("Seat",(0,0,.55),.32,.12,wood); cyl("Stem",(0,0,.27),.06,.48,metal)
    for i in range(4):
        a=math.tau*i/4; box("Leg",(math.cos(a)*.20,math.sin(a)*.20,.08),(.06,.06,.28),steel)
def bin():
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.35,radius2=.28,depth=.75,location=(0,0,.38)); finish(bpy.context.object,"Waste bin",steel); cyl("Rim",(0,0,.76),.30,.07,metal)
assets=[("toilet",toilet),("sink",sink),("mirror",mirror),("coffee_mug",mug),("glass_bottle",bottle),("fire_extinguisher",extinguisher),("toolbox",toolbox),("wall_clock",clock),("park_lamp",lamp),("park_fence_section",fence),("wall_switch",switch),("floor_grate",grate),("curtain",curtain),("stool",stool),("waste_bin_detailed",bin)]
for n,fn in assets:export(n,fn)
print("Generated remaining prop GLBs:",len(assets))
