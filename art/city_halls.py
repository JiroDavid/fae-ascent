"""The enterable trade buildings. Each is built at its real size: width, depth; ground floor 18 high."""

H = 18  # ground floor ceiling


def guild():
    """Adventurers' HQ: jettied, two floors, three gables, cupola and weathervane, banners and a notice board."""
    a = City("GuildHall")
    w, d = 68, 56
    a.shell(w, d, H, 14, (-25, -16, 16, 25), (-20, 0, 20), 3, SHUT["red"])
    a.upper(HERE, 0, 0, H + 0.8, w + 3, d + 3, 13, {"f": "bwwxxwwb", "b": "xwbwwbwx", "l": "bwxwxwb", "r": "bwxwxwb"}, PLASTERS[0], SHUT["red"], True)
    z = H + 13.8
    a.upper(HERE, 0, 0, z, w - 4, d - 6, 12, {"f": "xwbwwbwx", "b": "bwxwwxwb", "l": "xwbwbwx", "r": "xwbwbwx"}, PLASTERS[2], None, False, False)
    z += 12
    a.roofing(HERE, 0, 0, z, w - 4, d - 6, 24, SLATEB, "x", 3.4, 2.4)
    a.roofing(HERE, 0, -9, z, 30, d - 12, 20, SLATEB, "y", 2.0, 1.4)
    a.gable_front(HERE, 0, -9 - (d - 12) / 2, z, 30, 20)
    for x in (-23, 23):
        a.dormer(HERE, x, -(d - 6) / 2 + 5, z + 5, SLATEB)
    # cupola with a weathervane
    top = z + 23
    for sx in (-1, 1):
        for sy in (-1, 1):
            a.box(a.body, HERE, (sx * 3.4, sy * 3.4, top + 5), (1.0, 1.0, 10), OAK)
    a.box(a.body, HERE, (0, 0, top + 0.5), (9, 9, 1.4), OAK2)
    a.box(a.body, HERE, (0, 0, top + 10), (9.4, 9.4, 1.0), OAK)
    a.tube(a.props, HERE, 0, 0, top + 4, top + 8, 2.2, 1.2, GOLD, 10)
    a.pyramid(HERE, 0, 0, top + 10.4, 7, 13, SLATEB, 4)
    a.box(a.props, HERE, (0, 0, top + 28), (7, 0.3, 0.4), IRON)
    a.box(a.props, HERE, (2.6, 0, top + 29.4), (2.6, 0.3, 2.2), GOLD)
    front = frame(0, -d / 2 - 1.5, 0)
    a.banner(HERE, 0, -d / 2 - 2.2, H + 19, 8, 17, RED)
    for s in (-1, 1):
        a.banner(HERE, s * 17, -d / 2 - 2.0, H + 11, 5, 12, RED)
        a.bunting(front, s * 34, s * 8, H + 1.0, 14)
        a.box(a.props, HERE, (s * 9.6, -d / 2 - 1.4, 9), (1.2, 1.4, 1.8), GLOW, 0.3)
    # notice board and benches by the door
    for x in (-33, -23):
        a.box(a.props, HERE, (x, -d / 2 - 3, 4), (0.8, 0.8, 8), OAK)
    a.box(a.props, HERE, (-28, -d / 2 - 3, 6), (11, 0.6, 5), LIGHTWOOD)
    for i in range(6):
        a.box(a.props, HERE, (-31.5 + i % 3 * 3.5, -d / 2 - 3.4, 7.2 - i // 3 * 2.4), (2.4, 0.15, 1.9), STRIPE)
    a.solid(HERE, (-28, -d / 2 - 3, 4), (11, 1, 8))
    a.ivy(frame(0, -d / 2, 0), 31, 0, 3, 24, 60)
    a.flag(HERE, -26, 0, z + 22, RED, 9)
    a.stack(HERE, 24, 10, z + 4, z + 34, 4.4)
    return a


def smithy():
    """Brannoc's Forge: stone and timber under slate, an open forge lean-to, great chimney and a water wheel."""
    a = City("Smithy")
    w, d = 46, 40
    a.shell(w, d, H, 12, (-15,), (-10, 10), 2)
    a.upper(HERE, 0, 0, H + 0.8, w + 2.4, d + 2.4, 12, {"f": "bwxwb", "b": "xwbwx", "l": "bwxb", "r": "bwxb"}, PLASTERS[1])
    z = H + 12.8
    a.roofing(HERE, 0, 0, z, w + 2.4, d + 2.4, 21, SLATEB, "x", 3.2, 2.2)
    a.dormer(HERE, -8, -d / 2 + 3, z + 4, SLATEB)
    # shields and tools hung on the upper wall
    f = frame(0, -d / 2 - 1.2, H + 0.8)
    for x, c in ((-13, RED), (-7.5, SHUT["blue"])):
        a.tube(a.props, f @ frame(x, -0.5, 6, 0) @ Matrix.Rotation(PI / 2, 4, "X"), 0, 0, -0.3, 0.3, 2.4, 2.4, c, 8)
        a.box(a.props, f, (x, -0.9, 6), (1.2, 0.4, 1.2), GOLD, 0.2)
    # the forge lean-to on the right, open on three sides
    lx = w / 2 + 12
    for y in (-d / 2, -2, d / 2 - 6):
        a.box(a.body, HERE, (lx + 9.5, y, 6.5), (1.4, 1.4, 14), OAK)
        a.solid(HERE, (lx + 9.5, y, 6.5), (1.4, 1.4, 14))
        a.beam(HERE, (lx + 9.5, y, 10), (lx + 6, y, 13.4), 0.8, 0.8, OAK2)
    a.gable(HERE, lx - 1, -3, 13.5, 24, d - 2, 7, SLATEB, 1.8, 1.2, None, 2.6, True)
    for y in (-d / 2 + 6,):
        a.box(a.stonework, HERE, (lx + 1, 10, 3.4), (12, 9, 7), MORTAR)
        a.stones(frame(lx + 1, 5.5, 0), -6, 6, 0, 7, [(-3.2, 3.2, 1.2, 5.4)])
        a.glow.box((lx + 1, 5.3, 3.3), (6.0, 0.3, 4.0), hexc("FF7A2A"))
        a.box(a.stonework, HERE, (lx + 1, 5.6, 7.6), (13, 2.4, 1.2), STONES[3], 0.2)
        a.solid(HERE, (lx + 1, 10, 4), (12, 9, 8))
    a.stack(HERE, lx + 1, 12, 7, z + 30, 6.0)
    a.box(a.props, HERE, (lx - 2, -7, 1.6), (3.2, 3.2, 3.2), OAK2)
    a.box(a.props, HERE, (lx - 2, -7, 3.9), (6.6, 2.4, 1.5), IRON, 0.3)
    a.box(a.props, HERE, (lx + 2.2, -7, 4.1), (2.2, 1.1, 0.9), IRON, 0.2)
    a.solid(HERE, (lx - 2, -7, 2.3), (6.6, 3, 4.6))
    a.table(HERE, lx - 3, -d / 2 + 1, 11, 3.6, False)
    for i in range(5):
        a.box(a.props, HERE, (lx - 7 + i * 2, -d / 2 + 1, 3.8), (0.5, 2.8, 0.25), CAP[1])
    a.box(a.props, HERE, (lx + 9, -d / 2 + 8, 7), (0.6, 10, 0.7), OAK)
    for i in range(6):
        y = -d / 2 + 4 + i * 1.7
        a.box(a.props, HERE, (lx + 8.4, y, 4.2), (0.25, 0.55, 8), CAP[1])
        a.box(a.props, HERE, (lx + 8.3, y, 6.8), (0.45, 1.6, 0.45), OAK)
    a.barrel(HERE, lx + 6, -d / 2 - 2, 1.6, 4)
    a.barrel(HERE, lx + 2.4, -d / 2 - 3, 1.3, 3.2)
    a.crate(HERE, lx - 11, -d / 2 - 3, 3)
    # the water wheel in its stone trough on the left
    wx = -w / 2 - 4.5
    a.box(a.stonework, HERE, (wx, 2, 1.2), (8, 22, 2.4), STONES[1], 0.3)
    a.box(a.props, HERE, (wx, 2, 2.5), (6, 20, 0.2), hexc("4E9AC8"))
    a.solid(HERE, (wx, 2, 1.2), (8, 22, 2.4))
    hub = frame(wx, 2, 12, 0)
    for side in (-2.2, 2.2):
        for i in range(20):
            t0, t1 = 2 * PI * i / 20, 2 * PI * (i + 1) / 20
            a.beam(hub, (side, math.cos(t0) * 10, math.sin(t0) * 10), (side, math.cos(t1) * 10, math.sin(t1) * 10), 1.0, 0.7, OAK, (1, 0, 0), a.props)
        for i in range(8):
            t = 2 * PI * i / 8
            a.beam(hub, (side, 0, 0), (side, math.cos(t) * 10, math.sin(t) * 10), 0.7, 0.6, OAK2, (1, 0, 0), a.props)
    for i in range(16):
        t = 2 * PI * i / 16
        a.box(a.props, hub, (0, math.cos(t) * 10.6, math.sin(t) * 10.6), (5.4, 1.8, 0.45), LIGHTWOOD, tilt=Matrix.Rotation(t - PI / 2, 3, "X"))
    a.box(a.props, hub, (1.5, 0, 0), (9, 1.6, 1.6), IRON, 0.3)
    a.hanging_sign(frame(0, -d / 2, 0), 9.5, 16.5, "anvil")
    return a


def bakery():
    """Honeycrust: warm and low, a domed outdoor oven with its own chimney, striped awnings and produce."""
    a = City("Bakery")
    w, d = 46, 40
    a.shell(w, d, H, 12, (-15, 15), (0,), 2, SHUT["brown"])
    a.upper(HERE, 0, 0, H + 0.8, w + 2.4, d + 2.4, 12, {"f": "bwxwb", "b": "xwbwx", "l": "bwwb", "r": "bwwb"}, PLASTERS[2], SHUT["brown"], True)
    z = H + 12.8
    a.roofing(HERE, 0, 0, z, w + 2.4, d + 2.4, 20, TERRA, "x", 3.2, 2.2)
    a.roofing(HERE, 10, -6, z, 22, d - 8, 15, TERRA, "y", 2.0, 1.2)
    a.gable_front(HERE, 10, -6 - (d - 8) / 2, z, 22, 15)
    a.dormer(HERE, -12, -d / 2 + 3, z + 4, TERRA)
    f = frame(0, -d / 2 - 0.3, 0)
    a.awning(f, 15, 14.2, 13, 7, RED)
    a.table(f, 15, -5.2, 11, 3.6, True)
    a.table(f, -15, -5.2, 10, 3.6, True)
    a.awning(f, -15, 14.2, 12, 6, hexc("D98A2B"), False)
    # the oven house on the left
    ox = -w / 2 - 8
    a.box(a.stonework, HERE, (ox, -8, 2.6), (13, 13, 5.2), MORTAR)
    a.stones(frame(ox, -14.5, 0), -6.5, 6.5, 0, 5.2)
    for k, (r, zz) in enumerate(((6.6, 5.2), (5.8, 7.6), (4.4, 9.8), (2.4, 11.4))):
        a.tube(a.stonework, HERE, ox, -8, zz, zz + 2.4, r, r * 0.74, TERRA[k % 3], 14)
    a.glow.box((ox, -14.55, 7.0), (4.2, 0.4, 3.0), hexc("FF8A2E"))
    for i in range(9):
        t = PI * i / 8
        a.box(a.stonework, HERE, (ox + math.cos(t) * 2.9, -14.7, 7.0 + math.sin(t) * 2.6), (1.3, 1.0, 1.1), STONES[2], 0.2, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    a.solid(HERE, (ox, -8, 6), (13, 13, 12))
    a.stack(HERE, ox, -5, 11, z + 22, 4.2)
    for i in range(5):
        a.props.blob(Vector((ox - 3 + i * 1.5, -15.6, 5.6)), 0.8, AMBER[i % 4], 0.6)
    a.barrel(HERE, ox + 8, -17, 1.4, 3.4)
    a.crate(HERE, ox - 5, -17, 2.8)
    a.hanging_sign(frame(0, -d / 2, 0), 9, 16.8, "loaf")
    a.stack(HERE, 16, 8, z + 4, z + 26, 3.6)
    a.ivy(frame(0, -d / 2, 0), 21, 0, 2.5, 16, 34)
    return a


def tavern():
    """The Gilded Ladle: deep jetties, a long balcony, lanterns, casks and tables outside."""
    a = City("Tavern")
    w, d = 58, 46
    a.shell(w, d, H, 12, (-22, -14, 14, 22), (-14, 14), 2, SHUT["teal"])
    a.upper(HERE, 0, 0, H + 0.8, w + 4, d + 4, 12.5, {"f": "bwxwwxwb", "b": "xwbwwbwx", "l": "bwxwb", "r": "bwxwb"}, PLASTERS[1], SHUT["teal"], True)
    z = H + 13.3
    a.upper(HERE, -6, 0, z, w - 16, d, 11, {"f": "xwbwbwx", "b": "bwxwxwb", "l": "xwbwx", "r": "xwbwx"}, PLASTERS[0], None, False, True)
    a.roofing(HERE, -6, 0, z + 11, w - 16, d, 22, TERRA, "x", 3.0, 2.0)
    a.roofing(HERE, 21, 0, z, 20, d + 4, 17, TERRA, "y", 2.4, 1.6)
    a.gable_front(HERE, 21, -(d + 4) / 2, z, 20, 17)
    for x in (-18, 2):
        a.dormer(HERE, x, -d / 2 + 4, z + 15, TERRA)
    a.balcony(HERE, -9, -d / 2 - 2.0, H + 1.4, 30, 4.2)
    f = frame(0, -d / 2, 0)
    a.hanging_sign(f, 9.5, 17, "mug")
    for x in (-22, 22):
        a.table(f, x, -9, 7, 5, False)
        a.props.blob(f @ Vector((x, -9, 4.2)), 0.7, GOLD)
        for s in (-1, 1):
            a.box(a.props, f, (x, -9 + s * 4.2, 2.0), (7, 1.5, 0.5), OAK2)
            a.box(a.props, f, (x, -9 + s * 4.2, 1.0), (5.5, 0.5, 2.0), OAK)
    for x, y, zz in ((31.5, -18, 0), (31.5, -14.6, 0), (31.5, -16.3, 3.4)):
        a.barrel(HERE, x, y, 1.7, 3.6, zz)
    for s in (-1, 1):
        a.box(a.props, f, (s * 8.4, -1.6, 10), (1.2, 1.4, 1.8), GLOW, 0.3)
    a.stack(HERE, -26, 8, z + 8, z + 42, 4.4)
    a.stack(HERE, 14, 12, z + 6, z + 32, 3.6)
    return a


def inn():
    """Lantern Inn: a tall house of rooms with galleries, a row of dormers and a stair to the upper door."""
    a = City("Inn")
    w, d = 58, 46
    a.shell(w, d, H, 12, (-21, -13, 13, 21), (-14, 14), 2, SHUT["blue"])
    a.upper(HERE, 0, 0, H + 0.8, w + 3, d + 3, 12, {"f": "wbwxxwbw", "b": "xwbwwbwx", "l": "bwxwb", "r": "bwxwb"}, PLASTERS[2], SHUT["blue"], True)
    z = H + 12.8
    a.upper(HERE, 0, 0, z, w + 1, d, 12, {"f": "wxwbbwxw", "b": "bwxwwxwb", "l": "xwbwx", "r": "xwbwx"}, PLASTERS[0], SHUT["blue"], False, True)
    z += 12
    a.roofing(HERE, 0, 0, z, w + 1, d, 24, SLATEB, "x", 3.2, 2.2)
    for x in (-18, 0, 18):
        a.dormer(HERE, x, -d / 2 + 4, z + 5, SLATEB)
    a.gallery(HERE, -30, 30, -d / 2 - 4.6, z - 12 + 0.3, 6.0, TERRA, False)
    for x in (-28, -14, 14, 28):
        a.beam(HERE, (x, -d / 2 - 0.5, H - 6), (x, -d / 2 - 6.5, H - 0.4), 0.9, 0.9, OAK2, (1, 0, 0))
    f = frame(0, -d / 2, 0)
    a.hanging_sign(f, -9.5, 16.8, "mug")
    for s in (-1, 1):
        a.box(a.props, f, (s * 8.4, -1.6, 10), (1.2, 1.4, 1.8), GLOW, 0.3)
    a.stack(HERE, -20, 10, z + 8, z + 34, 3.8)
    a.stack(HERE, 20, 10, z + 8, z + 34, 3.8)
    a.ivy(f, -27, 0, 3, 22, 50)
    return a


def store():
    """The trading post: a wide shopfront under awnings, a hoist gable, goods stacked everywhere."""
    a = City("TradingPost")
    w, d = 48, 42
    a.shell(w, d, H, 12, (-15, 15), (0,), 2)
    a.upper(HERE, 0, 0, H + 0.8, w + 2.4, d + 2.4, 12, {"f": "bwxxwb", "b": "xwbbwx", "l": "bwwb", "r": "bwwb"}, PLASTERS[3], SHUT["teal"], False)
    z = H + 12.8
    a.roofing(HERE, 0, 0, z, w + 2.4, d + 2.4, 24, TERRA, "y", 3.0, 2.0)
    a.gable_front(HERE, 0, -(d + 2.4) / 2, z, w, 24)
    f = frame(0, -d / 2 - 0.3, 0)
    a.awning(f, -15, 14.6, 14, 7.5, hexc("3E72B8"))
    a.awning(f, 15, 14.6, 14, 7.5, hexc("3E8F62"))
    a.table(f, -15, -5.6, 12, 3.6, True)
    a.table(f, 15, -5.6, 12, 3.6, True)
    a.beam(HERE, (0, -d / 2, z + 16), (0, -d / 2 - 9, z + 16), 1.2, 1.2, OAK, (1, 0, 0))
    a.box(a.props, HERE, (0, -d / 2 - 8.4, z + 10), (0.25, 0.25, 12), IRON)
    a.crate(HERE, 0, -d / 2 - 8.4, 3.8, z + 2)
    for x, y, s, zz in ((-28, -16, 3.6, 0), (-28, -11.8, 3.0, 0), (-28, -14, 2.8, 3.6), (28, -16, 3.4, 0)):
        a.crate(HERE, x, y, s, zz)
    a.barrel(HERE, 28, -10, 1.7, 4)
    a.barrel(HERE, 28.4, -5.8, 1.4, 3.4)
    for i in range(6):
        a.props.blob(Vector((-27 + (i % 3) * 1.6, -5 - (i // 3) * 1.8, 1.2)), 1.3, AMBER[i % 4], 0.9)
    a.hanging_sign(frame(0, -d / 2, 0), 9, 16.8, "crate")
    a.stack(HERE, 14, 10, z + 6, z + 30, 3.6)
    return a


def library():
    """The library: tall arched windows, a slate roof and a round stair tower with a cone cap."""
    a = City("Library")
    w, d = 52, 42
    a.shell(w, d, H, 12, (-19, -11, 11, 19), (-14, 0, 14), 3)
    a.upper(HERE, 0, 0, H + 0.8, w + 2.4, d + 2.4, 16, {"f": "xwwwwwwx", "b": "xwwwwwwx", "l": "bwwwb", "r": "bwwwb"}, PLASTERS[2])
    z = H + 16.8
    a.roofing(HERE, 0, 0, z, w + 2.4, d + 2.4, 22, SLATEB, "x", 3.0, 2.0)
    for x in (-13, 13):
        a.dormer(HERE, x, -d / 2 + 4, z + 5, SLATEB)
    tx, ty, r = w / 2 + 2, 8, 10
    a.tube(a.stonework, HERE, tx, ty, -3, z + 20, r - 0.4, r - 0.4, MORTAR, 16)
    for row in range(int((z + 23) / 2.6)):
        for i in range(16):
            t = (i + 0.5 * (row % 2)) * 2 * PI / 16
            a.box(a.stonework, frame(tx, ty, 0, t), (r, 0, -2 + row * 2.6), (0.6, 2 * PI * r / 16 - 0.22, 2.42), rng.choice(STONES))
    a.solid(HERE, (tx, ty, z / 2 + 8), (r * 1.6, r * 1.6, z + 24), True)
    for k, zz in enumerate((10, 26, 42)):
        t = -PI / 2 + k * 0.5
        a.win(frame(tx + math.cos(t) * (r + 0.4), ty + math.sin(t) * (r + 0.4), 0, t + PI / 2), 0, zz, 2.6, 6.5)
    a.tube(a.stonework, HERE, tx, ty, z + 20, z + 22, r + 1.4, r + 1.4, STONES[2], 16)
    a.cone(HERE, tx, ty, z + 22, r + 3, 26, SLATEB, 11, 28)
    a.hanging_sign(frame(0, -d / 2, 0), -9.5, 16.8, "book")
    a.ivy(frame(0, -d / 2, 0), -24, 0, 3, 26, 60)
    return a


def tailor():
    """Threadwell: a bright gabled shop with dyed cloth on lines and bolts on the sill."""
    a = City("Tailor")
    w, d = 42, 38
    a.shell(w, d, H, 12, (-13, 13), (0,), 2, SHUT["red"])
    a.upper(HERE, 0, 0, H + 0.8, w + 2.4, d + 2.4, 12, {"f": "bwxwb", "b": "xwbwx", "l": "bwwb", "r": "bwwb"}, PLASTERS[0], SHUT["red"], True)
    z = H + 12.8
    a.upper(HERE, 0, 0, z, w - 2, d, 10, {"f": "xwwx", "b": "bwwb", "l": "xwx", "r": "xwx"}, PLASTERS[2], None, False, False)
    a.roofing(HERE, 0, 0, z + 10, w - 2, d, 24, tints("6C5590", "7A62A0", "5E4A80", "866EAC"), "y", 3.0, 2.0)
    a.gable_front(HERE, 0, -d / 2, z + 10, w - 2, 24)
    f = frame(0, -d / 2 - 0.3, 0)
    a.awning(f, -13, 14.4, 12, 6.5, hexc("8E4A8C"))
    a.awning(f, 13, 14.4, 12, 6.5, hexc("2F8C86"))
    for i, c in enumerate(tints("C0455C", "3E72B8", "E0A93A", "4AA078", "7C55B8")):
        a.box(a.props, f, (-18 + i * 2.4, -3.2, 3.4), (2.0, 4.6, 1.6), c, 0.4)
    a.table(f, -13, -3.4, 12.6, 5, False, 2.4)
    for x in (22, 34):
        a.box(a.props, HERE, (x, -14, 6.5), (0.8, 0.8, 13), OAK)
    a.box(a.props, HERE, (28, -14, 12.6), (13, 0.2, 0.2), OAK)
    for i, c in enumerate(tints("C0455C", "E0A93A", "3E72B8", "4AA078")):
        a.box(a.props, HERE, (23.6 + i * 2.9, -14, 8.6), (2.4, 0.25, 7.6), c)
    a.hanging_sign(frame(0, -d / 2, 0), 9, 16.8, "needle")
    a.stack(HERE, -12, 8, z + 14, z + 36, 3.4)
    return a


HALLS = [guild(), smithy(), bakery(), tavern(), inn(), store(), library(), tailor()]
