"""The tower gate on the plaza of Aster: an arch of the city's stone that was shut before the city was built round it.

python3 art/gate/gate.py [--size 2048]     the kit, its colour map and its card (then art/arenas/data.py)
python3 art/gate/gate.py --shots           pictures by day and by night, with the golem behind the bars

It stands at the origin on flat paving and looks to -y (-z in the game). Between the front wall and the back wall is a
room for the mist; the back is a blind arch, so nobody ever sees the room from behind. The leaves, the sword that bolts
them, the lock and the mist are parts of their own: client/TowerGate moves them."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# art/ has a kit.py of its own, so it comes last
sys.path[:0] = [os.path.join(HERE, "..", "arenas"), os.path.join(HERE, "..", "mobs")]
sys.path.append(os.path.join(HERE, ".."))

HALF, OFF, SPRING = 4.1, .9, 7.8        # half the opening, how far each arc's centre lies beyond the middle, where they start
R = HALF + OFF
SIDE, FRONT, TOP = 6.8, 3.6, 14.0       # half the width and half the depth of the walls, and where they end
DOOR = -2.75                            # the middle of the leaves
NOTCH = 4                               # the stone of the arch the shard falls out of


def half(h, more=0.0):
    """Half the width of the opening at a height, with a ring of so many studs round it."""
    if h <= SPRING:
        return HALF + more
    q = (R + more) ** 2 - (h - SPRING) ** 2
    return max(math.sqrt(q) - OFF, 0) if q > 0 else 0


def rise(x, more=0.0):
    """How high the opening is x studs from the middle."""
    return SPRING + math.sqrt(max((R + more) ** 2 - (abs(x) + OFF) ** 2, 0))


def make():
    import numpy as np
    from mathutils import Matrix, Vector

    import plot
    from plot import at, block, box, curve, lathe, masonry, rot, rough, sword, tube, worn, leaves

    flat = {"half": 60, "step": 60, "rows": [[0] * 3] * 3}
    plot.GROUND["gate"] = {"fine": dict(flat), "wide": dict(flat), "middle": [0, 0]}
    b = plot.Plot("TowerGate", plot.Ground("gate", 0))
    r = np.random.default_rng(11)

    def slab(size, bevel, seed, wear=.04, bare="flrtb"):
        """A stone that lies: its top is the pillowed side, underneath it is open. t is its side towards +y, b towards -y."""
        return plot.turned(block(size[0], size[2], size[1], bevel, bare, seed, wear), rot(-90, 0, 0))

    # ---- walls: the front with its opening, the back, and the two sides between them
    ring = .85
    hole = lambda h: [(SIDE - half(h, ring), SIDE + half(h, ring))] if half(h, ring) > .5 else []
    level = lambda u: TOP
    dark = lambda a, z_, z, h: "dark" if z < 1.6 else "stone"
    for y, seed, deep in ((-2.95, 3, 1.3), (3.0, 4, 1.2)):
        masonry(b, "Walls", lambda u, y=y: at(u - SIDE, y, 0), SIDE * 2, deep, level, seed, 1.5, 2.6, hole, .16, dark, low=-.3)
    for sx in (-1, 1):
        turn = rot(0, 0, 90)
        masonry(b, "Walls", lambda u: at(sx * (SIDE - .65), u - 2.3, 0, turn), 4.7, 1.3, level, 7 + sx, 1.5, 2.5, None, .16, dark, low=-.3)
    # the blind arch behind: older stone, set back
    masonry(b, "Back", lambda u: at(u - HALF - .6, 3.0, 0), HALF * 2 + 1.2, .7, lambda u: rise(u - HALF - .6, .6), 21, 1.25, 2.1, None, .12, "dark", low=-.3)

    # nobody ever sees the room from inside
    room = lambda v: abs(v[0]) < SIDE - 1.1 and -2.45 < v[1] < 2.75 and v[2] < TOP + .5
    for part in ("Walls", "Back"):
        for i, (mat, (v, f), smooth) in enumerate(b.parts[part]):
            left = [q for q in f if not all(room(v[k]) for k in q)]
            open_ = b.loose.pop(id(b.parts[part][i]))
            b.parts[part][i] = (mat, (v, left), smooth)
            b.loose[id(b.parts[part][i])] = open_

    # a core of mortar in the middle of every wall, so that no light of the mist comes out between two stones
    x, back, front, top = SIDE - .4, 3.02, -3.05, TOP + .35
    v, f = [], []
    def face(*p):
        f.append(tuple(range(len(v), len(v) + len(p))))
        v.extend(p)
    face((x, back, -.2), (-x, back, -.2), (-x, back, top), (x, back, top))
    face((x, front, -.2), (x, back, -.2), (x, back, top), (x, front, top))
    face((-x, back, -.2), (-x, front, -.2), (-x, front, top), (-x, back, top))
    face((-x, front, top), (x, front, top), (x, back, top), (-x, back, top))
    steps = [-.2, SPRING] + [float(q) for q in np.linspace(SPRING + 1, rise(0, .45) - .02, 6)] + [top]
    for p, q in zip(steps, steps[1:]):
        for sx in (-1, 1):
            e = [(sx * half(p, .45), front, p), (sx * x, front, p), (sx * x, front, q), (sx * half(q, .45), front, q)]
            face(*(e if sx > 0 else reversed(e)))
    b.put("Walls", "mortar", (v, f), None, 20, shut=False)
    b.put("Walls", "hole", ([(-4.9, -2.6, .03), (4.9, -2.6, .03), (4.9, 2.6, .03), (-4.9, 2.6, .03)], [(0, 1, 2, 3)]), None, 20, shut=False)

    # ---- the ring of each arch and its jambs
    for y, part, face in ((-3.25, "Walls", -1), (3.25, "Back", 1)):
        mid = R + .48
        end = math.acos(OFF / mid)
        n = 7
        for sx in (-1, 1):
            z = -.2
            for i in range(6):
                h = (SPRING + .2) / 6
                w = 1.55 if i % 2 else 1.05
                b.put(part, "trim" if i % 2 else "dark", rough((w, 1.5 if i % 2 else 1.36, h - .03), .11, i * 3 + sx + 40, .035), at(sx * (HALF + w / 2), y, z + h / 2), 30)
                z += h
            for i in range(n):
                t = end * (i + .5) / n
                p = at(sx * (mid * math.cos(t) - OFF), y, SPRING + mid * math.sin(t))
                m = Matrix(((math.sin(t), 0, -sx * math.cos(t)), (0, 1, 0), (sx * math.cos(t), 0, math.sin(t)))).to_4x4()
                # its axes as rows: along the arc, through the wall, outwards
                m = Matrix(((math.sin(t), 0, sx * math.cos(t)), (0, 1, 0), (-sx * math.cos(t), 0, math.sin(t)))).to_4x4()
                wide = end / n * mid - .03
                tall = 1.02 if i % 2 else 1.2
                pinch = end / n * tall / 4
                hurt = face < 0 and sx > 0 and i == NOTCH
                shape = block(wide, 1.36 if i % 2 else 1.5, tall, .10, "lrtbfk", i * 5 + sx + 60, .03, slant=((pinch, -pinch), (-pinch, pinch)))
                if hurt:
                    # a splinter as long as a hand is missing from its face
                    b.put(part, "scar", block(wide, .9, tall, .10, "lrtbfk", 9, .05, slant=((pinch, -pinch), (-pinch, pinch))), p @ m @ at(0, .25, 0), 30)
                    for k in (-1, 1):
                        b.put(part, "trim", rough((wide * .30, .62, tall * (.94 if k > 0 else .8)), .10, 70 + k, .07), p @ m @ at(k * wide * .36, -.36, .02, rot(0, k * 9, 0)), 30)
                else:
                    b.put(part, "trim" if i % 2 else "stone", shape, p @ m, 30)
        key = at(0, y + face * .12, SPRING + mid * math.sin(end) + .25)
        b.put(part, "trim", rough((1.35, 1.7, 1.75), .14, 90, .03, 1.28), key, 30)
        b.put(part, "gem", lathe([(0, .30), (.24, .22), (.42, 0), (.36, -.1)], 8), key @ at(0, face * .84, .1) @ rot(-90 * face, 0, 0), 20)
        b.put(part, "gold", tube([(.46 * math.cos(a), 0, .46 * math.sin(a)) for a in np.linspace(0, math.tau, 13)[:-1]], .075, 5, closed=True), key @ at(0, face * .86, .1), 50)

    # ---- the foot: a plinth with worn corners, buttresses like two sheathed blades on each side
    for sx in (-1, 1):
        for y in (-3.35, 3.35):
            b.put("Walls", "dark", rough((3.0, 1.75, 1.5), .22, int(50 + sx + y), .05, .95), at(sx * (SIDE - 1.15), y, .55), 30)
        for k in range(3):
            b.put("Walls", "dark", rough((1.1, 1.66, 1.3), .18, 55 + sx * 4 + k, .05, .93), at(sx * (SIDE + .22), (k - 1) * 1.78, .45), 30)
        for y in (-1.45, 1.45):
            b.put("Walls", "trim", rough((.75, 1.15, 7.0), .12, int(61 + sx * 2 + y), .03, .92), at(sx * (SIDE + .28), y, 4.4), 30)
            b.put("Walls", "trim", lathe([(.80, 0), (.72, .25), (0, 2.1)], 4, math.pi / 4, 1), at(sx * (SIDE + .22), y, 7.88) @ Matrix.Diagonal((.62, 1, 1, 1)), 25)
            b.put("Walls", "gold", box((.34, 2.1, .30), .06), at(sx * (SIDE + .62), y, 2.3), 30)
        # a string of stones where the arch springs
        b.put("Walls", "trim", rough((1.75, .42, .42), .10, 63 + sx, .03), at(sx * (SIDE - .75), -3.72, SPRING + .15), 30)
        b.put("Walls", "trim", rough((1.75, .42, .42), .10, 65 + sx, .03), at(sx * (SIDE - .75), 3.72, SPRING + .15), 30)

    # ---- the crown: cornice, a roof of the city's teal, a gable at each end, four pinnacles
    for y in (-3.72, 3.72):
        cuts = np.linspace(-SIDE - .35, SIDE + .35, 7)
        for i, (p, q) in enumerate(zip(cuts, cuts[1:])):
            b.put("Crown", "trim", rough((q - p - .04, .95, .62), .12, i + 100, .03), at((p + q) / 2, y, TOP + .2), 30)
            b.put("Crown", "dark", box((.5, .7, .55), 0, 1.2), at((p + q) / 2, y * .985, TOP - .36), 30)
    for sx in (-1, 1):
        for k in range(3):
            b.put("Crown", "trim", rough((.95, 2.1, .62), .12, k + 110 + sx, .03), at(sx * (SIDE + .05), (k - 1) * 2.12, TOP + .2), 30)
        z = TOP + .5
        for i, w in enumerate((6.1, 4.3, 2.5)):
            b.put("Crown", "stone", rough((.9, w, .82), .12, 130 + i + sx, .04), at(sx * (SIDE - .45), 0, z + .4), 30)
            z += .8
        b.put("Crown", "trim", rough((1.05, 1.0, .9), .14, 140 + sx, .03, .7), at(sx * (SIDE - .45), 0, z + .35), 30)
        for y in (-3.5, 3.5):
            c = at(sx * (SIDE - .1), y, TOP + .5)
            b.put("Crown", "stone", rough((1.15, 1.15, 1.2), .12, int(145 + sx + y), .03), c @ at(0, 0, .55), 30)
            b.put("Crown", "roof", lathe([(1.0, 0), (.92, .14), (.40, 1.05), (.10, 1.95)], 4, math.pi / 4), c @ at(0, 0, 1.12), 25)
            b.put("Crown", "gold", lathe([(.10, 0), (.18, .16), (.07, .34), (0, .72)], 6), c @ at(0, 0, 3.0), 40)
    pitch = math.atan2(2.75, 3.45)
    long = math.hypot(2.75, 3.45)
    for s in (-1, 1):
        rows = 5
        for i in range(rows):
            n = 9
            for k in range(n):
                w = (SIDE - .95) * 2 / n
                x = -(SIDE - .95) + w * (k + .5 + (.22 if i % 2 else -.02))
                d = long * (1 - (i + .5) / rows)
                m = at(x, s * d * math.cos(pitch), TOP + .55 + (long - d) * math.sin(pitch)) @ rot(-s * math.degrees(pitch), 0, 0)
                b.put("Crown", ("roof", "roof2", "roof")[int(r.integers(3))], slab((w - .05, long / rows + .34, .24), .07, int(r.integers(1 << 30)), .03, "flr" + ("b" if s < 0 else "t")), m @ at(0, 0, .12 + r.uniform(0, .05), rot(-s * 4, 0, r.uniform(-2, 2))), 30, shut=False)
    ridge = TOP + .55 + 2.75
    for k in range(6):
        b.put("Crown", "roof2", lathe([(.30, -1.04), (.34, .98), (.40, 1.0), (.38, 1.1)], 7), at((k - 2.5) * 1.98, 0, ridge + .12) @ rot(0, 90, 0), 40)

    # ---- the sign of the gate: a sword that stands in a ring of magic. Of metal over the front, cut in stone behind
    def sign(part, m, s, metal):
        gold, blade = ("gold", "steel") if metal else ("trim", "trim")
        circle = lambda q, w, mat: b.put(part, mat, tube([(q * math.cos(a), 0, q * math.sin(a)) for a in np.linspace(0, math.tau, 25)[:-1]], w, 5, closed=True), m, 50)
        circle(1.62 * s, .15 * s, gold)
        b.put(part, "enamel", lathe([(1.52 * s, 0), (1.52 * s, .16)], 22), m @ rot(90, 0, 0) @ at(0, 0, -.12), 30)
        for i in range(8):
            a = math.tau * i / 8 + math.tau / 16
            d = Vector((math.cos(a), 0, math.sin(a)))
            b.put(part, gold, tube([d * .62 * s, d * 1.0 * s, d * 1.40 * s], [0, .10 * s, 0], 4), m, 25)
        w, tip, top = .24 * s, -2.75 * s, 1.0 * s
        v = [(0, 0, tip)]
        for z, k in ((tip + .7 * s, 1), (top, 1.12)):
            v += [(w * k, 0, z), (0, -.17 * s, z), (-w * k, 0, z), (0, .17 * s, z)]
        f = [(0, 1 + i, 1 + (i + 1) % 4) for i in range(4)] + [(1 + i, 5 + i, 5 + (i + 1) % 4, 1 + (i + 1) % 4) for i in range(4)] + [(5, 6, 7, 8)]
        b.put(part, blade, (v, f), m @ at(0, -.16, 0), 20)
        b.put(part, gold, tube([(-.95 * s, 0, top + .16 * s), (0, 0, top), (.95 * s, 0, top + .16 * s)], [.10 * s, .17 * s, .10 * s], 5), m @ at(0, -.16, 0), 40)
        b.put(part, "grip" if metal else "trim", tube([(0, 0, top), (0, 0, top + .82 * s)], .12 * s, 6), m @ at(0, -.16, 0), 50)
        b.put(part, gold, lathe([(0, -.2 * s), (.21 * s, 0), (0, .2 * s)], 6), m @ at(0, -.16, top + .95 * s), 40)

    # a gable of its own carries it, in front of the roof
    b.put("Crown", "stone", rough((4.3, 1.0, 2.1), .16, 150, .04, .92), at(0, -3.45, TOP + 1.2), 30)
    b.put("Crown", "stone", rough((3.0, 1.0, 1.1), .16, 151, .04, .62), at(0, -3.45, TOP + 2.75), 30)
    for sx in (-1, 1):
        b.put("Crown", "trim", rough((2.75, 1.25, .36), .10, 152 + sx, .03), at(sx * 1.17, -3.45, TOP + 2.93, rot(0, sx * 38, 0)), 30)
    sign("Crown", at(0, -4.02, TOP + 1.42), .92, True)
    sign("Back", at(0, 2.55 + 1.0, 7.4) @ rot(0, 0, 180), 1.75, False)

    # ---- the leaves
    for name, sx in (("LeafLeft", 1), ("LeafRight", -1)):
        ends = np.linspace(.05, HALF - .04, 6)
        for i, (p, q) in enumerate(zip(ends, ends[1:])):
            h = 3.45 + r.uniform(-.04, .04)
            b.put(name, ("wood", "wood2")[i % 2], rough((q - p - .035, .42 + r.uniform(-.05, .05), h), .06, 160 + i + sx * 9, .02), at(sx * (p + q) / 2, DOOR, .06 + h / 2), 30)
        b.put(name, "wood2", rough((HALF - .1, .62, .62), .09, 170 + sx, .025), at(sx * (HALF / 2 + .02), DOOR, 3.78), 30)
        b.put(name, "wood2", rough((HALF - .1, .56, .5), .08, 172 + sx, .025), at(sx * (HALF / 2 + .02), DOOR, .31), 30)
        b.put(name, "wood2", box((HALF - .06, .10, 3.6)), at(sx * HALF / 2, DOOR + .20, 1.88), 30)
        # straps that end in the point of a blade
        for z in (.98, 3.80):
            v = [(HALF - .08, -.2), (1.2, -.15), (.55, 0), (1.2, .15), (HALF - .08, .2)]
            y0, y1 = DOOR - .40, DOOR - .28
            pts = [(sx * x, y0, z + h) for x, h in v] + [(sx * x, y1, z + h) for x, h in v]
            n = len(v)
            f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
            b.put(name, "iron", (pts, f), None, 25)
            for x in (1.35, 2.2, 3.05, 3.8):
                b.put(name, "iron", lathe([(.12, 0), (.08, .09), (0, .11)], 6), at(sx * x, y0 + .02, z, rot(90, 0, 0)), 40)
        # the frame of the window follows the arch, bars stand in it, two flat ones run across
        way = [(sx * .10, DOOR, 4.05), (sx * .10, DOOR, 6.2)] + [(sx * .10, DOOR, 8.6), (sx * .10, DOOR, rise(.1) - .22)]
        b.put(name, "iron", tube(way, .115, 4), None, 40)
        arc = [(sx * (HALF - .16), DOOR, 4.05), (sx * (HALF - .16), DOOR, 6.0)] + [(sx * (half(h, -.16)), DOOR, h) for h in np.linspace(SPRING, rise(.12, -.16), 9)]
        b.put(name, "iron", tube(arc, .17, 4), None, 50)
        for x in (1.08, 2.08, 3.06):
            top = rise(x) - .22
            b.put(name, "iron", tube([(sx * x, DOOR, 4.0), (sx * x, DOOR - .02, 6.4), (sx * x, DOOR, top)], .105, 6), None, 60)
            b.put(name, "iron", lathe([(.105, 0), (.23, .16), (.105, .32)], 6), at(sx * x, DOOR, 4.08), 40)
        for z in (6.9, 9.7):
            w = half(z) - .12
            b.put(name, "iron", box((w - .05, .12, .26), .03), at(sx * (w / 2 + .05), DOOR - .10, z), 30)
            for x in (1.08, 2.08, 3.06):
                if x < w - .1:
                    b.put(name, "iron", box((.34, .12, .36), .04), at(sx * x, DOOR - .16, z), 30)

    # ---- one great sword lies across both leaves in four staples
    z0 = 2.45
    for x in (-5.5, 5.5):
        b.put("Walls", "iron", box((.34, .62, .28), .05), at(x, -3.95, z0 - .72), 30)
        b.put("Walls", "iron", box((.34, .16, 1.7), .05), at(x, -4.42, z0 - .02), 30)
        b.put("Walls", "iron", box((.34, .72, .28), .05), at(x, -3.95, z0 + .72), 30)
    for name, x in (("LeafLeft", 2.6), ("LeafRight", -2.6)):
        for dz in (-.68, .68):
            b.put(name, "iron", box((.30, 1.45, .22), .04), at(x, -3.70, z0 + dz), 30)
        b.put(name, "iron", box((.30, .16, 1.58), .04), at(x, -4.42, z0), 30)
    s = 1.0
    # the origin of a sword is where it would enter the ground
    sword(b, "Bolt", "great", at(-4.45, -4.12, z0) @ rot(0, 90, 0), s)

    # ---- chain and lock
    def chain(part, path, size):
        total = sum(math.dist(p, q) for p, q in zip(path, path[1:]))
        n = max(2, int(total / (size * 1.28)))
        way = curve(path, n + 1)
        for i, (p, q) in enumerate(zip(way, way[1:])):
            c, d = (Vector(p) + Vector(q)) / 2, (Vector(q) - Vector(p)).normalized()
            m = Matrix.Translation(c) @ d.to_track_quat("X", "Z").to_matrix().to_4x4() @ rot(90 * (i % 2) + 20, 0, 0)
            l, w = size * .92, size * .46
            b.put(part, "iron", tube([(l * .9, 0, 0), (l * .45, w, 0), (-l * .45, w, 0), (-l * .9, 0, 0), (-l * .45, -w, 0), (l * .45, -w, 0)], size * .17, 4, closed=True), m, 60)
    for sx in (-1, 1):
        b.put("Walls", "iron", tube([(.42 * math.cos(a), 0, .42 * math.sin(a)) for a in np.linspace(0, math.tau, 9)[:-1]], .11, 4, closed=True), at(sx * 4.75, -4.08, 4.75), 50)
        b.put("Walls", "iron", lathe([(.34, 0), (.26, .16), (0, .22)], 7), at(sx * 4.75, -3.92, 5.05, rot(90, 0, 0)), 40)
        chain("Lock", [(sx * 4.75, -4.18, 4.4), (sx * 3.4, -4.55, 2.95), (sx * 1.7, -4.72, 2.05), (sx * .34, -4.66, 1.78)], .46)
    L = at(0, -4.66, .98)
    b.put("Lock", "iron", tube([(-.36, 0, .35), (-.38, 0, .75), (-.22, 0, 1.02), (.22, 0, 1.02), (.38, 0, .75), (.36, 0, .35)], .12, 6), L, 50)
    b.put("Lock", "iron", rough((1.36, .52, 1.12), .15, 180, .02, 1.08), L, 35)
    b.put("Lock", "gold", rough((.98, .10, .82), .06, 181, .01), L @ at(0, -.28, -.02), 30)
    b.put("Lock", "hole", lathe([(0, 0), (.13, 0), (.13, .05), (0, .05)], 7), L @ at(0, -.31, -.06, rot(90, 0, 0)), 30)
    b.put("Lock", "hole", rough((.12, .05, .30), .01, 1, 0), L @ at(0, -.345, -.24), 30)
    for sx in (-1, 1):
        # two rivets under heavy lids: it has been sulking for a long time
        b.put("Lock", "iron", lathe([(.12, 0), (.09, .06), (0, .09)], 6), L @ at(sx * .29, -.32, .13, rot(90, 0, 0)), 40)
        b.put("Lock", "iron", rough((.36, .13, .11), .03, 2, 0), L @ at(sx * .29, -.38, .23, rot(0, sx * 16, 0)), 30)

    # ---- what the mist hangs on: a curtain round the back of the room, seen from the front only
    cols, tall = 9, (0, 4.5, 9, 12.6)
    grid = []
    for z in tall:
        grid.append([(4.95 * math.sin(a), 1.95 - 3.7 * (1 - math.cos(a)) ** 1.1 * .95, z) for a in np.linspace(-math.pi / 2, math.pi / 2, cols)])
    grid.append([(x * .9, min(y, 1.95) * .4 - 1.4, 13.5) for x, y, _ in grid[-1]])
    grid.append([(x * .9, -2.4, 13.3) for x, y, _ in grid[-1]])
    tall += (0, 0)
    v = [p for row in grid for p in row]
    f = [(k * cols + i, k * cols + i + 1, (k + 1) * cols + i + 1, (k + 1) * cols + i) for k in range(len(tall) - 1) for i in range(cols - 1)]
    b.put("Mist", "glow", (v, f), None, 80, shut=False)

    # ---- the ground: slabs that the gate has pressed out of their bed, chips, a root that came under the door
    q = np.random.default_rng(6)
    for i in range(38):
        W, D = SIDE + .9, FRONT + 1.0
        run = [(2 * W, (-W, -D), (1, 0)), (2 * D, (W, -D), (0, 1)), (2 * W, (W, D), (-1, 0)), (2 * D, (-W, D), (0, -1))]
        u = i / 38 * 4 * (W + D)
        for lg, o, d in run:
            if u < lg:
                break
            u -= lg
        x, y = o[0] + d[0] * u, o[1] + d[1] * u
        out = Vector((d[1], -d[0]))
        far = q.uniform(-.1, .9)
        x, y = x + out.x * far, y + out.y * far
        size = (q.uniform(1.1, 1.9), q.uniform(.9, 1.5), .34)
        b.put("FloorPave", ("pave", "pave2")[i % 2], slab(size, .07, 200 + i, .05), at(x, y, q.uniform(-.09, .05), rot(q.uniform(-4, 4), q.uniform(-4, 4), math.degrees(math.atan2(d[1], d[0])) + q.uniform(-9, 9))), 30, shut=False)
    for x, y, s in ((5.9, -5.3, .8), (6.7, -4.9, .5), (-6.4, -5.1, .55), (-8.9, 1.2, .7), (8.8, 3.0, .6), (-3.0, 4.9, .6), (3.2, -4.7, .32), (2.6, -5.2, .22)):
        b.put("FloorPave", "stone", rough((s * 1.3, s, s * .8), s * .13, int(abs(x * 7 + y)) + 3, s * .06), at(x, y, s * .26, rot(q.uniform(-20, 20), q.uniform(-20, 20), q.uniform(0, 360))), 30)
    for pts, rr in (([(-1.0, -2.6, .10), (-1.5, -3.5, .16), (-2.8, -4.3, .12), (-3.7, -5.4, .10), (-5.0, -5.6, .02)], (.26, .24, .20, .13, 0)),
                    ([(-1.6, -3.5, .14), (-1.4, -4.5, .12), (-.5, -5.4, .08), (-.4, -6.2, 0)], (.17, .15, .10, 0)),
                    ([(-4.4, -3.9, .1), (-4.9, -4.12, 1.5), (-4.5, -4.12, 3.4), (-5.0, -4.05, 5.4), (-4.6, -4.1, 7.0)], (.24, .20, .16, .10, 0)),
                    ([(-2.8, -4.3, .12), (-3.8, -4.2, .15), (-4.4, -3.95, .4), (-4.8, -4.1, 1.2)], (.17, .19, .20, .16))):
        path = curve(pts, 9)
        b.put("FloorPave", "root", tube(path, [float(x) for x in np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, len(rr)), rr)], 6), None, 70)
        for i in (2, 4, 6):
            d = Vector((q.uniform(-.6, .6), -.5, .7)).normalized()
            p = Vector(path[i])
            b.put("FloorPave", "root", tube([p, p + d * .42], [.09, 0], 4), None, 30)
        for i in (3, 5, 7):
            leaves(b, "FloorPave", path[i], (q.uniform(-1, 1), -.6, .5), .42, q, 2)

    # ---- what stops a body: exactly the walls and the leaves, a little less than the ornaments
    for sx in (-1, 1):
        b.solid(at(sx * (HALF + SIDE) / 2, 0, TOP / 2), (SIDE - HALF, FRONT * 2, TOP))
        b.solid(at(sx * (SIDE - .9), 0, .6), (3.0, 8.3, 1.2))
    b.solid(at(0, (DOOR - .25 + FRONT) / 2, 6.9), (HALF * 2, FRONT - DOOR + .25, 13.8))
    b.solid(at(0, -3.2, 13.35), (4.4, 1.4, 1.3))
    b.solid(at(0, -4.12, z0), (12.2, .5, 1.1))
    b.solid(at(0, -4.66, 1.05), (1.4, .5, 1.3))
    b.solid(at(0, 0, TOP + .25), (SIDE * 2 + .9, 8.2, .55))
    b.solid(at(0, -3.5, TOP + 1.9), (4.2, 1.1, 2.8))
    for s in (-1, 1):
        m = at(0, s * 3.45 / 2, TOP + .55 + 2.75 / 2) @ rot(-s * math.degrees(pitch), 0, 0)
        b.solid(m @ at(0, 0, -.2), (SIDE * 2, long, .9))
    return b


def colours(b):
    import numpy as np

    import city_palette as city
    from kit import mix, noise, ramp, rgb
    S = 2.8
    tone = lambda name: [rgb(h) for h in getattr(city, name)]

    def paint(c):
        P, N = c.P, c.N
        top, up = N[:, 2], c.z * S
        out = np.zeros_like(P)
        grain, cloud, pits = noise(P, 9, 1), noise(P, .9, 2), noise(P, 22, 23, 2)
        crack = np.abs(noise(P, 2.6, 21) - .5)

        def put(m, colour):
            w = c.mat(m)
            if w.any():
                out[w] = colour[w] if np.ndim(colour) == 2 else colour
        # every stone of its own tint: the noise of large cells
        cell = noise(P, 1.7, 5, 1)
        teal, teal2 = tone("CITY_TEAL"), tone("CITY_TEAL_DARK")
        moss, soil = rgb("7E8A5C"), rgb("8E8069")

        def stone(family, much):
            f = tone(family)
            deep = rgb("8F846F")
            q = mix(mix(f[0], f[1], ramp(cell, .35, .5)), f[2], ramp(cell, .55, .7))
            q = mix(q, deep, ramp(pits, .66, .90) * .20 * much + ramp(cloud, .46, .76) * .34 * much)
            q = mix(q, deep * .72, ramp(-crack, -.012, -.003) * ramp(noise(P, 1.1, 27), .48, .62) * .5 * much)
            q = mix(q, rgb("F1EADC"), c.edge * .55 + ramp(grain, .60, .85) * .18)
            # rain runs down from the cornice and out of the joints
            rain = ramp(noise(P * (5, 5, .35), 1.7, 51), .52, .74) * ramp(1 - np.abs(top), .4, .9)
            q = mix(q, deep * .85, rain * .42 * much)
            q = mix(q, deep * .8, ramp(-up + (noise(P, 2.2, 17) - .5) * 3, -2.4, .2) * .5)
            return mix(q, moss, ramp(-up + (noise(P, 2.6, 18) - .5) * 4.4, -1.5, .4) * .45 + ramp(top + (noise(P, 3.2, 19) - .5) * 1.6, 1.0, 1.4) * .5)
        put("stone", stone("CITY_STONE", 1))
        put("stone2", stone("CITY_STONE_DARK", .8) * .5 + stone("CITY_STONE", .8) * .5)
        put("stone3", stone("CITY_STONE", .7))
        put("dark", stone("CITY_STONE_DARK", 1.05))
        put("trim", stone("CITY_TRIM" if len(city.CITY_TRIM) > 2 else "CITY_STONE", .75) * .6 + rgb(city.CITY_TRIM[0]) * .4)
        put("scar", mix(rgb("EFE7D6"), rgb("B7AB94"), ramp(grain, .4, .75) * .7))
        for name, k in (("pave", 0), ("pave2", 1)):
            f = tone("CITY_PAVE")
            q = mix(f[k + 1], f[k + 3], ramp(cell, .4, .6))
            q = mix(q, rgb("9C917C"), ramp(pits, .55, .8) * .5 + ramp(-crack, -.016, -.003) * .6 + ramp(cloud, .5, .75) * .3)
            put(name, mix(mix(q, moss, ramp(noise(P, 2.4, 41), .60, .78) * .5), rgb("F1EADC"), c.edge * .35))
        slate = ramp(noise(P * (3, 3, 3), 1.6, 8), .4, .7)
        for name, f in (("roof", teal), ("roof2", teal2)):
            q = mix(mix(f[0], f[1], ramp(cell, .38, .52)), f[2], ramp(cell, .55, .72))
            q = mix(q, f[2] * .78, slate * .4 + ramp(pits, .6, .85) * .3)
            put(name, mix(q, teal[3], c.edge * .6 + ramp(grain, .62, .86) * .25))
        put("enamel", mix(mix(teal2[2], teal[2], ramp(grain, .4, .7) * .7), rgb("173F44"), ramp(cloud, .5, .8) * .5))
        put("gem", mix(mix(teal[0], teal[3], ramp(top, -.2, .9)), rgb("BFE6E4"), c.edge * .7))
        for name, f in (("wood", tone("CITY_TIMBER")), ("wood2", tone("CITY_TIMBER_DARK"))):
            strands = noise(P * (7, 7, .8), 2.2, 9)
            q = mix(f[0], f[1], ramp(cell, .4, .6))
            q = mix(q, f[1] * .55, ramp(strands, .46, .64) * .75)
            q = mix(q, rgb("A58B6C"), c.edge * .55 + ramp(grain, .6, .85) * .2)
            put(name, mix(q, f[1] * .5, ramp(-up + (noise(P, 2, 12) - .5) * 2, -1.2, .1) * .55))
        iron = rgb(city.CITY_IRON)
        q = mix(mix(iron, rgb("6A6661"), c.edge * .8 + ramp(grain, .56, .82) * .3), rgb("7A4F38"), ramp(noise(P, 4, 13), .56, .76) * .55)
        put("iron", q)
        gold = rgb(city.CITY_GOLD)
        put("gold", mix(mix(gold, rgb("E2BE78"), c.edge * .8 + ramp(top, .3, 1) * .3), rgb("6F5226"), ramp(noise(P, 3, 14), .5, .78) * .5))
        steel = mix(rgb("C3CACF"), rgb("7D8790"), ramp(noise(P * (.5, 2, 2), 4, 15), .46, .70) * .6)
        put("steel", mix(mix(steel, rgb("7A5A44"), ramp(noise(P, 3, 16), .60, .80) * .55), rgb("EEF2F2"), c.edge * .6))
        put("grip", mix(rgb(city.CITY_WINE) * .8, rgb("3C1A20"), (np.sin((c.z + c.x) * 60) > .1) * .7))
        put("root", mix(mix(rgb("6A5240"), rgb("3A2A22"), ramp(noise(P * 5, 1, 17), .42, .62) * .7), rgb("8F7558"), c.edge * .5 + ramp(top, .5, 1) * .2))
        put("leaf", mix(rgb("7C8B5C"), rgb("5B6B45"), ramp(grain, .4, .7)))
        put("hole", rgb("17130F"))
        put("mortar", mix(rgb("7C725F"), rgb("5E5648"), ramp(grain, .4, .7)))
        shade = mix(np.array([.42, .38, .42]), np.ones(3), .12 + .88 * np.clip(c.ao, 0, 1) ** 1.15)
        return out * shade * ((.94 + .10 * top) * (.78 + .22 * np.clip(c.tight, 0, 1)))[:, None]
    return paint


GOLEM = .58             # the size of the golem behind the bars; Data/TowerGate has the same number
GOLEM_AT = (0, .55)     # where he stands, x and y
VIEWS = (  # eye x, y, z, look at x, y, z, what is behind the bars, night
    ((-9, -26, 7.5), (0, 0, 7.5), True, False), ((-1.5, -13, 6.4), (0, 0, 7.0), True, False),
    ((14, -21, 7.5), (0, 0, 7.5), True, True), ((1, -12, 6.4), (0, 0, 7.6), True, True),
    ((-15, 20, 8), (0, 0, 7.5), True, False), ((9, -10, 5), (2, -3, 4.5), False, False),
    ((13, 16, 9), (0, 0, 7.5), True, True), ((-3.0, -8.5, 4.2), (.4, -4, 2.6), False, False))


def shots():
    import bpy
    from mathutils import Matrix, Vector

    import look
    import shots as arena
    look.SHOTS = os.path.join(HERE, "renders")
    rows, row = [], []
    for i, (eye, to, golem, night) in enumerate(VIEWS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        look.stage(sun=.22 if night else 2.3, sky=.12 if night else .62, ground=False, back=(.10, .14, .26) if night else (.55, .72, .95))
        me = bpy.data.meshes.new("paving")
        me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new("paving", me)
        o.data.materials.append(look.plain("paving", (.60, .52, .38)))
        bpy.context.scene.collection.objects.link(o)
        arena.bring(os.path.join(HERE, "work", "TowerGate.blend"), 2.8)
        for o in bpy.data.objects:
            if o.name.startswith("Mist"):
                o.data.materials.clear()
                o.data.materials.append(look.plain("mist", (.035, .13, .14) if golem else (.006, .018, .02), True))
                o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        if golem:
            there = set(bpy.data.objects)
            arena.bring(os.path.join(HERE, "..", "mobs", "work", "thorn_golem.blend"), 2.8 * GOLEM, Matrix.Translation((*GOLEM_AT, 0)), lambda n: n not in ("ground", "land"))
            black, eyes = look.plain("black", (.002, .004, .005)), look.plain("eyes", (1, .46, .10), True)
            for o in set(bpy.data.objects) - there:
                if o.type == "MESH":
                    o.data.materials.clear()
                    o.data.materials.append(black)
                    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
            for sx in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=.12, location=(GOLEM_AT[0] + sx * .215 * 2.8 * GOLEM, GOLEM_AT[1] - 1.02 * 2.8 * GOLEM, 4.675 * 2.8 * GOLEM))
                bpy.context.object.data.materials.append(eyes)
        man = arena.man_()
        man.location = (5.5, -10.5, 2.6) if i % 2 == 0 and eye[1] < 0 else (-9.5, 8, 2.6)
        d = Vector(eye) - Vector(to)
        look.camera(Vector(to), math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(d.z / d.length)), d.length, fov=58)
        row.append(look.shoot(960, 640))
        if len(row) == 2:
            rows.append(row)
            row = []
    look.sheet(rows, "gate.jpg")


def inside(args):
    import kit
    if "--shots" in args:
        return shots()
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b = make()
    kit.OUT = os.path.normpath(os.path.join(HERE, "..", "out", "gate"))
    b.build(int(args[args.index("--size") + 1]) if "--size" in args else 2048)
    b.paint(colours(b))
    b.export()
    b.save(os.path.join(HERE, "work", b.name + ".blend"))


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import runpy
        blender = runpy.run_path(os.path.join(HERE, "..", "mobs", "build.py"))["blender"]
        os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
        blender(os.path.abspath(__file__), sys.argv[1:])
