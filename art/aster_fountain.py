"""Unity Square drinking fountain (2026-12-21): replaces the cylinder stack (pillar, basin, water disc, gold stick)
at the same spot. A stepped limestone foot, a fluted pedestal with a moulded collar, a carved bowl with a rolled lip,
the water surface inside, and at the back a small stone post with a gold gooseneck spout and a sword-and-staff crest.
Origin on the ground at the centre, Roblox axes through R(), the spout post is at +Z.
blender -b --factory-startup --python art/aster_fountain.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "asterfountain")
os.makedirs(OUT, exist_ok=True)

M_STONE = mat("Stone", (0.86, 0.82, 0.75), 0, 0.8)
M_DARK = mat("Dark", (0.76, 0.72, 0.63), 0, 0.8)
M_GOLD = mat("Gold", (0.73, 0.54, 0.24), 0.8, 0.35)
M_WATER = mat("Water", (0.42, 0.75, 0.77), 0, 0.1)
STONE, DARK, GOLD, WATER = [], [], [], []


def R(x, y, z):
    return (-x, z, y)


def at(lst, o, x, y, z):
    o.location = R(x, y, z)
    apply_all(o)
    lst.append(o)
    return o


at(DARK, lathe("foot", [(0.0, 0.0), (1.0, 0.0), (1.0, 0.18), (0.85, 0.2), (0.85, 0.36), (0.72, 0.4), (0.0, 0.4)], 24), 0, 0, 0)
at(STONE, lathe("ped", [(0.0, 0.4), (0.6, 0.4), (0.52, 0.55), (0.5, 2.55), (0.58, 2.65), (0.0, 2.65)], 24, ripple=0.035, ripples=12), 0, 0, 0)
at(STONE, lathe("collar", [(0.0, 2.6), (0.62, 2.6), (0.7, 2.72), (0.62, 2.82), (0.0, 2.82)], 24), 0, 0, 0)
bowl = lathe("bowl", [(0.0, 2.8), (0.55, 2.82), (1.05, 3.0), (1.28, 3.3), (1.38, 3.5), (1.32, 3.62), (1.2, 3.58),
                      (1.12, 3.42), (0.0, 3.36)], 28)
at(DARK, bowl, 0, 0, 0)
at(WATER, prim("cyl", "water", (0, 0, 0), (1.13, 1.13, 0.04), seg=28), 0, 3.47, 0)
# spout post at the back of the bowl
post = lathe("post", [(0.0, 3.3), (0.22, 3.3), (0.2, 4.4), (0.27, 4.5), (0.24, 4.62), (0.0, 4.62)], 12)
at(STONE, post, 0, 0, 1.15)
pts = []
for i in range(9):
    t = i / 8
    a = t * math.pi * 0.85
    pts.append(Vector((0, 4.25 + math.sin(a) * 0.3, 1.0 - (1 - math.cos(a)) * 0.35)))
for p, q in zip(pts, pts[1:]):
    a, b = Vector(R(*p)), Vector(R(*q))
    o = prim("cyl", "pipe", (0, 0, 0.5), (0.07, 0.07, 1), seg=8)
    o.scale = (1, 1, (b - a).length + 0.02)
    apply_all(o)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.location = a
    apply_all(o)
    GOLD.append(o)
at(GOLD, lathe("nozzle", [(0.0, -0.12), (0.1, -0.12), (0.08, 0.0), (0.0, 0.0)], 10), *pts[-1])
at(GOLD, prim("cyl", "ring", (0, 0, 0), (0.25, 0.25, 0.06), seg=12), 0, 4.52, 1.15)
# crest on the post's front: crossed bars and a small disc
for sg in (-1, 1):
    b = prim("cube", "x", (0, 0, 0), (0.05, 0.03, 0.42))
    b.rotation_euler = (0, sg * 0.6, 0)
    apply_all(b)
    at(GOLD, b, 0, 3.9, 0.93)
d = prim("cyl", "disc", (0, 0, 0), (0.09, 0.09, 0.03), seg=12)
d.rotation_euler = (math.pi / 2, 0, 0)
apply_all(d)
at(GOLD, d, 0, 3.9, 0.92)

PIECES = [join("FtnStone", STONE, M_STONE), join("FtnBasin", DARK, M_DARK), join("FtnGold", GOLD, M_GOLD), join("FtnWater", WATER, M_WATER)]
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
    scene.render.resolution_x, scene.render.resolution_y = 700, 800
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 2.4))
    co.location = tgt + Vector((0.5, -1, 0.45)).normalized() * 10
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "fountain.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "AsterFountain.fbx"), use_selection=True, object_types={"MESH"},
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
