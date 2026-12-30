"""Vaelith, the Fallen Warden (docs/combat/CREATURES.md 2.1): an elven sword master of 7.5 studs, the right arm taken
by the red root that grew up the blade.

    python3 art/mobs/pbr.py vaelith          model, maps, FBX, rig
    python3 art/mobs/vaelith.py              the review sheets and posed frames (--round N, --only sheet,phase2,close,poses,head)

Blender space: x the Warden's left, -y the front, z up, the floor at 0. The infected side is x < 0.
BandUpper, BandLower and Head are phase 1: from phase 2 on they are hidden and HeadBroken, on the same neck, is shown."""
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

import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import parts_kit as K  # noqa: E402
from pbr import SURFACES, Creature, evaluated, pinched, rgb
from shapes import Soft, at, curve, join, lathe, tube

BRONZE, WORN, GILT = rgb(118, 92, 66), rgb(176, 144, 102), rgb(186, 148, 76)
STEEL, STEEL_DARK = rgb(188, 194, 198), rgb(92, 96, 104)
MOSS, MOSS_DARK, MOSS_PALE = rgb(88, 118, 96), rgb(40, 58, 48), rgb(132, 152, 126)
LEATHER, LEATHER_DARK = rgb(82, 58, 42), rgb(40, 32, 27)
SUIT = rgb(40, 48, 44)
SKIN, LIP, HAIR = rgb(150, 136, 130), rgb(96, 70, 70), rgb(178, 168, 146)
WINE, WINE_DARK, RAW, SINEW = rgb(90, 56, 46), rgb(84, 26, 30), rgb(150, 46, 44), rgb(156, 108, 92)
BANDAGE = rgb(206, 196, 172)

# surfaces of its own: a face without pores you could count, and bark with deep grain for the growth
# run as a script, pbr.py is the module __main__ and the import above is a second copy of it: both get them
for _table in (SURFACES, getattr(sys.modules.get("__main__"), "SURFACES", SURFACES)):
    _table.setdefault("elfskin", dict(rough=.58, metal=0, locks=None, speck=.012))
    _table.setdefault("bark", dict(rough=.76, metal=0, locks=(8, 1.3, .075, .040, .10, .0, 2), speck=.05))

# joints
ROOT_AT, WAIST, NECK = (0, 0, 4.10), (0, .02, 4.52), (0, .02, 6.14)
R_SH, R_EL, R_WR = Vector((-.84, .03, 5.72)), Vector((-1.34, .04, 4.36)), Vector((-1.62, -.06, 2.94))
L_SH, L_EL, L_WR = Vector((.82, .03, 5.72)), Vector((1.02, .05, 4.46)), Vector((1.15, -.03, 3.22))
HIP, KNEE, ANKLE = Vector((.35, .0, 3.95)), Vector((.46, -.04, 2.18)), Vector((.57, .04, .46))
GRIP = Vector((-1.69, -.15, 2.52))
BLADE = Vector((-.27, -.80, -.52)).normalized()


VEINS = []      # (part, points): the raised veins of the armour, for the grooves painted beside them


def V(*p):
    return Vector(p)


# ---------------------------------------------------------------- builders

def stack(rings):
    """A closed body from rings of the same length, bottom to top."""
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


def oval(c, rx, ryf, ryb, n=14, ridge=0.0, power=1.0):
    """A ring lying flat: front depth ryf, back depth ryb, ridge lifts the middle of the front into a keel."""
    out = []
    for i in range(n):
        t = math.tau * i / n
        x, y = math.sin(t), -math.cos(t)
        x = math.copysign(abs(x) ** power, x)
        y = math.copysign(abs(y) ** power, y)
        keel = ridge * max(0, 1 - abs(math.atan2(math.sin(t), math.cos(t))) / .7)
        out.append((c[0] + x * rx, c[1] + y * (ryf + keel if y < 0 else ryb), c[2]))
    return out


def limb_loft(points, radii, n=10, front=1.0, side=1.0):
    """A limb: rings across a path, radii one per point."""
    pts = [Vector(p) for p in points]
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        f = V(0, -1, 0) - d * V(0, -1, 0).dot(d)
        f.normalize()
        s = d.cross(f)
        rings.append([p + f * math.cos(math.tau * k / n) * radii[i] * front + s * math.sin(math.tau * k / n) * radii[i] * side for k in range(n)])
    return stack(rings)


def slab(grid, thick, centre=None):
    """A plate from rows of points. centre: a point or line function the outer side looks away from."""
    rows, cols = len(grid), len(grid[0])
    P = np.array([[tuple(p) for p in r] for r in grid], float)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    if centre is not None:
        mid = P[rows // 2, cols // 2]
        c = np.array(centre(mid) if callable(centre) else centre, float)
        if (N[rows // 2, cols // 2] * (mid - c)).sum() < 0:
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


def band_grid(a, b, rows, arc=(-180, 180), cols=9, ridge=0.0, upper=None, lower=None, turn=0.0):
    """Points round the axis a to b. rows: (share, side radius, front radius). arc in degrees, 0 is the front.
    upper(u), lower(u): where the two edges lie along the axis, u from -1 to 1 across the arc."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    f = V(0, -1, 0) - d * V(0, -1, 0).dot(d)
    f.normalize()
    if turn:
        f = Matrix.Rotation(math.radians(turn), 3, d) @ f
    s = d.cross(f)
    grid = []
    for share, rs, rf in rows:
        row = []
        for c in range(cols):
            u = c / (cols - 1) * 2 - 1
            th = math.radians(arc[0] + (arc[1] - arc[0]) * c / (cols - 1))
            top = upper(u) if upper else 0.0
            low = lower(u) if lower else 1.0
            t = top + (low - top) * share
            keel = ridge * max(0, 1 - abs(math.atan2(math.sin(th), math.cos(th))) / .6)
            row.append(a + (b - a) * t + f * math.cos(th) * (rf + keel) + s * math.sin(th) * rs)
        grid.append(row)
    return grid


def plate(a, b, rows, thick=.05, **kw):
    a_, b_ = Vector(a), Vector(b)
    g = band_grid(a_, b_, rows, **kw)
    d = (b_ - a_).normalized()
    return slab(g, thick, lambda p: a_ + d * (Vector(p) - a_).dot(d)), g


def trim(points, r=.028, segs=3):
    """The rolled edge of a plate, or a strap seen edge on."""
    return tube([tuple(p) for p in points], r, segs)


def rivet(p, way, r=.038):
    q = V(0, 0, 1).rotation_difference(Vector(way).normalized()).to_matrix().to_4x4()
    v, f = lathe([(0, -r * .5), (r, -r * .2), (r * .72, r * .45), (0, r * .75)], 6)
    return [tuple(at(*p, q) @ Vector(x)) for x in v], f


def strand(points, radius, steps=18, sides=7, flat=.8, lumps=.16, seed=0, tip=False):
    """A root or a sinew. radius: f(u). Returns the mesh and the way its grain runs."""
    rnd = random.Random(seed)
    path = [Vector(p) for p in curve(points, steps)]
    ph = rnd.uniform(0, 6)
    w = [radius(i / (steps - 1)) * (1 + lumps * math.sin(i / (steps - 1) * 17 + ph) * math.sin(i / (steps - 1) * 7 + ph * 2)) for i in range(steps)]
    if tip:
        w[-1] = 0
    shape = tube([tuple(p) for p in path], w, sides, flat, twist=.22)
    pts = np.array(path)

    def flow(P):
        d = np.gradient(pts, axis=0)
        near = np.argmin(((P[:, None] - pts[None]) ** 2).sum(-1), 1)
        return d[near] / np.linalg.norm(d[near], axis=-1, keepdims=True)
    return shape, flow


def wound(line, core, start, turns, n=12, wobble=0.0, seed=0, u0=0.0, u1=1.0):
    """Points wound round a line of points. core: f(u) how far out, start and turns in whole turns."""
    rnd = random.Random(seed)
    path = [Vector(p) for p in curve(line, 40)]
    out = []
    for i in range(n):
        u = u0 + (u1 - u0) * i / (n - 1)
        x = u * 39
        k = min(int(x), 38)
        p = path[k].lerp(path[k + 1], x - k)
        d = (path[k + 1] - path[k]).normalized()
        a = d.cross(V(0, 1, 0))
        a = a.normalized() if a.length > .1 else d.cross(V(1, 0, 0)).normalized()
        b = d.cross(a)
        t = math.tau * (start + turns * u)
        r = core(u) * (1 + wobble * rnd.uniform(-1, 1))
        out.append(p + (a * math.cos(t) + b * math.sin(t)) * r)
    return out


def surface(field, origin, way, far=1.2):
    """The outermost point of a field on the ray from a point inside it."""
    o, w = np.array(origin, float), np.array(Vector(way).normalized(), float)
    t = np.linspace(far, 0, 320)
    P = o + t[:, None] * w
    inside = field.value(P.copy()) < 0
    i = int(np.argmax(inside)) if inside.any() else len(t) - 1
    return Vector(P[i])


def ball(c, part, mat, p, r):
    v, f = lathe([(0, -r), (r * .87, -r * .5), (r * .87, r * .5), (0, r)], 5)
    c.mesh(part, mat, ([tuple(Vector(q) + Vector(p)) for q in v], f), 80)


# ---------------------------------------------------------------- head: the warden's helm, and what is under it

# the helm's shell: height, half width, depth to the front, depth to the back
HELM = ((6.33, .055, .365, -.17), (6.45, .185, .385, .16), (6.60, .265, .395, .28), (6.80, .315, .415, .345),
        (6.90, .318, .415, .355), (7.04, .288, .385, .355), (7.17, .215, .285, .300), (7.27, .125, .165, .215), (7.33, .050, .060, .130))


def helm_at(th, z, grow=0.0):
    """A point of the helm. th: degrees round it, 0 the front, positive to the Warden's left."""
    zs = [r[0] for r in HELM]
    rx, f, b = (float(np.interp(z, zs, [r[i] for r in HELM])) for i in (1, 2, 3))
    t = math.radians(th)
    s, co = math.sin(t), math.cos(t)
    x = math.copysign(abs(s) ** .9, s) * rx
    depth = f + .05 * max(0, 1 - abs(s) / .4) if co > 0 else b
    return V(x + s * grow, .02 - co * depth - co * grow, z)


def turn_of(th):
    return (th + 180) % 360 - 180


def slit(th):
    """Where the eye slit's lower edge runs: it climbs towards the temples."""
    return 6.795 + .055 * min(abs(turn_of(th)) / 75, 1) ** 1.4


def chin(th):
    return float(np.interp(abs(turn_of(th)), (0, 30, 60, 100), (6.33, 6.40, 6.50, 6.57)))


def helm_panel(c, part, left, right, low, high, cols, rows, mat="gold"):
    """left, right: f(s) the angle of the two edges at share s of the height. low, high: f(th) the two heights."""
    grid = []
    for k in range(rows):
        s = k / (rows - 1)
        row = []
        for i in range(cols):
            th = left(s) + (right(s) - left(s)) * i / (cols - 1)
            row.append(helm_at(th, low(th) + (high(th) - low(th)) * s))
        grid.append(row)
    c.mesh(part, mat, slab(grid, .032, lambda p: (0, .02, p[2])), 44)
    return grid


def jagged(mean, seed, bite):
    """An edge that runs through the given angles from bottom to top, broken."""
    rnd = random.Random(seed)
    marks = [rnd.uniform(-bite, bite) for _ in range(9)]
    at_ = np.linspace(0, 1, len(mean))
    return lambda s: float(np.interp(s, at_, mean)) + marks[int(round(s * 8))]


def ridge(c, part, spots, r, mat="gold", lift=.0, n=7):
    """A vein of the plate itself: a low wide swell that runs out into the shell at both ends. paint() grooves beside it."""
    path = curve([helm_at(th, z) for th, z in spots], n)
    pts, ups = [], []
    for p in path:
        p = Vector(p)
        out = Vector((p.x, p.y - .02, 0)).normalized()
        pts.append(p + out * (.014 + lift))
        ups.append(out)
    w = [math.sin(math.pi * (i / (n - 1) * .82 + .09)) for i in range(n)]
    verts, faces = [], []
    for i, p in enumerate(pts):
        side = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).cross(ups[i]).normalized()
        verts += [tuple(p + side * r * 2.2 * w[i] - ups[i] * .016), tuple(p + ups[i] * r * .9 * w[i]), tuple(p - side * r * 2.2 * w[i] - ups[i] * .016)]
    for i in range(n - 1):
        a = i * 3
        faces += [(a + k, a + (k + 1) % 3, a + 3 + (k + 1) % 3, a + 3 + k) for k in range(3)]
    faces += [(0, 2, 1), (n * 3 - 3, n * 3 - 2, n * 3 - 1)]
    VEINS.append((part, np.array([tuple(p) for p in pts], float)))
    c.mesh(part, mat, (verts, faces), 70)


def helm(c, part, broken):
    top = lambda th: 7.33
    brow = lambda th: slit(th) + .088
    if broken:
        # the root side has come away, up to the crown
        a, b = jagged((-4, -20, -10, -28, -62), 11, 8), jagged((-134, -122, -136, -108, -72), 12, 8)
        face = jagged((16, 4, 12, 2, 10), 13, 6)
        helm_panel(c, part, a, lambda s: b(s) + 360, brow, top, 12, 5)
        helm_panel(c, part, face, lambda s: 100, chin, slit, 6, 4)
        helm_panel(c, part, lambda s: 96, lambda s: 228 - 8 * s, lambda th: 6.56, slit, 6, 2)
    else:
        a, b = jagged((-27, -34, -26, -40, -44), 5, 4), jagged((-68, -56, -64, -52, -48), 6, 4)
        helm_panel(c, part, a, lambda s: b(s) + 360, brow, top, 14, 5)
        dip = lambda th: slit(th) - .10 * math.exp(-((turn_of(th) + 46) / 13) ** 2)
        helm_panel(c, part, lambda s: -100, lambda s: 100, chin, dip, 11, 4)
        helm_panel(c, part, lambda s: 96, lambda s: 264, lambda th: 6.56, slit, 7, 2)
    for side in ((1,) if broken else (1, -1)):
        # the bridge over the temple, and the leaf that sweeps back from it where an elf's ear would rise
        helm_panel(c, part, lambda s: side * 72, lambda s: side * 108, lambda th: slit(th) - .012, lambda th: slit(th) + .10, 3, 2)
        path = curve([helm_at(side * 80, 6.88, .015), helm_at(side * 110, 6.97, .03), V(side * .32, .27, 7.11), V(side * .33, .42, 7.27)], 6)
        w = [.015 + .065 * math.sin(math.pi * min(i / 5 * .86 + .08, 1)) * (1 - (i / 5) ** 3) for i in range(6)]
        c.mesh(part, "gold", K.taper(path, w, [(-.2, 0), (0, -.95), (.2, 0), (0, .95)], up=(1, 0, 0)), 32)
        ridge(c, part, ((side * 4, 6.93), (side * 36, 7.00), (side * 66, 7.10), (side * 100, 7.14)), .014, lift=.022)
        ridge(c, part, ((side * 4, 6.42), (side * 30, 6.56), (side * 58, 6.70), (side * 82, 6.79)), .014, lift=.022)
    # dark behind the slit all the way round, so no light comes through where it ends
    ring = [[helm_at(t, slit(t) + dz, -.034) for t in (np.linspace(10, 236, 8) if broken else np.linspace(-180, 180, 13))] for dz in (-.04, .125)]
    c.mesh(part, "void", slab(ring, .012, lambda p: (0, .02, p[2])), 60)
    lo, hi = (-4, 66) if broken else (-68, 68)
    for dz in (-.012, .100):
        ridge(c, part, [(t, slit(t) + dz) for t in np.linspace(lo, hi, 5)], .014, "trim" if dz > 0 else "gold")
    # the midrib of the leaf: chin, nose, brow and over the crown to its point
    if not broken:
        rib = [helm_at(0, z, .014) for z in (6.34, 6.48, 6.62, 6.76, 6.90, 7.04, 7.17, 7.27)] + [V(0, .03, 7.36)]
        c.mesh(part, "gilt", trim(rib, .019), 50)
    c.mesh(part, "gold", K.horn([(0, -.02, 7.27), (0, .06, 7.38), (0, .17, 7.45), (0, .31, 7.56)], .075, 0, 6, 7, .5), 40)
    c.mesh(part, "gilt" if broken else "trim", trim([helm_at(t, 7.02 - .0 * t, .012) for t in np.linspace(70, 290, 7)], .016), 50)
    # nothing to see through the slit
    void = [oval((0, .02 + (.10 if broken else 0), z), max(rx - .055, .03), max((f - (.24 if broken else .07)), .03), max(b - .06, .03), 8)
            for z, rx, f, b in HELM[1:-1:2]]
    c.mesh(part, "void", stack(void), 60)


def face_field():
    """A gaunt half face: the socket deep, the cheek fallen in, the mouth a flat line."""
    s = Soft(False)
    s.ball((0, -.03, 6.82), (.245, .29, .31), .1)
    s.limb((0, -.04, 6.64), (0, -.255, 6.45), .17, .065, .11)
    for sx in (1, -1):
        s.limb((sx * .215, -.06, 6.66), (sx * .045, -.28, 6.43), .046, .040, .07)
        s.ball((sx * .165, -.245, 6.725), (.075, .065, .045), .05)
        s.limb((sx * .025, -.325, 6.875), (sx * .215, -.245, 6.91), .045, .030, .045)
        s.ball((sx * .112, -.34, 6.818), (.082, .095, .055), .03, cut=True)
        s.ball((sx * .185, -.30, 6.61), (.072, .072, .105), .07, cut=True)
    s.limb((0, -.318, 6.85), (0, -.372, 6.665), .026, .030, .045)
    s.ball((0, -.352, 6.655), (.038, .034, .028), .03)
    s.limb((-.075, -.298, 6.563), (.075, -.298, 6.563), .016, .016, .025)
    s.limb((-.095, -.305, 6.545), (.095, -.305, 6.545), .009, .009, .012, cut=True)
    s.limb((0, .05, 6.55), (0, .05, 6.04), .125, .14, .1)
    s.limb((-.10, .0, 6.55), (-.04, -.09, 6.16), .030, .028, .045)
    s.ball((0, .36, 6.80), (.40, .34, .55), .05, cut=True)
    return s


def lock(c, part, points, r, seed, sides=7, steps=10):
    """A thick lock of hair: round in section, swelling under its root and running out to a point."""
    shape, flow = strand(points, lambda u: r * (.62 + .55 * math.sin(math.pi * min(u * 1.05 + .08, 1))) * (1 - u ** 3 * .7),
                         steps, sides, .68, .09, seed, True)
    c.mesh(part, "hair", shape, 62, flow=flow)


def heads(c):
    helm(c, "Head", False)
    c.mesh("Head", "suit", limb_loft([V(0, .04, 6.06), V(0, .03, 6.34), V(0, .03, 6.62)], [.19, .175, .17], 8), 50)
    # it came in at the right side and is pushing out through the crack
    for pts, r, seed in (([(-.12, -.10, 6.70), (-.25, -.29, 6.90), (-.33, -.27, 7.06), (-.34, -.05, 7.22), (-.26, .24, 7.30), (-.32, .46, 7.44)], .066, 81),
                         ([(-.16, -.18, 6.93), (-.33, -.33, 6.84), (-.37, -.21, 6.68), (-.30, -.10, 6.46), (-.38, .02, 6.20), (-.55, .06, 5.98)], .052, 82),
                         ([(-.20, -.20, 7.02), (-.36, -.24, 7.13), (-.47, -.16, 7.31)], .034, 83)):
        shape, flow = strand(pts, lambda u, r=r: r * (1.08 - u * .85), 9, 7, .95, .10, seed, True)
        c.mesh("Head", "root", shape, 62, flow=flow)

    helm(c, "HeadBroken", True)
    c.soft("HeadBroken", "skin", face_field(), 260, .016, 62)
    eye = lathe([(0, -.034), (.042, -.016), (.042, .016), (0, .034)], 6)
    c.mesh("HeadBroken", "eye", ([tuple(Vector(v) + V(-.114, -.305, 6.818)) for v in eye[0]], eye[1]), 60)
    lock(c, "HeadBroken", [(-.04, -.27, 7.14), (-.19, -.37, 7.00), (-.24, -.36, 6.76), (-.22, -.33, 6.48), (-.32, -.36, 6.12), (-.28, -.45, 5.86)], .030, 84, 5, 8)
    lock(c, "HeadBroken", [(-.13, -.10, 7.16), (-.31, -.16, 6.98), (-.33, -.10, 6.68), (-.34, -.08, 6.38), (-.42, -.14, 6.02)], .050, 85, 6, 8)
    for pts, r, seed, n, sides in (
            ([(-.50, .06, 6.00), (-.28, -.12, 6.30), (-.26, -.25, 6.56), (-.22, -.34, 6.74), (-.16, -.36, 6.96)], .046, 86, 8, 6),
            # the great root: in at the throat, out through the broken side and round the crown, crooked
            ([(-.36, .10, 6.20), (-.46, -.08, 6.74), (-.50, -.24, 7.10), (-.34, -.30, 7.36), (-.06, -.30, 7.46), (.20, -.20, 7.50), (.40, -.02, 7.62)], .125, 87, 11, 8),
            ([(-.46, -.14, 6.96), (-.78, -.20, 7.18), (-.86, -.16, 7.54), (-1.06, -.10, 7.84)], .105, 88, 7, 7),
            ([(-.40, -.28, 7.28), (-.52, -.34, 7.62), (-.40, -.30, 7.88), (-.46, -.22, 8.14)], .090, 89, 7, 7),
            ([(-.04, -.30, 7.45), (.04, -.36, 7.70), (-.04, -.34, 7.94)], .072, 90, 5, 6),
            ([(-.42, .06, 7.10), (-.60, .34, 7.32), (-.52, .56, 7.64), (-.64, .70, 7.80)], .085, 97, 7, 6)):
        shape, flow = strand(pts, lambda u, r=r: r * (1.05 - u * .72), n, sides, .92, .16, seed, True)
        c.mesh("HeadBroken", "root", shape, 62, flow=flow)

    # the hair that falls out of the back of the helm
    for pts, r, seed in (
            ([(0, .22, 6.80), (.02, .46, 6.56), (.05, .70, 6.10), (.02, .80, 5.45), (.10, .86, 4.85), (.06, .98, 4.40)], .135, 91),
            ([(.14, .22, 6.78), (.24, .42, 6.52), (.34, .62, 6.02), (.30, .74, 5.50), (.44, .80, 4.98)], .115, 92),
            ([(-.13, .22, 6.78), (-.20, .42, 6.54), (-.28, .60, 6.08), (-.22, .76, 5.60), (-.30, .84, 5.12)], .112, 93),
            ([(.22, .10, 6.80), (.33, .22, 6.52), (.44, .34, 6.18), (.42, .44, 5.80), (.54, .46, 5.44)], .082, 94),
            ([(-.22, .10, 6.80), (-.32, .24, 6.54), (-.36, .42, 6.20), (-.48, .52, 5.86)], .078, 95),
            ([(.06, .26, 6.72), (-.02, .56, 6.34), (-.08, .80, 5.80), (-.02, .92, 5.30), (-.14, .96, 4.80)], .090, 96)):
        lock(c, "Hair", pts, r, seed, 7, 8)


# ---------------------------------------------------------------- torso

def torso_under():
    z = ((4.34, .40, .26, .24), (4.62, .385, .25, .25), (4.95, .44, .30, .29), (5.30, .55, .37, .34), (5.62, .66, .38, .37), (5.88, .64, .30, .34),
         (6.02, .46, .22, .27), (6.14, .22, .18, .20))
    return stack([oval((0, .02, h), rx, f, b, 10) for h, rx, f, b in z])


def cuirass():
    """Breast and back: a keel down the middle, drawn in at the waist, flaring again over the hips."""
    rows = ((4.56, .425, .315, .295, .035), (4.66, .415, .300, .29, .045), (4.90, .455, .345, .325, .075), (5.20, .545, .435, .38, .095),
            (5.48, .635, .475, .42, .095), (5.70, .665, .445, .42, .075), (5.88, .575, .36, .385, .045), (5.99, .40, .27, .31, .02))
    rings = [oval((0, .02, h), rx * (1.0 + .10 * min(max((h - 4.9) / .5, 0), 1)), f, b, 12, k, .92) for h, rx, f, b, k in rows]
    return stack(rings), rings


def on_shell(shapes_, origin, way):
    verts, faces = [], []
    for v, f in shapes_:
        n = len(verts)
        verts += [tuple(p) for p in v]
        faces += [tuple(i + n for i in q) for q in f]
    hit = BVHTree.FromPolygons(verts, faces).ray_cast(Vector(origin), Vector(way).normalized())
    return (hit[0], hit[1]) if hit[0] else (None, None)


def vein(c, part, shapes_, spots, way, r=.022):
    """A large leaf vein beaten up out of the plate: spots are laid on it along way. paint() cuts the groove beside it."""
    way = Vector(way).normalized()
    pts = []
    for p in curve(spots, 6):
        hit, _ = on_shell(shapes_, Vector(p) - way * 1.5, way)
        if hit:
            pts.append(hit - way * r * .35)
    if len(pts) > 2:
        VEINS.append((part, np.array(pts, float)))
        c.mesh(part, "trim", tube([tuple(p) for p in pts], [r * (1.15 - .7 * i / (len(pts) - 1)) for i in range(len(pts))], 3, .8), 50)


def ring_band(z0, z1, rx0, rx1, f0, f1, b0, b1, thick=.05, arc=(-180, 180), cols=9, dip=0.0):
    grid = []
    for z, rx, f, b in ((z1, rx1, f1, b1), ((z0 + z1) / 2, (rx0 + rx1) / 2 + .012, (f0 + f1) / 2 + .012, (b0 + b1) / 2 + .012), (z0, rx0, f0, b0)):
        row = []
        for c in range(cols):
            t = math.radians(arc[0] + (arc[1] - arc[0]) * c / (cols - 1))
            x, y = math.sin(t), -math.cos(t)
            low = dip * max(0, 1 - abs(t) / .9) if z == z0 else 0
            row.append(V(x * rx, .02 + y * (f if y < 0 else b), z - low))
        grid.append(row)
    return slab(grid, thick, lambda p: (0, .02, p[2])), grid


# ---------------------------------------------------------------- arms

def left_arm(c):
    up, lo, hand = "LeftUpperArm", "LeftLowerArm", "LeftHand"
    d = (L_EL - L_SH).normalized()
    c.mesh(up, "suit", limb_loft([L_SH + V(-.04, 0, .06), L_SH + d * .2, L_SH + d * .65, L_EL - d * .15, L_EL + d * .12], [.22, .245, .21, .155, .15], 10), 50)
    # rerebrace: a plate on the outside of the upper arm
    p, g = plate(L_SH + d * .42, L_EL - d * .14, ((0, .225, .23), (.5, .215, .22), (1, .175, .18)), .04, arc=(-150, 110), cols=9,
                 lower=lambda u: 1.0 - .18 * u * u)
    c.mesh(up, "gold", p, 40)
    c.mesh(up, "trim", trim(g[-1], .022), 60)
    # the leaf pauldron: three lames down the arm, each with a point
    for i in range(3):
        top = L_SH + V(-.10, 0, .34) + d * (i * .245)
        low = top + d * .40 + V(.02, 0, 0)
        r = .385 + i * .012 - (i == 2) * .025
        p, g = plate(top, low, ((0, r * (.55 if not i else .93), r * (.62 if not i else .98)), (.45, r, r * 1.06), (1, r * 1.04, r * 1.08)), .05,
                     arc=(-125, 125), cols=6, turn=-58, ridge=.045, upper=lambda u: -.05 * u * u if not i else .02,
                     lower=lambda u: 1.0 + .34 * max(0, 1 - abs(u) * 1.7) - .22 * u * u)
        c.mesh(up, "gold", p, 40)
        c.mesh(up, "trim", trim(g[-1], .027), 60)
        for k in (1,):
            c.mesh(up, "trim", rivet(tuple(g[1][k] + (g[1][k] - top).normalized() * .03), g[1][k] - top), 50)
    # a crest ridge on the top lame
    c.mesh(up, "gold", K.horn([(.66, -.30, 5.93), (.92, -.16, 6.11), (1.11, .04, 6.13), (1.20, .28, 6.05), (1.22, .52, 6.08)], .06, .0, 6, 10, .55), 40)
    # couter
    cop = lathe([(0, -.02), (.175, .0), (.15, .075), (.07, .13), (0, .15)], 10)
    q = V(0, 0, 1).rotation_difference(V(.5, .85, 0).normalized()).to_matrix().to_4x4()
    c.mesh(lo, "gold", ([tuple(at(*(L_EL + V(.04, .09, 0)), q) @ Vector(x)) for x in cop[0]], cop[1]), 40)
    fin = [tuple(L_EL + V(*p)) for p in ((.12, .08, 0), (.24, .16, .06), (.29, .30, .20))]
    c.mesh(lo, "gold", K.horn(fin, .10, 0, 6, 8, .35), 40)
    dl = (L_WR - L_EL).normalized()
    c.mesh(lo, "suit", limb_loft([L_EL - dl * .10, L_EL + dl * .25, L_EL + dl * .8, L_WR + dl * .06], [.155, .17, .115, .10], 10), 50)
    p, g = plate(L_EL + dl * .16, L_WR - dl * .02, ((0, .200, .205), (.32, .198, .208), (.75, .142, .150), (1, .148, .155)), .045,
                 cols=9, ridge=.026, upper=lambda u: -.06 * max(0, 1 - abs(u) * 2))
    c.mesh(lo, "gold", p, 40)
    c.mesh(lo, "trim", trim(g[0], .021), 60)
    for sh in (.32, .72):
        c.mesh(lo, "leather", trim([q_ + (q_ - L_EL - dl * (q_ - L_EL).dot(dl)).normalized() * .03 for q_ in band_grid(L_EL, L_WR, ((sh, .185 if sh < .5 else .15, .192 if sh < .5 else .157),), cols=7)[0]], .026), 60)
    # hand: a fist a little open, plated back
    w = L_WR
    c.mesh(hand, "leather", K.loft([w + V(0, 0, .05), w + V(.02, -.01, -.14), w + V(.035, -.02, -.29)],
                                   [K.rect(.12, .20, .04), K.rect(.13, .26, .045), K.rect(.11, .25, .04)], up=(1, 0, 0)), 45)
    for i, y in enumerate((-.10, -.033, .033, .095)):
        base = w + V(.035, y - .02, -.27)
        c.mesh(hand, "leather", K.taper([base, base + V(.0, -.005, -.15), base + V(-.075, -.005, -.23), base + V(-.12, 0, -.18)],
                                        [.066, .060, .052, .032], K.circle(5), up=(0, 1, 0), tip=False), 50)
    c.mesh(hand, "leather", K.taper([w + V(-.02, -.11, -.08), w + V(-.07, -.19, -.20), w + V(-.11, -.18, -.31)], [.08, .065, .04], K.circle(6), tip=False), 50)
    p, g = plate(w + V(.01, -.01, .10), w + V(.04, -.02, -.30), ((0, .135, .15), (.45, .10, .145), (1, .095, .14)), .035, arc=(25, 155), cols=7,
                 lower=lambda u: 1.0 - .12 * u * u)
    c.mesh(hand, "gold", p, 40)
    p, g = plate(w + V(0, 0, .26), w + V(.01, 0, .02), ((0, .19, .20), (1, .125, .14)), .03, cols=9, upper=lambda u: -.2 * max(0, 1 - abs(u - .5) * 3))
    c.mesh(hand, "gold", p, 40)


ARM_UP = [(-.60, .04, 5.80), (-.93, .05, 5.66), (-1.12, .05, 5.14), (-1.30, .03, 4.55), (-1.36, .04, 4.30)]
ARM_LOW = [(-1.33, .04, 4.46), (-1.42, .02, 4.08), (-1.56, -.03, 3.52), (-1.61, -.06, 3.08), (-1.63, -.07, 2.90)]


def arm_cores():
    """The dense wood under the strands: it only shows in the gaps, so it stays lean."""
    up = Soft(False)
    up.ball((-.80, .03, 5.72), (.24, .23, .23), .12)
    up.limb((-.82, .05, 5.78), (-1.06, .05, 5.34), .16, .15, .14)
    up.limb((-1.06, .05, 5.34), (-1.24, .03, 4.74), .15, .11, .12)
    up.limb((-1.24, .03, 4.74), tuple(R_EL), .11, .15, .1)
    low = Soft(False)
    low.ball(tuple(R_EL), (.17, .17, .20), .08)
    low.limb(tuple(R_EL), (-1.49, .0, 3.82), .13, .17, .14)
    low.limb((-1.49, .0, 3.82), (-1.58, -.05, 3.24), .17, .09, .14)
    low.limb((-1.58, -.05, 3.24), tuple(R_WR), .09, .12, .08)
    return up, low


def root_arm(c):
    up, lo, hand = "RightUpperArm", "RightLowerArm", "RightHand"
    core_up, core_low = arm_cores()
    c.soft(up, "flesh", core_up, 220, .045, 62)
    c.soft(lo, "flesh", core_low, 200, .042, 62)

    def put(part, mat, got, hard=62):
        shape, flow = got
        c.mesh(part, mat, shape, hard, flow=flow)

    # upper arm: three great roots, all winding one way from behind the shoulder to the elbow
    bulge = lambda u: .21 + .09 * math.sin(math.pi * min(u * 1.5, 1)) - .10 * max(0, u - .55) / .45
    for start, turns, thick, seed, sides in ((0.00, .80, .175, 1, 12), (.34, .90, .160, 2, 12), (.67, .75, .185, 3, 12)):
        pts = wound(ARM_UP, bulge, start, turns, 8, .05, seed)
        put(up, "root", strand(pts, lambda u, t=thick: t * (.72 + .46 * math.sin(math.pi * min(u * 1.2 + .1, 1)) - .28 * u), 9, sides, .96, .14, seed))
    # forearm: loose over the swelling and drawn tight into the wrist
    bulge = lambda u: .14 + .15 * math.sin(math.pi * min(max(u, 0), 1) ** .8) - .07 * u
    for start, turns, thick, seed, sides in ((.10, .70, .180, 5, 12), (.44, .85, .140, 6, 10), (.77, .68, .165, 7, 12)):
        pts = wound(ARM_LOW, bulge, start, turns, 9, .05, seed)
        put(lo, "root", strand(pts, lambda u, t=thick: t * (.80 + .40 * math.sin(math.pi * u) - .36 * u), 9, sides, .96, .14, seed))
    # sinews under tension, straight across the hollows
    for part, pts, r in ((up, [(-.70, .32, 5.90), (-1.30, .30, 5.08), (-1.36, .14, 4.40)], .062),
                         (up, [(-.80, -.28, 5.72), (-1.26, -.26, 5.00), (-1.32, -.12, 4.40)], .050),
                         (lo, [(-1.36, -.16, 4.40), (-1.80, -.26, 3.70), (-1.66, -.17, 3.02)], .056)):
        put(part, "sinew", strand(pts, lambda u, r=r: r * (1.25 - math.sin(math.pi * u) * .45), 8, 8, .95, .06))
    # broken limbs of dead wood that stand off the elbow and the forearm, all raked back the same way
    for base, mid, tip, r in (((-1.40, .14, 4.42), (-1.66, .36, 4.62), (-1.70, .46, 4.98), .13), ((-1.66, .14, 3.80), (-1.94, .28, 3.94), (-2.04, .40, 4.28), .10)):
        put(lo, "root", strand([base, mid, tip], lambda u, r=r: r * (1 - u) + .006, 5, 5, .8, .2, tip=True), 40)
    put(up, "root", strand([(-1.04, .20, 5.68), (-1.28, .36, 6.00), (-1.26, .44, 6.44)], lambda u: .14 * (1 - u) + .008, 5, 5, .8, .2, tip=True), 40)

    # hand: long root fingers that close round the grip and will not let go
    palm = Soft(False)
    palm.limb(tuple(R_WR), tuple(R_WR.lerp(GRIP, .75) + V(-.06, .03, 0)), .11, .12, .1)
    c.soft(hand, "root", palm, 90, .04, 62)
    across = BLADE.cross(V(0, 0, 1)).normalized()
    over = BLADE.cross(across).normalized()
    for i in range(4):
        along = GRIP + BLADE * (.24 - i * .155)
        ang = lambda t: along + (across * math.cos(t) + over * math.sin(t)) * .135
        pts = [R_WR + V(-.10 + i * .02, .05 - i * .04, .10), ang(math.radians(200)) + V(-.04, 0, .02), ang(math.radians(130)), ang(math.radians(45)), ang(math.radians(-30)), ang(math.radians(-90)) - BLADE * .04]
        put(hand, "root", strand(pts, lambda u: .075 * (1 - u * .62) * (1 + .18 * (abs(u - .45) < .08) + .14 * (abs(u - .7) < .07)), 8, 6, .95, .08, i))
    put(hand, "root", strand([R_WR + V(.06, -.08, .08), GRIP + over * .17 + BLADE * .16, GRIP + over * .10 + BLADE * .34 - across * .08, GRIP + BLADE * .42 - across * .12],
                             lambda u: .082 * (1 - u * .7), 8, 7, .95, .08, 9, True))
    put(hand, "sinew", strand(wound([R_WR + V(.02, 0, .22), R_WR, GRIP + V(-.07, .02, .05)], lambda u: .18 - .03 * u, .1, .7, 8, .05, 21),
                              lambda u: .055 * (1 - .4 * u), 8, 6, .95, seed=21))


def shoulder_growth(c):
    """Where it came out: the armour is split, its pieces are carried up and roots run on over breast and back."""
    part = "UpperTorso"

    def put(mat, got, hard=62):
        shape, flow = got
        c.mesh(part, mat, shape, hard, flow=flow)
    m = Soft(False)
    m.ball((-.62, .08, 5.80), (.26, .29, .17), .18)
    m.ball((-.50, .24, 5.68), (.16, .14, .22), .2)
    m.limb((-.55, .05, 5.94), (-.22, .10, 6.10), .10, .045, .14)
    c.soft(part, "root", m, 180, .042, 62)
    # over the breastplate: they lie on it and dig in under its plates
    for pts, r, seed, mat in (
            ([(-.74, -.20, 5.86), (-.55, -.45, 5.66), (-.30, -.56, 5.42), (-.24, -.50, 5.13), (-.33, -.36, 4.88), (-.27, -.28, 4.72)], .098, 31, "root"),
            ([(-.78, -.14, 5.66), (-.66, -.37, 5.40), (-.55, -.40, 5.12), (-.45, -.33, 4.95)], .066, 33, "root"),
            ([(-.68, .28, 5.90), (-.38, .47, 5.70), (-.20, .50, 5.34), (-.30, .38, 4.98), (-.22, .29, 4.66)], .098, 35, "root"),
            ([(-.56, .24, 6.02), (-.16, .40, 5.96), (.10, .44, 5.74), (.20, .40, 5.52)], .056, 36, "root"),
            ):
        put(mat, strand(pts, lambda u, r=r: r * (1.25 - u * .95), 8, 7, .8, .16, seed))
    # what was the right pauldron: three broken plates, lifted and held by the growth
    for k, (top, low, r, arc, turn) in enumerate((((-.76, -.08, 6.15), (-1.10, -.20, 5.80), .38, (-80, 45), 40),
                                                  ((-.90, .22, 6.08), (-1.36, .28, 5.66), .33, (-30, 80), 95),
                                                  ((-1.17, -.07, 5.60), (-1.35, -.13, 5.22), .36, (-55, 35), 55))):
        rnd = random.Random(50 + k)
        jag = [rnd.uniform(-.28, .14) for _ in range(6)]
        p, g = plate(top, low, ((0, r * .80, r * .85), (.5, r, r * 1.02), (1, r * 1.03, r * 1.05)), .045, arc=arc, cols=6, turn=turn,
                     upper=lambda u, j=jag: j[int((u + 1) * 2.5)] * .5, lower=lambda u, j=jag: 1.0 + j[int((u + 1) * 2.5)])
        c.mesh(part, "gold", p, 40)
        c.mesh(part, "trim", trim(g[1], .016), 60)
        mid = (Vector(top) + Vector(low)) / 2
        a, b = g[0][1], g[2][-2]
        out = (g[1][2] - mid).normalized()
        put("root", strand([Vector((-.72, .05, 5.72)), a + out * .02, g[1][2] + out * .07, b + out * .03, b.lerp(mid, .5)],
                           lambda u: .080 * (1.2 - u), 8, 6, .9, .14, 60 + k, True))
    # the strap that still hangs from it, with its buckle
    c.mesh(part, "leather", K.strap([(-.56, -.42, 5.86), (-.82, -.52, 5.62), (-.90, -.45, 5.30), (-.96, -.38, 5.02)], .10, .03, 6), 45)


def bandage(c, part, axis, span, turns, width, seed, tails):
    """A wrap pulled tight round whatever the arm is at that height: rays from outside find the surface."""
    verts, faces = [], []
    for piece in c.parts["RightUpperArm" if part == "BandUpper" else "RightLowerArm"]:
        v, f = piece["field"].mesh(.05) if "field" in piece else piece["shape"]
        n = len(verts)
        verts += [tuple(p) for p in v]
        faces += [tuple(i + n for i in q) for q in f]
    tree = BVHTree.FromPolygons(verts, faces)
    path = [Vector(p) for p in curve(axis, 40)]

    def on(u, ang, lift):
        x = min(max(u, 0), 1) * 39
        k = min(int(x), 38)
        p = path[k].lerp(path[k + 1], x - k)
        d = (path[k + 1] - path[k]).normalized()
        a = d.cross(V(0, 1, 0)).normalized()
        b = d.cross(a)
        way = a * math.cos(ang) + b * math.sin(ang)
        hit = tree.ray_cast(p + way * 1.4, -way, 1.4)[0]
        r = (hit - p).length if hit else .12
        return p, way, r
    rnd = random.Random(seed)
    n = int(abs(turns) * 5) + 1
    for s, (u0, u1) in enumerate(span):
        angs = [math.tau * turns * i / (n - 1) + s * 2.4 for i in range(n)]
        rad = []
        for i, ang in enumerate(angs):
            u = u0 + (u1 - u0) * i / (n - 1)
            rad.append([on(u + w, ang, 0) for w in (-width / 2, width / 2)])
        grid = [[], []]
        for i in range(n):
            for row in range(2):
                p, way, _ = rad[i][row]
                # cloth under tension bridges the grooves: the widest of the neighbours holds it
                r = max(rad[j][k][2] for j in range(max(i - 1, 0), min(i + 2, n)) for k in range(2))
                own = rad[i][row][2]
                along_ = (path[-1] - path[0]).normalized() * rnd.uniform(-.045, .045)
                grid[row].append(p + way * (max(own, r * .93) + .03 + rnd.uniform(0, .022)) + along_)
        c.mesh(part, "bandage", slab(grid, .016, lambda q: on((u0 + u1) / 2, 0, 0)[0]), 30)
    for root, mid, end, w in tails:
        path_ = curve([root, mid, end], 9)
        c.mesh(part, "bandage", K.cloth_strip(path_, w, .016, seed + int(w * 1000), .85, 6), 30)


# ---------------------------------------------------------------- legs

def leg(c, sx):
    side = "Left"
    up, lo, foot = side + "UpperLeg", side + "LowerLeg", side + "Foot"
    m = lambda p: V(p[0] * sx, p[1], p[2])
    hip, knee, ankle = m(HIP), m(KNEE), m(ANKLE)
    d = (knee - hip).normalized()
    c.mesh(up, "suit", limb_loft([hip + V(0, 0, .12), hip + d * .2, hip + d * .7, hip + d * 1.25, knee - d * .12, knee + d * .08],
                                 [.29, .33, .27, .20, .165, .155], 7), 50)
    # cuisse over the front of the thigh: three lames, each over the next
    thigh = []
    for k, (t0, t1, r0, r1) in enumerate(((.46, .96, .325, .305), (.84, 1.32, .285, .262), (1.20, (knee - hip).length - .14, .242, .212))):
        p, g = plate(hip + d * t0, hip + d * t1, ((0, r0, r0 + .008), (1, r1, r1 + .012)), .04, arc=(-92, 92), cols=7, ridge=.03,
                     lower=lambda u: 1.0 + .16 * max(0, 1 - abs(u) * 1.5) - .10 * u * u)
        c.mesh(up, "gold", p, 40)
        c.mesh(up, "trim", trim(g[-1], .016), 60)
        thigh.append(p)
    x0 = lambda t: hip.x + (knee.x - hip.x) * t
    zt = lambda t: hip.z + (knee.z - hip.z) * t
    vein(c, up, thigh, [(x0(t), -.3, zt(t)) for t in (.90, .70, .48, .28)], (0, 1, 0), .022)
    for t, wide in ((.74, .17), (.52, .19)):
        for side_ in (1, -1):
            vein(c, up, thigh, [(x0(t), -.3, zt(t)), (x0(t) + side_ * wide * .55, -.3, zt(t - .09)), (x0(t) + side_ * wide, -.3, zt(t - .20))], (0, 1, 0), .016)
    # tasset: three leaves on two straps over the hip
    for i in range(3):
        a = hip + V(.02 * sx, 0, .02) + d * (i * .235)
        b = a + d * .34
        r = .37 - i * .008
        p, g = plate(a, b, ((0, r, r * .98), (1, r * 1.03, r * 1.01)), .042, arc=(-10, 115) if sx > 0 else (-115, 10), cols=6,
                     lower=lambda u: 1.0 + (.30 if i == 2 else .08) * max(0, 1 - abs(u) * 1.6))
        c.mesh(up, "gold", p, 40)
        if i == 2:
            c.mesh(up, "trim", trim(g[-1], .019), 60)
    c.mesh(up, "leather", trim([hip + d * .10 + V(sx * .12, -.345, 0), hip + d * .34 + V(sx * .12, -.375, 0), hip + d * .62 + V(sx * .11, -.34, 0)], .032), 60)
    s = (ankle - knee).normalized()
    # poleyn: a pointed cop with a leaf wing outwards
    cop = lathe([(0, -.04), (.19, -.01), (.17, .07), (.09, .14), (0, .19)], 8)
    q = V(0, 0, 1).rotation_difference(V(0, -1, .05).normalized()).to_matrix().to_4x4()
    c.mesh(lo, "gold", ([tuple(at(*(knee + V(0, -.11, 0)), q) @ Vector(x)) for x in cop[0]], cop[1]), 40)
    wing = [tuple(knee + V(sx * x, y, z)) for x, y, z in ((.13, -.12, 0), (.25, -.05, .07), (.30, .08, .22))]
    c.mesh(lo, "gold", K.horn(wing, .14, 0, 6, 7, .28, up=(0, 1, 0)), 40)
    for z, r in ((.17, .175), (-.17, .165)):
        p, g = plate(knee + V(0, 0, z + .07), knee + V(0, 0, z - .07), ((0, r, r + .03), (1, r, r + .02)), .032, arc=(-100, 100), cols=7)
        c.mesh(lo, "gold", p, 40)
    c.mesh(lo, "suit", limb_loft([knee - s * .08, knee + s * .25, knee + s * .6, ankle - s * .3, ankle + s * .05], [.155, .19, .18, .11, .10], 7), 50)
    # greave: the calf swells behind, the ankle is narrow, a sharp shin keel
    p, g = plate(knee + s * .22, ankle + V(0, 0, .04), ((0, .185, .20), (.22, .228, .225), (.45, .21, .20), (.78, .125, .132), (1, .138, .148)), .045,
                 cols=9, ridge=.045, upper=lambda u: -.09 * max(0, 1 - abs(u) * 2.2))
    c.mesh(lo, "gold", p, 40)
    c.mesh(lo, "trim", trim(g[0], .022), 60)
    p, g = plate(knee + s * .16, knee + s * .58, ((0, .215, .232), (1, .250, .246)), .036, arc=(-105, 105), cols=7, ridge=.045,
                 lower=lambda u: 1.0 + .22 * max(0, 1 - abs(u) * 1.6) - .16 * u * u)
    c.mesh(lo, "gold", p, 40)
    c.mesh(lo, "trim", trim(g[-1], .015), 60)
    for share in (.34,):
        c.mesh(lo, "leather", trim(band_grid(knee, ankle, ((share, .215 - share * .07, .225 - share * .08),), arc=(60, 300), cols=9)[0], .027), 60)
    # boot and pointed sabaton
    x = ankle.x
    sole = [(x, .22, .13), (x, .08, .17), (x, -.10, .15), (x, -.28, .11), (x + .01 * sx, -.46, .075), (x + .02 * sx, -.66, .045)]
    secs = [K.rect(w, h, .05) for w, h in ((.23, .23), (.30, .33), (.31, .29), (.27, .20), (.19, .13), (.05, .05))]
    c.mesh(foot, "leather", K.loft(sole, secs), 45)
    c.mesh(foot, "leather", limb_loft([ankle + V(0, .01, .16), ankle + V(0, .02, -.04), ankle + V(0, .03, -.22)], [.125, .14, .15], 10), 50)
    for i, (y, w, z) in enumerate(((-.04, .36, .35), (-.25, .31, .24), (-.46, .22, .15))):
        grid = []
        for yy, k, lift in ((y + .13, 1.0, .02), (y - .11, .88, -.045)):
            grid.append([V(x + math.sin(a) * w * k / 2, yy - (.08 if i == 2 and lift < 0 else .03 * math.cos(a)), z + lift - (1 - math.cos(a)) * z * .6) for a in [math.radians(t) for t in (-95, -40, 40, 95)]])
        c.mesh(foot, "gold", slab(grid, .032, (x, y, -.4)), 34)
    c.mesh(foot, "gold", K.horn([(x + .012 * sx, -.56, .10), (x + .02 * sx, -.70, .07), (x + .025 * sx, -.86, .10)], .06, 0, 6, 8, .6), 40)


# ---------------------------------------------------------------- cloth

def cloak(c):
    """One cloth on a chain of three, falling from the left shoulder across the back. The three lengths are cut from the same
    grid and share two rows where they meet, so their shading runs on."""
    rnd = random.Random(8)
    zs = [5.93, 5.55, 5.05, 4.40, 4.05, 3.45, 2.75, 2.35, 1.95, 1.40, .90]
    cols = 17
    low = [.34 + rnd.uniform(.0, .14) if i % 2 else .28 + rnd.uniform(0, .08) for i in range(cols)]
    for i, high in ((5, 1.10), (11, .95)):
        low[i] = high                                          # torn right up

    def point(u, i, z):
        z = max(z, low[i])
        return cloak_point(u, z)
    for part, first, last in (("Cloak1", 0, 4), ("Cloak2", 3, 7), ("Cloak3", 6, 10)):
        grid = []
        for k in range(first, last + 1):
            row = []
            for i in range(cols):
                z = zs[k] if k < 9 else zs[8] + (low[i] - zs[8]) * (k - 8) / 2
                p = cloak_point(i / (cols - 1), z)
                p.y += {"Cloak1": .006, "Cloak2": 0, "Cloak3": -.006}[part]
                row.append(p)
            grid.append(row)
        c.mesh(part, "cloak", slab(grid, .022, lambda q: (q[0], q[1] - 3, q[2])), 80)
        if part == "Cloak1":
            c.mesh(part, "cloak", tube([tuple(p) for p in grid[0][::2]], [.07 + .02 * math.sin(i * 1.7) for i in range(9)], 5, .8), 60)
    # the mantle over the left shoulder to the clasp on the breast
    path = [V(.50, -.415, 5.74), V(.66, -.35, 5.93), V(.78, -.10, 6.07), V(.66, .30, 6.05), V(.42, .52, 5.90)]
    c.mesh("UpperTorso", "cloak", tube(curve(path, 12), [.085 * (.55 + .45 * math.sin(math.pi * (k + .5) / 12)) for k in range(12)], 5, .6, .3), 55)
    clasp = lathe([(0, -.03), (.115, -.015), (.10, .03), (.055, .06), (0, .07)], 10)
    q = V(0, 0, 1).rotation_difference(V(.25, -1, .15).normalized()).to_matrix().to_4x4()
    c.mesh("UpperTorso", "gilt", ([tuple(at(.49, -.45, 5.70, q) @ Vector(x)) for x in clasp[0]], clasp[1]), 40, .008)


def tabard(c):
    for x0, x1, low, seed in ((.025, .30, 2.45, 1), (-.29, -.025, 2.80, 2)):
        rnd = random.Random(seed)
        grid = []
        for k in range(5):
            share = k / 4
            row = []
            for i in range(5):
                u = i / 4
                x = x0 + (x1 - x0) * u
                x *= 1 + share * .18
                z = 4.16 + (low + (rnd.uniform(-.16, .16) if k == 4 else 0) - 4.16) * share
                y = -.40 - .12 * math.sin(share * 1.8) + math.sin(u * 9 + share * 3 + seed) * .030 * share
                row.append(V(x, y, z))
            grid.append(row)
        c.mesh("Flap", "cloak", slab(grid, .04, (0, 2, 3)), 70)


# ---------------------------------------------------------------- sword

def sword(c):
    part = "Sword"
    across = BLADE.cross(V(0, 0, 1)).normalized()
    over = BLADE.cross(across).normalized()
    p = lambda t, a=0.0, b=0.0: GRIP + BLADE * t + over * a + across * b
    # blade: a long leaf, waisted above the guard, widest at two thirds
    ts = (.36, .50, .90, 1.60, 2.55, 3.40, 3.95, 4.40, 4.78)
    ws = (.20, .235, .19, .215, .26, .30, .28, .185, 0)
    secs = []
    for t, w in zip(ts, ws):
        h = .075 if t < 4.4 else .045
        secs.append([(-w / 2, 0), (-w * .28, h * .36), (-w * .08, h * .5), (0, h * .28), (w * .08, h * .5), (w * .28, h * .36), (w / 2, 0),
                     (w * .28, -h * .36), (w * .08, -h * .5), (0, -h * .28), (-w * .08, -h * .5), (-w * .28, -h * .36)] if w else [(0, 0)] * 12)
    c.mesh(part, "steel", K.loft([p(t) for t in ts], secs, up=tuple(across)), 30)
    c.mesh(part, "leather", K.taper([p(-.74), p(-.45), p(-.1), p(.32)], [.092, .108, .10, .105], K.circle(6), up=tuple(across), tip=False), 45)
    for t in (-.56, -.28):
        c.mesh(part, "trim", K.taper([p(t - .022), p(t + .022)], [.128, .128], K.circle(6), up=tuple(across), tip=False), 40)
    # guard: two leaves that sweep up along the blade, unequal
    for s, long in ((1, .50), (-1, .40)):
        pts = [p(.33, 0, 0), p(.34, s * .22, 0), p(.44, s * .36, 0), p(.33 + long, s * .39, 0)]
        c.mesh(part, "gold", K.horn(pts, .095, 0, 5, 8, .55, up=tuple(across)), 40)
    c.mesh(part, "gold", K.taper([p(.25), p(.33), p(.46), p(.62)], [.12, .16, .09, .03], [(1, 0), (0, .55), (-1, 0), (0, -.55)], up=tuple(across), tip=False), 30)
    c.mesh(part, "gold", K.taper([p(-.72), p(-.82), p(-.93), p(-1.06)], [.10, .15, .11, 0], K.circle(6, .7), up=tuple(across)), 35)
    # it came up this blade: the dead roots still hold it
    for start, turns, seed, long in ((0.0, 1.5, 71, 1.95), (.45, 1.2, 72, 1.30)):
        line = [p(.30), p(.30 + long * .5), p(.30 + long)]
        shape, flow = strand(wound(line, lambda u: .145 - .03 * u, start, turns, 10, .12, seed), lambda u: .058 * (1 - u * .85), 9, 4, .7, .2, seed, True)
        c.mesh(part, "root", shape, 62, flow=flow)


# ---------------------------------------------------------------- the creature

def thin(shape, ratio):
    """The same closed piece with fewer triangles; left alone if the collapse would pinch it."""
    import bpy
    me = bpy.data.meshes.new("thin")
    me.from_pydata([tuple(v) for v in shape[0]], [], [tuple(f) for f in shape[1]])
    ob = bpy.data.objects.new("thin", me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    m = ob.modifiers.new("d", "DECIMATE")
    m.ratio = ratio
    out = evaluated(ob)
    got = None if pinched(out) else ([tuple(p.co) for p in out.vertices], [tuple(p.vertices) for p in out.polygons])
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return got or shape


THIN = {"gold": .64, "root": .66, "sinew": .60, "cloak": .92, "bandage": .52, "hair": .70, "leather": .55, "suit": .65}


def creature():
    c = Creature("Vaelith", "vaelith", ROOT_AT, (0, -.3, 6.75))
    c.dense = {"Head": 1.5, "HeadBroken": 1.5, "Sword": .8, "Cloak1": .7, "Cloak2": .7, "Cloak3": .7, "BandUpper": .7, "BandLower": .7}
    c.flinch = ["Waist", "Neck"]
    for name, surface_, colour in (
            ("gold", "gold", BRONZE), ("trim", "gold", WORN), ("gilt", "gold", GILT), ("void", "cloth", rgb(12, 9, 10)), ("steel", "iron", STEEL), ("suit", "cloth", SUIT), ("cloak", "cloth", MOSS),
            ("leather", "leather", LEATHER), ("skin", "elfskin", SKIN), ("hair", "mane", HAIR), ("eye", "eye", rgb(150, 34, 40)),
            ("flesh", "flesh", WINE_DARK), ("root", "bark", WINE), ("sinew", "flesh", SINEW), ("bandage", "cloth", BANDAGE)):
        c.material(name, surface_, colour)

    VEINS.clear()
    heads(c)

    c.mesh("UpperTorso", "suit", torso_under(), 50)
    body, rings = cuirass()
    c.mesh("UpperTorso", "gold", body, 34)
    for sx in (1, -1):
        vein(c, "UpperTorso", [body], [(sx * x, -.4, z) for x, z in ((.045, 4.80), (.10, 5.12), (.24, 5.40), (.44, 5.62), (.56, 5.82))], (0, 1, 0), .030)
        for pts in (((.09, 5.08), (.24, 5.12), (.42, 5.28)), ((.20, 5.34), (.38, 5.36), (.55, 5.50)), ((.20, 5.36), (.20, 5.60), (.28, 5.82))):
            vein(c, "UpperTorso", [body], [(sx * x, -.4, z) for x, z in pts], (0, 1, 0), .019)
    c.mesh("UpperTorso", "trim", trim([V(*p) for p in rings[-1]] + [V(*rings[-1][0]) + V(-.02, 0, 0)], .033, 4), 60)
    # gorget: three collar lames, the last standing up under the helm
    for z0, z1, r0, r1 in ((5.95, 6.08, .40, .27), (6.06, 6.24, .27, .225), (6.20, 6.31, .225, .195)):
        p, g = ring_band(z0, z1, r0, r1, r0 * .76, r1 * .85, r0 * .8, r1 * .95, .035, dip=.10 if z0 < 6 else 0)
        c.mesh("UpperTorso", "gold", p, 40)
        c.mesh("UpperTorso", "trim", trim(g[0], .014), 60)
    # the girdle and the lames under it
    p, g = ring_band(4.20, 4.40, .475, .435, .33, .30, .335, .31, .06, dip=.12)
    c.mesh("LowerTorso", "gold", p, 38)
    c.mesh("LowerTorso", "trim", trim(g[-1], .022), 60)
    p, g = ring_band(4.02, 4.25, .50, .47, .345, .325, .35, .33, .045, dip=.10)
    c.mesh("LowerTorso", "gold", p, 38)
    p, g = ring_band(4.37, 4.60, .43, .415, .295, .29, .30, .29, .06)
    c.mesh("LowerTorso", "leather", p, 45)
    c.mesh("LowerTorso", "leather", K.strap([(-.47, -.18, 4.36), (-.2, -.37, 4.22), (.14, -.38, 4.12), (.46, -.22, 4.14), (.52, .05, 4.18)], .11, .035, 9), 45)
    b = K.buckle(.19, .04)
    c.mesh("LowerTorso", "gilt", ([tuple(Vector(v) + V(.06, -.415, 4.16)) for v in b[0]], b[1]), 45)
    c.mesh("LowerTorso", "leather", K.strap([(.14, -.40, 4.12), (.19, -.44, 3.86), (.17, -.45, 3.60)], .085, .03, 8), 45)
    c.mesh("LowerTorso", "suit", stack([oval((0, .02, z), rx, f, b_, 10) for z, rx, f, b_ in ((3.74, .26, .16, .20), (3.95, .45, .27, .30), (4.25, .42, .28, .28), (4.60, .38, .25, .25))]), 50)
    # the empty scabbard on the left hip
    path = [V(.54, -.22, 4.16), V(.66, .12, 3.55), V(.80, .55, 2.68), V(.92, .92, 1.92)]
    c.mesh("Scabbard", "leather", K.taper(path, [.13, .12, .10, .03], [(.5, -.35), (.8, 0), (.5, .35), (-.5, .35), (-.8, 0), (-.5, -.35)], up=(1, 0, 0), tip=False), 40)
    for a_, b__ in ((path[0], path[0].lerp(path[1], .25)), (path[2].lerp(path[3], .65), path[3] + (path[3] - path[2]) * .08)):
        c.mesh("Scabbard", "trim", K.taper([a_, b__], [.145, .12] if a_ == path[0] else [.085, .02], [(.5, -.38), (.85, 0), (.5, .38), (-.5, .38), (-.85, 0), (-.5, -.38)], up=(1, 0, 0), tip=False), 30)

    left_arm(c)
    shoulder_growth(c)
    root_arm(c)
    leg(c, 1)            # the right leg is its mirror
    cloak(c)
    tabard(c)
    sword(c)
    bandage(c, "BandUpper", ARM_UP, ((.60, .72), (.66, .56)), 1.15, .085, 4,
            [((-1.44, -.06, 4.86), (-1.66, -.02, 4.48), (-1.60, .10, 3.96), .13), ((-1.34, .26, 4.90), (-1.52, .40, 4.66), (-1.50, .50, 4.34), .09)])
    bandage(c, "BandLower", ARM_LOW, ((.72, .94), (.86, .74)), 1.45, .085, 9,
            [((-1.80, -.08, 3.24), (-1.96, .02, 2.94), (-1.90, .14, 2.62), .12), ((-1.66, .14, 3.20), (-1.78, .34, 3.02), (-1.76, .46, 2.72), .08)])

    for part, mat, p, r in (("LowerTorso", "suit", WAIST, .24), ("UpperTorso", "suit", WAIST, .24), ("UpperTorso", "suit", NECK, .16), ("Head", "suit", NECK, .16), ("HeadBroken", "skin", NECK, .13),
                            ("UpperTorso", "suit", L_SH, .2), ("LeftUpperArm", "suit", L_SH, .2), ("UpperTorso", "root", R_SH, .22), ("RightUpperArm", "root", R_SH, .22),
                            ("LeftUpperArm", "suit", L_EL, .15), ("LeftLowerArm", "suit", L_EL, .15), ("RightUpperArm", "root", R_EL, .17), ("RightLowerArm", "root", R_EL, .17),
                            ("LeftLowerArm", "suit", L_WR, .125), ("LeftHand", "leather", L_WR, .125), ("RightLowerArm", "root", R_WR, .13), ("RightHand", "root", R_WR, .13),
                            ("Head", "void", (0, .24, 6.74), .13), ("Hair", "hair", (0, .24, 6.74), .13), ("LowerTorso", "suit", HIP, .2), ("LeftUpperLeg", "suit", HIP, .2), ("LeftUpperLeg", "suit", KNEE, .15), ("LeftLowerLeg", "suit", KNEE, .15),
                            ("LeftLowerLeg", "suit", ANKLE, .125), ("LeftFoot", "leather", ANKLE, .125), ("RightHand", "root", GRIP, .12), ("Sword", "leather", GRIP, .1)):
        ball(c, part, mat, p, r)
    ball(c, "LowerTorso", "suit", (-HIP.x, HIP.y, HIP.z), .2)

    c.joint("Root", "HumanoidRootPart", "LowerTorso", ROOT_AT)
    c.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    c.joint("Neck", "UpperTorso", "Head", NECK)
    c.joint("HeadBroken", "Head", "HeadBroken", NECK)
    c.joint("HairTail", "Head", "Hair", (0, .24, 6.74))
    for side, sh, el, wr, sx in (("Right", R_SH, R_EL, R_WR, -1), ("Left", L_SH, L_EL, L_WR, 1)):
        c.joint(side + "Shoulder", "UpperTorso", side + "UpperArm", sh)
        c.joint(side + "Elbow", side + "UpperArm", side + "LowerArm", el)
        c.joint(side + "Wrist", side + "LowerArm", side + "Hand", wr)
        c.joint(side + "Hip", "LowerTorso", side + "UpperLeg", (HIP.x * sx, HIP.y, HIP.z))
        c.joint(side + "Knee", side + "UpperLeg", side + "LowerLeg", (KNEE.x * sx, KNEE.y, KNEE.z))
        c.joint(side + "Ankle", side + "LowerLeg", side + "Foot", (ANKLE.x * sx, ANKLE.y, ANKLE.z))
    c.joint("RightGrip", "RightHand", "Sword", GRIP)
    c.joint("BandUpper", "RightUpperArm", "BandUpper", R_SH)
    c.joint("BandLower", "RightLowerArm", "BandLower", R_EL)
    c.joint("Cloak1", "UpperTorso", "Cloak1", (.0, .55, 5.90))
    c.joint("Cloak2", "Cloak1", "Cloak2", tuple(cloak_at(.45, 4.20)))
    c.joint("Cloak3", "Cloak2", "Cloak3", tuple(cloak_at(.45, 2.42)))
    c.joint("Flap", "LowerTorso", "Flap", (0, -.41, 4.12))
    c.joint("Scabbard", "LowerTorso", "Scabbard", (.55, -.20, 4.14))
    for seg in ("UpperLeg", "LowerLeg", "Foot"):
        c.mirrors["Right" + seg] = "Left" + seg

    for part, pieces in c.parts.items():
        for piece in pieces:
            if part.startswith("Head"):
                continue                                  # a collapsed helm comes away from its own veins
            if piece["mat"] == "root" and part in ("RightUpperArm", "RightLowerArm"):
                continue                                  # the great roots keep their round section
            if piece["mat"] in THIN and "shape" in piece and len(piece["shape"][1]) > 16:
                piece["shape"] = thin(piece["shape"], THIN[piece["mat"]])

    c.blend = [("LowerTorso", "UpperTorso", .15), ("RightUpperArm", "RightLowerArm", .15), ("RightLowerArm", "RightHand", .12),
               ("UpperTorso", "RightUpperArm", .2), ("UpperTorso", "Head", .1)]
    c.flow = flow
    c.paint = paint
    return c


def cloak_point(u, z):
    """u 0 at the edge on the back's right to 1 round the left shoulder, z the height of the level run."""
    fall = min(max((5.95 - z) / 5.6, 0), 1)
    x = -.20 - .34 * fall + u * (1.18 + 1.45 * fall ** 1.2) + .34 * fall ** 2
    y = .50 + .48 * math.sin(math.pi * min(fall * 1.3, 1) / 2) + .34 * fall ** 2
    y -= (max(0, u - .68) / .32) ** 1.5 * (.62 - .22 * fall)
    # gathered at the shoulder, the folds open as they fall
    wave = fold_wave(u, fall)
    y += math.sin(wave) * (.05 + .14 * fall ** .6)
    x += math.cos(wave) * .045 * fall
    # the top edge drops away from the clasp so the broken shoulder stays bare
    drop = .42 * (1 - u) ** 1.6 * max(0, 1 - fall * 2.2)
    return Vector((x, y, z - drop))


def fold_wave(u, fall):
    """Four deep folds, leaning a little as they fall."""
    return u * math.tau * 4.0 + .8 + fall * 1.3


def cloak_at(u, z):
    """The middle of the cloak's cloth, for its joints."""
    return cloak_point(u, z) - Vector((0, .03, 0))


def flow(P, part, mat):
    d = (0, .05, -1.0)
    if mat in ("gold", "trim", "gilt", "steel"):
        d = (.3, .1, -1.0)
    elif part.startswith("RightUpper") or part == "RightLowerArm":
        d = (-.3, .05, -1.0)
    out = np.tile(np.array(d, float), (len(P), 1))
    if part == "Sword":
        out[:] = np.array(BLADE)
    return out


def paint(c):
    x, y, z, N = c.x, c.y, c.z, c.N
    n1 = c.noise(c.P, 1.6, 31, 3)
    n2 = c.noise(c.P, 4.5, 5, 3)
    n3 = c.noise(c.P, 11.0, 13, 2)
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    infected = np.sqrt((x + .95) ** 2 + (y - .05) ** 2 + (z - 5.65) ** 2)
    hollow = 1 - ramp(c.tight, .45, .95)

    gold = c.mat("gold", "trim", "gilt")
    bronze = c.mat("gold")
    quiet = gold | c.mat("steel")
    c.shade[quiet] *= .3
    lay(rgb(50, 37, 28), ramp(c.noise(c.P * np.array((3.0, 3.0, .7)), 1.0, 44, 3), .42, .68) * .72, bronze)                      # tarnish
    lay(rgb(58, 76, 62), hollow * .55 + ramp(n2, .66, .84) * ramp(n1, .55, .75) * .35, bronze)
    lay(rgb(172, 138, 96), ramp(N[:, 2], .45, .95) * .34, bronze)
    lay(rgb(206, 180, 134), ramp(n3, .55, .75) * .5, c.mat("trim"))
    c.rough[gold] += (ramp(n1, .4, .7) * .20 + hollow * .2 - .02)[gold]
    c.rough[bronze] += .08
    scr = c.noise(c.P * np.array((14.0, 14.0, 2.2)) + c.P[:, [2, 2, 0]] * np.array((7.0, 0, 0)), 1.0, 77, 2)
    lay(rgb(198, 170, 126), ramp(scr, .74, .81) * .5, bronze)
    # the groove beside every vein, and the shadow where one plate lies on the next
    for name_, pts in VEINS:
        here = bronze & c.on(name_)
        P = c.P[here]
        a, b = pts[:-1], pts[1:]
        ab = b - a
        t = np.clip(((P[:, None] - a[None]) * ab[None]).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-9), 0, 1)
        dist = np.linalg.norm(P[:, None] - a[None] - ab[None] * t[..., None], axis=-1).min(1)
        near = np.zeros(len(c.P))
        near[here] = ramp(-dist, -.062, -.028)
        lay(rgb(30, 22, 18), near * .8, here)
        c.rough[here & (near > .5)] += .15
    c.colour[gold] *= (.42 + .58 * ramp(c.ao, .35, .95))[gold, None]
    # darker towards the ground, where nobody polishes
    lay(rgb(60, 50, 38), ramp(-z, -2.2, -.3) * .45, bronze)

    # the growth eats the plate near where it broke out
    rot = ramp(-infected - (n2 - .5) * .7, -.95, -.45) * gold * c.on("UpperTorso")
    lay(rgb(84, 40, 34), rot * .9)
    c.metal[rot > .5] = .35
    c.rough[rot > .5] = .55
    veins = ramp(-np.abs(c.noise(c.P, 3.3, 55, 3) - .5), -.035, -.008) * ramp(-infected, -1.45, -.85) * gold * c.on("UpperTorso")
    lay(WINE, veins * .9)

    steel = c.mat("steel")
    t = (c.P - np.array(GRIP)) @ np.array(BLADE)
    lay(STEEL_DARK, ramp(n1, .5, .75) * .35, steel)
    lay(rgb(232, 236, 238), ramp(n2, .55, .75) * .5, steel)
    lay(rgb(108, 40, 40), ramp(-t - (n2 - .5) * 1.6, -2.4, -.7) * ramp(n3, .45, .6) * .85, steel)
    c.rough[steel] = .22 + (n1 * .2)[steel]

    cloak_ = c.mat("cloak")
    lay(MOSS_DARK, ramp(n1, .35, .7) * .55 + hollow * .5, cloak_)
    lay(MOSS_PALE, ramp(N[:, 2], .2, .8) * .35 + ramp(n2, .6, .8) * .25, cloak_)
    lay(MOSS_DARK, ramp(-N[:, 1], .1, .5) * .55, cloak_ & c.on("Cloak1", "Cloak2", "Cloak3"))     # the lining
    lay(rgb(62, 54, 40), ramp(-z - (n2 - .5) * 1.4, -1.9, -.5) * .9, cloak_)                      # soaked and muddy hem
    # the folds are painted as deep as they are modelled, so they still read at sixty studs
    fall = np.clip((5.95 - z) / 5.6, 0, 1)
    u = np.clip((c.x + .20 + .34 * fall - .34 * fall ** 2) / (1.18 + 1.45 * fall ** 1.2), 0, 1)
    fold = np.sin(u * math.tau * 4.0 + .8 + fall * 1.3)
    on_cloak = cloak_ & c.on("Cloak1", "Cloak2", "Cloak3")
    c.colour[on_cloak] *= (1 - .18 * fold * np.clip(fall * 3, .35, 1))[on_cloak, None]
    # the sickness runs into the cloth from the arm's side
    creep = ramp(-u - (c.noise(c.P, 1.4, 71, 3) - .5) * .9, -.90, -.20)
    web = ramp(-np.abs(c.noise(c.P * np.array((1.0, 1.0, .45)), 4.2, 72, 3) - .5), -.050, -.012)
    lay(rgb(112, 26, 40), np.clip(web * creep * 1.5, 0, 1), on_cloak)
    lay(rgb(60, 22, 30), creep ** 2 * .5, on_cloak)
    weave = np.sin((x + y) * 95) * np.sin(z * 95)
    c.colour[cloak_] *= (1 + .045 * weave)[cloak_, None]
    # an embroidered edge along the tabard and the cloak's upper part
    tab = cloak_ & c.on("Flap")
    edge = np.minimum(np.abs(np.abs(x) - .06 * (1 + (4.16 - z) / 1.7 * .18)), np.abs(np.abs(x) - .255 * (1 + (4.16 - z) / 1.7 * .18)))
    lay(rgb(176, 148, 90), ramp(-edge, -.030, -.014) * (y < 0) * .9, tab)
    lay(rgb(176, 148, 90), ramp(-np.abs(np.abs(x) - .155) - np.abs((z * 4.2) % 1 - .5) * .11, -.075, -.045) * (y < 0) * .7, tab)

    suit = c.mat("suit")
    lay(rgb(34, 40, 38), ramp(n1, .4, .7) * .6, suit)
    quilt = ramp(-np.minimum(np.abs((z + x + y * .5) % .16 - .08), np.abs((z - x - y * .5) % .16 - .08)), -.014, -.004)
    lay(rgb(24, 28, 26), quilt * .7, suit)

    leather = c.mat("leather")
    lay(LEATHER_DARK, ramp(n1, .35, .65) * .8 + hollow * .5, leather)
    lay(rgb(140, 108, 78), ramp(n2, .6, .8) * .35, leather)
    lay(LEATHER_DARK, ramp(-z, -.6, -.3) * .7, leather & c.on("LeftFoot"))

    skin = c.mat("skin")
    lay(rgb(112, 98, 104), ramp(n1, .4, .75) * .45 + hollow * .5, skin)
    lay(LIP, ramp(-np.sqrt((x / .09) ** 2 + ((z - 6.56) / .028) ** 2), -1.15, -.75) * (y < -.27) * .7, skin)
    eye_d = np.sqrt(((x + .112) / .10) ** 2 + ((z - 6.82) / .065) ** 2)
    lay(rgb(34, 16, 22), ramp(-eye_d, -1.5, -.6) * (y < -.15) * .92, skin)
    vein_ = ramp(-np.abs(c.noise(c.P, 6.5, 61, 3) - .5), -.045, -.010) * ramp(-x, .0, .10)
    lay(rgb(92, 30, 44), vein_ * .75, skin)
    c.colour[skin] *= (1 - .25 * ramp(z, 6.84, 7.05))[skin, None]                    # in the helm's shadow
    eye = c.mat("eye")
    c.colour[eye] = np.array(rgb(176, 40, 44))
    c.colour[eye] /= (.30 + .70 * np.clip(c.ao, .25, 1) ** 1.1 * (.55 + .45 * np.clip(c.tight, 0, 1))[...])[eye, None]
    # phase 2: the eye burns, and the veins of the growth with it (the game turns EmissiveStrength up then)
    c.glow[eye] = np.array(rgb(196, 18, 34))
    seam = ramp(-np.abs(c.noise(c.P * np.array((1.0, 1.0, .55)), 5.5, 93, 3) - .5), -.030, -.006)
    lit = c.mat("root", "flesh", "sinew") & c.on("RightUpperArm", "RightLowerArm", "RightHand")
    c.glow[lit] = np.array(rgb(190, 26, 40)) * (seam[lit] * (.35 + .25 * hollow[lit]))[:, None]
    void = c.mat("void")
    c.colour[void] = rgb(14, 9, 11)
    c.rough[void], c.shade[void] = .95, 0

    hair = c.mat("hair")
    lay(rgb(140, 130, 112), ramp(n1, .4, .7) * .55 + hollow * .7, hair)
    lay(rgb(228, 222, 206), ramp(n2, .6, .8) * .4, hair)
    strands = c.noise(c.P * np.array((26.0, 26.0, 2.2)), 1.0, 90, 3)
    c.colour[hair] *= (.80 + .40 * strands)[hair, None]
    c.rough[hair] = .52

    flesh = c.mat("flesh")
    root = c.mat("root")
    sinew = c.mat("sinew")
    grown = flesh | root | sinew
    # bark: grey brown ridges on the old wood, raw red where it has split
    lay(rgb(50, 36, 31), ramp(n1, .36, .64) * .9, root)
    lay(WINE_DARK, ramp(-(c.height - .012), -.012, .006) * .7, root)
    lay(rgb(132, 96, 78), ramp(c.height, .022, .038) * .45 * ramp(n2, .4, .65), root)
    lay(RAW, ramp(n2, .62, .76) * .45, flesh)
    lay(RAW, hollow * .55 * ramp(n1, .4, .7), grown)
    lay(rgb(146, 126, 108), ramp(c.height, .030, .052) * .45, root)
    lay(rgb(206, 156, 136), ramp(n3, .5, .75) * .45, sinew)
    lay(rgb(52, 22, 24), ramp(-z - (n2 - .5) * .5, -3.45, -2.5) * .65, grown)          # darkest at the hand
    c.colour[grown] *= (.50 + .62 * ramp(c.ao, .30, .92))[grown, None]                # dark between the strands
    lay(rgb(150, 112, 96), ramp(N[:, 2], .35, .9) * .30, root | sinew)
    wet = np.clip(flesh * (.2 + .3 * ramp(n2, .4, .65)) + hollow * .7 + ramp(n1, .66, .82) * .35, 0, 1) * grown
    wet = np.maximum(wet, sinew * .25)
    wet = np.maximum(wet, rot * ramp(n3, .4, .65) * .6)
    c.wet[:] = np.maximum(c.wet, wet * .85)
    c.rough[root] = .78
    c.wet[c.mat("eye")] = .7

    wrap = c.mat("bandage")
    lay(rgb(140, 126, 104), ramp(n1, .35, .65) * .7 + hollow * .4, wrap)
    soak = ramp(c.noise(c.P, 2.3, 66, 3), .48, .62)
    lay(rgb(112, 36, 34), soak * .9, wrap)
    lay(rgb(66, 24, 24), ramp(c.noise(c.P, 3.1, 67, 3), .6, .72) * .7, wrap)
    c.wet[wrap] = soak[wrap] * .6
    c.colour[wrap] *= (1 + .08 * (np.sin(z * 110 + x * 40) * np.sin(x * 120 - y * 90)))[wrap, None]
    # dust on everything near the floor
    lay(rgb(104, 92, 70), ramp(-z - (n2 - .5) * .7, -1.1, -.15) * .5)


# skeleton space: x her right, y up, z back. Shoulders at (+-0.83, 5.72, 0), the right arm reaches 2.9, the left 2.5
def free(x, y, z, along=(0, -1, -.1), pole=(-.8, -.3, .6)):
    return dict(wrist=(x, y, z), along=along, pole=pole)


def both(s=-.48):
    return dict(on=s, pole=(-.8, -.6, .2))


READY = dict(hips=(0, -.16, 0), root=(2, -16, 0), waist=(2, 6, 0), neck=(4, 9, 0),
             rfoot=dict(x=.10, z=.42, yaw=-34), lfoot=dict(x=-.04, z=-.55, yaw=4),
             rhand=dict(grip=(1.75, 3.05, -.95), point=(.10, -.44, -.89), edge=(0, .9, -.44), pole=(.8, -.3, .5)),
             lhand=free(-1.32, 3.35, -.25, (.1, -1, -.25)))

POSES = {
    "standing": READY,
    "walk": dict(hips=(0, -.12, 0), root=(3, 7, 0), waist=(2, -13, 0), neck=(-2, 6, 0),
                 rfoot=dict(z=1.00, heel=36, lift=.08), lfoot=dict(z=-1.15, heel=-14),
                 rhand=dict(grip=(1.90, 3.05, -.10), point=(.14, -.46, -.88), edge=(0, .89, -.46), pole=(.7, -.2, .7)),
                 lhand=free(-1.25, 3.42, .55, (0, -1, .2))),
    "three leaves, held high": dict(hips=(0, -.45, .12), root=(-4, -30, 0), waist=(-6, -22, 0), neck=(6, 46, 0),
                                    rfoot=dict(z=.90, x=.18, yaw=-48), lfoot=dict(z=-.95, x=-.08, yaw=2),
                                    rhand=dict(grip=(1.15, 7.25, .15), point=(-.10, .55, .83), edge=(0, .83, -.55), pole=(1, -.1, .1)),
                                    lhand=free(-.75, 5.25, -1.85, (.25, .1, -1), (-1, -.5, .2))),
    "the third cut": dict(hips=(0, -1.05, -.95), cape=(.5, .8, 1), HairTail=(-24, 0, 0), root=(16, 30, -4), waist=(14, 34, -6), neck=(-16, -52, 0),
                          rfoot=dict(z=-1.55, x=.12, yaw=2), lfoot=dict(z=1.35, x=-.25, yaw=52, heel=30),
                          rhand=dict(grip=(-.75, 3.05, -2.35), point=(-.72, -.30, -.62), edge=(.25, .9, -.35), pole=(.8, -.2, .4)),
                          lhand=free(-1.85, 4.05, 1.05, (-.5, -.6, .6), (-.5, -1, .2))),
    "eye thrust, drawn back": dict(hips=(0, -.70, .35), root=(3, -38, 0), waist=(3, -26, 0), neck=(0, 62, 0),
                                   rfoot=dict(z=1.15, x=.15, yaw=-58), lfoot=dict(z=-1.05, x=-.10, yaw=0),
                                   rhand=dict(grip=(1.20, 6.35, .55), point=(-.20, -.02, -.98), edge=(0, 1, 0), pole=(1, -.4, .5)),
                                   lhand=free(-.55, 5.60, -1.95, (.25, .05, -1), (-1, -.6, .1))),
    "arm slam": dict(hips=(0, -1.75, -.55), Scabbard=(18, 0, 0), cape=(.15, .45, .9), HairTail=(-45, 0, 0), root=(30, 8, 0), waist=(30, 6, 0), neck=(-42, -10, 0),
                     rfoot=dict(z=-1.05, x=.38, yaw=-10), lfoot=dict(z=1.30, x=-.30, yaw=32, heel=42),
                     rhand=dict(grip=(1.25, .62, -3.05), point=(.45, -.04, -.89), edge=(1, 0, .45), pole=(1, .3, .3)),
                     lhand=free(-1.90, 3.45, .60, (-.4, -.7, .5), (-1, .2, .4))),
    "falling branch, leap": dict(hips=(0, 1.70, -.20), root=(-8, 0, 0), waist=(-12, 0, 0), neck=(20, 0, 0),
                                 rfoot=dict(z=1.25, x=.10, lift=2.55, heel=50), lfoot=dict(z=-.55, x=-.10, lift=3.05, heel=20),
                                 rhand=dict(grip=(.28, 9.35, .10), point=(-.05, .42, .91), edge=(0, .91, -.42), pole=(1, .1, -.3)),
                                 lhand=both()),
    "parried: the opening": dict(hips=(0, -.55, .55), root=(-9, 24, 6), waist=(-12, 22, 8), neck=(14, -30, -6),
                                 rfoot=dict(z=.25, x=.45, yaw=-30), lfoot=dict(z=1.05, x=-.45, yaw=34, heel=12),
                                 rhand=dict(grip=(2.65, 5.55, .55), point=(.66, .60, .45), edge=(.3, -.7, .65), pole=(.4, -1, .2)),
                                 lhand=free(-2.15, 4.55, -.35, (-.7, -.5, -.2), (-.4, -1, .4))),
    "root lines": dict(hips=(0, -1.95, .05), cape=(.35, .7, 1), HairTail=(-30, 0, 0), Scabbard=(38, 0, 0), root=(14, -6, 0), waist=(20, 0, 0), neck=(-10, 6, 0),
                       rfoot=dict(knee=(.62, .34, -.25), ankle=(.72, 1.04, 1.95), foot=(56, 0, 0)), lfoot=dict(z=-1.20, x=-.20, yaw=14),
                       rhand=dict(grip=(.42, 3.55, -2.05), point=(0, -1, -.06), edge=(1, 0, 0), pole=(1, -.3, .3)), lhand=both()),
    "kneeling beaten": dict(hips=(0, -2.02, .25), root=(8, -8, 0), waist=(19, -4, 5), neck=(32, -10, 4), Scabbard=(40, 0, 0), cape=(.3, .7, 1), HairTail=(-42, 0, 0),
                            rfoot=dict(knee=(.60, .34, -.10), ankle=(.72, 1.06, 2.05), foot=(58, 0, 0)), lfoot=dict(z=-1.15, x=-.20, yaw=12),
                            rhand=dict(grip=(2.20, .62, -.95), point=(.30, -.12, -.95), edge=(1, 0, .3), pole=(1, .1, .5)),
                            lhand=free(-.62, 2.20, -1.45, (.1, -1, -.2), (-1, -.3, .2))),
    "dead": dict(hips=(0, -3.42, 0), root=(-16, 6, 0), waist=(14, 0, 5), neck=(34, -14, 6), Scabbard=(62, 0, -8),
                 rfoot=dict(knee=(.70, 1.45, -1.65), ankle=(.95, .42, -3.20), foot=(-20, -18, 0), pole=(.2, 1, 0)),
                 lfoot=dict(knee=(-.75, .62, -1.90), ankle=(-.95, .36, -3.95), foot=(-55, 24, 0), pole=(-.2, 1, 0)),
                 rhand=dict(grip=(2.45, .30, -.35), point=(.35, -.02, -.94), edge=(1, 0, .37), pole=(1, .2, .4)),
                 lhand=free(-.55, 1.20, -1.15, (.6, -.3, -.7), (-1, .1, .2))),
}

# from here the bandage is gone
BARE = ("arm slam", "parried: the opening", "kneeling beaten", "dead", "root lines")


def hidden(name, phase2):
    """The meshes not shown in a phase."""
    return name.startswith("Band") or name == "Head" if phase2 else name == "HeadBroken"

# (title, look at, turn, down, how much fits)
CLOSE = (("helm", (0, -.2, 6.85), 18, 2, 1.7), ("helm, root side", (-.1, -.2, 6.85), -55, 4, 1.9), ("breast and shoulders", (0, 0, 5.5), 12, 6, 3.3),
         ("the arm", (-1.25, 0, 4.4), -38, 6, 4.0), ("the arm from behind", (-1.15, 0, 4.7), -135, 12, 3.6), ("hand and hilt", (-1.75, -.4, 2.5), -62, 16, 2.4),
         ("legs", (0, 0, 1.6), 28, 8, 4.3), ("back and cloak", (.2, .5, 3.9), 165, 8, 6.6), ("play camera", (0, 0, 3.9), 22, 22, 9.5))


# ---------------------------------------------------------------- the sheets: python3 art/mobs/vaelith.py [--round N] [--only ...]

def solver(card):
    import pose_biped
    with open(os.path.join(HERE, "work", "vaelith.points.json")) as f:
        points = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    over = BLADE.cross(BLADE.cross(V(0, 0, 1)).normalized()).normalized()
    return pose_biped.Biped(joints, points, weapon=dict(grip=tuple(GRIP), point=tuple(BLADE), edge=tuple(over)),
                            cloth=dict(front="Flap"), hang=("Cloak1", "Cloak2", "Cloak3"))


def matrices(rig, pose):
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    out = {}
    turns = rig.solve(pose)
    if "cape" in pose:
        import pose_biped
        R = pose_biped.R
        for joint, share in zip(("Cloak1", "Cloak2", "Cloak3"), pose["cape"]):
            hung = turns[joint].quat()
            if hung[3] < 0:
                hung = tuple(-q for q in hung)
            turns[joint] = R.from_quat(R.slerp((0, 0, 0, 1), hung, share))
    for part, cf in rig.parts(turns).items():
        m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
        out[part] = swap @ m @ swap.inverted()
    return out


def cover():
    """How deep each pivot lies in the deeper closed piece of either neighbour. stage.joint_cover reads one welded shell
    and is fooled where kit pieces overlap, so this measures piece by piece, before the buried faces are left out."""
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
            hits, at = 0, Vector(q)
            way = Vector((.31, .17, .93)).normalized()
            while True:
                at = tree.ray_cast(at, way)[0]
                if at is None:
                    break
                hits, at = hits + 1, at + way * 1e-4
            best = max(best, far if hits % 2 else -far)
        return best
    out = [(name, min(depth(parent, pivot), depth(child, pivot))) for name, parent, child, pivot in c.joints
           if parent != "HumanoidRootPart" and not name.startswith(("Band", "Cloak", "Flap", "Scabbard")) and child in c.parts]
    print("mob joint cover by piece, studs: " + ", ".join(f"{n} {d:.2f}" for n, d in out))
    thin = [n for n, d in out if d < .08]
    if thin:
        print("!! joints with too little cover: " + ", ".join(thin))


def glow(on):
    import bpy
    for m in bpy.data.materials:
        if m.use_nodes:
            for node in m.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED" and node.inputs["Emission Color"].is_linked:
                    node.inputs["Emission Strength"].default_value = 3.0 if on else 0.0


def pose_sheet(stage, body, mats, name, tag):
    import bpy

    import look
    stage.studio(False)
    man = stage.block_player()
    rows, row = [], []
    for pose, m in mats.items():
        for o in body:
            o.matrix_world = m[o.name]
        for o in body:
            o.hide_render = hidden(o.name, pose in BARE)
        glow(pose in BARE)
        bpy.context.view_layer.update()
        pts = stage.corners([o for o in body if not o.hide_render])
        for o in body:
            low = float(stage.corners([o])[:, 2].min())
            if low < -.15:
                print(f"!! pose {pose}: {o.name} {low:.2f} under the floor")
        turn = 48
        stage.stand(man, stage.beside(pts, turn), turn)
        stage.frame(np.concatenate([pts, stage.man_points(man)]), turn, 10, 900, 860)
        row.append(stage.titled(look.shoot(900, 860), pose + (", phase 2" if pose in BARE else "")))
        if len(row) == 4:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    for o in body:
        o.hide_render = False
    stage.save([[stage.caption(f"{name}: posed test frames", 900 * 4, 60)]] + rows, tag)


def head_sheet(stage, body, tag, name):
    import look
    stage.studio(False)
    rows = []
    for phase2 in (False, True):
        shown = [o for o in body if not hidden(o.name, phase2)]
        glow(phase2)
        for o in body:
            o.hide_render = o not in shown
        row = []
        for title, turn, down in (("front", 0, 0), ("three quarter", 32, 4), ("root side", -52, 4), ("back", 160, 8)):
            stage.frame(np.array([(x, y, z) for x in (-.9, .7) for y in (-.3, .3) for z in (5.85, 8.1)], float), turn, down, 800, 900)
            row.append(stage.titled(look.shoot(800, 900), f"{title}, phase {2 if phase2 else 1}"))
        rows.append(row)
    for o in body:
        o.hide_render = False
    stage.save([[stage.caption(f"{name}: the two heads", 800 * 4, 60)]] + rows, tag)


def inside(args):
    import bpy

    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "vaelith", "vaelith.blend"))
    with open(os.path.join(stage.OUT, "vaelith", "vaelith.rig.json")) as f:
        card = json.load(f)
    body = [bpy.context.scene.objects[p] for p in card["parts"]]
    only = args[args.index("--only") + 1].split(",") if "--only" in args else ("sheet", "close", "poses", "phase2", "head")
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    name = f"Vaelith, {card['tris']} triangles"
    rig = solver(card)
    mats = {n: matrices(rig, p) for n, p in POSES.items()}
    cover()

    def wear(pose):
        for o in body:
            o.matrix_world = mats[pose][o.name] if pose else Matrix()
        bpy.context.view_layer.update()
    def phase(phase2):
        glow(phase2)
        shown = [o for o in body if not hidden(o.name, phase2)]
        for o in body:
            o.hide_render = o not in shown
        return shown
    if "sheet" in only:
        wear("standing")
        stage.sheet(phase(False), name + ", phase 1, on guard", "vaelith" + end)
    if "phase2" in only:
        wear("standing")
        stage.sheet(phase(True), name + ", phase 2: the helm split, the bandage gone", "vaelith_phase2" + end)
    if "close" in only:
        wear(None)
        stage.close_sheet(phase(False), name, "vaelith_close" + end)
    if "head" in only:
        wear(None)
        head_sheet(stage, body, "vaelith_head" + end, name)
    if "poses" in only:
        phase(False)
        pose_sheet(stage, body, mats, name, "vaelith_poses" + end)

if __name__ == "__main__":
    inside(sys.argv[sys.argv.index("--") + 1:])
