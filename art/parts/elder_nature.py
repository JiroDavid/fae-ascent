"""Elderwood nature and outdoor props: trees, flora, mossy rocks, lamps, benches, bridges and stairs.
Loaded by art/elder_kit.py; nature_pieces() returns every piece.
"""

UP = Vector((0, 0, 1))


def en_face(n):
    """(rz, tilt) for p.card so the card's face points along n"""
    n = Vector(n).normalized()
    return math.atan2(-n.x, n.y), math.asin(max(-1.0, min(1.0, n.z)))


def en_card(p, mat, pos, s, n, h=None):
    rz, tilt = en_face(n)
    p.card(mat, Vector(pos), s, h or s, rz, tilt)


def en_strip(p, mat, a, b, w0, w1=None, roll=0.0):
    """a card stretched from a to b (texture bottom at a), laid as flat as possible, rolled about its axis"""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    s = Vector((-t.y, t.x, 0))
    s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
    if roll:
        s = Matrix.Rotation(roll, 3, t) @ s
    w1 = w0 if w1 is None else w1
    p.add(mat, [a - s * w0 / 2, a + s * w0 / 2, b + s * w1 / 2, b - s * w1 / 2], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]])


def en_tube(p, mat, pts, radii, sides=8, ridge=0.0, ridges=None, twist=0.0, gnarl=0.0, seed=0, fin=1.0):
    """tube with parallel-transported rings so bends never twist; ridges give bark fins, twist spirals them,
    gnarl pushes vertices with noise, fin stretches the section along the most upward axis. Returns the rings."""
    pts = [Vector(q) for q in pts]
    n = len(pts)
    ts = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    a = UP - ts[0] * ts[0].dot(UP)
    a = a.normalized() if a.length > 0.05 else ts[0].orthogonal().normalized()
    ridges = ridges or sides // 2
    off = Vector((seed * 1.37 + 0.3, seed * 2.11 + 0.7, seed * 0.73 + 0.1))
    rings, verts = [], []
    for i, (q, rad) in enumerate(zip(pts, radii)):
        if i:
            a = ts[i - 1].rotation_difference(ts[i]) @ a
            a = (a - ts[i] * a.dot(ts[i])).normalized()
        b = ts[i].cross(a)
        ring = []
        for k in range(sides):
            th = k / sides * math.tau
            rr = rad * (1 + ridge * math.cos(k / sides * math.tau * ridges + twist * i))
            d = a * math.cos(th) * fin + b * math.sin(th)
            v = q + d * rr
            if gnarl:
                v += d * rad * gnarl * noise.noise(v * 0.42 + off)
            ring.append(v)
        rings.append(ring)
        verts += ring
    faces = []
    for i in range(n - 1):
        for k in range(sides):
            m = (k + 1) % sides
            faces.append([i * sides + k, i * sides + m, (i + 1) * sides + m, (i + 1) * sides + k])
    faces.append(list(range(sides - 1, -1, -1)))
    faces.append([(n - 1) * sides + k for k in range(sides)])
    p.add(mat, verts, faces)
    return rings


def en_lerp(pts, radii, t):
    f = t * (len(pts) - 1)
    i = min(int(f), len(pts) - 2)
    u = f - i
    return Vector(pts[i]).lerp(Vector(pts[i + 1]), u), radii[i] * (1 - u) + radii[i + 1] * u


def en_bend(d, r, spread, up, az=None):
    """a direction leaving d at angle spread, turned az around d, then lifted by up"""
    d = Vector(d).normalized()
    perp = Matrix.Rotation(r.uniform(0, math.tau) if az is None else az, 3, d) @ d.orthogonal().normalized()
    nd = d * math.cos(spread) + perp * math.sin(spread)
    nd.z += up
    return nd.normalized()


def en_limb(p, r, mat, start, d, length, rad, depth, tips, up=0.2, spread=0.6, kids=(2, 3), droop=0.0, sides=7, segs=5,
            taper=0.45, wob=0.22, ridge=0.08):
    """a curving branch that splits depth more times; the ends go into tips as (point, length, direction)"""
    pts, radii = [Vector(start)], [rad]
    d = Vector(d).normalized()
    for i in range(1, segs + 1):
        d = (d + Vector((r.uniform(-wob, wob), r.uniform(-wob, wob), r.uniform(-wob, wob) * 0.6 + up * 0.25 - droop * i / segs))).normalized()
        pts.append(pts[-1] + d * length / segs)
        radii.append(rad * (1 - (1 - taper) * i / segs))
    en_tube(p, mat, pts, radii, max(4, sides), ridge, None, 0.4, 0.0, r.randint(0, 99))
    if depth <= 0:
        tips.append((pts[-1], length, d))
        return pts, radii
    n = r.randint(*kids)
    az0 = r.uniform(0, math.tau)
    for j in range(n):
        t = 1.0 if j == 0 else r.uniform(0.5, 0.88)
        q, rq = en_lerp(pts, radii, t)
        nd = en_bend(d, r, spread * r.uniform(0.75, 1.25), up, az0 + j * math.tau / n + r.uniform(-0.5, 0.5))
        en_limb(p, r, mat, q - nd * rq * 0.3, nd, length * r.uniform(0.58, 0.74), rq * 0.82, depth - 1, tips, up, spread, kids, droop,
                sides - 1, max(3, segs - 1), taper, wob, ridge)
    return pts, radii


def en_clump(p, r, c, R, n, flat=0.62, deep="LeavesDeep", mid="Leaves", hi="LeavesGold", hi_frac=0.22, size=(0.5, 0.8), core=True):
    """a leaf mass: cards facing outward over an ellipsoid shell, darker inside and underneath, lit tops"""
    c = Vector(c)
    if core:
        for k in range(3):
            nd = Vector((math.cos(k * 2.1), math.sin(k * 2.1), 0.35 if k else 1.0))
            en_card(p, deep, c + Vector((0, 0, -R * 0.1)), R * 1.25, nd)
    for i in range(n):
        u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1) * 0.8 + 0.25)).normalized()
        dist = R * (0.3 + 0.7 * r.random() ** 0.5)
        pos = c + Vector((u.x * dist, u.y * dist, u.z * dist * flat))
        nd = (u + Vector((r.gauss(0, 0.4), r.gauss(0, 0.4), r.gauss(0, 0.35) + 0.2))).normalized()
        nd.z = max(-0.7, min(0.72, nd.z))
        if u.z < -0.35 and deep == mid:
            mat = "Leaves"
        elif dist < R * 0.55 or u.z < -0.35:
            mat = deep
        elif u.z > 0.25 and r.random() < hi_frac:
            mat = hi
        else:
            mat = mid
        en_card(p, mat, pos, R * r.uniform(*size), nd)


def en_vine(p, r, top, length, w=1.3, mat="Vine"):
    """a hanging strand: stacked vine cards, crossed so it reads from every side"""
    top = Vector(top)
    seg = 3.2
    k = max(1, int(length / seg + 0.5))
    a = r.uniform(0, math.pi)
    z = top.z
    sway = Vector((r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25), 0))
    for i in range(k):
        h = length / k
        q0 = Vector((top.x, top.y, z)) + sway * i
        q1 = Vector((top.x, top.y, z - h * 1.08)) + sway * (i + 1)
        ww = w * (1 - 0.25 * i / k)
        for rot in (a, a + math.pi / 2):
            s = Vector((math.cos(rot), math.sin(rot), 0)) * ww / 2
            p.add(mat, [q1 - s, q1 + s, q0 + s, q0 - s], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]])
        z -= h


def en_trunk_solid(p, pts, radii, k=1.6):
    """stacked boxes following a trunk; upright segments get a second box turned 45 degrees for a rounder fit"""
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        d = b - a
        rad = (radii[i] + radii[i + 1]) / 2
        ry = math.acos(max(-1.0, min(1.0, d.normalized().z)))
        size = (rad * k, rad * k, d.length + rad * 0.3)
        if ry < 0.05:
            p.solid(size, (a + b) / 2)
            p.solid(size, (a + b) / 2, math.pi / 4)
        else:
            p.solid(size, (a + b) / 2, math.atan2(d.y, d.x), ry)


def en_root(p, r, a0, ang, z0, length, rad, fin=1.7, mat="Bark", sides=9, segs=8, solid=True, drop=0.7, at=(0, 0)):
    """a buttress root: a tall thin fin leaving the trunk at height z0 and diving into the ground"""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    side = Vector((-d.y, d.x, 0))
    pts, radii = [], []
    wob = r.uniform(0.04, 0.09)
    for i in range(segs + 1):
        t = i / segs
        u = t ** 0.8
        z = z0 * (1 - u) ** 2.1 - drop * t * t
        pts.append(Vector((at[0], at[1], 0)) + d * (a0 + length * u) + side * math.sin(t * 3.0 + ang * 3) * length * wob + Vector((0, 0, z)))
        radii.append(rad * (0.22 + 0.78 * (1 - t) ** 1.8))
    en_tube(p, mat, pts, radii, sides, 0.1, None, 0.5, 0.16, r.randint(0, 99), fin)
    if solid:
        for i in range(0, segs - 1, 2):
            a, b = pts[i], pts[i + 2]
            mid = (a + b) / 2
            top = max(a.z, b.z) * 0.6 + min(a.z, b.z) * 0.4 + radii[i] * fin * 0.8
            if top > 0.3:
                p.solid((Vector((b.x - a.x, b.y - a.y, 0)).length + 0.3, radii[i] * 1.3, top), (mid.x, mid.y, top / 2), math.atan2(d.y, d.x))
    return pts, radii


def en_moss_on(p, r, pts, radii, lift=0.75, w=0.75, flat=0.3, mat="Moss", start=0, sides=6):
    """a moss mat draped along the top of a limb or root"""
    q = [Vector(v) + Vector((0, 0, rr * lift)) for v, rr in zip(pts[start:], radii[start:])]
    rad = [rr * w * r.uniform(0.85, 1.1) for rr in radii[start:]]
    rad[-1] *= 0.3
    en_tube(p, mat, q, rad, sides, 0.0, None, 0.0, 0.25, r.randint(0, 99), flat)


def en_fill(p, r, tips, scale, mats, n_per=4.5, base=2.8, size=0.42):
    """extra clumps between neighbouring branch ends so the crown reads as one mass with lumps, not floating balls"""
    done = set()
    for i, (q, L, d) in enumerate(tips):
        others = sorted(((q - o[0]).length, j) for j, o in enumerate(tips) if j != i)
        for dist, j in others[:1]:
            key = (min(i, j), max(i, j))
            R = (base + L * scale) * 0.8
            if key in done or dist > R * 3.2:
                continue
            done.add(key)
            c = q.lerp(tips[j][0], 0.5) + Vector((0, 0, -R * 0.15))
            en_clump(p, r, c, R, int(R * n_per + 10), 0.6, *mats, 0.22, (size, size + 0.22), core=False)


# ---------------------------------------------------------------- trees

def en_oak(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    lean = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized()
    zs = [-0.8, 0.8, 3.0, 5.8, 8.6, 11.0, 13.2]
    rs = [4.3, 3.4, 2.75, 2.45, 2.35, 2.5, 2.3]
    pts = [Vector((0, 0, z)) + lean * (0.9 * math.sin(z * 0.22) + 0.03 * z) for z in zs]
    en_tube(p, "Bark", pts, rs, 16, 0.15, 8, 0.45, 0.2, seed)
    en_trunk_solid(p, pts, rs)
    for k in range(6):
        ang = k / 6 * math.tau + r.uniform(-0.35, 0.35)
        rp, rr = en_root(p, r, 0.5, ang, r.uniform(4.0, 5.5), r.uniform(6.0, 8.0), r.uniform(1.5, 1.8), 1.45)
        if k % 2 == 0:
            en_moss_on(p, r, rp, [x * 1.45 for x in rr], 0.85, 0.55, 0.35, start=1)
    tips = []
    top = pts[-1]
    az0 = r.uniform(0, math.tau)
    for k in range(4):
        az = az0 + k * math.tau / 4 + r.uniform(-0.4, 0.4)
        el = r.uniform(0.45, 0.75)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        start = top + Vector((0, 0, -r.uniform(0.5, 2.5)))
        en_limb(p, r, "Bark", start, d, r.uniform(12.0, 15.0), 1.45, 2, tips, up=0.12, spread=0.62, kids=(2, 3), sides=8, segs=6, ridge=0.1)
    en_limb(p, r, "Bark", top, Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 1)), 11.0, 1.4, 2, tips, up=0.25, spread=0.55, kids=(2, 2), sides=8, segs=5)
    for q, L, d in tips:
        R = 2.8 + L * 0.42
        c = q + Vector((d.x, d.y, 0)) * R * 0.25 + Vector((0, 0, R * 0.15))
        en_clump(p, r, c, R, int(24 + R * 7), 0.62, "LeavesDeep", "Leaves", "LeavesGold", 0.3, (0.38, 0.62))
    en_fill(p, r, tips, 0.42, ("LeavesDeep", "Leaves", "LeavesGold"), 4.0, 2.8)
    low = sorted(tips, key=lambda t: t[0].z)[:9]
    for q, L, d in low[::2] + low[1:4]:
        R = 2.8 + L * 0.42
        for j in range(2):
            v = q + Vector((r.uniform(-R, R) * 0.5, r.uniform(-R, R) * 0.5, -R * 0.3))
            en_vine(p, r, v, r.uniform(4.0, min(9.0, v.z - 3.5)), 1.4)
    return p


def en_silverbark(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    sway = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized()
    side = Vector((-sway.y, sway.x, 0))
    zs = [-0.6, 1.0, 4.0, 9.0, 15.0, 21.0, 27.0, 33.0, 38.0, 42.0, 45.0]
    pts = [Vector((0, 0, z)) + sway * 1.3 * math.sin(z / 46 * math.pi * 1.4) + side * 0.6 * math.sin(z / 46 * math.pi * 2.6) for z in zs]
    rs = [2.3, 1.65, 1.4, 1.28, 1.15, 1.0, 0.85, 0.68, 0.5, 0.34, 0.15]
    en_tube(p, "BarkPale", pts, rs, 12, 0.09, 6, 0.3, 0.12, seed)
    en_trunk_solid(p, pts[:6], rs[:6])
    for k in range(4):
        ang = k / 4 * math.tau + r.uniform(-0.4, 0.4)
        en_root(p, r, 0.4, ang, r.uniform(2.0, 2.8), r.uniform(3.0, 4.2), r.uniform(0.8, 1.0), 1.4, "BarkPale", 7, 5)
    tips = []
    tiers = [(13.0, 9.5, 3), (18.5, 8.5, 3), (24.0, 7.6, 3), (29.0, 6.4, 3), (33.5, 5.2, 3), (37.5, 4.0, 2), (41.0, 3.0, 2)]
    az = r.uniform(0, math.tau)
    for z, L, n in tiers:
        for j in range(n):
            az += math.tau / n + r.uniform(-0.5, 0.5) + 0.9
            q, rq = en_lerp(pts, rs, (z + 0.6) / 45.6)
            el = r.uniform(0.25, 0.45)
            d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
            en_limb(p, r, "BarkPale", q, d, L * r.uniform(0.85, 1.1), rq * 0.45, 1, tips, up=0.05, spread=0.55, kids=(2, 2), sides=6, segs=4, wob=0.14)
    tips.append((pts[-1] + Vector((0, 0, 0.5)), 3.0, UP))
    for q, L, d in tips:
        R = 1.9 + L * 0.45
        c = q + Vector((0, 0, R * 0.12))
        en_clump(p, r, c, R, int(16 + R * 9), 0.34, "LeavesGold", "LeavesGold", "LeavesGold", 0.1, (0.42, 0.7), core=False)
        en_card(p, "Leaves", c + Vector((0, 0, -R * 0.12)), R * 1.4, UP)
    return p


def en_willow(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    zs = [-0.6, 0.8, 3.0, 5.5, 7.5]
    lean = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized() * 0.5
    pts = [Vector((0, 0, z)) + lean * z * 0.12 for z in zs]
    rs = [3.0, 2.2, 1.85, 1.75, 1.9]
    en_tube(p, "Bark", pts, rs, 14, 0.16, 7, 0.6, 0.22, seed)
    en_trunk_solid(p, pts, rs)
    for k in range(5):
        en_root(p, r, 0.4, k / 5 * math.tau + r.uniform(-0.4, 0.4), r.uniform(2.4, 3.2), r.uniform(3.5, 5.0), r.uniform(1.0, 1.3), 1.4)
    top = pts[-1]
    cen = Vector((0, 0, 13.5))
    D = 9.0
    clumps = []
    az0 = r.uniform(0, math.tau)
    for k in range(11):
        az = az0 + k * 2.399
        el = 0.35 + 1.0 * ((k * 0.618) % 1)
        c = cen + Vector((math.cos(az) * math.cos(el) * D, math.sin(az) * math.cos(el) * D, math.sin(el) * D * 0.95))
        start = top + Vector((r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), -r.uniform(0, 1.2)))
        mid = start.lerp(c, 0.5) + Vector((0, 0, 2.5)) + Vector((c.x, c.y, 0)) * -0.12
        path = [start, start.lerp(mid, 0.5) + Vector((0, 0, 0.6)), mid, mid.lerp(c, 0.5) + Vector((0, 0, 0.8)), c]
        en_tube(p, "Bark", path, [0.95, 0.75, 0.55, 0.38, 0.2], 7, 0.08, None, 0.3)
        clumps.append(c)
    for c in clumps:
        R = 3.6 + r.uniform(-0.4, 0.5)
        en_clump(p, r, c, R, int(26 + R * 6), 0.55, "Leaves", "LeavesFine", "LeavesFine", 0.0, (0.45, 0.7))
    for ring, (el0, count, lo) in enumerate(((0.12, 46, 0.4), (0.55, 30, 3.5), (0.95, 18, 7.5))):
        for k in range(count):
            az = k / count * math.tau + r.uniform(-0.05, 0.05) + ring * 0.37
            el = el0 + r.uniform(-0.12, 0.12)
            rr = (D + 2.4) * math.cos(el) * r.uniform(0.94, 1.04)
            top_ = cen + Vector((math.cos(az) * rr, math.sin(az) * rr, math.sin(el) * (D + 1.0) - 0.6))
            L = top_.z - lo - r.uniform(0.0, 2.5)
            mat = "Vine"
            if ring < 2 and r.random() < 0.3:
                q = top_ + Vector((math.cos(az), math.sin(az), 0)) * 0.5
                for j in range(r.randint(1, 2)):
                    h = r.uniform(1.8, 3.0)
                    q0 = q + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), -j * 1.1))
                    en_strip(p, "Wisteria", q0 - Vector((0, 0, h)), q0, 0.85, 1.15, math.pi / 2 + r.uniform(-0.6, 0.6))
            nseg = max(1, int(L / 3.0 + 0.5))
            out = Vector((math.cos(az), math.sin(az), 0))
            for j in range(nseg):
                q0 = top_ + Vector((0, 0, -j * L / nseg)) + out * j * 0.18
                q1 = top_ + Vector((0, 0, -(j + 1) * L / nseg - 0.35)) + out * (j + 1) * 0.18
                w = 2.0 * (1 - 0.35 * j / nseg)
                en_strip(p, mat, q1, q0, w, w, math.pi / 2 + r.uniform(-0.4, 0.4))
    return p


def en_young(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    lean = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized()
    zs = [-0.5, 0.6, 2.5, 4.5, 6.5]
    pts = [Vector((0, 0, z)) + lean * (z * 0.07 + 0.25 * math.sin(z * 0.6)) for z in zs]
    rs = [1.35, 0.95, 0.78, 0.7, 0.66]
    en_tube(p, "Bark", pts, rs, 10, 0.12, 5, 0.4, 0.15, seed)
    en_trunk_solid(p, pts, rs)
    for k in range(3):
        en_root(p, r, 0.2, k / 3 * math.tau + r.uniform(-0.4, 0.4), 1.2, r.uniform(1.8, 2.5), 0.55, 1.3, "Bark", 6, 4, solid=False)
    tips = []
    az0 = r.uniform(0, math.tau)
    for k in range(4):
        az = az0 + k * math.tau / 4 + r.uniform(-0.3, 0.3)
        el = r.uniform(0.75, 1.0)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        en_limb(p, r, "Bark", pts[-1] + Vector((0, 0, -0.6 * k)), d, r.uniform(6.0, 7.5), 0.48, 1, tips, up=0.2, spread=0.5, kids=(2, 2), sides=6, segs=4)
    en_limb(p, r, "Bark", pts[-1], UP, 7.5, 0.5, 1, tips, up=0.2, spread=0.4, kids=(2, 2), sides=6, segs=4)
    for q, L, d in tips:
        R = 2.6 + L * 0.3
        en_clump(p, r, q + Vector((0, 0, R * 0.2)), R, int(22 + R * 7), 0.72, "LeavesDeep", "LeavesFine", "LeavesGold", 0.28, (0.42, 0.65))
    return p


def en_fir(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    H = 40.0
    zs = [-0.6, 1.0, 5.0, 12.0, 20.0, 28.0, 35.0, H]
    pts = [Vector((0.15 * math.sin(z * 0.2), 0.12 * math.cos(z * 0.17), z)) for z in zs]
    rs = [1.9, 1.3, 1.1, 0.95, 0.75, 0.52, 0.3, 0.08]
    en_tube(p, "BarkDark", pts, rs, 10, 0.12, 5, 0.3, 0.1, seed)
    en_trunk_solid(p, pts[:4], rs[:4])
    for k in range(4):
        en_root(p, r, 0.3, k / 4 * math.tau + r.uniform(-0.4, 0.4), 1.6, r.uniform(2.0, 3.0), 0.75, 1.3, "BarkDark", 6, 4, solid=False)
    z = 6.5
    tier = 0
    while z < H - 2.2:
        f = (z - 6.5) / (H - 8.5)
        L = (1 - f) ** 0.95 * 10.5 + 1.6
        n = 7 if f < 0.5 else 6
        a0 = r.uniform(0, math.tau)
        for k in range(n):
            a = a0 + k * math.tau / n + r.uniform(-0.25, 0.25)
            ll = L * r.uniform(0.78, 1.12)
            out = Vector((math.cos(a), math.sin(a), 0))
            base = Vector((0, 0, z + r.uniform(-0.3, 0.3)))
            sag = ll * 0.32
            curve = [base + out * ll * t + Vector((0, 0, -sag * t * t * 1.3 + sag * 0.35 * t ** 4)) for t in (0, 0.35, 0.7, 1.0)]
            if f < 0.55:
                en_tube(p, "BarkDark", curve, [0.28, 0.2, 0.12, 0.05], 4)
            m = max(2, int(ll / 1.5))
            for j in range(m):
                t = 0.25 + 0.75 * (j + 0.5) / m
                q = base + out * ll * t + Vector((0, 0, -sag * t * t * 1.3 + sag * 0.35 * t ** 4))
                w = (ll * 0.42 + 1.0) * (1.1 - t * 0.45) * r.uniform(0.85, 1.15)
                side = Vector((-out.y, out.x, 0))
                for sgn in (-1, 1):
                    tip = q + side * sgn * w * 0.55 + Vector((0, 0, -w * 0.25))
                    en_strip(p, "LeavesDeep" if t < 0.75 or r.random() < 0.4 else "LeavesFine", q + Vector((0, 0, w * 0.08)), tip, w * 0.7, w * 0.45, r.uniform(-0.3, 0.3))
                en_strip(p, "LeavesFine" if t > 0.6 else "LeavesDeep", q - out * w * 0.3 + Vector((0, 0, 0.1)), q + out * w * 0.55 + Vector((0, 0, -w * 0.15)), w * 0.9, w * 0.6, r.uniform(-0.3, 0.3))
        if f > 0.35:
            for k in range(3):
                a = a0 + k * 2.1 + 1.0
                w = 1.6 + (1 - f) * 2.0
                q = Vector((0, 0, z - 0.3))
                en_strip(p, "LeavesDeep", q + Vector((0, 0, 0.4)), q + Vector((math.cos(a) * w * 0.8, math.sin(a) * w * 0.8, -w * 0.35)), w, w * 0.7, r.uniform(-0.3, 0.3))
        z += 2.3 + r.uniform(-0.3, 0.3) - f * 0.8
        tier += 1
    for k in range(5):
        a = k / 5 * math.tau
        q = Vector((0, 0, H - 2.4 + k * 0.5))
        en_strip(p, "LeavesFine", q, q + Vector((math.cos(a) * 1.2, math.sin(a) * 1.2, 2.0)), 1.6, 0.7, r.uniform(-0.4, 0.4))
    return p


def en_giant(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    zs = [-1.5, 0.5, 2.5, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0, 65.0, 70.0, 74.0, 77.0]
    rs = []
    for z in zs:
        base = 5.0 - 1.75 * min(z, 70) / 70
        flare = 2.4 * math.exp(-max(z, 0) / 3.2) + (0.9 if z < 0 else 0)
        crown = 0.6 * max(0, z - 68) / 9
        rs.append(base + flare + crown)
    pts = [Vector((0.25 * math.sin(z * 0.07), 0.2 * math.cos(z * 0.05 + 1), z)) for z in zs]
    rings = en_tube(p, "Bark", pts, rs, 20, 0.13, 10, 0.3, 0.1, seed)
    prof = []
    for zq in range(0, 80, 10):
        for i in range(len(zs) - 1):
            if zs[i] <= zq <= zs[i + 1]:
                u = (zq - zs[i]) / (zs[i + 1] - zs[i])
                m0 = max(math.hypot(v.x, v.y) for v in rings[i])
                m1 = max(math.hypot(v.x, v.y) for v in rings[i + 1])
                prof.append((float(zq), round(m0 * (1 - u) + m1 * u, 2)))
                break
    PROFILES[name] = prof
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        rr = max(r0, r1)
        for k in range(8):
            a = (k + 0.5) / 8 * math.tau
            p.solid((2 * rr * math.tan(math.pi / 8) * 1.08, 1.4, z1 - z0), (math.cos(a) * (rr - 0.7), math.sin(a) * (rr - 0.7), (z0 + z1) / 2), a + math.pi / 2)
    p.solid((rs[2] * 1.5, rs[2] * 1.5, 2.0), (0, 0, 1.0))
    p.solid((rs[2] * 1.5, rs[2] * 1.5, 2.0), (0, 0, 1.0), math.pi / 4)
    angs = []
    for k in range(8):
        ang = k / 8 * math.tau + r.uniform(-0.25, 0.25)
        angs.append(ang)
        big = k % 2 == 0
        rp, rr = en_root(p, r, 0.6, ang, r.uniform(14.0, 18.0) if big else r.uniform(8.0, 11.0), r.uniform(15.0, 19.0) if big else r.uniform(9.0, 12.0),
                         r.uniform(3.3, 3.8) if big else r.uniform(2.4, 2.8), 1.35, "Bark", 10, 7, drop=1.4)
        en_moss_on(p, r, rp, [x * 1.35 for x in rr], 0.88, 0.5, 0.35, start=2)
    for k in range(5):
        a = angs[k] + 0.35
        zt = r.uniform(26.0, 52.0)
        turn = r.choice((-1, 1)) * r.uniform(0.5, 1.1)
        vp, vr = [], []
        for j in range(12):
            t = j / 11
            z = -0.5 + t * zt
            _, rz_ = en_lerp(pts, rs, (z + 1.5) / 78.5)
            aa = a + turn * t
            vp.append(Vector((math.cos(aa) * (rz_ * 0.98), math.sin(aa) * (rz_ * 0.98), z)))
            vr.append(1.5 - 1.1 * t)
        en_tube(p, "Bark", vp, vr, 6, 0.0, None, 0.0, 0.2, k)
    for k in range(5):
        a = r.uniform(0, math.tau)
        z = r.uniform(18.0, 62.0)
        q, rz_ = en_lerp(pts, rs, (z + 1.5) / 78.5)
        out = Vector((math.cos(a), math.sin(a), r.uniform(-0.2, 0.3)))
        s_ = r.uniform(1.4, 2.2)
        q = Vector((q.x, q.y, z)) + Vector((out.x, out.y, 0)) * rz_ * 0.85
        en_tube(p, "Bark", [q - out * s_ * 0.6, q, q + out * s_ * 0.5, q + out * s_ * 0.8], [s_ * 0.9, s_ * 1.2, s_ * 0.8, s_ * 0.2], 7, 0.1, None, 0.0, 0.25, k)
    tips = []
    top = pts[-1]
    az0 = r.uniform(0, math.tau)
    for k in range(6):
        az = az0 + k * math.tau / 6 + r.uniform(-0.3, 0.3)
        el = r.uniform(0.28, 0.55)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        en_limb(p, r, "Bark", top + Vector((0, 0, -r.uniform(2, 8))), d, r.uniform(21.0, 26.0), 2.4, 2, tips, up=0.12, spread=0.6, kids=(2, 2), sides=7, segs=5, ridge=0.1)
    en_limb(p, r, "Bark", top, UP, 14.0, 2.4, 2, tips, up=0.25, spread=0.5, kids=(2, 2), sides=7, segs=5)
    for z, az, L in ((34.0, az0 + 0.6, 10.0), (49.0, az0 + 3.4, 8.0)):
        q, rq = en_lerp(pts, rs, (z + 1.5) / 78.5)
        d = Vector((math.cos(az), math.sin(az), 0.5)).normalized()
        en_limb(p, r, "Bark", q, d, L, 1.0, 1, tips, up=0.15, spread=0.6, kids=(2, 2), sides=6, segs=4)
    for q, L, d in tips:
        R = (4.6 if q.z > 60 else 3.2) + L * 0.45
        c = q + Vector((d.x, d.y, 0)) * R * 0.2 + Vector((0, 0, R * 0.12))
        en_clump(p, r, c, R, int(18 + R * 4.0), 0.58, "LeavesDeep", "Leaves", "LeavesGold", 0.28, (0.42, 0.66))
    crown = [t for t in tips if t[0].z > 60]
    en_fill(p, r, crown, 0.45, ("LeavesDeep", "Leaves", "LeavesGold"), 3.4, 4.6)
    cz = sum(t[0].z for t in crown) / len(crown)
    for k in range(7):
        a = k / 7 * math.tau + r.uniform(-0.3, 0.3)
        d = r.uniform(6.0, 14.0)
        en_clump(p, r, (math.cos(a) * d, math.sin(a) * d, cz + r.uniform(-1.0, 5.0)), 7.5, 46, 0.55, "LeavesDeep", "Leaves", "LeavesGold", 0.3, (0.42, 0.66), core=False)
    hang = sorted(tips, key=lambda t: t[0].z)[:14]
    for q, L, d in hang:
        for j in range(2):
            v = q + Vector((r.uniform(-3, 3), r.uniform(-3, 3), -2.5))
            en_vine(p, r, v, r.uniform(6.0, 13.0), 1.6)
    for k in range(4):
        a = -math.pi / 2 + (k - 1.5) * 0.9 + r.uniform(-0.2, 0.2)
        z = r.uniform(3.0, 9.0) + k * 1.5
        _, rz_ = en_lerp(pts, rs, (z + 1.5) / 78.5)
        for j in range(r.randint(3, 4)):
            s = r.uniform(1.0, 1.7) * (1 - j * 0.18)
            aa = a + r.uniform(-0.18, 0.18)
            q = Vector((math.cos(aa) * (rz_ * 0.9 + s * 0.15), math.sin(aa) * (rz_ * 0.9 + s * 0.15), z + j * 0.75))
            p.tube("Spirit", [q - Vector((0, 0, 0.16)), q, q + Vector((0, 0, 0.12))], [s * 0.8, s, s * 0.55], 8)
    p.spirit((0, -8.5, 7.0))
    return p


# ---------------------------------------------------------------- flora

def en_frond(p, r, base, a, L, rise, curl, w, mat="Fern", segs=4):
    """an arching frond: a chain of tapering strips that rises at angle rise and curls over by curl per segment"""
    q = Vector(base)
    d = Vector((math.cos(a) * math.cos(rise), math.sin(a) * math.cos(rise), math.sin(rise)))
    pts = [q.copy()]
    for j in range(segs):
        d = (d + Vector((0, 0, -curl))).normalized()
        q = q + d * L / segs
        pts.append(q.copy())
    for j in range(segs):
        ww = w * (1.05 - 0.6 * j / segs)
        en_strip(p, mat, pts[j], pts[j + 1] + (pts[j + 1] - pts[j]) * 0.2, ww, ww * 0.75, r.uniform(-0.3, 0.3))
    return pts


def en_fern(name, seed, tall=False):
    p = EPiece(name)
    r = random.Random(seed)
    n = 12 if tall else 11
    for k in range(n):
        a = k / n * math.tau + r.uniform(-0.25, 0.25)
        if tall:
            L, rise, curl, w = r.uniform(2.8, 3.5), r.uniform(1.2, 1.38), r.uniform(0.22, 0.32), 0.85
        else:
            L, rise, curl, w = r.uniform(2.0, 2.6), r.uniform(0.95, 1.2), r.uniform(0.38, 0.5), 0.72
        en_frond(p, r, (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.05), a, L, rise, curl, w, "Fern" if k % 4 or not tall else "LeavesFine", 3 if tall else 2)
    for k in range(3 if tall else 4):
        a = k * 2.1 + r.uniform(0, 1)
        en_card(p, "LeavesDeep" if not tall else "LeavesFine", (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.3), 1.5, (math.cos(a), math.sin(a), 1.6))
    if tall:
        for k in range(3):
            a = r.uniform(0, math.tau)
            p.tube("Bark", [(0, 0, 0), (math.cos(a) * 0.25, math.sin(a) * 0.25, 1.3), (math.cos(a) * 0.3, math.sin(a) * 0.3, 1.9)], [0.07, 0.05, 0.03], 4)
    return p


def en_shrooms(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    spots = [(0.0, 0.0, 2.1)] + [(r.uniform(0, math.tau), r.uniform(0.6, 1.7), r.uniform(0.6, 1.5)) for _ in range(6)]
    for k, (a, d, h) in enumerate(spots):
        base = Vector((math.cos(a) * d, math.sin(a) * d, -0.1))
        cap = h * 0.42 + 0.18
        top = base + Vector((r.uniform(-0.15, 0.15) * h + math.cos(a) * d * 0.12, r.uniform(-0.15, 0.15) * h + math.sin(a) * d * 0.12, h))
        up = (top - base).normalized()
        p.tube("Plaster", [base, base.lerp(top, 0.5) + Vector((0.05, 0, 0)), top], [cap * 0.26, cap * 0.18, cap * 0.2], 6)
        p.tube("Spirit", [top - up * 0.16 * cap, top - up * 0.02 * cap], [cap * 0.3, cap * 0.9], 9)
        p.tube("Cloth", [top - up * 0.04 * cap, top + up * 0.12 * cap, top + up * 0.38 * cap, top + up * 0.5 * cap], [cap * 0.97, cap * 1.02, cap * 0.72, cap * 0.15], 9)
        for j in range(4 if k == 0 else 2):
            a2 = r.uniform(0, math.tau)
            q = top + up * 0.3 * cap + Vector((math.cos(a2), math.sin(a2), 0)) * cap * r.uniform(0.35, 0.65)
            p.box("Spirit", (cap * 0.16, cap * 0.16, cap * 0.1), q + Vector((0, 0, cap * 0.08)), rz=a2)
    for k in range(5):
        a = k * 1.3 + r.uniform(0, 0.5)
        en_card(p, "LeavesFine", (math.cos(a) * 1.1, math.sin(a) * 1.1, 0.25), 1.4, (math.cos(a), math.sin(a), 1.8))
    p.spirit((0, -0.6, 1.2))
    return p


def en_glowflower(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for k in range(7):
        a = k / 7 * math.tau + r.uniform(-0.3, 0.3)
        h = r.uniform(1.4, 2.6) if k else 2.9
        out = Vector((math.cos(a), math.sin(a), 0)) * (0.15 + 0.35 * (k > 0))
        tip = out * (1 + h * 0.3) + Vector((0, 0, h))
        mid = out * 1.1 + Vector((0, 0, h * 0.55))
        p.tube("Moss", [out * 0.5, mid, tip], [0.07, 0.055, 0.04], 4)
        up = (tip - mid).normalized()
        bend = (up + Vector((0, 0, -1.6))).normalized()
        bulb = tip + bend * 0.25
        mat = "Glow" if k % 3 == 1 else "Spirit"
        p.tube(mat, [tip, bulb, bulb + bend * 0.25, bulb + bend * 0.42], [0.05, 0.2, 0.17, 0.03], 6)
        side = Vector((-bend.y, bend.x, 0)).normalized() if Vector((-bend.y, bend.x, 0)).length > 0.01 else Vector((1, 0, 0))
        for j in range(3):
            pd = Matrix.Rotation(j / 3 * math.tau, 3, bend) @ side
            en_strip(p, "Blossom", tip + bend * 0.02, tip + bend * 0.3 + pd * 0.34, 0.1, 0.3, j)
        for sgn in (-1, 1):
            q = out * 0.6 + Vector((0, 0, h * 0.3))
            side = Vector((-out.y, out.x, 0)).normalized() * sgn
            en_strip(p, "LeavesFine", q, q + side * 0.8 + Vector((0, 0, 0.25)) + out * 0.5, 0.55, 0.35, r.uniform(-0.4, 0.4))
    for k in range(4):
        a = k * 1.6 + r.uniform(0, 0.5)
        en_card(p, "LeavesFine", (math.cos(a) * 0.6, math.sin(a) * 0.6, 0.3), 1.3, (math.cos(a), math.sin(a), 1.5))
    p.spirit((0, -0.4, 2.0))
    return p


def en_bush(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for k in range(3):
        a = k * 2.1 + r.uniform(0, 0.6)
        p.tube("Bark", [(0, 0, 0), (math.cos(a) * 0.5, math.sin(a) * 0.5, 1.0), (math.cos(a) * 1.0, math.sin(a) * 1.0, 1.8)], [0.18, 0.12, 0.06], 5)
    en_clump(p, r, (0, 0, 1.7), 2.3, 46, 0.72, "LeavesDeep", "Leaves", "Blossom", 0.4, (0.5, 0.75))
    en_clump(p, r, (r.uniform(-1, 1), r.uniform(-1, 1), 2.4), 1.4, 16, 0.7, "Leaves", "Blossom", "Blossom", 0.5, (0.5, 0.75), core=False)
    for k in range(8):
        a = k / 8 * math.tau + r.uniform(-0.3, 0.3)
        q = Vector((math.cos(a) * 2.0, math.sin(a) * 2.0, r.uniform(1.6, 2.6)))
        h = r.uniform(1.0, 1.7)
        en_strip(p, "Wisteria", q - Vector((0, 0, h)) + Vector((math.cos(a), math.sin(a), 0)) * 0.3, q, 0.6, 0.85, math.pi / 2 + r.uniform(-0.5, 0.5))
    return p


def en_grass(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for k in range(24):
        a = r.uniform(0, math.tau)
        d = r.uniform(0, 0.7)
        base = Vector((math.cos(a) * d, math.sin(a) * d, -0.05))
        h = r.uniform(1.3, 2.5)
        lean = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(0.25, 0.7) * h * 0.5
        mid = base + lean * 0.4 + Vector((0, 0, h * 0.55))
        tip = base + lean + Vector((0, 0, h))
        mat = "Fern" if k % 3 else "LeavesFine"
        roll = r.uniform(0, math.pi)
        en_strip(p, mat, base, mid, 0.32, 0.3, roll)
        en_strip(p, mat, mid, tip, 0.3, 0.1, roll)
    return p


def en_lilies(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    spots = []
    while len(spots) < 10:
        x, y = r.uniform(-4.2, 4.2), r.uniform(-3.2, 3.2)
        rr = r.uniform(0.55, 1.15)
        if all(math.hypot(x - a, y - b) > rr + c + 0.05 for a, b, c in spots):
            spots.append((x, y, rr))
    for x, y, rr in spots:
        notch = r.uniform(0, math.tau)
        n = 12
        verts = [Vector((x, y, 0.06))]
        for k in range(n + 1):
            a = notch + 0.32 + k / n * (math.tau - 0.64)
            verts.append(Vector((x + math.cos(a) * rr, y + math.sin(a) * rr, 0.04 + 0.03 * math.sin(k))))
        p.add("Moss", verts, [[0, k + 1, k + 2] for k in range(n)])
    for x, y, rr in spots[:2]:
        c = Vector((x + 0.15, y - 0.1, 0.1))
        for ring, (cnt, L, rise, w) in enumerate(((8, 0.95, 0.5, 0.55), (6, 0.8, 0.95, 0.45), (5, 0.55, 1.25, 0.35))):
            for k in range(cnt):
                a = k / cnt * math.tau + ring * 0.4
                d = Vector((math.cos(a) * math.cos(rise), math.sin(a) * math.cos(rise), math.sin(rise)))
                en_strip(p, "Blossom", c, c + d * L, w * 0.5, w, 0.0)
        p.tube("Spirit", [c, c + Vector((0, 0, 0.25)), c + Vector((0, 0, 0.4))], [0.18, 0.2, 0.1], 6)
    p.spirit(tuple(Vector((spots[0][0], spots[0][1], 0.6))))
    return p


# ---------------------------------------------------------------- rocks and logs

def en_column(p, r, mat, cx, cy, radius, z0, z1, strata, sides=None):
    """a craggy rock column with ledges at the strata heights (cliffs.py technique); returns its top ring"""
    sides = sides or r.randint(6, 7)
    turn = r.uniform(0, math.tau)
    shape = [(turn + (k + r.uniform(-0.28, 0.28)) / sides * math.tau, r.uniform(0.8, 1.2)) for k in range(sides)]
    lean = Vector((cx, cy, 0)) * r.uniform(-0.03, 0.07)
    levels = [(z0, 0.7)]
    for z, bulge in strata:
        if z0 + 0.6 < z < z1 - 0.6:
            w = bulge * r.uniform(0.92, 1.08)
            levels += [(z - 0.2, levels[-1][1] * 0.94), (z + 0.08, w)]
    levels += [(z1 - 0.35, levels[-1][1] * 0.96), (z1, levels[-1][1] * 0.8)]
    tx, ty = r.uniform(-0.16, 0.16), r.uniform(-0.16, 0.16)
    verts = []
    for i, (z, f) in enumerate(levels):
        t = (z - z0) / (z1 - z0)
        for a, k in shape:
            rr = radius * f * k * r.uniform(0.88, 1.12)
            dx, dy = math.cos(a) * rr, math.sin(a) * rr
            tilt = (dx * tx + dy * ty) if i >= len(levels) - 2 else r.uniform(-0.2, 0.2)
            verts.append(Vector((cx + dx, cy + dy, z + tilt)) + lean * t)
    faces = [list(range(sides - 1, -1, -1))]
    for i in range(len(levels) - 1):
        for k in range(sides):
            n = (k + 1) % sides
            faces.append([i * sides + k, i * sides + n, (i + 1) * sides + n, (i + 1) * sides + k])
    faces.append([(len(levels) - 1) * sides + k for k in range(sides)])
    p.add(mat, verts, faces)
    return verts[-sides:], turn


def en_mosscap(p, r, top, drip=0.5):
    c = sum(top, Vector()) / len(top)
    ring = []
    for i, v in enumerate(top):
        ring += [v, (v + top[(i + 1) % len(top)]) / 2]
    m = len(ring)
    skirt, lip = [], []
    for i, v in enumerate(ring):
        out = Vector((v.x - c.x, v.y - c.y, 0))
        drop = r.uniform(0.5, 1.6) * drip / 0.5 if i % 2 and r.random() < 0.5 else r.uniform(0.05, 0.3)
        skirt.append(Vector((c.x, c.y, v.z - drop)) + out * r.uniform(1.06, 1.16))
        lip.append(Vector((c.x, c.y, v.z + r.uniform(0.05, 0.2))) + out * r.uniform(0.9, 1.06))
    verts = skirt + lip + [c + Vector((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.uniform(0.25, 0.6))), c - Vector((0, 0, 0.3))]
    faces = []
    for k in range(m):
        n = (k + 1) % m
        faces += [[k, n, m + n, m + k], [m + k, m + n, 2 * m], [n, k, 2 * m + 1]]
    p.add("Moss", verts, faces)


def en_boulder(p, r, W, H, x=0.0, y=0.0, ring2=True, mats=("Rock", "RockDark"), moss=0.85, ferns=True, solid=True):
    """a mossy boulder of craggy columns about W across and H tall centred on (x, y)"""
    strata = [(H * f, b) for f, b in ((0.18, 1.08), (0.42, 0.9), (0.66, 1.1), (0.85, 0.92))]
    cols = [(x + r.uniform(-0.1, 0.1) * W, y + r.uniform(-0.1, 0.1) * W, W * 0.27, -0.8, H, mats[0])]
    n1 = r.randint(4, 5)
    a0 = r.uniform(0, math.tau)
    for i in range(n1):
        a = a0 + i / n1 * math.tau + r.uniform(-0.3, 0.3)
        d = W * r.uniform(0.24, 0.3)
        cols.append((x + math.cos(a) * d, y + math.sin(a) * d, W * r.uniform(0.15, 0.2), -0.8, H * r.uniform(0.45, 0.82), mats[i % 2]))
    if ring2:
        for i in range(r.randint(4, 6)):
            a = r.uniform(0, math.tau)
            d = W * r.uniform(0.4, 0.47)
            cols.append((x + math.cos(a) * d, y + math.sin(a) * d, W * r.uniform(0.08, 0.12), -0.6, H * r.uniform(0.12, 0.35), r.choice(mats)))
    tops = []
    for i, (cx, cy, rad, z0, z1, mat) in enumerate(cols):
        top, turn = en_column(p, r, mat, cx, cy, rad, z0, z1, strata)
        tops.append((cx, cy, rad, z1))
        if i == 0 or r.random() < moss * (1 if i <= n1 else 0.5):
            en_mosscap(p, r, top, 0.4 + rad * 0.12)
        if solid:
            p.solid((rad * 1.55, rad * 1.55, z1 + 0.1), (cx + Vector((cx - x, cy - y, 0)).x * 0.03, cy, z1 / 2), turn)
        if ferns and 0 < i <= n1 and r.random() < 0.7:
            a = math.atan2(cy - y, cx - x) + r.uniform(-0.6, 0.6)
            base = Vector((cx + math.cos(a) * rad * 1.1, cy + math.sin(a) * rad * 1.1, 0.0))
            for j in range(3):
                en_frond(p, r, base, a + r.uniform(-0.8, 0.8), r.uniform(1.4, 2.2), r.uniform(0.7, 1.0), 0.38, 0.75, segs=3)
    return tops


def en_mossrock(name, seed, W, H, big=False):
    p = EPiece(name)
    r = random.Random(seed)
    if not big:
        en_boulder(p, r, W, H)
        return p
    tops = en_boulder(p, r, W * 0.62, H, -W * 0.08, W * 0.04)
    for (dx, dy, f, g) in ((W * 0.24, -W * 0.12, 0.42, 0.55), (-W * 0.3, -W * 0.16, 0.36, 0.4), (W * 0.18, W * 0.24, 0.4, 0.7)):
        tops += en_boulder(p, r, W * f, H * g, dx, dy, True, ("RockDark", "Rock"), 0.8, True)
    hi = sorted(tops, key=lambda t: -t[3])[:6]
    for cx, cy, rad, z1 in hi:
        a = r.uniform(0, math.tau)
        v = Vector((cx + math.cos(a) * rad * 1.15, cy + math.sin(a) * rad * 1.15, z1 - 0.3))
        en_vine(p, r, v, r.uniform(2.5, min(6.0, z1 - 0.5)), 1.5)
    return p


def en_log(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    pts = [Vector((-5.2 + i * 1.3, 0.2 * math.sin(i * 1.1), 0.95 + 0.06 * math.sin(i * 1.7))) for i in range(9)]
    rs = [1.05, 1.15, 1.12, 1.08, 1.1, 1.05, 1.0, 1.02, 0.98]
    en_tube(p, "Bark", pts, rs, 12, 0.06, 6, 0.4, 0.18, seed)
    for side, q, rr in ((-1, pts[0], rs[0]), (1, pts[-1], rs[-1])):
        p.tube("BarkPale", [q + Vector((side * 0.02, 0, 0)), q + Vector((side * 0.06, 0, 0))], [rr * 0.82, rr * 0.8], 12)
        for k in range(5 if side > 0 else 0):
            a = k / 5 * math.tau + r.uniform(-0.3, 0.3)
            b = q + Vector((0, math.cos(a) * rr * 0.75, math.sin(a) * rr * 0.75))
            p.tube("Bark", [b, b + Vector((r.uniform(0.5, 1.2), 0, 0))], [0.22, 0.03], 4)
    en_moss_on(p, r, pts[1:], rs[1:], 0.82, 0.8, 0.32)
    p.tube("Bark", [pts[3] + Vector((0, 0.5, 0.6)), pts[3] + Vector((0.4, 1.0, 2.1)), pts[3] + Vector((0.5, 1.2, 2.6))], [0.3, 0.18, 0.05], 5)
    for k in range(4):
        q = pts[2 + k]
        a = r.uniform(-0.6, 0.6) - math.pi / 2
        for j in range(2):
            s = r.uniform(0.4, 0.65) * (1 - j * 0.3)
            b = q + Vector((r.uniform(-0.3, 0.3), math.cos(a) * rs[2] * 0.95, math.sin(a) * rs[2] * 0.95 + j * 0.4))
            p.tube("BarkPale", [b, b + Vector((0, 0, 0.1))], [s, s * 0.8], 7)
    for k in range(3):
        q = pts[5 + k // 2] + Vector((r.uniform(-0.4, 0.4), r.uniform(-0.3, 0.3), rs[5] * 0.85))
        h = r.uniform(0.35, 0.6)
        p.tube("BarkPale", [q, q + Vector((0, 0, h))], [0.07, 0.06], 5)
        p.tube("Spirit", [q + Vector((0, 0, h - 0.05)), q + Vector((0, 0, h + 0.1)), q + Vector((0, 0, h + 0.2))], [0.26, 0.24, 0.05], 7)
    p.spirit(tuple(pts[6] + Vector((0, -1.2, 1.2))))
    for k in range(4):
        en_frond(p, r, Vector((-4.6, r.uniform(-1.3, 1.3), 0)), r.uniform(0, math.tau), r.uniform(1.5, 2.2), 0.8, 0.4, 0.75, segs=3)
    for i in range(0, 8, 2):
        a, b = pts[i], pts[i + 2]
        p.solid(((b - a).length, 2.1, 2.0), ((a + b) / 2 - Vector((0, 0, 0.05))), math.atan2(b.y - a.y, b.x - a.x))
    return p


def en_stump(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    zs = [-0.4, 0.4, 1.0, 1.6]
    rs = [1.9, 1.55, 1.42, 1.38]
    rings = en_tube(p, "Bark", [(0, 0, z) for z in zs], rs, 12, 0.12, 6, 0.3, 0.12, seed)
    p.tube("BarkPale", [(0, 0, 1.5), (0, 0, 1.66)], [1.24, 1.2], 12)
    a0 = r.uniform(0, math.tau)
    for k, (da, h, w) in enumerate(((0.0, 0.9, 0.42), (0.55, 0.5, 0.3), (2.6, 0.35, 0.26))):
        a = a0 + da
        q = Vector((math.cos(a) * 1.18, math.sin(a) * 1.18, 1.5))
        p.tube("Bark", [q, q + Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, h * 0.6)), q + Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, h))], [w, w * 0.6, 0.04], 5)
    for k in range(4):
        rp, rr = en_root(p, r, 0.4, k / 4 * math.tau + r.uniform(-0.4, 0.4), 1.0, r.uniform(1.6, 2.4), 0.6, 1.3, "Bark", 6, 5, solid=False)
        if k % 2:
            en_moss_on(p, r, rp, [x * 1.3 for x in rr], 0.8, 0.6, 0.35)
    a = r.uniform(0, math.tau)
    mp = [Vector((math.cos(a) * 1.35, math.sin(a) * 1.35, z)) for z in (0.0, 0.6, 1.2, 1.72)]
    en_tube(p, "Moss", mp + [Vector((math.cos(a) * 0.6, math.sin(a) * 0.6, 1.75))], [0.9, 0.8, 0.7, 0.55, 0.3], 7, 0.0, None, 0.0, 0.25, seed, 0.4)
    for j in range(3):
        en_frond(p, r, Vector((math.cos(a + 2.2) * 1.8, math.sin(a + 2.2) * 1.8, 0)), a + 2.2 + r.uniform(-0.8, 0.8), 1.6, 0.8, 0.4, 0.7, segs=3)
    p.solid((2.9, 2.9, 1.7), (0, 0, 0.85))
    p.solid((2.9, 2.9, 1.7), (0, 0, 0.85), math.pi / 4)
    return p


# ---------------------------------------------------------------- outdoor props

def en_solidify(p, mat, verts, faces, thick):
    tmp = bmesh.new()
    vs = [tmp.verts.new(v) for v in verts]
    for f in faces:
        tmp.faces.new([vs[j] for j in f])
    bmesh.ops.solidify(tmp, geom=tmp.faces[:], thickness=thick)
    tmp.verts.index_update()
    p.add(mat, [v.co.copy() for v in tmp.verts], [[v.index for v in f.verts] for f in tmp.faces])
    tmp.free()


def en_slab(p, mat, outline, y, thick, rz=0.0, origin=(0, 0, 0)):
    """a flat plate from an (x, z) outline, standing in the XZ plane at depth y"""
    m = Matrix.Translation(origin) @ Matrix.Rotation(rz, 4, "Z")
    n = len(outline)
    front = [m @ Vector((x, y - thick / 2, z)) for x, z in outline]
    back = [m @ Vector((x, y + thick / 2, z)) for x, z in outline]
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    for k in range(n):
        j = (k + 1) % n
        faces.append([k, j, n + j, n + k])
    p.add(mat, front + back, faces)


def en_leaf_outline(L, w, n=6):
    """a pointed leaf shape, base at z = 0, tip at z = L"""
    right = [(w * math.sin(math.pi * (k / n) ** 0.8) * (1 - 0.15 * k / n), L * k / n) for k in range(1, n)]
    return [(0.0, 0.0)] + right + [(0.0, L)] + [(-x, z) for x, z in reversed(right)]


def en_lamp(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    path = [(0, 0, -0.3), (0.05, 0, 1.4), (0.15, 0.05, 3.3), (0.05, 0, 5.0), (0.25, 0, 6.3), (0.85, 0, 7.15), (1.7, 0, 7.45),
            (2.45, 0, 7.15), (2.75, 0, 6.55), (2.55, 0, 6.05), (2.15, 0, 6.0), (2.0, 0, 6.35), (2.2, 0, 6.6)]
    rad = [0.5, 0.36, 0.32, 0.3, 0.27, 0.24, 0.21, 0.18, 0.15, 0.12, 0.09, 0.07, 0.05]
    en_tube(p, "Bark", path, rad, 8, 0.12, 4, 0.5, 0.1, seed)
    vp = []
    for j in range(16):
        t = j / 15
        z = t * 5.6
        a = t * math.tau * 1.4
        q, rq = en_lerp([Vector(v) for v in path[:5]], rad[:5], z / 6.6)
        vp.append(Vector((q.x + math.cos(a) * (rq + 0.06), q.y + math.sin(a) * (rq + 0.06), z)))
    en_tube(p, "Bark", vp, [0.13] * 15 + [0.04], 5)
    for k in range(3):
        en_root(p, r, 0.1, k / 3 * math.tau + 0.4, 0.7, 1.4, 0.32, 1.3, "Bark", 6, 4, solid=False)
    elantern(p, (1.25, 0, 5.4), 0.8, 0.8)
    for q, a in (((2.7, 0, 6.7), 0.3), ((0.4, 0.1, 6.8), 2.4), ((2.2, 0, 7.4), -0.8), ((0.3, 0.2, 4.8), 1.9)):
        en_strip(p, "LeavesFine", q, Vector(q) + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.35)), 0.7, 0.5, r.uniform(-0.6, 0.6))
    for k in range(3):
        a = -math.pi / 2 + (k - 1) * 0.7
        b = Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, 0))
        h = 0.3 + 0.15 * k
        p.tube("Bark", [b, b + Vector((0, 0, h))], [0.06, 0.05], 4)
        p.tube("Spirit", [b + Vector((0, 0, h - 0.04)), b + Vector((0, 0, h + 0.1)), b + Vector((0, 0, h + 0.18))], [0.2 + 0.03 * k, 0.17, 0.04], 6)
    p.spirit((0.0, -0.9, 0.5))
    p.solid((0.9, 0.9, 7.2), (0.1, 0, 3.6))
    return p


def en_stonelamp(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    p.box("Stone", (1.9, 1.9, 0.35), (0, 0, 0.17), rz=0.05, bevel=0.1)
    p.box("StoneDark", (1.45, 1.45, 0.3), (0, 0, 0.48), rz=0.05, bevel=0.08)
    p.tube("Stone", [(0, 0, 0.6), (0, 0, 1.1), (0, 0, 1.75), (0, 0, 1.95)], [0.42, 0.36, 0.38, 0.55], 8)
    for z in (0.95, 1.55):
        p.tube("StoneDark", [(0, 0, z), (0, 0, z + 0.1)], [0.44, 0.44], 8)
    p.box("Rune", (0.12, 0.06, 0.45), (0, -0.39, 1.33))
    p.box("Rune", (0.32, 0.06, 0.08), (0, -0.39, 1.4), ry=0.5)
    p.box("Stone", (1.35, 1.35, 0.22), (0, 0, 2.05), rz=0.785, bevel=0.07)
    p.box("Glow", (0.7, 0.7, 0.72), (0, 0, 2.55))
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p.box("StoneDark", (0.2, 0.2, 0.85), (math.cos(a) * 0.48, math.sin(a) * 0.48, 2.58), rz=a)
    p.tube("StoneDark", [(0, 0, 2.98), (0, 0, 3.12), (0, 0, 3.4), (0, 0, 3.75), (0, 0, 3.95)], [1.25, 1.18, 0.82, 0.3, 0.12], 4)
    p.tube("Moss", [(0.05, 0.05, 3.14), (0.05, 0.05, 3.38), (0.05, 0.05, 3.62)], [1.12, 0.84, 0.42], 4)
    for a in (0.0, math.pi / 2, math.pi, 1.5 * math.pi):
        q = Vector((math.cos(a + math.pi / 4) * 1.2, math.sin(a + math.pi / 4) * 1.2, 3.05))
        p.tube("StoneDark", [q, q + Vector((math.cos(a + math.pi / 4) * 0.2, math.sin(a + math.pi / 4) * 0.2, 0.35))], [0.12, 0.05], 4)
    p.tube("Stone", [(0, 0, 3.85), (0, 0, 4.1), (0, 0, 4.35)], [0.12, 0.2, 0.02], 6)
    p.lights.append((0, 0, 2.55))
    p.solid((1.9, 1.9, 0.65), (0, 0, 0.32))
    p.solid((1.3, 1.3, 3.5), (0, 0, 2.3))
    return p


def en_chimes(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for sx in (-1, 1):
        path = [(sx * 2.3, 0, -0.3), (sx * 2.25, 0, 2.0), (sx * 2.15, 0.05, 4.2), (sx * 1.95, 0, 5.6), (sx * 1.55, 0, 6.25), (sx * 1.05, 0, 6.45)]
        en_tube(p, "Bark", path, [0.4, 0.3, 0.27, 0.24, 0.2, 0.14], 7, 0.12, 3, 0.4, 0.1, seed + sx)
        for a in (0.0, 1.6, -1.6):
            en_root(p, r, 0.1, (0 if sx > 0 else math.pi) + a + r.uniform(-0.4, 0.4), 0.7, 1.3, 0.28, 1.3, "Bark", 6, 4, solid=False, at=(sx * 2.3, 0))
        p.solid((0.75, 0.75, 6.3), (sx * 2.2, 0, 3.15))
    p.beam("Timber", (-2.5, 0, 5.85), (2.5, 0, 5.85), 0.32, 0.38)
    for sx in (-1, 1):
        en_slab(p, "Timber", en_leaf_outline(0.9, 0.3), 0, 0.12, 0, (sx * 2.5, 0, 5.85 - 0.45))
    xs = [-1.55, -1.05, -0.55, 0.55, 1.05, 1.55]
    for k, x in enumerate(xs):
        L = 2.4 - abs(x) * 0.65 + r.uniform(-0.1, 0.1)
        top = 5.15 - abs(x) * 0.12
        p.beam("Rope", (x, 0, 5.7), (x, 0, top + 0.05), 0.05)
        p.tube("Brass", [(x, 0, top), (x, 0, top - L)], [0.12, 0.12], 6)
        p.tube("Brass", [(x, 0, top + 0.05), (x, 0, top - 0.08)], [0.15, 0.15], 6)
    p.beam("Rope", (0, 0, 5.7), (0, 0, 4.3), 0.05)
    p.tube("Spirit", [(0, 0, 4.35), (0, 0, 3.95), (0, 0, 3.4)], [0.0, 0.34, 0.0], 6)
    p.tube("Timber", [(0, 0, 2.95), (0, 0, 3.05)], [0.45, 0.45], 8)
    p.beam("Rope", (0, 0, 3.4), (0, 0, 3.05), 0.04)
    p.spirit((0, -0.6, 3.9))
    for k in range(5):
        x = r.uniform(-2.4, 2.4)
        h = r.uniform(1.0, 2.2)
        en_strip(p, "Vine", (x, -0.2, 5.9 - h), (x, -0.2, 6.05), 0.8, 0.9, math.pi / 2 + r.uniform(-0.3, 0.3))
    for sx in (-1, 1):
        for k in range(3):
            q = (sx * 2.2, 0, r.uniform(1.0, 4.8))
            a = (0 if sx > 0 else math.pi) + r.uniform(-1.0, 1.0)
            en_strip(p, "LeavesFine", q, Vector(q) + Vector((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.4)), 0.65, 0.45, r.uniform(-0.5, 0.5))
    return p


def en_planter(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    path = [(0, 0, -0.3), (0.05, 0, 2.0), (-0.05, 0, 4.2), (0.15, 0, 5.4), (0.7, 0, 6.15), (1.5, 0, 6.35), (2.15, 0, 6.05), (2.3, 0, 5.6)]
    en_tube(p, "Bark", path, [0.36, 0.28, 0.25, 0.22, 0.19, 0.16, 0.12, 0.08], 7, 0.12, 3, 0.4, 0.1, seed)
    for k in range(3):
        en_root(p, r, 0.1, k / 3 * math.tau + 0.3, 0.6, 1.2, 0.28, 1.3, "Bark", 6, 4, solid=False)
    hook = Vector((2.3, 0, 5.55))
    c = Vector((2.3, 0, 3.4))
    p.tube("Timber", [c + Vector((0, 0, -0.55)), c + Vector((0, 0, -0.35)), c, c + Vector((0, 0, 0.35)), c + Vector((0, 0, 0.42))], [0.25, 0.8, 1.05, 1.12, 1.05], 10)
    for z, rr in ((-0.12, 1.07), (0.22, 1.14)):
        p.tube("Rope", [c + Vector((0, 0, z)), c + Vector((0, 0, z + 0.09))], [rr, rr], 10)
    for k in range(3):
        a = k / 3 * math.tau + 0.5
        p.beam("Rope", c + Vector((math.cos(a) * 1.05, math.sin(a) * 1.05, 0.38)), hook, 0.05)
    en_clump(p, r, c + Vector((0, 0, 0.8)), 1.1, 16, 0.7, "Leaves", "Leaves", "FlowerPink", 0.6, (0.55, 0.85), core=False)
    for k in range(5):
        a = k / 5 * math.tau + r.uniform(-0.3, 0.3)
        q = c + Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, 0.4))
        en_strip(p, "Vine", q - Vector((0, 0, r.uniform(1.2, 2.2))), q, 0.6, 0.75, a + r.uniform(-0.3, 0.3))
    p.solid((0.75, 0.75, 6.2), (0.05, 0, 3.1))
    return p


def en_herbrack(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for x in (-2.1, 2.1):
        p.beam("Timber", (x, -0.9, 0), (x, 0, 3.6), 0.22)
        p.beam("Timber", (x, 0.9, 0), (x, 0, 3.6), 0.22)
        p.beam("Timber", (x, -0.55, 1.2), (x, 0.55, 1.2), 0.14)
        p.solid((0.3, 1.9, 3.6), (x, 0, 1.8))
    p.tube("Timber", [(-2.4, 0, 3.5), (2.4, 0, 3.5)], [0.11, 0.11], 6)
    for y in (-0.5, 0.5):
        p.tube("Timber", [(-2.2, y, 2.55), (2.2, y, 2.55)], [0.08, 0.08], 5)
    spots = [(x, 0, 3.5) for x in (-1.7, -1.05, -0.4, 0.3, 0.95, 1.6)] + [(x, y, 2.55) for x, y in ((-1.4, -0.5), (-0.2, -0.5), (1.1, -0.5), (-0.8, 0.5), (0.6, 0.5))]
    for k, (x, y, z) in enumerate(spots):
        mat = ("LeavesFine", "Fern", "Wisteria")[k % 3]
        L = r.uniform(0.9, 1.3)
        p.box("Rope", (0.2, 0.2, 0.18), (x, y, z - 0.18))
        for j in range(3):
            a = j / 3 * math.pi + r.uniform(-0.2, 0.2)
            q0 = Vector((x, y, z - 0.15))
            q1 = q0 + Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, -L))
            en_strip(p, mat, q1, q0, 0.55, 0.25, a)
    p.box("Plank", (3.0, 1.3, 0.18), (0.3, -1.85, 1.25), bevel=0.04)
    for x in (-1.0, 1.6):
        for y in (-2.35, -1.35):
            p.beam("Timber", (x, y, 0), (x, y, 1.18), 0.16)
    p.box("Timber", (2.7, 0.12, 0.12), (0.3, -1.85, 0.45))
    for k, x in enumerate((-0.7, -0.15, 0.4)):
        h = r.uniform(0.45, 0.7)
        p.tube("Plaster", [(x, -1.9, 1.34), (x, -1.9, 1.34 + h * 0.6), (x, -1.9, 1.34 + h)], [0.16, 0.2, 0.12], 7)
        en_card(p, "LeavesFine", (x, -1.9, 1.5 + h), 0.6, (0.2, -1, 1))
    p.tube("Stone", [(1.0, -1.8, 1.34), (1.0, -1.8, 1.55), (1.0, -1.8, 1.65)], [0.3, 0.34, 0.3], 8)
    p.beam("Timber", (1.0, -1.8, 1.6), (1.25, -1.9, 2.05), 0.08)
    for k in range(3):
        en_strip(p, ("LeavesFine", "Fern", "Wisteria")[k], (-0.2 + k * 0.4, -1.65, 1.36), (0.2 + k * 0.4, -2.0, 1.4), 0.45, 0.35, 1.4)
    p.solid((3.0, 1.3, 1.35), (0.3, -1.85, 0.67))
    return p


def en_bench(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for k, y in enumerate((-0.42, 0.0, 0.42)):
        p.box("Plank", (4.4 + r.uniform(-0.05, 0.05), 0.4, 0.16), (r.uniform(-0.04, 0.04), y, 0.98), bevel=0.04)
    for sx in (-1, 1):
        p.beam("Timber", (sx * 1.6, -0.6, 0.86), (sx * 1.6, 0.65, 0.86), 0.24)
        for sy in (-1, 1):
            leg = [(sx * 1.6, sy * 0.45, 0.85), (sx * 1.65, sy * 0.5, 0.5), (sx * 1.85, sy * 0.6, 0.15), (sx * 2.1, sy * 0.75, -0.1)]
            en_tube(p, "Bark", leg, [0.17, 0.17, 0.2, 0.14], 6, 0.1, 3, 0.0, 0.1, k)
        back = [(sx * 1.6, 0.6, 0.9), (sx * 1.62, 0.75, 1.5), (sx * 1.6, 0.85, 2.1), (sx * 1.7, 0.85, 2.45), (sx * 1.95, 0.8, 2.55)]
        en_tube(p, "Bark", back, [0.16, 0.14, 0.13, 0.11, 0.07], 6)
        arm = [(sx * 2.15, 0.5, 1.0), (sx * 2.25, 0.2, 1.45), (sx * 2.2, -0.3, 1.55), (sx * 2.15, -0.55, 1.35), (sx * 2.2, -0.45, 1.15)]
        en_tube(p, "Bark", arm, [0.14, 0.13, 0.12, 0.09, 0.05], 6)
        p.beam("Bark", (sx * 1.6, 0.5, 0.95), (sx * 2.15, 0.5, 1.02), 0.14)
    for z in (1.55, 2.2):
        pts = [(x, 0.8 + 0.04 * (x / 1.6) ** 2, z + 0.06 * (1 - (x / 1.6) ** 2)) for x in (-1.7, -0.85, 0, 0.85, 1.7)]
        en_tube(p, "Timber", pts, [0.12] * 5, 6)
    for k, x in enumerate((-0.6, 0.0, 0.6)):
        en_slab(p, "Timber", en_leaf_outline(0.55 if k != 1 else 0.7, 0.2), 0.8, 0.1, 0, (x, 0, 1.6))
    p.mark("Seat", -1.0, 0.0, 1.06, 0.0)
    p.mark("Seat", 1.0, 0.0, 1.06, 0.0)
    p.solid((4.4, 1.3, 1.06), (0, 0, 0.53))
    p.solid((4.4, 0.35, 1.6), (0, 0.82, 1.85))
    p.solid((0.4, 1.2, 1.6), (-2.2, 0, 0.8))
    p.solid((0.4, 1.2, 1.6), (2.2, 0, 0.8))
    return p


def en_well(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for row in range(3):
        n = 11
        for k in range(n):
            a = (k + 0.5 * (row % 2)) / n * math.tau
            p.box("Stone", (math.tau * 2.0 / n - 0.06, 0.75, 0.52), (math.cos(a) * 2.0, math.sin(a) * 2.0, 0.27 + row * 0.53), rz=a + math.pi / 2, bevel=0.1, jitter=0.04, rng=r)
    p.tube("Stone", [(0, 0, 1.62), (0, 0, 1.82)], [2.45, 2.45], 14)
    p.tube("Water", [(0, 0, 0.7), (0, 0, 0.78)], [1.65, 1.65], 12)
    p.tube("Stone", [(0, 0, -0.3), (0, 0, 0.7)], [1.7, 1.7], 12)
    for k in range(5):
        a = r.uniform(0, math.tau)
        q = Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, 1.82))
        p.tube("Moss", [q, q + Vector((0, 0, 0.12))], [r.uniform(0.4, 0.7), 0.3], 6)
    for sx in (-1, 1):
        p.box("Timber", (0.38, 0.38, 3.4), (sx * 2.15, 0, 3.4), bevel=0.05)
        p.beam("Timber", (sx * 2.15, 0, 4.4), (sx * 1.2, 0, 4.95), 0.18)
        p.solid((0.5, 0.5, 5.2), (sx * 2.15, 0, 2.6))
    p.beam("Timber", (-2.5, 0, 3.4), (2.5, 0, 3.4), 0.22)
    p.beam("Timber", (2.5, 0, 3.4), (2.5, -0.5, 3.4), 0.1)
    p.beam("Timber", (2.5, -0.5, 3.4), (2.5, -0.5, 2.9), 0.1)
    p.tube("Rope", [(0, 0, 3.3), (0, 0, 3.5)], [0.3, 0.3], 8)
    rise, half = 1.5, 2.0
    for sx in (-2.7, 2.7):
        for sy in (-1, 1):
            p.beam("Timber", (sx, sy * (half + 0.25), 4.3), (sx, 0, 4.4 + rise + 0.15), 0.18)
    for sy in (-1, 1):
        p.beam("Timber", (-2.9, sy * half, 4.45), (2.9, sy * half, 4.45), 0.16)
        for row in range(5):
            t = (row + 0.5) / 5
            y = sy * (half + 0.2) * (1 - t)
            z = 4.45 + rise * t + 0.15
            for k in range(6):
                x = -2.75 + k * 1.1 + r.uniform(-0.1, 0.1) + (0.4 if row % 2 else 0)
                en_card(p, "Leaves", (min(x, 2.8), y, z), 1.25, (r.uniform(-0.15, 0.15), sy * 0.8, 1.0))
    p.beam("Timber", (-3.0, 0, 6.05), (3.0, 0, 6.05), 0.22)
    p.beam("Rope", (0, 0, 3.3), (0.6, 0, 2.0), 0.05)
    b = Vector((0.65, 0, 1.4))
    p.tube("Plank", [b, b + Vector((0, 0, 0.6))], [0.36, 0.42], 8)
    p.tube("Iron", [b + Vector((0, 0, 0.45)), b + Vector((0, 0, 0.53))], [0.43, 0.43], 8)
    p.beam("Rope", b + Vector((-0.35, 0, 0.6)), b + Vector((0, 0, 0.6)) + Vector((0, 0, 0.0)), 0.04)
    for k in range(8):
        a = k / 8 * math.tau
        p.solid((2 * 2.4 * math.tan(math.pi / 8) * 1.05, 0.8, 1.82), (math.cos(a) * 2.0, math.sin(a) * 2.0, 0.91), a + math.pi / 2)
    return p


def en_sword(p, base, L=8.0, w=0.95):
    """the elven greatsword standing point down at base: Steel blade with a glowing fuller, leaf guard, red grip"""
    x, y, z = base
    blade = [(-w * 0.18, 0.0), (w * 0.18, 0.0), (w * 0.5, L * 0.12), (w * 0.5, L * 0.86), (w * 0.62, L * 0.9), (-w * 0.62, L * 0.9), (-w * 0.5, L * 0.86), (-w * 0.5, L * 0.12)]
    en_slab(p, "Steel", blade, 0, 0.22, 0, (x, y, z))
    p.box("Rune", (w * 0.16, 0.3, L * 0.62), (x, y, z + L * 0.5))
    g = z + L * 0.9
    for sx in (-1, 1):
        p.tube("Gold", [(x, y, g + 0.1), (x + sx * w * 0.9, y, g + 0.05), (x + sx * w * 1.6, y, g + 0.3), (x + sx * w * 1.9, y, g + 0.7)], [0.2, 0.18, 0.13, 0.04], 6)
    p.box("Gold", (w * 0.6, 0.4, 0.35), (x, y, g + 0.12), bevel=0.06)
    p.tube("ClothRed", [(x, y, g + 0.3), (x, y, g + 1.55)], [0.19, 0.17], 7)
    for k in range(3):
        p.tube("Gold", [(x, y, g + 0.4 + k * 0.5), (x, y, g + 0.48 + k * 0.5)], [0.22, 0.22], 7)
    p.tube("Gold", [(x, y, g + 1.55), (x, y, g + 1.75), (x, y, g + 2.05), (x, y, g + 2.2)], [0.18, 0.32, 0.3, 0.06], 6)
    p.box("Rune", (0.22, 0.12, 0.22), (x, y - 0.24, g + 1.9), ry=0.785)
    p.box("Rune", (0.22, 0.12, 0.22), (x, y + 0.24, g + 1.9), ry=0.785)
    return g + 2.2


def en_swordstone(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    en_boulder(p, r, 6.4, 3.0, 0, 0, True, ("Rock", "Rock"), 0.9, True, True)
    top = en_sword(p, (0.0, 0.0, 1.6), 6.4, 0.95)
    p.solid((1.3, 0.45, top - 3.0), (0, 0, (top + 3.0) / 2))
    n = 14
    for k in range(n):
        a0, a1 = k / n * math.tau, (k + 0.62) / n * math.tau
        q0 = Vector((math.cos(a0) * 5.1, math.sin(a0) * 5.1, 0.06))
        q1 = Vector((math.cos(a1) * 5.1, math.sin(a1) * 5.1, 0.06))
        p.beam("Rune", q0, q1, 0.22, 0.12)
        a = (k + 0.81) / n * math.tau
        p.box("Rune", (0.32, 0.12, 0.12), (math.cos(a) * 5.1, math.sin(a) * 5.1, 0.06), rz=a, ry=0.0)
    for k in range(10):
        a = (k + 0.5) / 10 * math.tau + r.uniform(-0.05, 0.05)
        p.box("Ashlar", (math.tau * 4.4 / 10 - 0.18, 1.3, 0.24), (math.cos(a) * 4.35, math.sin(a) * 4.35, 0.12), rz=a + math.pi / 2, bevel=0.07, jitter=0.03, rng=r)
        g = (k * 0.7) % 1
        p.box("Rune", (0.4 + g * 0.3, 0.1, 0.06), (math.cos(a) * 4.35, math.sin(a) * 4.35, 0.25), rz=a + math.pi / 2 + g)
    p.spirit((0, -3.2, 3.0))
    return p


def en_waystone(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    levels = [(-0.5, 1.0), (0.6, 1.02), (2.5, 0.95), (4.6, 0.86), (6.2, 0.72), (6.9, 0.5), (7.3, 0.2)]
    shape = [(-1.0, -0.55), (1.0, -0.55), (1.2, 0.0), (0.95, 0.6), (-0.95, 0.6), (-1.2, 0.0)]
    verts = []
    for i, (z, f) in enumerate(levels):
        tilt = 0.35 * (z / 7.3) ** 2
        for k, (sx, sy) in enumerate(shape):
            j = 0.0 if k < 2 and 0 < i < len(levels) - 2 else r.uniform(-0.1, 0.1)
            verts.append(Vector((sx * f * 0.95 + tilt + j, sy * f + (0.0 if k < 2 else j), z + (r.uniform(-0.25, 0.25) if i == len(levels) - 1 else 0))))
    n = len(shape)
    faces = [list(range(n - 1, -1, -1))]
    for i in range(len(levels) - 1):
        for k in range(n):
            m = (k + 1) % n
            faces.append([i * n + k, i * n + m, (i + 1) * n + m, (i + 1) * n + k])
    faces.append([(len(levels) - 1) * n + k for k in range(n)])
    p.add("Rock", verts, faces)
    en_mosscap(p, r, verts[-n:], 0.6)
    for zc in (2.0, 3.6, 5.0):
        f = 1.0 - (zc / 7.3) * 0.25
        t = 0.35 * (zc / 7.3) ** 2
        y = -0.55 * f - 0.04
        p.box("Rune", (0.12, 0.08, 1.0), (t, y, zc))
        p.box("Rune", (0.55, 0.08, 0.11), (t - 0.2, y, zc + 0.25), ry=0.6)
        p.box("Rune", (0.55, 0.08, 0.11), (t + 0.2, y, zc + 0.25), ry=-0.6)
    p.tube("Rune", [(0.0, -0.6, 5.9), (0.0, -0.64, 5.9)], [0.32, 0.32], 8)
    for k in range(7):
        a = k / 7 * math.tau + r.uniform(-0.3, 0.3)
        d = r.uniform(1.4, 1.9)
        p.box("RockDark", (r.uniform(0.5, 0.9), r.uniform(0.5, 0.8), r.uniform(0.3, 0.6)), (math.cos(a) * d, math.sin(a) * d, 0.12), rz=r.uniform(0, 3), rx=r.uniform(-0.2, 0.2), bevel=0.1)
    for k in range(5):
        a = k / 5 * math.tau + 0.4
        en_frond(p, r, Vector((math.cos(a) * 1.3, math.sin(a) * 0.9, 0)), a + r.uniform(-0.5, 0.5), r.uniform(1.4, 2.0), 0.9, 0.38, 0.75, segs=3)
    p.tube("Moss", [(0.9, 0.3, 0.0), (1.0, 0.25, 1.0), (0.9, 0.2, 1.7)], [0.7, 0.45, 0.15], 6)
    p.spirit((0.0, -2.0, 3.5))
    p.solid((2.2, 1.3, 7.0), (0.1, 0, 3.5))
    return p


def en_banner(name, seed, magic):
    p = EPiece(name)
    r = random.Random(seed)
    cloth = "Cloth" if magic else "ClothRed"
    p.box("Stone", (1.6, 1.6, 0.4), (0, 0, 0.2), bevel=0.1)
    p.box("Stone", (1.1, 1.1, 0.4), (0, 0, 0.6), rz=0.785, bevel=0.08)
    p.tube("Timber", [(0, 0, 0.6), (0, 0, 6.0), (0, 0, 11.2)], [0.24, 0.2, 0.17], 8)
    en_slab(p, "Gold", en_leaf_outline(1.2, 0.35), 0, 0.12, 0, (0, 0, 11.1))
    en_slab(p, "Gold", en_leaf_outline(1.2, 0.35), 0, 0.12, math.pi / 2, (0, 0, 11.1))
    p.tube("Gold", [(0, 0, 10.85), (0, 0, 11.05)], [0.26, 0.26], 8)
    p.beam("Timber", (-2.1, 0, 10.4), (2.1, 0, 10.4), 0.2)
    for sx in (-1, 1):
        p.tube("Gold", [(sx * 2.1, 0, 10.4), (sx * 2.25, 0, 10.4), (sx * 2.35, 0, 10.6), (sx * 2.3, 0, 10.75)], [0.13, 0.13, 0.1, 0.04], 6)
    cols, rows = 7, 11
    W, H = 3.6, 7.0
    verts, faces = [], []
    for i in range(rows):
        t = i / (rows - 1)
        for k in range(cols):
            u = k / (cols - 1)
            x = (u - 0.5) * W
            z = 10.25 - t * H
            if i == rows - 1:
                z += 1.1 * abs(u - 0.5) * 2 - 0.0 if abs(u - 0.5) < 0.5 else 0
                z += -1.1 if 0 < k < cols - 1 and abs(u - 0.5) > 0.1 else 0
            y = -0.25 + 0.14 * math.sin(u * 5.0 + t * 2.0) * t + 0.12 * t
            verts.append(Vector((x, y, z)))
    for i in range(rows - 1):
        for k in range(cols - 1):
            a = i * cols + k
            faces.append([a, a + 1, a + cols + 1, a + cols])
    en_solidify(p, cloth, verts, faces, 0.08)
    for k in range(cols - 1):
        a, b = verts[(rows - 1) * cols + k], verts[(rows - 1) * cols + k + 1]
        p.beam("Gold", a + Vector((0, -0.06, 0)), b + Vector((0, -0.06, 0)), 0.1)
    for i in range(rows - 1):
        for side in (0, cols - 1):
            a, b = verts[i * cols + side], verts[(i + 1) * cols + side]
            p.beam("Gold", a + Vector((0, -0.06, 0)), b + Vector((0, -0.06, 0)), 0.1)
    yc = -0.25 + 0.12 * 0.45 + 0.14 * math.sin(2.5 + 0.9) * 0.45 - 0.14
    zc = 10.25 - 0.45 * H + 0.4
    if magic:
        en_slab(p, "Gold", en_leaf_outline(2.6, 0.75, 8), yc, 0.08, 0, (0, 0, zc - 1.3))
        p.box("Rune", (0.1, 0.14, 2.1), (0, yc - 0.04, zc - 0.2))
        for k in range(3):
            for sx in (-1, 1):
                p.box("Rune", (0.55, 0.14, 0.08), (sx * 0.24, yc - 0.04, zc - 0.7 + k * 0.5), ry=sx * 0.7)
        for k in range(12):
            a = k / 12 * math.tau
            p.box("Rune", (0.32, 0.14, 0.12), (math.cos(a) * 1.35, yc - 0.03, zc + math.sin(a) * 1.35 - 0.1), ry=-a + math.pi / 2)
    else:
        for sx in (-1, 1):
            m = Matrix.Rotation(sx * 0.55, 3, "Y")
            def at(v):
                return Vector((0, yc - 0.05, zc - 0.2)) + m @ Vector(v)
            p.beam("Steel", at((0, 0, -1.9)), at((0, 0, 1.0)), 0.3, 0.1)
            p.beam("Gold", at((-0.55, 0, 1.0)), at((0.55, 0, 1.0)), 0.16, 0.14)
            p.beam("Gold", at((0, 0, 1.05)), at((0, 0, 1.6)), 0.14, 0.14)
            p.box("Gold", (0.24, 0.16, 0.24), at((0, 0, 1.7)), ry=0.785)
        p.tube("Gold", [(0, yc - 0.02, zc + 1.9), (0, yc - 0.06, zc + 1.9)], [0.3, 0.3], 8)
    p.solid((0.5, 0.5, 11.2), (0, 0, 5.6))
    p.solid((1.6, 1.6, 0.8), (0, 0, 0.4))
    return p


def en_archtree(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    tips = []
    for sx in (-1, 1):
        path = [(-6.6, 0, -0.6), (-6.4, 0, 1.6), (-6.0, 0, 4.2), (-5.4, 0, 6.9), (-4.5, 0, 9.3), (-3.1, 0, 11.3), (-1.4, 0, 12.6), (0.3, 0, 13.3), (1.8, 0, 13.6)]
        pts = [Vector((sx * x, sx * 0.45 * math.sin(i * 0.9), z + (0.3 if sx > 0 else 0))) for i, (x, y, z) in enumerate(path)]
        rs = [1.55, 1.1, 0.95, 0.88, 0.8, 0.72, 0.62, 0.48, 0.3]
        en_tube(p, "Bark", pts, rs, 9, 0.14, 4, 0.6, 0.15, seed + sx)
        en_trunk_solid(p, pts[:7], rs[:7], 1.5)
        for k in range(3):
            en_root(p, r, 0.0, (math.pi if sx < 0 else 0) + (k - 1) * 1.3 + r.uniform(-0.3, 0.3), 1.6, r.uniform(2.0, 3.0), 0.75, 1.3, "Bark", 7, 5, solid=False, at=(pts[0].x, pts[0].y))
        for t, d in ((0.62, (sx * 0.9, r.uniform(-0.4, 0.4), 0.6)), (0.85, (-sx * 0.3, r.uniform(-0.5, 0.5), 0.9))):
            q, rq = en_lerp(pts, rs, t)
            en_limb(p, r, "Bark", q, Vector(d).normalized(), r.uniform(4.0, 5.0), rq * 0.6, 1, tips, up=0.1, spread=0.6, kids=(2, 2), sides=6, segs=3)
        q, rq = en_lerp(pts, rs, 0.45)
        en_limb(p, r, "Bark", q, Vector((sx * 1.0, r.uniform(-0.4, 0.4), 0.5)).normalized(), 4.0, rq * 0.55, 1, tips, up=0.2, spread=0.6, kids=(2, 2), sides=6, segs=3)
        elantern(p, (sx * 7.6, -0.9, 5.9), 0.7, 0.5)
        p.beam("Timber", (sx * 5.6, -0.2, 7.0), (sx * 7.6, -0.9, 7.15), 0.14)
    for q, L, d in tips:
        R = 1.8 + L * 0.3
        en_clump(p, r, q + Vector((0, 0, R * 0.15)), R, int(16 + R * 6), 0.62, "LeavesDeep", "Leaves", "LeavesGold", 0.3, (0.42, 0.66))
    for k in range(7):
        x = -6.0 + k * 2.0 + r.uniform(-0.4, 0.4)
        z = 14.2 - abs(x) * 0.42 + r.uniform(-0.3, 0.5)
        en_clump(p, r, (x, r.uniform(-0.6, 0.6), z), 2.5 + r.uniform(0, 0.6), 30, 0.6, "LeavesDeep", "Leaves", "LeavesGold", 0.3, (0.42, 0.66), core=k % 2 == 0)
    for x in (-2.2, 2.2):
        elantern(p, (x, 0, 9.6), 0.75, 1.3)
    for k in range(9):
        x = r.choice((-1, 1)) * r.uniform(4.6, 7.5)
        en_vine(p, r, (x, r.uniform(-1.2, 1.2), r.uniform(10.5, 12.5)), r.uniform(2.5, 5.0), 1.2)
    for k in range(5):
        x = r.uniform(-3.5, 3.5)
        en_vine(p, r, (x, r.uniform(-0.8, 0.8), 12.6), r.uniform(1.0, 2.2), 1.0)
    return p


def en_fence(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    xs = [-3.0, -1.0, 1.0, 3.0]
    for x in xs:
        h = r.uniform(2.15, 2.5)
        en_tube(p, "Bark", [(x, 0, -0.3), (x + r.uniform(-0.05, 0.05), 0, h * 0.6), (x + r.uniform(-0.08, 0.08), 0, h)], [0.2, 0.18, 0.15], 6, 0.1, 3)
        p.tube("Bark", [(x, 0, h), (x, 0, h + 0.15)], [0.15, 0.06], 6)
    for j in range(8):
        z = 0.32 + j * 0.24
        pts = []
        for i in range(17):
            x = -3.15 + i * 0.39375
            y = 0.2 * math.sin(math.pi * (x + 3.0) / 2.0 + j * math.pi)
            pts.append((x, y, z + 0.03 * math.sin(i * 1.3 + j)))
        en_tube(p, "BarkPale", pts, [0.09] * 17, 4)
    for k in range(6):
        x = r.uniform(-3.0, 3.0)
        a = r.choice((-1, 1)) * math.pi / 2 + r.uniform(-0.6, 0.6)
        en_frond(p, r, Vector((x, 0.25 * math.copysign(1, math.sin(a)), 0)), a, r.uniform(1.0, 1.6), 1.0, 0.35, 0.6, segs=3)
    p.solid((6.4, 0.55, 2.4), (0, 0, 1.2))
    return p


def en_gardenbed(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for z in (0.28, 0.72):
        for sy in (-1, 1):
            p.tube("Bark", [(-3.1, sy * 1.5, z), (3.1, sy * 1.5, z + 0.03)], [0.25, 0.24], 7)
        for sx in (-1, 1):
            p.tube("Bark", [(sx * 2.95, -1.5, z + 0.22), (sx * 2.95, 1.5, z + 0.22)], [0.23, 0.23], 7)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box("Timber", (0.32, 0.32, 1.35), (sx * 2.95, sy * 1.5, 0.6), rz=r.uniform(-0.2, 0.2), bevel=0.05)
    p.box("BarkDark", (5.6, 2.75, 0.4), (0, 0, 0.82), bevel=0.15)
    for row, y in enumerate((-0.8, 0.0, 0.8)):
        for k in range(5):
            x = -2.2 + k * 1.1 + r.uniform(-0.15, 0.15)
            kind = (row * 5 + k) % 4
            q = Vector((x, y + r.uniform(-0.1, 0.1), 1.0))
            if kind == 0 or kind == 2:
                for j in range(3):
                    a = j * 1.05 + r.uniform(0, 0.4)
                    en_card(p, "LeavesFine", q + Vector((0, 0, 0.35)), 0.85, (math.cos(a), math.sin(a), 0.25))
            elif kind == 1:
                for j in range(5):
                    a = j / 5 * math.tau
                    en_frond(p, r, q, a, 0.8, 1.0, 0.35, 0.4, segs=2)
            else:
                en_card(p, "FlowerWhite" if row != 1 else "FlowerPink", q + Vector((0, 0, 0.45)), 0.9, (0.1, -0.2, 1))
                en_card(p, "FlowerWhite" if row != 1 else "FlowerPink", q + Vector((0, 0, 0.35)), 0.8, (1, 0.4, 0.4))
    p.solid((6.4, 3.4, 1.05), (0, 0, 0.52))
    return p


def en_footbridge(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    A, H, z0 = 10.5, 2.2, 0.35

    def zf(x):
        return z0 + H * max(0.0, 1 - (x / A) ** 2)

    x = -A
    while x < A - 0.05:
        w = min(0.78, A - x)
        xm = x + w / 2
        ang = math.atan(-2 * H * xm / A ** 2)
        p.box("Plank", (w - 0.06, 4.0 + r.uniform(-0.2, 0.2), 0.22), (xm, r.uniform(-0.06, 0.06), zf(xm) - 0.11), ry=-ang, bevel=0.03)
        x += w
    xs = [-A + i * (2 * A) / 14 for i in range(15)]
    for sy in (-1.55, 1.55):
        for a, b in zip(xs, xs[1:]):
            p.beam("Timber", (a, sy, zf(a) - 0.42), (b, sy, zf(b) - 0.42), 0.3, 0.42)
        arch = [Vector((x, sy, zf(x) - 0.6 - 1.0 * (1 - (x / A) ** 2) ** 0.5 * 0 - 0.6 * (1 - abs(x) / A))) for x in xs]
        en_tube(p, "Timber", [Vector((-A - 0.6, sy, -0.6))] + arch[1:-1] + [Vector((A + 0.6, sy, -0.6))], [0.26] * 15, 6)
    for i in range(1, 14, 2):
        x = xs[i]
        p.beam("Timber", (x, -1.6, zf(x) - 0.65), (x, 1.6, zf(x) - 0.65), 0.22)
    posts = [-A + 0.3 + i * (2 * A - 0.6) / 8 for i in range(9)]
    for sy in (-2.05, 2.05):
        for i, x in enumerate(posts):
            end = i in (0, 8)
            h = 2.6 if end else 1.45
            p.box("Timber", (0.26, 0.26, h + 0.5), (x, sy, zf(x) + h / 2 - 0.25), bevel=0.04)
            if end:
                p.tube("Timber", [(x, sy, zf(x) + h), (x, sy, zf(x) + h + 0.3), (x + 0.05, sy, zf(x) + h + 0.55)], [0.22, 0.18, 0.04], 6)
        for a, b in zip(posts, posts[1:]):
            p.beam("Timber", (a, sy, zf(a) + 1.45), (b, sy, zf(b) + 1.45), 0.18, 0.16)
            m = (a + b) / 2
            sag = [Vector((u, sy, zf(u) + 0.8 - 0.25 * math.sin(math.pi * (u - a) / (b - a)))) for u in (a, a + (b - a) / 3, a + 2 * (b - a) / 3, b)]
            p.tube("Rope", sag, [0.05] * 4, 4)
    for sx in (-1, 1):
        x = sx * (A - 0.3)
        p.beam("Timber", (x, -2.05, zf(x) + 2.3), (x + sx * 0.9, -2.55, zf(x) + 2.4), 0.12)
        elantern(p, (x + sx * 0.9, -2.55, zf(x) + 1.25), 0.65, 0.3)
        y = -2.6
        while y < 2.55:
            s = min(r.uniform(1.4, 2.2), 2.6 - y)
            for zz, hh in ((-1.0, 0.85), (-0.17, 0.85)):
                p.box("Stone", (2.6 + r.uniform(-0.2, 0.2), s - 0.06, hh - 0.05), (sx * (A + 0.9), y + s / 2, zz + hh / 2 - 0.4 + 0.18), rz=r.uniform(-0.03, 0.03), bevel=0.12, jitter=0.04, rng=r)
            y += s
        p.tube("Moss", [(sx * (A + 1.9), -2.4, 0.36), (sx * (A + 1.9), 0.0, 0.42), (sx * (A + 1.9), 2.4, 0.36)], [0.5, 0.65, 0.45], 6)
    for k in range(6):
        x = r.uniform(-A + 2, A - 2)
        sy = r.choice((-2.15, 2.15))
        h = r.uniform(1.2, 2.4)
        en_strip(p, "Vine", (x, sy, zf(x) + 1.5 - h), (x, sy, zf(x) + 1.55), 0.9, 1.0, 0.0)
    xs = [-A - 2.2] + [-A + i * (2 * A) / 12 for i in range(13)] + [A + 2.2]
    for a, b in zip(xs, xs[1:]):
        za, zb = zf(a), zf(b)
        ang = math.atan2(zb - za, b - a)
        n = Vector((-math.sin(ang), 0, math.cos(ang)))
        mid = Vector(((a + b) / 2, 0, (za + zb) / 2))
        L = math.hypot(b - a, zb - za) + 0.06
        c = mid - n * 0.3
        p.solid((L, 4.0, 0.6), tuple(c), 0.0, -ang)
        for sy in (-2.05, 2.05):
            c = mid + n * 0.75 + Vector((0, sy, 0))
            p.solid((L, 0.3, 1.5), tuple(c), 0.0, -ang)
    for sx in (-1, 1):
        p.solid((2.8, 5.2, 1.6), (sx * (A + 0.9), 0, -0.45))
    return p


def en_stairs(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    rise, run, W = 0.55, 1.4, 8.0
    for i in range(6):
        top = (i + 1) * rise
        y0, y1 = i * run, (i + 1) * run
        cuts = [-W / 2, r.uniform(-1.4, 1.4), W / 2] if i % 2 else [-W / 2, r.uniform(-2.4, -1.4), r.uniform(1.0, 2.2), W / 2]
        for a, b in zip(cuts, cuts[1:]):
            p.box("Ashlar", (b - a - 0.04, run + 0.1, 0.36), ((a + b) / 2, (y0 + y1) / 2 - 0.05, top - 0.18), rz=r.uniform(-0.004, 0.004), bevel=0.06)
        p.box("StoneDark", (W - 0.1, run, top - 0.34), (0, (y0 + y1) / 2 + 0.02, (top - 0.34) / 2))
        p.solid((W, run, top), (0, (y0 + y1) / 2, top / 2))
        for sx in (-1, 1):
            wt = top + 0.75
            p.box("Stone", (0.9, run + 0.02, wt - 0.2), (sx * (W / 2 + 0.45), (y0 + y1) / 2, (wt - 0.2) / 2), bevel=0.1, jitter=0.03, rng=r)
            p.box("StoneDark", (1.05, run + 0.12, 0.22), (sx * (W / 2 + 0.45), (y0 + y1) / 2, wt - 0.1), bevel=0.06)
            p.solid((0.95, run, wt), (sx * (W / 2 + 0.45), (y0 + y1) / 2, wt / 2))
            if r.random() < 0.7:
                p.tube("Moss", [(sx * (W / 2 + 0.45), y0 + 0.1, wt + 0.02), (sx * (W / 2 + 0.45 + r.uniform(-0.1, 0.1)), (y0 + y1) / 2, wt + 0.08), (sx * (W / 2 + 0.45), y1 - 0.1, wt + 0.02)],
                       [0.35, 0.55, 0.3], 6)
            if r.random() < 0.55:
                base = Vector((sx * (W / 2 + 0.95), (y0 + y1) / 2, 0.0 if i < 2 else wt - 0.1))
                for j in range(3):
                    en_frond(p, r, base, (0 if sx > 0 else math.pi) + r.uniform(-1.0, 1.0), r.uniform(1.1, 1.6), 0.9 if i < 2 else 0.3, 0.4, 0.6, segs=3)
            if r.random() < 0.3 and i > 1:
                q = Vector((sx * (W / 2 + 0.92), (y0 + y1) / 2 + r.uniform(-0.4, 0.4), wt))
                en_strip(p, "Vine", q - Vector((0, 0, r.uniform(1.0, wt - 0.3))), q, 0.8, 0.9, 0.0)
        if r.random() < 0.6:
            sx = r.choice((-1, 1))
            p.tube("Moss", [(sx * (W / 2 - 0.05), y0 + 0.2, top + 0.0), (sx * (W / 2 - 0.25), (y0 + y1) / 2, top + 0.04), (sx * (W / 2 - 0.05), y1 - 0.25, top + 0.0)], [0.12, 0.3, 0.1], 5)
    return p


def en_barrel(name, seed):
    p = EPiece(name)
    zs = [0.0, 0.35, 0.9, 1.4, 1.9, 2.45, 2.8]
    rs = [0.92, 1.03, 1.14, 1.18, 1.14, 1.03, 0.92]
    en_tube(p, "Plank", [(0, 0, z) for z in zs], rs, 20, 0.025, 10)
    for z, r0, r1 in ((0.45, 1.11, 1.14), (2.35, 1.12, 1.09)):
        p.tube("Brass", [(0, 0, z), (0, 0, z + 0.16)], [r0, r1], 20)
    p.tube("Timber", [(0, 0, 1.36), (0, 0, 1.5)], [1.2, 1.2], 20)
    p.tube("Timber", [(0, 0, 2.72), (0, 0, 2.86)], [0.85, 0.85], 14)
    en_slab(p, "Brass", en_leaf_outline(0.75, 0.24), -1.25, 0.08, 0, (0, 0, 1.58))
    p.solid((2.25, 2.25, 2.85), (0, 0, 1.42))
    return p


def en_crate(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    p.box("Plank", (2.3, 2.3, 2.2), (0, 0, 1.1), bevel=0.06)
    for x in (-1.15, 1.15):
        for y in (-1.15, 1.15):
            p.box("Timber", (0.3, 0.3, 2.35), (x, y, 1.15), bevel=0.05)
    for z in (0.12, 2.2):
        for s in (-1.17, 1.17):
            p.box("Timber", (2.4, 0.22, 0.24), (0, s, z), bevel=0.03)
            p.box("Timber", (0.22, 2.4, 0.24), (s, 0, z), bevel=0.03)
    en_slab(p, "Timber", en_leaf_outline(1.4, 0.42), -1.2, 0.08, 0, (0, 0, 0.45))
    for sx in (-1, 1):
        p.tube("Rope", [(sx * 1.22, -0.35, 1.55), (sx * 1.35, 0, 1.45), (sx * 1.22, 0.35, 1.55)], [0.05, 0.05, 0.05], 4)
    p.box("Plank", (2.1, 2.1, 0.12), (0.1, 0.05, 2.36), rz=0.12, bevel=0.03)
    for k in range(3):
        en_card(p, "LeavesFine", (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 2.6), 0.9, (r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 1))
    p.solid((2.45, 2.45, 2.45), (0, 0, 1.22))
    return p


def en_cart(name, seed):
    p = EPiece(name)
    r = random.Random(seed)
    for sy in (-1.45, 1.45):
        ring = [Vector((math.cos(k / 14 * math.tau) * 1.05, sy, 1.1 + math.sin(k / 14 * math.tau) * 1.05)) for k in range(15)]
        en_tube(p, "Timber", ring, [0.13] * 15, 5)
        for k in range(6):
            a = k / 6 * math.pi
            p.beam("Timber", (math.cos(a) * 1.0, sy, 1.1 + math.sin(a) * 1.0), (-math.cos(a) * 1.0, sy, 1.1 - math.sin(a) * 1.0), 0.08)
        p.tube("Iron", [(0, sy - 0.2, 1.1), (0, sy + 0.2, 1.1)], [0.2, 0.2], 8)
    p.beam("Iron", (0, -1.6, 1.1), (0, 1.6, 1.1), 0.12)
    p.box("Plank", (3.4, 2.4, 0.2), (0.3, 0, 1.5), bevel=0.04)
    for sy in (-1.2, 1.2):
        p.box("Plank", (3.4, 0.14, 0.6), (0.3, sy, 1.88), bevel=0.03)
    for sx in (-1.4, 2.0):
        p.box("Plank", (0.14, 2.4, 0.6), (sx, 0, 1.88), bevel=0.03)
    for sy in (-0.95, 0.95):
        p.beam("Timber", (2.0, sy, 1.4), (-3.4, sy * 0.85, 1.1), 0.16, 0.2)
        p.tube("Timber", [(-3.4, sy * 0.85, 1.1), (-3.75, sy * 0.85, 1.1)], [0.1, 0.08], 6)
        p.beam("Timber", (1.6, sy, 1.42), (1.8, sy, 0.0), 0.14)
    for k in range(18):
        p.box("SlateRed", (0.34, 0.34, 0.32), (r.uniform(0.3, 1.8), r.uniform(-0.95, 0.95), 1.75 + r.uniform(0, 0.35)), rz=r.uniform(0, 3), rx=r.uniform(-0.4, 0.4), bevel=0.1)
    for k in range(3):
        q = Vector((r.uniform(-1.0, -0.2), r.uniform(-0.7, 0.7), 1.95))
        for j in range(3):
            a = j * 1.05
            en_card(p, "LeavesFine", q, 0.8, (math.cos(a), math.sin(a), 0.5))
    p.tube("Sail", [(-0.9, 0.55, 1.6), (-0.9, 0.55, 2.1), (-0.85, 0.6, 2.6), (-0.8, 0.6, 2.85)], [0.35, 0.55, 0.42, 0.18], 8)
    p.tube("Rope", [(-0.85, 0.6, 2.55), (-0.85, 0.6, 2.65)], [0.25, 0.25], 6)
    p.solid((3.6, 2.7, 2.3), (0.3, 0, 1.15))
    p.solid((2.6, 2.1, 1.3), (-2.4, 0, 0.65))
    return p


def nature_pieces():
    return [en_oak("ETreeA", 11), en_silverbark("ETreeB", 23), en_willow("ETreeC", 5), en_young("ETreeD", 8), en_fir("EFir", 3), en_giant("EGiant", 7),
            en_fern("EFern", 2), en_fern("EFernB", 9, True), en_shrooms("EGlowShroom", 4), en_glowflower("EGlowFlower", 6), en_bush("EBushE", 12),
            en_grass("EGrass", 14), en_lilies("ELilyPads", 3), en_mossrock("EMossRockA", 21, 8.5, 5.0), en_mossrock("EMossRockB", 34, 6.5, 3.6),
            en_mossrock("EMossRockC", 47, 20.0, 12.0, True), en_log("ELog", 5), en_stump("EStump", 8),
            en_lamp("ELamp", 1), en_stonelamp("ELampStone", 2), en_chimes("EChimes", 3), en_planter("EPlanter", 4), en_herbrack("EHerbRack", 5),
            en_bench("EBench", 6), en_well("EWell", 7), en_swordstone("ESwordStone", 8), en_waystone("EWaystone", 9),
            en_banner("EBannerM", 10, True), en_banner("EBannerS", 11, False), en_archtree("EArchTree", 12), en_fence("EFence", 13),
            en_gardenbed("EGardenBed", 14), en_footbridge("EFootBridge", 15), en_stairs("EStairs", 16), en_barrel("EBarrel", 17),
            en_crate("ECrate", 18), en_cart("ECart", 19)]
