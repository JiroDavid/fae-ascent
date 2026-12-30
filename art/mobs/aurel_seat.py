"""The empty seat beside Aurel (docs/combat/CREATURES.md 13): a worn stone chair with a shell at its head and the lines
the tide has left on it. A prop of its own, one mesh and its own maps, no rig.

    python3 art/mobs/pbr.py aurel_seat

Blender space: -y is its front, the floor at 0."""
import math
import random
import sys

import numpy as np
from mathutils import Vector

import parts_kit as K
from aurel import LINES, SEAMS, barnacle, hook, line, near_lines, ramp, salt_mask, stem, SALT
from pbr import Creature, rgb

STONE = rgb(104, 106, 104)


def block(c, centre, half, seed, round_=.09, lean=0.0, mat="stone"):
    """A dressed stone the water has had for a long time: chamfered, a little out of true, its top edge worn."""
    rnd = random.Random(seed)
    cx, cy, cz = centre
    hx, hy, hz = half
    path, secs = [], []
    for t, k in ((-1, .93), (-.86, 1.0), (.82, .99), (.95, .95), (1.0, .86)):
        path.append(Vector((cx, cy + lean * (t + 1) / 2, cz + hz * t)))
        ring = K.rect(2 * hx * k, 2 * hy * k, round_)
        secs.append([(x + rnd.uniform(-.02, .02), y + rnd.uniform(-.02, .02)) for x, y in ring])
    c.mesh("Seat", mat, K.loft(path, secs, up=(0, 1, 0)), 30)


def chair(c):
    block(c, (0, 0, .22), (1.75, 1.45, .22), 1, .14)
    block(c, (0, .10, .60), (1.45, 1.18, .18), 2, .11)
    block(c, (0, .14, 1.38), (1.02, .86, .64), 3)
    block(c, (0, .06, 2.16), (1.30, 1.04, .17), 4, .12)
    for sx in (1, -1):
        block(c, (sx * 1.12, .06, 2.66), (.20, .84, .36), 5 + sx, .07)
        block(c, (sx * 1.12, -.02, 3.14), (.27, .98, .13), 9 + sx, .08)
        block(c, (sx * .98, .96, 3.9), (.19, .26, 1.60), 13 + sx, .07, .12)
        c.mesh("Seat", "stone", K.loft([Vector((sx * .98, 1.08, z)) for z in (5.45, 5.66, 5.90)], [K.rect(.40, .48, .08), K.rect(.30, .36, .08), K.rect(.07, .08, .02)], up=(0, 1, 0)), 30)
    block(c, (0, 1.04, 4.0), (.82, .16, 1.70), 20, .06, .12)
    # the shell: a scallop whose ribs spread from a hinge, standing proud of the head of the back
    hub = Vector((0, 1.04, 5.10))
    for i in range(9):
        a = math.radians(-78 + 19.5 * i)
        way = Vector((math.sin(a), 0, math.cos(a)))
        reach = 1.30 - .12 * (i % 2) * 0 - .14 * (abs(i - 4) / 4)
        pts = [hub + way * (reach * t) + Vector((0, -.02 - .10 * math.sin(t * 2.6), 0)) for t in (.06, .45, .80, 1.0)]
        c.mesh("Seat", "stone", K.taper(pts, [.05, .11, .165, .10], K.circle(6), up=(0, -1, 0), tip=False), 45)
    for sx in (1, -1):
        block(c, (sx * .26, .99, 5.08), (.22, .11, .10), 30 + sx, .03)
    for k, (z, y) in enumerate(((2.33, -.99), (1.55, -.73), (2.95, .93))):
        half = 1.30 if k == 0 else 1.02 if k == 1 else .80
        line("stone", [(-half + 2 * half * t / 24, y + .12 * max(0, z - 2.3), z + math.sin(t * .9 + k) * .018) for t in range(25)], .030, -.020, "groove")
    for k, z in enumerate((3.55, 3.78)):
        line("stone", [(-.80 + 1.6 * t / 24, .885 + .12 * (z - 2.3) / 3.4, z + math.sin(t * .7 + k * 2) * .025) for t in range(25)], .024, -.016, "groove")


def life(c):
    rnd = random.Random(12)
    for centre, spread, n in (((-1.45, -1.0, .45), .35, 8), ((1.25, -.9, 2.34), .16, 3), ((-.95, .75, 2.9), .22, 6), ((1.55, .4, .45), .28, 5)):
        for _ in range(n):
            p = Vector(centre) + Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread) * .5, rnd.uniform(-.04, .06)))
            barnacle(c, "Seat", tuple(p), (rnd.uniform(-.4, .4), -.5, 1), rnd.uniform(.035, .085), 5)
    for i, pts in enumerate(([(-1.05, .95, 1.0), (-1.45, .9, 1.7), (-1.55, .95, 2.45)], [(-1.30, .92, 1.45), (-1.75, .8, 1.85), (-1.80, .75, 2.30)])):
        stem(c, "Seat", pts, .085 - .02 * i, 5, 6)
    SEAMS.append(((-1.3, .8, 1.6), .8))


def paint(c):
    P, N = c.P.astype(float), c.N
    z = P[:, 2]
    stone, coral = c.mat("stone"), c.mat("coral")
    on, _ = near_lines(P, {"stone": stone}, ("groove",))
    n1, n2, n3 = c.noise(P, 1.3, 31, 3), c.noise(P, 4.0, 5, 3), c.noise(P, 11.0, 61, 2)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a
    lay(rgb(72, 80, 82), ramp(n1, .45, .66) * .8, stone)
    lay(rgb(132, 128, 116), ramp(n2, .52, .72) * .55, stone)
    lay(rgb(60, 62, 60), ramp(n3, .62, .76) * .6, stone)
    # what the water has left: green below the line, a pale crust at it
    edge = z + (n2 - .5) * .35
    lay(rgb(34, 58, 52), ramp(edge, 2.3, 1.9) * .55 + ramp(edge, 1.0, .5) * .25, stone)
    for level, a in ((2.33, .75), (1.55, .45), (3.55, .3), (3.78, .2)):
        lay(rgb(170, 170, 156), np.exp(-((z - level - (n2 - .5) * .12) / .035) ** 2) * a * ramp(n3, .3, .6), stone)
    lay(rgb(30, 38, 40), on["groove"] * .8, stone)
    lay(rgb(36, 40, 42), ramp(c.ao, .9, .35) * .6)
    lay(rgb(150, 146, 134), ramp(N[:, 2], .75, .95) * ramp(z, 2.4, 3.2) * .25, stone)
    lay(rgb(120, 132, 126), np.ones(len(z)) * .35, coral)
    lay(rgb(188, 178, 160), ramp(n3, .5, .7) * .6, coral)
    salt = salt_mask(P)
    lay(SALT, salt * .5)
    c.rough[:] = c.rough * (1 - salt) + .92 * salt
    c.wet[:] = np.maximum(ramp(edge, 2.2, 1.7), ramp(c.noise(P * np.array((5.0, 5.0, .4)), 1.0, 83, 3), .63, .74) * .7) * (1 - salt)


def creature():
    LINES.clear()
    SEAMS.clear()
    hook()
    host = sys.modules.get("__main__")
    if hasattr(host, "write_rig"):
        host.write_rig = lambda c, card_: None      # a prop: no rig file among the sources
    c = Creature("Aurel's seat", "aurel_seat", (0, 0, 2.2), (0, -1, 3))
    c.dense, c.flinch, c.blend = {}, [], []
    for name, surface, colour in (("stone", "coral", STONE), ("coral", "coral", rgb(92, 112, 112)), ("pearl", "pearl", STONE), ("cloth", "cloth", STONE), ("coat", "cloth", STONE),
                                  ("mail", "mailed", STONE), ("veil", "mailed", STONE), ("leather", "leather", STONE), ("steel", "steel", STONE), ("skin", "calm", STONE), ("hair", "hair", STONE), ("eye", "eye", STONE)):
        c.material(name, surface, colour)
    chair(c)
    life(c)
    c.paint = paint
    return c
