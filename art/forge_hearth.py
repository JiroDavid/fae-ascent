"""Forge hall hearth (2026-12-21), replacing the slab hearth of forgeHearth in HomelandInteriors at the same footprint
(9 wide, back face against the wall at z -1.6, origin on the floor at the footprint centre). An ashlar surround of
coursed blocks with a round-arched firebox, a moulded mantel shelf on two corbels, an iron hood above, two gold rune
posts with stone caps, a raised hearth stone, three split logs on iron fire dogs and a bed of glowing coals. The
chimney flue above 9.3 stays a part (its height follows the room). Roblox axes through R().
blender -b --factory-startup --python art/forge_hearth.py -- [--render] [--export]
"""
import bpy, sys, os, math, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgehearth")
os.makedirs(OUT, exist_ok=True)

M_STONE = mat("Stone", (0.41, 0.37, 0.34), 0, 0.85)
M_DARK = mat("Dark", (0.16, 0.14, 0.14), 0, 0.9)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
M_GOLD = mat("Gold", (0.91, 0.71, 0.33), 0.8, 0.35)
M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_EMBER = mat("Ember", (1.0, 0.45, 0.15), 0, 0.5)
STONE, DARK, IRON, GOLD, WOOD, EMBER = [], [], [], [], [], []
rng = random.Random(4)


def box(lst, size, pos, bevel=0.04, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = rot
    apply_all(o)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


FRONT = 0.4          # face of the surround
OPEN_W, OPEN_H = 4.4, 3.4   # firebox opening (arch springs at OPEN_H - OPEN_W / 2)
spring = OPEN_H - OPEN_W / 2


def in_opening(x0, x1, y0, y1):
    """does a block overlap the arched opening?"""
    for x in (x0, x1, (x0 + x1) / 2):
        for y in (y0, y1, (y0 + y1) / 2):
            if abs(x) < OPEN_W / 2 + 0.05:
                if y < spring + 0.05:
                    return True
                if (x ** 2 + (y - spring) ** 2) ** 0.5 < OPEN_W / 2 + 0.05:
                    return True
    return False


# coursed ashlar surround: courses of 0.68 from 0.6 to 6.8, blocks of varied length, staggered
y = 0.6
row = 0
while y < 6.75:
    hgt = 0.68
    x = -4.5 + (0.45 if row % 2 else 0)
    first = True
    while x < 4.49:
        ln = rng.uniform(0.9, 1.5)
        if first and row % 2:
            ln = 0.45 + rng.uniform(0.4, 0.8)
            x = -4.5
        first = False
        x1 = min(4.5, x + ln)
        if x1 - x > 0.2 and not in_opening(x, x1, y, y + hgt):
            box(STONE, (x1 - x - 0.06, hgt - 0.06, 0.5), ((x + x1) / 2, y + hgt / 2, FRONT - 0.25 + rng.uniform(-0.02, 0.02)), bevel=0.05)
        x = x1
    y += hgt
    row += 1
# arch voussoirs round the opening
n = 11
for k in range(n):
    a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
    am = (a0 + a1) / 2
    r = OPEN_W / 2 + 0.3
    vx, vy = math.cos(am) * r, spring + math.sin(am) * r
    # local x is the radial depth; X is mirrored into Blender, so the turn about Blender Y is +am (as in forge_furnace.py)
    box(STONE, (0.6, (a1 - a0) * r - 0.06, 0.6), (vx, vy, FRONT - 0.2), rot=(0, am, 0), bevel=0.05)
for s in (-1, 1):
    box(STONE, (0.6, spring - 0.6, 0.6), (s * (OPEN_W / 2 + 0.3), 0.6 + (spring - 0.6) / 2, FRONT - 0.2), bevel=0.05)
# back wall core and firebox lining
box(STONE, (9.0, 6.8, 1.6), (0, 3.4, -0.8), bevel=0)
box(DARK, (OPEN_W, OPEN_H, 0.1), (0, OPEN_H / 2 + 0.3, -0.05), bevel=0)
for s in (-1, 1):
    box(DARK, (0.1, spring, 0.4), (s * (OPEN_W / 2 - 0.02), spring / 2 + 0.3, 0.05), bevel=0)
# hearth stone and plinth
box(DARK, (6.2, 0.6, 1.6), (0, 0.3, 0.8), bevel=0.06)
box(DARK, (9.2, 0.6, 2.1), (0, 0.3, -0.55), bevel=0.04)
# mantel shelf on corbels
box(STONE, (7.2, 0.35, 1.1), (0, 4.55, 0.85), bevel=0.06)
box(STONE, (6.8, 0.25, 0.9), (0, 4.28, 0.75), bevel=0.05)
for s in (-1, 1):
    for k in range(3):
        box(STONE, (0.6, 0.3, 0.3 + k * 0.18), (s * 3.0, 3.6 + k * 0.28, FRONT + 0.15 + k * 0.09), bevel=0.04)
# cornice and iron hood
box(STONE, (7.6, 0.5, 2.6), (0, 7.05, -0.4), bevel=0.06)
hood = [(-3.2, 7.3, 0.6), (3.2, 7.3, 0.6), (3.2, 7.3, -1.6), (-3.2, 7.3, -1.6), (-1.8, 9.3, -0.8), (1.8, 9.3, -0.8), (1.8, 9.3, -1.6), (-1.8, 9.3, -1.6)]
verts = [(-x, z, yv) for x, yv, z in hood]
faces = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
me = bpy.data.meshes.new("hood")
me.from_pydata(verts, [], faces)
ho = link(bpy.data.objects.new("hood", me))
bv = ho.modifiers.new("b", "BEVEL")
bv.width = 0.05
bv.segments = 1
apply_all(ho)
IRON.append(ho)
for k in range(4):
    yy = 7.6 + k * 0.45
    w = 3.2 - (yy - 7.3) / 2.0 * 1.4
    zf = 0.6 - (yy - 7.3) / 2.0 * 1.4
    box(IRON, (2 * w + 0.1, 0.1, 0.08), (0, yy, zf + 0.03), bevel=0.01)
# gold rune posts with caps
for s in (-1, 1):
    box(GOLD, (0.45, 1.4, 0.45), (s * 3.4, 7.9, 0.5), bevel=0.05)
    for k in range(3):
        box(GOLD, (0.5, 0.06, 0.5), (s * 3.4, 7.4 + k * 0.5, 0.5), bevel=0.01)
    cap = prim("cone", "cap", (0, 0, 0), (0.42, 0.42, 0.8), seg=4)
    cap.rotation_euler = (0, 0, math.pi / 4)
    apply_all(cap)
    cap.location = (-s * 3.4, 0.5, 9.0)
    apply_all(cap)
    STONE.append(cap)
# fire dogs, logs and coals
for s in (-1, 1):
    box(IRON, (0.12, 0.5, 1.2), (s * 1.3, 0.85, 0.55), bevel=0.02)
    box(IRON, (0.14, 0.14, 0.14), (s * 1.3, 1.15, 1.1), bevel=0.02)
for k, (dx, ang) in enumerate(((-0.9, 0.25), (0.15, -0.15), (1.0, 0.3))):
    lg = prim("cyl", "log", (0, 0, 0), (0.22 + 0.03 * k, 0.22 + 0.03 * k, 2.6), seg=8)
    lg.rotation_euler = (math.pi / 2, 0, ang)
    apply_all(lg)
    lg.location = (-dx, 0.5, 1.15 + (0.25 if k == 1 else 0))
    apply_all(lg)
    WOOD.append(lg)
for k in range(26):
    c = prim("sphere", "coal", (0, 0, 0), (rng.uniform(0.15, 0.3), rng.uniform(0.15, 0.3), rng.uniform(0.1, 0.18)), seg=6, rings=4)
    c.location = (-rng.uniform(-1.7, 1.7), rng.uniform(0.0, 0.9), 0.65)
    apply_all(c)
    EMBER.append(c)

PIECES = [join("HearthStone", STONE, M_STONE), join("HearthDark", DARK, M_DARK), join("HearthIron", IRON, M_IRON),
          join("HearthGold", GOLD, M_GOLD), join("HearthLogs", WOOD, M_WOOD), join("HearthEmber", EMBER, M_EMBER)]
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
    scene.render.resolution_x, scene.render.resolution_y = 800, 800
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 4.4))
    co.location = tgt + Vector((-0.4, 1, 0.1)).normalized() * 18   # Roblox +Z (the room) is Blender +Y
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "hearth.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeHearth.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
