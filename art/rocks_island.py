"""A planned test island: rocks are walked around the outline in tiers, each tier resting in the one below, neighbours
overlapping by a set amount. A check reports any faces of two different rocks lying in the same plane (z-fighting)."""
import math
import random

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\rocks.py").read().replace('if __name__ in ("rocks", "rocksheet"):', "if False:"), globals())
from mathutils.kdtree import KDTree

R = random.Random(11)
BYNAME = {n: kw for n, kw in FAMILY}
pick = lambda p: [n for n in BYNAME if n.startswith(p)]
BX, BYY = 720, 470


def outline(t, k=1.0):
    w = 1 + 0.10 * math.sin(t * 3 + 0.6) + 0.07 * math.sin(t * 5 + 2.1) + 0.04 * math.sin(t * 8)
    return BX * k * w * math.cos(t), BYY * k * w * math.sin(t)


def perimeter(k):
    pts, total = [], 0.0
    prev = outline(0, k)
    for i in range(1, 721):
        t = 2 * math.pi * i / 720
        p = outline(t, k)
        total += math.hypot(p[0] - prev[0], p[1] - prev[1])
        pts.append((total, t))
        prev = p
    return pts, total


def at_length(table, s):
    for L, t in table:
        if L >= s:
            return t
    return table[-1][1]


def tier(a, log, names, k, zbase, scale, scale_z, overlap, tops):
    table, total = perimeter(k)
    s = R.uniform(0, 80)
    placed = []
    while s < total - 40:
        name = R.choice(names)
        kw = BYNAME[name]
        sc = R.uniform(*scale)
        szc = R.uniform(*scale_z)
        x0, x1, y0, y1, z0, z1 = rock(a, **kw, measure=True)
        width = (x1 - x0) * sc
        t = at_length(table, s + width * 0.5)
        px, py = outline(t, k)
        t2 = t + 0.01
        qx, qy = outline(t2, k)
        yaw = math.atan2(qy - py, qx - px) + R.uniform(-0.22, 0.22)
        z = zbase - z0 * szc + R.uniform(-5, 5)
        m = Matrix.Translation((px, py, z)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Diagonal((sc, sc * R.uniform(0.9, 1.15), szc, 1))
        rock(a, m=m, log=log, **{**kw, "seed": kw["seed"]})
        placed.append(z + z1 * szc)
        s += width * overlap
    tops.append(sum(placed) / len(placed))
    return tops[-1]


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
    log = []
    tops = []
    t1 = tier(a, log, pick("RockBase") + pick("RockCliff"), 1.04, -40, (2.6, 3.3), (2.8, 3.6), 0.5, tops)
    t2 = tier(a, log, pick("RockBase") + pick("RockSlab"), 0.96, t1 - 70, (2.3, 3.0), (2.4, 3.2), 0.48, tops)
    t3 = tier(a, log, pick("RockSlab") + pick("RockLedge"), 0.90, t2 - 40, (2.4, 3.1), (2.2, 3.0), 0.46, tops)
    top_z = t3
    rings = [(0.99, -90), (0.97, t1 - 30), (0.93, t2 - 10), (0.89, t3 - 14)]
    n = 72
    for (k0, z0), (k1, z1) in zip(rings, rings[1:]):
        for i in range(n):
            ta, tb = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p = [(*outline(ta, k0), z0), (*outline(tb, k0), z0), (*outline(tb, k1), z1), (*outline(ta, k1), z1)]
            a.stonework.add(p, [(0, 1, 2, 3)], UNDER[(i // 3) % 3] if z1 < t2 else GREYS[(i // 4) % 6])
    # grass: a grid pulled inside the rim, lumpy and tinted, sitting just under the rim rocks' tops
    N, M = 28, 20
    from mathutils import noise
    rows = []
    for i in range(N + 1):
        row = []
        for j in range(M + 1):
            u, v = (i / N) * 2 - 1, (j / M) * 2 - 1
            r = math.hypot(u, v)
            ang = math.atan2(v * BYY, u * BX)
            ox, oy = outline(ang, 0.92)
            edge = min(1.0, math.hypot(ox, oy) / max(1e-6, math.hypot(u * BX, v * BYY)))
            k = min(1.0, edge)
            x, y = u * BX * 0.92 * k / max(0.001, 1) , v * BYY * 0.92 * k
            z = top_z - 8 + 5 * noise.noise(Vector((x * 0.006, y * 0.006, 1.3))) - 10 * max(0, r - 0.9)
            row.append((x, y, z))
        rows.append(row)
    for i in range(N):
        for j in range(M):
            p = [rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]]
            n = noise.noise(Vector((p[0][0] * 0.0025, p[0][1] * 0.0025, 5.0)))
            tt = max(0.0, min(1.0, 0.5 + n * 1.2))
            col = tuple(MOSS[1][c] * (1 - tt) + MOSS[2][c] * tt for c in range(3)) + (1.0,)
            a.stonework.add(p, [(0, 1, 2, 3)], col)
    print("z-fight pairs:", check(log), "faces:", len(log), "tier tops:", [round(t) for t in tops])
    return a


ASSETS = [island()]
SOLIDS = publish(ASSETS, 3000)
