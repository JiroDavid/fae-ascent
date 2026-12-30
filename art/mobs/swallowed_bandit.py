"""Swallowed Bandit (docs/combat/CREATURES.md, M6): a road cutter the red kept. His right half is still the blocky man,
his left is grown over, with one root arm that drags its fist. The hood is torn open and there is no face.

    python3 art/mobs/pbr.py swallowed_bandit            model, maps, FBX, rig
    python3 art/mobs/mob_sheet.py swallowed_bandit      review sheet

Blender space: x his left, -y the front, z up, the floor at 0."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

import parts_kit as K  # noqa: E402
from mob_kit import V, ball, braid, husk, rod, spike, worn  # noqa: E402
from pbr import Creature, rgb  # noqa: E402
from shapes import Soft, box, sheet  # noqa: E402

COAT, WINE_CLOTH, TROUSER, LEATHER = rgb(122, 90, 60), rgb(112, 40, 48), rgb(70, 58, 48), rgb(84, 58, 40)
ROOT_WINE, BARK, HUSK, THORN = rgb(60, 36, 32), rgb(64, 50, 38), rgb(112, 94, 72), rgb(178, 160, 128)
SKIN, IRON, HOLLOW, EMBER = rgb(150, 112, 88), rgb(120, 114, 106), rgb(22, 12, 12), rgb(178, 52, 48)

ROOT_AT, NECK = V(0, 0, 3.0), V(0, 0, 4.0)
R_SH, R_HIP, L_HIP = V(-1.5, 0, 3.5), V(-.5, 0, 2.0), V(.5, 0, 2.0)
L_SH, L_EL, L_WR = V(1.45, 0, 3.6), V(2.35, .05, 2.45), V(2.6, -.1, 1.35)
FIST = V(2.65, -.2, .72)
GRIP = V(-1.5, -.1, 2.22)
CLEAVER_TIP = V(-1.5, -2.9, 2.05)


def block(c, part, mat, centre, size, bevel=.09, taper=1.0, turn=None):
    v, f = box(size, bevel, taper)
    m = turn or Matrix.Identity(3)
    c.mesh(part, mat, ([tuple(m @ V(*p) + V(*centre)) for p in v], f), 30)


def head(c):
    block(c, "Head", "hollow", (0, 0, 4.6), (1.12, 1.12, 1.18), .12)
    # the man's half of the head still has its hood: crown, side and back
    block(c, "Head", "wine", (-.34, .08, 5.23), (.66, 1.34, .16), .05)
    block(c, "Head", "wine", (-.64, .1, 4.66), (.14, 1.30, 1.24), .04)
    block(c, "Head", "wine", (-.14, .64, 4.70), (1.10, .14, 1.18), .04)
    block(c, "Head", "wine", (-.56, -.62, 4.86), (.20, .14, .86), .04)
    block(c, "Head", "wine", (-.33, -.66, 5.20), (.60, .26, .18), .05)
    for k, (x, z, lx, lz) in enumerate(((.05, 5.28, .40, .42), (.46, 5.0, .58, .2), (.50, 4.5, .42, -.3))):
        spike(c, "Head", "wine", [(x, .25 - .3 * k, z), (x + lx * .5, .2 - .3 * k, z + lz * .7), (x + lx, .1 - .2 * k, z + lz * .5)], .17, 4, 4, .3)
    # no face: roots laced over where it was
    for k, pts in enumerate((((.62, -.35, 4.25), (.1, -.68, 4.45), (-.45, -.55, 4.86)), ((.55, -.45, 5.0), (.0, -.70, 4.66), (-.40, -.56, 4.18)),
                             ((.15, -.58, 4.02), (.25, -.68, 4.75), (-.05, -.45, 5.3)))):
        braid(c, "Head", "root", pts, .15, .07, 30 + k, 2, 1.4, 9, 4)
    # what tore the hood: three roots standing out of it, uneven
    braid(c, "Head", "root", [(.25, .1, 4.9), (.55, .2, 5.55), (.50, .45, 6.15), (.80, .55, 6.45)], .27, .03, 3)
    braid(c, "Head", "root", [(.45, -.05, 4.75), (1.05, -.1, 5.15), (1.25, .15, 5.75)], .2, .02, 4, 2)
    spike(c, "Head", "thorn", [(.55, .2, 5.55), (.95, -.05, 5.75)], .09)
    spike(c, "Head", "thorn", [(-.05, .35, 5.15), (-.2, .75, 5.65)], .09)


def torso(c):
    block(c, "UpperTorso", "coat", (-.50, 0, 3.0), (1.04, 1.0, 2.0), .08)
    block(c, "UpperTorso", "bark", (.47, .02, 3.02), (.98, .94, 1.96), .16)
    block(c, "UpperTorso", "leather", (-.47, 0, 2.16), (1.12, 1.10, .26), .04)
    block(c, "UpperTorso", "leather", (-.78, -.56, 1.95), (.34, .16, .40), .04)
    block(c, "UpperTorso", "iron", (-.20, -.57, 2.16), (.22, .08, .2), .02)
    rod(c, "UpperTorso", "leather", [(-.98, -.54, 3.85), (-.45, -.57, 3.15), (.12, -.55, 2.35)], .1, .1, 4, 5, .45)
    # the short mantle, on the man's shoulder only, its torn end hanging
    block(c, "UpperTorso", "wine", (-.55, .02, 4.01), (1.18, 1.18, .18), .05)
    for k, x in enumerate((-.95, -.62, -.3)):
        spike(c, "UpperTorso", "wine", [(x, -.58, 4.0), (x - .03, -.66, 3.65), (x, -.60, 3.25 - .22 * (k % 2))], .2, 4, 4, .28)
        spike(c, "UpperTorso", "wine", [(x, .60, 4.0), (x - .03, .68, 3.45), (x, .62, 2.75 + .3 * k)], .22, 4, 4, .28)
    # the growth: a hump behind the root shoulder, braids climbing over from the hip and into the man's half
    hump = Soft()
    hump.ball((.78, .25, 3.72), (.62, .58, .55), .2)
    hump.ball((1.18, .1, 3.66), (.5, .46, .5), .25)
    hump.ball((.45, .45, 3.35), (.45, .35, .55), .25)
    hump.limb((.2, .3, 3.95), (1.2, .25, 4.05), .09, .09, .2, cut=True)
    c.soft("UpperTorso", "bark", hump, 620, .07)
    braid(c, "UpperTorso", "root", [(.35, -.45, 2.0), (.85, -.55, 2.75), (.55, -.56, 3.55), (1.0, -.25, 4.1), (1.45, .05, 3.75)], .25, .15, 11, 3, 1.6, 16)
    braid(c, "UpperTorso", "root", [(.95, -.35, 2.3), (.3, -.55, 2.95), (-.08, -.55, 3.7), (-.35, -.3, 4.08)], .2, .04, 12, 2)
    braid(c, "UpperTorso", "root", [(.8, .45, 1.95), (.3, .60, 2.7), (.75, .62, 3.5), (1.2, .4, 3.95)], .24, .12, 13)
    braid(c, "UpperTorso", "root", [(.55, .55, 3.0), (-.05, .60, 3.55), (-.5, .55, 3.9)], .14, .03, 14, 2)
    # ember deep in the split between bark and coat, nowhere else
    block(c, "UpperTorso", "ember", (.16, -.475, 2.95), (.09, .05, .72), .0, turn=Matrix.Rotation(.3, 3, "Y"))
    for at, up, out, l, w in (((.72, -.48, 3.15), (.3, 0, 1), (.1, -1, 0), .75, .5), ((.78, -.47, 2.05), (.1, 0, 1), (.2, -1, 0), .7, .55),
                              ((1.0, .05, 2.7), (.2, .1, 1), (1, 0, 0), .8, .6), ((1.05, .45, 3.75), (.5, .4, 1), (.4, .6, .5), .85, .55),
                              ((.45, .52, 3.55), (-.2, .3, 1), (0, 1, .2), .8, .5)):
        husk(c, "UpperTorso", "husk", at, up, out, l, w)
    for pts, r in ((((1.0, .25, 4.1), (1.2, .45, 4.75), (1.5, .5, 4.95)), .14), (((.7, .5, 3.95), (.75, .9, 4.4)), .11),
                   (((1.45, .0, 3.95), (1.95, -.1, 4.35)), .12), (((.9, -.5, 3.6), (1.15, -.9, 3.85)), .08)):
        spike(c, "UpperTorso", "thorn", pts, r)
    ball(c, "UpperTorso", "bark", L_SH, .42)


def man(c):
    block(c, "RightArm", "coat", (-1.5, 0, 3.12), (.98, .98, 1.78), .08)
    block(c, "RightArm", "leather", (-1.5, 0, 2.55), (1.08, 1.08, .52), .05)
    block(c, "RightArm", "skin", (-1.5, 0, 2.13), (.86, .86, .42), .12)
    block(c, "RightArm", "leather", (-1.5, 0, 3.98), (1.06, 1.06, .14), .03)
    block(c, "RightLeg", "trouser", (-.50, 0, 1.22), (.97, .96, 1.56), .06)
    block(c, "RightLeg", "leather", (-.50, -.05, .38), (1.04, 1.10, .76), .07)
    block(c, "RightLeg", "leather", (-.50, -.05, .80), (1.10, 1.16, .16), .03)
    # the cleaver: chipped, broad at the far end
    rod(c, "Cleaver", "leather", [(-1.5, .45, 2.23), (-1.5, -.45, 2.21)], .12, .12, 6, 3)
    block(c, "Cleaver", "iron", (-1.5, .55, 2.23), (.3, .2, .3), .04)
    spine = ((-.55, 2.38), (-1.0, 2.42), (-1.7, 2.40), (-2.35, 2.45), (-2.95, 2.52))
    edge = ((-.55, 2.08), (-1.0, 1.80), (-1.7, 1.68), (-2.35, 1.52), (-2.70, 1.72))
    grid = [[V(-1.5, y0, z0), V(-1.5, (y0 + y1) / 2, (z0 + z1) / 2), V(-1.5, y1 + (.12 if i == 2 else 0), z1 + (.2 if i == 2 else 0))]
            for i, ((y0, z0), (y1, z1)) in enumerate(zip(spine, edge))]
    c.mesh("Cleaver", "iron", sheet(grid, .09), 30)


def rooted_leg(c):
    block(c, "LeftLeg", "trouser", (.50, 0, 1.22), (.93, .92, 1.56), .06)
    block(c, "LeftLeg", "bark", (.52, .02, .48), (.98, 1.02, .96), .2)
    braid(c, "LeftLeg", "root", [(.2, -.45, 1.9), (.95, -.5, 1.3), (1.05, .1, .75), (.6, -.55, .2), (.55, -1.0, .08)], .2, .07, 21, 3, 1.5, 14)
    braid(c, "LeftLeg", "root", [(.95, .35, 2.0), (.3, .52, 1.3), (.85, .55, .55), (1.45, .45, .08)], .2, .05, 22, 2)
    spike(c, "LeftLeg", "root", [(.8, -.3, .35), (1.3, -.55, .1), (1.6, -.6, .02)], .16)
    husk(c, "LeftLeg", "husk", (.75, -.46, .65), (.2, 0, 1), (.3, -1, 0), .7, .45, .25)


def root_arm(c):
    for k, off in enumerate(((0, 0, 0), (.12, .28, .1), (-.02, -.26, .12))):
        o = V(*off)
        braid(c, "LeftArm", "root", [L_SH + o * .4, L_SH.lerp(L_EL, .5) + o * 1.5, L_EL + o * .5], .40, .30, 41 + k, 2, 1.0 + .3 * k, 10, 5)
    rod(c, "LeftArm", "bark", [L_SH, L_SH.lerp(L_EL, .5) + V(.08, 0, .05), L_EL], .36, .30, 6, 5)
    ball(c, "LeftArm", "bark", L_EL, .40)
    for k, off in enumerate(((0, 0, 0), (.2, .25, 0), (-.05, -.30, 0), (.25, -.1, 0))):
        o = V(*off)
        braid(c, "LeftForearm", "root", [L_EL + o * .3, L_EL.lerp(L_WR, .5) + o * 1.7, L_WR + o], .34, .38, 51 + k, 2, .8 + .25 * k, 10, 5)
    rod(c, "LeftForearm", "bark", [L_EL, L_EL.lerp(L_WR, .5), L_WR], .32, .52, 7, 5)
    ball(c, "LeftForearm", "bark", L_WR, .52)
    for at, up, out, l in (((2.55, -.1, 1.75), (-.3, 0, 1), (1, 0, .2), .9), ((2.3, .35, 1.7), (-.2, .2, 1), (.3, 1, 0), .8),
                           ((2.35, -.48, 1.8), (-.3, 0, 1), (.2, -1, 0), .7)):
        husk(c, "LeftForearm", "husk", at, up, out, l, .55, .32)
    husk(c, "LeftArm", "husk", (2.05, -.05, 3.05), (-.7, 0, 1), (.8, 0, .6), .8, .55)
    spike(c, "LeftArm", "thorn", [(2.1, .2, 3.0), (2.65, .4, 3.35)], .13)
    spike(c, "LeftForearm", "thorn", [(2.7, .15, 2.0), (3.25, .35, 2.25)], .12)
    fist = Soft()
    fist.ball(tuple(FIST), (.66, .66, .60), .2)
    fist.ball((2.62, -.55, .62), (.60, .42, .46), .2)
    fist.ball((2.75, .1, .95), (.46, .45, .45), .2)
    for x in (2.33, 2.65, 2.97):
        fist.limb((x, -.95, .80), (x, -.98, .28), .055, .055, .15, cut=True)
    c.soft("LeftHand", "bark", fist, 760, .06)
    # the bark of the fist is lifted all round, so no side of it is a smooth dome
    for k, (dx, dy, dz) in enumerate(((1, .1, .35), (1, .55, -.25), (.55, 1, .3), (-.15, 1, -.3), (.3, .25, 1), (.75, -.35, .8), (.9, .5, .6), (.1, .7, .8), (1, -.3, -.3))):
        out = V(dx, dy, dz).normalized()
        husk(c, "LeftHand", "husk" if k % 3 == 0 else "bark", FIST + out * .6, (dy * .3, -.4, -1 if k % 2 else .6), tuple(out), .62, .24, .34, .09)
    for k, x in enumerate((2.18, 2.50, 2.82, 3.14)):
        braid(c, "LeftHand", "root", [(x - (x - 2.65) * .4, -.15, 1.18), (x, -.85, 1.05), (x, -1.10, .55), (x, -.85, .16)], .2, .09, 61 + k, 2, .9, 10, 4)
        spike(c, "LeftHand", "thorn", [(x, -.95, .98), (x + (x - 2.65) * .5, -1.35, 1.1)], .09)
    braid(c, "LeftHand", "root", [(2.3, .2, 1.2), (2.0, -.35, .8), (2.15, -.75, .3)], .2, .09, 66, 2, .9, 9, 4)
    spike(c, "LeftHand", "thorn", [(3.15, .05, .95), (3.7, .2, 1.15)], .14)


def creature():
    c = Creature("SwallowedBandit", "swallowed_bandit", tuple(ROOT_AT), (0, -.4, 4.4))
    c.flinch = ["Root", "Neck"]
    for name, surface, colour in (("coat", "cloth", COAT), ("wine", "cloth", WINE_CLOTH), ("trouser", "cloth", TROUSER),
                                  ("leather", "leather", LEATHER), ("skin", "skin", SKIN), ("iron", "iron", IRON), ("bark", "wood", BARK),
                                  ("root", "wood", ROOT_WINE), ("husk", "wood", HUSK), ("thorn", "horn", THORN), ("hollow", "cloth", HOLLOW),
                                  ("ember", "flesh", EMBER)):
        c.material(name, surface, colour)
    head(c)
    torso(c)
    man(c)
    rooted_leg(c)
    root_arm(c)
    c.joint("Root", "HumanoidRootPart", "UpperTorso", ROOT_AT)
    c.joint("Neck", "UpperTorso", "Head", NECK)
    c.joint("RightShoulder", "UpperTorso", "RightArm", R_SH)
    c.joint("Grip", "RightArm", "Cleaver", GRIP)
    c.joint("RightHip", "UpperTorso", "RightLeg", R_HIP)
    c.joint("LeftHip", "UpperTorso", "LeftLeg", L_HIP)
    c.joint("LeftShoulder", "UpperTorso", "LeftArm", L_SH)
    c.joint("LeftElbow", "LeftArm", "LeftForearm", L_EL)
    c.joint("LeftWrist", "LeftForearm", "LeftHand", L_WR)
    c.paint = paint
    return c


def paint(c):
    x, y, z, N = c.x, c.y, c.z, c.N
    n1 = c.noise(c.P, 1.6, 31, 3)
    n2 = c.noise(c.P, 4.5, 5, 3)
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(colour, amount, only):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    names = ("Head", "UpperTorso", "RightArm", "LeftArm", "LeftForearm", "LeftHand", "RightLeg", "LeftLeg", "Cleaver")
    edge = worn(c, names, .08)
    arm = c.on("LeftArm", "LeftForearm", "LeftHand")
    # the man: warm and clearly lighter than what is taking him
    lay(rgb(142, 94, 56), 1.0, c.mat("coat"))
    lay(rgb(166, 108, 58), 1.0, c.mat("leather"))
    lay(rgb(170, 46, 44), 1.0, c.mat("wine"))
    lay(rgb(124, 92, 66), 1.0, c.mat("trouser"))
    cloth = c.mat("coat", "wine", "trouser", "leather")
    lay(rgb(74, 50, 36), ramp(n1, .45, .7) * .5, cloth)
    lay(rgb(84, 34, 36), ramp(x + .1 + (n2 - .5) * .7, -.45, .05) * .7, c.mat("coat", "trouser"))       # the stain creeping over him
    lay(rgb(58, 34, 30), ramp(-z, -.9, -.1) * .4, cloth)
    wood = c.mat("root", "bark", "husk")
    # the arm is dry grey-tan wood, the trunk it grows from stays dark and red, so the two part at a distance
    lay(rgb(124, 98, 74), .8, arm & c.mat("bark"))
    lay(rgb(48, 30, 28), .6, ~arm & c.mat("bark"))
    lay(rgb(44, 26, 24), ramp(n1, .44, .68) * .5, wood)
    lay(rgb(170, 146, 112), ramp(n2, .52, .76) * .6 * ramp(N[:, 2], -.3, .7), c.mat("husk", "root"))
    lay(rgb(150, 124, 94), ramp(N[:, 2], .0, .85) * .55, arm & wood)
    lay(rgb(70, 24, 28), ramp(1 - c.ao, .45, .75) * .6, c.mat("bark"))
    lay(rgb(84, 86, 56), ramp(c.noise(c.P, 2.4, 41, 2), .62, .8) * .4 * ramp(N[:, 2], .1, .8), wood)
    # dry wood shows on the ridges, the splits between them go dark
    lay(rgb(202, 174, 132), edge * (.3 + .45 * ramp(n2, .35, .65)), wood & arm)
    lay(rgb(164, 128, 92), edge * (.3 + .4 * ramp(n2, .35, .65)), wood & ~arm)
    c.colour[wood] *= (.30 + .70 * ramp(c.ao, .35, .92))[wood, None]
    lay(rgb(226, 208, 170), np.ones(len(x)) * .7, c.mat("thorn"))
    lay(rgb(108, 72, 50), 1 - ramp(np.hypot(x - 1.0, y) + (n2 - .5) * .3, .0, 1.6), c.mat("thorn"))
    lay(rgb(226, 160, 92), edge * .6, c.mat("leather"))
    lay(rgb(214, 92, 76), edge * .55, c.mat("wine"))
    lay(rgb(196, 150, 104), edge * .5, c.mat("coat", "trouser"))
    lay(rgb(140, 138, 134), np.ones(len(x)) * .55, c.mat("iron"))
    lay(rgb(128, 88, 62), ramp(n2, .55, .72) * .5, c.mat("iron"))
    lay(rgb(214, 208, 198), edge * .8, c.mat("iron"))
    lay(rgb(150, 92, 74), ramp(n1, .5, .72) * .5, c.mat("skin"))
    c.colour[cloth] *= (.62 + .38 * ramp(c.ao, .35, .92))[cloth, None]
    c.metal[:] = np.minimum(c.metal, .12)
    c.wet[:] = np.maximum(c.wet, (wood * ramp(1 - c.ao, .35, .7) * .4))
    ember = c.mat("ember")
    c.glow[:] = np.asarray(EMBER)[None] * (ember * ramp(n2, .3, .6))[:, None]
