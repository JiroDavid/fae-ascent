"""Vaelith's thorn-bound warden weapons: the first named set, one for each weapon type, in his steel, root wood and red
buds. Grip, length and hit size are the iron ones of art/held_weapons.py, so clips and hit boxes stay right.

    python3 art/weapons/fetch_tex.py                              the two sources the project did not have
    python3 art/weapons/warden_set.py [--fast] [--size 2048]      model, two atlases, FBX, meta.json
    python3 art/mobs/glow.py ../weapons/warden                    glow mask and lifted colour map of the buds

Built in kit space like held_weapons.py: the hand at the origin, the weapon along +z, edges along x, flats facing y.
Roblox gets (kit y, kit x, -kit z). Every mesh is one "part" of one art/mobs/pbr.py creature; the maps are
art/weapons/warden_bake.py."""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ART, "mobs"))
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "set "))
    sys.exit()

import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import parts_kit as K  # noqa: E402
import pbr  # noqa: E402
from pbr import rgb  # noqa: E402
from shapes import curve, lathe, tube  # noqa: E402
from vaelith import strand  # noqa: E402
sys.path.insert(0, HERE)
import warden_bake  # noqa: E402

OUT = os.path.join(ART, "out", "weapons", "warden")
PARTS = ("sword_shield", "shield", "greatsword", "daggers", "rapier", "claws", "staff", "scythe", "lute", "hammer")
BUDS = []       # (part, base, way, length): where the glow sits
GIRTH = dict(hammer=.86, shield=1.05, rapier=1.3, sword_shield=1.25)
TAU = math.tau


def V(*p):
    return Vector(p)


def lerp(a, b, t):
    return a + (b - a) * t


def table(rows):
    """rows of (z, value...): the values at any z, straight between the rows."""
    def f(z, i=0):
        zs = [r[0] for r in rows]
        return float(np.interp(z, zs, [r[i + 1] for r in rows]))
    return f


def turned(shape, axis_from=(0, 0, 1), axis_to=(1, 0, 0), at=(0, 0, 0)):
    m = Vector(axis_from).rotation_difference(Vector(axis_to).normalized())
    return [tuple(m @ Vector(p) + Vector(at)) for p in shape[0]], shape[1]


def rings(c, part, mat, loops, hard=38, flow=None):
    """A closed skin over loops of equal length; a loop of one point closes to a tip."""
    verts, ids, faces = [], [], []
    for loop in loops:
        ids.append(list(range(len(verts), len(verts) + len(loop))))
        verts += [tuple(p) for p in loop]
    for a, b in zip(ids, ids[1:]):
        n = max(len(a), len(b))
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1:
                faces.append((a[0], b[i], b[j]))
            elif len(b) == 1:
                faces.append((a[j], a[i], b[0]))
            else:
                faces.append((a[j], a[i], b[i], b[j]))
    if len(ids[0]) > 1:
        faces.append(tuple(ids[0]))
    if len(ids[-1]) > 1:
        faces.append(tuple(reversed(ids[-1])))
    c.mesh(part, mat, (verts, faces), hard, flow=flow)


def blade(c, part, rows, mat="steel", fuller=(0.0, 0.0), tip=None):
    """rows: (z, edge at -x, edge at +x, half thickness). Six facets a side: two honed bevels, two shoulders, a fuller."""
    loops = []
    for z, a, b, t in rows:
        mid, w = (a + b) / 2, (b - a) / 2
        f = w * .34 if fuller[0] <= z <= fuller[1] else w * .02
        d = .42 if fuller[0] <= z <= fuller[1] else 1.0
        top = [(b, 0), (mid + w * .6, t), (mid + f, t * .92), (mid, t * d), (mid - f, t * .92), (mid - w * .6, t)]
        loop = top + [(a, 0)] + [(x, -y) for x, y in reversed(top[1:])]
        loops.append([(x, y, z) for x, y in loop])
    if tip:
        loops.append([tip])
    rings(c, part, mat, loops, 26)


def spin(c, part, mat, profile, segs=10, at=(0, 0, 0), way=(0, 0, 1), hard=42, squash=1.0):
    """profile: (radius, height) along `way`."""
    c.mesh(part, mat, turned(lathe(profile, segs, squash=squash), (0, 0, 1), way, at), hard)


def bar(c, part, mat, pts, radii, sides=8, steps=10, flat=1.0, hard=50, up=(0, 1, 0)):
    path = curve(pts, steps)
    r = [float(np.interp(i / (steps - 1), np.linspace(0, 1, len(radii)), radii)) for i in range(steps)]
    c.mesh(part, mat, tube([tuple(p) for p in path], r, sides, flat, up=up), hard)


def horn(c, part, mat, pts, base, sides=6, steps=8, flat=.7, up=(0, 1, 0)):
    c.mesh(part, mat, K.horn([V(*p) for p in pts], base, 0, sides, steps, flat, up=up), 40)


def thorn(c, part, at, way, length=.16, base=.04, mat="thorn"):
    a, w = V(*at), V(*way).normalized()
    hook = V(0, 0, 1) - w * w.z
    pts = [a - w * .02, a + w * length * .6 + hook * length * .08, a + w * length + hook * length * .35]
    c.mesh(part, mat, tube(curve(pts, 4), [base, base * .66, base * .3, 0], 5, 1.0), 50)


def root(c, part, pts, r0, r1, seed=0, sides=6, steps=18, thorns=0, long=.15, mat="root", out=None):
    """A grown root through the points, thick to thin, running out to a point at both ends; thorns lean away from
    `out`(point)."""
    r0, r1 = r0 * GIRTH.get(part, 1.18), r1 * GIRTH.get(part, 1.18)

    def radius(u):
        return lerp(r0, r1, u) * min(1, .08 + .92 * u / .13) * min(1, (1 - u) / .3)
    shape, _ = strand(pts, radius, steps, sides, .82, .2, seed, True)
    c.mesh(part, mat, shape, 62)
    c.parts[part][-1]["path"] = [tuple(p) for p in curve(pts, 96)]
    c.parts[part][-1]["girth"] = (r0 + r1) / 2
    path = curve(pts, 40)
    rnd = random.Random(seed + 5)
    for k in range(thorns):
        i = int((k + .6) / (thorns + .4) * 30) + rnd.randint(0, 3)
        p, d = Vector(path[i]), (Vector(path[i + 1]) - Vector(path[i])).normalized()
        away = Vector(out(p)) if out else V(p.x, p.y, 0)
        if away.length < 1e-3:
            away = V(1, 0, 0)
        away = (away - d * away.dot(d)).normalized()
        r = radius(i / 39)
        thorn(c, part, p + away * r * .6, away + d * rnd.uniform(-.3, .5), long * rnd.uniform(.75, 1.15), max(r * .95, .034))


def hugging(c, part, pts, r):
    """The points of a hair of root, drawn in until it lies on whatever is already there."""
    verts, faces = [], []
    for piece in c.parts[part]:
        v, f = piece["shape"]
        faces += [tuple(i + len(verts) for i in face) for face in f]
        verts += [tuple(p) for p in v]
    tree = BVHTree.FromPolygons(verts, faces)
    out = []
    for p in curve(pts, 12):
        near, _, _, far = tree.find_nearest(Vector(p))
        out.append(tuple(near + (Vector(p) - near).normalized() * r * .8 if far > r * .8 else Vector(p)))
    return out


def rootlet(c, part, pts, seed, r=.022):
    """A hair of root off a thick one: it wanders over the surface and dives into it."""
    root(c, part, hugging(c, part, pts, r), r, r * .45, seed, 3, 11)


def coil(z0, z1, turns, start, rx, ry=None, cx=None, n=14):
    """Points wound round the weapon: rx, ry, cx are f(z)."""
    ry, out = ry or rx, []
    for i in range(n):
        u = i / (n - 1)
        z, t = lerp(z0, z1, u), TAU * (start + turns * u)
        out.append(((cx(z) if cx else 0) + math.cos(t) * rx(z), math.sin(t) * ry(z), z))
    return out


def bud(c, part, at, way, size=.1):
    """A closed red bud in three black sepals, the only thing on the set that glows."""
    a, w, size = V(*at), V(*way).normalized(), size * 1.25
    spin(c, part, "bud", [(0, -size * .2), (size * .62, size * .25), (size * .7, size * .8), (size * .45, size * 1.5), (0, size * 2.2)],
         7, tuple(a), tuple(w), 60)
    side = w.orthogonal().normalized()
    for k in range(3):
        d = side.copy()
        d.rotate(Matrix.Rotation(TAU * k / 3, 3, w))
        pts = [a - w * size * .25, a + d * size * .84 + w * size * .6, a + d * size * .42 + w * size * 1.9]
        c.mesh(part, "thorn", tube(curve(pts, 4), [size * .34, size * .34, size * .2, 0], 4, .5), 50)
    BUDS.append((part, a, w, size * 2.2))


def vine(c, part, z0, z1, amp, face, cx=None, mat="bronze", turns=2.0, thick=.022):
    """Engraving in relief: one stem winding up a blade, a curled leaf off every bend, both faces. face(z, dx) is how
    far the metal stands out at dx from the middle line."""
    cx = cx or (lambda z: 0.0)

    def at(z, dx, side):
        return (cx(z) + dx, side * (face(z, dx) + thick * .45), z)

    def stem(u, side):
        z = lerp(z0, z1, u)
        return at(z, math.sin(u * turns * TAU) * amp * .55 * (1 - u * .5), side)
    for side in (1, -1):
        c.mesh(part, mat, tube([stem(i / 23, side) for i in range(24)], [thick * (1 - i / 23 * .5) for i in range(24)], 3, .7, up=(0, 1, 0)), 70)
        for k in range(int(turns * 2)):
            u = (k + .5) / (turns * 2)
            p, s_, a = stem(u, side), -1 if k % 2 else 1, amp * (1 - u * .5)
            x0, z = p[0] - cx(p[2]), p[2]
            leaf = [at(z + .013, x0 + s_ * .009, side), at(z + a * .9, x0 + s_ * a * .55, side), at(z + a * 1.9, x0 + s_ * a * .15, side),
                    at(z + a * 1.45, x0 - s_ * a * .25, side)]
            big = thick / .022
            n, radii = (8, [.012, .03, .036, .032, .024, .017, .01, 0]) if amp > .06 else (5, [.012, .03, .028, .018, 0])
            c.mesh(part, mat, tube(curve(leaf, n), [r * big for r in radii], 3, .3, up=(0, 1, 0)), 70)


def fuller(z_of):
    """The face of a blade() cross section across its fuller: z_of(z) -> (half width, half thickness)."""
    def face(z, dx):
        w, t = z_of(z)
        return t * (.42 + .5 * min(1, abs(dx) / (w * .34)))
    return face


def grip(c, part, z0, z1, r, turns=5, squash=1.0):
    """Leather over the tang, two thongs crossed over it, an iron ferrule at each end."""
    spin(c, part, "leather", [(r * .93, z0), (r, z0 + .08), (r * .94, (z0 + z1) / 2), (r, z1 - .08), (r * .93, z1)], 10, squash=squash)
    n = int(turns * 9)
    for way in (1, -1):
        pts = [(math.cos(way * TAU * turns * i / n) * r * 1.02, math.sin(way * TAU * turns * i / n) * r * 1.02 * squash, lerp(z0 + .05, z1 - .05, i / n))
               for i in range(n + 1)]
        c.mesh(part, "wrap", tube(pts, [r * .15] * (n + 1), 3, 1.0), 70)
    for z, s in ((z0, 1), (z1, -1)):
        spin(c, part, "iron", [(r * .9, z - .05 * s), (r * 1.24, z - .02 * s), (r * 1.24, z + .045 * s), (r * 1.0, z + .085 * s)][::s], 10, squash=squash)


def band(c, part, z, r, h=.07, mat="iron", segs=10, squash=1.0):
    spin(c, part, mat, [(r * .86, z - h), (r, z - h * .6), (r * .95, z), (r, z + h * .6), (r * .86, z + h)], segs, squash=squash)


def pommel(c, part, z, r):
    """Vaelith's: a drop of old bronze on an iron neck, its point down."""
    spin(c, part, "iron", [(r * .7, z - r * .7), (r * .95, z - r * .25), (r * .75, z + r * .1)], 10)
    spin(c, part, "bronze", [(0, z - r * 3.0), (r * .7, z - r * 2.35), (r * 1.28, z - r * 1.55), (r * 1.1, z - r * .95), (r * .55, z - r * .6)], 8, squash=.68)


# ---------------------------------------------------------------- the weapons

def sword_shield(c, part="sword_shield"):
    """The Sworn Gate, its sword: the little brother of Vaelith's own leaf blade."""
    w = table([(.66, .22, .075), (.9, .245, .072), (1.25, .17, .068), (1.9, .205, .062), (2.55, .255, .056), (2.9, .265, .05), (3.15, .2, .042), (3.35, .09, .03)])
    zs = [.62, .9, 1.25, 1.6, 2.0, 2.45, 2.8, 3.05, 3.25]
    blade(c, part, [(z, -w(z), w(z), w(z, 1)) for z in zs], fuller=(.8, 2.6), tip=(0, 0, 3.46))
    vine(c, part, .95, 2.45, .085, fuller(lambda z: (w(z), w(z, 1))), mat="gold", thick=.021)
    # two unequal leaves sweep up along the blade, a langet between them
    for s, long in ((1, .5), (-1, .36)):
        horn(c, part, "bronze", [(0, 0, .6), (s * .3, 0, .6), (s * .55, 0, .72), (s * .6, 0, .7 + long)], .1, 6, 10, .55)
    spin(c, part, "iron", [(.13, .46), (.2, .6), (.17, .74), (.09, .92), (0, 1.02)], 8, squash=.6)
    grip(c, part, -.52, .48, .108, 4, .85)
    pommel(c, part, -.56, .11)
    # it came up this blade and holds guard to steel
    root(c, part, coil(.5, 2.15, 1.55, .0, lambda z: lerp(w(z) + .02, w(z) * .9, max(0, (z - 1.5))), lambda z: w(z, 1) + .045), .072, .014, 11, 6, 26, 3, .17)
    root(c, part, coil(.55, 1.55, 1.1, .52, lambda z: w(z) + .012, lambda z: w(z, 1) + .035), .048, .01, 12, 5, 18, 1, .13)
    root(c, part, [(-.5, -.05, .66), (-.24, -.13, .55), (.06, -.14, .62), (.2, -.08, .84)], .062, .02, 13, 6, 12, 1, .13)
    root(c, part, coil(-.55, -.84, 1.2, .3, lambda z: .15, lambda z: .11), .04, .012, 14, 5, 14)
    rootlet(c, part, [(.05, -.12, .66), (-.16, -.09, 1.0), (-.06, -.1, 1.4), (.14, -.07, 1.62), (.17, -.01, 1.8)], 15, .019)
    rootlet(c, part, [(-.2, -.1, .58), (-.45, -.05, .72), (-.5, .02, .98), (-.43, .0, 1.08)], 16, .02)
    rootlet(c, part, [(.0, .11, .6), (.14, .08, .95), (-.02, .085, 1.25), (-.13, .04, 1.45)], 17, .018)
    bud(c, part, (.2, -.1, .8), (.5, -.7, .5), .072)
    bud(c, part, (-.2, .07, 1.62), (-.8, .35, .45), .05)


def greatsword(c, part="greatsword"):
    """The Last Watch: a long bound ricasso, parrying lugs, a broad waisted blade."""
    w = table([(.95, .25, .1), (1.95, .24, .096), (2.05, .34, .09), (2.5, .42, .086), (3.4, .35, .078), (4.3, .42, .068), (5.0, .37, .056), (5.45, .22, .044)])
    zs = [.9, 1.45, 1.95, 2.08, 2.45, 2.95, 3.4, 3.9, 4.35, 4.8, 5.15, 5.5]
    blade(c, part, [(z, -w(z), w(z), w(z, 1)) for z in zs], fuller=(2.3, 4.7), tip=(0, 0, 5.9))
    vine(c, part, 2.3, 4.55, .15, fuller(lambda z: (w(z), w(z, 1))), mat="gold", turns=2.5, thick=.038)
    for s, lift in ((1, .42), (-1, .3)):
        # the lugs of the ricasso, and the long quillons drooping then rising
        horn(c, part, "steel", [(s * .2, 0, 1.98), (s * .46, 0, 2.02), (s * .62, 0, 2.2), (s * .64, 0, 2.2 + lift)], .1, 6, 9, .45)
        bar(c, part, "iron", [(s * .12, 0, .84), (s * .5, 0, .76), (s * .9, 0, .86), (s * 1.06, 0, 1.12)], [.12, .09, .07, .06], 6, 10, .75)
        spin(c, part, "bronze", [(0, -.09), (.095, -.02), (.07, .09), (0, .2)], 7, (s * 1.06, 0, 1.14), (s * .35, 0, 1))
    spin(c, part, "iron", [(.19, .62), (.31, .82), (.27, 1.0), (.17, 1.12), (0, 1.3)], 8, squash=.55)
    spin(c, part, "bronze", [(0, -.05), (.14, -.03), (.12, .03), (0, .05)], 8, (0, -.17, .85), (0, -1, 0))
    spin(c, part, "bronze", [(0, -.05), (.14, -.03), (.12, .03), (0, .05)], 8, (0, .17, .85), (0, 1, 0))
    grip(c, part, -1.1, .66, .14, 6, .85)
    pommel(c, part, -1.16, .16)
    rx, ry = lambda z: w(z) + .03, lambda z: w(z, 1) + .07
    root(c, part, coil(.7, 2.75, 1.8, .05, rx, ry, n=20), .11, .018, 21, 6, 25, 2, .24)
    root(c, part, coil(.75, 2.4, 1.7, .55, rx, ry, n=16), .078, .014, 22, 6, 26, 1, .2)
    root(c, part, [(-.8, -.04, .86), (-.45, -.16, .72), (-.05, -.2, .92), (.3, -.14, 1.4), (.2, -.12, 1.9)], .075, .018, 23, 6, 18, 2, .17)
    root(c, part, coil(-1.2, -1.55, 1.3, .1, lambda z: .21, lambda z: .15), .055, .012, 24, 5, 16)
    rootlet(c, part, [(.1, -.15, .9), (-.24, -.105, 1.5), (-.08, -.12, 2.05), (.3, -.08, 2.35), (.36, -.02, 2.55)], 25, .03)
    rootlet(c, part, [(-.3, -.1, .78), (-.62, -.07, .9), (-.82, .0, 1.0), (-.84, .02, 1.12)], 26, .03)
    rootlet(c, part, [(.05, .15, .95), (.28, .1, 1.45), (-.02, .12, 2.0), (-.26, .06, 2.3)], 27, .027)
    bud(c, part, (.27, -.15, 1.35), (.6, -.7, .4), .1)
    bud(c, part, (-.36, .08, 2.6), (-.8, .3, .5), .07)


def daggers(c, part="daggers"):
    """Gate Thorns: each a single great thorn, hooked."""
    edge = table([(.46, -.2, .15, .06), (.8, -.21, .14, .055), (1.2, -.15, .17, .048), (1.55, -.04, .23, .038), (1.82, .1, .29, .028)])
    zs = [.42, .68, .92, 1.18, 1.42, 1.64, 1.84]
    blade(c, part, [(z, edge(z, 0), edge(z, 1), edge(z, 2)) for z in zs], fuller=(.6, 1.45), tip=(.34, 0, 2.06))
    vine(c, part, .65, 1.45, .052, fuller(lambda z: ((edge(z, 1) - edge(z, 0)) / 2, edge(z, 2))), lambda z: (edge(z, 0) + edge(z, 1)) / 2,
         turns=1.5, thick=.018)
    horn(c, part, "bronze", [(0, 0, .42), (-.2, 0, .42), (-.34, 0, .52), (-.38, 0, .78)], .075, 6, 9, .6)
    horn(c, part, "bronze", [(0, 0, .42), (.18, 0, .38), (.3, 0, .26), (.34, 0, .12)], .07, 6, 8, .6)
    spin(c, part, "iron", [(.09, .3), (.15, .4), (.12, .52), (0, .66)], 8, squash=.6)
    grip(c, part, -.42, .3, .092, 3, .85)
    pommel(c, part, -.44, .095)
    root(c, part, coil(.34, 1.3, 1.3, .1, lambda z: (edge(z, 1) - edge(z, 0)) / 2 + .02, lambda z: edge(z, 2) + .035,
                       lambda z: (edge(z, 0) + edge(z, 1)) / 2), .058, .01, 31, 5, 20, 2, .12)
    root(c, part, [(.3, -.03, .2), (.16, -.11, .36), (-.08, -.11, .5), (-.14, -.07, .78)], .042, .012, 32, 5, 10, 1, .1)
    rootlet(c, part, [(.08, -.1, .4), (-.1, -.085, .68), (.03, -.075, .95), (.12, -.04, 1.1)], 33, .015)
    rootlet(c, part, [(-.1, .09, .46), (.08, .08, .66), (-.02, .06, .9)], 34, .015)
    bud(c, part, (.1, -.09, .42), (.55, -.7, .35), .055)


def rapier(c, part="rapier"):
    """Wardspine: a needle with a root spine up it, the hand inside a basket grown rather than forged."""
    w = table([(.6, .12, .05), (1.5, .085, .045), (3.0, .068, .036), (4.4, .044, .022)])
    zs = [.56, 1.1, 1.8, 2.6, 3.4, 4.0, 4.45]
    blade(c, part, [(z, -w(z), w(z), w(z, 1)) for z in zs], fuller=(.8, 2.4), tip=(0, 0, 4.83))
    root(c, part, coil(.55, 2.9, 2.6, .0, lambda z: w(z) + .022, lambda z: w(z, 1) + .026, n=26), .048, .006, 41, 5, 36, 7, .14)
    # the basket: five roots from the neck of the grip to an iron hoop
    hoop = [(math.cos(TAU * i / 24) * .44, math.sin(TAU * i / 24) * .42, .68 + .07 * math.sin(TAU * i / 24 * 2)) for i in range(25)]
    c.mesh(part, "iron", tube(hoop[:-1], [.038] * 24, 5, .8, closed=True), 60)
    inner = [(math.cos(TAU * i / 18) * .25, math.sin(TAU * i / 18) * .24, .86) for i in range(19)]
    root(c, part, [(math.cos(TAU * i / 8) * .25, math.sin(TAU * i / 8) * .24, .86 + .035 * (i % 2)) for i in range(10)], .036, .024, 49, 5, 20)
    for k in range(5):
        a = TAU * (k + .25) / 5
        pts = []
        for u, r, z, turn in ((0, .06, .38, -.5), (.35, .3, .42, -.2), (.7, .44, .54, 0), (1, .42, .72, .25)):
            pts.append((math.cos(a + turn) * r, math.sin(a + turn) * r * .95, z))
        root(c, part, pts + [(math.cos(a + .55) * .25, math.sin(a + .55) * .24, .86)], .062, .02, 42 + k, 5, 12, 1 if k % 2 else 0, .12)
    for k in range(3):
        a = TAU * (k + .7) / 3
        pts = [(math.cos(a + turn) * r, math.sin(a + turn) * r * .95, z) for r, z, turn in ((.12, .42, .7), (.4, .5, .25), (.43, .68, -.35), (.27, .85, -.8))]
        root(c, part, pts, .036, .014, 55 + k, 4, 10)
    for s, z in ((1, .5), (-1, .48)):
        bar(c, part, "bronze", [(0, 0, .5), (s * .4, 0, z), (s * .66, 0, z + .08 * s)], [.055, .04, .032], 6, 8)
        spin(c, part, "bronze", [(0, -.05), (.052, 0), (0, .09)], 6, (s * .66, 0, z + .09 * s), (s, 0, .3 * s))
    bar(c, part, "iron", [(.3, 0, .48), (.5, 0, .12), (.42, 0, -.34), (.08, 0, -.55)], [.032, .03, .03], 5, 14)
    spin(c, part, "iron", [(.08, .36), (.13, .48), (.1, .62), (0, .76)], 8, squash=.7)
    grip(c, part, -.48, .38, .072, 5)
    pommel(c, part, -.5, .078)
    rootlet(c, part, [(.1, -.05, .9), (-.06, -.07, 1.35), (.08, -.04, 1.75), (.04, .0, 2.0)], 58, .016)
    rootlet(c, part, [(.42, .03, .68), (.55, .02, .5), (.66, .0, .56)], 59, .015)
    bud(c, part, (.02, -.43, .66), (0, -1, .35), .062)


def claws(c, part="claws"):
    """Rootbound Grasp: three hooked thorns in an iron knuckle, lashed to the back of the hand by root."""
    for y, long in ((-.4, 1.5), (0.0, 1.75), (.4, 1.5)):
        lean = y * .12
        rows = []
        for u in (0, .18, .38, .58, .76, .9):
            z = .55 + long * u
            x = .13 + .17 * math.sin(math.pi * u * .85) - .3 * u ** 2.4
            half = .2 * (1 - u ** 1.7) + .022
            rows.append([(x - half, y + lean * u, z), (x - half * .2, y + lean * u + .075 * (1 - u * .7), z), (x + half, y + lean * u + .02, z),
                         (x + half, y + lean * u - .02, z), (x - half * .2, y + lean * u - .075 * (1 - u * .7), z)])
        rows.append([(-.17, y + lean, .55 + long)])
        rings(c, part, "steel", rows, 26)
        band(c, part, .56, .085, .09, "iron", 8)
        c.parts[part][-1]["shape"] = turned(c.parts[part][-1]["shape"], (0, 0, 1), (0, 0, 1), (.13, y, 0))
    for y, seed in ((-.2, 53), (.2, 54)):
        root(c, part, [(.02, y * 2.6, .42), (.3, y, .62), (.3, y * .3, .9), (.2, y * 1.2, 1.15)], .055, .01, seed, 5, 14, 1, .12, out=lambda p: (1, 0, 0))
    bar(c, part, "iron", [(.1, -.56, .4), (.13, 0, .46), (.1, .56, .4)], [.11, .14, .11], 8, 9, .8, up=(0, 0, 1))
    # the back of the hand: three lames, each over the next
    for i, (z, wide, lift) in enumerate(((.3, .5, .4), (.04, .46, .45), (-.2, .4, .5))):
        loops = []
        for dz, grow in ((-.11, 0), (.0, .03), (.2, -.02)):
            loops.append([(lift + grow - .5 * (abs(t) * wide) ** 2 + (.05 if k == 0 else -.03), t * wide, z + dz - .06 * t * t) for k, row in enumerate((0, 1))
                          for t in ([-1, -.55, 0, .55, 1] if row == 0 else [1, .55, 0, -.55, -1])])
        rings(c, part, "iron", loops, 34)
        spin(c, part, "bronze", [(0, 0), (.045, .012), (.028, .04), (0, .048)], 6, (lift + .06, 0, z + .04), (1, 0, 0))
    for y in (-.4, .4):
        bar(c, part, "leather", [(.42, y, -.12), (.02, y * 1.22, -.16), (-.12, y * .5, -.18)], [.07, .06, .06], 6, 8, .4, up=(0, 0, 1))
    root(c, part, [(.5, .34, -.28), (.56, -.06, -.02), (.52, -.36, .24), (.3, -.3, .46), (.1, -.14, .6), (.18, -.02, .86), (.16, .06, 1.2)], .085, .012, 51, 6, 28, 4, .16, out=lambda p: (1, p.y * .5, 0))
    root(c, part, [(.48, -.34, -.24), (.57, .1, .12), (.45, .38, .34), (.2, .5, .5), (.14, .42, .82), (.18, .44, 1.05)], .07, .012, 52, 6, 22, 3, .14, out=lambda p: (1, p.y * .5, 0))
    rootlet(c, part, [(.54, .1, -.16), (.55, .42, .12), (.3, .56, .3), (.14, .5, .44)], 55, .02)
    rootlet(c, part, [(.55, -.1, .1), (.5, -.46, .42), (.24, -.44, .62), (.16, -.4, .86)], 56, .018)
    bud(c, part, (.53, .02, .02), (1, -.1, .5), .07)


def staff(c, part="staff"):
    """Warden's Bough: a bough of three roots that opens round one great bud, held in two iron hoops."""
    spin(c, part, "root", [(.07, -2.0), (.092, -1.0), (.095, 2.0), (.085, 3.7)], 8)
    for k, seed in enumerate((61, 62, 63)):
        pts = coil(-1.98, 3.55, 1.75, k / 3, lambda z: .075, n=24)
        pts += [(math.cos(TAU * (k / 3 + 1.75) + a) * r, math.sin(TAU * (k / 3 + 1.75) + a) * r, z)
                for a, r, z in ((.5, .22, 3.95), (.9, .37, 4.3), (1.5, .3, 4.66), (2.2, .07, 4.84))]
        root(c, part, pts, .072, .034, seed, 6, 40, 0, .15)
        a = TAU * (k / 3 + 1.75) + .9
        thorn(c, part, (math.cos(a) * .38, math.sin(a) * .38, 4.28), (math.cos(a), math.sin(a), .5), .18, .048)
    for z, r in ((3.62, .17), (-.82, .15), (2.45, .14)):
        band(c, part, z, r, .09)
    for z, r in ((4.02, .29), (4.56, .335)):
        hoop = [(math.cos(TAU * i / 20) * r, math.sin(TAU * i / 20) * r, z) for i in range(21)]
        c.mesh(part, "iron", tube(hoop[:-1], [.028] * 20, 4, 1.4, closed=True), 60)
    bud(c, part, (0, 0, 3.96), (0, 0, 1), .28)
    spin(c, part, "steel", [(.05, 4.76), (.085, 4.84), (0, 5.0)], 6)
    spin(c, part, "iron", [(0, -2.28), (.06, -2.16), (.13, -2.02), (.11, -1.86), (.1, -1.78)], 8)
    grip(c, part, -.6, .6, .138, 5)
    for k, (z, y) in enumerate(((1.35, -1), (2.9, 1))):
        root(c, part, [(.05 * y, .08 * y, z - .5), (.16 * y, .04 * y, z), (.02 * y, -.15 * y, z + .35), (-.14 * y, -.02 * y, z + .6)], .04, .01, 64 + k, 5, 14, 2, .14)
    rootlet(c, part, coil(.7, 2.3, 1.4, .2, lambda z: .14, n=14), 66, .022)
    rootlet(c, part, coil(2.6, 3.9, 1.2, .7, lambda z: .15, n=12), 67, .022)
    rootlet(c, part, coil(-1.85, -.7, 1.1, .4, lambda z: .14, n=10), 68, .02)
    bud(c, part, (.15, .04, 2.92), (1, .2, .7), .065)


def scythe(c, part="scythe"):
    """Bramble Vigil: a reaper on a root haft, the blade grown into it and barbed along the back."""
    spin(c, part, "root", [(.08, -2.0), (.105, -.8), (.11, 2.0), (.1, 4.0)], 8)
    for k in range(2):
        root(c, part, coil(-1.95, 4.0, 2.4, k / 2, lambda z: .088, n=30), .055, .045, 71 + k, 6, 40)
    spin(c, part, "iron", [(0, -2.18), (.08, -2.1), (.14, -1.98), (.12, -1.84), (.105, -1.74)], 8)
    grip(c, part, -.6, .6, .132, 5)
    bar(c, part, "root", [(.04, 0, 1.56), (.27, 0, 1.73), (.42, 0, 1.66)], [.075, .06, .058], 6, 8)
    spin(c, part, "iron", [(0, -.04), (.072, -.02), (.06, .04), (0, .06)], 7, (.42, 0, 1.66), (1, 0, -.4))
    band(c, part, 1.58, .15)
    spin(c, part, "iron", [(.12, 3.62), (.19, 3.74), (.16, 3.95), (.19, 4.18), (.13, 4.32), (0, 4.47)], 9)

    def path(u):
        a = u * 1.15
        return V(-(.12 + 3.0 * math.sin(a) / math.sin(1.15)), 0, 4.1 + .25 * math.sin(u * math.pi) - 1.2 * u ** 2.2)
    loops, back = [], []
    for u in (0, .1, .22, .34, .46, .58, .7, .8, .89, .95):
        p = path(u)
        d = (path(min(u + .01, 1)) - path(max(u - .01, 0))).normalized()
        down = V(d.z, 0, -d.x)
        if down.z > 0:
            down = -down
        wide = .34 * (1 - u ** 1.8) + .03
        t = .062 * (1 - u * .65)
        spine = p - down * wide * .42
        back.append((spine, -down))
        sec = ((-.42, 0), (-.34, 1.2), (-.14, .55), (.1, .38), (.34, .7), (.58, 0), (.34, -.7), (.1, -.38), (-.14, -.55), (-.34, -1.2))
        loops.append([p + down * wide * a_ + V(0, b * t, 0) for a_, b in sec])
    loops.append([path(1.0)])
    rings(c, part, "steel", loops, 26)
    for side in (1, -1):
        pts = []
        for i in range(20):
            u = .08 + i / 19 * .6
            p = path(u)
            d = (path(u + .01) - path(u - .01)).normalized()
            down = V(d.z, 0, -d.x)
            if down.z > 0:
                down = -down
            pts.append(tuple(p + down * math.sin(i / 19 * 5 * math.pi) * .06 * (1 - u * .5) + V(0, side * .03 * (1 - u * .5), 0)))
        c.mesh(part, "bronze", tube(pts, [.015 * (1 - i / 19 * .6) for i in range(20)], 3, .8, up=(0, 1, 0)), 70)
    for i, long in ((2, .24), (4, .19), (6, .14)):
        p, up = back[i]
        thorn(c, part, p - up * .03, up + V(-.45, 0, 0), long, .06, "steel")
    horn(c, part, "steel", [(.08, 0, 4.12), (.24, 0, 4.16), (.36, 0, 4.06), (.43, 0, 3.86)], .1, 6, 8, .5)
    grow = [(.05, .1, 3.1), (.17, .02, 3.6), (.02, -.19, 4.0), (-.3, -.11, 4.36), (-.72, .085, 4.34), (-1.12, -.08, 4.3), (-1.5, .07, 4.3)]
    root(c, part, grow, .1, .012, 73, 6, 34, 4, .16, out=lambda p: (0, p.y, .4))
    root(c, part, [(-.06, -.09, 3.0), (-.14, .09, 3.55), (.1, .18, 4.02), (-.16, .13, 4.3), (-.5, -.07, 4.22), (-.86, .06, 4.14)], .072, .01, 74, 5, 26, 2, .13, out=lambda p: (0, p.y, .4))
    root(c, part, [(.1, .02, 1.9), (-.06, .12, 2.3), (-.1, -.08, 2.75), (.11, -.03, 3.2)], .04, .012, 75, 5, 14, 3, .14)
    rootlet(c, part, coil(2.1, 3.7, 1.6, .15, lambda z: .15, n=14), 76, .022)
    rootlet(c, part, [(.02, -.14, 3.7), (-.3, -.08, 4.02), (-.62, -.07, 4.2), (-.95, -.03, 4.28)], 77, .022)
    rootlet(c, part, coil(.75, 1.7, 1.2, .6, lambda z: .14, n=10), 78, .02)
    bud(c, part, (-.12, -.19, 3.92), (-.4, -.75, -.3), .08)
    bud(c, part, (.13, .05, 2.4), (1, .2, .6), .055)


def lute(c, part="lute"):
    """Nightwatch Lament: a dark bowl ribbed in iron, a pale face with a knot of root for its rose."""
    zc, zl = 2.85, 1.25

    def r(t):
        return max(.02, .93 * math.sin(math.pi * t) ** .8 * (1.0 - .25 * t))
    loops = []
    for i in range(13):
        t = i / 12
        z, w = zc - zl + 2 * zl * t, r(t)
        ring = [(math.cos(math.pi * k / 9) * w, -math.sin(math.pi * k / 9) * w * .52, z) for k in range(10)]
        ring += [(-w + 2 * w * k / 4, 0.0, z) for k in range(1, 4)]
        loops.append(ring)
    rings(c, part, "heart", loops, 30)
    for k in (1, 2, 3, 4):
        a = math.pi * k / 5
        pts = [(math.cos(a) * (r(i / 12) + .012), -math.sin(a) * (r(i / 12) + .012) * .52, zc - zl + 2 * zl * i / 12) for i in range(1, 12)]
        c.mesh(part, "iron", tube(pts, [.032] * 11, 4, .8, up=(0, 1, 0)), 60)
    # the face: a pale board inside a dark iron binding
    out_ = [(-r(i / 12), .01, zc - zl + 2 * zl * i / 12) for i in range(13)] + [(r(i / 12), .01, zc - zl + 2 * zl * i / 12) for i in range(12, -1, -1)]
    face = [(x * .9, .02, zc + (z - zc) * .93) for x, _, z in out_]
    rings(c, part, "board", [[(x, .0, z) for x, _, z in face], [(x, .045, z) for x, _, z in face]], 40)
    c.mesh(part, "iron", tube(out_ + [out_[0]], [.038] * (len(out_) + 1), 5, 1.0, up=(0, 1, 0)), 60)
    spin(c, part, "void", [(0, 0), (.27, .004), (.27, .012), (0, .014)], 14, (0, .042, 3.0), (0, 1, 0))
    for k, seed in enumerate((81, 82, 83)):
        pts = [(math.cos(TAU * (k / 3 + i / 9 * .72)) * (.29 + .035 * math.sin(i * 2.1 + k)), .066 + .012 * math.sin(i * 1.7),
                3.0 + math.sin(TAU * (k / 3 + i / 9 * .72)) * (.29 + .035 * math.sin(i * 2.1 + k))) for i in range(10)]
        root(c, part, pts, .046, .02, seed, 5, 18, 2, .09, out=lambda p: (p.x, .1, p.z - 3.0))
    c.mesh(part, "iron", K.loft([V(-.36, .08, 3.72), V(.36, .08, 3.72)], [K.rect(.1, .09, .025)] * 2, up=(0, 1, 0)), 40)
    bar(c, part, "root", [(0, -.085, -1.05), (0, -.08, .5), (0, -.08, 1.75)], [.155, .16, .18], 10, 6, .75)
    bar(c, part, "iron", [(0, .045, -.98), (0, .05, 1.7)], [.125, .14], 6, 4, .22)
    for i in range(4):
        c.mesh(part, "bronze", K.loft([V(-.135, .085, 1.3 - i * .46), V(.135, .085, 1.3 - i * .46)], [K.rect(.05, .045, .012)] * 2, up=(0, 1, 0)), 40)
    bar(c, part, "root", [(0, -.05, -.98), (0, -.2, -1.35), (0, -.36, -1.66)], [.15, .13, .11], 8, 7, .65, up=(1, 0, 0))
    for i in range(3):
        for s in (1, -1):
            y, z = -.11 - i * .095, -1.16 - i * .19
            spin(c, part, "iron", [(0, 0), (.03, .02), (.03, .2), (.062, .24), (.052, .32), (0, .34)], 6, (s * .08, y, z), (s, 0, 0))
    thorn(c, part, (0, -.38, -1.66), (0, -.5, -.6), .17, .07)
    for x in (-.072, 0, .072):
        c.mesh(part, "string", tube([(x, .135, 3.72), (x * .8, .128, -.95)], [.017, .017], 3, 1.0, up=(0, 1, 0)), 60)
    root(c, part, [(.02, -.2, .9), (-.15, -.1, 1.5), (-.56, -.03, 2.0), (-.87, -.03, 2.55), (-.82, -.1, 3.3), (-.5, -.14, 3.85)], .085, .014, 84, 6, 27, 2, .15, out=lambda p: (p.x, -.2, 0))
    root(c, part, [(-.02, -.19, 1.1), (.18, -.16, 1.75), (.6, -.05, 2.1), (.82, .02, 2.45), (.68, .04, 2.8)], .06, .012, 85, 5, 20, 2, .12, out=lambda p: (p.x, .1, 0))
    root(c, part, [(.0, -.19, 1.3), (-.2, -.38, 2.0), (.12, -.47, 2.7), (.42, -.37, 3.25), (.3, -.27, 3.85)], .052, .016, 86, 6, 22, 2, .13, out=lambda p: (p.x, -1, 0))
    root(c, part, [(.12, -.47, 2.7), (-.36, -.4, 3.1), (-.62, -.2, 3.45)], .036, .01, 87, 5, 12, 1, .11, out=lambda p: (p.x, -1, 0))
    rootlet(c, part, [(.0, -.21, .9), (.14, -.17, 1.45), (.34, -.3, 2.0), (.55, -.28, 2.55), (.6, -.16, 2.9)], 88, .022)
    rootlet(c, part, [(-.02, -.21, -.2), (.13, -.15, .25), (-.1, -.16, .7), (-.14, -.08, 1.0)], 89, .02)
    bud(c, part, (.12, -.49, 2.72), (.1, -.5, -.9), .06)
    bud(c, part, (-.83, .03, 2.45), (-.55, .65, .3), .08)
    bud(c, part, (.62, .08, 2.1), (.3, .8, -.4), .055)


def shield(c, part="shield"):
    """The Sworn Gate, its shield: the arched gate itself, portcullis shut, root grown through the bars.
    Kit x is up, z across, the face towards -y."""
    def outline(grow):
        pts = [(1.45 + .3 * (1 - abs(t) ** 1.7), t * 1.1) for t in (-1, -.72, -.4, 0, .4, .72, 1)]
        pts += [(1.45 - 3.05 * t, 1.1 * (1 - t ** 2.3)) for t in (.22, .42, .6, .76, .9)]
        pts.append((-1.6, 0.0))
        pts += [(1.45 - 3.05 * t, -1.1 * (1 - t ** 2.3)) for t in (.9, .76, .6, .42, .22)]
        return [(.1 + (x - .1) * grow, z * grow) for x, z in pts]

    def slab(mat, grow, y0, y1, bow=.11):
        rows = []
        for y, g in ((y0, grow * .98), (y1, grow)):
            rows.append([(x, y + bow * (z / 1.1) ** 2 * 1.6, z) for x, z in outline(g)])
        rings(c, part, mat, rows, 36)
    slab("iron", 1.0, -.5, -.6)
    slab("board", .88, -.57, -.65)
    bend = lambda z: .11 * (z / 1.1) ** 2 * 1.6
    edge = [(x, -.62 + bend(z), z) for x, z in outline(.97)]
    c.mesh(part, "bronze", tube(edge + [edge[0]], [.055] * (len(edge) + 1), 5, .75, up=(0, 1, 0)), 50)
    for z in (-.62, -.31, 0, .31, .62):
        top = 1.5 + .2 * (1 - (abs(z) / 1.1) ** 1.7) - .22
        low = 1.45 - 3.05 * (1 - abs(z) / 1.1) ** (1 / 2.3) + .32
        bar(c, part, "iron", [(low, -.69 + bend(z), z), ((low + top) / 2, -.695 + bend(z), z), (top, -.69 + bend(z), z)], [.07, .08, .074], 6, 5, up=(0, 1, 0))
        spin(c, part, "steel", [(.085, 0), (.045, .14), (0, .32)], 4, (low + .02, -.69 + bend(z), z), (-1, 0, 0))
    for x, half in ((.95, .9), (.05, .76)):
        bar(c, part, "iron", [(x, -.7 + bend(half), -half), (x, -.71, 0), (x, -.7 + bend(half), half)], [.09, .1, .09], 6, 9, .7, up=(0, 1, 0))
        for z in (-.62, -.31, .31, .62):
            spin(c, part, "bronze", [(0, 0), (.062, .012), (.038, .055), (0, .068)], 6, (x, -.75 + bend(z), z), (0, -1, 0))
    arch = [(1.02 + .36 * (1 - (z / .78) ** 2), -.72 + bend(z), z) for z in (-.78, -.56, -.3, 0, .3, .56, .78)]
    bar(c, part, "iron", arch, [.06, .085, .06], 6, 13, .8, up=(0, 1, 0))
    front = lambda p: (0, -1, 0)
    root(c, part, [(-1.3, -.66, .02), (-.85, -.79, -.12), (-.3, -.67, -.2), (.1, -.82, -.05), (.45, -.72, .02)], .12, .05, 91, 7, 22, 3, .14, out=front)
    root(c, part, [(.45, -.74, 0), (.72, -.79, .3), (1.0, -.66, .47), (1.2, -.78, .7), (1.05, -.6, 1.0)], .085, .016, 92, 6, 22, 3, .13, out=front)
    root(c, part, [(.45, -.74, 0), (.5, -.8, -.36), (.85, -.68, -.5), (1.1, -.79, -.32), (1.45, -.66, -.45)], .08, .016, 93, 6, 22, 2, .13, out=front)
    root(c, part, [(.4, -.73, .02), (0, -.76, .32), (-.35, -.66, .46), (-.3, -.75, .72), (.2, -.62, .9)], .065, .012, 94, 5, 20, 2, .12, out=front)
    rootlet(c, part, [(-.4, -.75, -.2), (-.55, -.73, -.52), (-.2, -.72, -.68), (.1, -.69, -.72)], 95, .026)
    rootlet(c, part, [(.0, -.79, .28), (-.6, -.72, .34), (-.85, -.7, .14), (-1.1, -.66, .3)], 96, .026)
    rootlet(c, part, [(.85, -.71, -.48), (.7, -.73, -.74), (.3, -.69, -.82)], 97, .022)
    bud(c, part, (.45, -.72, 0), (.25, -1, .05), .12)
    bud(c, part, (1.05, -.67, .52), (.5, -.8, .5), .065)
    for x in (.38, -.38):
        bar(c, part, "leather", [(x, -.52, .06), (x * .5, -.12, .0), (x * .5, -.12, -.0 - .01)], [.075, .07, .07], 6, 6, .7, up=(0, 0, 1))
    bar(c, part, "leather", [(-.42, -.085, 0), (0, -.065, 0), (.42, -.085, 0)], [.075, .08, .075], 8, 7, up=(0, 1, 0))


def hammer(c, part="hammer"):
    """Heartwood Maul: a billet of the old heartwood shod in iron, a blunt face and a thorn face."""
    spin(c, part, "root", [(.115, -1.05), (.135, .7), (.13, 3.3), (.14, 3.6)], 9)
    root(c, part, coil(.75, 3.4, 1.6, .15, lambda z: .14, n=22), .068, .06, 101, 6, 34, 2, .14)
    grip(c, part, -.7, .62, .155, 6)
    pommel(c, part, -1.08, .165)
    for z in (1.9, 3.28):
        band(c, part, z, .19, .08)

    def block(mat, stations, sides=8):
        loops = []
        for x, ry, rz in stations:
            loops.append([(x, math.cos(TAU * (k + .5) / sides) * ry, 3.8 + math.sin(TAU * (k + .5) / sides) * rz) for k in range(sides)])
        rings(c, part, mat, loops, 30)
    block("heart", ((-.72, .48, .52), (-.3, .44, .47), (.25, .45, .48), (.72, .5, .55)))
    block("iron", ((.6, .52, .57), (.68, .575, .62), (.98, .575, .62), (1.06, .5, .54)))
    block("iron", ((1.02, .4, .44), (1.18, .47, .5), (1.25, .42, .45)))
    block("iron", ((-1.04, .34, .38), (-.95, .53, .58), (-.68, .555, .6), (-.6, .5, .54)))
    block("steel", ((-1.45, .03, .03), (-1.18, .18, .2), (-1.0, .34, .37)), 6)
    for x in (-.82, .82):
        ry, rz = (.575, .62) if x > 0 else (.555, .6)
        for k in (0, 1, 3, 4, 5, 7):
            # on the flats of the eight-sided shoe
            a, flat_ = TAU * k / 8, math.cos(math.pi / 8) - .006
            spin(c, part, "bronze", [(0, 0), (.07, .015), (.045, .055), (0, .07)], 6,
                 (x, math.cos(a) * ry * flat_, 3.8 + math.sin(a) * rz * flat_), (0, math.cos(a), math.sin(a)))
    spin(c, part, "iron", [(.19, 3.42), (.22, 3.52), (.16, 3.62)], 9)
    spin(c, part, "iron", [(.15, 4.14), (.17, 4.26), (.09, 4.3), (0, 4.375)], 8)
    out = lambda p: (p.x * .2, p.y, p.z - 3.8)
    for k, (s, seed) in enumerate(((1, 102), (-1, 103))):
        pts = [(.02 * s, .15 * s, 2.55), (-.08 * s, .2 * s, 3.1), (.05 * s, .44 * s, 3.45), (.34 * s, .52 * s, 3.82), (.1 * s, .3 * s, 4.29),
               (-.28 * s, -.02 * s, 4.31), (-.45 * s, -.42 * s, 3.98), (-.3 * s, -.47 * s, 3.55)]
        root(c, part, pts, .12, .02, seed, 6, 36, 4, .17, out=out)
    root(c, part, [(.1, -.12, 3.3), (.45, -.3, 3.33), (.52, -.45, 3.75), (.4, -.33, 4.2)], .065, .014, 104, 5, 16, 1, .13, out=out)
    rootlet(c, part, coil(.8, 2.7, 1.3, .65, lambda z: .175, n=16), 105, .024)
    rootlet(c, part, [(.0, -.19, 2.9), (-.3, -.42, 3.4), (-.12, -.55, 3.8), (-.46, -.45, 4.15), (-.62, -.35, 4.2)], 106, .025)
    rootlet(c, part, [(.1, .2, 3.0), (.42, .38, 3.5), (.3, .53, 4.05), (.52, .4, 4.2)], 107, .025)
    bud(c, part, (.18, .5, 3.95), (.2, 1, .3), .09)
    bud(c, part, (-.3, -.5, 3.7), (-.3, -1, -.1), .07)


# ---------------------------------------------------------------- materials and paint

BUILD = dict(sword_shield=sword_shield, shield=shield, greatsword=greatsword, daggers=daggers, rapier=rapier, claws=claws,
             staff=staff, scythe=scythe, lute=lute, hammer=hammer)
STEEL, IRON, BRONZE, GOLD = rgb(188, 199, 221), rgb(66, 63, 68), rgb(132, 102, 66), rgb(226, 178, 78)
WINE, HEART, BOARD = rgb(108, 62, 46), rgb(108, 62, 44), rgb(172, 140, 104)
BUD, THORN = rgb(150, 26, 36), rgb(32, 24, 26)
BLADES = ("sword_shield", "greatsword", "daggers", "rapier", "claws", "scythe")

pbr.SURFACES["forged"] = dict(rough=.3, metal=1, locks=None)
pbr.SURFACES["rootwood"] = dict(rough=.72, metal=0, locks=None)


def creature():
    BUDS.clear()
    c = pbr.Creature("Warden", "warden", (0, 0, 0), (0, -1, 0))
    for name, surface, colour in (
            ("steel", "forged", STEEL), ("iron", "forged", IRON), ("bronze", "gold", BRONZE), ("gold", "gold", GOLD), ("root", "rootwood", WINE),
            ("heart", "wood", HEART), ("board", "wood", BOARD), ("leather", "leather", rgb(62, 42, 32)),
            ("wrap", "leather", rgb(34, 26, 24)), ("thorn", "horn", THORN), ("bud", "flesh", BUD),
            ("string", "cloth", rgb(214, 204, 178)), ("void", "cloth", rgb(10, 7, 8))):
        c.material(name, surface, colour)
    for part in PARTS:
        BUILD[part](c)
    return c


# ---------------------------------------------------------------- out

# kit (x, y, z) -> export frame, the one of held_weapons.py, so Roblox gets (kit y, kit x, -kit z)
TO_EXPORT = Matrix(((0, -1, 0, 0), (0, 0, -1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))


def meta(obs):
    out = {}
    for part, o in obs.items():
        co = np.array([v.co for v in o.data.vertices])
        lo, hi = co.min(0), co.max(0)
        mid, size = (lo + hi) / 2, hi - lo
        mean = co.mean(0) - mid
        out[part] = {"at": [round(float(v), 4) for v in (mid[1], mid[0], -mid[2])], "size": [round(float(v), 4) for v in (size[1], size[0], size[2])],
                     "tris": len(o.data.polygons), "mean": [round(float(v), 4) for v in (mean[1], mean[0], -mean[2])]}
    return out


def export(obs):
    import bpy
    copies = []
    for part, o in obs.items():
        o.name = part + "_design"
        me = o.data.copy()
        me.transform(TO_EXPORT)
        ob = bpy.data.objects.new(f"HW_{part}_warden", me)
        bpy.context.scene.collection.objects.link(ob)
        copies.append(ob)
    pbr.select(copies)
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT, "WardenWeapons.fbx"), use_selection=True, object_types={"MESH"}, global_scale=1.0, apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=True,
        mesh_smooth_type="FACE", use_triangles=True, colors_type="NONE", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    for ob in copies:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    for part, o in obs.items():
        o.name = part


def unwrap(obs):
    import bpy
    pbr.unwrap(obs, {})
    # thousands of small islands of root and wrap: pbr's margin leaves two thirds of the sheet empty
    pbr.select(list(obs.values()))
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0007, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def make(size=2048, fast=False):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    c = creature()
    obs = {}
    for part, pieces in c.parts.items():
        obs[part], _ = pbr.build_part(c, part, pieces)
    m = meta(obs)
    for part, row in m.items():
        print(f"set {part}: {row['tris']} tris, size {row['size']}, at {row['at']}")
    area = {p: sum(f.area for f in o.data.polygons) for p, o in obs.items()}
    groups, load = dict(a=[], b=[]), dict(a=0.0, b=0.0)
    for part in sorted(area, key=area.get, reverse=True):
        key = min(load, key=load.get)
        groups[key].append(part)
        load[key] += area[part]
    src = warden_bake.sources()
    for key, parts in groups.items():
        mine = {p: obs[p] for p in PARTS if p in parts}
        unwrap(mine)
        images, fill = warden_bake.bake(c, mine, size, OUT, f"warden_{key}", BUDS, BLADES, src)
        print(f"set atlas {key} {size}: {', '.join(mine)}; {fill:.0%} full, {size * math.sqrt(fill / load[key]):.0f} texels a stud")
        mat = pbr.pbr_material(f"warden_{key}", images)
        for part, o in mine.items():
            o.data.materials.clear()
            o.data.materials.append(mat)
            for f in o.data.polygons:
                f.material_index = 0
            m[part]["atlas"] = key
        for im in images.values():
            im.pack()
    if not fast:
        export(obs)
        with open(os.path.join(OUT, "meta.json"), "w", newline="\n") as f:
            json.dump(m, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "warden.blend"), compress=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    fast = "--fast" in args
    make(int(args[args.index("--size") + 1]) if "--size" in args else 1024 if fast else 2048, fast)
