"""The Assayer (docs/combat/CREATURES.md, boss 16): the judge the Forgekin carved to weigh their gold honestly, and then
tried to silence. It sits before a broken arch in the weighing hall and holds its balance up by the ring; a heap of ingots
hangs in one pan and one plain stone in the other, and the stone has never risen. Its eyes are shut under gold leaf. The
break from its raised shoulder to its lap was mended with gold. Coins and candle stubs lie at its feet.

    python3 art/mobs/assayer_build.py               model, two sets of maps, FBX, rig
    python3 art/mobs/assayer_stage.py [--round N]   sheets, close views, posed attacks

Blender space: x the creature's left, -y its front, z up, the floor at 0. It holds the balance in its RIGHT hand, -x."""
import math
import random

import numpy as np
from mathutils import Matrix, Vector

import parts_kit as K
from assayer_lib import (HIDE, TAU, Face, patchy, standing, along, arrises, block, candle, chain, coin, cowl, crack_line, drape, hand, hanging, ramp,
                         segments, sleeve, surfaces, torus, weather)
from pbr import Creature, rgb
from shapes import at, curve, join, lathe, rot, sheet, turned

STONE, THRONE, FACE = rgb(166, 156, 136), rgb(62, 64, 70), rgb(176, 166, 147)
IRON, BRASS, BRONZE, GOLD = rgb(54, 50, 48), rgb(132, 98, 50), rgb(92, 70, 44), rgb(188, 142, 64)
WAX = rgb(178, 164, 136)
STONES = ("stone", "throne", "face")
FRONT = ("Hips", "Torso", "Head", "Lap", "FallC", "FallR", "FallL", "Train", "Skirt", "Rubble1", "Rubble2", "Rubble3") + tuple(
    s + p for s in ("Right", "Left") for p in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot"))

# ---------------------------------------------------------------- where things are

SHOULDER_R, ELBOW_R, WRIST_R = (-3.3, .7, 14.6), (-7.4, -1.4, 18.7), (-4.6, -4.2, 22.9)
SHOULDER_L, ELBOW_L, WRIST_L = (3.3, .7, 14.6), (5.1, .1, 10.2), (2.9, -4.1, 9.55)
HIP, KNEE, ANKLE = (1.7, .8, 7.5), (2.1, -4.3, 7.5), (2.2, -4.6, 1.9)
NECK, WAIST = (0, .35, 16.1), (0, .8, 8.5)
HEAD = (0, -.55, 17.55)
BELT, KNEELINE = (0, -1.0, 8.7), -4.9
SPRING = 18.0                                               # where the pointed arch begins
SHAFT = 6.6
HIPS_UP, HIPS_OUT, LEG_EXT = 11.2, 5.6, 3.05              # standing: the hips rise and come forward, the bones lengthen
TILT = math.radians(7)                                       # the gold has been heavier for three hundred years
BEAM_MID = Vector((-2.6, -4.3, 20.45))
BEAM_DIR = Vector((math.cos(TILT), 0, math.sin(TILT)))
ARM = 11.0                                                   # half the beam
END_R, END_L = BEAM_MID - BEAM_DIR * ARM, BEAM_MID + BEAM_DIR * ARM
RING = BEAM_MID + Vector((0, 0, 1.75))
BAR = RING + Vector((0, 0, .72))                             # the top of the ring, what the fist is closed on
GRIP = tuple(BAR)
DROP = 8.2                                                   # from the end of the beam to the lip of a pan
PAN_R = 2.45
CRACK = (crack_line([(-3.5, 14.9), (-2.4, 13.7), (-1.9, 12.3), (-.55, 11.3), (-.05, 9.8), (-.7, 8.6), (-.35, 7.0)], 3, .12, .6),
         crack_line([(-1.9, 12.3), (-2.6, 11.0), (-2.3, 9.8)], 4, .09, .6),
         crack_line([(-.55, 11.3), (.7, 10.85), (1.6, 11.4)], 5, .09, .6))
# across the face: from the brow, through one lid, down to the jaw
FACE_CRACK = crack_line([(.10, 1.0), (.26, .62), (.34, .30), (.30, .02), (.46, -.26), (.34, -.55), (.44, -.90)], 12, .012, .25)
FACE_ = Face(HEAD, (1.04, 1.0, 1.42), FACE_CRACK)


# ---------------------------------------------------------------- the seat and the arch

def courses(c, x0, x1, y, depth, z0, z1, high, seed, mat="throne", keep=None):
    """Dressed blocks laid in courses with a joint between; keep(x, z) says which still stand."""
    rnd = random.Random(seed)
    z, row = z0, 0
    while z < z1 - .2:
        h = min(high, z1 - z)
        x = x0
        while x < x1 - .1:
            w = rnd.uniform(3.2, 4.8)
            if row % 2 and x == x0:
                w *= .55
            if x1 - x - w < 1.2:
                w = x1 - x
            mx, mz = x + w / 2, z + h / 2
            if not keep or keep(mx, mz):
                out = rnd.uniform(-.07, .07)
                c.mesh("Plinth", mat, block((mx, y + out, mz), (w / 2 - .035, depth, h / 2 - .035), seed * 31 + len(c.parts.get("Plinth", [])), .12, .03), 34, flow=along([(0, 0, 0), (1, 0, -.5)]))
            x += w
        z += h
        row += 1


def plinth(c):
    put = lambda mat, shape, hard=34, **k: c.mesh("Plinth", mat, shape, hard, **k)
    put("throne", block((0, -2.0, .30), (7.7, 6.3, .30), 1, .18))                        # the step its feet and the offerings lie on
    put("throne", block((0, -1.7, .76), (5.5, 5.3, .16), 2, .12))
    courses(c, -4.4, 4.4, 1.85, 2.2, .92, 6.55, 1.88, 3)                                  # the seat
    put("throne", block((0, 1.85, 6.72), (4.75, 2.45, .24), 10, .14))
    courses(c, -4.6, 4.6, 4.55, .62, 6.95, 10.7, 1.86, 7)                                 # a low back: light above it
    put("throne", block((0, 4.45, 10.95), (4.8, .80, .24), 11, .12))
    for sx, top in ((-1, 12.6), (1, 11.9)):
        put("throne", block((sx * 4.1, 4.6, top), (.60, .55, top - 11.1), 30 + sx, .12, .06))
    # two clustered shafts and the pointed arch they carried
    for sx in (1, -1):
        x = sx * SHAFT
        put("throne", block((x, 4.2, 3.9), (1.05, 1.25, 3.0), 20 + sx, .2))
        put("throne", block((x, 4.2, 7.15), (1.25, 1.45, .28), 22, .14))
        put("throne", K.loft([(x, 6.0, .9), (x, 6.0, 8.0), (x, 5.2, 12.0)], [K.rect(1.3, 1.8, .2), K.rect(1.2, 1.5, .2), K.rect(.9, .5, .1)], up=(0, 1, 0)))
        for dx, dy, r in ((0, 0, .66), (-.56 * sx, -.58, .32), (.56 * sx, -.58, .32)):
            put("throne", turned(lathe([(0, 7.4), (r * 1.25, 7.4), (r, 7.9), (r * .96, SPRING - .9), (r * 1.3, SPRING - .6), (0, SPRING - .6)], 8, math.pi / 8), at(x + dx, 4.2 + dy, 0)), 34, flow=patchy)
        put("throne", block((x, 4.0, SPRING - .25), (1.15, 1.25, .36), 24, .22))
    # the voussoirs
    cen = 1.575
    mean = SHAFT + cen
    top = math.acos(cen / mean)
    for sx, stands in ((-1, 7), (1, 3)):
        for k in range(stands):
            a0, a1 = top * (k + .02) / 7, top * (k + .98) / 7
            ring = lambda r, a: (sx * (r * math.cos(a) - cen), SPRING + r * math.sin(a))
            quad = [ring(mean - .60, a0), ring(mean + .72, a0), ring(mean + .72, a1), ring(mean - .60, a1)]
            if sx < 0:
                quad = quad[::-1]
            v = [(x, y, z) for y in (3.45, 5.05) for x, z in quad]
            put("throne", (v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), 34)
    put("throne", turned(lathe([(0, 0), (.60, .14), (.36, .62), (.55, .84), (.20, 1.3), (0, 1.8)], 8), at(-.1, 4.2, SPRING + mean * math.sin(top) + .5)), 34)
    put("throne", turned(lathe([(0, 0), (.85, .1), (.32, .8), (.50, 1.15), (0, 2.4)], 4, math.pi / 4), at(-SHAFT, 4.2, SPRING + .1)), 30)
    # the stones that fell from it
    for p, h, r in (((9.2, -.2, .90), (.85, .60, .70), (8, 14, 32)), ((8.6, 2.5, .55), (.55, .80, .50), (-12, 4, -40)), ((10.4, 1.3, .40), (.45, .40, .35), (20, -18, 8))):
        put("throne", turned(block((0, 0, 0), h, 14, .18, .06), at(*p, rot(*r))))
    # an iron weight over each front corner of the seat
    for sx in (1, -1):
        put("iron", turned(lathe([(0, 0), (.75, 0), (.80, .12), (.68, .20), (.60, .72), (.40, .82), (.16, .88), (.24, 1.15), (0, 1.22)], 10), at(sx * 3.9, -.05, 6.95)), 45)
    # offerings: heaps of coins gone dull, candle stubs on the step
    rnd = random.Random(8)
    coins = []
    for cx, cy, n, spread in ((-4.3, -6.5, 7, 1.2), (4.0, -6.9, 4, .9)):
        if n > 10:
            coins.append(turned(lathe([(spread * .8, .0), (spread * .55, .16 + n * .004), (0, .24 + n * .006)], 9, rnd.random(), .8), at(cx, cy, .62)))
        for i in range(n):
            a, r = rnd.uniform(0, TAU), spread * rnd.random() ** .7
            y = max(cy + math.sin(a) * r * .8, -8.1)
            high = (.96 if y > -7.0 else .66) + max(0, (1 - r / spread)) * (.22 if n > 10 else 0)
            coins.append(coin((cx + math.cos(a) * r, y, high), rnd.uniform(.28, .38), rnd.uniform(-.3, .3), rnd.uniform(0, 3)))
    put("bronze", join(*coins), 40)
    wax = []
    for k, (x, y, z, r, h) in enumerate(((-5.5, -5.3, .90, .26, 1.1), (-5.1, -4.6, .90, .19, .6), (-5.7, -4.1, .90, .15, 1.3),
                                          (5.2, -5.0, .90, .28, .8), (5.6, -4.3, .90, .18, 1.45),
                                          (-4.0, .1, 6.96, .20, .65), (-3.45, -.25, 6.96, .14, .36))):
        wax.append(candle((x, y, z), r, h, k))
    put("wax", join(*wax), 45)
    # the chain they bound it with: fixed to the seat, broken, lying where it fell
    put("iron", torus((4.5, -.0, 4.4), .60, .17, rot(0, 90, 0), 8, 4), 50)
    put("iron", chain((4.75, -.2, 3.9), (5.5, -1.7, 1.45), 1.35, .21, 5, 3), 55)
    put("iron", chain((5.5, -1.8, 1.2), (4.9, -4.0, .95), 1.35, .21, 6, 3), 55)


# ---------------------------------------------------------------- the body

def body(c):
    c.mesh("Hips", "stone", drape([(6.7, 0, .9, 2.6, 1.8, .06), (7.5, 0, .85, 3.05, 2.1, .14), (8.4, 0, .85, 2.7, 1.85, .14), (9.0, 0, .85, 2.0, 1.45, .05)], 40, 14), 34)
    # the chest: long folds drawn from the left shoulder down to the right hip, a narrow waist under broad shoulders
    c.mesh("Torso", "stone", drape([(8.2, 0, .85, 2.35, 1.62, .14), (9.3, 0, .80, 2.10, 1.45, .34), (10.6, 0, .65, 2.30, 1.55, .42),
                                    (12.0, 0, .50, 2.85, 1.85, .38), (13.4, 0, .55, 3.40, 1.92, .26), (14.6, 0, .65, 3.30, 1.68, .14),
                                    (15.5, 0, .70, 1.90, 1.25, .0), (15.9, 0, .70, .90, .80, .0)], 56, 10, .4, 2.4, 1.0), 42)
    c.mesh("Torso", "stone", K.taper([(0, .55, 15.3), (0, .25, 16.7)], [.72, .62], K.circle(9), tip=False), 55)
    # the sash: a thick gathered band that stands off the chest, three rolls of cloth and its loose end at the hip
    spine = [Vector(p) for p in ((2.75, -.95, 14.85), (1.55, -1.95, 13.25), (.15, -1.92, 11.6), (-1.25, -1.50, 10.0), (-2.30, -.85, 8.85))]
    across = Vector((-.77, 0, .64))
    for off, wide, out in ((-.50, .34, 0.0), (.02, .46, -.20), (.55, .32, -.02)):
        line = curve([tuple(p + across * off * (1 - .18 * abs(i - 2)) + Vector((0, out, 0))) for i, p in enumerate(spine)], 14)
        c.mesh("Torso", "stone", K.taper(line, [wide * (1 - .30 * abs(i / 13 - .5)) for i in range(14)], K.circle(8, .85), up=(0, -1, 0), tip=False), 60, flow=patchy)
    c.mesh("Torso", "stone", turned(lathe([(0, -.55), (.55, -.45), (.66, .10), (.45, .55), (0, .62)], 10), at(-2.25, -.95, 9.0, rot(20, -40, 0))), 55)
    c.mesh("Torso", "stone", K.taper([(-2.35, -1.05, 8.9), (-2.75, -1.45, 8.0), (-3.05, -1.35, 7.0)], [.36, .46, .30], K.circle(8, .5), up=(0, -1, 0), tip=False), 45)
    # the mantle over its shoulders, deeply folded, its hem broken
    c.mesh("Torso", "stone", drape([(12.9, 0, .95, 4.35, 2.30, .30), (13.5, 0, .92, 4.30, 2.26, .32), (14.6, 0, .80, 3.90, 2.02, .22),
                                    (15.4, 0, .75, 2.80, 1.60, .10), (15.95, 0, .70, 1.15, 1.00, 0)], 44, 11, 1.1, .7, 2.0, .60), 42)
    # the collar of the office: a chain of iron weights
    hang = curve([(-2.9, -1.05, 14.9), (-1.5, -1.75, 14.1), (0, -2.05, 13.7), (1.5, -1.75, 14.1), (2.9, -1.05, 14.9)], 9)
    c.mesh("Torso", "iron", K.taper(hang, [.15] * 9, K.circle(6), up=(0, -1, 0), tip=False), 50)
    for i, p in enumerate(hang[1:-1]):
        s = .55 if i == 3 else .34
        w = lathe([(0, -s * 1.6), (s, -s * 1.6), (s * 1.05, -s * 1.25), (s * .72, -s * .2), (s * .28, 0), (0, .08)], 8)
        c.mesh("Torso", "iron", turned(w, at(p[0], p[1] - .14, p[2] - .06)), 45)


def head(c):
    c.mesh("Head", "stone", cowl((0, -.05, 17.75), 1.44, 20), 45)
    c.mesh("Head", "face", FACE_.mesh(23, 29), 50)
    c.mesh("Head", "gold", FACE_.band(-.02, .26), 45)


def arms(c):
    for side, sh, el, wr in (("Right", SHOULDER_R, ELBOW_R, WRIST_R), ("Left", SHOULDER_L, ELBOW_L, WRIST_L)):
        sh, el, wr = Vector(sh), Vector(el), Vector(wr)
        up, low, hd = side + "UpperArm", side + "LowerArm", side + "Hand"
        u, d = (el - sh).normalized(), (wr - el).normalized()
        # one sleeve from shoulder to wrist, the same girth on both sides of the elbow and belled where it ends
        c.mesh(up, "stone", sleeve([sh - u * .6, sh.lerp(el, .5), el + u * .5], (1.48, 1.26, 1.14), 24, 5, .24, .3, 1.4, steps=9), 34, flow=patchy)
        c.mesh(low, "stone", sleeve([el - d * .55, el.lerp(wr, .42), el.lerp(wr, .84)], (1.14, 1.02, 1.00, 1.28), 24, 5, .25, 1.7, 1.4, steps=9), 34, flow=patchy)
        c.mesh(low, "stone", K.taper([el.lerp(wr, .55), wr + d * .35], [.66, .56], K.circle(9, .85), tip=False), 55, flow=patchy)
    # the right hand closes on the ring
    c.mesh("RightHand", "stone", hand(WRIST_R, (1, .02, -.20), (0, 0, -1), 2.05, (50, 74, 68), -1.0), 40)
    # the left lies open on its knee, a few coins in the palm
    c.mesh("LeftHand", "stone", hand(WRIST_L, (-.10, -1, -.10), (0, -.10, 1), 2.10, (5, 13, 18), -1.0, .06), 40)
    palm = Vector(WRIST_L) + Vector((-.12, -1.15, .58))
    c.mesh("LeftHand", "bronze", join(*[coin(tuple(palm + Vector(p)), .30, p[2], p[0] * 7) for p in ((0, 0, 0), (.45, -.32, .04), (-.34, -.45, .02), (.10, -.16, .12), (-.52, .14, .0))]), 40)


def ball(c, part, mat, p, r):
    prof = [(math.sin(math.pi * i / 4) * r, -math.cos(math.pi * i / 4) * r) for i in range(5)]
    prof[0], prof[-1] = (0, -r), (0, r)
    c.mesh(part, mat, turned(lathe(prof, 8), at(*p)), 60)


def knuckles(c):
    for side, sx in (("Right", -1), ("Left", 1)):
        sh, el, wr = (SHOULDER_R, ELBOW_R, WRIST_R) if sx < 0 else (SHOULDER_L, ELBOW_L, WRIST_L)
        hip, knee, ankle = [(sx * p[0], p[1], p[2]) for p in (HIP, KNEE, ANKLE)]
        for a, b, p, r in (("Torso", side + "UpperArm", sh, .85), (side + "UpperArm", side + "LowerArm", el, .80),
                           (side + "LowerArm", side + "Hand", wr, .52), ("Hips", side + "UpperLeg", hip, .95),
                           (side + "UpperLeg", side + "LowerLeg", knee, .95), (side + "LowerLeg", side + "Foot", ankle, .66)):
            ball(c, a, "stone", p, r)
            ball(c, b, "stone", p, r)
    for part, end in (("PanR", END_R), ("PanL", END_L)):
        p = tuple(end + Vector((0, 0, -.45)))
        ball(c, "Beam", "iron", p, .21)
        ball(c, part, "iron", p, .21)
    ball(c, "Hips", "stone", BELT, .42)
    ball(c, "Lap", "stone", BELT, .42)
    for part, x in (("FallC", 0), ("FallR", -2.4), ("FallL", 2.4)):
        ball(c, "Lap", "stone", (x, KNEELINE + .1, 8.55), .24)
        ball(c, part, "stone", (x, KNEELINE + .1, 8.55), .24)
    ball(c, "Beam", "iron", GRIP, .24)
    ball(c, "RightHand", "stone", GRIP, .24)


def legs(c):
    for side, sx in (("Right", -1), ("Left", 1)):
        hip, knee, ankle = [Vector((sx * p[0], p[1], p[2])) for p in (HIP, KNEE, ANKLE)]
        c.mesh(side + "UpperLeg", "stone", sleeve([hip - (knee - hip).normalized() * .5, hip.lerp(knee, .5), knee + Vector((0, -.45, 0))], (1.45, 1.18, 1.06), 22, 6, .24, .8, steps=7), 34, flow=along([tuple(hip), tuple(knee)]))
        c.mesh(side + "LowerLeg", "stone", sleeve([knee + Vector((0, 0, .55)), knee.lerp(ankle, .4), ankle + Vector((0, 0, -.35))], (1.12, 1.02, .98), 22, 5, .26, .2, .8, steps=7), 34, flow=along([tuple(knee), tuple(ankle)]))
        foot = [block((ankle.x, ankle.y - .25, 1.40), (.92, 1.15, .45), 31, .22)]
        for i in range(4):
            x = ankle.x + (i - 1.5) * .46
            long = .66 - .07 * abs(i - 1.2)
            foot.append(block((x, ankle.y - 1.40 - long * .6, 1.24), (.21, long, .28), 40 + i, .10, .014))
        c.mesh(side + "Foot", "stone", join(*foot), 40)


def cloth(c):
    """The lap, three overlapping falls from the knees and one behind: seated they are the robe on the throne, standing
    the lap turns down and all of it hangs to the floor."""
    cols, rows = 35, 6
    grid = []
    for r in range(rows):
        v = r / (rows - 1)                                   # 0 at the knees, 1 at the belt
        line = []
        for k in range(cols):
            u = k / (cols - 1) * 2 - 1
            wide = 3.75 - 1.15 * v
            knee = math.exp(-((abs(u) - .62) / .22) ** 2)
            z = 8.75 + .35 * knee * (1 - v) - .50 * (1 - v) * math.exp(-(u / .30) ** 2) + .25 * v
            z -= 1.6 * (max(0, abs(u) - .70) / .30) ** 1.3 * (1 - .4 * v)
            z += .40 * (abs(math.sin(u * 11 + 1.3 * v * (1 if u > 0 else -1) + .4)) ** .45 - .62) * (1 - .55 * v)
            y = KNEELINE + (BELT[1] - KNEELINE) * v - .20 * math.exp(-(u / .5) ** 2) * (1 - v)
            line.append((u * wide, y, z))
        grid.append(line)
    c.mesh("Lap", "stone", sheet(grid, .46), 34, flow=along([(0, KNEELINE, 8.7), (0, BELT[1], 8.7)]))
    top = (0, KNEELINE, 8.75)
    c.mesh("FallC", "stone", hanging(-1.75, 1.75, top, KNEELINE - .02, 1.02, 4, .80, seed=2), 34)
    c.mesh("FallR", "stone", hanging(-3.65, -1.20, (0, KNEELINE, 8.3), KNEELINE + .28, 1.35, 3, .65, seed=5), 34)
    c.mesh("FallL", "stone", hanging(1.20, 3.65, (0, KNEELINE, 8.3), KNEELINE + .28, 2.25, 3, .65, seed=9), 34)
    # behind: hidden in the seat until it stands
    back = hanging(-2.7, 2.7, (0, 2.45, 8.4), 2.45, 1.5, 4, .50, rows=5, seed=4)
    c.mesh("Train", "stone", (([(x, 4.9 - y, z) for x, y, z in back[0]]), [tuple(reversed(f)) for f in back[1]]), 34)


def robe(c):
    """The robe of the standing judge: one mass from waist to floor with deep folds of uneven width that wander as they
    fall. It waits under the floor until it stands. Heights here are standing ones."""
    rnd = random.Random(17)
    count, rows = 13, 12
    base = [TAU * (k + rnd.uniform(-.28, .28)) / count for k in range(count)]
    wide = [rnd.uniform(.11, .19) for _ in range(count)]
    deep = [rnd.uniform(.30, .95) for _ in range(count)]
    starts = [rnd.choice((0, 0, 0, 3, 5)) for _ in range(count)]
    lean = [rnd.uniform(-.34, .52) for _ in range(count)]
    # z, half width, half depth
    shape = [(0.0, 4.50, 3.10), (.9, 4.05, 2.80), (2.6, 3.60, 2.40), (4.6, 3.35, 2.20), (6.6, 3.18, 2.12), (8.6, 3.10, 2.15),
             (10.6, 3.05, 2.30), (12.6, 2.95, 2.10), (14.6, 2.85, 1.95), (16.6, 2.80, 1.92), (18.4, 2.55, 1.80), (20.0, 2.05, 1.45)]
    verts, ids = [], []
    for r, (z, rx, ry) in enumerate(shape):
        fall = 1 - z / 20.0
        cols = []
        for k in range(count):
            th = base[k] + lean[k] * fall + .055 * math.sin(z * .55 + k * 2.1)
            fade = 1.0 if starts[k] == 0 else max(0.0, min(1.0, (rows - starts[k] - r) / 3))
            d = deep[k] * fade * (.55 + .65 * fall) * (1.0 if z < 18 else .4)
            cols += [(th - wide[k] * 1.4, .30 * d), (th - wide[k] * .55, -.04), (th, -.55 * d), (th + wide[k] * .9, .24 * d)]
        row = []
        for i, (th, out) in enumerate(cols):
            x = math.cos(th) * (rx + out)
            y = math.sin(th) * (ry + out * .9)
            if y < 0:                                        # one knee stands forward under the cloth
                y -= .80 * math.exp(-((z - 9.6) / 2.4) ** 2 - ((x - 1.9) / 1.3) ** 2) + .35 * math.exp(-((z - 9.6) / 2.4) ** 2 - ((x + 1.9) / 1.3) ** 2)
            if y > 0:                                        # the hem drags out behind, more to one side
                y += 1.5 * max(0.0, 1 - z / 5.0) ** 2 * (1.0 if x > 0 else .4) * (y / max(ry, .1))
            swell = 1 + .09 * math.sin(th * 3 + z * .45) * min(1.0, z / 3)
            x, y = x * swell, y * swell
            zz = z + (rnd.uniform(0, .9) if r == 0 else 0)
            row.append(len(verts))
            verts.append((x, ANKLE[1] - .1 + HIPS_OUT + y, zz - HIDE))
        ids.append(row)
    n = len(ids[0])
    faces = []
    for a, b in zip(ids, ids[1:]):
        faces += [(a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]) for i in range(n)]
    for row, z, flip in ((ids[0], .2, True), (ids[-1], 20.0, False)):
        mid = len(verts)
        verts.append((0, ANKLE[1] - .1 + HIPS_OUT, z - HIDE))
        faces += [((row[(i + 1) % n], row[i], mid) if flip else (row[i], row[(i + 1) % n], mid)) for i in range(n)]
    c.mesh("Skirt", "stone", (verts, faces), 34, flow=patchy)


RUBBLE = ((-2.0, -6.6, -4.0), (1.6, -6.9, -4.0), (.2, -6.2, -4.0))


def rubble(c):
    """What shakes out of its lap when it gets up: three handfuls of stone for the effects, under the floor until then."""
    for i, (x, y, z) in enumerate(RUBBLE):
        rnd = random.Random(60 + i)
        lumps = []
        for k in range(3):
            h = [rnd.uniform(.18, .48) for _ in range(3)]
            lump = block((0, 0, 0), h, 70 + i * 7 + k, .10, .09)
            lumps.append(turned(lump, at(x + rnd.uniform(-1.0, 1.0), y + rnd.uniform(-.6, .6), z + rnd.uniform(-.9, .9), rot(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))))
        c.mesh(f"Rubble{i + 1}", "stone", join(*lumps), 30)


# ---------------------------------------------------------------- the balance

def beam(c):
    at_ = lambda s, dz=0.0, dy=0.0: BEAM_MID + BEAM_DIR * s + Vector((0, dy, dz))
    g = 1.25
    path, secs = [], []
    for s, h, d in ((-ARM, .34, .30), (-ARM + .6, .46, .40), (-ARM * .55, .50, .42), (-1.9, .72, .55), (-.75, 1.10, .80),
                    (.75, 1.10, .80), (1.9, .72, .55), (ARM * .55, .50, .42), (ARM - .6, .46, .40), (ARM, .34, .30)):
        path.append(at_(s))
        secs.append(K.rect(d * g, h * g, .12))
    c.mesh("Beam", "iron", K.loft(path, secs, up=(0, 0, 1)), 40)
    for sx in (1, -1):                                        # the ends curl up into the hooks the pans hang from
        e = at_(sx * ARM)
        curl = [e, e + Vector((sx * .8, 0, .06)), e + Vector((sx * 1.25, 0, .68)), e + Vector((sx * .9, 0, 1.3)), e + Vector((sx * .3, 0, 1.06))]
        c.mesh("Beam", "iron", K.horn(curl, .32, .08, 6, 7, 1.0), 50)
        c.mesh("Beam", "brass", torus(tuple(at_(sx * (ARM - .15))), .52, .16, rot(0, 90, 0), 9, 4), 50)
        c.mesh("Beam", "iron", torus(tuple(e + Vector((0, 0, -.45))), .35, .12, rot(90), 10, 4), 50)
        for k in range(1, 4):                                    # the marks of weight, inlaid
            s = sx * (2.0 + k * 2.2)
            high = .82 - k * .05
            c.mesh("Beam", "brass", turned(block((0, 0, 0), (.14, .31, high / 2), k, .02, .0), at(*at_(s), Matrix.Rotation(-TILT, 4, "Y"))), 40)
    hub = at_(0, 0, -.02)
    c.mesh("Beam", "brass", turned(lathe([(0, -.66), (.62, -.66), (1.02, -.52), (1.12, -.38), (1.12, .38), (1.02, .52), (.62, .66), (0, .66)], 16), at(*hub, rot(90))), 40)
    c.mesh("Beam", "iron", turned(lathe([(0, -.78), (.38, -.76), (.28, -.62), (0, -.56)], 8), at(*hub, rot(90))), 40)
    tongue = K.loft([(0, 0, -.95), (0, 0, -1.9), (0, 0, -2.5), (0, 0, -3.1)], [K.rect(.25, .17, .05), K.rect(.21, .15, .04), K.rect(.58, .15, .04), K.rect(.06, .06, .01)], up=(0, 1, 0))
    c.mesh("Beam", "brass", turned(tongue, at(*hub, Matrix.Rotation(-TILT, 4, "Y"))), 40)
    c.mesh("Beam", "iron", K.loft([hub + Vector((0, 0, .88)), hub + Vector((0, 0, 1.3))], [K.rect(.65, .50, .1)] * 2, up=(0, 1, 0)), 40)
    c.mesh("Beam", "iron", torus(tuple(RING), .72, .21, rot(0, 90, 0), 12, 5), 55)
    c.mesh("Beam", "iron", torus(tuple(RING + Vector((0, 0, -.37))), .32, .15, rot(90), 10, 5), 55)


def pan(c, part, end, seed):
    top = end + Vector((0, 0, -.68))
    lip = end.z - DROP
    c.mesh(part, "iron", torus(tuple(end + Vector((0, 0, -.77))), .32, .14, rot(0, 90, 0), 9, 4), 50)
    c.mesh(part, "iron", chain(top, top + Vector((0, 0, -1.7)), 1.8, .21, 5, 3), 55)
    knot = top + Vector((0, 0, -1.95))
    c.mesh(part, "brass", turned(lathe([(0, -.44), (.39, -.31), (.49, 0), (.31, .29), (0, .36)], 8), at(*knot)), 50)
    for k in range(3):
        a = math.radians(90 + 120 * k)                           # one behind, none straight in front
        rim = Vector((end.x + math.cos(a) * PAN_R * .93, end.y + math.sin(a) * PAN_R * .93, lip + .06))
        c.mesh(part, "iron", chain(knot + Vector((0, 0, -.25)), rim, 1.9, .18, 5, 3), 55)
        c.mesh(part, "iron", torus(tuple(rim), .25, .11, rot(90), 8, 4), 55)
    r = PAN_R
    bowl = lathe([(0, -1.15), (r * .42, -1.08), (r * .74, -.78), (r * .93, -.35), (r, -.03), (r * 1.06, .03), (r * 1.06, .18), (r * .96, .20),
                  (r * .88, -.18), (r * .66, -.58), (r * .36, -.78), (0, -.83)], 14)
    c.mesh(part, "brass", turned(bowl, at(end.x, end.y, lip)), 40)
    c.mesh(part, "iron", torus((end.x, end.y, lip + .12), r * 1.035, .12, None, 14, 4), 50)
    foot = lathe([(0, -1.42), (r * .20, -1.42), (r * .30, -1.15), (r * .16, -1.05), (0, -1.05)], 10)
    c.mesh(part, "iron", turned(foot, at(end.x, end.y, lip)), 45)
    base = Vector((end.x, end.y, lip))
    rnd = random.Random(seed)
    if part == "PanR":                                           # the gold: ingots and coin, heaped past the lip
        put = []
        for k, (x, y, z, a) in enumerate(((-.62, -.45, -.36, 12), (.55, -.55, -.34, -24), (.05, .55, -.36, 68), (-.80, .40, -.22, -50),
                                          (.78, .35, -.20, 35), (-.10, -.20, .02, 100), (.35, .20, .06, -8), (-.40, .22, .12, 55), (.02, -.02, .46, -35))):
            bar = K.loft([(0, 0, -.24), (0, 0, .24)], [K.rect(1.32, .62, .11), K.rect(1.0, .40, .09)], up=(0, 1, 0))
            put.append(turned(bar, at(*(base + Vector((x, y, z)) * 1.25), rot(rnd.uniform(-9, 9), rnd.uniform(-9, 9), a))))
        c.mesh(part, "gold", join(*put), 35)
        c.mesh(part, "gold", join(*[coin(tuple(base + Vector((math.cos(a) * d, math.sin(a) * d, -.25 + rnd.uniform(-.1, .25)))), .30, rnd.uniform(-.5, .5), a)
                                    for a, d in ((rnd.uniform(0, TAU), rnd.uniform(.9, 1.8)) for _ in range(5))]), 40)
    else:                                                        # the other side: one plain stone
        w = lathe([(0, -.80), (.98, -.80), (1.10, -.60), (1.0, .52), (.69, .75), (.25, .82), (.32, 1.12), (0, 1.22)], 9)
        c.mesh(part, "throne", turned(w, at(*base)), 45)
        c.mesh(part, "iron", torus(tuple(base + Vector((0, 0, 1.28))), .30, .11, rot(90), 9, 4), 50)


# ---------------------------------------------------------------- the creature

def creature():
    surfaces()
    c = Creature("Assayer", "assayer", (0, 0, 7.5), (0, -2.0, 17.5))
    c.dense = {"Head": 1.9, "Torso": 1.15, "RightHand": 1.1, "LeftHand": 1.2, "Plinth": .85, "Hips": .55, "RightUpperLeg": .5, "LeftUpperLeg": .5, "Train": .5}
    c.flinch = ["Neck", "Waist"]
    c.flow = patchy
    for name, surface, colour in (("stone", "chisel", STONE), ("throne", "chisel", THRONE), ("face", "polish", FACE), ("iron", "iron", IRON),
                                  ("brass", "gold", BRASS), ("bronze", "gold", BRONZE), ("gold", "gold", GOLD), ("wax", "skin", WAX)):
        c.material(name, surface, colour)
    plinth(c)
    body(c)
    head(c)
    arms(c)
    legs(c)
    cloth(c)
    robe(c)
    rubble(c)
    knuckles(c)
    beam(c)
    pan(c, "PanR", END_R, 3)
    pan(c, "PanL", END_L, 4)

    c.joint("Plinth", "HumanoidRootPart", "Plinth", (0, 1.8, 0))
    c.joint("Root", "HumanoidRootPart", "Hips", (0, .85, 7.5))
    c.joint("Waist", "Hips", "Torso", WAIST)
    c.joint("Neck", "Torso", "Head", NECK)
    for side, sx, sh, el, wr in (("Right", -1, SHOULDER_R, ELBOW_R, WRIST_R), ("Left", 1, SHOULDER_L, ELBOW_L, WRIST_L)):
        c.joint(side + "Shoulder", "Torso", side + "UpperArm", sh)
        c.joint(side + "Elbow", side + "UpperArm", side + "LowerArm", el)
        c.joint(side + "Wrist", side + "LowerArm", side + "Hand", wr)
        c.joint(side + "Hip", "Hips", side + "UpperLeg", (sx * HIP[0], HIP[1], HIP[2]))
        c.joint(side + "Knee", side + "UpperLeg", side + "LowerLeg", (sx * KNEE[0], KNEE[1], KNEE[2]))
        c.joint(side + "Ankle", side + "LowerLeg", side + "Foot", (sx * ANKLE[0], ANKLE[1], ANKLE[2]))
    c.joint("Lap", "Hips", "Lap", BELT)
    for part, x in (("FallC", 0), ("FallR", -2.4), ("FallL", 2.4)):
        c.joint(part, "Lap", part, (x, KNEELINE + .1, 8.55))
    c.joint("Train", "Hips", "Train", (0, 2.45, 8.4))
    c.joint("Skirt", "Hips", "Skirt", (0, .85, 7.5))
    for i, p in enumerate(RUBBLE):
        c.joint(f"Rubble{i + 1}", "HumanoidRootPart", f"Rubble{i + 1}", p)
    c.joint("RightGrip", "RightHand", "Beam", GRIP)
    c.joint("PanR", "Beam", "PanR", tuple(END_R + Vector((0, 0, -.45))))
    c.joint("PanL", "Beam", "PanL", tuple(END_L + Vector((0, 0, -.45))))

    edges = arrises(c, ("stone", "throne"))
    c.paint = lambda ctx: paint(ctx, edges)
    return c


# ---------------------------------------------------------------- paint

def metals(c, lay, n1, n2):
    iron = c.mat("iron")
    rust = ramp(n1 + (n2 - .5) * .9, .54, .72)
    lay((104, 62, 36), rust * .7, iron)
    lay((150, 140, 128), ramp(c.tight, .85, 1.0) * ramp(n2, .45, .65) * .35, iron)
    c.metal[iron] = (.9 - .75 * rust)[iron]
    c.rough[iron] = (.44 + .35 * rust + (n2 - .5) * .2)[iron]
    for mats, deep, shine in ((c.mat("brass"), .06, .5), (c.mat("bronze"), .22, .25), (c.mat("gold"), -.12, .7)):
        tarn = ramp(n1 + (n2 - .5) * .7 + .35 * (1 - c.ao) + deep, .54, .78)
        lay((54, 42, 30), tarn * .8, mats)
        lay((64, 90, 74), ramp(c.noise(c.P, 1.7, 61, 3), .60, .72) * tarn * .8, mats)
        lay((216, 176, 100), ramp(c.tight, .88, 1.0) * ramp(n2, .42, .62) * (1 - tarn) * shine, mats)
        c.metal[mats] = (.95 - .55 * tarn)[mats]
        c.rough[mats] = (.34 + .40 * tarn)[mats]


FRONT_PARTS = FRONT


def paint(c, edges):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(rgb(*colour)) * a

    n1 = c.noise(P, .8, 31, 3)
    n2 = c.noise(P, 3.2, 5, 3)
    stone = c.mat("stone", "throne")
    weather(c, lay, stone, edges, 0, 45, 1.3, 9.0)

    # the face: one pale polished tone, the hollows of the lids and mouth, the crack
    face = c.mat("face")
    broad = c.noise(P, .75, 3, 3) - .5
    c.colour[face] = (c.colour / (1 + broad * .15)[:, None])[face]
    u, w = (x - HEAD[0]) / 1.04, (z - HEAD[2]) / 1.42
    lay((60, 54, 46), ramp(.90 - c.ao, 0, .30) * .7 + ramp(.82 - c.tight, 0, .3) * .6, face)
    lid = np.exp(-((w - .045 + .10 * (np.abs(u) - .40) ** 2) / .018) ** 2 - ((np.abs(u) - .40) / .16) ** 4)
    mouth = np.exp(-((w + .52) / .016) ** 2 - (u / .26) ** 6)
    socket = np.exp(-((np.abs(u) - .40) / .24) ** 2 - ((w - .17) / .09) ** 2)
    nose = np.exp(-((np.abs(u) - .14) / .055) ** 2) * ramp(w, -.34, -.22) * ramp(-w, -.26, -.14)
    under = np.exp(-((w + .34) / .04) ** 2 - (u / .18) ** 4) + np.exp(-((w + .62) / .045) ** 2 - (u / .22) ** 4)
    lay((74, 66, 54), np.clip(socket * .75 + nose * .65 + under * .7, 0, 1), face)
    lay((34, 29, 25), np.clip(lid + mouth, 0, 1), face)
    lay((182, 172, 150), np.clip(np.exp(-(u / .055) ** 2) * ramp(w, -.28, -.1) * ramp(-w, -.34, -.2) + np.exp(-((w - .34) / .045) ** 2 - (u / .6) ** 6), 0, 1) * .7, face)
    lay((70, 64, 54), ramp(c.noise(P, 6.0, 33, 3), .66, .72) * .6, face)
    lay((80, 72, 58), ramp(np.hypot(u, w * .8), .60, .95) * .55, face)
    lay((96, 90, 78), ramp(c.noise(P * np.array((5.0, 5.0, .3)), 1.0, 90, 2), .58, .70) * ramp(.5 - w, 0, .4) * .45, face)
    split = segments(u, w, FACE_CRACK)
    deep = face & (N[:, 1] < .2)
    lay((188, 176, 150), ramp(-split, -.085, -.05) * .8, deep)
    lay((14, 12, 11), ramp(-split, -.045, -.020), deep)
    # its eyes: a band of gold leaf, flaked
    leaf = c.mat("gold") & c.on("Head")
    flake = ramp(c.noise(P, 5.5, 14, 2), .60, .66)
    lay((112, 100, 82), flake * .9, leaf)
    c.metal[leaf] = (.95 - .9 * flake)[leaf]
    lay((14, 12, 11), ramp(-split, -.05, -.02), leaf)

    # the mend: gold poured into the break, a dark lip either side
    far = np.full(len(P), 9.0)
    body_ = c.on("Torso", "Lap", "FallC", "Hips") & stone & (N[:, 1] < .35)
    idx = np.nonzero(body_)[0]
    wob = (n2[idx] - .5) * .12
    for k, line in enumerate(CRACK):
        far[idx] = np.minimum(far[idx], segments(x[idx] + wob, z[idx] + wob, line) * (1.0 if k == 0 else 1.5))
    lip = ramp(-far, -.34, -.22) * body_
    seam = ramp(-far, -.19, -.13) * body_
    lay((24, 21, 19), lip * .75)
    lay((196, 148, 68), seam)
    lay((118, 84, 44), seam * ramp(n2, .50, .68) * .6)
    c.metal[seam > .5] = 1.0
    c.rough[seam > .5] = .34

    # the mend runs on down the robe he stands up in
    down = c.on("Skirt") & (N[:, 1] < .35)
    idx = np.nonzero(down)[0]
    far = np.full(len(P), 9.0)
    line = crack_line([(-.6, 19.4), (.1, 17.0), (-1.1, 14.2), (-.5, 11.4), (-1.7, 8.0), (-1.4, 5.2)], 9, .12, .6)
    far[idx] = segments(x[idx] + (n2[idx] - .5) * .12, z[idx] + HIDE + (n2[idx] - .5) * .12, line)
    lay((24, 21, 19), ramp(-far, -.24, -.15) * down * .75)
    lay((156, 118, 62), ramp(-far, -.12, -.08) * down)
    c.metal[down & (far < .10)] = 1.0
    c.rough[down & (far < .10)] = .46
    # pbr.py lightens by height within a set of maps: give what waits under the floor the light it will have standing
    front = c.on(*FRONT_PARTS)
    if front.any():
        lowest, highest = z[front].min(), z[front].max()
        wanted = np.where(z < -.6, z + HIDE, z)
        have = .86 + .2 * np.clip((z - lowest) / (highest - lowest), 0, 1)
        want = .86 + .2 * np.clip(wanted / highest, 0, 1)
        c.colour[front] *= (want / have)[front][:, None]

    # the throne in the figure's shadow sits back
    c.colour[c.on("Plinth") & stone] *= .84
    metals(c, lay, n1, n2)
    wax = c.mat("wax")
    lay((136, 112, 78), ramp(n2, .45, .66) * .7, wax)
    lay((24, 20, 18), ramp(N[:, 2], .5, .9) * ramp(c.noise(P, 5.0, 2, 2), .45, .55) * .7, wax)
    plinth_ = c.on("Plinth") & stone
    for cx, cy, top in ((-5.4, -4.7, .95), (5.3, -4.5, .95), (-3.8, -.1, 7.0)):
        d = np.hypot(x - cx, y - cy)
        lay((160, 142, 108), ramp(-d + (n2 - .5) * 1.4, -1.1, -.6) * ramp(-np.abs(z - top), -.35, -.1) * .85, plinth_)


CLOSE = (("the mask", (0, -1.2, 17.6), 8, 2, 5.6), ("the mask, turned", (0, -1.2, 17.5), 42, 4, 5.0), ("mend and folds", (-.8, -1.4, 11.5), 16, 8, 9.0),
         ("feet and offerings", (-1.5, -5.6, 2.2), 30, 16, 11.0), ("hand on the ring", (-3.6, -4.0, 21.6), 40, -6, 7.5), ("the gold pan", tuple(END_R + Vector((0, 0, -7.0))), 24, 18, 8.4))
