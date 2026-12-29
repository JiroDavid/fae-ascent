"""Where the ordinary enemies of the main map live. One plot, one map and at most ten parts for each kind, on the real
ground (ground_homes.json), at the edge of its field where none of them walks. Each place says who lives there:
slime    a wishing spring at the brink that jelly has filled, with everything people threw in for luck
boar     a wallow under an uprooted tree, snags rubbed bare as high as a boar is, shields it ran down
wolf     a den under fallen waystones that stand up behind it like its own hackles, blades carried home
spitter  the cart that was to bring a dead order its helmets home: every helmet is a flowerpot now
wendigo  dead birches hung with blades that chime, and somebody waiting who is a sword, a cloak and a skull
oni      a camp behind stakes: drum, banner, a rack of clubs turned from the cloister's columns"""
import math

import numpy as np
from mathutils import Matrix, Vector

import plot
from plot import *

GROUND_FILE = os.path.join(HERE, "ground_homes.json")
GROUND.update(json.load(open(GROUND_FILE)))
KINDS = ("slime", "boar", "wolf", "spitter", "wendigo", "oni")


class Home(Plot):
    def __init__(self, kind):
        super().__init__("Home" + kind.capitalize(), Ground(kind, GROUND[kind]["datum"]))

    def on(self, X, Z, face=0.0, up=0.0):
        """Stands at X, Z: y looks to the heading face (0 east, 90 south), x to the heading a quarter further."""
        t = math.radians(face)
        m = Matrix(((math.sin(t), math.cos(t), 0), (-math.cos(t), math.sin(t), 0), (0, 0, 1))).transposed().to_4x4()
        m.translation = spot(X, Z, self.h(X, Z) + up)
        return m

    def p(self, X, Z, up=0.0):
        return spot(X, Z, self.h(X, Z) + up)

    def ball(self, part, mat, c, r, segs=8, rings=5, seed=0, wobble=0.0):
        r = (r, r, r) if np.isscalar(r) else r
        prof = [(math.sin(math.pi * i / rings) if 0 < i < rings else 0, -math.cos(math.pi * i / rings)) for i in range(rings + 1)]
        v, f = lathe(prof, segs)
        q = np.random.default_rng(seed)
        ph = q.uniform(0, 6, 3)
        out = []
        for x, y, z in v:
            k = 1 + wobble * (math.sin(3 * math.atan2(y, x) + ph[0]) * (1 - z * z) + .6 * math.sin(4 * z + ph[1]))
            out.append((x * r[0] * k, y * r[1] * k, z * r[2]))
        self.put(part, mat, (out, f), Matrix.Translation(Vector(c)), 80)

    def cover(self, part, mat, X, Z, rx, rz, lift, seed, rings=4, segs=24, ragged=.14, dome=0.0):
        """A patch that lies on the ground and follows it."""
        q = np.random.default_rng(seed)
        ph = q.uniform(0, 6, 4)
        edge = lambda t: 1 + ragged * (math.sin(2 * t + ph[0]) + .7 * math.sin(3 * t + ph[1]) + .5 * math.sin(5 * t + ph[2]) + .4 * math.sin(9 * t + ph[3]))
        v = [tuple(self.p(X, Z, lift + dome))]
        for r in range(1, rings + 1):
            k = r / rings
            for i in range(segs):
                t = math.tau * i / segs
                x, z = X + rx * k * edge(t) * math.cos(t), Z + rz * k * edge(t) * math.sin(t)
                v.append(tuple(self.p(x, z, (lift + dome * (1 - k * k)) if r < rings else -.12)))
        f = [(0, 1 + (i + 1) % segs, 1 + i) for i in range(segs)]
        for r in range(rings - 1):
            a, b = 1 + r * segs, 1 + (r + 1) * segs
            f += [(a + i, a + (i + 1) % segs, b + (i + 1) % segs, b + i) for i in range(segs)]
        a, b, c = (Vector(v[i]) for i in f[0])
        if (b - a).cross(c - a).z < 0:
            f = [tuple(reversed(o)) for o in f]
        self.put(part, mat, (v, f), None, 60, shut=False)

    def snag(self, part, X, Z, tall, w, lean, seed, mat="scraped", segs=10, limbs=3, roots=4, flutes=5, splinters=True):
        """A dead tree. lean: how far its top is from its foot, X and Z."""
        q = np.random.default_rng(seed)
        foot = self.p(X, Z)
        top = foot + Vector((-lean[0], lean[1], tall))
        mid = foot.lerp(top, .5) + Vector((q.uniform(-.5, .5), q.uniform(-.5, .5), 0)) * w
        n = max(6, int(tall / 2.2))
        path = curve([foot - Vector((0, 0, 1.2)), foot + (mid - foot) * .3, mid, top], n)
        rr = [float(x) for x in np.interp(np.linspace(0, 1, n), (0, .12, .3, 1), (w * 1.7, w * 1.12, w, w * .55))]
        self.put(part, mat, fluted(path, rr, segs, flutes, .13, .10), None, 70)
        if splinters:
            d = (Vector(path[-1]) - Vector(path[-2])).normalized()
            for i in range(4):
                t = math.tau * i / 4 + q.uniform(-.3, .3)
                c = Vector(path[-1]) + Vector((math.cos(t), math.sin(t), 0)) * w * .30 - d * .3
                self.put(part, "bare", tube([c, c + d * q.uniform(.8, 2.2)], [w * .26, 0], 4), None, 30)
        for i in range(limbs):
            k = int(n * q.uniform(.5, .9))
            t = q.uniform(0, math.tau) if limbs < 3 else math.tau * i / limbs + q.uniform(-.5, .5)
            d = Vector((math.cos(t), math.sin(t), q.uniform(.35, .9)))
            a, long = Vector(path[k]), tall * q.uniform(.16, .30)
            c = [a, a + d * long * .45 + Vector((0, 0, -.1 * long)), a + d * long + Vector((0, 0, .18 * long))]
            self.put(part, mat, tube(curve(c, 5), [rr[k] * .5, rr[k] * .38, rr[k] * .28, rr[k] * .16, 0], 5), None, 60)
            e = Vector(curve(c, 5)[2])
            self.put(part, mat, tube([e, e + Vector((math.cos(t + 1), math.sin(t + 1), .7)) * long * .35], [rr[k] * .2, 0], 4), None, 50)
        for i in range(roots):
            t = math.tau * i / roots + q.uniform(-.4, .4)
            x, z = X + math.cos(t) * w * 3.1, Z + math.sin(t) * w * 3.1
            a = self.p(X + math.cos(t) * w * .8, Z + math.sin(t) * w * .8, w * 1.0)
            self.put(part, mat, tube(curve([a, a.lerp(self.p(x, z), .55) - Vector((0, 0, w * .12)), self.p(x, z, -.5)], 4), [w * .55, w * .42, w * .28, w * .1], 5), None, 60)
        stem_solids(self, path, rr, -99, 13)
        return path, rr

    def shield(self, part, m, r, seed=0, split=False):
        """Round, red with a cream bar, an iron rim and boss: what a climber carries. y is its face, turned to -y."""
        m = m @ rot(90, 0, 0)
        half = lathe([(0, -.10), (r * .97, -.10), (r, .06), (r * .55, .24), (0, .30)], 14)
        self.put(part, "shield", worn(half, seed, .03 * r), m, 35)
        for k in (-1, 1):
            self.put(part, "cream", box((r * .34, r * .80, .1), .02), m @ at(0, k * r * .53, .20, rot(-k * 7, 0, 0)), 30)
        self.put(part, "iron", tube([(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, math.tau, 15)[:-1]], .10 * r ** .5, 4, closed=True), m, 50)
        self.put(part, "iron", lathe([(r * .30, .20), (r * .24, .42), (0, .56)], 8), m, 50)

    def hang(self, part, a, z, sag, w=.09, n=7, mat="rope"):
        a, z = Vector(a), Vector(z)
        pts = [a.lerp(z, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, n)]
        self.put(part, mat, tube(pts, w, 4), None, 60)
        return pts

    def antler(self, part, m, size, side):
        """One antler, from the origin of m upwards, x outwards by side."""
        path = curve([(0, 0, 0), (side * .5, .15, .5), (side * 1.15, .1, 1.2), (side * 1.25, -.25, 2.1), (side * .95, -.6, 2.8)], 8)
        s = Matrix.Scale(size, 4)
        self.put(part, "antler", tube(path, [.17, .15, .14, .13, .11, .09, .06, 0], 5), m @ s, 60)
        for k, d in ((2, (.1, -.7, .5)), (3, (.8, .1, .7)), (4, (.7, .2, .8)), (5, (.6, -.2, .7))):
            a = Vector(path[k])
            d = Vector((side * d[0], d[1], d[2]))
            self.put(part, "antler", tube([a, a + d * .5 + Vector((0, 0, .1)), a + d + Vector((0, 0, .35))], [.10, .07, 0], 4), m @ s, 60)

    def skull(self, part, m, size, antlers=0.0):
        """A deer's skull, clean and old. It looks to -y."""
        s = m @ Matrix.Scale(size, 4)
        prof = [(0, -1.45), (.17, -1.38), (.23, -1.0), (.27, -.5), (.44, -.05), (.47, .3), (.30, .62), (0, .70)]
        self.put(part, "bone", turned(lathe(prof, 8, .39, .82), rot(-90, 0, 0)), s, 45)
        for k in (1, -1):
            self.put(part, "hole", lathe([(0, 0), (.15, .02), (.13, .10), (0, .12)], 6), s @ at(k * .33, -.10, .14, rot(-50, k * 62, 0)), 60)
            self.put(part, "bone", tube([(k * .30, -.36, .20), (k * .47, -.04, .30), (k * .36, .30, .22)], [.05, .11, .05], 4), s, 60)
            self.put(part, "hole", box((.07, .22, .05), .01), s @ at(k * .08, -1.24, .13), 30)
            if antlers:
                self.antler(part, s @ at(k * .22, .30, .30, rot(-12, 0, 0)), antlers, k)

    def bone_(self, part, a, z, w):
        a, z = Vector(a), Vector(z)
        d = (z - a).normalized()
        self.put(part, "bone", tube([a - d * w, a, a + d * w * 1.8, z - d * w * 1.8, z, z + d * w], [w * .7, w * 1.35, w * .72, w * .72, w * 1.35, w * .7], 6), None, 70)

    def stone_slab(self, part, tall, wide, thick, m, i, wear=.05, mat="slate"):
        """A waystone as the wolf carries them, broken off slantwise."""
        from wolf import stone
        v, f = stone(tall, wide, Matrix(), i)
        v = [(x * thick / .22, y, z) for x, y, z in v]
        self.put(part, mat, worn((v, f), i * 7 + 3, wear), m, 30)

    def stake(self, part, X, Z, tall, w, seed, lean=(0, 0), mat="wood"):
        q = np.random.default_rng(seed)
        a = self.p(X, Z, -.8)
        z = self.p(X, Z, tall) + Vector((-lean[0] + q.uniform(-.12, .12), lean[1] + q.uniform(-.12, .12), 0))
        d = z - a
        self.put(part, mat, tube([a, a + d * .5, a + d * .86], [w * 1.06, w, w * .94], 7, twist=.05), None, 45)
        self.put(part, "bare", tube([a + d * .855, z], [w * .95, 0], 7), None, 25)


def flame(b, part, m, size, n=5):
    for i in range(n):
        t = math.tau * i / n
        k = 1 if i % 2 else .7
        x, y = math.cos(t) * .32 * size, math.sin(t) * .32 * size
        b.put(part, "glow", lock([(x, y, 0), (x * 1.3, y * 1.3, .5 * size * k), (x * .2, y * .2, 1.25 * size * k)], .22 * size, 3, .8), m, 60)


# ---------------------------------------------------------------- slime

def slime():
    b = Home("slime")
    r = np.random.default_rng(4)
    X0, Z0 = 0, -1.0
    level = b.h(X0, Z0) + 1.15
    # the curb of the old spring: open towards the brink, its stones eaten round
    for i in range(16):
        deg = i * 22.5
        if 235 < deg < 305:
            continue
        t = math.radians(deg)
        x, z = X0 + 5.9 * math.cos(t), Z0 + 5.3 * math.sin(t)
        tall = 1.7 if i % 5 else 1.1
        m = b.on(x, z, deg, 0)
        m.translation.z = min(b.h(x, z), level - 1.0) + tall / 2 - .25
        m = m @ rot(r.uniform(-5, 5), r.uniform(-4, 4), r.uniform(-5, 5))
        b.put("Basin", ("stone", "stone3", "stone2")[i % 3], rough((2.35, 1.5, tall + .5), .34, i + 5, .10), m, 40)
        b.solid(m, (2.3, 1.45, tall + .4))
    # a pillar that carried the roof of the spring, and what is left of the other one
    for x, z, n, s in ((-6.6, -5.4, 4, 3), (6.7, -4.6, 2, 9)):
        m = b.on(x, z, 20)
        z_ = -.4
        for k in range(n):
            h = 2.1 - .1 * k
            b.put("Basin", ("stone", "stone3")[k % 2], worn(lathe([(.98, 0), (1.06, .18), (1.0, h - .18), (.9, h)], 9, k * .3), s + k, .05), m @ at(.07 * k, 0, z_), 40)
            z_ += h
        b.put("Basin", "stone2", rough((2.7, 2.7, .8), .22, s, .06, 1.12), m @ at(.1, 0, z_ + .35, rot(4, 3, 0)), 30)
        b.solid(m @ at(0, 0, z_ / 2), (1.9, 1.9, z_ + 1.4))
    # the jelly: a skin over the whole basin, higher in the middle
    segs, rings = 30, 6
    v = [tuple(spot(X0, Z0, level + .75))]
    for q in range(1, rings + 1):
        k = q / rings
        for i in range(segs):
            t = math.tau * i / segs
            lobe = 1 + .05 * math.sin(3 * t + 1) + .04 * math.sin(5 * t)
            x, z = X0 + 5.5 * k * lobe * math.cos(t), Z0 + 4.9 * k * lobe * math.sin(t)
            h = level + .75 * (1 - k ** 2.4) + .09 * math.sin(q * 2.2 + 3 * t)
            v.append(tuple(spot(x, z, h if q < rings else level - .9)))
    f = [(0, 1 + i, 1 + (i + 1) % segs) for i in range(segs)]
    for q in range(rings - 1):
        a, c = 1 + q * segs, 1 + (q + 1) * segs
        f += [(a + i, c + i, c + (i + 1) % segs, a + (i + 1) % segs) for i in range(segs)]
    a, c, e = (Vector(v[i]) for i in f[0])
    if (c - a).cross(e - a).z < 0:
        f = [tuple(reversed(q)) for q in f]
    b.put("Jelly", "jelly", (v, f), None, 80, shut=False)
    # it runs over at the open side and down the cliff in tongues
    for x0, w, deep, s in ((-1.7, 1.7, 15, 1), (.9, 2.1, 24, 2), (3.0, 1.25, 10, 3)):
        pts = [spot(x0 * .7, -3.4, level + .35), spot(x0, -5.8, level + .12), spot(x0 * 1.1, -7.8, b.h(x0, -7.8) + .30)]
        z = -9.0
        while len(pts) < 9:
            down = level - 1.2 - deep * ((len(pts) - 2) / 6) ** 1.25
            # the rock face, as far out as it is at that height
            while b.h(x0, z) > down - .4 and z > -21:
                z -= .12
            pts.append(spot(x0 * 1.1 + .35 * math.sin(len(pts) * 1.3 + s), z - .1, down))
        path = curve(pts, 17)
        rr = [w * k for k in (.8, 1.0, 1.05, 1.0, .95, .9, .84, .8, .72, .66, .58, .52, .46, .42, .50, .56, .3)]
        b.put("Falls", "jelly", tube(path, rr, 9, .42), None, 80)
        e = Vector(path[-1])
        for k in range(2):
            b.ball("Falls", "jelly", e - Vector((r.uniform(-.4, .4), .2, 1.6 + 1.7 * k)), (.34 - .08 * k, .34 - .08 * k, .55 - .1 * k), 7, 5)
    # the longest blade anybody gave: it still stands, and drips
    big = 2.05
    lean = b.on(-.4, -1.6, 104) @ rot(0, 9, 0)
    lean.translation.z = level - .6
    sword(b, "Giver", "great", lean, big)
    b.solid(lean @ at(0, 0, 9), (1.9, .9, 19))
    b.put("Giver", "jelly", lathe([(2.5, -.2), (1.55, .75), (1.05, 2.2), (.86, 3.8), (.9, 5.0), (.55, 5.7), (0, 5.9)], 12, 0, .62), lean, 80)
    hilt = (9.6 - 9.6 * .16) * big
    for x, long in ((-2.7, 3.4), (-1.5, 1.7), (1.3, 5.0), (2.5, 2.5)):
        a = lean @ Vector((x, 0, hilt - .1))
        b.ball("Giver", "jelly", a, (.55, .42, .40), 8, 5)
        b.put("Giver", "jelly", tube([a, a - Vector((.02, 0, long * .5)), a - Vector((0, 0, long * .86)), a - Vector((0, 0, long))], [.30, .11, .20, 0], 6), None, 70)
    # what else was given
    for x, z, kind, tilt, turn, s in ((2.7, -2.9, "katana", 20, 70, 1.0), (-3.3, .4, "leaf", -24, 20, 1.05), (2.9, 1.4, "rapier", 15, 130, 1.0), (-2.4, -3.8, "falchion", 26, 200, 1.0)):
        m = b.on(x, z, turn) @ rot(4, tilt, 0)
        m.translation.z = level - .5
        sword(b, "Gifts", kind, m, s)
        b.put("Gifts", "jelly", lathe([(.95, 0), (.62, .7), (.42, 1.5), (.16, 1.9), (0, 1.95)], 8, 0, .8), m, 80)
    b.shield("Gifts", b.on(4.0, -.6, 160, level - b.h(4.0, -.6) + .55) @ rot(38, 0, 25), 1.35, 3)
    # young ones that crept over the curb, each with its first hilt
    for x, z, s, kind, tilt in ((-8.6, .4, 1.25, "long", 14), (7.9, 1.6, 1.0, "leaf", -20), (1.2, 5.6, .72, None, 0), (-10.3, -3.3, .78, "rapier", 24), (9.6, -1.6, .62, None, 0), (-5.0, 4.3, .55, None, 0)):
        c = b.p(x, z)
        b.ball("Young", "jelly", c + Vector((0, 0, .55 * s)), (1.32 * s, 1.25 * s, 1.05 * s), 14, 8, int(x * 10) + 200, .035)
        for k in range(5):
            t = math.tau * k / 5 + x
            q = b.p(x + math.cos(t) * 1.15 * s, z + math.sin(t) * 1.1 * s, .08)
            b.ball("Young", "jelly", q, (.52 * s, .46 * s, .28 * s), 7, 4)
        if kind:
            long, grip = BLADES[kind][0] * .84, BLADES[kind][6]
            sword(b, "Young", kind, b.on(x, z, x * 30, 1.25 * s) @ rot(0, tilt, 0) @ at(0, 0, .5 - long * .62), .62 if s < 1 else .7)
    # wishes: coins on the curb and in the grass
    for i in range(15):
        t = r.uniform(.1, math.pi - .1) if i % 3 else r.uniform(0, math.tau)
        far = r.uniform(6.9, 8.4)
        x, z = X0 + far * math.cos(t), Z0 + far * .92 * math.sin(t)
        if z > 5.8 or z < -5:
            continue
        b.put("Gifts", "gold", lathe([(.24, 0), (.24, .07)], 7), b.on(x, z, i * 50, .02) @ rot(r.uniform(-14, 14), r.uniform(-14, 14), 0), 30)
    # light rises in it
    for i in range(11):
        t, k = r.uniform(0, math.tau), math.sqrt(r.uniform(.05, .8))
        s = r.uniform(.10, .23)
        q = spot(X0 + 4.8 * k * math.cos(t), Z0 + 4.2 * k * math.sin(t), level + .75 * (1 - k ** 2.4) + s * .3 + (0 if i % 3 else r.uniform(.8, 2.6)))
        b.ball("Glow", "glow", q, s, 6, 4)
    b.light(Matrix.Translation(spot(X0, Z0, level + 2.6)), 13)
    return b


# ---------------------------------------------------------------- boar

def boar():
    b = Home("boar")
    r = np.random.default_rng(8)
    # the wallow
    b.cover("FloorMud", "mud", .5, -1.0, 8.2, 6.4, .07, 3, 5, 34, .07)
    b.cover("FloorMud", "puddle", -.4, -.6, 4.4, 3.0, .11, 9, 3, 22, .10)
    for i in range(30):
        t = math.tau * i / 30 + r.uniform(-.1, .1)
        k = r.uniform(.93, 1.10)
        x, z = .5 + 8.4 * k * math.cos(t), -1 + 6.6 * k * math.sin(t)
        s = r.uniform(.6, 1.35)
        b.put("Earth", "mud", rough((s * 1.5, s, s * .6), s * .16, i, .12 * s), b.on(x, z, math.degrees(t) + r.uniform(-30, 30), s * .10) @ rot(r.uniform(-14, 14), r.uniform(-14, 14), 0), 60)
    # furrows where it has turned the ground over for roots
    for x, z, a, long in ((-9.5, 3.4, 20, 5), (-10.4, 5.2, 28, 4), (7.4, 7.2, -30, 5), (9.6, 4.2, -18, 4)):
        pts = [b.p(x + math.cos(math.radians(a)) * long * k, z + math.sin(math.radians(a)) * long * k, .06 + .1 * math.sin(k * 9)) for k in np.linspace(-.5, .5, 6)]
        b.put("Earth", "mud", tube(pts, [.12, .5, .42, .56, .44, .1], 6, .7), None, 60)
    # the tree it undermined: root plate towards the wallow, the trunk goes off to the north
    foot, far = b.p(-4.2, -8.6, 1.9), b.p(-14.8, -13.4, 1.2)
    path = curve([foot, foot.lerp(far, .5) + Vector((0, 0, .25)), far], 8)
    rr = [1.75, 1.55, 1.42, 1.36, 1.3, 1.22, 1.15, 1.05]
    b.put("Fallen", "scraped", fluted(path, rr, 12, 6, .10, .07), None, 70)
    stem_solids(b, path, rr, -99, 13)
    d = (Vector(path[0]) - Vector(path[-1])).normalized()
    e = Vector(path[-1])
    for i in range(4):
        t = math.tau * i / 4
        b.put("Fallen", "bare", tube([e + Vector((0, math.cos(t), math.sin(t))) * .5, e - d * r.uniform(1, 2) + Vector((0, math.cos(t), math.sin(t))) * .4], [.34, 0], 4), None, 30)
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d)
    plate = Matrix((side, up, d)).transposed().to_4x4()
    plate.translation = foot + d * .5 + Vector((0, 0, .9))
    b.put("Roots", "mud", worn(lathe([(0, -.9), (2.6, -.7), (3.7, -.1), (3.3, .5), (1.8, .95), (0, 1.1)], 13), 5, .28), plate, 50)
    b.solid(plate @ at(0, .1, .1), (5.6, 5.8, 1.5))
    for i in range(15):
        t = math.tau * i / 15 + r.uniform(-.15, .15)
        o = side * math.cos(t) + up * math.sin(t)
        c = plate.translation
        long = r.uniform(4.2, 6.4)
        pts = [c + d * .3 + o * .8, c + d * 1.15 + o * 2.4, c + d * r.uniform(.3, 1.4) + o * long * .8, c + d * r.uniform(-.8, 1.4) + o * long + up * r.uniform(-.3, .8)]
        if any(q.z < b.h(-q.x, q.y) - .7 for q in pts[:3]):
            continue
        w = r.uniform(.30, .52)
        b.put("Roots", "root", tube(curve(pts, 6), [w, w * .95, w * .8, w * .55, w * .3, 0], 6), None, 60)
    # its bed in the hollow the roots have left: bracken and leaves
    for i in range(26):
        t = math.tau * i / 26 + r.uniform(-.1, .1)
        k = 1.6 + .5 * (i % 3)
        c = b.p(-1.0 + k * math.cos(t), -7.6 + k * .8 * math.sin(t), .16)
        a = t + 1.4
        b.put("Earth", "straw", lock([c, c + Vector((-math.cos(a), math.sin(a), .28)) * .8, c + Vector((-math.cos(a), math.sin(a), .05)) * 1.7], .26, 3, .3), None, 40)
    # three trees rubbed bare as high as its shoulder
    snags = ((9.4, -8.4, 17, 1.05, (1.8, -1.2), 11), (-10.6, -2.2, 13.5, .92, (-1.6, .6), 12), (4.6, 8.9, 10.5, 1.12, (.5, 1.4), 13))
    for i, (x, z, tall, w, lean, s) in enumerate(snags):
        b.snag("Snag" + "ABC"[i], x, z, tall, w, lean, s)
    # shields it ran down: one on the trunk where somebody nailed it for bait, one split in the mud, one flat
    m = b.on(8.55, -7.4, 128 + 180, 3.6)
    b.shield("Trophies", m @ rot(-6, 9, 0), 1.45, 1)
    b.shield("Trophies", b.on(5.4, 1.6, 40, .55) @ rot(-32, 24, 0), 1.35, 2)
    b.shield("Trophies", b.on(-6.6, 4.2, 200, .16) @ rot(-84, 0, 0), 1.3, 3)
    # the blade: snapped, its lower half upright where the charge met it, the hilt a few steps on
    m = b.on(1.6, -2.2, 60) @ rot(6, -17, 0)
    v = []
    for z, w, k in ((-1.2, .42, .13), (2.6, .60, .15), (5.0, .66, .15)):
        v += [(-w, 0, z), (0, k, z), (w, 0, z), (0, -k, z)]
    v += [(-.66, 0, 6.9), (-.1, .10, 6.0), (.66, 0, 5.5), (-.1, -.10, 6.0)]
    f = [(q + i, q + (i + 1) % 4, q + 4 + (i + 1) % 4, q + 4 + i) for q in (0, 4, 8) for i in range(4)] + [(12, 13, 14, 15)]
    b.put("Trophies", "steel", (v, f), m, 25)
    b.solid(m @ at(0, 0, 3), (1.3, .5, 6.5))
    sword(b, "Trophies", "claymore", b.on(-3.4, 1.7, 10, .30) @ rot(0, 84, 0) @ at(0, 0, -9.6), 1.35, broken=1)
    # tusks it has shed
    for x, z, a in ((-1.9, -5.4, 30), (.2, -6.2, 150), (3.2, -5.6, 260)):
        m = b.on(x, z, a, .16)
        b.put("Trophies", "bone", tube(curve([(-1.0, 0, 0), (-.2, .28, .04), (.6, .2, .16), (1.15, -.35, .34)], 7), [.23, .24, .22, .19, .14, .08, 0], 6), m, 60)
    return b


# ---------------------------------------------------------------- wolf

def rune(b, m, marks, s=1.0):
    """Strokes on the face of a slab, a little proud of it. marks: polylines in its y, z."""
    for line in marks:
        b.put("Glow", "glow", tube([(0, y * s, z * s) for y, z in line], .075 * s, 4), m, 30)


RUNES = ((((-.5, 0), (-.5, 1.7), (.4, 1.2), (-.5, .8)),), (((0, 0), (0, 1.8)), ((-.55, 1.3), (0, .8), (.55, 1.3))), (((-.4, 0), (.4, .9), (-.4, 1.8)), ((.4, 0), (-.4, .9), (.4, 1.8))),
         (((0, 0), (0, 1.8), (.5, 1.35)), ((0, 1.1), (.5, .65))))


def wolf():
    b = Home("wolf")
    r = np.random.default_rng(2)
    south = 90
    # two uprights, and the long stone that came to lie on them with its back in the hill
    ups = ((-5.6, 5.4, 10.9, 4.2, 5), (5.4, 5.0, 10.3, 3.8, -6))
    tops = []
    for i, (x, z, tall, wide, lean) in enumerate(ups):
        m = b.on(x, z, south, -1.2) @ rot(0, 0, 90) @ rot(lean, 0, 14 * (1 if i else -1))
        b.stone_slab("Mouth", tall + 1.2, wide, 1.9, m, i, .07)
        b.solid(m @ at(0, 0, tall * .5), (1.8, wide, tall + .8))
        rune(b, m @ at(-.96, 0, 2.6 + 1.3), RUNES[i], 1.25)
        rune(b, m @ at(.96, 0, 2.6 + 1.3), RUNES[i], 1.25)
        tops.append(b.h(x, z) + tall * .93)
    lip = max(tops)
    cap = b.on(0, .4, south, 0)
    cap.translation.z = lip + 1.0
    cap = cap @ rot(-9, 2.5, 3)
    b.put("Lip", "slate", rough((18.5, 13.0, 2.3), .5, 21, .28), cap, 30)
    b.solid(cap, (18, 12.6, 2.2))
    two = cap @ at(-2.6, -2.2, 1.9, rot(-4, -5, 17))
    b.put("Lip", "slate", rough((12.0, 8.6, 1.7), .42, 22, .22), two, 30)
    b.solid(two, (11.6, 8.2, 1.6))
    # the walls of the hollow and its dark end
    for x, z, w, d, h, s in ((-7.4, 1.6, 2.6, 5.6, 11.5, 31), (7.2, 1.2, 2.6, 5.8, 11.5, 32), (-6.2, -3.0, 4.0, 4.0, 11, 33), (6.2, -3.2, 4.0, 4.0, 11, 34)):
        m = b.on(x, z, south, h * .28) @ rot(r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(-8, 8))
        b.put("Mouth", "slate", rough((w, d, h), .45, s, .2), m, 30)
        b.solid(m, (w * .95, d * .95, h * .97))
    v = []
    for j, u in enumerate(np.linspace(-1, 1, 7)):
        for k in range(5):
            x = 6.0 * u
            z = .8 - 3.0 * (1 - u * u) ** .5
            v.append(tuple(spot(x, z + .35 * k * .6, b.h(x, z) - .4 + k * 2.2)))
    f = [(j * 5 + k, j * 5 + k + 1, (j + 1) * 5 + k + 1, (j + 1) * 5 + k) for j in range(6) for k in range(4)]
    a, c, e = (Vector(v[i]) for i in f[len(f) // 2][:3])
    if (c - a).cross(e - a).y < 0:
        f = [tuple(reversed(q)) for q in f]
    b.put("Mouth", "hole", (v, f), None, 60, shut=False)
    # hackles: more waystones stand up out of the hill behind, the tallest in the middle
    for i, (x, z, tall, wide, back, out) in enumerate(((-13.6, .8, 8.0, 3.6, 16, -26), (-10.0, -5.4, 11.5, 4.2, 19, -17), (-4.6, -9.4, 15.5, 5.0, 22, -8), (1.8, -10.6, 18.5, 5.6, 24, 3), (7.6, -8.2, 13.5, 4.6, 20, 14), (12.4, -2.6, 9.6, 3.8, 17, 25))):
        tall, wide = tall * 1.28, wide * 1.12
        m = b.on(x, z, south, -1.6) @ rot(back, out, 0) @ rot(0, 0, 90)
        b.stone_slab("Hackles" + ("W" if i < 3 else "E"), tall + 1.6, wide, 2.0, m, i + 2, .08)
        b.solid(m @ at(0, 0, (tall + 1.0) * .47), (1.9, wide * .92, (tall + 1.0) * .92))
        if i in (1, 2, 3, 4):
            rune(b, m @ at(1.02 if (m.to_3x3() @ Vector((1, 0, 0))).y > 0 else -1.02, 0, tall * .60), RUNES[(i + 1) % 4], 1.35)
    # the bed: grass and winter wool
    b.cover("Bed", "straw", 0, 3.4, 4.3, 2.9, .10, 5, 3, 18, .06, .18)
    for i in range(72):
        t = math.tau * i / 24 + r.uniform(-.12, .12)
        k = (3.5, 2.6, 1.7)[i // 24] + r.uniform(-.25, .3)
        c = b.p(k * 1.15 * math.cos(t), 3.4 + k * .74 * math.sin(t), .24 + (.22, .16, .10)[i // 24])
        a = t + 1.5
        b.put("Bed", "straw" if i % 4 else "wool", lock([c, c + Vector((-math.cos(a), math.sin(a), .22)) * .9, c + Vector((-math.cos(a), math.sin(a), 0)) * 1.9], .46, 3, .34), None, 40)
    # old bones, gnawed clean: a row of ribs like a second, smaller gate, a skull, what was carried in
    spine = curve([b.p(8.6, 8.4, .5), b.p(9.6, 10.0, .9), b.p(10.0, 11.8, .5)], 7)
    b.put("Bones", "bone", tube(spine, [.2, .3, .26, .3, .26, .28, .16], 6), None, 40)
    for i in range(1, 6):
        c, q = Vector(spine[i]), Vector(spine[i + 1]) - Vector(spine[i - 1])
        o = q.cross(Vector((0, 0, 1))).normalized()
        for k in (1, -1):
            s = 1.5 - .12 * abs(i - 3)
            b.put("Bones", "bone", tube(curve([c, c + o * k * 1.0 * s + Vector((0, 0, .75 * s)), c + o * k * 1.35 * s + Vector((0, 0, 1.9 * s)), c + o * k * .55 * s + Vector((0, 0, 2.7 * s))], 6), [.15, .17, .15, .12, .09, 0], 5), None, 60)
    b.skull("Bones", b.on(6.6, 10.2, 250, .55) @ rot(-8, 6, 0), 1.25, .75)
    for x, z, a, long in ((-1.8, 8.6, 20, 1.7), (1.6, 9.8, 100, 1.4), (3.6, 7.8, 160, 1.9), (-3.4, 10.6, 60, 1.3), (-8.8, 8.8, 130, 1.8), (.2, 6.4, 45, 1.2)):
        t = math.radians(a)
        b.bone_("Bones", b.p(x, z, .18), b.p(x + long * math.cos(t), z + long * math.sin(t), .20), .15)
    # blades carried home by the grip and pushed into the ground at the mouth: the pack counts them
    for x, z, kind, tilt, turn, s in ((-10.6, 6.4, "great", 3, 90, 1.1), (-13.2, 7.0, "katana", 13, 84, 1.0), (-8.2, 8.4, "long", -7, 95, .95), (-15.6, 8.2, "leaf", 22, 80, 1.0), (-11.9, 9.6, "rapier", 9, 90, 1.0)):
        m = b.on(x, z, turn) @ rot(6, tilt, 0)
        sword(b, "Blades", kind, m, s)
        if kind in ("great", "katana"):
            b.solid(m @ at(0, 0, 3.6), (1.0, .5, 8))
    sword(b, "Blades", "falchion", b.on(2.6, 5.6, 200, .30) @ rot(0, 86, 0) @ at(0, 0, -4), .9)
    b.light(b.on(0, 6.6, 0, 4.2), 11)
    return b


# ---------------------------------------------------------------- spitter

def bend(shape, k, turn=0.0):
    """Lean a lathe over: the higher, the further along turn."""
    c, s = math.cos(turn), math.sin(turn)
    v, f = shape
    return [(x + c * k * max(z, 0) ** 2, y + s * k * max(z, 0) ** 2, z - .35 * k * max(z, 0) * (x * c + y * s)) for x, y, z in v], f


def pitcher(b, part, X, Z, tall, seed, lean=.02, turn=0.0, lit=False):
    r = np.random.default_rng(seed)
    w = tall * .19
    m = b.on(X, Z, 0, -.2)
    outer = [(w * .34, -.4), (w * .42, tall * .06), (w * .86, tall * .24), (w * 1.05, tall * .40), (w * .98, tall * .56), (w * .74, tall * .72), (w * .76, tall * .80), (w * 1.16, tall * .885), (w * 1.32, tall * .90), (w * 1.26, tall * .925)]
    b.put(part, "pitcher", bend(lathe(outer[:8], 13), lean, turn), m, 70)
    b.put(part, "lip", bend(lathe([outer[7], (w * 1.34, tall * .895), (w * 1.30, tall * .935), (w * 1.02, tall * .915), (w * .72, tall * .80), (0, tall * .70)], 13), lean, turn), m, 70)
    # its lid stands open over the mouth
    top = Vector((math.cos(turn) * lean * (tall * .9) ** 2, math.sin(turn) * lean * (tall * .9) ** 2, tall * .9))
    o = Vector((-math.cos(turn), -math.sin(turn), 0))
    s = Vector((o.y, -o.x, 0))
    grid = []
    for u, wide, far, up in ((0, .30, 1.10, .0), (.3, .95, 1.05, .55), (.65, 1.20, .45, 1.15), (.9, .85, -.45, 1.42), (1, .12, -1.0, 1.30)):
        grid.append([tuple(top + o * w * far + s * w * wide * k + Vector((0, 0, w * (up + .22 * abs(k))))) for k in (-1, -.5, 0, .5, 1)])
    b.put(part, "lip", turned(sheet(grid, .10), m), None, 60)
    # two wings down its front, and leaves about the foot
    n = 5 if tall > 6 else 4
    for i in range(n):
        t = math.tau * i / n + r.uniform(-.3, .3) + turn
        d = Vector((math.cos(t), math.sin(t), 0))
        c = m @ Vector((0, 0, .1))
        long = tall * r.uniform(.42, .62)
        b.put(part, "leaf", lock([c + d * w * .3, c + d * long * .45 + Vector((0, 0, long * .42)), c + d * long * .9 + Vector((0, 0, long * .30)), c + d * long * 1.15 - Vector((0, 0, long * .04))], w * .42, 5, .22), None, 50)
    if lit:
        for i in range(3):
            t = math.tau * i / 3
            b.ball("Glow", "glow", m @ (top + Vector((math.cos(t) * w * .3, math.sin(t) * w * .3, -.02 * tall))), w * .24, 6, 4)
    a, c = m @ Vector((0, 0, tall * .1)), m @ (top * .85)
    q = Matrix.Translation((a + c) / 2) @ (c - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
    if tall > 5:
        b.solid(q, (w * 1.6, w * 1.6, (c - a).length))
    return m @ top


def helm(b, part, m, size, seed):
    """A great helm. z up is the top of the head, it looks to -y."""
    s = m @ Matrix.Scale(size, 4)
    b.put(part, "steel", worn(lathe([(.52, -.62), (.60, -.30), (.60, .28), (.50, .58), (.30, .72), (0, .76)], 8, math.pi / 8, 1.12), seed, .02), s, 35)
    b.put(part, "hole", box((.86, .10, .09), .02), s @ at(0, -.63, .14), 30)
    b.put(part, "gold", box((.14, .10, 1.05), .02), s @ at(0, -.67, -.02), 30)
    b.put(part, "gold", box((.92, .10, .10), .02), s @ at(0, -.64, .27), 30)
    b.put(part, "gold", tube([(.60 * math.cos(a), .66 * math.sin(a), -.60) for a in np.linspace(0, math.tau, 9)[:-1]], .07, 3, closed=True), s, 50)


def sprout(b, part, m, tall, seed):
    """A seedling as the grown ones are: a stem out of the pot, two arms and a shut bud."""
    r = np.random.default_rng(seed)
    a = r.uniform(0, math.tau)
    d = Vector((math.cos(a), math.sin(a), 0))
    top = Vector((0, 0, tall)) + d * tall * .28
    path = curve([(0, 0, 0), Vector((0, 0, tall * .5)) - d * tall * .16, top], 6)
    b.put(part, "vine", tube(path, [.17, .15, .13, .12, .11, .12], 5), m, 60)
    for i in range(4):
        t = math.tau * i / 4
        o = Vector((math.cos(t), math.sin(t), 0))
        b.put(part, "petal", lock([top - d * .1, top + o * .42 + Vector((0, 0, .30)), top + d * .3 + Vector((0, 0, 1.05))], .36, 3, .5, up=tuple(o)), m, 50)
    for k in (1, -1):
        c = Vector(path[2])
        o = d.cross(Vector((0, 0, 1))) * k
        b.put(part, "leaf", leaf_shape(c, o + Vector((0, 0, .5)), (0, 0, 1), tall * .55), m, 30, shut=False)


def wheel(b, part, m, r):
    """Its axle is y."""
    n = 14
    b.put(part, "wood", tube([(r * math.cos(t), 0, r * math.sin(t)) for t in np.linspace(0, math.tau, n + 1)[:-1]], .24, 4, 1.0, closed=True), m, 30)
    b.put(part, "iron", tube([((r + .2) * math.cos(t), 0, (r + .2) * math.sin(t)) for t in np.linspace(0, math.tau, n + 1)[:-1]], .13, 4, 1.0, closed=True), m, 30)
    for i in range(8):
        t = math.tau * i / 8
        b.put(part, "wood", tube([(0, 0, 0), (r * math.cos(t), 0, r * math.sin(t))], [.17, .12], 4), m, 30)
    b.put(part, "iron", turned(lathe([(.42, -.42), (.50, 0), (.36, .46)], 8), rot(90, 0, 0)), m, 40)


def spitter():
    b = Home("spitter")
    r = np.random.default_rng(6)
    # the cart went in up to the axle, one side deeper
    cart = b.on(0, 0, 24, 1.55) @ rot(-9, 13, 0)
    P = lambda part, mat, size, x, y, z, m=None, s=0: b.put(part, mat, rough(size, .07, s + int(abs(x * 7 + y * 13 + z * 3)), .035), cart @ at(x, y, z, m), 30)
    for i in range(6):
        P("Cart", "wood", (.86, 9.4 - .5 * (i % 3), .28), -2.3 + .92 * i, .1 * (i % 2), 0, rot(0, r.uniform(-1.5, 1.5), 0))
    for x in (-2.0, 2.0):
        P("Cart", "wood", (.45, 10.2, .5), x, 0, -.4)
    for sx, rows in ((-1, 3), (1, 2)):
        for k in range(rows):
            P("Cart", "wood", (.24, 9.2 - k * 1.6 * (sx > 0), .72), sx * (2.95 + .10 * k), .5 * k * (sx > 0), .55 + .80 * k, rot(0, sx * 7, 0))
        for y in (-4.2, -1.4, 1.4, 4.2):
            P("Cart", "wood", (.36, .36, 2.7), sx * 2.78, y, 1.0, rot(0, sx * 7, 0))
    P("Cart", "wood", (5.4, .24, 1.4), 0, 4.75, .8, rot(6, 0, 0))
    for sx in (-1, 1):
        b.put("Cart", "wood", tube([cart @ Vector((sx * 1.9, -4.8, -.3)), cart @ Vector((sx * 1.7, -8.2, -.2 + .5 * (sx > 0))), cart @ Vector((sx * 1.35, -11.2, .1 + 1.2 * (sx > 0)))], [.26, .22, .16], 5), None, 40)
    b.solid(cart @ at(0, 0, .5), (6.0, 9.6, 1.9))
    b.solid(cart @ at(-3.1, 0, 1.3), (.6, 9.2, 2.6))
    wheel(b, "Wheels", cart @ at(3.65, 1.2, .35, rot(0, 0, 90) @ rot(6, 0, 0)), 2.35)
    wheel(b, "Wheels", cart @ at(-3.9, 1.2, .1, rot(0, 0, 90) @ rot(-4, 0, 0)), 2.35)
    b.put("Wheels", "iron", tube([cart @ Vector((-4.3, 1.2, .1)), cart @ Vector((4.0, 1.2, .3))], .18, 5), None, 40)
    b.solid(cart @ at(3.65, 1.2, .35), (.6, 4.6, 4.6))
    # the third one rolled off and stands in the ground
    m = b.on(9.0, 6.2, 60, 1.0) @ rot(0, 0, 0) @ rot(-14, 0, 0)
    wheel(b, "Wheels", m, 2.2)
    b.solid(m, (4.3, .5, 4.3))
    # the load: great helms, turned over by the fall. Something came up in every one that lay open
    load = ((-1.4, -2.9, 1.0, 172, 10, 1.05, 2.4), (.9, -2.0, .95, 188, -12, 1.0, 1.9), (-.5, -.3, 1.05, 175, 8, 1.1, 3.0), (1.3, 2.6, .85, 70, 30, 1.0, 0), (-1.6, 2.2, .95, 182, -6, .95, 2.1))
    for i, (x, y, z, tip, turn, s, tall) in enumerate(load):
        m = cart @ at(x, y, z, rot(tip, 0, turn * 5))
        helm(b, "Helms", m, s, i)
        if tall:
            c = m @ Vector((0, 0, -.45 * s))
            sprout(b, "Helms", Matrix.Translation(c), tall, i + 40)
    for i, (x, z, tip, turn, s, tall) in enumerate(((6.6, -3.2, 176, 20, 1.2, 2.6), (3.9, -7.6, 62, 130, 1.1, 0), (-6.2, 6.4, 170, 80, 1.15, 2.2), (7.8, 1.0, 100, 210, 1.05, 0))):
        m = b.on(x, z, turn, .62 * s) @ rot(tip, 0, 0)
        helm(b, "Helms", m, s, i + 10)
        if tall:
            sprout(b, "Helms", Matrix.Translation(m @ Vector((0, 0, -.45 * s))), tall, i + 50)
    # the pitchers: they drink where the cart rots
    big = pitcher(b, "PitcherA", -7.4, -3.4, 11.5, 1, .018, .4, True)
    pitcher(b, "PitcherA", -9.9, .4, 7.6, 2, .03, -.6)
    pitcher(b, "PitcherA", -5.0, -7.8, 6.4, 3, .035, 1.8)
    pitcher(b, "PitcherB", 4.6, 8.3, 9.4, 4, .02, 3.6, True)
    pitcher(b, "PitcherB", .4, 9.6, 5.6, 5, .04, 4.4)
    pitcher(b, "PitcherC", 5.2, -10.2, 8.0, 7, .026, 2.0, True)
    pitcher(b, "PitcherC", 8.4, -7.6, 5.0, 8, .045, 2.7)
    pitcher(b, "PitcherC", 1.4, -11.4, 3.8, 10, .06, 1.2)
    b.light(Matrix.Translation(big + Vector((0, 0, .8))), 12)
    # briars have the cart by the wheel already
    c = lambda x, y, z: cart @ Vector((x, y, z))
    briar(b, "Briars", [b.p(6.4, 3.4, -.6), c(4.6, -.6, 2.2), c(2.4, -1.4, 2.9), c(-.6, .8, 2.3), c(-3.4, 2.4, 3.3), c(-5.2, 3.4, 1.0), b.p(-6.8, 1.8, -.6)], [.42, .40, .36, .32, .28, .22, .1], 21, 6, 1.0, 1.7, leaf=.6)
    briar(b, "Briars", [b.p(-1.8, -6.4, -.5), c(-1.0, -5.8, 1.6), c(1.6, -4.4, 1.9), c(3.7, -1.2, 3.0), c(4.6, 1.2, .8), b.p(3.8, 6.2, -.6)], [.34, .34, .3, .28, .24, .1], 22, 5, 1.0, 1.7, leaf=.6)
    # the escort's blade went through the wheel and held nothing
    m = cart @ at(3.65, .3, 1.2, rot(0, 0, 90) @ rot(74, 0, 12)) @ at(0, 0, -3.2)
    sword(b, "Briars", "claymore", m, 1.15, wrap=9)
    for x, z, kind, tilt, turn in ((-3.8, -9.8, "long", 14, 40), (9.6, -1.8, "leaf", -18, 100)):
        sword(b, "Briars", kind, b.on(x, z, turn) @ rot(5, tilt, 0), 1.0)
    return b


# ---------------------------------------------------------------- wendigo

def rag(b, part, a, long, wide, seed, mat="rag", out=(0, 0)):
    """A strip of cloth that hangs from a and ends torn."""
    r = np.random.default_rng(seed)
    a = Vector(a)
    t = r.uniform(0, math.tau)
    s = Vector((math.cos(t), math.sin(t), 0))
    n = s.cross(Vector((0, 0, 1)))
    grid = []
    for i, u in enumerate((0, .35, .7, 1)):
        w = wide * (1, .92, .8, .35)[i]
        grid.append([tuple(a + s * w * k + n * (.16 * math.sin(u * 5 + seed + k)) + Vector((out[0] * u, out[1] * u, -long * u - (.14 * long * (k > 0) if i == 3 else 0)))) for k in (-.5, .5)])
    b.put(part, mat, sheet(grid, .05), None, 50)


def lantern(b, part, p, s=1.0):
    """An iron lantern under p."""
    m = Matrix.Translation(Vector(p)) @ Matrix.Scale(s, 4)
    b.put(part, "iron", tube([(0, 0, 0), (0, 0, -.55)], .05, 4), m, 40)
    b.put(part, "iron", lathe([(.50, -.80), (.42, -.70), (.12, -.50), (0, -.48)], 6), m, 30)
    b.put("Glow", "glow", lathe([(.24, -1.66), (.29, -1.2), (.24, -.82)], 6), m, 40)
    b.put(part, "iron", lathe([(0, -1.88), (.40, -1.84), (.44, -1.68), (.30, -1.62), (0, -1.62)], 6), m, 30)
    for i in range(3):
        t = math.tau * i / 3
        b.put(part, "iron", tube([(.38 * math.cos(t), .38 * math.sin(t), -1.7), (.38 * math.cos(t), .38 * math.sin(t), -.76)], .045, 4), m, 40)
    b.light(m @ at(0, 0, -1.25), 12)


def wendigo():
    b = Home("wendigo")
    r = np.random.default_rng(13)
    # a ring of dead birches, open to the east; behind them the land ends
    trees = ((8.0, 7.2, 20, .78, (-3.4, -2.6), 1), (2.2, 10.6, 25, .92, (-1.0, -4.6), 2), (-4.6, 8.6, 18, .70, (2.2, -3.0), 3), (-8.0, 1.6, 27, .95, (4.2, -.6), 4), (-9.6, -5.0, 21, .80, (3.4, 1.6), 5),
             (-4.8, -10.2, 24, .88, (1.8, 4.2), 6), (2.6, -10.8, 17, .72, (-.6, 3.6), 7), (8.2, -11.4, 22, .82, (-3.2, 2.6), 8))
    paths = []
    for i, (x, z, tall, w, lean, s) in enumerate(trees):
        path, rr = b.snag("Birch" + "ABC"[i // 3], x, z, tall, w, lean, s + 60, "birch", 9, 4, 3, 3, False)
        paths.append((path, rr))
    at_ = lambda i, h: next(Vector(q) for q in paths[i][0] if q[2] - paths[i][0][1][2] > h or q == paths[i][0][-1])
    # cords from tree to tree; blades hang on them by the pommel and ring when the wind comes up the cliff
    r2 = np.random.default_rng(5)
    kinds = ("katana", "long", "leaf", "rapier", "falchion", "claymore")
    n = 0
    for i, (h1, h2, sag) in enumerate(((12, 13, 2.4), (13, 11, 2.0), (11, 14, 2.2), (14, 12, 1.8), (12, 12, 2.2), (12, 10.5, 1.8), (10.5, 12, 1.5))):
        pts = b.hang("Cords", at_(i, h1), at_(i + 1, h2), sag, .10, 9)
        for k in (2, 4, 6):
            c = pts[k]
            if (k == 4 and i in (0, 2, 3, 5)) or (k == 2 and i in (1, 4)):
                kind = kinds[n % 6]
                n += 1
                s = .72
                long, grip = BLADES[kind][0] * .84 * s, BLADES[kind][6] * s
                drop = 1.1 + .5 * (n % 3)
                b.put("Cords", "rope", tube([c, c - Vector((0, 0, drop))], .055, 3), None, 60)
                sword(b, "Chimes", kind, Matrix.Translation(c - Vector((0, 0, drop + long + grip + .1))) @ rot(0, r2.uniform(-4, 4), r2.uniform(0, 180)), s)
            elif (i + k) % 3 == 0:
                rag(b, "Cords", c, r2.uniform(2.2, 3.6), .7, i * 9 + k, "rag" if i % 2 else "cream")
            else:
                e = c - Vector((0, 0, r2.uniform(1.0, 2.2)))
                b.put("Cords", "rope", tube([c, e], .05, 3), None, 60)
                b.bone_("Cords", e - Vector((.45, 0, .05)), e + Vector((.45, 0, -.1)), .09)
                b.bone_("Cords", e - Vector((.05, .35, .5)), e + Vector((-.05, .35, -.55)), .07)
    # antlers and skulls on the trunks, where it has marked them
    for i, h, s in ((0, 6.2, 1.0), (3, 7.0, 1.25), (5, 6.0, 1.1)):
        c = at_(i, h - .6)
        way = Vector((-c.x, -c.y, 0)).normalized()
        q = Matrix.Translation(c + way * .85) @ (-way).to_track_quat("Y", "Z").to_matrix().to_4x4()
        b.skull("Skulls", q @ rot(28, 0, 0), s, 1.0)
        for k in range(3):
            y = c - Vector((0, 0, 2.2 + .5 * k))
            b.put("Cords", "rope", tube([y + Vector((math.cos(t), math.sin(t), 0)) * (trees[i][3] * 1.1) for t in np.linspace(0, math.tau, 9)[:-1]], .10, 4, closed=True), None, 60)
    # somebody waits in the middle. From afar a traveller with a light; close up a greatsword in a cairn, a cloak and a skull
    X, Z = -.6, -.8
    m = b.on(X, Z, 0, .2)
    top = 9.6 * .84 * 1.12
    sword(b, "Waiting", "great", m, 1.12)
    b.solid(m @ at(0, 0, 4.6), (1.4, 1.4, 9.4))
    for i in range(9):
        t = math.tau * i / 9
        s = r.uniform(1.0, 1.7)
        k = 1.5 if i % 2 else .9
        b.put("Waiting", ("stone", "stone2", "stone3")[i % 3], rough((s * 1.2, s, s * .8), .2, i + 70, .10), b.on(X + k * math.cos(t), Z + k * math.sin(t), i * 47, .30 + (.45 if k < 1 else 0)) @ rot(r.uniform(-12, 12), r.uniform(-12, 12), 0), 40)
    b.solid(b.on(X, Z, 0, .5), (3.4, 3.4, 1.5))
    # the cloak hangs from the guard: shoulders, folds, a torn hem
    rows = []
    for u, wide, deep in ((0, .55, .45), (.08, 1.55, .62), (.35, 1.75, .85), (.7, 1.95, 1.05), (1, 2.15, 1.2)):
        row = []
        for j in range(13):
            t = math.radians(-60 + 300 * j / 12)
            fold = 1 + (.13 * u) * (1 if j % 2 else -1)
            y = top + .55 - u * (top - 1.3) - (.9 * (j % 3 == 0) + .4 * (j % 2) if u == 1 else 0)
            row.append((wide * fold * math.cos(t), deep * fold * math.sin(t), y))
        rows.append(row)
    b.put("Waiting", "rag", sheet(rows, .09), m, 50)
    head = m @ at(0, .1, top + 1.75, rot(0, 0, 180) @ rot(14, 0, 0))
    b.skull("Waiting", head, 1.65, 1.05)
    lantern(b, "Waiting", head @ Vector((1.65 * 1.45, -.6, 1.65 * 1.9)), 1.15)
    for i, (x, z) in enumerate(((3.6, 2.6), (2.6, -4.6), (-4.2, 3.4))):
        a = r.uniform(0, 6)
        b.bone_("Skulls", b.p(x, z, .16), b.p(x + 1.5 * math.cos(a), z + 1.5 * math.sin(a), .18), .13)
    return b


# ---------------------------------------------------------------- oni

def club(b, part, m, long, seed):
    """A drum of the cloister's columns on a beam, bound in iron. z runs from the grip to the head."""
    b.put(part, "wood", lathe([(.17, -long), (.20, -long * .5), (.26, 0)], 7), m, 50)
    b.put(part, "rope", lathe([(.24, -long * .97), (.26, -long * .8), (.23, -long * .7)], 7), m, 50)
    prof = [(.80, 0), (.92, .2), (.84, .5), (.84, 2.3), (1.05, 2.6), (1.05, 3.0), (0, 3.05)]
    v, f = lathe(prof, 12)
    v = [(x * (1 - .06 * (i % 2)), y * (1 - .06 * (i % 2)), z) for i, (x, y, z) in enumerate(v)]
    b.put(part, "stone3", worn((v, f), seed, .04), m, 40)
    for z in (.62, 1.95):
        b.put(part, "iron", lathe([(.90, z - .16), (.97, z - .12), (.97, z + .12), (.90, z + .16)], 12), m, 30)
    for i in range(4):
        t = math.tau * i / 4 + .4
        d = Vector((math.cos(t), math.sin(t), 0))
        b.put(part, "iron", tube([d * .8 + Vector((0, 0, 1.3)), d * 1.4 + Vector((0, 0, 1.3))], [.2, 0], 4), m, 30)


def oni():
    b = Home("oni")
    r = np.random.default_rng(3)
    # stakes on the hill side, highest in the middle; every stake follows the ground
    ring = [(9.5 * math.cos(t) - 1, 9.0 * math.sin(t) - 5, t) for t in np.linspace(math.radians(-88), math.radians(96), 27)]
    for i, (x, z, t) in enumerate(ring):
        if i in (4, 5, 19):
            continue
        tall = 7.2 + 1.6 * math.sin(math.pi * i / 26) + (.7 if i % 3 == 0 else 0) - (3.2 if i == 18 else 0)
        b.stake("Stakes" + ("N" if i < 14 else "S"), x, z, tall, .56, i, (.35 * math.cos(t), .35 * math.sin(t)))
        m = b.on(x, z, math.degrees(t), tall / 2 - .3)
        b.solid(m, (1.18, 1.0, tall + .6))
    for h in (2.2, 5.2):
        for a, z in ((0, 4), (6, 18), (20, 27)):
            pts = [b.p(x - .62 * math.cos(t), y - .62 * math.sin(t), h) for x, y, t in ring[a:z]]
            if len(pts) > 2:
                b.put("Stakes" + ("N" if a < 14 and z < 14 else "S"), "rope", tube(pts, .15, 4), None, 60)
    # the way in from the west: two posts, a beam, and the temple rope he has carried off
    gate = [(-11.2, -9.6), (-11.2, -.6)]
    over = max(b.h(x, z) for x, z in gate)
    for x, z in gate:
        b.put("Gate", "wood", worn(lathe([(.78, -.8), (.72, 5), (.62, over + 11.6 - b.h(x, z))], 8), int(z * 3) + 90, .03), b.on(x, z), 40)
        b.put("Gate", "iron", lathe([(.82, 1.0), (.86, 1.1), (.85, 1.7), (.80, 1.8)], 8), b.on(x, z), 40)
        b.solid(b.on(x, z, 0, 5.4), (1.4, 1.4, 12))
    a, z = (spot(*g, over + 10.6) for g in gate)
    for q, w, past in ((0, .62, 2.4), (-2.3, .42, 1.0)):
        d = (z - a).normalized()
        b.put("Gate", "lacquer", tube([a - d * past + Vector((0, 0, q + .55 * (q == 0))), a.lerp(z, .5) + Vector((0, 0, q)), z + d * past + Vector((0, 0, q + .55 * (q == 0)))], [w * .8, w, w * .8], 6), None, 40)
    pts = [a.lerp(z, t) - Vector((-.95, 0, 2.5 + 2.6 * t * (1 - t))) for t in np.linspace(0, 1, 11)]
    fat = [.26 + .50 * math.sin(math.pi * i / 10) for i in range(11)]
    for k in range(2):
        twist = [p + Vector((0, math.cos(i * 1.5 + k * math.pi), math.sin(i * 1.5 + k * math.pi))) * fat[i] * .42 for i, p in enumerate(pts)]
        b.put("Gate", "rope", tube(curve(twist, 21), [float(np.interp(i / 2, range(11), fat)) * .72 for i in range(21)], 6), None, 70)
    for i in (2, 4, 6, 8):
        p = pts[i] - Vector((0, 0, fat[i]))
        # a paper streamer, folded three times
        for k in range(2):
            o = Vector((0, .30 * (k % 2) - .15, -.72 * k - .3))
            b.put("Gate", "cream", box((.05, .52, .74), 0), Matrix.Translation(p + o) @ rot(12 * (1 if k % 2 else -1), 0, 0), 20)
    # a floor of the cloister's flags where the drum stands level
    dx, dz = 1.4, -10.2
    base = b.on(dx, dz, 110)
    base.translation.z = max(b.h(dx + x, dz + z) for x in (-2, 2) for z in (-2, 2)) + .1
    for i, (w, d, h, up) in enumerate(((6.4, 5.6, 3.2, -1.4), (5.0, 4.2, .8, .5))):
        b.put("Drum", "stone3" if i else "stone", rough((w, d, h), .25, i + 9, .10), base @ at(0, 0, up, rot(0, 0, i * 5)), 30)
        b.solid(base @ at(0, 0, up), (w * .97, d * .97, h))
    t = base @ at(0, 0, .9)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.put("Drum", "lacquer", tube([(sx * 1.75, sy * 1.15, 0), (sx * 1.25, sy * .95, 1.9)], [.26, .22], 4), t, 30)
        b.put("Drum", "lacquer", box((.4, 3.4, .4), .06), t @ at(sx * 1.35, 0, 1.45), 30)
    skin = t @ at(0, 0, 3.7) @ rot(90, 0, 0)
    b.put("Drum", "lacquer", lathe([(1.95, -1.7), (2.35, -.9), (2.5, 0), (2.35, .9), (1.95, 1.7)], 16), skin, 50)
    for k in (-1, 1):
        b.put("Drum", "cream", lathe([(2.06, 1.45), (2.08, 1.72), (1.9, 1.86), (0, 1.90)] if k > 0 else [(0, -1.90), (1.9, -1.86), (2.08, -1.72), (2.06, -1.45)], 16), skin, 40)
        b.put("Drum", "navy", lathe([(.62, 1.89 * k), (1.18, 1.885 * k), (1.18, 1.97 * k), (.62, 1.98 * k)] if k > 0 else [(.62, -1.98), (1.18, -1.97), (1.18, -1.885), (.62, -1.89)], 14), skin, 30)
        b.put("Drum", "navy", lathe([(0, 1.88), (.30, 1.9), (0, 1.99)] if k > 0 else [(0, -1.99), (.30, -1.9), (0, -1.88)], 8), skin, 30)
        for i in range(12):
            a_ = math.tau * i / 12
            b.put("Drum", "gold", box((.2, .2, .2), .04), skin @ at(2.16 * math.cos(a_), 2.16 * math.sin(a_), 1.42 * k), 30)
    b.solid(skin, (4.4, 4.4, 3.6))
    # his banner: navy, a gold ring, the hem in rags
    px, pz = 6.2, -2.4
    m = b.on(px, pz, 180)
    b.put("Banner", "wood", tube([(0, 0, -1), (0, .1, 9), (.1, 0, 18.4)], [.34, .30, .2], 7), m, 40)
    b.put("Banner", "gold", lathe([(.2, 18.2), (.5, 18.7), (.14, 19.3), (0, 20.4)], 6), m, 40)
    b.put("Banner", "wood", tube([(-2.4, .5, 17.3), (2.6, .5, 17.1)], .17, 5), m, 40)
    grid = []
    for j, u in enumerate(np.linspace(0, 1, 7)):
        grid.append([(k * 2.1, .62 + .5 * u * math.sin(k * 2.2 + u * 5), 17.0 - 10.2 * u - (1.5 * (i % 2) if j == 6 else 0)) for i, k in enumerate(np.linspace(-1, 1, 7))])
    b.put("Banner", "navy", sheet(grid, .10), m, 60)
    wave = lambda x, z: .62 + .5 * ((17 - z) / 10.2) * math.sin(x / 2.1 * 2.2 + (17 - z) / 10.2 * 5)
    for off in (.17, -.27):
        ring_ = [(1.3 * math.cos(q), 0, 12.9 + 1.3 * math.sin(q)) for q in np.linspace(0, math.tau, 17)[:-1]]
        b.put("Banner", "gold", tube([(x, wave(x, z) + off * .55 - .0, z) for x, _, z in ring_], .17, 4, closed=True), m, 50)
        # a sword down through the ring
        b.put("Banner", "cream", tube([(0, wave(0, 15.2) + off * .6, 15.2), (0, wave(0, 12.5) + off * .6, 12.5), (0, wave(0, 9.4) + off * .6, 9.4)], [.22, .2, 0], 4), m, 40)
        b.put("Banner", "cream", tube([(-.62, wave(-.62, 14.5) + off * .6, 14.5), (.62, wave(.62, 14.5) + off * .6, 14.5)], .12, 4), m, 40)
    b.solid(m @ at(0, 0, 6), (.7, .7, 14))
    # the rack with his clubs
    rack = b.on(2.2, 2.0, 80)
    for x in (-3.3, 3.3):
        y0 = b.drop(rack, x, 0)
        b.put("Rack", "wood", rough((.6, .6, 6.4 - y0), .08, int(x * 5) + 20), rack @ at(x, 0, (6.4 + y0) / 2 - .5), 30)
        b.solid(rack @ at(x, 0, (6.4 + y0) / 2), (.7, .7, 7 - y0))
    b.put("Rack", "wood", rough((8.4, .5, .6), .08, 33), rack @ at(0, 0, 4.6), 30)
    b.solid(rack @ at(0, -.7, 3.2), (6.4, 1.6, 5.0))
    for i, (x, long) in enumerate(((-2.1, 4.6), (0, 5.2), (2.1, 4.2))):
        g = b.drop(rack, x, -1.9)
        # the head on the ground, the grip against the rail
        a, z = rack @ Vector((x, -2.0, g + .5)), rack @ Vector((x + .2, -.15, 5.2 + .4 * (i == 1)))
        q = Matrix.Translation(a + (z - a).normalized() * 2.7) @ (a - z).to_track_quat("Z", "Y").to_matrix().to_4x4()
        club(b, "Rack", q, long, i + 3)
    # the block where he tries blades: four stayed in it
    x, z = -4.4, 3.0
    m = b.on(x, z, 30)
    b.put("Block", "scraped", fluted([m @ Vector((0, 0, -.8)), m @ Vector((0, 0, .8)), m @ Vector((.05, 0, 2.5))], [1.75, 1.5, 1.42], 12, 6, .07, .05), None, 40)
    b.solid(m @ at(0, 0, 1), (2.8, 2.8, 3))
    for i, (kind, tilt, lean, turn) in enumerate((("katana", 16, 6, 10), ("long", -20, -8, 80), ("falchion", 26, 10, 150), ("leaf", -10, 14, 230))):
        sword(b, "Block", kind, m @ at(.55 * math.cos(turn), .55 * math.sin(turn), 2.6, rot(lean, tilt, turn)), .92)
    # the fire and its pot
    x, z = -4.6, -5.2
    for i in range(8):
        t = math.tau * i / 8
        b.put("Fire", ("stone", "stone2")[i % 2], rough((1.1, .85, .8), .18, i + 80, .07), b.on(x + 1.65 * math.cos(t), z + 1.65 * math.sin(t), i * 45 + 90, .2), 40)
    for i in range(4):
        t = math.tau * i / 4 + .5
        b.put("Fire", "char", tube([b.p(x + 1.3 * math.cos(t), z + 1.3 * math.sin(t), .2), b.p(x - .2 * math.cos(t), z - .2 * math.sin(t), .75)], [.24, .17], 5), None, 40)
    flame(b, "Glow", b.on(x, z, 0, .35), 1.15, 6)
    apex = b.p(x, z, 6.6)
    for i in range(3):
        t = math.tau * i / 3 + .3
        f = b.p(x + 2.5 * math.cos(t), z + 2.5 * math.sin(t), -.4)
        b.put("Fire", "wood", tube([f, apex + (apex - f).normalized() * .9], [.20, .14], 5), None, 40)
    b.put("Fire", "iron", tube([apex, apex - Vector((0, 0, 2.6))], .07, 4), None, 40)
    b.put("Fire", "iron", lathe([(0, -1.25), (.62, -1.12), (1.0, -.55), (.94, -.05), (1.08, .06), (1.0, .14), (.84, .02), (0, -.12)], 11), Matrix.Translation(apex - Vector((0, 0, 3.0))), 45)
    b.solid(b.on(x, z, 0, .4), (3.4, 3.4, 1.4))
    b.light(b.on(x, z, 0, 2.2), 13)
    # jars, and a drum of a column to sit on
    for x, z, s in ((-1.2, 5.2, 1.0), (.4, 6.0, 1.25), (-.2, 4.2, .8)):
        m = b.on(x, z) @ Matrix.Scale(s, 4)
        b.put("Block", "navy" if s > 1 else "cream", lathe([(.42, -.1), (.80, .5), (.86, 1.1), (.60, 1.7), (.28, 1.95), (.36, 2.2), (0, 2.15)], 10), m, 55)
        b.put("Block", "rope", lathe([(.36, 1.80), (.42, 1.9), (.34, 2.0)], 8), m, 50)
    m = b.on(-8.4, -5.0, 0, .75)
    b.put("Block", "stone3", worn(lathe([(1.45, -1.1), (1.5, -.9), (1.42, .55), (1.3, .7), (0, .74)], 12), 6, .05), m, 40)
    b.solid(m @ at(0, 0, -.2), (2.5, 2.5, 1.9))
    return b


# ---------------------------------------------------------------- colour

def colours_(b):
    from slime import DEEP, FOOT, LIGHT, MID, MILK
    ground = b.ground

    def paint(c):
        if b.mats == ["glow"]:
            return c.P * 0
        out = colours(c, ground, .55)
        P, top = c.P, c.N[:, 2]
        up = c.z * S - ground(-c.x * S, c.y * S)
        grain, cloud = noise(P, 9, 1), noise(P, .9, 2)
        new = np.zeros_like(P)

        def put(name, colour):
            w = c.mat(name)
            if w.any():
                new[w] = colour[w] if np.ndim(colour) == 2 else colour
        # the light of the jelly is painted, as it is in the slimes
        jl = mix(MID, DEEP, ramp(-top, -.35, .55) * .8)
        jl = mix(jl, LIGHT, ramp(top + (noise(P, 1.3, 61) - .5) * .9, .55, 1.0) * .75)
        jl = mix(jl, MILK, ramp(noise(P, 3.4, 62), .66, .74) * .55 + c.edge * .35)
        put("jelly", mix(jl, FOOT, ramp(-c.ao, -.55, -.15) * .55))
        mud, mud_deep = rgb("5B4433"), rgb("33261F")
        md = mix(mud, mud_deep, ramp(noise(P, 1.7, 63), .42, .62) * .7)
        put("mud", mix(md, rgb("7C6046"), ramp(grain, .55, .8) * .4 + c.edge * .3))
        put("puddle", mix(rgb("3A2D26"), rgb("6C6257"), ramp(noise(P * (1, 2.2, 1), 1.1, 64), .52, .60) * .55))
        fibre = noise(P * (6, 6, .7), 2.2, 65)
        bare = mix(rgb("C9A57A"), rgb("93694A"), ramp(fibre, .45, .66) * .65)
        put("bare", bare)
        bark = mix(ROOT, ROOT_DEEP, ramp(noise(P * (5, 5, .9), 2.0, 9), .42, .62) * .8)
        bark = mix(bark, mix(MOSS, MOSS_DEEP, .4), ramp(top + (noise(P, 2.4, 8) - .5) * 1.8, .5, 1.0) * .75)
        # rubbed off as high as a boar is, in strokes that go up and down
        rub = ramp(up + (noise(P * (7, 7, .8), 1.8, 66) - .5) * 5.5, .6, 1.5) * ramp(-up + (noise(P * (7, 7, .8), 1.8, 67) - .5) * 4.5, -5.0, -3.8)
        put("scraped", mix(bark, bare, rub * .95))
        band = ramp(noise(P * (1.1, 1.1, 9), 1.5, 68), .60, .68) * .85
        bi = mix(rgb("D9D2C4"), rgb("A89F94"), ramp(cloud, .45, .7) * .6 + ramp(grain, .6, .85) * .2)
        bi = mix(bi, rgb("37302F"), np.maximum(band, ramp(-up + (noise(P, 1.6, 69) - .5) * 5, -2.6, .2) * .8))
        put("birch", bi)
        put("bone", mix(rgb("EFE4CB"), rgb("A08A6C"), ramp(cloud, .48, .74) * .55 + ramp(-c.ao, -.6, -.2) * .5))
        put("antler", mix(rgb("CDB48C"), rgb("5F4636"), ramp(noise(P * (3, 3, 1), 3, 70), .46, .7) * .7))
        put("hole", mix(rgb("1D1822"), rgb("2B2630"), ramp(grain, .5, .8) * .5))
        put("rag", mix(rgb("93402F"), rgb("4E2229"), ramp(noise(P * (5, 5, .6), 1.8, 71), .42, .66) * .8))
        put("cream", mix(rgb("E5D9BD"), rgb("A8926F"), ramp(cloud, .5, .8) * .5))
        put("shield", mix(mix(rgb("A83A3A"), rgb("6A2830"), ramp(noise(P * (1, 1, 1), 4, 72), .5, .7) * .6), rgb("7A5A40"), ramp(noise(P, 6, 73), .62, .72) * .8 + c.edge * .3))
        put("rope", mix(rgb("D3C3A0"), rgb("866F52"), (np.sin((c.x + c.y + c.z * 1.3) * 34) > .2) * .55 + ramp(grain, .5, .8) * .2))
        put("navy", mix(mix(rgb("1F2D4C"), rgb("151D34"), ramp(noise(P * (3, 3, .6), 2, 74), .45, .7) * .7), rgb("38547F"), c.edge * .6 + ramp(grain, .65, .85) * .25))
        put("lacquer", mix(mix(rgb("93362D"), rgb("531F24"), ramp(noise(P * (1.5, 1.5, 1.5), 2.4, 75), .46, .72) * .7), rgb("BE5A43"), c.edge * .7))
        put("char", mix(rgb("2A2326"), rgb("5B4B44"), ramp(grain, .55, .8) * .5))
        put("straw", mix(rgb("A98F5C"), rgb("5F5636"), ramp(noise(P, 5, 76), .42, .66) * .8))
        put("wool", mix(rgb("C3CCD2"), rgb("55688A"), ramp(grain, .45, .75) * .6))
        sl = mix(rgb("A6A39A"), rgb("63636A"), ramp(cloud, .40, .70) * .65 + ramp(noise(P * (1, 1, 6), 1.2, 77), .56, .70) * .35)
        sl = mix(sl, rgb("C9C5B8"), c.edge * .6 + ramp(grain, .62, .85) * .2)
        moss = ramp(top + (noise(P, 2.2, 5) - .5) * 1.7, .62, .98)
        sl = mix(sl, mix(MOSS, MOSS_DEEP, ramp(noise(P, 6, 6), .4, .7)), moss * .85)
        put("slate", mix(sl, EARTH, ramp(-up + (noise(P, 2, 17) - .5) * 4, -1.2, .6) * .6))
        # veins run up a pitcher and run together at its mouth
        vein = np.abs(noise(P * (4.5, 4.5, .8), 1.7, 78) - .5)
        high = ramp(up, 1.5, 9)
        pi = mix(mix(rgb("6F8250"), rgb("3E5238"), ramp(cloud, .42, .7) * .7), rgb("9BA764"), c.edge * .5 + ramp(grain, .6, .85) * .25)
        put("pitcher", mix(pi, WINE, ramp(-vein, -.05 - .06 * high.mean() if len(high) else -.05, -.01) * .8 + high * .35))
        lp = mix(mix(WINE, rgb("B8465A"), .35), WINE_DEEP, ramp(noise(P, 3, 79), .48, .74) * .6 + ramp(-c.ao, -.5, -.1) * .6)
        put("lip", mix(lp, rgb("C4705A"), c.edge * .8))
        dark = mix(np.array([.40, .34, .42]), np.ones(3), .15 + .85 * np.clip(c.ao, 0, 1) ** 1.2)
        soft = c.mat("jelly")
        dark = np.where(soft[:, None], mix(np.ones(3), dark, .45), dark)
        new = new * dark * ((.95 + .10 * top) * (.8 + .2 * np.clip(c.tight, 0, 1)))[:, None]
        return out + new
    return paint


PLOTS = {"slime": slime, "boar": boar, "wolf": wolf, "spitter": spitter, "wendigo": wendigo, "oni": oni}
# where a player sees it from: eye X, Z, height over the ground there, then what is looked at; the enemy stands at a
# place of its own and looks to a heading
VIEWS = {
    "slime": ((14, 27, 9, 0, -2, 5), (-19, 14, 11, 1, -3, 5)),
    "boar": ((8, -29, 9, -1, -3, 3), (-20, 14, 10, 1, -3, 3)),
    "wolf": ((3, 34, 6, 0, 0, 5), (-22, 22, 9, 0, 0, 3)),
    "spitter": ((27, -8, 8, 0, 0, 3.5), (20, 22, 11, 0, 0, 3)),
    "wendigo": ((31, -2, 7, -1, -1, 8), (25, 1, 6, -1, -2, 8)),
    "oni": ((-32, -8, 8, -1, -5, 6), (-24, 14, 14, -1, -5, 4)),
}
STANDS = {"slime": (6.5, 9.5, 60), "boar": (2.5, -9.5, -60), "wolf": (3.5, 12.5, 80), "spitter": (12.5, -3.5, -10), "wendigo": (9.5, 3.5, 5), "oni": (-15.5, 5.5, 200)}
