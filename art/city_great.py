"""The church of light, the citadel and the market stalls."""


def stained(a, f, x, z0, w, h, colour):
    """A lancet window: coloured panes under a pointed stone head."""
    tip = z0 + h
    spring = tip - w * 0.8
    a.add(a.glow, f, [(x - w / 2, -0.15, z0), (x + w / 2, -0.15, z0), (x + w / 2, -0.15, spring), (x, -0.15, tip), (x - w / 2, -0.15, spring)], [(0, 1, 2, 3, 4)], GLOW)
    rows = int((spring - z0) / 2.2)
    for r in range(rows):
        for c in range(2):
            a.box(a.props, f, (x + (c - 0.5) * w / 2, -0.32, z0 + 1.1 + r * 2.2), (w / 2 - 0.4, 0.12, 1.7), GLASS[(r + c + int(abs(x))) % len(GLASS)])
    a.box(a.stonework, f, (x, -0.55, (z0 + spring) / 2), (0.3, 0.3, spring - z0), STONES[2])
    for s in (-1, 1):
        a.box(a.stonework, f, (x + s * (w / 2 + 0.45), -0.55, (z0 + spring) / 2), (0.9, 1.1, spring - z0), STONES[2], 0.2)
        a.beam(f, (x + s * (w / 2 + 0.45), -0.55, spring), (x, -0.55, tip + 0.8), 1.0, 1.1, STONES[2], g=a.stonework)
    a.box(a.stonework, f, (x, -0.65, z0 - 0.5), (w + 2.2, 1.4, 1.0), STONES[1], 0.2)


def pinnacle(a, x, y, z, size=2.6, high=9):
    a.box(a.stonework, HERE, (x, y, z + 1.5), (size, size, 3), STONES[2], 0.2)
    a.pyramid(HERE, x, y, z + 3, size * 0.85, high, SLATEB, 4)


def church():
    """Sanctuary of Light: a buttressed nave, a gabled front with a tall belfry and spire, stained glass."""
    a = City("Church")
    w, depth, wall = 50, 92, 42
    nave = frame(0, 10, 0)
    a.box(a.stonework, nave, (0, 0, wall / 2 - 2), (w - 0.6, depth - 0.6, wall + 4), MORTAR)
    a.solid(nave, (0, 0, wall / 2), (w - 0.4, depth, wall), True)
    for key, (f, length) in a.faces(nave, 0, 0, 0, w, depth).items():
        if key == "f":
            continue
        holes = [(y - 4.5, y + 4.5, 8, 32) for y in (-30, -10, 10, 30)] if key in "lr" else [(-8, 8, 10, 40)]
        a.stones(f, -length / 2, length / 2, -3, wall, holes, 5.0, 2.8)
        if key in "lr":
            for y in (-30, -10, 10, 30):
                stained(a, f, y, 9, 6.6, 23, GLASS[0])
        else:
            stained(a, f, 0, 12, 12, 27, GLASS[1])
    for sx in (-1, 1):
        for i in range(5):
            y = -35 + i * 20
            a.box(a.stonework, nave, (sx * (w / 2 + 3), y, 13), (6, 4, 34), STONES[0], 0.4)
            a.box(a.stonework, nave, (sx * (w / 2 + 2), y, 34), (4, 3.4, 10), STONES[2], 0.3)
            a.box(a.stonework, nave, (sx * (w / 2 + 3), y, 30), (6.8, 4.8, 1.4), STONES[2], 0.2)
            pinnacle(a, sx * (w / 2 + 2), 10 + y, 39, 2.6, 7)
            a.solid(nave, (sx * (w / 2 + 3), y, 13), (6, 4, 34))
    a.roofing(nave, 0, 0, wall, w, depth, 34, SLATEB, "y", 2.4, 0.8, WALL[2])
    # the front and its belfry
    fy = -46
    a.box(a.stonework, HERE, (0, fy, 32), (19, 16, 68), MORTAR)
    a.solid(HERE, (0, fy, 32), (19, 16, 68), True)
    for key, (f, length) in a.faces(HERE, 0, fy, 0, 19, 16).items():
        holes = [(-6.5, 6.5, 0, 19)] if key == "f" else []
        a.stones(f, -length / 2, length / 2, -3, 66, holes, 4.4, 2.8)
        for z in (24, 46, 66):
            a.box(a.stonework, f, (0, -0.7, z), (length + 1.6, 1.6, 1.4), STONES[2], 0.25)
    front = frame(0, fy - 8, 0)
    a.archdoor(front, 0, 5.4, 11, 2.0)
    stained(a, front, 0, 27, 8, 17, GLASS[2])
    for i in range(20):
        t = 2 * PI * i / 20
        a.box(a.stonework, front, (math.cos(t) * 5, -0.7, 55 + math.sin(t) * 5), (1.8, 1.2, 1.4), STONES[2], 0.2, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    a.tube(a.glow, front @ frame(0, -0.2, 55) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.15, 0.15, 4.6, 4.6, GLOW, 16)
    for i in range(8):
        t = 2 * PI * i / 8
        a.beam(front, (0, -0.55, 55), (math.cos(t) * 4.6, -0.55, 55 + math.sin(t) * 4.6), 0.4, 0.4, STONES[2], g=a.stonework)
    # open belfry with a bell
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.box(a.stonework, HERE, (sx * 7.6, fy + sy * 6.4, 76), (3.6, 3.6, 20), STONES[0], 0.4)
            pinnacle(a, sx * 9, fy + sy * 7.6, 86, 3.0, 13)
    a.box(a.stonework, HERE, (0, fy, 87), (19, 16, 2.4), STONES[2], 0.3)
    a.solid(HERE, (0, fy, 87), (19, 16, 2.4))
    for y in (fy - 6.6, fy + 6.6):
        a.beam(HERE, (-6, y, 80), (0, y, 86), 1.6, 1.6, STONES[2], (0, 1, 0), a.stonework)
        a.beam(HERE, (6, y, 80), (0, y, 86), 1.6, 1.6, STONES[2], (0, 1, 0), a.stonework)
    a.tube(a.props, HERE, 0, fy, 74, 80, 3.8, 1.8, GOLD, 12)
    a.box(a.props, HERE, (0, fy, 82), (13, 0.8, 0.8), OAK)
    a.pyramid(HERE, 0, fy, 88, 10, 52, SLATEB, 8)
    a.box(a.props, HERE, (0, fy, 145), (0.9, 0.9, 9), GOLD)
    a.box(a.props, HERE, (0, fy, 146.5), (5, 0.9, 0.9), GOLD)
    # side chapels, pinnacled, and the broad steps
    for sx in (-1, 1):
        a.box(a.stonework, HERE, (sx * 17.5, fy + 4, 16), (16, 12, 36), MORTAR)
        a.stones(frame(sx * 17.5, fy - 2, 0), -8, 8, -3, 34, [(-3.4, 3.4, 8, 28)], 4.2, 2.8)
        stained(a, frame(sx * 17.5, fy - 2, 0), 0, 9, 5, 18, GLASS[3])
        a.solid(HERE, (sx * 17.5, fy + 4, 16), (16, 12, 36), True)
        a.add(a.roof, HERE, [(sx * 9.5, fy - 3, 44), (sx * 26.5, fy - 3, 34), (sx * 26.5, fy + 11, 34), (sx * 9.5, fy + 11, 44)], [(0, 1, 2, 3)] if sx > 0 else [(3, 2, 1, 0)], SLATEB[0])
        a.add(a.body, HERE, [(sx * 9.5, fy - 2, 33.9), (sx * 25.5, fy - 2, 33.9), (sx * 9.5, fy - 2, 43)], [(0, 1, 2)] if sx > 0 else [(2, 1, 0)], STONES[2])
        pinnacle(a, sx * 26, fy - 2, 34, 3.2, 12)
    for i in range(4):
        z = 2.0 - i * 0.5
        a.box(a.stonework, HERE, (0, fy - 9.6 - i * 2.4, z - 0.6), (20 + i * 3, 2.8, 1.2), STONES[1], 0.1)
        a.solid(HERE, (0, fy - 9.6 - i * 2.4, z / 2), (20 + i * 3, 2.6, max(z, 0.3)))
    a.ivy(frame(-25, fy - 2, 0), 0, 0, 3, 18, 50)
    return a


def battlement(a, cx, cy, w, d, z):
    for p, q in (((-1, -1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))):
        a.crenels(HERE, (cx + p[0] * w / 2, cy + p[1] * d / 2), (cx + q[0] * w / 2, cy + q[1] * d / 2), z, 2.0, a.stonework)
    a.box(a.stonework, HERE, (cx, cy, z - 0.6), (w + 3, d + 3, 1.4), STONES[2], 0.3)


def tower(a, cx, cy, w, d, z1, slits=(), big=5.0):
    a.box(a.stonework, HERE, (cx, cy, z1 / 2 - 3), (w - 0.6, d - 0.6, z1 + 6), MORTAR)
    for key, (f, length) in a.faces(HERE, cx, cy, 0, w, d).items():
        a.stones(f, -length / 2, length / 2, -4, z1, (), big, 3.0)
        for z in slits:
            a.win(f, 0, z, 2.0, 6.0)
    a.solid(HERE, (cx, cy, z1 / 2), (w - 0.4, d - 0.4, z1), True)


def turret(a, x, y, z0, r=4.2, high=13, spire=17):
    a.tube(a.stonework, HERE, x, y, z0 - 5, z0, 1.0, r, STONES[3], 10)
    a.tube(a.stonework, HERE, x, y, z0, z0 + high, r, r, STONES[0], 10)
    a.tube(a.stonework, HERE, x, y, z0 + high, z0 + high + 1.2, r + 0.8, r + 0.8, STONES[2], 10)
    a.cone(HERE, x, y, z0 + high + 1.2, r + 1.4, spire, SLATEB, 7, 16, False)
    for t in (-PI / 2, PI / 2, 0, PI):
        a.win(frame(x + math.cos(t) * (r + 0.2), y + math.sin(t) * (r + 0.2), 0, t + PI / 2), 0, z0 + high * 0.55, 1.4, 4.0)


def citadel():
    """The keep: a gatehouse with a portcullis between square towers, the great tower behind with its turrets."""
    a = City("Citadel")
    for sx in (-1, 1):
        tower(a, sx * 32, -30, 24, 24, 52, (22, 40))
        battlement(a, sx * 32, -30, 24, 24, 52)
        turret(a, sx * 43, -41, 46, 4.6, 14, 18)
        a.banner(HERE, sx * 24, -43.6, 40, 7, 22, RED)
    # gate
    tower(a, 0, -30, 36, 14, 8, ())
    a.box(a.stonework, HERE, (0, -30, 36), (40, 14, 20), MORTAR)
    a.solid(HERE, (0, -30, 36), (40, 14, 20), True)
    f = frame(0, -37, 0)
    a.stones(f, -20, 20, 26, 46, (), 5, 3)
    for sx in (-1, 1):
        a.stones(f, sx * 20 - 9 if sx > 0 else -20, 20 if sx > 0 else -11, 0, 26, (), 4.4, 3)
    for i in range(15):
        t = PI * i / 14
        a.box(a.stonework, f, (math.cos(t) * 11.6, -0.8, 17 + math.sin(t) * 9), (3.4, 2.4, 2.8), rng.choice(STONES), 0.3, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    for i in range(-5, 6):
        a.box(a.props, f, (i * 2.0, -0.4, 13 - abs(i) * 0.25), (0.6, 0.6, 26 - abs(i) * 0.5), IRON)
    for z in (6, 12, 18, 23):
        a.box(a.props, f, (0, -0.4, z), (21, 0.6, 0.6), IRON)
    a.solid(f, (0, 0, 13), (22, 1.5, 26))
    battlement(a, 0, -30, 40, 14, 46)
    a.banner(f, 0, -1.6, 43, 8, 15, RED)
    # great tower and its stepped wings
    a.stonework
    tower(a, 0, 14, 44, 38, 74, (26, 46, 62), 6.5)
    battlement(a, 0, 14, 44, 38, 74)
    for sx in (-1, 1):
        tower(a, sx * 33, 14, 20, 28, 46, (24,), 5.5)
        battlement(a, sx * 33, 14, 20, 28, 46)
        for sy in (-1, 1):
            turret(a, sx * 22, 14 + sy * 19, 70, 4.8, 15, 20)
    tower(a, 0, 16, 26, 24, 104, (90,), 5.5)
    battlement(a, 0, 16, 26, 24, 104)
    a.pyramid(HERE, 0, 16, 106, 16, 34, SLATEB, 4)
    a.flag(HERE, 0, 16, 141, RED, 11)
    for sx in (-1, 1):
        a.flag(HERE, sx * 33, 14, 49, RED, 8)
    # corbelled parapets under every battlement
    for cx, cy, w, d, z in ((-32, -30, 24, 24, 52), (32, -30, 24, 24, 52), (0, 14, 44, 38, 74), (-33, 14, 20, 28, 46), (33, 14, 20, 28, 46), (0, 16, 26, 24, 104), (0, -30, 40, 14, 46)):
        for key, (f, length) in a.faces(HERE, cx, cy, 0, w, d).items():
            count = max(3, int(length / 3.4))
            for i in range(count):
                x = -length / 2 + (i + 0.5) * length / count
                a.box(a.stonework, f, (x, -0.8, z - 2.0), (1.4, 1.8, 1.8), STONES[3], 0.2)
                a.box(a.stonework, f, (x, -0.5, z - 3.6), (1.1, 1.0, 1.5), STONES[3], 0.15)
            a.box(a.stonework, f, (0, -0.55, z * 0.55), (length + 1.2, 1.2, 1.0), STONES[2], 0.2)
    # pepper-pot turrets on every outer corner
    for sx in (-1, 1):
        turret(a, sx * 20.5, -41.5, 40, 3.6, 12, 16)
        turret(a, sx * 43, -19, 46, 3.6, 12, 14)
        turret(a, sx * 43, 0, 40, 4.0, 13, 16)
        turret(a, sx * 43, 28, 40, 4.0, 13, 16)
        turret(a, sx * 13, 4, 98, 3.4, 13, 17)
        turret(a, sx * 13, 28, 98, 3.4, 13, 17)
        # oriel bays on the great tower
        a.box(a.stonework, HERE, (sx * 12, -6.6, 56), (8, 4, 12), STONES[2], 0.3)
        a.win(frame(sx * 12, -8.8, 0), 0, 56, 3.2, 6.5)
        a.pyramid(HERE, sx * 12, -6.6, 62, 5.6, 9, SLATEB, 4)
        for k in range(3):
            a.box(a.stonework, HERE, (sx * 12, -5.8 - k * 0.2, 49.6 - k * 1.2), (7 - k * 1.8, 3 - k * 0.7, 1.3), STONES[3], 0.2)
        # flying walkways between the gate towers and the great tower
        a.box(a.stonework, HERE, (sx * 19, -13, 44), (6, 18, 2.4), STONES[0], 0.3)
        a.solid(HERE, (sx * 19, -13, 44), (6, 18, 2.4))
        for e in (-1, 1):
            a.crenels(HERE, (sx * 19 + e * 3, -21), (sx * 19 + e * 3, -5), 45.2, 1.0, a.stonework)
        for k in range(9):
            t = PI * k / 8
            a.box(a.stonework, HERE, (sx * 19, -13 + math.cos(t) * 8, 34 + math.sin(t) * 8), (5.4, 2.6, 2.2), rng.choice(STONES), 0.25, Matrix.Rotation(t - PI / 2, 3, "X"))
    # a little hall with its own roof against the back
    a.ground(HERE, 0, 40, 34, 14, 26, (), (), False)
    a.roofing(HERE, 0, 40, 26, 34, 14, 15, SLATEB, "x", 2.0, 1.2, STONES[2])
    for x in (-11, 0, 11):
        a.dormer(HERE, x, 36.5, 29, SLATEB)
    keep_windows(a)
    ward(a)
    a.ivy(frame(32, -42, 0), 8, 0, 4, 20, 40)
    a.ivy(frame(-32, -42, 0), -8, 0, 4, 26, 60)
    return a


def stall(name, cloth, goods):
    a = City(name, 512)
    for x in (-6, 6):
        for y, top in ((-3.4, 9.6), (3.4, 11.4)):
            a.box(a.body, HERE, (x, y, top / 2), (0.75, 0.75, top), OAK)
    a.awning(frame(0, 5.0, 0), 0, 12.4, 15, 10.4, cloth, False)
    a.table(HERE, 0, -2.2, 12, 4, False, 3.4)
    a.box(a.body, HERE, (0, -4.3, 1.9), (12, 0.35, 2.6), LIGHTWOOD)
    if goods == "food":
        colours = tints("D9503A", "F2B53C", "7BA845", "9A5AAE")
        for k in range(4):
            a.box(a.props, HERE, (-4.5 + k * 3, -2.2, 3.9), (2.6, 3.2, 0.7), OAK2)
            for i in range(8):
                a.props.blob(Vector((-4.5 + k * 3 + (i % 3 - 1) * 0.65, -3.0 + (i // 3) * 0.75, 4.55)), 0.48, colours[k])
    elif goods == "cloth":
        for i, c in enumerate(tints("C0455C", "3E72B8", "E0A93A", "4AA078", "7C55B8")):
            a.box(a.props, HERE, (-4.8 + i * 2.4, -2.2, 4.2), (2.1, 3.4, 1.2), c, 0.4)
        for i, c in enumerate(tints("8E4A8C", "2F8C86", "C0453C")):
            a.box(a.props, HERE, (-4 + i * 4, 3.0, 6.4), (3.2, 0.3, 6), c)
    else:
        for i in range(10):
            x = -5 + i * 1.1
            a.tube(a.props, HERE, x, -2.4 + (i % 2) * 1.2, 3.6, 5.0 + (i % 3) * 0.5, 0.45, 0.3, TERRA[i % 5], 8)
        for x in (-4, 0, 4):
            a.box(a.props, HERE, (x, 3.2, 8), (2.6, 0.4, 3.4), CAP[1], 0.3)
    a.barrel(HERE, 8, -1, 1.3, 3.2)
    a.crate(HERE, -8.2, 0, 2.4)
    return a


GREAT = [church(), citadel(), stall("StallFood", RED, "food"), stall("StallCloth", hexc("3E72B8"), "cloth"), stall("StallWares", hexc("3E8F62"), "wares")]
