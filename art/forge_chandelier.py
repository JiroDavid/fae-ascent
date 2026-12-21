"""Forge hall chandelier (2026-12-21): the hoop of iron over the dwarf rooms, replacing ten bars, three spokes and five
cylinder candles. A forged hoop with two bands and rivets, five drip pans with tallow candles and wax runs, short
spikes hanging under the hoop, three arched spokes to a hub collar. Authored for ring 2.4 (game code scales it by
ring / 2.4), origin at the hoop's centre, Roblox axes through R().
blender -b --factory-startup --python art/forge_chandelier.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "chandelier")
os.makedirs(OUT, exist_ok=True)

M_IRON = mat("Iron", (0x26 / 255, 0x24 / 255, 0x26 / 255), 0.6, 0.5)
M_WAX = mat("Wax", (0x82 / 255, 0x78 / 255, 0x6C / 255), 0, 0.7)
M_FLAME = mat("Flame", (1.0, 0x8A / 255, 0x30 / 255), 0, 0.5)
IRON, WAX, FLAME = [], [], []
RING = 2.4


def R(x, y, z):
    return (-x, z, y)


def rod(lst, a, b, r, seg=6):
    a, b = Vector(R(*a)), Vector(R(*b))
    o = prim("cyl", "r", (0, 0, 0.5), (r, r, 1), seg=seg)
    o.scale = (1, 1, (b - a).length)
    apply_all(o)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.location = a
    apply_all(o)
    lst.append(o)
    return o


def at(lst, o, x, y, z):
    o.location = R(x, y, z)
    apply_all(o)
    lst.append(o)
    return o


# hoop: square-section band plus a twisted rope band on top and rivets
hoop = prim("torus", "hoop", (0, 0, 0), (1, 1, 0.85), R=RING, r=0.17, seg=40)
apply_all(hoop)
IRON.append(hoop)
for yy in (-0.16, 0.13):
    band = prim("torus", "band", (0, 0, 0), R=RING + 0.02, r=0.05, seg=40)
    band.location = (0, 0, yy)
    apply_all(band)
    IRON.append(band)
for k in range(20):
    a = (k + 0.5) * math.tau / 20
    at(IRON, prim("sphere", "rv", (0, 0, 0), (0.06, 0.06, 0.06), seg=6, rings=4), math.cos(a) * RING, 0.16, math.sin(a) * RING)
# spikes under the hoop between the candles
for k in range(5):
    a = (k + 0.5) * math.tau / 5 + math.pi / 2
    sp = prim("cone", "sp", (0, 0, 0), (0.09, 0.09, 0.5), seg=6)
    sp.rotation_euler = (math.pi, 0, 0)
    apply_all(sp)
    at(IRON, sp, math.cos(a) * RING, -0.42, math.sin(a) * RING)
# candles: drip pan on a short collar, tallow candle with runs, flame
for k in range(5):
    a = k * math.tau / 5 - math.pi / 2
    x, z = math.cos(a) * RING, math.sin(a) * RING
    pan = lathe("pan", [(0.0, 0.12), (0.34, 0.12), (0.4, 0.2), (0.38, 0.24), (0.3, 0.17), (0.0, 0.17)], 14)
    at(IRON, pan, x, 0, z)
    at(IRON, lathe("col", [(0.0, 0.17), (0.17, 0.17), (0.17, 0.3), (0.0, 0.3)], 10), x, 0, z)
    c = lathe("candle", [(0.0, 0.3), (0.14, 0.3), (0.145, 0.62), (0.135, 0.86), (0.11, 0.88), (0.0, 0.86)], 12, ripple=0.012, ripples=5)
    at(WAX, c, x, 0, z)
    for j in range(3):
        b = j * 2.1 + k
        run = prim("sphere", "run", (0, 0, 0), (0.04, 0.04, 0.1 + 0.04 * j), seg=6, rings=4)
        at(WAX, run, x + math.cos(b) * 0.14, 0.72 - 0.08 * j, z + math.sin(b) * 0.14)
    at(WAX, prim("cyl", "wick", (0, 0, 0), (0.015, 0.015, 0.08), seg=4), x, 0.9, z)
    fl = lathe("flame", [(0.0, 0.0), (0.07, 0.05), (0.075, 0.1), (0.04, 0.2), (0.0, 0.27)], 8)
    at(FLAME, fl, x, 0.9, z)
# three arched spokes to a hub collar
for k in range(3):
    a = k * math.tau / 3
    pts = []
    for i in range(7):
        t = i / 6
        r = RING * (1 - t) + 0.18 * t
        y = 0.05 + 0.75 * math.sin(t * math.pi / 2)
        pts.append((math.cos(a) * r, y, math.sin(a) * r))
    for p, q in zip(pts, pts[1:]):
        rod(IRON, p, q, 0.06, 5)
    sc = prim("torus", "scroll", (0, 0, 0), R=0.16, r=0.035, seg=10)
    sc.rotation_euler = (math.pi / 2, 0, -a)
    apply_all(sc)
    at(IRON, sc, math.cos(a) * 1.3, 0.38, math.sin(a) * 1.3)
at(IRON, lathe("hub", [(0.0, 0.6), (0.26, 0.6), (0.3, 0.7), (0.26, 1.0), (0.14, 1.08), (0.0, 1.08)], 12), 0, 0, 0)
fin = prim("cone", "fin", (0, 0, 0), (0.14, 0.14, 0.4), seg=8)
fin.rotation_euler = (math.pi, 0, 0)
apply_all(fin)
at(IRON, fin, 0, 0.45, 0)

PIECES = [join("ChanIron", IRON, M_IRON), join("ChanWax", WAX, M_WAX), join("ChanFlame", FLAME, M_FLAME)]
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
    scene.render.resolution_x, scene.render.resolution_y = 800, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for view, d in (("side", Vector((0.5, -1, 0.35))), ("under", Vector((0.3, -1, -0.45))), ("top", Vector((0.05, -0.2, 1)))):
        co.location = Vector((0, 0, 0.3)) + d.normalized() * 9
        co.rotation_euler = (Vector((0, 0, 0.3)) - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "chandelier_%s.png" % view)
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeChandelier.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
        print("SIZE", o.name, "%.4f %.4f %.4f" % (hi.x - lo.x, hi.z - lo.z, hi.y - lo.y))
    print("EXPORTED")
