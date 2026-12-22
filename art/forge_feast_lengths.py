"""Forge feast hall length set (2026-12-22): the long pieces of art/forge_feast.py (feast top, iron, runner, bench seat,
high dais, gold edge, front cloth and its gold hem with the crossed-blade medallion) built at every length from 4 to 16
studs, so HomelandInteriors picks the nearest length instead of stretching one 12-stud mesh (which stretched the
bevels, the studs and the medallion). Same Roblox axes and floor origins as forge_feast.py. Piece names end in the
length: FeastTop_8, HighCloth_14. The legs, chairs and rug stay in the first kit.
blender -b --factory-startup --python art/forge_feast_lengths.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgefeast")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_WOODL = mat("WoodLight", (0.41, 0.28, 0.18), 0, 0.8)
M_BASALT = mat("Basalt", (0.24, 0.22, 0.22), 0, 0.85)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.8, 0.45)
M_CLOTH = mat("Cloth", (0.38, 0.12, 0.1), 0, 0.9)
M_GOLD = mat("Gold", (0.69, 0.52, 0.24), 0.8, 0.35)
P = {}
SUF = ""


def R(x, y, z):
    return (-x, z, y)


def add(key, o):
    P.setdefault(key + SUF, []).append(o)
    return o


def box(key, size, pos, bevel=0.03, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = (rot[0], rot[2], rot[1])
    apply_all(o)
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


def place(key, o, pos):
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


LENGTHS = list(range(4, 17))
for L in LENGTHS:
    L = float(L)
    SUF = "_%d" % L
    # feast table top (surface at 3.3): five planks between breadboards, two aprons
    for k in range(5):
        box("FeastTop", (L - 0.9, 0.46, 0.64), (0, 3.06, -1.36 + k * 0.68), bevel=0.05)
    for sx in (-1, 1):
        box("FeastTop", (0.45, 0.5, 3.5), (sx * (L / 2 - 0.22), 3.05, 0), bevel=0.06)
    for sz in (-1, 1):
        box("FeastTop", (L - 1.4, 0.5, 0.18), (0, 2.6, sz * 1.45), bevel=0.03)
    # iron corner straps and studs spaced one stud apart along each apron half
    for sx in (-1, 1):
        for sz in (-1, 1):
            box("FeastIron", (0.7, 0.06, 0.2), (sx * (L / 2 - 0.55), 3.32, sz * 1.5), bevel=0.01)
            box("FeastIron", (0.7, 0.55, 0.06), (sx * (L / 2 - 0.55), 3.05, sz * 1.76), bevel=0.01)
        n = max(1, int((L / 2 - 1.2 - 0.8) // 1.0) + 1)
        for sz in (-1, 1):
            for k in range(n):
                o = prim("sphere", "stud", (0, 0, 0), (0.07, 0.07, 0.07), seg=8, rings=5)
                place("FeastIron", o, (sx * (1.2 + k * 1.0), 2.6, sz * 1.55))
    # runner with fringed ends
    box("FeastRunner", (L - 1.0, 0.04, 1.2), (0, 3.32, 0), bevel=0.01)
    for sx in (-1, 1):
        box("FeastRunner", (0.04, 0.9, 1.2), (sx * (L / 2 + 0.27), 2.9, 0), bevel=0.01)
        for k in range(7):
            box("FeastRunner", (0.03, 0.25, 0.06), (sx * (L / 2 + 0.28), 2.33, -0.5 + k * 0.165), bevel=0)
    # bench seat
    for k in range(2):
        box("BenchSeat", (L - 0.1, 0.36, 0.76), (0, 1.62, -0.39 + k * 0.78), bevel=0.05)
    box("BenchSeat", (L - 1.8, 0.2, 0.3), (0, 1.33, 0), bevel=0.03)
    # high table dais (L + 2 wide), its slabs about two studs each, gold edge
    D = 7.0
    W = L + 2
    box("HighDais", (W, 0.5, D), (0, 0.25, 0), bevel=0.05)
    slabs = max(2, round(W / 2.0))
    sw = W / slabs
    for k in range(slabs):
        box("HighDais", (sw - 0.06, 0.08, D - 0.3), (-W / 2 + sw / 2 + k * sw, 0.54, 0), bevel=0.03)
    box("HighGold", (W, 0.07, 0.3), (0, 0.6, D / 2 - 0.3), bevel=0.01)
    box("HighGold", (W + 0.04, 0.06, 0.06), (0, 0.45, D / 2 + 0.01), bevel=0)
    # front cloth: pleats about 0.75 wide, gold hems, and the crossed blades under a star at full size
    pleats = max(6, round(L / 0.75))
    for k in range(pleats):
        x = -L / 2 + (k + 0.5) * L / pleats
        box("HighCloth", (L / pleats + 0.02, 2.75, 0.32 + 0.1 * (k % 2)), (x, 2.0, 2.1 + 0.05 * (k % 2)), bevel=0.03)
    box("HighClothGold", (L, 0.2, 0.08), (0, 2.9, 2.36), bevel=0.01)
    box("HighClothGold", (L, 0.12, 0.08), (0, 0.72, 2.36), bevel=0.01)
    for sd in (-1, 1):
        box("HighClothGold", (0.14, 1.5, 0.05), (0, 1.55, 2.36), bevel=0.01, rot=(0, 0, sd * 0.6))
        box("HighClothGold", (0.42, 0.09, 0.05), (sd * 0.42, 1.0, 2.37), bevel=0.01, rot=(0, 0, sd * 0.6))
    star = prim("cyl", "star", (0, 0, 0), (0.3, 0.3, 0.05), seg=4)
    star.rotation_euler = (math.pi / 2, 0, 0)
    apply_all(star)
    place("HighClothGold", star, (0, 2.45, 2.37))
    # the high table's own top: the feast top at 2.8 deep (planks 0.56 apart, breadboards 2.8)
    for k in range(5):
        box("HighTop", (L - 0.9, 0.46, 0.52), (0, 3.06, -1.12 + k * 0.56), bevel=0.05)
    for sx in (-1, 1):
        box("HighTop", (0.45, 0.5, 2.8), (sx * (L / 2 - 0.22), 3.05, 0), bevel=0.06)
    for sz in (-1, 1):
        box("HighTop", (L - 1.4, 0.5, 0.18), (0, 2.6, sz * 1.16), bevel=0.03)

BASE = {"FeastTop": M_WOOD, "FeastIron": M_IRON, "FeastRunner": M_CLOTH, "BenchSeat": M_WOODL, "HighDais": M_BASALT,
        "HighGold": M_GOLD, "HighCloth": M_CLOTH, "HighClothGold": M_GOLD, "HighTop": M_WOOD}
PIECES = [join(k, v, BASE[k.rsplit("_", 1)[0]]) for k, v in P.items()]
tris = 0
for o in PIECES:
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    tris += t
    print("PIECE", o.name, t, [round(d, 3) for d in o.dimensions])
print("PIECES", len(PIECES), "TRIS", tris)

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
    scene.render.resolution_x, scene.render.resolution_y = 900, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for L in (4, 8, 16):
        for g, names in {"feast": ["FeastTop", "FeastIron", "FeastRunner", "BenchSeat"],
                         "high": ["HighDais", "HighGold", "HighCloth", "HighClothGold", "HighTop"]}.items():
            want = {n + "_%d" % L for n in names}
            for o in PIECES:
                o.hide_render = o.name not in want
            tgt = Vector((0, 0, 2))
            co.location = tgt + Vector((-0.6, -1, 0.7)).normalized() * (L + 6)
            co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(OUT, "len_%s_%d.png" % (g, L))
            bpy.ops.render.render(write_still=True)
    for o in PIECES:
        o.hide_render = False

if "--export" in ARGS:
    import kit_check
    for o in PIECES:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeFeastLengths.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
