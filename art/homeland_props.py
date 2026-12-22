"""Homeland interior props (2026-12-22, A6b): real modelled furniture for the pieces HomelandInteriors built from
blocks - the raised bed, the bookcase bay, the domed bread oven, the bath tub and the loom. Every piece is grey and
takes its homeland tone in Studio (Color, TextureID cleared), split by tone: frame wood, cloth, linen, trim, stone.
Roblox axes through R() around each prop's floor origin, the prop facing +Z (its front / foot). The code keeps its
invisible colliders, seats and glows and only swaps the visible blocks, so a missing asset falls back to the blocks.
CENTRE lines (box centre per piece, Roblox axes, from the floor origin) are written to out/homeprops/centres.lua.
blender -b --factory-startup --python art/homeland_props.py -- [--render] [--export]
"""
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "aster_statues.py"), encoding="utf-8").read()
exec(SRC[:SRC.index("# ---------------------------------------------------------------- knight")].replace("os.path.dirname(os.path.abspath(__file__))", repr(HERE)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "homeprops")
os.makedirs(OUT, exist_ok=True)

M_WOOD = mat("Wood", (0.42, 0.3, 0.2), 0, 0.8)
M_CLOTH = mat("Cloth", (0.3, 0.35, 0.22), 0, 0.95)
M_LINEN = mat("Linen", (0.82, 0.78, 0.66), 0, 0.95)
M_TRIM = mat("Trim", (0.7, 0.56, 0.3), 0.8, 0.35)
M_STONE = mat("Stone", (0.5, 0.48, 0.42), 0, 0.9)
P = {}


def R(x, y, z):
    return (-x, z, y)


def add(key, o):
    P.setdefault(key, []).append(o)
    return o


def box(key, size, pos, bevel=0.04, rot=(0, 0, 0)):
    o = prim("cube", "b", (0, 0, 0), (size[0], size[2], size[1]), bevel=bevel)
    o.rotation_euler = (rot[0], rot[2], rot[1])
    apply_all(o)
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


def vcyl(key, dia, h, pos, seg=12, bevel=0.0):
    o = prim("cyl", "c", (0, 0, 0), (dia / 2, dia / 2, h), seg=seg, bevel=bevel)
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


def ball(key, dia, pos, seg=12):
    o = prim("sphere", "s", (0, 0, 0), (dia / 2, dia / 2, dia / 2), seg=seg, rings=8)
    o.location = R(*pos)
    apply_all(o)
    return add(key, o)


def turned(key, x, z, y0, h, dia):
    """a turned post: square foot, round shaft with two rings, a ball finial"""
    box(key, (dia + 0.1, 0.5, dia + 0.1), (x, y0 + 0.25, z), bevel=0.05)
    vcyl(key, dia, h - 0.9, (x, y0 + 0.5 + (h - 0.9) / 2, z), bevel=0.02)
    for fy in (0.75, h - 0.65):
        vcyl(key, dia + 0.12, 0.12, (x, y0 + fy, z))
    ball(key, dia + 0.08, (x, y0 + h - 0.2, z))


# ------------------------------------------------------------------ bed (5.2 x 8.2, head at -Z, as bed() in the code)
# frame: side rails, end rails, slats under the mattress; head posts 4.6 high, foot posts 2.6
for sx in (-1, 1):
    box("BedFrame", (0.3, 0.8, 7.3), (sx * 2.35, 0.85, 0), bevel=0.06)
    box("BedFrame", (0.12, 0.12, 7.1), (sx * 2.2, 1.27, 0), bevel=0.02)
for sz in (-1, 1):
    box("BedFrame", (4.4, 0.8, 0.3), (0, 0.85, sz * 3.65), bevel=0.06)
for k in range(7):
    box("BedFrame", (4.4, 0.1, 0.5), (0, 1.32, -3.0 + k * 1.0), bevel=0.02)
for sx in (-1, 1):
    turned("BedFrame", sx * 2.45, -3.8, 0, 4.6, 0.45)
    turned("BedFrame", sx * 2.45, 3.8, 0, 2.6, 0.4)
# headboard: frame with three raised panels; footboard: one low panel
box("BedFrame", (4.5, 0.3, 0.3), (0, 1.5, -3.85))
box("BedFrame", (4.5, 0.3, 0.3), (0, 4.1, -3.85))
for k in range(3):
    px = -1.5 + k * 1.5
    box("BedFrame", (1.3, 2.3, 0.2), (px, 2.8, -3.85), bevel=0.03)
    box("BedFrame", (1.0, 2.0, 0.12), (px, 2.8, -3.72), bevel=0.05)
for k in range(4):
    box("BedFrame", (0.12, 2.5, 0.32), (-2.25 + k * 1.5, 2.8, -3.85), bevel=0.02)
box("BedFrame", (4.5, 1.0, 0.24), (0, 1.75, 3.85), bevel=0.04)
box("BedFrame", (4.5, 0.18, 0.34), (0, 2.3, 3.85), bevel=0.03)
# trim: headboard cap with a small crossed-blade boss, post collars
box("BedTrim", (5.4, 0.28, 0.5), (0, 4.42, -3.85), bevel=0.05)
for sd in (-1, 1):
    box("BedTrim", (0.12, 0.9, 0.06), (0, 3.0, -3.7), bevel=0, rot=(0, 0, sd * 0.6))
o = prim("cyl", "boss", (0, 0, 0), (0.22, 0.22, 0.06), seg=4)
o.rotation_euler = (math.pi / 2, 0, 0)
apply_all(o)
o.location = R(0, 3.35, -3.68)
apply_all(o)
add("BedTrim", o)
# mattress (rounded) and pillow
box("BedLinen", (4.6, 0.5, 7.3), (0, 1.62, 0.05), bevel=0.18)
box("BedLinen", (2.6, 0.5, 1.1), (0, 2.1, -2.9), bevel=0.22)
# quilt over the lower two thirds, hanging a little over each side, with a turned-down band
box("BedQuilt", (4.9, 0.16, 5.0), (0, 1.95, 1.15), bevel=0.06)
for sx in (-1, 1):
    box("BedQuilt", (0.1, 0.6, 5.0), (sx * 2.42, 1.62, 1.15), bevel=0.04)
box("BedQuilt", (0.1, 0.6, 4.9), (0, 1.62, 3.62), bevel=0.04, rot=(0, math.pi / 2, 0))
box("BedFold", (4.95, 0.12, 0.45), (0, 2.05, -1.35), bevel=0.04)

# ------------------------------------------------------------------ bookcase bay (3.5 wide, 9 high, 2 deep)
BW, BH = 3.5, 9.0
box("CaseFrame", (BW, BH, 0.2), (0, BH / 2, -0.85), bevel=0.02)
for sx in (-1, 1):
    box("CaseFrame", (0.22, BH, 1.9), (sx * (BW / 2 - 0.11), BH / 2, 0), bevel=0.03)
for k in range(6):
    y = 0.35 + k * 1.72
    box("CaseFrame", (BW - 0.3, 0.14, 1.75), (0, y, 0), bevel=0.02)
box("CaseFrame", (BW + 0.2, 0.4, 2.1), (0, 0.2, 0.02), bevel=0.04)
box("CaseFrame", (BW + 0.3, 0.3, 2.2), (0, BH - 0.15, 0.03), bevel=0.05)
box("CaseFrame", (BW + 0.1, 0.18, 2.05), (0, BH - 0.4, 0.02), bevel=0.03)
# books on five shelves, three tones
import random
rnd = random.Random(7)
for k in range(5):
    y = 0.42 + k * 1.72
    x = -BW / 2 + 0.3
    while x < BW / 2 - 0.45:
        th = rnd.uniform(0.18, 0.36)
        hh = rnd.uniform(0.95, 1.4)
        q = rnd.randint(0, 9)
        if q < 8:
            key = ("BooksA", "BooksB", "BooksC")[q % 3]
            lean = 0.18 if q == 7 else 0
            box(key, (th, hh, rnd.uniform(1.0, 1.3)), (x + th / 2 + (0.1 if lean else 0), y + hh / 2 + 0.07, 0.05), bevel=0.02, rot=(0, 0, lean))
        x += th + 0.03

# ------------------------------------------------------------------ domed bread oven (7 wide, 4.6 deep, mouth at +Z)
for row in range(3):
    for k in range(5):
        off = 0.65 if row % 2 else 0
        x = -3.3 + 0.65 + k * 1.3 + off - 0.32
        if x > 3.0:
            continue
        box("OvenBase", (1.24, 0.76, 3.9), (x, 0.4 + row * 0.8, 0), bevel=0.08)
box("OvenBase", (6.8, 0.25, 4.1), (0, 2.45, 0), bevel=0.05)
# dome: rings of stones
for ring in range(6):
    a0 = ring / 6 * (math.pi / 2)
    rr = 2.6 * math.cos(a0)
    yy = 2.6 + 2.4 * math.sin(a0)
    n = max(4, int(rr * 2 * math.pi / 1.0))
    for k in range(n):
        a = k / n * math.tau + (ring % 2) * math.pi / n
        if abs(math.atan2(math.sin(a), math.cos(a)) - math.pi / 2) < 0.45 and ring < 2:
            continue
        o = prim("cube", "st", (0, 0, 0), (0.95, 0.42, 0.5), bevel=0.08)
        o.rotation_euler = (a0, 0, math.pi / 2 - a)
        apply_all(o)
        p = (math.cos(a) * rr, yy, math.sin(a) * rr * 0.85 - 0.2)
        o.location = R(*p)
        apply_all(o)
        add("OvenDome", o)
ball("OvenDome", 4.7, (0, 2.6, -0.2), seg=16)
# mouth arch and chimney
box("OvenMouth", (2.6, 0.35, 0.7), (0, 4.0, 1.95), bevel=0.06)
for sx in (-1, 1):
    box("OvenMouth", (0.4, 1.5, 0.7), (sx * 1.1, 3.25, 1.95), bevel=0.06)
box("OvenMouth", (2.9, 0.25, 0.9), (0, 2.6, 2.05), bevel=0.05)
vcyl("OvenChimney", 1.0, 3.2, (1.8, 6.2, -1.2), seg=10, bevel=0.03)
vcyl("OvenChimney", 1.25, 0.3, (1.8, 7.8, -1.2), seg=10)

# ------------------------------------------------------------------ bath tub (8 x 6 nominal, stretched to size)
TW, TD = 8.0, 6.0
def oval(hw, hd, n=4, k=1440):
    out = []
    for i in range(k):
        a = i / k * math.tau
        c, s_ = math.cos(a), math.sin(a)
        out.append((hw * (abs(c) ** (2 / n)) * (1 if c >= 0 else -1), hd * (abs(s_) ** (2 / n)) * (1 if s_ >= 0 else -1)))
    return out


def ring(key, hw, hd, y, height, thick, step):
    """pieces laid end to end along a rounded-rectangle outline, spaced by arc length, each turned to the outline"""
    pts = oval(hw, hd)
    seg = [math.dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    total = sum(seg)
    n = max(8, round(total / step))
    width = total / n
    acc, i = 0.0, 0
    for k in range(n):
        want = k * width
        while acc + seg[i % len(pts)] < want:
            acc += seg[i % len(pts)]
            i += 1
        p0 = pts[i % len(pts)]
        pa, pb = pts[(i - 4) % len(pts)], pts[(i + 4) % len(pts)]
        tx, tz = pb[0] - pa[0], pb[1] - pa[1]
        o = prim("cube", "st", (0, 0, 0), (width + 0.02, thick, height), bevel=0.04 if thick > 0.2 else 0)
        o.rotation_euler = (0, 0, math.atan2(tz, -tx))
        apply_all(o)
        o.location = R(p0[0], y, p0[1])
        apply_all(o)
        add(key, o)


ring("TubStaves", TW / 2, TD / 2, 1.4, 2.5, 0.4, 0.62)
for by in (0.65, 2.15):
    ring("TubBands", TW / 2 + 0.22, TD / 2 + 0.22, by, 0.22, 0.06, 0.62)
box("TubRim", (TW + 0.7, 0.14, 0.7), (0, 2.72, -TD / 2), bevel=0.04)
box("TubRim", (TW + 0.7, 0.14, 0.7), (0, 2.72, TD / 2), bevel=0.04)

# ------------------------------------------------------------------ loom (5.4 x 6.4, weaver's bench at +Z)
for sx in (-1, 1):
    box("LoomFrame", (0.35, 5.6, 0.35), (sx * 2.4, 2.8, -1.2), bevel=0.05)
    box("LoomFrame", (0.35, 2.4, 0.35), (sx * 2.4, 1.2, 0.4), bevel=0.05)
    box("LoomFrame", (0.3, 0.3, 2.0), (sx * 2.4, 2.4, -0.4), bevel=0.04)
    box("LoomFrame", (0.3, 0.25, 2.0), (sx * 2.4, 0.3, -0.4), bevel=0.04)
    box("LoomFrame", (0.25, 0.25, 1.0), (sx * 2.4, 5.6, -0.9), bevel=0.03)
for (y, z, d) in ((5.4, -1.2, 0.45), (2.4, 0.4, 0.6), (0.9, -1.2, 0.4)):
    o = prim("cyl", "beam", (0, 0, 0), (d / 2, d / 2, 5.1), seg=12)
    o.rotation_euler = (0, math.pi / 2, 0)
    apply_all(o)
    o.location = R(0, y, z)
    apply_all(o)
    add("LoomFrame", o)
box("LoomFrame", (4.8, 0.2, 0.3), (0, 3.6, -0.3), bevel=0.03)
box("LoomFrame", (4.6, 0.7, 0.12), (0, 3.85, -0.3), bevel=0.02)
for k in range(3):
    box("LoomFrame", (0.3, 0.08, 1.6), (-0.8 + k * 0.8, 0.45, 0.3), bevel=0.02, rot=(0.2, 0, 0))
box("LoomFrame", (3.6, 0.3, 1.3), (0, 1.1, 2.3), bevel=0.06)
for sx in (-1.5, 1.5):
    box("LoomFrame", (0.3, 1.0, 1.1), (sx, 0.5, 2.3), bevel=0.04)
box("LoomFrame", (1.2, 0.18, 0.3), (1.2, 3.1, 0.1), bevel=0.05)
ang = math.atan2(1.6, 3.0)
for i in range(28):
    px = -2.0 + (i + 0.5) * (4.0 / 28)
    box("LoomWarp", (0.035, 3.4, 0.035), (px, 3.9, -0.4), bevel=0, rot=(ang, 0, 0))
box("LoomCloth", (4.0, 0.9, 0.06), (0, 2.75, 0.3), bevel=0.01, rot=(ang, 0, 0))
o = prim("cyl", "roll", (0, 0, 0), (0.36, 0.36, 4.2), seg=14)
o.rotation_euler = (0, math.pi / 2, 0)
apply_all(o)
o.location = R(0, 2.4, 0.4)
apply_all(o)
add("LoomCloth", o)

MATS = {"BedFrame": M_WOOD, "BedTrim": M_TRIM, "BedLinen": M_LINEN, "BedQuilt": M_CLOTH, "BedFold": M_CLOTH,
        "CaseFrame": M_WOOD, "BooksA": M_CLOTH, "BooksB": M_CLOTH, "BooksC": M_LINEN,
        "OvenBase": M_STONE, "OvenDome": M_STONE, "OvenMouth": M_STONE, "OvenChimney": M_STONE,
        "TubStaves": M_WOOD, "TubBands": M_TRIM, "TubRim": M_WOOD,
        "LoomFrame": M_WOOD, "LoomWarp": M_LINEN, "LoomCloth": M_CLOTH}
PIECES = [join(k, v, MATS[k]) for k, v in P.items()]
tris = 0
for o in PIECES:
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    tris += t
    print("PIECE", o.name, t, [round(d, 3) for d in o.dimensions])
print("PIECES", len(PIECES), "TRIS", tris)

GROUPS = {"bed": ["BedFrame", "BedTrim", "BedLinen", "BedQuilt", "BedFold"], "case": ["CaseFrame", "BooksA", "BooksB", "BooksC"],
          "oven": ["OvenBase", "OvenDome", "OvenMouth", "OvenChimney"], "tub": ["TubStaves", "TubBands", "TubRim"],
          "loom": ["LoomFrame", "LoomWarp", "LoomCloth"]}

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.6, 0.66, 1)
    bg.inputs["Strength"].default_value = 0.9
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((0.3, -0.9, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 700, 560
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for g, names in GROUPS.items():
        for o in PIECES:
            o.hide_render = o.name not in names
        tgt = Vector((0, 0, 3))
        # Roblox +Z (front) is Blender +Y
        co.location = tgt + Vector((-0.7, 1, 0.6)).normalized() * 13
        co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, "prop_%s.png" % g)
        bpy.ops.render.render(write_still=True)
    for o in PIECES:
        o.hide_render = False

if "--export" in ARGS:
    import kit_check
    for o in PIECES:
        kit_check.inside_out(o, fix=True)
        kit_check.degenerate(o, fix=True)
    lines = ["return {"]
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        # Blender (x, y, z) = Roblox (-x, z, y)
        cx, cy, cz = -(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2
        sx, sy, sz = hi.x - lo.x, hi.z - lo.z, hi.y - lo.y
        print("CENTRE", o.name, "%.4f %.4f %.4f" % (cx, cy, cz), "SIZE %.3f %.3f %.3f" % (sx, sy, sz))
        lines.append("\t%s = { Vector3.new(%.4f, %.4f, %.4f), Vector3.new(%.4f, %.4f, %.4f) }," % (o.name, cx, cy, cz, sx, sy, sz))
    lines.append("}")
    open(os.path.join(OUT, "centres.lua"), "w").write("\n".join(lines) + "\n")
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "HomelandProps.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    print("EXPORTED")
