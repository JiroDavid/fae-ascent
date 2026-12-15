"""The little things: stalls, carts, lamps, benches, people, beasts, fields, fences, flowers and the windmill."""

SAIL = hexc("F3EBD8")
CLOTHS = {"Gold": hexc("E2A93A"), "Purple": hexc("8E4A8C"), "Teal": hexc("2F8C86"), "Orange": hexc("D9702F")}


def stall2(name, cloth, goods):
    a = City(name, 256)
    for x in (-5, 5):
        a.box(a.body, HERE, (x, -3, 4.2), (0.6, 0.6, 8.4), OAK)
        a.box(a.body, HERE, (x, 3, 5.0), (0.6, 0.6, 10), OAK)
    a.awning(frame(0, 4.6, 0), 0, 11, 12, 9.4, cloth, False)
    a.table(HERE, 0, -2, 10, 3.4, False, 3.2)
    colours = tints("D9503A", "F2B53C", "7BA845", "9A5AAE", "E8893C")
    for k in range(3):
        a.box(a.props, HERE, (-3.3 + k * 3.3, -2, 3.7), (2.8, 2.8, 0.6), OAK2)
        for i in range(6):
            a.props.blob(Vector((-3.3 + k * 3.3 + (i % 3 - 1) * 0.7, -2.5 + (i // 3) * 0.9, 4.3)), 0.5, colours[(k + goods) % 5])
    a.crate(HERE, 6.6, -1, 2.0)
    return a


def wheel(a, x, y, r):
    f = frame(x, y, r, 0)
    for i in range(10):
        t0, t1 = 2 * PI * i / 10, 2 * PI * (i + 1) / 10
        a.beam(f, (0, math.cos(t0) * r, math.sin(t0) * r), (0, math.cos(t1) * r, math.sin(t1) * r), 0.5, 0.45, OAK, (1, 0, 0), a.props)
    for i in range(3):
        t = PI * i / 3
        a.beam(f, (0, -math.cos(t) * r, -math.sin(t) * r), (0, math.cos(t) * r, math.sin(t) * r), 0.3, 0.3, OAK2, (1, 0, 0), a.props)


def cart():
    a = City("Cart", 256)
    a.box(a.props, HERE, (0, 0, 3.4), (5.4, 8, 0.5), LIGHTWOOD)
    for sx in (-2.7, 2.7):
        a.box(a.props, HERE, (sx, 0, 4.6), (0.35, 8, 2.0), OAK2)
        wheel(a, sx * 1.22, 1, 2.6)
        a.beam(HERE, (sx * 0.6, -4, 3.2), (sx * 0.6, -10, 2.0), 0.35, 0.35, OAK, (1, 0, 0), a.props)
    for i in range(7):
        a.props.blob(Vector((rng.uniform(-1.8, 1.8), rng.uniform(-2.6, 2.6), 4.8)), rng.uniform(1.0, 1.5), tints("C9A86A", "B8935A")[i % 2], 0.85)
    a.solid(HERE, (0, 0, 3), (6.6, 8, 5))
    return a


def lamp2():
    a = City("StreetLamp", 256)
    a.box(a.stonework, HERE, (0, 0, 0.6), (2.2, 2.2, 1.6), STONES[1], 0.3)
    a.tube(a.props, HERE, 0, 0, 1.2, 11, 0.45, 0.3, IRON, 8)
    a.beam(HERE, (0, 0, 10.4), (0, -2.2, 11.4), 0.25, 0.25, IRON, (1, 0, 0), a.props)
    a.box(a.glow, HERE, (0, -2.2, 9.8), (1.2, 1.2, 1.7), GLOW, 0.15)
    a.pyramid(HERE, 0, -2.2, 10.8, 1.4, 1.4, [IRON], 4)
    a.box(a.props, HERE, (0, -2.2, 8.8), (1.5, 1.5, 0.25), IRON)
    a.solid(HERE, (0, 0, 5.5), (1, 1, 11))
    return a


def bench2():
    a = City("Bench2", 256)
    for sx in (-2.8, 2.8):
        a.box(a.props, HERE, (sx, 0, 0.9), (0.45, 1.8, 1.8), IRON)
    for y in (-0.55, 0.05, 0.65):
        a.box(a.props, HERE, (0, y, 1.9), (6.4, 0.5, 0.25), LIGHTWOOD)
    for z in (2.8, 3.5):
        a.box(a.props, HERE, (0, 0.95, z), (6.4, 0.25, 0.5), LIGHTWOOD)
    a.solid(HERE, (0, 0.1, 1.0), (6.4, 1.8, 2.0))
    return a


def cargo():
    a = City("Cargo", 256)
    a.crate(HERE, -2, 0, 3.0)
    a.crate(HERE, -2, 0, 2.2, 3.0)
    a.crate(HERE, 1.4, 1.4, 2.4)
    a.barrel(HERE, 1.8, -1.6, 1.3, 3.2)
    a.barrel(HERE, -4.6, 1.6, 1.1, 2.8)
    for i in range(3):
        a.props.blob(Vector((-0.6 + i * 1.3, -3.0, 0.9)), 1.1, hexc("C4A678"), 0.85)
    return a


def signpost():
    a = City("Signpost", 256)
    a.box(a.props, HERE, (0, 0, 4), (0.6, 0.6, 8), OAK)
    for i, (z, turn) in enumerate(((7.2, 0.0), (5.8, 1.9), (4.4, -1.1))):
        f = frame(0, 0, 0, turn)
        a.box(a.props, f, (2.0, 0, z), (4.0, 0.3, 1.1), LIGHTWOOD, 0.1)
        a.add(a.props, f, [(4.0, 0, z + 0.55), (5.0, 0, z), (4.0, 0, z - 0.55), (4.0, 0.3, z)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (0, 2, 3)], LIGHTWOOD)
    a.solid(HERE, (0, 0, 4), (0.8, 0.8, 8))
    return a


def person(name, tunic, hair, hat=None, dress=False):
    a = City(name, 256)
    skin = hexc("F2C9A0")
    for sx in (-0.55, 0.55):
        a.box(a.props, HERE, (sx, 0, 1.0), (0.75, 0.85, 2.0), hexc("4A3A30"), 0.15)
    if dress:
        a.tube(a.props, HERE, 0, 0, 0.8, 3.2, 1.5, 0.8, tunic, 10)
    a.tube(a.props, HERE, 0, 0, 2.0, 4.2, 1.0, 0.85, tunic, 10)
    a.tube(a.props, HERE, 0, 0, 2.6, 2.95, 1.05, 1.05, hexc("5B3A27"), 10)
    for sx in (-1.25, 1.25):
        a.beam(HERE, (sx * 0.8, 0, 3.9), (sx * 1.15, -0.1, 2.3), 0.55, 0.55, tunic, (1, 0, 0), a.props)
        a.props.blob(Vector((sx * 1.18, -0.1, 2.1)), 0.34, skin)
    a.props.blob(Vector((0, 0, 5.0)), 0.95, skin)
    a.props.blob(Vector((0, 0.2, 5.35)), 0.92, hair, 0.8)
    for sx in (-0.33, 0.33):
        a.box(a.props, HERE, (sx, -0.9, 5.05), (0.18, 0.1, 0.24), hexc("2A2030"))
    if hat:
        a.tube(a.props, HERE, 0, 0, 5.6, 5.75, 1.5, 1.5, hat, 12)
        a.tube(a.props, HERE, 0, 0, 5.75, 6.6, 0.85, 0.5, hat, 10)
    a.solid(HERE, (0, 0, 3), (1.8, 1.4, 6))
    return a


def beast(name, wool, face, size):
    a = City(name, 256)
    s = size
    for x in (-0.8, 0.8):
        for y in (-1.2, 1.2):
            a.box(a.props, HERE, (x * s, y * s, 0.7 * s), (0.5 * s, 0.5 * s, 1.4 * s), face)
    a.props.blob(Vector((0, 0, 2.2 * s)), 1.5 * s, wool, 0.9)
    a.props.blob(Vector((0, 1.0 * s, 2.3 * s)), 1.3 * s, wool, 0.9)
    a.props.blob(Vector((0, -1.0 * s, 2.3 * s)), 1.3 * s, wool, 0.9)
    a.box(a.props, HERE, (0, -2.5 * s, 2.9 * s), (1.0 * s, 1.3 * s, 1.1 * s), face, 0.25)
    for x in (-0.65, 0.65):
        a.box(a.props, HERE, (x * s, -2.3 * s, 3.4 * s), (0.5 * s, 0.25 * s, 0.35 * s), face)
    a.solid(HERE, (0, 0, 2 * s), (2.6 * s, 5 * s, 3 * s))
    return a


def crops(name, leaf, head):
    a = City(name, 256)
    soil = tints("6B4A32", "5C3E2A")
    a.box(a.props, HERE, (0, 0, -0.6), (30, 22, 1.4), soil[1])
    for row in range(6):
        y = -9 + row * 3.6
        a.box(a.props, HERE, (0, y, 0.2), (28, 1.8, 0.7), soil[0], 0.3)
        for i in range(12):
            x = -12.6 + i * 2.3 + rng.uniform(-0.2, 0.2)
            a.props.blob(Vector((x, y, 1.0)), rng.uniform(0.6, 0.85), leaf, 0.9)
            if head:
                a.props.blob(Vector((x, y - 0.3, 1.6)), 0.4, head)
    return a


def fence():
    a = City("RailFence", 256)
    for x in (-10, -5, 0, 5, 10):
        a.box(a.props, HERE, (x, 0, 1.9), (0.6, 0.6, 3.8), OAK2, 0.1)
    for z in (1.6, 3.0):
        a.box(a.props, HERE, (0, -0.35, z), (20.4, 0.25, 0.45), LIGHTWOOD)
    a.solid(HERE, (0, 0, 1.9), (20, 0.7, 3.8))
    return a


def haystack():
    a = City("Haystack", 256)
    hay = tints("D8B45A", "C9A04A")
    a.tube(a.props, HERE, 0, 0, 0, 3.6, 3.4, 3.0, hay[0], 12)
    a.tube(a.props, HERE, 0, 0, 3.6, 7.2, 3.3, 0.2, hay[1], 12)
    a.tube(a.props, HERE, 0, 0, 2.4, 2.8, 3.3, 3.3, OAK2, 12)
    a.solid(HERE, (0, 0, 2), (5.6, 5.6, 4))
    return a


def flowerbed():
    a = City("FlowerBed", 256)
    a.box(a.stonework, HERE, (0, 0, 0.2), (12.6, 8.6, 1.0), STONES[1], 0.3)
    a.box(a.props, HERE, (0, 0, 0.7), (11.6, 7.6, 0.3), hexc("5C3E2A"))
    for _ in range(60):
        x, y = rng.uniform(-5.2, 5.2), rng.uniform(-3.2, 3.2)
        a.props.blob(Vector((x, y, 1.2)), rng.uniform(0.45, 0.8), rng.choice(LEAF), 0.8)
        a.props.blob(Vector((x + 0.2, y - 0.2, 1.8)), rng.uniform(0.28, 0.45), rng.choice(FLOWER))
    return a


def hedge():
    a = City("Hedge", 256)
    for i in range(30):
        x = -10 + i * 0.69
        a.props.blob(Vector((x, rng.uniform(-0.3, 0.3), 1.6 + rng.uniform(-0.2, 0.2))), rng.uniform(1.3, 1.7), tints("3F7A38", "4C8C40", "356A30")[i % 3], 1.0)
    a.solid(HERE, (0, 0, 1.6), (20.6, 2.6, 3.2))
    return a


def windmill():
    a = City("Windmill")
    a.tube(a.stonework, HERE, 0, 0, -4, 14, 14, 12, STONES[0], 10)
    a.tube(a.body, HERE, 0, 0, 14, 44, 12, 8.5, PLASTERS[0], 10)
    for i in range(10):
        t = i * 2 * PI / 10
        a.beam(HERE, (math.cos(t) * 12, math.sin(t) * 12, 14), (math.cos(t) * 8.5, math.sin(t) * 8.5, 44), 0.8, 0.8, OAK, (math.cos(t), math.sin(t), 0))
    for z in (14, 30, 44):
        r = 12 - (z - 14) * 3.5 / 30 + 0.5
        a.tube(a.body, HERE, 0, 0, z - 0.5, z + 0.5, r, r, OAK, 10)
    a.cone(HERE, 0, 0, 44, 11.5, 16, TERRA, 6, 12, False)
    a.box(a.body, HERE, (0, -13.2, 5), (6, 2, 10), OAK2)
    for z in (22, 36):
        a.win(frame(0, -11.6 + (z - 14) * 0.11, 0, 0), 0, z, 3, 4.4)
    hub = frame(0, -12.5, 40, 0)
    a.box(a.props, hub, (0, 0, 0), (3, 4, 3), OAK, 0.5)
    for k in range(4):
        arm = hub @ Matrix.Rotation(k * PI / 2 + PI / 4, 4, "Y")
        a.box(a.props, arm, (0, -2.2, 13), (0.9, 0.7, 26), OAK)
        a.box(a.props, arm, (3.4, -2.2, 15), (6, 0.25, 20), SAIL)
        for z in range(6, 26, 4):
            a.box(a.props, arm, (3.4, -2.5, z), (6.4, 0.25, 0.4), OAK2)
    a.solid(HERE, (0, 0, 22), (20, 20, 46), True)
    return a


def fountain_small():
    a = City("Fountain2", 512)
    water = hexc("6FC3E8")
    for r, z0, z1 in ((16, -1, 3), (6, 3, 7.4), (3.2, 10, 11.4)):
        for i in range(24):
            t = i * 2 * PI / 24
            a.box(a.stonework, frame(0, 0, 0, t), (r, 0, (z0 + z1) / 2), (1.8, 2 * PI * r / 24 + 0.1, z1 - z0), rng.choice(STONES), 0.25)
        a.tube(a.props, HERE, 0, 0, z1 - 1.3, z1 - 0.9, r - 0.6, r - 0.6, water, 24)
    a.tube(a.stonework, HERE, 0, 0, 0, 13, 1.6, 1.0, STONES[2], 10)
    a.tube(a.props, HERE, 0, 0, 13, 15.6, 1.4, 0.1, GOLD, 8)
    a.solid(HERE, (0, 0, 1.2), (30, 30, 3.6))
    return a


def tree_deck():
    """A plank platform round the great tree, braced from below, with a stair down to the -Y side."""
    a = City("TreeDeck", 512)
    top, inner, outer, n = 17, 8.0, 18.0, 16
    for i in range(n):
        t0, t1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
        pts = [(math.cos(t) * r, math.sin(t) * r, top) for r, t in ((inner, t0), (outer, t0), (outer, t1), (inner, t1))]
        a.add(a.body, HERE, pts + [(p[0], p[1], top - 0.9) for p in pts],
              [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (3, 7, 4, 0), (0, 4, 5, 1), (2, 6, 7, 3)], LIGHTWOOD if i % 2 else OAK2)
        mid = (t0 + t1) / 2
        a.solid(frame(0, 0, 0, mid), ((inner + outer) / 2, 0, top - 0.45), (outer - inner, 2 * PI * outer / n, 0.9))
        a.beam(HERE, (math.cos(t0) * inner, math.sin(t0) * inner, top - 8), (math.cos(t0) * (outer - 2), math.sin(t0) * (outer - 2), top - 0.9),
               0.9, 0.9, OAK, (-math.sin(t0), math.cos(t0), 0))
        if i != 11 and i != 12:
            a.beam(HERE, (math.cos(t0) * (outer - 0.4), math.sin(t0) * (outer - 0.4), top + 3.4),
                   (math.cos(t1) * (outer - 0.4), math.sin(t1) * (outer - 0.4), top + 3.4), 0.5, 0.5, OAK, (0, 0, 1), a.props)
            a.box(a.props, HERE, (math.cos(t0) * (outer - 0.4), math.sin(t0) * (outer - 0.4), top + 1.8), (0.6, 0.6, 3.6), OAK2)
        if i % 4 == 0:
            a.box(a.glow, HERE, (math.cos(t0) * (outer - 0.4), math.sin(t0) * (outer - 0.4), top + 4.4), (1.0, 1.0, 1.3), GLOW, 0.15)
    steps = 17
    for i in range(steps):
        y, z = -outer - (steps - i) * 1.5 + 1.2, (i + 1) * top / steps
        a.box(a.body, HERE, (0, y, z - 0.45), (6, 1.8, 0.9), LIGHTWOOD)
        a.solid(HERE, (0, y, z - 0.6), (6, 1.8, 1.2))
    for sx in (-3.2, 3.2):
        a.beam(HERE, (sx, -outer - steps * 1.5 + 1, 0), (sx, -outer + 1, top - 0.5), 0.7, 0.9, OAK, (1, 0, 0))
        a.beam(HERE, (sx, -outer - steps * 1.5 + 1, 4), (sx, -outer + 1, top + 3.4), 0.4, 0.4, OAK2, (1, 0, 0), a.props)
    return a


LIFE = [tree_deck(), stall2("StallGold", CLOTHS["Gold"], 0), stall2("StallPurple", CLOTHS["Purple"], 1),
        stall2("StallTeal", CLOTHS["Teal"], 2), stall2("StallOrange", CLOTHS["Orange"], 3),
        cart(), lamp2(), bench2(), cargo(), signpost(),
        person("FolkRed", hexc("B0443C"), hexc("5B3A27")), person("FolkBlue", hexc("3E62A8"), hexc("D8B060"), hexc("7A5030")),
        person("FolkGreen", hexc("4C8A4E"), hexc("8A3A2A"), None, True), person("FolkPlum", hexc("7A5298"), hexc("2E2430"), hexc("C9A04A"), True),
        beast("Sheep", hexc("EDE6DA"), hexc("4A3E3A"), 1.0), beast("Cow", hexc("9A6A4A"), hexc("E8DCCB"), 1.35),
        crops("CropGreen", hexc("5FA548"), None), crops("CropGold", hexc("C9A03C"), hexc("E8C860")), crops("CropRed", hexc("4C8E3E"), hexc("D9503A")),
        fence(), haystack(), flowerbed(), hedge(), windmill(), fountain_small()]
