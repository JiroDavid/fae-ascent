"""Packed-stone cliff, after the reference: one family of rounded, slightly flattened blocks laid in staggered courses, each course
set back from the one below so the wall leans in. No spikes, no loose slabs; a solid core sits behind the face."""
import math
import random
import sys

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
from mathutils import noise
from mathutils.kdtree import KDTree

STONE = tints("A9A59C", "9E9A92", "B3AFA5", "A4A099", "ADA89D", "9A968E")
SHADE = tints("6F6C69", "7A7774", "666362")
GRASS = tints("6F8450", "7E9358", "688048", "86995F")


SECTORS = 14


def sadd(a, verts, faces, col):
    """Each face goes to the mesh for its slice of the island, so no exported mesh spans the whole landmass."""
    c = sum((Vector(v) for v in verts), Vector()) / len(verts)
    if c.x > 1350:
        idx = SECTORS
    else:
        idx = int(((math.atan2(c.y, c.x) + math.pi) / (2 * math.pi)) * SECTORS) % SECTORS
    a.secs[idx].add(verts, faces, col)


def stone(a, seed, dims, m, log=None, round_n=3.6):
    """A rounded block: a subdivided cube pushed onto a superellipsoid, then lumped a little."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=4, use_grid_fill=True)
    off = Vector((rng.uniform(-40, 40), rng.uniform(-40, 40), rng.uniform(-40, 40)))
    tilt = Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0))
    for v in bm.verts:
        p = v.co.copy()
        k = (abs(p.x) ** round_n + abs(p.y) ** round_n + abs(p.z) ** round_n) ** (1 / round_n)
        q = p / max(k, 1e-6)
        q *= 1 + 0.13 * noise.noise(q * 1.5 + off)
        flat = 1.0 - 0.10 * max(0.0, q.z) * (q.x * tilt.x + q.y * tilt.y)
        v.co = Vector((q.x * dims[0], q.y * dims[1], q.z * dims[2] * flat))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    base = rng.choice(STONE)
    tone = rng.uniform(0.94, 1.04)
    for f in bm.faces:
        n = f.normal
        if n.z < -0.3:
            col = rng.choice(SHADE)
        else:
            lift = 1.0 + 0.07 * max(0.0, n.z) + rng.uniform(-0.012, 0.012)
            col = tuple(min(1.0, c * tone * lift) for c in base[:3]) + (1.0,)
        verts = [tuple(m @ v.co) for v in f.verts]
        sadd(a, verts, [tuple(range(len(verts)))], col)
        if log is not None:
            nn = (m.to_3x3() @ n).normalized()
            log.append((sum((Vector(v) for v in verts), Vector()) / len(verts), nn, seed))
    bm.free()


R = random.Random(5)
BX, BYY = 1150, 520


def outline(t, k=1.0):
    w = 1 + 0.10 * math.sin(t * 3 + 0.6) + 0.07 * math.sin(t * 5 + 2.1) + 0.04 * math.sin(t * 8)
    d = math.atan2(math.sin(t - 0.28), math.cos(t - 0.28))
    w *= 1 - 0.20 * math.exp(-(d / 0.20) ** 2)
    return BX * k * w * math.cos(t), BYY * k * w * math.sin(t)


def table(k):
    pts, total = [], 0.0
    prev = outline(0, k)
    for i in range(1, 1441):
        t = 2 * math.pi * i / 1440
        p = outline(t, k)
        total += math.hypot(p[0] - prev[0], p[1] - prev[1])
        pts.append((total, t))
        prev = p
    return pts, total


def t_at(tab, s):
    lo, hi = 0, len(tab) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if tab[mid][0] < s:
            lo = mid + 1
        else:
            hi = mid
    return tab[lo][1]


def course(a, log, k, z, scale, stagger, skip=0.0):
    tab, total = table(k)
    s = stagger * 120
    heights = []
    while s < total - 60:
        wf = R.uniform(0.72, 1.32)
        half = 52 * scale * wf
        if skip and R.random() < skip:
            s += half * 2 * 0.9
            continue
        t = t_at(tab, (s + half) % total)
        px, py = outline(t, k)
        qx, qy = outline(t + 0.004, k)
        yaw = math.atan2(qy - py, qx - px) + R.uniform(-0.08, 0.08)
        dims = (half, 36 * scale * R.uniform(0.82, 1.18), 31 * scale * R.uniform(0.78, 1.22))
        zz = z + R.uniform(-8, 8)
        m = Matrix.Translation((px, py, zz)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(R.uniform(-0.1, 0.1), 4, "X") @ Matrix.Rotation(R.uniform(-0.06, 0.06), 4, "Y")
        stone(a, R.randrange(1 << 30), dims, m, log, round_n=R.uniform(2.5, 3.3))
        heights.append(zz + dims[2])
        s += half * 2 * 0.9
    return sum(heights) / len(heights)


def ring_course(a, log, cx, cy, rx, ry, z, scale, skip=0.0, stagger=0.0):
    per = 2 * math.pi * math.sqrt((rx * rx + ry * ry) / 2)
    s = stagger * 100
    tops = []
    while s < per - 40:
        wf = R.uniform(0.75, 1.3)
        half = 52 * scale * wf
        if skip and R.random() < skip:
            s += half * 1.8
            continue
        t = (s + half) / per * 2 * math.pi
        px, py = cx + rx * math.cos(t), cy + ry * math.sin(t)
        yaw = math.atan2(ry * math.cos(t), -rx * math.sin(t)) + R.uniform(-0.08, 0.08)
        dims = (half, 36 * scale * R.uniform(0.85, 1.15), 31 * scale * R.uniform(0.8, 1.2))
        zz = z + R.uniform(-6, 6)
        m = Matrix.Translation((px, py, zz)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(R.uniform(-0.1, 0.1), 4, "X")
        stone(a, R.randrange(1 << 30), dims, m, log, round_n=R.uniform(2.5, 3.3))
        tops.append(zz + dims[2])
        s += half * 1.8
    return sum(tops) / len(tops)


def check(log):
    tree = KDTree(len(log))
    for i, (c, n, sid) in enumerate(log):
        tree.insert(c, i)
    tree.balance()
    bad = 0
    for i, (c, n, sid) in enumerate(log):
        for co, j, d in tree.find_range(c, 0.3):
            if j > i and log[j][2] != sid and abs(n.dot(log[j][1])) > 0.9985:
                bad += 1
    return bad


def island():
    a = City("IslandTest", 1024)
    a.secs = [Group(f"IslandTest_Sec{i:02d}") for i in range(SECTORS + 1)]
    base_groups = a.groups
    a.groups = lambda: base_groups() + tuple((f"Sec{i:02d}", g) for i, g in enumerate(a.secs))
    log = []
    rows = [(1.10, 1.75), (1.045, 1.5), (0.995, 1.3), (0.955, 1.15)]
    z, tops = -50.0, []
    for i, (k, scale) in enumerate(rows):
        tops.append(course(a, log, k, z, scale, 0.5 * (i % 2) + R.uniform(0, 0.2)))
        z += 31 * scale * 1.2
    top_z = tops[-1]
    course(a, log, 1.17, -80.0, 2.1, 0.3, 0.12)
    course(a, log, 1.27, -70.0, 1.2, 0.1, 0.3)
    # solid core behind the face
    rings = [(1.14, -140), (1.10, tops[0]), (1.045, tops[1]), (0.995, tops[2]), (0.955, top_z - 6)]
    n = 90
    for (k0, z0), (k1, z1) in zip(rings, rings[1:]):
        for i in range(n):
            ta, tb = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p = [(*outline(ta, k0), z0), (*outline(tb, k0), z0), (*outline(tb, k1), z1), (*outline(ta, k1), z1)]
            sadd(a, p, [(0, 1, 2, 3)], SHADE[i % 3])
    # grass top: concentric rings pulled to the rim, blended tint
    nr, ns = 9, 90
    ringsg = []
    for ri in range(nr + 1):
        f = ri / nr
        row = []
        for i in range(ns):
            ta = 2 * math.pi * i / ns
            x, y = outline(ta, 0.94 * f)
            z = top_z + 8 + 6 * noise.noise(Vector((x * 0.004, y * 0.004, 1.3))) - 4 * f ** 4
            row.append((x, y, z))
        ringsg.append(row)
    for ri in range(nr):
        for i in range(ns):
            j = (i + 1) % ns
            p = [ringsg[ri][i], ringsg[ri][j], ringsg[ri + 1][j], ringsg[ri + 1][i]]
            if ri == 0:
                p = [ringsg[0][i], ringsg[1][i], ringsg[1][j]]
            nz = noise.noise(Vector((p[0][0] * 0.0025, p[0][1] * 0.0025, 5.0)))
            tt = max(0.0, min(1.0, 0.5 + nz * 1.2))
            col = tuple(GRASS[0][c] * (1 - tt) + GRASS[3][c] * tt for c in range(3)) + (1.0,)
            sadd(a, p, [tuple(range(len(p)))], col)
    # terraces: the plaza steps up from the city, the castle higher still, each with its own stone retaining wall
    def terrace(cx, cy, rx, ry, z0, z1, scale):
        nrows = max(1, round((z1 - z0) / (31 * scale * 1.1)))
        last = z0
        for i in range(nrows):
            last = ring_course(a, log, cx, cy, rx - i * scale * 12, ry - i * scale * 10, z0 - 8 + i * 31 * scale * 1.1, scale, 0.0, 0.5 * (i % 2))
        cz = last - 7
        rr = (rx - nrows * scale * 12, ry - nrows * scale * 10)
        for i in range(36):
            pa, pb = 2 * math.pi * i / 36, 2 * math.pi * (i + 1) / 36
            sadd(a, [(cx, cy, cz + 2), (cx + rr[0] * math.cos(pa), cy + rr[1] * math.sin(pa), cz), (cx + rr[0] * math.cos(pb), cy + rr[1] * math.sin(pb), cz)], [(0, 1, 2)], GRASS[0])
        return cz
    terrace(-330, -20, 300, 250, top_z, top_z + 34, 0.95)
    terrace(-800, -90, 300, 260, top_z + 28, top_z + 110, 1.05)
    # lighthouse outcrop, off the east coast
    for i, (rx, sc, zb) in enumerate(((120, 1.5, -70), (92, 1.3, -30), (66, 1.1, 10), (42, 0.9, 48))):
        ring_course(a, log, 1560, 300, rx, rx, zb, sc, 0.0, 0.5 * (i % 2))
    for i in range(8 if any('render.py' in x for x in sys.argv) else 0):
        a0, a1 = math.pi / 8 + i * math.pi / 4, math.pi / 8 + (i + 1) * math.pi / 4
        p0 = (350 + 475 * math.cos(a0), 475 * math.sin(a0))
        p1 = (350 + 475 * math.cos(a1), 475 * math.sin(a1))
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, top_z + 22)
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        a.stonework.box(mid, (ln, 8, 30), (210, 70, 56, 1.0)[:3] + (1.0,), Matrix.Rotation(math.atan2(p1[1] - p0[1], p1[0] - p0[0]), 3, "Z"))
    print("z-fight pairs:", check(log), "faces:", len(log), "course tops:", [round(t) for t in tops])
    return a


ASSETS = [island()]
SOLIDS = publish(ASSETS, 3000)
