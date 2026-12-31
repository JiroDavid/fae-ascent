"""Felyn's claws against a boss that is down (the kit "claws" of docs/combat/FINISH_GUIDE.md).

    break ("Scratching Post"): flat on all fours, the rump wriggles, she leaps on to its chest with straight arms in a V,
    drags it over by the claws while the free paw rakes three times (left, right, left), curls with her arms crossed, flings both flat and wide, flips off backwards.
    kill ("Nine Lives"): a higher leap, the left paw stays hooked while the right one shreds four times, both paws in, she
    bows it to the ground and slams it, the cross tear, a twisting flip, lands with her back to it while it falls flat.

    cd art/combat/r6
    /mnt/e/tools/fae-py/bin/python3 -B races6/night_claws_finish.py            export (also --check, --film DIR, --only)

The stance is night_claws.HOME. Seen from the attacker's root (-z ahead, x his right, floor at y -3)."""
import os
import sys
from math import cos, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]
import body6 as B
import rigmath as R
from felyn_home import ARMS, BODY
from night_claws import HOME, READY
from heavy6 import least_roll, smooth, way
from pair6 import Cut
from rigmath import CF, add, mul, size, sub, unit

# fist to the point of the claws
TIP = 2.25
# anchor: where the right claws are in the body at contact, from the attacker's root. higher sizes: she lands higher up
SIZES = {
    "person": dict(high=0.0, drag=1.0),
    "big": dict(high=0.9, drag=0.8),
    "giant": dict(high=4.0, drag=0.45),
}
# right and left claws stand this far apart in the chest
APART = 1.15
STICK = ("on", "lon", "ax", "ay", "az", "depth", "spread", "drop")


def paws(c, rows):
    """felyn_home.Claws.rake with one thing more. on / lon 0..1: that paw is stuck in the body, its claws go in at the
    anchor (ax, ay, az; the left one `spread` to the left of it and `drop` under it) `depth` studs, wherever the torso
    goes. The body is shifted after the right paw, or after the left one while the right is out, when the arm is too short
    or too long. The boss goes where the anchor goes, whichever paw is in."""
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
        goals = {"": (v["ax"], v["ay"], v["az"]), "l": (v["ax"] - v["spread"], v["ay"] - v["drop"], v["az"])}
        pull = {"": (0, 0, 0), "l": (0, 0, 0)}
        for l, side in (("", 1.5), ("l", -1.5)):
            on = v[l + "on"]
            if on > 0.001:
                # the claws do not come out because the arm is short: the body goes with them
                joint = torso.point((side, B.SHOULDER, 0))
                far = size(sub(goals[l], joint)) - (TIP - v["depth"])
                fit = max(B.REACH + B.SLIDE[0] + 0.03, min(B.REACH + B.SLIDE[1] - 0.03, far))
                pull[l] = mul(unit(sub(goals[l], joint)), (far - fit) * on)
        by = add(pull[""], mul(pull["l"], 1 - min(1, max(0, v["on"]))))
        weight, torso = add(weight, by), torso.at(add(torso.p, by))
        c.short.append((f, size(by)))
        for l, s, side in (("", "r", 1.5), ("l", "l", -1.5)):
            on = v[l + "on"]
            joint = torso.point((side, B.SHOULDER, 0))
            aim = way(v["yaw"] + v[s + "a"] + v[s + "b"], v[s + "l"] + v[s + "u"])
            fist = add(joint, mul(way(v["yaw"] + v[s + "a"], v[s + "l"]), B.REACH + v[s + "s"]))
            if on > 0.001:
                goal = goals[l]
                to = unit(sub(goal, joint))
                held = sub(goal, mul(to, TIP - v["depth"]))
                far = size(sub(held, joint))
                fit = max(B.REACH + B.SLIDE[0] + 0.03, min(B.REACH + B.SLIDE[1] - 0.03, far))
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
    c.point = lambda f: (at("ax", f), at("ay", f), at("az", f))
    return c


def row(**more):
    """Both paws, the right one as given and the left one mirrored unless said."""
    base = dict(on=0, lon=0)
    base.update(more)
    return base


def both(a, l, s=0.3, b=0, u=0, **more):
    return dict(ra=a, rl=l, rs=s, rb=b, ru=u, la=-a, ll=l, ls=s, lb=-b, lu=u, **more)


# the stance of night_claws.py in the fields of a row: the claws lie along the arms
REST = {n: READY[n] for n in BODY}
for s_, (a_, l_, out_) in (("r", READY["r"]), ("l", READY["l"])):
    REST.update({s_ + "a": a_, s_ + "l": l_, s_ + "s": out_, s_ + "b": 0, s_ + "u": 0})
STAND = {**REST, "on": 0, "lon": 0}
EDGE, EDGE_LEFT = ((R.motion(HOME["hips"]) * HOME[n]).y for n in ("right", "left"))

# feet of the hind legs in the air, in the space of the torso
TRAIL = dict(right_foot=(0.6, 0.85, 0.35, -8), left_foot=(-0.55, 0.55, 0.55, 8))
BRACE = dict(right_foot=(0.95, -1.5, 1.35, -14), left_foot=(-0.95, -1.35, 1.4, 14))
TUCK = dict(right_foot=(0.8, -0.3, 1.1, -10), left_foot=(-0.8, -0.3, 1.1, 10))
PUSH = dict(right_foot=(0.7, -2.0, 1.6, 0), left_foot=(-0.7, -1.95, 1.65, 0))

def hind(c, frame, pose, ease="inout"):
    c.key(frame, ease, ride=1, **pose)


def floor(c, frame, right, left, ease=None):
    c.key(frame, ease, right_foot=right, left_foot=left)


def pounce(c, contact, wriggles, leap, high):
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
    rows[leap + 2] = row(**both(-52, -12, 0.55, u=30), lean=24, y=-0.2 + high * 0.4, z=0.1, x=0)
    rows[contact - 3] = row(**both(-48, 56, 0.7, b=24, u=6), lean=-10, y=0.35 + high, z=-1.1, yaw=0, side=0)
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


def camera(c, size_, way_):
    """In from her right. A cut at the blow to side-on (way_ 1: her right), so that both arms, the claws and the hind legs are in profile. Behind her for the cross tear, so that both
    claws are seen wide, then side-on again for the landing."""
    b, high = c.beats, SIZES[size_]["high"]
    drop = 0.0 if size_ == "person" else 0.5
    up = drop + high * 0.25
    c.lens(0, (11.0, -0.9, 2.4), (0, -0.8, -3.0))
    c.lens(b["contact"] - 9, (10.4, -1.2, 0.6), (0, -0.6 + high * 0.4, -3.2))
    c.lens(b["contact"] - 1, (9.8, -0.8, -0.6), (0, -0.2 + high * 0.6, -3.2))
    side = (9.4 * way_, 0.6 + up, -2.4)
    near = (9.6 * way_, 0.8 + up, -1.8)
    if size_ == "giant":
        # the golem's own arm stands before her from the side: from higher up and behind her shoulder
        side = near = (7.0 * way_, 6.0, 0.5)
    c.lens(b["contact"], side, (0, -0.2 + high * 0.75, -2.8), cut=True)
    c.lens(b["contact"] + 16, side, (0, -0.3 + high * 0.75, -2.6))
    c.lens(b["hold"] - 14, near, (0, -0.5 + high * 0.65, -2.2))
    back = (5.6 * way_, 2.4 + up, 5.0)
    c.lens(b["hold"] - 1, back, (0, -0.3 + high * 0.6, -2.0))
    c.lens(b["cut"] + 9, back, (0, -0.1 + high * 0.6, -1.8))
    c.lens(b["free"], (11.2 * way_, -0.4 + drop, -0.4), (0, -0.9, -2.4))
    c.lens(b["length"], (12.0 * way_, -0.2 + drop, 0.0), (0, -1.0, -2.8))


def flip_off(c, rows, cut, free, high, turn=0):
    """Holds the cross tear with the arms flung wide, kicks off, turns over backwards once and lands on all fours, then
    rises into the stance. turn: she twists in the air and lands with her back to it."""
    n = c.beats["length"]
    land = dict(on=0, lon=0, **both(14, -46, 0.4, u=40))
    wide = dict(on=0, lon=0, **both(-96, 2, 0.7))
    rows[cut + 2] = row(**wide, lean=-24, y=0.15 + high * 0.6, z=-0.5, yaw=0, side=0, x=0)
    rows[cut + 9] = row(**wide, lean=-30, y=0.2 + high * 0.6, z=-0.4, yaw=0, side=0, x=0)
    rows[cut + 13] = row(**both(-70, 20, 0.6), lean=-110, y=0.75 + high * 0.55, z=0.3, yaw=turn * 0.2)
    rows[cut + 17] = row(**both(-20, -10, 0.4), lean=-240, y=0.7 + high * 0.35, z=0.8, yaw=turn * 0.6)
    rows[free - 1] = row(**{**land, "lean": -310}, y=-0.9, z=0.8, yaw=turn, side=0, x=0)
    rows[free + 3] = row(**{**land, "lean": -308}, y=-1.08, z=0.8, yaw=turn)
    rows[free + 10] = row(**both(8, -40, 0.4, u=30), lean=-322, y=-1.0, z=0.55, yaw=turn - 14 if not turn else turn, side=4)
    rows[n - 7] = {**STAND, "lean": REST["lean"] - 360}
    rows[n] = {**STAND, "lean": REST["lean"] - 360}
    hind(c, cut - 1, PUSH, "out")
    hind(c, cut + 9, PUSH)
    hind(c, cut + 14, TUCK)
    hind(c, free - 4, TUCK)
    if turn:
        rows[n - 19] = {**STAND, "lean": REST["lean"] - 345, "yaw": turn, "y": -0.6}
        c.key(free - 1, "in", ride=0, right_foot=(-1.0, -0.4, 0, 150), left_foot=(0.9, 1.5, 0, 190))
        floor(c, n - 19, (-1.0, -0.4, 0, 150), (0.9, 1.5, 0, 190))
        floor(c, n - 16, (-0.6, -0.1, 0.6, 130), (0.9, 1.5, 0, 190), "out")
        floor(c, n - 12, (0.4, 0.4, 0.6, 30), (0.9, 1.5, 0, 190))
        floor(c, n - 8, HOME["right_foot"], (0.9, 1.5, 0, 190))
        floor(c, n - 5, HOME["right_foot"], (0.1, 0.3, 0.5, 90))
        floor(c, n - 1, HOME["right_foot"], HOME["left_foot"], "inout")
        return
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
        rows.setdefault(f, {}).update(dict(zip(("ax", "ay", "az", "depth", "spread", "drop"), a)))
    paws(c, rows)
    c.mark("recover", n - 10)
    c.guard(n)
    c.events.sort()
    return c


def bowed(deg, tall):
    """How the wound of a boss moves (root space: y, z) when it is pulled over its own feet, top towards her. Its feet
    stay on the floor. tall: studs from its feet to the wound."""
    t = radians(deg)
    return tall * (cos(t) - 1) - sin(t), 0.8 * (tall * sin(t) + cos(t) - 1)


def paw(left, lean, y, z, high_=True):
    """One rake of the free paw: drawn high behind the head with the chest open, or across to the other hip."""
    if high_:
        arm = dict(a=135, l=62, b=10, u=10, yaw=34, side=-12 if left else 12)
    else:
        arm = dict(a=-34 if left else 52, l=-40 if left else -38, b=-8, u=-12, yaw=-42 if left else -28, side=14 if left else -14)
    s, sign = ("l", 1) if left else ("r", -1)
    return {"on": 1 if left else 0, "lon": 0 if left else 1, s + "a": sign * arm["a"], s + "l": arm["l"], s + "s": 0.7,
            s + "b": sign * arm["b"], s + "u": arm["u"], "yaw": sign * arm["yaw"], "side": arm["side"], "lean": lean, "y": y,
            "z": z, "x": 0}


def breaking(size_):
    s = SIZES[size_]
    high, drag = s["high"], s["drag"]
    c = Cut("claws", "break", size_, "claws", HOME, TIP, dict(meet=12, contact=38, hold=92, cut=97, free=119, length=146),
            parts=(0.4, 0.6))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    rows = pounce(c, k, ((21, 0), (24, 0), (27, 0)), 29, high)
    stuck = dict(on=1, lon=1)
    w = (0.55, 0.9 + high, -4.1)
    tall = w[1] + 3
    # she drags it down with her between the rakes
    low1, low2, low3 = (bowed(deg * drag, tall) for deg in (8, 26, 34))
    v = lambda o: max(high + 0.55 * o[0], -0.45)
    # both paws in with straight arms, held six frames
    hit = row(**both(4, 2, 0.7, u=-4), **stuck, lean=10, y=0.3 + high, z=-1.0, yaw=0, side=0, x=0)
    rows.update({
        k: hit, k + 6: dict(hit, lean=6),
        # one: the left, the right hooked
        k + 9: paw(True, -16, 0.15 + high, -1.1), k + 10: paw(True, -20, 0.15 + high, -1.1),
        k + 13: paw(True, 34, v(low1) - 0.3, -1.3 + low1[1], False),
        k + 17: paw(True, 38, v(low1) - 0.35, -1.3 + low1[1], False),
        k + 19: row(**stuck, lean=14, y=v(low1), z=-1.2 + low1[1], yaw=0, side=0, x=0),
        # two: the right, the left hooked
        k + 23: paw(False, -16, v(low1), -1.1 + low1[1]), k + 24: paw(False, -20, v(low1), -1.1 + low1[1]),
        k + 27: paw(False, 34, v(low2) - 0.2, -1.3 + low2[1], False),
        k + 31: paw(False, 38, v(low2) - 0.25, -1.3 + low2[1], False),
        k + 33: row(**stuck, lean=14, y=v(low2), z=-1.2 + low2[1], yaw=0, side=0, x=0),
        # three: the left again, the hardest
        k + 37: paw(True, -22, v(low2), -1.1 + low2[1]), k + 38: paw(True, -26, v(low2), -1.1 + low2[1]),
        k + 41: paw(True, 36, v(low3) - 0.1, -1.3 + low3[1], False),
        k + 45: paw(True, 40, v(low3) - 0.1, -1.3 + low3[1], False),
        # arms crossed tight, the body curled over them: held eight frames
        out - 8: row(**stuck, lean=44, y=v(low3), z=-1.3 + low3[1], yaw=0, side=0, x=0),
        out: row(**stuck, lean=48, y=v(low3) - 0.05, z=-1.3 + low3[1], yaw=0, side=0, x=0),
        # the cross tear: both arms flung flat and wide, the back arched
        cut: row(**both(-96, 2, 0.7), lean=-22, y=0.1 + high * 0.6, z=-0.5, yaw=0, side=0, x=0),
    })
    flip_off(c, rows, cut, b["free"], high)
    at = lambda o, dx=0.0, depth=1.3, spread=APART, drop=0.2: (dx, o[0], o[1], depth, spread, drop)
    still, vee = (0, 0), (0.45, 0)
    points = {
        0: at(vee, depth=0.0, drop=1.7), k - 2: at(vee, depth=0.3, drop=1.7), k: at(vee, depth=1.0, drop=1.7),
        k + 6: at(vee, depth=1.15, drop=1.7), k + 13: at(low1, 0.1), k + 19: at(low1, -0.05, drop=0.5),
        k + 27: at(low2, -0.1), k + 33: at(low2, 0.05, drop=0.5), k + 41: at(low3, 0.1), k + 45: at(low3),
        out - 8: at(low3, depth=1.2, spread=-0.8, drop=0.1), out: at(low3, depth=1.1, spread=-0.9, drop=0.1),
        b["length"]: at(low3, depth=0.0, spread=-0.9, drop=0.1),
    }
    c.anchor = {f: (w[0] + x, w[1] + y, w[2] + z, depth, spread, drop) for f, (x, y, z, depth, spread, drop) in points.items()}
    finish(c, rows)

    # the hind legs braced against it, drawn up with every rake (a kick into the belly is hidden by its own arms)
    hind(c, k + 6, BRACE)
    for f, pose in ((k + 10, TUCK), (k + 14, BRACE), (k + 24, TUCK), (k + 28, BRACE), (k + 38, TUCK), (k + 42, BRACE)):
        hind(c, f, pose)
    hind(c, out - 6, BRACE)
    hind(c, out - 2, TUCK)
    c.key(0, head=(0, 0, 0))
    c.key(17, head=(34, 0, 0))
    c.key(28, head=(38, 0, 0))
    c.key(k, head=(10, 0, 0))
    c.key(k + 6, head=(10, 0, 0))
    for wound_up, struck_, turn in ((k + 9, k + 13, 1), (k + 23, k + 27, -1), (k + 37, k + 41, 1)):
        c.key(wound_up, head=(16, -22 * turn, 8 * turn))
        c.key(struck_, head=(-12, 24 * turn, -10 * turn))
        c.key(struck_ + 4, head=(-12, 24 * turn, -10 * turn))
    c.key(out - 8, head=(-28, 0, 0))
    c.key(out, head=(-30, 0, 0))
    c.key(cut, head=(36, 0, 0))
    c.key(cut + 9, head=(40, 0, 0))
    c.key(b["free"] + 4, head=(34, 0, 0))
    c.key(b["length"], head=(0, 0, 0))
    c.event(k, "contact")
    for f, what in ((k + 13, "rake"), (k + 17, "sink"), (k + 27, "rake"), (k + 41, "rake"), (out - 8, "haul"), (out, "rip"),
                    (cut + 24, "stagger")):
        c.event(f, what)
    c.events.sort()

    c.held(k, lean=0)
    c.held(k + 3, lean=-12, head=20, chest=12)
    c.held(k + 8, lean=-3, head=8, chest=6)
    # pulled over its feet; head and chest snap away from every rake
    for struck_, deg, turn in ((k + 13, 8, 1), (k + 27, 26, -1), (k + 41, 34, 1)):
        c.held(struck_ - 2, lean=(deg - 5) * drag, head=-6, chest=-2)
        c.held(struck_ + 2, lean=deg * drag, yaw=-13 * turn * drag, roll=9 * turn * drag, head=34, chest=18)
        c.held(struck_ + 6, lean=deg * drag, yaw=-6 * turn * drag, roll=4 * turn * drag, head=-10, chest=-4)
    c.held(out - 8, lean=34 * drag, head=-22, chest=-10)
    c.held(out, lean=34 * drag, head=-30, chest=-14)
    # torn open: it snaps upright, throws its head and reels back
    c.freed(out + 5, at=(0, 0.5 * drag, 0.8), lean=-24 * drag, head=34, chest=20)
    c.freed(cut + 8, at=(0.3, 0.4 * drag, 2.0 * drag), lean=-32 * drag, roll=9 * drag, head=-34, chest=-18, home=0.8)
    c.freed(cut + 17, at=(-0.35, 0, 2.6 * drag), lean=10 * drag, roll=-8 * drag, head=20, chest=10, home=1)
    c.freed(cut + 29, at=(0.3, 0.25, 2.8 * drag), lean=-12 * drag, roll=6 * drag, head=-18, chest=-8, home=1)
    c.freed(b["length"], at=(0, 0, 1.5 * drag), lean=-26 * drag, head=-10, home=1)
    camera(c, size_, 1)
    return c


def killing(size_):
    s = SIZES[size_]
    high, drag = s["high"] + 0.15, s["drag"]
    person = size_ == "person"
    c = Cut("claws", "kill", size_, "claws", HOME, TIP, dict(meet=12, contact=42, hold=132, cut=137, free=161, length=190))
    b = c.beats
    k, out, cut = b["contact"], b["hold"], b["cut"]
    rows = pounce(c, k, ((21, 0), (24, 0), (27, 0), (30, 0)), 33, high)
    stuck = dict(on=1, lon=1)
    top = 0.3 + high
    w = (0.55, 0.9 + high, -4.1)
    tall = w[1] + 3
    # how far over she takes it
    low, rise_, down = (bowed(deg * drag, tall) for deg in (22, 24, 34))
    # the slam takes its chest down more than the bow alone would, or its back end stands up
    down, rise_ = (down[0] - 0.9 * drag, down[1] * 0.7), (rise_[0] - 0.4 * drag, rise_[1])
    ride = lambda o: -0.45 + 0.6 * high + (0 if person else 0.4 * o[0] + 0.8)
    hit = row(**both(4, 2, 0.7, u=-4), **stuck, lean=10, y=top, z=-1.0, yaw=0, side=0, x=0)
    rows.update({k: hit, k + 6: dict(hit, lean=6), k + 8: row(**stuck, lean=18, y=top - 0.3, z=-1.3)})
    # the left paw stays hooked, the right one shreds: out wide and high, then down across, four times
    hits = (k + 18, k + 27, k + 35, k + 42)
    wind = (k + 13, k + 23, k + 31, k + 38)
    for i, (wu, h) in enumerate(zip(wind, hits)):
        up, over = ((120, 52), (100, 70), (140, 46), (125, 74))[i]
        rows[wu] = dict(on=0, lon=1, ra=-up, rl=over, rs=0.7, rb=-16, ru=16, yaw=-38, side=12, lean=-12, y=top - 0.2, z=-1.1, x=-0.1)
        then = dict(on=0, lon=1, ra=-58 if i % 2 == 0 else -50, rl=-34 if i % 2 == 0 else -22, rs=0.7, rb=-6, ru=-14, yaw=22, side=-14, lean=36,
                    y=top - 0.45, z=-1.5, x=0.05)
        rows[h] = then
        rows[h + 2] = dict(then, rl=then["rl"] - 6, lean=39)
    rows.update({
        # both in again, deeper
        k + 46: dict(ra=-110, rl=50, rs=0.6, rb=-10, ru=10, yaw=-16, lean=0, side=6, on=0, lon=1),
        k + 50: row(**both(6, 6, 0.6, u=-6), **stuck, yaw=0, lean=38, side=0, x=0, y=top - 0.4, z=-1.6),
        # she throws her weight back and it comes over with her
        k + 58: row(**stuck, lean=-6, y=top - 0.5, z=-1.3 + 0.5 * low[1]),
        k + 64: row(**stuck, lean=-22, y=top - 0.8, z=-1.0 + low[1]),
        # down on top of it, boots planted wide, and the slam
        k + 70: row(**stuck, lean=6, y=ride(low) + 0.5, z=-1.4 + down[1], yaw=0, side=0),
        k + 73: row(**stuck, lean=56, y=ride(low) + 0.25, z=-1.6 + down[1]),
        k + 80: row(**stuck, lean=50, y=ride(low) + 0.15, z=-1.5 + down[1]),
        # arms crossed, curled over them: held
        out - 8: row(**stuck, lean=48, y=ride(rise_) - 0.3, z=-1.3 + rise_[1], side=0, yaw=0),
        out: row(**stuck, lean=54, side=0, yaw=0, y=ride(rise_) - 0.35, z=-1.3 + rise_[1]),
        cut: row(**both(-96, 2, 0.7), lean=-22, y=0.1 + 0.6 * high, z=-0.5, yaw=0, side=0, x=0),
    })
    flip_off(c, rows, cut, b["free"], s["high"], turn=160)
    at = lambda o, dx=0.0, depth=1.3, spread=APART, drop=0.3: (dx, o[0], o[1], depth, spread, drop)
    still, vee = (0, 0), (0.45, 0)
    points = {
        0: at(vee, depth=0.0, drop=1.7), k - 2: at(vee, depth=0.3, drop=1.7), k: at(vee, depth=1.0, drop=1.7),
        k + 6: at(vee, depth=1.15, drop=1.7), k + 8: at((-0.15, -0.1), depth=1.4, drop=0.6),
        k + 50: at((-0.3, 0.1), depth=1.6), k + 58: at((0.5 * low[0], 0.5 * low[1])), k + 64: at(low, depth=1.2),
        k + 73: at(down, depth=1.7), k + 77: at((down[0] - 0.15, down[1]), depth=1.8), k + 80: at(down, depth=1.6),
        out - 8: at(rise_, depth=1.3, spread=-0.8, drop=0.1), out: at(rise_, depth=1.75, spread=-0.9, drop=0.1),
        b["length"]: at(rise_, depth=0.0, spread=-0.9, drop=0.1),
    }
    # each shred tugs the hooked paw
    for i, h in enumerate(hits):
        points[h] = at((-0.2 - 0.05 * i, 0.12), 0.08, 1.4)
        points[h + 3] = at((-0.2 - 0.05 * i, -0.1), -0.04, 1.55)
    c.anchor = {f: (w[0] + x, w[1] + y, w[2] + z, depth, spread, drop) for f, (x, y, z, depth, spread, drop) in points.items()}
    finish(c, rows)

    hind(c, k + 6, BRACE)
    for f, pose in ((wind[0], TUCK), (hits[0], BRACE), (wind[1], TUCK), (hits[1], BRACE), (wind[2], TUCK), (hits[2], BRACE),
                    (wind[3], TUCK), (hits[3], BRACE), (k + 50, BRACE), (k + 60, PUSH)):
        hind(c, f, pose)
    if person:
        # boots planted wide on the floor, knees deep
        back = down[1]
        c.key(k + 64, "inout", ride=1, **PUSH)
        for f in (k + 70, out):
            c.key(f, "inout", ride=0, right_foot=(1.6, -0.9 + back, 0, -35), left_foot=(-1.6, -2.1 + back, 0, 30))
    else:
        for f, pose in ((k + 64, PUSH), (k + 72, BRACE), (k + 80, BRACE), (out - 2, TUCK)):
            hind(c, f, pose)
    c.key(0, head=(0, 0, 0))
    c.key(17, head=(34, 0, 0))
    c.key(30, head=(38, 0, 0))
    c.key(k, head=(10, 0, 0))
    c.key(k + 6, head=(10, 0, 0))
    for w_, h in zip(wind, hits):
        c.key(w_, head=(14, -22, 8))
        c.key(h, head=(-10, 24, -10))
    c.key(k + 50, head=(-14, 0, 0))
    c.key(k + 66, head=(32, 0, 0))
    c.key(k + 73, head=(-34, 0, 0))
    c.key(k + 80, head=(-20, 0, 0))
    c.key(out - 8, head=(-28, 0, 0))
    c.key(out, head=(-30, 0, 0))
    c.key(cut, head=(40, 0, 0))
    c.key(cut + 9, head=(40, 0, 0))
    c.key(b["free"] + 4, head=(30, 0, 0))
    c.key(b["length"], head=(0, 0, 0))
    c.event(k, "contact")
    for f, what in ((k + 8, "sink"), *((h, "rake") for h in hits), (k + 56, "haul"), (k + 73, "slam"), (out, "rip"),
                    (cut + 31, "fall")):
        c.event(f, what)
    c.events.sort()

    c.held(k, lean=0)
    c.held(k + 3, lean=-12, head=22, chest=12)
    c.held(k + 9, lean=-4, head=6, chest=6)
    for i, (w_, h) in enumerate(zip(wind, hits)):
        c.held(h - 2, lean=2 + i, yaw=2, head=-6, chest=0)
        c.held(h + 2, lean=-9 + i, yaw=-13 * drag, roll=(9 if i % 2 else -9) * drag, head=34, chest=18)
    c.held(k + 50, lean=6, head=-14, chest=-4)
    c.held(k + 64, lean=22 * drag, head=30, chest=12)
    c.held(k + 73, lean=26 * drag, head=-34, chest=-16)
    c.held(k + 77, lean=24 * drag, head=22, chest=8)
    c.held(k + 83, lean=26 * drag, head=-18, chest=-10)
    c.held(out - 8, lean=22 * drag, head=-10, chest=-4)
    c.held(out, lean=22 * drag, head=-20, chest=-10)
    # torn open, it rears, topples over sideways and there it stays
    flat = {"person": 0.6, "big": 1.0, "giant": 2.0}[size_]
    c.freed(out + 4, at=(0, 0.4, 0.6), lean=-6 * drag, head=36, chest=20)
    c.freed(cut + 6, at=(0, 0.7, 1.0), lean=-24 * drag, head=38, chest=22)
    c.freed(cut + 18, at=(0, 0.8, 1.0), lean=-14, roll=-16, head=20, chest=12)
    lean, roll = (-88, 0) if size_ == "giant" else (8, -89)
    c.freed(cut + 30, at=(0, flat, 0.8), lean=lean, roll=roll * 1.03, head=-18, chest=-6)
    c.freed(cut + 35, at=(0, flat + 0.5, 0.8), lean=lean + (8 if size_ == "giant" else 0), roll=roll * 0.9, head=16, chest=6)
    c.freed(cut + 40, at=(0, flat, 0.8), lean=lean, roll=roll, head=4)
    c.freed(b["length"], at=(0, flat, 0.8), lean=lean, roll=roll, head=4)
    camera(c, size_, 1)
    return c


VERSIONS = {"break": breaking, "kill": killing}

if __name__ == "__main__":
    import finish6
    sys.modules["claws"] = sys.modules[__name__]
    plain = finish6.write
    finish6.write = lambda path, text: plain(path, [t.replace("finish_kits/claws.py", "races6/night_claws_finish.py")
                                                     .replace("finish6.py --kit claws", "races6/night_claws_finish.py") for t in text])
    finish6.main([*sys.argv[1:], "--kit", "claws"])
