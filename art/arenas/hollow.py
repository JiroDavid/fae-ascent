"""Bramble Hollow: the garden she kept, grown over the head of everybody who came for her. Eleven great briars stand round
the hollow and lean in over it, the smaller ones have knotted a hedge between them, and roses as big as shields hang where
they cross. In the west, behind her, roots have lifted an old altar into a throne, with a fan of swords for its back, like
the crown she wears. The way in is in the east, under two briars that have tied themselves into a gate."""
import math

import numpy as np
from mathutils import Matrix, Vector

from plot import *

R, DATUM = 56, 68.0
INNER = R * .86
ground = Ground("hollow", DATUM)
SEAT, WAY = 166, -8
FACE = math.radians(-(WAY + 90))       # how she lies in the pictures: towards the way in


def over(b, part, deg, r0, pts, radii, seed, turn=0.0, **more):
    """pts in the frame of the rim: along, outwards, up. Below 3 it is counted from the ground there."""
    m = b.frame(deg, r0)
    path = []
    for x, y, z in pts:
        path.append(m @ Vector((x, y, b.drop(m, x, y) + z if z < 3 else z)))
    more.setdefault("inner", INNER)
    return briar(b, part, path, radii, seed, **more)


def bloom(b, part, path, k, size, seed, face=None, off=.9):
    """A rose on a stem, looking into the hollow and a little down."""
    p = Vector(path[k])
    d = Vector((-p.x, -p.y, 0)).normalized()
    f = Vector(face) if face else d + Vector((0, 0, -.35))
    rose(b, part, p + f.normalized() * off, f, size, seed, 3 if size > 1.9 else 2)


# where each stands, how far the foot goes back, height of the crown, how far in it leans, which way it drifts, thickness
GREAT = ((-30, 4, 27, 20, -11, 2.1), (-56, 6, 32, 25, 12, 2.6), (-96, 5, 26, 19, -14, 2.0), (-118, 7, 34, 28, 9, 2.8),
         (-135, 3, 23, 17, 12, 1.8), (191, 6, 30, 20, -9, 2.2), (139, 6, 31, 22, 10, 2.4), (117, 4, 26, 25, -12, 2.0),
         (82, 6, 34, 24, 13, 2.7), (62, 4, 24, 19, -9, 1.9), (43, 6, 30, 23, -7, 2.2))


def great(names, plot_name):
    b = Plot(plot_name, ground)
    r = np.random.default_rng(len(plot_name) * 7 + names[0])
    for i in names:
        deg, back, tall, lean, side, w = GREAT[i]
        part = f"Briar{i + 1:02d}"
        k = 1 if side > 0 else -1
        pts = [(-side * .5, back + 2.0, -2), (-side * .35, back + 1.6, tall * .30), (-side * .05, back - 1.0, tall * .68), (side * .35, -lean * .28, tall * .96),
               (side * .75, -lean * .72, tall * .99), (side * 1.05, -lean * 1.05, tall * .80), (side * 1.25, -lean * 1.06, tall * .64), (side * 1.18, -lean * .86, tall * .60)]
        path = over(b, part, deg, 59, pts, [w * 1.25, w, w * .86, w * .7, w * .52, w * .34, w * .2, 0], 100 + i, segs=10, thorn=1.3, gap=2.8, leaf=.5)
        n = len(path)
        bloom(b, part, path, int(n * .60), 2.5, 200 + i, off=w * .8 + .3)
        bloom(b, part, path, int(n * .80), 1.9, 230 + i, off=w * .6 + .2)
        # a younger one winds round its foot
        m = b.frame(deg, 59)
        coil = []
        for t in np.linspace(0, 1, 8):
            j = int(t * n * .52)
            a = t * 9 + i
            coil.append(Vector(path[j]) + m.to_3x3() @ Vector((math.cos(a), math.sin(a), 0)) * (w * 1.05 + .5 + (1 - t) * .8))
        briar(b, part, coil, [.72, .62, .48, .3, 0], 300 + i, 5, .9, 2.6, leaf=.42)
        # and a blade that was left against it is held by now
        if i % 2 == 0 or i == 7:
            j = int(n * .16)
            kind = ("great", "katana", "claymore", "leaf", "long", "falchion", "rapier")[(i * 3 + 1) % 7]
            inward = m.to_3x3() @ Vector((0, -1, 0))
            c = Vector(path[j]) + inward * (w * 1.0 + .15)
            z = b.h(-c.x, c.y)
            mm = Matrix.Translation((c.x, c.y, z + 2.2)) @ m.to_3x3().to_4x4() @ rot(8, r.uniform(-20, 20), 0)
            sword(b, part, kind, mm, 1.1)
    return b


def crown(i, share):
    """A point on the great briar i, as great() bends it, in blender studs."""
    deg, back, tall, lean, side, w = GREAT[i]
    m = Matrix.Translation((0, 0, 0)) @ ground_frame(deg)
    pts = [(-side * .05, back - 1.0, tall * .68), (side * .35, -lean * .28, tall * .96), (side * .75, -lean * .72, tall * .99), (side * 1.05, -lean * 1.05, tall * .80)]
    return m @ Vector(curve(pts, 21)[int(share * 20)])


def ground_frame(deg):
    return Plot("x", ground).frame(deg, 59)


# strands from crown to crown, which close the ring over everybody's head: from, how far along, to, how far along, sag
STRANDS = ((0, .5, 1, .3, 5), (1, .7, 2, .4, 6), (2, .55, 3, .35, 4), (3, .75, 4, .5, 5), (4, .4, 5, .5, 6), (5, .6, 6, .45, 7), (6, .75, 7, .5, 4), (7, .6, 8, .4, 6), (8, .7, 9, .5, 5), (9, .5, 10, .4, 3.5))


def canopy():
    b = Plot("HollowCanopy", ground)
    r = np.random.default_rng(17)
    for i, (p, u, q, v, sag) in enumerate(STRANDS):
        a, z = crown(p, u), crown(q, v)
        long = (z - a).length
        part = "Canopy" + ("N" if i < 4 else "W" if i < 7 else "S")
        for k in range(2):
            low = sag * (1 if k == 0 else .45)
            off = Vector((r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5), 0))
            pts = [a, a.lerp(z, .28) + off - Vector((0, 0, low * .75)), a.lerp(z, .55) - off - Vector((0, 0, low)), a.lerp(z, .8) + off * .5 - Vector((0, 0, low * .55)), z]
            path = briar(b, part, pts, [.62 - .16 * k, .5 - .1 * k, .46 - .1 * k, .42 - .1 * k, .5 - .1 * k], i * 9 + k + 500, 5, .95, 2.8, leaf=.6 - .25 * k)
            n = len(path)
            if k == 0 and long > 14:
                c = Vector(path[n // 2])
                rose(b, part, c - Vector((0, 0, .5)), Vector((-c.x * .02, -c.y * .02, -1)), r.uniform(1.5, 2.1), i + 520, 2)
                # a bud on a long thread
                d = Vector(path[n // 4])
                e = d - Vector((r.uniform(-.4, .4), 0, r.uniform(3, 5.5)))
                b.put(part, "vine", tube(curve([d, (d + e) / 2 + Vector((.3, .1, 0)), e], 5), [.12] * 5, 3), None, 60)
                b.put(part, "petal", turned(lathe([(0, -.95), (.42, -.45), (.38, .1), (0, .5)], 5), Matrix.Translation(e)), None, 70)
                leaves(b, part, e + Vector((0, 0, .4)), Vector((1, .2, -.4)), 1.0, r, 2)
    return b


def north():
    return great((0, 1, 2, 3, 4, 5), "HollowNorth")


def south():
    return great((6, 7, 8, 9, 10), "HollowSouth")


# from, to in degrees: what lies between the ways out
HEDGE = ((-68, -22, "HedgeNE"), (-140, -88, "HedgeNW"), (176, 200, "HedgeW"), (110, 154, "HedgeSW"), (38, 90, "HedgeSE"))


def hedge():
    b = Plot("HollowHedge", ground)
    r = np.random.default_rng(12)
    for d0, d1, part in HEDGE:
        long = math.radians(d1 - d0) * 59
        # strands that run the whole length, in and out of the ground, each at its own height
        for k in range(4):
            waves = max(2, round(long / (11 + 3 * k)))
            pts = []
            for i in range(waves * 4 + 1):
                t = i / (waves * 4)
                tall = (6.6, 5.0, 3.6, 7.8)[k] * r.uniform(.75, 1.2)
                up = math.sin(t * waves * math.tau + k * 1.6)
                end = min(1, min(t, 1 - t) * 6)
                X, Z = b.polar(d0 + (d1 - d0) * t, 58.5 + 1.7 * math.sin(t * waves * 5.1 + k * 2) + r.uniform(-.6, .6))
                pts.append(spot(X, Z, b.h(X, Z) - .9 + (tall * (.5 + .5 * up) + (.9 if k == 3 else 0)) * end))
            w = (.95, .8, .62, .5)[k]
            path = briar(b, part, pts, [w * .5, w, w * .9, w, w * .85, w, w * .45], int(r.integers(1 << 30)), 6 if k < 2 else 5, 1.2, 2.8, leaf=.42)
            if k in (0, 3):
                tops = [i for i in range(2, len(path) - 2) if path[i][2] > path[i - 1][2] and path[i][2] >= path[i + 1][2] and path[i][2] - b.h(-path[i][0], path[i][1]) > 2.5]
                for i in tops[::1 if long < 30 else 2]:
                    bloom(b, part, path, i, r.uniform(1.3, 1.85), int(r.integers(1 << 30)), off=.8)
        # one can jump into a hedge but not through it
        n = max(1, round(long / 5))
        for i in range(n):
            m = b.frame(d0 + (d1 - d0) * (i + .5) / n, 58.5)
            low = min(b.drop(m, x, y) for x in (-2.5, 2.5) for y in (-1.6, 1.6))
            b.solid(m @ at(0, 0, low / 2 + 2.1 - .5), (long / n - (.8 if i in (0, n - 1) else 0), 3.4, 5.2 - low))
    # the gate in the east: two briars tied over the way, and the lamp she hung there
    for sx, seed in ((1, 71), (-1, 72)):
        over(b, "Gate", WAY, 58, [(sx * 12.5, 3, -2), (sx * 11.6, 1.6, 7), (sx * 7.4, 0, 14.6), (0, -sx * .8, 18.4), (-sx * 6.2, 0, 15.8), (-sx * 9.4, sx * 2.2, 12.2), (-sx * 7.6, sx * 3.0, 10.4)],
             [1.7, 1.45, 1.2, .95, .7, .4, 0], seed, segs=10, thorn=1.35, gap=2.4, leaf=.5)
    m = b.frame(WAY, 58)
    top = lambda x, y, z: m @ Vector((x, y, z))
    out = m.to_3x3() @ Vector((0, 1, -.2))
    for x, y, z, size, way in ((0, .9, 18.6, 3.1, 1), (-3.6, .7, 17.4, 2.0, 1), (3.4, .9, 17.2, 2.2, 1), (.4, -1.2, 18.4, 2.6, -1), (-3.2, -1.0, 16.8, 1.8, -1)):
        rose(b, "Gate", top(x, y, z), out * way, size, int(abs(x * 10) + way + 40), 3 if size > 1.9 else 2)
    for x, kind, lean in ((9.0, "claymore", -16), (-9.4, "great", 14)):
        c = m @ Vector((x, -1.6, 0))
        sword(b, "Gate", kind, Matrix.Translation((c.x, c.y, b.h(-c.x, c.y))) @ m.to_3x3().to_4x4() @ rot(4, lean, 0), 1.15, wrap=int(x + 90))
        b.solid(Matrix.Translation((c.x, c.y, b.h(-c.x, c.y))) @ m.to_3x3().to_4x4() @ rot(4, lean, 0) @ at(0, 0, 4), (1.0, .5, 8))
    lamp(b, "Gate", top(0, 0, 17.2), 4.2)
    return b


def lamp(b, part, p, drop):
    """A bud with a light in it, on a thread of briar."""
    q = p - Vector((0, 0, drop))
    b.put(part, "vine", tube(curve([p, p + Vector((.25, .1, -drop * .5)), q + Vector((0, 0, .5))], 6), [.13, .12, .11, .1, .1, .12], 4), None, 60)
    b.put("Glow", "glow", turned(lathe([(0, -.62), (.34, -.25), (.30, .2), (0, .55)], 7), Matrix.Translation(q)), None, 60)
    for i in range(4):
        t = math.tau * i / 4
        d = Vector((math.cos(t), math.sin(t), 0))
        b.put(part, "petal", lock([q + Vector((0, 0, .6)), q + d * .62 + Vector((0, 0, .1)), q + d * .5 + Vector((0, 0, -.85))], .34, 3, .24, up=tuple(d)), None, 50)
    b.light(Matrix.Translation(q), 12)


def throne():
    b = Plot("HollowThrone", ground)
    r = np.random.default_rng(3)
    m = b.frame(SEAT, 55.5)
    g = lambda x, y: b.drop(m, x, y)

    def root(part, pts, radii, mat="root", segs=7, shut=True):
        path = curve([m @ Vector((x, y, (g(x, y) + z) if z < 1.5 else z)) for x, y, z in pts], max(8, len(pts) * 3))
        x = np.linspace(0, len(radii) - 1, len(path))
        rr = [float(q) for q in np.interp(x, range(len(radii)), radii)]
        b.put(part, mat, tube(path, [q if q > .03 else 0 for q in rr], segs, twist=.2), None, 60)
        stem_solids(b, path, rr, INNER, 12, .5)
        return path
    # the altar: two steps and a slab that the roots have lifted askew
    low = min(g(x, y) for x in (-6, 6) for y in (-5, 4)) - .6
    for size, y, z, tilt, s in (((13.5, 9.5, 2.0), -.6, 1.0, 1, 1), ((9.6, 6.6, 1.7), .5, 2.7, -2, 2), ((7.6, 4.4, 1.5), 1.2, 4.6, 3, 3)):
        t = m @ at(0, y, z, rot(tilt * .6, tilt, tilt * 1.5))
        b.put("Altar", "stone", rough(size, .3, s, .12), t, 30)
        b.solid(t, (size[0] * .97, size[1] * .97, size[2]))
    # broken flags in front, set deep
    for x, y, w in ((-4.8, -6.4, 3.0), (-.6, -6.7, 3.6), (4.4, -6.2, 3.2)):
        b.put("Altar", "stone", rough((w, 2.4, 1.0), .16, int(x * 7) + 90), m @ at(x, y, g(x, y) - .30, rot(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(-9, 9))), 30)
    # two old trunks for the sides, that meet in a point over the seat as his arch does
    for sx in (1, -1):
        root("Throne", [(sx * 9.5, 4.6, -1.5), (sx * 6.4, 3.4, 3), (sx * 5.4, 2.9, 8), (sx * 5.9, 3.1, 13), (sx * 3.6, 2.9, 18.2), (0, 2.8, 21.6), (-sx * 2.8, 3.6, 24.6), (-sx * 2.2, 4.6, 27)], [1.9, 1.55, 1.3, 1.15, 1.0, .75, .4, 0], segs=9)
        root("Throne", [(sx * 6.4, -6.2, -1), (sx * 5.2, -3.4, 2.2), (sx * 4.7, -1.2, 5.6), (sx * 4.9, 1.2, 8.2), (sx * 5.6, 3.4, 8.8), (sx * 6.6, 5.2, 4.4)], [.55, .85, .95, .95, .8, .6])
        root("Throne", [(sx * 14.5, -4.8, -1), (sx * 10.8, -1.6, 1.4), (sx * 8.0, 1.8, 3.8), (sx * 6.2, 3.6, 9), (sx * 7.2, 3.4, 14.4), (sx * 5.0, 3.6, 19)], [.5, .95, .9, .75, .55, .2])
        root("Throne", [(sx * 5.2, 5.6, -1), (sx * 3.2, 4.2, 5), (sx * 4.2, 3.9, 11), (sx * 1.6, 3.8, 16.4), (-sx * 1.4, 3.4, 20.4)], [1.2, .95, .8, .6, .25])
        # the arms end in a curl
        curl = [(sx * 4.4, -1.4, 6.6), (sx * 4.6, -3.2, 6.9), (sx * 4.8, -4.0, 5.9), (sx * 4.7, -3.2, 5.2), (sx * 4.6, -2.7, 5.9)]
        root("Throne", curl, [.7, .62, .5, .36, .12], segs=6)
    # roots run out from it along the ground, the two longest hold the altar like fingers
    for x, y0, x1, y1, w in ((-3.4, -3.2, -8.5, -7.0, .7), (3.2, -3.4, 7.4, -7.2, .62), (-7.5, .4, -17, -3.4, .8), (7.8, 0, 17.5, -2.6, .74), (-6.4, 3.4, -15, 6.5, .8), (6.8, 3.8, 14.5, 7.4, .8)):
        root("Throne", [(x, y0, 1.6), (x + (x1 - x) * .3, y0 + (y1 - y0) * .25, .9), (x + (x1 - x) * .65, y0 + (y1 - y0) * .7, .2), (x1, y1, -.9)], [w, w * .95, w * .7, w * .4], segs=6)
    # the back: seven blades that took root, the longest in the middle
    from shapes import _skin
    for i, (kind, a) in enumerate((("great", 0), ("katana", 15), ("claymore", -15), ("leaf", 31), ("long", -31), ("rapier", 46), ("falchion", -46))):
        long, grip = BLADES[kind][0] * .84, BLADES[kind][6]
        big = 1.5 if a == 0 else 1.32 if abs(a) < 20 else 1.2
        t = m @ at(0, 2.5 - .12 * (i % 3), 6.2) @ rot(0, a, 0) @ at(0, 0, 1.1 + (long + grip) * big) @ rot(180, 0, 0)
        sword(b, "Crown", kind, t, big)
    # her own flower over it, and a cushion of petals on the stone
    rose(b, "Crown", m @ Vector((0, 1.3, 20.6)), m.to_3x3() @ Vector((0, -1, -.30)), 4.3, 5, 3)
    for x, y, z, s in ((-4.4, 1.8, 17.6, 2.2), (4.6, 1.7, 17.2, 2.4), (-6.9, 1.6, 12.4, 1.8), (6.9, 1.4, 11.4, 1.9), (-5.7, -1.2, 8.6, 1.4), (7.4, -1.9, 4.2, 1.5)):
        rose(b, "Crown", m @ Vector((x, y, z)), m.to_3x3() @ Vector((x * .06, -1, -.1)), s, int(z * 10), 3 if s > 1.9 else 2)
    for i in range(9):
        t = math.tau * i / 9 + .2
        d = Vector((math.cos(t), math.sin(t) * .55, 0))
        c = Vector((0, .4, 5.45))
        b.put("Crown", "petal", turned(lock([c, c + d * 1.9 + Vector((0, 0, .5)), c + d * 3.5 + Vector((0, 0, -.35 - .2 * (i % 2)))], 1.15, 3, .16), m), None, 60)
    # thorns grew on the trunks since
    for sx, s in ((1, 81), (-1, 82)):
        briar(b, "Crown", [m @ Vector(p) for p in ((sx * 8.4, 2, g(sx * 8.4, 2) - 1), (sx * 7.8, .8, 5), (sx * 4.8, 1.0, 10.5), (sx * 7.4, 2.0, 15), (sx * 3.4, 1.0, 20), (sx * 5.5, 0, 24.5))], [.75, .7, .6, .48, .3, 0], s, 6, 1.15, 1.9, leaf=.45)
    for sx in (1, -1):
        lamp(b, "Crown", m @ Vector((sx * 7.0, .2, 14.2)), 3.4)
    return b


def floor():
    b = Plot("HollowFloor", ground)
    r = np.random.default_rng(6)
    n = 0
    while n < 1000:
        t, k = r.uniform(0, math.tau), math.sqrt(r.uniform(.004, 1))
        far = k * 60
        # thin in the middle, drifts at the edge and in the arms of a slow whirl round her
        whirl = .5 + .5 * math.cos(3 * t + far * .16)
        want = .10 + .30 * whirl ** 3 + max(0, (far - 40) / 20) * .8
        if r.random() > want:
            continue
        n += 1
        X, Z = far * math.cos(t), far * math.sin(t)
        s = r.uniform(.34, .72)
        a = r.uniform(0, math.tau)
        lift = r.uniform(.03, .08)
        curl = r.uniform(.05, .16) * s if far > 46 else .03
        pts = []
        for u, v, z in ((-1.25, 0, 0), (-.1, .55, curl), (.72, .60, curl * 1.4), (.92, 0, curl * .3), (.72, -.60, curl * 1.4), (-.1, -.55, curl)):
            x, z_ = X + s * (u * math.cos(a) - v * math.sin(a)), Z + s * (u * math.sin(a) + v * math.cos(a))
            pts.append(tuple(spot(x, z_, b.h(x, z_) + lift + z)))
        f = [(0, 1, 5), (1, 4, 5), (1, 2, 4), (2, 3, 4)]
        p, q, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[5])
        if (q - p).cross(c - p).z < 0:
            f = [tuple(reversed(x)) for x in f]
        part = "Petals" + ("N" if Z < 0 else "S") + ("E" if X > 0 else "W")
        b.put(part, "fallen" if far < 47 else "petal", (pts, f), None, 80, shut=False)
    return b


PLOTS = {"north": north, "south": south, "hedge": hedge, "canopy": canopy, "throne": throne, "floor": floor}
VIEWS = [(94, -13, 9, 58, -8, 9, 60), (40, -6, 9, -54, 13, 9, 65), (-14, 4, 7, -54, 13, 11, 60), (-34, 10, 10, 50, -7, 8, 65),
         (10, 34, 12, -20, -56, 9, 65), (-10, -34, 12, 20, 56, 9, 65), (0, 100, 84, 0, -2, 0, 55), (-20, 22, 6, -58, 12, 12, 75)]
MAP = {"north": 2048, "south": 2048, "hedge": 2048}
