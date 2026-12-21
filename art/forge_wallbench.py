"""Forge hall wall bench (2026-12-21), replacing the slabs of forgeBench in HomelandInteriors. Authored at length 6 and
scaled in X by len / 6 at runtime (bench lengths run 3.5-8). Origin on the floor at the footprint centre, back to -Z.
- BenchBase: a stone plinth with a plinth course, recessed panels and a top string course.
- BenchSeat: an oak seat of three boards with a rounded front lip.
- BenchCushion: a leather pad with piped edges and button tufts.
- BenchBack: a boarded back of horizontal planks with a capping rail and two end stiles.
Roblox axes through R().
blender -b --factory-startup --python art/forge_wallbench.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgewallbench")
os.makedirs(OUT, exist_ok=True)

L = 6.0
M_STONE = mat("Stone", (0.41, 0.37, 0.34), 0, 0.85)
M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.8)
M_LEATHER = mat("Leather", (0.35, 0.2, 0.12), 0, 0.6)
STONE, SEAT, CUSH, BACK = [], [], [], []


def box(lst, size, pos, bevel=0.04):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.location = (-pos[0], pos[2], pos[1])
    apply_all(o)
    lst.append(o)
    return o


# stone plinth: core, base course, string course, panels proud of the core
box(STONE, (L - 0.1, 1.2, 2.0), (0, 0.8, 0.05), bevel=0.03)
box(STONE, (L, 0.3, 2.2), (0, 0.15, 0.1), bevel=0.05)
box(STONE, (L, 0.22, 2.2), (0, 1.45, 0.1), bevel=0.05)
npan = 3
pw = (L - 0.4) / npan
for k in range(npan):
    x = -L / 2 + 0.2 + pw * (k + 0.5)
    box(STONE, (pw - 0.3, 0.75, 0.08), (x, 0.82, 1.08), bevel=0.03)
# seat boards with a rounded lip
for k, z in enumerate((-0.6, 0.15, 0.9)):
    box(SEAT, (L + 0.2, 0.22, 0.74), (0, 1.69, z + 0.15), bevel=0.04)
lip = prim("cyl", "lip", (0, 0, 0), (0.14, 0.14, L + 0.2), seg=10)
lip.rotation_euler = (0, math.pi / 2, 0)
apply_all(lip)
lip.location = (0, 1.37, 1.68)
apply_all(lip)
SEAT.append(lip)
# cushion with piping and tufts
cu = prim("cube", "cu", (0, 0, 0), (L - 0.4, 1.8, 0.16), bevel=0.06)
cu.location = (0, 0.2, 1.88)
apply_all(cu)
CUSH.append(cu)
for z in (-0.7, 1.1):
    pp = prim("cyl", "pipe", (0, 0, 0), (0.05, 0.05, L - 0.45), seg=8)
    pp.rotation_euler = (0, math.pi / 2, 0)
    apply_all(pp)
    pp.location = (0, z, 1.94)
    apply_all(pp)
    CUSH.append(pp)
nt = int(L / 1.2)
for k in range(nt):
    x = -L / 2 + 0.6 + (L - 1.2) * k / max(1, nt - 1)
    for z in (-0.1, 0.5):
        b = prim("sphere", "tuft", (0, 0, 0), (0.07, 0.07, 0.04), seg=8, rings=4)
        b.location = (-x, z, 1.97)
        apply_all(b)
        CUSH.append(b)
# back boards
for k in range(5):
    box(BACK, (L - 0.3, 0.46, 0.22), (0, 2.1 + k * 0.5, -1.1), bevel=0.04)
box(BACK, (L + 0.1, 0.18, 0.42), (0, 4.6, -1.02), bevel=0.05)
for s in (-1, 1):
    box(BACK, (0.3, 2.8, 0.34), (s * (L / 2 - 0.1), 3.2, -1.08), bevel=0.04)

PIECES = [join("BenchBase", STONE, M_STONE), join("BenchSeat", SEAT, M_WOOD), join("BenchCushion", CUSH, M_LEATHER),
          join("BenchBack", BACK, M_WOOD)]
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
    scene.render.resolution_x, scene.render.resolution_y = 800, 500
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 2.2))
    co.location = tgt + Vector((-0.6, 1, 0.45)).normalized() * 11
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "bench.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeWallBench.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
