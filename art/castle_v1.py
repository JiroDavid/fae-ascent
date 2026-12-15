"""Aster Castle, plot #1 of the City of Aster (Castle Hill, west pad), in TRUE WORLD COORDINATES: one FBX, insert at the
world origin like foundation.fbx. A Mondstadt-style royal seat: pale warm limestone, teal-blue roofs, gold trim.
Local frame: origin at the plot centre on the levelled platform top (plots.json floor), local -Y = the plot's front = east,
towards the Castle Forecourt and the gatehouse.
Plan (local studs): an open cour d'honneur at the front between two wings; a podium terrace with a grand stair up to the
great hall's entrance pavilion; the keep behind the hall with the Royal Tower (clock and spire), a round tower and a stair
turret; side and back terraces and a royal garden behind.
Walkable: the court, the grand stair and terrace, the entrance passage (10 wide, 15.7 high) and vestibule into the great
hall, the hall with its stair up to the gallery, the east wing's open arcade, the terraces, the back stair and garden.
Mesh groups (each rolls over to a new mesh before the triangle limit):
  Castle_Stone_*   collide   walls, towers, podium, steps, floors, gallery
  Castle_Body_*    collide   gable ends, roof cores, interior fittings, balustrades, doors
  Castle_Roof*, Castle_Props*, Castle_Glow*   no collide: roof tiles, spires, flags, banners, lanterns, window glass"""
import json
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
rng.seed(1101)

PLOT = next(p for p in json.load(open(ART + r"\plan\plots.json"))["plots"] if p["id"] == 1)
M = frame(PLOT["centre"][0], PLOT["centre"][1], PLOT["floor"], PLOT["yaw"])

exec(open(ART + r"\city_palette.py").read(), globals())


def fit(family, n):
    """n tints cycled from one CITY_* family: list lengths stay as before so rng.choice draws (and geometry) do not change."""
    return tints(*(family[i % len(family)] for i in range(n)))


LIME = fit(CITY_STONE, 5)
LIMED = fit(CITY_STONE_DARK, 3)
TRIM = fit(CITY_TRIM, 2)
CORE_C = hexc("8C8272")
CORE_L = hexc("B3A792")
PLASTER_IN = hexc(CITY_PLASTER[0])
TEAL = fit(CITY_TEAL, 5)               # towers, turrets and spires
TEALD = fit(CITY_TEAL_DARK, 4)
GREENR = fit(CITY_GREEN_ROOF, 5)       # great hall, keep and wing main roofs
GREENRD = fit(CITY_GREEN_ROOF[2:] + CITY_GREEN_ROOF[:2], 4)
ROYAL = hexc(CITY_NAVY)
WINE = hexc(CITY_WINE)
PAVE = fit(CITY_PAVE, 3)
OAK, OAK2, LIGHTWOOD, IRON, TERRA = hexc(CITY_TIMBER_DARK[0]), hexc(CITY_TIMBER[1]), hexc(CITY_TIMBER[2]), hexc(CITY_IRON), fit(CITY_TERRA, 5)
TIMBER, TIMBER_DARK = hexc(CITY_TIMBER[0]), hexc(CITY_TIMBER_DARK[1])
DARKC = hexc("2A2A33")
WATER = tints("4FA3C8", "5BB0D2")
HEDGE = tints("4E8C45", "58984C", "467F3E")

FL = 5.1          # walking level of the podium, terrace and great hall
PT = 4.8          # podium core top (paving on top)
CEIL = 34.8       # hall ceiling
GAL = FL + 14.0   # hall gallery floor


class Roll:
    """A mesh group that starts a new mesh (Name2, Name3...) before the triangle limit."""
    LIMIT = 6000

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


class Castle(City):
    def __init__(self):
        super().__init__("Castle", 1024)
        for g in (self.body, self.roof, self.glow, self.stonework, self.props):
            g.bm.free()
        self.R = {k: Roll("Castle_" + k) for k in ("Stone_Base", "Stone_Hall", "Stone_Keep", "Stone_Towers", "Stone_Wings",
                                                    "Body_Roofs", "Body_Interior", "Body_Trim", "Roof", "Props", "Glow")}
        self.roof, self.props, self.glow = self.R["Roof"], self.R["Props"], self.R["Glow"]
        self.use("Stone_Base", "Body_Trim")

    def use(self, stone=None, body=None):
        if stone:
            self.stonework = self.R[stone]
        if body:
            self.body = self.R[body]

    def groups(self):
        return [(g.name, g) for r in self.R.values() for g in r.parts]

    def gable(self, m, cx, cy, z, w, d, rise, colours, over=1.8, side=1.2, ends=None, tile=3.6, solid=False):
        """Tiled gable, ridge along local X; stone gable ends (in the collide roof group) when ends is a colour."""
        r = self.roof
        half = w / 2 + side
        reach = d / 2 + over

        def point(t, s):
            return cy + s * reach * (1 - t), z - 0.5 + rise * (0.55 * t + 0.45 * t * t) + 0.8 * max(0.0, 1 - t / 0.16) ** 2

        rows = max(5, round(math.hypot(reach, rise) / 2.3))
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
                    self.add(r, m, verts, faces, rng.choice(colours))
            ye, ze = point(0, s)
            self.box(r, m, (cx, cy + (ye - cy) * 0.98, ze - 0.35), (half * 2, 0.35, 0.55), TIMBER)
        _, rz = point(1, 1)
        self.box(r, m, (cx, cy, rz + 0.15), (half * 2, 1.0, 0.6), colours[-1])
        for s in (-1, 1):
            self.box(r, m, (cx + s * half, cy, rz + 1.0), (0.6, 0.6, 1.6), GOLD)
            for q in (-1, 1):
                for i in range(rows):
                    y0, z0 = point(i / rows, q)
                    y1, z1 = point((i + 1) / rows, q)
                    self.beam(m, (cx + s * (half + 0.05), y0, z0 - 0.2), (cx + s * (half + 0.05), y1, z1 - 0.2), 0.8,
                              0.45 + 0.07 * (i % 2), TRIM[0], (s, 0, 0), r)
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
            verts = [(xw - s * 1.2, y, pz) for y, pz in clean] + [(xw, y, pz) for y, pz in clean]
            faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            self.add(self.R["Body_Roofs"], m, verts, faces, ends)
        return rz


A = Castle()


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


def circle(cx, cz, r, n=24, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * PI * i / n), cz + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]


def star(cx, cz, r0, r1, points=8):
    return [(cx + (r0 if i % 2 == 0 else r1) * math.cos(PI * i / points + PI / 2),
             cz + (r0 if i % 2 == 0 else r1) * math.sin(PI * i / points + PI / 2)) for i in range(2 * points)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def offset(poly, d):
    """Grow a convex CCW outline by d (negative shrinks), keeping each edge parallel."""
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((e1.y, -e1.x)), Vector((e2.y, -e2.x))
        bis = (n1 + n2).normalized()
        out.append(tuple(p1 + bis * (d / bis.dot(n1))))
    return out


def ring(g, poly, d_in, d_out, z0, z1, colours, m=M, skip=()):
    """A mitred band round an outline (string courses, cornices, parapets): one prism per edge, nothing overlaps."""
    pin, pout = offset(poly, d_in), offset(poly, d_out)
    n = len(poly)
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        extrude(g, m, [pin[i], pin[j], pout[j], pout[i]], "z", z0, z1, colours[i % len(colours)])


def annulus(g, cx, cy, r0, r1, z0, z1, colour, n=24, m=M):
    """A closed ring prism (parapets and bands on round towers)."""
    pts = [(math.cos(2 * PI * i / n), math.sin(2 * PI * i / n)) for i in range(n)]
    verts = [(cx + c * r, cy + s * r, z) for z in (z0, z1) for r in (r0, r1) for c, s in pts]
    io, oo, it, ot = 0, n, 2 * n, 3 * n
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces += [(oo + i, oo + j, ot + j, ot + i), (io + j, io + i, it + i, it + j), (ot + i, ot + j, it + j, it + i), (io + i, io + j, oo + j, oo + i)]
    A.add(g, m, verts, faces, colour)


def turn(a, b, c):
    e1, e2 = (Vector(b) - Vector(a)).normalized(), (Vector(c) - Vector(b)).normalized()
    return e1.x * e2.y - e1.y * e2.x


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


def drum_face(cx, cy, r, t):
    """A face frame on a round tower: X along the tangent, -Y outward at angle t, origin on the core at radius r."""
    return M @ frame(cx + math.cos(t) * r, cy + math.sin(t) * r, 0, t + PI / 2)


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


def masonry(f, x0, x1, z0, z1, holes=(), thick=1.5, big=4.4, courses=(2.0, 2.25, 2.5), colours=LIME, bevel=0.0):
    """Coursed blocks as deep as `thick` standing out of the wall line, joints staggered, openings cut exactly."""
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
                out = rng.uniform(0.0, 0.35)
                A.box(g, f, ((a0 + a1) / 2, -out / 2 + 0.25 - thick / 2, (q0 + q1) / 2), (a1 - a0 - 0.14, thick + out, q1 - q0 - 0.14),
                      rng.choice(colours), bevel)
        z += h
        row += 1


def quoins(v, n1, n2, z0, z1, long=3.4, short=2.2, p=2.05):
    """Long and short corner stones standing proud of both faces of a convex corner."""
    yaw = math.atan2(n2.y, n2.x)
    q = M @ frame(v[0], v[1], 0, yaw)
    sg = 1 if Vector((-math.sin(yaw), math.cos(yaw))).dot(n1) > 0 else -1
    z, k = z0 + 0.03, 0
    while z < z1 - 0.8:
        top = min(z + 1.86, z1 - 0.09)
        la, lb = (long, short) if k % 2 == 0 else (short, long)
        A.box(A.stonework, q, ((p - la) / 2, sg * (p - lb) / 2, (z + top) / 2), (la + p, lb + p, top - z), rng.choice(TRIM + LIME[:2]), 0.12)
        z += 2.0
        k += 1


# -- openings ------------------------------------------------------------------------------------------------------------
def top_of(kind, w, spring):
    return spring + w / 2 if kind in ("arch", "door", "gate", "slit") else spring


def arch_pts(x, sill, spring, half, n=10):
    return [(x - half, sill), (x + half, sill)] + [(x + half * math.cos(PI * i / n), spring + half * math.sin(PI * i / n)) for i in range(n + 1)]


def spandrels(g, f, x, spring, half, y0, y1, colour, n=8):
    """Fill the two corners between a rectangular hole's top and its round arch."""
    top = spring + half
    left = [(x + half * math.cos(PI - PI / 2 * i / n), spring + half * math.sin(PI - PI / 2 * i / n)) for i in range(n + 1)] + [(x - half, top)]
    right = [(x + half * math.cos(PI / 2 - PI / 2 * i / n), spring + half * math.sin(PI / 2 - PI / 2 * i / n)) for i in range(n + 1)] + [(x + half, top)]
    extrude(g, f, left, "y", y0, y1, colour)
    extrude(g, f, right, "y", y0, y1, colour)


def dress(f, x, kind, w, sill, spring, thru=False, T=2.5, rad=1.9, mull=True, glass=True):
    """Glass, voussoirs, keystone, jambs, sill and mullion for one opening in a face frame f (outward -Y)."""
    g = A.stonework
    half = w / 2
    if kind in ("arch", "door", "gate", "slit"):
        y0, y1 = (-1.4, T) if thru else (-1.4, 0.05)
        spandrels(g, f, x, spring, half, y0, y1, LIME[1])
    if kind in ("arch", "slit") and glass:
        gy = (T * 0.45, T * 0.45 + 0.12) if thru else (-0.14, -0.04)
        extrude(A.glow, f, arch_pts(x, sill, spring, half), "y", gy[0], gy[1], GLOW)
    if kind == "rect" and glass:
        gy = (T * 0.45, T * 0.45 + 0.12) if thru else (-0.14, -0.04)
        A.box(A.glow, f, (x, (gy[0] + gy[1]) / 2, (sill + spring) / 2), (w, gy[1] - gy[0], spring - sill), GLOW)
    if kind == "door":
        extrude(A.R["Body_Trim"], f, arch_pts(x, sill, spring, half), "y", -0.55, -0.1, OAK2)
        for i in range(-int(half), int(half) + 1):
            if abs(i) > half - 0.3:
                continue
            top = spring + half * math.sqrt(max(0, 1 - (i / half) ** 2))
            A.box(A.props, f, (x + i, -0.62, (sill + top) / 2), (0.14, 0.12, top - sill - 0.4), OAK)
        for zz in (sill + 1.6, spring - 0.6):
            A.box(A.props, f, (x, -0.72, zz), (w - 0.6, 0.16, 0.45), IRON)
        A.props.blob(f @ Vector((x + half * 0.5, -0.85, sill + (spring - sill) * 0.5)), 0.4, GOLD)
    if kind == "slit":
        rad = 1.1
    if kind in ("arch", "door", "gate", "slit"):
        rr = half + rad / 2
        nv = max(5, round(PI * rr / 1.3))
        nv += 1 - nv % 2
        for i in range(nv + 1):
            t = PI * i / nv
            A.box(g, f, (x + math.cos(t) * rr, -0.9, spring + math.sin(t) * rr), (1.4, 1.95 + 0.22 * (i % 2), rad), rng.choice(LIME), 0.0,
                  Matrix.Rotation(PI / 2 - t, 3, "Y"))
        A.box(g, f, (x, -1.1, spring + rr + 0.05), (1.7, 2.45, rad + 0.6), TRIM[0])
        A.box(A.props, f, (x, -2.4, spring + rr + 0.1), (0.6, 0.2, 0.6), GOLD)
        nj = max(1, round((spring - sill) / 1.8))
        hj = (spring - sill) / nj
        for s in (-1, 1):
            for k in range(nj):
                wd = rad * (1.15 if (k + (s > 0)) % 2 == 0 else 0.85)
                A.box(g, f, (x + s * (half + 0.04 + wd / 2), -0.8, sill + (k + 0.5) * hj - 0.05), (wd, 1.6, hj - 0.22), rng.choice(LIME))
    elif kind == "rect":
        A.box(g, f, (x, -1.05, spring + 0.6), (w + 2.6, 2.3, 1.2), TRIM[0])
        for s in (-1, 1):
            A.box(g, f, (x + s * (half + 0.55), -0.95, (sill + spring) / 2), (1.1, 2.0, spring - sill), LIME[s % 3])
    if kind in ("arch", "rect", "slit") and sill > 0.5:
        A.box(g, f, (x, -1.1, sill - 0.35), (w + 2.4, 2.4, 0.7), TRIM[1])
        for s in (-1, 1):
            A.box(g, f, (x + s * (half + 0.6), -1.9, sill - 1.0), (0.8, 0.9, 0.7), TRIM[0])
    if mull and kind in ("arch", "rect") and w >= 3.4:
        y0, y1 = (-0.45, T + 0.1) if thru else (-0.45, 0.02)
        top = spring + (half * 0.9 if kind == "arch" else 0)
        A.box(g, f, (x, (y0 + y1) / 2, (sill + top) / 2), (0.42, y1 - y0, top - sill), TRIM[0])
        A.box(g, f, (x, (y0 + y1) / 2 + 0.02, spring - 0.1), (w, y1 - y0 - 0.1, 0.38), TRIM[1])
        if w >= 5.5:
            for s in (-1, 1):
                A.box(g, f, (x + s * w / 4, (y0 + y1) / 2 - 0.03, (sill + spring) / 2), (0.3, y1 - y0 - 0.2, spring - sill), TRIM[0])


def walls(poly, z0, z1, ops=(), T=2.5, core=CORE_C, mz=None, bands=(), big=4.4, courses=(2.0, 2.25, 2.5), colours=LIME,
          faces=None, mholes=None, quoin=True, bevel=0.0, bskip=()):
    """Hollow stone walls on a convex CCW outline: a core with the openings that go through, coursed masonry outside,
    string courses (bands: (za, zb, out)) and quoins. ops: (face, along, kind, w, sill, spring, thru); `along` is the plan
    coordinate along the face (x for faces along x, y for faces along y) or ('lx', value). mz: masonry start per face."""
    n = len(poly)
    mz = mz or {}
    mholes = mholes or {}
    out = []
    for i in range(n):
        if faces is not None and i not in faces:
            continue
        a, b = poly[i], poly[(i + 1) % n]
        F = Face(a, b)
        conv = turn(a, b, poly[(i + 2) % n]) > 0
        x1 = F.L / 2 - (T if conv else -T)
        mine = []
        for (fi, along, kind, w, sill, spring, thru) in ops:
            if fi != i:
                continue
            if isinstance(along, tuple):
                x = along[1]
            else:
                p = (along, a[1]) if abs(a[1] - b[1]) < 1e-6 else (a[0], along)
                x = F.lx(p)
            mine.append((x, kind, w, sill, spring, thru))
        holes = [(x - w / 2, x + w / 2, sill, top_of(kind, w, spring)) for x, kind, w, sill, spring, thru in mine]
        through = [h for h, o in zip(holes, mine) if o[5]]
        holed_wall(A.stonework, F.f, -F.L / 2, x1, 0.0, T, z0, z1, through, core)
        lo = mz.get(i, mz.get("all", z0 + 0.5))
        cuts = [lo] + [v for bz in bands for v in bz[:2] if lo < bz[0] < z1] + [z1]
        cuts = sorted(set(cuts))
        spans = []
        for za, zb in zip(cuts, cuts[1:]):
            if not any(abs(za - bz[0]) < 1e-6 and abs(zb - bz[1]) < 1e-6 for bz in bands):
                spans.append((za, zb))
        mh = holes + list(mholes.get(i, ()))
        for za, zb in spans:
            if zb - za > 0.6:
                masonry(F.f, -F.L / 2, F.L / 2, za, zb, mh, big=big, courses=courses, colours=colours, bevel=bevel)
        for x, kind, w, sill, spring, thru in mine:
            dress(F.f, x, kind, w, sill, spring, thru, T)
        out.append(F)
    if quoin:
        for i in range(n):
            a, v, c = poly[i - 1], poly[i], poly[(i + 1) % n]
            if faces is not None and (i not in faces or (i - 1) % n not in faces):
                continue
            if turn(a, v, c) > 0:
                lo = max(mz.get(i, mz.get("all", z0 + 0.5)), mz.get((i - 1) % n, mz.get("all", z0 + 0.5)))
                quoins(v, Face(a, v).n, Face(v, c).n, lo, z1)
    for za, zb, o in bands:
        ring(A.stonework, poly, -0.3, o, za, zb, TRIM if o > 2.3 else LIMED, skip=bskip)
    return out


def corbel_table(poly, z, depth=2.6, step=3.2, colours=LIMED, skip=()):
    """Stepped corbels under a projecting parapet."""
    n = len(poly)
    for i in range(n):
        if i in skip:
            continue
        F = Face(poly[i], poly[(i + 1) % n])
        k = max(1, round(F.L / step))
        for j in range(k):
            x = -F.L / 2 + (j + 0.5) * F.L / k
            for t, (dd, hh) in enumerate(((1.9, 1.1), (2.6, 1.1), (depth + 0.5, 1.0))):
                back = 0.6 - 0.11 * t
                A.box(A.stonework, F.f, (x, (back - dd) / 2, z - 3.3 + t * 1.1 + hh / 2), (1.3 - 0.1 * t, dd + back, hh), colours[t % len(colours)])


def parapet(poly, z, d_in=-0.4, d_out=3.4, h=3.4, merlon=2.6, gap=2.2, colours=LIME, skip=()):
    """A projecting parapet band with merlons along every edge."""
    ring(A.stonework, poly, d_in, d_out, z, z + h, colours, skip=skip)
    pin, pout = offset(poly, d_in), offset(poly, d_out)
    n = len(poly)
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        a = (Vector(pin[i]) + Vector(pout[i])) / 2
        b = (Vector(pin[j]) + Vector(pout[j])) / 2
        L = (b - a).length
        k = max(1, int((L - 1.0) // (merlon + gap)))
        e = (b - a) / L
        yaw = math.atan2(e.y, e.x)
        for q in range(k):
            c = a + e * ((q + 0.5) * L / k)
            hh = 2.3 + 0.12 * (q % 2)
            A.box(A.stonework, M @ frame(c.x, c.y, 0, yaw), (0, 0, z + h + hh / 2), (merlon, d_out - d_in - 0.3, hh), rng.choice(colours))


# -- roofs ---------------------------------------------------------------------------------------------------------------
def spire(cx, cy, z0, r, h, colours, sides=0, prof=None, rot=0.0, tile=2.4, g=None, finial=True, pennant=None, core=True):
    """A tiled roof on a round (sides=0) or polygonal base: rows of overlapping tiles over a closed core. prof(t) gives the
    radius fraction at height fraction t (cone, needle, flared helm, bell)."""
    g = g or A.roof
    prof = prof or (lambda t: (1 - t) ** 1.15)

    def pt(t, s, lift):
        rr = max(0.05, r * prof(t) + 0.12 + lift)
        if not sides:
            a = rot + 2 * PI * s
            return (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 + h * t + lift * 0.4)
        k = int(math.floor(s * sides)) % sides
        u = s * sides - math.floor(s * sides)
        c0 = (math.cos(rot + 2 * PI * k / sides), math.sin(rot + 2 * PI * k / sides))
        c1 = (math.cos(rot + 2 * PI * (k + 1) / sides), math.sin(rot + 2 * PI * (k + 1) / sides))
        nn = (math.cos(rot + 2 * PI * (k + 0.5) / sides), math.sin(rot + 2 * PI * (k + 0.5) / sides))
        base = max(0.05, r * prof(t) + 0.12)
        x = (c0[0] * (1 - u) + c1[0] * u) * base + nn[0] * lift
        y = (c0[1] * (1 - u) + c1[1] * u) * base + nn[1] * lift
        return (cx + x, cy + y, z0 + h * t + lift * 0.4)

    if core:
        nc = sides or 16
        ring_n = 7
        verts = []
        for k in range(ring_n):
            t = k / (ring_n - 1)
            for i in range(nc):
                rr = max(0.05, r * prof(t) - 0.2)
                a = rot + 2 * PI * i / nc
                verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 - 0.15 + h * t * 0.985))
        faces = [(k * nc + i, k * nc + (i + 1) % nc, (k + 1) * nc + (i + 1) % nc, (k + 1) * nc + i) for k in range(ring_n - 1) for i in range(nc)]
        faces += [tuple(range(nc - 1, -1, -1)), tuple(range((ring_n - 1) * nc, ring_n * nc))]
        A.add(g, M, verts, faces, colours[0])
    slant = math.hypot(r, h)
    rows = max(6, round(slant / 2.3))
    for row in range(rows):
        t0, t1 = row / rows, min(1.0, (row + 1.35) / rows)
        rr0 = r * prof(t0)
        if sides:
            per = max(1, round(2 * rr0 * math.sin(PI / sides) / tile))
            count = per * sides
        else:
            count = max(7, round(2 * PI * rr0 / tile))
        for i in range(count):
            s0 = (i + (0.5 * (row % 2) if not sides else 0.0)) / count
            s1 = s0 + 0.94 / count if not sides else (i + 0.97) / count
            if sides:
                s0 = (i + 0.03) / count
            outline = [(t0, s0), (t0, s1), (t1, s1), (t1, s0)]
            lift = [0.32, 0.32, 0.05, 0.05]
            verts = [pt(t, s, l) for (t, s), l in zip(outline, lift)] + [pt(t, s, l - 0.22) for (t, s), l in zip(outline, lift)]
            faces = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)]
            A.add(g, M, verts, faces, rng.choice(colours))
    if finial:
        top = z0 + h
        A.tube(A.props, M, cx, cy, top - 0.6, top + 3.2, 0.22, 0.18, IRON, 6)
        A.props.blob(M @ Vector((cx, cy, top + 0.6)), 0.75, GOLD)
        A.props.blob(M @ Vector((cx, cy, top + 3.4)), 0.42, GOLD)
        if pennant:
            pf = M @ frame(cx, cy, 0, rot + 0.6)
            A.add(A.props, pf, [(0.2, -0.06, top + 3.0), (5.8, -0.06, top + 2.35), (0.2, -0.06, top + 1.6),
                                (0.2, 0.06, top + 3.0), (5.8, 0.06, top + 2.35), (0.2, 0.06, top + 1.6)],
                  [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], pennant)


def hip(cx, cy, z, w, d, rise, colours, over=1.0, tile=3.6):
    """A tiled hipped roof, ridge along X (w >= d), with a closed collide core."""
    hw, hd = w / 2 + over, d / 2 + over
    R = hd

    def c(t, sx, sy, lift=0.0):
        return Vector((cx + sx * (hw - R * t), cy + sy * (hd - R * t), z - 0.4 + rise * t))

    base = [c(0, -1, -1), c(0, 1, -1), c(0, 1, 1), c(0, -1, 1)]
    r0, r1 = c(1, -1, 0), c(1, 1, 0)
    dz = Vector((0, 0, -0.5))
    verts = [v + dz for v in base] + [r0 + dz, r1 + dz]
    A.add(A.R["Body_Roofs"], M, verts, [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)], colours[0])
    sides = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]
    slant = math.hypot(R, rise)
    rows = max(6, round(slant / 2.3))
    for row in range(rows):
        t0, t1 = row / rows, min(1.0, (row + 1.35) / rows)
        for (ax, ay), (bx, by) in sides:
            pa0, pb0, pa1, pb1 = c(t0, ax, ay), c(t0, bx, by), c(t1, ax, ay), c(t1, bx, by)
            nrm = (pb0 - pa0).cross(pa1 - pa0)
            if nrm.length < 1e-6:
                nrm = (pb0 - pa0).cross(pb1 - pa0)
            nrm.normalize()
            if nrm.z < 0:
                nrm = -nrm
            L = (pb0 - pa0).length
            k = max(1, round(L / tile))
            for i in range(k):
                u0, u1 = (i + 0.03) / k, (i + 0.97) / k
                q = [pa0.lerp(pb0, u0), pa0.lerp(pb0, u1), pa1.lerp(pb1, u1), pa1.lerp(pb1, u0)]
                lift = [0.32, 0.32, 0.05, 0.05]
                verts = [p + nrm * l for p, l in zip(q, lift)] + [p + nrm * (l - 0.22) for p, l in zip(q, lift)]
                A.add(A.roof, M, verts, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)],
                      rng.choice(colours))
    ridge = (r0 + r1) / 2
    A.box(A.roof, M, (ridge.x, ridge.y, ridge.z + 0.3), ((r1 - r0).length + 1.4, 1.1, 0.7), colours[-1])
    for p in (r0, r1):
        A.tube(A.props, M, p.x, p.y, p.z + 0.4, p.z + 3.4, 0.2, 0.2, IRON, 6)
        A.props.blob(M @ Vector((p.x, p.y, p.z + 3.6)), 0.6, GOLD)


# -- round towers ------------------------------------------------------------------------------------------------------
def drum(cx, cy, r, z0, top, n=20, bands=(), wins=(), mz=None, colours=LIME, core=CORE_C, g=None):
    """A round tower: core cylinder and coursed blocks, windows (angle, kind, w, sill, spring) cut out and dressed."""
    A.stonework = g or A.R["Stone_Towers"]
    A.tube(A.stonework, M, cx, cy, z0, top, r, r, core, 24)
    z, row = (mz if mz is not None else z0 + 0.5), 0
    stops = sorted(bands)
    chord = 2 * (r + 1.3) * math.tan(PI / n) * 1.02
    while z < top - 0.4:
        band = next((b for b in stops if b[0] - 0.05 <= z < b[1]), None)
        if band:
            z = band[1]
            continue
        nxt = min([b[0] for b in stops if b[0] > z] + [top])
        h = min(rng.choice((2.0, 2.25, 2.5)), nxt - z)
        if nxt - z - h < 0.9:
            h = nxt - z
        for i in range(n):
            t = (i + 0.5 * (row % 2)) * 2 * PI / n
            cut = False
            for (wa, kind, w, sill, spring) in wins:
                da = math.atan2(math.sin(t - wa), math.cos(t - wa))
                if abs(da) * r < w / 2 + chord / 2 + 0.1 and sill - 0.1 < z + h and top_of(kind, w, spring) + 0.1 > z:
                    cut = True
            if cut:
                continue
            e = 0.07 if i % 2 == 0 else 0.12
            o = rng.uniform(0.0, 0.3)
            A.box(A.stonework, M @ frame(cx, cy, 0, t), (r + 0.5 + o / 2, 0, z + h / 2), (1.3 + o, chord, h - 2 * e), rng.choice(colours))
        z += h
        row += 1
    for za, zb, o in bands:
        annulus(A.stonework, cx, cy, r - 0.3, r + o, za, zb, TRIM[0] if o > 2.0 else LIMED[0], 24)
    for (wa, kind, w, sill, spring) in wins:
        f = drum_face(cx, cy, r, wa)
        dress(f, 0, kind, w, sill, spring, False, 2.5, 1.5, mull=w >= 3.4)


def drum_top(cx, cy, r, z, colours=LIME, merlons=True, n=20):
    """Corbels round the top of a drum with a projecting parapet."""
    for i in range(n):
        t = 2 * PI * (i + 0.5) / n
        f = M @ frame(cx, cy, 0, t)
        for k, (dd, hh) in enumerate(((1.6, 1.0), (2.3, 1.0), (3.0, 1.0))):
            inner = -0.2 + 0.11 * k
            A.box(A.stonework, f, (r + (dd + inner) / 2, 0, z - 3.2 + k * 1.05 + hh / 2), (dd - inner, 1.2 - 0.1 * k, hh), LIMED[k % 3])
    annulus(A.stonework, cx, cy, r - 0.4, r + 3.0, z, z + 3.3, LIME[2], 28)
    if merlons:
        k = max(8, round(2 * PI * (r + 1.3) / 4.6))
        for i in range(k):
            t = 2 * PI * i / k
            A.box(A.stonework, M @ frame(cx, cy, 0, t), (r + 1.3, 0, z + 3.3 + 1.15 + 0.06 * (i % 2)), (3.1, 2.4, 2.3 + 0.12 * (i % 2)), rng.choice(colours))


def eaves_ring(cx, cy, r, z, n=20):
    """A moulded corbel ring under a roof that sits straight on a tower."""
    for i in range(n):
        t = 2 * PI * (i + 0.5) / n
        A.box(A.stonework, M @ frame(cx, cy, 0, t), (r + 0.7, 0, z - 1.1), (1.8, 1.0, 1.4), LIMED[i % 3])
    annulus(A.stonework, cx, cy, r - 0.3, r + 1.7, z - 0.3, z + 0.6, TRIM[0], 24)


# -- small furniture -----------------------------------------------------------------------------------------------------
def lantern(m, x, y, z, s=1.0):
    """An iron lantern whose top is at z."""
    A.box(A.props, m, (x, y, z - 0.25 * s), (1.9 * s, 1.9 * s, 0.5 * s), IRON)
    A.box(A.props, m, (x, y, z + 0.3 * s), (0.9 * s, 0.9 * s, 0.6 * s), GOLD)
    A.box(A.glow, m, (x, y, z - 1.6 * s), (1.2 * s, 1.2 * s, 2.0 * s), GLOW)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.props, m, (x + sx * 0.7 * s, y + sy * 0.7 * s, z - 1.65 * s), (0.2 * s, 0.2 * s, 2.3 * s), IRON)
    A.box(A.props, m, (x, y, z - 2.9 * s), (1.6 * s, 1.6 * s, 0.35 * s), IRON)


def wall_lantern(f, x, z, reach=4.1):
    A.box(A.props, f, (x, -1.95, z + 0.5), (0.9, 0.6, 2.4), IRON)
    A.beam(f, (x, -1.95, z + 1.4), (x, -reach, z + 1.4), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    A.beam(f, (x, -1.95, z - 0.3), (x, -reach + 0.5, z + 1.3), 0.22, 0.22, IRON, (1, 0, 0), A.props)
    lantern(f, x, -reach, z + 1.2, 0.8)


def banner(f, x, y, z, w, h, colour=ROYAL, emblem=True):
    """A cloth banner on an iron rod with a gold hem and star."""
    extrude(A.props, f, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, colour)
    A.box(A.props, f, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        A.props.blob(f @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)
    A.box(A.props, f, (x, y - 0.17, z - 0.45), (w, 0.18, 0.5), GOLD)
    if emblem:
        extrude(A.props, f, star(x, z - h * 0.42, w * 0.26, w * 0.11, 4), "y", y - 0.24, y - 0.1, GOLD)


def flag_mast(x, y, height, colour):
    A.box(A.R["Stone_Base"], M, (x, y, 0.6), (4.2, 4.2, 2.4), LIMED[0])
    A.box(A.R["Stone_Base"], M, (x, y, 2.15), (3.2, 3.2, 0.7), TRIM[0])
    A.tube(A.R["Body_Trim"], M, x, y, 2.4, height, 0.45, 0.3, IRON, 8)
    A.props.blob(M @ Vector((x, y, height + 0.4)), 0.7, GOLD)
    pf = M @ frame(x, y, 0, PI * 0.5)
    for k, (zt, L, c) in enumerate(((height - 0.8, 14.0, colour), (height - 5.6, 9.0, GOLD))):
        A.add(A.props, pf, [(0.4, -0.07, zt), (L, -0.07, zt - 1.4), (L - 1.6, -0.07, zt - 2.6), (L, -0.07, zt - 3.8), (0.4, -0.07, zt - 4.4),
                            (0.4, 0.07, zt), (L, 0.07, zt - 1.4), (L - 1.6, 0.07, zt - 2.6), (L, 0.07, zt - 3.8), (0.4, 0.07, zt - 4.4)],
              [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], c)


def balustrade(a, b, z, h=3.1, post=2.0, g=None):
    """A stone balustrade from a to b standing on z: plinth, balusters, rail, end posts."""
    g = g or A.R["Body_Trim"]
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    e = (b - a) / L
    f = M @ frame((a.x + b.x) / 2, (a.y + b.y) / 2, 0, math.atan2(e.y, e.x))
    A.box(g, f, (0, 0, z + 0.35), (L, 1.4, 0.7), LIMED[0])
    A.box(g, f, (0, 0, z + h - 0.3), (L + 0.4, 1.6, 0.6), TRIM[0])
    k = max(2, round(L / 8.0))
    for i in range(k + 1):
        x = -L / 2 + i * L / k
        A.box(g, f, (x, 0, z + (h - 0.6) / 2 + 0.35), (1.5, 1.5, h - 0.6 - 0.35 + 0.02), LIME[i % 3])
        A.box(A.props, f, (x, 0, z + h + 0.35), (0.7, 0.7, 0.5), GOLD)
    nb = max(1, round(L / 1.15))
    for i in range(nb):
        x = -L / 2 + (i + 0.5) * L / nb
        if min(abs(x - (-L / 2 + j * L / k)) for j in range(k + 1)) < 1.2:
            continue
        A.tube(g, f, x, 0, z + 0.7, z + h - 0.6, 0.32, 0.32, LIME[2], 6)


# -- the podium, grand stair and court -------------------------------------------------------------------------------------
POD = rect(-44, -66, 44, 50)


def podium():
    A.use("Stone_Base")
    A.box(A.stonework, M, (0, -8, (PT - 1.6) / 2), (88, 116, PT + 1.6), CORE_C)
    for i, (a, b) in enumerate(zip(POD, POD[1:] + POD[:1])):
        F = Face(a, b)
        holes = []
        if i == 0:
            holes = [(-23.2, 23.2, -2, PT + 1)]
        if i == 2:
            holes = [(-8.3, 8.3, -2, PT + 1)]
        if i == 1:
            holes = [(-F.L / 2 - 1, F.lx((44, -40)) + 1.5, -2, PT + 1)]
        if i == 3:
            holes = [(F.lx((-44, -40)) - 1.5, F.L / 2 + 1, -2, PT + 1)]
        masonry(F.f, -F.L / 2, F.L / 2, -0.8, PT - 0.25, holes, thick=1.6, big=5.2, courses=(1.6, 1.8, 2.0), colours=LIMED + LIME[3:4], bevel=0.1)
    ring(A.stonework, POD, -0.9, 1.9, PT - 0.25, FL + 0.18, TRIM)
    # paving over the whole podium top, a chequer inside the hall and vestibule
    nx, ny = 20, 26
    sx, sy = 88.0 / nx, 116.0 / ny
    for i in range(nx):
        for j in range(ny):
            x, y = -44 + (i + 0.5) * sx, -66 + (j + 0.5) * sy
            inside = -36 < x < 36 and -58 < y < -2
            col = (LIME[2] if (i + j) % 2 else hexc(CITY_STONE_DARK[1])) if inside else PAVE[(i * 3 + j * 5) % 3]
            A.box(A.stonework, M, (x, y, PT + (FL - PT) / 2), (sx - 0.1, sy - 0.1, FL - PT), col)


def grand_stair():
    A.use("Stone_Base")
    n, rise, tread = 5, FL / 5, 2.6
    for k in range(n):
        y0 = -66 - (n - k) * tread
        y1 = y0 + tread if k < n - 1 else -66.0
        top = (k + 1) * rise
        w = 46.4 - 0.1 * k
        A.box(A.stonework, M, (0, (y0 + y1) / 2, (top - 1.1 - 0.05 * k) / 2), (w, y1 - y0, top + 1.1 + 0.05 * k),
              TRIM[k % 2] if k % 2 else LIME[2])
        A.box(A.stonework, M, (0, y0 + 0.35, top - 0.06), (w - 0.6, 0.6, 0.2), LIMED[1])
    # cheek walls stepping down with the flight, newels with urns and lanterns
    for s in (-1, 1):
        x = s * 24.9
        for k in range(n):
            y0 = -66 - (n - k) * tread
            top = (k + 1) * rise + 2.2
            A.box(A.stonework, M, (x, y0 + tread / 2 + 0.2, (top - 1.3) / 2), (3.4 + 0.04 * k, tread + 0.4, top + 1.3), LIME[k % 5])
            A.box(A.stonework, M, (x, y0 + tread / 2 + 0.2, top + 0.25), (3.9 + 0.04 * k, tread + 0.5, 0.5), TRIM[0])
        ny0 = -66 - n * tread - 2.4
        A.box(A.stonework, M, (x, ny0 + 1.3, 1.7), (4.6, 4.6, 4.6), LIMED[1])
        A.box(A.stonework, M, (x, ny0 + 1.3, 4.25), (5.2, 5.2, 0.5), TRIM[0])
        A.tube(A.props, M, x, ny0 + 1.3, 4.5, 5.4, 1.2, 1.7, LIMED[2], 10)
        A.tube(A.props, M, x, ny0 + 1.3, 5.4, 6.6, 1.7, 1.4, LIME[2], 10)
        for i in range(6):
            A.props.blob(M @ Vector((x + rng.uniform(-1, 1), ny0 + 1.3 + rng.uniform(-1, 1), 7.0 + rng.uniform(0, 0.6))), rng.uniform(0.6, 0.9), rng.choice(LEAF))
        A.props.blob(M @ Vector((x + 0.4, ny0 + 1.0, 7.8)), 0.4, rng.choice(FLOWER))
        # lantern posts at the top of the flight
        A.box(A.stonework, M, (s * 25.4, -64.0, FL + 1.0), (2.4, 2.4, 2.0), LIMED[0])
        A.tube(A.R["Body_Trim"], M, s * 25.4, -64.0, FL + 2.0, FL + 9.4, 0.35, 0.3, IRON, 8)
        lantern(M, s * 25.4, -64.0, FL + 10.6, 1.0)
    for a, b in (((-44, -65.2), (-26.8, -65.2)), ((26.8, -65.2), (44, -65.2))):
        balustrade(a, b, FL)


def court():
    """Flag masts, lantern posts and planters in the cour d'honneur, all at the platform level."""
    flag_mast(-33, -101, 34, ROYAL)
    flag_mast(33, -101, 31, WINE)
    for x, y in ((-36, -84), (36, -84)):
        A.box(A.R["Stone_Base"], M, (x, y, 0.5), (2.2, 2.2, 2.2), LIMED[0])
        A.tube(A.R["Body_Trim"], M, x, y, 1.6, 10.0, 0.32, 0.26, IRON, 8)
        lantern(M, x, y, 11.2, 0.95)
    for s in (-1, 1):
        x, y = s * 14, -103
        A.box(A.R["Stone_Base"], M, (x, y, 0.8), (7.2, 4.4, 2.6), LIME[3])
        A.box(A.R["Stone_Base"], M, (x, y, 2.2), (7.8, 5.0, 0.4), TRIM[0])
        for i in range(10):
            A.props.blob(M @ Vector((x - 2.8 + i * 0.62, y + rng.uniform(-1.2, 1.2), 2.9 + rng.uniform(0, 0.5))), rng.uniform(0.6, 0.9), rng.choice(LEAF), 0.8)
            if i % 2:
                A.props.blob(M @ Vector((x - 2.6 + i * 0.62, y - 1.5, 3.3)), 0.32, rng.choice(FLOWER))


# -- the great hall and its entrance pavilion --------------------------------------------------------------------------------
HALL = rect(-36, -48, 36, -2)
PAV = rect(-14, -58, 14, -45.5)
HALL_OPS = [(0, -23, "arch", 6.0, 15.1, 26.6, True), (0, 23, "arch", 6.0, 15.1, 26.6, True),
            (1, -38, "arch", 5.0, 15.1, 26.6, True), (1, -26, "arch", 5.0, 15.1, 26.6, True), (1, -14, "arch", 4.0, 24.6, 30.0, True),
            (3, -38, "arch", 5.0, 15.1, 26.6, True), (3, -26, "arch", 5.0, 15.1, 26.6, True), (3, -14, "arch", 5.0, 15.1, 26.6, True)]


def great_hall():
    A.use("Stone_Hall")
    pav_gap = {0: [(-14.0, 14.0, -5, 60)]}
    F = walls(HALL, 3.0, 38.8, HALL_OPS, core=CORE_L, mz={"all": FL - 0.15}, bands=((FL - 0.15, FL + 1.3, 2.0), (21.8, 22.7, 2.2)),
              mholes={0: pav_gap[0], 2: [(-28.0, 28.0, -5, 60)]}, faces=(1, 2, 3), bskip=(0,))
    # the front face is split by the pavilion: build its two halves as walls of their own
    for x0, x1 in ((-36, -14), (14, 36)):
        Ff = Face((x0, -48), (x1, -48))
        ops = [o for o in HALL_OPS if o[0] == 0 and x0 < o[1] < x1]
        holes = [(Ff.lx((o[1], -48)) - o[3] / 2, Ff.lx((o[1], -48)) + o[3] / 2, o[4], top_of(o[2], o[3], o[5])) for o in ops]
        x_end = Ff.L / 2 - (2.5 if x1 == 36 else 0.0)
        x_start = -Ff.L / 2
        holed_wall(A.stonework, Ff.f, x_start, x_end, 0.0, 2.5, 3.0, 38.8, holes, CORE_L)
        for za, zb in ((FL + 1.3, 21.8), (22.7, 37.4)):
            masonry(Ff.f, -Ff.L / 2, Ff.L / 2, za, zb, holes)
        for o, h in zip(ops, holes):
            dress(Ff.f, (h[0] + h[1]) / 2, o[2], o[3], o[4], o[5], True, 2.5)
    for x0, x1 in ((-35.6, -14), (14, 35.6)):
        for za, zb, d in ((FL - 0.15, FL + 1.3, 2.0), (21.8, 22.7, 2.2)):
            extrude(A.stonework, M, [(x0, -48.3), (x1, -48.3), (x1, -48 - d), (x0, -48 - d)], "z", za, zb, LIMED[0])
    # cornice with a corbel table round the eaves
    corbel_table(HALL, 38.0, 2.2, 3.4, skip=(2,))
    ring(A.stonework, HALL, -0.3, 2.9, 37.4, 38.8, TRIM, skip=(2,))
    A.use("Stone_Hall", "Body_Roofs")
    A.gable(M, 0, -25, 38.8, 72 + 2.6, 46, 22, GREENR, 2.4, 1.2, LIME[2], 3.8)
    for x in (-25, -11, 11, 25):
        dormer(x, -44.0, 43.5, GREENRD)
    for x in (-20, 20):
        dormer(x, -6.0, 43.5, GREENRD, PI)
    for x, top in ((-31, 68.0), (31, 66.0)):
        A.stack(M, x, -10, 42, top, 4.2)


def dormer(x, y, z, colours, face=0.0):
    """A stone dormer with an arched light and its own little tiled gable, standing on the roof slope."""
    f = M @ frame(x, y, z, face)
    A.box(A.R["Body_Roofs"], f, (0, 3.6, 1.0), (6.4, 8.0, 8.8), LIME[2])
    for s in (-1, 1):
        A.box(A.R["Body_Roofs"], f, (s * 3.0, -0.55, 1.0), (1.0, 0.9, 8.8), TRIM[0])
    extrude(A.glow, f, arch_pts(0, 0.2, 2.8, 1.5), "y", -0.32, -0.22, GLOW)
    A.box(A.R["Body_Roofs"], f, (0, -0.5, -0.2), (6.0, 1.1, 0.8), TRIM[1])
    A.gable(f @ frame(0, 3.0, 0, PI / 2), 0, 0, 5.4, 9.0, 6.4, 3.8, colours, 0.9, 0.7, LIME[2], 2.2)


def pavilion():
    A.use("Stone_Hall")
    ops = [(0, 0, "gate", 10.0, FL, FL + 10.6, True), (2, 0, "gate", 10.0, FL, FL + 10.6, True),
           (0, 0, "arch", 7.0, 24.6, 32.0, False), (1, -52, "arch", 3.2, 25.0, 30.0, False), (3, -52, "arch", 3.2, 25.0, 30.0, False)]
    walls(PAV, 3.0, 50.0, ops, core=CORE_L, mz={0: FL - 0.15, 1: FL - 0.15, 3: FL - 0.15, 2: 39.0},
          bands=((FL - 0.15, FL + 1.3, 2.0), (21.8, 22.7, 2.4), (37.6, 38.5, 2.4)), quoin=False, faces=(0, 1, 3), bskip=(0, 2))
    for za, zb, o in ((21.8, 22.7, 2.4), (37.6, 38.5, 2.4)):
        extrude(A.stonework, M, [(-13.7, -57.7), (13.7, -57.7), (13.7, -58 - o), (-13.7, -58 - o)], "z", za, zb, TRIM[0])
    for x0, x1 in ((-13.7, -5.0), (5.0, 13.7)):
        extrude(A.stonework, M, [(x0, -57.7), (x1, -57.7), (x1, -60.0), (x0, -60.0)], "z", FL - 0.15, FL + 1.3, LIMED[0])
    # back face (into the hall) is the hall's lining: a plain core with the gate
    Fb = Face(PAV[2], PAV[3])
    holed_wall(A.stonework, Fb.f, -Fb.L / 2, Fb.L / 2 - 2.5, 0.0, 2.5, 3.0, 50.0, [(-5, 5, FL, FL + 15.6)], CORE_L)
    spandrels(A.stonework, Fb.f, 0, FL + 10.6, 5.0, -0.0, 2.5, LIME[1])
    # attic block behind under the hall roof, so the pavilion roof never floats over the hall
    A.box(A.stonework, M, (0, -40.75, 44.4), (28.0, 9.5, 11.2), LIME[3])
    ring(A.stonework, PAV, -0.3, 3.0, 48.6, 50.0, TRIM, skip=(2,))
    # corner turrets with pinnacles
    for s in (-1, 1):
        cx, cy = s * 15.0, -59.0
        A.stonework = A.R["Stone_Hall"]
        A.tube(A.stonework, M, cx, cy, 3.0, 54.0, 2.5, 2.5, LIME[2], 12)
        for z in (FL + 1.0, 22.2, 38.0, 50.0):
            annulus(A.stonework, cx, cy, 2.2, 3.1, z - 0.4, z + 0.4, TRIM[0], 12)
        annulus(A.stonework, cx, cy, 2.2, 3.3, 53.6, 54.6, TRIM[1], 12)
        spire(cx, cy, 54.6, 2.9, 9.0, TEALD, 8, lambda t: (1 - t) ** 1.3, PI / 8, 1.8)
    # vestibule: ceiling, open door leaves, lantern
    A.use("Stone_Hall", "Body_Interior")
    A.box(A.stonework, M, (0, -51.75, 22.0), (23.0, 7.5, 1.2), CORE_L)
    for x in (-8, 0, 8):
        A.box(A.body, M, (x, -51.75, 20.95), (0.9, 7.48, 0.9), OAK)
    for s in (-1, 1):
        A.box(A.body, M, (s * 8.2, -55.2, FL + 7.3), (5.4, 0.5, 14.4), OAK2)
        for z in (FL + 2.0, FL + 12.0):
            A.box(A.props, M, (s * 8.2, -54.85, z), (5.0, 0.2, 0.5), IRON)
    A.box(A.props, M, (0, -51.75, 20.0), (0.3, 0.3, 1.2), IRON)
    lantern(M, 0, -51.75, 19.4, 1.1)
    # gable end over the door with a rose window, balcony, crest, banners, lanterns
    A.use("Stone_Hall", "Body_Roofs")
    rz = A.gable(M @ frame(0, 0, 0, PI / 2), -47.0, 0, 50.0, 22.0 + 3.6, 28.0 + 3.4, 16.0, GREENR, 1.8, 1.0, LIME[2], 3.4)
    gf = Face((-14, -59.6), (14, -59.6)).f
    extrude(A.glow, gf, circle(0, 55.5, 2.8, 20), "y", -0.4, -0.3, GLOW)
    for i in range(14):
        t = 2 * PI * i / 14
        A.box(A.stonework, gf, (math.cos(t) * 3.5, -0.75, 55.5 + math.sin(t) * 3.5), (1.5, 1.2, 1.1), LIME[i % 5], 0.0, Matrix.Rotation(-t, 3, "Y"))
    for i in range(4):
        A.box(A.stonework, gf, (0, -0.55 - 0.03 * i, 55.5), (5.6, 0.4, 0.32), TRIM[0], 0.0, Matrix.Rotation(PI * i / 4, 3, "Y"))
    A.props.blob(gf @ Vector((0, -0.9, 55.5)), 0.7, GOLD)
    f0 = Face(PAV[0], PAV[1]).f
    A.box(A.R["Body_Trim"], f0, (0, -3.3, 22.9), (17.0, 3.8, 0.8), LIME[2])
    for x in (-7.2, -3.6, 0, 3.6, 7.2):
        A.box(A.stonework, f0, (x, -2.4, 21.6), (1.2, 3.4, 1.8), LIMED[0])
    balustrade((-8.2, -62.7), (8.2, -62.7), 23.3, 2.8)
    for s in (-1, 1):
        balustrade((s * 8.2, -61.9), (s * 8.2, -59.8), 23.3, 2.8)
    extrude(A.props, f0, star(0, 42.8, 2.4, 1.0, 8), "y", -2.3, -1.95, GOLD)
    extrude(A.props, f0, circle(0, 42.8, 1.0, 12), "y", -2.45, -2.25, ROYAL)
    for s in (-1, 1):
        banner(f0, s * 9.6, -2.6, 46.0, 4.2, 17.0, ROYAL)
        wall_lantern(f0, s * 7.4, 12.6)


def hall_interior():
    A.use("Stone_Hall", "Body_Interior")
    room = [(-33.5, -4.5), (33.5, -4.5), (33.5, -45.5), (-33.5, -45.5)]
    n = len(room)
    for i in range(n):
        F = Face(room[i], room[(i + 1) % n])
        holes = []
        for o in HALL_OPS:
            fi, along, kind, w, sill, spring, thru = o
            p = {0: (along, -45.5), 1: (33.5, along), 3: (-33.5, along)}.get(fi)
            if p and on_line(p, room[i], room[(i + 1) % n]):
                x = F.lx(p)
                holes.append((x - w / 2, x + w / 2, sill, top_of(kind, w, spring)))
        if i == 2:
            holes.append((-5.0, 5.0, FL, FL + 15.6))
        x1 = F.L / 2 - 0.3
        holed_wall(A.body, F.f, -F.L / 2, x1, -0.3, 0.0, FL, CEIL, holes, PLASTER_IN)
        holed_wall(A.body, F.f, -F.L / 2 + 0.6, x1 - 0.3, -0.55, -0.3, FL, FL + 4.2, holes, OAK2)
        holed_wall(A.body, F.f, -F.L / 2 + 0.6, x1 - 0.3, -0.75, -0.55, FL + 4.2, FL + 4.7, holes, OAK)
        for h in holes:
            spandrels(A.body, F.f, (h[0] + h[1]) / 2, h[3] - (h[1] - h[0]) / 2, (h[1] - h[0]) / 2, -0.3, 0.0, PLASTER_IN)
        ring_y = -0.5
        A.box(A.body, F.f, ((-F.L / 2 + x1) / 2, ring_y + 0.1, CEIL - 0.6), (x1 + F.L / 2, 0.8, 1.2), TRIM[0])
    # pilasters between the side windows, with gold capitals
    for sx in (-1, 1):
        for y in (-44.0, -32.0, -20.0, -8.0):
            if (sx > 0 and y > -36) or (sx < 0 and y == -20.0):
                continue
            A.box(A.body, M, (sx * 32.85, y, (FL + CEIL) / 2), (0.7, 1.8, CEIL - FL - 1.3), TRIM[1])
            A.box(A.props, M, (sx * 32.6, y, CEIL - 2.2), (0.6, 2.4, 0.8), GOLD)
    # ceiling and beams
    A.box(A.body, M, (0, -25.0, CEIL + 0.5), (67.0, 41.0, 1.0), OAK2)
    for x in range(-28, 29, 8):
        A.box(A.body, M, (x, -25.0, CEIL - 0.7), (1.2, 40.4, 1.4), OAK)
        for y, s in ((-44.9, 1), (-5.1, -1)):
            A.beam(M, (x, y, CEIL - 4.6), (x, y + s * 2.4, CEIL - 1.4), 0.7, 0.7, OAK2, (1, 0, 0), A.body)
    for y in (-35.0, -15.0):
        A.box(A.body, M, (0, y, CEIL - 0.45), (66.4, 0.9, 0.9), OAK)
    # carpet from the gate to the throne, the dais and the throne
    A.box(A.props, M, (0, -38.5, FL + 0.04), (6.6, 37.0, 0.08), GOLD)
    A.box(A.props, M, (0, -38.5, FL + 0.1), (5.6, 36.6, 0.08), WINE)
    A.box(A.body, M, (0, -16.7, FL + 0.45), (20.0, 8.6, 0.9), LIME[2])
    A.box(A.body, M, (0, -15.6, FL + 1.35), (14.0, 6.2, 0.9), TRIM[0])
    A.box(A.props, M, (0, -15.6, FL + 1.84), (12.4, 5.6, 0.08), WINE)
    tz = FL + 1.8
    A.box(A.body, M, (0, -14.4, tz + 1.2), (4.2, 3.0, 2.4), GOLD)
    A.box(A.body, M, (0, -13.2, tz + 4.8), (4.2, 0.8, 7.2), GOLD)
    A.box(A.props, M, (0, -14.6, tz + 2.55), (3.4, 2.4, 0.5), WINE)
    A.box(A.props, M, (0, -13.7, tz + 5.0), (3.0, 0.3, 5.0), WINE)
    for s in (-1, 1):
        A.box(A.body, M, (s * 2.3, -14.4, tz + 3.1), (0.5, 3.0, 0.6), GOLD)
    extrude(A.props, M @ frame(0, -13.2, 0), star(0, tz + 9.0, 1.4, 0.6, 5), "y", -0.45, 0.45, GOLD)
    # gallery on columns along the back wall, reached by the stair on the east wall
    A.use("Stone_Hall", "Body_Interior")
    A.box(A.stonework, M, (0, -8.4, GAL - 0.6), (66.4, 7.2, 1.2), LIME[2])
    A.box(A.stonework, M, (-3.4, -12.15, GAL - 1.0), (59.6, 0.7, 1.9), TRIM[0])
    for x in (-24, -10, 10, 24):
        A.tube(A.stonework, M, x, -10.8, FL + 0.8, GAL - 2.0, 0.9, 0.9, LIME[2], 12)
        A.box(A.stonework, M, (x, -10.8, GAL - 1.6), (2.4, 2.4, 0.8), TRIM[0])
        A.box(A.stonework, M, (x, -10.8, FL + 0.4), (2.4, 2.4, 0.8), TRIM[1])
    balustrade((-33.0, -11.6), (26.0, -11.6), GAL, 3.0, g=A.R["Body_Interior"])
    steps, rise, tread = 12, (GAL - FL) / 12, 2.4
    y0 = -12.0 - steps * tread
    for k in range(steps):
        top = FL + (k + 1) * rise
        A.box(A.stonework, M, (29.9, y0 + (k + 0.5) * tread, (FL - 0.25 + top) / 2), (6.6, tread, top - FL + 0.25), LIME[2] if k % 2 else TRIM[1])
        hh = top + 2.8 + 0.06 * (k % 2) - FL
        A.box(A.body, M, (26.3, y0 + (k + 0.5) * tread, FL + hh / 2), (0.6, tread, hh), LIMED[k % 2])
    A.beam(M, (26.3, y0, FL + rise + 3.0), (26.3, -12.0, GAL + 3.0), 0.7, 0.9, TRIM[0], (1, 0, 0), A.body)
    # doors into the keep (closed), the hearth, banners, tables, chandeliers
    for x, z in ((0, GAL), (-18, FL), (18, FL)):
        f = Face((x - 3, -4.8), (x + 3, -4.8)).f
        extrude(A.body, f, arch_pts(0, z, z + 6.5, 2.6), "y", -0.5, -0.05, OAK2)
        for zz in (z + 1.5, z + 5.5):
            A.box(A.props, f, (0, -0.6, zz), (4.4, 0.15, 0.4), IRON)
    hf = Face((-33.2, -24.0), (-33.2, -16.0)).f
    A.box(A.body, hf, (0, -1.2, FL + 0.5), (8.4, 2.4, 1.0), LIMED[0])
    for s in (-1, 1):
        A.box(A.body, hf, (s * 3.4, -1.1, FL + 3.8), (1.4, 2.2, 5.6), LIME[2])
    A.box(A.body, hf, (0, -1.3, FL + 7.2), (8.8, 2.6, 1.4), TRIM[0])
    extrude(A.body, hf, [(-4.2, FL + 7.9), (4.2, FL + 7.9), (2.6, FL + 15.0), (-2.6, FL + 15.0)], "y", -2.0, 0.0, LIME[3])
    for i in range(6):
        A.glow.blob(hf @ Vector((rng.uniform(-1.6, 1.6), -0.9, FL + 1.6 + rng.uniform(0, 1.2))), rng.uniform(0.5, 0.8), GLOW, 1.3)
    for y in (-32.0, -20.0):
        banner(Face((-33.2, y - 3), (-33.2, y + 3)).f, 0, -0.35, CEIL - 3.0, 4.0, 13.0, ROYAL)
    banner(Face((33.2, -29.0), (33.2, -35.0)).f, 0.0, -0.35, CEIL - 3.0, 4.0, 11.0, WINE)
    banner(M @ frame(0, -12.6, 0), 0, -0.1, GAL - 1.6, 7.0, 9.0, ROYAL)
    for x in (-14.0, 14.0):
        A.box(A.body, M, (x, -33.0, FL + 3.3), (4.2, 17.0, 0.5), LIGHTWOOD)
        for sy in (-1, 1):
            for sx in (-1, 1):
                A.box(A.body, M, (x + sx * 1.6, -33.0 + sy * 7.6, FL + 1.55), (0.6, 0.6, 3.0), OAK)
            A.box(A.body, M, (x + sy * 3.4, -33.0, FL + 1.8), (1.3, 15.0, 0.4), OAK2)
            for yy in (-39.0, -27.0):
                A.box(A.body, M, (x + sy * 3.4, yy, FL + 0.8), (1.0, 0.5, 1.6), OAK)
        for k in range(5):
            A.tube(A.props, M, x + rng.uniform(-0.8, 0.8), -40.0 + k * 3.5, FL + 3.55, FL + 4.6, 0.3, 0.3, GOLD, 8)
            A.glow.blob(M @ Vector((x, -38.5 + k * 3.5, FL + 3.9)), 0.25, GLOW)
    for cy in (-39.0, -27.0):
        for k in range(10):
            t = 2 * PI * k / 10
            A.box(A.props, M, (math.cos(t) * 3.4, cy + math.sin(t) * 3.4, 25.6 + 0.06 * (k % 2)), (2.2, 0.3, 0.3), GOLD, 0.0, Matrix.Rotation(t + PI / 2, 3, "Z"))
            A.box(A.glow, M, (math.cos(t + PI / 10) * 3.5, cy + math.sin(t + PI / 10) * 3.5, 26.2), (0.35, 0.35, 0.9), GLOW)
            if k % 2 == 0:
                A.beam(M, (math.cos(t) * 3.3, cy + math.sin(t) * 3.3, 25.7), (0, cy, 29.0), 0.14, 0.14, IRON, (0, 0, 1), A.props)
        A.box(A.props, M, (0, cy, 31.9), (0.25, 0.25, 5.8), IRON)


def on_line(p, a, b):
    p, a, b = Vector(p), Vector(a), Vector(b)
    ab = b - a
    t = (p - a).dot(ab) / ab.length_squared
    return -0.01 <= t <= 1.01 and (a + ab * t - p).length < 0.05


# -- the keep and its towers -------------------------------------------------------------------------------------------------
KEEP = rect(-28, -2, 28, 42)
ROYAL_T = rect(-39, 25, -21, 43)


def keep():
    A.use("Stone_Keep", "Body_Roofs")
    ops = [(1, 2, "rect", 3.0, 12.0, 16.0, False), (1, 2, "arch", 4.4, 29.0, 36.5, False), (1, 2, "arch", 4.0, 50.0, 56.0, False),
           (1, 22, "arch", 4.0, 29.0, 36.5, False), (1, 22, "arch", 3.6, 50.0, 55.0, False),
           (2, 0, "door", 6.4, FL, FL + 8.4, False), (2, 0, "arch", 5.0, 28.5, 36.0, False), (2, 0, "arch", 4.0, 50.0, 56.0, False),
           (2, 12, "rect", 3.0, 13.0, 17.0, False), (2, 12, "arch", 4.0, 29.0, 36.5, False), (2, -12, "arch", 4.0, 29.0, 36.5, False),
           (2, -12, "arch", 3.6, 50.0, 55.0, False), (2, 12, "arch", 3.6, 50.0, 55.0, False),
           (3, 14, "rect", 3.0, 12.0, 16.0, False), (3, 14, "arch", 4.4, 29.0, 36.5, False), (3, 3, "arch", 4.0, 50.0, 56.0, False),
           (3, 14, "arch", 3.6, 50.0, 55.0, False),
           (0, -14, "arch", 4.0, 48.0, 55.0, False), (0, 14, "arch", 4.0, 48.0, 55.0, False)]
    walls(KEEP, 3.2, 66.0, ops, T=3.0, mz={0: 40.0, 1: FL - 0.15, 2: FL - 0.15, 3: FL - 0.15},
          bands=((FL - 0.15, FL + 1.4, 2.0), (24.6, 25.5, 2.2), (46.6, 47.5, 2.2)), big=4.8, courses=(2.25, 2.5, 2.75))
    corbel_table(KEEP, 66.0, 2.8, 3.3)
    parapet(KEEP, 66.0, -0.4, 3.6, 3.4)
    hip(0, 20, 67.0, 49.0, 37.0, 24.0, GREENRD + GREENR[:2], 1.0, 3.8)
    # the royal crest on the keep front, over the hall roof, and a balcony at the back
    kf = Face(KEEP[0], KEEP[1]).f
    A.box(A.stonework, kf, (0, -2.0, 72.75), (11.0, 3.2, 6.7), LIME[2])
    extrude(A.stonework, kf, [(-6.2, 76.1), (6.2, 76.1), (0, 80.0)], "y", -3.75, -0.2, TRIM[0])
    A.props.blob(kf @ Vector((0, -2.0, 80.6)), 0.8, GOLD)
    extrude(A.props, kf, circle(0, 73.0, 4.2, 24), "y", -3.85, -3.62, GOLD)
    extrude(A.props, kf, circle(0, 73.0, 3.6, 20), "y", -4.0, -3.8, ROYAL)
    extrude(A.props, kf, star(0, 73.0, 3.2, 1.3, 8), "y", -4.25, -3.95, GOLD)
    bf = Face(KEEP[2], KEEP[3]).f
    A.box(A.R["Body_Trim"], bf, (0, -3.0, 27.0), (12.0, 4.4, 0.8), LIME[2])
    for x in (-4.5, -1.5, 1.5, 4.5):
        A.box(A.stonework, bf, (x, -2.4, 25.8), (1.1, 3.6, 1.6), LIMED[1])
    balustrade((-6.0, 46.6), (6.0, 46.6), 27.4, 2.6)
    for s in (-1, 1):
        balustrade((s * 6.0, 45.8), (s * 6.0, 43.6), 27.4, 2.6)
    banner(bf, 0, -2.0, 24.0, 4.6, 12.0, ROYAL)
    for s in (-1, 1):
        wall_lantern(bf, s * 5.2, FL + 6.4)
    # bartizans on the two front corners, corbelled out over the hall roof
    for s, prof, hh, col in ((-1, None, 11.0, TEAL), (1, lambda t: (1 - t) ** 0.8 * (1 + 0.9 * t * (1 - t)), 9.0, TEALD)):
        cx, cy = s * 29.6, -3.6
        A.stonework = A.R["Stone_Keep"]
        for k in range(5):
            A.tube(A.stonework, M, cx, cy, 56.0 + k * 0.9, 56.9 + k * 0.9, 0.8 + k * 0.6, 0.8 + k * 0.6, LIMED[k % 3], 12)
        A.tube(A.stonework, M, cx, cy, 60.5, 72.0, 3.4, 3.4, LIME[2], 14)
        annulus(A.stonework, cx, cy, 3.1, 4.0, 71.6, 72.6, TRIM[0], 14)
        for k in range(4):
            t = PI / 4 + k * PI / 2
            A.box(A.glow, M @ frame(cx, cy, 0, t), (3.42, 0, 66.5), (0.12, 0.8, 2.6), GLOW)
        spire(cx, cy, 72.6, 4.2, hh, col, 0, prof, 0.0, 2.0)


def royal_tower():
    A.use("Stone_Keep")
    ops = [(3, 34, "slit", 1.4, 20.0, 24.0, False), (3, 34, "slit", 1.4, 44.0, 48.0, False), (3, 34, "arch", 3.6, 78.0, 85.0, False),
           (3, 34, "arch", 3.6, 96.0, 102.0, False), (2, -30, "slit", 1.4, 30.0, 34.0, False), (2, -30, "slit", 1.4, 54.0, 58.0, False),
           (2, -30, "arch", 3.6, 78.0, 85.0, False), (2, -30, "arch", 3.6, 96.0, 102.0, False),
           (0, -30, "arch", 3.6, 78.0, 85.0, False), (1, 34, "arch", 3.6, 78.0, 85.0, False), (1, 34, "slit", 1.4, 96.0, 100.0, False)]
    walls(ROYAL_T, 3.0, 110.0, ops, T=2.5, mz={0: FL - 0.15, 1: 66.4, 2: FL - 0.15, 3: FL - 0.15}, mholes={0: [(1.4, 10.0, -5, 66.4)]},
          bands=((FL - 0.15, FL + 1.4, 2.0), (34.6, 35.4, 2.1), (66.6, 67.5, 2.2), (90.6, 91.5, 2.3)), big=4.2)
    corbel_table(ROYAL_T, 110.0, 2.8, 3.0)
    A.box(A.stonework, M, (-30.0, 34.0, 109.6), (13.0, 13.0, 0.8), LIME[3])
    parapet(ROYAL_T, 110.0, -0.4, 3.5, 3.2)
    # the clock on the front face, looking east over the castle
    cf = Face(ROYAL_T[0], ROYAL_T[1]).f
    extrude(A.stonework, cf, circle(0, 99.5, 5.0, 24), "y", -2.4, -1.5, TRIM[0])
    extrude(A.props, cf, circle(0, 99.5, 4.3, 24), "y", -2.6, -2.35, hexc("F3EEDF"))
    extrude(A.props, cf, circle(0, 99.5, 4.6, 24), "y", -2.5, -2.38, GOLD)
    for k in range(12):
        t = 2 * PI * k / 12
        A.box(A.props, cf, (math.cos(t) * 3.6, -2.68, 99.5 + math.sin(t) * 3.6), (0.5 if k % 3 else 0.7, 0.1, 0.5 if k % 3 else 1.0), DARKC)
    A.box(A.props, cf, (0.9, -2.78, 100.6), (0.4, 0.1, 3.4), DARKC, 0.0, Matrix.Rotation(-0.7, 3, "Y"))
    A.box(A.props, cf, (-0.2, -2.82, 101.2), (0.3, 0.1, 3.6), DARKC, 0.0, Matrix.Rotation(0.1, 3, "Y"))
    A.props.blob(cf @ Vector((0, -2.85, 99.5)), 0.45, GOLD)
    # octagonal belfry, corner pinnacles, the tall flared spire
    cx, cy = -30.0, 34.0
    oct8 = [(cx + 7.4 * math.cos(PI / 8 + k * PI / 4), cy + 7.4 * math.sin(PI / 8 + k * PI / 4)) for k in range(8)]
    bops = [(k, ("lx", 0.0), "arch", 2.8, 116.0, 122.0, False) for k in range(8)]
    walls(oct8, 108.0, 126.0, bops, T=2.0, mz={"all": 113.6}, bands=((125.0, 126.4, 1.6),), big=3.0, courses=(1.75, 2.0), quoin=False)
    for k in range(8):
        F = Face(oct8[k], oct8[(k + 1) % 8])
        A.box(A.props, F.f, (0, -0.25, 121.0), (0.25, 0.2, 9.0), IRON)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        px, py = cx + sx * 9.6, cy + sy * 9.6
        A.tube(A.stonework, M, px, py, 113.0, 118.0, 1.4, 1.4, LIME[2], 8)
        spire(px, py, 118.0, 1.7, 7.0, TEAL, 8, lambda t: 1 - t, PI / 8, 1.6)
    spire(cx, cy, 126.2, 9.0, 27.5, TEAL + TEALD[:1], 8, lambda t: (1 - t) ** 1.55, PI / 8, 2.6, pennant=ROYAL)


def round_tower():
    cx, cy, r = 34.0, 36.0, 10.0
    wins = [(-PI / 2, "slit", 1.4, 18.0, 22.0), (0.0, "slit", 1.4, 26.0, 30.0), (0.0, "arch", 3.6, 46.0, 52.0), (PI / 2, "arch", 3.6, 40.0, 46.0),
            (-PI / 2, "door", 3.8, 60.0, 64.6), (0.6, "arch", 3.4, 70.0, 76.0), (PI * 0.8, "slit", 1.4, 64.0, 68.0)]
    drum(cx, cy, r, -2.3, 82.0, 22, ((FL - 0.15, FL + 1.3, 2.0), (36.6, 37.5, 2.1), (58.0, 58.9, 2.2)), wins, mz=FL - 0.15)
    drum_top(cx, cy, r, 82.0)
    spire(cx, cy, 85.4, 9.2, 28.0, TEALD, 0, lambda t: (1 - t) ** 1.25, 0.0, 2.5, pennant=GOLD)
    # balcony on the east side at the door
    f = drum_face(cx, cy, r, -PI / 2)
    A.box(A.R["Body_Trim"], f, (0, -2.6, 59.6), (9.0, 4.4, 0.8), LIME[2])
    for x in (-3.0, 0.0, 3.0):
        A.box(A.stonework, f, (x, -2.0, 58.4), (1.1, 3.4, 1.6), LIMED[0])
    balustrade((cx - 4.5, cy - r - 4.6), (cx + 4.5, cy - r - 4.6), 60.0, 2.6)


def stair_turret():
    cx, cy, r = 31.6, 12.0, 4.8
    octo = [(cx + r * math.cos(k * PI / 4), cy + r * math.sin(k * PI / 4)) for k in range(8)]
    ops = [(k, ("lx", 0.0), "slit", 1.2, z, z + 2.8, False) for k, z in ((0, 16.0), (1, 27.0), (7, 38.0), (0, 50.0), (1, 61.0), (7, 70.0))]
    A.use("Stone_Keep")
    walls(octo, 3.0, 76.0, ops, T=2.0, mz={"all": FL - 0.15, 3: 66.5, 4: 66.5}, bands=((66.6, 67.5, 1.9),), big=3.0,
          courses=(1.75, 2.0, 2.25), quoin=False)
    ring(A.stonework, octo, -0.4, 2.6, 76.0, 77.4, TRIM)
    spire(cx, cy, 77.4, 6.8, 13.0, TEAL, 8, lambda t: (1 - t) ** 0.8 * (1 + 0.8 * t * (1 - t)), 0.0, 2.2, pennant=WINE)


def corner_towers():
    # west: a tall drum with a cone on an eaves ring
    cx, cy, r = -40.0, -50.0, 8.0
    wins = [(-PI / 2, "arch", 3.0, 24.0, 29.0), (-0.9, "slit", 1.3, 14.0, 17.0), (PI, "arch", 3.0, 36.0, 41.0),
            (-PI / 2, "arch", 3.2, 40.0, 46.0), (1.2, "slit", 1.3, 30.0, 33.0), (PI / 2, "arch", 3.0, 24.0, 29.0)]
    drum(cx, cy, r, -2.4, 52.0, 18, ((FL - 0.15, FL + 1.3, 1.9), (21.8, 22.7, 2.2), (37.6, 38.5, 2.2)), wins, mz=FL - 0.15)
    eaves_ring(cx, cy, r, 52.0)
    spire(cx, cy, 52.4, 10.2, 25.0, TEAL, 0, lambda t: (1 - t) ** 1.35, 0.0, 2.4, pennant=ROYAL)
    # east: a shorter drum with a parapet and a bell roof inside it
    cx, cy, r = 40.0, -50.0, 7.5
    wins = [(-PI / 2, "arch", 3.0, 24.0, 29.0), (-PI / 2 - 0.9, "slit", 1.3, 14.0, 17.0), (0.0, "arch", 3.0, 30.0, 35.0),
            (-0.8, "slit", 1.3, 38.0, 41.0), (PI / 2, "arch", 3.0, 24.0, 29.0)]
    drum(cx, cy, r, -2.6, 44.0, 18, ((FL - 0.15, FL + 1.3, 1.9), (21.8, 22.7, 2.2)), wins, mz=FL - 0.15)
    drum_top(cx, cy, r, 44.0, n=18)
    spire(cx, cy, 47.3, 6.9, 15.0, TEALD, 0, lambda t: (1 - t) ** 0.75 * (1 + 1.0 * t * (1 - t)), 0.0, 2.2, pennant=GOLD)


# -- the wings -----------------------------------------------------------------------------------------------------------------
WW = rect(-72, -98, -44, -40)
EW = rect(44, -94, 70, -40)
EWT = rect(57, -103, 71, -89)


def buttress(F, x, top=20.0, z0=-0.6):
    """Three stepped tiers with sloped weatherings."""
    g = F.f @ frame(x, 0, 0)
    tiers = ((3.8, 3.8, z0, top * 0.38), (3.2, 2.9, top * 0.38 + 1.05, top * 0.7), (2.7, 2.0, top * 0.7 + 1.05, top))
    for i, (wid, dep, za, zb) in enumerate(tiers):
        A.box(A.stonework, g, (0, -dep / 2 - 1.3, (za + zb) / 2), (wid, dep + 2.6, zb - za), LIME[(i + 1) % 5])
        nxt = tiers[i + 1][1] if i < 2 else 0.4
        extrude(A.stonework, g, [(-dep - 1.3, zb), (0.0, zb), (0.0, zb + 1.0), (-nxt - 1.3, zb + 1.0)], "x", -wid / 2, wid / 2, TRIM[i % 2])


def west_wing():
    A.use("Stone_Wings", "Body_Roofs")
    ops = [(0, -58, "door", 5.0, 0.0, 7.0, False), (0, -51, "arch", 3.6, 15.5, 21.5, False),
           (1, -90, "rect", 3.6, 3.6, 9.4, False), (1, -80, "rect", 3.6, 3.6, 9.4, False), (1, -70, "door", 5.0, 0.0, 7.4, False),
           (1, -90, "arch", 4.0, 15.5, 21.8, False), (1, -80, "arch", 4.0, 15.5, 21.8, False), (1, -70, "arch", 4.0, 15.5, 21.8, False),
           (1, -60, "arch", 4.0, 15.5, 21.8, False),
           (2, -64, "arch", 3.6, 15.5, 21.5, False), (2, -54, "arch", 3.6, 15.5, 21.5, False), (2, -64, "rect", 3.2, 3.6, 9.0, False),
           (3, -54, "arch", 3.6, 15.5, 21.5, False), (3, -66, "arch", 3.6, 15.5, 21.5, False), (3, -78, "arch", 3.6, 15.5, 21.5, False),
           (3, -54, "rect", 3.2, 3.6, 9.0, False), (3, -66, "rect", 3.2, 3.6, 9.0, False), (3, -78, "rect", 3.2, 3.6, 9.0, False)]
    walls(WW, -1.5, 28.0, ops, mz={"all": -0.6}, bands=((-0.6, 1.4, 2.1), (12.8, 13.7, 2.2)), big=4.2)
    corbel_table(WW, 27.2, 1.9, 3.4, skip=(0, 2))
    ring(A.stonework, WW, -0.3, 2.6, 26.8, 28.0, TRIM, skip=(0, 2))
    F3 = Face(WW[3], WW[0])
    for y in (-48, -60, -72, -84):
        buttress(F3, F3.lx((-72, y)), 24.0)
    A.gable(M @ frame(0, 0, 0, PI / 2), -69.0, 58.0, 28.0, 58.0 + 3.4, 28.0 + 3.4, 16.0, GREENR, 2.2, 1.2, LIME[2], 3.8)
    # rose window and balcony on the front gable, dormers, chimneys
    gf = Face((-72, -99.75), (-44, -99.75)).f
    extrude(A.glow, gf, circle(0, 34.2, 2.6, 18), "y", -0.4, -0.3, GLOW)
    for i in range(12):
        t = 2 * PI * i / 12
        A.box(A.stonework, gf, (math.cos(t) * 3.3, -0.75, 34.2 + math.sin(t) * 3.3), (1.4, 1.2, 1.1), LIME[i % 5], 0.0, Matrix.Rotation(-t, 3, "Y"))
    A.props.blob(gf @ Vector((0, -0.9, 34.2)), 0.55, GOLD)
    banner(Face(WW[0], WW[1]).f, 0, -2.4, 26.0, 4.0, 9.0, WINE)
    for y in (-88, -72, -56):
        dormer(-48.0, y, 32.0, GREENRD, PI / 2)
    for y in (-80, -62):
        dormer(-68.0, y, 32.0, GREENRD, -PI / 2)
    A.use("Stone_Wings")
    A.stack(M, -64, -46, 34, 48, 3.8)
    A.stack(M, -52, -92, 34, 47, 3.6)
    for y in (-85.0, -75.0):
        wall_lantern(Face(WW[1], WW[2]).f, Face(WW[1], WW[2]).lx((-44, y)), 8.6)
    # the front corner tower with a slender cone
    cx, cy, r = -71.0, -97.0, 8.4
    wins = [(-PI / 2, "arch", 3.0, 18.0, 23.0), (PI, "slit", 1.3, 10.0, 13.0), (-PI / 2 - 0.7, "slit", 1.3, 30.0, 33.0),
            (PI * 0.85, "arch", 3.0, 30.0, 35.0), (-PI / 2, "arch", 2.6, 36.0, 40.0)]
    drum(cx, cy, r, -2.0, 44.0, 18, ((-0.6, 1.4, 2.0), (26.6, 27.5, 2.2)), wins, mz=-0.6, g=A.R["Stone_Wings"])
    eaves_ring(cx, cy, r, 44.0)
    spire(cx, cy, 44.4, 10.4, 21.0, TEAL, 0, lambda t: (1 - t) ** 1.7 * 0.8 + 0.2 * (1 - t), 0.0, 2.4, pennant=WINE)


def east_wing():
    A.use("Stone_Wings", "Body_Roofs")
    bays = [-88.1, -81.3, -74.5, -67.7, -60.9]
    ops = [(3, y, "gate", 4.6, 0.6, 8.6, True) for y in bays] + [(3, y, "arch", 3.6, 14.4, 19.6, False) for y in bays] + \
          [(0, 50.5, "arch", 3.6, 14.4, 19.6, False), (0, 50.5, "rect", 3.0, 4.0, 9.0, False),
           (1, -78, "arch", 3.6, 14.4, 19.6, False), (1, -66, "arch", 3.6, 14.4, 19.6, False), (1, -54, "arch", 3.6, 14.4, 19.6, False),
           (1, -78, "rect", 3.0, 4.0, 9.0, False), (1, -66, "rect", 3.0, 4.0, 9.0, False), (1, -54, "rect", 3.0, 4.0, 9.0, False),
           (2, 62, "arch", 3.6, 14.4, 19.6, False), (2, 53, "arch", 3.6, 14.4, 19.6, False), (2, 62, "rect", 3.0, 4.0, 9.0, False)]
    walls(EW, -1.9, 24.0, ops, core=LIMED[1], mz={"all": -0.6}, bands=((-0.6, 0.6, 2.0), (11.8, 12.6, 2.2)), big=4.0)
    corbel_table(EW, 23.2, 1.9, 3.4, skip=(0, 2))
    ring(A.stonework, EW, -0.3, 2.6, 22.8, 24.0, TRIM, skip=(0, 2))
    F1 = Face(EW[1], EW[2])
    for y in (-72.0, -60.0, -48.0):
        buttress(F1, F1.lx((70, y)), 20.0)
    # the open arcade (loggia): back wall, end wall, floor, ceiling with ribs, benches and lanterns
    A.use("Stone_Wings", "Body_Interior")
    A.box(A.stonework, M, (48.75, -74.5, 0.05), (4.5, 34.0, 1.1), LIME[2])
    A.box(A.stonework, M, (52.25, -74.5, 6.0), (2.5, 34.0, 12.6), LIME[3])
    A.box(A.stonework, M, (48.75, -56.25, 6.0), (4.5, 2.5, 12.6), LIME[3])
    A.box(A.stonework, M, (48.75, -74.5, 12.15), (4.5, 34.0, 0.9), LIME[2])
    for y in bays[:-1]:
        A.box(A.stonework, M, (48.75, y + 3.4, 11.2), (4.5, 1.2, 1.0), TRIM[0])
    for y in bays:
        if y in (-81.3, -67.7):
            continue
        A.box(A.body, M, (50.4, y, 1.35), (1.4, 4.0, 0.4), LIGHTWOOD)
        for dy in (-1.6, 1.6):
            A.box(A.body, M, (50.4, y + dy, 0.85), (1.2, 0.5, 0.6), OAK)
    for y in bays:
        A.box(A.props, M, (48.75, y, 11.2), (0.25, 0.25, 0.6), IRON)
        lantern(M, 48.75, y, 10.9, 0.7)
    for y in (-81.3, -67.7):
        f = Face((51.0, y + 3), (51.0, y - 3)).f
        extrude(A.body, f, arch_pts(0, 0.6, 6.6, 1.8), "y", -0.4, 0.0, OAK2)
        A.box(A.props, f, (0, -0.5, 3.0), (3.4, 0.15, 0.35), IRON)
    A.use("Stone_Wings", "Body_Roofs")
    A.gable(M @ frame(0, 0, 0, PI / 2), -67.0, -57.0, 24.0, 54.0 + 3.4, 26.0 + 3.4, 14.0, TERRA, 2.0, 1.2, LIME[2], 3.8)
    for y in (-82.0, -66.0, -52.0):
        dormer(48.0, y, 29.5, TEAL, -PI / 2)
    A.use("Stone_Wings")
    A.stack(M, 62, -46, 30, 41, 3.6)
    # the square front tower with a flared pyramid
    ops = [(0, 64, "arch", 3.6, 16.0, 22.0, False), (0, 64, "arch", 3.6, 32.0, 38.0, False), (0, 64, "door", 4.4, 0.0, 6.4, False),
           (1, -96, "arch", 3.4, 26.0, 32.0, False), (3, -98, "arch", 3.4, 26.0, 32.0, False)]
    walls(EWT, -1.7, 46.0, ops, mz={"all": -0.6}, bands=((-0.6, 0.8, 2.1), (24.6, 25.5, 2.2), (40.6, 41.5, 2.2)), big=4.0)
    ring(A.stonework, EWT, -0.3, 2.9, 45.0, 46.4, TRIM)
    spire(64.0, -96.0, 46.4, 12.0, 22.0, TEAL, 4, lambda t: (1 - t) ** 1.9 * 0.7 + 0.3 * (1 - t), PI / 4, 3.0, pennant=ROYAL)
    banner(Face(EWT[0], EWT[1]).f, 0, -2.4, 44.0, 4.2, 13.0, ROYAL)


# -- the back of the castle ---------------------------------------------------------------------------------------------------
def back_and_garden():
    A.use("Stone_Base", "Body_Trim")
    n, rise, tread = 4, FL / 5, 2.8
    for k in range(n):
        top = FL - (k + 1) * rise
        y1 = 50.0 + (k + 1) * tread
        w = 18.0 - 0.1 * k
        A.box(A.stonework, M, (0, (49.6 - 0.07 * k + y1) / 2, (top - 1.0 - 0.05 * k) / 2), (w, y1 - 49.6 + 0.07 * k, top + 1.0 + 0.05 * k),
              LIME[2] if k % 2 else TRIM[1])
    balustrade((-43.2, 49.2), (-9.6, 49.2), FL)
    balustrade((9.6, 49.2), (24.0, 49.2), FL)
    balustrade((-43.2, -39.0), (-43.2, 47.0), FL)
    # the royal garden: a fountain, hedge parterres, topiary and two trees
    A.use("Stone_Base", "Body_Trim")
    gx, gy = 0.0, 86.0
    annulus(A.stonework, gx, gy, 6.6, 8.0, -0.6, 1.8, LIME[2], 28)
    A.tube(A.stonework, M, gx, gy, -0.5, 0.6, 6.7, 6.7, LIMED[1], 28)
    A.tube(A.props, M, gx, gy, 0.62, 1.2, 6.6, 6.6, WATER[0], 28)
    A.tube(A.stonework, M, gx, gy, 0.6, 5.0, 1.3, 1.0, LIME[2], 12)
    A.tube(A.stonework, M, gx, gy, 5.0, 5.8, 1.0, 3.4, TRIM[0], 16)
    A.tube(A.props, M, gx, gy, 5.8, 6.1, 3.2, 3.2, WATER[1], 16)
    A.tube(A.stonework, M, gx, gy, 6.1, 8.6, 0.6, 0.5, LIME[2], 10)
    extrude(A.props, M @ frame(gx, gy, 0), star(0, 10.0, 1.6, 0.6, 5), "y", -0.3, 0.3, GOLD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = gx + sx * 20, gy + sy * 12
            for k, (dx, dy, w, d) in enumerate(((0, sy * 6.0, 22.0, 1.8), (sx * 10.2, 0, 1.8, 13.0))):
                A.box(A.R["Body_Trim"], M, (cx + dx, cy + dy, 0.8 + 0.08 * k), (w, d, 1.6 + 0.16 * k), rng.choice(HEDGE))
            for i in range(9):
                A.props.blob(M @ Vector((cx + rng.uniform(-8, 8), cy + rng.uniform(-4, 4), 0.4)), rng.uniform(0.5, 0.8), rng.choice(FLOWER + LEAF[:1]), 0.7)
            tx, ty = gx + sx * 10, gy + sy * 6.5
            A.box(A.R["Stone_Base"], M, (tx, ty, 0.5), (2.4, 2.4, 1.6), LIMED[0])
            spire(tx, ty, 1.3, 1.8, 5.5, HEDGE, 0, lambda t: (1 - t) ** 0.9, 0.0, 1.4, g=A.props, finial=False)
    for x, y, s in ((-46, 80, 1.0), (44, 94, 0.9), (-70, 10, 1.1), (-64, 50, 0.95), (72, -20, 0.9)):
        tree(x, y, s)
    for x in (-24.0, 24.0):
        A.box(A.body, M, (x, 70.0, 1.6), (6.0, 1.6, 0.4), LIME[2])
        for dx in (-2.3, 2.3):
            A.box(A.body, M, (x + dx, 70.0, 0.7), (0.9, 1.4, 1.4), LIMED[1])


def tree(x, y, s=1.0):
    A.tube(A.R["Body_Trim"], M, x, y, -0.3, 10 * s, 1.1 * s, 0.7 * s, OAK, 8)
    for i in range(16):
        a = rng.uniform(0, 2 * PI)
        rr = rng.uniform(0, 4.5 * s)
        A.props.blob(M @ Vector((x + math.cos(a) * rr, y + math.sin(a) * rr, (10 + rng.uniform(0, 6)) * s)), rng.uniform(2.2, 3.2) * s, rng.choice(LEAF), 0.74 + 0.012 * i)


# -- z-fight cleanup (same as the guild hall's): a piece sharing a plane with a bigger one steps out a hair ------------------------
def defight(passes=90, gap0=0.07):
    import time
    t_start = time.time()
    import bmesh
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d
    groups = [g for _, g in A.groups()]
    lock = {}
    dirty = None
    for g in groups:
        bent = []
        for f in g.bm.faces:
            if len(f.verts) > 3:
                f.normal_update()
                d0 = f.normal.dot(f.verts[0].co)
                if any(abs(f.normal.dot(v.co) - d0) > 0.002 for v in f.verts):
                    bent.append(f)
        if bent:
            bmesh.ops.triangulate(g.bm, faces=bent)
    for step in range(passes):
        gap = gap0 + 0.017 * (step % 4)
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
            opts = [sorted({math.floor(c * 20), math.ceil(c * 20)}) for c in n]
            for a_ in opts[0]:
                for b_ in opts[1]:
                    for c_ in opts[2]:
                        nq = Vector((a_, b_, c_))
                        if nq.length < 1e-6:
                            continue
                        nq.normalize()
                        if nq.dot(n) < 0.99:
                            continue
                        off = math.floor(nq.dot(f.verts[0].co) / 0.06)
                        for o_ in (off, off + 1):
                            buckets.setdefault((a_, b_, c_, o_), []).append(k)
        move, why, vmove = {}, {}, {}
        for key, items in buckets.items():
            group = items
            if len(group) < 2:
                continue
            if dirty is not None and not any(faces[k][1] in dirty for k in group):
                continue
            if len(group) > 1 and len(set(faces[k][1] for k in group)) < 2:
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
                    if abs(A_[2] - B_[2]) > 0.035 or A_[6].dot(B_[6]) < 0.9995:
                        continue
                    if A_[4].x >= B_[5].x - 0.02 or B_[4].x >= A_[5].x - 0.02 or A_[4].y >= B_[5].y - 0.02 or B_[4].y >= A_[5].y - 0.02:
                        continue
                    if not any(intersect_tri_tri_2d(*ta, *tb) for ta in A_[3] for tb in B_[3]):
                        continue
                    if A_[1] == B_[1]:
                        continue
                    small, big = (A_, B_) if size[A_[1]] <= size[B_[1]] else (B_, A_)
                    behind = any(lk.dot(small[6]) < -0.5 for lk in lock.get(small[1], ()))
                    if behind:
                        vec = small[6] * (big[2] - small[2] - gap)
                    else:
                        vec = small[6] * (big[2] - small[2] + gap)
                    if vec.length < 1e-6:
                        continue
                    old = move.get(small[1])
                    if old is None or old.length < vec.length:
                        move[small[1]] = vec
                        why[small[1]] = (big[1], round(big[2] - small[2], 3), round(size[big[1]], 2))
        if not move and dirty is not None:
            dirty = None
            print("defight full recheck at", step)
            continue
        if not move:
            print("defight clean after", step, "passes")
            return
        if step == passes - 1:
            Mi = M.inverted()
            shown = set()
            for gi, g in enumerate(groups):
                for v in g.bm.verts:
                    isl = owner[(gi, v.index)]
                    if isl in why and isl not in shown and len(shown) < 40:
                        shown.add(isl)
                        lp = Mi @ v.co
                        dn = Mi.to_3x3() @ move[isl]
                        bg = why[isl][0]
                        bv = next(vv for vv in groups[bg[0]].bm.verts if owner[(bg[0], vv.index)] == bg)
                        print("  STUCK", g.name, tuple(round(c, 2) for c in lp), tuple(round(c, 3) for c in dn), round(size[isl], 2), "vs", groups[bg[0]].name,
                              tuple(round(c, 2) for c in Mi @ bv.co), why[isl][1:])
        for gi, g in enumerate(groups):
            for v in g.bm.verts:
                d = move.get(owner[(gi, v.index)])
                if d is not None:
                    v.co += d
                d = vmove.get((gi, v.index))
                if d is not None:
                    v.co += d
        dirty = set(move) if step % 8 != 7 else None
        for isl, d in move.items():
            if d.length < 1e-6:
                continue
            dn = d.normalized()
            if not any(abs(lk.dot(dn)) > 0.5 for lk in lock.get(isl, ())):
                lock.setdefault(isl, []).append(dn)
        print("defight pass", step, "moved", len(move), round(time.time() - t_start, 1), "s")


podium()
grand_stair()
court()
great_hall()
pavilion()
hall_interior()
keep()
royal_tower()
round_tower()
stair_turret()
corner_towers()
west_wing()
east_wing()
back_and_garden()
defight()
ASSETS = [A]
publish(ASSETS, 0)
SOLIDS = None
_total, _count, _big = 0, 0, 0
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    _big = max(_big, _t)
    assert _t < 15000, (_o.name, _t)
print(f"CASTLE {_count} meshes, {_total} triangles, biggest {_big}")
