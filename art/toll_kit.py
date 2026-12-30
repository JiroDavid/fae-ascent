"""python3 art/toll_kit.py [--sheet] [--camps] [--export] [--out NAME]
The road band's camp kit: builds the pieces, renders them, writes art/out/toll/TollKit.fbx and src/shared/Data/TollKit.luau
(piece centres, what blocks and where each camp puts what). Maps come from art/toll_tex.py."""
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

try:
    import bpy
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "mobs"))
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:])
    sys.exit()

from mathutils import Matrix, Vector


ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "toll")
REVIEW = os.path.join(HERE, "out", "review", "toll")
DATA = os.path.join(ROOT, "src", "shared", "Data", "TollKit.luau")
TAU = math.tau
TILE = 8.0
# the atlas's strips from its top, as art/toll_tex.py paints them
STRIPS = (("timber", 0.24), ("canvas", 0.22), ("wine", 0.14), ("iron", 0.10), ("rope", 0.08), ("gold", 0.06),
          ("paper", 0.06), ("leather", 0.10))

V = {}
_top = 0.0
for _name, _share in STRIPS:
    V[_name] = (1 - _top - _share + 0.004, 1 - _top - 0.004)
    _top += _share


def tone(h, k=1.0):
    return tuple(min(1.0, int(h[i:i + 2], 16) / 255 * k) for i in (0, 2, 4))


class Piece:
    def __init__(self, name):
        self.name, self.v, self.t, self.f, self.uv = name, [], [], [], []

    def face(self, pts, strip, tint=(1, 1, 1), along=None, u0=0.0):
        pts = [Vector(p) for p in pts]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n.length < 1e-9:
            n = (pts[2] - pts[0]).cross(pts[-1] - pts[0])
        n.normalize()
        if along is None:
            along = max((pts[(i + 1) % len(pts)] - pts[i] for i in range(len(pts))), key=lambda e: e.length)
        along = Vector(along)
        along -= n * along.dot(n)
        along = along.normalized() if along.length > 1e-6 else n.orthogonal().normalized()
        across = n.cross(along)
        lo = min(p.dot(across) for p in pts)
        span = max(p.dot(across) for p in pts) - lo
        v0, v1 = V[strip]
        # a strip shows about its own share of the tile; a wider face squeezes it
        room = max(span, (v1 - v0) * TILE)
        start = len(self.v)
        self.v += pts
        self.t += [tint] * len(pts)
        self.f.append(list(range(start, start + len(pts))))
        self.uv.append([(u0 + p.dot(along) / TILE, v0 + (p.dot(across) - lo) / room * (v1 - v0)) for p in pts])

    def out(self, pts, strip, tint, inside, **kw):
        pts = [Vector(p) for p in pts]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if n.dot(sum(pts, Vector()) / len(pts) - Vector(inside)) < 0:
            pts.reverse()
        self.face(pts, strip, tint, **kw)

    def both(self, pts, strip, tint=(1, 1, 1), gap=0.05, back=0.82, **kw):
        """cloth: the engine shows one side of a triangle, so it gets two"""
        pts = [Vector(p) for p in pts]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        self.face(pts, strip, tint, **kw)
        self.face([p - n * gap for p in reversed(pts)], strip, tuple(k * back for k in tint), **kw)

    def box(self, c, size, strip, tint=(1, 1, 1), rot=None, bevel=0.12):
        c = Vector(c)
        rot = rot or Matrix.Identity(3)
        h = [s / 2 for s in size]
        b = min(bevel, min(h) * 0.6)

        def q(x, y, z):
            return c + rot @ Vector((x, y, z))

        long_axis = max(range(3), key=lambda i: size[i])
        grain = rot @ Vector([1 if i == long_axis else 0 for i in range(3)])
        for axis in range(3):
            a1, a2 = (axis + 1) % 3, (axis + 2) % 3
            for s in (-1, 1):
                pts = []
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = [0.0, 0.0, 0.0]
                    p[axis], p[a1], p[a2] = s * h[axis], i * (h[a1] - b), j * (h[a2] - b)
                    pts.append(q(*p))
                shade = 0.72 if (axis == 2 and s < 0) else 1.0
                self.out(pts, strip, tuple(k * shade for k in tint), c, along=grain)
        if b <= 0:
            return
        for axis in range(3):
            a1, a2 = (axis + 1) % 3, (axis + 2) % 3
            for i in (-1, 1):
                for j in (-1, 1):
                    pts = []
                    for s, face in ((-1, a1), (1, a1), (1, a2), (-1, a2)):
                        p = [0.0, 0.0, 0.0]
                        p[axis] = s * (h[axis] - b)
                        p[a1] = i * (h[a1] if face == a1 else h[a1] - b)
                        p[a2] = j * (h[a2] if face == a2 else h[a2] - b)
                        pts.append(q(*p))
                    self.out(pts, strip, tuple(k * 1.08 for k in tint), c, along=grain)

    def rod(self, a, b, r0, strip, r1=None, sides=6, tint=(1, 1, 1), caps=(True, True), twist=0.0):
        a, b = Vector(a), Vector(b)
        r1 = r0 if r1 is None else r1
        d = (b - a).normalized()
        x = d.orthogonal().normalized()
        y = d.cross(x)
        ring = lambda p, r: [p + (x * math.cos(TAU * k / sides + twist) + y * math.sin(TAU * k / sides + twist)) * r for k in range(sides)]
        low, high = ring(a, r0), ring(b, r1)
        mid = (a + b) / 2
        for k in range(sides):
            j = (k + 1) % sides
            if r1 < 1e-3:
                self.out([low[k], low[j], b], strip, tint, mid, along=d)
            else:
                self.out([low[k], low[j], high[j], high[k]], strip, tint, mid, along=d)
        if caps[0]:
            self.out(low, strip, tuple(k * 0.8 for k in tint), mid)
        if caps[1] and r1 > 1e-3:
            self.out(high, strip, tint, mid)

    def line(self, pts, r, strip="rope", tint=(1, 1, 1), sides=3):
        for a, b in zip(pts, pts[1:]):
            self.rod(a, b, r, strip, sides=sides, tint=tint, caps=(False, False))

    def lathe(self, at, profile, sides, strip, tint=(1, 1, 1), top=True, twist=0.0):
        at = Vector(at)
        rows = [[at + Vector((math.cos(TAU * k / sides + twist) * r, math.sin(TAU * k / sides + twist) * r, z)) for k in range(sides)]
                for r, z in profile]
        for i in range(len(rows) - 1):
            mid = at + Vector((0, 0, (profile[i][1] + profile[i + 1][1]) / 2))
            for k in range(sides):
                j = (k + 1) % sides
                self.out([rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]], strip, tint, mid, along=(0, 0, 1))
        if top:
            self.out(rows[-1], strip, tint, at)

    def hoop(self, at, radius, r, strip, sides=10, tint=(1, 1, 1), z=None):
        at = Vector(at)
        pts = [at + Vector((math.cos(TAU * k / sides) * radius, math.sin(TAU * k / sides) * radius, 0)) for k in range(sides + 1)]
        self.line(pts, r, strip, tint)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)


WHITE = (1, 1, 1)
DARK = (0.72, 0.68, 0.64)
PALE = (1.2, 1.17, 1.1)


def rz(a):
    return Matrix.Rotation(a, 3, "Z")


def ry(a):
    return Matrix.Rotation(a, 3, "Y")


def rx(a):
    return Matrix.Rotation(a, 3, "X")


def tent():
    p = Piece("Tent")
    w, d, h = 4.0, 4.4, 5.8
    ys = [-d, -d / 3, d / 3, d]
    for s in (-1, 1):
        # the slope sags between the ridge, the poles and the pegs
        def at(i, j):
            t = j / 3
            sag = math.sin(math.pi * t) * 0.35 + (0.18 if i in (1, 2) else 0)
            return Vector((s * (w * t - sag * 0.75), ys[i], h * (1 - t) - sag * 0.55 + (0.12 if t == 1 else 0)))
        for i in range(3):
            for j in range(3):
                face = [at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)]
                if s < 0:
                    face.reverse()
                p.both(face, "canvas", (1, 1, 1) if j < 2 else (0.82, 0.78, 0.7))
        # the front flaps tied back
        p.both([(0, -d, h), (s * w * 0.95, -d, 0.15), (s * 2.3, -d - 0.5, 1.5)], "canvas", (0.93, 0.9, 0.84))
        p.line([(s * 2.3, -d - 0.5, 1.5), (s * w * 0.78, -d - 0.05, 1.3)], 0.06)
        for y in (-d, d):
            peg = Vector((s * (w + 1.7), y * 1.25, 0))
            p.line([(0, y, h), peg + Vector((0, 0, 0.35))], 0.045)
            p.rod(peg + Vector((s * 0.15, 0, -0.1)), peg + Vector((-s * 0.1, 0, 0.6)), 0.1, "timber", sides=4)
    p.both([(-w, d, 0.1), (0, d, h - 0.05), (w, d, 0.1)], "canvas", (0.85, 0.82, 0.76))
    p.both([(w, d, 0.1), (0, d, h - 0.05), (-w, d, 0.1)], "canvas", (0.85, 0.82, 0.76), gap=-0.02)
    p.rod((0, -d - 0.45, h + 0.02), (0, d + 0.45, h + 0.02), 0.17, "timber")
    for y in (-d + 0.1, d - 0.1):
        p.rod((0, y, 0), (0, y, h), 0.17, "timber")
    # a patch, and the band's red along the ridge
    for s in (-1, 1):
        p.face([(s * 0.05, -d, h + 0.04), (s * 0.55, -d, h - 0.72), (s * 0.55, d, h - 0.72), (s * 0.05, d, h + 0.04)][::-s], "wine")
    return p


def bedroll():
    p = Piece("Bedroll")
    p.box((0, 0, 0.1), (2.3, 5.4, 0.2), "leather", WHITE)
    p.box((0.05, -0.7, 0.33), (2.15, 3.5, 0.3), "wine", (0.95, 0.95, 0.95), rot=rz(0.04), bevel=0.14)
    p.box((0.05, 1.0, 0.45), (2.2, 0.5, 0.22), "canvas", PALE, rot=rz(0.04), bevel=0.1)
    p.rod((-0.9, 2.15, 0.55), (0.9, 2.15, 0.55), 0.45, "canvas", sides=7)
    for x in (-0.55, 0.55):
        p.hoop_x = None
        ring = [Vector((x, 2.15 + math.cos(TAU * k / 7) * 0.47, 0.55 + math.sin(TAU * k / 7) * 0.47)) for k in range(8)]
        p.line(ring, 0.05, "leather")
    return p


def pot():
    p = Piece("Tripod")
    apex = Vector((0, 0, 5.6))
    for k in range(3):
        a = TAU * k / 3 + 0.5
        foot = Vector((math.cos(a) * 2.3, math.sin(a) * 2.3, 0))
        p.rod(foot, apex + (apex - foot).normalized() * 0.6, 0.13, "iron", sides=5)
    p.hoop(apex - Vector((0, 0, 0.15)), 0.28, 0.07, "rope", sides=6)
    p.line([apex, (0, 0, 3.55)], 0.06, "iron")
    p.line([(-0.95, 0, 2.75), (-0.5, 0, 3.3), (0, 0, 3.55), (0.5, 0, 3.3), (0.95, 0, 2.75)], 0.06, "iron")
    p.lathe((0, 0, 1.55), [(0.5, 0), (0.95, 0.3), (1.1, 0.7), (0.95, 1.2), (1.05, 1.32)], 10, "iron", top=False)
    p.lathe((0, 0, 1.55), [(0.95, 1.14), (0.02, 1.15)], 10, "leather", PALE, top=False)
    p.rod((0.2, -0.1, 2.6), (1.35, -0.5, 3.45), 0.07, "timber", sides=4)
    return p


def rack():
    p = Piece("Rack")
    for x in (-3.0, 3.0):
        for y in (-0.75, 0.75):
            p.rod((x, y, 0), (x, y * 0.12, 4.0), 0.16, "timber")
        p.rod((x, -0.55, 1.2), (x, 0.55, 1.2), 0.11, "timber", sides=5)
    for z in (1.25, 3.7):
        p.rod((-3.5, 0, z), (3.5, 0, z), 0.15, "timber")
    r = random.Random(3)
    for i, x in enumerate((-2.4, -1.5, -0.7)):
        lean = r.uniform(-0.15, 0.15)
        foot, head = Vector((x - lean, -0.75, 0)), Vector((x + lean, 0.12, 5.6))
        p.rod(foot, head, 0.085, "timber", sides=5, tint=PALE)
        d = (head - foot).normalized()
        p.rod(head, head + d * 0.35, 0.16, "iron", r1=0.2, sides=4)
        p.rod(head + d * 0.35, head + d * 1.3, 0.2, "iron", r1=0.0, sides=4, tint=PALE)
    for x in (0.35, 1.2):
        p.box((x, -0.3, 2.2), (0.34, 0.1, 2.6), "iron", PALE, bevel=0.03)
        p.rod((x, -0.3, 0.9), (x, -0.3, 0.55), 0.17, "iron", r1=0.0, sides=4, tint=PALE)
        p.box((x, -0.3, 3.55), (1.0, 0.24, 0.18), "gold", bevel=0.04)
        p.rod((x, -0.3, 3.6), (x, -0.3, 4.4), 0.12, "leather")
        p.lathe((x, -0.3, 4.4), [(0.13, 0), (0.2, 0.14), (0.08, 0.3)], 6, "gold")
    # a round shield against the end
    c = Vector((2.45, -0.8, 1.35))
    tilt = rx(math.radians(102))
    ring = lambda r, z: [c + tilt @ Vector((math.cos(TAU * k / 10) * r, math.sin(TAU * k / 10) * r, z)) for k in range(10)]
    face, rim, boss = ring(1.3, 0.2), ring(1.3, 0), ring(0.38, 0.28)
    for k in range(10):
        j = (k + 1) % 10
        p.out([face[k], face[j], boss[j], boss[k]], "wine", WHITE, c - tilt @ Vector((0, 0, 1)))
        p.out([rim[k], rim[j], face[j], face[k]], "iron", WHITE, c)
    p.out(boss, "iron", PALE, c)
    p.out(rim, "timber", DARK, c + tilt @ Vector((0, 0, 1)))
    return p


def coin(p, at, stack, r):
    for i in range(stack):
        z = at[2] + i * 0.085
        p.lathe((at[0] + r.uniform(-0.03, 0.03), at[1] + r.uniform(-0.03, 0.03), z), [(0.17, 0), (0.17, 0.07)], 6, "gold", PALE,
                top=i == stack - 1, twist=r.uniform(0, 1))


def table():
    p = Piece("Table")
    r = random.Random(11)
    for i in range(4):
        p.box((0, -1.05 + i * 0.7, 2.75), (5.6 + r.uniform(-0.15, 0.15), 0.66, 0.24), "timber", rot=rz(r.uniform(-0.01, 0.01)), bevel=0.05)
    for x in (-2.2, 2.2):
        for y in (-1.1, 1.1):
            p.rod((x, y, 0), (x * 0.9, -y * 0.55, 2.62), 0.17, "timber", sides=5, tint=DARK)
    p.rod((-2.1, 0, 1.15), (2.1, 0, 1.15), 0.13, "timber", sides=5, tint=DARK)
    # the cloth the takings are counted on
    p.face([(-0.2, -1.2, 2.885), (2.3, -1.2, 2.885), (2.3, 1.2, 2.885), (-0.2, 1.2, 2.885)], "wine")
    p.both([(-0.2, -1.42, 2.84), (2.3, -1.42, 2.84), (2.3, -1.45, 2.05), (-0.2, -1.45, 2.05)][::-1], "wine")
    for x, y, n in ((0.35, -0.55, 6), (0.75, -0.7, 4), (1.1, -0.45, 7), (0.6, -0.2, 3), (1.5, -0.65, 5)):
        coin(p, (x, y, 2.9), n, r)
    for _ in range(14):
        coin(p, (r.uniform(0.2, 2.0), r.uniform(-1.0, 0.45), 2.89), 1, r)
    # the ledger, open
    p.box((-1.45, -0.2, 2.93), (2.1, 1.5, 0.12), "leather", rot=rz(0.12), bevel=0.03)
    for s in (-1, 1):
        base = Vector((-1.45, -0.2, 3.0))
        m = rz(0.12)
        pts = [base + m @ Vector(v) for v in ((0, -0.66, 0.02), (s * 0.95, -0.66, 0.06), (s * 0.95, 0.66, 0.06), (0, 0.66, 0.02))]
        mid = [base + m @ Vector((s * 0.4, -0.66, 0.2)), base + m @ Vector((s * 0.4, 0.66, 0.2))]
        for quad in ([pts[0], mid[0], mid[1], pts[3]], [mid[0], pts[1], pts[2], mid[1]]):
            p.out(quad, "paper", PALE, base - Vector((0, 0, 3)), along=m @ Vector((1, 0, 0)))
    p.lathe((-0.45, 0.75, 2.87), [(0.22, 0), (0.25, 0.25), (0.11, 0.36)], 7, "iron")
    p.rod((-0.45, 0.75, 3.2), (-0.05, 0.95, 4.0), 0.03, "paper", r1=0.1, sides=3, tint=PALE)
    p.lathe((1.7, 0.6, 2.88), [(0.28, 0), (0.5, 0.28), (0.3, 0.68), (0.14, 0.82), (0.24, 1.0)], 8, "leather")
    # the strongbox under the table, banded
    p.box((1.2, 0.1, 0.7), (1.9, 1.3, 1.3), "timber", DARK, rot=rz(0.15), bevel=0.14)
    for x in (-0.6, 0.6):
        p.box(Vector((1.2, 0.1, 0.72)) + rz(0.15) @ Vector((x, 0, 0)), (0.18, 1.38, 1.38), "iron", rot=rz(0.15), bevel=0.05)
    p.box(Vector((1.2, 0.1, 1.0)) + rz(0.15) @ Vector((0, -0.7, 0)), (0.3, 0.08, 0.36), "gold", rot=rz(0.15), bevel=0.02)
    # a stool behind
    p.lathe((-1.3, 2.2, 1.5), [(0.75, 0), (0.75, 0.25)], 8, "timber")
    for k in range(3):
        a = TAU * k / 3
        p.rod((-1.3 + math.cos(a) * 0.65, 2.2 + math.sin(a) * 0.65, 0), (-1.3 + math.cos(a) * 0.3, 2.2 + math.sin(a) * 0.3, 1.55), 0.12,
              "timber", sides=4, tint=DARK)
    return p


def crate():
    p = Piece("Crate")
    p.box((0, 0, 1.3), (2.7, 2.7, 2.4), "timber", WHITE, bevel=0.05)
    for x in (-1.36, 1.36):
        for y in (-1.36, 1.36):
            p.box((x, y, 1.3), (0.34, 0.34, 2.6), "timber", DARK, bevel=0.07)
    for z in (0.2, 2.42):
        for s in (-1.4, 1.4):
            p.box((0, s, z), (2.6, 0.18, 0.34), "timber", DARK, bevel=0.05)
            p.box((s, 0, z), (0.18, 2.6, 0.34), "timber", DARK, bevel=0.05)
    for s in (-1, 1):
        p.box((0, s * 1.38, 1.3), (3.0, 0.1, 0.26), "timber", DARK, rot=ry(s * math.radians(40)), bevel=0.03)
    # the lid and the rope that holds it
    p.box((0.04, 0, 2.72), (3.05, 3.05, 0.22), "timber", PALE, rot=rz(0.05), bevel=0.06)
    for x in (-0.65, 0.65):
        p.line([(x, -1.52, 0.02), (x, -1.56, 2.72), (x, -1.45, 2.88), (x, 1.45, 2.88), (x, 1.56, 2.72), (x, 1.52, 0.02)], 0.08)
    p.rod((0.65, -0.1, 2.9), (0.65, 0.15, 2.98), 0.16, "rope", sides=5)
    return p


def barrel():
    p = Piece("Barrel")
    prof = [(1.0, 0), (1.22, 0.55), (1.33, 1.5), (1.22, 2.45), (1.02, 3.0)]
    p.lathe((0, 0, 0), prof, 12, "timber", top=False)
    for z, r in ((0.28, 1.14), (0.85, 1.29), (2.2, 1.29), (2.75, 1.14)):
        p.lathe((0, 0, z), [(r + 0.02, -0.11), (r + 0.02, 0.11)], 12, "iron", top=False)
    p.lathe((0, 0, 2.82), [(0.98, 0), (0.02, 0.02)], 12, "timber", DARK, top=False)
    for i, r in enumerate((0.72, 0.56)):
        p.hoop((0.1, 0, 2.95 + i * 0.13), r, 0.1, "rope", sides=10)
    p.line([(0.8, 0.1, 3.05), (1.15, 0.3, 3.0), (1.42, 0.35, 2.1)], 0.09)
    return p


def banner():
    p = Piece("Banner")
    p.rod((0, 0, 0), (0, 0, 12.4), 0.24, "timber", r1=0.18, sides=7)
    p.rod((-2.4, -0.25, 11.6), (2.4, -0.25, 11.6), 0.14, "timber", sides=5)
    p.lathe((0, 0, 12.4), [(0.2, 0), (0.36, 0.3), (0.02, 0.95)], 6, "gold", top=False)
    for a in range(3):
        x = TAU * a / 3
        p.rod((math.cos(x) * 1.4, math.sin(x) * 1.4, 0), (0, 0, 1.6), 0.13, "timber", sides=4, tint=DARK)

    def cloth(u, v, lift=0.0):
        # u across -1..1, v down 0..1
        return Vector((u * 2.05, -0.5 - math.sin(v * 3.6 + u * 2.2) * 0.22 * v - lift, 11.45 - v * 5.6 - (abs(u) * 0.9 if v == 1 else 0)))

    for i in range(4):
        for j in range(5):
            u0, u1, v0, v1 = -1 + i / 2, -0.5 + i / 2, j / 5, (j + 1) / 5
            p.both([cloth(u0, v0), cloth(u0, v1), cloth(u1, v1), cloth(u1, v0)], "wine", gap=0.04)
    # the band's mark: a white cross
    for s in (-1, 1):
        for k in range(5):
            t0, t1 = k / 5, (k + 1) / 5

            def bar(t, side, lift):
                u = s * (-0.62 + 1.24 * t)
                v = 0.16 + 0.56 * t
                return cloth(u + side * 0.13, v, lift)

            p.face([bar(t0, -1, 0.07 + 0.012 * s), bar(t1, -1, 0.07 + 0.012 * s), bar(t1, 1, 0.07 + 0.012 * s), bar(t0, 1, 0.07 + 0.012 * s)],
                   "paper", PALE)
    for x in (-1.9, 1.9):
        p.line([(x, -0.25, 11.6), cloth(x / 2.05, 0)], 0.07)
    return p


def post():
    p = Piece("Post")
    p.rod((0, 0, 0), (0.12, 0.05, 6.4), 0.62, "timber", r1=0.5, sides=9)
    for z in (1.1, 5.6):
        p.lathe((0.08, 0.03, z), [(0.66, -0.16), (0.64, 0.16)], 9, "iron", top=False)
    for i in range(5):
        p.hoop((0.06, 0.02, 3.0 + i * 0.2), 0.66, 0.1, "rope", sides=9)
    p.rod((-1.5, 0.02, 5.6), (1.7, 0.05, 5.6), 0.16, "timber", sides=5, tint=DARK)
    for x in (-1.3, 1.45):
        chain = [(x, -0.02, 5.5), (x * 1.05, -0.1, 4.8), (x * 0.98, -0.12, 4.1), (x * 1.04, -0.1, 3.5)]
        p.line(chain, 0.08, "iron")
        cuff = [Vector((x * 1.04 + math.cos(TAU * k / 7) * 0.28, -0.1, 3.2 + math.sin(TAU * k / 7) * 0.32)) for k in range(8)]
        p.line(cuff, 0.09, "iron")
    # cut rope on the ground, a bowl just out of reach
    p.line([(0.6, -0.4, 3.0), (0.9, -0.9, 0.9), (1.4, -1.3, 0.1), (2.2, -1.1, 0.1), (2.3, -0.3, 0.1), (1.7, 0.1, 0.1)], 0.09)
    p.lathe((-2.0, -1.8, 0), [(0.3, 0), (0.55, 0.35)], 8, "timber", DARK, top=False)
    p.lathe((-2.0, -1.8, 0.2), [(0.45, 0), (0.02, 0.01)], 8, "iron", DARK, top=False)
    return p


RED_TINT = (0.62, 0.3, 0.3)


def tollbar():
    """the pivot at x 0, the pole raised toward +x: it shuts its own side of the road and leaves the far side open"""
    p = Piece("TollBar")
    for y in (-0.55, 0.55):
        p.box((0, y, 2.2), (0.75, 0.45, 4.4), "timber", DARK, bevel=0.1)
    p.box((0, 0, 0.3), (2.6, 2.4, 0.6), "timber", DARK, bevel=0.15)
    p.rod((0, -0.95, 3.7), (0, 0.95, 3.7), 0.17, "iron")
    a = math.radians(22)
    d = Vector((math.cos(a), 0, math.sin(a)))
    pivot = Vector((0, 0, 3.7))
    x = -3.0
    i = 0
    while x < 17.0:
        nx = min(x + 2.0, 17.0)
        p.rod(pivot + d * x, pivot + d * nx, 0.36 - max(x, 0) * 0.008, "timber", r1=0.36 - max(nx, 0) * 0.008, sides=7,
              tint=PALE if i % 2 else WHITE, caps=(x == -3.0, nx == 17.0))
        if i % 2:
            p.rod(pivot + d * x, pivot + d * nx, 0.39 - max(x, 0) * 0.008, "wine", r1=0.39 - max(nx, 0) * 0.008, sides=7, caps=(False, False))
        x, i = nx, i + 1
    p.box(pivot + d * -3.0, (1.6, 1.3, 1.6), "iron", rot=ry(-a), bevel=0.25)
    for k in (-3.0, 0.9):
        p.lathe(pivot + d * k - Vector((0, 0, 0.05)), [(0.42, 0), (0.42, 0.1)], 7, "rope", top=False)
    # the rope that hauls it down
    p.line([pivot + d * 15.5, pivot + d * 10.0 + Vector((0, 0, -3.4)), (1.6, -0.9, 1.0), (0.45, -0.85, 2.4)], 0.07)
    return p


def rest():
    p = Piece("TollRest")
    for y in (-0.55, 0.55):
        p.rod((0, y * 1.3, 0), (0, y, 3.9), 0.28, "timber", tint=DARK)
    p.rod((0, -0.62, 2.7), (0, 0.62, 2.7), 0.18, "timber", sides=5)
    p.box((0, 0, 0.25), (1.8, 2.2, 0.5), "timber", DARK, bevel=0.14)
    return p


def stakes():
    p = Piece("Stakes")
    p.rod((-4.2, 0, 1.9), (4.2, 0, 1.9), 0.42, "timber", sides=7, tint=DARK)
    for i, x in enumerate((-3.4, -1.9, -0.4, 1.1, 2.6, 3.7)):
        for s in (-1, 1):
            foot = Vector((x + (0.25 if s > 0 else -0.15), s * 1.7, 0))
            tip = Vector((x - (0.2 if s > 0 else -0.2), -s * 1.55, 3.9 + (i % 3) * 0.25))
            mid = foot.lerp(tip, 0.84)
            p.rod(foot, mid, 0.21, "timber", sides=5)
            p.rod(mid, tip, 0.21, "timber", r1=0.0, sides=5, tint=PALE)
        p.hoop((x + 0.05, 0, 1.9), 0.01, 0.01, "rope", sides=3)
        p.rod((x - 0.12, 0, 1.9), (x + 0.22, 0, 1.9), 0.47, "rope", sides=7, caps=(False, False))
    return p


def lookout():
    p = Piece("Lookout")
    h = 9.0
    for x in (-1, 1):
        for y in (-1, 1):
            p.rod((x * 3.3, y * 3.3, 0), (x * 2.6, y * 2.6, h + 4.6), 0.34, "timber", r1=0.26, sides=7, tint=DARK)
    for s in (-1, 1):
        for a, b in (((-3.15, 1.0), (2.85, 7.6)), ((3.15, 1.0), (-2.85, 7.6))):
            p.rod((a[0], s * 3.1, a[1]), (b[0], s * 2.9, b[1]), 0.14, "timber", sides=4)
            p.rod((s * 3.1, a[0], a[1]), (s * 2.9, b[0], b[1]), 0.14, "timber", sides=4)
    r = random.Random(5)
    for i in range(7):
        p.box((0, -2.75 + i * 0.92, h), (6.6 + r.uniform(-0.25, 0.25), 0.86, 0.3), "timber", bevel=0.05)
    for z in (h + 1.5, h + 2.6):
        for s in (-1, 1):
            p.rod((-2.9, s * 2.85, z), (2.9, s * 2.85, z), 0.13, "timber", sides=4) if s > 0 else None
            p.rod((s * 2.85, -2.9, z), (s * 2.85, 2.9, z), 0.13, "timber", sides=4)
    p.rod((-2.9, -2.85, h + 2.6), (-0.9, -2.85, h + 2.6), 0.13, "timber", sides=4)
    for x in (-1.1, 0.0, 1.1):
        p.box((x * 2.4, 2.95, h + 1.35), (1.3, 0.16, 2.3), "timber", PALE, rot=ry(x * 0.04), bevel=0.04)
    # a canvas roof, pitched and ragged at the hem
    for s in (-1, 1):
        for i in range(3):
            y0, y1 = -3.3 + i * 2.2, -1.1 + i * 2.2
            low = h + 4.35 - (0.25 if i != 1 else 0)
            face = [(0, y0, h + 6.3), (s * 3.6, y0, h + 4.45), (s * 3.6, y1, low), (0, y1, h + 6.3)]
            p.both(face if s > 0 else face[::-1], "canvas", (1, 1, 1) if i != 1 else (0.9, 0.86, 0.78))
    p.rod((0, -3.5, h + 6.3), (0, 3.5, h + 6.3), 0.16, "timber", sides=5)
    for y in (-2.6, 2.6):
        p.rod((-2.6, y, h + 4.6), (0, y, h + 6.3), 0.12, "timber", sides=4)
        p.rod((2.6, y, h + 4.6), (0, y, h + 6.3), 0.12, "timber", sides=4)
    # the ladder
    for x in (-0.75, 0.75):
        p.rod((x + 1.0, -5.6, 0), (x + 1.0, -3.0, h + 0.4), 0.15, "timber", sides=5)
    for i in range(1, 9):
        t = i / 9
        p.rod((0.25, -5.6 + 2.6 * t, (h + 0.4) * t), (1.75, -5.6 + 2.6 * t, (h + 0.4) * t), 0.11, "timber", sides=4, tint=PALE)
    # a red pennant
    p.rod((2.6, 2.6, h + 4.6), (2.6, 2.6, h + 8.4), 0.1, "timber", sides=4)
    p.both([(2.6, 2.6, h + 8.3), (2.6, 2.6, h + 7.0), (5.0, 2.4, h + 7.55)], "wine")
    return p


def netrack():
    p = Piece("NetRack")
    for x in (-5.0, 0.0, 5.0):
        p.rod((x, 0, 0), (x, 0.1, 6.4), 0.24, "timber", r1=0.18, tint=DARK)
    p.rod((-5.7, 0.1, 6.0), (5.7, 0.1, 6.0), 0.17, "timber", sides=5)

    def at(i, j):
        # i along 0..16, j down 0..7: the net bellies out toward its foot
        x = -4.9 + i * 9.8 / 16
        sag = math.sin(math.pi * ((i % 8) / 8)) if i % 8 else 0.0
        z = 5.95 - j * 0.7 - sag * 0.12 * j
        y = -0.15 - j / 7 * 1.3 - sag * 0.35
        return Vector((x + (j % 2) * 0.3, y, max(z, 0.45)))

    for i in range(17):
        for j in range(7):
            for di in (-1, 1):
                k = i + di * 1 if (j % 2) == (di > 0) else i
                if 0 <= k <= 16:
                    a, b = at(i, j), at(k, j + 1)
                    side = Vector((0.035, 0, 0))
                    p.face([a - side, b - side, b + side, a + side], "rope", (0.85, 0.82, 0.75))
    p.line([at(i, 7) for i in range(17)], 0.07)
    for i in range(0, 17, 2):
        p.lathe(at(i, 7) - Vector((0, 0, 0.18)), [(0.02, -0.18), (0.22, 0.02), (0.02, 0.22)], 6, "timber", PALE, top=False)
    return p


def goods():
    p = Piece("Goods")
    for x in (-5.4, 5.4):
        p.rod((x, 0, 0), (x * 1.03, 0, 6.2), 0.24, "timber", r1=0.18, tint=DARK)
        for s in (-1, 1):
            p.rod((x * 1.03, 0, 6.1), (x * 1.03 + s * 0.35, 0, 6.75), 0.12, "timber", sides=4)

    def line_z(x):
        return 6.3 - 0.75 * (1 - (x / 5.6) ** 2)

    p.line([(x / 2, 0, line_z(x / 2)) for x in range(-11, 12, 2)], 0.08)

    def hang(x0, x1, drop, strip, tint, rag=0.0, seed=1):
        r = random.Random(seed)
        n = 3
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        low = [drop + r.uniform(-rag, rag) for _ in xs]
        for i in range(n):
            mid = line_z(xs[i]) - low[i] * 0.55
            mid2 = line_z(xs[i + 1]) - low[i + 1] * 0.55
            w0, w1 = math.sin(i * 2.4) * 0.22, math.sin((i + 1) * 2.4) * 0.22
            p.both([(xs[i], 0, line_z(xs[i])), (xs[i], w0, mid), (xs[i + 1], w1, mid2), (xs[i + 1], 0, line_z(xs[i + 1]))], strip, tint)
            p.both([(xs[i], w0, mid), (xs[i], w0 * 0.3, line_z(xs[i]) - low[i]), (xs[i + 1], w1 * 0.3, line_z(xs[i + 1]) - low[i + 1]),
                    (xs[i + 1], w1, mid2)], strip, tint)

    hang(-4.8, -2.6, 3.6, "wine", WHITE, 0.15, 2)
    hang(-2.1, 0.2, 2.6, "canvas", PALE, 0.2, 3)
    hang(3.0, 4.8, 3.2, "canvas", (0.75, 0.9, 0.95), 0.1, 4)
    # a pelt
    top = line_z(1.6)
    pelt = [(0.8, 0, top), (0.55, 0.05, top - 0.9), (0.9, 0.1, top - 1.2), (0.6, 0.1, top - 2.5), (1.2, 0.1, top - 2.2), (1.6, 0.1, top - 3.0),
            (2.0, 0.1, top - 2.2), (2.6, 0.1, top - 2.5), (2.3, 0.1, top - 1.2), (2.65, 0.05, top - 0.9), (2.4, 0, top)]
    centre = (1.6, 0.1, top - 1.4)
    for a, b in zip(pelt, pelt[1:] + pelt[:1]):
        p.both([a, b, centre], "leather", (1.1, 1.05, 1.0))
    # what did not fit on the line
    p.box((-3.6, 0.9, 0.55), (1.8, 1.3, 1.1), "leather", PALE, rot=rz(0.3), bevel=0.4)
    p.box((-2.2, 0.6, 0.4), (1.5, 1.1, 0.8), "canvas", rot=rz(-0.4), bevel=0.3)
    p.rod((2.6, 0.5, 0.45), (4.6, 0.9, 0.45), 0.45, "wine", sides=8)
    return p


def raft():
    p = Piece("Raft")
    r = random.Random(7)
    for i in range(6):
        y0, y1 = -5.0 + r.uniform(-0.4, 0.4), 5.0 + r.uniform(-0.4, 0.4)
        x = -3.25 + i * 1.3
        p.rod((x, y0, 0.62), (x + r.uniform(-0.08, 0.08), y1, 0.62), 0.64, "timber", r1=0.56, sides=7, tint=WHITE if i % 2 else DARK,
              twist=r.uniform(0, 1))
    for y in (-3.4, 3.4):
        p.rod((-4.3, y, 1.42), (4.3, y, 1.42), 0.26, "timber", tint=DARK)
        for i in range(6):
            x = -3.25 + i * 1.3
            p.line([(x - 0.3, y - 0.3, 1.1), (x, y - 0.33, 1.6), (x + 0.3, y - 0.3, 1.1)], 0.09)
            p.line([(x - 0.3, y + 0.3, 1.1), (x, y + 0.33, 1.6), (x + 0.3, y + 0.3, 1.1)], 0.09)
    p.rod((-2.6, -4.2, 1.85), (2.9, 3.4, 1.85), 0.17, "timber", sides=5, tint=PALE)
    p.box((3.35, 4.0, 1.85), (1.0, 1.9, 0.16), "timber", PALE, rot=rz(-0.63), bevel=0.05)
    p.lathe((-1.5, 2.0, 1.3), [(0.8, 0), (0.62, 0.18), (0.55, 0.32)], 9, "rope")
    return p


def lamp():
    p = Piece("Lamp")
    p.rod((0, 0, 0), (0, 0, 5.4), 0.22, "timber", r1=0.17, tint=DARK)
    p.rod((0, 0, 5.0), (0, -1.25, 5.2), 0.11, "timber", sides=4)
    p.rod((0, 0, 4.0), (0, -0.85, 5.05), 0.08, "timber", sides=4)
    p.line([(0, -1.15, 5.15), (0, -1.15, 4.75)], 0.04, "iron")
    c = Vector((0, -1.15, 3.85))
    p.lathe(c, [(0.2, 0.72), (0.5, 0.6), (0.04, 0.95)], 6, "iron", top=False)
    p.lathe(c, [(0.02, -0.12), (0.4, 0), (0.4, 0.08)], 6, "iron", top=False)
    for k in range(6):
        a = TAU * k / 6
        off = Vector((math.cos(a) * 0.37, math.sin(a) * 0.37, 0))
        p.rod(c + off, c + off + Vector((0, 0, 0.66)), 0.035, "iron", sides=3, caps=(False, False))
    return p


def glow():
    p = Piece("LampGlow")
    p.lathe((0, -1.15, 3.93), [(0.14, 0), (0.24, 0.22), (0.19, 0.4), (0.03, 0.56)], 6, "gold", top=False)
    return p


MAKERS = (tent, bedroll, pot, rack, table, crate, barrel, banner, post, tollbar, rest, stakes, lookout, netrack, goods, raft, lamp, glow)

# what blocks, per piece: rows of x, y, z, width, depth, height in the piece's own studs. What is not listed is walked through
SOLID = {
    "Tent": [(-2.0, 0, 1.6, 3.0, 8.6, 3.2), (2.0, 0, 1.6, 3.0, 8.6, 3.2), (0, 1.0, 3.6, 3.0, 6.6, 3.0)],
    "Table": [(0, 0, 1.5, 5.6, 2.8, 2.9)],
    "Rack": [(0, 0, 2.0, 7.0, 1.4, 4.0)],
    "Crate": [(0, 0, 1.4, 3.0, 3.0, 2.8)],
    "Barrel": [(0, 0, 1.5, 2.3, 2.3, 3.0)],
    "Post": [(0, 0, 3.2, 1.2, 1.2, 6.4)],
    "Banner": [(0, 0, 3.0, 0.6, 0.6, 6.0)],
    "TollBar": [(0, 0, 2.2, 2.6, 2.4, 4.4)],
    "TollRest": [(0, 0, 2.0, 1.2, 2.0, 4.0)],
    "Stakes": [(0, 0, 2.0, 8.4, 2.2, 4.0)],
    "Lookout": [(x * 3.0, y * 3.0, 4.5, 0.8, 0.8, 9.0) for x in (-1, 1) for y in (-1, 1)],
    "NetRack": [(x, 0, 3.0, 0.6, 0.6, 6.0) for x in (-5.0, 0.0, 5.0)],
    "Raft": [(0, 0, 0.8, 8.0, 10.0, 1.6)],
    "Lamp": [(0, 0, 2.7, 0.5, 0.5, 5.4)],
}

# The camps, in studs round the fire: x right, y away from the road (the camp faces -y, toward it), yaw.
# A name that starts "Kit:" is a mesh the map already has. `road` pieces are set on the road itself instead:
# x along the road, y across it toward the camp.
ACROSS = math.pi / 2
LAYOUT = {
    "toll_gate": {
        "set": [("Lookout", 12.5, -17.0, 2.85), ("Lamp", -8.0, -10.0, 0.4), ("Barrel", 9.0, 2.0, 0), ("Rack", -5.0, 14.0, 0.25),
                ("Bedroll", 3.0, 10.0, -0.4), ("Bedroll", -0.5, 10.6, -0.15)],
        "road": [("TollBar", 0, 9.5, -ACROSS), ("TollRest", 0, -9.5, ACROSS), ("Stakes", 11.0, 9.0, 0.12), ("Stakes", 0, -15.0, ACROSS),
                 ("Table", -6.5, 12.0, 0.2), ("Barrel", -11.0, 11.0, 0), ("Banner", 5.5, 13.0, 0.1), ("Lamp", -2.8, 11.0, 0.5)],
    },
    # no water within 370 studs (Data/WorldGrid): a crossing, where a cart was stopped and stripped
    "toll_crossing": {
        "set": [("Kit:Cart", 11.5, 4.5, 1.9, 3.0, 1.2), ("Barrel", 6.0, 9.5, 0.3, 1.3, 1.5708), ("Barrel", 9.0, -10.0, 2.0, 1.3, 1.5708),
                ("Crate", 10.5, 12.0, 0.7, 1.3, 1.5708), ("Crate", 12.5, -12.5, 0.6), ("Goods", -5.0, 14.0, 0.2), ("Rack", -12.0, -7.5, 0.7),
                ("Bedroll", -7.0, 7.5, 0.9), ("Bedroll", -3.0, 9.5, 0.5), ("Lamp", -9.0, -12.0, -0.3), ("Lamp", 3.0, 12.0, 0.6)],
        "road": [],
    },
    "toll_house": {
        "set": [("Tent", -11.0, 15.0, 0.6), ("Tent", 15.5, 8.0, -1.05), ("Tripod", 0, 0, 0), ("Bedroll", -6.0, 8.0, 0.75),
                ("Bedroll", 6.5, 6.5, -0.9), ("Bedroll", -11.3, 14.6, 0.6), ("Rack", 9.0, -12.0, -0.65), ("Banner", -1.5, 18.0, 0.1),
                ("Post", -13.0, -7.0, 0.8), ("Lamp", -4.0, 13.0, -0.4), ("Lamp", 8.0, -7.0, 1.2)],
        "road": [],
    },
}

# what stands at the four cover points of each camp (Data/NewMobs cover, in that order): pieces in the cover's own frame,
# -y toward the fire. Rows: piece, x, y, yaw, lift, tip (turned up about the frame's x)
COVERS = {
    "crates": [("Crate", -1.7, 0, 0.05, 0, 0), ("Crate", 1.6, 0.3, 0.3, 0, 0), ("Crate", -0.2, 0.1, -0.35, 2.83, 0),
               ("Barrel", 4.0, -0.2, 0, 0, 0)],
    "barrels": [("Barrel", -2.4, 0, 0, 0, 0), ("Barrel", 0.1, 0.4, 1.0, 0, 0), ("Barrel", -1.1, 0.2, 2.0, 3.0, 0),
                ("Crate", 2.8, 0, -0.2, 0, 0)],
    "stakes": [("Stakes", 0, 0, 0, 0, 0)],
    "cart": [("Kit:Cart", 0, 0, 1.5708, 0, 0)],
    "rock": [("Kit:Rock", 0, 0, 0.5, 0, 0)],
    "logs": [("Kit:Logs", 0, 0, 0, 0, 0)],
}
CAMP_COVER = {
    "toll_gate": ("crates", "stakes", "rock", "cart"),
    "toll_crossing": ("barrels", "logs", "rock", "crates"),
    "toll_house": ("crates", "logs", "rock", "barrels"),
}


# ---------------------------------------------------------------- blender

def material(name, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(key, data):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(os.path.join(OUT, "tex", f"toll_{key}.png"))
        if data:
            n.image.colorspace_settings.name = "Non-Color"
        return n

    if emit:
        bsdf.inputs["Base Color"].default_value = (*emit, 1)
        bsdf.inputs["Emission Color"].default_value = (*emit, 1)
        bsdf.inputs["Emission Strength"].default_value = 4.0
        return m
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    nt.links.new(tex("color", False).outputs["Color"], mul.inputs[6])
    nt.links.new(attr.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(tex("rough", True).outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tex("metal", True).outputs["Color"], bsdf.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("normal", True).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def realise(piece, mat):
    me = bpy.data.meshes.new(piece.name)
    me.from_pydata([tuple(v) for v in piece.v], [], piece.f)
    uv = me.uv_layers.new(name="UVMap")
    col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    low = min(v.z for v in piece.v)
    loop = 0
    for fi, f in enumerate(piece.f):
        for k, vi in enumerate(f):
            uv.data[loop].uv = piece.uv[fi][k]
            # what is near the ground sits in its own shade
            ground = 0.72 + 0.28 * min(1.0, max(0.0, (piece.v[vi].z - low) / 1.6))
            c = [min(1.0, t * ground) for t in piece.t[vi]]
            col.data[loop].color_srgb = (*c, 1)
            loop += 1
    me.materials.append(mat)
    o = bpy.data.objects.new(f"T{piece.name}", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def built():
    mats = material("toll"), material("glow", (1.0, 0.55, 0.22))
    objs, info = {}, {}
    for make in MAKERS:
        p = make()
        o = realise(p, mats[1 if p.name == "LampGlow" else 0])
        objs[p.name] = o
        lo = Vector((min(v[i] for v in p.v) for i in range(3)))
        hi = Vector((max(v[i] for v in p.v) for i in range(3)))
        info[p.name] = ((lo + hi) / 2, hi - lo, p.tris())
    print("mob toll " + " ".join(f"{n}:{i[2]}" for n, i in info.items()) + f" total {sum(i[2] for i in info.values())}")
    return objs, info


def stand_ins():
    """the map's own meshes, read back from their exports so that the renders show what will stand there"""
    out = {}
    for key, file, prefix in (("Rowboat", "harbour.fbx", "Rowboat_"), ("Cart", "life.fbx", "Cart_"), ("Rock", "kit.fbx", "Rock_")):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "out", file))
        new = [o for o in bpy.data.objects if o not in before]
        keep = [o for o in new if o.type == "MESH" and o.name.startswith(prefix)]
        pts = [o.matrix_world @ Vector(c) for o in keep for c in o.bound_box]
        lo = Vector((min(v[i] for v in pts) for i in range(3)))
        hi = Vector((max(v[i] for v in pts) for i in range(3)))
        # the boat is drawn up a size down, as the server places it
        scale = 0.8 if key == "Rowboat" else 1.0
        base = Matrix.Scale(scale, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        colour = {"Rowboat": (0.11, 0.065, 0.035), "Cart": (0.13, 0.08, 0.045), "Rock": (0.16, 0.155, 0.14)}[key]
        bsdf.inputs["Base Color"].default_value = (*colour, 1)
        bsdf.inputs["Roughness"].default_value = 0.85
        parts = []
        for o in keep:
            o.data = o.data.copy()
            o.data.transform(base @ o.matrix_world)
            o.data.materials.clear()
            o.data.materials.append(mat)
            parts.append(o.data)
        for o in new:
            bpy.data.objects.remove(o)
        out[key] = parts
        print(f"mob stand-in {key} {hi.x - lo.x:.1f} x {hi.y - lo.y:.1f} x {hi.z - lo.z:.1f}")
    # the logs are plain parts in the game
    logs = Piece("Logs")
    for y, z in ((-1.1, 1.1), (1.1, 1.1), (0, 3.0)):
        logs.rod((-5, y, z), (5, y, z), 1.15, "timber", sides=10, tint=DARK)
    for x in (-5.2, 5.2):
        logs.box((x, -1.6, 2.0), (0.8, 0.8, 5.0), "timber")
    o = realise(logs, bpy.data.materials["toll"])
    out["Logs"] = [o.data]
    bpy.data.objects.remove(o)
    return out


def put(name, objs, extra, matrix, coll):
    meshes = extra[name[4:]] if name.startswith("Kit:") else [objs[name].data]
    if name == "Lamp":
        meshes = meshes + [objs["LampGlow"].data]
    for me in meshes:
        o = bpy.data.objects.new("placed", me)
        o.matrix_world = matrix
        coll.objects.link(o)


def place(x, y, yaw, z=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z")


def flame(at, scale, coll):
    mat = bpy.data.materials.get("flame") or material("flame", (1.0, 0.35, 0.06))
    p = Piece("flame")
    for dx, dy, h, r in ((0, 0, 1.9, 0.5), (0.35, 0.2, 1.2, 0.3), (-0.3, -0.25, 1.0, 0.3)):
        p.rod((dx, dy, 0.2), (dx * 0.6, dy * 0.6, 0.2 + h), r, "gold", r1=0.0, sides=6)
    for k in range(8):
        a = TAU * k / 8
        p.box((math.cos(a) * 1.3, math.sin(a) * 1.3, 0.25), (0.7, 0.7, 0.55), "iron", (1.8, 1.8, 1.8))
    o = realise(p, bpy.data.materials["toll"])
    o.data.materials.append(mat)
    for poly in o.data.polygons:
        if poly.center.to_2d().length < 0.9:
            poly.material_index = 1
    bpy.context.scene.collection.objects.unlink(o)
    o.matrix_world = Matrix.Translation(at)
    coll.objects.link(o)


def light(coll, kind, at, energy, colour, rot=None, size=0.3):
    l = bpy.data.lights.new("l", kind)
    l.energy, l.color = energy, colour
    if kind == "SUN":
        l.angle = 0.05
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new("l", l)
    o.location = at
    if rot:
        o.rotation_euler = rot
    coll.objects.link(o)


def stage(night, coll):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"
    w = sc.world or bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.03, 0.045, 0.09, 1) if night else (0.45, 0.55, 0.72, 1)
    bg.inputs["Strength"].default_value = 2.2 if night else 0.75
    light(coll, "SUN", (0, 0, 30), 0.55 if night else 3.4, (0.6, 0.7, 1.0) if night else (1.0, 0.88, 0.7),
          (math.radians(48), math.radians(18), math.radians(25)))
    g = bpy.data.meshes.new("ground")
    g.from_pydata([(-120, -120, 0), (120, -120, 0), (120, 120, 0), (-120, 120, 0)], [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("grass")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.055, 0.1, 0.035, 1)
    bsdf.inputs["Roughness"].default_value = 0.95
    g.materials.append(mat)
    coll.objects.link(bpy.data.objects.new("ground", g))


def figure(at, coll):
    """a player, for scale"""
    p = Piece("man")
    for x, y, z, w, d, h in ((-0.5, 0, 1, 0.9, 0.9, 2), (0.5, 0, 1, 0.9, 0.9, 2), (0, 0, 3, 2, 1, 2), (-1.5, 0, 3, 0.9, 0.9, 2),
                             (1.5, 0, 3, 0.9, 0.9, 2), (0, 0, 4.65, 1.3, 1.3, 1.3)):
        p.box((x, y, z), (w, d, h), "canvas", (0.55, 0.62, 0.8))
    o = realise(p, bpy.data.materials["toll"])
    bpy.context.scene.collection.objects.unlink(o)
    o.matrix_world = Matrix.Translation(at)
    coll.objects.link(o)


def shoot(path, eye, at, lens, size):
    sc = bpy.context.scene
    cam = bpy.data.cameras.new("c")
    cam.lens = lens
    o = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(o)
    o.location = eye
    o.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("sheet " + path)


def fresh(name):
    old = bpy.data.collections.get("shot")
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new("shot")
    bpy.context.scene.collection.children.link(c)
    return c


def sheet(objs, extra, out):
    coll = fresh("sheet")
    stage(False, coll)
    rows = (("Tent", "Lookout", "TollBar"), ("NetRack", "Goods", "Raft", "Stakes"), ("Table", "Rack", "Tripod", "Post", "Banner"),
            ("Crate", "Barrel", "Bedroll", "Lamp", "TollRest"))
    spots = ((-22, 24, 0), (-6, 24, 0), (6, 24, 0)), ((-21, 9, 0), (-6, 9, 0), (7, 9, 0), (19, 9, 0)), (
        (-19, -4, 0), (-9, -4, 0), (0, -4, 0), (8, -4, 0), (17, -4, 0)), ((-13, -15, 0), (-7, -15, 0), (0, -15, 0), (7, -15, 0), (13, -15, 0))
    for names, row in zip(rows, spots):
        for n, at in zip(names, row):
            put(n, objs, extra, place(at[0], at[1], -0.35 if n != "TollBar" else 0.0), coll)
    figure((23, -15, 0), coll)
    shoot(os.path.join(REVIEW, f"{out}_sheet.jpg"), (0, -66, 46), (0, 3, 3), 45, (1600, 1200))


COVER_AT = ((0.4, 16), (1.9, 17), (3.5, 16), (5.0, 17))


def full(row):
    """name, x, y, yaw and, where given, lift and tip"""
    return tuple(row) + (0, 0)[len(row) - 4:]


def camp(objs, extra, cid, night, coll):
    stage(night, coll)
    lamps = []
    road_y = -38.0
    rows = [full(r) for r in LAYOUT[cid]["set"]]
    rows += [full((n, x, road_y + y, yaw)) for n, x, y, yaw in LAYOUT[cid]["road"]]
    for name, x, y, yaw, lift, tip in rows:
        m = Matrix.Translation((x, y, lift)) @ Matrix.Rotation(tip, 4, "X") @ Matrix.Rotation(yaw, 4, "Z")
        put(name, objs, extra, m, coll)
        if name == "Lamp":
            lamps.append(m @ Vector((0, -1.15, 4.2)))
    for (a, out), what in zip(COVER_AT, CAMP_COVER[cid]):
        # world angle round the fire, as the server has it; the piece's -y looks at the fire
        bx, by = -math.cos(a) * out, math.sin(a) * out
        base = place(bx, by, math.atan2(-bx, by))
        for name, x, y, yaw, z, tip in COVERS[what]:
            put(name, objs, extra, base @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(tip, 4, "X") @ Matrix.Rotation(yaw, 4, "Z"), coll)
    flame((0, 0, 0), 1, coll)
    light(coll, "POINT", (0, 0, 1.6 if cid != "toll_house" else 0.9), 1700 if night else 250, (1.0, 0.55, 0.22), size=0.5)
    for at in lamps:
        light(coll, "POINT", at, 550 if night else 30, (1.0, 0.62, 0.3), size=0.2)
    if LAYOUT[cid]["road"]:
        g = bpy.data.meshes.new("road")
        g.from_pydata([(-70, road_y - 7, 0.02), (70, road_y - 7, 0.02), (70, road_y + 7, 0.02), (-70, road_y + 7, 0.02)], [], [(0, 1, 2, 3)])
        mat = bpy.data.materials.new("dirt")
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.19, 0.14, 0.09, 1)
        bsdf.inputs["Roughness"].default_value = 1
        g.materials.append(mat)
        coll.objects.link(bpy.data.objects.new("road", g))


def camps(objs, extra, out, only=None):
    for cid in LAYOUT:
        if only and cid not in only:
            continue
        for night in (False, True):
            coll = fresh(cid)
            camp(objs, extra, cid, night, coll)
            figure((3.5, -6.5, 0), coll)
            when = "night" if night else "day"
            if LAYOUT[cid]["road"]:
                figure((3.0, -38, 0), coll)
                shoot(os.path.join(REVIEW, f"{out}_{cid}_{when}.jpg"), (30, -78, 34), (-2, -22, 3), 35, (1400, 1000))
                shoot(os.path.join(REVIEW, f"{out}_{cid}_bar_{when}.jpg"), (14, -64, 10), (-6, -34, 4), 30, (1400, 900))
            else:
                shoot(os.path.join(REVIEW, f"{out}_{cid}_{when}.jpg"), (24, -40, 27), (0, 0, 2), 35, (1400, 1000))
                if not night:
                    shoot(os.path.join(REVIEW, f"{out}_{cid}_eye.jpg"), (-5, -27, 7), (0, 3, 3), 28, (1400, 900))


def export(objs, info):
    for o in bpy.data.objects:
        o.select_set(False)
    everything = list(objs.values())
    for o in everything:
        o.select_set(True)
    bpy.context.view_layer.objects.active = everything[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "TollKit.fbx"), use_selection=True, object_types={"MESH"}, global_scale=1.0,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, colors_type="SRGB",
                             add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    write(info)


def num(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") if abs(x) > 5e-4 else "0"


def write(info):
    old = open(DATA).read() if os.path.exists(DATA) else ""
    ids = {k: (re.search(r"\b" + k + r" = (\d+)", old) or [0, 0])[1] for k in ("model", "color", "normal", "rough", "metal")}
    v = lambda *a: "Vector3.new(" + ", ".join(num(k) for k in a) + ")"
    lines = ["--!strict", "-- generated by art/toll_kit.py. Only the ids are typed by hand: they are kept when it is built again.",
             "-- Upload art/out/toll/TollKit.fbx (one Model) and art/out/toll/tex/toll_{color,normal,rough,metal}.png, type the ids",
             "-- here, then run tools/toll_studio.luau in the command bar. x right, y up, -z toward the road or the fire.",
             "return {", f"\tmodel = {ids['model']},", "\tmaps = {"]
    lines += [f"\t\t{k} = {ids[k]}," for k in ("color", "normal", "rough", "metal")]
    lines += ["\t},", "\t-- each mesh's middle from the ground point of its piece, and its solid boxes (middle, size)", "\tpieces = {"]
    for name, (c, size, _) in info.items():
        solids = ", ".join("{ " + v(-x, z, y) + ", " + v(w, h, d) + " }" for x, y, z, w, d, h in SOLID.get(name, []))
        lines.append(f"\t\tT{name} = {{ at = {v(-c.x, c.z, c.y)}, size = {v(size.x, size.z, size.y)}, solid = {{ {solids} }} }},")
    lines += ["\t},", "\t-- piece, x, z, yaw, lift, tip: round the fire facing the road; road rows are x along it, z across it", "\tcamps = {"]
    piece = lambda n: n[4:] if n.startswith("Kit:") else "T" + n
    for cid, sets in LAYOUT.items():
        lines.append(f"\t\t{cid} = {{")
        for key in ("set", "road"):
            lines.append(f"\t\t\t{key} = {{")
            lines += [f"\t\t\t\t{{ \"{piece(n)}\", {num(-x)}, {num(y)}, {num(yaw)}, {num(z)}, {num(tip)} }}," for n, x, y, yaw, z, tip in map(full, sets[key])]
            lines.append("\t\t\t},")
        lines.append("\t\t\tcover = { " + ", ".join(f'"{c}"' for c in CAMP_COVER[cid]) + " },")
        lines.append("\t\t},")
    lines += ["\t},", "\t-- what stands at a cover point, in its own frame", "\tcovers = {"]
    for name, rows in COVERS.items():
        lines.append(f"\t\t{name} = {{")
        lines += [f"\t\t\t{{ \"{piece(n)}\", {num(-x)}, {num(y)}, {num(yaw)}, {num(z)}, {num(tip)} }}," for n, x, y, yaw, z, tip in rows]
        lines.append("\t\t},")
    lines += ["\t},", "}", ""]
    open(DATA, "w").write("\n".join(lines))
    print("mob wrote " + DATA)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    out = args[args.index("--out") + 1] if "--out" in args else "v1"
    only = args[args.index("--only") + 1].split(",") if "--only" in args else None
    os.makedirs(REVIEW, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs, info = built()
    if "--export" in args:
        export(objs, info)
    if "--sheet" in args or "--camps" in args:
        extra = stand_ins()
        # the originals are templates only
        for o in objs.values():
            o.hide_render = True
        if "--sheet" in args:
            sheet(objs, extra, out)
        if "--camps" in args:
            camps(objs, extra, out, only)


main()
