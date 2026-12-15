"""City island copied from the blockout reference: smooth raised pads (castle, plaza disc, main city, harbour) with rolled lips and a
chain of rounded stones at their feet, on a cliff of chunky faceted boulders in staggered rows, largest at the bottom. The west end is
high (castle), the land falls gently toward the harbour in the east."""
import bisect
import math
import random

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
from mathutils import noise
from mathutils.kdtree import KDTree

BX, BY, EXP = 1150, 470, 2.6
BUCKET, CHANNELS = 200, 16
R = random.Random(41)
ROCK = tints("C9C1B1", "BFB7A8", "D1CABB", "C4BCAC")
PAVE = tints("DAD4C6", "D4CEC0", "DED8CA")
LOW = tints("CFC8B8", "C9C2B2")
SAGE = tints("B9BC9E", "B2B697")
CORE = hexc("6E6A64")


def sector(a, c):
    xb = max(0, min(CHANNELS - 1, int((c[0] + 1400) / BUCKET)))
    return a.secs[xb * 2 + (1 if c[1] > 0 else 0)]


def put(g, verts, faces, cols, want=None):
    """Faces with their own colours. want(centre) gives the outward direction for open sheets; closed solids use recalc."""
    vs = [g.bm.verts.new(v) for v in verts]
    fs = []
    for f, col in zip(faces, cols):
        face = g.bm.faces.new([vs[i] for i in f])
        fs.append((face, col))
    if want is None:
        bmesh.ops.recalc_face_normals(g.bm, faces=[f for f, _ in fs])
    else:
        for f, _ in fs:
            f.normal_update()
            if f.normal.dot(want(f.calc_center_median())) < 0:
                f.normal_flip()
    for f, col in fs:
        for loop in f.loops:
            loop[g.col] = col


def sheet(a, verts, col, want):
    c = sum((Vector(v) for v in verts), Vector()) / len(verts)
    put(sector(a, c), verts, [tuple(range(len(verts)))], [col], want)


# -- island outline: a long superellipse, narrower at the castle end, with the harbour bay notched into the east rim ----------
def taper(x):
    u = max(0.0, min(1.0, (x + BX) / (2 * BX)))
    return 0.78 + 0.22 * (3 * u * u - 2 * u * u * u)


def rim_pt(t, f=1.0):
    c, s = math.cos(t), math.sin(t)
    x = BX * math.copysign(abs(c) ** (2 / EXP), c)
    y = BY * math.copysign(abs(s) ** (2 / EXP), s) * taper(x)
    w = 1 + 0.035 * math.sin(3 * t + 0.6) + 0.025 * math.sin(5 * t + 2.1) + 0.015 * math.sin(9 * t + 1.0)
    d = math.atan2(math.sin(t - 0.28), math.cos(t - 0.28))
    w *= 1 - 0.13 * math.exp(-(d / 0.13) ** 2)
    return x * f * w, y * f * w


def inside(x, y):
    """Superellipse radius of a point, 1.0 on the rim (ignoring the small wobble)."""
    return (abs(x / BX) ** EXP + abs(y / (BY * taper(x))) ** EXP) ** (1 / EXP)


def blob(cx, cy, rx, ry, s, bites=(), wob=1.0, lim=0.9):
    """A soft oval kept inside the rim; bites are (angle, width, depth) dents."""
    def pt(t, f=1.0):
        w = 1 + wob * (0.05 * math.sin(3 * t + s) + 0.035 * math.sin(5 * t + 2 * s) + 0.02 * math.sin(7 * t + 3 * s))
        for ang, wid, dep in bites:
            d = math.atan2(math.sin(t - ang), math.cos(t - ang))
            w *= 1 - dep * math.exp(-(d / wid) ** 2)
        x, y = cx + rx * w * math.cos(t), cy + ry * w * math.sin(t)
        if inside(x, y) > lim:
            lo, hi = 0.0, 1.0
            for _ in range(24):
                mid = (lo + hi) / 2
                if inside(cx + (x - cx) * mid, cy + (y - cy) * mid) > lim:
                    hi = mid
                else:
                    lo = mid
            x, y = cx + (x - cx) * lo, cy + (y - cy) * lo
        return cx + (x - cx) * f, cy + (y - cy) * f
    return pt


def ground(x, y):
    u = max(0.0, min(1.0, (x + BX) / (2 * BX)))
    return 180 - 105 * u + 5 * noise.noise(Vector((x * 0.0025, y * 0.0025, 2.0)))


# -- shapes -------------------------------------------------------------------------------------------------------------------
def rock_mesh(rng, h, cut=(0.22, 0.6), bevel=0.12, segs=2, bulge=0.4):
    """A box with random corner cuts, wrapped in a hull, then softly chamfered: the faceted boulders of the module sheet."""
    hx, hy, hz = h
    top = rng.uniform(0.72, 0.92)
    lean = (rng.uniform(-0.12, 0.12) * hx, rng.uniform(-0.12, 0.12) * hy)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                k = top if sz > 0 else 1.0
                cx, cy, cz = sx * hx * k + (lean[0] if sz > 0 else 0), sy * hy * k + (lean[1] if sz > 0 else 0), sz * hz
                if rng.random() < 0.92:
                    a = [rng.uniform(*cut) * hx * k, rng.uniform(*cut) * hy * k, rng.uniform(*cut) * hz]
                    pts += [(cx - sx * a[0], cy, cz), (cx, cy - sy * a[1], cz), (cx, cy, cz - sz * a[2])]
                else:
                    pts.append((cx, cy, cz))
    for axis in range(3):
        for sgn in (-1, 1):
            if rng.random() < bulge:
                p = [rng.uniform(-0.4, 0.4) * hx, rng.uniform(-0.4, 0.4) * hy, rng.uniform(-0.3, 0.3) * hz]
                p[axis] = sgn * h[axis] * rng.uniform(1.01, 1.05) * (top if axis < 2 and p[2] > 0 else 1.0)
                pts.append(tuple(p))
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    res = bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.delete(bm, geom=list({v for v in res["geom_interior"] + res["geom_unused"] if isinstance(v, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), verts=list(bm.verts), edges=list(bm.edges))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(h) * bevel, offset_type="OFFSET", segments=segs, profile=0.5,
                    affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return bm


def rock(a, log, seed, h, m, tone, step=0.0, **kw):
    """One boulder; with chance step a second smaller block is fused onto a shoulder, like the stepped hero boulders."""
    rng = random.Random(seed)
    parts = [(h, m)]
    if rng.random() < step:
        sx, sy = rng.choice((-1, 1)), rng.choice((-1, 1))
        h2 = (h[0] * rng.uniform(0.45, 0.6), h[1] * rng.uniform(0.6, 0.8), h[2] * rng.uniform(0.45, 0.6))
        off = Vector((sx * h[0] * rng.uniform(0.55, 0.75), -h[1] * rng.uniform(0.0, 0.25), h[2] * rng.uniform(-0.6, 0.35)))
        parts.append((h2, m @ Matrix.Translation(off) @ Matrix.Rotation(rng.uniform(-0.3, 0.3), 4, "Z")))
    verts, faces, cols = [], [], []
    for hh, mm in parts:
        bm = rock_mesh(rng, hh, **kw)
        bm.verts.index_update()
        base = len(verts)
        verts += [tuple(mm @ v.co) for v in bm.verts]
        rot = mm.to_3x3()
        for f in bm.faces:
            n = (rot @ f.normal).normalized()
            if n.z > 0.55:
                col = tone[1]
            elif n.z < -0.35:
                col = tone[2]
            else:
                col = tone[0]
            faces.append(tuple(base + v.index for v in f.verts))
            cols.append(col)
            if log is not None:
                log.append((mm @ f.calc_center_median(), n, seed))
        bm.free()
    put(sector(a, m.translation), verts, faces, cols)


def shade(c, k):
    return tuple(min(1.0, c[i] * k) for i in range(3)) + (1.0,)


TONES = [(c, shade(c, 1.07), shade(c, 0.74)) for c in ROCK]
PEB = [(c, shade(c, 1.05), shade(c, 0.78)) for c in tints("CDC6B7", "C5BEAF", "D3CCBE")]


# -- raised pads --------------------------------------------------------------------------------------------------------------
def rings_of(pt, rings, ns):
    return [[pt(2 * math.pi * i / ns, f) for i in range(ns)] for f, _ in rings]


def pad(a, pt, ztop, prof, base, ns, cols, centre):
    """prof: (f, dz) rings from the middle out, dz added to ztop; the last ring drops to base below the ground."""
    cx, cy = centre
    xy = rings_of(pt, prof, ns)
    rows = []
    for k, (f, dz) in enumerate(prof):
        row = []
        for i in range(ns):
            x, y = xy[k][i]
            z = ground(x, y) + base if dz is None else ztop(x, y) + dz
            row.append((x, y, z))
        rows.append(row)

    def want(c):
        d = Vector((c.x - cx, c.y - cy, 0))
        return (d.normalized() if d.length > 1e-6 else d) + Vector((0, 0, 1))

    for k in range(len(rows) - 1):
        for i in range(ns):
            j = (i + 1) % ns
            col = cols(k, rows[k][i])
            if k == 0 and prof[0][0] == 0.0:
                sheet(a, [rows[0][i], rows[1][i], rows[1][j]], col, want)
            else:
                sheet(a, [rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]], col, want)


def lip(top, drop, band=1.0):
    """Profile of a plateau whose edge rolls over into a short wall; band widens the rounded shoulder."""
    e = 0.06 * band
    inner = [(0.0, 0.0)] + [((1 - e) * i / top, 0.0) for i in range(1, top + 1)]
    edge = [(1 - e * 0.6, -0.08 * drop), (1 - e * 0.3, -0.25 * drop), (1 - e * 0.1, -0.55 * drop), (1.0 - e * 0.02, -0.85 * drop), (1.0, -drop)]
    return inner + edge + [(1.0, None)]


def pave_col(lo=0.0):
    def cols(k, p):
        return shade(PAVE[0], 1.0 + lo)
    return cols


# -- samples along a closed curve ---------------------------------------------------------------------------------------------
def samples(pt, f=1.0, n=1200):
    pts = [pt(2 * math.pi * i / n, f) for i in range(n + 1)]
    cum = [0.0]
    for i in range(n):
        cum.append(cum[-1] + math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]))
    return pts, cum


def at(pts, cum, s):
    s = s % cum[-1]
    i = max(1, min(len(cum) - 1, bisect.bisect_left(cum, s)))
    f = (s - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1])
    x = pts[i - 1][0] * (1 - f) + pts[i][0] * f
    y = pts[i - 1][1] * (1 - f) + pts[i][1] * f
    tx, ty = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
    ln = math.hypot(tx, ty) or 1.0
    return x, y, tx / ln, ty / ln


def chain(a, log, pt, drop, size, out=4.0, keep=lambda x, y: True, rng=(0.0, 1.0)):
    """Rounded stones laid end to end at the foot of a pad's lip; rng limits it to a stretch of the outline."""
    pts, cum = samples(pt, 1.0)
    s = R.uniform(0, 30) + cum[-1] * rng[0]
    while s < cum[-1] * rng[1] - size[0]:
        hx = size[0] * R.uniform(0.8, 1.2)
        x, y, tx, ty = at(pts, cum, s + hx)
        s += hx * 2 * 0.9
        if not keep(x, y):
            continue
        nx, ny = ty, -tx
        hz = size[2] * R.uniform(0.85, 1.15)
        z = ground(x, y) + hz * 0.6 + drop
        m = Matrix.Translation((x + nx * out, y + ny * out, z)) @ Matrix.Rotation(math.atan2(ty, tx) + R.uniform(-0.08, 0.08), 4, "Z")
        rock(a, log, R.randrange(1 << 30), (hx, size[1] * R.uniform(0.85, 1.15), hz), m, R.choice(PEB), cut=(0.3, 0.55), bevel=0.5, segs=3, bulge=0.3)


# -- the cliff ----------------------------------------------------------------------------------------------------------------
def near_pad(x, y, reach=60.0):
    return any(math.hypot(x - px, y - py) < reach for px, py in PAD_EDGE)


def cliff(a, log):
    pts, cum = samples(rim_pt, 1.0, 1600)
    bottom = -90.0
    rows = [
        (-0.05, 0.4, 14.0, 0.48),
        (0.24, 0.56, 50.0, 0.78),
        (0.6, 0.76, 100.0, 0.98),
    ]
    for j, (top_f, tall_f, reach, wide_f) in enumerate(rows):
        s = R.uniform(0, 120) + j * 61
        while s < cum[-1] - 40:
            x, y, tx, ty = at(pts, cum, s)
            H = ground(x, y) - bottom
            S = max(H, 235.0)
            w = S * wide_f * R.choice((R.uniform(0.6, 0.85), R.uniform(0.85, 1.15), R.uniform(1.1, 1.45)))
            x, y, tx, ty = at(pts, cum, s + w * 0.5)
            s += w * R.uniform(0.7, 0.85)
            nx, ny = ty, -tx
            H = ground(x, y) - bottom
            S = max(H, 235.0)
            hz = S * tall_f * 0.5 * R.uniform(0.85, 1.15) * (0.75 + 0.25 * w / (S * wide_f))
            zt = ground(x, y) - H * top_f + R.uniform(-0.05, 0.04) * S
            hy = w * R.uniform(0.36, 0.5)
            r = reach + hy * 0.2 + R.uniform(-12, 14)
            if j == 0:
                if near_pad(x, y):
                    zt = ground(x, y) - R.uniform(1, 5)
                    r = hy * 0.55 + 4
                else:
                    zt = ground(x, y) + R.choice((R.uniform(3, 9), R.uniform(6, 14), R.uniform(12, 24)))
                    r = hy * 0.45
            m = (Matrix.Translation((x + nx * r, y + ny * r, zt - hz)) @ Matrix.Rotation(math.atan2(ty, tx) + R.uniform(-0.28, 0.28), 4, "Z")
                 @ Matrix.Rotation(-R.uniform(0.02, 0.2), 4, "X") @ Matrix.Rotation(R.uniform(-0.16, 0.16), 4, "Y"))
            rock(a, log, R.randrange(1 << 30), (w * 0.5, hy, hz), m, R.choice(TONES), step=0.15, bevel=0.2, cut=(0.28, 0.62))
    core(a, pts, cum, bottom)


def core(a, pts, cum, bottom):
    """A dark wall behind the boulders so no gap shows sky."""
    n = 260
    for i in range(n):
        x0, y0, _, _ = at(pts, cum, cum[-1] * i / n)
        x1, y1, _, _ = at(pts, cum, cum[-1] * (i + 1) / n)
        quad = [(x0 * 0.985, y0 * 0.985, ground(x0, y0) - 4), (x1 * 0.985, y1 * 0.985, ground(x1, y1) - 4),
                (x1 * 1.02, y1 * 1.02, bottom + 10), (x0 * 1.02, y0 * 1.02, bottom + 10)]
        sheet(a, quad, CORE, lambda c: Vector((c.x, c.y, 0)).normalized())


# -- ground between the pads --------------------------------------------------------------------------------------------------
def land(a):
    nr, ns = 26, 240
    prof = [(k / nr * 0.975, 0.0) for k in range(nr + 1)] + [(0.99, -1.0), (0.997, -3.5), (1.0, -7.0), (0.975, -48.0)]
    rows = []
    for f, dz in prof:
        row = []
        for i in range(ns):
            x, y = rim_pt(2 * math.pi * i / ns, f)
            row.append((x, y, ground(x, y) + dz))
        rows.append(row)
    up = lambda c: Vector((c.x, c.y, 0)).normalized() + Vector((0, 0, 1))
    for k in range(len(rows) - 1):
        for i in range(ns):
            j = (i + 1) % ns
            if k == 0:
                sheet(a, [rows[0][i], rows[1][i], rows[1][j]], LOW[0], up)
            else:
                sheet(a, [rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]], LOW[0] if k < nr + 2 else CORE, up)


# -- layout -------------------------------------------------------------------------------------------------------------------
WEST = blob(-790, -10, 410, 320, 0.7, bites=((0.0, 0.66, 0.7),), lim=0.965)
DISC_C = (-300, -25)
DISC = blob(*DISC_C, 190, 190, 0.0, wob=0.0)
DISC_IN = blob(*DISC_C, 152, 152, 0.0, wob=0.0)
MAIN_C = (420, -5)
MAIN = blob(*MAIN_C, 600, 460, 2.2, wob=1.7, bites=((math.pi, 0.3, 0.2), (-0.45, 0.26, 0.36)), lim=0.965)
HARB_C = (925, -205)
HARB = blob(*HARB_C, 130, 100, 2.6, lim=0.95)


PAD_EDGE = [pt(2 * math.pi * i / 400) for pt in (WEST, MAIN, HARB) for i in range(400)]


def z_west(x, y):
    return ground(x, y) + 62 + 3 * noise.noise(Vector((x * 0.004, y * 0.004, 8.0)))


def z_disc(x, y):
    return ground(DISC_C[0], DISC_C[1]) + 24


def z_disc_in(x, y):
    return z_disc(x, y) + 7


def z_main(x, y):
    return ground(x, y) + 20 + 3 * noise.noise(Vector((x * 0.004, y * 0.004, 9.0)))


def z_harb(x, y):
    return ground(x, y) + 7


def steps(a, log):
    """Tiers of rounded stones stepping down from the castle pad's notch toward the plaza."""
    top = z_west(*WEST(0.0))
    for tier in range(2):
        pts, cum = samples(lambda t, f=1.0: WEST(t / (2 * math.pi) * 1.1 - 0.55), 1.0, 200)
        out = 16 + tier * 30
        zt = top - 18 - tier * 16
        s = R.uniform(0, 10)
        while s < cum[-1] - 24:
            hx = 34 * R.uniform(0.92, 1.08)
            x, y, tx, ty = at(pts, cum, s + hx)
            s += hx * 2 * 0.9
            nx, ny = ty, -tx
            px, py = x + nx * out, y + ny * out
            hz = (zt - ground(px, py)) / 2 + 6
            m = Matrix.Translation((px, py, zt - hz)) @ Matrix.Rotation(math.atan2(ty, tx) + R.uniform(-0.08, 0.08), 4, "Z")
            rock(a, log, R.randrange(1 << 30), (hx, 18, hz), m, R.choice(PEB), cut=(0.22, 0.4), bevel=0.45, segs=2, bulge=0.0)


def outcrop(a, log):
    cx, cy = 1640, 330
    for ring, (rr, n, sz, zt) in enumerate(((112, 10, 62, 34), (66, 7, 48, 66))):
        for i in range(n):
            ang = 2 * math.pi * (i + 0.5 * ring) / n + R.uniform(-0.15, 0.15)
            x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
            hz = (zt + 90) / 2
            m = (Matrix.Translation((x, y, zt - hz)) @ Matrix.Rotation(ang + math.pi / 2 + R.uniform(-0.2, 0.2), 4, "Z")
                 @ Matrix.Rotation(-R.uniform(0.04, 0.12), 4, "X"))
            rock(a, log, R.randrange(1 << 30), (sz * R.uniform(0.9, 1.2), sz * R.uniform(0.8, 1.0), hz), m, R.choice(TONES), bevel=0.18, cut=(0.28, 0.6))
    top = blob(cx, cy, 70, 70, 1.3, wob=0.5, lim=99)
    pad(a, top, lambda x, y: 80.0, lip(5, 9)[:-1] + [(1.0, -40.0)], 0, 64, pave_col(), (cx, cy))


def check(log):
    tree = KDTree(len(log))
    for i, (c, n, sid) in enumerate(log):
        tree.insert(c, i)
    tree.balance()
    bad = 0
    for i, (c, n, sid) in enumerate(log):
        for co, j, d in tree.find_range(c, 0.35):
            if j > i and log[j][2] != sid and abs(n.dot(log[j][1])) > 0.9985:
                bad += 1
    return bad


def island():
    a = City("IslandTest", 1024)
    a.secs = [Group(f"IslandTest_Sec{i:02d}") for i in range(CHANNELS * 2)]
    base_groups = a.groups
    a.groups = lambda: base_groups() + tuple((f"Sec{i:02d}", g) for i, g in enumerate(a.secs))
    log = []
    land(a)
    pad(a, WEST, z_west, lip(14, 24, 1.3), -12, 150, pave_col(), (-790, -10))
    pad(a, DISC, z_disc, lip(3, 8)[:-1] + [(1.0, None)], -12, 120, pave_col(-0.03), DISC_C)
    pad(a, DISC_IN, z_disc_in, lip(9, 7)[:-1] + [(1.0, -12.0)], 0, 120, pave_col(0.02), DISC_C)
    pad(a, MAIN, z_main, lip(18, 20, 0.7), -12, 220, pave_col(), MAIN_C)
    pad(a, HARB, z_harb, lip(7, 12), -12, 100, pave_col(-0.02), HARB_C)
    chain(a, log, MAIN, 0, (46, 21, 15), 9.0)
    chain(a, log, HARB, 0, (34, 17, 11), 6.0)
    chain(a, log, WEST, 0, (36, 17, 13), 7.0, keep=lambda x, y: False)
    steps(a, log)
    cliff(a, log)
    outcrop(a, log)
    print("z-fight pairs:", check(log), "stone faces:", len(log))
    return a


ASSETS = [island()]
SOLIDS = publish(ASSETS, 3000)
