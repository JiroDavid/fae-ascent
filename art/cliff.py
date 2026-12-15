"""City island as one mass of chunky faceted rocks, after the module-rock sheet: no flat surfaces anywhere. The top is rock too,
sloping slowly from the high castle end in the west down to the harbour in the east, stepped and uneven like natural ground.
Buildings and floors get built around that surface later. Rim rows lean outward and drop to the sea; foot boulders sit in the water."""
import math
import random

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
from mathutils import noise
from mathutils.kdtree import KDTree

STONE = tints("CAC3B4", "BDB6A8", "D3CCBC", "C2BBAC", "CFC7B5", "B8B1A3")
WARM = tints("D2C5AB", "C6B99F", "DACDB2")
SHADE = tints("7B7772", "6F6B67", "85807A")
MOSS = tints("7C8F58", "6E8350", "8A9C60")
R = random.Random(11)
BX, BY = 1150, 470
BUCKET = 200
CHANNELS = 16


def sadd(a, verts, col):
    c = sum((Vector(v) for v in verts), Vector()) / len(verts)
    xb = max(0, min(CHANNELS - 1, int((c.x + 1400) / BUCKET)))
    a.secs[xb * 2 + (1 if c.y > 0 else 0)].add(verts, [tuple(range(len(verts)))], col)


def wob(t):
    return 1 + 0.07 * math.sin(t * 3 + 0.6) + 0.05 * math.sin(t * 5 + 2.1) + 0.03 * math.sin(t * 8)


def edge_point(t, k=1.0):
    w = wob(t)
    d = math.atan2(math.sin(t - 0.28), math.cos(t - 0.28))
    w *= 1 - 0.14 * math.exp(-(d / 0.2) ** 2)
    return BX * k * w * math.cos(t), BY * k * w * math.sin(t)


def inside(x, y):
    t = math.atan2(y / BY, x / BX)
    ex, ey = edge_point(t)
    return math.hypot(x, y) / max(1.0, math.hypot(ex, ey))


def top(x, y):
    u = max(0.0, min(1.0, (x + BX) / (2 * BX)))
    base = 250 - 30 * min(1, u / 0.3) - 180 * max(0.0, (u - 0.3) / 0.7) ** 1.15
    base += 22 * noise.noise(Vector((x * 0.004, y * 0.004, 2.0)))
    r = inside(x, y)
    return base - 90 * max(0.0, r - 0.82) / 0.18


def block(a, log, seed, hx, hy, hz, m, cliff=False, mossy=0.0, bevel=0.035, j=0.2):
    rng = random.Random(seed)
    pts = []
    p = 4.0
    for _ in range(26):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))
        d = d / (abs(d.x) ** p + abs(d.y) ** p + abs(d.z) ** p) ** (1 / p)
        z = max(-0.92, min(0.86, d.z))
        nar = 0.8 if (cliff and z < 0) else 1.0
        pts.append(Vector((d.x * hx * nar, d.y * hy * nar, z * hz)))
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    res = bmesh.ops.convex_hull(bm, input=vs)
    junk = res.get("geom_interior", []) + res.get("geom_unused", [])
    bmesh.ops.delete(bm, geom=list({g for g in junk if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(7), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(hx, hy, hz) * bevel, segments=1, affect="EDGES", profile=0.5)
    base = rng.choice(WARM if rng.random() < 0.25 else STONE)
    tone = rng.uniform(0.93, 1.05)
    for f in bm.faces:
        n = f.normal
        c = f.calc_center_median()
        if n.z < -0.2:
            col = rng.choice(SHADE)
        elif n.z > 0.6 and mossy and rng.random() < mossy:
            col = rng.choice(MOSS)
        else:
            lift = 0.05 * max(0.0, n.z) - 0.04 * max(0.0, -n.z)
            col = tuple(max(0, min(1, v * tone + lift)) for v in base[:3]) + (1.0,)
        verts = [tuple(m @ v.co) for v in f.verts]
        sadd(a, verts, col)
        nn = (m.to_3x3() @ n).normalized()
        log.append((sum((Vector(v) for v in verts), Vector()) / len(verts), nn, seed))
    bm.free()


def place(x, y, z, yaw, tilt=0.0, tilt_dir=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt_dir, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(-tilt_dir, 4, "Z")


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
    seed = 1000
    # top and body: one continuous faceted rock surface following the sloping ground, skirt down behind the rim rocks
    nr, ns = 15, 150
    LIP = 0.93
    grid = []
    for ri in range(nr + 1):
        f = ri / nr
        row = []
        for i in range(ns):
            ta = 2 * math.pi * i / ns
            x, y = edge_point(ta, LIP * f)
            jit = 7 * noise.noise(Vector((x * 0.02, y * 0.02, 7.0))) if ri else 0
            row.append((x, y, top(x, y) + jit))
        grid.append(row)

    def tint(p):
        nz = noise.noise(Vector((p[0] * 0.006, p[1] * 0.006, 3.0)))
        tt = max(0.0, min(1.0, 0.45 + nz * 1.4))
        b = STONE[int(abs(p[0] * 0.05 + p[1] * 0.03)) % len(STONE)]
        m = MOSS[0]
        return tuple(b[c] * (1 - 0.55 * tt) + m[c] * 0.55 * tt for c in range(3)) + (1.0,)

    for ri in range(nr):
        for i in range(ns):
            j = (i + 1) % ns
            p = [grid[ri][i], grid[ri][j], grid[ri + 1][j], grid[ri + 1][i]]
            if ri == 0:
                p = [grid[0][i], grid[1][i], grid[1][j]]
            sadd(a, p, tint(p[0]))
    n_top = 0
    for i in range(ns):
        j = (i + 1) % ns
        k0, k1 = LIP, LIP + 0.05
        pa, pb = grid[nr][i], grid[nr][j]
        low = -90.0
        qa = (*edge_point(2 * math.pi * i / ns, k1), low)
        qb = (*edge_point(2 * math.pi * j / ns, k1), low)
        sadd(a, [pa, qa, qb, pb], SHADE[i % 3])
    # ledges: chunky half-buried blocks on the slope so the top is uneven rock, not a smooth skin
    for _ in range(40):
        x, y = R.uniform(-BX, BX) * 0.85, R.uniform(-BY, BY) * 0.85
        if inside(x, y) > 0.86:
            continue
        s_ = R.uniform(50, 100)
        seed += 1
        tz = top(x, y)
        mm = place(x, y, tz - s_ * 0.3, R.uniform(0, 6.28), R.uniform(0, 0.08), R.uniform(0, 6.28))
        block(a, log, seed, s_, s_ * R.uniform(0.7, 1.1), s_ * 0.55, mm, j=0.16)
        n_top += 1
    # rim cliff: four rows leaning out and dropping to the water
    rows = 4
    for j in range(rows):
        t = R.uniform(0, 0.2)
        guard = 0
        while t < 2 * math.pi and guard < 400:
            guard += 1
            ex, ey = edge_point(t, 1.0)
            nx, ny = ex / BX ** 2, ey / BY ** 2
            ln = math.hypot(nx, ny)
            nx, ny = nx / ln, ny / ln
            tx, ty = -ny, nx
            w = R.uniform(150, 210) * (1 + 0.05 * j)
            reach = 10 + 42 * j + R.uniform(-8, 8)
            px, py = ex * 0.95 + nx * reach, ey * 0.95 + ny * reach
            rim_top = top(ex * 0.93, ey * 0.93)
            tz = rim_top - 6 - (rim_top + 70) * j / rows + R.uniform(-8, 8)
            hz = max(60, (rim_top + 90) / rows * 1.25)
            seed += 1
            mm = place(px, py, tz - hz, math.atan2(ty, tx) + R.uniform(-0.1, 0.1), 0.05 + 0.03 * j, math.atan2(ny, nx))
            block(a, log, seed, w / 2, R.uniform(120, 160), hz, mm, cliff=True, j=0.13)
            # advance along the perimeter by arc length
            e2 = edge_point(t + 0.01, 1.0)
            dt = (w * 0.78) / (math.hypot(e2[0] - ex, e2[1] - ey) / 0.01)
            t += dt * 0.95
    # foot boulders in the water
    t = 0.0
    while t < 2 * math.pi:
        ex, ey = edge_point(t, 1.0)
        nx, ny = ex / BX ** 2, ey / BY ** 2
        ln = math.hypot(nx, ny)
        nx, ny = nx / ln, ny / ln
        t += R.uniform(0.09, 0.18)
        if R.random() < 0.3:
            continue
        reach = rows * 42 + R.uniform(60, 170)
        s = R.uniform(60, 120)
        seed += 1
        mm = place(ex + nx * reach, ey + ny * reach, -10 + R.uniform(-6, 10), R.uniform(0, 6.28), R.uniform(0, 0.15), R.uniform(0, 6.28))
        block(a, log, seed, s, s * R.uniform(0.7, 1.1), s * 0.7, mm, cliff=True)
    # lighthouse outcrop off the east coast
    for i in range(16):
        ang = R.uniform(0, 6.28)
        rr = R.uniform(0, 1) ** 0.6 * 110
        s = R.uniform(80, 130) * (1.3 - rr / 160)
        hh = 120 - rr * 0.7
        seed += 1
        mm = place(1620 + rr * math.cos(ang), 330 + rr * math.sin(ang), hh - s, R.uniform(0, 6.28), R.uniform(0, 0.15), R.uniform(0, 6.28))
        block(a, log, seed, s, s * 0.9, s, mm, cliff=True)
    print("z-fight pairs:", check(log), "faces:", len(log), "top rocks:", n_top)
    return a


ASSETS = [island()]
SOLIDS = publish(ASSETS, 3000)
