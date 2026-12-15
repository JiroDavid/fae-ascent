"""Shared helpers for craft.py: the guild hall's flicker-safe pieces, made to work on whichever building is current
(globals A = the building, M = its plot frame)."""
import json
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())

PLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\plots.json"))["plots"]}

exec(open(ART + r"\city_palette.py").read(), globals())
# every wall, roof, timber and iron colour comes from the shared city palette (city_palette.py RULES)
LIME = tints(*CITY_STONE)
LIMED = tints(*CITY_STONE_DARK)
TRIM = tints(*CITY_TRIM)
GRIT = tints(*CITY_STONE_DARK)
SOOTS = tints(*CITY_STONE_DARK)
CORE_C = hexc(CITY_STONE_DARK[1])
PLASTERS = tints(*CITY_PLASTER, *CITY_PLASTER)
PLASTER_IN = hexc(CITY_PLASTER[0])
STONES = tints(*CITY_STONE)
PAVE = tints(*CITY_PAVE)
TERRA = tints(*CITY_TERRA)
TEAL = tints(*CITY_TEAL)
TEALD = tints(*CITY_TEAL_DARK)
GREENR = tints(*CITY_GREEN_ROOF)
SLATEB = GREENR
OAK = hexc(CITY_TIMBER_DARK[0])
OAK2 = hexc(CITY_TIMBER[1])
LIGHTWOOD = hexc(CITY_TIMBER[2])
TIMBER = hexc(CITY_TIMBER[0])
TIMBER_DARK = hexc(CITY_TIMBER_DARK[1])
MORTAR = hexc(CITY_STONE_DARK[1])
IRON = hexc(CITY_IRON)
METAL = IRON
NAVY = hexc(CITY_NAVY)
GOLD = hexc(CITY_GOLD)
BRONZE = hexc(CITY_GOLD)
WINE = hexc(CITY_WINE)
SHUT = {"teal": hexc(CITY_TEAL[2]), "blue": hexc(CITY_TEAL[2]), "red": hexc(CITY_WINE), "brown": hexc(CITY_TIMBER[1])}
STEEL = tints("C9CDD4", "B4B9C2", "DADDE2")
BLADE = hexc("D8DCE2")
LEATHER = tints("7A4B2A", "8C5A34", "6A3E22")
COAL = hexc("2A2624")
EMBER = hexc("FF8A2A")
WATER = hexc("4E8FB8")
WATERD = hexc("3E7AA2")
BRICK = tints(*CITY_STONE_DARK)
DIRT = tints(*CITY_PAVE[:2])
CLOTHS = tints(CITY_WINE, CITY_NAVY, CITY_TEAL[2], CITY_GOLD, CITY_NAVY)
RED = WINE
PI = math.pi
BOXF = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
FL = 1.5
T_L = 1.7
A = None
M = None
BUILT = []


class Roll:
    """A mesh group that starts a new mesh (Name2, Name3...) before the triangle limit."""
    LIMIT = 6400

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


class Bldg(City):
    def __init__(self, name):
        super().__init__(name, 1024)
        for g in (self.body, self.roof, self.glow, self.stonework, self.props):
            g.bm.free()
        self.R = {k: Roll(name + "_" + k) for k in ("Stone_Walls", "Stone_Base", "Stone_Chimney", "Body_Frame", "Body_Interior",
                                                    "Roof", "Props", "Glow")}
        self.extra, self.count = [], {}
        self.roof, self.props, self.glow = self.R["Roof"], self.R["Props"], self.R["Glow"]
        self.use("Stone_Walls", "Body_Frame")

    def use(self, stone=None, body=None):
        if stone:
            self.stonework = self.R[stone]
        if body:
            self.body = self.R[body]

    def piece(self, kind):
        n = self.count[kind] = self.count.get(kind, 0) + 1
        g = Group(f"{self.name}_{kind}_{n}")
        self.extra.append(g)
        return g

    def cloth(self, name):
        g = Group(f"{self.name}_Props_{name}_Banner")
        self.extra.append(g)
        return g

    def groups(self):
        return [(g.name, g) for r in self.R.values() for g in r.parts] + [(g.name, g) for g in self.extra]

    # guild hall versions: no two faces in one plane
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
                self.box(b, f, (x, -0.27, h * 0.55), (step, 1.0, 0.55), OAK)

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
                    self.beam(m, (cx + s * (half + 0.05), y0, z0 - 0.2), (cx + s * (half + 0.05), y1, z1 - 0.2), 0.8, 0.45 + 0.12 * (i % 2), TIMBER, (s, 0, 0), r)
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
            self.beam(m, (xw, cy, z + 0.35), (xw, cy, z + rise - 1.0), 0.6, 0.45, TIMBER, (s, 0, 0))
            self.beam(m, (xw, cy - d / 2, z), (xw, cy + d / 2, z), 0.65, 0.57, TIMBER, (s, 0, 0))
            self.beam(m, (xw, cy - d * 0.24, z + rise * 0.4), (xw, cy + d * 0.24, z + rise * 0.4), 0.5, 0.69, TIMBER, (s, 0, 0))


def start(name, pid, seed):
    global A, M
    p = PLOTS[pid]
    M = frame(p["centre"][0], p["centre"][1], p["floor"], p["yaw"])
    A = Bldg(name)
    BUILT.append(A)
    rng.seed(seed)
    return A


def W(x, y, z=0.0):
    return M @ Vector((x, y, z))


# -- geometry helpers ----------------------------------------------------------------------------------------------------
def extrude(g, m, outline, axis, a0, a1, colour):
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


def circle(cx, cz, r, n=24, a0=0.0):
    return [(cx + r * math.cos(2 * PI * i / n + a0), cz + r * math.sin(2 * PI * i / n + a0)) for i in range(n)]


def star(cx, cz, r0, r1, points=8):
    return [(cx + (r0 if i % 2 == 0 else r1) * math.cos(PI * i / points + PI / 2),
             cz + (r0 if i % 2 == 0 else r1) * math.sin(PI * i / points + PI / 2)) for i in range(2 * points)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def offset(poly, d):
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        out.append(tuple(p1 + d * (Vector((e1.y, -e1.x)) + Vector((e2.y, -e2.x)))))
    return out


def ring(g, poly, d_in, d_out, z0, z1, colours, m=None, skip=()):
    pin, pout = offset(poly, d_in), offset(poly, d_out)
    n = len(poly)
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        extrude(g, m or M, [pin[i], pin[j], pout[j], pout[i]], "z", z0, z1, colours[i % len(colours)])


def annulus(g, cx, cy, r0, r1, z0, z1, colour, n=24, m=None):
    pts = [(math.cos(2 * PI * i / n), math.sin(2 * PI * i / n)) for i in range(n)]
    verts = [(cx + c * r, cy + s * r, z) for z in (z0, z1) for r in (r0, r1) for c, s in pts]
    io, oo, it, ot = 0, n, 2 * n, 3 * n
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces += [(oo + i, oo + j, ot + j, ot + i), (io + j, io + i, it + i, it + j), (ot + i, ot + j, it + j, it + i), (io + i, io + j, oo + j, oo + i)]
    A.add(g, m or M, verts, faces, colour)


def turn(a, b, c):
    e1, e2 = (Vector(b) - Vector(a)).normalized(), (Vector(c) - Vector(b)).normalized()
    return e1.x * e2.y - e1.y * e2.x


def on_seg(p, a, b):
    p, a, b = Vector(p), Vector(a), Vector(b)
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (a + ab * t - p).length < 0.01


def snap(z, base=1.0):
    k = math.floor((z - base) / 0.25)
    return min((base + 0.25 * k + c for c in (-0.105, 0.02, 0.145, 0.27)), key=lambda v: abs(v - z))


class Face:
    """A wall along a->b of a CCW outline: local X along the wall, local -Y outward, Z up from z."""

    def __init__(self, a, b, z=0.0, m=None):
        self.a, self.b = Vector(a), Vector(b)
        d = self.b - self.a
        self.L = d.length
        self.e = d / self.L
        self.n = Vector((self.e.y, -self.e.x))
        self.mid = (self.a + self.b) / 2
        self.f = (m or M) @ frame(self.mid.x, self.mid.y, z, math.atan2(self.e.y, self.e.x))

    def lx(self, p):
        return (Vector(p) - self.mid).dot(self.e)


def holed_wall(g, f, x0, x1, y0, y1, z0, z1, holes, colour):
    zs = sorted({z0, z1} | {h[k] for h in holes for k in (2, 3) if z0 < h[k] < z1})
    for za, zb in zip(zs, zs[1:]):
        spans = [(x0, x1)]
        for hx0, hx1, hz0, hz1 in holes:
            if hz0 < zb - 1e-6 and hz1 > za + 1e-6:
                spans = [p for s0, s1 in spans for p in ((s0, min(s1, hx0)), (max(s0, hx1), s1)) if p[1] - p[0] > 0.05]
        for s0, s1 in spans:
            A.box(g, f, ((s0 + s1) / 2, (y0 + y1) / 2, (za + zb) / 2), (s1 - s0, y1 - y0, zb - za), colour)


def masonry(f, x0, x1, z0, z1, holes=(), thick=1.7, big=3.0, courses=(1.5, 1.75, 2.0, 2.25), colours=LIME, bevel=0.1, out_max=0.3):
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
            lo, hi = max(hx0, x0), min(hx1, x1)
            if hi - lo < 0.3:
                continue
            if hz1 < z + h - 0.3:
                spans.append((lo, hi, hz1, z + h))
            if hz0 > z + 0.3:
                spans.append((lo, hi, z, hz0))
        for s0, s1, q0, q1 in spans:
            x = s0 - (big * 0.5 if row % 2 else 0)
            while x < s1 - 0.05:
                w = big * rng.uniform(0.7, 1.4)
                a0, a1 = max(x, s0), min(x + w, s1)
                x += w
                if a1 - a0 < 0.4:
                    continue
                out = rng.uniform(0.0, out_max)
                A.box(g, f, ((a0 + a1) / 2, -out / 2 + 0.25 - thick / 2, (q0 + q1) / 2), (a1 - a0 - 0.14, thick + out, q1 - q0 - 0.14),
                      rng.choice(colours), bevel)
        z += h
        row += 1


def quoins(v, n1, n2, base, z1, long=3.4, short=2.2, p=2.05, colours=None):
    yaw = math.atan2(n2.y, n2.x)
    q = M @ frame(v[0], v[1], 0, yaw)
    sg = 1 if Vector((-math.sin(yaw), math.cos(yaw))).dot(n1) > 0 else -1
    z, k = base + 0.02, 0
    while z < z1 - 0.6:
        top = z + 1.875 if z + 1.875 < z1 - 0.1 else snap(z1 - 0.15, base)
        la, lb = (long, short) if k % 2 == 0 else (short, long)
        A.box(A.stonework, q, ((p - la) / 2, sg * (p - lb) / 2, (z + top) / 2), (la + p, lb + p, top - z),
              rng.choice(colours or (TRIM + LIME[:2])), 0.15)
        z += 2.0
        k += 1


def arch_dress(f, x, sill, spring, w, rad=2.0, glass=True, tracery=True, jamb_from=None, sill_stone=True, base=1.0, colours=LIME, key=None):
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
        A.box(g, f, (x + math.cos(t) * rr, -0.9, spring + math.sin(t) * rr), (1.5, 1.9 + 0.24 * (i % 2), rad), rng.choice(colours), 0.12,
              Matrix.Rotation(PI / 2 - t, 3, "Y"))
    k0, k1 = snap(spring + half - 0.1, base), snap(spring + rr + 0.6 + rad / 2, base)
    A.box(g, f, (x, -1.05, (k0 + k1) / 2), (1.9, 2.5, k1 - k0), TRIM[0], 0.15)
    A.box(A.props, f, (x, -2.4, spring + rr + 0.35), (0.6, 0.25, 0.6), key or GOLD)
    j0 = sill if jamb_from is None else jamb_from
    nj = max(1, round((spring - j0) / 1.7))
    hj = (spring - j0) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = rad * (1.1 if (k + (s > 0)) % 2 == 0 else 0.9)
            b0, b1 = snap(j0 + k * hj + 0.07, base), snap(j0 + (k + 1) * hj - 0.07, base)
            A.box(g, f, (x + s * (half + rad / 2), -0.9, (b0 + b1) / 2), (wd, 2.1, b1 - b0), rng.choice(colours), 0.12)
    if sill_stone:
        A.box(g, f, (x, -1.05, sill - 0.375), (w + 2 * rad * 1.05 + 0.6, 2.4, 0.75), TRIM[1], 0.15)
    if tracery and w >= 3.8:
        top = spring + half * 0.85
        A.box(g, f, (x, -0.1, (sill + top) / 2), (0.45, 0.5, top - sill), TRIM[0])
        A.box(g, f, (x, -0.1, spring), (w, 0.4, 0.4), TRIM[0])


def edge_of(poly, pt):
    return next(i for i in range(len(poly)) if on_seg(pt, poly[i], poly[(i + 1) % len(poly)]))


def hole(F, o, floor):
    pt, kind, w, sill, spring, rad = o
    x = F.lx(pt)
    return (x - w / 2 - 0.15, x + w / 2 + 0.15, max(sill, floor), spring + w / 2 + 0.15)


def walls(OUT, OPEN, z0, z1, colours=LIME, big=3.4, courses=(1.75, 2.0, 2.25, 2.5), edges=None, extra_holes=None, qcol=None, key=None):
    """Coursed walls round a CCW outline with every opening cut and dressed, quoins on the convex corners."""
    n = len(OUT)
    for i in range(n):
        if edges is not None and i not in edges:
            continue
        F = Face(OUT[i], OUT[(i + 1) % n])
        ops = [o for o in OPEN if edge_of(OUT, o[0]) == i]
        hl = [hole(F, o, z0) for o in ops] + list((extra_holes or {}).get(i, []))
        masonry(F.f, -F.L / 2, F.L / 2, z0 + 0.09 * (i % 2), z1 - 0.09 * (i % 2), hl, big=big, courses=courses, colours=colours)
        for o in ops:
            pt, kind, w, sill, spring, rad = o
            if kind in ("door", "open"):
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, glass=False, tracery=False, jamb_from=z0 + 0.02, sill_stone=False, base=z0, colours=colours, key=key)
            else:
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, tracery=kind == "arch", base=z0, colours=colours, key=key)
    for i in range(n):
        if edges is not None and (i not in edges or (i - 1) % n not in edges):
            continue
        a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % n]
        if turn(a, v, c) > 0:
            quoins(v, Face(a, v).n, Face(v, c).n, z0, z1, colours=qcol)


def linings(OUT, OPEN, z0, z1, colour, edges=None, inset=2.0, wains=True, skip_holes=()):
    """Plaster linings 2 inside the outline with the openings cut through, a panelled wainscot, and corner posts."""
    ROOM = offset(OUT, -inset)
    n = len(ROOM)
    for i in range(n):
        if edges is not None and i not in edges:
            continue
        F = Face(ROOM[i], ROOM[(i + 1) % n])
        Fo = Face(OUT[i], OUT[(i + 1) % n])
        holes = []
        for o in OPEN:
            if edge_of(OUT, o[0]) == i:
                ip = Vector(o[0]) - Fo.n * inset
                holes.append(hole(F, (tuple(ip),) + o[1:], z0))
        holes += list(skip_holes[i]) if skip_holes and i in skip_holes else []
        x0, x1 = -F.L / 2, F.L / 2 + T_L
        holed_wall(A.body, F.f, x0, x1, -T_L, 0.0, z0, z1, holes, colour)
        if wains:
            ws, we = x0 + 0.3, F.L / 2 - 0.3
            holed_wall(A.body, F.f, ws, we, 0.0, 0.22, z0, 4.0, holes, OAK2)
            holed_wall(A.body, F.f, ws, we, 0.0, 0.4, 4.0, 4.4, holes, OAK)
            cnt = int((we - ws) // 3.2)
            for k in range(cnt):
                px = ws + 1.6 + k * (we - ws) / cnt
                if any(h[0] - 1.2 < px < h[1] + 1.2 and h[2] < 3.8 for h in holes):
                    continue
                A.box(A.body, F.f, (px, 0.3, 2.75), (2.2, 0.16, 1.9), LIGHTWOOD)
    return ROOM


def tiles(g, x0, x1, y0, y1, size, z_top, colours, th=0.3, skip=(), pattern="check", m=None):
    nx, ny = max(1, round((x1 - x0) / size)), max(1, round((y1 - y0) / size))
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + (i + 0.5) * sx, y0 + (j + 0.5) * sy
            if any(a <= cx <= c and b <= cy <= d for a, b, c, d in skip):
                continue
            if pattern == "check":
                col = colours[(i + j) % 2]
            elif pattern == "rand":
                col = rng.choice(colours)
            else:
                col = colours[(i * 3 + j * 7) % len(colours)]
            A.box(g, m or M, (cx, cy, z_top - th / 2), (sx - 0.12, sy - 0.12, th), col)


def flags(g, x0, x1, y0, y1, z_top, colours, size=3.2, th=0.35):
    """Random-bond flagstones in running rows."""
    y, row = y0, 0
    while y < y1 - 0.2:
        h = min(size * rng.uniform(0.75, 1.1), y1 - y)
        if y1 - y - h < 1.0:
            h = y1 - y
        x = x0 - (size * 0.5 if row % 2 else 0)
        while x < x1 - 0.05:
            w = size * rng.uniform(0.8, 1.5)
            a, c = max(x, x0), min(x + w, x1)
            x += w
            if c - a < 0.5:
                continue
            A.box(g, M, ((a + c) / 2, y + h / 2, z_top - th / 2 - rng.uniform(0, 0.04)), (c - a - 0.14, h - 0.14, th), rng.choice(colours))
        y += h
        row += 1


def plinth(OUT, d1=3.0, d2=2.2, z_lo=-1.5):
    g = A.R["Stone_Base"]
    extrude(g, M, offset(OUT, d1), "z", z_lo, 0.5, LIMED[0])
    extrude(g, M, offset(OUT, d2), "z", z_lo + 0.5, 1.15, LIMED[1])


def slope_roof(m, w, run, z0, rise, colours, tile=2.6, over=0.0):
    """A single pitch in frame m: eave along local X at y=0 and z0, rising to z0 + rise at y=run."""
    r = A.roof
    rows = max(4, round(math.hypot(run, rise) / 2.2))
    half = w / 2

    def point(t):
        return run * t, z0 + rise * t + 0.6 * max(0.0, 1 - t / 0.14) ** 2

    for i in range(rows):
        y0, z0_ = point(i / rows)
        y1, z1_ = point((i + 1) / rows)
        verts = [(px, py, pz) for px in (-half + 0.2, half - 0.2) for py, pz in ((y0, z0_ - 0.55), (y1, z1_ - 0.55), (y1, z1_ - 0.2), (y0, z0_ - 0.2))]
        A.add(r, m, verts, BOXF, TIMBER_DARK)
        y2, z2 = point(min(1.0, (i + 1.4) / rows))
        along = Vector((0, y2 - y0, z2 - z0_))
        length = along.length
        u = along / length
        normal = Vector((1, 0, 0)).cross(u)
        if normal.z < 0:
            normal = -normal
        x = -half - (tile * 0.4 if i % 2 else 0)
        while x < half - 0.05:
            wide = tile * rng.uniform(0.85, 1.15)
            a, c = max(x, -half), min(x + wide, half)
            x += wide
            if c - a < 0.4:
                continue
            base = Vector(((a + c) / 2, y0, z0_))
            hw = (c - a) / 2 - 0.06
            pts = [(-hw, 0.0, 0.28), (hw, 0.0, 0.28), (hw, length, 0.02), (-hw, length, 0.02)]
            verts = [base + Vector((px, 0, 0)) + u * al + normal * off for px, al, off in pts]
            verts += [base + Vector((px, 0, 0)) + u * al + normal * (off - 0.2) for px, al, off in pts]
            A.add(r, m, verts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], rng.choice(colours))
    ye, ze = point(0)
    A.box(r, m, (0, ye + 0.1, ze - 0.35), (w, 0.35, 0.55), TIMBER)
    yt, zt = point(1)
    A.box(r, m, (0, yt - 0.3, zt + 0.1), (w, 0.9, 0.5), colours[-1])
    for s in (-1, 1):
        for i in range(rows):
            y0, z0_ = point(i / rows)
            y1, z1_ = point((i + 1) / rows)
            A.beam(m, (s * (half + 0.05), y0, z0_ - 0.2), (s * (half + 0.05), y1, z1_ - 0.2), 0.8, 0.45 + 0.07 * (i % 2), TIMBER, (s, 0, 0), r)


def lantern(m, x, y, z, s=1.0):
    A.box(A.props, m, (x, y, z - 0.25 * s), (1.9 * s, 1.9 * s, 0.5 * s), IRON)
    A.box(A.props, m, (x, y, z + 0.25 * s), (0.9 * s, 0.9 * s, 0.5 * s), GOLD)
    A.box(A.glow, m, (x, y, z - 1.6 * s), (1.2 * s, 1.2 * s, 2.0 * s), GLOW)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.props, m, (x + sx * 0.7 * s, y + sy * 0.7 * s, z - 1.65 * s), (0.2 * s, 0.2 * s, 2.3 * s), IRON)
    A.box(A.props, m, (x, y, z - 2.9 * s), (1.6 * s, 1.6 * s, 0.35 * s), IRON)


def wall_lantern(f, x, z, reach=4.1):
    A.box(A.props, f, (x, -1.95, z + 0.5), (0.9, 0.6, 2.4), IRON)
    A.beam(f, (x, -1.95, z + 1.4), (x, -reach, z + 1.4), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(f, (x, -1.95, z - 0.3), (x, -(reach - 0.5), z + 1.3), 0.22, 0.22, IRON, (1, 0, 0), A.props)
    lantern(f, x, -reach, z + 1.2, 0.8)


def banner(name, m, x, y, z, w, h, colour=NAVY):
    """A flat emblem banner (its own mesh for an emblem texture) on a gold-tipped iron pole."""
    g = A.cloth(name)
    extrude(g, m, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, colour)
    A.box(A.props, m, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        A.props.blob(m @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)
    A.box(A.props, m, (x, y - 0.17, z - 0.35), (w, 0.18, 0.5), GOLD)


def chandelier(cx, cy, z, top, r=2.4, n=8):
    for k in range(n):
        t = 2 * PI * k / n
        A.box(A.props, M, (cx + math.cos(t) * r, cy + math.sin(t) * r, z + 0.06 * (k % 2)), (2 * r * math.sin(PI / n) + 0.1, 0.25, 0.25), IRON, 0.0,
              Matrix.Rotation(t + PI / 2, 3, "Z"))
        A.box(A.glow, M, (cx + math.cos(t + PI / n) * (r + 0.05), cy + math.sin(t + PI / n) * (r + 0.05), z + 0.55), (0.3, 0.3, 0.8), GLOW)
        if k % 2 == 0:
            A.beam(M, (cx + math.cos(t) * (r - 0.1), cy + math.sin(t) * (r - 0.1), z + 0.1), (cx, cy, z + 2.8), 0.12, 0.12, IRON, (0, 0, 1), A.props)
    A.box(A.props, M, (cx, cy, (z + 2.8 + top) / 2), (0.2, 0.2, top - z - 2.8), IRON)


def npc(x, y, z=FL):
    g = A.piece("NPC")
    A.box(g, M, (x, y, z + 0.09), (0.5, 0.5, 0.08), GOLD)


def defight(passes=90, gap=0.07):
    """Same-facing faces that share a plane flicker in Roblox. Wherever two pieces still do, the smaller piece (one
    closed island of a mesh) is nudged a hair out along that face's normal so its face sits clearly in front."""
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d
    groups = [g for _, g in A.groups()]
    total, stuck, same = {}, 0, 0
    force = False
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
                    if A_[1] == B_[1] or abs(A_[2] - B_[2]) > 0.04 or A_[6].dot(B_[6]) < 0.9995:
                        continue
                    if A_[4].x >= B_[5].x - 0.02 or B_[4].x >= A_[5].x - 0.02 or A_[4].y >= B_[5].y - 0.02 or B_[4].y >= A_[5].y - 0.02:
                        continue
                    if not any(intersect_tri_tri_2d(*ta, *tb) for ta in A_[3] for tb in B_[3]):
                        continue
                    small, big = (A_, B_) if size[A_[1]] <= size[B_[1]] else (B_, A_)
                    shift = big[2] - small[2] + gap
                    if shift > 0:
                        clashes.append((size[small[1]], small, big, shift))
        anchors = set()
        for _, small, big, shift in sorted(clashes, key=lambda c: c[0]):
            back = small[2] - big[2] + gap
            for isl, ref, n, sh in ((small[1], big[1], small[6], shift), (small[1], big[1], -small[6], back),
                                    (big[1], small[1], big[6], back), (big[1], small[1], -big[6], shift)):
                if (not force and (total.get(isl, 0.0) + sh > 1.0 or isl in anchors)) or total.get(isl, 0.0) + sh > 2.0 or ref in move or isl in move:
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
        print(A.name, "defight pass", step, "clashes", len(clashes), "stuck", stuck, "force" if force else "")
        same = same + 1 if clashes and stuck == len(clashes) else 0
        if same >= 3 or step > passes * 0.6:
            force = True
        if not move and not clashes:
            return
        if not move and force:
            return
        stuck = 0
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
