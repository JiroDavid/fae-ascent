"""Moonmere noren (2026-12-21): the split door curtain hung on 244 Moonmere doorways, replacing two flat fabric slabs and a
stick. A turned rod with end caps; two panels with soft folds and a sleeve over the rod; a cream crescent crest split
across the two panels. Origin at the old cloth centre, front -Z (Roblox axes; R() converts to Blender).
blender -b --factory-startup --python art/moon_noren.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "noren")
os.makedirs(OUT, exist_ok=True)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


MATS = {
    "Rod": mat("Rod", hexrgb("4e3836"), 0, 0.6),
    "Cloth": mat("Cloth", hexrgb("223a4e"), 0, 0.9),
    "Mark": mat("Mark", hexrgb("d6c8aa"), 0, 0.9),
}
PARTS = {k: [] for k in MATS}


def R(x, y, z):
    return (-x, z, y)


def rod_r(kind, a, b, r, seg=10):
    a, b = Vector(R(*a)), Vector(R(*b))
    o = prim("cyl", "r", (0, 0, 0.5), (r, r, 1), seg=seg)
    o.scale = (1, 1, (b - a).length)
    apply_all(o)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.location = a
    apply_all(o)
    PARTS[kind].append(o)
    return o


def fold(x, y):
    return 0.035 * math.sin(x * 9.0) * (0.4 + 0.6 * (0.85 - y) / 1.7)


rod_r("Rod", (-1.8, 0.9, 0), (1.8, 0.9, 0), 0.07, 12)
for sx in (1, -1):
    PARTS["Rod"].append(prim("sphere", "cap", R(sx * 1.84, 0.9, 0), (0.11, 0.11, 0.11), smooth=True))
for sx in (1, -1):
    x0, x1 = sx * 0.045, sx * 1.595
    lo, hi = min(x0, x1), max(x0, x1)
    rows = []
    for j in range(13):
        y = 0.8 - j / 12 * 1.65
        row = []
        for i in range(11):
            x = lo + (hi - lo) * i / 10
            row.append(R(x, y, fold(x, y)))
        rows.append(row)
    PARTS["Cloth"].append(sheet("panel", rows, 0.05))
    # sleeve: the panel's top folded over the rod
    s = prim("cyl", "sleeve", (0, 0, 0), (0.12, 0.12, hi - lo), seg=12)
    s.rotation_euler = (0, math.pi / 2, 0)
    s.location = R((lo + hi) / 2, 0.88, 0)
    apply_all(s)
    PARTS["Cloth"].append(s)
# crest: a crescent moon centred on the split, drawn as two arcs of a thick ring offset into a crescent
bm = bmesh.new()
N = 24
outer, inner = [], []
for k in range(N + 1):
    a = math.pi * 0.3 + math.pi * 1.4 * k / N
    po = (math.cos(a) * 0.42, 0.05 + math.sin(a) * 0.42)
    pi_ = (math.cos(a) * 0.36 + 0.14 * math.sin(a) ** 2, 0.05 + math.sin(a) * 0.36)
    outer.append(po)
    inner.append(pi_)
verts_f, verts_b = [], []
for (ox, oy), (ix, iy) in zip(outer, inner):
    for z, store in ((-0.07, verts_f), (-0.045, verts_b)):
        store.append((bm.verts.new(R(ox, oy, z + fold(ox, oy))), bm.verts.new(R(ix, iy, z + fold(ix, iy)))))
for k in range(N):
    a0, b0 = verts_f[k]
    a1, b1 = verts_f[k + 1]
    bm.faces.new([a0, a1, b1, b0])
    c0, d0 = verts_b[k]
    c1, d1 = verts_b[k + 1]
    bm.faces.new([d0, d1, c1, c0])
    bm.faces.new([c0, c1, a1, a0])
    bm.faces.new([b0, b1, d1, d0])
bm.faces.new([verts_f[0][0], verts_f[0][1], verts_b[0][1], verts_b[0][0]])
bm.faces.new([verts_f[N][1], verts_f[N][0], verts_b[N][0], verts_b[N][1]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("crest")
bm.to_mesh(me)
bm.free()
PARTS["Mark"].append(link(bpy.data.objects.new("crest", me)))

PIECES = [join("Noren" + k, objs, MATS[k]) for k, objs in PARTS.items()]
for o in PIECES:
    print("PIECE", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.75, 1)
    bg.inputs["Strength"].default_value = 0.7
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((-0.4, 0.7, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1000, 700
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for view, d in (("front", Vector((0.25, -1, 0.1))), ("three", Vector((0.8, -0.7, 0.3)))):
        co.location = d.normalized() * 6
        co.rotation_euler = (-co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "noren_%s.png" % view)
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonNoren.fbx"), use_selection=True, object_types={"MESH"},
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
