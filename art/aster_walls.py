"""Walls, gates, the canal's stonework, bridges and the castle rock. Walls run along X, outer face -Y."""

CAPS = tints("2F66C4", "3C76D4", "2857AC", "4A86E0")
PALE = tints("CFC8BA", "BFB7A9", "DBD4C6", "B2AB9E")
ROCK = tints("8C8478", "7E766C", "9A9286", "736C63")


def pale_stones(a, f, x0, x1, z0, z1, holes=(), big=6.0, tall=3.4):
    old = STONES[:]
    STONES[:] = PALE
    a.stones(f, x0, x1, z0, z1, holes, big, tall)
    STONES[:] = old


def cap_tower(a, x, y, r, h, spire=22):
    n = 14
    a.tube(a.stonework, HERE, x, y, -6, h, r - 0.3, r - 0.3, MORTAR, n)
    a.tube(a.stonework, HERE, x, y, -6, 5, r + 2.0, r + 0.1, PALE[3], n)
    for row in range(int((h - 5) / 3.6)):
        for i in range(n):
            t = (i + 0.5 * (row % 2)) * 2 * PI / n
            a.box(a.stonework, frame(x, y, 0, t), (r - 0.05, 0, 6.8 + row * 3.6), (0.7, 2 * PI * r / n - 0.2, 3.4), rng.choice(PALE))
    a.tube(a.stonework, HERE, x, y, h - 0.6, h + 0.8, r + 1.2, r + 1.2, PALE[2], n)
    a.tube(a.stonework, HERE, x, y, h + 0.8, h + 5, r + 0.9, r + 0.9, PALE[0], n)
    for i in range(10):
        t = i * 2 * PI / 10
        a.win(frame(x + math.cos(t) * (r + 1.0), y + math.sin(t) * (r + 1.0), 0, t + PI / 2), 0, h + 2.6, 1.4, 2.6)
    a.cone(HERE, x, y, h + 5, r + 2.4, spire, CAPS, 8, n, False)
    for t in (-PI / 2, PI / 2):
        a.win(frame(x + math.cos(t) * (r + 0.4), y + math.sin(t) * (r + 0.4), 0, t + PI / 2), 0, h * 0.62, 1.8, 4.6)
    a.solid(HERE, (x, y, h / 2), (r * 1.65, r * 1.65, h + 4), True)


def run_of_wall(a, x0, x1, h, thick, walk=True):
    length, cx = x1 - x0, (x0 + x1) / 2
    a.box(a.stonework, HERE, (cx, 0, h / 2 - 5), (length, thick - 0.6, h + 10), MORTAR)
    for f in (frame(cx, -thick / 2 + 0.3, 0, 0), frame(cx, thick / 2 - 0.3, 0, PI)):
        pale_stones(a, f, -length / 2, length / 2, -6, h)
        a.box(a.stonework, f, (0, -0.5, h * 0.42), (length, 1.0, 0.9), PALE[2])
    a.box(a.stonework, HERE, (cx, 0, h + 0.4), (length, thick + 1.4, 0.9), PALE[1])
    for i in range(int(length / 5)):
        x = x0 + (i + 0.5) * length / int(length / 5)
        a.box(a.stonework, HERE, (x, -thick / 2 - 0.2, h + 2.2), (2.9, 1.4, 2.8), rng.choice(PALE), 0.2)
    a.box(a.stonework, HERE, (cx, thick / 2 + 0.2, h + 1.8), (length, 0.9, 2.0), PALE[0])
    a.solid(HERE, (cx, 0, h / 2), (length, thick, h + 1.6))


def wall_seg():
    a = City("WallSeg", 512)
    run_of_wall(a, -20, 20, 26, 8)
    a.box(a.stonework, HERE, (0, -5.0, 9), (3.4, 2.6, 22), PALE[1], 0.4)
    return a


def wall_turret():
    a = City("WallTurret", 512)
    cap_tower(a, 0, 0, 11, 38, 24)
    return a


def gate_house():
    a = City("GateHouse")
    for sx in (-1, 1):
        cap_tower(a, sx * 24, 0, 12, 46, 28)
        a.banner(HERE, sx * 24, -14.6, 36, 7, 18, RED)
    a.box(a.stonework, HERE, (0, 0, 31), (30, 13, 18), MORTAR)
    a.solid(HERE, (0, 0, 31), (30, 13, 18), True)
    for f in (frame(0, -6.5, 0, 0), frame(0, 6.5, 0, PI)):
        pale_stones(a, f, -15, 15, 24, 40, (), 5, 3)
        for i in range(19):
            t = PI * i / 18
            a.box(a.stonework, f, (math.cos(t) * 13, -0.8, 13 + math.sin(t) * 10), (3.0, 2.0, 2.5), rng.choice(PALE), 0.25, Matrix.Rotation(PI / 2 - t, 3, "Y"))
        for x in (-6, 0, 6):
            a.win(f, x, 31, 2.6, 5.4)
        a.crenels(HERE, (-15, f.translation.y), (15, f.translation.y), 40, 1.6, a.stonework)
    for i in range(-6, 7):
        a.box(a.props, HERE, (i * 1.9, 0, 21), (0.5, 0.5, 4.5), IRON)
    a.roofing(HERE, 0, 0, 40.6, 24, 11, 11, CAPS, "x", 1.6, 0.6, PALE[0], False)
    return a


def water_gate():
    """Where the canal runs out through the wall: two low arches and a grate above the water."""
    a = City("WaterGate")
    for sx in (-1, 1):
        cap_tower(a, sx * 33, 0, 10, 36, 22)
    a.box(a.stonework, HERE, (0, 0, 21), (48, 8, 14), MORTAR)
    a.box(a.stonework, HERE, (0, 0, 3), (5, 10, 34), PALE[3], 0.4)
    for f in (frame(0, -4, 0, 0), frame(0, 4, 0, PI)):
        pale_stones(a, f, -24, 24, 15, 28, (), 5, 3)
        for cx in (-12, 12):
            for i in range(13):
                t = PI * i / 12
                a.box(a.stonework, f, (cx + math.cos(t) * 10, -0.6, 4 + math.sin(t) * 10), (2.8, 1.6, 2.4), rng.choice(PALE), 0.2, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    for x in range(-22, 24, 3):
        a.box(a.props, HERE, (x, 0, 7), (0.5, 0.5, 15), IRON)
    a.crenels(HERE, (-24, -3.6), (24, -3.6), 28, 1.6, a.stonework)
    a.solid(HERE, (0, 0, 21), (48, 8, 14), True)
    return a


def low_wall():
    a = City("LowWall", 256)
    a.box(a.stonework, HERE, (0, 0, 3), (24, 3.0, 16), MORTAR)
    for f in (frame(0, -1.5, 0, 0), frame(0, 1.5, 0, PI)):
        pale_stones(a, f, -12, 12, -4, 11, (), 4.6, 2.4)
    a.box(a.stonework, HERE, (0, 0, 11.5), (24, 4.2, 1.2), PALE[2], 0.25)
    for x in (-12, 0, 12):
        a.box(a.stonework, HERE, (x, 0, 7), (2.4, 4.4, 15), PALE[1], 0.3)
        a.pyramid(HERE, x, 0, 14.5, 2.0, 3.6, CAPS, 4)
    a.solid(HERE, (0, 0, 6), (24, 3.2, 12))
    return a


def low_gate():
    a = City("LowGate", 512)
    for sx in (-1, 1):
        a.box(a.stonework, HERE, (sx * 11, 0, 8), (6, 6, 26), PALE[0], 0.4)
        a.pyramid(HERE, sx * 11, 0, 21, 5.0, 10, CAPS, 4)
        a.solid(HERE, (sx * 11, 0, 9), (6, 6, 20))
        a.win(frame(sx * 11, -3, 0, 0), 0, 13, 1.6, 3.6)
    for f in (frame(0, -2.4, 0, 0), frame(0, 2.4, 0, PI)):
        for i in range(15):
            t = PI * i / 14
            a.box(a.stonework, f, (math.cos(t) * 8.6, -0.4, 12 + math.sin(t) * 6), (2.4, 1.4, 2.0), rng.choice(PALE), 0.2, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    a.box(a.stonework, HERE, (0, 0, 19.4), (16, 4.4, 1.6), PALE[2], 0.25)
    return a


def bank_seg():
    """Canal bank: stone face down to the water, coping and a low rail. The water is on the -Y side."""
    a = City("BankSeg", 256)
    a.box(a.stonework, HERE, (0, 0.8, -8), (24, 1.8, 17), MORTAR)
    pale_stones(a, frame(0, 0, 0, 0), -12, 12, -16, 0.4, (), 5.2, 2.8)
    a.box(a.stonework, HERE, (0, 1.2, 0.5), (24, 3.6, 0.9), PALE[2], 0.2)
    for x in (-11.5, -3.8, 3.8, 11.5):
        a.box(a.props, HERE, (x, 0.4, 2.4), (0.5, 0.5, 3.2), IRON)
    a.box(a.props, HERE, (0, 0.4, 3.9), (24, 0.3, 0.35), IRON)
    a.solid(HERE, (0, 0.4, 2.4), (24, 0.6, 3.4))
    return a


def bridge(name, covered):
    """A bridge along Y over a canal 44 wide: flat deck, arch below, parapets."""
    a = City(name, 512)
    w, length = 18, 58
    a.box(a.stonework, HERE, (0, 0, -0.8), (w, length, 1.8), PALE[1], 0.2)
    a.solid(HERE, (0, 0, -0.8), (w, length, 1.8), True)
    for row in range(int(length / 3.2)):
        for k in range(4):
            a.box(a.stonework, HERE, (-6.6 + k * 4.4 + (1.0 if row % 2 else -0.4), -length / 2 + 1.8 + row * 3.2, 0.2), (4.0, 2.9, 0.4), rng.choice(STONES), 0.1)
    for sx in (-1, 1):
        f = frame(sx * w / 2, 0, 0, sx * PI / 2)
        for i in range(21):
            t = PI * i / 20
            a.box(a.stonework, f, (math.cos(t) * 21, -0.2, -14 + math.sin(t) * 11.5), (3.8, 1.8, 2.6), rng.choice(PALE), 0.25, Matrix.Rotation(PI / 2 - t, 3, "Y"))
        for x in range(-27, 28, 6):
            top = -14 + 11.5 * math.sqrt(max(0, 1 - (x / 21) ** 2)) if abs(x) < 21 else -14
            a.box(a.stonework, f, (x, 0.2, (top + 1.0 - 1.5) / 2), (5.6, 0.8, max(1.0, -1.5 - top)), rng.choice(PALE), 0.2)
        a.box(a.stonework, HERE, (sx * (w / 2 - 0.6), 0, 1.8), (1.2, length, 3.2), PALE[0], 0.25)
        a.box(a.stonework, HERE, (sx * (w / 2 - 0.6), 0, 3.6), (1.8, length, 0.6), PALE[2])
        a.solid(HERE, (sx * (w / 2 - 0.6), 0, 2.0), (1.4, length, 3.6))
        for y in (-length / 2, length / 2):
            a.box(a.stonework, HERE, (sx * (w / 2 - 0.6), y, 3.0), (2.4, 2.4, 6), PALE[3], 0.3)
            a.box(a.props, HERE, (sx * (w / 2 - 0.6), y, 7.0), (1.0, 1.0, 1.6), GLOW, 0.2)
    if covered:
        for sx in (-1, 1):
            for y in range(-24, 25, 8):
                a.box(a.body, HERE, (sx * (w / 2 - 0.7), y, 9.4), (0.9, 0.9, 11), OAK)
                if y < 24:
                    a.beam(HERE, (sx * (w / 2 - 0.7), y, 12), (sx * (w / 2 - 0.7), y + 4, 14.6), 0.6, 0.6, OAK2, (1, 0, 0))
                    a.beam(HERE, (sx * (w / 2 - 0.7), y + 8, 12), (sx * (w / 2 - 0.7), y + 4, 14.6), 0.6, 0.6, OAK2, (1, 0, 0))
        a.gable(frame(0, 0, 0, PI / 2), 0, 0, 15, length - 4, w, 9, TERRA, 1.6, 0.8, PLASTERS[0], 3.6, False)
    return a


def rock_wall():
    """The castle's rock: a tall rugged retaining wall with buttresses. Face -Y."""
    a = City("RockWall")
    h, length = 66, 40
    a.box(a.stonework, HERE, (0, 4, h / 2 - 5), (length, 6, h + 10), MORTAR)
    pale_stones(a, frame(0, 1, 0, 0), -length / 2, length / 2, 26, h, (), 7, 4)
    z = -6
    while z < 30:
        x = -length / 2
        while x < length / 2:
            w = rng.uniform(6, 13)
            a.box(a.stonework, HERE, (min(x + w / 2, length / 2 - 2), rng.uniform(-2.6, 0.4), z + 3), (w, rng.uniform(5, 8), rng.uniform(6, 9)), rng.choice(ROCK), 1.3,
                  Matrix.Rotation(rng.uniform(-0.15, 0.15), 3, "Y"))
            x += w - 1
        z += 5.5
    for x in (-20, 0, 20):
        a.box(a.stonework, HERE, (x, -0.6, 40), (4.6, 4.0, 54), PALE[1], 0.5)
    a.box(a.stonework, HERE, (0, 0.2, h + 0.6), (length, 6.4, 1.4), PALE[2], 0.3)
    for i in range(8):
        a.box(a.stonework, HERE, (-length / 2 + 2.5 + i * 5, -2.2, h + 2.8), (2.9, 1.6, 3.0), rng.choice(PALE), 0.2)
    for _ in range(26):
        a.props.blob(Vector((rng.uniform(-18, 18), rng.uniform(-3.4, -1), rng.uniform(2, 34))), rng.uniform(1.0, 2.4), rng.choice(LEAF), 0.7)
    a.solid(HERE, (0, 2, h / 2), (length, 8, h))
    return a


WALLSET = [wall_seg(), wall_turret(), gate_house(), water_gate(), low_wall(), low_gate(), bank_seg(),
           bridge("StoneBridge", False), bridge("TimberBridge", True), rock_wall()]
