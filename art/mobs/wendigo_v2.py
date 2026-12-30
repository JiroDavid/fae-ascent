"""The Wendigo of the cloister, built again (kind wendigo_v2): a starved hunter. A long bare elk skull under antlers far
too wide, one of them broken; ribs standing out of ashen hide, a pinched belly, the spine in knobs; arms so long the
claws all but drag; the torn burial linen and temple cloth of the cloister's dead hanging off it.

    python3 art/mobs/pbr.py wendigo_v2 [--fast]
    python3 art/mobs/stage.py wendigo_v2 --only sheet,close [--round N]

Built at true size. Blender space: x its left, -y its front, z up, the floor at 0."""
import math
import random

import numpy as np
from mathutils import Vector

import parts_kit as K
from mob_kit import V, ball, spike
from pbr import Creature, rgb
from shapes import Soft, at, lathe, lock, rot, sheet, tube, turned

ROOT_AT = (0, .2, 3.4)
WAIST, NECK, JAW = (0, .22, 3.95), (0, -.5, 6.2), (0, -1.02, 6.42)
SHOULDER, ELBOW, WRIST = V(1.24, -.02, 5.92), V(1.86, .46, 3.98), V(1.98, -.2, 1.98)
HIP, KNEE, ANKLE = V(.52, .25, 3.3), V(.76, -.55, 2.15), V(.72, .5, 1.0)
CHARM = V(1.62, -.55, 7.75)
FLAP = (0, -.36, 3.5)

HIDE, HIDE_DEEP, HIDE_PALE = rgb(94, 84, 82), rgb(38, 32, 36), rgb(176, 162, 144)
BONE, BONE_DEEP = rgb(222, 212, 186), rgb(118, 98, 76)
ANTLER, ANTLER_DEEP = rgb(128, 104, 80), rgb(56, 42, 36)
LINEN, INDIGO, CORD, RED, BLUE = rgb(172, 162, 140), rgb(42, 48, 78), rgb(146, 120, 80), rgb(128, 44, 38), rgb(150, 215, 255)


def tatter(c, part, mat, top, out, long, width, seed, flare=.3):
    """A torn length of cloth: fixed along its top edge, hanging, its end ragged."""
    rnd = random.Random(seed)
    top, out = Vector(top), Vector(out)
    out = Vector((out.x, out.y, 0)).normalized()
    side = out.cross(Vector((0, 0, 1))).normalized()
    rows = []
    for i, (v, w) in enumerate(((0, .8), (.36, 1.0), (.7, .92), (1.0, .8))):
        row = []
        for j, u in enumerate((-.5, -.17, .17, .5)):
            drop = long * v
            if i == 3:
                drop *= (1.0, .62, .9, .55)[(j + seed) % 4] + rnd.uniform(-.08, .08)
            elif i == 2:
                drop *= 1 + rnd.uniform(-.07, .07)
            p = top + side * (width * w * u * (1 - .45 * v * (seed % 3 == 0)) + rnd.uniform(-.16, .16) * width * v + math.sin(seed * 2.1) * .16 * v * v * long * .5) + out * (flare * math.sin(v * 2.2) + .09 * (j % 2) * v + rnd.uniform(-.05, .05) * v) + V(0, 0, -drop)
            row.append(tuple(p))
        rows.append(row)
    c.mesh(part, mat, sheet(rows, .035), 45)


def torso(c):
    s = Soft(True)
    s.ball((0, -.02, 5.25), (.66, .56, .72), .2)                              # the cage
    s.ball((0, .5, 6.08), (.74, .56, .54), .4)                              # the hump
    s.ball((0, -.3, 5.1), (.4, .3, .5), .25)                                  # the keel of the breast
    s.bone((.2, .12, 5.95), tuple(SHOULDER), .36, .24, .25)
    s.ball(tuple(SHOULDER + V(-.02, .02, .06)), .33, .12)
    s.ball((.55, .36, 5.6), (.3, .2, .42), .2)                                # the blade of the shoulder
    s.bone((0, .2, 4.85), (0, .24, 3.9), .3, .25, .3)                         # nothing in the belly
    s.bone((0, .05, 5.95), (0, -.46, 6.25), .34, .22, .25)
    s.bone((0, -.46, 6.25), (0, -.82, 6.6), .22, .2, .15)
    c.soft("UpperTorso", "hide", s, 1300, .06)
    # ribs under tight hide
    for i in range(5):
        z = 5.55 - .25 * i
        w = .66 - .035 * i * i * .6 - .02 * i
        pts = [(.07, -.56 + .03 * i, z - .17), (w * .62, -.52 + .02 * i, z - .08), (w * .97, -.2, z + .03), (w * .93, .2, z + .14), (w * .5, .52, z + .24)]
        on = []
        for q in pts:
            d = [q[0], q[1] + .02, q[2] - 5.25]
            k = 1.035 / math.sqrt((d[0] / .66) ** 2 + (d[1] / .56) ** 2 + (d[2] / .72) ** 2)
            on.append((d[0] * k, d[1] * k - .02, d[2] * k + 5.25))
        for sx in (1, -1):
            c.mesh("UpperTorso", "rib", tube([(x * sx, y, z_) for x, y, z_ in on], [.02, .055, .062, .05, .015], 5), 50)
    for sx in (1, -1):
        c.mesh("UpperTorso", "rib", tube([(sx * .08, -.5, 5.86), (sx * .5, -.34, 5.98), (sx * 1.02, -.1, 6.0)], [.045, .055, .03], 5), 50)
    # the spine
    for i, (y, z) in enumerate(((.06, 6.72), (.56, 6.56), (.96, 6.18), (1.0, 5.72), (.72, 5.2), (.5, 4.75), (.48, 4.35))):
        size = .34 - .03 * abs(i - 2)
        spike(c, "UpperTorso", "rib", [(0, y - .1, z - .06), (0, y + size * .7, z + size * .45), (0, y + size, z + size * .95)], .1, 4, 4, .55)

    s = Soft(True)
    s.ball((0, .26, 3.55), (.42, .3, .3), .15)
    s.bone((.1, .24, 3.95), (0, .24, 3.6), .2, .28, .15)
    s.bone((.14, .25, 3.45), tuple(HIP), .26, .22, .15)
    s.ball((.48, .1, 3.66), (.2, .16, .2), .12)                               # the crest of the hip
    c.soft("LowerTorso", "hide", s, 520, .055)
    ring = [(.47 * math.cos(math.tau * i / 10), .24 + .36 * math.sin(math.tau * i / 10), 3.66 + .06 * math.sin(math.tau * i / 10)) for i in range(10)]
    c.mesh("LowerTorso", "cord", tube(ring, .075, 5, closed=True), 55)

    # the burial linen: narrow rags off the hump with the hide showing between them
    for i, (x, y, z, long, w) in enumerate(((.12, 1.0, 6.28, 2.6, .3), (.56, .84, 6.34, 1.5, .26), (-.44, .92, 6.3, 2.05, .24),
                                             (.98, .34, 6.3, .95, .3), (-1.0, .34, 6.3, 1.7, .34))):
        tatter(c, "UpperTorso", "indigo" if i == 3 else "linen", (x, y, z), (x * .5, 1, 0), long, w, i, .42)
    # a shroud slipped off one shoulder
    tatter(c, "UpperTorso", "linen", (.86, -.42, 6.18), (.5, -1, 0), 1.55, .42, 9, .2)
    tatter(c, "UpperTorso", "linen", (.34, -.64, 5.72), (.2, -1, 0), .75, .26, 10, .12)
    # a ruff of dead hair over the hump and round the shoulders
    rnd = random.Random(61)
    for i, (x, y, z, long, w) in enumerate(((0, .2, 6.66, 1.3, .24), (.3, .34, 6.6, 1.15, .22), (-.3, .34, 6.6, 1.25, .22), (.62, .3, 6.46, 1.05, .2),
                                             (-.62, .3, 6.46, 1.15, .2), (.95, .08, 6.3, .95, .2), (-.95, .08, 6.3, 1.0, .2), (0, .68, 6.56, 1.4, .24),
                                             (.42, .82, 6.34, 1.1, .2), (-.42, .82, 6.34, 1.2, .2), (1.28, .1, 6.24, .85, .17), (-1.28, .1, 6.24, .9, .17),
                                             (.44, -.26, 6.3, .9, .16), (-.44, -.26, 6.3, 1.0, .16))):
        for j, (off, reach) in enumerate(((-.09, 1.0), (.09, .66 + rnd.uniform(-.1, .2)))):
            dx = x * .25 + rnd.uniform(-.14, .14)
            x0 = x + off
            c.mesh("UpperTorso", "mane", lock([(x0, y - .12, z), (x0 + dx * .5, y + .34, z - .06 + .05 * j), (x0 + dx, y + .5 if y > 0 else y - .2, z - long * reach * .55),
                                               (x0 + dx * 1.3 + off, y + .46 if y > 0 else y - .26, z - long * reach)], w * .52, 4, .5, up=(0, 1, 0), segs=4), 50)
    for i, (x, y, long) in enumerate(((.5, .34, 1.75), (-.5, .34, 1.45), (.14, .6, 2.1), (-.2, .58, 1.6))):
        tatter(c, "LowerTorso", "indigo" if i % 2 else "linen", (x, y, 3.66), (x, 1, 0), long, .4, 11 + i, .26)
    for i, sx in enumerate((1, -1)):
        tatter(c, "LowerTorso", "linen", (sx * .56, .06, 3.66), (sx, 0, 0), 1.15 + .3 * i, .34, 17 + i, .2)
    # the front length swings on its own
    tatter(c, "Flap", "indigo", (0, -.22, 3.62), (0, -1, 0), 2.0, .52, 3, .2)
    tatter(c, "Flap", "linen", (.3, -.16, 3.62), (.3, -1, 0), 1.2, .22, 5, .18)


def head(c):
    s = Soft(True)
    s.ball((0, -1.02, 6.8), (.4, .42, .34), .12)                              # the cranium
    s.bone((0, -1.2, 6.76), (0, -2.22, 6.3), .27, .12, .16)                   # the long face
    s.ball((0, -2.2, 6.32), (.17, .2, .13), .1)
    s.bone((.12, -1.3, 6.98), (.4, -1.04, 6.94), .12, .085, .08)              # brow
    s.bone((.2, -1.34, 6.62), (.36, -1.0, 6.66), .1, .09, .1)                 # cheek
    s.ball((.24, -1.38, 6.8), (.15, .2, .12), .04, rot(0, -24, 24), cut=True)  # socket
    s.ball((.065, -2.34, 6.38), (.05, .14, .06), .02, cut=True)               # nostril
    s.ball((0, -1.62, 6.36), (.11, .42, .09), .05, rot(-24, 0, 0), cut=True)
    c.soft("Head", "skull", s, 1300, .03, 48)
    for sx in (1, -1):
        c.mesh("Head", "dark", turned(lathe([(0, -.12), (.1, -.07), (.12, 0), (.09, .07), (0, .11)], 8), at(sx * .185, -1.28, 6.79)), 80)
        c.mesh("Head", "eye", turned(lathe([(0, -.036), (.038, -.01), (.032, .024), (0, .036)], 8), at(sx * .2, -1.39, 6.79)), 80)
    rnd = random.Random(5)
    for sx in (1, -1):
        for i in range(6):
            y = -2.24 + .17 * i
            z = 6.22 + .068 * i
            long = (.3 if i in (0, 1) else .17) * rnd.uniform(.85, 1.15)
            x = sx * (.085 + .022 * i)
            c.mesh("Head", "tooth", tube([(x, y, z + .06), (x * 1.05, y - .01, z - long)], [.042, 0], 4), 40)
    # the lower jaw, long and hung loose
    s = Soft(True)
    s.bone((.16, -1.05, 6.42), (.13, -1.5, 6.05), .1, .085, .08)
    s.bone((.13, -1.5, 6.05), (.03, -2.1, 5.98), .085, .065, .06)
    c.soft("Jaw", "skull", s, 420, .028)
    for sx in (1, -1):
        for i in range(5):
            y = -2.08 + .16 * i
            x = sx * (.05 + .022 * i)
            long = .22 if i == 0 else .14
            c.mesh("Jaw", "tooth", tube([(x, y, 6.0 + .015 * i), (x * 1.08, y - .02, 6.0 + long + .015 * i)], [.038, 0], 4), 40)
    s = Soft(True)
    s.bone((0, -.98, 6.34), (0, -1.5, 6.04), .13, .05, .1)
    c.soft("Jaw", "dark", s, 80, .035)
    antlers(c)


def antlers(c):
    def branch(pts, base, tip=0.0, sides=7, steps=10):
        c.mesh("Head", "antler", K.horn([Vector(p) for p in pts], base, tip, sides, steps, .9), 55)

    main = [(.24, -.92, 7.02), (.86, -.62, 7.5), (1.6, -.55, 7.75), (2.2, -.86, 8.25), (2.25, -1.3, 8.85)]
    branch(main, .17, 0, 8, 14)
    branch([(.56, -.76, 7.3), (.62, -1.2, 7.72), (.5, -1.52, 8.05)], .09)
    branch([(1.2, -.57, 7.66), (1.3, -.36, 8.34), (1.12, -.3, 8.92)], .11)
    branch([(1.82, -.64, 7.9), (2.56, -.5, 8.06), (2.98, -.6, 8.5)], .09)
    branch([(2.18, -.9, 8.3), (1.82, -1.12, 8.72), (1.7, -1.3, 9.0)], .07, 0, 5, 8)
    # the other side is broken off
    stump = [(-.24, -.92, 7.02), (-.86, -.62, 7.46), (-1.42, -.6, 7.62)]
    branch(stump, .17, .11, 8, 10)
    for tip in ((-1.78, -.64, 7.72), (-1.62, -.56, 7.92), (-1.64, -.72, 7.52)):
        branch([stump[-1], tip], .075, 0, 5, 3)
    branch([(-.56, -.76, 7.3), (-.66, -1.22, 7.66), (-.58, -1.56, 7.9)], .09)
    branch([(-1.02, -.6, 7.52), (-1.28, -.34, 8.1), (-1.18, -.2, 8.5)], .09)
    # the charms of the dead tied into them
    for i, (x, y, z, long, w, mat) in enumerate(((1.62, -.56, 7.68, 1.55, .24, "linen"), (1.38, -.58, 7.62, 1.05, .2, "red"), (1.9, -.66, 7.86, .9, .18, "indigo"))):
        tatter(c, "Charm", mat, (x, y, z), (0, -1, 0), long, w, 21 + i, .06)
        c.mesh("Charm", "cord", tube([(x - .09, y, z), (x, y - .03, z + .09), (x + .09, y, z)], [.03, .03, .03], 4), 55)
    tatter(c, "Head", "linen", (-1.04, -.62, 7.48), (0, -1, 0), .9, .2, 31, .06)


def arms(c):
    a, b, w = SHOULDER, ELBOW, WRIST
    s = Soft()
    s.ball(tuple(a), .27, .08)
    s.bone(tuple(a), tuple(a.lerp(b, .45)), .23, .15, .1)
    s.bone(tuple(a.lerp(b, .45)), tuple(b), .15, .13, .08)
    s.ball(tuple(b), .2, .07)
    c.soft("LeftUpperArm", "hide", s, 420, .05)
    spike(c, "LeftUpperArm", "rib", [tuple(b + V(0, .08, 0)), tuple(b + V(.05, .34, .08)), tuple(b + V(.07, .46, .3))], .09, 4, 4)
    s = Soft()
    s.ball(tuple(b), .17, .07)
    s.bone(tuple(b), tuple(b.lerp(w, .34)), .15, .19, .08)
    s.bone(tuple(b.lerp(w, .34)), tuple(w), .19, .11, .1)
    s.ball(tuple(w), .16, .05)
    c.soft("LeftLowerArm", "limb", s, 460, .045)
    for i, t in enumerate((.3, .52)):
        p = b.lerp(w, t)
        ring = [tuple(p + V(.19 * math.cos(math.tau * k / 8), .19 * math.sin(math.tau * k / 8), .03 * math.sin(math.tau * k / 8 * 2) + .07 * i * math.cos(math.tau * k / 8))) for k in range(8)]
        c.mesh("LeftLowerArm", "linen", tube(ring, .05, 4, .5, closed=True), 40)
    tatter(c, "LeftLowerArm", "linen", tuple(b.lerp(w, .34) + V(.2, .06, 0)), (1, .4, 0), 1.0, .24, 41, .12)
    tatter(c, "LeftUpperArm", "linen", tuple(a.lerp(b, .18) + V(.24, .06, 0)), (1, .3, 0), 1.2, .34, 43, .18)

    # the hand: a narrow palm, four fingers far too long and a thumb, hooked pale claws
    s = Soft()
    s.ball(tuple(w), .14, .05)
    s.bone(tuple(w), tuple(w + V(.02, -.1, -.42)), .13, .17, .08)
    c.soft("LeftHand", "limb", s, 180, .035)
    base = w + V(.02, -.11, -.4)
    for dx, long in ((-.2, .82), (-.068, 1.08), (.068, 1.12), (.2, .9)):
        p = base + V(dx * .62, 0, 0)
        k = p + V(dx * .75, -.24, -long * .46)
        t = k + V(dx * .3, -.02, -long * .42)
        c.mesh("LeftHand", "limb", tube([tuple(p), tuple(k), tuple(t)], [.082, .068, .05], 5), 60)
        c.mesh("LeftHand", "claw", tube([tuple(t), tuple(t + V(dx * .1, -.12, -.24)), tuple(t + V(dx * .12, -.36, -.34))], [.062, .042, 0], 4), 40)
    p = base + V(-.14, .04, .2)
    k = p + V(-.24, -.22, -.24)
    t = k + V(-.03, -.05, -.34)
    c.mesh("LeftHand", "limb", tube([tuple(p), tuple(k), tuple(t)], [.085, .068, .05], 5), 60)
    c.mesh("LeftHand", "claw", tube([tuple(t), tuple(t + V(0, -.14, -.18)), tuple(t + V(.04, -.34, -.22))], [.06, .04, 0], 4), 40)


def legs(c):
    h, k, a = HIP, KNEE, ANKLE
    s = Soft()
    s.ball(tuple(h), .25, .08)
    s.bone(tuple(h), tuple(k), .29, .14, .12)
    s.ball(tuple(k), .19, .06)
    c.soft("LeftUpperLeg", "hide", s, 360, .05)
    s = Soft()
    s.ball(tuple(k), .16, .06)
    s.bone(tuple(k), tuple(a), .17, .09, .1)
    s.ball(tuple(a), .15, .06)
    c.soft("LeftLowerLeg", "limb", s, 280, .045)
    spike(c, "LeftLowerLeg", "rib", [tuple(a + V(0, .08, 0)), tuple(a + V(0, .34, .06)), tuple(a + V(0, .42, .28))], .09, 4, 4)
    s = Soft()
    s.ball(tuple(a), .13, .06)
    s.bone(tuple(a), (a.x, -.02, .24), .11, .12, .1)
    s.ball((a.x, -.12, .17), (.24, .28, .15), .1)
    c.soft("LeftFoot", "limb", s, 250, .045)
    for dx, reach in ((-.19, .3), (0, .44), (.19, .32)):
        x = a.x + dx * .6
        c.mesh("LeftFoot", "limb", tube([(x, -.22, .18), (a.x + dx, -.34 - reach * .55, .17), (a.x + dx * 1.25, -.34 - reach, .12)], [.1, .075, .05], 5), 55)
        c.mesh("LeftFoot", "claw", tube([(a.x + dx * 1.25, -.34 - reach, .12), (a.x + dx * 1.4, -.5 - reach, .09), (a.x + dx * 1.45, -.62 - reach, .0)], [.05, .032, 0], 4), 40)
    tatter(c, "LeftUpperLeg", "linen", tuple(h.lerp(k, .35) + V(.26, .08, .05)), (1, .4, 0), .9, .26, 51, .1)


def creature():
    c = Creature("WendigoV2", "wendigo_v2", tuple(ROOT_AT), (0, -2.0, 6.7))
    c.flinch = ["Waist", "Neck"]
    c.dense = {"Head": 1.8, "Jaw": 1.3}
    for name, surface, colour in (("hide", "skin", HIDE), ("limb", "skin", HIDE_DEEP), ("rib", "bone", HIDE_PALE), ("skull", "bone", BONE),
                                  ("mane", "cloth", rgb(46, 38, 40)), ("tooth", "bone", BONE), ("claw", "bone", BONE), ("dark", "skin", rgb(14, 11, 14)), ("antler", "antler", ANTLER),
                                  ("linen", "cloth", LINEN), ("indigo", "cloth", INDIGO), ("red", "cloth", RED), ("cord", "cloth", CORD),
                                  ("eye", "eye", BLUE)):
        c.material(name, surface, colour)
    torso(c)
    head(c)
    arms(c)
    legs(c)
    for part in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot"):
        c.mirrors["Right" + part] = "Left" + part

    c.joint("Root", "HumanoidRootPart", "LowerTorso", ROOT_AT)
    c.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    c.joint("Neck", "UpperTorso", "Head", NECK)
    c.joint("Jaw", "Head", "Jaw", JAW)
    c.joint("Charm", "Head", "Charm", tuple(CHARM))
    c.joint("Flap", "LowerTorso", "Flap", FLAP)
    # its right is -x here
    for side, sx in (("Right", -1), ("Left", 1)):
        for name, parent, child, p in (("Shoulder", "UpperTorso", "UpperArm", SHOULDER), ("Elbow", "UpperArm", "LowerArm", ELBOW), ("Wrist", "LowerArm", "Hand", WRIST),
                                       ("Hip", "LowerTorso", "UpperLeg", HIP), ("Knee", "UpperLeg", "LowerLeg", KNEE), ("Ankle", "LowerLeg", "Foot", ANKLE)):
            c.joint(side + name, parent if parent.endswith("Torso") else side + parent, side + child, (p.x * sx, p.y, p.z))
    c.blend = [("LowerTorso", "UpperTorso", .22)]
    c.paint = paint
    return c


def paint(c):
    P = c.P
    x, y, z = c.x, c.y, c.z
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1 = c.noise(P, 1.6, 11, 3)
    n2 = c.noise(P, 5.0, 13, 3)
    fine = c.noise(P, 14.0, 17, 2)
    grain = c.noise(P * np.array((10.0, 10.0, 1.4)), 1.0, 5, 2)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    hide = c.mat("hide", "limb")
    lay(HIDE_DEEP, ramp(n1, .46, .68) * .75, hide)
    lay(HIDE_PALE, ramp(n2, .62, .82) * .45, hide)
    lay(rgb(62, 48, 52), ramp(grain, .54, .70) * .45, hide)
    lay(HIDE_DEEP, ramp(-(z + (n1 - .5) * .6), -2.6, -1.4) * .8, c.mat("limb"))
    lay(rgb(22, 18, 22), ramp(-z, -1.3, -.5) * .7, c.mat("limb"))
    mane = c.mat("mane")
    lay(rgb(22, 18, 22), ramp(grain, .46, .64) * .8, mane)
    lay(rgb(140, 130, 118), c.tip * .7 * ramp(n1, .4, .6), mane)
    rib = c.mat("rib")
    lay(HIDE, ramp(n1, .50, .72) * .6, rib)
    lay(BONE, ramp(fine, .70, .86) * .35, rib)

    skull = c.mat("skull")
    lay(BONE_DEEP, ramp(n1, .47, .70) * .65, skull)
    lay(rgb(112, 116, 90), ramp(n2, .66, .82) * ramp(z, 6.8, 7.1) * .6, skull)
    eye = np.sqrt(((np.abs(x) - .22) / .2) ** 2 + ((y + 1.36) / .26) ** 2 + ((z - 6.8) / .17) ** 2)
    lay(rgb(34, 24, 26), ramp(-eye, -1.3, -.8) * .95, skull)
    crack = np.abs(x - .06 - (y + 1.6) * .16 - (n2 - .5) * .1)
    lay(rgb(62, 46, 38), ramp(-crack, -.022, -.006) * ((z > 6.35) & (y > -2.0) & (y < -.9)) * .9, skull)
    lay(rgb(62, 46, 38), ramp(-np.abs(x + np.sin(y * 24) * .012), -.014, -.004) * (z > 6.9) * .8, skull)
    lay(rgb(86, 68, 52), ramp(-y, 2.05, 2.35) * .5, skull)
    lay(BONE_DEEP, ramp(-z, -6.3, -5.9) * .5, c.mat("tooth"))
    claw = c.mat("claw")
    lay(rgb(58, 46, 40), ramp(c.base, .45, .95) * .75 if hasattr(c, "base") else (1 - c.tip) * .7, claw)

    antler = c.mat("antler")
    lay(ANTLER_DEEP, ramp(grain, .46, .66) * .8, antler)
    lay(BONE, ramp(np.abs(x), 1.9, 2.9) * .8 + ramp(z, 8.4, 9.0) * .7, antler)

    linen = c.mat("linen")
    lay(rgb(108, 92, 70), ramp(n1, .48, .70) * .75, linen)
    lay(rgb(200, 192, 170), ramp(fine, .72, .86) * .4, linen)
    lay(rgb(72, 56, 46), ramp(-(z + (n2 - .5) * 1.1), -3.4, -1.8) * .7, linen)
    lay(rgb(128, 112, 90), ramp(grain, .56, .7) * .4, linen)
    indigo = c.mat("indigo")
    lay(rgb(26, 26, 40), ramp(n1, .46, .68) * .7, indigo)
    lay(rgb(100, 104, 128), ramp(fine, .74, .88) * .35, indigo)
    # the mark of the cloister, nearly worn off the front length
    ring = np.sqrt(x ** 2 + (z - 2.55) ** 2)
    mark = ((np.abs(ring - .19) < .035)).astype(float)
    for dx, dz in ((0, .08), (-.07, -.05), (.07, -.05)):
        mark += (np.sqrt((x - dx) ** 2 + (z - 2.55 - dz) ** 2) < .045)
    lay(rgb(190, 182, 160), mark * ramp(n2, .3, .55) * .9, indigo & (y < -.25))
    cord = c.mat("cord", "red")
    lay(rgb(60, 40, 34), ramp(n1, .50, .72) * .55, cord)
    eyes = c.mat("eye")
    c.colour[eyes] = np.asarray(rgb(120, 214, 255))
    c.glow[eyes] = np.asarray(rgb(120, 214, 255))
    c.wet[eyes] = .6


CLOSE = (("skull", (0, -1.6, 6.55), 35, 2, 2.2), ("skull from the side", (0, -1.5, 6.55), 85, 2, 2.6), ("antlers and charms", (0, -.7, 7.9), 8, 2, 4.6),
         ("ribs and shroud", (0, 0, 4.9), 40, 8, 3.6), ("hand", (1.9, -.3, 1.2), 50, 8, 2.4), ("back", (0, .4, 4.6), 160, 14, 5.4))

POSES = {"standing": {}}
