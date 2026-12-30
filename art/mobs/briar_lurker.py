"""The Briar Spitter's new body (kind briar_lurker): a low walking thicket. A heavy bulb on three root legs, broad leaves
draped over it, one long neck stalk and a closed bud that opens in four plain leaves and spits a seed. Dark green, bark
brown and one dull red bud.

    python3 art/mobs/pbr.py briar_lurker [--fast]
    python3 art/mobs/stage.py briar_lurker [--round N]

Blender space: x its left, -y its front, z up, the floor at 0."""
import math

import numpy as np
from mathutils import Vector

import parts_kit as K
from pbr import Creature, rgb
from shapes import Soft

LEAF, DEEP, INNER = rgb(66, 104, 60), rgb(34, 60, 42), rgb(124, 154, 78)
BARK, DARK, PALE = rgb(122, 88, 56), rgb(52, 36, 28), rgb(176, 140, 94)
RED, ROSE = rgb(146, 46, 42), rgb(196, 92, 70)

MIDDLE = (0, .15, 1.95)
# hip, knee, the tip of the root on the floor
LEGS = {"Left": ((.66, -.42, 1.55), (1.55, -.98, 1.62), (1.90, -1.30, .06)),
        "Right": ((-.66, -.42, 1.55), (-1.55, -.98, 1.62), (-1.90, -1.30, .06)),
        "Back": ((0, .98, 1.55), (0, 1.90, 1.66), (0, 2.34, .06))}
NECK1, NECK2, NECK3, HEAD = (0, -.42, 2.66), (0, -.30, 3.62), (0, -.72, 4.42), (0, -1.40, 4.70)
WAY = Vector((0, -1.0, -.10)).normalized()          # where the bud points
UP = Vector((0, -.10, 1.0)).normalized()
SIDE = Vector((1, 0, 0))
# the four leaves of the bud: name -> from the middle of the bud outwards
LEAVES = {"LeafTop": UP, "LeafLeft": SIDE, "LeafBottom": -UP, "LeafRight": -SIDE}


def bulb_field():
    s = Soft(False)
    x, y, z = MIDDLE
    s.ball((x, y, z - .08), (.98, 1.04, .84), .2)
    for i in range(9):
        a = 2 * math.pi * (i + .5) / 9
        out = lambda r, h: (x + math.sin(a) * r, y + math.cos(a) * r * 1.05, z + h)
        s.limb(out(.38, .80), out(.93, .18), .12, .23, .12)
        s.limb(out(.93, .18), out(.56, -.66), .23, .14, .12)
    s.ball((0, -.22, z + .72), (.50, .50, .36), .3)                    # where the neck comes out
    return s


def bud_field():
    s = Soft(False)
    h = Vector(HEAD)
    s.ball(tuple(h + WAY * .52), .37, .1)
    s.limb(tuple(h + WAY * .2), tuple(h + WAY * .62), .24, .36, .2)
    s.limb(tuple(h + WAY * .62), tuple(h + WAY * 1.38), .34, .05, .18)
    return s


def leaf(c, part, mat, points, width, thick, up, teeth=0):
    c.mesh(part, mat, K.fur_clump(points, width, thick, 10, tuple(up), teeth), 62)


def creature():
    c = Creature("BriarLurker", "briar_lurker", (0, 0, 2.5), (0, -1.9, 4.7))
    c.flinch = ["Neck1", "Neck2"]
    for name, surface, colour in (("bulb", "moss", BARK), ("root", "wood", BARK), ("leaf", "leather", LEAF), ("stalk", "wood", DEEP),
                                  ("bud", "leather", RED), ("thorn", "horn", DARK)):
        c.material(name, surface, colour)
    c.soft("Body", "bulb", bulb_field(), 1100, .06)

    mid = Vector(MIDDLE)
    # broad leaves draped from the shoulders of the bulb, open at the front where the neck is
    for i, (a, long) in enumerate(((52, 1.0), (108, 1.12), (152, .92), (-52, 1.04), (-108, 1.14), (-152, .9))):
        a = math.radians(a)
        out = Vector((math.sin(a), -math.cos(a), 0))
        root = mid + out * .40 + Vector((0, 0, .82))
        bend = mid + out * 1.20 + Vector((0, 0, .76 + .06 * (i % 2)))
        tip = mid + out * (1.50 + .50 * long) + Vector((0, 0, -.12 - .34 * long))
        leaf(c, "Body", "leaf", [root, bend, tip], 1.02 * long, .09, (out * .5 + Vector((0, 0, 1))).normalized())
    # a few thick thorns between them
    for a, h, ln in ((0, .5, .55), (80, .55, .7), (-80, .55, .66), (180, .35, .8), (32, -.25, .42), (-32, -.25, .46), (130, -.1, .5), (-130, -.1, .5)):
        a = math.radians(a)
        out = Vector((math.sin(a), -math.cos(a), 0))
        base = mid + out * .92 + Vector((0, 0, h))
        c.mesh("Body", "thorn", K.horn([base, base + out * ln * .6 + Vector((0, 0, ln * .2)), base + out * ln * .8 + Vector((0, 0, ln * .7))], .14, 0, 6, 6, 1.0), 50)

    for side, (hip, knee, tip) in LEGS.items():
        hip, knee, tip = Vector(hip), Vector(knee), Vector(tip)
        upper, lower = f"Leg{side}Upper", f"Leg{side}Lower"
        if side == "Right":
            c.mirrors[upper], c.mirrors[lower] = "LegLeftUpper", "LegLeftLower"
            continue
        out = Vector((tip.x - hip.x, tip.y - hip.y, 0)).normalized()
        c.mesh(upper, "root", K.twisted_root([hip - out * .2, hip.lerp(knee, .55) + Vector((0, 0, .14)), knee], .40, .25, 3, .8, 3, 12, 8), 55)
        c.mesh(upper, "root", K.horn([knee - out * .12, knee, knee + out * .1], .30, .24, 8, 4, 1.0), 60)
        ankle = tip + Vector((0, 0, .34)) - out * .10
        c.mesh(lower, "root", K.twisted_root([knee, knee.lerp(ankle, .5) + out * .28, ankle], .29, .17, 3, 1.0, 5, 12, 8), 55)
        across = out.cross(Vector((0, 0, 1)))
        for turn, reach in ((-1, .46), (0, .62), (1, .50)):
            way = (out + across * turn * .85).normalized()
            end = tip + way * reach
            c.mesh(lower, "root", K.horn([ankle, tip.lerp(end, .45) + Vector((0, 0, .22)), Vector((end.x, end.y, .05))], .15, .03, 6, 6, 1.0), 55)
        at = knee + Vector((0, 0, .2))
        c.mesh(upper, "thorn", K.horn([at, at + Vector((0, 0, .26)) + out * .08, at + Vector((0, 0, .46)) + out * .24], .10, 0, 5, 5, 1.0), 50)

    # the stalk, thick at the foot, with a bend in it
    pts = [Vector(p) for p in (NECK1, NECK2, NECK3, HEAD)]
    bends = (Vector((0, .10, 0)), Vector((0, .02, .05)), Vector((0, -.04, .16)))
    girth = (.42, .29, .23, .19)
    for i, part in enumerate(("Neck1", "Neck2", "Neck3")):
        a, b = pts[i], pts[i + 1]
        start = a - (b - a).normalized() * .26
        # a knuckle over the joint, so that no bend opens it
        knot = girth[i] * 1.12
        c.mesh(part, "stalk", K.horn([a - UP * knot * .9, a, a + UP * knot * .9], knot * .5, knot * .5, 10, 5, 1.0), 70)
        c.mesh(part, "stalk", K.horn([a - SIDE * knot, a, a + SIDE * knot], knot * .55, knot * .55, 10, 5, 1.0), 70)
        c.mesh(part, "stalk", K.horn([start, a.lerp(b, .5) + bends[i], b], girth[i], girth[i + 1], 10, 7, 1.0), 60)
        for sx in (1, -1):
            p = a.lerp(b, .62 if sx > 0 else .38) + bends[i]
            c.mesh(part, "thorn", K.horn([p + SIDE * sx * girth[i] * .6, p + SIDE * sx * (girth[i] + .16), p + SIDE * sx * (girth[i] + .24) + Vector((0, 0, .18))], .07, 0, 5, 4, 1.0), 50)
    # one pair of leaves on the stalk
    for sx in (1, -1):
        p = Vector(NECK2) + Vector((0, 0, .02))
        leaf(c, "Neck2", "leaf", [p + SIDE * sx * .2, p + Vector((sx * .76, .16, .22)), p + Vector((sx * 1.32, .46, -.14))], .60, .07, (0, -.2, 1))

    h = Vector(HEAD)
    c.soft("Head", "bud", bud_field(), 340, .045)
    c.mesh("Head", "stalk", K.horn([h - WAY * .16, h + WAY * .08, h + WAY * .26], .22, .34, 10, 5, 1.0), 60)
    for name, r in LEAVES.items():
        leaf(c, name, "leaf", [h + WAY * .10 + r * .26, h + WAY * .66 + r * .60, h + WAY * 1.30 + r * .10], .92, .07, r)

    c.joint("Root", "HumanoidRootPart", "Body", MIDDLE)
    for side, (hip, knee, _) in LEGS.items():
        c.joint(f"Leg{side}Upper", "Body", f"Leg{side}Upper", hip)
        c.joint(f"Leg{side}Lower", f"Leg{side}Upper", f"Leg{side}Lower", knee)
    parent = "Body"
    for name, pivot in (("Neck1", NECK1), ("Neck2", NECK2), ("Neck3", NECK3), ("Head", HEAD)):
        c.joint(name, parent, name, pivot)
        parent = name
    for name, r in LEAVES.items():
        c.joint(name, "Head", name, tuple(h + WAY * .10 + r * .26))

    c.blend = [("Neck1", "Neck2", .2), ("Neck2", "Neck3", .2)]
    c.paint = paint
    return c


def paint(c):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1 = c.noise(P, 1.4, 11, 3)
    n2 = c.noise(P, 5.0, 13, 3)
    fine = c.noise(P, 13.0, 17, 2)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    bulb = c.mat("bulb")
    ang = np.arctan2(x, y - MIDDLE[1])
    groove = np.cos(ang * 9)          # 1 in the furrow between two ribs
    lay(DARK, ramp(groove + (n2 - .5) * .6, .45, .9) * .95, bulb)
    lay(PALE, ramp(-groove + (n2 - .5) * .6, .55, 1.0) * .6, bulb)
    bark = c.noise(P * np.array((7.0, 7.0, 1.4)), 1.0, 5, 2)
    lay(DARK, ramp(bark, .56, .70) * .5, bulb)
    lay(DEEP, ramp(z + (n1 - .5) * 1.1, 2.05, 2.55) * .95, bulb)
    lay(LEAF, ramp(z + (n2 - .5) * .9, 2.55, 2.9) * ramp(n1, .4, .62), bulb)
    lay(DARK, ramp(-(z + (n1 - .5) * .6), -1.35, -.95) * .7, bulb)

    root = c.mat("root")
    grain = c.noise(P * np.array((6.0, 6.0, 2.0)), 1.0, 9, 2)
    lay(DARK, ramp(grain, .55, .72) * .6, root)
    lay(PALE, ramp(n2, .62, .80) * .35, root)
    lay(DEEP, ramp(n1, .58, .72) * ramp(z, .7, 1.3) * .8, root)                    # moss on the upper legs
    lay(DARK, ramp(-(z + (n2 - .5) * .5), -.45, -.08) * .75, root)

    leaves = c.mat("leaf")
    lay(DEEP, ramp(n1, .45, .70) * .7, leaves)
    lay(INNER, c.tip * .9, leaves)
    lay(INNER, ramp(n2, .68, .82) * .25, leaves)
    # veins: fine lines that run out from the midrib
    mid = np.array(MIDDLE)
    radial = np.hypot(x - mid[0], y - mid[1])
    vein = np.abs(np.sin((radial * 1.0 + np.abs(ang * radial) * 1.2) * 11))
    lay(INNER, ramp(-vein, -.22, -.05) * .4, leaves & c.on("Body"))
    lay(DARK, ramp(fine, .74, .84) * .5, leaves)
    # the inside of the four leaves is the lighter green: it shows when the bud opens
    h, way = np.array(HEAD), np.array(WAY)
    rel = P - h
    along = rel @ way
    off = rel - along[:, None] * way
    off /= np.maximum(np.linalg.norm(off, axis=1), 1e-5)[:, None]
    inside = c.on(*LEAVES) & (np.sum(N * off, axis=1) < -.2)
    lay(INNER, inside * .85)
    lay(rgb(150, 168, 88), inside * ramp(-np.abs(np.sin(along * 17 + n2 * 2)), -.2, -.02) * .5)

    stalk = c.mat("stalk")
    ring = np.abs(np.sin(z * 13 + y * 5 + n1 * 3))
    lay(DARK, ramp(-ring, -.20, -.02) * .5, stalk)
    lay(LEAF, ramp(n1, .5, .7) * .6, stalk)
    lay(BARK, ramp(-(z + (n2 - .5) * .7), -3.2, -2.7) * .8, stalk)

    bud = c.mat("bud")
    lay(ROSE, ramp(n2, .55, .80) * .55, bud)
    lay(rgb(100, 30, 34), ramp(-np.abs(np.sin(np.arctan2(off @ np.array((0, 0, 1.0)), off[:, 0]) * 5)), -.3, -.05) * .6, bud)
    lay(rgb(212, 150, 96), ramp(along, 1.15, 1.38) * .85, bud)
    c.wet[bud] = .15

    thorn = c.mat("thorn")
    lay(PALE, c.tip * 1.4, thorn)


CLOSE = (("bud from the side", (0, -2.0, 4.6), 80, 4, 2.6), ("bud from the front", (0, -2.2, 4.6), 10, 4, 2.4), ("bulb and leaves", (0, 0, 2.2), 55, 14, 4.6),
         ("root legs", (.9, -.6, .9), 45, 8, 3.8), ("back", (0, .8, 2.0), 150, 16, 4.8), ("from above", (0, 0, 2.6), 35, 52, 6.5))

POSES = {"standing": {}}
