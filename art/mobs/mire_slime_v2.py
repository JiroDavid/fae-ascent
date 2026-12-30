"""The Mire Slime, built again (kind mire_slime_v2): a heap of standing swamp water that has been eating the road. A sagging
dome that pools at the rim, three lobes, a brow fold that lifts off a mouth, two sick-yellow eyes, the lantern it swallowed
for a heart, and what is left of others: a helmet, the bones of a great fish, dead branches.

    python3 art/mobs/pbr.py mire_slime_v2 [--fast]
    python3 art/mobs/clips_mire_slime_v2.py          rigs of both sizes and the clips

The gel parts are see-through in game (CLEAR, written into the rig). Blender space: x its left, -y front, z up, floor 0."""
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

from mob_kit import V, spike
from pbr import Creature, rgb
from shapes import Soft, box, curve, lathe, rot, tube, turned
import mire_slime as old

BODY, MAW, LANTERN = V(0, .1, .55), V(0, -.55, 2.55), V(.05, -.62, 1.42)
HELMET, BONES, BRANCH = V(-1.0, -.15, 3.0), V(1.9, -.7, 1.3), V(.55, .95, 2.7)
LOBES = {"LobeL": (V(1.3, .25, .8), (1.95, .35, .8), (1.02, 1.2, .82)),
         "LobeR": (V(-1.3, -.05, .7), (-1.95, -.2, .66), (.95, 1.08, .68)),
         "LobeBack": (V(.1, 1.1, .8), (.3, 1.85, .82), (1.4, 1.02, .82))}
EYES = ((.68, -2.08, 2.36, .36, .12, -26), (-.60, -2.10, 2.34, .29, .105, 28), (-1.08, -1.82, 2.66, .12, .065, 20))
# how see-through each part is in game
CLEAR = {"Body": .24, "LobeL": .2, "LobeR": .2, "LobeBack": .2, "Maw": .08, "Skirt": .06}

DEEP, GEL, RIM = rgb(10, 24, 20), rgb(34, 66, 46), rgb(132, 164, 100)
BONE, IRON, LAMP = rgb(214, 204, 168), rgb(104, 96, 84), rgb(255, 176, 70)


def body(c):
    f = Soft()
    f.ball((0, .2, 1.35), (1.98, 1.82, 1.45), .1)
    f.ball((-.42, .48, 2.45), (1.28, 1.16, 1.12), .55)
    f.ball((.62, .35, 2.35), (1.0, .95, .85), .45)
    f.ball((.12, .95, 2.95), (.66, .62, .52), .5)
    f.ball((0, -.75, .8), (1.7, 1.25, .75), .45)
    # the mouth: a long crooked fold torn across the front, deep enough to hold shadow
    f.ball((0, -1.9, 1.52), (1.34, 1.45, .50), .16, cut=True)
    f.ball((.72, -1.8, 1.74), (.72, 1.15, .36), .16, cut=True)
    f.ball((-.78, -1.78, 1.40), (.70, 1.15, .34), .16, cut=True)
    # the lower lip sags out in a heavy roll
    lip = ((-1.5, -1.12, 1.2), (-.8, -1.7, .92), (0, -1.86, .80), (.7, -1.76, .98), (1.48, -1.12, 1.42))
    for i in range(4):
        f.bone(lip[i], lip[i + 1], (.17, .23, .28, .2)[i], (.23, .28, .2, .15)[i], .22)
    # slow runs that hang down it and set
    for a, b, r in (((1.3, -.85, 2.3), (1.75, -1.1, .9), .15), ((-1.45, -.5, 2.45), (-1.9, -.85, 1.0), .17),
                    ((.5, 1.6, 2.6), (.75, 2.15, 1.3), .18), ((-.9, 1.3, 2.7), (-1.55, 1.7, 1.2), .15)):
        f.limb(a, b, r * .55, r, .3)
    # it heaps up lumpy and uneven behind, never one smooth shell
    f.ball((0, -1.52, .5), (1.05, .62, .46), .3)
    for x, y, z, r in ((.95, 1.35, 2.3, .5), (-.55, 1.55, 1.95, .58), (.15, 1.2, 3.35, .34), (-1.25, .75, 2.75, .4),
                       (1.45, .7, 1.9, .42), (-.2, 1.85, 1.15, .55), (-1.65, .15, 1.9, .36), (.45, -.1, 3.3, .34)):
        f.ball((x, y, z), r, .24)
    c.soft("Body", "gel", f, 3700, .055)
    # stumps of gel standing up out of the floor of the mouth, and splinters of bone stuck in it
    for x, y, z, h, r in ((-.85, -1.52, 1.05, .42, .11), (-.3, -1.74, .96, .26, .09), (.35, -1.74, .98, .50, .12),
                          (.95, -1.48, 1.18, .30, .09)):
        spike(c, "Body", "slick", ((x, y, z - .12), (x + .03, y - .06, z + h * .55), (x + .01, y - .03, z + h)), r)
    for x, y, z, h in ((-.6, -1.6, 1.0, .46), (.08, -1.8, .92, .36), (.68, -1.66, 1.05, .42), (-1.15, -1.32, 1.14, .3)):
        spike(c, "Body", "bone", ((x, y, z - .1), (x - .04, y - .1, z + h * .5), (x - .02, y - .06, z + h)), .075)


def maw(c):
    """The brow fold: the whole upper lip of the mouth and the eyes in it. It lifts to open."""
    f = Soft()
    brow = ((-1.55, -1.05, 1.92), (-1.0, -1.66, 2.34), (-.36, -1.86, 2.20), (0, -1.9, 2.08), (.4, -1.86, 2.24),
            (1.05, -1.64, 2.46), (1.55, -1.02, 2.14))
    thick = (.09, .34, .30, .28, .32, .36, .10)
    for i in range(6):
        f.bone(brow[i], brow[i + 1], thick[i], thick[i + 1], .22)
    # heavy ridges slanted down to the middle hood the eyes: a scowl
    f.bone((1.5, -1.6, 2.86), (.14, -2.06, 2.36), .13, .20, .14)
    f.bone((-1.42, -1.62, 2.80), (-.12, -2.08, 2.34), .12, .19, .14)
    f.bone((.5, -1.5, 2.8), (.3, -.3, 3.25), .28, .2, .3)
    f.ball((0, -1.1, 2.55), (1.35, .86, .58), .4)
    f.ball((.6, -1.45, 2.66), (.62, .55, .34), .25)
    f.ball((-.66, -1.45, 2.62), (.56, .52, .30), .25)
    for x, y, z, w, h, roll in EYES:
        f.ball((x, y - .2, z - .03), (w * 1.12, .34, h * 1.2), .08, turn=rot(0, roll, 0), cut=True)
    c.soft("Maw", "gel", f, 1500, .045)
    for x, y, z, h, r in ((-1.12, -1.6, 2.14, .42, .11), (-.55, -1.86, 2.02, .62, .13), (-.08, -1.94, 1.86, .30, .09),
                          (.42, -1.9, 2.02, .70, .14), (1.0, -1.66, 2.22, .40, .11), (1.34, -1.36, 2.08, .28, .08)):
        spike(c, "Maw", "slick", ((x, y + .04, z + .06), (x + .02, y - .03, z - h * .55), (x, y + .02, z - h)), r)
    for x, y, z, w, h, roll in EYES:
        v, faces = turned(lathe(((0, -1), (.72, -.7), (1, 0), (.72, .7), (0, 1)), 10), Matrix.Translation((x, y + .02, z - .03))
                          @ rot(0, roll, 0) @ Matrix.Diagonal((w * .86, .15, h * .66, 1)))
        c.mesh("Maw", "eye", (v, faces), 60)
        slit, sf = turned(lathe(((0, -1), (1, 0), (0, 1)), 6), Matrix.Translation((x, y - .135, z - .03)) @ rot(0, roll, 0)
                          @ Matrix.Diagonal((.034, .03, h * .6, 1)))
        c.mesh("Maw", "pupil", (slit, sf), 40)


def lobes(c):
    for name, (pivot, at, r) in LOBES.items():
        f = Soft()
        f.ball(at, r, .1)
        out = np.array((at[0], at[1], 0.0))
        out /= np.linalg.norm(out)
        f.ball((at[0] + out[0] * .45, at[1] + out[1] * .45, at[2] * .48), (r[0] * .72, r[1] * .72, r[2] * .5), .4)
        f.ball((at[0] - out[0] * .2, at[1] - out[1] * .2, at[2] + r[2] * .62), (r[0] * .55, r[1] * .55, r[2] * .5), .3)
        for k in range(7):
            a = k * 2.4 + len(name)
            h = .15 + .7 * ((k * .618) % 1)
            p = (at[0] + r[0] * math.sin(a) * (1 - h * h) ** .5 * .9, at[1] + r[1] * math.cos(a) * (1 - h * h) ** .5 * .9, at[2] + r[2] * h * .9)
            f.ball(p, .17 + .14 * ((k * .37) % 1), .2)
        f.limb((at[0], at[1], at[2] + r[2] * .5), (at[0] + out[0] * r[0] * 1.25, at[1] + out[1] * r[1] * 1.25, .12), .2, .34, .35)
        f.box((0, 0, -1.0), (6, 6, 1.02), .01, .08, cut=True)
        c.soft(name, "gel", f, 880, .055)


def skirt(c):
    f = Soft()
    f.ball((0, .1, .08), (2.75, 2.62, .46), .1)
    n = 24
    wob = lambda i: 1.0 + .11 * math.sin(i * math.tau / n * 3 + .7) + .08 * math.sin(i * math.tau / n * 7)
    edge = [(2.72 * wob(i) * math.sin(math.tau * i / n), .1 - 2.58 * wob(i) * math.cos(math.tau * i / n), .14) for i in range(n)]
    for i, p in enumerate(edge):
        f.bone(p, edge[(i + 1) % n], .2, .2, .26)
    # tongues of it that run ahead along the ground
    for a, far, r in ((.42, 3.55, .24), (1.5, 3.3, .34), (2.75, 3.45, .22), (3.9, 3.2, .3), (5.2, 3.6, .26), (5.95, 3.25, .2)):
        p = (far * math.sin(a), .06 - far * math.cos(a), .08)
        f.bone((p[0] * .65, p[1] * .65, .2), p, .3, .08, .3)
        f.ball(p, (r, r, .15), .18)
    for a, far in ((1.0, 2.0), (2.3, 2.1), (4.5, 2.05), (5.6, 1.9)):
        f.limb((far * .68 * math.sin(a), -far * .68 * math.cos(a), 1.35), (far * math.sin(a), -far * math.cos(a), .15), .14, .4, .45)
    f.box((0, 0, -.8), (5, 5, .8), .02, .05, cut=True)
    c.soft("Skirt", "gel", f, 2300, .055)


def puddle(c):
    """Hidden under the floor until it bursts."""
    f = Soft()
    z = -.5
    f.ball((0, 0, z), (2.9, 2.8, .14), .1)
    for a, far, r in ((0.3, 2.8, .85), (1.25, 3.1, .6), (2.2, 2.6, .95), (3.3, 3.0, .7), (4.2, 2.85, .9), (5.3, 3.2, .58)):
        f.ball((far * math.sin(a), -far * math.cos(a), z), (r, r, .12), .55)
    for a, far, r in ((0.8, 4.1, .28), (2.7, 4.0, .34), (4.8, 4.2, .24), (5.9, 3.85, .3)):
        f.ball((far * math.sin(a), -far * math.cos(a), z), (r, r, .10), .04)
    c.soft("Puddle", "gel", f, 800, .08)


def helmet(c):
    """A watchman's kettle hat, going under."""
    m = Matrix.Translation(HELMET) @ rot(14, -30, 0)
    for mat, shape in (("iron", lathe(((.96, -.04), (1.0, .02), (.66, .09), (.60, .12), (.56, .36), (.40, .56), (.18, .66), (0, .68)), 16)),
                       ("iron", lathe(((0, -.02), (.90, -.06), (.96, -.04)), 16)),
                       ("rust", lathe(((.615, .12), (.63, .15), (.60, .21)), 16))):
        c.mesh("Helmet", mat, turned(shape, m), 34)
    for p in (((0, -.62, .14), (0, -.56, .42), (0, -.28, .62), (0, 0, .70), (0, .3, .62), (0, .58, .38)),):
        v, f = tube(curve(p, 12), [.05] * 12, 5)
        c.mesh("Helmet", "rust", turned((v, f), m), 45)


def bones(c):
    """A great fish, head down, sliding round its flank."""
    spine = [Vector(p) for p in curve([(1.55, -1.88, .95), (2.3, -1.3, 1.5), (2.72, -.35, 1.98), (2.55, .65, 2.12), (2.0, 1.35, 2.0)], 11)]
    v, f = tube(spine, [.14 - .006 * i for i in range(11)], 5)
    c.mesh("Bones", "bone", (v, f), 45)
    for i in range(1, 10):
        p, d = spine[i], (spine[i + 1] - spine[i - 1]).normalized()
        out = Vector((p.x, p.y, 0)).normalized()
        long = .78 * math.sin(math.pi * (i + 1) / 12)
        for up in (1, -.85):
            tip = p + Vector((0, 0, up * long)) - out * (.22 * long) + d * (.28 * long)
            spike(c, "Bones", "bone", (tuple(p), tuple(p.lerp(tip, .55) + out * .2 * long), tuple(tip)), .065, 4, 4)
    head = spine[0]
    skull = Soft()
    d = (head - spine[1]).normalized()
    nose = head + d * .78
    skull.bone(tuple(head - d * .05), tuple(nose), .36, .10, .12)
    skull.ball(tuple(head + Vector((0, 0, .1))), .34, .2)
    eye = head + d * .2 + Vector((0, 0, .12))
    out = Vector((d.y, -d.x, 0)).normalized()
    for s in (1, -1):
        skull.ball(tuple(eye + out * .34 * s), .15, .03, cut=True)
    c.soft("Bones", "bone", skull, 260, .035, 40)
    for k in (-1, 1):
        spike(c, "Bones", "bone", (tuple(head + out * .12 * k + Vector((0, 0, -.2))), tuple(head + d * .5 + out * .2 * k + Vector((0, 0, -.34))),
                                   tuple(nose + out * .06 * k + Vector((0, 0, -.2)))), .08, 4, 4)
    fin = curve([tuple(spine[10]), (1.6, 1.7, 2.35), (1.3, 1.85, 2.85)], 5)
    spike(c, "Bones", "bone", [tuple(p) for p in fin], .08, 4, 5)
    spike(c, "Bones", "bone", (tuple(spine[10]), (1.55, 1.8, 1.85), (1.15, 2.1, 1.55)), .08, 4, 4)


def branch(c):
    def limb(pts, r0, r1, n=7):
        path = curve(pts, n)
        c.mesh("Branch", "wood", tube(path, [r0 + (r1 - r0) * i / (n - 1) for i in range(n)], 6), 45)
    limb([(.35, .7, 2.3), (.9, 1.15, 3.2), (1.0, 1.25, 3.85), (1.65, 1.55, 4.55)], .24, .05, 9)
    limb([(.95, 1.2, 3.5), (.45, 1.5, 4.05), (.5, 1.6, 4.5)], .10, .025)
    limb([(1.2, 1.35, 4.1), (1.85, 1.1, 4.25), (2.2, 1.2, 4.6)], .075, .02, 5)
    limb([(-.6, 1.1, 2.6), (-1.35, 1.7, 3.05), (-1.55, 2.15, 3.55)], .15, .03)
    limb([(-1.35, 1.7, 3.05), (-1.95, 1.75, 3.15)], .06, .015, 4)


def wheel(c):
    """Half a cart wheel, standing out of its back."""
    m = Matrix.Translation((-.45, 1.72, 2.2)) @ rot(0, 0, 14) @ rot(-22, 24, 0)
    rim = [(1.12 * math.cos(a), 0, 1.12 * math.sin(a)) for a in np.linspace(-.25, math.pi + .35, 11)]
    for pts, r, segs in [(rim, .11, 6)] + [([(0, 0, 0), (1.1 * math.cos(a), 0, 1.1 * math.sin(a))], .07, 5) for a in (.25, .95, 1.7, 2.45)]:
        v, f = tube([V(*p) for p in pts], [r] * len(pts), segs)
        c.mesh("Branch", "wood", turned((v, f), m), 45)
    v, f = tube([V(0, -.24, 0), V(0, .24, 0)], [.22, .22], 8)
    c.mesh("Branch", "rust", turned((v, f), m), 45)


def creature():
    for module in ("pbr", "__main__"):
        surfaces = getattr(sys.modules[module], "SURFACES", {})
        surfaces["gel"] = dict(rough=.14, metal=0, locks=(2.0, .9, .34, .05, .0, .0, 1), speck=.01)
        surfaces["lampglass"] = dict(rough=.12, metal=0, locks=None, speck=.01)
    c = Creature("MireSlimeV2", "mire_slime_v2", (0, 0, 1.3), (0, -1.0, 2.0))
    c.flinch = []
    for name, surface, colour in (("gel", "gel", GEL), ("slick", "gel", GEL), ("iron", "iron", IRON), ("rust", "iron", IRON),
                                  ("glass", "lampglass", LAMP), ("bone", "bone", BONE), ("wood", "wood", rgb(62, 46, 32)),
                                  ("eye", "eye", rgb(214, 232, 110)), ("pupil", "eye", rgb(12, 14, 4))):
        c.material(name, surface, colour)
    body(c)
    maw(c)
    lobes(c)
    skirt(c)
    puddle(c)
    helmet(c)
    bones(c)
    branch(c)
    wheel(c)
    was = old.LANTERN
    old.LANTERN = LANTERN
    old.lantern(c)
    old.LANTERN = was
    c.joint("Root", "HumanoidRootPart", "Puddle", V(0, 0, 0))
    c.joint("Skirt", "Puddle", "Skirt", V(0, 0, 0))
    c.joint("Body", "Skirt", "Body", BODY)
    c.joint("Core", "Body", "Lantern", LANTERN)
    c.joint("Maw", "Body", "Maw", MAW)
    for name, (pivot, _, _) in LOBES.items():
        c.joint(name, "Body", name, pivot)
    c.joint("Helmet", "Body", "Helmet", HELMET)
    c.joint("Bones", "LobeL", "Bones", BONES)
    c.joint("Branch", "Body", "Branch", BRANCH)
    c.flow = lambda pts, part, m: np.tile((0, .05, -1.0), (len(pts), 1))
    c.dense = {"Puddle": .5, "Maw": 1.3}
    c.paint = paint
    return c


def paint(c):
    x, y, z, N = c.x, c.y, c.z, c.N
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(colour, amount, only):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    gel = c.mat("gel", "slick")
    puddle, skirt = c.on("Puddle"), c.on("Skirt")
    big, mid, small = c.noise(c.P, .7, 41, 3), c.noise(c.P, 2.0, 17, 3), c.noise(c.P, 6.0, 8, 2)

    # swamp water: nearly black in the heart and low down, thinner and greener where it humps up and curves away
    lay(DEEP, ramp(big, .34, .60) * .9, gel)
    lay(rgb(6, 16, 14), ramp(1.4 - z, .0, 1.0) * .6, gel & ~puddle & ~skirt)
    lay(rgb(66, 104, 52), ramp(mid, .54, .76) * .5, gel)
    lay(rgb(52, 60, 26), ramp(c.noise(c.P, 1.3, 77, 3), .55, .72) * .65, gel)
    lay(RIM, ramp(z, 2.4, 3.5) * ramp(N[:, 2], .25, .95) * .6, gel & ~puddle)
    # streaks that ran down it
    s = c.noise(c.P * np.array((3.2, 3.2, .45)), 1.0, 23, 2)
    lay(rgb(110, 146, 92), ramp(s, .62, .74) * .5 * ramp(z, .4, 1.2), gel & ~puddle)
    lay(rgb(5, 14, 12), ramp(.42 - s, .0, .1) * .55, gel & ~puddle)
    # silt, leaf rot and road dirt, thick at the foot
    lay(rgb(58, 44, 24), ramp(.8 - z, 0, .65) * ramp(mid, .38, .62) * .85, gel & ~puddle)
    grit = ramp(c.noise(c.P, 9.0, 3, 2), .72, .8)
    lay(rgb(142, 126, 80), grit * ramp(1.2 - z, 0, .7) * .75, gel)
    # a wet bright edge where it pools
    out = np.hypot(x, y - .1) - (small - .5) * .5
    lay(rgb(122, 152, 90), ramp(out, 2.65, 3.1) * .7, skirt)
    # duckweed riding on its back and shoulders
    weed = ramp(c.noise(c.P, 5.5, 91, 2), .66, .70) * ramp(c.noise(c.P, 1.1, 19, 2), .48, .62) * ramp(N[:, 2], .35, .7)
    lay(rgb(142, 164, 52), weed, gel & ~puddle & ~c.on("Maw"))
    lay(rgb(188, 200, 92), weed * ramp(small, .55, .7), gel & ~puddle & ~c.on("Maw"))
    # bubbles caught under the skin
    cell = .5
    q = c.P / cell
    base = np.floor(q)
    jit = lambda k: np.mod(np.sin(base @ np.array((12.9898 + k, 78.233, 37.719 - k))) * 43758.5453, 1.0)
    centre = base + np.stack([.25 + .5 * jit(0), .25 + .5 * jit(3), .25 + .5 * jit(7)], -1)
    d = np.linalg.norm(q - centre, axis=-1) * cell
    r = .035 + .08 * jit(11) ** 2
    some = (jit(5) > .66) & gel
    lay(rgb(160, 196, 130), ramp(r - d, 0, .015) * .3 + ramp(.02 - np.abs(d - r), 0, .012) * .55, some)

    # the mouth: black inside, the lantern's heat on its throat, a pale slimy lip round it
    inner = gel & c.on("Body") & (y > -1.6) & (y < -.1) & ((x / 1.45) ** 2 + ((z - 1.5) / .72) ** 2 < 1.0)
    lay(rgb(3, 8, 6), np.ones(len(x)) * .9, inner)
    lamp = np.array(LANTERN)
    dist = np.linalg.norm(c.P - lamp, axis=-1)
    warm = ramp(1.5 - dist, 0, 1.0)
    lay(rgb(150, 96, 30), warm * .8, inner)
    c.glow[:] = np.asarray(rgb(190, 108, 30))[None] * (inner * warm ** 1.6 * .6)[:, None]
    lay(rgb(178, 196, 132), np.ones(len(x)) * .9, c.mat("slick"))
    lay(rgb(232, 236, 190), c.tip * .8, c.mat("slick"))

    # sockets sunk in shadow, so the eyes burn out of them
    for ex, ey, ez, w, h, roll in EYES:
        e = np.sqrt(((x - ex) / (w * 1.7)) ** 2 + ((z - ez + .02) / (h * 1.9)) ** 2)
        lay(rgb(4, 10, 8), ramp(1.25 - e, 0, .4) * .95, c.mat("gel") & c.on("Maw") & (y < -1.6))
    eye = c.mat("eye")
    lay(rgb(222, 240, 96), np.ones(len(x)), eye)
    core = np.zeros(len(x))
    for ex, ey, ez, w, h, roll in EYES:
        core = np.maximum(core, ramp(1.0 - np.sqrt(((x - ex) / (w * .8)) ** 2 + ((z - ez + .03) / (h * .7)) ** 2), 0, .9))
    lay(rgb(255, 255, 214), core, eye)
    lay(rgb(150, 160, 30), (1 - ramp(core, 0, .3)) * .8, eye)
    c.glow[eye] = (np.asarray(rgb(196, 236, 70))[None] * (.6 + .4 * core)[:, None])[eye]
    pupil = c.mat("pupil")
    lay(rgb(10, 12, 2), np.ones(len(x)), pupil)
    c.glow[pupil] = 0

    glass = c.mat("glass")
    flame = ramp(.38 - np.hypot(np.hypot(x - lamp[0], y - lamp[1]) * .55, z - lamp[2] + .12), 0, .28)
    lay(rgb(230, 118, 26), np.ones(len(x)), glass)
    lay(rgb(255, 238, 170), flame, glass)
    c.glow[glass] = (np.asarray(rgb(255, 160, 48))[None] * (.55 + .45 * flame)[:, None])[glass]

    iron, rust = c.mat("iron"), c.mat("rust")
    lay(rgb(128, 72, 34), ramp(mid, .42, .66) * .85, iron)
    lay(rgb(168, 164, 148), ramp(small, .62, .76) * .55, iron)
    lay(rgb(132, 76, 36), np.ones(len(x)) * .8, rust)
    lay(rgb(46, 70, 38), ramp(c.noise(c.P, 3.5, 55, 2), .56, .70) * .7, iron | rust)
    c.metal[:] = np.minimum(c.metal, .3)
    bone = c.mat("bone")
    lay(rgb(128, 110, 70), ramp(mid, .45, .68) * .75, bone)
    lay(rgb(68, 82, 40), ramp(c.noise(c.P, 3.0, 63, 2), .58, .72) * .7, bone)
    lay(rgb(234, 228, 196), c.tip * .5, bone)
    lay(rgb(52, 74, 32), ramp(c.noise(c.P, 4.0, 29, 2), .55, .68) * .7, c.mat("wood"))

    c.rough[gel] = (.10 + .1 * ramp(big, .4, .7))[gel]
    c.rough[gel & (z < .5) & (mid > .56)] = .45
    c.rough[weed > .5] = .7
    c.rough[puddle] = .24
    c.rough[glass | eye] = .1
    c.ao[gel] = .55 + .45 * c.ao[gel]
    c.tight[gel] = .5 + .5 * c.tight[gel]


CLOSE = (("face", (0, -1.9, 1.9), 15, 4, 3.8), ("swallowed", (1.6, 0, 2.4), 65, 14, 4.6))
POSES = {"standing": {}}
