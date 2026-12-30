"""Mire Slime: a heavy drop of dark teal water-gel with an old road lantern it swallowed. The lantern is its core.

    python3 art/mobs/pbr.py mire_slime            model, maps, FBX, rig
    python3 art/mobs/mob_sheet.py mire_slime      review sheet

One opaque shell: the depth is painted in, the lantern stands in a niche cut into the front.
Blender space: x its left, -y the front, z up, the floor at 0."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

from mob_kit import V, ball, rod  # noqa: E402
from pbr import Creature, rgb  # noqa: E402
from shapes import Soft, box, rot, at as placed, turned, tube, curve  # noqa: E402

DEEP, GEL, RIM = rgb(5, 28, 34), rgb(18, 76, 82), rgb(96, 176, 166)
IRON, LAMP = rgb(88, 76, 62), rgb(255, 186, 92)

FLOOR = V(0, 0, 0)
BODY, LANTERN = V(0, .1, .55), V(.02, -.86, 1.04)
# the niche: where it opens on the front, how wide and how tall
MOUTH_Z, MOUTH_X, MOUTH_H = 1.14, .82, .8


def mound():
    f = Soft()
    f.ball((0, .14, .86), (1.82, 1.66, 1.1), .1)
    f.ball((-.2, .42, 1.56), (1.16, 1.06, .84), .6)
    f.ball((1.12, .24, .56), (.82, 1.04, .62), .4)
    f.ball((-1.1, -.02, .50), (.86, .98, .56), .4)
    f.ball((.1, 1.04, .62), (1.12, .86, .66), .45)
    f.ball((-.55, .66, 2.04), (.52, .5, .38), .5)
    f.ball((.8, .3, 1.5), (.62, .7, .5), .35)
    return f


def front(f, x, z):
    """The first y, coming from the front, where the field is solid."""
    ys = np.linspace(-3, 1.5, 900)
    P = np.stack([np.full_like(ys, x), ys, np.full_like(ys, z)], -1)
    inside = np.nonzero(f.value(P) < 0)[0]
    return float(ys[inside[0]]) if len(inside) else 0.0


def body(c):
    f = mound()
    # a torn, sagging opening and never a tidy round one, which reads as a door or an eye
    edge = ((0, .84), (.44, .70), (.60, .26), (.86, -.12), (.80, -.52), (.40, -.74), (-.06, -.64), (-.52, -.78),
            (-.82, -.46), (-.62, -.02), (-.66, .38), (-.36, .66))
    ring = [(px, front(f, px, MOUTH_Z + pz), MOUTH_Z + pz) for px, pz in edge]
    thick = (.20, .17, .11, .15, .20, .24, .20, .25, .22, .13, .12, .16)
    f.ball((.04, -1.66, MOUTH_Z - .08), (.7, 1.08, .76), .2, cut=True)
    f.ball((.42, -1.6, MOUTH_Z - .36), (.44, .86, .38), .2, cut=True)
    f.ball((-.38, -1.6, MOUTH_Z - .38), (.46, .86, .40), .2, cut=True)
    f.ball((-.02, -1.62, MOUTH_Z + .40), (.40, .92, .42), .2, cut=True)
    for i, p in enumerate(ring):
        j = (i + 1) % len(ring)
        q = ring[j]
        f.bone((p[0], p[1] + .1, p[2]), (q[0], q[1] + .1, q[2]), thick[i], thick[j], .2)
    # slow runs of gel: two down the sides, one hanging over the top of the opening
    f.limb((1.15, -.6, 1.5), (1.6, -.75, .45), .10, .24, .3)
    f.limb((-.95, -.35, 1.85), (-1.55, -.75, .75), .08, .21, .3)
    hang = front(f, -.18, 2.05)
    f.limb((-.3, hang + .2, 2.12), (-.16, -1.28, 1.74), .17, .09, .18)
    # it sags in heavy folds where its own weight presses it down
    for z0, a0, a1, r in ((.74, .7, 2.5, .13), (1.22, 2.2, 3.9, .11), (.62, 3.6, 5.5, .14), (1.62, 4.3, 5.6, .09)):
        fold = []
        for k in range(6):
            a = a0 + (a1 - a0) * k / 5
            d = np.array((math.sin(a), -math.cos(a)))
            ts = np.linspace(3.2, 0, 500)
            P = np.stack([d[0] * ts, d[1] * ts + .2, np.full_like(ts, z0 - .12 * math.sin(math.pi * k / 5))], -1)
            hit = P[np.nonzero(f.value(P) < 0)[0][0]]
            fold.append((float(hit[0] - d[0] * .06), float(hit[1] - d[1] * .06), float(hit[2])))
        for k in range(5):
            f.bone(fold[k], fold[k + 1], r * math.sin(math.pi * (k + .5) / 6), r * math.sin(math.pi * (k + 1.5) / 6), .2)
    c.soft("Body", "gel", f, 4600, .05)


def skirt(c):
    f = Soft()
    f.ball((0, .1, .1), (1.9, 1.8, .34), .1)
    n = 26
    wob = lambda i: 1.0 + .09 * math.sin(i * math.tau / n * 3 + .7) + .06 * math.sin(i * math.tau / n * 7)
    edge = [(1.92 * wob(i) * math.sin(math.tau * i / n), .1 - 1.8 * wob(i) * math.cos(math.tau * i / n), .15) for i in range(n)]
    for i, p in enumerate(edge):
        f.bone(p, edge[(i + 1) % n], .19, .19, .24)
    for a, far, r in ((.55, 2.36, .24), (1.9, 2.46, .31), (2.9, 2.24, .22), (4.15, 2.42, .3), (5.4, 2.3, .2)):
        p = (far * math.sin(a), .06 - far * math.cos(a), .08)
        f.bone((p[0] * .7, p[1] * .7, .16), p, .22, .1, .26)
        f.ball(p, (r, r, .13), .2)
    f.box((0, 0, -.6), (3, 3, .6), .02, .05, cut=True)
    c.soft("Skirt", "gel", f, 2000, .05)


def puddle(c):
    """Hidden under the floor until it bursts."""
    f = Soft()
    z = -.46
    f.ball((0, 0, z), (2.1, 2.0, .13), .1)
    for a, far, r in ((0.3, 2.0, .62), (1.25, 2.25, .45), (2.2, 1.9, .7), (3.3, 2.2, .5), (4.2, 2.05, .66), (5.3, 2.3, .42)):
        f.ball((far * math.sin(a), -far * math.cos(a), z), (r, r, .11), .5)
    for a, far, r in ((0.8, 3.0, .2), (2.7, 2.95, .26), (4.8, 3.05, .17), (5.9, 2.8, .23)):
        f.ball((far * math.sin(a), -far * math.cos(a), z), (r, r, .09), .04)
    for a, far, r in ((1.7, .9, .4), (4.6, 1.2, .34), (3.0, 1.0, .26)):
        f.ball((far * math.sin(a), -far * math.cos(a), z + .08), (r, r, .13), .2)
    c.soft("Puddle", "gel", f, 800, .06)


def lantern(c):
    cx, cy, cz = LANTERN
    lean = Matrix.Translation(LANTERN) @ Matrix.Rotation(math.radians(13), 4, "Y") @ Matrix.Scale(1.14, 4) @ Matrix.Translation(-LANTERN)

    def put(mat, shape, hard=32):
        v, f = turned(shape, lean)
        c.mesh("Lantern", mat, (v, f), hard)

    def slab(mat, z, w, h, taper=1.0, bevel=.03):
        v, f = box((w, w, h), bevel, taper)
        put(mat, ([(p[0] + cx, p[1] + cy, p[2] + cz + z) for p in v], f))

    slab("iron", -.50, .66, .11)
    slab("iron", -.41, .54, .08)
    slab("glass", -.07, .40, .60, 1.08, .09)
    for sx in (-1, 1):
        for sy in (-1, 1):
            put("iron", tube(curve([(cx + sx * .23, cy + sy * .23, cz - .40), (cx + sx * .255, cy + sy * .255, cz + .27)], 2), [.042, .042], 4), 40)
    for sx, sy in ((0, -1), (1, 0), (-1, 0), (0, 1)):
        half = .24
        a = (cx + sx * half - sy * half, cy + sy * half - sx * half, cz - .1)
        b = (cx + sx * half + sy * half, cy + sy * half + sx * half, cz - .1)
        put("iron", tube([V(*a), V(*b)], [.022, .022], 4), 40)
    slab("iron", .32, .72, .10)
    slab("iron", .47, .62, .22, .34)
    slab("iron", .63, .17, .12)
    loop = [(cx + .14 * math.sin(math.tau * i / 10), cy, cz + .80 + .13 * math.cos(math.tau * i / 10)) for i in range(11)]
    put("iron", tube([V(*p) for p in loop], [.038] * 11, 5), 50)


def creature():
    # pbr runs as __main__ inside Blender, so its table is not the one of an import
    for module in ("pbr", "__main__"):
        surfaces = getattr(sys.modules[module], "SURFACES", {})
        surfaces["gel"] = dict(rough=.14, metal=0, locks=(2.2, .9, .34, .035, .0, .0, 1), speck=.01)
        surfaces["lampglass"] = dict(rough=.12, metal=0, locks=None, speck=.01)
    c = Creature("MireSlime", "mire_slime", (0, 0, 1.3), (0, -.6, 1.2))
    c.flinch = []
    for name, surface, colour in (("gel", "gel", GEL), ("iron", "iron", IRON), ("glass", "lampglass", LAMP)):
        c.material(name, surface, colour)
    body(c)
    skirt(c)
    puddle(c)
    lantern(c)
    c.joint("Root", "HumanoidRootPart", "Puddle", FLOOR)
    c.joint("Skirt", "Puddle", "Skirt", FLOOR)
    c.joint("Body", "Skirt", "Body", BODY)
    c.joint("Core", "Body", "Lantern", LANTERN)
    c.flow = lambda pts, part, m: np.tile((0, .05, -1.0), (len(pts), 1))
    c.dense = {"Puddle": .6}
    c.paint = paint
    return c


def paint(c):
    x, y, z, N = c.x, c.y, c.z, c.N
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)

    def lay(colour, amount, only):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    gel = c.mat("gel")
    puddle = c.on("Puddle")
    big, mid, small = c.noise(c.P, .75, 41, 3), c.noise(c.P, 2.2, 17, 3), c.noise(c.P, 6.0, 8, 2)

    # depth painted in: the heart of the mass is nearly black, what curves away from it is thin and light
    out = np.stack([x, y - .15, (z - 1.0) * 1.35], -1)
    out /= np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-6)
    lay(DEEP, ramp(big, .34, .62) * .85, gel)
    lay(rgb(4, 24, 30), ramp(1.2 - z, .0, .9) * ramp(1.9 - np.hypot(x, y), .2, .9) * .8, gel & ~puddle)
    lay(rgb(34, 116, 110), ramp(mid, .56, .76) * .35, gel)
    lay(RIM, ramp(z, 1.75, 2.75) * ramp(N[:, 2], .25, .95) * .65, gel & ~puddle)
    edge = ramp(np.hypot(x, y - .06), 1.55, 2.1) * ramp(z, -.05, .14)
    lay(RIM, edge * .75, gel & ~puddle)
    # streaks that ran down it and set
    s = c.noise(c.P * np.array((3.4, 3.4, .55)), 1.0, 23, 2)
    lay(rgb(72, 150, 142), ramp(s, .62, .74) * .5 * ramp(z, .35, 1.0), gel & ~puddle)
    lay(rgb(5, 30, 36), ramp(.42 - s, .0, .1) * .45, gel & ~puddle)

    # silt and road dirt it dragged up, thick at the foot
    lay(rgb(52, 46, 30), ramp(.55 - z, 0, .5) * ramp(mid, .42, .66) * .8, gel & ~puddle)
    grit = ramp(c.noise(c.P, 9.0, 3, 2), .72, .8)
    lay(rgb(150, 136, 98), grit * ramp(1.0 - z, 0, .6) * .7, gel)
    # bubbles caught just under the skin
    cell = .42
    q = c.P / cell
    base = np.floor(q)
    jit = lambda k: np.mod(np.sin(base @ np.array((12.9898 + k, 78.233, 37.719 - k))) * 43758.5453, 1.0)
    centre = base + np.stack([.25 + .5 * jit(0), .25 + .5 * jit(3), .25 + .5 * jit(7)], -1)
    d = np.linalg.norm(q - centre, axis=-1) * cell
    r = .03 + .07 * jit(11) ** 2
    some = (jit(5) > .62) & gel
    lay(rgb(140, 214, 200), ramp(r - d, 0, .015) * .35 + ramp(.018 - np.abs(d - r), 0, .012) * .55, some)

    # the lit niche: warm light from the lantern falls on the gel round it
    lamp = np.array(LANTERN)
    dist = np.linalg.norm(c.P - lamp, axis=-1)
    toward = np.clip(((lamp - c.P) * N).sum(-1) / np.maximum(dist, 1e-6), 0, 1)
    inner = gel & c.on("Body") & (y > -1.35) & (y < -.2) & (((x / MOUTH_X) ** 2 + ((z - MOUTH_Z) / MOUTH_H) ** 2) < 1.0)
    lay(rgb(2, 20, 26), np.ones(len(x)) * .8, inner)
    warm = ramp(1.25 - dist, 0, .85) * (.35 + .65 * toward)
    lay(rgb(170, 140, 70), warm * .8, inner)
    c.glow[:] = np.asarray(rgb(200, 130, 50))[None] * (inner * warm ** 1.6 * .55)[:, None]
    lip = ramp(.26 - np.abs(np.hypot(x / MOUTH_X, (z - MOUTH_Z) / MOUTH_H) - 1.05 + (mid - .5) * .3), 0, .2) * ramp(-y, .35, .75)
    lay(rgb(100, 180, 166), ramp(N[:, 2], -.5, .8) * .45 * lip, gel & c.on("Body"))

    # spread out it is thin: lighter than the heap it was, with a darker heart and a bright rim
    r = np.hypot(x, y)
    lay(rgb(20, 92, 92), np.ones(len(x)) * .7, puddle)
    lay(rgb(8, 48, 52), ramp(1.7 - r + (big - .5) * 1.4, 0, .8), puddle)
    lay(rgb(84, 168, 150), ramp(r + (mid - .5) * .8, 1.75, 2.35) * .8, puddle)
    glass = c.mat("glass")
    flame = ramp(.34 - np.hypot(np.hypot(x - lamp[0], y - lamp[1]) * .55, z - lamp[2] + .12), 0, .24)
    lay(rgb(214, 112, 30), np.ones(len(x)), glass)
    lay(rgb(255, 236, 170), flame, glass)
    lay(rgb(120, 66, 22), ramp(small, .56, .72) * .6, glass)
    c.glow[glass] = (np.asarray(rgb(255, 160, 56))[None] * (.45 + .55 * flame)[:, None])[glass]
    iron = c.mat("iron")
    lay(rgb(112, 68, 40), ramp(mid, .46, .66) * .8, iron)
    lay(rgb(170, 158, 132), ramp(small, .66, .76) * .5, iron)
    c.metal[:] = np.minimum(c.metal, .2)

    c.rough[gel] = (.11 + .1 * ramp(big, .4, .7))[gel]
    c.rough[gel & (z < .45) & (mid > .56)] = .5
    c.rough[puddle] = .24
    c.rough[glass] = .1
    c.ao[gel] = .55 + .45 * c.ao[gel]
    c.tight[gel] = .5 + .5 * c.tight[gel]
