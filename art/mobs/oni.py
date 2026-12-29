"""Oni Warrior: a brick-red brute of the Ruined Cloister. One horn broken off, a bone-white mane, arms sooty to the elbow,
one lacquered shoulder guard and a temple rope round the hips. His club is a drum of the cloister's own columns, bound in iron.

Design units are the player's (hips turn at 2.0, floor at 0); scale makes him 1.5 times as large."""
import math

import numpy as np

from kit import Body, mix, noise, ramp, rgb
from shapes import Soft, at, box, curve, join, lathe, lock, mirrored, rot, sheet, tube, turned

SCALE, STAND = 1.5, 4.0
LITE = {"Head": .52, "Club": .50, "UpperTorso": .55, "LowerTorso": .62, "LeftUpperArm": .55, "*": .72}
# places in the resting body, x is his left
SHOULDER, ELBOW, WRIST, HAND = (1.24, 0.05, 3.92), (1.24, 0.05, 2.72), (1.24, 0.05, 1.52), (1.24, 0.05, 1.2)
HIP, KNEE, ANKLE = (0.55, 0, 1.86), (0.55, 0, 1.06), (0.55, 0, 0.25)
WAIST, NECK, JAW = (0, 0, 2.3), (0, -0.28, 4.3), (0, -0.62, 4.62)

SKIN, DEEP, WARM = rgb("A83B30"), rgb("5A1D2C"), rgb("CF5F43")
SOOT, SOOT_DEEP, CLAW = rgb("3B2530"), rgb("22161F"), rgb("D9C49A")
MANE, MANE_DEEP = rgb("F4EDDF"), rgb("9A8B8C")
HORN, HORN_DEEP = rgb("EADCBB"), rgb("5B4038")
IRON, IRON_LIGHT, NAVY, NAVY_LIGHT, GOLD = rgb("3A3634"), rgb("6A6560"), rgb("1F2D4C"), rgb("38547F"), rgb("C2944A")
ROPE, ROPE_DEEP, CLOTH, CLOTH_DEEP = rgb("E2D5B8"), rgb("8F7A5C"), rgb("2A3B60"), rgb("151D34")
STONE, STONE_DEEP, MOSS, TIMBER = rgb("D3C8B2"), rgb("8C8272"), rgb("7A8457"), rgb("5E4531")
BONE = rgb("F1E7CE")


def flip(p):
    return (-p[0], p[1], p[2])


def body():
    b = Body("Oni", SCALE)
    b.root, b.face = (0, 0, STAND / SCALE), (0, -0.7, 4.75)
    b.flinch = ["Waist", "Neck"]
    b.dense = {"Head": 1.5, "Jaw": 1.4}

    # ---- torso: a barrel hung from the shoulders
    s = Soft(True)
    s.ball((0, 0.02, 3.25), (0.98, 0.72, 0.86), 0.1)
    s.ball((0.5, -0.36, 3.62), (0.56, 0.40, 0.40), 0.10)            # chest plates
    s.ball((0.72, 0.38, 3.62), (0.56, 0.36, 0.58), 0.16)            # back
    s.bone((0.25, 0.12, 4.12), (1.12, 0.10, 3.98), 0.36, 0.34, 0.22)  # shoulder line
    s.ball((0, 0.30, 4.05), (0.62, 0.42, 0.42), 0.25)               # hump behind the head
    s.ball((0, -0.30, 2.82), (0.62, 0.42, 0.52), 0.14)              # belly
    for z in (3.08, 2.80, 2.53):
        s.ball((0.21, -0.63, z), (0.21, 0.12, 0.15), 0.05)
    s.ball((0.80, 0.02, 3.02), (0.34, 0.46, 0.66), 0.12)           # flanks
    s.ball((0, -0.86, 3.68), (0.05, 0.3, 0.34), 0.12, cut=True)
    s.ball((0, 0.92, 3.45), (0.07, 0.28, 0.75), 0.14, cut=True)
    b.add("UpperTorso", "skin", s.mesh(0.055, 660))
    # beads of old iron on a cord
    cord = curve([(-0.74, -0.42, 4.22), (-0.55, -0.82, 3.82), (0, -0.98, 3.42), (0.55, -0.82, 3.82), (0.74, -0.42, 4.22)], 9)
    b.add("UpperTorso", "rope", tube(cord, 0.045, 4))
    for i in (2, 3, 4, 5, 6):
        x, y, z = cord[i]
        r = 0.17 if i == 4 else 0.115
        b.add("UpperTorso", "gold" if i == 4 else "iron", turned(lathe([(0, -r), (r * .8, -r * .55), (r, 0), (r * .8, r * .55), (0, r)], 6), at(x, y - 0.05, z - 0.04)), 20)

    # shoulder guard on his left: three lacquered plates that step down the arm
    plates = (((0.16, 0.60), (0.56, 0.55), (0.80, 0.30)), ((0.76, 0.34), (0.83, 0.16), (0.87, -0.04)), ((0.80, 0.02), (0.86, -0.16), (0.91, -0.38)))
    for rows in plates:
        grid = []
        for r, z in rows:
            grid.append([(SHOULDER[0] - 0.08 + r * 0.96 * math.cos(math.radians(a)), 0.05 + r * math.sin(math.radians(a)), SHOULDER[2] + z)
                         for a in (-88, -44, 0, 44, 88)])
        b.add("LeftUpperArm", "lacquer", sheet(grid, 0.08), 25)
        b.add("LeftUpperArm", "gold", tube(grid[-1], 0.05, 4), 30)
    b.add("LeftUpperArm", "gold", turned(lathe([(0.0, -0.06), (0.24, -0.06), (0.27, 0.0), (0.15, 0.08), (0, 0.13)], 8), at(1.72, 0.05, 4.44, rot(0, 40, 0))), 25)

    # ---- hips
    s = Soft(True)
    s.ball((0, 0.02, 2.16), (0.84, 0.60, 0.42), 0.1)
    s.ball((0.45, 0.22, 1.98), (0.46, 0.42, 0.40), 0.15)
    s.bone((0.5, 0, 1.95), (0.55, 0, 1.84), 0.44, 0.40, 0.12)
    b.add("LowerTorso", "skin", s.mesh(0.06, 160))
    ring = [(0.95 * math.cos(math.tau * i / 14), 0.02 + 0.73 * math.sin(math.tau * i / 14), 2.24 - 0.05 * math.cos(math.tau * i / 14 * 2)) for i in range(14)]
    b.add("LowerTorso", "rope", tube(ring, 0.17, 6, closed=True, twist=0.0), 60)
    # the knot at the back and its two ends
    b.add("LowerTorso", "rope", turned(lathe([(0.0, -0.2), (0.2, -0.14), (0.25, 0), (0.2, 0.14), (0, 0.2)], 7), at(0, 0.86, 2.26, rot(90, 0, 0))), 60)
    for x in (0.26, -0.22):
        b.add("LowerTorso", "rope", tube([(0, 0.9, 2.2), (x * .8, 1.02, 1.9), (x * 1.2, 0.98, 1.52)], [0.11, 0.1, 0.13], 5), 60)
    # side cloths ride on the hips, the front one hangs on its own joint
    for sx in (1, -1):
        cloth = [[(sx * (0.62 + 0.2 * v), -0.62 + 1.2 * u, 2.18 - (0.66 + 0.12 * math.sin(u * 9 + sx)) * v) for u in (0, .25, .5, .75, 1)] for v in (0, .5, 1)]
        for row, v in zip(cloth, (0, .5, 1)):
            for i, u in enumerate((0, .25, .5, .75, 1)):
                bow = math.sin(math.pi * u)
                x, y, z = row[i]
                row[i] = (x + sx * (0.30 * bow + 0.10 * v), y, z - (0.12 if v == 1 and i % 2 else 0))
        b.add("LowerTorso", "cloth", sheet(cloth if sx > 0 else [list(reversed(r)) for r in cloth], 0.05), 50)
    front = []
    for v, z in ((0, 2.2), (.35, 1.86), (.7, 1.42), (1, 0.98)):
        w = 0.40 - 0.05 * v
        front.append([(w * u, -0.80 - 0.10 * math.sin(v * 2.4) + 0.05 * abs(u), z - (0.20 * (1 - abs(u)) if v == 1 else 0)) for u in (1, .5, 0, -.5, -1)])
    b.add("Flap", "flap", sheet(front, 0.055), 50)
    b.add("Flap", "gold", turned(box((0.62, 0.10, 0.10), 0.02), at(0, -0.80, 2.12)), 30)
    # folded paper tassels on the rope
    for x in (-0.60, 0.60):
        zig = [(0, 0), (0.12, -0.17), (-0.02, -0.19), (0.10, -0.38), (-0.04, -0.40), (0.06, -0.60)]
        for i in range(0, 5, 2):
            p, q = zig[i], zig[i + 1]
            g = [[(x + p[0] - 0.09, -0.70 - .02 * i, 2.12 + p[1]), (x + p[0] + 0.09, -0.70 - .02 * i, 2.12 + p[1])],
                 [(x + q[0] - 0.09, -0.74 - .02 * i, 2.12 + q[1]), (x + q[0] + 0.09, -0.74 - .02 * i, 2.12 + q[1])]]
            b.add("LowerTorso", "paper", sheet(g, 0.03), 20)

    # ---- head: low and forward, jaw like an anvil
    s = Soft(True)
    s.ball((0, -0.40, 4.92), (0.50, 0.56, 0.44), 0.1)
    s.ball((0.26, -0.80, 4.76), (0.21, 0.18, 0.17), 0.10)           # cheeks
    s.bone((0.07, -0.96, 5.00), (0.46, -0.76, 5.17), 0.14, 0.12, 0.06)  # brow, angry
    s.ball((0, -0.98, 4.80), (0.17, 0.14, 0.13), 0.07)              # nose
    s.ball((0.10, -1.00, 4.76), (0.08, 0.08, 0.07), 0.04)
    s.box((0, -0.80, 4.62), (0.36, 0.20, 0.10), 0.07, 0.08)         # upper lip
    s.bone((0, -0.15, 4.75), (0, 0.05, 4.25), 0.42, 0.46, 0.15)     # neck
    s.ball((0.24, -1.02, 4.93), (0.14, 0.12, 0.085), 0.05, rot(0, -18, 0), cut=True)  # eye sockets
    b.add("Head", "skin", s.mesh(0.036, 680))
    for sx in (1, -1):
        eye = lathe([(0, -0.10), (0.07, -0.05), (0.08, 0.03), (0, 0.10)], 6)
        b.add("Head", "eye", turned(eye, at(sx * 0.225, -0.862, 4.915, rot(0, sx * 68, 0))), 80)
        ear = lock([(sx * 0.44, -0.32, 4.86), (sx * 0.72, -0.22, 4.98), (sx * 1.02, -0.02, 5.16)], 0.17, 4, 0.4, up=(0, 1, 0))
        b.add("Head", "skin", ear, 60)
        b.add("Head", "gold", turned(lathe([(0.10, -0.03), (0.13, 0), (0.10, 0.03)], 8), at(sx * 0.70, -0.22, 4.86, rot(0, 90, 0))), 30)
    # horns: his right one whole, his left one broken
    whole = curve([(-0.20, -0.52, 5.08), (-0.40, -0.78, 5.38), (-0.60, -0.94, 5.76), (-0.62, -0.88, 6.18), (-0.40, -0.66, 6.56)], 8)
    b.add("Head", "horn", tube(whole, [0.22, 0.215, 0.20, 0.18, 0.15, 0.115, 0.065, 0], 7), 35)
    b.add("Head", "gold", tube([whole[2], whole[3]], [0.24, 0.225], 7), 25)
    snapped = curve([(0.20, -0.52, 5.08), (0.40, -0.78, 5.38), (0.56, -0.91, 5.68)], 4)
    b.add("Head", "horn", tube(snapped, [0.22, 0.215, 0.20, 0.13], 7), 35)
    b.add("Head", "gold", tube([snapped[1], snapped[2]], [0.245, 0.235], 7), 25)
    # the mane: big locks, swept back and up, a few over the shoulders
    mid, locks = (0, -0.18, 4.95), []
    for a, up_, long, w, bend in (
            (0, 82, .80, .30, .5), (38, 66, .86, .30, .4), (-38, 66, .92, .30, .4),
            (72, 34, .92, .29, .2), (-72, 34, .92, .29, .2), (84, 0, .78, .26, -.1), (-84, 0, .78, .26, -.1),
            (0, 46, 1.25, .36, .1), (34, 28, 1.25, .34, 0), (-34, 28, 1.3, .34, 0), (0, 8, 1.35, .38, -.3),
            (46, -10, 1.1, .32, -.3), (-46, -10, 1.1, .32, -.3), (16, -30, 1.1, .34, -.3), (-18, -32, 1.05, .34, -.3)):
        a, e = math.radians(a), math.radians(up_)
        d = np.array((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
        p = np.array(mid) + d * 0.30
        back = np.array((0, 0.55, 0))
        locks.append(lock([p, p + d * long * .55 + back * .15, p + d * long + back * long * .55 + np.array((0, 0, bend * .5))], w, 3, 0.5, up=tuple(d + (0, .01, .3 if up_ < 60 else 0) if up_ < 60 else (0, -1, .2)), segs=4))
    b.add("Head", "mane", join(*locks), 40)
    cap = Soft(True)
    cap.ball((0, -0.10, 5.00), (0.55, 0.56, 0.47), 0.1)
    b.add("Head", "mane", cap.mesh(0.08, 90), 80)
    for sx in (1, -1):   # eyebrows
        b.add("Head", "mane", lock([(sx * 0.10, -1.03, 5.07), (sx * 0.36, -0.96, 5.22), (sx * 0.66, -0.72, 5.46)], 0.085, 3, 0.6), 50)

    s = Soft(True)
    s.box((0, -0.72, 4.42), (0.40, 0.30, 0.15), 0.11, 0.08)
    s.ball((0, -0.98, 4.38), (0.22, 0.12, 0.13), 0.08)
    s.bone((0.38, -0.60, 4.50), (0.40, -0.30, 4.72), 0.13, 0.12, 0.08)
    b.add("Jaw", "skin", s.mesh(0.05, 220))
    for sx in (1, -1):
        b.add("Jaw", "tusk", tube(curve([(sx * 0.27, -0.96, 4.46), (sx * 0.34, -1.10, 4.68), (sx * 0.33, -1.07, 5.0)], 4), [0.105, 0.10, 0.065, 0], 6), 50)
        b.add("Jaw", "tusk", tube([(sx * 0.10, -0.99, 4.48), (sx * 0.10, -1.02, 4.64)], [0.05, 0], 4), 50)
    beard = [lock([(x, -0.92, 4.34), (x * 1.2, -1.04, 4.10), (x * .9, -0.94, 3.80 + abs(x) * .7)], 0.13, 3, 0.6, up=(1, 0, 0)) for x in (-.24, 0, .24)]
    b.add("Jaw", "mane", join(*beard), 50)

    # ---- arms: thin at the elbow, huge below it
    for side, sx in (("Left", 1), ("Right", -1)):
        m = lambda p: ((p[0] - 0.08) * sx, p[1], p[2])
        s = Soft()
        s.ball(m((1.36, 0.05, 3.90)), (0.48, 0.50, 0.50), 0.1)
        s.bone(m((1.34, 0.05, 3.72)), m((1.32, 0.05, 2.74)), 0.38, 0.27, 0.12)
        s.ball(m((1.34, -0.16, 3.32)), (0.27, 0.24, 0.40), 0.07)
        s.ball(m((1.38, 0.24, 3.36)), (0.26, 0.22, 0.44), 0.07)
        b.add(side + "UpperArm", "skin", s.mesh(0.055, 230))
        s = Soft()
        s.ball(m((1.32, 0.05, 2.72)), (0.28, 0.30, 0.28), 0.1)
        s.ball(m((1.36, 0.02, 2.36)), (0.41, 0.43, 0.48), 0.14)
        s.bone(m((1.33, 0.03, 2.2)), m((1.32, 0.05, 1.56)), 0.36, 0.25, 0.14)
        s.ball(m((1.32, 0.30, 2.74)), (0.14, 0.18, 0.18), 0.08)
        b.add(side + "LowerArm", "skin", s.mesh(0.055, 220))
        if side == "Right":     # iron band with rivets on the club arm
            b.add("RightLowerArm", "iron", turned(lathe([(0.34, -0.19), (0.40, -0.16), (0.42, 0.0), (0.42, 0.16), (0.37, 0.19)], 10), at(-1.25, 0.04, 1.86)), 30)
            for i in range(5):
                a = math.radians(-160 + 40 * i)
                b.add("RightLowerArm", "gold", turned(lathe([(0.075, 0), (0.05, 0.05), (0, 0.065)], 6), at(-1.25 + 0.41 * math.cos(a), 0.04 + 0.41 * math.sin(a), 1.88, rot(0, 90, 0) if False else _outward(a))), 50)
        else:                   # rope on the free arm
            b.add("LeftLowerArm", "rope", turned(lathe([(0.27, -0.13), (0.36, -0.09), (0.31, 0.0), (0.37, 0.08), (0.28, 0.13)], 9), at(1.25, 0.04, 1.84, rot(4, 5, 0))), 40)

    # right fist closed round the handle, which runs front to back through (0, 0) of the hand
    hx, hy, hz = -HAND[0], HAND[1], HAND[2]
    s = Soft()
    s.box((hx - 0.03, hy, hz + 0.10), (0.20, 0.30, 0.25), 0.10, 0.08)
    s.bone((hx, hy, hz + 0.2), (hx, hy, WRIST[2] + 0.04), 0.24, 0.25, 0.10)
    for i in range(4):
        y = hy - 0.24 + 0.16 * i
        r = 0.095
        s.bone((hx - 0.20, y, hz + 0.10), (hx - 0.18, y, hz - 0.15), r, r, 0.035)
        s.bone((hx - 0.18, y, hz - 0.15), (hx + 0.12, y, hz - 0.20), r, r, 0.035)
        s.bone((hx + 0.12, y, hz - 0.20), (hx + 0.19, y, hz - 0.02), r, r * .85, 0.035)
    s.bone((hx + 0.17, hy - 0.08, hz + 0.20), (hx + 0.24, hy - 0.30, hz + 0.0), 0.11, 0.095, 0.05)
    b.add("RightHand", "skin", s.mesh(0.04, 330))

    # left hand: a half open claw
    hx = HAND[0]
    s = Soft()
    s.box((hx, hy, hz + 0.02), (0.17, 0.30, 0.24), 0.10, 0.08)
    s.bone((hx, hy, hz + 0.15), (hx, hy, WRIST[2] + 0.04), 0.23, 0.25, 0.10)
    tips = []
    for i in range(4):
        y = hy - 0.24 + 0.16 * i
        sp = (y - hy) * 0.5
        a, m_, e = (hx + 0.03, y, hz - 0.18), (hx + 0.12, y + sp * .6, hz - 0.46), (hx - 0.04, y + sp, hz - 0.68)
        s.bone(a, m_, 0.10, 0.092, 0.05)
        s.bone(m_, e, 0.092, 0.075, 0.03)
        tips.append((e, (e[0] - 0.13, e[1] + sp * .3, e[2] - 0.20)))
    a, m_, e = (hx - 0.08, hy - 0.26, hz + 0.06), (hx - 0.16, hy - 0.46, hz - 0.14), (hx - 0.26, hy - 0.50, hz - 0.34)
    s.bone(a, m_, 0.12, 0.10, 0.06)
    s.bone(m_, e, 0.10, 0.08, 0.03)
    tips.append((e, (e[0] - 0.12, e[1] + 0.02, e[2] - 0.18)))
    b.add("LeftHand", "skin", s.mesh(0.042, 340))
    for p, q in tips:
        b.add("LeftHand", "claw", tube([p, q], [0.07, 0], 5), 60)

    # ---- legs: short and set wide
    for side, sx in (("Left", 1), ("Right", -1)):
        m = lambda p: (p[0] * sx, p[1], p[2])
        s = Soft()
        s.ball(m((0.57, 0.0, 1.80)), (0.45, 0.48, 0.42), 0.1)
        s.bone(m((0.57, -0.02, 1.7)), m((0.55, 0, 1.08)), 0.42, 0.28, 0.12)
        s.ball(m((0.60, -0.20, 1.46)), (0.28, 0.24, 0.36), 0.08)
        b.add(side + "UpperLeg", "skin", s.mesh(0.06, 170))
        s = Soft()
        s.ball(m((0.55, -0.10, 1.08)), (0.27, 0.26, 0.24), 0.08)
        s.bone(m((0.55, 0.0, 1.0)), m((0.55, 0.0, 0.30)), 0.27, 0.23, 0.10)
        s.ball(m((0.57, 0.14, 0.78)), (0.28, 0.27, 0.32), 0.09)
        b.add(side + "LowerLeg", "skin", s.mesh(0.055, 160))
        ridges = [(0.27, 0.31), (0.32, 0.36), (0.30, 0.44), (0.335, 0.50), (0.31, 0.58), (0.345, 0.64), (0.29, 0.72)]
        b.add(side + "LowerLeg", "wrap", turned(lathe(ridges, 8), at(sx * 0.55, 0.05, 0, rot(3 * sx, 4, 0))), 35)
        s = Soft()
        s.box(m((0.56, -0.16, 0.13)), (0.27, 0.42, 0.14), 0.12, 0.08)
        s.bone(m((0.55, 0.0, 0.28)), m((0.55, 0.05, 0.15)), 0.24, 0.24, 0.10)
        claws = []
        for x in (-0.19, 0.0, 0.19):
            p = (0.56 + x * 1.1, -0.56 - 0.05 * (x == 0), 0.12)
            s.bone(m((0.56 + x, -0.34, 0.15)), m(p), 0.125, 0.11, 0.04)
            claws.append(tube([m((p[0], p[1] - 0.03, 0.13)), m((p[0] + x * .1, p[1] - 0.24, 0.05))], [0.075, 0], 5))
        s.box((sx * 0.55, 0, -0.5), (2, 2, 0.51), 0.01, 0.02, cut=True)
        b.add(side + "Foot", "skin", s.mesh(0.05, 200))
        b.add(side + "Foot", "claw", join(*claws), 60)

    club(b)

    b.joint("Root", "HumanoidRootPart", "LowerTorso", (0, 0, 2.0))
    b.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    b.joint("Neck", "UpperTorso", "Head", NECK)
    b.joint("Jaw", "Head", "Jaw", JAW)
    b.joint("Flap", "LowerTorso", "Flap", (0, -0.78, 2.2))
    for side, f in (("Right", flip), ("Left", lambda p: p)):
        for name, up, low, p in (("Shoulder", "UpperTorso", "UpperArm", SHOULDER), ("Elbow", "UpperArm", "LowerArm", ELBOW), ("Wrist", "LowerArm", "Hand", WRIST),
                                 ("Hip", "LowerTorso", "UpperLeg", HIP), ("Knee", "UpperLeg", "LowerLeg", KNEE), ("Ankle", "LowerLeg", "Foot", ANKLE)):
            b.joint(side + name, up if up.endswith("Torso") else side + up, side + low, f(p))
    b.joint("RightGrip", "RightHand", "Club", flip(HAND))
    return b


def _outward(a):
    """Turns +z to point away from the arm at this angle."""
    from mathutils import Vector
    return Vector((math.cos(a), math.sin(a), 0)).to_track_quat("Z", "Y").to_matrix().to_4x4()


CLUB = (-0.95, 4.1)     # how far it reaches behind and in front of the hand


def club(b):
    """Built upright, then laid along the grip: a drum of a fluted column on a timber haft."""
    m = at(-HAND[0], HAND[1], HAND[2], rot(90, 0, 0))
    put = lambda mat, shape, smooth=30: b.add("Club", mat, turned(shape, m), smooth)
    put("timber", lathe([(0.10, -0.86), (0.115, -0.4), (0.12, 0.4), (0.14, 1.45)], 8), 60)
    put("iron", lathe([(0.0, -0.98), (0.15, -0.95), (0.19, -0.86), (0.13, -0.76)], 8), 30)
    for z in (-0.5, 0.47):
        put("wrap", lathe([(0.125, -0.05), (0.155, -0.02), (0.155, 0.03), (0.125, 0.05)], 8 ), 40) if False else \
            put("wrap", turned(lathe([(0.13, -0.05), (0.16, -0.02), (0.16, 0.03), (0.13, 0.05)], 8), at(0, 0, z)), 40)
    # fluted drum: every second point pulled in
    n = 16
    verts, rings = [], []
    prof = [(0.36, 1.30, 0), (0.42, 1.36, 0), (0.42, 1.52, 0), (0.37, 1.58, 1), (0.42, 2.3, 1), (0.45, 3.02, 1), (0.52, 3.12, 0), (0.55, 3.24, 0), (0.55, 3.36, 0), (0.66, 3.50, 0)]
    for r, z, cut in prof:
        rings.append(list(range(len(verts), len(verts) + n)))
        for i in range(n):
            a = math.tau * i / n
            rr = r * (0.86 if cut and i % 2 else 1.0)
            verts.append((rr * math.cos(a), rr * math.sin(a), z))
    from shapes import _skin
    put("stone", (verts, _skin(rings)), 28)
    # the square top of the capital, one corner knocked off
    v, f = box((1.30, 1.30, 0.34), 0.05)
    v = [(x - max(0, x + y - 0.86) * .62, y - max(0, x + y - 0.86) * .62, z - max(0, x + y - .86) * .2) for x, y, z in v]
    put("stone", turned((v, f), at(0, 0, 3.66, rot(0, 0, 0))), 25)
    v, f = lathe([(0.52, -0.02), (0.44, 0.12), (0.18, 0.22), (0, 0.24)], 9, 0.3)
    v = [(x * (1 + .16 * math.sin(i * 2.7)), y * (1 + .16 * math.cos(i * 1.9)), z) for i, (x, y, z) in enumerate(v)]
    put("stone", turned((v, f), at(0.03, -0.02, 3.80)), 20)
    # iron bands with spikes
    for z, r in ((1.86, 0.45), (2.76, 0.50)):
        put("iron", turned(lathe([(r - .05, -0.13), (r + .01, -0.10), (r + .01, 0.10), (r - .05, 0.13)], 12), at(0, 0, z)), 30)
    for i in range(6):
        a = math.tau * i / 6
        put("iron", turned(lathe([(0.13, -0.03), (0, 0.32)], 5), at(0.45 * math.cos(a), 0.45 * math.sin(a), 1.86, _outward(a))), 30)
    # the swords of climbers who lost, broken off in the stone: hilts outward
    for i, (a, z, lean) in enumerate(((22, 2.86, -14), (96, 2.30, 18), (160, 2.94, -8))):
        a = math.radians(a)
        m2 = at(0.40 * math.cos(a), 0.40 * math.sin(a), z, _outward(a) @ rot(lean, 0, 35 * i))
        sword = lambda mat, shape, up, m3=None: put(mat, turned(shape, m2 @ at(0, 0, up, m3)), 30)
        sword("steel", box((0.22, 0.07, 0.50), 0, 1.0), 0.22)
        sword("gold", box((0.72, 0.15, 0.13), 0.03), 0.50)
        sword(("gripa", "gripb", "gripc")[i], lathe([(0.085, 0), (0.09, 0.50)], 6), 0.54)
        sword("gold", lathe([(0, 0), (0.13, 0.09), (0, 0.21)], 6), 1.02)


# ---------------------------------------------------------------- colour

def paint(c):
    P, N, x, y, z = c.P, c.N, np.abs(c.x), c.y, c.z
    out = np.zeros_like(P)
    top = np.clip(N[:, 2], -1, 1)
    grain, cloud = noise(P, 9, 1), noise(P, 2.2, 2)

    skin = mix(SKIN, WARM, ramp(-N[:, 1] * .6 + top * .5, 0.1, 1.0) * .55)
    skin = mix(skin, DEEP, ramp(N[:, 1], 0.1, 1.0) * .45 + ramp(-top, 0.2, 1) * .35)
    skin = mix(skin, DEEP, ramp(cloud, .55, .75) * .22)
    skin = mix(skin, WARM, ramp(3.2 - np.hypot(x, z - 3.0) * 3, 1.0, 3) * ramp(-N[:, 1], .2, .8) * c.on("UpperTorso") * .5)
    # soot climbs the arms and shins, with a ragged edge
    arm = c.on("LeftLowerArm", "RightLowerArm", "LeftHand", "RightHand")
    ragged = (noise(P * (1, 1, .35), 5, 4) - .5) * .7
    soot = ramp(-(z + ragged), -2.55, -2.15) * arm
    leg = c.on("LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot")
    soot = np.maximum(soot, ramp(-(z + ragged * .6), -0.85, -0.45) * leg)
    skin = mix(skin, mix(SOOT, SOOT_DEEP, ramp(-top + y * .4, -.3, .9)), soot * .95)
    # bone-white war paint: two claw strokes on the chest and shoulders, a band across the eyes
    torso, upper = c.on("UpperTorso"), c.on("LeftUpperArm", "RightUpperArm")
    rough = (noise(P, 14, 6) - .5) * .06
    stroke = np.zeros(len(P))
    for k in range(3):
        line = np.abs((z - 3.62 + .20 * k) + (c.x - .10) * .55 + rough) - (.055 - .012 * k) * np.clip(1.25 - np.abs(c.x + .52) * 1.7, 0, 1)
        stroke = np.maximum(stroke, ramp(-line, -.012, .012) * torso * (c.x < -.12) * (N[:, 1] < -.1))
    for k in range(2):
        line = np.abs(z - 3.42 + .22 * k + rough + y * .12) - .05
        stroke = np.maximum(stroke, ramp(-line, -.012, .012) * upper * (c.x < 0))
    face = c.on("Head", "Jaw")
    stroke = np.maximum(stroke, face * ramp(-(np.abs(x - .25 - (4.9 - z) * .1) - .06 + np.abs(rough)), -.01, .02) * (z < 4.86) * (z > 4.3) * (N[:, 1] < .2))
    skin = mix(skin, BONE, stroke * (.88 - .35 * ramp(grain, .5, .75)))
    skin = mix(skin, SOOT_DEEP, face * ramp(-np.sqrt(((x - .235) / .19) ** 2 + ((z - 4.93) / .13) ** 2), -1.15, -.85) * (y < -.6) * .85)
    skin = mix(skin, DEEP * .7, face * ramp(-np.abs(z - 4.555), -.05, -.015) * (y < -.45) * .7)

    def put(where, colour):
        out[where] = (colour[where] if colour.ndim == 2 else colour)
    put(c.mat("skin"), skin)
    put(c.mat("eye"), mix(rgb("FFB43A"), rgb("FFF3B8"), ramp(-N[:, 1], .3, .95)))
    streak = noise(P * (7, 1.2, 1.2), 3, 8)
    r = np.sqrt(x ** 2 + (y + .25) ** 2 + (z - 4.9) ** 2)
    mane = mix(MANE_DEEP, MANE, ramp(r, .45, .85) * .8 + ramp(top, -.3, .8) * .3)
    put(c.mat("mane"), mix(mane, MANE_DEEP, ramp(streak, .55, .7) * .4))
    horn_h = ramp(np.sqrt((x - .27) ** 2 + (y + .62) ** 2 + (z - 5.22) ** 2), .1, 1.0)
    rings = .5 + .5 * np.sin(np.sqrt((x - .27) ** 2 + (y + .62) ** 2 + (z - 5.22) ** 2) * 46)
    put(c.mat("horn"), mix(mix(HORN_DEEP, HORN, horn_h), HORN_DEEP, rings * .22 * (1 - horn_h)))
    put(c.mat("tusk"), mix(HORN, BONE, ramp(z, 4.5, 4.85)))
    put(c.mat("claw"), mix(HORN_DEEP, CLAW, ramp(noise(P, 5, 3), .2, .5)))
    put(c.mat("rope"), mix(ROPE, ROPE_DEEP, ramp(np.sin((np.arctan2(y, c.x) * 7 + z * 16) * 1.0), .35, .9) * .75 + ramp(grain, .5, .8) * .25))
    put(c.mat("wrap"), mix(ROPE, ROPE_DEEP, ramp(noise(P * (1, 1, 5), 4, 2), .45, .7) * .5 + .12))
    put(c.mat("paper"), mix(BONE, ROPE, ramp(z, 1.9, 1.5) * .4))
    lac = mix(NAVY, NAVY_LIGHT, ramp(top + (z - 3.7) * .25, .1, .9) * .75)
    put(c.mat("lacquer"), mix(lac, IRON, ramp(noise(P, 3, 9), .60, .68) * .8))
    put(c.mat("gold"), mix(GOLD, GOLD * .55, ramp(noise(P, 4, 5), .5, .8) * .6 + ramp(-top, .1, .9) * .35))
    put(c.mat("iron"), mix(mix(IRON, IRON_LIGHT, ramp(top, .0, 1) * .5 + c.edge * .5), rgb("7A4A32"), ramp(noise(P, 5, 7), .58, .72) * .5))
    hem = np.where(c.mat("flap"), z, z + .35)
    cloth = mix(CLOTH, CLOTH_DEEP, ramp(np.sin(x * 11 + y * 9 + cloud * 5), -.2, 1) * .5 + ramp(-hem, -1.5, -1.0) * .5)
    crest = c.mat("flap") * (np.abs(np.hypot(x, (z - 1.62)) - .20) < .035)
    crest = crest | (c.mat("flap") * (np.hypot(x, z - 1.62) < .085)) | (c.mat("flap") * (np.abs(x - .33) < .03))
    put(c.mat("cloth", "flap"), mix(cloth, GOLD, crest * .85))
    # the club lies along y in front of the hand
    put(c.mat("steel"), mix(rgb("9FB2BC"), rgb("E6EEF0"), c.edge))
    for m_, h in (("gripa", "34979F"), ("gripb", "8C2F3A"), ("gripc", "5B4B8A")):   # magic teal, sword wine, a violet nobody knows
        put(c.mat(m_), rgb(h))
    out_ = -(y - HAND[1])
    ringd = np.hypot(c.x + HAND[0], z - HAND[2])
    stone = mix(STONE, STONE_DEEP, ramp(noise(P, 3, 11), .45, .75) * .6 + ramp(-ringd, -.42, -.36) * .5 * (out_ < 3.05) + ramp(grain, .62, .8) * .3)
    stone = mix(stone, MOSS, ramp(noise(P, 2.4, 13) + top * .22, .66, .80) * .8)
    stone = mix(stone, rgb("7E4038"), ramp(noise(P, 3.5, 21) + (out_ - 3.4) * .5, .62, .85) * .0)
    put(c.mat("stone"), stone)
    put(c.mat("timber"), mix(TIMBER, TIMBER * .6, ramp(noise(P * (6, .7, 6), 3, 3), .4, .7) * .7))

    # painted light: warm occlusion, light edges, a little sky from above
    hard = c.mat("stone", "iron", "lacquer", "gold", "horn", "tusk", "timber")
    shade = np.clip(c.ao, 0, 1) ** 1.25
    tight = np.clip(c.tight, 0, 1)
    dark = mix(np.array([.36, .24, .32]), np.array([1., 1., 1.]), .18 + .82 * shade)
    dark *= mix(np.array([.55, .45, .52]), np.array([1., 1., 1.]), .25 + .75 * tight)
    glow = c.mat("eye")
    lit = out * np.where(glow[:, None], 1, dark)
    lit *= np.where(glow, 1, .93 + .13 * top)[:, None]
    lit = mix(lit, np.minimum(lit * 1.5 + .10, 1), c.edge * np.where(hard, .75, .28) * ~glow)
    return lit
