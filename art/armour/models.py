"""The four armours of Data/Items on the blocky R15 body of a player: stiff pieces, each on one body part.

Space: x to his left, -y in front, z up, feet at 0, studs (art/npc_kit.py measured the body). A left limb is drawn once
and mirrored for the right one, unless the right one is drawn too. The rules that keep them from cutting into each other:
nothing reaches over a joint, skirts hang on the thighs, nothing on a shoulder stands higher than the ears."""
import math

import numpy as np

import shapes
from mathutils import Matrix

from kit import mix, noise, ramp, rgb
from sizes import REST
from shapes import _skin, at, curve, join, lathe, lock, rot, sheet, tube, turned

UT, LT, UA, LA, HAND, UL, LL, FOOT = "UpperTorso", "LowerTorso", "LeftUpperArm", "LeftLowerArm", "LeftHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot"


def box(size, bevel=0.0, taper=1.0):
    """Small boxes are plain: their painted edges do the work of a bevel."""
    return shapes.box(size, bevel if min(size[0], size[2]) > .5 else 0, taper)


def edge_of(hx, hy, a, n):
    """The point of a rounded box outline at angle a: 0 is his left, -90 the front, 90 the back."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return hx * math.copysign(abs(c) ** (2 / n), c), hy * math.copysign(abs(s) ** (2 / n), s)


CORNERS = (33, 57, 123, 147, 213, 237, 303, 327)


def shell(part, rows, angles=CORNERS, n=7.0):
    """A closed sleeve round a limb: rows from the bottom up, (z, grow) or (z, grow x, grow y, dx, dy)."""
    (cx, cy, _), (hx, hy, _) = REST[part]
    verts, rings = [], []
    for row in rows:
        z, gx = row[0], row[1]
        gy = row[2] if len(row) > 2 else gx
        dx, dy = (row[3], row[4]) if len(row) > 3 else (0, 0)
        rings.append(list(range(len(verts), len(verts) + len(angles))))
        for a in angles:
            x, y = edge_of(hx + gx, hy + gy, a, n)
            verts.append((cx + dx + x, cy + dy + y, z))
    return verts, _skin(rings)


def middles(a, b):
    """The middle of every flat side between two angles, where a hem can dip."""
    return [m + 360 * k for k in (-1, 0, 1) for m in (0, 90, 180, 270) if a + 12 < m + 360 * k < b - 12]


def band(part, z0, z1, g0, g1, dx=0, dy=0):
    """A raised ring round a limb without the sides nobody sees."""
    (cx, cy, _), (hx, hy, _) = REST[part]
    k = min(.012, (z1 - z0) / 4)
    verts, rings = [], []
    thin = z1 - z0 < .085
    for z, g in ((z0, g0), ((z0 + z1) / 2, g1), (z1, g0)) if thin else ((z0, g0), (z0 + k, g1), (z1 - k, g1), (z1, g0)):
        rings.append(list(range(len(verts), len(verts) + 8)))
        for t in CORNERS:
            x, y = edge_of(hx + g, hy + g, t, 7)
            verts.append((cx + dx + x, cy + dy + y, z))
    return verts, [(p[i], p[(i + 1) % 8], q[(i + 1) % 8], q[i]) for p, q in zip(rings, rings[1:]) for i in range(8)]


def wrap(part, a, b, rows, thick=.05, steps=10, n=7.0, hem=None):
    """An open piece of cloth or plate round a limb from angle a to b; rows from the top down (z, grow[, grow y]).
    hem(u) moves the lowest row, u from 0 to 1 along it."""
    (cx, cy, _), (hx, hy, _) = REST[part]
    grid = []
    marks = [a] + [c + 360 * k for k in (-1, 0, 1) for c in CORNERS if a + 4 < c + 360 * k < b - 4] + [b]
    if hem:
        marks = sorted(marks + middles(a, b))
    for i, row in enumerate(rows):
        z, gx = row[0], row[1]
        gy = row[2] if len(row) > 2 else gx
        line = []
        for t in marks:
            x, y = edge_of(hx + gx, hy + gy, t, n)
            u = (t - a) / (b - a)
            line.append((cx + x, cy + y, z + (hem(u) if hem and i == len(rows) - 1 else 0)))
        grid.append(line)
    return sheet([list(reversed(l)) for l in grid], thick)


def edging(part, a, b, z, grow, r=.03, steps=10, n=7.0, hem=None, segs=3):
    """A cord or a rim along the hem of a wrap."""
    (cx, cy, _), (hx, hy, _) = REST[part]
    marks = [a] + [c + 360 * k for k in (-1, 0, 1) for c in CORNERS if a + 4 < c + 360 * k < b - 4] + [b]
    if hem:
        marks = sorted(marks + middles(a, b))
    pts = []
    for t in marks:
        x, y = edge_of(hx + grow, hy + grow, t, n)
        pts.append((cx + x, cy + y, z + (hem((t - a) / (b - a)) if hem else 0)))
    return tube(pts, r, segs)


def stud(p, way, r=.05, h=.04, segs=6):
    from mathutils import Vector
    q = Vector(way).to_track_quat("Z", "Y").to_matrix().to_4x4()
    return turned(lathe([(r, -.02), (r, h * .4), (r * .6, h), (0, h * 1.15)], segs), at(*p, q))


def star(p, r, points=4, deep=.07, inner=.36, turn=0, way=(90, 0, 0)):
    """A star that stands a little off the cloth, looking to the front."""
    v = [(0, 0, deep)]
    for i in range(points * 2):
        a = math.pi * i / points + math.radians(turn)
        q = r if i % 2 == 0 else r * inner
        v.append((q * math.sin(a), q * math.cos(a), 0))
    n = points * 2
    v.append((0, 0, -.02))
    f = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(n + 1, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return turned((v, f), at(*p, rot(*way)))


def plate(part, x, z, w, h, y, thick=.05, bevel=.015, tilt=0):
    return turned(box((w, thick, h), bevel), at(x, y, z, rot(0, tilt, 0)))


def round_neck(rows, segs=10, squash=.94, dy=0.0, a=0, b=360):
    """A closed ring round the neck, (z, radius) from the inside bottom over the top to the outside bottom."""
    verts, rings = [], []
    for z, r in rows:
        rings.append(list(range(len(verts), len(verts) + segs)))
        verts += [(r * math.cos(math.tau * i / segs), dy + r * squash * math.sin(math.tau * i / segs), z) for i in range(segs)]
    f = []
    for p, q in zip(rings, rings[1:] + rings[:1]):
        for i in range(segs):
            j = (i + 1) % segs
            f.append((p[i], p[j], q[j], q[i]))
    return verts, f


# ---------------------------------------------------------------- Street Wanderer: a student's long coat

def street_wanderer(add):
    # waistcoat over the shirt, the coat stands open over it
    add(UT, "vest", wrap(UT, -122, -58, [(3.98, .03), (3.3, .035), (2.56, .035)], .03, 4))
    for z in (3.62, 3.30, 2.98):
        add(UT, "gold", stud((0, -.56, z), (0, -1, 0), .05, .04, 6))
    add(UT, "coat", wrap(UT, -64, 244, [(4.33, -.03), (4.24, .06), (3.55, .09), (2.95, .075), (2.55, .13)], .06, 16), 45)
    for sx in (1, -1):
        # lapels fold back from a deep neck
        lap = [[(sx * .14, -.60, 4.20), (sx * .36, -.625, 4.30), (sx * .56, -.60, 4.30)], [(sx * .20, -.66, 3.86), (sx * .46, -.665, 3.98), (sx * .70, -.625, 4.02)],
               [(sx * .24, -.655, 3.42), (sx * .32, -.665, 3.44), (sx * .40, -.655, 3.46)]]
        add(UT, "lapel", sheet(lap if sx < 0 else [list(reversed(l)) for l in lap], .04), 30)
        for z in (3.18, 2.86):
            add(UT, "gold", stud((sx * .56, -.605, z), (0, -1, 0), .055, .045, 6))
        add(UT, "lapel", plate(UT, sx * .60, 2.74, .34, .09, -.63, .05, .012))
    for t in (-64, 244):
        x, y = edge_of(.972 + .10, .502 + .10, t, 7)
        add(UT, "lapel", tube([(x, y - .02, 3.50), (x, y - .02, 2.56)], .035, 3), 40)
    # a turned down collar, and the scarf every student has
    add(UT, "coat", round_neck([(4.24, .66), (4.40, .68), (4.44, .73), (4.26, .86), (4.20, .80)], 10), 35)
    add(UT, "scarf", round_neck([(4.20, .60), (4.36, .60), (4.42, .655), (4.34, .72), (4.22, .70)], 10, dy=-.02), 60)
    add(UT, "scarf", lock([(.08, -.68, 4.24), (.20, -.79, 3.88), (.20, -.77, 3.36)], .27, 3, .24, up=(0, 1, 0), tip=False), 40)
    add(UT, "scarf", lock([(-.02, -.68, 4.24), (-.13, -.78, 3.98), (-.17, -.77, 3.68)], .23, 2, .24, up=(0, 1, 0), tip=False), 40)
    add(UT, "scarf", stud((.03, -.70, 4.24), (0, -1, 0), .17, .13, 7))
    # the strap of the satchel, over the right shoulder
    add(UT, "leather", tube([(-.64, -.30, 4.40), (-.54, -.65, 4.06), (0, -.725, 3.34), (.62, -.66, 2.66)], .095, 4, .3, up=(0, -1, .5)), 30)
    add(UT, "leather", tube([(-.62, .64, 4.08), (-.66, .30, 4.40), (-.64, -.32, 4.40)], .095, 4, .3, up=(0, 1, 1)), 30)
    add(UT, "leather", tube([(-.62, .64, 4.10), (.46, .67, 2.62)], .095, 4, .3, up=(0, 1, 0)), 30)
    add(UT, "gold", turned(box((.18, .05, .20), .02), at(-.22, -.72, 3.60, rot(0, 45, 0))))
    # half a belt across the back pulls the coat in
    add(UT, "lapel", turned(box((.92, .06, .15), .02), at(0, .61, 2.98)))
    for sx in (1, -1):
        add(UT, "gold", stud((sx * .36, .64, 2.98), (0, 1, 0), .05, .04, 6))
    # hips
    add(LT, "leather", band(LT, 2.26, 2.585, .05, .075), 40)
    add(LT, "gold", turned(box((.32, .06, .28), .03), at(0, -.60, 2.37)))
    add(LT, "leather", turned(box((.17, .08, .14), .02), at(0, -.61, 2.37)))
    add(LT, "coat", wrap(LT, -52, 232, [(2.64, .10), (2.42, .105), (2.17, .125)], .045, 12), 45)
    # the satchel rides behind him: a scroll, and the flap with the academy's star
    add(LT, "leather", turned(box((.86, .30, .56), .05), at(.34, .80, 2.28)), 30)
    add(LT, "flap", turned(box((.90, .07, .36), .03), at(.34, .965, 2.40, rot(6, 0, 0))), 30)
    add(LT, "gold", star((.34, 1.02, 2.33), .12, 4, .04, .4, 0, (-90, 0, 0)), 15)
    add(LT, "paper", turned(lathe([(.0, -.36), (.085, -.35), (.085, .35), (0, .36)], 7), at(.34, .80, 2.61, rot(0, 90, 0))), 40)
    add(LT, "scarf", turned(lathe([(.095, -.05), (.095, .05)], 7), at(.34, .80, 2.61, rot(0, 90, 0))), 40)
    # the skirt of the coat, one wing for each thigh
    hem = lambda u: .10 * math.cos(u * math.pi * 2)
    add(UL, "coat", wrap(UL, -96, 100, [(2.34, .13), (1.86, .18), (1.34, .26)], .05, 9, hem=hem), 45)
    add(UL, "lapel", edging(UL, -96, 100, 1.345, .245, .035, 9, hem=hem), 60)
    # sleeves
    add(UA, "coat", shell(UA, [(3.16, .09), (3.22, .075), (3.70, .07), (4.16, .085), (4.29, .02), (4.33, -.12)]), 45)
    add(UA, "lapel", turned(box((.62, .30, .06), .02), at(1.44, 0, 4.33)), 30)
    add(UA, "gold", stud((1.60, 0, 4.35), (0, 0, 1), .07, .04, 6))
    for z in (3.42, 3.56):
        add(UA, "gold", band(UA, z, z + .07, .085, .10), 30)
    add(LA, "coat", shell(LA, [(2.60, .10), (2.80, .085), (3.26, .07)]), 45)
    add(LA, "lapel", shell(LA, [(2.50, .09), (2.51, .125), (2.86, .135), (2.90, .10)]), 35)
    add(LA, "gold", stud((2.105, 0, 2.70), (1, 0, 0), .06, .04, 6))
    # boots
    add(LL, "leather", shell(LL, [(.24, .045), (.60, .06), (.98, .08)]), 45)
    add(LL, "flap", shell(LL, [(.90, .10), (.93, .125), (1.08, .13), (1.10, .09)]), 35)
    add(LL, "flap", turned(box((.98, .05, .10), .015), at(.498, -.555, .52)), 30)
    add(LL, "gold", turned(box((.17, .05, .16), .02), at(.76, -.575, .52)), 30)
    add(FOOT, "leather", shell(FOOT, [(.07, .05, .05), (.22, .045, .05), (.34, .0, .0)]), 45)
    add(FOOT, "sole", shell(FOOT, [(0, .075, .09), (.085, .075, .09)]), 30)


# ---------------------------------------------------------------- Shadow Rogue: pelts and bridge thread

def fringe(add, part, mats, a, b, z, grow, count, length, wide=1.5, lean=.32, seed=1):
    """A row of tufts round a limb, evenly spaced along its outline: each one a flat wedge that ends in a point."""
    (cx, cy, _), (hx, hy, _) = REST[part]
    r = np.random.default_rng(seed)
    line = np.array([edge_of(hx + grow, hy + grow, a + (b - a) * i / 400, 7) for i in range(401)])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    step = far[-1] / count
    for i in range(count):
        s = far[-1] * (i + .5) / count
        p = np.array([np.interp(s, far, line[:, k]) for k in (0, 1)])
        q = np.array([np.interp(min(s + .02, far[-1]), far, line[:, k]) - np.interp(max(s - .02, 0), far, line[:, k]) for k in (0, 1)])
        q /= np.linalg.norm(q)
        o = np.array((q[1], -q[0]))
        h, w = length * (1 + r.uniform(-.22, .22)), step * wide / 2
        at_ = lambda along, out, up: (cx + p[0] + q[0] * along + o[0] * out, cy + p[1] + q[1] * along + o[1] * out, z + up)
        v = [at_(-w, -.03, 0), at_(w, -.03, 0), at_(0, .035, .05), at_(r.uniform(-.3, .3) * w, .02 + h * lean, -h), at_(0, .06 + h * lean * .3, -h * .42)]
        add(part, mats[i % len(mats)], (v, [(0, 2, 1), (0, 1, 3), (0, 4, 2), (1, 2, 4), (0, 3, 4), (1, 4, 3)]), 50)


def stitches(add, part, mat, path, size=.10, r=.014, cross=True):
    """Bridge thread: short crossed stitches along a seam. path: (point, way along, way out)."""
    for p, along, out in path:
        p, along, out = (np.array(v, float) for v in (p, along, out))
        side = np.cross(along, out)
        for k in (1, -1) if cross else (1,):
            a, b = p + side * size * .5 + along * size * .42 * k, p - side * size * .5 - along * size * .42 * k
            add(part, mat, tube([tuple(a), tuple(b)], r, 3), 60)


def shadow_rogue(add):
    add(UT, "hide", shell(UT, [(2.55, .07), (2.70, .06), (3.60, .055), (4.20, .06), (4.32, -.06)]), 40)
    # the jerkin closes at the side of the chest, sewn with thick pale thread
    add(UT, "dark", turned(box((.46, .05, 1.52), .02), at(.30, -.565, 3.42, rot(0, 7, 0))), 30)
    stitches(add, UT, "thread", [((.05 + .11 * (1 - i / 5), -.60, 2.86 + i * .24), (0, 0, 1), (0, -1, 0)) for i in (.4, 2.0, 3.6)], .16, .02)
    # knives across the chest
    add(UT, "strap", tube([(-.70, -.30, 4.36), (-.52, -.62, 3.98), (.02, -.66, 3.34), (.66, -.62, 2.72)], .11, 4, .28, up=(0, -1, .5)), 30)
    add(UT, "strap", tube([(-.70, .60, 4.02), (-.74, .20, 4.38), (-.70, -.32, 4.36)], .11, 4, .28, up=(0, 1, 1)), 30)
    add(UT, "strap", tube([(-.70, .60, 4.02), (.66, .60, 2.72)], .11, 4, .28, up=(0, 1, 0)), 30)
    for i in range(3):
        x, z = -.33 + i * .27, 3.76 - i * .32
        m = at(x, -.72, z, rot(0, 10, 0))
        add(UT, "steel", turned(join(turned(lathe([(0, -.26), (.055, -.14), (.05, .02), (0, .03)], 4, squash=.4), rot())), m), 20)
        add(UT, "dark", turned(box((.075, .07, .17), .02), m @ at(0, 0, .11)), 30)
        add(UT, "steel", turned(lathe([(.045, -.02), (.045, .02)], 6), m @ at(0, 0, .23, rot(90, 0, 0))), 40)
    # the hood lies on his back, its rim round the neck
    add(UT, "hood", round_neck([(4.20, .62), (4.36, .62), (4.46, .70), (4.42, .84), (4.22, .88)], 10, .92, .04), 60)
    grid = []
    for z, w, y in ((4.40, .56, .74), (4.16, .66, .90), (3.84, .54, .88), (3.52, .30, .76), (3.30, .05, .66)):
        grid.append([(-w * u, y - .30 * u * u * (w / .66) - .02, z + .05 * abs(u)) for u in (-1, -.5, 0, .5, 1)])
    add(UT, "hood", sheet([list(reversed(l)) for l in grid], .16), 60)
    # ruff of the ridge wolf between hood and shoulders
    fringe(add, UT, ("fur", "pale", "fur"), -66, 66, 4.30, -.02, 8, .34, 1.6, .6, 4)
    fringe(add, UT, ("fur", "pale", "fur"), 114, 246, 4.30, -.02, 8, .34, 1.6, .6, 5)
    # clasp: two fangs and a teal stone, a rune-binder's work
    add(UT, "steel", stud((0, -.70, 4.16), (0, -1, 0), .13, .07, 8))
    add(UT, "rune", stud((0, -.76, 4.16), (0, -1, 0), .06, .06, 6))
    for sx in (1, -1):
        add(UT, "bone", tube(curve([(sx * .08, -.72, 4.10), (sx * .15, -.76, 3.96), (sx * .08, -.74, 3.80)], 4), [.05, .045, .03, 0], 5), 50)
    # hips
    add(LT, "strap", band(LT, 2.30, 2.52, .06, .085), 40)
    add(LT, "strap", tube(curve([(-1.02, -.30, 2.42), (-.60, -.62, 2.28), (.10, -.64, 2.16), (.80, -.60, 2.24), (1.04, -.30, 2.42)], 7), .06, 4, .4, up=(0, 1, 0)), 40)
    add(LT, "steel", turned(box((.30, .06, .26), .03), at(0, -.61, 2.41)))
    add(LT, "rune", star((0, -.655, 2.41), .09, 4, .035, .4), 15)
    add(LT, "hide", turned(box((.34, .14, .30), .05), at(-.60, -.62, 2.24)), 30)
    add(LT, "dark", turned(box((.36, .07, .16), .02), at(-.60, -.70, 2.33)), 30)
    # a pelt on the left thigh, knife and strap on the right one
    add(UL, "pelt", wrap(UL, -114, 112, [(2.36, .11), (1.98, .15), (1.52, .18)], .06), 50)
    fringe(add, UL, ("pelt", "fur"), -114, 112, 1.60, .165, 12, .30, 1.5, .25, 6)
    add("RightUpperLeg", "pelt", wrap("RightUpperLeg", 80, 240, [(2.36, .10), (2.02, .14), (1.68, .17)], .06), 50)
    fringe(add, "RightUpperLeg", ("pelt", "fur"), 80, 240, 1.76, .155, 7, .28, 1.5, .25, 8)
    for z in (1.98, 1.60):
        add("RightUpperLeg", "strap", band("RightUpperLeg", z, z + .115, .04, .06), 40)
    m = at(-1.075, -.10, 1.72, rot(0, 0, 90))
    add("RightUpperLeg", "dark", turned(box((.24, .09, .62), .03, 1.1), m), 30)
    add("RightUpperLeg", "steel", turned(box((.30, .10, .05), .01), m @ at(0, 0, .34)), 30)
    add("RightUpperLeg", "strap", turned(box((.09, .08, .26), .02), m @ at(0, 0, .48)), 30)
    # arms: a pelt cap, wrapped forearms with a guard along the outside
    add(UA, "hide", shell(UA, [(3.16, .07), (3.22, .055), (3.90, .055), (4.10, .06)]), 45)
    add(UA, "pelt", shell(UA, [(3.80, .13), (3.98, .14), (4.22, .10), (4.34, -.05)]), 60)
    fringe(add, UA, ("fur", "pelt"), -150, 150, 3.90, .115, 13, .36, 1.6, .28, 12)
    fringe(add, UA, ("pale", "fur"), -140, 140, 4.20, .10, 10, .30, 1.6, .40, 3)
    stitches(add, UA, "thread", [((1.472 + .57, y, 3.34), (0, 1, 0), (1, 0, 0)) for y in (-.26, 0, .26)], .14, .018, False)
    add(LA, "wrapc", shell(LA, [(2.48, .04)] + [(2.50 + i * .25 + d, g) for i in range(3) for d, g in ((0, .095), (.23, .055))] + [(3.26, .03)]), 25)
    add(LA, "steel", turned(box((.08, .34, .66), .035, .72), at(2.09, 0, 2.86)), 30)
    add(LA, "rune", turned(star((0, 0, 0), .11, 4, .04, .4), at(2.13, 0, 2.86, rot(0, 0, 90))), 15)
    for z in (3.06,):
        add(LA, "strap", band(LA, z, z + .08, .08, .095), 40)
    # soft boots, bound
    add(LL, "hide", band(LL, .24, 1.10, .04, .075), 45)
    add(LL, "wrapc", shell(LL, [(.27, .03)] + [(.28 + i * .29 + d, g) for i in range(2) for d, g in ((0, .095), (.27, .06))] + [(.88, .04)]), 25)
    add(LL, "pelt", shell(LL, [(.84, .08), (.90, .125), (1.08, .11), (1.13, .04)]), 45)
    fringe(add, LL, ("pelt", "fur"), -180, 180, .92, .10, 11, .25, 1.6, .10, 5)
    add(FOOT, "hide", shell(FOOT, [(.06, .045, .05), (.24, .04, .045), (.34, -.02, -.02)]), 45)
    add(FOOT, "dark", shell(FOOT, [(0, .06, .07), (.07, .06, .07)]), 30)


# ---------------------------------------------------------------- Astral Knight: the castle's gold and white guard

def astral_knight(add):
    mail = [(2.56, .035), (4.10, .035), (4.28, .0)]
    add(UT, "mail", shell(UT, mail), 45)
    # breastplate with a keel, white, gold along every edge
    grid = []
    for z, w, y, k in ((4.16, .56, -.60, .02), (4.02, .84, -.64, .06), (3.60, .93, -.68, .15), (3.20, .86, -.66, .14), (2.90, .74, -.63, .07)):
        grid.append([(-u * w, y + .14 * abs(u) ** 2.5 - k * (1 - abs(u)), z) for u in (-1, -.62, -.25, 0, .25, .62, 1)])
    add(UT, "plate", sheet([list(reversed(l)) for l in grid], .07), 28)
    row = lambda i, dz=0: [(x, y - .012, z + dz) for x, y, z in grid[i]]
    add(UT, "gold", tube(row(4), .042, 3), 50)
    add(UT, "gold", tube(row(0, .01), .036, 3), 50)
    for sx in (0, -1):
        add(UT, "gold", tube([(g[sx][0], g[sx][1] - .012, g[sx][2]) for g in grid], .036, 3), 50)
    # the star over the keel with a teal stone in it
    add(UT, "gold", star((0, -.86, 3.62), .40, 4, .09, .24, 0), 12)
    add(UT, "gold", star((0, -.84, 3.62), .25, 4, .06, .34, 45), 12)
    add(UT, "gem", turned(lathe([(.085, 0), (.075, .05), (0, .11)], 6), at(0, -.92, 3.62, rot(90, 0, 0))), 15)
    # back plate, spine and a crescent moon
    back = [[(-x, y, z) for x, y, z in ((-w, .56, z), (-w * .5, .625, z), (0, .66, z), (w * .5, .625, z), (w, .56, z))] for z, w in ((4.14, .66), (3.66, .88), (3.16, .84), (2.92, .74))]
    add(UT, "plate", sheet(back, .06), 28)
    add(UT, "gold", tube([(p[0], p[1] + .012, p[2]) for p in back[-1]], .04, 3), 50)
    add(UT, "gold", tube([(p[0], p[1] + .012, p[2]) for p in back[0]], .036, 3), 50)
    moon = [(.30 * math.sin(a), .70, 3.60 + .30 * math.cos(a)) for a in np.linspace(math.radians(35), math.radians(325), 7)]
    add(UT, "gold", tube(moon, [0, .05, .07, .08, .07, .05, 0], 3), 40)
    # gorget: low enough to turn the head in
    add(UT, "plate", round_neck([(4.16, .64), (4.40, .665), (4.44, .70), (4.24, .84), (4.14, .82)], 10), 30)
    add(UT, "gold", round_neck([(4.40, .655), (4.47, .69), (4.40, .725)], 10), 50)
    # waist lames
    for i, z in enumerate((2.76, 2.62)):
        add(UT, "plate", shell(UT, [(z - .02, .085 + i * .02), (z + .14, .075 + i * .02), (z + .17, .04)]), 30)
        add(UT, "gold", band(UT, z - .045, z + .01, .08 + i * .02, .105 + i * .02), 40)
    # hips: belt, and the short end of a navy surcoat
    add(LT, "leather", band(LT, 2.28, 2.50, .05, .08), 40)
    add(LT, "gold", turned(lathe([(.20, -.03), (.20, .02), (.13, .05), (0, .06)], 8), at(0, -.60, 2.39, rot(90, 0, 0))), 30)
    add(LT, "gem", turned(lathe([(.07, 0), (.06, .04), (0, .08)], 6), at(0, -.65, 2.39, rot(90, 0, 0))), 15)
    # thighs: surcoat below, two white tassets over it
    point = lambda u: -.16 * (1 - abs(2 * u - 1))
    add(UL, "navy", wrap(UL, -100, 98, [(2.32, .07), (1.90, .10), (1.42, .15)], .035, 9, hem=point), 45)
    for z0, z1, g in ((2.30, 1.96, .15), (2.04, 1.68, .13)):
        dip = lambda u: -.08 * (1 - abs(2 * u - 1))
        add(UL, "plate", wrap(UL, -96, 62, [(z0, g - .015), (z1, g + .045)], .05, 7, hem=dip), 30)
        add(UL, "gold", edging(UL, -96, 62, z1, g + .035, .032, 7, hem=dip), 60)
    # shoulders: three lames, cloister horn grows out from under the top one
    add(UA, "mail", shell(UA, [(3.18, .04), (3.90, .04)]), 45)
    for i, (z0, z1, g) in enumerate(((3.98, 4.40, .15), (3.72, 4.02, .115), (3.50, 3.76, .085))):
        rows = [(z0, g), (z0 + .16, g), (z1 - .10, g - .04), (z1, -.13)] if i == 0 else [(z0, g), (z1, g - .02)]
        add(UA, "plate", shell(UA, rows), 34)
        add(UA, "gold", band(UA, z0 - .025, z0 + .04, g - .01, g + .022), 40)
    for y0, y1 in ((-.36, -.50), (.36, .50)):
        p = curve([(1.94, y0, 3.98), (2.16, y1, 4.00), (2.27, y1 * 1.02, 4.18), (2.26, y1 * .92, 4.42)], 4)
        add(UA, "horn", tube(p, [.12, .105, .07, 0], 4), 50)
    add(UA, "gold", star((2.13, 0, 4.12), .15, 4, .05, .36, 0, (90, 0, 90)), 12)
    # vambraces
    add(LA, "plate", shell(LA, [(2.50, .11), (2.64, .07), (3.18, .12), (3.26, .05)]), 34)
    add(LA, "gold", band(LA, 2.47, 2.56, .09, .135), 40)
    add(LA, "gold", star((2.07, 0, 2.84), .15, 4, .05, .36, 0, (90, 0, 90)), 12)
    # greaves with a winged knee
    add(LL, "plate", shell(LL, [(.26, .07), (.60, .06), (.94, .085), (1.04, .05)]), 34)
    knee = at(.498, -.545, 1.10, rot(90, 0, 0) @ Matrix.Diagonal((.82, 1.12, 1, 1)))
    add(LL, "gold", turned(lathe([(.33, -.05), (.33, .02), (.27, .045)], 4), knee), 20)
    add(LL, "plate", turned(lathe([(.265, .02), (.20, .085), (0, .12)], 4), knee), 20)
    add(LL, "gold", band(LL, .23, .32, .06, .10), 40)
    add(LL, "gold", tube([(.498, -.57, .34), (.498, -.60, .66), (.498, -.60, .94)], [.05, .035, .02], 4), 30)
    add(FOOT, "plate", shell(FOOT, [(.04, .05, .08, 0, -.02), (.20, .045, .06, 0, -.02), (.34, -.03, -.05)]), 34)
    add(FOOT, "gold", shell(FOOT, [(0, .07, .10, 0, -.02), (.055, .07, .10, 0, -.02)]), 40)


# ---------------------------------------------------------------- Celestial Coat: briar silk round a splinter of the Golem

def celestial_coat(add):
    add(UT, "silk", shell(UT, [(2.55, .10), (2.80, .06), (3.50, .07), (4.18, .07), (4.32, -.05)]), 45)
    # it closes on the right side of the chest, a gold edge from the neck to the hip
    fold = [(.12, -.60, 4.28), (-.20, -.615, 4.02), (-.52, -.625, 3.70), (-.60, -.625, 3.20), (-.54, -.625, 2.60)]
    over = [[(x, y - .015, z) for x, y, z in (p, ((p[0] + .95) / 2, p[1] - .01, p[2]), (.95, -.575, p[2]))] for p in fold]
    add(UT, "silk", sheet(over, .04), 30)
    add(UT, "gold", tube(curve([(x, y - .03, z) for x, y, z in fold], 8), .035, 4), 50)
    for z, x in ((3.62, -.55), (3.30, -.60), (2.98, -.585)):
        add(UT, "gold", turned(box((.20, .05, .055), .012), at(x - .08, -.655, z)), 30)
    # the splinter burns over the heart, roots hold it and run out as veins of gold
    m = at(.46, -.70, 3.66, rot(0, -14, 0))
    add(UT, "heart", turned(lathe([(0, -.30), (.13, -.08), (.12, .10), (0, .30)], 6, squash=.75), m), 15)
    for i, k in enumerate(([(.30, -.66, 3.40), (.26, -.74, 3.62), (.36, -.78, 3.82), (.56, -.70, 3.94)], [(.62, -.66, 3.36), (.70, -.74, 3.56), (.62, -.78, 3.74), (.42, -.74, 3.90)],
                           [(.24, -.67, 3.76), (.40, -.80, 3.56), (.60, -.76, 3.42), (.74, -.66, 3.30)])):
        add(UT, "root", tube(curve(k, 6), [.03, .055, .06, .055, .045, .02], 5), 55)
    for k in ([(.40, -.655, 3.42), (.30, -.655, 3.16), (.10, -.65, 2.98), (.02, -.65, 2.72)], [(.66, -.645, 3.40), (.76, -.64, 3.10), (.70, -.64, 2.80)], [(.62, -.64, 3.92), (.80, -.60, 4.04), (.86, -.52, 4.20)]):
        add(UT, "vein", tube(curve(k, 5), [.032, .03, .026, .02, 0], 4), 50)
    # a high collar open in front, thorns along its rim
    ring = lambda r, z, a: (r * math.cos(a), .02 + r * .95 * math.sin(a), z)
    marks = [math.radians(-52 + 284 * i / 10) for i in range(11)]
    add(UT, "silk", sheet([[ring(r, z + .03 * math.sin(a), a) for a in reversed(marks)] for z, r in ((4.52, .86), (4.36, .76), (4.18, .72))], .055), 40)
    add(UT, "gold", tube([ring(.865, 4.525 + .03 * math.sin(a), a) for a in marks], .03, 4), 60)
    for a in marks[1::2]:
        p, q = np.array(ring(.86, 4.50, a)), np.array((math.cos(a), math.sin(a), .55))
        add(UT, "thorn", tube([tuple(p), tuple(p + q * .15), tuple(p + q * .26 + (0, 0, .05))], [.06, .035, 0], 4), 30)
    # crescent on the back
    moon = [(.34 * math.sin(a) + .02, .615, 3.56 + .34 * math.cos(a)) for a in np.linspace(math.radians(50), math.radians(345), 10)]
    add(UT, "gold", tube(moon, [0, .035, .055, .07, .08, .08, .07, .055, .035, 0], 4), 40)
    add(UT, "gold", star((.16, .60, 3.64), .15, 4, .05, .32, 0, (-90, 0, 0)), 12)
    # shoulder cape, two short wings that end before the arm begins
    add(UT, "night", wrap(UT, 28, 152, [(4.34, -.10), (4.22, .10), (3.98, .13)], .05, 8, hem=lambda u: -.16 * (1 - abs(2 * u - 1))), 45)
    # sash
    add(LT, "sash", band(LT, 2.22, 2.58, .08, .115), 50)
    add(LT, "gold", band(LT, 2.37, 2.43, .11, .13), 40)
    add(LT, "gold", star((.42, -.66, 2.40), .19, 4, .06, .34), 12)
    # long wings on the thighs, longer in front. The sash hangs on the left one only
    hem = lambda u: -.20 * (1 - ramp(np.array(u), 0, .7)) + .10 * ramp(np.array(u), .55, 1)
    for leg, a, b, low in ((UL, -108, 100, hem), ("RightUpperLeg", 80, 288, lambda u: hem(1 - u))):
        add(leg, "silk", wrap(leg, a, b, [(2.36, .12), (1.86, .15), (1.38, .23)], .045, 10, hem=low), 45)
        add(leg, "gold", edging(leg, a, b, 1.385, .215, .035, 10, hem=low), 60)
    add(UL, "sash", lock([(.32, -.64, 2.30), (.30, -.74, 1.90), (.36, -.76, 1.40)], .17, 3, .22, up=(0, 1, 0), tip=False), 40)
    add(UL, "sash", lock([(.52, -.64, 2.30), (.60, -.74, 1.98), (.58, -.74, 1.66)], .15, 2, .22, up=(0, 1, 0), tip=False), 40)
    # sleeves: tight above with a wound thorn vine, a bell below that opens away from the body
    add(UA, "silk", shell(UA, [(3.16, .08), (3.24, .06), (3.80, .085), (4.14, .11), (4.30, .03), (4.35, -.12)]), 50)
    add(UA, "gold", band(UA, 3.52, 3.59, .06, .095), 40)
    vine = []
    for i, t in enumerate((237, 303, 327, 393, 417, 483, 507, 573, 597, 663)):
        x, y = edge_of(.50 + .13, .501 + .13, t, 7)
        vine.append((1.472 + x, y, 3.66 + .042 * i))
    add(UA, "root", tube(vine, [.03] + [.05] * 8 + [.02], 4), 50)
    for i in (1, 2, 3, 5, 7, 9):
        p = (np.array(vine[i]) + vine[i - 1]) / 2
        o = np.array((p[0] - 1.472, p[1], .22))
        add(UA, "thorn", tube([tuple(p), tuple(p + o / np.linalg.norm(o) * .20)], [.055, 0], 3), 30)
    bell = [(2.40, .13, .15, .10, .03), (2.62, .10, .115, .06, .02), (2.95, .08, .08, .02, .0), (3.24, .055, .055, 0, 0)]
    add(LA, "silk", shell(LA, bell), 45)
    add(LA, "gold", band(LA, 2.375, 2.445, .11, .15, .10, .03), 40)
    add(LA, "sash", shell(LA, [(2.86, .10, .10, .02, 0), (2.88, .125, .125, .02, 0), (2.98, .11, .11, .02, 0), (3.0, .09, .09, .02, 0)]), 40)
    # boots
    add(LL, "night", shell(LL, [(.24, .045), (.60, .06), (1.00, .085)]), 45)
    add(LL, "night", wrap(LL, -147, -33, [(1.02, .07), (.80, .075)], .05), 30)
    add(LL, "gold", band(LL, .98, 1.05, .07, .125), 40)
    add(LL, "gold", star((.498, -.60, .80), .14, 4, .05, .3), 12)
    add(LL, "gold", band(LL, .24, .31, .05, .08), 40)
    add(FOOT, "night", shell(FOOT, [(.05, .05, .06), (.22, .045, .05), (.34, -.02, -.02)]), 45)
    add(FOOT, "gold", shell(FOOT, [(0, .065, .08), (.055, .065, .08)]), 40)


ARMOURS = {"street_wanderer": street_wanderer, "shadow_rogue": shadow_rogue, "astral_knight": astral_knight, "celestial_coat": celestial_coat}
# what the bare body below is coloured with
UNDER = {"street_wanderer": ("EFE3C8", "4A4440"), "shadow_rogue": ("2B2E3A", "33323C"), "astral_knight": ("4A5468", "3A4256"), "celestial_coat": ("1F2440", "232844")}

# base, deep, pale. The city's stone, teal, wine, navy, gold and timber (art/city_palette.py), and the wolves' grey blue
CLOTH = {
    "street_wanderer.coat": ("2A7D85", "184850", "4DAFB5"), "street_wanderer.lapel": ("DCD2BF", "A89A80", "F6F0E0"), "street_wanderer.lining": ("B98A3E", "7A5426", "DDB468"),
    "street_wanderer.vest": ("6E5034", "42301F", "93704C"), "street_wanderer.scarf": ("8C2F3A", "541B2A", "C4585A"), "street_wanderer.leather": ("7A5A3C", "45301F", "A98257"),
    "street_wanderer.flap": ("5E4531", "382619", "866444"), "street_wanderer.sole": ("3A3634", "221E1C", "5C5650"), "street_wanderer.paper": ("ECE4D4", "BFB294", "FFFAEC"),
    "street_wanderer.gold": ("C2944A", "7C5530", "F2D48C"),
    "shadow_rogue.hide": ("4B4A58", "26242E", "6E6E80"), "shadow_rogue.dark": ("332E38", "1C1820", "504A58"), "shadow_rogue.strap": ("6E5034", "3C2818", "9A7650"),
    "shadow_rogue.thread": ("ECE4D4", "BFB294", "FFFFFF"), "shadow_rogue.steel": ("8D98A6", "4E5868", "D6DEE6"), "shadow_rogue.hood": ("6A2632", "38131F", "94404A"),
    "shadow_rogue.fur": ("5E7192", "303C56", "93A5BE"), "shadow_rogue.pale": ("AEBAC8", "71809A", "EEF0EA"), "shadow_rogue.pelt": ("55688A", "2B3549", "8FA0B8"),
    "shadow_rogue.bone": ("F0E4C8", "B79A6E", "FFF8E6"), "shadow_rogue.rune": ("4DC4C0", "247A82", "C4F6EC"), "shadow_rogue.wrapc": ("8A8478", "57524C", "B4AEA0"),
    "astral_knight.plate": ("ECE4D4", "A49C94", "FFFDF6"), "astral_knight.gold": ("CC9C48", "805828", "F8DE98"), "astral_knight.navy": ("2C4A86", "18294E", "4F70B0"),
    "astral_knight.mail": ("5A6478", "343C4E", "8791A4"), "astral_knight.leather": ("6E5034", "3C2818", "9A7650"), "astral_knight.horn": ("8E3A32", "401C26", "C8674E"),
    "astral_knight.gem": ("3FB8BC", "1F6E78", "C8FAF2"),
    "celestial_coat.silk": ("33386E", "181A3A", "5A62A4"), "celestial_coat.night": ("23264A", "12132A", "444A7C"), "celestial_coat.lining": ("7A3048", "431A2C", "A85068"),
    "celestial_coat.sash": ("8C2F4A", "4C182C", "BE5A70"), "celestial_coat.gold": ("CC9C48", "805828", "F8DE98"), "celestial_coat.root": ("6B513B", "38291F", "9A7A56"),
    "celestial_coat.vein": ("E8A040", "A8602A", "FFD888"), "celestial_coat.heart": ("FFA53C", "D0502C", "FFF0BE"), "celestial_coat.thorn": ("EADDBE", "A9764F", "FFF4DA"),
}


def paint(name, part, mat, P, N, ao, edge, tight):
    key = f"{name}.{mat}"
    base, deep, pale = (rgb(h) for h in CLOTH[key])
    x, y, z = P.T
    top = N[:, 2]
    cloud, weave = noise(P, 1.9, 3), noise(P * (1, 1, .25), 9, 5)
    c = mix(base, deep, ramp(cloud, .52, .80) * .32)
    (cx, cy, cz), (hx, hy, hz) = REST[part]
    # every limb is darker towards its lower end, so the pieces stand off each other
    low = ramp(-(z - cz) / hz, -.2, 1.05)
    c = mix(c, deep, low * .30)
    c = mix(c, pale, ramp(top, .35, 1.0) * .28)
    if mat in ("plate", "steel", "gold", "gem"):
        # painted metal: a bright band under the shoulder of the form, a dark one under it
        band = np.sin((z * 2.1 + np.abs(x) * .6 + noise(P, 1.2, 8) * 1.4) * 3.2)
        c = mix(c, pale, ramp(band, .35, 1) * .45)
        c = mix(c, deep, ramp(-band, .45, 1) * .28)
    if mat == "plate":
        c = mix(c, rgb("B8C4D4"), ramp(-top, .0, .8) * .5)
        c = mix(c, deep, ramp(noise(P * (1, 1, .5), 6, 2), .66, .80) * .35)
    if mat in ("coat", "silk", "navy", "hood", "scarf", "sash", "lining", "night"):
        folds = np.sin((np.arctan2(y - cy, (x - cx)) * (5 if mat != "scarf" else 9) + noise(P * (1, 1, .4), 1.1, 6) * 4))
        c = mix(c, deep, ramp(folds, .35, 1) * .34)
        c = mix(c, pale, ramp(-folds, .55, 1) * .24)
    if mat in ("hide", "leather", "flap", "strap", "dark", "vest"):
        c = mix(c, pale, ramp(noise(P, 4.5, 11), .60, .74) * .35)
        c = mix(c, deep, ramp(weave, .60, .75) * .3)
    if mat in ("fur", "pale", "pelt"):
        c = mix(c, deep, ramp(weave, .48, .66) * .55)
        c = mix(c, pale, ramp(-weave, -.44, -.32) * .45)
    if mat == "mail":
        rows = np.sin(z * 58 + np.sign(np.sin((x + y) * 40)) * 1.5)
        c = mix(c, deep, ramp(rows, .0, .6) * .65)
        c = mix(c, pale, ramp(-rows, .72, 1) * .35)
    if mat == "wrapc":
        c = mix(c, deep, ramp(np.sin((z + (x + y) * .18) * 52), .3, 1) * .45)
    if mat == "horn":
        c = mix(c, rgb("EADCBB"), ramp(z, 4.0, 4.24) * .95)
        c = mix(c, deep, ramp(np.sin(z * 42 + x * 20), .55, 1) * .35)

    if key == "astral_knight.navy":
        c = mix(c, rgb("CC9C48"), ramp(-z, -1.50, -1.475))
    # cloth that hangs open shows its lining
    if mat in ("coat", "silk", "navy", "pelt") and "UpperLeg" in part:
        within = (N[:, 0] * (x - cx) + N[:, 1] * (y - cy) < 0) & (np.abs(top) < .5)
        lining = {"coat": "B98A3E", "silk": "7A3048", "navy": "8C2F3A", "pelt": "332E38"}[mat]
        c = np.where(within[:, None], mix(rgb(lining), deep, .25), c)
    if key == "street_wanderer.coat":
        if part == "UpperTorso":
            for sx in (1, -1):
                c = mix(c, deep, ramp(-np.abs(x - sx * .52), -.018, -.006) * (y > .3) * .8)
    if key == "street_wanderer.scarf":
        c = mix(c, rgb("DE8A45"), (np.sin(z * 26 + x * 3) > .86) * .85)
    if key == "celestial_coat.silk" or key == "celestial_coat.night" or key == "astral_knight.navy":
        # stars sewn into it, and a thread of gold from one to the next
        r = np.random.default_rng({"UpperTorso": 5, "LeftUpperLeg": 8, "RightUpperLeg": 14, "LeftUpperArm": 3, "LeftLowerArm": 11}.get(part, 2))
        gold = rgb("F4D68C")
        dots = []
        for _ in range(60):
            # on the flat sides only, a star over a corner falls apart
            side, u = r.integers(4), r.uniform(-.72, .72)
            d = np.array([(u * hx, -hy - .1), (hx + .1, u * hy), (u * hx, hy + .1), (-hx - .1, u * hy)][side] + (r.uniform(-.9, .9) * hz,)) + (cx, cy, cz)
            if len(dots) < (11 if mat == "silk" else 5) and all(np.linalg.norm(d - e) > .42 for e in dots):
                dots.append(d)
        for i, d in enumerate(dots):
            q = P - np.array(d)
            q = q - (q * N).sum(1)[:, None] * N * (np.abs(q).max(1) < .16)[:, None]
            far = np.sqrt((q ** 2).sum(1))
            big = i % 3 != 0
            s = .022
            across = np.hypot(q[:, 0], q[:, 1])
            shine = np.minimum(across, np.abs(q[:, 2])) * 5 + np.maximum(across, np.abs(q[:, 2]))
            c = mix(c, gold, np.maximum(ramp(-far, -s, -s * .5), ramp(-shine, -.15, -.10) * big))
    if key == "celestial_coat.silk" and "UpperLeg" in part:
        c = mix(c, rgb("6A5AA8"), ramp(-z, -1.75, -1.25) * .5)
    if key == "celestial_coat.silk" and part == "UpperTorso":
        # the splinter warms the cloth round it
        d = np.sqrt((x - .46) ** 2 + (z - 3.66) ** 2)
        c = mix(c, rgb("C8683A"), ramp(-d, -.62, -.18) * (y < -.3) * .75)
    if mat == "heart":
        c = mix(base, pale, ramp(-np.hypot(x - .46, z - 3.66), -.26, -.02))
        c = mix(c, deep, edge * .0 + ramp(noise(P, 6, 4), .62, .75) * .4)
    if mat in ("gem", "rune"):
        c = mix(c, pale, ramp(top - N[:, 1] * .3, .3, .9) * .8)
    if mat == "heart":
        shade = np.ones(len(P))
    else:
        shade = (.50 + .50 * np.clip(ao * 1.15, 0, 1)) * (.80 + .20 * np.clip(tight * 1.2, 0, 1))
        c = mix(c, pale, edge * (.75 if mat in ("plate", "gold", "steel") else .45))
    return c * shade[:, None]
