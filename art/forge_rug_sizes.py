"""Rug size set (2026-12-22, A6b): the woven rug of art/forge_feast.py (field, border rings, crossed-blade lozenge
medallion, corner stars, short-end fringe) built at every width 4..16 (step 2) and depth 3..12 (step 1), so
HomelandInteriors picks the nearest size instead of stretching the 12 x 10 rug (which squashed or smeared the
medallion). The medallion scales with the smaller side and keeps its shape; small rugs drop the inner ring and the
corner stars when they would crowd. Same Roblox axes and floor origin as forge_feast.py; vertical extents match it
(field 0..0.125, border 0..0.16, fringe 0.01..0.05) so the code keeps its height offsets. Names: RugField_8x6.
blender -b --factory-startup --python art/forge_rug_sizes.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "rugsizes")
os.makedirs(OUT, exist_ok=True)

M_RUGA = mat("RugBase", (0.24, 0.22, 0.22), 0, 0.95)
M_RUGB = mat("RugBorder", (0.44, 0.19, 0.12), 0, 0.95)
P = {}
SUF = ""


def R(x, y, z):
    return (-x, z, y)


def add(key, o):
    P.setdefault(key + SUF, []).append(o)
    return o


def box(key, size, pos, bevel=0.01, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = (rot[0], rot[2], rot[1])
    apply_all(o)
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


def place(key, o, pos):
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


def lozenge(key, r, y, sx=1.0, sz=0.8):
    o = prim("cyl", "loz", (0, 0, 0), (r, r, 0.03), seg=4)
    o.scale = (sx, sz, 1)
    apply_all(o)
    return place(key, o, (0, y, 0))


BASE = {"RugField": M_RUGA, "RugBorder": M_RUGB, "RugFringe": M_RUGB}
DONE = []
SIZES = [(w, d) for w in range(4, 17, 2) for d in range(3, 13)]
for (W, D) in SIZES:
    SUF = "_%dx%d" % (W, D)
    W, D = float(W), float(D)
    m = min(W, D)
    t = 0.6 if m >= 5 else 0.4
    box("RugField", (W - 2 * t, 0.08, D - 2 * t), (0, 0.04, 0))
    rings = [(W, D, t)]
    if m >= 6:
        rings.append((W - 2.4, D - 2.4, 0.25))
    for (w, d, tt) in rings:
        box("RugBorder", (w, 0.1, tt), (0, 0.05, d / 2 - tt / 2))
        box("RugBorder", (w, 0.1, tt), (0, 0.05, -d / 2 + tt / 2))
        box("RugBorder", (tt, 0.1, d - 2 * tt), (w / 2 - tt / 2, 0.05, 0))
        box("RugBorder", (tt, 0.1, d - 2 * tt), (-w / 2 + tt / 2, 0.05, 0))
    # medallion in proportion to the smaller side: the 12 x 10 rug has a 2.6 lozenge on a 10-deep field
    s = min(W / 12.0, D / 10.0, 1.0)
    lozenge("RugBorder", 2.6 * s, 0.095)
    lozenge("RugField", 2.1 * s, 0.11)
    for sd in (-1, 1):
        box("RugBorder", (2.6 * s, 0.03, max(0.08, 0.16 * s)), (0, 0.13, 0), bevel=0, rot=(0, sd * 0.6, 0))
    st3 = prim("cyl", "star3", (0, 0, 0), (0.5 * max(s, 0.5), 0.5 * max(s, 0.5), 0.03), seg=4)
    place("RugBorder", st3, (0, 0.145, 0))
    if m >= 6 and (W / 2 - 2.0) > 2.6 * s + 0.6:
        for sx in (-1, 1):
            for sz in (-1, 1):
                c = prim("cyl", "corner", (0, 0, 0), (0.55, 0.55, 0.03), seg=4)
                place("RugBorder", c, (sx * (W / 2 - 2.0), 0.095, sz * (D / 2 - 2.0)))
    n = max(6, int(round((D - 1) / 0.53)) + 1)
    for sx in (-1, 1):
        for k in range(n):
            box("RugFringe", (0.4, 0.04, 0.08), (sx * (W / 2 + 0.2), 0.03, -D / 2 + 0.5 + k * (D - 1) / (n - 1)), bevel=0)
    # join this size now, so the scene stays small and every later operator stays fast
    for key in [k for k in P if k.endswith(SUF)]:
        DONE.append(join(key, P.pop(key), BASE[key.rsplit("_", 1)[0]]))

PIECES = DONE
tris = 0
for o in PIECES:
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    tris += t
print("PIECES", len(PIECES), "TRIS", tris)

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.6, 0.66, 1)
    bg.inputs["Strength"].default_value = 1.0
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 700, 500
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for (W, D) in ((4, 3), (6, 4), (8, 6), (12, 10), (16, 4), (16, 12)):
        want = {n + "_%dx%d" % (W, D) for n in BASE}
        for o in PIECES:
            o.hide_render = o.name not in want
        co.location = Vector((0, -0.01, max(W, D) * 1.3))
        co.rotation_euler = (0, 0, 0)
        scene.render.filepath = os.path.join(OUT, "rug_%dx%d.png" % (W, D))
        bpy.ops.render.render(write_still=True)
    for o in PIECES:
        o.hide_render = False

if "--export" in ARGS:
    import kit_check
    for o in PIECES:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bad = 0
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        cx, cz = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
        if abs(cx) > 1e-3 or abs(cz) > 1e-3:
            bad += 1
            print("OFFCENTRE", o.name, cx, cz)
        print("BOX", o.name, "%.3f %.3f %.3f" % (hi.x - lo.x, hi.z - lo.z, hi.y - lo.y), "ymid %.4f" % ((lo.z + hi.z) / 2))
    print("OFFCENTRE_COUNT", bad)
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "RugSizes.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    print("EXPORTED")
