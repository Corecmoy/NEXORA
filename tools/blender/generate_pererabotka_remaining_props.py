"""Generate the missing original PERERABOTKA prop GLBs in Blender."""
import bpy, math, os, sys
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out=os.path.abspath(args[args.index("--output")+1]) if "--output" in args else "models/props"
os.makedirs(out,exist_ok=True)
def reset():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0,rough=.8):
    m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
    nodes=m.node_tree.nodes; links=m.node_tree.links
    p=nodes.get("Principled BSDF"); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
    noise=nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=7.5; noise.inputs["Detail"].default_value=5.0; noise.inputs["Roughness"].default_value=.78
    ramp=nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position=.20; ramp.color_ramp.elements[0].color=(*[v*.48 for v in c],1); ramp.color_ramp.elements[1].position=.82; ramp.color_ramp.elements[1].color=(*[min(1,v*1.16+.025) for v in c],1)
    links.new(noise.outputs["Fac"],ramp.inputs["Fac"]); links.new(ramp.outputs["Color"],p.inputs["Base Color"])
    # Bake a compact, tileable-looking grime/wear map to a real image so GLB
    # export carries the surface detail into Godot instead of dropping procedural nodes.
    size=256
    img=bpy.data.images.new(n.replace(" ","_")+"_Albedo",width=size,height=size,alpha=True)
    pixels=[]
    for y in range(size):
        for x in range(size):
            u=x/size; v=y/size
            grain=(math.sin(u*173.0+math.sin(v*41.0)*2.1)*math.cos(v*137.0+u*23.0)+1.0)*.5
            broad=(math.sin(u*19.0+v*13.0)+math.cos(v*27.0-u*11.0)+2.0)*.25
            wear=max(0.0,min(1.0,(grain*.38+broad*.62)))
            factor=.48+wear*.62
            pixels.extend((min(1,c[0]*factor),min(1,c[1]*factor),min(1,c[2]*factor),1.0))
    img.pixels=pixels; img.pack()
    tex=nodes.new("ShaderNodeTexImage"); tex.image=img
    links.new(tex.outputs["Color"],p.inputs["Base Color"])
    bump=nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.24; bump.inputs["Distance"].default_value=.028
    links.new(tex.outputs["Color"],bump.inputs["Height"]); links.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m
steel=mat("Worn graphite steel",(.055,.067,.07),.72); metal=mat("Aged steel",(.30,.34,.33),.8); ivory=mat("Dirty porcelain",(.68,.65,.56)); white=mat("Chipped enamel",(.78,.76,.68)); red=mat("Faded warning red",(.40,.075,.05),.1); wood=mat("Old varnished wood",(.19,.115,.065)); glass=mat("Smoked glass",(.025,.09,.10),.3,.2); gold=mat("Tarnished brass",(.42,.29,.12),.7); rubber=mat("Aged black rubber",(.018,.021,.022),0,.98)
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

# Additional production set: every asset receives layered procedural wear through
# the shared PBR material graph above (micro-roughness, grime breakup and bump).
cabinet_mat=mat("Paint | flaked institutional blue",(.075,.105,.12),.28,.88)
fabric=mat("Upholstery | damp stained charcoal",(.105,.095,.082),0,.98)
wood_dark=mat("Wood | swollen water-damaged veneer",(.105,.067,.041),0,.93)
plastic=mat("Plastic | nicotine-yellowed",(.39,.36,.28),.05,.86)
screen=mat("CRT | phosphor black glass",(.008,.025,.026),.18,.19)
rust=mat("Iron | orange oxidation",(.24,.075,.035),.62,.92)
def locker():
    box("Locker carcass",(0,0,1.05),(.86,.62,2.1),cabinet_mat,.045)
    box("Recessed door",(0,-.325,1.05),(.77,.035,1.96),steel,.025)
    for z in (.22,.34,.46,.58,.70,1.40,1.52,1.64,1.76):
        box("Ventilation slot",(0,-.348,z),(.34,.012,.018),rust,.004)
    box("Number plate",(0,-.35,1.90),(.24,.012,.10),ivory,.006)
    cyl("Lock barrel",(.28,-.36,1.05),.035,.035,gold,(math.pi/2,0,0))
    sphere("Handle",(.28,-.39,.94),(.045,.025,.12),metal)
def desk():
    box("Desk top",(0,0,1.02),(1.9,.92,.13),wood_dark,.045)
    for x in (-.82,.82):
        box("Pedestal",(x,.10,.49),(.42,.70,.92),cabinet_mat,.025)
        for z in (.22,.46,.70):
            box("Drawer front",(x,-.26,z),(.39,.025,.20),wood_dark,.012)
            box("Drawer pull",(x,-.29,z),(.12,.035,.025),gold,.008)
    box("Cable tray",(0,.28,.84),(1.25,.12,.08),steel,.012)
def office_chair():
    box("Seat",(0,0,.60),(.58,.55,.13),fabric,.07)
    box("Backrest",(0,.24,1.03),(.58,.15,.78),fabric,.08)
    cyl("Gas lift",(0,0,.31),.055,.50,metal)
    for i in range(5):
        a=math.tau*i/5
        capsule_a=(math.cos(a)*.34,math.sin(a)*.34,.08)
        cyl("Caster support",capsule_a,.035,.62,steel,(0,math.pi/2,0))
        sphere("Caster",(math.cos(a)*.39,math.sin(a)*.39,.055),(.09,.055,.055),rubber)
def fuel_can():
    box("Pressed steel can",(0,0,.42),(.52,.25,.78),red,.055)
    box("Shoulder",(0,0,.83),(.40,.23,.13),red,.035)
    box("Handle bridge",(.0,0,.96),(.27,.20,.09),steel,.025)
    box("Grip opening",(.0,-.13,.97),(.14,.012,.05),screen,.006)
    cyl("Cap",(.17,-.02,.91),.07,.05,gold)
    box("Hazard label",(.0,-.132,.40),(.29,.012,.23),ivory,.004)
def generator():
    box("Generator chassis",(0,0,.65),(1.35,.72,1.05),steel,.07)
    for x in (-.48,.48):
        cyl("Cooling fan hub",(x,-.38,.68),.075,.05,gold,(math.pi/2,0,0))
        for i in range(8):
            a=math.tau*i/8
            box("Fan grille blade",(x+math.cos(a)*.16,-.415,.68+math.sin(a)*.16),(.025,.025,.28),metal,.008)
    box("Control panel",(0,-.38,.93),(.43,.035,.25),cabinet_mat,.012)
    for x,m in ((-.13,red),(0,gold),(.13,plastic)):
        sphere("Status lamp",(x,-.412,.97),(.035,.018,.035),m)
    box("Fuel inlet",(0,.39,.62),(.22,.08,.22),gold,.02)
    for x in (-.52,.52):
        box("Rubber foot",(x,0,.08),(.24,.38,.12),rubber,.025)
def crt_monitor():
    box("CRT shell",(0,0,.55),(1.0,.62,.80),cabinet_mat,.09)
    box("Convex display",(0,-.325,.58),(.79,.035,.58),screen,.08)
    box("Lower bezel",(0,-.35,.19),(.9,.06,.12),steel,.02)
    for x in (-.34,-.20):
        sphere("Control button",(x,-.39,.19),(.025,.018,.025),gold)
    box("Vent bank",(0,.32,.56),(.65,.025,.32),steel,.012)
def cctv_camera():
    box("Camera housing",(0,0,.10),(.48,.30,.22),steel,.05)
    cyl("Lens barrel",(0,-.18,.11),.105,.22,metal,(math.pi/2,0,0))
    sphere("Lens glass",(0,-.30,.11),(.075,.018,.075),screen)
    box("Mount bracket",(0,.10,-.12),(.12,.13,.30),rust,.02)
def filing_cabinet():
    box("Cabinet body",(0,0,.78),(.82,.62,1.56),cabinet_mat,.035)
    for z in (.26,.62,.98,1.34):
        box("Drawer",(0,-.325,z),(.75,.025,.31),steel,.012)
        box("Label holder",(0,-.35,z+.07),(.20,.012,.055),ivory,.004)
        box("Pull handle",(0,-.36,z-.03),(.16,.025,.035),gold,.01)
def wall_vent():
    box("Vent frame",(0,0,0),(1.0,.10,.72),steel,.025)
    for z in [i*.075-.26 for i in range(8)]:
        box("Angled louvre",(0,-.07,z),(.88,.045,.025),cabinet_mat,.008)
def wall_pipe():
    for x in (-.22,.22):
        cyl("Vertical pipe",(x,0,0),.055,2.8,rust)
        for z in (-1.0,0,1.0):
            torus("Pipe coupling",(x,0,z),.061,.012,metal)
    cyl("Cross pipe",(0,0,.45),.055,.50,rust,(0,math.pi/2,0))
def security_door():
    box("Door slab",(0,0,1.15),(1.05,.16,2.3),cabinet_mat,.035)
    for z in (.18,.42,.66,.90,1.14,1.38,1.62,1.86,2.10):
        box("Reinforcement rib",(0,-.095,z),(.96,.025,.035),steel,.008)
    box("Inspection window",(0,-.12,1.77),(.26,.025,.38),screen,.018)
    box("Handle plate",(.38,-.13,1.03),(.12,.035,.28),gold,.012)
    cyl("Handle",(.38,-.17,1.03),.045,.18,metal,(math.pi/2,0,0))
def bench():
    box("Bench seat",(0,0,.55),(1.8,.48,.12),wood_dark,.035)
    box("Bench back",(0,.22,.91),(1.8,.09,.62),wood_dark,.035)
    for x in (-.72,.72):
        box("Cast iron leg",(x,0,.28),(.10,.42,.55),rust,.018)
def park_swing():
    for x in (-.85,.85):
        cyl("Swing upright",(x,0,1.45),.065,2.9,steel)
        cyl("Top crossbar",(0,0,2.88),.065,1.82,steel,(0,math.pi/2,0))
    for x in (-.22,.22):
        cyl("Chain",(x,0,1.75),.012,1.8,rust)
    box("Swing seat",(0,0,.78),(.65,.35,.10),wood_dark,.035)
def wall_poster():
    box("Poster backing",(0,0,0),(.82,.045,1.15),wood_dark,.015)
    box("Yellowed paper",(0,-.03,0),(.74,.018,1.07),ivory,.006)
    box("Header stripe",(0,-.045,.37),(.68,.012,.12),red,.003)
    for z in (.18,.08,-.02,-.12,-.22):
        box("Printed line",(0,-.047,z),(.54,.008,.012),steel,.002)
    box("Graphic silhouette",(0,-.05,-.34),(.23,.012,.15),cabinet_mat,.004)
def workbench():
    box("Workbench top",(0,0,.92),(1.8,.82,.16),wood_dark,.04)
    for x in (-.72,.72):
        box("Steel leg",(x,0,.44),(.10,.72,.88),rust,.018)
    box("Lower shelf",(0,.12,.18),(1.55,.62,.08),steel,.015)
    for x in (-.52,-.17,.18,.53):
        cyl("Tool shaft",(x,-.15,1.08),.018,.35,metal,(math.pi/2,0,0))
assets += [("staff_locker",locker),("security_desk",desk),("office_chair",office_chair),("petrol_canister",fuel_can),("petrol_generator",generator),("security_crt_monitor",crt_monitor),("cctv_camera",cctv_camera),("filing_cabinet",filing_cabinet),("wall_vent",wall_vent),("industrial_pipe_cluster",wall_pipe),("reinforced_office_door",security_door),("park_bench",bench),("park_swing",park_swing),("staff_poster_frame",wall_poster),("maintenance_workbench",workbench)]
# Replace the rough prototype GLBs already referenced by Godot with the final
# weathered production meshes; keep descriptive names as separate source assets.
assets += [("locker",locker),("desk",desk),("monitor",crt_monitor),("security_camera",cctv_camera),("office_door",security_door),("generator",generator),("fuel_canister",fuel_can),("poster_frame",wall_poster),("industrial_pipe",wall_pipe),("waste_bin",bin)]

for n,fn in assets:export(n,fn)
print("Generated remaining prop GLBs:",len(assets))
