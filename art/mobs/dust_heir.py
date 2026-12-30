"""The Dust Heir (docs/combat/CREATURES.md, boss 15): the moth prince of Hushcomb Isle. A slim upright predator in
chitin that grew on him, a blank mask split by a dark cleft, long arms ending in needles, powdered wings that hang like
a torn coat. History on the body: the left feeler snapped and a crust of his own cocoon still on the left shoulder.

    python3 art/mobs/pbr.py dust_heir              model, maps, FBX, rig
    python3 art/mobs/dust_heir.py [--round N] [--only sheet,poses,close,silhouettes]

Blender space: x his left, -y the front, z up, the floor at 0. WingL/R1 is a forewing, 1Tip its outer half, 2 the
hindwing. LeftNeedle and RightNeedle fold at the wrist."""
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

import parts_kit as K  # noqa: E402
from pbr import SURFACES, Creature, evaluated, rgb  # noqa: E402
from shapes import Soft, curve, sheet as solid_sheet, tube  # noqa: E402

SHELL, SHELL_DARK, SHELL_WARM = rgb(66, 47, 36), rgb(30, 22, 20), rgb(122, 88, 56)
MASK, BONE = rgb(234, 224, 204), rgb(226, 214, 190)
DUST, DUST_PALE, DUST_DARK = rgb(146, 124, 100), rgb(214, 200, 172), rgb(52, 37, 31)
FUR, SILK, GOLD = rgb(178, 164, 140), rgb(208, 196, 170), rgb(196, 146, 62)

for _table in (SURFACES, getattr(sys.modules.get("__main__"), "SURFACES", SURFACES)):
    _table.setdefault("wing", dict(rough=.86, metal=0, locks=(34, .22, .060, .010, .075, .05, 1), speck=.07))
    _table.setdefault("mask", dict(rough=.38, metal=0, locks=None, speck=.012))
    _table.setdefault("plate", dict(rough=.34, metal=0, locks=(2.5, .55, .05, .010, .04, .0, 1), speck=.03))


def V(*p):
    return Vector(p)


# joints
ROOT_AT, WAIST, NECK = V(0, .05, 5.45), V(0, .08, 6.05), V(0, .02, 8.22)
SH, EL, WR = V(1.20, .10, 7.78), V(1.90, .36, 5.92), V(2.12, -.22, 4.02)
HIP, KNEE, ANKLE = V(.46, .06, 5.30), V(.72, -.55, 3.12), V(.82, .42, 1.22)
FEEL = V(.20, .06, 9.72)
WING_AT, HIND_AT = V(.42, .66, 7.78), V(.30, .66, 6.95)
NEEDLE_TIP = {1: V(2.62, -2.85, 1.30), -1: V(-2.74, -3.45, .85)}      # the right one, his attacking side, is longer


def side(p, sx):
    return V(p[0] * sx, p[1], p[2])


def ball(c, part, mat, p, r):
    """What two neighbours share at a pivot."""
    n, rows = 7, ((-1, 0), (-.5, .87), (.5, .87), (1, 0))
    verts, faces = [], []
    verts.append(tuple(V(*p) + V(0, 0, -r)))
    for z, w in rows[1:-1]:
        verts += [tuple(V(*p) + V(math.cos(math.tau * k / n) * r * w, math.sin(math.tau * k / n) * r * w, z * r)) for k in range(n)]
    verts.append(tuple(V(*p) + V(0, 0, r)))
    for k in range(n):
        j = (k + 1) % n
        faces += [(0, 1 + j, 1 + k), (1 + k, 1 + j, 1 + n + j, 1 + n + k), (1 + n + k, 1 + n + j, 1 + 2 * n)]
    c.mesh(part, mat, (verts, faces), 80)


def spike(c, part, mat, pts, radius, sides=5, steps=6, flat=.7, hard=50):
    sides, steps = max(3, sides - 1), max(4, steps - 1)
    path = curve(pts, steps)
    r = [radius * (1 - (i / (steps - 1)) ** 1.6) for i in range(steps)]
    r[-1] = 0
    c.mesh(part, mat, tube(path, r, sides, flat), hard)


def rod(c, part, mat, pts, r0, r1, sides=5, steps=8, flat=1.0, hard=60):
    sides, steps = max(3, sides - 1), max(4, steps - 1)
    path = curve(pts, steps)
    c.mesh(part, mat, tube(path, [r0 + (r1 - r0) * i / (steps - 1) for i in range(steps)], sides, flat), hard)


def shell(c, part, mat, a, b, width, out, rows=6, cols=7, thick=.07, curl=.55, point=1.0, keel=.0, hard=34, rim=None, torn=0.0):
    """One plate of chitin growing from a to its point at b, curved round the limb. out: the way it faces."""
    rows, cols = max(4, rows - 2), max(5, cols - 1)
    a, b, out = V(*a), V(*b), V(*out).normalized()
    along = (b - a).normalized()
    out = (out - along * out.dot(along)).normalized()
    across = along.cross(out)
    grid = []
    for k in range(rows):
        s = k / (rows - 1)
        w = width * (.62 + .38 * math.sin(math.pi * min(s * .9 + .1, 1))) * (1 - point * s ** 3 * .92)
        row = []
        for i in range(cols):
            u = i / (cols - 1) * 2 - 1
            lift = keel * max(0, 1 - abs(u) * 2.2) - curl * w * u * u + .10 * width * math.sin(math.pi * s)
            bite = torn * width * (1 if i % 2 else -.55) if k == rows - 1 or (k == 0 and torn and i % 2 == 0) else 0
            row.append(a + (b - a) * s + across * u * w + out * lift + along * ((1 - u * u) * width * .18 * (s - .5) + bite * (1 if k else -.5)))
        grid.append(row)
    c.mesh(part, mat, solid_sheet(grid, thick), hard)
    if rim:
        for i in (0, cols - 1):
            rod(c, part, rim, [grid[k][i] for k in range(rows)], .032, .014, 4, rows)
    return grid


def fuzz(c, part, pts, width, thick=.5, teeth=0, up=(0, 1, 0), mat="fur"):
    c.mesh(part, mat, K.fur_clump([tuple(p) for p in pts], width, thick, 6, up, teeth), 62)


# ---------------------------------------------------------------- wings

# outlines in the wing's own plane, from the root out along the leading edge and back: u outwards, v up
FORE = ((.15, .42), (1.25, 1.02), (1.9, 1.10), (3.6, 1.02), (5.3, .72), (7.05, -.05), (6.05, -.90), (6.62, -1.90), (5.80, -1.18), (5.30, -2.05),
        (5.02, -3.30), (4.05, -2.85), (3.42, -4.05), (2.62, -3.05), (1.72, -3.62), (1.02, -2.10), (.26, -.62))
HIND = ((.34, .10), (1.42, -.55), (2.45, -1.95), (2.92, -3.75), (2.80, -5.30), (3.22, -6.85), (2.30, -6.05), (1.92, -6.62),
        (1.45, -5.45), (.86, -6.10), (.62, -4.20), (.22, -2.40), (.03, -.62))
EDGES = {}      # part -> points of its outline
EYES = {}       # part -> (centre, radius)
VEINS = {}      # part -> lines


def outline(ctrl, n, seed, tear):
    """The outline as n points, evenly spaced, the far side bitten and frayed."""
    pts = [np.array(p, float) for p in curve([(u, v, 0) for u, v in ctrl], 140)]
    d = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])])
    out = []
    rnd = random.Random(seed)
    for i in range(n):
        s = d[-1] * i / (n - 1)
        k = min(max(int(np.searchsorted(d, s)) - 1, 0), len(pts) - 2)
        t = (s - d[k]) / max(d[k + 1] - d[k], 1e-6)
        p = (pts[k] * (1 - t) + pts[k + 1] * t)[:2]
        p = p * np.array((1.0, .82 if ctrl is FORE else 1.0))
        share = i / (n - 1)
        if share > .42 and 0 < i < n - 1:
            bite = rnd.uniform(0, tear) * (1.0 if i % 2 else .12)
            if i in (int(n * .56), int(n * .70), int(n * .84)):
                bite = tear * (2.6 if i != int(n * .70) else 1.7)
            if ctrl is FORE and share < .80 and i % 4 == 1:
                bite = tear * rnd.uniform(1.3, 2.3)
            p = p * (1 - bite)
        if ctrl is FORE and i == int(n * .20):
            p = p * .80
        out.append(p)
    return out


class Wing:
    """Where a point (u, v) of a wing lies. tilt: degrees the tip is lowered, sweep: degrees it is carried back."""

    def __init__(self, at, sx, tilt, sweep, seed, scale=1.0):
        self.at, self.sx, self.scale = at, sx, scale
        t, w = math.radians(tilt), math.radians(sweep)
        self.u = V(sx * math.cos(t) * math.cos(w), math.sin(w), -math.sin(t) * math.cos(w))
        self.v = V(sx * math.sin(t), 0, math.cos(t))
        self.n = self.u.cross(self.v).normalized()
        if self.n.y < 0:
            self.n = -self.n
        self.seed = seed

    def point(self, u, v, lift=0.0):
        u, v = u * self.scale, v * self.scale
        r = math.hypot(u, v)
        a = math.atan2(v, u)
        fold = .11 * math.cos(a * 9 + self.seed) * min(r / 2.5, 1)          # the pleats between the veins
        billow = .30 * math.sin(math.pi * min(r / 7.5, 1))
        return self.at + self.u * u + self.v * v + self.n * (billow + fold + lift)


def wing(c, part, place, ctrl, s0, s1, n, seed, tear, rows, thick=.075):
    """The piece of a wing between the shares s0 and s1 of the way from root to rim."""
    edge = outline(ctrl, n, seed, tear)
    grid = []
    for k in range(rows):
        s = s0 + (s1 - s0) * k / (rows - 1)
        grid.append([place.point(p[0] * s, p[1] * s) for p in edge])
    c.mesh(part, "wing", solid_sheet(grid, thick), 62)
    return edge


def veins(c, part, place, edge, shares, s0, s1, r0, r1):
    for q in shares:
        p = edge[int(q * (len(edge) - 1))]
        line = [place.point(p[0] * s, p[1] * s, -.035) for s in np.linspace(s0, s1, 6)]
        VEINS.setdefault(part, []).append(line)
        c.mesh(part, "vein", tube([tuple(x) for x in line], [r0 + (r1 - r0) * i / 5 for i in range(6)], 3, 1.0), 70)


def wings(c, spread=None):
    EDGES.clear(), EYES.clear(), VEINS.clear()
    # his left wing hangs a little lower and is the more torn
    for side_, sx, tilt, sweep, seed, tear in (("WingL", 1, 14, 13, 3, .19), ("WingR", -1, 6, 10, 8, .14)):
        fore = Wing(side(WING_AT, sx), sx, tilt, sweep, seed)
        part, tip = side_ + "1", side_ + "1Tip"
        edge = wing(c, part, fore, FORE, .08, .60, 22, seed, tear * .5, 3, .10)
        wing(c, tip, fore, FORE, .48, 1.0, 30, seed, tear, 4, .075)
        EDGES[part] = EDGES[tip] = [fore.point(p[0], p[1]) for p in outline(FORE, 40, seed, tear)]
        eu, ev = (4.15, -.75) if sx > 0 else (3.50, -.40)      # not a pair: they never sit level
        EYES[tip] = EYES[part] = (fore.point(eu, ev), .57 if sx > 0 else .38)
        veins(c, part, fore, edge, (.40, .72), .08, .54, .062, .040)
        veins(c, tip, fore, outline(FORE, 40, seed, tear * .5), (.38, .68), .53, .86, .040, .014)
        lead = [fore.point(u, v, -.02) for u, v in FORE[:4]]
        rod(c, part, "vein", [side(WING_AT, sx)] + [fore.point(.15, .34), fore.point(.75, .66), fore.point(1.9, .98)], .14, .09, 6, 7)
        rod(c, tip, "vein", [fore.point(u, v * .82) for u, v in ((1.9, 1.10), (2.75, 1.06), (3.6, 1.02), (4.45, .87), (5.3, .72), (6.0, .42), (6.55, .18), (7.0, -.04))], .09, .025, 5, 13)
        ball(c, part, "vein", fore.point(1.9, .98), .12)
        ball(c, tip, "vein", fore.point(1.9, .98), .12)
        hind = Wing(side(HIND_AT, sx) + V(0, .16, 0), sx, -4 if sx > 0 else 2, 24, seed + 4)
        part = side_ + "2"
        edge = wing(c, part, hind, HIND, .11, 1.0, 28, seed + 1, tear, 5, .075)
        EDGES[part] = [hind.point(p[0], p[1]) for p in edge]
        EYES[part] = (hind.point(1.55, -3.55), .40) if sx > 0 else (hind.point(1.40, -2.75), .27)
        veins(c, part, hind, edge, (.30, .66), .10, .72, .050, .012)
        ball(c, "UpperTorso", "plate", side(WING_AT, sx), .24)
        ball(c, "UpperTorso", "shell", side(HIND_AT, sx) + V(0, .10, 0), .22)
        ball(c, side_ + "1", "vein", side(WING_AT, sx), .22)
        ball(c, side_ + "2", "vein", side(HIND_AT, sx) + V(0, .10, 0), .20)


# ---------------------------------------------------------------- head

# the mask is an insect's skull: hard planes from a narrow crown to two chin points, the halves never closed.
# each ring: z, half the cleft, then (x, y) of the front ridge, the cheek corner and the side of the head
MASK_RINGS = (
    (8.34, .030, (.075, -.64), (.130, -.50), (.170, -.22)),
    (8.66, .026, (.085, -.74), (.165, -.54), (.215, -.20)),
    (8.94, .034, (.100, -.68), (.250, -.50), (.270, -.12)),
    (9.06, .042, (.115, -.71), (.455, -.56), (.375, -.06)),        # the cheek blade, the widest corner
    (9.15, .048, (.125, -.56), (.350, -.43), (.385, -.04)),        # under the brow the face falls away
    (9.25, .052, (.130, -.57), (.370, -.45), (.405, -.02)),
    (9.36, .058, (.150, -.88), (.475, -.66), (.460, -.04)),        # the brow ledge
    (9.66, .082, (.165, -.68), (.360, -.44), (.380, .02)),
    (9.96, .135, (.170, -.34), (.245, -.18), (.250, .10)),
)


def head(c):
    for sx in (1, -1):
        grid = []
        for k, (z, gap, ridge, cheek, back) in enumerate(MASK_RINGS):
            slant = (.075 if 3 <= k <= 6 else 0)          # the sockets rise to the outside
            grid.append([V(sx * gap * .45, ridge[1] + .24, z), V(sx * gap, ridge[1], z), V(sx * ridge[0], ridge[1] - .05, z),
                         V(sx * cheek[0], cheek[1], z + slant), V(sx * back[0], back[1], z + slant * .5)])
        if sx < 0:
            grid = [row[::-1] for row in grid]
        c.mesh("Head", "mask", solid_sheet(grid, .055), 20)
        # one chin point to each half
        spike(c, "Head", "mask", [V(sx * .085, -.64, 8.46), V(sx * .150, -.73, 8.12), V(sx * .175, -.66, 7.74)], .095, 5, 6, .6, 25)
        # a sliver of black deep in the socket, no rim and no lid line
        eye = [V(sx * .150, -.585, 9.185), V(sx * .255, -.525, 9.215), V(sx * .350, -.455, 9.268)]
        c.mesh("Head", "eye", tube(eye, [.008, .034, .006], 4, .6), 75)
        # a second edge of bone standing off the cheek blade
        spike(c, "Head", "mask", [V(sx * .30, -.50, 9.00), V(sx * .49, -.54, 9.08), V(sx * .60, -.30, 9.34)], .065, 4, 5, .5, 25)
    # the dark inside, seen only down the cleft
    c.mesh("Head", "eye", tube([(0, -.40, 8.36), (0, -.46, 8.95), (0, -.50, 9.45), (0, -.30, 9.90)], [.03, .09, .13, .05], 4, .5), 40)
    f = Soft().ball((0, .14, 9.14), (.34, .40, .50), .1).ball((0, .10, 8.74), (.19, .28, .32), .2)
    f.limb((0, .10, 8.75), (0, .05, 8.22), .19, .22, .15)
    c.soft("Head", "shell", f, 200, .05)
    for sx in (1, -1):
        spike(c, "Head", "plate", [V(sx * .46, -.40, 9.50), V(sx * .80, .45, 10.10), V(sx * .86, 1.10, 10.74)], .15, 5, 8)
        # the jaw plates stand behind the mask, a face with no mouth
        shell(c, "Head", "shell", (sx * .42, .04, 9.18), (sx * .12, -.36, 8.20), .17, (sx, -.25, -.1), 6, 5, .06, .4, .9)
    spike(c, "Head", "plate", [V(0, -.16, 9.90), V(0, .24, 10.22), V(0, .88, 10.48)], .15, 6, 8, .45)
    shell(c, "Head", "shell", (0, .14, 9.88), (0, .90, 8.90), .40, (0, .7, .7), 5, 7)
    ball(c, "Head", "shell", NECK, .24)


def feeler(c, sx, broken):
    """A comb feeler: a stout stem with a row of teeth down both sides."""
    part = "LeftFeeler" if sx > 0 else "RightFeeler"
    stem = [V(sx * .20, .06, 9.72), V(sx * .66, -.36, 10.70), V(sx * 1.40, -.30, 11.52), V(sx * 2.25, .20, 11.92), V(sx * 3.05, .95, 11.80)]
    stem = [V(*p) for p in curve(stem, 24)]
    end = 15 if broken else 24
    rod(c, part, "vein", stem[:end], .105, .07 if broken else .025, 6, end)
    for way, size in ((-1, 1.0), (1, .66)):
        for i in range(2, end - 1, 1 if way < 0 else 2):
            d = (stem[i + 1] - stem[i - 1]).normalized()
            out = d.cross(V(0, 1, 0)).normalized() * way * sx
            w = .92 * size * math.sin(math.pi * (.08 + .86 * i / 23))
            a = stem[i]
            tipp = a + out * w * .82 + d * w * .62
            r = .062 if way < 0 else .05
            c.mesh(part, "comb", tube([tuple(a), tuple(a.lerp(tipp, .55) + d * .03), tuple(tipp)], [r, r * .8, 0], 3, .6), 70)
    if broken:
        tip = stem[end - 1]
        d = (tip - stem[end - 3]).normalized()
        for off, ln in ((V(.05, 0, .05), .42), (V(-.06, .02, -.02), .24), (V(0, -.06, -.06), .18)):
            spike(c, part, "bone", [tip, tip + d * ln * .5 + off, tip + d * ln + off * 2.4], .08, 4, 4)
    ball(c, part, "vein", FEEL * 1 if sx > 0 else side(FEEL, -1), .13)
    ball(c, "Head", "vein", side(FEEL, sx), .13)


# ---------------------------------------------------------------- torso

def torso(c):
    f = Soft(mirror=True)
    f.ball((0, -.02, 7.38), (.72, .54, .74), .1)
    f.ball((.36, .02, 7.70), (.66, .48, .46), .25)
    f.limb((.30, .08, 7.82), (1.12, .10, 7.80), .36, .24, .25)
    f.ball((0, .02, 6.62), (.40, .34, .56), .3)
    f.ball((0, .42, 7.55), (.50, .40, .62), .3)
    f.limb((0, .06, 8.00), (0, .02, 8.26), .27, .21, .2)
    f.ball((0, -.62, 7.20), (.030, .26, .58), .06, cut=True)       # the seam down the breast
    c.soft("UpperTorso", "shell", f, 420, .06)
    for sx in (1, -1):
        # the breast plates, two that meet in a keel
        shell(c, "UpperTorso", "plate", (sx * .48, -.38, 8.05), (sx * .10, -.60, 6.86), .46, (sx * .35, -1, .05), 7, 7, .09, .40, .80, .08)
        # ribs: lames stacked under the breast, sharper each one
        for k, (z, w) in enumerate(((6.98, .19), (6.66, .165), (6.38, .14))):
            shell(c, "UpperTorso", "plate", (sx * (.56 - .07 * k), .06, z + .20), (sx * .03, -.45 + .03 * k, z - .14), w, (sx * .55, -1, .25), 5, 5, .06, .45, .55)
        # collar plates standing up beside the neck
        shell(c, "UpperTorso", "plate", (sx * .52, -.02, 7.98), (sx * .66, .24, 8.95), .30, (sx * -.25, -1, .1), 6, 5, .07, .5, 1.0)
        shell(c, "UpperTorso", "shell", (sx * .20, .52, 8.05), (sx * .62, .80, 6.55), .32, (sx * .35, 1, .1), 6, 5, .08, .4, .9)
    # spine: hooked plates down the back between the wing roots
    for k, z in enumerate((8.05, 7.45, 6.90, 6.40)):
        spike(c, "UpperTorso", "plate", [V(0, .48 - .06 * k, z), V(0, .92 - .08 * k, z - .06), V(0, 1.02 - .10 * k, z - .55)], .19 - .022 * k, 5, 6, .55)
    # the ruff of pale down, what is left of the nest on him: thick behind the neck, thin in front
    rnd = random.Random(4)
    for k in range(11):
        a = math.tau * (k + .5) / 11
        back = (1 - math.cos(a)) / 2          # 0 at the front
        x, y = math.sin(a), -math.cos(a)
        root = V(x * .34, y * .28 + .06, 8.24 + .06 * back)
        length = .34 + .55 * back + rnd.uniform(-.06, .12)
        mid = root + V(x * length * .75, y * length * .62, -.06)
        tip = mid + V(x * length * .42, y * length * .38, -.30 - .22 * back + rnd.uniform(-.08, .08))
        fuzz(c, "UpperTorso", [root, mid, tip], .20 + .11 * back, .6, 2 if k % 4 == 0 else 0, up=(0, 0, 1))
    ball(c, "UpperTorso", "shell", NECK, .24)
    ball(c, "UpperTorso", "shell", WAIST, .34)

    f = Soft(mirror=True)
    f.ball((0, .06, 6.08), (.30, .28, .30), .1)
    f.ball((0, .06, 5.74), (.34, .30, .26), .08)
    f.ball((0, .06, 5.34), (.52, .40, .40), .15)
    f.limb((.10, .08, 5.34), (.50, .06, 5.28), .30, .24, .15)
    c.soft("LowerTorso", "shell", f, 340, .05)
    # the pinched waist is rings
    for z, r in ((6.02, .33), (5.80, .37), (5.57, .42)):
        path = [(math.sin(t) * r, .06 - math.cos(t) * r * .92, z - .07 * math.cos(t)) for t in np.linspace(0, math.tau, 11)[:-1]]
        c.mesh("LowerTorso", "plate", tube(path, .060, 4, .7, closed=True), 55)
    ball(c, "LowerTorso", "shell", WAIST, .34)
    for sx in (1, -1):
        ball(c, "LowerTorso", "shell", side(HIP, sx), .28)
        shell(c, "LowerTorso", "plate", (sx * .40, -.24, 5.62), (sx * 1.00, -.46, 3.92), .34, (sx * .7, -1, .1), 7, 5, .07, .5, 1.0, .05, rim="goldline" if sx < 0 else None)
        shell(c, "LowerTorso", "shell", (sx * .34, .34, 5.62), (sx * .72, .86, 4.20), .38, (sx * .4, 1, .1), 6, 5, .07, .45, 1.0)
    shell(c, "LowerTorso", "plate", (0, -.40, 5.56), (0, -.50, 4.55), .24, (0, -1, 0), 6, 5, .07, .5, 1.0, .08)


def stumps(c):
    for sx in (1, -1):
        root = side(WING_AT, sx)
        for k, (d, r) in enumerate(((V(sx * .72, .30, .22), .13), (V(sx * .46, .42, -.22), .10), (V(sx * .30, .22, .50), .08))):
            spike(c, "UpperTorso", "vein", [root, root + d * .6 + V(0, .04, .05), root + d], r, 4, 4)


def cocoon(c):
    """The crust of the cocoon he split, still on the left shoulder and breast, with its torn threads painted on."""
    shell(c, "UpperTorso", "silk", (.55, -.28, 8.28), (1.02, -.52, 7.20), .46, (.45, -1, .35), 6, 9, .07, .45, .25, torn=.32)
    shell(c, "UpperTorso", "silk", (.46, .30, 8.34), (1.55, .42, 7.90), .44, (.2, .1, 1), 5, 9, .07, .6, .25, torn=.30)


# ---------------------------------------------------------------- arms, legs

def arm(c, sx):
    s = "Left" if sx > 0 else "Right"
    attack = sx < 0
    sh, el, wr = side(SH, sx), side(EL, sx), side(WR, sx)
    part = s + "UpperArm"
    f = Soft().limb(sh, sh.lerp(el, .45), .30, .17, .1).limb(sh.lerp(el, .45), el, .17, .21, .1)
    c.soft(part, "shell", f, 190, .05)
    out = V(sx, -.15, .25)
    # the pauldron is the shoulder's own shell, the fighting side grown far out
    big = 1.35 if attack else .92
    for k in range(3):
        top = sh + V(sx * (-.08 + .10 * k), 0, .36 - .26 * k)
        tip = sh + V(sx * (.60 + .14 * k) * big, .10 + .08 * k, (.30 - .52 * k) * big)
        shell(c, part, "plate", top, tip, (.46 - .07 * k) * big, (sx * .45, -.1, 1), 6, 7, .085, .60, .85, .07, rim="goldline" if k == 0 and attack else None)
    if attack:
        spike(c, part, "bone", [sh + V(-.25, .10, .42), sh + V(-.95, .38, 1.02), sh + V(-1.12, .82, 1.85)], .21, 6, 9)
        spike(c, part, "plate", [sh + V(-.55, .15, .20), sh + V(-1.20, .40, .42), sh + V(-1.55, .72, .90)], .14, 5, 7)
    shell(c, part, "plate", sh.lerp(el, .38), sh.lerp(el, .92), .24, out, 5, 5, .06, .7, .5)
    ball(c, part, "shell", sh, .30)
    ball(c, "UpperTorso", "shell", sh, .30)
    ball(c, part, "shell", el, .22)

    part = s + "LowerArm"
    way = (wr - el).normalized()
    f = Soft().limb(el, el.lerp(wr, .55), .19, .25, .1).limb(el.lerp(wr, .55), wr, .25, .17, .12)
    c.soft(part, "shell", f, 200, .05)
    shell(c, part, "plate", el + V(sx * .10, .05, .10), el.lerp(wr, .96) + V(sx * .12, 0, 0), .33, V(sx, -.2, .1), 7, 7, .075, .65, .35, .09)
    spike(c, part, "plate", [el, el + V(sx * .30, .55, .28), el + V(sx * .40, .85, .98)], .17, 5, 7)
    # the thorns of a mantis down the inside of the forearm
    for q, ln in ((.28, .34), (.48, .46), (.68, .38)):
        p = el.lerp(wr, q) + V(-sx * .08, -.18, 0)
        spike(c, part, "bone", [p, p + V(-sx * .06, -ln * .9, -ln * .1), p + V(-sx * .10, -ln * 1.15, -ln * .75)], .075, 4, 5)
    ball(c, part, "shell", el, .22)
    ball(c, part, "shell", wr, .18)

    part = s + "Hand"
    f = Soft().ball(wr + way * .24, (.19, .15, .30), .05).limb(wr, wr + way * .3, .17, .15, .08)
    c.soft(part, "shell", f, 100, .04)
    for k, (dx, dy, ln) in enumerate(((-.17, -.05, .80), (0, -.17, .95), (.17, -.03, .72), (-.24 * sx, -.20, .45))):
        a = wr + way * .36 + V(dx * (1 if k < 3 else 1), dy, 0)
        b = a + way * ln * .55 + V(dx * .9, -.20, 0)
        d = b + V(dx * .3, -.22, -ln * .42)
        rod(c, part, "shell", [a, b], .095, .075, 5, 4)
        spike(c, part, "bone", [b, b.lerp(d, .5) + V(0, -.08, .02), d], .082, 4, 5)
    ball(c, part, "shell", wr, .18)

    # the needle: a lance of bone out of the back of the wrist
    part = s + "Needle"
    tip = NEEDLE_TIP[sx]
    root = wr + V(sx * .20, .02, .06)
    run = tip - root
    bow = V(sx * .18, -.10, .34)
    path = [root - run.normalized() * .55 + V(0, 0, .10), root, root + run * .34 + bow, root + run * .68 + bow * .75, tip]
    pts = [V(*p) for p in curve(path, 14)]
    widths = [.13, .22, .34, .36, .335, .31, .285, .255, .225, .19, .155, .115, .07, .0]
    c.mesh(part, "needle", K.taper(pts, widths, [(0, -1.0), (.34, -.12), (.20, .55), (0, .70), (-.20, .55), (-.34, -.12)], up=(sx, 0, 0), tip=True), 28)
    rod(c, part, "plate", [root - run.normalized() * .1, root + run * .18 + bow * .6, root + run * .42 + bow * 1.05], .15, .05, 5, 7, .6)
    spike(c, part, "plate", [root + V(0, .05, .05), root + V(sx * .22, .42, .20), root + V(sx * .25, .62, .66)], .12, 5, 6)
    ball(c, part, "shell", root, .17)
    ball(c, s + "Hand", "shell", root, .17)


def leg(c, sx=1):
    s = "Left" if sx > 0 else "Right"
    hip, knee, ankle = side(HIP, sx), side(KNEE, sx), side(ANKLE, sx)
    part = s + "UpperLeg"
    f = Soft().limb(hip, hip.lerp(knee, .4), .29, .31, .1).limb(hip.lerp(knee, .4), knee, .31, .17, .1)
    c.soft(part, "shell", f, 200, .05)
    shell(c, part, "plate", hip + V(sx * .10, -.16, .02), knee + V(sx * .06, -.16, .18), .30, (sx * .55, -1, .1), 7, 7, .07, .65, .45, .08)
    shell(c, part, "plate", hip + V(sx * .26, .14, -.15), hip.lerp(knee, .80) + V(sx * .24, .10, 0), .22, (sx, .2, 0), 5, 5, .06, .6, .8)
    ball(c, part, "shell", hip, .28)
    ball(c, part, "shell", knee, .19)

    part = s + "LowerLeg"
    f = Soft().limb(knee, knee.lerp(ankle, .3), .18, .23, .08).limb(knee.lerp(ankle, .3), ankle, .23, .13, .1)
    c.soft(part, "shell", f, 170, .05)
    spike(c, part, "plate", [knee + V(0, -.05, -.10), knee + V(0, -.42, .22), knee + V(sx * .03, -.55, .92)], .20, 5, 7, .55)
    shell(c, part, "plate", knee + V(0, -.16, -.02), ankle + V(0, -.12, .20), .23, (sx * .3, -1, -.5), 7, 7, .07, .6, .55, .09)
    spike(c, part, "plate", [knee.lerp(ankle, .42) + V(0, .12, 0), knee.lerp(ankle, .50) + V(sx * .06, .60, .05), knee.lerp(ankle, .42) + V(sx * .10, .92, .50)], .13, 5, 6, .5)
    ball(c, part, "shell", knee, .19)
    ball(c, part, "shell", ankle, .16)

    part = s + "Foot"
    ball_ = V(sx * .86, -.04, .25)
    f = Soft().limb(ankle, ankle.lerp(ball_, .5) + V(0, .02, 0), .14, .13, .06).limb(ankle.lerp(ball_, .5), ball_, .13, .17, .08)
    f.ball(ball_, (.24, .28, .16), .12)
    c.soft(part, "shell", f, 140, .045)
    for dx, ln in ((-.22, .72), (.20, .80)):
        a = ball_ + V(sx * dx * .6, -.12, -.01)
        b = ball_ + V(sx * dx * 1.35, -.55, -.07)
        rod(c, part, "shell", [a, b], .115, .09, 5, 4)
        spike(c, part, "bone", [b, b + V(sx * dx * .2, -ln * .42, .06), b + V(sx * dx * .25, -ln * .66, -.17)], .10, 4, 5)
    spike(c, part, "bone", [ball_ + V(0, .18, -.02), ball_ + V(0, .55, .02), ball_ + V(0, .76, -.22)], .11, 4, 5)
    spike(c, part, "plate", [ankle, ankle + V(sx * .04, .38, -.10), ankle + V(sx * .08, .55, -.52)], .10, 4, 5)
    ball(c, part, "shell", ankle, .16)


# ---------------------------------------------------------------- the whole

def creature():
    c = Creature("DustHeir", "dust_heir", tuple(ROOT_AT), (0, -.4, 9.1))
    c.dense = {"Head": 2.0, "WingL1": .62, "WingL1Tip": .66, "WingL2": .62, "WingR1": .62, "WingR1Tip": .66, "WingR2": .62}
    c.flinch = ["Waist", "Neck"]
    for name, surface, colour in (("shell", "chitin", SHELL), ("plate", "plate", SHELL), ("mask", "mask", MASK), ("bone", "bone", BONE),
                                  ("needle", "bone", BONE), ("goldline", "gold", GOLD), ("eye", "eye", rgb(8, 6, 8)), ("wing", "wing", DUST),
                                  ("vein", "chitin", DUST_DARK), ("comb", "chitin", SHELL_WARM), ("fur", "shortfur", FUR), ("silk", "cloth", SILK)):
        c.material(name, surface, colour)

    wings(c)
    head(c)
    feeler(c, -1, False)
    feeler(c, 1, True)
    torso(c)
    cocoon(c)
    stumps(c)
    for sx in (1, -1):
        arm(c, sx)
        ball(c, "UpperTorso", "plate", side(SH, sx), .30)
    leg(c, 1)
    for seg in ("UpperLeg", "LowerLeg", "Foot"):
        c.mirrors["Right" + seg] = "Left" + seg

    c.joint("Root", "HumanoidRootPart", "LowerTorso", ROOT_AT)
    c.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    c.joint("Neck", "UpperTorso", "Head", NECK)
    for s, sx in (("Right", -1), ("Left", 1)):
        c.joint(s + "Shoulder", "UpperTorso", s + "UpperArm", side(SH, sx))
        c.joint(s + "Elbow", s + "UpperArm", s + "LowerArm", side(EL, sx))
        c.joint(s + "Wrist", s + "LowerArm", s + "Hand", side(WR, sx))
        c.joint(s + "NeedleJoint", s + "Hand", s + "Needle", side(WR, sx) + V(sx * .20, .02, .06))
        c.joint(s + "Hip", "LowerTorso", s + "UpperLeg", side(HIP, sx))
        c.joint(s + "Knee", s + "UpperLeg", s + "LowerLeg", side(KNEE, sx))
        c.joint(s + "Ankle", s + "LowerLeg", s + "Foot", side(ANKLE, sx))
        c.joint(s + "FeelerJoint", "Head", s + "Feeler", side(FEEL, sx))
    for s, sx in (("R", -1), ("L", 1)):
        w = "Wing" + s
        c.joint(w + "1", "UpperTorso", w + "1", side(WING_AT, sx))
        tilt, sweep, seed = (14, 13, 3) if sx > 0 else (6, 10, 8)
        c.joint(w + "1Tip", w + "1", w + "1Tip", Wing(side(WING_AT, sx), sx, tilt, sweep, seed).point(1.9, .98))
        c.joint(w + "2", "UpperTorso", w + "2", side(HIND_AT, sx) + V(0, .10, 0))

    c.blend = [("LowerTorso", "UpperTorso", .15)]
    c.flow = flow
    c.paint = paint
    return c


def flow(P, part, mat):
    out = np.tile(np.array((0, .1, -1.0)), (len(P), 1))
    if part.startswith("Wing"):
        sx = 1 if part[4] == "L" else -1
        out = P - np.array(tuple(side(WING_AT if "2" not in part else HIND_AT, sx)))
    elif mat == "fur":
        out = P - np.array((0, .1, 8.4))
    return out


def paint(c):
    x, y, z, N = c.x, c.y, c.z, c.N
    n1 = c.noise(c.P, 1.5, 31, 3)
    n2 = c.noise(c.P, 4.0, 5, 3)
    n3 = c.noise(c.P, 10.0, 13, 2)
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    # chitin: near black in the hollows, a warm brown where the plate swells, worn pale on the high edges
    hard = c.mat("shell", "plate")
    lay(SHELL_DARK, ramp(n1, .42, .70) * .75, hard)
    lay(SHELL_WARM, ramp(n2, .56, .80) * .45 * ramp(N[:, 2], -.2, .8), hard)
    lay(SHELL_WARM, ramp(N[:, 2], .15, .9) * .62, c.mat("plate"))
    lay(rgb(58, 70, 58), ramp(c.noise(c.P, 2.2, 41, 2), .55, .75) * ramp(-N[:, 2], -.2, .5) * .35, c.mat("plate"))      # the oily green of a beetle
    lay(rgb(168, 134, 92), ramp(c.ao, .90, .995) * ramp(n3, .48, .72) * .34, c.mat("plate"))
    c.colour[hard] *= (.45 + .55 * ramp(c.ao, .30, .92))[hard, None]
    lay(SHELL_DARK, ramp(-z, -2.6, -.4) * .55, hard)
    # growth rings across the plates
    ring = np.sin(z * 26 + c.noise(c.P, 1.8, 8, 2) * 9)
    c.colour[c.mat("plate")] *= (1 + .10 * ramp(ring, .55, .95) - .10 * ramp(-ring, .6, 1.0))[c.mat("plate"), None]
    c.rough[hard] += ((n1 - .5) * .22)[hard]

    # the mask: old bone, weathered at the edges, cracked, chipped, brown down in the cleft and the sockets
    mask = c.mat("mask")
    lay(rgb(150, 130, 104), ramp(n1, .42, .72) * .75, mask)
    lay(rgb(128, 108, 86), ramp(np.abs(x) + (n2 - .5) * .2, .24, .46) * .7, mask)
    lay(rgb(96, 76, 58), ramp(-z - (n2 - .5) * .3, -8.72, -8.30) * .8, mask)
    gap = np.interp(z, [r[0] for r in MASK_RINGS], [r[1] for r in MASK_RINGS])
    lay(rgb(58, 40, 30), ramp(-(np.abs(x) - gap - n3 * .07), -.06, .005) * .9, mask & (y < -.3))
    socket = ramp(-np.abs(z - (9.215 + (np.abs(x) - .2) * .30)), -.115, -.045) * ramp(np.abs(x), .11, .15) * (y < -.3)
    lay(rgb(40, 28, 22), socket * .92, mask)
    for freq, seed, width, much in ((2.3, 91, .020, .95), (5.5, 37, .016, .6)):
        crack = ramp(-np.abs(c.noise(c.P, freq, seed, 3) - .5), -width, -width * .2)
        lay(rgb(52, 36, 28), crack * much * ramp(c.noise(c.P, 1.6, seed + 1, 2), .40, .55), mask)
    lay(rgb(70, 52, 40), ramp(c.noise(c.P, 7.0, 44, 2), .66, .74) * .8, mask)        # pits and chips
    c.colour[mask] *= (.62 + .38 * ramp(c.ao, .45, .95))[mask, None]
    c.rough[mask] += ((n2 - .5) * .3)[mask]

    # bone: pale at the root, dark and stained at the point
    bone = c.mat("bone")
    lay(rgb(150, 124, 92), ramp(n1, .45, .75) * .5, bone)
    needle = c.mat("needle")
    lay(rgb(150, 124, 92), ramp(n2, .5, .8) * .4, needle)
    for sx, s in ((1, "Left"), (-1, "Right")):
        part = c.on(s + "Needle")
        t = np.linalg.norm(c.P - np.array(tuple(NEEDLE_TIP[sx])), axis=-1)
        lay(rgb(74, 26, 22), ramp(-t - (n2 - .5) * .9, -1.55, -.35) * .92, needle & part)
        lay(SHELL_DARK, ramp(t, 3.3, 4.2), needle & part)
    c.colour[needle] *= (1 + .12 * np.sin((y * .8 + z) * 30) * ramp(n1, .4, .7))[needle, None]
    lay(rgb(70, 40, 26), ramp(c.noise(c.P, 3.0, 55, 2), .55, .75) * .55, c.mat("goldline"))

    # wings: dark at the root, a powdered field, a pale broken band, a dark torn rim, one eye each
    wing = c.mat("wing")
    emit = np.zeros(len(c.P))
    for part in EDGES:
        here = wing & c.on(part)
        if not here.any():
            continue
        P = c.P[here]
        edge = np.array([tuple(p) for p in EDGES[part]])
        sx = 1 if part[4] == "L" else -1
        root = np.array(tuple(side(HIND_AT if part.endswith("2") else WING_AT, sx)))
        a, b = edge[:-1], edge[1:]
        ab = b - a
        t = np.clip(((P[:, None] - a[None]) * ab[None]).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-9), 0, 1)
        d = np.linalg.norm(P[:, None] - a[None] - ab[None] * t[..., None], axis=-1)
        # the outline without the leading edge: the band and the rim follow the torn margin only
        dist = d[:, int(len(ab) * .30):].min(1)
        lead = d[:, :int(len(ab) * .36)].min(1)
        reach = np.linalg.norm(P - root, axis=-1)
        col = c.colour[here].copy()
        m1, m2, m3 = n1[here], n2[here], n3[here]

        def put(colour, amount):
            am = np.clip(amount, 0, 1)[:, None]
            col[:] = col * (1 - am) + np.asarray(colour) * am
        put(DUST_DARK, ramp(-reach - (m1 - .5) * 1.8, -3.0, -.7))
        put(rgb(104, 76, 58), ramp(m1, .48, .74) * .8)
        put(DUST_PALE, ramp(m2, .55, .80) * .55 * ramp(reach, 1.6, 3.6))
        wave = dist + .16 * np.sin(reach * 7.0) + (m1 - .5) * .45
        put(DUST_PALE, ramp(-np.abs(wave - .98), -.34, -.12) * .95)
        put(rgb(84, 50, 38), ramp(-np.abs(wave - 1.45), -.20, -.06) * .9)
        put(DUST_DARK, ramp(-wave, -.62, -.40) * .97)
        put(rgb(170, 148, 116), ramp(-np.abs(dist + (m3 - .5) * .12 - .26), -.07, -.03) * ramp(np.sin(reach * 13), .1, .6) * .7)
        put(DUST_DARK, ramp(-lead, -.50, -.18) * .9)
        for line in VEINS.get(part, []):
            q = np.array([tuple(p) for p in line])
            va, vb = q[:-1], q[1:]
            vv = vb - va
            tt = np.clip(((P[:, None] - va[None]) * vv[None]).sum(-1) / np.maximum((vv * vv).sum(-1), 1e-9), 0, 1)
            dv = np.linalg.norm(P[:, None] - va[None] - vv[None] * tt[..., None], axis=-1).min(1)
            put(DUST_DARK, ramp(-dv - (m3 - .5) * .10, -.20, -.05) * .72)
        centre, r = EYES[part]
        e = P - np.array(tuple(centre))
        ex, ez = e[:, 0] * sx, e[:, 2] + e[:, 0] * sx * .10
        k = np.sqrt(ex ** 2 + ez ** 2 * 1.25 + e[:, 1] ** 2 * .3) / r + (m3 - .5) * .42
        grain = c.noise(P, 13.0, 71, 2)
        scales = ramp(grain, .40, .52)
        put(DUST_DARK, ramp(-k, -1.45, -.9) * .55)
        ring = ramp(-np.abs(k - .86), -.30, -.12) * scales
        put(rgb(150, 116, 68), ring * .72)
        put(rgb(188, 160, 112), ring * ramp(grain, .60, .70) * .6)
        put(DUST_PALE, ramp(-np.abs(k - 1.55), -.20, -.05) * ramp(grain, .55, .66) * .45)
        c.colour[here] = col
        emit[here] = ring * ramp(c.ao[here], .2, .6) * .8
    c.glow[:] = np.array(GOLD)[None] * emit[:, None]
    # powder: a fine pale speckle all over the wings
    c.colour[wing] *= (1 + .34 * (n3 - .5) + .22 * (c.noise(c.P, 24.0, 17, 2) - .5))[wing, None]

    vein = c.mat("vein")
    lay(SHELL_DARK, ramp(n1, .4, .7) * .6, vein)
    lay(rgb(132, 108, 80), ramp(n2, .6, .8) * .35, vein)
    comb = c.mat("comb")
    lay(SHELL_DARK, ramp(n1, .4, .7) * .5, comb)
    lay(rgb(168, 134, 90), ramp(z, 10.6, 12.0) * .55, comb)

    fur = c.mat("fur")
    lay(rgb(108, 90, 72), ramp(n1, .4, .7) * .7, fur)
    lay(rgb(222, 210, 184), ramp(n2, .58, .8) * .5, fur)
    c.colour[fur] *= (.45 + .55 * ramp(c.ao, .25, .9))[fur, None]

    silk = c.mat("silk")
    lay(rgb(136, 120, 96), ramp(n1, .4, .7) * .7, silk)
    lay(rgb(40, 28, 22), ramp(-np.abs(c.noise(c.P, 2.6, 61, 2) - .5), -.030, -.008) * .9, silk)
    thread = c.noise(c.P * np.array((9.0, 9.0, 2.0)) + c.P[:, [2, 0, 1]] * 5, 1.0, 23, 2)
    lay(rgb(236, 228, 208), ramp(-np.abs(thread - .5), -.07, -.01) * .75, silk)
    lay(rgb(84, 62, 46), ramp(c.noise(c.P, 3.6, 29, 3), .60, .74) * .8, silk)

    # gold dust on the wings' lower edges and the floor's dust on the feet
    lay(rgb(108, 94, 72), ramp(-z - (n2 - .5) * .8, -1.2, -.1) * .5)


# ---------------------------------------------------------------- poses

def free(x, y, z, along=(0, -1, -.2), pole=None, back=(0, 0, 1)):
    d = dict(wrist=(x, y, z), along=along, back=back)
    if pole:
        d["pole"] = pole
    return d


# skeleton space: x his right, y up, z back. rl raises a forewing, ry carries it forward; the other side mirrors it.
# At rest (idle) the wings are folded down his back like a torn coat; the mesh is built open
def wings_at(rl=0, ry=0, ll=None, ly=None, tip=0, hind=0, hy=0, **more):
    ll = rl if ll is None else ll
    ly = ry if ly is None else ly
    d = dict(WingR1=(0, ry, rl), WingL1=(0, -ly, -ll), WingR1Tip=(0, tip, tip * .4), WingL1Tip=(0, -tip, -tip * .4),
             WingR2=(0, hy, hind), WingL2=(0, -hy, -hind))
    d.update(more)
    return d


def coat(rl=-52, ry=-42, hind=-6, hy=-20, **more):
    return wings_at(rl, ry, hind=hind, hy=hy, **more)


STAND = dict(hips=(0, -.22, 0), root=(2, -9, 0), waist=(1, 4, 0), neck=(9, 7, -5),
             rfoot=dict(x=.16, z=.55, yaw=-24), lfoot=dict(x=-.02, z=-.50, yaw=8),
             rhand=free(2.20, 4.35, -.45, (.05, -1, -.28), (.9, -.1, .5)), lhand=free(-1.90, 4.55, -.60, (.0, -1, -.45), (-.9, -.2, .4)))

POSES = {
    "standing": {**STAND, **coat(rl=-64, ry=-34, ll=-48, ly=-46)},
    "standing, side": {**STAND, **coat(rl=-64, ry=-34, ll=-48, ly=-46)},
    "walk, unhurried": dict(hips=(0, -.20, 0), root=(4, 8, 0), waist=(0, -10, 0), neck=(6, 2, -8),
                            rfoot=dict(z=1.05, heel=34, lift=.12), lfoot=dict(z=-1.25, heel=-12),
                            rhand=free(2.15, 4.30, .25, (.05, -1, .05), (.8, 0, .7)), lhand=free(-1.75, 4.55, -.95, (0, -1, -.5), (-.9, -.2, .4)),
                            **coat(-50, -60, hind=-8, hy=-36)),
    "needle pair: arms cross": dict(rn=(-0.75, 0.68, -0.15), ln=(0.75, 0.68, -0.2), hips=(0, -.85, .15), root=(6, 0, 0), waist=(8, 0, 0), neck=(2, 0, 0),
                                    rfoot=dict(x=.45, z=.75, yaw=-28), lfoot=dict(x=-.45, z=-.55, yaw=20),
                                    rhand=free(-1.05, 7.05, -1.55, (-.75, .55, -.2), (1, -.6, -.2), (0, -.3, -1)),
                                    lhand=free(1.05, 6.40, -1.80, (.75, .55, -.2), (-1, -.6, -.2), (0, -.3, -1)), **coat(-18, -32, tip=-6, hind=4, hy=-20)),
    "needle pair: the stabs": dict(rn=(-0.1, -0.16, -1), ln=(0.3, 0.2, -1), hips=(0, -1.25, -.95), root=(12, -24, 0), waist=(10, -20, 0), neck=(-18, 40, 0),
                                   rfoot=dict(z=1.35, x=.25, yaw=-40, heel=34), lfoot=dict(z=-1.60, x=-.2),
                                   rhand=free(.60, 6.15, -3.55, (-.06, -.10, -1), (1, -.5, 0)),
                                   lhand=free(-1.95, 6.20, -.35, (.1, -.2, -1), (-1, .1, .5)), **coat(-14, -62, tip=-14, hind=12, hy=-44)),
    "blink: the eyes flash": dict(rn=(0.55, -0.8, 0.15), ln=(-0.55, -0.8, 0.15), hips=(0, -.55, .10), root=(0, 0, 0), waist=(-7, 0, 0), neck=(14, 0, 0),
                                  rfoot=dict(x=.35, z=.35, yaw=-18), lfoot=dict(x=-.35, z=-.30, yaw=18),
                                  rhand=free(2.45, 4.30, .35, (.35, -1, .2), (.7, .2, 1)), lhand=free(-2.45, 4.30, .35, (-.35, -1, .2), (-.7, .2, 1)),
                                  **coat(48, 10, tip=10, hind=22, hy=4, RightFeelerJoint=(14, 0, -8), LeftFeelerJoint=(14, 0, 8))),
    "blink: behind the marked": dict(rn=(0.6, 0.05, 0.8), ln=(0.5, -0.35, -0.8), hips=(0, -1.90, .10), root=(20, 34, 0), waist=(14, 30, 0), neck=(-22, -58, 0),
                                     rfoot=dict(z=-1.10, x=.55, yaw=14), lfoot=dict(z=1.55, x=-.40, yaw=52, heel=40),
                                     rhand=free(2.90, 4.10, .95, (.6, -.15, .8), (.4, 1, 0)), lhand=free(-.20, 3.70, -1.95, (.45, -.5, -1), (-1, -.2, .3)), **coat(-10, -50, ll=6, ly=0, tip=-12, hind=20, hy=-36)),
    "wing cut: one wing lifts": dict(rn=(0.25, -0.6, 0.75), ln=(0.1, -0.25, -1), hips=(0, -.75, 0), root=(2, -38, -5), waist=(0, -22, -9), neck=(4, 52, 8),
                                     rfoot=dict(z=.55, x=.40, yaw=-48), lfoot=dict(z=-.65, x=-.2, yaw=-12),
                                     rhand=free(1.90, 4.05, .80, (.1, -1, .35), (1, 0, .4)), lhand=free(-.85, 5.60, -1.80, (.2, -.6, -1), (-1, -.4, 0)),
                                     **{**coat(-30, -40, hind=16), "WingR1": (0, -10, 58), "WingR1Tip": (0, -6, 20)}),
    "wing cut: the spin": dict(rn=(1, -0.05, -0.35), ln=(-1, 0.05, 0.3), hips=(0, -1.35, 0), root=(10, 88, -6), waist=(6, 34, -8), neck=(-6, -70, 6),
                               rfoot=dict(z=-.70, x=.30, yaw=70), lfoot=dict(z=.75, x=-.45, yaw=96, heel=30),
                               rhand=free(3.30, 5.10, -.90, (1, -.1, -.3), (.2, -1, .3)), lhand=free(-2.60, 5.40, .80, (-1, -.1, .4), (-.2, -1, -.3)), **coat(12, -12, tip=-16, hind=36, hy=-10)),
    "pounce: the crouch": dict(rn=(0.35, -0.25, -0.9), ln=(-0.35, -0.25, -0.9), hips=(0, -2.55, .50), root=(30, 0, 0), waist=(26, 0, 0), neck=(-50, 0, 0),
                               rfoot=dict(z=.55, x=.75, yaw=-22, heel=18), lfoot=dict(z=-.75, x=-.75, yaw=22),
                               rhand=free(2.45, 1.95, -1.55, (.15, -.7, -.7), (1, .4, .4)), lhand=free(-2.30, 1.95, -1.75, (-.15, -.7, -.7), (-1, .4, .4)), **coat(34, -44, tip=14, hind=34, hy=-52)),
    "pounce: the leap": dict(rn=(0.12, -0.55, -0.85), ln=(-0.12, -0.55, -0.85), hips=(0, 3.30, -.60), root=(34, 0, 0), waist=(6, 0, 0), neck=(-30, 0, 0),
                             rfoot=dict(z=1.55, x=.25, lift=4.30, heel=62), lfoot=dict(z=-.35, x=-.25, lift=4.75, heel=30),
                             rhand=free(2.05, 11.55, -2.10, (.1, .35, -1), (1, -.4, .4)), lhand=free(-2.05, 11.55, -2.10, (-.1, .35, -1), (-1, -.4, .4)), **coat(30, -34, tip=10, hind=30, hy=-46)),
    "dust veil: wings fold, shake": dict(rn=(-0.65, -0.75, -0.1), ln=(0.65, -0.75, -0.1), hips=(0, -.90, 0), root=(8, 0, 0), waist=(14, 0, 0), neck=(30, 0, 0),
                                         rfoot=dict(x=.05, z=.30), lfoot=dict(x=-.05, z=-.30),
                                         rhand=free(-.55, 5.75, -1.25, (-.8, .5, 0), (1, -.6, 0), (0, 0, -1)),
                                         lhand=free(.55, 5.35, -1.40, (.8, .5, 0), (-1, -.6, 0), (0, 0, -1)),
                                         WingR1=(0, 100, -36), WingL1=(0, -92, 40), WingR1Tip=(0, 26, -6), WingL1Tip=(0, -26, 6),
                                         WingR2=(0, 44, 18), WingL2=(0, -44, -18)),
    "dust veil: the burst": dict(rn=(1, -0.35, 0), ln=(-1, -0.35, 0), hips=(0, -.20, 0), root=(-8, 0, 0), waist=(-14, 0, 0), neck=(-14, 0, 0),
                                 rfoot=dict(x=.65, z=.25, yaw=-26), lfoot=dict(x=-.65, z=-.25, yaw=26),
                                 rhand=free(3.45, 6.35, .10, (1, .1, 0), (0, -1, .4)), lhand=free(-3.45, 6.35, .10, (-1, .1, 0), (0, -1, .4)),
                                 **coat(12, 16, tip=0, hind=40, hy=4, RightFeelerJoint=(20, 0, -12), LeftFeelerJoint=(20, 0, 12))),
    "challenge: he points": dict(rn=(0, -0.05, -1), hips=(0, -.15, .10), root=(-2, 26, 0), waist=(-4, 16, 0), neck=(10, -38, 9),
                                 rfoot=dict(z=-.75, x=.10, yaw=-4), lfoot=dict(z=.60, x=-.2, yaw=40),
                                 rhand=free(.95, 7.30, -3.50, (0, -.06, -1), (1, -.7, 0)), lhand=free(-1.20, 5.05, 1.00, (.1, -.6, .8), (-1, 0, -.2)), **coat(-26, -40, hind=2)),
    "phase 2: on foot, low": dict(rn=(0.55, -0.3, -0.8), ln=(0.05, -0.35, -0.95), hips=(0, -1.55, -.20), root=(22, -14, 0), waist=(18, -8, 0), neck=(-36, 20, -6),
                                  rfoot=dict(z=1.00, x=.45, yaw=-30, heel=16), lfoot=dict(z=-1.15, x=-.35, yaw=14),
                                  rhand=free(2.85, 3.20, -.35, (.35, -.8, -.5), (.9, .6, .4)), lhand=free(-1.30, 3.85, -2.05, (.1, -.5, -.9), (-1, .3, .2)),),
    "last 15%: by the Matron": dict(rn=(0.35, -0.2, -0.9), ln=(0.2, -0.25, -0.95), hips=(0, -2.62, .20), root=(8, -12, 0), waist=(24, 0, 5), neck=(48, -8, 12),
                                    rfoot=dict(z=2.10, x=.30, yaw=-14, heel=58), lfoot=dict(z=-1.15, x=-.20, yaw=10),
                                    rhand=free(2.30, 2.20, -.60, (.2, -1, -.4), (1, .1, .6)), lhand=free(-.70, 2.55, -1.75, (.2, -.8, -.6), (-1, -.2, .3)),
                                    **coat(-56, -40, tip=-6, hind=-14, hy=-30, RightFeelerJoint=(-44, 0, 0), LeftFeelerJoint=(-52, 0, 0))),
}
def hidden(name, phase2):
    return phase2 and name.startswith("Wing")


CLOSE = (("mask", (0, -.2, 8.95), 14, 2, 2.6), ("mask, side", (0, 0, 9.1), 72, 4, 2.9), ("feelers and crown", (0, 0, 10.6), 24, 4, 6.8),
         ("breast, cocoon, ruff", (0, 0, 7.4), 18, 8, 3.8), ("attacking arm", (-2.2, -.8, 4.9), -40, 8, 6.2), ("legs and feet", (0, -.1, 2.2), 32, 10, 5.4),
         ("wing eyes", (-.2, 1.8, 5.2), 142, 6, 7.0), ("back", (0, .6, 5.4), 172, 10, 13.5), ("play camera", (0, 0, 5.6), 24, 22, 15))


# ---------------------------------------------------------------- the sheets

def solver(card):
    import pose_biped
    with open(os.path.join(HERE, "work", "dust_heir.points.json")) as f:
        points = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    return pose_biped.Biped(joints, points)


def matrices(rig, pose):
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    out = {}
    import pose_biped
    turns = rig.solve(pose)
    stood = rig.skeleton.pose(turns)
    for key, s, sx in (("rn", "Right", -1), ("ln", "Left", 1)):
        if key in pose:
            rest = pose_biped.to_skeleton(tuple(NEEDLE_TIP[sx] - side(WR, sx) - V(sx * .20, .02, .06)))
            want = stood[s + "Hand"].rot().inv().turn(pose_biped.R.unit(pose[key]))
            turns[s + "NeedleJoint"] = pose_biped.aim(pose_biped.R.unit(rest), (1, 0, 0), want, (1, 0, 0))
    for part, cf in rig.parts(turns).items():
        m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
        out[part] = swap @ m @ swap.inverted()
    return out


def cover():
    """How deep each pivot lies in the deepest closed piece of either neighbour, piece by piece (stage.joint_cover reads
    one welded shell and is fooled where plates overlap, see vaelith.py)."""
    from mathutils.bvhtree import BVHTree
    c = creature()

    def depth(part, q):
        best = -9.0
        for piece in c.parts[part]:
            if "field" in piece:
                best = max(best, -float(piece["field"].value(np.array([q], float))[0]))
                continue
            v, f = piece["shape"]
            tree = BVHTree.FromPolygons(v, f)
            far = tree.find_nearest(Vector(q))[3]
            hits, at = 0, Vector(q)
            way = Vector((.31, .17, .93)).normalized()
            while True:
                at = tree.ray_cast(at, way)[0]
                if at is None:
                    break
                hits, at = hits + 1, at + way * 1e-4
            best = max(best, far if hits % 2 else -far)
        return best
    out = []
    for name, parent, child, pivot in c.joints:
        if parent != "HumanoidRootPart":
            flip = (-pivot[0], pivot[1], pivot[2])
            out.append((name, min(depth(p, pivot) if p in c.parts else depth(c.mirrors[p], flip) for p in (parent, child))))
    print("mob joint cover by piece, studs: " + ", ".join(f"{n} {d:.2f}" for n, d in out))
    thin = [n for n, d in out if d < .08]
    if thin:
        print("!! joints with too little cover: " + ", ".join(thin))


def shine(body, strength):
    """The wing eyes are dark at rest. In the game an effect lights them for the blink, here the emission does."""
    for o in body:
        for m in o.data.materials:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Color"].is_linked:
                    n.inputs["Emission Strength"].default_value = strength


def pose_sheet(stage, body, mats, name, tag, turn=38, cols=4):
    import bpy

    import look
    cover()
    stage.studio(False)
    man = stage.block_player()
    rows, row = [], []
    for pose, m in mats.items():
        bare = pose.startswith(("phase 2", "last 15"))
        for o in body:
            o.matrix_world = m[o.name]
            o.hide_render = hidden(o.name, bare)
        bpy.context.view_layer.update()
        shown = [o for o in body if not o.hide_render]
        pts = stage.corners(shown)
        for o in shown:
            low = float(stage.corners([o])[:, 2].min())
            if low < -.20:
                print(f"!! pose {pose}: {o.name} {low:.2f} under the floor")
        at = 90 if pose.endswith("side") else 68 if pose.startswith(("needle pair: the", "challenge", "pounce")) else turn
        shine(body, 2.5 if pose.startswith("blink") else 0.0)
        stage.stand(man, stage.beside(pts, at), at)
        stage.frame(np.concatenate([pts, stage.man_points(man)]), at, 10, 940, 800)
        row.append(stage.titled(look.shoot(940, 800), pose))
        if len(row) == cols:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    for o in body:
        o.hide_render = False
        o.matrix_world = mats["standing"][o.name]
    stage.save([[stage.caption(f"{name}: posed test frames", 940 * cols, 60)]] + rows, tag)


def play_poses(stage, body, mats, tag, name):
    """Every pose in black, as small as the game shows it from 60 studs, seen from behind the player's shoulder."""
    import bpy

    import look
    stage.studio(False)
    man = stage.block_player()
    bpy.context.scene.objects["ground"].hide_render = True
    bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.75, 0.73, 0.68, 1), 1.0
    black = look.plain("black", (0, 0, 0), False)
    black.node_tree.nodes.clear()
    out = black.node_tree.nodes.new("ShaderNodeOutputMaterial")
    emit = black.node_tree.nodes.new("ShaderNodeEmission")
    emit.inputs[0].default_value = (0, 0, 0, 1)
    black.node_tree.links.new(emit.outputs[0], out.inputs["Surface"])
    keep = {o: o.data.materials[0] for o in body + [man]}
    for o in keep:
        o.data.materials[0] = black
    per = 64 / stage.PLAYER
    rows, row = [], []
    for pose, m in mats.items():
        bare = pose.startswith(("phase 2", "last 15"))
        for o in body:
            o.matrix_world = m[o.name]
            o.hide_render = hidden(o.name, bare)
        stage.stand(man, (-9.5, 0, 0), 0)
        cam = stage.frame(np.array([(-12.0, 0, 0), (9.0, 0, 14.0), (0, -3, 0)]), 0, 8, 320, 240)
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.ortho_scale = 320 / per
        row.append(stage.titled(look.shoot(320, 240), pose))
        if len(row) == 8:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    for o, m in keep.items():
        o.data.materials[0] = m
    for o in body:
        o.hide_render = False
        o.matrix_world = mats["standing"][o.name]
    stage.save([[stage.caption(f"{name}: every pose black at play size, front", 320 * 8, 40)]] + rows, tag)


def inside(args):
    import bpy

    import look
    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "dust_heir", "dust_heir.blend"))
    with open(os.path.join(stage.OUT, "dust_heir", "dust_heir.rig.json")) as f:
        card = json.load(f)
    body = [bpy.context.scene.objects[p] for p in card["parts"]]
    only = args[args.index("--only") + 1].split(",") if "--only" in args else ("sheet", "close", "poses")
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    name = f"The Dust Heir, {card['tris']} triangles"
    rig = solver(card)
    mats = {p: matrices(rig, pose) for p, pose in POSES.items()}
    for o in body:
        o.matrix_world = mats["standing"][o.name]
    bpy.context.view_layer.update()
    shine(body, 0.0)
    if "sheet" in only:
        stage.sheet(body, name, "dust_heir" + end)
    if "close" in only:
        stage.studio(False)
        rows, row = [], []
        for title, target, turn, down, size in CLOSE:
            look.camera(target, turn, down, 80, ortho=size).data.sensor_fit = "AUTO"
            row.append(stage.titled(look.shoot(1000, 900), title))
            if len(row) == 3:
                rows.append(row)
                row = []
        stage.save(rows, "dust_heir_close" + end)
    if "poses" in only:
        pose_sheet(stage, body, mats, name, "dust_heir_poses" + end)
        play_poses(stage, body, mats, "dust_heir_poses_play" + end, name)


if __name__ == "__main__" and "--" in sys.argv:
    inside(sys.argv[sys.argv.index("--") + 1:])
