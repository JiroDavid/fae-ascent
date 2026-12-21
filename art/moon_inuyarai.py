"""Moonmere inuyarai (2026-12-21): the curved bamboo screens that stand along the foot of Kyoto machiya walls, set
in front of the Moonmere town houses so the street fronts read Kyoto. One 2-stud segment, cloned along each front.
Roblox axes through R(): length along X, the wall behind at +Z (z = 0.95), the curve bulging toward the street (-Z).
Pieces: InuSlats (bamboo, split slats bent in a quarter curve), InuTies (dark binding bands and the top rail).
blender -b --factory-startup --python art/moon_inuyarai.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "mooninuyarai")
os.makedirs(OUT, exist_ok=True)

M_BAMBOO = mat("Bamboo", (0.42, 0.33, 0.24), 0, 0.7)
M_TIE = mat("Tie", (0.14, 0.12, 0.13), 0, 0.8)
L, H, D = 2.0, 1.45, 0.9


def R(x, y, z):
    return (-x, z, y)


def curve(t):
    """point on the slat curve, t 0 at the foot (out at the street) to 1 at the top (against the wall)"""
    a = t * math.pi / 2
    z = 0.95 - D * math.cos(a)
    y = H * math.sin(a)
    return y, z


def slat(x, w=0.07, th=0.05, n=8):
    verts, faces = [], []
    for i in range(n + 1):
        t = i / n
        y, z = curve(t)
        a = t * math.pi / 2
        nz, ny = -math.sin(a), -math.cos(a)  # normal pointing out and down
        for sx in (-w / 2, w / 2):
            for o in (0.0, th):
                verts.append(R(x + sx, y + ny * o, z + nz * o))
    for i in range(n):
        b, c = i * 4, (i + 1) * 4
        faces += [[b, b + 1, c + 1, c], [b + 2, c + 2, c + 3, b + 3], [b, c, c + 2, b + 2], [b + 1, b + 3, c + 3, c + 1]]
    faces += [[0, 2, 3, 1], [n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2]]
    me = bpy.data.meshes.new("slat")
    me.from_pydata(verts, [], faces)
    o = link(bpy.data.objects.new("slat", me))
    return o


SLATS, TIES = [], []
k = 0
x = -L / 2 + 0.06
while x < L / 2 - 0.04:
    SLATS.append(slat(x, w=0.075 if k % 3 else 0.09))
    x += 0.118
    k += 1
for t in (0.18, 0.55, 0.88):
    y, z = curve(t)
    a = t * math.pi / 2
    o = prim("cube", "tie", (0, 0, 0), (L + 0.02, 0.09, 0.07))
    o.rotation_euler = (a, 0, 0)
    apply_all(o)
    o.location = R(0, y - 0.03 * math.cos(a), z - 0.03 * math.sin(a))
    apply_all(o)
    TIES.append(o)
top = prim("cyl", "rail", (0, 0, 0), (0.06, 0.06, L + 0.04), seg=8)
top.rotation_euler = (0, math.pi / 2, 0)
apply_all(top)
top.location = R(0, H + 0.02, 0.92)
apply_all(top)
TIES.append(top)
foot = prim("cube", "foot", (0, 0, 0), (L, 0.12, 0.08))
foot.location = R(0, 0.06, 0.95 - D - 0.02)
apply_all(foot)
TIES.append(foot)

PIECES = [join("InuSlats", SLATS, M_BAMBOO), join("InuTies", TIES, M_TIE)]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(d, 3) for d in o.dimensions])

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.6, 0.66, 1)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((0.3, -0.9, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 700, 500
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 0.7))
    co.location = tgt + Vector((-0.7, -1, 0.5)).normalized() * 4.5
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "inuyarai.png")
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonInuyarai.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2))
    print("EXPORTED")
