"""Shelf wares for the Forge shops and libraries (2026-12-21), replacing the plain slabs of book() and the ingot boxes
of forgeCounter in HomelandInteriors. Book: unit sized (thickness 1 along X, height 1, depth 1 along Z, origin at the
centre), covers a little proud of a cream page block, a rounded spine with two raised bands facing the room (+Z). Ingot: a trapezoid bar 1 x 0.36 x 0.5 (origin at the centre) with bevelled edges and a stamped anvil
mark on top. Roblox axes through R().
blender -b --factory-startup --python art/forge_wares.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgewares")
os.makedirs(OUT, exist_ok=True)

M_COVER = mat("Cover", (0.45, 0.12, 0.1), 0, 0.7)
M_PAGES = mat("Pages", (0.86, 0.8, 0.66), 0, 0.8)
M_METAL = mat("Metal", (0.8, 0.62, 0.3), 0.9, 0.3)
COVER, PAGES, INGOT = [], [], []


def box(lst, size, pos, bevel=0.0):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    apply_all(o)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


# book (unit): covers on the two X sides, spine on +Z, page block inside
for s in (-1, 1):
    box(COVER, (0.12, 1.0, 0.96), (s * 0.44, 0, -0.02), bevel=0.02)
spine = prim("cyl", "spine", (0, 0, 0), (0.5, 0.18, 1.0), seg=16)
apply_all(spine)
spine.location = (0, 0.46, 0)
apply_all(spine)
COVER.append(spine)
for y in (-0.3, 0.3):
    band = prim("cyl", "band", (0, 0, 0), (0.51, 0.2, 0.05), seg=16)
    apply_all(band)
    band.location = (0, 0.46, y)
    apply_all(band)
    COVER.append(band)
box(PAGES, (0.78, 0.94, 0.9), (0, 0, -0.03))

# ingot: trapezoid prism, wide foot, narrow top, with a stamped anvil on the top face
bot_x, bot_z, top_x, top_z, h = 0.5, 0.25, 0.42, 0.18, 0.18
v = [(-bot_x, -bot_z, -h), (bot_x, -bot_z, -h), (bot_x, bot_z, -h), (-bot_x, bot_z, -h),
     (-top_x, -top_z, h), (top_x, -top_z, h), (top_x, top_z, h), (-top_x, top_z, h)]
verts = [(-x, z, y) for x, z, y in v]
faces = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
me = bpy.data.meshes.new("ingot")
me.from_pydata(verts, [], faces)
ing = link(bpy.data.objects.new("ingot", me))
bv = ing.modifiers.new("b", "BEVEL")
bv.width = 0.025
bv.segments = 2
apply_all(ing)
INGOT.append(ing)
for size, pos in (((0.26, 0.03, 0.08), (0, h + 0.012, 0)), ((0.1, 0.03, 0.06), (0, h + 0.012, 0.06)), ((0.18, 0.03, 0.04), (0.02, h + 0.012, -0.07))):
    box(INGOT, size, pos)

PIECES = [join("BookCover", COVER, M_COVER), join("BookPages", PAGES, M_PAGES), join("Ingot", INGOT, M_METAL)]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 3) for d in o.dimensions])

if "--render" in ARGS:
    for o in PIECES[:2]:
        o.scale = (0.5, 1.1, 1.2)
    PIECES[2].location = (1.2, 0, 0)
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
    scene.render.resolution_x, scene.render.resolution_y = 700, 450
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0.6, 0, 0))
    co.location = tgt + Vector((-0.4, 1, 0.5)).normalized() * 3.2
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "wares.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeWares.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("SIZE", o.name, "%.4f %.4f %.4f" % (hi.x - lo.x, hi.z - lo.z, hi.y - lo.y), "CENTRE %.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
