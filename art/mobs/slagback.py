"""Slagback (docs/combat/CREATURES.md 9): a Forge great beast that sleeps in the slag heaps. Miners took it for one, drove
their rail up its flank, left a pick in its shoulder and a lantern burning on the end of the rail, and ran when it yawned.
It has lain there through many shifts since: its plates are cracked, its teeth broken, one eye has clouded over.

    python3 art/mobs/pbr.py slagback                   model, maps, FBX, rig
    python3 art/mobs/stage.py slagback --only sheet,close
    python3 art/mobs/slag_stage.py                     the posed frames

Blender space: x the creature's left, -y its front, z up, the floor at 0."""
import math
import sys

import numpy as np
from mathutils import Matrix, Vector

import parts_kit as K
import pbr
from pbr import Creature, rgb
from shapes import Soft, at, curve, join, lathe, turned

IRON_C, ASH = rgb(64, 59, 55), rgb(195, 183, 161)
DARK, RUST, TIMBER, BONE = rgb(38, 34, 34), rgb(112, 66, 40), rgb(86, 62, 42), rgb(178, 160, 128)
GLOW = np.array((.82, .22, .025))

# run as a script, pbr.py is __main__ and `import pbr` is a second copy: both need the new surface
for _module in (pbr, sys.modules.get("__main__")):
    if hasattr(_module, "SURFACES"):
        _module.SURFACES.setdefault("slag", dict(rough=.90, metal=0, locks=(10, .45, .22, .050, .05, .0, 1), speck=.035))

NECK, HEAD, JAW, SPINE, HIPS = (0, -5.0, 3.2), (0, -7.3, 3.0), (0, -8.0, 2.35), (0, .1, 3.2), (0, 2.4, 3.2)
TAILS = ((0, 5.3, 3.05), (0, 7.4, 2.65), (0, 9.1, 2.25), (0, 10.5, 2.0))
F_TOP, F_KNEE, F_FOOT = (2.5, -4.0, 3.0), (4.0, -3.55, 2.0), (4.05, -4.35, .65)
B_TOP, B_KNEE, B_FOOT = (2.4, 3.3, 3.0), (3.85, 2.75, 1.9), (3.9, 3.8, .65)
# y, half length, height, part it rides on, lean back
PLATES = ((-5.9, .62, 1.9, "Neck", .2), (-3.6, .80, 3.0, "Chest", .28), (-.85, .98, 4.0, "Chest", .32), (2.05, .86, 3.3, "Body", .4), (4.55, .66, 2.2, "Body", .42))
RAIL = ((-.9, 2.2, 3.9), (-2.3, 3.6, 5.3), (-3.5, 5.0, 6.1), (-4.5, 6.6, 6.0))
LANTERN = RAIL[-1]
EYE = (1.34, -9.35, 3.52)
SHED = (1, 2)                              # the plates that crack off in the second phase
THROAT = (0, -5.4, 3.9)
MOUTH_Z = 2.3


# ---------------------------------------------------------------- the clinker

def cells(P, scale=.80, seed=5):
    """3D Worley: distance to the edge between two blocks (0 on it), and a number of the block."""
    Q = np.asarray(P, float).reshape(-1, 3) * scale
    edge, ident = np.empty(len(Q)), np.empty(len(Q))
    for start in range(0, len(Q), 120000):
        q = Q[start:start + 120000]
        base = np.floor(q).astype(np.int64)
        first, second, who = np.full(len(q), 9.0), np.full(len(q), 9.0), np.zeros(len(q))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    c = base + (dx, dy, dz)
                    n = c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791 ^ seed * 2654435761
                    n = (n ^ (n >> 13)) * 1274126177
                    h = np.stack([(n >> s) & 1023 for s in (3, 13, 23)], 1) / 1023.0
                    d = np.linalg.norm(c + .1 + .8 * h - q, axis=1)
                    near = d < first
                    second = np.where(near, first, np.minimum(second, d))
                    who = np.where(near, ((n >> 33) & 1023) / 1023.0, who)
                    first = np.minimum(first, d)
        edge[start:start + 120000] = second - first
        ident[start:start + 120000] = who
    shape = np.asarray(P).shape[:-1]
    return edge.reshape(shape), ident.reshape(shape)


def wobbled(P):
    """The cells are bent, so that no two blocks have straight matching sides."""
    return P + .28 * np.sin(P[..., [1, 2, 0]] * 1.9) + .14 * np.sin(P[..., [2, 0, 1]] * 4.3)


class Clinker(Soft):
    """A field broken into blocks: each stands a little higher or lower, with a groove between."""

    def __init__(self, field, amp):
        self.field, self.amp, self.mirror = field, amp, False
        self.low, self.high = field.low - amp, field.high + amp

    def value(self, P):
        d = self.field.value(P)
        out = d.copy()
        near = np.abs(d) < self.amp * 3 + .2
        if near.any():
            edge, who = cells(wobbled(P[near]))
            out[near] = d[near] + self.amp * (1 - np.clip(edge / .14, 0, 1)) - self.amp * 1.1 * (who - .5)
        return out


# ---------------------------------------------------------------- the bodies

def chest_field():
    s = Soft(True)
    s.ball((0, -2.6, 3.35), (3.0, 3.0, 2.15), .3)
    s.limb((0, -4.0, 4.05), (0, -.6, 3.95), 1.45, 1.30, .8, 1.5)              # the heap of the back
    s.ball((2.15, -4.0, 3.15), (1.35, 1.6, 1.45), .6)                         # shoulder
    s.ball(SPINE, (2.75, 1.7, 2.05), .3)
    s.ball(NECK, (2.15, 1.1, 1.7), .5)
    return s


def body_field():
    s = Soft(True)
    s.ball(SPINE, (2.75, 1.7, 2.05), .3)
    s.ball((0, 2.4, 3.1), (2.85, 2.5, 1.95), .5)
    s.ball((1.95, 3.3, 3.1), (1.35, 1.6, 1.45), .6)                           # haunch
    s.ball(TAILS[0], (1.6, 1.3, 1.45), .6)
    return s


def neck_field():
    s = Soft(True)
    s.ball(NECK, (2.15, 1.1, 1.7), .2)
    s.limb(NECK, HEAD, 1.75, 1.35, .5, 1.25)
    s.ball((0, -5.9, 3.7), (1.6, 1.2, 1.1), .5)
    s.ball(HEAD, (1.6, .9, 1.25), .3)
    return s


def head_field():
    s = Soft(True)
    s.ball((0, -8.1, 3.15), (1.85, 1.45, 1.2), .2)                            # the back of the skull
    s.ball(HEAD, (1.6, .9, 1.25), .3)
    s.limb((0, -8.5, 3.2), (0, -11.35, 2.9), 1.05, .72, .4, 1.55)             # a long flat muzzle
    s.ball((1.5, -8.0, 2.65), (.75, 1.1, .85), .35)                           # the muscle that shuts it
    s.limb((.62, -8.35, 4.0), (1.55, -9.55, 3.85), .42, .34, .3)              # the brow
    s.limb((.45, -9.6, 3.75), (.35, -11.2, 3.55), .30, .22, .3)               # ridge of the muzzle
    s.ball((.55, -11.55, 3.35), (.42, .45, .36), .2)                          # nostril mound
    s.ball((.62, -11.92, 3.45), (.16, .2, .11), .06, cut=True)
    s.ball((EYE[0] + .12, EYE[1], EYE[2]), (.34, .44, .24), .14, cut=True)
    s.limb((0, -8.9, 1.25), (0, -13.2, 1.45), 1.0, .85, .14, 1.9, cut=True)   # the roof of the mouth, flat
    return s


def jaw_field():
    s = Soft(True)
    s.limb((1.30, -7.9, 2.15), (1.05, -11.4, 1.85), .52, .50, .3)             # the two arms of the jaw
    s.limb((0, -8.6, 1.70), (0, -11.8, 1.68), .50, .55, .4, 1.9)              # floor of the mouth
    s.ball((0, -12.15, 1.85), (1.30, .80, .70), .45)                          # the chin, out past the muzzle
    s.ball((.95, -12.25, 2.05), (.45, .5, .5), .25)                           # where the tusks sit
    s.ball((1.45, -8.3, 1.85), (.45, .8, .55), .25)
    s.limb((-1.2, -8.0, 2.2), (1.2, -8.0, 2.2), .55, .55, .3)
    return s


def tail_fields():
    out = []
    radii = (1.5, 1.12, .85, .68)
    for i in range(3):
        s = Soft()
        s.ball(TAILS[i], radii[i], .1)
        s.limb(TAILS[i], TAILS[i + 1], radii[i], radii[i + 1], .3)
        s.ball(TAILS[i + 1], radii[i + 1], .1)
        out.append(s)
    s = Soft()
    s.ball(TAILS[3], .70, .1)
    s.limb(TAILS[3], (0, 11.7, 1.9), .68, .9, .3)
    s.ball((0, 11.85, 1.9), (1.3, 1.25, 1.15), .35)                           # the club
    for side in (1, -1):
        s.ball((side * .95, 11.8, 2.1), .55, .2)
    s.ball((0, 12.1, 2.75), .55, .2)
    out.append(s)
    return out


def limbs():
    out = {}
    for name, top, knee, foot in (("Front", F_TOP, F_KNEE, F_FOOT), ("Back", B_TOP, B_KNEE, B_FOOT)):
        s = out[name + "LeftUpper"] = Soft()
        s.ball(top, 1.05, .2)
        s.limb(top, knee, 1.15, .78, .3)
        s.ball(knee, .80, .15)
        s = out[name + "LeftLower"] = Soft()
        s.ball(knee, .78, .1)
        s.limb(knee, foot, .74, .56, .2)
        s.ball(foot, .60, .1)
        s = out[name + "LeftFoot"] = Soft()
        s.ball(foot, .58, .1)
        toe = (foot[0] + .1, foot[1] - .75, .42)
        s.limb(foot, toe, .56, .44, .25)
        s.ball((foot[0] + .05, foot[1] - .3, .42), (.80, .80, .42), .25)
    return out


# ---------------------------------------------------------------- pieces

def reach(field, start, way, far=6.0):
    """The point where a ray from inside the body comes out."""
    start, way = np.array(start, float), np.array(way, float)
    way /= np.linalg.norm(way)
    t = np.linspace(0, far, 300)
    P = start + way * t[:, None]
    inside = np.nonzero(field.value(P) < 0)[0]
    return Vector(P[inside[-1]] if len(inside) else start)


def rock(centre, size, seed, squash=.75):
    """A broken lump of clinker: an icosahedron knocked out of shape."""
    g = (1 + 5 ** .5) / 2
    base = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    rnd = np.random.default_rng(seed)
    turn = Matrix.Rotation(rnd.uniform(0, 6), 3, Vector(rnd.uniform(-1, 1, 3)).normalized())
    verts = []
    for p in base:
        v = turn @ (Vector(p).normalized() * size * rnd.uniform(.65, 1.25))
        verts.append(tuple(Vector(centre) + Vector((v.x, v.y, v.z * squash))))
    return verts, faces


def rubble(c, part, field, spots, seed):
    for i, (start, way, size) in enumerate(spots):
        p = reach(field, start, way)
        c.mesh(part, "plate" if i % 3 == 0 else "clinker", rock(p - Vector(way).normalized() * size * .35, size, seed + i), 25)


def slab(y, z, half, high, lean, seed, thick=.95):
    """A broken plate of slag standing on the spine, its top edge ragged."""
    rnd = np.random.default_rng(seed)
    levels = ((-.14, .80, .80), (0.0, 1.20, 1.15), (.20, 1.12, .80), (.48, 1.16, .62), (.74, 1.02, .50), (.92, .80, .40), (1.0, .34, .26))
    rings = []
    for t, long, wide in levels:
        L, T = half * long, thick * wide
        ring = [(-T, -L * .82), (-T * .2, -L), (T * .7, -L * .94), (T, -L * .55), (T * 1.18, -L * .08), (T * .82, L * .34), (T, L * .80), (T * .2, L),
                (-T * .7, L * .93), (-T * .82, L * .55), (-T * 1.12, L * .05), (-T * .85, -L * .42)]
        back = lean * high * t * .55
        out = []
        for k, (px, py) in enumerate(ring):
            j = rnd.uniform(-1, 1, 3) * (.04 + .12 * t)
            up = (.45 * math.sin(k * 1.7 + seed) + rnd.uniform(-.25, .25)) * high * .26 * max(0, t - .5) * 2
            out.append((px + j[0] * .6 + (1 if seed % 2 else -1) * (.34 + .11 * high * t * t) + py * (.22 if seed % 2 else -.22), y + py + back + j[1], z + high * t + j[2] + up))
        rings.append(out)
    n = 12
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range(n))[::-1])
    faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    return verts, faces


def rail_piece(points, height=.55, flange=.46):
    half, f, web, lip = height / 2, flange / 2, .06, .13
    sec = [(-f, -half), (f, -half), (f, -half + lip), (web, -half + lip), (web, half - lip), (f * .75, half - lip), (f * .75, half), (-f * .75, half),
           (-f * .75, half - lip), (-web, half - lip), (-web, -half + lip), (-f, -half + lip)]
    return K.loft(points, [sec] * len(points), up=(0, 0, 1))


def beam_box(a, b, w, h):
    return K.loft([a, b], [K.rect(w, h, .05)] * 2, up=(0, 0, 1))


def mine_things(c):
    path = [Vector(p) for p in curve(RAIL, 9)]
    c.mesh("Body", "iron", rail_piece(path), 30)
    # the second rail, snapped short, and the sleepers still spiked to both
    off = Vector((.9, .75, -.15))
    c.mesh("Body", "iron", rail_piece([p + off for p in path[:6]]), 30)
    for i, (k, long) in enumerate(((3, 1.0), (5, .85))):
        mid = path[k] + off * .5 + Vector((0, 0, -.38))
        d = off.normalized()
        c.mesh("Body", "timber", beam_box(mid - d * 1.25 * long, mid + d * (1.15 + .2 * i) * long, .34, .46), 30)
        for side in (-.55, .55):
            c.mesh("Body", "iron", lathe_at(mid + d * side * long + Vector((0, 0, .5)), .11, .22), 30)
    # an ore cart's wheel, jammed where the rail went in
    hub = Vector((-2.55, 1.6, 4.35))
    turn = Matrix.Rotation(math.radians(72), 4, "Y") @ Matrix.Rotation(math.radians(20), 4, "X")
    rim = K.iron_band([(math.cos(a) * .95, math.sin(a) * .95, 0) for a in np.linspace(0, math.tau, 13)], .30, .17, 13)
    c.mesh("Body", "iron", turned(rim, at(*hub, turn)), 35)
    c.mesh("Body", "iron", turned(lathe([(0, -.22), (.24, -.2), (.24, .22), (0, .24)], 8), at(*hub, turn)), 35)
    for k in range(4):
        a = k * math.pi / 2 + .4
        spoke = beam_box((0, 0, 0), (math.cos(a) * .86, math.sin(a) * .86, 0), .13, .13)
        c.mesh("Body", "iron", turned(spoke, at(*hub, turn)), 30)
    # a pick driven into the near shoulder
    butt, eye = Vector((5.3, -.8, 7.5)), Vector((2.55, -2.8, 4.85))
    c.mesh("Chest", "timber", K.loft([eye, eye.lerp(butt, .5) + Vector((.05, 0, -.04)), butt], [K.circle(6, 1.0)] and
                                     [[(a * w, b * w) for a, b in K.circle(6)] for w in (.23, .19, .25)], up=(0, 1, 0)), 40)
    way = (butt - eye).normalized()
    across = way.cross(Vector((0, 0, 1))).normalized()
    head = [eye - across * 1.75 - way * .75, eye - across * .9 - way * .05, eye + way * .15, eye + across * .9 - way * .05, eye + across * 1.6 - way * .6]
    c.mesh("Chest", "iron", K.taper(head, [0, .22, .34, .22, 0], K.circle(5, .75), up=tuple(way), tip=True), 35)
    c.mesh("Chest", "iron", turned(lathe([(.21, -.2), (.27, -.18), (.27, .18), (.21, .2)], 8), at(*eye, way.to_track_quat("Z", "Y").to_matrix().to_4x4())), 35)
    # a sledge left standing in the haunch
    foot, top = Vector((2.3, 3.6, 4.4)), Vector((3.5, 5.0, 6.2))
    c.mesh("Body", "timber", K.loft([foot, top], [[(a * w, b * w) for a, b in K.circle(6)] for w in (.16, .18)], up=(0, 1, 0)), 40)
    d = (top - foot).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    c.mesh("Body", "iron", K.loft([top - side * .55, top + side * .55], [K.rect(.5, .5, .1)] * 2, up=tuple(d)), 30)
    # a pry bar through the hide of the neck
    c.mesh("Neck", "iron", K.taper([(.5, -5.4, 3.9), (1.7, -5.9, 5.0), (2.3, -6.3, 5.9), (2.75, -6.2, 6.15)], [.14, .13, .12, .07], K.circle(6), tip=False), 40)


def lathe_at(p, r, h):
    return turned(lathe([(0, 0), (r, .02), (r * .7, h), (0, h + .02)], 6), at(*p))


def lantern(c):
    top = Vector(LANTERN)
    z = top.z + .12
    c.mesh("Body", "iron", turned(lathe([(0, -.24), (.20, -.20), (.24, 0), (.20, .20), (0, .24)], 8), at(*top)), 45)
    links = []
    for i in range(5):
        spin = Matrix.Rotation(math.pi / 2, 4, "X") if i % 2 else Matrix.Rotation(math.pi / 2, 4, "Y")
        ring = [(math.cos(a) * .17, math.sin(a) * .17, 0) for a in np.linspace(0, math.tau, 9)]
        links.append(turned(K.iron_band(ring, .09, .09, 9), at(top.x, top.y, z - i * .27, spin)))
    c.mesh("Lantern", "iron", join(*links), 45)
    c.mesh("Lantern", "iron", turned(lathe([(0, -.30), (.29, -.20), (.34, 0), (.29, .20), (0, .30)], 6), at(*top)), 45)
    base = Vector((top.x, top.y, top.z - 2.60))
    put = lambda shape: turned(shape, at(*base))
    c.mesh("Lantern", "iron", put(lathe([(0, -.05), (.52, 0), (.55, .16), (.44, .2), (0, .2)], 6)), 30)
    c.mesh("Lantern", "iron", put(lathe([(0, .98), (.46, .98), (.58, 1.06), (.22, 1.36), (.1, 1.4), (.12, 1.52), (0, 1.55)], 6)), 30)
    for i in range(6):
        a = math.tau * i / 6
        p = base + Vector((math.cos(a) * .44, math.sin(a) * .44, .18))
        c.mesh("Lantern", "iron", beam_box(p, p + Vector((0, 0, .84)), .08, .08), 30)
    c.mesh("Lantern", "glass", put(lathe([(0, .2), (.31, .2), (.38, .55), (.28, .95), (0, .97)], 6)), 60)


def tooth(c, part, base, tip, r, broken=False, mat="tooth"):
    base, tip = Vector(base), Vector(tip)
    mid = base.lerp(tip, .55) + Vector((0, -.12, 0)) * min(1, (tip - base).length)
    if broken:
        end = base.lerp(mid, .85)
        c.mesh(part, mat, K.taper([base, base.lerp(end, .5), end], [r, r * .9, r * .7], K.circle(5, .8), tip=False), 30)
        c.mesh(part, mat, K.taper([end - Vector((0, 0, .05)), end + Vector((r * .2, 0, r * 1.4))], [r * .55, 0], K.circle(4), tip=True), 30)
    else:
        c.mesh(part, mat, K.taper([base, mid, tip], [r, r * .66, 0], K.circle(5, .8), tip=True), 45)


def mouth(c):
    jaw, head = jaw_field(), head_field()
    for sx in (1, -1):
        # the two great tusks of the underbite
        tooth(c, "Jaw", (sx * 1.02, -12.35, 1.95), (sx * 1.38, -12.6, 4.15 if sx > 0 else 3.9), .36, broken=sx < 0)
        for i, (y, long, r, broke) in enumerate(((-11.75, .95, .22, False), (-11.2, .55, .17, True), (-10.6, .80, .19, False), (-9.95, .45, .15, False), (-9.35, .60, .16, sx > 0))):
            z = reach(jaw, (sx * 1.02, y, 1.8), (0, 0, 1)).z - .12
            tooth(c, "Jaw", (sx * 1.04, y, z), (sx * 1.16, y - .08, z + long), r, broke)
        for y, long, r in ((-11.65, .62, .17), (-11.0, .9, .2), (-10.35, .48, .14), (-9.6, .62, .15)):
            tooth(c, "Head", (sx * 1.08, y - .1, 2.55), (sx * 1.2, y - .15, 2.55 - long), r)
    for x, long in ((-.55, .42), (0, .3), (.55, .48)):
        tooth(c, "Jaw", (x, -12.7, 2.3), (x * 1.1, -12.95, 2.3 + long), .15)
    # tongue, dark, in the floor of the mouth
    c.mesh("Jaw", "gum", K.taper([(0, -8.4, 2.1), (0, -9.8, 2.28), (0, -11.3, 2.2), (0, -11.9, 2.12)], [.55, .72, .5, .2], K.circle(7, .35), tip=False), 60)


def claws(c, part, foot):
    x, y, _ = foot
    for k, (dx, long) in enumerate(((-.48, .75), (0, .95), (.48, .8))):
        base = Vector((x + .08 + dx, y - .85 + abs(dx) * .35, .42))
        tip = base + Vector((dx * .35, -long * .8, -.40))
        c.mesh(part, "claw", K.taper([base, base.lerp(tip, .55) + Vector((0, 0, .14)), tip], [.22, .14, 0], K.circle(5, .8), tip=True), 40)


def creature():
    c = Creature("Slagback", "slagback", (0, 0, 3.2), (0, -11.0, 3.0))
    c.dense = {"Head": 1.45, "Jaw": 1.2, "Chest": 1.0, "Lantern": 1.3}
    c.flinch = ["Spine", "Neck"]
    for name, surface, colour in (("clinker", "slag", IRON_C), ("plate", "slag", rgb(86, 78, 70)), ("belly", "leather", DARK), ("face", "slag", rgb(66, 59, 53)),
                                  ("tooth", "bone", BONE), ("claw", "horn", rgb(52, 44, 38)), ("gum", "flesh", rgb(96, 34, 26)), ("eye", "eye", rgb(40, 14, 6)),
                                  ("iron", "iron", rgb(78, 70, 64)), ("timber", "wood", TIMBER), ("glass", "skin", rgb(150, 104, 48)), ("core", "flesh", rgb(168, 74, 30))):
        c.material(name, surface, colour)

    chest, body, neck = chest_field(), body_field(), neck_field()
    c.soft("Chest", "clinker", Clinker(chest, .24), 3200, .13, hard=26)
    c.soft("Body", "clinker", Clinker(body, .22), 2300, .13, hard=26)
    c.soft("Neck", "clinker", Clinker(neck, .18), 1100, .12, hard=26)
    c.soft("Head", "face", Clinker(head_field(), .09), 3200, .08, hard=32)
    c.soft("Jaw", "face", Clinker(jaw_field(), .08), 1100, .08, hard=32)
    for i, (field, tris) in enumerate(zip(tail_fields(), (800, 560, 420, 950))):
        c.soft(f"Tail{i + 1}", "clinker", Clinker(field, .16 if i < 3 else .24), tris, .1, hard=26)
    for part, field in limbs().items():
        tris = 420 if "Upper" in part else 300 if "Lower" in part else 340
        c.soft(part, "clinker", Clinker(field, .12), tris, .09, hard=28)
    claws(c, "FrontLeftFoot", F_FOOT)
    claws(c, "BackLeftFoot", B_FOOT)

    for i, (y, half, high, on, lean) in enumerate(PLATES):
        field = {"Neck": neck, "Chest": chest, "Body": body}[on]
        z = min(reach(field, (0, y + d, 2.0), (0, 0, 1), 6).z for d in (-half * .6, 0, half * .6)) - .65
        c.mesh(f"Plate{i + 1}", "plate", slab(y, z, half, high + .6, lean, 3 + i), 28)
        c.plate_at = getattr(c, "plate_at", []) + [(0, y, z + .30)]
        if i in SHED:
            core = Soft()
            side = 1 if (3 + i) % 2 else -1
            cx = side * .34
            core.ball((cx, y, z + .60), (.80, half * 1.02, .40), .1)
            core.ball((cx - side * .12, y - half * .42, z + .58), (.40, .46, .32), .2)
            core.ball((cx + side * .10, y + half * .45, z + .55), (.36, .40, .30), .2)
            for k in range(7):
                turn = math.tau * k / 7 + i
                spot = (cx + math.cos(turn) * .72, y + math.sin(turn) * half * 1.02, z + .66 + .06 * (k % 2))
                c.mesh(on, "plate", rock(spot, .22 + .07 * (k % 3), 700 + i * 10 + k, .9), 22)
            c.soft(on, "core", core, 220, .09, hard=70)
        # the clinker heaped round its root
        for k in range(6):
            sx = 1 if k % 2 else -1
            yy = y + (k // 2 - 1) * half * .85
            p = reach(field, (sx * .92, yy, 2.0), (0, 0, 1), 6)
            c.mesh(on, "clinker", rock(p - Vector((0, 0, .08)), .36 + .12 * ((i + k) % 3), 100 + i * 10 + k, .65), 25)
    rubble(c, "Chest", chest, [((0, -4.2, 3.2), (1, -.2, .7), .75), ((0, -2.0, 3.2), (1, 0, .55), .62), ((0, -.9, 3.3), (1, .2, .9), .5),
                               ((0, -3.6, 3.2), (-1, 0, .75), .85), ((0, -1.6, 3.2), (-1, 0, .4), .55), ((0, -2.8, 3.2), (-1, 0, 1.1), .6),
                               ((0, -4.6, 3.2), (-1, -.4, .5), .5)], 200)
    rubble(c, "Body", body, [((0, 1.2, 3.1), (1, 0, .8), .55), ((0, 3.4, 3.1), (1, .2, .5), .7), ((0, 2.6, 3.1), (-1, 0, .9), .75),
                             ((0, 4.3, 3.1), (-1, .5, .5), .55), ((0, .6, 3.1), (-1, 0, .5), .6)], 300)
    tail4 = tail_fields()[3]
    rubble(c, "Tail4", tail4, [((0, 11.85, 1.9), w, .5) for w in ((1, .2, .5), (-1, .2, .5), (0, .3, 1), (.5, 1, .2), (-.5, 1, .2))], 400)

    for sx in (1, -1):
        e = Vector((sx * (EYE[0] - .19), EYE[1], EYE[2] - .02))
        c.mesh("Head", "eye", turned(K.eye(.14, 8), at(*e)), 60)
        lid = [(sx * 1.02, -8.95, 3.78), (sx * 1.36, -9.3, 3.69), (sx * 1.20, -9.82, 3.66)]
        c.mesh("Head", "face", K.taper(lid, [.10, .17, .08], K.circle(6, .6), tip=False), 45)
    mouth(c)
    mine_things(c)
    lantern(c)
    # the throat sac: it rests inside the neck and swings down when it gathers a lob
    s = Soft()
    s.ball((0, -6.5, 2.75), (.95, 1.05, .75), .2)
    s.limb((0, -6.2, 2.9), (0, -5.3, 3.85), .6, .45, .3)
    c.soft("Throat", "belly", s, 220, .1)

    c.blend = [("Body", "Chest", .4), ("Chest", "Neck", .4), ("Neck", "Head", .3)]
    c.joint("Root", "HumanoidRootPart", "Body", HIPS)
    c.joint("Spine", "Body", "Chest", SPINE)
    c.joint("Neck", "Chest", "Neck", NECK)
    c.joint("Head", "Neck", "Head", HEAD)
    c.joint("Jaw", "Head", "Jaw", JAW)
    c.joint("Throat", "Neck", "Throat", THROAT)
    for sx, side in ((1, "Left"), (-1, "Right")):
        m = lambda p: (p[0] * sx, p[1], p[2])
        for end, under, pts in (("Front", "Chest", (F_TOP, F_KNEE, F_FOOT)), ("Back", "Body", (B_TOP, B_KNEE, B_FOOT))):
            n = end + side
            c.joint(n + "Upper", under, n + "Upper", m(pts[0]))
            c.joint(n + "Lower", n + "Upper", n + "Lower", m(pts[1]))
            c.joint(n + "Foot", n + "Lower", n + "Foot", m(pts[2]))
            if side == "Right":
                for seg in ("Upper", "Lower", "Foot"):
                    c.mirrors[f"{end}Right{seg}"] = f"{end}Left{seg}"
    under = "Body"
    for i, p in enumerate(TAILS):
        c.joint(f"Tail{i + 1}", under, f"Tail{i + 1}", p)
        under = f"Tail{i + 1}"
    for i, (_, _, _, on, _) in enumerate(PLATES):
        c.joint(f"Plate{i + 1}", on, f"Plate{i + 1}", c.plate_at[i])
    c.joint("Lantern", "Body", "Lantern", LANTERN)

    c.flow = flow
    c.paint = paint
    return c


def flow(P, part, mat):
    return np.tile(np.array((0, 1.0, 0)), (len(P), 1))


# ---------------------------------------------------------------- the colour and the fire in it

def paint(c):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    n1 = c.noise(P, .55, 31, 3)
    n2 = c.noise(P, 2.6, 5, 3)
    n3 = c.noise(P, 9.0, 11, 2)

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    hide = c.mat("clinker", "plate", "face")
    skin = c.mat("clinker", "face")
    edge, who = cells(wobbled(P))
    fine, fine_who = cells(wobbled(P * 1.3), 2.6, 9)
    # every block its own shade of iron, brown where it has rusted, glassy black where it ran
    c.colour[hide] *= (.72 + .62 * who)[hide][:, None]
    lay(RUST, ramp(n1 + (n2 - .5) * .6, .55, .72) * .6, hide)
    lay(rgb(22, 19, 20), (who > .82) * .6, hide)
    c.rough[hide & (who > .82)] = .66
    lay(rgb(96, 88, 80), ramp(1 - edge, .72, .86) * ramp(edge, .10, .2) * .55, hide)    # worn edges of the blocks
    lay(rgb(14, 11, 10), ramp(-fine, -.07, -.02) * .7, hide)                            # small cracks
    c.rough[hide] = np.clip(c.rough[hide] + (n3 - .5)[hide] * .2, .6, 1)
    # ash has settled on whatever faces the sky
    ash = ramp(N[:, 2] + (n2 - .5) * .7, .35, .85) * ramp(n1, .28, .55) * ramp(z, 2.4, 3.8) * ramp(edge, .05, .16)
    c.colour[hide] *= (.55 + .55 * ramp(z, 1.0, 4.2))[hide][:, None]
    lay(ASH, ash * .80, c.mat("clinker", "plate", "face", "iron", "timber"))
    c.rough[hide] = np.maximum(c.rough[hide], (ash * .9)[hide])
    # pits, and old wounds gone pale
    lay(rgb(20, 16, 14), ramp(n3, .72, .80) * .35, hide)

    def scar(a, b, wide, only):
        a, b = np.array(a, float), np.array(b, float)
        q = P + (n2 - .5)[:, None] * .18
        h = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(q - a - h[:, None] * (b - a), axis=1)
        lay(rgb(132, 104, 90), ramp(-d, -wide * 1.7, -wide * .7) * .8, only)
    for dy in (0, .45, .9):
        scar((3.2, -3.9 + dy, 4.4), (2.9, -3.0 + dy, 2.6), .08, c.on("Chest"))
    scar((-1.75, -9.9, 4.0), (-1.2, -8.3, 2.7), .09, c.on("Head"))
    scar((.4, -11.6, 3.7), (-.9, -10.4, 3.9), .06, c.on("Head"))

    # the seams: the grooves between the blocks glow where the hide is thin, low down and in the folds
    groove = ramp(-edge, -.10, -.015)
    lowness = ramp(-(z + (n1 - .5) * 1.4), -2.5, -1.5) * ramp(-np.abs(x) - (n1 - .5), -3.6, -2.4)
    folds = np.zeros(len(P))
    for p, r in ((NECK, 2.2), (HEAD, 1.7), (TAILS[0], 1.7)):
        d = np.abs(y - p[1])
        folds = np.maximum(folds, ramp(-d, -.9, -.2) * ramp(-z, -4.4, -2.6))
    heart = np.zeros(len(P))
    for i, (py, half, _, _, _) in enumerate(PLATES):
        d = np.hypot(np.abs(x) / 1.5, (y - py) / (half * 1.35))
        heart = np.maximum(heart, ramp(-d, -1.25, -.7) * ramp(z, 4.0, 4.6))
    open_ = np.clip(lowness * .95 + folds + heart * .9, 0, 1) * ramp(c.noise(P, .8, 77, 2), .28, .50)
    seam = groove * open_ * skin
    faint = ramp(-fine, -.04, -.01) * ramp(lowness, .7, 1.0) * ramp(n1, .55, .7) * skin
    heat = np.clip(seam * (.70 + .40 * ramp(n2, .40, .70)) + faint * .35, 0, 1)
    heat = heat * np.where(c.on(*[f"{e}{s}Foot" for e in ("Front", "Back") for s in ("Left", "Right")]), .25, 1.0)
    lay(rgb(74, 22, 8), ramp(heat, .02, .3) * .8)
    glow = GLOW * heat[:, None]

    plate = c.mat("plate") & c.on("Plate1", "Plate2", "Plate3", "Plate4", "Plate5")
    base = np.zeros(len(P))
    for i, (py, half, high, _, _) in enumerate(PLATES):
        m = c.on(f"Plate{i + 1}")
        if m.any():
            low = z[m].min()
            base[m] = 1 - np.clip((z[m] - low) / (high * .78), 0, 1)
    crack = np.abs(c.noise(P * np.array((1.3, 1.0, .55)), 1.1, 61, 3) - .5)
    vein = ramp(-crack, -.052, -.014) * ramp(base, .02, .45) * plate
    lay(rgb(84, 28, 12), vein * .7)
    glow = glow + GLOW * (vein * (.12 + .30 * base))[:, None]
    # slag cooled in layers: the plates are banded
    band = np.sin((z + y * .35 + (n1 - .5) * .9) * 7.0)
    c.colour[plate] *= (1 + .16 * band + .10 * (n2 - .5))[plate][:, None]
    lay(ASH, ramp(band, .75, .95) * ramp(n1, .45, .65) * .35, plate)

    hot = ramp(base, .45, 1.0) * ramp(c.noise(P, 1.5, 37, 3), .30, .70) * plate
    glow = glow + GLOW * (hot * .09)[:, None]

    belly = c.mat("belly")
    lay(rgb(120, 40, 14), ramp(n2, .42, .66), belly)
    glow = glow + GLOW * (belly * ramp(c.noise(P, 1.6, 13, 2), .38, .62) * .85)[:, None]

    core = c.mat("core")
    veins = ramp(-np.abs(c.noise(P, 2.2, 91, 3) - .5), -.06, -.015)
    crust = ramp(c.noise(P, 1.9, 23, 2), .50, .62)
    lay(rgb(212, 110, 36), ramp(n2, .42, .68) * .8, core)
    lay(rgb(96, 30, 14), veins * .9, core)
    lay(rgb(52, 26, 18), crust * .6, core)
    glow = np.where(core[:, None], np.array((.92, .40, .07)) * ((.60 + .40 * ramp(n2, .4, .7)) * (1 - veins * .6) * (1 - crust * .6))[:, None], glow)
    c.wet[core] = .5
    c.height[core] *= .6

    eye = c.mat("eye")
    milky = eye & (x < 0)
    lay(rgb(150, 142, 128), np.ones(len(P)) * .85, milky)
    pupil = ramp(-np.hypot((y - EYE[1]) / .07, (z - EYE[2]) / .15), -1.2, -.7)
    lit = eye & (x > 0)
    lay(rgb(118, 56, 16), np.ones(len(P)) * .9, lit)
    lay(rgb(6, 3, 2), pupil, lit)
    glow[lit] = (GLOW * .5 * (1 - pupil)[:, None])[lit]
    c.wet[eye] = .7

    gum = c.mat("gum")
    lay(rgb(36, 10, 8), ramp(n2, .4, .65) * .7, gum)
    glow = glow + GLOW * (gum * ramp(y, -10.4, -8.6) * .55)[:, None]                  # the furnace at the back of the throat
    c.wet[gum] = .7

    tooth_ = c.mat("tooth")
    root = np.minimum(np.abs(z - 2.0), np.abs(z - 2.55))
    lay(rgb(86, 56, 34), ramp(-root, -.65, -.05) * .85 + ramp(n2, .55, .72) * .4, tooth_)
    lay(rgb(52, 36, 24), ramp(c.noise(P * np.array((9.0, 9.0, 2.0)), 1.0, 71, 1), .66, .8) * .6, tooth_)
    claw = c.mat("claw")
    lay(rgb(128, 108, 88), ramp(-z, -.3, -.02) * .5 + ramp(n2, .6, .75) * .3, claw)

    iron = c.mat("iron")
    rust = ramp(n2 + (n3 - .5) * .7, .42, .62)
    lay(RUST, rust * .9, iron)
    lay(rgb(160, 92, 44), ramp(n3, .66, .80) * rust, iron)
    c.metal[iron] = (.85 - .75 * rust)[iron]
    c.rough[iron] = (.42 + .42 * rust)[iron]
    wood = c.mat("timber")
    grain = c.noise(P * np.array((6.0, 1.2, 6.0)), 1.0, 44, 2)
    lay(rgb(48, 34, 24), ramp(grain, .50, .68) * .8 + ramp(n2, .6, .75) * .4, wood)
    c.colour[wood] *= 1.25
    lay(rgb(128, 108, 86), ramp(grain, .25, .4) * .0 + ramp(-grain, -.34, -.22) * .5, wood)

    glass = c.mat("glass")
    flame = ramp(-np.hypot(np.hypot(x - LANTERN[0], y - LANTERN[1]), (z - (LANTERN[2] - 2.0)) * .8), -.42, -.1)
    lay(rgb(236, 180, 90), flame, glass)
    lay(rgb(40, 28, 18), ramp(n3, .5, .7) * .6, glass)                                 # soot on the panes
    glow = glow + np.array((1.0, .62, .22)) * (glass * (.28 + .6 * flame) * (1 - ramp(n3, .55, .75) * .5))[:, None]
    c.glow[:] = np.clip(glow, 0, 1)


CLOSE = (("head", (0, -10.2, 2.9), 62, 8, 7.6), ("mouth from the front", (0, -11.5, 2.8), 8, 8, 6.4), ("plates from the side", (0, -.6, 5.2), 90, 6, 13.0),
         ("near shoulder and pick", (2.2, -3.0, 4.6), 48, 18, 7.6), ("rail, wheel and lantern", (-3.0, 4.2, 4.6), -62, 14, 8.4), ("fore foot", (4.0, -4.6, 1.2), 46, 14, 4.6),
         ("tail club", (0, 10.8, 2.2), 118, 16, 6.6), ("from above", (0, -.5, 3.5), 40, 55, 24.0))
