"""Harbour and square: piers, cranes, warehouses, ships, the striped light, the clock tower, cloisters, graves."""

HULL = tints("6E4630", "7C5238", "5E3A28")
SAIL = hexc("F3EBD8")


def pier():
    a = City("PierSeg", 256)
    a.box(a.body, HERE, (0, 0, -0.5), (13, 32, 0.6), OAK)
    for i in range(14):
        a.box(a.props, HERE, (rng.uniform(-0.2, 0.2), -14.9 + i * 2.3, 0.05), (14, 2.1, 0.55), rng.choice([LIGHTWOOD, OAK2]))
    for sx in (-6.4, 6.4):
        for y in (-14, -4, 6, 15):
            a.tube(a.body, HERE, sx, y, -18, 1.8, 0.9, 0.8, OAK, 8)
    for y in (-10, 10):
        a.tube(a.props, HERE, 5.6, y, 0.4, 2.0, 0.7, 0.7, IRON, 8)
    a.solid(HERE, (0, 0, -0.4), (14, 32, 1.4))
    return a


def crane():
    a = City("Crane", 512)
    a.box(a.stonework, HERE, (0, 0, 1), (14, 14, 6), STONES[1], 0.4)
    a.solid(HERE, (0, 0, 2), (14, 14, 4))
    for sx in (-4, 4):
        for sy in (-4, 4):
            a.beam(HERE, (sx, sy, 4), (sx * 0.35, sy * 0.35, 30), 1.2, 1.2, OAK, (1, 0, 0))
    a.box(a.body, HERE, (0, 0, 31), (6, 6, 2), OAK2, 0.3)
    a.beam(HERE, (0, 4, 30), (0, -20, 40), 1.4, 1.4, OAK, (1, 0, 0))
    a.beam(HERE, (0, 0, 38), (0, -20, 40), 0.3, 0.3, IRON, (1, 0, 0), a.props)
    a.box(a.body, HERE, (0, 0, 35), (1.4, 1.4, 8), OAK)
    a.box(a.props, HERE, (0, -20, 28), (0.25, 0.25, 24), IRON)
    a.crate(HERE, 0, -20, 4.6, 12)
    a.tube(a.props, HERE @ frame(-4.6, 0, 9, 0) @ Matrix.Rotation(PI / 2, 4, "Y"), 0, 0, -0.6, 0.6, 5, 5, LIGHTWOOD, 14)
    a.roofing(HERE, 0, 0, 33, 9, 9, 6, TERRA, "x", 1.4, 0.8, OAK2, False)
    return a


def warehouse():
    a = City("Warehouse", 512)
    w, d = 36, 26
    a.box(a.stonework, HERE, (0, 0, 2), (w, d, 8), MORTAR)
    for key, (f, length) in a.faces(HERE, 0, 0, 0, w, d).items():
        a.stones(f, -length / 2, length / 2, -2, 6, (), 5, 2.4)
    a.box(a.body, HERE, (0, 0, 12), (w - 0.8, d - 0.8, 12), LIGHTWOOD)
    for key, (f, length) in a.faces(HERE, 0, 0, 6, w - 0.8, d - 0.8).items():
        for i in range(int(length / 3) + 1):
            a.box(a.body, f, (-length / 2 + i * length / int(length / 3), -0.15, 6), (0.45, 0.35, 12), OAK2)
        a.box(a.body, f, (0, -0.25, 11.6), (length + 0.6, 0.6, 0.8), OAK)
    f = frame(0, -d / 2, 0)
    for x in (-8, 8):
        a.box(a.body, f, (x, -0.5, 5.5), (9, 0.6, 11), OAK)
        a.beam(f, (x - 4, -0.9, 0.5), (x + 4, -0.9, 10.5), 0.6, 0.3, OAK2)
        a.beam(f, (x + 4, -0.9, 0.5), (x - 4, -0.9, 10.5), 0.6, 0.3, OAK2)
    a.gable(frame(0, 0, 0, PI / 2), 0, 0, 18, d, w, 14, TERRA, 2.0, 1.4, LIGHTWOOD, 4.0, True)
    a.beam(HERE, (0, -d / 2, 27), (0, -d / 2 - 6, 27), 0.9, 0.9, OAK, (1, 0, 0))
    a.box(a.props, HERE, (0, -d / 2 - 5.4, 22), (0.2, 0.2, 10), IRON)
    a.crate(HERE, 0, -d / 2 - 5.4, 3, 14)
    for x, y in ((-20, -10), (-20, -6), (20, 4), (21, -8)):
        a.barrel(HERE, x, y, 1.7, 3.8)
    a.crate(HERE, 14, -d / 2 - 3, 3.4)
    a.solid(HERE, (0, 0, 9), (w, d, 18), True)
    return a


def hull(a, length, beam, depth):
    """A planked hull along Y, bow to -Y, waterline at z = 0."""
    n = 16
    sections = []
    for i in range(n + 1):
        t = i / n
        y = -length / 2 + t * length
        half = beam / 2 * max(0.04, math.sin(PI * min(1.0, 0.1 + t * 0.78)) ** 0.7)
        sheer = depth * 0.55 + depth * 0.5 * (2 * t - 1) ** 2
        keel = -depth * 0.55 * (1 - (2 * t - 1) ** 4 * 0.6)
        sections.append([(-half, y, sheer), (-half * 0.92, y, 0.2), (-half * 0.5, y, keel), (half * 0.5, y, keel), (half * 0.92, y, 0.2), (half, y, sheer)])
    for i in range(n):
        for k in range(5):
            colour = HULL[k % 3] if k not in (0, 4) else hexc("8E3B33")
            a.add(a.body, HERE, [sections[i][k], sections[i][k + 1], sections[i + 1][k + 1], sections[i + 1][k]], [(0, 1, 2, 3)], colour)
        a.add(a.body, HERE, [(sections[i][0][0], sections[i][0][1], depth * 0.5), (sections[i][5][0], sections[i][5][1], depth * 0.5),
                             (sections[i + 1][5][0], sections[i + 1][5][1], depth * 0.5), (sections[i + 1][0][0], sections[i + 1][0][1], depth * 0.5)],
              [(0, 1, 2, 3)], LIGHTWOOD)
        for k in (0, 5):
            a.beam(HERE, sections[i][k], sections[i + 1][k], 0.7, 0.7, OAK, (1, 0, 0))
    a.add(a.body, HERE, sections[-1], [tuple(range(6))], HULL[1])
    a.add(a.body, HERE, sections[0], [tuple(range(5, -1, -1))], HULL[1])
    a.solid(HERE, (0, 0, depth * 0.25), (beam * 0.8, length * 0.86, depth * 0.5))


def mast(a, y, height, spread, sails=2):
    a.tube(a.body, HERE, 0, y, 0, height, 0.9, 0.4, OAK, 8)
    for k in range(sails):
        z = height * (0.86 - k * 0.34)
        w, h = spread * (0.7 + k * 0.3), height * 0.27
        a.beam(HERE, (-w / 2 - 0.6, y - 0.8, z), (w / 2 + 0.6, y - 0.8, z), 0.5, 0.5, OAK2)
        for j in range(6):
            x0, x1 = -w / 2 + j * w / 6, -w / 2 + (j + 1) * w / 6
            b0, b1 = math.sin(PI * j / 6) * 3.2, math.sin(PI * (j + 1) / 6) * 3.2
            a.add(a.props, HERE, [(x0, y - 0.9, z), (x1, y - 0.9, z), (x1, y - 0.9 - b1, z - h), (x0, y - 0.9 - b0, z - h)],
                  [(0, 1, 2, 3)], SAIL if j % 2 == 0 else hexc("E8DCC0"))
    a.add(a.props, HERE, [(0, y, height), (0, y + 7, height - 1.6), (0, y, height - 3.2), (0.25, y, height - 1.6)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (0, 2, 3)], RED)


def galleon():
    a = City("Galleon")
    hull(a, 92, 26, 16)
    for y, h, s in ((-24, 58, 24), (6, 72, 30), (32, 52, 20)):
        mast(a, y, h, s, 3 if h > 60 else 2)
    a.box(a.body, HERE, (0, 34, 12), (19, 20, 9), HULL[1], 0.6)
    for x in (-6, 0, 6):
        a.win(frame(0, 44, 0, PI), x, 13, 2.6, 3.4)
    a.box(a.body, HERE, (0, 34, 17), (21, 22, 0.8), OAK)
    a.beam(HERE, (0, -44, 13), (0, -62, 22), 1.0, 1.0, OAK, (1, 0, 0))
    return a


def sloop():
    a = City("Sloop", 512)
    hull(a, 44, 14, 8)
    mast(a, -2, 36, 17, 2)
    a.crate(HERE, 2.5, 10, 2.8, 4)
    a.barrel(HERE, -3, 12, 1.2, 2.8, 4)
    return a


def rowboat():
    a = City("Rowboat", 256)
    hull(a, 14, 6, 3)
    for y in (-2, 2.5):
        a.box(a.props, HERE, (0, y, 1.9), (5.2, 1.2, 0.3), OAK2)
    for sx in (-1, 1):
        a.beam(HERE, (sx * 1, 0, 2.6), (sx * 7.5, 1.5, 0.6), 0.3, 0.3, LIGHTWOOD, (0, 1, 0), a.props)
    return a


def beacon():
    a = City("Beacon", 512)
    a.tube(a.stonework, HERE, 0, 0, -8, 6, 17, 14, STONES[1], 14)
    for i in range(7):
        r0, r1 = 11 - i * 0.7, 11 - (i + 1) * 0.7
        a.tube(a.body, HERE, 0, 0, 6 + i * 10, 16 + i * 10, r0, r1, hexc("C0443A") if i % 2 == 0 else hexc("F4EEE2"), 16)
    a.tube(a.stonework, HERE, 0, 0, 76, 78, 9, 9, STONES[2], 16)
    for i in range(12):
        t = i * 2 * PI / 12
        a.box(a.props, HERE, (math.cos(t) * 8, math.sin(t) * 8, 80), (0.3, 0.3, 4), IRON)
    a.tube(a.glow, HERE, 0, 0, 78, 86, 4.4, 4.4, GLOW, 12)
    a.cone(HERE, 0, 0, 86, 6.4, 10, tints("B33B32", "C8483C"), 4, 14, False)
    a.box(a.body, HERE, (0, -11.3, 11), (5, 1.4, 9), OAK2)
    for z in (26, 46, 62):
        a.win(frame(0, -11 + z * 0.07, 0, 0), 0, z, 2.2, 3.8)
    a.solid(HERE, (0, 0, 40), (20, 20, 90), True)
    return a


def clock_tower():
    a = City("ClockTower")
    r = 13
    a.box(a.stonework, HERE, (0, 0, 8), (32, 32, 26), MORTAR)
    for key, (f, length) in a.faces(HERE, 0, 0, 0, 32, 32).items():
        a.stones(f, -16, 16, -5, 21, [(-4, 4, 0, 12)] if key == "f" else (), 5, 2.8)
        if key == "f":
            a.archdoor(f, 0, 3.6, 8)
        for x in (-9, 9):
            a.win(f, x, 12, 3, 6)
        a.box(a.stonework, f, (0, -0.8, 21.6), (33.5, 1.8, 1.4), STONES[2], 0.3)
    a.solid(HERE, (0, 0, 8), (32, 32, 26), True)
    white = tints("EFE8DA", "E4DCCD", "F7F1E6")
    a.tube(a.body, HERE, 0, 0, 22, 66, r, r - 0.8, white[0], 16)
    for z in (34, 52, 66):
        a.tube(a.stonework, HERE, 0, 0, z - 0.8, z + 0.8, r + 1.0, r + 1.0, STONES[2], 16)
    for i in range(8):
        t = i * PI / 4
        for z in (28, 43):
            a.win(frame(math.cos(t) * (r + 0.15), math.sin(t) * (r + 0.15), 0, t + PI / 2), 0, z, 2.2, 5)
    for i in range(4):
        t = i * PI / 2 - PI / 2
        face = frame(math.cos(t) * (r - 0.2), math.sin(t) * (r - 0.2), 59, t + PI / 2)
        a.tube(a.props, face @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.2, 0.6, 5.4, 5.4, GOLD, 16)
        a.tube(a.props, face @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, 0.0, 0.8, 4.6, 4.6, white[2], 16)
        a.box(a.props, face, (0, -1.0, 1.6), (0.5, 0.2, 3.4), IRON)
        a.box(a.props, face, (1.1, -1.05, 0), (2.4, 0.2, 0.5), IRON)
    for i in range(8):
        t = i * PI / 4
        a.box(a.stonework, frame(0, 0, 0, t), (r - 1.4, 0, 72), (1.6, 1.6, 11), white[1], 0.3)
    a.tube(a.props, HERE, 0, 0, 68, 74, 3.6, 1.8, GOLD, 12)
    a.tube(a.stonework, HERE, 0, 0, 77.4, 79.4, r + 1.4, r + 1.4, STONES[2], 16)
    a.cone(HERE, 0, 0, 79.4, r + 2.6, 34, tints("2F66C4", "3C76D4", "2857AC"), 12, 26, False)
    return a


def cloister():
    """An arcaded walk 30 long with a lean to roof, open side -Y."""
    a = City("CloisterSeg", 512)
    for x in (-15, -5, 5, 15):
        a.tube(a.stonework, HERE, x, -5, 0, 10, 0.9, 0.9, STONES[2], 10)
        a.box(a.stonework, HERE, (x, -5, 10.4), (2.4, 2.4, 1.0), STONES[1], 0.2)
        a.box(a.stonework, HERE, (x, -5, 0.4), (2.6, 2.6, 1.0), STONES[1], 0.2)
        a.solid(HERE, (x, -5, 5), (1.8, 1.8, 11))
    for x in (-10, 0, 10):
        for i in range(11):
            t = PI * i / 10
            a.box(a.stonework, HERE, (x + math.cos(t) * 4.4, -5, 10.6 + math.sin(t) * 3.6), (1.7, 1.6, 1.3), rng.choice(STONES), 0.15, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    a.box(a.stonework, HERE, (0, -5, 15.4), (31, 1.8, 1.6), STONES[0], 0.2)
    a.box(a.stonework, HERE, (0, 4.6, 7), (30, 1.6, 20), STONES[0], 0.2)
    a.solid(HERE, (0, 4.6, 8), (30, 1.6, 17))
    for i in range(10):
        x = -15 + i * 3.1
        a.add(a.roof, HERE, [(x, -6.4, 16), (x + 3.0, -6.4, 16), (x + 3.0, 5.4, 20), (x, 5.4, 20)], [(0, 1, 2, 3)], SLATEB[i % 5])
    return a


def graves():
    a = City("Graves", 256)
    for row in range(3):
        for col in range(4):
            x, y = -9 + col * 6 + rng.uniform(-0.7, 0.7), -6 + row * 6 + rng.uniform(-0.6, 0.6)
            lean = Matrix.Rotation(rng.uniform(-0.12, 0.12), 3, "Y")
            a.box(a.stonework, HERE, (x, y, 1.8), (2.4, 0.8, 3.6), rng.choice(STONES), 0.35, lean)
            if (row + col) % 3 == 0:
                a.box(a.stonework, HERE, (x, y, 4.0), (0.6, 0.5, 2.4), STONES[2], 0.1, lean)
                a.box(a.stonework, HERE, (x, y, 4.4), (1.8, 0.5, 0.6), STONES[2], 0.1, lean)
            a.box(a.props, HERE, (x, y - 2.2, 0.2), (2.6, 3.4, 0.5), hexc("5B4634"))
            a.solid(HERE, (x, y, 2), (2.4, 0.9, 4))
            if col % 2 == 0:
                for i in range(3):
                    a.props.blob(Vector((x - 0.8 + i * 0.8, y - 1.4, 0.8)), 0.45, rng.choice(FLOWER))
    return a


HARBOUR = [pier(), crane(), warehouse(), galleon(), sloop(), rowboat(), beacon(), clock_tower(), cloister(), graves()]
