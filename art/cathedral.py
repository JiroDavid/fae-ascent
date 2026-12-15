"""Cathedral of the Star, plot #2 of the City of Aster, in TRUE WORLD COORDINATES: one FBX, insert at the world origin
like foundation.fbx. Mondstadt style: pale warm limestone, twin west towers with teal copper spires, a rose window over the
portal facing the plaza, buttressed aisles with flyers, a transept, a lantern tower over the crossing, a polygonal apse,
and a cloister walk along the north aisle looking down on the Cloister Garden.
Local frame: origin at the plot centre on the platform top (plots.json), front door towards local -Y = the plot's
door side (west), local +X = north (the Cloister Garden side). The floor inside is 2.25 above the platform (three steps).
Mesh groups (each rolls over to a new mesh before the triangle limit):
  Cathedral_Stone_Walls / _Towers / _Base   collide   walls, piers, towers, buttresses, plinth, floors, steps
  Cathedral_Body_Interior                   collide   vaults, ceilings, organ loft, dais, altar, choir stalls
  Cathedral_Roof, Cathedral_Props, Cathedral_Glow   no collide (roofs, spires, tracery, statues, pews, glass)"""
import json
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
rng.seed(202)

PLOT = next(p for p in json.load(open(ART + r"\plan\plots.json"))["plots"] if p["id"] == 2)
M = frame(PLOT["centre"][0], PLOT["centre"][1], PLOT["floor"], PLOT["yaw"])

exec(open(ART + r"\city_palette.py").read(), globals())


def fit(family, n):
    """n tints cycled from one CITY_* family: list lengths stay as before so rng.choice draws (and geometry) do not change."""
    return tints(*(family[i % len(family)] for i in range(n)))


LIME = fit(CITY_STONE, 5)
LIMED = fit(CITY_STONE_DARK, 2)
TRIM = fit(CITY_TRIM, 2)
CORE_C = hexc("9A9080")
SLATE = fit(CITY_GREEN_ROOF, 5)   # main roofs: grey-green, no slate blue
SPIRE = fit(CITY_TEAL, 5)         # spires and pinnacle caps: teal copper
DECK = hexc("3F4F49")
SPIRE_RIB = hexc(CITY_TEAL_DARK[2])
SPIRE_RIB2 = hexc(CITY_TEAL_DARK[1])
NAVY = hexc(CITY_NAVY)
BRONZE = hexc(CITY_GOLD)
CLOTH = hexc(CITY_PLASTER[0])
PEW = fit(CITY_TIMBER, 3)
OAK, OAK2, IRON, TERRA = hexc(CITY_TIMBER_DARK[0]), hexc(CITY_TIMBER[1]), hexc(CITY_IRON), fit(CITY_TERRA, 5)
GLASSES = tints("3E6FD0", "C0455C", "E0A93A", "4AA078", "7C55B8", "5A8FE0")
GLOWC = hexc("FFD592")

FL = 2.25            # floor inside, above the platform
AZ, CZ, RZ = 29.0, 58.0, 80.0   # aisle wall top, clerestory top, main ridge
VS = 50.0            # vault springing
BAYS = 12
Y0, Y1 = -80.0, 38.7  # nave bays
BAY = (Y1 - Y0) / BAYS
BAY_Y = [Y0 + k * BAY for k in range(BAYS + 1)]


class Roll:
    """A mesh group that starts a new mesh (Name2, Name3...) before the triangle limit."""
    LIMIT = 4800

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


class Cathedral(City):
    def __init__(self):
        super().__init__("Cathedral", 1024)
        for g in (self.body, self.roof, self.glow, self.stonework, self.props):
            g.bm.free()
        self.R = {k: Roll("Cathedral_" + k) for k in ("Stone_Walls", "Stone_Towers", "Stone_Base", "Body_Interior",
                                                       "Roof", "Props", "Glow")}
        self.roof, self.props, self.glow = self.R["Roof"], self.R["Props"], self.R["Glow"]
        self.body = self.R["Body_Interior"]
        self.stonework = self.R["Stone_Walls"]

    def use(self, stone):
        self.stonework = self.R[stone]

    def groups(self):
        return [(g.name, g) for r in self.R.values() for g in r.parts]


A = Cathedral()


# -- helpers -----------------------------------------------------------------------------------------------------------------
def ext(g, m, outline, axis, a0, a1, colour):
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


def W(v):
    return M @ Vector(v)


class Face:
    """A wall centred on the line a->b (plot-local), t thick: local X along the wall, local -Y to the right of a->b."""

    def __init__(self, a, b, t):
        self.a, self.b, self.t = Vector(a), Vector(b), t
        d = self.b - self.a
        self.L = d.length
        self.e = d / self.L
        self.mid = (self.a + self.b) / 2
        self.loc = frame(self.mid.x, self.mid.y, 0, math.atan2(self.e.y, self.e.x))
        self.f = M @ self.loc

    def lx(self, p):
        return (Vector(p) - self.mid).dot(self.e)

    def out(self, x, d, z=0.0):
        """Plot-local point d out from the outer face at along-wall x."""
        return self.loc @ Vector((x, -self.t / 2 - d, z))


class Hole:
    """An opening in a wall: pointed ('point'), round ('round') or circular ('circle', centre zc and radius half)."""

    def __init__(self, x, half, sill, spring, shape="point", k=1.6):
        self.x, self.half, self.sill, self.spring, self.shape = x, half, sill, spring, shape
        self.r = k * half if shape == "point" else half
        if shape == "point":
            self.top = spring + math.sqrt(self.r ** 2 - (self.r - half) ** 2)
        elif shape == "round":
            self.top = spring + half
        else:
            self.top = spring + half
            self.sill = spring - half

    def half_at(self, z):
        if z < self.sill or z > self.top:
            return None
        if self.shape == "circle":
            return math.sqrt(max(0.0, self.half ** 2 - (z - self.spring) ** 2))
        if z <= self.spring:
            return self.half
        dz = z - self.spring
        if self.shape == "round":
            return math.sqrt(max(0.0, self.half ** 2 - dz ** 2))
        return max(0.0, math.sqrt(max(0.0, self.r ** 2 - dz ** 2)) - (self.r - self.half))

    def span(self, za, zb):
        lo, hi = max(za, self.sill), min(zb, self.top)
        if hi <= lo + 0.01:
            return None
        if self.shape == "circle":
            zz = min(max(self.spring, lo), hi)
        else:
            zz = lo
        hw = max(self.half_at(zz) or 0.0, self.half_at(lo) or 0.0, self.half_at(hi) or 0.0)
        return hw if hw > 0.05 else None

    def curved(self, za, zb):
        lo = self.spring - (self.half if self.shape == "circle" else 0.0)
        return self.shape != "rect" and za < self.top + 0.5 and zb > lo - 0.5

    def outline(self, n=6):
        x, h = self.x, self.half
        if self.shape == "circle":
            return circle(x, self.spring, h, 28)
        if self.shape == "round":
            return [(x - h, self.sill), (x + h, self.sill)] + [(x + h * math.cos(PI * i / n), self.spring + h * math.sin(PI * i / n)) for i in range(n + 1)]
        r = self.r
        am = math.acos((r - h) / r)
        right = [(x - (r - h) + r * math.cos(am * i / n), self.spring + r * math.sin(am * i / n)) for i in range(n + 1)]
        left = [(x + (r - h) - r * math.cos(am * (n - i) / n), self.spring + r * math.sin(am * (n - i) / n)) for i in range(n + 1)]
        return [(x - h, self.sill), (x + h, self.sill)] + right[:-1] + [(x, self.top)] + left[1:]


def wall(F, z0, z1, holes=(), colours=LIME, clip=None, course=(2.5, 2.75, 3.0, 3.25), block=(6.5, 11.5), core=True):
    """Coursed limestone the full thickness of the wall (both faces show the courses) over a recessed mortar core.
    Openings are cut course by course; curved heads use short courses so the voussoir ring hides the steps."""
    g = A.stonework
    t = F.t
    z, row = z0, 0
    while z < z1 - 0.05:
        h = rng.choice(course)
        if any(hl.curved(z, z + h) for hl in holes):
            h = 1.5
        h = min(h, z1 - z)
        if z1 - z - h < 0.8:
            h = z1 - z
        za, zb = z, z + h
        x0, x1 = clip(za, zb) if clip else (-F.L / 2, F.L / 2)
        if x1 - x0 < 0.3:
            break
        spans = [(x0, x1)]
        cuts = []
        for hl in holes:
            hw = hl.span(za, zb)
            if hw is None:
                continue
            a, b = hl.x - hw, hl.x + hw
            cuts.append((a, b, hl))
            spans = [p for s0, s1 in spans for p in ((s0, min(s1, a)), (max(s0, b), s1)) if p[1] - p[0] > 0.25]
        pieces = [(s0, s1, za, zb) for s0, s1 in spans]
        for a, b, hl in cuts:
            a, b = max(a, x0), min(b, x1)
            if b - a < 0.25:
                continue
            if hl.sill > za + 0.3:
                pieces.append((a, b, za, hl.sill))
            if hl.top < zb - 0.3 and hl.shape != "circle":
                pieces.append((a, b, hl.top, zb))
            if hl.shape == "circle" and hl.top < zb - 0.3:
                pieces.append((a, b, hl.top, zb))
        for s0, s1, q0, q1 in pieces:
            if core and s1 - s0 > 0.5:
                A.box(g, F.f, ((s0 + s1) / 2, 0, (q0 + q1) / 2), (s1 - s0 - 0.3, t - 0.45, q1 - q0), CORE_C)
            x = s0 - (block[0] * 0.5 if row % 2 else 0)
            while x < s1 - 0.05:
                w = rng.uniform(*block)
                a0, a1 = max(x, s0), min(x + w, s1)
                if s1 - a1 < 0.9:
                    a1 = s1
                x = a1
                if a1 - a0 < 0.35:
                    continue
                out, inn = rng.uniform(0.0, 0.24), rng.uniform(0.0, 0.1)
                A.box(g, F.f, ((a0 + a1) / 2, (inn - out) / 2, (q0 + q1) / 2), (a1 - a0 - 0.12, t + out + inn, q1 - q0 - 0.12),
                      rng.choice(colours))
        z = zb
        row += 1


def gable_clip(F, zb_, apex, half):
    """Clip for a gable wall: the courses narrow from `half` at zb_ to nothing at apex."""
    return lambda za, zb: (-half * (apex - zb) / (apex - zb_) - 0.0, half * (apex - zb) / (apex - zb_))


def ring(F, hl, rad=1.6, colours=TRIM, key=True, depth=0.5):
    """Voussoirs round an arched or circular head, through the full wall depth and standing proud of both faces."""
    g = A.stonework
    t = F.t + depth + 0.2
    if hl.shape == "circle":
        n = max(12, round(2 * PI * (hl.half + rad / 2) / 3.2) * 2)
        for i in range(n):
            a = 2 * PI * i / n
            rr = hl.half + rad / 2 - 0.15
            A.box(g, F.f, (hl.x + rr * math.cos(a), 0, hl.spring + rr * math.sin(a)), (rad, t + 0.06 * (i % 2), 2 * PI * rr / n + 0.12),
                  rng.choice(colours), 0.0, Matrix.Rotation(-a, 3, "Y"))
        return
    if hl.shape == "round":
        n = max(5, round(PI * (hl.half + rad / 2) / 1.5))
        n += 1 - n % 2
        rr = hl.half + rad / 2 - 0.15
        for i in range(n):
            a = PI * (i + 0.5) / n
            A.box(g, F.f, (hl.x + rr * math.cos(a), 0, hl.spring + rr * math.sin(a)), (rad, t + 0.06 * (i % 2), PI * rr / n + 0.12),
                  rng.choice(colours), 0.0, Matrix.Rotation(-a, 3, "Y"))
        return
    r, h = hl.r, hl.half
    am = math.acos((r - h) / r)
    rr = r + rad / 2 - 0.15
    n = max(3, round(am * rr / 1.5))
    for side in (-1, 1):
        cx = hl.x + side * (r - h)
        for i in range(n):
            a = am * (i + 0.5) / n
            px = cx - side * rr * math.cos(a)
            pz = hl.spring + rr * math.sin(a)
            A.box(g, F.f, (px, 0, pz), (rad, t + 0.06 * ((i + (side > 0)) % 2), am * rr / n + 0.12), rng.choice(colours), 0.0,
                  Matrix.Rotation(a if side > 0 else -a, 3, "Y"))
    if key:
        A.box(g, F.f, (hl.x, 0, hl.top + rad * 0.45), (rad * 0.9, t + 0.32, rad * 1.1), TRIM[0])


def glass(F, hl, colour):
    ext(A.glow, F.f, hl.outline(), "y", -0.09, 0.09, colour)


def tracery(F, hl, kind):
    """Stone tracery in the glass plane; kind varies window to window."""
    g = A.props
    x, h, s, sp = hl.x, hl.half, hl.sill, hl.spring
    c = TRIM[0]
    if kind == "none" or h < 1.2:
        return
    if kind in ("one", "two", "drop"):
        A.box(g, F.f, (x, 0, (s + sp) / 2 + 0.3), (0.32, 0.5, sp - s + 0.6), c)
    if kind in ("three", "trefoil"):
        for dx in (-h / 3, h / 3):
            A.box(g, F.f, (x + dx, 0, (s + sp) / 2 + 0.3), (0.28, 0.5, sp - s + 0.6), c)
    if kind in ("cross", "three"):
        A.box(g, F.f, (x, 0, s + (sp - s) * 0.55), (2 * h, 0.46, 0.3), c)
    if kind in ("two", "trefoil", "drop"):
        rr = h * 0.42
        zc = sp + (hl.top - sp) * 0.38
        for i in range(6):
            a = 2 * PI * i / 6
            A.box(g, F.f, (x + rr * math.cos(a), 0, zc + rr * math.sin(a)), (0.26, 0.4 + 0.08 * (i % 2), 2 * PI * rr / 6 + 0.1), c, 0.0, Matrix.Rotation(-a, 3, "Y"))
    if kind == "star":
        zc = sp + (hl.top - sp) * 0.35
        for i in range(4):
            a = PI * i / 4
            A.box(g, F.f, (x, 0, zc), (h * 1.5, 0.36 + 0.06 * i, 0.26), c, 0.0, Matrix.Rotation(a, 3, "Y"))
        A.box(g, F.f, (x, 0, (s + zc) / 2), (0.3, 0.5, zc - s), c)
    if kind == "cross":
        A.box(g, F.f, (x, 0, (s + hl.top) / 2), (0.3, 0.5, hl.top - s - 0.4), c)


def window(F, hl, colour, kind, rad=1.5, sill_stone=True):
    glass(F, hl, colour)
    ring(F, hl, rad)
    tracery(F, hl, kind)
    if sill_stone and hl.shape != "circle":
        A.box(A.stonework, F.f, (hl.x, -0.3, hl.sill - 0.3), (2 * hl.half + 1.4, F.t + 1.0, 0.55), TRIM[1])


def band(F, z, h, out, colour=TRIM[0], x0=None, x1=None, wrap=0.0):
    x0 = -F.L / 2 - wrap if x0 is None else x0
    x1 = F.L / 2 + wrap if x1 is None else x1
    A.box(A.stonework, F.f, ((x0 + x1) / 2, -F.t / 2 - out / 2 + 0.1, z + h / 2), (x1 - x0, out + 0.2, h), colour)


def plinth(F, x0=None, x1=None, wrap=0.0):
    """The moulded base course round the outside: a block and a sloped weathering on top."""
    x0 = -F.L / 2 - wrap if x0 is None else x0
    x1 = F.L / 2 + wrap if x1 is None else x1
    t = F.t
    A.box(A.R["Stone_Base"], F.f, ((x0 + x1) / 2, -t / 2 - 0.35 + 0.1, 0.3), (x1 - x0, 0.9, 1.8), LIMED[0])
    ext(A.R["Stone_Base"], F.f, [(-t / 2 - 0.8, 1.2), (-t / 2 + 0.15, 1.2), (-t / 2 + 0.15, 1.95)], "x", x0, x1, LIMED[1])


def tri_ext(g, m, pts, a0, a1, colour, axis="y"):
    ext(g, m, pts, axis, a0, a1, colour)


def slope(m, ya, yb, e, r, cols, tile=4.4, row=2.8, deck=True, lift=0.0):
    """Tiled roof slope in frame m: the ridge runs along local Y from ya to yb; e and r are (x, z) of eave and ridge."""
    g = A.roof
    ex, ez = e
    rx, rz = r
    d = Vector((rx - ex, 0, rz - ez))
    L = d.length
    u = d / L
    nrm = Vector((-u.z, 0, u.x))
    if nrm.z < 0:
        nrm = -nrm
    tilt = Matrix.Rotation(math.atan2(-u.z, u.x), 3, "Y")
    base = Vector((ex, 0, ez))
    if deck:
        c = base + d / 2 - nrm * 0.3
        A.box(g, m, (c.x, (ya + yb) / 2, c.z), (L + 0.4, yb - ya, 0.6), DECK, 0.0, tilt)
    rows = max(3, round(L / row))
    for i in range(rows):
        p = base + u * L * (i + 0.5) / rows + nrm * (0.22 + (0.16 if i % 2 else 0.0) + lift)
        y = ya - (tile * 0.5 if i % 2 else 0.0)
        while y < yb - 0.05:
            w = tile * rng.uniform(0.8, 1.2)
            a0, a1 = max(y, ya), min(y + w, yb)
            if yb - a1 < 0.8:
                a1 = yb
            y = a1
            if a1 - a0 < 0.4:
                continue
            A.box(g, m, (p.x, (a0 + a1) / 2, p.z), (L / rows + 0.25, a1 - a0 - 0.14, 0.32), rng.choice(cols), 0.0, tilt)


def ridge(m, x, z, ya, yb, cols, crest=True, step=6.5):
    A.box(A.roof, m, (x, (ya + yb) / 2, z + 0.25), (1.5, yb - ya, 0.9), cols[2])
    if crest:
        n = max(2, round((yb - ya) / step))
        for i in range(n + 1):
            y = ya + (yb - ya) * i / n
            A.box(A.props, m, (x, y, z + 1.2), (0.25, 0.25, 1.1), IRON)
            A.box(A.props, m, (x, y, z + 1.95), (0.7, 0.18, 0.7), GOLD, 0.0, Matrix.Rotation(PI / 4, 3, "Y"))
        A.box(A.props, m, (x, (ya + yb) / 2, z + 0.95), (0.2, yb - ya, 0.2), IRON)


def tri_roof(m, P0, P1, P2, cols, row=3.2, tile=4.8):
    """A triangular roof facet from apex P0 down to the eave edge P1-P2 (plot-local), tiled in rows."""
    P0, P1, P2 = Vector(P0), Vector(P1), Vector(P2)
    n = (P1 - P0).cross(P2 - P0).normalized()
    if n.z < 0:
        n = -n
    A.add(A.roof, m, [P0 - n * 0.6, P1 - n * 0.6, P2 - n * 0.6, P0, P1, P2], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], DECK)
    mid = (P1 + P2) / 2
    height = (P0 - mid).length
    rows = max(3, round(height / row))
    for i in range(rows):
        t = (i + 0.5) / rows
        L = P1.lerp(P0, t)
        R = P2.lerp(P0, t)
        a = (R - L)
        ln = a.length
        if ln < 0.6:
            continue
        a /= ln
        b = n.cross(a)
        if b.dot(P0 - mid) < 0:
            b = -b
        rot = Matrix((b, a, n)).transposed()
        cnt = max(1, round(ln / tile))
        off = 0.5 if i % 2 else 0.0
        edges = sorted({0.0, ln} | {min(ln, max(0.0, (k + off) * ln / cnt)) for k in range(cnt + 1)})
        lift = 0.22 + (0.16 if i % 2 else 0.0)
        for e0, e1 in zip(edges, edges[1:]):
            if e1 - e0 < 0.4:
                continue
            c = L + a * (e0 + e1) / 2 + n * lift
            A.box(A.roof, m, tuple(c), (height / rows + 0.25, e1 - e0 - 0.14, 0.32), rng.choice(cols), 0.0, rot)


# -- small pieces ------------------------------------------------------------------------------------------------------------
def pinnacle(m, x, y, z, s, kind, g=None):
    """A pinnacle standing at z (frame m); every kind reads differently from the street."""
    g = g or A.props
    st = A.stonework
    A.box(st, m, (x, y, z + 1.3 * s), (s, s, 2.6 * s), rng.choice(TRIM))
    A.box(st, m, (x, y, z + 2.75 * s), (s * 1.25, s * 1.25, 0.3 * s), TRIM[1])
    top = z + 2.9 * s
    if kind == "spike":
        A.tube(A.roof, m, x, y, top, top + 4.2 * s, 0.62 * s, 0.05, rng.choice(SPIRE), 4)
        A.props.blob(m @ Vector((x, y, top + 4.3 * s)), 0.22 * s, GOLD)
    elif kind == "orb":
        A.tube(st, m, x, y, top, top + 2.2 * s, 0.6 * s, 0.25 * s, TRIM[0], 8)
        A.props.blob(m @ Vector((x, y, top + 2.6 * s)), 0.45 * s, GOLD)
    elif kind == "star":
        A.tube(A.roof, m, x, y, top, top + 3.0 * s, 0.6 * s, 0.08, rng.choice(SPIRE), 8)
        ext(g, m @ frame(x, y, 0), star(0, top + 3.6 * s, 0.75 * s, 0.32 * s, 4), "y", -0.1, 0.1, GOLD)
    elif kind == "crown":
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.tube(st, m, x + sx * 0.38 * s, y + sy * 0.38 * s, top, top + 1.3 * s, 0.18 * s, 0.04, TRIM[0], 4)
        A.tube(A.roof, m, x, y, top, top + 3.4 * s, 0.4 * s, 0.05, SPIRE[1], 8)
        A.props.blob(m @ Vector((x, y, top + 3.5 * s)), 0.2 * s, GOLD)
    elif kind == "lantern":
        for sx in (-1, 1):
            for sy in (-1, 1):
                A.box(st, m, (x + sx * 0.4 * s, y + sy * 0.4 * s, top + 0.7 * s), (0.2 * s, 0.2 * s, 1.4 * s), TRIM[0])
        A.box(A.glow, m, (x, y, top + 0.7 * s), (0.45 * s, 0.45 * s, 0.9 * s), GLOWC)
        A.tube(A.roof, m, x, y, top + 1.4 * s, top + 3.2 * s, 0.72 * s, 0.05, SPIRE[3], 4)
    elif kind == "gablet":
        for k in range(4):
            gm = m @ frame(x, y, top, k * PI / 2)
            ext(st, gm, [(-0.5 * s, 0), (0.5 * s, 0), (0, 0.9 * s)], "y", -0.5 * s - 0.08 * k, 0.1, TRIM[k % 2])
        A.tube(A.roof, m, x, y, top + 0.5 * s, top + 3.4 * s, 0.45 * s, 0.05, SPIRE[0], 8)
        A.props.blob(m @ Vector((x, y, top + 3.5 * s)), 0.2 * s, GOLD)


def statue(m, x, y, z, h, kind, robe=None, face=0.0):
    """A carved figure facing local -Y of frame m at (x, y), feet at z."""
    s = h / 7.0
    f = m @ frame(x, y, z, face)
    g = A.props
    robe = robe or rng.choice(TRIM)
    A.box(g, f, (0, 0, 0.4 * s), (2.1 * s, 2.1 * s, 0.8 * s), LIMED[0])
    A.tube(g, f, 0, 0, 0.8 * s, 4.7 * s, 0.95 * s, 0.55 * s, robe, 8)
    A.box(g, f, (0, 0, 5.0 * s), (1.65 * s, 0.85 * s, 1.0 * s), robe)
    g.blob(f @ Vector((0, -0.05 * s, 6.05 * s)), 0.55 * s, TRIM[0])
    if kind == "sword":
        A.box(g, f, (0, -0.9 * s, 3.4 * s), (0.22 * s, 0.12 * s, 4.2 * s), TRIM[0])
        A.box(g, f, (0, -0.9 * s, 5.4 * s), (1.1 * s, 0.2 * s, 0.22 * s), GOLD)
        A.beam(f, (-0.75 * s, 0, 5.0 * s), (-0.1 * s, -0.85 * s, 5.5 * s), 0.38 * s, 0.38 * s, robe, (0, 0, 1), g)
        A.beam(f, (0.75 * s, 0, 5.0 * s), (0.1 * s, -0.85 * s, 5.5 * s), 0.38 * s, 0.38 * s, robe, (0, 0, 1), g)
    elif kind == "staff":
        A.box(g, f, (0.95 * s, -0.4 * s, 4.0 * s), (0.2 * s, 0.2 * s, 7.2 * s), OAK2)
        g.blob(f @ Vector((0.95 * s, -0.4 * s, 7.8 * s)), 0.35 * s, GOLD)
        A.beam(f, (0.75 * s, 0, 5.1 * s), (0.95 * s, -0.4 * s, 4.6 * s), 0.36 * s, 0.36 * s, robe, (0, 0, 1), g)
    elif kind == "book":
        A.box(g, f, (0, -0.8 * s, 4.4 * s), (1.3 * s, 0.35 * s, 1.0 * s), NAVY, 0.0, Matrix.Rotation(0.5, 3, "X"))
        for sx in (-1, 1):
            A.beam(f, (sx * 0.75 * s, 0, 5.0 * s), (sx * 0.5 * s, -0.75 * s, 4.4 * s), 0.34 * s, 0.34 * s, robe, (0, 0, 1), g)
    elif kind == "star":
        ext(g, f, star(0, 8.1 * s, 0.9 * s, 0.38 * s, 4), "y", -0.12 * s, 0.12 * s, GOLD)
        for sx in (-1, 1):
            A.beam(f, (sx * 0.75 * s, 0, 5.2 * s), (sx * 0.3 * s, -0.1 * s, 7.5 * s), 0.34 * s, 0.34 * s, robe, (0, 0, 1), g)
    elif kind == "wings":
        for sx in (-1, 1):
            ext(g, f @ frame(sx * 0.5 * s, 0.6 * s, 0, sx * 0.35), [(0, 3.4 * s), (sx * 2.2 * s, 6.6 * s), (sx * 0.6 * s, 5.6 * s)], "y", -0.1 * s, 0.1 * s, TRIM[1])
        A.box(g, f, (0, -0.6 * s, 4.9 * s), (0.9 * s, 0.4 * s, 0.6 * s), GOLD)
    elif kind == "lantern":
        A.box(g, f, (-0.9 * s, -0.5 * s, 5.4 * s), (0.18 * s, 0.18 * s, 1.6 * s), IRON)
        A.box(A.glow, f, (-0.9 * s, -0.5 * s, 4.3 * s), (0.6 * s, 0.6 * s, 0.8 * s), GLOWC)
        A.beam(f, (-0.75 * s, 0, 5.0 * s), (-0.9 * s, -0.5 * s, 6.1 * s), 0.34 * s, 0.34 * s, robe, (0, 0, 1), g)
    elif kind == "shield":
        ext(g, f, [(-0.8 * s, 5.0 * s), (0.8 * s, 5.0 * s), (0.8 * s, 3.6 * s), (0, 2.5 * s), (-0.8 * s, 3.6 * s)], "y", -1.1 * s, -0.85 * s, NAVY)
        A.box(g, f, (0, -1.15 * s, 4.1 * s), (0.5 * s, 0.1 * s, 0.5 * s), GOLD, 0.0, Matrix.Rotation(PI / 4, 3, "Y"))
    if kind in ("crown", "star", "book"):
        A.tube(g, f, 0, -0.05 * s, 6.4 * s, 6.85 * s, 0.5 * s, 0.6 * s, GOLD, 6)


def bell(m, x, y, z, r):
    A.tube(A.props, m, x, y, z, z + 0.25 * r, r, r * 0.98, BRONZE, 12)
    A.tube(A.props, m, x, y, z + 0.25 * r, z + 1.5 * r, r * 0.92, r * 0.55, BRONZE, 12)
    A.props.blob(m @ Vector((x, y, z + 1.55 * r)), 0.55 * r, BRONZE, 0.6)
    A.box(A.props, m, (x, y, z + 2.1 * r), (0.4, r * 3.2, 0.5), OAK)


def lantern(m, x, y, z, s=1.0):
    A.box(A.props, m, (x, y, z - 0.25 * s), (1.9 * s, 1.9 * s, 0.5 * s), IRON)
    A.box(A.props, m, (x, y, z + 0.25 * s), (0.9 * s, 0.9 * s, 0.5 * s), GOLD)
    A.box(A.glow, m, (x, y, z - 1.6 * s), (1.2 * s, 1.2 * s, 2.0 * s), GLOWC)
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.box(A.props, m, (x + sx * 0.7 * s, y + sy * 0.7 * s, z - 1.65 * s), (0.2 * s, 0.2 * s, 2.3 * s), IRON)
    A.box(A.props, m, (x, y, z - 2.9 * s), (1.6 * s, 1.6 * s, 0.35 * s), IRON)


def wall_lantern(F, x, z):
    f, t = F.f, F.t
    A.box(A.props, f, (x, -t / 2 - 0.3, z + 0.5), (0.9, 0.6, 2.4), IRON)
    A.beam(f, (x, -t / 2 - 0.3, z + 1.4), (x, -t / 2 - 2.5, z + 1.4), 0.3, 0.3, IRON, (1, 0, 0), A.props)
    lantern(f, x, -t / 2 - 2.5, z + 1.2, 0.8)


def banner(m, x, y, z, w, h, colour=NAVY, emblem="star"):
    g = A.props
    ext(g, m, [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z - h), (x, z - h + w * 0.35), (x - w / 2, z - h)], "y", y - 0.08, y + 0.08, colour)
    A.box(g, m, (x, y, z + 0.25), (w + 1.2, 0.4, 0.4), IRON)
    for s in (-1, 1):
        g.blob(m @ Vector((x + s * (w / 2 + 0.75), y, z + 0.25)), 0.4, GOLD)
    A.box(g, m, (x, y - 0.12, z - 0.5), (w, 0.1, 0.5), GOLD)
    if emblem == "star":
        ext(g, m, star(x, z - h * 0.45, w * 0.32, w * 0.13, 4), "y", y - 0.2, y - 0.1, GOLD)
    elif emblem == "ring":
        for i in range(8):
            a = 2 * PI * i / 8
            A.box(g, m, (x + w * 0.25 * math.cos(a), y - 0.14, z - h * 0.45 + w * 0.25 * math.sin(a)), (0.3, 0.1, w * 0.22), GOLD, 0.0, Matrix.Rotation(-a, 3, "Y"))
    else:
        A.box(g, m, (x, y - 0.14, z - h * 0.45), (w * 0.45, 0.1, w * 0.45), GOLD, 0.0, Matrix.Rotation(PI / 4, 3, "Y"))


def buttress(F, x, tiers, kind, gargoyle=False, flyer=None, colours=LIME):
    """Stepped buttress on the outer face of F at along-wall x. tiers: (top z, depth, width) from the ground up."""
    st = A.stonework
    t = F.t
    z = -0.6
    for i, (top, dep, wid) in enumerate(tiers):
        A.box(st, F.f, (x, -t / 2 - dep / 2 + 0.2, (z + top) / 2), (wid, dep + 0.4, top - z), colours[(i + int(x)) % len(colours)])
        nxt = tiers[i + 1][1] if i + 1 < len(tiers) else 0.0
        rise = (dep - nxt) * 0.7
        ext(st, F.f, [(-t / 2 - dep, top), (-t / 2 + 0.1, top), (-t / 2 + 0.1, top + rise + 0.2), (-t / 2 - nxt, top + rise)], "x",
            x - wid / 2 - 0.08, x + wid / 2 + 0.08, TRIM[i % 2])
        z = top
    top, dep, wid = tiers[-1]
    p = (x, -t / 2 - dep / 2)
    if kind:
        pinnacle(F.f, p[0], p[1], top + (dep * 0.7 if len(tiers) == 1 else 0.0) + 0.3, min(wid, dep) * 0.75, kind)
    if gargoyle:
        zz = tiers[-2][0] if len(tiers) > 1 else top - 3
        A.beam(F.f, (x, -t / 2 - tiers[-1][1], zz - 0.6), (x, -t / 2 - tiers[-1][1] - 2.6, zz - 0.2), 0.7, 0.7, LIMED[1], (1, 0, 0), A.props)
        A.props.blob(F.f @ Vector((x, -t / 2 - tiers[-1][1] - 2.8, zz)), 0.55, LIMED[0], 0.8)
    return F.loc @ Vector((x, -t / 2 - dep / 2, top))


def flyer(P, Q, w=1.5, h=1.3, colours=LIME):
    """Flying buttress from pier top P to wall point Q (plot-local), a sloped coping beam on a curved arch."""
    P, Q = Vector(P), Vector(Q)
    side = Vector((0, 1, 0)) if abs(Q.x - P.x) > abs(Q.y - P.y) else Vector((1, 0, 0))
    A.beam(M, tuple(P + Vector((0, 0, -0.3))), tuple(Q), h, w, TRIM[0], tuple(side), A.stonework)
    S = P + (Q - P) * 0.08 + Vector((0, 0, -3.5))
    E = Q + Vector((0, 0, -3.0))
    C = (S + E) / 2 + Vector((0, 0, 2.0))
    pts = [S * (1 - t) ** 2 + C * 2 * (1 - t) * t + E * t * t for t in [i / 6 for i in range(7)]]
    for a, b in zip(pts, pts[1:]):
        A.beam(M, tuple(a), tuple(b), h * 0.9, w * 0.9, rng.choice(colours), tuple(side), A.stonework)


def spire(cx, cy, z0, r, height, cols, lucarnes=4, rib=TRIM[0], crockets=GOLD, bands=(0.3, 0.62), finial="star"):
    """An octagonal slate spire in banded rows, stone ribs on its arrises, crockets, lucarnes and a gold finial."""
    rows = max(8, round(height / 3.0))
    m = M @ frame(cx, cy, 0, PI / 8)
    for k in range(rows):
        t0, t1 = k / rows, (k + 1) / rows
        r0, r1 = r * (1 - t0) + 0.28, r * (1 - t1) + 0.05
        A.tube(A.roof, m, 0, 0, z0 + height * t0, z0 + height * t1 + 0.3, max(r0, 0.12), max(r1, 0.08), cols[k % len(cols)], 8)
    for i in range(8):
        a = 2 * PI * i / 8
        b0 = Vector((math.cos(a) * (r + 0.35), math.sin(a) * (r + 0.35), z0))
        b1 = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, z0 + height - 0.4))
        A.beam(m, tuple(b0), tuple(b1), 0.55, 0.55, rib, (math.cos(a), math.sin(a), 0), A.roof)
        if crockets:
            nn = max(3, round(height / 7.5))
            for j in range(1, nn):
                p = b0.lerp(b1, j / nn) + Vector((math.cos(a), math.sin(a), 0)) * 0.45
                A.box(A.props, m, tuple(p), (0.55, 0.55, 0.55), crockets, 0.0, Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(PI / 4, 3, "Y"))
    for bt in bands:
        zz = z0 + height * bt
        rr = r * (1 - bt) + 0.55
        A.tube(A.roof, m, 0, 0, zz - 0.35, zz + 0.35, rr, rr - 0.1, GOLD if bt < 0.5 else rib, 8)
    for i in range(lucarnes):
        a = 2 * PI * (i + 0.5) / 8 if lucarnes == 8 else 2 * PI * (2 * i + 0.5) / 8 + PI / 8 * 0
        a = 2 * PI * (i * (8 // lucarnes)) / 8 + PI / 8
        f = m @ frame(math.cos(a) * r * 0.78, math.sin(a) * r * 0.78, z0 + 1.0, a + PI / 2)
        A.box(A.roof, f, (0, 0.2, 1.8), (2.4, 2.6, 3.6), TRIM[1])
        A.box(A.glow, f, (0, -1.15, 1.7), (1.1, 0.1, 1.8), GLOWC)
        ext(A.roof, f, [(-1.6, 3.6), (1.6, 3.6), (0, 5.6)], "y", -1.25, 1.4, cols[0])
    tip = z0 + height
    A.box(A.props, m, (0, 0, tip + 0.6), (0.3, 0.3, 2.4), IRON)
    A.props.blob(M @ Vector((cx, cy, tip + 1.1)), 0.65, GOLD)
    fm = M @ frame(cx, cy, 0, 0)
    if finial == "star":
        ext(A.props, fm, star(0, tip + 2.9, 1.5, 0.6, 4), "y", -0.15, 0.15, GOLD)
    elif finial == "cross":
        A.box(A.props, fm, (0, 0, tip + 2.9), (0.35, 0.35, 3.0), GOLD)
        A.box(A.props, fm, (0, 0, tip + 3.3), (1.9, 0.35, 0.35), GOLD)
    else:
        ext(A.props, fm, star(0, tip + 2.7, 1.3, 0.55, 6), "y", -0.15, 0.15, GOLD)
        A.box(A.props, fm, (1.4, 0, tip + 4.0), (2.2, 0.12, 1.4), GOLD)


# -- the plan --------------------------------------------------------------------------------------------------------------------
TA = 2.6   # main wall thickness
FACADE = Face((-14.6, -98.0), (14.6, -98.0), TA)
ARC_N = Face((13.3, -96.7), (13.3, Y1), TA)
ARC_S = Face((-13.3, Y1), (-13.3, -96.7), TA)
AISLE_N = Face((27.3, Y0), (27.3, Y1), 2.0)
AISLE_S = Face((-27.3, Y1), (-27.3, Y0), 2.0)
TR_W_N = Face((14.6, 40.0), (38.7, 40.0), TA)
TR_W_S = Face((-38.7, 40.0), (-14.6, 40.0), TA)
TR_E_N = Face((38.7, 64.0), (14.6, 64.0), TA)
TR_E_S = Face((-14.6, 64.0), (-38.7, 64.0), TA)
TR_END_N = Face((40.0, 38.7), (40.0, 65.3), TA)
TR_END_S = Face((-40.0, 65.3), (-40.0, 38.7), TA)
CR = [Face((-14.6, 40.0), (14.6, 40.0), TA), Face((13.3, 41.3), (13.3, 62.7), TA),
      Face((14.6, 64.0), (-14.6, 64.0), TA), Face((-13.3, 62.7), (-13.3, 41.3), TA)]
CH_N = Face((13.3, 65.3), (13.3, 90.0), TA)
CH_S = Face((-13.3, 90.0), (-13.3, 65.3), TA)
APSE_V = [(13.3 * math.cos(PI * k / 4), 90.0 + 13.3 * math.sin(PI * k / 4)) for k in range(5)]
APSE = [Face(APSE_V[k], APSE_V[k + 1], TA) for k in range(4)]
TOWER_BOX = {"N": (14.6, 32.6), "S": (-32.6, -14.6)}
TY0, TY1 = -100.0, -80.0
TT = 2.2
TOWER_TOP = 86.0


def tower_faces(key):
    x0, x1 = TOWER_BOX[key]
    h = TT / 2
    return {"front": Face((x0, TY0 + h), (x1, TY0 + h), TT), "right": Face((x1 - h, TY0 + TT), (x1 - h, TY1 - TT), TT),
            "back": Face((x1, TY1 - h), (x0, TY1 - h), TT), "left": Face((x0 + h, TY1 - TT), (x0 + h, TY0 + TT), TT)}


def base_and_floor():
    A.use("Stone_Base")
    g = A.stonework
    # the floor slabs, sunk 0.6 into the platform, their tops the floor inside
    A.box(g, M, (0, (-96.7 + Y1) / 2, (FL - 0.5) / 2), (54.6, Y1 + 96.7, FL + 0.5), LIMED[0])
    A.box(g, M, (0, 52.0, (FL - 0.47) / 2 - 0.01), (80.0 - 0.04, 26.6 - 0.04, FL + 0.47 - 0.02), LIMED[1])
    A.box(g, M, (0, (65.3 + 90.0) / 2, (FL - 0.44) / 2 + 0.005), (26.6 - 0.03, 24.7 + 0.04, FL + 0.44 - 0.01), LIMED[0])
    ext(g, M, [(13.3, 90.0)] + [(12.0 * math.cos(PI * k / 4), 90.0 + 12.0 * math.sin(PI * k / 4)) for k in range(1, 4)] + [(-13.3, 90.0)],
        "z", -0.41, FL - 0.02, LIMED[1])
    # the forecourt steps up to the portal: three risers of 0.75 on 2.2 treads, the top one a landing
    for k in range(3):
        y0 = -107.7 + 2.15 * k
        wid = 28.6 - 1.4 * k
        zb = -0.6 + 0.04 * k
        A.box(g, M, (0, (y0 - 99.3) / 2, (zb + 0.75 * (k + 1)) / 2), (wid, -99.3 - y0, 0.75 * (k + 1) - zb), rng.choice(LIMED + TRIM[1:]))
        A.box(g, M, (0, y0 + 0.35, 0.75 * (k + 1) + 0.04), (wid + 0.2, 0.7, 0.12), TRIM[0])
    # the cloister walk floor along the north aisle, with three steps down at its west end
    A.box(g, M, ((28.3 + 41.8) / 2, (Y0 + Y1) / 2 - 0.65, (FL - 0.45) / 2), (13.5, Y1 - Y0 - 1.3, FL + 0.45), LIMED[1])
    for k in range(2):
        top = FL - 0.75 * (k + 1)
        A.box(g, M, (36.2, Y0 - 2.2 * k - 1.1, (top - 0.52) / 2), (6.8 - 0.4 * k, 2.2, top + 0.52), LIMED[k % 2])


def facade():
    A.use("Stone_Walls")
    F = FACADE
    portal = Hole(0.0, 3.6, FL, FL + 10.0)
    rose = Hole(0.0, 9.0, 0, 42.0, "circle")
    wall(F, -0.6, CZ, [portal, rose])
    ring(F, portal, 1.4)
    # the portal: three receding orders of shafts and voussoirs, a gable over it and the doors standing open inside
    for k in range(3):
        h = portal.half + 0.9 + 1.15 * k
        y = -F.t / 2 - 0.25 - 0.75 * k
        hk = Hole(0.0, h, FL, FL + 10.0)
        r, am = hk.r, math.acos((hk.r - h) / hk.r)
        n = max(4, round(am * r / 1.3))
        for side in (-1, 1):
            cx = side * (r - h)
            for i in range(n):
                a = am * (i + 0.5) / n
                px, pz = cx - side * r * math.cos(a), hk.spring + r * math.sin(a)
                A.box(A.stonework, F.f, (px, y, pz), (1.1, 1.3 + 0.08 * ((i + (side > 0)) % 2), am * r / n + 0.1), TRIM[(i + k) % 2], 0.0,
                      Matrix.Rotation(a if side > 0 else -a, 3, "Y"))
            A.tube(A.stonework, F.f, side * h, y, FL, FL + 9.4, 0.5, 0.5, LIME[k], 8)
            A.box(A.stonework, F.f, (side * h, y, FL + 9.7), (1.3, 1.3, 0.6), GOLD if k == 1 else TRIM[0])
            A.box(A.stonework, F.f, (side * h, y, FL + 0.4), (1.3, 1.3, 0.8), TRIM[1])
    gy = -F.t / 2 - 2.35
    ext(A.stonework, F.f, [(-8.2, FL + 13.0), (8.2, FL + 13.0), (0.0, FL + 22.6)], "y", gy - 0.5, gy + 0.6, TRIM[0])
    for s in (-1, 1):
        A.beam(F.f, (s * 8.4, gy - 0.1, FL + 12.6), (0, gy - 0.1, FL + 23.0), 0.8, 1.4, LIME[2], (0, -1, 0), A.stonework)
        for j in range(1, 5):
            p = Vector((s * 8.4, gy - 0.6, FL + 12.6)).lerp(Vector((0, gy - 0.6, FL + 23.0)), j / 5)
            A.box(A.props, F.f, tuple(p + Vector((0, 0, 0.6))), (0.6, 0.6, 0.6), GOLD, 0.0, Matrix.Rotation(PI / 4, 3, "Y"))
        pinnacle(F.f, s * 9.0, gy, FL + 11.6, 1.2, "gablet" if s < 0 else "crown")
    ext(A.props, F.f, star(0, FL + 17.0, 2.2, 0.9, 8), "y", gy - 0.75, gy - 0.55, GOLD)
    A.box(A.props, F.f, (0, gy, FL + 24.4), (0.5, 0.5, 1.6), GOLD)
    A.props.blob(F.f @ Vector((0, gy, FL + 25.6)), 0.7, GOLD)
    for s in (-1, 1):
        A.box(A.props, F.f, (s * 3.9, F.t / 2 + 1.8, FL + 6.4), (0.45, 3.6, 12.6), OAK2)
        for zz in (2.0, 6.5, 11.0):
            A.box(A.props, F.f, (s * 3.6, F.t / 2 + 1.8, FL + zz), (0.2, 3.4, 0.45), IRON)
        wall_lantern(F, s * 10.5, FL + 8.0)
    # gallery of figures on a ledge between the portal gable and the rose
    A.box(A.stonework, F.f, (0, -F.t / 2 - 0.7, 24.6), (27.0, 1.6, 0.8), TRIM[1])
    for i in range(16):
        A.box(A.stonework, F.f, (-12.6 + i * 1.68, -F.t / 2 - 0.5, 23.8), (0.55, 1.1, 0.8), TRIM[0])
    figures = [(-10.6, "staff"), (-6.6, "book"), (-2.4, "wings"), (2.4, "star"), (6.6, "sword"), (10.6, "lantern")]
    for x, kind in figures:
        statue(F.f, x, -F.t / 2 - 0.85, 25.0, 4.9, kind)
    # the rose: a glass wheel of twelve coloured petals, spokes, foils and a golden star boss
    rg = A.glow
    n = 24
    for i in range(12):
        a0, a1 = 2 * PI * i / 12, 2 * PI * (i + 1) / 12
        pts = [(0.0, 42.0)] + [(8.95 * math.cos(a0 + (a1 - a0) * j / 2), 42.0 + 8.95 * math.sin(a0 + (a1 - a0) * j / 2)) for j in range(3)]
        ext(rg, F.f, pts, "y", -0.09 - 0.005 * (i % 2), 0.09 + 0.005 * (i % 2), GLASSES[i % 2 * 2 if i % 3 else 4] if i % 4 else GLASSES[0])
    ring(F, rose, 1.8)
    for i in range(12):
        a = 2 * PI * i / 12 + PI / 12
        A.box(A.props, F.f, (4.3 * math.cos(a) + 1.1 * math.cos(a), 0, 42.0 + 5.4 * math.sin(a)), (6.8, 0.6, 0.34), TRIM[0], 0.0, Matrix.Rotation(-a, 3, "Y"))
        fx, fz = 6.9 * math.cos(a - PI / 12), 42.0 + 6.9 * math.sin(a - PI / 12)
        for j in range(6):
            b = 2 * PI * j / 6
            A.box(A.props, F.f, (fx + 1.05 * math.cos(b), 0.04 * (j % 2), fz + 1.05 * math.sin(b)), (0.24, 0.66, 1.15), TRIM[1], 0.0, Matrix.Rotation(-b, 3, "Y"))
    for i in range(n):
        a = 2 * PI * i / n
        A.box(A.props, F.f, (2.2 * math.cos(a), 0, 42.0 + 2.2 * math.sin(a)), (0.4, 0.66 + 0.08 * (i % 2), 0.62), TRIM[0], 0.0, Matrix.Rotation(-a, 3, "Y"))
    ext(A.props, F.f, star(0, 42.0, 1.9, 0.8, 6), "y", -0.42, 0.42, GOLD)
    band(F, CZ - 1.2, 1.2, 1.0, TRIM[0])
    # the west gable over the nave roof
    clip = gable_clip(F, CZ, RZ - 0.6, F.L / 2)
    ocul = Hole(0.0, 2.4, 0, 66.5, "circle")
    wall(F, CZ, RZ - 0.6, [ocul], clip=clip)
    window(F, ocul, GLASSES[2], "none", 1.2)
    for s in (-1, 1):
        A.beam(F.f, (s * (F.L / 2 + 0.9), 0, CZ - 0.2), (0, 0, RZ + 0.7), 1.3, F.t + 1.0, TRIM[0], (0, -1, 0), A.stonework)
        for j in range(1, 7):
            p = Vector((s * (F.L / 2 + 0.9), -F.t / 2 - 0.6, CZ - 0.2)).lerp(Vector((0, -F.t / 2 - 0.6, RZ + 0.7)), j / 7)
            A.box(A.props, F.f, tuple(p + Vector((0, 0, 0.85))), (0.6, 0.6, 0.6), GOLD, 0.0, Matrix.Rotation(PI / 4, 3, "Y"))
    statue(F.f, 0, 0, RZ + 1.1, 6.2, "star", TRIM[0])


def tower(key):
    """A west tower: three stages, clasping buttresses, a hollow belfry with bells, pinnacles, parapet and spire."""
    A.use("Stone_Towers")
    faces = tower_faces(key)
    x0, x1 = TOWER_BOX[key]
    cx, cy = (x0 + x1) / 2, (TY0 + TY1) / 2
    north = key == "N"
    outer = "right" if north else "left"
    inner = "left" if north else "right"
    for name, F in faces.items():
        holes = []
        L = F.L
        bel = [Hole(dx, 2.3, 64.5, 73.5) for dx in (-L / 4, L / 4)]
        holes += bel
        if name == "front":
            if north:
                clock = None
                holes.append(Hole(0.0, 1.6, 31.0, 38.0))
            else:
                holes += [Hole(-2.6, 1.7, 33.0, 43.0), Hole(2.6, 1.7, 33.0, 43.0)]
        elif name == outer:
            holes.append(Hole(0.0, 2.0, 34.0, 44.0) if north else Hole(0.0, 1.5, 30.0, 39.0, "round"))
            holes.append(Hole(0.0, 1.3, 12.0, 17.0, "round") if north else Hole(0.0, 1.2, 14.0, 18.5))
        z0 = -0.6
        wall(F, z0, TOWER_TOP, holes, course=(2.75, 3.0, 3.25), block=(7.0, 12.0))
        for i, hl in enumerate(holes):
            if hl.sill > 60:
                ring(F, hl, 1.5)
                A.box(A.stonework, F.f, (hl.x, -0.3, hl.sill - 0.3), (2 * hl.half + 1.4, F.t + 1.0, 0.55), TRIM[1])
                for k in range(3):
                    A.box(A.props, F.f, (hl.x, 0.2 * (k % 2), hl.sill + 0.8 + k * 1.6), (2 * hl.half - 0.1, 0.18, 0.5), OAK, 0.0, Matrix.Rotation(0.5, 3, "X"))
            else:
                window(F, hl, GLASSES[(i + (2 if north else 4)) % 6], ["one", "cross", "none", "star"][(i + len(name)) % 4], 1.3)
        if name in ("front", outer):
            plinth(F, wrap=0.45 if name == "front" else 0.0)
        # stage bands round the tower, staggered a hair so corners never share a plane
        dz = 0.03 * list(faces).index(name)
        for zb in (26.0, 56.0):
            band(F, zb + dz, 1.0, 0.9, TRIM[0], wrap=1.0)
        band(F, TOWER_TOP - 1.6 + dz, 1.6, 1.3, TRIM[1], wrap=1.3)
        for i in range(9):
            x = -L / 2 + L * (i + 0.5) / 9
            A.box(A.stonework, F.f, (x, -F.t / 2 - 1.0, TOWER_TOP - 2.3 + dz), (0.8, 1.6, 0.9), TRIM[0])
    # belfry floor and the bells
    A.box(A.stonework, M, (cx, cy, 63.4), (x1 - x0 - 2 * TT - 0.04, TY1 - TY0 - 2 * TT - 0.04, 1.0), CORE_C)
    bell(M, cx, cy, 65.6, 2.6 if north else 2.3)
    bell(M, cx + (3.6 if north else -3.6), cy + 3.8, 66.2, 1.2)
    # clasping buttresses at the front corners
    F = faces["front"]
    for s, kinds in ((-1, ("orb", "spike")), (1, ("lantern", "gablet"))):
        x = s * (F.L / 2 - 1.5)
        k = kinds[0] if north else kinds[1]
        buttress(F, x, [(24.0, 2.0, 3.2), (52.0, 1.5, 2.8), (72.0, 0.9, 2.4)], None)
    Fo = faces[outer]
    xo = Fo.lx((x1 if north else x0, TY0 + 1.6))
    buttress(Fo, xo, [(24.0, 2.0, 3.2), (52.0, 1.5, 2.8), (72.0, 0.9, 2.4)], None)
    # roof slab, parapet and corner pinnacles
    A.box(A.stonework, M, (cx, cy, TOWER_TOP + 0.4), (x1 - x0 - 0.04, TY1 - TY0 - 0.04, 0.8), CORE_C)
    corner_kinds = ["spike", "gablet", "crown", "star"] if north else ["lantern", "orb", "gablet", "spike"]
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        pinnacle(M, cx + sx * ((x1 - x0) / 2 - 1.0), cy + sy * ((TY1 - TY0) / 2 - 1.0), TOWER_TOP + 0.8, 1.7, corner_kinds[i])
    for name, F in faces.items():
        n = 7
        for i in range(n):
            x = -F.L / 2 + 2.4 + (F.L - 4.8) * i / (n - 1)
            A.box(A.stonework, F.f, (x, -F.t / 2 + 0.6, TOWER_TOP + 1.9), (0.7, 0.7, 2.2), TRIM[i % 2])
        A.box(A.stonework, F.f, (0, -F.t / 2 + 0.6, TOWER_TOP + 3.25), (F.L - 3.6, 1.0, 0.5), TRIM[0])
    if north:
        spire(cx, cy, TOWER_TOP + 0.8, 7.4, 34.5, [SPIRE[2], SPIRE[0], SPIRE[4]], 4, SPIRE_RIB, GOLD, (0.3, 0.62), "star")
    else:
        spire(cx, cy, TOWER_TOP + 0.8, 7.0, 33.5, [SPIRE[0], SPIRE[2], SPIRE[1]], 8, SPIRE_RIB2, TRIM[0], (0.22, 0.5, 0.75), "vane")
    # the clock on the north tower, a long banner on the south
    F = faces["front"]
    if north:
        f = F.f
        y = -F.t / 2
        ext(A.stonework, f, circle(0, 46.0, 4.6, 24), "y", y - 0.6, y + 0.2, TRIM[0])
        ext(A.props, f, circle(0, 46.0, 3.9, 24), "y", y - 0.75, y - 0.55, CLOTH)
        for i in range(12):
            a = 2 * PI * i / 12
            A.box(A.props, f, (3.3 * math.cos(a), y - 0.82, 46.0 + 3.3 * math.sin(a)), (0.3, 0.12, 0.8 if i % 3 else 1.2), NAVY, 0.0, Matrix.Rotation(-a + PI / 2, 3, "Y"))
        A.box(A.props, f, (0.9, y - 0.95, 46.9), (0.3, 0.12, 2.6), GOLD, 0.0, Matrix.Rotation(-0.7, 3, "Y"))
        A.box(A.props, f, (-0.7, y - 0.95, 46.4), (0.3, 0.12, 1.7), GOLD, 0.0, Matrix.Rotation(0.9, 3, "Y"))
        A.props.blob(f @ Vector((0, y - 1.0, 46.0)), 0.35, GOLD)
        banner(F.f, 0, -F.t / 2 - 0.5, 24.0, 4.2, 11.0, NAVY, "ring")
    else:
        banner(F.f, 0, -F.t / 2 - 0.5, 30.0, 5.0, 15.0, NAVY, "star")
        banner(F.f, 0, -F.t / 2 - 0.5, 13.0, 3.6, 7.5, RED, "diamond")


def nave():
    A.use("Stone_Walls")
    # arcade and clerestory walls: piers 3 wide, arches 6.9 clear; pointed windows above the aisle roofs
    for F, north in ((ARC_N, True), (ARC_S, False)):
        holes = []
        for k in range(BAYS):
            yc = (BAY_Y[k] + BAY_Y[k + 1]) / 2
            x = F.lx((F.a.x, yc))
            holes.append(Hole(x, (BAY - 3.0) / 2, FL, FL + 15.0))
            holes.append(Hole(x, 2.2, 38.5, 45.0))
        wall(F, -0.6, CZ, holes)
        for i, hl in enumerate(holes):
            if hl.sill > 10:
                window(F, hl, GLASSES[(i // 2 + (0 if north else 3)) % 6], ["two", "one", "drop", "star", "trefoil", "cross"][(i // 2 + (1 if north else 0)) % 6], 1.4)
            else:
                ring(F, hl, 1.5, LIME)
        band(F, CZ - 1.0, 1.0, 1.2, TRIM[0])
        # shafts up the nave side of every pier to the vault, with capitals
        for k in range(1, BAYS):
            x = F.lx((F.a.x, BAY_Y[k]))
            A.tube(A.stonework, F.f, x, F.t / 2 + 0.45, FL, VS - 0.6, 0.5, 0.5, TRIM[k % 2], 8)
            A.box(A.stonework, F.f, (x, F.t / 2 + 0.5, VS - 0.3), (1.6, 1.3, 0.8), GOLD if k % 3 == 0 else TRIM[0])
            A.box(A.stonework, F.f, (x, F.t / 2 + 0.4, FL + 0.45), (1.4, 1.1, 0.9), TRIM[1])
            for side in (-1, 1):
                A.box(A.stonework, F.f, (x + side * 1.5, 0, FL + 14.6), (1.0, F.t + 0.6, 0.8), TRIM[0])
    # aisle outer walls: tall lancets on the south, high windows and the cloister door on the north
    for F, north in ((AISLE_N, True), (AISLE_S, False)):
        holes = []
        door_bay = 5
        for k in range(BAYS):
            yc = (BAY_Y[k] + BAY_Y[k + 1]) / 2
            x = F.lx((F.a.x, yc))
            if north:
                holes.append(Hole(x, 1.6, 20.8, 23.4))
                if k == door_bay:
                    holes.append(Hole(x, 3.0, FL, FL + 9.5))
            else:
                holes.append(Hole(x, 2.4, 10.0, 20.0))
        wall(F, -0.6, AZ, holes, block=(5.5, 10.0))
        tr = ["one", "two", "cross", "star", "trefoil", "drop", "one", "three", "two", "star", "cross", "drop"]
        for i, hl in enumerate(holes):
            if hl.sill < 5:
                ring(F, hl, 1.4)
                A.box(A.props, F.f, (hl.x - hl.half + 0.3, F.t / 2 + 1.6, FL + 5.0), (0.45, 3.0, 9.8), OAK2)
            else:
                window(F, hl, GLASSES[(i * 2 + (1 if north else 0)) % 6], tr[(i + (3 if north else 0)) % len(tr)], 1.3)
        if not north:
            plinth(F)
        A.box(A.stonework, F.f, (0, -F.t / 2 - 0.45, AZ - 0.5), (F.L, 1.3, 1.0), TRIM[0])
        for i in range(int(F.L / 4.4)):
            A.box(A.stonework, F.f, (-F.L / 2 + 2.2 + i * 4.4, -F.t / 2 - 0.5, AZ - 1.45), (0.8, 1.0, 0.9), TRIM[1])
    # buttresses with flyers to the clerestory, each one finished differently
    kinds_s = ["spike", "orb", "gablet", "crown", "star", "lantern", "spike", "gablet", "orb", "crown", "star"]
    kinds_n = ["gablet", "crown", "spike", "star", "orb", "spike", "lantern", "crown", "gablet", "orb", "spike"]
    for F, north, kinds in ((AISLE_N, True, kinds_n), (AISLE_S, False, kinds_s)):
        for k in range(1, BAYS):
            x = F.lx((F.a.x, BAY_Y[k]))
            dep = 5.2 if north else 6.0 - 0.4 * (k % 2)
            tiers = [(12.0 + (k % 3), dep, 3.2), (24.0 + (k % 2), dep - 1.4, 2.8), (31.5 + 0.5 * (k % 3), dep - 2.6, 2.4)]
            top = buttress(F, x, tiers, kinds[k - 1], gargoyle=(k % 3 == 1))
            sgn = 1 if north else -1
            P = Vector((sgn * (28.3 + 0.6), BAY_Y[k], tiers[-1][0] - 0.6))
            Q = Vector((sgn * 14.75, BAY_Y[k], 47.0))
            flyer(P, Q)


def aisle_roofs():
    for sgn in (1, -1):
        m = M @ frame(0, 0, 0, 0)
        xe, xr = sgn * 29.4, sgn * 14.6
        ze, zr = AZ - 0.2, 36.3
        slope(m, Y0, Y1, (xe, ze), (xr, zr), SLATE, 6.2, 3.2)
    # cloister walk: outer arcade on the platform edge, lean-to terracotta roof against the aisle
    F = Face((40.8, Y0), (40.8, Y1 - 1.3), 2.0)
    holes = []
    for k in range(BAYS):
        yc = (BAY_Y[k] + BAY_Y[k + 1]) / 2 - (0.65 if k == BAYS - 1 else 0.0)
        x = F.lx((40.8, yc))
        holes.append(Hole(x, (BAY - 2.4) / 2 - (0.65 if k == BAYS - 1 else 0.0), FL + 3.2, FL + 8.0, "round"))
    A.use("Stone_Base")
    wall(F, -0.6, 15.6, holes, block=(4.4, 8.0))
    for hl in holes:
        ring(F, hl, 1.1, LIME)
        A.box(A.stonework, F.f, (hl.x, 0, hl.sill + 0.25), (2 * hl.half + 0.2, F.t + 0.5, 0.5), TRIM[0])
        for j in range(3):
            A.props.blob(F.f @ Vector((hl.x - hl.half * 0.6 + j * hl.half * 0.6, -F.t / 2 - 0.2, hl.sill + 0.8)), 0.65, rng.choice(LEAF), 0.8)
            A.props.blob(F.f @ Vector((hl.x - hl.half * 0.6 + j * hl.half * 0.6 + 0.3, -F.t / 2 - 0.5, hl.sill + 1.3)), 0.32, rng.choice(FLOWER))
    plinth(F)
    A.box(A.stonework, F.f, (0, 0, 15.85), (F.L, F.t + 0.8, 0.5), TRIM[1])
    slope(M, Y0, Y1 - 1.3, (42.2, 15.75), (28.3, 20.0), TERRA, 4.6, 2.9)
    # the west end of the walk: an arched entrance over the steps, the wall closing up under the lean-to roof
    E = Face((32.6, Y0 + 0.8), (39.8, Y0 + 0.8), 1.6)
    arch = Hole(E.lx((36.2, Y0)), 3.0, FL, FL + 7.0, "round")
    roofz = lambda x: 15.75 + 4.25 * (42.2 - x) / 13.9  # noqa: E731
    wall(E, -0.4, 15.6, [arch], block=(3.0, 5.0))
    ring(E, arch, 1.1, LIME)
    ext(A.stonework, E.f, [(-E.L / 2, 15.6), (E.L / 2, 15.6), (E.L / 2, roofz(39.8) - 0.2), (-E.L / 2, roofz(32.6) - 0.2)], "y", -0.7, 0.7, LIME[1])
    A.box(A.props, E.f, (0, -1.4, FL + 12.0), (4.0, 0.3, 1.2), NAVY)
    ext(A.props, E.f, star(0, FL + 12.0, 0.5, 0.2, 4), "y", -1.62, -1.5, GOLD)
    A.box(A.body, M, (34.1, (Y0 + Y1 - 1.3) / 2, 15.0), (11.4, Y1 - Y0 - 1.3, 0.5), OAK2)
    for k in range(BAYS + 1):
        A.box(A.body, M, (34.1, BAY_Y[k] + (0.6 if k == 0 else -0.6 if k == BAYS else 0.0), 14.5), (11.4, 0.7, 0.6), OAK)
        if 0 < k < BAYS and k % 3 == 2:
            lantern(M, 36.4, BAY_Y[k] + BAY / 2, 13.9, 0.7)
    for y in (-60.0, -20.0, 18.0):
        A.box(A.props, M, (38.3, y, FL + 1.4), (1.5, 5.0, 0.4), OAK2)
        for dy in (-2.0, 2.0):
            A.box(A.props, M, (38.3, y + dy, FL + 0.6), (1.3, 0.5, 1.2), LIMED[0])


def nave_roof():
    m = M
    for sgn in (1, -1):
        slope(m, -98.0 - 1.0, 38.7, (sgn * 15.9, CZ - 0.4), (0.0, RZ), SLATE, 6.4, 3.4)
    ridge(m, 0.0, RZ, -99.0, 38.7, SLATE)
    for sgn in (1, -1):
        slope(m, 65.3, 90.0, (sgn * 15.9, CZ - 0.4), (0.0, RZ), SLATE, 5.4, 3.4)
    ridge(m, 0.0, RZ, 65.3, 90.0, SLATE, step=5.0)
    pts = [(15.9 * math.cos(PI * k / 4), 90.0 + 15.9 * math.sin(PI * k / 4), CZ - 0.4) for k in range(5)]
    for k in range(4):
        tri_roof(M, (0.0, 90.0, RZ + 0.05 * k), pts[k], pts[k + 1], SLATE)
    for sgn in (1, -1):
        mt = M @ frame(0, 52.0, 0, -PI / 2)
        if sgn > 0:
            ya, yb = 14.6, 41.3 + 1.0
        else:
            ya, yb = -41.3 - 1.0, -14.6
        for s2 in (1, -1):
            slope(mt, ya, yb, (s2 * 13.3 + s2 * 2.6, CZ - 0.4), (0.0, RZ), SLATE, 5.4, 3.4)
        ridge(mt, 0.0, RZ, ya, yb, SLATE)


def transept():
    A.use("Stone_Walls")
    tr = ["two", "star", "cross", "drop", "three", "one"]
    for F, north, west in ((TR_W_N, True, True), (TR_W_S, False, True), (TR_E_N, True, False), (TR_E_S, False, False)):
        holes = []
        xa = F.lx((20.45 if north else -20.45, F.a.y))
        xb = F.lx((33.5 if north else -33.5, F.a.y))
        if west:
            holes += [Hole(xa, 5.0, FL, FL + 13.0), Hole(xa, 2.2, 38.5, 45.0), Hole(xb, 2.4, 24.0, 41.0)]
        else:
            holes += [Hole(F.lx((21.0 if north else -21.0, F.a.y)), 2.6, 14.0, 40.0), Hole(F.lx((32.0 if north else -32.0, F.a.y)), 2.6, 14.0, 40.0)]
        wall(F, -0.6, CZ, holes)
        for i, hl in enumerate(holes):
            if hl.sill < 5:
                ring(F, hl, 1.5, LIME)
            else:
                window(F, hl, GLASSES[(i + (1 if north else 4) + (2 if west else 0)) % 6], tr[(i + (0 if north else 3) + (1 if west else 0)) % 6], 1.4)
        if not west:
            plinth(F)
        elif not north:
            plinth(F, -F.L / 2, F.lx((-28.3, 40.0)))
        band(F, CZ - 1.0, 1.0, 1.2, TRIM[0])
    for F, north in ((TR_END_N, True), (TR_END_S, False)):
        if north:
            holes = [Hole(0.0, 7.5, 0, 40.0, "circle"), Hole(-6.0, 2.2, 12.0, 26.0), Hole(6.0, 2.2, 12.0, 26.0)]
        else:
            holes = [Hole(-5.5, 2.2, 12.0, 36.0), Hole(0.0, 2.6, 12.0, 40.0), Hole(5.5, 2.2, 12.0, 36.0), Hole(0.0, 2.6, 0, 50.5, "circle")]
        wall(F, -0.6, CZ, holes)
        for i, hl in enumerate(holes):
            if hl.shape == "circle" and hl.half > 5:
                for j in range(8):
                    a0, a1 = 2 * PI * j / 8, 2 * PI * (j + 1) / 8
                    pts = [(0.0, hl.spring)] + [(7.45 * math.cos(a0 + (a1 - a0) * q / 3), hl.spring + 7.45 * math.sin(a0 + (a1 - a0) * q / 3)) for q in range(4)]
                    ext(A.glow, F.f, pts, "y", -0.09, 0.09, GLASSES[(j * 3) % 6])
                ring(F, hl, 1.7)
                for j in range(8):
                    a = 2 * PI * j / 8
                    A.box(A.props, F.f, (4.0 * math.cos(a), 0, hl.spring + 4.0 * math.sin(a)), (6.8, 0.55, 0.36), TRIM[0], 0.0, Matrix.Rotation(-a, 3, "Y"))
                ext(A.props, F.f, circle(0, hl.spring, 1.6, 16), "y", -0.4, 0.4, GOLD)
            else:
                window(F, hl, GLASSES[(i + (0 if north else 2)) % 6], ["drop", "three", "two", "none"][i % 4] if not north else ["none", "star", "cross"][i], 1.4)
        plinth(F, wrap=0.0)
        band(F, CZ - 1.0, 1.0, 1.2, TRIM[0], wrap=1.2)
        clip = gable_clip(F, CZ, RZ - 0.6, F.L / 2)
        wall(F, CZ, RZ - 0.6, [Hole(0.0, 1.4, 62.0, 66.0)], clip=clip)
        window(F, Hole(0.0, 1.4, 62.0, 66.0), GLASSES[5 if north else 1], "none", 1.1)
        for s in (-1, 1):
            A.beam(F.f, (s * (F.L / 2 + 0.9), 0, CZ - 0.2), (0, 0, RZ + 0.7), 1.3, F.t + 1.0, TRIM[0], (0, -1, 0), A.stonework)
        statue(F.f, 0, 0, RZ + 1.1, 5.6, "wings" if north else "sword")
        for s in (-1, 1):
            buttress(F, s * (F.L / 2 - 1.3), [(20.0, 1.5, 2.8), (44.0, 1.1, 2.4), (56.0, 0.7, 2.0)], "spike" if (s > 0) == north else "orb")
    # buttresses on the transept east walls
    for F, north in ((TR_E_N, True), (TR_E_S, False)):
        x = F.lx((26.5 if north else -26.5, F.a.y))
        buttress(F, x, [(18.0, 3.6, 3.0), (36.0, 2.6, 2.6), (48.0, 1.6, 2.2)], "crown" if north else "lantern", gargoyle=True)


def crossing():
    A.use("Stone_Walls")
    top = 96.0
    for i, F in enumerate(CR):
        holes = []
        if i % 2 == 0:
            holes.append(Hole(0.0, 12.0, FL, 46.0, "point", 1.15))
        else:
            holes.append(Hole(0.0, 10.7, FL, 46.0, "point", 1.15))
        holes += [Hole(-5.6, 1.8, 82.0, 89.0), Hole(5.6, 1.8, 82.0, 89.0)]
        wall(F, -0.6, top, holes, course=(2.75, 3.25), block=(7.0, 12.0))
        for j, hl in enumerate(holes):
            if hl.sill < 5:
                ring(F, hl, 1.8, LIME)
            else:
                window(F, hl, GLASSES[(i + j) % 6], ["one", "two", "star", "cross"][(i + j) % 4], 1.3)
        dz = 0.03 * i
        band(F, 80.6 + dz, 1.0, 1.0, TRIM[0], wrap=1.0)
        band(F, top - 1.4 + dz, 1.4, 1.2, TRIM[1], wrap=1.2)
        for k in range(8):
            A.box(A.stonework, F.f, (-F.L / 2 + 2.0 + k * (F.L - 4.0) / 7, -F.t / 2 - 0.9, top - 2.1 + dz), (0.8, 1.4, 0.8), TRIM[0])
    A.box(A.stonework, M, (0, 52.0, top + 0.35), (29.2 - 0.04, 26.6 - 0.04, 0.7), CORE_C)
    kinds = ["star", "crown", "orb", "gablet"]
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        pinnacle(M, sx * 13.3, 52.0 + sy * 12.0, top + 0.7, 1.5, kinds[i])
    # an open octagonal lantern and the slender fleche
    m = M @ frame(0, 52.0, 0, PI / 8)
    z0 = top + 0.7
    for k in range(8):
        a = 2 * PI * k / 8
        A.box(A.stonework, m, (5.6 * math.cos(a), 5.6 * math.sin(a), z0 + 4.0), (1.1, 1.1, 8.0), TRIM[k % 2], 0.0, Matrix.Rotation(a, 3, "Z"))
    A.tube(A.stonework, m, 0, 0, z0, z0 + 0.6, 6.4, 6.4, LIME[0], 8)
    A.tube(A.stonework, m, 0, 0, z0 + 8.0, z0 + 9.0, 6.5, 6.5, TRIM[0], 8)
    bell(M, 0, 52.0, z0 + 2.0, 1.8)
    A.box(A.glow, M, (0, 52.0, z0 + 6.6), (1.2, 1.2, 1.2), GLOWC)
    spire(0.0, 52.0, z0 + 9.0, 6.0, 17.5, [SPIRE[2], SPIRE[4]], 4, SPIRE_RIB, GOLD, (0.4,), "cross")


def choir():
    A.use("Stone_Walls")
    for F, north in ((CH_N, True), (CH_S, False)):
        holes = [Hole(F.lx((F.a.x, 71.5)), 2.6, 14.0, 40.0), Hole(F.lx((F.a.x, 83.5)), 2.6, 14.0, 40.0)]
        wall(F, -0.6, CZ, holes)
        for i, hl in enumerate(holes):
            window(F, hl, GLASSES[(i + (2 if north else 5)) % 6], ["three", "drop", "trefoil", "two"][i + (0 if north else 2)], 1.4)
        plinth(F)
        band(F, CZ - 1.0, 1.0, 1.2, TRIM[0])
        x = F.lx((F.a.x, 77.5))
        buttress(F, x, [(20.0, 4.6, 3.0), (40.0, 3.2, 2.6), (52.0, 2.0, 2.2)], "star" if north else "spike", gargoyle=north)
    for k, F in enumerate(APSE):
        holes = [Hole(0.0, 2.2, 14.0, 40.0)]
        wall(F, -0.6, CZ, holes, block=(5.0, 9.0))
        window(F, holes[0], [GLASSES[0], GLASSES[2], GLASSES[4], GLASSES[1]][k], ["cross", "two", "drop", "star"][k], 1.4)
        plinth(F, wrap=0.6)
        band(F, CZ - 1.0 + 0.03 * k, 1.0, 1.2, TRIM[0], wrap=0.7)
    for k in range(1, 4):
        a = PI * k / 4
        F = Face(APSE_V[k], (APSE_V[k][0] + math.cos(a + PI / 2), APSE_V[k][1] + math.sin(a + PI / 2)), TA)
        F.loc = frame(APSE_V[k][0], APSE_V[k][1], 0, a + PI / 2)
        F.f = M @ F.loc
        buttress(F, 0.0, [(18.0 + k, 2.6, 2.6), (38.0, 1.9, 2.3), (52.0, 1.2, 2.0)], ["orb", "lantern", "crown"][k - 1], gargoyle=(k == 1))


def interior():
    A.body = A.R["Body_Interior"]
    b = A.body
    # vaults: pointed barrels of chords with a transverse rib on every bay line
    def vault(m, ya, yb, half, spring, ribs, colour=TRIM[1]):
        r = 1.15 * half
        am = math.acos((r - half) / r)
        n = 6
        for side in (-1, 1):
            cx = side * (r - half)
            pts = [(cx - side * (r + 0.3) * math.cos(am * i / n), spring + (r + 0.3) * math.sin(am * i / n)) for i in range(n + 1)]
            for i in range(n):
                (x0, z0), (x1, z1) = pts[i], pts[i + 1]
                d = Vector((x1 - x0, 0, z1 - z0))
                L = d.length
                A.box(b, m, ((x0 + x1) / 2, (ya + yb) / 2, (z0 + z1) / 2), (L + 0.25, yb - ya, 0.6 + 0.04 * i), colour, 0.0,
                      Matrix.Rotation(math.atan2(-(z1 - z0), x1 - x0), 3, "Y"))
            for y in ribs:
                rp = [(cx - side * (r - 0.15) * math.cos(am * i / n), spring + (r - 0.15) * math.sin(am * i / n)) for i in range(n + 1)]
                for i in range(n):
                    (x0, z0), (x1, z1) = rp[i], rp[i + 1]
                    L = math.hypot(x1 - x0, z1 - z0)
                    A.box(b, m, ((x0 + x1) / 2, y, (z0 + z1) / 2), (L + 0.2, 1.0, 0.8), TRIM[0], 0.0,
                          Matrix.Rotation(math.atan2(-(z1 - z0), x1 - x0), 3, "Y"))
        A.box(A.props, m, (0, (ya + yb) / 2, spring + math.sqrt(r * r - (r - half) ** 2) - 0.2), (0.6, yb - ya, 0.5), GOLD)

    vault(M, -96.7, 38.7, 12.0, VS, BAY_Y[1:-1])
    vault(M, 65.3, 90.0, 12.0, VS, [77.5])
    for sgn in (1, -1):
        mt = M @ frame(0, 52.0, 0, -PI / 2)
        ya, yb = (14.6, 38.7) if sgn > 0 else (-38.7, -14.6)
        vault(mt, ya, yb, 10.7, VS, [(ya + yb) / 2])
    av = [(12.0 * math.cos(PI * k / 4), 90.0 + 12.0 * math.sin(PI * k / 4), VS) for k in range(5)]
    for k in range(4):
        P0, P1, P2 = Vector((0, 90.0, 63.7)), Vector(av[k]), Vector(av[k + 1])
        n = (P1 - P0).cross(P2 - P0).normalized()
        if n.z > 0:
            n = -n
        A.add(b, M, [P0, P1, P2, P0 - n * 0.5, P1 - n * 0.5, P2 - n * 0.5], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], TRIM[k % 2])
    # the lantern ceiling high in the crossing tower
    A.box(b, M, (0, 52.0, 93.6), (26.6 - 0.1, 24.0 - 0.1, 0.6), NAVY)
    ext(A.props, M @ frame(0, 52.0, 0), star(0, 0, 6.0, 2.4, 8), "z", 93.0, 93.28, GOLD)
    # aisle ceilings of timber over the arcades
    for sgn in (1, -1):
        A.box(b, M, (sgn * 20.45, (Y0 + Y1) / 2, 26.8), (11.7 - 0.06, Y1 - Y0 - 0.06, 0.5), OAK2)
        for k in range(1, BAYS):
            A.box(b, M, (sgn * 20.45, BAY_Y[k], 26.25), (11.6, 0.8, 0.7), OAK)
    # organ loft over the narthex, with a balustrade and pipes
    A.box(b, M, (0, -90.35, 22.6), (24.0 - 0.06, 12.7, 1.2), OAK2)
    A.box(b, M, (0, -84.2, 21.6), (24.0 - 0.06, 0.8, 1.0), OAK)
    for i in range(14):
        A.box(b, M, (-11.6 + i * 23.2 / 13, -84.2, 24.3), (0.35, 0.35, 2.2), OAK)
    A.box(b, M, (0, -84.2, 25.6), (24.0 - 0.06, 0.6, 0.45), OAK)
    for i in range(17):
        x = -8.0 + i
        h = 6.0 + 4.0 * math.cos((x / 8.0) * PI / 2) ** 2 + (i % 2) * 0.6
        A.tube(A.props, M, x, -95.0, 23.2, 23.2 + h, 0.38, 0.38, GOLD if i % 4 else BRONZE, 8)
    A.box(A.props, M, (0, -95.2, 24.4), (18.0, 1.6, 2.4), OAK)
    # the altar: two steps up, choir stalls, the altar, candles and the star
    for k in range(2):
        A.box(b, M, (0, (70.0 + 2.2 * k + 90.0) / 2, FL + 0.375 * (k + 1) - 0.01 - 0.02 * k), (24.0 - 0.06 - 0.5 * k, 90.0 - 70.0 - 2.2 * k, 0.75 * (k + 1) - 0.04 * k), TRIM[k])
    ext(b, M, [(11.9, 89.9)] + [(11.9 * math.cos(PI * k / 4), 90.0 + 11.9 * math.sin(PI * k / 4)) for k in range(1, 4)] + [(-11.9, 89.9)],
        "z", FL - 0.03, FL + 1.5, TRIM[1])
    for sgn in (1, -1):
        A.box(b, M, (sgn * 10.4, 78.0, FL + 2.6), (2.4, 12.0, 2.2), OAK2)
        A.box(b, M, (sgn * 11.4, 78.0, FL + 4.2), (0.6, 12.0, 4.0), OAK)
    alt = FL + 1.5
    A.box(b, M, (0, 92.0, alt + 1.8), (7.0, 3.0, 3.6), TRIM[0])
    A.box(A.props, M, (0, 92.0, alt + 3.65), (7.4, 3.4, 0.3), CLOTH)
    A.box(A.props, M, (0, 90.45, alt + 2.6), (2.4, 0.1, 2.2), NAVY)
    for x in (-2.8, -1.4, 1.4, 2.8):
        A.tube(A.props, M, x, 92.4, alt + 3.8, alt + 5.2 + abs(x) * -0.2 + 0.6, 0.18, 0.18, CLOTH, 6)
        A.box(A.glow, M, (x, 92.4, alt + 5.9 + abs(x) * -0.2), (0.22, 0.22, 0.5), GLOWC)
    A.tube(A.props, M, 0, 98.0, alt, alt + 9.0, 0.9, 0.6, TRIM[0], 8)
    ext(A.props, M @ frame(0, 98.0, 0), star(0, alt + 12.2, 3.2, 1.3, 8), "y", -0.35, 0.35, GOLD)
    ext(A.glow, M @ frame(0, 98.0, 0), circle(0, alt + 12.2, 1.0, 12), "y", -0.45, 0.45, GLOWC)
    statue(M, -5.5, 97.0, alt, 6.0, "wings", TRIM[0], 0.4)
    statue(M, 5.5, 97.0, alt, 6.0, "wings", TRIM[1], -0.4)
    # pulpit by the north-east pier of the nave
    A.tube(b, M, 9.6, 30.0, FL, FL + 4.5, 0.6, 0.6, TRIM[0], 8)
    A.tube(b, M, 9.6, 30.0, FL + 4.5, FL + 8.0, 1.6, 1.8, OAK2, 8)
    A.box(A.props, M, (9.6, 28.6, FL + 7.0), (2.0, 0.2, 1.6), NAVY)
    # pews: two banks either side of a 5-stud aisle, no collision
    for k in range(18):
        y = -74.0 + k * 5.0
        if y > 26.0:
            break
        col = PEW[k % 3]
        for sgn in (1, -1):
            x0, x1 = sgn * 2.6, sgn * 11.0
            cx, wid = (x0 + x1) / 2, abs(x1 - x0)
            A.box(A.props, M, (cx, y, FL + 1.55), (wid, 1.6, 0.3), col)
            A.box(A.props, M, (cx, y + 0.95, FL + 2.6), (wid, 0.3, 2.3), col)
            for xe in (x0, x1):
                A.box(A.props, M, (xe - sgn * 0.2 * (1 if xe == x0 else -1), y + 0.2, FL + 1.5), (0.3, 2.2, 3.0), OAK)
    # a runner up the nave, chandeliers, a font in the narthex, banners on the piers
    A.box(A.props, M, (0, -32.0, FL + 0.06), (3.6, 120.0, 0.12), NAVY)
    A.box(A.props, M, (0, -32.0, FL + 0.08), (2.6, 120.0, 0.12), NAVY)
    for y in (-58.0, -28.0, 2.0, 30.0):
        A.beam(M, (0, y, 61.5), (0, y, 34.0), 0.2, 0.2, IRON, (1, 0, 0), A.props)
        A.tube(A.props, M, 0, y, 33.4, 33.9, 3.6, 3.6, IRON, 12)
        for i in range(8):
            a = 2 * PI * i / 8 + (y / 10.0)
            A.box(A.glow, M, (3.3 * math.cos(a), y + 3.3 * math.sin(a), 34.5), (0.3, 0.3, 0.9), GLOWC)
    A.tube(A.props, M, 0, -89.0, FL, FL + 2.6, 1.0, 0.9, TRIM[0], 8)
    A.tube(A.props, M, 0, -89.0, FL + 2.6, FL + 3.8, 2.2, 2.4, TRIM[1], 8)
    A.tube(A.glow, M, 0, -89.0, FL + 3.4, FL + 3.82, 1.8, 1.9, hexc("6FB8E0"), 8)
    emblems = ["star", "ring", "diamond"]
    for k in range(1, BAYS, 2):
        for sgn in (1, -1):
            F = ARC_N if sgn > 0 else ARC_S
            fm = M @ frame(sgn * 10.3, BAY_Y[k] + BAY / 2, 0, -sgn * PI / 2)
            banner(fm, 0, -0.1, 36.0, 3.0, 9.0, NAVY if (k // 2) % 2 == 0 else RED, emblems[(k + (1 if sgn > 0 else 0)) % 3])


def outside_props():
    # guardian statues on the tower buttresses at the steps, lamp posts and planters on the forecourt platform
    fm = M @ frame(0, 0, 0, 0)
    for s, kind in ((-1, "shield"), (1, "staff")):
        A.box(A.R["Stone_Base"], M, (s * 17.0, -104.6, 1.5), (3.6, 3.6, 3.6), LIMED[1])
        A.box(A.R["Stone_Base"], M, (s * 17.0, -104.6, 3.5), (4.0, 4.0, 0.5), TRIM[0])
        statue(M, s * 17.0, -104.6, 3.75, 7.5, kind)
    for s in (-1, 1):
        x = s * 20.5
        A.box(A.props, M, (x, -106.0, 0.5), (1.4, 1.4, 1.0), IRON)
        A.box(A.props, M, (x, -106.0, 5.0), (0.5, 0.5, 9.0), IRON)
        lantern(M, x, -106.0, 11.0, 1.0)
        for y in (-104.0, -94.0):
            px = s * 37.5
            A.box(A.props, M, (px, y, 1.1), (3.6, 3.6, 2.2), LIMED[0])
            for j in range(5):
                A.props.blob(M @ Vector((px + rng.uniform(-1, 1), y + rng.uniform(-1, 1), 2.8 + rng.uniform(0, 0.8))), rng.uniform(0.7, 1.1), rng.choice(LEAF), 0.85)
            A.props.blob(M @ Vector((px + 0.4, y - 0.5, 3.7)), 0.4, rng.choice(FLOWER))
    # ivy climbing the north tower's back corner and the south choir buttress
    for (x, y), spread, tall in (((-33.0, -80.5), 2.0, 26.0), ((-19.6, 74.5), 1.8, 18.0)):
        for _ in range(40):
            A.props.blob(M @ Vector((x + rng.uniform(-spread, spread) * 0.4, y + rng.uniform(-spread, spread), rng.uniform(0.5, tall))), rng.uniform(0.5, 0.9), rng.choice(LEAF), 0.8)


def defight(passes=32, gap=0.07):
    """Same-facing faces sharing a plane flicker in Roblox. Wherever two pieces still do, the face of the smaller piece
    (one closed island of a mesh) is pushed a hair further out along its normal by stretching that island on that side
    only, so nothing ever slides back into another plane."""
    from mathutils.geometry import tessellate_polygon, intersect_tri_tri_2d
    groups = [g for _, g in A.groups()]
    for step in range(passes):
        faces, owner, size, verts_of = [], {}, {}, {}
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
                isl = (gi, root(v.index))
                owner[(gi, v.index)] = isl
                verts_of.setdefault(isl, []).append(v)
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
        push = {}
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
                flat.append([k, isl, n.dot(f.verts[0].co), pts, lo, hi, f.normal.copy(), None])
            flat.sort(key=lambda r: r[4].x)
            for i in range(len(flat)):
                A_ = flat[i]
                for j in range(i + 1, len(flat)):
                    B_ = flat[j]
                    if B_[4].x >= A_[5].x - 0.01:
                        break
                    if A_[1] == B_[1] or abs(A_[2] - B_[2]) > 0.035 or A_[6].dot(B_[6]) < 0.999:
                        continue
                    if A_[4].y >= B_[5].y - 0.01 or B_[4].y >= A_[5].y - 0.01:
                        continue
                    for R in (A_, B_):
                        if R[7] is None:
                            R[7] = [[R[3][q] for q in t] for t in tessellate_polygon([[p.to_3d() for p in R[3]]])]
                    if not any(intersect_tri_tri_2d(*ta, *tb) for ta in A_[7] for tb in B_[7]):
                        continue
                    small, big = (A_, B_) if size[A_[1]] <= size[B_[1]] else (B_, A_)
                    shift = big[2] - small[2] + gap
                    nk = (round(small[6].x, 3), round(small[6].y, 3), round(small[6].z, 3))
                    d = push.setdefault(small[1], {})
                    if d.get(nk, (None, 0.0))[1] < shift:
                        d[nk] = (small[6], shift, small[2])
        if not push:
            print("defight clean after", step, "passes")
            return
        for isl, dirs in push.items():
            vs = verts_of[isl]
            for nrm, shift, plane in dirs.values():
                for v in vs:
                    if v.co.dot(nrm) > plane - 0.04:
                        v.co += nrm * shift
        print("defight pass", step, "stretched", len(push))


base_and_floor()
facade()
tower("N")
tower("S")
nave()
aisle_roofs()
transept()
crossing()
choir()
nave_roof()
interior()
outside_props()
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
print(f"CATHEDRAL {_count} meshes, {_total} triangles")
