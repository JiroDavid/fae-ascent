"""Forge war-room map table (2026-12-21), replacing the blocks of mapTable() in HomelandInteriors at the same footprint.
Origin on the floor at the centre. A stone pedestal with a plinth, corner pilasters and a cornice, an oak top of
boards with breadboard ends, a parchment map with rolled ends and weights, campaign pawns and banner pins (cloth and
gold), and a candle in a basalt holder at the +X +Z corner. Roblox axes through R().
blender -b --factory-startup --python art/forge_maptable.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgemaptable")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_STONE = mat("Stone", (0.41, 0.37, 0.34), 0, 0.85)
M_PARCH = mat("Parch", (0.77, 0.69, 0.53), 0, 0.9)
M_CLOTH = mat("Cloth", (0.55, 0.15, 0.12), 0, 0.8)
M_GOLD = mat("Gold", (0.91, 0.71, 0.33), 0.8, 0.35)
M_BASALT = mat("Basalt", (0.16, 0.14, 0.14), 0, 0.85)
M_WAX = mat("Wax", (0.86, 0.82, 0.75), 0, 0.6)
WOOD, STONE, PARCH, CLOTH, GOLD, BASALT, WAX = [], [], [], [], [], [], []


def R(x, y, z):
    return (-x, z, y)


def box(lst, size, pos, bevel=0.03, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = rot
    apply_all(o)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


def at(lst, o, x, y, z):
    o.location = R(x, y, z)
    apply_all(o)
    lst.append(o)
    return o


# pedestal
box(STONE, (4.3, 0.3, 2.7), (0, 0.15, 0), bevel=0.04)
box(STONE, (3.8, 2.5, 2.2), (0, 1.55, 0), bevel=0)
for sx in (-1, 1):
    for sz in (-1, 1):
        box(STONE, (0.4, 2.5, 0.4), (sx * 1.85, 1.55, sz * 1.05), bevel=0.04)
box(STONE, (4.2, 0.3, 2.6), (0, 2.95, 0), bevel=0.04)
for sz in (-1, 1):
    for k in (-1, 0, 1):
        box(STONE, (0.9, 1.6, 0.06), (k * 1.15, 1.55, sz * 1.12), bevel=0.02)
# top: boards and breadboard ends
for k in range(6):
    box(WOOD, (4.7, 0.38, 0.62), (0, 3.3, -1.55 + k * 0.62), bevel=0.03)
for sx in (-1, 1):
    box(WOOD, (0.45, 0.42, 4.0), (sx * 2.58, 3.3, 0), bevel=0.04)
# parchment with rolled ends
box(PARCH, (4.4, 0.03, 2.9), (0, 3.51, 0), bevel=0.005)
for sz in (-1, 1):
    rl = prim("cyl", "roll", (0, 0, 0), (0.09, 0.09, 4.4), seg=10)
    rl.rotation_euler = (0, math.pi / 2, 0)
    apply_all(rl)
    at(PARCH, rl, 0, 3.58, sz * 1.48)
# map weights
for sx, sz in ((-2.0, -1.2), (-2.0, 1.2)):
    at(BASALT, lathe("weight", [(0.0, 0.0), (0.2, 0.0), (0.2, 0.12), (0.12, 0.18), (0.0, 0.2)], 10), sx, 3.53, sz)
# pawns and pins
spots = [(-1.3, -0.4), (-0.6, 0.6), (0.3, -0.7), (1.0, 0.3), (1.5, -0.3)]
for i, (x, z) in enumerate(spots):
    lst = CLOTH if i % 2 == 0 else GOLD
    at(lst, lathe("pawn", [(0.0, 0.0), (0.16, 0.0), (0.16, 0.06), (0.08, 0.12), (0.06, 0.3), (0.12, 0.36), (0.0, 0.48)], 10), x, 3.53, z)
for i, (x, z) in enumerate(((-0.2, 0.1), (0.7, -0.2), (-1.0, 0.9))):
    at(GOLD, prim("cyl", "pin", (0, 0, 0), (0.025, 0.025, 0.6), seg=6), x, 3.83, z)
    flag = prim("cube", "flag", (0, 0, 0), (0.3, 0.02, 0.2))
    at(CLOTH, flag, x + 0.16, 4.02, z)
# candle at the +X +Z corner
at(BASALT, lathe("holder", [(0.0, 0.0), (0.28, 0.0), (0.28, 0.08), (0.1, 0.14), (0.1, 0.36), (0.18, 0.4), (0.0, 0.42)], 12), 2.2, 3.5, 1.4)
wax = prim("cyl", "wax", (0, 0, 0), (0.09, 0.09, 0.8), seg=10)
wax.rotation_euler = (0, -0.3, 0)
apply_all(wax)
at(WAX, wax, 2.32, 4.25, 1.4)

PIECES = [join("MapTop", WOOD, M_WOOD), join("MapBase", STONE, M_STONE), join("MapParch", PARCH, M_PARCH),
          join("MapCloth", CLOTH, M_CLOTH), join("MapGold", GOLD, M_GOLD), join("MapBasalt", BASALT, M_BASALT),
          join("MapWax", WAX, M_WAX)]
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
    scene.render.resolution_x, scene.render.resolution_y = 800, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 2.6))
    co.location = tgt + Vector((-0.5, 1, 0.8)).normalized() * 11
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "maptable.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeMapTable.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
