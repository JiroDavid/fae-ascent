"""The citadel's outer ward: curtain walls, round towers, an open gatehouse, a chapel, barracks and a yard."""

DARK = hexc("24222C")
HAY = tints("D8B45A", "C9A04A")


def curtain(a, p, q, h=26):
    """A wall from p to q, going anticlockwise so its outer face is local -Y."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy)
    w = frame((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0, math.atan2(dy, dx))
    a.box(a.stonework, w, (0, 0, h / 2 - 4), (length, 6.4, h + 8), MORTAR)
    for f in (w @ frame(0, -3.3, 0, 0), w @ frame(0, 3.3, 0, PI)):
        a.stones(f, -length / 2, length / 2, -5, h, (), 6.4, 3.0)
    outer = w @ frame(0, -3.3, 0, 0)
    a.box(a.stonework, outer, (0, -0.8, 8), (length, 1.6, 1.2), STONES[2], 0.2)
    for i in range(int(length / 3.6)):
        x = -length / 2 + (i + 0.5) * length / int(length / 3.6)
        a.box(a.stonework, outer, (x, -0.8, h - 1.4), (1.3, 1.8, 1.7), STONES[3], 0.2)
    for i in range(int(length / 15)):
        x = -length / 2 + (i + 0.5) * length / int(length / 15)
        a.box(a.props, outer, (x, -0.45, 15), (0.8, 0.3, 4.6), DARK)
        a.box(a.props, outer, (x, -0.45, 15.6), (2.4, 0.3, 0.8), DARK)
    a.box(a.stonework, w, (0, -0.6, h + 0.4), (length, 8.4, 0.9), STONES[1], 0.15)
    a.crenels(w, (-length / 2, -3.9), (length / 2, -3.9), h + 0.8, 1.8, a.stonework)
    a.solid(w, (0, 0, h / 2), (length, 6.6, h + 1.6))


def drum(a, x, y, r, h, spire, colours=None):
    """A round tower with a flared base, string courses, slit windows and a tiled cone."""
    n = 18
    a.tube(a.stonework, HERE, x, y, -5, h, r - 0.4, r - 0.4, MORTAR, n)
    a.tube(a.stonework, HERE, x, y, -5, 7, r + 2.6, r + 0.2, STONES[3], n)
    for row in range(int((h - 7) / 3)):
        for i in range(n):
            t = (i + 0.5 * (row % 2)) * 2 * PI / n
            a.box(a.stonework, frame(x, y, 0, t), (r - 0.05 + rng.uniform(0, 0.2), 0, 8.5 + row * 3), (0.7, 2 * PI * r / n - 0.2, 2.8), rng.choice(STONES))
    for z in (h * 0.55, h - 0.5):
        a.tube(a.stonework, HERE, x, y, z - 0.6, z + 0.6, r + 1.0, r + 1.0, STONES[2], n)
    for i in range(n):
        t = i * 2 * PI / n
        a.box(a.stonework, frame(x, y, 0, t), (r + 0.8, 0, h - 2.2), (1.4, 1.1, 2.2), STONES[3], 0.15)
    a.tube(a.stonework, HERE, x, y, h, h + 4.4, r + 1.4, r + 1.4, STONES[0], n)
    for i in range(12):
        t = i * 2 * PI / 12
        a.box(a.stonework, frame(x, y, 0, t), (r + 0.8, 0, h + 5.4), (1.4, 2.6, 2.2), STONES[2], 0.2)
    a.cone(HERE, x, y, h + 4.2, r + 0.6, spire, colours or SLATEB, 10, n, False)
    for k, z in enumerate((h * 0.34, h * 0.72)):
        for j in range(4):
            t = j * PI / 2 + k * PI / 4
            a.win(frame(x + math.cos(t) * (r + 0.45), y + math.sin(t) * (r + 0.45), 0, t + PI / 2), 0, z, 1.6, 4.6)
    a.solid(HERE, (x, y, h / 2 + 1), (r * 1.65, r * 1.65, h + 6), True)


def brazier(a, x, y, z=0.0):
    a.tube(a.props, HERE, x, y, z, z + 4, 0.5, 0.35, IRON, 8)
    a.tube(a.props, HERE, x, y, z + 4, z + 5.4, 0.9, 1.8, IRON, 8)
    for i in range(5):
        a.glow.blob(Vector((x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), z + 5.7 + rng.uniform(0, 0.9))), rng.uniform(0.55, 0.9), GLOW, 1.4)


def gatehouse(a, y):
    for sx in (-1, 1):
        drum(a, sx * 20, y, 9.5, 40, 24)
        a.banner(HERE, sx * 20, y - 11.4, 33, 6, 17, RED)
        brazier(a, sx * 13, y - 14)
    a.box(a.stonework, HERE, (0, y, 27), (24, 10, 16), MORTAR)
    a.solid(HERE, (0, y, 27), (24, 10, 16), True)
    for f in (frame(0, y - 5, 0, 0), frame(0, y + 5, 0, PI)):
        a.stones(f, -12, 12, 20, 35, (), 4.6, 2.8)
        for i in range(17):
            t = PI * i / 16
            a.box(a.stonework, f, (math.cos(t) * 11, -0.7, 12 + math.sin(t) * 8), (2.8, 1.8, 2.3), rng.choice(STONES), 0.25, Matrix.Rotation(PI / 2 - t, 3, "Y"))
        for x in (-4.5, 4.5):
            a.win(f, x, 28.5, 2.6, 5.2)
    a.crenels(HERE, (-12, y - 5), (12, y - 5), 35, 1.8, a.stonework)
    a.crenels(HERE, (-12, y + 5), (12, y + 5), 35, 1.8, a.stonework)
    # portcullis drawn up into the arch
    for i in range(-5, 6):
        a.box(a.props, HERE, (i * 1.9, y - 1, 18.6), (0.55, 0.55, 5.4), IRON)
        a.tube(a.props, HERE, i * 1.9, y - 1, 14.6, 16.0, 0.05, 0.55, IRON, 4)
    a.box(a.props, HERE, (0, y - 1, 17.4), (21, 0.6, 0.6), IRON)


def chapel(a, cx, cy):
    """A little stone chapel against the east wall, door facing the yard."""
    w, d, wall = 22, 40, 22
    a.box(a.stonework, HERE, (cx, cy, wall / 2 - 3), (w - 0.5, d - 0.5, wall + 6), MORTAR)
    a.solid(HERE, (cx, cy, wall / 2), (w - 0.4, d, wall), True)
    for key, (f, length) in a.faces(HERE, cx, cy, 0, w, d).items():
        a.stones(f, -length / 2, length / 2, -3, wall, (), 4.6, 2.6)
        if key == "l":
            for x in (-12, 0, 12):
                stained(a, f, x, 6, 4.4, 14, GLASS[1])
        if key == "f":
            a.archdoor(f, 0, 3.2, 7)
            stained(a, f, 0, 13.5, 5, 9, GLASS[2])
    for y in (-14, 0, 14):
        a.box(a.stonework, HERE, (cx - w / 2 - 1.6, cy + y - 6, 9), (3.2, 2.4, 20), STONES[0], 0.3)
        a.box(a.stonework, HERE, (cx - w / 2 - 1.0, cy + y - 6, 20), (2.0, 2.2, 4), STONES[2], 0.25)
    a.roofing(HERE, cx, cy, wall, w, d, 17, SLATEB, "y", 1.8, 0.8, STONES[2])
    a.box(a.stonework, HERE, (cx, cy - d / 2 + 2, wall + 19), (6, 5, 9), STONES[0], 0.3)
    a.tube(a.props, HERE, cx, cy - d / 2 - 0.6, wall + 18, wall + 21, 1.4, 0.7, GOLD, 8)
    a.pyramid(HERE, cx, cy - d / 2 + 2, wall + 23.5, 4.4, 15, SLATEB, 3)


def barracks(a, cx, cy):
    """Stone stables below, half timbered quarters above, door side facing the yard."""
    w, d = 22, 46
    a.box(a.stonework, HERE, (cx, cy, 5), (w - 0.5, d - 0.5, 16), MORTAR)
    a.solid(HERE, (cx, cy, 6), (w - 0.4, d, 12), True)
    for key, (f, length) in a.faces(HERE, cx, cy, 0, w, d).items():
        holes = [(x - 4.6, x + 4.6, 0, 10.6) for x in (-13, 0, 13)] if key == "r" else []
        a.stones(f, -length / 2, length / 2, -3, 12, holes, 4.2, 2.4)
        if key == "r":
            for x in (-13, 0, 13):
                a.archdoor(f, x, 3.4, 6.6)
    a.upper(HERE, cx, cy, 12, w + 2.4, d + 2.4, 10, {"f": "bwwb", "b": "bwwb", "l": "xwwwwx", "r": "xwwwwx"}, PLASTERS[3], None, False, True)
    a.roofing(HERE, cx, cy, 22, w + 2.4, d + 2.4, 15, TERRA, "y", 2.4, 1.2)
    a.gable_front(HERE, cx, cy - (d + 2.4) / 2, 22, w, 15)
    a.stack(HERE, cx, cy + 12, 28, 46, 3.4)


def yard(a):
    a.tube(a.stonework, HERE, -34, -72, -1, 4, 6, 6, STONES[0], 12)
    a.tube(a.stonework, HERE, -34, -72, 4, 4.8, 6.6, 6.6, STONES[2], 12)
    a.tube(a.props, HERE, -34, -72, 4.6, 4.9, 5.0, 5.0, hexc("4E9AC8"), 12)
    a.solid(HERE, (-34, -72, 2.4), (11, 11, 4.8))
    for s in (-1, 1):
        a.box(a.body, HERE, (-34 + s * 6, -72, 6), (0.9, 0.9, 12), OAK)
    a.roofing(HERE, -34, -72, 12, 13, 9, 5, TERRA, "x", 1.2, 0.8, PLASTERS[0], False)
    for x in (26, 36, 46):
        a.box(a.props, HERE, (x, -70, 3), (0.8, 0.8, 6), OAK)
        a.box(a.props, HERE, (x, -70, 4.4), (4.6, 0.7, 0.7), OAK)
        a.tube(a.props, HERE, x, -70, 3, 5.6, 1.1, 1.3, HAY[0], 8)
        a.props.blob(Vector((x, -70, 6.9)), 1.2, HAY[1], 1.0)
        a.solid(HERE, (x, -70, 3), (2.4, 2.4, 6.4))
    for x, y in ((58, -86), (64, -86), (61, -80), (-58, -86), (-64, -82)):
        a.tube(a.props, frame(x, y, 0, 0), 0, 0, 0, 3.6, 2.8, 2.6, HAY[1], 10)
        a.solid(HERE, (x, y, 1.8), (5, 5, 3.6))
    for x, y, s in ((-70, -86, 3.6), (-70, -81.6, 3.0), (-66, -90, 2.8), (72, -74, 3.4)):
        a.crate(HERE, x, y, s)
    for x, y in ((72, -68), (72, -64.4), (-72, -70), (-55, -90), (30, -90)):
        a.barrel(HERE, x, y, 1.7, 3.8)
    for x in (-12, 12):
        for y in (-52, -82):
            brazier(a, x, y)
    # flagged path from the gate to the keep
    for row in range(16):
        for col in range(-2, 3):
            a.box(a.stonework, HERE, (col * 4.4 + (2 if row % 2 else 0), -96 + row * 3.4, -0.2), (4.2, 3.2, 0.7), rng.choice(STONES), 0.12)


def ward(a):
    e, front, back = 86, -100, 72
    for p, q in (((-e, front), (-28, front)), ((28, front), (e, front)), ((e, front), (e, back)), ((e, back), (-e, back)), ((-e, back), (-e, front))):
        curtain(a, p, q)
    for x, y, r, h, spire in ((-e, front, 12.5, 46, 30), (e, front, 12.5, 46, 30), (-e, back, 11, 54, 36), (e, back, 11, 54, 36)):
        drum(a, x, y, r, h, spire)
    for x, y in ((-e, -14), (e, -14), (-30, back), (30, back)):
        drum(a, x, y, 7.5, 36, 20)
    gatehouse(a, front)
    chapel(a, 68, 22)
    barracks(a, -68, 22)
    yard(a)
    for s in (-1, 1):
        a.outer_stair(HERE, s * 79.5, -80, -46, 26, 5.6)


def keep_windows(a):
    """Rows of lit windows across the blank faces of the inner keep."""
    for cx, cy, w, d, rows in ((0, 14, 44, 38, (14, 34, 54)), (-33, 14, 20, 28, (12, 34)), (33, 14, 20, 28, (12, 34)),
                               (-32, -30, 24, 24, (10,)), (32, -30, 24, 24, (10,)), (0, 16, 26, 24, (84,))):
        for key, (f, length) in a.faces(HERE, cx, cy, 0, w, d).items():
            for z in rows:
                for x in (-length * 0.28, length * 0.28):
                    a.win(f, x, z, 2.8, 5.6)
