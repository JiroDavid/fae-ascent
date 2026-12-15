"""The connected townhouses: cross gables, galleries over passages, outside stairs, shopfronts. Big enough to read as a city."""

GH = 14  # ground storey


def town1():
    """Corner house: stone below, a jettied floor and a great front gable beside a lower wing."""
    a = City("Town1")
    a.ground(HERE, 0, 0, 40, 30, GH, (-10,), (6, 14), True, SHUT["brown"])
    a.upper(HERE, 0, 0, GH, 43, 33, 12, {"f": "bwxwwb", "b": "xwbbwx", "l": "bwwb", "r": "bwwb"}, PLASTERS[0], SHUT["brown"], True)
    a.roofing(HERE, -9, 0, GH + 12, 24, 33, 18, TERRA, "x", 2.6, 1.4)
    a.upper(HERE, 11, 0, GH + 12, 21, 33, 11, {"f": "xwx", "l": "bwxwb", "r": "bwxwb", "b": "xwx"}, PLASTERS[2], None, False, False)
    a.roofing(HERE, 11, 0, GH + 23, 21, 33, 19, TERRA, "y", 2.6, 1.6)
    a.gable_front(HERE, 11, -16.5, GH + 23, 21, 19)
    a.dormer(HERE, -12, -13, GH + 15, TERRA)
    a.stack(HERE, -16, 6, GH + 16, GH + 34, 3.8)
    a.barrel(HERE, -18.5, -18, 1.5, 3.6)
    a.crate(HERE, 18, -18, 2.8)
    return a


def town2():
    """Three joined houses of different heights with a stone stair up to the middle door."""
    a = City("Town2")
    for i, (x, w, up, roof, colour, shutters) in enumerate((
        (-19, 19, 24, SLATEB, PLASTERS[1], SHUT["red"]),
        (0, 19, 12, TERRA, PLASTERS[0], SHUT["teal"]),
        (18, 17, 21, TERRA, PLASTERS[2], SHUT["blue"]),
    )):
        a.ground(HERE, x, 0, w, 28, GH, (x * 0 + (-3 if i == 0 else 0),) if i != 1 else (), (4,) if i == 0 else (), i != 1, shutters)
        z = GH
        floors = up // 11 or 1
        for level in range(floors):
            a.upper(HERE, x, -0.6 - level * 0.4, z, w + 1.0, 29 + level * 0.6, up / floors, {"f": "wxw" if level else "bwb", "b": "xwx", "l": "bwwb" if i == 0 else "", "r": "bwwb" if i == 2 else ""}, colour, shutters, level == 0, level == 0)
            z += up / floors
        a.roofing(HERE, x, -1, z, w + 1.0, 30, 15 + i % 2 * 2, roof, "y" if i == 0 else "x", 2.4, 0.6 if i else 1.2)
        if i == 0:
            a.gable_front(HERE, x, -16, z, w, 15)
        else:
            a.dormer(HERE, x, -12.5, z + 3, roof)
        a.stack(HERE, x + 5, 7, z + 4, z + 22, 3.2)
    a.outer_stair(HERE, 2, -30, -17.5, GH, 7)
    a.box(a.stonework, HERE, (1.5, -16.2, GH - 0.6), (9, 4, 1.2), STONES[1], 0.2)
    a.solid(HERE, (1.5, -16.2, GH - 0.6), (9, 4, 1.2))
    a.archdoor(frame(0, -15.3, GH), -1, 2.8, 6.0, 0.0, False)
    a.barrel(HERE, -12, -16.6, 1.5, 3.6)
    return a


def town3():
    """Two houses joined by a covered gallery high over the lane between them: walk under it."""
    a = City("Town3")
    for x, roof, colour, tall, axis in ((-24, TERRA, PLASTERS[0], 24, "y"), (23, SLATEB, PLASTERS[1], 24, "x")):
        a.ground(HERE, x, 0, 22, 30, GH, (x,) if False else (0,), (), True)
        a.upper(HERE, x, 0, GH, 24, 33, 12, {"f": "bwwb", "b": "xwwx", "l": "bwxwb", "r": "bwxwb"}, colour, SHUT["teal"], True)
        a.upper(HERE, x, 0, GH + 12, 23, 31, tall - 12, {"f": "xwx", "b": "xwx", "l": "bwwb", "r": "bwwb"}, PLASTERS[2], None, False, False)
        a.roofing(HERE, x, 0, GH + tall, 23, 31, 18, roof, axis, 2.6, 1.4)
        if axis == "y":
            a.gable_front(HERE, x, -15.5, GH + tall, 23, 18)
        else:
            a.dormer(HERE, x, -12.5, GH + tall + 3.5, roof)
        a.stack(HERE, x + (6 if x > 0 else -6), 8, GH + tall + 4, GH + tall + 24, 3.6)
    a.gallery(HERE, -12.5, 11.5, -5, GH + 1.0, 11, TERRA, False)
    for s, x in ((1, -13), (-1, 12)):
        a.beam(HERE, (x, -5, GH - 7), (x + s * 7, -5, GH - 0.4), 1.2, 1.2, OAK2, (0, 1, 0))
    a.hanging_sign(frame(-24, -16.5, 0), 6, 13, "crate")
    a.barrel(HERE, -33, -17.5, 1.5, 3.6)
    return a


def town4():
    """Tall narrow house: four floors, a balcony and a steep gable."""
    a = City("Town4")
    a.ground(HERE, 0, 0, 22, 24, GH, (-4,), (6,), True, SHUT["red"])
    a.upper(HERE, 0, 0, GH, 25, 27, 12, {"f": "bwwb", "b": "xwwx", "l": "bwxb", "r": "bwxb"}, PLASTERS[2], SHUT["red"], True)
    a.upper(HERE, 0, -0.5, GH + 12, 24, 27, 11, {"f": "xwx", "b": "xwx", "l": "bwwb", "r": "bwwb"}, PLASTERS[0], SHUT["red"], False, False)
    a.upper(HERE, 0, -0.5, GH + 23, 22, 25, 10, {"f": "wbw", "l": "xwx", "r": "xwx", "b": "xwx"}, PLASTERS[1], None, False, False)
    a.roofing(HERE, 0, -0.5, GH + 33, 22, 25, 22, SLATEB, "y", 2.6, 1.8)
    a.gable_front(HERE, 0, -13, GH + 33, 22, 22)
    a.balcony(HERE, 0, -14.2, GH + 12.6, 18, 4)
    a.stack(HERE, -7, 6, GH + 36, GH + 58, 3.4)
    a.ivy(frame(0, -12, 0), 9, 0, 2, 20, 40)
    return a


def town5():
    """An L of wings round a paved court with a timber gallery along the upper floor."""
    a = City("Town5")
    a.ground(HERE, -10, 8, 26, 24, GH, (0,), (), True)
    a.ground(HERE, 14, 0, 20, 40, GH, (0,), (), True, SHUT["brown"])
    a.upper(HERE, -10, 8, GH, 28, 26, 12, {"f": "xwwx", "b": "bwwb", "l": "bwwb"}, PLASTERS[1], SHUT["brown"], False, False)
    a.upper(HERE, 14, 0, GH, 22, 43, 13, {"f": "bwwb", "b": "xwwx", "l": "bwxwb", "r": "bwxwxwb"}, PLASTERS[0], SHUT["brown"], True)
    a.roofing(HERE, -11, 8, GH + 12, 28, 26, 16, TERRA, "x", 2.6, 1.2)
    a.roofing(HERE, 14, 0, GH + 13, 22, 43, 19, SLATEB, "y", 2.6, 1.8)
    a.gable_front(HERE, 14, -21.5, GH + 13, 22, 19)
    a.dormer(HERE, -12, -2, GH + 16, TERRA)
    # gallery over the court
    a.gallery(HERE, -23, 3, -9, GH + 0.2, 7, TERRA, True)
    a.outer_stair(HERE, -27, -20, -8, GH, 6)
    a.stack(HERE, -18, 12, GH + 16, GH + 34, 3.6)
    a.stack(HERE, 18, 10, GH + 18, GH + 36, 3.6)
    a.barrel(HERE, -20, -6, 1.5, 3.6)
    a.crate(HERE, -15, -6, 2.8)
    return a


def town6():
    """Merchant's house with a long striped shopfront."""
    a = City("Town6")
    a.ground(HERE, 0, 0, 36, 28, GH, (-12,), (), True)
    a.upper(HERE, 0, 0, GH, 39, 31, 12, {"f": "wbwwbw", "b": "xwbbwx", "l": "bwwb", "r": "bwwb"}, PLASTERS[3], SHUT["blue"], True)
    a.roofing(HERE, 0, 0, GH + 12, 39, 31, 21, SLATEB, "x", 3.0, 2.0)
    a.dormer(HERE, -10, -12, GH + 15.5, SLATEB)
    a.dormer(HERE, 10, -12, GH + 15.5, SLATEB)
    f = frame(0, -14.4, 0)
    a.awning(f, 6, 13, 21, 8, RED)
    a.table(f, 6, -6, 18, 4, True)
    a.win(frame(0, -14, 0), 6, 7.5, 12, 6)
    a.stack(HERE, 14, 6, GH + 16, GH + 36, 3.8)
    a.crate(HERE, 20, -17, 3)
    a.barrel(HERE, -19, -17, 1.6, 3.8)
    return a


def town7():
    """An archway through the house to the yard behind, two floors and twin gables above."""
    a = City("Town7")
    for x in (-15, 15):
        a.ground(HERE, x, 0, 14, 28, GH, (), (0,), True)
    for i in range(13):
        t = PI * i / 12
        for y in (-14.2, 14.2):
            a.box(a.stonework, HERE, (math.cos(t) * 9, y, 6.5 + math.sin(t) * 6.5), (2.6, 1.4, 2.0), rng.choice(STONES), 0.2, Matrix.Rotation(PI / 2 - t, 3, "Y"))
    a.upper(HERE, 0, 0, GH, 47, 31, 12, {"f": "bwxwwxwb", "b": "xwbwwbwx", "l": "bwwb", "r": "bwwb"}, PLASTERS[0], SHUT["teal"], True)
    for x in (-12, 12):
        a.roofing(HERE, x, 0, GH + 12, 23.5, 31, 19, TERRA, "y", 2.4, 0.4)
        a.gable_front(HERE, x, -15.5, GH + 12, 23.5, 19)
    a.stack(HERE, -20, 6, GH + 18, GH + 34, 3.4)
    a.stack(HERE, 20, 6, GH + 18, GH + 34, 3.4)
    a.ivy(frame(0, -14, 0), -20, 0, 2.5, 20, 45)
    return a


def town8():
    """Low cottage row with a porch, long roof and three dormers."""
    a = City("Town8")
    a.ground(HERE, 0, 0, 46, 24, 13, (-13, 9), (-3, 18), True, SHUT["brown"])
    a.upper(HERE, 0, 0, 13, 48, 26, 8, {"f": "bbxxxxbb", "b": "bbxxxxbb", "l": "xsx", "r": "xsx"}, PLASTERS[2], None, False, True)
    a.roofing(HERE, 0, 0, 21, 48, 26, 20, TERRA, "x", 3.4, 2.4)
    for x in (-15, 0, 15):
        a.dormer(HERE, x, -10, 24.5, TERRA)
    for x in (-19, -7, 3, 15):
        a.box(a.body, HERE, (x, -18, 5.2), (0.9, 0.9, 10.4), OAK)
        a.solid(HERE, (x, -18, 5.2), (0.9, 0.9, 10.4))
    a.gable(HERE, -2, -15.4, 10.6, 36, 6, 2.8, TERRA, 1.2, 0.6, None, 2.2, False)
    a.stack(HERE, 19, 4, 26, 40, 3.8)
    a.barrel(HERE, -21, -15, 1.6, 3.8)
    return a


HOMES = [town1(), town2(), town3(), town4(), town5(), town6(), town7(), town8()]
