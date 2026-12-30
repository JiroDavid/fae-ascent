"""Hesta Koll, the Last Bellows (docs/combat/CREATURES.md 2.2): a Forgekin smith who will not let her furnace go out.

python3 art/mobs/pbr.py hesta            model, maps, FBX, rig
python3 art/mobs/hesta.py                review sheets and posed frames (--round N, --only sheet,close,poses,phase2)
python3 art/mobs/hesta.py --only alts    the three silhouette alternatives, straight from the module

Blender space: x her left, -y her front, z up, the floor at 0. The mesh is built as she stands at rest: hammer head on
the floor, forward and to her right. HammerHot is phase 2 only."""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
    sys.exit()

import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import parts_kit as K  # noqa: E402
from pbr import SURFACES, Creature, rgb  # noqa: E402
from shapes import Soft, at, curve, join, lathe, tube  # noqa: E402
import clips_hesta  # noqa: E402

# which silhouette: chimneys and the way the hammer is carried. "A" is the one chosen, the others are for the test
VARIANT = "A"
# the game draws her this much larger than she is modelled: 8 studs of body, 10 to the chimney tip
SIZE = 1.3333

IRON, SOOT, PLATE = rgb(66, 61, 58), rgb(38, 35, 34), rgb(92, 86, 80)
MASK, EDGE = rgb(128, 122, 114), rgb(128, 118, 102)
LEATHER, LEATHER_DARK, APRON = rgb(62, 44, 33), rgb(34, 27, 23), rgb(108, 77, 53)
SHIRT, TROUSER = rgb(52, 46, 42), rgb(36, 34, 34)
HAIR, HAIR_PALE = rgb(100, 95, 90), rgb(122, 116, 108)
TIMBER, BRASS = rgb(122, 90, 60), rgb(150, 112, 62)

# surfaces of her own: forged plate that shows the hammer, and hair that lies in strands
for _table in (SURFACES, getattr(sys.modules.get("__main__"), "SURFACES", SURFACES)):
    _table.setdefault("forged", dict(rough=.56, metal=.85, locks=(7, .30, .15, .030, .07, .0, 1), speck=.06))
    _table.setdefault("plait", dict(rough=.78, metal=0, locks=(46, .46, .040, .030, .16, .08, 2), speck=.03))
    _table.setdefault("coal", dict(rough=.85, metal=0, locks=(14, .2, .09, .03, .08, .0, 1), speck=.08))


def V(*p):
    return Vector(p)


def mir(p):
    return V(-p[0], p[1], p[2])


# ---------------------------------------------------------------- joints

ROOT_AT, WAIST, NECK = V(0, 0, 2.30), V(0, .05, 2.75), V(0, -.25, 4.62)
HIP, KNEE, ANKLE = V(.66, .02, 2.10), V(.84, -.08, 1.18), V(.94, .06, .48)
L_SH, L_EL, L_WR = V(1.42, .05, 4.20), V(1.98, .10, 3.14), V(2.16, -.10, 2.20)
R_SH, R_EL, R_WR = mir(L_SH), mir(L_EL), mir(L_WR)
BOILER_AT, DOOR_Y = V(0, .95, 3.4), 2.34


def carry():
    """Where her right hand holds the hammer at rest and where the hammer points."""
    if VARIANT == "B":      # over the shoulder
        return V(-1.75, -.75, 3.05), V(.05, .52, .85).normalized(), V(-1.95, .12, 3.05), V(-1.80, -.45, 3.05)
    if VARIANT == "C":      # stood on its head like a post
        return V(-2.45, -.35, 3.00), V(-.02, -.04, -1).normalized(), V(-2.05, .12, 3.20), V(-2.40, -.02, 2.95)
    return V(-2.24, -.30, 1.74), V(-.40, -.87, -.29).normalized(), R_EL, R_WR


# ---------------------------------------------------------------- builders

def stack(rings):
    n = len(rings[0])
    verts = [tuple(p) for r in rings for p in r]
    faces = []
    for r in range(len(rings) - 1):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    for ring, flip in ((0, True), (len(rings) - 1, False)):
        mid = len(verts)
        verts.append(tuple(sum((Vector(p) for p in rings[ring]), Vector()) / n))
        for i in range(n):
            a, b = ring * n + i, ring * n + (i + 1) % n
            faces.append((b, a, mid) if flip else (a, b, mid))
    return verts, faces


def slab(grid, thick, away):
    """A plate from rows of points. away: f(point) -> a point the outer side looks away from."""
    rows, cols = len(grid), len(grid[0])
    P = np.array([[tuple(p) for p in r] for r in grid], float)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    mid = P[rows // 2, cols // 2]
    if (N[rows // 2, cols // 2] * (mid - np.array(away(mid), float))).sum() < 0:
        N = -N
    out, inn = P + N * thick / 2, P - N * thick / 2
    verts = [tuple(p) for p in out.reshape(-1, 3)] + [tuple(p) for p in inn.reshape(-1, 3)]
    m = rows * cols
    faces = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            a, b, d, e = r * cols + c, r * cols + c + 1, (r + 1) * cols + c + 1, (r + 1) * cols + c
            faces += [(a, b, d, e), (m + e, m + d, m + b, m + a)]
    rim = list(range(cols)) + [r * cols + cols - 1 for r in range(1, rows)] + \
        [(rows - 1) * cols + c for c in range(cols - 2, -1, -1)] + [r * cols for r in range(rows - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        faces.append((b, a, m + a, m + b))
    return verts, faces


def rod(points, radius, sides=8):
    """A bar or a pipe along points, capped."""
    n = len(points)
    radii = list(radius) if hasattr(radius, "__len__") else [radius] * n
    return K.taper([Vector(p) for p in points], radii, K.circle(sides), up=(.13, .09, 1), tip=False)


def ring(centre, axis, major, width, thick, seg=10):
    """A flat band round an axis: width along the axis, thick across."""
    c, a = Vector(centre), Vector(axis).normalized()
    u = a.orthogonal().normalized()
    w = a.cross(u)
    rings = []
    for i in range(seg):
        t = math.tau * i / seg
        d = u * math.cos(t) + w * math.sin(t)
        rings.append([c + d * (major - thick / 2) - a * width / 2, c + d * (major + thick / 2) - a * width * .36,
                      c + d * (major + thick / 2) + a * width * .36, c + d * (major - thick / 2) + a * width / 2])
    verts = [tuple(p) for r in rings for p in r]
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(4):
            faces.append((i * 4 + k, j * 4 + k, j * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4))
    return verts, faces


def rivet(p, way, r=.07):
    q = V(0, 0, 1).rotation_difference(Vector(way).normalized()).to_matrix().to_4x4()
    v, f = lathe([(r, -r * .4), (r * .72, r * .5), (0, r * .75)], 4)
    return [tuple(at(*p, q) @ Vector(x)) for x in v], f


def rivets(c, part, places, r=.07, mat="rivet"):
    c.mesh(part, mat, join(*[rivet(p, way, r) for p, way in places]), 60)


def stack_box(rings):
    verts = [tuple(p) for r in rings for p in r]
    return verts, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]


def block(centre, size, chamfer, x=(1, 0, 0), y=(0, 1, 0), taper=1.0):
    """A chamfered block with its own axes; size along x, y, z. taper shrinks the top."""
    c, ex, ey = Vector(centre), Vector(x).normalized(), Vector(y).normalized()
    ez = ex.cross(ey).normalized()
    sx, sy, sz = size
    if chamfer <= .035:
        return stack_box([[c + ez * h * sz + ex * a * sx / 2 + ey * b * sy / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h in (-.5, .5)])
    rings = []
    for h, k in ((-.5, .86), (-.5 + chamfer / sz, 1), (.5 - chamfer / sz, taper), (.5, taper * .86)):
        rings.append([c + ez * h * sz + ex * a * k + ey * b * k for a, b in K.rect(sx, sy, chamfer)])
    return stack(rings)


def ball(c, part, mat, p, r):
    v, f = lathe([(0, -r), (r * .87, -r * .5), (r * .87, r * .5), (0, r)], 6)
    c.mesh(part, mat, ([tuple(Vector(q) + Vector(p)) for q in v], f), 80)


def skin_of(field, origin, way, lift=.0, far=3.0):
    """Where a ray from outside first meets the field, lifted off it."""
    o, d = np.array(origin, float), np.array(way, float)
    d /= np.linalg.norm(d)
    t = np.linspace(0, far, 300)
    vals = field.value(o + d * t[:, None])
    hit = np.nonzero(vals < 0)[0]
    s = t[hit[0]] if len(hit) else far
    return Vector(o + d * (s - lift))


# ---------------------------------------------------------------- the body

def torso(c):
    f = Soft()
    f.ball((0, .12, 3.95), (1.52, .98, .92), .3)
    f.ball((0, .10, 3.15), (1.14, .84, .80), .3)
    f.ball((0, .46, 4.36), (1.12, .72, .66), .3)
    for s in (1, -1):
        f.ball((s * 1.16, .06, 4.22), (.62, .64, .56), .25)
        f.ball((s * .60, -.34, 4.02), (.66, .52, .50), .25)
    f.bone((0, -.05, 4.3), (0, -.28, 4.75), .46, .36, .2)
    c.soft("UpperTorso", "shirt", f, 520, .07)

    def front(x, z, lift):
        return skin_of(f, (x, -3, z), (0, 1, 0), lift)

    # the apron's bib: a leather sheet laid over chest and belly
    grid = []
    for z, half in ((2.62, 1.02), (3.0, .97), (3.45, .84), (3.9, .72), (4.28, .60)):
        row = []
        for i in range(7):
            x = half * (i / 3 - 1)
            p = front(x, z, .11)
            p.y = min(p.y, -.62)
            if z < 2.9:
                p.y = -.96 + .20 * (x / half) ** 2
            p.z += .05 * math.sin(i * 2.3) if z > 4.1 else 0
            row.append(p)
        grid.append(row)
    c.mesh("UpperTorso", "apron", slab(grid, .09, lambda p: (p[0], p[1] + 1, p[2])), 45)
    top = grid[-1]
    for side, s in ((0, -1), (-1, 1)):
        path = [top[side], V(s * .74, -.66, 4.66), V(s * .86, -.12, 4.98), V(s * .84, .55, 4.98)]
        c.mesh("UpperTorso", "leatherdark", K.strap(path, .24, .09, 9), 45)
    rivets(c, "UpperTorso", [((top[1].x, top[1].y - .07, top[1].z - .08), (0, -1, 0)), ((top[-2].x, top[-2].y - .07, top[-2].z - .08), (0, -1, 0))], .085, "edge")

    # a smith's iron collar: the mask sits down into it
    rows = []
    for z, rx, ry, y in ((4.34, 1.00, .80, -.10), (4.60, .86, .72, -.16), (4.84, .70, .64, -.22)):
        rows.append([V(math.sin(t) * rx, y - math.cos(t) * ry, z - .20 * max(0, math.cos(t)) ** 6) for t in np.linspace(-2.6, 2.6, 13)])
    c.mesh("UpperTorso", "plate", slab(rows, .11, lambda p: (0, -.15, p[2])), 40)
    c.mesh("UpperTorso", "edge", tube([tuple(p) for p in rows[-1]], .055, 5), 60)
    rivets(c, "UpperTorso", [((rows[1][i].x, rows[1][i].y, rows[1][i].z), (rows[1][i].x, rows[1][i].y + .15, 0)) for i in (1, 3, 9, 11)], .075)

    # iron that has grown into her: the boiler's saddle over both shoulder blades, and two pipes over the left shoulder
    for s, lumps in ((1, 9), (-1, 6)):
        g = Soft()
        rnd = random.Random(7 + s)
        g.ball((s * .55, .82, 4.30), (.55, .34, .46), .2)
        for _ in range(lumps):
            p = skin_of(f, (s * rnd.uniform(.3, 1.5), 3, rnd.uniform(3.4, 4.75)), (0, -1, 0), 0)
            g.ball(p, rnd.uniform(.13, .27), .18)
        c.soft("UpperTorso", "slag", g, 90, .055, 45)
    c.mesh("UpperTorso", "iron", rod([(.62, 1.10, 4.85), (.95, .55, 5.22), (1.00, -.10, 5.02), (.74, -.52, 4.62)], .15, 7), 50)
    c.mesh("UpperTorso", "iron", rod([(.96, 1.05, 4.55), (1.38, .50, 4.90), (1.36, -.20, 4.66), (1.06, -.60, 4.14)], .11, 6), 50)
    c.mesh("UpperTorso", "edge", join(ring((.98, .18, 5.14), (.05, -.9, -.2), .17, .16, .06, 9), ring((1.37, .15, 4.83), (0, -.9, -.3), .13, .13, .05, 8)), 45)
    return f


def lower(c):
    f = Soft()
    f.ball((0, .06, 2.38), (1.14, .80, .58), .3)
    f.bone((-.62, .02, 2.14), (.62, .02, 2.14), .52, .52, .3)
    c.soft("LowerTorso", "trouser", f, 300, .07)
    # the wide belt
    rows = []
    for z, grow in ((2.46, .02), (2.58, .09), (2.86, .09), (2.98, .02)):
        rows.append([V(math.sin(t) * (1.16 + grow), .06 - math.cos(t) * (.86 + grow), z - .06 * math.cos(t)) for t in np.linspace(0, math.tau, 19)[:-1]])
    c.mesh("LowerTorso", "leatherdark", stack(rows), 40)
    c.mesh("LowerTorso", "edge", join(*[block((-.18 + x, -1.0, 2.70 + z), (w, .09, h), .02) for x, z, w, h in ((0, .15, .48, .09), (0, -.15, .48, .09), (-.20, 0, .09, .30), (.20, 0, .09, .30), (0, 0, .08, .30))]), 40)
    # her tongs, stuck through the belt at the back of the right hip
    for s in (1, -1):
        c.mesh("LowerTorso", "iron", rod([(-1.18 - .09 * s, .30, 3.02), (-1.34, .34, 2.46), (-1.34 - .13 * s, .42, 1.62), (-1.34 - .02 * s, .44, 1.36)], [.055, .075, .06, .045], 5), 50)
    c.mesh("LowerTorso", "edge", rivet((-1.42, .34, 2.46), (-1, 0, 0), .12), 60)
    # the lamp's hook and chain
    c.mesh("LowerTorso", "iron", join(ring((1.04, -.78, 2.55), (1, 0, 0), .11, .06, .05, 8), ring((1.05, -.86, 2.40), (0, 1, 0), .10, .05, .045, 8)), 45)


LAMP_AT = V(1.07, -.90, 2.40)


def lamp(c):
    """A miner's safety lamp, never lit: it was somebody's."""
    x, y, z = LAMP_AT.x, LAMP_AT.y - .05, LAMP_AT.z

    def lay(profile, mat, segs=9, hard=40):
        v, f = lathe(profile, min(segs, 8))
        c.mesh("Lamp", mat, ([(p[0] + x, p[1] + y, p[2] + z) for p in v], f), hard)
    c.mesh("Lamp", "brass", tube([(x - .14, y, z - .22), (x - .10, y, z - .02), (x, y, z + .06), (x + .10, y, z - .02), (x + .14, y, z - .22)], .033, 5), 60)
    lay([(0, -.16), (.21, -.20), (.21, -.30), (.12, -.34)], "brass")
    lay([(.15, -.62), (.17, -.34)], "iron")
    lay([(.135, -.90), (.135, -.60)], "glass", 9, 70)
    lay([(0, -1.14), (.22, -1.12), (.24, -1.00), (.18, -.88), (0, -.86)], "brass")
    for k in range(4):
        a = math.tau * (k + .5) / 4
        c.mesh("Lamp", "brass", rod([(x + math.cos(a) * .185, y + math.sin(a) * .185, z - .92), (x + math.cos(a) * .185, y + math.sin(a) * .185, z - .58)], .022, 4), 60)


def arm(c, side):
    """side 1 is her left. The right shoulder wears the heavy plate, the left arm is wrapped over an old burn."""
    name = "Left" if side > 0 else "Right"
    gr, d, el, wr = carry()
    sh = L_SH if side > 0 else R_SH
    if side > 0:
        el, wr, gr = L_EL, L_WR, mir(gr)
    up, low, hand = name + "UpperArm", name + "LowerArm", name + "Hand"
    f = Soft()
    f.bone(sh, el, .50, .36, .15)
    f.ball(sh.lerp(el, .30), (.54, .54, .56), .25)
    c.soft(up, "shirt", f, 240, .06)
    a = sh.lerp(el, .72)
    c.mesh(up, "shirt", ring(a, (el - sh), .43, .30, .17, 10), 60)

    g = Soft()
    g.bone(el, el.lerp(wr, .8), .36, .30, .15)
    g.ball(el.lerp(wr, .25), (.43, .43, .46), .2)
    c.soft(low, "skin" if side > 0 else "shirt", g, 200, .055)
    way = (wr - el).normalized()
    if side < 0:
        # the hammer arm: a flared iron bracer
        cuff = [el.lerp(wr, t) for t in (.20, .34, .62, .90)]
        c.mesh(low, "plate", K.taper(cuff, [.47, .54, .45, .44], K.circle(10), up=(0, 1, .1), tip=False), 30)
        for t, r in ((.22, .50), (.88, .46)):
            c.mesh(low, "edge", ring(el.lerp(wr, t), way, r, .12, .08, 10), 45)
        rivets(c, low, [(tuple(el.lerp(wr, .55) + V(-.47, -.04 + k * .0, 0) + way * k), (-1, 0, .2)) for k in (-.2, .2)], .08)
    else:
        for k, t in enumerate((.28, .46, .64, .80)):
            c.mesh(low, "rag", ring(el.lerp(wr, t), way + V(.16 * (-1) ** k, .1, 0), .40 - .09 * t, .23, .09, 9), 60)
        c.mesh(low, "plate", ring(el.lerp(wr, .91), way, .38, .30, .14, 10), 40)
        c.mesh(low, "edge", ring(el.lerp(wr, .98), way, .39, .09, .09, 10), 45)

    fist(c, hand, side, gr, d, wr)

    if side < 0:
        # three lames of forged plate, dented, the top one turned up into a guard for the neck
        o = sh + V(-.05, 0, .02)
        out = V(-.82, 0, .57)
        axis = V(-.55, 0, -.83)
        a1 = axis.orthogonal().normalized()
        for k, (t, r, span) in enumerate(((.02, .78, 1.0), (.32, .80, .92), (.62, .74, .84))):
            rows = []
            for dt, grow in ((0, -.10 if k == 0 else 0), (.20, .03), (.40, .08)):
                row = []
                for ang in np.linspace(-2.0 * span, 2.0 * span, 7):
                    side_ = axis.cross(out).normalized()
                    out_ = side_.cross(axis).normalized()
                    if out_.x > 0:
                        out_ = -out_
                    row.append(o + axis * (t + dt - .22) + (out_ * math.cos(ang) + side_ * math.sin(ang)) * (r + grow) * (1 if k else .55 + 1.2 * dt))
                rows.append(row)
            c.mesh(up, "plate", slab(rows, .11, lambda p: o + axis * ((Vector(p) - o).dot(axis))), 40)
            c.mesh(up, "edge", tube([tuple(p) for p in rows[-1]], .048, 4), 60)
            rivets(c, up, [(tuple(rows[1][i]), tuple(rows[1][i] - o - axis * t)) for i in (1, 5)], .09)
        guard = [[o + V(.20, y, .62) for y in np.linspace(-.55, .65, 5)],
                 [o + V(.02, y, 1.02 - .5 * abs(y - .05) ** 2) for y in np.linspace(-.45, .55, 5)]]
        c.mesh(up, "plate", slab(guard, .10, lambda p: o + V(1.5, 0, 0)), 40)
    else:
        # the left shoulder has only a strap and a small pad: the sleeve there burned away long ago
        rows = []
        for t, r in ((.02, .56), (.30, .58), (.52, .52)):
            ctr = sh.lerp(el, t) + V(.04, 0, .06)
            rows.append([ctr + (V(.86, 0, .5).normalized() * math.cos(an) + V(0, 1, 0) * math.sin(an)) * r for an in np.linspace(-1.5, 1.5, 7)])
        c.mesh(up, "leather", slab(rows, .10, lambda p: sh.lerp(el, (Vector(p) - sh).dot(el - sh) / (el - sh).length_squared)), 45)
        c.mesh(up, "leatherdark", ring(sh.lerp(el, .42), el - sh, .52, .16, .08, 12), 45)
        rivets(c, up, [(tuple(rows[1][i]), (1, (i - 3) * .4, .5)) for i in (1, 5)], .08, "edge")

    for part, mat, p, r in (("UpperTorso", "shirt", sh, .40), (up, "shirt", sh, .40), (up, "leatherdark", el, .37), (low, "leatherdark", el, .37),
                            (low, "leatherdark", wr, .27), (hand, "leatherdark", wr, .27)):
        ball(c, part, mat, p, r)


def fist(c, part, side, grip, d, wrist):
    """A gauntlet closed round the haft: four fingers and a thumb that really go round it."""
    u = (wrist - grip) - d * (wrist - grip).dot(d)
    u.normalize()
    v = d.cross(u).normalized()
    if v.x * side < 0:
        v = -v
    mid = grip + u * .30
    c.mesh(part, "leatherdark", block(mid, (.42, .56, .88), .13, x=u, y=d.cross(u)), 40)
    c.mesh(part, "plate", block(grip + u * .53, (.17, .56, .92), .08, x=u, y=d.cross(u)), 35)
    for k, off in enumerate((-.34, -.115, .115, .34)):
        pts = []
        for a in np.radians((18, 75, 135, 195, 250)):
            pts.append(grip + d * off + (u * math.cos(a) + v * math.sin(a)) * .36)
        c.mesh(part, "plate" if k % 2 else "iron", rod(pts, [.135, .145, .135, .125, .09], 5), 50)
        c.mesh(part, "edge", rivet(tuple(grip + d * off + (u * .72 + v * .70).normalized() * .47), tuple(u + v), .09), 60)
    c.mesh(part, "leatherdark", rod([grip + u * .42 - v * .24 + d * .22, grip - v * .40 + d * .34, grip - u * .22 - v * .28 + d * .50], [.19, .15, .10], 6), 50)
    # the wrist of the gauntlet
    c.mesh(part, "iron", rod([grip + u * .34, grip.lerp(wrist, .5) + u * .12, wrist], [.33, .31, .29], 9), 40)


def leg(c, side):
    name = "Left" if side > 0 else "Right"
    hip, knee, ank = (p if side > 0 else mir(p) for p in (HIP, KNEE, ANKLE))
    s = V(side, 1, 1)
    up, low, foot = name + "UpperLeg", name + "LowerLeg", name + "Foot"
    f = Soft()
    f.bone(hip, knee, .55, .42, .2)
    f.ball(hip.lerp(knee, .35), (.57, .58, .55), .25)
    c.soft(up, "trouser", f, 220, .06)
    g = Soft()
    g.bone(knee, ank, .43, .34, .15)
    g.ball(knee.lerp(ank, .4) + V(0, .06, 0), (.45, .48, .42), .2)
    c.soft(low, "trouser", g, 180, .055)
    # knee cop and shin splints over wrapped calves
    rows = []
    for z, hw, y in ((1.42, .28, -.50), (1.22, .40, -.64), (.98, .32, -.52)):
        rows.append([V(side * knee.x * side + 0, 0, 0) * 0 + V(knee.x + hw * math.sin(t), y + .26 * (1 - math.cos(t)), z) for t in np.linspace(-1.3, 1.3, 7)])
    c.mesh(low, "plate", slab(rows, .10, lambda p: (knee.x, .3, p[2])), 38)
    rivets(c, low, [((knee.x, -.70, 1.22), (0, -1, 0))], .12, "edge")
    for t, r in ((.45, .43), (.66, .40)):
        c.mesh(low, "leatherdark", ring(knee.lerp(ank, t), ank - knee, r, .15, .09, 11), 50)
    # the boot: a block of leather with an iron cap, built to stand on anvil scale
    x = ank.x + .02 * side
    c.mesh(foot, "leather", stack([[V(x + a * k, y + b * k, z) for a, b in K.rect(w, ln, .18)] for z, w, ln, y, k in
                                   ((.13, .92, 1.34, -.22, 1.0), (.42, .90, 1.30, -.21, 1.0), (.62, .80, .92, -.02, 1.0), (.82, .76, .76, .08, 1.0))]), 38)
    c.mesh(foot, "iron", block((x, -.23, .08), (1.02, 1.46, .17), .05), 35)
    cap = [[V(x + w * math.sin(t), y - .0, .14 + h * math.cos(t)) for t in np.linspace(-1.57, 1.57, 9)] for y, w, h in
           ((-.56, .49, .42), (-.80, .48, .36), (-.99, .36, .20))]
    c.mesh(foot, "plate", slab(cap, .09, lambda p: (x, p[1], -.5)), 38)
    c.mesh(foot, "edge", tube([tuple(p) for p in cap[0]], .045, 5), 60)
    c.mesh(foot, "leatherdark", ring((x, .02, .66), (0, -.25, 1), .46, .13, .08, 10), 45)
    for part, p, r in (("LowerTorso", hip, .46), (up, hip, .46), (up, knee, .36), (low, knee, .36), (low, ank, .29), (foot, ank, .29)):
        ball(c, part, "trouser", p, r)


# ---------------------------------------------------------------- the head

# the mask: a welder's shield bent from one sheet. height, half width, depth to the front
FACE = ((4.22, .20, .74), (4.56, .56, .88), (4.95, .68, .91), (5.40, .70, .92), (5.66, .66, .88), (5.88, .42, .66))
MASK_Y = -.30


def face_at(th, z, grow=0.0):
    zs, w, dp = zip(*FACE)
    rx, ry = np.interp(z, zs, w) + grow, np.interp(z, zs, dp) + grow
    # flat across the front with two creases, as a smith bends sheet
    x = math.sin(th) * rx * 1.04
    y = MASK_Y - ry * (1 - .60 * max(0.0, abs(th) - .50) - .06 * abs(th))
    return V(x, y, z)


def head(c):
    f = Soft()
    f.ball((0, -.24, 5.36), (.66, .66, .66), .2)
    f.ball((0, -.02, 5.05), (.62, .56, .70), .25)
    f.bone((0, -.22, 4.55), (0, -.25, 5.0), .34, .42, .2)
    c.soft("Head", "leatherdark", f, 260, .05)
    ths = (-1.36, -1.0, -.52, -.18, .18, .52, 1.0, 1.36)
    rows = [[face_at(th, z + (.34 * (abs(th) / 1.36) if z < 4.4 else -.16 * (abs(th) / 1.36) ** 2 if z > 5.8 else 0)) for th in ths] for z in (4.22, 4.56, 4.95, 5.14, 5.40, 5.66, 5.88)]
    c.mesh("Head", "mask", slab(rows, .09, lambda p: (0, MASK_Y + .3, p[2])), 12)
    # the window: a thick frame riveted on, nothing behind it but dark
    y = face_at(0, 5.22).y
    c.mesh("Head", "void", block((0, y - .045, 5.23), (.92, .05, .19), .012), 30)
    for z, h, m in ((5.37, .12, "plate"), (5.09, .09, "edge")):
        c.mesh("Head", m, K.taper([V(x, face_at(x * 1.5, z).y - .07, z) for x in (-.56, -.28, 0, .28, .56)], [1] * 5,
                                  [(a * .065, b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], tip=False), 30)
    for sx in (1, -1):
        c.mesh("Head", "plate", block((sx * .51, face_at(sx * .75, 5.23).y - .06, 5.23), (.12, .13, .30), .025, x=(1, sx * .25, 0), y=(-sx * .25, 1, 0)), 30)
    rivets(c, "Head", [((x, face_at(x * 1.5, z).y - .14, z), (0, -1, 0)) for x in (-.40, .40) for z in (5.38,)] +
           [(tuple(face_at(th, z, .05)), tuple(face_at(th, z, .5) - face_at(th, z))) for th, z in ((-.85, 4.72), (.85, 4.72), (0, 5.74))], .06)
    c.mesh("Head", "edge", tube([tuple(p) for p in rows[-1]], .045, 4), 60)
    # it swings on two bolts from the band round her hood
    for sx in (1, -1):
        c.mesh("Head", "edge", rod([(sx * .60, -.44, 5.40), (sx * .80, -.44, 5.40)], .15, 8), 40)
    c.mesh("Head", "iron", tube([(.68, -.44, 5.40), (.66, .02, 5.48), (.36, .40, 5.52), (-.36, .40, 5.52), (-.66, .02, 5.48), (-.68, -.44, 5.40)], .065, 4), 50)
    c.mesh("Head", "leather", K.strap([(0, -.86, 5.84), (0, -.55, 6.02), (0, -.10, 6.04), (0, .36, 5.78)], .18, .07, 7), 45)
    ball(c, "Head", "leatherdark", NECK, .30)
    ball(c, "UpperTorso", "leatherdark", NECK, .30)


def braid_path(s):
    return [V(s * .60, -.52, 4.86), V(s * .84, -.86, 4.46), V(s * .88, -1.08, 3.96), V(s * .82, -1.14, 3.36), V(s * .76, -1.14, 2.86 if s > 0 else 3.26)]


def braid(c, part, s):
    """A plait: long flat locks crossing left over right, bound with an iron ring."""
    path = [Vector(p) for p in curve(braid_path(s), 24)]
    n = 8 if s > 0 else 7

    def at_(u):
        x = max(0, min(u, 1)) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        return path[i].lerp(path[i + 1], x - i), (path[i + 1] - path[i]).normalized()
    for i in range(n):
        u = i / n
        r = .155 - .060 * u
        way = 1 if i % 2 else -1
        a, d = at_(u - .03)
        b, _ = at_(u + 1.1 / n)
        e, _ = at_(u + 2.6 / n)
        across = d.cross(V(0, -1, 0)).normalized()
        front = across.cross(d).normalized()
        if front.y > 0:
            front = -front
        pts = [a + across * way * r * .48, a.lerp(b, .7) + front * r * .24 + across * way * r * .18, b + front * r * .18 - across * way * r * .10, e - across * way * r * .34]
        c.mesh(part, "hair" if i % 4 else "hairpale", K.taper(pts, [r * .36, r * .70, r * .60, r * .10], K.circle(5, .46), up=tuple(front), tip=False), 85)
    c.mesh(part, "hair", K.taper([at_(u)[0] for u in (0, .2, .4, .6, .8, 1.0)], [.11, .11, .098, .086, .075, .065], K.circle(5, .62), up=(0, 1, 0), tip=False), 80)
    tip, d = at_(1.0)
    c.mesh(part, "edge", ring(tip, d, .11, .13, .065, 9), 45)
    c.mesh(part, "hair", K.taper([tip + d * .04, tip + d * .24, tip + d * .46], [.09, .12, .015], K.circle(5, .62), up=(0, 1, 0)), 75)


# ---------------------------------------------------------------- the apron

def cloth(c, parts, breaks, z0, z1, half0, half1, y0, y1, bow, seed, cols=7, u0=-1.0, u1=1.0, slit=None):
    """Thick leather that hangs in lengths, so it can fold: bowed round the legs, the lower edge round and burned."""
    rnd = random.Random(seed)
    rows = breaks[-1] + 1
    hem = [rnd.uniform(-.03, .09) for k in range(cols)]
    if slit is not None:
        hem[slit] += .26
    out = 1 if y1 > 0 else -1
    grid = []
    for r in range(rows):
        t = r / (rows - 1)
        row = []
        for k in range(cols):
            u = u0 + (u1 - u0) * k / (cols - 1)
            w = (2 * k / (cols - 1)) - 1
            half = (half0 + (half1 - half0) * t) * (1 - .10 * t ** 6)
            z = z0 + (z1 - z0) * t + (.40 * w ** 4 + hem[k]) * t ** 4
            y = y0 + (y1 - y0) * t - out * bow * u * u + out * (.13 * math.sin(u * 7.4 + seed + t * 1.6) + .045 * math.sin(u * 15 + t * 7)) * t ** .5
            row.append(V(u * half, y, z))
        grid.append(row)
    for n, part in enumerate(parts):
        a, b = (breaks[n - 1] if n else 0), breaks[n]
        take = [list(grid[r]) for r in range(a, b + 1)]
        if n:
            # one row tucked up under the length above, so a fold never opens a gap
            take.insert(0, [grid[a - 1][k] + V(0, -out * .07, 0) for k in range(cols)])
        c.mesh(part, "apron", slab(take, .065, lambda p: (p[0], p[1] - out * 2, p[2])), 55)
        for k in (0, cols - 1) if out < 0 else ():
            c.mesh(part, "leatherdark", tube([tuple(take[r][k] + V(0, out * .02, 0)) for r in range(len(take))], .045, 4), 60)
    return grid


def aprons(c):
    g = cloth(c, ("ApronFront", "ApronFront2", "ApronFront3"), (3, 6, 9), 2.66, .46, .98, 1.20, -1.01, -1.10, .30, 3, slit=4)
    # a patch stitched over a burn, and the hem of her hammer pocket
    patch = [[g[r][k] + V(0, -.06, 0) for k in (1, 2, 3)] for r in (4, 5, 6)]
    c.mesh("ApronFront2", "leather", slab(patch, .04, lambda p: (p[0], 1, p[2])), 45)
    c.mesh("ApronFront", "leatherdark", tube([tuple(g[2][k] + V(0, -.07, 0)) for k in range(3, 7)], .045, 4), 60)
    rivets(c, "ApronFront", [(tuple(g[2][k] + V(0, -.085, 0)), (0, -1, 0)) for k in (3, 6)], .07, "edge")
    for u0, u1, seed, low in ((-1.0, -.06, 11, .72), (.06, 1.0, 17, .96)):
        cloth(c, ("ApronBack", "ApronBack2"), (3, 6), 2.34, low, 1.05, 1.22, .86, 1.08, .24, seed, 5, u0, u1)


def apron_joint(part):
    """Where a length of apron hangs from, the same numbers as in cloth()."""
    z0, z1, rows, y0, y1, row = {"ApronFront2": (2.66, .46, 10, -1.01, -1.10, 3), "ApronFront3": (2.66, .46, 10, -1.01, -1.10, 6),
                                "ApronBack2": (2.34, .84, 7, .86, 1.08, 3)}[part]
    t = row / (rows - 1)
    return (0, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t)


# ---------------------------------------------------------------- the furnace

BARREL = V(0, 1.58, 0)


def furnace(c):
    lay = lambda profile, mat, segs=13, hard=38, centre=BARREL: c.mesh(
        "Boiler", mat, (lambda s: ([(p[0] + centre.x, p[1] + centre.y, p[2]) for p in s[0]], s[1]))(lathe(profile, segs)), hard)
    lay([(.70, 3.20), (.98, 3.38), (.98, 4.98), (.90, 5.14), (.62, 5.36), (.26, 5.48), (0, 5.50)], "boiler")
    for z, r in ((3.45, .99), (4.22, .99), (4.95, .99)):
        lay([(r - .02, z - .11), (r + .07, z - .08), (r + .07, z + .08), (r - .02, z + .11)], "iron", 13, 30)
        rivets(c, "Boiler", [((BARREL.x + math.sin(t) * (r + .06), BARREL.y + math.cos(t) * (r + .06), z), (math.sin(t), math.cos(t), 0))
                             for t in np.linspace(-1.9, 1.9, 5)], .085)
    # the standing seam down the back, and a patch she riveted over a split
    c.mesh("Boiler", "iron", block((.42, 2.46, 4.58), (.16, .14, .66), .03, x=(1, -.45, 0), y=(.45, 1, 0)), 35)
    patch = [[V(math.sin(t) * 1.03, BARREL.y + math.cos(t) * 1.03, z + .06 * math.sin(t * 4)) for t in np.linspace(-.85, -.20, 4)] for z in (4.36, 4.62, 4.84)]
    c.mesh("Boiler", "plate", slab(patch, .06, lambda p: (0, BARREL.y, p[2])), 40)
    rivets(c, "Boiler", [(tuple(patch[i][j]), (patch[i][j].x, patch[i][j].y - BARREL.y, 0)) for i, j in ((0, 0), (2, 3))], .06)
    # a relief valve on the dome
    c.mesh("Boiler", "brass", rod([(0, 1.45, 5.40), (0, 1.40, 5.72)], .10, 8), 40)
    c.mesh("Boiler", "brass", rod([(-.20, 1.40, 5.74), (.26, 1.40, 5.80)], .055, 6), 40)
    # the firebox under the barrel
    c.mesh("Boiler", "boiler", block((0, 1.56, 2.82), (2.46, 1.42, 1.18), .15), 32)
    for s in (1, -1):
        c.mesh("Boiler", "boiler", block((s * 1.46, 1.02, 2.80), (.62, .46, .98), .09), 32)
        for z in (2.56, 2.80, 3.04):
            c.mesh("Boiler", "ember", block((s * 1.50, .79, z), (.44, .05, .10), .012), 30)
    c.mesh("Boiler", "iron", block((0, 1.58, 2.16), (2.62, 1.56, .18), .06), 32)
    c.mesh("Boiler", "iron", block((0, 1.58, 3.42), (2.52, 1.50, .14), .05), 32)
    for s in (1, -1):
        # draught slits in the sides: the only fire you see from the front
        for k, z in enumerate((2.62, 2.86, 3.10)):
            c.mesh("Boiler", "ember", block((s * 1.232, 1.36 + .06 * k, z), (.05, .70 - .10 * k, .09), .015), 30)
            c.mesh("Boiler", "iron", block((s * 1.27, 1.36 + .06 * k, z + .105), (.10, .86 - .10 * k, .07), .02), 30)
        rivets(c, "Boiler", [((s * 1.24, y, z), (s, 0, 0)) for y in (1.40, 2.12) for z in (2.42, 3.22)], .085)
    # the fire mouth: a cast frame, coals heaped inside it
    for x, z, w, h in ((0, 3.27, 1.70, .18), (0, 2.34, 1.70, .18), (-.76, 2.80, .18, .80), (.76, 2.80, .18, .80)):
        c.mesh("Boiler", "iron", block((x, 2.33, z), (w, .28, h), .05), 32)
    c.mesh("Boiler", "ember", block((0, 2.26, 2.80), (1.34, .05, .76), .012), 30)
    rnd = random.Random(5)
    for k in range(9):
        p = V(-.52 + .13 * k + rnd.uniform(-.04, .04), 2.27, 2.50 + rnd.uniform(0, .16) + (.14 if 2 < k < 7 else 0))
        r = rnd.uniform(.11, .17)
        v, f = lathe([(0, -r), (r, -r * .2), (r * .7, r * .6), (0, r)], 6)
        c.mesh("Boiler", "coal", ([tuple(Vector(q) + p) for q in v], f), 25)
    rivets(c, "Boiler", [((x, 2.48, z), (0, 1, 0)) for x in (-.76, .76) for z in (2.34, 3.27)], .075)

    door(c)
    chimneys(c)
    bellows(c)


def door(c):
    """A grate that swings on her left: bars you see the fire between."""
    y = DOOR_Y + .20
    for x, z, w, h in ((0, 3.18, 1.36, .15), (0, 2.43, 1.36, .15), (-.62, 2.80, .14, .66), (.62, 2.80, .14, .66)):
        c.mesh("Door", "plate", block((x, y, z), (w, .12, h), .035), 32)
    for x in (-.36, -.12, .12, .36):
        c.mesh("Door", "iron", rod([(x, y, 2.46), (x, y, 3.15)], .055, 5), 50)
    c.mesh("Door", "iron", block((0, y + .01, 2.80), (1.20, .10, .11), .025), 32)
    for z in (2.52, 3.08):
        c.mesh("Door", "edge", rod([(.70, y, z - .11), (.70, y, z + .11)], .09, 7), 40)
    c.mesh("Door", "edge", rod([(-.66, y + .06, 2.80), (-.66, y + .26, 2.80), (-.42, y + .28, 2.80)], .05, 6), 50)


def chimneys(c):
    if VARIANT == "B":
        left = [(.55, 1.62, 5.05), (.90, 1.75, 5.9), (1.55, 1.85, 6.7), (1.95, 1.90, 7.45)]
        right = [mir(p) for p in left]
    elif VARIANT == "C":
        left = [(.55, 1.68, 5.05), (.58, 1.80, 6.0), (.62, 1.90, 6.9), (.65, 1.95, 7.7)]
        right = [(-.55, 1.68, 5.05), (-.56, 1.74, 5.6), (-.58, 1.80, 6.2), (-.60, 1.84, 6.7)]
    else:
        # the tall one leans out behind her left; the other broke years ago and she bent a new elbow onto it
        left = [(.52, 1.66, 5.02), (.80, 1.84, 5.86), (1.02, 2.00, 6.78), (1.20, 2.10, 7.52)]
        right = [(-.52, 1.66, 5.02), (-.70, 1.80, 5.82), (-1.12, 1.90, 6.20), (-1.78, 1.98, 6.36)]
    for part, path, r, broken in (("ChimneyL", left, .39, False), ("ChimneyR", right, .46, True)):
        pts = [Vector(p) for p in path]
        d = (pts[-1] - pts[-2]).normalized()
        c.mesh(part, "boiler", rod(pts, [r * 1.16, r, r * .94, r * 1.0], 11), 40)
        c.mesh(part, "iron", ring(pts[0].lerp(pts[1], .30), pts[1] - pts[0], r * 1.20, .26, .12, 10), 40)
        c.mesh(part, "plate", ring(pts[1].lerp(pts[2], .55), pts[2] - pts[1], r * 1.05, .18, .09, 10), 40)
        top = pts[-1]
        # the flared mouth, open: a wall with a dark throat
        u = d.orthogonal().normalized()
        w = d.cross(u)
        seg = 10
        rnd = random.Random(2)
        rings = []
        for t, rr, jag in ((-.05, r * .99, 0), (.40, r * 1.50, 1), (.40, r * 1.24, 1), (.02, r * .80, 0)):
            cuts = [rnd.uniform(-.20, .08) if broken and jag else (.06 if i % 2 else -.02) * jag for i in range(seg)]
            rnd = random.Random(2)
            rings.append([top + d * (t + cuts[i]) + (u * math.cos(math.tau * i / seg) + w * math.sin(math.tau * i / seg)) * rr for i in range(seg)])
        c.mesh(part, "iron", stack(rings), 35)
        c.mesh(part, "ember", rod([top + d * .03, top + d * .09], r * .72, 10), 40)
        rivets(c, part, [(tuple(pts[0].lerp(pts[1], .30) + V(math.sin(t), math.cos(t), 0) * r * 1.24), (math.sin(t), math.cos(t), .1)) for t in (-1.6, -.5, .6, 1.7)], .07)
    # a brace she forged between the two
    a, b = Vector(left[1]), Vector(right[1])
    c.mesh("ChimneyL", "iron", rod([a, a.lerp(b, .34) + V(0, .02, -.04)], .075, 6), 50)
    c.mesh("ChimneyR", "iron", rod([b, b.lerp(a, .36) + V(0, .02, .02)], .075, 6), 50)


def bellows(c):
    """Her last bellows, strapped on the left side of the barrel and still pumping."""
    a, b = V(1.00, 1.55, 3.86), V(1.66, 1.62, 3.90)
    xs, hs = (0, .13, .24, .37, .48, .62), (.52, .66, .48, .62, .44, .56)
    rings = []
    for x, h in zip(xs, hs):
        o = a.lerp(b, x / .62)
        rings.append([o + V(0, p * h * .92, q * h * 1.18) for p, q in K.rect(1.0, 1.0, .22)])
    c.mesh("Bellows", "leather", stack(rings), 25)
    c.mesh("Bellows", "timber", block(b + V(.09, 0, 0), (.62, .14, .86), .05, x=(0, 1, 0), y=(-1, 0, 0)), 32)
    c.mesh("Bellows", "iron", rod([b + V(.12, 0, -.36), b + V(.16, -.02, -.72), b + V(-.34, -.06, -.90)], .08, 6), 50)
    c.mesh("Bellows", "edge", rod([b + V(.16, 0, 0), b + V(.30, 0, 0)], .14, 8), 40)
    rivets(c, "Bellows", [((b.x + .17, b.y + p, b.z + q), (1, 0, 0)) for p in (-.2, .2) for q in (-.3, .3)], .065, "edge")


# ---------------------------------------------------------------- draught mouths

MOUTH = (1.27, .30, 2.50)


def mouths(c):
    """The firebox breathes forward along both hips: a pipe each side with a glowing mouth, seen from the front."""
    x, y, z = MOUTH
    for k in (1, -1):
        c.mesh("Boiler", "iron", rod([V(k * 1.22, 1.32, 2.82), V(k * 1.32, 1.00, 2.56), V(k * x, y + .14, z)], [.19, .20, .22], 6), 45)
        c.mesh("Boiler", "plate", block((k * x, y + .06, z), (.46, .20, .62), .03), 35)
        c.mesh("Boiler", "ember", block((k * x, y - .052, z), (.28, .03, .42), .0), 30)
        for q in (0,):
            c.mesh("Boiler", "iron", block((k * x + q, y - .08, z), (.05, .04, .46), .0), 30)


# ---------------------------------------------------------------- the hammer

HAFT_BACK, HAFT_HEAD = 1.22, 3.30


def hammer_frame():
    grip, d, _, _ = carry()
    h = d.cross(V(0, 0, 1))
    h = h.normalized() if h.length > 1e-3 else V(1, 0, 0)
    s = d.cross(h).normalized()
    if s.z < 0:
        s = -s
    return grip, d, h, s, grip + d * HAFT_HEAD


def hammer(c):
    grip, d, h, s, mid = hammer_frame()
    P = lambda t: grip + d * t
    c.mesh("Hammer", "timber", rod([P(-HAFT_BACK + .1), P(-.3), P(1.2), P(HAFT_HEAD - .5)], [.19, .185, .19, .22], 8), 40,
           flow=lambda X: np.tile(tuple(d), (len(X), 1)))
    c.mesh("Hammer", "leather", rod([P(-.66), P(-.2), P(.5), P(.66)], [.205, .215, .215, .205], 8), 40)
    for t in (-.72, .72, 1.95):
        c.mesh("Hammer", "iron", ring(P(t), d, .22, .16, .09, 9), 45)
    c.mesh("Hammer", "iron", rod([P(-HAFT_BACK - .06), P(-HAFT_BACK + .10), P(-HAFT_BACK + .30)], [.18, .30, .20], 8), 40)
    c.mesh("Hammer", "iron", ring(P(-HAFT_BACK - .18), h, .16, .09, .08, 9), 45)
    # langets down the haft
    for k in (1, -1):
        c.mesh("Hammer", "plate", block(P(HAFT_HEAD - 1.05) + h * .20 * k, (.09, .22, 1.10), .03, x=h, y=s if k > 0 else -s), 35) if False else None
        c.mesh("Hammer", "plate", K.taper([P(2.15) + h * k * .21, P(2.6) + h * k * .24, P(HAFT_HEAD - .55) + h * k * .25], [.09, .12, .13], [(-.35, -1), (.35, -1), (.35, 1), (-.35, 1)],
                                          up=tuple(h), tip=False), 30)
    rivets(c, "Hammer", [(tuple(P(t) + h * k * .29), tuple(h * k)) for t in (2.3, 2.6) for k in (1, -1)], .06, "edge")

    # the head: a waisted block of black iron, one face flat and mushroomed, the other drawn to a blunt wedge
    def sect(t, a, b, ch=.24):
        return [mid + h * t + s * p + d * q for p, q in K.rect(a, b, ch)]
    rows = [sect(t, a, a * .94, a * .17) for t, a in ((-1.22, .70), (-.98, .98), (-.66, 1.28), (-.52, 1.20))]
    c.mesh("Hammer", "hammerhead", stack(rows), 28)
    c.mesh("Hammer", "hammerhead", stack([sect(t, a, a * .94, a * .17) for t, a in ((-.54, 1.12), (.54, 1.12))]), 28)
    c.mesh("Hammer", "hammerhead", stack([sect(t, a, a * .94, a * .17) for t, a in ((.52, 1.20), (.66, 1.42), (1.10, 1.50), (1.20, 1.66), (1.34, 1.56), (1.38, 1.32))]), 28)
    for t in (-.54, .54):
        c.mesh("Hammer", "plate", stack([sect(t + q, a, a * .94, a * .17) for q, a in ((-.11, 1.30), (-.06, 1.46 if t > 0 else 1.36), (.06, 1.46 if t > 0 else 1.36), (.11, 1.30))]), 28)
    c.mesh("Hammer", "iron", block(mid + s * .60, (.46, .46, .14), .05, x=h, y=d), 35)
    c.mesh("Hammer", "iron", rod([P(HAFT_HEAD - .78), P(HAFT_HEAD - .52)], [.27, .34], 9), 40)
    ball(c, "RightHand", "leatherdark", grip, .15)
    ball(c, "Hammer", "leatherdark", grip, .15)
    # phase 2: the steel heats through from the striking faces, a skin over both end pieces
    big = [sect(t, a * 1.012, a * .952, a * .17) for t, a in ((.70, 1.425), (1.10, 1.50), (1.205, 1.66), (1.347, 1.56), (1.40, 1.32))]
    small = [sect(t, a * 1.012, a * .952, a * .17) for t, a in ((-1.247, .70), (-.98, .98), (-.66, 1.28))]
    c.mesh("HammerHot", "hot", join(stack(big), stack(small)), 28)


# ---------------------------------------------------------------- all of her

def creature():
    c = Creature("Hesta", "hesta", tuple(ROOT_AT), (0, -1.0, 5.2))
    c.scale = SIZE
    c.dense = {"Head": 1.35, "Hammer": 1.0, "ApronFront": .85, "ApronFront2": .85, "ApronFront3": .85, "ApronBack": .7, "ApronBack2": .7, "Foot": 1.0, "Boiler": .9}
    c.flinch = ["Waist", "Neck"]
    for name, surface_, colour in (
            ("boiler", "forged", IRON), ("iron", "forged", SOOT), ("plate", "forged", PLATE), ("edge", "forged", EDGE), ("rivet", "forged", PLATE), ("mask", "forged", MASK),
            ("hammerhead", "forged", IRON), ("brass", "gold", BRASS), ("glass", "eye", rgb(34, 40, 38)), ("void", "cloth", rgb(5, 4, 4)), ("shirt", "cloth", SHIRT), ("trouser", "cloth", TROUSER),
            ("rag", "cloth", rgb(112, 100, 86)), ("skin", "skin", rgb(116, 86, 70)), ("leather", "leather", LEATHER), ("leatherdark", "leather", LEATHER_DARK), ("apron", "leather", APRON),
            ("hair", "plait", HAIR), ("hairpale", "plait", HAIR_PALE), ("timber", "wood", TIMBER), ("slag", "stone", rgb(48, 42, 40)), ("coal", "coal", rgb(30, 24, 22)),
            ("ember", "coal", rgb(52, 22, 12)), ("hot", "coal", rgb(90, 34, 16))):
        c.material(name, surface_, colour)

    torso(c)
    lower(c)
    lamp(c)
    head(c)
    braid(c, "BraidL", 1)
    braid(c, "BraidR", -1)
    arm(c, 1)
    arm(c, -1)
    leg(c, 1)           # the right leg is its mirror
    aprons(c)
    furnace(c)
    mouths(c)
    hammer(c)

    grip, d, r_el, r_wr = carry()
    c.joint("Root", "HumanoidRootPart", "LowerTorso", ROOT_AT)
    c.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    c.joint("Neck", "UpperTorso", "Head", NECK)
    for side, sh, el, wr, sx in (("Right", R_SH, r_el, r_wr, -1), ("Left", L_SH, L_EL, L_WR, 1)):
        c.joint(side + "Shoulder", "UpperTorso", side + "UpperArm", sh)
        c.joint(side + "Elbow", side + "UpperArm", side + "LowerArm", el)
        c.joint(side + "Wrist", side + "LowerArm", side + "Hand", wr)
        c.joint(side + "Hip", "LowerTorso", side + "UpperLeg", (HIP.x * sx, HIP.y, HIP.z))
        c.joint(side + "Knee", side + "UpperLeg", side + "LowerLeg", (KNEE.x * sx, KNEE.y, KNEE.z))
        c.joint(side + "Ankle", side + "LowerLeg", side + "Foot", (ANKLE.x * sx, ANKLE.y, ANKLE.z))
    c.joint("RightGrip", "RightHand", "Hammer", grip)
    c.joint("HammerHot", "Hammer", "HammerHot", hammer_frame()[4])
    c.joint("BraidL", "Head", "BraidL", braid_path(1)[0])
    c.joint("BraidR", "Head", "BraidR", braid_path(-1)[0])
    c.joint("ApronFront", "LowerTorso", "ApronFront", (0, -1.0, 2.62))
    c.joint("ApronBack", "LowerTorso", "ApronBack", (0, .86, 2.34))
    c.joint("ApronFront2", "ApronFront", "ApronFront2", apron_joint("ApronFront2"))
    c.joint("ApronFront3", "ApronFront2", "ApronFront3", apron_joint("ApronFront3"))
    c.joint("ApronBack2", "ApronBack", "ApronBack2", apron_joint("ApronBack2"))
    c.joint("Lamp", "LowerTorso", "Lamp", LAMP_AT)
    c.joint("Boiler", "UpperTorso", "Boiler", BOILER_AT)
    c.joint("ChimneyL", "Boiler", "ChimneyL", (.52, 1.66, 5.10))
    c.joint("ChimneyR", "Boiler", "ChimneyR", (-.52, 1.66, 5.10))
    c.joint("Bellows", "Boiler", "Bellows", (1.0, 1.55, 3.86))
    c.joint("Door", "Boiler", "Door", (.70, DOOR_Y + .20, 2.80))
    c.mirrors = {"RightUpperLeg": "LeftUpperLeg", "RightLowerLeg": "LeftLowerLeg", "RightFoot": "LeftFoot"}

    c.blend = [("LowerTorso", "UpperTorso", .15)]
    c.flow = flow
    c.paint = paint
    return c


def flow(P, part, mat):
    d = (0, .05, -1.0)
    if mat in ("boiler", "iron", "plate", "mask", "hammerhead", "edge"):
        d = (.7, .2, -.6)
    return np.tile(np.array(d, float), (len(P), 1))


# ---------------------------------------------------------------- what the years did to her

def paint(c):
    x, y, z, N, P = c.x, c.y, c.z, c.N, c.P
    n1 = c.noise(P, 1.3, 31, 4)
    n2 = c.noise(P, 4.0, 5, 3)
    n3 = c.noise(P, 11.0, 13, 2)
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    metal = c.mat("boiler", "iron", "plate", "edge", "rivet", "mask", "hammerhead")
    # soot lies thick and matt where nothing rubs it; on the edges the iron still shows
    soot = ramp(n1 + (n2 - .5) * .6, .44, .66) * metal
    lay(rgb(20, 18, 18), soot * .8, metal & ~c.mat("edge", "rivet"))
    c.rough[metal] = (c.rough + soot * .28 + (n3 - .5) * .2)[metal]
    c.metal[metal] = (c.metal - soot * .45)[metal]
    # rust runs down from the seams of the furnace
    streak = c.noise(P * np.array((3.4, 3.4, .45)), 1.0, 8, 3)
    rust = ramp(streak, .56, .72) * ramp(n2, .30, .60)
    furnace_ = c.on("Boiler", "ChimneyL", "ChimneyR") & c.mat("boiler", "plate", "iron")
    lay(rgb(104, 58, 36), rust * .75, furnace_)
    c.rough[furnace_ & (rust > .4)] = .8
    c.metal[furnace_ & (rust > .4)] = .25
    # heat tint round the fire mouth: straw and ash on black
    heat = ramp(-np.hypot(x, z - 2.8), -1.55, -.75) * (y > 2.05) * c.on("Boiler", "Door")
    lay(rgb(96, 62, 46), heat * ramp(n2, .35, .65) * .8, metal)
    lay(rgb(122, 112, 102), heat * ramp(n3, .58, .70) * .6, metal)
    # chimney mouths are caked
    lay(rgb(12, 11, 11), ramp(z, 6.6, 7.4) * .85, c.on("ChimneyL"))
    lay(rgb(12, 11, 11), ramp(-x, 1.25, 1.75) * .85, c.on("ChimneyR"))
    lay(rgb(130, 122, 110), ramp(n2 + n3 * .4, .86, .98) * .5 * ramp(z, 5.6, 7.0), c.on("ChimneyL", "ChimneyR"))

    # worn bright where hands and blows have been
    worn = ramp(-c.ao, -.98, -.80) * ramp(n3, .52, .68)
    lay(rgb(160, 148, 128), ramp(n2, .36, .58) * .75, c.mat("edge"))
    rim = c.mat("edge")
    c.metal[rim] = .8
    c.rough[rim] = .42
    lay(rgb(150, 138, 118), worn * .35, c.mat("plate", "mask"))
    face_ = c.mat("mask")
    c.rough[face_] = (.66 + (n3 - .5) * .25)[face_]
    c.metal[face_] = .55
    lay(rgb(34, 30, 28), ramp(n1 + (n2 - .5) * .5 + .28 * ramp(-z, -5.0, -4.3), .50, .72) * .8, face_)
    lay(rgb(92, 54, 34), ramp(c.noise(P * np.array((4.0, 4.0, .6)), 1.0, 23, 3), .60, .72) * .55, face_)

    # the mask: soot fanned up from the slit, one long old cut across it
    mask = c.mat("mask") & c.on("Head")
    fan = ramp(z, 5.30, 5.36) * ramp(-z, -5.75, -5.40) * ramp(n2 + np.sin(np.abs(x) * 26) * .12, .36, .62)
    lay(rgb(22, 19, 18), fan * .85, mask)
    lay(rgb(28, 24, 22), ramp(-z, -5.12, -4.96) * ramp(z, 4.82, 5.06) * ramp(n1, .4, .6) * .7, mask)
    # two tracks run down from the slit, one under each eye
    for sx, seed in ((.25, 3), (-.27, 9)):
        wob = .035 * (c.noise(P, 5.0, seed, 2) - .5) * 4
        tr = ramp(-np.abs(x - sx - wob), -.055, -.012) * ramp(z, 4.55, 4.80) * (z < 5.12) * (y < -.6)
        lay(rgb(168, 160, 146), tr * .55, mask)
    cut = ramp(-np.abs((z - 5.55) + (x - .1) * .62), -.040, -.008) * (y < -.6) * ramp(x, -.55, -.35) * ramp(-x, -.45, -.30)
    lay(rgb(150, 140, 126), cut * .6, mask)
    # tally marks cut into the hammer: fives, the last one unfinished
    grip, d, h, s, mid = hammer_frame()
    Q = P - np.array(mid)
    a, b, q = Q @ np.array(h), Q @ np.array(s), Q @ np.array(d)
    iron_head = c.on("Hammer") & c.mat("hammerhead")
    for face, u, v in ((b > .42, a, q), (np.abs(q) > .42, a, b)):
        mark = np.zeros(len(P))
        for group, (cu, cv, count) in enumerate(((-.90, .18, 5), (-.90, -.24, 5), (.92, .20, 5), (.92, -.22, 3))):
            for k in range(min(count, 4)):
                mark = np.maximum(mark, ramp(-np.abs(u - (cu - .18 + .12 * k + (v - cv) * .10)), -.024, -.010) * ramp(-np.abs(v - cv), -.19, -.15))
            if count == 5:
                mark = np.maximum(mark, ramp(-np.abs((v - cv) - (u - cu) * .55), -.024, -.010) * ramp(-np.abs(u - cu), -.27, -.23))
        lay(rgb(158, 144, 124), mark * (.35 + .6 * ramp(n2, .35, .6)), iron_head & face)
        c.metal[iron_head & face & (mark > .5)] = .9
        c.rough[iron_head & face & (mark > .5)] = .35
    struck = iron_head & ((a > 1.30) | (a < -1.17))
    lay(rgb(150, 142, 130), ramp(n2, .35, .65) * .7, struck)
    c.rough[struck] = .35

    wood = c.mat("timber")
    grain = c.noise(P * np.array((7.0, 1.2, 7.0)), 1.0, 44, 2)
    lay(rgb(46, 32, 22), ramp(grain, .50, .68) * .75, wood)
    lay(rgb(30, 24, 20), ramp(n1, .50, .70) * .6, wood)

    # the apron: black with burns from the hem up, holes with scorched rims, sweat-dark at the waist
    apron = c.mat("apron")
    hide_ = c.noise(P * np.array((2.2, 2.2, 1.1)), 1.0, 61, 3)
    lay(rgb(72, 52, 38), ramp(hide_, .44, .62) * .8, apron)
    crease = c.noise(P * np.array((1.2, 1.2, 4.5)) + np.stack([0 * x, 0 * x, .25 * np.abs(x) * 4.5], 1) / 4.5, 1.0, 67, 2)
    lay(rgb(52, 36, 26), ramp(-np.abs(crease - .5), -.06, -.01) * .55, apron)
    lay(rgb(164, 130, 96), ramp(-np.abs(crease - .43), -.05, -.01) * ramp(n2, .4, .6) * .4, apron)
    sweat = ramp(-np.abs(z - 2.75), -.55, -.1) * ramp(n1, .35, .6)
    lay(rgb(56, 40, 30), sweat * .7, apron)
    lay(rgb(150, 116, 84), ramp(-c.ao, -.97, -.85) * ramp(n3, .45, .65) * .4, apron)
    char = .62 * ramp(-z, -1.9, -.65) + .55 * n1 + .25 * n2 + .30 * ramp(-np.hypot(x - .45, z - 2.1), -.5, -.1)
    scorch = ramp(char, .70, .86)
    burn = ramp(char, .84, .92)
    lay(rgb(58, 30, 16), scorch * .85, apron)
    lay(rgb(14, 11, 10), burn * .96, apron)
    lay(rgb(104, 96, 88), ramp(n3, .68, .78) * burn * .45, apron)
    c.rough[apron] = (.62 + .3 * burn + (n2 - .5) * .25)[apron]
    spark = ramp(c.noise(P, 8.0, 71, 2), .71, .77)
    lay(rgb(20, 14, 10), spark * .85, apron | c.mat("leather", "shirt"))

    skin = c.mat("skin")
    lay(rgb(34, 28, 26), ramp(n1 + (n2 - .5) * .5, .42, .66) * .75, skin)
    lay(rgb(160, 104, 88), ramp(n2, .60, .72) * .6, skin)
    cloth_ = c.mat("shirt", "trouser", "rag")
    lay(rgb(22, 19, 18), ramp(n1, .44, .66) * .7, cloth_)
    weave = c.noise(P * np.array((13.0, 13.0, 3.5)), 1.0, 3, 1)
    c.colour[cloth_] *= (.86 + .28 * weave)[cloth_][:, None]

    hair = c.mat("hair", "hairpale")
    # soot in the plaits, more at the ends
    lay(rgb(44, 40, 38), ramp(n1 + (3.9 - z) * .25, .50, .78) * .75, hair)

    brass = c.mat("brass")
    lay(rgb(58, 44, 30), ramp(n1 + (.85 - c.ao) * .8, .46, .66) * .85, brass)
    lay(rgb(62, 92, 76), ramp(n2, .62, .74) * .5, brass)
    c.rough[brass] = (.45 + (n2 - .5) * .3)[brass]

    slag = c.mat("slag")
    lay(rgb(100, 60, 40), ramp(n2, .55, .70) * .7, slag)
    lay(rgb(92, 86, 80), ramp(n3, .62, .74) * .6, slag)

    # the fire: deep orange in the cracks between black coals, never white
    fire = np.array((1.0, .30, .035))
    cracks = ramp(-np.abs(c.noise(P, 6.5, 91, 3) - .5), -.16, -.02)
    coal = c.mat("coal")
    c.glow[coal] = (fire * (.08 + .80 * cracks)[:, None])[coal]
    lay(rgb(120, 46, 14), cracks * .8, coal)
    ember = c.mat("ember")
    wisp = c.noise(P * np.array((2.0, 2.0, 3.5)), 1.0, 53, 3)
    level = .30 + .75 * ramp(wisp, .35, .70)
    level = np.where(c.on("ChimneyL", "ChimneyR"), level * .45, level)
    c.glow[ember] = (fire * level[:, None])[ember]
    hot = c.mat("hot")
    grip, d, h, s, mid = hammer_frame()
    along = (P - np.array(mid)) @ np.array(h)
    heat = np.where(along > 0, ramp(along, .70, 1.34), ramp(-along, .66, 1.22))
    c.colour[hot] = (np.array(IRON) * (1 - heat[:, None]) + np.array(rgb(150, 62, 26)) * heat[:, None])[hot]
    c.glow[hot] = (np.array((1.0, .24, .025)) * (heat * (.34 + .02 * n2))[:, None])[hot]
    c.rough[hot], c.metal[hot] = .55, .6
    # its light catches the iron just round it
    spill = ramp(-np.hypot(np.hypot(x, z - 2.8), y - 2.36), -.95, -.35) * c.on("Boiler", "Door") * (~(coal | ember))
    c.glow[:] = c.glow + fire * (spill * .10)[:, None]
    # the hips and the apron's edges catch the two draught mouths
    near = np.sqrt((np.abs(x) - MOUTH[0]) ** 2 + (y - MOUTH[1] + .1) ** 2 + (z - MOUTH[2]) ** 2)
    lit = ramp(-near, -1.05, -.20) * (~(coal | ember))
    c.glow[:] = c.glow + np.array((1.0, .34, .05)) * (lit * .20)[:, None]
    # the fire lights her from behind and below: a warm edge down the sides of the mask and over the shoulders
    side = ramp(np.abs(x), .44, .66) * c.on("Head") * c.mat("mask", "edge", "plate")
    brow = c.mat("edge") & c.on("Head")
    shoulder = ramp(np.abs(x), 1.55, 2.05) * ramp(z, 3.80, 4.30) * c.on("RightUpperArm", "LeftUpperArm", "UpperTorso") * c.mat("plate", "edge", "leather", "iron", "rivet")
    rim_ = np.clip(side + brow * .6 + shoulder * ramp(-c.ao, -1.0, -.86), 0, 1) * (.55 + .45 * ramp(n2, .35, .6))
    lay(rgb(176, 112, 70), rim_ * .55)
    c.glow[:] = c.glow + np.array((1.0, .42, .12)) * (rim_ * .14)[:, None]


# ---------------------------------------------------------------- poses
# skeleton space: x her right, y up, z back. grip: where the right hand holds, point: towards the head of the hammer,
# edge: the face that strikes.


def both(s=1.25, pole=(-1, -.5, .2)):
    return dict(on=s, pole=pole)


def free(x, y, z, along=(0, -1, -.1), pole=(-1, -.3, .5)):
    return dict(wrist=(x, y, z), along=along, pole=pole)


def wide(a=.0):
    return dict(rfoot=dict(x=.30 + a, z=.45, yaw=-22), lfoot=dict(x=-.25 - a, z=-.55, yaw=14))


POSES = {
    "standing": {},
    "walk, dragging": dict(hips=(.22, -.20, 0), root=(9, 9, -6), waist=(7, -12, -3), neck=(-10, 2, 6), rfoot=dict(z=1.05, heel=32, lift=.18), lfoot=dict(z=-1.05, heel=-12),
                           rhand=dict(grip=(2.35, 1.80, .35), point=(.30, -.34, -.89), edge=(.95, 0, .32), pole=(.8, -.2, .5)), lhand=free(-2.05, 2.30, .25)),
    "anvil drop: up, held": dict(hips=(0, -.35, .1), root=(-4, 0, 0), waist=(-12, 0, 0), neck=(6, 0, 0), **wide(),
                                 rhand=dict(grip=(.34, 6.15, -.55), point=(.02, .93, .37), edge=(0, .37, -.93), pole=(1, 0, -.2)), lhand=both(1.1, (-1, 0, -.2))),
    "anvil drop: the fall": dict(hips=(0, -.82, -.55), root=(20, 0, 0), waist=(30, 0, 0), neck=(-30, 0, 0), **wide(.05),
                                 rhand=dict(grip=(.30, 2.20, -2.35), point=(.02, -.34, -.94), edge=(0, -.94, .34), pole=(1, .1, .2)), lhand=both(1.1, (-1, .1, .2))),
    "two beats: she taps": dict(hips=(0, -.30, 0), root=(6, 12, 0), waist=(10, 8, 0), neck=(8, -12, 0), **wide(-.1),
                                rhand=dict(grip=(1.35, 3.10, -1.45), point=(-.55, -.52, -.65), edge=(-.3, -.85, .3), pole=(1, -.3, .3)), lhand=free(-1.65, 2.85, -.75, (.2, -.6, -.7))),
    "two beats: first, wound": dict(hips=(.15, -.55, .1), root=(5, -40, 0), waist=(4, -30, 0), neck=(0, 58, 0), **wide(),
                                    rhand=dict(grip=(1.65, 3.55, .65), point=(.60, .22, .77), edge=(.79, 0, -.61), pole=(.8, -.6, .2)), lhand=both(1.0, (-1, -1, -.4))),
    "two beats: across": dict(hips=(-.1, -.45, -.3), root=(5, 26, 0), waist=(6, 28, 0), neck=(-4, -46, 0), **wide(),
                              rhand=dict(grip=(-1.05, 3.45, -1.60), point=(-.98, .06, -.20), edge=(-.20, 0, .98), pole=(1, -.6, .1)), lhand=both(1.0, (-1, -.5, .3))),
    "bellows rush: the roar": dict(hips=(0, -.55, .35), root=(-6, -18, 0), waist=(-10, -14, 0), neck=(16, 30, 0), ChimneyL=(3, 0, -4), ChimneyR=(3, 0, 5), Bellows=(0, 0, 0), **wide(),
                                   rhand=dict(grip=(2.35, 2.35, .65), point=(.30, -.40, .87), edge=(.94, .1, -.3), pole=(.8, -.2, .6)), lhand=free(-2.35, 2.90, -.35, (-.4, -.6, -.6))),
    "bellows rush: shoulder": dict(hips=(0, -.75, -.75), root=(18, -28, 0), waist=(20, -22, 0), neck=(-28, 44, 0), rfoot=dict(z=1.20, x=.15, heel=40, yaw=-34), lfoot=dict(z=-1.05, x=-.1, yaw=4),
                                   rhand=dict(grip=(2.15, 2.45, 1.05), point=(.35, -.22, .91), edge=(.93, 0, -.36), pole=(.8, .1, .5)), lhand=free(-1.35, 2.75, -.95, (.7, -.5, -.3), (-1, .2, -.2))),
    "ring the floor: the drag": dict(hips=(.1, -.62, .1), root=(10, -34, 4), waist=(14, -22, 4), neck=(-8, 48, -4), **wide(.08),
                                     rhand=dict(grip=(1.85, 2.05, .95), point=(.40, -.27, .88), edge=(.91, 0, -.41), pole=(.8, .2, .2)), lhand=both(.9, (-1, -.6, -.2))),
    "ring the floor: the blow": dict(hips=(0, -1.12, -.15), root=(20, 4, 0), waist=(28, 4, 0), neck=(-32, -6, 0), **wide(.22),
                                     rhand=dict(grip=(.55, 1.95, -2.05), point=(0, -.34, -.94), edge=(0, -.94, .34), pole=(1, .2, .2)), lhand=both(1.0, (-1, .2, .2))),
    "coal toss: the scoop": dict(hips=(-.1, -.72, .1), root=(10, 28, -6), waist=(14, 36, -8), neck=(-4, -48, 6), Door=(0, -104, 0), **wide(),
                                 rhand=dict(grip=(2.30, 1.85, -.75), point=(.35, -.30, -.89), edge=(.93, 0, .36), pole=(1, -.2, .5)), lhand=free(-.95, 2.35, 1.55, (.5, -.2, .85), (-1, .3, -.2))),
    "coal toss: the arc": dict(hips=(.1, -.5, -.35), root=(8, -26, 0), waist=(10, -28, 0), neck=(-6, 46, 0), Door=(0, -104, 0), **wide(),
                               rhand=dict(grip=(2.35, 2.20, .35), point=(.45, -.40, .80), edge=(.87, 0, -.49), pole=(.8, -.2, .5)), lhand=free(-2.55, 4.05, -1.75, (-.45, .35, -.82), (-.6, -1, .1))),
    "vent: she shakes": dict(hips=(0, -1.0, -.20), root=(24, 0, 0), waist=(30, 0, 0), neck=(-10, 0, 0), Door=(0, -112, 0), ChimneyL=(0, 0, -7), ChimneyR=(0, 0, 8), Bellows=(0, 0, 8), **wide(.2),
                             rhand=dict(grip=(1.75, 1.55, -1.95), point=(.30, -.30, -.91), edge=(.95, 0, .32), pole=(1, .4, .2)), lhand=free(-1.55, 1.05, -1.75, (0, -1, -.1), (-1, .3, .2))),
    "overheated (long opening)": dict(hips=(0, -.95, .35), root=(5, -6, 0), waist=(15, -4, 5), neck=(28, 10, 10), Door=(0, -112, 0), ChimneyL=(0, 0, -5), ChimneyR=(0, 0, 6),
                                      rfoot=dict(z=-.55, x=.45, yaw=-22), lfoot=dict(knee=(-1.02, .50, -.55), ankle=(-1.02, 1.30, .60), foot=(56, 0, 0)),
                                      rhand=dict(grip=(.40, 3.95, -2.15), point=(0, -1, -.12), edge=(1, 0, 0), pole=(1, -.5, .2)), lhand=both(-.62, (-1, -.5, .2))),
    "dead: the fire goes out": dict(hips=(0, -1.45, .55), root=(-6, 0, 3), waist=(8, 0, -9), neck=(46, -14, -12), Door=(0, -118, 0), ChimneyL=(0, 0, -9), ChimneyR=(10, 0, 12),
                                    rfoot=dict(knee=(1.15, .55, -1.25), ankle=(1.10, 1.05, .05), foot=(62, 0, 0)), lfoot=dict(knee=(-1.15, .55, -1.25), ankle=(-1.10, 1.05, .05), foot=(62, 0, 0)),
                                    rhand=dict(grip=(2.45, .80, -.55), point=(.55, -.02, -.84), edge=(.84, 0, .55), pole=(1, .2, .5)), lhand=free(-2.05, .60, -.55, (-.3, -1, -.3), (-1, .2, .3))),
}

PHASE2 = ("ring the floor: the drag", "ring the floor: the blow", "coal toss: the scoop", "coal toss: the arc", "vent: she shakes", "overheated (long opening)")

# (title, look at, turn, down, how much fits)
CLOSE = (("mask and braids", (0, -.6, 4.75), 0, 0, 2.7), ("mask, from her right", (-.1, -.6, 4.95), -48, 4, 2.3), ("chest, apron, lamp", (.2, -.6, 2.9), 20, 6, 4.6),
         ("the furnace from behind", (0, 1.8, 4.0), 158, 8, 5.4), ("furnace and bellows", (.6, 1.6, 3.9), 108, 6, 5.0), ("fist and haft", (-2.24, -.3, 1.8), -68, 14, 2.4),
         ("hammer head", tuple(carry()[0] + carry()[1] * 3.3), -40, 34, 3.6), ("boots and hem", (0, -.4, .9), 24, 10, 3.6), ("play camera", (0, 0, 3.3), 26, 22, 10.5))


# ---------------------------------------------------------------- the sheets

def solver(card):
    import pose_biped
    with open(os.path.join(HERE, "work", "hesta.points.json")) as f:
        points = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    grip, d, h, s, mid = hammer_frame()
    return pose_biped.Biped(joints, points, weapon=dict(grip=tuple(grip), point=tuple(d), edge=tuple(h)),
                            cloth=dict(front="ApronFront", back="ApronBack"), hang=("Lamp",))


def matrices(rig, pose):
    import pose_biped
    R = pose_biped.R
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    turns = rig.solve(pose)
    for _ in range(30):
        if rig.lowest(turns, ["Hammer"]) > -.08:
            break
        hold = dict(pose.get("rhand") or dict(grip=rig.weapon["grip"], point=rig.weapon["point"], edge=rig.weapon["edge"]))
        aim_ = hold["point"]
        hold["point"] = (aim_[0], aim_[1] + .05, aim_[2])
        pose = dict(pose, rhand=hold)
        turns = rig.solve(pose)
    # the plaits are heavy: they fall away from the chest when she bends, and lie on it when she leans back
    for joint in ("BraidL", "BraidR"):
        parent = rig.parts(turns)["Head"].rot()
        down = parent.turn((0, -1, 0))
        if down[2] > .02:
            hung = parent.inv().quat()
            if hung[3] < 0:
                hung = tuple(-q for q in hung)
            turns[joint] = R.from_quat(R.slerp((0, 0, 0, 1), hung, .9))
    clips_hesta.drape(rig, turns, pose.get("lie"))
    out = {}
    for part, cf in rig.parts(turns).items():
        m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
        out[part] = swap @ m @ swap.inverted()
    return out


def cover():
    """How deep each pivot lies in a closed piece of both neighbours, measured before buried faces are left out."""
    c = creature()

    def depth(part, q):
        best = -9.0
        for piece in c.parts[part]:
            if "field" in piece:
                best = max(best, -float(piece["field"].value(np.array([q], float))[0]))
                continue
            v, f = piece["shape"]
            tree = BVHTree.FromPolygons(v, f)
            near, _, _, far = tree.find_nearest(Vector(q))
            hits, at_ = 0, Vector(q)
            way = Vector((.31, .17, .93)).normalized()
            while True:
                at_ = tree.ray_cast(at_, way)[0]
                if at_ is None:
                    break
                hits, at_ = hits + 1, at_ + way * 1e-4
            best = max(best, far if hits % 2 else -far)
        return best
    skip = ("HammerHot", "Braid", "Apron", "Lamp", "Chimney", "Bellows", "Door", "Boiler", "Root")
    out = [(name, min(depth(parent, pivot), depth(child, pivot))) for name, parent, child, pivot in c.joints if not name.startswith(skip) and child in c.parts and parent in c.parts]
    print("mob joint cover by piece, studs: " + ", ".join(f"{n} {d:.2f}" for n, d in out if "Right" not in n or "Grip" in n))
    thin = [n for n, d in out if d < .08]
    if thin:
        print("!! joints with too little cover: " + ", ".join(thin))


def glow(strength):
    import bpy
    for m in bpy.data.materials:
        if m.use_nodes:
            for node in m.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED" and node.inputs["Emission Color"].is_linked:
                    node.inputs["Emission Strength"].default_value = strength


def pose_sheet(stage, body, mats, name, tag):
    import bpy

    import look
    stage.studio(False)
    man = stage.block_player()
    views = {"coal toss: the scoop": 118, "coal toss: the arc": 24, "vent: she shakes": 122, "overheated (long opening)": 60, "bellows rush: the roar": 58,
             "anvil drop: the fall": 66, "ring the floor: the drag": -42, "two beats: first, wound": 30, "two beats: across": 8, "dead: the fire goes out": 38, "bellows rush: shoulder": 68, "walk, dragging": 70}
    rows, row = [], []
    for pose, m in mats.items():
        for o in body:
            o.matrix_world = m[o.name]
            o.hide_render = o.name == "HammerHot" and pose not in PHASE2
        glow(0.0 if pose.startswith("dead") else 2.6 if pose.startswith(("bellows", "vent", "overheated")) else 1.8)
        bpy.context.view_layer.update()
        shown = [o for o in body if not o.hide_render]
        pts = stage.corners(shown)
        for o in shown:
            low = float(stage.corners([o])[:, 2].min())
            if low < -.15:
                print(f"!! pose {pose}: {o.name} {low:.2f} under the floor")
        turn = views.get(pose, 46)
        stage.stand(man, stage.beside(pts, turn), turn)
        stage.frame(np.concatenate([pts, stage.man_points(man)]), turn, 11, 900, 860)
        row.append(stage.titled(look.shoot(900, 860), pose + (", phase 2" if pose in PHASE2 else "")))
        if len(row) == 4:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    for o in body:
        o.hide_render = False
    stage.save([[stage.caption(f"{name}: posed test frames", 900 * len(rows[0]), 60)]] + rows, tag)


def alternatives(stage):
    """The three silhouettes side by side, black, large and at play size."""
    global VARIANT
    import bpy

    import look
    import pbr
    rows_big, rows_small = [], []
    for v, label in (("A", "A: uneven stacks, hammer head on the floor"), ("B", "B: twin horns, hammer over the shoulder"), ("C", "C: straight pipes, hammer stood like a post")):
        VARIANT = v
        bpy.ops.wm.read_factory_settings(use_empty=True)
        c = creature()
        body = [pbr.build_part(c, part, pieces)[0] for part, pieces in c.parts.items() if part != "HammerHot"]
        for right, left in c.mirrors.items():
            body.append(pbr.mirror_object(bpy.context.scene.objects[left], right))
        stage.studio(False)
        man = stage.block_player()
        black = look.plain("black", (0, 0, 0), False)
        black.node_tree.nodes.clear()
        out = black.node_tree.nodes.new("ShaderNodeOutputMaterial")
        emit = black.node_tree.nodes.new("ShaderNodeEmission")
        emit.inputs[0].default_value = (0, 0, 0, 1)
        black.node_tree.links.new(emit.outputs[0], out.inputs["Surface"])
        for o in body + [man]:
            o.data.materials.clear()
            o.data.materials.append(black)
        bpy.context.scene.objects["ground"].hide_render = True
        bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value, bg.inputs[1].default_value = (0.75, 0.73, 0.68, 1), 1.0
        pts = stage.corners(body)
        big, small = [], []
        for turn in (0, 40, 90, 180):
            stage.stand(man, stage.beside(pts, turn, 1 if turn in (0, 180) else -1), turn)
            allp = np.concatenate([pts, stage.man_points(man)])
            stage.frame(allp, turn, 8, 640, 640)
            big.append(look.shoot(640, 640))
            cam = stage.frame(allp, turn, 12, 640, 200)
            cam.data.sensor_fit = "HORIZONTAL"
            cam.data.ortho_scale = 640 / (64 / 5.0)
            small.append(look.shoot(640, 200))
        rows_big.append([stage.titled(np.concatenate(big, 1), label)])
        rows_small.append([stage.titled(np.concatenate(small, 1), label + ", play size")])
    VARIANT = "A"
    stage.save(rows_big + rows_small, "hesta_alternatives")


def film(stage, body, wanted=None):
    """Twelve frames of every clip, from her right side and from the front, as clips_hesta.py --film left them."""
    import bpy

    import look
    with open(os.path.join(stage.OUT, "..", "hesta", "frames.json")) as f:
        clips = json.load(f)
    stage.studio(False)
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    folder = os.path.join(stage.REVIEW, "hesta_clips")
    os.makedirs(folder, exist_ok=True)
    bpy.context.scene.eevee.taa_render_samples = 8
    for name, shots in clips.items():
        if wanted and name not in wanted:
            continue
        hot = name in ("attack_anvil2", "attack_beats3")
        for o in body:
            o.hide_render = o.name == "HammerHot" and not (hot or name == "roar")
        glow(0.0 if name == "death" else 2.2)
        mats = []
        for shot in shots:
            row = {}
            for part, (x, y, z, q) in shot["parts"].items():
                m = Matrix(((x[0], y[0], z[0], q[0]), (x[1], y[1], z[1], q[1]), (x[2], y[2], z[2], q[2]), (0, 0, 0, 1)))
                row[part] = swap @ m @ swap.inverted()
            mats.append(row)

        def wear(i):
            for o in body:
                o.matrix_world = mats[i][o.name]
                if name == "roar" and o.name == "HammerHot":
                    o.hide_render = shots[i]["t"] < 1.7
                if name == "death":
                    pass
            bpy.context.view_layer.update()
        every = []
        for i in range(len(shots)):
            wear(i)
            every.append(stage.corners([o for o in body if not o.hide_render]))
        every = np.concatenate(every)
        rows = []
        for turn, title in ((-90, "from her right"), (0, "from the front")):
            stage.frame(every, turn, 8, 400, 400, 1.02)
            row = []
            for i, shot in enumerate(shots):
                wear(i)
                row.append(stage.titled(look.shoot(400, 400), f"{shot['t']:.2f} s"))
            rows.append(row[:6])
            rows.append(row[6:])
        stage.save([[stage.caption(f"{name}   rows 1-2 from her right, rows 3-4 from the front", 2400, 50)]] + rows, os.path.join("hesta_clips", name))


def inside(args):
    import bpy

    import stage
    only = args[args.index("--only") + 1].split(",") if "--only" in args else ("sheet", "close", "poses", "phase2")
    if "alts" in only:
        alternatives(stage)
        return
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "hesta", "hesta.blend"))
    with open(os.path.join(stage.OUT, "hesta", "hesta.rig.json")) as f:
        card = json.load(f)
    body = [bpy.context.scene.objects[p] for p in card["parts"]]
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    made = stage.block_player

    def block_player():
        man = made()
        man.scale = (1 / SIZE,) * 3
        return man
    stage.block_player, stage.PLAYER = block_player, stage.PLAYER / SIZE
    name = f"Hesta Koll, {card['tris']} triangles"
    rig = solver(card)
    if "film" in only:
        film(stage, body, args[args.index("--clips") + 1].split(",") if "--clips" in args else None)
        return
    mats = {n: matrices(rig, p) for n, p in POSES.items()}
    cover()

    def wear(pose, hot=False):
        for o in body:
            o.matrix_world = mats[pose][o.name] if pose else Matrix()
            o.hide_render = o.name == "HammerHot" and not hot
        bpy.context.view_layer.update()
        return [o for o in body if not o.hide_render]
    if "sheet" in only:
        glow(1.8)
        stage.sheet(wear("standing"), name + ", at rest", "hesta" + end)
    if "phase2" in only:
        glow(2.2)
        stage.sheet(wear("standing", True), name + ", phase 2: the hammer hot", "hesta_phase2" + end)
    if "close" in only:
        glow(1.8)
        wear(None)
        stage.close_sheet(body, name, "hesta_close" + end)
    if "poses" in only:
        pose_sheet(stage, body, mats, name, "hesta_poses" + end)


if __name__ == "__main__":
    inside(sys.argv[sys.argv.index("--") + 1:])
