"""Forge feast hall kit (2026-12-21): feast table and benches, the guild high table on its dais with chairs and the
lord's chair, and the woven rug, replacing the blocks of feastTable(), highTable() and rug() in HomelandInteriors.
Everything is modelled in Roblox axes through R() around the furniture's floor origin, at a nominal size:
feast table 12 long, high table 12 long (dais 14), rug 12 x 10. Long pieces are symmetric in X so Studio stretches them
to the real length; legs and chairs are single pieces cloned per spot. CENTRE lines give each piece's box centre.
blender -b --factory-startup --python art/forge_feast.py -- [--render] [--export]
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
M_STONE = mat("Stone", (0.41, 0.37, 0.34), 0, 0.85)
M_BASALT = mat("Basalt", (0.24, 0.22, 0.22), 0, 0.85)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.8, 0.45)
M_CLOTH = mat("Cloth", (0.38, 0.12, 0.1), 0, 0.9)
M_GOLD = mat("Gold", (0.69, 0.52, 0.24), 0.8, 0.35)
M_RUGA = mat("RugBase", (0.24, 0.22, 0.22), 0, 0.95)
M_RUGB = mat("RugBorder", (0.44, 0.19, 0.12), 0, 0.95)
P = {}


def R(x, y, z):
    return (-x, z, y)


def add(key, o):
    P.setdefault(key, []).append(o)
    return o


def box(key, size, pos, bevel=0.03, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = (rot[0], rot[2], rot[1])
    apply_all(o)
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


def cylx(key, r, length, pos, seg=10, axis="x"):
    o = prim("cyl", "c", (0, 0, 0), (r, r, length), seg=seg)
    if axis == "x":
        o.rotation_euler = (0, math.pi / 2, 0)
    elif axis == "z":
        o.rotation_euler = (math.pi / 2, 0, 0)
    apply_all(o)
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


def place(key, o, pos):
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


# ---------------------------------------------------------------- feast table (top surface at 3.3)
L = 12.0
for k in range(5):
    z = -1.36 + k * 0.68
    box("FeastTop", (L - 0.9, 0.46, 0.64), (0, 3.06, z), bevel=0.05)
for sx in (-1, 1):
    box("FeastTop", (0.45, 0.5, 3.5), (sx * (L / 2 - 0.22), 3.05, 0), bevel=0.06)
for sz in (-1, 1):
    box("FeastTop", (L - 1.4, 0.5, 0.18), (0, 2.6, sz * 1.45), bevel=0.03)
# iron: corner straps over the breadboards and studs along the aprons
for sx in (-1, 1):
    for sz in (-1, 1):
        box("FeastIron", (0.7, 0.06, 0.2), (sx * (L / 2 - 0.55), 3.32, sz * 1.5), bevel=0.01)
        box("FeastIron", (0.7, 0.55, 0.06), (sx * (L / 2 - 0.55), 3.05, sz * 1.76), bevel=0.01)
    for sz in (-1, 1):
        for k in range(5):
            o = prim("sphere", "stud", (0, 0, 0), (0.07, 0.07, 0.07), seg=8, rings=5)
            place("FeastIron", o, (sx * (1.2 + k * 1.0), 2.6, sz * 1.55))
# stone trestle leg (one, cloned): foot, waisted pier, carved panel, cap
box("FeastLeg", (1.1, 0.3, 2.6), (0, 0.15, 0), bevel=0.05)
box("FeastLeg", (0.7, 2.0, 1.9), (0, 1.3, 0), bevel=0.06)
box("FeastLeg", (1.0, 0.35, 2.4), (0, 2.45, 0), bevel=0.05)
for sz in (-1, 1):
    box("FeastLeg", (0.9, 0.5, 0.5), (0, 0.5, sz * 0.95), bevel=0.08)
box("FeastLeg", (0.76, 1.2, 0.08), (0, 1.35, 0.97), bevel=0.02)
box("FeastLeg", (0.76, 1.2, 0.08), (0, 1.35, -0.97), bevel=0.02)
# runner: cloth with hanging fringed ends
box("FeastRunner", (L - 1.0, 0.04, 1.2), (0, 3.32, 0), bevel=0.01)
for sx in (-1, 1):
    box("FeastRunner", (0.04, 0.9, 1.2), (sx * (L / 2 + 0.27), 2.9, 0), bevel=0.01)
    for k in range(7):
        box("FeastRunner", (0.03, 0.25, 0.06), (sx * (L / 2 + 0.28), 2.33, -0.5 + k * 0.165), bevel=0)
# bench seat (one, stretched) and bench leg (one, cloned)
for k in range(2):
    box("BenchSeat", (L - 0.1, 0.36, 0.76), (0, 1.62, -0.39 + k * 0.78), bevel=0.05)
box("BenchSeat", (L - 1.8, 0.2, 0.3), (0, 1.33, 0), bevel=0.03)
box("BenchLeg", (0.5, 1.3, 1.3), (0, 0.72, 0), bevel=0.05)
box("BenchLeg", (0.7, 0.14, 1.4), (0, 0.07, 0), bevel=0.03)
for sz in (-1, 1):
    box("BenchLeg", (0.12, 0.9, 0.12), (0, 0.75, sz * 0.5), bevel=0.02, rot=(0, 0, sz * 0.5))

# ---------------------------------------------------------------- high table (dais top at 0.6)
D = 7.0
box("HighDais", (L + 2, 0.5, D), (0, 0.25, 0), bevel=0.05)
for k in range(7):
    box("HighDais", (2.0 - 0.06, 0.08, D - 0.3), (-(L + 2) / 2 + 1 + k * 2.0, 0.54, 0), bevel=0.03)
box("HighGold", (L + 2, 0.07, 0.3), (0, 0.6, D / 2 - 0.3), bevel=0.01)
box("HighGold", (L + 2.04, 0.06, 0.06), (0, 0.45, D / 2 + 0.01), bevel=0)
# cloth front panel with pleats, gold hem and a sword-and-star medallion
pleats = 16
for k in range(pleats):
    x = -L / 2 + (k + 0.5) * L / pleats
    box("HighCloth", (L / pleats + 0.02, 2.75, 0.32 + 0.1 * (k % 2)), (x, 2.0, 2.1 + 0.05 * (k % 2)), bevel=0.03)
box("HighClothGold", (L, 0.2, 0.08), (0, 2.9, 2.36), bevel=0.01)
box("HighClothGold", (L, 0.12, 0.08), (0, 0.72, 2.36), bevel=0.01)
# two crossed blades (never one upright bar with a crossbar, which reads as a church cross) under a star
for sd in (-1, 1):
    box("HighClothGold", (0.14, 1.5, 0.05), (0, 1.55, 2.36), bevel=0.01, rot=(0, 0, sd * 0.6))
    box("HighClothGold", (0.42, 0.09, 0.05), (sd * 0.42, 1.0, 2.37), bevel=0.01, rot=(0, 0, sd * 0.6))
star = prim("cyl", "star", (0, 0, 0), (0.3, 0.3, 0.05), seg=4)
star.rotation_euler = (math.pi / 2, 0, 0)
apply_all(star)
place("HighClothGold", star, (0, 2.45, 2.37))
# chair (one, cloned) and the lord's chair
def chair(key, tall, gold):
    box(key, (2.2, 0.3, 2.2), (0, 1.85, 0), bevel=0.05)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(key, (0.3, 1.7, 0.3), (sx * 0.9, 0.85, sz * 0.9), bevel=0.04)
    box(key, (1.9, 0.12, 0.12), (0, 0.5, 0.9), bevel=0.02)
    box(key, (1.9, 0.12, 0.12), (0, 0.5, -0.9), bevel=0.02)
    h = tall
    for sx in (-1, 1):
        box(key, (0.32, h, 0.36), (sx * 0.94, 2.0 + h / 2, -1.0), bevel=0.05)
        cap = prim("sphere", "cap", (0, 0, 0), (0.22, 0.22, 0.22), seg=10, rings=6)
        place(gold, cap, (sx * 0.94, 2.1 + h, -1.0))
    box(key, (1.6, h - 0.6, 0.18), (0, 2.1 + (h - 0.6) / 2, -1.05), bevel=0.04)
    box(key, (2.2, 0.36, 0.42), (0, 2.0 + h - 0.1, -1.0), bevel=0.05)


chair("HighChair", 3.0, "HighChairGold")
box("HighCushion", (1.9, 0.2, 1.9), (0, 2.1, 0.05), bevel=0.08)
box("HighCushion", (1.5, 1.5, 0.12), (0, 3.3, -0.88), bevel=0.05)
chair("HighThrone", 4.6, "HighThroneGold")
# lord's crest: a gold blade between two wing horns and a four point star
for sd in (-1, 1):
    box("HighThroneGold", (0.14, 1.3, 0.1), (0, 7.0, -1.0), bevel=0.02, rot=(0, 0, sd * 0.6))
st = prim("cyl", "star2", (0, 0, 0), (0.42, 0.42, 0.08), seg=4)
st.rotation_euler = (math.pi / 2, 0, 0)
apply_all(st)
place("HighThroneGold", st, (0, 7.75, -0.92))
for sx in (-1, 1):
    box("HighThroneGold", (0.18, 0.9, 0.16), (sx * 0.75, 6.95, -1.0), bevel=0.03, rot=(0, 0, -sx * 0.5))

# ---------------------------------------------------------------- rug (12 x 10, lying on the floor)
W, Dd = 12.0, 10.0
box("RugField", (W - 1.2, 0.08, Dd - 1.2), (0, 0.04, 0), bevel=0.01)
for (w, d, t) in ((W, Dd, 0.6), (W - 2.4, Dd - 2.4, 0.25)):
    box("RugBorder", (w, 0.1, t), (0, 0.05, d / 2 - t / 2), bevel=0.01)
    box("RugBorder", (w, 0.1, t), (0, 0.05, -d / 2 + t / 2), bevel=0.01)
    box("RugBorder", (t, 0.1, d - 2 * t), (w / 2 - t / 2, 0.05, 0), bevel=0.01)
    box("RugBorder", (t, 0.1, d - 2 * t), (-w / 2 + t / 2, 0.05, 0), bevel=0.01)
# medallion: a lozenge with crossed blades and a star, inlaid a hair above the field
loz = prim("cyl", "loz", (0, 0, 0), (2.6, 2.6, 0.03), seg=4)
loz.scale = (1.0, 0.8, 1)
apply_all(loz)
place("RugBorder", loz, (0, 0.095, 0))
lozi = prim("cyl", "lozi", (0, 0, 0), (2.1, 2.1, 0.03), seg=4)
lozi.scale = (1.0, 0.8, 1)
apply_all(lozi)
place("RugField", lozi, (0, 0.11, 0))
for s in (-1, 1):
    box("RugBorder", (2.6, 0.03, 0.16), (0, 0.13, 0), bevel=0, rot=(0, s * 0.6, 0))
st3 = prim("cyl", "star3", (0, 0, 0), (0.5, 0.5, 0.03), seg=4)
place("RugBorder", st3, (0, 0.145, 0))
for sx in (-1, 1):
    for sz in (-1, 1):
        c = prim("cyl", "corner", (0, 0, 0), (0.55, 0.55, 0.03), seg=4)
        place("RugBorder", c, (sx * (W / 2 - 2.0), 0.095, sz * (Dd / 2 - 2.0)))
# fringe on the short ends
for sx in (-1, 1):
    for k in range(18):
        box("RugFringe", (0.4, 0.04, 0.08), (sx * (W / 2 + 0.2), 0.03, -Dd / 2 + 0.5 + k * (Dd - 1) / 17), bevel=0)

MATS = {"FeastTop": M_WOOD, "FeastIron": M_IRON, "FeastLeg": M_STONE, "FeastRunner": M_CLOTH, "BenchSeat": M_WOODL,
        "BenchLeg": M_WOOD, "HighDais": M_BASALT, "HighGold": M_GOLD, "HighCloth": M_CLOTH, "HighClothGold": M_GOLD,
        "HighChair": M_WOOD, "HighChairGold": M_GOLD, "HighCushion": M_CLOTH, "HighThrone": M_WOOD,
        "HighThroneGold": M_GOLD, "RugField": M_RUGA, "RugBorder": M_RUGB, "RugFringe": M_RUGB}
PIECES = [join(k, v, MATS[k]) for k, v in P.items()]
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
    scene.render.resolution_x, scene.render.resolution_y = 900, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    groups = {"feast": ["FeastTop", "FeastIron", "FeastLeg", "FeastRunner", "BenchSeat", "BenchLeg"],
              "high": ["HighDais", "HighGold", "HighCloth", "HighClothGold", "HighChair", "HighChairGold", "HighCushion"],
              "throne": ["HighThrone", "HighThroneGold"], "rug": ["RugField", "RugBorder", "RugFringe"]}
    for g, names in groups.items():
        for o in PIECES:
            o.hide_render = o.name not in names
        tgt = Vector((0, 0, 2.5 if g != "rug" else 0))
        dist = 16 if g != "throne" else 9
        co.location = tgt + Vector((-0.6, -1, 0.7 if g != "rug" else 1.4)).normalized() * dist
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, g + ".png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeFeastKit.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
