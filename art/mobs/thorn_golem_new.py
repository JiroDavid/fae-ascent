"""The Thorn Golem, built again: a gate guardian of Aster laid from hewn blocks of the city's own wall, split and held
together by old briar. His right arm is still sound masonry with the hinge and ring of the gate, his left has swollen into
briar trunks and hooked thorns. A slit for eyes, a cleft in the chest with the heart behind it. In phase 2 the slab in
front of the heart breaks off (part Slab).

    python3 art/mobs/pbr.py thorn_golem_new [--fast]

Blender space: x the creature's left, -y its front, z up, floor 0, studs."""
import math
import random

import numpy as np
from mathutils import Matrix, Vector

import parts_kit as K
from assayer_lib import arrises, block, chain, patchy, ramp, segments, surfaces, torus, weather
from pbr import Creature, rgb
from shapes import at, curve, join, lathe, rot, turned

TAU = math.tau

STONE, STONE_IN, IRON = rgb(192, 180, 152), rgb(66, 60, 52), rgb(58, 52, 48)
BRIAR, THORN, HIP_RED, TEAL = rgb(84, 62, 48), rgb(168, 138, 100), rgb(128, 30, 34), rgb(44, 118, 108)

ROOT = (0, 0, 4.9)
WAIST, NECK = (0, .1, 6.1), (.3, -1.5, 11.0)
SHOULDER_R, ELBOW_R, WRIST_R = (-4.3, .1, 11.2), (-5.9, -.1, 8.1), (-6.7, -.5, 4.2)
SHOULDER_L, ELBOW_L, WRIST_L = (3.9, .1, 10.6), (5.1, .0, 7.9), (5.7, -.5, 4.7)
HIP, KNEE, ANKLE = (1.75, 0, 4.7), (2.05, -.15, 2.9), (2.2, 0, 1.25)
SLIT = (.35, -3.02, 11.55)
HEART = (0, -1.45, 9.35)
RING_AT = (-6.75, -2.35, 5.3)
TILT = .085                   # the upper body hangs higher on the side of the sound arm


def lean(shape):
    return [(x, y, z - TILT * x) for x, y, z in shape[0]], shape[1]


def stone(centre, half, seed, turn=None, chamfer=.2, jitter=.05):
    """A hewn block. turn: degrees about x, y, z around its own middle."""
    b = block((0, 0, 0), half, seed, chamfer, jitter)
    return turned(b, at(*centre, rot(*turn) if turn else None))


def prism(points, y0, y1, chamfer=.14):
    """A stone cut to an outline seen from the front, points (x, z) going round, from y0 (front) to y1."""
    mx = sum(p[0] for p in points) / len(points)
    mz = sum(p[1] for p in points) / len(points)
    near = []
    for x, z in points:
        d = math.hypot(x - mx, z - mz)
        k = max(0.0, 1 - chamfer / max(d, 1e-6))
        near.append((mx + (x - mx) * k, mz + (z - mz) * k))
    n = len(points)
    verts = [(x, y0, z) for x, z in near] + [(x, y0 + chamfer, z) for x, z in points] + [(x, y1, z) for x, z in points]
    faces = [tuple(range(n)), tuple(reversed(range(2 * n, 3 * n)))]
    for r in (0, 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((r * n + j, r * n + i, (r + 1) * n + i, (r + 1) * n + j))
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    if area < 0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def briar(c, part, points, base, tip, seed, strands=3, turns=1.3, steps=16, sides=6):
    c.mesh(part, "briar", K.twisted_root(points, base, tip, strands, turns, seed, steps, sides), 50)


def thorn(c, part, root, way, length, width, down=(0, 0, -1), hook=.65):
    c.mesh(part, "thorn", K.claw(root, length, width, way, down, hook), 40)


def thorns_on(c, part, points, spec, outward):
    """spec: (where along the line 0..1, length, width). outward: the way they point at each place."""
    path = [Vector(p) for p in curve(points, 24)]
    for k, (u, long, wide) in enumerate(spec):
        p = path[int(u * 23)]
        way = Vector(outward(u, k)).normalized()
        thorn(c, part, tuple(p + way * .15), tuple(way), long, wide, (0, 0, -1) if abs(way.z) < .9 else (0, -1, 0))


def hips_of(c, part, p, seed, n=4, r=.2):
    rnd = random.Random(seed)
    for _ in range(n):
        q = (p[0] + rnd.uniform(-.34, .34), p[1] + rnd.uniform(-.22, .22), p[2] + rnd.uniform(-.34, .34))
        s = r * rnd.uniform(.8, 1.2)
        prof = [(s * math.sin(math.pi * i / 6), -s * 1.2 * math.cos(math.pi * i / 6)) for i in range(7)]
        prof[0], prof[-1] = (0, -s * 1.2), (0, s * 1.2)
        c.mesh(part, "hip", turned(lathe(prof, 8), at(*q, rot(rnd.uniform(-30, 30), rnd.uniform(-30, 30), 0))), 60)


def ball(c, part, mat, p, r):
    prof = [(r * math.sin(math.pi * i / 6), -r * math.cos(math.pi * i / 6)) for i in range(7)]
    prof[0], prof[-1] = (0, -r), (0, r)
    c.mesh(part, mat, turned(lathe(prof, 8), at(*p)), 60)


# ---------------------------------------------------------------- the body

def hips(c):
    part = "LowerTorso"
    c.mesh(part, "stone", stone((0, .05, 4.95), (2.55, 1.55, .62), 1, (0, 0, 2)))
    c.mesh(part, "stone", stone((-.1, .05, 5.95), (1.95, 1.3, .52), 2, (0, -2, -3)))
    # the carved string course of the wall it came from
    c.mesh(part, "stone", stone((0, -1.45, 5.35), (2.65, .24, .2), 3, None, .08, .015))
    c.mesh(part, "stone", prism([(-.75, 5.15), (.75, 5.15), (.42, 3.7), (-.42, 3.7)], -1.75, -1.15, .12))
    briar(c, part, [(-2.3, -1.0, 6.3), (-.6, -1.75, 5.6), (1.2, -1.7, 5.0), (2.4, -.9, 4.5), (2.3, .8, 4.9), (.8, 1.6, 5.7), (-1.6, 1.5, 6.3)], .42, .26, 3, 2, 1.6, 26)


def chest(c):
    part = "UpperTorso"
    # the courses, round a hollow in the front where the heart sits
    rows = (
        # centre, half, turn
        ((-.15, .15, 6.95), (2.2, 1.45, .58), (0, 1, -4)),
        ((-1.75, .0, 8.05), (1.25, 1.75, .56), (0, 0, 3)),
        ((1.55, .1, 8.10), (1.30, 1.70, .60), (0, 2, -2)),
        ((.05, .9, 8.55), (1.20, .95, 1.10), None),
        ((-2.60, .05, 9.55), (1.35, 1.95, .90), (0, -2, -3)),
        ((2.40, .15, 9.45), (1.20, 1.85, .86), (0, 3, 4)),
        ((0, 1.25, 9.9), (1.25, .95, 1.0), None),
        ((-1.85, .15, 11.25), (1.95, 2.10, .78), (0, 0, 2)),
        ((1.95, .35, 11.10), (1.65, 1.95, .76), (0, -3, -3)),
        ((-1.1, 1.3, 12.35), (1.9, 1.35, .62), (8, 3, 5)),
        ((1.5, 1.45, 12.15), (1.35, 1.15, .58), (10, -5, -7)),
    )
    for k, (p, h, turn) in enumerate(rows):
        c.mesh(part, "stone", lean(stone(p, h, 10 + k, turn, .24, .07)))
    # the lintel over the heart and the hollow behind it
    c.mesh(part, "stone", lean(prism([(-1.7, 11.15), (1.6, 11.15), (1.3, 10.55), (-1.4, 10.55)], -1.55, -.4, .16)))
    c.mesh(part, "hollow", lean(stone((0, -.15, 9.3), (1.45, .25, 1.55), 30, None, .05, .01)))
    # briar through the joints of the courses: over the shoulder of the wall, round the side, across the back
    briar(c, part, [(2.6, -1.9, 7.0), (1.7, -2.05, 7.9), (.3, -2.0, 7.75), (-1.4, -1.95, 7.3), (-2.6, -1.3, 6.4)], .50, .28, 11, 3, 1.4)
    briar(c, part, [(1.3, -1.6, 7.6), (1.9, -2.15, 9.3), (1.55, -2.05, 10.8), (2.2, -1.2, 12.0), (2.9, .4, 12.3)], .46, .24, 12, 3, 1.5)
    briar(c, part, [(-1.9, -1.55, 7.8), (-1.7, -1.95, 9.2), (-1.9, -1.8, 10.5), (-3.0, -.9, 10.6), (-3.8, .7, 10.3)], .40, .2, 13, 2, 1.3)
    briar(c, part, [(-2.4, 1.6, 7.6), (-.6, 2.1, 9.2), (1.3, 2.3, 10.6), (2.6, 1.6, 12.2), (3.3, .4, 13.0)], .62, .3, 14, 3, 1.6)
    briar(c, part, [(2.2, 1.6, 8.0), (.6, 2.25, 10.4), (-1.2, 2.5, 12.0), (-2.6, 1.8, 13.0)], .5, .1, 15, 2, 1.2)
    thorns_on(c, part, [(-2.4, 1.6, 7.6), (-.6, 2.1, 9.2), (1.3, 2.3, 10.6), (2.6, 1.6, 12.2), (3.3, .4, 13.0)],
              ((.35, 1.4, .42), (.6, 1.8, .5), (.8, 1.3, .4)), lambda u, k: (.3 * (k - 1), 1.0, .7))
    hips_of(c, part, (1.95, -2.45, 10.5), 21, 5)
    hips_of(c, part, (-2.35, -1.75, 7.0), 22, 3)


def slab(c):
    """The face stone of the gate over the heart, cracked down the middle: the light shows through the cleft."""
    part = "Slab"
    # both halves share the jagged line, one pushed off to each side
    line = [(.10, 10.45), (-.22, 9.95), (.20, 9.45), (-.16, 8.9), (.24, 8.35), (-.05, 7.8)]
    wide = (.05, .24, .34, .30, .20, .05)
    right = [(-1.68, 10.35)] + [(x - w, z) for (x, z), w in zip(line, wide)] + [(-1.25, 7.8), (-1.78, 9.1)]
    left = [(1.6, 10.35), (1.74, 9.0), (1.2, 7.8)] + [(x + w, z) for (x, z), w in zip(line, wide)][::-1]
    c.mesh(part, "stone", lean(prism(right, -2.55, -1.95, .13)))
    c.mesh(part, "stone", lean(prism(left, -2.55, -1.95, .13)))
    # what is left of the arms of the city, cut in relief: a ring quartered by the crack
    for side in (-1, 1):
        pts = [(side * (.62 + .42 * math.sin(a)), -2.62, 9.15 + .9 * math.cos(a)) for a in [math.pi * i / 7 for i in range(8)]]
        c.mesh(part, "stone", lean(K.loft(pts, [K.rect(.2, .2, .05)] * 8, up=(0, 1, 0))), 40)


def heart(c):
    part = "Heart"
    r = .82
    prof = [(0, -r * 1.35), (r * .62, -r * .8), (r, 0), (r * .66, r * .78), (0, r * 1.3)]
    c.mesh(part, "heart", lean(turned(lathe(prof, 7), at(*HEART, rot(8, 12, 0)))), 20)
    for k, pts in enumerate((
            [(-1.3, -.6, 10.4), (-.65, -1.95, 9.9), (.2, -2.2, 9.1), (.9, -1.7, 8.3), (1.3, -.6, 8.0)],
            [(1.3, -.6, 10.3), (.75, -1.9, 9.5), (.1, -1.9, 8.55), (-1.0, -1.3, 8.2)])):
        c.mesh(part, "briar", lean(K.twisted_root(pts, .2, .1, 2, 1.0, 40 + k, 12, 5)), 50)


def head(c):
    """A capstone sunk between the shoulders, one narrow slit deep under a heavy brow."""
    part = "Head"
    x, y, z = SLIT
    c.mesh(part, "stone", stone((x, -1.85, 11.4), (1.05, .9, .98), 50, (0, 4, 3), .34, .05))
    # the brow comes down in two stones that meet lower than they end: it frowns
    for side in (-1, 1):
        c.mesh(part, "stone", stone((x + side * .62, -2.55, 12.08 - side * .05), (.72, .72, .3), 51 + side, (10, side * -13 + 4, 3), .14, .04))
    c.mesh(part, "stone", stone((x, -2.4, 10.95), (.82, .64, .3), 52, (-8, 4, 3), .2, .04))
    c.mesh(part, "hollow", stone((x, -2.72, 11.52), (.9, .14, .36), 53, (0, 4, 3), .03, .005))
    for side in (-1, 1):
        c.mesh(part, "slit", stone((x + side * .3, -2.87, 11.52 + side * .02), (.34, .06, .065), 54, (0, side * -7 + 4, 3), .02, .0))


def legs(c):
    for side, sx in (("Right", -1), ("Left", 1)):
        hip, knee, ankle = Vector((sx * HIP[0], HIP[1], HIP[2])), Vector((sx * KNEE[0], KNEE[1], KNEE[2])), Vector((sx * ANKLE[0], ANKLE[1], ANKLE[2]))
        seed = 60 + (sx > 0) * 7
        part = side + "UpperLeg"
        mid = (hip + knee) / 2
        c.mesh(part, "stone", stone(tuple(mid + Vector((sx * .05, 0, -.02))), (1.14, 1.2, 1.0), seed, (0, -sx * 7, 0)))
        ball(c, part, "briar", tuple(hip), .72)
        ball(c, "LowerTorso", "briar", tuple(hip), .72)
        ball(c, part, "briar", tuple(knee), .7)
        part = side + "LowerLeg"
        ball(c, part, "briar", tuple(knee), .7)
        c.mesh(part, "stone", stone((knee.x, knee.y - .7, knee.z - .1), (.95, .55, .62), seed + 1, (10, 0, sx * 4)))
        c.mesh(part, "stone", stone((sx * 2.18, .08, 1.95), (1.05, 1.12, .95), seed + 2, (0, -sx * 4, sx * 3)))
        ball(c, part, "briar", tuple(ankle), .6)
        part = side + "Foot"
        ball(c, part, "briar", tuple(ankle), .6)
        c.mesh(part, "stone", stone((sx * 2.3, -.25, .68), (1.42, 1.65, .66), seed + 3, (0, 0, sx * 7), .26, .06))
        for i in (-1, 1):
            c.mesh(part, "stone", stone((sx * 2.3 + i * .66 + sx * .2, -2.0, .4), (.58, .5, .4), seed + 4 + i, (0, 0, sx * 7 + i * 4), .18, .05))
        briar(c, side + "LowerLeg", [(sx * 3.2, .6, 1.2), (sx * 3.4, -.7, 1.9), (sx * 2.6, -1.25, 2.6), (sx * 1.3, -.9, 3.0)], .26, .13, seed + 9, 2, 1.0, 12, 5)


def masonry_arm(c):
    """The sound arm: two drums of a gate pier, then the pier itself, shod with the hinge straps of the gate."""
    sh, el, wr = Vector(SHOULDER_R), Vector(ELBOW_R), Vector(WRIST_R)
    part = "RightUpperArm"
    ball(c, part, "iron", tuple(sh), .9)
    ball(c, "UpperTorso", "iron", tuple(lean(([tuple(sh)], []))[0][0]), .9)
    # the capital of the pier rides on the shoulder
    c.mesh(part, "stone", stone((-4.85, .1, 11.65), (1.55, 1.85, 1.15), 70, (0, 10, 3), .26, .06))
    c.mesh(part, "stone", stone((-5.1, .1, 13.0), (1.85, 2.15, .28), 71, (0, 12, 3), .12, .025))
    c.mesh(part, "stone", stone((-5.2, .1, 13.55), (1.6, 1.9, .3), 72, (0, 12, 3), .28, .03))
    tilt = math.degrees(math.atan2(sh.x - el.x, sh.z - el.z))
    c.mesh(part, "stone", stone(tuple(sh.lerp(el, .66)), (1.05, 1.15, 1.15), 73, (0, tilt, 0), .34, .05))
    ball(c, part, "iron", tuple(el), .82)
    part = "RightLowerArm"
    ball(c, part, "iron", tuple(el), .82)
    way = (wr - el).normalized()
    tilt = math.degrees(math.atan2(el.x - wr.x, el.z - wr.z))
    mid = el.lerp(wr, .56)
    c.mesh(part, "stone", stone(tuple(mid), (1.5, 1.6, 1.95), 80, (0, tilt, 0), .3, .06))
    for k, u in enumerate((.17, .96)):
        c.mesh(part, "stone", stone(tuple(el.lerp(wr, u)), (1.76, 1.86, .3), 81 + k, (0, tilt, 0), .12, .025))
    for u in (.42, .72):
        p = el.lerp(wr, u)
        c.mesh(part, "iron", stone(tuple(p), (1.6, 1.71, .17), 83, (0, tilt, 0), .05, .008))
        for x, y in ((-1.66, -1.1), (-1.66, .1), (-1.66, 1.2), (-.7, -1.78), (.4, -1.78), (1.1, -1.78)):
            q = p + Matrix.Rotation(math.radians(tilt), 3, "Y") @ Vector((x, y, 0))
            ball(c, part, "iron", tuple(q), .13)
    ball(c, part, "iron", tuple(wr), .7)
    # the hinge of the gate at the elbow and the staple the ring hangs from
    c.mesh(part, "iron", turned(lathe([(0, -1.0), (.42, -1.0), (.42, -.4), (.34, -.36), (.34, .36), (.42, .4), (.42, 1.0), (0, 1.0)], 9), at(el.x - 1.15, el.y - .2, el.z - .1, rot(90))), 40)
    c.mesh(part, "iron", torus((RING_AT[0], RING_AT[1] + .14, RING_AT[2]), .42, .18, rot(0, 90, 0), 9, 4), 45)
    c.mesh(part, "iron", stone((RING_AT[0], RING_AT[1] + .45, RING_AT[2] + .15), (.62, .24, .62), 85, (0, tilt, 0), .12, .01))
    c.mesh("Ring", "iron", torus((RING_AT[0], RING_AT[1] - .14, RING_AT[2] - 1.22), 1.08, .22, rot(90, 0, 0), 18, 6), 45)
    part = "RightHand"
    ball(c, part, "iron", tuple(wr), .7)
    c.mesh(part, "stone", stone((-6.9, -.45, 3.1), (1.35, 1.2, .95), 90, (0, 6, 0), .28, .05))
    for i in range(3):
        x = -7.75 + i * .88
        c.mesh(part, "stone", stone((x, -1.35, 2.35), (.38, .55, .72), 91 + i, (-14, 6, 0), .15, .03))
        c.mesh(part, "stone", stone((x + .03, -.62, 1.8), (.36, .62, .36), 94 + i, (10, 6, 0), .13, .03))
    c.mesh(part, "stone", stone((-5.55, -.95, 2.55), (.4, .5, .85), 97, (-8, -24, 0), .16, .03))


def briar_arm(c):
    """The swollen arm: trunks of briar as thick as a man, the stones of the arm that was caught up in them."""
    sh, el, wr = Vector(SHOULDER_L), Vector(ELBOW_L), Vector(WRIST_L)
    part = "LeftUpperArm"
    ball(c, part, "briar", tuple(sh), .95)
    ball(c, "UpperTorso", "briar", tuple(lean(([tuple(sh)], []))[0][0]), .95)
    briar(c, part, [(3.5, .2, 11.0), (4.6, .4, 10.4), (5.1, .0, 9.1), tuple(el + Vector((0, 0, -.2)))], .95, .72, 101, 3, 1.4)
    c.mesh(part, "stone", stone((4.3, .15, 11.35), (1.1, 1.45, .72), 102, (0, -20, -8), .24, .08))
    ball(c, part, "briar", tuple(el), .85)
    # thorns stand up off the shoulder, the biggest things on this side
    for k, (root, way, long, wide) in enumerate((((4.2, .5, 11.8), (.25, .1, 1), 2.7, .8), ((5.0, .2, 11.0), (.95, .1, .7), 2.2, .68), ((3.3, 1.0, 11.9), (-.1, .45, 1), 1.8, .55))):
        thorn(c, part, root, way, long, wide, (1, 0, 0), .5)
    hips_of(c, part, (5.0, -1.05, 10.2), 103, 5, .23)
    part = "LeftLowerArm"
    ball(c, part, "briar", tuple(el), .85)
    trunk = [tuple(el + Vector((-.1, 0, .3))), (5.9, -.3, 6.9), (6.25, -.6, 5.7), tuple(wr + Vector((0, 0, -.4)))]
    path = [Vector(q) for q in curve(trunk, 14)]
    for k, (thick, far, turns, phase) in enumerate(((.78, .62, .75, 0.0), (.66, .7, .75, 2.2), (.52, .76, .8, 4.3))):
        pts, wide = [], []
        for i, q in enumerate(path):
            u = i / 13
            ang = phase + turns * TAU * u
            out = far * (.45 + .75 * math.sin(math.pi * min(1.0, u * .85 + .08)))
            pts.append(q + Vector((math.cos(ang) * out, math.sin(ang) * out, 0)))
            wide.append(thick * (.8 + .35 * math.sin(math.pi * u)) * (1 + .07 * math.sin(u * 17 + k)))
        c.mesh(part, "briar", K.taper(pts, wide, K.circle(7, .9), tip=False), 40)
    briar(c, part, [(4.6, .9, 8.0), (6.9, .7, 6.8), (6.8, -1.2, 5.9), (5.2, -1.5, 5.0)], .3, .16, 111, 1, .5, 10, 5)
    c.mesh(part, "stone", stone((5.0, -.75, 6.9), (.62, .8, .85), 112, (8, -26, 12), .2, .07))
    thorns_on(c, part, trunk, ((.12, 1.7, .55), (.36, 2.3, .7), (.62, 1.5, .5), (.84, 1.9, .6)),
              lambda u, k: (1.0, (-.25, .2, -.5, .35)[k], (.55, .3, .4, .05)[k]))
    ball(c, part, "briar", tuple(wr), .75)
    part = "LeftHand"
    ball(c, part, "briar", tuple(wr), .75)
    c.mesh(part, "stone", stone((5.95, -.6, 3.65), (.95, .95, .8), 120, (6, -12, 8), .24, .08))
    for k, pts in enumerate((
            [(5.6, -.2, 4.6), (5.1, -1.3, 3.8), (5.05, -1.75, 2.7), (5.35, -1.55, 1.95)],
            [(6.0, -.3, 4.6), (6.4, -1.5, 3.7), (6.5, -1.95, 2.6), (6.35, -1.8, 1.75)],
            [(6.3, -.1, 4.5), (7.3, -.8, 3.6), (7.6, -1.1, 2.6), (7.35, -.9, 1.8)],
            [(5.5, .3, 4.3), (4.8, .2, 3.3), (4.85, -.5, 2.45)])):
        briar(c, part, pts, .46, .26, 121 + k, 2, .8, 10, 6)
        tip, prev = Vector(pts[-1]), Vector(pts[-2])
        thorn(c, part, tuple(tip), tuple((tip - prev).normalized() + Vector((0, -.35, -.2))), 1.15, .34, (0, 1, -.3), .7)


def creature():
    surfaces()
    c = Creature("ThornGolemNew", "thorn_golem_new", ROOT, (SLIT[0], SLIT[1], SLIT[2]))
    c.dense = {"Head": 1.5, "Slab": 1.25, "Heart": 1.2, "LowerTorso": .85}
    c.flinch = ["Neck", "Waist"]
    c.flow = patchy
    for name, surface, colour in (("stone", "chisel", STONE), ("hollow", "chisel", STONE_IN), ("briar", "wood", BRIAR), ("thorn", "horn", THORN),
                                  ("iron", "iron", IRON), ("hip", "leather", HIP_RED), ("heart", "polish", TEAL), ("slit", "polish", TEAL)):
        c.material(name, surface, colour)
    hips(c)
    chest(c)
    slab(c)
    heart(c)
    head(c)
    legs(c)
    masonry_arm(c)
    briar_arm(c)

    up = lambda p: (p[0], p[1], p[2] - TILT * p[0])
    c.joint("Root", "HumanoidRootPart", "LowerTorso", ROOT)
    c.joint("Waist", "LowerTorso", "UpperTorso", WAIST)
    c.joint("Neck", "UpperTorso", "Head", NECK)
    for side, sx, sh, el, wr in (("Right", -1, SHOULDER_R, ELBOW_R, WRIST_R), ("Left", 1, SHOULDER_L, ELBOW_L, WRIST_L)):
        c.joint(side + "Shoulder", "UpperTorso", side + "UpperArm", up(sh))
        c.joint(side + "Elbow", side + "UpperArm", side + "LowerArm", el)
        c.joint(side + "Wrist", side + "LowerArm", side + "Hand", wr)
        c.joint(side + "Hip", "LowerTorso", side + "UpperLeg", (sx * HIP[0], HIP[1], HIP[2]))
        c.joint(side + "Knee", side + "UpperLeg", side + "LowerLeg", (sx * KNEE[0], KNEE[1], KNEE[2]))
        c.joint(side + "Ankle", side + "LowerLeg", side + "Foot", (sx * ANKLE[0], ANKLE[1], ANKLE[2]))
    c.joint("Slab", "UpperTorso", "Slab", up((0, -2.0, 8.0)))
    c.joint("Heart", "UpperTorso", "Heart", up(HEART))
    c.joint("Ring", "RightLowerArm", "Ring", RING_AT)

    edges = arrises(c, ("stone",))
    c.paint = lambda ctx: paint(ctx, edges)
    return c


# ---------------------------------------------------------------- paint

def paint(c, edges):
    P, N = c.P, c.N
    x, y, z = c.x, c.y, c.z

    def lay(colour, amount, only=True):
        a = (np.clip(amount, 0, 1) * only)[:, None]
        c.colour[:] = c.colour * (1 - a) + np.asarray(rgb(*colour)) * a

    n1 = c.noise(P, .8, 31, 3)
    n2 = c.noise(P, 3.2, 5, 3)
    stone_ = c.mat("stone")
    soft = c.ao, c.tight
    c.ao, c.tight = 1 - (1 - c.ao) * .6, 1 - (1 - c.tight) * .6
    weather(c, lay, stone_, edges, 4, 55, 1.2, 6.0)
    c.ao, c.tight = soft
    c.colour[stone_] *= np.array((.99, .985, .955))
    c.colour[c.mat("hollow")] *= .55

    bark = c.mat("briar")
    ridges = c.noise(P * np.array((3.0, 3.0, .45)), 1.5, 41, 2)
    c.colour[bark] *= .96
    lay((44, 30, 24), ramp(-ridges, -.47, -.36) * .9, bark)
    lay((134, 108, 82), ramp(ridges, .56, .70) * .6, bark)
    lay((104, 54, 40), ramp(n1, .60, .80) * .25, bark)
    lay((92, 98, 60), ramp(N[:, 2], .55, .9) * ramp(c.noise(P, 1.8, 43, 3), .50, .62) * .7, bark)
    lay((26, 20, 18), ramp(.9 - c.ao, 0, .35) * .7, bark)

    spine = c.mat("thorn")
    lay((74, 44, 32), ramp(.92 - c.tight, 0, .3) * .8 + ramp(-n2, -.45, -.3) * .3, spine)
    lay((208, 186, 146), ramp(c.tight, .9, 1.0) * ramp(n2, .45, .6) * .6, spine)

    iron = c.mat("iron")
    rust = ramp(n1 + (n2 - .5) * .9, .50, .70)
    lay((106, 62, 34), rust * .75, iron)
    lay((146, 136, 122), ramp(c.tight, .86, 1.0) * ramp(n2, .45, .65) * .4, iron)
    c.metal[iron] = (.9 - .75 * rust)[iron]
    c.rough[iron] = (.42 + .38 * rust + (n2 - .5) * .2)[iron]

    hip = c.mat("hip")
    lay((66, 12, 20), ramp(n2, .48, .66), hip)
    c.rough[hip] = .42

    # the heart: a dim teal, brightest in its veins
    core = c.mat("heart")
    if core.any():
        vein = np.abs(c.noise(P, 2.4, 61, 3) - .5)
        hot = ramp(-vein, -.09, -.01)
        lay((20, 52, 52), 1 - hot, core)
        lay((150, 236, 214), hot, core)
        c.glow[core] = (np.array(rgb(60, 172, 156)) * (.22 + .60 * hot)[:, None])[core]
    eye = c.mat("slit")
    lay((170, 244, 224), np.ones(len(P)), eye)
    c.glow[eye] = np.array(rgb(110, 226, 204))
    # its light lies on the stones round the cleft and the eye
    near = np.exp(-((np.hypot(x, z - (9.35 - TILT * x)) / 1.5) ** 2) - ((y + 1.5) / .9) ** 2)
    lay((70, 150, 136), near * .5, c.mat("hollow", "briar") & (y < -.4))
    halo = np.exp(-((z - SLIT[2]) / .2) ** 2 - ((x - SLIT[0]) / .7) ** 4) * (y < -2.6)
    c.glow[c.mat("hollow")] = (np.array(rgb(30, 90, 80)) * halo[:, None])[c.mat("hollow")]
    # the foot of the wall: dark with splash and old earth
    lay((58, 48, 36), ramp(-z, -1.6, -.2) * (.35 + .4 * n2), stone_)
