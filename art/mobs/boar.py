"""Bristle Boar: a wedge, all shoulder and head. It ran down a climber once and the shield never came off its brow: now it
charges with it. The tusk it broke on that shield has been replaced by the climber's own sword, and Elderwood has grown a
yoke of mossy bark over its shoulders. Design units are studs."""
import numpy as np
from mathutils import Matrix

from kit import Body, mix, noise, ramp, rgb
from shapes import Soft, at, curve, lathe, lock, mirrored, rot, tube, turned
from wolf import legs, place, stone

SCALE, STAND, ATLAS = 1.0, 2.2, 1024
LITE = {"whole": ("eye", "blade"), "Head": .42, "*": .40}
HIPS, SPINE, NECK, HEAD, JAW, TAIL = (0, 1.35, 2.15), (0, .45, 2.35), (0, -1.05, 2.45), (0, -1.60, 2.40), (0, -1.95, 2.00), (0, 1.98, 2.55)
F_TOP, F_KNEE, F_FOOT = (.72, -.78, 1.85), (.74, -.52, 1.05), (.74, -.74, .42)
B_TOP, B_KNEE, B_FOOT = (.58, 1.40, 1.85), (.62, 1.10, 1.12), (.62, 1.52, .55)
# the shield lies on the brow: its middle, and how it is turned
PLATE = at(0, -2.10, 3.06, rot(-50))

FUR, FUR_DARK, FUR_LIGHT, BRISTLE = rgb("77503A"), rgb("4A3230"), rgb("A87A54"), rgb("2F2430")
SNOUT, HOOF, TUSK = rgb("C08A78"), rgb("2B2730"), rgb("F0E4C8")
BARK, BARK_DEEP, MOSS, MOSS_LIGHT = rgb("8A7460"), rgb("483A36"), rgb("55663F"), rgb("7C8C52")
STEEL, STEEL_DEEP, RED, CREAM, GOLD = rgb("A9B2BC"), rgb("5B6474"), rgb("B23A3C"), rgb("E9DFC6"), rgb("D9A441")


# slabs of bark on the shoulders: foot, height, width, lean back, lean out, turned to the front (as the waystones of the wolf)
BARKS = (((.30, -.98, 3.02), 1.46, 1.30, 2, 62, 14), ((.34, -.10, 2.98), 1.36, 1.30, 14, 73, 4), ((.40, .66, 2.78), 1.02, 1.05, 26, 88, -6))


def sword(at_, way, long):
    """The climber's sword without its grip: guard and blade, flat towards the front, broken off slantwise."""
    from mathutils import Vector
    up = Vector(way).normalized()
    front = (Vector((0, -1, 0)) - up * -up.y).normalized()
    m = Matrix.Translation(at_) @ Matrix((up.cross(front), front, up)).transposed().to_4x4()
    v, f = [], []
    for z, w in ((0, .215), (long * .72, .20)):
        v += [(-w, 0, z), (0, .075, z), (w, 0, z), (0, -.075, z)]
    v += [(-.19, 0, long * .80), (.01, .03, long * .92), (.10, 0, long * 1.02), (.01, -.03, long * .92)]
    for r in (0, 4):
        f += [(r + i, r + (i + 1) % 4, r + 4 + (i + 1) % 4, r + 4 + i) for i in range(4)]
    f += [(3, 2, 1, 0), (8, 9, 10, 11)]
    guard = tube([(-.50, 0, .10), (-.30, 0, 0), (.30, 0, 0), (.50, 0, .10)], [.075, .10, .10, .075], 6)
    return turned((v, f), m), turned(guard, m)


def shield():
    """Lies in x and z, looks along -y, the point goes down to the snout."""
    out = [(-.62, .58), (0, .70), (.62, .58), (.66, .10), (.44, -.42), (0, -.86), (-.44, -.42), (-.66, .10)]
    v, f = [], []
    for k, y in ((1.0, .06), (1.0, -.04), (.86, -.09), (.80, -.07), (.40, -.15)):
        v += [(x * k, y + .12 * abs(x * k) ** 2, z * k) for x, z in out]
    n = len(out)
    for r in range(4):
        for i in range(n):
            j = (i + 1) % n
            f.append((r * n + i, r * n + j, r * n + n + j, r * n + n + i))
    f.append(tuple(range(n))[::-1])
    f.append(tuple(range(4 * n, 5 * n)))
    return v, [tuple(q) for q in f]


def body():
    b = Body("Boar", SCALE)
    b.root, b.face = (0, 0, STAND), (0, -2.2, 2.5)
    b.flinch = ["Spine", "Neck"]
    b.dense = {"Head": 1.6, "Jaw": 1.3, "Shield": 1.5}
    tusk_root, blade_way = (.88, -3.02, 2.12), (1.05, -.10, 1)

    s = Soft(True)
    s.ball((0, 1.25, 2.15), (.84, .88, .82), .1)
    s.ball((0, .60, 2.20), (.88, .90, .86), .3)
    s.ball((.42, 1.42, 1.95), (.44, .56, .62), .15)
    b.add("Body", "fur", s.mesh(.09, 320), 180)

    s = Soft(True)
    s.ball((0, -.35, 2.40), (1.12, 1.15, 1.10), .1)
    s.ball((0, -.35, 3.05), (.76, 1.0, .66), .35)
    s.ball((0, .45, 2.25), (.88, .75, .86), .25)
    s.ball((.62, -.72, 2.10), (.50, .60, .78), .2)
    b.add("Chest", "fur", s.mesh(.095, 380), 180)

    s = Soft(True)
    s.bone((0, -.75, 2.50), (0, -1.62, 2.42), .92, .72, .1)
    b.add("Neck", "fur", s.mesh(.10, 170), 180)

    s = Soft(True)
    s.ball((0, -1.72, 2.46), (.76, .66, .74), .1)
    s.bone((0, -1.95, 2.40), (0, -2.98, 2.00), .60, .35, .2)
    s.ball((.42, -1.85, 2.22), (.34, .44, .38), .15)
    s.bone((.26, -2.62, 2.52), (.62, -2.02, 2.86), .14, .17, .07)
    s.ball((.42, -2.36, 2.44), (.20, .17, .11), .05, rot(0, -20, 40), cut=True)
    s.ball((.24, -2.62, 1.98), (.18, .30, .16), .08)
    b.add("Head", "fur", s.mesh(.07, 420), 180)
    disc = lathe([(0, -.13), (.27, -.11), (.345, -.02), (.345, .07), (.30, .115), (0, .10)], 12)
    b.add("Head", "snout", turned(disc, at(0, -3.10, 2.03, rot(84) @ Matrix.Diagonal((1.08, .90, 1, 1)))), 40)
    for sx in (1, -1):
        b.add("Head", "nostril", turned(lathe([(0, -.02), (.065, 0), (.06, .03), (0, .035)], 6), at(sx * .125, -3.225, 2.06, rot(84) @ Matrix.Diagonal((.8, 1.35, 1, 1)))), 40)
        b.add("Head", "ear", lock([(sx * .50, -1.62, 2.86), (sx * .88, -1.55, 3.05), (sx * 1.26, -1.36, 2.96)], .27, 4, .38, up=(0, -1, .4)), 45)
        b.add("Head", "eye", turned(lathe([(0, -.05), (.10, -.01), (.085, .04), (0, .06)], 7), at(sx * .44, -2.40, 2.47, rot(0, sx * -26, 0) @ rot(0, 0, sx * 48) @ rot(88) @ Matrix.Diagonal((1.35, .66, .9, 1)))), 60)
        # tusks: out, then up past the snout. The left one has lost its tip
        if sx < 0:
            b.add("Head", "tusk", tube(curve([(-.30, -2.60, 1.90), (-.78, -2.86, 1.86), (-1.30, -3.02, 2.16), (-1.52, -3.10, 2.74), (-1.34, -3.16, 3.34)], 7), [.20, .23, .235, .22, .18, .11, 0], 7), 50)
        else:
            b.add("Head", "tusk", tube([(.30, -2.60, 1.90), (.68, -2.86, 1.92), (.94, -3.01, 2.19)], [.20, .21, .17], 7), 50)
        b.add("Head", "band", tube([(sx * .56, -2.77, 1.90), (sx * .68, -2.86, 1.92)], [.245, .245], 7), 30)
        b.add("Head", "bristle", lock([(sx * .56, -1.95, 2.15), (sx * .84, -1.62, 1.98), (sx * .92, -1.15, 1.60)], .30, 4, .42, up=(sx, 0, 0)), 50)
    blade, guard = sword(tusk_root, blade_way, 1.72)
    b.add("Head", "blade", blade, 20)
    b.add("Head", "boss", guard, 40)
    b.add("Shield", "shield", turned(shield(), PLATE), 25)
    b.add("Shield", "boss", turned(lathe([(0, -.13), (.13, -.09), (.17, 0), (.17, .05), (0, .05)], 8), PLATE @ at(0, -.16, .02, rot(90) @ rot(180))), 40)
    for x, z in ((-.50, .46), (.50, .46), (0, -.66)):
        b.add("Shield", "boss", turned(lathe([(0, -.05), (.06, -.02), (.065, .03), (0, .03)], 6), PLATE @ at(x, -.06, z, rot(-90))), 40)

    s = Soft(True)
    s.bone((0, -1.95, 2.02), (0, -2.78, 1.78), .36, .20, .1)
    b.add("Jaw", "fur", s.mesh(.07, 110), 180)

    # the ridge of bristles: one jagged crest, tall at the shoulder
    for i, (y, z, long, w, lean) in enumerate(((-1.35, 3.05, .74, .34, 34), (-1.00, 3.34, .98, .42, 40), (-.55, 3.58, 1.10, .46, 48), (-.08, 3.58, 1.06, .46, 56), (.38, 3.30, .92, .42, 62))):
        part = "Neck" if i == 0 else "Chest"
        a = np.radians(lean)
        up, back = np.cos(a), np.sin(a)
        for sx in (0, 1, -1):
            k = 1 if sx == 0 else .72
            p = [(sx * .26, y, z - .28 - abs(sx) * .10), (sx * .52, y + back * long * .5 * k, z + up * long * .74 * k - abs(sx) * .10), (sx * .86, y + back * long * 1.0 * k, z + up * long * 1.12 * k - abs(sx) * .12)]
            b.add(part, "bristle", lock(p, w * (1 if sx == 0 else .8), 4, .5, up=(sx * .9, -.3, 1 if sx else 0) if sx else (1, 0, 0)), 50)
    for sx in (1, -1):
        for i, (foot, tall, wide, *how) in enumerate(BARKS):
            slab = stone(tall, wide, place(foot, *how) @ Matrix.Diagonal((1.1, 1, 1, 1)), i)
            b.add("Chest", "bark", slab if sx > 0 else mirrored(slab), 25)
        # moss hangs from the front of the yoke
        for x, z, long in ((.74, 3.18, .62), (1.02, 3.32, 1.0), (1.30, 3.46, .74)):
            b.add("Chest", "moss", lock([(sx * x, -1.18, z), (sx * (x + .03), -1.32, z - long * .5), (sx * x, -1.26, z - long)], .17, 4, .5, up=(0, -1, 0)), 50)
    for y, z, long in ((.86, 2.92, .60), (1.28, 2.90, .46)):
        b.add("Body", "bristle", lock([(0, y, z - .16), (0, y + long * .5, z + .22), (0, y + long * 1.1, z + .16)], .30, 4, .5, up=(1, 0, 0)), 50)

    for sx, side in ((1, "Left"), (-1, "Right")):
        def leg(part, shape):
            b.add(("Front" if part[0] == "F" else "Back") + side + part[1:], "fur", shape if sx == 1 else mirrored(shape), 180)
        leg("FUpper", Soft().bone((.68, -.78, 1.95), F_KNEE, .50, .30, .1).mesh(.08, 110))
        leg("FLower", Soft().bone(F_KNEE, F_FOOT, .28, .185, .1).mesh(.065, 90))
        s = Soft().bone((.56, 1.40, 1.90), B_KNEE, .52, .30, .1)
        s.ball((.58, 1.50, 1.62), (.36, .44, .44), .15)
        leg("BUpper", s.mesh(.08, 116))
        leg("BLower", Soft().bone(B_KNEE, B_FOOT, .27, .165, .1).mesh(.06, 90))
        for end, (x, y, z) in (("Front", F_FOOT), ("Back", B_FOOT)):
            part = end + side + "Foot"
            leg(end[0] + "Foot", Soft().bone((x, y, z), (x, y - .08, .22), .19, .19, .1).mesh(.055, 70))
            for toe in (-1, 1):
                c = x + toe * .115
                hoof = lathe([(0, .30), (.115, .30), (.155, .02), (.13, 0), (0, 0)], 7)
                b.add(part, "hoof", turned(hoof, at(sx * c, y - .16, 0, rot(0, 0, sx * toe * -10) @ Matrix.Diagonal((.82, 1.45, 1, 1)))), 40)

    b.add("Tail", "fur", tube([(0, 1.88, 2.58), (0, 2.22, 2.60), (.10, 2.42, 2.38), (.02, 2.46, 2.14)], [.12, .085, .07, .06], 6), 180)
    b.add("Tail", "bristle", lock([(.02, 2.44, 2.22), (.02, 2.54, 1.98), (0, 2.50, 1.66)], .20, 4, .8, up=(0, 1, 0)), 50)

    b.joint("Root", "HumanoidRootPart", "Body", HIPS)
    b.joint("Spine", "Body", "Chest", SPINE)
    b.joint("Neck", "Chest", "Neck", NECK)
    b.joint("Head", "Neck", "Head", HEAD)
    b.joint("Jaw", "Head", "Jaw", JAW)
    b.joint("Shield", "Head", "Shield", tuple(PLATE @ Matrix.Translation((0, .12, 0)) @ __import__("mathutils").Vector((0, 0, -.5))))
    b.joint("Tail", "Body", "Tail", TAIL)
    legs(b, (F_TOP, F_KNEE, F_FOOT), (B_TOP, B_KNEE, B_FOOT))
    return b


def paint(c):
    P, N, x, y, z = c.P, c.N, np.abs(c.x), c.y, c.z
    out = np.zeros_like(P)
    top = N[:, 2]
    hair = noise(P * (4.5, 1.0, 2.0), 2.2, 5)
    jag = (hair - .5) * .6
    legs_ = c.on(*(e + s + p for e in ("Front", "Back") for s in ("Left", "Right") for p in ("Upper", "Lower", "Foot")))
    face = c.on("Head", "Jaw")

    line = z + jag
    fur = mix(FUR, FUR_LIGHT, ramp(-line, -2.0, -1.45) * .75)
    fur = mix(fur, FUR_DARK, ramp(line + top * .3, 2.85, 3.25))
    fur = mix(fur, FUR_LIGHT, ramp(-np.abs(line - 2.55 + .12 * y), -.10, -.02) * .35 * ~face)
    leg = mix(FUR, FUR_DARK, ramp(-line, -1.35, -.75))
    fur = np.where(legs_[:, None], leg, fur)
    # the head goes dark towards the brow, pale over the cheek, bare round the snout
    head = mix(FUR, FUR_LIGHT, ramp(-(z + jag * .3 + (y + 2.2) * .38), -2.22, -2.05) * .9)
    head = mix(head, FUR_DARK, ramp(z + jag * .3 + (y + 2.2) * .38, 2.58, 2.78))
    head = mix(head, SNOUT, ramp(-(y + jag * .25), 2.70, 2.92) * .85)
    head = mix(head, BRISTLE, ramp(-np.sqrt(((y + 2.36) / .34) ** 2 + ((z - 2.48 - (y + 2.36) * .4) / .15) ** 2), -1.15, -.8) * (x > .25) * .92)
    head = mix(head, BRISTLE, ramp(-np.abs(z - 1.965 - (y + 2.5) * .24), -.04, -.015) * (y < -2.05) * (x > .1) * .85 * c.on("Head"))
    # an old cut over the cheek
    d = np.abs((z - 2.18) - (y + 1.95) * 1.1)
    head = mix(head, rgb("E0A88C"), ramp(-d, -.035, -.015) * (np.abs(y + 1.95) < .20) * (c.x > 0))
    fur = np.where(face[:, None], head, fur)
    fur = mix(fur, fur * .72, ramp(hair, .57, .70) * .5)
    fur = mix(fur, np.minimum(fur * 1.22, 1), ramp(-hair, -.41, -.29) * .45)

    def put(m, colour):
        w = c.mat(m)
        out[w] = colour[w] if np.ndim(colour) == 2 else colour
    put("fur", fur)
    put("bristle", mix(BRISTLE, FUR, ramp(noise(P * (5, 1, 2), 3, 8) + (y * .12), .5, .75) * .7))
    put("ear", mix(FUR_DARK, SNOUT, ramp(-N[:, 1], .35, .7) * ramp(-np.abs(z - 2.98), -.14, -.05) * .8))
    put("snout", mix(SNOUT, rgb("9A655C"), ramp(np.hypot(x, z - 2.03), .24, .30) * .5))
    put("hoof", HOOF)
    put("nostril", rgb("5E3438"))
    put("tusk", mix(TUSK, rgb("B79A6E"), ramp(-np.hypot(x - .3, y + 2.62), -.42, -.15)))
    grain = noise(P * (6, 1.5, 1.5), 2.0, 31)
    bark = mix(BARK, BARK_DEEP, ramp(grain, .48, .66) * .8)
    grown = ramp(noise(P, 2.2, 33) + top * .22, .60, .72)
    put("bark", mix(bark, mix(MOSS, MOSS_LIGHT, ramp(noise(P, 6, 35), .45, .7)), grown))
    put("moss", mix(MOSS_LIGHT, MOSS, ramp(-z, -2.9, -2.4)))
    # one half of a blade is ground bright
    put("blade", mix(STEEL_DEEP, mix(STEEL, np.ones(3), .45), ramp(c.N[:, 0], -.12, .12) * .85 + .15 * noise(P, 5, 37)))
    put("band", mix(STEEL_DEEP, STEEL, ramp(top, .1, .7)))
    put("eye", mix(rgb("FFC24A"), HOOF, ramp(-np.hypot(x - .455, (z - 2.47) * .5), -.045, -.025) * .95))

    # the shield, in its own plane
    m = np.array(PLATE.inverted())
    q = np.c_[P, np.ones(len(P))] @ m.T
    u, w = q[:, 0], q[:, 2]
    k = np.maximum(np.abs(u) / .66, np.maximum(w / .68, (-w + np.abs(u) * 1.0) / .86))
    paint_ = np.where(((u > 0) == (w > .02))[:, None], RED, CREAM)
    paint_ = mix(paint_, paint_ * .72, ramp(noise(P, 3, 21), .5, .75) * .6)
    worn = noise(P * (2.5, 1, 1), 4, 23)
    metal = mix(STEEL, STEEL_DEEP, ramp(noise(P, 4, 25), .5, .8) * .6)
    paint_ = mix(paint_, metal, ramp(worn, .66, .72))
    for a, s, long in ((.9, .12, .42), (.9, -.10, .50), (.75, .34, .30)):
        d = np.abs(w - a * u - s)
        paint_ = mix(paint_, STEEL_DEEP * .8, ramp(-d, -.035, -.018) * (np.abs(u + .1) < long))
    face_ = mix(metal, paint_, ramp(-k, -.86, -.82) * (q[:, 1] < .05))
    put("shield", face_)
    put("boss", mix(GOLD, rgb("8A6030"), ramp(noise(P, 5, 27), .5, .8) * .6))

    hard = c.mat("shield", "boss", "band", "tusk", "hoof", "blade", "bark")
    eye = c.mat("eye")
    dark = mix(np.array([.36, .30, .40]), np.ones(3), .2 + .8 * np.clip(c.ao, 0, 1) ** 1.2)
    lit = out * np.where(eye[:, None], 1, dark) * np.where(eye, 1, .93 + .11 * top)[:, None]
    return mix(lit, np.minimum(lit * 1.4 + .08, 1), c.edge * np.where(hard, .75, .22) * ~eye)
