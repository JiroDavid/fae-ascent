"""Central Plaza of Aster: the Star Fountain (#4), the four arcs of the Plaza Colonnade (#10) and the plaza floor.
Every asset shares one pivot: the plaza disc centre, z=0 on the top of the raised inner disc (isle.py DISC_IN, radius 152).
The outer ring of the disc (isle.py DISC) lies 7 lower and carries the colonnade. +X is east (Main Street), -X west (Castle Stair).
Collision groups: Stone and Body. Decoration only: Props, Roof, Glow, Water."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())

exec(open(ART + r"\city_palette.py").read(), globals())


def fit(family, n):
    """n tints cycled from one CITY_* family: list lengths stay as before so rng.choice draws (and geometry) do not change."""
    return tints(*(family[i % len(family)] for i in range(n)))


IVORY = fit(CITY_STONE[2:3] + CITY_TRIM + CITY_STONE[:2], 5)
IVORY_D = fit(CITY_STONE_DARK, 3)
PAVE = fit(CITY_PAVE, 6)
WARM = fit(CITY_STONE_DARK, 4)          # darker paving bands
SLATE = fit(CITY_GREEN_ROOF, 4)         # grey-green accent bands and the star slab
TEAL = fit(CITY_TEAL, 5)
TERRA2 = fit(CITY_TERRA, 5)
AZURE = hexc(CITY_NAVY)
CRIMSON = hexc(CITY_WINE)
ROYAL = hexc(CITY_NAVY)
TEALCLOTH = hexc(CITY_TEAL_DARK[0])
OAK, OAK2, IRON = hexc(CITY_TIMBER_DARK[0]), hexc(CITY_TIMBER[1]), hexc(CITY_IRON)
BRONZE = hexc("8C6A3C")
SOIL = hexc("5E4632")
WATER = hexc("6CC3E0")
STAR = hexc("FFE6A0")
BLOSSOM = tints("F4B6C8", "F8CEDA", "EFA2B8", "FBE3EA")

Z0 = -6.2
R_IN, R_OUT = 161.0, 174.0
MID = (R_IN + R_OUT) / 2
SPRING = Z0 + 9.0
TOP = 12.4
GAPS = {"east": (0.0, 17.0), "north": (90.0, 10.0), "west": (180.0, 17.0), "south": (270.0, 10.0)}
ARCS = [("ArcadeNE", 8.5, 85.0, 0, "spire", "pyramid"), ("ArcadeNW", 95.0, 171.5, 1, "pyramid", "dome"),
        ("ArcadeSW", 188.5, 265.0, 2, "dome", "clock"), ("ArcadeSE", 275.0, 351.5, 3, "clock", "spire")]


class Roll:
    """A group that starts a fresh mesh (Name2, Name3...) before it would pass the triangle limit, so publish never has to cut
    a piece in half (parts.split bands by z // 1400 and would slice every block that crosses z=0)."""

    def __init__(self, base, limit=15500):
        self.base, self.limit, self.parts, self.count = base, limit, [Group(base)], 0

    def cur(self, tris):
        if self.count + tris > self.limit and self.count:
            self.parts.append(Group(self.base + str(len(self.parts) + 1)))
            self.count = 0
        self.count += tris
        return self.parts[-1]

    def add(self, verts, faces, color, bevel=0.0):
        self.cur(sum(len(f) - 2 for f in faces) * (4 if bevel else 1)).add(verts, faces, color, bevel)

    def box(self, centre, size, color, rot=None, bevel=0.0):
        self.cur(44 if bevel and min(size) >= 0.6 else 12).box(centre, size, color, rot, bevel)

    def beam(self, a, b, width, depth, color, out=(0, -1, 0), bevel=0.08):
        self.cur(44).beam(a, b, width, depth, color, out, bevel)

    def blob(self, centre, radius, color, squash=1.0):
        self.cur(80).blob(centre, radius, color, squash)


class Plaza(City):
    def __init__(self, name, size=1024):
        super().__init__(name, size)
        for part in ("Body", "Stone", "Props", "Roof", "Glow", "Water"):
            self.__dict__[{"Stone": "stonework"}.get(part, part.lower())] = Roll(name + "_" + part)

    def groups(self):
        return tuple((part, g) for part, r in (("Body", self.body), ("Stone", self.stonework), ("Props", self.props), ("Roof", self.roof),
                                               ("Glow", self.glow), ("Water", self.water)) for g in r.parts)


def revolve(g, prof, colour, n=24, a0=None, a1=None, cx=0.0, cy=0.0, phase=0.0, z=0.0):
    """Profile (r, z) swept round a vertical axis: full when a0 is None (r=0 points become poles), else from a0 to a1 with end caps."""
    full = a0 is None
    angles = [phase + 2 * PI * j / n for j in range(n)] if full else [a0 + (a1 - a0) * j / n for j in range(n + 1)]
    verts, idx, poles = [], [], {}
    for t in angles:
        row = []
        for i, (r, pz) in enumerate(prof):
            if full and r <= 1e-6:
                if i not in poles:
                    poles[i] = len(verts)
                    verts.append((cx, cy, pz + z))
                row.append(poles[i])
            else:
                row.append(len(verts))
                verts.append((cx + r * math.cos(t), cy + r * math.sin(t), pz + z))
        idx.append(row)
    k, m = len(prof), len(angles)
    faces = []
    for j in range(m if full else m - 1):
        p, q = idx[j], idx[(j + 1) % m]
        for i in range(k):
            i2 = (i + 1) % k
            f = []
            for v in (p[i], p[i2], q[i2], q[i]):
                if v not in f:
                    f.append(v)
            if len(f) >= 3:
                faces.append(tuple(f))
    if not full:
        faces += [tuple(idx[0]), tuple(reversed(idx[-1]))]
    g.add(verts, faces, colour)


def sector(g, r0, r1, a0, a1, z0, z1, colour, segs=1):
    revolve(g, [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], colour, segs, a0, a1)


def prism(a, g, m, outline, y0, y1, colour):
    """An (x, z) outline in frame m pushed from y0 to y1."""
    n = len(outline)
    verts = [(x, y0, z) for x, z in outline] + [(x, y1, z) for x, z in outline]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    a.add(g, m, verts, faces, colour)


def slab(a, g, m, outline, z0, z1, colour):
    """An (x, y) outline in frame m from z0 to z1."""
    n = len(outline)
    verts = [(x, y, z0) for x, y in outline] + [(x, y, z1) for x, y in outline]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    a.add(g, m, verts, faces, colour)


def ring_slab(a, g, m, outer, inner, z0, z1, colour):
    n = len(outer)
    verts = [(x, y, z0) for x, y in outer] + [(x, y, z1) for x, y in outer] + [(x, y, z0) for x, y in inner] + [(x, y, z1) for x, y in inner]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (n + i, n + j, 3 * n + j, 3 * n + i), (i, 2 * n + i, 2 * n + j, j)]
    a.add(g, m, verts, faces, colour)


def rect(hx, hy):
    return [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]


def offset(pts, d):
    """Mitred outward offset of a counter-clockwise polygon."""
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((e1.y, -e1.x)), Vector((e2.y, -e2.x))
        b = (n1 + n2).normalized()
        out.append(tuple(p1 + b * (d / b.dot(n1))))
    return out


def star_outline(n, tips, notch, phase=0.0):
    pts = []
    for i in range(2 * n):
        t = phase + PI * i / n
        r = tips[(i // 2) % len(tips)] if i % 2 == 0 else notch
        pts.append((r * math.cos(t), r * math.sin(t)))
    return pts


def arch_outline(x0, x1, zb, zs, ztop, cx, ri, re, segs=16):
    """A wall from x0 to x1 and zb to ztop with an arched opening: jambs at ri down to zb, the arch ring cut to re."""
    pts = [(x0, zb), (cx - ri, zb), (cx - ri, zs)]
    if re > ri + 1e-3:
        pts.append((cx - re, zs))
    pts += [(cx + re * math.cos(PI - PI * i / segs), zs + re * math.sin(PI - PI * i / segs)) for i in range(1, segs)]
    if re > ri + 1e-3:
        pts.append((cx + re, zs))
    pts += [(cx + ri, zs), (cx + ri, zb), (x1, zb), (x1, ztop), (x0, ztop)]
    return pts


def voussoirs(a, g, m, cx, zs, r0, r1, y0, y1, n, cols, key=0.5, gap=0.07):
    for i in range(n):
        t0, t1 = PI * i / n, PI * (i + 1) / n
        ta = t0 + (gap / r0 if i else 0.012)
        tb = t1 - (gap / r0 if i < n - 1 else 0.012)
        rr = r1 + (key if i == n // 2 else 0.0)
        out = 0.3 if i == n // 2 else 0.12 * (i % 2)
        pts = [(cx + r0 * math.cos(ta), zs + r0 * math.sin(ta)), (cx + rr * math.cos(ta), zs + rr * math.sin(ta)),
               (cx + rr * math.cos(tb), zs + rr * math.sin(tb)), (cx + r0 * math.cos(tb), zs + r0 * math.sin(tb))]
        prism(a, g, m, pts, y0 - out, y1 + out, cols[i % len(cols)])


def star_solid(a, g, m, tips, notch, thick, colour, n=8):
    """A faceted star in the frame's XZ plane, pointed front and back."""
    pts = [(x, 0.0, z) for x, z in star_outline(n, tips, notch, PI / 2)]
    k = len(pts)
    verts = pts + [(0, -thick, 0), (0, thick, 0)]
    faces = [(i, (i + 1) % k, k) for i in range(k)] + [((i + 1) % k, i, k + 1) for i in range(k)]
    a.add(g, m, verts, faces, colour)


def torus(a, g, m, R, r, colour, n=32, k=6):
    verts = []
    for i in range(n):
        t = 2 * PI * i / n
        for j in range(k):
            s = 2 * PI * j / k
            rr = R + r * math.cos(s)
            verts.append((rr * math.cos(t), r * math.sin(s), rr * math.sin(t)))
    faces = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)]
    a.add(g, m, verts, faces, colour)


def sweep(g, pts, wide, thick, colour, sides=8):
    """A flattened tube along a path of points, capped at both ends (a stream of water)."""
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        side = d.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        up = side.cross(d).normalized()
        rings.append([p + side * math.cos(2 * PI * s / sides) * wide / 2 + up * math.sin(2 * PI * s / sides) * thick / 2 for s in range(sides)])
    verts = [v for r in rings for v in r]
    faces = [(i * sides + s, i * sides + (s + 1) % sides, (i + 1) * sides + (s + 1) % sides, (i + 1) * sides + s) for i in range(len(rings) - 1) for s in range(sides)]
    faces += [tuple(range(sides - 1, -1, -1)), tuple(range((len(rings) - 1) * sides, len(rings) * sides))]
    g.add(verts, faces, colour)


def colframe(R, t):
    return frame(R * math.cos(t), R * math.sin(t), 0, t - PI / 2)


def cloth(a, m, x, y, z, w, h, colour, tail=True):
    """A flat banner for an emblem decal, hanging from an iron rod at z; its face looks along -Y of m."""
    a.box(a.props, m, (x, y + 0.35, z + 0.2), (w + 1.0, 0.3, 0.3), IRON)
    for s in (-1, 1):
        a.box(a.props, m, (x + s * (w / 2 + 0.6), y + 0.35, z + 0.2), (0.55, 0.55, 0.55), GOLD)
    low = z - h
    pts = [(x - w / 2, z), (x + w / 2, z), (x + w / 2, low)] + ([(x, low + w * 0.35)] if tail else []) + [(x - w / 2, low)]
    prism(a, a.props, m, pts, y - 0.1, y + 0.1, colour)
    prism(a, a.props, m, [(x - w / 2 - 0.05, z), (x + w / 2 + 0.05, z), (x + w / 2 + 0.05, z - 0.7), (x - w / 2 - 0.05, z - 0.7)], y - 0.16, y + 0.16, GOLD)


def lantern(a, m, x, y, z, style=0):
    """A lamp head centred at (x, y, z): glass in Glow, iron and brass in Props."""
    if style == 0:
        a.box(a.glow, m, (x, y, z), (1.1, 1.1, 1.6), GLOW)
        for sx in (-1, 1):
            for sy in (-1, 1):
                a.box(a.props, m, (x + sx * 0.6, y + sy * 0.6, z), (0.18, 0.18, 1.8), IRON)
        a.box(a.props, m, (x, y, z - 0.95), (1.5, 1.5, 0.3), IRON)
        a.add(a.props, m, [(x - 0.85, y - 0.85, z + 0.8), (x + 0.85, y - 0.85, z + 0.8), (x + 0.85, y + 0.85, z + 0.8), (x - 0.85, y + 0.85, z + 0.8), (x, y, z + 1.9)],
              [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], IRON)
        a.box(a.props, m, (x, y, z + 2.1), (0.4, 0.4, 0.4), GOLD)
    elif style == 1:
        g = m @ Matrix.Translation((x, y, z))
        pts = [(g @ Vector((math.cos(2 * PI * i / 6) * r, math.sin(2 * PI * i / 6) * r, h))) for h, r in ((-0.9, 0.35), (-0.5, 0.75), (0.6, 0.75), (0.9, 0.45)) for i in range(6)]
        verts = [tuple(p) for p in pts]
        faces = [(k * 6 + i, k * 6 + (i + 1) % 6, (k + 1) * 6 + (i + 1) % 6, (k + 1) * 6 + i) for k in range(3) for i in range(6)] + [tuple(range(5, -1, -1)), tuple(range(18, 24))]
        a.glow.add(verts, faces, GLOW)
        a.box(a.props, m, (x, y, z + 1.0), (1.2, 1.2, 0.22), BRONZE)
        a.box(a.props, m, (x, y, z + 1.3), (0.6, 0.6, 0.45), BRONZE)
        a.box(a.props, m, (x, y, z - 1.05), (0.9, 0.9, 0.3), BRONZE)
    else:
        a.box(a.glow, m, (x, y, z), (0.9, 0.9, 1.3), GLOW)
        a.box(a.props, m, (x, y, z + 0.8), (1.4, 1.4, 0.3), BRONZE)
        a.box(a.props, m, (x, y, z - 0.75), (1.2, 1.2, 0.25), BRONZE)
        a.box(a.props, m, (x, y, z + 1.2), (0.35, 0.35, 0.5), GOLD)


def lamp_post(a, x, y, height=9.5, style=0, arm=False, banner=None, z0=0.0):
    m = frame(x, y, z0, math.atan2(y, x) + PI / 2)
    revolve(a.props, [(0, -0.1), (0.85, -0.1), (0.85, 0.7), (0.55, 1.0), (0.4, 1.6), (0, 1.6)], IRON, 8, cx=x, cy=y, z=z0)
    a.box(a.props, m, (0, 0, height / 2 + 0.8), (0.34, 0.34, height - 0.4), IRON)
    a.box(a.props, m, (0, 0, height * 0.55), (0.6, 0.6, 0.4), GOLD)
    if arm:
        for s in (-1, 1):
            a.beam(m, (0, 0, height - 0.2), (s * 2.0, 0, height + 0.6), 0.25, 0.25, IRON, (0, -1, 0), a.props)
            lantern(a, m, s * 2.0, 0, height - 0.6, style)
    else:
        lantern(a, m, 0, 0, height + 1.4, style)
    if banner:
        a.box(a.props, m, (0.9, 0, height - 1.4), (1.8, 0.2, 0.2), IRON)
        prism(a, a.props, m, [(0.3, height - 1.5), (1.7, height - 1.5), (1.7, height - 5.2), (1.0, height - 4.6), (0.3, height - 5.2)], -0.08, 0.08, banner)


# -- the fountain -----------------------------------------------------------------------------------------------------------------
def fountain():
    a = Plaza("StarFountain")
    S, B = a.stonework, a.body
    revolve(S, [(0, -0.7), (30.0, -0.7), (30.0, 0.55), (29.7, 0.8), (0, 0.8)], IVORY_D[0], 8, phase=PI / 8)
    revolve(S, [(0, 0.5), (28.2, 0.5), (28.2, 1.3), (27.9, 1.5), (0, 1.5)], IVORY[3], 8, phase=PI / 8)
    tips, notch = (23.6, 22.4), 18.6
    star = star_outline(8, tips, notch)
    wall_out, wall_in = star, offset(star, -1.4)
    ring_slab(a, S, HERE, offset(star, 0.4), offset(star, -0.5), 1.25, 1.9, IVORY_D[1])
    ring_slab(a, S, HERE, wall_out, wall_in, 1.3, 3.0, IVORY[0])
    ring_slab(a, S, HERE, offset(star, 0.5), offset(star, -1.75), 2.85, 3.45, IVORY[2])
    ring_slab(a, S, HERE, offset(star, 0.2), offset(star, -1.45), 3.4, 3.62, IVORY[4])
    slab(a, S, HERE, offset(star, -1.0), 1.2, 1.95, SLATE[1])
    slab(a, a.water, HERE, offset(star, -1.1), 1.85, 2.7, WATER)
    for i in range(16):
        p0, p1 = Vector(star[i]), Vector(star[(i + 1) % 16])
        mid, along = (p0 + p1) / 2, p1 - p0
        yaw = math.atan2(along.y, along.x)
        m = frame(mid.x, mid.y, 0, yaw)
        a.box(a.props, m, (0, -0.12, 2.35), (along.length * 0.62, 0.4, 0.75), IVORY[1])
        a.box(a.props, m, (0, -0.28, 2.35), (0.6, 0.3, 0.6), GOLD, tilt=Matrix.Rotation(PI / 4, 3, "Y"))
    for i in range(8):
        t = PI * i / 4
        m = frame(math.cos(t) * (tips[i % 2] + 0.3), math.sin(t) * (tips[i % 2] + 0.3), 0, t + PI / 2)
        px, py = math.cos(t) * (tips[i % 2] - 0.6), math.sin(t) * (tips[i % 2] - 0.6)
        revolve(a.props, [(0, 3.5), (0.7, 3.5), (0.7, 3.9), (0.45, 4.2), (0.55, 4.9), (0, 5.0)], IVORY[2], 8, cx=px, cy=py, phase=PI / 8)
        revolve(a.props, [(0, 4.85), (0.3, 4.9), (0.42, 5.3), (0.3, 5.7), (0, 5.8)], GOLD, 8, cx=px, cy=py)
    # central plinth with eight fish spouts
    revolve(S, [(0, 1.5), (5.6, 1.5), (5.6, 4.4), (6.1, 4.7), (6.1, 5.3), (0, 5.3)], IVORY[1], 8, phase=PI / 8)
    for i in range(8):
        t = PI * i / 4 + PI / 8
        c, s = math.cos(t), math.sin(t)
        m = frame(c * 5.5, s * 5.5, 0, t + PI / 2)
        a.box(a.props, m, (0, -0.4, 3.5), (1.3, 1.0, 1.1), GOLD, 0.15)
        a.box(a.props, m, (0, -1.0, 3.35), (0.7, 0.6, 0.6), GOLD)
        pts = [(c * (6.1 + 4.4 * u), s * (6.1 + 4.4 * u), 3.35 + 2.2 * u - 3.4 * u * u) for u in (k / 7 for k in range(8))]
        pts[-1] = (pts[-1][0], pts[-1][1], 1.9)
        sweep(a.water, pts, 0.55, 0.45, WATER, 6)
    revolve(S, [(0, 5.2), (3.4, 5.2), (3.4, 5.8), (2.6, 6.3), (2.1, 7.4), (2.35, 8.4), (3.0, 9.4), (2.8, 10.2), (2.2, 10.6), (0, 10.6)], IVORY[0], 16)
    # middle bowl, gadrooned underneath, spilling eight sheets into the basin
    revolve(S, [(0, 10.4), (3.5, 10.4), (7.0, 11.0), (10.2, 11.9), (12.2, 12.9), (12.6, 13.4), (12.6, 14.0), (12.0, 14.25), (11.6, 13.95), (8.0, 13.1), (3.0, 12.8), (0, 12.8)], IVORY[2], 32)
    for i in range(16):
        t = 2 * PI * (i + 0.5) / 16
        c, s = math.cos(t), math.sin(t)
        a.beam(HERE, (c * 3.6, s * 3.6, 10.45), (c * 11.6, s * 11.6, 12.45), 0.9, 0.5, IVORY[3], (c, s, -1.5), a.props)
    revolve(a.water, [(0, 12.6), (11.85, 12.6), (11.85, 13.72), (0, 13.72)], WATER, 32)
    for i in range(8):
        t = PI * i / 4 + PI / 8
        c, s = math.cos(t), math.sin(t)
        m = frame(c * 12.6, s * 12.6, 0, t + PI / 2)
        a.box(a.props, m, (0, -0.3, 13.75), (1.6, 0.9, 0.9), GOLD, 0.15)
        pts = [(c * (12.9 + 3.2 * u), s * (12.9 + 3.2 * u), 13.75 + 0.3 * u - 11.8 * u * u) for u in (k / 10 for k in range(11))]
        pts[-1] = (pts[-1][0], pts[-1][1], 2.2)
        sweep(a.water, pts, 1.1, 0.3, WATER, 8)
    revolve(S, [(0, 12.7), (2.3, 12.7), (2.3, 13.4), (1.6, 14.2), (1.25, 16.5), (1.5, 17.6), (1.9, 18.2), (0, 18.2)], IVORY[1], 12)
    revolve(S, [(0, 18.0), (1.8, 18.0), (4.0, 18.7), (5.8, 19.8), (6.3, 20.6), (6.3, 21.0), (5.8, 21.2), (5.4, 20.9), (3.0, 20.0), (0, 19.9)], IVORY[2], 24)
    revolve(a.water, [(0, 19.8), (5.55, 19.8), (5.55, 20.75), (0, 20.75)], WATER, 24)
    for i in range(12):
        t = 2 * PI * i / 12
        c, s = math.cos(t), math.sin(t)
        pts = [(c * (6.2 + 4.2 * u), s * (6.2 + 4.2 * u), 20.85 + 0.5 * u - 7.6 * u * u) for u in (k / 8 for k in range(9))]
        pts[-1] = (pts[-1][0], pts[-1][1], 13.3)
        sweep(a.water, pts, 0.5, 0.35, WATER, 6)
    for i in range(24):
        t = 2 * PI * (i + 0.5) / 24
        m = frame(math.cos(t) * 5.0, math.sin(t) * 5.0, 0, t + PI / 2)
        a.box(a.props, m, (0, 0.1, 19.25), (1.2, 0.2, 1.0), IVORY[3], tilt=Matrix.Rotation(0.55, 3, "X"))
    # spire, gilded cup, armillary rings and the star
    revolve(S, [(0, 20.4), (1.6, 20.4), (1.6, 21.3), (1.0, 21.9), (0.8, 26.0), (1.25, 26.5), (1.25, 27.0), (0.7, 27.4), (0.55, 30.6), (0, 30.6)], IVORY[0], 12)
    revolve(a.props, [(0, 30.2), (0.7, 30.2), (1.5, 31.0), (2.1, 32.0), (2.2, 32.4), (1.9, 32.4), (1.2, 31.6), (0, 31.4)], GOLD, 12)
    for k, yaw in enumerate((PI / 4, -PI / 4)):
        torus(a, a.props, frame(0, 0, 37.0, yaw), 6.6, 0.22, GOLD, 40, 6)
    star_solid(a, a.glow, frame(0, 0, 37.0), (6.4, 4.2), 1.8, 1.3, STAR)
    star_solid(a, a.glow, frame(0, 0, 37.0, PI / 2), (6.4, 4.2), 1.8, 1.3, STAR)
    torus(a, a.props, frame(0, 0, 37.0), 1.6, 0.3, GOLD, 16, 6)
    torus(a, a.props, frame(0, 0, 37.0, PI / 2), 1.6, 0.3, GOLD, 16, 6)
    # four lamp posts on the dais corners
    for i in range(4):
        t = PI / 8 + PI * i / 2
        lamp_post(a, math.cos(t) * 25.8, math.sin(t) * 25.8, 7.5, 2, False, None)
    return a


# -- the floor: paving, steps, stylobate, benches, planters, lamps ----------------------------------------------------------------
STEP_EDGES = [147.3, 149.35, 150.85, 152.35, 153.85, 155.35, 156.85]


def ring_of_blocks(g, r0, r1, z0, z1, length, cols, stagger=None, gap=0.06, pick=None):
    rm = (r0 + r1) / 2
    n = max(8, round(2 * PI * rm / length))
    off = rng.random() if stagger is None else stagger
    for i in range(n):
        t0, t1 = 2 * PI * (i + off) / n, 2 * PI * (i + 1 + off) / n
        ga = gap / rm
        colour = pick(i, (t0 + t1) / 2) if pick else rng.choice(cols)
        sector(g, r0 + gap, r1 - gap, t0 + ga, t1 - ga, z0, z1, colour)


def floor():
    a = Plaza("PlazaFloor")
    S = a.stonework
    zones = [(27.5, 31.5, 4.2, WARM, 1), (31.5, 62.0, 5.2, PAVE, 0), (62.0, 65.5, 3.2, None, 1), (65.5, 100.0, 5.8, PAVE, 0),
             (100.0, 103.5, 3.4, SLATE, 1), (103.5, 140.0, 6.4, PAVE, 0), (140.0, 147.4, 7.0, IVORY, 2)]
    for r0, r1, length, cols, kind in zones:
        courses = 1 if kind == 1 else 2 if kind == 2 else max(1, round((r1 - r0) / 4.0))
        for ci in range(courses):
            ra, rb = r0 + (r1 - r0) * ci / courses, r0 + (r1 - r0) * (ci + 1) / courses
            pick = (lambda i, t: WARM[i % 2] if i % 2 else IVORY[1]) if cols is None else None
            ring_of_blocks(S, ra, rb, -1.3, 0.3, length, cols or WARM, pick=pick)
    # the compass star inlay round the fountain, long points to the four streets
    for i in range(8):
        t = PI * i / 4
        tip = 60.0 if i % 2 == 0 else 49.0
        inner = (31.9 * math.cos(t), 31.9 * math.sin(t))
        apex = (tip * math.cos(t), tip * math.sin(t))
        for s, col in ((-1, SLATE[0]), (1, IVORY[2])):
            side = (37.5 * math.cos(t + s * 0.17), 37.5 * math.sin(t + s * 0.17))
            tri = [Vector(p) for p in (inner, apex, side)]
            c = sum(tri, Vector((0, 0))) / 3
            shrunk = [tuple(c + (p - c) * 0.985) for p in tri]
            slab(a, S, HERE, shrunk, -0.2, 0.42, col)
    # compass spokes toward the streets, thinner warm ones toward the arcs
    for i in range(8):
        t = PI * i / 4
        m = frame(0, 0, 0, t)
        r, end, wide = (66.0, 139.4, 4.4) if i % 2 == 0 else (66.0, 99.6, 2.4)
        k = 0
        while r < end - 0.5:
            ln = min(5.8, end - r)
            col = (SLATE[k % 2] if k % 3 else IVORY[2]) if i % 2 == 0 else WARM[k % 3]
            a.box(S, m, (r + ln / 2, 0, 0.11), (ln - 0.14, wide, 0.62), col)
            r += ln
            k += 1
    # steps down to the colonnade ring, and the stylobate it stands on
    for i in range(6):
        top = 0.3 - 0.93 * (i + 1)
        ring_of_blocks(S, STEP_EDGES[i] - 0.16, STEP_EDGES[i + 1] + 0.06, -8.5 - 0.1 * i, top, 4.8, IVORY_D + [IVORY[3]])
    for ci, (r0, r1) in enumerate(((156.85, 162.2), (162.2, 167.4), (167.4, 172.6), (172.6, 177.6))):
        ring_of_blocks(S, r0 - (0.16 if ci == 0 else 0), r1, -9.3 - 0.07 * ci, Z0, 6.2, PAVE[:4])
    # curved stone benches facing the fountain
    for i in range(8):
        t = PI * i / 4 + PI / 8
        sector(S, 82.6, 84.6, t - 0.042, t + 0.042, -0.2, 1.75, IVORY[3], 3)
        sector(S, 84.25, 85.1, t - 0.039, t + 0.039, 1.6, 3.1, IVORY[1], 3)
        for s in (-1, 1):
            sector(S, 82.8, 84.4, t + s * 0.034 - 0.0045, t + s * 0.034 + 0.0045, 1.6, 2.45, IVORY[0], 1)
            m = frame(math.cos(t + s * 0.034) * 84.7, math.sin(t + s * 0.034) * 84.7, 0, t + PI / 2)
            a.box(a.props, m, (0, 0, 3.25), (0.55, 0.55, 0.55), GOLD if i % 2 else IVORY[2], 0.15)
        sector(S, 85.0, 85.8, t - 0.075, t + 0.075, -0.25, 2.0, IVORY[2], 6)
        sector(S, 90.2, 91.0, t - 0.075, t + 0.075, -0.25, 2.0, IVORY[2], 6)
        for s in (-1, 1):
            sector(S, 85.6, 90.4, t + s * 0.0705 - 0.0045, t + s * 0.0705 + 0.0045, -0.25, 1.95, IVORY[4], 1)
        sector(a.body, 85.7, 90.3, t - 0.0665, t + 0.0665, -0.15, 1.4, SOIL, 6)
        for k in range(14):
            u = t + (k / 13 - 0.5) * 0.12
            for rr, z, big in ((86.9, 1.9, 0.9), (89.1, 2.2, 1.15)):
                a.props.blob((math.cos(u) * rr, math.sin(u) * rr, z), big * rng.uniform(0.85, 1.1), rng.choice(LEAF), 0.8)
            a.props.blob((math.cos(u) * 87.9, math.sin(u) * 87.9, 2.7), 0.5, FLOWER[(i + k) % 4] if k % 2 else rng.choice(FLOWER))
    # raised blossom beds toward the four arcs
    for i in range(4):
        t = PI / 4 + PI * i / 2
        cx, cy = math.cos(t) * 120.0, math.sin(t) * 120.0
        revolve(S, [(6.9, -0.25), (8.1, -0.25), (8.1, 1.45), (8.45, 1.7), (8.45, 2.05), (6.65, 2.05), (6.65, 1.7), (6.9, 1.45)], IVORY[2], 24, cx=cx, cy=cy)
        revolve(a.body, [(0, -0.15), (6.95, -0.15), (6.95, 1.35), (0, 1.35)], SOIL, 24, cx=cx, cy=cy)
        for k in range(18):
            u = 2 * PI * k / 18 + rng.uniform(-0.1, 0.1)
            rr = rng.uniform(5.2, 6.1)
            a.props.blob((cx + math.cos(u) * rr, cy + math.sin(u) * rr, 1.9), rng.uniform(0.9, 1.3), rng.choice(LEAF), 0.75)
            if k % 2 == 0:
                a.props.blob((cx + math.cos(u) * rr * 0.96, cy + math.sin(u) * rr * 0.96, 2.8), 0.45, rng.choice(FLOWER))
        revolve(a.body, [(0, 1.0), (1.0, 1.0), (0.75, 4.0), (0.55, 8.5), (0, 8.5)], OAK, 8, cx=cx, cy=cy)
        for k in range(4):
            u = t + PI / 2 * k + 0.4
            a.beam(HERE, (cx, cy, 6.5), (cx + math.cos(u) * 3.2, cy + math.sin(u) * 3.2, 10.0), 0.5, 0.5, OAK2, (0, 0, 1), a.props)
        for k in range(16):
            u = 2 * PI * k / 16
            rr = 3.6 if k % 2 else 2.0
            a.props.blob((cx + math.cos(u) * rr, cy + math.sin(u) * rr, 10.6 + rng.uniform(-0.8, 1.6)), rng.uniform(1.8, 2.5), rng.choice(BLOSSOM), 0.8)
        a.props.blob((cx, cy, 12.6), 2.6, BLOSSOM[1], 0.8)
    # green shade trees in square stone planters between the beds
    for i in range(8):
        t = PI / 8 + PI * i / 4
        m = frame(math.cos(t) * 127.0, math.sin(t) * 127.0, 0, t)
        cx, cy = m.translation.x, m.translation.y
        ring_slab(a, S, m, rect(5.4, 5.4), rect(4.4, 4.4), -0.25, 1.9, IVORY[1])
        ring_slab(a, S, m, rect(5.75, 5.75), rect(4.2, 4.2), 1.85, 2.25, IVORY[3])
        slab(a, a.body, m, rect(4.5, 4.5), -0.15, 1.3, SOIL)
        for k in range(10):
            u = 2 * PI * k / 10
            a.props.blob((cx + math.cos(u) * 3.3, cy + math.sin(u) * 3.3, 1.7), rng.uniform(0.7, 1.0), rng.choice(LEAF), 0.7)
        tall = rng.uniform(9.0, 11.0)
        revolve(a.body, [(0, 1.0), (0.85, 1.0), (0.6, 4.0), (0.45, tall), (0, tall)], OAK2, 8, cx=cx, cy=cy)
        for k in range(3):
            u = t + 2 * PI * k / 3 + 0.3
            a.beam(HERE, (cx, cy, tall - 3.0), (cx + math.cos(u) * 2.4, cy + math.sin(u) * 2.4, tall + 0.6), 0.45, 0.45, OAK2, (0, 0, 1), a.props)
        for k in range(13):
            u = 2 * PI * k / 13
            rr = 0.0 if k == 12 else (3.0 if k % 2 else 1.8)
            a.props.blob((cx + math.cos(u) * rr, cy + math.sin(u) * rr, tall + 1.2 + (2.2 if k == 12 else rng.uniform(-0.6, 1.4))), rng.uniform(1.9, 2.6), rng.choice(LEAF), 0.85)
    # lamp posts on the warm band, four with banner arms
    for i in range(8):
        t = PI * i / 4 + PI / 8
        lamp_post(a, math.cos(t) * 63.75, math.sin(t) * 63.75, 9.5, 0, i % 2 == 0, AZURE if i % 2 else None)
    return a


# -- colonnade --------------------------------------------------------------------------------------------------------------------
def column(a, R, t, leaves, ring=None):
    m = colframe(R, t)
    a.box(a.stonework, m, (0, 0, Z0 + 0.15), (2.6, 2.6, 1.1), IVORY_D[0])
    revolve(a.stonework, [(0, 0.5), (1.15, 0.5), (1.15, 0.75), (1.0, 0.95), (0.9, 1.1), (1.02, 1.28), (0.9, 1.5), (0, 1.5)], IVORY[1], 12, cx=m.translation.x, cy=m.translation.y, z=Z0)
    revolve(a.stonework, [(0, 1.4), (0.82, 1.4), (0.85, 3.6), (0.74, 7.2), (0, 7.2)], IVORY[0], 12, cx=m.translation.x, cy=m.translation.y, z=Z0)
    revolve(a.stonework, [(0, 7.0), (0.9, 7.0), (0.9, 7.35), (0, 7.35)], IVORY[3], 12, cx=m.translation.x, cy=m.translation.y, z=Z0)
    revolve(a.stonework, [(0, 7.3), (0.8, 7.3), (1.05, 7.9), (1.35, 8.42), (0, 8.42)], IVORY[2], 12, cx=m.translation.x, cy=m.translation.y, z=Z0)
    a.box(a.stonework, m, (0, 0, Z0 + 8.67), (2.8, 2.8, 0.66), IVORY[4])
    if leaves:
        for i in range(8):
            u = 2 * PI * i / 8 + PI / 8
            g = m @ frame(math.cos(u) * 1.0, math.sin(u) * 1.0, Z0 + 7.95, u + PI / 2)
            a.box(a.props, g, (0, -0.05, 0), (0.75, 0.16, 1.05), IVORY[1], tilt=Matrix.Rotation(-0.42, 3, "X"))
    if ring:
        revolve(a.props, [(0, 4.1), (0.95, 4.1), (0.95, 4.45), (0, 4.45)], ring, 12, cx=m.translation.x, cy=m.translation.y, z=Z0)


def finial(a, m, v):
    a.box(a.props, m, (0, 0, 13.3), (1.5, 1.5, 1.2), IVORY[3])
    a.box(a.props, m, (0, 0, 14.0), (1.9, 1.9, 0.3), IVORY[2])
    x, y = m.translation.x, m.translation.y
    if v == 0:
        a.box(a.props, m, (0, 0, 14.6), (0.35, 0.35, 1.2), GOLD)
        star_solid(a, a.props, m @ Matrix.Translation((0, 0, 16.1)), (1.5, 1.0), 0.45, 0.35, GOLD)
    elif v == 1:
        revolve(a.props, [(0, 14.1), (0.5, 14.1), (0.35, 14.5), (0.95, 15.2), (1.0, 15.9), (0.7, 16.3), (0, 16.3)], IVORY[1], 10, cx=x, cy=y)
        for k in range(5):
            u = 2 * PI * k / 5
            a.props.blob((x + math.cos(u) * 0.5, y + math.sin(u) * 0.5, 16.5), 0.45, rng.choice(LEAF + FLOWER))
    elif v == 2:
        a.add(a.props, m, [(-0.6, -0.6, 14.1), (0.6, -0.6, 14.1), (0.6, 0.6, 14.1), (-0.6, 0.6, 14.1), (0, 0, 17.4)],
              [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], TEAL[0])
        a.box(a.props, m, (0, 0, 17.6), (0.5, 0.5, 0.5), GOLD, 0.15)
    else:
        revolve(a.props, [(0, 14.1), (0.45, 14.1), (0.8, 14.7), (0.75, 15.6), (0.45, 16.3), (0, 16.7)], IVORY[0], 10, cx=x, cy=y)


def roof_ring(a, t0, t1, cols):
    """Tiled roof over the walkway: an underlay swept along the arc, barrel-tile strips down both slopes, a ridge roll."""
    eave_in, eave_out, ridge = R_IN - 2.4, R_OUT + 2.4, 18.2
    revolve(a.roof, [(eave_in, 12.75), (eave_out, 12.75), (eave_out, 13.15), (MID, ridge), (eave_in, 13.15)], cols[2], 60, t0, t1)
    for r_e, sgn in ((eave_in, -1), (eave_out, 1)):
        n = round((t1 - t0) * r_e / 1.45)
        for k in range(n):
            t = t0 + (t1 - t0) * (k + 0.5) / n
            c, s = math.cos(t), math.sin(t)
            lift = 0.14
            a.beam(HERE, (c * (r_e - sgn * 0.3), s * (r_e - sgn * 0.3), 13.15 + lift + 0.05), (c * MID, s * MID, ridge + lift), 0.85, 0.42,
                   cols[k % len(cols)] if k % 4 else cols[(k // 4) % len(cols)], (0, 0, 1), a.roof)
    revolve(a.roof, [(MID - 0.7, ridge - 0.2), (MID + 0.7, ridge - 0.2), (MID + 0.55, ridge + 0.6), (MID - 0.55, ridge + 0.6)], cols[3], 60, t0, t1)


def arch_row(a, R, th, keys):
    N = len(th) - 1
    dl = th[1] - th[0]
    c = 2 * R * math.sin(dl / 2)
    ri, re = c / 2 - 1.25, c / 2 - 0.25
    for j in range(N):
        tm = (th[j] + th[j + 1]) / 2
        Rc = R * math.cos(dl / 2)
        m = frame(Rc * math.cos(tm), Rc * math.sin(tm), 0, tm - PI / 2)
        par = 0.05 * (j % 2)
        prism(a, a.stonework, m, arch_outline(-c / 2, c / 2, SPRING - 0.1 - par, SPRING, TOP + par, 0, re, re), -0.85, 0.85, IVORY[j % 3])
        voussoirs(a, a.stonework, m, 0, SPRING, ri, re + 0.12, -1.02, 1.02, 11, [IVORY[2], IVORY[0], IVORY[4]], 0.55)
        face = -1 if R == R_IN else 1
        x = -c / 2 + 1.7
        while x < c / 2 - 1.6:
            a.box(a.props, m, (x, face * 1.0, 10.95), (0.55, 0.5, 0.6), IVORY[2])
            x += 1.15
        a.box(a.props, m, (0, -1.35, SPRING + re + 0.35), (0.9, 0.3, 0.9), keys, tilt=Matrix.Rotation(PI / 4, 3, "Y"))
        a.box(a.props, m, (0, 1.35, SPRING + re + 0.35), (0.9, 0.3, 0.9), keys, tilt=Matrix.Rotation(PI / 4, 3, "Y"))
    for k in range(1, N):
        m = colframe(R, th[k])
        for sy in (-1, 1):
            a.box(a.stonework, m, (0, sy * 1.0, (SPRING - 0.05 + 11.4) / 2), (1.5, 0.5, 11.4 - SPRING + 0.05), IVORY[3])
            a.box(a.stonework, m, (0, sy * 1.12, 10.6), (2.0, 0.5, 0.7), IVORY[2])
    prof = [(R - 1.0, 11.2), (R + 1.0, 11.2), (R + 1.0, 11.5), (R + 1.4, 11.8), (R + 1.4, 12.2), (R + 1.85, 12.5), (R + 1.85, 12.85),
            (R - 1.85, 12.85), (R - 1.85, 12.5), (R - 1.4, 12.2), (R - 1.4, 11.8), (R - 1.0, 11.5)]
    revolve(a.body, prof, IVORY[2], 2 * N, th[0], th[-1])
    revolve(a.body, [(R - 1.08, 9.5), (R + 1.08, 9.5), (R + 1.08, 9.92), (R - 1.08, 9.92)], IVORY[4], 2 * N, th[0], th[-1])


def arch_panel(w, z0, zs, segs=10):
    return [(-w / 2, z0), (w / 2, z0)] + [(w / 2 * math.cos(PI * i / segs), zs + w / 2 * math.sin(PI * i / segs)) for i in range(segs + 1)]


def frustum(a, g, m, b, t, z0, z1, colour, sides=4, phase=PI / 4):
    """A closed tapering block; b and t are the corner radii at the bottom and top."""
    pts = [(math.cos(phase + 2 * PI * i / sides), math.sin(phase + 2 * PI * i / sides)) for i in range(sides)]
    verts = [(x * b, y * b, z0) for x, y in pts] + [(x * t, y * t, z1) for x, y in pts]
    n = sides
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    a.add(g, m, verts, faces, colour)


def tiled_pyramid(a, m, half, z0, height, cols, tiers=6, sides=4):
    """A hipped spire roof laid in overlapping courses, with hip rolls and a finial post."""
    r0 = half * math.sqrt(2) if sides == 4 else half
    for k in range(tiers):
        f0, f1 = k / tiers, (k + 1) / tiers
        b, t = r0 * (1 - f0) + 0.35, r0 * (1 - f1) * 0.97
        frustum(a, a.roof, m, b, max(t, 0.25), z0 + height * f0 - (0.3 if k else 0.0), z0 + height * f1 + 0.02 * k, cols[k % len(cols)], sides, PI / sides if sides == 4 else PI / 8)
    for i in range(sides):
        u = PI / sides + 2 * PI * i / sides if sides == 4 else PI / 8 + 2 * PI * i / sides
        a.beam(m, (math.cos(u) * (r0 + 0.2), math.sin(u) * (r0 + 0.2), z0 + 0.1), (0, 0, z0 + height), 0.55, 0.5, cols[-1], (math.cos(u), math.sin(u), 0.6), a.roof)
    a.box(a.props, m, (0, 0, z0 + height + 1.2), (0.4, 0.4, 3.0), IRON)
    a.box(a.props, m, (0, 0, z0 + height + 0.2), (1.2, 1.2, 0.8), GOLD, 0.2)


def window_up(a, m, z0, zs, w=3.2):
    """A tall arched window on a pavilion wall whose outer face is at y=-0.9 of m."""
    prism(a, a.props, m, arch_panel(w, z0, zs), -1.02, -0.86, IRON)
    prism(a, a.glow, m, arch_panel(w - 0.9, z0 + 0.4, zs), -1.1, -1.0, GLOW)
    a.box(a.props, m, (0, -1.15, zs - 0.6), (w - 0.6, 0.12, 0.25), IRON)
    a.box(a.props, m, (0, -1.15, (z0 + zs + w / 2) / 2), (0.25, 0.12, zs + w / 2 - z0 - 0.4), IRON)
    voussoirs(a, a.stonework, m, 0, zs, w / 2 + 0.05, w / 2 + 0.9, -1.25, -0.7, 7, [IVORY[2], IVORY[4]], 0.4)
    a.box(a.stonework, m, (0, -1.25, z0 - 0.3), (w + 1.6, 0.9, 0.6), IVORY[3])
    for s in (-1, 1):
        a.box(a.stonework, m, (s * (w / 2 + 0.45), -1.0, (z0 + zs) / 2), (0.9, 0.5, zs - z0), IVORY[1])


def pavilion(a, t, style, gap_side, banner):
    """End pavilion: a square stone gate tower through which the walkway leaves the arc; its belvedere marks the street gap."""
    P = colframe(MID, t)
    W2, D2, H = 7.5, 8.5, 25.0
    U = H - 19.5
    zb = Z0 - 0.55
    for s in (-1, 1):
        m = P @ frame(0, s * (D2 - 0.9), 0, 0 if s < 0 else PI)
        prism(a, a.stonework, m, arch_outline(-W2, W2, zb, SPRING, H, 0, 3.9, 5.0), -0.9, 0.9, IVORY[0])
        voussoirs(a, a.stonework, m, 0, SPRING, 3.9, 5.12, -1.1, 1.1, 9, [IVORY[2], IVORY[4]], 0.7)
        window_up(a, m, 14.0, 18.6)
        m = P @ frame(s * (W2 - 0.9), 0, 0, s * PI / 2)
        prism(a, a.stonework, m, arch_outline(-(D2 - 1.7), D2 - 1.7, zb - 0.05, SPRING, H - 0.05, 0, 4.4, 5.4), -0.85, 0.8, IVORY[1])
        voussoirs(a, a.stonework, m, 0, SPRING, 4.4, 5.52, -1.05, 0.95, 11, [IVORY[4], IVORY[2]], 0.6)
        if s == gap_side:
            cloth(a, m, 0, -1.25, H - 1.6, 4.6, 10.4, banner)
        else:
            window_up(a, m, 14.0, 18.6, 2.8)
    a.box(a.stonework, P, (0, 0, 11.4), (12.6, 14.6, 0.8), IVORY_D[2])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(int((H - Z0 - 1.0) / 1.5)):
                long = k % 2
                a.box(a.stonework, P, (sx * (W2 - (1.0 if long else 0.55) + 0.2), sy * (D2 - (0.55 if long else 1.0) + 0.2), Z0 + 0.75 + k * 1.5),
                      (2.0 if long else 1.1, 1.1 if long else 2.0, 1.38), IVORY_D[(k + sx) % 3])
    ring_slab(a, a.stonework, P, rect(W2 + 0.3, D2 + 0.3), rect(W2 - 1.3, D2 - 1.3), 9.45, 9.95, IVORY[4])
    ring_slab(a, a.body, P, rect(W2 + 0.3, D2 + 0.3), rect(W2 - 1.3, D2 - 1.3), 12.6, 13.1, IVORY[4])
    ring_slab(a, a.body, P, rect(W2 + 0.85, D2 + 0.85), rect(W2 - 1.4, D2 - 1.4), H - 0.6, H + 0.4, IVORY[2])
    ring_slab(a, a.body, P, rect(W2 + 1.2, D2 + 1.2), rect(W2 - 1.0, D2 - 1.0), H + 0.3, H + 0.85, IVORY[4])
    a.box(a.body, P, (0, 0, H + 0.5), (13.0, 15.0, 0.9), IVORY_D[1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.box(a.props, P, (sx * (W2 + 0.4), sy * (D2 + 0.4), H + 1.4), (1.3, 1.3, 1.1), IVORY[3])
            a.box(a.props, P, (sx * (W2 + 0.4), sy * (D2 + 0.4), H + 2.3), (0.8, 0.8, 0.8), GOLD if style in ("spire", "pyramid") else TEAL[0], 0.2)
    Q = P @ Matrix.Translation((0, 0, U))
    cx, cy = P.translation.x, P.translation.y
    if style in ("pyramid", "clock"):
        a.box(a.body, Q, (0, 0, 24.1), (9.0, 9.0, 7.6), IVORY[0])
        for s in (-1, 1):
            for q in (-1, 1):
                a.box(a.body, Q, (s * 4.55, q * 4.55, 24.1), (1.3, 1.3, 7.6), IVORY[3])
        for k in range(4):
            f = Q @ frame(0, 0, 0, k * PI / 2) @ frame(0, -4.5, 0)
            if style == "pyramid":
                prism(a, a.props, f, arch_panel(2.8, 21.2, 24.2), -0.2, 0.05, IRON)
                prism(a, a.glow, f, arch_panel(2.0, 21.6, 24.2), -0.28, -0.18, GLOW)
            else:
                pts = [(math.cos(2 * PI * i / 20) * 2.6, math.sin(2 * PI * i / 20) * 2.6 + 24.6) for i in range(20)]
                prism(a, a.props, f, pts, -0.3, 0.05, GOLD)
                prism(a, a.props, f, [(x * 0.85, 24.6 + (z - 24.6) * 0.85) for x, z in pts], -0.45, -0.25, IVORY[2])
                a.box(a.props, f, (0.0, -0.55, 25.5), (0.3, 0.15, 1.9), IRON)
                a.box(a.props, f, (0.6, -0.6, 24.6), (1.4, 0.15, 0.3), IRON)
        ring_slab(a, a.body, Q, rect(5.9, 5.9), rect(3.8, 3.8), 27.7, 28.6, IVORY[2])
        if style == "pyramid":
            tiled_pyramid(a, Q @ Matrix.Translation((0, 0, 28.5)), 6.3, 0, 10.5, TEAL)
            star_solid(a, a.props, Q @ Matrix.Translation((0, 0, 43.4)), (1.9, 1.3), 0.6, 0.5, GOLD)
        else:
            tiled_pyramid(a, Q @ Matrix.Translation((0, 0, 28.5)), 6.3, 0, 7.5, TERRA2, 5)
            a.box(a.props, Q, (0, 0, 39.6), (0.25, 0.25, 3.0), IRON)
            a.add(a.props, Q, [(0, 0, 40.8), (3.0, 0, 40.3), (0, 0, 39.6), (0.6, 0.2, 40.2)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (0, 2, 3)], GOLD)
    else:
        revolve(a.body, [(0, 20.2), (5.6, 20.2), (5.6, 27.0), (0, 27.0)], IVORY[0], 8, cx=cx, cy=cy, phase=PI / 8, z=U)
        for k in range(8):
            u = 2 * PI * k / 8 + PI / 8 + (t - PI / 2)
            f = frame(cx + math.cos(u) * 5.17, cy + math.sin(u) * 5.17, U, u + PI / 2)
            prism(a, a.props, f, arch_panel(2.2, 21.4, 24.6), -0.15, 0.05, IRON)
            prism(a, a.glow, f, arch_panel(1.5, 21.8, 24.6), -0.22, -0.12, GLOW)
        for k in range(8):
            u = 2 * PI * k / 8 + t - PI / 2
            f = frame(cx + math.cos(u) * 5.6, cy + math.sin(u) * 5.6, U, u + PI / 2)
            a.box(a.body, f, (0, 0, 23.6), (1.0, 0.8, 6.8), IVORY[3])
        revolve(a.body, [(0, 26.8), (6.3, 26.8), (6.3, 27.6), (6.7, 27.9), (6.7, 28.4), (0, 28.4)], IVORY[2], 8, cx=cx, cy=cy, phase=PI / 8, z=U)
        if style == "spire":
            a.cone(HERE, cx, cy, 28.3 + U, 6.6, 24.0, TEAL, 10, 26, solid=False)
            star_solid(a, a.props, frame(cx, cy, 28.3 + U + 24.0 + 5.0, t), (1.6, 1.1), 0.5, 0.4, GOLD)
        else:
            prof = [(0, 28.2)] + [(6.2 * math.cos(PI / 2 * i / 8), 28.2 + 6.8 * math.sin(PI / 2 * i / 8)) for i in range(9)]
            prof[1] = (6.2, 28.2)
            revolve(a.roof, prof, TEAL[1], 24, cx=cx, cy=cy, z=U)
            for k in range(12):
                u = 2 * PI * k / 12
                pts = [(cx + math.cos(u) * 6.3 * math.cos(PI / 2 * i / 8), cy + math.sin(u) * 6.3 * math.cos(PI / 2 * i / 8),
                        28.3 + U + 6.9 * math.sin(PI / 2 * i / 8)) for i in range(8)]
                sweep(a.props, pts, 0.45, 0.35, GOLD, 4)
            for k in range(6):
                u = 2 * PI * k / 6
                a.box(a.props, frame(cx + math.cos(u) * 1.6, cy + math.sin(u) * 1.6, U, u), (0, 0, 36.6), (0.4, 0.4, 2.6), IVORY[2])
            revolve(a.glow, [(0, 35.0), (1.3, 35.0), (1.3, 38.0), (0, 38.0)], GLOW, 6, cx=cx, cy=cy, z=U)
            revolve(a.roof, [(0, 37.8), (2.3, 37.8), (2.0, 38.5), (1.2, 39.6), (0.3, 40.4), (0, 40.4)], TEAL[2], 12, cx=cx, cy=cy, z=U)
            a.box(a.props, Q, (0, 0, 41.4), (0.3, 0.3, 2.4), IRON)
            revolve(a.props, [(0, 42.3), (0.6, 42.8), (0, 43.4)], GOLD, 8, cx=cx, cy=cy, z=U)


def arcade(name, a0d, a1d, v, start_style, end_style):
    a = Plaza(name)
    rng.seed(200 + v)
    a0, a1 = math.radians(a0d), math.radians(a1d)
    pw = 15.0 / MID
    t0, t1 = a0 + pw, a1 - pw
    N = 15
    th = [t0 + (t1 - t0) * k / N for k in range(N + 1)]
    accent = (AZURE, CRIMSON, ROYAL, TEALCLOTH)[v]
    keys = (GOLD, TEAL[0], GOLD, TERRA2[0])[v]
    for R in (R_IN, R_OUT):
        for k in range(1, N):
            column(a, R, th[k], R == R_IN, GOLD if v == 2 and R == R_IN else None)
        arch_row(a, R, th, keys)
    # coffered ceiling over the walkway: stone ribs on the columns, oak beams between
    revolve(a.stonework, [(R_IN, 10.0), (R_OUT, 10.0), (R_OUT, 10.8), (R_IN, 10.8)], IVORY[3], 2 * N, th[0], th[-1])
    for k in range(1, N):
        m = frame(0, 0, 0, th[k])
        voussoirs(a, a.stonework, m, MID, SPRING + 0.7, 5.75, 6.62, -0.55, 0.55, 9, [IVORY[1], IVORY[3]], 0.0)
        for s in (-1, 1):
            a.box(a.stonework, m, (MID + s * 6.18, 0, SPRING + 0.33), (0.87, 1.1, 0.8), IVORY[1])
    for j in range(N):
        tm = (th[j] + th[j + 1]) / 2
        a.beam(frame(0, 0, 0, tm), (R_IN + 0.6, 0, 9.7), (R_OUT - 0.6, 0, 9.7), 0.8, 0.7, OAK, (0, 0, -1), a.body)
    revolve(a.body, [(MID - 0.45, 9.35), (MID + 0.45, 9.35), (MID + 0.45, 10.05), (MID - 0.45, 10.05)], OAK2, 2 * N, th[0] + 0.004, th[-1] - 0.004)
    roof_ring(a, th[0] - 0.01, th[-1] + 0.01, TERRA2)
    # frontispiece over the middle bay of both faces
    jc = N // 2
    tm = (th[jc] + th[jc + 1]) / 2
    for R, inner in ((R_IN, True), (R_OUT, False)):
        c = 2 * R * math.sin((th[1] - th[0]) / 2)
        Rc = R * math.cos((th[1] - th[0]) / 2)
        m = frame(Rc * math.cos(tm), Rc * math.sin(tm), 0, tm - PI / 2 if inner else tm + PI / 2)
        prism(a, a.stonework, m, [(-c / 2 - 1.3, 12.6), (c / 2 + 1.3, 12.6), (0, 18.6)], -1.05, 1.4, IVORY[0])
        for s in (-1, 1):
            a.beam(m, (s * (c / 2 + 2.2), -1.2, 12.55), (0, -1.2, 19.3), 1.0, 0.9, IVORY[2], (0, -1, 0), a.body)
        a.box(a.body, m, (0, -1.2, 12.9), (c + 4.4, 0.9, 0.7), IVORY[2])
        pts = [(math.cos(2 * PI * i / 16) * 1.9, 15.0 + math.sin(2 * PI * i / 16) * 1.9) for i in range(16)]
        prism(a, a.props, m, [(x * 1.2, 15.0 + (z - 15.0) * 1.2) for x, z in pts], -1.25, -0.9, GOLD)
        prism(a, a.props, m, pts, -1.45, -1.2, accent)
        if v == 0:
            star_solid(a, a.props, m @ Matrix.Translation((0, -0.2, 21.4)), (2.4, 1.6), 0.8, 0.6, GOLD)
        elif v == 1:
            revolve(a.props, [(0, 19.0), (0.8, 19.0), (0.55, 19.5), (1.4, 20.6), (1.5, 21.6), (0.9, 22.2), (0, 22.2)], IVORY[1], 12, cx=m.translation.x, cy=m.translation.y)
            for k in range(6):
                u = 2 * PI * k / 6
                a.props.blob((m.translation.x + math.cos(u) * 0.9, m.translation.y + math.sin(u) * 0.9, 22.5), 0.7, rng.choice(LEAF + FLOWER))
        elif v == 2:
            a.box(a.props, m, (0, -0.2, 19.6), (1.4, 1.4, 1.2), IVORY[3])
            torus(a, a.props, m @ Matrix.Translation((0, -0.2, 22.0)), 1.6, 0.22, GOLD, 20, 5)
            a.box(a.props, m, (0, -0.2, 21.0), (0.35, 0.35, 2.6), GOLD)
        else:
            a.box(a.props, m, (0, -0.2, 19.6), (1.4, 1.4, 1.2), IVORY[3])
            a.add(a.props, m, [(-0.5, -0.7, 20.1), (0.5, -0.7, 20.1), (0.5, 0.3, 20.1), (-0.5, 0.3, 20.1), (0, -0.2, 24.0)],
                  [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], IVORY[2])
        if inner:
            for k in (jc, jc + 1):
                mk = colframe(R, th[k])
                cloth(a, mk, 0, -1.65, 11.0, 3.2, 7.2, accent)
    # finials over the inner columns, lamps, more banners: each arc dressed its own way
    for k in range(1, N):
        if v in (1, 3) and k % 2 == 0:
            continue
        finial(a, colframe(R_IN - 0.9, th[k]), v)
    for j in range(N):
        tm = (th[j] + th[j + 1]) / 2
        c = 2 * R_IN * math.sin((th[1] - th[0]) / 2)
        crown = SPRING + c / 2 - 1.25
        m = colframe(R_IN * math.cos((th[1] - th[0]) / 2), tm)
        mw = colframe(MID, tm)
        if v == 0 and j % 2 == 0 and j != jc:
            a.box(a.props, m, (0, 0, crown - 0.9), (0.18, 0.18, 1.8), IRON)
            lantern(a, m, 0, 0, crown - 3.0, 0)
        elif v == 3:
            a.box(a.props, mw, (0, 0, 8.6), (0.18, 0.18, 1.6), IRON)
            lantern(a, mw, 0, 0, 6.6, 1)
        elif v == 2 and j % 3 == 1:
            lamp_post(a, math.cos(tm) * 158.6, math.sin(tm) * 158.6, 8.0, 2, False, None, Z0)
    for k in range(1, N):
        mk = colframe(R_IN, th[k])
        if v == 1 and k % 2:
            a.box(a.props, mk, (0, -1.6, 6.2), (0.3, 1.4, 0.3), IRON)
            lantern(a, mk, 0, -2.3, 5.4, 2)
        if v in (0, 2) and k in (3, N - 3):
            cloth(a, mk, 0, -1.65, 11.0, 2.8, 6.2, SLATE[1] if v == 0 else hexc(CITY_GOLD))
        if v == 3 and k % 3 == 1:
            g = colframe(R_OUT, th[k])
            a.box(a.props, g, (0, 1.7, 7.8), (0.25, 1.6, 0.25), IRON)
            for q in range(7):
                u = 2 * PI * q / 7
                a.props.blob(g @ Vector((math.cos(u) * 0.7, 2.6 + math.sin(u) * 0.7, 6.6)), 0.55, rng.choice(LEAF + FLOWER))
            revolve(a.props, [(0, 5.9), (0.9, 6.1), (1.1, 6.6), (0, 6.6)], OAK2, 8, cx=(g @ Vector((0, 2.6, 0))).x, cy=(g @ Vector((0, 2.6, 0))).y)
    pavilion(a, a0 + pw / 2, start_style, 1, accent)
    pavilion(a, a1 - pw / 2, end_style, -1, accent)
    return a


# -- z-fight cleanup (after castle.py / guildhall.py): a piece sharing a plane with a bigger one steps out a hair ---------------------
def _area2d(poly):
    return 0.5 * sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))


def _clip(subject, clipper):
    out = subject
    if _area2d(clipper) < 0:
        clipper = clipper[::-1]
    for i in range(len(clipper)):
        a, b = clipper[i - 1], clipper[i]
        inp, out = out, []
        if not inp:
            break
        side = lambda q: (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])  # noqa: E731
        for j in range(len(inp)):
            cur, prev = inp[j], inp[j - 1]
            sc, sp = side(cur), side(prev)
            if sc >= 0:
                if sp < 0:
                    f = sp / (sp - sc)
                    out.append((prev[0] + (cur[0] - prev[0]) * f, prev[1] + (cur[1] - prev[1]) * f))
                out.append(cur)
            elif sp >= 0:
                f = sp / (sp - sc)
                out.append((prev[0] + (cur[0] - prev[0]) * f, prev[1] + (cur[1] - prev[1]) * f))
    return out


def defight(assets, passes=80, gap0=0.07):
    """Every asset shares the plaza pivot, so all their groups are cleaned together. Pieces (connected islands) never change shape:
    the smaller of two same-facing coplanar overlapping pieces moves 0.07 to 0.12 out along its face normal, repeated until clean."""
    import time
    from mathutils.geometry import tessellate_polygon
    t_start = time.time()
    groups = [g for a in assets for _, g in a.groups()]
    owner, size, faces, isl_verts = {}, {}, [], {}
    for gi, g in enumerate(groups):
        bent = []
        for f in g.bm.faces:
            if len(f.verts) > 3:
                f.normal_update()
                d0 = f.normal.dot(f.verts[0].co)
                if any(abs(f.normal.dot(v.co) - d0) > 0.002 for v in f.verts):
                    bent.append(f)
        if bent:
            bmesh.ops.triangulate(g.bm, faces=bent)
        g.bm.verts.index_update()
        parent = list(range(len(g.bm.verts)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for e in g.bm.edges:
            a_, b_ = root(e.verts[0].index), root(e.verts[1].index)
            if a_ != b_:
                parent[a_] = b_
        for v in g.bm.verts:
            isl_verts.setdefault((gi, root(v.index)), []).append(v)
        for f in g.bm.faces:
            f.normal_update()
            isl = (gi, root(f.verts[0].index))
            ar = f.calc_area()
            size[isl] = size.get(isl, 0.0) + ar
            if ar > 0.002:
                faces.append((f, isl, f.normal.copy()))
    by_isl = {}
    for k, (f, isl, n) in enumerate(faces):
        by_isl.setdefault(isl, []).append(k)

    def keys_of(k):
        f, isl, n = faces[k]
        out = []
        opts = [sorted({math.floor(c * 300), math.ceil(c * 300)}) for c in n]
        off = math.floor(n.dot(f.verts[0].co) / 0.06)
        for a_ in opts[0]:
            for b_ in opts[1]:
                for c_ in opts[2]:
                    nq = Vector((a_, b_, c_))
                    if nq.length < 1e-6:
                        continue
                    nq.normalize()
                    if nq.dot(n) < 0.9999:
                        continue
                    out += [(a_, b_, c_, off), (a_, b_, c_, off + 1)]
        return out
    buckets, fkeys = {}, {}
    for k in range(len(faces)):
        fkeys[k] = keys_of(k)
        for key in fkeys[k]:
            buckets.setdefault(key, set()).add(k)
    lock, dirty, total = {}, None, 0
    for step in range(passes):
        gap = gap0 + 0.017 * (step % 4)
        todo = buckets.keys() if dirty is None else {key for isl in dirty for k in by_isl.get(isl, ()) for key in fkeys[k]}
        move, seen = {}, set()
        for key in todo:
            items = buckets.get(key)
            if not items or len(items) < 2 or len({faces[k][1] for k in items}) < 2:
                continue
            n = faces[next(iter(items))][2]
            u = n.orthogonal().normalized()
            w = n.cross(u)
            cells = {}
            for k in items:
                f, isl, fn = faces[k]
                pts = [(v.co.dot(u), v.co.dot(w)) for v in f.verts]
                lo = (min(p[0] for p in pts), min(p[1] for p in pts))
                hi = (max(p[0] for p in pts), max(p[1] for p in pts))
                rec = (k, isl, f.verts[0].co.copy(), pts, lo, hi, fn, [v.co.copy() for v in f.verts])
                for cx in range(int(lo[0] // 6), int(hi[0] // 6) + 1):
                    for cy in range(int(lo[1] // 6), int(hi[1] // 6) + 1):
                        cells.setdefault((cx, cy), []).append(rec)
            for cell in cells.values():
                for i in range(len(cell)):
                    for j in range(i + 1, len(cell)):
                        A_, B_ = cell[i], cell[j]
                        if A_[1] == B_[1] or A_[6].dot(B_[6]) < 0.9995:
                            continue
                        pair = (min(A_[0], B_[0]), max(A_[0], B_[0]))
                        if pair in seen:
                            continue
                        seen.add(pair)
                        if A_[4][0] >= B_[5][0] - 0.02 or B_[4][0] >= A_[5][0] - 0.02 or A_[4][1] >= B_[5][1] - 0.02 or B_[4][1] >= A_[5][1] - 0.02:
                            continue
                        if max(abs(A_[6].dot(q - A_[2])) for q in B_[7]) > 0.035 or max(abs(B_[6].dot(q - B_[2])) for q in A_[7]) > 0.035:
                            continue
                        ta = [[A_[3][q] for q in t] for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in A_[3]]])]
                        tb = [[B_[3][q] for q in t] for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in B_[3]]])]
                        if sum(abs(_area2d(c)) for x in ta for y in tb for c in [_clip(x, y)] if len(c) >= 3) <= 0.004:
                            continue
                        small, big = (A_, B_) if size[A_[1]] <= size[B_[1]] else (B_, A_)
                        behind = any(lk.dot(small[6]) < -0.5 for lk in lock.get(small[1], ()))
                        vec = small[6] * (small[6].dot(big[2] - small[2]) + (-gap if behind else gap))
                        if vec.length < 1e-6:
                            continue
                        old = move.get(small[1])
                        if old is None or old.length < vec.length:
                            move[small[1]] = vec
        if not move:
            if dirty is not None:
                dirty = None
                continue
            print("defight clean after", step, "passes,", total, "pieces moved,", round(time.time() - t_start, 1), "s")
            return
        for isl, d in move.items():
            for v in isl_verts[isl]:
                v.co += d
            for k in by_isl.get(isl, ()):
                for key in fkeys[k]:
                    buckets[key].discard(k)
                fkeys[k] = keys_of(k)
                for key in fkeys[k]:
                    buckets.setdefault(key, set()).add(k)
            if d.length > 1e-6:
                dn = d.normalized()
                if not any(abs(lk.dot(dn)) > 0.5 for lk in lock.get(isl, ())):
                    lock.setdefault(isl, []).append(dn)
        total += len(move)
        dirty = set(move) if step % 8 != 7 else None
        print("defight pass", step, "moved", len(move), round(time.time() - t_start, 1), "s")
    print("defight NOT clean after", passes, "passes")


def zcheck():
    """Coplanar overlapping triangles across all plaza meshes and a stand-in for the disc's flat tops (z=0 inside, z=-7 on the ring)."""
    tris = []
    for obj in bpy.data.collections["fae_kit"].objects:
        me = obj.data
        me.calc_loop_triangles()
        vs = [v.co.copy() for v in me.vertices]
        for lt in me.loop_triangles:
            tris.append(([vs[i] for i in lt.vertices], obj.name))
    for r0, r1, z, nm in ((0.0, 143.0, 0.0, "disc"), (152.0, 178.6, -7.0, "ring")):
        n = 96
        for i in range(n):
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            p = [Vector((r * math.cos(t), r * math.sin(t), z)) for r in (r0, r1) for t in (a0, a1)]
            tris.append(([p[0], p[1], p[3]], nm))
            tris.append(([p[0], p[3], p[2]], nm))
    buckets = {}
    for idx, (p, nm) in enumerate(tris):
        nrm = (p[1] - p[0]).cross(p[2] - p[0])
        if nrm.length < 1e-7:
            continue
        nrm.normalize()
        sgn = 1
        for comp in (nrm.z, nrm.y, nrm.x):
            if abs(comp) > 1e-4:
                sgn = 1 if comp > 0 else -1
                break
        cn = nrm * sgn
        d = cn.dot(p[0])
        key = (round(cn.x * 300), round(cn.y * 300), round(cn.z * 300), round(d * 25))
        buckets.setdefault(key, []).append((idx, sgn, cn, d))

    same, opposite, seen, report = 0, 0, set(), {}
    keys = list(buckets)
    for key in keys:
        group = buckets[key] + buckets.get((key[0], key[1], key[2], key[3] + 1), [])
        if len(group) < 2:
            continue
        cn = group[0][2]
        u = cn.orthogonal().normalized()
        w = cn.cross(u)
        cells = {}
        for idx, sgn, n_, d in group:
            pts = [(q.dot(u), q.dot(w)) for q in tris[idx][0]]
            lo = (min(q[0] for q in pts), min(q[1] for q in pts))
            hi = (max(q[0] for q in pts), max(q[1] for q in pts))
            for cx in range(int(lo[0] // 6), int(hi[0] // 6) + 1):
                for cy in range(int(lo[1] // 6), int(hi[1] // 6) + 1):
                    cells.setdefault((cx, cy), []).append((idx, sgn, d, pts, lo, hi))
        for items in cells.values():
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    A, Bq = items[i], items[j]
                    pair = (min(A[0], Bq[0]), max(A[0], Bq[0]))
                    if pair in seen or abs(A[2] - Bq[2]) > 0.02:
                        continue
                    seen.add(pair)
                    if A[4][0] >= Bq[5][0] or Bq[4][0] >= A[5][0] or A[4][1] >= Bq[5][1] or Bq[4][1] >= A[5][1]:
                        continue
                    if tris[A[0]][1] in ("disc", "ring") and tris[Bq[0]][1] in ("disc", "ring"):
                        continue
                    ta, tb = tris[A[0]][0], tris[Bq[0]][0]
                    na = (ta[1] - ta[0]).cross(ta[2] - ta[0]).normalized()
                    nb = (tb[1] - tb[0]).cross(tb[2] - tb[0]).normalized()
                    if max(abs(na.dot(q - ta[0])) for q in tb) > 0.03 or max(abs(nb.dot(q - tb[0])) for q in ta) > 0.03:
                        continue
                    inter = _clip(A[3], Bq[3])
                    if len(inter) >= 3 and abs(_area2d(inter)) > 0.004:
                        if A[1] == Bq[1]:
                            same += 1
                        else:
                            opposite += 1
                        names = tuple(sorted((tris[A[0]][1], tris[Bq[0]][1])))
                        k = names + (("same" if A[1] == Bq[1] else "opp"), round(sum(q.z for q in tris[A[0]][0]) / 3, 1))
                        report[k] = report.get(k, 0) + 1
    print("z-fight pairs (same facing):", same, "touching (opposite facing):", opposite)
    for k, v in sorted(report.items(), key=lambda kv: -kv[1])[:25]:
        print("  ", k, v)
    loose = 0
    for obj in bpy.data.collections["fae_kit"].objects:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
        bm.free()
        if bad:
            print("  open edges", obj.name, bad)
        loose += bad
    print("open edges total:", loose)


ASSETS = [fountain(), floor()] + [arcade(*spec) for spec in ARCS]
for _a in ASSETS:
    _a.solids = []
defight(ASSETS)
SOLIDS = publish(ASSETS, 700)
zcheck()
