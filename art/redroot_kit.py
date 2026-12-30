"""Redroot's kit: the infected forest's ground, growth, trees, rib arches, nests, sacs, the Heart and the camp's remains.
Loaded by art/redroot_scene.py, which lays the sample out, renders it and writes the FBX and the data file.
Built in studs, z up, each piece's origin on the ground. A piece's +y points to the Heart.

Five texture sets (art/redroot_tex.py): edge, crust, flesh tile in both directions, growth and props are sheets of
strips that tile in u. Bark and leaf cards are Elderwood's own, already in the game."""

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

TAU = math.tau
UP = Vector((0, 0, 1))
WINE = (140 / 255, 47 / 255, 58 / 255)

# v ranges in the two sheets (Blender's v, 1 at the top of the picture)
STRIP = {"vein": (0.515, 0.985), "sac": (0.015, 0.485), "bone": (0.705, 0.995), "canvas": (0.455, 0.695),
         "straw": (0.255, 0.445), "steel": (0.125, 0.245), "wood": (0.005, 0.115)}
# studs covered by one width of each set
TILE = {"ember": 1.0, "edge": 12.0, "crust": 12.0, "flesh": 11.0, "growth": 9.0, "props": 8.0, "bark": 6.0, "leaf": 1.0, "glow": 1.0}
SHEET = {"vein": "growth", "sac": "growth", "bone": "props", "canvas": "props", "straw": "props", "steel": "props", "wood": "props"}


class Mesh:
    def __init__(self, mat):
        self.mat = mat
        self.v, self.f, self.uv, self.tint = [], [], [], []

    def vert(self, p, tint=(1, 1, 1)):
        self.v.append(Vector(p))
        self.tint.append(tint)
        return len(self.v) - 1

    def face(self, idx, uvs):
        if len(set(idx)) < 3:
            return
        self.f.append(list(idx))
        self.uv.append(list(uvs))


class Piece:
    def __init__(self, name):
        self.name = name
        self.meshes = {}
        self.boxes = []       # collision: (centre, size, yaw)
        self.opens = {}       # mesh key -> (hinge point, axis, degrees)
        self.beat = set()
        self.twitch = set()
        self.tears = set()
        self.solid = False    # whether the drawn mesh itself may collide
        self.two_sided = set()

    def m(self, mat, part="a"):
        key = f"{mat}_{part}"
        if key not in self.meshes:
            self.meshes[key] = Mesh(mat)
        return self.meshes[key]

    def box(self, centre, size, yaw=0.0):
        self.boxes.append((tuple(centre), tuple(size), yaw))


# ---------------------------------------------------------------- basics

def spline(pts, n):
    """Catmull-Rom through pts, n points"""
    pts = [Vector(p) for p in pts]
    ext = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(pts) - 1)
        k = min(int(t), len(pts) - 2)
        u = t - k
        p0, p1, p2, p3 = ext[k:k + 4]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u**3))
    return out


def frames(pts):
    ts = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    a = UP - ts[0] * ts[0].dot(UP)
    a = a.normalized() if a.length > 0.05 else ts[0].orthogonal().normalized()
    out = []
    for i, t in enumerate(ts):
        if i:
            a = ts[i - 1].rotation_difference(t) @ a
        a = (a - t * a.dot(t)).normalized()
        out.append((t, a, t.cross(a).normalized()))
    return out


def stripv(strip, w):
    lo, hi = STRIP[strip]
    return lo + (hi - lo) * w


def tube(p, pts, radii, sides=8, strip="vein", part="a", mat=None, flat=1.0, ridge=0.0, lobes=3, twist=0.0, tip=True,
         tint=(1, 1, 1), tint_end=None, u0=None, cap=True, shade=None, jag=0.0, red=None):
    """A tube along pts. radii: list or f(t). flat < 1 squashes it toward the ground (world z)."""
    mat = mat or SHEET[strip]
    m = p.m(mat, part)
    pts = [Vector(q) for q in pts]
    n = len(pts)
    rs = [radii(i / (n - 1)) if callable(radii) else radii[min(i, len(radii) - 1)] for i in range(n)]
    fr = frames(pts)
    length = [0.0]
    for i in range(1, n):
        length.append(length[-1] + (pts[i] - pts[i - 1]).length)
    if mat == "growth" and strip in ("vein", "sac") and max(rs) > 0.3 and part not in ("egg", "drip"):
        cable(p, pts, rs, part, tint, red)
        return rs
    if mat == "growth" and strip == "vein" and max(rs) > 0.28 and sides >= 5:
        sides, ridge, lobes = max(sides, 8), 0.27, 3
        twist = min(0.6, 0.85 * (n - 1) / max(length[-1], 0.1)) * (1 if int(abs(pts[0].x * 7 + pts[0].y * 3)) % 2 else -1)
    u0 = (pts[0].x * 0.37 + pts[0].y * 0.11) % 1 if u0 is None else u0
    tiled = mat in ("growth", "props", "gear")
    rings = []
    last = n - 1 if tip else n
    for i in range(last):
        t, a, b = fr[i]
        tt = i / (n - 1)
        col = tint if tint_end is None else tuple(c0 + (c1 - c0) * tt for c0, c1 in zip(tint, tint_end))
        ring = []
        for k in range(sides):
            th = k / sides * TAU
            rr = rs[i] * (1 + ridge * math.cos(th * lobes + twist * length[i]))
            d = a * math.cos(th) + b * math.sin(th)
            off = d * rr
            off.z *= flat
            c = col
            if shade:
                c = tuple(u * v for u, v in zip(col, shade(tt, th)))
            if jag and i == last - 1:
                off += t * rs[i] * jag * (0.2 + 2.2 * abs(math.sin(k * 2.7 + pts[0].x)) ** 3)
            ring.append(m.vert(pts[i] + off, c))
        rings.append(ring)

    def uv(i, k):
        if tiled:
            w = abs(2 * k / sides - 1)
            return (u0 + length[i] / TILE[mat], stripv(strip, w))
        circ = max(1, round(TAU * rs[0] / TILE[mat]))
        return (k / sides * circ, length[i] / TILE[mat])

    for i in range(len(rings) - 1):
        for k in range(sides):
            j = (k + 1) % sides
            m.face([rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]], [uv(i, k), uv(i, k + 1), uv(i + 1, k + 1), uv(i + 1, k)])
    if tip:
        apex = m.vert(pts[-1], tint if tint_end is None else tint_end)
        for k in range(sides):
            j = (k + 1) % sides
            m.face([rings[-1][k], rings[-1][j], apex], [uv(last - 1, k), uv(last - 1, k + 1), uv(n - 1, k)])
    elif cap:
        c = m.vert(pts[-1] + fr[-1][0] * rs[-1] * (-0.5 if jag else 0.35), (0.22, 0.13, 0.11) if jag else col)
        for k in range(sides):
            j = (k + 1) % sides
            m.face([rings[-1][k], rings[-1][j], c], [uv(n - 1, k), uv(n - 1, k + 1), uv(n - 1, k)])
    if cap:
        c = m.vert(pts[0] - fr[0][0] * rs[0] * 0.3, tint)
        for k in range(sides):
            j = (k + 1) % sides
            m.face([rings[0][j], rings[0][k], c], [uv(0, k + 1), uv(0, k), uv(0, k)])
    return rs


def along(pts, rs, step):
    """the path and its radii again, evenly, about step studs apart"""
    length = [0.0]
    for a, b in zip(pts, pts[1:]):
        length.append(length[-1] + (b - a).length)
    n = max(5, int(length[-1] / step) + 1)
    out, rad, at, i = [], [], [], 0
    for k in range(n):
        d = length[-1] * k / (n - 1)
        while i < len(pts) - 2 and length[i + 1] < d:
            i += 1
        u = (d - length[i]) / max(length[i + 1] - length[i], 1e-6)
        out.append(pts[i].lerp(pts[i + 1], u))
        rad.append(rs[i] + (rs[i + 1] - rs[i]) * u)
        at.append(d)
    return out, rad, at


def cable(p, pts, rs, part, tint=(1, 1, 1), red=None):
    """several twisted fibrous strands of different thickness with knots and lifting bark, splitting at both ends into
    fine roots that go into the ground. red: f(t) 0..1, how strongly a core glows between the strands"""
    big = max(rs)
    q, rad, at = along(pts, rs, max(1.15, big * 1.7))
    n = len(q)
    fr = frames(q)
    r = random.Random(int(abs(q[0].x * 91 + q[0].y * 37 + q[-1].z * 13 + big * 101)))
    count = 3 if big > 0.6 else 2
    hand = r.choice((-1, 1))
    wind = min(0.65, 1.0 / max(at[-1] / (n - 1), 0.1) * 0.75) * hand
    sides = 4
    if red:
        core = [w * 0.42 for w in rad]
        tube(p, q, core, 3, "vein", part + "core", tint=(1.5, 0.3, 0.22), tip=True, cap=False)
    for k in range(count):
        share = ((0.68, 0.5, 0.38) if count == 3 else (0.72, 0.52))[k] * r.uniform(0.85, 1.15)
        off = (0.4, 0.62, 0.7, 0.72)[k]
        phase = k / count * TAU + r.uniform(-0.3, 0.3)
        path, wide = [], []
        for i in range(n):
            t_, a, b = fr[i]
            ang = phase + wind * at[i]
            loose = off * (1 + 0.35 * noise.noise(Vector((at[i] * 0.45, k * 3.1, big))))
            path.append(q[i] + (a * math.cos(ang) + b * math.sin(ang)) * rad[i] * loose)
            knot = 1 + 0.55 * max(0.0, noise.noise(Vector((at[i] * 0.8, k * 7.7, big * 2))) - 0.2)
            wide.append(max(0.02, rad[i] * share * knot))
        # both ends leave the braid, thin out and dive
        for end, inward in ((0, 1), (-1, -1)):
            here = path[end]
            d = (here - path[end + inward]).normalized()
            a = phase * 2.3 + end + k
            stray = Vector((math.cos(a), math.sin(a), 0))
            reach = big * r.uniform(1.1, 2.4)
            mid = here + (d * 0.7 + stray * 0.6) * reach * 0.6 - UP * big * 0.35
            tail = here + (d * 0.8 + stray * 1.1) * reach - UP * big * r.uniform(1.0, 1.7)
            extra, ew = [mid, tail], [wide[end] * 0.45, 0.012]
            if end == 0:
                path, wide = extra[::-1] + path, ew[::-1] + wide
            else:
                path, wide = path + extra, wide + ew
        woody = k % 2 == 0
        tube(p, path, wide, sides if k < 2 else 3, "vein", part, mat="bark" if woody else "growth",
             tint=tuple(c * w for c, w in zip(tint, (0.82, 0.58, 0.54) if woody else (0.64, 0.5, 0.48))), cap=False)
    # flakes of bark standing off it
    if big > 0.45:
        m = p.m("bark", part)
        for i in range(1, n - 1, 3):
            t_, a, b = fr[i]
            ang = r.uniform(0, TAU)
            out = a * math.cos(ang) + b * math.sin(ang)
            side = out.cross(t_).normalized() * rad[i] * r.uniform(0.18, 0.32)
            base = q[i] + out * rad[i] * 0.82
            tipp = base + t_ * rad[i] * r.uniform(0.6, 1.3) + out * rad[i] * r.uniform(0.25, 0.55)
            ids = [m.vert(base - side, (0.6, 0.42, 0.38)), m.vert(base + side, (0.6, 0.42, 0.38)), m.vert(tipp, (0.9, 0.72, 0.6))]
            m.face(ids, [(0, 0), (0.1, 0), (0.05, 0.2)])
            back = [m.vert(m.v[i_], (0.5, 0.36, 0.32)) for i_ in ids[::-1]]
            m.face(back, [(0.05, 0.2), (0.1, 0), (0, 0)])


def grid(m, pos, nu, nv, uv, wrap=False, tint=(1, 1, 1), flip=False):
    """a surface pos(i, j) with i in 0..nu (round if wrap) and j in 0..nv; uv(i, j)"""
    cols = nu if wrap else nu + 1
    ids = [[m.vert(pos(i, j), tint(i, j) if callable(tint) else tint) for i in range(cols)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            k = (i + 1) % cols if wrap else i + 1
            idx = [ids[j][i], ids[j][k], ids[j + 1][k], ids[j + 1][i]]
            uvs = [uv(i, j), uv(i + 1, j), uv(i + 1, j + 1), uv(i, j + 1)]
            if flip:
                idx, uvs = idx[::-1], uvs[::-1]
            m.face(idx, uvs)
    return ids


def angdiff(a, b):
    return math.atan2(math.sin(a - b), math.cos(a - b))


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- flesh

def mound(p, at, R, H, seed, folds=7, part="a", ns=None, nt=None, squash=1.0, yaw=0.0, lean=(0, 0)):
    """A swelling of flesh pushing out of the ground: creases drawn together at the crown, a roll of skin at its foot."""
    r = random.Random(seed)
    m = p.m("flesh", part)
    at = Vector(at)
    ns = ns or max(20, int(R * 7))
    nt = nt or max(9, int(R * 2.6))
    crease = [(r.uniform(0, TAU), r.uniform(-1.1, 1.1), r.uniform(0.07, 0.17), r.uniform(0.55, 1.0)) for _ in range(folds)]
    swell = [(r.uniform(0, TAU), r.uniform(0.3, 0.75), r.uniform(0.18, 0.34), r.uniform(0.25, 0.4)) for _ in range(3)]
    off = Vector((seed * 1.7, seed * 0.9, seed * 2.3))
    ts = [1.18 * ((j + 1) / (nt + 1)) for j in range(nt + 1)]
    rot = Matrix.Rotation(yaw, 3, "Z")

    def pos(i, j):
        a = i / ns * TAU
        t = ts[j]
        base = R * (1 + 0.22 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, 0)) + off))
        rr = base * min(t, 1.0) ** 0.85 + max(t - 1, 0) * R * 0.9
        z = H * max(0.0, 1 - min(t, 1.0) ** 2.3) ** 0.75
        c = 0.0
        for a0, tw, w, deep in crease:
            d = angdiff(a, a0 + tw * t * t)
            c = max(c, deep * math.exp(-(d / (w * (0.5 + t))) ** 2))
        fade = smooth(0.05, 0.3, t) * (1 - smooth(0.9, 1.15, t))
        bulge = sum(s * math.exp(-((angdiff(a, sa) / sw) ** 2) - ((t - st) / 0.2) ** 2) for sa, st, sw, s in swell)
        roll = 0.13 * math.exp(-((t - 0.93) / 0.07) ** 2) - 0.07 * math.exp(-((t - 0.8) / 0.045) ** 2)
        grow = 1 + bulge - 0.3 * c * fade + 0.06 * noise.noise(Vector((a * 2.0, t * 5, 0)) + off)
        rr *= grow
        z = z * grow + H * roll * (0.7 + 0.3 * math.sin(a * 5 + seed))
        if t > 1:
            z = max(z, 0) - (t - 1) * 2.2
        v = Vector((math.cos(a) * rr, math.sin(a) * rr * squash, z))
        v.x += lean[0] * (z / max(H, 0.1)) ** 2
        v.y += lean[1] * (z / max(H, 0.1)) ** 2
        return at + rot @ v

    circ = max(2, round(TAU * R * 0.8 / TILE["flesh"]))
    arc = (R + H) * 1.1 / TILE["flesh"]
    u0 = r.random()

    def uv(i, j):
        return (u0 + i / ns * circ, -ts[min(j, nt)] * arc)

    def shade(i, j):
        a = i / ns * TAU
        t = ts[j]
        c = max(deep * math.exp(-(angdiff(a, a0 + tw * t * t) / (w * (0.5 + t))) ** 2) for a0, tw, w, deep in crease)
        k = 1 - 0.4 * c * smooth(0.05, 0.3, t) - 0.25 * math.exp(-((t - 0.8) / 0.06) ** 2)
        return (k, k, k)

    ids = grid(m, pos, ns, nt, uv, wrap=True, tint=shade, flip=True)
    if R > 1.2:
        for k in range(3):
            i0 = int((k / 3 + r.uniform(0, 0.2)) * ns) % ns
            path = [pos((i0 + int(2.5 * math.sin(j * 1.1 + k))) % ns, j) * 1.0 for j in range(0, nt + 1)]
            path = [at + (q - at) * 1.04 + UP * R * 0.03 for q in path]
            tube(p, path, lambda t: min(0.29, R * 0.075) * (0.45 + 0.55 * t) + 0.02, 4, "vein", part + "roots", tint=(0.6, 0.46, 0.44), cap=False)
    top = m.vert(at + rot @ Vector((lean[0], lean[1], H * 1.02)), (0.8, 0.8, 0.8))
    for i in range(ns):
        k = (i + 1) % ns
        m.face([ids[0][i], ids[0][k], top], [uv(i, 0), uv(i + 1, 0), (u0 + (i + 0.5) / ns * circ, 0)])


def coil(p, pts, r0, r1, seed=0, part="a", sides=12, step=0.28, pleat=1.25, strip="vein", tint=(1, 1, 1), red=None):
    """a thick root heaving along pts, knotted, thinning from r0 to r1"""
    length = sum((Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:]))
    q = spline(pts, max(8, int(length / 0.7)))
    tube(p, q, lambda t: (r0 + (r1 - r0) * t) * (1 + 0.18 * noise.noise(Vector((t * length * 0.6, seed * 2.0, 0)))), 8, "vein", part, tint=tint, red=red)


def vein(p, pts, r0, seed=0, part="a", sides=7, forks=3, flat=0.75, keep=None, step=0.75, lift=0.35, mat_strip="vein",
         occupied=None, depth=0, ground=lambda x, y: 0.0):
    """A thick vein lying in the ground along pts, forking like a river into thinner arms that sink away. It never
    crosses or rejoins another arm of the same network."""
    r = random.Random(seed)
    occupied = [] if occupied is None else occupied
    length = sum((Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:]))
    n = max(6, int(length / step))
    q = spline(pts, n)
    path, rads = [], []
    for i, c in enumerate(q):
        t = i / (n - 1)
        rr = (r0 * (1 - t) ** 0.75 + 0.05) * (1 + 0.32 * noise.noise(Vector((i * 0.42, seed * 1.7, 0))))
        side = Vector((-(q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).y, (q[min(i + 1, n - 1)] - q[max(i - 1, 0)]).x, 0)).normalized()
        c = c + side * math.sin(i * 0.9 + seed) * rr * 0.45
        hump = 0.55 * max(0.0, math.sin(i * 0.47 + seed * 2.1)) ** 3
        z = ground(c.x, c.y) + rr * (lift + hump * (1 - t)) - 0.04
        c = Vector((c.x, c.y, z))
        if i > 3 and any((c.xy - o).length < rr + orr + 0.15 for o, orr in occupied):
            break
        path.append(c)
        rads.append(rr)
    if len(path) < 4:
        return
    rads[-1] = min(rads[-1], 0.08)
    path[-1].z -= 0.15
    tube(p, path, rads, sides if r0 > 0.3 else 5, mat_strip, part, flat=flat, ridge=0.1, lobes=3, twist=1.3)
    occupied += [(c.xy.copy(), rr) for c, rr in zip(path, rads)]
    if depth >= 2:
        return
    side = r.choice((-1, 1))
    for k in range(forks):
        i = int(len(path) * (0.12 + 0.68 * (k + r.uniform(0, 0.6)) / forks))
        if i >= len(path) - 2:
            continue
        base, rr = path[i], rads[i]
        d = (path[i + 1] - path[i - 1]).normalized()
        side = -side
        ang = side * r.uniform(0.6, 1.0)
        d2 = Matrix.Rotation(ang, 3, "Z") @ Vector((d.x, d.y, 0)).normalized()
        d3 = Matrix.Rotation(ang * 0.55, 3, "Z") @ Vector((d.x, d.y, 0)).normalized()
        ln = (length - i * step) * r.uniform(0.5, 0.8)
        start = base + d2 * rr * 0.6
        far = [base - d * 0.1, start + d2 * ln * 0.25, start + d2 * ln * 0.25 + d3 * ln * 0.75]
        # the first steps leave the parent, which must not count as a crossing
        mine = [(o, orr) for o, orr in occupied if (o - base.xy).length > rr * 3 + 1.2]
        before = len(mine)
        vein(p, far, rr * r.uniform(0.6, 0.72), seed * 7 + k + 1, part, sides - 1, max(1, forks - 1), flat, keep, step * 0.85,
             lift, mat_strip, mine, depth + 1, ground)
        occupied += mine[before:]


def climb(p, at, radius, height, seed, r0=0.55, part="veins", count=4, lean=None):
    """veins climbing a trunk: each starts thick in the ground, wraps up and forks to nothing"""
    r = random.Random(seed)
    at = Vector(at)
    for k in range(count):
        a = k / count * TAU + r.uniform(-0.4, 0.4)
        top = height * r.uniform(0.55, 1.0)
        turn = r.uniform(-1.4, 1.4)

        def point(t, a=a, turn=turn, top=top, k=k):
            z = -0.6 + (top + 0.6) * t
            ang = a + turn * t + 0.12 * math.sin(t * 13 + k)
            c = lean(z) if lean else Vector((0, 0))
            rr = radius(z) * (1.02 + 1.6 * max(0.0, 1 - z / 2.2) ** 2)
            return Vector((at.x + c.x + math.cos(ang) * rr, at.y + c.y + math.sin(ang) * rr, at.z + z))

        pts = [point(i / 30) for i in range(31)]
        tube(p, pts, lambda t: r0 * (1 - t) ** 0.8 + 0.04, 7, "vein", part, ridge=0.1, twist=1.6)
        for j in range(3):
            t0 = r.uniform(0.12, 0.7)
            sg = r.choice((-1, 1))
            rise = r.uniform(0.12, 0.25)
            arm = [point(t0)]
            for i in range(1, 9):
                u = i / 8
                z = -0.6 + (top + 0.6) * (t0 + rise * u)
                ang = a + turn * (t0 + rise * u) + sg * 1.1 * u ** 0.7
                c = lean(z) if lean else Vector((0, 0))
                rr = radius(z) * (1.02 + 1.6 * max(0.0, 1 - z / 2.2) ** 2)
                arm.append(Vector((at.x + c.x + math.cos(ang) * rr, at.y + c.y + math.sin(ang) * rr, at.z + z)))
            base = r0 * (1 - t0) ** 0.8 * 0.65
            tube(p, arm, lambda t, b=base: b * (1 - t) + 0.03, 5, "vein", part)


# ---------------------------------------------------------------- pieces

def strand(p, a, b, sag, r0, part, strip="sac", tint=(0.9, 0.66, 0.66), n=7):
    """a stretched thread of membrane, thick where it holds"""
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / (n - 1)) - UP * sag * 4 * (i / (n - 1)) * (1 - i / (n - 1)) for i in range(n)]
    tube(p, pts, lambda t: min(r0, 0.28) * (0.2 + 0.8 * (abs(t - 0.5) * 2) ** 2.2), 3, strip, part, tint=tint, tip=False, cap=False)


def petal(p, part, at, rot, a, rim_r, rim_z, length, width, curl, thick, tint):
    """one leathery valve of a burst husk: leaves the rim upward, curls outward, ends in a point; two faces"""
    out = Vector((math.cos(a), math.sin(a), 0))
    side = UP.cross(out)
    spine = [Vector((out.x * rim_r, out.y * rim_r, rim_z))]
    steps = 4
    for j in range(1, steps + 1):
        t = j / steps
        lean = -0.28 + curl * t ** 1.5
        spine.append(spine[-1] + (UP * math.cos(lean) + out * math.sin(lean)) * length / steps)

    def pos(i, j, inner):
        t = j / steps
        x = i - 1
        w = width * (1 - t ** 1.7) * (1 + 0.16 * noise.noise(Vector((t * 4.0, a * 3.0, x)))) + 0.012
        lean = -0.28 + curl * t ** 1.5
        normal = out * math.cos(lean) - UP * math.sin(lean)
        q = spine[j] + side * x * w * 0.5 - normal * (abs(x) ** 2 * w * 0.16 + (thick * (1 - t) + 0.008 if inner else 0))
        return at + rot @ q

    for inner in (False, True):
        m = p.m("growth", part)

        def shade(i, j, inner=inner):
            t = j / steps
            edge = abs(i - 1)
            if inner:
                deep = (1 - t) ** 2
                return (0.16 + 0.55 * deep, 0.08 + 0.02 * deep, 0.08 + 0.01 * deep)
            k = 0.62 + 0.45 * t + 0.25 * edge * t
            return (k * tint[0], k * tint[1], k * tint[2])

        grid(m, lambda i, j, inner=inner: pos(i, j, inner), 2, steps,
             lambda i, j: (j / steps * length / TILE["growth"] * 1.6 + a, stripv("sac", i / 2)), tint=shade, flip=inner)
    return [at + rot @ (spine[2] + side * s * width * 0.45) for s in (-1, 1)]


def pod(p, at, R, H, seed, part="egg", tilt=None, tint=(1, 1, 1), opens=True, mouth=None, halves=False, hang=False):
    """a burst seed head, like an old lotus or poppy: a woody ribbed cup with a dark hollow, its crown split into uneven
    leathery valves curled outward, threads of sinew still holding between them. halves: every valve its own part, hinged"""
    r = random.Random(seed)
    at = Vector(at)
    rot = tilt or Matrix()
    count = r.choice((4, 5, 5, 6)) if R > 0.55 else 4
    cup = H * 0.56
    ribs = r.randint(7, 9)

    def radius(u, a):
        base = R * (0.42 + 0.62 * math.sin(min(u, 1.0) * math.pi * 0.66))
        return base * (1 + 0.075 * abs(math.cos(a * ribs / 2)) ** 0.4 * math.sin(math.pi * min(u, 1)) + 0.07 * noise.noise(Vector((math.cos(a), math.sin(a), u * 2 + seed))))

    ns = max(8, int(8 + R * 3))
    nt = 4 if R > 0.55 else 3

    def wall(mat, key, u0, u1, rows, k, inner, shade):
        m = p.m(mat, key)

        def pos(i, j):
            a = i / ns * TAU
            u = u0 + (u1 - u0) * j / rows
            rr = radius(u, a) * k
            return at + rot @ Vector((math.cos(a) * rr, math.sin(a) * rr, cup * u + (0.0 if k == 1 else H * 0.05)))

        if mat == "bark":
            uv = lambda i, j: (i / ns * 2, (u0 + (u1 - u0) * j / rows) * H / 6)
        else:
            uv = lambda i, j: ((u0 + (u1 - u0) * j / rows) * H / TILE["growth"] * 1.8 + seed * 0.1, stripv("sac", abs(2 * i / ns - 1)))
        grid(m, pos, ns, rows, uv, wrap=True, tint=shade, flip=inner)

    foot = 0.45
    wall("bark", part, 0.0, foot, max(2, nt // 2), 1.0, False, lambda i, j: (0.62 * tint[0], 0.46 * tint[1], 0.42 * tint[2]))
    wall("growth", part, foot, 1.0, max(2, nt - nt // 2), 1.0, False, lambda i, j: (0.66 * tint[0], 0.48 * tint[1], 0.46 * tint[2]))
    wall("growth", part, 0.06, 1.0, 2, 0.86, True, lambda i, j: (max(0.06, 0.6 - 0.6 * j / 3), 0.04, 0.035))
    # closed underneath and at the floor of the hollow
    for z, k, up, col, key in ((0.0, 1.0, False, (0.3, 0.2, 0.18), "bark"), (0.06, 0.86, True, (0.66, 0.07, 0.05), "growth")):
        m = p.m(key, part)
        centre = m.vert(at + rot @ Vector((0, 0, cup * z + (0 if not up else H * 0.05) - (R * 0.08 if not up else 0))), col)
        ring = [m.vert(at + rot @ Vector((math.cos(i / ns * TAU) * radius(z, i / ns * TAU) * k, math.sin(i / ns * TAU) * radius(z, i / ns * TAU) * k,
                                          cup * z + (H * 0.05 if up else 0))), col) for i in range(ns)]
        for i in range(ns):
            face = [centre, ring[i], ring[(i + 1) % ns]]
            if not up:
                face.reverse()
            m.face(face, [(0.02, stripv("sac", 0.5)), (0, stripv("sac", 0.45)), (0.03, stripv("sac", 0.45))])

    spots, base_a = [], r.uniform(0, TAU)
    weights = [r.uniform(0.65, 1.35) for _ in range(count)]
    a = base_a
    for k in range(count):
        span = TAU * weights[k] / sum(weights)
        spots.append((a + span / 2, span))
        a += span
    edges = []
    for k, (mid, span) in enumerate(spots):
        key = f"{part}v{k}" if halves else part
        rim_r = radius(1.0, mid)
        length = H * r.uniform(0.42, 0.78)
        curl = r.uniform(1.0, 2.5) if opens else r.uniform(0.5, 1.2)
        edges.append(petal(p, key, at, rot, mid, rim_r, cup * 0.98, length, rim_r * span * 0.94, curl, R * 0.11, (0.66 * tint[0], 0.48 * tint[1], 0.45 * tint[2])))
        if halves:
            hinge = at + rot @ Vector((math.cos(mid) * rim_r, math.sin(mid) * rim_r, cup * 0.98))
            p.opens[f"growth_{key}"] = (tuple(hinge), tuple(rot @ Vector((-math.sin(mid), math.cos(mid), 0))), 17)
            p.twitch.add(f"growth_{key}")
    if opens:
        for k in range(count):
            a_, b_ = edges[k][1], edges[(k + 1) % count][0]
            if k % 3 == 2 and count > 4:
                continue
            strand(p, a_, b_, R * r.uniform(0.04, 0.16), 0.02 + R * 0.028, part + "strand", "vein", (0.85, 0.55, 0.5), n=5)


def sac_cluster(name, seed, drop=4.0, big=1.5):
    """origin where it is tied: a knot of sinew, and eggs of very different sizes strung from it"""
    p = Piece(name)
    r = random.Random(seed)
    mound(p, (0, 0, -big * 0.7), big * 0.9, big * 1.0, seed, folds=6, ns=16, nt=7, part="collar")
    spots = [(0, 0, drop, big, 2.3)]
    for k in range(4):
        a = k / 4 * TAU + r.uniform(-0.3, 0.3)
        s = big * r.uniform(0.24, 0.6)
        d = big * r.uniform(0.75, 1.15)
        spots.append((math.cos(a) * d, math.sin(a) * d, drop * r.uniform(0.25, 1.35), s, r.uniform(2.0, 2.7)))
    for k, (x, y, z, R, h) in enumerate(spots):
        top = Vector((x, y, -z))
        pod(p, top, R * 0.92, R * h * 0.66, seed + k * 3, f"egg{k % 3}", Matrix.Rotation(math.pi + r.uniform(-0.25, 0.25), 3, "X"), opens=k == 0,
            tint=(0.92, 0.84 + 0.08 * (k % 2), 0.82))
        for j in range(1 if k else 3):
            a = j * 2.6 + k
            start = Vector((math.cos(a) * big * 0.5, math.sin(a) * big * 0.5, -big * 0.3))
            mid = start.lerp(top, 0.55) + Vector((math.cos(a + 2) * 0.3, math.sin(a + 2) * 0.3, -0.3))
            end = top + Vector((math.cos(a) * R * 0.2, math.sin(a) * R * 0.2, -R * 0.15))
            tube(p, spline([start, mid, end], 8), lambda t, R=R: 0.1 + 0.16 * R * abs(t - 0.45) ** 1.5 * 2, 4, "vein", "cord", tip=False)
    p.twitch.update(k for k in p.meshes if k.startswith("growth_egg") and "strand" not in k)
    return p


def egg_bed(name, seed):
    """eggs grown on the ground in a clump, webbed together by roots"""
    p = Piece(name)
    r = random.Random(seed)
    mound(p, (0, 0, -0.3), 2.1, 0.9, seed, folds=7, ns=22, nt=7)
    for k, (R, d) in enumerate(((1.15, 0.0), (0.72, 1.5), (0.5, 1.6), (0.3, 2.1), (0.6, 1.3))):
        a = k * 2.3 + seed
        at = Vector((math.cos(a) * d, math.sin(a) * d, 0.45 - d * 0.15))
        tilt = Matrix.Rotation(r.uniform(-0.35, 0.35), 3, "X") @ Matrix.Rotation(r.uniform(-0.35, 0.35), 3, "Y")
        pod(p, at, R, R * 1.45, seed + k, f"egg{k % 3}", tilt, opens=k == 0)
        d2 = Vector((math.cos(a), math.sin(a), 0))
        tube(p, spline([at + UP * R * 0.9, at + d2 * R * 1.1 + UP * R * 0.4, at + d2 * R * 2.0 - UP * 0.7], 10), lambda t: 0.13 * (1 - t) + 0.03, 5, "vein", "cord")
    p.box((0, 0, 1.0), (2.2, 2.2, 2.0))
    p.twitch.update(k for k in p.meshes if k.startswith("growth_egg") and "strand" not in k)
    return p


def cilia(name, seed, n=34):
    """ankle to knee high dead stalks, each ending in a split seed case, among little burst heads"""
    p = Piece(name)
    r = random.Random(seed)
    for k in range(n):
        a = r.uniform(0, TAU)
        d = Vector((math.cos(a), math.sin(a), 0))
        base = d * r.uniform(0, 1.7) - UP * 0.1
        h = r.uniform(0.5, 1.8)
        bend = d * r.uniform(0.1, 0.5) + Vector((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 0))
        pts = [base, base + bend * 0.3 + UP * h * 0.6, base + bend + UP * h]
        tube(p, pts, [0.07, 0.045, 0.03], 3, "vein", tip=False, cap=False, tint=(0.7, 0.58, 0.54))
        tip = base + bend + UP * h
        for q in range(3):
            b = q / 3 * TAU + k
            out = Vector((math.cos(b), math.sin(b), 0))
            tube(p, [tip, tip + out * 0.09 + UP * 0.1, tip + out * 0.17 + UP * r.uniform(0.14, 0.26)], [0.045, 0.028, 0.006], 3, "vein", "cases",
                 tint=(0.95, 0.72, 0.58), cap=False)
    for k in range(4):
        a = k * 2.4 + seed
        R = r.uniform(0.24, 0.4)
        pod(p, (math.cos(a) * 1.1, math.sin(a) * 1.1, 0), R, R * 2.4, seed + k, "bud", opens=False)
    return p


def maw(name, seed, R=2.6):
    """the ground burst open by something growing: tipped plates, roots crawling out of the dark, woody thorns"""
    p = Piece(name)
    r = random.Random(seed)
    hole(p, (0, 0, 0), R * 0.85, seed)
    occ = []
    for k in range(4):
        a = k / 4 * TAU + r.uniform(-0.4, 0.4)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        coil(p, [-d * R * 0.3 - UP * 1.0, d * R * 0.35 + s * R * 0.3 + UP * R * r.uniform(0.35, 0.8), d * R * 1.3 - s * R * 0.2 + UP * R * 0.3,
                 d * R * 2.3 + s * R * r.uniform(-0.4, 0.4) - UP * 0.4], R * 0.2, R * 0.08, seed + k)
    for k in range(9):
        a = r.uniform(0, TAU)
        d = Vector((math.cos(a), math.sin(a), 0))
        base = d * R * r.uniform(0.7, 1.7)
        h = r.uniform(0.5, 1.5) * R / 2.6
        lean = d * r.uniform(-0.2, 0.8) + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 0))
        tube(p, [base - UP * 0.2, base + lean * h * 0.35 + UP * h * 0.8, base + lean * h + UP * h * 1.25], [R * 0.07, R * 0.035, 0.008], 4, "vein", "thorns",
             mat="bark", tint=(0.8, 0.6, 0.5), cap=False)
    return p


def rib_shards(name, seed):
    """old ribs breaking up through the floor"""
    p = Piece(name)
    r = random.Random(seed)
    for k in range(5):
        x = -4 + k * 2.0 + r.uniform(-0.4, 0.4)
        h = 4.2 * math.sin(math.pi * (k + 0.8) / 6) + r.uniform(-0.5, 0.5)
        for s in (-1, 1):
            if (k + (s > 0)) % 4 == 0:
                continue
            pts = [(x, s * 1.6, -0.8), (x + 0.15, s * 2.1, h * 0.5), (x + 0.3, s * 1.5, h * 0.9), (x + 0.4, s * 0.35, h * r.uniform(0.8, 1.05))]
            snapped = (k + s) % 3 == 0
            tube(p, spline(pts, 12)[: 8 if snapped else 12], lambda t, s_=snapped: 0.46 * (1 - t * (0.6 if s_ else 1)) ** 0.8 + 0.04, 6, "vein", "bone", mat="bark",
                 ridge=0.24, lobes=3, twist=1.6, shade=weathered(seed + k, 0.7 if snapped else 1.0), tip=not snapped, jag=1.0 if snapped else 0.0)
        mound(p, (x, 0, -0.45), 1.5, 0.8, seed + k, folds=5, ns=16, nt=6)
    coil(p, [(-5, 0, -0.5), (-2.5, 0.5, 1.0), (0, -0.4, 0.9), (2.5, 0.4, 1.0), (5, 0, -0.5)], 0.55, 0.3, seed)
    p.box((0, 0, 0.7), (9, 3, 1.4))
    return p


def sinew(name, seed, span=13.0, drop=4.0):
    """strands of web stretched between two high places; origin at its left tie"""
    p = Piece(name)
    r = random.Random(seed)
    membrane(p, (0, 0, 0), (span, 0, 1.5), span * 0.14, drop, seed, nu=22, nv=10)
    for k in range(3):
        a, b = Vector((0, 0, r.uniform(-1, 1))), Vector((span, 0, 1.5 + r.uniform(-1.5, 0.5)))
        sag = span * r.uniform(0.18, 0.32)
        pts = [a.lerp(b, i / 16) - UP * sag * 4 * (i / 16) * (1 - i / 16) for i in range(17)]
        tube(p, pts, lambda t: 0.07 + 0.25 * (abs(t - 0.5) * 2) ** 3, 5, "vein", "strand", tip=False)
    return p


def great_mass(name, seed):
    """the thing the Heart feeds: a burl as tall as the trees, held in its own ribs, its old husk lifting off"""
    p = Piece(name)
    r = random.Random(seed)
    R, H = 14.0, 30.0
    f = sac_shape(R, H, 9, seed, 0.66)

    def surf(a, t):
        v = f(a, t)
        k = 1 + 0.2 * math.cos(a - 1.1) * math.sin(math.pi * t) + 0.12 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, t * 3)))
        k *= 1 + 0.17 * math.sin(a * 4 + t * 3) * math.sin(math.pi * t) - 0.1 * math.exp(-((t - 0.55) / 0.05) ** 2)
        dome = 1 - 0.8 * smooth(0.82, 1.0, t)
        return Vector((v.x * k * dome + 3.0 * t * t, v.y * k * dome * 0.85, v.z - 1.0 - H * 0.1 * smooth(0.82, 1.0, t)))

    m = p.m("flesh")
    ns, nt = 72, 34
    grid(m, lambda i, j: surf(i / ns * TAU, max(j / nt, 0.004)), ns, nt, lambda i, j: (i / ns * 8, j / nt * 3), wrap=True,
         tint=lambda i, j: (1.0, 0.72 + 0.5 * j / nt, 0.7 + 0.5 * j / nt))
    for k in range(7):
        a = k / 7 * TAU + 0.2
        pts = [surf(a + 0.35 * math.sin(u * 5 + k), 0.04 + 0.86 * u) * 1.0 for u in [i / 24 for i in range(25)]]
        pts = [q + Vector((q.x, q.y, 0)).normalized() * 0.35 for q in pts]
        tube(p, pts, lambda t: 1.1 * (1 - t) ** 0.8 + 0.12, 8, "vein", "veins", ridge=0.16, twist=0.8)
        for j in range(3):
            u0 = r.uniform(0.15, 0.6)
            sg = r.choice((-1, 1))
            arm = [surf(a + 0.35 * math.sin((u0 + 0.25 * v) * 5 + k) + sg * 0.55 * v ** 0.7, 0.04 + 0.86 * (u0 + 0.22 * v)) for v in [i / 8 for i in range(9)]]
            arm = [q + Vector((q.x, q.y, 0)).normalized() * 0.2 for q in arm]
            tube(p, arm, lambda t, u0=u0: 0.6 * (1 - u0) * (1 - t) + 0.07, 5, "vein", "veins")
    # slabs of old husk lifting off it, the cracks between them dark
    for k in range(16):
        a = -math.pi / 2 + r.uniform(-1.5, 1.5)
        t0 = r.uniform(0.12, 0.7)
        m2 = p.m("bark", "plates")
        w, h = r.uniform(0.12, 0.26), r.uniform(0.12, 0.24)

        def plate(i, j, a=a, t0=t0, w=w, h=h):
            u, v = i / 4, j / 5
            q = surf(a + (u - 0.5) * w * (1 - v ** 2), t0 + h * v)
            return q + Vector((q.x, q.y, 0)).normalized() * (0.35 + 1.6 * v ** 2)

        grid(m2, plate, 4, 5, lambda i, j: (i / 4 * 0.6, j / 5), tint=lambda i, j: (0.5 + 0.08 * j, 0.36 + 0.05 * j, 0.33 + 0.05 * j))
    for s, W, h in ((-1, 17.5, 40.0), (1, 18.0, 36.0)):
        rib(p, s, h, W, -s * 3.0, seed + s + 2, thick=1.6)
    for k in range(9):
        a = k / 9 * TAU + 0.3
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        tube(p, spline([d * R * 0.7 + UP * r.uniform(7, 13), d * R * 1.1 + UP * 3.5 + s * r.uniform(-2, 2), d * R * 1.6 + UP * 0.8, d * R * 2.0 - UP * 0.8], 20),
             lambda t: 1.6 * (1 - t) ** 0.6 + 0.15, 9, "vein", "roots", ridge=0.2, lobes=3, twist=0.8)
    for k in range(6):
        a = k / 6 * TAU
        mound(p, (math.cos(a) * R * 0.85, math.sin(a) * R * 0.72, -0.8), r.uniform(3.2, 5.0), r.uniform(3, 6), seed + k, folds=9, part="skirt")
    p.box((0, 0, 9), (22, 18, 18))
    p.box((1, 0, 22), (14, 12, 12))
    return p


def vein_run(name, seed, length, r0):
    p = Piece(name)
    r = random.Random(seed)
    half = length / 2
    pts = [(0, half, 0), (r.uniform(-2.5, 2.5), half * 0.35, 0), (r.uniform(-3, 3), -half * 0.3, 0), (r.uniform(-4, 4), -half, 0)]
    vein(p, pts, r0, seed, forks=4)
    return p


def mound_piece(name, seed, R, H, extra=0):
    p = Piece(name)
    r = random.Random(seed)
    mound(p, (0, 0, 0), R, H, seed, folds=int(5 + R), lean=(r.uniform(-1, 1) * H * 0.2, H * 0.25))
    for k in range(extra):
        a = r.uniform(0, TAU)
        s = r.uniform(0.35, 0.55)
        mound(p, (math.cos(a) * R * 0.85, math.sin(a) * R * 0.85, -0.1), R * s, H * s * 1.1, seed * 3 + k, folds=5)
    # gut loops squeezed out between the swellings
    for k in range(1 + int(R > 3)):
        a = r.uniform(0, TAU)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        gut_run(p, [d * R * 0.25 + UP * H * 0.6, d * R * 0.95 + s * R * 0.3 + UP * H * 0.8, d * R * 1.45 - s * R * 0.15 + UP * H * 0.3,
                    d * R * 1.75 + s * R * 0.35 - UP * 0.5], R * 0.13, R * 0.09, seed + k, "loop%d" % k, holes=(False, True))
    occ = []
    for k in range(3):
        a = k / 3 * TAU + r.uniform(-0.5, 0.5)
        d = Vector((math.cos(a), math.sin(a), 0))
        vein(p, [d * R * 0.8, d * R * 1.5 + Vector((-d.y, d.x, 0)) * r.uniform(-1, 1), d * R * 2.2], R * 0.11 + 0.08, seed + k * 5,
             forks=2, occupied=occ)
    if H > 2.5:
        p.box((0, 0, H * 0.35), (R * 1.25, R * 1.25, H * 0.7))
    return p


def hole(p, at, R, seed):
    """the floor broken upward round something coming out of it: tipped plates"""
    r = random.Random(seed)
    at = Vector(at)
    m = p.m("crust", "plates")
    for k in range(7):
        a = k / 7 * TAU + r.uniform(-0.25, 0.25)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        lift = r.uniform(0.25, 0.9) * R
        w = R * r.uniform(0.35, 0.6)
        inner = at + d * R * 0.95 + UP * lift
        pts = [inner - s * w * 0.35, inner + s * w * r.uniform(0.2, 0.45) + UP * r.uniform(-0.2, 0.25), at + d * R * 2.1 + s * w - UP * 0.1, at + d * R * 2.0 - s * w - UP * 0.1]
        top = [m.vert(q, (0.95, 0.9, 0.88)) for q in pts]
        low = [m.vert(q - UP * 0.45, (0.4, 0.26, 0.25)) for q in pts]
        m.face(top[::-1], [(q.x / 12, q.y / 12) for q in pts][::-1])
        for i in range(4):
            j = (i + 1) % 4
            m.face([top[i], top[j], low[j], low[i]], [(0, 0), (0.1, 0), (0.1, 0.05), (0, 0.05)])


def gut_run(p, pts, r0, r1, seed, part="a", holes=(True, True)):
    coil(p, pts, r0, r1, seed, part=part)
    for end, on, rr in ((Vector(pts[0]), holes[0], r0), (Vector(pts[-1]), holes[1], r1)):
        if on:
            hole(p, (end.x, end.y, 0), rr * 1.25, seed + int(end.x * 3) % 17)


def guts(name, seed):
    """two loops heaved out of the floor, crossing, each back under it at the far end"""
    p = Piece(name)
    gut_run(p, [(-5.0, -1.2, -0.8), (-3.8, -0.6, 1.0), (-1.4, 0.9, 2.3), (1.6, 0.6, 1.0), (3.2, -1.0, 0.45), (4.6, -1.4, -0.8)], 0.66, 0.42, seed)
    gut_run(p, [(-2.2, 2.6, -0.8), (-1.2, 1.2, 0.9), (0.6, -1.0, 0.5), (2.6, -0.4, 1.5), (4.2, 1.8, -0.8)], 0.42, 0.28, seed + 3, "b")
    return p


def gut_feed(name, seed, L, high=5.5, r0=1.3):
    """one thick gut: up through the broken floor, heaving along it, into the Heart's flank; +y is the Heart"""
    p = Piece(name)
    r = random.Random(seed)
    pts = [(0, 0, -1.2), (r.uniform(-0.6, 0.6), L * 0.14, 1.9), (r.uniform(-1.4, 1.4), L * 0.38, 1.0), (r.uniform(-1.4, 1.4), L * 0.6, 2.5),
           (r.uniform(-0.6, 0.6), L * 0.8, 2.2), (0, L * 0.92, high * 0.8), (0, L, high)]
    coil(p, pts, r0, r0 * 0.68, seed, part="trunk", red=True)
    hole(p, (0, 0, 0), r0 * 1.2, seed)
    return p


def root_knot(name, seed, R=3.0):
    p = Piece(name)
    r = random.Random(seed)
    for k in range(5):
        a = k / 5 * TAU + r.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        h = r.uniform(1.0, 2.8) * R / 3
        pts = [-d * R * 1.1 - UP * 0.6, -d * R * 0.4 + s * R * 0.5 + UP * h * 0.8, d * R * 0.3 - s * R * 0.35 + UP * h,
               d * R * 0.9 + s * R * 0.2 + UP * h * 0.3, d * R * 1.5 - UP * 0.3]
        r0 = r.uniform(0.45, 0.75) * R / 3
        tube(p, spline(pts, 26), lambda t, r0=r0: r0 * (1 - 0.82 * t), 8, "vein", ridge=0.18, lobes=3, twist=1.8,
             tint=(0.95, 0.85, 0.85))
    mound(p, (0, 0, -0.2), R * 0.55, R * 0.4, seed, folds=6)
    p.box((0, 0, R * 0.25), (R, R, R * 0.5))
    return p


def tuft(name, seed, n=9, h=2.2):
    p = Piece(name)
    r = random.Random(seed)
    for k in range(n):
        a = r.uniform(0, TAU)
        d = Vector((math.cos(a), math.sin(a), 0))
        base = d * r.uniform(0, 0.5)
        top = h * r.uniform(0.5, 1.15)
        out = d * r.uniform(0.4, 1.3)
        curl = Vector((-d.y, d.x, 0)) * r.uniform(-0.5, 0.5)
        pts = [base - UP * 0.3, base + out * 0.25 + UP * top * 0.55, base + out * 0.7 + curl * 0.5 + UP * top * 0.95,
               base + out * 1.05 + curl + UP * top * r.uniform(0.7, 1.05)]
        r0 = r.uniform(0.12, 0.22)
        tube(p, spline(pts, 10), lambda t, r0=r0: r0 * (1 - t) + 0.03, 5, "vein", tint=(0.8, 0.7, 0.72), tint_end=(1.25, 1.0, 0.95), tip=False)
    mound(p, (0, 0, -0.15), 0.8, 0.45, seed, folds=4, ns=14, nt=5)
    return p


def grass(name, seed, n=16, h=1.4):
    """dead grass: thin blades that rise, bend over and end in a point"""
    p = Piece(name)
    r = random.Random(seed)
    m = p.m("props")
    p.two_sided.add("props_a")
    for k in range(n):
        a = r.uniform(0, TAU)
        d = Vector((math.cos(a), math.sin(a), 0))
        base = d * r.uniform(0, 0.6) + Vector((r.uniform(-0.15, 0.15), r.uniform(-0.15, 0.15), -0.08))
        tall = h * r.uniform(0.5, 1.2)
        out = d * tall * r.uniform(0.25, 0.95)
        droop = r.uniform(0.25, 1.0)
        side = Vector((-d.y, d.x, 0))
        w = r.uniform(0.028, 0.05)
        u, v = r.random(), r.uniform(0.0, 0.8)
        grey = r.random()
        base_col = (1.0 - 0.3 * grey, 0.95 - 0.2 * grey, 0.82 - 0.14 * grey)

        def at(t):
            return base + out * t + UP * tall * (1.55 * t - (0.55 + droop) * t * t) + side * math.sin(t * 3 + k) * 0.06

        rows = []
        for i, t in enumerate((0.0, 0.36, 0.7)):
            s = side * w * (1 - 0.6 * t)
            k_ = (0.55, 0.85, 1.05)[i]
            col = tuple(c * k_ for c in base_col)
            rows.append((m.vert(at(t) - s, col), m.vert(at(t) + s, col)))
        tip = m.vert(at(1.0), tuple(c * 1.15 for c in base_col))
        lo, hi = stripv("straw", v), stripv("straw", v + 0.14)
        for i in range(2):
            m.face([rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]], [(u + 0.1 * i, lo), (u + 0.1 * i, hi), (u + 0.1 * (i + 1), hi), (u + 0.1 * (i + 1), lo)])
        m.face([rows[2][0], rows[2][1], tip], [(u + 0.2, lo), (u + 0.2, hi), (u + 0.3, lo)])
    return p


def sac_shape(R, H, pleats, seed, neck=0.52):
    off = seed * 1.3

    def f(a, t):
        """t 0 bottom .. 1 top"""
        belly = math.sin(math.pi * min(1, t * 0.86 + 0.03)) ** 0.72
        narrow = 1 - (1 - neck) * smooth(0.58, 1.0, t)
        fold = 1 - (0.1 + 0.2 * smooth(0.35, 0.95, t)) * (1 - abs(math.sin(a * pleats / 2 + t * 3.4 + off)) ** 0.6) + 0.07 * math.sin(a * 2 + t * 5 + off)
        fold *= 1 + 0.16 * max(0, math.sin(a + off)) * math.sin(math.pi * min(1, t * 1.3))
        swell = 1 + 0.2 * math.cos(a - off) * math.sin(math.pi * t) + 0.14 * noise.noise(Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, t * 3 + off)))
        rr = R * belly * narrow * fold * swell
        return Vector((math.cos(a) * rr, math.sin(a) * rr, H * t))

    return f


def sac(p, at, R, H, seed, part="sac", t0=0.0, t1=1.0, a0=0.0, a1=TAU, ns=26, nt=16, tint=(1, 1, 1), tilt=None, mat="growth",
        pleats=11, ragged=None, flip=False):
    m = p.m(mat, part)
    at = Vector(at)
    f = sac_shape(R, H, pleats, seed, 0.86 if pleats < 11 else 0.52)
    rot = tilt or Matrix()
    full = abs(a1 - a0 - TAU) < 1e-3
    rep = max(2, round(TAU * R / TILE["growth"] * 1.4))

    def pos(i, j):
        a = a0 + (a1 - a0) * i / ns
        t = t0 + ((ragged(a) if ragged else t1) - t0) * j / nt
        return at + rot @ f(a, max(t, 0.004))

    def uv(i, j):
        w = j / nt
        return (i / ns * (a1 - a0) / TAU * rep + seed * 0.13, stripv("sac", t0 + (t1 - t0) * w))

    def shade(i, j):
        t = t0 + (t1 - t0) * j / nt
        k = 0.62 + 0.55 * smooth(0.0, 0.55, t)
        return (k * tint[0], k * tint[1], k * tint[2])

    grid(m, pos, ns, nt, uv, wrap=full, tint=shade, flip=flip)


def nest(name, seed, R=5.0):
    """a bed of braided root with three eggs-like sacs whose tops open in four flaps (separate parts)"""
    p = Piece(name)
    r = random.Random(seed)
    for k in range(2):
        a0 = k / 2 * TAU
        pts = []
        for i in range(30):
            t = i / 29
            a = a0 + t * TAU * 0.62
            rr = R * (1.0 + 0.16 * math.sin(t * 9 + k * 2))
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0.25 + 0.85 * math.sin(t * math.pi) + 0.35 * math.sin(t * 14 + k * 1.7))))
        r0 = r.uniform(0.55, 0.8)
        tube(p, pts, lambda t, r0=r0: r0 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.7 + 0.04, 8, "vein", ridge=0.2, lobes=3, twist=1.5,
             tint=(0.5, 0.46, 0.46))
    mound(p, (0, 0, -0.5), R * 0.92, 0.9, seed, folds=12, nt=10, ns=44)
    occ = []
    for k in range(2):
        a = k / 2 * TAU + 2.4
        d = Vector((math.cos(a), math.sin(a), 0))
        vein(p, [d * R * 0.95, d * R * 1.45 + Vector((-d.y, d.x, 0)) * r.uniform(-1.2, 1.2), d * R * 2.0], 0.55, seed + k, forks=2, occupied=occ)
    eggs = ((-1.7, 0.9, 1.75, 2.9, 0.05), (1.9, 0.3, 1.4, 2.35, -0.12), (0.1, -2.0, 1.05, 1.8, 0.16))
    for n, (x, y, rr, h, tl) in enumerate(eggs):
        tilt = Matrix.Rotation(tl * 2, 3, "Y") @ Matrix.Rotation(-tl, 3, "X")
        pod(p, (x, y, 0.75), rr, h, seed + n, f"egg{n}", tilt, mouth=-math.pi / 2 + (-0.5, 0.6, 0.1)[n], halves=True)
    return p


def membrane(p, top_a, top_b, sag, drop, seed, part="web", nu=18, nv=12):
    """a torn sheet of skin hung between two points: slack in the middle, pulled into folds toward its ties"""
    r = random.Random(seed)
    a, b = Vector(top_a), Vector(top_b)
    m = p.m("growth", part)
    p.two_sided.add(f"growth_{part}")
    side = (b - a).cross(UP).normalized()
    torn = [r.uniform(0.45, 1.0) for _ in range(nu + 1)]
    ids = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u, v = i / nu, j / nv
            top = a.lerp(b, u) - UP * sag * 4 * u * (1 - u)
            hang = drop * (0.25 + 1.5 * u * (1 - u) * 2) * torn[i]
            pleat = math.sin(u * 23 + math.sin(u * 7 + seed) * 2) * 0.35 * v ** 0.6 + math.sin(u * 8 + seed) * 0.5 * v
            q = top - UP * hang * v + side * pleat
            k = 0.6 - 0.22 * v + 0.12 * math.sin(u * 23)
            row.append(m.vert(q, (k, k * 0.78, k * 0.72)))
        ids.append(row)
    for j in range(nv):
        for i in range(nu):
            if j > nv * 0.55 and r.random() < (j / nv - 0.55) * 0.85:
                continue
            m.face([ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i]],
                   [(i / nu * 2.4, stripv("sac", 1 - j / nv)), ((i + 1) / nu * 2.4, stripv("sac", 1 - j / nv)),
                    ((i + 1) / nu * 2.4, stripv("sac", 1 - (j + 1) / nv)), (i / nu * 2.4, stripv("sac", 1 - (j + 1) / nv))])
    edge = [a.lerp(b, i / 16) - UP * sag * 4 * (i / 16) * (1 - i / 16) for i in range(17)]
    tube(p, edge, lambda t: 0.2 + 0.14 * abs(t - 0.5) * 2, 6, "vein", part + "cord", tip=False)


def weathered(seed, broken=1.0):
    """dead petrified wood: grey brown blotches, dark at the foot and toward a tip"""
    def f(t, th):
        t = t * broken
        n = noise.noise(Vector((t * 9.0, th * 1.3, seed * 3.1)))
        fine = noise.noise(Vector((t * 34.0, th * 4.0, seed * 1.7)))
        foot = 1 - smooth(0.04, 0.34 + 0.12 * n, t)
        k = 0.78 + 0.34 * n - 0.4 * max(0.0, fine - 0.2) - 0.3 * smooth(0.82, 1.0, t)
        k *= 1 - 0.4 * foot
        return (k, k * 0.88, k * 0.78)

    return f


def rib(p, side, H, W, lean, seed, thick=1.0, broken=1.0):
    """one rib: out of the ground, bowing outward, closing in overhead to a hooked point"""
    r = random.Random(seed)
    s = side
    pts = [Vector((s * W * 1.02, 0, -1.2)), Vector((s * W * 1.14, 0, H * 0.2)), Vector((s * W * 1.08, lean * 0.3, H * 0.5)),
           Vector((s * W * 0.74, lean * 0.6, H * 0.8)), Vector((s * W * 0.34, lean * 0.9, H * 0.97)), Vector((s * 0.5, lean, H * 0.96)),
           Vector((-s * 0.9, lean, H * 0.88))]
    n = max(4, int(46 * broken))
    q = spline(pts, 46)[:n]

    def rad(t):
        t = t * broken
        knot = 1 + 0.55 * math.exp(-((t - 0.05) / 0.07) ** 2) + 0.3 * math.exp(-((t - 0.5) / 0.035) ** 2) + 0.18 * math.exp(-((t - 0.56) / 0.02) ** 2)
        base = 1.38 * (1 - t) ** 0.78 + 0.08
        return base * knot * thick * (1 + 0.04 * math.sin(t * 40 + seed))

    tube(p, q, rad, 9, "vein", "bone", mat="bark", ridge=0.24, lobes=4, twist=1.4, shade=weathered(seed, broken), tip=broken >= 1.0,
         jag=0.0 if broken >= 1.0 else 1.0)
    # sinew climbing the lower half
    for k in range(3):
        strand = []
        top = int(n * r.uniform(0.3, 0.6))
        for i in range(0, top, 1):
            t = i / 45
            fr = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized()
            a = fr.orthogonal().normalized()
            b = fr.cross(a)
            ang = k * TAU / 3 + i * 0.32 + seed
            strand.append(q[i] + (a * math.cos(ang) + b * math.sin(ang)) * rad(i / max(n - 1, 1)) * 1.04)
        if len(strand) > 3:
            tube(p, strand, lambda t: 0.34 * thick * (1 - t) + 0.04, 6, "vein", "sinew", ridge=0.12, twist=1.4)
    return q


def rib_arch(name, seed, H, W, depth=0.0, broken_left=1.0):
    p = Piece(name)
    r = random.Random(seed)
    left = rib(p, -1, H, W, depth, seed, broken=broken_left)
    right = rib(p, 1, H * 0.97, W * 0.96, -depth, seed + 1)
    for s, q in ((-1, left), (1, right)):
        base = Vector((s * W, 0, 0))
        mound(p, base - UP * 0.4, 3.6, 2.8, seed + s + 3, folds=8, part="foot")
        occ = []
        for k in range(4):
            a = k / 4 * TAU + r.uniform(-0.4, 0.4)
            d = Vector((math.cos(a), math.sin(a), 0))
            vein(p, [base + d * 2.6, base + d * 6 + Vector((-d.y, d.x, 0)) * r.uniform(-2, 2), base + d * 9.5], 0.75, seed + k + s,
                 part="roots", forks=2, occupied=occ)
        p.box((s * W * 1.07, 0, H * 0.22), (3.4, 3.4, H * 0.44))
    if broken_left >= 1.0:
        membrane(p, left[37], right[33], H * 0.07, H * 0.17, seed)
        membrane(p, left[24], left[36], 1.4, H * 0.13, seed + 4, part="webb", nu=10, nv=9)
    else:
        membrane(p, right[24], right[37], 1.6, H * 0.18, seed + 4, part="webb", nu=10, nv=9)
    return p


def trunk_path(H, bend, seed, n=30):
    pts, rs = [], []
    for i in range(n):
        t = i / (n - 1)
        z = -1.0 + (H + 1.0) * t
        y = bend * t ** 2.2
        x = 0.9 * math.sin(t * 4.2 + seed) * t
        pts.append(Vector((x, y, z - bend * 0.18 * t ** 3)))
    return pts


def limb(p, r, start, d, length, rad, depth, tips, droop=0.0, part="a", pull=0.16):
    """a crooked branch: kinks, forks and ends in a broken point. pull draws it toward +y, the Heart"""
    pts = [Vector(start)]
    d = Vector(d).normalized()
    segs = 7
    for i in range(1, segs + 1):
        d = (d + Vector((r.uniform(-0.32, 0.32), r.uniform(-0.22, 0.22) + pull, r.uniform(-0.2, 0.3) - droop * i / segs))).normalized()
        pts.append(pts[-1] + d * length / segs)
    end = rad * (0.45 if depth else 0.1)
    tube(p, pts, lambda t: rad + (end - rad) * t, max(5, int(5 + rad * 3)), "vein", part, mat="bark", ridge=0.12, lobes=4, twist=0.25,
         tip=depth == 0, cap=False)
    tips.append((pts[-1], d, rad))
    if depth <= 0:
        for k in range(3):
            i = r.randint(2, segs - 1)
            nd = (d + Vector((r.uniform(-1.4, 1.4), r.uniform(-1.4, 1.4), r.uniform(-0.6, 1.0)))).normalized()
            q = [pts[i], pts[i] + nd * length * 0.18 + UP * 0.2, pts[i] + nd * length * 0.34 + Vector((r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), r.uniform(0.2, 1.0)))]
            tube(p, q, [rad * 0.32, rad * 0.2, 0.02], 4, "vein", part, mat="bark", cap=False)
        return
    for k in range(r.randint(2, 3)):
        i = segs if k == 0 else r.randint(2, segs - 1)
        nd = d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.2, 0.9)))
        rr = rad + (end - rad) * i / segs
        limb(p, r, pts[i] - d * rr * 0.3, nd, length * r.uniform(0.5, 0.7), rr * 0.8, depth - 1, tips, droop, part, pull)


def tree(name, seed, H, R, bend, kind="dead"):
    """Elderwood's tree language (flared trunk, buttress roots, spreading limbs), bent toward the Heart"""
    p = Piece(name)
    r = random.Random(seed)
    path = trunk_path(H, bend, seed)

    def rad_t(t):
        z = -1.0 + (H + 1.0) * t
        return R * (1 - 0.55 * t) + R * 0.75 * math.exp(-max(z, 0) / (R * 0.9))

    def at_z(z):
        t = min(max((z + 1.0) / (H + 1.0), 0), 1) * (len(path) - 1)
        i = min(int(t), len(path) - 2)
        return path[i].lerp(path[i + 1], t - i), rad_t(t / (len(path) - 1))

    tube(p, path, rad_t, 22, "vein", mat="bark", ridge=0.1, lobes=9, twist=0.09, tip=False, cap=False)
    for k in range(7):
        a = k / 7 * TAU + r.uniform(-0.3, 0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        ln = R * r.uniform(1.8, 3.2)
        side = Vector((-d.y, d.x, 0)) * r.uniform(-1.2, 1.2)
        pts = [d * R * 0.35 + UP * R * r.uniform(1.0, 1.6), d * R * 1.3 + UP * R * 0.42, d * (R + ln * 0.6) + side + UP * 0.25,
               d * (R + ln) + side * 0.4 - UP * 0.6]
        tube(p, spline(pts, 14), lambda t: R * 0.34 * (1 - t) ** 0.8 + 0.08, 9, "vein", mat="bark", ridge=0.14, lobes=3, cap=False)
    tips = []
    top, rtop = at_z(H)
    fork = 4 if kind == "dead" else 5
    for k in range(fork):
        a = k / fork * TAU + r.uniform(-0.5, 0.5) + 0.4
        d = (math.cos(a), math.sin(a) + 0.35, r.uniform(0.2, 0.9))
        limb(p, r, top - UP * r.uniform(0.3, 2.5), d, H * r.uniform(0.3, 0.45), rtop * 0.68, 2 if kind == "sick" or k < 2 else 1, tips,
             droop=0.25 if kind == "dead" else 0.0)
    for k, z in enumerate((H * 0.46, H * 0.66)):
        c, rr = at_z(z)
        a = seed + k * 2.6
        limb(p, r, c, (math.cos(a), math.sin(a), 0.35), H * 0.24, rr * 0.42, 1, tips, droop=0.3)
    # splinters where the crown broke away
    for k in range(3):
        a = k / 3 * TAU + 0.7
        base = top + Vector((math.cos(a) * rtop * 0.6, math.sin(a) * rtop * 0.6, -0.4))
        tube(p, [base, base + Vector((math.cos(a) * 0.2, math.sin(a) * 0.2 + 0.2, r.uniform(1.0, 3.2)))], [rtop * 0.42, 0.02], 5, "vein", mat="bark")
    lean = lambda z: at_z(z)[0].xy
    radius = lambda z: at_z(z)[1]
    # swollen cankers splitting the bark
    for k in range(6 if kind == "dead" else 2):
        z = r.uniform(1.0, H * 0.75)
        c, rr = at_z(z)
        a = -math.pi / 2 + r.uniform(-1.6, 1.6)
        n = Vector((math.cos(a), math.sin(a), 0))
        size = r.uniform(0.3, 0.55) * rr
        tmp = Piece("tmp")
        mound(tmp, (0, 0, 0), size * 1.3, size * 1.1, seed * 3 + k, folds=7, ns=16, nt=7)
        turn = UP.rotation_difference(n).to_matrix()
        src = tmp.meshes["flesh_a"]
        m = p.m("flesh", "burst")
        base = len(m.v)
        m.v += [c + n * (rr * 0.85) + turn @ Vector((v.x * 0.8, v.y * 1.25, v.z)) for v in src.v]
        m.tint += src.tint
        for f, uvs in zip(src.f, src.uv):
            m.face([base + i for i in f], uvs)
    if kind == "dead":
        # the growth has burst out on one side: a swollen body between lips of split bark
        z0 = H * 0.27
        c, rr = at_z(z0)
        face = -math.pi / 2 + (0.7 if seed % 2 else -0.7)
        n = Vector((math.cos(face), math.sin(face), 0))
        side = Vector((-n.y, n.x, 0))
        for k, (dz, size, dx) in enumerate(((0, 1.0, 0), (R * 1.25, 0.6, 0.45), (-R * 1.1, 0.55, -0.5))):
            centre = c + n * (rr * 0.72) + side * dx * rr + UP * dz
            tmp = Piece("tmp")
            mound(tmp, (0, 0, 0), R * 0.72 * size, R * 0.75 * size, seed + k, folds=8, ns=24, nt=10)
            turn = UP.rotation_difference(n).to_matrix()
            m = p.m("flesh", "burst")
            src = tmp.meshes["flesh_a"]
            base = len(m.v)
            m.v += [centre + turn @ Vector((v.x, v.y * 1.0, v.z)) * 1.0 for v in src.v]
            m.tint += src.tint
            for f, uvs in zip(src.f, src.uv):
                m.face([base + i for i in f], uvs)
            for q in range(9):
                b = q / 9 * TAU
                out = side * math.cos(b) + UP * math.sin(b)
                start = centre + out * R * 0.72 * size * 0.9
                tube(p, [start - n * 0.3, start + out * R * 0.14 + n * R * 0.34 * size, start + out * R * 0.45 * size + n * R * 0.42 * size],
                     [R * 0.17 * size, R * 0.1 * size, 0.02], 5, "vein", mat="bark")
            coil(p, [centre + n * R * 0.45 * size, centre + n * R * 0.8 * size - UP * R * 0.9 + side * 0.4,
                     centre + n * R * 0.55 * size - UP * R * 1.9 - side * 0.2, centre + n * R * 0.3 - UP * R * 2.6],
                 R * 0.2 * size, R * 0.08 * size, seed + k, part="burstgut", pleat=0.8, sides=9)
        climb(p, (0, 0, 0), radius, H * 0.86, seed + 2, R * 0.31, count=7, lean=lean)
    else:
        climb(p, (0, 0, 0), radius, H * 0.45, seed + 2, R * 0.2, count=3, lean=lean)
        m = p.m("leaf", "leaves")
        dry = p.m("leaf", "leaves_dry")
        p.two_sided.update(("leaf_leaves", "leaf_leaves_dry"))
        for q, (c, d, rad) in enumerate(tips):
            # the side toward the Heart has already lost its leaves
            if c.y > bend + 3 or r.random() < 0.15:
                continue
            target = dry if c.y > bend * 0.6 - 1 or r.random() < 0.3 else m
            R_ = r.uniform(2.0, 3.0)
            for j in range(3):
                e = c + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.5, 0.8))).normalized() * R_ * 0.8
                tube(p, [c - d * 0.6, c.lerp(e, 0.5) + UP * 0.3, e], [0.16, 0.1, 0.02], 4, "vein", "twigs", mat="bark", cap=False)
            for i in range(34):
                u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.6))).normalized()
                pos = c + u * R_ * r.uniform(0.15, 0.95)
                nrm = (u + Vector((r.gauss(0, 0.5), r.gauss(0, 0.5), 0.5))).normalized()
                a = nrm.orthogonal().normalized()
                b = nrm.cross(a)
                s = R_ * r.uniform(0.22, 0.36)
                k = 0.65 + 0.45 * smooth(-1, 1, u.z)
                ids = [target.vert(pos + a * x * s + b * y * s, (k, k, k)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                target.face(ids, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(3):
        c, rr = at_z(1 + i * R * 1.7)
        p.box((c.x, c.y, 1 + i * R * 1.7), (rr * 1.6, rr * 1.6, R * 1.8), 0.3 * i)
    p.tips = tips
    return p


def sword(p, top, scale=1.0):
    """the elven sword driven point first into the Heart. top: the pommel end"""
    m = p.m("props", "sword")
    top = Vector(top)
    lean = Matrix.Rotation(math.radians(7), 3, "Y") @ Matrix.Rotation(math.radians(-6), 3, "X")

    def at(x, y, z):
        return top + lean @ Vector((x, y, z)) * scale

    guard_z = -6.0
    prof = [(guard_z, 1.05), (guard_z - 1.5, 0.85), (guard_z - 4, 0.95), (guard_z - 13, 1.25), (guard_z - 19, 1.1), (guard_z - 23, 0.1)]
    rows = []
    for z, w in prof:
        rows.append([m.vert(at(-w, 0, z), (1.1, 1.1, 1.1)), m.vert(at(-w * 0.25, -0.24, z), (0.9, 0.9, 0.92)), m.vert(at(0, -0.14, z), (0.55, 0.56, 0.6)),
                     m.vert(at(w * 0.25, -0.24, z), (0.9, 0.9, 0.92)), m.vert(at(w, 0, z), (1.1, 1.1, 1.1)), m.vert(at(w * 0.25, 0.24, z), (0.9, 0.9, 0.92)),
                     m.vert(at(0, 0.14, z), (0.55, 0.56, 0.6)), m.vert(at(-w * 0.25, 0.24, z), (0.9, 0.9, 0.92))])
    for j in range(len(rows) - 1):
        for k in range(8):
            q = (k + 1) % 8
            m.face([rows[j][k], rows[j + 1][k], rows[j + 1][q], rows[j][q]],
                   [(prof[j][0] / 8, stripv("steel", k / 8)), (prof[j + 1][0] / 8, stripv("steel", k / 8)),
                    (prof[j + 1][0] / 8, stripv("steel", (k + 1) / 8)), (prof[j][0] / 8, stripv("steel", (k + 1) / 8))])
    gold = (1.15, 0.86, 0.46)
    for s in (-1, 1):
        pts = [at(0, 0, guard_z + 0.2), at(s * 1.4, 0, guard_z + 0.1), at(s * 2.5, 0, guard_z + 0.55), at(s * 3.1, 0, guard_z + 1.5)]
        tube(p, spline(pts, 12), lambda t: (0.48 * (1 - t) + 0.08) * scale, 8, "steel", "gold", tint=gold, flat=1.0)
    tube(p, [at(0, 0, guard_z - 0.5), at(0, 0, guard_z + 0.7)], [0.62 * scale, 0.5 * scale], 8, "steel", "gold", tint=gold, tip=False)
    grip = [at(0, 0, guard_z + 0.6 + i * 0.3) for i in range(16)]
    tube(p, grip, lambda t: 0.36 * scale * (1 + 0.12 * abs(math.sin(t * 34))), 8, "wood", "grip", tip=False, tint=(0.7, 0.55, 0.5))
    tube(p, [at(0, 0, -1.0), at(0, 0, -0.55), at(0, 0, 0.0), at(0, 0, 0.55)], [0.3 * scale, 0.72 * scale, 0.62 * scale, 0.02], 8, "steel", "gold", tint=gold)
    # a torn strip of the warden's colours, still tied to the guard
    c = p.m("props", "ribbon")
    p.two_sided.add("props_ribbon")
    ids = []
    for i in range(10):
        t = i / 9
        base = at(1.6 + t * 1.2 + math.sin(t * 5) * 0.4, -0.35 - t * 1.0, guard_z - t * 7.5)
        w = (0.75 - 0.45 * t) * scale
        ids.append((c.vert(base + Vector((-w, 0, 0)), (0.55, 0.62, 0.55)), c.vert(base + Vector((w, 0, 0.25)), (0.55, 0.62, 0.55))))
    for i in range(9):
        c.face([ids[i][0], ids[i][1], ids[i + 1][1], ids[i + 1][0]],
               [(i / 9, stripv("canvas", 0.2)), (i / 9, stripv("canvas", 0.5)), ((i + 1) / 9, stripv("canvas", 0.5)), ((i + 1) / 9, stripv("canvas", 0.2))])


def chamber(p, centre, radii, seed, part, tilt=(0, 0)):
    """one beating chamber: grooves running from pole to pole and vessels lying over it"""
    r = random.Random(seed)
    centre = Vector(centre)
    m = p.m("flesh", part)
    rot = Matrix.Rotation(tilt[0], 3, "X") @ Matrix.Rotation(tilt[1], 3, "Y")
    grooves = [(r.uniform(0, TAU), r.uniform(-0.8, 0.8)) for _ in range(5)]

    def point(a, t):
        """t -pi/2 bottom .. pi/2 top"""
        g = max(math.exp(-(angdiff(a, a0 + tw * t) / 0.13) ** 2) for a0, tw in grooves)
        k = 1 - 0.14 * g * math.cos(t) + 0.07 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, t * 2 + seed)))
        egg = 1 - 0.16 * max(0, -math.sin(t))
        return centre + rot @ Vector((math.cos(a) * math.cos(t) * radii[0] * k * egg, math.sin(a) * math.cos(t) * radii[1] * k * egg,
                                      math.sin(t) * radii[2] * k))

    ns, nt = 40, 22
    ts = lambda j: -1.45 + 2.9 * j / nt

    def shade(i, j):
        a, t = i / ns * TAU, ts(j)
        g = max(math.exp(-(angdiff(a, a0 + tw * t) / 0.13) ** 2) for a0, tw in grooves)
        k = (1 - 0.45 * g) * (0.75 + 0.3 * smooth(-1.2, 0.8, t))
        return (k * 1.08, k * 0.95, k * 0.95)

    rep = max(1, round(TAU * radii[0] / TILE["flesh"]))
    grid(m, lambda i, j: point(i / ns * TAU, ts(j)), ns, nt, lambda i, j: (i / ns * rep, j / nt * radii[2] * 3 / TILE["flesh"]), wrap=True, tint=shade)
    for j, sign in ((0, -1), (nt, 1)):
        pole = m.vert(point(0, sign * math.pi / 2), (0.7, 0.6, 0.6))
        for i in range(ns):
            a, b = point(i / ns * TAU, ts(j)), point((i + 1) / ns * TAU, ts(j))
            ia, ib = m.vert(a, (0.7, 0.6, 0.6)), m.vert(b, (0.7, 0.6, 0.6))
            m.face([ia, ib, pole] if sign > 0 else [ib, ia, pole], [(0, 0), (0.05, 0), (0.02, 0.05)])
    for k in range(4):
        a = k / 4 * TAU + r.uniform(-0.4, 0.4)
        drift = r.uniform(-0.9, 0.9)

        def on(u, a=a, drift=drift):
            t = 1.35 - 2.0 * u
            c = point(a + drift * u + 0.12 * math.sin(u * 9), t)
            return c + (c - centre).normalized() * 0.16

        tube(p, [on(i / 18) for i in range(19)], lambda t: radii[0] * 0.1 * (1 - t) + 0.04, 7, "vein", part, ridge=0.1, twist=1.0)
        for j in range(2):
            u0 = r.uniform(0.15, 0.6)
            sg = r.choice((-1, 1))
            arm = []
            for i in range(7):
                v = i / 6
                t = 1.35 - 2.0 * (u0 + 0.2 * v)
                c = point(a + drift * (u0 + 0.2 * v) + sg * 0.75 * v ** 0.7, t)
                arm.append(c + (c - centre).normalized() * 0.1)
            tube(p, arm, lambda t, u0=u0: radii[0] * 0.065 * (1 - u0) * (1 - t) + 0.03, 5, "vein", part)
    # husk valves closed round it, the light showing in the seams between them
    for k in range(7):
        a = k / 7 * TAU + r.uniform(-0.15, 0.15)
        for t0, span, high in ((-1.3, 1.75, 0.66), (-0.1, 1.45, 0.5)):
            if t0 > -1 and k % 2:
                continue
            m2 = p.m("bark", part)
            a_ = a + (0.45 if t0 > -1 else 0)

            def valve(i, j, a_=a_, t0=t0, span=span, high=high):
                u, v = i / 3, j / 6
                t = t0 + span * v
                c = point(a_ + (u - 0.5) * high * (1 - v ** 1.6) + 0.1 * math.sin(v * 3), t)
                return c + (c - centre).normalized() * (0.14 + 0.5 * v ** 3 + 0.12 * (1 - abs(u - 0.5) * 2))

            grid(m2, valve, 3, 6, lambda i, j: (i / 3 * 0.5 + k * 0.2, j / 6 * 1.2), tint=lambda i, j: (0.5 + 0.06 * j, 0.3 + 0.035 * j, 0.28 + 0.032 * j))
    p.beat.add(f"flesh_{part}")
    p.beat.add(f"growth_{part}")
    p.beat.add(f"bark_{part}")


def heart(name, seed):
    p = Piece(name)
    r = random.Random(seed)
    mound(p, (0, 0, -0.8), 9.0, 5.2, seed, folds=15, ns=64, nt=20)
    mound(p, (-6.0, -3.0, -0.5), 3.6, 3.0, seed + 1, folds=8)
    mound(p, (6.5, -1.5, -0.5), 4.2, 3.8, seed + 2, folds=9)
    mound(p, (2.0, 6.0, -0.5), 5.0, 4.5, seed + 3, folds=9)
    chamber(p, (-2.0, -0.6, 8.4), (5.4, 4.8, 6.8), seed + 4, "beat1", (0.06, -0.34))
    chamber(p, (4.6, -0.8, 5.6), (3.0, 2.8, 3.4), seed + 5, "beat2", (0.2, 0.55))
    chamber(p, (2.0, 2.6, 11.4), (3.8, 3.4, 3.6), seed + 6, "beat3", (-0.34, 0.25))
    # the husk split where the blade went in: splinters standing round it, fine roots hanging from the break
    for k in range(9):
        a = k / 9 * TAU
        c = Vector((-0.2, -0.3, 14.3))
        d = Vector((math.cos(a), math.sin(a) * 0.7, 0))
        tube(p, [c + d * 0.9 - UP * 1.0, c + d * 1.4 + UP * r.uniform(0.5, 1.4), c + d * 2.2 + UP * r.uniform(0.3, 2.0)], [0.29, 0.16, 0.01], 4, "vein", "torn",
             mat="bark", tint=(0.66, 0.45, 0.4))
    for k in range(6):
        x = -2.6 + k * 0.85 + r.uniform(-0.3, 0.3)
        low = r.uniform(6.0, 11.0)
        pts = [(x * 0.5, -1.4, 14.2), (x * 1.0, -3.6, 13.0), (x * 1.2, -5.0, (13.0 + low) / 2), (x * 1.25 - 0.6, -5.4, low)]
        tube(p, spline(pts, 9), lambda t: 0.14 * (1 - t) + 0.008, 4, "vein", "drip", tint=(0.6, 0.45, 0.42), cap=False)
    # the great vessels: out of the chambers' crowns, over and down into the ground
    for k, (start, over, down, rr) in enumerate((
            ((-4.0, -0.3, 12.6), (-8.5, 0.5, 15.0), (-12.5, -1.0, -0.8), 1.25),
            ((4.6, 0.0, 11.0), (9.5, -1.5, 13.0), (12.0, -5.0, -0.8), 1.05),
            ((0.8, 3.6, 13.0), (0.0, 9.0, 17.0), (-3.0, 13.0, -0.8), 1.35),
            ((-2.0, 0.6, 12.8), (1.0, -1.0, 15.6), (3.4, 0.0, 11.4), 0.7))):
        s, o, d = Vector(start), Vector(over), Vector(down)
        pts = [s - Vector((0, 0, 1.2)), s + Vector((0, 0, 1.0)), o, o.lerp(d, 0.55) + Vector(((d.x - o.x) * 0.25, 0, 1.0)), d]
        q = spline(pts, 40)
        tube(p, q, lambda t, rr=rr: rr * (1.15 - 0.65 * t) * (1 + 0.5 * smooth(0.86, 1.0, t)) * (1 + 0.1 * noise.noise(Vector((t * 9, rr * 5, 0)))), 12, "vein", "aorta",
             ridge=0.09, lobes=5, twist=0.5, red=True)
        if d.z < 2:
            mound(p, (d.x, d.y, -0.5), rr * 2.0, rr * 1.5, seed + k + 8, folds=7, ns=20, nt=8, part="collar")
            away = Vector((d.x, d.y, 0)).normalized()
            occ = []
            for j in (-1, 1):
                side = Matrix.Rotation(j * 0.9, 3, "Z") @ away
                vein(p, [Vector((d.x, d.y, 0)) + side * rr, Vector((d.x, d.y, 0)) + side * 4.5, Vector((d.x, d.y, 0)) + side * 6 + away * 3],
                     rr * 0.5, seed + k * 3 + j, forks=2, occupied=occ)
    for k in range(10):
        a = k / 10 * TAU + r.uniform(-0.2, 0.2)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        pts = [d * 4.0 + UP * r.uniform(5.0, 7.5), d * 7.4 + s * r.uniform(-1, 1) + UP * r.uniform(2.6, 4.2), d * 10.0 + s * r.uniform(-1.5, 1.5) + UP * 0.9,
               d * 13.5 + s * r.uniform(-2, 2) - UP * 0.5]
        r0 = r.uniform(0.7, 1.15)
        tube(p, spline(pts, 24), lambda t, r0=r0: r0 * (1 - t) ** 0.6 + 0.12, 9, "vein", "buttress", red=k % 2 == 0)
    sword(p, (0.4, 0.4, 31.0), 1.3)
    for k in (0, 2, 4, 5):
        a = k / 7 * TAU + 0.3
        d = Vector((math.cos(a), math.sin(a), 0))
        coil(p, [d * 3.5 + UP * 5.5, d * 6.4 + Vector((-d.y, d.x, 0)) * 1.2 + UP * 4.0, d * 8.2 - Vector((-d.y, d.x, 0)) * 0.6 + UP * 1.6,
                 d * 9.8 + UP * 0.5, d * 11 - UP * 0.6], r.uniform(0.6, 0.85), 0.35, seed + k, part="gut", red=True)
    for key, m in p.meshes.items():
        if key.startswith(("flesh_beat", "growth_beat")):
            m.tint = [(c[0] * 1.6, c[1] * 0.74, c[2] * 0.68) for c in m.tint]
    p.box((0, 0.5, 4.0), (15, 13, 8))
    p.box((0, 1.0, 10.5), (9, 8, 6))
    return p


def cloth(p, pos, nu, nv, uv, holes=(), tint=(1, 1, 1), part="cloth", rim=True, seed=0):
    """a canvas sheet pos(u, v) with round ragged holes: the cells round each are pulled onto its outline and frayed"""
    r = random.Random(seed)
    m = p.m("props", part)

    def radius(h, ang):
        return 1 + 0.22 * noise.noise(Vector((math.cos(ang) * 2.2, math.sin(ang) * 2.2, h[0] * 9 + h[1] * 7)))

    def snapped(u, v):
        for h in holes:
            du, dv = (u - h[0]) / h[2], (v - h[1]) / h[3]
            d = math.hypot(du, dv)
            ang = math.atan2(dv, du)
            edge = radius(h, ang)
            if d < edge:
                return h[0] + math.cos(ang) * edge * h[2], h[1] + math.sin(ang) * edge * h[3], True
        return u, v, False

    ids, cut = [], []
    for j in range(nv + 1):
        row, flags = [], []
        for i in range(nu + 1):
            u, v, hit = snapped(i / nu, j / nv)
            c = tint(u, v) if callable(tint) else tint
            row.append(m.vert(pos(u, v), c))
            flags.append(hit)
        ids.append(row)
        cut.append(flags)
    for j in range(nv):
        for i in range(nu):
            quad = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
            if sum(cut[b][a] for b, a in quad) >= 3:
                continue
            m.face([ids[b][a] for b, a in quad], [uv(a / nu, b / nv) for b, a in quad])
    for h in holes if rim else ():
        ring = []
        for k in range(17):
            ang = k / 16 * TAU
            e = radius(h, ang)
            ring.append(pos(min(max(h[0] + math.cos(ang) * e * h[2], 0), 1), min(max(h[1] + math.sin(ang) * e * h[3], 0), 1)))
        tube(p, ring, [0.05] * 17, 3, "canvas", "frays", tint=(0.42, 0.34, 0.27), tip=False, cap=False)
        for k in range(5):
            a = ring[r.randrange(16)]
            tube(p, [a, a + Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), -r.uniform(0.25, 0.7)))], [0.035, 0.008], 3, "canvas", "frays",
                 tint=(0.55, 0.46, 0.36), cap=False)


def tent(name, seed):
    """a bandit's tent, half sunk: canvas sagging from its ridge to the pegs, one flap thrown back, the root mass pressing
    one side in; a lantern still burns inside"""
    p = Piece(name)
    r = random.Random(seed)
    L, W, H = 10.0, 4.6, 6.0

    def ridge(v):
        """v 0 front (-y) .. 1 back"""
        return Vector((1.2 * v * v, -L / 2 + L * v, H * (1 - 0.6 * v ** 1.6) - 0.85 * math.sin(v * math.pi)))

    def side(u, v, s):
        """u 0 ridge .. 1 ground"""
        top = ridge(v)
        peg = abs(math.sin(v * math.pi * 3))
        foot = Vector((s * (W + 0.55 * (1 - peg)) * (1 - 0.1 * v) + 1.0 * v * v, -L / 2 + L * v, -0.3 + 0.75 * (1 - peg) * (s < 0)))
        q = top.lerp(foot, u)
        hang = math.sin(math.pi * u) ** 0.9
        sag = hang * (0.75 + 0.45 * (1 - peg))
        fold = 0.2 * math.sin(v * 19 + u * 2.5 + s) * u ** 1.2 * (1 - 0.5 * u * u) + 0.09 * math.sin((u * 1.4 - v * 1.9) * 11) * hang
        q.x -= s * (sag * 0.62 - fold)
        q.z -= sag * 0.6
        if s > 0:
            push = math.exp(-((u - 0.55) / 0.27) ** 2 - ((v - 0.68) / 0.24) ** 2)
            q.x -= 2.6 * push
            q.z -= 0.7 * push
        q.z = max(q.z, -0.4)
        return q

    def shade(u, v, s=0):
        stain = smooth(0.0, 0.45, noise.noise(Vector((u * 3.2, v * 4.0, s * 5.0))))
        k = (0.86 - 0.42 * stain) * (1 - 0.35 * smooth(0.72, 1.0, u))
        red = max(smooth(0.6, 0.95, v), smooth(0.8, 1.0, u) * 0.6)
        return (k * (0.95 - 0.12 * red), k * (0.97 - 0.45 * red), k * (1 - 0.48 * red))

    uvs = lambda u, v: (v * L / 30, stripv("canvas", 1 - u))
    holes = {-1: ((0.46, 0.3, 0.14, 0.085), (0.24, 0.64, 0.085, 0.055)), 1: ((0.6, 0.27, 0.11, 0.07), (0.3, 0.46, 0.07, 0.05), (0.74, 0.5, 0.065, 0.045))}
    for s in (-1, 1):
        # u is the first coordinate here, so that the winding faces outward on both sides
        if s < 0:
            cloth(p, lambda u, v: side(u, v, -1), 16, 20, uvs, holes[s], lambda u, v: shade(u, v, -1), seed=seed)
        else:
            cloth(p, lambda v, u: side(u, v, 1), 20, 16, lambda v, u: uvs(u, v), [(v, u, b, a) for u, v, a, b in holes[s]],
                  lambda v, u: shade(u, v, 1), seed=seed + 1)
    apex = ridge(0.0)

    def flap(u, v):
        """the flap still hanging: u down from the apex, v from the side edge to the middle"""
        edge = apex.lerp(side(1.0, 0.0, -1), u)
        mid = apex.lerp(Vector((-0.35, -L / 2 - 0.25, -0.25)), u)
        q = edge.lerp(mid, v)
        q.y -= math.sin(math.pi * u) * (0.15 + 0.3 * abs(math.sin(v * 7))) + 0.12 * math.sin(v * 13) * u
        q.z -= math.sin(math.pi * v) * 0.3 * u
        return q

    cloth(p, lambda u, v: flap(u, v), 14, 12, lambda u, v: (v * 0.16, stripv("canvas", 1 - u)), ((0.62, 0.42, 0.11, 0.14),), tint=lambda u, v: (0.55, 0.51, 0.47), seed=seed + 2)

    def thrown(u, v):
        """the other flap, flung back over its own side: it hangs from the front edge and rolls outward"""
        edge = apex.lerp(side(1.0, 0.0, 1), u)
        back = side(min(1.0, u * 0.82), 0.3 * u ** 0.7, 1) + Vector((0.55, 0, 0.15))
        q = edge.lerp(back, v)
        q.x += math.sin(math.pi * v) * 0.75 * u
        q.y -= math.sin(math.pi * v) * 0.55 * u + 0.14 * math.sin(u * 11) * v
        return q

    cloth(p, lambda u, v: thrown(u, v), 14, 12, lambda u, v: (v * 0.16 + 0.3, stripv("canvas", 1 - u)), ((0.7, 0.55, 0.1, 0.13),), tint=lambda u, v: (0.62, 0.58, 0.54), seed=seed + 3)
    cloth(p, lambda u, v: ridge(1.0).lerp(side(1.0, 1.0, -1).lerp(side(1.0, 1.0, 1), v), u) + Vector((0, 0.3 * math.sin(math.pi * u), 0)), 8, 10,
          lambda u, v: (v * 0.6, stripv("canvas", 1 - u)), tint=lambda u, v: (0.45, 0.3, 0.27), seed=seed + 4)
    p.two_sided.update(("props_cloth", "props_frays"))
    # hems: a rope sewn into every free edge
    for s in (-1, 1):
        tube(p, [side(1.0, i / 20, s) for i in range(21)], [0.075] * 21, 3, "canvas", "frays", tint=(0.5, 0.4, 0.3), tip=False, cap=False)
    tube(p, [flap(i / 10, 1.0) for i in range(11)], [0.08] * 11, 3, "canvas", "frays", tint=(0.6, 0.5, 0.38), tip=False, cap=False)
    tube(p, [thrown(i / 10, 1.0) for i in range(11)], [0.08] * 11, 3, "canvas", "frays", tint=(0.6, 0.5, 0.38), tip=False, cap=False)
    for v in (0.02, 0.98):
        top = ridge(v)
        tube(p, [Vector((top.x, top.y, -0.8)), top + UP * 0.9], [0.26, 0.2], 6, "wood", "wood", tip=False)
    tube(p, [ridge(i / 10) + UP * 0.1 for i in range(11)], [0.16], 6, "wood", "wood", tip=False)
    for s in (-1, 1):
        for v in (1 / 6, 0.5):
            eave = side(1.0, v, s)
            peg = Vector((s * (W + 1.9), eave.y - 0.5, 0))
            tube(p, [eave, eave.lerp(peg, 0.5) - UP * 0.1, peg + UP * 0.3], [0.06], 3, "straw", "rope", tip=False, tint=(0.7, 0.6, 0.5))
            tube(p, [peg - UP * 0.4, peg + Vector((s * 0.3, 0, 0.8))], [0.17, 0.12], 5, "wood", "wood", tip=False)
    # the lantern
    lamp = Vector((-0.4, -L / 2 + 2.2, 2.5))
    g = p.m("glow", "lamp")

    def lamp_pos(i, j):
        a = i / 8 * TAU
        rr = (0.1, 0.24, 0.26, 0.11)[j]
        return lamp + Vector((math.cos(a) * rr, math.sin(a) * rr, (-0.32, -0.2, 0.18, 0.32)[j]))

    grid(g, lamp_pos, 8, 3, lambda i, j: (i / 8, j / 3), wrap=True)
    for q in range(4):
        a = q / 4 * TAU
        d = Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, 0))
        tube(p, [lamp + d * 0.5 - UP * 0.62, lamp + d - UP * 0.1, lamp + d * 0.4 + UP * 0.72], [0.05], 4, "steel", "iron", tip=False, tint=(0.35, 0.32, 0.3))
    tube(p, [lamp + UP * 0.7, ridge(0.22)], [0.035], 4, "steel", "iron", tip=False, tint=(0.3, 0.28, 0.27))
    mound(p, (1.2, L / 2 - 1.2, -0.5), 5.2, 4.2, seed, folds=10, lean=(-0.8, -2.0))
    mound(p, (-3.4, L / 2 - 1.5, -0.4), 2.6, 1.9, seed + 1, folds=7)
    mound(p, (W + 0.3, 0.6, -0.5), 2.0, 1.4, seed + 2, folds=6)
    occ = []
    for k, pts in enumerate(([(2.5, 5.5, 0), (5.8, 1.5, 0), (5.0, -5.5, 0)], [(-2.5, 5.0, 0), (-6.0, 2.0, 0), (-6.8, -3.0, 0)])):
        vein(p, pts, 0.8, seed + k, forks=2, occupied=occ)
    for k, pts in enumerate(([(2.0, 6.0, 1.0), (2.8, 3.2, 3.0), (0.6, 2.0, 4.6), (-1.8, 1.0, 3.0), (-3.4, 0.2, 1.4)],
                             [(0.0, 5.5, 1.5), (0.7, 3.8, 4.0), (0.4, 0.8, 4.8), (0.1, -1.0, 4.9)])):
        tube(p, spline(pts, 24), lambda t: 0.42 * (1 - t) + 0.05, 7, "vein", "grab", ridge=0.12, twist=1.3)
    for k, x in enumerate((-2.6, 1.4)):
        pts = [(x * 2.6, -1.0 - k, -0.5), (x * 1.6, -1.5 - k, 2.2), (x * 0.4, -2.0 - k * 0.8, 5.2 - k), (-x * 0.7, -1.2, 3.6), (-x * 1.5, -0.6, 2.0)]
        tube(p, spline(pts, 30), lambda t: 0.45 * (1 - t) ** 0.7 + 0.04, 7, "vein", "grab", ridge=0.14, twist=1.5)
    # what was left outside: a crate on its side
    for k, (c, size) in enumerate((((-5.4, -3.6, 0.55), (1.5, 1.3, 1.3)), ((-5.0, -3.3, 1.55), (1.0, 0.95, 0.8)))):
        m = p.m("props", "crate")
        rot = Matrix.Rotation(0.4 + k * 0.5, 3, "Z") @ Matrix.Rotation(0.12, 3, "X")
        cv = [Vector(c) + rot @ Vector((x * size[0] / 2, y * size[1] / 2, z * size[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        ids = [m.vert(v) for v in cv]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            m.face([ids[i] for i in f], [(0, stripv("wood", 0.05)), (0.18, stripv("wood", 0.05)), (0.18, stripv("wood", 0.95)), (0, stripv("wood", 0.95))])
        for e in ((0, 2), (2, 6), (6, 4), (4, 0), (1, 3), (3, 7), (7, 5), (5, 1), (0, 1), (2, 3), (6, 7), (4, 5)):
            tube(p, [cv[e[0]], cv[e[1]]], [0.09], 4, "wood", "crate", tip=False, tint=(0.6, 0.5, 0.45))
    # pulled in by the far end
    for k, (x, v) in enumerate(((-1.6, 0.55), (1.0, 0.7), (2.4, 0.4))):
        top = ridge(v)
        strand(p, (top.x + x, top.y, max(0.4, top.z * 0.7)), (2.6 + x, L / 2 + 0.4, 1.0 + k * 0.4), 0.3, 0.45, "pull", "vein", (0.9, 0.8, 0.8), 10)
    p.box((0.3, 0.5, 2.0), (6.4, 9.0, 4.0))
    return p


def board(p, centre, size, yaw, roll, part="boards", strip="wood", tint=(1, 1, 1), jag=0.0, seed=0):
    """a plank with chamfered, ragged ends; long side along x"""
    m = p.m("props", part)
    r = random.Random(seed)
    L, T, H = size
    rot = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(roll, 3, "Y")
    c = Vector(centre)
    outline = [(-L / 2, -H / 2 * 0.8), (-L / 2 * 0.95, -H / 2), (L / 2 * 0.94, -H / 2), (L / 2 + jag * r.random(), -H * 0.15), (L / 2 * 0.93, H * 0.08),
               (L / 2 + jag * r.random(), H * 0.3), (L / 2 * 0.96, H / 2), (-L / 2 * 0.96, H / 2), (-L / 2 - jag * r.random(), H * 0.1)]
    front = [m.vert(c + rot @ Vector((x, -T / 2, z)), tint) for x, z in outline]
    back = [m.vert(c + rot @ Vector((x, T / 2, z)), tint) for x, z in outline]
    uv = lambda x, z: (x / 8 + seed * 0.21, stripv(strip, min(max(z / H + 0.5, 0), 1)))
    m.face(front, [uv(x, z) for x, z in outline])
    m.face(back[::-1], [uv(x, z) for x, z in outline][::-1])
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        m.face([front[j], front[i], back[i], back[j]], [uv(*outline[j]), uv(*outline[i]), uv(outline[i][0], outline[i][1] + T), uv(outline[j][0], outline[j][1] + T)])


def signpost(name, seed):
    """the warning: a leaning post, a board nailed crooked over the old way mark, a red slash painted across it"""
    p = Piece(name)
    r = random.Random(seed)
    tube(p, [(0.1, 0, -0.8), (0, 0, 2.5), (-0.18, 0.05, 5.0), (-0.3, 0.1, 6.6)], [0.42, 0.36, 0.32, 0.26], 7, "wood", "post", tip=False, ridge=0.06, lobes=4)
    board(p, (0.2, -0.36, 5.0), (4.4, 0.24, 1.5), 0.0, 0.1, jag=0.35, seed=1, tint=(1.25, 1.15, 1.0))
    board(p, (-0.3, -0.34, 3.4), (3.0, 0.2, 0.75), 0.08, -0.2, jag=0.5, seed=2, tint=(0.9, 0.82, 0.72))
    for k, roll in enumerate((0.62, -0.68)):
        board(p, (0.15, -0.5 - k * 0.012, 5.02), (2.3, 0.03, 0.26), 0.0, roll, part="paint", strip="canvas", tint=(0.55, 0.09, 0.09), jag=0.25, seed=3 + k)
    for x, z in ((-1.7, 5.3), (1.9, 4.75), (-0.15, 5.6), (-0.3, 4.4), (-1.4, 3.6), (0.8, 3.25)):
        tube(p, [(x, -0.46, z), (x, -0.62, z - 0.02)], [0.11, 0.1], 6, "steel", "nails", tip=False, tint=(0.4, 0.36, 0.34))
    for k in range(3):
        pts = [(math.cos(i * 0.9 + k * 2) * 0.46, math.sin(i * 0.9 + k * 2) * 0.46, -0.3 + i * 0.2 + k * 0.1) for i in range(int(10 + 4 * k))]
        tube(p, pts, lambda t: 0.3 * (1 - t) + 0.04, 6, "vein", "creep")
    vein(p, [(0.3, 0.3, 0), (2.0, 1.8, 0), (2.4, 4.0, 0)], 0.6, seed, part="creep", forks=3)
    tube(p, spline([(1.6, 0.4, -0.3), (1.9, -0.5, 2.4), (1.0, -0.75, 4.4), (-0.6, -0.7, 5.4), (-1.6, -0.2, 6.3)], 24), lambda t: 0.3 * (1 - t) + 0.04, 6, "vein", "creep", twist=1.4)
    mound(p, (0.2, 0.2, -0.3), 1.5, 1.2, seed, folds=6, ns=18, nt=7, part="foot")
    p.box((0, 0, 3.0), (0.8, 0.8, 6.0))
    return p


def build_all():
    pieces = [
        vein_run("VeinRunA", 3, 22.0, 1.05), vein_run("VeinRunB", 8, 17.0, 0.8), vein_run("VeinRunC", 14, 11.0, 0.45),
        mound_piece("MoundSmall", 21, 1.8, 1.3), mound_piece("MoundMid", 22, 3.2, 2.6, 2), mound_piece("MoundLarge", 29, 5.4, 4.6, 3), gut_feed("GutFeedA", 201, 13.0), gut_feed("GutFeedB", 207, 11.0, 4.5, 1.15),
        guts("Guts", 31), root_knot("RootKnot", 33, 3.0), tuft("TuftA", 41), tuft("TuftB", 43, 6, 1.4),
        grass("GrassA", 51, 12, 1.35), grass("GrassB", 52, 8, 0.75), grass("GrassC", 53, 16, 2.0),
        
        nest("Nest", 71), rib_arch("RibArch", 81, 33.0, 12.0, 1.6), rib_arch("RibArchLow", 85, 24.0, 10.0, -2.4, 0.56),
        tree("DeadTreeA", 92, 35.0, 3.6, 12.0), tree("DeadTreeB", 95, 27.0, 2.6, 9.0), tree("SickTree", 97, 24.0, 2.1, 4.0, "sick"),
        sac_cluster("SacClusterBig", 63, 4.0, 1.7), sac_cluster("SacCluster", 64, 2.6, 1.0), egg_bed("EggBed", 66), cilia("CiliaA", 131, 20),
        cilia("CiliaB", 137, 14), maw("Maw", 141), maw("MawSmall", 143, 1.5), rib_shards("RibShards", 151), sinew("Sinew", 161),
        great_mass("GreatMass", 171),
        heart("Heart", 101), tent("Tent", 111), signpost("Signpost", 121),
    ]
    return {p.name: p for p in pieces}


# ---------------------------------------------------------------- to Blender objects

def rays(n):
    out = []
    for i in range(n):
        z = (i + 0.5) / n
        a = i * 2.399963
        s = math.sqrt(1 - z * z)
        out.append(Vector((math.cos(a) * s, math.sin(a) * s, z)))
    return out


def occlusion(objs, reach=3.5, n=20, ground=True):
    """vertex colours: the tint the shape asked for, times how open the spot is, darker and wetter near the ground"""
    verts, faces = [], []
    for o in objs:
        base = len(verts)
        verts += [v.co.copy() for v in o.data.vertices]
        faces += [[base + i for i in f.vertices] for f in o.data.polygons if not o.name.startswith("leaf")]
    if ground:
        k = len(verts)
        verts += [Vector((-200, -200, -0.02)), Vector((200, -200, -0.02)), Vector((200, 200, -0.02)), Vector((-200, 200, -0.02))]
        faces.append([k, k + 1, k + 2, k + 3])
    tree_ = BVHTree.FromPolygons(verts, faces)
    hemi = rays(n)
    for o in objs:
        me = o.data
        tint = me.attributes["tint"].data
        normals = [Vector((0, 0, 0)) for _ in me.vertices]
        for f in me.polygons:
            for i in f.vertices:
                normals[i] += f.normal * f.area
        cols = []
        for i, v in enumerate(me.vertices):
            nr = normals[i].normalized() if normals[i].length > 0 else UP
            if o.name.startswith("leaf") or "cloth" in o.name or "web" in o.name or "|Grass" in o.name:
                ao = 1.0
            else:
                turn = UP.rotation_difference(nr).to_matrix()
                start = v.co + nr * 0.04
                hit = 0.0
                for d in hemi:
                    res = tree_.ray_cast(start, turn @ d, reach)
                    if res[0] is not None:
                        hit += 1 - res[3] / reach * 0.6
                ao = 1 - 0.8 * hit / n
            low = 0.72 + 0.28 * smooth(0.0, 2.6, v.co.z) if ground else 1.0
            k = (0.22 + 0.78 * max(ao, 0) ** 1.5) * low
            t = tint[i].vector
            cols.append((min(t[0] * k, 1.0), min(t[1] * k * (0.96 + 0.04 * low), 1.0), min(t[2] * k, 1.0), 1.0))
        attr = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        li = 0
        for f in me.polygons:
            for i in f.vertices:
                attr.data[li].color_srgb = cols[i]
                li += 1


# share of the built triangles each piece keeps (first name that fits): least where it is far, small or mostly hidden
KEEP = {"Heart": 0.28, "GreatMass": 0.15, "DeadTree": 0.24, "SickTree": 0.34, "SacCluster": 0.4, "EggBed": 0.45, "Nest": 0.45,
        "Cilia": 0.24, "RibArchLow": 0.34, "RibArch": 0.36, "Tent": 0.5, "Signpost": 0.6, "VeinRun": 0.24, "Mound": 0.26,
        "Tuft": 0.24, "Maw": 0.24, "Root": 0.3, "RibShards": 0.25, "Sinew": 0.4, "Gut": 0.36}


def realise(piece, collection, materials, ao=True, ground=True):
    if piece.name.startswith("Grass"):
        ao, ground = True, False
    """one object per mesh of the piece"""
    objs = {}
    for key, m in piece.meshes.items():
        if not m.f:
            continue
        me = bpy.data.meshes.new(f"{key}")
        me.from_pydata(m.v, [], m.f)
        me.validate()
        attr = me.attributes.new("tint", "FLOAT_VECTOR", "POINT")
        for i, t in enumerate(m.tint):
            attr.data[i].vector = t
        layer = me.uv_layers.new(name="UVMap")
        li = 0
        for poly, uvs in zip(me.polygons, m.uv):
            for k in range(poly.loop_total):
                layer.data[li].uv = uvs[k]
                li += 1
            poly.use_smooth = True
        sharp = {"props": 35, "bark": 55, "glow": 30, "ember": 60, "stone": 38, "gear": 38, "flags": 38}.get(m.mat)
        if sharp:
            me.set_sharp_from_angle(angle=math.radians(sharp))
        me.materials.append(materials[m.mat] if key != "leaf_leaves_dry" else materials["leaf_dry"])
        o = bpy.data.objects.new(f"{key}", me)
        o.name = f"{m.mat}|{piece.name}|{key}"
        collection.objects.link(o)
        keep = getattr(piece, "keep", None) or next((v for k, v in KEEP.items() if piece.name.startswith(k)), 0.5)
        if m.mat == "props":
            keep = max(keep, 0.8)
        # what tears and what is meant to be pointed loses its shape when collapsed
        if key in piece.opens or "teeth" in key or key.startswith(("growth_egg", "ember")):
            keep = 1.0
        buried = getattr(piece, "buried", True) and not piece.name.startswith(("Ground", "Sac", "Sinew")) and key not in piece.opens
        if buried:
            bm = bmesh.new()
            bm.from_mesh(me)
            gone = [f for f in bm.faces if all(v.co.z < -0.3 for v in f.verts)]
            bmesh.ops.delete(bm, geom=gone, context="FACES")
            bm.to_mesh(me)
            bm.free()
        if keep < 1 and len(me.polygons) > 90 and not piece.name.startswith(("Grass", "Ground")) and "cloth" not in key and "boards" not in key and "web" not in key:
            mod = o.modifiers.new("less", "DECIMATE")
            mod.ratio = keep
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=mod.name)
        if not me.polygons:
            bpy.data.objects.remove(o)
            continue
        objs[key] = o
    if ao:
        occlusion(list(objs.values()), ground=ground)
    return objs


def tris(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)
