"""Aurel, the Tide Steward (docs/combat/CREATURES.md 13): a tall knight in grey pearl plate over a dark arming coat, a
closed helm with a keeled visor and a veil, a coral crown of flat fans grown out of one side, a navy mantle and a long
estoc with a bright edge. His bare head (phase 2) is a second mesh, HeadBurst, for the same neck joint.

    python3 art/mobs/pbr.py aurel                         model, maps, FBX, rig
    python3 art/mobs/pbr.py aurel_seat                    the empty seat
    python3 art/mobs/aurel.py [--round N] [--only sheet,close,poses,phase,hall]     the review sheets

The sheets are made here and not by stage.py alone, because the poses need pose_biped.py and the views are shown in his
guard. Blender space: x his left, -y his front, z up, the floor at 0. His right (sword) is -x; coral and mantle are +x.
The body is drawn at eight heads and then warped (taller, broader at the shoulder, smaller head): numbers below the
constants are of the drawing, poses and the weapon are of the finished size. Every rolled edge is remembered in LINES:
paint and the normal map read the rims and engraved lines back from it."""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BLENDER_SIDE = "--" in sys.argv
if __name__ == "__main__" and not BLENDER_SIDE:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
    sys.exit()

import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import parts_kit as K  # noqa: E402
from pbr import Creature, rgb  # noqa: E402
from shapes import Soft, at, join, lathe, rot, turned  # noqa: E402

PEARL, NAVY, TEAL = rgb(132, 135, 138), rgb(24, 40, 78), rgb(34, 84, 90)
MAIL, LEATHER, STEEL = rgb(50, 55, 62), rgb(46, 35, 30), rgb(112, 118, 126)
COAT, VEIL, ACCENT = rgb(22, 26, 36), rgb(64, 72, 80), rgb(226, 244, 246)
CORAL, EYE = rgb(104, 124, 122), rgb(14, 26, 30)
RIM, GROOVE = rgb(84, 82, 78), rgb(30, 42, 46)
SALT, THREAD = rgb(188, 186, 176), rgb(112, 124, 124)

TALL, SHRINK, OUT_ARM = 1.10, .90, .17
WIDTH = ((0, 1.0), (4.6, 1.0), (5.4, .97), (6.4, 1.05), (7.2, 1.17), (7.8, 1.12), (8.3, 1.0), (20, 1.0))
D_NECK = (0, .06, 7.78)


def widen(z):
    return float(np.interp(z, [a for a, _ in WIDTH], [b for _, b in WIDTH]))


def warp(p, kind):
    """From the drawing to the finished size. kind: torso, arm (moved out whole) or head (shrunk about the neck)."""
    x, y, z = p
    if kind == "head":
        x, y, z = (D_NECK[i] + ((x, y, z)[i] - D_NECK[i]) * SHRINK for i in range(3))
    elif kind == "arm":
        x += math.copysign(OUT_ARM, x)
    else:
        x *= widen(z)
    return (x, y, z * TALL)


ROOT_AT, WAIST, NECK, CROWN_AT = (0, 0, 4.6), (0, 0, 5.38), D_NECK, (.25, .06, 8.82)
SHOULDER, ELBOW, WRIST = (1.0, .04, 7.18), (1.24, .10, 5.72), (1.36, -.02, 4.38)
HIP, KNEE, ANKLE = (.42, 0, 4.52), (.50, -.05, 2.50), (.56, .08, .50)
MANTLE = ((.82, .66, 7.30), (.85, .69, 6.00), (.88, .71, 4.60), (.91, .74, 3.20), (.94, .76, 1.80))
TAB_F, TAB_F2, TAB_B, TAB_B2 = (0, -.50, 5.16), (0, -.57, 3.45), (0, .50, 5.16), (0, .60, 3.55)
GLOW = rgb(50, 140, 118)
GRIP = warp((-1.30, -.02, 4.08), "arm")
POINT = tuple(Vector((0, -.90, -.44)).normalized())
EDGE = tuple(Vector((0, -.44, .90)).normalized())
# the blade: how far along from the grip, half its width, half its thickness
BLADE = ((.38, .185, .080), (.95, .160, .084), (2.0, .122, .074), (3.6, .094, .062), (5.4, .070, .048), (6.45, .046, .030), (6.98, .0, .0))

LINES = []      # (material, points, width, height, kind)


def side_of(p, sx):
    return (p[0] * sx, p[1], p[2])


def line(mat, pts, width, height, kind):
    LINES.append((mat, np.array([tuple(p) for p in pts], float), width, height, kind))


# ---------------------------------------------------------------- surfaces

def plate(fn, us, vs, thick=.07, bead=.028, wrap=False, mat="pearl", edges="tblr", groove=.10, full=False):
    """A closed plate over the surface fn(u, v) -> (point, outward normal). us, vs: how many steps. wrap: u goes all the
    way round. edges: which borders are rolled. Returns (verts, faces) and remembers the rim and an engraved line."""
    def steps(n, lo, hi):
        out = [i / n for i in range(n + 1)]
        if lo:
            out.insert(1, min(.06, out[1] * .5))
        if hi:
            out.insert(-1, max(.94, (out[-2] + 1) / 2))
        return out
    u = [i / us for i in range(us)] if wrap else steps(us, "l" in edges, "r" in edges)
    v = steps(vs, "t" in edges, "b" in edges)
    nu, nv = len(u), len(v)
    outer = []
    for j, b in enumerate(v):
        for i, a in enumerate(u):
            p, n = fn(a, b)
            lift = 0.0
            if ("t" in edges and j == 0) or ("b" in edges and j == nv - 1):
                lift = bead
            if not wrap and (("l" in edges and i == 0) or ("r" in edges and i == nu - 1)):
                lift = bead
            outer.append(p + n * (thick / 2 + lift))
    # the back is never looked at closely: every other column and three rows of it
    cols = list(range(0, nu, 2)) if wrap else sorted(set(list(range(0, nu - 1, 3)) + [nu - 1]))
    rows = sorted({0, nv // 2, nv - 1}) if nv > 3 and not wrap else [0, nv - 1]
    if full:
        cols, rows = list(range(nu)), list(range(nv))
    inner = []
    for j in rows:
        for i in cols:
            p, n = fn(u[i], v[j])
            inner.append(p - n * (thick / 2))
    verts = [tuple(p) for p in outer + inner]
    m, faces = nu * nv, []
    for j in range(nv - 1):
        for i in range(nu if wrap else nu - 1):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            faces.append((a, b, b + nu, a + nu))
    w = len(cols)
    for j in range(len(rows) - 1):
        for i in range(w if wrap else w - 1):
            a, b = m + j * w + i, m + j * w + (i + 1) % w
            faces.append((a + w, b + w, b, a))

    def zipper(out_loop, in_loop, at_out, at_in, closed):
        """Triangles between a fine and a coarse edge. at_out, at_in: how far along each corner is."""
        no, ni = len(out_loop), len(in_loop)
        i = k = 0
        end_o, end_i = (no, ni) if closed else (no - 1, ni - 1)
        while i < end_o or k < end_i:
            next_o = at_out[i + 1] if i < end_o else 9
            next_i = at_in[k + 1] if k < end_i else 9
            if next_o <= next_i:
                faces.append((out_loop[(i + 1) % no], out_loop[i % no], in_loop[k % ni]))
                i += 1
            else:
                faces.append((in_loop[k % ni], in_loop[(k + 1) % ni], out_loop[i % no]))
                k += 1

    def chain(cs, rs, base, width, coarse):
        """The border of a grid, clockwise from the first corner: corners and how far round they are."""
        ids, where = [], []
        nr = len(rs)
        nc = len(cs)
        for i in range(nc - 1):
            ids.append(base + i)
            where.append(cs[i] / (nu - 1))
        for j in range(nr - 1):
            ids.append(base + j * width + nc - 1)
            where.append(1 + rs[j] / (nv - 1))
        for i in range(nc - 1, 0, -1):
            ids.append(base + (nr - 1) * width + i)
            where.append(2 + 1 - cs[i] / (nu - 1))
        for j in range(nr - 1, 0, -1):
            ids.append(base + j * width)
            where.append(3 + 1 - rs[j] / (nv - 1))
        return ids, where + [4]
    if wrap:
        last = len(rows) - 1
        for j_out, j_in, flip in ((0, 0, False), (nv - 1, last, True)):
            o = [j_out * nu + i for i in range(nu)]
            n_ = [m + j_in * w + i for i in range(w)]
            start = len(faces)
            zipper(o, n_, [i / nu for i in range(nu)] + [1], [c / nu for c in cols] + [1], True)
            if flip:
                faces[start:] = [tuple(reversed(f)) for f in faces[start:]]
    else:
        o, ow = chain(list(range(nu)), list(range(nv)), 0, nu, False)
        n_, iw = chain(cols, rows, m, w, True)
        zipper(o, n_, ow, iw, True)

    def border(which, inset):
        out = []
        for k in range(25):
            t = k / 24
            a, b = {"t": (t, inset), "b": (t, 1 - inset), "l": (inset, t), "r": (1 - inset, t)}[which]
            if not wrap and which in "tb":
                a = min(max(a, inset if "l" in edges else 0), 1 - inset if "r" in edges else 1)
            p, n = fn(a, b)
            out.append(p + n * (thick / 2 + (bead if not inset or inset < .06 else 0)))
        return out
    for w in edges:
        if wrap and w in "lr":
            continue
        line(mat, border(w, .02), .034, .012, "rim")
        if groove:
            line(mat, border(w, groove), .016, -.013, "groove")
    return verts, faces


def frame_between(a, b):
    """Local axes of a limb from a (top) to b: side is +x like, fore is -y like."""
    a, b = Vector(a), Vector(b)
    axis = (b - a).normalized()
    fore = Vector((0, -1, 0))
    fore = (fore - axis * fore.dot(axis)).normalized()
    side = Vector((1, 0, 0))
    side = (side - axis * side.dot(axis) - fore * side.dot(fore)).normalized()
    return a, b, side, fore


def table(rows, v):
    """rows: (v, value, value ...), linear between them."""
    for (a, *x), (b, *y) in zip(rows, rows[1:]):
        if v <= b:
            t = min(max((v - a) / (b - a), 0), 1)
            t = t * t * (3 - 2 * t) * .5 + t * .5
            return [p + (q - p) * t for p, q in zip(x, y)]
    return list(rows[-1][1:])


def wrap_fn(a, b, radii, a0, a1, top=None, bottom=None, keel=0.0, shift=None, bulk=1.0):
    """The surface of a plate round a limb. radii: rows of (v, half width, half depth). a0..a1: degrees round it, 0 is
    the front, positive to +x. top, bottom(angle) move the upper and lower edge (in v)."""
    A, B, side, fore = frame_between(a, b)

    def fn(u, v):
        th = math.radians(a0 + (a1 - a0) * u)
        deg = math.degrees(th)
        lo = top(deg) if top else 0.0
        hi = bottom(deg) if bottom else 1.0
        w = lo + (hi - lo) * v
        rx, ry = table(radii, w)
        rx, ry = rx * bulk, ry * bulk
        k = 1 + keel * math.exp(-(math.atan2(math.sin(th), math.cos(th)) / .30) ** 2)
        c = A.lerp(B, w)
        if shift:
            c = c + Vector(shift(w))
        p = c + side * math.sin(th) * rx + fore * math.cos(th) * ry * k
        n = side * math.sin(th) / rx + fore * math.cos(th) / ry
        return p, n.normalized()
    return fn


def capsule(a, b, r1, r2, sides=6, mid=0, end=True):
    """The suit under the plate: round ends, so a joint never opens."""
    A, B = Vector(a), Vector(b)
    d = (B - A).normalized()
    path = [A - d * r1, A - d * r1 * .7, A]
    width = [0, r1 * .72, r1]
    for i in range(1, mid + 1):
        t = i / (mid + 1)
        path.append(A.lerp(B, t))
        width.append((r1 + (r2 - r1) * t) * 1.04)
    path += [B, B + d * r2 * .7, B + d * r2]
    width += [r2, r2 * .72, 0]
    secs = [[(x * w, y * w) for x, y in K.circle(sides)] for w in width]
    secs[0], secs[-1] = [(0, 0)], [(0, 0)]
    return K.loft(path, secs, up=(0, 1, 0) if abs(d.y) < .9 else (0, 0, 1))


def dome(centre, out, up, rx, ry, rz, reach=1.45, spread=180, shift=0.0):
    """A cap of an ellipsoid: out is its pole. rx along out, ry front to back, rz up."""
    C, o, z = Vector(centre), Vector(out).normalized(), Vector(up)
    z = (z - o * z.dot(o)).normalized()
    y = z.cross(o)

    def fn(u, v):
        ph = math.radians(-spread + 2 * spread * u)
        t = .06 + (reach - .06) * v
        d = (math.cos(t), math.sin(t) * math.sin(ph), math.sin(t) * math.cos(ph))
        p = C + o * d[0] * rx + y * d[1] * ry + z * (d[2] * rz + shift * v)
        n = o * d[0] / rx + y * d[1] / ry + z * d[2] / rz
        return p, n.normalized()
    return fn


# ---------------------------------------------------------------- coral

def stem(c, part, pts, radius, sides, steps, thin=.42):
    """A coral stem: knobbed, hardly thinner at the end, closed round."""
    path = [Vector(p) for p in K.curve(pts, steps)]
    widths = [radius * (.76 + thin - thin * i / (steps - 1)) * (1.0 if i % 2 == 0 else 1.22) for i in range(steps)]
    end = (path[-1] - path[-2]).normalized()
    path += [path[-1] + end * widths[-1] * .7, path[-1] + end * widths[-1] * 1.15]
    widths += [widths[-1] * .68, 0]
    c.mesh(part, "coral", K.taper(path, widths, K.circle(sides)), 110)


def branch(c, part, root, way, length, radius, seed, forks=2, sides=5):
    rnd = random.Random(seed)
    r, w = Vector(root), Vector(way).normalized()
    a = w.orthogonal().normalized()
    b = w.cross(a)
    bend = a * rnd.uniform(-.18, .18) + b * rnd.uniform(-.18, .18)
    pts = [r - w * radius, r + w * length * .35 + bend * length * .6, r + w * length * .68 + bend * length * .2, r + w * length + bend * length * .5]
    stem(c, part, pts, radius, sides, 5)
    for i in range(forks):
        t = .32 + .28 * i + rnd.uniform(-.05, .05)
        base = pts[1].lerp(pts[2], (t - .35) / .33) if t > .35 else pts[0].lerp(pts[1], t / .35)
        d = (w * .8 + (a if i % 2 else -a) * .75 + b * rnd.uniform(-.3, .3)).normalized()
        ln = length * rnd.uniform(.28, .42)
        stem(c, part, [base, base + d * ln * .6 + w * ln * .1, base + d * ln * .8 + w * ln * .45], radius * .72, 4, 3)


def barnacle(c, part, place, way, r, sides=5):
    h = r * .9
    cup = lathe([(r, -.02), (r * .62, h), (r * .30, h * .45)], sides)
    m = Vector(way).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    c.mesh(part, "coral", turned(cup, at(*place, m)), 50)


SEAMS = []      # where the coral has broken through, the salt gathers there


def growth(c, part, place, way, size, seed, spikes=3, cups=4):
    rnd = random.Random(seed)
    p, w = Vector(place), Vector(way).normalized()
    a = w.orthogonal().normalized()
    b = w.cross(a)
    SEAMS.append((tuple(p), size))
    for i in range(spikes):
        d = (w + a * rnd.uniform(-.8, .8) + b * rnd.uniform(-.8, .8) + Vector((0, 0, .5))).normalized()
        branch(c, part, p + a * rnd.uniform(-.12, .12) * size + b * rnd.uniform(-.12, .12) * size, d, size * rnd.uniform(.55, 1.0), size * .11, seed * 7 + i, 1, 4)
    for i in range(cups):
        q = p + a * rnd.uniform(-.34, .34) * size + b * rnd.uniform(-.34, .34) * size - w * .02
        barnacle(c, part, tuple(q), w + a * rnd.uniform(-.3, .3), size * rnd.uniform(.08, .15))


# ---------------------------------------------------------------- torso

def plate_buckle(s, t):
    return K.loft([(0, t / 2, 0), (0, -t / 2, 0)], [K.rect(s, s * .8, s * .2), K.rect(s * .7, s * .55, s * .16)])


def torso(c):
    U, L = "UpperTorso", "LowerTorso"
    c.mesh(U, "coat", capsule((0, 0, 5.40), (0, .02, 6.20), .36, .43, 6), 70)
    c.mesh(U, "coat", capsule((0, .02, 6.30), (0, .02, 7.05), .47, .45, 6), 70)
    for sx in (1, -1):
        c.mesh(U, "coat", capsule((0, .05, 7.12), side_of(SHOULDER, sx), .34, .29, 6, 0), 70)
    c.mesh(U, "coat", capsule((0, .06, 7.15), NECK, .30, .19, 6, 0), 70)

    # breast: a globose upper plate and a plackart over its lower half, both keeled
    breast = ((0, .56, .42), (.16, .76, .55), (.40, .80, .60), (.68, .62, .50), (1.0, .47, .41))
    c.mesh(U, "pearl", plate(wrap_fn((0, .02, 7.50), (0, 0, 5.56), breast, -106, 106,
                                     top=lambda d: .07 * math.exp(-(d / 32) ** 2) + .02, bottom=lambda d: .90, keel=.13), 14, 6), 40)
    belly = ((0, .66, .53), (.45, .58, .48), (1.0, .50, .43))
    c.mesh(U, "pearl", plate(wrap_fn((0, 0, 6.42), (0, 0, 5.76), belly, -102, 102,
                                     top=lambda d: .02 + .38 * min(abs(d) / 70, 1) ** .7, bottom=lambda d: 1.0 + .07 * math.exp(-(d / 26) ** 2), keel=.15), 12, 3), 40)
    back = ((0, .52, .42), (.20, .68, .50), (.55, .57, .45), (1.0, .42, .36))
    c.mesh(U, "pearl", plate(wrap_fn((0, .03, 7.48), (0, .01, 5.46), back, 96, 264, top=lambda d: .03), 8, 4), 50)
    # the tide worked into the breast
    fn = wrap_fn((0, .02, 7.50), (0, 0, 5.56), breast, -106, 106, keel=.13)
    for k, v0 in enumerate((.27, .335, .40)):
        pts = []
        for i in range(41):
            u = .20 + .60 * i / 40
            p, n = fn(u, v0 + math.sin(i / 40 * math.pi * 4) * .022 - .045 * abs(u - .5))
            pts.append(p + n * .04)
        line("pearl", pts, .030 - k * .004, -.018, "groove")

    # gorget: three lames, each lower one lying over the one above
    for i, (z0, z1, r0, r1, deep) in enumerate(((8.00, 7.80, .24, .29, 0), (7.86, 7.62, .28, .41, .01), (7.68, 7.36, .37, .62, .03))):
        rows = ((0, r0, r0 * .96 + deep), (1.0, r1, r1 * .80 + deep))
        c.mesh(U, "pearl", plate(wrap_fn((0, .05, z0), (0, .03, z1), rows, -180, 180, bottom=lambda d: 1.0 + .30 * math.exp(-(d / 28) ** 2) * (i == 2), keel=.04 * i),
                                 12, 1, .055, .016, wrap=True, edges="b", groove=0), 40)
    # the clasp that carries the mantle
    for dy, r in ((0, .17), (.06, .09)):
        disc = lathe([(0, -.05), (r, -.04), (r * .8, .03), (0, .06)], 10)
        c.mesh(U, "pearl" if dy else "steel", turned(disc, at(.62, -.42 - dy, 7.30, rot(68, 0, 0))), 40)
    c.mesh(U, "leather", K.strap([(.62, -.45, 7.30), (.72, -.20, 7.66), (.80, .25, 7.62), (.84, .62, 7.36)], .14, .05, 6), 40)
    # backplate straps over the flanks
    for sx in (1, -1):
        for z, r in ((6.45, .66), (5.85, .52)):
            c.mesh(U, "leather", K.strap([(sx * r * .93, -.24, z), (sx * r * 1.03, .02, z), (sx * r * .90, .28, z)], .12, .045, 3), 40)
    growth(c, U, (.62, .12, 6.55), (1, -.2, .2), .34, 41, 1, 3)

    c.mesh(L, "coat", capsule((0, 0, 4.62), WAIST, .42, .35, 8), 70)
    for sx in (1, -1):
        c.mesh(L, "coat", capsule((0, 0, 4.64), side_of(HIP, sx), .36, .31, 8, 0), 70)
    # fauld: three hoops, each lower one outside the one above
    # the arming coat shows between the plackart and the belt
    waist = ((0, .50, .42), (.5, .45, .38), (1.0, .53, .45))
    c.mesh(L, "coat", plate(wrap_fn((0, 0, 5.86), (0, 0, 5.30), waist, -180, 180), 14, 2, .05, 0.0, wrap=True, mat="coat", edges="", groove=0), 60)
    for i, (z0, z1, a, b) in enumerate(((5.24, 4.94, (.50, .42), (.56, .47)), (5.04, 4.74, (.54, .45), (.62, .52)), (4.84, 4.52, (.59, .49), (.68, .55)))):
        rows = ((0, *a), (1.0, *b))
        c.mesh(L, "pearl", plate(wrap_fn((0, 0, z0), (0, 0, z1), rows, -180, 180, keel=.06), 14, 1, .05, .020, wrap=True, edges="b", groove=0), 50)
    belt = ((0, .525, .445), (1.0, .535, .455))
    c.mesh(L, "leather", plate(wrap_fn((0, 0, 5.34), (0, 0, 5.12), belt, -180, 180), 12, 1, .06, .012, wrap=True, mat="leather", edges="", groove=0), 40)
    c.mesh(L, "steel", turned(plate_buckle(.30, .06), at(0, -.53, 5.23)), 40)
    c.mesh(L, "leather", K.strap([(.14, -.535, 5.21), (.30, -.55, 4.95), (.33, -.58, 4.45)], .12, .045, 8), 40)
    c.mesh(L, "steel", turned(lathe([(0, -.08), (.05, -.05), (.045, .05), (0, .08)], 6), at(.335, -.585, 4.40)), 40)
    growth(c, L, (.62, -.16, 4.92), (1, -.4, .1), .36, 52, 1, 2)


def torn(seed, deep, n=64):
    """A ragged edge: how far each place along it hangs lower or higher, with a few deep rents."""
    rnd = random.Random(seed)
    v = [rnd.uniform(-.5, .5) * deep * .5 for _ in range(n)]
    for _ in range(5):
        k = rnd.randrange(2, n - 2)
        v[k] += deep * rnd.uniform(.7, 1.3)
    return lambda u: v[min(int(u * (n - 1) + .5), n - 1)]


def drape(c, part, spans, edge, yy, folds, depth, seed, nu, nv, hem=None, borders=True):
    """One length of a hanging cloth. edge(z) -> (x0, x1), yy(z), depth(z): all of the height, so the lengths meet and
    the folds run through them as gravity would draw them."""
    z0, z1, last = spans
    phase = random.Random(seed).uniform(0, 6)

    def at_(u, v):
        z = z0 + (z1 - z0) * v
        xa, xb = edge(z)
        wave = math.sin(u * folds * math.tau + phase)
        # round backs, sharp troughs, and the edges of a fold drawn a little together
        d = depth(z) * (wave - .28 * math.sin(2 * u * folds * math.tau + 2 * phase))
        x = xa + (xb - xa) * u + math.cos(u * folds * math.tau + phase) * depth(z) * .25
        if last and hem and v > .999:
            z += hem(u)
        return Vector((x, yy(z) + d, z))

    def fn(u, v):
        du = at_(min(u + .008, 1), v) - at_(max(u - .008, 0), v)
        dv = at_(u, min(v + .01, 1)) - at_(u, max(v - .01, 0))
        return at_(u, v), dv.cross(du).normalized()
    c.mesh(part, "cloth", plate(fn, nu, nv, .05, 0.0, mat="cloth", edges="", groove=0, full=True), 115)
    if borders:
        for off in (.026, -.026):
            for e in (.012, .988):
                line("cloth", [at_(e, t / 24) + Vector((0, off, 0)) for t in range(25)], .045, .010, "hem")
            if last:
                line("cloth", [at_(.04 + .92 * t / 40, .72) + Vector((0, off, math.sin(t / 40 * math.pi * 7) * .05)) for t in range(41)], .022, .009, "thread")


def tabard(c):
    for part, z0, z1, last, sign in (("TabardF", 5.24, 3.35, False, -1), ("TabardF2", 3.55, 1.45, True, -1),
                                     ("TabardB", 5.24, 3.40, False, 1), ("TabardB2", 3.62, 1.50, True, 1)):
        front = sign < 0

        def edge(z, front=front):
            w = table(((0, .42 if front else .60), (.35, .30 if front else .44), (1.0, .46 if front else .66)), (5.24 - z) / 3.8)[0]
            return -w, w

        def yy(z, sign=sign):
            return sign * (.50 + .10 * math.sin(min((5.24 - z) / 3.8, 1) * 2.4))
        drape(c, part, (z0, z1, last), edge, yy, 2.0 if front else 2.5, lambda z: .025 + .075 * min((5.24 - z) / 2.6, 1), 3 if front else 9,
              11, 3, torn(31 if front else 37, .30))
    for part, under, p in (("TabardF", "LowerTorso", TAB_F), ("TabardB", "LowerTorso", TAB_B), ("TabardF2", "TabardF", TAB_F2), ("TabardB2", "TabardB", TAB_B2)):
        for q in (part, under):
            c.mesh(q, "coat", capsule((-.16, p[1], p[2]), (.16, p[1], p[2]), .10, .10, 5, 0), 60)


MANTLE_SPANS = (("Mantle1", 7.40, 5.90, False), ("Mantle2", 6.10, 4.50, False), ("Mantle3", 4.70, 3.10, False), ("Mantle4", 3.30, 1.70, False), ("Mantle5", 1.90, .24, True))


def mantle(c):
    def whole(z):
        return table(((0, .26, 1.40, .66), (.07, .14, 1.66, .76), (.35, .08, 1.86, .80), (1.0, -.14, 2.30, .90)), (7.40 - z) / 7.2)

    def depth(z):
        return float(np.interp(7.40 - z, [0, .5, 2.0, 4.5, 7.2], [.03, .09, .18, .22, .14]))
    hem = torn(77, .42)
    for part, z0, z1, last in MANTLE_SPANS:
        drape(c, part, (z0, z1, last), lambda z: tuple(whole(z)[:2]), lambda z: whole(z)[2], 4.5, depth, 21, 16, 2, hem)
    # it rides over the shoulder
    roll = K.horn([(.24, .58, 7.34), (.70, .48, 7.62), (1.18, .48, 7.52), (1.42, .60, 7.16)], .17, .11, 8, 10, .8)
    c.mesh("Mantle1", "cloth", roll, 60)


def gauntlet(s):
    """A closed fist pointing to -y, the wrist at the origin, lighter than the kit's."""
    cuff = turned(lathe([(s * .26, -s * .02), (s * .35, -s * .42), (s * .29, s * .02)], 8), rot(-90))
    palm = K.loft([(0, s * .05, 0), (0, -s * .25, .03 * s), (0, -s * .52, 0)],
                  [K.rect(s * .52, s * .34, s * .09), K.rect(s * .64, s * .42, s * .12), K.rect(s * .60, s * .36, s * .10)])
    out = [cuff, palm]
    for i in range(4):
        x = s * .155 * (i - 1.5)
        out.append(K.loft([(x, -s * .48, s * .10), (x, -s * .70, s * .03), (x, -s * .66, -s * .18), (x, -s * .46, -s * .19)],
                          [[(-s * .068, -s * .06), (s * .068, -s * .06), (s * .05, s * .07), (-s * .05, s * .07)]] * 4, up=(0, 1, 1)))
    out.append(K.loft([(s * .30, -s * .18, -.02), (s * .34, -s * .46, -s * .16), (s * .14, -s * .60, -s * .22)], [K.rect(s * .15, s * .15, s * .045)] * 3))
    return join(*out)


def arm(c, sx, side):
    U, F, H = side + "UpperArm", side + "LowerArm", side + "Hand"
    S, E, W = (Vector(side_of(p, sx)) for p in (SHOULDER, ELBOW, WRIST))
    c.mesh(U, "coat", capsule(S, E, .28, .21, 6), 70)
    # rerebrace round the upper arm, strapped behind
    rows = ((0, .255, .26), (.5, .245, .25), (1.0, .225, .23))
    c.mesh(U, "pearl", plate(wrap_fn(S.lerp(E, .34), S.lerp(E, .86), rows, -165, 165, keel=.06, bulk=1.13), 9, 2, .055, edges="tb"), 50)
    c.mesh(U, "leather", plate(wrap_fn(S.lerp(E, .56), S.lerp(E, .66), ((0, .235, .24), (1, .235, .24)), 140, 220), 3, 1, .04, .008, mat="leather", edges="", groove=0), 40)
    # pauldron: two lames under a cap, each upper one outside the lower
    out = Vector((sx * .80, 0, .60))
    centre = S + Vector((sx * .02, .01, .02))
    for k, (t0, t1, r) in enumerate(((.28, .55, .40), (.15, .38, .46))):
        rows = ((0, r + .05, r + .12), (1.0, r + .01, r + .08))
        fn = wrap_fn(S.lerp(E, t0), S.lerp(E, t1), rows, -20 if sx > 0 else -200, 200 if sx > 0 else 20,
                     bottom=lambda d, s=sx: 1.0 + .22 * math.exp(-((d - 90 * s) / 45) ** 2))
        c.mesh(U, "pearl", plate(fn, 10, 1, .055, .024), 50)
    c.mesh(U, "pearl", plate(dome(centre, out, (0, 0, 1), .56, .63, .53, 1.48, 180), 16, 4, .065, .034, wrap=True, edges="b", groove=.13), 50)
    cap = lathe([(0, -.03), (.10, -.02), (.075, .035), (0, .06)], 8)
    c.mesh(U, "steel", turned(cap, at(*(centre + out.normalized() * .47), out.to_track_quat("Z", "Y").to_matrix().to_4x4())), 40)
    c.mesh(F, "coat", capsule(E, W, .22, .14, 6), 70)
    rows = ((0, .215, .22), (.22, .235, .245), (.75, .17, .18), (1.0, .20, .21))
    c.mesh(F, "pearl", plate(wrap_fn(E.lerp(W, .10), E.lerp(W, .93), rows, -180, 180, bulk=1.16, keel=.10, top=lambda d: .10 * math.exp(-(d / 50) ** 2)), 10, 4, .05, .022, wrap=True, edges="tb"), 50)
    # couter: a cup on the point of the elbow with a fan to the outside
    c.mesh(F, "pearl", plate(dome(E + Vector((0, .04, .02)), (0, 1, -.1), (0, 0, 1), .30, .25, .28, 1.35), 10, 2, .05, .022, wrap=True, edges="b", groove=.16), 50)
    c.mesh(F, "pearl", plate(dome(E + Vector((sx * .14, .02, .0)), (sx, .15, 0), (0, 0, 1), .16, .27, .31, 1.45), 10, 1, .04, .02, wrap=True, edges="b", groove=.2), 50)
    for t in (.36, .76):
        c.mesh(F, "leather", plate(wrap_fn(E.lerp(W, t), E.lerp(W, t + .08), ((0, .21, .22), (1, .20, .21)), 130, 230), 3, 1, .035, .006, mat="leather", edges="", groove=0), 40)

    # hand: a mail ball in the cuff, then a closed gauntlet whose knuckles run front to back
    c.mesh(H, "mail", capsule(W + Vector((0, 0, .02)), W + Vector((sx * .02, 0, -.20)), .13, .12, 6, 0), 70)
    m = at(*(W + Vector((0, 0, .02))), rot(0, 0, 90 * sx) @ rot(90, 0, 0))
    c.mesh(H, "pearl", turned(gauntlet(.66), m), 34)
    c.mesh(H, "mail", capsule((W.x - sx * .06, -.12, GRIP[2]), (W.x - sx * .06, .10, GRIP[2]), .115, .115, 6, 0), 70)


def leg(c, sx, side):
    U, D, F = side + "UpperLeg", side + "LowerLeg", side + "Foot"
    H, N, A = (Vector(side_of(p, sx)) for p in (HIP, KNEE, ANKLE))
    c.mesh(U, "coat", capsule(H, N, .30, .21, 6), 70)
    rows = ((0, .33, .35), (.45, .30, .32), (1.0, .235, .25))
    c.mesh(U, "pearl", plate(wrap_fn(H.lerp(N, .20), H.lerp(N, .90), rows, -150, 150, keel=.08, bulk=1.12), 9, 3, .055, edges="tb"), 50)
    for t in (.36, .68):
        r = .30 - t * .08
        c.mesh(U, "leather", plate(wrap_fn(H.lerp(N, t), H.lerp(N, t + .07), ((0, r, r * 1.05), (1, r, r * 1.05)), 145, 215), 3, 1, .035, .006, mat="leather", edges="", groove=0), 40)
    # tasset: two lames from the fauld down to a point, over the thigh
    out = 14 * sx
    for k, (z0, z1, a, b, point) in enumerate(((4.78, 4.28, (.40, .46), (.43, .49), 0), (4.40, 3.66, (.43, .48), (.37, .45), .24))):
        fn = wrap_fn((H.x + sx * .03, 0, z0), (H.x + sx * .06, -.02, z1), ((0, *a), (1.0, *b)), -52 + out * 2.2, 52 + out * 2.2, keel=.05, bulk=1.07,
                     bottom=lambda d, p=point, o=out: 1.0 + p * math.exp(-((d - o * 2.2) / 26) ** 2))
        c.mesh(U, "pearl", plate(fn, 8, 1 + k, .05, .026), 50)

    c.mesh(D, "coat", capsule(N, A, .21, .15, 6), 70)
    rows = ((0, .235, .25), (.24, .265, .30), (.62, .19, .21), (.88, .155, .18), (1.0, .19, .22))
    greave = wrap_fn(N.lerp(A, .09), N.lerp(A, .97), rows, -180, 180, keel=.16, bulk=1.14, top=lambda d: -.03 * math.exp(-(d / 45) ** 2),
                     shift=lambda w: (0, .06 * math.sin(math.pi * min(w * 1.8, 1)), 0))
    c.mesh(D, "pearl", plate(greave, 11, 5, .05, .022, wrap=True, edges="tb"), 50)
    # poleyn with its wing, and the lame above and below it
    c.mesh(D, "pearl", plate(dome(N + Vector((0, -.07, .02)), (0, -1, .1), (0, 0, 1), .29, .26, .32, 1.38), 10, 2, .055, .026, wrap=True, edges="b", groove=.18), 50)
    c.mesh(D, "pearl", plate(dome(N + Vector((sx * .20, -.02, .02)), (sx, -.1, 0), (0, 0, 1), .13, .24, .29, 1.45), 10, 1, .04, .02, wrap=True, edges="b", groove=.2), 50)
    for z, grow, part in ((.30, .0, 1), (-.34, -.012, 0)):
        p = N + Vector((0, 0, z))
        rows = ((0, .25 + grow, .29 + grow), (1.0, .26 + grow, .30 + grow))
        c.mesh(D, "pearl", plate(wrap_fn(p + Vector((0, 0, .09)), p - Vector((0, 0, .09)), rows, -105, 105, keel=.12), 6, 1, .045, .018, edges="tb", groove=0), 50)
    c.mesh(D, "leather", plate(wrap_fn(N.lerp(A, .30), N.lerp(A, .37), ((0, .265, .30), (1, .26, .29)), 140, 220), 3, 1, .035, .006, mat="leather", edges="", groove=0), 40)

    # sabaton: lames over the foot, the last one drawn to a point
    x = A.x
    c.mesh(F, "mail", capsule(A, (x, A.y, .26), .17, .17, 8, 0), 70)
    c.mesh(F, "leather", K.loft([(x, .40, .07), (x, .02, .07), (x, -.45, .06), (x, -.86, .035)],
                                [K.rect(.34, .12, .04), K.rect(.44, .12, .04), K.rect(.34, .10, .035), K.rect(.05, .05, .012)]), 40)
    for k, (y0, y1, w0, h0, w1, h1) in enumerate(((.38, .05, .20, .30, .235, .42), (.14, -.18, .235, .40, .235, .34), (-.10, -.44, .235, .34, .19, .24), (-.36, -.88, .19, .24, .025, .05))):
        A_, B_ = Vector((x, y0, .10)), Vector((x, y1, .09))

        def fn(u, v, A_=A_, B_=B_, w0=w0, h0=h0, w1=w1, h1=h1):
            th = math.radians(-100 + 200 * u)
            rx, rz = w0 + (w1 - w0) * v, (h0 + (h1 - h0) * v) - .06
            p = A_.lerp(B_, v) + Vector((math.sin(th) * rx, 0, math.cos(th) * rz))
            return p, Vector((math.sin(th) / rx, 0, math.cos(th) / rz)).normalized()
        c.mesh(F, "pearl", plate(fn, 8, 2 if k == 3 else 1, .04, .016, edges="b", groove=0), 50)


def coral_on_limbs(c):
    """One side only: his left."""
    growth(c, "LeftUpperArm", (1.30, .12, 7.55), (.7, .1, .8), .78, 11, 3, 1)
    growth(c, "LeftUpperArm", (1.40, -.18, 6.80), (1, -.4, .1), .36, 12, 1, 3)
    growth(c, "LeftLowerArm", (1.38, .30, 5.62), (.6, .8, .2), .40, 13, 1, 1)
    growth(c, "LeftUpperLeg", (.84, -.14, 4.25), (1, -.3, .1), .32, 14, 1, 2)
    growth(c, "LeftLowerLeg", (.78, -.05, 2.55), (1, -.2, .3), .44, 15, 1, 2)
    growth(c, "LeftLowerLeg", (.68, .14, 1.35), (1, .3, .2), .22, 16, 1, 2)
    growth(c, "LeftFoot", (.78, -.05, .28), (1, -.2, .5), .18, 17, 1, 2)


# ---------------------------------------------------------------- head

def neck_into(c, part):
    c.mesh(part, "coat", capsule((0, .06, 7.62), (0, .06, 8.10), .17, .17, 6, 0), 70)


def helm_rings(z):
    """Half width, half depth and how far back the middle lies, at a height."""
    return table(((0, .085, .12, .08), (.08, .245, .30, .07), (.22, .350, .415, .05), (.42, .395, .465, .035), (.66, .375, .450, .02),
                  (.84, .325, .385, .03), (1.0, .285, .320, .05)), (9.17 - z) / 1.25)


def helm_point(deg, z, out=0.0, keel=0.0):
    rx, ry, yc = helm_rings(z)
    rx, ry = rx * 1.07, ry * 1.05
    th = math.radians(deg)
    k = 1 + keel * math.exp(-(deg / 24) ** 2)
    p = Vector((math.sin(th) * (rx + out), yc - math.cos(th) * (ry + out) * k, z))
    n = Vector((math.sin(th) / rx, -math.cos(th) / ry, 0)).normalized()
    up = max(0, (z - 8.75) / .42)
    return p, (n * (1 - up * .8) + Vector((0, 0, up))).normalized()


def visor_fn(u, v, lo=-70.0, hi=70.0, out=.040):
    """The one face of the helm. Its lower edge runs straight down to a point, like the keel of a bird's breast."""
    d = lo + (hi - lo) * u
    top = 8.74
    low = 7.97 + .36 * abs(math.sin(math.radians(d))) / math.sin(math.radians(70))
    return helm_point(d * (1 - .25 * v), top + (low - top) * v, out, .24)


def visor(c, P, lo, hi, lit=True, lift=0.0, nu=14):
    def fn(u, v):
        p, n = visor_fn(u, v, lo, hi)
        return p + n * lift, n
    c.mesh(P, "pearl", plate(fn, nu, 6, .040, .014, edges="tblr", groove=0), 50)
    if lit:
        for t0, t1 in ((0, .5), (.5, 1)):
            pts = [fn(t0 + (t1 - t0) * t / 18, 1.0) for t in range(19)]
            line("pearl", [p + n * .034 for p, n in pts], .022, .006, "accent")


def slit(c, P, lo, hi):
    """A straight sight: nothing on the face curves upward."""
    def fn(u, v):
        d = lo + (hi - lo) * u
        return helm_point(d, 8.505 + (.022 - .044 * v) * (1 - .6 * (d / 52) ** 2), .068, .24)
    c.mesh(P, "eye", plate(fn, 10, 1, .02, 0.0, mat="eye", edges="", groove=0), 50)


def breaths(cheeks=(1, -1)):
    for sx in cheeks:
        for k in range(4):
            d = sx * (12 + 9 * k)
            line("pearl", [helm_point(d, 8.36 - .11 * t / 4, .062, .24)[0] for t in range(5)], .013, -.018, "groove")


def veil_and_neck(c, P):
    rags = torn(13, .14)

    def veil(u, v):
        d = 82 + 196 * u
        z = 8.46 - (8.46 - 7.55 + .28 * math.sin(math.pi * u) ** 2) * v
        if v > .99:
            z += rags(u)
        rx, ry, yc = helm_rings(max(z, 7.95))
        flare = max(0, (8.3 - z)) * .26
        th = math.radians(d)
        fold = .022 * math.sin(u * 46) * v
        n = Vector((math.sin(th), -math.cos(th), 0))
        return Vector((math.sin(th) * (rx + .03 + flare), yc - math.cos(th) * (ry + .03 + flare * .75), z)) + n * fold, n
    c.mesh(P, "veil", plate(veil, 14, 3, .028, 0.0, mat="veil", edges="", groove=0), 60)
    rnd = random.Random(17)
    for k in range(8):
        u = (k + .5) / 8 + rnd.uniform(-.02, .02)
        a, n = veil(u, .96)
        ln = rnd.uniform(.16, .46)
        c.mesh(P, "leather", K.horn([a + n * .02, a + n * .05 - Vector((0, 0, ln * .5)), a + n * .04 - Vector((rnd.uniform(-.04, .04), -.02, ln))], .026, .003, 3, 4, .4), 60)
    neck_into(c, P)


def pins(c, P, sides=(1, -1)):
    for sx in sides:
        p, n = helm_point(sx * 76, 8.54, .05)
        c.mesh(P, "steel", turned(lathe([(0, -.02), (.055, -.015), (.038, .02), (0, .032)], 8), at(*p, n.to_track_quat("Z", "Y").to_matrix().to_4x4())), 40)


def helm(c):
    P = "Head"
    c.mesh(P, "pearl", plate(lambda u, v: helm_point(360 * u - 180, 9.17 - 1.25 * v), 18, 8, .045, .012, wrap=True, edges="b", groove=0), 50)
    c.mesh(P, "pearl", turned(lathe([(0, -.02), (.10, -.02), (.075, .022), (0, .036)], 8), at(0, .08, 9.17)), 50)
    visor(c, P, -70, 70)
    slit(c, P, -52, 52)
    breaths()
    line("pearl", [helm_point(0, 8.45 - .46 * t / 12, .066, .24)[0] for t in range(13)], .013, .014, "accent")
    comb = [helm_point(0, z, .02)[0] for z in (8.76, 8.94, 9.08)] + [Vector((0, .08, 9.20))] + [helm_point(180, z, .02)[0] for z in (9.08, 8.90, 8.62)]
    c.mesh(P, "pearl", K.taper(comb, [.012, .028, .034, .036, .032, .026, .008], K.rect(1.4, 1.6, .4), up=(1, 0, 0), tip=False), 40)
    pins(c, P)
    veil_and_neck(c, P)


# the split: from above the sight up over the crown on the coral side, its two lips torn
def split_edges(z):
    mid = table(((0, 48), (.45, 40), (1.0, 22)), (9.17 - z) / .66)[0]
    half = table(((0, 74), (.3, 52), (.7, 22), (1.0, 3)), (9.17 - z) / .66)[0] if z > 8.51 else 0.0
    jag = 9 * math.sin(z * 37) + 5 * math.sin(z * 83 + 1)
    half = max(half + jag * min(half / 30, 1), 0)
    return mid - half, mid + half


def helm_burst(c):
    """Phase 2. The same helm broken open from inside: coral through the sight and the split, dark within, one light."""
    P = "HeadBurst"

    def shell(u, v):
        z = 9.17 - .66 * v
        a, b = split_edges(z)
        # where the split ends the two lips must not share an edge
        a, b = min(a, (a + b) / 2 - 1.5), max(b, (a + b) / 2 + 1.5)
        deg = b + (360 - (b - a)) * u
        p, n = helm_point(deg - 360 if deg > 180 else deg, z)
        # the lips are bent outward by what came through
        lip = max(0, 1 - min(u, 1 - u) / .09) * min((b - a) / 40, 1)
        return p + n * .085 * lip, n
    c.mesh(P, "pearl", plate(shell, 18, 5, .05, .018, edges="lr", groove=0), 30)
    c.mesh(P, "pearl", plate(lambda u, v: helm_point(360 * u - 180, 8.52 - .60 * v), 18, 4, .045, .012, wrap=True, edges="b", groove=0), 50)
    # within: a black lining, and deep in it the light
    c.mesh(P, "eye", plate(lambda u, v: helm_point(360 * u - 180, 9.02 - .80 * v, -.085), 12, 4, .02, 0.0, wrap=True, mat="eye", edges="", groove=0), 60)
    c.mesh(P, "glow", turned(lathe([(0, -.075), (.050, -.040), (.070, .0), (.045, .050), (0, .085)], 6), at(.10, -.385, 8.70)), 60)
    visor(c, P, -70, 8, nu=10)
    visor(c, P, 24, 70, lit=False, lift=.06, nu=5)
    slit(c, P, -52, 6)
    breaths((-1,))
    line("pearl", [helm_point(0, 8.45 - .46 * t / 12, .066, .24)[0] for t in range(13)], .013, .014, "accent")
    pins(c, P, (-1,))
    veil_and_neck(c, P)
    # through the split, leaning out and back
    fan(c, P, (.10, -.02, 8.86), (.62, -.10, .78), (.10, .80, .40), .86, .060, 41)
    fan(c, P, (.14, -.14, 8.74), (.90, -.30, .28), (-.10, .25, .96), .52, .046, 43)
    fan(c, P, (.06, .02, 8.92), (.10, .35, .93), (.95, .1, -.10), .50, .042, 44)
    # and two fingers of it through the sight
    for i, (d, way, ln) in enumerate(((20, (.55, -1, .25), .24), (-16, (-.60, -1, -.20), .19))):
        p = helm_point(d, 8.50, -.06, .24)[0]
        fan(c, P, tuple(p), way, (.2, .1, 1), ln, .040, 50 + i, depth=2)
    rnd = random.Random(61)
    for _ in range(8):
        z = rnd.uniform(8.56, 9.06)
        a, b = split_edges(z)
        d = (a if rnd.random() < .5 else b) + rnd.uniform(-5, 5)
        p, n = helm_point(d, z, .02)
        barnacle(c, P, tuple(p), tuple(n), rnd.uniform(.024, .050), 5)


def fan(c, part, root, way, across, length, radius, seed, depth=2):
    """A sea fan: flat, forking twice, its ribs tied to each other, pale forked ends. way: where it grows,
    across: the other direction of its plane."""
    rnd = random.Random(seed)
    r, w = Vector(root), Vector(way).normalized()
    a = Vector(across)
    a = (a - w * a.dot(w)).normalized()
    thin = w.cross(a)

    def rib(p, q, r0, r1):
        m = p.lerp(q, .5) + a * rnd.uniform(-.03, .03) * length
        flat = [(x * 1.35, y * .62) for x, y in K.circle(4)]
        c.mesh(part, "coral", K.loft([p, m, q], [[(x * k, y * k) for x, y in flat] for k in (r0, (r0 + r1) / 2 * 1.12, r1)], up=tuple(thin)), 70)

    def grow(p, ang, ln, rad, level):
        d = w * math.cos(ang) + a * math.sin(ang)
        q = p + d * ln + thin * rnd.uniform(-.02, .02)
        rib(p, q, rad, rad * .72)
        if level == 0:
            for s in (-1, 1):
                e = w * math.cos(ang + s * .55) + a * math.sin(ang + s * .55)
                rib(q - d * rad * .3, q + e * ln * .34, rad * .60, rad * .34)
            return [q]
        out = []
        for s in (-1, 1):
            out += grow(q - d * rad * .25, ang + s * rnd.uniform(.34, .50), ln * rnd.uniform(.72, .9), rad * .76, level - 1)
        return out
    ends = grow(r, 0.0, length * (.36 if depth > 1 else .55), radius, depth)
    for i in range(len(ends) - 1):
        rib(r.lerp(ends[i], .86), r.lerp(ends[i + 1], .80), radius * .34, radius * .34)


def crown(c):
    """One growth, not sticks: a crust on the left temple and three flat fans out of it, combed back by the water."""
    P = "Crown"
    rnd = random.Random(8)
    crust = Soft()
    for x, y, z, r in ((.30, -.08, 8.82, .11), (.33, .08, 8.86, .14), (.31, .22, 8.93, .12), (.27, .12, 9.02, .11), (.34, .14, 8.74, .10), (.20, .24, 9.06, .09), (.33, .28, 8.82, .09)):
        crust.ball((x, y, z), r, .06)
    c.soft(P, "coral", crust, 170, .022, 60)
    fan(c, P, (.34, .12, 8.92), (.30, .80, .50), (0, -.50, .84), .96, .072, 3)
    fan(c, P, (.36, .06, 8.78), (.46, .88, -.10), (.15, .05, .98), .76, .056, 5, depth=1)
    fan(c, P, (.24, .12, 9.04), (.06, .50, .86), (.55, -.70, .40), .62, .048, 7, depth=1)
    for i in range(5):
        deg, z = rnd.uniform(40, 120), rnd.uniform(8.66, 9.04)
        p, n = helm_point(deg, z, .03)
        barnacle(c, P, tuple(p), tuple(n), rnd.uniform(.032, .068), 5)
    c.mesh(P, "coral", capsule((.20, .06, 8.82), (.32, .06, 8.82), .13, .13, 6, 0), 60)
    c.mesh("Head", "coat", capsule((-.10, .06, 8.82), (.30, .06, 8.82), .11, .11, 5, 0), 60)
    SEAMS.append(((.34, .02, 8.86), .35))


def weapon(c):
    P = "Weapon"
    G, d, e = Vector(GRIP), Vector(POINT), Vector(EDGE)
    t = d.cross(e).normalized()
    at_ = lambda s: G + d * s
    path = [at_(s) for s in (-.95, -.70, -.34, 0, .24)]
    c.mesh(P, "leather", K.loft(path, [[(x * r, y * r) for x, y in K.circle(8)] for r in (.072, .078, .098, .094, .086)], up=tuple(e)), 50)
    helix = [at_(-.90 + 1.10 * i / 64) + (e * math.cos(i * 1.1) + t * math.sin(i * 1.1)) * .098 for i in range(65)]
    line("leather", helix, .018, .014, "wrap")
    q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    pommel = lathe([(0, -.22), (.095, -.16), (.175, -.01), (.125, .11), (.065, .15)], 8)
    c.mesh(P, "steel", turned(pommel, at(*at_(-1.06), q)), 30, .01)
    for s_, r in ((-.93, .115), (.25, .12)):
        ring = lathe([(0, -.04), (r * .85, -.04), (r, 0), (r * .85, .04), (0, .04)], 8)
        c.mesh(P, "steel", turned(ring, at(*at_(s_), q)), 35)
    for sx in (1, -1):
        arm_ = [at_(.30), at_(.29) + e * sx * .44, at_(.33) + e * sx * .72, at_(.52) + e * sx * .90]
        c.mesh(P, "steel", K.loft(arm_, [K.rect(.15, .12, .035), K.rect(.105, .09, .028), K.rect(.085, .075, .022), K.rect(.052, .05, .015)], up=tuple(t)), 30)
        knob = lathe([(0, -.065), (.058, -.025), (.058, .025), (0, .072)], 6)
        c.mesh(P, "steel", turned(knob, at(*(at_(.55) + e * sx * .915), q)), 30)
    c.mesh(P, "steel", K.loft([at_(.18), at_(.32), at_(.56)], [K.rect(.22, .19, .05), K.rect(.30, .22, .06), K.rect(.13, .11, .03)], up=tuple(e)), 30)
    secs = [[(w, 0), (w * .42, h), (-w * .42, h), (-w, 0), (-w * .42, -h), (w * .42, -h)] for _, w, h in BLADE[:-1]] + [[(0, 0)]]
    c.mesh(P, "steel", K.loft([at_(s_) for s_, _, _ in BLADE], secs, up=tuple(t)), 22)
    for off in (t, -t):
        line("steel", [at_(s_) + off * (.060 - s_ * .005) for s_ in np.linspace(.7, 4.6, 24)], .022, -.008, "fuller")


# ---------------------------------------------------------------- the creature

def kind_of(part):
    if part.startswith(("Head", "Crown")):
        return "head"
    return "arm" if part.endswith(("Arm", "Hand")) else "torso"


class Warped(Soft):
    """A field of the drawing, seen at the finished size."""

    def __init__(self, field, kind):
        self.field, self.kind, self.mirror = field, kind, field.mirror
        corners = [warp((x, y, z), kind) for x in (field.low[0], field.high[0]) for y in (field.low[1], field.high[1]) for z in (field.low[2], field.high[2])]
        self.low, self.high = np.min(corners, 0), np.max(corners, 0)

    def value(self, P):
        Q = P * np.array((1, 1, 1 / TALL))
        if self.kind == "head":
            Q = np.array(D_NECK) + (Q - np.array(D_NECK)) / SHRINK
        return self.field.value(Q) * (SHRINK if self.kind == "head" else 1.0)


def creature():
    LINES.clear()
    SEAMS.clear()
    hook()
    c = Creature("Aurel", "aurel", warp(ROOT_AT, "torso"), warp((0, -.4, 8.4), "head"))
    c.dense = {"Head": 1.6, "HeadBurst": 1.5, "Weapon": 1.0, "UpperTorso": 1.15, "TabardB": .7, "TabardB2": .7, "Mantle1": .75, "Mantle2": .65, "Mantle3": .65, "Mantle4": .7, "Mantle5": .7}
    c.flinch = ["Waist", "Neck"]
    for name, surface, colour in (("pearl", "pearl", PEARL), ("cloth", "cloth", NAVY), ("coat", "cloth", COAT), ("mail", "mailed", MAIL), ("veil", "mailed", VEIL),
                                  ("leather", "leather", LEATHER), ("steel", "steel", STEEL), ("coral", "coral", CORAL), ("eye", "eye", EYE), ("glow", "calm", GLOW)):
        c.material(name, surface, colour)

    def warped(part, build_, *args):
        """Draws one group and takes what it made (pieces, rims, seams) to the finished size."""
        before = {p: len(v) for p, v in c.parts.items()}
        lines, seams = len(LINES), len(SEAMS)
        build_(c, *args)
        made = set()
        for p, pieces in c.parts.items():
            k = kind_of(p)
            for q in pieces[before.get(p, 0):]:
                made.add(k)
                if "field" in q:
                    q["field"] = Warped(q["field"], k)
                else:
                    v, f = q["shape"]
                    q["shape"] = [warp(tuple(x), k) for x in v], f
        k = "head" if "head" in made else "arm" if made == {"arm"} else "torso"
        for i in range(lines, len(LINES)):
            m, pts, w, h, kind = LINES[i]
            # a group of arm and leg alike (coral) is told apart by how far out it lies
            lk = "arm" if "arm" in made and np.abs(pts[:, 0]).mean() > .9 and k != "head" else k
            LINES[i] = (m, np.array([warp(tuple(x), lk) for x in pts]), w, h, kind)
        for i in range(seams, len(SEAMS)):
            p, size = SEAMS[i]
            SEAMS[i] = (warp(p, "head" if k == "head" else "arm" if abs(p[0]) > 1.1 and p[2] > 4.5 else "torso"), size)

    warped("torso", torso)
    warped("tabard", tabard)
    warped("mantle", mantle)
    for sx, side in ((1, "Left"), (-1, "Right")):
        warped("arm", arm, sx, side)
        warped("leg", leg, sx, side)
    warped("coral", coral_on_limbs)
    warped("helm", helm)
    warped("crown", crown)
    warped("burst", helm_burst)
    weapon(c)

    def joint(name, parent, child, pivot, kind="torso"):
        c.joint(name, parent, child, warp(pivot, kind))
    joint("Root", "HumanoidRootPart", "LowerTorso", ROOT_AT)
    joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    joint("Neck", "UpperTorso", "Head", NECK)
    for sx, side in ((1, "Left"), (-1, "Right")):
        joint(side + "Shoulder", "UpperTorso", side + "UpperArm", side_of(SHOULDER, sx), "arm")
        joint(side + "Elbow", side + "UpperArm", side + "LowerArm", side_of(ELBOW, sx), "arm")
        joint(side + "Wrist", side + "LowerArm", side + "Hand", side_of(WRIST, sx), "arm")
        joint(side + "Hip", "LowerTorso", side + "UpperLeg", side_of(HIP, sx))
        joint(side + "Knee", side + "UpperLeg", side + "LowerLeg", side_of(KNEE, sx))
        joint(side + "Ankle", side + "LowerLeg", side + "Foot", side_of(ANKLE, sx))
    c.joint("RightGrip", "RightHand", "Weapon", GRIP)
    joint("Crown", "Head", "Crown", CROWN_AT, "head")
    under = "UpperTorso"
    for i, p in enumerate(MANTLE):
        joint(f"Mantle{i + 1}", under, f"Mantle{i + 1}", p)
        under = f"Mantle{i + 1}"
    joint("TabardF", "LowerTorso", "TabardF", TAB_F)
    joint("TabardF2", "TabardF", "TabardF2", TAB_F2)
    joint("TabardB", "LowerTorso", "TabardB", TAB_B)
    joint("TabardB2", "TabardB", "TabardB2", TAB_B2)
    c.blend = []
    c.flow = flow
    c.paint = paint
    return c


def flow(P, part, mat):
    n = len(P)
    d = {"hair": (0, .45, -1.0), "cloth": (0, 0, -1.0), "coat": (0, 0, -1.0), "leather": (1.0, .2, 0)}.get(mat, (0, .1, -1.0))
    return np.tile(np.array(d, float), (n, 1))


# ---------------------------------------------------------------- the maps

def near_lines(P, mat_of, want):
    """For every line kind in want: how strongly each texel lies on one, 0 to 1."""
    out = {k: np.zeros(len(P)) for k in want}
    height = np.zeros(len(P))
    order = np.argsort(P[:, 2])
    zs = P[order, 2]
    for mat, pts, width, high, kind in LINES:
        lo, hi = pts.min(0) - width * 2.2, pts.max(0) + width * 2.2
        idx = order[np.searchsorted(zs, lo[2]):np.searchsorted(zs, hi[2])]
        if not len(idx):
            continue
        Q = P[idx]
        keep = (Q[:, 0] > lo[0]) & (Q[:, 0] < hi[0]) & (Q[:, 1] > lo[1]) & (Q[:, 1] < hi[1]) & mat_of[mat][idx]
        idx, Q = idx[keep], Q[keep]
        if not len(idx):
            continue
        best = np.full(len(idx), 1e9)
        for a, b in zip(pts[:-1], pts[1:]):
            ab = b - a
            t = np.clip((Q - a) @ ab / max(ab @ ab, 1e-9), 0, 1)
            best = np.minimum(best, ((Q - a - t[:, None] * ab) ** 2).sum(-1))
        soft = np.exp(-best / (width * width))
        np.add.at(height, idx, np.where(soft > .02, soft * high, 0))
        if kind in out:
            out[kind][idx] = np.maximum(out[kind][idx], soft)
    return out, height


def ramp(v, a, b):
    return np.clip((v - a) / (b - a), 0, 1)


def salt_mask(P):
    """Where the sea has left its crust: below the old tide line, at the line itself, and round the coral. Noise alone
    never reaches it, so none of it is sprinkled over clean plate."""
    import kit
    # turned off the axes, or the lattice of the noise shows as squares
    Q = P @ np.array(((.80, .36, -.48), (-.60, .48, -.64), (0, .80, .60))).T
    n = kit.noise(Q, 2.1, 71, 4)
    fine = kit.noise(Q, 13.0, 72, 2)
    z = P[:, 2] + (kit.noise(Q, 1.4, 73, 3) - .5) * .6
    low = ramp(z, 1.7, .15) * .05
    tide = np.exp(-((z - 2.35) / .10) ** 2) * .26
    seam = np.zeros(len(P))
    for p, size in SEAMS:
        far = np.linalg.norm(P - np.array(p), axis=-1) / size
        seam = np.maximum(seam, ramp(far, 1.0, .25))
    bias = np.maximum(np.maximum(low, tide * .7), seam * .17)
    return np.clip(ramp(n + (fine - .5) * .45 + bias, .72, .88) * ramp(bias, .0, .10), 0, 1)


def relief(P, masks):
    """Height in studs that the triangles do not carry: rims, engraving, mail, salt, grain."""
    import kit
    _, h = near_lines(P, masks, ())
    x, y, z = P.T
    mail = masks["mail"] | masks["veil"]
    if mail.any():
        u, v = (x[mail] + y[mail]) / .105, z[mail] / .072
        row = np.floor(v)
        du = (u + .5 * (row % 2)) % 1 - .5
        dv = (v - row) - .5
        r = np.sqrt(du ** 2 + (dv * .72) ** 2)
        h[mail] += .018 * np.exp(-((r - .34) / .13) ** 2)
    coat = masks["coat"]
    if coat.any():
        a, b = (x[coat] + y[coat] + z[coat]) / .17, (x[coat] + y[coat] - z[coat]) / .17
        da, db = np.abs(a % 1 - .5), np.abs(b % 1 - .5)
        h[coat] += -.016 * np.exp(-((.5 - da) / .09) ** 2) - .016 * np.exp(-((.5 - db) / .09) ** 2)
    hard = masks["pearl"] | masks["steel"]
    h[hard] += (kit.noise(P[hard], 4.5, 5, 2) - .5) * .008
    if "stone" in masks:
        st = masks["stone"]
        h[st] += (kit.noise(P[st], 6.0, 41, 4) - .5) * .055 - np.maximum(kit.noise(P[st], 15.0, 42, 2) - .62, 0) * .12
    pits = masks["coral"]
    h[pits] += -np.maximum(kit.noise(P[pits], 17.0, 8, 2) - .55, 0) * .11
    cl = masks["cloth"]
    h[cl] += (kit.noise(P[cl] * np.array((1, 1, .22)), 7.0, 12, 3) - .5) * .045
    le = masks["leather"]
    h[le] += (kit.noise(P[le], 24.0, 13, 2) - .5) * .009
    crust = salt_mask(P) * (~(masks["eye"] | masks.get("glow", masks["eye"])))
    on = crust > .02
    h[on] += crust[on] * (.012 + (kit.noise(P[on], 19.0, 75, 2) - .5) * .034)
    return h


def hook():
    """pbr.py makes its normal map from fields and strands only. When it is the running script, its strand pass is
    followed by our relief, and it learns our surfaces. Nothing of it changes for other creatures."""
    host = sys.modules.get("__main__")
    if not hasattr(host, "SURFACES") or getattr(host, "AUREL_HOOK", False):
        return
    host.AUREL_HOOK = True
    host.SURFACES.update({
        "pearl": dict(rough=.33, metal=.30, locks=(1.2, .30, .10, .004, .015, .0, 1), speck=.018),
        "steel": dict(rough=.28, metal=1, locks=(3, .30, .06, .003, .02, .0, 1), speck=.02),
        "mailed": dict(rough=.45, metal=.85, locks=(2, .1, .05, .004, .03, .0, 1), speck=.05),
        "calm": dict(rough=.55, metal=0, locks=(40, .06, .030, .002, .006, .0, 1), speck=.006),
        "hair": dict(rough=.42, metal=0, locks=(45, .70, .030, .020, .05, .04, 3), speck=.012),
        "coral": dict(rough=.75, metal=0, locks=(30, .10, .05, .012, .05, .0, 1), speck=.07),
    })
    strands = host.locks

    def locks(c, obs, names, P, N, F, K_, W, rng):
        height, grad, shade, tip = strands(c, obs, names, P, N, F, K_, W, rng)
        mats = list(c.colour)
        masks = {m: K_ == i for i, m in enumerate(mats)}
        eps = .008
        h = relief(P, masks)
        for i in range(3):
            d = np.zeros(3)
            d[i] = eps
            g = (relief(P + d, masks) - relief(P - d, masks)) / (2 * eps)
            grad[:, i] += g
        return height + h * .6, grad, shade, tip
    host.locks = locks

    write = host.write_rig

    def write_rig(c, card_):
        """HeadBurst is not a part of the rig as it stands: it takes Head's place on the neck in phase 2."""
        if "HeadBurst" not in card_["parts"]:
            return write(c, card_)
        bare = card_["parts"]["HeadBurst"]
        write(c, {**card_, "parts": {k: v for k, v in card_["parts"].items() if k != "HeadBurst"}})
        neck = next(j for j in card_["joints"] if j["name"] == "Neck")
        c1 = [round(float(v), 4) for v in (-(neck["pivot"][0] - c.bare_middle[0]), neck["pivot"][2] - c.bare_middle[2], neck["pivot"][1] - c.bare_middle[1])]
        path = os.path.join(host.ROOT, "src", "shared", "Data", "MobRigs", c.kind + ".luau")
        with open(path) as f:
            text = f.read().rstrip()
        n = lambda v: "{ " + ", ".join(f"{x / c.scale:.4f}".rstrip("0").rstrip(".") for x in v) + " }"
        text = text[:-1] + f'\t-- phase 2: the helm mesh of Head gives way to this one, on the same joint\n\tphase2 = {{ Head = {{ mesh = "{c.kind}_HeadBurst", size = {n(bare["size"])}, color = {n(bare["color"])}, c1 = {n(c1)} }} }},\n}}\n'
        with open(path, "w", newline="\n") as f:
            f.write(text)
    host.write_rig = write_rig

    card = host.card

    def card_with(c, obs, means):
        if "HeadBurst" in obs:
            co = np.array([v.co for v in obs["HeadBurst"].data.vertices])
            c.bare_middle = (co.min(0) + co.max(0)) / 2
        return card(c, obs, means)
    host.card = card_with


def paint(c):
    P, N = c.P.astype(float), c.N
    x, y, z = P.T
    names = ("pearl", "cloth", "coat", "mail", "veil", "leather", "steel", "coral", "eye", "glow")
    masks = {m: c.mat(m) for m in names}
    on, _ = near_lines(P, masks, ("rim", "groove", "hem", "thread", "wrap", "fuller", "accent"))
    n1, n2, n3 = c.noise(P, 1.1, 31, 3), c.noise(P, 3.4, 5, 3), c.noise(P, 9.0, 61, 2)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    pearl = masks["pearl"]
    # grey nacre: sea green, rose and ivory in it, very quietly
    lay(rgb(108, 138, 138), ramp(c.noise(P, 1.7, 91, 2), .50, .72) * .50, pearl)
    lay(rgb(150, 130, 134), ramp(c.noise(P, 2.2, 92, 2), .54, .74) * .40, pearl)
    lay(rgb(166, 160, 140), ramp(c.noise(P, 1.2, 93, 2), .55, .75) * .45, pearl)
    dull = ramp(n1 + (n3 - .5) * .35 + ramp(N[:, 2], .3, 1) * .12, .50, .66)
    lay(rgb(100, 98, 92), dull * .6, pearl)
    c.rough[pearl] += .22 * dull[pearl]
    c.metal[pearl] *= 1 - .6 * dull[pearl]
    scratch = ramp(c.noise(P * np.array((1, 1, 9.0)), 2.2, 17, 2), .66, .74) * ramp(n2, .45, .65)
    lay(rgb(164, 166, 164), scratch * .45, pearl)
    rim = ramp(on["rim"], .25, .7)
    lay(RIM, rim * .9, pearl)
    lay(rgb(150, 150, 144), ramp(on["rim"] * ramp(n3 + on["rim"] * .5, .35, .75), .6, .95) * ramp(n2, .5, .7), pearl)
    c.metal[pearl] = np.maximum(c.metal, rim * .8)[pearl]
    lay(GROOVE, ramp(on["groove"], .2, .75) * .94, pearl)
    c.rough[pearl] += (.25 * on["groove"])[pearl]
    # the recesses go dark, so the plates stand apart at a distance
    hard = pearl | masks["steel"]
    lay(rgb(22, 30, 34), ramp(c.ao, .92, .35) * .80, hard)
    under = ramp(N[:, 2], .1, -.8)
    lay(rgb(40, 46, 52), under * .35, pearl)
    crevice = ramp(c.ao, .82, .40) * (1 - masks["eye"])
    lay(rgb(52, 80, 72), crevice * ramp(n3, .55, .75) * .5, hard)

    cl = masks["cloth"]
    lay(rgb(13, 22, 46), ramp(n1, .45, .7) * .6, cl)
    lay(rgb(44, 66, 106), ramp(z, 5.6, 8.0) * .25 + ramp(c.noise(P * np.array((1, 1, .2)), 5.0, 44, 2), .55, .75) * .35, cl)
    lay(rgb(8, 12, 28), ramp(c.ao, .95, .45) * .75, cl)
    lay(TEAL, ramp(on["hem"], .2, .6) * .85, cl)
    lay(THREAD, ramp(on["thread"], .3, .75) * .7 * ramp(n2, .25, .5), cl)
    # sodden and darker towards the torn foot
    lay(rgb(10, 18, 30), ramp(z + (n2 - .5) * 1.2, 2.3, .5) * .75, cl)
    mail = masks["mail"] | masks["veil"]
    lay(rgb(82, 66, 52), ramp(n1, .56, .74) * .4, mail)
    le = masks["leather"]
    lay(rgb(78, 62, 50), ramp(n2, .55, .75) * .5, le)
    lay(rgb(24, 18, 16), ramp(on["wrap"], .3, .7) * .6, le)
    kelp = le & c.on("Head")
    lay(rgb(30, 52, 40), kelp.astype(float))

    st = masks["steel"]
    lay(rgb(62, 68, 74), ramp(n1, .46, .68) * .5, st)
    lay(rgb(34, 42, 50), on["fuller"] * .85, st)
    # the one bright thing on him: the edges of the blade and of the visor
    blade = st & c.on("Weapon")
    G, d, e = np.array(GRIP), np.array(POINT), np.array(EDGE)
    along = (P - G) @ d
    wide = np.interp(along, [s for s, _, _ in BLADE], [w for _, w, _ in BLADE])
    across = np.abs((P - G) @ e)
    edge = blade & (along > .42) & (across > wide * .50)
    lay(ACCENT, ramp(across / np.maximum(wide, 1e-4), .50, .66), edge)
    lay(ACCENT, (blade & (along > 6.3)).astype(float))
    lay(ACCENT, ramp(on["accent"], .25, .65), pearl)
    bright = edge | (pearl & (on["accent"] > .45))
    c.rough[blade] = .42
    c.rough[bright] = .16
    c.metal[bright] = .9
    # a little light of its own, so it is still a line at night
    c.glow[bright] = np.array(rgb(120, 190, 196)) * .22

    eye = masks["eye"]
    lay(rgb(3, 5, 7), eye.astype(float))
    c.rough[eye] = .85
    lay(rgb(90, 180, 150), masks["glow"].astype(float))
    c.glow[masks["glow"]] = np.array(rgb(60, 170, 140)) * .55
    # its light on what stands round it, painted so that it is there with no lamp in the game
    lamp = np.array(warp(warp((.10, -.385, 8.70), "head"), "torso"))
    near = np.exp(-(np.linalg.norm(P - lamp, axis=-1) / .26) ** 2) * c.on("HeadBurst") * (masks["eye"] | masks["coral"])
    lay(rgb(60, 170, 140), near * .75)
    c.glow[:] = np.maximum(c.glow, near[:, None] * np.array(rgb(40, 150, 120)) * .55)

    coral = masks["coral"]
    far = np.zeros(len(x))
    for p, size in SEAMS:
        dist = np.linalg.norm(P - np.array(p), axis=-1) / size
        far = np.where(dist < 1.6, np.maximum(far, np.clip(dist, 0, 1)), far)
    tip = np.array(warp(warp((.3, 1.0, 9.6), "head"), "torso"))
    root = np.array(warp(CROWN_AT, "head"))
    crownish = c.on("Crown")
    far[crownish] = ramp(np.linalg.norm(P - root, axis=-1), .25, 1.35)[crownish]
    burst = c.on("HeadBurst")
    far[burst] = ramp(np.linalg.norm(P - np.array(warp(warp((.13, -.05, 8.80), "head"), "torso")), axis=-1), .45, 1.5)[burst]
    lay(rgb(48, 60, 62), ramp(far, .35, 0) * .9, coral)
    lay(rgb(52, 106, 108), ramp(far + (n2 - .5) * .5, .20, .60) * .7, coral)
    lay(rgb(196, 186, 168), ramp(far + (n3 - .5) * .4, .60, .98), coral)
    living = ~(masks["eye"] | masks["glow"])
    salt = salt_mask(P) * living * np.where(cl, 0.0, 1.0) * ~bright
    lay(SALT, salt * (.22 + .25 * ramp(n3, .3, .6)) * np.where(masks["coral"], .6, 1.0))
    c.rough[:] = c.rough * (1 - salt) + .92 * salt
    c.metal[:] = c.metal * (1 - salt)
    edge_z = z + (c.noise(P, 2.2, 81, 3) - .5) * .8
    wet = ramp(edge_z, 2.7, 2.0) * np.where(cl, .45, 1.0)
    run = ramp(c.noise(P * np.array((6.0, 6.0, .45)), 1.0, 83, 3), .62, .72) * ramp(N[:, 2], .7, .2)
    wet = np.maximum(wet, run * .75 * ~cl)
    wet = np.maximum(wet, ramp(c.noise(P, 4.0, 84, 2), .68, .76) * .55 * pearl)
    lay(rgb(34, 48, 46), np.exp(-((edge_z - 2.75) / .07) ** 2) * ramp(n2, .3, .6) * .55, living)
    c.wet[:] = np.maximum(c.wet, wet * (1 - .85 * salt) * living)


# ---------------------------------------------------------------- poses (skeleton space: x his right, y up, z back)

def on(s=-.46):
    return dict(on=s, pole=(-.8, -.5, .2))


POSES = {
    "standing guard": dict(rfoot=dict(x=.10, yaw=-10), lfoot=dict(x=-.10, yaw=14), neck=(6, 0, 0),
                           rhand=dict(grip=(.04, 5.62, -1.32), point=(.04, -.74, -.67), edge=(.72, .47, -.52), pole=(.9, -.35, .35)), lhand=on()),
    "salute": dict(rfoot=dict(x=-.18, yaw=-4), lfoot=dict(x=.18, yaw=14),
                   rhand=dict(grip=(.20, 6.85, -1.45), point=(.06, 1, -.04), edge=(.7, 0, -.7), pole=(.9, -.6, .15)), lhand=on(), neck=(-2, 0, 0)),
    "walk": dict(hips=(0, -.11, 0), root=(3, 5, 0), waist=(2, -9, 0), neck=(-3, 4, 0),
                 rfoot=dict(z=.88, heel=34, lift=.06), lfoot=dict(z=-1.12, heel=-14),
                 rhand=dict(grip=(1.55, 4.95, -.25), point=(.10, -.44, -.89), edge=(0, .9, -.45), pole=(.6, -.2, .8)),
                 lhand=dict(wrist=(-1.60, 4.90, .38), along=(0, -1, .14), back=(0, 0, 1))),
    "thrust": dict(hips=(0, -.92, -1.05), root=(10, 18, 0), waist=(6, 24, 0), neck=(-8, -38, 0),
                   rfoot=dict(z=-2.40, x=-.2, yaw=4), lfoot=dict(z=1.40, x=-.1, yaw=58, heel=16),
                   rhand=dict(grip=(.66, 6.50, -3.95), point=(-.04, .02, -1), edge=(0, 1, 0), pole=(.5, -1, .1)),
                   lhand=dict(wrist=(-2.20, 5.3, .80), along=(-.55, -.45, .7), pole=(-.4, -1, -.2))),
    # a one handed sweep from his left across to his right, seen at its full reach: the chest opens with it
    "wide cut": dict(hips=(0, -.85, -.55), root=(6, -8, 0), waist=(6, -24, -6), neck=(-4, 26, 0),
                     rfoot=dict(z=-1.75, x=.55, yaw=-34), lfoot=dict(z=1.30, x=-.60, yaw=40, heel=20),
                     rhand=dict(grip=(3.05, 5.55, -1.30), point=(.93, -.08, -.36), edge=(0, 0, 1), pole=(.2, -1, .4)),
                     lhand=dict(wrist=(-2.75, 5.85, .55), along=(-1, -.2, .25), pole=(-.2, -1, .5))),
    # low and coiled: the blade back past his left hip, hands low, ready to rise through the blow
    "parry": dict(hips=(0, -1.30, .10), root=(12, 24, 0), waist=(14, 36, 4), neck=(-14, -50, 0),
                  rfoot=dict(z=-1.35, x=.45, yaw=10), lfoot=dict(z=1.05, x=-.50, yaw=62),
                  rhand=dict(grip=(-.60, 3.95, -1.05), point=(-.80, -.14, .58), edge=(0, 1, 0), pole=(.8, -.2, -.5)), lhand=on(-.50)),
    "kneeling beaten": dict(hips=(0, -2.38, .22), root=(6, 0, 0), waist=(13, 3, 2), neck=(34, -5, 0),
                            rfoot=dict(knee=(.66, .33, -.13), ankle=(.77, 1.12, 1.98), foot=(58, 0, 0)), lfoot=dict(z=-1.45, x=-.18, yaw=10), TabardF=(-16, 0, 0),
                            rhand=dict(grip=(.0, 3.85, -1.85), point=(0, 1, .02), edge=(.7, 0, -.7), pole=(.9, -.7, .1)), lhand=on()),
    "dead": dict(hips=(0, -4.3, 0), root=(-90, 0, 0), waist=(2, 6, 0), neck=(6, 26, 8), lie=True,
                 rfoot=dict(knee=(.73, .37, -2.2), ankle=(1.05, .24, -4.35), foot=(-76, -16, 0), pole=(.2, 1, 0)),
                 lfoot=dict(knee=(-.68, 1.05, -1.93), ankle=(-.88, .29, -3.74), foot=(-70, 20, 0), pole=(-.2, 1, 0)),
                 rhand=dict(grip=(2.80, .18, .30), point=(.22, 0, -.97), edge=(1, 0, .22), pole=(1, .3, 0)),
                 lhand=dict(wrist=(-.20, 1.45, 1.75), along=(1, -.15, .1), back=(0, 1, 0), pole=(-1, .2, 0))),
}

# (title, look at, turn, down, how much fits)
CLOSE = (("helm, three quarter", (0, -.1, 9.65), 32, 3, 3.0), ("visor from the front", (0, -.3, 9.35), 0, 0, 2.0), ("helm, his left side", (0, .3, 9.8), 84, 4, 3.4),
         ("chest and shoulders", (0, -.3, 7.6), 14, 6, 4.0), ("coral shoulder", (1.0, -.1, 7.9), 62, 14, 3.5), ("hips and sword hand", (-.2, -.4, 5.3), -30, 8, 4.0),
         ("knees and hem", (.1, -.2, 2.3), 34, 12, 4.2), ("sabatons", (.1, -.4, .7), 46, 22, 2.8), ("back and mantle", (.4, .4, 5.9), 196, 10, 9.2))
BARE = (("burst helm, front", (0, -.2, 9.45), 0, 2, 2.4), ("three quarter", (0, 0, 9.45), 38, 6, 2.6), ("the coral side", (0, .1, 9.5), 80, 8, 2.8),
        ("front", (0, -.2, 9.4), 0, 0, 2.2), ("from above", (0, 0, 9.5), 30, 32, 2.4), ("on his shoulders", (0, -.3, 8.4), 22, 4, 4.6))


# ---------------------------------------------------------------- the sheets

def solver(card):
    import pose_biped
    with open(os.path.join(HERE, "work", "aurel.points.json")) as f:
        points = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    return pose_biped.Biped(joints, points, weapon=dict(grip=GRIP, point=POINT, edge=EDGE),
                            cloth=dict(front="TabardF", back="TabardB"),
                            hang=("Mantle1", "Mantle2", "Mantle3", "Mantle4", "Mantle5", "TabardF2", "TabardB2"), fore=("TabardF2",))


def matrices(rig, pose):
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    out = {}
    for part, cf in rig.parts(rig.solve(pose)).items():
        m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
        out[part] = swap @ m @ swap.inverted()
    return out


def pose_sheet(stage, body, mats, name, tag):
    import bpy

    import look
    stage.studio(False)
    man = stage.block_player()
    rows, row = [], []
    for pose, m in mats.items():
        for o in body:
            o.matrix_world = m[o.name]
        bpy.context.view_layer.update()
        pts = stage.corners(body)
        for o in body:
            low = float(stage.corners([o])[:, 2].min())
            if low < -.12:
                print(f"!! pose {pose}: {o.name} {low:.2f} under the floor")
        turn = {"wide cut": 12, "kneeling beaten": 40, "parry": 40}.get(pose, 58)
        stage.stand(man, stage.beside(pts, turn), turn)
        stage.frame(np.concatenate([pts, stage.man_points(man)]), turn, 10, 900, 860)
        row.append(stage.titled(look.shoot(900, 860), pose))
        if len(row) == 4:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    stage.save([[stage.caption(f"{name}: posed test frames", 900 * 4, 60)]] + rows, tag)


def cover(card):
    """stage.joint_cover casts rays at the finished mesh, which overlapping plates and the dropped buried faces fool.
    Here every closed piece is asked by itself: how deep the pivot lies in the best one of each neighbour."""
    from mathutils.bvhtree import BVHTree
    pieces = creature().parts
    ways = [Vector(w).normalized() for w in ((.31, .17, .93), (-.9, .2, -.3), (.1, -.95, .2))]

    def depth(part, q):
        best = -9.0
        for p in pieces[part]:
            if "field" in p:
                best = max(best, -float(p["field"].value(np.array([tuple(q)], float))[0]))
                continue
            tree = BVHTree.FromPolygons(*p["shape"])
            inside_ = 0
            for w in ways:
                hit, n, _, _ = tree.ray_cast(q, w)
                inside_ += hit is not None and n.dot(w) > 0
            if inside_ >= 2:
                best = max(best, tree.find_nearest(q)[3])
        return best
    got = []
    for j in card["joints"]:
        if j["parent"] != "HumanoidRootPart" and not j["name"].startswith("Mantle"):
            q = Vector(j["pivot"])
            got.append((j["name"], min(depth(j["parent"], q), depth(j["child"], q))))
    print("sheet joint cover in studs: " + ", ".join(f"{n} {d:.2f}" for n, d in got if "Right" not in n or "Grip" in n))
    bad = [f"{n} {d:.2f}" for n, d in got if d < .08]
    if bad:
        print("!! joints with too little cover: " + ", ".join(bad))


def inside(args):
    import bpy

    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "aurel", "aurel.blend"))
    with open(os.path.join(stage.OUT, "aurel", "aurel.rig.json")) as f:
        card = json.load(f)
    body = [bpy.context.scene.objects[p] for p in card["parts"] if p != "HeadBurst"]
    bare, helmed = bpy.context.scene.objects["HeadBurst"], bpy.context.scene.objects["Head"]
    bare.hide_render = True
    only = args[args.index("--only") + 1].split(",") if "--only" in args else ("sheet", "close", "poses", "phase", "hall")
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    name = f"Aurel, {card['tris']} triangles"
    rig = solver(card)
    mats = {n: matrices(rig, p) for n, p in POSES.items()}
    cover(card)

    def wear(pose):
        for o in body:
            o.matrix_world = mats[pose][o.name]
        bpy.context.view_layer.update()
    if "sheet" in only:
        wear("standing guard")
        stage.sheet(body, name + ", in his guard", "aurel" + end)
    if "close" in only:
        for o in body:
            o.matrix_world = Matrix()
        bpy.context.view_layer.update()
        stage.close_sheet(body, name, "aurel_close" + end)
    if "poses" in only:
        pose_sheet(stage, body, mats, name, "aurel_poses" + end)
    if "phase" in only:
        phase_sheet(stage, body, helmed, bare, "aurel_phase2" + end)
    if "hall" in only:
        wear("standing guard")
        hall_sheet(stage, body, "aurel_hall" + end)


def phase_sheet(stage, body, helmed, bare, tag):
    """Phase 2: the helm bursts, the crown and the mantle are left on the seat."""
    import bpy

    import look
    gone = [o for o in body if o is helmed or o.name == "Crown" or o.name.startswith("Mantle")]
    second = [o for o in body if o not in gone] + [bare]
    for o in second:
        o.matrix_world = Matrix()
    for o in gone:
        o.hide_render = True
    bare.hide_render = False
    rows = []
    for dark, views in ((False, BARE[:3]), (True, BARE[3:])):
        stage.studio(dark)
        bpy.context.view_layer.update()
        tiles = []
        for title, at_, turn, down, fits in views:
            stage.frame(np.array(at_) + np.array(((-1, -1, -1), (1, 1, 1))) * fits * .28, turn, down, 800, 800)
            tiles.append(stage.titled(look.shoot(800, 800), title + (", night" if dark else "")))
        rows.append(tiles)
    stage.save([[stage.caption("Aurel, phase 2: the helm burst", 2400, 60)]] + rows, tag)
    for o in gone:
        o.hide_render = False
    bare.hide_render = True


def hall_sheet(stage, body, tag):
    """Him beside his empty seat, at the height a player sees it."""
    import bpy

    import look
    path = os.path.join(stage.OUT, "aurel_seat", "aurel_seat.blend")
    if not os.path.exists(path):
        return
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = ["Seat"]
    seat = dst.objects[0]
    bpy.context.scene.collection.objects.link(seat)
    rows = []
    man = stage.block_player()
    for dark, title in ((False, "by day"), (True, "in the hall at night")):
        stage.studio(dark)
        row = []
        for turn, label in ((24, "beside the empty seat"), (-38, "from his right")):
            seat.matrix_world = Matrix.Translation((3.4, 1.1, 0))
            bpy.context.view_layer.update()
            pts = np.concatenate([stage.corners(body), stage.corners([seat])])
            stage.stand(man, stage.beside(pts, turn), turn)
            stage.frame(np.concatenate([pts, stage.man_points(man)]), turn, 8, 1100, 900)
            row.append(stage.titled(look.shoot(1100, 900), f"{label}, {title}"))
        rows.append(row)
    for turn, label in ((28, "the seat"), (-60, "the seat, other side")):
        seat.matrix_world = Matrix()
        for o in body + [man]:
            o.hide_render = True
        bpy.context.view_layer.update()
        stage.studio(False)
        stage.frame(stage.corners([seat]), turn, 16, 1100, 900)
        rows.append([stage.titled(look.shoot(1100, 900), label)]) if len(rows) == 2 else rows[2].append(stage.titled(look.shoot(1100, 900), label))
    for o in body:
        o.hide_render = False
    bpy.data.objects.remove(seat)
    stage.save(rows, tag)


if __name__ == "__main__" and BLENDER_SIDE:
    inside(sys.argv[sys.argv.index("--") + 1:])
