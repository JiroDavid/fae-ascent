"""Unity Square race banners (2026-12-21): one kit for the nine race banner poles, built over the block ones at the same
sizes. A moulded limestone plinth and cap, an iron pole with a base collar and rings, a crossbar with knobs and loops,
the cloth with soft folds and a swallowtail, top and bottom hems, and a gilded spear finial holding a crystal in a ring.
Cloth and hem take each race's colours in game; the emblems stay. Authored upright (Roblox axes, Y up, cloth on -Z) about
the pole's middle.
blender -b --factory-startup --python art/unity_banners.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "banners")
os.makedirs(OUT, exist_ok=True)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


MATS = {
    "Stone": mat("Stone", hexrgb("c3b7a1"), 0, 0.7),
    "Cap": mat("Cap", hexrgb("ece4d4"), 0, 0.6),
    "Pole": mat("Pole", hexrgb("3a3634"), 0.7, 0.5),
    "Gold": mat("Gold2", hexrgb("b98a3e"), 0.9, 0.3),
    "Cloth": mat("Cloth", hexrgb("78604a"), 0, 0.9),
    "Hem": mat("Hem", hexrgb("584638"), 0, 0.9),
    "Glow": mat("Glow", hexrgb("4dafb5"), 0, 0.2),
}
PARTS = {k: [] for k in MATS}


def R(x, y, z):
    return (-x, z, y)


def box(kind, cx, cy, cz, sx, sy, sz, bevel=0.05):
    o = prim("cube", "b", (0, 0, 0), (sx, sz, sy), bevel=bevel)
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


def lath(kind, prof, seg=16):
    o = lathe("l", prof, seg)
    PARTS[kind].append(o)
    return o


# plinth and cap
box("Stone", 0, -12.75, 0, 5.3, 0.3, 5.3, 0.06)
box("Stone", 0, -11.65, 0, 5.0, 1.95, 5.0, 0.08)
for k in range(4):
    a = k * math.pi / 2
    box("Cap", math.cos(a) * 2.52, -11.65, math.sin(a) * 2.52, 0.06 if k % 2 == 0 else 3.6, 1.3, 3.6 if k % 2 == 0 else 0.06, 0.02)
box("Cap", 0, -10.42, 0, 5.6, 0.22, 5.6, 0.05)
box("Cap", 0, -10.18, 0, 5.2, 0.26, 5.2, 0.05)
# pole with collar and rings
lath("Pole", [(0.75, -10.05), (0.75, -9.75), (0.5, -9.5), (0.36, -9.3), (0.35, 9.6), (0.01, 9.6)], 16)
for y in (-6.0, -1.9, 9.1):
    lath("Gold", [(0.43, y - 0.1), (0.46, y), (0.43, y + 0.1), (0.01, y + 0.1)], 16)
# crossbar with knobs, loops for the cloth
rod_r("Pole", (-3.1, 8.7, 0), (3.1, 8.7, 0), 0.17, 10)
for sx in (1, -1):
    PARTS["Gold"].append(prim("sphere", "knob", R(sx * 3.2, 8.7, 0), (0.24, 0.24, 0.24), smooth=True))
for k in range(6):
    x = -2.25 + k * 0.9
    o = prim("torus", "loop", (0, 0, 0), R=0.24, r=0.04, seg=12)
    o.rotation_euler = (0, math.pi / 2, 0)
    o.location = R(x, 8.62, -0.22)
    apply_all(o)
    PARTS["Pole"].append(o)
# cloth: soft vertical folds, swallowtail bottom; hems
rows = []
NX, NY = 21, 16
for j in range(NY + 1):
    t = j / NY
    row = []
    for i in range(NX):
        u = i / (NX - 1) * 2 - 1
        bottom = -1.4 + 1.3 * max(0.0, 1 - abs(u))
        y = 8.4 + (bottom - 8.4) * t
        z = -0.45 + 0.05 * math.sin(u * math.pi * 3.0) * (0.3 + 0.7 * t)
        row.append(R(u * 2.5, y, z))
    rows.append(row)
PARTS["Cloth"].append(sheet("cloth", rows, 0.12))
box("Hem", 0, 8.4, -0.45, 5.3, 0.45, 0.25, 0.04)
# finial: a gilded spear with a crystal held in a ring on the pole's front
lath("Gold", [(0.3, 9.6), (0.22, 9.8), (0.16, 10.2), (0.01, 10.2)], 12)
PARTS["Gold"].append(prim("torus", "ring", (0, 0, 0), R=0.48, r=0.06, seg=24))
o = PARTS["Gold"][-1]
o.rotation_euler = (math.pi / 2, 0, 0)
o.location = R(0, 10.75, 0)
apply_all(o)
rod_r("Gold", (0, 10.2, 0), (0, 12.6, 0), 0.07, 6)
o = prim("cone", "tip", (0, 0, 0), (0.22, 0.08, 0.6), seg=4, r1=1, r2=0)
o.location = R(0, 12.9, 0)
apply_all(o)
PARTS["Gold"].append(o)
for sx in (1, -1):
    rod_r("Gold", (0, 11.45, 0), (sx * 0.55, 11.75, 0), 0.05, 6)
o = prim("sphere", "crystal", (0, 0, 0), (0.3, 0.3, 0.42), seg=6, rings=4)
o.location = R(0, 10.75, 0)
apply_all(o)
PARTS["Glow"].append(o)

PIECES = [join("Ban" + k, objs, MATS[k]) for k, objs in PARTS.items() if objs]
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
    scene.render.resolution_x, scene.render.resolution_y = 900, 1200
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    tgt = Vector((0, 0, 0))
    for view, d in (("front", Vector((0.3, -1, 0.1))), ("side", Vector((-1, -0.3, 0.2)))):
        co.location = tgt + d.normalized() * 40
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "banner_%s.png" % view)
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "UnityBanners.fbx"), use_selection=True, object_types={"MESH"},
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
