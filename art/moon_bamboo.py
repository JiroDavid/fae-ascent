"""Moonmere bamboo (2026-12-21) for the Kyoto grove, replacing cylinder culms, disc nodes and flat leaf blocks.
Three culm variants, each split into Culm (segmented, tapering, a raised ring and a sheath scar at every node), Node
(the darker node rings and the thin branches) and Leaf (sprays of narrow lanceolate leaves folded on the midrib,
drooping, given a little thickness so both sides render). Height 18, base diameter 0.6; Studio scales each culm.
1 unit = 1 stud, origin at the culm foot.
blender -b --factory-startup --python art/moon_bamboo.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Quaternion

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "bamboo")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
KIT = bpy.data.collections.new("bamboo")
scene.collection.children.link(KIT)
H, D = 18.0, 0.6
PREVIEW = {"Culm": (0.36, 0.5, 0.38), "Node": (0.26, 0.42, 0.35), "Leaf": (0.26, 0.42, 0.35)}
MATS = {}


def material(kind):
    if kind not in MATS:
        m = bpy.data.materials.new(kind)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*PREVIEW[kind], 1)
        MATS[kind] = m
    return MATS[kind]


def finish(bm, name, kind, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(material(kind))
    o = bpy.data.objects.new(name, me)
    KIT.objects.link(o)
    return o


def ring(bm, z, r, seg, lean):
    return [bm.verts.new((math.cos(i / seg * math.tau) * r + lean.x * z, math.sin(i / seg * math.tau) * r + lean.y * z, z)) for i in range(seg)]


def bridge(bm, a, b):
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))


def culm(name, seed):
    r = random.Random(seed)
    seg = 10
    lean = Vector((r.uniform(-0.01, 0.01), r.uniform(-0.01, 0.01), 0))
    # node heights: short internodes at the foot, longer up the culm
    zs, z = [0.0], 0.0
    step = 0.7
    while z < H - 0.6:
        z = min(H, z + step)
        zs.append(z)
        step = min(1.9, step * 1.12 + r.uniform(-0.05, 0.08))
    if zs[-1] < H:
        zs.append(H)
    bm = bmesh.new()
    nodes = bmesh.new()
    prev = None
    first = None
    for k, z in enumerate(zs):
        t = z / H
        rad = D / 2 * (1 - 0.45 * t ** 1.6)
        if prev is None:
            prev = ring(bm, z, rad, seg, lean)
            first = prev
            continue
        # internode: slight swelling below the node, then the raised node ring
        mid = ring(bm, z - 0.12, rad * 0.98, seg, lean)
        bridge(bm, prev, mid)
        top = ring(bm, z, rad * 1.0, seg, lean)
        bridge(bm, mid, top)
        prev = top
        # node: a darker raised band and a sheath scar ring just under it
        nr = rad * 1.12
        a = ring(nodes, z - 0.05, nr * 0.96, seg, lean)
        b = ring(nodes, z + 0.02, nr, seg, lean)
        c = ring(nodes, z + 0.07, nr * 0.9, seg, lean)
        bridge(nodes, a, b)
        bridge(nodes, b, c)
        nodes.faces.new(list(reversed(a)))
        nodes.faces.new(c)
    bm.faces.new(list(reversed(first)))
    bm.faces.new(prev)
    co = finish(bm, name + "_Culm", "Culm", smooth=True)
    # branches and leaf sprays from the upper nodes
    leaves = bmesh.new()
    for k, z in enumerate(zs):
        if z < H * 0.36 or z > H - 0.2:
            continue
        t = z / H
        rad = D / 2 * (1 - 0.45 * t ** 1.6)
        for side in range(r.choice((2, 2, 3))):
            ang = r.uniform(0, math.tau) if side == 0 else ang + math.pi + r.uniform(-0.5, 0.5)
            out = Vector((math.cos(ang), math.sin(ang), 0))
            blen = r.uniform(1.0, 2.2) * (1.15 - t * 0.4)
            base = Vector((lean.x * z, lean.y * z, z)) + out * rad
            tip = base + out * blen + Vector((0, 0, blen * r.uniform(0.25, 0.55)))
            # branch: a thin 4-sided twig
            d = (tip - base).normalized()
            q = d.to_track_quat("Z", "Y")
            w = 0.035
            rb = [nodes.verts.new(base + q @ Vector((math.cos(i * math.pi / 2) * w, math.sin(i * math.pi / 2) * w, 0))) for i in range(4)]
            rt = [nodes.verts.new(tip + q @ Vector((math.cos(i * math.pi / 2) * w * 0.5, math.sin(i * math.pi / 2) * w * 0.5, 0))) for i in range(4)]
            bridge(nodes, rb, rt)
            nodes.faces.new(rt)
            # a spray of leaves fanning from the branch end and along it
            for j in range(r.randint(8, 12)):
                u = r.uniform(0.45, 1.0)
                at = base.lerp(tip, u)
                yaw = ang + r.uniform(-1.3, 1.3)
                leaf(leaves, at, yaw, r.uniform(1.6, 2.5), r.uniform(0.26, 0.36), r.uniform(0.35, 0.9), r)
    no = finish(nodes, name + "_Node", "Node")
    lo = finish(leaves, name + "_Leaf", "Leaf")
    s = lo.modifiers.new("s", "SOLIDIFY")
    s.thickness = 0.025
    s.offset = 0
    return [co, no, lo]


def leaf(bm, at, yaw, length, width, droop, r):
    """a narrow lanceolate leaf: 5 stations along the midrib, folded (V section), arching down toward the tip"""
    pts = []
    fold = 0.32
    for i in range(6):
        u = i / 5
        wid = width * math.sin(math.pi * min(1, u * 1.15)) ** 0.8 * (1 - u * 0.35)
        x = u * length
        z = 0.25 * length * u - droop * length * u * u
        pts.append((x, z, wid))
    rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(r.uniform(-0.25, 0.25), 3, "X")
    mid, left, right = [], [], []
    for x, z, wid in pts:
        mid.append(bm.verts.new(at + rot @ Vector((x, 0, z))))
        left.append(bm.verts.new(at + rot @ Vector((x, wid / 2, z + wid * fold))))
        right.append(bm.verts.new(at + rot @ Vector((x, -wid / 2, z + wid * fold))))
    for i in range(5):
        if i == 4:
            bm.faces.new((left[i], mid[i], mid[i + 1]))
            bm.faces.new((mid[i], right[i], mid[i + 1]))
        else:
            bm.faces.new((left[i], mid[i], mid[i + 1], left[i + 1]))
            bm.faces.new((mid[i], right[i], right[i + 1], mid[i + 1]))
    # merge the collapsed stem-end verts later via degenerate fix


SETS = [culm("BambooA", 3), culm("BambooB", 8), culm("BambooC", 21)]
for objs in SETS:
    for o in objs:
        print("PIECE", o.name, len(o.data.polygons), [round(v, 2) for v in o.dimensions])

if "--render" in ARGS:
    for k, objs in enumerate(SETS):
        for o in objs:
            o.location.x += (k - 1) * 4
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.6, 0.65, 0.75, 1)
    bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.4
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((-0.4, 0.8, -0.7)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 900, 1300
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for view, tgt, dist in (("all", Vector((0, 0, 9)), 34), ("close", Vector((0, 0, 13)), 9)):
        co.location = tgt + Vector((0.2, -1, 0.05)).normalized() * dist
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "bamboo_%s.png" % view)
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    allo = [o for objs in SETS for o in objs]
    for o in allo:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in allo:
        o.select_set(True)
    bpy.context.view_layer.objects.active = allo[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonBamboo.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in allo:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y), len(o.data.polygons))
    print("EXPORTED")
