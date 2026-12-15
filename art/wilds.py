"""The elven wood: giant trees in four shapes, the decks, huts and rope bridges hung in them, and what goes around."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\parts.py").read())

import bmesh

PI = math.pi
BARK = tints("5E4634", "6B5140", "54402F", "735844")
MOSS = tints("5E8A3A", "6F9C45", "4E7A34", "82AD50")
LEAVES = tints("4F9444", "62A84C", "3F8040", "79BB55", "8CC863")
BLOOM = tints("B455C8", "D071DE", "9440B0", "E79BEF")
PALE = hexc("E9E2C8")
PLANK = tints("9A6E45", "8A603B", "A87C50")
ELF_ROOF = tints("3E8F7A", "4BA08A", "347A68", "59B096")
LAMP = hexc("BFFFD8")


def smooth(g, first):
    g.bm.faces.ensure_lookup_table()
    for i in range(first, len(g.bm.faces)):
        g.bm.faces[i].smooth = True


def noisy_tube(a, g, points, radii, colour_of, sides=14, twist=0.0):
    """A ringed, lumpy limb through the points."""
    rings = []
    for k, (p, r) in enumerate(zip(points, radii)):
        p = Vector(p)
        ahead = Vector(points[min(k + 1, len(points) - 1)]) - Vector(points[max(k - 1, 0)])
        u = ahead.normalized().orthogonal().normalized() if abs(ahead.normalized().z) < 0.9 else Vector((1, 0, 0))
        v = ahead.normalized().cross(u).normalized()
        u = v.cross(ahead.normalized()).normalized()
        ring = []
        for i in range(sides):
            t = 2 * PI * i / sides + twist * k
            lump = 1 + 0.16 * math.sin(i * 3 + k * 0.7) + rng.uniform(-0.07, 0.07)
            ring.append(p + (u * math.cos(t) + v * math.sin(t)) * r * lump)
        rings.append(ring)
    first = len(g.bm.faces)
    for k in range(len(rings) - 1):
        for i in range(sides):
            quad = [rings[k][i], rings[k][(i + 1) % sides], rings[k + 1][(i + 1) % sides], rings[k + 1][i]]
            g.add(quad, [(0, 1, 2, 3)], colour_of(k, i))
    g.add(rings[-1], [tuple(range(sides))], colour_of(0, 0))
    smooth(g, first)


def bark(k, i):
    if rng.random() < 0.1 and k < 6:
        return rng.choice(MOSS)
    return BARK[(i // 2) % len(BARK)]


def clump(a, centre, radius, colour, squash=0.62):
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=radius)
    c = Vector(centre)
    tmp.verts.ensure_lookup_table()
    verts = []
    for v in tmp.verts:
        k = 1 + rng.uniform(-0.18, 0.2)
        verts.append(c + Vector((v.co.x * k, v.co.y * k, v.co.z * k * squash)))
    faces = [tuple(v.index for v in f.verts) for f in tmp.faces]
    tmp.free()
    first = len(a.roof.bm.faces)
    a.roof.add(verts, faces, colour)
    smooth(a.roof, first)
    return c, radius, squash


def sprigs(a, balls, count):
    """Pointed leaf sprays over the surface of the canopy, so its edge is ragged."""
    for n in range(count):
        c, r, squash = balls[n % len(balls)]
        z = rng.uniform(-0.55, 1.0)
        t = rng.uniform(0, 2 * PI)
        s = math.sqrt(1 - z * z)
        d = Vector((math.cos(t) * s, math.sin(t) * s, z))
        p = c + Vector((d.x, d.y, d.z * squash)) * r * 1.02
        size = rng.uniform(3.6, 6.0)
        side = d.orthogonal().normalized()
        other = d.cross(side).normalized()
        verts = [p + side * size * 0.5, p + other * size * 0.28, p - side * size * 0.5 - Vector((0, 0, size * 0.5)), p + d * size * 0.55]
        a.roof.add(verts, [(0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)], rng.choice(LEAVES))


def vine(a, top, length):
    p = Vector(top)
    side = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized()
    back = Vector((-side.y, side.x, 0)) * 0.16
    colour = rng.choice(MOSS)
    end = p + Vector((0, 0, -length)) + side * rng.uniform(-1.5, 1.5)
    a.body.add([p - side * 0.22, p + side * 0.22, p + back, end], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], colour)
    for n in range(2):
        q = p.lerp(end, (n + rng.uniform(0.6, 1.2)) / 3)
        flip = side if n % 2 else -side
        a.body.add([q, q + flip * 1.3 + Vector((0, 0, 0.3)), q + Vector((0, 0, -1.6)), q + back * 3],
                   [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], rng.choice(MOSS))


def blooms(a, centre, radius, count):
    c = Vector(centre)
    for _ in range(count):
        p = c + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.7, 0.5))) * radius
        a.body.blob(p, rng.uniform(1.2, 2.2), rng.choice(BLOOM), 0.8)


def roots(a, radius, count, reach):
    for i in range(count):
        t = 2 * PI * i / count + rng.uniform(-0.25, 0.25)
        d = Vector((math.cos(t), math.sin(t), 0))
        far = reach * rng.uniform(0.75, 1.3)
        pts = [d * radius * 0.45 + Vector((0, 0, rng.uniform(30, 52))), d * radius * 1.05 + Vector((0, 0, 16)),
               d * (radius + far * 0.45) + Vector((0, 0, 4)), d * (radius + far) + Vector((0, 0, -12))]
        noisy_tube(a, a.body, pts, [radius * 0.34, radius * 0.36, radius * 0.24, 1.0], bark, 7)


def trunk(a, spine, radii, sides=16, twist=0.04):
    fine, thick = [], []
    for k in range(len(spine) - 1):
        for j in range(3):
            fine.append(Vector(spine[k]).lerp(Vector(spine[k + 1]), j / 3))
            thick.append(radii[k] + (radii[k + 1] - radii[k]) * j / 3)
    fine.append(Vector(spine[-1]))
    thick.append(radii[-1])
    noisy_tube(a, a.body, fine, thick, bark, sides, twist)
    # ridges of old bark winding up the trunk
    for n in range(9):
        start = 2 * PI * n / 9
        pts = [p + Vector((math.cos(start + k * 0.16), math.sin(start + k * 0.16), 0)) * r * 1.03 for k, (p, r) in enumerate(zip(fine, thick))]
        noisy_tube(a, a.body, pts, [r * 0.11 for r in thick], lambda k, i: MOSS[n % 4] if n % 3 == 0 and k < 8 else BARK[n % 4], 5)
    for k in range(len(spine) - 1):
        lo, hi = Vector(spine[k]), Vector(spine[k + 1])
        r = min(radii[k], radii[k + 1]) * 1.55
        mid = (lo + hi) / 2
        a.solids.append((tuple(mid), (r, r, abs(hi.z - lo.z) + 1), 0.0, False))
        for _ in range(9):
            t = rng.uniform(0, 2 * PI)
            p = lo.lerp(hi, rng.random()) + Vector((math.cos(t), math.sin(t), 0)) * radii[k] * 1.04
            vine(a, p, rng.uniform(8, 26))


def limb(a, start, angle, length, rise, thick, balls, crown=34):
    s = Vector(start)
    d = Vector((math.cos(angle), math.sin(angle), 0))
    pts = [s, s + d * length * 0.35 + Vector((0, 0, rise * 0.55)), s + d * length * 0.7 + Vector((0, 0, rise * 0.7)),
           s + d * length + Vector((0, 0, rise))]
    noisy_tube(a, a.body, pts, [thick, thick * 0.72, thick * 0.5, thick * 0.28], bark, 8)
    for f in (0.45, 0.8):
        p = pts[1].lerp(pts[3], f)
        vine(a, p, rng.uniform(16, 34))
        vine(a, p + d * 3, rng.uniform(10, 24))
    end = pts[-1]
    for i in range(4):
        off = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.2, 0.6))) * crown * 0.62
        balls.append(clump(a, end + off, crown * rng.uniform(0.55, 0.85), rng.choice(LEAVES)))
    if rng.random() < 0.5:
        blooms(a, pts[2] + Vector((0, 0, -4)), 6, 7)


def cap(a, centre, spread, balls, count=16):
    c = Vector(centre)
    balls.append(clump(a, c + Vector((0, 0, 10)), spread * 0.55, LEAVES[0]))
    for i in range(count):
        t = i * 2.39996
        r = spread * math.sqrt((i + 0.5) / count)
        balls.append(clump(a, c + Vector((math.cos(t) * r, math.sin(t) * r, rng.uniform(-14, 16))), spread * rng.uniform(0.28, 0.4), rng.choice(LEAVES)))


def elder_a():
    """Straight and massive, with great buttress roots."""
    a = Asset("ElderA")
    spine = [(0, 0, -8), (0, 0, 24), (2, 1, 70), (-1, 3, 130), (0, 0, 190), (3, -2, 240), (1, 0, 290)]
    trunk(a, spine, [40, 27, 20, 18, 16, 13, 8])
    roots(a, 30, 8, 34)
    balls = []
    for i, (z, length) in enumerate(((170, 80), (200, 72), (228, 84), (250, 66), (268, 58))):
        limb(a, (0, 0, z), i * 2.4 + 0.3, length, 26 + i * 4, 8 - i * 0.6, balls)
    cap(a, (1, 0, 292), 78, balls)
    sprigs(a, balls, 3800)
    return a


def elder_b():
    """Two trunks wound round each other."""
    a = Asset("ElderB")
    for side in (0, 1):
        spine, radii = [], []
        for k in range(10):
            z = -8 + k * 33
            t = side * PI + k * 0.62
            off = 15 if k < 8 else 15 + (k - 7) * 14
            spine.append((math.cos(t) * off, math.sin(t) * off, z))
            radii.append(max(7, 22 - k * 1.7) + (8 if k == 0 else 0))
        noisy_tube(a, a.body, spine, radii, bark, 12, 0.1)
        for k in range(0, 9, 2):
            for _ in range(8):
                t = rng.uniform(0, 2 * PI)
                p = Vector(spine[k]) + Vector((math.cos(t), math.sin(t), 0)) * radii[k]
                vine(a, p + Vector((0, 0, 10)), rng.uniform(8, 24))
    for z0, z1, r in ((-8, 60, 46), (60, 180, 40), (180, 260, 32)):
        a.solids.append(((0, 0, (z0 + z1) / 2), (r, r, z1 - z0), 0.0, False))
    roots(a, 30, 9, 30)
    balls = []
    for i, z in enumerate((165, 205, 240)):
        limb(a, (0, 0, z), i * 2.1 + 1.0, 74, 30, 7, balls)
    cap(a, (32, 8, 296), 56, balls, 11)
    cap(a, (-30, -6, 282), 50, balls, 10)
    sprigs(a, balls, 3800)
    return a


def elder_c():
    """Leaning, with one huge arm reaching out low."""
    a = Asset("ElderC")
    spine = [(0, 0, -8), (2, 0, 26), (10, 0, 80), (24, 2, 140), (34, 0, 200), (36, -4, 250)]
    trunk(a, spine, [38, 26, 19, 16, 13, 9])
    roots(a, 28, 7, 40)
    balls = []
    limb(a, (8, 0, 92), PI, 112, 66, 12, balls, 40)
    for i, (z, x) in enumerate(((170, 29), (205, 34), (232, 36))):
        limb(a, (x, 0, z), i * 2.2 - 0.8, 62, 30, 7, balls)
    cap(a, (38, -4, 252), 74, balls)
    sprigs(a, balls, 3800)
    return a


def elder_d():
    """Forks half way up into three crowns."""
    a = Asset("ElderD")
    spine = [(0, 0, -8), (0, 0, 26), (-2, 0, 72), (0, 0, 120)]
    trunk(a, spine, [42, 29, 22, 20])
    roots(a, 32, 9, 30)
    balls = []
    for i in range(3):
        t = i * 2 * PI / 3 + 0.5
        d = Vector((math.cos(t), math.sin(t), 0))
        top = 300 - i * 26
        pts = [Vector((0, 0, 110)), d * 22 + Vector((0, 0, 160)), d * 34 + Vector((0, 0, 220)), d * 48 + Vector((0, 0, top))]
        noisy_tube(a, a.body, pts, [15, 11, 9, 5], bark, 11)
        for k in range(3):
            mid = (pts[k] + pts[k + 1]) / 2
            a.solids.append((tuple(mid), (16, 16, pts[k + 1].z - pts[k].z + 1), 0.0, False))
            vine(a, mid + d * 10, rng.uniform(16, 36))
        cap(a, d * 50 + Vector((0, 0, top)), 46, balls, 9)
        limb(a, d * 30 + Vector((0, 0, 196)), t + 0.9, 48, 24, 5, balls, 26)
    sprigs(a, balls, 3800)
    return a


def deck():
    """A round plank platform that rings a trunk. Its top is the ground of the asset."""
    a = Asset("Deck", 1024)
    wedges, outer, inner = 28, 42.0, 9.0
    for i in range(wedges):
        t0, t1 = 2 * PI * i / wedges, 2 * PI * (i + 0.92) / wedges
        pts = [(math.cos(t) * r, math.sin(t) * r) for r, t in ((inner, t0), (outer, t0), (outer, t1), (inner, t1))]
        verts = [(x, y, z) for z in (-1.4, 0.0) for x, y in pts]
        a.body.add(verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], rng.choice(PLANK))
    for i in range(14):
        t = 2 * PI * i / 14
        d = Vector((math.cos(t), math.sin(t), 0))
        a.box(a.body, frame(yaw=t), (outer - 0.8, 0, -2.0), (1.8, 2 * PI * outer / 14, 1.6), TIMBER_DARK)
        a.body.beam(d * 14 + Vector((0, 0, -20)), d * 34 + Vector((0, 0, -2.2)), 1.8, 1.8, BARK[0], (-math.sin(t), math.cos(t), 0), 0.0)
        a.box(a.body, frame(yaw=t), (24, 0, -2.2), (30, 1.2, 1.2), TIMBER)
    for i in range(10):
        t = 2 * PI * i / 10 + 0.2
        p = Vector((math.cos(t) * (outer - 1), math.sin(t) * (outer - 1), -4))
        vine(a, p, rng.uniform(5, 14))
        if i % 3 == 0:
            blooms(a, p, 2.5, 5)
    for k in range(8):
        t = 2 * PI * k / 8
        a.solids.append(((math.cos(t) * 25, math.sin(t) * 25, -0.7), (33, 24, 1.4), t, False))
    return a


def rail():
    a = Asset("Rail", 256)
    for x in (-4.4, 0, 4.4):
        a.box(a.body, HERE, (x, 0, 1.7), (0.55, 0.55, 3.4), TIMBER_DARK)
        a.box(a.body, HERE, (x, 0, 3.7), (0.85, 0.85, 0.5), PALE)
    for z, dip in ((3.1, 0.35), (1.6, 0.25)):
        for s in (-1, 1):
            a.beam(HERE, (s * 4.4, 0, z), (s * 2.2, 0, z - dip), 0.3, 0.3, PLANK[1])
            a.beam(HERE, (s * 2.2, 0, z - dip), (0, 0, z), 0.3, 0.3, PLANK[1])
    a.solid(HERE, (0, 0, 1.7), (9.6, 0.5, 3.4))
    return a


def span():
    """Ten studs of rope bridge, running along X with its walking surface at the ground."""
    a = Asset("Span", 256)
    for i in range(7):
        a.box(a.body, HERE, (-5 + (i + 0.5) * 10 / 7, 0, -0.25), (1.25, 8.4, 0.5), rng.choice(PLANK))
    for s in (-1, 1):
        a.box(a.body, HERE, (0, s * 3.9, -0.7), (10.4, 0.45, 0.45), TIMBER_DARK)
        a.box(a.body, HERE, (0, s * 4.3, 3.4), (10.4, 0.3, 0.3), PALE)
        for x in (-4, 1):
            a.box(a.body, HERE, (x, s * 4.3, 1.7), (0.25, 0.25, 3.4), PALE)
        vine(a, (rng.uniform(-3, 3), s * 4.1, -0.8), rng.uniform(3, 7))
    return a


def hut(name, radius, height, style):
    """A round elven treehouse with a swept leaf roof. The door faces -Y."""
    a = Asset(name, 512)
    n = 10
    a.tube(a.body, HERE, 0, 0, 0, height, radius, radius * 0.94, PALE, n)
    for i in range(n):
        t = 2 * PI * (i + 0.5) / n + PI / n
        t = 2 * PI * i / n
        d = Vector((math.cos(t), math.sin(t), 0))
        a.body.beam(d * (radius * 1.02), d * (radius * 0.96) + Vector((0, 0, height)), 0.8, 0.8, TIMBER, d, 0.0)
        a.body.beam(d * radius + Vector((0, 0, height - 2.6)), d * (radius + 3.0) + Vector((0, 0, height + 0.6)), 0.55, 0.55, TIMBER, (-d.y, d.x, 0), 0.0)
    a.tube(a.body, HERE, 0, 0, 0, 1.0, radius + 0.5, radius + 0.5, TIMBER_DARK, n)
    a.door(HERE, 0, -radius * 0.97, 0.4, half=1.7, high=3.4, colour=hexc("2F7A68"))
    for t in (-PI / 2 - 1.15, -PI / 2 + 1.15, PI / 2 - 0.5, PI / 2 + 0.5):
        d = Vector((math.cos(t), math.sin(t), 0)) * radius * 0.97
        a.window(HERE, d.x, d.y, height * 0.55, t + PI / 2, w=1.8, h=2.8, sill=False)
    if style == 0:
        a.cone(HERE, 0, 0, height, radius + 4, radius * 1.7, ELF_ROOF, 8, 22, solid=False)
    elif style == 1:
        a.cone(HERE, 0, 0, height, radius + 4.5, radius * 0.8, ELF_ROOF, 5, 22, solid=False)
        a.tube(a.body, HERE, 0, 0, height + radius * 0.5, height + radius * 1.2, radius * 0.45, radius * 0.45, PALE, 8)
        a.cone(HERE, 0, 0, height + radius * 1.2, radius * 0.85, radius * 1.0, ELF_ROOF, 5, 14, solid=False)
    else:
        a.gable(HERE, 0, 0, height, radius * 2.1, radius * 2.0, radius * 1.3, ELF_ROOF, over=3.0, side=2.0, ends=PALE, solid=False)
    a.glow.blob((radius * 0.8, -radius - 1.4, height - 2.4), 0.75, LAMP)
    a.box(a.body, HERE, (radius * 0.8, -radius - 1.4, height - 1.3), (0.15, 0.15, 1.6), TIMBER_DARK)
    blooms(a, (-radius * 0.8, -radius * 0.8, height), 2.0, 6)
    a.solid(HERE, (0, 0, height / 2), (radius * 1.6, radius * 1.6, height))
    return a


def lantern():
    """A hanging elven lamp on a curved post."""
    a = Asset("Lantern", 256)
    pts = [(0, 0, -1), (0, 0, 5), (0.3, 0, 7.5), (1.4, 0, 8.8), (2.6, 0, 8.4)]
    noisy_tube(a, a.body, pts, [0.6, 0.4, 0.3, 0.25, 0.15], lambda k, i: BARK[1], 6)
    a.box(a.body, HERE, (2.6, 0, 7.5), (0.12, 0.12, 1.4), METAL)
    a.glow.blob((2.6, 0, 6.2), 0.8, LAMP, 1.3)
    a.box(a.body, HERE, (2.6, 0, 7.15), (1.0, 1.0, 0.35), MOSS[0])
    a.solid(HERE, (0, 0, 4), (0.8, 0.8, 8))
    return a


def ring():
    """A hoop of living wood and light to fly through, 36 studs across."""
    a = Asset("Ring", 256)
    n = 28
    pts = [(math.cos(2 * PI * i / n) * 18, 0, math.sin(2 * PI * i / n) * 18) for i in range(n + 1)]
    noisy_tube(a, a.body, pts, [1.5] * (n + 1), lambda k, i: BARK[k % 3], 6)
    for i in range(n):
        t0, t1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
        a.glow.beam((math.cos(t0) * 16, 0, math.sin(t0) * 16), (math.cos(t1) * 16, 0, math.sin(t1) * 16), 0.6, 0.6, LAMP, (0, -1, 0), 0.0)
    for i in range(0, n, 3):
        t = 2 * PI * i / n
        blooms(a, (math.cos(t) * 19, 0, math.sin(t) * 19), 1.4, 3)
    return a


def bloom_bush():
    a = Asset("Blooms", 256)
    for i in range(14):
        p = (rng.uniform(-5, 5), rng.uniform(-5, 5), rng.uniform(0, 2.5))
        a.body.blob(p, rng.uniform(1.4, 2.6), rng.choice(MOSS), 0.7)
    blooms(a, (0, 0, 3.4), 4.5, 24)
    return a


ASSETS = [elder_a(), elder_b(), elder_c(), elder_d(), deck(), rail(), span(), hut("HutA", 9, 10, 0), hut("HutB", 8, 9, 1), hut("HutC", 8.5, 9, 2), lantern(), ring(), bloom_bush()]
SOLIDS = publish(ASSETS, 700)
