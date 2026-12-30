"""The Silk Matron (docs/combat/CREATURES.md 2.14), the hive queen of Hushcomb Isle. She was a silk keeper's bred queen:
her wings were clipped with shears, an iron yoke with a tally plate was riveted round her neck and she was shipped in a
crate that broke at sea. On the island she grew through the yoke, snapped its chain, and an orchard tree grew into her
flank because she never walked again. She wears a torn veil of her own silk and hides her face behind a chitin mask.

    python3 art/mobs/silk_matron_build.py               model, two texture sets, FBX, rig
    python3 art/mobs/stage.py silk_matron --only sheet,close
    python3 art/mobs/silk_matron_stage.py               the posed frames

Blender space: x her left, -y her front, z up, the floor at 0. 1 unit 1 stud."""
import math
import sys

import numpy as np
from mathutils import Matrix, Vector

import parts_kit as K
import pbr
from pbr import Creature, rgb
from shapes import Soft, curve, join, lathe, rot, sheet, tube, turned

# run as a script, pbr.py is __main__ and `import pbr` is a second copy: both need the new surfaces
for _module in (pbr, sys.modules.get("__main__")):
    if hasattr(_module, "SURFACES"):
        _module.SURFACES.setdefault("membrane", dict(rough=.42, metal=0, locks=(14, .45, .085, .030, .07, .0, 1), speck=.05))
        _module.SURFACES.setdefault("silk", dict(rough=.55, metal=0, locks=(22, 1.3, .050, .016, .06, .05, 2), speck=.03))
        _module.SURFACES.setdefault("glossy", dict(rough=.28, metal=0, locks=(7, .55, .14, .018, .05, .0, 1), speck=.03))

CHITIN, CHITIN_LIGHT = rgb(52, 36, 30), rgb(112, 80, 54)
MEMBRANE, CREASE = rgb(176, 152, 118), rgb(86, 54, 42)
FUR, MASK, SILK = rgb(218, 206, 180), rgb(226, 216, 194), rgb(204, 200, 186)
GOLD, GILT, IRON = rgb(196, 146, 64), rgb(185, 138, 62), rgb(62, 58, 58)
WOOD, EDGE, EGG = rgb(94, 76, 60), rgb(222, 212, 184), rgb(214, 182, 112)
EYE = rgb(10, 8, 9)
GLOW = np.array((.95, .55, .14))

# the four segments of the abdomen: centre and radii of each
BODY = (((0, 3.0, 3.5), (2.7, 2.7, 2.9)), ((0, 6.2, 4.25), (4.15, 3.3, 4.0)),
        ((0, 10.3, 4.35), (4.4, 3.4, 4.1)), ((0, 14.0, 3.35), (3.25, 3.1, 2.95)))


def mirror_point(p):
    return (-p[0], p[1], p[2])


def V(*p):
    return Vector(p)


def blob(c, r, seg=10, rings=7):
    """A clean ellipsoid."""
    prof = [(math.sin(math.pi * i / rings), -math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    prof[0], prof[-1] = (0, -1), (0, 1)
    v, f = lathe(prof, seg)
    r = (r, r, r) if np.isscalar(r) else r
    return [(c[0] + p[0] * r[0], c[1] + p[1] * r[1], c[2] + p[2] * r[2]) for p in v], f


def spike(base, tip, r, seg=5):
    b, t = V(*base), V(*tip)
    return K.taper([b, b.lerp(t, .5), t], [r, r * .6, 0], K.circle(seg, .7))


def seg_limb(a, b, radii, seg=9, flat=.85, bow=(0, 0, 0), n=None):
    """A length of chitin from a to b, its thickness given along it."""
    a, b, bow = V(*a), V(*b), V(*bow)
    n = n or len(radii)
    pts = [a.lerp(b, i / (n - 1)) + bow * math.sin(math.pi * i / (n - 1)) for i in range(n)]
    return K.taper(pts, list(radii), K.circle(seg, flat), tip=False)


# ---------------------------------------------------------------- the abdomen

def body_field(i):
    c, r = BODY[i]
    s = Soft(mirror=False)
    s.ball(c, r, .1)
    if i == 0:
        s.ball((0, .7, 4.35), (.75, 1.2, .75), .5)
    # it lies on the floor under its own weight
    s.box((0, c[1], -3.0), (8, 6, 3.05), .3, .5, cut=True)
    # the folds between the eggs: rings cut round the membrane
    for dy in (-1.5, .1, 1.6):
        y = c[1] + dy
        k = math.sqrt(max(1 - (dy / r[1]) ** 2, .05))
        ring = [(math.cos(a) * r[0] * k * 1.02, y + .2 * math.sin(a * 3), c[2] + math.sin(a) * r[2] * k * 1.02) for a in np.linspace(math.radians(-150), math.radians(-30), 9)]
        for a, b in zip(ring, ring[1:]):
            s.bone(a, b, .2, .2, .25, cut=True)
    return s


def surface_at(i, y, theta, lift=0.0):
    """A point on segment i at y, theta from straight up."""
    c, r = BODY[i]
    k = math.sqrt(max(1 - ((y - c[1]) / r[1]) ** 2, .02))
    return (c[0] + (r[0] * k + lift) * math.sin(theta), y, c[2] + (r[2] * k + lift) * math.cos(theta))


def plate(i, y0, y1, wide, lift=.12, seed=0, notch=.25):
    """A back plate: a saddle of chitin lying over a segment, its rear edge scalloped and lifted. Returns plate, rim."""
    rows, cols = 4, 13
    th = np.linspace(-math.radians(wide), math.radians(wide), cols)
    grid, rear = [], []
    for k in range(rows):
        u = k / (rows - 1)
        row = []
        for j, t in enumerate(th):
            edge = 1 - (abs(t) / math.radians(wide)) ** 2
            scallop = notch * abs(math.sin(j / (cols - 1) * math.pi * 2))
            y = y0 + (y1 - y0 - scallop) * u * (.35 + .65 * math.sqrt(max(edge, 0)))
            ridge = .28 * math.exp(-(t / .16) ** 2)
            row.append(surface_at(i, y, t, lift + (.05, .18, .28, .50)[k] + ridge))
        grid.append(row)
        if k == rows - 1:
            rear = row
    rim = K.taper(rear, [.06] + [.15] * (cols - 2) + [.06], K.circle(5, .9), tip=False)
    return sheet(grid, -.34), rim


def egg_cluster(i, y, theta, n, r, seed):
    """Eggs glued to segment i round (y, theta)."""
    rnd = np.random.default_rng(seed)
    c, rad = BODY[i]
    out = []
    for k in range(n):
        ang, d = k * 2.4, r * 1.45 * math.sqrt(k)
        yy = y + math.cos(ang) * d
        th = theta + math.sin(ang) * d / rad[0]
        size = r * rnd.uniform(.82, 1.15)
        out.append(blob(surface_at(i, yy, th, size * .45), (size, size, size * 1.18), 6, 4))
    return join(*out)


def egg_net(i, y, theta, n, r, seed):
    """The silk that holds a cluster to her flank: strands crossing over the eggs."""
    rad, far = BODY[i][1], r * 1.45 * math.sqrt(n - 1) + .45
    out = []
    for turn in (.75, -.7):
        for shift in (-.5, .05, .55):
            pts = []
            for u in np.linspace(-1, 1, 7):
                a = u * math.sqrt(1 - shift * shift) * far
                b = shift * far + .18 * math.sin(u * 4 + seed + shift * 7)
                dy, dt = a * math.cos(turn) - b * math.sin(turn), a * math.sin(turn) + b * math.cos(turn)
                high = .03 + r * 1.55 * math.sqrt(max(1 - (math.hypot(a, b) / far) ** 2, 0))
                pts.append(V(*surface_at(i, y + dy, theta + dt / rad[0], high)))
            out.append(K.taper(pts, [.13] + [.07] * 5 + [.13], K.circle(3, .8), tip=False))
    return join(*out)


def tail():
    """The last of her: a ridged, tapering insect tail ending in short dark spinnerets. Returns rings, spinnerets."""
    path = [V(*p) for p in curve([(0, 15.6, 2.9), (0, 17.2, 2.5), (0, 18.4, 1.75), (0, 19.3, 1.15)], 16)]
    wide = [(2.1 - 1.72 * i / 15) * (1.0 if i % 3 else .76) for i in range(16)]
    rings = K.taper(path, wide, K.circle(12, .88), tip=False)
    end = path[-1]
    tips = [spike(tuple(end + V(x * .55, -.15, z * .55)), tuple(end + V(x, y, z)), .19, 4)
            for x, y, z in ((0, .95, -.05), (.42, .62, .24), (-.42, .66, .2), (.3, .55, -.36), (-.32, .5, -.34))]
    return rings, join(*tips)


def anchor(top, foot, wide):
    """A silk stay from her side to the ground: a fan of silk at both ends, a cable between."""
    t, f = V(*top), V(*foot)
    d = f - t
    side = d.cross(V(0, 0, 1)).normalized()
    if side.length < .5:
        side = V(0, 1, 0)
    pts = [t + d * u + V(0, 0, -.5 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 9)]
    cable = K.taper(pts, [wide * w for w in (.75, .45, .27, .2, .18, .2, .27, .45, .75)], K.circle(6, .6), tip=False)
    out = [cable]
    for end, way in ((0, 1), (8, -1)):
        for s in (-1, 1):
            base = pts[end]
            far = pts[end + way * 3]
            out.append(K.taper([base + side * s * wide * 2.2, base.lerp(far, .5) + side * s * wide * .5, far], [wide * .34, wide * .22, wide * .1], K.circle(4, .6), tip=False))
    low = f + V(0, 0, .02)
    for turn in (0,):
        across = Matrix.Rotation(turn, 3, "Z") @ side
        grid = []
        for k, (u, wid) in enumerate(((0, 2.6), (.1, 1.2), (.22, .35), (.3, .12))):
            mid = low.lerp(pts[8 - 3], u * 2.2) if k else low
            grid.append([tuple(mid + across * wide * wid * (j / 2 - 1) + V(0, 0, .35 * (abs(j - 2) == 2) * (k == 0))) for j in range(5)])
        out.append(sheet(grid, .08))
    return join(*out)


def orchard():
    """A dead apple tree that grew into her left flank: trunk, three boughs, and the cocoons hung in it."""
    trunk = [(3.3, 9.6, 5.6), (4.9, 10.0, 7.4), (5.3, 10.6, 9.6), (6.4, 11.0, 11.6), (6.2, 11.6, 13.6)]
    wood = [K.taper(curve(trunk, 11), [1.15, 1.0, .82, .76, .72, .66, .58, .50, .42, .32, .12], K.circle(8, .9), tip=False)]
    for pts, r in (([(5.2, 10.5, 9.2), (7.2, 9.0, 10.6), (8.4, 8.2, 12.4), (8.2, 7.4, 14.0)], .5),
                   ([(6.2, 10.9, 11.3), (4.8, 12.6, 12.6), (4.6, 13.8, 14.6), (3.6, 14.2, 15.6)], .42),
                   ([(8.2, 8.4, 12.0), (9.6, 8.6, 12.6), (10.4, 8.0, 13.8)], .26),
                   ([(6.4, 11.4, 12.6), (7.8, 12.2, 13.4), (8.2, 12.4, 15.2)], .24)):
        wood.append(K.taper(curve(pts, 8), [r * (1 - i / 9) for i in range(8)], K.circle(6, .9)))
    # roots that went into her
    for pts in ([(4.6, 9.9, 7.0), (3.6, 8.4, 7.4), (2.4, 7.4, 7.9)], [(4.4, 10.2, 6.6), (4.4, 11.8, 5.2), (3.8, 12.9, 4.4)]):
        wood.append(K.taper(curve(pts, 7), [.55, .48, .4, .34, .28, .2, .1], K.circle(6, .9), tip=False))
    cocoons, stems = [], []
    for top, long, r in (((8.3, 7.6, 13.4), 2.6, .72), ((4.0, 14.0, 14.9), 2.0, .58), ((9.9, 8.3, 12.9), 1.7, .46)):
        t = V(*top)
        z0 = t.z - .55
        stems.append(K.taper([t, t - V(0, 0, .65)], [.14, .14], K.circle(5), tip=False))
        v, f = lathe([(0, -1), (.55, -.86), (.90, -.55), (1.0, -.1), (.86, .45), (.52, .82), (0, 1)], 9)
        cocoons.append(([(t.x + p[0] * r, t.y + p[1] * r, z0 - long / 2 + p[2] * long / 2) for p in v], f))
    # silk slung from the boughs down to her back, ragged
    webs = []
    for a0, a1, b0, b1 in (((5.4, 10.6, 10.4), (8.0, 8.6, 12.0), (2.4, 9.0, 8.0), (4.0, 7.2, 7.4)),
                           ((5.8, 10.9, 11.0), (4.7, 13.0, 13.0), (2.0, 11.6, 8.2), (2.2, 13.8, 6.2))):
        grid = []
        for k in range(5):
            u = k / 4
            row = []
            for j in range(7):
                w = j / 6
                p = V(*a0).lerp(V(*a1), w).lerp(V(*b0).lerp(V(*b1), w), u)
                p += V(0, 0, -1.0 * math.sin(math.pi * u) * math.sin(math.pi * w) - .3 * math.sin(w * 17) * math.sin(math.pi * u))
                row.append(tuple(p))
            grid.append(row)
        webs.append(sheet(grid, .07))
    return join(*wood), join(*cocoons), join(*stems, *webs)


# ---------------------------------------------------------------- the front of her

# the head is modelled small and set on her neck larger and higher
GROW = 1.32
HEAD = Matrix.Translation((0, -3.55, 13.3)) @ Matrix.Scale(GROW, 4) @ Matrix.Translation((0, 3.3, -12.2))


class Grown(Soft):
    """A field moved and scaled by HEAD."""

    def __init__(self, field):
        self.field, self.mirror = field, False
        self.back = np.array(HEAD.inverted())
        box = [HEAD @ Vector((x, y, z)) for x in (-field.high[0], field.high[0]) for y in (field.low[1], field.high[1]) for z in (field.low[2], field.high[2])]
        self.low, self.high = np.array([min(p[i] for p in box) for i in range(3)]), np.array([max(p[i] for p in box) for i in range(3)])

    def value(self, P):
        return self.field.value(P @ self.back[:3, :3].T + self.back[:3, 3]) * GROW


def thorax_field():
    s = Soft(mirror=True)
    s.ball((0, .1, 4.5), (.68, .9, .68), .2)              # the wasp waist
    s.limb((0, -.3, 5.0), (0, -1.9, 7.3), .62, 1.15, .3, .9)
    s.ball((0, -2.6, 9.0), (1.7, 1.45, 2.0), .8)
    s.ball((0, -3.0, 10.8), (1.95, 1.35, 1.5), .7)
    s.ball((1.6, -2.8, 11.1), (1.1, 1.05, 1.15), .6)      # shoulder
    s.bone((0, -4.2, 7.5), (0, -4.3, 10.4), .14, .2, .5)  # keel
    for z, y in ((6.6, -2.7), (7.8, -3.45), (9.1, -3.95)):
        s.bone((0, y - .2, z - .2), (1.55, y + 1.2, z + .45), .17, .12, .18, cut=True)
    return s


def mantle_field():
    """The core of the moth's collar; the locks over it make its edge."""
    s = Soft()
    s.ball((0, -2.75, 11.75), (2.0, 1.55, .75), .5)
    for k in range(12):
        a = math.tau * (k + .5) / 12
        sx, sy = math.sin(a), -math.cos(a)
        s.ball((sx * 1.55, -2.85 + sy * 1.2, 11.75 - .5 * (sy < -.7)), (.8, .75, .65), .6)
    return s


def mantle_locks():
    """Two rows of locks, long at the back and sides, short under the throat."""
    out = []
    rnd = np.random.default_rng(5)
    for row, (count, rx, ry, z, wide) in enumerate(((14, 1.75, 1.4, 12.25, 1.1), (15, 2.0, 1.6, 11.75, 1.25))):
        for k in range(count):
            a = math.tau * (k + .5 * row + .25) / count
            sx, sy = math.sin(a), -math.cos(a)
            drop = rnd.uniform(.8, 1.4) + max(sy, 0) * (.6 + row * 1.0)
            if sy < -.75:
                drop *= .6
            root = V(sx * rx * .7, -2.85 + sy * ry * .7, z + .15)
            mid = V(sx * rx * 1.2, -2.85 + sy * ry * 1.25, z - drop * .25)
            end = V(sx * rx * 1.34 + rnd.uniform(-.15, .15), -2.85 + sy * ry * 1.42, z - drop)
            out.append(K.fur_clump([root, mid, end], wide, .3, 5, tuple(V(sx, sy, .25).normalized())))
    return join(*out)


def head_field():
    s = Soft(mirror=True)
    s.ball((0, -3.55, 13.1), (1.15, 1.1, 1.3), .2)
    s.limb((0, -3.0, 11.6), (0, -3.5, 12.8), .8, .75, .4)
    s.limb((0, -3.9, 12.6), (0, -4.7, 11.7), .72, .3, .4, .8)
    # the sockets the eyes sit in, under the mask's edge
    s.ball((.92, -4.45, 12.95), (.62, .55, .8), .2, cut=True)
    return s


def mask():
    """A long shield of bone chitin, split down the middle. No mouth, no holes: the eyes are beside it."""
    # z, half width, y of the middle
    rows = ((14.75, .25, -4.05), (14.45, .95, -4.55), (13.9, 1.12, -4.92), (13.25, .74, -5.02), (12.55, .60, -5.08),
            (11.9, .46, -5.12), (11.25, .22, -5.12), (10.75, .03, -5.0))
    halves = []
    for s in (1, -1):
        grid = []
        for z, half, y in rows:
            grid.append([(s * (.035 + half * u), y + half * .62 * u ** 2 + (.0 if u else -.04), z - .15 * u) for u in (0, .25, .5, .75, 1)])
        halves.append(sheet(grid, -.2 * s))
    brow = [(-1.3, -4.1, 14.35), (-.7, -4.75, 14.75), (0, -4.6, 14.5), (.7, -4.75, 14.75), (1.3, -4.1, 14.35)]
    halves.append(K.taper(curve(brow, 9), [.05, .16, .22, .2, .16, .2, .22, .16, .05], K.circle(6, .8), tip=False))
    return join(*halves)


def eyes():
    """Five small black eyes a side, deep beside the mask. Uneven, like a spider's."""
    out = []
    for x, y, z, r in ((.93, -4.42, 13.45, .24), (1.02, -4.34, 12.98, .2), (.80, -4.55, 12.6, .17), (1.14, -4.04, 13.3, .14), (.64, -4.66, 12.2, .12)):
        for s in (1, -1):
            out.append(blob((x * s, y, z), r, 7, 5))
    return join(*out)


def palps():
    out = []
    for s in (1, -1):
        out.append(K.taper(curve([(s * .55, -4.4, 12.0), (s * .85, -5.0, 11.2), (s * .55, -5.25, 10.3), (s * .2, -5.1, 9.8)], 8),
                           [.22, .22, .2, .18, .16, .13, .09, 0], K.circle(6, .8)))
    return join(*out)


def horn_crest():
    """A low crown of the mask's own chitin."""
    out = []
    for x, lean, long, r in ((0, 0, 1.5, .3), (.55, .55, 1.15, .24), (-.55, -.55, 1.15, .24)):
        out.append(K.horn([(x, -4.0, 14.2), (x + lean * .5, -4.05, 14.2 + long * .6), (x + lean, -3.6, 14.2 + long)], r, 0, 7, 7))
    return join(*out)


# z, y, half width
VEIL_ROWS = ((16.5, -3.95, .8), (16.7, -2.75, 1.25), (14.3, -1.35, 2.15), (12.5, -.35, 2.95), (11.0, .35, 3.15),
             (9.4, .85, 2.85), (7.8, 1.2, 2.45), (6.3, 1.4, 2.0))


def veil(lo, hi, u0=-1.0, u1=1.0, end=None, seed=3, cols=13):
    """Her own silk from the crown down her back, with deep folds. Below the hood it is torn into strips: end is the row
    where this strip stops, and its hem there is ragged."""
    rnd = np.random.default_rng(seed)
    grid = []
    hem = rnd.uniform(-.1, 2.0, cols)
    hem[1::2] *= -.3
    for k in range(lo, hi):
        z, y, half = VEIL_ROWS[k]
        row = []
        for j in range(cols):
            u = u0 + (u1 - u0) * j / (cols - 1)
            edge_wave = 1 + .2 * math.sin(k * 2.3 + (u > 0))
            if (u1 - u0) < 1:      # a strip narrows as it falls
                middle = (u0 + u1) / 2
                u = middle + (u - middle) * (1 - .55 * max(k - 3, 0) / 4) + middle * .05 * max(k - 3, 0)
            fold = .42 * math.cos(u * math.pi * 4) * min(k / 2.5, 1)
            wrap = -abs(u) ** 2.2 * (1.7 if k < 3 else .9)
            zz = z - .5 * u * u * (k < 4)
            if k == end:
                zz = z + hem[j] - .6
            row.append((u * half * edge_wave, y + fold + wrap, zz))
        grid.append(row)
    return sheet(grid, .09)


def feeler(path, barbs_from, barbs_to, wide, n=10, side_turn=28, start=0.0, total=1.0, s=1, broken=()):
    """A length of a feather feeler: a stem with a row of flat barbs on each side."""
    pts = [V(*p) for p in curve(path, n)]
    stem = K.taper(pts, [barbs_from + (barbs_to - barbs_from) * i / (n - 1) for i in range(n)], K.circle(6, .85), tip=False)
    comb = []
    for i in range(n):
        u = start + total * i / (n - 1)
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = d.cross(V(0, -1, 0)).normalized()
        side.rotate(Matrix.Rotation(math.radians(side_turn * s), 3, d))
        length = wide * (.35 + .65 * math.sin(math.pi * min(u * .86 + .1, 1)))
        for j, sg in enumerate((1, -1)):
            if (i, sg) in broken or (start == 0 and i == 0):
                continue
            root = pts[i]
            mid = root + side * sg * length * .55 + d * length * .28
            tip = root + side * sg * length * .95 + d * length * .72
            normal = d.cross(side).normalized()
            comb.append(K.taper([root, mid, tip], [1.0, .82, .25], K.rect(.40, .13, .04), up=tuple(normal), tip=False))
    return stem, join(*comb)


FEELER_L = (((.75, -4.3, 16.15), (2.1, -4.7, 17.8), (3.9, -5.0, 18.9)), ((3.9, -5.0, 18.9), (5.7, -5.4, 20.1), (8.1, -5.4, 20.5)))
FEELER_R = (((-.75, -4.3, 16.15), (-2.3, -4.8, 17.6), (-4.2, -5.3, 18.5)), ((-4.2, -5.3, 18.5), (-5.4, -5.8, 19.1), (-6.2, -6.1, 19.1)))


# the forelegs: hip, elbow, wrist, tip of the blade
FORE = ((1.55, -2.9, 10.5), (7.0, -2.8, 14.4), (7.2, -7.2, 9.4), (5.9, -11.2, .25))
MID = ((2.0, 1.2, 4.4), (8.6, -.6, 10.2), (11.0, -1.8, 3.4), (11.6, -2.6, .15))
HIND = ((2.8, 4.4, 4.2), (8.8, 7.8, 10.4), (10.9, 11.2, 3.5), (11.4, 13.0, .15))


def blade():
    """The stabbing tibia: a long hooked sabre of chitin, pale along its inner edge, with teeth."""
    _, _, wrist, tip = FORE
    w, t = V(*wrist), V(*tip)
    pts = curve([w, w.lerp(t, .3) + V(.25, -.95, .1), w.lerp(t, .68) + V(.1, -1.0, 0), t], 13)
    widths = [.6, .72, .95, 1.1, 1.14, 1.1, 1.02, .92, .8, .65, .47, .27, 0]
    # deep front to back, thin side to side
    sec = [(0, -1.0), (.26, -.35), (.34, .25), (.14, .75), (0, .9), (-.14, .75), (-.34, .25), (-.26, -.35)]
    body = K.taper(pts, widths, sec, up=(0, -1, .35))
    edge, teeth = [], []
    for i, p in enumerate(pts):
        p = V(*p)
        a, b = V(*pts[max(i - 1, 0)]), V(*pts[min(i + 1, len(pts) - 1)])
        d = (b - a).normalized()
        inner = V(0, 1, -.3)
        inner = (inner - d * inner.dot(d)).normalized()
        edge.append(p + inner * widths[i] * .84)
        if 1 <= i <= 9 and i % 2:
            teeth.append(spike(p + inner * widths[i] * .6, p + inner * (widths[i] + .85) - d * .1 + d * .45, .2))
    edge_line = K.taper(edge, [.08] + [.15] * 10 + [.09, 0], K.circle(5, .8))
    return body, join(edge_line, *teeth)


def leg_parts(pts, r_up, r_shin):
    hip, knee, ankle, foot = [V(*p) for p in pts]
    upper = join(seg_limb(hip, knee, (r_up * .7, r_up, r_up * .9, r_up * .68, r_up * .55, r_up * .7), bow=(0, 0, .25)),
                 blob(tuple(hip), r_up * 1.02, 8, 6), blob(tuple(knee), r_up * .86, 8, 6))
    d = (ankle - knee).normalized()
    out_way = V(1, 0, 0)
    out_way = (out_way - d * out_way.dot(d)).normalized()
    spikes = [spike(knee.lerp(ankle, u) + out_way * r_shin * .5, knee.lerp(ankle, u) + out_way * (r_shin + .75) + d * .5, .17) for u in (.3, .52, .74)]
    shin = join(seg_limb(knee, ankle, (r_shin * .8, r_shin * 1.15, r_shin, r_shin * .72, r_shin * .52, r_shin * .6)),
                blob(tuple(ankle), r_shin * .72, 8, 6), *spikes)
    way = (foot - ankle).normalized()
    claws = []
    flat = V(foot.x - ankle.x, foot.y - ankle.y, 0).normalized()
    across = flat.cross(V(0, 0, 1))
    for s in (1, -1):
        claws.append(K.claw(tuple(foot + V(0, 0, .28)), 1.0, .2, tuple(flat + across * s * .55), (0, 0, -1), .55))
    tarsus = join(seg_limb(ankle, foot.lerp(ankle, .08) + V(0, 0, .15), (r_shin * .58, r_shin * .62, r_shin * .42, r_shin * .52, r_shin * .34, r_shin * .42)),
                  blob(tuple(foot + V(0, 0, .28)), .34, 7, 5), *claws)
    return upper, shin, tarsus


def wing():
    """What the shears left: the root of a moth's wing, cut off straight, its end frayed and split."""
    front = curve([(1.3, -1.9, 10.9), (3.4, -1.0, 12.3), (5.6, .2, 12.7), (7.4, 1.4, 12.1)], 7)
    back = curve([(1.1, -1.5, 10.0), (2.4, -.4, 9.8), (4.0, .9, 9.0), (5.8, 2.4, 8.8)], 7)
    fray = (0, .9, .15, 1.6, .3, 1.0, .1)
    rows = []
    for k in range(7):
        u = k / 6
        row = []
        for j in range(8):
            w = j / 7
            a, b = V(*front[min(int(w * 6), 5)]).lerp(V(*front[min(int(w * 6), 5) + 1]), w * 6 - min(int(w * 6), 5)), V(*back[min(int(w * 6), 5)]).lerp(V(*back[min(int(w * 6), 5) + 1]), w * 6 - min(int(w * 6), 5))
            p = a.lerp(b, u)
            if j == 7:
                p += (V(*front[5]).lerp(V(*back[5]), u) - p).normalized() * fray[k]
            row.append(tuple(p + V(0, .35 * math.sin(u * math.pi * 3) * w + .5 * w * w - 1.1 * math.sin(u * math.pi) * w, .08 * math.sin(w * 7 + u * 5))))
        rows.append(row)
    veins = [K.taper(front, [.34, .3, .27, .22, .18, .12, 0], K.circle(5, .8))]
    for end in (2, 4):
        mid = [V(*rows[end][j]) for j in range(8)]
        veins.append(K.taper([V(*rows[0][0]).lerp(mid[0], .5), mid[2], mid[4], mid[5]], [.2, .15, .09, 0], K.circle(4, .8)))
    return sheet(rows, .1), join(*veins)


def yoke():
    """The keeper's collar and tally: iron round the neck of the chest, grown into, and the chain that held it."""
    band, trim, nails = [], [], []
    ring = lambda z, rx, ry: [(math.sin(a) * rx, -2.75 - math.cos(a) * ry, z + .55 * max(0, -math.cos(a)) * -1) for a in np.linspace(0, math.tau, 25)]
    band.append(K.iron_band(ring(9.5, 2.0, 1.78), .72, .26, 22))
    for dz in (-.36, .36):
        trim.append(K.iron_band(ring(9.5 + dz, 2.06, 1.86), .13, .1, 18))
    for a in (-.9, -.42, .42, .9):
        nails.append(blob((math.sin(a) * 2.1, -2.75 - math.cos(a) * 1.9, 9.5 - .55 * math.cos(a)), .2, 7, 5))
    # the tally plate
    tag = lathe([(0, -.12), (.82, -.12), (.95, 0), (.82, .12), (0, .14)], 6)
    tag = turned(tag, Matrix.Translation((0, -4.9, 7.9)) @ rot(84, 0, 0) @ rot(0, 0, 30))
    mark = [K.taper([(x, -5.07, z) for x, z in line], [.09] * len(line), K.circle(5), tip=False)
            for line in ([(-.42, 8.25), (-.42, 7.55)], [(-.14, 8.3), (-.14, 7.5)], [(.14, 8.3), (.14, 7.5)], [(.42, 8.25), (.42, 7.55)], [(-.62, 7.65), (.62, 8.15)])]
    return join(*band), join(*trim, *nails, tag, *mark)


def torus(centre, major, minor, turn, seg=10, side=5):
    verts, faces = [], []
    for i in range(seg):
        out = V(math.cos(math.tau * i / seg), math.sin(math.tau * i / seg), 0)
        for j in range(side):
            a = math.tau * j / side
            verts.append(tuple(out * (major + math.cos(a) * minor) + V(0, 0, math.sin(a) * minor)))
    for i in range(seg):
        for j in range(side):
            a, b = i * side + j, i * side + (j + 1) % side
            c, d = (i + 1) % seg * side + (j + 1) % side, (i + 1) % seg * side + j
            faces.append((a, d, c, b))
    m = Matrix.Translation(centre) @ turn
    return [tuple(m @ V(*p)) for p in verts], faces


def chain():
    out = []
    pts = curve([(1.55, -4.2, 8.95), (2.1, -4.7, 7.2), (2.5, -5.0, 5.5), (2.3, -5.3, 3.9)], 6)
    for i, p in enumerate(pts):
        turn = rot(90, 0, 0) if i % 2 else rot(0, 90, 0)
        stretch = Matrix.Diagonal((1.0, 1.45, 1, 1)) if i % 2 else Matrix.Diagonal((1.45, 1.0, 1, 1))
        out.append(torus(p, .34, .12, turn @ stretch, 8, 4))
    return join(*out)


# ---------------------------------------------------------------- the creature

FRONT = ("Thorax", "Neck", "Head", "Feeler1L", "Feeler2L", "Feeler1R", "Feeler2R", "Veil1", "Veil2", "Chain", "WingL", "WingR",
         "ForeUpperL", "ForeShinL", "ForeBladeL", "ForeUpperR", "ForeShinR", "ForeBladeR")


def creature():
    c = Creature("SilkMatron", "silk_matron", (0, 2.0, 5.0), (0, -4.5, 13.0))
    for name, surface, colour in (("chitin", "glossy", CHITIN), ("shell", "chitin", CHITIN), ("membrane", "membrane", MEMBRANE),
                                  ("fur", "mane", rgb(184, 168, 140)), ("mask", "bone", MASK), ("eye", "eye", EYE), ("silk", "silk", SILK),
                                  ("gold", "gold", GILT), ("iron", "iron", IRON), ("wood", "wood", WOOD), ("edge", "horn", EDGE),
                                  ("feather", "feather", GOLD), ("egg", "membrane", EGG), ("wing", "silk", rgb(140, 112, 84))):
        c.material(name, surface, colour)

    # abdomen
    for i in range(4):
        part = f"Body{i + 1}"
        c.soft(part, "membrane" if i < 3 else "shell", body_field(i), (540, 770, 770, 560)[i], .17, 70)
    for i, y0, y1, wide, lift in ((0, 1.0, 4.4, 66, .15), (1, 4.2, 6.8, 74, .12), (1, 6.3, 8.9, 78, .18), (2, 8.6, 11.2, 78, .14),
                                  (2, 10.8, 13.1, 72, .18), (3, 12.6, 15.3, 96, .16), (3, 14.6, 16.7, 118, .22)):
        slab, rim = plate(i, y0, y1, wide, lift)
        c.mesh(f"Body{i + 1}", "shell", slab, 55)
        c.mesh(f"Body{i + 1}", "gold", rim, 60)
    for part, args in (("Body2", (1, 6.6, -1.75, 11, .72, 1)), ("Body3", (2, 10.6, -1.9, 7, .62, 2)), ("Body3", (2, 10.6, 1.8, 9, .68, 3))):
        c.mesh(part, "egg", egg_cluster(*args), 85)
        c.mesh(part, "silk", egg_net(*args), 60)

    rings, spinnerets = tail()
    c.mesh("Sac", "shell", rings, 40)
    c.mesh("Sac", "chitin", spinnerets, 45)

    wood, cocoons, webs = orchard()
    c.mesh("Orchard", "wood", wood, 45, flow=lambda P: np.tile((.2, .1, 1.0), (len(P), 1)))
    c.mesh("Orchard", "silk", cocoons, 60)
    c.mesh("Orchard", "silk", webs, 70)

    c.mesh("Anchor1", "silk", anchor((-3.7, 5.6, 6.0), (-10.6, 4.2, .12), .55), 60)
    c.mesh("Anchor2", "silk", anchor((3.9, 11.2, 5.6), (10.4, 14.6, .12), .5), 60)
    c.mesh("Anchor3", "silk", anchor((-3.4, 12.4, 5.0), (-9.0, 16.8, .12), .5), 60)

    # front
    c.soft("Thorax", "shell", thorax_field(), 1030, .11, 60)
    band, trim = yoke()
    c.mesh("Thorax", "iron", band, 40)
    c.mesh("Thorax", "gold", trim, 45)
    c.soft("Thorax", "fur", mantle_field(), 360, .11, 70)
    c.mesh("Thorax", "fur", mantle_locks(), 55)
    c.mesh("Chain", "iron", chain(), 50)
    c.soft("Neck", "shell", Soft().limb((0, -2.9, 11.2), (0, -3.55, 13.4), 1.0, .85, .3), 148, .12, 60)

    c.soft("Head", "shell", Grown(head_field()), 600, .09, 60)
    for mat, shape, hard in (("mask", mask(), 45), ("eye", eyes(), 70), ("shell", palps(), 55), ("mask", horn_crest(), 45)):
        c.mesh("Head", mat, turned(shape, HEAD), hard)

    c.mesh("Veil1", "silk", veil(0, 3), 70)
    for k, (u0, u1, end) in enumerate(((-1.0, -.66, 6), (-.42, -.1, 7), (.14, .40, 5), (.66, 1.0, 6))):
        c.mesh("Veil1", "silk", veil(2, 5, u0, u1, end, 3 + k, 4), 70)
        c.mesh("Veil2", "silk", veil(4, end + 1, u0, u1, end, 3 + k, 4), 70)

    for side, path, s in (("L", FEELER_L, 1), ("R", FEELER_R, -1)):
        broken = () if side == "L" else ((2, 1), (3, 1), (7, -1))
        for k, piece in enumerate(path):
            thick = ((.36, .26), (.26, .12))[k] if side == "L" else ((.36, .27), (.27, .2))[k]
            stem, comb = feeler(piece, *thick, 2.5 if side == "L" else 2.3, 8 if k == 0 else 9, 25, k * .48, .52 if side == "L" or k == 0 else .3,
                                s, broken if k else ())
            part = f"Feeler{k + 1}{side}"
            c.mesh(part, "shell", stem, 60)
            c.mesh(part, "feather", comb, 35)
    # the snapped end of the right one
    end = V(*FEELER_R[1][2])
    for dx, dz in ((-.8, .5), (-.6, -.15), (-.3, .65)):
        c.mesh("Feeler2R", "edge", spike(tuple(end), tuple(end + V(dx, -.05, dz)), .17), 40)

    hip, elbow, wrist, tip = [V(*p) for p in FORE]
    c.mesh("ForeUpperL", "shell", join(seg_limb(hip, elbow, (.75, 1.0, .92, .7, .6, .72), 10, bow=(0, 0, .2)), blob(tuple(hip), 1.0, 9, 6), blob(tuple(elbow), .82, 9, 6)), 50)
    spikes = [spike(elbow.lerp(wrist, u) + V(.2, 0, -.2), elbow.lerp(wrist, u) + V(.55, .25, -1.35), .22) for u in (.25, .45, .65, .85)]
    c.mesh("ForeShinL", "shell", join(seg_limb(elbow, wrist, (.66, .92, .86, .66, .5, .62), 10), blob(tuple(wrist), .66, 9, 6), *spikes), 50)
    sabre, edge = blade()
    c.mesh("ForeBladeL", "chitin", sabre, 40)
    c.mesh("ForeBladeL", "edge", edge, 50)

    for name, pts, ru, rs in (("Mid", MID, .72, .52), ("Hind", HIND, .8, .56)):
        upper, shin, tarsus = leg_parts(pts, ru, rs)
        c.mesh(f"{name}UpperL", "shell", upper, 50)
        c.mesh(f"{name}ShinL", "shell", shin, 50)
        c.mesh(f"{name}FootL", "chitin", tarsus, 50)

    web, veins = wing()
    c.mesh("WingL", "wing", web, 60)
    c.mesh("WingL", "shell", veins, 55)

    joints(c)
    c.dense = {"Head": 1.9, "Thorax": 1.1, "ForeBladeL": 1.3, "Feeler1L": 1.1, "Feeler2L": 1.1, "Orchard": .9, "Anchor1": .6,
               "Anchor2": .6, "Anchor3": .6, "Body1": .9}
    c.flinch = ["Thorax", "Neck", "Head"]
    c.flow = flow
    c.paint = paint
    return c


def joints(c):
    j = c.joint
    j("Body1", "HumanoidRootPart", "Body1", (0, 2.6, 4.0))
    j("Body2", "Body1", "Body2", (0, 4.4, 4.2))
    j("Body3", "Body2", "Body3", (0, 8.3, 4.3))
    j("Body4", "Body3", "Body4", (0, 12.2, 4.0))
    j("Sac", "Body4", "Sac", (0, 15.8, 2.4))
    j("Orchard", "Body3", "Orchard", (3.3, 9.8, 6.0))
    j("Anchor1", "Body2", "Anchor1", (-3.7, 5.6, 6.0))
    j("Anchor2", "Body3", "Anchor2", (3.9, 11.2, 5.6))
    j("Anchor3", "Body4", "Anchor3", (-3.4, 12.4, 5.0))
    j("Thorax", "Body1", "Thorax", (0, .2, 4.5))
    j("Neck", "Thorax", "Neck", (0, -2.9, 11.3))
    j("Head", "Neck", "Head", (0, -3.55, 13.3))
    j("Chain", "Thorax", "Chain", (1.6, -4.25, 9.15))
    j("Veil1", "Head", "Veil1", (0, -3.0, 16.3))
    j("Veil2", "Veil1", "Veil2", (0, .35, 11.0))
    for side, path in (("L", FEELER_L), ("R", FEELER_R)):
        j("Feeler1" + side, "Head", "Feeler1" + side, path[0][0])
        j("Feeler2" + side, "Feeler1" + side, "Feeler2" + side, path[1][0])
    for side, flip in (("L", lambda p: tuple(p)), ("R", mirror_point)):
        j("Wing" + side, "Thorax", "Wing" + side, flip((1.3, -1.8, 10.4)))
        j("ForeHip" + side, "Thorax", "ForeUpper" + side, flip(FORE[0]))
        j("ForeElbow" + side, "ForeUpper" + side, "ForeShin" + side, flip(FORE[1]))
        j("ForeWrist" + side, "ForeShin" + side, "ForeBlade" + side, flip(FORE[2]))
        for name, pts, root in (("Mid", MID, "Body1"), ("Hind", HIND, "Body2")):
            j(f"{name}Hip{side}", root, f"{name}Upper{side}", flip(pts[0]))
            j(f"{name}Knee{side}", f"{name}Upper{side}", f"{name}Shin{side}", flip(pts[1]))
            j(f"{name}Ankle{side}", f"{name}Shin{side}", f"{name}Foot{side}", flip(pts[2]))
    for name in ("Wing", "ForeUpper", "ForeShin", "ForeBlade", "MidUpper", "MidShin", "MidFoot", "HindUpper", "HindShin", "HindFoot"):
        c.mirrors[name + "R"] = name + "L"


def flow(P, part, mat):
    out = np.tile((0, .35, -1.0), (len(P), 1))
    if part.startswith("Body") or part == "Sac":
        out = np.tile((1.0, 0, -.4), (len(P), 1))
        out[:, 0] = np.sign(P[:, 0] + 1e-6)
    elif mat == "feather":
        side = -1.0 if part.endswith("R") else 1.0
        out = np.tile((side, -.1, .8), (len(P), 1))
    return out


def paint(x):
    P = x.P
    n1 = x.noise(P, .55, 11, 3)
    n2 = x.noise(P, 1.9, 4, 3)
    n3 = x.noise(P, 5.5, 8, 2)

    def mix(mask_, colour, amount):
        a = np.clip(amount, 0, 1)[mask_][:, None]
        x.colour[mask_] = x.colour[mask_] * (1 - a) + np.array(colour) * a

    # chitin: near black brown, worn to amber on the high places
    shell = x.mat("shell", "chitin")
    mix(shell, rgb(30, 22, 24), (n1 - .42) * 3)
    mix(shell, CHITIN_LIGHT, (n2 - .56) * 4)
    mix(shell, CHITIN_LIGHT, np.clip(x.N[:, 2] - .55, 0, 1) * .9 * n1)
    # pale bands at every joint of the legs
    legs = x.on("MidShinL", "HindShinL", "ForeShinL")
    mix(shell & legs, rgb(178, 142, 96), (np.sin(P[:, 2] * 2.1) - .72) * 5)

    # the swollen abdomen: tight pale skin, dark in the folds, veined, eggs shining through
    skin = x.mat("membrane")
    ring = np.abs(np.sin((P[:, 1] + .35 * np.sin(P[:, 0] * 1.3 + P[:, 2])) * 2.0))
    mix(skin, CREASE, (.42 - ring) * 2.3)
    mix(skin, CREASE, (.62 - x.ao) * 1.6)
    vein = 1 - np.abs(x.noise(P, .8, 31, 3) - .5) * 24
    mix(skin, rgb(112, 62, 46), np.clip(vein, 0, 1) * .75)
    mix(skin, rgb(204, 182, 138), (n1 - .5) * 2.5)
    low = np.clip((2.8 - P[:, 2]) / 2.4, 0, 1)
    mix(skin, rgb(74, 58, 46), low * .85)
    eggs = x.noise(P, .95, 57, 2)
    lit = np.clip((eggs - .57) * 7, 0, 1) * np.clip((5.8 - P[:, 2]) / 2, 0, 1) * skin
    mix(skin, rgb(214, 156, 72), lit)
    x.glow += (lit * .3)[:, None] * GLOW
    x.wet[skin] = np.clip((.40 - ring) * 2 + low * .7, 0, 1)[skin]

    cluster = x.mat("egg")
    mix(cluster, rgb(120, 80, 40), (.75 - x.ao) * 2)
    mix(cluster, rgb(240, 214, 150), (n2 - .5) * 3)
    x.glow[cluster] += (np.clip(x.ao - .45, 0, 1) * .34)[cluster, None] * GLOW
    x.wet[cluster] = .18

    fur = x.mat("fur")
    mix(fur, rgb(136, 110, 82), np.clip((11.7 - P[:, 2]) / 2.0, 0, 1) * .8 + (.62 - x.ao) * 1.2)
    mix(fur, rgb(232, 222, 198), (n2 - .52) * 2.5)
    hair = x.noise(P * np.array((5.0, 5.0, 1.1)), 1.0, 67, 2)
    mix(fur, rgb(92, 72, 56), (.47 - hair) * 3.2)

    face = x.mat("mask")
    mix(face, rgb(138, 112, 86), (n1 - .46) * 2.6)
    mix(face, rgb(92, 70, 56), (14.3 - P[:, 2]) * .26 * np.clip(n2 * 1.7, 0, 1))
    # dark seam down the middle and two tear lines from where eyes would be
    mix(face, rgb(44, 28, 24), (.22 - np.abs(x.x)) * 14)
    tear = np.abs(np.abs(x.x) - (.6 - (15.1 - x.z) * .1) - (n3 - .5) * .15)
    mix(face, rgb(58, 34, 28), np.clip((.09 - tear) * 14, 0, 1) * (x.z < 15.5) * (x.z > 12.5))
    mix(face, rgb(60, 40, 32), (.075 - np.abs(x.noise(P, 1.6, 71, 3) - .5)) * 6)

    silk = x.mat("silk")
    mix(silk, rgb(132, 120, 100), (n1 - .46) * 2.4)
    streak = x.noise(P * np.array((3.2, 3.2, .35)), 1.0, 19, 2)
    mix(silk, rgb(236, 232, 218), (streak - .55) * 4)
    mix(silk, rgb(118, 104, 84), (.45 - streak) * 3)
    veils = x.on("Veil1", "Veil2")
    half = 2.4
    fold = np.cos(P[:, 0] / half * math.pi * 4)
    mix(silk & veils, rgb(116, 100, 80), np.clip(-fold, 0, 1) * .8)
    mix(silk & veils, rgb(236, 230, 214), np.clip(fold - .5, 0, 1) * 1.2)
    holes = x.noise(P, 1.25, 91, 3)
    mix(silk & veils, rgb(46, 34, 30), np.clip((holes - .66) * 12, 0, 1) * np.clip((14 - P[:, 2]) / 3, 0, 1))
    mix(silk & veils, rgb(92, 72, 52), np.clip((9.2 - P[:, 2]) / 1.8, 0, 1) * .85)
    # a woven gold thread band near the hem and the edges
    band = silk & veils & ((np.abs(P[:, 2] - 8.6 - .12 * np.sin(P[:, 0] * 5)) < .14))
    mix(band, GOLD, np.ones(len(P)))
    x.metal[band] = 1
    x.rough[band] = .4

    wingm = x.mat("wing")
    ex, ey, ez = 4.4, .4, 10.6
    d = np.sqrt((P[:, 0] - ex) ** 2 + (P[:, 1] - ey) ** 2 * .5 + (P[:, 2] - ez) ** 2)
    mix(wingm, rgb(96, 62, 46), np.clip((x.x - 3.0) * .12 + (n2 - .5) * 2, 0, 1))
    # one old eye spot, broken by a scar: a mark, not a stare
    scar = np.clip((np.abs(P[:, 2] - ez - (P[:, 0] * np.sign(P[:, 0]) - ex) * .6) - .12) * 9, 0, 1)
    mix(wingm, rgb(188, 164, 120), np.clip((.9 - d) * 3, 0, 1) * scar * .8)
    mix(wingm, rgb(52, 34, 32), np.clip((.6 - d) * 4, 0, 1) * scar)
    reach = np.sqrt((np.abs(P[:, 0]) - 1.2) ** 2 + (P[:, 1] + 1.7) ** 2 + (P[:, 2] - 10.4) ** 2)
    wave = reach + .28 * np.abs(((P[:, 2] * 1.7) % 1.0) - .5) * 2
    mix(wingm, rgb(216, 196, 158), np.clip((.26 - np.abs(wave - 4.7)) * 8, 0, 1))
    mix(wingm, rgb(44, 28, 28), np.clip((wave - 5.0) * 4, 0, 1))
    mix(wingm, rgb(50, 32, 28), np.clip((.2 - np.abs(wave - 3.3)) * 8, 0, 1))
    streaks = x.noise(P * np.array((1.0, 1.0, 4.0)), 1.0, 77, 2)
    mix(wingm, rgb(60, 40, 34), (.46 - streaks) * 3)

    plume = x.mat("feather")
    far = np.clip((np.abs(x.x) - .8) / 6, 0, 1)
    mix(plume, rgb(240, 214, 148), far * .8 + (n2 - .5))
    mix(plume, rgb(108, 70, 36), np.clip((.9 - far * 2.2), 0, 1))
    x.glow[plume] += (np.clip(far - .55, 0, 1) * .16)[plume, None] * GLOW

    wood = x.mat("wood")
    grain = x.noise(P * np.array((4.0, 4.0, .6)), 1.0, 43, 3)
    mix(wood, rgb(44, 32, 26), (.5 - grain) * 4)
    mix(wood, rgb(150, 136, 116), (grain - .58) * 4)
    mix(wood, rgb(96, 108, 78), np.clip((n1 - .6) * 4, 0, 1) * np.clip(x.N[:, 2], 0, 1))

    iron = x.mat("iron")
    mix(iron, rgb(116, 68, 40), (n2 - .52) * 4)
    x.rough[iron] += np.clip((n2 - .52) * 1.5, 0, .3)[iron]
    x.metal[iron] = np.where(n2[iron] > .6, .2, 1)
    gold = x.mat("gold")
    mix(gold, rgb(92, 68, 38), (.66 - x.ao) * 2 + (n1 - .55) * 2)

    sword = x.mat("chitin") & x.on("ForeBladeL")
    mix(sword, rgb(184, 156, 118), np.clip((x.z - 1.6) / 2.5, 0, 1) * (.95 - np.clip((n1 - .5) * 3, 0, .6)))
    mix(sword, rgb(226, 208, 170), (n2 - .55) * 3)
    mix(sword, rgb(96, 38, 30), np.clip((3.4 - x.z) * .5, 0, 1))
    mix(sword, rgb(26, 14, 16), np.clip((1.9 - x.z) * .9, 0, 1))
    mix(sword, rgb(70, 40, 30), np.clip((.08 - np.abs(x.noise(P, 1.4, 63, 3) - .5)) * 9, 0, 1) * .8)
    edge = x.mat("edge")
    mix(edge, rgb(120, 92, 66), (x.z - 4) * .14 + (n2 - .55))
    # the points of the blades are stained dark
    mix(x.mat("edge", "chitin") & x.on("ForeBladeL"), rgb(44, 20, 18), (1.6 - x.z) * .7)


CLOSE = (
    ("mask and eyes", (0, -5.2, 14.3), 16, 2, 7.0),
    ("front", (0, -3.5, 12.0), 32, 6, 15),
    ("feelers", (0, -5.0, 18.5), 4, 0, 18),
    ("abdomen", (0, 8.5, 4.5), 62, 24, 17),
    ("orchard and wing", (4.5, 7.0, 10.0), 130, 14, 15),
    ("blade arm", (5.5, -7.0, 8.0), 74, 8, 15),
)
