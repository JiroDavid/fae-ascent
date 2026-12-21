"""Unity Square bandstand (2026-12-21), rebuilt over the block one at the same sizes: a round two-step stage with moulded
nosings, eight columns with bases and capitals, a ring beam and wide soffit, a flared terracotta roof with eight ribs, a
small open cupola, and a gilded lyre finial under the crystal. The music stands, harp, floor boards and lanterns stay;
short iron hangers now carry the lanterns. Authored in Roblox axes around the old model's bounding-box centre.
blender -b --factory-startup --python art/unity_bandstand.py -- [--render] [--export]
"""
import bpy, bmesh, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "bandstand")
os.makedirs(OUT, exist_ok=True)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


MATS = {
    "Step": mat("Step", hexrgb("c3b7a1"), 0, 0.7),
    "Stage": mat("Stage", hexrgb("dcd2bf"), 0, 0.6),
    "Trim": mat("Trim", hexrgb("ece4d4"), 0, 0.6),
    "Roof": mat("Roof", hexrgb("d2704f"), 0, 0.7),
    "Gold": mat("Gold2", hexrgb("b98a3e"), 0.9, 0.3),
    "Iron": mat("Iron", hexrgb("3a3634"), 0.7, 0.5),
}
PARTS = {k: [] for k in MATS}


def R(x, y, z):
    return (-x, z, y)


def lath(kind, prof, seg=64, ripple=0.0, ripples=0):
    o = lathe("l", prof, seg, ripple=ripple, ripples=ripples)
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


# stage
lath("Step", [(11.4, -9.1), (11.5, -9.0), (11.5, -8.42), (11.4, -8.3), (11.2, -8.28), (0.01, -8.28)])
lath("Stage", [(9.9, -8.3), (10.0, -8.2), (10.0, -7.68), (10.08, -7.6), (10.08, -7.52), (9.95, -7.48), (0.01, -7.48)])
# columns: torus base, slim shaft with entasis, bell capital and abacus
COLS = [(-8.89, 1.40), (-1.40, -8.89), (7.28, 5.30), (1.40, 8.89), (-5.30, 7.28), (8.89, -1.40), (5.30, -7.28), (-7.28, -5.30)]
for cx, cz in COLS:
    o = lathe("col", [(0.62, -7.48), (0.62, -7.3), (0.55, -7.18), (0.48, -7.05), (0.42, -6.9), (0.44, -3.0), (0.38, 0.6), (0.42, 0.75),
                      (0.42, 0.95), (0.62, 1.25), (0.7, 1.38), (0.7, 1.53), (0.01, 1.53)], 16)
    o.location = R(cx, 0, cz)
    apply_all(o)
    PARTS["Trim"].append(o)
# ring beam over the columns and the soffit out to the eave
lath("Trim", [(8.55, 1.5), (9.5, 1.5), (9.5, 1.85), (11.0, 1.85), (11.25, 1.98), (11.25, 2.14), (8.55, 2.14)])
# roof: flared cone, tiles as shallow ripples; eight ribs along the column lines
prof = []
for i in range(13):
    t = i / 12
    r = 11.35 * (1 - t) + 1.1 * t
    y = 2.12 + 3.5 * t ** 1.35
    prof.append((r, y))
prof = [(11.35, 2.0)] + prof + [(0.01, prof[-1][1])]
lath("Roof", prof, 64, ripple=0.012, ripples=32)
for cx, cz in COLS:
    a = math.atan2(cz, cx)
    pts = [(math.cos(a) * (r + 0.05), y + 0.08, math.sin(a) * (r + 0.05)) for r, y in prof[1:-1]]
    for p, q in zip(pts, pts[1:]):
        rod_r("Trim", p, q, 0.13, 6)
    PARTS["Gold"].append(prim("sphere", "ribtip", R(*pts[0]), (0.2, 0.2, 0.2), smooth=True))
top = prof[-2][1]
# cupola: eight posts, a cap, the lyre
lath("Trim", [(1.3, top - 0.05), (1.3, top + 0.15), (0.01, top + 0.15)], 24)
for k in range(8):
    a = k * math.tau / 8
    rod_r("Trim", (math.cos(a) * 1.05, top + 0.15, math.sin(a) * 1.05), (math.cos(a) * 1.05, top + 1.25, math.sin(a) * 1.05), 0.09, 6)
lath("Roof", [(1.55, top + 1.2), (1.6, top + 1.32), (0.9, top + 1.75), (0.15, top + 2.0), (0.01, top + 2.0)], 24)
y0 = top + 2.0
lath("Gold", [(0.35, y0 - 0.05), (0.25, y0 + 0.2), (0.12, y0 + 0.3), (0.01, y0 + 0.3)], 12)
# lyre: two curved arms in the X-Y plane (facing both ways round the square), a yoke, strings
L = []
for sx in (1, -1):
    pts = [(sx * (0.25 + 0.55 * math.sin(t * math.pi * 0.85)), y0 + 0.3 + 1.7 * t, 0) for t in [i / 8 for i in range(9)]]
    for p, q in zip(pts, pts[1:]):
        rod_r("Gold", p, q, 0.08, 6)
rod_r("Gold", (-0.75, y0 + 2.0, 0), (0.75, y0 + 2.0, 0), 0.08, 6)
for k in range(4):
    x = -0.24 + 0.16 * k
    rod_r("Gold", (x, y0 + 0.35, 0), (x, y0 + 1.98, 0), 0.02, 4)
rod_r("Gold", (0, y0 + 2.0, 0), (0, 8.1, 0), 0.07, 6)
# lantern hangers from the soffit to the lantern caps
for lx, lz in ((4.77, -6.55), (1.26, 8.0), (-4.77, 6.55), (-8.0, 1.26), (-6.55, -4.77), (8.0, -1.26), (6.55, 4.77), (-1.26, -8.0)):
    rod_r("Iron", (lx, 0.95, lz), (lx, 1.86, lz), 0.05, 6)

PIECES = [join("Band" + k, objs, MATS[k]) for k, objs in PARTS.items()]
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
    tgt = Vector((0, 0, -1.5))
    for view, d in (("a", Vector((0.5, -1, 0.3))), ("b", Vector((-0.8, 0.6, 0.05)))):
        co.location = tgt + d.normalized() * 42
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "bandstand_%s.png" % view)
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
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "UnityBandstand.fbx"), use_selection=True, object_types={"MESH"},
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
