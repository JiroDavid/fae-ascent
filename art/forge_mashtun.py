"""Forge brewhouse mash tun (2026-12-21), replacing the blocks of mashTun() in HomelandInteriors at the same footprint.
Origin on the floor at the tun centre. A staved oak tun with a slight belly and a rolled rim, three iron hoops, a mash
surface just under the rim, a leaning mash paddle and three tied grain sacks at its foot. Roblox axes through R().
blender -b --factory-startup --python art/forge_mashtun.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgemashtun")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
M_ALE = mat("Ale", (0.6, 0.4, 0.15), 0, 0.3)
M_LIGHT = mat("Light", (0.6, 0.45, 0.3), 0, 0.8)
M_SACK = mat("Sack", (0.59, 0.51, 0.38), 0, 0.95)
WOOD, IRON, ALE, LIGHT, SACK = [], [], [], [], []


def R(x, y, z):
    return (-x, z, y)


N = 20
for k in range(N):
    a = k * math.tau / N
    o = prim("cube", "stave", (0, 0, 0), (0.66, 0.16, 3.2), bevel=0.03)
    o.location = (0, 2.17, 1.6)
    apply_all(o)
    o.rotation_euler = (0, 0, a)
    apply_all(o)
    WOOD.append(o)
WOOD.append(lathe("floor", [(0.0, 0.05), (2.1, 0.05), (2.1, 0.25), (0.0, 0.25)], 20))
rr = prim("torus", "rimroll", (0, 0, 0), R=2.18, r=0.1, seg=32)
rr.location = (0, 0, 3.2)
apply_all(rr)
WOOD.append(rr)
for y in (0.5, 1.6, 2.7):
    hp = prim("torus", "hoop", (0, 0, 0), R=2.26, r=0.09, seg=32)
    hp.location = (0, 0, y)
    apply_all(hp)
    IRON.append(hp)
    for k in range(8):
        a = k * math.tau / 8
        rv = prim("sphere", "rv", (0, 0, 0), (0.05, 0.05, 0.05), seg=6, rings=4)
        rv.location = (math.cos(a) * 2.33, math.sin(a) * 2.33, y)
        apply_all(rv)
        IRON.append(rv)
ALE.append(lathe("mash", [(0.0, 3.0), (2.05, 3.0), (2.05, 3.08), (1.4, 3.12), (0.0, 3.1)], 24))
# paddle: shaft and slotted blade, leaning out of the mash
pad = []
sh = prim("cyl", "shaft", (0, 0, 0), (0.09, 0.09, 3.6), seg=8)
pad.append(sh)
bl = prim("cube", "blade", (0, 0, 0), (0.5, 0.08, 1.0), bevel=0.02)
bl.location = (0, 0, -1.9)
apply_all(bl)
pad.append(bl)
for o in pad:
    o.rotation_euler = (0.28, 0.22, 0)
    apply_all(o)
    o.location = R(0.3, 3.9, 0.2)
    apply_all(o)
    LIGHT.append(o)
# grain sacks
for i in range(1, 4):
    body = lathe("sack", [(0.0, 0.0), (0.55, 0.02), (0.68, 0.3), (0.66, 0.8), (0.5, 1.15), (0.22, 1.3), (0.16, 1.45),
                          (0.24, 1.6), (0.0, 1.62)], 12)
    body.scale = (1.0, 0.78, 0.86)
    apply_all(body)
    tie = prim("torus", "tie", (0, 0, 0), R=0.19, r=0.04, seg=12)
    tie.location = (0, 0, 1.12)
    apply_all(tie)
    for o in (body, tie):
        o.rotation_euler = (0, 0, i)
        apply_all(o)
        o.location = R(-2.4 + i * 0.1, 0.0, 2.6 - i * 0.2)
        apply_all(o)
    SACK.append(body)
    LIGHT.append(tie)

PIECES = [join("TunWood", WOOD, M_WOOD), join("TunIron", IRON, M_IRON), join("TunMash", ALE, M_ALE),
          join("TunPaddle", LIGHT, M_LIGHT), join("TunSacks", SACK, M_SACK)]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 3) for d in o.dimensions])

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
    so.rotation_euler = Vector((0.3, -0.9, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 700, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0.8, 1.8))
    co.location = tgt + Vector((-0.2, 1, 0.6)).normalized() * 13
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "tun.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeMashTun.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
