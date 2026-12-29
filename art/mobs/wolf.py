"""Ridge Wolf: sleeps on the fallen waystones of the ridge until their slate has grown into its back. The slabs carry the
old teal runes, and it raises them like hackles before it bites. Design units are studs."""
import numpy as np
from mathutils import Matrix

from kit import Body, mix, noise, ramp, rgb
from shapes import Soft, at, box, curve, join, lathe, lock, mirrored, rot, tube, turned

SCALE, STAND, ATLAS = 1.0, 2.0, 1024
LITE = {"whole": ("eye", "nose"), "Head": .44, "*": .41}
HIPS, SPINE, NECK, HEAD, JAW = (0, 1.25, 2.45), (0, .25, 2.55), (0, -1.35, 2.90), (0, -2.05, 3.42), (0, -2.30, 3.20)
TAIL, TAIL2 = (0, 1.80, 2.62), (0, 2.75, 2.25)
F_TOP, F_KNEE, F_FOOT = (.60, -1.12, 2.20), (.64, -.72, 1.38), (.64, -1.02, .46)
B_TOP, B_KNEE, B_FOOT = (.52, 1.25, 2.20), (.62, .85, 1.38), (.62, 1.62, .74)

BACK, BLUE, PALE, CREAM = rgb("2B3549"), rgb("55688A"), rgb("C3CCD2"), rgb("F1EADB")
DARK, NOSE = rgb("232A3A"), rgb("1A1C26")
SLATE, SLATE_DEEP, RUNE = rgb("A6A39A"), rgb("63636A"), rgb("5FE0DC")
# standing stones: joint, foot (x to his left), height, width, lean back, lean out, turned to the front. Seen from the front
# they are a crown behind his head, from the side a broken wall
STONES = (("Ridge1", (.30, -.98, 3.02), 1.20, .66, 14, 40, 52), ("Ridge1", (-.30, -.98, 3.02), 1.08, .62, 16, -42, -52),
          ("Ridge2", (.17, -.40, 3.02), 1.95, .80, 22, 15, 40), ("Ridge2", (-.21, -.32, 3.02), 1.55, .72, 28, -24, -46),
          ("Ridge3", (.02, .30, 2.98), 1.45, .78, 40, -5, 18), ("Body", (0, .92, 2.86), .98, .62, 48, 7, 8), ("Body", (0, 1.42, 2.76), .66, .48, 54, -6, 0))
RIDGES = {"Ridge1": (0, -.94, 2.96), "Ridge2": (0, -.34, 3.04), "Ridge3": (0, .30, 2.92)}


def place(foot, lean, out, turn):
    return at(*foot, rot(-lean) @ rot(0, out, 0) @ rot(0, 0, -turn))


def stone(tall, wide, m, i):
    """A waystone, broken off slantwise at the top."""
    s = 1 if i % 2 else -1
    edge = [(-.50, -.16), (.50, -.16), (.52, .30), (.42, .66), (.10 * s, .92), (-.40, .62), (-.52, .28)]
    n = len(edge)
    front = [(.11, u * wide * .84, .02 + h * tall * .965) for u, h in edge]
    back = [(-.11, u * wide * .84, .02 + h * tall * .965) for u, h in edge]
    middle = [(0, u * wide, h * tall) for u, h in edge]
    v = front + middle + back
    f = [tuple(range(n)), tuple(reversed(range(2 * n, 3 * n)))]
    for a in (0, n):
        f += [(a + k, a + n + k, a + n + (k + 1) % n, a + (k + 1) % n) for k in range(n)]
    return turned((v, f), m)


def body():
    b = Body("Wolf", SCALE)
    b.root, b.face = (0, 0, STAND), (0, -2.6, 3.4)
    b.flinch = ["Spine", "Neck"]
    b.dense = {"Head": 1.6, "Jaw": 1.4, "Ridge1": 1.2, "Ridge2": 1.2, "Ridge3": 1.2}

    s = Soft(True)
    s.ball((0, 1.18, 2.42), (.66, .82, .66), .1)
    s.ball((0, .45, 2.42), (.56, .85, .56), .2)
    s.ball((.34, 1.30, 2.25), (.40, .56, .62), .15)
    b.add("Body", "fur", s.mesh(.075, 330), 180)

    s = Soft(True)
    s.ball((0, -.72, 2.42), (.78, 1.05, .88), .1)
    s.ball((0, .10, 2.44), (.62, .70, .62), .2)
    s.ball((0, -1.30, 2.55), (.72, .62, .80), .25)
    s.ball((.44, -1.08, 2.35), (.38, .50, .72), .15)
    b.add("Chest", "fur", s.mesh(.08, 330), 180)
    # the ruff: heavy locks that make the front half the big half
    for a, up, long, w in ((58, 2.70, 1.15, .50), (95, 2.30, 1.10, .50), (135, 1.95, .95, .44), (172, 1.78, .85, .40)):
        for sx in ((1, -1) if a < 170 else (1,)):
            x, z = np.sin(np.radians(a)) * .70, 2.50 + np.cos(np.radians(a)) * .72
            if a >= 170:
                x = 0
            p = [(sx * x * .85, -1.62, z), (sx * x * 1.58, -1.26, z + (z - 2.5) * .34), (sx * x * 2.05, -1.50 + long, z + (z - 2.5) * .42 - .22)]
            b.add("Chest", "ruff", lock(p, w, 4, .42, up=(x * sx, 0, z - 2.5)), 50)

    s = Soft(True)
    s.bone((0, -1.05, 2.72), (0, -1.98, 3.32), .60, .46, .1)
    s.ball((0, -1.55, 2.55), (.40, .50, .40), .2)
    b.add("Neck", "fur", s.mesh(.08, 170), 180)
    for sx in (1, -1):
        b.add("Neck", "ruff", lock([(sx * .30, -1.85, 3.45), (sx * .86, -1.46, 3.40), (sx * 1.30, -.86, 3.14)], .46, 4, .42, up=(sx, 0, .3)), 50)
        b.add("Neck", "ruff", lock([(sx * .24, -2.02, 3.05), (sx * .52, -1.98, 2.56), (sx * .42, -1.78, 1.98)], .38, 4, .42, up=(sx, -.5, 0)), 50)

    s = Soft(True)
    s.ball((0, -2.28, 3.48), (.48, .50, .42), .1)
    s.ball((.30, -2.30, 3.36), (.26, .34, .28), .1)
    s.bone((0, -2.50, 3.38), (0, -3.10, 3.24), .315, .235, .12)
    s.ball((0, -3.12, 3.34), (.17, .16, .12), .1)
    s.bone((.07, -2.80, 3.555), (.38, -2.46, 3.70), .11, .10, .08)
    s.ball((.34, -2.86, 3.44), (.17, .15, .095), .05, rot(0, -28, 25), cut=True)
    b.add("Head", "fur", s.mesh(.055, 400), 180)
    b.add("Head", "nose", turned(lathe([(0, -.10), (.10, -.05), (.115, .03), (0, .09)], 7), at(0, -3.33, 3.36, rot(80))), 60)
    for sx in (1, -1):
        b.add("Head", "ear", lock([(sx * .30, -2.06, 3.68), (sx * .56, -1.96, 4.02), (sx * .76, -1.62, 4.44)], .33, 4, .40, up=(sx * .4, -1, 0)), 45)
        b.add("Head", "eye", turned(lathe([(0, -.05), (.105, -.01), (.09, .04), (0, .06)], 7), at(sx * .285, -2.735, 3.475, rot(0, sx * -24, 0) @ rot(0, 0, sx * 48) @ rot(90) @ Matrix.Diagonal((1.25, .62, .8, 1)))), 60)
        b.add("Head", "fur", lock([(sx * .36, -2.45, 3.30), (sx * .60, -2.15, 3.22), (sx * .72, -1.80, 3.02)], .22, 3, .42, up=(sx, 0, 0)), 50)
        b.add("Head", "fang", tube([(sx * .16, -3.10, 3.14), (sx * .165, -3.13, 3.00), (sx * .15, -3.10, 2.90)], [.055, .04, 0], 5), 40)

    s = Soft(True)
    s.bone((0, -2.40, 3.14), (0, -2.98, 3.02), .22, .155, .1)
    b.add("Jaw", "fur", s.mesh(.05, 116), 180)
    for sx in (1, -1):
        b.add("Jaw", "fang", tube([(sx * .11, -3.02, 3.08), (sx * .115, -3.05, 3.24)], [.04, 0], 4), 40)

    # legs: thick at the shoulder, big paws
    for sx, side in ((1, "Left"), (-1, "Right")):
        def leg(part, shape):
            b.add(("Front" if part[0] == "F" else "Back") + side + part[1:], "fur", shape if sx == 1 else mirrored(shape), 180)
        s = Soft().bone((.58, -1.12, 2.30), F_KNEE, .42, .25, .1)
        leg("FUpper", s.mesh(.07, 110))
        s = Soft().bone(F_KNEE, F_FOOT, .235, .155, .1)
        s.ball((.64, -.64, 1.36), (.17, .22, .24), .1)
        leg("FLower", s.mesh(.06, 100))
        s = Soft().bone(F_FOOT, (.64, -1.12, .22), .165, .19, .1)
        for tx in (-.13, 0, .13):
            s.ball((.64 + tx, -1.34 + abs(tx) * .5, .13), (.095, .20, .13), .04)
        s.ball((.64, -1.12, .14), (.20, .24, .14), .08)
        leg("FFoot", s.mesh(.045, 170))
        s = Soft().bone((.50, 1.25, 2.20), B_KNEE, .48, .27, .1)
        s.ball((.50, 1.38, 1.95), (.32, .42, .50), .15)
        leg("BUpper", s.mesh(.07, 120))
        leg("BLower", Soft().bone(B_KNEE, B_FOOT, .25, .135, .1).mesh(.055, 100))
        s = Soft().bone(B_FOOT, (.62, 1.42, .22), .14, .15, .1)
        for tx in (-.12, 0, .12):
            s.ball((.62 + tx, 1.16 + abs(tx) * .5, .13), (.09, .20, .13), .04)
        s.ball((.62, 1.36, .14), (.18, .24, .14), .08)
        leg("BFoot", s.mesh(.045, 170))
        for x in (-.13, 0, .13):
            for y, foot in ((-1.52, "Front"), (.98, "Back")):
                b.add(foot + side + "Foot", "claw", tube([(sx * (.63 + x), y + abs(x) * .5, .13), (sx * (.63 + x), y - .14 + abs(x) * .5, .03)], [.04, 0], 4), 40)

    b.add("Tail", "fur", tube(curve([(0, 1.62, 2.66), (0, 2.15, 2.66), (0, 2.90, 2.24)], 4), [.18, .36, .47, .40], 7), 180)
    for sx in (1, -1):
        b.add("Tail", "ruff", lock([(sx * .16, 2.0, 2.55), (sx * .34, 2.45, 2.30), (sx * .30, 2.95, 1.85)], .24, 3, .45, up=(sx, 0, 0)), 50)
    b.add("Tail2", "tip", lock([(0, 2.60, 2.40), (0, 3.25, 2.06), (0, 4.20, 2.20)], .52, 5, .8, segs=7), 60)

    for i, (part, foot, tall, wide, *how) in enumerate(STONES):
        b.add(part, "slab", stone(tall, wide, place(foot, *how), i), 25)

    b.joint("Root", "HumanoidRootPart", "Body", HIPS)
    b.joint("Spine", "Body", "Chest", SPINE)
    b.joint("Neck", "Chest", "Neck", NECK)
    b.joint("Head", "Neck", "Head", HEAD)
    b.joint("Jaw", "Head", "Jaw", JAW)
    b.joint("Tail", "Body", "Tail", TAIL)
    b.joint("Tail2", "Tail", "Tail2", TAIL2)
    for name, p in RIDGES.items():
        b.joint(name, "Chest", name, p)
    legs(b, (F_TOP, F_KNEE, F_FOOT), (B_TOP, B_KNEE, B_FOOT))
    return b


def legs(b, front, back):
    for end, under, places in (("Front", "Chest", front), ("Back", "Body", back)):
        for side, sx in (("Left", 1), ("Right", -1)):
            parent = under
            for bone, p in zip(("Upper", "Lower", "Foot"), places):
                b.joint(end + side + bone, parent, end + side + bone, (p[0] * sx, p[1], p[2]))
                parent = end + side + bone


def paint(c):
    P, N, x, y, z = c.P, c.N, np.abs(c.x), c.y, c.z
    out = np.zeros_like(P)
    top = N[:, 2]
    cloud = noise(P, 2.4, 2)
    hair = noise(P * (5, 1.1, 2.2), 2.4, 5)
    jag = (hair - .5) * .5
    limb = np.isin(c.part, np.unique(c.part)[0:0])
    legs_ = c.on(*(e + s + p for e in ("Front", "Back") for s in ("Left", "Right") for p in ("Upper", "Lower", "Foot")))
    face = c.on("Head", "Jaw")

    # dark saddle, blue flanks, cream underneath, with the borders of fur
    line = z + jag
    fur = mix(PALE, BLUE, ramp(line, 1.85, 2.25))
    fur = mix(fur, BACK, ramp(line + top * .25, 2.72, 3.02))
    fur = mix(fur, CREAM, ramp(-top + jag * .6, .25, .75) * (z < 2.7) * .75)
    leg = mix(BLUE, PALE, ramp(-line, -1.6, -1.1))
    leg = mix(leg, CREAM, ramp(-line, -.62, -.40) * .85)
    leg = mix(leg, BACK, ramp(line, 2.0, 2.5) * .5)
    fur = np.where(legs_[:, None], leg, fur)
    head = mix(BLUE, BACK, ramp(z + jag * .3 + (y + 2.6) * .25, 3.52, 3.72))
    head = mix(head, CREAM, ramp(-(z + jag * .15 - .10 * (y + 2.9)), -3.38, -3.28))
    head = mix(head, BACK, ramp(-x + jag * .10, -.115, -.055) * (z > 3.3) * ramp(-y, 2.45, 2.7))
    # a dark mask runs from the eye back to the ear: eyes read from far away
    eye = np.sqrt(((x - .33) / .26) ** 2 + ((z - 3.47 - (y + 2.62) * .30) / .12) ** 2)
    head = mix(head, DARK, ramp(-eye, -1.2, -.8) * (y < -2.25) * .95)
    head = mix(head, NOSE, ramp(-np.abs(z - 3.17 - (y + 2.9) * -.06), -.035, -.012) * (y < -2.55) * (x > .06) * .8)
    fur = np.where(face[:, None], head, fur)
    fur = mix(fur, fur * .74, ramp(hair, .58, .72) * .5)
    fur = mix(fur, np.minimum(fur * 1.22, 1), ramp(-hair, -.40, -.28) * .45)

    def put(m, colour):
        w = c.mat(m)
        out[w] = colour[w] if np.ndim(colour) == 2 else colour
    put("fur", fur)
    tips = ramp(-(y + .35 * noise(P * (4, 1, 4), 3, 9)), -.2, 1.2)
    ruff = mix(PALE, BLUE, ramp(y + jag * .5, -1.25, -.80) * .8)
    ruff = mix(ruff, BACK, ramp(line, 3.05, 3.30) * .85)
    ruff = mix(ruff, CREAM, ramp(-(z + y * .55), -1.65, -1.05) * .8)
    ruff = np.where(c.on("Tail")[:, None], mix(BLUE, BACK, ramp(line, 2.3, 2.7)), ruff)
    put("ruff", ruff)
    put("tip", mix(BACK, CREAM, ramp(y + jag, 3.10, 3.25)))
    put("ear", mix(BACK, mix(CREAM, rgb("C98E86"), .5), ramp(-N[:, 1], .35, .7) * ramp(-np.abs(x - .50 - (z - 3.95) * .56), -.14, -.05)))
    put("nose", NOSE)
    put("claw", rgb("2B2A33"))
    put("fang", rgb("F4EBD6"))
    put("eye", mix(rgb("FFC24A"), NOSE, ramp(-np.hypot(x - .285, (z - 3.475) * .5), -.05, -.03) * .95))

    stone = mix(SLATE, SLATE_DEEP, ramp(noise(P, 3, 11), .45, .75) * .55)
    stone = mix(stone, rgb("7A8457"), ramp(noise(P, 2.6, 13) + top * .3, .72, .9) * .7)
    rune = np.zeros(len(P))
    face_ = np.zeros(len(P))
    for i, (part, foot, tall, wide, *how) in enumerate(STONES):
        q = (np.c_[P, np.ones(len(P))] @ np.array(place(foot, *how).inverted()).T)[:, :3]
        n = N @ np.array(place(foot, *how).to_3x3())
        u, v = q[:, 1] / tall / (wide / tall / .70), q[:, 2] / tall - .30
        mine = c.on(part) & (np.abs(q[:, 0]) < .16) & (np.abs(q[:, 1]) < wide * .56) & (v > -.5) & (v < .7)
        face_ = np.maximum(face_, mine * (np.abs(n[:, 0]) > .8))
        near = mine & (np.abs(u) < .4) & (v > -.05) & (v < .56)
        if i % 3 == 0:
            d = np.minimum(np.abs(np.hypot(u, (v - .22) * 1.0) - .17) + 2 * (v < .22), np.abs(np.abs(u) - .17) + 2 * ((v > .22) | (v < .02)))
            d = np.minimum(d, np.hypot(u, v - .16) - .03)
        elif i % 3 == 1:
            d = np.minimum(np.abs(np.abs(u) + np.abs(v - .30) - .17), np.abs(u) + 2 * ((v > .13) | (v < -.02)))
            d = np.minimum(d, np.hypot(u, v - .30) - .02)
        else:
            d = np.minimum(np.abs(v - .34 + .06 * np.cos(u * 17)), np.abs(v - .20 + .06 * np.cos(u * 17))) + 2 * (np.abs(u) > .2)
            d = np.minimum(d, np.hypot(u, v - .08) - .02)
        rune = np.maximum(rune, ramp(-d, -.052, -.030) * near)
    rune *= face_
    stone = mix(stone, SLATE_DEEP * .6, ramp(rune, 0, .5) * .5)
    stone = mix(stone, RUNE, rune)
    put("slab", stone)

    hard = c.mat("slab", "claw", "fang")
    dark = mix(np.array([.34, .34, .46]), np.ones(3), .2 + .8 * np.clip(c.ao, 0, 1) ** 1.2)
    flat_ = c.mat("eye")
    lit = out * np.where(flat_[:, None], 1, dark) * np.where(flat_, 1, .93 + .11 * top)[:, None]
    return mix(lit, np.minimum(lit * 1.4 + .08, 1), c.edge * np.where(hard, .7, .22) * ~flat_ * (rune < .5))
