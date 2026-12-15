"""Helpers for the civic set (civic.py): the guild hall's flicker-free stone pieces, made to work for any building.
Every helper draws into the current building A in its plot frame M (civic.py sets both before each building).
Furniture pieces are their own meshes so game code can find them: <Bldg>_Seat_<n>, <Bldg>_Counter_<n>, <Bldg>_NPC_<n>."""
import math

PI = math.pi
exec(open(ART + r"\city_palette.py").read(), globals())
# every colour comes from the shared city palette (Jiro 2026-12-15): one stone, one tile, one timber for the whole city
LIME = tints(*CITY_STONE)
LIMED = tints(*CITY_STONE_DARK)
TRIM = tints(*CITY_TRIM)
CORE_C = hexc(CITY_STONE_DARK[1])
PLASTER_IN = hexc(CITY_PLASTER[0])
PLASTERS = tints(*CITY_PLASTER)
STONES = tints(*CITY_STONE_DARK, *CITY_STONE[:2])
NAVY = hexc(CITY_NAVY)
NAVY2 = hexc(CITY_NAVY)
GOLD = hexc(CITY_GOLD)
BRONZE = hexc(CITY_GOLD)
IRON = hexc(CITY_IRON)
RED = hexc(CITY_WINE)
VELVET = hexc(CITY_WINE)
OAK = hexc(CITY_TIMBER_DARK[0])
OAK2 = hexc(CITY_TIMBER[1])
LIGHTWOOD = hexc(CITY_TIMBER[2])
TIMBER = hexc(CITY_TIMBER[0])
TIMBER_DARK = hexc(CITY_TIMBER_DARK[1])
CORK = hexc(CITY_TIMBER[2])
TERRA = tints(*CITY_TERRA)
TEAL = tints(*CITY_TEAL)
TEAL_DARK = tints(*CITY_TEAL_DARK)
GREEN_ROOF = tints(*CITY_GREEN_ROOF)
PAPER = tints(*CITY_TRIM, *CITY_PLASTER)
SOIL = hexc(CITY_TIMBER_DARK[1])
STEEL = tints(CITY_IRON, "4A4542", "57514D")
BOOKS = tints(CITY_NAVY, CITY_WINE, *CITY_TIMBER, CITY_GOLD, CITY_TEAL_DARK[0], CITY_GREEN_ROOF[2])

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
    def __init__(self, prefix, rolls):
        super().__init__(prefix, 1024)
        for g in (self.body, self.roof, self.glow, self.stonework, self.props):
            g.bm.free()
        self.prefix = prefix
        self.R = {k: Roll(prefix + "_" + k) for k in tuple(rolls) + ("Roof", "Props", "Glow")}
        self.extra, self.count = [], {}
        self.roof, self.props, self.glow = self.R["Roof"], self.R["Props"], self.R["Glow"]
        self.stonework = next(self.R[k] for k in rolls if k.startswith("Stone"))
        self.body = next(self.R[k] for k in rolls if k.startswith("Body"))

    def use(self, stone=None, body=None):
        if stone:
            self.stonework = self.R[stone]
        if body:
            self.body = self.R[body]

    def cloth(self, name):
        g = Group(f"{self.prefix}_Props_{name}_Banner")
        self.extra.append(g)
        return g

    def piece(self, kind):
        n = self.count.get(kind, 0) + 1
        self.count[kind] = n
        g = Group(f"{self.prefix}_{kind}_{n}")
        self.extra.append(g)
        return g

    def groups(self):
        return [(g.name, g) for r in self.R.values() for g in r.parts] + [(g.name, g) for g in self.extra]

    def gable(self, m, cx, cy, z, w, d, rise, colours, over=1.8, side=1.2, ends=CREAM, tile=3.0, solid=True):
        """parts.Asset.gable with the barge boards and end walls at staggered depths."""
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
            verts = [(xw - s * 0.8, y, pz) for y, pz in clean] + [(xw, y, pz) for y, pz in clean]
            faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            self.add(b, m, verts, faces, ends)


# -- geometry helpers ----------------------------------------------------------------------------------------------------
def _m(m):
    return M if m is None else m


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


def circle(cx, cz, r, n=24, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * PI * i / n), cz + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]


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


def ring(g, poly, d_in, d_out, z0, z1, colours, m=None, stagger=0.0):
    """A mitred band round an outline (string courses, cornices): one quad prism per edge, so nothing overlaps."""
    pin, pout = offset(poly, d_in), offset(poly, d_out)
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        dz = stagger * (i % 2 if n % 2 == 0 else i % 3)
        extrude(g, _m(m), [pin[i], pin[j], pout[j], pout[i]], "z", z0 - dz, z1 - dz, colours[i % len(colours)])


def turn(a, b, c):
    e1, e2 = (Vector(b) - Vector(a)).normalized(), (Vector(c) - Vector(b)).normalized()
    return e1.x * e2.y - e1.y * e2.x


def on_seg(p, a, b):
    p, a, b = Vector(p), Vector(a), Vector(b)
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (a + ab * t - p).length < 0.01


def snap(z, base=1.0):
    """Masonry joints sit at base + 0.25k (+-0.07); other flat faces in a wall go to 0.02 or 0.145 past a quarter."""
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
        self.f = _m(m) @ frame(self.mid.x, self.mid.y, z, math.atan2(self.e.y, self.e.x))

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


def masonry(f, x0, x1, z0, z1, holes=(), thick=1.7, big=3.0, courses=(1.5, 1.75, 2.0, 2.25), colours=None, bevel=0.0, rusticate=0.0):
    """Coursed blocks as deep as `thick`, joints staggered, each opening cut exactly. rusticate > 0 pushes alternate
    courses out (banded rustication)."""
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
        band = rusticate if row % 2 == 0 else 0.0
        for s0, s1, q0, q1 in spans:
            x = s0 - (big * 0.5 if row % 2 else 0)
            while x < s1 - 0.05:
                w = big * rng.uniform(0.7, 1.4)
                a0, a1 = max(x, s0), min(x + w, s1)
                x += w
                if a1 - a0 < 0.4:
                    continue
                out = band + rng.uniform(0.0, 0.3 if not rusticate else 0.12)
                A.box(g, f, ((a0 + a1) / 2, -out / 2 + 0.25 - thick / 2, (q0 + q1) / 2), (a1 - a0 - 0.14, thick + out, q1 - q0 - 0.14),
                      rng.choice(colours), bevel)
        z += h
        row += 1


def quoins(v, n1, n2, base, z1, long=3.4, short=2.2, p=2.05, colours=None):
    """Long and short corner stones standing proud of both faces of a convex corner."""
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


def arch_dress(f, x, sill, spring, w, rad=2.0, glass=True, tracery=True, jamb_from=None, sill_stone=True, base=1.0, key=GOLD):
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
    if key:
        A.box(A.props, f, (x, -2.4, spring + rr + 0.35), (0.6, 0.25, 0.6), key)
    j0 = sill if jamb_from is None else jamb_from
    nj = max(1, round((spring - j0) / 1.7))
    hj = (spring - j0) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = rad * (1.1 if (k + (s > 0)) % 2 == 0 else 0.9)
            b0, b1 = snap(j0 + k * hj + 0.07, base), snap(j0 + (k + 1) * hj - 0.07, base)
            A.box(g, f, (x + s * (half + rad / 2), -1.0, (b0 + b1) / 2), (wd, 2.0, b1 - b0), rng.choice(LIME), 0.12)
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


def wall_lantern(f, x, z, reach=4.1):
    """Bracket from a wall face with a lantern hanging off its end."""
    A.box(A.props, f, (x, -1.95, z + 0.5), (0.9, 0.6, 2.4), IRON)
    A.beam(f, (x, -1.95, z + 1.4), (x, -reach, z + 1.4), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(f, (x, -1.95, z - 0.3), (x, -reach + 0.5, z + 1.3), 0.22, 0.22, IRON, (1, 0, 0), A.props)
    lantern(f, x, -reach, z + 1.2, 0.8)


def lamp_post(m, x, y, top=10.4, base=0.0):
    """A stone pedestal with an iron post, two arms and lanterns (street asset library #9)."""
    A.box(A.stonework, m, (x, y, base + 0.3), (2.6, 2.6, 1.0), LIMED[0], 0.1)
    A.box(A.stonework, m, (x, y, base + 1.65), (1.9, 1.9, 1.7), LIME[2], 0.12)
    A.box(A.props, m, (x, y, base + 2.75), (2.3, 2.3, 0.5), TRIM[0])
    A.tube(A.props, m, x, y, base + 3.0, top - 1.2, 0.3, 0.22, IRON, 8)
    A.props.blob(m @ Vector((x, y, top - 1.0)), 0.4, GOLD)
    for s in (-1, 1):
        A.box(A.props, m, (x + s * 1.0, y, top - 0.4), (2.2, 0.25, 0.25), IRON)
        lantern(m, x + s * 2.0, y, top - 0.2, 0.7)


def banner(name, m, x, y, z, w, h, colour=NAVY, trim=GOLD):
    """A flat emblem banner (its own mesh for an emblem texture later) on a gold-tipped iron pole."""
    g = A.cloth(name)
    extrude(g, m, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, colour)
    A.box(A.props, m, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        A.props.blob(m @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)
    A.box(A.props, m, (x, y - 0.17, z - 0.35), (w, 0.18, 0.5), trim)


def planter(m, x, y, w, d, h=2.4, base=0.0, colour=None):
    """A limestone trough of soil, leaves and flowers (street asset library #6)."""
    A.box(A.stonework, m, (x, y, base + h / 2 - 0.2), (w, d, h + 0.4), colour or LIME[3], 0.15)
    A.box(A.stonework, m, (x, y, base + h + 0.1), (w + 0.5, d + 0.5, 0.4), TRIM[1], 0.1)
    A.box(A.props, m, (x, y, base + h + 0.25), (w - 0.6, d - 0.6, 0.3), SOIL)
    n = max(3, int(w / 0.7))
    for i in range(n):
        px = x - w / 2 + 0.6 + i * (w - 1.2) / max(1, n - 1)
        for j in range(max(1, int(d / 1.6))):
            py = y - d / 2 + 0.8 + j * 1.4 + rng.uniform(-0.3, 0.3)
            A.props.blob(m @ Vector((px, py, base + h + 0.75)), rng.uniform(0.5, 0.75), rng.choice(LEAF), 0.8)
            if (i + j) % 2 == 0:
                A.props.blob(m @ Vector((px + 0.2, py - 0.2, base + h + 1.3)), 0.32, rng.choice(FLOWER))


def balustrade(g, m, a, b, z, h=3.0, step=1.3, colour=None):
    """Base rail, turned balusters and a top rail from a to b (local x, y) with its foot at z."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    u = d / L
    yaw = math.atan2(u.y, u.x)
    f = _m(m) @ frame(a.x, a.y, 0, yaw)
    A.box(g, f, (L / 2, 0, z + 0.3), (L, 1.1, 0.6), colour or TRIM[1])
    A.box(g, f, (L / 2, 0, z + h - 0.3), (L + 0.2, 1.3, 0.6), colour or TRIM[0])
    n = max(1, int(L / step))
    for i in range(n):
        x = (i + 0.5) * L / n
        A.tube(g, f, x, 0, z + 0.6, z + 1.2, 0.25, 0.42, TRIM[0], 8)
        A.tube(g, f, x, 0, z + 1.2, z + h - 0.6, 0.42, 0.2, TRIM[0], 8)


def column(m, x, y, z0, z1, r=1.1, colour=None, fluted=True, capital=GOLD):
    """A round limestone column: square plinth, moulded base, a slightly tapering shaft, a gold-ringed capital and abacus."""
    g = A.stonework
    A.box(g, m, (x, y, z0 + 0.4), (r * 2.8, r * 2.8, 0.8), LIMED[0], 0.1)
    A.tube(g, m, x, y, z0 + 0.8, z0 + 1.3, r * 1.35, r * 1.25, TRIM[0], 16)
    A.tube(g, m, x, y, z0 + 1.3, z0 + 1.6, r * 1.15, r * 1.05, TRIM[1], 16)
    top = z1 - 1.6
    A.tube(g, m, x, y, z0 + 1.6, top, r, r * 0.88, colour or LIME[2], 16 if fluted else 12)
    if fluted:
        for k in range(8):
            t = 2 * PI * (k + 0.5) / 8
            A.box(A.props, m, (x + math.cos(t) * r * 0.93, y + math.sin(t) * r * 0.93, (z0 + 1.9 + top - 0.3) / 2),
                  (0.16, 0.16, top - z0 - 2.2), TRIM[1], 0.0, Matrix.Rotation(t, 3, "Z"))
    A.tube(A.props, m, x, y, top, top + 0.3, r * 0.98, r * 0.98, capital, 16)
    A.tube(g, m, x, y, top + 0.3, top + 0.9, r * 0.95, r * 1.4, TRIM[0], 16)
    A.box(g, m, (x, y, top + 1.25), (r * 3.0, r * 3.0, 0.7), TRIM[1], 0.1)


def chair(m, x, y, face, fl, cushion=VELVET, wood=OAK2, high=False):
    """A chair as its own Seat mesh: seat top 2.2 above the floor fl, back away from `face` (the way the sitter looks)."""
    g = A.piece("Seat")
    f = _m(m) @ frame(x, y, fl, face)
    A.box(g, f, (0, 0, 1.9), (2.0, 2.0, 0.3), wood)
    A.box(g, f, (0, 0, 2.1), (1.7, 1.7, 0.1), cushion)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(g, f, (sx * 0.8, sy * 0.8, 0.915), (0.3, 0.3, 1.67), wood)
    back = 3.4 if high else 2.4
    for sx in (-0.8, 0.8):
        A.box(g, f, (sx, 0.85, 2.0 + back / 2), (0.32, 0.32, back), wood)
    A.box(g, f, (0, 0.87, 2.05 + back - 0.4), (1.7, 0.24, 0.6), wood)
    A.box(g, f, (0, 0.72, 2.05 + back * 0.45), (1.2, 0.2, back * 0.55), cushion)
    if high:
        A.props.blob(f @ Vector((0, 0.85, 2.05 + back + 0.25)), 0.35, GOLD)
    return g


def bench(m, x, y, face, fl, length=6.0, wood=LIGHTWOOD, back=True, stone=False):
    """A bench as its own Seat mesh, seat top 2.2 above the floor."""
    g = A.piece("Seat")
    f = _m(m) @ frame(x, y, fl, face)
    if stone:
        for s in (-1, 1):
            A.box(g, f, (s * (length / 2 - 0.6), 0, 0.85), (1.1, 1.9, 1.7), LIME[2], 0.1)
            A.box(g, f, (s * (length / 2 - 0.25), 0.55, 2.7), (0.6, 0.6, 1.6), LIME[0])
    else:
        for s in (-1, 1):
            A.box(g, f, (s * (length / 2 - 0.5), 0, 0.99), (0.45, 1.6, 1.82), OAK)
    A.box(g, f, (0, 0, 2.0), (length, 2.0, 0.4), wood)
    if back:
        for s in (-1, 1):
            A.box(g, f, (s * (length / 2 - 0.5), 0.85, 3.1), (0.35, 0.3, 1.8), OAK)
        A.box(g, f, (0, 0.88, 3.5), (length - 0.3, 0.2, 0.9), wood)
    return g


def npc(m, x, y, fl):
    """A tiny marker where an NPC stands (no collision, hidden in game)."""
    g = A.piece("NPC")
    A.box(g, _m(m), (x, y, fl + 0.06), (0.5, 0.5, 0.05), GOLD)
    return g


def shelf_books(g, m, x0, x1, y, z, depth=0.8, face=1):
    """A row of books standing on a shelf at z (local x from x0 to x1, spines facing -face along y)."""
    x = x0
    while x < x1 - 0.4:
        wd = rng.uniform(0.3, 0.6)
        bh = rng.uniform(1.0, 1.55)
        if rng.random() < 0.08:
            x += wd
            continue
        A.box(g, m, (x + wd / 2, y + face * rng.uniform(-0.05, 0.08), z + bh / 2 + 0.02), (wd - 0.05, depth, bh), rng.choice(BOOKS))
        x += wd + rng.uniform(0.0, 0.06)


def bookcase(m, x0, x1, y, z0, tiers, face=1, depth=1.6, step=2.1, wood=OAK, books=True):
    """A full bookcase against a wall: sides, shelves, books and a crown, front facing -face along y."""
    f = _m(m)
    cx = (x0 + x1) / 2
    A.box(A.body, f, (cx, y, z0 + tiers * step / 2 + 0.25), (x1 - x0, 0.3, tiers * step + 0.3), OAK2)
    bays = max(1, round((x1 - x0) / 4.0))
    for i in range(bays + 1):
        A.box(A.body, f, (x0 + i * (x1 - x0) / bays, y - face * depth / 2, z0 + tiers * step / 2 + 0.3), (0.35, depth, tiers * step + 0.6), wood)
    for k in range(tiers + 1):
        A.box(A.body, f, (cx, y - face * depth / 2, z0 + k * step + 0.17), (x1 - x0 - 0.1, depth - 0.1, 0.24), wood)
    for k in range(tiers if books else 0):
        for i in range(bays):
            a = x0 + i * (x1 - x0) / bays + 0.25
            b = x0 + (i + 1) * (x1 - x0) / bays - 0.25
            shelf_books(A.props, f, a, b, y - face * (depth / 2 + 0.05), z0 + k * step + 0.25, depth - 0.55, face)
    A.box(A.body, f, (cx, y - face * depth / 2, z0 + tiers * step + 0.55), (x1 - x0 + 0.5, depth + 0.4, 0.5), OAK2)


def chandelier(m, cx, cy, z, r=2.4, arms=8, drop=3.0):
    f = _m(m)
    for k in range(arms):
        t = 2 * PI * k / arms
        A.box(A.props, f, (cx + math.cos(t) * r, cy + math.sin(t) * r, z + 0.06 * (k % 2)), (2 * r * math.sin(PI / arms) + 0.2, 0.25, 0.25), IRON, 0.0,
              Matrix.Rotation(t + PI / 2, 3, "Z"))
        A.box(A.glow, f, (cx + math.cos(t + PI / arms) * (r + 0.05), cy + math.sin(t + PI / arms) * (r + 0.05), z + 0.55), (0.3, 0.3, 0.8), GLOW)
        if k % 2 == 0:
            A.beam(f, (cx + math.cos(t) * (r - 0.1), cy + math.sin(t) * (r - 0.1), z + 0.1), (cx, cy, z + drop), 0.12, 0.12, IRON, (0, 0, 1), A.props)
    A.props.blob(f @ Vector((cx, cy, z - 0.4)), 0.45, GOLD)
    A.box(A.props, f, (cx, cy, z + drop + 0.8), (0.2, 0.2, 1.7), IRON)


def rug(m, x0, x1, y0, y1, z, field=RED, border=GOLD):
    A.box(A.props, _m(m), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.03), (x1 - x0, y1 - y0, 0.06), border)
    A.box(A.props, _m(m), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.07), (x1 - x0 - 0.8, y1 - y0 - 0.8, 0.07), field)


def tiles(g, x0, x1, nx, y0, y1, ny, top, colours, m=None, inset=0.12, thick=0.3):
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            A.box(g, _m(m), (x0 + (i + 0.5) * sx, y0 + (j + 0.5) * sy, top - thick / 2), (sx - inset, sy - inset, thick), colours(i, j))


def spire(cx, cy, z0, half0, height, colours, rows=11, K=10, curve=1.35, finial=True):
    """A square bell-cast spire: closed core, rows of tiles, hips and a gold finial."""
    def r(t):
        return 0.35 + (half0 - 0.35) * (1 - t) ** curve

    def zt(t):
        return z0 + height * t

    core = []
    for k in range(K + 1):
        t = k / K
        rr = max(0.2, r(t) - 0.3)
        core += [(cx + sx * rr, cy + sy * rr, zt(t)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [(4 * k + i, 4 * k + (i + 1) % 4, 4 * (k + 1) + (i + 1) % 4, 4 * (k + 1) + i) for k in range(K) for i in range(4)]
    faces += [(3, 2, 1, 0), (4 * K, 4 * K + 1, 4 * K + 2, 4 * K + 3)]
    A.add(A.roof, M, core, faces, colours[2])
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
                A.add(A.roof, M, verts, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], rng.choice(colours))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a = (cx + sx * (r(0) + 0.35), cy + sy * (r(0) + 0.35), zt(0) + 0.2)
        b = (cx + sx * (r(0.93) + 0.3), cy + sy * (r(0.93) + 0.3), zt(0.93) + 0.2)
        A.beam(M, a, b, 0.75, 0.75, colours[2], (sx, sy, 0), A.roof)
        A.props.blob(M @ Vector(a) + Vector((0, 0, 0.5)), 0.5, GOLD)
    top = zt(1.0)
    if finial:
        A.tube(A.props, M, cx, cy, top - 0.4, top + 1.6, 0.75, 0.45, TRIM[0], 8)
        A.props.blob(M @ Vector((cx, cy, top + 2.4)), 0.9, GOLD)
        A.box(A.props, M, (cx, cy, top + 4.4), (0.3, 0.3, 3.6), IRON)
    return top


def dome(cx, cy, z0, r, rise, colours, ribs=12, rows=7, rib_colour=None):
    """A ribbed dome of curved tiles over a closed core, gold ribs from the base to the crown."""
    def p(t, a, lift=0.0):
        ang = t * PI / 2
        rr = (r + lift) * math.cos(ang)
        return (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 + (rise + lift) * math.sin(ang))
    n = 24
    verts = [p(k / 6, 2 * PI * i / n, -0.3) for k in range(6) for i in range(n)] + [(cx, cy, z0 + rise - 0.3)]
    faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(5) for i in range(n)]
    faces += [(5 * n + i, 5 * n + (i + 1) % n, 6 * n) for i in range(n)] + [tuple(range(n - 1, -1, -1))]
    A.add(A.roof, M, verts, faces, colours[0])
    for row in range(rows):
        t0, t1 = row / rows * 0.92, min(0.94, (row + 1.3) / rows * 0.92)
        count = max(ribs, round(ribs * 3 * math.cos(t0 * PI / 2)) // ribs * ribs)
        for i in range(count):
            a0 = 2 * PI * (i + 0.04) / count
            a1 = 2 * PI * (i + 0.96) / count
            outline = [(t0, a0), (t0, a1), (t1, a1), (t1, a0)]
            lift = (0.3, 0.3, 0.05, 0.05)
            vs = [p(t, a, l) for (t, a), l in zip(outline, lift)] + [p(t, a, l - 0.22) for (t, a), l in zip(outline, lift)]
            A.add(A.roof, M, vs, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)], rng.choice(colours))
    for i in range(ribs):
        a = 2 * PI * (i + 0.5 / 3) / ribs
        for k in range(6):
            q0, q1 = p(k / 6 * 0.95, a, 0.32), p((k + 1) / 6 * 0.95, a, 0.32)
            A.beam(M, q0, q1, 0.5, 0.42, rib_colour or TEAL_DARK[0], (math.cos(a), math.sin(a), 0.3), A.props)


def defight(passes=150, gap=0.06, tol=0.025, cap=1.2):
    """Same-facing faces that share a plane flicker in Roblox. Wherever two pieces still do, the smaller piece (one
    closed island of a mesh) is nudged a hair out along that face's normal so its face sits clearly in front."""
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d
    groups = [g for _, g in A.groups()]
    total, stuck = {}, 0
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
                    if A_[1] == B_[1] or abs(A_[2] - B_[2]) > tol or A_[6].dot(B_[6]) < 0.9995:
                        continue
                    if A_[4].x >= B_[5].x - 0.02 or B_[4].x >= A_[5].x - 0.02 or A_[4].y >= B_[5].y - 0.02 or B_[4].y >= A_[5].y - 0.02:
                        continue
                    if not any(intersect_tri_tri_2d(*ta, *tb) for ta in A_[3] for tb in B_[3]):
                        continue
                    small, big = (A_, B_) if size[A_[1]] <= size[B_[1]] else (B_, A_)
                    shift = big[2] - small[2] + gap
                    if shift > 0:
                        clashes.append((size[small[1]], small, big, shift))
        anchors, thin = set(), {}
        for _, small, big, shift in sorted(clashes, key=lambda c: c[0]):
            back = small[2] - big[2] + gap
            for isl, ref, n, sh in ((small[1], big[1], small[6], shift), (small[1], big[1], -small[6], back),
                                    (big[1], small[1], big[6], back), (big[1], small[1], -big[6], shift)):
                if total.get(isl, 0.0) + sh > cap or isl in anchors or ref in move or isl in move:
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
                back = small[2] - big[2] + gap
                for isl, n, sh in ((small[1], small[6], shift), (small[1], -small[6], back)):
                    if isl not in move and total.get(isl, 0.0) + sh <= 2.5:
                        move[isl] = [[n.copy(), sh]]
                        break
                else:
                    if small[1] not in move and small[1] not in thin:
                        thin[small[1]] = (small[6].copy(), small[2])
                    else:
                        stuck += 1
        print(A.prefix, "defight pass", step, "clashes", len(clashes), "stuck", stuck, "thinned", len(thin))
        if not move and not thin:
            return
        stuck = 0
        verts = {}
        for gi, g in enumerate(groups):
            for v in g.bm.verts:
                isl = owner[(gi, v.index)]
                if isl in move or isl in thin:
                    verts.setdefault(isl, []).append(v)
        for isl, (n, d) in thin.items():
            vs = verts[isl]
            c = sum((v.co for v in vs), Vector()) / len(vs)
            f = d - c.dot(n)
            if f <= 0.01:
                continue
            t = min(gap / f, 0.5)
            for v in vs:
                v.co -= n * ((v.co - c).dot(n) * t)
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


def local_bounds():
    """The current building's bounds in its own plot frame (x0, y0, z0, x1, y1, z1)."""
    inv = M.inverted()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for _, g in A.groups():
        for v in g.bm.verts:
            p = inv @ v.co
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
    return lo + hi
