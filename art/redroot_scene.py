"""The Redroot sample: lays the kit out as a 60 x 60 studs walk from the sick edge to the Heart, renders it and exports.
python3 art/redroot_scene.py [--views eye,mid,side,right,top] [--night eye,mid] [--samples 48] [--out name] [--kit] [--export]
Textures come from art/redroot_tex.py. --export writes art/out/redroot/RedrootKit.fbx and src/shared/Data/RedrootSample.luau."""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]

try:
    import bpy
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "mobs"))
    import build
    build.blender(os.path.abspath(__file__), ARGS)
    sys.exit()

from mathutils import Matrix, Vector, noise

import redroot_kit as K

OUT = os.path.join(HERE, "out", "redroot")
TEX = os.path.join(OUT, "tex")
REVIEW = os.path.join(HERE, "out", "review", "redroot")
ELDER_TEX = os.path.join(HERE, "out", "tex")
PBR = os.path.join(ELDER_TEX, "pbr")
HEART = Vector((1.0, 20.0, 0))


def arg(flag, default=None):
    return ARGS[ARGS.index(flag) + 1] if flag in ARGS else default


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"


# ---------------------------------------------------------------- materials

def image(path, data=False):
    im = bpy.data.images.load(path)
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


def material(name, color, normal=None, rough=None, metal=None, tint=None, rv=0.8, strength=1.0, scale=None, alpha=False,
             emit=None, spec=0.5, vcol=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    new, link = nt.nodes.new, nt.links.new
    mapping = None
    if scale:
        uv = new("ShaderNodeTexCoord")
        mapping = new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (scale, scale, scale)
        link(uv.outputs["UV"], mapping.inputs["Vector"])

    def tex(path, data):
        t = new("ShaderNodeTexImage")
        t.image = image(path, data)
        if mapping:
            link(mapping.outputs["Vector"], t.inputs["Vector"])
        return t

    base = None
    if color:
        t = tex(color, False)
        base = t.outputs["Color"]
        if alpha:
            link(t.outputs["Alpha"], b.inputs["Alpha"])
    factors = []
    if vcol:
        a = new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        factors.append(a.outputs["Color"])
    if tint:
        c = new("ShaderNodeRGB")
        c.outputs[0].default_value = (*[(v / 255) ** 2.2 for v in tint], 1)
        factors.append(c.outputs[0])
    for f in factors:
        if base is None:
            base = f
            continue
        mul = new("ShaderNodeVectorMath")
        mul.operation = "MULTIPLY"
        link(base, mul.inputs[0])
        link(f, mul.inputs[1])
        base = mul.outputs[0]
    if base:
        link(base, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rv
    if rough:
        link(tex(rough, True).outputs["Color"], b.inputs["Roughness"])
    if metal:
        link(tex(metal, True).outputs["Color"], b.inputs["Metallic"])
    if normal:
        nm = new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = strength
        link(tex(normal, True).outputs["Color"], nm.inputs["Color"])
        link(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*[(v / 255) ** 2.2 for v in emit[0]], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    return m


def set_material(key, wet):
    f = lambda kind: os.path.join(TEX, f"redroot_{key}_{kind}.png")
    return material(key, f("color"), f("normal"), f("rough_wet" if wet else "rough"), f("metal") if key == "props" else None, spec=0.4)


MATS = {"edge": set_material("edge", False), "crust": set_material("crust", True), "flesh": set_material("flesh", True),
        "growth": set_material("growth", False), "props": set_material("props", False)}
bark = [os.path.join(ELDER_TEX, f"bark_{k}.jpg") for k in ("color", "normal", "rough")]
MATS["bark"] = material("bark", *bark, tint=(168, 160, 154), strength=1.4)
leaf = os.path.join(ELDER_TEX, "leaves.png")
MATS["leaf"] = material("leaf", leaf, tint=(214, 164, 92), alpha=True, rv=0.8, spec=0.2)
MATS["leaf_dry"] = material("leaf_dry", leaf, tint=(232, 138, 66), alpha=True, rv=0.8, spec=0.2)
MATS["ember"] = material("ember", None, tint=(178, 52, 48), emit=((224, 60, 36), 3.6), vcol=False)
MATS["glow"] = material("glow", None, tint=(255, 184, 104), emit=((255, 128, 40), 1.1), vcol=False)
path_tex = [os.path.join(ELDER_TEX, f"cobble_{k}.jpg") for k in ("color", "normal", "rough")]
MATS["path"] = material("path", *path_tex, tint=(150, 146, 140), strength=1.6)


# ---------------------------------------------------------------- the ground

def ground_z(x, y):
    off_path = K.smooth(3.0, 9.0, abs(x - path_x(y)))
    return 0.55 * noise.noise(Vector((x / 9.0, y / 9.0, 0.3))) * off_path


PATH = [(-3, -44), (-1.5, -30), (2.0, -17), (-0.5, -6), (-0.5, 3), (1.0, 12)]


def path_x(y):
    for (x0, y0), (x1, y1) in zip(PATH, PATH[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return x0 + (x1 - x0) * t * t * (3 - 2 * t)
    return PATH[0][0] if y < PATH[0][1] else PATH[-1][0]


def ragged(x, y, k):
    return noise.noise(Vector((x / 6.5, y / 6.5, k))) * 6 + noise.noise(Vector((x / 2.4, y / 2.4, k + 3))) * 1.8


def ground_plate(name, mat, inside, lift, tile, step=1.0, x0=-30, x1=30, y0=-30, y1=30, tint=None, relief=0.0):
    """the cells of a grid that inside(x, y) > 0 covers; its ragged rim dives under the layer below"""
    p = K.Piece(name)
    m = p.m(mat)
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    ids = {}

    def vert(i, j):
        if (i, j) not in ids:
            x, y = x0 + i * step, y0 + j * step
            d = inside(x, y)
            z = ground_z(x, y) + lift * K.smooth(0.0, 2.2, d) - (0.12 if d <= 0 else 0)
            if relief and d > 0:
                off = K.smooth(3.5, 7.0, abs(x - path_x(y)))
                ridge = 1 - abs(noise.noise(Vector((x / 4.2 + noise.noise(Vector((x / 7, y / 7, 2))), y / 6.5, 4.0))))
                z += relief * off * K.smooth(0, 3, d) * max(0.0, ridge - 0.55) / 0.45
            t = tint(x, y) if tint else (1, 1, 1)
            ids[i, j] = (m.vert((x, y, z), t), d)
        return ids[i, j]

    for j in range(ny):
        for i in range(nx):
            corners = [vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)]
            if max(c[1] for c in corners) <= 0:
                continue
            uvs = [((x0 + a * step) / tile, (y0 + b * step) / tile) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            m.face([c[0] for c in corners], uvs)
    return p


def mottled(x, y):
    k = 0.86 + 0.2 * noise.noise(Vector((x / 4.0, y / 4.0, 7.0)))
    return (k, k, k)


def dist_heart(x, y):
    return math.hypot((x - HEART.x) * 0.95, y - HEART.y)


def crust_in(x, y):
    """above 0 the ground is infected; 0 is the line the dead grass stops at"""
    return 38 - dist_heart(x, y) + ragged(x, y, 1)


def rim_tint(x, y):
    d = crust_in(x, y)
    k = 1 - 0.55 * math.exp(-((d - 1.0) / 1.3) ** 2)
    m = mottled(x, y)[0] * k
    return (m, m * 0.96, m * 0.95)


def ground_pieces():
    dist = dist_heart
    edge = ground_plate("GroundEdge", "edge", lambda x, y: 4.0 if crust_in(x, y) < 5 else -1.0, 0.0, K.TILE["edge"], tint=mottled, step=1.5)
    crust = ground_plate("GroundCrust", "crust", crust_in, 0.16, K.TILE["crust"], tint=rim_tint, step=1.6)
    flesh = ground_plate("GroundFlesh", "flesh", lambda x, y: (19 - dist(x, y)) + ragged(x, y, 2) * 0.9, 0.26, K.TILE["flesh"], tint=mottled, relief=0.9, step=1.2)

    def worn(x, y):
        width = 3.6 * (1 - K.smooth(-6, 10, y) * 0.55)
        return width - abs(x - path_x(y)) + noise.noise(Vector((x / 2.2, y / 2.2, 5))) * 1.3 - 3 * K.smooth(6, 10, y)

    trail = ground_plate("GroundPath", "path", worn, 0.36, 12.8, step=0.9, x0=-9.8, x1=9.6, y0=-30.1, y1=10.5, tint=mottled)
    def band(x, y):
        d = crust_in(x, y)
        return min(d + 2.4, 2.8 - d) + noise.noise(Vector((x / 1.6, y / 1.6, 9.0))) * 0.7

    def black(x, y):
        k = 0.2 + 0.09 * noise.noise(Vector((x / 2.0, y / 2.0, 3.0)))
        return (k * 1.05, k * 0.92, k * 0.9)

    rim = ground_plate("GroundRim", "crust", band, 0.22, K.TILE["crust"], tint=black, step=1.2)
    threads = K.Piece("GroundThreads")
    r = random.Random(77)
    starts = []
    for _ in range(6000):
        x, y = r.uniform(-29, 29), r.uniform(-29, 22)
        if -0.6 < crust_in(x, y) < 0.4 and abs(x - path_x(y)) > 4.0 and all(math.hypot(x - a, y - b) > 1.8 for a, b in starts):
            starts.append((x, y))
        if len(starts) >= 55:
            break
    for x, y in starts:
        away = Vector((x - HEART.x, y - HEART.y, 0)).normalized()
        run = [Vector((x, y, 0)) - away * 0.8]
        d = away
        for i in range(4):
            d = (d + Vector((r.uniform(-0.8, 0.8), r.uniform(-0.8, 0.8), 0))).normalized()
            run.append(run[-1] + d * r.uniform(0.6, 1.2))
        for q in run:
            q.z = ground_z(q.x, q.y) + 0.24
        K.tube(threads, run, lambda t: 0.17 * (1 - t) + 0.015, 3, "vein", tint=(1.25, 0.55, 0.5), cap=False, ridge=0.0)
        fork = run[2]
        side = Vector((-d.y, d.x, 0)) * r.choice((-1, 1))
        K.tube(threads, [fork, fork + side * 0.6 + d * 0.3, fork + side * 1.1 + d * 0.9], lambda t: 0.09 * (1 - t) + 0.012, 3, "vein", tint=(1.2, 0.55, 0.5), cap=False)
    return {p.name: p for p in (edge, crust, flesh, trail, rim, threads)}


# ---------------------------------------------------------------- the layout

def to_heart(x, y, turn=0.0):
    return math.atan2(-(HEART.x - x), HEART.y - y) + turn


def layout():
    """(piece, x, y, z, yaw, scale)"""
    r = random.Random(1230)
    out = []

    def put(name, x, y, yaw=None, s=1.0, z=None):
        out.append((name, x, y, ground_z(x, y) if z is None else z, to_heart(x, y) if yaw is None else yaw, s))

    for name in ("GroundEdge", "GroundCrust", "GroundFlesh", "GroundPath", "GroundRim", "GroundThreads"):
        put(name, 0, 0, 0.0, z=0.0)
    put("Heart", HEART.x, HEART.y, 0.0, 1.0)
    put("RibArch", 0.0, 0.5, 0.0, 1.15)
    put("GreatMass", -3.0, 46.0, 0.15, 1.05, z=0.0)
    put("Sinew", -17.0, -3.0, 0.45, 1.0, z=19.0)
    put("Sinew", -28.0, 12.0, 0.9, 1.0, z=16.0)
    put("RibArchLow", 22.0, 17.0, -0.9)
    put("DeadTreeA", -23.0, -2.0)
    put("DeadTreeB", 26.0, 3.0, None, 1.0)
    put("SickTree", -21.0, -17.0)
    put("Nest", -16.0, 10.0, 0.2)
    put("Tent", 14.0, -11.0, -0.95, 1.1, z=-0.9)
    put("Signpost", -7.4, -10.0, -0.4, 0.85)
    put("MoundLarge", -24.0, 23.0, 0.6)
    put("MoundLarge", 24.0, 25.0, -1.1, 1.15)
    put("MoundMid", 12.0, 7.0, 1.2)
    put("MoundMid", -12.0, 23.0, 2.6)
    put("MoundSmall", -9.0, 1.0, 0.4)
    put("MoundSmall", 9.5, -0.5, 2.0, 0.8)
    put("MoundSmall", -23.0, 3.0, 4.0, 1.2)
    put("Guts", 14.0, 4.0, to_heart(14, 4, 1.6), 0.8)
    put("RootKnot", -11.0, -10.5, None, 0.9)
    put("RootKnot", 25.0, -14.0, None, 0.7)
    put("EggBed", -7.4, -3.0, 0.5, 1.0)
    put("EggBed", 9.0, 9.5, 2.4, 1.3)
    put("EggBed", -25.0, 15.0, 1.0, 1.6)
    put("Maw", 9.0, -1.5, 0.3, 0.85)
    put("Maw", -15.0, -1.0, 1.9, 0.8)
    put("MawSmall", -8.0, 9.5, 2.0, 1.1)
    put("MawSmall", 8.0, -10.0, 0.8, 0.85)
    put("RibShards", -12.0, 16.5, 0.35)
    put("RibShards", 19.0, 6.0, 1.9, 0.8)
    put("Guts", -20.0, -9.5, 0.3, 0.65)
    put("Guts", 9.5, 17.0, 2.0, 1.0)
    for name, x, y, L, flank in (("GutFeedA", -9.0, 2.5, 13.0, (-4.5, 16.0)), ("GutFeedA", -12.0, 29.0, 13.0, (-4.0, 23.0)),
                                 ("GutFeedB", 13.0, 10.0, 11.0, (6.0, 17.5)), ("GutFeedB", 17.0, 26.0, 11.0, (6.5, 22.0))):
        dx, dy = flank[0] - x, flank[1] - y
        put(name, x, y, math.atan2(-dx, dy), math.hypot(dx, dy) / L, z=0.2)
    for x, y, s in ((-5.6, -1.0, 1.0), (5.4, 1.0, 1.1), (-5.0, 6.5, 0.9), (6.2, 8.0, 1.0), (6.0, -7.5, 0.85), (-13.0, -4.0, 1.2), (-7.0, 13.0, 1.2), (13.0, 0.0, 1.0)):
        put(r.choice(("CiliaA", "CiliaB")), x, y, r.uniform(0, K.TAU), s, z=ground_z(x, y) + 0.3)
    # veins: thick end toward the Heart, the fans reaching out to the edge
    for x, y, name, s in ((8.5, 4.0, "VeinRunA", 0.95), (-17.0, 0.0, "VeinRunB", 1.0), (6.5, -9.0, "VeinRunB", 0.95),
                          (-5.0, -12.0, "VeinRunC", 1.2), (21.0, 8.0, "VeinRunB", 1.1), (23.0, 19.0, "VeinRunC", 1.3),
                          (10.0, -22.0, "VeinRunC", 1.0), (-7.0, -26.0, "VeinRunC", 0.8), (15.0, -25.0, "VeinRunC", 1.1), (-22.0, -28.0, "VeinRunB", 0.8), (-13.0, -20.0, "VeinRunC", 0.9), (20.0, -6.0, "VeinRunC", 1.0), (-26.0, -9.0, "VeinRunB", 0.9)):
        put(name, x, y, None, s, z=ground_z(x, y) * 0.5 + 0.1)
    for x, y, name, s in ((-6.0, 4.5, "TuftA", 1.0), (7.0, 2.5, "TuftB", 1.2), (-5.5, -8.0, "TuftB", 1.0), (6.0, -3.5, "TuftA", 0.8),
                          (-13.0, 3.0, "TuftA", 1.2), (11.0, -2.5, "TuftA", 1.1), (-19.0, 17.0, "TuftA", 1.4), (10.0, 14.0, "TuftB", 1.4),
                          (-8.0, 15.0, "TuftA", 1.0), (17.0, 3.5, "TuftB", 1.3), (-21.0, -13.0, "TuftB", 0.9), (8.0, -14.0, "TuftB", 0.8)):
        put(name, x, y, r.uniform(0, K.TAU), s)

    # dead grass: thick at the edge, in clumps and patches, thinning into the crust, none on the path
    taken = [(x, y, {"GutFeedA": 1.5, "GutFeedB": 1.5, "Guts": 3, "Heart": 14, "Maw": 5.5, "MawSmall": 3, "EggBed": 2.5, "RibShards": 4, "Sinew": 0, "GreatMass": 24, "Tent": 7, "Nest": 8, "DeadTreeA": 5, "DeadTreeB": 4, "SickTree": 3.5, "Signpost": 0.8}.get(n, 2.0))
             for n, x, y, z, yaw, s in out if not n.startswith(("Ground", "Vein"))]
    count = 0
    spots = []

    def grass(x, y, names, lo, hi):
        nonlocal count
        if abs(x - path_x(y)) < 4.3 or not (-30 < x < 30 and -30 < y < 30) or count >= 285:
            return
        if any(math.hypot(x - a, y - b) < c for a, b, c in taken) or any(math.hypot(x - a, y - b) < 0.9 for a, b in spots):
            return
        spots.append((x, y))
        put(r.choice(names), x, y, r.uniform(0, K.TAU), r.uniform(lo, hi))
        count += 1

    # tall by the trees, then the standing line where the infection begins, then the field, thin and short by the path
    for n, tx, ty, z, yaw, s in [q for q in out if q[0] in ("DeadTreeA", "DeadTreeB", "SickTree")]:
        for _ in range(60):
            a, d = r.uniform(0, K.TAU), r.uniform(3.6, 8.5)
            x, y = tx + math.cos(a) * d, ty + math.sin(a) * d
            if crust_in(x, y) < -1.6:
                grass(x, y, ("GrassC", "GrassA", "GrassC"), 0.85, 1.2)
    for _ in range(9000):
        x, y = r.uniform(-30, 30), r.uniform(-30, 14)
        if -4.0 < crust_in(x, y) < -1.4 and count < 175:
            grass(x, y, ("GrassA", "GrassC", "GrassA"), 0.85, 1.2)
    for _ in range(9000):
        x, y = r.uniform(-30, 30), r.uniform(-30, 20)
        d = crust_in(x, y)
        by_path = abs(x - path_x(y)) < 7.0
        if d < -4.0:
            if by_path:
                if r.random() < 0.3:
                    grass(x, y, ("GrassB",), 0.6, 1.0)
            else:
                grass(x, y, ("GrassA", "GrassB", "GrassB", "GrassC"), 0.75, 1.15)
    return out


def forest(objs):
    """the forest of the lab (redroot_forest.py) out of the two kits, placed as the lab server places it, with its floor,
    its light shafts and the lab's bare plain round everything. Returns the objects that are only air"""
    import redroot_forest as F
    import warden_kit as WK
    import warden_leaves as WL
    col = bpy.data.collections.new("forest")
    scene.collection.children.link(col)
    wood = bpy.data.collections.new("wood")
    scene.collection.children.link(wood)
    built = WK.build_all()
    mine = {n: K.realise(built[n], wood, MATS, ground=False) for n in F.WARDEN}
    if "--crowns" in ARGS:
        mine = WL.swap(built, mine, wood, MATS, material)
    for group in mine.values():
        for o in group.values():
            o.hide_render = True
    for name, X, Y, Z, yaw, size, tx, tz, layer in F.layout():
        m = (Matrix.Translation((-X, Z, Y)) @ Matrix.Rotation(-tx, 4, "X") @ Matrix.Rotation(tz, 4, "Y")
             @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(size, 4))
        for key, o in (mine if name in F.WARDEN else objs)[name].items():
            if layer > 1 and ("twigs" in key or "veins" in key):
                continue
            c = o.copy()
            c.hide_render = False
            c.matrix_world = m
            # as in the lab, only the first layer casts
            c.visible_shadow = layer == 1 and not name.startswith("Grass")
            col.objects.link(c)

    def plate(name, mat, points, z, tile):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x, y, z) for x, y in points], [], [list(range(len(points)))])
        uv = me.uv_layers.new(name="UVMap")
        for i, (x, y) in enumerate(points):
            uv.data[i].uv = (x / tile, y / tile)
        me.materials.append(mat)
        col.objects.link(bpy.data.objects.new(name, me))

    def box(cx, cz, sx, sz):
        return [(-cx - sx / 2, cz - sz / 2), (-cx + sx / 2, cz - sz / 2), (-cx + sx / 2, cz + sz / 2), (-cx - sx / 2, cz + sz / 2)]

    f = lambda kind: os.path.join(TEX, f"redroot_edge_{kind}.png")
    loam = material("forest_floor", f("color"), f("normal"), f("rough"), tint=(214, 210, 204), vcol=False, spec=0.3)
    leak = "--leak" in ARGS
    plain = material("lab_plain", None, tint=(255, 0, 255) if leak else (118, 124, 112), emit=((255, 0, 255), 4.0) if leak else None, vcol=False)
    plate("plain", plain, [(-900, -900), (900, -900), (900, 900), (-900, 900)], -0.04, 12)
    if leak:
        # beyond the last layer of the forest its floor is as bare as the plain: only the ground inside counts as forest
        ring = []
        for k in range(96):
            a = k / 96 * math.tau
            d = 90 / F.square(math.cos(a), math.sin(a))
            ring.append((-math.cos(a) * d, math.sin(a) * d))
        plate("floor", loam, ring[::-1], -0.02, 12)
        return []
    gx, gz, sx, sz = F.GROUND
    plate("floor", loam, box(gx, gz, sx, sz), -0.02, 12)
    air = []
    for X, Y, Z, sx, sy, sz in F.MIST:
        o = haze((-X, Z, Y), (sx, sz, sy + 4), 0.03, (150, 176, 188))
        o.name = "haze"
        air.append(o)
    for x0, y0, z0, x1, y1, z1, top, foot in F.SHAFTS:
        a, b = Vector((-x0, z0, y0)), Vector((-x1, z1, y1))
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=foot / 2, radius2=top / 2, depth=(a - b).length)
        o = bpy.context.object
        o.location = (a + b) / 2
        o.rotation_euler = (a - b).to_track_quat("Z", "Y").to_euler()
        m = bpy.data.materials.new("shaft")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        glow = nt.nodes.new("ShaderNodeEmission")
        glow.inputs["Color"].default_value = (0.42, 0.6, 0.68, 1)
        glow.inputs["Strength"].default_value = 0.012
        nt.links.new(glow.outputs[0], out.inputs["Volume"])
        o.data.materials.append(m)
        o.name = "haze"
        air.append(o)
    return air


def leak_test(name):
    """how much of the view at eye height is bare plain or open sky: full turns from points on the walk, sky painted
    green and the plain magenta, a band from 4 degrees below the eye to 4 above"""
    import redroot_forest as F
    w = bpy.data.worlds.new("flat")
    scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0, 1, 0, 1)
    bg.inputs["Strength"].default_value = 4.0
    cam = bpy.data.cameras.new("pano")
    cam.type = "PANO"
    cam.panorama_type = "EQUIRECTANGULAR"
    cam.latitude_min, cam.latitude_max = math.radians(-4), math.radians(4)
    o = bpy.data.objects.new("pano", cam)
    scene.collection.objects.link(o)
    scene.camera = o
    o.rotation_euler = (math.radians(90), 0, 0)
    spots = [(-18, -68), (-6, -55), (2, -45), (2, -34), (0, -14), (6, 2), (-10, -12)] + [(x, z) for _, x, z in F.GLADES]
    scene.view_settings.view_transform = "Standard"
    paths = []
    for i, (X, Z) in enumerate(spots):
        o.location = (-X, Z, 5.0)
        scene.render.resolution_x, scene.render.resolution_y = 1440, 32
        path = os.path.join(OUT, f"leak_{i}.png")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(path, check_existing=False)
        px = list(im.pixels)
        n = len(px) // 4
        sky = sum(1 for k in range(n) if px[4 * k + 1] > 0.8 and px[4 * k] < 0.4 and px[4 * k + 2] < 0.4)
        bare = sum(1 for k in range(n) if px[4 * k] > 0.8 and px[4 * k + 2] > 0.8 and px[4 * k + 1] < 0.4)
        bpy.data.images.remove(im)
        os.remove(path)
        print(f"mob leak at ({X}, {Z}): plain {100 * bare / n:.1f} %, sky {100 * sky / n:.1f} %")


def figure(x, y, yaw):
    """a player, five studs, six blocks"""
    skin = material("p_skin", None, tint=(214, 176, 140), vcol=False)
    cloth = material("p_cloth", None, tint=(44, 74, 134), vcol=False)
    dark = material("p_dark", None, tint=(58, 54, 52), vcol=False)
    base = Matrix.Translation((x, y, ground_z(x, y) + 0.3)) @ Matrix.Rotation(yaw, 4, "Z")
    for size, at, m in (((0.95, 1, 2), (-0.5, 0, 1), dark), ((0.95, 1, 2), (0.5, 0, 1), dark), ((2, 1, 2), (0, 0, 3), cloth),
                        ((0.95, 1, 2), (-1.5, 0, 3), skin), ((0.95, 1, 2), (1.5, 0, 3), skin), ((1.15, 1.15, 1.1), (0, 0, 4.55), skin),
                        ((0.25, 0.2, 4.2), (0.3, -0.62, 3.0), dark)):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.data.transform(Matrix.Diagonal((*size, 1)))
        o.matrix_world = base @ Matrix.Translation(at) @ (Matrix.Rotation(0.6, 4, "Y") if size[2] > 4 else Matrix())
        o.data.materials.append(m)
        bevel = o.modifiers.new("b", "BEVEL")
        bevel.width = 0.08


# ---------------------------------------------------------------- light and air

def world(night):
    w = bpy.data.worlds.new("sky")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    geo = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Generated"], sep.inputs[0])

    def ramp(src, stops):
        r = nt.nodes.new("ShaderNodeValToRGB")
        els = r.color_ramp.elements
        while len(els) < len(stops):
            els.new(0.5)
        for e, (pos, col) in zip(els, stops):
            e.position, e.color = pos, (*[(v / 255) ** 2.2 for v in col], 1)
        nt.links.new(src, r.inputs["Fac"])
        return r.outputs["Color"]

    z = sep.outputs["Z"]
    if night:
        near = ramp(z, [(0.0, (46, 72, 78)), (0.25, (26, 44, 56)), (1.0, (11, 17, 32))])
        red = ramp(z, [(0.0, (128, 78, 48)), (0.1, (78, 66, 58)), (0.24, (28, 44, 56)), (1.0, (11, 17, 32))])
        bg.inputs["Strength"].default_value = 3.6
    else:
        near = ramp(z, [(0.0, (176, 182, 178)), (0.2, (138, 158, 172)), (1.0, (76, 108, 148))])
        red = ramp(z, [(0.0, (196, 160, 132)), (0.16, (156, 164, 170)), (1.0, (76, 108, 148))])
        bg.inputs["Strength"].default_value = 1.15
    # the sky reddens toward the Heart
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.95
    nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mr.outputs["Result"], mix.inputs[0])
    nt.links.new(near, mix.inputs[6])
    nt.links.new(red, mix.inputs[7])
    nt.links.new(mix.outputs[2], bg.inputs["Color"])


def haze(centre, size, density, colour):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
    o = bpy.context.object
    o.data.transform(Matrix.Diagonal((*size, 1)))
    m = bpy.data.materials.new("haze")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*[(c / 255) ** 2.2 for c in colour], 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -size[2] / 2, size[2] / 2
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = density, 0.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], v.inputs["Density"])
    nt.links.new(v.outputs["Volume"], out.inputs["Volume"])
    o.data.materials.append(m)
    return o


def lamp(kind, energy, colour, at=(0, 0, 0), direction=None, size=0.5):
    l = bpy.data.lights.new("l", kind)
    l.energy = energy
    l.color = tuple((c / 255) ** 2.2 for c in colour)
    if kind == "SUN":
        l.angle = size
    elif kind == "AREA":
        l.size = size
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new("l", l)
    o.location = at
    if direction:
        o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)
    return o


# studs, Roblox-style practicals: (x, y, z, colour, day power, night power, range studs)
LIGHTS = [
    (-2.0, 12.0, 6.0, (255, 76, 60), 400, 800, 18), (6.0, 12.5, 4.0, (255, 76, 60), 200, 420, 14), (0.0, 17.0, 18.0, (255, 92, 70), 150, 420, 16),
    (-3.0, 30.0, 12.0, (255, 120, 74), 200, 800, 24),
    (-16.0, 10.0, 4.5, (255, 88, 66), 40, 200, 10), (9.0, 9.5, 3.6, (255, 100, 66), 20, 90, 8), (-7.4, -3.0, 3.4, (255, 110, 76), 20, 80, 8),
    (8.5, -17.0, 2.2, (255, 120, 80), 0, 50, 6), (-9.0, -22.0, 7.0, (150, 196, 204), 0, 260, 16),
    (16.0, -18.0, 8.0, (140, 184, 204), 0, 240, 18), (-18.0, 0.0, 9.0, (140, 190, 200), 0, 260, 18),
    (14.0, -12.5, 2.6, (255, 172, 90), 90, 300, 12),
]


def orb(name, at, radius, colour, power):
    key = f"{name}_mat"
    m = bpy.data.materials.get(key) or material(key, None, tint=colour, emit=(colour, power), vcol=False)
    bm = bpy.data.meshes.get(f"{name}_mesh")
    if not bm:
        import bmesh
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=3 if name == "moon" else 1, radius=1.0)
        bm = bpy.data.meshes.new(f"{name}_mesh")
        b.to_mesh(bm)
        b.free()
        bm.materials.append(m)
    o = bpy.data.objects.new(name, bm)
    o.location, o.scale = at, (radius,) * 3
    scene.collection.objects.link(o)


def light_scene(night):
    for o in [o for o in scene.collection.objects if o.type == "LIGHT" or o.name.startswith("Cube.haze")]:
        bpy.data.objects.remove(o)
    world(night)
    for o in [o for o in scene.collection.objects if o.name.startswith(("moon", "ember"))]:
        bpy.data.objects.remove(o)
    if night:
        lamp("SUN", 2.4, (136, 190, 200), direction=(0.45, 0.45, -0.6), size=0.02)
        lamp("SUN", 1.5, (150, 200, 214), direction=(-0.55, -0.45, -0.35), size=0.05)
        lamp("SUN", 2.0, (130, 160, 200), direction=(0.05, 0.85, -0.5), size=0.4)
        lamp("SUN", 0.9, (170, 190, 205), direction=(0.2, 0.7, -0.25), size=1.2)
        orb("moon", (-95, 420, 120), 24, (236, 228, 212), 1.5)
        r = random.Random(5)
        for i in range(170):
            x, y = r.gauss(1, 9), r.gauss(14, 10)
            orb("ember", (x, y, abs(r.gauss(2, 7)) + 0.6), r.uniform(0.025, 0.07), (255, 150, 96), 4.0)
    else:
        lamp("SUN", 3.6, (226, 232, 214), direction=(0.45, 0.35, -0.75), size=0.05)
        lamp("SUN", 1.6, (160, 190, 214), direction=(-0.6, 0.5, -0.5), size=0.5)
        lamp("SUN", 1.4, (190, 200, 196), direction=(-0.2, -0.75, -0.55), size=0.3)
    for x, y, z, colour, day, dark, reach in LIGHTS:
        power = dark * 0.65 if night else day
        if power:
            lamp("POINT", power * 3.0, colour, (x, y, z), size=0.8)


def camera(pos, look, fov=None, ortho=None):
    cam = bpy.data.cameras.new("cam")
    cam.sensor_fit = "HORIZONTAL"
    cam.clip_end = 3000
    if ortho:
        cam.type, cam.ortho_scale = "ORTHO", ortho
    else:
        cam.angle = math.radians(fov)
    o = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = o


VIEWS = {
    "eye": dict(pos=(-0.5, -39.0, 6.6), look=(0.6, 4.0, 10.0), fov=80),
    "mid": dict(pos=(1.0, -13.0, 5.0), look=(0.5, 14.0, 10.5), fov=84),
    "side": dict(pos=(-3.0, -8.0, 5.5), look=(-17.0, 9.0, 3.5), fov=72),
    "right": dict(pos=(3.0, -23.0, 5.5), look=(17.0, -6.0, 4.5), fov=74),
    "far": dict(pos=(0.0, -70.0, 24.0), look=(0.0, 6.0, 6.0), fov=55),
    "nest": dict(pos=(-9.0, 0.0, 8.0), look=(-16.0, 10.5, 1.5), fov=62),
    "top": dict(pos=(0.0, 0.0, 200.0), look=(0.0, 0.001, 0.0), ortho=70),
}


NIGHT = [0]


def render(path, samples, width=1280, height=720):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            break
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 24
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.25 if NIGHT[0] < 1 else 1.3
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- out

def rb(v):
    return (-v[0], v[2], v[1])


def fmt(v):
    return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)


ROBLOX = {
    "edge": ("Ground", "FA_redroot_edge", (255, 255, 255)),
    "crust": ("Ground", "FA_redroot_crust", (255, 255, 255)),
    "flesh": ("Fabric", "FA_redroot_flesh", (255, 255, 255)),
    "bark": ("Wood", "FA_bark", (138, 130, 124)),
    "path": ("Cobblestone", "FA_cobble", (150, 132, 116)),
    "glow": ("Neon", None, (255, 184, 104)),
    "ember": ("Neon", None, (178, 52, 48)),
    "growth": ("SmoothPlastic", None, (255, 255, 255)),
    "props": ("SmoothPlastic", None, (255, 255, 255)),
    "leaf": ("SmoothPlastic", None, (255, 255, 255)),
}


def export(pieces, objs, placed):
    everything = []
    rows = {}
    for name, group in objs.items():
        rows[name] = []
        for key, o in group.items():
            o.name = o.data.name = f"{name}_{key}"
            o.matrix_world = Matrix()
            co = [v.co for v in o.data.vertices]
            lo = Vector([min(c[i] for c in co) for i in range(3)])
            hi = Vector([max(c[i] for c in co) for i in range(3)])
            rows[name].append((key, o, (lo + hi) / 2, hi - lo, K.tris(o)))
            everything.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in everything:
        o.select_set(True)
    bpy.context.view_layer.objects.active = everything[0]
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "RedrootKit.fbx"), use_selection=True, object_types={"MESH"}, global_scale=1.0,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             mesh_smooth_type="FACE", use_triangles=True, colors_type="SRGB", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")

    used = sorted({p[0] for p in placed})
    total = sum(sum(r[4] for r in rows[p[0]]) for p in placed)
    out = ["--!strict", "-- generated by art/redroot_scene.py. Only the ids are typed by hand: keep them when it is built again.",
           "-- Meshes: art/out/redroot/RedrootKit.fbx (one Model upload, every MeshPart named as below).",
           "-- Maps: art/out/redroot/tex/redroot_<set>_{color,normal,rough,rough_wet,metal}.png. Sizes and places in studs.",
           f"-- {len(placed)} placed pieces, {total} triangles when placed.",
           "return {", f"\tmodel = {MODEL},", "\tmaps = {"]
    for key in ("edge", "crust", "flesh", "growth", "props"):
        kinds = ("color", "normal", "rough", "rough_wet") + (("metal",) if key == "props" else ())
        out.append(f"\t\t{key} = {{ " + ", ".join(f"{k} = {IDS.get(f'{key}.{k}', 0)}" for k in kinds) + " },")
    out += ["\t},", "\t-- leaf cards are Elderwood's own picture, already uploaded", "\tleafCard = 98514387800402,", "\tpieces = {"]
    for name in used:
        piece = pieces[name]
        out.append(f"\t\t{name} = {{\n\t\t\tmeshes = {{")
        for key, o, centre, size, tri in rows[name]:
            mat = key.split("_")[0]
            material_, variant, colour = ROBLOX[mat]
            if key == "leaf_leaves":
                colour = (214, 188, 92)
            elif key == "leaf_leaves_dry":
                colour = (232, 138, 66)
            extra = ""
            if key in piece.two_sided:
                extra += ", doubleSided = true"
            if key in piece.beat:
                extra += ", beat = true"
            if key in piece.twitch:
                extra += ", twitch = true"
            if key in piece.tears:
                extra += ", tears = true"
            if key in piece.opens:
                hinge, axis, degrees = piece.opens[key]
                extra += f", hinge = {{ {fmt(rb(hinge))} }}, axis = {{ {fmt(rb(axis))} }}, opens = {degrees}"
            var = f', variant = "{variant}"' if variant else ""
            out.append(f'\t\t\t\t{{ name = "{name}_{key}", set = "{mat}", material = "{material_}"{var}, color = {{ {fmt(colour)} }}, '
                       f"size = {{ {fmt((size.x, size.z, size.y))} }}, offset = {{ {fmt(rb(centre))} }}, tris = {tri}{extra} }},")
        out.append("\t\t\t},")
        boxes = ", ".join(f"{{ {fmt(rb(c))}, {fmt((s[0], s[2], s[1]))}, {yaw:.3f} }}" for c, s, yaw in piece.boxes)
        out.append(f"\t\t\tsolid = {{ {boxes} }},")
        out.append(f"\t\t\tfloor = {'true' if name.startswith('Ground') else 'false'},\n\t\t}},")
    out += ["\t},", "\t-- piece, x, y, z, yaw (radians), scale; -Z is toward the Heart from the entrance", "\tplace = {"]
    for name, x, y, z, yaw, s in placed:
        out.append(f'\t\t{{ "{name}", {fmt(rb((x, y, z)))}, {yaw:.3f}, {s:.2f} }},')
    out += ["\t},", "\t-- x, y, z, colour, brightness, range", "\tlights = {"]
    for x, y, z, colour, day, dark, reach in LIGHTS:
        out.append(f"\t\t{{ {fmt(rb((x, y, z)))}, {fmt(colour)}, {min(1.0, dark / 900 + 0.2):.2f}, {reach} }},")
    out += ["\t},", "\t-- boxes tagged InfectedZone (red mist): x, y, z, size", "\tmist = {",
            f"\t\t{{ {fmt(rb((HEART.x, HEART.y - 4, 4)))}, 44, 8, 34 }},", "\t},", "}"]
    with open(DATA, "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    worst = max((r for group in rows.values() for r in group), key=lambda r: r[4])
    print(f"mob exported {len(everything)} meshes, largest {worst[1].name} {worst[4]} triangles, placed {total}")


DATA = os.path.join(HERE, "..", "src", "shared", "Data", "RedrootSample.luau")
MODEL, IDS = 0, {}


def kept_ids():
    """ids already typed into the data file survive a rebuild"""
    global MODEL
    if not os.path.exists(DATA):
        return
    import re
    text = open(DATA).read()
    got = re.search(r"model = (\d+)", text)
    MODEL = int(got.group(1)) if got else 0
    for key in ("edge", "crust", "flesh", "growth", "props"):
        line = re.search(r"\t\t" + key + r" = \{ ([^}]*) \},", text)
        for k, v in re.findall(r"(\w+) = (\d+)", line.group(1) if line else ""):
            IDS[f"{key}.{k}"] = int(v)


def main():
    pieces = K.build_all()
    pieces.update(ground_pieces())
    kit = bpy.data.collections.new("kit")
    scene.collection.children.link(kit)
    objs = {}
    for name, p in pieces.items():
        objs[name] = K.realise(p, kit, MATS, ground=not name.startswith(("Ground", "SacHang")))
        if not name.startswith("Ground"):
            for o in objs[name].values():
                o.hide_render = True
    for name, group in objs.items():
        print(f"mob {name}: {sum(K.tris(o) for o in group.values())} tris in {len(group)} meshes, largest {max(K.tris(o) for o in group.values())}")
    placed = layout()
    # sacs hung from the trees' own branches and under the great arch
    for tree in ("DeadTreeA", "DeadTreeB"):
        at = next(p for p in placed if p[0] == tree)
        turn = Matrix.Rotation(at[4], 3, "Z")
        tips = sorted((t for t in pieces[tree].tips if 17 < t[0].z < 34), key=lambda t: -abs(t[0].x))
        for k, (tip, d, rad) in enumerate(tips[:2]):
            q = turn @ tip * at[5] + Vector((at[1], at[2], at[3]))
            placed.append(("SacClusterBig" if k == 0 else "SacCluster", q.x, q.y, q.z, k * 2.0, 1.0))
    placed += [("SacCluster", -7.0, 0.9, 31.0, 1.0, 1.2), ("SacClusterBig", 9.5, -0.4, 30.0, 0.4, 0.85)]
    show = bpy.data.collections.new("show")
    scene.collection.children.link(show)
    for name, x, y, z, yaw, s in placed:
        if name.startswith("Ground"):
            continue
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(s, 4)
        for o in objs[name].values():
            c = o.copy()
            c.hide_render = False
            c.matrix_world = m
            show.objects.link(c)
    wisps = forest(objs)
    figure(path_x(-26) - 3.4, -27.5, 0.0)
    total = sum(sum(K.tris(o) for o in objs[p[0]].values()) for p in placed)
    by = {}
    for p in placed:
        by[p[0]] = by.get(p[0], 0) + sum(K.tris(o) for o in objs[p[0]].values())
    print("mob cost " + " ".join(f"{n}:{v}" for n, v in sorted(by.items(), key=lambda q: -q[1])))
    print(f"mob placed {len(placed)} pieces, {total} triangles; kit {sum(K.tris(o) for g in objs.values() for o in g.values())}")

    os.makedirs(REVIEW, exist_ok=True)
    if "--leak" in ARGS:
        scene.cycles.samples = 8
        light_scene(False)
        camera((0.0, 0.0, 5.0), (0.0, 1.0, 5.0), fov=60)
        render(os.path.join(OUT, "leak_warm.png"), 8, 64, 32)
        os.remove(os.path.join(OUT, "leak_warm.png"))
        leak_test("")
        return
    name = arg("--out", "sample")
    samples = int(arg("--samples", "48"))
    day = [v for v in arg("--views", "eye").split(",") if v]
    night = [v for v in arg("--night", "").split(",") if v]
    for is_night, views in ((False, day), (True, night)):
        if not views:
            continue
        light_scene(is_night)
        NIGHT[0] = int(is_night)
        air = [haze((1, 18, 4), (60, 40, 8), 0.004 if is_night else 0.004, (170, 130, 118)),
               haze((0, 31, 5), (150, 10, 14), 0.028, (140, 186, 196) if is_night else (196, 200, 204)),
               haze((0, 30, 20), (320, 340, 46), 0.0022, (90, 124, 140) if is_night else (188, 194, 200))]
        for v in views:
            view = VIEWS[v]
            camera(**view)
            for a in air + wisps:
                a.hide_render = v in ("top", "far")
            render(os.path.join(REVIEW, f"{name}_{v}_{'night' if is_night else 'day'}.png"), samples, *((900, 900) if v == "top" else (1280, 720)))
            print(f"sheet {name} {v} {'night' if is_night else 'day'}")
        for a in air:
            bpy.data.objects.remove(a)

    if "--export" in ARGS:
        kept_ids()
        for c in ("show", "forest", "wood"):
            bpy.context.view_layer.layer_collection.children[c].exclude = True
        for g in objs.values():
            for o in g.values():
                o.hide_render = False
        export(pieces, objs, placed)
        import redroot_forest
        redroot_forest.write()


main()
