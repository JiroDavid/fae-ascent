"""The world tree that is the tower, its broken floors and great gate, the mountain ring and the plaza fountain.
Front faces -Y. Giant pieces are flat: the builder gives them a Roblox material, which stays sharp at any size."""
import math
import random

import bpy
from mathutils import Matrix, Vector, noise

ART = r"E:\Roblox Games\anime-fighter\art"
ns = {"__name__": "house", "P": {"floors": 2}}
exec(open(ART + r"\house.py").read(), ns)
Group, hexc = ns["Group"], ns["hexc"]
rng = random.Random(47)

WHITE = hexc("D8D4E4")
STONE = [hexc(c) for c in ("B7B1C4", "A8A2B8", "C4BED0")]
TAU = math.tau


def tube(g, z0, z1, r0, r1, colour, n=10, cx=0.0, cy=0.0):
    verts = [(cx + math.cos(TAU * i / n) * r, cy + math.sin(TAU * i / n) * r, z) for z, r in ((z0, r0), (z1, r1)) for i in range(n)]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    g.add(verts, faces, colour)


def turned(angle):
    return Matrix.Rotation(angle, 3, "Z")


def shell(g, profile, sides, colour):
    """A closed surface of revolution-like rings: profile is a list of (z, radius(angle))."""
    verts = []
    for z, radius in profile:
        for i in range(sides):
            a = TAU * i / sides
            r = radius(a)
            verts.append((math.cos(a) * r, math.sin(a) * r, z))
    faces = []
    for k in range(len(profile) - 1):
        for i in range(sides):
            a, b = k * sides + i, k * sides + (i + 1) % sides
            faces += [(a, b, b + sides), (a, b + sides, a + sides)]
    faces += [tuple(range(sides - 1, -1, -1)), tuple(range((len(profile) - 1) * sides, len(profile) * sides))]
    g.add(verts, faces, colour)


def rough(a, z, scale=0.012, seed=0.0):
    return noise.noise(Vector((math.cos(a) * 3.0 + seed, math.sin(a) * 3.0, z * scale)))


def front_factor(a):
    """0 facing the city (-Y), 1 away from it."""
    off = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
    return min(1.0, max(0.0, (off - 0.55) / 0.5))


BARK = [hexc(c) for c in ("55463F", "4A3D39", "61504A")]
DEAD = [hexc(c) for c in ("6E6872", "5C5762", "797280")]
MOSS = [hexc(c) for c in ("4A6B38", "3B5A33", "5C7A3A")]
EERIE = hexc("B07CFF")


def sweep(g, pts, radii, colour, n=9, knot=0.3):
    """A gnarled limb along a path."""
    pts = [Vector(p) for p in pts]
    u = Vector((1, 0.3, 0.2))
    verts = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        for k in range(n):
            a = TAU * k / n
            r = radii[i] * (1 + knot * noise.noise(Vector((p.x * 0.02 + k, p.y * 0.02, p.z * 0.02))) * 2)
            verts.append(tuple(p + (u * math.cos(a) + v * math.sin(a)) * r))
    faces = []
    for i in range(len(pts) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces += [(a, b, b + n), (a, b + n, a + n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range((len(pts) - 1) * n, len(pts) * n))]
    g.add(verts, faces, colour)


def limb(g, keys, r0, r1, colour, steps=14, wander=18.0, n=9, seed=0.0):
    """A smooth wandering path through the key points."""
    keys = [Vector(k) for k in keys]
    ends = [keys[0] * 2 - keys[1]] + keys + [keys[-1] * 2 - keys[-2]]
    pts, radii = [], []
    for i in range(steps + 1):
        f = i / steps * (len(keys) - 1)
        j = min(int(f), len(keys) - 2)
        t = f - j
        p0, p1, p2, p3 = ends[j:j + 4]
        p = 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
        bend = math.sin(math.pi * i / steps) * wander
        p += Vector([noise.noise(Vector((i * 0.45 + seed, k * 7.3, seed))) for k in range(3)]) * bend * 2
        pts.append(p)
        radii.append(r0 + (r1 - r0) * i / steps)
    sweep(g, pts, radii, colour, n)


def trunk_r(a, z):
    base = 238 - 56 * (z / 640)
    twist = a * 7 + z / 150 + 2.5 * rough(a, z, 0.006, 4)
    ridge = abs(math.sin(twist)) ** 0.3 * 34 + abs(math.sin(a * 17 - z / 95)) ** 0.4 * 9
    flare = max(0.0, 1 - z / 260) ** 2 * 120 * max(0.0, math.cos(a * 5 + 0.6)) ** 2
    out = base + ridge + flare * front_factor(a) + rough(a, z) * 34 + rough(a * 4, z * 4, 0.012, 7) * 10
    return min(out, 268 / max(0.3, -math.sin(a))) if front_factor(a) < 1 else out


def on_trunk(a, z, out=0.0):
    r = trunk_r(a, z) + out
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def vine(g, x, y, z, length, width, colour):
    p = Vector((x, y, z))
    for i in range(int(length / 24) + 1):
        q = p + Vector((rng.uniform(-5, 5), rng.uniform(-5, 5), -24))
        g.beam(tuple(p), tuple(q), width, width * 0.5, colour, (0, -1, 0), 0.0)
        if i % 2:
            g.blob(tuple(q), width * rng.uniform(1.2, 2.2), rng.choice(MOSS), 0.9)
        p, width = q, max(1.2, width * 0.93)


def spire():
    """The foot of the trunk: twisted bark, buttress roots, moss and cracks of light."""
    g, moss, glow = Group("Spire_Body"), Group("SpireMoss_Body"), Group("SpireGlow_Body")
    zs = [-40, 0, 20, 45, 70, 100, 130, 165, 200, 240, 280, 320, 360, 400, 440, 480, 520, 560, 600, 640]
    shell(g, [(z, lambda a, z=z: trunk_r(a, z)) for z in zs], 150, BARK[1])
    # buttress roots, leaving the face of the gate clear
    for i, deg in enumerate((-12, 28, 58, 92, 125, 156, 192)):
        a = math.radians(deg)
        high = rng.uniform(230, 420)
        keys = [on_trunk(a, high, -30)]
        for reach, z, swing in ((35, high * 0.45, 0.06), (120, 55, -0.08), (220, 8, 0.1), (300, -30, -0.05)):
            keys.append(Vector((math.cos(a + swing) * (250 + reach), math.sin(a + swing) * (250 + reach), z)))
        limb(g, keys, rng.uniform(48, 72), 9, BARK[i % 3], 18, 26, 10, i * 3.1)
        for k in range(2):
            limb(g, [keys[2], keys[2] + Vector((math.cos(a + (k - 0.5)) * 120, math.sin(a + (k - 0.5)) * 120, -50))], 20, 4, BARK[2], 8, 16, 7, i + k)
    # knots and burls
    for i in range(26):
        a, z = i * 2.39996, 40 + (i * 97) % 560
        if front_factor(a) == 0 and z < 520:
            continue
        g.blob(tuple(on_trunk(a, z, -14)), rng.uniform(22, 42), BARK[i % 3], 1.3)
    for i in range(190):
        a, z = i * 2.39996, rng.uniform(5, 630) ** 1.0
        if front_factor(a) == 0 and z < 520:
            continue
        moss.blob(tuple(on_trunk(a, z, 3)), rng.uniform(13, 31), rng.choice(MOSS), 0.65)
        if i % 5 == 0 and z > 160:
            p = on_trunk(a, z, 12)
            vine(moss, p.x, p.y, p.z, rng.uniform(70, 190), 4.0, MOSS[1])
    for i in range(24):
        a, z = i * 2.39996 + 0.4, rng.uniform(60, 460)
        if front_factor(a) == 0:
            a += 2.2
        p = on_trunk(a, z, 13)
        for k in range(rng.randrange(6, 11)):
            a += rng.uniform(-0.035, 0.035)
            z += rng.uniform(16, 30)
            q = on_trunk(a, z, 13)
            glow.beam(tuple(p), tuple(q), 9 - k * 0.65, 6, EERIE, (math.cos(a), math.sin(a), 0), 0.0)
            if k == 3:
                side = on_trunk(a + 0.09, z + 12, 13)
                glow.beam(tuple(q), tuple(side), 2.5, 3, EERIE, (math.cos(a), math.sin(a), 0), 0.0)
            p = q
    return [g, moss, glow]


def shaft():
    g = Group("Shaft_Body")

    def radius(z):
        def r(a):
            waist = 180 - 30 * math.sin(math.pi * z / 620)
            twist = a * 6 + z / 120 + 2.0 * rough(a, z, 0.006, 11)
            return waist + abs(math.sin(twist)) ** 0.3 * 30 + rough(a, z, 0.014, 5) * 30

        return r

    shell(g, [(z, radius(z)) for z in range(0, 621, 31)], 120, BARK[1])
    # great creepers winding up it
    for k in range(3):
        keys = []
        for i in range(8):
            z = i * 90 - 5
            a = k * TAU / 3 + i * 0.55
            rr = radius(min(max(z, 0), 620))(a) + 8
            keys.append((math.cos(a) * rr, math.sin(a) * rr, z))
        limb(g, keys, 27, 16, BARK[2 if k else 0], 26, 14, 8, k * 5.0)
    return [g]


def boughs():
    """Limbs that hold the broken floors, and a dead black crown far overhead."""
    g, leaves = Group("Boughs_Body"), Group("Canopy_Body")
    creep, crown = Group("BoughMoss_Body"), Group("Crown_Body")
    for level, (z, scale) in enumerate(((700, 1.0), (1420, 0.86), (2180, 0.72))):
        for i in range(6):
            a = i / 6 * TAU + level * 0.55
            d = Vector((math.cos(a), math.sin(a), 0))
            foot = d * 130 + Vector((0, 0, z - 430 + rng.uniform(-60, 40)))
            elbow = d * 260 * scale + Vector((0, 0, z - 210))
            tip = d * 330 * scale + Vector((0, 0, z - 55))
            limb(g, [foot, elbow, tip], 52 * scale, 16 * scale, BARK[i % 3], 12, 22, 8, level * 9 + i)
            twig = elbow + Vector((math.cos(a + 0.6) * 170, math.sin(a + 0.6) * 170, rng.uniform(-30, 60))) * scale
            limb(g, [elbow, twig], 17 * scale, 2.5, DEAD[1], 8, 20, 6, i + level)
            vine(creep, elbow.x, elbow.y, elbow.z - 30, rng.uniform(120, 260), 4.5, MOSS[1])
    for i in range(16):
        a = i * 2.39996
        z = 2500 + (i % 8) * 130
        d = Vector((math.cos(a), math.sin(a), 0))
        foot = d * 110 + Vector((0, 0, z - 190))
        tip = d * rng.uniform(380, 620) + Vector((0, 0, z + rng.uniform(40, 160)))
        limb(crown, [foot, (foot + tip) / 2 + Vector((0, 0, 80)), tip], 36, 5, BARK[i % 3], 10, 30, 7, i * 2.0)
        for k in range(9):
            c = foot.lerp(tip, 0.55 + (k % 3) * 0.22) + Vector((rng.uniform(-110, 110), rng.uniform(-110, 110), rng.uniform(-20, 80)))
            leaves.blob(tuple(c), rng.uniform(38, 86), rng.choice((hexc("233A34"), hexc("2B4438"), hexc("1D2F31"))), 0.45)
            if k % 3 == 0:
                vine(leaves, c.x, c.y, c.z - 30, rng.uniform(90, 220), 3.5, MOSS[1])
    return [g, leaves, creep, crown]


def isle():
    rock, grass, ruin = Group("Isle_Body"), Group("IsleTop_Body"), Group("IsleRuin_Body")

    def rim(a):
        return 370 + rough(a, 0, 1, 9) * 110 + rough(a * 3, 0, 1, 2) * 45

    steps = [(-250, 0.2), (-205, 0.36), (-160, 0.52), (-120, 0.66), (-80, 0.83), (-45, 0.9), (-18, 1.0), (0, 0.96)]
    shell(rock, [(z, lambda a, k=k, z=z: rim(a) * k + rough(a * 4, z, 0.05, 3) * 60) for z, k in steps], 100, hexc("5A504E"))
    for i in range(46):
        a, d = i * 2.39996, 0.4 + 0.55 * ((i * 17) % 29) / 29
        r = rim(a) * d
        top = -60 - (1 - d) * 190
        x, y = math.cos(a) * r, math.sin(a) * r
        tube(rock, top - 60 - rng.uniform(0, 130), top + 30, 2, rng.uniform(16, 40), hexc("4C4343"), 6, x, y)
    for i in range(18):
        a = i * 2.39996
        r = rim(a) * 0.93
        x, y = math.cos(a) * r, math.sin(a) * r
        limb(rock, [(x * 0.8, y * 0.8, -40), (x, y, -30), (x * 1.04, y * 1.04, -150 - rng.uniform(0, 120))], 11, 2, BARK[0], 8, 16, 6, i)
        vine(grass, x * 1.02, y * 1.02, -10, rng.uniform(80, 240), 5.0, MOSS[1])
    shell(grass, [(-4, lambda a: rim(a) * 0.975), (9, lambda a: rim(a) * 0.95), (15, lambda a: rim(a) * 0.88)], 100, hexc("47603A"))
    for i in range(44):
        a, r = i * 2.39996, 150 + 190 * ((i * 13) % 31) / 31
        x, y = math.cos(a) * r, math.sin(a) * r
        if i % 4 == 0:
            tube(grass, 10, 10 + rng.uniform(30, 90), rng.uniform(26, 55), 2, hexc("41573A"), 7, x, y)
        elif i % 4 == 1:
            # a dead tree
            limb(grass, [(x, y, 10), (x + rng.uniform(-14, 14), y + rng.uniform(-14, 14), 70)], 8, 1.5, DEAD[1], 6, 10, 6, i)
            for k in range(3):
                z = 34 + k * 13
                grass.beam((x, y, z), (x + rng.uniform(-28, 28), y + rng.uniform(-28, 28), z + rng.uniform(8, 24)), 2.6, 2.6, DEAD[1], (0, 0, 1), 0.0)
        else:
            grass.blob((x, y, 20), rng.uniform(10, 19), rng.choice(MOSS), 0.6)
    # what is left of a city: snapped towers and toothed walls
    for i in range(22):
        a = TAU * i / 22 + rng.uniform(-0.12, 0.12)
        r = rim(a) * rng.uniform(0.66, 0.82)
        x, y = math.cos(a) * r, math.sin(a) * r
        if i % 3 == 0:
            tall = rng.uniform(60, 150)
            tube(ruin, 6, 10 + tall, 20, 15, DEAD[i % 3], 8, x, y)
            for k in range(4):
                c = k * 1.6 + i
                tube(ruin, 4 + tall, 16 + tall + rng.uniform(4, 40), 7, 0.5, DEAD[2], 4, x + math.cos(c) * 10, y + math.sin(c) * 10)
        elif i % 3 == 1:
            for k in range(6):
                off = (k - 2.5) * 14
                h = rng.uniform(16, 66)
                ruin.box((x - math.sin(a) * off, y + math.cos(a) * off, 8 + h / 2), (16, 13, h), rng.choice(DEAD), turned(a), 2.5)
        else:
            for off in (-26, 26):
                ruin.box((x - math.sin(a) * off, y + math.cos(a) * off, 40), (14, 14, 70), DEAD[0], turned(a), 3)
            for k in range(4):
                t = math.pi * (k + 0.5) / 7
                off = -math.cos(t) * 26
                ruin.box((x - math.sin(a) * off, y + math.cos(a) * off, 75 + math.sin(t) * 26), (13, 13, 11), DEAD[2], turned(a), 2.5)
    return [rock], [grass], [ruin]


def rock_lump(g, at, size, colour):
    m = Matrix.Rotation(rng.uniform(0, TAU), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.9, 0.9), 3, "X")
    g.box(at, (size * rng.uniform(1.0, 2.0), size * rng.uniform(0.6, 1.0), size * rng.uniform(0.4, 0.8)), colour, m, size * 0.24)


def ring():
    """Shattered stone circling the trunk."""
    g = Group("Ring_Body")
    for i in range(110):
        a = TAU * i / 110 + rng.uniform(-0.02, 0.02)
        if math.sin(a * 3 + 0.7) < -0.55:
            continue
        r = 340 + rng.uniform(-30, 34)
        rock_lump(g, (math.cos(a) * r, math.sin(a) * r, math.sin(a * 5) * 16 + rng.uniform(-12, 12)), rng.uniform(7, 24), rng.choice(DEAD))
    return [g]


JAMB, SPRING = 110.0, 220.0


def arch_blocks(g, half, spring, y, depth, size, colour, n=19):
    """Rough voussoirs and jamb stones round an opening."""
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        out = half + size / 2 + rng.uniform(0, 6)
        tilt = Matrix.Rotation(-a + rng.uniform(-0.06, 0.06), 3, "Y")
        g.box((math.cos(a) * out, y + rng.uniform(-3, 3), spring + math.sin(a) * out), (size * rng.uniform(1.0, 1.4), depth, math.pi * out / n - 1.5), rng.choice(DEAD), tilt, 4.5)
    rows = int(spring / 30)
    for s in (-1, 1):
        for k in range(rows):
            out = half + size / 2 + rng.uniform(0, 5)
            g.box((s * out, y + rng.uniform(-3, 3), (k + 0.5) * spring / rows), (size * rng.uniform(1.0, 1.35), depth, spring / rows - 1.5), rng.choice(DEAD), Matrix.Rotation(rng.uniform(-0.035, 0.035), 3, "Y"), 4.5)


def portal():
    stone, trim_, door, glow = Group("Portal_Body"), Group("PortalTrim_Body"), Group("PortalDoor_Body"), Group("PortalGlow_Body")
    roots, moss = Group("PortalRoots_Body"), Group("PortalMoss_Body")
    for i in range(4):
        half, y = JAMB + (3 - i) * 24, -36 + i * 18
        arch_blocks(stone, half, SPRING, y, 18, 24, DEAD[i % 3])
    # two leaning monoliths, their tops broken
    for s in (-1, 1):
        x, z = s * 244, 0.0
        for k, (h, w) in enumerate(((46, 108), (80, 84), (92, 74), (88, 70), (80, 64), (56, 58))):
            lean = Matrix.Rotation(rng.uniform(-0.04, 0.04), 3, "Y") @ Matrix.Rotation(rng.uniform(-0.12, 0.12), 3, "Z")
            stone.box((x + rng.uniform(-6, 6), -30, z + h / 2), (w, w * 0.8, h - 2), DEAD[k % 3], lean, 9)
            z += h
        for k in range(5):
            tube(stone, z - 14, z + rng.uniform(16, 84), rng.uniform(11, 19), 0.5, DEAD[k % 3], 4, x + rng.uniform(-22, 22), -30 + rng.uniform(-18, 18))
        for z in (100, 196, 290):
            glow.box((x, -68, z), (7, 3, 34), EERIE, Matrix.Rotation(0.5 * s, 3, "Y"))
            glow.box((x - 9 * s, -68, z - 14), (5, 3, 22), EERIE, Matrix.Rotation(-0.7 * s, 3, "Y"))
    stone.box((0, 75, 215), (430, 90, 430), BARK[1], bevel=8)
    for i, (w, z) in enumerate(((400, 424), (330, 450), (220, 474))):
        for k in range(7):
            stone.box(((k - 3) * w / 7 + rng.uniform(-6, 6), -8 + i * 5, z + rng.uniform(-5, 5)), (w / 7 - 3, 50 - i * 6, 28), DEAD[(i + k) % 3], Matrix.Rotation(rng.uniform(-0.09, 0.09), 3, "Y"), 5)
    for k in range(8):
        stone.box((0, -48 - (8 - k) * 6, k * 1.5 + 0.75), (340 - k * 10, 12, 1.5), DEAD[k % 3], bevel=0.2)
    stone.box((0, -18, 6), (260, 72, 12), DEAD[0], bevel=0.6)
    for s in (-1, 1):
        pts = [(s * 1.6, 12), (s * JAMB, 12), (s * JAMB, SPRING)]
        pts += [(s * JAMB * math.cos(math.pi / 2 * i / 10), SPRING + JAMB * math.sin(math.pi / 2 * i / 10)) for i in range(1, 10)]
        pts += [(s * 1.6, SPRING + JAMB)]
        door.prism(pts if s > 0 else list(reversed(pts)), 14, 30, hexc("2A2233"))
        for x in (28, 55, 82):
            top = SPRING + math.sqrt(JAMB ** 2 - x ** 2)
            door.box((s * x, 13, (top + 12) / 2), (6, 4, top - 16), hexc("221B2B"), bevel=1.2)
        for z in (40, 105, 170, 235):
            trim_.box((s * 55, 11, z), (106, 5, 8), hexc("4E4038"), bevel=1.6)
            for k in range(6):
                trim_.blob((s * (10 + k * 17), 8, z), 3.6, hexc("6B5A45"))
    glow.box((0, 16, 177), (3.4, 2, 326), EERIE)
    for radius, count, size in ((66, 56, 6.8), (48, 40, 5.0), (20, 18, 6.0)):
        for i in range(count):
            a = TAU * i / count
            if radius == 48 and i % 5 == 0:
                continue
            glow.box((math.cos(a) * radius, 7, 190 + math.sin(a) * radius), (size, 2, 2.8), EERIE, Matrix.Rotation(-a - math.pi / 2, 3, "Y"))
    for i in range(8):
        a = TAU * i / 8
        glow.box((math.cos(a) * 35, 7, 190 + math.sin(a) * 35), (26, 2, 2.8), EERIE, Matrix.Rotation(-a, 3, "Y"))
    # roots strangling the gate
    for s in (-1, 1):
        limb(roots, [(s * 395, -70, -30), (s * 300, -88, 70), (s * 208, -82, 250), (s * 252, -52, 420), (s * 110, -40, 505), (0, -20, 522), (-s * 90, 10, 500)], 38, 9, BARK[0], 30, 12, 9, 3.0 * s)
        limb(roots, [(s * 330, -10, -30), (s * 196, -74, 118), (s * 276, -66, 222), (s * 228, -74, 350), (s * 150, -46, 432)], 22, 5, BARK[2], 24, 10, 8, 7.0 * s)
        limb(roots, [(s * 250, -90, 40), (s * 190, -130, 2), (s * 215, -175, -24)], 15, 3, BARK[2], 10, 10, 7, s)
    for i in range(46):
        x, z = rng.uniform(-200, 200), rng.uniform(424, 500)
        moss.blob((x, -30 + rng.uniform(-6, 6), z), rng.uniform(8, 18), rng.choice(MOSS), 0.55)
        if i % 4 == 0 and abs(x) > 60:
            vine(moss, x, -42, z - 6, rng.uniform(40, 120), 3.2, MOSS[1])
    for i in range(50):
        s = 1 if i % 2 else -1
        moss.blob((s * rng.uniform(198, 290), -62 - rng.uniform(0, 14), rng.uniform(0, 50) if i % 3 else rng.uniform(60, 420)), rng.uniform(7, 15), rng.choice(MOSS), 0.7)
    return [stone], [trim_], [door], [glow], [roots], [moss]


def peak(name, seed, radius, height):
    body, snow = Group(name + "_Body"), Group(name + "Snow_Body")

    def r_at(t):
        def r(a):
            ridge = 1 + 0.3 * rough(a * 2, t * height, 0.02, seed) + 0.12 * rough(a * 5, t * height, 0.05, seed + 3)
            return radius * ((1 - t) ** 1.15 + 0.012) * ridge

        return r

    levels = [0, 0.08, 0.17, 0.27, 0.38, 0.5, 0.62, 0.73, 0.83, 0.91, 0.97, 1.0]
    shell(body, [(t * height, r_at(t)) for t in levels], 64, hexc("4C5368"))
    line = [0.66, 0.73, 0.83, 0.91, 0.97, 1.0]
    shell(snow, [(t * height + (rough(t * 40, t, 1, seed) * 18 if t < 0.7 else 0) + 1.5, lambda a, t=t: r_at(t)(a) * 1.035 + 1.5) for t in line], 64, hexc("E8EEFA"))
    return [body], [snow]


def fountain():
    stone, water = Group("Fountain_Body"), Group("FountainWater_Body")

    def ring_of(z, radius, count, size, colour, bevel=0.3):
        for i in range(count):
            a = TAU * i / count
            stone.box((math.cos(a) * radius, math.sin(a) * radius, z), (size[0], TAU * radius / count - 0.12, size[1]), colour, turned(a), bevel)

    tube(stone, 0, 0.5, 18.5, 18.5, STONE[1], 40)
    ring_of(1.4, 15.6, 32, (2.4, 1.9), STONE[0])
    ring_of(2.6, 15.6, 16, (3.4, 0.7), WHITE)
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8
        x, y = math.cos(a) * 16.4, math.sin(a) * 16.4
        stone.box((x, y, 2.0), (2.2, 2.2, 3.8), WHITE, turned(a), 0.4)
        stone.blob((x, y, 4.4), 0.75, hexc("D9B45A"))
    tube(water, 1.55, 1.75, 14.6, 14.6, hexc("6EC6E8"), 48)
    tube(stone, 0.4, 2.6, 4.6, 3.6, STONE[0], 8)
    tube(stone, 2.6, 7.0, 2.2, 1.7, WHITE, 12)
    for i in range(6):
        a = TAU * i / 6
        stone.beam((math.cos(a) * 3.4, math.sin(a) * 3.4, 2.4), (math.cos(a) * 1.7, math.sin(a) * 1.7, 6.6), 0.8, 0.9, STONE[2], (math.cos(a), math.sin(a), 0), 0.2)
    for z, r, stem_top in ((7.0, 7.2, 12.4), (12.4, 3.8, 16.4)):
        tube(stone, z, z + 1.3, r * 0.35, r, STONE[0], 28)
        ring_of(z + 1.65, r, 24, (0.9, 0.8), WHITE, 0.25)
        tube(water, z + 1.4, z + 1.6, r - 0.3, r - 0.3, hexc("7FD2F0"), 28)
        tube(stone, z + 1.3, stem_top, 1.4 * r / 7.2 + 0.4, 0.8, WHITE, 10)
    tube(stone, 16.4, 17.4, 0.8, 2.0, hexc("D9B45A"), 10)
    for i in range(5):
        a = TAU * i / 5
        stone.beam((math.cos(a) * 1.5, math.sin(a) * 1.5, 17.1), (math.cos(a) * 2.5, math.sin(a) * 2.5, 19.6), 0.35, 0.45, hexc("D9B45A"), (math.cos(a), math.sin(a), 0), 0.08)
    return [stone, water]


def water_texture():
    """Seamless streaks for the flowing water beams."""
    w, h = 128, 256
    img = bpy.data.images.new("water", w, h, alpha=True)
    streaks = [(rng.randrange(w), rng.randrange(h), rng.randrange(50, 190), rng.uniform(1.2, 4.5), rng.uniform(0.35, 0.95)) for _ in range(90)]
    px = [0.0] * (w * h * 4)
    alpha = [0.22] * (w * h)
    for sx, sy, length, width, strength in streaks:
        for dy in range(length):
            fade = math.sin(math.pi * dy / length)
            y = (sy + dy) % h
            for dx in range(-int(width) - 1, int(width) + 2):
                across = max(0.0, 1 - abs(dx) / width)
                i = y * w + (sx + dx) % w
                alpha[i] = min(1.0, alpha[i] + strength * fade * across)
    for i, a in enumerate(alpha):
        edge = min(1.0, min(i % w, w - 1 - i % w) / 24)
        px[i * 4: i * 4 + 4] = [0.92, 0.98, 1.0, a * edge]
    img.pixels = px
    img.filepath_raw = ART + r"\out\water.png"
    img.file_format = "PNG"
    img.save()


rock, grass, ruin = isle()
flat = [spire(), shaft(), rock, grass, ruin, ring(), boughs(), *portal()]
for name, seed, r, h in (("Peak", 11.0, 300, 430), ("Crag", 27.0, 230, 520)):
    flat += list(peak(name, seed, r, h))
baked = [fountain()]
water_texture()

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit")
if not coll:
    coll = bpy.data.collections.new("fae_kit")
    bpy.context.scene.collection.children.link(coll)

total = {}
for i, groups in enumerate(flat + baked):
    for group in groups:
        obj = group.build(coll)
        obj["flat"] = i < len(flat)
        obj.location = (0, 0, 0)
        obj.data.calc_loop_triangles()
        total[obj.name] = len(obj.data.loop_triangles)
        obj.data.update()
# the idol over the arch, baked so its fur and carving show
exec(open(ART + r"\minotaur.py").read(), ns_m := {})
for o in ns_m["minotaur"](coll, (0, -66, 470)):
    o["flat"] = False
    o["ao"] = 14.0
    o.data.calc_loop_triangles()
    total[o.name] = len(o.data.loop_triangles)
bpy.context.view_layer.update()
for o in coll.objects:
    assert max(o.dimensions) < 2048, (o.name, tuple(o.dimensions))
print(total)
