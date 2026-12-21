"""Unity Square Welcome Arch (2026-12-21), rebuilt over the block arch at the same sizes so the nine race shields, their
emblems and the lanterns stay. Two pillars with moulded plinths, banded bevelled shafts and flared capitals; a segmental
arch of separate voussoirs with a projecting keystone; a three-fascia architrave and a dentilled cornice; an attic wall
behind the shields (front -X) with a round pediment carrying the crossed sword and staff and the crystal; a gilded star on
the back. The architrave stays behind the old beam's faces (x +-1.4), which carry the welcome texts. Authored in Roblox axes around the old model's bounding-box centre; R() converts to Blender.
blender -b --factory-startup --python art/unity_arch.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "arch")
os.makedirs(OUT, exist_ok=True)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


MATS = {
    "Main": mat("Main", hexrgb("dcd2bf"), 0, 0.6),
    "Trim": mat("Trim", hexrgb("ece4d4"), 0, 0.6),
    "Dark": mat("Dark", hexrgb("c3b7a1"), 0, 0.7),
    "Gold": mat("Gold2", hexrgb("b98a3e"), 0.9, 0.3),
    "Wood": mat("Wood", hexrgb("7a5a3c"), 0, 0.7),
    "Glow": mat("Glow", hexrgb("4dafb5"), 0, 0.2),
}
PARTS = {k: [] for k in MATS}


def R(x, y, z):
    return (-x, z, y)


def box(kind, cx, cy, cz, sx, sy, sz, bevel=0.06, rot=None):
    """an axis box in Roblox axes (size sx along X, sy up, sz along Z)"""
    o = prim("cube", "b", (0, 0, 0), (sx, sz, sy), bevel=bevel)
    if rot is not None:
        o.rotation_euler = rot
    o.location = R(cx, cy, cz)
    apply_all(o)
    PARTS[kind].append(o)
    return o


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


# ---------------------------------------------------------------- pillars
for sz in (1, -1):
    z = 13.0 * sz
    box("Dark", 0, -13.31, z, 4.2, 0.8, 4.2)
    box("Dark", 0, -12.66, z, 3.9, 0.5, 3.9)
    box("Trim", 0, -12.26, z, 3.5, 0.3, 3.5, 0.1)
    box("Main", 0, -5.31, z, 3.0, 13.6, 3.0, 0.14)
    # sunk panels on the four faces between the bands, framed by a raised edge
    for y0, y1 in ((-11.7, -9.2), (-8.2, -3.7), (-2.7, 1.1)):
        cy, h = (y0 + y1) / 2, (y1 - y0)
        for nx, nz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            box("Trim", nx * 1.52, cy, z + nz * 1.52, 0.06 if nx else 2.0, h, 2.0 if nx else 0.06, 0.02)
            box("Main", nx * 1.53, cy, z + nz * 1.53, 0.06 if nx else 1.7, h - 0.3, 1.7 if nx else 0.06, 0.01)
    for y in (-8.71, -3.21):
        box("Dark", 0, y, z, 3.3, 0.6, 3.3, 0.1)
    # capital: necking, flared echinus, abacus
    box("Dark", 0, 1.32, z, 3.2, 0.25, 3.2, 0.05)
    PARTS["Trim"].append(lathe("echinus", [(2.1, 1.45), (2.35, 1.75), (2.75, 2.0)], 4))
    o = PARTS["Trim"][-1]
    o.rotation_euler = (0, 0, math.pi / 4)
    o.location = R(0, 0, z)
    apply_all(o)
    box("Trim", 0, 2.1, z, 3.9, 0.2, 3.9, 0.05)

# ---------------------------------------------------------------- arch: segmental, centre (y -14.39), mid radius 16.58
YC, RM, DEPTH = -14.39, 16.58, 1.4
A_END = math.asin(11.5 / (RM - DEPTH / 2))
N = 11
for i in range(N):
    a0 = -A_END + (2 * A_END) * i / N + 0.006
    a1 = -A_END + (2 * A_END) * (i + 1) / N - 0.006
    key = i == N // 2
    ri, ro = RM - DEPTH / 2 - (0.15 if key else 0), RM + DEPTH / 2 + (0.35 if key else 0)
    th = 2.6 + (0.3 if key else 0)
    bm = bmesh.new()
    vs = []
    for x in (-th / 2, th / 2):
        for a, r in ((a0, ri), (a1, ri), (a1, ro), (a0, ro)):
            vs.append(bm.verts.new(R(x, YC + math.cos(a) * r, math.sin(a) * r)))
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[k] for k in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("vous")
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new("vous", me))
    bv = o.modifiers.new("bev", "BEVEL")
    bv.width = 0.08
    bv.segments = 2
    apply_all(o)
    PARTS["Trim" if key else "Main"].append(o)
# spandrels: solid wall between the arch's back and the architrave, set back from the voussoir faces
for sz in (1, -1):
    bm = bmesh.new()
    pts = []
    steps = 24
    for k in range(steps + 1):
        a = A_END * k / steps
        r = RM + DEPTH / 2 - 0.05
        pts.append((math.sin(a) * r, YC + math.cos(a) * r))
    pts = [(z, y) for z, y in pts if y < 2.25 and z < 11.45]
    r = RM + DEPTH / 2 - 0.05
    outline = [(pts[0][0], 2.25)] + pts + [(11.5, YC + math.sqrt(r * r - 11.5 ** 2)), (11.5, 2.25)]
    top, bot = [], []
    for x in (-1.15, 1.15):
        ring = [bm.verts.new(R(x, y, sz * z)) for z, y in outline]
        (top if x < 0 else bot).append(ring)
    t, b = top[0], bot[0]
    bm.faces.new(t)
    bm.faces.new(list(reversed(b)))
    n = len(t)
    for k in range(n):
        bm.faces.new([t[k], t[(k + 1) % n], b[(k + 1) % n], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("spandrel")
    bm.to_mesh(me)
    bm.free()
    PARTS["Main"].append(link(bpy.data.objects.new("spandrel", me)))

# ---------------------------------------------------------------- entablature
box("Main", 0, 2.55, 0, 2.6, 0.72, 30.0, 0.05)
box("Main", 0, 3.27, 0, 2.7, 0.72, 30.1, 0.05)
box("Trim", 0, 3.75, 0, 2.74, 0.24, 30.3, 0.04)
box("Main", 0, 4.35, 0, 2.72, 0.96, 30.2, 0.05)
for k in range(-36, 37):
    for sx in (1, -1):
        box("Trim", sx * 1.48, 4.62, k * 0.41, 0.16, 0.26, 0.22, 0)
box("Trim", 0, 5.04, 0, 3.3, 0.5, 31.0, 0.08)

# ---------------------------------------------------------------- attic behind the shields, round pediment with the crest
box("Main", 0.48, 6.9, 0, 0.62, 3.2, 25.6, 0.05)
box("Trim", 0.48, 8.6, 0, 0.9, 0.24, 26.0, 0.05)
for z in (-12.7, 12.7):
    box("Trim", 0.48, 6.9, z, 0.9, 3.2, 0.5, 0.05)
# pediment: a half disc over the middle three shields
bm = bmesh.new()
segs = 20
for x in (0.17, 0.79):
    ring = [bm.verts.new(R(x, 8.72, -3.6))] + [bm.verts.new(R(x, 8.72 + math.sin(math.pi * k / segs) * 3.1, -3.6 * math.cos(math.pi * k / segs))) for k in range(segs + 1)]
bm.verts.ensure_lookup_table()
n = segs + 2
f0 = [bm.verts[k] for k in range(n)]
f1 = [bm.verts[n + k] for k in range(n)]
bm.faces.new(f0)
bm.faces.new(list(reversed(f1)))
for k in range(n):
    bm.faces.new([f0[k], f0[(k + 1) % n], f1[(k + 1) % n], f1[k]])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("pediment")
bm.to_mesh(me)
bm.free()
PARTS["Main"].append(link(bpy.data.objects.new("pediment", me)))
rim = prim("torus", "rim", (0, 0, 0), R=3.55, r=0.14, seg=40)
rim.rotation_euler = (0, math.pi / 2, 0)
rim.location = R(0.15, 8.72, 0)
apply_all(rim)
bm = bmesh.new()
bm.from_mesh(rim.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 8.6], context="VERTS")
bm.to_mesh(rim.data)
bm.free()
PARTS["Trim"].append(rim)
PARTS["Gold"].append(star("backstar", R(0.82, 10.2, 0), 1.3, 0.5, 8, 0.12, face=(-1, 0, 0)))
# crest on the front: sword and staff crossed, crystal at the crossing, small crystal on the staff head
cx = -0.35
d1 = Vector((0, math.cos(math.radians(35)), math.sin(math.radians(35))))
d2 = Vector((0, math.cos(math.radians(35)), -math.sin(math.radians(35))))
c = Vector((cx, 10.69, 0))
blade0, blade1 = c - d1 * 2.4, c + d1 * 2.2
rod_r("Gold", tuple(blade0), tuple(blade1), 0.16, 4)
g = c - d1 * 0.95
q = Vector((0, -d1.z, d1.y))
rod_r("Gold", tuple(g - q * 0.95), tuple(g + q * 0.95), 0.13, 8)
rod_r("Wood", tuple(c - d1 * 3.0), tuple(c - d1 * 2.4), 0.13, 8)
PARTS["Gold"].append(prim("sphere", "pommel", R(*(c - d1 * 3.1)), (0.2, 0.2, 0.2), smooth=True))
rod_r("Wood", tuple(c - d2 * 3.0), tuple(c + d2 * 2.8), 0.14, 10)
for f in (-2.0, 1.4, 2.6):
    p = c + d2 * f
    rod_r("Gold", tuple(p - d2 * 0.08), tuple(p + d2 * 0.08), 0.18, 10)
o = prim("sphere", "crystal", (0, 0, 0), (0.62, 0.62, 0.85), seg=8, rings=4)
o.location = R(cx - 0.15, 10.69, 0)
apply_all(o)
PARTS["Glow"].append(o)
o = prim("sphere", "crystal2", (0, 0, 0), (0.36, 0.36, 0.52), seg=6, rings=4)
o.rotation_euler = Vector(R(*d2)).to_track_quat("Z", "Y").to_euler()
o.location = R(*(c + d2 * 3.25))
apply_all(o)
PARTS["Glow"].append(o)

PIECES = [join("Arch" + k, objs, MATS[k]) for k, objs in PARTS.items()]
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
    so.rotation_euler = Vector((0.6, 0.4, -0.7)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1400, 1100
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, -1))
    # Blender +X is Roblox -X, the front
    for view, d in (("front", Vector((1, -0.25, 0.1))), ("back", Vector((-1, 0.4, 0.25))), ("close", Vector((1, 0.5, 0.6)))):
        co.location = tgt + d.normalized() * (55 if view != "close" else 28) + (Vector((0, 0, 8)) if view == "close" else Vector())
        aim = tgt + (Vector((0, 0, 9)) if view == "close" else Vector())
        co.rotation_euler = (aim - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "arch_%s.png" % view)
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "UnityArch.fbx"), use_selection=True, object_types={"MESH"},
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
