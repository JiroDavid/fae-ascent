"""Flora kit: modelled 3D flowers, buds, blossom clusters, hanging racemes, fruit and pods that replace the flat
flower cards everywhere. One mesh per material per piece; colours come from the homeland palettes in
src/server/Map/Flora.luau, so one upload serves Elderwood, Moonmere, the Forge and the dockside sample.
blender -b --factory-startup --python art/flora_kit.py -- [--render elder,moon,forge] [--export]
Built in studs: upright pieces stand on z 0, hanging pieces hang from z 0, heads are centred on the origin.
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAU = math.tau

# preview palettes, kept equal to Flora.luau
PALETTES = {
    "elder": {"Petal": (236, 178, 74), "Tip": (250, 236, 196), "Green": (92, 142, 64), "Glow": (255, 214, 120),
              "Glow2": (126, 236, 206), "Fruit": (226, 160, 52)},
    "moon": {"Petal": (58, 104, 196), "Tip": (150, 214, 236), "Green": (54, 112, 104), "Glow": (150, 206, 255),
             "Glow2": (196, 176, 255), "Fruit": (112, 98, 206)},
    "forge": {"Petal": (178, 44, 26), "Tip": (255, 148, 52), "Green": (52, 58, 42), "Glow": (255, 168, 60),
              "Glow2": (255, 112, 40), "Fruit": (214, 84, 30)},
}
GLOWS = ("Glow", "Glow2")


class Piece:
    def __init__(self, name):
        self.name = name
        self.bms = {}

    def bm(self, mat):
        if mat not in self.bms:
            self.bms[mat] = bmesh.new()
        return self.bms[mat]

    def add(self, mat, verts, faces):
        bm = self.bm(mat)
        vs = [bm.verts.new(v) for v in verts]
        for f in faces:
            bm.faces.new([vs[j] for j in f])

    def tube(self, mat, pts, radii, sides=5, cap=True):
        verts, faces = [], []
        pts = [Vector(p) for p in pts]
        prev = None
        for i, (p, r) in enumerate(zip(pts, radii)):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = d.orthogonal().normalized() if prev is None else (prev - d * prev.dot(d)).normalized()
            prev = a
            b = d.cross(a)
            for k in range(sides):
                t = k / sides * TAU
                verts.append(p + (a * math.cos(t) + b * math.sin(t)) * r)
        for i in range(len(pts) - 1):
            for k in range(sides):
                n = (k + 1) % sides
                faces.append([i * sides + k, i * sides + n, (i + 1) * sides + n, (i + 1) * sides + k])
        if cap:
            faces.append(list(range(sides - 1, -1, -1)))
            if radii[-1] > 0.0001:
                faces.append([(len(pts) - 1) * sides + k for k in range(sides)])
        self.add(mat, verts, faces)

    def ball(self, mat, c, r, seg=8, rings=5, stretch=(1, 1, 1), m=None):
        tmp = bmesh.new()
        bmesh.ops.create_uvsphere(tmp, u_segments=seg, v_segments=rings, radius=r)
        M = m or Matrix.Identity(4)
        for v in tmp.verts:
            v.co = Vector((v.co.x * stretch[0], v.co.y * stretch[1], v.co.z * stretch[2]))
            v.co = M @ v.co + Vector(c)
        tmp.verts.index_update()
        self.add(mat, [v.co.copy() for v in tmp.verts], [[v.index for v in f.verts] for f in tmp.faces])
        tmp.free()

    def gem(self, mat, c, r, h=None):
        """a small diamond: 8 triangles, for stamen tips, berries and blossom centres"""
        c = Vector(c)
        h = h or r
        v = [c + Vector((r, 0, 0)), c + Vector((0, r, 0)), c + Vector((-r, 0, 0)), c + Vector((0, -r, 0)),
             c + Vector((0, 0, h)), c + Vector((0, 0, -h))]
        self.add(mat, v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]])

    def petal(self, base, tip, o, d, n, L, W, cup=0.35, curl=0.0, rows=4, split=0.5, shape="point", twist=0.0):
        """a curved petal or leaf: rows along its length, a V cross-section that cups towards n,
        curling back by `curl` radians at the tip; the outer part takes the tip material"""
        o, d, n = Vector(o), Vector(d).normalized(), Vector(n)
        n = (n - d * n.dot(d)).normalized()
        b = d.cross(n)
        pts = []
        c = o.copy()
        step = L / rows
        for i in range(rows + 1):
            t = i / rows
            a = curl * t ** 1.4
            dd = d * math.cos(a) - n * math.sin(a)
            nn = n * math.cos(a) + d * math.sin(a)
            bb = b * math.cos(twist * t) + nn * math.sin(twist * t)
            nn2 = nn * math.cos(twist * t) - b * math.sin(twist * t)
            if shape == "round":
                w = W * max(0.18, math.sin(math.pi * (0.12 + 0.8 * t)) ** 0.55) * (0.55 + 0.45 * t ** 0.4)
            elif shape == "leaf":
                w = W * max(0.05, math.sin(math.pi * min(t, 0.97)) ** 0.8)
            else:
                w = W * max(0.06, math.sin(math.pi * (0.08 + 0.92 * t)) ** 0.7)
            row = [c - bb * w + nn2 * cup * w, c + nn2 * cup * w * -0.15, c + bb * w + nn2 * cup * w]
            pts.append(row)
            c = c + dd * step
        cut = max(1, min(rows - 1, round(rows * split)))
        for mat, r0, r1 in ((base, 0, cut), (tip, cut, rows)):
            if r1 <= r0:
                continue
            verts, faces = [], []
            for i in range(r0, r1 + 1):
                verts += pts[i]
            for i in range(r1 - r0):
                for j in range(2):
                    a = i * 3 + j
                    faces.append([a, a + 1, a + 4, a + 3])
            self.add(mat, verts, faces)
        return pts[-1][1]

    def objects(self, coll, mats):
        out = []
        for mat, bm in self.bms.items():
            bm.verts.index_update()
            me = bpy.data.meshes.new(f"{self.name}__{mat}")
            bm.to_mesh(me)
            me.materials.append(mats[mat])
            tris = sum(len(p.vertices) - 2 for p in me.polygons)
            ob = bpy.data.objects.new(me.name, me)
            coll.objects.link(ob)
            vs = [v.co for v in me.vertices]
            lo = Vector(tuple(min(v[i] for v in vs) for i in range(3)))
            hi = Vector(tuple(max(v[i] for v in vs) for i in range(3)))
            out.append((mat, ob, (lo + hi) / 2, hi - lo, tris))
        return out


def frame(axis):
    axis = Vector(axis).normalized()
    side = axis.orthogonal().normalized()
    return axis, side, axis.cross(side)


def ring_dirs(count, tilt, phase=0.0):
    """unit directions around +z, lifted by tilt radians above the horizontal"""
    return [Vector((math.cos(phase + k * TAU / count) * math.cos(tilt), math.sin(phase + k * TAU / count) * math.cos(tilt),
                    math.sin(tilt))) for k in range(count)]


def curve(a, b, bend, n=4):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / n) + Vector(bend) * math.sin(math.pi * i / n) for i in range(n + 1)]


# ---------------------------------------------------------------- flower heads

def lily_head(p, c, up, s, r):
    """golden lily: a closed bulb of cupped inner petals, flared outer petals curling down, a sepal ring
    under it and stamens with glowing tips"""
    c = Vector(c)
    up = Vector(up).normalized()
    m = up.to_track_quat("Z", "Y").to_matrix()
    for k, d in enumerate(ring_dirs(5, 0.95, r.uniform(0, 1))):
        dd = m @ d
        p.petal("Petal", "Tip", c + dd * 0.22 * s, dd, -(m @ Vector((d.x, d.y, 0))), 1.2 * s, 0.6 * s, cup=0.7, curl=-0.85, rows=3, split=0.67, shape="round")
    for k, d in enumerate(ring_dirs(5, 0.55, 0.63)):
        dd = m @ d
        p.petal("Petal", "Tip", c + dd * 0.2 * s + up * 0.15 * s, dd, up, 1.45 * s, 0.36 * s, cup=0.4, curl=1.35 + r.uniform(-0.2, 0.2), rows=4, split=0.5)
    for d in ring_dirs(5, -0.25, 0.3):
        dd = m @ d
        p.petal("Green", "Green", c - up * 0.15 * s, dd, up, 0.75 * s, 0.28 * s, cup=0.3, curl=0.5, rows=2, shape="leaf")
    for k in range(4):
        a = k * TAU / 4 + 0.4
        tip = c + up * 1.55 * s + (m @ Vector((math.cos(a), math.sin(a), 0))) * 0.28 * s
        p.tube("Tip", [c + up * 0.3 * s, tip], [0.05 * s, 0.035 * s], 3, cap=False)
        p.gem("Glow", tip + up * 0.08 * s, 0.11 * s, 0.17 * s)


def glow_head(p, c, up, s, r, petals=4):
    """the glow flower: four broad petals with rolled edges round an orb that glows, ringed by a gold cage,
    and stamens on long stalks tipped with a second glow"""
    c = Vector(c)
    up = Vector(up).normalized()
    m = up.to_track_quat("Z", "Y").to_matrix()
    ph = r.uniform(0, 1)
    for k, d in enumerate(ring_dirs(petals, 0.5, ph)):
        dd = m @ d
        p.petal("Petal", "Tip", c + dd * 0.25 * s, dd, up, 1.7 * s, 0.85 * s, cup=0.38, curl=0.55 + r.uniform(-0.15, 0.15), rows=4, split=0.55, shape="round", twist=r.uniform(-0.25, 0.25))
    p.ball("Glow", c + up * 0.42 * s, 0.5 * s, 8, 6)
    for k in range(3):
        a = k * TAU / 3
        rot = Matrix.Rotation(a, 3, up) @ Matrix.Rotation(0.6, 3, m @ Vector((1, 0, 0)))
        pts = []
        for j in range(9):
            t = j / 8 * TAU
            pts.append(c + up * 0.42 * s + rot @ (m @ Vector((math.cos(t), math.sin(t), 0))) * 0.56 * s)
        p.tube("Fruit", pts, [0.06 * s] * 9, 3, cap=False)
    for k in range(5):
        a = ph + k * TAU / 5 + 0.3
        out = m @ Vector((math.cos(a), math.sin(a), 0))
        base = c + up * 0.3 * s + out * 0.3 * s
        tip = base + up * 1.1 * s + out * 0.55 * s
        p.tube("Green", [base, base.lerp(tip, 0.5) + up * 0.12 * s, tip], [0.045 * s, 0.035 * s, 0.025 * s], 3, cap=False)
        p.gem("Glow2", tip, 0.1 * s, 0.13 * s)


def rose_head(p, c, up, s, r, opened=1.0):
    """layered rose: a tight spiral centre, then two rings of cupped round petals opening outwards"""
    c = Vector(c)
    up = Vector(up).normalized()
    m = up.to_track_quat("Z", "Y").to_matrix()
    ph = r.uniform(0, 1)
    rings = [(3, 1.45, 0.5, 0.36, -0.5, 0.05), (5, 1.25, 0.75, 0.5, -0.1, 0.14), (5, 0.95, 0.9, 0.58, 0.45, 0.24)]
    if opened < 1:
        rings = rings[:2]
    for i, (n, tilt, L, W, curl, off) in enumerate(rings):
        for k, d in enumerate(ring_dirs(n, tilt + (1 - opened) * 0.35, ph + i * 0.6)):
            dd = m @ d
            inward = -(m @ Vector((d.x, d.y, 0))).normalized()
            p.petal("Petal", "Tip", c + dd * off * s, dd, inward, L * s, W * s, cup=0.6, curl=-0.3 + curl * opened, rows=3, split=0.67, shape="round")
    for d in ring_dirs(5, -0.45, ph + 0.3):
        p.petal("Green", "Green", c - up * 0.05 * s, m @ d, up, 0.55 * s, 0.14 * s, cup=0.2, curl=0.4, rows=2, shape="leaf")


def bud(p, c, up, s, r, mat="Petal", glow=True):
    """a closed bud: four petals folded round a glowing core, their tips just parting"""
    c = Vector(c)
    up = Vector(up).normalized()
    m = up.to_track_quat("Z", "Y").to_matrix()
    for d in ring_dirs(4, 1.25, r.uniform(0, 1)):
        dd = m @ d
        p.petal(mat, mat, c + dd * 0.08 * s, dd, -(m @ Vector((d.x, d.y, 0))), 0.9 * s, 0.38 * s, cup=0.7, curl=-0.55, rows=2, shape="round")
    if glow:
        p.ball("Glow", c + up * 0.42 * s, 0.24 * s, 6, 4, (1, 1, 1.4))
    for d in ring_dirs(3, -0.6, 0.5):
        p.petal("Green", "Green", c, m @ d, up, 0.4 * s, 0.12 * s, cup=0.2, curl=0.3, rows=1, shape="leaf")


def blossom(p, c, up, s, r, petals=5):
    """one small five-petal blossom for clusters: each petal two quads, base colour fading to the tip colour"""
    c = Vector(c)
    up = Vector(up).normalized()
    m = up.to_track_quat("Z", "Y").to_matrix()
    for d in ring_dirs(petals, 0.35, r.uniform(0, 1)):
        dd = m @ d
        p.petal("Petal", "Tip", c, dd, up, 0.62 * s, 0.3 * s, cup=0.35, curl=0.35, rows=2, split=0.5, shape="round")
    p.gem("Glow", c + up * 0.06 * s, 0.1 * s, 0.08 * s)


def leaf(p, base, d, up, L, W, r, curl=0.6):
    p.petal("Green", "Green", base, d, up, L, W, cup=0.22, curl=curl + r.uniform(-0.15, 0.15), rows=3, shape="leaf", twist=r.uniform(-0.3, 0.3))


# ---------------------------------------------------------------- pieces

def fl_lily(seed=1):
    p, r = Piece("FlLily"), random.Random(seed)
    top = Vector((0.15, -0.1, 2.6))
    pts = curve((0, 0, 0), top, (0.15, 0.1, 0), 4)
    p.tube("Green", pts, [0.14, 0.12, 0.1, 0.09, 0.08], 5)
    lily_head(p, top, (0.08, -0.05, 1), 1.0, r)
    for k, (h, a) in enumerate(((0.9, 0.4), (1.3, 3.3))):
        base = Vector(pts[1]).lerp(Vector(pts[2]), 0.5 if k else 0.1)
        d = Vector((math.cos(a), math.sin(a), 0.55))
        leaf(p, base, d, (0, 0, 1), 1.6, 0.48, r, 0.9)
    for a in (1.2, 2.6, 4.4, 5.6):
        leaf(p, (0, 0, 0.05), (math.cos(a), math.sin(a), 0.5), (0, 0, 1), 1.0, 0.36, r, 1.1)
    return p


def fl_glow(seed=2):
    p, r = Piece("FlGlow"), random.Random(seed)
    top = Vector((0.2, 0.1, 3.2))
    for k in range(2):
        pts = []
        for i in range(7):
            t = i / 6
            a = t * 3.2 + k * math.pi
            pts.append(Vector((math.cos(a) * 0.14 * (1 - t * 0.5), math.sin(a) * 0.14 * (1 - t * 0.5), 0)) + top * t * 0.96)
        p.tube("Green", pts, [0.11 - 0.05 * i / 6 for i in range(7)], 4)
    glow_head(p, top, (0.1, 0.05, 1), 0.95, r)
    side = Vector((0.55, -0.35, 1.7))
    p.tube("Green", curve((0.05, 0, 1.2), side, (0.15, -0.1, 0), 3), [0.06, 0.05, 0.045, 0.04], 3)
    bud(p, side, (0.6, -0.4, 0.7), 1.0, r)
    for k in range(5):
        a = k * TAU / 5 + r.uniform(-0.2, 0.2)
        leaf(p, (0, 0, 0.08), (math.cos(a), math.sin(a), 0.35), (0, 0, 1), 1.55, 0.62, r, 0.7)
    return p


def fl_head(seed=3):
    p, r = Piece("FlHead"), random.Random(seed)
    glow_head(p, (0, 0, 0), (0, 0, 1), 0.75, r, 5)
    return p


def fl_rose(seed=4):
    p, r = Piece("FlRose"), random.Random(seed)
    main = Vector((0.1, 0.05, 3.0))
    stem = curve((0, 0, 0), main, (-0.2, 0.1, 0), 5)
    p.tube("Green", stem, [0.11, 0.1, 0.09, 0.08, 0.075, 0.07], 4)
    rose_head(p, main, (0.05, 0, 1), 0.95, r)
    for k, (fork, tip, up) in enumerate((((-0.1, 0.05, 1.3), (-0.8, 0.35, 2.3), (-0.5, 0.25, 1)), ((0.0, 0.02, 0.9), (0.7, -0.3, 1.75), (0.5, -0.25, 1)))):
        p.tube("Green", curve(fork, tip, (0, 0, 0.1), 3), [0.07, 0.06, 0.05, 0.045], 3)
        rose_head(p, tip, up, 0.6, r, 0.0) if k else bud(p, tip, up, 0.85, r, "Tip", False)
    for k in range(6):
        t = 0.2 + k * 0.13
        q = Vector(stem[0]).lerp(Vector(main), t)
        a = k * 2.3
        out = Vector((math.cos(a), math.sin(a), 0))
        p.tube("Green", [q + out * 0.06, q + out * 0.26 + Vector((0, 0, 0.12))], [0.05, 0.0], 3)
    for k in range(4):
        a = k * 1.7 + 0.4
        q = Vector(stem[1 + k % 3])
        leaf(p, q, (math.cos(a), math.sin(a), 0.3), (0, 0, 1), 0.8, 0.3, r, 0.5)
    return p


def fl_buds(seed=5):
    p, r = Piece("FlBuds"), random.Random(seed)
    stem = curve((0, 0, 0), (0.2, 0.1, 2.4), (0.3, -0.1, 0), 4)
    p.tube("Green", stem, [0.09, 0.08, 0.07, 0.06, 0.05], 4)
    bud(p, stem[-1], (0.1, 0, 1), 0.85, r)
    for k, (t, a, l) in enumerate(((0.35, 0.5, 0.9), (0.55, 2.7, 0.8), (0.72, 4.6, 0.7), (0.5, 1.6, 0.6))):
        q = Vector(stem[0]).lerp(Vector(stem[-1]), t)
        out = Vector((math.cos(a), math.sin(a), 0.9)).normalized()
        tip = q + out * l
        p.tube("Green", [q, q.lerp(tip, 0.5) + Vector((0, 0, 0.12)), tip], [0.05, 0.04, 0.035], 3, cap=False)
        bud(p, tip, out + Vector((0, 0, 0.6)), 0.55 + 0.1 * (k % 2), r)
    for a in (0.8, 2.4, 3.9, 5.3):
        leaf(p, (0, 0, 0.05), (math.cos(a), math.sin(a), 0.45), (0, 0, 1), 0.95, 0.32, r, 0.9)
    return p


def fl_blossom(name, seed, spread, count, elong):
    """a branch-tip cluster: twigs fanning from one point with blossoms and buds at their ends"""
    p, r = Piece(name), random.Random(seed)
    for k in range(count):
        d = Vector((r.gauss(0, 1) * elong, r.gauss(0, 1), abs(r.gauss(0, 0.7)) + 0.2)).normalized()
        q = Vector((d.x * spread * elong, d.y * spread, d.z * spread * 0.6)) * r.uniform(0.45, 1.0)
        up = (d + Vector((0, 0, 0.8))).normalized()
        if k % 3 == 2:
            p.tube("Green", [(0, 0, 0), q * 0.6 + Vector((0, 0, 0.15)), q], [0.07, 0.05, 0.03], 3, cap=False)
        if k % 5 == 4:
            bud(p, q, up, 0.5, r, "Tip")
        else:
            blossom(p, q, up, r.uniform(0.95, 1.3), r)
    return p


def fl_raceme(name, seed, length, count):
    """a hanging raceme: a drooping stalk with small cupped bells, big and deep-coloured at the top,
    small and pale towards the tip, ending in a glowing bud"""
    p, r = Piece(name), random.Random(seed)
    sway = Vector((r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25), 0))
    pts = [Vector((0, 0, 0)) + sway * (i / 5) ** 2 * length * 0.25 - Vector((0, 0, length * i / 5)) for i in range(6)]
    p.tube("Green", pts, [0.08, 0.07, 0.06, 0.05, 0.04, 0.03], 3)
    for k in range(count):
        t = 0.08 + 0.88 * k / (count - 1)
        i = min(4, int(t * 5))
        q = pts[i].lerp(pts[i + 1], t * 5 - i)
        s = 0.95 - 0.55 * t
        a = k * 2.4 + r.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        c = q + out * (0.32 * s) - Vector((0, 0, 0.05))
        mat = "Petal" if t < 0.55 else "Tip"
        down = (out * 0.6 - Vector((0, 0, 1))).normalized()
        for d in ring_dirs(3, -1.0, a):
            dd = (d + down * 0.6).normalized()
            p.petal(mat, mat, c, dd, -down, 0.5 * s, 0.26 * s, cup=0.6, curl=0.55, rows=2, shape="round")
    p.gem("Glow", pts[-1] - Vector((0, 0, 0.12)), 0.13, 0.2)
    return p


def fl_fruit(seed=8):
    """three golden fruits hanging from a short woody stalk with two leaves"""
    p, r = Piece("FlFruit"), random.Random(seed)
    p.tube("Green", [(0, 0, 0), (0.05, 0, -0.5), (0, 0.05, -0.8)], [0.08, 0.07, 0.06], 4)
    for k, (a, drop, s) in enumerate(((0.3, 1.5, 0.48), (2.4, 1.75, 0.42), (4.3, 1.35, 0.38))):
        out = Vector((math.cos(a), math.sin(a), 0))
        c = out * 0.4 - Vector((0, 0, drop))
        p.tube("Green", [(0, 0.05, -0.8), c + Vector((0, 0, s * 1.05))], [0.04, 0.03], 3, cap=False)
        p.ball("Fruit", c, s, 8, 6, (1, 1, 1.18))
        p.gem("Glow", c - Vector((0, 0, s * 1.15)), 0.07, 0.07)
    for a in (1.3, 3.6):
        leaf(p, (0, 0, -0.35), (math.cos(a), math.sin(a), -0.15), (0, 0, 1), 1.0, 0.34, r, 0.6)
    return p


def fl_pod(seed=9):
    """glowing seed pods: lantern-like shells of four ribbed petals round a lit core"""
    p, r = Piece("FlPod"), random.Random(seed)
    p.tube("Green", [(0, 0, 0), (0.1, 0, -0.4), (0, 0, -0.7)], [0.07, 0.06, 0.05], 4)
    for k, (a, drop, s) in enumerate(((0.0, 1.7, 1.0), (2.1, 1.25, 0.75), (4.2, 1.45, 0.8))):
        out = Vector((math.cos(a), math.sin(a), 0))
        top = out * 0.35 * s - Vector((0, 0, drop - 0.65 * s))
        p.tube("Green", [(0, 0, -0.7), top + Vector((0, 0, 0.1))], [0.035, 0.03], 3, cap=False)
        p.ball("Glow", top - Vector((0, 0, 0.55 * s)), 0.28 * s, 6, 4, (1, 1, 1.5))
        for d in ring_dirs(4, -1.25, a):
            dd = d.normalized()
            p.petal("Fruit", "Fruit", top, dd, Vector((-d.x, -d.y, 0)), 1.2 * s, 0.3 * s, cup=0.55, curl=-0.9, rows=3, shape="round")
        p.gem("Green", top + Vector((0, 0, 0.05)), 0.12 * s, 0.1 * s)
    return p


def fl_clump(name, seed, kind):
    """a ground clump: a rosette of leaves and a few flowers on short stems"""
    p, r = Piece(name), random.Random(seed)
    for k in range(7):
        a = k * TAU / 7 + r.uniform(-0.2, 0.2)
        leaf(p, (0, 0, 0.04), (math.cos(a), math.sin(a), r.uniform(0.25, 0.6)), (0, 0, 1), r.uniform(0.9, 1.3), 0.34, r, 0.9)
    heads = 4 if kind == "cup" else 3
    for k in range(heads):
        a = k * TAU / heads + r.uniform(0, 0.6)
        rad = r.uniform(0.15, 0.5)
        h = r.uniform(0.8, 1.35)
        base = Vector((math.cos(a) * rad * 0.3, math.sin(a) * rad * 0.3, 0))
        tip = Vector((math.cos(a) * rad, math.sin(a) * rad, h))
        if kind == "cup":
            p.tube("Green", [base, tip], [0.05, 0.035], 3, cap=False)
            blossom(p, tip, (math.cos(a) * 0.4, math.sin(a) * 0.4, 1), 1.25, r)
        else:
            arc = tip + Vector((math.cos(a) * 0.45, math.sin(a) * 0.45, 0.25))
            p.tube("Green", [base, tip, arc], [0.05, 0.04, 0.03], 3, cap=False)
            for j in range(3):
                q = Vector(tip).lerp(arc, 0.3 + 0.35 * j) - Vector((0, 0, 0.18))
                down = Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, -1)).normalized()
                for d in ring_dirs(4, -0.9, j):
                    p.petal("Petal", "Petal", q, (d + down).normalized(), -down, 0.38, 0.2, cup=0.7, curl=0.6, rows=2, shape="round")
                p.gem("Glow", q - Vector((0, 0, 0.26)), 0.06, 0.08)
    return p


def fl_row(seed=12):
    """a window-box planting: a row of cup flowers and buds over trailing leaves, 3.6 studs long on x"""
    p, r = Piece("FlRow"), random.Random(seed)
    for k in range(9):
        x = -1.7 + k * 0.42 + r.uniform(-0.08, 0.08)
        a = r.choice((-1, 1)) * math.pi / 2 + r.uniform(-0.5, 0.5)
        leaf(p, (x, 0, 0.05), (math.cos(a) * 0.4, math.sin(a), r.uniform(-0.4, 0.4)), (0, 0, 1), r.uniform(0.6, 0.9), 0.24, r, 1.2)
    for k in range(5):
        x = -1.5 + k * 0.75 + r.uniform(-0.12, 0.12)
        h = r.uniform(0.45, 0.85)
        tip = Vector((x + r.uniform(-0.1, 0.1), r.uniform(-0.15, 0.15), h))
        p.tube("Green", [(x, 0, 0), tip], [0.04, 0.03], 3, cap=False)
        if k % 2:
            bud(p, tip, (0, -0.3, 1), 0.45, r, "Tip", False)
        else:
            blossom(p, tip, (0, -0.35, 1), 1.0, r)
    return p


def fl_pads(seed=13):
    """a water lily on its pad, with two more pads beside it; the surface is z 0"""
    p, r = Piece("FlPads"), random.Random(seed)
    for c, rad in (((0, 0), 1.1), ((1.6, 0.7), 0.85), ((-1.3, 1.1), 0.7)):
        verts = [Vector((c[0], c[1], 0.04))]
        n = 10
        for k in range(n + 1):
            a = 0.35 + k / n * (TAU - 0.7)
            rr = rad * (0.92 + 0.08 * math.sin(k * 1.7))
            verts.append(Vector((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr, 0.0 + 0.04 * (k % 2))))
        p.add("Green", verts, [[0, k, k + 1] for k in range(1, n + 1)])
    for i, (n, tilt, L, W, curl) in enumerate(((7, 0.25, 0.95, 0.3, 0.2), (6, 0.85, 0.75, 0.28, -0.1))):
        for d in ring_dirs(n, tilt, i * 0.45):
            p.petal("Petal" if i else "Tip", "Tip", Vector((0, 0, 0.08)) + d * 0.08, d, (0, 0, 1), L, W, cup=0.45, curl=curl, rows=2, split=0.5)
    p.ball("Glow", (0, 0, 0.32), 0.17, 6, 4)
    for k in range(5):
        a = k * TAU / 5
        p.gem("Glow2", (math.cos(a) * 0.2, math.sin(a) * 0.2, 0.55), 0.05, 0.08)
    return p


def fl_shrub(seed=14):
    """a hardy shrub of thick dark leaves on twisted stems, with glowing ember berries"""
    p, r = Piece("FlShrub"), random.Random(seed)
    for k in range(5):
        a = k * TAU / 5 + r.uniform(-0.3, 0.3)
        out = Vector((math.cos(a), math.sin(a), 0))
        tip = out * r.uniform(0.9, 1.4) + Vector((0, 0, r.uniform(1.3, 2.0)))
        pts = curve((0, 0, 0), tip, (0, 0, 0.2), 3)
        p.tube("Green", pts, [0.1, 0.08, 0.06, 0.04], 4)
        for j in range(4):
            q = Vector(pts[1 + j % 3]).lerp(tip, 0.3 * j)
            b = a + r.uniform(-1.3, 1.3)
            leaf(p, q, (math.cos(b), math.sin(b), r.uniform(0.1, 0.7)), (0, 0, 1), r.uniform(0.75, 1.05), 0.36, r, 0.5)
        for j in range(3):
            p.ball("Glow", tip + Vector((r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25), r.uniform(-0.3, 0.1))), 0.13, 5, 4)
    return p


def build():
    return [fl_lily(), fl_glow(), fl_head(), fl_rose(), fl_buds(),
            fl_blossom("FlBlossomA", 6, 1.2, 12, 1.0), fl_blossom("FlBlossomB", 7, 1.0, 9, 1.9),
            fl_raceme("FlRacemeS", 10, 3.2, 12), fl_raceme("FlRacemeL", 11, 6.2, 20),
            fl_fruit(), fl_pod(), fl_clump("FlClumpA", 15, "cup"), fl_clump("FlClumpB", 16, "bell"),
            fl_row(), fl_pads(), fl_shrub()]


def materials(pal):
    out = {}
    for k, rgb in pal.items():
        m = bpy.data.materials.new(k)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        col = [(c / 255) ** 2.2 for c in rgb] + [1]
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = 0.55
        if k in GLOWS:
            b.inputs["Emission Color"].default_value = col
            b.inputs["Emission Strength"].default_value = 3.0
        m.use_backface_culling = False
        out[k] = m
    return out


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
PIECES = build()
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
first = sys.argv and "--render" in ARGS and ARGS[ARGS.index("--render") + 1].split(",")[0] or "elder"
MATS = materials(PALETTES[first])
PARTS = {}
for pc in PIECES:
    PARTS[pc.name] = pc.objects(kit, MATS)
total = 0
for n, parts in PARTS.items():
    t = sum(x[4] for x in parts)
    total += t
    print("  ", n, t, "tris", len(parts), "meshes", [x[0] for x in parts])
print("TOTAL TRIS", total)

if "--render" in ARGS:
    out = os.path.join(HERE, "out", "flora")
    os.makedirs(out, exist_ok=True)
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    scene.view_settings.view_transform = "AgX"
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.03, 0.06, 0.05, 1)
    bg.inputs["Strength"].default_value = 0.6
    scene.world = world
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (0.8, 0.2, 0.7)
    scene.collection.objects.link(sun)
    rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "SUN"))
    rim.data.energy = 1.5
    rim.data.color = (0.7, 0.85, 1.0)
    rim.rotation_euler = (1.2, 0, 3.6)
    scene.collection.objects.link(rim)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 50
    scene.render.resolution_x, scene.render.resolution_y = 520, 620
    ground = bpy.data.objects.new("ground", bpy.data.meshes.new("ground"))
    gb = bmesh.new()
    bmesh.ops.create_grid(gb, x_segments=1, y_segments=1, size=12)
    gb.to_mesh(ground.data)
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.05, 0.07, 0.04, 1)
    ground.data.materials.append(gm)
    scene.collection.objects.link(ground)
    only = ARGS[ARGS.index("--only") + 1].split(",") if "--only" in ARGS else list(PARTS)
    for pal in ARGS[ARGS.index("--render") + 1].split(","):
        for k, rgb in PALETTES[pal].items():
            b = next(nn for nn in MATS[k].node_tree.nodes if nn.type == "BSDF_PRINCIPLED")
            col = [(c / 255) ** 2.2 for c in rgb] + [1]
            b.inputs["Base Color"].default_value = col
            if k in GLOWS:
                b.inputs["Emission Color"].default_value = col
        for n in only:
            for nn, parts in PARTS.items():
                for mat, ob, *_ in parts:
                    ob.hide_render = nn != n
            parts = PARTS[n]
            lo = Vector(tuple(min(c[i] - s[i] / 2 for _, _, c, s, _ in parts) for i in range(3)))
            hi = Vector(tuple(max(c[i] + s[i] / 2 for _, _, c, s, _ in parts) for i in range(3)))
            mid = (lo + hi) / 2
            ground.location = (0, 0, lo.z if lo.z > -0.5 else -100)
            size = max((hi - lo).x, (hi - lo).y, (hi - lo).z)
            pos = mid + Vector((0.55, -1.0, 0.55)).normalized() * size * 2.3
            cam.location = pos
            cam.rotation_euler = (mid - pos).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(out, f"{pal}_{n}.png")
            bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    for parts in PARTS.values():
        for mat, ob, *_ in parts:
            ob.location = (0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(kit.objects))
    bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "out", "FloraKit.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)

    out = ["-- generated by art/flora_kit.py: per piece, { material, centre x y z, size x y z } in studs", "return {"]
    for n, parts in PARTS.items():
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))}, {fmt((s.x, s.z, s.y))} }}' for m, o, c, s, t in parts)
        out.append(f"\t{n} = {{ {ms} }},")
    out.append("}")
    open(os.path.join(HERE, "..", "src", "server", "Map", "FloraKitData.luau"), "w").write("\n".join(out) + "\n")
    print("EXPORTED")
