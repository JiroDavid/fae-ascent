"""Zephyrin, rapier: she weighs nothing until the point is in, then all of her hangs on it. Enemies, beats and travel:
../../finishers/zephyrin.py. The body is placed by stuck6."""
from math import sqrt

import pair6
import rigmath as R
from zephyrin_home import HOME
from stuck6 import draw, home_row

# legs in the air, as if the body stood: together and pointed, drawn up, one knee bent, split
LINE = dict(right_foot=(0.45, 0.12, 0, -6, 60), left_foot=(-0.45, -0.10, 0, 6, 60))
TUCK = dict(right_foot=(0.55, -0.6, 1.3, 0, 20), left_foot=(-0.55, -0.7, 1.2, 0, 20))
BENT = dict(right_foot=(0.5, 0.1, 0, -6, 60), left_foot=(-0.45, 0.6, 0.9, 10, 50))
SPLIT = dict(right_foot=(0.55, -1.1, 0.35, -6, 50), left_foot=(-0.55, 1.2, 0.45, 6, 50))


def ground(d, first, last, right, left, at=0):
    """Both feet stand: (x, z, turn) from where the root is at frame at."""
    p = d.root(at).p
    for side, spot in (("right", right), ("left", left)):
        d.foot(side, first, last, spot[0] + p[0], spot[1] + p[2], spot[2] if len(spot) > 2 else 0)


def stance(d, first, last, at=0):
    r, l = HOME["right_foot"], HOME["left_foot"]
    ground(d, first, last, (r[0], r[1], r[3]), (l[0], l[1], l[3]), at)


def air(d, keys):
    """(frame, legs, ease)"""
    for f, legs, *ease in keys:
        d.key(f, ease[0] if ease else "inout", ride=1, **legs)


def head(d, *keys):
    for f, p, gaze in keys:
        d.key(f, "inout", head=(p, 0, 0), gaze=gaze)


def small(d):
    """springs, turns over and lands on the hilt with her whole body in one line above it, then is thrown off by the spring of it"""
    b = d.pair.beats
    c, h, k, n = b["contact"], b["hold"], b["cut"], b["length"]
    home = home_row(d)
    # a plant and a boar show another side of the chest
    lean = {"boar": -74, "spitter": -80}.get(d.kind, -84)
    stuck = dict(on=1, depth=3.0, by=0, bt=lean, ay=60, al=-82, s=0.65)
    draw(d, {
        0: home,
        4: dict(x=0, y=-0.65, z=0.45, p=4, w=38, r=0, ay=-28, al=-28, s=-0.1, by=-6, bt=30, fy=150, fl=-5, fs=0.2),
        7: dict(y=-0.65, z=0.5, p=6, ay=-32, al=-36, by=-8, bt=22, fy=155, fl=-18),
        9: dict(y=0.1, z=-0.2, p=-18, w=20, ay=10, al=55, s=0.4, by=0, bt=70, fy=110, fl=-30),
        11: dict(x=-0.3, y=0.9, z=-0.3, p=-70, w=10, ay=10, al=80, s=0.5, by=0, bt=96, on=0),
        14: dict(x=-0.9, y=0.7, z=0.2, p=-140, w=10, ay=40, al=-30, s=-0.3, by=0, bt=-60, fy=100, fl=20, on=0),
        c - 3: dict(x=-1.0, y=1.7, z=0.1, p=-164, al=-50, bt=-76, s=-0.35, on=0, depth=3.0),
        c: {**stuck, "p": -182, "w": 14, "r": 0, "fy": 95, "fl": 22, "fs": 0.5},
        c + 3: {**stuck, "p": -188, "depth": 2.55, "s": 0.2, "fl": 8, "r": -5},
        c + 10: {**stuck, "p": -172, "w": 2, "s": 0.5, "depth": 2.8, "ay": 75, "al": -76, "r": 6, "fl": 30, "fy": 80},
        c + 17: {**stuck, "p": -190, "w": 24, "s": 0.45, "depth": 2.6, "ay": 45, "al": -74, "r": -7, "fl": 2, "fy": 105},
        h - 5: {**stuck, "p": -176, "w": 12, "s": 0.6, "depth": 2.75, "r": 3, "fl": 24, "fy": 92},
        h: {**stuck, "p": -184, "s": 0.15, "depth": 2.45, "r": -2, "fl": -6},
        k: dict(on=0, x=-0.9, y=2.0, z=0.6, p=-214, w=10, r=0, ay=30, al=-55, s=0.6, by=0, bt=-48, fy=110, fl=40),
        k + 8: dict(x=-0.2, y=1.3, z=0.2, p=-290, w=10, ay=-40, al=20, s=0.3, by=-50, bt=50, fy=100, fl=20),
        k + 16: dict(x=0, y=0.2, z=0.1, p=-348, w=30, ay=-70, al=-5, s=0.3, by=-70, bt=10, fy=110, fl=-5),
        72: dict(y=-0.55, z=0.1, p=-372, w=44, ay=-85, al=-32, s=0.55, by=-100, bt=-12, fy=120, fl=0),
        76: dict(y=-0.7, p=-374, al=-36, bt=-16),
        83: dict(y=-0.45, z=0.1, p=-356, w=48, r=-2, ay=-15, al=-5, s=-0.1, by=0, bt=86, fy=160, fl=25),
        n - 4: dict(y=-0.5, z=0.14, p=-358, w=50, ay=-10, al=-18, s=-0.2, by=0, bt=55),
        n: home_row(d, flip=-360)})
    stance(d, 0, 7)
    d.key(0, ride=0).key(7, ride=0)
    air(d, [(8, BENT, "linear"), (11, TUCK), (15, SPLIT), (c, LINE, "in"), (c + 3, BENT), (c + 10, SPLIT), (c + 17, LINE),
            (h - 5, BENT), (h, TUCK), (k, LINE, "out"), (k + 8, TUCK), (k + 16, SPLIT)])
    d.key(68, "linear", ride=1, right_foot=(0.5, -0.8, 0.3, -4, 0), left_foot=(-0.5, 0.9, 0.3, 40, 0))
    ground(d, 72, n - 9, (0.55, -1.15, -4), (-0.6, 1.3, 60), n)
    d.key(n - 4, "inout", right_foot=(HOME["right_foot"][0], HOME["right_foot"][1], 0.3, -2, 0))
    stance(d, n, n, n)
    d.key(72, ride=0)
    head(d, (0, 0, 1), (7, 10, 1), (11, 0, 0), (c, 24, 0), (c + 17, 10, 0), (h, 26, 0), (k + 8, 0, 0), (72, -4, 0), (76, 10, 1), (n, 0, 1))


def person(v, b):
    """Somebody on one knee: the point comes down through him from above and holds him there until it lets go."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))
    v.guard(0)
    v.key(c - 7, "inout", hips=(0.05, -1.3, 0.1, -14, -12, 4), head=(34, 0, 4))
    v.key(c - 1, "linear", hips=(0.05, -1.3, 0.12, -10, -12, 4), head=(40, 0, 0), right=KNEE["right"], left=KNEE["left"],
          right_foot=KNEE["right_foot"], left_foot=KNEE["left_foot"])
    v.key(c + 2, "out", hips=(0, -1.85, 0.2, -44, -4, 0), head=(-24, 0, 6), left=l((-0.95, -0.2, -0.2), 0.2),
          right=r((0.95, -0.3, -0.2), (0.8, -0.3, -0.5)))
    for f, y, roll in ((c + 10, -1.7, 7), (c + 17, -1.86, -7), (h - 5, -1.75, 3), (h, -1.92, 0)):
        v.key(f, "inout", hips=(0, y, 0.2, -40 + roll, -4, roll), head=(-16 + roll, roll, 6))
    v.key(h, "inout", left=l((-0.7, -0.7, -0.3), 0.1), right=r((0.75, -0.65, -0.2), (0.5, -0.6, -0.6)),
          right_foot=KNEE["right_foot"], left_foot=KNEE["left_foot"])
    v.key(k, "in", hips=(0, -0.9, 0.3, -4, -4, 0), head=(-30, 0, 0))
    v.key(k + 6, "out", ride=0.5, hips=(-0.1, -0.2, 1.3, 40, 0, 6), head=(10, 0, 0), left=l((-0.85, 0.4, -0.4), 0.2),
          right=r((0.9, 0.4, -0.4), (0.7, 0.6, -0.2)), right_foot=(0.6, -0.4, 0.6, 0), left_foot=(-0.6, -0.8, 0.4, 0))
    down = k + 16
    v.key(down, "in", **{**FLAT, "hips": (-0.3, -1.44, 2.6, 92, 8, 0), "ride": 1})
    v.key(down + 4, "out", hips=(-0.3, -1.15, 2.95, 84, 10, 3), head=(20, 14, 0))
    v.key(down + 9, "in", **{**FLAT, "hips": (-0.3, -1.44, 3.1, 88, 10, 0), "ride": 1})
    v.key(n, "inout", **{**FLAT, "hips": (-0.3, -1.44, 3.1, 86, 10, 0), "ride": 1})


def big(d):
    """dives on it, runs the blade in to the hilt and stands on its chest, leaning out on the rapier; kicks off backwards"""
    b = d.pair.beats
    c, h, k, n = b["contact"], b["hold"], b["cut"], b["length"]
    home = home_row(d)
    stuck = dict(on=1, depth=2.2, by=0, bt=-24, ay=6, al=-55, s=0.65)
    draw(d, {
        0: home,
        5: dict(x=0, y=-0.65, z=0.45, p=6, w=36, r=0, ay=-40, al=-30, s=-0.1, by=-10, bt=20, fy=150, fl=-5, fs=0.2),
        8: dict(y=-0.65, z=0.5, ay=-60, al=-40, by=-24, bt=12),
        11: dict(x=-0.4, y=1.0, z=0, p=-20, w=10, ay=-20, al=60, s=0.5, by=0, bt=80, fy=110, fl=-20),
        14: dict(y=0.9, p=-40, w=-20, ay=-70, al=55, s=0.6, by=-150, bt=45, fy=60, fl=10, on=0),
        c - 3: dict(x=-0.6, y=0.6, p=-34, w=-26, ay=-55, al=25, s=-0.35, by=-6, bt=-12, fy=40, fl=30, on=0),
        c - 1: dict(p=-6, w=0, ay=0, al=-10, s=0.2, by=0, bt=-28, on=0.55, depth=2.6),
        c: {**stuck, "p": 14, "w": 22, "r": 0, "depth": 2.5, "fy": 140, "fl": 30, "fs": 0.6, "al": -40},
        c + 3: {**stuck, "p": 2, "w": 16, "depth": 1.9, "s": 0.1, "bt": -20, "fl": 0},
        c + 10: {**stuck, "p": 44, "w": 34, "fy": 165, "fl": 48, "al": -48},
        c + 18: {**stuck, "p": 52, "w": 40, "r": 5, "depth": 2.35, "ay": 16, "al": -44, "fy": 150, "fl": 60},
        h - 8: {**stuck, "p": 30, "w": 22, "r": -4, "depth": 2.0, "s": 0.35, "fl": 20},
        h: {**stuck, "p": 16, "w": 12, "r": 0, "depth": 1.9, "s": 0.1, "bt": -22, "al": -60, "fl": -5},
        k: dict(on=0, x=-0.4, y=0.9, z=1.3, p=60, w=10, ay=4, al=-16, s=0.6, by=0, bt=-20, fy=110, fl=50),
        k + 8: dict(x=0, y=1.0, z=0.4, p=185, w=0, r=0, ay=-50, al=30, s=0.4, by=-60, bt=40, fy=100, fl=20),
        k + 16: dict(y=0.3, z=0.1, p=312, w=26, ay=-70, al=0, s=0.3, by=-70, bt=10, fy=110, fl=-5),
        79: dict(y=-0.85, z=0.3, p=348, w=44, ay=-80, al=-30, s=0.5, by=-95, bt=-12, fy=120, fl=5),
        83: dict(y=-0.85, p=346, al=-34, bt=-15),
        93: dict(y=-0.45, z=0.1, p=364, w=48, r=-2, ay=-15, al=-5, s=-0.1, by=0, bt=86, fy=160, fl=25),
        n - 4: dict(y=-0.5, z=0.14, p=362, w=50, ay=-10, al=-18, s=-0.2, by=0, bt=55),
        n: home_row(d, flip=360)})
    stance(d, 0, 8)
    d.key(0, ride=0).key(8, ride=0)
    air(d, [(9, BENT, "linear"), (13, TUCK), (c - 3, TUCK), (k + 8, LINE), (k + 16, TUCK)])
    d.key(c - 1, "linear", ride=0.6)
    # her soles stand on the front of its chest, straight ahead of the hips
    front = next(dims[2] / 2 for name, _, dims, _ in pair6.boxes(d.pair, c) if name == "UpperTorso")
    for f in range(c, h + 2):
        torso = R.motion(d.sample(f, resolved=False)["hips"])
        for side, x, lower in (("right", 0.5, 0), ("left", -0.5, 0.35)):
            hip = torso.point((x, -1, 0))
            z = d.chest(f)[2] + front
            down = sqrt(max(0.3, 4 - (hip[2] - z) ** 2)) - (0.35 - lower)
            d.key(f, "linear", ride=0, **{side + "_foot": (hip[0], z, hip[1] - down + 3, -8 if x > 0 else 8, 0)})
    d.key(k + 3, "out", ride=1, **LINE)
    d.key(k + 19, "linear", ride=1, right_foot=(0.5, -0.8, 0.4, -4, 0), left_foot=(-0.5, 0.9, 0.3, 40, 0))
    ground(d, 79, n - 9, (0.55, -1.15, -4), (-0.6, 1.3, 60), n)
    d.key(n - 4, "inout", right_foot=(HOME["right_foot"][0], HOME["right_foot"][1], 0.3, -2, 0))
    stance(d, n, n, n)
    d.key(79, ride=0)
    head(d, (0, 0, 1), (8, 10, 1), (13, -10, 0), (c, 0, 1), (h, 8, 1), (k + 8, 0, 0), (79, -4, 0), (83, 10, 1), (n, 0, 1))


def boss(d):
    """one lunge, then she kicks off and stands on one hand on the hilt; both feet into its face and away with the blade"""
    b = d.pair.beats
    c, h, k, n = b["contact"], b["hold"], b["cut"], b["length"]
    home = home_row(d)
    stuck = dict(on=1, depth=2.9, by=0, bt=6)
    draw(d, {
        0: home,
        8: dict(x=0, y=-0.6, z=0.65, p=8, w=62, r=-3, ay=-48, al=8, s=-0.3, by=0, bt=4, fy=170, fl=15, fs=0.3),
        12: dict(y=-0.8, z=0.95, p=12, w=72, ay=-78, al=10, s=-0.45, by=0, bt=2, fy=30, fl=5, on=0),
        # held, and still where it was in the world while the root has already set off
        c - 3: dict(y=-0.9, z=2.0 - (d.root(c - 3).p[2] - d.root(12).p[2]), p=16, w=78, ay=-82, al=12, s=-0.5, by=0, bt=1, on=0),
        c: {**stuck, "p": -28, "w": 40, "ay": 4, "al": 4, "s": 0.7, "fy": 176, "fl": 14, "fs": 0.6},
        c + 4: {**stuck, "p": -36, "w": 30, "depth": 2.5, "s": 0.55, "al": -6, "r": 0},
        31: {**stuck, "p": -88, "w": 8, "depth": 2.7, "ay": 20, "al": -40, "s": 0.55, "fy": 110, "fl": 0, "r": 0},
        38: {**stuck, "p": -178, "w": 8, "bt": -4, "ay": 55, "al": -80, "s": 0.65, "fy": 92, "fl": 20, "r": 4},
        48: {**stuck, "p": -192, "w": -8, "bt": -8, "ay": 75, "al": -74, "s": 0.45, "depth": 2.6, "r": -8, "fl": -8},
        53: {**stuck, "p": -172, "w": 22, "bt": -2, "ay": 40, "al": -78, "s": 0.65, "r": 7, "fl": 34},
        h: {**stuck, "p": -186, "w": 10, "bt": -10, "ay": 55, "al": -72, "s": 0.0, "depth": 2.35, "r": 0},
        k: dict(on=0, x=-0.8, y=1.0, z=1.4, p=-236, w=6, r=0, ay=20, al=-40, s=0.6, by=0, bt=-24, fy=110, fl=45),
        71: dict(x=-0.1, y=1.0, z=0.2, p=-305, w=6, ay=-45, al=25, s=0.4, by=-55, bt=40, fy=100, fl=20),
        80: dict(x=0, y=0.2, z=0.1, p=-350, w=30, ay=-70, al=0, s=0.3, by=-75, bt=10, fy=110, fl=-5),
        87: dict(y=-0.5, z=0.4, p=-372, w=44, ay=-85, al=-32, s=0.55, by=-100, bt=-12, fy=120, fl=0),
        92: dict(y=-0.65, p=-374, al=-36, bt=-16),
        103: dict(y=-0.45, z=0.1, p=-356, w=48, r=-2, ay=-15, al=-5, s=-0.1, by=0, bt=86, fy=160, fl=25),
        n - 6: dict(y=-0.5, z=0.14, p=-358, w=50, ay=-10, al=-18, s=-0.2, by=0, bt=55),
        n: home_row(d, flip=-360)})
    # back foot planted through the coil, the front one stamps where the lunge ends
    stance(d, 0, 10)
    # the feet under the wound hips, a stride apart
    torso, root = R.motion(d.sample(c - 3, resolved=False)["hips"]), d.root(c - 3).p
    for side, x, ahead, turn in (("right", 0.5, 0.95, -4), ("left", -0.5, -0.95, 72)):
        q = torso.point((x, -1, 0))
        d.foot(side, 12, c - 4, root[0] + q[0], root[2] + q[2] - ahead, turn)
    d.key(0, ride=0).key(c, ride=0)
    torso = R.motion(d.sample(c, resolved=False)["hips"])
    front, back, r = torso.point((0.5, -1, 0)), torso.point((-0.5, -1, 0)), d.root(c).p
    d.key(c - 1, "linear", ride=0, right_foot=(0.3, -1.6, 0.9, 0, 0))
    d.foot("right", c, c + 4, r[0] + front[0] + 0.1, r[2] + front[2] - 1.2, 0)
    d.foot("left", 18, c, r[0] + back[0] - 0.2, r[2] + back[2] + 1.2, 72)
    d.key(c + 6, "linear", ride=0.3)
    air(d, [(31, TUCK, "out"), (38, LINE), (48, SPLIT), (53, BENT), (h, TUCK), (k, LINE, "out"), (71, TUCK), (80, SPLIT)])
    d.key(83, "linear", ride=1, right_foot=(0.5, -0.8, 0.3, -4, 0), left_foot=(-0.5, 0.9, 0.3, 40, 0))
    ground(d, 87, n - 12, (0.55, -1.15, -4), (-0.6, 1.3, 60), n)
    d.key(n - 6, "inout", right_foot=(HOME["right_foot"][0], HOME["right_foot"][1], 0.3, -2, 0))
    stance(d, n, n, n)
    d.key(87, ride=0)
    head(d, (0, 0, 1), (18, 6, 1), (31, 0, 0), (38, 24, 0), (h, 28, 0), (71, 0, 0), (87, -4, 0), (92, 10, 1), (n, 0, 1))


def giant(d):
    """one leap as straight as an arrow into the open gate; its breath blows her out like a flag on her own blade, then off it"""
    b = d.pair.beats
    c, h, k, n = b["contact"], b["hold"], b["cut"], b["length"]
    home = home_row(d)
    stuck = dict(on=1, depth=2.9, by=0, bt=5, ay=10)
    rows = {
        0: home,
        8: dict(x=0, y=-1.0, z=0.6, p=6, w=60, r=-3, ay=-45, al=5, s=-0.3, by=0, bt=8, fy=170, fl=10, fs=0.3),
        14: dict(y=-0.65, z=0.9, p=-6, w=68, ay=-70, al=0, s=-0.35, by=0, bt=16, fy=60, fl=0),
        16: dict(y=-1.0, z=0.9, p=-10, w=68),
        20: dict(y=0.2, z=0.3, p=-52, w=50, ay=-40, al=10, s=-0.35, by=0, bt=8, fy=150, fl=-10),
        c - 4: dict(x=-0.5, y=0.6, z=0, p=-72, w=34, ay=-20, al=4, s=-0.2, bt=6, on=0),
        c - 1: dict(p=-76, w=30, ay=0, al=0, s=0.4, on=0.6, depth=2.9, by=0, bt=5),
        c: {**stuck, "p": -80, "w": 26, "al": -2, "s": 0.7, "fy": 172, "fl": -4, "fs": 0.6, "r": 0},
        c + 3: {**stuck, "p": -70, "w": 20, "al": -12, "depth": 2.4, "s": 0.2, "fl": 12},
    }
    for f, p, roll, al, by, fl in ((35, -94, 0, 6, -3, 30), (40, -86, 12, -8, 4, -5), (46, -97, 14, 10, -4, 36),
                                   (51, -88, -2, -4, 2, 6), (56, -98, -14, 12, 4, 32), (h, -90, 0, 0, 0, 10)):
        rows[f] = {**stuck, "p": p, "r": roll, "w": 16 + roll * 0.6, "al": al, "ay": 10 - by * 4, "s": 0.65, "by": by,
                   "fy": 168, "fl": fl, "x": 0}
    rows.update({
        k: dict(on=0, x=-0.6, y=0.8, z=1.4, p=-42, w=6, r=0, ay=-10, al=14, s=0.6, by=0, bt=10, fy=110, fl=45),
        78: dict(x=0, y=0.5, z=0.3, p=34, w=0, ay=-75, al=30, s=0.5, by=-80, bt=45, fy=80, fl=30),
        88: dict(y=0.2, z=0.1, p=10, w=20, ay=-70, al=10, s=0.3, by=-80, bt=20, fy=100, fl=20),
        98: dict(y=-0.45, z=0.2, p=-14, w=44, ay=-85, al=-30, s=0.55, by=-100, bt=-12, fy=120, fl=0),
        104: dict(y=-0.6, p=-16, al=-34, bt=-15),
        116: dict(y=-0.45, z=0.1, p=4, w=48, r=-2, ay=-15, al=-5, s=-0.1, by=0, bt=86, fy=160, fl=25),
        n - 6: dict(y=-0.5, z=0.14, p=2, w=50, ay=-10, al=-18, s=-0.2, by=0, bt=55),
        n: home})
    draw(d, rows)
    stance(d, 0, 9)
    ground(d, 10, 16, (0.35, -0.9, -4), (-0.45, 1.3, 72))
    d.key(0, ride=0).key(16, ride=0)
    air(d, [(19, dict(right_foot=(0.3, 0.3, 0.3, 0, 60), left_foot=(-0.35, 0.5, 0.5, 0, 60)), "linear"), (c, LINE), (c + 3, SPLIT)])
    # the legs stream and beat in the wind
    for f, s in ((35, 1), (40, -1), (46, 1), (51, -1), (56, 1), (h, 0)):
        d.key(f, "inout", ride=1, right_foot=(0.45, 0.1 + 0.9 * s, 0.15 + 0.3 * abs(s), 0, 62),
              left_foot=(-0.45, 0.1 - 0.9 * s, 0.15 + 0.3 * abs(s), 0, 62))
    air(d, [(k, LINE, "out"), (78, SPLIT), (88, BENT)])
    d.key(95, "linear", ride=1, right_foot=(0.5, -0.8, 0.3, -4, 0), left_foot=(-0.5, 0.9, 0.3, 40, 0))
    ground(d, 98, n - 12, (0.55, -1.15, -4), (-0.6, 1.3, 60), n)
    d.key(n - 6, "inout", right_foot=(HOME["right_foot"][0], HOME["right_foot"][1], 0.3, -2, 0))
    stance(d, n, n, n)
    d.key(98, ride=0)
    head(d, (0, 0, 1), (16, 8, 1), (20, 0, 0), (c, 40, 0), (h, 40, 0), (k + 11, 0, 0), (98, -4, 0), (104, 10, 1), (n, 0, 1))
