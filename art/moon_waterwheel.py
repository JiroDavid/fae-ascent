"""Moonmere paddle waterwheel (2026-12-21) replacing the block wheel at both Waterside wheels. Radius 4.6, rims at
+-0.9 along the axle. Two rims built of 16 curved felloes with iron joint plates, an inner ring, eight mortised spokes
a side, sixteen buckets (a paddle board and a short lip) between the rims, and a hub with iron bands and wedges.
Pieces: Timber (rims, spokes, hub), Board (buckets), Iron (plates, bands). Origin at the wheel centre, axle along
Blender Y (Roblox Z), so the wheel turns about its own centre.
blender -b --factory-startup --python art/moon_waterwheel.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "waterwheel")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
KIT = bpy.data.collections.new("wheel")
scene.collection.children.link(KIT)
R = 4.6
PREVIEW = {"Timber": (0.3, 0.22, 0.21), "Board": (0.38, 0.3, 0.26), "Iron": (0.15, 0.14, 0.17)}
PARTS = {k: [] for k in PREVIEW}
MATS = {}


def material(kind):
    if kind not in MATS:
        m = bpy.data.materials.new(kind)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*PREVIEW[kind], 1)
        MATS[kind] = m
    return MATS[kind]


def link(bm, kind, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("m")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new("m", me)
    KIT.objects.link(o)
    PARTS[kind].append(o)
    return o


def box(kind, size, m):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return link(bm, kind)


def arc(kind, r0, r1, y0, y1, a0, a1, seg):
    """a curved felloe: an annular sector in the XZ plane between radii r0..r1, y0..y1 along the axle"""
    bm = bmesh.new()
    cols = []
    for i in range(seg + 1):
        a = a0 + (a1 - a0) * i / seg
        c, s = math.cos(a), math.sin(a)
        cols.append([bm.verts.new((c * r, y, s * r)) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))])
    for p, q in zip(cols, cols[1:]):
        for k in range(4):
            bm.faces.new((p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]))
    bm.faces.new(list(reversed(cols[0])))
    bm.faces.new(cols[-1])
    return link(bm, kind)


def rot_y(a):
    return Matrix.Rotation(a, 4, "Y")


N = 16
for side in (-0.9, 0.9):
    for i in range(N):
        a0 = i / N * math.tau + 0.01
        a1 = (i + 1) / N * math.tau - 0.01
        arc("Timber", R - 0.5, R, side - 0.18, side + 0.18, a0, a1, 3)
        # iron plate over the joint
        a = i / N * math.tau
        box("Iron", (0.06, 0.42, 0.62), rot_y(-a) @ Matrix.Translation((R + 0.02, side, 0)))
    # inner ring
    for i in range(8):
        arc("Timber", 2.75, 3.05, side - 0.12, side + 0.12, i / 8 * math.tau + 0.01, (i + 1) / 8 * math.tau - 0.01, 3)
    # spokes
    for i in range(8):
        a = (i + 0.5) / 8 * math.tau
        box("Timber", (R - 0.9, 0.3, 0.34), rot_y(-a) @ Matrix.Translation(((R - 0.6) / 2 + 0.55, side, 0)))
# buckets: a paddle board running between the rims and a lip at its outer edge
for i in range(N):
    a = (i + 0.5) / N * math.tau
    m = rot_y(-a)
    box("Board", (1.5, 1.95, 0.14), m @ Matrix.Translation((R - 0.85, 0, 0)) @ Matrix.Rotation(0.25, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    box("Board", (0.12, 1.95, 0.55), m @ Matrix.Translation((R - 0.2, 0, 0.32)))
    # sole boards close the rim gap between buckets
    box("Board", (0.1, 1.75, 1.6), m @ Matrix.Translation((R - 0.52, 0, 0.9)) @ Matrix.Rotation(-0.2, 4, "Y"))
# hub: a turned drum with iron bands and wedges where the spokes meet it
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.6, radius2=0.6, depth=2.4)
bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.pi / 2, 4, "X"), verts=bm.verts)
link(bm, "Timber", smooth=True)
for y in (-0.95, -0.4, 0.4, 0.95):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.66, radius2=0.66, depth=0.12)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"), verts=bm.verts)
    link(bm, "Iron", smooth=True)
for side in (-0.9, 0.9):
    for i in range(8):
        a = (i + 0.5) / 8 * math.tau
        box("Iron", (0.3, 0.36, 0.2), rot_y(-a) @ Matrix.Translation((0.72, side, 0)))

OBJS = []
for kind, objs in PARTS.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        o.data.materials.clear()
        o.data.materials.append(material(kind))
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    j = bpy.context.active_object
    j.name = j.data.name = "Wheel_" + kind
    OBJS.append(j)
    print("PIECE", j.name, sum(len(p.vertices) - 2 for p in j.data.polygons), [round(v, 2) for v in j.dimensions])

if "--render" in ARGS:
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
    scene.render.resolution_x, scene.render.resolution_y = 1000, 1000
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    co.location = Vector((9, -12, 3))
    co.rotation_euler = (Vector((0, 0, 0)) - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "wheel.png")
    bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    import kit_check
    for o in OBJS:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in OBJS:
        o.select_set(True)
    bpy.context.view_layer.objects.active = OBJS[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonWaterwheel.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    for o in OBJS:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) / 2
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (-c.x, c.z, c.y))
    print("EXPORTED")
