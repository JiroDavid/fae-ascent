"""Forge cask and tankard kit (2026-12-21) for the dwarf halls, replacing the cylinder stacks of keg(), barrel() and
mug() in HomelandInteriors. The cask is authored at unit size with its axis along Roblox X (length 1, diameter 1) so
game code scales it to every keg and barrel: a bulged body of 16 staves with grooves, recessed heads with a ring,
and four iron hoops. The tankard is authored at its game size (0.5 across, 0.7 tall, origin at its foot): a stave
body, a metal lip, foot band and a handle.
blender -b --factory-startup --python art/forge_cask.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "forgecask")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.31, 0.2, 0.14), 0, 0.7)
M_IRON = mat("Iron", (0.15, 0.14, 0.15), 0.6, 0.5)
CASK_W, CASK_I, MUG_W, MUG_M = [], [], [], []


def R(x, y, z):
    return (-x, z, y)


def along_x(o):
    """a lathe is built round Blender Z (Roblox Y); turn it so its axis runs along Roblox X (Blender -X)"""
    o.rotation_euler = (0, math.pi / 2, 0)
    apply_all(o)
    return o


# cask: profile radius r(t) for t in -0.5..0.5 along the axis, bulge 1.0 at the middle, 0.86 at the heads
def rad(t):
    return 0.43 + 0.07 * math.cos(t * math.pi)


prof = [(0.0, -0.47), (0.4, -0.47), (0.4, -0.49)]
for i in range(11):
    t = -0.5 + i / 10
    prof.append((rad(t), t))
prof += [(0.4, 0.49), (0.4, 0.47), (0.0, 0.47)]
CASK_W.append(along_x(lathe("body", prof, 32, ripple=0.008, ripples=16)))
for t in (-0.42, -0.2, 0.2, 0.42):
    hoop = prim("torus", "hoop", (0, 0, 0), R=rad(t) + 0.005, r=0.02, seg=32)
    hoop.scale = (1, 1, 1.8)
    apply_all(hoop)
    hoop.location = (0, 0, t)
    apply_all(hoop)
    CASK_I.append(along_x(hoop))
for s in (-1, 1):
    ring = prim("torus", "head", (0, 0, 0), R=0.25, r=0.015, seg=20)
    ring.location = (0, 0, s * 0.475)
    apply_all(ring)
    CASK_W.append(along_x(ring))

# tankard at game size, origin at the foot, handle on +X
MUG_W.append(lathe("mug", [(0.0, 0.03), (0.23, 0.03), (0.25, 0.1), (0.24, 0.62), (0.22, 0.64), (0.2, 0.6), (0.0, 0.58)], 16,
                   ripple=0.008, ripples=10))
MUG_M.append(lathe("lip", [(0.215, 0.62), (0.26, 0.62), (0.27, 0.7), (0.215, 0.7)], 16))
MUG_M.append(lathe("foot", [(0.0, 0.0), (0.27, 0.0), (0.27, 0.06), (0.0, 0.06)], 16))
band = prim("torus", "band", (0, 0, 0), R=0.25, r=0.015, seg=16)
band.location = (0, 0, 0.35)
apply_all(band)
MUG_M.append(band)
pts = []
for i in range(9):
    a = -math.pi / 2 + math.pi * i / 8
    pts.append(Vector((0.24 + 0.13 * math.cos(a), 0.36 + 0.18 * math.sin(a), 0)))
for p, q in zip(pts, pts[1:]):
    a, b = Vector(R(*p)), Vector(R(*q))
    o = prim("cyl", "h", (0, 0, 0.5), (0.03, 0.03, 1), seg=6)
    o.scale = (1, 1, (b - a).length + 0.02)
    apply_all(o)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.location = a
    apply_all(o)
    MUG_M.append(o)

PIECES = [join("CaskWood", CASK_W, M_WOOD), join("CaskIron", CASK_I, M_IRON), join("MugWood", MUG_W, M_WOOD), join("MugMetal", MUG_M, M_IRON)]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 3) for d in o.dimensions])

if "--render" in ARGS:
    PIECES[2].location = (2, 0, 0)
    PIECES[3].location = (2, 0, 0)
    for o in PIECES[2:]:
        o.scale = (3, 3, 3)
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
    scene.render.resolution_x, scene.render.resolution_y = 800, 500
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((1, 0, 0.3))
    co.location = tgt + Vector((0.3, -1, 0.4)).normalized() * 5
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "cask.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "ForgeCask.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
        print("SIZE", o.name, "%.4f %.4f %.4f" % (hi.x - lo.x, hi.z - lo.z, hi.y - lo.y))
    print("EXPORTED")
