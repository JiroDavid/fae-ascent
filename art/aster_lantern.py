"""Unity Square string lantern (2026-12-21): the glowing paper globes on the garland and avenue bunting, replacing a
plain Neon ball of 1.2. A ribbed paper globe (Neon in game) with gold top and bottom caps, a hanging ring and a small
gold drop. Origin at the globe's centre, Roblox axes through R().
blender -b --factory-startup --python art/aster_lantern.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "asterlantern")
os.makedirs(OUT, exist_ok=True)

M_PAPER = mat("Paper", (1.0, 0.73, 0.44), 0, 0.6)
M_GOLD = mat("Gold", (0.73, 0.54, 0.24), 0.8, 0.35)
PAPER, GOLD = [], []

prof = []
for i in range(13):
    a = -math.pi / 2 + math.pi * i / 12
    prof.append((0.6 * math.cos(a) + (0.001 if i in (0, 12) else 0), 0.52 * math.sin(a)))
prof[0] = (0.0, prof[0][1])
prof[-1] = (0.0, prof[-1][1])
PAPER.append(lathe("globe", prof, 24, ripple=0.03, ripples=12))
GOLD.append(lathe("top", [(0.0, 0.45), (0.26, 0.45), (0.28, 0.52), (0.2, 0.6), (0.0, 0.6)], 14))
GOLD.append(lathe("bot", [(0.0, -0.6), (0.2, -0.6), (0.28, -0.52), (0.26, -0.45), (0.0, -0.45)], 14))
ring = prim("torus", "ring", (0, 0, 0), R=0.1, r=0.025, seg=12)
ring.rotation_euler = (math.pi / 2, 0, 0)
apply_all(ring)
ring.location = (0, 0, 0.7)
apply_all(ring)
GOLD.append(ring)
GOLD.append(lathe("drop", [(0.0, -0.6), (0.06, -0.66), (0.07, -0.78), (0.0, -0.9)], 10))

PIECES = [join("ALanternGlobe", PAPER, M_PAPER), join("ALanternGold", GOLD, M_GOLD)]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 2) for d in o.dimensions])

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.6, 0.66, 1)
    bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((-0.4, 0.7, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 500, 500
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    co.location = Vector((0.5, -1, 0.3)).normalized() * 4
    co.rotation_euler = (-co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "lantern.png")
    bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    for o in PIECES:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "AsterLantern.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
    print("EXPORTED")
