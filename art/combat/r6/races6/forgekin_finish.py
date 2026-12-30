"""Forgekin, war hammer, as a job at the anvil: mint it, forge it, jack it up, drive the gate in. The enemies and the beats:
../finishers/forgekin.py. Written with the helpers of pair6.py.

The head is always late: the hips drag it, it hangs behind him, and then all of it comes over at once. From the blow on he
stands on the haft with all his weight, so the pose never floats."""
from both_fists import both_fists, rest_head, thin
from clip6 import fist
from hammer6 import HAMMER as HOME, REST

# from the fist to the middle of the head, along the haft
HEAD = 3.7
RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]
# the edge lies the other way round than in the combo, so that the up of the hand is off the body while the head lies on it
FACE = (0, 1, 0)


def start(d):
    d.edge = (0, 0.3, 1)
    d.guard(0)
    d.key(0, grip=1, grip_at=1.25)
    return d.pair.beats


def lie(d, at=HEAD):
    """How far the chest has to be from the fist, and how far above the chest the haft passes, for the head to rest."""
    return at, d.pair.rest


def small(d):
    """hangs the head down his back, drops all of himself on it, turns it like a stamp three times, flips the coin off"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    s = d.nearer(c, -4.1)
    man = d.kind == "bandit"
    # a man is stamped from above with the end of the head, everything else has the side of the head lying on it
    depth, up = (4.8, 0.0) if man else lie(d)
    low = 0.0 if d.kind == "slime" else 0.3
    d.sweep({
        0: {**REST, "on": 0, "depth": 0, "oy": up},
        7: dict(yaw=-48, lean=4, x=0.1, y=-0.9, z=0.25 + s, arm=46, lift=-30, blade=-70, tilt=40, slide=0.2, inn=10),
        13: dict(yaw=-24, lean=-10, x=0.05, y=-0.45, z=0.45 + s, arm=14, lift=66, blade=-12, tilt=128, slide=0.25, inn=30),
        c - 4: dict(yaw=-12, lean=-24, y=-0.2, z=0.5 + s, arm=8, lift=112, blade=0, tilt=216, slide=0.25, inn=38),
        c - 2: dict(yaw=-6, lean=4, y=-0.5, z=0.0 + s, lift=96, tilt=132, slide=0.55, on=0),
        c - 1: dict(lean=22, y=-0.9, z=-0.4 + s, lift=52, tilt=52, on=0.4),
        c: dict(yaw=2, lean=24, side=0, x=0, y=-0.7 + low, z=-0.7 + s, arm=18, lift=12 - low * 30, blade=0, tilt=-20, slide=0.55, inn=38, on=1),
        c + 2: dict(lean=32, y=-0.95 + low, lift=4),
        c + 6: dict(yaw=8, lean=8, y=-0.25 + low * 0.5, lift=30),
        c + 9: dict(yaw=-18, lean=40, side=6, x=0.16, y=-0.95 + low, lift=4),
        c + 13: dict(yaw=-4, lean=6, side=0, x=0, y=-0.2 + low * 0.5, lift=32),
        c + 17: dict(yaw=22, lean=40, side=-7, x=-0.18, y=-1.0 + low, lift=2),
        c + 21: dict(yaw=2, lean=4, side=0, x=0, y=-0.15 + low * 0.5, lift=34),
        h - 4: dict(yaw=2, lean=40, y=-1.05 + low, lift=2),
        h: dict(yaw=4, lean=34, y=-1.0 + low, z=-0.7 + s, arm=18, lift=2, blade=0, tilt=-20, slide=0.55, inn=38, on=1, depth=0, oy=up),
        h + 2: dict(yaw=-14, lean=30, y=-0.95 + low, lift=-24, tilt=-24, on=0.6),
        k: dict(yaw=-10, lean=12, y=-0.8, z=-0.5 + s, arm=12, lift=14, blade=-6, tilt=28, slide=0.7, inn=24, on=0),
        k + 3: dict(yaw=14, lean=-12, y=-0.25, z=-0.2 + s, lift=82, blade=4, tilt=96, slide=0.7, inn=30),
        k + 7: dict(yaw=20, lean=-20, y=-0.2, z=0.1 + s, lift=102, tilt=128, inn=34),
        free: dict(yaw=6, lean=-8, y=-0.45, z=0.15 + s, arm=26, lift=20, blade=-30, tilt=104, slide=0.3, inn=20),
        free + 10: dict(yaw=-30, lean=2, side=4, y=-0.6, z=0.1, arm=54, lift=-34, blade=-160, tilt=34, slide=0.15, inn=4),
        n - 10: dict(yaw=-30, lean=4, side=3, y=-0.55, z=0.05, arm=56, lift=-36, blade=-156, tilt=34, slide=0.15, inn=4),
        n: {**REST}}, {c: FACE, h: FACE})
    d.foot("right", 0, 14, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("right", c, n - 12, 1.1, RIGHT[1] + s * 0.9, RIGHT[3])
    d.foot("left", 0, 10, LEFT[0], LEFT[1], LEFT[3])
    d.key(17, left_foot=(-0.82, -1.35 + s, 0.45, 6))
    d.foot("left", c, k + 1, -0.85, -1.85 + s * 0.9, 8)
    d.foot("left", k + 9, n - 12, -0.85, -1.1 + s * 0.6, 8)
    d.foot("left", n - 8, n, LEFT[0], LEFT[1], LEFT[3])
    d.foot("right", n - 8, n, RIGHT[0], RIGHT[1], RIGHT[3])
    d.key(c - 5, grip_at=1.25)
    d.key(c, grip_at=0.95)
    d.key(h, grip_at=0.95)
    d.key(k + 4, grip_at=1.25)
    d.key(0, head=(0, 0, 0))
    d.key(c - 5, head=(-6, 0, 0))
    d.key(c + 2, "linear", head=(16, 0, 0))
    d.key(h, head=(12, 0, 0))
    d.key(k + 8, head=(30, -6, 0))
    d.key(free + 6, head=(24, -6, 0))
    d.key(free + 4, grip=1, grip_at=1.25)
    d.key(free + 10, "inout", grip=0, left=fist("left", (-0.5, -0.1, -0.85), (0, 0.9, -0.4), None, 0.2))
    d.key(n - 14, grip=0, left=fist("left", (-0.55, -0.2, -0.8), (0, 0.9, -0.4), None, 0.2))
    d.guard(n, "inout")
    rest_head(d, c, h, 4.8 if man else HEAD + 0.1, 0.0 if man else None)
    both_fists(d)
    thin(d, 3, ((c - 4, c + 2), (k - 1, k + 3)))


def big(d):
    """leaps with it behind his back, hammers it flat, sets a boot on it and pulls the cord: the piston throws the head back"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    s = d.nearer(c, -5.1)
    depth, up = lie(d, 4.2)
    d.sweep({
        0: {**REST, "on": 0, "depth": 0, "oy": up},
        7: dict(yaw=-50, lean=14, x=0.1, y=-1.0, z=0.3 + s, arm=40, lift=-36, blade=-84, tilt=28, slide=0.25, inn=8),
        12: dict(yaw=-28, lean=-4, x=0.05, y=-0.2, z=0.15 + s, arm=16, lift=56, blade=-14, tilt=120, slide=0.3, inn=28),
        16: dict(yaw=-14, lean=-22, y=0.9, z=-0.1 + s, arm=8, lift=114, blade=0, tilt=218, slide=0.25, inn=38),
        c - 3: dict(yaw=-10, lean=-20, y=0.75, z=-0.4 + s, lift=112, tilt=198, inn=38),
        c - 2: dict(lean=0, y=0.9, z=-0.2 + s, lift=96, tilt=132, slide=0.6, on=0),
        c - 1: dict(lean=12, y=0.6, z=-0.4 + s, lift=64, tilt=66, on=0.4),
        c: dict(yaw=2, lean=16, x=0, y=0.35, z=-0.5 + s, arm=16, lift=24, blade=0, tilt=-8, slide=0.65, inn=30, on=1),
        c + 3: dict(yaw=2, lean=26, y=-0.25, z=-0.45 + s, lift=4),
        c + 9: dict(yaw=2, lean=18, y=0.0, z=-0.45 + s, lift=10, on=1),
        c + 15: dict(yaw=10, lean=22, side=-4, y=-0.15, z=-0.55 + s, lift=8, slide=0.5),
        h - 7: dict(yaw=-14, lean=12, side=6, x=0.1, y=0.15, z=-0.4 + s, arm=14, lift=18, inn=26),
        h: dict(yaw=-18, lean=10, side=6, y=0.2, z=-0.4 + s, arm=14, lift=20, blade=0, tilt=-10, slide=0.5, inn=26, on=1, depth=0, oy=up),
        k - 1: dict(yaw=-6, lean=24, side=0, x=0, y=-0.2, z=-0.5 + s, lift=6, on=1),
        k + 1: dict(yaw=10, lean=2, y=-0.2, z=-0.2 + s, arm=14, lift=14, blade=0, tilt=20, slide=0.65, inn=26, on=0),
        k + 6: dict(yaw=22, lean=-18, side=-4, y=-0.3, z=0.4 + s, arm=16, lift=76, blade=-4, tilt=104, inn=30, slide=0.5),
        k + 12: dict(yaw=16, lean=-14, y=-0.5, z=0.7 + s, lift=82, blade=-14, tilt=120, inn=30),
        free + 6: dict(yaw=-40, lean=12, side=4, y=-0.8, z=0.2, arm=48, lift=-18, blade=-112, tilt=36, slide=0.35, inn=6),
        free + 16: dict(yaw=-34, lean=8, y=-0.8, z=0.1, arm=60, lift=-38, blade=-92, tilt=10, inn=2),
        n: {**REST}}, {c: FACE, h: FACE})
    d.foot("right", 0, 8, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 8, LEFT[0], LEFT[1], LEFT[3])
    d.key(14, right_foot=(1.0, 0.3 + s, 0.9, -30), left_foot=(-0.8, -0.5 + s, 1.3, 8))
    d.key(c - 3, right_foot=(1.05, 0.2 + s, 0.55, -34), left_foot=(-0.8, -1.3 + s, 0.8, 8))
    d.foot("right", c, k + 2, 1.15, 0.5 + s * 0.8, -40)
    d.foot("left", c, c + 5, -0.95, -1.4 + s, 10)
    d.key(c + 9, left_foot=(-0.6, -2.0 + s, 2.3, 8))
    # the boot on it
    d.foot("left", c + 13, k - 1, -0.5, -2.45 + s, 8, 0, 1.6)
    d.key(k + 3, left_foot=(-0.8, -1.6 + s, 1.0, 10))
    d.foot("left", k + 8, free + 4, -0.9, -0.6 + s * 0.3, 10)
    d.foot("right", k + 8, free + 4, 1.1, 1.1 + s * 0.5, -40)
    d.foot("left", free + 14, n, LEFT[0], LEFT[1], LEFT[3])
    d.foot("right", free + 20, n, RIGHT[0], RIGHT[1], RIGHT[3])
    d.key(0, head=(0, 0, 0))
    d.key(c - 6, head=(-10, 0, 0))
    d.key(c + 3, "linear", head=(16, 0, 0))
    d.key(h, head=(14, 4, 0))
    d.key(k + 6, head=(-6, 0, 0))
    d.key(free + 14, head=(6, 0, 0))
    # the free hand finds the cord in the haft and tears it out
    d.key(h - 12, grip=1)
    d.key(h - 6, "inout", grip=0, left=fist("left", (0.1, -0.45, -0.9), (0.4, 0, -0.9), None, 0.55))
    d.key(h, grip=0, left=fist("left", (0.12, -0.5, -0.9), (0.4, 0, -0.9), None, 0.6))
    d.key(k, "in", grip=0, left=fist("left", (-0.95, 0.35, 0.3), (0.3, 0, -0.9), None, 0.45))
    d.key(k + 7, grip=0, left=fist("left", (-0.95, 0.15, 0.3), (0.3, 0, -0.9), None, 0.35))
    d.key(k + 13, "inout", grip=1)
    d.guard(n, "inout")
    rest_head(d, c, k - 1, 4.1, {c: up + 0.4, c + 8: up + 0.4, c + 14: up})
    both_fists(d)
    thin(d, 3, ((c - 4, c + 2), (k - 1, k + 3)))


def boss(d):
    """drags it low behind him, drives it up under her breastbone and jacks her up: three heaves from the legs, then lets go"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    s = d.nearer(c, -5.85)
    depth, up = 5.3, d.pair.rest
    d.sweep({
        0: {**REST, "on": 0, "depth": 0, "oy": up},
        12: dict(yaw=-52, lean=16, x=0.15, y=-0.9, z=0.4 + s, arm=30, lift=-44, blade=-124, tilt=-4, slide=0.25, inn=0),
        c - 8: dict(yaw=-70, lean=26, side=-4, x=0.2, y=-1.15, z=0.5 + s, arm=26, lift=-52, blade=-150, tilt=-12, slide=0.3),
        c - 3: dict(yaw=-52, lean=24, y=-1.15, z=0.3 + s, arm=30, lift=-48, blade=-96, tilt=-12, slide=0.35, on=0),
        c - 1: dict(yaw=-16, lean=24, y=-1.3, z=-0.7 + s, arm=20, lift=-32, blade=-20, tilt=4, slide=0.6, inn=18, on=0.5),
        c: dict(yaw=14, lean=28, side=0, x=0, y=-1.15, z=-1.1 + s, arm=10, lift=-12, blade=0, tilt=20, slide=0.7, inn=26, on=1),
        c + 4: dict(yaw=18, lean=30, y=-1.2, z=-1.25 + s),
        # each heave: the hips drop first, then the legs stand up under it
        c + 9: dict(yaw=-4, lean=34, y=-1.55, z=-0.8 + s, lift=-30),
        c + 13: dict(yaw=10, lean=6, y=-0.75, z=-1.15 + s, lift=6),
        c + 18: dict(yaw=-6, lean=30, y=-1.45, z=-0.8 + s, lift=-24),
        c + 22: dict(yaw=10, lean=-2, y=-0.5, z=-1.15 + s, lift=16),
        c + 27: dict(yaw=-8, lean=28, y=-1.4, z=-0.8 + s, lift=-20),
        h - 4: dict(yaw=10, lean=-12, y=-0.2, z=-1.0 + s, lift=28),
        h: dict(yaw=12, lean=-14, y=-0.18, z=-0.95 + s, arm=10, lift=30, blade=0, tilt=36, slide=0.6, inn=26, on=1, depth=0, oy=up),
        k: dict(yaw=-14, lean=16, y=-1.0, z=-0.7 + s, lift=-14, tilt=8, on=0.6),
        k + 3: dict(yaw=-30, lean=26, y=-1.35, z=-0.3 + s, arm=30, lift=-42, blade=-34, tilt=-14, slide=0.55, inn=8, on=0),
        k + 10: dict(yaw=-66, lean=20, side=-6, y=-1.25, z=0.2 + s, arm=40, lift=-30, blade=-118, tilt=-6, slide=0.4, inn=0),
        free: dict(yaw=-58, lean=8, side=-2, y=-0.8, z=0.2 + s * 0.5, arm=48, lift=-40, blade=-126, tilt=20, slide=0.3),
        free + 14: dict(yaw=-36, lean=4, side=2, y=-0.55, z=0.1, arm=60, lift=-46, blade=-96, tilt=8, slide=0.15),
        n: {**REST}}, {c: FACE, h: FACE})
    d.foot("right", 0, 6, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("right", 12, c - 6, 1.25, 1.15, -50)
    d.foot("left", 0, c - 9, LEFT[0], LEFT[1], LEFT[3])
    d.foot("left", c - 1, k + 12, -0.9, -2.2 + s, 8)
    d.foot("right", c + 4, k + 12, 1.2, 0.2 + s * 0.8, -48)
    d.foot("right", free, free + 16, 1.1, 0.7 + s * 0.3, -40)
    d.foot("left", free - 4, free + 12, -0.85, -1.0, 6)
    d.foot("left", free + 22, n, LEFT[0], LEFT[1], LEFT[3])
    d.foot("right", free + 26, n, RIGHT[0], RIGHT[1], RIGHT[3])
    d.key(0, head=(0, 0, 0))
    d.key(c - 6, head=(10, 24, 0))
    d.key(c + 2, "linear", head=(-4, 0, 0))
    d.key(c + 9, head=(14, 0, 0))
    d.key(c + 13, head=(-10, 0, 0))
    d.key(c + 18, head=(14, 0, 0))
    d.key(c + 22, head=(-12, 0, 0))
    d.key(c + 27, head=(14, 0, 0))
    d.key(h, head=(-16, 0, 0))
    d.key(k + 6, head=(10, 16, 0))
    d.key(free + 10, head=(0, 20, 0))
    d.guard(n, "inout")
    rest_head(d, c, h, 5.45)
    both_fists(d)
    thin(d, 3, ((c - 4, c + 2), (k - 1, k + 3)))


def giant(d):
    """takes its knee out with a flat swing, walks in under the gate, rams the heart and finishes straight up from below"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    s = d.nearer(c, -6.1)
    depth = 5.15
    d.sweep({
        0: {**REST, "on": 0, "depth": depth},
        9: dict(yaw=-72, lean=10, side=-4, x=0.1, y=-1.1, z=0.3, arm=30, lift=-30, blade=-132, tilt=10, slide=0.3, inn=0),
        14: dict(yaw=-86, lean=12, side=-6, y=-1.25, z=0.35, arm=22, lift=-30, blade=-150, tilt=8),
        # the knee: low, level, all the way round
        17: dict(yaw=-44, lean=16, side=0, y=-1.0, z=-0.6, arm=14, lift=-34, blade=-84, tilt=-4, slide=0.55, inn=10),
        20: dict(yaw=12, lean=22, y=-1.05, z=-1.0, arm=8, lift=-30, blade=-6, tilt=-6, slide=0.7, inn=18),
        23: dict(yaw=62, lean=18, side=4, y=-1.2, z=-0.8, arm=14, lift=-22, blade=70, tilt=2, inn=10),
        27: dict(yaw=74, lean=10, y=-0.9, z=-0.4, arm=22, lift=-20, blade=96, tilt=14, slide=0.4),
        # round and up behind his head while the gate comes down to him
        c - 7: dict(yaw=-8, lean=-18, side=0, x=0, y=-0.55, z=0.5 + s, arm=8, lift=96, blade=10, tilt=190, slide=0.25, inn=36),
        c - 4: dict(yaw=-12, lean=-26, y=-0.45, z=0.6 + s, lift=112, blade=0, tilt=214, inn=38),
        c - 2: dict(lean=4, y=-0.7, z=-0.2 + s, lift=90, tilt=130, slide=0.6, on=0),
        c - 1: dict(lean=22, y=-1.0, z=-0.6 + s, lift=50, tilt=64, on=0.4),
        c: dict(yaw=2, lean=30, y=-1.0, z=-0.9 + s, arm=14, lift=14, blade=0, tilt=10, slide=0.7, inn=26, on=1),
        c + 3: dict(lean=32, y=-1.0, z=-0.9 + s),
        # the ram: back on every push of the gate, in again harder
        c + 6: dict(yaw=2, lean=28, y=-1.1, z=-0.8 + s, on=1, depth=depth),
        c + 10: dict(yaw=-34, lean=6, y=-0.9, z=0.3 + s, arm=26, lift=-6, slide=0.1, depth=depth + 0.9, inn=18),
        c + 13: dict(yaw=12, lean=32, y=-0.95, z=-1.0 + s, arm=12, lift=12, slide=0.7, depth=depth - 0.15, inn=26),
        c + 18: dict(yaw=-38, lean=4, y=-0.85, z=0.35 + s, arm=28, lift=-6, slide=0.1, depth=depth + 1.0, inn=18),
        c + 26: dict(yaw=14, lean=32, y=-0.9, z=-1.05 + s, arm=12, lift=10, slide=0.7, depth=depth - 0.2, inn=26),
        c + 31: dict(yaw=-24, lean=12, y=-0.95, z=-0.1 + s, depth=depth + 0.6),
        h: dict(yaw=14, lean=36, y=-0.85, z=-1.05 + s, arm=12, lift=8, blade=0, tilt=10, slide=0.7, inn=26, on=1, depth=depth - 0.2),
        # sinks under it with the head low, and up
        h + 2: dict(yaw=-30, lean=22, y=-0.95, z=-0.6 + s, arm=30, lift=-40, blade=-60, tilt=-20, slide=0.5, inn=6, on=0),
        k: dict(yaw=-4, lean=14, y=-0.7, z=-0.7 + s, arm=14, lift=20, blade=-4, tilt=40, slide=0.65, inn=26),
        k + 4: dict(yaw=12, lean=-16, y=0.1, z=-0.6 + s, arm=10, lift=92, blade=0, tilt=104, slide=0.7, inn=34),
        k + 10: dict(yaw=16, lean=-24, y=0.15, z=-0.4 + s, lift=106, tilt=122),
        free - 8: dict(yaw=10, lean=-18, y=-0.2, z=-0.2, lift=104, tilt=124, inn=34),
        free + 4: dict(yaw=-20, lean=6, side=4, y=-0.9, z=0.1, arm=40, lift=10, blade=-120, tilt=60, slide=0.3, inn=14),
        free + 14: dict(yaw=-30, lean=4, side=3, y=-0.6, z=0.05, arm=56, lift=-36, blade=-156, tilt=32, slide=0.15, inn=4),
        n: {**REST}}, {c: FACE, h: FACE})
    def at(f, x, z):
        # seen from where the body is, which the travel and the ram both move about
        d.baked = None
        hips = d.sample(f, resolved=False)["hips"]
        p = d.root(f).point(hips[:3])
        return p[0] + x, p[2] + z

    def plant(side, first, last, mid, x, z, turn):
        d.foot(side, first, last, *at(mid, x, z), turn)
    d.foot("right", 0, 6, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 6, LEFT[0], LEFT[1], LEFT[3])
    # wide and planted for the flat swing at the knee, then in under the gate
    plant("right", 14, 24, 18, 0.9, 0.55, -55)
    plant("left", 14, 24, 18, -0.9, -0.6, 16)
    plant("right", c - 7, k + 2, c, 1.0, 0.8, -40)
    plant("left", c - 4, k + 2, c, -0.8, -0.8, 10)
    plant("right", k + 10, free - 6, free - 8, 1.0, 0.7, -40)
    plant("left", k + 10, free - 6, free - 8, -0.85, -0.7, 14)
    plant("right", free + 16, n, n, RIGHT[0], RIGHT[1], RIGHT[3])
    plant("left", free + 10, n, n, LEFT[0], LEFT[1], LEFT[3])
    d.key(0, head=(0, 0, 0))
    d.key(14, head=(6, 30, 0))
    d.key(22, head=(6, -30, 0))
    d.key(c - 6, head=(-16, 0, 0))
    d.key(c + 2, "linear", head=(8, 0, 0))
    d.key(c + 10, head=(-8, 0, 0))
    d.key(c + 13, "linear", head=(12, 0, 0))
    d.key(h, head=(12, 0, 0))
    d.key(k + 6, head=(-24, 0, 0))
    d.key(free, head=(-16, 0, 0))
    d.key(free + 14, head=(6, 0, 0))
    d.guard(n, "inout")
    both_fists(d)
    thin(d, 3, ((c - 4, c + 2), (k - 1, k + 3)))


def person(v, b):
    """Somebody on one knee: stamped flat onto his back, bucks under every turn of the head, and jumps as it comes off."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))
    flat = {**FLAT, "hips": (0, -1.45, 0.9, 88, 0, 0), "ride": 1}
    v.guard(0)
    v.key(c - 6, "inout", hips=(0.05, -1.35, 0.12, -14, -12, 4), head=(30, 0, 4))
    v.key(c - 1, "linear", hips=(0.05, -1.36, 0.14, -12, -12, 4), right=KNEE["right"], left=KNEE["left"], right_foot=KNEE["right_foot"], left_foot=KNEE["left_foot"], ride=0)
    v.key(c + 3, "out", **{**flat, "hips": (0, -1.5, 0.9, 84, 0, 0), "head": (28, 0, 0), "left": l((-0.9, 0.4, -0.2), 0.2), "right": r((0.95, 0.4, -0.2), (0.8, 0.2, -0.5))})
    v.key(c + 7, "inout", head=(-6, 8, 0), right_foot=(0.7, -0.6, 0.5, -10), left_foot=(-0.8, -0.3, 0.2, 10))
    for f, roll in ((c + 9, 7), (c + 17, -8)):
        v.key(f, "out", hips=(0, -1.42, 0.9, 83, roll, roll * 0.5), head=(-20, roll * 2, 6), right_foot=(0.6, -0.9, 0.55, -10), left_foot=(-0.7, -0.6, 0.25, 10))
        v.key(f + 6, "inout", hips=(0, -1.46, 0.9, 89, 0, 0), head=(6, 0, 0), right_foot=(0.65, -1.0, 0.05, -10), left_foot=(-0.7, -0.7, 0.05, 10))
    v.key(h, **{**flat, "hips": (0, -1.46, 0.9, 89, 0, 0), "head": (10, 0, 0), "right": r((0.9, -0.1, -0.2), (0.8, 0, -0.6)), "left": l((-0.9, -0.1, -0.2), 0.1),
                "right_foot": (0.65, -1.0, 0.05, -10), "left_foot": (-0.7, -0.7, 0.05, 10)})
    # hooked under and flipped
    v.key(k + 2, "out", hips=(0, -0.2, 1.6, 120, 10, 8), head=(20, 0, 0), ride=1, right_foot=(0.65, -1.6, 1.2, -10), left_foot=(-0.7, -1.3, 0.9, 10),
          left=l((-0.85, 0.6, -0.4), 0.2), right=r((0.9, 0.6, -0.4), (0.7, 0.6, -0.2)))
    down = k + 20
    v.key(k + 10, "out", hips=(-0.2, 1.0, 3.0, 75, 14, 10))
    v.key(down, "in", **{**flat, "hips": (-0.3, -1.44, 4.4, 92, 14, 0)})
    v.key(down + 5, "out", hips=(-0.3, -1.15, 4.7, 84, 16, 3), head=(20, 14, 0))
    v.key(n, "linear", **{**flat, "hips": (-0.3, -1.44, 4.9, 88, 16, 0)})
