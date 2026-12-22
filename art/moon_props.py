"""Moonmere street props (2026-12-21 night, swarm agent A4): the small things a Kyoto street is full of, in the moon
palette, each baked (AO, grain, edge light) into one colour map:
  MHokora    roadside shrine on a stone plinth, tiled gable roof, gold crescent-and-sword crest, a paper lamp
  MShogi     a low street bench with an indigo cloth laid over it
  MOke       fire buckets stacked in a pyramid on a stand (tenbo-oke)
  MPots      a cluster of glazed pots with low pines and shrubs, as on every machiya doorstep
  MChaya     a tea stall: a counter under a small tiled roof, a plum noren, a kettle on a brazier, a paper lamp
  MTsukubai  a stone water basin with a dipper on a timber spout
  MKomodaru  three straw-wrapped sake casks on a low rack
Authored in Roblox-local studs through R(): X along the street, Y up, Z back; the front faces -Z; pivot at the base
centre. Paper lamps are separate <Prop>_Glow objects (Studio names them Paper so NightGlow lights them).
blender -b --factory-startup --python art/moon_props.py -- [--render] [--bake]
"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.join(HERE, "out", "moonprops")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"
KIT = bpy.data.collections.new("moonprops")
scene.collection.children.link(KIT)

# the moon palette as used in Studio (MoonMachiya, MoonStreets props); kind prefix drives kit_bake's noise and AO
PAL = {
    "wood_Timber": (104, 74, 66),
    "wood_Dark": (78, 58, 56),
    "wood_Plank": (150, 112, 84),
    "plain_Stone": (150, 144, 162),
    "plain_StoneDark": (112, 106, 122),
    "plain_Tile": (74, 74, 86),
    "cloth_Indigo": (60, 62, 128),
    "cloth_Plum": (104, 52, 88),
    "cloth_Straw": (206, 190, 150),
    "cloth_Cream": (228, 218, 200),
    "paint_Pot": (96, 84, 98),
    "paint_Lacquer": (88, 56, 96),
    "plain_Leaf": (56, 92, 78),
    "plain_LeafLight": (72, 112, 92),
    "metal_Iron": (46, 44, 56),
    "metal_Gold": (226, 190, 110),
    "Glow": (236, 222, 196),
}
MATS = {}
for k, c in PAL.items():
    m = bpy.data.materials.new(k)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[(v / 255) ** 2.2 for v in c], 1)
    b.inputs["Roughness"].default_value = 0.8
    MATS[k] = m


def R(p):
    return Vector((-p[0], p[2], p[1]))


class Prop:
    def __init__(self, name):
        self.name = name
        self.geo = {}

    def add(self, mat, verts, faces):
        vs, fs = self.geo.setdefault(mat, ([], []))
        base = len(vs)
        vs.extend([Vector(v) for v in verts])
        fs.extend([[i + base for i in f] for f in faces])

    def box(self, mat, lo, hi, tf=None):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        if tf:
            v = [tf(Vector(p)) for p in v]
        self.add(mat, v, [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 4, 7, 3]])

    def cyl(self, mat, c, r0, h, seg=12, r1=None, axis="y"):
        """a (tapered) cylinder standing on c along +axis"""
        r1 = r0 if r1 is None else r1
        cx, cy, cz = c
        v = []
        for t, r in ((0, r0), (h, r1)):
            for k in range(seg):
                a = k / seg * math.tau
                u, w = math.cos(a) * r, math.sin(a) * r
                if axis == "y":
                    v.append((cx + u, cy + t, cz + w))
                elif axis == "x":
                    v.append((cx + t, cy + u, cz + w))
                else:
                    v.append((cx + u, cy + w, cz + t))
        f = [[k, (k + 1) % seg, seg + (k + 1) % seg, seg + k] for k in range(seg)]
        f.append(list(range(seg - 1, -1, -1)))
        f.append([seg + k for k in range(seg)])
        self.add(mat, v, f)

    def blob(self, mat, c, r, sy=0.8, sub=2):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        v = [(c[0] + p.co.x, c[1] + p.co.z * sy, c[2] + p.co.y) for p in bm.verts]
        f = [[vv.index for vv in fa.verts] for fa in bm.faces]
        bm.free()
        self.add(mat, v, f)

    def gable_roof(self, mat, x0, x1, z0, z1, y, rise, over=0.4):
        """a tiled gable roof, ridge along x, two slabs plus round ridge"""
        zc = (z0 + z1) / 2
        half = (z1 - z0) / 2 + over
        for s in (-1, 1):
            def tf(p, s=s):
                d = abs(p.z - zc)
                return Vector((p.x, p.y + rise * (1 - d / half), p.z))
            za, zb = (zc - half, zc) if s < 0 else (zc, zc + half)
            self.box(mat, (x0 - over, y, za), (x1 + over, y + 0.22, zb), tf=tf)
            k = x0 - over + 0.2
            while k < x1 + over - 0.1:
                zz = zc - half if s < 0 else zc + half
                self.add(mat, *_tube((k, y + 0.3, zz), (k, y + 0.3 + rise - 0.05, zc), 0.09, 6))
                k += 0.4
        self.add(mat, *_tube((x0 - over - 0.1, y + rise + 0.32, zc), (x1 + over + 0.1, y + rise + 0.32, zc), 0.2, 8))

    def build(self):
        objs = []
        for mat, (vs, fs) in self.geo.items():
            name = self.name + ("_Glow" if mat == "Glow" else "")
            me = bpy.data.meshes.new(name + "_" + mat)
            me.from_pydata([R(p) for p in vs], [], fs)
            o = bpy.data.objects.new(name + "_" + mat, me)
            KIT.objects.link(o)
            o.data.materials.append(MATS[mat])
            objs.append(o)
        # join every non-glow material into one object named after the prop
        main = [o for o in objs if not o.name.endswith("_Glow")]
        glow = [o for o in objs if o.name.endswith("_Glow")]
        bpy.ops.object.select_all(action="DESELECT")
        for o in main:
            o.select_set(True)
        bpy.context.view_layer.objects.active = main[0]
        bpy.ops.object.join()
        j = bpy.context.view_layer.objects.active
        j.name = self.name
        j.data.name = self.name
        out = [j]
        for g in glow:
            g.name = self.name + "_Glow"
            out.append(g)
        for o in out:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(o.data)
            bm.free()
        return out


def _tube(p0, p1, r, seg):
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    up = Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))
    u = ax.cross(up).normalized()
    w = ax.cross(u).normalized()
    v = []
    for p in (p0, p1):
        for k in range(seg):
            a = k / seg * math.tau
            v.append(p + (u * math.cos(a) + w * math.sin(a)) * r)
    f = [[k, (k + 1) % seg, seg + (k + 1) % seg, seg + k] for k in range(seg)]
    f.append(list(range(seg - 1, -1, -1)))
    f.append([seg + k for k in range(seg)])
    return v, f


def crest(p, mat, cx, cy, z, s):
    pts = []
    n = 12
    for i in range(n + 1):
        a = math.radians(70 + 220 * i / n)
        pts.append((cx + math.cos(a) * 0.9 * s, cy + math.sin(a) * 0.9 * s))
    for i in range(n, -1, -1):
        a = math.radians(70 + 220 * i / n)
        pts.append((cx + 0.28 * s + math.cos(a) * 0.68 * s, cy + 0.1 * s + math.sin(a) * 0.68 * s))
    k = len(pts)
    v = [(x, y, z - 0.08) for x, y in pts] + [(x, y, z) for x, y in pts]
    f = [list(range(k - 1, -1, -1)), [k + i for i in range(k)]] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)]
    p.add(mat, v, f)
    p.box(mat, (cx - 0.05 * s, cy - 1.1 * s, z - 0.1), (cx + 0.05 * s, cy + 0.9 * s, z - 0.01))
    p.box(mat, (cx - 0.35 * s, cy + 0.62 * s, z - 0.12), (cx + 0.35 * s, cy + 0.72 * s, z - 0.01))


def hokora():
    p = Prop("MHokora")
    p.box("plain_StoneDark", (-1.4, 0, -1.2), (1.4, 0.5, 1.2))
    p.box("plain_Stone", (-1.15, 0.5, -0.95), (1.15, 2.1, 0.95))
    p.box("plain_StoneDark", (-1.3, 2.1, -1.1), (1.3, 2.3, 1.1))
    # the shrine house
    p.box("wood_Timber", (-0.9, 2.3, -0.7), (0.9, 2.45, 0.8))
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.box("wood_Dark", (sx * 0.78 - 0.08, 2.45, sz * 0.6 - 0.08), (sx * 0.78 + 0.08, 3.8, sz * 0.6 + 0.08))
    p.box("wood_Timber", (-0.7, 2.45, -0.15), (0.7, 3.7, 0.7))
    p.box("paint_Lacquer", (-0.55, 2.55, -0.5), (0.55, 3.45, -0.15))
    p.box("wood_Dark", (-0.8, 3.7, -0.72), (0.8, 3.85, 0.72))
    p.gable_roof("plain_Tile", -0.85, 0.85, -0.75, 0.75, 3.85, 0.65, over=0.35)
    crest(p, "metal_Gold", 0, 3.05, -0.52, 0.3)
    # offerings: two small cups and a step
    p.box("plain_Stone", (-0.9, 2.3, -1.1), (0.9, 2.42, -0.75))
    for x in (-0.5, 0.5):
        p.cyl("cloth_Cream", (x, 2.42, -0.92), 0.1, 0.16, seg=8)
    # hanging lamp at the front corner
    p.box("wood_Dark", (0.9, 3.7, -0.9), (1.25, 3.78, -0.82))
    p.cyl("wood_Dark", (1.2, 3.35, -0.86), 0.18, 0.06, seg=8)
    p.cyl("Glow", (1.2, 3.0, -0.86), 0.16, 0.36, seg=10, r1=0.15)
    return p


def shogi():
    p = Prop("MShogi")
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.box("wood_Dark", (sx * 2.6 - 0.14, 0, sz * 0.55 - 0.14), (sx * 2.6 + 0.14, 1.55, sz * 0.55 + 0.14))
        p.box("wood_Dark", (sx * 2.6 - 0.1, 0.35, -0.55), (sx * 2.6 + 0.1, 0.5, 0.55))
    p.box("wood_Dark", (-2.6, 0.35, -0.06), (2.6, 0.48, 0.06))
    x = -2.95
    while x < 2.9:
        p.box("wood_Plank", (x + 0.02, 1.55, -0.85), (x + 0.48, 1.75, 0.85))
        x += 0.5
    # the cloth: laid over the middle and hanging over the front and back edges
    p.box("cloth_Indigo", (-2.2, 1.75, -0.9), (2.2, 1.82, 0.9))
    p.box("cloth_Indigo", (-2.2, 1.25, -0.96), (2.2, 1.82, -0.9))
    p.box("cloth_Indigo", (-2.2, 1.25, 0.9), (2.2, 1.82, 0.96))
    return p


def oke():
    p = Prop("MOke")
    p.box("wood_Dark", (-1.6, 0, -0.65), (1.6, 0.25, 0.65))
    for sx in (-1, 1):
        p.box("wood_Dark", (sx * 1.45 - 0.1, 0.25, -0.55), (sx * 1.45 + 0.1, 0.9, 0.55))
    p.box("wood_Timber", (-1.6, 0.9, -0.65), (1.6, 1.05, 0.65))
    rows = [(-1.0, 0.0, 1.0), (-0.5, 0.5), (0.0,)]
    y = 1.05
    for r in rows:
        for x in r:
            p.cyl("wood_Timber", (x, y, 0), 0.46, 0.72, seg=12, r1=0.5)
            for hy in (0.12, 0.58):
                p.cyl("metal_Iron", (x, y + hy, 0), 0.475 + hy * 0.05, 0.06, seg=12)
            p.cyl("paint_Lacquer", (x, y + 0.72, 0), 0.4, 0.02, seg=12)
        y += 0.74
    # the painted fire-watch board: a cream plaque with the crest
    p.box("cloth_Cream", (-0.6, 0.35, -0.72), (0.6, 0.85, -0.66))
    return p


def pots():
    p = Prop("MPots")
    spots = [((-0.9, 0, -0.1), 0.55, 0.9, "pine"), ((0.25, 0, 0.15), 0.42, 0.7, "shrub"), ((1.0, 0, -0.25), 0.34, 0.55, "fern"),
             ((-0.15, 0, -0.55), 0.28, 0.45, "moss")]
    for (cx, cy, cz), r, h, kind in spots:
        p.cyl("paint_Pot", (cx, cy, cz), r * 0.75, h, seg=12, r1=r)
        p.cyl("paint_Pot", (cx, cy + h - 0.06, cz), r + 0.05, 0.1, seg=12)
        p.cyl("wood_Dark", (cx, cy + h - 0.1, cz), r - 0.04, 0.08, seg=12)
        top = h - 0.02
        if kind == "pine":
            p.cyl("wood_Dark", (cx, top, cz), 0.07, 0.9, seg=6, r1=0.05)
            for (dx, dy, dz, rr) in ((0, 0.95, 0, 0.42), (0.35, 0.65, 0.1, 0.32), (-0.3, 0.75, -0.1, 0.3)):
                p.blob("plain_Leaf", (cx + dx, top + dy, cz + dz), rr, sy=0.55)
        elif kind == "shrub":
            for (dx, dy, dz, rr) in ((0, 0.3, 0, 0.42), (0.18, 0.42, 0.12, 0.3), (-0.15, 0.4, -0.1, 0.28)):
                p.blob("plain_LeafLight", (cx + dx, top + dy, cz + dz), rr, sy=0.8)
        elif kind == "fern":
            for k in range(6):
                a = k / 6 * math.tau
                p.box("plain_LeafLight", (cx - 0.05, top, cz - 0.05), (cx + 0.05, top + 0.5, cz + 0.05),
                      tf=lambda q, a=a: Vector((cx + (q.x - cx) + math.cos(a) * (q.y - top) * 0.7, q.y, cz + (q.z - cz) + math.sin(a) * (q.y - top) * 0.7)))
        else:
            p.blob("plain_Leaf", (cx, top + 0.05, cz), 0.26, sy=0.4, sub=1)
    return p


def chaya():
    p = Prop("MChaya")
    W, D = 5.0, 3.0
    p.box("plain_StoneDark", (-W / 2 - 0.2, 0, -D / 2 - 0.2), (W / 2 + 0.2, 0.25, D / 2 + 0.2))
    for sx in (-1, 1):
        for sz in (-1, 1):
            p.box("wood_Timber", (sx * (W / 2 - 0.15) - 0.15, 0.25, sz * (D / 2 - 0.15) - 0.15),
                  (sx * (W / 2 - 0.15) + 0.15, 7.2, sz * (D / 2 - 0.15) + 0.15))
    # back wall of boards, counter across the front
    x = -W / 2
    while x < W / 2 - 0.01:
        p.box("wood_Dark", (x + 0.02, 0.25, D / 2 - 0.25), (x + 0.48, 7.0, D / 2 - 0.05))
        x += 0.5
    p.box("wood_Timber", (-W / 2, 0.25, -0.6), (W / 2, 3.2, -0.2))
    p.box("wood_Plank", (-W / 2 - 0.1, 3.2, -0.95), (W / 2 + 0.1, 3.45, 0.0))
    # shelf of cups and jars on the back wall
    p.box("wood_Plank", (-W / 2 + 0.3, 4.4, D / 2 - 0.75), (W / 2 - 0.3, 4.55, D / 2 - 0.25))
    for k in range(7):
        xx = -W / 2 + 0.7 + k * 0.6
        p.cyl("paint_Pot" if k % 2 else "cloth_Cream", (xx, 4.55, D / 2 - 0.5), 0.17, 0.35 + 0.1 * (k % 3), seg=10)
    # brazier and kettle on the counter
    p.cyl("metal_Iron", (1.4, 3.45, -0.45), 0.42, 0.5, seg=12, r1=0.36)
    p.cyl("metal_Iron", (1.4, 3.95, -0.45), 0.34, 0.4, seg=12, r1=0.22)
    p.add("metal_Iron", *_tube((1.4, 4.42, -0.45), (1.4, 4.62, -0.45), 0.05, 6))
    for k in range(3):
        p.cyl("cloth_Cream", (-1.4 + k * 0.45, 3.45, -0.5), 0.13, 0.22, seg=10)
    p.gable_roof("plain_Tile", -W / 2, W / 2, -D / 2 - 0.5, D / 2, 7.2, 1.1, over=0.5)
    p.box("wood_Dark", (-W / 2 - 0.1, 6.9, -D / 2 - 0.3), (W / 2 + 0.1, 7.25, -D / 2 + 0.05))
    # noren in four strips under the front beam, with the crest in the middle strips
    for k in range(4):
        x0 = -W / 2 + 0.2 + k * (W - 0.4) / 4
        p.box("cloth_Plum", (x0 + 0.03, 5.4, -D / 2 - 0.12), (x0 + (W - 0.4) / 4 - 0.03, 6.9, -D / 2 - 0.06))
    crest(p, "cloth_Cream", 0, 6.15, -D / 2 - 0.12, 0.42)
    # paper lamp hanging at the front corner
    p.box("wood_Dark", (W / 2 - 0.4, 6.5, -D / 2 - 0.35), (W / 2 - 0.3, 6.9, -D / 2 - 0.25))
    p.cyl("Glow", (W / 2 - 0.35, 5.6, -D / 2 - 0.3), 0.3, 0.9, seg=12, r1=0.28)
    p.cyl("wood_Dark", (W / 2 - 0.35, 6.5, -D / 2 - 0.3), 0.22, 0.08, seg=10)
    return p


def tsukubai():
    p = Prop("MTsukubai")
    p.blob("plain_StoneDark", (0, 0.1, 0), 1.2, sy=0.25, sub=2)
    p.cyl("plain_Stone", (0, 0, 0), 0.75, 1.0, seg=14, r1=0.68)
    p.cyl("cloth_Indigo", (0, 0.86, 0), 0.48, 0.1, seg=14)  # dark water in the bowl
    p.cyl("plain_Stone", (0, 0.96, 0), 0.7, 0.06, seg=14, r1=0.7)
    p.box("wood_Timber", (0.9, 0, 0.6), (1.15, 1.9, 0.85))
    p.add("wood_Timber", *_tube((1.0, 1.7, 0.7), (0.2, 1.45, 0.1), 0.08, 8))
    p.add("wood_Dark", *_tube((-0.3, 1.02, -0.2), (0.5, 1.06, 0.3), 0.03, 6))
    p.cyl("wood_Dark", (-0.4, 1.0, -0.26), 0.12, 0.14, seg=8)
    for a, d in ((0.6, 1.3), (2.4, 1.2), (4.0, 1.4)):
        p.blob("plain_Stone", (math.cos(a) * d, 0.05, math.sin(a) * d), 0.35, sy=0.45, sub=1)
    return p


def komodaru():
    p = Prop("MKomodaru")
    p.box("wood_Dark", (-2.1, 0, -0.8), (2.1, 0.3, 0.8))
    for x, y in ((-1.0, 0.3), (1.0, 0.3), (0.0, 1.95)):
        p.cyl("cloth_Straw", (x, y, 0), 0.82, 1.65, seg=14, r1=0.82)
        for hy in (0.2, 1.45):
            p.cyl("wood_Dark", (x, y + hy, 0), 0.85, 0.08, seg=14)
        p.cyl("cloth_Cream", (x, y + 1.65, 0), 0.7, 0.04, seg=14)
        # the brand label on the front, plum with a cream mark
        p.box("cloth_Plum", (x - 0.38, y + 0.45, -0.87), (x + 0.38, y + 1.25, -0.8))
        p.box("cloth_Cream", (x - 0.12, y + 0.6, -0.89), (x + 0.12, y + 1.1, -0.86))
    return p


BUILDERS = [hokora, shogi, oke, pots, chaya, tsukubai, komodaru]
PIECES = []
for b in BUILDERS:
    PIECES += b().build()

for o in PIECES:
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("PIECE", o.name, tris, [round(d, 3) for d in o.dimensions])

if "--render" in ARGS:
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.5, 0.55, 0.65, 1)
    bg.inputs["Strength"].default_value = 0.8
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = Vector((0.5, 0.8, -0.6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    names = [o for o in PIECES]
    x = -18
    seen = set()
    for o in PIECES:
        base = o.name.replace("_Glow", "")
        if base not in seen:
            seen.add(base)
            x += 6
        o.location = R((x, 0, 0))
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1400, 600
    cam = bpy.data.cameras.new("cam")
    cam.lens = 32
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    co.location = R((3, 9, -26))
    co.rotation_euler = (R((3, 2, 0)) - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, "props_front.png")
    bpy.ops.render.render(write_still=True)
    for o in PIECES:
        o.location = (0, 0, 0)

if "--bake" in ARGS:
    import kit_check
    import moon_bakefast as kit_bake
    info = {}
    for o in PIECES:
        if o.name.endswith("_Glow"):
            continue
        r = kit_bake.bake(o, os.path.join(OUT, o.name + ".png"), res=512, samples=16)
        info[o.name] = {"tps": r["texels_per_stud"], "s": r["seconds"]}
        print("BAKED", o.name, info[o.name], flush=True)
    for o in PIECES:
        kit_check.degenerate(o, fix=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in PIECES:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PIECES[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "MoonProps.fbx"), use_selection=True, object_types={"MESH"},
                             global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z",
                             axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                             use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)
    cen = {}
    for o in PIECES:
        pts = [v.co for v in o.data.vertices]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        cen[o.name] = {"c": [-(lo.x + hi.x) / 2, (lo.z + hi.z) / 2, (lo.y + hi.y) / 2], "s": [hi.x - lo.x, hi.z - lo.z, hi.y - lo.y]}
    with open(os.path.join(OUT, "props.json"), "w") as f:
        json.dump({"bake": info, "centres": cen}, f, indent=1)
    print("EXPORTED")
