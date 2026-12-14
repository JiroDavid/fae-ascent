"""City walls, gatehouse, wall tower, watchtower and the main tower's detail pieces. Front faces -Y."""
import math
import random

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
ns = {"__name__": "house", "P": {"floors": 2}}
exec(open(ART + r"\house.py").read(), ns)
Group, hexc = ns["Group"], ns["hexc"]
TIMBER, TIMBER_DARK, METAL, DOOR, GLOW = ns["TIMBER"], ns["TIMBER_DARK"], ns["METAL"], ns["DOOR"], ns["GLOW"]
rng = random.Random(23)

WALL = [hexc(c) for c in ("C2BBB0", "B2ACA4", "CDC6BA", "A9A39E")]
CORE = hexc("8E8892")
CAP = [hexc(c) for c in ("8F8A99", "A19CAA")]
BLUE = [hexc(c) for c in ("3D72B8", "4683C4", "3565A6", "5292CC", "3A6BAE")]
RUST = [hexc(c) for c in ("B06C38", "BD7A42", "9E5F30", "C88650")]
GOLD = hexc("E8B64A")


def tube(g, z0, z1, r0, r1, colour, n=10, cx=0.0, cy=0.0):
    verts = [(cx + math.cos(2 * math.pi * i / n) * r, cy + math.sin(2 * math.pi * i / n) * r, z) for z, r in ((z0, r0), (z1, r1)) for i in range(n)]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    faces += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    g.add(verts, faces, colour)


def turned(angle):
    return Matrix.Rotation(angle, 3, "Z")


def courses(g, x0, x1, y, z0, z1, depth, block=4.0, row=2.2, cut=None):
    """A face of staggered stone blocks. cut(z) gives the half width of an opening at that height."""
    rows = round((z1 - z0) / row)
    height = (z1 - z0) / rows
    for r in range(rows):
        z = z0 + r * height + height / 2
        hole = cut(z) if cut else 0.0
        x = x0 - (block / 2 if r % 2 else 0)
        while x < x1 - 0.05:
            w = block * rng.uniform(0.85, 1.15)
            a, b = max(x, x0), min(x + w, x1)
            x += w
            for s0, s1 in ((a, min(b, -hole)), (max(a, hole), b)) if hole else ((a, b),):
                if s1 - s0 < 0.5:
                    continue
                g.box(((s0 + s1) / 2, y + rng.uniform(-0.08, 0.08), z), (s1 - s0 - 0.12, depth, height - 0.12), rng.choice(WALL), bevel=0.18)


def ring_courses(g, radius, z0, z1, count, row=2.3):
    """Round wall of blocks, one course at a time."""
    rows = round((z1 - z0) / row)
    height = (z1 - z0) / rows
    width = 2 * math.pi * radius / count
    for r in range(rows):
        for i in range(count):
            a = (i + 0.5 * (r % 2)) * 2 * math.pi / count
            out = radius + rng.uniform(-0.08, 0.1)
            g.box((math.cos(a) * out, math.sin(a) * out, z0 + (r + 0.5) * height), (0.9, width - 0.12, height - 0.12), rng.choice(WALL), turned(a), 0.16)


def cone_roof(g, z0, radius, height, colours, rows, around):
    """A round roof with a slight flare, covered in overlapping rounded tiles."""

    def point(t, a, lift=0.0):
        r = radius * (1 - t) ** 1.15 + 0.15 + lift
        return Vector((math.cos(a) * r, math.sin(a) * r, z0 + height * t + lift * 0.5))

    core = 20
    profile = [(t / 6) for t in range(7)]
    verts = [point(t, 2 * math.pi * i / core, -0.3) for t in profile for i in range(core)]
    faces = [(k * core + i, k * core + (i + 1) % core, (k + 1) * core + (i + 1) % core, (k + 1) * core + i) for k in range(6) for i in range(core)]
    faces += [tuple(range(core - 1, -1, -1)), tuple(range(6 * core, 7 * core))]
    g.add(verts, faces, colours[0])
    for r in range(rows):
        t0, t1 = r / rows, min(1.0, (r + 1.35) / rows)
        count = max(8, round(around * (1 - t0)))
        for i in range(count):
            a0 = (i + 0.5 * (r % 2)) * 2 * math.pi / count
            step = 2 * math.pi / count * 0.94
            outline = [(t0 + 0.012, a0), (t0, a0 + step * 0.25), (t0, a0 + step * 0.75), (t0 + 0.012, a0 + step), (t1, a0 + step), (t1, a0)]
            lift = [0.32, 0.36, 0.36, 0.32, 0.05, 0.05]
            verts = [point(t, a, l) for (t, a), l in zip(outline, lift)] + [point(t, a, l - 0.22) for (t, a), l in zip(outline, lift)]
            faces = [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(k, (k + 1) % 6, (k + 1) % 6 + 6, k + 6) for k in range(6)]
            g.add(verts, faces, rng.choice(colours))


def arrow_window(body, glow, angle, radius, z, w=1.6, h=3.6):
    m = turned(angle)

    def at(dx, dy, dz):
        return m @ Vector((radius + dx, dy, 0)) + Vector((0, 0, z + dz))

    glow.box(at(0.45, 0, 0), (0.3, w, h), GLOW, m)
    for side in (-1, 1):
        body.box(at(0.55, side * (w / 2 + 0.3), 0), (0.6, 0.55, h + 0.9), CAP[1], m, 0.1)
    for dz in (h / 2 + 0.4, -h / 2 - 0.4):
        body.box(at(0.65, 0, dz), (0.8, w + 1.5, 0.6), CAP[0], m, 0.12)
    body.box(at(0.65, 0, 0), (0.15, 0.18, h), TIMBER_DARK, m)


def wall():
    """24 studs of city wall, running along X."""
    body = Group("Wall_Body")
    body.box((0, 0, 12), (24, 5.6, 24), CORE, bevel=0.0)
    for y in (-3.1, 3.1):
        courses(body, -12, 12, y, 0, 24, 0.9)
    body.box((0, 0, 24.6), (24, 8.8, 1.2), CAP[0], bevel=0.25)
    for i in range(8):
        for y in (-4.1, 4.1):
            body.box((-10.5 + i * 3, y, 23.6), (1.0, 0.9, 1.0), CAP[1], bevel=0.2)
    for i in range(4):
        x = -9 + i * 6
        for y in (-3.5, 3.5):
            body.box((x, y, 26.8), (3.4, 1.7, 3.2), rng.choice(WALL), bevel=0.3)
            body.box((x, y, 28.65), (3.9, 2.2, 0.55), CAP[1], bevel=0.18)
    return [body]


def wall_tower():
    body, roof, glow = Group("WallTower_Body"), Group("WallTower_Roof"), Group("WallTower_Glow")
    tube(body, -1, 40, 9.3, 9.3, CORE, 24)
    ring_courses(body, 9.6, 0, 37, 18, 2.45)
    tube(body, 0, 2.6, 10.8, 10.2, CAP[0], 24)
    for i in range(18):
        a = i * 2 * math.pi / 18
        body.box((math.cos(a) * 10.2, math.sin(a) * 10.2, 36.6), (1.5, 1.1, 1.8), CAP[1], turned(a), 0.25)
    tube(body, 37.4, 39, 11.4, 11.4, CAP[0], 28)
    for i in range(12):
        a = i * 2 * math.pi / 12
        body.box((math.cos(a) * 10.6, math.sin(a) * 10.6, 40.4), (1.5, 3.2, 2.8), rng.choice(WALL), turned(a), 0.28)
    tube(body, 39, 43, 8.4, 8.4, WALL[2], 24)
    for k, z in enumerate((14, 27)):
        for i in range(4):
            arrow_window(body, glow, i * math.pi / 2 + k * math.pi / 4, 9.7, z)
    cone_roof(roof, 42.6, 11.8, 17, BLUE, 11, 34)
    tube(roof, 59, 63, 0.3, 0.16, METAL, 8)
    roof.blob((0, 0, 59.6), 0.85, GOLD)
    roof.blob((0, 0, 63.1), 0.45, GOLD)
    roof.add([(0.2, 0, 62.6), (4.4, 0, 61.7), (0.2, 0, 60.8), (0.2, 0.14, 62.6), (4.4, 0.14, 61.7), (0.2, 0.14, 60.8)],
             [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], hexc("B4503F"))
    return [body, roof, glow]


def gate():
    """The arch and guard room between two wall towers: 30 wide, opening 24 wide and 22 high."""
    body, roof, glow = Group("Gate_Body"), Group("Gate_Roof"), Group("Gate_Glow")

    def opening(z):
        if z < 14:
            return 12.0
        return 12.0 * math.sqrt(max(0.0, 1 - ((z - 14) / 8.2) ** 2))

    for y in (-5.0, 5.0):
        courses(body, -15, 15, y, 0, 34, 1.0, cut=opening)
        for i in range(17):
            a = math.pi * i / 16
            x, z = math.cos(a) * 12.5, 14 + math.sin(a) * 8.7
            tilt = math.atan2(math.cos(a) * 12.5 / 8.7 ** 2 * 8.7, math.sin(a) * 8.7 / 12.5 * 1.0) if i not in (0, 16) else (math.pi / 2 if i == 0 else -math.pi / 2)
            body.box((x, y * 1.08, z), (2.2, 1.3, 2.0), CAP[1] if i != 8 else CAP[0], Matrix.Rotation(tilt, 3, "Y"), 0.22)
        body.box((0, y * 1.14, 22.9), (2.4, 1.2, 3.0), GOLD, bevel=0.35)
    for x0, x1 in ((-12, -6), (-6, 0), (0, 6), (6, 12)):
        body.box(((x0 + x1) / 2, 0, 28.2), (6, 9, 11.6), CORE, bevel=0.0)
    # raised portcullis
    for i in range(11):
        x = -10 + i * 2
        top = 14 + 8.2 * math.sqrt(max(0.0, 1 - (x / 12) ** 2))
        body.box((x, 0, (top + 16.5) / 2), (0.4, 0.4, max(0.6, top - 16.5 + 0.6)), METAL)
        body.add([(x - 0.35, -0.2, 16.6), (x + 0.35, -0.2, 16.6), (x, 0, 15.3), (x, 0.3, 16.6)], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)], METAL)
    body.box((0, 0, 18.2), (20.4, 0.4, 0.45), METAL)
    body.box((0, 0, 34.6), (31, 12.4, 1.2), CAP[0], bevel=0.25)
    # guard room under a tiled gable
    body.box((0, 0, 38), (28, 10, 5.6), hexc("F6E6C8"), bevel=0.15)
    for y in (-5.05, 5.05):
        for x in (-13.8, -6.9, 0, 6.9, 13.8):
            body.box((x, y, 38), (0.8, 0.5, 5.6), TIMBER)
        for z in (35.5, 40.5):
            body.box((0, y, z), (28.4, 0.55, 0.7), TIMBER)
        for x in (-10.3, -3.4, 3.4, 10.3):
            glow.box((x, y * 1.01, 38.1), (2.4, 0.3, 3.0), GLOW)
            body.box((x, y * 1.05, 38.1), (0.2, 0.15, 3.0), TIMBER_DARK)
            body.box((x, y * 1.05, 38.1), (2.4, 0.15, 0.2), TIMBER_DARK)
    ridge, eave, half = 49.0, 40.6, 7.4
    for side in (-1, 1):
        roof.add([(-15, side * half, eave), (15, side * half, eave), (15, 0, ridge), (-15, 0, ridge), (-15, side * half, eave - 0.6), (15, side * half, eave - 0.6), (15, 0, ridge - 0.6), (-15, 0, ridge - 0.6)],
                 [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], BLUE[2])
        slope = Vector((0, -side * half, ridge - eave)).normalized()
        normal = Vector((0, side * (ridge - eave), half)).normalized()
        for r in range(6):
            x = -15.0 - (1.1 if r % 2 else 0)
            while x < 14.9:
                a, b = max(x, -15), min(x + 2.2, 15)
                x += 2.2
                if b - a < 0.4:
                    continue
                base = Vector(((a + b) / 2, side * half, eave)) + slope * (r * 1.85)
                w = (b - a) / 2 - 0.05

                def p(sx, along, off):
                    return base + Vector((sx, 0, 0)) + slope * along + normal * off

                outline = [(-w, 0.4), (-w * 0.55, 0), (w * 0.55, 0), (w, 0.4), (w, 2.2), (-w, 2.2)]
                lift = [0.32, 0.36, 0.36, 0.32, 0.05, 0.05]
                verts = [p(sx, al, l) for (sx, al), l in zip(outline, lift)] + [p(sx, al, l - 0.2) for (sx, al), l in zip(outline, lift)]
                faces = [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(k, (k + 1) % 6, (k + 1) % 6 + 6, k + 6) for k in range(6)]
                roof.add(verts, faces, rng.choice(BLUE))
    for i in range(14):
        roof.box((-14 + i * 2.15, 0, ridge + 0.2), (2.05, 1.0, 0.6), BLUE[2], bevel=0.2)
    for x in (-14.2, 14.2):
        body.add([(x - 0.3, -5, 40.6), (x - 0.3, 5, 40.6), (x - 0.3, 0, 46.4), (x + 0.3, -5, 40.6), (x + 0.3, 5, 40.6), (x + 0.3, 0, 46.4)],
                 [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], hexc("F6E6C8"))
        roof.blob((x * 1.05, 0, ridge + 1.0), 0.6, GOLD)
    return [body, roof, glow]


def watchtower():
    """Timber lookout: deck at 28, ladder up the front."""
    body, roof, glow = Group("Watch_Body"), Group("Watch_Roof"), Group("Watch_Glow")
    for x in (-1, 1):
        for y in (-1, 1):
            body.box((x * 6.0, y * 6.0, 0.8), (2.6, 2.6, 1.6), WALL[1], bevel=0.35)
            body.beam((x * 6.0, y * 6.0, 1.4), (x * 5.0, y * 5.0, 28), 1.3, 1.3, TIMBER, (x, 0, 0), 0.2)
    for z0, z1 in ((3, 14), (14, 26)):
        def at(z):
            return 6.0 - (z - 1.4) / 26.6

        for s in (-1, 1):
            body.beam((-at(z0), s * at(z0), z0), (at(z1), s * at(z1), z1), 0.55, 0.45, TIMBER_DARK, (0, s, 0))
            body.beam((at(z0), s * at(z0), z0), (-at(z1), s * at(z1), z1), 0.55, 0.45, TIMBER_DARK, (0, s, 0))
            body.beam((s * at(z0), -at(z0), z0), (s * at(z1), at(z1), z1), 0.55, 0.45, TIMBER_DARK, (s, 0, 0))
            body.beam((-at(z1), s * at(z1), z1), (at(z1), s * at(z1), z1), 0.7, 0.6, TIMBER, (0, s, 0))
            body.beam((s * at(z1), -at(z1), z1), (s * at(z1), at(z1), z1), 0.7, 0.6, TIMBER, (s, 0, 0))
    for i in range(12):
        body.box((-6.9 + i * 1.255, 0, 28), (1.17, 15, 0.8), DOOR, bevel=0.12)
    for s in (-1, 1):
        for k in range(7):
            u = -7 + k * 14 / 6
            body.box((s * 7.1, u, 30.2), (0.45, 0.45, 3.6), TIMBER, bevel=0.08)
            if s > 0 or abs(u) > 2:
                body.box((u, s * 7.1, 30.2), (0.45, 0.45, 3.6), TIMBER, bevel=0.08)
        body.box((s * 7.1, 0, 32.1), (0.7, 14.8, 0.5), TIMBER_DARK, bevel=0.1)
        for x in (-4.7, 4.7) if s < 0 else (0,):
            body.box((x, s * 7.1, 32.1), (5.4 if s < 0 else 14.8, 0.7, 0.5), TIMBER_DARK, bevel=0.1)
        for y in (-5.2, 5.2):
            body.box((s * 5.2, y, 35), (0.7, 0.7, 13.6), TIMBER, bevel=0.12)
    # ladder
    for x in (-1.4, 1.4):
        body.box((x, -7.9, 14.8), (0.4, 0.4, 29.6), TIMBER_DARK, bevel=0.08)
    for k in range(20):
        body.box((0, -7.9, 1.2 + k * 1.4), (2.8, 0.3, 0.3), DOOR)
    # pyramid roof in shingle rows
    half, eave, peak = 8.6, 41.0, 50.0
    for side in range(4):
        m = turned(side * math.pi / 2)
        roof.add([m @ Vector(v) for v in ((-half, -half, eave), (half, -half, eave), (0, 0, peak), (-half + 0.6, -half + 0.6, eave - 0.5), (half - 0.6, -half + 0.6, eave - 0.5), (0, 0, peak - 0.6))],
                 [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], RUST[2])
        for r in range(6):
            t0, t1 = r / 6, min(1.0, (r + 1.35) / 6)
            w0, w1 = half * (1 - t0), half * (1 - t1)
            count = max(1, round(w0 * 2 / 2.1))
            for i in range(count):
                a0, a1 = -1 + 2 * i / count, -1 + 2 * (i + 0.95) / count
                z0, z1 = eave + (peak - eave) * t0, eave + (peak - eave) * t1
                lo, hi = 0.35, 0.08
                pts = [(a0 * w0, -w0 - lo, z0 + lo), (a1 * w0, -w0 - lo, z0 + lo), (a1 * w1, -w1 - hi, z1 + hi), (a0 * w1, -w1 - hi, z1 + hi)]
                verts = [m @ Vector(v) for v in pts] + [m @ Vector((x, y + 0.15, z - 0.15)) for x, y, z in pts]
                roof.add(verts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], rng.choice(RUST))
    roof.blob((0, 0, peak + 0.6), 0.75, GOLD)
    body.box((0, 0, 40.4), (11.4, 11.4, 0.6), TIMBER_DARK, bevel=0.15)
    glow.box((0, 0, 38.4), (1.2, 1.2, 1.7), GLOW, bevel=0.15)
    body.box((0, 0, 39.7), (0.2, 0.2, 0.9), METAL)
    body.box((0, 0, 39.35), (1.6, 1.6, 0.25), METAL)
    return [body, roof, glow]


def buttress():
    """One rib of the main tower, 236 tall; its back sits at y = 0 and it stands out towards -Y."""
    body = Group("Buttress_Body")
    body.box((0, -2.6, 118), (8, 5.2, 236), WALL[1], bevel=0.0)
    z = 0.0
    while z < 232:
        body.box((0, -5.5, z + 3.8), (6.6 + rng.uniform(-0.2, 0.2), 1.0, 7.4), rng.choice(WALL), bevel=0.35)
        for x in (-3.9, 3.9):
            body.box((x, -4.6, z + 3.8), (1.4, 1.6, 7.4 if int(z / 7.8) % 2 else 6.0), rng.choice(WALL), bevel=0.3)
        z += 7.8
    for z, w, d in ((3, 12, 9), (60, 9.6, 7.6), (120, 9.6, 7.6), (180, 9.6, 7.6), (233, 11, 8.4)):
        body.box((0, -d / 2, z), (w, d, 3.2), CAP[0], bevel=0.7)
        body.box((0, -d / 2, z + 2.2), (w - 1.6, d - 0.9, 1.2), CAP[1], bevel=0.35)
    return [body]


def tower_window():
    body, glow = Group("Window_Body"), Group("Window_Glow")
    w, spring = 2.6, 4.0
    pts = [(-w, -8), (w, -8), (w, spring)] + [(w * math.cos(math.pi * i / 10), spring + w * math.sin(math.pi * i / 10) * 1.5) for i in range(1, 10)] + [(-w, spring)]
    glow.prism(pts, -0.6, 0.2, GLOW)
    for side in (-1, 1):
        for k in range(6):
            body.box((side * (w + 0.8), -0.7, -7 + k * 2.2), (1.4, 1.6, 2.05), rng.choice(WALL), bevel=0.25)
    for i in range(9):
        a = math.pi * i / 8
        body.box((math.cos(a) * (w + 0.8), -0.7, spring + math.sin(a) * (w * 1.5 + 0.8)), (1.6, 1.6, 1.7), rng.choice(CAP), Matrix.Rotation(math.pi / 2 - a, 3, "Y"), 0.25)
    body.box((0, -1.2, -8.8), (8.2, 2.6, 1.4), CAP[0], bevel=0.3)
    body.box((0, -0.75, -1), (0.3, 0.3, 14), TIMBER_DARK)
    for z in (-3, 3):
        body.box((0, -0.75, z), (w * 2, 0.3, 0.3), TIMBER_DARK)
    return [body, glow]


def band():
    """The ledge round the main tower, 100 studs across; the builder scales it to each tier."""
    body = Group("Band_Body")
    for z0, z1, r, colour in ((0, 2.2, 51.6, CAP[1]), (2.2, 8.5, 53.2, CAP[0]), (8.5, 10.5, 54.4, CAP[1])):
        tube(body, z0, z1, r - 0.8, r, colour, 96)
    for i in range(64):
        a = i * 2 * math.pi / 64
        body.box((math.cos(a) * 51, math.sin(a) * 51, -1.4), (2.6, 2.0, 3.6), CAP[0], turned(a), 0.45)
        body.box((math.cos(a) * 53.6, math.sin(a) * 53.6, 11.6), (1.8, 2.8, 2.4), rng.choice(WALL), turned(a), 0.4)
    return [body]


def great_doors():
    """The sealed doors at the foot of the tower: 44 wide, 62 to the crown."""
    body, glow = Group("Doors_Body"), Group("Doors_Glow")
    half, spring = 20.0, 36.0

    def leaf(x0, x1):
        pts = [(x0, 0), (x1, 0)]
        for i in range(9):
            x = x1 + (x0 - x1) * i / 8
            pts.append((x, spring + 22 * math.sqrt(max(0.0, 1 - (x / half) ** 2))))
        body.prism(pts, -1.0, 1.0, hexc("4A3566"))

    leaf(-half, -0.25)
    leaf(0.25, half)
    for side in (-1, 1):
        for x in (4, 9, 14):
            top = spring + 22 * math.sqrt(1 - (x / half) ** 2)
            body.box((side * x, -1.15, top / 2), (0.5, 0.4, top - 1), METAL)
        for z in (8, 22, 36):
            body.box((side * 10, -1.35, z), (19, 0.6, 1.8), METAL, bevel=0.3)
            for k in range(6):
                body.blob((side * (2 + k * 3.2), -1.8, z), 0.55, GOLD)
        body.blob((side * 3.0, -2.0, 26), 1.5, GOLD)
        for k in range(8):
            body.box((side * 23, -1.5, 2.25 + k * 4.5), (6.2, 5.5, 4.3), rng.choice(WALL), bevel=0.6)
        body.box((side * 23, -1.5, 37.2), (7.6, 6.6, 2.4), CAP[0], bevel=0.5)
    for i in range(19):
        a = math.pi * i / 18
        body.box((math.cos(a) * 23, -1.5, spring + math.sin(a) * 25), (4.6, 5.5, 4.4), rng.choice(WALL), Matrix.Rotation(math.pi / 2 - a, 3, "Y"), 0.6)
    body.box((0, -4.6, 61.5), (5.4, 1.4, 6.4), GOLD, bevel=0.9)
    # the seal
    for i in range(24):
        a = i * 2 * math.pi / 24
        glow.box((math.cos(a) * 7, -1.25, 36 + math.sin(a) * 7), (1.9, 0.3, 0.55), hexc("8CD6FF"), Matrix.Rotation(math.pi / 2 - a, 3, "Y"))
    for a in (0, math.pi / 3, -math.pi / 3):
        glow.box((0, -1.25, 36), (0.5, 0.3, 13), hexc("8CD6FF"), Matrix.Rotation(a, 3, "Y"))
    return [body, glow]


assets = [wall(), wall_tower(), gate(), watchtower(), buttress(), tower_window(), band(), great_doors()]

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit")
if not coll:
    coll = bpy.data.collections.new("fae_kit")
    bpy.context.scene.collection.children.link(coll)

total = {}
for i, groups in enumerate(assets):
    for group in groups:
        obj = group.build(coll)
        obj.location = ((i % 4) * 130, (i // 4) * 130, 0)
        obj.data.calc_loop_triangles()
        total[obj.name] = len(obj.data.loop_triangles)
print(total)
