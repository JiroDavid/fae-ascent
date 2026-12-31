"""Felyn's claws against a boss that is down (the kit "claws" of docs/combat/FINISH_GUIDE.md).

    break ("Scratching Post"): flat on all fours, the rump wriggles, she leaps on to its chest with both paws, hangs there
    by the claws, drags it down with her weight while the hind legs rake, then tears both paws apart and flips off back.
    kill ("Nine Lives"): a higher leap, the right paw stays hooked while the left one shreds four times, both paws in, she
    rides it down to the ground, one great cross tear, flips off and stalks back while it falls.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_claws_finish.py            export (also --check, --film DIR, --only)

The stance is felyn_home.HOME. Seen from the attacker's root (-z ahead, x his right, floor at y -3)."""
import os
import sys
from math import radians

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import body6 as B
import rigmath as R
from felyn_home import ARMS, BODY, EDGE, EDGE_LEFT, HOME, REST
from heavy6 import least_roll, smooth, way
from pair6 import Cut
from rigmath import CF, add, mul, size, sub, unit

# fist to the point of the claws
TIP = 2.25
# anchor: where the right claws are in the body at contact, from the attacker's root. higher sizes: she lands higher up
SIZES = {
    "person": dict(high=0.0, drag=1.0),
    "big": dict(high=0.9, drag=0.8),
    "giant": dict(high=1.7, drag=0.45),
}
# right and left claws stand this far apart in the chest
APART = 1.15
STICK = ("on", "lon", "ax", "ay", "az", "depth", "spread")


def paws(c, rows):
    """felyn_home.Claws.rake with one thing more. on / lon 0..1: that paw is stuck in the body, its claws go in at the
    anchor (ax, ay, az; the left one `spread` to the left of it) `depth` studs, wherever the torso goes. The body is
    shifted after the right paw when the arm is too short or too long."""
    names = BODY + ARMS + STICK
    tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in names}
    at = lambda n, f: smooth(tracks[n], f) if tracks[n] else 0
    frames = range(min(rows), max(rows) + 1)
    paths = {"": [], "l": []}
    hips, torsos, c.short = {}, {}, getattr(c, "short", [])
    for f in frames:
        v = {n: at(n, f) for n in names}
        turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
        x, y, z = (a * 57.29577951 for a in R.to_euler(turn))
        y += 360 * round((v["yaw"] - y) / 360)
        weight = (v["x"], v["y"], v["z"])
        torso = R.motion((*weight, x, y, z))
        for l, s, side in (("", "r", 1.5), ("l", "l", -1.5)):
            on = v[l + "on"]
            joint = torso.point((side, B.SHOULDER, 0))
            aim = way(v["yaw"] + v[s + "a"] + v[s + "b"], v[s + "l"] + v[s + "u"])
            fist = add(joint, mul(way(v["yaw"] + v[s + "a"], v[s + "l"]), B.REACH + v[s + "s"]))
            if on > 0.001:
                goal = (v["ax"] - (v["spread"] if l else 0), v["ay"], v["az"])
                to = unit(sub(goal, joint))
                held = sub(goal, mul(to, TIP - v["depth"]))
                far = size(sub(held, joint))
                fit = max(B.REACH + B.SLIDE[0] + 0.03, min(B.REACH + B.SLIDE[1] - 0.03, far))
                if not l:
                    # the claws do not come out because the arm is short: the body goes with them
                    by = mul(to, (size(sub(goal, joint)) - (TIP - v["depth"]) - fit) * on)
                    weight, torso = add(weight, by), torso.at(add(torso.p, by))
                    joint = torso.point((side, B.SHOULDER, 0))
                    to = unit(sub(goal, joint))
                    held = sub(goal, mul(to, TIP - v["depth"]))
                    c.short.append((f, size(by)))
                else:
                    held = add(joint, mul(unit(sub(held, joint)), fit))
                    to = unit(sub(goal, held))
                aim = unit(add(mul(aim, 1 - on), mul(to, on)))
                fist = add(mul(fist, 1 - on), mul(held, on))
            paths[l].append((f, aim, fist))
        hips[f] = (*weight, x, y, z)
        torsos[f] = torso
    for l, hand, edge in (("", "right", EDGE), ("l", "left", EDGE_LEFT)):
        path = paths[l]
        go = [sub(path[min(i + 1, len(path) - 1)][1], path[max(i - 1, 0)][1]) for i in range(len(path))]
        first = frames[0]
        found = least_roll([(f, a, g) for (f, a, _), g in zip(path, go)], {first: edge, frames[-1]: edge}, edge)
        for (f, aim, fist), y in zip(path, found):
            c.key(f, "linear", **{hand: torsos[f].inv() * R.grasp(fist, aim, y)})
    for f in frames:
        c.key(f, "linear", hips=hips[f])
    c.depth = [(f, at("depth", f)) for f in frames]
    return c


def row(**more):
    """Both paws, the right one as given and the left one mirrored unless said."""
    base = dict(on=0, lon=0)
    base.update(more)
    return base


def both(a, l, s=0.3, b=0, u=0, **more):
    return dict(ra=a, rl=l, rs=s, rb=b, ru=u, la=-a, ll=l, ls=s, lb=-b, lu=u, **more)


STAND = {**REST, "on": 0, "lon": 0}

# feet of the hind legs in the air, in the space of the torso
TRAIL = dict(right_foot=(0.6, 0.85, 0.35, -8), left_foot=(-0.55, 0.55, 0.55, 8))
BRACE = dict(right_foot=(0.95, -1.5, 1.35, -14), left_foot=(-0.95, -1.35, 1.4, 14))
KICKR = dict(right_foot=(0.7, -2.1, 2.0, 0), left_foot=(-1.05, -0.35, 0.6, 20))
KICKL = dict(right_foot=(1.05, -0.35, 0.6, -20), left_foot=(-0.7, -2.1, 2.0, 0))
TUCK = dict(right_foot=(0.8, -0.3, 1.1, -10), left_foot=(-0.8, -0.3, 1.1, 10))
PUSH = dict(right_foot=(0.7, -2.0, 1.6, 0), left_foot=(-0.7, -1.95, 1.65, 0))

def hind(c, frame, pose, ease="inout"):
    c.key(frame, ease, ride=1, **pose)


def floor(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def pounce(c, contact, wriggles, leap):
    """The rows up to just before the blow: skip in low, slam on to all fours, wriggle, leap."""
    plant = 17
    rows = {
        0: STAND,
        6: row(**both(30, -20, 0.2, u=15), yaw=-6, lean=34, side=0, x=0, y=-0.7, z=-0.2),
        # the front paws slap the floor
        plant: row(**both(14, -48, 0.4, u=42), yaw=0, lean=50, side=0, x=0, y=-1.08, z=0.9),
    }
    for i, (f, x) in enumerate(wriggles):
        sign = 1 if i % 2 == 0 else -1
        rows[f] = row(**both(18, -46, 0.35, u=42), yaw=9 * sign, lean=54, side=5 * sign, x=0.2 * sign, y=-1.12, z=1.1 + 0.1 * i)
    rows[leap - 3] = row(**both(24, -52, 0.2, u=48), yaw=0, lean=54, side=0, x=0, y=-1.2, z=1.5)
    # up: the paws thrown back and wide, claws to the sky
    rows[leap + 2] = row(**both(-52, -12, 0.55, u=30), lean=24, y=-0.2, z=0.1, x=0)
    rows[contact - 3] = row(**both(-48, 56, 0.7, b=24, u=6), lean=-10, y=0.35, z=-1.1, yaw=0, side=0)
    floor(c, 0, HOME["right_foot"], HOME["left_foot"])
    floor(c, 7, (0.95, 0.5, 0.5, -20), (-0.8, -0.8, 0.7, 0), "out")
    floor(c, c.beats["meet"] - 1, (1.0, 1.7, 0.25, -35), (-0.8, 0.2, 0.4, 6))
    floor(c, plant, (1.05, 2.0, 0, -30), (-0.95, 0.9, 0, 24), "in")
    floor(c, leap - 1, (1.05, 2.0, 0, -30), (-0.95, 0.9, 0, 24))
    hind(c, leap + 4, TRAIL, "out")
    hind(c, contact - 4, TRAIL)
    hind(c, contact, BRACE, "in")
    c.event(2, "dash")
    c.event(plant, "plant")
    return rows


def camera(c, size_, *more, turn=1):
    """Low, from her right. One cut at the blow to a nearer place, then out again for the flip."""
    b, high = c.beats, SIZES[size_]["high"]
    c.lens(0, (11.0, -0.9, 2.4), (0, -0.8, -3.0))
    c.lens(b["contact"] - 9, (10.4, -1.5, 1.0), (0, -0.6 + high * 0.3, -3.4))
    c.lens(b["contact"] - 1, (9.8, -1.5, 0.6), (0, -0.1 + high * 0.6, -3.8))
    c.lens(b["contact"], (7.8 * turn, -1.2 + high * 0.2, -0.2), (0, 0.2 + high * 0.8, -3.9), cut=True)
    for f, at, look in more or ((b["hold"] - 6, (7.0 * turn, -1.3 + high * 0.2, -0.8), (0, 0.0 + high * 0.8, -3.9)),):
        c.lens(f, at, look)
    c.lens(b["cut"] + 5, (10.4 * turn, -0.9, 1.0), (0, 0.0 + high * 0.4, -2.8))
    c.lens(b["free"], (11.2 * turn, -1.0, 1.8), (0, -0.7, -2.4))
    c.lens(b["length"], (11.0 * turn, -0.6, 2.8), (0, -0.6, -2.6))


def flip_off(c, rows, cut, free, high):
    """Kicks off the chest, turns over backwards once and lands on all fours, then rises into the stance."""
    n = c.beats["length"]
    land = dict(on=0, lon=0, **both(14, -46, 0.4, u=40))
    rows[cut + 4] = row(**both(-86, -6, 0.65, u=-14), lean=-58, y=0.45 + high * 0.6, z=0.0, yaw=0, side=0, x=0)
    rows[cut + 9] = row(**both(-40, 30, 0.5), lean=-165, y=0.75 + high * 0.5, z=0.55)
    rows[cut + 14] = row(**both(-10, -10, 0.4), lean=-265, y=0.2 + high * 0.2, z=0.9)
    rows[free - 1] = row(**{**land, "lean": -310}, y=-1.0, z=0.8, yaw=0, side=0, x=0)
    rows[free + 3] = row(**{**land, "lean": -308}, y=-1.2, z=0.8)
    rows[free + 12] = row(**both(8, -40, 0.4, u=30), lean=-318, y=-1.05, z=0.55, yaw=-14, side=4)
    rows[n - 7] = {**STAND, "lean": REST["lean"] - 360}
    rows[n] = {**STAND, "lean": REST["lean"] - 360}
    hind(c, cut - 1, PUSH, "out")
    hind(c, cut + 4, PUSH)
    hind(c, cut + 10, TUCK)
    hind(c, free - 5, TUCK)
    c.key(free - 1, "in", ride=0, right_foot=(1.1, 1.9, 0, -30), left_foot=(-0.9, 0.1, 0, 24))
    floor(c, free + 8, (1.05, 1.5, 0, -30), (-0.9, 0.1, 0, 24))
    floor(c, free + 14, (1.0, 1.2, 0.45, -36), (-0.9, 0.1, 0, 24))
    floor(c, free + 19, HOME["right_foot"], (-0.9, 0.1, 0, 24))
    floor(c, n - 9, HOME["right_foot"], (-0.9, 0.1, 0, 24))
    floor(c, n - 2, HOME["right_foot"], HOME["left_foot"], "inout")


def finish(c, rows):
    n = c.beats["length"]
    c.guard(0)
    rows = dict(rows)
    anchor = {k: v for k, v in c.anchor.items()}
    for f, a in anchor.items():
        rows.setdefault(f, {}).update(dict(zip(("ax", "ay", "az", "depth", "spread"), a)))
    paws(c, rows)
    c.mark("recover", n - 10)
    c.guard(n)
    c.events.sort()
    return c


def breaking(size_):
    s = SIZES[size_]
    high, drag = s["high"], s["drag"]
    c = Cut("claws", "break", size_, "claws", HOME, TIP, dict(meet=12, contact=38, hold=92, cut=97, free=119, length=146),
            parts=(0.4, 0.6))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    rows = pounce(c, k, ((21, 0), (24, 0), (27, 0)), 29)
    top = 1.0 + high
    stuck = dict(on=1, lon=1)
    rows.update({
        # both paws in, she hangs on it
        k: row(**both(8, 4, 0.45, u=-8), **stuck, lean=30, y=0.3 + high, z=-1.9, yaw=0, side=0, x=0),
        k + 4: row(**both(8, 16, 0.3), **stuck, lean=40, y=-0.05 + high, z=-1.85),
        k + 9: row(**stuck, lean=26, y=-0.15 + high, z=-1.7),
        # her weight comes on to the claws and drags it down, the hind legs rake
        k + 17: row(**stuck, lean=-30, side=10, yaw=16, y=0.1 + high - 0.2 * drag, z=-1.1, x=0.1),
        k + 23: row(**stuck, lean=-14, side=-10, yaw=-16, y=0.05 + high - 0.3 * drag, z=-1.25, x=-0.1),
        k + 29: row(**stuck, lean=-34, side=10, yaw=16, y=0.0 + high - 0.35 * drag, z=-1.1, x=0.1),
        k + 35: row(**stuck, lean=-16, side=-6, yaw=-8, y=-0.05 + high - 0.4 * drag, z=-1.25, x=0),
        # curls in close, then heaves back with straight arms: everything wound up for the tear
        k + 42: row(**stuck, lean=44, side=0, yaw=0, y=-0.1 + high - 0.4 * drag, z=-1.95),
        out - 4: row(**stuck, lean=-24, y=-0.1 + high - 0.3 * drag, z=-1.0),
        out: row(**stuck, lean=-28, y=-0.1 + high - 0.3 * drag, z=-0.95),
        # the cross tear: both paws rip outward and down
        out + 3: row(**both(-20, -10, 0.7, b=-18, u=-10), lean=4, y=0.0 + high - 0.2 * drag, z=-1.15),
        cut: row(**both(-80, -30, 0.7, b=-20, u=-6), lean=-22, y=0.15 + high - 0.2 * drag, z=-0.8),
    })
    flip_off(c, rows, cut, b["free"], high)
    w = (0.55, 0.9 + high, -4.1)
    low = 0.6 * drag
    c.anchor = {f: (w[0] + x, w[1] + y, w[2] + z, depth, spread) for f, (x, y, z, depth, spread) in {
        0: (0, 0, 0, 0.0, APART), k - 2: (0, 0, 0, 0.3, APART), k: (0, 0, 0, 1.0, APART), k + 4: (0, -0.05, -0.1, 1.35, APART),
        k + 9: (0, -0.15, -0.1, 1.45, APART), k + 17: (0.05, -0.7 * low, 0, 1.4, APART), k + 23: (-0.05, -0.95 * low, 0.05, 1.4, APART),
        k + 29: (0.05, -1.15 * low, 0.05, 1.4, APART), k + 35: (0, -1.3 * low, 0.1, 1.4, APART), k + 42: (0, -1.35 * low, -0.1, 1.6, 1.1),
        out - 4: (0.15, -0.95 * low, 0.45, 1.1, 1.45), out: (0.2, -0.95 * low, 0.5, 1.0, 1.55), b["length"]: (0.2, -0.95 * low, 0.5, 0.0, 1.55),
    }.items()}
    finish(c, rows)

    # the hind legs: bicycle kicks into its belly
    hind(c, k + 8, BRACE)
    for f, pose in ((k + 14, KICKR), (k + 19, KICKL), (k + 24, KICKR), (k + 29, KICKL), (k + 34, KICKR)):
        hind(c, f, pose, "out")
    hind(c, k + 42, BRACE)
    hind(c, out - 4, PUSH)
    c.key(0, head=(0, 0, 0))
    c.key(17, head=(34, 0, 0))
    c.key(28, head=(38, 0, 0))
    c.key(k, head=(-6, 0, 0))
    c.key(k + 17, head=(16, -14, 8))
    c.key(k + 29, head=(16, 14, -8))
    c.key(k + 42, head=(-18, 0, 0))
    c.key(out, head=(26, 0, 0))
    c.key(cut + 4, head=(30, 0, 0))
    c.key(b["free"] + 4, head=(34, 0, 0))
    c.key(b["length"], head=(0, 0, 0))
    c.event(k, "contact")
    for f, what in ((k + 9, "sink"), (k + 15, "rake"), (k + 25, "rake"), (k + 35, "rake"), (k + 45, "haul"), (out, "rip"),
                    (cut + 24, "stagger")):
        c.event(f, what)
    c.events.sort()

    c.held(k, lean=0)
    c.held(k + 3, lean=-12, head=20, chest=12)
    c.held(k + 9, lean=-6, head=8, chest=6)
    c.held(k + 17, lean=10 * drag, roll=7 * drag, head=-24, chest=-8)
    c.held(k + 23, lean=13 * drag, roll=-7 * drag, head=-18, chest=-4)
    c.held(k + 29, lean=15 * drag, roll=7 * drag, head=-26, chest=-10)
    c.held(k + 35, lean=17 * drag, roll=-3, head=-30, chest=-12)
    c.held(k + 42, lean=14 * drag, head=-20, chest=-6)
    c.held(out - 4, lean=2, head=30, chest=16)
    c.held(out, lean=0, head=34, chest=18)
    # torn open: it snaps upright, throws its head and reels back
    c.freed(out + 5, at=(0, 0.5 * drag, 0.8), lean=-24 * drag, head=34, chest=20)
    c.freed(cut + 8, at=(0.3, 0.4 * drag, 2.0 * drag), lean=-32 * drag, roll=9 * drag, head=-34, chest=-18, home=0.8)
    c.freed(cut + 17, at=(-0.35, 0, 2.6 * drag), lean=10 * drag, roll=-8 * drag, head=20, chest=10, home=1)
    c.freed(cut + 29, at=(0.3, 0.25, 2.8 * drag), lean=-12 * drag, roll=6 * drag, head=-18, chest=-8, home=1)
    c.freed(b["length"], at=(0, 0, 1.5 * drag), lean=-26 * drag, head=-10, home=1)
    camera(c, size_, (k + 20, (7.2, -1.2 + high * 0.2, -0.6), (0, 0.0 + high * 0.6, -3.9)),
           (out - 6, (6.8, -1.6 + high * 0.2, -0.4), (0, 0.1 + high * 0.6, -3.7)))
    return c


def killing(size_):
    s = SIZES[size_]
    high, drag = s["high"] + 0.15, s["drag"]
    c = Cut("claws", "kill", size_, "claws", HOME, TIP, dict(meet=12, contact=42, hold=132, cut=137, free=161, length=190))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    rows = pounce(c, k, ((21, 0), (24, 0), (27, 0), (30, 0)), 33)
    stuck = dict(on=1, lon=1)
    top = 0.3 + high
    rows.update({
        k: row(**both(8, 4, 0.45, u=-8), **stuck, lean=28, y=top, z=-1.9, yaw=0, side=0, x=0),
        k + 4: row(**both(8, 16, 0.3), **stuck, lean=40, y=top - 0.35, z=-1.85),
        k + 8: row(**stuck, lean=24, y=top - 0.45, z=-1.7),
    })
    # the right paw stays hooked, the left one shreds: back and high, then across, four times, faster and faster
    hits = (k + 18, k + 27, k + 35, k + 42)
    wind = (k + 12, k + 23, k + 31, k + 39)
    for i, (w, h) in enumerate(zip(wind, hits)):
        up, over = ((70, 34), (24, 82), (84, 36), (36, 88))[i]
        rows[w] = dict(on=1, lon=0, la=up, ll=over, ls=0.7, lb=20, lu=20, yaw=40, side=-12, lean=-10, y=top - 0.2, z=-1.35, x=0.1)
        rows[h] = dict(on=1, lon=0, la=-34, ll=-48 if i % 2 == 0 else -14, ls=0.7, lb=-30, lu=-20, yaw=-24, side=12, lean=36,
                       y=top - 0.55, z=-1.75, x=-0.05)
    rows.update({
        # both in again, deeper
        k + 46: dict(la=60, ll=50, ls=0.6, lb=10, lu=10, yaw=16, lean=0, side=-6, on=1, lon=0),
        k + 50: row(**both(6, 6, 0.4, u=-6), **stuck, yaw=0, lean=38, side=0, x=0, y=top - 0.4, z=-1.95),
        # she throws her weight back and it comes down with her
        k + 58: row(**stuck, lean=2, y=top - 0.4 - 0.2 * drag, z=-1.3),
        k + 64: row(**stuck, lean=-20, y=top - 0.5 - 0.4 * drag, z=-1.0),
        # down on top of it, boots on the floor
        k + 72: row(**stuck, lean=40, y=-0.55 + 0.6 * high - 0.1 * drag, z=-1.5),
        k + 76: row(**stuck, lean=46, y=-0.75 + 0.6 * high - 0.1 * drag, z=-1.6),
        # the head comes up over it, slowly
        out - 8: row(**stuck, lean=22, y=-0.5 + 0.6 * high - 0.1 * drag, z=-1.4),
        out - 2: row(**stuck, lean=48, y=-0.75 + 0.6 * high - 0.1 * drag, z=-1.65),
        out: row(**stuck, lean=50, y=-0.78 + 0.6 * high - 0.1 * drag, z=-1.65),
        out + 3: row(**both(-30, 30, 0.7, b=-20, u=14), lean=6, y=-0.3 + 0.6 * high, z=-1.2),
        cut: row(**both(-88, 46, 0.7, b=-10, u=14), lean=-24, y=0.05 + 0.6 * high, z=-0.85),
    })
    flip_off(c, rows, cut, b["free"], s["high"])
    w = (0.55, 0.9 + high, -4.1)
    low = drag
    points = {
        0: (0, 0, 0, 0.0, APART), k - 2: (0, 0, 0, 0.3, APART), k: (0, 0, 0, 1.0, APART), k + 4: (0, -0.05, -0.1, 1.35, APART),
        k + 8: (0, -0.15, -0.1, 1.45, APART), k + 50: (0, -0.25, -0.15, 1.6, APART),
        k + 58: (0.05, -0.45 * low - 0.15, 0.25, 1.35, APART), k + 64: (0.05, -0.75 * low - 0.2, 0.45, 1.2, APART),
        k + 72: (0, -1.1 * low - 0.3, 0.1, 1.55, APART), k + 76: (0, -1.2 * low - 0.3, 0.05, 1.7, APART),
        out - 8: (0, -1.05 * low - 0.3, 0.1, 1.45, 1.2), out - 2: (0, -1.15 * low - 0.3, 0.05, 1.75, 1.1),
        out: (0, -1.15 * low - 0.3, 0.05, 1.75, 1.1), b["length"]: (0, -1.15 * low - 0.3, 0.05, 0.0, 1.1),
    }
    # each shred tugs the hooked paw
    for i, h in enumerate(hits):
        points[h] = (0.08, -0.2 - 0.04 * i, 0.12, 1.4, APART)
        points[h + 3] = (-0.04, -0.2 - 0.04 * i, -0.1, 1.55, APART)
    c.anchor = {f: (w[0] + x, w[1] + y, w[2] + z, depth, spread) for f, (x, y, z, depth, spread) in points.items()}
    finish(c, rows)

    hind(c, k + 8, BRACE)
    for f, pose in ((hits[0], KICKR), (hits[0] + 5, BRACE), (hits[1], KICKL), (hits[1] + 4, BRACE), (hits[2], KICKR),
                    (hits[3], KICKL), (k + 50, BRACE), (k + 60, PUSH)):
        hind(c, f, pose, "out")
    hind(c, k + 64, PUSH)
    c.key(k + 72, "in", ride=0, right_foot=(1.3, -0.2, 0, -30), left_foot=(-1.3, -0.45, 0, 30))
    floor(c, out - 4, (1.3, -0.2, 0, -30), (-1.3, -0.45, 0, 30))
    hind(c, out, PUSH)
    c.key(0, head=(0, 0, 0))
    c.key(17, head=(34, 0, 0))
    c.key(30, head=(38, 0, 0))
    c.key(k, head=(-6, 0, 0))
    for w_, h in zip(wind, hits):
        c.key(w_, head=(10, 18, -6))
        c.key(h, head=(-6, -20, 8))
    c.key(k + 50, head=(-14, 0, 0))
    c.key(k + 76, head=(-6, 0, 0))
    c.key(out - 8, head=(40, 0, 0))
    c.key(out - 2, head=(-4, 0, 0))
    c.key(cut, head=(42, 0, 0))
    c.key(cut + 6, head=(30, 0, 0))
    c.key(b["free"] + 4, head=(34, 0, 0))
    c.key(b["length"], head=(0, 0, 0))
    c.event(k, "contact")
    for f, what in ((k + 8, "sink"), *((h, "rake") for h in hits), (k + 56, "haul"), (k + 73, "slam"), (out, "rip"),
                    (cut + 30, "fall")):
        c.event(f, what)
    c.events.sort()

    c.held(k, lean=0)
    c.held(k + 3, lean=-12, head=22, chest=12)
    c.held(k + 9, lean=-4, head=6, chest=6)
    for i, (w_, h) in enumerate(zip(wind, hits)):
        c.held(h - 2, lean=2 + i, yaw=2, head=-6, chest=0)
        c.held(h + 2, lean=-7 + i, yaw=-9 * drag, roll=(7 if i % 2 else -7) * drag, head=24, chest=14)
    c.held(k + 50, lean=8, head=-14, chest=-4)
    c.held(k + 64, lean=26 * drag, head=30, chest=12)
    c.held(k + 73, lean=34 * drag, head=-30, chest=-16)
    c.held(k + 77, lean=28 * drag, head=14, chest=6)
    c.held(k + 83, lean=33 * drag, head=-16, chest=-10)
    c.held(out - 8, lean=30 * drag, head=10, chest=4)
    c.held(out, lean=31 * drag, head=-12, chest=-8)
    c.freed(out + 4, at=(0, 0.4, 0.4), lean=-6 * drag, head=36, chest=20)
    c.freed(cut + 5, at=(0, 0.6, 0.8), lean=-24 * drag, head=38, chest=22)
    c.freed(cut + 18, at=(0, 0.55, 0.9), lean=-26 * drag, head=-20, chest=-8)
    c.freed(cut + 30, at=(0, -0.5 - 1.6 * (1 - drag), 0.5), lean=20, head=-24, chest=-14, home=1)
    c.freed(cut + 35, at=(0, -0.2 - 1.6 * (1 - drag), 0.5), lean=14, head=-12, chest=-8, home=1)
    c.freed(b["length"], at=(0, -0.3 - 1.4 * (1 - drag), 0.3), lean=10, head=-28, chest=-14, home=1)
    camera(c, size_, (k + 30, (-7.6, -0.6 + high * 0.2, 0.4), (0, 0.1 + high * 0.6, -3.9)),
           (k + 58, (-8.8, -1.2 + high * 0.2, 0.2), (0, 0.0 + high * 0.4, -3.6)),
           (k + 76, (-8.0, 0.4, -0.2), (0, -0.8, -3.8)), (out - 4, (-7.2, -0.4, -0.8), (0, -0.8, -3.8)), turn=-1)
    return c


VERSIONS = {"break": breaking, "kill": killing}

if __name__ == "__main__":
    import finish6
    sys.modules["claws"] = sys.modules[__name__]
    plain = finish6.write
    finish6.write = lambda path, text: plain(path, [t.replace("finish_kits/claws.py", "races6/night_claws_finish.py")
                                                     .replace("finish6.py --kit claws", "races6/night_claws_finish.py") for t in text])
    finish6.main([*sys.argv[1:], "--kit", "claws"])
