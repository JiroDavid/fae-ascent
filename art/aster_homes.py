"""The many small houses of Aster: narrow, gabled, L shaped and towered, in six roof colours."""

REDS = tints("C0503C", "CF6248", "AE4534", "D9704F")
ORANGES = tints("D0803A", "DE9348", "BD7030", "E8A357")
BLUES = tints("3D6FC0", "4B80CE", "3361AE", "5A90D8")
PURPLES = tints("7A58A8", "8A68B8", "6C4C98", "9A7AC6")
TEALS = tints("2F8F88", "3EA29A", "277E78", "50B2A8")
MOSSY = tints("4E8A46", "5E9C52", "437A3C", "70AC60")
WALLS = tints("F6E7C6", "F1DCC0", "F9F0DA", "EAD0B4", "E4E2D2", "F3D9C8")


def walls_of(a, cx, cy, w, d, z0, h, plaster, front="", shutters=None, sides="ww", back="bwb"):
    """A light timber framed storey: body, corner posts, rails and windows."""
    a.box(a.body, HERE, (cx, cy, z0 + h / 2), (w, d, h), plaster)
    for key, (f, length) in a.faces(HERE, cx, cy, z0, w, d).items():
        pattern = front if key == "f" else back if key == "b" else sides
        for x in (-length / 2, length / 2):
            a.box(a.body, f, (x, -0.15, h / 2), (0.8, 0.5, h), OAK)
        for z in (0.35, h - 0.35):
            a.box(a.body, f, (0, -0.25, z), (length + 0.5, 0.55, 0.7), OAK)
        if not pattern:
            continue
        step = length / len(pattern)
        for i, kind in enumerate(pattern):
            x = -length / 2 + (i + 0.5) * step
            if i:
                a.box(a.body, f, (x - step / 2, -0.15, h / 2), (0.55, 0.45, h), OAK)
            if kind == "w":
                a.win(f, x, h * 0.54, min(3.2, step - 2.0), h * 0.46, shutters if step > 7.6 else None, False, -0.05)
            elif kind == "x":
                a.beam(f, (x - step / 2 + 0.3, -0.2, 0.7), (x + step / 2 - 0.3, -0.2, h - 0.7), 0.5, 0.4, OAK2)
                a.beam(f, (x + step / 2 - 0.3, -0.18, 0.7), (x - step / 2 + 0.3, -0.18, h - 0.7), 0.5, 0.4, OAK2)
            elif kind == "b":
                a.beam(f, (x - step / 2 + 0.3, -0.2, 0.7), (x + step / 2 - 0.3, -0.2, h - 0.7), 0.5, 0.4, OAK2)
            elif kind == "d":
                a.box(a.body, f, (x, -0.35, 4.0), (4.0, 0.5, 8.0), OAK2)
                a.box(a.stonework, f, (x, -0.55, 8.4), (5.2, 1.0, 1.0), STONES[2], 0.2)
                for s in (-1, 1):
                    a.box(a.stonework, f, (x + s * 2.4, -0.5, 4.0), (0.8, 0.9, 8.0), STONES[1], 0.2)
                a.box(a.props, f, (x + 1.2, -0.75, 4.2), (0.45, 0.3, 0.45), GOLD)
                a.box(a.stonework, f, (x, -1.4, 0.3), (6.0, 2.0, 0.6), STONES[1])
    a.solid(HERE, (cx, cy, z0 + h / 2), (w - 0.5, d - 0.5, h), True)


def plinth(a, cx, cy, w, d):
    a.box(a.stonework, HERE, (cx, cy, -1.6), (w + 0.6, d + 0.6, 5.4), MORTAR)
    for key, (f, length) in a.faces(HERE, cx, cy, 0, w + 0.6, d + 0.6).items():
        a.stones(f, -length / 2, length / 2, -2.5, 1.2, (), 4.8, 1.9)


def roof_of(a, cx, cy, z, w, d, rise, colours, axis, plaster):
    if axis == "x":
        a.gable(HERE, cx, cy, z, w, d, rise, colours, 1.7, 1.0, plaster, 3.8, True)
    else:
        a.gable(frame(cx, cy, 0, PI / 2), 0, 0, z, d, w, rise, colours, 1.7, 1.0, plaster, 3.8, True)


def small_stack(a, x, y, z0, top):
    a.box(a.stonework, HERE, (x, y, (z0 + top) / 2), (2.4, 2.4, top - z0), STONES[3], 0.15)
    a.box(a.stonework, HERE, (x, y, top + 0.3), (3.2, 3.2, 0.7), STONES[2])
    a.box(a.stonework, HERE, (x, y, top + 1.2), (1.1, 1.1, 1.4), TERRA[2])


def cottage(name, w, d, floors, roof, axis, plaster=0, shutters=None, rise=None, jet=1.4, extra=None):
    a = City(name, 512)
    colour = WALLS[plaster]
    plinth(a, 0, 0, w, d)
    z = 1.2
    walls_of(a, 0, 0, w, d, z, 9.4, colour, "wdw" if w > 17 else "dw", shutters)
    z += 9.4
    for level in range(1, floors):
        grow = jet * level
        walls_of(a, 0, -grow / 4, w + grow, d + grow / 2, z, 8.6, WALLS[(plaster + level) % 6],
                 "wxw" if w > 17 else "ww", shutters)
        for i in range(3):
            x = -w / 2 + 1 + i * (w - 2) / 2
            a.box(a.body, HERE, (x, -d / 2 - grow / 2, z - 0.4), (0.8, 1.6, 0.8), OAK)
        z += 8.6
    top_w, top_d = w + jet * (floors - 1), d + jet * (floors - 1) / 2
    rise = rise or (top_d if axis == "x" else top_w) * 0.66
    cy = -jet * (floors - 1) / 4
    roof_of(a, 0, cy, z, top_w, top_d, rise, roof, axis, colour)
    if axis == "y":
        a.win(frame(0, cy - top_d / 2, z, 0), 0, rise * 0.3, 2.6, min(4.0, rise * 0.3), None, False, -0.2)
    small_stack(a, w * 0.26, d * 0.16, z + 1, z + rise + 2.5)
    if extra:
        extra(a, w, d, z, roof, colour)
    return a


def with_wing(side):
    """A lower wing out of one flank, making an L."""
    def add(a, w, d, z, roof, colour):
        x = side * (w / 2 + 5)
        plinth(a, x, d * 0.12, 10, d * 0.72)
        walls_of(a, x, d * 0.12, 10, d * 0.72, 1.2, 9.4, colour, "w", None, "w", "b")
        roof_of(a, x, d * 0.12, 10.6, 10, d * 0.72, 7, roof, "y", colour)
    return add


def with_turret(a, w, d, z, roof, colour):
    x, y = -w / 2 - 0.5, -d / 2 - 0.5
    a.tube(a.stonework, HERE, x, y, 9, 13, 1.2, 4.0, STONES[1], 10)
    a.tube(a.body, HERE, x, y, 13, z + 6, 4.0, 4.0, colour, 10)
    for zz in (13, z - 1, z + 6):
        a.tube(a.body, HERE, x, y, zz - 0.4, zz + 0.4, 4.3, 4.3, OAK, 10)
    for k, zz in enumerate((17, z + 2)):
        a.win(frame(x, y - 4.05, 0, 0), 0, zz, 2.2, 3.8, None, False, 0.0)
        a.win(frame(x - 4.05, y, 0, -PI / 2), 0, zz, 2.2, 3.8, None, False, 0.0)
    a.cone(HERE, x, y, z + 6.4, 5.2, 13, roof, 6, 12, False)


def with_dormers(a, w, d, z, roof, colour):
    for x in (-w / 4, w / 4):
        a.dormer(HERE, x, -d / 2 + 2.5, z + 2.2, roof)


def with_shop(cloth):
    def add(a, w, d, z, roof, colour):
        f = frame(0, -d / 2 - 0.4, 0)
        a.awning(f, 0, 10.2, w - 3, 4.6, cloth, False)
        a.table(f, w / 4, -3.0, w / 2 - 3, 2.6, True, 2.8)
    return add


COTTAGES = [
    cottage("CotRed", 18, 16, 2, REDS, "y", 0, SHUT["brown"]),
    cottage("CotBlue", 20, 16, 2, BLUES, "x", 2, SHUT["blue"], None, 1.4, with_dormers),
    cottage("CotPurple", 15, 15, 3, PURPLES, "y", 1, None),
    cottage("CotTeal", 22, 17, 2, TEALS, "x", 3, SHUT["teal"], None, 1.4, with_shop(hexc("E2A93A"))),
    cottage("CotOrange", 14, 16, 2, ORANGES, "y", 5, SHUT["red"]),
    cottage("CotGreen", 18, 15, 1, MOSSY, "x", 4, SHUT["brown"], 12),
    cottage("CotEllRed", 16, 17, 2, REDS, "x", 4, SHUT["teal"], None, 1.0, with_wing(1)),
    cottage("CotEllBlue", 15, 16, 2, BLUES, "y", 0, None, None, 1.0, with_wing(-1)),
    cottage("CotTower", 18, 17, 3, PURPLES, "x", 2, None, None, 1.0, with_turret),
    cottage("CotShop", 19, 16, 2, ORANGES, "x", 1, None, None, 1.4, with_shop(RED)),
    cottage("CotTall", 13, 14, 3, TEALS, "y", 3, SHUT["red"]),
    cottage("CotBarn", 24, 18, 1, ORANGES, "x", 5, None, 15),
]
