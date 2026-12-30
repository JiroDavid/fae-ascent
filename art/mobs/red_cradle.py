"""The Red Cradle (docs/combat/CREATURES.md, boss 11): the red built itself a nursery out of the timber of the camp it
swallowed. A mother's back of braided roots bowed over one hanging seed pod, wooden ribs curtained round it.
Roots, bark, husks and petals only: nothing that could be taken for a body part (the platform moderates that).

    python3 art/mobs/pbr.py red_cradle
    python3 art/mobs/stage.py red_cradle --only sheet,close
    python3 art/mobs/red_cradle_stage.py          posed frames, one per attack"""
import math
import random

import numpy as np
from mathutils import Matrix, Vector

import parts_kit as K
from pbr import Creature, rgb
from shapes import Soft, curve

# cold brown and grey outside, dark brown wine second, hot red only deep inside
BARK, BARK_DARK, BARK_PALE = rgb(76, 66, 60), rgb(44, 36, 36), rgb(128, 120, 108)
WINE, WINE_DEEP, RAW = rgb(96, 40, 46), rgb(54, 24, 30), rgb(172, 50, 44)
DEAD, DEAD_PALE, HUSK = rgb(110, 90, 70), rgb(160, 138, 108), rgb(112, 92, 72)

SPINE = [(0, 3.0, 5.3), (0, 4.7, 8.2), (0, 3.6, 11.0), (0, .7, 12.5), (0, -2.4, 12.0), (0, -4.6, 10.2), (0, -5.6, 7.6)]
THICK = [1.75, 1.45, 1.60, 1.50, 1.22, 1.00, .34]
# where each rib pair leaves the spine (0..6 along it), how far out, how low it comes, the segment that carries it
RIBS = [(1.20, 3.0, 4.8, 2), (1.80, 4.1, 3.3, 2), (2.40, 5.0, 2.3, 3), (3.00, 5.1, 2.0, 3), (3.60, 4.4, 2.7, 4), (4.35, 3.0, 4.6, 5)]

HIP, KNEE, ANKLE = Vector((1.5, 2.8, 5.5)), Vector((4.7, .9, 6.3)), Vector((4.4, 2.3, 2.1))
SOLE = Vector((4.8, 1.3, 0))
REAR = [(.9, 3.9, 5.0), (2.3, 6.0, 4.6), (3.1, 7.0, 2.3), (3.3, 7.9, 0)]

SAC = Vector((0, -1.25, 5.85))
OUTER = (1.72, 1.82, 2.18)
CORD = [(0, -.75, 11.55), (0, -1.45, 9.65), (0, -1.25, 7.75)]

AXES = {}       # part -> points the roots in it run along, for the grain


def axis(u):
    """The spine's middle line at u (0 the pelvis, 6 the hanging end), and how thick it is there."""
    i = min(int(u), 5)
    t = u - i
    p = [Vector(SPINE[max(0, min(6, i + k))]) for k in (-1, 0, 1, 2)]
    if i == 0:
        p[0] = p[1] * 2 - p[2]
    if i == 5:
        p[3] = p[2] * 2 - p[1]
    a, b, c, d = p
    q = ((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t * t * t) * .5
    return q, THICK[i] + (THICK[i + 1] - THICK[i]) * t


def chain(s, points, radii, k=.16):
    """One root in a field: smooth where it meets what is there, no beads along itself."""
    for i in range(len(points) - 1):
        s.bone(tuple(points[i]), tuple(points[i + 1]), radii[i], radii[i + 1], k if i == 0 else .015)


def braid(s, line, radii, strands=4, turns=.6, phase=0.0, off=.64, thick=.49, core=.56, seed=0, k=.055):
    """Roots wound together round a line: what reads as muscle that was once wood."""
    rnd = random.Random(seed)
    n = len(line)
    chain(s, line, [r * core for r in radii], k)
    for j in range(strands):
        a0 = phase + math.tau * j / strands + rnd.uniform(-.25, .25)
        pts, rad = [], []
        fat = thick * rnd.uniform(.8, 1.15)
        side = None
        for i, p in enumerate(line):
            d = (line[min(i + 1, n - 1)] - line[max(i - 1, 0)]).normalized()
            if side is None:
                side = d.cross(Vector((1, 0, 0)))
                side = side.normalized() if side.length > .1 else d.cross(Vector((0, 1, 0))).normalized()
            side = (side - d * side.dot(d)).normalized()
            a = a0 + math.tau * turns * i / (n - 1)
            pts.append(p + (side * math.cos(a) + d.cross(side) * math.sin(a)) * radii[i] * off)
            rad.append(radii[i] * fat)
        chain(s, pts, rad, k)


def along(part, points):
    AXES.setdefault(part, []).append(np.array([tuple(p) for p in points]))
    return [Vector(p) for p in points]


def smooth_line(points, n):
    return [Vector(p) for p in curve([tuple(p) for p in points], n)]


def flow(P, part, mat):
    lines = AXES.get(part)
    if not lines:
        return np.tile((0, .2, -1.0), (len(P), 1))
    best, out = np.full(len(P), 1e9), np.zeros_like(P)
    for line in lines:
        for p, q in zip(line[:-1], line[1:]):
            d = q - p
            h = np.clip((P - p) @ d / max(d @ d, 1e-9), 0, 1)
            far = np.linalg.norm(P - p - h[:, None] * d, axis=1)
            m = far < best
            best[m], out[m] = far[m], d / max(np.linalg.norm(d), 1e-9)
    return out


def husk(c, part, mat, points, width, thick, inner, n=9):
    """One dry husk leaf with a raised midrib, pointed at its end: faceted, nothing round about it."""
    line = smooth_line(points, n)
    along(part, line)
    secs = []
    for i in range(n):
        t = i / (n - 1)
        w = width * max(0.0, math.sin(math.pi * min(t * .86 + .10, 1))) ** .8
        secs.append([(-w, -thick * .6), (-w * .5, thick * .25), (0, thick * 1.5), (w * .5, thick * .25), (w, -thick * .6), (0, -thick * .8)])
    secs[-1] = [(0, 0)] * 6
    mid = sum(line, Vector()) / n
    c.mesh(part, mat, K.loft([tuple(p) for p in line], secs, up=tuple(mid - Vector(inner))), 38)


def twig(c, part, points, radii, sides=5):
    c.mesh(part, "wood", K.taper(curve([tuple(p) for p in points], len(radii)), radii, K.circle(sides, .7)), 34)


def spine(c):
    def joint_ball(s, u):
        q, r = axis(u)
        s.ball(tuple(q), r * .98, .18)

    for n in range(1, 6):
        part, s = f"Spine{n}", Soft(False)
        u0, u1 = n - 1, n if n < 5 else 5
        us = [u0 + (u1 - u0) * i / 5 for i in range(6)]
        line = along(part, [axis(u)[0] for u in us])
        radii = [axis(u)[1] for u in us]
        braid(s, line, radii, 4, .55, n * 1.9, .66, .48, .58, n, .055)
        if n > 1:
            joint_ball(s, u0)
        if n < 5:
            joint_ball(s, u1)
        if n == 1:
            s.ball((0, 2.9, 5.35), (2.25, 1.75, 1.55), .45)                       # the knot the legs grow from
            for sx in (1, -1):
                s.limb((sx * .7, 3.0, 5.4), (sx * 1.75, 2.75, 5.55), 1.35, 1.0, .35)
                chain(s, along(part, smooth_line([(sx * .2, 2.2, 6.6), (sx * 1.7, 2.0, 5.6), (sx * .8, 3.3, 4.1), (sx * .1, 4.3, 4.6)], 7)),
                      [.55, .6, .55, .5, .4, .28, .1], .12)
        if n == 3:
            # the mother's shoulders: one broad hump, heavier on her left
            s.limb((-1.7, 2.3, 11.3), (1.9, 2.0, 11.5), .9, 1.25, .7)
            s.limb((1.5, 2.1, 11.7), (.6, .2, 12.9), 1.2, .7, .6)
            s.limb((.2, 3.6, 12.0), (.2, 1.0, 13.5), .55, .3, .6)
            for x0, x1, x2 in ((-.4, -1.7, -1.9), (.5, 1.2, 2.3), (-.1, .5, -.6)):
                chain(s, along(part, smooth_line([(x0, 3.9, 11.0), (x1, 2.2, 12.8), (x2, .2, 12.9)], 7)), [.34, .44, .46, .44, .38, .28, .14], .1)
        if n == 5:
            # the bowed end: the roots run out to a point, husks hood it
            tail = smooth_line([axis(4.85)[0], (0, -5.55, 9.6), (0, -5.85, 8.7), (0, -5.7, 7.9)], 8)
            chain(s, along(part, tail), [.95, .78, .62, .48, .36, .24, .14, .04], .35)
        c.soft(part, "flesh", s, (1800, 1350, 1600, 1150, 1050)[n - 1], .10, 50)

    q = axis(4.45)[0]
    inner = (0, -3.6, 8.2)
    husk(c, "Spine5", "husk", [q + Vector((0, .5, 1.05)), (0, -5.3, 11.6), (0, -6.6, 10.4), (0, -6.7, 8.8)], .95, .13, inner)
    for sx in (1, -1):
        husk(c, "Spine5", "husk", [q + Vector((sx * .45, .4, .95)), (sx * 1.45, -5.0, 11.0), (sx * 2.1, -5.6, 9.8), (sx * 2.1, -5.8, 8.2)], .80, .11, inner)
        husk(c, "Spine5", "husk", [q + Vector((sx * .75, .9, .7)), (sx * 2.0, -3.9, 10.6), (sx * 2.5, -4.4, 9.5), (sx * 2.6, -4.6, 8.1)], .64, .10, inner)

    # plates of bark shingled down her back, so no stretch of it is one smooth swelling
    for i, (u, side) in enumerate(((.55, -.5), (1.2, .55), (1.85, -.6), (2.5, .5), (3.15, -.45), (3.8, .4), (4.3, -.35))):
        pts = []
        for du, lift in ((.55, .86), (.15, 1.04), (-.25, 1.10), (-.65, 1.30)):
            v = min(max(u + du, 0.0), 5.0)
            q, r = axis(v)
            d = (axis(min(v + .1, 6))[0] - axis(max(v - .1, 0))[0]).normalized()
            out = Vector((1, 0, 0)).cross(d).normalized()
            if out.z < 0 or out.y < -abs(out.z) - .5:
                out = -out
            a = side * (1.0 + .15 * du)
            pts.append(q + (out * math.cos(a) + Vector((math.sin(a), 0, 0))) * r * lift)
        husk(c, f"Spine{min(int(u) + 1, 5)}", "flesh", pts, (.72, .66, .80, .74, .66, .56, .46)[i], .12, axis(u)[0], 7)

    # broken limbs of the tree she was, standing out along the back
    rnd = random.Random(4)
    for i, u in enumerate((.75, 1.45, 2.15, 2.75, 3.35, 3.95, 4.55)):
        q, r = axis(u)
        d = (axis(u + .1)[0] - axis(u - .1)[0]).normalized()
        out = Vector((1, 0, 0)).cross(d).normalized()
        if out.z < 0 or out.y < -abs(out.z) - .5:
            out = -out
        part = f"Spine{min(int(u) + 1, 5)}"
        size = (.8, 1.15, 1.45, 1.75, 1.45, 1.1, .75)[i]
        root = q + out * r * (1.0 if part != "Spine3" else 1.15) + Vector((rnd.uniform(-.35, .35), 0, 0))
        lean = Vector((rnd.uniform(-.3, .3), 0, 0))
        twig(c, part, [root - out * .5, root + out * size * .4 - d * size * .15 + lean * .4, root + out * size * .85 - d * size * .6 + lean],
             [size * v for v in (.32, .27, .20, .15, .02)])


def ribs(c):
    for i, (u, reach, low, seg) in enumerate(RIBS):
        q, r = axis(u)
        left, right = f"Rib{i + 1}Left", f"Rib{i + 1}Right"
        start = q + Vector((r * .45, 0, 0))
        tip = Vector((reach * (.30, .30, .32, .40, .58, .85)[i], q.y * .80 - .35, low))
        path = [start, Vector((reach * .72, q.y - .1, q.z + .25 - i * .05)), Vector((reach, q.y * .97 - .1, q.z - (q.z - low) * .36)),
                Vector((reach * .86, q.y * .90 - .2, low + (q.z - low) * .18)), tip]
        line = smooth_line(path, 14)
        w = [.46 - .15 * min(k / 9, 1) + (.05 if k in (5, 9) else 0) for k in range(12)] + [.18, .0]
        c.mesh(left, "wood", K.taper([tuple(p) for p in line], w, K.circle(6, .7), up=(0, 1, 0)), 34)
        for k, way in ((6, (.5, .5, .35)), (9, (.35, -.6, -.1)))[:1 + i % 2]:
            a = line[k]
            end = a + Vector(way) * (.95 - .04 * i)
            twig(c, left, [a, a.lerp(end, .6) + Vector((0, 0, .08)), end], [.20, .12, .02])
        # her own roots have hold of the upper third
        s = Soft(False)
        grip = along(left, smooth_line(path, 24)[:9])
        braid(s, grip, [.66, .60, .53, .46, .40, .34, .27, .18, .04], 3, .9, i, .55, .50, .60, 20 + i, .10)
        s.ball(tuple(start), min(r * .55, .7), .2)
        c.soft(left, "flesh", s, 260, .075, 50)
        AXES.setdefault(right, AXES[left])
        c.mirrors[right] = left
        c.joint(left, f"Spine{seg}", left, start)
        c.joint(right, f"Spine{seg}", right, (-start.x, start.y, start.z))
    # thin roots hanging inside the arch
    rnd = random.Random(8)
    for n in range(20):
        u = rnd.uniform(1.3, 4.6)
        q, r = axis(u)
        x = rnd.choice((1, -1)) * rnd.uniform(.35, 1.1)
        a = q + Vector((x, rnd.uniform(-.3, .3), -r * .55))
        long = rnd.uniform(.8, 2.6)
        if abs(x) < .8 and -3 < a.y < .6:
            long = min(long, 1.1)
        b = a + Vector((x * .12, rnd.uniform(-.2, .2), -long))
        m = a.lerp(b, .5) + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0))
        c.mesh(f"Spine{min(int(u) + 1, 5)}", "root", K.taper(curve([tuple(a), tuple(m), tuple(b)], 5), [.09, .065, .045, .025, 0], K.circle(3)), 80)


def legs(c):
    toe_ways = ((-.55, -1.0, 2.7, .66), (.75, -.65, 2.4, .58), (1.0, .55, 2.0, .52), (-.25, 1.0, 1.8, .46), (-1.0, .1, 1.6, .42))

    def limb(part, points, radii, seed, turns, strands, tris):
        s = Soft(False)
        line = along(part, smooth_line(points, len(radii)))
        braid(s, line, radii, strands, turns + .15, seed, .64, .49, .56, seed, .055)
        c.soft(part, "flesh", s, tris, .09, 50)
        return s

    s = limb("LegLeftUpper", [HIP, HIP.lerp(KNEE, .5) + Vector((0, 0, .55)), KNEE], [1.15, 1.05, .95, .92, .98, 1.06], 31, .4, 4, 800)
    s.ball(tuple(HIP), 1.12, .3)
    s.ball(tuple(KNEE), .96, .25)
    s = limb("LegLeftLower", [KNEE, KNEE.lerp(ANKLE, .5) + Vector((.45, .15, 0)), ANKLE], [1.02, .82, .66, .62, .66, .74], 37, .55, 4, 700)
    s.ball(tuple(KNEE), .98, .25)
    s.ball(tuple(ANKLE), .74, .2)

    foot = Soft(False)
    heel = SOLE + Vector((0, .1, .75))
    braid(foot, along("LegLeftFoot", smooth_line([ANKLE, ANKLE.lerp(heel, .5) + Vector((.2, -.1, 0)), heel], 5)), [.74, .78, .86, .92, .95], 3, .4, 2, .45, .6, .72, 41)
    foot.ball(tuple(ANKLE), .74, .2)
    for n, (dx, dy, long, r) in enumerate(toe_ways):
        d = Vector((dx, dy, 0)).normalized()
        a = heel + d * .2
        m = SOLE + d * long * .55 + Vector((0, 0, .62 - n * .03))
        b = SOLE + d * long + Vector((0, 0, .05))
        chain(foot, along("LegLeftFoot", smooth_line([a, m, b], 6)), [r, r * .84, r * .64, r * .42, r * .22, .03], .26)
    c.soft("LegLeftFoot", "flesh", foot, 850, .085, 50)
    # the stake she stabs with: a tent stake grown down through the fore foot
    pts = [SOLE + Vector((.15, -.2, 2.2)), SOLE + Vector((-.45, -1.15, 1.45)), SOLE + Vector((-1.05, -2.1, .60)), SOLE + Vector((-1.45, -2.9, 0))]
    twig(c, "LegLeftFoot", pts, [.30, .36, .36, .33, .28, .21, .12, 0], 6)
    for part in ("Upper", "Lower", "Foot"):
        left, right = f"LegLeft{part}", f"LegRight{part}"
        AXES.setdefault(right, AXES[left])
        c.mirrors[right] = left
    for sx, side in ((1, "Left"), (-1, "Right")):
        m = lambda p: (sx * p[0], p[1], p[2])
        c.joint(f"Leg{side}Upper", "Spine1", f"Leg{side}Upper", m(HIP))
        c.joint(f"Leg{side}Lower", f"Leg{side}Upper", f"Leg{side}Lower", m(KNEE))
        c.joint(f"Leg{side}Foot", f"Leg{side}Lower", f"Leg{side}Foot", m(ANKLE))

    s = Soft(False)
    braid(s, along("RootLeft", smooth_line(REAR, 8)), [.80, .62, .52, .46, .42, .32, .20, .05], 3, .7, 1, .5, .56, .68, 51)
    c.soft("RootLeft", "flesh", s, 500, .08, 50)
    AXES.setdefault("RootRight", AXES["RootLeft"])
    c.mirrors["RootRight"] = "RootLeft"
    c.joint("RootLeft", "Spine1", "RootLeft", REAR[0])
    c.joint("RootRight", "Spine1", "RootRight", (-REAR[0][0], REAR[0][1], REAR[0][2]))


def on_shell(th, z, grow=1.0):
    """A point round the pod. th: degrees, 0 the front, positive to her left; z -1 bottom .. 1 top."""
    t, rr = math.radians(th), math.sqrt(max(0, 1 - z * z))
    return SAC + Vector((math.sin(t) * rr * OUTER[0] * grow, -math.cos(t) * rr * OUTER[1] * grow, z * OUTER[2] * grow))


def pod(c):
    top, mid, bottom = (Vector(p) for p in CORD)
    for n, (a, b) in enumerate(((top, mid), (mid, bottom))):
        part, s = f"Cord{n + 1}", Soft(False)
        line = along(part, smooth_line([a, a.lerp(b, .5) + Vector((.18 if n else -.18, 0, 0)), b], 6))
        braid(s, line, [.50, .42, .38, .38, .42, .50], 3, .8, n * 2, .60, .55, .45, 60 + n, .08)
        s.ball(tuple(a), .50, .2)
        s.ball(tuple(b), .50, .2)
        c.soft(part, "flesh", s, 300, .07, 50)
    c.joint("Cord1", "Spine4", "Cord1", top)
    c.joint("Cord2", "Cord1", "Cord2", mid)
    c.joint("Sac", "Cord2", "Sac", bottom)
    c.blend.append(("Cord1", "Cord2", .2))

    def petal(part, th, width, low, grow=1.0, twist=24):
        """A husk from the crown to below, wound a little round the seed, its point turned out."""
        pts = [on_shell(th - twist, .93, grow), on_shell(th - twist * .5, .55, grow * 1.04), on_shell(th, 0, grow * 1.05),
               on_shell(th + twist * .6, -.62, grow), on_shell(th + twist, -.92, grow * 1.2) + Vector((0, 0, -low))]
        husk(c, part, "husk", pts, width, .09, SAC)

    for k, th in enumerate((88, 130, 174, 218, 262, 306)):
        petal("Sac", th, (.62, .54, .64, .56, .62, .44)[k], (.1, .55, .0, .4, .15, .25)[k], 1.0 + .03 * (k % 2))
    for side, petals in (("Left", ((50, .50, .35), (10, .38, .70))), ("Right", ((-36, .52, .05),))):
        for th, width, low in petals:
            petal(f"Sac{side}", th, width, low, 1.04)
    # the calyx they all hang from
    s = Soft(False)
    s.ball(tuple(bottom + Vector((0, 0, -.12))), (1.12, 1.15, .66), .2)
    s.ball(tuple(SAC + Vector((0, 0, -1.88))), (.75, .95, .30), .2)                    # and the knot their ends meet in
    for k in range(6):
        t = math.tau * (k + .3) / 6
        a = bottom + Vector((0, 0, -.05))
        e = a + Vector((math.cos(t) * 1.35, math.sin(t) * 1.4, -.55 - .2 * (k % 2)))
        chain(s, along("Sac", smooth_line([a, a.lerp(e, .55) + Vector((0, 0, .18)), e], 5)), [.34, .25, .18, .10, .03], .2)
    c.soft("Sac", "flesh", s, 520, .065, 45)
    for sx, side in ((1, "Left"), (-1, "Right")):
        p = on_shell(sx * 28, .92)
        # the stalk the leaf swings on, so the hinge lies inside it
        twig(c, f"Sac{side}", [p + (p - on_shell(sx * (38 if sx > 0 else 48), .55, 1.04)).normalized() * .24, p, p.lerp(on_shell(sx * (38 if sx > 0 else 48), .55, 1.04), .5) + Vector((sx * .05, -.12, .1)), on_shell(sx * (38 if sx > 0 else 48), .55, 1.04)], [.18, .25, .19, .03])
        c.joint(f"Sac{side}", "Sac", f"Sac{side}", p)

    # what it shelters: a seed, a knot of roots wound tight round a light
    s = Soft(False)
    heart = SAC + Vector((0, 0, -.1))
    s.ball(tuple(heart), (1.0, 1.04, 1.34), .08)
    rnd = random.Random(12)
    for k in range(9):
        tilt = Matrix.Rotation(rnd.uniform(-1.2, 1.2), 3, "X") @ Matrix.Rotation(rnd.uniform(-1.2, 1.2), 3, "Y") @ Matrix.Rotation(k * .9, 3, "Z")
        ring = []
        for j in range(12):
            a = math.tau * j / 13 + k
            v = tilt @ Vector((math.cos(a), math.sin(a), 0))
            ring.append(heart + Vector((v.x * 1.20, v.y * 1.25, v.z * 1.56)))
        chain(s, along("Core", ring), [.05 + .18 * math.sin(math.pi * (j + .5) / 12) for j in range(12)], .06)
    hang = bottom + Vector((0, 0, -.14))
    chain(s, along("Core", [hang, heart + Vector((.12, 0, 1.45)), heart + Vector((0, 0, 1.15))]), [.20, .15, .22], .08)
    c.soft("Core", "core", s, 1100, .055, 50)
    c.joint("Core", "Sac", "Core", hang)

    # the roots under the pod: a fringe while it hangs, what it crawls on once the cord has snapped
    for sx, side in ((1, "Left"), (-1, "Right")):
        part = f"SacRoot{side}"
        if side == "Left":
            s = Soft(False)
            for k, th in enumerate((30, 95, 150)):
                a = on_shell(th, -.82, .93)
                out = Vector((a.x - SAC.x, a.y - SAC.y, 0)).normalized()
                pts = smooth_line([a, a + out * (.55 + k * .1) + Vector((0, 0, -.75)), a + out * (.35 + k * .12) + Vector((0, 0, -1.75 - (k == 1) * .5))], 6)
                chain(s, along(part, pts), [.32, .26, .21, .16, .11, .05], .10)
            s.ball(tuple(SAC + Vector((.55, 0, -1.9))), (.55, .85, .40), .25)
            c.soft(part, "flesh", s, 420, .055, 55)
        c.joint(part, "Sac", part, SAC + Vector((sx * .42, 0, -1.9)))
    AXES.setdefault("SacRootRight", AXES["SacRootLeft"])
    c.mirrors["SacRootRight"] = "SacRootLeft"


def camp(c):
    """What it swallowed: a cart wheel and the poles of a tent, grown into her back."""
    hub, R = Vector((-1.55, 3.95, 11.35)), 2.0
    way = Matrix.Rotation(math.radians(24), 3, "Z") @ Matrix.Rotation(math.radians(-18), 3, "Y")
    rim = lambda a, r=R: hub + way @ Vector((math.cos(a) * r, 0, math.sin(a) * r))
    c.mesh("Spine3", "wood", K.iron_band([tuple(rim(math.radians(a))) for a in range(20, 215, 15)], .30, .24, 16), 40)
    c.mesh("Spine3", "iron", K.iron_band([tuple(rim(math.radians(a), R + .15)) for a in range(32, 200, 15)], .26, .08, 16), 40)
    for a in (45, 90, 135, 180):
        c.mesh("Spine3", "wood", K.taper([tuple(rim(math.radians(a), R * f)) for f in (0, .5, 1.0)], [.18, .13, .15], K.circle(6), tip=False), 40)
    for part, a, b, r in (("Spine3", (-.6, 2.0, 11.6), (-3.3, .5, 14.0), .17), ("Spine2", (-.5, 3.9, 9.6), (-3.1, 6.3, 11.6), .15),
                          ("Spine3", (.9, 2.4, 12.0), (2.2, 3.4, 14.1), .14)):
        a, b = Vector(a), Vector(b)
        c.mesh(part, "wood", K.taper([tuple(a.lerp(b, f)) for f in (0, .4, .75, .93, 1.0)], [r * 1.15, r, r * .95, r * .8, r * .25], K.circle(7), tip=False), 40)


def creature():
    AXES.clear()
    c = Creature("RedCradle", "red_cradle", (0, 1.0, 5.5), (0, -3.5, 7.5))
    for name, surface, colour in (("flesh", "wood", BARK), ("root", "leather", BARK_DARK), ("husk", "leather", HUSK),
                                  ("core", "wood", WINE_DEEP), ("wood", "wood", DEAD), ("iron", "iron", rgb(96, 84, 76))):
        c.material(name, surface, colour)
    spine(c)
    ribs(c)
    legs(c)
    pod(c)
    camp(c)
    c.joint("Root", "HumanoidRootPart", "Spine1", c.root)
    for n in range(2, 6):
        c.joint(f"Spine{n}", f"Spine{n - 1}", f"Spine{n}", SPINE[n - 1])
        c.blend.append((f"Spine{n - 1}", f"Spine{n}", .45))
    c.blend += [("LegLeftUpper", "LegLeftLower", .3), ("LegLeftLower", "LegLeftFoot", .25), ("Spine1", "LegLeftUpper", .25)]
    c.flinch = ["Spine4", "Spine5", "Sac"]
    c.flow = flow
    c.paint = paint
    return c


def paint(c):
    P, N = c.P, c.N
    z = c.z
    n1, n2 = c.noise(P, .55, 11, 3), c.noise(P, 1.7, 23, 3)
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    flesh, pod_, core, wood, root = c.mat("flesh"), c.mat("husk"), c.mat("core"), c.mat("wood"), c.mat("root")
    # bark above, dark brown wine where it softens into sinew below and in the folds
    lay(BARK_PALE, ramp(N[:, 2] + (n2 - .5) * .7, .45, 1.0) * .7, flesh)
    lay(WINE, ramp(c.noise(P, .45, 5, 2), .46, .66) * ramp(-N[:, 2], -.3, .5) * .55, flesh)
    lay(BARK_DARK, ramp(n1, .50, .72) * .85, flesh)
    crease = ramp(1 - c.tight, .10, .42)
    under = ramp(-N[:, 2] + (n2 - .5) * .9, .15, .85)
    lay(WINE_DEEP, np.maximum(crease * 1.1, under * .8) * ramp(n1 + n2, .5, 1.0), flesh)
    lay(WINE, ramp(1 - c.tight, .22, .5) * ramp(n2, .4, .7) * .45, flesh)
    lay(BARK, ramp(N[:, 2] + N[:, 1] * .5, .0, .6) * .5, flesh)
    c.wet[flesh] = np.clip(.55 * np.maximum(under, crease) + .25 * ramp(n1, .55, .75), 0, .6)[flesh]
    lay(BARK_DARK, .5, root)
    lay(WINE_DEEP, ramp(n2, .45, .7), root)
    c.wet[root] = .3

    # husks: brown outside, veined, pale at the dry edges; red only on the face turned to the seed
    vein = ramp(.07 - np.abs(c.noise(P * np.array((1.6, 1.6, .6)), 2.0, 63, 3) - .5), 0, .05)
    lay(WINE_DEEP, vein + ramp(n1, .5, .72) * .4, pod_)
    lay(WINE_DEEP, ramp(z, 8.6, 10.4) * .5, pod_)                 # the hood is older and darker than the pod
    lay(rgb(164, 148, 122), ramp(n2, .46, .72) * .8 * ramp(9.0 - z, 0, 1.0), pod_)
    away = P - np.array(tuple(SAC))
    facing_in = ramp(-(N * away).sum(-1) / np.maximum(np.linalg.norm(away, axis=1), 1e-6), .2, .7)
    near = ramp(2.6 - np.linalg.norm(away, axis=1), 0, .6)
    lay(RAW, facing_in * near * .45, pod_)
    c.glow[:] += (facing_in * near * .35 * pod_)[:, None] * np.array((.55, .08, .05))
    c.wet[pod_] = .2

    # the seed: dark roots, the light only in the gaps between them
    r = np.sqrt((away[:, 0] / 1.0) ** 2 + (away[:, 1] / 1.04) ** 2 + ((away[:, 2] + .1) / 1.34) ** 2)
    gap = ramp(1.14 - r, 0, .14)
    lay(BARK_DARK, ramp(r, 1.05, 1.2), core)
    lay(RAW, gap, core)
    # banked, not a lamp: bright in seams, dull between, so it keeps its depth when it is opened
    seam = ramp(.11 - np.abs(c.noise(P, 1.5, 77, 3) - .5), 0, .08)
    ember = ramp(c.noise(P, 1.1, 19, 3), .40, .66)
    c.glow[core] = (np.asarray(rgb(255, 76, 40)) * (gap * (.34 + .46 * ember + .50 * seam) + .06 * (1 - gap) * seam)[:, None])[core]
    lay(WINE_DEEP, gap * (1 - ember) * (1 - seam), core)

    # dead timber: weathered grey brown, paler where the grain stands up
    age = c.noise(P * np.array((2.6, 2.6, .35)), 1.3, 41, 3)
    lay(DEAD, .8, wood)
    lay(DEAD_PALE, ramp(age, .44, .72) * .7, wood)
    lay(BARK_DARK, ramp(.46 - age, 0, .16) + ramp(1 - c.tight, .2, .5) * .8, wood)
    ribby = c.on(*(f"Rib{i}Left" for i in range(1, 7)))
    lay(DEAD_PALE, ramp(-z, -5.6, -3.0) * .5, wood & ribby)
    lay(BARK_DARK, ramp(z + (n2 - .5) * 2, 9.4, 11.4) * .85, wood & ribby)
    lay(rgb(120, 70, 44), ramp(n2, .5, .66), c.mat("iron"))
    # where the red has crept onto what it took
    lay(WINE_DEEP, ramp(c.noise(P, .8, 91, 3), .56, .72) * .7, wood)


CLOSE = (("the pod, shut", (0, -1.4, 5.9), 12, 4, 6.4), ("hood and ribs", (0, -4.0, 9.0), 46, 2, 8.0),
         ("her back: what it swallowed", (-.8, 3.0, 11.4), -150, 14, 8.0), ("leg and foot", (4.6, .8, 3.0), 34, 14, 7.6))
