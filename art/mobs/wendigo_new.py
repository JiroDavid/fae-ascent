"""The Wendigo built again (kind wendigo_new): the tall thin thing at the edge of the firelight. Stooped, the arms nearly
to the ground, a weathered deer skull tied on as a mask over a dark face, two broken antlers of unequal length with old
prayer ribbons, and a coat of hanging moss and bark strips. Pale only on the mask and the claws, two points of cold blue.

    python3 art/mobs/pbr.py wendigo_new [--fast]
    python3 art/mobs/stage.py wendigo_new --only sheet,close [--round N]

Blender space: x its left, -y its front, z up, the floor at 0. Units are the player's (hips turn at 2.0)."""
import math
import random

import numpy as np
from mathutils import Vector

from pbr import Creature, rgb
from shapes import Soft, at, lathe, lock, rot, sheet, tube, turned

SHOULDER, ELBOW, WRIST = (.82, .08, 3.96), (1.00, .08, 2.55), (1.02, .08, 1.16)
HIP, KNEE, ANKLE = (.34, .05, 1.92), (.40, .05, 1.10), (.40, .05, .42)
WAIST, NECK, JAW = (0, .05, 2.3), (0, -.32, 4.16), (0, -.66, 4.36)
CHARM = (.86, -.62, 5.50)

FACE = rgb(24, 22, 26)
BARK, BARK_DEEP, BARK_PALE = rgb(80, 58, 42), rgb(38, 28, 24), rgb(122, 96, 68)
MOSS, MOSS_DEEP, MOSS_TIP = rgb(82, 96, 60), rgb(40, 50, 40), rgb(146, 150, 94)
BONE, BONE_DEEP = rgb(214, 202, 172), rgb(128, 108, 82)
ANTLER, ANTLER_DEEP = rgb(146, 122, 92), rgb(70, 54, 42)
CORD, RED, OCHRE, LINEN, BLUE = rgb(150, 124, 86), rgb(130, 48, 40), rgb(176, 128, 52), rgb(176, 166, 146), rgb(120, 190, 255)


def strip(c, part, mat, top, out, long, width, rnd, sway=.12):
    """A hanging strip of the coat: leaves the body outwards, then falls and ends ragged."""
    top, out = Vector(top), Vector(out).normalized()
    side = out.cross(Vector((0, 0, 1)))
    wob = side * rnd.uniform(-sway, sway)
    mid = top + out * .14 + Vector((0, 0, -long * .45)) + wob
    end = top + out * rnd.uniform(.10, .26) + Vector((0, 0, -long)) - wob * .5
    # two tails of different length from one root: a torn strip, not a leaf
    split = side * width * .34
    for way, reach, wide in ((1, 1.0, .62), (-1, .68, .46)):
        c.mesh(part, mat, lock([tuple(top + split * way * .3), tuple(top.lerp(mid, reach) + split * way), tuple(top.lerp(end, reach) + split * way * 1.6)],
                               width * wide, 4, .24, up=tuple(out), segs=3), 50)


def coat(c, part, centre, rx, ry, z, angles, long, width, seed, drop=0.0):
    """A row of strips round a ring, moss and bark by turns."""
    rnd = random.Random(seed)
    for i, a in enumerate(angles):
        a = math.radians(a + rnd.uniform(-7, 7))
        d = Vector((math.sin(a), -math.cos(a), 0))
        top = Vector((centre[0] + d.x * rx, centre[1] + d.y * ry, z + rnd.uniform(-.06, .06)))
        strip(c, part, "moss" if (i + seed) % 3 else "bark", top, d + Vector((0, 0, .1)), long * rnd.uniform(.75, 1.2) + drop * max(0, d.y),
              width * rnd.uniform(.85, 1.15), rnd)


def along(a, b, t):
    return Vector(a).lerp(Vector(b), t)


def torso(c):
    s = Soft(True)
    s.ball((0, .08, 3.55), (.50, .40, .56), .15)
    s.ball((0, .34, 3.98), (.50, .44, .40), .25)                        # the hump
    s.bone((.14, .14, 4.02), (.74, .12, 3.98), .28, .20, .2)
    s.bone((0, .14, 3.20), (0, .06, 2.34), .28, .20, .22)
    s.bone((0, .02, 4.02), (0, -.34, 4.20), .26, .18, .2)
    c.soft("UpperTorso", "coat", s, 700, .06)
    s = Soft(True)
    s.ball((0, .06, 2.14), (.38, .28, .28), .1)
    s.bone((.16, .06, 2.12), (.34, .05, 1.94), .22, .19, .1)
    c.soft("LowerTorso", "coat", s, 220, .06)

    coat(c, "UpperTorso", (0, .14), .56, .44, 4.18, range(48, 336, 32), 1.05, .34, 1, .5)
    coat(c, "UpperTorso", (0, .24), .50, .44, 4.34, (95, 135, 180, 225, 265), .80, .36, 2, .45)
    coat(c, "UpperTorso", (0, .05), .44, .34, 3.55, range(20, 360, 40), .95, .28, 3, .2)
    coat(c, "UpperTorso", (0, -.20), .34, .26, 4.04, (-42, -14, 16, 44), .72, .25, 4)
    coat(c, "UpperTorso", (0, .06), .30, .25, 3.02, range(36, 340, 38), .82, .24, 9, .15)
    coat(c, "LowerTorso", (0, .06), .40, .33, 2.36, range(52, 320, 30), 1.10, .30, 5, .35)
    # the front apron swings on its own
    rnd = random.Random(8)
    for x, long in ((-.30, 1.05), (-.11, 1.45), (.09, 1.20), (.28, .95)):
        strip(c, "Flap", "moss" if x < 0 else "bark", (x, -.36, 2.28), (x * .3, -1, 0), long, .26, rnd, .06)
    ring = [(.40 * math.cos(math.tau * i / 10), .06 + .32 * math.sin(math.tau * i / 10), 2.30 - .03 * math.cos(math.tau * i / 5)) for i in range(10)]
    c.mesh("LowerTorso", "cord", tube(ring, .06, 5, closed=True), 60)


def head(c):
    # the face under the mask is only a dark shape
    s = Soft(True)
    s.ball((0, -.48, 4.60), (.27, .28, .34), .1)
    s.bone((0, -.36, 4.38), (0, -.34, 4.16), .17, .19, .12)
    c.soft("Head", "face", s, 240, .04)
    # the mask: a long deer skull, flatter than a live head, standing a little off the face
    s = Soft(True)
    s.ball((0, -.74, 4.76), (.33, .17, .30), .08)
    s.bone((0, -.80, 4.70), (0, -1.20, 4.02), .21, .085, .11)
    s.bone((.10, -.80, 4.92), (.34, -.66, 4.90), .085, .075, .06)
    s.bone((.16, -.82, 4.52), (.27, -.68, 4.56), .08, .065, .06)
    s.ball((.165, -.90, 4.72), (.10, .16, .085), .03, rot(0, -22, 0), cut=True)
    s.ball((.042, -1.24, 4.07), (.035, .10, .075), .02, cut=True)
    c.soft("Head", "mask", s, 800, .024)
    for sx in (1, -1):
        c.mesh("Head", "eye", turned(lathe([(0, -.040), (.038, -.012), (.032, .022), (0, .040)], 10), at(sx * .160, -.815, 4.715)), 80)
    # teeth of the upper jaw
    for sx in (1, -1):
        for i in range(3):
            y, z = -1.13 + .09 * i, 4.04 + .14 * i
            c.mesh("Head", "mask", tube([(sx * (.075 + .018 * i), y, z + .03), (sx * (.08 + .018 * i), y - .02, z - .09)], [.030, 0], 4), 40)
    s = Soft(True)
    s.bone((0, -.55, 4.34), (0, -.80, 4.10), .11, .05, .08)
    c.soft("Jaw", "face", s, 90, .03)
    # the cord that ties it on: over the brow, under the cheek, knotted at the side with two loose ends
    for z, y0, r, dip in ((4.93, -.90, .34, -.09), (4.50, -.93, .29, .03)):
        ring = [(r * math.sin(a), -.56 - (abs(y0) - .56) * math.cos(a), z + dip * max(0, math.cos(a)) ** 4 + .04 * math.sin(a * 3)) for a in [math.tau * i / 16 for i in range(16)]]
        c.mesh("Head", "cord", tube(ring, .017, 5, closed=True), 60)
    c.mesh("Head", "cord", tube([(-.33, -.66, 4.90), (-.31, -.70, 4.70), (-.29, -.66, 4.50)], [.022, .022, .022], 5), 60)
    for dx, long in ((-.02, .55), (.04, .38)):
        c.mesh("Head", "cord", tube([(-.33, -.66, 4.88), (-.42 + dx, -.72, 4.66), (-.40 + dx, -.72, 4.88 - long)], [.024, .020, .012], 5), 60)
    # moss like hair behind the mask
    rnd = random.Random(12)
    for x, y, z, long in ((.30, -.46, 4.88, .95), (-.30, -.46, 4.88, 1.10), (.20, -.26, 4.94, 1.15), (-.18, -.26, 4.94, .95), (0, -.22, 4.96, 1.25), (.34, -.56, 4.60, .65)):
        strip(c, "Head", "moss" if x >= 0 else "bark", (x, y, z), (x, .6, .3), long, .22, rnd)


def branch(c, part, mat, line, r, end=0.0, segs=7):
    n = len(line)
    c.mesh(part, mat, tube(line, [r + (end - r) * i / (n - 1) for i in range(n)], segs), 55)


def antlers(c):
    # his left one long and nearly whole, the right one snapped off short with a jagged end
    main = [(.20, -.56, 4.98), (.46, -.44, 5.34), (.80, -.52, 5.56), (1.00, -.72, 5.90), (.94, -.90, 6.22)]
    branch(c, "Head", "antler", main, .11)
    branch(c, "Head", "antler", [main[1], (.44, -.72, 5.56), (.40, -.90, 5.82)], .07)
    branch(c, "Head", "antler", [main[2], (1.16, -.42, 5.74), (1.34, -.46, 6.04)], .07)
    branch(c, "Head", "antler", [main[3], (.80, -.74, 6.16), (.66, -.72, 6.36)], .055)
    stump = [(-.20, -.56, 4.98), (-.44, -.46, 5.24), (-.72, -.50, 5.36)]
    branch(c, "Head", "antler", stump, .12, .085)
    for tip, r in (((-.94, -.52, 5.46), .06), ((-.82, -.46, 5.56), .045), ((-.86, -.58, 5.34), .035)):
        branch(c, "Head", "antler", [stump[-1], tip], r, 0, 5)
    branch(c, "Head", "antler", [stump[1], (-.42, -.70, 5.44), (-.48, -.84, 5.62)], .06)

    def ribbon(part, mat, p, long, wide, lean, seed):
        rnd = random.Random(seed)
        p = Vector(p)
        rows = []
        for v in (0, .34, .68, 1):
            mid = p + Vector((lean * v + rnd.uniform(-.04, .04), rnd.uniform(-.05, .05), -long * v))
            w = wide * (1 - .2 * v)
            rows.append([tuple(mid + Vector((w * u, 0, -(.09 * abs(u) * 2 if v == 1 else 0)))) for u in (.5, 0, -.5)])
        c.mesh(part, mat, sheet(rows, .02), 50)
        c.mesh(part, "cord", tube([tuple(p + Vector((-wide * .55, 0, .02))), tuple(p + Vector((wide * .55, 0, .02)))], [.028, .028], 5), 60)

    ribbon("Head", "red", (.52, -.45, 5.36), .62, .16, .06, 1)
    ribbon("Head", "linen", (1.16, -.43, 5.72), .74, .13, .12, 2)
    ribbon("Head", "ochre", (-.58, -.49, 5.28), .52, .15, -.08, 3)
    # the longest of them swing from the long antler
    ribbon("Charm", "red", CHARM, .95, .14, .04, 4)
    ribbon("Charm", "linen", (CHARM[0] - .05, CHARM[1] - .05, CHARM[2] - .04), .66, .11, -.14, 5)
    ribbon("Charm", "ochre", (CHARM[0] + .06, CHARM[1] + .03, CHARM[2] - .04), .50, .11, .16, 6)


def limb(s, a, b, r1, r2, knot=.0):
    s.bone(a, b, r1, r2, .08)
    if knot:
        s.ball(b, knot, .06)


def arms(c):
    sx = 1
    s = Soft()
    s.ball(SHOULDER, .22, .05)
    limb(s, SHOULDER, ELBOW, .19, .105, .13)
    c.soft("LeftUpperArm", "coat", s, 220, .04)
    s = Soft()
    s.ball(ELBOW, .125, .05)
    limb(s, ELBOW, WRIST, .10, .085, .10)
    c.soft("LeftLowerArm", "coat", s, 200, .035)
    rnd = random.Random(21)
    for i, t in enumerate((.06, .24, .44, .62, .80)):
        p = along(SHOULDER, ELBOW, t)
        strip(c, "LeftUpperArm", "moss" if i % 2 else "bark", p + Vector((.10, .03, .06)), (1, .2 + .5 * (i % 2), 0), .72 - .04 * i, .25, rnd)
    for i, t in enumerate((.05, .20, .36, .52, .68)):
        p = along(ELBOW, WRIST, t)
        strip(c, "LeftLowerArm", "bark" if i % 2 else "moss", p + Vector((.06, .06, .08)), (.7, 1 if i % 2 else .2, 0), .66 - .06 * i, .19, rnd, .05)
    # the hand: a narrow palm, four very long fingers and a thumb, each ending in a pale claw
    w = Vector(WRIST)
    s = Soft()
    s.ball(tuple(w), .095, .05)
    s.bone(tuple(w), tuple(w + Vector((.01, -.04, -.26))), .095, .12, .08)
    c.soft("LeftHand", "face", s, 140, .03)
    base = w + Vector((0, -.05, -.24))
    for i, (dx, long) in enumerate(((-.13, .50), (-.045, .66), (.045, .70), (.13, .56))):
        a = base + Vector((dx * .7, 0, 0))
        k = a + Vector((dx * .7, -.10, -long * .50))
        tip = k + Vector((dx * .3, .02, -long * .42))
        c.mesh("LeftHand", "face", tube([tuple(a), tuple(k), tuple(tip)], [.050, .040, .030], 6), 60)
        c.mesh("LeftHand", "claw", tube([tuple(tip), tuple(tip + Vector((dx * .1, -.05, -.14))), tuple(tip + Vector((dx * .1, -.15, -.22)))], [.034, .024, 0], 5), 40)
    a = base + Vector((-.10 * sx, 0, .10))
    k = a + Vector((-.14, -.14, -.14))
    tip = k + Vector((-.02, -.02, -.20))
    c.mesh("LeftHand", "face", tube([tuple(a), tuple(k), tuple(tip)], [.052, .042, .030], 6), 60)
    c.mesh("LeftHand", "claw", tube([tuple(tip), tuple(tip + Vector((0, -.07, -.10))), tuple(tip + Vector((.02, -.16, -.13)))], [.034, .022, 0], 5), 40)


def legs(c):
    s = Soft()
    s.ball(HIP, .18, .05)
    limb(s, HIP, KNEE, .17, .10, .12)
    c.soft("LeftUpperLeg", "coat", s, 180, .04)
    s = Soft()
    s.ball(KNEE, .11, .05)
    limb(s, KNEE, ANKLE, .095, .07, .085)
    c.soft("LeftLowerLeg", "coat", s, 160, .035)
    a = Vector(ANKLE)
    s = Soft()
    s.ball(tuple(a), .09, .05)
    s.bone(tuple(a), (a.x, a.y - .26, .12), .09, .10, .1)
    s.ball((a.x, a.y - .24, .09), (.14, .20, .09), .08)
    c.soft("LeftFoot", "face", s, 170, .03)
    for dx, reach in ((-.10, .24), (0, .32), (.10, .22)):
        c.mesh("LeftFoot", "bark", tube([(a.x + dx * .6, a.y - .36, .10), (a.x + dx, a.y - .36 - reach * .6, .09), (a.x + dx * 1.3, a.y - .36 - reach, .02)], [.062, .040, 0], 5), 50)
    rnd = random.Random(31)
    for i, t in enumerate((.10, .40, .68)):
        p = along(HIP, KNEE, t)
        strip(c, "LeftUpperLeg", "moss" if i % 2 else "bark", p + Vector((.10, .03, .08)), (1, .3 * i, 0), .62, .22, rnd, .06)
    strip(c, "LeftLowerLeg", "bark", along(KNEE, ANKLE, .05) + Vector((.08, .06, .06)), (.6, 1, 0), .48, .17, rnd, .04)


def creature():
    c = Creature("WendigoNew", "wendigo_new", (0, 0, 2.5), (0, -1.0, 4.7))
    c.scale = 1.2
    c.flinch = ["Waist", "Neck"]
    c.dense = {"Head": 1.7, "Jaw": 1.2}
    for name, surface, colour in (("coat", "moss", BARK_DEEP), ("moss", "moss", MOSS), ("bark", "wood", BARK), ("face", "skin", FACE),
                                  ("mask", "bone", BONE), ("claw", "bone", BONE), ("antler", "antler", ANTLER), ("cord", "cloth", CORD),
                                  ("red", "cloth", RED), ("ochre", "cloth", OCHRE), ("linen", "cloth", LINEN), ("eye", "eye", BLUE)):
        c.material(name, surface, colour)
    torso(c)
    head(c)
    antlers(c)
    arms(c)
    legs(c)
    for part in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot"):
        c.mirrors["Right" + part] = "Left" + part

    c.joint("Root", "HumanoidRootPart", "LowerTorso", (0, 0, 2.0))
    c.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    c.joint("Neck", "UpperTorso", "Head", NECK)
    c.joint("Jaw", "Head", "Jaw", JAW)
    c.joint("Charm", "Head", "Charm", CHARM)
    c.joint("Flap", "LowerTorso", "Flap", (0, -.36, 2.28))
    # its right is -x here
    for side, sx in (("Right", -1), ("Left", 1)):
        for name, parent, child, p in (("Shoulder", "UpperTorso", "UpperArm", SHOULDER), ("Elbow", "UpperArm", "LowerArm", ELBOW), ("Wrist", "LowerArm", "Hand", WRIST),
                                       ("Hip", "LowerTorso", "UpperLeg", HIP), ("Knee", "UpperLeg", "LowerLeg", KNEE), ("Ankle", "LowerLeg", "Foot", ANKLE)):
            c.joint(side + name, parent if parent.endswith("Torso") else side + parent, side + child, (p[0] * sx, p[1], p[2]))
    c.blend = [("LowerTorso", "UpperTorso", .2)]
    c.paint = paint
    return c


def paint(c):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1 = c.noise(P, 1.8, 11, 3)
    n2 = c.noise(P, 6.0, 13, 3)
    fine = c.noise(P, 15.0, 17, 2)
    grain = c.noise(P * np.array((11.0, 11.0, 1.3)), 1.0, 5, 2)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    coat_ = c.mat("coat")
    lay(MOSS_DEEP, ramp(n1, .45, .66) * .8, coat_)
    lay(BARK, ramp(n2, .60, .80) * .5, coat_)
    moss = c.mat("moss")
    lay(MOSS_DEEP, ramp(n1, .42, .66) * .85, moss)
    lay(MOSS_TIP, c.tip * 1.3, moss)
    lay(MOSS_TIP, ramp(fine, .66, .82) * .4, moss)
    lay(BARK_DEEP, ramp(grain, .52, .68) * .5, moss)
    bark = c.mat("bark")
    lay(BARK_DEEP, ramp(grain, .50, .66) * .8, bark)
    lay(BARK_PALE, c.tip * 1.1 + ramp(n2, .68, .84) * .3, bark)
    lay(MOSS, ramp(n1, .60, .76) * .5, bark)

    face = c.mat("face")
    lay(rgb(44, 38, 40), ramp(n2, .55, .80) * .4, face)
    lay(rgb(44, 36, 30), ramp(-(z + (n1 - .5) * .4), -1.0, -.5), face)

    mask = c.mat("mask", "claw")
    lay(BONE_DEEP, ramp(n1, .48, .68) * .7, mask)
    lay(rgb(110, 118, 84), ramp(n2, .66, .82) * ramp(z, 4.6, 5.0) * .6, mask)              # lichen on the crown
    lay(rgb(240, 232, 210), ramp(fine, .72, .86) * .35, mask)
    skull = c.mat("mask") & c.on("Head")
    lay(rgb(96, 78, 60), ramp(-np.abs(x + np.sin(z * 21) * .012), -.014, -.004) * (z > 4.6) * .8, skull)   # the seam
    crack = np.abs(x - .09 - (4.95 - z) * .35 - (n2 - .5) * .09)
    lay(rgb(60, 46, 36), ramp(-crack, -.020, -.006) * ((z > 4.45) & (z < 4.98)) * .9, skull)
    eye = np.sqrt(((np.abs(x) - .165) / .15) ** 2 + ((z - 4.72) / .13) ** 2)
    lay(rgb(72, 58, 46), ramp(-eye, -1.25, -.75) * .85, skull)
    lay(BONE_DEEP, ramp(-(z + (n1 - .5) * .2), -4.22, -4.02) * .6, skull)

    antler = c.mat("antler")
    lay(ANTLER_DEEP, ramp(grain, .46, .66) * .8, antler)
    lay(rgb(206, 190, 160), c.tip * 1.2, antler)
    lay(rgb(92, 104, 72), ramp(n2, .66, .82) * .5, antler)
    cloth = c.mat("red", "ochre", "linen")
    lay(rgb(62, 46, 38), ramp(n1, .50, .72) * .55, cloth)
    lay(rgb(196, 186, 160), ramp(fine, .76, .86) * .35, cloth)
    eyes = c.mat("eye")
    c.colour[eyes] = np.asarray(rgb(172, 230, 255))
    c.wet[eyes] = .6


CLOSE = (("mask", (0, -.9, 4.6), 25, 4, 1.7), ("mask from the side", (0, -.8, 4.6), 78, 2, 2.0), ("antlers and ribbons", (.1, -.6, 5.5), 8, 2, 3.0),
         ("coat", (0, 0, 3.1), 40, 10, 4.0), ("hand", (1.02, 0, .9), 50, 8, 1.8), ("back", (0, .3, 3.0), 160, 14, 4.8))

POSES = {"standing": {}}
