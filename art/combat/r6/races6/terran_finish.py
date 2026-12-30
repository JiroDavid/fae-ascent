"""Terran, sword and shield, a mason at work: he shovels it up, ploughs with it, sets a chisel into it and drives the
chisel home, and at last puts his shield in the gate. The enemies and the beats: ../finishers/terran.py. Written with the
helpers of pair6.py.

Everything heavy goes through the shield, so the hips drop under every load and the feet are wide before anything lands."""
from both_fists import thin
from terran_home import EDGE, HOME, REST, shield

RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]
GUARD = HOME["left"]


def start(d):
    d.guard(0)
    return d.pair.beats


def held(arm, face, up=(0, 1, 0), slide=0.0):
    return shield(arm, face, up, slide)


def planter(d):
    """A foot on a spot of the ground told from the root in one frame, and never further out than the leg of the body there."""
    def plant(side, first, last, x, z, turn, mid=None):
        d.baked = None
        m = first if mid is None else mid
        root = d.root(m)
        hips = root.point(d.sample(m, resolved=False)["hips"][:3])
        dx, dz = root.p[0] + x - hips[0], root.p[2] + z - hips[2]
        near = min(1.0, 1.35 / max(0.01, (dx * dx + dz * dz) ** 0.5))
        d.foot(side, first, last, hips[0] + dx * near, hips[2] + dz * near, turn)
    return plant


def small(d):
    """drops under it and shovels it up on the shield with the sword through, staggers under the weight, slams it down"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    plant = planter(d)
    # a beast lies further out along the blade than the slime does
    near = 0 if d.kind in ("slime", "bandit") else 3.3
    out = {"boar": -0.6, "spitter": -1.3}.get(d.kind, 0)
    d.sweep({
        0: {**REST, "on": 0, "depth": near},
        7: dict(yaw=-42, lean=20, side=-6, x=0.15, y=-0.95, z=0.25, arm=34, lift=-44, blade=-62, tilt=6, slide=0.2),
        c - 4: dict(yaw=-38, lean=22, y=-1.0, z=0.15, arm=28, lift=-40, blade=-40, tilt=14, on=0),
        c - 2: dict(yaw=-16, lean=6, side=0, x=0, y=-0.7, z=-0.1, arm=10, lift=10, blade=-10, tilt=50, slide=0.45, on=0.4),
        c: dict(yaw=8, lean=-12, y=0.05, z=-0.15, arm=0, lift=66, blade=0, tilt=70, slide=0.7, inn=14, on=1, depth=near),
        c + 5: dict(yaw=4, lean=-4, y=-0.75, lift=60, slide=0.5),
        c + 10: dict(yaw=-6, lean=-16, side=6, x=0.2, y=-0.15, z=0.15, lift=70, slide=0.65),
        c + 17: dict(yaw=10, lean=-2, side=-7, x=-0.25, y=-0.85, z=0.0, lift=58, slide=0.45),
        c + 21: dict(yaw=-4, lean=-14, side=5, x=0.2, y=-0.25, z=0.1, lift=70, slide=0.65),
        h - 6: dict(yaw=2, lean=-6, side=-2, x=0, y=-0.9, z=0.0, lift=62, slide=0.45),
        h: dict(yaw=0, lean=-18, side=0, y=-0.7, z=0.35, arm=0, lift=76, blade=0, tilt=80, slide=0.6, inn=14, on=1, depth=near),
        k: dict(yaw=-24, lean=6, y=-0.45, z=-0.1, arm=30, lift=26, blade=-50, tilt=70, slide=0.55, inn=0, on=0),
        k + 3: dict(yaw=-48, lean=22, y=-1.0, z=-0.6, arm=50, lift=-14, blade=-100, tilt=30, slide=0.6),
        k + 12: dict(yaw=-50, lean=22, y=-1.0, z=-0.65, arm=52, lift=-22, blade=-110, tilt=12),
        free + 6: dict(yaw=-20, lean=18, y=-1.0, z=-0.4, arm=30, lift=-20, blade=-60, tilt=38, slide=0.3),
        n: {**REST}}, {0: EDGE})
    d.key(0, left=GUARD, head=(0, 0, 0))
    # the shield goes under it like a spade, over his head, and the whole of him comes down behind it
    d.key(7, "inout", left=held((-0.2, -0.85, -0.45), (0, 0.55, -0.85), (0, 0.85, 0.55), 0.2))
    d.key(c - 4, left=held((-0.1, -0.9, -0.4), (0, 0.7, -0.7), (0, 0.7, 0.7), 0.35))
    d.key(c, "linear", left=held((0.05, 0.75, -0.65), (0, 1, 0), (0, 0, -1), 0.7), head=(20, 0, 0))
    for f, tip in ((c + 5, 0.55), (c + 10, 0.8), (c + 17, 0.5), (c + 21, 0.8), (h - 6, 0.55)):
        d.key(f, "inout", left=held((0.0, tip, -0.55), (0.0, 1, (0.65 - tip) * 0.3), (0, 0, -1), 0.6), head=(16, 0, 0))
    d.key(h, "inout", left=held((0.05, 0.9, -0.35), (0, 1, 0.25), (0, 0.25, -1), 0.7), head=(22, 0, 0))
    d.key(k, "in", left=held((0.0, 0.2, -1), (0, 0.45, -0.9), (0, 0.9, 0.45), 0.7), head=(6, 0, 0))
    d.key(k + 3, "linear", left=held((0.05, -0.85, -0.55), (0, -1, -0.1), (0, -0.1, -1), 0.7), head=(16, 0, 0))
    d.key(k + 12, left=held((0.05, -0.88, -0.5), (0, -1, -0.05), (0, -0.05, -1), 0.7), head=(20, 0, 0))
    d.key(free + 6, "inout", left=held((-0.2, -0.6, -0.8), (-0.1, -0.5, -1), (0, 1, 0), 0.3), head=(8, 0, 0))
    plant("right", 0, 4, RIGHT[0], RIGHT[1], RIGHT[3])
    plant("left", 0, 6, LEFT[0], LEFT[1], LEFT[3])
    plant("right", 10, c + 8, 1.1, 0.75 + out, -44)
    plant("left", 12, c + 8, -0.95, -0.95 + out, 10)
    plant("left", c + 13, c + 26, -1.15, -0.55 + out, 18)
    plant("right", c + 20, h - 2, 1.2, 0.95 + out, -44)
    plant("left", k + 3, free + 8, -0.9, -0.85 + out * 0.5, 6)
    plant("right", h + 3, free + 8, 1.15, 0.8 + out, -46)
    plant("left", n - 8, n, LEFT[0], LEFT[1], LEFT[3])
    plant("right", n - 6, n, RIGHT[0], RIGHT[1], RIGHT[3])
    d.guard(n, "inout")
    thin(d, 2, ((c - 4, c + 3), (h - 2, k + 4)))


def big(d):
    """ducks behind the shield, rams it into its belly with the sword past the rim and ploughs it backwards, then heaves"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    plant = planter(d)
    s = d.nearer(c, -3.86)
    d.sweep({
        0: {**REST, "on": 0},
        6: dict(yaw=-56, lean=14, side=-6, x=0.15, y=-1.15, z=0.45 + s, arm=44, lift=-24, blade=-30, tilt=8, slide=-0.1),
        c - 4: dict(yaw=-62, lean=16, y=-1.05, z=0.55 + s, arm=46, lift=-22, blade=-18, tilt=6, slide=-0.2, on=0),
        c - 2: dict(yaw=-30, lean=28, side=0, x=0, y=-0.95, z=-0.5 + s, arm=28, lift=-18, blade=-6, tilt=10, slide=0.4, on=0.4),
        c: dict(yaw=12, lean=34, y=-1.05, z=-1.0 + s, arm=10, lift=-6, blade=0, tilt=16, slide=0.7, inn=12, on=1),
        c + 4: dict(yaw=14, lean=38, y=-1.0, z=-1.1 + s),
        # leaning on it with the whole man, lower at every other step
        c + 9: dict(yaw=8, lean=34, side=5, x=0.12, y=-0.95),
        c + 16: dict(yaw=16, lean=40, side=-5, x=-0.12, y=-1.05),
        c + 23: dict(yaw=8, lean=33, side=5, x=0.1, y=-0.9, z=-1.0 + s),
        c + 30: dict(yaw=16, lean=40, side=-4, x=-0.08, y=-1.0),
        h: dict(yaw=12, lean=38, side=0, x=0, y=-1.05, z=-1.1 + s, arm=10, lift=-6, blade=0, tilt=16, slide=0.7, inn=12, on=1),
        k - 2: dict(yaw=2, lean=32, y=-1.1, lift=-10),
        k: dict(yaw=20, lean=4, y=-0.55, z=-0.7 + s, arm=20, lift=24, blade=-20, tilt=40, slide=0.55, on=0),
        k + 4: dict(yaw=40, lean=-16, side=4, y=-0.35, z=-0.35 + s, arm=-20, lift=40, blade=30, tilt=58, slide=0.6, inn=10),
        k + 10: dict(yaw=38, lean=-10, y=-0.6, arm=-14, lift=34, blade=34, tilt=60),
        free + 6: dict(yaw=-44, lean=12, side=0, y=-0.95, z=-0.2, arm=44, lift=-10, blade=-108, tilt=36, slide=0.4, inn=0),
        free + 18: dict(yaw=-38, lean=8, y=-0.7, z=0.05, arm=24, lift=-24, blade=-60, tilt=46, slide=0.1),
        n: {**REST}}, {0: EDGE})
    d.key(0, left=GUARD, head=(0, 0, 0))
    d.key(6, "inout", left=held((0.3, -0.25, -0.92), (0.0, 0, -1), slide=-0.2), head=(8, 0, 0))
    d.key(c - 4, left=held((0.35, -0.2, -0.9), (0.05, 0, -1), slide=-0.3), head=(14, 0, 0))
    d.key(c, "in", left=held((0.05, -0.12, -1), (0, -0.1, -1), slide=0.65), head=(20, 0, 0))
    for f, side in ((c + 9, 0.14), (c + 16, -0.06), (c + 23, 0.14), (c + 30, -0.06)):
        d.key(f, "inout", left=held((side, -0.14, -1), (0, -0.1, -1), slide=0.6), head=(22, 0, 0))
    d.key(h, "inout", left=held((0.0, -0.18, -1), (0, -0.15, -1), slide=0.65), head=(24, 0, 0))
    d.key(k - 2, left=held((0.0, -0.4, -0.9), (0, -0.35, -0.94), slide=0.5))
    d.key(k + 1, "out", left=held((-0.05, 0.6, -0.8), (0, 0.5, -0.86), slide=0.7), head=(-6, 0, 0))
    d.key(k + 6, "out", left=held((-0.5, 0.8, -0.35), (-0.25, 0.7, -0.66), slide=0.6), head=(-12, 0, 0))
    d.key(k + 12, "inout", left=held((-0.55, 0.65, -0.5), (-0.25, 0.55, -0.8), slide=0.4))
    d.key(free + 8, "inout", left=held((-0.2, -0.45, -0.87), (-0.15, 0, -1), slide=0.1), head=(0, 0, 0))
    plant("right", 0, 3, RIGHT[0], RIGHT[1] + s, RIGHT[3])
    plant("left", 0, 9, LEFT[0], LEFT[1], LEFT[3])
    plant("right", 6, c, 1.05, 0.9 + s, -48)
    # the lunge, then long driving steps: the planted foot stays where it is while he goes over it
    plant("left", c, c + 4, -0.9, -2.2 + s, 8)
    for side, first, last in (("right", c + 6, c + 11), ("left", c + 12, c + 18), ("right", c + 20, c + 27)):
        x, ahead, turn = (1.0, -0.2, -40) if side == "right" else (-0.9, -1.75, 8)
        plant(side, first, last, x, ahead + s, turn, last - 1)
    plant("left", c + 25, k + 4, -0.95, -2.0 + s, 10, h)
    plant("right", c + 33, k + 14, 1.15, 0.5 + s, -48, h)
    plant("left", k + 9, free + 4, -0.95, -1.4, 10)
    plant("right", free + 10, n, RIGHT[0], RIGHT[1], RIGHT[3], n)
    plant("left", free + 16, n, LEFT[0], LEFT[1], LEFT[3], n)
    d.guard(n, "inout")
    thin(d, 2, ((c - 4, c + 3), (h - 2, k + 4)))


def boss(d):
    """sets the point, then three blows of the shield on the pommel, a step into each, and rips the chisel out"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    plant = planter(d)
    s = d.nearer(c, -5.21)
    # out of her skirt: the blade does the reaching
    back = s + 0.75
    blows = (34, 45, 57)
    rows = {
        0: {**REST, "on": 0},
        10: dict(yaw=-58, lean=4, side=-4, x=0.1, y=-0.95, z=0.4 + s, arm=56, lift=-14, blade=-6, tilt=8, slide=-0.1),
        c - 5: dict(yaw=-66, lean=4, y=-1.05, z=0.55 + s, arm=60, lift=-12, blade=-2, tilt=8, slide=-0.25, on=0),
        c - 2: dict(yaw=-32, lean=18, side=0, x=0, y=-0.8, z=-0.5 + back, arm=30, lift=-8, tilt=10, slide=0.4, on=0.5),
        c: dict(yaw=10, lean=24, y=-0.55, z=-0.9 + back, arm=12, lift=-4, blade=0, tilt=12, slide=0.65, inn=10, on=1, depth=3.6),
    }
    for f, deep in zip(blows, (3.55, 3.35, 3.05)):
        rows[f - 7] = dict(yaw=-26, lean=8, y=-0.25, z=-0.8 + back, arm=30, slide=0.35, depth=deep + 0.25, on=1)
        rows[f - 3] = dict(yaw=-32, lean=6, y=-0.15, z=-0.75 + back, depth=deep + 0.25)
        rows[f] = dict(yaw=14, lean=30, y=-0.7, z=-1.05 + back, arm=10, slide=0.6, depth=deep)
    rows.update({
        h: dict(yaw=16, lean=30, y=-0.65, z=-1.05 + back, arm=10, lift=-4, blade=0, tilt=12, slide=0.6, inn=10, on=1, depth=3.0),
        k - 1: dict(yaw=2, lean=16, y=-0.6, depth=3.2),
        k: dict(yaw=-30, lean=-6, y=-0.6, z=-0.3 + s, arm=40, lift=20, blade=-24, tilt=36, slide=0.45, on=0, depth=0),
        k + 7: dict(yaw=-66, lean=-16, side=-4, y=-0.5, z=0.1 + s, arm=62, lift=52, blade=-96, tilt=66, slide=0.5),
        k + 18: dict(yaw=-70, lean=-12, y=-0.6, arm=64, lift=56, blade=-108, tilt=72),
        free + 8: dict(yaw=-44, lean=6, y=-0.85, z=0.1, arm=36, lift=6, blade=-70, tilt=52, slide=0.3, inn=0),
        n: {**REST}})
    d.sweep(rows, {0: EDGE})
    d.key(0, left=GUARD, head=(0, 0, 0))
    d.key(10, "inout", left=held((0.25, -0.1, -0.96), (0, 0, -1), slide=0.2), head=(6, 0, 0))
    d.key(c - 3, left=held((0.3, 0.0, -0.95), (0, 0, -1), slide=0.4))
    d.key(c, "in", left=held((-0.75, -0.3, -0.55), (-0.55, 0, -0.83), slide=0.3), head=(14, 0, 0))
    for f in blows:
        last = f == blows[-1]
        # wide and behind him, then flat into the pommel with the back foot driving
        d.key(f - 4, "inout", left=held((-0.9, 0.3, 0.4 if last else 0.25), (-0.1, 0.1, -1), slide=0.55), head=(8, 0, 0))
        d.key(f - 2, "linear", left=held((-0.55, 0.15, -0.82), (0.45, 0, -0.9), slide=0.6))
        d.key(f, "linear", left=held((0.62, -0.12, -0.78), (0.15, -0.1, -1), slide=0.6), head=(18, 0, 0))
        d.key(f + 3, "out", left=held((0.55, -0.25, -0.8), (0.1, -0.2, -0.98), slide=0.5), head=(22, 0, 0))
    d.key(h, left=held((0.55, -0.22, -0.8), (0.1, -0.2, -0.98), slide=0.5), head=(22, 0, 0))
    d.key(k, "in", left=held((-0.2, -0.1, -1), (0, 0, -1), slide=0.7), head=(4, 0, 0))
    d.key(k + 8, "out", left=held((-0.45, -0.3, -0.84), (-0.2, 0, -1), slide=0.3), head=(-4, 0, 0))
    d.key(k + 18, "inout", left=held((-0.4, -0.45, -0.8), (-0.2, -0.1, -1), slide=0.2))
    d.key(free + 10, "inout", left=held((-0.15, -0.35, -0.93), (-0.15, 0, -1)), head=(0, 0, 0))
    plant("right", 0, 8, RIGHT[0], RIGHT[1] + s, RIGHT[3])
    plant("left", 0, 15, LEFT[0], LEFT[1], LEFT[3])
    plant("right", 13, c + 2, 1.05, 0.75 + back, -48)
    plant("left", c - 1, 28, -0.9, -1.7 + back, 8)
    # a step into every blow: the front foot lands with the shield, the back one is dragged up after
    plant("right", c + 8, blows[0] + 2, 1.05, 0.6 + back, -48)
    plant("left", blows[0] - 1, blows[1] - 7, -0.9, -1.7 + back, 8)
    plant("right", blows[0] + 6, blows[1] + 2, 1.05, 0.6 + back, -48)
    plant("left", blows[1] - 1, blows[2] - 7, -0.9, -1.7 + back, 8)
    plant("right", blows[1] + 6, blows[2] + 2, 1.05, 0.6 + back, -48)
    plant("left", blows[2] - 1, k + 1, -0.9, -1.75 + back, 8)
    plant("right", blows[2] + 5, k + 6, 1.1, 0.65 + back, -48)
    plant("right", k + 12, free + 2, 1.15, 0.9, -46)
    plant("left", k + 9, free + 2, -0.9, -0.9, 8)
    plant("right", free + 14, n, RIGHT[0], RIGHT[1], RIGHT[3], n)
    plant("left", free + 10, n, LEFT[0], LEFT[1], LEFT[3], n)
    d.guard(n, "inout")
    thin(d, 2, ((c - 4, c + 3), (h - 2, k + 4)))


def giant(d):
    """takes its fist on the shield and throws it off, two stamping steps, then shield and sword into the open gate"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    plant = planter(d)
    s = d.nearer(c, -4.27)
    d.sweep({
        0: {**REST, "on": 0},
        9: dict(yaw=-24, lean=-8, y=-0.6, z=0.1, arm=34, lift=-28, blade=-52, tilt=6, slide=0.1),
        14: dict(yaw=-30, lean=-14, side=4, y=-1.15, z=0.35, arm=40, lift=-36, blade=-66, tilt=0),
        20: dict(yaw=-34, lean=-10, y=-1.2, z=0.4, arm=42, lift=-38, blade=-72, tilt=-2),
        26: dict(yaw=20, lean=10, side=-6, y=-0.45, z=-0.3, arm=30, lift=-20, blade=-60, tilt=24),
        31: dict(yaw=-44, lean=16, side=0, y=-1.0, z=0.0, arm=40, lift=-18, blade=-30, tilt=20, slide=-0.1),
        c - 5: dict(yaw=-62, lean=12, y=-1.15, z=0.35 + s, arm=50, lift=-18, blade=-14, tilt=26, slide=-0.2, on=0),
        c - 2: dict(yaw=-28, lean=22, y=-0.9, z=-0.5 + s, arm=28, lift=14, blade=-4, tilt=36, slide=0.45, on=0.45),
        c: dict(yaw=12, lean=20, y=-0.65, z=-0.95 + s, arm=10, lift=34, blade=0, tilt=42, slide=0.7, inn=12, on=1),
        c + 4: dict(yaw=16, lean=30, y=-1.0, z=-1.1 + s, lift=30),
        c + 14: dict(yaw=6, lean=20, side=4, y=-0.75, z=-0.85 + s, lift=40),
        c + 20: dict(yaw=18, lean=32, side=-4, y=-1.15, z=-1.1 + s, lift=28),
        c + 28: dict(yaw=8, lean=22, side=4, y=-0.8, z=-0.9 + s, lift=38),
        h: dict(yaw=16, lean=30, side=0, y=-1.1, z=-1.1 + s, arm=10, lift=30, blade=0, tilt=42, slide=0.7, inn=12, on=1),
        k: dict(yaw=-24, lean=4, y=-0.8, z=-0.4 + s, arm=40, lift=10, blade=-40, tilt=30, slide=0.3, on=0),
        k + 6: dict(yaw=-52, lean=-10, side=-4, y=-1.0, z=0.1 + s, arm=56, lift=-16, blade=-100, tilt=12, inn=0),
        k + 14: dict(yaw=-52, lean=-8, y=-1.1, z=0.1, arm=56, lift=-20, blade=-104, tilt=14),
        free: dict(yaw=-40, lean=6, y=-0.7, z=0.05, arm=20, lift=-24, blade=-60, tilt=38, slide=0.1),
        n: {**REST}}, {0: EDGE})
    up = held((0.25, 0.95, -0.25), (0, 1, 0.05), (0, 0.05, -1), 0.6)
    d.key(0, left=GUARD, head=(0, 0, 0))
    # braced under it before it arrives
    d.key(10, "out", left=up, head=(22, 0, 0))
    d.key(14, "linear", left=held((0.3, 0.85, -0.42), (0, 1, 0.2), (0, 0.2, -1), 0.0), head=(30, 0, 0))
    d.key(20, "inout", left=held((0.3, 0.83, -0.45), (0, 1, 0.22), (0, 0.22, -1), -0.1), head=(32, 0, 0))
    d.key(25, "linear", left=held((-0.7, 0.72, -0.1), (-0.7, 0.7, -0.1), (0, 0.1, -1), 0.7), head=(-14, -10, 0))
    d.key(31, "inout", left=held((0.1, -0.1, -1), (0, 0.1, -1), slide=0.1), head=(4, 0, 0))
    d.key(c - 5, left=held((0.35, -0.15, -0.9), (0, 0.2, -1), slide=-0.3), head=(8, 0, 0))
    d.key(c, "in", left=held((-0.05, 0.3, -0.95), (0, 0.25, -0.97), slide=0.65), head=(10, 0, 0))
    for f, lift in ((c + 14, 0.45), (c + 20, 0.2), (c + 28, 0.42)):
        d.key(f, "inout", left=held((-0.05, lift, -0.93), (0, lift, -0.93), slide=0.55), head=(14, 0, 0))
    d.key(h, "inout", left=held((-0.05, 0.22, -0.97), (0, 0.22, -0.97), slide=0.65), head=(16, 0, 0))
    d.key(k, "in", left=held((0.1, 0.8, -0.6), (0, 0.9, -0.44), (0, 0.44, -0.9), 0.5), head=(-8, 0, 0))
    d.key(k + 6, "out", left=up, head=(-22, 0, 0))
    d.key(k + 14, "inout", left=held((0.2, 0.93, -0.3), (0, 1, 0.1), (0, 0.1, -1), 0.45), head=(-18, 0, 0))
    d.key(free, "inout", left=held((-0.15, -0.2, -0.97), (-0.15, 0.2, -1)), head=(-4, 0, 0))
    plant("right", 0, 2, RIGHT[0], RIGHT[1], RIGHT[3])
    plant("left", 0, 2, LEFT[0], LEFT[1], LEFT[3])
    plant("right", 8, 25, 1.15, 0.7, -48, 12)
    plant("left", 8, 25, -1.15, -0.8, 18, 12)
    # two steps that shake the ground, the knee high before each
    d.key(29, right_foot=(1.1, 0.1, 0.9, -40))
    plant("right", 32, c + 1, 1.05, 0.5 + s * 0.5, -46, c)
    d.key(c - 5, left_foot=(-0.9, -2.4, 1.1, 10))
    plant("left", c - 1, k + 1, -0.9, -2.0 + s, 8, c)
    plant("right", c + 6, k + 4, 1.15, 0.55 + s, -48, c + 10)
    plant("right", k + 9, free - 3, 1.2, 0.9, -48, k + 12)
    plant("left", k + 9, free - 3, -1.1, -0.9, 16, k + 12)
    plant("right", free + 12, n, RIGHT[0], RIGHT[1], RIGHT[3], n)
    plant("left", free + 8, n, LEFT[0], LEFT[1], LEFT[3], n)
    d.guard(n, "inout")
    thin(d, 2, ((c - 4, c + 3), (h - 2, k + 4)))


def person(v, b):
    """Somebody on one knee: scooped up across the shield, bounced there on the sword, and slammed flat under it."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))

    def lying(y, z, roll=0, tip=0):
        # flat on his back with the chest at y and so far from where he knelt (the turn is about the hips)
        return (0, y + 1, z - 1, 90 + tip, 0, roll)

    v.guard(0)
    v.key(c - 7, "inout", hips=(0.05, -1.3, 0.1, -16, -12, 4), head=(24, 0, 4))
    v.key(c - 4, "linear", hips=(0.0, -1.2, -0.1, -30, -8, 4), right=KNEE["right"], left=KNEE["left"], right_foot=KNEE["right_foot"], left_foot=KNEE["left_foot"], ride=0)
    # folded over the shield as it comes under him, then carried on his back with everything hanging
    v.key(c, "out", hips=lying(2.9, -2.35, 0, -12), head=(-20, 0, 0), ride=1, right=r((0.95, -0.3, 0.2), (0.8, -0.4, 0.3)), left=l((-0.9, -0.3, 0.2), 0.2),
          right_foot=(0.6, -1.7, 1.6, -10), left_foot=(-0.7, -1.4, 1.2, 10))
    for f, y, z, roll, sag in ((c + 5, 3.0, -3.0, 4, 6), (c + 10, 3.15, -3.2, -5, -8), (c + 17, 2.8, -3.3, 6, 10), (c + 21, 3.1, -3.2, -4, -6),
                               (h - 6, 2.75, -3.2, 3, 8), (h, 2.75, -2.8, 0, 0)):
        v.key(f, "inout", hips=lying(y, z, roll), head=(-30 - sag, roll, 0), right=r((0.9, -0.75 + sag * 0.02, 0.1), (0.7, -0.7, 0.1)),
              left=l((-0.85, -0.8 - sag * 0.02, 0.1), 0.2), right_foot=(0.65, -1.3 - sag * 0.05, 0.3, -10), left_foot=(-0.7, -1.0 + sag * 0.05, 0.1, 10))
    v.key(k, "in", hips=lying(0.8, -0.4, 0, -20), head=(20, 0, 0), right=r((0.9, 0.6, -0.3), (0.7, 0.6, -0.3)), left=l((-0.85, 0.65, -0.35), 0.2))
    down = k + 3
    v.key(down, "in", **{**FLAT, "hips": (0, -1.45, 0.2, 92, 0, 0), "ride": 1})
    v.key(down + 4, "out", hips=(0, -1.1, 0.4, 82, 4, 2), head=(26, 8, 0), right_foot=(0.6, -1.0, 0.7, -10), left_foot=(-0.7, -0.7, 0.4, 10))
    v.key(down + 9, "in", **{**FLAT, "hips": (0, -1.45, 0.55, 89, 0, 0), "ride": 1})
    v.key(n, "linear", **{**FLAT, "hips": (0, -1.45, 0.55, 89, 0, 0), "ride": 1})
