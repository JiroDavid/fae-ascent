"""The Antler King (docs/combat/CREATURES.md 2.6): a red deer stag, old, feared and half broken: knights have come for him.

    python3 art/mobs/pbr.py antler_king          model, maps, FBX, rig
    python3 art/mobs/stage.py antler_king        the review sheet and the six poses

Blender space: x the stag's left, -y its front, z up, the floor at 0."""
import math

import numpy as np
from mathutils import Matrix, Vector

import parts_kit as K
from pbr import Creature, rgb
from shapes import Soft, at, curve, turned

# an old animal of a cold wood: the coat has gone to slate and the muzzle to grey
TIMBER, TIMBER_DARK, BONE = rgb(86, 74, 66), rgb(40, 34, 32), rgb(204, 196, 178)
MOSS, LICHEN = rgb(82, 90, 70), rgb(140, 144, 122)
HOOF, EYE = rgb(50, 43, 38), rgb(14, 12, 12)
HIDE, LEG_DARK, ANTLER_BASE = rgb(78, 66, 58), rgb(38, 32, 30), rgb(88, 72, 58)
ANTLER_MID, BARK, BANNER = rgb(158, 142, 118), rgb(66, 52, 40), rgb(84, 30, 30)
STEEL, GRIP, SCAR = rgb(112, 108, 104), rgb(56, 38, 28), rgb(124, 108, 100)

# the joints, left side; the right one is the mirror
SHOULDER, CARPUS, F_FET = (1.22, -2.85, 5.9), (1.19, -3.0, 2.75), (1.17, -3.05, .98)
HIP, HOCK, B_FET = (.95, 3.0, 7.0), (1.05, 4.2, 3.5), (1.05, 3.85, 1.08)
ROOT_AT, SPINE, NECK, TAIL = (0, 3.0, 7.0), (0, .3, 7.0), (0, -3.25, 7.65), (0, 4.5, 8.05)
# the head is drawn upright (HEAD, JAW, BURR) and then set where it is carried: low, forward, nose down
HEAD, JAW, BURR = (0, -5.7, 10.95), (0, -6.0, 10.45), (.50, -5.82, 12.02)
HEAD_AT, HEAD_PITCH, HEAD_SIZE = (0, -6.50, 8.95), 19.0, 1.12
ANTLER_PITCH = 9.0           # the crown keeps its angle however the skull is tipped
EYE_AT = (.55, -6.55, 10.98)  # drawn space, left
BIG = 1.27              # the antler he still has, against the one he had
BROKEN = -1


def placing(size=1.0, about=HEAD, pitch=HEAD_PITCH):
    """Drawn space -> where the head is carried. size grows it about a drawn point."""
    a = math.radians(pitch)
    turn = np.eye(4)
    turn[1:3, 1:3] = ((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a)))
    move = lambda v: np.block([[np.eye(3), np.array(v, float)[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])
    grow = move(about) @ np.diag((size, size, size, 1.0)) @ move(-np.array(about, float))
    return move(HEAD_AT) @ turn @ move(-np.array(HEAD, float)) @ grow


def put(M, p):
    return Vector((M[:3, :3] @ np.array(p, float) + M[:3, 3]).tolist())


def back(M, P):
    inv = np.linalg.inv(M)
    return P @ inv[:3, :3].T + inv[:3, 3]


def crowned(size, side):
    """The antler's own matrix: its burr stays where the tipped skull puts it."""
    burr = (BURR[0] * side, BURR[1], BURR[2])
    M = placing(size, burr, ANTLER_PITCH)
    M[:3, 3] += np.array(put(placing(1.0), burr)) - np.array(put(M, burr))
    return M


HEAD_M, ANTLER_M = placing(HEAD_SIZE), {1: crowned(BIG, 1), -1: crowned(1.0, -1)}
JAW_AT, BURR_AT = put(HEAD_M, JAW), {side: put(ANTLER_M[side], (BURR[0] * side, BURR[1], BURR[2])) for side in (1, -1)}


def body_field():
    s = Soft(True)
    s.ball((0, .32, 6.85), (1.46, 1.20, 1.64), .3)                     # round the spine joint
    s.ball((0, 1.45, 7.45), (.98, 1.70, 1.05), .5)                     # loin, drawn up
    s.ball((0, .95, 6.70), (1.20, 1.80, 1.04), .5)                     # belly
    s.ball((0, 3.10, 7.30), (1.16, 1.48, 1.22), .45)                   # pelvis
    s.ball((.80, 2.35, 7.88), (.40, .80, .42), .4)                     # point of the hip, standing out
    s.ball((.80, 3.15, 6.98), (.62, .96, 1.02), .45)                   # the haunch covers the top of the thigh
    s.ball((0, 4.20, 7.90), (.52, .55, .55), .4)
    s.limb((1.55, 2.05, 6.05), (1.40, 1.20, 7.55), .20, .12, .45, cut=True)    # hollow of the flank
    s.limb((0, 1.2, 8.65), (0, 3.6, 8.90), .10, .14, .25, cut=True)    # furrow along the spine
    return s


def chest_field():
    s = Soft(True)
    s.ball((0, -1.45, 6.85), (1.74, 1.90, 2.22), .4)                   # ribs
    s.limb((0, -2.70, 9.40), (0, -.45, 8.20), 1.08, .55, .55, .75)     # withers, a bull's hump
    s.ball((0, -2.95, 6.30), (1.42, 1.38, 1.78), .45)                  # brisket
    s.limb((0, -2.75, 5.35), (0, -.20, 5.65), .62, .44, .45)           # breastbone
    s.ball((0, .32, 6.85), (1.46, 1.20, 1.64), .5)
    s.ball(NECK, 1.62, .55)
    s.limb((.92, -2.05, 8.85), (1.42, -3.50, 6.70), .55, .86, .34, .72)        # shoulder blade
    s.limb((1.42, -3.50, 6.65), (1.32, -2.72, 5.50), .84, .70, .32, .82)       # upper arm
    s.limb((1.10, -1.95, 7.15), (1.30, -2.60, 5.60), .80, .62, .34, .74)       # triceps
    s.limb((2.35, -1.20, 8.20), (2.25, -1.60, 5.75), .14, .20, .45, cut=True)  # behind the shoulder
    s.limb((2.05, -3.00, 8.35), (2.30, -3.90, 7.15), .10, .10, .4, cut=True)   # front edge of the blade
    return s


def neck_field():
    s = Soft(True)
    mid = (0, -4.90, 8.35)
    s.ball(NECK, 1.72, .3)
    s.limb((0, -3.35, 7.75), mid, 1.76, 1.46, .35, .78)
    s.limb(mid, HEAD_AT, 1.46, .90, .3, .82)
    s.limb((0, -2.90, 9.05), (0, -5.55, 9.30), .94, .52, .55, .68)    # crest
    s.limb((0, -3.90, 6.90), (0, -6.00, 8.20), 1.22, .62, .45, .82)    # throat
    s.ball(HEAD_AT, .82, .25)
    rnd = np.random.default_rng(3)
    # the roots of the mane: hanging masses in the neck's own surface, the loose locks start inside them
    line = [Vector(p) for p in curve([(0, -5.95, 8.05), (0, -5.55, 7.05), (0, -4.80, 6.15), (0, -4.00, 5.65), (0, -3.35, 5.30)], 8)]
    for i, p in enumerate(line):
        long = (.6, 1.0, 1.4, 1.7, 1.8, 1.7, 1.4, 1.0)[i]
        sx = 0 if i % 2 else .62
        a = p + Vector((sx, .08, .25))
        b = a + Vector((sx * .25 + rnd.uniform(-.08, .08), rnd.uniform(-.05, .25), -long))
        m = a.lerp(b, .5) + Vector((0, -.16, 0))
        s.limb(a, m, .56, .32, .3, .8)
        s.limb(m, b, .32, .06, .14, .8)
    return s


def under(field, x, y):
    """The lowest point of a field above x, y."""
    z = np.linspace(2.0, 11.0, 450)
    P = np.stack([np.full_like(z, x), np.full_like(z, y), z], -1)
    return float(z[np.argmax(field.value(P) < 0)])


def lock(c, part, points, width, up, teeth=.3, thick=.24):
    c.mesh(part, "mane", K.fur_clump(points, width, thick, 7, up, teeth), 50)


def mane(c):
    """Long ragged locks, to the knees. Neck locks ride the neck, the longest hang from the chest so no head swing throws them far."""
    rnd = np.random.default_rng(21)
    neck, chest = neck_field(), chest_field()
    u = lambda a, b: rnd.uniform(a, b)
    # under the neck: (x, y, lowest point)
    for x, y, end in ((0, -5.75, 6.7), (.45, -5.30, 5.7), (-.40, -5.05, 5.0), (.05, -4.65, 4.0), (.70, -4.35, 4.6),
                      (-.75, -4.15, 4.3), (.30, -3.95, 3.4), (-.30, -3.65, 3.0)):
        z = under(neck, x, y) + .55
        drop = z - end
        lock(c, "Neck", [(x, y, z), (x * 1.12, y - .28, z - drop * .4), (x * 1.18 + u(-.15, .15), y - .12, end)], u(.62, .85), (0, -1, 0))
    # down both sides of the neck
    for sx in (1, -1):
        for y, z, drop in ((-5.55, 8.5, 1.5), (-4.85, 8.3, 2.2), (-4.10, 8.5, 2.9), (-3.45, 8.4, 3.0)):
            y, z = y + u(-.15, .15), z + u(-.2, .2)
            x = surface_x(neck, y, z) - .16
            low = max(surface_x(neck, y + .25, z - drop * .5), x) + .08
            lock(c, "Neck", [(sx * x, y, z), (sx * low, y + .22, z - drop * .5), (sx * (low + u(-.1, .06)), y + .42, z - drop)],
                 u(.55, .8), (sx, 0, 0))
    # the breast: down between the forelegs to the knees
    for x, y, end in ((0, -3.75, 2.55), (.50, -3.80, 3.2), (-.52, -3.70, 2.8), (.20, -2.90, 3.6), (-.22, -2.20, 4.0)):
        z = max(under(chest, x, y) + .7, 5.2)
        lock(c, "Chest", [(x, y, z), (x * 1.05, y - .22, z - (z - end) * .45), (x * 1.1 + u(-.12, .12), y + .02, end)], u(.60, .82), (0, -1, 0))


def strand(c, part, top, long, rnd):
    """One thread of hanging moss: thin, pale, kinked, straight down under its own weight."""
    top = Vector(top)
    way = Vector((rnd.uniform(-.14, .14), rnd.uniform(-.12, .12), 0))
    kink = lambda: Vector((rnd.uniform(-.09, .09), rnd.uniform(-.07, .07), 0))
    pts = [top, top + way * .3 + kink() + Vector((0, 0, -long * .36)), top + way * .7 + kink() + Vector((0, 0, -long * .70)),
           top + way + Vector((0, 0, -long))]
    w = rnd.uniform(.028, .046)
    c.mesh(part, "moss", K.taper(pts, [w, w * 1.15, w * .7, 0], K.circle(3)), 70)


def moss(c, part, at_, long, count, rnd, spread=.2):
    for i in range(count):
        q = Vector(at_) + Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), rnd.uniform(-.08, .08)))
        strand(c, part, q, long * (1 if i == 0 else rnd.uniform(.3, .85)), rnd)


def banner(c, part, over, width, drop, seed):
    """A torn war banner snagged over the beam: one sheet of cloth with folds, the hem ripped in a few broad teeth."""
    rnd = np.random.default_rng(seed)
    over = Vector(over)
    cols, rows, thick = 8, 8, .05
    hem = [drop * v for v in (.78, 1.0, .93, .62, .70, .88, .84, .55, .66)]
    front, back_ = [], []
    for r in range(rows + 1):
        v = r / rows
        for k in range(cols + 1):
            u = k / cols - .5
            fold = math.sin(u * 9.0 + seed) * .16 * min(v * 2.5, 1) + rnd.uniform(-.025, .025)
            if v < .2:                                                    # up and over the beam
                y, z = .30 - .72 * (v / .2), .30 - .08 * (v / .2)
            else:
                t = (v - .2) / .8
                y, z = -.42 + fold, .22 - t * hem[k]
            q = over + Vector((u * width * (1 - .22 * v), y, z))
            front.append(tuple(q))
            back_.append(tuple(q + Vector((0, thick if v >= .2 else 0, -thick if v < .2 else 0))))
    n, faces = len(front), []
    ix = lambda r, k: r * (cols + 1) + k
    for r in range(rows):
        for k in range(cols):
            if (r, k) in ((5, 2), (4, 5)):                                # two holes
                for a, b in ((ix(r, k), ix(r, k + 1)), (ix(r, k + 1), ix(r + 1, k + 1)), (ix(r + 1, k + 1), ix(r + 1, k)), (ix(r + 1, k), ix(r, k))):
                    faces.append((a, b, b + n, a + n))
                continue
            faces.append((ix(r, k), ix(r + 1, k), ix(r + 1, k + 1), ix(r, k + 1)))
            faces.append((ix(r, k) + n, ix(r, k + 1) + n, ix(r + 1, k + 1) + n, ix(r + 1, k) + n))
    rim = [ix(0, k) for k in range(cols + 1)] + [ix(r, cols) for r in range(1, rows + 1)]
    rim += [ix(rows, k) for k in range(cols - 1, -1, -1)] + [ix(r, 0) for r in range(rows - 1, 0, -1)]
    faces += [(b, a, a + n, b + n) for a, b in zip(rim, rim[1:] + rim[:1])]
    c.mesh(part, "banner", (front + back_, faces), 50)


def sword(c, part, hilt, tip):
    """A knight's arming sword, jammed where he left it: blade, cross, grip, pommel."""
    a, b = Vector(hilt), Vector(tip)
    d = (b - a).normalized()
    side = d.cross(Vector((0, 1, 0))).normalized()
    diamond = [(-.5, 0), (0, -.13), (.5, 0), (0, .13)]
    grip_end = a + d * .85
    blade = (b - grip_end).length
    c.mesh(part, "steel", K.taper([grip_end, grip_end + d * blade * .8, grip_end + d * blade * .93, b], [.42, .34, .24, 0],
                                  diamond, (0, -1, 0)), 30, .02)
    c.mesh(part, "steel", K.loft([grip_end - side * .72, grip_end, grip_end + side * .72],
                                 [K.rect(.13, .13, .03), K.rect(.22, .22, .05), K.rect(.13, .13, .03)], (0, 0, 1)), 35)
    c.mesh(part, "grip", K.taper([a + d * .08, a + d * .45, grip_end], [.19, .23, .19], K.circle(7), (0, -1, 0), False), 40)
    c.mesh(part, "steel", turned(K.eye(.17, 7), at(*a)), 35)


def crown(c):
    """What hangs in the antlers: torn banners, moss and one sword. All in the big one but a rag and a little moss."""
    rnd = np.random.default_rng(31)
    on = lambda side, p: put(ANTLER_M[side], (p[0] * side, p[1], p[2]))
    part = {1: "AntlerLeft", -1: "AntlerRight"}
    big = antler_field(1).path

    def along(i):
        q = big[i]
        return on(1, (q.x, q.y, q.z))
    banner(c, "AntlerLeft", along(5), 1.85, 2.9, 3)
    banner(c, "AntlerLeft", along(11), 1.35, 2.1, 8)
    banner(c, "AntlerRight", on(-1, (-antler_field(-1).path[6].x, antler_field(-1).path[6].y, antler_field(-1).path[6].z)), .62, 1.1, 5)
    fork = along(8)
    sword(c, "AntlerLeft", fork + Vector((-.65, -.60, 2.05)), fork + Vector((1.30, .10, -2.75)))
    for i, long, count in ((3, 1.6, 10), (7, 2.5, 13), (9, 1.4, 8), (13, 1.8, 11), (15, 1.1, 7)):
        moss(c, "AntlerLeft", along(i) + Vector((0, 0, -.15)), long, count, rnd)
    stump = antler_field(-1).path
    moss(c, "AntlerRight", on(-1, (-stump[4].x, stump[4].y, stump[4].z)) + Vector((0, 0, -.2)), 1.7, 11, rnd)
    # and in the mane: threads caught in the locks, down the front of him
    for part_, x, y, z, long, count in (("Neck", .30, -6.05, 7.15, 1.9, 11), ("Neck", -.90, -4.75, 6.6, 2.0, 11), ("Neck", 1.0, -4.05, 6.4, 2.2, 11),
                                       ("Chest", -.35, -4.20, 4.9, 2.1, 12), ("Chest", .65, -4.05, 5.3, 1.7, 9), ("Neck", -1.35, -3.6, 7.3, 1.8, 9),
                                       ("Neck", 1.50, -4.4, 7.7, 1.7, 9)):
        moss(c, part_, (x, y, z), long, count, rnd, .18)


def splinters(c):
    """The broken beam ends in torn fibres of bone."""
    rnd = np.random.default_rng(41)
    path = antler_field(BROKEN).path
    end, way = path[-1], (path[-1] - path[-3]).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    for i, long in enumerate((1.45, .55, 1.0, .35, 1.20, .50, .75, .30)):
        a = math.tau * i / 8
        off = (u * math.cos(a) + v * math.sin(a)) * .25
        root = end + off - way * .3
        shard = K.horn([root, root + way * long * .55 + off * .35, root + way * (long + .3) + off * .15], rnd.uniform(.14, .19), 0, 4, 4, .7)
        c.mesh("AntlerRight", "splinter", turned(shard, Matrix(ANTLER_M[BROKEN].tolist())), 25)


def surface_x(field, y, z, start=0.0):
    """Where the left flank of a field is, on the line across at y, z."""
    x = np.linspace(start, 3, 600)
    P = np.stack([x, np.full_like(x, y), np.full_like(x, z)], -1)
    return float(x[np.argmax(field.value(P) > 0)])


def head_field(mirror=True):
    s = Soft(mirror)
    s.ball((0, -5.92, 11.10), (.70, .72, .66), .2)                     # skull
    s.ball(HEAD, .66, .25)
    s.ball((0, -6.00, 10.62), (.38, .40, .34), .2)                     # round the jaw's hinge
    s.limb((0, -6.15, 11.22), (0, -8.40, 10.14), .44, .21, .22, .85)   # the long nasal bone
    s.limb((.21, -6.30, 10.74), (.18, -8.28, 9.98), .39, .20, .16, .8)  # upper jaw, flat sided
    s.limb((.15, -8.28, 10.02), (.13, -8.62, 9.94), .21, .16, .12)
    s.ball((.40, -5.98, 10.66), (.40, .60, .52), .2)
    s.limb((.58, -6.35, 10.70), (.62, -5.80, 10.80), .15, .13, .1)     # cheek bone
    s.limb((.22, -6.05, 11.52), (.60, -6.42, 11.38), .20, .16, .14)    # the roof of the socket
    for i in range(10):                                                # the bony ring of the eye
        a = math.tau * i / 10
        s.ball((EYE_AT[0] - .03, EYE_AT[1] + math.cos(a) * .29, EYE_AT[2] + math.sin(a) * .26), .095, .11)
    s.limb((.32, -5.85, 11.52), (.44, -5.80, 12.05), .28, .23, .14)    # pedicle
    s.ball((EYE_AT[0] + .18, EYE_AT[1], EYE_AT[2]), (.30, .22, .19), .04, cut=True)    # deep socket
    s.limb((.66, -6.92, 10.74), (.45, -7.35, 10.50), .12, .07, .08, cut=True)  # pit before the eye
    s.limb((.80, -6.45, 10.36), (.56, -7.30, 10.20), .17, .09, .2, cut=True)   # sunken cheek
    s.limb((.12, -8.74, 10.00), (.28, -8.22, 10.26), .085, .055, .03, cut=True)  # nostril slits
    s.limb((0, -6.55, 11.62), (0, -8.10, 10.74), .05, .05, .12, cut=True)
    return s


def jaw_field():
    s = Soft(True)
    s.limb((.28, -6.05, 10.28), (.13, -8.22, 9.42), .29, .15, .14, .8)
    s.ball((0, -8.24, 9.42), (.22, .24, .15), .14)
    s.ball((.32, -6.20, 10.06), (.22, .46, .40), .2)                   # the heavy angle of the jaw
    s.ball((0, -6.05, 10.36), (.40, .34, .26), .2)                     # round the hinge
    return s


def teeth(c):
    """A line of worn teeth where the lips are gone."""
    head, jaw = head_field(), jaw_field()
    for sx in (1, -1):
        for i in range(8):
            y = -8.45 + i * .19
            up = under(head, .16, y)
            x = surface_x(head, y, up + .09, 0.0) - .035
            long = (.17 if i < 2 else .13) * (1 - .25 * (i % 2))
            c.mesh("Head", "teeth", K.taper([(sx * x, y, up + .07), (sx * (x + .01), y, up - long * .5), (sx * x, y - .01, up - long)],
                                            [.068, .055, 0], K.circle(4)), 30)
        for i in range(5):
            y = -8.25 + i * .2
            z = np.linspace(11.0, 8.5, 500)
            Pz = np.stack([np.full_like(z, .12), np.full_like(z, y), z], -1)
            top = float(z[np.argmax(jaw.value(Pz) < 0)])
            x = surface_x(jaw, y, top - .08, 0.0) - .03
            c.mesh("Jaw", "teeth", K.taper([(sx * x, y, top - .06), (sx * x, y, top + .09)], [.055, 0], K.circle(4)), 30)


class Placed(Soft):
    """A field moved, turned and scaled by M."""

    def __init__(self, field, M):
        self.field, self.M, self.size, self.mirror = field, M, float(np.linalg.norm(M[:3, 0])), field.mirror
        corners = np.array([[(field.low, field.high)[i >> k & 1][k] for k in range(3)] for i in range(8)])
        moved = corners @ M[:3, :3].T + M[:3, 3]
        self.low, self.high = moved.min(0), moved.max(0)

    def value(self, P):
        return self.field.value(back(self.M, P)) * self.size


def antler_field(side):
    """side 1 left, -1 right. Not a mirror pair: the right one carries one tine more on the crown."""
    s = Soft(False)

    def branch(points, r0, r1, n, k=.13):
        path = [Vector((p[0] * side * (1.08 if p[0] > 1 else 1), p[1], p[2])) for p in curve(points, n)]
        for i in range(n - 1):
            a, b = i / (n - 1), (i + 1) / (n - 1)
            s.bone(path[i], path[i + 1], r0 + (r1 - r0) * a ** .8, r0 + (r1 - r0) * b ** .8, k if i == 0 else .03)
        return path
    j = lambda i: (path[i].x * side, path[i].y, path[i].z)
    if side == BROKEN:
        path = branch([BURR, (1.25, -5.25, 12.85), (2.15, -4.65, 13.40), (2.95, -4.30, 13.85)], .60, .34, 10)
        branch([j(1), (.95, -6.75, 12.55), (1.15, -7.70, 12.95), (1.12, -8.15, 13.80)], .35, .075, 9)
        branch([j(5), (2.10, -5.45, 13.65), (2.30, -5.75, 14.05)], .27, .17, 5)
    else:
        path = branch([BURR, (1.25, -5.30, 12.90), (2.75, -4.35, 13.75), (4.35, -4.00, 14.55), (5.55, -4.20, 15.60), (6.15, -4.70, 16.70)],
                      .66, .07, 18)
        branch([j(1), (.95, -6.75, 12.55), (1.15, -7.70, 12.95), (1.12, -8.15, 13.80)], .40, .08, 9)
        branch([j(4), (2.05, -5.90, 13.75), (2.45, -6.55, 14.55), (2.45, -6.55, 15.45)], .34, .08, 9)
        branch([j(8), (3.90, -5.15, 14.95), (4.10, -5.45, 15.85), (3.85, -5.25, 16.65)], .34, .08, 9)
        branch([j(10), (3.95, -3.30, 15.25), (3.55, -3.05, 15.90)], .26, .075, 6)
        branch([j(12), (5.20, -3.20, 15.95), (5.05, -2.80, 16.85)], .31, .076, 7)
        branch([j(13), (6.60, -3.85, 16.00), (7.05, -3.60, 16.85)], .29, .076, 7)
        branch([j(15), (6.65, -5.10, 16.00), (7.10, -5.35, 16.55)], .23, .075, 6)
    if side != BROKEN:
        lower = path[:13]
        for strand_ in range(4):
            ridge = []
            for i, q in enumerate(lower):
                d = (lower[min(i + 1, 12)] - lower[max(i - 1, 0)]).normalized()
                u = d.orthogonal().normalized()
                t = math.tau * (strand_ / 4 + i * .085)
                r = .66 + (.10 - .66) * (i / 17) ** .8
                ridge.append(q + (u * math.cos(t) + d.cross(u) * math.sin(t)) * r * .86)
            for i in range(12):
                w = (.17 - .009 * i) * (1.25 if (i + strand_) % 3 == 0 else .85)
                s.bone(ridge[i], ridge[i + 1], w, w * .9, .05)
    # the burr: a knotted collar where it leaves the skull
    way = (path[1] - path[0]).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    for i in range(11):
        t = math.tau * i / 11
        s.ball(path[0] + way * .14 + (u * math.cos(t) + v * math.sin(t)) * .48, .14 + .035 * math.sin(i * 2.7), .07)
    s.path = path
    return s


def antler_flow(field, M):
    pts = np.array(field.path)
    d = np.diff(pts, axis=0)

    def f(P):
        mid = (pts[:-1] + pts[1:]) / 2
        near = np.argmin(((back(M, P)[:, None] - mid[None]) ** 2).sum(-1), 1)
        out = d[near] @ M[:3, :3].T
        return out / np.linalg.norm(out, axis=-1, keepdims=True)
    return f


def limbs():
    """part -> field, left side."""
    out = {}
    s = out["FrontLeftUpper"] = Soft()
    s.limb((1.22, -2.85, 5.92), (1.22, -2.82, 4.75), .66, .52, .22, .76)
    s.limb((1.22, -2.66, 5.20), (1.20, -2.94, 3.80), .57, .30, .24, .78)       # forearm
    s.limb((1.20, -2.95, 4.00), CARPUS, .32, .26, .18, .84)
    s.limb((1.19, -3.03, 2.98), (1.19, -3.03, 2.55), .35, .31, .14, .92)      # the front "knee"
    s = out["FrontLeftLower"] = Soft()
    s.limb((1.19, -3.02, 2.82), (1.19, -3.02, 2.55), .31, .29, .1, .9)
    s.limb(CARPUS, F_FET, .275, .24, .1, .80)
    s.limb((1.19, -2.83, 2.45), (1.17, -2.88, 1.15), .13, .12, .1, .8)         # tendon
    s.ball((1.17, -3.02, .99), (.29, .35, .31), .12)
    s = out["FrontLeftFoot"] = Soft()
    s.ball(F_FET, (.28, .32, .29), .1)
    s.limb(F_FET, (1.17, -3.30, .52), .26, .31, .12, .92)
    s = out["BackLeftUpper"] = Soft()
    s.limb((.88, 3.0, 6.80), (1.08, 2.50, 5.50), .66, .56, .3, .60)            # thigh
    s.limb((.76, 3.65, 6.70), (1.03, 3.92, 5.60), .40, .30, .3, .66)           # buttock
    s.limb((1.10, 2.55, 5.55), (1.07, 4.00, 3.80), .46, .24, .28, .62)         # second thigh
    s.limb((1.00, 4.05, 5.60), (1.05, 4.50, 3.70), .20, .12, .2, .8)           # the hock's tendon
    s.ball((1.05, 4.20, 3.52), (.25, .32, .34), .14)
    s.ball((1.05, 4.48, 3.66), (.18, .24, .27), .1)
    s = out["BackLeftLower"] = Soft()
    s.ball((1.05, 4.20, 3.50), (.25, .30, .31), .1)
    s.limb(HOCK, B_FET, .28, .22, .1, .78)
    s.limb((1.06, 4.42, 3.30), (1.05, 4.05, 1.30), .12, .11, .1, .8)
    s.ball((1.05, 3.86, 1.08), (.25, .31, .28), .12)
    s = out["BackLeftFoot"] = Soft()
    s.ball(B_FET, (.24, .28, .26), .1)
    s.limb(B_FET, (1.05, 3.56, .48), .22, .27, .12, .92)
    return out


def tail_field():
    s = Soft(True)
    s.ball((0, 4.52, 8.02), .34, .1)
    s.limb((0, 4.55, 8.05), (0, 5.12, 7.20), .34, .22, .15, 1.0)
    for x, long in ((0, .75), (.16, .5)):
        s.limb((x, 5.05, 7.35), (x * 1.6, 5.22, 7.35 - long), .18, .055, .1)
    return s


def creature():
    c = Creature("AntlerKing", "antler_king", (0, 0, 7.0), (0, -7.0, 10.8))
    c.dense = {"Head": 1.8, "Jaw": 1.4, "AntlerLeft": .85}
    c.flinch = ["Spine", "Neck"]
    for name, surface, colour in (("coat", "shortfur", HIDE), ("mane", "mane", TIMBER_DARK), ("face", "bone", TIMBER), ("teeth", "bone", ANTLER_MID),
                                  ("leg", "shortfur", TIMBER), ("antler", "antler", BONE), ("hoof", "hoof", HOOF),
                                  ("eye", "eye", EYE),
                                  ("moss", "moss", LICHEN), ("splinter", "bone", ANTLER_MID),
                                  ("banner", "cloth", BANNER), ("steel", "iron", STEEL), ("grip", "leather", GRIP)):
        c.material(name, surface, colour)

    c.soft("Body", "coat", body_field(), 1700)
    c.soft("Chest", "coat", chest_field(), 2300)
    c.soft("Neck", "mane", neck_field(), 2000, .065)
    head = head_field()
    c.soft("Head", "face", head, 2150, .045)
    ex = surface_x(head_field(), EYE_AT[1], EYE_AT[2], .15)
    for sx in (1, -1):
        e = Vector((sx * (ex - .02), EYE_AT[1], EYE_AT[2]))
        c.mesh("Head", "eye", turned(K.eye(.085, 9), at(*e)), 70)
        # ears laid back
        c.mesh("Head", "face", K.ear((sx * .54, -5.52, 11.42), (sx * 1.66, -4.78, 11.62), .66, (sx * .15, -1, .3), steps=8), 50)
    c.soft("Jaw", "face", jaw_field(), 420, .045)
    teeth(c)

    for part, side in (("AntlerLeft", 1), ("AntlerRight", -1)):
        drawn = antler_field(side)
        c.soft(part, "antler", Placed(drawn, ANTLER_M[side]), 650 if side == BROKEN else 2500, .05, 62)
        c.parts[part][-1]["flow"] = antler_flow(drawn, ANTLER_M[side])
    for part in ("Head", "Jaw"):
        for piece in c.parts[part]:
            if "field" in piece:
                piece["field"] = Placed(piece["field"], HEAD_M)
            else:
                piece["shape"] = turned(piece["shape"], Matrix(HEAD_M.tolist()))

    for part, field in limbs().items():
        tris = 540 if "Upper" in part else 260 if "Lower" in part else 120
        c.soft(part, "coat" if "Upper" in part else "leg", field, tris, .055)
    for part, y in (("FrontLeftFoot", -3.44), ("BackLeftFoot", 3.44)):
        x = F_FET[0] + .02 if "Front" in part else 1.06
        c.mesh(part, "hoof", turned(K.hoof(.98, 1.24, .72), at(x, y, 0)), 34, .045)
        heel = y + (.54 if "Front" in part else .55)
        for dx in (-.17, .18):
            c.mesh(part, "hoof", K.claw((x + dx, heel - .2, 1.0), .36, .15, (dx * .4, .75, -.65), (0, 0, -1), .3), 40)

    c.soft("Tail", "coat", tail_field(), 280, .05)
    mane(c)
    crown(c)
    splinters(c)

    c.joint("Root", "HumanoidRootPart", "Body", ROOT_AT)
    c.joint("Spine", "Body", "Chest", SPINE)
    c.joint("Neck", "Chest", "Neck", NECK)
    c.joint("Head", "Neck", "Head", HEAD_AT)
    c.joint("Jaw", "Head", "Jaw", JAW_AT)
    c.joint("AntlerLeft", "Head", "AntlerLeft", BURR_AT[1])
    c.joint("AntlerRight", "Head", "AntlerRight", BURR_AT[-1])
    for sx, side in ((1, "Left"), (-1, "Right")):
        m = lambda p: (p[0] * sx, p[1], p[2])
        for end, under, pts in (("Front", "Chest", (SHOULDER, CARPUS, F_FET)), ("Back", "Body", (HIP, HOCK, B_FET))):
            n = end + side
            c.joint(n + "Upper", under, n + "Upper", m(pts[0]))
            c.joint(n + "Lower", n + "Upper", n + "Lower", m(pts[1]))
            c.joint(n + "Foot", n + "Lower", n + "Foot", m(pts[2]))
    c.joint("Tail", "Body", "Tail", TAIL)
    for end in ("Front", "Back"):
        for seg in ("Upper", "Lower", "Foot"):
            c.mirrors[f"{end}Right{seg}"] = f"{end}Left{seg}"

    c.blend = [("Body", "Chest", .55), ("Chest", "Neck", 1.1), ("Neck", "Head", .25), ("Chest", "FrontLeftUpper", .75),
               ("Body", "BackLeftUpper", .7), ("Body", "Tail", .2), ("FrontLeftUpper", "FrontLeftLower", .1),
               ("BackLeftUpper", "BackLeftLower", .1), ("FrontLeftLower", "FrontLeftFoot", .1), ("BackLeftLower", "BackLeftFoot", .1)]
    c.flow = flow
    c.paint = paint
    return c


def flow(P, part, mat):
    n = len(P)
    if part.endswith("Upper"):
        # the hair at the top of a leg lies as the body's does, or the join shows as a change of grain
        top = np.clip((P[:, 2] - 4.4) / 1.6, 0, 1)[:, None]
        return np.array((0, .12, -1.0)) * (1 - top) + np.array((0, .7, -.8)) * top
    if part.endswith(("Upper", "Lower", "Foot")):
        d = (0, .12, -1.0)
    elif part == "Neck":
        d = (0, .30, -1.0)
    elif part in ("Head", "Jaw"):
        d = (0, 1.0, -.15)
    elif part == "Tail":
        d = (0, .5, -1.0)
    elif mat == "moss":
        d = (0, -.1, -1.0)
    else:
        d = (0, 1.0, -.55)
    out = np.tile(np.array(d, float), (n, 1))
    if part in ("Body", "Chest"):
        # hair turns down over the sides and the chest
        side = np.clip((np.abs(P[:, 0]) - .5) / .9, 0, 1)
        out[:, 2] -= side * .5
        front = np.clip((-2.6 - P[:, 1]) / .9, 0, 1)[:, None]
        out = out * (1 - front) + np.array((0, .15, -1.0)) * front
    return out


def paint(c):
    # the head was drawn at size 1 and grown: paint it where it was drawn
    Q = c.P.copy()
    for names, M in ((("Head", "Jaw"), HEAD_M), (("AntlerLeft",), ANTLER_M[1]), (("AntlerRight",), ANTLER_M[-1])):
        on_ = c.on(*names)
        Q[on_] = back(M, Q[on_])
    x, y, z, N = np.abs(Q[:, 0]), Q[:, 1], Q[:, 2], c.N
    n1 = c.noise(c.P, 1.3, 31, 3)
    n2 = c.noise(c.P, 3.6, 5, 2)
    j = (n1 - .5) * .9
    ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 1.0

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(colour) * a

    coat = c.mat("coat")
    torso = c.on("Body", "Chest") & coat
    up = N[:, 2]
    lay(TIMBER, ramp(z + j, 6.2, 8.2) * .5, torso)
    lay(TIMBER_DARK, ramp(-(z + j), -6.1, -5.0) * .85, torso)                              # belly and breast are darker
    lay(TIMBER_DARK, ramp(up, .55, .95) * ramp(-x - j * .3, -.55, -.15) * .9, torso)       # line along the back
    lay(TIMBER_DARK, ramp(-(y + j), 2.2, 3.4) * .7, torso)                                 # the mane runs into the chest
    lay(TIMBER_DARK, ramp(y + j, .6, 3.2) * .85, torso | c.on("Tail"))                    # the hind quarters fall into shadow
    lay(TIMBER_DARK, .8, c.on("Tail"))
    mane = c.mat("mane")
    lay(TIMBER, ramp(z + x * .6 + y * .9 + j * 2, 6.0, 7.6) * .55, mane)                   # lighter up on the crest
    lay(rgb(46, 32, 25), ramp(-(z + j), -8.6, -6.4) * .6, mane)

    upper = c.on(*(f"{e}LeftUpper" for e in ("Front", "Back")))
    leg = c.mat("leg") | (upper & coat)
    lay(TIMBER, ramp(z + j, 6.2, 8.2) * .5, leg & upper)
    lay(LEG_DARK, ramp(-(z + j * .6), -4.4, -2.7), leg)
    lay(TIMBER_DARK, ramp(y + j, .6, 3.2) * .8, leg & upper)

    face = c.mat("face")
    head = c.on("Head", "Jaw") & face
    X = Q_x(c)
    lay(TIMBER_DARK, .55 + (n2 - .5) * .5, head)                                          # tight dark hide
    c.colour[head] *= (.62 + .76 * c.noise(c.P * np.array((3.0, 1.0, 3.0)), 2.6, 45, 3))[head, None]   # creased like old leather
    eye_d = np.sqrt((x - EYE_AT[0]) ** 2 * .35 + (y - EYE_AT[1]) ** 2 + (z - EYE_AT[2]) ** 2)
    ragged = (c.noise(c.P, 2.6, 33, 3) - .5) * .9
    # bone: the whole muzzle, the front of the jaw, and a torn patch round the left eye
    muzzle = -(y + 7.02) - (10.9 - z) * .12 + ragged * .8
    patch = (.58 - np.sqrt((y - EYE_AT[1] - .05) ** 2 + (z - EYE_AT[2] - .12) ** 2 + (X - .5) ** 2 * .5)) + ragged * .5
    jawbone = -(y + 7.75) + ragged * .6
    bare = np.where(c.on("Jaw"), jawbone, np.maximum(muzzle, patch))
    is_bare = ramp(bare, -.02, .03) * head
    weather = c.noise(c.P * np.array((2.2, 1.0, 2.2)), 2.4, 35, 4)
    old = rgb(116, 100, 76) + (np.asarray(rgb(188, 178, 154)) - rgb(116, 100, 76)) * ramp(weather, .30, .68)[:, None]
    a = is_bare[:, None]
    c.colour[:] = c.colour * (1 - a) + old * a
    crack = ramp(-np.abs(c.noise(c.P, 2.1, 37, 3) - .5), -.016, -.004) * is_bare
    lay(rgb(62, 48, 36), crack * .85)
    lay(rgb(30, 22, 20), ramp(bare, -.16, -.04) * (1 - is_bare) * head * .9)                 # the dry curled edge of the hide
    lay(rgb(74, 58, 42), ramp(bare, .16, .02) * is_bare * .6)
    c.rough[head] = .86
    c.rough[is_bare > .5] = .62
    # sockets, nostrils and the mouth are holes
    lay(rgb(12, 9, 8), ramp(-eye_d, -.38, -.26), head)
    nose = np.stack([x, y, z], -1)
    na, nb = np.array((.12, -8.74, 10.00)), np.array((.28, -8.22, 10.26))
    h = np.clip((nose - na) @ (nb - na) / ((nb - na) @ (nb - na)), 0, 1)
    slit = np.linalg.norm(nose - na - h[:, None] * (nb - na), axis=-1)
    lay(rgb(10, 8, 7), ramp(-slit, -.15, -.085), head)
    mouth = ramp(-np.abs(z - (10.0 + (y + 7.0) * .30)), -.13, -.05) * (y < -6.9)
    lay(rgb(22, 15, 13), mouth * .8, head)
    tooth = c.mat("teeth")
    lay(rgb(104, 84, 58), ramp(c.noise(c.P, 5.0, 39, 2), .45, .7), tooth)
    # the eye: black, with one faint pale point far down in it
    eye = c.mat("eye")
    side = np.sign(c.x)
    look = np.stack([side * .62, np.full_like(side, -.77), np.full_like(side, .14)], -1)
    glint = ramp((c.N * look).sum(-1), .80, .92) * eye
    lay(rgb(188, 204, 214), glint)
    c.rough[eye] = .5

    ant = c.mat("antler")
    far = np.sqrt((x - BURR[0]) ** 2 + (y - BURR[1]) ** 2 + (z - BURR[2]) ** 2)
    tipness = ramp(far + j, 1.0, 6.0)
    col = ANTLER_BASE + (np.asarray(ANTLER_MID) - ANTLER_BASE) * tipness[:, None]
    c.colour[ant] = col[ant]
    # tips are rubbed pale and smooth
    tips = [(x_ * 1.08, y_, z_) for x_, y_, z_ in ((7.05, -3.60, 16.85), (6.15, -4.70, 16.70), (5.05, -2.80, 16.85), (3.85, -5.25, 16.65),
            (2.45, -6.55, 15.45), (1.12, -8.15, 13.80), (3.55, -3.05, 15.90), (7.10, -5.35, 16.55))]
    near = np.min([np.sqrt((x - a) ** 2 + (y - b) ** 2 + (z - d) ** 2) for a, b, d in tips], axis=0)
    lay(BONE, ramp(-(near + j * .5), -1.35, -.35), ant)
    c.rough[ant] -= .12 * ramp(-near, -1.0, -.3)[ant]
    lay(rgb(70, 50, 34), ramp(-c.height, -.012, 0) * .25 * (1 - ramp(-near, -1.6, -.6)), ant)      # grooves stay dark

    hoof = c.mat("hoof")
    lay(rgb(96, 82, 66), ramp(n2, .55, .8) * .4, hoof)
    c.wet[hoof & (z < .22)] = .5

    # moss has taken the withers, the back and the antler roots
    patch = ramp(c.noise(c.P, 1.05, 11, 4) + ramp(up, .2, .9) * .22 - .22, .50, .60)
    where = ramp(z, 8.0, 8.8) * (c.on("Chest", "Body", "Neck"))
    mossy = patch * where * .85 + ramp(-far, -1.3, -.7) * ramp(n2, .52, .66) * ant * .7
    colour = MOSS * (.65 + .7 * c.noise(c.P, 7.0, 3, 2))[:, None]
    a = np.clip(mossy * .92, 0, 1)[:, None]
    c.colour[:] = c.colour * (1 - a) + colour * a
    c.rough[mossy > .4] = .93
    threads = c.mat("moss")
    c.colour[threads] = (MOSS + (np.asarray(LICHEN) - MOSS) * ramp(c.noise(c.P, 2.2, 43, 2), .35, .7)[:, None])[threads]
    # bark has crept up the old beam
    beam = np.array([tuple(q) for q in antler_field(1).path])
    near_beam = np.full(len(c.P), 99.0)
    on_big = c.on("AntlerLeft") & ant
    pts = Q[on_big]
    best = np.full(len(pts), 99.0)
    for i in range(13):
        a_, b_ = beam[i], beam[i + 1]
        h = np.clip((pts - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1)
        best = np.minimum(best, np.linalg.norm(pts - a_ - h[:, None] * (b_ - a_), axis=-1) + i * .012)
    near_beam[on_big] = best
    bark = ramp(-(near_beam + (n1 - .5) * .5), -.98, -.62)
    grain = c.noise(c.P * np.array((3.0, 3.0, 3.0)), 1.6, 61, 3)
    lay(BARK, bark * .95)
    c.colour[:] *= np.where(bark > .4, .55 + .9 * grain, 1.0)[:, None]
    lay(MOSS, ramp(n2, .55, .72) * .55 * (bark > .4))
    c.rough[bark > .4] = .9
    cloth = c.mat("banner")
    fade = c.noise(c.P, 1.8, 71, 3)
    lay(rgb(72, 60, 54), ramp(fade, .50, .70) * .55, cloth)                                 # sun and weather
    band = ramp(-np.abs(np.mod(c.z * .55, 1.0) - .5), -.14, -.10)
    lay(rgb(132, 116, 88), band * .65, cloth)                                              # what is left of a device
    c.rough[cloth] = .95
    steel = c.mat("steel")
    rust = ramp(c.noise(c.P, 3.2, 81, 4), .50, .66)
    lay(rgb(92, 52, 32), rust, steel)
    c.metal[steel] = 1 - .8 * rust[steel]
    c.rough[steel] = .42 + .4 * rust[steel]

    locks_ = c.mat("mane") & c.on("Neck", "Chest")
    lay(rgb(128, 116, 102), ramp(-(c.z + j), -5.8, -3.0) * .75, locks_)
    c.rough[locks_] = .96
    c.rough[c.mat("coat", "leg")] = .94
    scars(c, x, y, z, lay, ramp)
    # split horn: two cracks up the front of every hoof, a pale lip beside the dark
    wob = (c.noise(c.P, 6.0, 91, 3) - .5) * .16
    for cx, cy, offs in ((F_FET[0] + .02, -3.44, (-.22, .17)), (1.06, 3.44, (-.14, .24))):
        for k, off in enumerate(offs):
            line = cx + off + (c.z - .3) * (.16 if k else -.12) + wob
            d = np.abs(c.x - line)
            here = hoof & (np.abs(c.P[:, 1] - cy) < .8) & (c.N[:, 1] < -.1) & (c.z < (.72 if k == 0 else .48))
            lay(rgb(146, 130, 108), np.clip((.15 - d) / .04, 0, 1) * .85, here)
            lay(rgb(8, 6, 5), np.clip((.085 - d) / .02, 0, 1), here)
            c.rough[here & (d < .15)] = .85
        # and one down the outer wall of the outer claw, seen from the side
        d = np.abs(c.P[:, 1] - (cy - .10) - (c.z - .3) * .5 - wob)
        here = hoof & (np.abs(c.x - cx - .4) < .25) & (c.N[:, 0] > .35) & (c.z < .7)
        lay(rgb(146, 130, 108), np.clip((.14 - d) / .04, 0, 1) * .85, here)
        lay(rgb(8, 6, 5), np.clip((.08 - d) / .02, 0, 1), here)


def scars(c, x, y, z, lay, ramp):
    """Old wounds healed pale and hairless. Long thin lines: claw, blade and a spear that glanced."""
    wobble = (c.noise(c.P, 1.8, 95, 2) - .5) * .05

    def line(a, b, width, u, v, where):
        a, b = np.array(a), np.array(b)
        p = np.stack([u, v], -1)
        h = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        d = np.linalg.norm(p - a - h[:, None] * (b - a), axis=-1) + wobble
        wide = width * np.sin(np.pi * np.clip(h * .9 + .05, 0, 1))
        cut = np.clip((wide * .7 - d) / .03, 0, 1) * where
        lay(SCAR, cut * .9)
        lay(rgb(34, 24, 22), np.clip((wide * .7 + .05 - d) / .03, 0, 1) * (1 - cut) * where * .6)
        c.rough[cut > .5] = .55
    X, Y, Z = c.x, c.y, c.z
    torso, side = c.on("Body", "Chest") & (np.abs(c.N[:, 0]) > .35), lambda s: X * s > .5
    for i in range(3):                                                    # claws, left flank
        line((-.6 + i * .42, 8.45), (.55 + i * .42, 6.55), .085, Y, Z, torso & side(1))
    line((-3.6, 7.9), (-1.7, 6.7), .11, Y, Z, torso & side(1))            # a blade across the near shoulder
    for i in range(2):                                                    # and the other side
        line((1.5 + i * .5, 7.9), (3.3 + i * .3, 7.2), .09, Y, Z, torso & side(-1))
    line((-2.9, 6.0), (-2.2, 8.4), .09, Y, Z, torso & side(-1))
    face = c.on("Head") & c.mat("face")
    line((-6.9, 11.55), (-6.2, 10.55), .055, y, z, face & (Q_x(c) < -.3))          # through the right eye's brow


def Q_x(c):
    """Signed x where the head was drawn: it is only moved and grown along x."""
    return c.x / HEAD_SIZE


# what the stage shows to prove that no joint opens: channels as in art/mobs/fourleg.py
POSES = {
    "standing": {},
    "walking": dict(at=(0, -.12, 0), Neck=(-4, 0, 0), Head=(3, 0, 0), Spine=(0, -3, 0), Tail=(8, 0, 0),
                    FL=(0, -1.15, 0, 0), BL=(0, 1.15, 0, 22), FR=(0, .35, 1.35, 48), BR=(0, -.85, .9, 26)),
    "rearing": dict(at=(0, -.15, .1), Root=(40, 0, 0), Spine=(6, 0, 0), Neck=(-8, 0, 0), Head=(-24, 0, 0), Jaw=(-18, 0, 0), Tail=(20, 0, 0),
                    FL=(-.1, .9, 5.6, 85), FR=(.1, .1, 6.8, 70), BL=(-.2, -.5, 0, 0), BR=(.2, .2, 0, 0)),
    "antler sweep": dict(at=(0, -1.0, 0), Root=(-3, 8, 0), Spine=(-4, 12, 0), Neck=(-24, 28, -10), Head=(6, 22, 22), Jaw=(-8, 0, 0), Tail=(-10, 0, 0),
                         FL=(-.9, -1.2, 0, 0), FR=(.8, -.2, 0, 0), BL=(-.6, .6, 0, 0), BR=(.6, .9, 0, 0)),
    "stamp": dict(at=(0, -.55, -.45), Root=(5, 0, -4), Spine=(2, 0, 0), Neck=(4, -8, 0), Head=(-10, -8, 0), Jaw=(-12, 0, 0),
                  FL=(0, -1.1, 3.4, 65), FR=(.1, -.2, 0, 0), BL=(-.1, .3, 0, 0), BR=(.1, -.4, 0, 0)),
    "fallen": dict(at=(.5, -5.3, 0), Root=(0, 0, -92), Spine=(-4, 0, -6), Neck=(-8, 0, -10), Head=(8, 0, -16), Jaw=(-16, 0, 0), Tail=(14, 0, 0),
                   ride=(1, 0, 0), spin=(1, 0, 0), FL=(-.2, -1.0, .5, 30), FR=(.6, .3, 2.0, 60), BL=(-.2, .5, .5, 20), BR=(.5, -.7, 1.8, 40)),
}

# (title, look at, turn, down, how much fits)
CLOSE = (("head and neck", (0, -6.3, 8.9), 48, 4, 8.6), ("face", (0, -7.4, 8.7), 18, 2, 4.8), ("crown, banners and sword", (2.6, -5.6, 13.0), 16, 0, 10.5),
         ("mane and shoulder", (.8, -3.6, 6.0), 62, 6, 8.6), ("feet", (.6, -.2, 1.5), 68, 10, 9.4), ("old scars", (.8, 0, 6.8), 96, 6, 10.5))
