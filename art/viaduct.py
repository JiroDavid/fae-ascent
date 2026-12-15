"""The high road over the gorge: a masonry viaduct of arched bays on tapering piers, a gate tower at each end.
Bays are 60 long on Blender Y (Roblox Z), deck top at z 0, 28 wide. Piers hang from their own top and are scaled in height."""
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())

VSTONE = tints("C9C2B2", "BDB6A5", "D4CDBC", "B2AB9B", "C2BAA6")
VDARK = tints("8C8679", "7E786C")
PAVE = hexc("7B766E")
VROOF = tints("4F6A9A", "5C79AB", "465F8C")
LAMP = hexc("FFD592")
SPAN = 60.0
R = 22.0
SPRING = -30.0


def volume(verts, faces):
    total = 0.0
    for f in faces:
        for k in range(1, len(f) - 1):
            a, b, c = (Vector(verts[f[0]]), Vector(verts[f[k]]), Vector(verts[f[k + 1]]))
            total += a.dot(b.cross(c))
    return total / 6


def prism(a, g, profile, x0, x1, colour):
    """Extrude a (y, z) outline across x0..x1, faces turned outward."""
    k = len(profile)
    verts = [(x1, y, z) for y, z in profile] + [(x0, y, z) for y, z in profile]
    faces = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
    if volume(verts, faces) < 0:
        faces = [tuple(reversed(f)) for f in faces]
    a.add(g, HERE, verts, faces, colour)


def bay():
    a = City("ViaBay", 256)
    g = a.stonework
    n = 16
    arc = [(math.cos(PI * i / n) * R, SPRING + math.sin(PI * i / n) * R) for i in range(n + 1)]
    for i in range(n):
        (y0, z0), (y1, z1) = arc[i], arc[i + 1]
        prism(a, g, [(y0, z0), (y1, z1), (y1, -5.9), (y0, -5.9)], -12, 12, VSTONE[i % 5])
    for s in (-1, 1):
        prism(a, g, [(s * R, SPRING), (s * SPAN / 2, SPRING), (s * SPAN / 2, -5.9), (s * R, -5.9)], -12, 12, VSTONE[2])
        # quoins up the corner of each pier head
        for k in range(5):
            a.box(g, HERE, (s * 12.4, s * (SPAN / 2 - 0.1), SPRING + 2.4 + k * 4.8), (1.2, 3.6, 2.2), VSTONE[(k + 1) % 5], 0.15)
            a.box(g, HERE, (-s * 12.4, s * (SPAN / 2 - 0.1), SPRING + 2.4 + k * 4.8), (1.2, 3.6, 2.2), VSTONE[(k + 3) % 5], 0.15)
    # a ring of voussoirs round the arch on both faces
    for i in range(n * 2):
        t = PI * (i + 0.5) / (n * 2)
        for sx in (-1, 1):
            a.box(g, HERE, (sx * 12.5, math.cos(t) * (R + 1.2), SPRING + math.sin(t) * (R + 1.2)), (1.2, 2.7, 2.9), VDARK[i % 2] if i % 3 == 0 else VSTONE[i % 5], 0.15, tilt=Matrix.Rotation(t + PI / 2, 3, "X"))
    # deck, cornice under it, paving, kerbs
    a.box(g, HERE, (0, 0, -3), (28, SPAN, 6), VSTONE[0], 0.2)
    a.box(g, HERE, (0, 0, -6.4), (29.4, SPAN - 0.2, 0.9), VDARK[0], 0.2)
    a.box(g, HERE, (0, 0, 0.1), (21.6, SPAN - 0.1, 0.5), PAVE, 0.1)
    for sx in (-1, 1):
        a.box(g, HERE, (sx * 13.1, 0, 1.9), (1.8, SPAN - 0.1, 3.6), VSTONE[1], 0.15)
        a.box(g, HERE, (sx * 13.1, 0, 4.0), (2.8, SPAN - 0.1, 0.8), VSTONE[2], 0.15)
        for k in range(5):
            a.box(g, HERE, (sx * 12.15, -24 + k * 12, 2.0), (0.3, 8, 2.0), VDARK[1], 0.1)
        # a pillar with a lantern in the middle of every bay
        a.box(g, HERE, (sx * 13.1, 0, 4.6), (3.2, 3.2, 8.4), VSTONE[3], 0.3)
        a.box(g, HERE, (sx * 13.1, 0, 9.4), (3.8, 3.8, 1.0), VDARK[0], 0.2)
        a.box(a.glow, HERE, (sx * 13.1, 0, 10.8), (1.8, 1.8, 2.0), LAMP, 0.2)
        a.box(g, HERE, (sx * 13.1, 0, 12.3), (3.0, 3.0, 1.0), VDARK[1], 0.2)
    a.solid(HERE, (0, 0, -3), (28, SPAN, 6))
    for sx in (-1, 1):
        a.solid(HERE, (sx * 13.1, 0, 2.6), (2.8, SPAN, 5.2))
    return a


def pier():
    """Origin at the top of the shaft; 100 deep, with a footing."""
    a = City("ViaPier", 256)
    g = a.stonework
    courses = 25
    for k in range(courses):
        z = -2 - k * 4
        t = k / (courses - 1)
        wy, wx = 16 + 7 * t, 22 + 3 * t
        cut = rng.uniform(-3, 3)
        a.box(g, HERE, (-wx / 4 + cut / 2, 0, z), (wx / 2 + cut - 0.2, wy, 3.8), VSTONE[k % 5], 0.2)
        a.box(g, HERE, (wx / 4 + cut / 2, 0, z), (wx / 2 - cut - 0.2, wy, 3.8), VSTONE[(k + 2) % 5], 0.2)
        if k % 6 == 5:
            a.box(g, HERE, (0, 0, z - 1.8), (wx + 1.2, wy + 1.2, 0.8), VDARK[k % 2], 0.2)
    a.box(g, HERE, (0, 0, -103), (34, 30, 6), VDARK[0], 0.3)
    a.solid(HERE, (0, 0, -52), (23, 18, 104))
    return a


def gate():
    """Two towers and a lintel across the road, opening 31 wide and 20 high. Towers run 40 down into the cliff."""
    a = City("ViaGate", 256)
    g = a.stonework
    for s in (-1, 1):
        cx = s * 22.0
        for k in range(15):
            z = -40 + k * 5 + 2.5
            a.box(g, HERE, (cx, 0, z), (13.2 - (k > 12) * 0.0, 13.2, 4.8), VSTONE[(k + (s > 0)) % 5], 0.25)
            if k % 4 == 3:
                a.box(g, HERE, (cx, 0, z + 2.6), (14.2, 14.2, 0.8), VDARK[k % 2], 0.2)
        a.box(g, HERE, (cx, 0, 34.5), (15.6, 15.6, 2.0), VDARK[0], 0.3)
        for sy in (-1, 1):
            a.box(a.glow, HERE, (cx, sy * 6.7, 14), (2.4, 0.4, 5.6), LAMP, 0.1)
            a.box(g, HERE, (cx, sy * 6.8, 11.2), (3.4, 0.8, 0.8), VDARK[1], 0.1)
            a.box(g, HERE, (cx, sy * 6.8, 17.0), (3.4, 0.8, 0.8), VDARK[1], 0.1)
        a.pyramid(HERE, cx, 0, 35.5, 9.4, 22, VROOF, 8)
        a.solid(HERE, (cx, 0, -3), (13.2, 13.2, 74))
    for i in range(13):
        t = PI * i / 12
        a.box(g, HERE, (math.cos(t) * 8.6 * 1.0, 0, 20 + math.sin(t) * 0.0), (0.1, 0.1, 0.1), VSTONE[0]) if False else None
    a.box(g, HERE, (0, 0, 24.6), (31, 12, 8.8), VSTONE[1], 0.25)
    a.box(g, HERE, (0, 0, 29.5), (31, 13, 1.2), VDARK[0], 0.2)
    for i in range(11):
        a.box(g, HERE, (-12.5 + i * 2.5, 0, 31.0), (1.6, 12.6, 2.0), VSTONE[i % 5], 0.15)
    a.solid(HERE, (0, 0, 24.6), (31, 12, 8.8))
    return a


ASSETS = [bay(), pier(), gate()]
SOLIDS = publish(ASSETS, 160)
