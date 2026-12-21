"""Forge smithing hearth (2026-12-21), replacing the blocks of forgeFurnace in HomelandInteriors at the same footprint
(body 8 x 4.2 centred at z -0.4, back to -Z, bellows at x -4.9). Origin on the floor at the footprint centre.
A coursed stone body with an arched ash pit, a basalt coping with a sunken fire bed of glowing coals, a riveted iron
hood that narrows into the flue (the copper flue above 8.2 stays a part), and a pleated leather bellows on an oak
frame with a bronze tuyere into the fire. Roblox axes through R().
blender -b --factory-startup --python art/forge_furnace.py -- [--render] [--export]
"""
import bpy, sys, os, math, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgefurnace")
os.makedirs(OUT, exist_ok=True)

M_STONE = mat("Stone", (0.41, 0.37, 0.34), 0, 0.85)
M_DARK = mat("Dark", (0.16, 0.14, 0.14), 0, 0.9)
M_EMBER = mat("Ember", (1.0, 0.45, 0.15), 0, 0.5)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_LEATHER = mat("Leather", (0.35, 0.2, 0.12), 0, 0.6)
M_BRONZE = mat("Bronze", (0.6, 0.4, 0.22), 0.8, 0.4)
STONE, DARK, EMBER, IRON, WOOD, LEATHER, BRONZE = [], [], [], [], [], [], []
rng = random.Random(9)


def box(lst, size, pos, bevel=0.04, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = rot
    apply_all(o)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


FZ = 1.7   # front face z
AW, AH = 2.4, 1.6   # ash pit opening
sp = AH - AW / 2


def in_arch(x0, x1, y0, y1):
    for x in (x0, x1, (x0 + x1) / 2):
        for y in (y0, y1, (y0 + y1) / 2):
            if abs(x) < AW / 2 + 0.05 and (y < sp + 0.05 or (x * x + (y - sp) ** 2) ** 0.5 < AW / 2 + 0.05):
                return True
    return False


box(STONE, (7.8, 3.9, 3.6), (0, 1.95, -0.6), bevel=0)
y, row = 0.0, 0
while y < 3.85:
    hg = 0.62
    x = -4.0
    if row % 2:
        x -= 0.5
    while x < 3.99:
        ln = rng.uniform(1.0, 1.5)
        x0, x1 = max(-4.0, x), min(4.0, x + ln)
        if x1 - x0 > 0.2 and not in_arch(x0, x1, y, y + hg):
            box(STONE, (x1 - x0 - 0.06, hg - 0.06, 0.3), ((x0 + x1) / 2, y + hg / 2, FZ - 0.1 + rng.uniform(-0.015, 0.015)), bevel=0.04)
        x = x1
    y += hg
    row += 1
for s in (-1, 1):
    box(STONE, (0.3, 3.9, 4.2), (s * 3.95, 1.95, -0.4), bevel=0.04)
for k in range(7):
    a0, a1 = math.pi * k / 7, math.pi * (k + 1) / 7
    am = (a0 + a1) / 2
    r = AW / 2 + 0.22
    box(STONE, (0.44, (a1 - a0) * r - 0.05, 0.36), (math.cos(am) * r, sp + math.sin(am) * r, FZ - 0.08), rot=(0, am, 0))
box(DARK, (AW + 0.2, AH + 0.1, 0.1), (0, AH / 2, FZ - 0.48), bevel=0)
# coping with a sunken fire bed
for s in (-1, 1):
    box(DARK, (2.15, 0.3, 4.5), (s * 3.08, 4.05, -0.4), bevel=0.05)
    box(DARK, (4.0, 0.3, 0.95), (0, 4.05, -0.4 + s * 1.78), bevel=0.05)
box(DARK, (4.0, 0.12, 2.6), (0, 3.95, -0.4), bevel=0)
box(EMBER, (3.9, 0.1, 2.5), (0, 4.02, -0.4), bevel=0)
for i in range(30):
    c = prim("sphere", "coal", (0, 0, 0), (rng.uniform(0.18, 0.32), rng.uniform(0.18, 0.32), rng.uniform(0.12, 0.2)), seg=6, rings=4)
    c.location = (-rng.uniform(-1.8, 1.8), rng.uniform(-1.55, 0.75), 4.1)
    apply_all(c)
    (EMBER if i % 3 else DARK).append(c)
# iron hood: a frustum from 6 x 2.6 down at y 5.8 to the flue at y 8.2
hood = [(-3.0, 5.8, 0.1), (3.0, 5.8, 0.1), (3.0, 5.8, -2.5), (-3.0, 5.8, -2.5), (-1.3, 8.2, -0.7), (1.3, 8.2, -0.7),
        (1.3, 8.2, -2.5), (-1.3, 8.2, -2.5)]
me = bpy.data.meshes.new("hood")
me.from_pydata([(-x, z, yv) for x, yv, z in hood], [], [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
ho = link(bpy.data.objects.new("hood", me))
sv = ho.modifiers.new("s", "SOLIDIFY")
sv.thickness = 0.12
bv = ho.modifiers.new("b", "BEVEL")
bv.width = 0.03
bv.segments = 1
apply_all(ho)
IRON.append(ho)
box(IRON, (6.2, 0.25, 0.18), (0, 5.85, 0.15), bevel=0.03)
for k in range(9):
    rv = prim("sphere", "rv", (0, 0, 0), (0.06, 0.06, 0.06), seg=6, rings=4)
    rv.location = (-(-2.8 + k * 0.7), 0.26, 5.85)
    apply_all(rv)
    IRON.append(rv)
# bellows at x -4.9, z 0.4
bx_, bz = -4.9, 0.4
box(WOOD, (0.4, 2.0, 0.4), (bx_, 1.0, bz), bevel=0.03)
box(WOOD, (1.2, 0.3, 1.0), (bx_, 0.15, bz), bevel=0.03)
box(WOOD, (1.6, 0.12, 2.8), (bx_, 1.9, bz), bevel=0.03)
box(WOOD, (1.4, 0.12, 2.5), (bx_, 2.85, bz - 0.1), bevel=0.03, rot=(0.12, 0, 0))
for k in range(4):
    yy = 2.0 + k * 0.2
    box(LEATHER, (1.5 - 0.05 * (k % 2), 0.22, 2.5 - 0.08 * (k % 2)), (bx_, yy, bz - 0.05), bevel=0.06)
box(WOOD, (0.14, 0.14, 1.4), (bx_, 2.95, bz + 1.9), bevel=0.03)
noz = prim("cone", "noz", (0, 0, 0), (1, 1, 1), seg=10, r1=0.24, r2=0.1)
noz.scale = (1, 1, 1.4)
apply_all(noz)
noz.rotation_euler = (0, -math.pi / 2, 0)
apply_all(noz)
noz.location = (-(bx_ + 1.3), bz - 1.1, 2.3)
apply_all(noz)
BRONZE.append(noz)

PIECES = [join("FurnaceStone", STONE, M_STONE), join("FurnaceDark", DARK, M_DARK), join("FurnaceEmber", EMBER, M_EMBER),
          join("FurnaceHood", IRON, M_IRON), join("FurnaceWood", WOOD, M_WOOD), join("FurnaceLeather", LEATHER, M_LEATHER),
          join("FurnaceBronze", BRONZE, M_BRONZE)]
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
    scene.render.resolution_x, scene.render.resolution_y = 900, 700
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0.6, 0, 4.0))
    co.location = tgt + Vector((-0.3, 1, 0.45)).normalized() * 19
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "furnace.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeFurnace.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
