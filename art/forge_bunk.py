"""Forge barracks bunk bed (2026-12-21), replacing the block bunk of bunk() in HomelandInteriors at the same footprint
(7.4 x 4, tiers at y 1.4 and 5.4, origin on the floor at the centre, ladder on the +X end facing +Z). Turned corner posts
with knob tops, side rails with a guard rail on the top tier, slatted bed boards, soft mattresses, pillows, a folded
blanket per tier and a two-rail ladder. Roblox axes through R().
blender -b --factory-startup --python art/forge_bunk.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgebunk")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_MAT = mat("Mattress", (0.59, 0.52, 0.42), 0, 0.9)
M_PIL = mat("Pillow", (0.81, 0.75, 0.63), 0, 0.9)
M_LOW = mat("BlanketLow", (0.55, 0.15, 0.12), 0, 0.9)
M_HIGH = mat("BlanketHigh", (0.35, 0.2, 0.12), 0, 0.9)
WOOD, MATT, PIL, LOW, HIGH = [], [], [], [], []


def box(lst, size, pos, bevel=0.04, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = rot
    apply_all(o)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


def soft(lst, size, pos, r=0.18):
    o = prim("cube", "s", (0, 0, 0), (size[0], size[2], size[1]), bevel=r)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


for s in (-1, 1):
    for e in (-1, 1):
        post = lathe("post", [(0.0, 0.0), (0.28, 0.0), (0.28, 0.3), (0.22, 0.4), (0.22, 7.5), (0.27, 7.6), (0.27, 7.75),
                              (0.2, 7.82), (0.24, 7.95), (0.16, 8.08), (0.0, 8.12)], 8)
        post.location = (-s * 3.4, e * 1.6, 0)
        apply_all(post)
        WOOD.append(post)
for tier in range(2):
    y = 1.4 + tier * 4
    for e in (-1, 1):
        box(WOOD, (6.6, 0.45, 0.22), (0, y, e * 1.6))
    for s in (-1, 1):
        box(WOOD, (0.22, 0.45, 3.0), (s * 3.4, y, 0))
    for k in range(9):
        box(WOOD, (0.55, 0.08, 3.0), (-3.0 + k * 0.75, y + 0.06, 0), bevel=0.02)
    soft(MATT, (6.5, 0.5, 3.0), (0, y + 0.45, 0), r=0.16)
    soft(PIL, (1.0, 0.32, 2.2), (-2.6, y + 0.86, 0), r=0.14)
    blank = LOW if tier == 0 else HIGH
    soft(blank, (4.4, 0.16, 3.15), (0.9, y + 0.74, 0.02), r=0.07)
    soft(blank, (0.5, 0.2, 3.2), (-1.25, y + 0.82, 0.02), r=0.09)
# head and foot panels between posts
for s in (-1, 1):
    for yy in (3.2, 7.4):
        box(WOOD, (0.16, 0.3, 3.0), (s * 3.4, yy, 0))
# top guard rail on the open side
box(WOOD, (4.2, 0.2, 0.18), (-1.0, 6.75, 1.6))
for x in (-3.0, 1.0):
    box(WOOD, (0.18, 1.1, 0.18), (x, 6.25, 1.6))
# ladder on the +X end, front side, leaning out at the foot
for dx in (-0.35, 0.35):
    box(WOOD, (0.16, 7.2, 0.16), (3.4 + dx, 3.6, 2.05), rot=(0.12, 0, 0), bevel=0.03)
for k in range(1, 5):
    box(WOOD, (0.86, 0.12, 0.14), (3.4, k * 1.4, 2.05 + (k * 1.4 - 3.6) * 0.12), bevel=0.02)

PIECES = [join("BunkWood", WOOD, M_WOOD), join("BunkMattress", MATT, M_MAT), join("BunkPillow", PIL, M_PIL),
          join("BunkBlanketLow", LOW, M_LOW), join("BunkBlanketHigh", HIGH, M_HIGH)]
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
    scene.render.resolution_x, scene.render.resolution_y = 800, 700
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 3.8))
    co.location = tgt + Vector((-0.6, 1, 0.3)).normalized() * 16
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "bunk.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeBunk.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
