"""Cloister Oni: the guard of a temple, tall and stooped, all chest and arms. A plain iron half mask his horns have
grown through, one thick rope belt over a torn skirt, a studded club as long as his leg.

    python3 art/mobs/pbr.py cloister_oni            model, maps, FBX, rig
    python3 art/mobs/mob_sheet.py cloister_oni      review sheet

Blender space: x his left, -y the front, z up, the floor at 0. The right side is the left one mirrored."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

import parts_kit as K  # noqa: E402
from mob_kit import V, ball, rod, spike, worn  # noqa: E402
from pbr import Creature, rgb  # noqa: E402
from shapes import Soft, box, curve, sheet, tube, lathe, turned, at as placed  # noqa: E402

SKIN, NAIL, IRON, HORN = rgb(118, 54, 40), rgb(44, 30, 26), rgb(104, 102, 100), rgb(188, 168, 132)
CLOTH, ROPE, WOOD, LEATHER = rgb(150, 122, 80), rgb(176, 152, 106), rgb(66, 46, 32), rgb(62, 42, 30)
TOOTH, DARK, EMBER = rgb(214, 196, 158), rgb(16, 8, 8), rgb(255, 150, 40)

ROOT_AT, HIPS, WAIST, NECK = V(0, 0, 3.6), V(0, .1, 3.5), V(0, .12, 4.15), V(0, -.85, 6.35)
SH, EL, WR, FIST = V(1.95, -.2, 6.05), V(2.55, -.02, 4.3), V(2.76, -.42, 2.75), V(2.8, -.55, 2.3)
HIP, KNEE, FOOT = V(.82, .12, 3.35), V(1.05, -.42, 1.95), V(1.12, -.02, 0)
GRIP = V(-2.8, -.55, 2.3)
CLUB_WAY = V(-.07, .84, -.54).normalized()
CLUB_TIP = GRIP + CLUB_WAY * 3.35


def torso(c):
    f = Soft(mirror=True)
    f.ball((0, -.3, 5.55), (1.45, 1.05, 1.05), .1)              # rib cage
    f.ball((0, .38, 5.85), (1.5, .98, .95), .4)                # the hump of his back
    f.ball((.66, -.98, 5.62), (.82, .46, .56), .16)            # chest
    f.ball((1.0, .15, 6.3), (.9, .72, .55), .4)                # the slope from neck to shoulder
    f.ball((1.72, -.15, 6.08), (.8, .82, .72), .28)            # shoulder
    f.ball((1.0, .5, 5.2), (.62, .5, .95), .3)                 # the broad of the back
    f.ball((0, -.35, 4.65), (.92, .8, .78), .35)               # belly
    f.ball((0, .1, 4.15), (.84, .72, .55), .35)
    f.limb((0, -.35, 6.15), (0, -.95, 6.45), .62, .48, .35)    # the neck, thrust forward
    f.limb((0, -1.45, 6.0), (0, -1.38, 4.6), .05, .05, .2, cut=True)
    f.limb((0, 1.45, 6.6), (0, .95, 4.3), .09, .09, .25, cut=True)
    f.limb((.05, -1.18, 4.72), (.62, -1.0, 4.86), .04, .02, .2, cut=True)
    c.soft("Chest", "skin", f, 3600, .065)
    # knuckles of the spine where the hump is highest
    for k in range(5):
        u = k / 4
        p = V(0, .88 + .4 * math.sin(math.pi * u * .8 + .2), 6.5 - 1.5 * u)
        spike(c, "Chest", "skin", [p, p + V(0, .2, .06), p + V(0, .3, -.02)], .19 - .03 * k, 6, 4, .7)


def head(c):
    f = Soft(mirror=True)
    f.ball((0, -1.25, 6.62), (.66, .66, .62), .1)
    f.ball((0, -1.68, 6.18), (.66, .56, .36), .22)              # the heavy jaw
    f.ball((.34, -1.56, 6.34), (.34, .36, .3), .16)
    f.ball((0, -1.93, 6.52), (.2, .18, .2), .12)               # nose
    f.limb((0, -2.12, 6.32), (.34, -2.02, 6.34), .055, .05, .08, cut=True)  # mouth
    f.ball((0, -.95, 6.5), (.55, .5, .55), .25)
    # ears, long and low
    f.limb((.6, -1.1, 6.55), (1.02, -.82, 6.78), .15, .03, .1)
    c.soft("Head", "skin", f, 1100, .045)
    for s in (-1, 1):
        c.mesh("Head", "tooth", K.tusk((s * .3, -2.02, 6.27), .38, .085, way=(s * .16, -.2, 1), lift=(0, 1, 0), curl=.25, sides=6), 40)
    mask(c)


def face_y(x, z):
    """Where the front of the mask lies: a shallow keel over the upper face."""
    return -1.99 + .72 * (abs(x) / .72) ** 2 + .12 * max(0, z - 6.9) * 2.2


def mask(c):
    xs = (-.72, -.56, -.36, -.14, 0, .14, .36, .56, .72)
    top = (6.98, 7.12, 7.19, 7.2, 7.24, 7.2, 7.19, 7.12, 6.98)
    low = (6.62, 6.46, 6.52, 6.52, 6.3, 6.52, 6.52, 6.46, 6.62)
    grid = []
    for k in range(6):
        u = k / 5
        grid.append([(x, face_y(x, b + (t - b) * u) - (.06 if x == 0 else 0), b + (t - b) * u) for x, t, b in zip(xs, top, low)])
    c.mesh("Head", "iron", sheet(grid, .11), 30)
    # one heavy brow bar, two slits under it and the nose ridge: that is all the face there is
    brow = [(x, face_y(x, 6.94) - .07, 6.95 + .07 * (abs(x) / .7) - .05 * (x == 0)) for x in (-.7, -.45, -.18, 0, .18, .45, .7)]
    c.mesh("Head", "iron", tube([V(*p) for p in brow], [.055, .085, .1, .09, .1, .085, .055], 6), 45)
    c.mesh("Head", "iron", tube([V(0, face_y(0, z) - .07, z) for z in (7.16, 6.95, 6.7, 6.42)], [.035, .05, .085, .05], 6), 45)
    for s in (-1, 1):
        inner, outer = V(s * .12, face_y(.12, 6.75) - .02, 6.71), V(s * .5, face_y(.5, 6.84) - .02, 6.86)
        c.mesh("Head", "dark", tube([inner, inner.lerp(outer, .5) + V(0, -.012, 0), outer], [.06, .125, .045], 6, .55), 50)
        c.mesh("Head", "ember", tube([inner.lerp(outer, .3) + V(0, -.08, -.005), inner.lerp(outer, .5) + V(0, -.1, -.005),
                                      inner.lerp(outer, .72) + V(0, -.072, .0)], [.02, .055, .014], 5, .5), 60)
        # horns: out of the skull through the iron, which has split round them
        root = V(s * .34, face_y(.34, 7.12) + .06, 7.08)
        c.mesh("Head", "horn", K.horn([root, root + V(s * .14, -.2, .27), root + V(s * .34, -.19, .6), root + V(s * .42, .0, .9)],
                                      .17, 0, 9, 12, ridges=4, depth=.09), 45)
        ring = [root + V(math.cos(a) * .185, -.05 + .02 * (i % 2), math.sin(a) * .15 + .025) for i, a in
                ((i, math.tau * i / 9) for i in range(10))]
        c.mesh("Head", "iron", tube(ring, [.04 + .022 * (i % 2) for i in range(10)], 4), 30)
        for x, z in ((.6, 7.0), (.6, 6.58), (.2, 6.52)):
            ball(c, "Head", "iron", (s * x, face_y(x, z) - .02, z), .045)


def arm(c):
    """The left one. The right is its mirror."""
    up = Soft()
    up.ball(tuple(SH + V(.05, 0, -.05)), (.62, .66, .62), .1)
    up.limb(tuple(SH), tuple(EL), .52, .34, .2)
    up.ball(tuple(SH.lerp(EL, .5) + V(.03, -.14, 0)), (.42, .46, .66), .2)
    up.ball(tuple(SH.lerp(EL, .42) + V(.1, .18, 0)), (.38, .4, .7), .2)
    c.soft("LeftArm", "skin", up, 850, .055)
    fore = Soft()
    fore.ball(tuple(EL), .37, .1)
    fore.limb(tuple(EL), tuple(WR), .38, .27, .15)
    fore.ball(tuple(EL.lerp(WR, .33) + V(.02, -.08, 0)), (.46, .48, .7), .25)
    # the fist, curled round a haft that runs front to back
    fist = FIST
    fore.ball(tuple(fist + V(0, .02, .08)), (.4, .46, .42), .18)
    for k in range(4):
        y = fist.y - .31 + .2 * k
        fore.limb((fist.x + .33, y, fist.z + .12), (fist.x + .3, y, fist.z - .3), .12, .11, .07)
        fore.limb((fist.x + .3, y, fist.z - .3), (fist.x - .12, y, fist.z - .38), .11, .09, .06)
    fore.limb((fist.x - .28, fist.y - .22, fist.z + .12), (fist.x - .18, fist.y - .48, fist.z - .16), .16, .11, .1)
    c.soft("LeftForearm", "skin", fore, 1200, .05)
    # an old iron band above the wrist, the only iron on him but the mask
    along = (WR - EL).normalized()
    for a, b, r in ((.56, .9, .40), (.54, .6, .44), (.86, .92, .43)):
        p, q = EL.lerp(WR, a), EL.lerp(WR, b)
        rr = [r - .02 * a, r - .06 * b]
        c.mesh("LeftForearm", "iron", tube([p, q], rr, 10, 1.05), 30)
    for k in range(6):
        ang = math.tau * k / 6
        side = along.cross(V(0, 1, 0)).normalized()
        out = side * math.cos(ang) + along.cross(side) * math.sin(ang)
        ball(c, "LeftForearm", "iron", tuple(EL.lerp(WR, .73) + out * .39), .055)


def leg(c):
    th = Soft()
    th.limb(tuple(HIP), tuple(KNEE), .62, .4, .1)
    th.ball(tuple(HIP.lerp(KNEE, .4) + V(.04, -.06, 0)), (.6, .62, .78), .25)
    c.soft("LeftThigh", "skin", th, 700, .06)
    sh = Soft()
    ankle = V(1.12, .06, .42)
    sh.ball(tuple(KNEE), .4, .1)
    sh.limb(tuple(KNEE), tuple(ankle), .38, .23, .15)
    sh.ball(tuple(KNEE.lerp(ankle, .34) + V(.02, .14, 0)), (.42, .46, .58), .25)
    sh.ball((1.12, -.12, .26), (.42, .6, .28), .2)
    for k, (x, y, r) in enumerate(((.86, -.72, .17), (1.17, -.8, .19), (1.46, -.62, .15))):
        sh.limb((1.12 + (x - 1.12) * .5, -.2, .22), (x, y, r - .01), .2, r, .1)
    sh.box((1.1, -.2, -.5), (1.5, 1.5, .5), .02, .03, cut=True)
    c.soft("LeftShin", "skin", sh, 800, .05)
    for x, y, r in ((.86, -.72, .17), (1.17, -.8, .19), (1.46, -.62, .15)):
        c.mesh("LeftShin", "nail", K.tusk((x, y - r * .5, r * .95), .24, r * .5, way=(0, -1, -.35), lift=(0, 0, -1), curl=.3, sides=6), 40)
    # bound ankles, the same rope as the belt
    for k, z in enumerate((.56, .7)):
        ring = [(ankle.x + .27 * math.cos(math.tau * i / 10), ankle.y - .06 * k + .3 * math.sin(math.tau * i / 10), z + .02 * (i % 2)) for i in range(11)]
        c.mesh("LeftShin", "rope", tube([V(*p) for p in ring], [.075] * 11, 5), 50)


def waist_ring(a, rx=1.02, ry=.92, z=3.86):
    """a: 0 in front, pi/2 at his left."""
    return V(rx * math.sin(a), .08 - ry * math.cos(a), z + .06 * math.cos(a) * -1)


def panel(c, part, a0, a1, length, seed, cols=19, rows=9, thick=.075):
    """Heavy cloth hung from the belt in pipes of folds, its hem torn."""
    rnd = random.Random(seed)
    hem = [length * (1 - .3 * rnd.random() - (.2 if rnd.random() > .8 else 0)) for _ in range(cols)]
    grid = []
    for k in range(rows):
        u = k / (rows - 1)
        row = []
        for i in range(cols):
            a = a0 + (a1 - a0) * i / (cols - 1)
            fold = math.sin(i * 1.55 + seed) * (.05 + .17 * u) + math.sin(i * .7 + seed * 2) * .08 * u
            p = waist_ring(a, 1.02 + .34 * u + fold, .9 + .38 * u + fold, 3.84)
            drop = hem[i] * u
            row.append((p.x, p.y, p.z - drop))
        grid.append(row)
    c.mesh(part, "cloth", sheet(grid, thick), 50)


def hips(c):
    f = Soft(mirror=True)
    f.ball((0, .12, 3.55), (.92, .72, .6), .1)
    f.ball((.55, .25, 3.35), (.55, .55, .5), .25)
    f.ball((0, .05, 4.05), (.8, .66, .5), .3)
    c.soft("Hips", "skin", f, 800, .065)
    for k, (z, r, turns) in enumerate(((3.98, .21, 9), (3.68, .17, 10))):
        ring = [waist_ring(math.tau * i / 24, 1.04 - .02 * k, .93 - .02 * k, z + .05 * math.sin(i * .9 + k * 2)) for i in range(25)]
        c.mesh("Hips", "rope", K.rope(ring, r, 3, turns, 60, 4), 55)
    knot = waist_ring(.42, 1.14, 1.03, 3.78)
    for dx, dz, r in ((0, 0, .3), (.17, .1, .2), (-.16, -.08, .2)):
        ball(c, "Hips", "rope", tuple(knot + V(dx, 0, dz)), r)
    for k, (dx, drop) in enumerate(((-.12, 1.35), (.2, 1.0))):
        pts = [knot + V(dx * .4, -.08, -.15), knot + V(dx, -.3 - .05 * k, -drop * .5), knot + V(dx * 1.5, -.32, -drop)]
        c.mesh("Hips", "rope", K.rope(pts, .13, 3, 3, 14, 4), 55)
        for j in range(5):
            spike(c, "Hips", "rope", [pts[-1], pts[-1] + V((j - 2) * .05, 0, -.18), pts[-1] + V((j - 2) * .11, -.02, -.38)], .05, 3, 3)
    panel(c, "SkirtFront", -1.2, 1.2, 2.15, 3)
    panel(c, "SkirtBack", math.pi - 1.3, math.pi + 1.3, 2.35, 8)
    panel(c, "Hips", 1.2, math.pi - 1.3, 1.05, 5, 7, 6)
    panel(c, "Hips", math.pi + 1.3, math.tau - 1.2, 1.05, 6, 7, 6)


def club(c):
    d = CLUB_WAY
    side = d.cross(V(1, 0, 0)).normalized()
    other = d.cross(side)
    at = lambda s: GRIP + d * s
    stations = ((-.6, .1), (-.5, .17), (-.42, .13), (.6, .15), (1.0, .2), (1.7, .31), (2.4, .42), (3.05, .47), (3.3, .42), (3.42, .2))
    c.mesh("Club", "wood", tube([at(s) for s, _ in stations], [r for _, r in stations], 8), 26)
    for s0, s1 in ((-.36, -.14), (-.06, .16), (.24, .46)):
        c.mesh("Club", "leather", tube([at(s0), at(s1)], [.185, .19], 8), 40)
    for s, r in ((1.72, .36), (3.08, .52)):
        c.mesh("Club", "iron", tube([at(s - .09), at(s + .09)], [r, r + .012], 10), 25)
    for k, (s, n, turn) in enumerate(((2.05, 6, 0), (2.42, 6, .5), (2.78, 6, 0))):
        r = float(np.interp(s, [p[0] for p in stations], [p[1] for p in stations]))
        for i in range(n):
            a = math.tau * (i + turn) / n
            out = side * math.cos(a) + other * math.sin(a)
            p = at(s) + out * (r - .06)
            c.mesh("Club", "iron", tube([p, p + out * .12, p + out * .27], [.14, .11, 0], 5), 20)
    spike(c, "Club", "iron", [at(3.4), at(3.55), at(3.68)], .14, 5, 3, 1.0)


def creature():
    # hide, not orange peel: broader and much quieter than the shared skin
    for module in ("pbr", "__main__"):
        getattr(sys.modules[module], "SURFACES", {})["hide"] = dict(rough=.62, metal=0, locks=(26, .2, .06, .018, .018, .0, 1), speck=.012)
    c = Creature("CloisterOni", "cloister_oni", tuple(ROOT_AT), (0, -1.6, 5.6))
    c.flinch = ["Waist", "Neck"]
    for name, surface, colour in (("skin", "hide", SKIN), ("nail", "horn", NAIL), ("iron", "iron", IRON), ("horn", "horn", HORN),
                                  ("cloth", "cloth", CLOTH), ("rope", "cloth", ROPE), ("wood", "wood", WOOD), ("leather", "leather", LEATHER),
                                  ("tooth", "bone", TOOTH), ("dark", "cloth", DARK), ("ember", "eye", EMBER)):
        c.material(name, surface, colour)
    torso(c)
    head(c)
    arm(c)
    leg(c)
    hips(c)
    club(c)
    c.mirrors = {"RightArm": "LeftArm", "RightForearm": "LeftForearm", "RightThigh": "LeftThigh", "RightShin": "LeftShin"}
    flip = lambda p: V(-p.x, p.y, p.z)
    c.joint("Root", "HumanoidRootPart", "Hips", HIPS)
    c.joint("Waist", "Hips", "Chest", WAIST)
    c.joint("Neck", "Chest", "Head", NECK)
    for side, way in (("Right", flip), ("Left", lambda p: p)):
        c.joint(side + "Shoulder", "Chest", side + "Arm", way(SH))
        c.joint(side + "Elbow", side + "Arm", side + "Forearm", way(EL))
        c.joint(side + "Hip", "Hips", side + "Thigh", way(HIP))
        c.joint(side + "Knee", side + "Thigh", side + "Shin", way(KNEE))
    c.joint("Grip", "RightForearm", "Club", GRIP)
    c.joint("SkirtFront", "Hips", "SkirtFront", waist_ring(0))
    c.joint("SkirtBack", "Hips", "SkirtBack", waist_ring(math.pi))
    c.blend = [("Chest", "Head", .2), ("Hips", "Chest", .25)]
    c.dense = {"Head": 1.5}
    c.paint = paint
    return c


def paint(c):
    x, y, z, N = c.x, c.y, c.z, c.N
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1, n2, n3 = c.noise(c.P, 1.1, 31, 3), c.noise(c.P, 3.6, 5, 3), c.noise(c.P, 9.0, 12, 2)

    def lay(colour, amount, only):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    names = ("Head", "Chest", "Hips", "LeftArm", "LeftForearm", "LeftThigh", "LeftShin", "Club", "SkirtFront", "SkirtBack")
    edge = worn(c, names, .07)
    skin = c.mat("skin")
    lay(rgb(72, 30, 28), ramp(n1, .42, .7) * .7, skin)
    lay(rgb(150, 76, 50), ramp(N[:, 2], .05, .9) * .55, skin)
    lay(rgb(168, 92, 62), ramp(n2, .55, .75) * ramp(N[:, 2], -.2, .6) * .35, skin)
    lay(rgb(62, 40, 44), ramp(y, .5, 1.3) * ramp(z, 4.6, 6.4) * .6, skin)              # the hump is darker and greyer
    lay(rgb(48, 14, 14), ramp(1 - c.ao, .25, .65) * .85, skin)
    lay(rgb(184, 122, 96), ramp(c.noise(c.P * np.array((1, 1, 3.2)), 2.6, 44, 2), .73, .8) * .5, skin)   # old cuts
    lay(rgb(58, 34, 30), ramp(.9 - z, 0, .8) * ramp(n2, .35, .65), skin)               # dirt up his shins

    cloth = c.mat("cloth")
    lay(rgb(112, 86, 56), ramp(n1, .44, .68) * .7, cloth)
    weave = .5 + .5 * np.sin(z * 38 + (n2 - .5) * 6)
    lay(rgb(178, 152, 106), weave * .14 * ramp(n2, .35, .6), cloth)
    lay(rgb(86, 30, 26), ramp(.32 - np.abs(z - 2.35 - (n1 - .5) * .12), 0, .1) * .85, cloth)     # one faded red band
    lay(rgb(56, 40, 30), ramp(2.3 - z + (n2 - .5) * 1.2, 0, 1.0) * .8, cloth)          # the mud of years on the hem
    lay(rgb(200, 178, 134), edge * .45, cloth)
    c.colour[cloth] *= (.45 + .55 * ramp(c.ao, .3, .95))[cloth, None]

    rope = c.mat("rope")
    twist = .5 + .5 * np.sin((x + z * 1.7 - y) * 34)
    lay(rgb(104, 82, 54), twist * .45 + ramp(n1, .5, .7) * .4, rope)
    lay(rgb(226, 204, 154), edge * .5, rope)
    c.colour[rope] *= (.4 + .6 * ramp(c.ao, .3, .95))[rope, None]

    iron = c.mat("iron")
    lay(rgb(62, 62, 66), ramp(n1, .4, .65) * .7, iron)
    lay(rgb(116, 70, 44), ramp(n2, .54, .72) * .7 + ramp(1 - c.ao, .3, .7) * .6, iron)
    lay(rgb(150, 150, 150), ramp(n3, .66, .78) * .35, iron)
    lay(rgb(206, 202, 192), edge * (.55 + .45 * ramp(n2, .35, .65)), iron)
    lay(rgb(34, 30, 30), ramp(c.noise(c.P * np.array((1, 1, .3)), 6, 71, 2), .7, .76) * .7, iron)   # streaks
    c.colour[iron] *= (.6 + .4 * ramp(c.ao, .3, .95))[iron, None]
    c.metal[iron] = .55
    c.rough[iron] = (.42 + .25 * ramp(n2, .4, .7))[iron]

    wood = c.mat("wood")
    grain = c.noise(c.P * np.array((7, 1.2, 1.2)), 1.0, 9, 2)
    lay(rgb(112, 80, 52), ramp(grain, .55, .7) * .7, wood)
    lay(rgb(34, 22, 18), ramp(.42 - grain, .0, .1) * .7, wood)
    lay(rgb(170, 134, 92), edge * .7, wood)
    lay(rgb(96, 24, 20), ramp(n2, .58, .74) * ramp(np.linalg.norm(c.P - np.array(CLUB_TIP), axis=1) * -1, -1.3, -.2) * .7, wood)

    horn = c.mat("horn")
    lay(rgb(92, 62, 44), ramp(7.55 - z, 0, .5), horn)
    lay(rgb(56, 36, 30), ramp(z, 7.75, 8.05) * .8, horn)
    lay(rgb(232, 218, 186), edge * .5, horn)
    lay(rgb(130, 100, 70), ramp(n2, .5, .7) * .5, c.mat("tooth"))
    ember = c.mat("ember")
    c.glow[ember] = np.asarray(EMBER)
    c.wet[:] = np.maximum(c.wet, skin * ramp(n2, .62, .8) * .2)
