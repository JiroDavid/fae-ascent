"""Adventurers' Guild Hall, plot #3 of the City of Aster, in TRUE WORLD COORDINATES: one FBX, insert at the world origin
like foundation.fbx. Grown from the approved test (guildtest.py): a coursed limestone ground storey you can walk into,
a jettied timber storey, terracotta roofs, two front wings with bartizans and a clock and bell tower over the door.
Local frame: origin at the plot centre on the platform top (plots.json), front door towards local -Y = the plot's door side.
Inside: an entrance hall with a tiled floor, the reception counter, the quest board wall and a stair up to a balcony.
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  GuildHall_Stone_Walls / _Tower / _Base   collide   walls, tower, plinth, floors, steps
  GuildHall_Body_Upper / _Interior         collide   timber storey and gables, linings, ceiling, stair, balcony, counter
  GuildHall_Roof, GuildHall_Props, GuildHall_Glow   no collide; GuildHall_Props_*_Banner are the flat emblem banners"""
import json
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
rng.seed(303)

PLOT = next(p for p in json.load(open(ART + r"\plan\plots.json"))["plots"] if p["id"] == 3)
M = frame(PLOT["centre"][0], PLOT["centre"][1], PLOT["floor"], PLOT["yaw"])

exec(open(ART + r"\city_palette.py").read(), globals())


def fit(family, n):
    """n tints cycled from one CITY_* family: list lengths stay as before so rng.choice draws (and geometry) do not change."""
    return tints(*(family[i % len(family)] for i in range(n)))


LIME = fit(CITY_STONE, 5)
LIMED = fit(CITY_STONE_DARK, 2)
TRIM = fit(CITY_TRIM, 2)
CORE_C = hexc("8C8272")
PLASTER_IN = hexc(CITY_PLASTER[0])
NAVY = hexc(CITY_NAVY)
BRONZE = hexc(CITY_GOLD)
CORK = hexc(CITY_TIMBER[2])
TERRA = fit(CITY_TERRA, 5)             # hall and wing roofs, dormers
TEAL = fit(CITY_TEAL, 5)               # tower spire and bartizan caps
TEALD = fit(CITY_TEAL_DARK, 3)
PLASTERS = fit(CITY_PLASTER, 4)
STONES = fit(CITY_STONE_DARK, 5)
OAK, OAK2, LIGHTWOOD, IRON = hexc(CITY_TIMBER_DARK[0]), hexc(CITY_TIMBER[1]), hexc(CITY_TIMBER[2]), hexc(CITY_IRON)
TIMBER, TIMBER_DARK = hexc(CITY_TIMBER[0]), hexc(CITY_TIMBER_DARK[1])
SHUT = dict(SHUT, blue=hexc(CITY_NAVY))
PAPER = tints("F4EBD6", "EFE0BE", "F7F0E0", "E9D9B5")

FL, MASON_TOP, CEIL, Z2, H2 = 1.5, 18.4, 18.0, 20.2, 12.8
Z3 = Z2 + H2
T_L = 1.7

OUT = [(-40, -20), (-27, -20), (-27, -12), (-7, -12), (-7, -19), (7, -19), (7, -12), (27, -12), (27, -20), (40, -20), (40, 24), (-40, 24)]
ROOM = [(-25, -10), (-5, -10), (-5, -17), (5, -17), (5, -10), (25, -10), (25, 22), (-25, 22)]
TOWER = [(-7, -19), (7, -19), (7, -5), (-7, -5)]


class Roll:
    """A mesh group that starts a new mesh (Name2, Name3...) before the triangle limit."""
    LIMIT = 6600

    def __init__(self, name):
        self.name, self.parts = name, []
        self.fresh()

    def fresh(self):
        self.cur = Group(self.name + (str(len(self.parts) + 1) if self.parts else ""))
        self.parts.append(self.cur)

    def pick(self):
        if len(self.cur.bm.faces) > self.LIMIT:
            self.fresh()
        return self.cur

    def add(self, *a, **k):
        self.pick().add(*a, **k)

    def box(self, *a, **k):
        self.pick().box(*a, **k)

    def beam(self, *a, **k):
        self.pick().beam(*a, **k)

    def blob(self, *a, **k):
        self.pick().blob(*a, **k)


class GuildHall(City):
    def __init__(self):
        super().__init__("GuildHall", 1024)
        for g in (self.body, self.roof, self.glow, self.stonework, self.props):
            g.bm.free()
        self.R = {k: Roll("GuildHall_" + k) for k in ("Stone_Walls", "Stone_Tower", "Stone_Base", "Body_Upper", "Body_Interior",
                                                       "Roof", "Props", "Glow")}
        self.banners = []
        self.pieces, self.counts = [], {}
        self.roof, self.props, self.glow = self.R["Roof"], self.R["Props"], self.R["Glow"]
        self.use("Stone_Walls", "Body_Upper")

    def use(self, stone=None, body=None):
        if stone:
            self.stonework = self.R[stone]
        if body:
            self.body = self.R[body]

    def cloth(self, name):
        g = Group(f"GuildHall_Props_{name}_Banner")
        self.banners.append(g)
        return g

    def piece(self, kind, name=None):
        """One loose piece of furniture as its own mesh, so it can be moved or deleted in Studio."""
        self.counts[kind] = self.counts.get(kind, 0) + 1
        g = Group(f"GuildHall_{kind}_{name or format(self.counts[kind], '02d')}")
        self.pieces.append(g)
        return g

    def groups(self):
        return [(g.name, g) for r in self.R.values() for g in r.parts] + [(g.name, g) for g in self.banners + self.pieces]

    # The shared town pieces, redone so no two faces ever lie in the same plane (the coplanar check must read 0).
    def win(self, f, x, z, w=4.0, h=5.4, shutters=None, flowers=False, y=0.0):
        g, b = self.glow, self.body
        def slab(g_, cx, cz, sx, sz, front, back, colour):
            self.box(g_, f, (cx, y + (front + back) / 2, cz), (sx, back - front, sz), colour)
        slab(g, x, z, w, h, -0.25, -0.03, GLOW)
        for s in (-1, 1):
            slab(b, x + s * (w / 2 + 0.25), z, 0.55, h + 1.0, -0.825, 0.02, OAK)
        slab(b, x, z + h / 2 + 0.35, w + 1.5, 0.7, -0.95, 0.07, OAK)
        slab(b, x, z - h / 2 - 0.3, w + 1.6, 0.6, -1.175, 0.12, OAK2)
        for k in (-1, 1):
            slab(b, x + k * w / 6, z, 0.2, h, -0.395, -0.08, OAK)
            slab(b, x, z + k * h / 6, w, 0.2, -0.43, -0.11, OAK)
        if shutters:
            for s in (-1, 1):
                cx = x + s * (w / 2 + 1.55)
                slab(b, cx, z, 1.9, h + 0.3, -0.725, -0.375, shutters)
                for dz in (-h * 0.3, h * 0.3):
                    slab(b, cx, z + dz, 2.0, 0.4, -0.88, -0.70, IRON)
        if flowers:
            slab(b, x, z - h / 2 - 1.1, w + 0.8, 1.0, -1.7, -0.6, LIGHTWOOD)
            for i in range(7):
                px = x - w / 2 + i * w / 6
                self.props.blob(f @ Vector((px, y - 1.2, z - h / 2 - 0.35)), rng.uniform(0.45, 0.65), rng.choice(LEAF), 0.8)
                if i % 2 == 0:
                    self.props.blob(f @ Vector((px + 0.3, y - 1.55, z - h / 2 - 0.1)), 0.3, rng.choice(FLOWER))

    def timber(self, f, length, h, bays, shutters=None, flowers=False, side=False, no_ends=False):
        """Half-timbered face; side faces sit their beams and posts a little lower and higher so corners never share a plane."""
        b, n = self.body, len(bays)
        step = length / n
        e = 0.05 if side else 0.0
        p = 0.35 if side else 0.3
        for i in range(1, n) if no_ends else range(n + 1):
            self.box(b, f, (-length / 2 + i * step, -0.225, h / 2), (1.0 if i in (0, n) else 0.75, 0.65, h - 2 * p), OAK)
        front = -0.70 if no_ends else -0.775
        for z in (0.55, h - 0.55):
            self.box(b, f, (0, (front + 0.17) / 2, z), (length + 0.8, 0.17 - front, 1.1 + 2 * e), OAK)
        for i, kind in enumerate(bays):
            x0 = -length / 2 + i * step
            x = x0 + step / 2
            if kind in "ws":
                w = min(step - 2.0, 4.4 if kind == "w" else 2.8)
                tall = h * (0.46 if kind == "w" else 0.34)
                z = h * 0.57
                self.win(f, x, z, w, tall, shutters if step > w + 5.2 else None, flowers)
                sill = z - tall / 2 - 0.85
                self.box(b, f, (x, -0.18, sill), (step, 0.84, 0.6), OAK)
                self.beam(f, (x0 + 0.4, -0.06, 1.1), (x, -0.06, sill), 0.6, 0.84, OAK2)
                self.beam(f, (x0 + step - 0.4, 0.0, 1.1), (x, 0.0, sill), 0.6, 0.84, OAK2)
            elif kind == "x":
                self.beam(f, (x0 + 0.4, -0.06, 1.1), (x0 + step - 0.4, -0.06, h - 1.1), 0.65, 0.84, OAK2)
                self.beam(f, (x0 + step - 0.4, 0.0, 1.1), (x0 + 0.4, 0.0, h - 1.1), 0.65, 0.84, OAK2)
            elif kind == "b":
                lean = 1 if i < n / 2 else -1
                a, c = (x0 + 0.4, x0 + step - 0.4) if lean > 0 else (x0 + step - 0.4, x0 + 0.4)
                self.beam(f, (a, -0.06, 1.1), (c, -0.06, h - 1.1), 0.7, 0.84, OAK2)
                self.box(b, f, (x, -0.17, h * 0.55), (step, 0.9, 0.55), OAK)

    def upper(self, m, cx, cy, z0, w, d, h, bays, colour=None, shutters=None, flowers=False, brackets=True, shared=""):
        self.box(self.body, m, (cx, cy, z0 + h / 2), (w - 0.3, d - 0.3, h), colour or PLASTERS[0])
        for key, (f, length) in self.faces(m, cx, cy, z0, w, d).items():
            pattern = bays.get(key)
            if pattern:
                self.timber(f, length, h, pattern, shutters, flowers and key == "f", key in "lr", key in shared)
            if brackets and key in "fb":
                count = max(2, round(length / 7))
                for i in range(count + 1):
                    x = -length / 2 + 0.8 + i * (length - 1.6) / count
                    self.box(self.body, f, (x, 0.2, -0.45), (0.9, 2.0, 0.9), OAK)
                    self.beam(f, (x, 1.2, -3.4), (x, -0.5, -0.8), 0.75, 0.75, OAK2, (1, 0, 0))

    def gable_front(self, m, cx, y, z, w, rise, windows=1, face=0.0):
        f = m @ frame(cx, y, z, face)
        self.beam(f, (-w * 0.3, -0.3, 0.5), (0, -0.3, rise * 0.62), 0.7, 0.5, OAK2)
        self.beam(f, (w * 0.3, -0.36, 0.5), (0, -0.36, rise * 0.62), 0.7, 0.5, OAK2)
        if windows:
            self.win(f, 0, rise * 0.27, 3.2, min(4.4, rise * 0.3), None, False, -0.2)

    def dormer(self, m, x, y, z, colours, face=0.0):
        f = m @ frame(x, y, z, face)
        self.box(self.body, f, (0, 2.0, 1.8), (6.2, 5.4, 5.4), PLASTERS[2])
        for s in (-1, 1):
            self.box(self.body, f, (s * 3.0, -0.7, 1.8), (0.7, 0.6, 5.3), OAK)
        self.win(f, 0, 2.0, 3.2, 3.4, None, False, -0.7)
        self.gable(f @ frame(0, 1.6, 0, PI / 2), 0, 0, 4.5, 5.8, 6.6, 3.6, colours, 0.9, 0.9, PLASTERS[2], 1.9, False)

    def gable(self, m, cx, cy, z, w, d, rise, colours, over=1.8, side=1.2, ends=CREAM, tile=3.0, solid=True):
        """parts.Asset.gable with the barge boards and end timbers at staggered depths."""
        r, b = self.roof, self.body
        half = w / 2 + side
        reach = d / 2 + over

        def point(t, s):
            return cy + s * reach * (1 - t), z - 0.5 + rise * (0.55 * t + 0.45 * t * t) + 0.8 * max(0.0, 1 - t / 0.16) ** 2

        rows = max(5, round(math.hypot(reach, rise) / 2.2))
        for s in (-1, 1):
            for i in range(rows):
                y0, z0 = point(i / rows, s)
                y1, z1 = point((i + 1) / rows, s)
                verts = [(px, py, pz) for px in (cx - half + 0.2, cx + half - 0.2)
                         for py, pz in ((y0, z0 - 0.55), (y1, z1 - 0.55), (y1, z1 - 0.2), (y0, z0 - 0.2))]
                faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
                self.add(r, m, verts, faces, TIMBER_DARK)
                y2, z2 = point(min(1.0, (i + 1.4) / rows), s)
                along = Vector((0, y2 - y0, z2 - z0))
                length = along.length
                u = along / length
                normal = Vector((1, 0, 0)).cross(u)
                if normal.z < 0:
                    normal = -normal
                x = cx - half - (tile * 0.4 if i % 2 else 0)
                while x < cx + half - 0.05:
                    wide = tile * rng.uniform(0.85, 1.15)
                    a, c = max(x, cx - half), min(x + wide, cx + half)
                    x += wide
                    if c - a < 0.4:
                        continue
                    base = Vector(((a + c) / 2, y0, z0))
                    hw = (c - a) / 2 - 0.06
                    pts = [(-hw, 0.0, 0.28), (hw, 0.0, 0.28), (hw, length, 0.02), (-hw, length, 0.02)]
                    verts = [base + Vector((px, 0, 0)) + u * al + normal * off for px, al, off in pts]
                    verts += [base + Vector((px, 0, 0)) + u * al + normal * (off - 0.2) for px, al, off in pts]
                    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
                    self.add(r, m, verts, faces, rng.choice(colours))
            ye, ze = point(0, s)
            self.box(r, m, (cx, cy + (ye - cy) * 0.98, ze - 0.35), (half * 2, 0.35, 0.55), TIMBER)
        _, rz = point(1, 1)
        self.box(r, m, (cx, cy, rz + 0.15), (half * 2, 1.0, 0.6), colours[-1])
        for s in (-1, 1):
            self.box(r, m, (cx + s * half, cy, rz + 0.9), (0.45, 0.45, 1.4), GOLD)
            for q in (-1, 1):
                for i in range(rows):
                    y0, z0 = point(i / rows, q)
                    y1, z1 = point((i + 1) / rows, q)
                    self.beam(m, (cx + s * (half + 0.05), y0, z0 - 0.2), (cx + s * (half + 0.05), y1, z1 - 0.2), 0.8, 0.45 + 0.07 * (i % 2), TIMBER, (s, 0, 0), r)
            if ends is None:
                continue
            xw = cx + s * w / 2
            pts = [(cy - d / 2, z)]
            for i in range(rows + 1):
                y, pz = point(i / rows, -1)
                if y - cy >= -d / 2:
                    pts.append((y, max(z, pz - 0.5)))
            pts += [(2 * cy - y, pz) for y, pz in reversed(pts)]
            clean = [pts[0]]
            for p in pts[1:]:
                if abs(p[0] - clean[-1][0]) > 0.01 or abs(p[1] - clean[-1][1]) > 0.01:
                    clean.append(p)
            n = len(clean)
            verts = [(xw - s * 0.5, y, pz) for y, pz in clean] + [(xw, y, pz) for y, pz in clean]
            faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            self.add(b, m, verts, faces, ends)
            self.beam(m, (xw, cy, z), (xw, cy, z + rise - 1.0), 0.6, 0.45, TIMBER, (s, 0, 0))
            self.beam(m, (xw, cy - d / 2, z), (xw, cy + d / 2, z), 0.65, 0.57, TIMBER, (s, 0, 0))
            self.beam(m, (xw, cy - d * 0.24, z + rise * 0.4), (xw, cy + d * 0.24, z + rise * 0.4), 0.5, 0.69, TIMBER, (s, 0, 0))


A = GuildHall()


# -- geometry helpers ----------------------------------------------------------------------------------------------------
def extrude(g, m, outline, axis, a0, a1, colour):
    """A closed prism: outline points in the plane across `axis`, from a0 to a1 along it."""
    n = len(outline)
    if axis == "x":
        P = lambda p, s: (s, p[0], p[1])  # noqa: E731
    elif axis == "y":
        P = lambda p, s: (p[0], s, p[1])  # noqa: E731
    else:
        P = lambda p, s: (p[0], p[1], s)  # noqa: E731
    verts = [P(p, a0) for p in outline] + [P(p, a1) for p in outline]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    A.add(g, m, verts, faces, colour)


def circle(cx, cz, r, n=24):
    return [(cx + r * math.cos(2 * PI * i / n), cz + r * math.sin(2 * PI * i / n)) for i in range(n)]


def star(cx, cz, r0, r1, points=8):
    return [(cx + (r0 if i % 2 == 0 else r1) * math.cos(PI * i / points + PI / 2),
             cz + (r0 if i % 2 == 0 else r1) * math.sin(PI * i / points + PI / 2)) for i in range(2 * points)]


def offset(poly, d):
    """Grow a right-angled CCW outline by d (negative shrinks)."""
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        out.append(tuple(p1 + d * (Vector((e1.y, -e1.x)) + Vector((e2.y, -e2.x)))))
    return out


def ring(g, poly, d_in, d_out, z0, z1, colours, m=M):
    """A mitred band round an outline (string courses, cornices): one quad prism per edge, so nothing overlaps."""
    pin, pout = offset(poly, d_in), offset(poly, d_out)
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        extrude(g, m, [pin[i], pin[j], pout[j], pout[i]], "z", z0, z1, colours[i % len(colours)])


def turn(a, b, c):
    e1, e2 = (Vector(b) - Vector(a)).normalized(), (Vector(c) - Vector(b)).normalized()
    return e1.x * e2.y - e1.y * e2.x


def on_seg(p, a, b):
    p, a, b = Vector(p), Vector(a), Vector(b)
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (a + ab * t - p).length < 0.01


def snap(z, base=1.0):
    """Masonry joints sit at base + 0.25k (+-0.07, +0.04 on alternate faces); any other flat face in a wall is moved to
    0.02 or 0.145 past a quarter so it never shares a plane with a joint."""
    k = math.floor((z - base) / 0.25)
    return min((base + 0.25 * k + c for c in (-0.105, 0.02, 0.145, 0.27)), key=lambda v: abs(v - z))


class Face:
    """A wall along a->b of a CCW outline: local X along the wall, local -Y outward, Z up from z."""

    def __init__(self, a, b, z=0.0, m=M):
        self.a, self.b = Vector(a), Vector(b)
        d = self.b - self.a
        self.L = d.length
        self.e = d / self.L
        self.n = Vector((self.e.y, -self.e.x))
        self.mid = (self.a + self.b) / 2
        self.f = m @ frame(self.mid.x, self.mid.y, z, math.atan2(self.e.y, self.e.x))

    def lx(self, p):
        return (Vector(p) - self.mid).dot(self.e)


def holed_wall(g, f, x0, x1, y0, y1, z0, z1, holes, colour):
    """Boxes filling x0..x1 by z0..z1 (face local, y0..y1 deep) except the hole rectangles (x0, x1, z0, z1)."""
    zs = sorted({z0, z1} | {h[k] for h in holes for k in (2, 3) if z0 < h[k] < z1})
    for za, zb in zip(zs, zs[1:]):
        spans = [(x0, x1)]
        for hx0, hx1, hz0, hz1 in holes:
            if hz0 < zb - 1e-6 and hz1 > za + 1e-6:
                spans = [p for s0, s1 in spans for p in ((s0, min(s1, hx0)), (max(s0, hx1), s1)) if p[1] - p[0] > 0.05]
        for s0, s1 in spans:
            A.box(g, f, ((s0 + s1) / 2, (y0 + y1) / 2, (za + zb) / 2), (s1 - s0, y1 - y0, zb - za), colour)


def masonry(f, x0, x1, z0, z1, holes=(), thick=1.7, big=3.0, courses=(1.5, 1.75, 2.0, 2.25), colours=LIME):
    """Coursed blocks as deep as `thick`, joints staggered, each opening cut exactly (short courses over and under it)."""
    g = A.stonework
    z, row = z0, 0
    while z < z1 - 0.2:
        h = min(rng.choice(courses), z1 - z)
        if z1 - z - h < 1.0:
            h = z1 - z
        hit = [hl for hl in holes if hl[2] < z + h - 0.01 and hl[3] > z + 0.01]
        spans = [(x0, x1, z, z + h)]
        for hx0, hx1, _, _ in hit:
            spans = [p for s0, s1, q0, q1 in spans for p in ((s0, min(s1, hx0), q0, q1), (max(s0, hx1), s1, q0, q1)) if p[1] - p[0] > 0.3]
        for hx0, hx1, hz0, hz1 in hit:
            if hz1 < z + h - 0.3:
                spans.append((max(hx0, x0), min(hx1, x1), hz1, z + h))
            if hz0 > z + 0.3:
                spans.append((max(hx0, x0), min(hx1, x1), z, hz0))
        for s0, s1, q0, q1 in spans:
            x = s0 - (big * 0.5 if row % 2 else 0)
            while x < s1 - 0.05:
                w = big * rng.uniform(0.7, 1.4)
                a0, a1 = max(x, s0), min(x + w, s1)
                x += w
                if a1 - a0 < 0.4:
                    continue
                out = rng.uniform(0.0, 0.35)
                A.box(g, f, ((a0 + a1) / 2, -out / 2 + 0.25 - thick / 2, (q0 + q1) / 2), (a1 - a0 - 0.14, thick + out, q1 - q0 - 0.14),
                      rng.choice(colours), 0.1)
        z += h
        row += 1


def quoins(v, n1, n2, base, z1, long=3.4, short=2.2, p=2.05):
    """Long and short corner stones standing proud of both faces of a convex corner, 2-stud courses on the snap grid."""
    yaw = math.atan2(n2.y, n2.x)
    q = M @ frame(v[0], v[1], 0, yaw)
    sg = 1 if Vector((-math.sin(yaw), math.cos(yaw))).dot(n1) > 0 else -1
    z, k = base + 0.02, 0
    while z < z1 - 0.6:
        top = z + 1.875 if z + 1.875 < z1 - 0.1 else snap(z1 - 0.15, base)
        la, lb = (long, short) if k % 2 == 0 else (short, long)
        A.box(A.stonework, q, ((p - la) / 2, sg * (p - lb) / 2, (z + top) / 2), (la + p, lb + p, top - z),
              rng.choice(TRIM + LIME[:2]), 0.15)
        z += 2.0
        k += 1


def buttress(f, x):
    """Three stepped tiers with sloped weatherings, from below the platform to under the string course."""
    g = f @ frame(x, 0, 0)
    tiers = ((4.4, 3.9, -0.5, 6.52, 1.125, 3.0), (3.8, 3.0, 7.645, 12.27, 1.125, 2.2), (3.2, 2.2, 13.395, 16.52, 1.0, 0.6))
    for i, (wid, dep, z0, z1, rise, nxt) in enumerate(tiers):
        A.box(A.stonework, g, (0, -dep / 2, (z0 + z1) / 2), (wid, dep, z1 - z0), LIME[(i + 1) % 5], 0.15)
        prof = [(-dep, z1), (0.0, z1), (0.0, z1 + rise), (-nxt, z1 + rise)]
        extrude(A.stonework, g, prof, "x", -wid / 2, wid / 2, TRIM[i % 2])


def arch_dress(f, x, sill, spring, w, rad=2.0, glass=True, tracery=True, jamb_from=None, sill_stone=True, base=1.0):
    """Glass, a voussoir ring with a keystone, jambs, sill and simple tracery for an arched opening."""
    g = A.stonework
    half = w / 2
    if glass:
        n = 10
        pts = [(x - half, sill), (x + half, sill)] + [(x + half * math.cos(PI * i / n), spring + half * math.sin(PI * i / n)) for i in range(n + 1)]
        extrude(A.glow, f, pts, "y", 0.12, 0.24, GLOW)
    rr = half + rad / 2
    nv = max(7, round(PI * rr / 1.25))
    nv += 1 - nv % 2
    for i in range(nv + 1):
        t = PI * i / nv
        A.box(g, f, (x + math.cos(t) * rr, -0.9, spring + math.sin(t) * rr), (1.5, 1.9 + 0.24 * (i % 2), rad), rng.choice(LIME), 0.12,
              Matrix.Rotation(PI / 2 - t, 3, "Y"))
    k0, k1 = snap(spring + half - 0.1, base), snap(spring + rr + 0.6 + rad / 2, base)
    A.box(g, f, (x, -1.05, (k0 + k1) / 2), (1.9, 2.5, k1 - k0), TRIM[0], 0.15)
    A.box(A.props, f, (x, -2.4, spring + rr + 0.35), (0.6, 0.25, 0.6), GOLD)
    j0 = sill if jamb_from is None else jamb_from
    nj = max(1, round((spring - j0) / 1.7))
    hj = (spring - j0) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = rad * (1.1 if (k + (s > 0)) % 2 == 0 else 0.9)
            b0, b1 = snap(j0 + k * hj + 0.07, base), snap(j0 + (k + 1) * hj - 0.07, base)
            A.box(g, f, (x + s * (half + rad / 2), -0.9, (b0 + b1) / 2), (wd, 2.1, b1 - b0), rng.choice(LIME), 0.12)
    if sill_stone:
        A.box(g, f, (x, -1.05, sill - 0.375), (w + 2 * rad * 1.05 + 0.6, 2.4, 0.75), TRIM[1], 0.15)
    if tracery and w >= 3.8:
        top = spring + half * 0.85
        A.box(g, f, (x, -0.1, (sill + top) / 2), (0.45, 0.5, top - sill), TRIM[0])
        A.box(g, f, (x, -0.1, spring), (w, 0.4, 0.4), TRIM[0])


def lantern(m, x, y, z, s=1.0):
    """An iron lantern whose top is at z."""
    A.box(A.props, m, (x, y, z - 0.25 * s), (1.9 * s, 1.9 * s, 0.5 * s), IRON)
    A.box(A.props, m, (x, y, z + 0.25 * s), (0.9 * s, 0.9 * s, 0.5 * s), GOLD)
    A.box(A.glow, m, (x, y, z - 1.6 * s), (1.2 * s, 1.2 * s, 2.0 * s), GLOW)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.props, m, (x + sx * 0.7 * s, y + sy * 0.7 * s, z - 1.65 * s), (0.2 * s, 0.2 * s, 2.3 * s), IRON)
    A.box(A.props, m, (x, y, z - 2.9 * s), (1.6 * s, 1.6 * s, 0.35 * s), IRON)


def wall_lantern(f, x, z):
    """Bracket from a wall face with a lantern hanging off its end."""
    A.box(A.props, f, (x, -1.95, z + 0.5), (0.9, 0.6, 2.4), IRON)
    A.beam(f, (x, -1.95, z + 1.4), (x, -4.1, z + 1.4), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(f, (x, -1.95, z - 0.3), (x, -3.6, z + 1.3), 0.22, 0.22, IRON, (1, 0, 0), A.props)
    lantern(f, x, -4.1, z + 1.2, 0.8)


def banner(name, m, x, y, z, w, h, colour=NAVY):
    """A flat emblem banner (its own mesh for the guild emblem texture) on a gold-tipped iron pole."""
    g = A.cloth(name)
    extrude(g, m, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, colour)
    A.box(A.props, m, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        A.props.blob(m @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)
    A.box(A.props, m, (x, y - 0.17, z - 0.35), (w, 0.18, 0.5), GOLD)


# -- the building ----------------------------------------------------------------------------------------------------------
EDGE_OF = {}
OPEN = [  # (point on the wall line, kind, width, sill, spring, ring depth); sills and springs sit on the snap grid
    ((0, -19), "door", 5.6, 1.02, 9.77, 2.0),
    ((-17, -12), "arch", 6.5, 4.52, 12.02, 2.0), ((17, -12), "arch", 6.5, 4.52, 12.02, 2.0),
    ((-33.5, -20), "arch", 4.6, 4.02, 12.52, 1.6), ((33.5, -20), "arch", 4.6, 4.02, 12.52, 1.6),
] + [((sx * 40, y), "arch", 4.0, 5.02, 11.52, 2.0) for sx in (-1, 1) for y in (-10.5, 3.0, 16.5)] \
  + [((x, 24), "arch", 4.0, 5.02, 11.52, 2.0) for x in (-32.5, 32.5)] \
  + [((x, 24), "arch", 3.4, 11.52, 13.77, 1.6) for x in (-20, -7, 7, 20)]
for _o in OPEN:
    EDGE_OF[_o[0]] = next(i for i in range(len(OUT)) if on_seg(_o[0], OUT[i], OUT[(i + 1) % len(OUT)]))
BUTT = [(9, (40, -3.75)), (9, (40, 9.75)), (11, (-40, -3.75)), (11, (-40, 9.75)),
        (10, (26, 24)), (10, (-26, 24)), (10, (13.5, 24)), (10, (-13.5, 24))]
QUOIN_SIZE = {(-7, -19): (1.9, 1.3), (7, -19): (1.9, 1.3), (-27, -20): (2.6, 1.8), (27, -20): (2.6, 1.8),
              (-40, -20): (2.6, 1.8), (40, -20): (2.6, 1.8)}


def hole(F, o, floor):
    pt, kind, w, sill, spring, rad = o
    x = F.lx(pt)
    return (x - w / 2 - 0.15, x + w / 2 + 0.15, max(sill, floor), spring + w / 2 + 0.15)


def plinth_and_ground():
    A.use("Stone_Base")
    extrude(A.stonework, M, offset(OUT, 3.0), "z", -1.5, 0.5, LIMED[0])
    extrude(A.stonework, M, offset(OUT, 2.1), "z", -1.0, 1.15, LIMED[1])
    A.use("Stone_Walls")
    n = len(OUT)
    for i in range(n):
        F = Face(OUT[i], OUT[(i + 1) % n])
        ops = [o for o in OPEN if EDGE_OF[o[0]] == i]
        masonry(F.f, -F.L / 2, F.L / 2, 1.0 + 0.04 * (i % 2), MASON_TOP - 0.04 * (i % 2), [hole(F, o, 1.0) for o in ops],
                big=3.6, courses=(1.75, 2.0, 2.25, 2.5))
        for o in ops:
            pt, kind, w, sill, spring, rad = o
            if kind == "door":
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, glass=False, tracery=False, jamb_from=1.02, sill_stone=False)
            else:
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad)
        for bi, pt in BUTT:
            if bi == i:
                buttress(F.f, F.lx(pt))
    for i in range(n):
        a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % n]
        if turn(a, v, c) > 0:
            n1, n2 = Face(a, v).n, Face(v, c).n
            quoins(v, n1, n2, 1.0, MASON_TOP, *QUOIN_SIZE.get(v, (3.4, 2.2)))
    ring(A.stonework, OUT, 1.4, 2.5, 17.9, 18.4, LIMED)
    ring(A.stonework, OUT, -0.3, 2.1, 18.4, 19.6, TRIM)
    # the solid wing cores and the floor deck under the timber storey
    for s in (-1, 1):
        A.box(A.stonework, M, (s * 33.5, 2.0, 10.775), (12.4, 43.4, 19.15), CORE_C)
    A.box(A.stonework, M, (0, 6.0, 19.7), (53.8, 35.8, 1.3), CORE_C)


def interior():
    A.use("Stone_Base", "Body_Interior")
    # tiled floor in the hall and the vestibule
    for (x0, x1, nx), (y0, y1, ny) in (((-25, 25, 12), (-10, 22, 8)), ((-5, 5, 4), (-17, -10, 2))):
        sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                col = LIME[2] if (i + j) % 2 == 0 else LIMED[0]
                A.box(A.stonework, M, (x0 + (i + 0.5) * sx, y0 + (j + 0.5) * sy, 1.35), (sx - 0.12, sy - 0.12, 0.3), col)
    A.box(A.props, M, (0, -6.25, 1.53), (7.6, 21.0, 0.06), GOLD)
    A.box(A.props, M, (0, -6.25, 1.56), (6.4, 19.8, 0.08), RED)
    # plaster linings with the openings cut through, and the panelled wainscot
    n = len(ROOM)
    for i in range(n):
        a, b, c, z = ROOM[i - 1], ROOM[i], ROOM[(i + 1) % n], ROOM[(i + 2) % n]
        F = Face(b, c)
        holes = []
        for o in OPEN:
            ip = Vector(o[0]) - Face(OUT[EDGE_OF[o[0]]], OUT[(EDGE_OF[o[0]] + 1) % len(OUT)]).n * 2.0
            if on_seg(ip, b, c):
                holes.append(hole(F, (tuple(ip),) + o[1:], FL))
        x0, x1 = -F.L / 2, F.L / 2
        reflex_end, reflex_start = turn(b, c, z) < 0, turn(a, b, c) < 0
        holed_wall(A.body, F.f, x0, x1 - (T_L if reflex_end else 0.0), -T_L, 0.0, FL, CEIL, holes, PLASTER_IN)
        if i in (0, 4, 5, 6, 7):
            ws = x0 + (T_L + 0.3 if reflex_start else 0.3)
            we = x1 - (T_L + 0.3 if reflex_end else 0.3)
            # the cap stops below the window sills (4.52 up) so it never leaves a sliver under an opening
            holed_wall(A.body, F.f, ws, we, 0.0, 0.22, FL, 4.0, holes, OAK2)
            holed_wall(A.body, F.f, ws, we, 0.0, 0.4, 4.0, 4.4, holes, OAK)
            for k in range(int((we - ws) // 3.2)):
                px = ws + 1.6 + k * (we - ws) / int((we - ws) // 3.2)
                A.box(A.body, F.f, (px, 0.3, 2.75), (2.2, 0.16, 1.9), LIGHTWOOD)
    ring(A.body, ROOM, -0.45, 0.0, 17.2, CEIL, [TRIM[0]])
    # ceiling, beams, corner posts and pilasters
    A.box(A.body, M, (0, 6, 18.5), (50, 32, 1.0), OAK2)
    A.box(A.body, M, (0, -13.5, 18.5), (10, 7, 1.0), OAK2)
    A.box(A.body, M, (0, -10.85, 16.2), (10, 1.7, 3.4), PLASTER_IN)
    for x in (-22, -11, 0, 11, 22):
        A.box(A.body, M, (x, 6, 17.35), (1.0, 32, 1.2), OAK)
        for y, s in ((-9.8, 1), (21.8, -1)):
            A.beam(M, (x, y, 14.6), (x, y + s * 2.2, 16.85), 0.6, 0.6, OAK2, (1, 0, 0), A.body)
    for y in (4.0, 15.0):
        A.box(A.body, M, (0, y, 17.45), (50, 0.9, 0.9), OAK)
    for sx in (-1, 1):
        for y in (-9.825, 21.825):
            A.box(A.body, M, (sx * 24.825, y, 9.7), (0.75, 0.75, 16.5), OAK)
        for y in ((-2, 6, 14) if sx < 0 else (14,)):
            A.box(A.body, M, (sx * 24.8, y, 9.325), (0.8, 0.9, 15.75), OAK)
            if not (sx < 0 and y == 14):
                A.box(A.props, M, (sx * 24.2, y, 9.0), (0.5, 0.6, 0.9), IRON)
                A.box(A.glow, M, (sx * 23.95, y, 10.1), (0.5, 0.5, 1.2), GLOW)
        for x in (12, 22.5):
            A.box(A.body, M, (sx * x, -9.8, 9.7), (0.9, 0.8, 16.5), OAK)
        A.box(A.body, M, (sx * 13.5, 21.8, 9.7), (0.9, 0.8, 16.5), OAK)
    # the vestibule: timber frame round the hall side, door leaves standing open, a hanging lantern
    for s in (-1, 1):
        A.box(A.body, M, (s * 5.9, -10.0, 7.975), (2.4, 0.8, 13.05), OAK)
        A.box(A.body, M, (s * 4.6, -15.5, 6.55), (0.4, 2.8, 10.1), OAK2)
        for z in (3.5, 9.5):
            A.box(A.props, M, (s * 4.35, -15.5, z), (0.12, 2.6, 0.4), IRON)
    A.box(A.body, M, (0, -10.0, 14.8), (14.2, 0.8, 0.8), OAK)
    A.box(A.props, M, (0, -13.5, 17.6), (0.3, 0.3, 0.8), IRON)
    lantern(M, 0, -13.5, 17.2, 1.0)
    # balcony along the back wall, on posts, with a railing; the stair climbs the west wall to it
    A.box(A.body, M, (0, 18.5, 10.15), (50, 7, 0.7), OAK2)
    A.box(A.body, M, (2.5, 15.0, 9.9), (45, 0.6, 1.4), OAK)
    for x in (-18, -6, 6, 18):
        A.box(A.body, M, (x, 15.6, 5.65), (0.9, 0.9, 8.3), OAK)
        for s in (-1, 1):
            A.beam(M, (x, 15.6, 6.8), (x + s * 2.0, 15.6, 9.2), 0.5, 0.5, OAK2, (0, 1, 0), A.body)
    for k in range(19):
        x = -20 + k * 2.5
        A.box(A.body, M, (x, 15.25, 12.0), (0.7 if k in (0, 18) else 0.3, 0.3 if k not in (0, 18) else 0.7, 3.0), OAK)
    A.box(A.body, M, (2.5, 15.25, 13.7), (45, 0.5, 0.4), OAK2)
    A.box(A.body, M, (2.5, 15.25, 10.85), (45, 0.3, 0.3), OAK2)
    steps, rise, tread = 8, (10.5 - FL) / 8, 2.2
    y0 = 15.0 - steps * tread
    for k in range(steps):
        top = FL + (k + 1) * rise
        A.box(A.body, M, (-22.475, y0 + (k + 0.5) * tread, (1.25 + top) / 2), (4.95, tread, top - 1.25), OAK2 if k % 2 else LIGHTWOOD)
        A.box(A.body, M, (-19.85, y0 + (k + 0.5) * tread, top + 1.5), (0.3, 0.3, 3.0), OAK)
    A.beam(M, (-19.8, y0, FL + 0.4), (-19.8, 15.0, 10.5 + 0.4), 1.4, 0.3, OAK, (1, 0, 0), A.body)
    A.beam(M, (-19.85, y0, FL + rise + 3.1), (-19.85, 15.0, 10.5 + 3.1), 0.4, 0.45, OAK2, (1, 0, 0), A.body)
    banner("Hall", M, 0, 14.4, 9.0, 4.6, 6.0)
    # reception counter with a ledger, a bell, papers and a lamp
    c = A.piece("Counter", "Reception")
    A.box(c, M, (0, 6.75, 3.0), (16, 2.5, 3.5), OAK2)
    A.box(c, M, (0, 6.75, 4.95), (17, 3.1, 0.4), LIGHTWOOD)
    A.box(c, M, (0, 5.45, 4.6), (16.2, 0.12, 0.25), GOLD)
    for k in range(5):
        A.box(c, M, (-6.4 + k * 3.2, 5.35, 2.9), (2.5, 0.2, 2.4), OAK)
    A.box(A.props, M, (-4, 6.6, 5.25), (2.4, 1.6, 0.2), RED)
    A.box(A.props, M, (-4, 6.6, 5.4), (2.2, 1.5, 0.1), PAPER[0])
    A.tube(A.props, M, 3, 6.6, 5.15, 5.75, 0.55, 0.25, GOLD, 10)
    for k in range(4):
        A.box(A.props, M, (5.0 + k * 0.15, 6.9, 5.2 + k * 0.08), (1.4, 1.0, 0.08), PAPER[k % 4])
    A.box(A.props, M, (-7.0, 7.2, 5.45), (0.7, 0.7, 0.6), IRON)
    A.box(A.glow, M, (-7.0, 7.2, 6.25), (0.55, 0.55, 1.0), GLOW)
    # shelves of ledgers behind the counter, under the balcony
    for k in range(4):
        A.box(A.body, M, (0, 21.0, 2.2 + k * 2.0), (16, 1.0, 0.3), OAK)
        x = -7.6
        while x < 7.2:
            wd = rng.uniform(0.35, 0.7)
            bh = rng.uniform(1.1, 1.5)
            A.box(A.props, M, (x + wd / 2, 20.95, 2.35 + k * 2.0 + bh / 2), (wd - 0.06, 0.8, bh), rng.choice(BLUE + RUST + GREEN))
            x += wd + rng.uniform(0.0, 0.3)
    for s in (-1, 1):
        A.box(A.body, M, (s * 8.2, 21.0, 5.0), (0.4, 1.0, 7.0), OAK)
    # furniture: every table, seat and counter is its own mesh
    def chair(x, y, face, floor=FL):
        g = A.piece("Seat")
        T = Matrix.Rotation(face, 3, "Z")
        at = lambda dx, dy, z: (x + (T @ Vector((dx, dy, 0))).x, y + (T @ Vector((dx, dy, 0))).y, floor + z)
        A.box(g, M, at(0, 0, 1.3), (1.6, 1.6, 0.3), LIGHTWOOD, 0.0, T)
        for dx in (-0.6, 0.6):
            for dy in (-0.6, 0.6):
                A.box(g, M, at(dx, dy, 0.6), (0.25, 0.25, 1.2), OAK, 0.0, T)
            A.box(g, M, at(dx, -0.65, 2.4), (0.25, 0.25, 2.0), OAK, 0.0, T)
        A.box(g, M, at(0, -0.65, 3.0), (1.5, 0.2, 0.9), OAK2, 0.0, T)

    def round_table(x, y, r, seats, floor=FL, turn0=PI / 4):
        g = A.piece("Table")
        A.tube(g, M, x, y, floor + 2.2, floor + 2.6, r, r, LIGHTWOOD, 14)
        A.tube(g, M, x, y, floor + 0.3, floor + 2.2, 0.4, 0.4, OAK, 8)
        A.tube(g, M, x, y, floor, floor + 0.3, 1.2, 1.0, OAK2, 10)
        for dx, dy in ((-0.7, -0.4), (0.8, 0.5)):
            m = A.piece("Mug")
            A.tube(m, M, x + dx, y + dy, floor + 2.6, floor + 3.25, 0.3, 0.3, BRONZE, 8)
        for k in range(seats):
            t = turn0 + k * 2 * PI / seats
            chair(x + math.cos(t) * (r + 0.9), y + math.sin(t) * (r + 0.9), t + PI / 2, floor)

    long_ = A.piece("Table")
    A.box(long_, M, (-11.0, -2.0, 3.85), (4.0, 7.0, 0.5), LIGHTWOOD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(long_, M, (-11.0 + sx * 1.5, -2.0 + sy * 3.0, 2.6), (0.5, 0.5, 2.2), OAK)
    for sx in (-1, 1):
        g = A.piece("Seat")
        A.box(g, M, (-11.0 + sx * 3.4, -2.0, 2.6), (1.2, 6.6, 0.4), OAK2)
        for sy in (-1, 1):
            A.box(g, M, (-11.0 + sx * 3.4, -2.0 + sy * 2.8, 2.05), (0.8, 0.4, 1.1), OAK)
    for dy in (-2.2, 0.4, 2.3):
        m = A.piece("Mug")
        A.tube(m, M, -11.6 + (dy % 1.0), -2.0 + dy, 4.1, 4.75, 0.3, 0.3, BRONZE, 8)
    round_table(12.0, -3.0, 2.3, 4)
    round_table(-14.0, 10.0, 2.0, 3, turn0=PI / 2)
    # two quiet tables up on the balcony
    for x in (-4.0, 12.0):
        round_table(x, 20.1, 1.4, 2, floor=10.5, turn0=0.0)

    # the drink bar in the north east corner: counter, stools, barrels and bottles
    bar = A.piece("Counter", "Bar")
    A.box(bar, M, (20.75, 12.2, 3.0), (7.9, 2.0, 3.0), OAK2)
    A.box(bar, M, (20.7, 12.2, 4.7), (8.2, 2.6, 0.4), LIGHTWOOD)
    A.box(bar, M, (20.75, 11.12, 4.25), (7.8, 0.12, 0.22), GOLD)
    for k in range(3):
        A.box(bar, M, (18.2 + k * 2.55, 11.1, 2.8), (2.0, 0.2, 2.0), OAK)
    for x in (18.2, 20.75, 23.3):
        g = A.piece("Seat")
        A.tube(g, M, x, 9.4, FL + 2.1, FL + 2.45, 0.75, 0.75, LIGHTWOOD, 10)
        A.tube(g, M, x, 9.4, FL + 0.2, FL + 2.1, 0.22, 0.22, OAK, 8)
        A.tube(g, M, x, 9.4, FL, FL + 0.2, 0.8, 0.7, OAK2, 10)
    for k, x in enumerate((18.4, 19.6, 22.6)):
        m = A.piece("Mug")
        A.tube(m, M, x, 11.9 + 0.3 * (k % 2), 4.9, 5.55, 0.3, 0.3, BRONZE, 8)
    for x, z in ((18.6, FL), (21.4, FL), (20.0, FL + 2.4)):
        g = A.piece("Barrel")
        for z0, z1, r0, r1 in ((0.0, 1.2, 0.95, 1.2), (1.2, 2.4, 1.2, 0.95)):
            A.tube(g, M, x, 19.6, z + z0, z + z1, r0, r1, OAK2, 12)
        for zz in (0.35, 2.0):
            A.tube(g, M, x, 19.6, z + zz, z + zz + 0.18, 1.14, 1.14, IRON, 12)

    # where NPCs will stand
    for name, x, y in (("Receptionist", 0.0, 9.6), ("Barkeep", 21.0, 15.0), ("QuestHelper", 21.0, 0.5)):
        A.box(A.piece("NPC", name), M, (x, y, FL + 0.25), (0.5, 0.5, 0.5), GOLD)

    # the quest board on the east wall: backboard, cork, frame, notices in a loose grid, pins, a header with the star
    qx = 25.0
    A.box(A.props, M, (qx - 0.25, 0.5, 8.05), (0.5, 16.0, 6.4), OAK)
    A.box(A.props, M, (qx - 0.6, 0.5, 8.0), (0.2, 15.0, 5.4), CORK)
    for y, z, dy, dz in ((0.5, 10.95, 16.0, 0.5), (0.5, 5.05, 16.0, 0.5), (-7.25, 8.0, 0.5, 5.4), (8.25, 8.0, 0.5, 5.4)):
        A.box(A.props, M, (qx - 0.7, y, z), (0.4, dy, dz), OAK2)
    for i in range(6):
        for j in range(2):
            if rng.random() < 0.12:
                continue
            w, h = rng.uniform(1.5, 2.1), rng.uniform(1.6, 2.1)
            cy, cz = -5.8 + i * 2.4 + rng.uniform(-0.1, 0.1), 6.6 + j * 2.6 + rng.uniform(-0.1, 0.1)
            A.box(A.props, M, (qx - 0.775, cy, cz), (0.15, w, h), rng.choice(PAPER))
            A.box(A.props, M, (qx - 0.9, cy, cz + h / 2 - 0.3), (0.1, 0.3, 0.3), rng.choice((RED, GOLD, BLUE[0])))
            for r in range(2):
                A.box(A.props, M, (qx - 0.88, cy, cz - 0.1 - r * 0.45), (0.06, w * 0.7, 0.12), OAK)
    A.box(A.props, M, (qx - 0.4, 0.5, 12.3), (0.6, 9.0, 1.6), OAK2)
    extrude(A.props, M @ frame(qx - 0.75, 0.5, 0, PI / 2), star(0, 12.3, 0.7, 0.3, 5), "y", -0.1, 0.1, GOLD)
    for y in (-8.6, 9.6):
        A.box(A.props, M, (qx - 0.5, y, 12.0), (1.0, 0.4, 0.4), IRON)
        lantern(M, qx - 1.0, y, 11.8, 0.6)
    # a crossed sword and shield trophy high over the board, a map of the isle on the west wall
    tf = M @ frame(qx - 0.3, 0.5, 0, PI / 2)
    extrude(A.props, tf, circle(0, 15.2, 1.6, 12), "y", 0.1, 0.4, RED)
    extrude(A.props, tf, circle(0, 15.2, 0.6, 10), "y", 0.38, 0.55, GOLD)
    for s, yy in ((-1, 0.45), (1, 0.63)):
        A.box(A.props, tf, (0, yy, 15.2), (0.3, 0.1, 5.0), CAP[1], 0.0, Matrix.Rotation(s * PI / 4, 3, "Y"))
    A.box(A.props, M, (-24.7, -6.0, 7.6), (0.5, 5.4, 4.6), OAK)
    A.box(A.props, M, (-24.4, -6.0, 7.6), (0.15, 4.8, 4.0), PAPER[1])
    for i in range(3):
        for j in range(2):
            A.box(A.props, M, (-24.3, -7.5 + i * 1.5, 6.7 + j * 1.8), (0.06, rng.uniform(0.6, 1.3), rng.uniform(0.5, 1.4)), rng.choice(GREEN + BLUE[:2]))
    # two chandeliers
    for cx in (-11.0, 11.0):
        for k in range(8):
            t = 2 * PI * k / 8
            A.box(A.props, M, (cx + math.cos(t) * 2.4, 4.0 + math.sin(t) * 2.4, 13.2 + 0.06 * (k % 2)), (1.95, 0.25, 0.25), IRON, 0.0, Matrix.Rotation(t + PI / 2, 3, "Z"))
            A.box(A.glow, M, (cx + math.cos(t + PI / 8) * 2.45, 4.0 + math.sin(t + PI / 8) * 2.45, 13.75), (0.3, 0.3, 0.8), GLOW)
            if k % 2 == 0:
                A.beam(M, (cx + math.cos(t) * 2.3, 4.0 + math.sin(t) * 2.3, 13.3), (cx, 4.0, 16.0), 0.12, 0.12, IRON, (0, 0, 1), A.props)
        A.box(A.props, M, (cx, 4.0, 16.95), (0.2, 0.2, 1.9), IRON)


def upper_storey():
    A.use("Stone_Walls", "Body_Upper")
    A.upper(M, 0, 4.5, Z2, 54, 39, H2, {"f": "bwxoooxwb", "b": "wbwxwxwbw"}, PLASTERS[0], SHUT["blue"], True,
            shared="b")
    for s, cx in ((-1, -34.75), (1, 34.75)):
        side_out, side_in = ("l", "r") if s < 0 else ("r", "l")
        bays = {"f": "bob", "b": "wbw", side_out: "bwxwbwxwb"}
        A.upper(M, cx, 0.5, Z2, 15.5, 47, H2, bays, PLASTERS[2], SHUT["blue"], False)
        # the inner side only shows in front of the hall; timbering there stops short of the hall's own front beams
        A.timber(M @ frame(s * 27.0, -19.2, Z2, PI / 2 if s < 0 else -PI / 2), 7.6, H2, "xx", None, False, True, True)
    # roofs: the long hall roof, the two wing roofs with gables to the street, dormers and chimneys
    A.roofing(M, 0, 4.5, Z3, 54, 39, 22, TERRA, "x", 2.6, 1.0, PLASTERS[0])
    for s in (-1, 1):
        A.roofing(M, s * 34.75, 0.5, Z3, 15.5, 47, 17, TERRA[1:] + TERRA[:1], "y", 2.2, 1.8, PLASTERS[2])
        A.gable_front(M, s * 34.75, -23.0, Z3, 15.5, 17, 1)
        A.gable_front(M, s * 34.75, 24.0, Z3, 15.5, 17, 1, PI)
        A.dormer(M, s * 17, -10.5, Z3 + 4.0, TERRA)
    for x in (-12, 12):
        A.dormer(M, x, 20, Z3 + 4.0, TERRA, PI)
    A.use("Props")
    A.stack(M, -20, 15, Z3 + 7.5, Z3 + 27.5, 4.4)
    A.stack(M, 19, 14.5, Z3 + 8, Z3 + 24.5, 3.8)
    A.stack(M, 36, 13, Z3 + 10.5, Z3 + 20.5, 3.4)
    # bartizans on the outer front corners of the wings
    A.use("Stone_Walls")
    for s in (-1, 1):
        x, y = s * 41.6, -22.3
        A.tube(A.stonework, M, x, y, 16.6, Z2 - 0.1, 0.6, 2.6, LIMED[0], 12)
        A.tube(A.stonework, M, x, y, Z2 - 0.1, Z3 - 0.6, 2.6, 2.6, LIME[0], 12)
        A.tube(A.stonework, M, x, y, Z3 - 0.6, Z3 - 0.05, 2.9, 2.9, TRIM[0], 12)
        for k in range(3):
            t = -PI / 2 + s * (-0.6 + k * 0.9)
            A.box(A.glow, M, (x + math.cos(t) * 2.55, y + math.sin(t) * 2.55, Z2 + 6.5), (0.5, 0.5, 2.6), GLOW, 0.0,
                  Matrix.Rotation(t, 3, "Z"))
        A.cone(M, x, y, Z3 - 0.05, 3.2, 11, TEAL, 7, 16, False)
    # emblem banners on the wing fronts and either side of the door, bunting along the hall front
    for s, nm in ((-1, "West"), (1, "East")):
        banner(nm, M, s * 34.75, -24.0, Z3 - 0.8, 4.4, 10.5)
        for dx in (-2.9, 2.9):
            A.beam(M, (s * 34.75 + dx, -22.9, Z3 - 0.6), (s * 34.75 + dx, -24.3, Z3 - 0.6), 0.3, 0.3, IRON, (1, 0, 0), A.props)
        banner("Door" + nm, M, s * 10.5, -14.15, 17.4, 2.4, 8.6)
    for s in (-1, 1):
        A.bunting(M @ frame(s * 17, -14.6, 0), -9.4, 9.4, 19.9, 11)


def clock_tower():
    A.use("Stone_Tower")
    A.box(A.stonework, M, (0, -12, 35.6), (13.4, 13.4, 32.8), CORE_C)
    faces = [Face(TOWER[i], TOWER[(i + 1) % 4]) for i in range(4)]
    for i, F in enumerate(faces):
        if i != 2:
            holes = [(-1.65, 1.65, 23.87, 31.52)] if i == 0 else []
            masonry(F.f, -7, 7, 19.6 + 0.04 * (i % 2), 36.0 - 0.04 * (i % 2), holes, big=3.4, courses=(1.75, 2.0, 2.25, 2.5))
        holes = [(-1.35, 1.35, 39.97, 46.32)] if i == 2 else []
        masonry(F.f, -7, 7, 37.2 + 0.04 * (i % 2), 52.0 - 0.04 * (i % 2), holes, big=3.4, courses=(1.75, 2.0, 2.25, 2.5))
        for k in range(9):
            A.box(A.stonework, F.f, (-6.0 + k * 1.5, -1.2, 51.3), (0.8, 2.4, 1.4), TRIM[k % 2], 0.1)
    arch_dress(faces[0].f, 0, 23.87, 29.87, 3.0, 1.6, base=19.6)
    arch_dress(faces[2].f, 0, 39.97, 44.97, 2.4, 1.6, base=37.2)
    for i in range(4):
        a, v, c = TOWER[i - 1], TOWER[i], TOWER[(i + 1) % 4]
        n1, n2 = Face(a, v).n, Face(v, c).n
        if v[1] < -10:
            quoins(v, n1, n2, 19.6, 36.0, 2.2, 1.5, 2.05)
        quoins(v, n1, n2, 37.2, 52.0, 2.2, 1.5, 2.05)
    ring(A.stonework, TOWER, -0.3, 2.2, 36.0, 37.2, TRIM)
    extrude(A.stonework, M, offset(TOWER, 2.6), "z", 52.0, 53.4, TRIM[0])
    extrude(A.stonework, M, offset(TOWER, 1.7), "z", 53.4, 53.9, TRIM[1])
    # the clock on the front, star medallions on the sides
    f = faces[0].f
    extrude(A.stonework, f, circle(0, 44.0, 4.8), "y", -2.15, -1.2, TRIM[0])
    for k in range(16):
        t = 2 * PI * (k + 0.5) / 16
        A.box(A.stonework, f, (math.cos(t) * 4.75, -1.5, 44.0 + math.sin(t) * 4.75), (1.6, 1.7 + 0.2 * (k % 2), 0.95), rng.choice(LIME), 0.1,
              Matrix.Rotation(PI / 2 - t, 3, "Y"))
    extrude(A.props, f, circle(0, 44.0, 3.9), "y", -2.3, -2.05, NAVY)
    for k in range(12):
        t = 2 * PI * k / 12
        A.box(A.props, f, (math.cos(t) * 3.3, -2.38, 44.0 + math.sin(t) * 3.3), (0.35, 0.16, 0.8 if k % 3 == 0 else 0.5), GOLD, 0.0,
              Matrix.Rotation(PI / 2 - t, 3, "Y"))
    for ang, ln, y in ((PI * 0.8, 2.0, -2.37), (PI * 0.42, 3.0, -2.5)):
        A.box(A.props, f, (math.cos(ang) * ln / 2, y, 44.0 + math.sin(ang) * ln / 2), (ln, 0.12, 0.4), GOLD, 0.0, Matrix.Rotation(-ang, 3, "Y"))
    A.props.blob(f @ Vector((0, -2.6, 44.0)), 0.4, GOLD)
    for i in (1, 3):
        g = faces[i].f
        extrude(A.stonework, g, circle(0, 44.0, 2.6, 20), "y", -2.15, -1.2, NAVY)
        extrude(A.props, g, star(0, 44.0, 2.0, 0.85), "y", -2.35, -2.1, GOLD)
        for k in range(12):
            t = 2 * PI * (k + 0.5) / 12
            A.box(A.stonework, g, (math.cos(t) * 3.0, -1.45, 44.0 + math.sin(t) * 3.0), (1.5, 1.5 + 0.2 * (k % 2), 0.8), TRIM[k % 2], 0.1,
                  Matrix.Rotation(PI / 2 - t, 3, "Y"))
    # the open belfry: corner piers, an arch on each face, a frieze, the bell
    bel = [(-6.5, -18.5), (6.5, -18.5), (6.5, -5.5), (-6.5, -5.5)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(4):
                wd = 3.0 if k % 2 == 0 else 2.8
                A.box(A.stonework, M, (sx * (6.5 - wd / 2), -12 + sy * (6.5 - wd / 2), 53.9 + (k + 0.5) * 1.925), (wd, wd, 1.86), rng.choice(LIME), 0.12)
    for i in range(4):
        F = Face(bel[i], bel[(i + 1) % 4])
        for k in range(10):
            t = PI * k / 9
            A.box(A.stonework, F.f, (math.cos(t) * 4.25, 0.5, 58.4 + math.sin(t) * 4.25), (1.5, 1.2, 1.4), rng.choice(LIME), 0.1,
                  Matrix.Rotation(PI / 2 - t, 3, "Y"))
    ring(A.stonework, bel, -1.2, 0.2, 61.55, 64.3, TRIM)
    extrude(A.stonework, M, offset(bel, 2.0), "z", 64.3, 65.0, TRIM[1])
    A.box(A.props, M, (0, -12, 61.0), (12.6, 0.8, 0.8), OAK)
    A.box(A.props, M, (0, -12, 60.4), (0.4, 0.4, 0.5), IRON)
    A.tube(A.props, M, 0, -12, 56.1, 56.4, 2.3, 2.1, BRONZE, 16)
    A.tube(A.props, M, 0, -12, 56.4, 59.6, 2.1, 1.1, BRONZE, 16)
    A.tube(A.props, M, 0, -12, 59.6, 60.15, 1.1, 0.6, BRONZE, 12)
    A.props.blob(M @ Vector((0, -12, 56.5)), 0.5, IRON)
    spire(0, -12, 65.0, 9.0, 26.0)


def spire(cx, cy, z0, half0, height, rows=11, K=10):
    """A square bell-cast spire: a closed core and rows of teal copper tiles, hips and a gold finial with a weathervane."""
    def r(t):
        return 0.35 + (half0 - 0.35) * (1 - t) ** 1.35

    def zt(t):
        return z0 + height * t

    core = []
    for k in range(K + 1):
        t = k / K
        rr = max(0.2, r(t) - 0.3)
        core += [(cx + sx * rr, cy + sy * rr, zt(t)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [(4 * k + i, 4 * k + (i + 1) % 4, 4 * (k + 1) + (i + 1) % 4, 4 * (k + 1) + i) for k in range(K) for i in range(4)]
    faces += [(3, 2, 1, 0), (4 * K, 4 * K + 1, 4 * K + 2, 4 * K + 3)]
    A.add(A.roof, M, core, faces, TEALD[0])
    sides = (((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)))

    def point(n, tv, t, u, lift):
        rr = r(t) + lift
        return (cx + n[0] * rr + tv[0] * u * rr, cy + n[1] * rr + tv[1] * u * rr, zt(t) + lift * 0.45)

    for j in range(rows):
        t0, t1 = j / rows, min(1.0, (j + 1.4) / rows)
        count = max(2, round(2 * r(t0) / 2.2))
        tw = 2.0 / count
        for n, tv in sides:
            u = -1.0 - (tw / 2 if j % 2 else 0.0)
            while u < 1.0 - 0.01:
                u0, u1 = max(-1.0, u), min(1.0, u + tw)
                u += tw
                if u1 - u0 < tw * 0.3:
                    continue
                outline = [(t0, u0 + 0.02), (t0, u1 - 0.02), (t1, u1 - 0.02), (t1, u0 + 0.02)]
                lifts = (0.32, 0.32, 0.06, 0.06)
                verts = [point(n, tv, t, uu, l) for (t, uu), l in zip(outline, lifts)] + [point(n, tv, t, uu, l - 0.22) for (t, uu), l in zip(outline, lifts)]
                A.add(A.roof, M, verts, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], rng.choice(TEAL))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a = (cx + sx * (r(0) + 0.35), cy + sy * (r(0) + 0.35), zt(0) + 0.2)
        b = (cx + sx * (r(0.93) + 0.3), cy + sy * (r(0.93) + 0.3), zt(0.93) + 0.2)
        A.beam(M, a, b, 0.75, 0.75, TEALD[0], (sx, sy, 0), A.roof)
        A.props.blob(M @ Vector(a) + Vector((0, 0, 0.5)), 0.5, GOLD)
    top = zt(1.0)
    A.tube(A.props, M, cx, cy, top - 0.4, top + 1.8, 0.75, 0.45, TRIM[0], 8)
    A.props.blob(M @ Vector((cx, cy, top + 2.6)), 1.0, GOLD)
    A.box(A.props, M, (cx, cy, top + 5.6), (0.3, 0.3, 5.0), IRON)
    vf = M @ frame(cx, cy, 0, 0)
    extrude(A.props, vf, star(0, top + 6.2, 1.5, 0.6, 4), "y", -0.12, 0.12, GOLD)
    A.box(A.props, M, (cx + 0.3, cy, top + 7.6), (3.8, 0.2, 0.3), GOLD)
    extrude(A.props, vf, [(1.4, top + 7.75), (2.6, top + 7.75), (2.2, top + 8.7), (1.4, top + 8.7)], "y", -0.08, 0.08, GOLD)


def forecourt():
    A.use("Stone_Base", "Body_Upper")
    # the landing at the door and two broad steps down to the platform
    A.box(A.stonework, M, (0, -20.5, 0.45), (18, 7, 2.1), TRIM[1], 0.12)
    for k, (wd, y, top) in enumerate(((20, -25, 1.0), (22, -27, 0.5))):
        A.box(A.stonework, M, (0, y, (top - 0.6) / 2), (wd, 2.0, top + 0.6), STONES[2] if k else TRIM[0], 0.1)
    for s in (-1, 1):
        x = s * 12.1
        A.box(A.stonework, M, (x, -27.1, -0.1), (2.8, 2.6, 0.8), LIMED[0], 0.1)
        A.box(A.stonework, M, (x, -27.1, 1.85), (2.2, 2.2, 3.1), LIME[2], 0.15)
        A.box(A.stonework, M, (x, -27.1, 3.65), (2.8, 2.8, 0.5), TRIM[0], 0.12)
        A.box(A.props, M, (x, -27.1, 5.75), (0.45, 0.45, 3.7), IRON)
        lantern(M, x, -27.1, 10.4, 1.0)
        for k in range(5):
            A.props.blob(M @ Vector((x + rng.uniform(-0.8, 0.8), -27.1 + rng.uniform(-0.8, 0.8), 4.1)), rng.uniform(0.3, 0.45), rng.choice(FLOWER))
    # a little gabled canopy over the door on iron brackets, a carved name board under it
    A.use("Stone_Walls", "Body_Upper")
    A.roofing(M, 0, -22.6, 15.6, 9.0, 4.4, 2.4, TERRA, "y", 0.8, 0.6, OAK2, False)
    for s in (-1, 1):
        A.beam(M, (s * 4.2, -21.0, 12.4), (s * 4.2, -24.4, 15.3), 0.4, 0.4, IRON, (1, 0, 0), A.props)
        A.box(A.props, M, (s * 4.2, -21.15, 13.6), (0.5, 0.4, 3.0), IRON)
    # planters under the hall windows, lanterns on the walls
    A.use("Stone_Base")
    for s in (-1, 1):
        A.box(A.stonework, M, (s * 17, -15.3, 0.9), (7.4, 2.2, 2.6), LIME[3], 0.15)
        A.box(A.props, M, (s * 17, -15.3, 2.3), (6.8, 1.6, 0.3), hexc(CITY_TIMBER_DARK[0]))
        for i in range(11):
            A.props.blob(M @ Vector((s * 17 - 3.0 + i * 0.6, -15.3 + rng.uniform(-0.4, 0.4), 2.75)), rng.uniform(0.5, 0.75), rng.choice(LEAF), 0.8)
            if i % 2 == 0:
                A.props.blob(M @ Vector((s * 17 - 3.0 + i * 0.6 + 0.2, -15.6, 3.35)), 0.32, rng.choice(FLOWER))
    for i in (1, 7):
        wall_lantern(Face(OUT[i], OUT[(i + 1) % len(OUT)]).f, 0.0, 9.5)
    # a recruitment board and barrels west of the steps, benches east
    A.box(A.props, M, (-19.5, -21.5, 6.5), (10.0, 0.5, 4.6), OAK)
    A.box(A.props, M, (-19.5, -21.8, 6.5), (9.0, 0.2, 3.8), CORK)
    for k in range(5):
        A.box(A.props, M, (-23.0 + k * 1.8, -21.95, 6.6 + rng.uniform(-0.6, 0.6)), (1.4, 0.1, 1.7), rng.choice(PAPER))
    for x in (-24.8, -14.2):
        A.box(A.props, M, (x, -21.5, 4.3), (0.7, 0.7, 9.0), OAK2)
    A.gable(M, -19.5, -21.5, 8.8, 11.0, 2.6, 1.6, TERRA, 0.6, 0.4, None, 2.6, False)
    bf = M @ frame(-30.0, -24.5, 0)
    A.barrel(bf, 0, 0, 1.4, 3.4, -0.1)
    A.barrel(bf, 3.1, 0.5, 1.3, 3.2, -0.1)
    A.crate(bf, 1.5, -2.6, 2.6, -0.1)
    A.crate(bf, 1.5, -2.6, 2.0, 2.5)
    for k, x in enumerate((16.0, 22.5)):
        bf = M @ frame(x, -21.0, 0)
        A.box(A.props, bf, (0, 0, 1.7), (4.4, 1.4, 0.35), LIGHTWOOD)
        A.box(A.props, bf, (0, 0.6, 2.9), (4.4, 0.25, 1.4), LIGHTWOOD)
        for lx in (-1.7, 1.7):
            A.box(A.props, bf, (lx, 0, 0.75), (0.45, 1.2, 1.7), OAK)
            A.box(A.props, bf, (lx, 0.6, 2.2), (0.35, 0.3, 2.9), OAK)
    A.barrel(M @ frame(31.5, -24.0, 0), 0, 0, 1.4, 3.6, -0.1)
    A.crate(M @ frame(34.5, -24.5, 0), 0, 0, 2.4, -0.1)
    # behind: a log pile, crates and a water butt
    for k in range(9):
        lf = M @ frame(-6 + (k % 4) * 1.25 + (0.62 if (k // 4) % 2 else 0), 28.2, 0.55 + (k // 4) * 1.05)
        A.beam(lf, (0, -1.6, 0), (0, 1.6, 0), 1.0, 1.0, LIGHTWOOD if k % 3 else OAK2, (1, 0, 0), A.props)
    A.crate(M @ frame(5.5, 28.0, 0), 0, 0, 2.6, -0.1)
    A.crate(M @ frame(8.4, 28.3, 0), 0, 0, 2.2, -0.1)
    A.barrel(M @ frame(-20.0, 28.0, 0), 0, 0, 1.6, 3.8, -0.1)
    A.ivy(Face(OUT[11], OUT[0]).f @ frame(0, -1.3, 0), 17.0, 1.0, 3.0, 16.0, 45)
    A.ivy(Face(OUT[9], OUT[10]).f @ frame(0, -1.3, 0), 18.0, 1.0, 2.5, 13.0, 35)


def defight(passes=60, gap=0.06):
    """Same-facing faces that share a plane flicker in Roblox. Wherever two pieces still do, the smaller piece (one
    closed island of a mesh) is nudged a hair out along that face's normal so its face sits clearly in front."""
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d
    groups = [g for _, g in A.groups()]
    total, stuck, log = {}, 0, []
    for step in range(passes):
        faces, owner, size = [], {}, {}
        for gi, g in enumerate(groups):
            g.bm.verts.index_update()
            parent = list(range(len(g.bm.verts)))

            def root(i):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i
            for e in g.bm.edges:
                a, b = root(e.verts[0].index), root(e.verts[1].index)
                if a != b:
                    parent[a] = b
            for v in g.bm.verts:
                owner[(gi, v.index)] = (gi, root(v.index))
            for f in g.bm.faces:
                isl = owner[(gi, f.verts[0].index)]
                size[isl] = size.get(isl, 0.0) + f.calc_area()
                if f.calc_area() > 0.002:
                    faces.append((f, isl))
        buckets = {}
        for k, (f, isl) in enumerate(faces):
            n = f.normal
            key = (round(n.x * 40), round(n.y * 40), round(n.z * 40))
            buckets.setdefault(key + (math.floor(n.dot(f.verts[0].co) / 0.05),), []).append(k)
        move, clashes = {}, []
        for key, items in buckets.items():
            group = items + buckets.get(key[:3] + (key[3] + 1,), [])
            if len(group) < 2:
                continue
            n = faces[group[0]][0].normal.copy()
            u = n.orthogonal().normalized()
            w = n.cross(u)
            flat = []
            for k in group:
                f, isl = faces[k]
                pts = [Vector((v.co.dot(u), v.co.dot(w))) for v in f.verts]
                tris = [[pts[i] for i in t] for t in tessellate_polygon([[p.to_3d() for p in pts]])]
                lo = Vector((min(p.x for p in pts), min(p.y for p in pts)))
                hi = Vector((max(p.x for p in pts), max(p.y for p in pts)))
                flat.append((k, isl, n.dot(f.verts[0].co), tris, lo, hi, f.normal))
            for i in range(len(flat)):
                for j in range(i + 1, len(flat)):
                    A_, B_ = flat[i], flat[j]
                    if A_[1] == B_[1] or abs(A_[2] - B_[2]) > 0.025 or A_[6].dot(B_[6]) < 0.9995:
                        continue
                    if A_[4].x >= B_[5].x - 0.02 or B_[4].x >= A_[5].x - 0.02 or A_[4].y >= B_[5].y - 0.02 or B_[4].y >= A_[5].y - 0.02:
                        continue
                    if not any(intersect_tri_tri_2d(*ta, *tb) for ta in A_[3] for tb in B_[3]):
                        continue
                    small, big = (A_, B_) if size[A_[1]] <= size[B_[1]] else (B_, A_)
                    shift = big[2] - small[2] + gap
                    if shift > 0:
                        clashes.append((size[small[1]], small, big, shift))
        # one move per pair per pass, and never against a piece that is itself moving, so stacks cannot ride along together
        anchors = set()
        for _, small, big, shift in sorted(clashes, key=lambda c: c[0]):
            back = small[2] - big[2] + gap
            for isl, ref, n, sh in ((small[1], big[1], small[6], shift), (small[1], big[1], -small[6], back),
                                    (big[1], small[1], big[6], back), (big[1], small[1], -big[6], shift)):
                if total.get(isl, 0.0) + sh > 0.6 or isl in anchors or ref in move or isl in move:
                    continue
                shift = sh
                anchors.add(ref)
                asks = move.setdefault(isl, [])
                for q in asks:
                    if q[0].dot(n) > 0.999:
                        q[1] = max(q[1], shift)
                        break
                else:
                    asks.append([n.copy(), shift])
                break
            else:
                stuck += 1
                if stuck < 14:
                    fa, fb = faces[small[0]][0], faces[big[0]][0]
                    log.append(("  STUCK", groups[small[1][0]].name, groups[big[1][0]].name, round(size[small[1]], 2), round(size[big[1]], 2),
                          round(total.get(small[1], 0), 2), small[1] in anchors, big[1] in move,
                          [tuple(round(c, 2) for c in (v.co - Vector((40, 58, 148.836)))) for v in fa.verts],
                          [tuple(round(c, 2) for c in (v.co - Vector((40, 58, 148.836)))) for v in fb.verts]))
        print("defight pass", step, "clashes", len(clashes), "stuck", stuck)
        if not move:
            for line in log:
                print(*line)
            return
        log = []
        stuck = 0
        # a piece pushed both ways along one axis (same thickness as its neighbour) grows a hair instead of sliding
        verts = {}
        for gi, g in enumerate(groups):
            for v in g.bm.verts:
                isl = owner[(gi, v.index)]
                if isl in move:
                    verts.setdefault(isl, []).append(v)
        for isl, asks in move.items():
            vs = verts[isl]
            c = sum((v.co for v in vs), Vector()) / len(vs)
            done = set()
            for i, (n, sh) in enumerate(asks):
                total[isl] = total.get(isl, 0.0) + sh
                if i in done:
                    continue
                twin = next((j for j, q in enumerate(asks) if j != i and q[0].dot(n) < -0.999), None)
                if twin is None:
                    for v in vs:
                        v.co += n * sh
                else:
                    done.add(twin)
                    back = asks[twin][1]
                    for v in vs:
                        v.co += n * sh if (v.co - c).dot(n) > 0 else -n * back


plinth_and_ground()
interior()
upper_storey()
clock_tower()
forecourt()
defight()
ASSETS = [A]
publish(ASSETS, 0)
SOLIDS = None
_total, _count = 0, 0
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    assert _t < 15000, (_o.name, _t)
print(f"GUILDHALL {_count} meshes, {_total} triangles")
