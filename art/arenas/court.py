"""Thorn Court: what the Golem left when he got up. The gatehouse in the north still has the hole he walked out of, in his
own outline, and his steps go from there to where he sleeps. The curtain wall and three towers stand broken round the rim,
the paving goes under in the earth, and the swords of those who came before are still where they fell."""
import math

import numpy as np
from mathutils import Matrix, Vector

from plot import *

R, DATUM = 72, 60.0
ground = Ground("court", DATUM)
GATE, GATE_R, GATE_WIDE, GATE_DEEP = -90, 68, 40, 6


def arc(plot, d0, r):
    return lambda u: plot.frame(d0 + math.degrees(u / r), r, h=0)


def stretch(d0, d1, r):
    return math.radians(d1 - d0) * r


def ring(plot, deg, far, size):
    """Round a tower's middle, x along the wall and y out of it."""
    c = plot.frame(deg, far, h=0)
    return lambda u: c @ rot(0, 0, -math.degrees(u / size)) @ at(0, size, 0)


# the Golem from in front, standing, and a little larger than he is: legs and fists, shoulders, then the arch over his head.
# height above the ground, half width west and east
BODY = ((0, 5.6, 5.6), (4.6, 5.5, 5.5), (6.2, 6.6, 6.6), (9.0, 7.0, 7.0), (12.2, 7.7, 7.7), (13.3, 7.2, 7.2), (13.8, 4.6, 4.3), (15.6, 4.4, 3.7),
        (17.4, 1.9, 3.1), (19.0, 1.1, 2.0), (20.4, -.1, .6))
# the roof of the tower that is still whole beside the arch
SPIRE = ((15.6, 4.4, -1.9), (16.2, 4.5, -2.0), (19.4, 3.3, -3.1))


def outline(h):
    """What is open at a height: from, to, measured from the middle of the gate."""
    if h > BODY[-1][0]:
        return []
    hs = [p[0] for p in BODY]
    jag = .22 * math.sin(h * 5.1) + .14 * math.sin(h * 11.7)
    whole = (-float(np.interp(h, hs, [p[1] for p in BODY])) - jag, float(np.interp(h, hs, [p[2] for p in BODY])) + jag * .8)
    if SPIRE[0][0] < h < SPIRE[-1][0]:
        hs = [p[0] for p in SPIRE]
        roof = (-float(np.interp(h, hs, [p[1] for p in SPIRE])), float(np.interp(h, hs, [p[2] for p in SPIRE])))
        if roof[1] < whole[0] - .4:
            return [roof, whole]
        return [(min(roof[0], whole[0]), whole[1])]
    return [whole]


def gate():
    b = Plot("CourtGate", ground)
    r = np.random.default_rng(4)
    base = b.h(*b.polar(GATE, GATE_R))
    line = lambda u: b.frame(GATE, GATE_R, h=0) @ at(u - GATE_WIDE / 2, 0, 0)

    H = GATE_WIDE / 2
    hole = lambda z: [(H + p, H + q) for p, q in outline(z - base)]

    def top(u):
        x = u - H
        if x > 16:
            return base + 10
        if x > 12.5:
            return base + 15.5
        if x > 10.6:
            return base + 21
        return base + (25.6 + (1.9 if (x + 40) % 5.4 < 3 else 0) if x > -16.5 else 22)

    def mat(a, q, z, h):
        near = any(min(abs(q - s), abs(a - e)) < .1 for s, e in hole(z + h / 2))
        return "scar" if near or (20 < z + h - base < 23 and abs((a + q) / 2 - H) < 2.2) else "stone"
    for part, lo, hi in (("GateWest", 0, 20), ("GateEast", 20, 40)):
        # one wall, cut in the middle so that each half streams and fades by itself
        half = lambda u, lo=lo: line(u + lo)
        rows = masonry(b, part, half, 20, GATE_DEEP, lambda u, lo=lo: top(u + lo), 11 + lo, 1.6, 3.2,
                       lambda z, lo=lo: [(p - lo, q - lo) for p, q in hole(z)], .22, lambda a, c, z, h, lo=lo: mat(a + lo, c + lo, z, h))
        bump(b, half, 20, GATE_DEEP, rows, 2)
    m = b.frame(GATE, GATE_R, h=0)
    # buttresses outside, each worn down to another height
    for x, tall, part in ((-17.6, 19, "GateWest"), (-11.4, 13, "GateWest"), (11.0, 16, "GateEast"), (17.0, 6.5, "GateEast")):
        for i in range(int(tall / 2.5)):
            deep = 4.4 - 3.0 * (i * 2.5 / tall)
            b.put(part, "stone", rough((2.9 - .08 * i, deep, 2.45), .24, i * 7 + int(x * 9) + 900), m @ at(x, GATE_DEEP / 2 + deep / 2 - .3, base - .4 + i * 2.5 + 1.2, rot(0, 0, r.uniform(-2, 2))), 30)
        b.solid(m @ at(x, GATE_DEEP / 2 + 1.3, base + tall / 2 - .4), (2.8, 2.8, tall))
    # a string course with the thorns of his arch on it, broken over the hole
    for x in np.arange(-19, 11, 1.95):
        if base + 23.2 < top(x + H):
            part = "GateWest" if x < 0 else "GateEast"
            b.put(part, "stone", rough((1.9, .9, .62), .14, int(x * 31) + 700), m @ at(x, GATE_DEEP / 2 + .3, base + 22.6), 30)
            if int((x + 40) / 1.95) % 2:
                b.put(part, "stone", tube([(0, 0, 0), (0, .9, .12), (0, 1.35, .85)], [.36, .25, 0], 4), m @ at(x, GATE_DEEP / 2 + .4, base + 22.7), 25)
    # the pins he hung on, and the roots that tore when he went
    for sx, w in ((-1, 6.0), (1, 6.0)):
        part = "GateWest" if sx < 0 else "GateEast"
        for z in (2.6, 9.4):
            b.put(part, "iron", rough((1.5, .55, .55), .1, int(z * 10), .03), m @ at(sx * (w - .1 + (z > 9) * .7), 1.2, base + z), 25)
            b.put(part, "iron", tube([(0, 0, -.55), (0, 0, .75)], [.24, .24], 6), m @ at(sx * (w - .8 + (z > 9) * .7), 1.2, base + z), 40)
        for k in range(7):
            z = (3.8, 6.4, 8.9, 11.6, 13.7, 14.8, 17.0)[k]
            o = abs(outline(z)[0 if sx < 0 else -1][0 if sx < 0 else 1])
            y = r.uniform(-1.8, 1.8)
            long = r.uniform(1.6, 3.4)
            p = [m @ Vector((sx * (o + .5), y, base + z)), m @ Vector((sx * (o - .5), y + .2, base + z + .1)), m @ Vector((sx * (o - 1.0), y + .3, base + z - long * .5)), m @ Vector((sx * (o - .8 + r.uniform(-.3, .3)), y, base + z - long))]
            b.put(part, "root", tube(curve(p, 6), [.34, .30, .24, .18, .11, 0], 5), None, 60)
    # two lamps that nobody has put out
    for x, part in ((-11.4, "GateWest"), (11.0, "GateEast")):
        z = base + (14.8 if x < 0 else 17.6)
        y = GATE_DEEP / 2 + 1.4
        b.put(part, "iron", tube(curve([(x, y - 1.4, z + 1.1), (x, y - .2, z + 1.9), (x, y + .7, z + 1.5)], 5), [.14] * 5, 5), m, 60)
        b.put(part, "iron", lathe([(0, 0), (.62, -.5), (.56, -.62)], 5), m @ at(x, y + .7, z + 1.3), 30)
        b.put(part, "iron", lathe([(.5, -.18), (.58, 0), (.2, .16), (0, .16)], 5), m @ at(x, y + .7, z - .75), 30)
        for k in range(4):
            t = k * math.pi / 2
            b.put(part, "iron", tube([(.5 * math.cos(t), .5 * math.sin(t), -.6), (.5 * math.cos(t), .5 * math.sin(t), .7)], [.07, .07], 4), m @ at(x, y + .7, z), 40)
        b.put("Glow", "glow", lathe([(0, -.55), (.27, -.2), (.22, .2), (0, .62)], 6), m @ at(x, y + .7, z), 60)
        b.light(m @ at(x, y + 1.2, z), 13)
    rubble(b, "GateEast", [(-71.5, 64.0, 3.0), (-70.5, 67.5, 2.4), (-74, 73.6, 3.6), (-71, 72, 2.4), (-76, 63.0, 1.7), (-79.5, 75, 2.0)], 21)
    rubble(b, "GateWest", [(-101, 75.4, 2.9), (-108, 73.5, 2.3), (-105, 63.4, 2.2), (-102, 62.8, 1.5)], 22)
    return b


def walls():
    b = Plot("CourtWalls", ground)

    def curtain(part, d0, d1, tall, seed, r=66.5, hole=None, deep=3.6, **more):
        line, long = arc(b, d0, r), stretch(d0, d1, r)
        level = lambda u: b.h(*b.polar(d0 + math.degrees(u / r), r))
        rows = masonry(b, part, line, long, deep, lambda u: level(u) + float(np.interp(u / long, *zip(*tall))), seed, 2.25, 4.0, hole, .30, loose=.5, bend=r, **more)
        bump(b, line, long, deep, rows, 3.6)
        return line, level, long

    # west of the gate: high at first, then down like a stair
    curtain("WallNW", -150, -118, ((0, 1.2), (.14, 4.4), (.34, 5.2), (.38, 9.6), (.60, 10.4), (.64, 15.4), (.86, 16.4), (.94, 11), (1, 6)), 31)
    # the window: the only arch that kept its point
    w0, w1, wr = 174, 146, 66.5
    long = stretch(w1, w0, wr)
    mid = long * .47
    foot = b.h(*b.polar(w1 + math.degrees(mid / wr), wr))

    def window(z):
        h = z - foot
        if h < 3.4 or h > 14.8:
            return []
        w = 3.7 if h < 8.8 else 3.7 * math.sqrt(max(0, 1 - ((h - 8.8) / 6.0) ** 1.7))
        return [(mid - w, mid + w)] if w > .3 else []
    line, level, _ = curtain("WallWest", w1, w0, ((0, 2.5), (.10, 5), (.20, 8.4), (.25, 17), (.42, 19.4), (.55, 19), (.69, 15.6), (.73, 9), (.9, 6.4), (1, 2.4)), 33, hole=window)
    m = line(mid)
    way = curve([(-4.1, 0, foot + 8.2), (-3.9, 0, foot + 11.4), (-2.2, 0, foot + 14.2), (0, 0, foot + 15.9)], 7)
    for sx in (1, -1):
        for i, (p, q) in enumerate(zip(way, way[1:])):
            c = [(p[k] + q[k]) / 2 for k in range(3)]
            tilt = math.degrees(math.atan2(q[0] - p[0], q[2] - p[2]))
            t = m @ at(sx * c[0], 0, c[2], rot(0, sx * tilt, 0))
            b.put("WallWest", "stone", rough((1.05 + .1 * (i % 2), 4.5, math.dist(p, q) - .03), .16, 60 + i + 9 * sx), t, 30)
            if i % 2:
                b.put("WallWest", "stone", tube([(0, 0, 0), (-sx * .7, 0, .1), (-sx * 1.05, 0, .8)], [.34, .24, 0], 4), t @ at(-sx * .4, -1.9, 0), 25)
    b.put("WallWest", "stone", rough((1.3, 4.7, 1.5), .2, 77, taper=1.25), m @ at(0, 0, foot + 16.0), 30)
    b.put("WallWest", "stone", rough((9.2, 4.6, .8), .16, 78), m @ at(0, 0, foot + 3.3), 30)
    # south: hardly more than a line of stones in the slope
    curtain("WallSouth", 88, 116, ((0, 1.8), (.15, 5.4), (.32, 5.0), (.36, 9.0), (.62, 9.8), (.66, 4.6), (1, 1.8)), 35, deep=3.2)
    curtain("WallSE", 20, 48, ((0, 9.8), (.2, 11.6), (.24, 15.4), (.44, 14.8), (.50, 8.4), (.74, 7), (1, 2)), 37)
    # east it holds back the hill
    curtain("WallEast", -39, -12, ((0, 15.6), (.18, 14.8), (.23, 10.2), (.5, 10.6), (.56, 6.4), (.8, 6.6), (1, 2.4)), 39)

    def tower(part, deg, far, size, tall, seed, deep=2.3, fill=None, hole=None, n=8):
        line, long = ring(b, deg, far, size), math.tau * size
        base = b.h(*b.polar(deg, far))
        rows = masonry(b, part, line, long, deep, lambda u: base + float(np.interp(u / long, *zip(*tall))), seed, 2.1, 3.3, hole, .26, loose=.4, bend=size)
        bump(b, line, long, deep, rows, long / n)
        c = b.frame(deg, far, h=0)
        if fill:
            # what fell in lies inside
            b.put(part, "stone", worn(lathe([(size - deep * .3, base - 2), (size - deep * .3, base + fill * .7), (size * .5, base + fill), (0, base + fill * 1.15)], 9), seed, .3), c, 30)
            wide = (size - deep * .4) * 1.9
            b.solid(c @ at(0, 0, base + fill * .8 / 2 - 1), (wide, wide, fill * .8 + 2), "drum")
        return base, c

    # the tall one: a tooth, open to the court, u 0 is away from it
    base, c = tower("TowerNE", -52, 71, 7.2, ((0, 31), (.10, 34), (.17, 33), (.24, 24), (.34, 15), (.41, 4.6), (.56, 4.4), (.64, 10), (.74, 20), (.80, 21), (.86, 28), (1, 31)), 41, fill=3.2,
                    hole=lambda z: [(20.6, 21.8)] if 15 < z - b.h(*b.polar(-52, 71)) < 20 else [])
    # joists of the floors that burnt
    for a, z, out in ((20, 13.2, 1.0), (-24, 13.0, .3), (48, 23.0, .6), (-10, 23.4, .2)):
        t = c @ rot(0, 0, a)
        b.put("TowerNE", "wood", rough((.7, 5.4, .7), .08, int(z * 9) + a, .06), t @ at(0, 2.6, base + z, rot(-6 * out, 0, 0)), 30)
    # the low one is a bowl for thorns, the third lies where it fell
    tower("TowerWest", 131, 69.0, 5.8, ((0, 11.4), (.2, 13), (.4, 6), (.52, 3), (.7, 7.4), (.86, 13.4), (1, 11.4)), 43, fill=3.6)
    tower("TowerSouth", 69, 69.0, 5.8, ((0, 4.6), (.3, 6.8), (.5, 3.4), (.72, 9.0), (.86, 9.4), (1, 4.6)), 45, fill=3.8)
    b0 = b.h(*b.polar(62, 80))
    lie = b.frame(63, 76.5, h=0) @ at(0, 0, b0 + 2.6, rot(0, 0, 24)) @ rot(-93, 0, 0)
    size, tall = 4.9, 15
    line = lambda u: lie @ rot(0, 0, math.degrees(u / size)) @ at(0, size, 0) if u else lie @ at(0, size, 0)
    masonry(b, "TowerFallen", line, math.tau * size, 2.0, lambda u: tall - 4.5 * (.5 + .5 * math.sin(u / size * 2 + 1)) ** 2, 47, 2.1, 3.2, None, .26, low=0, loose=.8, bend=-size, lying=True)
    b.put("TowerFallen", "stone", worn(lathe([(0, 3.0), (3.6, 3.2), (3.9, 6), (0, 6.6)], 9), 5, .35), lie, 30)
    b.solid(lie @ at(0, 0, 6.2), (9.6, 9.6, 12.6), "drum")
    # the columns that carried the walk round the court stand like his legs: a base, a drum, a cap with thorns
    for i, (deg, tall, whole, part) in enumerate(((-138, 9.5, 0, "WallNW"), (-128, 15.5, 1, "WallNW"), (152, 16.5, 1, "WallWest"), (169, 6.0, 0, "WallWest"), (93, 7.6, 0, "WallSouth"),
                                                  (109, 13.6, 1, "WallSouth"), (25, 15.2, 1, "WallSE"), (40, 5.2, 0, "WallSE"), (-20, 14.4, 1, "WallEast"), (-33, 8.4, 0, "WallEast"))):
        m = b.frame(deg, 63.5) @ rot((i * 37 % 7 - 3) * .8, (i * 53 % 7 - 3) * .9, i * 11)
        b.put(part, "stone2", rough((3.3, 3.3, 1.3), .2, 300 + i), m @ at(0, 0, .2), 30)
        z, k = .8, 0
        while z < tall:
            h = min(2.9 + .5 * ((i + k) % 3), tall - z + .6)
            broken = not whole and z + h >= tall
            b.put(part, ("stone", "stone3", "stone")[(i + k) % 3], worn(lathe([(1.16, 0), (1.24, .16), (1.2, h - .16), (1.12, h - .03 - (.5 if broken else 0))], 9, turn=k * .3), i * 9 + k, .13 if broken else .05), m @ at(.09 * ((i + k) % 3 - 1), 0, z, rot(0, 0, 0)), 34)
            z += h
            k += 1
        if whole:
            b.put(part, "stone2", rough((3.1, 3.1, 1.0), .24, 330 + i, taper=1.18), m @ at(0, 0, z + .4), 30)
            for c4 in range(4):
                t = c4 * math.pi / 2 + math.pi / 4
                b.put(part, "stone", tube([(1.5 * math.cos(t), 1.5 * math.sin(t), z + .4), (2.0 * math.cos(t), 2.0 * math.sin(t), z + .8), (2.15 * math.cos(t), 2.15 * math.sin(t), z + 1.9)], [.42, .3, 0], 4), m, 25)
        b.solid(m @ at(0, 0, z / 2), (2.3, 2.3, z + 1.4))
    rubble(b, "WallNW", [(-119, 65, 2.6), (-116, 69, 3.2), (-151.5, 67, 2.4), (-153, 64.6, 1.6), (-133, 62.6, 1.7), (-140, 70.5, 2.6)], 51)
    rubble(b, "WallWest", [(176.5, 65.5, 2.2), (144, 65, 2.4), (142.5, 68, 1.7), (160, 62.7, 1.8), (164, 71, 2.4)], 52)
    rubble(b, "WallSouth", [(119, 66.5, 2.2), (122, 64.5, 1.5), (86, 65.6, 2.2), (101, 70.4, 2.8), (97, 63.2, 1.4)], 53)
    rubble(b, "WallSE", [(50.5, 66.6, 2.6), (53, 64.6, 1.7), (17, 66.8, 2.4), (15, 69, 3.0), (36, 62.8, 1.9)], 54)
    rubble(b, "WallEast", [(-9.6, 67, 2.4), (-41.5, 65, 1.8), (-27, 63, 1.8), (-7.5, 69.6, 3.0)], 55)
    return b


def slab(plot, part, pts, lift, seed, mat="pave"):
    """A flag that follows the ground. pts: corners as X, Z, counted so that the top looks up."""
    r = np.random.default_rng(seed)
    pts = [(x + r.uniform(-.14, .14), z + r.uniform(-.14, .14)) for x, z in pts]
    n = len(pts)
    cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    tilt = r.uniform(-.018, .018, 2)
    y = lambda x, z: plot.h(x, z) + lift + (x - cx) * tilt[0] + (z - cz) * tilt[1]
    v = [tuple(spot(x, z, y(x, z))) for x, z in pts] + [tuple(spot(cx, cz, y(cx, cz)))]
    v += [tuple(spot(x, z, y(x, z) - .5)) for x, z in pts]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, n), (n + 1 + i, n + 1 + j, j, i)]
    a, b_, c = Vector(v[0]), Vector(v[1]), Vector(v[n])
    if (b_ - a).cross(c - a).z < 0:
        f = [tuple(reversed(q)) for q in f]
    plot.put(part, mat, (v, f), None, 30, shut=False)


STEPS = [(3.6, -55), (-3.4, -44), (3.4, -32.5), (-3.2, -21.5)]


def floor():
    b = Plot("CourtFloor", ground)
    r = np.random.default_rng(8)
    n = 0

    def lay(pts, keep, lift=None):
        nonlocal n
        n += 1
        x, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        if r.random() > keep:
            return
        part = "FloorOut" if z < -66 else "Floor" + ("N" if z < 0 else "S") + ("E" if x > 0 else "W")
        # where his feet came down the flags are in splinters
        if any(((x - sx) / 3.1) ** 2 + ((z - sz) / 4.0) ** 2 < 1 for sx, sz in STEPS):
            for i in range(len(pts)):
                if r.random() < .55:
                    p, q = pts[i], pts[(i + 1) % len(pts)]
                    t = r.uniform(.45, .8)
                    slab(b, part, [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), (x + (p[0] - x) * (1 - t), z + (p[1] - z) * (1 - t))], r.uniform(-.06, .05), n * 9 + i)
            return
        slab(b, part, pts, r.uniform(.03, .09) if lift is None else lift, n)
    cloud = lambda x, z: float(noise(np.array([[x / 15, z / 15, 0.0]]), 1, 61)[0])
    # the way in, from outside the gate to where he sleeps
    z = -99.0
    while z < -21:
        deep = r.uniform(3.0, 3.9)
        cuts = np.array([-8.4, -4.2, 0, 4.2, 8.4]) + r.uniform(-.8, .8, 5)
        for a, c in zip(cuts, cuts[1:]):
            edge = max(abs(a), abs(c)) > 6.5
            keep = (.50 if edge else .86) - max(0, (-z - 78) / 32) - (.25 if cloud((a + c) / 2, z) < .42 else 0)
            lay([(a + .13, z + .13), (c - .13, z + .13), (c - .13, z + deep - .13), (a + .13, z + deep - .13)], keep)
        z += deep
    # round him: two rings, and in them a sword of flags that points at the gate
    for r0, r1, count, keep in ((13.2, 16.6, 22, .74), (17.0, 20.6, 28, .58)):
        for i in range(count):
            t0, t1 = math.tau * (i + .03) / count, math.tau * (i + .97) / count
            tm = (t0 + t1) / 2
            lay([(q * math.cos(t), q * math.sin(t)) for q, t in ((r0, t0), (r0 + .1, tm), (r0, t1), (r1, t1), (r1 + .1, tm), (r1, t0))], keep if math.sin(tm) > -.93 else .95)
    for a, c, w, w2 in ((-12.4, -8.6, .2, 1.3), (-8.4, -4.8, 1.3, 1.4), (-4.6, -1.0, 1.4, 1.5), (-.8, 2.8, 1.5, 1.6), (5.2, 8.2, .8, .8)):
        lay([(-w, a), (w, a), (w2, c), (-w2, c)], 1, .08)
    for sx in (1, -1):
        lay([(sx * .2, 3.1), (sx * 4.6, 2.5), (sx * 4.8, 4.2), (sx * .2, 4.9)], 1, .08)
    lay([(-1.3, 9.2), (0, 8.5), (1.3, 9.2), (0, 10.6)], 1, .08)
    # the rest of the court: only where the earth has not taken it
    z = -60.0
    row = 0
    while z < 60:
        deep = r.uniform(3.2, 4.0)
        x = -62 + (row % 2) * 2.2
        while x < 62:
            wide = r.uniform(3.8, 5.2)
            cx, cz = x + wide / 2, z + deep / 2
            far = math.hypot(cx, cz)
            if 22.5 < far < 62.5 and not (abs(cx) < 10.5 and cz < 0):
                want = (cloud(cx, cz) - .445) * 5.6 + (.16 if far > 52 else 0)
                lay([(x + .15, z + .15), (x + wide - .15, z + .15), (x + wide - .15, z + deep - .15), (x + .15, z + deep - .15)], want)
            x += wide
        z += deep
        row += 1
    return b


def growth():
    b = Plot("CourtGrowth", ground)

    def over(part, deg, r0, pts, radii, seed, thorn=1.5, **more):
        """pts in the frame of the rim: along, outwards, up from the ground there."""
        m = b.frame(deg, r0)
        path = []
        for x, y, z in pts:
            low = b.drop(m, x, y)
            path.append(m @ Vector((x, y, low + z if z < 3 else z)))
        path = briar(b, part, path, radii, seed, thorn=thorn, inner=R * .86, segs=10, **more)
        # a young one climbs it
        n = len(path)
        coil = []
        for k, t in enumerate(np.linspace(0, .8, 9)):
            w = float(np.interp(t * (len(radii) - 1), range(len(radii)), radii))
            coil.append(Vector(path[int(t * (n - 1))]) + m.to_3x3() @ Vector((math.cos(k * 1.5 + seed), math.sin(k * 1.5 + seed), .3)) * (w * 1.08 + .22))
        briar(b, part, coil, [.42, .40, .32, .22, 0], seed + 60, 5, .8, 2.4, leaf=.5)
        return path

    # low tangles where wall and earth meet
    r = np.random.default_rng(77)
    for deg, part in ((-146, "BriarGate"), (-121, "BriarGate"), (149, "BriarWest"), (171, "BriarWest"), (89.5, "BriarSouth"), (114, "BriarSouth"), (22, "BriarSE"), (46, "BriarSE"), (-36.5, "BriarEast"), (-14, "BriarEast")):
        m = b.frame(deg, 65.2)
        for k in range(3):
            wide, y, tall, w = r.uniform(2.6, 4.6), r.uniform(-1.6, .2), r.uniform(2.2, 4.6), r.uniform(.26, .42)
            x = r.uniform(-1.6, 1.6)
            pts = [(x - wide, y + .4, -.6), (x - wide * .5, y - .6, tall * .8), (x + wide * .2, y - .3, tall), (x + wide * .8, y - .9, tall * .45), (x + wide, y, -.6)]
            briar(b, part, [m @ Vector((x_, y_, b.drop(m, x_, y_) + z_)) for x_, y_, z_ in pts], [w, w, w * .85, w * .7, w * .4], int(r.integers(1 << 30)), 5, 1.0, 1.5, leaf=.45)
    # beside the gate a briar has climbed the broken shoulder of the wall
    over("BriarGate", -72, 69, [(5, 4, -1), (1, 4.2, 6), (-3.5, 3.6, 13), (-7, 1.2, 19), (-10.5, 2.0, 24), (-13, 4.6, 21), (-12, 6.5, 16)], [1.7, 1.5, 1.2, .9, .6, .3, 0], 1, leaf=.6)
    over("BriarGate", -70, 66, [(3, 0, -1), (0, -3.6, 4), (-4, -3.0, 11), (-5.0, -1.4, 17), (-2, 1.4, 21.6)], [1.1, .95, .75, .45, 0], 2, leaf=.6)
    over("BriarGate", -108.5, 68, [(-7, 2, -1), (-5.2, -1, 7), (-1.4, -3.4, 14), (3.0, -3.2, 20), (7.0, 0, 26.4), (9.0, 4.6, 24), (8.0, 5.4, 18)], [1.6, 1.4, 1.15, .85, .55, .3, 0], 3, leaf=.6)
    # the bowl tower
    over("BriarWest", 131, 69, [(0, 0, 3.2), (3, -2.4, 12.5), (8.2, -5.0, 12.8), (11.6, -5.6, 3.8)], [1.9, 1.5, 1.0, 0], 4, leaf=.5)
    over("BriarWest", 131, 69, [(-1, 1, 3.2), (-3.4, -.6, 13.4), (-9.2, -2.6, 17.2), (-14.5, -3.4, 12.4), (-16.5, -3.6, 3.4)], [2.0, 1.7, 1.3, .8, 0], 5, leaf=.4)
    over("BriarWest", 131, 69, [(1, 2, 3), (2.4, 4.2, 12.6), (.4, 5.6, 20.8), (-3.6, 2.4, 26.4), (-6, -1, 24)], [1.5, 1.25, .9, .5, 0], 6, leaf=.4)
    # breaches in the west and south
    over("BriarSouth", 102, 68, [(-13, 3, -1), (-10, .4, 7.6), (-2.5, -2.4, 13.2), (5, -1.8, 11.2), (10.6, 1.8, -1)], [1.4, 1.7, 1.5, 1.3, .9], 7, leaf=.35)
    over("BriarSouth", 98, 67, [(6, 4, -1), (3, 0, 9.2), (-2.8, -3.4, 11), (-8.4, -3.8, 3.2)], [1.1, .95, .7, 0], 8, leaf=.35)
    over("BriarSE", 34, 68, [(-9, 3.4, -1), (-7, 1, 11), (.6, -2.8, 18.4), (8.4, -2.8, 12.8), (12.4, -3.4, 3.2)], [1.7, 1.55, 1.25, .8, 0], 9, leaf=.4)
    over("BriarSE", 41, 67, [(4, 3.6, -1), (2.4, 1, 9), (-2.6, -2.6, 11.4), (-7.4, -3.6, 3.4)], [1.1, .95, .65, 0], 10, leaf=.4)
    over("BriarEast", -25, 68, [(9, 3, -1), (7, .2, 11.4), (0, -3.0, 15.2), (-6.6, -2.6, 17.6), (-12.8, 1.6, 12.4)], [1.6, 1.45, 1.15, .75, 0], 11, leaf=.4)
    over("BriarEast", -52, 70, [(-3, -5, -1), (-1.4, -8.4, 7.4), (3.4, -7, 16), (6.0, -1, 25), (3, 5, 35), (-2.6, 4.6, 38), (-5, 1, 34)], [1.9, 1.7, 1.4, 1.05, .7, .35, 0], 12, leaf=.55)
    # the roots he pulled out of the wall when he stood up
    for i, (deg, r0, pts, w) in enumerate((
            (-82.5, 63.6, [(0, 2.4, 1.6), (.8, 0, 1.1), (1.8, -1.6, .2), (4.6, -1.8, -.4)], .55), (-98, 63.4, [(0, 2.4, 2.2), (-1, 0, 1.4), (-2.6, -1.4, .4), (-6, -1.2, -.5)], .62),
            (-81.5, 72, [(0, -1.6, 1.6), (1, .8, 1.0), (3, 2.4, .1), (6, 3.8, -.6)], .55), (-98.6, 72, [(0, -1.6, 2.0), (-.6, .8, 1.2), (-2.4, 3, .1), (-3, 6.2, -.6)], .6))):
        m = b.frame(deg, r0)
        b.put("Roots", "root", tube(curve([m @ Vector((x, y, b.drop(m, x, y) + z)) for x, y, z in pts], 8), [w, w * 1.1, w, w * .9, w * .8, w * .6, w * .4, .1], 6), None, 60)
    # ivy on the outer face of the gate
    m = b.frame(GATE, GATE_R, h=0)
    base = b.h(*b.polar(GATE, GATE_R))
    r = np.random.default_rng(5)
    for x0, z0, long, bow in ((-15.2, 25, 15, 1.8), (-13.4, 23, 9, -1.2), (-8.6, 27, 10.5, -1.4), (-5.6, 26, 7.5, 1.1), (-.6, 27, 5.2, .8), (3.4, 26, 7.2, -.9), (7.4, 26, 12, 1.0), (9.4, 25, 7, -.8), (14.2, 15, 11, -1.2)):
        path = [m @ Vector((x0 + bow * math.sin(t * 4.6) * t, GATE_DEEP / 2 + .30 + (1.0 if abs(z0 - long * t - 22.6) < .8 else 0), base + z0 - long * t)) for t in np.linspace(0, 1, 9)]
        b.put("Ivy", "vine", tube(path, [.20, .20, .18, .17, .15, .13, .11, .08, 0], 4), None, 60)
        for i in range(1, 9):
            for side in (1, -1):
                p = Vector(path[i])
                d = m.to_3x3() @ Vector((side * r.uniform(.5, 1), .42, -r.uniform(.2, .9)))
                b.put("Ivy", "leaf", lock([p, p + d * .85 + m.to_3x3() @ Vector((0, .2, .1)), p + d * 1.75], .60, 2, .22), None, 30)
    # those who came before: along the way in, at the breaches, one high in the wall
    blades = (("great", -84.6, 79, 1.05, 9, 14, "SwordsNorth"), ("long", -96.8, 78, 1.0, -12, -6, "SwordsNorth"), ("katana", -83.6, 88, 1.0, -10, 30, "SwordsNorth"),
              ("claymore", -96.0, 87, 1.0, 13, 8, "SwordsNorth"), ("falchion", -84.8, 96, 1.0, 16, -20, "SwordsNorth"), ("rapier", -94.6, 95.5, 1.0, -8, 40, "SwordsNorth"),
              ("claymore", -64, 65.5, 1.1, 12, 30, "SwordsEast"), ("long", 4, 66, 1.05, -9, 70, "SwordsEast"), ("leaf", 9.5, 68.5, 1.1, 14, 96, "SwordsEast"), ("great", -4, 70, 1.15, 10, 80, "SwordsEast"),
              ("katana", 56, 65, 1.0, 15, 20, "SwordsSouth"), ("great", 80, 65.5, 1.1, -12, 12, "SwordsSouth"), ("falchion", 122, 68.5, 1.0, 14, -30, "SwordsSouth"),
              ("long", -160, 64.5, 1.05, 10, 20, "SwordsWest"), ("claymore", -167, 66.5, 1.0, -14, 60, "SwordsWest"), ("rapier", -115, 64.6, 1.0, 11, 15, "SwordsWest"))
    for i, (kind, deg, far, big, lean, turn, part) in enumerate(blades):
        m = b.frame(deg, far) @ rot(0, 0, turn) @ rot(lean * .5, lean, 0)
        sword(b, part, kind, m, big, wrap=i if i % 3 == 0 else None)
        long, w = BLADES[kind][0] * .84 * big, BLADES[kind][1] * big
        b.solid(m @ at(0, 0, long / 2), (w * 2, .5, long))
    # the biggest of them went through the window wall
    m = b.frame(153.2, 66.4) @ at(0, 0, 11.4) @ rot(-64, 0, 14)
    sword(b, "SwordsWest", "great", m @ at(0, 0, 1.0), 1.25)
    return b


PLOTS = {"gate": gate, "walls": walls, "floor": floor, "growth": growth}
MOSSY = {"gate": .56, "walls": .44}
# X, Z and height of the eye, what it looks at, field of view
VIEWS = [(0, -106, 9, 0, -66, 11, 65), (0, -80, 8, 0, 0, 9, 60), (0, 34, 14, 0, -66, 9, 70), (30, 22, 10, -60, -4, 9, 70), (-30, 18, 10, 60, -14, 9, 70),
         (14, -34, 10, -20, 66, 6, 70), (0, 118, 100, 0, -4, 0, 55), (14, -92, 7, -6, -66, 13, 70)]
MAP = {"walls": 2048}
