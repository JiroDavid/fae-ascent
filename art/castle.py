"""Aster Castle (v2, the grand Gothic redesign; v1 is castle_v1.py), plot #1 of the City of Aster (Castle Hill, west pad),
in TRUE WORLD COORDINATES: one FBX, insert at the world origin like foundation.fbx. A fortress-palace in the city's cream
limestone with grey-green roofs, teal spire caps, navy and gold, as dense with pinnacles as a cathedral.
Local frame: origin at the plot centre on the levelled platform top (plots.json floor), local -Y = the plot's front = east,
towards the Castle Forecourt and the gatehouse.
Plan (local studs): the great hall lies across the front, its long buttressed side facing the court; a deep frontispiece in
its middle carries the grand portal (four receding pointed orders on colonnettes under a crocketed gable, a rose above).
The huge keep stands behind the hall with flying buttresses down both sides; the Royal Tower rises from its middle (twin
stained-glass lancets, clasping buttresses with a crown of pinnacles, an octagonal lit lantern and a steep green spire).
Two wings frame the cour d'honneur, each ending in a corner tower; a round tower and a square tower guard the back corners
and the royal garden lies behind.
Walkable: the court, the grand stair and terrace, the portal (12 wide, 16 high) and vestibule into the great hall, the hall
with its stair up to the gallery, the side and back terraces, the back stair and garden.
Mesh groups (each rolls over to a new mesh before the triangle limit):
  Castle_Stone_*   collide   walls, towers, buttresses, flyers, podium, steps, floors, gallery
  Castle_Body_*    collide   gable ends, roof cores, interior fittings, balustrades, doors, tables
  Castle_Roof*, Castle_Props*, Castle_Glow*   no collide: roof tiles, spires, pinnacles (Castle_Props_Spires*), window
                                              tracery and stained glass (Castle_Props_Tracery*), flags, lanterns, glass;
                                              Castle_Props_<name>_Banner are cloth banners
  Castle_Seat_<n>      sit spots (benches, chairs, the throne; seat tops 2.2 above their floor)
  Castle_Counter_<n>   serving counters
  Castle_NPC_<n>       0.5 stud markers where NPCs stand (hide, no collide)"""
import json
import math
from types import SimpleNamespace

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
rng.seed(2207)

PLOT = next(p for p in json.load(open(ART + r"\plan\plots.json"))["plots"] if p["id"] == 1)
M = frame(PLOT["centre"][0], PLOT["centre"][1], PLOT["floor"], PLOT["yaw"])

exec(open(ART + r"\city_palette.py").read(), globals())


def fit(family, n):
    """n tints cycled from one CITY_* family."""
    return tints(*(family[i % len(family)] for i in range(n)))


LIME = fit(CITY_STONE, 5)
LIMED = fit(CITY_STONE_DARK, 3)
TRIM = fit(CITY_TRIM, 2)
CORE_C = hexc(CITY_STONE_DARK[1])
CORE_L = hexc(CITY_STONE_DARK[2])
PLASTER_IN = hexc(CITY_PLASTER[0])
TEAL = fit(CITY_TEAL, 5)               # spires, pinnacle tips, turret caps
TEALD = fit(CITY_TEAL_DARK, 3)
GREENR = fit(CITY_GREEN_ROOF, 5)       # hall, keep and wing roofs, the Royal Tower spire
GREENRD = fit(CITY_GREEN_ROOF[2:] + CITY_GREEN_ROOF[:2], 4)
GOLD = hexc(CITY_GOLD)
ROYAL = hexc(CITY_PLASTER[0])          # royal white: banners, pennants and crest discs (gold and white, no blue or red)
WINE = GOLD                           # rugs and cushions in gold
DARKGLASS = hexc(CITY_TEAL_DARK[0])
GLOW = hexc(CITY_PLASTER[0])           # lit glass (the Glow meshes turn neon in Studio)
PAVE = fit(CITY_PAVE, 5)
OAK, OAK2, LIGHTWOOD, IRON = hexc(CITY_TIMBER_DARK[0]), hexc(CITY_TIMBER[1]), hexc(CITY_TIMBER[2]), hexc(CITY_IRON)
TIMBER, TIMBER_DARK = hexc(CITY_TIMBER[0]), hexc(CITY_TIMBER_DARK[1])
WATER = fit(CITY_TEAL, 2)
HEDGE = fit(CITY_LAWN, 4)
LEAF = fit(CITY_LAWN, 4)
FLOWER = [ROYAL, GOLD, hexc(CITY_PLASTER[1])]
GLASS = [DARKGLASS, hexc(CITY_TEAL[2]), hexc(CITY_TEAL_DARK[2]), GOLD, ROYAL]

FL = 5.1          # walking level of the podium, terrace and great hall
PT = 4.8          # podium core top (paving on top)
CEIL = 40.0       # hall ceiling
GAL = FL + 15.0   # hall gallery floor
LK = 1.1          # pointed arches: arc radius as a share of the span (1 = equilateral)


class Roll:
    """A mesh group that starts a new mesh (Name2, Name3...) before the triangle limit."""
    LIMIT = 5200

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
        self.R = {k: Roll("Castle_" + k) for k in ("Stone_Base", "Stone_Hall", "Stone_Porch", "Stone_Keep", "Stone_Tower", "Stone_Towers",
                                                    "Stone_Wings", "Body_Roofs", "Body_Interior", "Body_Trim", "Roof", "Props",
                                                    "Props_Spires", "Props_Tracery", "Glow")}
        self.roof, self.props, self.glow = self.R["Roof"], self.R["Props"], self.R["Glow"]
        self.spires, self.trac = self.R["Props_Spires"], self.R["Props_Tracery"]
        self.extra, self.count = [], {}
        self.use("Stone_Base", "Body_Trim")

    def use(self, stone=None, body=None):
        if stone:
            self.stonework = self.R[stone]
        if body:
            self.body = self.R[body]

    def piece(self, kind):
        n = self.count[kind] = self.count.get(kind, 0) + 1
        g = Group(f"Castle_{kind}_{n}")
        self.extra.append(g)
        return g

    def cloth(self, name):
        g = Group(f"Castle_Props_{name}_Banner")
        self.extra.append(g)
        return g

    def groups(self):
        return [(g.name, g) for r in self.R.values() for g in r.parts] + [(g.name, g) for g in self.extra]

    def gable(self, m, cx, cy, z, w, d, rise, colours, over=1.8, side=1.2, ends=None, tile=4.0):
        """Tiled gable, ridge along local X; stone gable ends (in the collide roof group) when ends is a colour."""
        r = self.roof
        half = w / 2 + side
        reach = d / 2 + over

        def point(t, s):
            return cy + s * reach * (1 - t), z - 0.5 + rise * (0.55 * t + 0.45 * t * t) + 0.8 * max(0.0, 1 - t / 0.16) ** 2

        rows = max(5, round(math.hypot(reach, rise) / 2.5))
        faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        for s in (-1, 1):
            for i in range(rows):
                y0, z0 = point(i / rows, s)
                y1, z1 = point((i + 1) / rows, s)
                verts = [(px, py, pz) for px in (cx - half + 0.2, cx + half - 0.2)
                         for py, pz in ((y0, z0 - 0.55), (y1, z1 - 0.55), (y1, z1 - 0.2), (y0, z0 - 0.2))]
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
                    if ends is not None and i in (1, 3, 5, 7, 9) and i < rows - 1:
                        nub(A.spires, m, (cx + s * (half + 0.05), y0, z0 + 0.35), (0, q * 0.3, 1.0), 0.7, TRIM[1])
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
            faces2 = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            self.add(self.R["Body_Roofs"], m, verts, faces2, ends)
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


def masonry(f, x0, x1, z0, z1, holes=(), thick=1.5, big=5.0, courses=(2.0, 2.25, 2.5), colours=LIME, bevel=0.0):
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


# -- Gothic pieces ---------------------------------------------------------------------------------------------------------
def apex(half, k=LK):
    """Height of a pointed arch over its springing line."""
    r = 2 * half * k
    return math.sqrt(r * r - (r - half) ** 2)


def pointed_arc(x, spring, half, grow=0.0, k=LK, n=6):
    """Right half of a pointed arch, springer to apex, pushed out by grow."""
    r = 2 * half * k
    c = r - half
    R = r + grow
    top = math.acos(min(1.0, c / R))
    return [(x - c + R * math.cos(top * i / n), spring + R * math.sin(top * i / n)) for i in range(n + 1)]


def pointed(x, sill, spring, half, k=LK, n=6):
    """CCW outline (x, z) of a pointed opening."""
    right = pointed_arc(x, spring, half, 0.0, k, n)
    left = [(2 * x - px, pz) for px, pz in reversed(right[:-1])]
    if spring - sill < 0.05:
        return right + left
    return [(x - half, sill), (x + half, sill)] + right + left


def arch_ring(g, f, x, spring, half, d0, d1, y0, y1, colour, k=LK, n=6):
    """A pointed band from d0 to d1 outside an opening's arch (voussoirs, hood moulds, the portal orders)."""
    outer = pointed_arc(x, spring, half, d1, k, n)
    inner = pointed_arc(x, spring, half, d0, k, n)
    o = outer + [(2 * x - px, pz) for px, pz in reversed(outer[:-1])]
    i_ = inner + [(2 * x - px, pz) for px, pz in reversed(inner[:-1])]
    extrude(g, f, o + list(reversed(i_)), "y", y0, y1, colour)


def pspandrels(g, f, x, spring, half, y0, y1, colour, k=LK, n=6):
    """Fill the two corners between a rectangular hole's top and its pointed arch."""
    right = pointed_arc(x, spring, half, 0.0, k, n)
    az = right[-1][1]
    extrude(g, f, right + [(x + half, az)], "y", y0, y1, colour)
    extrude(g, f, [(2 * x - px, pz) for px, pz in right] + [(x - half, az)], "y", y0, y1, colour)


def disc_ring(g, f, cx, cz, r0, r1, y0, y1, colour, n=10):
    """A round ring standing in a face (an oculus frame), built as two half rings."""
    for s in (0, 1):
        a0 = PI * s
        outer = [(cx + r1 * math.cos(a0 + PI * i / n), cz + r1 * math.sin(a0 + PI * i / n)) for i in range(n + 1)]
        inner = [(cx + r0 * math.cos(a0 + PI * i / n), cz + r0 * math.sin(a0 + PI * i / n)) for i in range(n + 1)]
        extrude(g, f, outer + list(reversed(inner)), "y", y0, y1, colour)


def octa(g, m, c, r, colour, squash=1.7):
    x, y, z = c
    v = [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z), (x, y, z + r * squash), (x, y, z - r * squash * 0.6)]
    A.add(g, m, v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], colour)


def nub(g, m, base, out, size, colour):
    """A crocket: a small closed leaf leaning out and up from a point on a sloping edge."""
    b, o = Vector(base), Vector(out).normalized()
    u = Vector((0, 0, 1))
    side = o.cross(u)
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    v = [b - side * size * 0.45 - u * size * 0.25 - o * size * 0.25, b + side * size * 0.45 - u * size * 0.25 - o * size * 0.25,
         b + u * size * 0.5 - o * size * 0.35, b + o * size * 0.95 + u * size * 0.55]
    A.add(g, m, v, [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], colour)


def needle(g, m, z0, z1, rc, sides, rot, colour, r1=0.06):
    """A closed tapering prism (the body of a pinnacle or a flèche)."""
    n = sides
    verts = [(math.cos(rot + 2 * PI * i / n) * rc, math.sin(rot + 2 * PI * i / n) * rc, z0) for i in range(n)]
    verts += [(math.cos(rot + 2 * PI * i / n) * r1, math.sin(rot + 2 * PI * i / n) * r1, z1) for i in range(n)]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    A.add(g, m, verts, faces, colour)


PINNACLES = [0]


def pinnacle(m, z0, s, h, kind=None, g=None):
    """A Gothic pinnacle in frame m (origin on its axis): moulded base, a shaft with four gablets, a crocketed needle and
    a gold finial. kind 0 stone needle with a teal tip, 1 teal needle, 2 octagonal stone needle with a green tip,
    3 slender stone needle with a gold ball, 4 stone needle with a teal tip and a cross."""
    g = g or A.spires
    PINNACLES[0] += 1
    kind = rng.randrange(5) if kind is None else kind
    hs = h * rng.uniform(0.28, 0.36)
    zt = z0 + hs
    A.box(g, m, (0, 0, z0 + 0.35), (2 * s + 0.5, 2 * s + 0.5, 0.7), TRIM[0])
    A.box(g, m, (0, 0, (z0 + 0.7 + zt) / 2), (2 * s, 2 * s, zt - z0 - 0.7), rng.choice(LIME))
    A.box(g, m, (0, 0, zt - 0.25), (2 * s + 0.36, 2 * s + 0.36, 0.5), TRIM[1])
    gh = s * rng.uniform(1.4, 2.0)
    for k in range(4):
        fk = m @ frame(0, 0, 0, k * PI / 2)
        extrude(g, fk, [(-s * 0.9, zt - 0.1), (s * 0.9, zt - 0.1), (0, zt + gh)], "y", -s - 0.3, -s + 0.7, TRIM[k % 2])
    sides = 8 if kind == 2 else 4
    rot = PI / 4 if sides == 4 else PI / 8
    rb = s * (0.92 if kind != 3 else 0.7)
    rc = rb / math.cos(PI / sides)
    z1 = z0 + h
    nz0 = zt - 0.3
    stone = rng.choice(LIME)
    tipc = rng.choice(GREENR if kind == 2 else TEAL)
    if kind == 1:
        needle(g, m, nz0, z1, rc, sides, rot, tipc)
        split = 0.0
    else:
        needle(g, m, nz0, z1, rc, sides, rot, stone)
        split = rng.uniform(0.55, 0.7) if kind != 3 else 1.1
        if split < 1.0:
            zc = nz0 + (z1 - nz0) * split - 0.4
            rz = rc * (z1 - zc) / (z1 - nz0)
            needle(g, m, zc, z1 + 0.1, rz * 1.16, sides, rot, tipc, 0.05)
    nc = 3 if h < 14 else 4
    for i in range(sides if sides == 4 else 4):
        a = rot + 2 * PI * i / (4 if sides == 8 else sides) + (0 if sides == 4 else 0.0)
        for j in range(nc):
            t = (j + 0.8) / (nc + 0.9)
            z = nz0 + (z1 - nz0) * t
            rr = rc * (1 - t) + 0.06 * t
            col = tipc if (kind == 1 or (split < 1.0 and t > split - 0.05)) else TRIM[j % 2]
            nub(g, m, (math.cos(a) * rr, math.sin(a) * rr, z), (math.cos(a), math.sin(a), 0.2), max(0.42, s * 0.42), col)
    fr = max(0.26, s * 0.3)
    octa(g, m, (0, 0, z1 + 0.15 + fr), fr, GOLD)
    if kind == 4:
        A.box(g, m, (0, 0, z1 + 2 * fr + 0.9), (0.16, 0.16, 1.4), GOLD)
        A.box(g, m, (0, 0, z1 + 2 * fr + 1.2), (0.9, 0.14, 0.16), GOLD)


def flyer(f, x, yo, zo, yi, zi, t=1.5, d=3.6, rise=2.2, g=None, n=8):
    """A flying buttress in face frame f: a straight coping from the pier at (yo, zo) up to the wall at (yi, zi), arched
    underneath, with crockets along its back."""
    g = g or A.stonework

    def top(u):
        return yo + (yi - yo) * u, zo + (zi - zo) * u
    under = [(top(u)[0], top(u)[1] - d + rise * math.sin(PI * u)) for u in (i / n for i in range(n, -1, -1))]
    extrude(g, f, [top(0), top(1)] + under, "x", x - t / 2, x + t / 2, LIME[2])
    A.beam(f, (x, yo, zo + 0.25), (x, yi, zi + 0.25), t + 0.4, 0.7, TRIM[0], (0, 0, 1), g)
    for u in (0.22, 0.42, 0.62, 0.82):
        py, pz = top(u)
        nub(A.spires, f, (x, py, pz + 0.75), (0, (yo - yi) * 0.05, 1.0), 0.75, TRIM[1])


def gbuttress(F, x, top, z0=-0.6, out=6.0, wid=3.6, ph=None, kind=None):
    """A stepped Gothic buttress at x along face F: three tiers with sloped set-offs and a pinnacle on top (ph 0: none)."""
    g = A.stonework
    m = F.f @ frame(x, 0, 0)
    h = top - z0
    cuts = (z0, z0 + 0.42 * h, z0 + 0.74 * h, top)
    deps = (out, out * 0.8, out * 0.62)
    wids = (wid, wid * 0.9, wid * 0.8)
    for i in range(3):
        za = cuts[i] + (1.0 if i else 0.0)
        zb = cuts[i + 1]
        D, W = deps[i], wids[i]
        A.box(g, m, (0, (1.0 - D) / 2, (za + zb) / 2), (W, D + 1.0, zb - za), LIME[(i + 1) % 5])
        if i < 2:
            extrude(g, m, [(-D, zb), (1.0, zb), (1.0, zb + 1.2), (-deps[i + 1], zb + 1.2)], "x", -W / 2, W / 2, TRIM[i % 2])
    D, W = deps[2], wids[2]
    A.box(g, m, (0, (1.0 - D) / 2, top + 0.3), (W + 0.4, D + 1.4, 0.6), TRIM[0])
    if ph != 0:
        pinnacle(m @ frame(0, (1.0 - D) / 2, 0), top + 0.6, min(W, D + 1.0) * 0.4, ph or rng.uniform(14, 22), kind)
    return m, (1.0 - D) / 2


def pierced_parapet(poly, z, skip=(), d_in=-0.4, d_out=2.6, h=3.2, step=1.55, g=None):
    """A Gothic parapet: moulded base, a row of slim posts (open tracery seen from afar) and a capping rail."""
    g = g or A.stonework
    ring(g, poly, d_in, d_out, z, z + 0.9, TRIM, skip=skip)
    ring(g, poly, d_in + 0.45, d_out - 0.45, z + h - 0.7, z + h, TRIM, skip=skip)
    pin, pout = offset(poly, d_in + 0.7), offset(poly, d_out - 0.7)
    n = len(poly)
    for i in range(n):
        if i in skip:
            continue
        j = (i + 1) % n
        a = (Vector(pin[i]) + Vector(pout[i])) / 2
        b = (Vector(pin[j]) + Vector(pout[j])) / 2
        L = (b - a).length
        e = (b - a) / L
        yaw = math.atan2(e.y, e.x)
        k = max(2, round(L / step))
        for q in range(1, k):
            c = a + e * (q * L / k)
            A.box(g, M @ frame(c.x, c.y, 0, yaw), (0, 0, z + (h - 0.7 + 0.9) / 2), (0.55, d_out - d_in - 1.5, h - 1.6), LIME[q % 3])


# -- openings ------------------------------------------------------------------------------------------------------------
def top_of(kind, w, spring):
    if kind in ("lancet", "pdoor"):
        return spring + apex(w / 2)
    return spring + w / 2 if kind in ("arch", "door", "gate", "slit") else spring


def tracery(f, x, half, sill, spring, gy, style):
    """Stone tracery and leaded colour panels in front of a lancet's glass (gy: the glass slab's y range)."""
    t = A.trac
    ya, yb = gy[0] - 0.5, gy[0] - 0.08
    yc, dep = (ya + yb) / 2, yb - ya
    pa, pb = gy[0] - 0.22, gy[0] - 0.12
    w = 2 * half
    cols = GLASS[style % len(GLASS):] + GLASS[:style % len(GLASS)]
    if w < 3.0:
        A.box(t, f, (x, yc, spring - 0.2), (w, dep, 0.32), TRIM[1])
        lo, hi = sill + 0.45, spring - 0.6
        if hi - lo > 1.2:
            A.box(t, f, (x, (pa + pb) / 2, (lo + hi) / 2), (w - 0.7, pb - pa, hi - lo), cols[0])
        return
    mw = 0.36
    A.box(t, f, (x, yc, (sill + spring) / 2 + 0.2), (mw, dep, spring - sill + 0.4), TRIM[0])
    hl = (half - mw / 2) / 2
    for s in (-1, 1):
        cx = x + s * (mw / 2 + hl)
        arch_ring(t, f, cx, spring, hl, 0.0, 0.3, ya, yb, TRIM[0], n=4)
        lo, hi = sill + 0.45, spring - 0.5
        mid = lo + (hi - lo) * rng.uniform(0.45, 0.55)
        A.box(t, f, (cx, (pa + pb) / 2, (lo + mid - 0.35) / 2), (2 * hl - 0.6, pb - pa, mid - 0.35 - lo), cols[(1 + s) // 2])
        A.box(t, f, (cx, (pa + pb) / 2, (mid + hi) / 2), (2 * hl - 0.6, pb - pa, hi - mid), cols[2 + (1 + s) // 2])
        dz = (hi - mid) / 2 + mid
        A.box(t, f, (cx, pa - 0.06, dz), (hl * 0.7, 0.08, hl * 0.7), GOLD, 0.0, Matrix.Rotation(PI / 4, 3, "Y"))
    oc = spring + half * 1.28
    orad = half * 0.3
    if style % 3 == 0:
        disc_ring(t, f, x, oc, orad, orad + 0.28, ya, yb, TRIM[1], 8)
        for k in range(4):
            A.box(t, f, (x, yc, oc), (orad * 2 + 0.1, dep * 0.8, 0.22), TRIM[0], 0.0, Matrix.Rotation(PI / 4 + k * PI / 2 * 0.5, 3, "Y"))
    elif style % 3 == 1:
        for s in (-1, 1):
            A.beam(f, (x, yc, spring + hl * 1.6), (x + s * half * 0.62, yc, spring + half * 1.45), 0.28, dep, TRIM[0], (0, -1, 0), t)
        disc_ring(t, f, x, oc + half * 0.08, orad * 0.75, orad * 0.75 + 0.26, ya, yb, TRIM[1], 6)
    else:
        A.box(t, f, (x, yc, (sill + spring) / 2), (w, dep, 0.3), TRIM[1])
        for s in (-1, 0, 1):
            octa(t, f, (x + s * orad * 1.05, yc, oc - abs(s) * orad * 0.6), orad * 0.42, GOLD, 1.0)


def lancet_dress(f, x, w, sill, spring, thru=False, T=2.5, style=0, door=False, lit=True):
    """Spandrels, glass, voussoir ring, hood mould, jambs, sill and tracery round one pointed opening in face frame f."""
    g = A.stonework
    half = w / 2
    y0, y1 = (-1.4, T) if thru else (-1.4, 0.05)
    pspandrels(g, f, x, spring, half, y0, y1, LIME[1])
    gy = (T * 0.45, T * 0.45 + 0.12) if thru else (-0.14, -0.04)
    if not door:
        extrude(A.glow if lit else A.trac, f, pointed(x, sill, spring, half), "y", gy[0], gy[1], GLOW if lit else DARKGLASS)
    rad = 0.9 + 0.12 * w
    arch_ring(g, f, x, spring, half, 0.08, rad, -1.95, 0.1, TRIM[0])
    if w >= 2.4:
        arch_ring(g, f, x, spring, half, rad + 0.05, rad + 0.6, -2.35, -1.3, TRIM[1], n=5)
        for s in (-1, 1):
            A.box(g, f, (x + s * (half + rad + 0.32), -1.85, spring - 0.55), (0.8, 1.0, 1.1), TRIM[0])
    nj = max(1, round((spring - sill) / 3.4))
    hj = (spring - sill) / nj
    for s in (-1, 1):
        for k in range(nj):
            wd = rad * (1.1 if (k + (s > 0)) % 2 == 0 else 0.85)
            A.box(g, f, (x + s * (half + 0.04 + wd / 2), -0.85, sill + (k + 0.5) * hj - 0.05), (wd, 1.9, hj - 0.2), rng.choice(LIME))
    if sill > 0.5 and not door:
        A.box(g, f, (x, -1.1, sill - 0.35), (w + 2 * rad + 0.4, 2.4, 0.7), TRIM[1])
    if not door:
        tracery(f, x, half, sill, spring, gy, style)


def dress(f, x, kind, w, sill, spring, thru=False, T=2.5, style=0, rad=1.9, mull=True, glass=True):
    """Glass, voussoirs, jambs, sill and mullion for one opening in a face frame f (outward -Y)."""
    if kind in ("lancet", "pdoor"):
        lancet_dress(f, x, w, sill, spring, thru, T, style, kind == "pdoor")
        if kind == "pdoor":
            extrude(A.R["Body_Trim"], f, pointed(x, sill, spring, w / 2), "y", -0.55, -0.1, OAK2)
            for i in range(-int(w / 2), int(w / 2) + 1):
                if abs(i) > w / 2 - 0.3:
                    continue
                A.box(A.props, f, (x + i, -0.62, (sill + spring) / 2), (0.14, 0.12, spring - sill - 0.4), OAK)
            for zz in (sill + 1.6, spring - 0.6):
                A.box(A.props, f, (x, -0.72, zz), (w - 0.6, 0.16, 0.45), IRON)
            octa(A.props, f, (x + w * 0.25, -0.85, sill + (spring - sill) * 0.5), 0.35, GOLD)
        return
    g = A.stonework
    half = w / 2
    if kind in ("arch", "slit"):
        y0, y1 = (-1.4, T) if thru else (-1.4, 0.05)
        A_sp(g, f, x, spring, half, y0, y1)
        if glass:
            gy = (T * 0.45, T * 0.45 + 0.12) if thru else (-0.14, -0.04)
            extrude(A.glow, f, arch_pts(x, sill, spring, half), "y", gy[0], gy[1], GLOW)
        rad = 1.1 if kind == "slit" else rad
        rr = half + rad / 2
        nv = max(5, round(PI * rr / 1.3))
        nv += 1 - nv % 2
        for i in range(nv + 1):
            t = PI * i / nv
            A.box(g, f, (x + math.cos(t) * rr, -0.9, spring + math.sin(t) * rr), (1.4, 1.95 + 0.22 * (i % 2), rad), rng.choice(LIME), 0.0,
                  Matrix.Rotation(PI / 2 - t, 3, "Y"))
        nj = max(1, round((spring - sill) / 1.8))
        hj = (spring - sill) / nj
        for s in (-1, 1):
            for k in range(nj):
                wd = rad * (1.15 if (k + (s > 0)) % 2 == 0 else 0.85)
                A.box(g, f, (x + s * (half + 0.04 + wd / 2), -0.8, sill + (k + 0.5) * hj - 0.05), (wd, 1.6, hj - 0.22), rng.choice(LIME))
        if sill > 0.5:
            A.box(g, f, (x, -1.1, sill - 0.35), (w + 2.4, 2.4, 0.7), TRIM[1])


def arch_pts(x, sill, spring, half, n=10):
    return [(x - half, sill), (x + half, sill)] + [(x + half * math.cos(PI * i / n), spring + half * math.sin(PI * i / n)) for i in range(n + 1)]


def A_sp(g, f, x, spring, half, y0, y1, n=8):
    """Fill the two corners between a rectangular hole's top and its round arch."""
    top = spring + half
    left = [(x + half * math.cos(PI - PI / 2 * i / n), spring + half * math.sin(PI - PI / 2 * i / n)) for i in range(n + 1)] + [(x - half, top)]
    right = [(x + half * math.cos(PI / 2 - PI / 2 * i / n), spring + half * math.sin(PI / 2 - PI / 2 * i / n)) for i in range(n + 1)] + [(x + half, top)]
    extrude(g, f, left, "y", y0, y1, LIME[1])
    extrude(g, f, right, "y", y0, y1, LIME[1])


def walls(poly, z0, z1, ops=(), T=2.5, core=CORE_C, mz=None, bands=(), big=5.0, courses=(2.0, 2.25, 2.5), colours=LIME,
          faces=None, mholes=None, quoin=True, bevel=0.0, bskip=()):
    """Hollow stone walls on a convex CCW outline: a core with the openings that go through, coursed masonry outside,
    string courses (bands: (za, zb, out)) and quoins. ops: (face, along, kind, w, sill, spring, thru[, style]); `along` is
    the plan coordinate along the face (x for faces along x, y for faces along y) or ('lx', value)."""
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
        for o in ops:
            fi, along, kind, w, sill, spring, thru = o[:7]
            if fi != i:
                continue
            if isinstance(along, tuple):
                x = along[1]
            else:
                p = (along, a[1]) if abs(a[1] - b[1]) < 1e-6 else (a[0], along)
                x = F.lx(p)
            mine.append((x, kind, w, sill, spring, thru, o[7] if len(o) > 7 else rng.randrange(6)))
        holes = [(x - w / 2, x + w / 2, sill, top_of(kind, w, spring)) for x, kind, w, sill, spring, thru, _ in mine]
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
        for x, kind, w, sill, spring, thru, style in mine:
            dress(F.f, x, kind, w, sill, spring, thru, T, style)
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
    """A projecting crenellated parapet band with merlons along every edge."""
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
            octa(A.spires, M @ frame(c.x, c.y, 0, yaw), (0, 0, z + h + hh + 0.3), 0.32, TRIM[q % 2], 1.4)


# -- roofs ---------------------------------------------------------------------------------------------------------------
def spire(cx, cy, z0, r, h, colours, sides=0, prof=None, rot=0.0, tile=2.4, g=None, finial=True, pennant=None, core=True, crockets=0):
    """A tiled roof on a round (sides=0) or polygonal base: rows of overlapping tiles over a closed core. prof(t) gives the
    radius fraction at height fraction t. crockets: leaves per edge of a polygonal spire."""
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
    rows = max(6, round(slant / 2.5))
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
    if crockets and sides:
        for k in range(sides):
            a = rot + 2 * PI * k / sides
            for j in range(crockets):
                t = (j + 0.7) / (crockets + 0.6)
                rr = r * prof(t) + 0.45
                nub(A.spires, M, (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0 + h * t), (math.cos(a), math.sin(a), 0.25),
                    0.55 + 0.5 * (1 - t), TRIM[j % 2] if j % 3 else GOLD)
        for k in range(sides):
            a = rot + 2 * PI * k / sides
            A.beam(M, (cx + math.cos(a) * (r * prof(0.02) + 0.25), cy + math.sin(a) * (r * prof(0.02) + 0.25), z0 + h * 0.02),
                   (cx + math.cos(a) * (r * prof(0.9) + 0.2), cy + math.sin(a) * (r * prof(0.9) + 0.2), z0 + h * 0.9), 0.5, 0.45,
                   TEALD[k % 3], (math.cos(a), math.sin(a), 0), A.spires)
    if finial:
        top = z0 + h
        A.tube(A.props, M, cx, cy, top - 0.6, top + 3.2, 0.22, 0.18, IRON, 6)
        octa(A.props, M, (cx, cy, top + 0.4), 0.8, GOLD, 1.3)
        octa(A.props, M, (cx, cy, top + 3.3), 0.45, GOLD, 1.3)
        if pennant:
            pf = M @ frame(cx, cy, 0, rot + 0.6)
            A.add(A.props, pf, [(0.2, -0.06, top + 3.0), (5.8, -0.06, top + 2.35), (0.2, -0.06, top + 1.6),
                                (0.2, 0.06, top + 3.0), (5.8, 0.06, top + 2.35), (0.2, 0.06, top + 1.6)],
                  [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], pennant)


def hip(cx, cy, z, w, d, rise, colours, over=1.0, tile=3.6):
    """A tiled hipped roof, ridge along X (w >= d), with a closed collide core."""
    hw, hd = w / 2 + over, d / 2 + over
    R = hd

    def c(t, sx, sy):
        return Vector((cx + sx * (hw - R * t), cy + sy * (hd - R * t), z - 0.4 + rise * t))

    base = [c(0, -1, -1), c(0, 1, -1), c(0, 1, 1), c(0, -1, 1)]
    r0, r1 = c(1, -1, 0), c(1, 1, 0)
    dz = Vector((0, 0, -0.5))
    verts = [v + dz for v in base] + [r0 + dz, r1 + dz]
    A.add(A.R["Body_Roofs"], M, verts, [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)], colours[0])
    sides = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]
    slant = math.hypot(R, rise)
    rows = max(6, round(slant / 2.5))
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
    if (r1 - r0).length > 0.5:
        A.box(A.roof, M, (ridge.x, ridge.y, ridge.z + 0.3), ((r1 - r0).length + 1.4, 1.1, 0.7), colours[-1])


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
        dress(f, 0, kind, w, sill, spring, False, 2.5, rng.randrange(6), rad=1.5)


def drum_top(cx, cy, r, z, colours=LIME, merlons=True, n=20, minis=0):
    """Corbels round the top of a drum with a projecting crenellated parapet (minis: small pinnacles on it)."""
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
    for i in range(minis):
        t = 2 * PI * (i + 0.5) / minis
        pinnacle(M @ frame(cx + math.cos(t) * (r + 1.6), cy + math.sin(t) * (r + 1.6), 0, t), z + 3.3, 0.75, rng.uniform(8.0, 11.0))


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


def banner(name, f, x, y, z, w, h, colour=ROYAL, emblem=True):
    """A cloth banner on an iron rod with a gold hem and star, in its own Castle_Props_<name>_Banner mesh."""
    g = A.cloth(name)
    extrude(g, f, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.32), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, colour)
    A.box(g, f, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        octa(g, f, (x + s * (w / 2 + 0.75), y, z + 0.25), 0.4, GOLD, 1.0)
    A.box(g, f, (x, y - 0.17, z - 0.45), (w, 0.18, 0.5), GOLD)
    for s in (-1, 1):
        A.box(g, f, (x + s * (w / 2 - 0.3), y - 0.15, z - h * 0.5), (0.3, 0.14, h * 0.8), GOLD)
    if emblem:
        extrude(g, f, star(x, z - h * 0.42, w * 0.26, w * 0.11, 4), "y", y - 0.24, y - 0.1, ROYAL if colour == GOLD else GOLD)


def flag_mast(x, y, height, colour):
    A.box(A.R["Stone_Base"], M, (x, y, 0.6), (4.2, 4.2, 2.4), LIMED[0])
    A.box(A.R["Stone_Base"], M, (x, y, 2.15), (3.2, 3.2, 0.7), TRIM[0])
    A.tube(A.R["Body_Trim"], M, x, y, 2.4, height, 0.45, 0.3, IRON, 8)
    octa(A.props, M, (x, y, height + 0.4), 0.7, GOLD, 1.2)
    pf = M @ frame(x, y, 0, PI * 0.5)
    for k, (zt, L, c) in enumerate(((height - 0.8, 14.0, colour), (height - 5.6, 9.0, GOLD))):
        A.add(A.props, pf, [(0.4, -0.07, zt), (L, -0.07, zt - 1.4), (L - 1.6, -0.07, zt - 2.6), (L, -0.07, zt - 3.8), (0.4, -0.07, zt - 4.4),
                            (0.4, 0.07, zt), (L, 0.07, zt - 1.4), (L - 1.6, 0.07, zt - 2.6), (L, 0.07, zt - 3.8), (0.4, 0.07, zt - 4.4)],
              [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], c)


def balustrade(a, b, z, h=3.1, g=None):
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


def rose(f, cx, cz, r, y=0.0, spokes=12):
    """A rose window flat on a face: lit glass, radial tracery, an inner ring, voussoirs and a gold boss."""
    extrude(A.glow, f, circle(cx, cz, r, 24), "y", y - 0.4, y - 0.3, GLOW)
    for i in range(spokes):
        t = 2 * PI * i / spokes
        A.box(A.trac, f, (cx + math.cos(t) * r * 0.55, y - 0.62, cz + math.sin(t) * r * 0.55), (r * 0.9, 0.36, 0.3), TRIM[0], 0.0,
              Matrix.Rotation(-t, 3, "Y"))
        if i % 2 == 0:
            A.box(A.trac, f, (cx + math.cos(t + PI / spokes) * r * 0.78, y - 0.5, cz + math.sin(t + PI / spokes) * r * 0.78),
                  (r * 0.22, 0.12, r * 0.22), GLASS[(i // 2) % 4], 0.0, Matrix.Rotation(-t + PI / 4, 3, "Y"))
    disc_ring(A.trac, f, cx, cz, r * 0.28, r * 0.28 + 0.32, y - 0.75, y - 0.45, TRIM[1], 10)
    disc_ring(A.stonework, f, cx, cz, r, r + 1.4, y - 1.3, y + 0.2, TRIM[0], 14)
    disc_ring(A.stonework, f, cx, cz, r + 1.45, r + 2.0, y - 1.7, y - 0.6, TRIM[1], 14)
    octa(A.trac, f, (cx, y - 0.9, cz), r * 0.2, GOLD, 1.0)


# -- the podium, grand stair and court -------------------------------------------------------------------------------------
POD = rect(-50, -71, 50, 50)
WING_Y = -40.0


def podium():
    A.use("Stone_Base")
    A.box(A.stonework, M, (0, -10.5, (PT - 1.6) / 2), (100, 121, PT + 1.6), CORE_C)
    for i, (a, b) in enumerate(zip(POD, POD[1:] + POD[:1])):
        F = Face(a, b)
        holes = []
        if i == 0:
            holes = [(-26.6, 26.6, -2, PT + 1)]
        if i == 2:
            holes = [(-9.6, 9.6, -2, PT + 1)]
        if i == 1:
            holes = [(-F.L / 2 - 1, F.lx((50, WING_Y)) + 1.5, -2, PT + 1)]
        if i == 3:
            holes = [(F.lx((-50, WING_Y)) - 1.5, F.L / 2 + 1, -2, PT + 1)]
        masonry(F.f, -F.L / 2, F.L / 2, -0.8, PT - 0.25, holes, thick=1.6, big=5.6, courses=(1.6, 1.8, 2.0), colours=LIMED + LIME[3:4], bevel=0.1)
    ring(A.stonework, POD, -0.9, 1.9, PT - 0.25, FL + 0.18, TRIM)
    nx, ny = 20, 24
    sx, sy = 100.0 / nx, 121.0 / ny
    for i in range(nx):
        for j in range(ny):
            x, y = -50 + (i + 0.5) * sx, -71 + (j + 0.5) * sy
            inside = -33.5 < x < 33.5 and -49.5 < y < -10.5
            col = (LIME[2] if (i + j) % 2 else hexc(CITY_STONE_DARK[1])) if inside else PAVE[(i * 3 + j * 5) % 5]
            A.box(A.stonework, M, (x, y, PT + (FL - PT) / 2), (sx - 0.1, sy - 0.1, FL - PT), col)


def grand_stair():
    A.use("Stone_Base")
    n, rise, tread, ytop = 5, FL / 5, 2.8, -71.0
    for k in range(n):
        y0 = ytop - (n - k) * tread
        y1 = y0 + tread if k < n - 1 else ytop
        top = (k + 1) * rise
        w = 52.4 - 0.1 * k
        A.box(A.stonework, M, (0, (y0 + y1) / 2, (top - 1.1 - 0.05 * k) / 2), (w, y1 - y0, top + 1.1 + 0.05 * k), TRIM[k % 2] if k % 2 else LIME[2])
        A.box(A.stonework, M, (0, y0 + 0.35, top - 0.06), (w - 0.6, 0.6, 0.2), LIMED[1])
    for s in (-1, 1):
        x = s * 27.9
        for k in range(n):
            y0 = ytop - (n - k) * tread
            top = (k + 1) * rise + 2.2
            A.box(A.stonework, M, (x, y0 + tread / 2 + 0.2, (top - 1.3) / 2), (3.4 + 0.04 * k, tread + 0.4, top + 1.3), LIME[k % 5])
            A.box(A.stonework, M, (x, y0 + tread / 2 + 0.2, top + 0.25), (3.9 + 0.04 * k, tread + 0.5, 0.5), TRIM[0])
        ny0 = ytop - n * tread - 2.4
        A.box(A.stonework, M, (x, ny0 + 1.3, 1.7), (4.6, 4.6, 4.6), LIMED[1])
        A.box(A.stonework, M, (x, ny0 + 1.3, 4.25), (5.2, 5.2, 0.5), TRIM[0])
        pinnacle(M @ frame(x, ny0 + 1.3, 0), 4.5, 1.5, 10.0 + 1.2 * s, 4)
        A.box(A.stonework, M, (s * 28.4, -69.0, FL + 1.0), (2.4, 2.4, 2.0), LIMED[0])
        A.tube(A.R["Body_Trim"], M, s * 28.4, -69.0, FL + 2.0, FL + 9.4, 0.35, 0.3, IRON, 8)
        lantern(M, s * 28.4, -69.0, FL + 10.6, 1.0)
    for a, b in (((-49.2, -70.2), (-29.8, -70.2)), ((29.8, -70.2), (49.2, -70.2))):
        balustrade(a, b, FL)


def court():
    """Flag masts, lantern posts and planters in the cour d'honneur, all at the platform level."""
    flag_mast(-40, -107, 36, ROYAL)
    flag_mast(40, -107, 33, ROYAL)
    for x, y in ((-38, -89), (38, -89)):
        A.box(A.R["Stone_Base"], M, (x, y, 0.5), (2.2, 2.2, 2.2), LIMED[0])
        A.tube(A.R["Body_Trim"], M, x, y, 1.6, 10.0, 0.32, 0.26, IRON, 8)
        lantern(M, x, y, 11.2, 0.95)
    for s in (-1, 1):
        x, y = s * 16, -106
        A.box(A.R["Stone_Base"], M, (x, y, 0.8), (7.2, 4.4, 2.6), LIME[3])
        A.box(A.R["Stone_Base"], M, (x, y, 2.2), (7.8, 5.0, 0.4), TRIM[0])
        for i in range(10):
            A.props.blob(M @ Vector((x - 2.8 + i * 0.62, y + rng.uniform(-1.2, 1.2), 2.9 + rng.uniform(0, 0.5))), rng.uniform(0.6, 0.9), rng.choice(LEAF), 0.8)
            if i % 2:
                octa(A.props, M, (x - 2.6 + i * 0.62, y - 1.5, 3.3), 0.32, rng.choice(FLOWER), 1.0)


# -- the great hall and the frontispiece --------------------------------------------------------------------------------------
HALL = rect(-36, -52, 36, -8)
PORCH = rect(-17, -66, 17, -52)
HALL_OPS = [(0, -22.0, "lancet", 4.6, 14.0, 27.0, True, 0), (0, 22.0, "lancet", 4.6, 14.0, 27.0, True, 1),
            (0, -30.8, "lancet", 3.0, 14.0, 27.0, True, 2), (0, 30.8, "lancet", 3.0, 14.0, 27.0, True, 5),
            (0, -22.0, "lancet", 3.8, 34.6, 40.4, False, 4), (0, 22.0, "lancet", 3.8, 34.6, 40.4, False, 3),
            (0, -30.8, "lancet", 2.6, 34.6, 40.4, False, 1), (0, 30.8, "lancet", 2.6, 34.6, 40.4, False, 0)]
for _fi in (1, 3):
    HALL_OPS += [(_fi, -45.5, "lancet", 3.6, 14.0, 27.0, True, _fi), (_fi, -32.0, "lancet", 4.4, 14.0, 27.0, True, _fi + 1),
                 (_fi, -16.5, "lancet", 3.6, 23.6, 28.6, True, _fi + 2),
                 (_fi, -45.5, "lancet", 3.0, 34.6, 40.4, False, _fi + 3), (_fi, -32.0, "lancet", 3.6, 34.6, 40.4, False, _fi + 4),
                 (_fi, -16.5, "lancet", 3.0, 34.6, 40.4, False, _fi + 5)]
ORDERS = (11.0, 9.6, 8.2, 6.8)
OD = 1.6
P_SPRING = FL + 16.0
DOOR_H = FL + 16.4


def great_hall():
    A.use("Stone_Hall", "Body_Trim")
    walls(HALL, 3.0, 46.0, HALL_OPS, core=CORE_L, mz={"all": FL - 0.15}, bands=((FL - 0.15, FL + 1.3, 2.0), (32.4, 33.4, 2.2)),
          mholes={2: [(-40.0, 40.0, -5, 80)]}, faces=(1, 2, 3), bskip=(0, 2))
    for x0, x1 in ((-36, -17), (17, 36)):
        Ff = Face((x0, -52), (x1, -52))
        ops = [o for o in HALL_OPS if o[0] == 0 and x0 < o[1] < x1]
        holes = [(Ff.lx((o[1], -52)) - o[3] / 2, Ff.lx((o[1], -52)) + o[3] / 2, o[4], top_of(o[2], o[3], o[5])) for o in ops]
        x_end = Ff.L / 2 - (2.5 if x1 == 36 else 0.0)
        holed_wall(A.stonework, Ff.f, -Ff.L / 2, x_end, 0.0, 2.5, 3.0, 46.0, [h for h, o in zip(holes, ops) if o[6]], CORE_L)
        for za, zb in ((FL + 1.3, 32.4), (33.4, 46.0)):
            masonry(Ff.f, -Ff.L / 2, Ff.L / 2, za, zb, holes)
        for o, h in zip(ops, holes):
            dress(Ff.f, (h[0] + h[1]) / 2, o[2], o[3], o[4], o[5], o[6], 2.5, o[7])
    for x0, x1 in ((-35.6, -17.2), (17.2, 35.6)):
        for za, zb, d in ((FL - 0.15, FL + 1.3, 2.0), (32.4, 33.4, 2.2)):
            extrude(A.stonework, M, [(x0, -51.7), (x1, -51.7), (x1, -52 - d), (x0, -52 - d)], "z", za, zb, LIMED[0])
    # buttresses with pinnacles along the front and sides, angle buttresses on the front corners
    F0 = Face((-36, -52), (36, -52))
    for x in (-27.0, 27.0):
        gbuttress(F0, x, 42.0, PT, 6.0, 3.6, rng.uniform(19, 24))
    for fi, ys in ((1, (-39.0, -24.0)), (3, (-24.0, -39.0))):
        F = Face(HALL[fi], HALL[(fi + 1) % 4])
        for y in ys:
            gbuttress(F, F.lx((HALL[fi][0], y)), 42.0, PT, 5.2, 3.4, rng.uniform(17, 23))
    for sx in (-1, 1):
        gbuttress(SimpleNamespace(f=M @ frame(sx * 36.0, -52.0, 0, sx * PI / 4)), 0.0, 44.0, PT, 6.4, 4.0, 26.0 if sx < 0 else 23.5, 4 if sx < 0 else 1)
    for sx in (-1, 1):
        banner("HallFront" + ("West" if sx < 0 else "East"), F0.f, sx * 27.0, -5.1, 40.0, 3.4, 14.0, ROYAL)
    # front eaves: corbel table and pierced parapet; the sides take the cornice under the stone gable ends
    corbel_table(HALL, 46.0, 2.2, 3.4, skip=(1, 2, 3))
    pierced_parapet(HALL, 46.0, skip=(1, 2, 3))
    ring(A.stonework, HALL, -0.3, 1.8, 44.8, 46.6, TRIM, skip=(0, 2))
    A.use("Stone_Hall", "Body_Roofs")
    rz = A.gable(M, 0, -30, 46.8, 74.4, 44, 25.0, GREENR, 1.6, 1.0, LIME[2], 4.2)
    for sx in (-1, 1):
        pinnacle(M @ frame(sx * 36.6, -30.0, 0), rz - 0.4, 1.1, 13.0 + sx, 0)
    # lucarnes on the slopes and two slim flèches on the ridge
    for x in (-22.0, 22.0):
        lucarne(x, -45.0, 53.2, GREENRD)
    for x in (-27.0, -9.0, 9.0, 27.0):
        lucarne(x, -15.0, 53.2, GREENRD, PI)
    for x, h, kind in ((-17.0, 17.0, 1), (17.0, 14.5, 2)):
        fleche(x, -30.0, rz + 0.3, h, kind)


def lucarne(x, y, z, colours, face=0.0):
    """A stone dormer with a lit lancet, its own little tiled gable, crockets and a pinnacle on the apex."""
    f = M @ frame(x, y, z, face)
    A.box(A.R["Body_Roofs"], f, (0, 3.6, 1.0), (6.4, 8.0, 8.8), LIME[2])
    for s in (-1, 1):
        A.box(A.R["Body_Roofs"], f, (s * 3.0, -0.55, 1.0), (1.0, 0.9, 8.8), TRIM[0])
    extrude(A.glow, f, pointed(0, 0.0, 2.6, 1.4), "y", -0.32, -0.22, GLOW)
    arch_ring(A.R["Body_Roofs"], f, 0, 2.6, 1.4, 0.06, 0.6, -0.7, -0.1, TRIM[1], n=4)
    A.box(A.R["Body_Roofs"], f, (0, -0.5, -0.4), (6.0, 1.1, 0.8), TRIM[1])
    A.gable(f @ frame(0, 3.0, 0, PI / 2), 0, 0, 5.4, 9.0, 6.4, 4.2, colours, 0.9, 0.7, LIME[2], 2.2)
    pinnacle(f @ frame(0, -1.3, 0), 8.6, 0.55, 6.0, rng.choice((0, 1, 3)))


def fleche(x, y, z, h, kind):
    """A slim flèche on a ridge: an open octagonal lantern on posts and a crocketed needle."""
    m = M @ frame(x, y, 0, PI / 8)
    A.tube(A.spires, m, 0, 0, z - 1.5, z + 0.6, 2.4, 2.4, TRIM[0], 8)
    for k in range(8):
        a = 2 * PI * k / 8
        A.box(A.spires, m, (math.cos(a) * 1.9, math.sin(a) * 1.9, z + 2.6), (0.5, 0.5, 4.0), LIME[k % 3])
    A.tube(A.glow, m, 0, 0, z + 0.7, z + 4.5, 1.2, 1.2, GLOW, 8)
    A.tube(A.spires, m, 0, 0, z + 4.5, z + 5.3, 2.5, 2.5, TRIM[1], 8)
    pinnacle(m, z + 5.3, 1.6, h, kind)


def porch():
    A.use("Stone_Porch", "Body_Trim")
    g = A.stonework
    sops = [(1, -59.0, "lancet", 2.6, 32.0, 40.0, False, 2), (3, -59.0, "lancet", 2.6, 32.0, 40.0, False, 4)]
    walls(PORCH, 3.0, 58.0, sops, core=CORE_L, mz={"all": FL - 0.15}, bands=((FL - 0.15, FL + 1.3, 2.0),), faces=(1, 3), quoin=False,
          bskip=(0, 2))
    for s in (-1, 1):
        A.box(g, M, (s * 15.75, -53.3, 30.5), (2.5, 2.6, 55.0), CORE_L)
        extrude(g, M, [(s * 12.7, -65.7), (s * 16.7, -65.7), (s * 16.7, -68.0), (s * 12.7, -68.0)], "z", FL - 0.15, FL + 1.3, LIMED[0])
    ring(g, PORCH, -0.3, 1.8, 56.6, 58.4, TRIM, skip=(2,))
    F0 = Face(PORCH[0], PORCH[1])
    f0 = F0.f
    # four receding pointed orders, each with its own colonnettes and moulded arch
    for k, h in enumerate(ORDERS):
        y0, y1 = k * OD, (k + 1) * OD
        az = P_SPRING + apex(h)
        holed_wall(g, f0, -16.0, 16.0, y0, y1, 3.0, 57.2, [(-h, h, 2.0, az)], CORE_L)
        pspandrels(g, f0, 0, P_SPRING, h, y0 - (1.4 if k == 0 else 0.0), y1, LIME[1] if k % 2 else LIME[3])
        arch_ring(g, f0, 0, P_SPRING, h, 0.06, 1.25, y0 - (1.95 if k == 0 else 0.55), y0 + 0.3, TRIM[k % 2], n=8)
        if k == 0:
            for j in range(9):
                t = (j + 0.5) / 9
                pts = pointed_arc(0, P_SPRING, h, 1.3, LK, 8)
                idx = min(7, int(t * 8))
                px, pz = pts[idx]
                for s in (-1, 1):
                    nub(A.spires, f0, (s * px, -1.6, pz), (s * 0.6, -0.3, 0.8), 0.8, TRIM[1])
        for s in (-1, 1):
            cx = s * (h + 0.68)
            A.box(g, f0, (cx, y0 - 0.1, FL + 0.7), (1.4, 1.4, 1.4), LIMED[k % 3])
            A.tube(g, f0, cx, y0 - 0.1, FL + 1.4, P_SPRING - 0.8, 0.52, 0.52, LIME[2] if k % 2 else TRIM[0], 8)
            A.box(g, f0, (cx, y0 - 0.1, P_SPRING - 0.4), (1.5, 1.5, 0.8), TRIM[0])
            octa(A.props, f0, (cx, y0 - 0.9, P_SPRING - 0.45), 0.3, GOLD, 1.0)
    masonry(f0, -17.0, 17.0, FL + 1.3, 56.6, [(-ORDERS[0], ORDERS[0], FL, P_SPRING + apex(ORDERS[0]))], big=4.6)
    # the door wall: a 12 by 16 passage under a lintel and a lit tympanum with the royal star
    yd0, yd1 = 4 * OD, 4 * OD + 1.2
    holed_wall(g, f0, -16.0, 16.0, yd0, yd1, 3.0, 57.2, [(-6.0, 6.0, 2.0, DOOR_H)], CORE_L)
    A.box(g, f0, (0, yd0 - 0.35, DOOR_H + 0.55), (2 * ORDERS[3] + 0.2, 0.9, 1.1), TRIM[0])
    extrude(A.glow, f0, pointed(0, DOOR_H + 1.1, DOOR_H + 1.1, 6.2), "y", yd0 - 0.12, yd0 - 0.03, GLOW)
    tz = DOOR_H + 1.1 + apex(6.2) * 0.42
    extrude(A.props, f0, circle(0, tz, 2.6, 20), "y", yd0 - 0.35, yd0 - 0.16, ROYAL)
    extrude(A.props, f0, star(0, tz, 2.4, 0.95, 8), "y", yd0 - 0.55, yd0 - 0.3, GOLD)
    for s in (-1, 1):
        A.beam(f0, (s * 1.2, yd0 - 0.3, DOOR_H + 1.3), (s * 5.0, yd0 - 0.3, DOOR_H + 5.2), 0.3, 0.25, GOLD, (0, -1, 0), A.props)
    # the crocketed gable over the portal, notched round the outer order
    zb, zt = P_SPRING, 58.0
    right = pointed_arc(0, P_SPRING, ORDERS[0], 1.35, LK, 8)
    notch = [(-px, pz) for px, pz in right] + [(px, pz) for px, pz in reversed(right[:-1])]
    extrude(g, f0, [(-15.0, zb)] + notch + [(15.0, zb), (0.0, zt)], "y", -2.7, -1.6, LIME[2])
    for s in (-1, 1):
        A.beam(f0, (s * 15.3, -2.2, zb - 0.4), (0, -2.2, zt + 0.5), 1.2, 1.7, TRIM[0], (0, -1, 0), g)
        for j in range(8):
            t = (j + 0.6) / 8.6
            px, pz = s * 15.3 * (1 - t), zb + (zt - zb) * t
            nub(A.spires, f0, (px + s * 0.5, -2.3, pz + 0.7), (s * 0.5, -0.3, 1.0), 0.95, TRIM[j % 2])
        pinnacle(f0 @ frame(s * 15.6, -2.4, 0), zb - 1.2, 1.1, 26.0 + 2.5 * s, 2 if s < 0 else 0)
    pinnacle(f0 @ frame(0, -2.2, 0), zt + 0.2, 0.8, 4.4, 4)
    disc_ring(A.stonework, f0, 0, 49.0, 2.3, 2.9, -3.1, -2.5, TRIM[0], 12)
    extrude(A.props, f0, circle(0, 49.0, 2.3, 16), "y", -2.95, -2.75, ROYAL)
    extrude(A.props, f0, star(0, 49.0, 2.0, 0.8, 8), "y", -3.25, -2.9, GOLD)
    # vestibule: ceiling, open door leaves, lantern, carpet
    A.use("Stone_Porch", "Body_Interior")
    A.box(A.stonework, M, (0, -55.2, FL + 27.7), (29.0, 6.4, 1.0), CORE_L)
    for x in (-9, 0, 9):
        A.box(A.body, M, (x, -55.2, FL + 26.8), (0.9, 6.38, 0.8), OAK)
    for s in (-1, 1):
        A.box(A.body, M, (s * 6.3, -55.3, FL + 8.1), (0.5, 5.8, 16.0), OAK2)
        for z in (FL + 2.0, FL + 13.0):
            A.box(A.props, M, (s * 6.62, -55.3, z), (0.16, 5.4, 0.5), IRON)
    A.box(A.props, M, (0, -55.2, FL + 25.6), (0.3, 0.3, 1.6), IRON)
    lantern(M, 0, -55.2, FL + 24.8, 1.2)
    A.box(A.props, M, (0, -55.0, FL + 0.04), (6.6, 8.6, 0.08), GOLD)
    A.box(A.props, M, (0, -55.0, FL + 0.1), (5.6, 8.4, 0.08), WINE)
    # the inner door wall into the hall
    A.use("Stone_Porch", "Body_Trim")
    Fi = Face((-17, -52), (17, -52))
    ih = FL + 15.0 + apex(6.0)
    holed_wall(A.stonework, Fi.f, -17.0, 17.0, 0.0, 2.5, 3.0, 46.0, [(-6.0, 6.0, 2.0, ih)], CORE_L)
    pspandrels(A.stonework, Fi.f, 0, FL + 15.0, 6.0, 0.0, 2.5, LIME[1])
    arch_ring(A.stonework, Fi.f, 0, FL + 15.0, 6.0, 0.06, 1.3, -0.6, 0.2, TRIM[0], n=7)
    # attic block behind under the hall roof so the porch roof never floats
    A.box(A.stonework, M, (0, -45.0, 52.0), (30.0, 14.0, 12.4), LIME[3])
    # turrets on the front corners, a rose in the gable, the gable roof
    for s, top, sh, kind in ((-1, 70.0, 20.0, 0), (1, 66.0, 23.0, 1)):
        cx, cy = s * 17.6, -66.2
        A.tube(g, M, cx, cy, 3.0, top, 3.3, 3.3, LIME[2], 8)
        for z in (FL + 1.0, 22.6, 38.0, 50.0, 60.0):
            annulus(g, cx, cy, 3.0, 3.9, z - 0.45, z + 0.45, TRIM[0], 8)
        for z in (14.0, 30.0, 44.0, 54.0, 64.0):
            A.box(A.glow, M @ frame(cx, cy, 0, -PI / 2 + s * 0.6), (0, -3.32, z), (0.7, 0.12, 3.2), GLOW)
        annulus(g, cx, cy, 3.0, 4.1, top - 0.6, top + 0.6, TRIM[1], 8)
        for k in range(8):
            a = PI / 8 + 2 * PI * k / 8
            A.box(g, M @ frame(cx, cy, 0, a), (3.8, 0, top - 1.6), (1.4, 1.0, 1.4), LIMED[k % 3])
        spire(cx, cy, top + 0.6, 3.9, sh, TEAL, 8, lambda t: (1 - t) ** 1.25, PI / 8, 1.8, crockets=3)
        for k in range(4):
            a = PI / 4 + PI / 2 * k
            pinnacle(M @ frame(cx + math.cos(a) * 4.1, cy + math.sin(a) * 4.1, 0, a), top + 0.6, 0.5, 5.0 + k * 0.6, 3)
    A.use("Stone_Porch", "Body_Roofs")
    rz = A.gable(M @ frame(0, 0, 0, PI / 2), -52.0, 0, 58.0, 28.0, 36.0, 19.0, GREENR, 1.2, 0.8, LIME[2], 3.8)
    rose(f0, 0, 66.5, 3.6, 0.0, 16)
    pinnacle(M @ frame(0, -66.6, 0), rz - 0.2, 1.2, 16.0, 4)
    for s in (-1, 1):
        wall_lantern(f0, s * 13.3, 10.0)


def hall_interior():
    A.use("Stone_Hall", "Body_Interior")
    room = [(-33.5, -10.5), (33.5, -10.5), (33.5, -49.5), (-33.5, -49.5)]
    n = len(room)
    for i in range(n):
        F = Face(room[i], room[(i + 1) % n])
        holes = []
        for o in HALL_OPS:
            fi, along, kind, w, sill, spring, thru = o[:7]
            if not thru:
                continue
            p = {0: (along, -49.5), 1: (33.5, along), 3: (-33.5, along)}.get(fi)
            if p and on_line(p, room[i], room[(i + 1) % n]):
                x = F.lx(p)
                holes.append((x - w / 2, x + w / 2, sill, top_of(kind, w, spring), kind))
        if i == 2:
            holes.append((-6.0, 6.0, FL, FL + 15.0 + apex(6.0), "door"))
        x1 = F.L / 2 - 0.3
        rect_holes = [h[:4] for h in holes]
        holed_wall(A.body, F.f, -F.L / 2, x1, -0.3, 0.0, FL, CEIL, rect_holes, PLASTER_IN)
        holed_wall(A.body, F.f, -F.L / 2 + 0.6, x1 - 0.3, -0.55, -0.3, FL, FL + 4.2, rect_holes, OAK2)
        holed_wall(A.body, F.f, -F.L / 2 + 0.6, x1 - 0.3, -0.75, -0.55, FL + 4.2, FL + 4.7, rect_holes, OAK)
        for h in holes:
            half = (h[1] - h[0]) / 2
            spring = h[3] - apex(half)
            pspandrels(A.body, F.f, (h[0] + h[1]) / 2, spring, half, -0.3, 0.0, PLASTER_IN)
            arch_ring(A.body, F.f, (h[0] + h[1]) / 2, spring, half, 0.05, 0.75, -0.62, -0.25, TRIM[0], n=5)
        A.box(A.body, F.f, ((-F.L / 2 + x1) / 2, -0.5, CEIL - 0.6), (x1 + F.L / 2, 0.8, 1.2), TRIM[0])
    # wall shafts between the windows rising to the ceiling, with gold capitals
    for sx in (-1, 1):
        for y in (-39.0, -24.0):
            if sx > 0:
                zs = FL + (int((y + 45.2) / 2.3) + 1) * (GAL - FL) / 12
                A.box(A.body, M, (sx * 33.05, y, (zs + CEIL - 1.3) / 2), (0.7, 1.6, CEIL - 1.3 - zs), TRIM[1])
            else:
                A.box(A.body, M, (sx * 33.05, y, (FL + CEIL) / 2), (0.7, 1.6, CEIL - FL - 1.3), TRIM[1])
            A.box(A.props, M, (sx * 32.8, y, CEIL - 2.2), (0.6, 2.2, 0.8), GOLD)
    for x in (-27.0, -10.0, 10.0, 27.0):
        A.box(A.body, M, (x, -49.05, (FL + CEIL) / 2), (1.6, 0.7, CEIL - FL - 1.3), TRIM[1])
        A.box(A.props, M, (x, -48.8, CEIL - 2.2), (2.2, 0.6, 0.8), GOLD)
    # the timber ceiling with hammer braces
    A.box(A.body, M, (0, -30.0, CEIL + 0.5), (67.0, 39.0, 1.0), OAK2)
    for x in range(-28, 29, 8):
        A.box(A.body, M, (x, -30.0, CEIL - 0.7), (1.2, 38.4, 1.4), OAK)
        for y, s in ((-48.9, 1), (-11.1, -1)):
            A.beam(M, (x, y, CEIL - 6.0), (x, y + s * 3.4, CEIL - 1.4), 0.7, 0.7, OAK2, (1, 0, 0), A.body)
            A.box(A.body, M, (x, y + s * 1.0, CEIL - 6.6), (1.0, 2.2, 0.8), OAK)
    for y in (-40.0, -20.0):
        A.box(A.body, M, (0, y, CEIL - 0.45), (66.4, 0.9, 0.9), OAK)
    # four clustered columns down the middle
    for x in (-7.0, 7.0):
        for y in (-42.0, -32.0):
            A.box(A.stonework, M, (x, y, FL + 0.5), (2.8, 2.8, 1.0), TRIM[1])
            A.tube(A.stonework, M, x, y, FL + 1.0, CEIL - 1.6, 1.0, 1.0, LIME[2], 12)
            for k in range(4):
                a = PI / 4 + k * PI / 2
                A.tube(A.props, M, x + math.cos(a) * 1.0, y + math.sin(a) * 1.0, FL + 1.0, CEIL - 1.6, 0.3, 0.3, TRIM[0], 6)
            A.box(A.stonework, M, (x, y, CEIL - 1.1), (3.0, 3.0, 1.0), TRIM[0])
            A.box(A.props, M, (x, y, CEIL - 1.9), (2.6, 2.6, 0.6), GOLD)
    # carpet from the door to the dais, the dais and the throne
    A.box(A.props, M, (0, -37.6, FL + 0.04), (6.6, 23.2, 0.08), GOLD)
    A.box(A.props, M, (0, -37.6, FL + 0.1), (5.6, 23.0, 0.08), WINE)
    A.box(A.body, M, (0, -22.2, FL + 0.45), (20.0, 7.6, 0.9), LIME[2])
    A.box(A.body, M, (0, -21.2, FL + 1.35), (14.0, 5.6, 0.9), TRIM[0])
    A.box(A.props, M, (0, -21.2, FL + 1.84), (12.4, 5.0, 0.08), WINE)
    tz = FL + 1.8
    th = A.piece("Seat")
    A.box(th, M, (0, -20.0, tz + 1.1), (4.2, 3.0, 2.2), GOLD)
    A.box(th, M, (0, -18.8, tz + 4.8), (4.2, 0.8, 7.4), GOLD)
    A.box(th, M, (0, -20.1, tz + 2.32), (3.4, 2.4, 0.24), WINE)
    A.box(th, M, (0, -19.3, tz + 5.0), (3.0, 0.3, 5.0), WINE)
    for s in (-1, 1):
        A.box(th, M, (s * 2.3, -20.0, tz + 3.1), (0.5, 3.0, 0.6), GOLD)
    extrude(th, M @ frame(0, -18.8, 0), star(0, tz + 9.2, 1.4, 0.6, 5), "y", -0.45, 0.45, GOLD)
    # gallery along the back wall on columns, reached by the stair on the east wall
    A.use("Stone_Hall", "Body_Interior")
    A.box(A.stonework, M, (0, -14.05, GAL - 0.6), (67.0, 7.1, 1.2), LIME[2])
    A.box(A.stonework, M, (-3.2, -17.95, GAL - 1.0), (60.0, 0.7, 1.9), TRIM[0])
    for x in (-27.0, -16.0, 16.0):
        A.tube(A.stonework, M, x, -16.6, FL + 0.8, GAL - 2.0, 0.9, 0.9, LIME[2], 12)
        A.box(A.stonework, M, (x, -16.6, GAL - 1.6), (2.4, 2.4, 0.8), TRIM[0])
        A.box(A.stonework, M, (x, -16.6, FL + 0.4), (2.4, 2.4, 0.8), TRIM[1])
    balustrade((-33.2, -17.3), (26.6, -17.3), GAL, 3.0, g=A.R["Body_Interior"])
    steps, rise, tread = 12, (GAL - FL) / 12, 2.3
    y0 = -17.6 - steps * tread
    for k in range(steps):
        top = FL + (k + 1) * rise
        A.box(A.stonework, M, (30.2, y0 + (k + 0.5) * tread, (FL - 0.25 + top) / 2), (6.0, tread, top - FL + 0.25), LIME[2] if k % 2 else TRIM[1])
        hh = top + 2.8 + 0.06 * (k % 2) - FL
        A.box(A.body, M, (26.9, y0 + (k + 0.5) * tread, FL + hh / 2), (0.6, tread, hh), LIMED[k % 2])
    A.beam(M, (26.9, y0, FL + rise + 3.0), (26.9, -17.6, GAL + 3.0), 0.7, 0.9, TRIM[0], (1, 0, 0), A.body)
    # doors into the keep (closed), the hearth
    for x, z in ((-18.0, GAL), (18.0, GAL), (-20.0, FL), (20.0, FL)):
        f = Face((x - 3, -10.8), (x + 3, -10.8)).f
        extrude(A.body, f, pointed(0, z, z + 6.0, 2.6), "y", -0.5, -0.05, OAK2)
        arch_ring(A.body, f, 0, z + 6.0, 2.6, 0.05, 0.8, -0.8, -0.05, TRIM[0], n=4)
        for zz in (z + 1.5, z + 5.0):
            A.box(A.props, f, (0, -0.6, zz), (4.4, 0.15, 0.4), IRON)
    hf = Face((-33.2, -32.0), (-33.2, -24.0)).f
    A.box(A.body, hf, (0, -1.2, FL + 0.5), (8.4, 2.4, 1.0), LIMED[0])
    for s in (-1, 1):
        A.box(A.body, hf, (s * 3.4, -1.1, FL + 3.8), (1.4, 2.2, 5.6), LIME[2])
    A.box(A.body, hf, (0, -1.3, FL + 7.2), (8.8, 2.6, 1.4), TRIM[0])
    extrude(A.body, hf, [(-4.2, FL + 7.9), (4.2, FL + 7.9), (2.6, FL + 15.0), (-2.6, FL + 15.0)], "y", -2.0, 0.0, LIME[3])
    extrude(A.props, hf, star(0, FL + 11.2, 1.6, 0.7, 8), "y", -2.2, -1.9, GOLD)
    for i in range(6):
        octa(A.glow, hf, (rng.uniform(-1.6, 1.6), -0.9, FL + 1.4 + rng.uniform(0, 1.2)), rng.uniform(0.5, 0.8), GLOW, 1.4)
    # banners
    banner("HallWest", Face((-33.2, -47.0), (-33.2, -41.0)).f, 0, -0.35, CEIL - 3.0, 4.0, 13.0, ROYAL)
    banner("HallWest2", Face((-33.2, -21.5), (-33.2, -15.5)).f, 0, -0.35, CEIL - 3.0, 4.0, 11.0, ROYAL)
    banner("HallEast", Face((33.2, -36.0), (33.2, -42.0)).f, 0.0, -0.35, CEIL - 3.0, 4.0, 11.0, WINE, True)
    banner("HallThrone", M @ frame(0, -11.2, 0), 0, -0.1, CEIL - 1.6, 7.0, 8.4, ROYAL)
    # long tables with benches, chairs by the hearth
    for x in (-17.0, 17.0):
        A.box(A.body, M, (x, -37.0, FL + 3.3), (4.2, 16.0, 0.5), LIGHTWOOD)
        for sy in (-1, 1):
            for sx in (-1, 1):
                A.box(A.body, M, (x + sx * 1.6, -37.0 + sy * 7.2, FL + 1.53), (0.6, 0.6, 3.06), OAK)
        for k in range(4):
            cy = -42.5 + k * 3.8
            A.tube(A.props, M, x, cy, FL + 3.55, FL + 3.75, 0.55, 0.45, GOLD, 8)
            A.tube(A.props, M, x, cy, FL + 3.75, FL + 4.9, 0.14, 0.14, GOLD, 6)
            A.tube(A.props, M, x, cy, FL + 4.9, FL + 5.6, 0.2, 0.2, PLASTER_IN, 6)
            octa(A.glow, M, (x, cy, FL + 5.95), 0.2, GLOW, 1.6)
            for sx in (-1, 1):
                A.tube(A.props, M, x + sx * 1.3, cy + 1.6, FL + 3.55, FL + 4.3, 0.28, 0.22, GOLD, 8)
        for sy in (-1, 1):
            b = A.piece("Seat")
            A.box(b, M, (x + sy * 3.4, -37.0, FL + 2.0), (1.3, 15.0, 0.4), OAK2)
            for yy in (-43.5, -37.0, -30.5):
                A.box(b, M, (x + sy * 3.4, yy, FL + 0.9), (1.0, 0.5, 1.8), OAK)
    for y in (-30.5, -25.5):
        c = A.piece("Seat")
        A.box(c, M, (-26.0, y, FL + 2.0), (1.6, 1.6, 0.4), OAK2)
        A.box(c, M, (-25.0, y, FL + 3.8), (0.3, 1.6, 3.2), OAK)
        A.box(c, M, (-26.0, y, FL + 2.25), (1.4, 1.4, 0.12), WINE)
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.box(c, M, (-26.0 + sx * 0.6, y + sy * 0.6, FL + 0.9), (0.3, 0.3, 1.8), OAK)
    # the steward's bar for drinks, with bottles and kegs high on the wall behind
    bar = A.piece("Counter")
    A.box(bar, M, (-27.9, -41.5, FL + 1.7), (2.2, 9.0, 3.4), OAK2)
    A.box(bar, M, (-27.9, -41.5, FL + 3.55), (2.8, 9.6, 0.3), LIGHTWOOD)
    for k in range(3):
        A.box(bar, M, (-26.75, -44.5 + k * 3.0, FL + 1.7), (0.12, 2.4, 2.6), OAK)
    for z in (FL + 6.2, FL + 8.6):
        A.box(A.props, M, (-32.75, -41.5, z), (0.9, 9.0, 0.25), OAK2)
        for k in range(9):
            A.tube(A.props, M, -32.7, -45.4 + k * 0.98, z + 0.13, z + 1.3 + 0.2 * (k % 2), 0.22, 0.18, GLASS[k % 5], 6)
    for y in (-44.0, -39.0):
        A.tube(A.props, M, -32.4, y, FL + 10.2, FL + 12.4, 1.0, 1.0, OAK2, 10)
        for z in (FL + 10.6, FL + 12.0):
            annulus(A.props, -32.4, y, 0.98, 1.08, z - 0.1, z + 0.1, IRON, 10)
    side = A.piece("Counter")
    A.box(side, M, (0, -11.5, GAL + 1.6), (12.0, 1.4, 3.2), OAK2)
    A.box(side, M, (0, -11.6, GAL + 3.35), (12.6, 1.8, 0.3), LIGHTWOOD)
    for k in range(7):
        A.tube(A.props, M, -4.5 + k * 1.5, -11.7, GAL + 3.5, GAL + 4.4, 0.25, 0.2, GLASS[k % 5], 6)
    for x, y, z in ((-31.4, -41.5, FL), (-9.0, -47.0, FL), (9.0, -47.0, FL), (5.5, -21.0, FL + 1.8), (0.0, -14.2, GAL), (10.5, -55.0, FL)):
        g = A.piece("NPC")
        A.box(g, M, (x, y, z + 0.06), (0.5, 0.5, 0.06), GOLD)
    # chandeliers
    for cx, cy, rr in ((0.0, -42.0, 3.2), (0.0, -33.0, 3.6), (-17.0, -37.0, 3.0), (17.0, -37.0, 3.0)):
        for k in range(10):
            t = 2 * PI * k / 10
            A.box(A.props, M, (cx + math.cos(t) * rr, cy + math.sin(t) * rr, 26.6 + 0.06 * (k % 2)), (2.0, 0.3, 0.3), GOLD, 0.0, Matrix.Rotation(t + PI / 2, 3, "Z"))
            A.box(A.glow, M, (cx + math.cos(t + PI / 10) * (rr + 0.1), cy + math.sin(t + PI / 10) * (rr + 0.1), 27.2), (0.35, 0.35, 0.9), GLOW)
            if k % 2 == 0:
                A.beam(M, (cx + math.cos(t) * (rr - 0.1), cy + math.sin(t) * (rr - 0.1), 26.7), (cx, cy, 30.0), 0.14, 0.14, IRON, (0, 0, 1), A.props)
        A.box(A.props, M, (cx, cy, 35.0), (0.25, 0.25, 10.0), IRON)
        octa(A.props, M, (cx, cy, 26.2), 0.6, GOLD, 1.4)


def on_line(p, a, b):
    p, a, b = Vector(p), Vector(a), Vector(b)
    ab = b - a
    t = (p - a).dot(ab) / ab.length_squared
    return -0.01 <= t <= 1.01 and (a + ab * t - p).length < 0.05


# -- the keep, its flyers and the Royal Tower -----------------------------------------------------------------------------------
KEEP = rect(-34, -8, 34, 44)
PIERS = (0.0, 14.5, 29.0)
TOWER = rect(-13, 5, 13, 31)
TC = (0.0, 18.0)


def keep():
    A.use("Stone_Keep", "Body_Roofs")
    ops = []
    for fi in (1, 3):
        for k, y in enumerate((7.25, 21.75)):
            ops += [(fi, y, "lancet", 4.0, 16.0, 26.0, False, k + fi), (fi, y, "lancet", 4.6, 36.0, 47.0, False, k + fi + 1),
                    (fi, y, "lancet", 3.6, 58.6, 66.0, False, k + fi + 2)]
    for k, x in enumerate((-15.0, 0.0, 15.0)):
        if x != 0.0:
            ops.append((2, x, "lancet", 4.0, 16.0, 26.0, False, k))
        ops += [(2, x, "lancet", 4.6, 36.0, 47.0, False, k + 1), (2, x, "lancet", 3.6, 58.6, 66.0, False, k + 2)]
    ops.append((2, 0.0, "pdoor", 6.0, FL, FL + 9.0, False, 0))
    for k, x in enumerate((-25.0, -13.0, 13.0, 25.0)):
        ops.append((0, x, "lancet", 4.2, 51.0, 63.0, False, k + 3))
    walls(KEEP, 3.0, 74.0, ops, T=3.0, mz={0: 45.6, 1: FL - 0.15, 2: FL - 0.15, 3: FL - 0.15},
          bands=((FL - 0.15, FL + 1.4, 2.0), (30.6, 31.5, 2.2), (53.6, 54.5, 2.2)), big=5.2, courses=(2.25, 2.5, 2.75), bskip=(0,))
    corbel_table(KEEP, 74.0, 2.8, 3.3)
    parapet(KEEP, 74.0, -0.4, 3.6, 3.4)
    hip(0, 18, 75.0, 61.0, 45.0, 17.0, GREENRD + GREENR[:2], 0.8, 4.4)
    # the royal crest on the keep front over the hall roof, banners either side
    kf = Face(KEEP[0], KEEP[1]).f
    A.box(A.stonework, kf, (0, -1.6, 60.0), (11.0, 2.6, 12.0), LIME[2])
    extrude(A.stonework, kf, [(-6.2, 66.0), (6.2, 66.0), (0, 70.4)], "y", -3.05, -0.2, TRIM[0])
    extrude(A.props, kf, circle(0, 60.5, 4.4, 24), "y", -3.15, -2.92, GOLD)
    extrude(A.props, kf, circle(0, 60.5, 3.8, 20), "y", -3.3, -3.1, ROYAL)
    extrude(A.props, kf, star(0, 60.5, 3.4, 1.4, 8), "y", -3.55, -3.25, GOLD)
    pinnacle(kf @ frame(0, -1.6, 0), 70.2, 0.8, 7.0, 4)
    for s in (-1, 1):
        banner("Keep" + ("West" if s < 0 else "East"), kf, s * 19.0, -2.4, 71.0, 3.6, 15.0, ROYAL)
    for x in (-19.0, -7.0, 7.0, 19.0):
        pinnacle(M @ frame(x, -9.6, 0), 77.4, 0.95, rng.uniform(13.0, 18.0))
    # balcony at the back over the door
    bf = Face(KEEP[2], KEEP[3]).f
    A.box(A.R["Body_Trim"], bf, (0, -3.2, 35.6), (10.0, 4.4, 0.8), LIME[2])
    for x in (-3.6, -1.2, 1.2, 3.6):
        A.box(A.stonework, bf, (x, -2.6, 34.4), (1.1, 3.6, 1.6), LIMED[1])
    balustrade((-5.0, 48.6), (5.0, 48.6), 36.0, 2.6)
    for s in (-1, 1):
        balustrade((s * 5.0, 47.8), (s * 5.0, 45.6), 36.0, 2.6)
        wall_lantern(bf, s * 5.4, FL + 6.4)
        banner("KeepBack" + ("West" if s < 0 else "East"), bf, s * 7.5, -2.4, 56.0, 3.4, 13.0, ROYAL)
    # flying buttresses on both sides: free piers with pinnacles, two flyers each
    for fi, s in ((1, 1), (3, -1)):
        F = Face(KEEP[fi], KEEP[(fi + 1) % 4])
        for k, y in enumerate(PIERS):
            x = F.lx((s * 34, y))
            m = F.f @ frame(x, 0, 0)
            g = A.stonework
            A.box(g, m, (0, -9.5, (3.0 + 40.0) / 2), (4.6, 4.4, 37.0), LIME[k % 5])
            A.box(g, m, (0, -9.5, 40.3), (5.0, 4.8, 0.6), TRIM[0])
            A.box(g, m, (0, -9.5, (40.6 + 57.0) / 2), (3.8, 3.6, 16.4), LIME[(k + 2) % 5])
            A.box(g, m, (0, -9.5, 57.3), (4.2, 4.0, 0.6), TRIM[1])
            for z in (14.0, 28.0):
                extrude(A.glow, m, pointed(0, z, z + 4.0, 0.7), "y", -11.82, -11.72, GLOW)
                arch_ring(g, m, 0, z + 4.0, 0.7, 0.05, 0.5, -12.05, -11.5, TRIM[1], n=3)
            pinnacle(m @ frame(0, -9.5, 0), 57.6, 1.45, rng.uniform(17.0, 24.0))
            flyer(m, 0, -9.5, 52.5, 0.8, 66.0, 1.6, 3.8, 2.4)
            flyer(m, 0, -9.5, 35.5, 0.8, 44.5, 1.4, 3.2, 2.0)
    # bartizans on the two front corners, corbelled out over the hall roof
    for s, prof, hh, col in ((-1, None, 14.0, TEAL), (1, lambda t: (1 - t) ** 0.8 * (1 + 0.9 * t * (1 - t)), 11.0, TEALD)):
        cx, cy = s * 35.6, -9.6
        A.stonework = A.R["Stone_Keep"]
        for k in range(5):
            A.tube(A.stonework, M, cx, cy, 64.0 + k * 0.9, 64.9 + k * 0.9, 0.8 + k * 0.6, 0.8 + k * 0.6, LIMED[k % 3], 12)
        A.tube(A.stonework, M, cx, cy, 68.5, 82.0, 3.4, 3.4, LIME[2], 14)
        annulus(A.stonework, cx, cy, 3.1, 4.0, 81.6, 82.6, TRIM[0], 14)
        for k in range(4):
            t = PI / 4 + k * PI / 2
            A.box(A.glow, M @ frame(cx, cy, 0, t), (3.42, 0, 75.5), (0.12, 0.8, 2.6), GLOW)
        spire(cx, cy, 82.6, 4.3, hh, col, 0, prof, 0.0, 2.0)


def royal_tower():
    A.use("Stone_Tower")
    ops = []
    for fi in range(4):
        c = 0.0 if fi in (0, 2) else 18.0
        ops += [(fi, c - 4.2, "lancet", 4.4, 93.0, 105.0, False, fi), (fi, c + 4.2, "lancet", 4.4, 93.0, 105.0, False, fi + 2),
                (fi, c, "lancet", 2.2, 84.6, 88.6, False, fi + 1)]
    walls(TOWER, 60.0, 116.0, ops, T=2.5, mz={"all": 74.0}, bands=((90.6, 91.5, 2.1),), big=4.4, courses=(2.0, 2.25, 2.5), quoin=False)
    g = A.stonework
    # clasping corner buttresses in three stages, small pinnacles on the set-offs, big ones on top
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        cx, cy = sx * 13.6, 18.0 + sy * 13.6
        m = M @ frame(cx, cy, 0, math.atan2(sy, sx) + PI / 2)
        for i, (wd, za, zb) in enumerate(((5.6, 70.0, 92.0), (4.8, 93.0, 104.0), (4.2, 105.0, 112.4))):
            A.box(g, m, (0, 0, (za + zb) / 2), (wd, wd, zb - za), LIME[(i + k) % 5])
            A.box(g, m, (0, 0, zb + 0.5), (wd + 0.5, wd + 0.5, 1.0), TRIM[i % 2])
            if i < 2:
                for q in (-1, 1):
                    pinnacle(m @ frame(q * (wd / 2 - 0.5), -(wd / 2 - 0.5), 0), zb + 1.0, 0.55, rng.uniform(6.0, 8.5), rng.choice((0, 1, 3)))
        pinnacle(m, 113.4, 2.0, (25.0, 22.5, 24.0, 21.0)[k], (1, 0, 1, 0)[k])
        for z, wd in ((80.0, 5.6), (97.0, 4.8)):
            extrude(A.glow, m, pointed(0, z, z + 4.0, 0.6), "y", -wd / 2 - 0.12, -wd / 2 - 0.02, GLOW)
    corbel_table(TOWER, 116.0, 2.4, 3.0)
    pierced_parapet(TOWER, 116.0, d_out=2.4)
    for fi in range(4):
        F = Face(TOWER[fi], TOWER[(fi + 1) % 4])
        pinnacle(F.f @ frame(0, -1.0, 0), 119.2, 0.8, rng.uniform(9.0, 11.5), 3)
    # the octagonal lantern with lit lancets, its corner pinnacles and flyers from the big pinnacles
    cx, cy = TC
    oct8 = [(cx + 8.8 * math.cos(PI / 8 + k * PI / 4), cy + 8.8 * math.sin(PI / 8 + k * PI / 4)) for k in range(8)]
    bops = [(k, ("lx", 0.0), "lancet", 2.6, 119.2, 126.2, False, k) for k in range(8)]
    walls(oct8, 116.4, 131.0, bops, T=1.8, mz={"all": 119.2}, bands=((130.0, 131.4, 1.4),), big=3.0, courses=(1.75, 2.0), quoin=False)
    for k in range(8):
        a = PI / 8 + k * PI / 4
        px, py = cx + 9.0 * math.cos(a), cy + 9.0 * math.sin(a)
        A.box(g, M @ frame(px, py, 0, a), (0, 0, 124.0), (1.4, 1.6, 14.0), LIME[k % 5])
        pinnacle(M @ frame(px, py, 0, a), 131.4, 0.6, rng.uniform(5.5, 8.0), rng.choice((0, 3)))
    for k in range(4):
        yaw = PI / 4 + k * PI / 2
        m = M @ frame(cx, cy, 0, yaw)
        flyer(m, 0, -18.6, 120.5, -8.0, 131.5, 0.9, 2.2, 1.2)
    spire(cx, cy, 131.2, 9.6, 22.5, GREENR, 8, lambda t: (1 - t) ** 1.5, PI / 8, 2.6, crockets=6)
    for k in range(4):
        th = k * PI / 2
        m = M @ frame(cx, cy, 0, th + PI / 2)
        A.box(A.spires, m, (0, -6.0, 136.6), (2.6, 3.2, 3.6), LIME[2])
        extrude(A.spires, m, [(-1.6, 138.3), (1.6, 138.3), (0, 141.0)], "y", -7.7, -4.6, GREENR[k % 5])
        extrude(A.glow, m, pointed(0, 135.0, 136.8, 0.7), "y", -7.8, -7.68, GLOW)
        octa(A.spires, m, (0, -7.6, 141.3), 0.3, GOLD)


# -- the back towers ------------------------------------------------------------------------------------------------------
SQT = rect(-43, 36, -27, 52)


def back_towers():
    cx, cy, r = 35.0, 45.0, 9.0
    wins = [(0.0, "lancet", 3.0, 20.0, 27.0), (PI / 2, "lancet", 3.0, 30.0, 37.0), (0.0, "lancet", 3.6, 44.0, 53.0),
            (PI / 2, "lancet", 3.6, 66.0, 75.0), (PI * 0.75, "slit", 1.4, 50.0, 54.0), (0.6, "lancet", 3.0, 70.0, 78.0),
            (-0.5, "slit", 1.4, 30.0, 34.0), (-PI / 2, "lancet", 3.0, 78.0, 84.0)]
    drum(cx, cy, r, -2.3, 90.0, 20, ((-0.6, 1.4, 2.0), (37.6, 38.5, 2.1), (62.0, 62.9, 2.2)), wins, mz=-0.6)
    drum_top(cx, cy, r, 90.0, minis=4)
    spire(cx, cy, 93.4, 8.6, 30.0, TEAL, 0, lambda t: (1 - t) ** 1.3, 0.0, 2.5, pennant=GOLD)
    A.use("Stone_Towers")
    ops = [(0, -38.5, "lancet", 2.6, 20.0, 26.0, False, 1), (0, -38.5, "lancet", 3.0, 46.0, 54.0, False, 2),
           (3, 44.0, "lancet", 3.0, 18.0, 25.0, False, 3), (3, 44.0, "lancet", 3.6, 40.0, 49.0, False, 4), (3, 44.0, "lancet", 3.0, 64.0, 72.0, False, 0),
           (2, -35.0, "lancet", 3.0, 22.0, 29.0, False, 5), (2, -35.0, "lancet", 3.6, 44.0, 53.0, False, 1), (2, -35.0, "lancet", 3.0, 66.0, 73.0, False, 2),
           (1, 48.0, "lancet", 2.6, 58.0, 65.0, False, 3)]
    walls(SQT, -2.0, 82.0, ops, T=2.5, mz={"all": -0.6}, bands=((-0.6, 1.4, 2.0), (34.6, 35.5, 2.2), (58.6, 59.5, 2.2)), big=4.4)
    corbel_table(SQT, 82.0, 2.6, 3.2)
    parapet(SQT, 82.0, -0.4, 3.0, 3.0)
    spire(-35.0, 44.0, 85.2, 10.4, 21.0, TEAL, 4, lambda t: (1 - t) ** 1.15, PI / 4, 3.0, pennant=ROYAL, crockets=4)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        pinnacle(M @ frame(-35.0 + sx * 9.3, 44.0 + sy * 9.3, 0, 0), 85.0, 1.1, (12.0, 14.5, 11.0, 13.5)[k])


# -- the wings -----------------------------------------------------------------------------------------------------------------
WW = rect(-82, -100, -49.5, -40)
EW = rect(49.5, -100, 82, -40)


def wing(poly, s):
    A.use("Stone_Wings", "Body_Roofs")
    xc = s * 65.75
    fo, fi = (3, 1) if s < 0 else (1, 3)
    xo, xi = s * 82.0, s * 49.5
    ops = [(0, xc, "lancet", 5.6, 8.0, 20.4, False, 2 + (s > 0)), (0, xc - 9.0 * s, "lancet", 2.6, 10.0, 17.0, False, 1)]
    for y in (-82.0, -70.0, -58.0, -46.0):
        ops += [(fo, y, "lancet", 2.8, 4.6, 9.6, False, int(-y) % 5), (fo, y, "lancet", 3.8, 15.0, 23.0, False, int(-y + 1) % 5)]
    ops += [(fi, -92.0, "pdoor", 5.0, 0.0, 8.0, False, 0), (fi, -82.0, "lancet", 2.8, 4.6, 9.6, False, 1), (fi, -76.0, "lancet", 2.8, 4.6, 9.6, False, 2)]
    for y in (-92.0, -82.0, -72.0, -62.0, -52.0):
        ops.append((fi, y, "lancet", 3.6, 15.0, 23.0, False, int(-y) % 6))
    for x in (s * 57.5, s * 74.0):
        ops.append((2, x, "lancet", 3.6, 15.0, 23.0, False, 3))
    walls(poly, -1.5, 30.0, ops, mz={"all": -0.6}, bands=((-0.6, 1.4, 2.1), (13.0, 13.9, 2.2)), big=5.0)
    corbel_table(poly, 30.0, 1.9, 3.4, skip=(0, 2))
    pierced_parapet(poly, 30.0, skip=(0, 2), d_out=2.2, h=2.8)
    Fo = Face(poly[fo], poly[(fo + 1) % 4])
    for y in (-76.0, -64.0, -52.0):
        gbuttress(Fo, Fo.lx((xo, y)), 27.0, -0.6, 5.0, 3.2, rng.uniform(13.0, 19.0))
    Fi = Face(poly[fi], poly[(fi + 1) % 4])
    for y in (-87.0, -67.0):
        gbuttress(Fi, Fi.lx((xi, y)), 25.0, -0.6, 4.2, 2.8, rng.uniform(12.0, 16.0))
    A.use("Stone_Wings", "Body_Roofs")
    rz = A.gable(M @ frame(0, 0, 0, PI / 2), -70.0, -xc, 30.6, 62.4, 30.0, 17.0, GREENR, 0.4, 1.0, LIME[2], 4.2)
    for y in (-101.0, -39.0):
        pinnacle(M @ frame(xc, y, 0), rz - 0.6, 1.0, rng.uniform(10.0, 13.0), 4 if y < -50 else 2)
    gf = Face((xc - 15, -101.2), (xc + 15, -101.2)).f
    rose(gf, 0, 37.6, 3.0, 0.0, 12)
    for y in (-84.0, -66.0, -50.0):
        lucarne(xo - s * 3.2, y, 33.4, GREENRD, s * PI / 2)
    for y in (-80.0, -60.0):
        lucarne(xi + s * 3.2, y, 33.4, GREENRD, -s * PI / 2)
    Fin = Face(poly[fi], poly[(fi + 1) % 4])
    banner("Wing" + ("West" if s < 0 else "East"), Fin.f, Fin.lx((xi, -97.0)), -2.4, 28.0, 3.6, 11.0, ROYAL)
    for y in (-88.0, -96.0):
        wall_lantern(Fin.f, Fin.lx((xi, y)), 8.6)


def wing_towers():
    cx, cy, r = -80.0, -98.0, 8.5
    wins = [(-PI / 2, "lancet", 3.0, 18.0, 24.0), (PI, "slit", 1.3, 10.0, 13.0), (-PI / 2 - 0.7, "slit", 1.3, 32.0, 35.0),
            (PI * 0.85, "lancet", 3.0, 36.0, 42.0), (-PI / 2, "lancet", 2.8, 40.0, 46.0)]
    drum(cx, cy, r, -2.0, 56.0, 18, ((-0.6, 1.4, 2.0), (28.6, 29.5, 2.2)), wins, mz=-0.6, g=A.R["Stone_Wings"])
    drum_top(cx, cy, r, 56.0, n=18, minis=4)
    spire(cx, cy, 59.4, 8.2, 24.0, TEAL, 0, lambda t: (1 - t) ** 1.7 * 0.8 + 0.2 * (1 - t), 0.0, 2.4, pennant=ROYAL)
    A.use("Stone_Wings")
    cx, cy = 80.0, -98.0
    oc = [(cx + 9.2 * math.cos(PI / 8 + k * PI / 4), cy + 9.2 * math.sin(PI / 8 + k * PI / 4)) for k in range(8)]
    ops = [(5, ("lx", 0.0), "lancet", 3.0, 14.0, 21.0, False, 1), (5, ("lx", 0.0), "lancet", 3.0, 34.0, 41.0, False, 3),
           (7, ("lx", 0.0), "lancet", 3.0, 24.0, 31.0, False, 2), (6, ("lx", 0.0), "lancet", 2.6, 46.0, 53.0, False, 0),
           (0, ("lx", 0.0), "lancet", 2.6, 40.0, 47.0, False, 4), (4, ("lx", 0.0), "slit", 1.3, 26.0, 29.0, False)]
    walls(oc, -2.0, 62.0, ops, T=2.4, mz={"all": -0.6}, bands=((-0.6, 1.4, 2.0), (31.6, 32.5, 2.0)), big=4.0, quoin=False)
    corbel_table(oc, 62.0, 2.0, 2.6)
    ring(A.stonework, oc, -0.4, 2.2, 62.0, 63.4, TRIM)
    spire(cx, cy, 63.4, 9.6, 29.0, TEAL, 8, lambda t: (1 - t) ** 1.35, PI / 8, 2.6, pennant=ROYAL, crockets=4)
    for k in range(8):
        a = PI / 8 + k * PI / 4
        pinnacle(M @ frame(cx + 10.6 * math.cos(a), cy + 10.6 * math.sin(a), 0, a), 63.4, 0.7, rng.uniform(7.0, 10.5), rng.choice((0, 1, 3)))


# -- the back of the castle ---------------------------------------------------------------------------------------------------
def back_and_garden():
    A.use("Stone_Base", "Body_Trim")
    n, rise, tread = 4, FL / 5, 2.8
    for k in range(n):
        top = FL - (k + 1) * rise
        y1 = 50.0 + (k + 1) * tread
        w = 18.6 - 0.1 * k
        A.box(A.stonework, M, (0, (49.6 - 0.07 * k + y1) / 2, (top - 1.0 - 0.05 * k) / 2), (w, y1 - 49.6 + 0.07 * k, top + 1.0 + 0.05 * k),
              LIME[2] if k % 2 else TRIM[1])
    balustrade((-26.6, 49.2), (-10.2, 49.2), FL)
    balustrade((10.2, 49.2), (25.4, 49.2), FL)
    balustrade((-49.2, -39.0), (-49.2, -5.0), FL)
    balustrade((49.2, -39.0), (49.2, -5.0), FL)
    A.use("Stone_Base", "Body_Trim")
    gx, gy = 0.0, 86.0
    annulus(A.stonework, gx, gy, 6.6, 8.0, -0.6, 1.8, LIME[2], 28)
    A.tube(A.stonework, M, gx, gy, -0.5, 0.6, 6.7, 6.7, LIMED[1], 28)
    A.tube(A.props, M, gx, gy, 0.62, 1.2, 6.6, 6.6, WATER[0], 28)
    A.tube(A.stonework, M, gx, gy, 0.6, 5.0, 1.3, 1.0, LIME[2], 12)
    A.tube(A.stonework, M, gx, gy, 5.0, 5.8, 1.0, 3.4, TRIM[0], 16)
    A.tube(A.props, M, gx, gy, 5.8, 6.1, 3.2, 3.2, WATER[1], 16)
    pinnacle(M @ frame(gx, gy, 0), 6.0, 0.6, 6.0, 3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = gx + sx * 20, gy + sy * 12
            for k, (dx, dy, w, d) in enumerate(((0, sy * 6.0, 22.0, 1.8), (sx * 10.2, 0, 1.8, 13.0))):
                A.box(A.R["Body_Trim"], M, (cx + dx, cy + dy, 0.8 + 0.08 * k), (w, d, 1.6 + 0.16 * k), rng.choice(HEDGE))
            for i in range(9):
                octa(A.props, M, (cx + rng.uniform(-8, 8), cy + rng.uniform(-4, 4), 0.4), rng.uniform(0.4, 0.6), rng.choice(FLOWER + LEAF[:1]), 1.0)
            tx, ty = gx + sx * 10, gy + sy * 6.5
            A.box(A.R["Stone_Base"], M, (tx, ty, 0.5), (2.4, 2.4, 1.6), LIMED[0])
            spire(tx, ty, 1.3, 1.8, 5.5, HEDGE, 0, lambda t: (1 - t) ** 0.9, 0.0, 1.4, g=A.props, finial=False)
    for x, y, s in ((-46, 80, 1.0), (44, 94, 0.9), (-70, 14, 1.1), (-66, 46, 0.95), (72, -14, 0.9), (68, 20, 1.0)):
        tree(x, y, s)
    for x in (-24.0, 24.0):
        A.box(A.body, M, (x, 70.0, 1.6), (6.0, 1.6, 0.4), LIME[2])
        for dx in (-2.3, 2.3):
            A.box(A.body, M, (x + dx, 70.0, 0.7), (0.9, 1.4, 1.4), LIMED[1])


def tree(x, y, s=1.0):
    A.tube(A.R["Body_Trim"], M, x, y, -0.3, 10 * s, 1.1 * s, 0.7 * s, OAK, 8)
    for i in range(14):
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
        move, why = {}, {}
        for key, items in buckets.items():
            group = items
            if len(group) < 2:
                continue
            if dirty is not None and not any(faces[k][1] in dirty for k in group):
                continue
            if len(set(faces[k][1] for k in group)) < 2:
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
                    if A_[1] == B_[1]:
                        continue
                    if not any(intersect_tri_tri_2d(*ta, *tb) for ta in A_[3] for tb in B_[3]):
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
                        print("  STUCK", g.name, tuple(round(c, 2) for c in lp), tuple(round(c, 3) for c in dn), round(size[isl], 2), why[isl][1:])
        for gi, g in enumerate(groups):
            for v in g.bm.verts:
                d = move.get(owner[(gi, v.index)])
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
porch()
hall_interior()
keep()
royal_tower()
back_towers()
wing(WW, -1)
wing(EW, 1)
wing_towers()
back_and_garden()
print("CASTLE pinnacles", PINNACLES[0])
defight()
ASSETS = [A]
publish(ASSETS, 0)
SOLIDS = None
_total, _count, _big = 0, 0, 0
_lo, _hi = [1e9] * 3, [-1e9] * 3
_Mi = M.inverted()
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    _big = max(_big, _t)
    assert _t < 15000, (_o.name, _t)
    for _v in _o.data.vertices:
        _q = _Mi @ (_o.matrix_world @ _v.co)
        for _i in range(3):
            _lo[_i] = min(_lo[_i], _q[_i])
            _hi[_i] = max(_hi[_i], _q[_i])
_kinds = {k: sum(1 for _o in bpy.data.collections["fae_kit"].objects if _o.name.startswith("Castle_" + k + "_")) for k in ("Seat", "Counter", "NPC")}
print(f"CASTLE {_count} meshes, {_total} triangles, biggest {_big}, seats {_kinds['Seat']}, counters {_kinds['Counter']}, npc {_kinds['NPC']}, "
      f"local bounds x {_lo[0]:.2f}..{_hi[0]:.2f} y {_lo[1]:.2f}..{_hi[1]:.2f} z {_lo[2]:.2f}..{_hi[2]:.2f}")
