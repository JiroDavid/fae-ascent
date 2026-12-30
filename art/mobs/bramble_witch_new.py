"""The Bramble Witch built again: the old hedge warden who let the bramble in. Tall and thin, a hooded mantle of living
briar that stands up behind her head, a pale carved mask with no mouth, root fingers on her left, a pruning sickle on a
long staff in her right. The only warm colour is the buds.

    python3 art/mobs/pbr.py bramble_witch_new            model, maps, FBX, rig
    python3 art/mobs/mob_sheet.py bramble_witch_new      review sheet

Blender space: x her left, -y the front, z up, the floor at 0."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

from mob_kit import V, ball, braid, rod, spike, worn  # noqa: E402
from pbr import Creature, rgb  # noqa: E402
from shapes import Soft, curve, sheet, tube  # noqa: E402

CLOTH, DEEP, VINE, THORN = rgb(34, 42, 32), rgb(20, 22, 18), rgb(70, 50, 36), rgb(150, 126, 92)
MASK, ROOT, STEEL, EDGE = rgb(218, 204, 174), rgb(134, 106, 74), rgb(92, 94, 96), rgb(226, 228, 218)
LEAF, EMBER, DARK = rgb(52, 62, 36), rgb(182, 84, 34), rgb(8, 6, 6)

ROOT_AT, HIPS, WAIST, NECK = V(0, 0, 4.2), V(0, 0, 4.1), V(0, 0, 4.55), V(0, -.08, 6.45)
SH, EL, WR = V(.82, .02, 6.15), V(1.42, .05, 4.95), V(1.62, -.4, 3.95)
HAND = V(1.66, -.5, 3.68)
R_EL, R_WR, R_HAND = V(-1.34, .0, 5.0), V(-1.55, -.55, 4.3), V(-1.6, -.72, 4.14)
CROWN = V(0, .45, 6.2)
HEM = V(0, .1, 1.9)
STAFF_TOP = V(-1.66, -.82, 7.6)
# the sickle reaches forward and in from the head of the staff
TIP = V(-.94, -1.68, 8.03)


def vine(c, part, pts, r0, r1, seed, thorns=4, long=.24, steps=10, sides=4, mat="vine"):
    """A briar cane with its thorns."""
    rnd = random.Random(seed)
    path = [V(*p) for p in curve(pts, steps)]
    c.mesh(part, mat, tube(path, [r0 + (r1 - r0) * i / (steps - 1) for i in range(steps)], sides), 50)
    for k in range(thorns):
        i = 1 + int((steps - 3) * (k + rnd.random() * .7) / max(thorns, 1))
        along = (path[min(i + 1, steps - 1)] - path[i]).normalized()
        out = along.orthogonal().normalized()
        out.rotate(__import__("mathutils").Matrix.Rotation(rnd.uniform(0, math.tau), 3, along))
        base = path[i]
        r = r0 + (r1 - r0) * i / (steps - 1)
        tip = base + out * (r + long) - along * long * .35
        c.mesh(part, "thorn", tube([base, base.lerp(tip, .55) + out * .02, tip], [r * .8, r * .42, 0], 3), 30)


def leaf(c, part, at, way, size, mat="leaf"):
    a, d = V(*at), V(*way).normalized()
    side = d.orthogonal().normalized()
    grid = [[a, a, a],
            [a + d * size * .5 + side * size * .28, a + d * size * .5 + d.cross(side) * size * .1, a + d * size * .5 - side * size * .28],
            [a + d * size, a + d * size, a + d * size]]
    c.mesh(part, mat, sheet(grid, .03), 40)


def drape(c, part, mat, angles, rows, place, seed, torn=.25, thick=.07):
    """Heavy cloth: place(a, u) -> point, u 0 at the top. The hem is torn to different lengths."""
    rnd = random.Random(seed)
    cut = [1 - torn * rnd.random() ** 1.5 - (.14 if i % 3 == 1 else 0) * (torn > 0) for i in range(len(angles))]
    grid = [[tuple(place(a, k / (rows - 1) * cut[i])) for i, a in enumerate(angles)] for k in range(rows)]
    c.mesh(part, mat, sheet(grid, thick), 55)


def spread(a0, a1, n):
    return [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]


def around(a, rx, ry, z, cy=0.0):
    """a: 0 in front, pi/2 at her left, pi behind."""
    return V(rx * math.sin(a), cy - ry * math.cos(a), z)


def torso(c):
    f = Soft(mirror=True)
    f.ball((0, 0, 5.75), (.5, .34, .62), .1)
    f.ball((.3, 0, 6.05), (.36, .3, .3), .25)
    f.limb((0, 0, 4.55), (0, 0, 5.5), .26, .34, .25, .9)
    f.limb((0, 0, 6.1), (0, -.08, 6.6), .17, .13, .15)
    c.soft("UpperTorso", "cloth", f, 700, .05)
    g = Soft(mirror=True)
    g.ball((0, .02, 4.25), (.42, .34, .46), .1)
    c.soft("LowerTorso", "cloth", g, 200, .06)
    # the bodice is laced with her own canes
    for k, (a, b) in enumerate((((-.4, -.3, 4.7), (.42, -.28, 5.9)), ((.4, -.3, 4.65), (-.45, -.22, 5.95)), ((-.34, -.3, 5.3), (.3, -.36, 5.35)))):
        vine(c, "UpperTorso", [a, ((a[0] + b[0]) / 2, -.42, (a[2] + b[2]) / 2), b], .055, .045, 3 + k, 3, .15, 8)
    for k in range(3):
        ring = [around(t, .36 - .02 * k, .31, 4.45 - .16 * k + .07 * math.sin(t * 3 + k)) for t in spread(0, math.tau, 11)]
        vine(c, "LowerTorso", ring, .07, .07, 20 + k, 3, .2, 12)


def keys(c):
    """What is left of the office: the warden's iron keys."""
    hub = V(-.3, -.45, 4.28)
    c.mesh("LowerTorso", "steel", tube([hub + V(.16 * math.cos(t), 0, .16 * math.sin(t)) for t in spread(0, math.tau, 9)], [.03] * 9, 4), 30)
    for k, (dx, length) in enumerate(((-.12, .55), (.02, .7), (.14, .48))):
        a, b = hub + V(dx * .7, -.02, -.14), hub + V(dx * 1.5, -.08 - .02 * k, -.14 - length)
        c.mesh("LowerTorso", "steel", tube([a, b], [.028, .032], 4), 30)
        c.mesh("LowerTorso", "steel", tube([b, b + V(.11, 0, 0)], [.035, .03], 4), 30)


def head(c):
    f = Soft(mirror=True)
    f.ball((0, .02, 6.95), (.34, .36, .46), .1)
    c.soft("Head", "dark", f, 260, .05)
    # the mask: a long smooth face carved from pale wood, a ridge for a nose, two slits, nothing where a mouth would be
    zs = (7.55, 7.44, 7.25, 7.08, 6.95, 6.78, 6.58, 6.38, 6.22)
    wide = (.1, .3, .4, .41, .38, .33, .25, .15, .04)
    bulge = (.0, .03, .04, .0, .02, .03, .02, .0, -.04)
    grid = []
    for z, w, b in zip(zs, wide, bulge):
        row = []
        for i in range(9):
            u = i / 4 - 1
            y = -.5 - b + .34 * abs(u) ** 2.2 - (.05 if i == 4 and 6.75 < z < 7.3 else 0)
            row.append((u * w, y, z - .05 * abs(u) ** 2))
        grid.append(row)
    c.mesh("Head", "mask", sheet(grid, .07), 50)
    for s in (-1, 1):
        inner, outer = V(s * .07, -.575, 7.05), V(s * .3, -.44, 7.12)
        c.mesh("Head", "dark", tube([inner, inner.lerp(outer, .5) + V(0, -.03, -.012), outer], [.008, .05, .006], 5, .5), 50)
        c.mesh("Head", "carve", tube([V(s * .05, -.58, 7.17), V(s * .2, -.555, 7.22), V(s * .36, -.43, 7.2)], [.022, .03, .012], 4), 50)
        # two tear lines cut into the cheek
        c.mesh("Head", "carve", tube([V(s * .17, -.54, 6.98), V(s * .18, -.55, 6.74), V(s * .13, -.53, 6.52)], [.015, .013, .004], 4), 50)
    c.mesh("Head", "carve", tube([V(0, -.57, 7.52), V(0, -.6, 7.32), V(0, -.59, 7.22)], [.008, .018, .008], 4), 50)
    # the hood: heavy, deep, its edge standing out before the mask
    def hood(a, u):
        z = 7.95 - 1.75 * u
        rx = (.12 + .5 * math.sin(min(u * 2.6, 1) * math.pi / 2)) * (1 + .25 * max(0, u - .6))
        lip = -.16 * max(0, math.cos(a)) * math.sin(math.pi * min(u * 1.6, 1))
        p = around(a, rx, rx * 1.05 + lip, z, .08)
        return p + V(0, .25 * max(0, .35 - u), 0)
    drape(c, "Head", "cloth", spread(.78, math.tau - .78, 15), 7, hood, 4, .12)
    rim = [hood(.74, u) for u in (.04, .2, .4, .6, .85)]
    vine(c, "Head", rim, .05, .04, 41, 5, .17, 10)
    rim = [hood(math.tau - .74, u) for u in (.04, .2, .4, .6, .85)]
    vine(c, "Head", rim, .05, .04, 42, 5, .17, 10)


def mantle(c):
    def cape(a, u):
        back = (1 - math.cos(a)) / 2
        z = 6.42 - (.85 + 2.6 * back ** 1.3) * u
        r = .34 + .86 * math.sin(min(u * 2.2, 1) * math.pi / 2) + .34 * u * back - .24 * max(0, u - .45) * (1 - back)
        fold = .09 * math.sin(a * 9) * u
        return around(a, r + fold, (r + fold) * (.62 + .28 * back), z, .06)
    drape(c, "Mantle", "cloth", spread(.55, math.tau - .55, 27), 7, cape, 9, .3)
    drape(c, "Mantle", "deep", spread(1.5, math.tau - 1.5, 17), 7, lambda a, u: cape(a, u * 1.22) + V(0, .1, -.12), 12, .35)
    rnd = random.Random(5)
    # canes knotted over the shoulders and running down the back
    for k in range(9):
        a = .9 + (math.tau - 1.8) * k / 8
        top = cape(a - .25, .12) * 1
        mid = cape(a + rnd.uniform(-.25, .25), .5)
        end = cape(a + rnd.uniform(-.4, .4), .86 + rnd.uniform(0, .2))
        out = lambda p, d: p + V(p.x, p.y - .06, 0).normalized() * d
        vine(c, "Mantle", [out(top, .08), out(mid, .12), out(end, .2)], .085, .025, 60 + k, 5, .24, 10)
        for j in range(3):
            at = out(mid.lerp(end, rnd.random()), .12)
            leaf(c, "Mantle", at, (at.x * .5 + rnd.uniform(-.3, .3), at.y * .5, rnd.uniform(-.9, -.2)), rnd.uniform(.24, .4))
    for row, u in enumerate((.3, .62, .9)):
        for k in range(17):
            a = .7 + (math.tau - 1.4) * (k + .5 * (row % 2)) / 16.5
            at = cape(a, u + rnd.uniform(-.06, .06)) * 1.0
            out = V(at.x, at.y - .06, 0).normalized()
            leaf(c, "Mantle", at + out * .07, out * .35 + V(rnd.uniform(-.25, .25), 0, -1), rnd.uniform(.26, .46), "leaf" if rnd.random() < .6 else "cloth")
    for s in (-1, 1):
        for k in range(3):
            base = V(s * (.62 + .18 * k), .05 + .12 * k, 6.28 - .08 * k)
            vine(c, "Mantle", [base - V(s * .4, -.1, .15), base + V(s * .12, 0, .1), base + V(s * .42, .06, -.14 - .08 * k)], .1, .04, 80 + k + (s > 0) * 5, 5, .3, 9)


def crown(c):
    """Canes that stand up behind her head. Each side is its own part, so it can open."""
    for s, part in ((1, "CrownLeft"), (-1, "CrownRight")):
        canes = (((.12, .45, 6.2), (.42, .62, 7.55), (.36, .5, 8.5), (.14, .3, 8.85)),
                 ((.25, .48, 6.15), (.95, .62, 7.2), (1.15, .5, 8.1), (.95, .3, 8.55)),
                 ((.35, .46, 6.05), (1.25, .55, 6.65), (1.75, .42, 7.3), (1.7, .2, 7.85)),
                 ((.4, .42, 5.95), (1.2, .5, 6.1), (1.75, .42, 6.35), (2.0, .2, 6.85)))
        for k, pts in enumerate(canes):
            path = [(s * x, y, z) for x, y, z in pts]
            vine(c, part, path, .12 - .012 * k, .018, 100 + k + 10 * (s > 0), 9, .34 - .03 * k, 13, 4)
            mid = V(*path[1]).lerp(V(*path[2]), .5)
            vine(c, part, [tuple(mid), tuple(mid + V(s * .25, .08, .1)), tuple(mid + V(s * .42, .05, .38))], .045, .01, 130 + k, 3, .16, 7)
        vine(c, part, [(s * .15, .5, 6.6), (s * .8, .66, 7.45), (s * 1.6, .5, 7.55)], .05, .03, 140 + (s > 0), 6, .2, 10)


def buds(c, part, places, mat):
    """Closed buds, lit from within: the one warm thing on her."""
    for i, (p, r) in enumerate(places):
        at = V(*p)
        c.mesh(part, mat, tube([at - V(0, 0, r), at - V(0, 0, r * .3), at + V(0, -r * .15, r * .5), at + V(0, -r * .2, r * 1.5)],
                                   [0, r, r * .75, 0], 5), 40)
        for k in range(3):
            a = math.tau * k / 3 + i
            off = V(math.cos(a) * r, math.sin(a) * r, 0)
            c.mesh(part, "vine", tube([at - V(0, 0, r * 1.1), at + off * 1.05, at + off * .55 + V(0, 0, r * .9)], [r * .3, r * .28, 0], 3), 30)


def arm(c, side, sh, el, wr):
    s = 1 if side == "Left" else -1
    up = side + "UpperArm"
    low = side + "LowerArm"
    rod(c, up, "cloth", [sh, sh.lerp(el, .5) + V(s * .03, .02, 0), el], .2, .13, 7, 6)
    rod(c, low, "cloth", [el, el.lerp(wr, .5), wr], .13, .09, 6, 5)
    ball(c, low, "cloth", tuple(el), .14)
    # the sleeve falls wide and torn from the elbow
    down = (wr - el).normalized()
    across = down.orthogonal().normalized()
    other = down.cross(across)

    def sleeve(a, u):
        r = .15 + .3 * u
        p = el.lerp(wr, u * 1.05) + (across * math.cos(a) + other * math.sin(a)) * r
        return p + V(0, .05 * u, -.55 * u * u * max(0, math.cos(a - 1.3)) ** 2)
    drape(c, low, "cloth", spread(0, math.tau, 13), 5, sleeve, 30 + (s > 0), .34, .04)
    vine(c, up, [tuple(sh + V(s * .1, .12, .05)), tuple(sh.lerp(el, .5) + V(-s * .12, -.14, 0)), tuple(el + V(s * .14, .02, 0))], .05, .04, 150 + (s > 0), 4, .15, 9)
    vine(c, low, [tuple(el + V(s * .13, .05, .05)), tuple(el.lerp(wr, .5) + V(-s * .1, -.12, 0)), tuple(wr + V(s * .09, .05, 0))], .04, .03, 152 + (s > 0), 3, .12, 8)


def hands(c):
    # left: four fingers of braided root as long as her forearm, and a thumb
    ball(c, "LeftHand", "root", tuple(HAND), .17)
    braid(c, "LeftHand", "root", [WR, WR.lerp(HAND, .5) + V(.04, 0, 0), HAND], .11, .14, 8, 3, 1.2, 9, 4)
    for k, (dx, dy, length, curl) in enumerate(((-.2, -.08, 1.5, .25), (-.02, -.12, 1.85, .42), (.16, -.06, 1.75, .36), (.3, .06, 1.35, .2))):
        base = HAND + V(dx * .5, dy * .5, -.04)
        mid = base + V(dx * .7, -curl * .4, -length * .55)
        end = base + V(dx * 1.15, -curl, -length)
        braid(c, "LeftHand", "root", [base, mid, end], .1, .026, 170 + k, 3, 1.7, 11, 3)
        spike(c, "LeftHand", "thorn", [end, end + V(dx * .1, -.14, -.22)], .035, 3, 3)
        spike(c, "LeftHand", "thorn", [mid, mid + V(dx * .5, .1, -.06)], .04, 3, 3)
    braid(c, "LeftHand", "root", [HAND, HAND + V(-.22, -.3, -.3), HAND + V(-.2, -.55, -.75)], .09, .03, 180, 2, 1.4, 9, 3)
    # right: a thin hand closed round the staff
    ball(c, "RightHand", "root", tuple(R_HAND), .16)
    braid(c, "RightHand", "root", [R_WR, R_WR.lerp(R_HAND, .5), R_HAND], .11, .13, 9, 3, 1.2, 8, 4)
    for k in range(4):
        z = R_HAND.z - .19 + .13 * k
        ring = [V(R_HAND.x + .15 * math.cos(a), R_HAND.y + .15 * math.sin(a), z + .02 * a / 6) for a in spread(-.4, 4.4, 8)]
        c.mesh("RightHand", "root", tube(ring, [.052] * 6 + [.035, .012], 4), 40)


def staff(c):
    foot = V(-1.55, -.62, .12)
    pts = [foot, foot.lerp(R_HAND, .55) + V(.05, .02, 0), R_HAND, R_HAND.lerp(STAFF_TOP, .5) + V(-.06, 0, 0), STAFF_TOP]
    c.mesh("Staff", "wood", tube([V(*p) for p in curve(pts, 16)], [.085] * 3 + [.095] * 10 + [.11, .12, .09], 6), 45)
    for k, (a, b) in enumerate(((.3, .42), (.62, .74), (.93, 1.0))):
        p, q = R_HAND.lerp(STAFF_TOP, a), R_HAND.lerp(STAFF_TOP, b)
        vine(c, "Staff", [tuple(p + V(.1, 0, 0)), tuple(p.lerp(q, .5) + V(-.09, .1, 0)), tuple(q + V(.06, -.1, 0))], .035, .03, 190 + k, 2, .12, 8)
    for z in (-.12, .12):
        c.mesh("Staff", "steel", tube([STAFF_TOP + V(0, 0, z - .06), STAFF_TOP + V(0, 0, z + .06)], [.16, .165], 8), 30)
    # the pruning hook: a short broad blade that runs up from the staff and hooks forward, a billhook and not a scythe
    top = STAFF_TOP
    back = [top + V(0, .22, .1), top + V(0, .2, .72), top + V(0, -.12, 1.2), top + V(.04, -.72, 1.28), top + V(.08, -1.12, .92), top + V(.1, -1.12, .4)]
    edge = [top + V(0, -.2, .08), top + V(0, -.36, .52), top + V(0, -.46, .78), top + V(.04, -.7, .82), top + V(.08, -.92, .68), top + V(.1, -1.12, .4)]
    def inward(p):
        x, y = p.x - top.x, p.y - top.y
        co, si = math.cos(math.radians(38)), math.sin(math.radians(38))
        return V(top.x + x * co - y * si, top.y + x * si + y * co, top.z + (p.z - top.z) * 1.08)
    a, b = [inward(V(*p)) for p in curve(back, 16)], [inward(V(*p)) for p in curve(edge, 16)]
    body = [[p, p.lerp(q, .3), p.lerp(q, .58)] for p, q in zip(a, b)]
    ground = [[p.lerp(q, .58), p.lerp(q, .8), q] for p, q in zip(a, b)]
    c.mesh("Staff", "steel", sheet(body, .11), 30)
    c.mesh("Staff", "edge", sheet(ground, .05), 30)
    c.mesh("Staff", "steel", tube(a, [.075] * 11 + [.06, .045, .03, .015, 0], 5), 35)
    c.mesh("Staff", "steel", tube([top + V(0, 0, -.1), top + V(0, 0, .5)], [.13, .09], 6), 30)
    spike(c, "Staff", "steel", [top + V(0, .2, .45), top + V(0, .62, .5), top + V(0, .78, .3)], .09, 4, 5)


def skirt(c):
    def robe(a, u):
        back = (1 - math.cos(a)) / 2
        z = 4.3 - (2.55 + .0 * back) * u
        r = .36 + .56 * u ** 1.5
        fold = (.08 * math.sin(a * 11) + .05 * math.sin(a * 5 + 1)) * (.3 + u)
        return around(a, r + fold, r * (.86 + .1 * back) + fold, z)
    drape(c, "Skirt", "cloth", spread(0, math.tau, 33), 6, robe, 2, .08)
    drape(c, "Skirt", "deep", spread(.45, math.tau - .45, 25), 5, lambda a, u: robe(a, u * .72) * 1 + around(a, .08, .08, -.03), 6, .5)

    def train(a, u):
        back = max(0, -math.cos(a)) ** 1.4
        z = 2.15 - 2.12 * u
        r = .9 + .62 * u ** 1.5
        fold = .13 * math.sin(a * 9 + .5) * u
        y_more = 1.9 * back * u ** 2.2
        p = around(a, r + fold, r + fold, z)
        return V(p.x * (1 + .1 * back * u), p.y + y_more, max(p.z, .04))
    drape(c, "Hem", "deep", spread(0, math.tau, 33), 7, train, 17, .1)
    rnd = random.Random(8)
    for k in range(13):
        a = math.tau * k / 13 + .12
        back = max(0, -math.cos(a))
        top = robe(a, .12 + .2 * rnd.random())
        mid = robe(a + rnd.uniform(-.4, .4), .9)
        vine(c, "Skirt", [top * 1.0 + around(a, .05, .05, 0), mid + around(a, .12, .12, 0)], .07, .05, 200 + k, 4, .2, 9)
        start = mid + around(a, .1, .1, 0)
        low = train(a + rnd.uniform(-.3, .3), .62) + around(a, .12, .12, 0)
        far = around(a + rnd.uniform(-.35, .35), 1.85 + 1.5 * back ** 2 + rnd.random() * .5, 1.85 + 1.9 * back ** 2 + rnd.random() * .5, .08)
        vine(c, "Hem", [start, low, far, far + V(rnd.uniform(-.4, .4), rnd.uniform(-.2, .5), .05 + .25 * rnd.random())], .1, .018, 230 + k, 6, .26, 12)
        for j in range(2):
            at = low.lerp(far, rnd.random())
            leaf(c, "Hem", at, (at.x + rnd.uniform(-.5, .5), at.y, rnd.uniform(-.1, .5)), rnd.uniform(.22, .36))


def runner(c):
    """The thicket that tears out of the ground when she calls: a knot of canes higher than a player. One part, which
    the clips keep under the floor until then."""
    canes = (((-.9, -.1, .0), (-.55, .0, 2.2), (.1, .1, 3.8), (.85, .0, 4.3)), ((.8, .15, .0), (.6, .0, 1.9), (.05, -.2, 3.2), (-.7, -.1, 3.5)),
             ((0, -.25, .0), (.15, -.35, 2.4), (-.2, -.2, 4.3), (.05, -.05, 5.2)), ((-.35, .3, .0), (-.9, .25, 1.5), (-1.45, .1, 2.4)),
             ((.35, .3, .0), (1.0, .3, 1.3), (1.55, .1, 2.0)))
    for k, pts in enumerate(canes):
        vine(c, "Runner", pts, .3 - .025 * k, .03, 300 + k, 8, .55 - .04 * k, 10, 4)


def creature():
    c = Creature("BrambleWitchNew", "bramble_witch_new", tuple(ROOT_AT), (0, -.5, 6.6))
    c.flinch = ["Waist", "Neck"]
    for module in ("pbr", "__main__"):
        surfaces = getattr(sys.modules[module], "SURFACES", {})
        surfaces["maskwood"] = dict(rough=.48, metal=0, locks=(7, 1.1, .03, .008, .05, .0, 1), speck=.015)
        surfaces["drab"] = dict(rough=.92, metal=0, locks=(30, .34, .028, .012, .05, .0, 1), speck=.03)
    for name, surface, colour in (("cloth", "drab", CLOTH), ("deep", "drab", DEEP), ("vine", "wood", VINE), ("thorn", "horn", THORN),
                                  ("mask", "maskwood", MASK), ("carve", "maskwood", rgb(150, 128, 96)), ("root", "wood", ROOT),
                                  ("wood", "wood", rgb(78, 60, 44)), ("steel", "iron", STEEL), ("edge", "iron", EDGE),
                                  ("leaf", "drab", LEAF), ("ember", "eye", EMBER), ("bud", "drab", rgb(130, 66, 34)), ("dark", "drab", DARK)):
        c.material(name, surface, colour)
    torso(c)
    keys(c)
    head(c)
    mantle(c)
    crown(c)
    for side, sh, el, wr in (("Left", SH, EL, WR), ("Right", V(-SH.x, SH.y, SH.z), R_EL, R_WR)):
        arm(c, side, sh, el, wr)
    hands(c)
    staff(c)
    skirt(c)
    runner(c)
    mantle_at = [((s * x, y, z), r) for s in (-1, 1) for x, y, z, r in
                 ((.66, -.28, 5.98, .08), (.94, .2, 5.8, .1), (.5, .66, 5.45, .11), (.72, .72, 4.6, .09), (.26, .86, 4.0, .085))]
    crown_at = [[((s * x, y, z), r) for x, y, z, r in ((.36, .52, 7.75, .08), (1.08, .55, 7.6, .075), (1.6, .45, 7.05, .08))] for s in (1, -1)]
    buds(c, "Mantle", mantle_at, "bud")
    buds(c, "LitMantle", [(p, r * 1.45) for p, r in mantle_at], "ember")
    for side, places in zip(("Left", "Right"), crown_at):
        buds(c, "Crown" + side, places, "bud")
        buds(c, "Lit" + side, [(p, r * 1.55) for p, r in places], "ember")
    c.joint("Root", "HumanoidRootPart", "LowerTorso", HIPS)
    c.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    c.joint("Neck", "UpperTorso", "Head", NECK)
    c.joint("Mantle", "UpperTorso", "Mantle", (0, .1, 6.3))
    c.joint("CrownLeft", "UpperTorso", "CrownLeft", CROWN)
    c.joint("CrownRight", "UpperTorso", "CrownRight", CROWN)
    c.joint("LitMantle", "Mantle", "LitMantle", (0, .1, 5.5))
    c.joint("LitLeft", "CrownLeft", "LitLeft", CROWN)
    c.joint("LitRight", "CrownRight", "LitRight", CROWN)
    c.joint("LeftShoulder", "UpperTorso", "LeftUpperArm", SH)
    c.joint("LeftElbow", "LeftUpperArm", "LeftLowerArm", EL)
    c.joint("LeftWrist", "LeftLowerArm", "LeftHand", WR)
    c.joint("RightShoulder", "UpperTorso", "RightUpperArm", (-SH.x, SH.y, SH.z))
    c.joint("RightElbow", "RightUpperArm", "RightLowerArm", R_EL)
    c.joint("RightWrist", "RightLowerArm", "RightHand", R_WR)
    c.joint("Grip", "RightHand", "Staff", R_HAND)
    c.joint("Skirt", "LowerTorso", "Skirt", HIPS)
    c.joint("Hem", "Skirt", "Hem", HEM)
    c.joint("Runner", "HumanoidRootPart", "Runner", (0, 0, .25))
    c.dense = {"Head": 1.8, "Runner": 1.3}
    c.paint = paint
    return c


def paint(c):
    x, y, z, N = c.x, c.y, c.z, c.N
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1, n2, n3 = c.noise(c.P, 1.2, 31, 3), c.noise(c.P, 3.8, 5, 3), c.noise(c.P, 10.0, 12, 2)

    def lay(colour, amount, only):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    edge_wear = worn(c, ("Head", "Staff", "Mantle", "Skirt", "Hem", "CrownLeft", "CrownRight", "LeftHand", "Runner"), .05)
    cloth = c.mat("cloth", "deep")
    lay(rgb(48, 56, 38), ramp(n1, .5, .72) * .6, cloth)
    lay(rgb(44, 30, 24), ramp(.45 - n1, .0, .14) * .7, cloth)
    lay(rgb(84, 90, 62), ramp(N[:, 2], .3, .95) * .25, cloth)
    lay(rgb(58, 48, 30), ramp(1.1 - z, 0, 1.0) * .6, cloth)
    lay(rgb(112, 106, 76), edge_wear * .35, cloth)
    c.colour[cloth] *= (.45 + .55 * ramp(c.ao, .3, .95))[cloth, None]

    vines = c.mat("vine")
    lay(rgb(40, 28, 22), ramp(n2, .5, .7) * .7, vines)
    lay(rgb(112, 62, 46), ramp(n1, .52, .72) * .5, vines)
    lay(rgb(96, 100, 56), ramp(c.noise(c.P, 2.2, 44, 2), .64, .8) * ramp(N[:, 2], .1, .8) * .6, vines)
    lay(rgb(150, 120, 86), ramp(N[:, 2], .5, 1.0) * .3, vines)
    thorn = c.mat("thorn")
    lay(rgb(214, 192, 150), ramp(n2, .45, .7) * .6, thorn)

    mask = c.mat("mask")
    grain = c.noise(c.P * np.array((6, 6, .9)), 1.0, 9, 2)
    lay(rgb(188, 166, 128), ramp(grain, .56, .7) * .55, mask)
    lay(rgb(236, 226, 200), ramp(.42 - grain, 0, .1) * .6, mask)
    lay(rgb(150, 132, 104), ramp(n1, .55, .75) * .45 * ramp(7.0 - z, 0, .6), mask)
    # one old split, from the brow past the left eye
    split = np.abs(x - .16 - (7.55 - z) * .08 - (n2 - .5) * .09)
    lay(rgb(70, 52, 38), ramp(.016 - split, 0, .012) * (z > 6.85), mask)
    c.colour[mask] *= (.75 + .25 * ramp(c.ao, .3, .9))[mask, None]
    lay(rgb(92, 72, 52), np.ones(len(x)), c.mat("carve"))

    root = c.mat("root")
    lay(rgb(62, 42, 30), ramp(n2, .48, .68) * .6, root)
    lay(rgb(168, 134, 96), edge_wear * .5 + ramp(N[:, 2], .3, .9) * .25, root)

    steel = c.mat("steel")
    lay(rgb(70, 70, 72), ramp(n1, .4, .65) * .6, steel)
    lay(rgb(112, 74, 48), ramp(n2, .6, .75) * .6, steel)
    lay(rgb(170, 172, 168), edge_wear * .7, steel)
    edge = c.mat("edge")
    lay(rgb(250, 250, 240), ramp(n3, .5, .68) * .5, edge)
    lay(rgb(170, 160, 140), ramp(n2, .6, .75) * .35, edge)
    c.metal[steel] = .5
    c.metal[edge] = .35
    c.rough[edge] = .22

    lay(rgb(86, 92, 44), ramp(n2, .5, .7) * .6, c.mat("leaf"))
    ember = c.mat("ember")
    lay(rgb(230, 140, 60), ramp(n3, .5, .72) * .6, ember)
    lay(rgb(150, 52, 24), ramp(.45 - n2, 0, .15), ember)
    c.glow[ember] = (np.asarray(EMBER)[None] * (.25 + .5 * ramp(n3, .35, .7))[:, None])[ember]
    # a last light in the slits of the mask
    slit = c.mat("dark") & (y < -.45)
    lay(rgb(120, 56, 20), np.ones(len(x)) * .8, slit)
    c.glow[slit] = np.asarray(rgb(150, 72, 24))
