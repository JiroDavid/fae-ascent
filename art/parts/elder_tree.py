import math, random
from mathutils import Vector, noise

# The Elder Tree: trunk, roots, spiral walkway, crown terrace, five walkable limbs and the canopy.
# All great-tree pieces share one origin (trunk centre on the ground) and are placed together.

GT_LOBES = [i / 7 * math.tau + 0.3 + (0.25 if i % 2 else -0.1) for i in range(7)]
GT_FOOT = -math.pi / 2 + 0.18
GT_LANDINGS = (40.0, 80.0, 120.0)
GT_TOP = 160.0
GT_WALK_W = 4.6
GT_SLOPE = 0.27
GT_LIMBS = [GT_FOOT + 0.9 + k * math.tau / 5 + (0.18 if k % 2 else -0.12) for k in range(5)]
GT_LIMB_TIP = 86.0
GT_LIMB_Z = 181.0


def gt_sm(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def gt_R(z):
    z = max(z, 0.0)
    r = 19 + 20 * math.exp(-z / 30) - 0.035 * z
    return r * (1 - 0.8 * gt_sm(178, 305, z))


def gt_lobe(a, z):
    s = 0.0
    for la in GT_LOBES:
        s = max(s, max(0.0, math.cos(a - la)) ** 6)
    return 1 + 0.58 * s * math.exp(-max(z, 0) / 13)


def gt_surface(a, z):
    """trunk radius at angle a, height z, with lobes and bark ridges"""
    tw = a + z * 0.011
    flute = 0.085 * math.sin(7 * tw) * (0.6 + 0.4 * math.sin(z * 0.05 + a))
    ridge = flute + 0.03 * math.sin(23 * tw + z * 0.11) + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * 0.035)))
    burl = 0.0
    for bz, ba, bs in ((58, 1.1, 0.16), (104, 3.6, 0.13), (139, 5.2, 0.12), (24, 4.4, 0.1)):
        da = math.atan2(math.sin(a - ba), math.cos(a - ba))
        burl += bs * math.exp(-(da / 0.32) ** 2 - ((z - bz) / 9) ** 2)
    return gt_R(z) * gt_lobe(a, z) * (1 + ridge + burl)


def gt_env(z):
    return gt_R(z) * (1 + 0.58 * math.exp(-max(z, 0) / 13)) * 1.1


def gt_pt(a, rad, z):
    return Vector((math.cos(a) * rad, math.sin(a) * rad, z))


def gt_path():
    """samples along the spiral walkway: (angle, z, inner radius, outer radius, landing index or -1)"""
    out = []
    a, z = GT_FOOT, 0.0
    landing = 0
    flat_left = 0.0
    while z < GT_TOP - 1e-6:
        inner = max(gt_env(z) - 0.4, 0)
        mid = inner + GT_WALK_W / 2
        ds = 1.05
        lid = -1
        if flat_left > 0:
            flat_left -= ds / mid
            lid = landing - 1
            dz = 0.0
        else:
            dz = GT_SLOPE * ds
            if landing < len(GT_LANDINGS) and z + dz >= GT_LANDINGS[landing]:
                dz = GT_LANDINGS[landing] - z
                flat_left = 1.05
                landing += 1
            elif z + dz > GT_TOP:
                dz = GT_TOP - z
        out.append((a, z, inner, inner + GT_WALK_W, lid))
        a += ds / mid
        z += dz
    out.append((a, z, max(gt_env(z) - 0.4, 0), max(gt_env(z) - 0.4, 0) + GT_WALK_W, -1))
    return out


def gt_lane_mid(a):
    """height half way between two passes of the walkway at angle a"""
    lanes = []
    for s in gt_path():
        d = (s[0] - a) % math.tau
        if d < 0.03 or d > math.tau - 0.03:
            lanes.append(s[1])
    lanes = sorted(set(round(l, 1) for l in lanes))
    for lo, hi in zip(lanes, lanes[1:]):
        if hi - lo > 24 and lo > 20:
            return (lo + hi) / 2 - 6
    return 60.0


def gt_trunk(name):
    p = EPiece(name)
    sides, verts, faces = 56, [], []
    zs = [-6.0] + [z * 3.0 for z in range(0, 104)]
    for z in zs:
        for k in range(sides):
            a = k / sides * math.tau
            verts.append(gt_pt(a, gt_surface(a, z), z))
    for i in range(len(zs) - 1):
        for k in range(sides):
            n = (k + 1) % sides
            faces.append([i * sides + k, i * sides + n, (i + 1) * sides + n, (i + 1) * sides + k])
    faces.append([(len(zs) - 1) * sides + k for k in range(sides)])
    p.add("Bark", verts, faces)
    r = random.Random(41)
    for la in GT_LOBES:
        for k in range(5):
            z = r.uniform(2, 22)
            a = la + r.uniform(-0.18, 0.18)
            q = gt_pt(a, gt_surface(a, z) + 0.2, z)
            p.box("Moss", (r.uniform(3, 6), r.uniform(2, 4), 0.6), q, rz=a + math.pi / 2, rx=r.uniform(-0.3, 0.3))
    for k in range(70):
        z = r.uniform(6, 170)
        a = r.uniform(0, math.tau)
        q = gt_pt(a, gt_surface(a, z) + 0.6, z)
        p.card(r.choice(["Fern", "LeavesFine", "Fern"]), q, r.uniform(2.5, 4.5), r.uniform(2.5, 4.5), a + math.pi / 2 + r.uniform(-0.5, 0.5), r.uniform(-1.0, -0.2))
    for k in range(46):
        z = r.uniform(30, 175)
        a = r.uniform(0, math.tau)
        q = gt_pt(a, gt_surface(a, z) + 0.5, z - 4)
        p.card("Vine", q, r.uniform(2.5, 4), r.uniform(8, 14), a + math.pi / 2, 0.05)
    # two rune veins spiralling up the bark, the tree's old magic
    for v in range(2):
        a0 = v * math.pi + 0.4
        z = 8.0
        while z < 176:
            a = a0 + z * 0.021
            q = gt_pt(a, gt_surface(a, z) + 0.15, z)
            if (int(z / 2.2) + v) % 5:
                p.box("Rune", (0.45, 0.5, 2.0), q, rz=a + math.pi / 2, ry=0.35)
            z += 2.2
    # heart door at the foot, sealed with light
    a = GT_FOOT + math.pi * 0.9
    rad = gt_surface(a, 4) - 1.0
    c = gt_pt(a, rad, 0)
    t = Vector((-math.sin(a), math.cos(a), 0))
    n = Vector((math.cos(a), math.sin(a), 0))
    for s in (-1, 1):
        for k in range(10):
            f = k / 9
            x = s * 4.2 * math.cos(f * math.pi / 2) ** 0.7
            zz = 11.5 * math.sin(f * math.pi / 2)
            p.box("BarkDark", (1.4, 1.6, 1.5), c + t * x + n * 0.8 + Vector((0, 0, zz)), rz=a + math.pi / 2)
    p.box("Rune", (7.2, 0.3, 10.5), c + n * 0.2 + Vector((0, 0, 5.2)), rz=a + math.pi / 2)
    p.mark("HeartDoor", c.x + n.x * 4, c.y + n.y * 4, 0, a + math.pi / 2)
    # the Elder Blade, driven into the trunk between two turns of the walkway
    a = GT_FOOT - 0.55
    z = gt_lane_mid(a)
    base = gt_pt(a, gt_surface(a, z) - 8, z + 7)
    out = Vector((math.cos(a), math.sin(a), -0.3)).normalized()
    side = Vector((-math.sin(a), math.cos(a), 0))
    tip = base
    hilt = base + out * 44
    p.beam("Steel", tip, hilt, 6.0, 1.1)
    p.beam("Steel", tip + out * 2, hilt - out * 1, 1.4, 1.7)
    p.beam("Rune", tip + out * 10, hilt - out * 2.5, 0.9, 1.9)
    p.beam("Gold", hilt - side * 11, hilt + side * 11, 2.4, 2.2)
    for s in (-1, 1):
        p.beam("Gold", hilt + side * s * 10, hilt + side * s * 12.5 + out * 2.5, 1.8, 1.8)
        p.box("Rune", (1.5, 1.5, 1.5), hilt + side * s * 12.6 + out * 2.6, rz=a + 0.78)
    p.box("Rune", (2.2, 2.2, 2.2), hilt + out * 0.4 + Vector((0, 0, 1.3)), rz=a + 0.78)
    grip = hilt + out * 13
    p.beam("Timber", hilt + out * 1.0, grip, 2.0, 2.0)
    for k in range(6):
        q = hilt + out * (2.0 + k * 1.8)
        p.beam("ClothRed", q, q + out * 0.9, 2.3, 2.3)
    p.box("Gold", (3.6, 3.6, 3.6), grip + out * 1.8, rz=a)
    p.box("Rune", (1.6, 1.6, 1.6), grip + out * 3.9, rz=a + 0.78)
    p.spirit(tuple(hilt + out * 2))
    p.spirit(tuple(tip + out * 22))
    # collision: rings of thick boards hugging the trunk up to the crown terrace
    z = 0.0
    while z < GT_TOP + 12:
        h = 10.0
        n_ = 16
        rad = gt_R(z + h / 2) * (1.0 if z > 30 else 1.05) * 0.93
        for k in range(n_):
            a = (k + 0.5) / n_ * math.tau
            w = math.tau * rad / n_ + 1.2
            q = gt_pt(a, rad, z + h / 2)
            p.solid((5.0, w, h + 0.4), tuple(q), rz=a)
        z += h
    for la in GT_LOBES:
        for k in range(4):
            zz = 2 + k * 5
            rad = gt_surface(la, zz) - 3
            p.solid((6.0, 7.0, 5.4), tuple(gt_pt(la, rad, zz)), rz=la)
    return p


def gt_ext(i, path):
    """how far a landing deck juts out beyond the walkway at sample i"""
    s = path[i]
    if s[4] < 0:
        return 0.0
    idx = [k for k, q in enumerate(path) if q[4] == s[4]]
    t = (i - idx[0]) / max(len(idx) - 1, 1)
    return 15.0 * math.sin(t * math.pi) ** 0.6


def gt_rail_post(p, q, z, h=3.0):
    p.box("BarkDark", (0.5, 0.5, h), q + Vector((0, 0, h / 2 - 0.1)))
    p.box("BarkDark", (0.75, 0.75, 0.3), q + Vector((0, 0, h - 0.05)))


def gt_walk(name):
    p = EPiece(name)
    r = random.Random(77)
    path = gt_path()
    pts_out = []
    for i, s in enumerate(path[:-1]):
        a, z, inner, outer, lid = s
        ext = gt_ext(i, path)
        trunk_in = gt_surface(a, z) - 0.5
        lo = max(min(inner, trunk_in), inner - 7)
        hi = outer + ext
        c = gt_pt(a, (lo + hi) / 2, z - 0.15)
        p.box("Plank", (hi - lo, 0.98 + r.uniform(-0.04, 0.04), 0.3), c + Vector((0, 0, r.uniform(-0.03, 0.03))), rz=a)
        pts_out.append((a, z, hi, lo))
    for i in range(0, len(pts_out) - 1, 3):
        a0, z0, o0, i0 = pts_out[i]
        a1, z1, o1, i1 = pts_out[min(i + 3, len(pts_out) - 1)]
        for f in (0.12, 0.85):
            r0, r1 = i0 + (o0 - i0) * f, i1 + (o1 - i1) * f
            p.beam("Timber", gt_pt(a0, r0, z0 - 0.62), gt_pt(a1, r1, z1 - 0.62), 0.5, 0.42)
        if i % 6 == 0:
            q = gt_pt(a0, o0 - 0.6, z0 - 0.8)
            p.beam("BarkDark", q, gt_pt(a0, gt_surface(a0, max(z0 - 7, 0)) - 1.0, z0 - 7.5), 0.55)
            p.beam("BarkDark", gt_pt(a0, o0 - 0.4, z0 - 0.75), gt_pt(a0, i0, z0 - 0.75), 0.5, 0.45)
    bridges = []
    landing_seen = {}
    for i in range(0, len(pts_out), 2):
        lid = path[i][4]
        if lid >= 0:
            landing_seen.setdefault(lid, []).append(i)
    gaps = set()
    for lid, idx in landing_seen.items():
        for f in ((0.22, 0.78) if lid == 0 else ()):
            k = idx[int(f * (len(idx) - 1))]
            a, z, o, _ = pts_out[k]
            bridges.append((a, z, o))
            for j in range(k - 2, k + 3):
                gaps.add(j)
        k = idx[len(idx) // 2]
        a, z, o, _ = pts_out[k]
        p.mark("Pod", *gt_pt(a, o - 7.4, z), a - math.pi / 2)
    prev = None
    for i in range(0, len(pts_out), 2):
        a, z, o, _ = pts_out[i]
        q = gt_pt(a, o - 0.35, z)
        if i in gaps:
            prev = None
            continue
        gt_rail_post(p, q, z)
        if prev is not None:
            p.beam("Timber", prev + Vector((0, 0, 2.85)), q + Vector((0, 0, 2.85)), 0.36)
            p.beam("Rope", prev + Vector((0, 0, 1.6)), q + Vector((0, 0, 1.6)), 0.14)
            p.beam("Rope", prev + Vector((0, 0, 0.7)), q + Vector((0, 0, 0.7)), 0.12)
        if i % 14 == 0:
            arm = gt_pt(a, o + 1.0, z)
            p.box("Timber", (0.3, 0.3, 1.6), q + Vector((0, 0, 3.6)))
            p.beam("Timber", q + Vector((0, 0, 4.3)), arm + Vector((0, 0, 4.0)), 0.25)
            elantern(p, arm + Vector((0, 0, 2.6)), 0.8, chain=0.8)
        if i % 6 == 2 and r.random() < 0.7:
            p.card("Vine", gt_pt(a, o + 0.2, z - 2.2), r.uniform(1.8, 2.8), r.uniform(4, 7), a + math.pi / 2, 0.08)
        if i % 10 == 4 and r.random() < 0.6:
            p.card(r.choice(["FlowerWhite", "LeavesFine", "Wisteria"]), gt_pt(a, o - 0.5, z + 0.6), 1.4, 1.4, a, -0.6)
        prev = q
    for i in range(0, len(pts_out) - 1, 4):
        j = min(i + 4, len(pts_out) - 1)
        a0, z0, o0, i0 = pts_out[i]
        a1, z1, o1, i1 = pts_out[j]
        ra, rb = (i0 + o0) / 2, (i1 + o1) / 2
        A, B = gt_pt(a0, ra, z0), gt_pt(a1, rb, z1)
        d = B - A
        flat = math.hypot(d.x, d.y)
        pitch = math.atan2(d.z, flat)
        head = math.atan2(d.y, d.x)
        width = max(o0 - i0, o1 - i1) + 0.6
        mid = (A + B) / 2 - Vector((0, 0, 0.45))
        p.solid((flat / math.cos(pitch) + 0.9, width, 0.9), tuple(mid), rz=head, ry=-pitch)
        if not any(k in gaps for k in range(i, j + 1)):
            A2, B2 = gt_pt(a0, o0 - 0.3, z0), gt_pt(a1, o1 - 0.3, z1)
            d2 = B2 - A2
            f2 = math.hypot(d2.x, d2.y)
            p.solid((f2 / math.cos(pitch) + 0.5, 0.5, 3.2), tuple((A2 + B2) / 2 + Vector((0, 0, 1.5))), rz=math.atan2(d2.y, d2.x), ry=-pitch)
    for a, z, o in bridges:
        q = gt_pt(a, o, z)
        p.mark("Bridge", q.x, q.y, z, a)
    # the crown terrace: a full ring deck where the walkway ends and the limbs begin
    z = GT_TOP
    inner = gt_R(z) * 0.98
    outer = gt_env(z) + 17
    PROFILES["EGreatWalk"] = [(0, gt_env(0)), (GT_TOP, outer)]
    n = int(math.tau * outer / 1.6)
    for k in range(n):
        a = k / n * math.tau
        rin = gt_surface(a, z) - 0.4
        c = gt_pt(a, (rin + outer) / 2, z - 0.15)
        p.box("Plank", (outer - rin, math.tau * (rin + outer) / 2 / n * 0.96, 0.3), c, rz=a)
    for rr in (inner + 4, (inner + outer) / 2 + 2, outer - 0.8):
        m = int(math.tau * rr / 3)
        for k in range(m):
            a0, a1 = k / m * math.tau, (k + 1) / m * math.tau
            p.beam("Timber", gt_pt(a0, rr, z - 0.65), gt_pt(a1, rr, z - 0.65), 0.6, 0.5)
    for k in range(18):
        a = k / 18 * math.tau + 0.1
        p.beam("Timber", gt_pt(a, outer - 1, z - 0.8), gt_pt(a, gt_R(z - 14) * 0.98, z - 14), 0.7)
    m = int(math.tau * outer / 2.4)
    prev = None
    for k in range(m + 1):
        a = k / m * math.tau
        if any(abs(math.atan2(math.sin(a - la), math.cos(a - la))) * outer < 3.2 for la in GT_LIMBS):
            prev = None
            continue
        q = gt_pt(a, outer - 0.4, z)
        gt_rail_post(p, q, z, 3.2)
        if prev is not None:
            p.beam("Timber", prev + Vector((0, 0, 3.05)), q + Vector((0, 0, 3.05)), 0.4)
            p.beam("Rope", prev + Vector((0, 0, 1.7)), q + Vector((0, 0, 1.7)), 0.14)
            p.solid(((q - prev).length + 0.4, 0.5, 3.4), tuple((q + prev) / 2 + Vector((0, 0, 1.6))), rz=math.atan2(q.y - prev.y, q.x - prev.x))
        if k % 9 == 4:
            elantern(p, q + Vector((0, 0, 4.4)), 0.9)
            p.box("Timber", (0.3, 0.3, 1.2), q + Vector((0, 0, 3.6)))
        prev = q
    sec = 28
    for k in range(sec):
        a = (k + 0.5) / sec * math.tau
        rin = gt_R(z) * 0.95
        p.solid((outer - rin + 0.6, math.tau * outer / sec + 0.8, 0.9), tuple(gt_pt(a, (rin + outer) / 2, z - 0.45)), rz=a)
    for k in range(4):
        a = (GT_LIMBS[k] + GT_LIMBS[k + 1]) / 2
        p.mark("Pod" if k != 2 else "Shrine", *gt_pt(a, outer - 7, z), a - math.pi / 2)
    p.mark("Top", *gt_pt(GT_FOOT, outer - 3, z), 0)
    p.mark("Foot", *gt_pt(GT_FOOT, gt_env(0) + GT_WALK_W + 4, 0), GT_FOOT)
    return p


def gt_limb_line(la, d):
    """deck height along a limb at distance d from the trunk centre"""
    d0 = gt_env(GT_TOP) + 17
    return GT_TOP + max(0.0, d - d0) / (GT_LIMB_TIP - d0) * (GT_LIMB_Z - GT_TOP)


def gt_limbs(name):
    p = EPiece(name)
    r = random.Random(91)
    d0 = gt_env(GT_TOP) + 17
    for li, la in enumerate(GT_LIMBS):
        tip = GT_LIMB_TIP + r.uniform(-6, 8)
        dirv = gt_pt(la, 1, 0)
        side = Vector((-dirv.y, dirv.x, 0))
        bend = r.uniform(-0.12, 0.12)
        pts, rads = [], []
        for k in range(12):
            t = k / 11
            d = 6 + (tip + 4 - 6) * t
            rad = 8.5 * (1 - t) + 2.2 * t
            zz = gt_limb_line(la, d) - rad - 0.35
            if d < d0:
                zz = GT_TOP - rad - 0.35 - (d0 - d) * 0.35
            pts.append(dirv * d + side * math.sin(t * math.pi) * bend * d + Vector((0, 0, zz)))
            rads.append(rad)
        p.tube("Bark", pts, rads, 14)
        for k, t in enumerate((0.4, 0.75, 1.0)):
            b = pts[int(t * 11)]
            ang = la + r.uniform(-0.5, 0.5)
            up = b + gt_pt(ang, r.uniform(10, 20), 0) + Vector((0, 0, r.uniform(36, 46)))
            mid = b.lerp(up, 0.45) + gt_pt(ang, 5, 0) + Vector((0, 0, 3))
            p.tube("Bark", [b + Vector((0, 0, 1)), mid, up], [rads[int(t * 11)] * 0.6, rads[int(t * 11)] * 0.38 + 0.6, 1.3], 10)
            for j in range(2):
                aa = ang + r.uniform(-1.4, 1.4)
                twig = up + gt_pt(aa, r.uniform(8, 14), 0) + Vector((0, 0, r.uniform(2, 8)))
                p.tube("Bark", [up - Vector((0, 0, 3)), twig], [1.1, 0.4], 7)

        def deck_at(d):
            t = (d - 6) / (tip + 4 - 6)
            return dirv * d + side * math.sin(min(max(t, 0), 1) * math.pi) * bend * d
        d = d0 - 1.0
        rails = {-1: [], 1: []}
        while d < tip:
            c = deck_at(d)
            zz = gt_limb_line(la, d)
            nxt = deck_at(d + 1) - c
            heading = math.atan2(nxt.y, nxt.x)
            p.box("Plank", (0.95, 4.2, 0.3), Vector((c.x, c.y, zz - 0.15)), rz=heading)
            for s in (-1, 1):
                rails[s].append(Vector((c.x, c.y, zz)) + gt_pt(heading + math.pi / 2, 2.0 * s, 0))
            d += 1.05
        for s in (-1, 1):
            rl = rails[s]
            for k in range(0, len(rl) - 3, 3):
                gt_rail_post(p, rl[k], rl[k].z, 2.8)
                q = rl[min(k + 3, len(rl) - 1)]
                p.beam("Rope", rl[k] + Vector((0, 0, 2.6)), q + Vector((0, 0, 2.6)), 0.16)
                p.beam("Rope", rl[k] + Vector((0, 0, 1.4)), q + Vector((0, 0, 1.4)), 0.12)
            for k in range(0, len(rl) - 1, 5):
                q = rl[min(k + 5, len(rl) - 1)]
                dd = q - rl[k]
                fl = math.hypot(dd.x, dd.y)
                p.solid((fl + 0.4, 0.4, 3.0), tuple((rl[k] + q) / 2 + Vector((0, 0, 1.4))), rz=math.atan2(dd.y, dd.x), ry=-math.atan2(dd.z, fl))
        dd = d0 - 1.0
        while dd < tip:
            e = min(dd + 6, tip)
            A, B = deck_at(dd), deck_at(e)
            za, zb = gt_limb_line(la, dd), gt_limb_line(la, e)
            fl = (B - A).length
            pitch = math.atan2(zb - za, fl)
            mid = (A + B) / 2
            p.solid((fl / math.cos(pitch) + 0.8, 4.6, 0.8), (mid.x, mid.y, (za + zb) / 2 - 0.4), rz=math.atan2(B.y - A.y, B.x - A.x), ry=-pitch)
            dd = e
        c = deck_at(tip) + dirv * 7.5
        zz = gt_limb_line(la, tip)
        rad = 9.0
        for k in range(int(rad * 2 / 1.0)):
            y = -rad + (k + 0.5) * 1.0
            half = math.sqrt(max(rad * rad - y * y, 0.5))
            q = c + side * y
            p.box("Plank", (half * 2, 0.95, 0.3), Vector((q.x, q.y, zz - 0.15)), rz=la)
        for k in range(10):
            a = k / 10 * math.tau
            p.beam("Timber", Vector((c.x, c.y, zz - 0.7)) + gt_pt(a, rad - 0.6, 0), Vector((c.x, c.y, zz - 0.7)) + gt_pt(a + math.tau / 10, rad - 0.6, 0), 0.5)
            p.beam("Timber", Vector((c.x, c.y, zz - 0.8)) + gt_pt(a, rad - 1, 0), Vector(pts[-1]) - dirv * 3 + Vector((0, 0, -2)), 0.45)
        prev = None
        for k in range(25):
            a = la + math.pi + 0.45 + k / 24 * (math.tau - 0.9)
            q = Vector((c.x, c.y, zz)) + gt_pt(a, rad - 0.3, 0)
            gt_rail_post(p, q, zz, 2.8)
            if prev is not None:
                p.beam("Timber", prev + Vector((0, 0, 2.65)), q + Vector((0, 0, 2.65)), 0.34)
                p.beam("Rope", prev + Vector((0, 0, 1.4)), q + Vector((0, 0, 1.4)), 0.12)
                p.solid(((q - prev).length + 0.3, 0.4, 3.0), tuple((q + prev) / 2 + Vector((0, 0, 1.4))), rz=math.atan2(q.y - prev.y, q.x - prev.x))
            prev = q
        for k in range(4):
            a = k / 4 * math.tau + la
            p.solid((rad * 1.42, rad * 0.78, 0.8), (c.x + math.cos(a) * rad * 0.35, c.y + math.sin(a) * rad * 0.35, zz - 0.4), rz=a)
        p.mark("Pod", c.x + dirv.x * 1.5, c.y + dirv.y * 1.5, zz, la - math.pi / 2)
        elantern(p, Vector((c.x, c.y, zz)) + gt_pt(la + 1.2, rad - 0.3, 0) + Vector((0, 0, 4.0)), 0.9)
        p.box("Timber", (0.3, 0.3, 1.4), Vector((c.x, c.y, zz)) + gt_pt(la + 1.2, rad - 0.3, 0) + Vector((0, 0, 3.4)))
        for k in range(5):
            t = 0.25 + k * 0.16
            b = pts[int(t * 11)] + side * r.uniform(-2, 2)
            drop = r.uniform(8, 22)
            for j in range(int(drop / 5)):
                p.card("Vine", b - Vector((0, 0, 2.5 + j * 5)), 1.8, 5.4, la + r.uniform(-0.6, 0.6), 0.0)
            elantern(p, b - Vector((0, 0, drop + 1.0)), 0.75, chain=1.4, glow="Spirit" if k % 2 else "Glow")
    return p


def gt_canopy(name):
    p = EPiece(name)
    r = random.Random(53)
    clusters = []
    for k, la in enumerate(GT_LIMBS):
        c = gt_pt(la, GT_LIMB_TIP + 10, 0) + Vector((0, 0, 228 + r.uniform(-6, 10)))
        clusters.append((c, r.uniform(34, 42), 0.55))
        c2 = gt_pt(la + math.tau / 10, 58, 0) + Vector((0, 0, 252 + r.uniform(-8, 8)))
        clusters.append((c2, r.uniform(36, 44), 0.6))
        c3 = gt_pt(la + r.uniform(-0.3, 0.3), r.uniform(30, 48), 0) + Vector((0, 0, 212 + r.uniform(-4, 6)))
        clusters.append((c3, r.uniform(20, 26), 0.5))
    clusters.append((Vector((0, 0, 282)), 46, 0.62))
    clusters.append((Vector((14, -10, 300)), 30, 0.7))
    for c, rad, flat in clusters:
        cards = int(rad * rad * 0.62)
        for i in range(cards):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            depth = r.random() ** 0.45
            q = c + Vector((d.x * rad, d.y * rad, d.z * rad * flat)) * depth
            top = d.z > 0.25
            if depth < 0.6 or d.z < -0.45:
                mat = "LeavesDeep"
            elif top and r.random() < 0.55:
                mat = "LeavesGold"
            else:
                mat = "Leaves"
            s = r.uniform(5.5, 9.5) * (1.25 if depth < 0.6 else 1.0)
            p.card(mat, q, s, s, r.uniform(0, math.tau), r.uniform(-1.3, 0.4))
        for i in range(int(rad * 1.2)):
            a = r.uniform(0, math.tau)
            dd = rad * r.uniform(0.2, 0.95)
            q = c + Vector((math.cos(a) * dd, math.sin(a) * dd, -rad * flat * r.uniform(0.55, 0.85)))
            mat = "Wisteria" if r.random() < 0.35 else "Vine"
            ln = r.uniform(6, 16)
            p.card(mat, q - Vector((0, 0, ln / 2)), r.uniform(2.5, 4), ln, a, 0.0)
        for i in range(int(rad * 0.5)):
            a = r.uniform(0, math.tau)
            dd = rad * r.uniform(0.3, 0.9)
            q = c + Vector((math.cos(a) * dd, math.sin(a) * dd, -rad * flat * r.uniform(0.3, 0.7)))
            p.box("Spirit", (0.9, 0.9, 0.9), q, rz=r.uniform(0, 3), rx=0.6)
        p.spirit(tuple(c - Vector((0, 0, rad * flat * 0.6))))
    return p


def gt_root_line(start, direction, length, radius, seed, drop, segs, taper):
    r = random.Random(seed)
    d = Vector((direction[0], direction[1], 0)).normalized()
    side = Vector((-d.y, d.x, 0))
    pts, radii = [], []
    for i in range(segs + 1):
        t = i / segs
        wob = side * math.sin(t * 3.1 + seed) * length * 0.06
        z = start[2] * (1 - t) ** 1.6 - drop * t * t
        pts.append(Vector((start[0], start[1], 0)) + d * length * t + wob + Vector((0, 0, z)))
        radii.append(radius * (1 - t * taper) * r.uniform(0.92, 1.08))
    return pts, radii


def gt_walk_turn():
    path = gt_path()
    out = []
    for i, q in enumerate(path):
        if q[0] - GT_FOOT > math.tau:
            break
        out.append((q[0] - GT_FOOT, q[1], q[2] - 7.5, q[3] + gt_ext(i, path) + 1.0))
    return out


def gt_root_clear(turn, pts, rads):
    """the walkway's first turn and the approach to its foot must stay free of roots"""
    for q, rad in zip(pts, rads):
        rr = math.hypot(q.x, q.y)
        a = math.atan2(q.y, q.x)
        d = (a - GT_FOOT) % math.tau
        if (d < 0.4 or d > math.tau - 0.3) and rr > turn[0][2] - rad and q.z + rad > 0.6:
            return False
        best = min(turn, key=lambda w: abs(w[0] - d))
        _, wz, lo, hi = best
        if lo - rad < rr < hi + rad and q.z + rad > wz - 1.4 and q.z - rad < wz + 4.5:
            return False
    return True


def gt_roots(name):
    p = EPiece(name)
    r = random.Random(17)
    turn = gt_walk_turn()
    for i, la in enumerate(GT_LOBES):
        if abs(math.atan2(math.sin(la - GT_FOOT), math.cos(la - GT_FOOT))) < 0.25:
            continue
        start = gt_pt(la, gt_R(10) * 1.25, 0)
        length = r.uniform(62, 92)
        k = None
        for f in (1.0, 0.85, 0.7, 0.58, 0.48, 0.4):
            line = gt_root_line((start.x, start.y, 15 * f), (math.cos(la), math.sin(la)), length, 10.5 * f, 100 + i, 12.0 * f, 10, 0.5)
            if gt_root_clear(turn, *line):
                k = f
                break
        if k is None:
            continue
        pts, rads = root(p, (start.x, start.y, 15 * k), (math.cos(la), math.sin(la)), length, 10.5 * k, 100 + i, drop=12.0 * k, sides=14, segs=10, taper=0.5)
        for k in range(0, len(pts), 2):
            p.mark("Root", pts[k].x, pts[k].y, rads[k], 0)
        for k in range(0, len(pts) - 1, 2):
            a, b = pts[k], pts[min(k + 2, len(pts) - 1)]
            d = b - a
            fl = math.hypot(d.x, d.y)
            rad = (rads[k] + rads[min(k + 2, len(rads) - 1)]) / 2
            mid = (a + b) / 2
            p.solid((fl + rad * 0.6, rad * 1.7, rad * 1.7), tuple(mid), rz=math.atan2(d.y, d.x), ry=-math.atan2(d.z, fl))
        for k in range(r.randint(2, 4)):
            t = r.uniform(0.2, 0.8)
            q = pts[int(t * 10)]
            p.box("Moss", (r.uniform(3, 7), r.uniform(2.5, 4), 0.5), q + Vector((0, 0, rads[int(t * 10)] * 0.95)), rz=la + math.pi / 2)
            p.card(r.choice(["Fern", "LeavesFine"]), q + Vector((0, 0, rads[int(t * 10)] + 1.0)), 3.2, 3.2, r.uniform(0, 6), -0.4)
        b = pts[3]
        side = la + r.choice((-1, 1)) * r.uniform(0.5, 0.9)
        sl = r.uniform(18, 30)
        if gt_root_clear(turn, *gt_root_line((b.x, b.y, b.z * 0.8), (math.cos(side), math.sin(side)), sl, 3.6, 200 + i, 5.0, 6, 0.5)):
            root(p, (b.x, b.y, b.z * 0.8), (math.cos(side), math.sin(side)), sl, 3.6, 200 + i, drop=5.0, sides=9, segs=6, taper=0.5)
    made = 0
    for k in range(40):
        if made >= 10:
            break
        a = r.uniform(0, math.tau)
        start = gt_pt(a, gt_surface(a, 4), 0)
        da, ln = a + r.uniform(-0.3, 0.3), r.uniform(16, 26)
        if not gt_root_clear(turn, *gt_root_line((start.x, start.y, 4), (math.cos(da), math.sin(da)), ln, 2.8, 300 + k, 4.0, 6, 0.5)):
            continue
        root(p, (start.x, start.y, 4), (math.cos(da), math.sin(da)), ln, 2.8, 300 + k, drop=4.0, sides=8, segs=6, taper=0.5)
        made += 1
    return p


def gt_rope_bridge(name):
    """one 8-long segment of a rope bridge, deck along X; chained and tilted by the layout code"""
    p = EPiece(name)
    r = random.Random(5)
    x = -4.0
    while x < 3.95:
        w = min(r.uniform(0.75, 0.95), 4.0 - x)
        p.box("Plank", (w - 0.08, 3.6 + r.uniform(-0.25, 0.25), 0.26), (x + w / 2, r.uniform(-0.1, 0.1), -0.13), rz=r.uniform(-0.03, 0.03), bevel=0.04)
        x += w
    for y in (-1.5, 1.5):
        p.beam("Rope", (-4, y, -0.32), (4, y, -0.32), 0.2)
    for y in (-2.0, 2.0):
        p.beam("Rope", (-4, y, 2.6), (4, y, 2.6), 0.2)
        p.beam("Rope", (-4, y, 1.3), (4, y, 1.3), 0.12)
        for xx in (-2.0, 2.0):
            p.beam("Rope", (xx, y, -0.2), (xx, y, 2.6), 0.08)
        p.box("Timber", (0.35, 0.35, 3.0), (-4, y, 1.3), bevel=0.05)
    p.card("Vine", (1.0, -2.05, 0.4), 1.6, 2.6, 0.0, 0.0)
    p.solid((8.1, 3.8, 0.5), (0, 0, -0.25))
    for y in (-2.05, 2.05):
        p.solid((8.1, 0.3, 2.8), (0, y, 1.3))
    return p


def gt_post(name):
    """bridge anchor post pair with a lantern, for both ends of a rope bridge"""
    p = EPiece(name)
    for y in (-2.2, 2.2):
        p.tube("Bark", [(0, y, -1.0), (0, y, 3.4), (0.4, y * 1.05, 4.6)], [0.55, 0.45, 0.3], 9)
        p.box("Timber", (0.9, 0.9, 0.3), (0, y, 3.5), bevel=0.06)
        p.solid((1.0, 1.0, 4.6), (0, y, 1.3))
    p.beam("Timber", (0, -2.4, 4.0), (0, 2.4, 4.0), 0.35)
    p.box("Gold", (0.3, 1.2, 0.6), (0, 0, 4.3))
    p.box("Rune", (0.2, 0.5, 0.5), (-0.1, 0, 4.3), ry=0.78)
    elantern(p, (0.3, -2.2, 3.0), 0.6, chain=0.4)
    return p


def gt_prof(name, z, default):
    prof = PROFILES.get(name)
    if not prof:
        return default
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return prof[-1][1] if z > prof[-1][0] else prof[0][1]


GD_RAD = 14.0
GD_Z = 40.0
GD_GAP = 0.2


GD_HATCH = (-math.pi / 2 - 0.14 - 1.5, -math.pi / 2 - 0.14)
GD_STAIR_W = 3.4


def gd_open(a):
    """deck railing gaps for the bridges at +X and -X"""
    for c in (0.0, math.pi):
        if abs(math.atan2(math.sin(a - c), math.cos(a - c))) < GD_GAP:
            return True
    return False


def gd_rail(p, a0, a1, rad, posts):
    prev = None
    for k in range(posts + 1):
        a = a0 + (a1 - a0) * k / posts
        q = gt_pt(a, rad - 0.3, 0)
        gt_rail_post(p, q, 0, 2.8)
        if prev is not None:
            p.beam("Timber", prev + Vector((0, 0, 2.65)), q + Vector((0, 0, 2.65)), 0.34)
            p.beam("Rope", prev + Vector((0, 0, 1.4)), q + Vector((0, 0, 1.4)), 0.12)
            p.solid(((q - prev).length + 0.3, 0.4, 3.0), tuple((q + prev) / 2 + Vector((0, 0, 1.4))), rz=math.atan2(q.y - prev.y, q.x - prev.x))
        prev = q


def gd_in_hatch(a):
    lo, hi = GD_HATCH
    d = (a - lo) % math.tau
    return d <= hi - lo


def gt_giant_deck(name):
    """round deck round an EGiant trunk at GD_Z; the stair comes up through a hatch, bridges leave at +X and -X"""
    p = EPiece(name)
    rad = GD_RAD
    hole = gt_prof("EGiant", GD_Z, 4.2) + 0.35
    hatch_out = gt_prof("EGiant", GD_Z - 2, 4.2) + 0.5 + GD_STAIR_W + 0.25
    n = int(math.tau * rad / 1.05)
    for k in range(n):
        a = (k + 0.5) / n * math.tau - math.pi
        rin = hatch_out if gd_in_hatch(a) else hole
        w = math.tau * (rin + rad) / 2 / n * 0.94
        p.box("Plank", (rad - rin, w * (rad + rin) / (2 * rad) * 1.25, 0.3), gt_pt(a, (rin + rad) / 2, -0.15), rz=a)
    for k in range(14):
        a = k / 14 * math.tau
        p.beam("Timber", gt_pt(a, rad - 0.6, -0.65), gt_pt(a + math.tau / 14, rad - 0.6, -0.65), 0.5)
        if not gd_in_hatch(a):
            p.beam("BarkDark", gt_pt(a, rad - 1, -0.8), gt_pt(a, gt_prof("EGiant", GD_Z - 8, hole) + 0.2, -8.5), 0.5)
        p.beam("Timber", gt_pt(a, hatch_out if gd_in_hatch(a) else hole, -0.65), gt_pt(a, rad - 0.6, -0.65), 0.45)
    for k in range(int(rad * 2) + 1):
        a = k / (rad * 2) * math.tau
        p.card("Vine", gt_pt(a, rad - 0.1, -2.4), 1.6, 4.2, a + math.pi / 2, 0)
    m = 44
    run = []
    for k in range(m + 1):
        a = -math.pi + k / m * math.tau
        if gd_open(a):
            if len(run) > 1:
                gd_rail(p, run[0], run[-1], rad, max(1, len(run) - 1))
            run = []
        else:
            run.append(a)
    if len(run) > 1:
        gd_rail(p, run[0], run[-1], rad, max(1, len(run) - 1))
    lo, hi = GD_HATCH
    gd_rail(p, lo, hi - 0.3, hatch_out + 0.3, 5)
    q0, q1 = gt_pt(lo, hole + 0.2, 0), gt_pt(lo, hatch_out, 0)
    gt_rail_post(p, q0, 0, 2.8)
    p.beam("Timber", q0 + Vector((0, 0, 2.65)), q1 + Vector((0, 0, 2.65)), 0.34)
    p.solid(((q1 - q0).length, 0.4, 3.0), tuple((q0 + q1) / 2 + Vector((0, 0, 1.4))), rz=math.atan2(q1.y - q0.y, q1.x - q0.x))
    for a in (math.pi * 0.25, math.pi * 0.75, -math.pi * 0.25):
        q = gt_pt(a, rad - 0.3, 0)
        elantern(p, q + Vector((0, 0, 3.6)), 0.7)
        p.box("Timber", (0.28, 0.28, 1.0), q + Vector((0, 0, 3.0)))
    sec = 36
    for k in range(sec):
        a = (k + 0.5) / sec * math.tau - math.pi
        a0, a1 = a - math.pi / sec, a + math.pi / sec
        rin = hatch_out if (gd_in_hatch(a0) and gd_in_hatch(a1)) else (hole if not (gd_in_hatch(a0) or gd_in_hatch(a1)) else None)
        if rin is None:
            continue
        p.solid((rad - rin + 0.4, math.tau * rad / sec + 0.4, 0.8), tuple(gt_pt(a, (rad + rin) / 2, -0.4)), rz=a)
    for k in range(sec):
        a = (k + 0.5) / sec * math.tau - math.pi
        a0, a1 = a - math.pi / sec, a + math.pi / sec
        if gd_in_hatch(a0) != gd_in_hatch(a1):
            p.solid((rad - hatch_out + 0.4, math.tau * rad / sec + 0.4, 0.8), tuple(gt_pt(a, (rad + hatch_out) / 2, -0.4)), rz=a)
            p.solid((hatch_out - hole, math.tau * hatch_out / sec * 0.5, 0.8), tuple(gt_pt(a1 if gd_in_hatch(a0) else a0, (hatch_out + hole) / 2, -0.4)), rz=a)
    p.mark("Pod", 0, hole + 5.0, 0, math.pi / 2)
    p.mark("Bridge", rad, 0, 0, 0)
    p.mark("Bridge", -rad, 0, 0, math.pi)
    return p


def gt_deck_gate(name):
    """the railing that closes an unused bridge gap of EGiantDeck; its gap faces local +X"""
    p = EPiece(name)
    gd_rail(p, -GD_GAP - 0.04, GD_GAP + 0.04, GD_RAD, 3)
    return p


def gt_trunk_stair(name, rise=GD_Z, width=3.4):
    """treads winding round an EGiant trunk from the ground up to the deck, arriving at the deck's -Y gap"""
    p = EPiece(name)
    step = 0.5
    n = int(round(rise / step))
    a_end = -math.pi / 2 - 0.14
    a = a_end
    angs = [a]
    for i in range(n - 1, 0, -1):
        z = i * step
        inner = gt_prof("EGiant", z, 5.0) + 0.5
        a -= 1.1 / (inner + width / 2)
        angs.append(a)
    angs.reverse()
    tops = []
    for i, a in enumerate(angs):
        z = (i + 1) * step
        inner = gt_prof("EGiant", z, 5.0) + 0.5
        mid = inner + width / 2
        c = gt_pt(a, mid, z - 0.17)
        p.box("Plank", (width, 1.15, 0.34), c, rz=a)
        p.beam("BarkDark", gt_pt(a, inner - 0.3, z - 0.42), gt_pt(a, inner + width - 0.2, z - 0.42), 0.32)
        p.solid((width + 0.2, 1.3, 0.5), tuple(c - Vector((0, 0, 0.08))), rz=a)
        tops.append((a, z, inner))
    for i in range(0, len(tops), 3):
        a, z, inner = tops[i]
        q = gt_pt(a, inner + 3.4 - 0.15, z)
        p.box("BarkDark", (0.3, 0.3, 3.0), q + Vector((0, 0, 1.4)))
        if i >= 3:
            a0, z0, in0 = tops[i - 3]
            q0 = gt_pt(a0, in0 + 3.4 - 0.15, z0)
            p.beam("Rope", q0 + Vector((0, 0, 2.7)), q + Vector((0, 0, 2.7)), 0.15)
            p.beam("Rope", q0 + Vector((0, 0, 1.4)), q + Vector((0, 0, 1.4)), 0.11)
            d = q - q0
            fl = math.hypot(d.x, d.y)
            p.solid((fl + 0.3, 0.35, 3.0), tuple((q + q0) / 2 + Vector((0, 0, 1.4))), rz=math.atan2(d.y, d.x), ry=-math.atan2(d.z, fl))
        if i % 9 == 0 and z > 4:
            p.beam("BarkDark", q - Vector((0, 0, 0.5)), gt_pt(a, gt_prof("EGiant", max(z - 6, 0), 5) + 0.1, max(z - 6, 0.2)), 0.3)
        if i % 24 == 12:
            elantern(p, gt_pt(a, inner + width + 0.5, z + 3.4), 0.6, chain=0.4)
    a0, _, in0 = tops[0]
    p.mark("Door", *gt_pt(a0 - 0.25, in0 + width / 2, 0), 0)
    p.mark("Top", 0, 0, rise, 0)
    return p


def tree_pieces():
    return [gt_trunk("EGreatTrunk"), gt_roots("EGreatRoots"), gt_walk("EGreatWalk"), gt_limbs("EGreatLimbs"), gt_canopy("EGreatCanopy"),
            gt_rope_bridge("ERopeBridge"), gt_post("EBridgePost"), gt_giant_deck("EGiantDeck"), gt_deck_gate("EDeckGate"), gt_trunk_stair("EGiantStair")]
