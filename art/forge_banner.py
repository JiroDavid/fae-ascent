"""Forge hall banner (2026-12-21): the long cloth banners on the dwarf hall walls, replacing a slab, two wedges and a
bar. An iron rod with ball finials and rings, a heavy cloth with soft vertical folds and a swallow-tail foot, a gold
band under the rod, gold edging down both sides and two gold-capped tassels at the tails. The emblems stay as parts
in front (they sit at z 0.14, the cloth stays behind z 0.11). Origin at the rod's centre, Roblox axes through R(),
the cloth hangs down -Y, its front faces +Z (into the room).
blender -b --factory-startup --python art/forge_banner.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgebanner")
os.makedirs(OUT, exist_ok=True)

M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
M_CLOTH = mat("Cloth", (0.59, 0.14, 0.11), 0, 0.85)
M_GOLD = mat("Gold", (0.91, 0.71, 0.33), 0.8, 0.35)
IRON, CLOTH, GOLD = [], [], []
W, H, TAIL = 3.4, 6.2, 1.1   # cloth width, straight drop, tail depth


def R(x, y, z):
    return (-x, z, y)


def at(lst, o, x, y, z):
    o.location = R(x, y, z)
    apply_all(o)
    lst.append(o)
    return o


def fold(x):
    return 0.03 * math.sin(x / W * math.pi * 6) + 0.02


def cloth_z(x, y):
    return 0.02 + fold(x) * min(1.0, (-y) / 1.2)


# cloth: grid from the rod down; the bottom row follows the swallow tail (notch in the middle)
cols, rows = 17, 22
grid = []
for j in range(rows + 1):
    t = j / rows
    row = []
    for i in range(cols + 1):
        x = -W / 2 + W * i / cols
        notch = TAIL * (1 - abs(x) / (W / 2))   # 0 at the edges, TAIL in the middle
        y_end = -(0.35 + H + TAIL) + notch
        y = -0.35 + (y_end + 0.35) * t
        row.append(R(x, y, cloth_z(x, y)))
    grid.append(row)
CLOTH.append(sheet("cloth", grid, thick=0.08))
# hem loop round the rod
loop = prim("cyl", "loop", (0, 0, 0), (0.26, 0.26, W), seg=12)
loop.rotation_euler = (0, math.pi / 2, 0)
apply_all(loop)
at(CLOTH, loop, 0, -0.1, 0.06)

# rod, rings and finials
rod = prim("cyl", "rod", (0, 0, 0), (0.12, 0.12, 4.2), seg=10)
rod.rotation_euler = (0, math.pi / 2, 0)
apply_all(rod)
at(IRON, rod, 0, 0, 0)
for s in (-1, 1):
    at(IRON, prim("sphere", "fin", (0, 0, 0), (0.22, 0.22, 0.22), seg=10, rings=6), s * 2.2, 0, 0)
    sp = prim("cone", "tip", (0, 0, 0), (0.1, 0.1, 0.3), seg=8)
    sp.rotation_euler = (0, s * math.pi / 2, 0)
    apply_all(sp)
    at(IRON, sp, s * 2.45, 0, 0)
    br = prim("cube", "bracket", (0, 0, 0), (0.12, 0.5, 0.16))
    at(IRON, br, s * 1.9, 0, -0.3)
for k in range(5):
    x = -1.6 + k * 0.8
    r = prim("torus", "ring", (0, 0, 0), R=0.2, r=0.035, seg=12)
    r.rotation_euler = (0, math.pi / 2, 0)
    apply_all(r)
    at(IRON, r, x, -0.05, 0.03)

# gold: band under the rod, edging down both sides and along the tails, tassels
band = prim("cube", "band", (0, 0, 0), (W, 0.05, 0.22))
at(GOLD, band, 0, -0.6, 0.11)
for s in (-1, 1):
    x = s * (W / 2 - 0.06)
    ed = prim("cube", "edge", (0, 0, 0), (0.1, 0.04, H + 0.35))
    at(GOLD, ed, x, -0.35 - (H + 0.35) / 2 + 0.17, cloth_z(x, -3) + 0.05)
    # along the tail: from the outer corner up to the notch
    a = Vector((x, -(0.35 + H + TAIL) + TAIL * (1 - abs(x) / (W / 2)), 0))
    b = Vector((0, -(0.35 + H), 0))
    d = b - a
    tl = prim("cube", "tail", (0, 0, 0), (d.length, 0.04, 0.1))
    tl.rotation_euler = (0, math.atan2(-d.y, -d.x), 0)
    apply_all(tl)
    mid = (a + b) / 2
    at(GOLD, tl, mid.x, mid.y, 0.1)
    cap = lathe("cap", [(0.0, 0.0), (0.1, 0.0), (0.12, 0.12), (0.06, 0.22), (0.0, 0.22)], 10)
    tx, ty = s * (W / 2 - 0.05), -(0.35 + H + TAIL) + TAIL * (1 - (W / 2 - 0.05) / (W / 2))
    at(GOLD, cap, tx, ty - 0.24, 0.06)
    tas = lathe("tassel", [(0.0, 0.0), (0.14, 0.04), (0.1, 0.55), (0.0, 0.6)], 10, ripple=0.02, ripples=8)
    at(CLOTH, tas, tx, ty - 0.84, 0.06)

PIECES = [join("FBanRod", IRON, M_IRON), join("FBanCloth", CLOTH, M_CLOTH), join("FBanGold", GOLD, M_GOLD)]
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
    so.rotation_euler = Vector((0.3, 0.9, -0.5)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 600, 900
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, -3.8))
    co.location = tgt + Vector((-0.35, 1, 0.1)).normalized() * 14   # Roblox +Z (front) is Blender +Y
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "banner.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeBanner.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
        print("ZRANGE", o.name, "%.3f %.3f" % (lo.y, hi.y))
    print("EXPORTED")
