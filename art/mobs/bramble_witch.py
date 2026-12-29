"""Bramble Witch of Bramble Hollow: she kept the garden, and she still plants whatever is left lying in it. The swords of
climbers took root on the trellis on her back. Her skirt is a rose hung upside down, her whip a braid of three briars with
a broken blade at the end. Half dead she opens: the wooden face swings apart and the swords rise behind her like a crown.
Design units are the player's (hips turn at 2.0, floor at 0)."""
import math

import numpy as np
from mathutils import Matrix, Vector

from kit import Body, mix, noise, ramp, rgb
from shapes import Soft, at, box, curve, join, lathe, lock, rot, sheet, tube, turned

SCALE, STAND, ATLAS = 1.72, 4.2, 1024
LITE = {"Head": .55, "MaskLeft": .7, "MaskRight": .7, "Hat": .55, "*": .42}
SHOULDER, ELBOW, WRIST, HAND = (.58, .04, 3.84), (.66, .04, 2.84), (.66, .04, 1.92), (.66, .04, 1.60)
HIP, KNEE, ANKLE = (.26, .04, 1.94), (.28, .04, 1.12), (.28, .04, .30)
WAIST, NECK, HAT = (0, .04, 2.36), (0, .04, 4.08), (0, .22, 5.42)
FACE = (0, -.02, 4.50)
SEGMENTS, LONG = 10, 3.0 / SCALE        # ten pieces of three studs
WHIP = (-HAND[0], HAND[1] - .22, HAND[2])
# side, degrees from hanging straight down, blade: narrow to wide
SWORDS = ((1, 9, "great"), (-1, 9, "katana"), (1, 24, "leaf"), (-1, 24, "claymore"), (1, 40, "rapier"), (-1, 40, "falchion"))
SKIRT = ((0, 1), (90, 2), (180, 3), (-90, 4))   # front, her left, back, her right

WINE, WINE_DEEP, WINE_PALE, DRY = rgb("93344A"), rgb("491A30"), rgb("C8646A"), rgb("B08660")
GREEN, GREEN_DEEP, GREEN_PALE = rgb("4C6149"), rgb("253630"), rgb("8C9A62")
BARK, BARK_DEEP, SKIN, SKIN_DEEP = rgb("6D5542"), rgb("38292B"), rgb("BFC2A0"), rgb("717C66")
MASK, MASK_DEEP, GOLD, THORN = rgb("F0E3C8"), rgb("AE9270"), rgb("CE9C49"), rgb("EBDDBB")
HATC, HAT_DEEP = rgb("40394F"), rgb("211D2E")
STEEL, STEEL_DEEP, RUST, GLOW, HOLLOW = rgb("B9C3CC"), rgb("5E6A78"), rgb("8E5A3C"), rgb("FFC254"), rgb("2A0F1E")


def flip(p):
    return (-p[0], p[1], p[2])


def bell(u):
    """Radius and height of the hanging rose, u from the waist to the hem."""
    line = ((.30, 2.34), (.70, 2.08), (1.00, 1.64), (1.14, 1.12), (1.26, .62), (1.62, .22))
    x = u * (len(line) - 1)
    i = min(int(x), len(line) - 2)
    t = x - i
    return tuple(a + (b - a) * t for a, b in zip(line[i], line[i + 1]))


def petal(turn, wide, out=1.0, short=0.0, rows=6, cols=5, thick=.045):
    grid = []
    for r in range(rows):
        u = r / (rows - 1)
        row = []
        for c in range(cols):
            a = 1 - 2 * c / (cols - 1)
            k = u * (1 - short) - .10 * abs(a) ** 2 * u
            rad, z = bell(max(k, 0))
            w = wide * (.80 + .35 * math.sin(math.pi * min(u * 1.05, 1)) - .28 * u ** 5)
            t = math.radians(turn + a * w)
            rad = rad * out + .05 * (1 - a * a)
            row.append((rad * math.sin(t), .02 - rad * math.cos(t), z))
        grid.append(row)
    return sheet(grid, thick)


def blade(kind):
    """A sword along +z, the pommel in the origin."""
    w, long, tipped, bend = {"great": (.19, 3.45, .42, 0), "katana": (.115, 3.35, .24, .24), "leaf": (.19, 3.00, .80, 0),
                             "claymore": (.16, 3.25, .32, 0), "rapier": (.065, 3.05, .55, 0), "falchion": (.17, 2.75, .32, .16)}[kind]
    rows = []
    n = 5
    for i in range(n + 1):
        u = i / n
        z = .42 + (long - .42) * u
        k = {"leaf": .62 + .55 * math.sin(math.pi * min(u * 1.15, 1)), "falchion": .62 + .60 * u}.get(kind, 1 - .16 * u)
        k = 0 if i == n else k
        x = bend * u * u
        rows.append((x, z, w * k))
    rows.insert(n, (rows[-1][0] * .9, long - tipped, rows[-2][2] * .92))
    verts, rings = [], []
    for x, z, h in rows:
        if h == 0:
            rings.append([len(verts)])
            verts.append((x, 0, z))
        else:
            rings.append(list(range(len(verts), len(verts) + 4)))
            verts += [(x + h, 0, z), (x, .040, z), (x - h, 0, z), (x, -.040, z)]
    from shapes import _skin
    steel = (verts, _skin(rings))
    g = {"great": .38, "katana": .15, "leaf": .24, "claymore": .36, "rapier": .20, "falchion": .24}[kind]
    droop = {"claymore": .12, "great": 0, "leaf": -.06}.get(kind, 0)
    guard = tube([(-g, 0, .38 + droop), (0, 0, .38), (g, 0, .38 + droop)], [.035, .05, .035], 4)
    grip = tube([(0, 0, .04), (0, 0, .36)], [.045, .045], 5)
    knob = turned(lathe([(0, -.07), (.065, 0), (0, .06)], 5), at(0, 0, 0))
    vine = tube(curve([(.07, 0, .02), (0, .08, .16), (-.09, 0, .30), (.02, -.10, .46), (.15, 0, .64), (.05, .10, .84), (-.10, 0, .98)], 9), [.04] * 8 + [0], 4)
    return steel, join(guard, knob), grip, vine


def rose(size):
    """A bloom that looks along +z."""
    out = [lathe([(0, -.10 * size), (.42 * size, .12 * size), (.34 * size, .40 * size), (.14 * size, .46 * size), (0, .40 * size)], 6)]
    for i in range(5):
        a = math.tau * i / 5
        d = (math.cos(a), math.sin(a))
        out.append(lock([(d[0] * .10 * size, d[1] * .10 * size, 0), (d[0] * .62 * size, d[1] * .62 * size, .20 * size), (d[0] * .98 * size, d[1] * .98 * size, .10 * size)], .46 * size, 3, .28, up=(0, 0, 1)))
    return join(*out)


def towards(p, d, turn=0):
    return Matrix.Translation(p) @ Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(0, 0, turn)


def body():
    b = Body("Bramble_witch", SCALE)
    b.root, b.face = (0, 0, STAND / SCALE), (0, -1.0, 4.7)
    b.flinch = ["Waist", "Neck"]
    b.dense = {"Head": 1.2, "MaskLeft": 2.0, "MaskRight": 2.0, "Hat": .9}

    # ---- a bodice of leaves over a waist like a stem
    s = Soft(True)
    s.ball((0, .03, 3.42), (.40, .29, .36), .1)
    s.ball((.16, -.14, 3.46), (.18, .17, .19), .1)
    s.bone((0, .04, 3.10), (0, .04, 2.40), .25, .20, .16)
    s.bone((.10, .06, 3.86), (.56, .05, 3.86), .13, .13, .12)
    s.bone((0, .05, 3.8), (0, .04, 4.16), .13, .11, .1)
    b.add("UpperTorso", "bodice", s.mesh(.045, 330), 180)
    # the trellis laced in front
    for x0, x1, z0, z1 in ((-.16, .13, 3.26, 2.98), (.16, -.13, 3.26, 2.98), (-.13, .11, 2.98, 2.72), (.13, -.11, 2.98, 2.72)):
        b.add("UpperTorso", "gold", tube([(x0, -.275 + .05 * (3.26 - z0), z0), (x1, -.275 + .05 * (3.26 - z1), z1)], [.022, .022], 4), 50)
    # collar: tall leaves standing round the neck, open in front
    for a, long, w in ((42, .46, .17), (78, .62, .20), (118, .74, .22), (-42, .46, .17), (-78, .62, .20), (-118, .74, .22), (160, .66, .20), (-160, .66, .20)):
        t = math.radians(a)
        dx, dy = math.sin(t), -math.cos(t)
        b.add("UpperTorso", "leaf", lock([(dx * .20, .05 + dy * .17, 3.86), (dx * .40, .06 + dy * .36, 3.90 + long * .45), (dx * .60, .06 + dy * .52, 3.86 + long)], w, 4, .22, up=(dx, dy, 0), segs=4), 45)
    # bramble hair over the shoulders
    for x, y, z, w in ((.34, -.32, 2.72, .13), (.48, -.16, 3.0, .12), (-.30, -.34, 2.86, .13), (-.46, -.14, 2.64, .12)):
        b.add("UpperTorso", "hair", lock([(x * .72, .02 + y * .4, 4.10), (x * 1.15, y * 1.02, 3.74), (x * .95, y * 1.18, 3.28), (x * 1.15, y * 1.02, z)], w, 5, .5, up=(x, y, 0)), 50)
    # the trellis on her back, where the swords are rooted
    for p, q in (((-.34, .34, 3.86), (.26, .42, 2.86)), ((.34, .34, 3.86), (-.26, .42, 2.86)), ((-.42, .36, 3.52), (.42, .36, 3.52)), ((-.32, .40, 3.10), (.32, .40, 3.10))):
        b.add("UpperTorso", "bark", tube([p, q], [.042, .036], 4), 40)
    b.add("UpperTorso", "vine", tube(curve([(-.34, .30, 2.8), (-.10, .48, 3.05), (.24, .44, 3.24), (.10, .50, 3.52), (-.28, .46, 3.62), (-.18, .40, 3.92), (.20, .36, 4.0)], 11), [.05] * 10 + [0], 5), 50)

    s = Soft(True)
    s.ball((0, .04, 2.18), (.28, .24, .24), .1)
    b.add("LowerTorso", "bodice", s.mesh(.055, 90), 180)
    b.add("LowerTorso", "vine", tube([(.31 * math.cos(math.tau * i / 9), .03 + .28 * math.sin(math.tau * i / 9), 2.33 + .035 * math.sin(math.tau * i / 3)) for i in range(9)], .058, 5, closed=True), 60)

    # ---- the rose upside down
    for turn, i in SKIRT:
        part = f"Skirt{i}"
        b.add(part, "petal", petal(turn, 45, 1.0), 50)
        b.add(part, "petal", petal(turn + 45, 36, .90, -.02, cols=4), 50)
        b.add(part, "petal", petal(turn - 4, 32, 1.10, .34, rows=5, cols=4), 50)
        for k, long in ((-22, .62), (23, .50)):
            t = math.radians(turn + k)
            dx, dy = math.sin(t), -math.cos(t)
            b.add(part, "leaf", lock([(dx * .26, .02 + dy * .24, 2.36), (dx * .74, .02 + dy * .74, 2.10), (dx * 1.02, .02 + dy * 1.02, 2.0 - long)], .19, 4, .22, up=(dx, dy, .6)), 45)

    # ---- behind the face there is a flower
    s = Soft(True)
    s.ball((0, .06, 4.56), (.31, .31, .37), .08)
    s.ball((0, -.30, 4.50), (.20, .24, .27), .05, cut=True)
    s.bone((0, .06, 4.30), (0, .04, 4.06), .12, .12, .08)
    b.add("Head", "hollow", s.mesh(.045, 230), 180)
    b.add("Head", "glow", turned(lathe([(0, -.10), (.105, -.02), (.09, .08), (0, .13)], 7), at(0, -.14, 4.52, rot(90, 0, 0))), 80)
    for i in range(7):
        a = math.tau * (i + .5) / 7
        d = (math.sin(a), math.cos(a))
        b.add("Head", "petal", lock([(d[0] * .10, -.10, 4.52 + d[1] * .11), (d[0] * .19, -.19, 4.52 + d[1] * .23), (d[0] * .20, -.215, 4.52 + d[1] * .25)], .12, 3, .3, up=(d[0], -.5, d[1])), 45)
    for x, y, z in ((.30, .10, 3.62), (.22, .26, 3.36), (-.30, .10, 3.50), (-.22, .26, 3.30), (0, .30, 3.42)):
        b.add("Head", "hair", lock([(x * .8, .02 + y * .8, 4.74), (x * 1.22, .04 + y * 1.1, 4.36), (x * 1.25, .06 + y * 1.25, 4.0), (x * 1.5, .08 + y * 1.35, z)], .15, 4, .5, up=(x, y, 0)), 50)

    # the wooden face in two halves
    for side, sx in (("Left", 1), ("Right", -1)):
        rows = []
        for v in (0, .16, .32, .46, .60, .74, .87, 1):
            z = 4.93 - .84 * v
            w = .335 * (1 - max(0, v - .42) ** 1.7 * 1.75) * (1 - .30 * max(0, .20 - v) / .20)
            row = []
            for u in (0, .30, .62, 1):
                x = w * u
                y = -.36 + .24 * u ** 2.3 + .07 * abs(v - .45) ** 1.5
                if u == 0:
                    y -= {.32: .02, .46: .055, .60: .10, .74: .02, .87: .035}.get(v, 0)
                if u == .30:
                    y += {.32: -.015, .46: .035, .60: -.005}.get(v, 0)
                row.append((sx * (x + .002), y, z))
            rows.append(row if sx < 0 else row[::-1])
        b.add("Mask" + side, "mask", sheet(rows, .045), 60)
    # brow leaves of gilt wood give her a temper
        b.add("Mask" + side, "gold", tube([(sx * .05, -.385, 4.63), (sx * .17, -.375, 4.70), (sx * .30, -.24, 4.80)], [.018, .028, 0], 4), 50)

    # ---- the hat, its point grown over backwards
    tilt = lambda x, y, z: (x, y, z + .16 * -y)
    grid = []
    for r, dz in ((.30, .05), (.62, .0), (.92, -.06), (1.10, -.03)):
        row = []
        for i in range(15):
            a = -math.tau * i / 14
            wave = (r - .3) * (.13 * math.cos(2 * a) + .05 * math.sin(5 * a))
            rr = r * (1 + (.05 * math.sin(7 * a) if r > .9 else 0))
            row.append(tilt(rr * math.sin(a), .06 + rr * math.cos(a) * .96, 4.86 + dz + wave))
        grid.append(row)
    b.add("Hat", "hat", sheet(grid, .05), 40)
    b.add("Hat", "hat", tube([(0, .07, 4.82), (0, .09, 5.0), (.01, .13, 5.24), (0, .22, 5.50)], [.395, .36, .275, .185], 9), 50)
    b.add("HatTip", "hat", tube(curve([(0, .19, 5.42), (.02, .32, 5.72), (.06, .58, 5.94), (.10, .90, 5.94), (.10, 1.08, 5.70)], 7), [.20, .165, .13, .10, .075, .04, 0], 7), 60)
    b.add("HatTip", "vine", tube(curve([(.20, .30, 5.44), (0, .10, 5.62), (-.13, .46, 5.76), (.10, .64, 6.02), (.20, .80, 5.86)], 8), [.035] * 7 + [0], 4), 60)
    b.add("Hat", "vine", tube([(.41 * math.cos(math.tau * i / 10), .085 + .41 * math.sin(math.tau * i / 10), 4.93 + .025 * math.sin(math.tau * i / 2.5) - .06 * math.sin(math.tau * i / 10)) for i in range(10)], .055, 5, closed=True), 60)
    b.add("Hat", "rose", turned(rose(.30), towards((.33, -.24, 5.02), (.70, -.62, .32))), 45)
    for d in ((.9, .1, .3), (.1, -.9, .1)):
        p = (.33, -.22, 5.0)
        b.add("Hat", "leaf", lock([p, tuple(p[k] + d[k] * .22 for k in range(3)), tuple(p[k] + d[k] * .42 - (.05 if k == 2 else 0) for k in range(3))], .11, 3, .25, up=(0, 0, 1)), 45)
    # her hat pin was somebody's rapier
    m = towards((-.62, -.30, 5.36), (.92, .30, -.30)) @ Matrix.Scale(.50, 4)
    steel, guard, grip, _ = blade("rapier")
    b.add("Hat", "steel", turned(steel, m), 25)
    b.add("Hat", "gold", turned(guard, m), 40)
    b.add("Hat", "grip", turned(grip, m), 60)

    # ---- the swords
    for i, (sx, a, kind) in enumerate(SWORDS):
        t, back = math.radians(a), math.radians(23 - 2 * (i // 2))
        d = (sx * math.sin(t) * math.cos(back), math.sin(back), -math.cos(t) * math.cos(back))
        p = (sx * (.10 + .13 * (i // 2)), .46 - .03 * (i // 2), 3.40 + .10 * (i // 2))
        z = Vector(d).normalized()
        y = (Vector((0, 1, 0)) - z * z.y).normalized()
        x = y.cross(z)
        m = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()
        steel, guard, grip, vine = blade(kind)
        part = f"Sword{i + 1}"
        b.add(part, "steel", turned(steel, m), 25)
        b.add(part, "gold", turned(guard, m), 40)
        b.add(part, "grip", turned(grip, m), 60)
        b.add(part, "vine", turned(vine, m), 60)
        b.add(part, "rose", turned(rose(.19), m @ at(0, .09, .44, rot(-70, 0, 0))), 45)
        b.joint(part, "UpperTorso", part, p)

    # ---- arms
    for side, sx in (("Left", 1), ("Right", -1)):
        m = lambda p: (p[0] * sx, p[1], p[2])
        s = Soft()
        s.ball(m(SHOULDER), (.14, .15, .15), .06)
        s.bone(m(SHOULDER), m(ELBOW), .125, .085, .06)
        b.add(side + "UpperArm", "skin", s.mesh(.042, 90), 180)
        for y, out, z, w in ((-.14, .40, 3.36, .25), (.18, .44, 3.34, .25), (.02, .52, 3.46, .27)):
            b.add(side + "UpperArm", "petal", lock([m((.46, .04 + y * .5, 4.02)), m((.46 + out * .72, .04 + y * 1.1, 3.98)), m((.46 + out, .04 + y * 1.7, z))], w, 4, .30, up=(sx * .6, y, .8), segs=4), 45)
        s = Soft()
        s.ball(m(ELBOW), (.095, .10, .10), .04)
        s.bone(m(ELBOW), m((.67, .05, 2.4)), .09, .10, .04)
        s.bone(m((.67, .05, 2.4)), m(WRIST), .10, .07, .04)
        b.add(side + "LowerArm", "skin", s.mesh(.04, 80), 180)
        b.add(side + "LowerArm", "vine", tube(curve([m((.78, .02, 2.72)), m((.64, -.10, 2.56)), m((.55, .06, 2.38)), m((.70, .16, 2.22)), m((.77, .02, 2.08))], 8), [.04] * 7 + [0], 4), 60)
        for q, e in (((.72, .10, 2.50), (.98, .28, 2.78)), ((.72, -.02, 2.30), (.98, .02, 2.56))):
            b.add(side + "LowerArm", "thorn", tube([m(q), m(e)], [.055, 0], 4), 40)
        for y in (-.14, .16):
            b.add(side + "LowerArm", "leaf", lock([m((.66, .04 + y * .4, 2.12)), m((.76, .04 + y, 1.98)), m((.90, .04 + y * 1.9, 2.02))], .12, 3, .25, up=(sx, 0, 0)), 45)
        hx, hy, hz = HAND
        s = Soft().bone(m((hx, hy, WRIST[2] + .02)), m((hx, hy, hz + .14)), .068, .075, .03)
        s.box(m((hx, hy, hz + .08)), (.055, .125, .11), .045, .04)
        b.add(side + "Hand", "skin", s.mesh(.034, 60), 180)
        closed = side == "Right"
        for i in range(4):
            y = hy - .10 + .068 * i
            if closed:
                line = [m((hx + .01, y, hz + .02)), m((hx + .09, y, hz - .08)), m((hx + .0, y, hz - .13)), m((hx - .08, y, hz - .04))]
                r = [.036, .036, .034, .026]
            else:
                sp = (y - hy) * .9
                line = [m((hx + .01, y, hz + .02)), m((hx + .05, y + sp, hz - .18)), m((hx - .01, y + sp * 1.8, hz - .36)), m((hx - .10, y + sp * 2.4, hz - .58))]
                r = [.036, .036, .032, 0]
            b.add(side + "Hand", "finger", tube(line, r, 4), 60)
        b.add(side + "Hand", "finger", tube([m((hx - .02, hy - .10, hz + .10)), m((hx - .10, hy - .18, hz)), m((hx - .12, hy - .20, hz - .16))], [.036, .034, 0], 4), 60)

    # ---- legs of bark, hardly ever seen
    for side, sx in (("Left", 1), ("Right", -1)):
        m = lambda p: (p[0] * sx, p[1], p[2])
        s = Soft().bone(m(HIP), m(KNEE), .17, .115, .06)
        b.add(side + "UpperLeg", "bark", s.mesh(.055, 60), 180)
        s = Soft().bone(m(KNEE), m((.28, .08, .8)), .115, .11, .05).bone(m((.28, .08, .8)), m(ANKLE), .11, .07, .05)
        b.add(side + "LowerLeg", "bark", s.mesh(.05, 60), 180)
        for x, y, r in ((0, -.42, .085), (.17, -.24, .06), (-.13, -.26, .06), (.02, .22, .06)):
            b.add(side + "Foot", "bark", tube([m((.28, .04, .36)), m((.28 + x * .6, .04 + y * .55, .15)), m((.28 + x, .04 + y, .02))], [.08, r, 0], 5), 60)

    # ---- the whip: a grip of sword hilt, three briars plaited
    hx, hy, hz = -HAND[0], HAND[1], HAND[2]
    b.add("Handle", "grip", tube([(hx, hy + .20, hz - .02), (hx, hy - .20, hz - .02)], [.05, .055], 6), 60)
    b.add("Handle", "gold", turned(lathe([(0, -.08), (.08, 0), (0, .07)], 6), at(hx, hy + .24, hz - .02)), 40)
    b.add("Handle", "gold", tube([(hx - .20, hy - .22, hz + .03), (hx, hy - .20, hz - .02), (hx + .20, hy - .22, hz + .03)], [.03, .05, .03], 4), 40)
    x0, y0, z0 = WHIP
    for strand, name in enumerate(("Whip", "WhipA", "WhipB")):
        for i in range(SEGMENTS):
            part = f"{name}{i + 1}"
            thick = .165 - .0105 * i
            line, r = [], []
            for k in range(6):
                u = k / 5
                a = math.tau * (strand / 3 + (i + u) * 1.0)
                w = thick - .0105 * u
                line.append((x0 + math.cos(a) * w * .60, y0 - LONG * (i + u * 1.03 - .015), z0 + math.sin(a) * w * .60))
                r.append(w * .60)
            last = i == SEGMENTS - 1
            if last:
                r[-1] = 0 if strand else r[-1]
            b.add(part, "briar" if strand else "vine", tube(line, r, 5), 60)
            for k in ((1, 3) if strand else (2, 4)):
                p = line[k]
                a = math.tau * (strand / 3 + i + k / 5) + .5
                d = (math.cos(a), -.55, math.sin(a))
                b.add(part, "thorn", tube([p, tuple(p[j] + d[j] * (.27 - .010 * i) for j in range(3))], [.055, 0], 4), 40)
            b.joint(part, "Handle" if i == 0 else f"{name}{i}", part, (x0, y0 - LONG * i, z0))
        if strand == 0:
            y1 = y0 - LONG * SEGMENTS
            tip = [(x0 + x, y, z0 + z) for x, y, z in ((.17, y1 + .30, 0), (0, y1 + .30, .045), (-.17, y1 + .30, 0), (0, y1 + .30, -.045))]
            mid = [(x0 + x, y, z0 + z) for x, y, z in ((.15, y1 - .52, 0), (0, y1 - .52, .04), (-.15, y1 - .52, 0), (0, y1 - .52, -.04))]
            from shapes import _skin
            b.add(f"Whip{SEGMENTS}", "steel", (tip + mid + [(x0, y1 - .86, z0)], _skin([[0, 1, 2, 3], [4, 5, 6, 7], [8]])), 25)

    # ---- joints: parents first
    j = b.joints
    b.joints = []
    b.joint("Root", "HumanoidRootPart", "LowerTorso", (0, 0, 2.0))
    b.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    b.joint("Neck", "UpperTorso", "Head", NECK)
    for side, sx in (("Left", 1), ("Right", -1)):
        b.joint("Mask" + side, "Head", "Mask" + side, (sx * .33, -.10, 4.55))
    b.joint("Hat", "Head", "Hat", (0, .10, 4.86))
    b.joint("HatTip", "Hat", "HatTip", HAT)
    for turn, i in SKIRT:
        t = math.radians(turn)
        b.joint(f"Skirt{i}", "LowerTorso", f"Skirt{i}", (math.sin(t) * .27, .02 - math.cos(t) * .25, 2.32))
    for side, f in (("Right", flip), ("Left", lambda p: p)):
        for name, up, low, p in (("Shoulder", "UpperTorso", "UpperArm", SHOULDER), ("Elbow", "UpperArm", "LowerArm", ELBOW), ("Wrist", "LowerArm", "Hand", WRIST),
                                 ("Hip", "LowerTorso", "UpperLeg", HIP), ("Knee", "UpperLeg", "LowerLeg", KNEE), ("Ankle", "LowerLeg", "Foot", ANKLE)):
            b.joint(side + name, up if up.endswith("Torso") else side + up, side + low, f(p))
    b.joint("RightGrip", "RightHand", "Handle", flip(HAND))
    b.joints += j
    return b


def paint(c):
    P, N, x, y, z = c.P, c.N, np.abs(c.x), c.y, c.z
    out = np.zeros_like(P)
    top = N[:, 2]
    grain, cloud = noise(P, 9, 1), noise(P, 2.2, 2)

    def put(m, colour):
        w = c.mat(m)
        out[w] = colour[w] if np.ndim(colour) == 2 else colour
    # petals: deep at the stem, alive in the middle, dry and pale at the edge, with veins running down
    round_ = np.arctan2(c.x, -(y - .02))
    vein = np.abs(np.sin(round_ * 13 + noise(P, 1.4, 5) * 2.4))
    skirt = c.on("Skirt1", "Skirt2", "Skirt3", "Skirt4")
    pet = mix(WINE_DEEP, WINE, ramp(-z, -2.2, -1.25))
    pet = mix(pet, WINE_PALE, ramp(-z, -1.1, -.45) * .55)
    pet = mix(pet, WINE_DEEP, ramp(-vein, -.16, -.04) * .55 + ramp(cloud, .52, .75) * .35)
    pet = mix(pet, DRY, ramp(-z + (noise(P, 4, 7) - .5) * .35, -.42, -.26) * .75)
    inner = (N[:, 0] * c.x + N[:, 1] * (y - .02)) < 0
    pet = mix(pet, WINE_DEEP * .8, inner * .75)
    small = mix(WINE, WINE_PALE, ramp(x, .72, 1.05) * .7)
    small = mix(small, WINE_DEEP, ramp(cloud, .5, .75) * .5)
    head = c.on("Head")
    pet = np.where(skirt[:, None], pet, np.where(head[:, None], mix(WINE_DEEP, rgb("E0505C"), ramp(-y, .10, .28)), small))
    put("petal", pet)
    put("rose", mix(rgb("E05A55"), WINE_DEEP, ramp(noise(P, 6, 11), .5, .72) * .7))
    leafv = noise(P * (3, 3, 1), 3, 8)
    put("leaf", mix(mix(GREEN, GREEN_DEEP, ramp(leafv, .45, .68) * .7), GREEN_PALE, c.edge * .5 + ramp(z, 4.0, 4.6) * .55 * c.on("UpperTorso")))
    rows = .5 + .5 * np.sin((z * 3.4 + np.cos(round_ * 5) * .22) * math.tau)
    bod = mix(GREEN, GREEN_DEEP, ramp(rows, .45, .95) * .75)
    bod = mix(bod, SKIN, ramp(z - x * .35 + np.maximum(-y, 0) * .1, 3.66, 3.72))
    put("bodice", bod)
    strands = noise(P * (6, 6, .8), 3, 9)
    put("hair", mix(rgb("3A4A3C"), rgb("1C2626"), ramp(strands, .42, .62)))
    skin = mix(SKIN, SKIN_DEEP, ramp(cloud, .5, .8) * .45 + ramp(-top, .3, 1) * .3)
    skin = mix(skin, BARK, ramp(-z, -2.35, -1.75) * c.on("LeftLowerArm", "RightLowerArm") * .8)
    skin = np.where(c.on("LeftHand", "RightHand")[:, None], mix(BARK, BARK_DEEP, ramp(grain, .45, .75) * .5), skin)
    put("skin", skin)
    put("finger", mix(BARK, THORN, ramp(-z, -1.38, -1.12) * c.on("LeftHand")))
    bark = noise(P * (7, 7, 1.2), 2, 10)
    put("bark", mix(BARK, BARK_DEEP, ramp(bark, .42, .62) * .8))
    put("vine", mix(rgb("66794C"), rgb("3A4B38"), ramp(noise(P, 5, 3), .45, .7) * .8))
    put("briar", mix(rgb("7C4A48"), rgb("46283A"), ramp(noise(P, 5, 4), .45, .7) * .8))
    put("thorn", THORN)
    put("gold", mix(GOLD, rgb("7C5530"), ramp(cloud, .5, .8) * .6))
    put("grip", mix(rgb("6B3A3E"), rgb("33202A"), (np.sin((z + c.x * .6 + y * .4) * 46) > .1) * .8))
    st = mix(STEEL, STEEL_DEEP, ramp(noise(P * (1, 1, 2.2), 4, 6), .52, .72) * .55)
    st = mix(st, RUST, ramp(noise(P, 5, 12), .62, .76) * .65)
    put("steel", st)
    put("hollow", mix(HOLLOW, rgb("3E2733"), ramp(y, -.05, .2)))
    put("glow", mix(GLOW, rgb("FFF2C8"), ramp(-y, .16, .26)))
    h = mix(HATC, HAT_DEEP, ramp(noise(P * (1, 1, 2.6), 4, 13), .45, .7) * .6 + ramp(-top, .3, 1) * .45)
    put("hat", mix(h, rgb("6A5E72"), c.edge * .4))

    # her face: cut almond eyes with light behind them, a small dark mouth, gilt in the crack
    m = mix(MASK, MASK_DEEP, ramp(noise(P * (5, 5, 1.1), 3, 14), .5, .72) * .45)
    ex, ez = (x - .155) / .105, (z - 4.565 - (x - .155) * .42) / .046
    lid = np.abs(ex) ** 2.2 + np.abs(ez) ** 1.7
    m = mix(m, rgb("2B1622"), ramp(-lid, -2.3, -1.5))
    m = mix(m, GLOW, ramp(-lid, -.95, -.60))
    m = mix(m, rgb("FFF6D8"), ramp(-(((x - .145) / .035) ** 2 + ((z - 4.562) / .035) ** 2), -1, -.4))
    m = mix(m, WINE, ramp(-(((x - .20) / .085) ** 2 + ((z - 4.42) / .05) ** 2), -1, -.2) * .45)
    mouth = np.abs(z - 4.265 + x * .28)
    m = mix(m, WINE_DEEP, ramp(-(mouth + np.maximum(x - .085, 0) * 3), -.030, -.012))
    m = mix(m, rgb("6A3A3A"), ramp(-np.abs(x - .155 - .012 * np.sin(z * 50)), -.013, -.005) * (z < 4.50) * (z > 4.24) * .7)
    m = mix(m, GOLD, ramp(-x + .010 * np.sin(z * 60), -.020, -.010))
    m = mix(m, MASK_DEEP * .5, N[:, 1] > .25)
    put("mask", m)

    shine = c.mat("glow") | (c.mat("mask") & (lid < .95) & (N[:, 1] < 0))
    hard = c.mat("steel", "gold", "thorn", "mask")
    dark = mix(np.array([.36, .28, .42]), np.ones(3), .18 + .82 * np.clip(c.ao, 0, 1) ** 1.2)
    lit = out * np.where(shine[:, None], 1, dark) * np.where(shine, 1, .94 + .12 * top)[:, None]
    return mix(lit, np.minimum(lit * 1.45 + .08, 1), c.edge * np.where(hard, .7, .30) * ~shine)
