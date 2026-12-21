"""Forge armour stand (2026-12-21), replacing the blocks of armourStand() in HomelandInteriors at the same footprint.
Origin on the floor at the centre, the armour faces +Z. A stepped stone base, an oak post with a shoulder yoke, a
shaped bronze cuirass with a gold sword-and-star boss (the sword x magic motif), layered iron pauldrons with bronze
lames, a leather belt with hanging tassets, and a horned iron helm with a bronze rim and nasal guard.
Roblox axes through R().
blender -b --factory-startup --python art/forge_armour.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgearmour")
os.makedirs(OUT, exist_ok=True)

M_BASE = mat("Base", (0.16, 0.14, 0.14), 0, 0.85)
M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_BRONZE = mat("Bronze", (0.6, 0.4, 0.22), 0.8, 0.4)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
M_GOLD = mat("Gold", (0.91, 0.71, 0.33), 0.8, 0.35)
M_HORN = mat("Horn", (0.44, 0.38, 0.32), 0, 0.6)
M_LEATHER = mat("Leather", (0.35, 0.2, 0.12), 0, 0.6)
BASE, WOOD, BRONZE, IRON, GOLD, HORN, LEATHER = [], [], [], [], [], [], []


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


BASE.append(lathe("base", [(0.0, 0.0), (1.1, 0.0), (1.1, 0.18), (1.0, 0.22), (0.85, 0.24), (0.85, 0.36), (0.6, 0.4), (0.0, 0.4)], 16))
WOOD.append(lathe("post", [(0.0, 0.38), (0.22, 0.38), (0.18, 0.5), (0.16, 3.4), (0.0, 3.4)], 8))
box(WOOD, (2.0, 0.22, 0.26), (0, 5.05, -0.1))
WOOD.append(lathe("neck", [(0.0, 5.3), (0.26, 5.3), (0.24, 5.7), (0.0, 5.7)], 8))
# cuirass: a squashed lathe, flattened front to back, waisted
cu = lathe("cuirass", [(0.0, 3.25), (0.82, 3.25), (0.9, 3.5), (0.84, 3.9), (0.98, 4.5), (1.08, 4.95), (0.96, 5.25),
                       (0.45, 5.4), (0.0, 5.42)], 16)
cu.scale = (1.0, 0.56, 1.0)
apply_all(cu)
BRONZE.append(cu)
rid = lathe("ridge", [(0.0, 3.3), (0.06, 3.3), (0.06, 5.3), (0.0, 5.3)], 6)
rid.location = (0, 0.55, 0)
apply_all(rid)
BRONZE.append(rid)
# gold boss: sword with a star behind
GOLD.append(star("star", R(0, 4.55, 0.6), 0.46, 0.2, points=8, depth=0.06, face=(0, 1, 0)))
box(GOLD, (0.12, 1.1, 0.06), (0, 4.45, 0.64))
box(GOLD, (0.5, 0.1, 0.07), (0, 4.75, 0.66))
box(GOLD, (0.16, 0.2, 0.08), (0, 4.92, 0.66))
# pauldrons: three overlapping lames each side
for s in (-1, 1):
    for k in range(3):
        a = s * (-0.35 - k * 0.18)
        box(IRON if k == 0 else BRONZE, (1.3 - k * 0.12, 0.2, 1.45 - k * 0.1), (s * (1.2 + k * 0.08), 5.12 - k * 0.24, 0),
            bevel=0.05, rot=(0, a, 0))
    sp = prim("sphere", "rivet", (0, 0, 0), (0.07, 0.07, 0.07), seg=6, rings=4)
    sp.location = R(s * 1.2, 5.24, 0.62)
    apply_all(sp)
    GOLD.append(sp)
# belt and tassets
belt = lathe("belt", [(0.86, 3.32), (0.92, 3.32), (0.92, 3.58), (0.86, 3.58)], 16)
belt.scale = (1.0, 0.6, 1.0)
apply_all(belt)
LEATHER.append(belt)
box(GOLD, (0.3, 0.24, 0.06), (0, 3.45, 0.56))
for k in range(5):
    x = -0.7 + k * 0.35
    box(LEATHER, (0.32, 0.8, 0.06), (x, 2.9, 0.5 - abs(x) * 0.12), bevel=0.02, rot=(0, 0, 0))
# helm: dome with rim, nasal, horns
helm = lathe("helm", [(0.0, 5.65), (0.6, 5.65), (0.62, 5.85), (0.6, 6.2), (0.5, 6.5), (0.3, 6.68), (0.0, 6.72)], 16)
IRON.append(helm)
BRONZE.append(lathe("rim", [(0.6, 5.62), (0.68, 5.62), (0.68, 5.78), (0.6, 5.78)], 16))
BRONZE.append(lathe("crest", [(0.0, 6.68), (0.12, 6.68), (0.06, 6.85), (0.0, 6.88)], 8))
box(IRON, (0.16, 0.7, 0.1), (0, 5.75, 0.62), bevel=0.02)
for s in (-1, 1):
    pts = []
    for i in range(9):
        t = i / 8
        pts.append((Vector((s * (0.55 + 0.55 * t), 6.2 + 0.7 * t * t + 0.1 * t, -0.05 * t)), 0.15 * (1 - t) + 0.03))
    for (p, r0), (q, r1) in zip(pts, pts[1:]):
        a, b = Vector(R(*p)), Vector(R(*q))
        o = prim("cone", "h", (0, 0, 0.5), (1, 1, 1), seg=8, r1=r0, r2=r1)
        o.scale = (1, 1, (b - a).length + 0.02)
        apply_all(o)
        o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        o.location = a
        apply_all(o)
        HORN.append(o)

PIECES = [join("StandBase", BASE, M_BASE), join("StandWood", WOOD, M_WOOD), join("StandBronze", BRONZE, M_BRONZE),
          join("StandIron", IRON, M_IRON), join("StandGold", GOLD, M_GOLD), join("StandHorn", HORN, M_HORN),
          join("StandLeather", LEATHER, M_LEATHER)]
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
    scene.render.resolution_x, scene.render.resolution_y = 600, 800
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 3.5))
    co.location = tgt + Vector((0, 1, 0.1)).normalized() * 13
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "armour.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeArmour.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
