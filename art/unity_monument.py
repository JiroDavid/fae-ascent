"""Unity Monument (2026-12-21): the centrepiece of Unity Square, rebuilt over the block version at the same sizes so the
nine race shields, their emblems and the plaque stay where they are. A two-step round base, a drum with pilasters between
the shields, a moulded cornice, a great marble sword planted point-down in it with a gilded hilt, a wooden mage staff
leaning across it with a crystal, and the large crystal above the pommel with a gilded orbit ring. Sword x magic.
Authored in Roblox axes relative to the model pivot (R() converts to Blender: Roblox (X, Y, Z) is Blender (-X, Z, Y)).
blender -b --factory-startup --python art/unity_monument.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "monument")
os.makedirs(OUT, exist_ok=True)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


MATS = {
    "Step": mat("Step", hexrgb("c3b7a1"), 0, 0.7),
    "Drum": mat("Drum", hexrgb("dcd2bf"), 0, 0.6),
    "Cornice": mat("Cornice", hexrgb("ece4d4"), 0, 0.6),
    "Blade": mat("Blade", hexrgb("ece4d4"), 0, 0.35),
    "Gold": mat("Gold2", hexrgb("b98a3e"), 0.9, 0.3),
    "Grip": mat("Grip", hexrgb("5e4531"), 0, 0.7),
    "Staff": mat("Staff", hexrgb("7a5a3c"), 0, 0.7),
    "Glow": mat("Glow", hexrgb("4dafb5"), 0, 0.2),
}
PARTS = {k: [] for k in MATS}


def R(x, y, z):
    return (-x, z, y)


def ring_lathe(name, prof, seg=48):
    """lathe from (radius, roblox_y) stations around the vertical axis"""
    return lathe(name, [(r, y) for r, y in prof], seg)


def rod_r(name, a, b, r, seg=12):
    a, b = Vector(R(*a)), Vector(R(*b))
    o = prim("cyl", name, (0, 0, 0.5), (r, r, 1), seg=seg)
    o.scale = (1, 1, (b - a).length)
    apply_all(o)
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    o.location = a
    apply_all(o)
    return o


# ---------------------------------------------------------------- base
Y0 = -14.38
# lower step with a rounded nosing and a plinth roll; upper step the same, smaller
PARTS["Step"].append(ring_lathe("step1", [(8.85, Y0), (9.0, Y0 + 0.15), (9.0, Y0 + 0.95), (8.9, Y0 + 1.12), (8.7, Y0 + 1.2), (0.01, Y0 + 1.2)], 64))
PARTS["Step"].append(ring_lathe("step2", [(7.15, Y0 + 1.1), (7.25, Y0 + 1.3), (7.25, Y0 + 2.15), (7.15, Y0 + 2.32), (6.95, Y0 + 2.4), (0.01, Y0 + 2.4)], 56))
yd = Y0 + 2.4  # drum foot -11.98
# drum: a base moulding (torus and scotia), the plain shaft at r 5.5, a necking band under the cornice
PARTS["Drum"].append(ring_lathe("drum", [(5.95, yd), (5.95, yd + 0.18), (5.8, yd + 0.3), (5.62, yd + 0.38), (5.5, yd + 0.5),
                                          (5.5, yd + 3.55), (5.6, yd + 3.62), (5.6, yd + 3.85), (5.5, yd + 4.0), (0.01, yd + 4.0)], 64))
# pilasters between the shields (shields every 40 degrees from +X, pilasters at 20 + 40k), with capitals and bases
for k in range(9):
    a = math.radians(20 + 40 * k)
    cx, cz = math.cos(a) * 5.5, math.sin(a) * 5.5
    for y, h, w, d in ((yd + 2.05, 3.0, 0.55, 0.36), (yd + 0.62, 0.22, 0.75, 0.48), (yd + 3.48, 0.22, 0.75, 0.48)):
        o = prim("cube", "pil", (0, 0, 0), (d * 2, w, h), bevel=0.03)
        o.rotation_euler = (0, 0, -a + math.pi)  # cube x across the radius in Blender after the axis swap
        o.location = R(cx, y, cz)
        apply_all(o)
        PARTS["Drum"].append(o)
yc = yd + 4.0  # cornice foot -7.98
PARTS["Cornice"].append(ring_lathe("cornice", [(5.55, yc), (5.75, yc + 0.08), (6.0, yc + 0.22), (6.12, yc + 0.32), (6.12, yc + 0.5), (6.0, yc + 0.6),
                                                (4.4, yc + 0.6), (4.1, yc + 0.8), (0.01, yc + 0.8)], 64))
ytop = yc + 0.6  # -7.38, the cornice deck; a low socket ring at the sword's foot
PARTS["Cornice"].append(ring_lathe("socket", [(1.9, ytop + 0.18), (1.7, ytop + 0.4), (1.2, ytop + 0.5), (0.01, ytop + 0.5)], 32))

# ---------------------------------------------------------------- sword: blade along +Y from the socket to the guard; width along Z
bm = bmesh.new()
stations = [(ytop + 0.1, 0.12, 0.08), (ytop + 1.3, 0.62, 0.2), (5.45, 0.68, 0.22)]
ring = []
for y, w, t in stations:
    vs = [bm.verts.new(R(0, y, w)), bm.verts.new(R(t, y, 0)), bm.verts.new(R(0, y, -w)), bm.verts.new(R(-t, y, 0))]
    ring.append(vs)
for i in range(len(ring) - 1):
    for k in range(4):
        a, b = ring[i][k], ring[i][(k + 1) % 4]
        bm.faces.new([a, b, ring[i + 1][(k + 1) % 4], ring[i + 1][k]])
bm.faces.new(ring[-1])
bm.faces.new(list(reversed(ring[0])))
me = bpy.data.meshes.new("blade")
bm.to_mesh(me)
bm.free()
PARTS["Blade"].append(link(bpy.data.objects.new("blade", me)))
# a raised ridge in a fuller on both faces
for sx in (1, -1):
    PARTS["Blade"].append(rod_r("fuller", (sx * 0.2, ytop + 2.0, 0), (sx * 0.2, 5.1, 0), 0.07, 6))
yg = 5.92
# gilded crossguard with down-curled quillon tips and a central star boss
for sz in (1, -1):
    pts = [(0, yg, 0)] + [(0, yg + 0.12 * math.sin(t * 1.4) - 0.5 * t * t * (t > 0.7), sz * 2.55 * t) for t in [i / 8 for i in range(1, 9)]]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        PARTS["Gold"].append(rod_r("quillon", a, b, 0.3 - 0.13 * i / 8, 10))
    PARTS["Gold"].append(prim("sphere", "qtip", R(0, pts[-1][1] - 0.05, pts[-1][2]), (0.26, 0.26, 0.26), smooth=True))
PARTS["Gold"].append(prim("sphere", "boss", R(0, yg, 0), (0.55, 0.5, 0.45), smooth=True))
for sx in (1, -1):
    PARTS["Gold"].append(star("guardstar", R(sx * 0.5, yg, 0), 0.45, 0.17, 8, 0.1, face=(-sx, 0, 0)))
PARTS["Gold"].append(ring_lathe("langet", [(0.5, yg - 0.75), (0.28, yg - 0.3), (0.35, yg)], 16))
PARTS["Grip"].append(rod_r("grip", (0, yg + 0.2, 0), (0, 8.55, 0), 0.28, 12))
for k in range(7):
    o = prim("torus", "wrap", R(0, yg + 0.45 + k * 0.34, 0), R=0.29, r=0.06, seg=14)
    PARTS["Gold"].append(o)
PARTS["Gold"].append(ring_lathe("pommel", [(0.3, 8.5), (0.55, 8.7), (0.6, 8.95), (0.45, 9.3), (0.18, 9.45), (0.01, 9.5)], 20))
# the large crystal above the pommel and its gilded orbit (old 16-bar ring: radius about 2.5, tilted)
CY = 12.02
cr = prim("sphere", "crystal", R(0, CY, 0), (1.05, 1.05, 1.5), seg=8, rings=4)
PARTS["Glow"].append(cr)
PARTS["Gold"].append(rod_r("prong", (0, 9.4, 0), (0, CY - 1.3, 0), 0.12, 8))
for k in range(4):
    a = k * math.pi / 2 + math.pi / 4
    PARTS["Gold"].append(rod_r("claw", (0, CY - 1.3, 0), (math.cos(a) * 0.75, CY - 0.6, math.sin(a) * 0.75), 0.09, 6))
orbit = prim("torus", "orbit", (0, 0, 0), R=2.45, r=0.1, seg=48)
orbit.rotation_euler = (math.radians(70), math.radians(25), 0)
orbit.location = R(0, CY - 0.4, 0)
apply_all(orbit)
PARTS["Gold"].append(orbit)
for k in range(3):
    a = k * math.tau / 3
    s = prim("sphere", "orbstar", (0, 0, 0), (0.22, 0.22, 0.22), smooth=True)
    p = Vector((math.cos(a) * 2.45, math.sin(a) * 2.45, 0))
    p.rotate(orbit.rotation_euler if False else __import__("mathutils").Euler((math.radians(70), math.radians(25), 0)))
    s.location = Vector(R(0, CY - 0.4, 0)) + p
    apply_all(s)
    PARTS["Glow"].append(s)

# ---------------------------------------------------------------- staff leaning across the sword, foot on the cornice deck
top = Vector((0.7, 9.1, 4.0))
axis = Vector((0, 0.88, 0.47)).normalized()
t = (top.y - ytop) / axis.y
foot = top - axis * t
PARTS["Staff"].append(rod_r("staff", tuple(foot), tuple(top), 0.27, 12))
for f in (0.15, 0.55, 0.93):
    p = foot + (top - foot) * f
    o = rod_r("band", tuple(p - axis * 0.12), tuple(p + axis * 0.12), 0.32, 12)
    PARTS["Gold"].append(o)
PARTS["Gold"].append(rod_r("ferrule", tuple(foot), tuple(foot + axis * 0.4), 0.3, 12))
# staff head: a gilded crescent cradling the small crystal
cc = Vector((0.7, 9.92, 4.41))
PARTS["Gold"].append(rod_r("neck", tuple(top), tuple(cc - axis * 0.45), 0.2, 10))
for sgn in (1, -1):
    side = Vector((sgn * 0.62, 0, 0))
    pts = [cc - axis * 0.45 + side * (math.sin(u * math.pi / 2)) + axis * (0.9 * u * u) for u in [i / 5 for i in range(6)]]
    for a, b in zip(pts, pts[1:]):
        PARTS["Gold"].append(rod_r("crescent", tuple(a), tuple(b), 0.1, 8))
sc = prim("sphere", "crystal2", (0, 0, 0), (0.48, 0.48, 0.72), seg=6, rings=4)
sc.rotation_euler = Vector(R(*axis)).to_track_quat("Z", "Y").to_euler()
sc.location = R(*cc)
apply_all(sc)
PARTS["Glow"].append(sc)

PIECES = []
for k, objs in PARTS.items():
    PIECES.append(join("Mon" + k, objs, MATS[k]))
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
    scene.render.resolution_x, scene.render.resolution_y = 1200, 1000
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, -1))
    for view, d in (("a", Vector((0.4, -1, 0.25))), ("b", Vector((-1, 0.3, 0.35))), ("c", Vector((0.9, 0.7, 0.6)))):
        co.location = tgt + d.normalized() * 52
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "monument_%s.png" % view)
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "UnityMonument.fbx"), use_selection=True, object_types={"MESH"},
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
