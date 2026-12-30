"""Noxling, scythe: he never goes to the meat, the hook brings it to him. Every blow is a reap: the haft is wound far behind
him, the point goes in past the enemy and the rest is his own weight hanging on it. The enemies, the beats and the travel:
../../finishers/noxling.py."""
import clip6
import body6 as B
import pair6
import rigmath as R
from clip6 import fist
from rigmath import size, sub
from heavy6 import way
from noxling_home import GRIP, HOME, REST, EDGE, least_roll

# nine scenes have to fit in one script of 200000 characters, so these keys may sit a little further off than finish6 asks.
# Only this race's export is touched, one race is exported in a process
for name in clip6.TRACKS:
    clip6.ROOM[name] = tuple(v * 2.1 for v in clip6.ROOM.get(name, (0.4, 0.008)))

RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]
STANCE = {**REST, "on": 0, "depth": 0}
# the point of the blade: across the body it has hooked, a little down
BITE = way(72, -30)


def reap(d, rows, edges):
    """Duel.sweep with a blade that has one edge only (noxling_home)."""
    plain, pair6.least_roll = pair6.least_roll, least_roll
    try:
        d.sweep(rows, edges)
    finally:
        pair6.least_roll = plain
    d.edge = None
    return d


def hands(d):
    """Where the left fist holds the haft in every frame: where the arm reaches it, sliding no faster than a hand can."""
    n = d.length
    spots = [i / 10 for i in range(-18, 22) if abs(i) >= 6]
    d.baked = None
    costs = []
    for f in range(n + 1):
        pose = d.sample(f)
        torso = R.motion(pose["hips"])
        rw = B.arm(torso, "R", pose["right"])[1]
        joint = torso.point((-1.5, B.SHOULDER, 0))
        row = []
        for t in spots:
            far = size(sub(rw.point((0, 0, t)), joint))
            off = max(0, far - B.REACH - .65, B.REACH - .35 - far)
            row.append(off * 12 + abs(t - GRIP) * .25 + (.5 if t < 0 else 0))
        costs.append(row)
    best, back = costs[0][:], []
    best = [c + (0 if abs(t - GRIP) < .05 else 100) for c, t in zip(best, spots)]
    for f in range(1, n + 1):
        new, came = [], []
        for j, t in enumerate(spots):
            # past the right fist the hand hops over it
            near = [(best[i] + abs(t - u) * .6, i) for i, u in enumerate(spots) if abs(t - u) <= .35 or (abs(t) <= .71 and abs(u) <= .71)]
            v, i = min(near)
            new.append(v + costs[f][j] + (0 if f < n or abs(t - GRIP) < .05 else 100))
            came.append(i)
        best, back = new, back + [came]
    j = min(range(len(spots)), key=best.__getitem__)
    path = [j]
    for came in reversed(back):
        path.append(came[path[-1]])
    at = [spots[j] for j in reversed(path)]
    # the steps of the search smoothed away: a hand that slides evenly also packs into far fewer keys
    for f in range(n + 1):
        near = at[max(0, f - 4):f + 5] if 0 < f < n else [at[f]]
        d.key(f, "linear", grip=1, grip_at=sum(near) / len(near))


def start(d):
    d.guard(0)
    d.edge = None
    return (d.pair.beats[x] for x in ("contact", "hold", "cut", "free", "length"))


def end(d, n):
    d.edge = None
    d.guard(n, "inout")
    hands(d)


def small(d):
    """hooks it from high on the right and hauls three times, each haul further back on his heels, then over his head with it
    and down behind him"""
    c, h, k, free, n = start(d)
    reap(d, {
        0: STANCE,
        7: dict(yaw=-48, lean=2, side=-4, x=0.15, y=-0.7, z=0.45, arm=10, lift=8, blade=-130, tilt=42, slide=0.1, inn=0),
        c - 5: dict(yaw=-64, lean=-10, side=-6, x=0.2, y=-0.55, z=0.6, arm=4, lift=52, blade=-158, tilt=54, slide=0.2),
        c - 3: dict(yaw=-36, lean=2, side=0, y=-0.65, z=0.1, arm=30, lift=50, blade=-96, tilt=56, depth=0, on=0),
        c - 1: dict(yaw=4, lean=20, y=-0.85, z=-0.6, arm=56, lift=12, blade=-30, tilt=18, slide=0.2, on=0.4, depth=2.8),
        c: dict(yaw=22, lean=28, side=2, x=0, y=-0.62, z=-0.8, arm=44, lift=-24, blade=-4, tilt=-14, slide=0.25, on=1, depth=2.8),
        c + 2: dict(yaw=26, lean=30, y=-0.8, z=-0.8),
        # first haul
        c + 5: dict(yaw=-18, lean=-14, y=-0.65, z=0.35, arm=50, lift=-34, slide=0.0),
        c + 10: dict(yaw=-2, lean=6, y=-0.7, z=-0.2, lift=-28),
        c + 15: dict(yaw=-32, lean=-20, y=-0.8, z=0.55, arm=50, lift=-38, slide=-0.1, depth=2.8),
        c + 20: dict(yaw=-18, lean=-4, y=-0.8, z=0.2),
        c + 25: dict(yaw=-48, lean=-24, y=-0.9, z=0.65, arm=44, lift=-36, slide=-0.15, depth=2.6),
        h: dict(yaw=-52, lean=-18, side=-4, y=-0.9, z=0.55, arm=40, lift=-32, depth=2.2, on=1),
        # over the top, he ducks to his left as it passes
        h + 2: dict(yaw=-40, lean=8, side=2, y=-1.3, z=0.35, arm=48, lift=-24),
        k: dict(yaw=-20, lean=6, side=14, x=-0.3, y=-0.95, z=0.1, arm=52, lift=34, blade=-20, tilt=50, slide=0.25, on=0.7, depth=2.2),
        k + 3: dict(yaw=-32, lean=2, side=24, x=-0.55, y=-1.1, z=0.2, arm=36, lift=74, blade=-80, tilt=92, slide=0.4, on=0.3),
        k + 7: dict(yaw=-70, lean=-12, side=20, x=-0.5, y=-1.05, z=0.5, arm=12, lift=70, blade=-150, tilt=92, on=0),
        k + 10: dict(yaw=-104, lean=-18, side=0, x=-0.1, y=-1.2, z=0.7, arm=10, lift=6, blade=-176, tilt=-8, slide=0.2),
        free: dict(yaw=-100, lean=-20, side=-4, y=-1.25, z=0.7, arm=12, lift=-4, blade=-180, tilt=-16, slide=0.2),
        free + 12: dict(yaw=-62, lean=6, side=0, y=-0.65, z=0.3, arm=34, lift=-14, blade=-120, tilt=44, slide=0.1),
        n - 6: STANCE,
        n: STANCE}, {0: EDGE, c: way(66, 34), c + 25: way(66, 34), h: way(66, 34), free: way(180, -30), n - 6: EDGE, n: EDGE})
    wide, front = (1.0, 1.15, 0, -52), (-0.85, -1.5, 0, 6)
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), grip=1)
    d.key(3, right_foot=RIGHT, left_foot=LEFT)
    d.key(9, "inout", right_foot=wide)
    d.key(c - 5, left_foot=LEFT, right_foot=wide)
    d.key(c, "in", left_foot=front, right_foot=wide, head=(2, 0, 0))
    d.key(c + 25, head=(14, 0, 0))
    d.key(k, left_foot=front, right_foot=wide)
    # turns after it on the balls of his feet
    d.key(k + 9, "inout", left_foot=(-0.85, -0.9, 0, -38), right_foot=(1.1, 1.2, 0, -100), head=(8, -20, 0))
    d.key(free, left_foot=(-0.85, -0.9, 0, -38), right_foot=(1.1, 1.2, 0, -100), head=(6, -24, 0))
    d.key(n - 10, "inout", left_foot=LEFT)
    d.key(n - 3, "inout", right_foot=RIGHT, head=(0, 0, 0))
    end(d, n)


def big(d):
    """the hook goes in high on a long leap of the front foot, three hauls bend the thing over, then he drops under it and
    throws it over his shoulder onto its back"""
    c, h, k, free, n = start(d)
    reap(d, {
        0: STANCE,
        8: dict(yaw=-52, lean=-6, side=-4, x=0.15, y=-0.6, z=0.5, arm=10, lift=40, blade=-140, tilt=56, slide=0.1, inn=0),
        c - 5: dict(yaw=-66, lean=-18, side=-8, x=0.2, y=-0.45, z=0.75, arm=6, lift=76, blade=-164, tilt=50, slide=0.3),
        c - 3: dict(yaw=-44, lean=-8, side=-10, y=-0.4, z=0.4, arm=24, lift=86, blade=-120, tilt=88, on=0, depth=0),
        c - 1: dict(yaw=4, lean=16, side=4, y=-0.45, z=-0.6, arm=46, lift=64, blade=-24, tilt=54, slide=0.5, on=0.4, depth=3.2),
        c: dict(yaw=22, lean=26, side=4, x=0, y=-0.55, z=-1.1, arm=42, lift=30, blade=-6, tilt=22, slide=0.45, on=1, depth=3.2),
        c + 2: dict(yaw=26, lean=29, y=-0.65, z=-1.1),
        c + 4: dict(yaw=-20, lean=-16, y=-0.65, z=0.3, arm=46, lift=10, slide=0.1),
        c + 9: dict(yaw=0, lean=4, y=-0.5, z=-0.2, lift=20),
        c + 14: dict(yaw=-32, lean=-23, y=-0.85, z=0.6, arm=44, lift=0, slide=0.0),
        c + 19: dict(yaw=-16, lean=-4, y=-0.65, z=0.2, lift=8),
        c + 25: dict(yaw=-50, lean=-28, y=-1.0, z=0.7, arm=40, lift=-10, slide=-0.1, depth=2.8),
        h: dict(yaw=-56, lean=-22, side=-4, y=-0.85, z=0.7, arm=34, lift=-8, depth=2.6, on=1),
        h + 3: dict(yaw=-40, lean=18, side=0, y=-0.95, z=0.2, arm=46, lift=6),
        # over the shoulder: he ducks under his own haft
        k + 1: dict(yaw=-36, lean=2, y=-0.6, z=0.0, arm=50, lift=60, blade=-24, tilt=76, slide=0.25, on=0.85, depth=2.6),
        k + 4: dict(yaw=-48, lean=-18, y=-0.4, z=0.2, arm=30, lift=88, blade=-90, tilt=106, slide=0.45, on=0.5),
        k + 10: dict(yaw=-88, lean=-30, side=-8, y=-0.45, z=0.55, arm=10, lift=72, blade=-172, tilt=76, on=0.15, depth=3.0),
        k + 16: dict(yaw=-112, lean=-28, side=-6, y=-1.15, z=0.8, arm=6, lift=14, blade=-186, tilt=-8, on=0, slide=0.2),
        k + 22: dict(yaw=-108, lean=-22, side=-4, y=-1.1, z=0.75, arm=8, lift=2, blade=-184, tilt=-20, slide=0.2),
        free + 14: dict(yaw=-70, lean=4, side=0, y=-0.65, z=0.35, arm=34, lift=-10, blade=-128, tilt=36, slide=0.1),
        n - 8: STANCE,
        n: STANCE}, {0: EDGE, c: way(70, 10), h: way(70, 10), k + 22: way(180, -30), n - 8: EDGE, n: EDGE})
    wide, front = (1.05, 1.2, 0, -52), (-0.85, -1.6, 0, 6)
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), grip=1)
    d.key(3, right_foot=RIGHT, left_foot=LEFT)
    d.key(9, "inout", right_foot=wide)
    d.key(c - 5, left_foot=LEFT, right_foot=wide)
    d.key(c, "in", left_foot=front, right_foot=wide, head=(6, 0, 0))
    d.key(c + 25, head=(16, 0, 0))
    d.key(k, left_foot=front, right_foot=wide)
    d.key(k + 10, "inout", left_foot=(-0.95, -0.9, 0, -46), right_foot=(1.15, 1.25, 0, -110), head=(8, -24, 0))
    d.key(free + 6, left_foot=(-0.95, -0.9, 0, -46), right_foot=(1.15, 1.25, 0, -110), head=(6, -30, 0))
    d.key(n - 12, "inout", left_foot=LEFT)
    d.key(n - 4, "inout", right_foot=RIGHT, head=(0, 0, 0))
    end(d, n)


def boss(d):
    """leaps with the scythe over his head, plants the hook in her from above and hangs on it with both feet out, three
    hauls; then he rips it out and goes over backwards with it"""
    c, h, k, free, n = start(d)
    reap(d, {
        0: STANCE,
        10: dict(yaw=-48, lean=22, side=-4, x=0.1, y=-1.05, z=0.3, arm=14, lift=-14, blade=-150, tilt=20, slide=0.0, inn=0),
        16: dict(yaw=-56, lean=10, y=-0.5, z=0.2, arm=8, lift=30, blade=-160, tilt=44, slide=0.1),
        c - 8: dict(yaw=-60, lean=-22, side=-6, y=0.0, z=0.4, arm=4, lift=80, blade=-168, tilt=56, slide=0.35),
        c - 4: dict(yaw=-40, lean=-16, side=-8, z=0.2, arm=26, lift=88, blade=-130, tilt=92, on=0, depth=0),
        c - 2: dict(yaw=-6, lean=18, side=0, y=0.0, z=-0.4, arm=44, lift=50, blade=-20, tilt=40, slide=0.45, on=0.4, depth=3.3),
        c: dict(yaw=22, lean=38, y=-0.3, z=-0.8, arm=46, lift=-6, blade=-4, tilt=-30, slide=0.45, on=1, depth=3.3),
        c + 4: dict(yaw=-10, lean=-30, y=0.0, z=0.4, arm=46, lift=-18, slide=0.1),
        c + 11: dict(yaw=14, lean=8, y=-0.1, z=-0.2, lift=-22),
        c + 16: dict(yaw=-18, lean=-34, y=0.0, z=0.5, arm=44, lift=-12, slide=0.05),
        c + 21: dict(yaw=10, lean=4, y=-0.2, z=-0.1, lift=-20),
        c + 27: dict(yaw=-26, lean=-42, y=0.0, z=0.6, arm=42, lift=-8, slide=0.0),
        h: dict(yaw=-24, lean=-36, z=0.55, arm=42, lift=-10, depth=3.3, on=1),
        h + 2: dict(yaw=-18, lean=10, y=-0.4, z=0.1, lift=-18),
        k: dict(yaw=-28, lean=-8, y=0.0, arm=46, lift=40, blade=-16, tilt=30, slide=0.35, on=0.8, depth=2.8),
        k + 4: dict(yaw=-42, lean=-40, y=0.3, z=0.3, arm=20, lift=86, blade=-90, tilt=108, slide=0.55, on=0.15),
        k + 10: dict(yaw=-62, lean=-58, side=-8, y=0.2, z=0.3, arm=-6, lift=60, blade=-164, tilt=46, on=0),
        k + 18: dict(yaw=-70, lean=-20, side=-4, y=0.0, z=0.1, arm=4, lift=20, blade=-160, tilt=20, slide=0.3),
        free - 2: dict(yaw=-72, lean=28, side=-4, y=-1.2, z=0.2, arm=8, lift=-14, blade=-156, tilt=2, slide=0.2),
        free + 10: dict(yaw=-70, lean=22, y=-1.05, z=0.2, arm=12, lift=-10, blade=-152, tilt=10, slide=0.2),
        n - 14: dict(yaw=-48, lean=12, side=0, y=-0.65, z=0.15, arm=36, lift=-24, blade=-110, tilt=56, slide=0.2),
        n - 4: STANCE,
        n: STANCE}, {0: EDGE, c: way(60, -60), h: way(60, -60), free + 10: way(180, -30), n - 4: EDGE, n: EDGE})
    z = d.root(n).p[2]
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), grip=1, ride=0)
    d.foot("right", 0, 14, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 14, LEFT[0], LEFT[1], LEFT[3])
    d.key(14, ride=0)
    d.key(16, right_foot=(0.95, 0.7, 0.45, -40), left_foot=(-0.75, -0.9, 0.5, 6))
    d.key(20, "out", ride=1, right_foot=(0.6, 0.9, 0.2, 0), left_foot=(-0.55, -0.2, 0.9, 0))
    d.key(c - 6, "inout", ride=1, right_foot=(0.65, 1.0, 0.6, 0), left_foot=(-0.55, 0.5, 1.0, 0), head=(-4, 0, 0))
    d.key(c, "in", ride=1, right_foot=(0.7, 0.8, 0.5, 0), left_foot=(-0.6, -0.2, 0.3, 0), head=(12, 0, 0))
    # braced: the feet fly out ahead with every haul
    for f, out in ((c + 4, 1), (c + 11, 0), (c + 16, 1), (c + 21, 0), (c + 27, 1), (h, 1)):
        d.key(f, "inout", ride=1, right_foot=(0.7, -1.0 if out else -0.2, 0.45, 0), left_foot=(-0.65, -1.3 if out else -0.5, 0.75, 0),
              head=(14 if out else 4, 0, 0))
    d.key(k + 6, "out", ride=1, right_foot=(0.65, -0.9, 0.9, 0), left_foot=(-0.6, -0.4, 1.0, 0), head=(-8, 0, 0))
    d.key(free - 8, "inout", ride=1, right_foot=(0.9, 0.7, 0.2, -40), left_foot=(-0.8, -0.8, 0.3, 0), head=(6, 0, 0))
    d.key(free - 4, "in", ride=0, right_foot=(1.0, 0.8, 0.45, -40), left_foot=(-0.85, -1.2, 0.5, -10))
    d.foot("right", free - 2, n, RIGHT[0], z + RIGHT[1], RIGHT[3])
    d.foot("left", free - 2, n - 14, -0.85, z - 1.3, -10)
    d.foot("left", n - 5, n, LEFT[0], z + LEFT[1], LEFT[3])
    d.key(n - 9, left_foot=(-0.8, LEFT[1] - 0.2, 0.3, 0))
    d.key(n - 4, head=(0, 0, 0))
    end(d, n)


def giant(d):
    """runs up into the air at the open gate, sinks the hook past the heart, turns his back on it and hauls it over his
    shoulder like a sack, three times; the last one pulls the heart's light out with it"""
    c, h, k, free, n = start(d)
    reap(d, {
        0: STANCE,
        10: dict(yaw=-44, lean=24, side=-4, x=0.1, y=-1.05, z=0.3, arm=14, lift=-14, blade=-150, tilt=20, slide=0.0, inn=0),
        22: dict(yaw=-58, lean=-6, y=-0.3, z=0.2, arm=6, lift=50, blade=-160, tilt=50, slide=0.1),
        c - 6: dict(yaw=-60, lean=-28, side=-6, y=0.0, z=0.4, arm=2, lift=82, blade=-170, tilt=60, slide=0.4),
        c - 3: dict(yaw=-30, lean=-10, side=-6, z=0.0, arm=30, lift=84, blade=-100, tilt=96, on=0, depth=0),
        c: dict(yaw=24, lean=18, side=8, y=-0.2, z=-0.8, arm=44, lift=6, blade=-4, tilt=0, slide=0.55, on=1, depth=3.5),
        c + 4: dict(yaw=26, lean=20, side=6, y=-0.3, z=-0.7),
        # he hangs from the haft and swings under it, each swing back is a haul
        c + 11: dict(yaw=2, lean=-44, side=0, y=-0.7, z=0.3, arm=46, lift=22, slide=0.45, depth=3.5),
        c + 17: dict(yaw=12, lean=30, y=-0.9, z=-0.4, lift=40),
        c + 22: dict(yaw=-6, lean=-52, y=-0.8, z=0.4, lift=18),
        c + 27: dict(yaw=14, lean=34, y=-1.0, z=-0.5, lift=42),
        c + 31: dict(yaw=-12, lean=-60, y=-0.9, z=0.5, lift=16),
        h: dict(yaw=-16, lean=-66, side=-4, y=-1.0, z=0.6, arm=46, lift=14, depth=3.4, on=1),
        h + 3: dict(yaw=-20, lean=0, side=0, y=-0.3, z=0.1, arm=40, lift=34, on=1),
        k: dict(yaw=30, lean=-6, y=0.0, z=0.0, arm=44, lift=36, blade=-10, tilt=30, slide=0.35, on=0.9, depth=2.8),
        k + 4: dict(yaw=-40, lean=-36, y=0.3, z=0.3, arm=20, lift=84, blade=-90, tilt=106, slide=0.55, on=0.15),
        k + 11: dict(yaw=-62, lean=-48, side=-8, y=0.2, arm=-6, lift=60, blade=-164, tilt=46, on=0),
        k + 21: dict(yaw=-72, lean=-14, side=-4, y=0.0, z=0.1, arm=4, lift=20, blade=-160, tilt=20, slide=0.3),
        free - 2: dict(yaw=-72, lean=30, side=-4, y=-1.25, z=0.2, arm=8, lift=-14, blade=-156, tilt=2, slide=0.2),
        free + 10: dict(yaw=-70, lean=22, y=-1.05, z=0.2, arm=12, lift=-10, blade=-152, tilt=10, slide=0.2),
        n - 14: dict(yaw=-48, lean=12, side=0, y=-0.65, z=0.15, arm=36, lift=-24, blade=-110, tilt=56, slide=0.2),
        n - 4: STANCE,
        n: STANCE}, {0: EDGE, c: way(60, 20), c + 17: way(90, 0), h: way(90, 0), free + 10: way(180, -30), n - 4: EDGE, n: EDGE})
    z = d.root(n).p[2]
    d.key(0, right_foot=RIGHT, left_foot=LEFT, head=(0, 0, 0), grip=1, ride=0)
    d.foot("right", 0, 17, RIGHT[0], RIGHT[1], RIGHT[3])
    d.foot("left", 0, 17, LEFT[0], LEFT[1], LEFT[3])
    d.key(17, ride=0)
    d.key(19, right_foot=(0.95, 0.7, 0.45, -40), left_foot=(-0.75, -0.9, 0.5, 6))
    d.key(24, "out", ride=1, right_foot=(0.6, 0.9, 0.2, 0), left_foot=(-0.55, -0.6, 1.1, 0))
    d.key(c - 6, "inout", ride=1, right_foot=(0.65, 1.0, 0.6, 0), left_foot=(-0.55, 0.5, 1.0, 0), head=(-4, 0, 0))
    d.key(c, "in", ride=1, right_foot=(0.7, 0.9, 0.3, 0), left_foot=(-0.65, -0.7, 0.8, 0), head=(10, 0, 0))
    # the legs go on where the body stops
    for f, out in ((c + 11, 1), (c + 17, 0), (c + 22, 1), (c + 27, 0), (c + 31, 1), (h, 1)):
        d.key(f, "inout", ride=1, right_foot=(0.6, -1.4 if out else 0.9, 0.7 if out else 0.2, 0),
              left_foot=(-0.55, -1.0 if out else 1.1, 0.9 if out else 0.4, 0), head=(18 if out else -6, 0, 0))
    d.key(k + 6, "out", ride=1, right_foot=(0.65, -0.9, 0.9, 0), left_foot=(-0.6, -0.4, 1.0, 0), head=(-8, 0, 0))
    d.key(free - 10, "inout", ride=1, right_foot=(0.9, 0.7, 0.2, -40), left_foot=(-0.8, -0.8, 0.3, 0), head=(6, 0, 0))
    d.key(free - 4, "in", ride=0, right_foot=(1.0, 0.8, 0.45, -40), left_foot=(-0.85, -1.2, 0.5, -10))
    d.foot("right", free - 2, n, RIGHT[0], z + RIGHT[1], RIGHT[3])
    d.foot("left", free - 2, n - 14, -0.85, z - 1.3, -10)
    d.foot("left", n - 5, n, LEFT[0], z + LEFT[1], LEFT[3])
    d.key(n - 9, left_foot=(-0.8, LEFT[1] - 0.2, 0.3, 0))
    d.key(n - 4, head=(0, 0, 0))
    end(d, n)


def person(v, b):
    """Somebody on one knee: the hook takes him behind the ribs, three hauls drag him in on his knees, and the last one
    takes him over the noxling's head onto his back."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))
    knees, feet = ("right", "left"), ("right_foot", "left_foot")
    v.guard(0)
    v.key(c - 5, "inout", hips=(0.05, -1.35, 0.1, -20, -12, 4), head=(28, 0, 6))
    v.key(c, "linear", hips=(0.05, -1.35, 0.1, -22, -12, 4), **{x: KNEE[x] for x in knees + feet})
    dragged = lambda z: dict(right_foot=(0.6, z + 1.0, 0, -10), left_foot=(-0.6, z - 0.6, 0, 10))
    for f, z, x in ((c + 3, -0.6, 0.0), (c + 13, -1.3, -0.2), (c + 23, -2.0, -0.4)):
        # the hips come first, head and arms are left behind
        v.key(f, "out", hips=(x, -1.55, z, 26, -8, 4), head=(-30, 0, 8), left=l((-0.7, -0.2, 0.7), 0.2), right=r((0.8, -0.2, 0.6), (0.5, -0.3, 0.8)), **dragged(z))
        v.key(f + 6, "inout", hips=(x, -1.6, z - 0.15, -34, -8, -3), head=(24, 6, -6), left=l((-0.6, -0.7, -0.5), 0.1), right=r((0.7, -0.7, -0.4), (0.4, -0.5, -0.7)), **dragged(z - 0.15))
    v.key(h, "inout", hips=(-0.5, -1.45, -2.5, 20, -10, 2), head=(-24, 0, 6), **dragged(-2.5))
    v.key(k, "in", hips=(-1.0, -0.4, -3.6, -30, 10, 0), head=(-20, 0, 0), ride=0.6, right_foot=(0.6, -0.4, 0.3, 0), left_foot=(-0.6, -1.0, 0.2, 0))
    v.key(k + 4, "linear", ride=1, right=r((0.8, 0.6, -0.3), (0.5, 0.8, -0.2)), left=l((-0.8, 0.6, -0.3), 0.2))
    v.key(k + 8, "out", hips=(-1.4, 3.0, -5.6, -140, 20, 6), head=(20, 0, 0), right_foot=(0.6, 0.7, 0.5, 0), left_foot=(-0.6, 0.3, 0.9, 0))
    v.key(k + 13, "linear", hips=(-1.2, 2.4, -7.2, -225, 14, 4), right_foot=(0.6, 0.2, 0.8, 0), left_foot=(-0.6, 0.6, 0.5, 0))
    down = k + 19
    v.key(down, "in", **{**FLAT, "hips": (-1.1, -1.44, -8.4, -274, 6, 0), "ride": 1})
    v.key(down + 4, "out", hips=(-1.1, -1.1, -8.7, -282, 6, 3), head=(20, 14, 0))
    v.key(down + 9, "in", **{**FLAT, "hips": (-1.1, -1.44, -8.9, -274, 6, 0), "ride": 1})
    v.key(n, "inout", **{**FLAT, "hips": (-1.1, -1.44, -8.9, -274, 6, 0), "ride": 1})
