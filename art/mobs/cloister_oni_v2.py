"""Cloister Oni, built again: the gate guard who stayed when the cloister fell. He carries the cracked gate bell on his
left shoulder, has one horn left whole, a pale mane down his back, the temple's sacred rope round his hips and an iron
club as long as he is wide. Same part and joint names as cloister_oni.py, so clips and holders still fit.

    python3 art/mobs/pbr.py cloister_oni_v2              model, maps, FBX, rig (writes under cloister_oni_v2 only)
    python3 art/mobs/stage.py cloister_oni_v2 --only sheet,close
    python3 art/mobs/cloister_oni_v2_compare.py N        old and new side by side

Blender space: x his left, -y the front, z up, the floor at 0. Arms and legs are the left ones, the right mirrored."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

import parts_kit as K  # noqa: E402
from mob_kit import V, ball, spike, worn  # noqa: E402
from pbr import Creature, rgb  # noqa: E402
from shapes import Soft, lathe, sheet, tube, turned, at as placed, rot  # noqa: E402

SKIN, NAIL, IRON, HORN = rgb(104, 38, 34), rgb(34, 24, 22), rgb(70, 70, 76), rgb(196, 178, 142)
MANE, CLOTH, ROPE, PAPER = rgb(132, 124, 114), rgb(40, 46, 68), rgb(170, 144, 96), rgb(226, 220, 204)
BRONZE, WOOD, LEATHER, BEAD = rgb(98, 112, 86), rgb(56, 38, 28), rgb(52, 36, 28), rgb(72, 46, 30)
TOOTH, DARK, EMBER = rgb(218, 202, 164), rgb(8, 4, 4), rgb(255, 140, 30)

ROOT_AT, HIPS, WAIST, NECK = V(0, 0, 3.45), V(0, .12, 3.3), V(0, .15, 3.95), V(0, -.85, 6.0)
SH, EL, WR, FIST = V(2.05, -.05, 5.85), V(2.78, .12, 4.2), V(2.98, -.42, 2.68), V(3.02, -.58, 2.18)
HIP, KNEE, FOOT = V(.86, .16, 3.15), V(1.28, -.45, 1.82), V(1.36, -.02, 0)
GRIP = V(-3.02, -.58, 2.18)
CLUB_WAY = V(-.10, .87, -.34).normalized()
CLUB_TIP = GRIP + CLUB_WAY * 3.9
BELL_AT, BELL_TURN = V(2.15, .32, 7.22), (-16, 32, 0)


def torso(c):
    f = Soft(mirror=True)
    f.ball((0, -.25, 5.3), (1.5, 1.05, 1.1), .1)               # rib cage, a barrel
    f.ball((0, .55, 6.05), (1.7, 1.08, 1.02), .4)               # the hump of his back
    f.ball((.72, -.92, 5.38), (.86, .46, .54), .12)            # chest, two slabs
    f.ball((1.2, .2, 6.45), (1.02, .8, .66), .4)               # neck into shoulder, no neck to speak of
    f.ball((1.95, -.05, 6.0), (.9, .9, .84), .25)           # shoulder
    f.ball((0, -.45, 4.42), (1.02, .88, .8), .3)               # belly
    f.ball((0, .1, 3.98), (.86, .74, .55), .35)
    f.limb((0, -.35, 5.95), (0, -1.0, 6.12), .66, .52, .35)    # the head comes out in front, not on top
    f.limb((0, -1.5, 5.55), (0, -1.45, 4.55), .04, .04, .18, cut=True)
    f.limb((0, -1.62, 4.95), (1.2, -1.28, 5.02), .06, .03, .2, cut=True)
    f.limb((0, 1.62, 6.5), (0, 1.0, 4.2), .1, .1, .25, cut=True)
    c.soft("Chest", "skin", f, 1120, .075)


def mane(c):
    """One matted mass in heavy tongues, not strands: round the back of the skull, down past the jaw and over the hump."""
    f = Soft(mirror=True)
    f.ball((.0, -.62, 6.92), (.86, .56, .46), .2)
    f.ball((.55, -.9, 6.42), (.42, .42, .55), .2)
    for a, b, d, r in (((0, -.6, 7.0), (0, .7, 7.32), (0, 1.78, 5.8), .5), ((.4, -.65, 6.85), (.95, .5, 7.1), (1.3, 1.52, 5.7), .42),
                       ((.25, .25, 6.85), (.45, 1.5, 6.5), (.45, 1.84, 4.75), .38), ((0, .5, 6.8), (0, 1.65, 6.3), (0, 1.86, 4.2), .36),
                       ((.62, -.85, 6.7), (1.35, -.45, 6.85), (1.95, .1, 6.3), .34), ((.66, -1.0, 6.6), (1.1, -.9, 6.1), (1.2, -.95, 5.5), .2),
                       ((.55, -.6, 6.6), (1.05, -.1, 5.9), (.98, .2, 5.2), .25)):
        f.limb(a, b, r, r * .72, .12)
        f.limb(b, d, r * .72, .07, .08)
    c.soft("Chest", "mane", f, 950, .055, 40)


def head(c):
    """A skull first: a brow shelf, deep sockets under it, high cheekbones, the jaw dropped and thrust out."""
    f = Soft(mirror=True)
    f.ball((0, -1.3, 6.45), (.66, .66, .6), .1)                                   # cranium
    f.limb((0, -1.94, 6.55), (.66, -1.70, 6.76), .2, .15, .1)                     # the brow shelf, rising outwards
    f.ball((.48, -1.74, 6.22), (.24, .3, .2), .08)                                # cheekbone
    f.ball((0, -1.95, 6.12), (.3, .26, .26), .1)                                  # muzzle
    f.ball((0, -2.04, 6.24), (.2, .15, .16), .06)                                 # nose, flat and broad
    f.ball((0, -1.7, 5.56), (.6, .52, .24), .06)                                  # lower jaw, held open
    f.limb((.58, -1.4, 6.0), (.34, -1.95, 5.56), .16, .14, .1)                    # jaw corner
    f.ball((0, -1.3, 5.82), (.4, .4, .3), .1)
    f.ball((.33, -1.99, 6.40), (.23, .28, .17), .045, cut=True)                   # the sockets
    f.limb((0, -2.3, 5.83), (.44, -2.02, 5.86), .17, .09, .04, cut=True)          # the mouth, a real gap
    f.ball((.09, -2.24, 6.2), (.055, .09, .07), .02, cut=True)                    # nostrils
    f.limb((.62, -1.12, 6.42), (1.14, -.82, 6.6), .15, .02, .08)                  # ears
    c.soft("Head", "skin", f, 1000, .035, 48)
    for s in (-1, 1):
        ball(c, "Head", "dark", (s * .32, -1.80, 6.40), .2)
        c.mesh("Head", "ember", tube([V(s * .24, -1.99, 6.37), V(s * .32, -2.01, 6.39), V(s * .42, -1.96, 6.44)], [.012, .055, .012], 6, .6), 60)
        # tusks up from the lower jaw, small teeth between
        c.mesh("Head", "tooth", K.tusk((s * .36, -2.08, 5.66), .62, .11, way=(s * .14, -.12, 1), lift=(0, 1, 0), curl=.2, sides=6), 40)
        for x, h in ((.08, .17), (.21, .13)):
            spike(c, "Head", "tooth", [V(s * x, -2.14, 5.72), V(s * x, -2.17, 5.72 + h)], .055, 4, 3, 1.0)
            spike(c, "Head", "tooth", [V(s * x, -2.13, 6.03), V(s * x, -2.16, 6.03 - h)], .05, 4, 3, 1.0)
    ball(c, "Head", "dark", (0, -1.82, 5.84), .26)
    # one horn whole and great, the other broken off short
    root = V(-.42, -1.62, 6.88)
    c.mesh("Head", "horn", K.horn([root, root + V(-.62, -.16, .36), root + V(-1.08, -.32, 1.05), root + V(-.82, -.6, 1.78)],
                                  .29, 0, 9, 12, ridges=5, depth=.09), 45)
    root = V(.42, -1.62, 6.88)
    c.mesh("Head", "horn", tube([root, root + V(.22, -.07, .18), root + V(.34, -.12, .34)], [.23, .2, .17], 8), 35)
    for k, (dx, dy, h) in enumerate(((0, 0, .2), (.1, .05, .1), (-.07, -.07, .08))):
        a = root + V(.34 + dx, -.12 + dy, .3)
        spike(c, "Head", "tooth", [a, a + V(.03, -.02, h)], .08, 4, 3, 1.0)


def bell(c):
    """The gate bell, cracked, roped to his left shoulder, mouth down and out."""
    n, stations = 18, ((.16, 1.0), (.5, .93), (.66, .72), (.72, .4), (.76, 0), (.84, -.3), (.98, -.52), (1.02, -.62))
    grid = []
    for k, (r, z) in enumerate(stations):
        row = []
        for i in range(n + 1):
            a = math.tau * i / n * .992 + .5
            bite = 0.0
            if k >= 4:
                # a wedge broken out of the lip
                off = abs((a % math.tau) - 4.5)
                bite = max(0, 1 - off / .75) * (.62 if i % 2 else .45)
            row.append((r * math.cos(a), r * math.sin(a), max(z, -.62 + bite)))
        grid.append(row)
    m = placed(*BELL_AT, m=rot(*[math.radians(v) for v in BELL_TURN]))
    put = lambda shape, mat, hard=40: c.mesh("Chest", mat, turned(shape, m), hard)
    put(sheet(grid, -.11), "bronze")
    put(lathe([(.2, .99), (.12, 1.06), (0, 1.08)], 9), "bronze")
    for z, r in ((.62, .715), (-.36, .90)):
        put(tube([V(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for i in range(n)], [.05] * n, 4, closed=True), "bronze")
    for i in range(8):
        a = math.tau * i / 8
        ball(c, "Chest", "bronze", tuple(placed_point(m, (.72 * math.cos(a), .72 * math.sin(a), .34))), .09)
    put(tube([V(.3 * math.cos(math.pi * i / 6), 0, 1.02 + .34 * math.sin(math.pi * i / 6)) for i in range(7)], [.11] * 7, 6), "bronze")
    # the rope that holds it: from the bell, across chest and back to under the right arm
    front = [V(1.75, -.45, 6.95), V(1.15, -1.05, 6.25), V(.1, -1.5, 5.25), V(-1.1, -1.12, 4.55), V(-1.55, -.2, 4.45)]
    back = [V(1.7, 1.0, 6.85), V(.9, 1.5, 6.1), V(-.3, 1.52, 5.2), V(-1.3, .9, 4.55), V(-1.55, -.2, 4.45)]
    for pts in (front, back):
        c.mesh("Chest", "rope", K.rope(pts, .15, 3, 4, 20, 3), 55)


def placed_point(m, p):
    from mathutils import Vector
    v = turned(([p], []), m)[0][0]
    return Vector(v)


def beads(c):
    """The guard's rosary, stones as big as a fist, one of them white."""
    n = 11
    for i in range(n):
        u = i / (n - 1)
        x = -1.42 + 2.84 * u
        sag = math.sin(math.pi * u)
        p = (x, -.92 - .72 * sag ** .6, 5.85 - 1.28 * sag)
        big = .3 if i == n // 2 else .21
        c.mesh("Chest", "paper" if i == 7 else "bead",
               turned(lathe([(0, -big), (big * .8, -big * .6), (big, 0), (big * .8, big * .6), (0, big)], 7), placed(*p)), 70)
    spike(c, "Chest", "rope", [V(0, -1.72, 4.55), V(.02, -1.78, 4.2), V(.05, -1.72, 3.9)], .16, 5, 4, .7)


def arm(c):
    """The left one. The forearm is the biggest thing on him."""
    up = Soft()
    up.ball(tuple(SH + V(.05, 0, -.05)), (.64, .68, .64), .1)
    up.limb(tuple(SH), tuple(EL), .55, .36, .18)
    up.ball(tuple(SH.lerp(EL, .5) + V(.05, -.14, 0)), (.44, .48, .68), .18)
    up.ball(tuple(SH.lerp(EL, .45) + V(.12, .2, 0)), (.38, .4, .7), .18)
    c.soft("LeftArm", "skin", up, 480, .06)
    fore = Soft()
    fore.ball(tuple(EL), .4, .1)
    fore.limb(tuple(EL), tuple(WR), .42, .34, .12)
    fore.ball(tuple(EL.lerp(WR, .5) + V(.05, -.04, 0)), (.6, .62, .74), .22)
    fist = FIST
    fore.ball(tuple(fist + V(0, .02, .08)), (.46, .52, .46), .16)
    for k in range(4):
        y = fist.y - .36 + .23 * k
        fore.limb((fist.x + .39, y, fist.z + .12), (fist.x + .35, y, fist.z - .34), .14, .13, .05)
        fore.limb((fist.x + .35, y, fist.z - .34), (fist.x - .14, y, fist.z - .42), .13, .11, .05)
    fore.limb((fist.x - .32, fist.y - .24, fist.z + .14), (fist.x - .2, fist.y - .54, fist.z - .18), .19, .13, .08)
    c.soft("LeftForearm", "skin", fore, 640, .06)
    # a broken shackle of black iron, three links of chain hanging
    for a, b, r in ((.60, .90, .50),):
        c.mesh("LeftForearm", "iron", tube([EL.lerp(WR, a), EL.lerp(WR, b)], [r + .03, r - .04], 10), 30)
    for u in (.61, .89):
        c.mesh("LeftForearm", "iron", tube([EL.lerp(WR, u - .025), EL.lerp(WR, u + .025)], [.57 - .08 * (u > .7)] * 2, 10), 30)
    start = EL.lerp(WR, .75) + V(.5, 0, 0)
    for k in range(3):
        mid = start + V(.04, 0, -.14 - .26 * k)
        way = V(.11, 0, 0) if k % 2 else V(0, .11, 0)
        pts = [mid + way * math.cos(math.tau * i / 6) + V(0, 0, .18 * math.sin(math.tau * i / 6)) for i in range(6)]
        c.mesh("LeftForearm", "iron", tube(pts, [.04] * 6, 3, closed=True), 40)


def leg(c):
    th = Soft()
    th.limb(tuple(HIP), tuple(KNEE), .66, .44, .1)
    th.ball(tuple(HIP.lerp(KNEE, .4) + V(.06, -.06, 0)), (.64, .66, .76), .22)
    c.soft("LeftThigh", "skin", th, 360, .065)
    sh = Soft()
    ankle = V(1.36, .06, .44)
    sh.ball(tuple(KNEE), .44, .1)
    sh.limb(tuple(KNEE), tuple(ankle), .42, .28, .12)
    sh.ball(tuple(KNEE.lerp(ankle, .34) + V(.02, .16, 0)), (.48, .5, .6), .22)
    sh.ball((1.36, -.14, .28), (.48, .66, .3), .18)
    toes = ((1.06, -.84, .2), (1.42, -.94, .22), (1.76, -.72, .17))
    for x, y, r in toes:
        sh.limb((1.36 + (x - 1.36) * .5, -.22, .24), (x, y, r - .01), .23, r, .08)
    sh.box((1.36, -.2, -.5), (1.6, 1.6, .5), .02, .03, cut=True)
    c.soft("LeftShin", "skin", sh, 300, .06)
    for x, y, r in toes:
        c.mesh("LeftShin", "nail", K.tusk((x, y - r * .5, r * .95), .3, r * .55, way=(0, -1, -.35), lift=(0, 0, -1), curl=.3, sides=5), 40)
    for k, z in enumerate((.62, .82)):
        ring = [V(ankle.x + .33 * math.cos(math.tau * i / 9), ankle.y - .08 * k + .36 * math.sin(math.tau * i / 9), z + .02 * (i % 2)) for i in range(9)]
        c.mesh("LeftShin", "rope", tube(ring, [.1] * 9, 4, closed=True), 50)


def waist_ring(a, rx=1.08, ry=.98, z=3.7):
    """a: 0 in front, pi/2 at his left."""
    return V(rx * math.sin(a), .1 - ry * math.cos(a), z - .08 * math.cos(a))


def panel(c, part, mat, a0, a1, length, seed, cols=9, rows=6, out=0.0, flare=.36, torn=.22, thick=.09):
    rnd = random.Random(seed)
    hem = [length * (1 - torn * rnd.random() - (.18 if rnd.random() > .8 else 0)) for _ in range(cols)]
    grid = []
    for k in range(rows):
        u = k / (rows - 1)
        row = []
        for i in range(cols):
            a = a0 + (a1 - a0) * i / (cols - 1)
            fold = math.sin(i * 1.9 + seed) * .12 * u
            p = waist_ring(a, 1.08 + out + flare * u + fold, .98 + out + flare * u + fold, 3.66)
            row.append((p.x, p.y, p.z - hem[i] * u))
        grid.append(row)
    c.mesh(part, mat, sheet(grid, thick), 50)


def hips(c):
    f = Soft(mirror=True)
    f.ball((0, .14, 3.35), (.96, .76, .6), .1)
    f.ball((.6, .28, 3.18), (.58, .56, .5), .22)
    f.ball((0, .06, 3.85), (.82, .7, .5), .28)
    c.soft("Hips", "skin", f, 450, .075)
    # the sacred rope of the cloister: thick as his wrist, thickest in front, with its folded paper
    ring = [waist_ring(math.tau * i / 16, 1.17, 1.08, 3.74 + .05 * math.sin(i * 1.1)) for i in range(17)]
    c.mesh("Hips", "rope", K.rope(ring, .21, 3, 9, 38, 4), 55)
    for side in (-1, 1):
        front = [waist_ring(side * a, 1.3, 1.2, z) for a, z in ((1.0, 3.72), (.5, 3.55), (0, 3.5))]
        c.mesh("Hips", "rope", K.rope(front, .17, 3, 2.5, 11, 3), 55)
    for x in (-.72, .72):
        a = math.asin(max(-1, min(1, x / 1.3)))
        top = waist_ring(a, 1.38, 1.3, 3.5)
        pts = [top + V(dx * .5, -.02 * k, -.15 * k) for k, dx in enumerate((0, .2, -.06, .22, .0))]
        grid = [[tuple(p + V(-.085, 0, 0)) for p in pts], [tuple(p + V(.085, 0, 0)) for p in pts]]
        c.mesh("Hips", "paper", sheet(grid, -.05), 25)
    # the temple banner he wears in front, a plain dark cloth behind, strips at the sides
    panel(c, "SkirtFront", "cloth", -.62, .62, 2.5, 3, out=.1, flare=.22, torn=.14)
    panel(c, "SkirtFront", "cloth", -1.35, -.66, 1.35, 12, 5, 5, torn=.3)
    panel(c, "SkirtFront", "cloth", .66, 1.35, 1.55, 14, 5, 5, torn=.3)
    panel(c, "SkirtBack", "cloth", math.pi - 1.25, math.pi + 1.25, 2.2, 8, 11, 5, torn=.3)
    panel(c, "Hips", "leather", 1.42, math.pi - 1.3, .9, 5, 5, 4)
    panel(c, "Hips", "leather", math.pi + 1.3, math.tau - 1.42, .9, 6, 5, 4)


def club(c):
    d = CLUB_WAY
    side = d.cross(V(1, 0, 0)).normalized()
    other = d.cross(side)
    at = lambda s: GRIP + d * s
    stations = ((-.66, .1), (-.55, .2), (-.46, .15), (.66, .17), (1.0, .27), (1.7, .46), (2.6, .64), (3.6, .74), (3.9, .62), (3.98, .22))
    c.mesh("Club", "iron", tube([at(s) for s, _ in stations], [r for _, r in stations], 8), 24)
    for s0, s1 in ((-.38, -.1), (.0, .28), (.38, .6)):
        c.mesh("Club", "leather", tube([at(s0), at(s1)], [.21, .215], 8), 40)
    for s, r in ((1.05, .31), (3.66, .77)):
        c.mesh("Club", "bronze", tube([at(s - .09), at(s + .09)], [r, r + .012], 8), 24)
    for k, (s, turn) in enumerate(((1.85, 0), (2.45, .5), (3.05, 0), (3.55, .5))):
        r = float(np.interp(s, [p[0] for p in stations], [p[1] for p in stations]))
        for i in range(6):
            a = math.tau * (i + turn) / 6
            out = side * math.cos(a) + other * math.sin(a)
            p = at(s) + out * (r - .07)
            c.mesh("Club", "iron", tube([p, p + out * .2, p + out * .42], [.22, .16, 0], 4), 20)
    ring = [at(-.78) + side * .16 * math.cos(math.tau * i / 8) + d * .16 * math.sin(math.tau * i / 8) for i in range(8)]
    c.mesh("Club", "iron", tube(ring, [.05] * 8, 4, closed=True), 40)


def creature():
    for module in ("pbr", "__main__"):
        getattr(sys.modules[module], "SURFACES", {})["hide"] = dict(rough=.66, metal=0, locks=(34, .16, .05, .016, .05, .0, 1), speck=.03)
    c = Creature("CloisterOniV2", "cloister_oni_v2", tuple(ROOT_AT), (0, -1.9, 6.2))
    c.flinch = ["Waist", "Neck"]
    for name, surface, colour in (("skin", "hide", SKIN), ("nail", "horn", NAIL), ("iron", "iron", IRON), ("horn", "horn", HORN),
                                  ("mane", "mane", MANE), ("cloth", "cloth", CLOTH), ("rope", "cloth", ROPE), ("paper", "cloth", PAPER),
                                  ("bronze", "iron", BRONZE), ("wood", "wood", WOOD), ("leather", "leather", LEATHER), ("bead", "wood", BEAD),
                                  ("tooth", "bone", TOOTH), ("dark", "cloth", DARK), ("ember", "eye", EMBER)):
        c.material(name, surface, colour)
    torso(c)
    beads(c)
    bell(c)
    mane(c)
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
    c.dense = {"Head": 1.6}
    c.flow = lambda P, part, mat: np.tile((0, .55, -1.0) if mat == "mane" else (0, .45, -1.0), (len(P), 1))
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
    lay(rgb(58, 22, 26), ramp(n1, .42, .7) * .75, skin)
    lay(rgb(138, 60, 44), ramp(N[:, 2], .1, .9) * .5, skin)
    lay(rgb(44, 26, 32), ramp(1.9 - z, 0, 1.0), skin)                                   # black shins and feet
    lay(rgb(44, 24, 28), ramp(np.abs(x), 2.7, 3.2) * ramp(3.7 - z, 0, .8), skin)        # and black fists
    lay(rgb(150, 132, 122), ramp(n2, .6, .76) * ramp(N[:, 2], .3, .9) * .55, skin)      # the ash of the burnt cloister
    lay(rgb(30, 8, 10), ramp(1 - c.ao, .22, .62) * .9, skin)
    lay(rgb(190, 130, 108), ramp(c.noise(c.P * np.array((1, 1, 3.4)), 2.4, 44, 2), .74, .8) * .55, skin)
    head_ = skin & (c.P[:, 2] > 5.3) & (y < -1.5)
    lay(rgb(22, 6, 8), ramp(.34 - np.sqrt((np.abs(x) - .33) ** 2 + (z - 6.40) ** 2), 0, .12) * .9, head_)   # sockets
    lay(rgb(34, 8, 10), ramp(.16 - np.abs(z - 5.84), 0, .08) * ramp(.55 - np.abs(x), 0, .1), head_)          # mouth
    lay(rgb(168, 76, 52), ramp(z, 6.55, 6.8) * ramp(N[:, 1] * -1, .2, .8) * .5, head_)                       # the brow catches light

    mane_ = c.mat("mane")
    lay(rgb(104, 96, 92), ramp(n1, .4, .65) * .6, mane_)
    streak = c.noise(c.P * np.array((9, 2.2, 2.2)), 1.0, 57, 2)
    lay(rgb(58, 50, 50), ramp(.49 - streak, 0, .07) * .85, mane_)
    lay(rgb(196, 188, 172), edge * .3 + ramp(N[:, 2], .4, 1) * .3, mane_)
    lay(rgb(66, 58, 56), ramp(1 - c.ao, .2, .6) * .8, mane_)

    cloth = c.mat("cloth")
    lay(rgb(26, 28, 44), ramp(n1, .44, .68) * .7, cloth)
    front = cloth & (y < -.6) & (np.abs(x) < .9)
    # the sign of the gate: a pale ring with a bar through it, and two red bands under it
    r = np.sqrt(x ** 2 + ((z - 2.55) * 1.05) ** 2)
    sign = ramp(.085 - np.abs(r - .46), 0, .03)
    for k in range(3):
        a = math.tau * k / 3
        sign = np.maximum(sign, ramp(.15 - np.sqrt((x - .2 * math.sin(a)) ** 2 + (z - 2.55 - .2 * math.cos(a)) ** 2), 0, .03))
    lay(rgb(206, 196, 170), sign * (.75 + .25 * ramp(n2, .3, .6)), front)
    lay(rgb(128, 30, 24), ramp(.1 - np.abs(z - 1.72), 0, .04) + ramp(.05 - np.abs(z - 1.48), 0, .03), cloth)
    lay(rgb(64, 50, 40), ramp(2.0 - z + (n2 - .5) * 1.2, 0, .9) * .7, cloth)
    lay(rgb(130, 132, 150), edge * .35, cloth)

    rope = c.mat("rope")
    twist = .5 + .5 * np.sin((x + z * 1.7 - y) * 30)
    lay(rgb(96, 76, 48), twist * .45 + ramp(n1, .5, .7) * .4, rope)
    lay(rgb(224, 202, 150), edge * .45, rope)
    c.colour[rope] *= (.45 + .55 * ramp(c.ao, .3, .95))[rope, None]
    paper = c.mat("paper")
    lay(rgb(170, 156, 130), ramp(n2, .52, .72) * .7 + ramp(1 - c.ao, .3, .7) * .5, paper)

    bronze = c.mat("bronze")
    lay(rgb(56, 76, 66), ramp(n1, .4, .65) * .8, bronze)
    lay(rgb(128, 156, 124), ramp(n2, .55, .72) * .65, bronze)                           # verdigris
    lay(rgb(40, 34, 28), ramp(c.noise(c.P * np.array((1, 1, .25)), 5, 71, 2), .66, .74) * .6, bronze)
    lay(rgb(214, 178, 108), edge * (.5 + .5 * ramp(n2, .35, .65)), bronze)
    c.colour[bronze] *= (.55 + .45 * ramp(c.ao, .25, .9))[bronze, None]
    c.metal[bronze] = .7
    c.rough[bronze] = (.4 + .3 * ramp(n2, .4, .7))[bronze]

    iron = c.mat("iron")
    lay(rgb(36, 36, 42), ramp(n1, .4, .65) * .7, iron)
    lay(rgb(104, 58, 38), ramp(n2, .56, .74) * .6 + ramp(1 - c.ao, .3, .7) * .4, iron)
    lay(rgb(180, 178, 172), edge * (.5 + .5 * ramp(n2, .35, .65)), iron)
    c.metal[iron] = .55
    c.rough[iron] = (.42 + .25 * ramp(n2, .4, .7))[iron]

    bead = c.mat("bead")
    lay(rgb(38, 24, 18), ramp(1 - c.ao, .25, .65) * .8 + ramp(n1, .5, .7) * .4, bead)
    lay(rgb(160, 116, 74), ramp(N[:, 2], .5, 1) * .5, bead)

    horn = c.mat("horn")
    lay(rgb(96, 62, 44), ramp(7.25 - z, 0, .4), horn)
    lay(rgb(52, 30, 28), ramp(z, 7.85, 8.3) * .85, horn)
    lay(rgb(236, 222, 190), edge * .45, horn)
    lay(rgb(130, 100, 70), ramp(n2, .5, .7) * .5, c.mat("tooth"))
    ember = c.mat("ember")
    c.glow[ember] = np.asarray(EMBER)
    c.wet[:] = np.maximum(c.wet, skin * ramp(n2, .62, .8) * .18)


CLOSE = (("face", (0, -2.0, 6.35), 20, 2, 3.4), ("head, horns and bell", (.4, -1.0, 6.7), 38, 8, 5.8),
         ("back, mane and bell", (0, .8, 5.6), 160, 12, 6.6), ("banner and rope", (0, -1.0, 2.8), 0, 4, 4.6))
