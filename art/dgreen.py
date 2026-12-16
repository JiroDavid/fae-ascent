"""Density pass job 6, set 'dgreen': the planting and street furniture of the new quarters of the City of Aster, in WORLD
coordinates (one FBX, art/out/dgreen.fbx, insert at the origin). Reads art/plan/dground_layout.json.
  DV_<zone>_Trunk_*          the lower trunk of every tree, a small closed tube                         collide
  DV_<zone>_Tree_Props_*     crowns, limbs and roots (seven tree forms, every tree its own)             no collide
  DV_<zone>_Bush_Props_*  _Grass_Props_*  _Garden_Props_*  _Flower_Props_*  _Fence_Props_*              no collide
  DV_<zone>_Planter_*        raised limestone flower beds and court tree planters                       collide
  DV_<zone>_Lamp_*           blade lantern posts: plinth and sword blade                               collide
  DV_<zone>_Lamp_Props_*     guard, grip, hanging lantern cage, flower basket; DV_*_Lamp_Glow_* mana crystals
  DV_<zone>_Bench_*  DV_<zone>_Trough_*  (+ _Water, _Props)                                             collide
The palette has no leaf colour: every leaf is a CITY_LAWN shade (blossom in CITY_PLASTER, CITY_TRIM and CITY_TERRA,
elven gold in CITY_GOLD)."""
import math
import random
import time

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\dground_lib.py").read(), globals())

t_start = time.time()
B = Bins("DV")
LEAF = [shade(c, k) for c in LAWN for k in (0.82, 0.95, 1.08)]
LEAF_DARK = [shade(c, k) for c in LAWN[:2] for k in (0.62, 0.72, 0.8)]
BARK = [TIMBER_D[0], TIMBER_D[1], TIMBER[0], shade(TIMBER_D[0], 0.85)]
BLOSSOM = [PLASTER[0], PLASTER[1], TRIM[0], TERRA[3], shade(TERRA[3], 1.12)]
ELF_GOLD = [GOLD, shade(GOLD, 1.15), shade(GOLD, 0.9)]
FRUIT = {"gold": [GOLD, shade(GOLD, 1.1)], "wine": [WINE, shade(WINE, 1.15)], "terra": [TERRA[1], TERRA[2]]}
COUNT = {}


def seed_at(x, y):
    return int((x * 7919.0 + y * 104729.0) * 13) % 2147483647


def tet(g, p, n, size, colour, rnd):
    """One pointed leaf: a closed tetrahedron lying on the crown surface."""
    n = Vector(n).normalized()
    down = Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), -1.0))
    t = down - n * down.dot(n)
    t = t.normalized() if t.length > 0.05 else n.orthogonal().normalized()
    side = n.cross(t).normalized() * size * 0.42
    p = Vector(p)
    verts = [p - t * size * 0.35 + n * size * 0.3, p + side, p + t * size * 0.85 + n * size * 0.28, p - side]
    g.add(verts, [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)], colour)


def crown(g, c, r, cols, rnd, squash=0.82, sub=2, leaves=0.0, others=()):
    """A soft ball of leaves (Jiro's clump): a jittered core, a few pointed leaves on the lit upper side."""
    colour = rnd.choice(cols)
    blob(g, c, r, colour, squash, sub, rnd, 0.07)
    count = int(r * r * leaves)
    c = Vector(c)
    for i in range(count):
        z = 1 - 1.4 * (i + 0.5) / count
        a = i * 2.39996 + rnd.uniform(0, 0.4)
        rr = math.sqrt(max(0.0, 1 - z * z))
        n = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        p = c + Vector((n.x, n.y, n.z * squash)) * r * 0.97
        if any((p - Vector(o)).length < s * 0.8 for o, s in others):
            continue
        tet(g, p, n, rnd.uniform(0.6, 0.95) * min(1.0, 0.4 + r * 0.2), shade(colour, 1.0 + 0.22 * z + rnd.uniform(-0.06, 0.06)), rnd)


def tube(g, z0, z1, r0, r1, colour, x, y, n=8, lean=(0.0, 0.0), phase=0.0):
    verts = []
    for z, r, k in ((z0, r0, 0.0), (z1, r1, 1.0)):
        for i in range(n):
            a = phase + 2 * PI * i / n
            verts.append((x + lean[0] * k + math.cos(a) * r, y + lean[1] * k + math.sin(a) * r, z))
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    g.add(verts, faces, colour)


def trunk(zone, x, y, z, r0, hc, rnd, lean=(0.0, 0.0)):
    """The collider: the lower trunk only. Returns the point the upper trunk grows from."""
    bark = rnd.choice(BARK)
    k = min(1.0, 2.2 / max(hc, 0.1))
    top_lean = (lean[0] * k, lean[1] * k)
    tube(B.get(zone, "Trunk", 20), z - 0.8, z + min(hc, 2.2), r0, r0 * 0.88, bark, x, y, 8, top_lean, rnd.uniform(0, 1))
    P_ = B.get(zone, "Tree_Props", 60)
    for i in range(rnd.randint(3, 4)):
        a = rnd.uniform(0, 2 * PI) if i == 0 else a + 2 * PI / 4 + rnd.uniform(-0.4, 0.4)
        beam(P_, (x + math.cos(a) * r0 * 0.4, y + math.sin(a) * r0 * 0.4, z + 0.55 + 0.05 * i),
             (x + math.cos(a) * (r0 + 1.0), y + math.sin(a) * (r0 + 1.0), z - 0.35), r0 * 0.55, r0 * 0.45, shade(bark, 0.92))
    return bark


def limb(g, pts, r0, r1, colour, sides=6):
    """A tapering branch along a polyline: closed, one ring per point."""
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        side = d.cross(Vector((0, 0, 1)))
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        up = side.cross(d).normalized()
        r = r0 + (r1 - r0) * i / max(n - 1, 1)
        rings.append([p + side * math.cos(2 * PI * s / sides) * r + up * math.sin(2 * PI * s / sides) * r for s in range(sides)])
    verts = [v for rr in rings for v in rr]
    faces = [(i * sides + s, i * sides + (s + 1) % sides, (i + 1) * sides + (s + 1) % sides, (i + 1) * sides + s) for i in range(n - 1) for s in range(sides)]
    faces += [tuple(range(sides - 1, -1, -1)), tuple(range((n - 1) * sides, n * sides))]
    g.add(verts, faces, colour)


def upper(g, x, y, z0, z1, r0, r1, lean, bark, wobble, rnd):
    pts = []
    for i in range(4):
        t = i / 3
        pts.append((x + lean[0] * t + rnd.uniform(-wobble, wobble) * (0 < i < 3), y + lean[1] * t + rnd.uniform(-wobble, wobble) * (0 < i < 3), z0 + (z1 - z0) * t))
    limb(g, pts, r0, r1, bark, 7)
    return Vector(pts[-1])


# -- the seven tree forms -----------------------------------------------------------------------------------------------------
def oak(zone, x, y, z, s, rnd):
    hc = 4.2 * s * rnd.uniform(0.9, 1.1)
    lean = (rnd.uniform(-0.5, 0.5) * s, rnd.uniform(-0.5, 0.5) * s)
    bark = trunk(zone, x, y, z, 0.95 * s, hc, rnd, lean)
    P_ = B.get(zone, "Tree_Props", 1100)
    top = upper(P_, x, y, z + 1.8, z + hc + 2.5 * s, 0.8 * s, 0.5 * s, lean, bark, 0.2, rnd)
    balls = [((top.x, top.y, top.z + 2.4 * s), 3.6 * s * rnd.uniform(0.9, 1.1))]
    n = rnd.randint(5, 7)
    a0 = rnd.uniform(0, 2 * PI)
    for i in range(n):
        a = a0 + 2 * PI * i / n + rnd.uniform(-0.25, 0.25)
        rr = 3.0 * s * rnd.uniform(0.85, 1.15)
        c = (top.x + math.cos(a) * rr, top.y + math.sin(a) * rr, top.z + rnd.uniform(-0.6, 1.4) * s)
        balls.append((c, rnd.uniform(2.0, 2.7) * s))
        if i % 2 == 0:
            limb(P_, [(top.x, top.y, top.z - 1.2 * s), (c[0] * 0.6 + top.x * 0.4, c[1] * 0.6 + top.y * 0.4, c[2] - 0.2), c], 0.4 * s, 0.22 * s, bark, 5)
    for i, (c, r) in enumerate(balls):
        crown(P_, c, r, LEAF, rnd, 0.8, 2 if i < 4 else 1, 2.2 if i < 4 else 0.0, balls[:i] + balls[i + 1:])


def blossom(zone, x, y, z, s, rnd):
    hc = 3.2 * s * rnd.uniform(0.9, 1.1)
    lean = (rnd.uniform(-0.7, 0.7) * s, rnd.uniform(-0.7, 0.7) * s)
    bark = trunk(zone, x, y, z, 0.75 * s, hc, rnd, lean)
    P_ = B.get(zone, "Tree_Props", 1000)
    top = upper(P_, x, y, z + 1.8, z + hc + 1.2 * s, 0.62 * s, 0.42 * s, lean, bark, 0.25, rnd)
    n = rnd.randint(4, 5)
    a0 = rnd.uniform(0, 2 * PI)
    balls = []
    tint = rnd.sample(BLOSSOM[:3], 2) + ([rnd.choice(BLOSSOM[3:])] if rnd.random() < 0.35 else [])
    for i in range(n):
        a = a0 + 2 * PI * i / n + rnd.uniform(-0.3, 0.3)
        rr = 3.2 * s * rnd.uniform(0.8, 1.15)
        tip = (top.x + math.cos(a) * rr, top.y + math.sin(a) * rr, top.z + rnd.uniform(1.2, 2.4) * s)
        mid = (top.x + math.cos(a) * rr * 0.5, top.y + math.sin(a) * rr * 0.5, top.z + 0.5 * s)
        limb(P_, [(top.x, top.y, top.z - 0.5), mid, tip], 0.36 * s, 0.16 * s, bark, 5)
        balls.append(((tip[0], tip[1], tip[2] + 0.6 * s), rnd.uniform(2.0, 2.6) * s))
    balls.append(((top.x, top.y, top.z + 2.9 * s), 2.6 * s))
    for i, (c, r) in enumerate(balls):
        crown(P_, c, r, tint, rnd, 0.66, 2 if i % 2 == 0 else 1, 1.6, balls[:i] + balls[i + 1:])
    for i in range(2):
        c = balls[i][0]
        blob(P_, (c[0], c[1], c[2] - 0.9 * s), 1.6 * s, rnd.choice(LEAF), 0.6, 1, rnd, 0.06)


def elven(zone, x, y, z, s, rnd):
    hc = 5.5 * s * rnd.uniform(0.9, 1.15)
    lean = (rnd.uniform(-0.4, 0.4) * s, rnd.uniform(-0.4, 0.4) * s)
    bark = trunk(zone, x, y, z, 0.6 * s, hc, rnd, lean)
    bark = shade(TRIM[1], 0.82) if rnd.random() < 0.5 else bark
    P_ = B.get(zone, "Tree_Props", 1000)
    top = upper(P_, x, y, z + 1.8, z + hc + 4.0 * s, 0.52 * s, 0.26 * s, lean, bark, 0.3, rnd)
    gold = rnd.random() < 0.35
    n = rnd.randint(5, 7)
    a0 = rnd.uniform(0, 2 * PI)
    for i in range(n):
        f = i / (n - 1)
        a = a0 + i * 2.39996
        zb = z + hc * 0.75 + (top.z - z - hc * 0.75) * f
        rr = (3.4 - 1.6 * f) * s * rnd.uniform(0.85, 1.1)
        tip = (x + lean[0] * f + math.cos(a) * rr, y + lean[1] * f + math.sin(a) * rr, zb + 1.3 * s)
        limb(P_, [(x + lean[0] * f, y + lean[1] * f, zb - 0.3), (tip[0] * 0.5 + x * 0.5, tip[1] * 0.5 + y * 0.5, zb + 0.9 * s), tip], 0.22 * s, 0.1 * s, bark, 5)
        cols = ELF_GOLD if (gold and i % 2 == 0) else LEAF
        pr = (2.1 - 0.7 * f) * s * rnd.uniform(0.9, 1.1)
        blob(P_, (tip[0], tip[1], tip[2] + 0.25 * s), pr, rnd.choice(cols), 0.32, 2, rnd, 0.05)
        for k in range(5):
            b = rnd.uniform(0, 2 * PI)
            q = (tip[0] + math.cos(b) * pr * 0.85, tip[1] + math.sin(b) * pr * 0.85, tip[2] + 0.25 * s)
            tet(P_, q, (math.cos(b), math.sin(b), 0.25), 0.75 * s, shade(rnd.choice(cols), 1.1), rnd)
    blob(P_, (top.x, top.y, top.z + 0.6 * s), 1.4 * s, rnd.choice(ELF_GOLD if gold else LEAF), 0.55, 2, rnd, 0.05)


def cypress(zone, x, y, z, s, rnd):
    hc = 1.6 * s
    bark = trunk(zone, x, y, z, 0.55 * s, hc, rnd)
    P_ = B.get(zone, "Tree_Props", 600)
    H = rnd.uniform(11.0, 14.5) * s
    w = rnd.uniform(1.6, 2.0) * s
    lx, ly = rnd.uniform(-0.25, 0.25) * s, rnd.uniform(-0.25, 0.25) * s
    k = 4
    for i in range(k):
        f = i / (k - 1)
        r = w * (1.0 - 0.45 * f) * rnd.uniform(0.92, 1.06)
        c = (x + lx * f + rnd.uniform(-0.15, 0.15), y + ly * f + rnd.uniform(-0.15, 0.15), z + hc + 1.2 * s + H * (0.18 + 0.24 * i))
        crown(P_, c, r, LEAF_DARK, rnd, 2.1, 2, 1.8 if i < 3 else 0.0)
    limb(P_, [(x, y, z + 1.0), (x + lx * 0.5, y + ly * 0.5, z + H * 0.5), (x + lx, y + ly, z + H * 0.85)], 0.42 * s, 0.12 * s, bark, 5)


def weeping(zone, x, y, z, s, rnd):
    hc = 3.8 * s
    lean = (rnd.uniform(-0.9, 0.9) * s, rnd.uniform(-0.9, 0.9) * s)
    bark = trunk(zone, x, y, z, 0.9 * s, hc, rnd, lean)
    P_ = B.get(zone, "Tree_Props", 1000)
    top = upper(P_, x, y, z + 1.8, z + hc + 2.4 * s, 0.75 * s, 0.45 * s, lean, bark, 0.3, rnd)
    R = 4.3 * s * rnd.uniform(0.9, 1.1)
    cols = rnd.sample(LEAF, 4)
    blob(P_, (top.x, top.y, top.z + 1.6 * s), R, cols[0], 0.62, 2, rnd, 0.06)
    for i in range(3):
        a = rnd.uniform(0, 2 * PI)
        blob(P_, (top.x + math.cos(a) * R * 0.55, top.y + math.sin(a) * R * 0.55, top.z + 0.7 * s), R * 0.58, cols[1 + i], 0.6, 1, rnd, 0.06)
    n = rnd.randint(16, 22)
    for i in range(n):
        a = 2 * PI * i / n + rnd.uniform(-0.1, 0.1)
        rr = R * rnd.uniform(0.78, 0.95)
        x0, y0 = top.x + math.cos(a) * rr, top.y + math.sin(a) * rr
        z0 = top.z + 1.6 * s + 0.25 * R * rnd.uniform(-0.2, 0.2)
        drop = rnd.uniform(0.55, 0.8) * (z0 - z - 1.2)
        out = rnd.uniform(0.3, 0.8)
        pts = [(x0, y0, z0), (x0 + math.cos(a) * out, y0 + math.sin(a) * out, z0 - drop * 0.5), (x0 + math.cos(a) * out * 1.3, y0 + math.sin(a) * out * 1.3, z0 - drop)]
        limb(P_, pts, 0.36 * s, 0.14 * s, shade(rnd.choice(cols), rnd.uniform(0.9, 1.05)), 4)


def pine(zone, x, y, z, s, rnd):
    hc = 2.2 * s
    bark = trunk(zone, x, y, z, 0.7 * s, hc, rnd)
    P_ = B.get(zone, "Tree_Props", 600)
    tiers = rnd.randint(4, 5)
    H = rnd.uniform(3.0, 3.4) * s
    limb(P_, [(x, y, z + 1.5), (x, y, z + hc + tiers * H * 0.7)], 0.5 * s, 0.2 * s, bark, 6)
    for i in range(tiers):
        zt = z + hc + 0.5 * s + i * H * 0.78
        r = (5.0 - i * (3.4 / tiers)) * s * rnd.uniform(0.92, 1.05)
        n = 12
        ph = rnd.uniform(0, 2 * PI)
        rim = [(x + math.cos(ph + 2 * PI * k / n) * r * (1 if k % 2 else 0.8), y + math.sin(ph + 2 * PI * k / n) * r * (1 if k % 2 else 0.8),
                zt - (0.55 * s if k % 2 else 0.0) + rnd.uniform(-0.1, 0.1)) for k in range(n)]
        verts = rim + [(x, y, zt + H * 1.35), (x, y, zt + 0.5 * s)]
        faces = [(k, (k + 1) % n, n) for k in range(n)] + [((k + 1) % n, k, n + 1) for k in range(n)]
        col = shade(rnd.choice(LEAF_DARK), 1.0 + 0.06 * i)
        P_.add(verts, faces, col)
        for k in range(10):
            a = ph + 2 * PI * (k + 0.5) / 10
            f = rnd.uniform(0.25, 0.7)
            rr = r * (1 - f) * 0.92
            p = (x + math.cos(a) * rr, y + math.sin(a) * rr, zt + H * 1.35 * f + 0.05)
            tet(P_, p, (math.cos(a) * 5.0, math.sin(a) * 5.0, r), (1.1 - f * 0.5) * s, shade(col, 1.12 + rnd.uniform(-0.05, 0.05)), rnd)


def fruit(zone, x, y, z, s, rnd):
    hc = 2.6 * s
    lean = (rnd.uniform(-0.4, 0.4) * s, rnd.uniform(-0.4, 0.4) * s)
    bark = trunk(zone, x, y, z, 0.7 * s, hc, rnd, lean)
    P_ = B.get(zone, "Tree_Props", 900)
    top = upper(P_, x, y, z + 1.8, z + hc + 1.4 * s, 0.6 * s, 0.4 * s, lean, bark, 0.15, rnd)
    kind = rnd.choice(list(FRUIT))
    balls = [((top.x, top.y, top.z + 2.4 * s), 2.9 * s)]
    a0 = rnd.uniform(0, 2 * PI)
    for i in range(3):
        a = a0 + 2 * PI * i / 3 + rnd.uniform(-0.3, 0.3)
        balls.append(((top.x + math.cos(a) * 2.3 * s, top.y + math.sin(a) * 2.3 * s, top.z + 1.3 * s), rnd.uniform(1.9, 2.3) * s))
    for i, (c, r) in enumerate(balls):
        crown(P_, c, r, LEAF, rnd, 0.82, 2, 1.4, balls[:i] + balls[i + 1:])
    hung = []
    for i in range(rnd.randint(14, 20)):
        c, r = rnd.choice(balls)
        a, e = rnd.uniform(0, 2 * PI), rnd.uniform(-0.6, 0.35)
        p = (c[0] + math.cos(a) * math.cos(e) * r * 0.98, c[1] + math.sin(a) * math.cos(e) * r * 0.98, c[2] + math.sin(e) * r * 0.82)
        if any(math.dist(p, q) < 0.9 * s for q in hung):
            continue
        hung.append(p)
        blob(P_, p, 0.32 * s, rnd.choice(FRUIT[kind]), 1.0, 1)


FORMS = {"oak": oak, "blossom": blossom, "elven": elven, "cypress": cypress, "weeping": weeping, "pine": pine, "fruit": fruit}


# -- planting -------------------------------------------------------------------------------------------------------------------
def tree_well_fence(zone, x, y, r, rnd):
    g = B.get(zone, "Fence_Props", 260)
    rc = r - 0.275
    a0 = rnd.uniform(0, 2 * PI)
    n = 6
    for k in range(n):
        a, b = a0 + 2 * PI * k / n + 0.06, a0 + 2 * PI * (k + 1) / n - 0.06
        pts = []
        for i in range(5):
            t = i / 4
            ang = a + (b - a) * t
            px, py = x + math.cos(ang) * rc, y + math.sin(ang) * rc
            pts.append((px, py, h(px, py) + 0.3 + 0.75 * math.sin(PI * t)))
        limb(g, pts, 0.07, 0.07, IRON, 4)


def court_planter(zone, x, y, z, rnd):
    g = B.get(zone, "Planter", 200)
    revolve(g, [(2.5, z - 0.4), (2.5, z + 0.75), (2.68, z + 0.82), (2.68, z + 1.05), (2.02, z + 1.05), (2.02, z + 0.7)], STONE[0], 16, x, y,
            cols=[STONE[1], TRIM[0], TRIM[0], TRIM[1], STONE_D[0], STONE_D[0]], closed=True)
    revolve(g, [(0, z - 0.3), (2.06, z - 0.3), (2.06, z + 0.78), (0, z + 0.78)], TIMBER_D[0], 16, x, y, phase=0.1)
    return z + 0.78


def bush(zone, x, y, z, r, rnd, form):
    g = B.get(zone, "Bush_Props", 300)
    cols = rnd.sample(LEAF, 3)
    if form == 0:
        blob(g, (x, y, z + r * 0.45), r, cols[0], 0.75, 2, rnd, 0.08)
        a = rnd.uniform(0, 2 * PI)
        blob(g, (x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7, z + r * 0.3), r * 0.7, cols[1], 0.7, 1, rnd, 0.08)
    elif form == 1:
        a = rnd.uniform(0, 2 * PI)
        for k in range(4):
            off = (k - 1.5) * r * 0.62
            blob(g, (x + math.cos(a) * off + rnd.uniform(-0.2, 0.2), y + math.sin(a) * off + rnd.uniform(-0.2, 0.2), z + r * 0.22),
                 r * rnd.uniform(0.55, 0.7), cols[k % 3], 0.55, 1, rnd, 0.08)
    elif form == 2:
        tube(g, z - 0.3, z + 0.7, 0.14, 0.12, TIMBER_D[0], x, y, 5)
        crown(g, (x, y, z + 0.6 + r * 0.95), r * 0.95, LEAF_DARK, rnd, 1.0, 2, 0.0)
        crown(g, (x, y, z + 0.6 + r * 2.15), r * 0.55, LEAF_DARK, rnd, 1.0, 1, 0.0)
    else:
        blob(g, (x, y, z + r * 0.4), r, cols[0], 0.7, 2, rnd, 0.08)
        bloom = rnd.choice([WINE, GOLD, PLASTER[0], TERRA[3], NAVY])
        for k in range(12):
            a, e = rnd.uniform(0, 2 * PI), rnd.uniform(0.0, 1.2)
            p = (x + math.cos(a) * math.cos(e) * r * 1.0, y + math.sin(a) * math.cos(e) * r * 1.0, z + r * 0.4 + math.sin(e) * r * 0.72)
            crystal(g, p, 0.2, 0.38, shade(bloom, rnd.uniform(0.92, 1.1)), rnd.uniform(0, PI), 4)


def grass(zone, x, y, z, rnd):
    g = B.get(zone, "Grass_Props", 20)
    col = rnd.choice(LEAF)
    for k in range(rnd.randint(3, 4)):
        a = rnd.uniform(0, 2 * PI)
        hgt = rnd.uniform(0.6, 1.05)
        bx, by = x + math.cos(a) * 0.18, y + math.sin(a) * 0.18
        lean = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, hgt))
        side = Vector((-math.sin(a), math.cos(a), 0)) * 0.09
        base = Vector((bx, by, z - 0.08 - 0.035 * k))
        g.add([base - side, base + side, base + lean, base + Vector((math.cos(a), math.sin(a), 0)) * 0.08], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)],
              shade(col, rnd.uniform(0.9, 1.1)))


def flower_clump(g, x, y, z, rnd, bloom, size=1.0):
    blob(g, (x, y, z + 0.18 * size), 0.42 * size, rnd.choice(LEAF), 0.7, 1, rnd, 0.1)
    for k in range(3):
        a = rnd.uniform(0, 2 * PI)
        p = (x + math.cos(a) * 0.22 * size, y + math.sin(a) * 0.22 * size, z + rnd.uniform(0.45, 0.6) * size)
        crystal(g, p, 0.15 * size, 0.3 * size, shade(bloom, rnd.uniform(0.92, 1.1)), rnd.uniform(0, PI), 4)


def plant(zone, x, y, z, kind, row, rnd):
    g = B.get(zone, "Garden_Props", 60)
    if kind == "flowers":
        bloom = [WINE, GOLD, NAVY, PLASTER[0], TERRA[3], TEAL[2]][row % 6]
        flower_clump(g, x, y, z, rnd, bloom, rnd.uniform(0.9, 1.15))
    elif kind == "veg":
        style = row % 3
        if style == 0:
            blob(g, (x, y, z + 0.2), rnd.uniform(0.42, 0.55), rnd.choice(LEAF), 0.65, 1, rnd, 0.12)
        elif style == 1:
            tube(g, z - 0.2, z + 1.9, 0.05, 0.04, TIMBER[1], x, y, 4)
            for k in range(3):
                a = rnd.uniform(0, 2 * PI)
                blob(g, (x + math.cos(a) * 0.16, y + math.sin(a) * 0.16, z + 0.5 + 0.5 * k), 0.26, rnd.choice(LEAF), 1.2, 1, rnd, 0.1)
        else:
            for k in range(3):
                a = rnd.uniform(0, 2 * PI)
                tet(g, (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, z + 0.05), (math.cos(a) * 0.4, math.sin(a) * 0.4, 1.0), 0.75, rnd.choice(LEAF), rnd)
            blob(g, (x, y, z + 0.08), 0.16, TERRA[1], 1.0, 1)
    else:
        yaw = rnd.uniform(0, PI)
        ax, ay = math.cos(yaw), math.sin(yaw)
        for sg in (-1, 1):
            beam(g, (x + ax * sg * 0.75, y + ay * sg * 0.75, z - 0.3), (x + ax * sg * 0.75, y + ay * sg * 0.75, z + 1.7), 0.14, 0.14, TIMBER[0])
        beam(g, (x - ax * 0.85, y - ay * 0.85, z + 1.62), (x + ax * 0.85, y + ay * 0.85, z + 1.62), 0.08, 0.08, TIMBER_D[1])
        for k in range(3):
            t = -0.45 + 0.45 * k
            col = rnd.choice([GOLD, WINE, shade(LAWN[1], 0.8), TERRA[2]])
            crystal(g, (x + ax * t, y + ay * t, z + 1.25), 0.13, 0.55, col, yaw, 4)


def bed(b, rnd):
    x, y = b["at"]
    L, W = b["size"]
    hd = b["heading"]
    ux, uy = math.cos(hd), math.sin(hd)
    vx, vy = -uy, ux
    top = b["z"] + 0.75
    bot = b["zlo"] - 0.45
    zone = b["zone"]

    def pt(u, v):
        return (x + ux * u + vx * v, y + uy * u + vy * v)
    g = B.get(zone, "Planter", 120)
    t = 0.32
    outer = [pt(-L / 2, -W / 2), pt(L / 2, -W / 2), pt(L / 2, W / 2), pt(-L / 2, W / 2)]
    inner = [pt(-L / 2 + t, -W / 2 + t), pt(L / 2 - t, -W / 2 + t), pt(L / 2 - t, W / 2 - t), pt(-L / 2 + t, W / 2 - t)]
    verts = [(*p, bot) for p in outer] + [(*p, top) for p in outer] + [(*p, top) for p in inner] + [(*p, top - 0.3) for p in inner]
    faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    faces += [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)]
    faces += [(8 + i, 8 + (i + 1) % 4, 12 + (i + 1) % 4, 12 + i) for i in range(4)]
    faces += [(12, 13, 14, 15)[::-1], (3, 2, 1, 0)]
    faces2 = []
    for f in faces:
        faces2.append(f)
    c = rnd.choice(TRIM)
    g.add(verts, faces2, c, [STONE[1]] * 4 + [TRIM[0]] * 4 + [STONE_D[0]] * 4 + [TIMBER_D[0], STONE_D[1]])
    cap_ring = [pt(-L / 2 + 0.06, -W / 2 + 0.06), pt(L / 2 - 0.06, -W / 2 + 0.06), pt(L / 2 - 0.06, W / 2 - 0.06), pt(-L / 2 + 0.06, W / 2 - 0.06)]
    for k in range(4):
        a, b2 = cap_ring[k], cap_ring[(k + 1) % 4]
        box(g, ((a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2, top + 0.06 + 0.012 * (k % 2)), (math.dist(a, b2) + (0.38 if k % 2 else -0.36), 0.36 + 0.02 * (k % 2), 0.2),
            TRIM[k % 2], math.atan2(b2[1] - a[1], b2[0] - a[0]))
    F = B.get(zone, "Flower_Props", 400)
    scheme = rnd.sample([WINE, GOLD, NAVY, PLASTER[0], TERRA[3], TEAL[2]], 3)
    nu = max(2, int((L - 0.8) / 0.95))
    nv = max(1, int((W - 0.8) / 0.95))
    for i in range(nu):
        for j in range(nv):
            u = -L / 2 + t + 0.45 + (L - 2 * t - 0.9) * (i + 0.5) / nu
            v = -W / 2 + t + 0.45 + (W - 2 * t - 0.9) * (j + 0.5) / nv
            px, py = pt(u + rnd.uniform(-0.12, 0.12), v + rnd.uniform(-0.12, 0.12))
            flower_clump(F, px, py, top - 0.32, rnd, scheme[(i + j) % 3] if j % 2 == 0 else scheme[i % 3], rnd.uniform(0.95, 1.2))


# -- street furniture ----------------------------------------------------------------------------------------------------------
def lantern_post(f, k, rnd):
    x, y = f["at"]
    z = max(h(x + dx, y + dy) for dx in (-0.8, 0.0, 0.8) for dy in (-0.8, 0.0, 0.8)) + 0.3
    zone = f["zone"]
    yaw = math.radians(f["heading"] or 0.0) + (PI / 2 if k % 2 else 0.0)
    ax, ay = math.cos(yaw), math.sin(yaw)
    S = B.get(zone, "Lamp", 220)
    Pr = B.get(zone, "Lamp_Props", 360)
    Gl = B.get(zone, "Lamp_Glow", 24)
    zb = min(h(x + dx, y + dy) for dx in (-0.8, 0.0, 0.8) for dy in (-0.8, 0.0, 0.8)) - 0.6
    revolve(S, [(0, zb), (0.82, zb), (0.82, z + 0.25), (0.92, z + 0.33), (0.92, z + 0.5), (0.62, z + 0.62), (0.5, z + 0.9), (0, z + 0.9)], STONE[1], 8, x, y,
            phase=yaw + PI / 8, cols=[STONE[2], STONE[1], TRIM[0], TRIM[0], TRIM[1], STONE[0], STONE[0]])
    # the blade, point down in the plinth: a lozenge section that widens up to the guard, with a raised fuller
    secs = [(z + 0.7, 0.2, 0.07), (z + 2.0, 0.27, 0.1), (z + 6.3, 0.33, 0.12), (z + 7.25, 0.34, 0.12)]
    verts = []
    for zz, w, t in secs:
        verts += [(x + ax * w, y + ay * w, zz), (x - ay * t, y + ax * t, zz), (x - ax * w, y - ay * w, zz), (x + ay * t, y - ax * t, zz)]
    faces = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * (i + 1) + (j + 1) % 4, 4 * (i + 1) + j) for i in range(3) for j in range(4)]
    faces += [(3, 2, 1, 0), (12, 13, 14, 15)]
    steel = shade(STONE_D[2], 0.95)
    S.add(verts, faces, steel)
    beam(Pr, (x, y, z + 1.6), (x, y, z + 6.9), 0.1, 0.27, shade(steel, 0.78), (ax, ay, 0))
    # the guard, grip and pommel
    beam(Pr, (x - ax * 1.55, y - ay * 1.55, z + 7.38), (x + ax * 1.55, y + ay * 1.55, z + 7.38), 0.32, 0.3, GOLD, (0, 0, 1))
    for sg in (-1, 1):
        blob(Pr, (x + ax * sg * 1.62, y + ay * sg * 1.62, z + 7.48), 0.24, shade(GOLD, 1.08), 1.0, 1)
    tube(Pr, z + 7.5, z + 8.55, 0.15, 0.13, WINE, x, y, 6, phase=yaw)
    for zz in (7.72, 8.02, 8.32):
        tube(Pr, z + zz, z + zz + 0.07, 0.175, 0.175, GOLD, x, y, 6, phase=yaw + 0.3)
    crystal(Gl, (x, y, z + 8.75), 0.22, 0.75, CRYSTAL, yaw + PI / 6, 6)
    revolve(Pr, [(0, z + 8.5), (0.28, z + 8.55), (0.3, z + 8.7), (0.12, z + 8.78), (0, z + 8.78)], GOLD, 6, x, y, phase=yaw)
    # the lantern hangs from one end of the guard, a flower basket from the other on every second post
    lx, ly = x + ax * 1.15, y + ay * 1.15
    box(Pr, (lx, ly, z + 6.95), (0.05, 0.05, 0.78), IRON, yaw)
    revolve(Pr, [(0, z + 6.62), (0.5, z + 6.45), (0.55, z + 6.33), (0.0, z + 6.33)], IRON, 4, lx, ly, phase=yaw + PI / 4)
    for q in range(4):
        a = yaw + PI / 4 + q * PI / 2
        box(Pr, (lx + math.cos(a) * 0.36, ly + math.sin(a) * 0.36, z + 5.85), (0.07, 0.07, 0.95), IRON, a)
    revolve(Pr, [(0, z + 5.32), (0.46, z + 5.32), (0.5, z + 5.42), (0.0, z + 5.42)], IRON, 4, lx, ly, phase=yaw + PI / 4)
    crystal(Gl, (lx, ly, z + 5.72), 0.2, 0.85, CRYSTAL, yaw, 6)
    if k % 2 == 0:
        bx_, by_ = x - ax * 1.15, y - ay * 1.15
        box(Pr, (bx_, by_, z + 6.95), (0.04, 0.04, 0.78), IRON, yaw)
        revolve(Pr, [(0, z + 6.15), (0.38, z + 6.2), (0.55, z + 6.55), (0.58, z + 6.62), (0.0, z + 6.62)], TIMBER[1], 8, bx_, by_)
        for q in range(5):
            a = rnd.uniform(0, 2 * PI)
            blob(Pr, (bx_ + math.cos(a) * 0.36, by_ + math.sin(a) * 0.36, z + 6.7), 0.24, rnd.choice(LEAF), 0.8, 1, rnd, 0.1)
            crystal(Pr, (bx_ + math.cos(a) * 0.4, by_ + math.sin(a) * 0.4, z + 6.84), 0.11, 0.24, rnd.choice([WINE, GOLD, PLASTER[0]]), a, 4)


def bench(f, rnd):
    x, y = f["at"]
    zone = f["zone"]
    yaw = -math.radians(f["heading"] or 0.0)
    fx, fy = -math.sin(yaw), math.cos(yaw)
    ax, ay = math.cos(yaw), math.sin(yaw)
    S = B.get(zone, "Bench", 300)
    Pr = B.get(zone, "Bench_Props", 60)
    if f.get("surf") == "court":
        g, lo = f["z"], f["z"] - 0.35
    else:
        g = max(h(x + ax * u + fx * v, y + ay * u + fy * v) for u in (-2.1, 0, 2.1) for v in (-0.8, 0.8)) + 0.3
        lo = min(h(x + ax * u + fx * v, y + ay * u + fy * v) for u in (-2.1, 0, 2.1) for v in (-0.8, 0.8)) - 0.4
    L = rnd.uniform(4.0, 4.6)
    for sg in (-1, 1):
        ex, ey = x + ax * sg * (L / 2 - 0.3), y + ay * sg * (L / 2 - 0.3)
        box(S, (ex, ey, (lo + g + 1.55) / 2), (0.48, 1.7, g + 1.55 - lo), TRIM[0], yaw)
        box(S, (ex + fx * 0.02, ey + fy * 0.02, g + 1.62), (0.6, 1.86, 0.16), TRIM[1], yaw)
        box(S, (ex - fx * 0.55, ey - fy * 0.55, g + 2.55), (0.4, 0.5, 2.2), TRIM[0], yaw)
        blob(S, (ex - fx * 0.55, ey - fy * 0.55, g + 3.75), 0.3, TRIM[1], 1.0, 1)
    for k in range(3):
        v = 0.55 - 0.5 * k
        box(S, (x + fx * v, y + fy * v, g + 1.79 + 0.015 * k), (L - 0.75, 0.42, 0.2), TIMBER[k % 2], yaw)
    for k in range(2):
        box(S, (x - fx * (0.6 + 0.04 * k), y - fy * (0.6 + 0.04 * k), g + 2.45 + 0.55 * k), (L - 0.95, 0.14 + 0.02 * k, 0.4), TIMBER[(k + 1) % 2], yaw)
    star(Pr, (x - fx * 0.52, y - fy * 0.52, g + 3.05), 0.36, 0.15, 0.08, GOLD, 5, yaw + PI / 2)


def trough(f, rnd):
    x, y = f["at"]
    zone = f["zone"]
    yaw = rnd.uniform(-0.05, 0.05)
    ax, ay = math.cos(yaw), math.sin(yaw)
    vx, vy = -ay, ax
    S = B.get(zone, "Trough", 400)
    Wt = B.get(zone, "Trough_Water", 20)
    Pr = B.get(zone, "Trough_Props", 200)
    L, W = 7.2, 2.4
    g = max(h(x + ax * u + vx * v, y + ay * u + vy * v) for u in (-L / 2, 0, L / 2) for v in (-W / 2, W / 2)) + 0.3
    lo = min(h(x + ax * u + vx * v, y + ay * u + vy * v) for u in (-L / 2, 0, L / 2) for v in (-W / 2, W / 2)) - 0.5

    def pt(u, v):
        return (x + ax * u + vx * v, y + ay * u + vy * v)
    t = 0.36
    top = g + 1.35
    outer = [pt(-L / 2, -W / 2), pt(L / 2, -W / 2), pt(L / 2, W / 2), pt(-L / 2, W / 2)]
    inner = [pt(-L / 2 + t, -W / 2 + t), pt(L / 2 - t, -W / 2 + t), pt(L / 2 - t, W / 2 - t), pt(-L / 2 + t, W / 2 - t)]
    verts = [(*p, lo) for p in outer] + [(*p, top) for p in outer] + [(*p, top) for p in inner] + [(*p, g + 0.45) for p in inner]
    faces = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    faces += [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)]
    faces += [(8 + i, 8 + (i + 1) % 4, 12 + (i + 1) % 4, 12 + i) for i in range(4)]
    faces += [(15, 14, 13, 12), (3, 2, 1, 0)]
    S.add(verts, faces, STONE[1], [STONE[2]] * 4 + [TRIM[0]] * 4 + [STONE_D[0]] * 4 + [STONE_D[1], STONE_D[1]])
    box(Wt, (x, y, g + 0.8), (L - 2 * t + 0.04, W - 2 * t + 0.04, 0.7), WATER, yaw)
    px, py = pt(0, W / 2 + 0.45)
    box(S, (px, py, (lo + top + 2.6) / 2), (1.3, 0.9, top + 2.6 - lo), STONE[2], yaw)
    box(S, (px, py, top + 2.72), (1.55, 1.1, 0.26), TRIM[0], yaw)
    blob(Pr, (*pt(0, W / 2 - 0.05), top + 1.4), 0.42, GOLD, 1.0, 1)
    beam(Pr, (*pt(0, W / 2 - 0.1), top + 1.28), (*pt(0, W / 2 - 0.7), top + 1.18), 0.16, 0.16, IRON)
    sx, sy = pt(0, W / 2 - 0.72)
    sweep(Wt, [(sx, sy, top + 1.15), (sx - vx * 0.2, sy - vy * 0.2, top + 0.6), (sx - vx * 0.28, sy - vy * 0.28, g + 1.0)], 0.22, 0.18, WATER, 5)
    shield(Pr, *pt(0, W / 2 - 0.02), top + 2.05, (-vx, -vy))


def shield(g, x, y, z, out):
    ox, oy = out
    sx, sy = -oy, ox
    outline = [(-0.42, 0.45), (0.42, 0.45), (0.42, -0.04), (0.0, -0.56), (-0.42, -0.04)]
    m = len(outline)
    verts = [(x + sx * u + ox * dd, y + sy * u + oy * dd, z + w) for dd in (-0.06, 0.14) for u, w in outline]
    faces = [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]
    g.add(verts, faces, NAVY)
    for sg in (-1, 1):
        a = (x + sx * 0.32 * sg + ox * 0.19, y + sy * 0.32 * sg + oy * 0.19, z - 0.38)
        b = (x - sx * 0.32 * sg + ox * 0.19, y - sy * 0.32 * sg + oy * 0.19, z + 0.38)
        beam(g, a, b, 0.07, 0.05 + 0.02 * (sg > 0), GOLD, (ox, oy, 0))


# -- build ----------------------------------------------------------------------------------------------------------------------
def pick_forms(trees):
    """Neighbours never share a form: each tree takes a form unlike the two nearest already chosen."""
    chosen = []
    for t in trees:
        rnd = random.Random(seed_at(*t["at"]))
        if t.get("fruit"):
            opts = ["fruit"]
        elif t.get("planter"):
            opts = ["blossom", "elven"]
        elif t.get("well"):
            opts = ["oak", "blossom", "elven", "cypress", "weeping"]
        else:
            opts = ["oak", "oak", "blossom", "elven", "cypress", "weeping", "pine", "pine"]
        near = sorted(((math.dist(t["at"], c["at"]), f) for c, f in chosen if math.dist(t["at"], c["at"]) < 22.0))[:2]
        avoid = {f for _, f in near}
        pool = [o for o in opts if o not in avoid] or opts
        form = rnd.choice(pool)
        chosen.append((t, form))
    return chosen


for t, form in pick_forms(LAYOUT["trees"]):
    x, y = t["at"]
    rnd = random.Random(seed_at(x, y))
    z = t["z"]
    if t.get("planter"):
        z = court_planter(t["zone"], x, y, z, rnd)
    elif t.get("well"):
        tree_well_fence(t["zone"], x, y, t["r"], rnd)
    s = t["r"] / 4.0 * rnd.uniform(0.88, 1.12)
    if form == "pine" or form == "cypress":
        s *= 1.05
    FORMS[form](t["zone"], x, y, z, s, rnd)
    COUNT[form] = COUNT.get(form, 0) + 1
print("trees", COUNT, round(time.time() - t_start, 1), "s")

for k, b in enumerate(LAYOUT["bushes"]):
    x, y, z = b["at"][0], b["at"][1], b["z"]
    rnd = random.Random(seed_at(x, y) + 7)
    bush(b["zone"], x, y, z, b["r"] * rnd.uniform(0.85, 1.15), rnd, (k + rnd.randint(0, 1)) % 4)
for x, y, z, zone in LAYOUT["tufts"]:
    grass(zone, x, y, z, random.Random(seed_at(x, y) + 3))
for x, y, z, zone, kind, row in LAYOUT["plants"]:
    plant(zone, x, y, z, kind, row, random.Random(seed_at(x, y) + 11))
for b in LAYOUT["beds"]:
    bed(b, random.Random(seed_at(*b["at"]) + 5))
print("planting done", round(time.time() - t_start, 1), "s")
nl = 0
for f in LAYOUT["furniture"]:
    rnd = random.Random(seed_at(*f["at"]) + 13)
    if f["kind"] == "lantern post":
        lantern_post(f, nl, rnd)
        nl += 1
    elif f["kind"] == "bench":
        bench(f, rnd)
    elif f["kind"] == "market trough":
        trough(f, rnd)

ASSETS = []
SOLIDS = None
objs, total = B.publish()
per, perk = {}, {}
for o in objs:
    z = o.name.split("_")[1]
    per[z] = per.get(z, 0) + len(o.data.loop_triangles)
    kk = "_".join(o.name.split("_")[2:-1])
    perk[kk] = perk.get(kk, 0) + len(o.data.loop_triangles)
print("per kind", perk)
print(f"DGREEN {len(objs)} meshes, {total} triangles, per zone {per}, lantern posts {nl}, {round(time.time() - t_start, 1)} s")
