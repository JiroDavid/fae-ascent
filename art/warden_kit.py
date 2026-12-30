"""The kit of the Warden's post. Built on redroot_kit's mesh and root builders. Studs, z up, the court's middle at the
origin, the way in from -y, the redroot on +x."""

import math
import random

from mathutils import Matrix, Vector, noise

import redroot_kit as K

UP = Vector((0, 0, 1))
TAU = math.tau

K.STRIP.update({"bronze": (0.785, 0.995), "iron": (0.645, 0.775), "cloth": (0.245, 0.635), "timber": (0.005, 0.235)})
K.SHEET.update({"bronze": "gear", "iron": "gear", "cloth": "gear", "timber": "gear"})
K.TILE.update({"flags": 14.0, "stone": 12.0, "gear": 8.0})

# the fighting floor, and everything measured from it
A, B = 52.0, 48.0
GROUND = -14.0
GATE_HALF = 8.0


def on_oval(a, out=0.0, z=0.0):
    return Vector(((A + out) * math.cos(a), (B + out) * math.sin(a), z))


def in_gate(a, margin=0.0):
    q = on_oval(a, 1.5)
    return q.y < 0 and abs(q.x) < GATE_HALF + margin


def jitter(v, k, amount):
    return v + Vector((noise.noise(v * 0.9 + Vector((k, 0, 0))), noise.noise(v * 0.9 + Vector((0, k, 0))), noise.noise(v * 0.9 + Vector((0, 0, k))))) * amount


def face_uv(q, n, tile):
    """planar uv on whatever side the face looks to"""
    if abs(n.z) > 0.7:
        return (q.x / tile, q.y / tile)
    t = Vector((-n.y, n.x, 0)).normalized()
    return (q.dot(t) / tile, q.z / tile)


def poly(m, pts, tints, strip=None, inside=None):
    """one face, wound away from the point inside"""
    pts = [Vector(p) for p in pts]
    n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
    if inside is not None and n.dot(sum(pts, Vector()) / len(pts) - inside) < 0:
        pts.reverse()
        tints = list(tints)[::-1]
        n = -n
    n.normalize()
    ids = [m.vert(p, t) for p, t in zip(pts, tints)]
    if strip:
        along = (pts[1] - pts[0]).normalized()
        across = n.cross(along)
        lo = min(p.dot(across) for p in pts)
        hi = max(p.dot(across) for p in pts)
        uvs = [(p.dot(along) / K.TILE["gear"], K.stripv(strip, (p.dot(across) - lo) / max(hi - lo, 1e-6))) for p in pts]
    else:
        uvs = [face_uv(p, n, K.TILE[m.mat]) for p in pts]
    m.face(ids, uvs)


def block(p, mat, centre, size, yaw=0.0, tint=1.0, bevel=0.18, part="a", wear=0.08, seed=0.0, strip=None, taper=1.0):
    """a dressed stone: four sides, a chamfer and a top, knocked about a little; open underneath"""
    m = p.m(mat, part)
    centre = Vector(centre)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    rot = Matrix.Rotation(yaw, 3, "Z")
    b = min(bevel, sx * 0.6, sy * 0.6, sz * 0.6)

    def v(x, y, z):
        return jitter(centre + rot @ Vector((x, y, z)), seed, wear)

    corner = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    low = [v(sx * i, sy * j, -sz) for i, j in corner]
    mid = [v(sx * i * taper, sy * j * taper, sz - b) for i, j in corner]
    top = [v((sx * taper - b) * i, (sy * taper - b) * j, sz) for i, j in corner]
    c = tint if isinstance(tint, tuple) else (tint,) * 3
    dark = tuple(k * 0.8 for k in c)
    for i in range(4):
        j = (i + 1) % 4
        poly(m, [low[i], low[j], mid[j], mid[i]], [dark, dark, c, c], strip, centre)
        poly(m, [mid[i], mid[j], top[j], top[i]], [c] * 4, strip, centre)
    poly(m, top, [c] * 4, strip, centre)


def lathe(p, mat, profile, sides, at=(0, 0, 0), tint=1.0, part="a", strip=None, ragged=0.0, seed=0.0):
    """profile: (radius, height) pairs turned round the upright axis"""
    m = p.m(mat, part)
    at = Vector(at)
    rows = []
    for r, z in profile:
        row = []
        for k in range(sides):
            a = TAU * k / sides
            q = at + Vector((math.cos(a) * r, math.sin(a) * r, z))
            if ragged:
                q = jitter(q, seed, ragged)
            c = tint(a, z) if callable(tint) else (tint if isinstance(tint, tuple) else (tint,) * 3)
            row.append(m.vert(q, c))
        rows.append(row)
    run = [0.0]
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        run.append(run[-1] + math.hypot(r1 - r0, z1 - z0))
    widest = max(r for r, _ in profile)
    circ = max(1, round(TAU * widest / K.TILE[mat]))
    for j in range(len(rows) - 1):
        for k in range(sides):
            i = (k + 1) % sides
            face = [rows[j][k], rows[j][i], rows[j + 1][i], rows[j + 1][k]]
            corners = ((k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1))
            if strip:
                uvs = [(u / sides * circ, K.stripv(strip, run[v] / run[-1])) for u, v in corners]
            else:
                uvs = [(u / sides * circ, run[v] / K.TILE[mat]) for u, v in corners]
            m.face(face, uvs)


# ---------------------------------------------------------------- the court

# from the gate, past where he waits, to the stand his sword rested on
TRODDEN = ((0.0, -50.0), (-2.0, -16.0), (1.0, 8.0), (-9.0, 27.0), (-23.0, 44.0))


def path_far(x, y):
    best = 1e9
    for (x0, y0), (x1, y1) in zip(TRODDEN, TRODDEN[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = min(max(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0), 1)
        best = min(best, math.hypot(x - x0 - dx * t, y - y0 - dy * t))
    return best


def floor():
    """flat to walk on: great cut slabs laid in rings. Paler and smoother where he has paced for years and along the
    way from the gate to the shrine, darker to the edge; some slabs broken or sunk and grown with moss, old sword cuts,
    leaves drifted against the kerb"""
    p = K.Piece("Floor")
    r = random.Random(12)

    def tone(x, y):
        rho = math.hypot(x / A, y / B)
        pacing = 1 - K.smooth(0.28, 0.52, rho + 0.09 * noise.noise(Vector((x / 9, y / 9, 1.0))))
        trod = 1 - K.smooth(2.0, 5.5, path_far(x, y) + 1.5 * noise.noise(Vector((x / 5, y / 5, 2.0))))
        worn = max(pacing, trod)
        k = (0.76 + 0.24 * worn) * (1 - 0.3 * K.smooth(0.62, 1.0, rho))
        red = K.smooth(0.5, 1.0, x / A) * max(0.0, noise.noise(Vector((x / 7, y / 11, 8.0))) + 0.3)
        return worn, rho, (k, k * (1 - 0.3 * red), k * (0.99 - 0.04 * worn - 0.3 * red))

    def slab(pts, z, tint, part, bevel=0.16):
        m = p.m("flags", part)
        c = sum(pts, Vector((0, 0, 0))) / len(pts)
        ox, oy = r.random(), r.random()
        top, low = [], []
        for q in pts:
            d = c - q
            here = tint
            if bevel > 0.25 and r.random() < 0.3:
                # moss in the corners of a sunk slab, not over all of it
                here = (tint[0] * 0.7, tint[1] * 0.92, tint[2] * 0.55)
            top.append(m.vert((q + d.normalized() * bevel * 1.5) + UP * z, here))
            low.append(m.vert(q + d.normalized() * 0.04 + UP * (z - 0.08), tuple(v * 0.72 for v in tint)))

        def uv(i):
            return (m.v[i].x / K.TILE["flags"] + ox, m.v[i].y / K.TILE["flags"] + oy)

        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            face = [low[i], low[j], top[j], top[i]]
            m.face(face, [uv(v) for v in face])
        for i in range(1, n - 1):
            face = [top[0], top[i], top[i + 1]]
            m.face(face, [uv(v) for v in face])

    def at(rho, a):
        return Vector((A * rho * math.cos(a), B * rho * math.sin(a), 0))

    # what shows in the joints
    under = p.m("flags", "bed")
    ring = [under.vert(at(1.04, k / 72 * TAU) - UP * 0.11, (0.3, 0.29, 0.24)) for k in range(72)]
    centre = under.vert((0, 0, -0.11), (0.3, 0.29, 0.24))
    for k in range(72):
        under.face([centre, ring[k], ring[(k + 1) % 72]], [(0, 0), (1, 0), (1, 1)])

    rhos = [0.0, 0.085, 0.175, 0.27, 0.355, 0.385, 0.48, 0.575, 0.67, 0.765, 0.86, 0.95, 1.035]
    for band, (r0, r1) in enumerate(zip(rhos, rhos[1:])):
        mid = (r0 + r1) / 2
        length = TAU * mid * (A + B) / 2
        narrow = r1 - r0 < 0.04
        count = 8 if band == 0 else max(8, round(length / (3.6 if narrow else 6.4)))
        a = r.random()
        widths = [r.uniform(0.75, 1.3) for _ in range(count)]
        for w in widths:
            span = TAU * w / sum(widths)
            a0, a1 = a, a + span
            a += span
            am = (a0 + a1) / 2
            c = at(mid, am)
            worn, rho, tint = tone(c.x, c.y)
            v = 1 + r.uniform(-0.07, 0.07)
            tint = tuple(t * v for t in tint)
            if narrow:
                tint = tuple(t * 0.74 for t in tint)
            fate = r.random()
            z, mossy = 0.0, False
            if fate < 0.045 + 0.09 * max(0.0, rho - 0.7) and worn < 0.5:
                z, mossy = -0.045, True
                tint = (tint[0] * 0.7, tint[1] * 0.74, tint[2] * 0.66)
            part = "worn" if worn > 0.55 else "a"
            pts = [at(r0, a0), at(r0, am), at(r0, a1)] if r0 > 0 else [Vector((0, 0, 0))]
            pts = (pts + [at(r1, a1), at(r1, am), at(r1, a0)])[::-1]
            if sum(u.x * q.y - q.x * u.y for u, q in zip(pts, pts[1:] + pts[:1])) < 0:
                pts = pts[::-1]
            if not mossy and r.random() < 0.09 and r0 > 0:
                # split across: two pieces with moss in the break
                k0 = at(r1, a0 + span * r.uniform(0.25, 0.75))
                k1 = at(r0, a0 + span * r.uniform(0.25, 0.75))
                for half in ([at(r0, a0), k1, k0, at(r1, a0)], [k1, at(r0, a1), at(r1, a1), k0]):
                    if sum(u.x * q.y - q.x * u.y for u, q in zip(half, half[1:] + half[:1])) < 0:
                        half = half[::-1]
                    slab(half, -0.02 * r.random(), tint, part, 0.24)
            else:
                slab(pts, z, tint, part, 0.3 if mossy else 0.16)

    # old cuts: thin dark gashes with one pale lip
    cuts = p.m("flags", "cuts")
    for _ in range(46):
        c = at(r.uniform(0.05, 0.6) ** 0.8, r.uniform(0, TAU))
        a = r.uniform(0, TAU)
        d = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(0.8, 3.2)
        s = Vector((-d.y, d.x, 0)).normalized()
        for off, wide, shade in ((0.0, 0.07, 0.48), (0.08, 0.035, 1.02)):
            ids = [cuts.vert(q + UP * 0.014, (shade, shade, shade * 0.95)) for q in
                   (c - d + s * off, c - d * 0.1 + s * (off - wide), c + d + s * off, c + d * 0.1 + s * (off + wide))]
            cuts.face(ids, [(0, 0), (0.1, 0), (0.1, 0.1), (0, 0.1)])

    # leaves drifted against the kerb, thickest in two corners: each a small pointed blade with one edge curled up,
    # in the floor's own picture tinted russet
    leaf = p.m("flags", "drift")
    for _ in range(520):
        a = r.uniform(0, TAU) if r.random() < 0.5 else r.gauss(2.5 if r.random() < 0.5 else 5.5, 0.22)
        c = at(1.0 - abs(r.gauss(0, 0.028)), a) + UP * r.uniform(0.02, 0.07)
        if in_gate(a, -2):
            continue
        t = r.uniform(0, TAU)
        u = Vector((math.cos(t), math.sin(t), 0)) * r.uniform(0.28, 0.52)
        w = Vector((-u.y, u.x, 0)) * r.uniform(0.45, 0.65)
        tint = r.choice(((0.98, 0.55, 0.16), (0.78, 0.36, 0.12), (0.9, 0.7, 0.2), (0.52, 0.3, 0.14)))
        ids = [leaf.vert(q, tint) for q in (c - u, c - w + UP * r.uniform(0, 0.07), c + u, c + w + UP * r.uniform(0.03, 0.14))]
        leaf.face(ids, [(0, 0), (0.05, 0), (0.05, 0.05), (0, 0.05)])
    return p


def edge():
    """the parapet, waist to chest high, with heavy posts and two breaks, and the drum wall that drops to the forest floor"""
    p = K.Piece("Edge")
    r = random.Random(31)
    n = 40
    for k in range(n):
        a0, a1 = k / n * TAU, (k + 1) / n * TAU
        mid = (a0 + a1) / 2
        if in_gate(mid, 1.0):
            continue
        c0, c1 = on_oval(a0, 1.9), on_oval(a1, 1.9)
        d = c1 - c0
        yaw = math.atan2(d.y, d.x)
        c = (c0 + c1) / 2
        broken = noise.noise(Vector((math.cos(mid) * 2.6, math.sin(mid) * 2.6, 1.0)))
        block(p, "stone", c + UP * 0.3, (d.length * 0.99, 3.0, 1.4), yaw, 0.92 + 0.06 * r.uniform(-1, 1), 0.3, "kerb", 0.06, k)
        q = on_oval(mid, 2.3)
        if broken < 0.2:
            block(p, "stone", q + UP * 2.1, (d.length * 1.01, 1.7, 2.4), yaw, 1.0 + 0.07 * r.uniform(-1, 1), 0.16, "wall", 0.07, k)
            block(p, "stone", q + UP * 3.65, (d.length * 1.02, 2.3, 0.75), yaw, 1.1, 0.26, "rail", 0.08, k + 3)
        else:
            along = d.normalized()
            for s, h in ((-1, r.uniform(1.0, 2.4)), (1, r.uniform(0.3, 1.2))):
                block(p, "stone", q + along * s * d.length * 0.3 + UP * (1.0 + h / 2), (d.length * 0.38, 1.7, h), yaw + r.uniform(-0.05, 0.05), 0.85, 0.45, "wall", 0.25, k + s)
            for j in range(3):
                out = on_oval(mid + r.uniform(-0.06, 0.06), 5 + r.uniform(0, 5), GROUND + 0.8)
                block(p, "stone", out, (r.uniform(1.5, 3.0), r.uniform(1.2, 2.4), 1.6), r.uniform(0, 3), 0.7, 0.4, "posts", 0.2, k + j)
        if k % 5 == 2:
            q = on_oval(a0, 2.3)
            y2 = math.atan2(c1.y - c0.y, c1.x - c0.x)
            block(p, "stone", q + UP * 2.7, (2.7, 2.7, 5.4), y2, 0.96, 0.25, "posts", 0.07, k, taper=0.9)
            block(p, "stone", q + UP * 5.75, (3.3, 3.3, 0.8), y2, 1.08, 0.3, "posts", 0.05, k)
            block(p, "stone", q + UP * 6.7, (2.0, 2.0, 1.2), y2 + math.pi / 4, 1.0, 0.1, "posts", 0.05, k, taper=0.2)
    # the drum: wall, string course, buttresses
    m = p.m("stone", "drum")
    levels = [(3.1, 1.3), (3.2, -1.6), (3.8, -1.9), (3.8, -2.7), (3.1, -3.0), (3.4, -9.0), (4.6, GROUND - 0.5)]
    shades = [1.0, 0.85, 1.05, 1.0, 0.7, 0.66, 0.45]
    run = [0.0]
    for (o0, z0), (o1, z1) in zip(levels, levels[1:]):
        run.append(run[-1] + math.hypot(o1 - o0, z1 - z0))
    rows = [[m.vert(on_oval(k / 96 * TAU, o, z), (s, s, s * 0.97)) for k in range(96)] for (o, z), s in zip(levels, shades)]
    around = round(TAU * (A + B) / 2 / K.TILE["stone"])
    for j in range(len(rows) - 1):
        for k in range(96):
            i = (k + 1) % 96
            if in_gate((k + 0.5) / 96 * TAU, -1.5) and j < 2:
                continue
            uvs = [(u / 96 * around, -run[v] / K.TILE["stone"]) for u, v in ((k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j))]
            m.face([rows[j][k], rows[j + 1][k], rows[j + 1][i], rows[j][i]], uvs)
    for k in range(16):
        a = (k + 0.5) / 16 * TAU
        if in_gate(a, 3):
            continue
        q = on_oval(a)
        yaw = math.atan2(q.y / B / B, q.x / A / A) + math.pi / 2
        block(p, "stone", on_oval(a, 4.3, -8.6), (2.8, 3.0, 11.2), yaw, 0.82, 0.5, "drum", 0.1, k, taper=0.62)
    return p


# ---------------------------------------------------------------- the way in

LAND = (-56.0, -82.0, 9.6)   # foot of the stair (y), its head (y), its height


def approach():
    """from a ledge in the trees: a top landing, sixteen broad steps down on a stone causeway, a last landing at the gate"""
    p = K.Piece("Approach")
    r = random.Random(7)
    y0, y1, h = LAND
    steps = 16
    run, rise = (y0 - y1) / steps, h / steps
    for k in range(steps):
        z = rise * (k + 1)
        y = y0 - run * (k + 0.5)
        block(p, "stone", (0, y, z - 0.45), (12.4, run + 0.15, 0.9), 0, 1.04 + 0.09 * r.uniform(-1, 1), 0.14, "steps", 0.05, k)
    for y_a, y_b, w, z, key in ((-48.5, y0, 14.0, 0.0, "foot"), (y1, y1 - 16, 20.0, h, "head")):
        poly(p.m("flags", key), [Vector((-w / 2, y_a, z)), Vector((w / 2, y_a, z)), Vector((w / 2, y_b, z)), Vector((-w / 2, y_b, z))],
             [(0.98,) * 3] * 4, inside=Vector((0, y_a, z - 5)))
    m = p.m("stone", "under")
    low, high = (0.55,) * 3, (0.9,) * 3
    for side in (-1, 1):
        inside = Vector((0, -70, -6))
        x = side * 7.0
        poly(m, [Vector((x, -49, GROUND)), Vector((x, -49, 0.0)), Vector((x, y0, 0.0)), Vector((x, y1, h - 0.4)), Vector((x, y1, GROUND))],
             [low, high, high, high, low], inside=inside)
        x = side * 10.0
        poly(m, [Vector((x, y1, GROUND)), Vector((x, y1, h)), Vector((x, y1 - 16, h)), Vector((x, y1 - 16, GROUND))], [low, high, high, low], inside=Vector((0, -90, -6)))
        poly(m, [Vector((x, y1, GROUND)), Vector((x, y1, h)), Vector((side * 7.0, y1, h)), Vector((side * 7.0, y1, GROUND))], [low, high, high, low], inside=Vector((0, -90, -6)))
        # side walls, stepping with the stair, and their posts
        for k in range(8):
            ya, yb = y0 - (y0 - y1) * k / 8, y0 - (y0 - y1) * (k + 1) / 8
            z = h * (k + 1) / 8
            block(p, "stone", (side * 6.9, (ya + yb) / 2, z + 0.1), (1.4, ya - yb + 0.05, 2.4), 0, 0.94 + 0.07 * r.uniform(-1, 1), 0.3, "walls", 0.07, k + side)
        block(p, "stone", (side * 6.9, -52.5, 1.0), (1.4, 7.0, 2.2), 0, 0.95, 0.3, "walls", 0.07, side)
        for x, y, z, tall in ((6.9, -56.5, 0.0, 4.4), (6.9, -69, 4.8, 4.4), (7.8, -82, h, 5.2), (9.4, -97, h, 3.4)):
            block(p, "stone", (side * x, y, z + tall / 2), (2.0, 2.0, tall), 0, 1.0, 0.25, "walls", 0.07, y)
            block(p, "stone", (side * x, y, z + tall + 0.45), (1.6, 1.6, 0.9), math.pi / 4, 1.06, 0.1, "walls", 0.04, y, taper=0.15)
        block(p, "stone", (side * 9.4, -89.5, h + 0.9), (1.4, 13.0, 1.9), 0, 0.92, 0.3, "walls", 0.08, side * 3)
    poly(m, [Vector((-10.0, y1 - 16, GROUND)), Vector((10.0, y1 - 16, GROUND)), Vector((10.0, y1 - 16, h)), Vector((-10.0, y1 - 16, h))],
         [low, low, high, high], inside=Vector((0, -90, -6)))
    return p


def coals(p, at, radius):
    lathe(p, "glow", [(radius, -0.05), (radius * 0.6, 0.12), (0.05, 0.16)], 7, at, part="fire")


def sconce(p, at, out):
    at, out = Vector(at), Vector(out)
    K.tube(p, [at - out * 1.1 - UP * 0.9, at - out * 0.2 - UP * 0.9, at - UP * 0.25], [0.16, 0.16, 0.18], 6, "iron", "iron", tip=False)
    lathe(p, "gear", [(0.15, -0.45), (0.62, 0.15), (0.7, 0.35), (0.52, 0.3)], 9, at, part="bowl", strip="bronze")
    coals(p, at + UP * 0.2, 0.42)


def gate():
    """two piers at the rim and a pointed arch between them: one arm whole, the other broken off short"""
    p = K.Piece("Gate")
    y = -50.0
    for side in (-1, 1):
        x = side * 9.6
        block(p, "stone", (x, y, 1.2), (5.0, 5.0, 2.4), 0, 0.95, 0.4, "piers", 0.1, side)
        for k in range(4):
            w = 3.8 - k * 0.22
            block(p, "stone", (x, y, 4.3 + k * 3.8), (w, w, 3.85), 0, 1.0 + 0.05 * (k % 2), 0.2, "piers", 0.07, k + side * 2)
        block(p, "stone", (x, y, 18.3), (4.6, 4.6, 1.3), 0, 1.1, 0.35, "piers", 0.08, side * 5)
        top = 1.0 if side < 0 else 0.5
        arm = K.spline([(x, y, 18.6), (x - side * 0.6, y, 23.0), (x - side * 3.6, y, 26.8), (x - side * 7.0, y, 29.0), (0.0, y, 30.2)], 22)
        arm = arm[: max(5, int(22 * top))]
        K.tube(p, arm, lambda t, k=top: 1.35 - 0.6 * t * k, 7, "vein", "arch", mat="stone", ridge=0.16, lobes=4, tip=False, tint=(1.0, 0.97, 0.9), jag=1.0 if side > 0 else 0.0)
        K.tube(p, [q + Vector((-side * 0.2, -1.1, -0.2)) for q in arm], lambda t: 0.22 * (1 - t * 0.5), 6, "bronze", "trim", tint=(0.95, 0.9, 0.8))
        sconce(p, (x - side * 2.6, y - 1.0, 8.4), Vector((-side, -0.3, 0)).normalized())
    return p


def brazier():
    """waist-high bronze bowl on three curved legs, standing on a drum of stone outside the rail"""
    p = K.Piece("Brazier")
    lathe(p, "stone", [(1.6, -3.0), (1.5, 1.6), (1.85, 1.9), (1.7, 2.4), (0.05, 2.45)], 10, tint=0.95)
    for k in range(3):
        a = k / 3 * TAU + 0.4
        d = Vector((math.cos(a), math.sin(a), 0))
        K.tube(p, K.spline([d * 1.3 + UP * 2.4, d * 0.55 + UP * 3.6, d * 0.45 + UP * 4.4, d * 1.05 + UP * 5.2], 8), lambda t: 0.2 - 0.06 * t, 6, "iron", "iron")
    lathe(p, "gear", [(0.3, 4.3), (1.15, 4.75), (1.55, 5.45), (1.7, 5.65), (1.45, 5.7), (0.9, 5.25), (0.05, 5.15)], 12, part="bowl", strip="bronze")
    coals(p, (0, 0, 5.3), 1.1)
    return p


# ---------------------------------------------------------------- what tells his story

def leaf_shape(p, at, h, w, facing, tint, part="emblem"):
    """a flat bronze leaf, pointed, with a raised middle; facing: the way it looks"""
    at, n = Vector(at), Vector(facing).normalized()
    side = UP.cross(n).normalized()
    m = p.m("gear", part)
    rim = [at + UP * h * 0.5, at + side * w * 0.5 + UP * h * 0.08, at + side * w * 0.3 - UP * h * 0.25, at - UP * h * 0.5,
           at - side * w * 0.3 - UP * h * 0.25, at - side * w * 0.5 + UP * h * 0.08]
    mid = at + n * 0.22
    for i in range(6):
        poly(m, [rim[i], rim[(i + 1) % 6], mid], [tint] * 3, "bronze", at - n * 2)


TOWER = Vector((27.0, 66.0, 0.0))


def tower_radius(z):
    return 8.4 - 3.0 * min(1.0, (z - GROUND) / 66.0)


def tower():
    """the warden's watch beacon: round, tapering, its gallery half fallen, the fire bowl cold, his colours still hanging"""
    p = K.Piece("Tower")
    at, rad = TOWER, tower_radius

    def shade(a, z):
        k = 0.95 + 0.12 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, z / 9)))
        k *= 0.7 + 0.3 * K.smooth(GROUND, 6.0, z)
        return (k, k * 0.99, k * 0.94)

    zs = [GROUND - 0.5, -8, -2, 5, 12, 19, 26, 33, 40, 44]
    lathe(p, "stone", [(rad(z) + (1.6 if z < -4 else 0), z) for z in zs], 24, at, shade, "shaft", ragged=0.12)
    for z, o in ((-2, 0.9), (18, 0.75), (44, 1.7)):
        lathe(p, "stone", [(rad(z) - 0.1, z - 0.9), (rad(z) + o, z - 0.2), (rad(z) + o, z + 0.5), (rad(z) - 0.1, z + 0.8)], 24, at, 1.08, "courses")
    # buttress roots carved in stone
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 1.15
        d = Vector((math.cos(a), math.sin(a), 0))
        K.tube(p, K.spline([at + d * rad(16) * 0.96 + UP * 17, at + d * (rad(4) + 0.6) + UP * 4, at + d * (rad(-6) + 2.4) - UP * 7, at + d * (rad(GROUND) + 6.0) + UP * GROUND], 14),
               lambda t: 0.7 + 1.0 * t, 7, "vein", "buttress", mat="stone", ridge=0.14, lobes=3, cap=False, tint=(0.96, 0.95, 0.9))
    # tall dark lights
    for z, a in ((9, -2.2), (25, -1.0), (33, -2.5)):
        n = Vector((math.cos(a), math.sin(a), 0))
        side = UP.cross(n)
        c = at + n * (rad(z) + 0.15) + UP * z
        poly(p.m("gear", "slits"), [c - side * 0.75 - UP * 2.2, c + side * 0.75 - UP * 2.2, c + side * 0.75 + UP * 1.4, c + UP * 2.8, c - side * 0.75 + UP * 1.4],
             [(0.18, 0.16, 0.15)] * 5, "iron", at + UP * z)
        K.tube(p, [c - side * 1.0 - UP * 2.4, c - side * 1.0 + UP * 1.4, c + UP * 3.2 + n * 0.1, c + side * 1.0 + UP * 1.4, c + side * 1.0 - UP * 2.4],
               [0.32] * 5, 6, "vein", "frames", mat="stone", tint=(1.1, 1.08, 1.0))
    # gallery: what is left of it
    for k in range(20):
        a = k / 20 * TAU
        d = Vector((math.cos(a), math.sin(a), 0))
        gone = 0.2 < a % TAU < 1.9
        K.tube(p, [at + d * 5.0 + UP * 42.0, at + d * 6.8 + UP * 44.4, at + d * (8.0 if gone else 9.6) + UP * 45.3], [0.4, 0.34, 0.22], 6, "timber", "gallery", cap=False,
               jag=1.0 if gone else 0.0, tip=False)
        if gone:
            continue
        block(p, "gear", at + d * 8.1 + UP * 45.75, (3.4, 3.1, 0.45), a, 0.9, 0.08, "gallery", 0.1, k, strip="timber")
        if k % 2 == 0:
            K.tube(p, [at + d * 9.5 + UP * 45.8, at + d * 9.6 + UP * 49.0], [0.24, 0.18], 6, "timber", "gallery")
            a1 = a + TAU / 10
            K.tube(p, [at + d * 9.6 + UP * 48.7, at + Vector((math.cos(a1), math.sin(a1), 0)) * 9.6 + UP * (48.7 if not 0.2 < a1 % TAU < 1.9 else 46.0)],
                   [0.17, 0.17], 6, "timber", "gallery", tip=False)
    # crown: the lantern house, four pointed ribs of five still up
    for k in range(5):
        a = k / 5 * TAU + 0.9
        d = Vector((math.cos(a), math.sin(a), 0))
        full = k != 1
        pts = K.spline([at + d * 4.6 + UP * 45, at + d * 4.9 + UP * 51, at + d * 3.4 + UP * 56, at + d * 0.3 + UP * 60.5], 12)
        K.tube(p, pts[: 12 if full else 6], lambda t: 0.85 - 0.5 * t, 7, "vein", "crown", mat="stone", tip=full, jag=0.0 if full else 1.0, tint=(1.04, 1.0, 0.92))
    lathe(p, "gear", [(0.6, 46.0), (1.5, 46.4), (2.9, 48.4), (3.1, 48.9), (2.6, 48.9), (1.6, 47.8), (0.05, 47.6)], 14, at, part="bowl", strip="iron")
    K.tube(p, [at + UP * 60.0, at + UP * 64.5], [0.35, 0.02], 8, "bronze", "trim")
    lathe(p, "gear", [(0.05, 62.2), (0.75, 63.0), (0.05, 63.8)], 8, at, part="trim", strip="bronze")

    # the banner, hung from the gallery on the side the court sees
    face = Vector((-0.42, -0.907, 0)).normalized()
    side = UP.cross(face).normalized()
    top, low, half = 41.0, 13.0, 4.6
    nu, nv = 8, 14
    m = p.m("gear", "banner")

    def cloth(i, j):
        u, v = i / nu - 0.5, j / nv
        z = top + (low - top) * v
        if j == nv:
            z += 3.6 * abs(math.sin(i * 2.1)) - 1.0 + (3.0 if i > 5 else 0)
        out = rad(z) + 1.15 + 0.6 * math.sin(u * 9 + v * 3) * (0.3 + v) + 0.5 * v * v
        return at + face * out + side * u * half * 2 * (1 - 0.08 * v) + UP * z

    ids = {}
    for j in range(nv + 1):
        for i in range(nu + 1):
            k = 1.05 - 0.3 * (j / nv) ** 2 + 0.1 * math.sin(i / nu * 9 + j / nv * 3 + 1.2)
            ids[i, j] = m.vert(cloth(i, j), (k, k, k))
    for j in range(nv):
        for i in range(nu):
            if (i, j) in ((2, 10), (2, 11), (6, 12)):
                continue
            corners = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
            m.face([ids[c] for c in corners], [(b / nv * (top - low) / 8, K.stripv("cloth", a / nu)) for a, b in corners])
    p.two_sided.add("gear_banner")
    K.tube(p, [at + face * (rad(top) + 1.0) - side * 5.6 + UP * top, at + face * (rad(top) + 1.0) + side * 5.6 + UP * top], [0.35, 0.35], 8, "bronze", "trim", tip=False)
    mid = at + face * (rad(30) + 2.6) + UP * 30
    leaf_shape(p, mid, 7.6, 3.6, face, (1.05, 1.0, 0.9))
    for s in (-1, 1):
        leaf_shape(p, mid + side * s * 2.5 - UP * 2.2, 4.0, 1.8, face, (0.9, 0.85, 0.75))
    K.tube(p, [mid - UP * 3.6 + face * 0.1, mid - UP * 7.0], [0.3, 0.1], 6, "bronze", "emblem")
    return p


def post_stone():
    """behind the rail, facing the gate: the stand where his sword used to rest, the empty scabbard still in it"""
    p = K.Piece("PostStone")
    for k, (w, d, h, z) in enumerate(((11, 6, 6.0, 0.0), (8, 4.6, 1.4, 3.7), (5.4, 3.4, 1.2, 5.0))):
        block(p, "stone", (0, 0, z), (w, d, h), 0, 0.95 + 0.06 * k, 0.4, "plinth", 0.08, k)
    for s in (-1, 1):
        K.tube(p, K.spline([(s * 2.2, 0, 5.4), (s * 2.7, 0, 9.5), (s * 1.9, -0.1, 12.4), (s * 0.55, -0.3, 13.2)], 14), lambda t: 0.65 - 0.4 * t, 7, "vein", "cradle", mat="stone",
               ridge=0.12, tint=(1.05, 1.02, 0.95))
    lean = Matrix.Rotation(math.radians(5), 3, "Y")

    def on(h):
        return Vector((0.1, -0.5, 5.4)) + lean @ Vector((0, 0, h))

    K.tube(p, [on(h) for h in (0, 0.5, 2.5, 5.0, 7.6)], [0.12, 0.42, 0.55, 0.6, 0.62], 6, "cloth", "sheath", tip=False, tint=(0.62, 0.66, 0.6))
    for h, w in ((0.5, 0.52), (4.0, 0.66), (7.4, 0.74)):
        K.tube(p, [on(h - 0.25), on(h + 0.3)], [w, w], 8, "bronze", "trim", tip=False)
    leaf_shape(p, on(6.2) + Vector((0, -0.72, 0)), 1.6, 0.75, (0, -1, 0), (1.05, 1.0, 0.9), "trim")
    for s in (-1, 1):
        K.tube(p, K.spline([on(7.4), on(7.0) + Vector((s * 1.6, -0.1, 0)), on(4.6) + Vector((s * 2.0, -0.5, 0)), Vector((s * 2.8, -2.0, 4.4))], 12), [0.1] * 12, 5, "timber", "cord")
    return p


# ---------------------------------------------------------------- the forest and the redroot

def roots(name, seed, high=5.5):
    """redroot cables up the drum, over the rail and back down outside: none reaches the floor. +x is outward, the rim at x 0"""
    p = K.Piece(name)
    r = random.Random(seed)
    for k in range(3):
        y = (k - 1) * 4.0 + r.uniform(-1.5, 1.5)
        top = high * r.uniform(0.65, 1.25) + k * 0.4
        pts = [(13 + r.uniform(-2, 3), y * 1.9, GROUND - 1.0), (6.0, y * 1.3 + r.uniform(-2, 2), -8.0), (5.0, y + r.uniform(-2, 2), -0.5), (4.2, y * 0.7 + r.uniform(-1.5, 1.5), top),
               (2.2, y * 0.5 + r.uniform(-2, 2) + 2.0, top * 0.75), (3.6, y * 0.4 + 4.0, 2.0), (5.5, y * 0.3 + 6.0, -3.0)]
        K.coil(p, pts, r.uniform(0.75, 1.25) - k * 0.12, 0.34, seed + k)
    for k in range(4):
        y = r.uniform(-7, 7)
        base = Vector((r.uniform(3.6, 5.0), y, r.uniform(0.0, 2.5)))
        out = Vector((r.uniform(0.4, 1.6), r.uniform(-1.2, 1.2), r.uniform(2.0, 4.5)))
        K.tube(p, [base, base + out * 0.6 + Vector((0.4, 0, 0)), base + out + Vector((r.uniform(-0.6, 0.6), 0, 0.5))], [0.3, 0.16, 0.01], 5, "vein", "thorns", mat="bark",
               tint=(0.75, 0.42, 0.4))
    return p


def tower_roots():
    """the red has reached the post: heavy cables wound up its east side"""
    p = K.Piece("TowerRoots")
    for k, (start, top, wind, thick) in enumerate(((0.3, 38.0, 1.9, 1.5), (-0.5, 26.0, -1.4, 1.2), (1.1, 47.0, 1.1, 1.05), (0.0, 14.0, -2.2, 0.9))):
        pts = []
        for i in range(8):
            t = i / 7
            a = start + wind * t
            z = GROUND - 1.0 + (top - GROUND + 1.0) * t
            rr = tower_radius(z) + thick * 0.55 + 5.0 * (1 - t) ** 3
            pts.append(TOWER + Vector((math.cos(a) * rr, math.sin(a) * rr, z)))
        K.coil(p, pts, thick, 0.32, 50 + k)
    return p


def ground_outside():
    """the forest floor below the drum: moss and soil to the west, infected crust to the east"""
    p = K.Piece("GroundOutside")
    n, rings = 64, [-2.0, 6.0, 16.0, 30.0, 52.0, 84.0, 125.0]

    def vert(m, k, j, mat):
        a = k / n * TAU
        o = rings[j]
        q = on_oval(a, o, GROUND)
        q.z += (noise.noise(Vector((q.x / 17, q.y / 17, 3.0))) * 2.6 + max(0.0, o - 40) * (0.2 - 0.1 * max(0.0, math.sin(a)))) * (j > 0)
        s = 0.7 + 0.2 * noise.noise(Vector((q.x / 8, q.y / 8, 9.0)))
        return m.vert(q, (s, s, s) if mat == "crust" else (s * 0.9, s, s * 0.82))

    for j in range(len(rings) - 1):
        for k in range(n):
            a = (k + 0.5) / n * TAU
            east = math.cos(a) + 0.25 * noise.noise(Vector((a * 3, j, 1.0))) > 0.55
            mat = "crust" if east else "edge"
            m = p.m(mat)
            ids = [vert(m, k, j, mat), vert(m, k, j + 1, mat), vert(m, (k + 1) % n, j + 1, mat), vert(m, (k + 1) % n, j, mat)]
            m.face(ids, [(m.v[i].x / K.TILE[mat], m.v[i].y / K.TILE[mat]) for i in ids])
    return p


def tree(name, seed, H, R, kind="sick"):
    """Elderwood's tree with the red taken out of it (kind sick keeps its leaf cards; dead is bare)"""
    p = K.tree(name, seed, H, R, 0.0, kind)
    for key in [k for k in p.meshes if k.startswith(("flesh", "growth"))]:
        del p.meshes[key]
    p.beat.clear()
    p.twitch.clear()
    p.opens.clear()
    p.boxes.clear()
    if kind == "sick":
        r = random.Random(seed)
        for tip in p.tips[:: 1]:
            canopy(p, r, tip[0], R * 1.9, 7)
        canopy(p, r, Vector((0, 0, H + 2)), R * 3.4, 16)
    return p


def canopy(p, r, at, size, count):
    """a crown of Elderwood leaf cards: cheap, and what says this forest is not dead"""
    m = p.m("leaf", "crown")
    for _ in range(count):
        c = Vector(at) + Vector((r.gauss(0, 0.6), r.gauss(0, 0.6), r.gauss(0.1, 0.35))) * size
        a = r.uniform(0, TAU)
        side = Vector((math.cos(a), math.sin(a), r.uniform(-0.25, 0.25))).normalized() * size * r.uniform(0.6, 1.0)
        up = Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 1)).normalized() * size * r.uniform(0.45, 0.75)
        k = r.uniform(0.6, 1.0)
        ids = [m.vert(q, (k, k, k)) for q in (c - side - up, c + side - up, c + side + up, c - side + up)]
        m.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)])
    p.two_sided.add("leaf_crown")


def far_tree(seed, H):
    """only ever seen over the drum: a six sided trunk and a few big crowns"""
    p = K.Piece("FarTree")
    r = random.Random(seed)
    K.tube(p, [(0, 0, -1), (0.6, 0.3, H * 0.45), (-0.3, 0.5, H * 0.85)], [2.6, 1.6, 0.6], 6, "vein", "a", mat="bark", tip=False, cap=False)
    for k in range(3):
        a = k * 2.2 + seed
        end = Vector((math.cos(a) * 9, math.sin(a) * 9, H * (0.66 + 0.1 * k)))
        K.tube(p, [(0, 0, H * (0.42 + 0.1 * k)), end], [0.9, 0.2], 4, "vein", "a", mat="bark", cap=False)
        canopy(p, r, end, 5.5, 9)
    canopy(p, r, (0, 0, H), 8.0, 16)
    return p


def far_dead(seed, H):
    """the same from the infected side: a bare, leaning trunk"""
    p = K.Piece("FarDead")
    r = random.Random(seed)
    K.tube(p, [(0, 0, -1), (-1.2, 0.3, H * 0.4), (-0.4, 0.8, H * 0.75), (-2.5, 1.0, H)], [2.4, 1.5, 0.8, 0.02], 6, "vein", "a", mat="bark", cap=False)
    for k in range(5):
        a = k * 2.4 + seed + r.uniform(-0.4, 0.4)
        z = H * (0.38 + 0.1 * k) * r.uniform(0.9, 1.08)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        ln = r.uniform(7, 14)
        start = Vector((-0.7, 0.5, z))
        elbow = start + d * ln * 0.45 + s * r.uniform(-2, 2) + UP * r.uniform(1.5, 5)
        K.tube(p, K.spline([start, elbow, start + d * ln + UP * r.uniform(-1, 4)], 6), lambda t: 0.85 * (1 - t) + 0.05, 4, "vein", "a", mat="bark", cap=False)
        K.tube(p, [elbow, elbow + s * r.uniform(-4, 4) + UP * r.uniform(2, 6)], [0.35, 0.02], 3, "vein", "a", mat="bark", cap=False)
    return p


def ground_roots():
    """redroot lying over the forest floor on the east, coming toward the post"""
    p = K.Piece("GroundRoots")
    r = random.Random(77)
    for k in range(4):
        y = (k - 1.5) * 5
        pts = [(14 + r.uniform(-3, 3), y * 1.6, -1.5), (6, y + r.uniform(-3, 3), 1.6 + r.uniform(0, 1.5)), (-3, y * 0.6 + r.uniform(-3, 3), 0.3), (-11, y * 0.3 + r.uniform(-4, 4), -1.2)]
        K.coil(p, pts, r.uniform(0.6, 1.3), 0.3, 80 + k)
    for k in range(9):
        base = Vector((r.uniform(-9, 11), r.uniform(-12, 12), -0.3))
        out = Vector((r.uniform(-1.5, 0.5), r.uniform(-1, 1), r.uniform(1.5, 5.5)))
        K.tube(p, [base, base + out * 0.6 + Vector((0.5, 0, 0)), base + out], [0.34, 0.18, 0.01], 4, "vein", "thorns", mat="bark", tint=(0.75, 0.4, 0.38))
    return p


def stump(name, seed, h, R):
    """a near trunk with no crown: stands close to the drum and never leans over the floor"""
    p = K.Piece(name)
    r = random.Random(seed)
    K.tube(p, K.spline([(0, 0, -1), (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), h * 0.4), (r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2), h)], 9),
           lambda t: R * (1.45 - 0.45 * min(1, t * 3) - 0.4 * t), 14, "vein", "a", mat="bark", ridge=0.12, lobes=7, tip=False, cap=False, jag=1.0)
    for k in range(5):
        a = k / 5 * TAU + r.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        K.tube(p, K.spline([d * R * 0.6 + UP * R * 1.3, d * R * 1.7 + UP * 0.6, d * R * 3.0 - UP * 0.8], 7), lambda t: R * 0.45 * (1 - t) + 0.08, 8, "vein", "a", mat="bark", cap=False)
    for k in range(3):
        z = h * (0.35 + 0.18 * k)
        a = seed + k * 2.3
        d = Vector((math.cos(a), math.sin(a), 0))
        K.tube(p, [d * R * 0.5 + UP * z, d * (R + 3) + UP * (z + 2.5), d * (R + 5.5) + UP * (z + 2.0 + r.uniform(0, 2))], [R * 0.34, R * 0.18, 0.03], 7, "vein", "a", mat="bark", cap=False)
    return p


def rampart(name, seed, heights, window=False, torn=False):
    """a length of the outer wall, local x along it, its foot at z 0 (the forest floor, 14 under the court). heights:
    the top of each of its three piers"""
    p = K.Piece(name)
    r = random.Random(seed)
    for i, h in enumerate(heights):
        x = (i - 1) * 5.4
        if torn and i == 1:
            h = h * 0.4
        courses = max(2, int(h / 5.2))
        for k in range(courses):
            z = h / courses
            block(p, "stone", (x + r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), z * (k + 0.5) - 0.3), (5.5, 3.6 - 0.25 * k, z + 0.1), r.uniform(-0.03, 0.03),
                  0.62 + 0.05 * k + 0.05 * r.random(), 0.5, "a", 0.22, seed + i * 7 + k)
        # the ragged head
        block(p, "stone", (x + r.uniform(-1.4, 1.4), 0, h + 0.5), (r.uniform(1.6, 3.2), 2.6, r.uniform(1.0, 2.6)), r.uniform(-0.3, 0.3), 0.8, 0.7, "a", 0.3, seed + i)
    if window:
        top = max(heights)
        for s in (-1, 1):
            K.tube(p, K.spline([(s * 3.0, -2.0, top - 13), (s * 3.0, -2.0, top - 8), (s * 1.8, -2.0, top - 4.6), (0.0, -2.0, top - 3.0)], 8), [0.65] * 8, 6, "vein", "trim",
                   mat="stone", tint=(0.95, 0.93, 0.85), cap=False)
        poly(p.m("gear", "slits"), [Vector((-2.6, -1.95, top - 13)), Vector((2.6, -1.95, top - 13)), Vector((2.6, -1.95, top - 8)), Vector((0, -1.95, top - 3.6)), Vector((-2.6, -1.95, top - 8))],
             [(0.12, 0.11, 0.11)] * 5, "iron", Vector((0, 5, top - 8)))
    for j in range(5):
        block(p, "stone", (r.uniform(-8, 8), r.choice((-1, 1)) * r.uniform(2.5, 5), 0.6), (r.uniform(1.6, 3.4), r.uniform(1.4, 2.8), r.uniform(1.0, 2.2)), r.uniform(0, 3), 0.55, 0.5,
              "a", 0.25, j)
    if torn:
        # the red came through here
        for k in range(3):
            x = r.uniform(-2.5, 2.5)
            K.coil(p, [(x * 2, 9, -1), (x, 3, heights[1] * 0.4 + 1 + k), (x * 0.4, -1, heights[1] * 0.55 + k * 2), (x * 1.5 + k, -5, 4), (x * 2.5, -9, -1)], 1.3 - 0.25 * k, 0.3, seed + k)
        for k in range(6):
            base = Vector((r.uniform(-7, 7), r.uniform(-2, 2), r.uniform(2, 12)))
            out = Vector((r.uniform(-3, 3), r.uniform(-4, 1), r.uniform(3, 8)))
            K.tube(p, [base, base + out * 0.55 + Vector((0.6, 0, 0)), base + out], [0.45, 0.24, 0.02], 4, "vein", "thorns", mat="bark", tint=(0.8, 0.36, 0.34))
    return p


def thicket(name, seed, high, red=False):
    """undergrowth and young trunks between the tree feet, nothing but cards and thin stems"""
    p = K.Piece(name)
    r = random.Random(seed)
    for k in range(6):
        x, y = r.uniform(-10, 10), r.uniform(-4, 4)
        h = high * r.uniform(0.6, 1.0)
        K.tube(p, [(x, y, -1), (x + r.uniform(-1.5, 1.5), y, h * 0.6), (x + r.uniform(-2.5, 2.5), y + r.uniform(-1, 1), h)], [0.6, 0.35, 0.05], 4, "vein", "a", mat="bark",
               cap=False, tint=(0.8, 0.4, 0.38) if red else (1, 1, 1))
    if red:
        m = p.m("leaf", "leaves_dry")
    else:
        m = p.m("leaf", "crown")
    for k in range(26):
        c = Vector((r.uniform(-11, 11), r.uniform(-5, 5), r.uniform(1.0, high * 0.92)))
        a = r.uniform(0, TAU)
        side = Vector((math.cos(a), math.sin(a), r.uniform(-0.2, 0.2))).normalized() * r.uniform(3.0, 5.0)
        up = Vector((r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), 1)).normalized() * r.uniform(2.2, 3.6)
        s = r.uniform(0.45, 0.8)
        tint = (s * 0.5, s * 0.22, s * 0.2) if red else (s, s, s)
        ids = [m.vert(q, tint) for q in (c - side - up, c + side - up, c + side + up, c - side + up)]
        m.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)])
    p.two_sided.add("leaf_leaves_dry" if red else "leaf_crown")
    return p


def far_ruin(name, seed, h, arch):
    """only a shape in the mist: a broken round tower, or the arm of a great arch"""
    p = K.Piece(name)
    r = random.Random(seed)
    grey = (0.75, 0.8, 0.82)
    lathe(p, "stone", [(7.5, -1), (6.2, h * 0.3), (6.6, h * 0.34), (5.6, h * 0.36), (5.0, h * 0.8), (6.0, h * 0.82), (4.6, h * 0.86)], 9, tint=grey)
    for k in range(3):
        a = k * 2.2 + seed
        block(p, "stone", (math.cos(a) * 3.2, math.sin(a) * 3.2, h * 0.86 + r.uniform(1, 4)), (3.0, 2.0, r.uniform(4, 9)), a, 0.75, 1.0, "a", 0.3, k)
    if arch:
        K.tube(p, K.spline([(4, 0, h * 0.34), (12, 0, h * 0.56), (21, 0, h * 0.6), (27, 0, h * 0.5)], 10), lambda t: 2.4 - 1.4 * t, 6, "vein", "a", mat="stone", tint=grey)
        block(p, "stone", (31, 0, h * 0.18), (6, 5, h * 0.38), 0, 0.75, 0.8, "a", 0.3, 9)
    return p


def build_all():
    pieces = [floor(), edge(), approach(), gate(), brazier(), tower(), post_stone(), tower_roots(), ground_outside(),
              roots("RootsA", 61, 5.5), roots("RootsB", 67, 7.5),
              tree("ElderA", 92, 52.0, 3.6), tree("ElderB", 97, 40.0, 2.8), tree("DeadRed", 95, 38.0, 2.8, "dead"), stump("Stump", 8, 30.0, 2.6), far_tree(5, 46.0), far_dead(9, 44.0), ground_roots(),
              rampart("RampartA", 3, (25.0, 30.0, 21.0), window=True), rampart("RampartB", 4, (21.0, 17.0, 23.0)), rampart("RampartLow", 5, (13.0, 10.0, 14.0)),
              rampart("RampartTorn", 6, (26.0, 20.0, 16.0), torn=True), thicket("Thicket", 8, 22.0), thicket("ThicketRed", 9, 20.0, red=True),
              far_ruin("FarRuinA", 2, 46.0, False), far_ruin("FarRuinB", 5, 40.0, True)]
    for p in pieces:
        # built to size: only the trees and the roots are thinned, and nothing below the floor is waste here
        p.buried = False
        p.keep = 0.13 if p.name == "GroundRoots" else 0.14 if p.name.startswith(("Elder", "Dead")) else 0.4 if p.name.startswith(("Stump", "Roots", "TowerRoots", "GroundRoots", "RampartTorn")) else 1.0
    return {p.name: p for p in pieces}
