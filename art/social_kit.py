"""Shared pieces for art/social.py (tavern, inn, general store): the guild hall's flicker-safe building helpers made
building-neutral, furniture with named seat, counter and NPC-marker meshes, and the de-flicker pass.
Helpers read the module globals A (the current building) and M (its plot frame); social.py sets both per building."""
import json
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
exec(open(ART + r"\city_palette.py").read(), globals())

# one city palette (city_palette.py): stone, terra tiles, timber; the shared helpers read these globals too
LIME = tints(*CITY_STONE)
LIMED = tints(*CITY_STONE_DARK)
TRIM = tints(*CITY_TRIM)
STONES = LIMED + LIME[:2]
PLASTERS = tints(*CITY_PLASTER) * 2
PLASTER_IN = hexc(CITY_PLASTER[0])
TERRA = tints(*CITY_TERRA)
TEAL = tints(*CITY_TEAL)
TEALD = tints(*CITY_TEAL_DARK)
OAK = hexc(CITY_TIMBER_DARK[0])
OAK2 = hexc(CITY_TIMBER[1])
LIGHTWOOD = hexc(CITY_TIMBER[2])
WOODS = tints(*CITY_TIMBER)
TIMBER, TIMBER_DARK = hexc(CITY_TIMBER[0]), hexc(CITY_TIMBER_DARK[1])
IRON = hexc(CITY_IRON)
GOLD = hexc(CITY_GOLD)
NAVY = hexc(CITY_NAVY)
WINE = hexc(CITY_WINE)
RED = WINE
CORE_C = hexc(CITY_STONE_DARK[1])
PAPER = tints("F4EBD6", "EFE0BE", "F7F0E0", "E9D9B5")
SILVER = tints("D8DCE0", "C4C9CF")
LINEN = tints("F1E8D6", "E8DCC4")
GOODS = tints("C0453C", "E5A83A", "4E9460", "3E72B8", "D9C27A", "9A5AAE", "E8893C", "7BA845")
GLASSB = tints("6E9C6A", "B55A3C", "D9A441", "8A6A9E", "E3E0D2")
PLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\plots.json"))["plots"]}
A = M = None


def plot_frame(pid):
    p = PLOTS[pid]
    return frame(p["centre"][0], p["centre"][1], p["floor"], p["yaw"])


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


class Bldg(City):
    def __init__(self, name):
        super().__init__(name, 1024)
        for g in (self.body, self.roof, self.glow, self.stonework, self.props):
            g.bm.free()
        self.R = {k: Roll(name + "_" + k) for k in ("Stone_Walls", "Stone_Base", "Body_Upper", "Body_Interior",
                                                     "Roof", "Props", "Glow")}
        self.extra, self.count = [], {}
        self.roof, self.props, self.glow = self.R["Roof"], self.R["Props"], self.R["Glow"]
        self.use("Stone_Walls", "Body_Upper")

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

    # the guild hall's flicker-safe versions of the shared town pieces
    def win(self, f, x, z, w=4.0, h=5.4, shutters=None, flowers=False, y=0.0):
        g, b = self.glow, self.body

        def slab(g_, cx, cz, sx, sz, front, back, colour):
            self.box(g_, f, (cx, y + (front + back) / 2, cz), (sx, back - front, sz), colour)
        slab(g, x, z, w, h, -0.25, -0.03, GLOW)
        for s in (-1, 1):
            slab(b, x + s * (w / 2 + 0.25), z, 0.55, h + 1.0, -0.825, 0.25, OAK)
        slab(b, x, z + h / 2 + 0.35, w + 1.5, 0.7, -0.95, 0.32, OAK)
        slab(b, x, z - h / 2 - 0.3, w + 1.6, 0.6, -1.175, 0.39, OAK2)
        for k in (-1, 1):
            slab(b, x + k * w / 6, z, 0.2, h, -0.395, 0.46 + 0.02 * k, OAK)
            slab(b, x, z + k * h / 6, w, 0.2, -0.43, 0.53 + 0.02 * k, OAK)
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
                self.box(b, f, (x, -0.17, h * 0.55), (step, 0.9, 0.55), OAK)
            elif kind == "v":
                for k in range(3):
                    xx = x0 + (k + 0.5) * step / 3
                    self.box(b, f, (xx, -0.12, h / 2), (0.55, 0.7, h - 2.4), OAK2)
                self.beam(f, (x0 + 0.4, -0.02, h * 0.35), (x0 + step - 0.4, -0.02, h * 0.35), 0.5, 0.84, OAK)

    def gable_front(self, m, cx, y, z, w, rise, windows=1, face=0.0):
        f = m @ frame(cx, y, z, face)
        self.beam(f, (-w * 0.3, -0.3, 0.5), (0, -0.3, rise * 0.62), 0.7, 0.5, OAK2)
        self.beam(f, (w * 0.3, -0.36, 0.5), (0, -0.36, rise * 0.62), 0.7, 0.5, OAK2)
        if windows:
            self.win(f, 0, rise * 0.27, 3.2, min(4.4, rise * 0.3), None, False, -0.2)

    def dormer(self, m, x, y, z, colours, face=0.0, ends=None):
        f = m @ frame(x, y, z, face)
        ends = ends or PLASTERS[1]
        self.box(self.body, f, (0, 2.0, 1.8), (6.2, 5.4, 5.4), ends)
        for s in (-1, 1):
            self.box(self.body, f, (s * 3.0, -0.7, 1.8), (0.7, 0.6, 5.3), OAK)
        self.win(f, 0, 2.0, 3.2, 3.4, None, False, -0.7)
        self.gable(f @ frame(0, 1.6, 0, PI / 2), 0, 0, 4.5, 5.8, 6.6, 3.6, colours, 0.9, 0.9, ends, 1.9, False)

    def roofing(self, m, cx, cy, z, w, d, rise, colours, axis="x", over=2.6, side=1.6, ends=None, solid=True):
        if axis == "x":
            self.gable(m, cx, cy, z, w, d, rise, colours, over, side, ends, 2.6, solid)
        else:
            self.gable(m @ frame(cx, cy, 0, PI / 2), 0, 0, z, d, w, rise, colours, over, side, ends, 2.6, solid)

    def gable(self, m, cx, cy, z, w, d, rise, colours, over=1.8, side=1.2, ends=None, tile=3.0, solid=True):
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
                verts = [(px, py, pz) for px in (cx - half + 0.2 + 0.06 * (s > 0), cx + half - 0.2 - 0.06 * (s > 0))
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
                    a, c = max(x, cx - half + 0.06 * (s > 0)), min(x + wide, cx + half - 0.06 * (s > 0))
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
                    self.beam(m, (cx + s * (half + 0.05), y0, z0 - 0.2), (cx + s * (half + 0.05), y1, z1 - 0.2), 0.8 + 0.1 * (q > 0), 0.45 + 0.07 * ((i + (q > 0)) % 2), TIMBER, (s, 0, 0), r)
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

    def upper(self, m, cx, cy, z0, w, d, h, bays, colour=None, shutters=None, flowers=False, brackets=True, shared=""):
        self.box(self.body, m, (cx, cy, z0 + h / 2), (w - 0.3, d - 0.3, h), colour or PLASTERS[0])
        self.dress_upper(m, cx, cy, z0, w, d, h, bays, shutters, flowers, brackets, shared)

    def dress_upper(self, m, cx, cy, z0, w, d, h, bays, shutters=None, flowers=False, brackets=True, shared=""):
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


# -- geometry helpers (guild hall) ---------------------------------------------------------------------------------------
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
    return [(cx + r * math.cos(a0 + 2 * PI * i / n), cz + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]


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


def ring(g, poly, d_in, d_out, z0, z1, colours, m=None):
    pin, pout = offset(poly, d_in), offset(poly, d_out)
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        extrude(g, m or M, [pin[i], pin[j], pout[j], pout[i]], "z", z0, z1, colours[i % len(colours)])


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


def masonry(f, x0, x1, z0, z1, holes=(), thick=1.7, big=3.0, courses=(1.5, 1.75, 2.0, 2.25), colours=None, rough=0.35):
    g = A.stonework
    colours = colours or LIME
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
                out = rng.uniform(0.0, rough)
                A.box(g, f, ((a0 + a1) / 2, -out / 2 + 0.25 - thick / 2, (q0 + q1) / 2), (a1 - a0 - 0.14, thick + out, q1 - q0 - 0.14),
                      rng.choice(colours), 0.1)
        z += h
        row += 1


def quoins(v, n1, n2, base, z1, long=3.4, short=2.2, p=2.05):
    yaw = math.atan2(n2.y, n2.x)
    q = M @ frame(v[0], v[1], 0, yaw)
    sg = 1 if Vector((-math.sin(yaw), math.cos(yaw))).dot(n1) > 0 else -1
    z, k = base + 0.02, 0
    while z < z1 - 0.6:
        top = z + 1.875 if z + 1.875 < z1 - 0.1 else snap(z1 - 0.15, base)
        la, lb = (long, short) if k % 2 == 0 else (short, long)
        A.box(A.stonework, q, ((p - la) / 2, sg * (p - lb) / 2, (z + top) / 2), (la + p, lb + p, top - z),
              rng.choice(TRIM + LIMED[:2]), 0.15)
        z += 2.0
        k += 1


def arch_dress(f, x, sill, spring, w, rad=2.0, glass=True, tracery=True, jamb_from=None, sill_stone=True, base=1.0):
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


def rect_dress(f, x, sill, top, w, door=False, base=1.0):
    """Square-headed stone opening: glass, long-and-short jambs, a lintel with a keystone, a sill and a stone cross."""
    g = A.stonework
    half = w / 2
    if not door:
        A.box(A.glow, f, (x, 0.18, (sill + top) / 2), (w, 0.12, top - sill), GLOW)
        A.box(g, f, (x, -0.1, (sill + top) / 2), (0.45, 0.5, top - sill), TRIM[0])
        A.box(g, f, (x, -0.12, sill + (top - sill) * 0.62), (w, 0.44, 0.4), TRIM[0])
        A.box(g, f, (x, -1.05, sill - 0.375), (w + 3.8, 2.4, 0.75), TRIM[1], 0.15)
    l0, l1 = snap(top + 0.08, base), snap(top + 1.75, base)
    A.box(g, f, (x, -0.95, (l0 + l1) / 2), (w + 3.6, 2.05, l1 - l0), TRIM[1], 0.12)
    A.box(g, f, (x, -1.2, (l0 + l1) / 2 + 0.1), (1.4, 2.5, l1 - l0 + 0.5), TRIM[0], 0.12)
    nj = max(1, round((top - sill) / 1.8))
    hj = (top - sill) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = 1.9 if (k + (s > 0)) % 2 == 0 else 1.4
            b0, b1 = snap(sill + k * hj + 0.07, base), snap(sill + (k + 1) * hj - 0.07, base)
            A.box(g, f, (x + s * (half + wd / 2), -0.9, (b0 + b1) / 2), (wd, 2.1, b1 - b0), rng.choice(LIMED + TRIM), 0.12)


def lantern(m, x, y, z, s=1.0):
    A.box(A.props, m, (x, y, z - 0.25 * s), (1.9 * s, 1.9 * s, 0.5 * s), IRON)
    A.box(A.props, m, (x, y, z + 0.25 * s), (0.9 * s, 0.9 * s, 0.5 * s), GOLD)
    A.box(A.glow, m, (x, y, z - 1.6 * s), (1.2 * s, 1.2 * s, 2.0 * s), GLOW)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.props, m, (x + sx * 0.7 * s, y + sy * 0.7 * s, z - 1.65 * s), (0.2 * s, 0.2 * s, 2.3 * s), IRON)
    A.box(A.props, m, (x, y, z - 2.9 * s), (1.6 * s, 1.6 * s, 0.35 * s), IRON)


def wall_lantern(f, x, z, y=-1.95):
    A.box(A.props, f, (x, y, z + 0.5), (0.9, 0.6, 2.4), IRON)
    A.beam(f, (x, y, z + 1.4), (x, y - 2.15, z + 1.4), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(f, (x, y, z - 0.3), (x, y - 1.65, z + 1.3), 0.22, 0.22, IRON, (1, 0, 0), A.props)
    lantern(f, x, y - 2.15, z + 1.2, 0.8)


def sconce(f, x, z, y=0.0):
    """A small candle sconce on an inside wall face (f local +Y into the room, from the wall face at y)."""
    A.box(A.props, f, (x, y + 0.2, z), (0.9, 0.4, 1.2), IRON)
    A.box(A.props, f, (x, y + 0.75, z + 0.35), (0.7, 0.7, 0.2), GOLD)
    A.box(A.glow, f, (x, y + 0.75, z + 0.95), (0.4, 0.4, 1.0), GLOW)


def banner(name, m, x, y, z, w, h, colour=None):
    g = A.cloth(name)
    extrude(g, m, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, colour or NAVY)
    A.box(A.props, m, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        A.props.blob(m @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)
    A.box(A.props, m, (x, y - 0.17, z - 0.35), (w, 0.18, 0.5), GOLD)


# -- walls, floors, ceilings ------------------------------------------------------------------------------------------------
def edge_of(OUT, pt):
    return next(i for i in range(len(OUT)) if on_seg(pt, OUT[i], OUT[(i + 1) % len(OUT)]))


def hole(F, o, floor=1.0):
    pt, kind, w, sill, top = o[:5]
    x = F.lx(pt)
    if kind in ("door", "arch", "small"):
        top = top + w / 2
    return (x - w / 2 - 0.15, x + w / 2 + 0.15, max(sill, floor), top + 0.15)


def stone_storey(OUT, OPEN, top, colours=None, big=3.6, courses=(1.75, 2.0, 2.25, 2.5), quoin=(3.4, 2.2), rough=0.35,
                 plinth=(2.6, 2.05), dress=None):
    """Plinth to below the platform, coursed walls with openings, quoins, a string course and a cornice."""
    A.use("Stone_Base")
    extrude(A.stonework, M, offset(OUT, plinth[0]), "z", -4.0, 0.4, LIMED[0])
    extrude(A.stonework, M, offset(OUT, plinth[1]), "z", -3.5, 0.85, LIMED[1])
    A.use("Stone_Walls")
    n = len(OUT)
    for i in range(n):
        F = Face(OUT[i], OUT[(i + 1) % n])
        ops = [o for o in OPEN if edge_of(OUT, o[0]) == i]
        holes = [hole(F, o) for o in ops]
        masonry(F.f, -F.L / 2, F.L / 2, 1.0 + 0.04 * (i % 2), top - 0.04 * (i % 2), holes, big=big, courses=courses,
                colours=colours, rough=rough)
        holed_wall(A.stonework, F.f, -F.L / 2, F.L / 2, -1.2, 0.0, 0.6, top - 0.3, [(h[0], h[1], 0.0 if h[2] < 1.2 else h[2], h[3]) for h in holes], CORE_C)
        for o in ops:
            pt, kind, w, sill, sp = o[:5]
            x = F.lx(pt)
            if dress and dress(F, o, x):
                continue
            if kind == "door":
                arch_dress(F.f, x, sill, sp, w, 2.0, glass=False, tracery=False, jamb_from=1.02, sill_stone=False)
            elif kind in ("arch", "small"):
                arch_dress(F.f, x, sill, sp, w, 2.0 if kind == "arch" else 1.6, tracery=kind == "arch")
            elif kind in ("rect", "rdoor"):
                rect_dress(F.f, x, sill, sp, w, door=kind == "rdoor")
    for i in range(n):
        a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % n]
        if turn(a, v, c) > 0:
            quoins(v, Face(a, v).n, Face(v, c).n, 1.0, top, *quoin)
    ring(A.stonework, OUT, 1.4, 2.5, top - 0.5, top, LIMED)
    ring(A.stonework, OUT, -0.3, 2.1, top, top + 1.2, TRIM)


def linings(OUT, OPEN, z0, z1, colour=None, wains=(4.0, OAK2, OAK, LIGHTWOOD), skip=()):
    """Plaster linings inside the stone walls with the openings cut through, a panelled wainscot, a crown moulding."""
    n = len(OUT)
    for i in range(n):
        F = Face(OUT[i], OUT[(i + 1) % n])
        holes = []
        for o in OPEN:
            if edge_of(OUT, o[0]) == i:
                h = hole(F, o)
                holes.append((h[0], h[1], z0 - 1 if o[1] in ("door", "rdoor") else h[2], h[3]))
        e = 0.03 * (i % 2)
        x0, x1 = -F.L / 2 + 0.4, F.L / 2 - 0.4
        holed_wall(A.body, F.f, x0, x1, 0.1, 0.7, z0 - e, z1 + e, holes, colour or PLASTER_IN)
        if wains and i not in skip:
            ws, we = -F.L / 2 + 0.95, F.L / 2 - 0.95
            top, c1, c2, c3 = wains
            low = [h for h in holes if h[2] < top + 0.4]
            holed_wall(A.body, F.f, ws, we, 0.7, 0.92, z0 + 0.25 + e, top - e, low, c1)
            holed_wall(A.body, F.f, ws, we, 0.7, 1.1, top - e, top + 0.4 + e, low, c2)
            spans = [(ws, we)]
            for h in low:
                spans = [p for s0, s1 in spans for p in ((s0, min(s1, h[0])), (max(s0, h[1]), s1)) if p[1] - p[0] > 0.05]
            for s0, s1 in spans:
                k = int((s1 - s0) // 3.2)
                for j in range(k):
                    px = s0 + (j + 0.5) * (s1 - s0) / k
                    A.box(A.body, F.f, (px, 1.0, (z0 + top) / 2 + 0.2), (2.2, 0.16, top - z0 - 1.6), c3)


def planks(regions, z_top, colours=None, width=1.3, along="x", g=None):
    """Board floor: boards run along X (or Y) in rows, staggered joints."""
    g = g or A.body
    colours = colours or WOODS
    for x0, y0, x1, y1 in regions:
        a0, a1, b0, b1 = (x0, x1, y0, y1) if along == "x" else (y0, y1, x0, x1)
        rows = max(1, round((b1 - b0) / width))
        w = (b1 - b0) / rows
        for r in range(rows):
            u = a0 - rng.uniform(0, 5)
            while u < a1 - 0.05:
                L = rng.uniform(5.0, 9.0)
                a, b = max(u, a0), min(u + L, a1)
                u += L
                if b - a < 0.6:
                    continue
                c, d = (a + b) / 2, b0 + (r + 0.5) * w
                cx, cy = (c, d) if along == "x" else (d, c)
                sx, sy = (b - a - 0.1, w - 0.1) if along == "x" else (w - 0.1, b - a - 0.1)
                A.box(g, M, (cx, cy, z_top - 0.14), (sx, sy, 0.28), rng.choice(colours))


def tiles(regions, z_top, colours, size=2.0, bond=0.5, g=None):
    g = g or A.stonework
    for x0, y0, x1, y1 in regions:
        rows = max(1, round((y1 - y0) / size))
        h = (y1 - y0) / rows
        for r in range(rows):
            u = x0 - (size * bond if r % 2 else 0)
            k = 0
            while u < x1 - 0.05:
                a, b = max(u, x0), min(u + size, x1)
                u += size
                k += 1
                if b - a < 0.4:
                    continue
                A.box(g, M, ((a + b) / 2, y0 + (r + 0.5) * h, z_top - 0.15), (b - a - 0.12, h - 0.12, 0.3), colours[(r + k) % len(colours)])


def flags(regions, z_top, colours, g=None):
    """Big irregular flagstones laid in courses of random length."""
    g = g or A.stonework
    for x0, y0, x1, y1 in regions:
        y = y0
        while y < y1 - 0.05:
            h = min(rng.uniform(2.4, 3.6), y1 - y)
            if y1 - y - h < 1.2:
                h = y1 - y
            u = x0 - rng.uniform(0, 2)
            while u < x1 - 0.05:
                L = rng.uniform(2.6, 4.6)
                a, b = max(u, x0), min(u + L, x1)
                u += L
                if b - a < 0.6:
                    continue
                A.box(g, M, ((a + b) / 2, y + h / 2, z_top - 0.15 + rng.choice((0.0, 0.02, -0.02))), (b - a - 0.16, h - 0.16, 0.3), rng.choice(colours))
            y += h


# -- furniture ---------------------------------------------------------------------------------------------------------------
def npc(x, y, z):
    g = A.piece("NPC")
    A.box(g, M, (x, y, z + 0.06), (0.5, 0.5, 0.06), GOLD)


def stool(x, y, fl, colour=None, h=2.2, r=0.85, n=10):
    g = A.piece("Seat")
    c = colour or LIGHTWOOD
    A.tube(g, M, x, y, fl + h - 0.32, fl + h, r, r, c, n)
    for k in range(3):
        t = 2 * PI * k / 3 + 0.4
        A.beam(M, (x + math.cos(t) * r * 0.55, y + math.sin(t) * r * 0.55, fl + h - 0.33), (x + math.cos(t) * r * 0.85, y + math.sin(t) * r * 0.85, fl),
               0.25, 0.25, OAK, (0, 0, 1), g)
    A.tube(g, M, x, y, fl + 0.75, fl + 0.95, r * 0.72, r * 0.72, OAK, 8)


def chair(x, y, yaw, fl, colour=None, arms=False, cushion=None, back=3.4, wide=1.9, slats=2):
    """A chair facing local -Y of its own frame (yaw turns it); seat top at fl + 2.2."""
    g = A.piece("Seat")
    f = M @ frame(x, y, fl, yaw)
    c = colour or OAK2
    d = 1.9
    A.box(g, f, (0, 0, 2.0), (wide, d, 0.4), c)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(g, f, (sx * (wide / 2 - 0.2), sy * (d / 2 - 0.2), 0.9), (0.3, 0.3, 1.8), OAK)
        A.box(g, f, (sx * (wide / 2 - 0.2), d / 2 - 0.15, 2.2 + back / 2), (0.32, 0.32, back), OAK)
        if arms:
            A.box(g, f, (sx * (wide / 2 + 0.05), 0.1, 3.3), (0.35, d - 0.1, 0.3), c)
            A.box(g, f, (sx * (wide / 2 + 0.05), -d / 2 + 0.3, 2.75), (0.3, 0.3, 0.8), OAK)
    for k in range(slats):
        A.box(g, f, (0, d / 2 - 0.15, 2.9 + k * (back - 1.0) / max(1, slats - 1)), (wide - 0.5, 0.18, 0.4), c)
    if cushion:
        A.box(g, f, (0, -0.05, 2.32), (wide - 0.3, d - 0.35, 0.24), cushion)
        A.box(g, f, (0, d / 2 - 0.45, 3.4), (wide - 0.6, 0.3, 1.6), cushion)


def bench(x, y, yaw, fl, length, back=False, colour=None, legs=OAK):
    g = A.piece("Seat")
    f = M @ frame(x, y, fl, yaw)
    c = colour or LIGHTWOOD
    A.box(g, f, (0, 0, 2.0), (length, 1.5, 0.4), c)
    for s in (-1, 1):
        A.box(g, f, (s * (length / 2 - 0.5), 0, 0.9), (0.4, 1.2, 1.8), legs)
    A.box(g, f, (0, 0.1, 0.6), (length - 1.0, 0.3, 0.3), legs)
    if back:
        A.box(g, f, (0, 0.65, 3.7), (length, 0.3, 3.0), c)
        for s in (-1, 1):
            A.box(g, f, (s * (length / 2 - 0.3), 0.65, 2.9), (0.45, 0.45, 5.8), legs)
        A.box(g, f, (0, 0.65, 5.35), (length + 0.4, 0.55, 0.3), legs)


def round_table(x, y, fl, r=2.0, h=3.3, colour=None, goods=True):
    g = A.R["Body_Interior"]
    A.tube(g, M, x, y, fl + h - 0.35, fl + h, r, r, colour or LIGHTWOOD, 14)
    A.tube(g, M, x, y, fl + 0.3, fl + h - 0.35, 0.4, 0.4, OAK, 8)
    A.tube(g, M, x, y, fl, fl + 0.3, 1.2, 1.0, OAK2, 10)
    if goods:
        tabletop(x, y, fl + h, r * 0.6)


def table(x, y, yaw, fl, w, d, h=3.3, colour=None, goods=True):
    g = A.R["Body_Interior"]
    f = M @ frame(x, y, fl, yaw)
    A.box(g, f, (0, 0, h - 0.2), (w, d, 0.4), colour or LIGHTWOOD)
    A.box(g, f, (0, 0, h - 0.6), (w - 0.9, d - 0.9, 0.4), OAK)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(g, f, (sx * (w / 2 - 0.55), sy * (d / 2 - 0.55), (h - 0.4) / 2), (0.5, 0.5, h - 0.4), OAK)
    if goods:
        for k in range(max(1, int(w // 3))):
            tabletop(x, y, fl + h, 0.6, f @ Vector((-w / 2 + (k + 0.5) * w / max(1, int(w // 3)), rng.uniform(-0.3, 0.3), 0)) - (M @ Vector((x, y, 0))))


def tabletop(x, y, z, spread, off=None):
    """Tankards, a plate and a candle on a table top at height z."""
    base = M @ Vector((x, y, 0)) + (off if off is not None else Vector())
    lx, ly = (M.inverted() @ base).xy
    for k in range(rng.choice((1, 2, 2, 3))):
        t = rng.uniform(0, 2 * PI)
        px, py = lx + math.cos(t) * spread, ly + math.sin(t) * spread
        if rng.random() < 0.6:
            A.tube(A.props, M, px, py, z, z + 0.9, 0.32, 0.3, rng.choice((LIGHTWOOD, SILVER[1], TRIM[0])), 8)
            A.box(A.props, M, (px + 0.42, py, z + 0.5), (0.18, 0.14, 0.5), OAK)
        else:
            A.tube(A.props, M, px, py, z, z + 0.12, 0.6, 0.6, TRIM[0], 10)
            A.props.blob(M @ Vector((px, py, z + 0.3)), 0.3, rng.choice((AMBER[1], RUST[1], GREEN[0])), 0.7)
    if rng.random() < 0.5:
        A.tube(A.props, M, lx, ly, z, z + 0.15, 0.3, 0.3, GOLD, 8)
        A.box(A.glow, M, (lx, ly, z + 0.55), (0.22, 0.22, 0.8), GLOW)


def rug(x, y, w, d, fl, colour, border, yaw=0.0):
    f = M @ frame(x, y, fl, yaw)
    A.box(A.props, f, (0, 0, 0.05), (w, d, 0.06), border)
    A.box(A.props, f, (0, 0, 0.1), (w - 1.0, d - 1.0, 0.06), colour)
    A.box(A.props, f, (0, 0, 0.14), (w * 0.35, d * 0.35, 0.04), border)


def shelf_unit(f, x, w, z0, h, depth=1.4, rows=4, goods="mixed", back=True):
    """Open shelves against a wall (f local: +Y into the room from the wall face), filled with goods."""
    g = A.R["Body_Interior"]
    if back:
        A.box(g, f, (x, 0.12, z0 + h / 2), (w, 0.2, h), OAK)
    for s in (-1, 1):
        A.box(g, f, (x + s * (w / 2 - 0.2), depth / 2 + 0.1, z0 + h / 2), (0.4, depth, h), OAK2)
    for r in range(rows + 1):
        zr = z0 + 0.3 + r * (h - 0.6) / rows
        A.box(g, f, (x, depth / 2 + 0.15, zr), (w - 0.8, depth - 0.1, 0.25), LIGHTWOOD)
        if r == rows:
            continue
        u = x - w / 2 + 0.6
        room = (h - 0.6) / rows - 0.5
        while u < x + w / 2 - 0.8:
            kind = goods if goods != "mixed" else rng.choice(("jar", "bottle", "box", "sack", "book", "cloth"))
            zb = zr + 0.125
            if kind == "bottle":
                wd = 0.55
                A.tube(A.props, f, u + 0.3, depth / 2 + 0.2, zb, zb + min(room, 1.3), 0.25, 0.25, rng.choice(GLASSB), 6)
                A.tube(A.props, f, u + 0.3, depth / 2 + 0.2, zb + min(room, 1.3), zb + min(room, 1.3) + 0.4, 0.1, 0.1, OAK, 5)
            elif kind == "jar":
                wd = 0.9
                A.tube(A.props, f, u + 0.45, depth / 2 + 0.2, zb, zb + min(room, 1.0), 0.4, 0.35, rng.choice(GLASSB + TRIM), 8)
                A.tube(A.props, f, u + 0.45, depth / 2 + 0.2, zb + min(room, 1.0), zb + min(room, 1.0) + 0.2, 0.3, 0.3, OAK2, 8)
            elif kind == "sack":
                wd = 1.2
                A.props.blob(f @ Vector((u + 0.6, depth / 2 + 0.2, zb + 0.55)), 0.6, rng.choice((OCHRE, CREAM, AMBER[3])), 0.9)
            elif kind == "box":
                wd = rng.uniform(0.9, 1.5)
                A.box(A.props, f, (u + wd / 2, depth / 2 + 0.2, zb + 0.4), (wd - 0.15, depth - 0.5, 0.8), rng.choice(GOODS + [LIGHTWOOD]))
            elif kind == "book":
                wd = rng.uniform(0.35, 0.6)
                bh = min(room, rng.uniform(1.0, 1.4))
                A.box(A.props, f, (u + wd / 2, depth / 2 + 0.15, zb + bh / 2), (wd - 0.06, depth - 0.5, bh), rng.choice(BLUE + RUST + GREEN))
            else:
                wd = 1.3
                for q in range(rng.randint(1, 3)):
                    A.box(A.props, f, (u + 0.65, depth / 2 + 0.2, zb + 0.18 + q * 0.32), (1.15, depth - 0.45, 0.3), rng.choice(GOODS + LINEN))
            u += wd + rng.uniform(0.05, 0.25)


def barrel_at(x, y, fl, r=1.3, h=3.2, lid=None):
    A.barrel(M @ frame(x, y, fl), 0, 0, r, h, 0.0)
    if lid:
        a0 = rng.uniform(0, 2 * math.pi)
        for i, (rr, a) in enumerate(((0.0, 0.0), (0.62, a0), (0.62, a0 + 2.1), (0.62, a0 + 4.2))):
            A.props.blob(M @ Vector((x + rr * math.cos(a), y + rr * math.sin(a), fl + h + 0.15 + (0.12 if i == 0 else 0.0))), 0.36, lid, 0.8)


def crate_at(x, y, fl, s=2.4, top=None):
    A.crate(M @ frame(x, y, fl), 0, 0, s, 0.0)
    if top:
        for i in range(4):
            A.props.blob(M @ Vector((x + (i % 2 - 0.5) * s * 0.4, y + (i // 2 - 0.5) * s * 0.4, fl + s + 0.3 + i * 0.05)), 0.4, top, 0.8)


def bed(x, y, yaw, fl, w=4.6, l=7.6, blanket=None):
    g = A.R["Body_Interior"]
    f = M @ frame(x, y, fl, yaw)
    A.box(g, f, (0, 0, 1.3), (w, l, 1.0), OAK2)
    A.box(g, f, (0, 0, 2.1), (w - 0.3, l - 0.3, 0.6), LINEN[0])
    A.box(A.props, f, (0, -0.9, 2.55), (w - 0.1, l * 0.62, 0.36), blanket or WINE)
    for s in (-1, 1):
        A.box(A.props, f, (s * w * 0.22 if w > 3.5 else 0, l / 2 - 1.1, 2.65), (w * 0.38 if w > 3.5 else w * 0.7, 1.3, 0.5), LINEN[1])
    A.box(g, f, (0, l / 2 + 0.2, 3.0), (w + 0.4, 0.5, 4.0), OAK)
    A.box(g, f, (0, l / 2 + 0.2, 5.2), (w + 0.8, 0.7, 0.4), OAK2)
    A.box(g, f, (0, -l / 2 - 0.15, 1.8), (w + 0.4, 0.4, 1.8), OAK)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(g, f, (sx * (w / 2 - 0.2), sy * (l / 2 - 0.2), 0.4), (0.5, 0.5, 0.8), OAK)


def chest(x, y, yaw, fl, w=3.2):
    f = M @ frame(x, y, fl, yaw)
    g = A.R["Body_Interior"]
    A.box(g, f, (0, 0, 1.1), (w, 1.8, 2.2), OAK2, 0.1)
    A.box(g, f, (0, 0, 2.4), (w + 0.1, 1.9, 0.4), OAK, 0.1)
    for s in (-1, 1):
        A.box(A.props, f, (s * w * 0.3, -0.97, 1.3), (0.3, 0.12, 2.0), IRON)
    A.box(A.props, f, (0, -1.0, 1.9), (0.5, 0.14, 0.5), GOLD)


def wardrobe(x, y, yaw, fl, w=4.0):
    f = M @ frame(x, y, fl, yaw)
    g = A.R["Body_Interior"]
    A.box(g, f, (0, 0, 4.0), (w, 2.0, 7.6), OAK2, 0.1)
    A.box(g, f, (0, 0, 8.0), (w + 0.5, 2.4, 0.5), OAK, 0.1)
    for s in (-1, 1):
        A.box(A.props, f, (s * w / 4, -1.06, 4.4), (w / 2 - 0.4, 0.12, 6.2), LIGHTWOOD)
        A.box(A.props, f, (s * 0.35, -1.18, 4.4), (0.2, 0.15, 0.7), GOLD)


def side_table(x, y, fl, s=1.8, candle=True):
    g = A.R["Body_Interior"]
    A.box(g, M, (x, y, fl + 2.3), (s, s, 0.3), LIGHTWOOD)
    A.box(g, M, (x, y, fl + 1.1), (s - 0.4, s - 0.4, 2.1), OAK2)
    if candle:
        A.tube(A.props, M, x, y, fl + 2.45, fl + 2.6, 0.35, 0.35, GOLD, 8)
        A.box(A.glow, M, (x, y, fl + 3.0), (0.25, 0.25, 0.8), GLOW)


def painting(f, x, z, w, h, y=0.0, colours=None):
    """A framed picture on an inner wall face (+Y into the room)."""
    A.box(A.props, f, (x, y + 0.15, z), (w, 0.3, h), GOLD if rng.random() < 0.5 else OAK)
    A.box(A.props, f, (x, y + 0.36, z), (w - 0.6, 0.12, h - 0.6), PAPER[1])
    cs = colours or [GREEN[0], BLUE[1], GREEN[2], OCHRE]
    A.box(A.props, f, (x, y + 0.45, z - h * 0.18), (w - 0.8, 0.08, h * 0.3), cs[0])
    A.box(A.props, f, (x - w * 0.15, y + 0.47, z + h * 0.08), (w * 0.3, 0.08, h * 0.25), cs[1])
    A.box(A.props, f, (x + w * 0.2, y + 0.49, z + h * 0.12), (w * 0.2, 0.08, h * 0.3), cs[2])


def chandelier(x, y, z, r=2.6, n=8, top=None):
    """A wagon-wheel chandelier, its rim at z, chains up to the beam at top."""
    for k in range(n):
        t = 2 * PI * k / n
        A.tube(A.props, M, x + math.cos(t) * r, y + math.sin(t) * r, z + 0.2, z + 0.36, 0.3, 0.3, IRON, 6)
        A.box(A.glow, M, (x + math.cos(t) * r, y + math.sin(t) * r, z + 0.88), (0.24, 0.24, 0.92), GLOW)
        if k % 2 == 0:
            A.beam(M, (x + math.cos(t) * (r - 0.1), y + math.sin(t) * (r - 0.1), z + 0.25), (x, y, z + 2.6), 0.12, 0.12, IRON, (0, 0, 1), A.props)
    # one closed ring (edge midpoints at radius r, under the cups) instead of overlapping boxes
    ring(A.props, circle(x, y, r / math.cos(PI / n), n, -PI / n), -0.175, 0.175, z - 0.175, z + 0.175, [OAK])
    for k in range(4):
        t = PI / 4 + k * PI / 2
        A.box(A.props, M, (x + math.cos(t) * r / 2, y + math.sin(t) * r / 2, z - 0.03), (r, 0.22, 0.2), OAK2, 0.0, Matrix.Rotation(t, 3, "Z"))
    A.tube(A.props, M, x, y, z - 0.26, z + 0.34, 0.5, 0.5, IRON, 8)
    if top:
        A.box(A.props, M, (x, y, (z + 2.6 + top) / 2), (0.2, 0.2, top - z - 2.6), IRON)


def inner_window(f, x, z, w, h, y):
    """Glass and frame on an inside wall face at depth y (+Y into the room) where the outside has a window."""
    # backs sink to staggered depths inside the plaster skin so no two pieces share a back plane
    def slab(cx, front, back, cz, sx, sz, c, grp=None):
        A.box(grp or A.body, f, (cx, y + (front - back) / 2, cz), (sx, front + back, sz), c)
    slab(x, 0.12, 0.05, z, w, h, GLOW, A.glow)
    for s in (-1, 1):
        slab(x + s * (w / 2 + 0.25), 0.46, 0.12, z, 0.5, h + 1.0, OAK)
    slab(x, 0.56, 0.19, z + h / 2 + 0.3, w + 1.4, 0.6, OAK)
    slab(x, 0.84, 0.26, z - h / 2 - 0.25, w + 1.6, 0.5, OAK2)
    slab(x, 0.26, 0.33, z, 0.22, h, OAK)
    slab(x, 0.36, 0.4, z + h * 0.12, w, 0.22, OAK)


def hollow_upper(cx, cy, z0, w, d, h, bays, colour, shutters, flowers, slab_lo, blockers=(), inner=0.85, shared=""):
    """A jettied half-timbered storey you can walk in: plaster skins (not a solid block), timbering and brackets outside,
    glass and frames inside wherever the outside has a window and no blocker rectangle (local x0, y0, x1, y1) is in front."""
    faces = A.faces(M, cx, cy, z0, w, d)
    for key, (f, length) in faces.items():
        e = 0.03 if key in "lr" else 0.0
        half = length / 2 - (0.5 if key in "fb" else 0.6)
        A.box(A.body, f, (0, 0.15 + inner / 2, (slab_lo - z0 + h) / 2), (2 * half, inner, z0 + h - slab_lo + 2 * e), colour)
        pattern = bays.get(key, "")
        n = len(pattern)
        for i, kind in enumerate(pattern):
            if kind not in "ws":
                continue
            step = length / n
            x = -length / 2 + (i + 0.5) * step
            ww = min(step - 2.0, 4.4 if kind == "w" else 2.8)
            tall = h * (0.46 if kind == "w" else 0.34)
            p = f @ Vector((x, 0.15 + inner + 0.3, 0))
            lp = M.inverted() @ p
            if any(b[0] - ww / 2 - 0.6 < lp.x < b[2] + ww / 2 + 0.6 and b[1] - ww / 2 - 0.6 < lp.y < b[3] + ww / 2 + 0.6 for b in blockers):
                continue
            inner_window(f, x, h * 0.57, ww, tall, 0.15 + inner)
    A.dress_upper(M, cx, cy, z0, w, d, h, bays, shutters, flowers, True, shared)


def partition(x0, y0, x1, y1, z0, z1, doors=(), colour=None, posts=3.6):
    """An inside plaster wall between rooms along X or Y with timber posts and door openings (centre, width, height)."""
    along_x = (x1 - x0) >= (y1 - y0)
    if along_x:
        f, L, t = M @ frame((x0 + x1) / 2, (y0 + y1) / 2, 0, 0), x1 - x0, y1 - y0
    else:
        f, L, t = M @ frame((x0 + x1) / 2, (y0 + y1) / 2, 0, PI / 2), y1 - y0, x1 - x0
    mid = (x0 + x1) / 2 if along_x else (y0 + y1) / 2
    holes = [(c - mid - wd / 2, c - mid + wd / 2, z0 - 1, z0 + ht) for c, wd, ht in doors]
    holed_wall(A.body, f, -L / 2, L / 2, -t / 2, t / 2, z0 - 0.3, z1, holes, colour or PLASTER_IN)
    k = max(1, round(L / posts))
    for j in range(k + 1):
        px = -L / 2 + 0.45 + j * (L - 0.9) / k
        if any(h[0] - 0.5 < px < h[1] + 0.5 for h in holes):
            continue
        for s in (-1, 1):
            A.box(A.body, f, (px, s * (t / 2 + 0.12), (z0 + z1) / 2), (0.7, 0.3, z1 - z0 - 0.1), OAK)
    for s in (-1, 1):
        A.box(A.body, f, (0, s * (t / 2 + 0.17), z0 + 3.6), (L - 0.2, 0.4, 0.5), OAK2)
    for c, wd, ht in doors:
        xc = c - mid
        for s in (-1, 1):
            A.box(A.body, f, (xc + s * (wd / 2 + 0.3), 0, z0 + ht / 2), (0.6, t + 0.6, ht), OAK)
        A.box(A.body, f, (xc, 0, z0 + ht + 0.4), (wd + 1.8, t + 0.7, 0.8), OAK)


def stair(x0, x1, ya, yb, z0, z1, steps, colours=None, rail_side=None, rail_from=3):
    """A solid straight stair between x0..x1, climbing from ya (bottom, at z0) to yb (top, z1)."""
    g = A.R["Body_Interior"]
    s = 1 if yb > ya else -1
    tread = abs(yb - ya) / steps
    rise = (z1 - z0) / steps
    for k in range(steps):
        top = z0 + (k + 1) * rise
        yc = ya + s * (k + 0.5) * tread
        A.box(g, M, ((x0 + x1) / 2, yc, (z0 - 0.3 + top - 0.25) / 2), (x1 - x0, tread, top - 0.25 - z0 + 0.3), OAK2)
        A.box(g, M, ((x0 + x1) / 2, yc - s * 0.03, top - 0.125), (x1 - x0 + 0.15, tread - 0.04, 0.25), (colours or WOODS)[k % 3])
    if rail_side is not None:
        xr = rail_side
        for k in range(rail_from, steps):
            top = z0 + (k + 1) * rise
            yc = ya + s * (k + 0.5) * tread
            A.box(g, M, (xr, yc, top + 1.6), (0.35, 0.35, 3.2), OAK)
        y_a, y_b = ya + s * (rail_from + 0.5) * tread, ya + s * (steps - 0.5) * tread
        za, zb = z0 + (rail_from + 1) * rise + 3.3, z1 + 3.3
        A.beam(M, (xr, y_a, za), (xr, y_b, zb), 0.45, 0.5, OAK2, (1, 0, 0), g)
        A.box(g, M, (xr, ya + s * (rail_from + 0.5) * tread, z0 + (rail_from + 1) * rise + 1.9), (0.8, 0.8, 3.9), OAK)


def railing(a, b, z, posts=2.4, g=None):
    g = g or A.R["Body_Interior"]
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    k = max(1, round(L / posts))
    for j in range(k + 1):
        p = a.lerp(b, j / k)
        big = j in (0, k) or j % 4 == 0
        A.box(g, M, (p.x, p.y, z + 1.75), (0.7 if big else 0.32, 0.7 if big else 0.32, 3.5), OAK)
    A.beam(M, (a.x, a.y, z + 3.6), (b.x, b.y, z + 3.6), 0.5, 0.45, OAK2, (0, 0, 1), g)
    A.beam(M, (a.x, a.y, z + 0.5), (b.x, b.y, z + 0.5), 0.35, 0.3, OAK2, (0, 0, 1), g)


def hanging(x, y, z, kind, n=5):
    """Herb bunches, hops or garlic strings hanging from z."""
    for k in range(n):
        px = x + (k - n / 2) * 0.9
        A.box(A.props, M, (px, y, z - 0.6), (0.08, 0.08, 1.2), OAK)
        col = {"hops": LEAF, "herbs": GREEN, "garlic": [CREAM, LINEN[1]], "sausage": RUST}[kind]
        for q in range(3):
            A.props.blob(M @ Vector((px + rng.uniform(-0.15, 0.15), y, z - 1.3 - q * 0.5)), rng.uniform(0.3, 0.42), rng.choice(col), 1.2)


# -- de-flicker -------------------------------------------------------------------------------------------------------------
def defight(groups, passes=90, gap=0.06):
    """Same-facing faces that share a plane flicker in Roblox. Wherever two pieces still do, the smaller piece (one
    closed island of a mesh) is nudged a hair out along that face's normal so its face sits clearly in front."""
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d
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
                lo = Vector((min(p.x for p in pts), min(p.y for p in pts)))
                hi = Vector((max(p.x for p in pts), max(p.y for p in pts)))
                flat.append([k, isl, n.dot(f.verts[0].co), pts, lo, hi, f.normal])
            flat.sort(key=lambda q: q[4].x)
            for i in range(len(flat)):
                A_ = flat[i]
                for j in range(i + 1, len(flat)):
                    B_ = flat[j]
                    if B_[4].x >= A_[5].x - 0.02:
                        break
                    if A_[1] == B_[1] or abs(A_[2] - B_[2]) > 0.035 or A_[6].dot(B_[6]) < 0.9995:
                        continue
                    if A_[4].y >= B_[5].y - 0.02 or B_[4].y >= A_[5].y - 0.02:
                        continue
                    ta = [[A_[3][q] for q in t] for t in tessellate_polygon([[p.to_3d() for p in A_[3]]])]
                    tb = [[B_[3][q] for q in t] for t in tessellate_polygon([[p.to_3d() for p in B_[3]]])]
                    if not any(intersect_tri_tri_2d(*x, *y) for x in ta for y in tb):
                        continue
                    small, big = (A_, B_) if size[A_[1]] <= size[B_[1]] else (B_, A_)
                    shift = big[2] - small[2] + gap
                    if shift > 0:
                        clashes.append((size[small[1]], small, big, shift))
        anchors, shrink = set(), {}
        for _, small, big, shift in sorted(clashes, key=lambda c: c[0]):
            back = small[2] - big[2] + gap
            for isl, ref, n, sh in ((small[1], big[1], small[6], shift), (small[1], big[1], -small[6], back),
                                    (big[1], small[1], big[6], back), (big[1], small[1], -big[6], shift)):
                if isl in move or (step < passes - 4 and (total.get(isl, 0.0) + sh > 0.6 or isl in anchors or ref in move)):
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
                f_ = faces[small[0]][0]
                shrink.setdefault(small[1], (f_.normal.copy(), f_.normal.dot(f_.verts[0].co)))
                if stuck < 14:
                    fa = faces[small[0]][0]
                    log.append(("  STUCK", groups[small[1][0]].name, groups[big[1][0]].name, round(size[small[1]], 2), round(size[big[1]], 2),
                                [tuple(round(c, 2) for c in v.co) for v in fa.verts]))
        print("defight pass", step, "clashes", len(clashes), "stuck", stuck)
        if not move and not shrink:
            for line in log:
                print(*line)
            return
        log = []
        stuck = 0
        verts = {}
        for gi, g in enumerate(groups):
            for v in g.bm.verts:
                isl = owner[(gi, v.index)]
                if isl in move or isl in shrink:
                    verts.setdefault(isl, []).append(v)
        # pieces that cannot slide (pinned between neighbours): shrink them about their centre so the clashing face
        # pulls a hair off the shared plane
        for isl, (n, d) in shrink.items():
            if isl in move:
                continue
            vs = verts[isl]
            c = sum((v.co for v in vs), Vector()) / len(vs)
            dist = abs(n.dot(c) - d)
            if dist < 0.15:
                for v in vs:
                    v.co -= n * 0.07
                continue
            f = max(0.85, 1 - 0.07 / dist)
            for v in vs:
                v.co = c + (v.co - c) * f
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
