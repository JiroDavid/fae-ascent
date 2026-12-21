"""Unity Square bench (2026-12-21): replaces the slab bench (5 wide) at the same seat. Two carved limestone ends with
a scrolled arm, a seat of five rounded slats on a rail, a slatted back on two curved posts with a small gold medallion
(crossed sword and staff) in the top rail. Origin at the centre of the seat (the Seat part), Roblox axes through R(),
the sitter faces -Z, the back is at +Z, the ground is at y -1.71.
blender -b --factory-startup --python art/aster_bench.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "asterbench")
os.makedirs(OUT, exist_ok=True)

M_STONE = mat("Stone", (0.76, 0.72, 0.63), 0, 0.8)
M_WOOD = mat("Wood", (0.48, 0.35, 0.24), 0, 0.7)
M_GOLD = mat("Gold", (0.73, 0.54, 0.24), 0.8, 0.35)
STONE, WOOD, GOLD = [], [], []
GROUND = -1.71


def R(x, y, z):
    return (-x, z, y)


def box(lst, size, pos, rot_x=0.0, bevel=0.03):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = (-rot_x, 0, 0)   # Roblox rotation about X (tilt back) maps to Blender X, sign flipped by the swap
    apply_all(o)
    o.location = R(*pos)
    apply_all(o)
    lst.append(o)
    return o


def profile_end(x):
    """a carved stone end: a slab in the YZ plane whose outline is a scrolled arm over a waisted foot"""
    pts = []
    for z, y in [(-0.75, GROUND), (0.75, GROUND), (0.75, GROUND + 0.25), (0.5, GROUND + 0.45), (0.5, -0.25), (0.75, 0.0),
                 (0.8, 0.55), (0.65, 0.7), (0.45, 0.62), (0.4, 0.05), (-0.55, 0.05), (-0.7, 0.3), (-0.85, 0.3), (-0.85, 0.0),
                 (-0.5, -0.25), (-0.5, GROUND + 0.45), (-0.75, GROUND + 0.25)]:
        pts.append(Vector(R(x, y, z)))
    me = bpy.data.meshes.new("end")
    n = len(pts)
    me.from_pydata([tuple(p) for p in pts], [], [list(range(n))])
    o = link(bpy.data.objects.new("end", me))
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.32
    so.offset = 0
    bv = o.modifiers.new("b", "BEVEL")
    bv.width = 0.04
    bv.segments = 2
    apply_all(o)
    STONE.append(o)
    return o


for s in (-1, 1):
    profile_end(s * 2.25)
    box(STONE, (0.5, 0.12, 1.7), (s * 2.25, GROUND + 0.06, 0), bevel=0.04)
# seat: rails and five slats
for z in (-0.55, 0.55):
    box(WOOD, (4.3, 0.18, 0.14), (0, -0.12, z))
for k in range(5):
    z = -0.64 + k * 0.32
    box(WOOD, (4.6, 0.12, 0.27), (0, 0.13, z), bevel=0.05)
# back: two curved posts (three tilted segments each), three slats, a top rail with a medallion
for x in (-1.9, 1.9):
    box(WOOD, (0.18, 0.7, 0.16), (x, 0.4, 0.7), rot_x=0.1)
    box(WOOD, (0.18, 0.7, 0.16), (x, 1.05, 0.79), rot_x=0.2)
    box(WOOD, (0.18, 0.5, 0.16), (x, 1.58, 0.92), rot_x=0.3)
for k, y in enumerate((0.55, 0.9, 1.25)):
    box(WOOD, (4.2, 0.24, 0.08), (0, y, 0.74 + 0.08 * k), rot_x=0.15, bevel=0.025)
box(WOOD, (4.5, 0.26, 0.16), (0, 1.72, 0.98), rot_x=0.3, bevel=0.05)
med = prim("cyl", "med", (0, 0, 0), (0.26, 0.26, 0.05), seg=16)
med.rotation_euler = (math.pi / 2 - 0.3, 0, 0)
apply_all(med)
med.location = R(0, 1.45, 0.88)
apply_all(med)
GOLD.append(med)
for sg in (-1, 1):
    b = box(GOLD, (0.05, 0.4, 0.04), (0, 0, 0), bevel=0)
    b.rotation_euler = (0, sg * 0.6, 0)
    apply_all(b)
    b.rotation_euler = (math.pi / 2 - 0.3 - math.pi / 2, 0, 0)
    apply_all(b)
    b.location = Vector(R(0, 1.45, 0.84))
    apply_all(b)
for s in (-1, 1):
    cap = prim("sphere", "cap", (0, 0, 0), (0.09, 0.09, 0.09), seg=10, rings=6)
    cap.location = R(s * 1.9, 1.85, 1.01)
    apply_all(cap)
    GOLD.append(cap)

PIECES = [join("BenchStone", STONE, M_STONE), join("BenchWood", WOOD, M_WOOD), join("BenchGold", GOLD, M_GOLD)]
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
    so.rotation_euler = Vector((-0.4, 0.7, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 900, 600
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 0))
    for view, d in (("front", Vector((0.6, -1, 0.35))), ("back", Vector((-0.5, 1, 0.4)))):
        co.location = tgt + d.normalized() * 9
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "bench_%s.png" % view)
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "AsterBench.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
    print("EXPORTED")
