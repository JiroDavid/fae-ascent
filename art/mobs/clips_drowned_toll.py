"""The Drowned Toll: tons of bronze that hang in the air. The bell swings late and heavy, the clapper later still, cloth and
rope last; the two hands are quick, separate and exact. The toll is the clock of the fight. Numbers: docs/combat/TOLL.md.

    python3 art/mobs/clips_drowned_toll.py            src/shared/Data/MobClips/drowned_toll*.luau and the measurements
    python3 art/mobs/clips_drowned_toll.py --check    only the measurements
    python3 art/mobs/clips_drowned_toll.py --film [clip ...]   strips of 12 frames, front and side: art/mobs/renders

Clip space: +x its right, +y up, -z forward, floor at 0. Bell pitch above 0 swings the lip forward."""
import json
import os
import subprocess
import sys
from math import cos, exp, pi, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skeleton as S  # noqa: E402
from skeleton import C, CF, R  # noqa: E402

KIND = "drowned_toll"
MODEL = os.path.join(HERE, "..", "out", "creatures", KIND)
CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))
FINGERS = ("Thumb", "Index", "Middle", "Ring", "Little")
RAGS = tuple(f"Rag{i}" for i in range(1, 6))
# the finger directions of drowned_toll.py, Blender axes, left hand before it is turned
WAYS = dict(Thumb=(-.55, .22, -.80), Index=(-.14, .02, -1.0), Middle=(-.02, .02, -1.0), Ring=(.09, .02, -1.0), Little=(.22, .02, -1.0))
REST = {"L": (-5.05, 7.25, -.45), "R": (5.05, 7.25, -.45)}
STAND = 6.0

with open(os.path.join(MODEL, KIND + ".rig.json")) as _f:
    CARD = json.load(_f)
with open(os.path.join(HERE, "work", KIND + ".points.json")) as _f:
    POINTS = json.load(_f)
SKELETON = S.Skeleton([(j["name"], j["parent"], j["child"], j["pivot"]) for j in CARD["joints"]])
PIVOT = SKELETON.pivot


def _turned(v):
    """A direction of the hand's own frame, turned as drowned_toll.HAND turns it, then into clip space."""
    x, y, z = v
    a, b = radians(-10), radians(28)
    y, z = y * cos(a) - z * sin(a), y * sin(a) + z * cos(a)
    x, y = x * cos(b) - y * sin(b), x * sin(b) + y * cos(b)
    return R.unit((-x, z, y))


def _mirrored(v, side):
    return v if side == "L" else (-v[0], v[1], v[2])


def _ortho(f, p):
    p = R.unit(R.sub(p, R.mul(f, R.dot(f, p))))
    return CF((0, 0, 0), f, p, R.cross(f, p))


REST_F = {s: _mirrored(_turned((0, 0, -1)), s) for s in "LR"}
REST_P = {s: _mirrored(_turned((0, 1, 0)), s) for s in "LR"}
AXES = {s: {n: R.unit(R.cross(_mirrored(_turned(w), s), REST_P[s])) for n, w in WAYS.items()} for s in "LR"}


def turn_of(side, f, p):
    """The turn that lays the fingers along f with the palm facing p."""
    return _ortho(R.unit(f), p) * _ortho(REST_F[side], REST_P[side]).inv()


# ---------------------------------------------------------------- keys

EASE = {"linear": lambda t: t, "in": lambda t: t ** 2.2, "out": lambda t: 1 - (1 - t) ** 2.2, "inout": lambda t: t * t * (3 - 2 * t),
        "strike": lambda t: t ** 1.6, "snap": lambda t: 1 - (1 - t) ** 3.5, "hold": lambda t: 1.0 if t >= 1 else 0.0,
        "back": lambda t: 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2}

DEFAULT = {"root": (0, 0, 0), "bell": (0, 0, 0), "tongue": (0, 0, 0), "leaf": (0,), "flare": (0,), "sit": (0,), "still": (0,),
           "curlL": (0, 0, 0, 0, 0), "curlR": (0, 0, 0, 0, 0)}


def hand(side, at=None, f=None, p=None):
    """A pose of one hand: where the wrist is, where the fingers point, where the palm looks."""
    return tuple(at or REST[side]) + tuple(R.unit(f) if f else REST_F[side]) + tuple(R.unit(p) if p else REST_P[side])


def flip(v):
    return (-v[0], v[1], v[2])


def both(at=None, f=None, p=None):
    """The same for two hands, written for the left one."""
    at = at or REST["L"]
    return {"L": hand("L", at, f, p), "R": hand("R", flip(at), flip(f) if f else None, flip(p) if p else None)}


class Clip:
    def __init__(self, name, seconds, own=False, fn=None, zone=None):
        self.name, self.length, self.fn = name, round(seconds * 60), fn
        self.keys, self.marks, self.zone = {}, {}, zone
        if own:
            self.marks["own"] = 0
        self.loop = name in ("idle", "walk", "run", "walk_back", "walk_left", "walk_right", "sleep", "phase2", "pinned")
        self.only = None

    def k(self, t, ease="inout", **channels):
        for n, v in channels.items():
            v = v if isinstance(v, (tuple, list)) else (v,)
            self.keys.setdefault(n, []).append((round(t * 60), ease, tuple(v)))
        return self

    def hands(self, t, ease="inout", L=None, R=None):
        if L:
            self.k(t, ease, handL=L)
        if R:
            self.k(t, ease, handR=R)
        return self

    def mark(self, name, t):
        self.marks[name] = round(t * 60)
        return self

    def value(self, name, f):
        if self.fn:
            got = self.fn(f / max(self.length, 1))
            if name in got:
                v = got[name]
                return tuple(v) if isinstance(v, (tuple, list)) else (v,)
        keys = self.keys.get(name)
        if not keys:
            return hand(name[-1]) if name.startswith("hand") else DEFAULT[name]
        if f <= keys[0][0]:
            return keys[0][2]
        for a, b in zip(keys, keys[1:]):
            if f <= b[0]:
                t = EASE[b[1]]((f - a[0]) / max(b[0] - a[0], 1))
                return tuple(x + (y - x) * t for x, y in zip(a[2], b[2]))
        return keys[-1][2]


# ---------------------------------------------------------------- what hangs is late

def follow(target, hz, damp, loop):
    """A weight on a spring that chases target, one list of numbers in and one out."""
    n, w, dt = len(target), 2 * pi * hz, 1 / 60
    x, v, out = target[0], 0.0, list(target)
    for lap in range(5 if loop else 1):
        for f in range(n):
            goal = target[f % (n - 1) if loop else f]
            v += (w * w * (goal - x) - 2 * damp * w * v) * dt
            x += v * dt
            out[f] = x
    if loop:
        out[-1] = out[0]
    return out


def clamp(x, most):
    return max(-most, min(most, x))


def rate(values, loop):
    """Change a second."""
    n = len(values)
    if loop:
        return [(values[(f + 1) % (n - 1)] - values[(f - 1) % (n - 1)]) * 30 for f in range(n)]
    return [(values[min(f + 1, n - 1)] - values[max(f - 1, 0)]) * 30 for f in range(n)]


def lowest(parts, names):
    return min(parts[p].point(q)[1] for p in names for q in POINTS[p])


def smoothed(need, loop, wide=4):
    """What one frame needs, its neighbours lead up to."""
    n = len(need)
    at = (lambda i: i % (n - 1)) if loop else (lambda i: min(max(i, 0), n - 1))
    top = [max(need[at(i + d)] for d in range(-wide, wide + 1)) for i in range(n)]
    return [max(sum(top[at(i + d)] for d in range(-wide, wide + 1)) / (2 * wide + 1), need[i]) for i in range(n)]


def build(clip):
    """joint -> CF for every frame, Root among them as the offset of the whole body."""
    n, loop = clip.length + 1, clip.loop
    ch = {name: [clip.value(name, f) for f in range(n)] for name in (*DEFAULT, "handL", "handR")}
    bell = [list(ch["bell"][f]) for f in range(n)]
    root = [list(ch["root"][f]) for f in range(n)]

    # sit: the bell is set down on its rim, the height follows from how it leans
    for f in range(n):
        w = ch["sit"][f][0]
        if w > 0:
            parts = SKELETON.pose({"Bell": R.euler(bell[f])})
            # the leaf is part of the lip as long as it has not swung out
            rim = ["Bell"] if ch["leaf"][f][0] else ["Bell", "BellLeaf"]
            root[f][1] += (-lowest(parts, rim) - root[f][1]) * min(w, 1)

    pitch, roll = [b[0] for b in bell], [b[2] for b in bell]
    vy = rate([r[1] for r in root], loop)
    vz, vx = rate([r[2] for r in root], loop), rate([r[0] for r in root], loop)
    still = [ch["still"][f][0] for f in range(n)]

    # the clapper: inside the bell it goes where the bell went a moment ago
    swung = {}
    for key, angle, speed in (("p", pitch, vz), ("r", roll, [-v for v in vx])):
        goal = [a + clamp(s * 1.6, 14) for a, s in zip(angle, speed)]
        late = follow(goal, .95, .17, loop)
        swung["c" + key] = [clamp(late[f] - angle[f], 24) * (1 - still[f]) for f in range(n)]
        cloth = follow(goal, .62, .24, loop)
        swung["g" + key] = [clamp(cloth[f] - angle[f], 26) * (1 - still[f]) for f in range(n)]
    drag = {}
    for key, angle, speed, most in (("p", pitch, vz, 9), ("r", roll, [-v for v in vx], 6)):
        goal = [a + clamp(s * most, 55) for a, s in zip(angle, speed)]
        late = follow(goal, .48, .16, loop)
        drag[key] = [clamp(late[f] - angle[f], 48) * (1 - still[f]) for f in range(n)]
    lift = [ch["flare"][f][0] + max(-5, min(48, -v * 2.6)) for f, v in enumerate(vy)]
    lift = follow(lift, 1.5, .42, loop)

    frames = []
    for f in range(n):
        turns = {"Bell": R.euler(bell[f])}
        tp, tr, w = ch["tongue"][f]
        w = max(0.0, min(w, 1.0))
        cp = swung["cp"][f] + (tp - swung["cp"][f]) * w
        cr = swung["cr"][f] + (tr - swung["cr"][f]) * w
        turns["Clapper"] = R.euler((cp, 0, cr))
        hang = R.euler((-pitch[f] * .62 + swung["gp"][f] * .75, 0, -roll[f] * .62 + swung["gr"][f] * .75))
        for i, name in enumerate(RAGS):
            radial = R.unit((PIVOT[name][0], 0, PIVOT[name][2]))
            axis = R.unit(R.cross((0, -1, 0), radial))
            flutter = 2.2 * sin(2 * pi * (f / max(clip.length, 1) * max(1, round(clip.length / 70)) + i * .21)) * (1 - still[f])
            turns[name] = hang * S.about(axis, radians(lift[f] * (.82 + .09 * i) + flutter))
        turns["Trail"] = R.euler((-pitch[f] * .7 + drag["p"][f] * 1.25, 0, -roll[f] * .7 + drag["r"][f] * 1.25))
        if ch["leaf"][f][0]:
            radial = R.unit((PIVOT["BellLeaf"][0], 0, PIVOT["BellLeaf"][2]))
            turns["BellLeaf"] = S.about(R.unit(R.cross((0, -1, 0), radial)), radians(ch["leaf"][f][0]))
        else:
            turns["BellLeaf"] = CF()
        for side in "LR":
            pose = ch["hand" + side][f]
            wrist, ff, pp = pose[:3], pose[3:6], pose[6:9]
            turn = turn_of(side, R.unit(ff), R.unit(pp))
            at = R.sub(R.sub(wrist, PIVOT["Hand" + side]), tuple(root[f]))
            turns["Hand" + side] = turn.at(at)
            for i, name in enumerate(FINGERS):
                turns[name + side] = S.about(AXES[side][name], radians(ch["curl" + side][f][i]))
        turns["Root"] = CF(tuple(root[f]))
        frames.append(turns)

    floor(clip, frames)
    return frames


def posed(turns):
    parts = SKELETON.pose(turns)
    off = turns["Root"].p
    return {p: cf.at(R.add(cf.p, off)) for p, cf in parts.items()}


def floor(clip, frames):
    """Hands rest on what would dig in; cloth, rope and clapper lie on the floor."""
    n = len(frames)
    for side in "LR":
        group = ["Hand" + side] + [f + side for f in FINGERS]
        need = [max(0.0, -lowest(posed(t), group)) for t in frames]
        if any(need):
            for t, up in zip(frames, smoothed(need, clip.loop, 2)):
                h = t["Hand" + side]
                t["Hand" + side] = h.at(R.add(h.p, (0, up, 0)))
    for name in (*RAGS, "Trail", "Clapper", "BellLeaf"):
        if clip.only:
            break
        if name in RAGS or name == "BellLeaf":
            radial = R.unit((PIVOT[name][0], 0, PIVOT[name][2]))
            ways = (R.unit(R.cross((0, -1, 0), radial)), radial)
        else:
            ways = ((1, 0, 0), (0, 0, 1))
        # one way of turning for the whole clip, so it does not flip from frame to frame
        best = None
        sunk = [i for i, t in enumerate(frames) if lowest(posed(t), [name]) < -.05]
        if not sunk:
            continue
        probe = [sunk[round(k * (len(sunk) - 1) / 5)] for k in range(6)]
        for axis in ways:
            for s in (1, -1):
                got = [clear(frames[i], name, axis, s) for i in probe]
                score = (sum(max(0.0, -low) for _, low in got), sum(a for a, _ in got))
                if best is None or score < best[0]:
                    best = (score, axis, s)
        _, axis, s = best
        need = [clear(t, name, axis, s)[0] if i in set(sunk) else 0.0 for i, t in enumerate(frames)]
        for t, a in zip(frames, smoothed(need, clip.loop, 3)):
            if a > .3:
                t[name] = S.about(axis, radians(a * s)) * t[name]


def clear(turns, name, axis, s):
    """(degrees, how low it still is): the least turn that brings a part out of the floor, or the best there is."""
    best = (0, lowest(posed(turns), [name]))
    for a in range(4, 165, 4):
        low = lowest(posed({**turns, name: S.about(axis, radians(a * s)) * turns[name]}), [name])
        if low >= -.05:
            return a, low
        if low > best[1]:
            best = (a, low)
    return best


# ---------------------------------------------------------------- the clips

def wave(u, turns=1, lag=0.0):
    return sin(2 * pi * (u * turns - lag))


def hover(u, lead=(0, 0, 0), swings=2, reach=1.0, palm=None):
    """Hanging idle: two hands like two animals, each with its own round."""
    out = {}
    for side, sx, turns, lag in (("L", -1, 1, 0.0), ("R", 1, 2, .37)):
        rest = REST[side]
        at = (rest[0] + sx * .35 * wave(u, turns, lag) * reach + lead[0], rest[1] + .45 * wave(u, turns, lag + .25) * reach + lead[1],
              rest[2] + .5 * wave(u, 1, lag * 2 + .1) * reach + lead[2])
        f = R.add(REST_F[side], (0, 0, -.22 * wave(u, turns, lag + .4)))
        out["hand" + side] = hand(side, at, f, palm and _mirrored(palm, side))
        out["curl" + side] = tuple(10 + 14 * max(0, wave(u, 3 if side == "L" else 2, lag + i * .09)) for i in range(5))
    return out


def idle_fn(u):
    out = hover(u, reach=1.8)
    # everything added to the old hang is nothing at u = 0, where the attacks begin
    breath = sin(2 * pi * u)
    for side, sx in (("L", -1), ("R", 1)):
        h = out["hand" + side]
        out["hand" + side] = (h[0] + sx * .3 * breath, h[1] + sx * .75 * breath) + h[2:]
        out["curl" + side] = tuple(c + 28 * max(0, sin(2 * pi * (u * 2 - i * .07 - (.5 if side == "R" else 0)))) ** 2
                                   for i, c in enumerate(out["curl" + side]))
    # once a loop it stirs on its own and the clapper answers
    stir = sin(pi * min(max((u - .52) / .22, 0), 1)) ** 2
    out.update(root=(0, .42 * wave(u, 1) + .5 * breath, 0),
               bell=(8.5 * wave(u, 2) + 3 * breath, 4 * wave(u, 1, .2) + 14 * breath * stir, 5 * wave(u, 1, .4) + 9 * breath),
               tongue=(17 * stir * sin(2 * pi * u * 9), 9 * stir * sin(2 * pi * u * 7), stir))
    return out


def drift(dx, dz, lean, swings, haul=0.0):
    """It goes and the weight stays behind: the lip trails, the hands lead like dogs on a long leash."""
    def fn(u):
        out = hover(u, lead=(dx * 1.4, 0, dz * 2.6), reach=.8)
        lead = "L" if dx < 0 else "R"
        other = "R" if lead == "L" else "L"
        if dx:
            x, y, z = out["hand" + lead][:3]
            out["hand" + lead] = (x + dx * .5, y + .7, z - .6) + out["hand" + lead][3:]
            x, y, z = out["hand" + other][:3]
            out["hand" + other] = (x - dx * .4, y - .5, z + .3) + out["hand" + other][3:]
        extra = 0.0
        if haul:
            # it rows itself along: one hand thrown ahead while the other drags back, the bell heaving after each pull
            for side, sx in (("L", -1), ("R", 1)):
                h = out["hand" + side]
                pull = wave(u, 1, 0 if side == "L" else .5)
                lift = max(0.0, wave(u, 1, -.25 if side == "L" else .25))
                out["hand" + side] = (h[0] + dx * haul * pull, h[1] + 1.2 * lift, h[2] + dz * haul * pull) + h[3:]
                out["curl" + side] = tuple(c + 26 * max(0.0, -pull) for c in out["curl" + side])
            extra = wave(u, 2, .2)
        # forward is -z: going forward the lip hangs back
        pitch = dz * lean * 1.6 + lean * .9 * wave(u, swings)
        roll = -dx * lean * 1.6 + (lean * .9 * wave(u, swings, .15) if dx else 3.5 * wave(u, 1))
        out.update(root=(0, .45 * wave(u, swings * 2, .1) + (.55 * extra if haul else 0), 0),
                   bell=(pitch + (5 * extra if haul else 0), (8 if haul else 2) * wave(u, 1), roll + (9 * wave(u, 1, .2) if haul else 0)), flare=(8,))
        return out
    return fn


def settle(c, t0, t1):
    """Every part back to where the idle begins, the bell last."""
    base = idle_fn(0)
    for name in ("handL", "handR", "curlL", "curlR"):
        c.k(t1, "inout", **{name: base[name]})
    c.k(t1, "inout", root=base["root"], bell=base["bell"])
    c.k(t1, "inout", flare=0, tongue=(0, 0, 0))


def start(c):
    base = idle_fn(0)
    for name in ("handL", "handR", "curlL", "curlR", "root", "bell"):
        c.k(0, "linear", **{name: base[name]})
    c.k(0, "linear", flare=0, tongue=(0, 0, 0), sit=0)
    return c


DOWN, UP, FORE = (0, -1, 0), (0, 1, 0), (0, 0, -1)
CUPPED, SPLAYED, FIST = (18, 34, 38, 40, 42), (-16, -18, -14, -14, -20), (40, 72, 80, 82, 78)


def flick():
    c = start(Clip("attack_flick", 1.6, zone=9))
    c.hands(.22, "out", R=hand("R", (4.4, 7.9, -1.6), (-.1, -.3, -1), (-.4, -1, .2)), L=hand("L", (-5.6, 6.8, .2)))
    c.hands(.45, "inout", R=hand("R", (6.0, 10.7, -1.4), (-.1, .7, -.7), (-.5, -.6, -.6)))
    c.k(.22, curlR=(20, 20, 20, 36, 40)).k(.45, "out", curlR=(48, 58, -74, 70, 72), bell=(-14, -10, 11))
    c.hands(.55, "linear", R=hand("R", (6.2, 10.95, -1.2), (-.1, .8, -.6), (-.5, -.6, -.6)))
    c.k(.55, "linear", curlR=(50, 62, -82, 72, 74), bell=(-17, -12, 14))
    c.hands(.65, "strike", R=hand("R", (1.0, 4.7, -8.0), (-.1, -.12, -1), (-.2, -1, .1)), L=hand("L", (-6.2, 7.6, 1.0)))
    c.k(.65, "snap", curlR=(30, 40, 34, 56, 60))
    c.hands(.80, "out", R=hand("R", (-.2, 4.0, -8.8), (-.3, -.3, -1), (-.3, -1, .3)))
    c.k(.80, curlR=(10, 18, 52, 30, 34)).k(.86, "out", bell=(9, 7, -4))
    c.hands(1.02, "inout", R=hand("R", (.3, 4.5, -8.2), (-.2, -.45, -1), (-.3, -1, .4)))
    c.k(1.18, bell=(-5, -3, 2))
    settle(c, 1.02, 1.6)
    return c.mark("glint", .45).mark("release", .55).mark("hit1", .65).mark("trail_on", .55).mark("trail_off", .80).mark("recover", .80)


def clap_open(c, t, ease, wide, y, z, curl=SPLAYED):
    h = both((-wide, y, z), (-.32, .95, -.15), (.5, .1, -1))
    c.hands(t, ease, **h)
    c.k(t, ease, curlL=curl, curlR=curl)


def clap_shut(c, t, ease, y, z, gap=.62):
    c.hands(t, ease, **both((-gap, y, z), (.16, .08, -1), (1, 0, .05)))
    c.k(t, ease, curlL=(8, -6, -8, -6, -8), curlR=(8, -6, -8, -6, -8))


def clap():
    c = start(Clip("attack_clap", 2.2, zone=9))
    clap_open(c, .30, "inout", 7.0, 7.4, -2.4, CUPPED)
    clap_open(c, .66, "out", 9.0, 5.4, -6.4)
    clap_open(c, .80, "linear", 9.5, 5.6, -6.2)
    c.k(.66, "out", bell=(-13, 0, 0), root=(0, .5, .3)).k(.80, "linear", bell=(-15, 0, 0))
    clap_shut(c, .933, "strike", 4.4, -8.4)
    c.k(.933, "strike", root=(0, -.3, -.4))
    clap_shut(c, 1.0, "out", 4.5, -8.6, 1.15)
    clap_shut(c, 1.07, "in", 4.4, -8.5, .75)
    clap_shut(c, 1.30, "inout", 4.3, -8.3, .9)
    c.k(1.10, "out", bell=(15, 0, 0)).k(1.45, bell=(-8, 0, 0)).k(1.75, bell=(3, 0, 0))
    settle(c, 1.30, 2.2)
    return c.mark("release", .80).mark("hit1", .933).mark("trail_on", .80).mark("trail_off", 1.0).mark("recover", 1.2)


def palm():
    c = start(Clip("attack_palm", 2.5, zone=9))
    flat_f, flat_p = (0, -.08, -1), (0, -1, 0)
    c.hands(.20, "out", R=hand("R", (5.2, 9.2, -2.0), (0, -.6, -1), (0, -1, .5)), L=hand("L", (-5.6, 6.4, .6)))
    c.hands(.50, "inout", R=hand("R", (2.3, 12.6, -6.4), flat_f, flat_p))
    c.k(.50, curlR=SPLAYED, bell=(-10, -6, -5), root=(0, .2, .2))
    # it waits, and drums once, and waits
    c.hands(.82, "out", R=hand("R", (2.1, 13.3, -6.8), (0, .12, -1), (0, -1, -.12)))
    c.k(.64, curlR=(10, 46, -10, -12, -16)).k(.73, curlR=(-10, -12, 48, -10, -16)).k(.82, curlR=(-14, -14, -14, 46, 40)).k(.92, curlR=SPLAYED)
    c.hands(1.0, "inout", R=hand("R", (2.05, 13.6, -6.6), (0, .22, -1), (0, -1, -.22)))
    c.k(1.0, "linear", bell=(-14, -8, -7))
    c.hands(1.117, "strike", R=hand("R", (1.3, .72, -7.6), (0, 0, -1), flat_p))
    c.k(1.117, "strike", curlR=(-6, -10, -10, -10, -10), root=(0, -.5, -.3))
    c.hands(1.20, "out", R=hand("R", (1.3, 1.25, -7.55), (0, -.05, -1), flat_p))
    c.hands(1.28, "in", R=hand("R", (1.3, .72, -7.5), (0, 0, -1), flat_p))
    c.hands(1.70, "linear", R=hand("R", (1.3, .72, -7.4), (0, 0, -1), flat_p))
    c.k(1.70, curlR=(12, 14, 16, 18, 20))
    c.k(1.30, "out", bell=(17, 7, 4)).k(1.62, bell=(-6, 2, 0)).k(1.90, bell=(5, 0, 0))
    c.hands(1.98, "in", R=hand("R", (2.4, 2.6, -5.6), (0, -.8, -1), (0, -1, .8)))
    settle(c, 1.70, 2.5)
    return c.mark("release", 1.0).mark("hit1", 1.117).mark("shadow", .50).mark("trail_on", 1.0).mark("trail_off", 1.15).mark("recover", 1.4)


def drag():
    c = start(Clip("attack_drag", 2.1, zone=8))
    flat_p = (0, -1, 0)
    c.hands(.18, "out", R=hand("R", (7.2, 7.8, -1.2), (.2, -1, -.4)), L=hand("L", (-5.8, 7.9, .6)))
    c.hands(.42, "in", R=hand("R", (7.6, .72, -3.6), (.45, 0, -1), flat_p))
    c.k(.42, "in", curlR=(0, 8, 8, 8, 8), bell=(-4, -10, -14), root=(.3, -.3, 0))
    # the fingers drum on the stone
    for t, curl in ((.48, (0, -40, 8, 8, 8)), (.52, (0, 8, -40, 8, 8)), (.56, (0, 8, 8, -40, 8)), (.60, (0, 8, 8, 8, -40)), (.66, (0, 14, 14, 14, 14))):
        c.k(t, "linear", curlR=curl)
    c.hands(.70, "linear", R=hand("R", (8.4, .72, -3.3), (.7, 0, -1), flat_p))
    c.k(.70, "linear", bell=(-4, -13, -17))
    c.hands(.75, "in", R=hand("R", (5.6, .72, -6.4), (.35, 0, -1), flat_p))
    c.hands(.80, "linear", R=hand("R", (1.0, .72, -8.0), (.15, 0, -1), flat_p))
    c.hands(.86, "linear", R=hand("R", (-3.4, .72, -7.0), (.05, 0, -1), flat_p))
    c.hands(.93, "out", R=hand("R", (-6.2, .9, -4.4), (-.1, 0, -1), flat_p), L=hand("L", (-8.0, 8.6, .8)))
    c.k(.75, "linear", curlR=(24, 30, 32, 34, 36))
    c.hands(1.10, "out", R=hand("R", (-6.0, 2.4, -2.6), (-.5, -.5, -1), (-.3, -1, .2)))
    c.k(1.08, "out", bell=(6, 14, 18), root=(-.5, .1, 0)).k(1.45, bell=(-2, -6, -8)).k(1.78, bell=(1, 2, 3))
    c.hands(1.45, R=hand("R", (0, 5.2, -5.4), (0, -1, -.4)))
    settle(c, 1.45, 2.1)
    return c.mark("drum", .45).mark("release", .70).mark("hit1", .80).mark("trail_on", .70).mark("trail_off", .95).mark("recover", 1.0)


def ring_pose(c, t, ease, wide=6.3, y=9.4, z=-.6, curl=SPLAYED):
    c.hands(t, ease, **both((-wide, y, z), (-.7, -.35, -.6), (.1, -.5, -1)))
    c.k(t, ease, curlL=curl, curlR=curl)


def toll():
    c = start(Clip("attack_toll", 2.4, zone=10))
    ring_pose(c, .30, "inout", 5.6, 8.0, -.2, CUPPED)
    ring_pose(c, .70, "out", 6.6, 10.0, .2)
    ring_pose(c, .86, "linear", 6.75, 10.2, .25)
    c.k(.14, bell=(7, 0, 0)).k(.70, "inout", bell=(-35, 0, 0), root=(0, .35, .5), flare=-4)
    c.k(.86, "linear", bell=(-38, 0, 0), tongue=(-6, 0, 1))
    c.k(.55, tongue=(14, 0, 1)).k(.90, "linear", tongue=(-22, 0, 1))
    c.k(1.0, "strike", bell=(30, 0, 0), root=(0, -.25, -.5), tongue=(24, 0, 1))
    ring_pose(c, 1.0, "strike", 5.4, 7.2, -1.8, (10, 22, 26, 28, 30))
    c.k(1.07, "linear", tongue=(20, 0, 1)).k(1.12, "out", bell=(37, 0, 0), flare=26)
    c.k(1.40, "inout", bell=(-17, 0, 0), tongue=(-20, 0, 1)).k(1.70, bell=(10, 0, 0), tongue=(14, 0, .6), flare=0)
    c.k(1.98, bell=(-4, 0, 0), tongue=(0, 0, 0))
    ring_pose(c, 1.35, "inout", 5.9, 7.8, -1.2, CUPPED)
    settle(c, 1.35, 2.4)
    return c.mark("release", .86).mark("stroke1", 1.0).mark("hit1", 1.0).mark("recover", 1.25)


def under():
    c = start(Clip("attack_under", 3.4, zone=0))
    ring_pose(c, .16, "out", 5.4, 6.4, -.4, CUPPED)
    c.k(.16, "inout", root=(0, -.8, 0), bell=(2, 0, 0))
    ring_pose(c, .70, "inout", 7.0, 14.2, .5)
    c.k(.70, "inout", root=(0, 6.6, 0), bell=(-6, 0, 0), flare=-6)
    c.k(.84, root=(0, 7.0, 0), bell=(5, 0, -4)).k(.95, "inout", root=(0, 7.25, 0), bell=(-3, 0, 3))
    ring_pose(c, .95, "linear", 7.4, 14.8, .6)
    c.k(1.083, "linear", sit=0)
    c.k(1.083, "strike", root=(0, -4.55, 0), bell=(0, 0, 0), tongue=(0, 0, 0))
    c.k(1.10, "linear", sit=1)
    c.hands(1.10, "strike", **both((-6.4, .72, -1.4), (-.4, 0, -1), DOWN))
    c.k(1.10, "out", curlL=SPLAYED, curlR=SPLAYED)
    # it bounces on its rim, then tips back and shows the clapper
    c.k(1.17, "out", sit=0, root=(0, -3.85, 0), bell=(-3, 0, 4))
    c.k(1.27, "in", sit=1, root=(0, -4.4, 0), bell=(1, 0, -2))
    c.k(1.55, "out", bell=(24, 0, 3), tongue=(-24, 0, 1), sit=1)
    c.k(1.80, bell=(20, 0, -3), tongue=(-8, 4, 1))
    c.k(2.10, bell=(23, 0, 2), tongue=(-22, -3, 1))
    c.k(2.45, "inout", bell=(20, 0, -1), tongue=(-16, 0, 1), sit=1, root=(0, -4.2, 0))
    c.hands(2.35, "linear", **both((-6.4, .72, -1.4), (-.4, 0, -1), DOWN))
    c.k(2.35, "linear", curlL=SPLAYED, curlR=SPLAYED)
    c.hands(2.70, "inout", **both((-6.0, 2.6, -2.0), (-.2, -.6, -1), (0, -1, .5)))
    c.k(2.60, curlL=(20, 40, 46, 48, 50), curlR=(20, 40, 46, 48, 50))
    c.k(2.85, "in", sit=0, root=(0, -1.6, 0), bell=(-9, 0, 0))
    settle(c, 2.85, 3.4)
    c.k(3.12, "out", root=(0, .55, 0), bell=(6, 0, 0))
    return c.mark("release", .95).mark("hit1", 1.083).mark("stroke1", 1.083).mark("open", 1.55).mark("recover", 2.45)


def tolls(name, seconds, strokes, releases):
    """Phase 2: the swings come one after another, each back swing seen before its ring."""
    c = start(Clip(name, seconds, zone=10))
    ring_pose(c, .28, "inout", 5.8, 8.2, -.2, CUPPED)
    c.k(.12, bell=(8, 0, 0))
    last = len(strokes) - 1
    for i, (release, hit) in enumerate(zip(releases, strokes)):
        side = (0, 7, -7)[i] if len(strokes) > 2 else (0, 8)[i]
        deep = -36 - (4 if i == last else 0)
        back = release - .12 if i == 0 else release - .10
        c.k(back, "inout", bell=(deep, 0, side), root=(0, .35 + .15 * i, .4), flare=-4)
        c.k(release, "linear", bell=(deep - 3, 0, side * 1.1), tongue=(-23, 0, 1))
        ring_pose(c, back, "out", 6.4 + .5 * i, 9.6 + .8 * i, .2)
        ring_pose(c, release, "linear", 6.55 + .5 * i, 9.8 + .8 * i, .25)
        c.k(hit, "strike", bell=(31 + (5 if i == last else 0), 0, -side), root=(0, -.3, -.5), tongue=(24, 0, 1))
        ring_pose(c, hit, "strike", 5.2, 6.8 - .3 * i, -2.0, (10, 24, 28, 30, 32))
        c.k(hit + .10, "out", bell=(37, 0, -side), flare=24, tongue=(18, 0, 1))
        c.mark(f"stroke{i + 1}", hit).mark(f"hit{i + 1}", hit)
    end = strokes[-1]
    c.k(end + .42, bell=(-19, 0, 0), tongue=(-18, 0, 1), flare=0).k(end + .72, bell=(11, 0, 0), tongue=(12, 0, .5))
    c.k(end + 1.0, bell=(-4, 0, 0), tongue=(0, 0, 0))
    ring_pose(c, end + .40, "inout", 5.8, 7.6, -1.2, CUPPED)
    settle(c, end + .40, seconds)
    return c.mark("release", releases[0]).mark("recover", end + .30)


def clap2():
    c = start(Clip("attack_clap2", 2.9, zone=9))
    clap_open(c, .26, "inout", 6.4, 6.8, -3.0, CUPPED)
    clap_open(c, .58, "out", 7.6, 4.6, -6.6)
    clap_open(c, .70, "linear", 8.0, 4.7, -6.5)
    c.k(.58, "out", bell=(-9, 8, 0)).k(.70, "linear", bell=(-11, 9, 0))
    clap_shut(c, .833, "strike", 4.0, -8.4)
    clap_shut(c, .90, "out", 4.1, -8.5, 1.1)
    c.k(1.0, "out", bell=(11, -5, 0))
    # the same again, you think; it goes up instead and waits
    clap_open(c, 1.22, "inout", 7.2, 8.6, -6.0)
    clap_open(c, 1.38, "out", 9.8, 10.6, -5.0)
    clap_open(c, 1.467, "linear", 10.1, 10.9, -4.9)
    c.k(1.38, "out", bell=(-18, 0, 0), root=(0, .8, .4)).k(1.467, "linear", bell=(-20, 0, 0))
    clap_shut(c, 1.60, "strike", 4.4, -8.8, .55)
    c.k(1.60, "strike", root=(0, -.5, -.6))
    clap_shut(c, 1.68, "out", 4.6, -9.0, 1.4)
    clap_shut(c, 1.76, "in", 4.4, -8.8, .7)
    clap_shut(c, 2.0, "inout", 4.3, -8.6, .9)
    c.k(1.80, "out", bell=(21, 0, 0)).k(2.18, bell=(-9, 0, 0)).k(2.50, bell=(4, 0, 0))
    settle(c, 2.0, 2.9)
    c.mark("release", .70).mark("hit1", .833).mark("release2", 1.467).mark("hit2", 1.60)
    return c.mark("trail_on", .70).mark("trail_off", 1.70).mark("recover", 1.9)


LIMP_L = hand("L", (-5.3, .75, -2.6), (-.5, 0, -1), (.25, 1, 0))
LIMP_R = hand("R", (5.9, .85, .2), (.9, 0, -.45), (-.2, .9, .4))
# dead, the bell lies on its side between them
FALLEN_L = hand("L", (-7.0, .75, -3.2), (-.7, 0, -1), (.25, 1, 0))
FALLEN_R = hand("R", (8.4, .85, -3.8), (1, 0, -.6), (-.2, .9, .4))


def broken(c, t, ease, pitch, roll):
    c.k(t, ease, bell=(pitch, 0, roll), sit=1, root=(0, -4.0, 0))


def kneel():
    """Posture broken: it drops onto its rim, the hands lie where they fall."""
    c = start(Clip("kneel", 5.0))
    c.k(.08, "out", bell=(-14, 8, -6), root=(0, .9, 0), flare=-8)
    c.hands(.10, "out", **both((-6.6, 8.6, -.8), (-.3, -.6, -.7), (0, -.4, 1)))
    c.k(.08, "linear", sit=0)
    broken(c, .30, "in", 6, 16)
    c.k(.30, "in", tongue=(-24, 14, 1))
    c.hands(.36, "in", L=LIMP_L)
    c.hands(.44, "in", R=LIMP_R)
    c.k(.36, curlL=(10, 30, 38, 44, 50)).k(.44, curlR=(24, 14, 30, 40, 48))
    c.k(.42, "out", sit=0, root=(0, -3.35, 0), bell=(-2, 0, 24))
    broken(c, .56, "in", 8, 17)
    broken(c, .86, "inout", -4, 25)
    broken(c, 1.20, "inout", 6, 18)
    broken(c, 1.60, "inout", 1, 22)
    broken(c, 2.0, "inout", 4, 20)
    for i, t in enumerate((2.6, 3.2, 3.8, 4.4, 5.0)):
        broken(c, t, "inout", 3 + (-1) ** i * 3.2, 21 - (-1) ** i * 2.5)
    c.k(.62, tongue=(14, -10, 1)).k(1.0, tongue=(-10, 12, 1)).k(1.5, tongue=(6, -4, 1)).k(2.2, tongue=(-2, 8, 1))
    c.k(2.6, "linear", curlR=(24, 14, 30, 40, 48)).k(2.7, "out", curlR=(24, -38, 30, 40, 48)).k(2.9, curlR=(24, 14, 30, 40, 48))
    c.k(3.5, "linear", curlL=(10, 30, 38, 44, 50)).k(3.8, "out", curlL=(30, 62, 66, 70, 72)).k(4.3, "in", curlL=(10, 30, 38, 44, 50))
    return c.mark("stroke1", .30).mark("stroke2", .56).mark("fall", .30)


def rise():
    c = Clip("rise", 1.7)
    broken(c, 0, "linear", 3, 21)
    c.hands(0, "linear", L=LIMP_L, R=LIMP_R)
    c.k(0, "linear", curlL=(10, 30, 38, 44, 50), curlR=(24, 14, 30, 40, 48), tongue=(-2, 8, 1), flare=0)
    # a finger, then a hand, then the other; the bell is last
    c.k(.18, "out", curlL=(-20, -20, -20, -20, -20)).k(.34, curlL=(40, 70, 76, 78, 74))
    c.hands(.40, "out", L=hand("L", (-5.6, 3.6, -3.0), (0, -1, -.3), (0, 0, 1)))
    c.hands(.62, "out", R=hand("R", (5.6, 4.0, -1.6), (.1, -1, -.2), (0, 0, 1)))
    c.k(.55, "out", curlR=(40, 70, 76, 78, 74))
    broken(c, .48, "inout", -8, 26)
    c.k(.72, "inout", sit=0, root=(0, -2.6, 0), bell=(16, -8, -10))
    c.k(1.08, "out", root=(0, .8, 0), bell=(-15, 5, 7), flare=34, tongue=(0, 0, 0))
    c.k(1.38, bell=(8, -2, -3), root=(0, -.2, 0))
    ring_pose(c, 1.05, "out", 6.2, 8.8, -.8)
    settle(c, 1.05, 1.7)
    return c.mark("stroke1", 1.08)


def pinned_fn(u):
    """Under a finisher: thrown back on its rim, mouth and crack towards whoever strikes, hands flat and shuddering."""
    shake = sin(2 * pi * u * 7)
    return {"bell": (20 + 1.6 * shake, 2.5 * sin(2 * pi * u * 5), 9 + 1.2 * sin(2 * pi * u * 6)), "sit": (1,), "root": (0, -4.0, .3),
            "handL": hand("L", (-6.6, .75, -.6), (-1, 0, -.35), (0, 1, 0)), "handR": hand("R", (6.6, .75, -.6), (1, 0, -.35), (0, 1, 0)),
            "curlL": tuple(14 + 22 * max(0, sin(2 * pi * u * 2 + i)) for i in range(5)),
            "curlR": tuple(14 + 22 * max(0, sin(2 * pi * u * 3 + i)) for i in range(5)),
            "tongue": (-18 + 5 * shake, 4 * sin(2 * pi * u * 4), 1)}


def flinch(name):
    """The bell rings off its note: it twists and shivers, the clapper clacks wide."""
    c = start(Clip(name, .65))
    base = idle_fn(0)
    for t, b, tg in ((.06, (-19, 18, -14), (16, 12)), (.12, (-3, -17, 13), (-20, -14)), (.18, (-15, 13, -11), (15, 16)),
                     (.25, (2, -11, 8), (-12, -10)), (.33, (-7, 8, -5), (8, 6)), (.43, (2, -4, 2), (-4, -3))):
        c.k(t, "inout", bell=b, tongue=(tg[0], tg[1], 1))
    c.k(.06, "out", root=(0, .35, 1.0))
    c.hands(.09, "out", **both((-7.1, 8.6, .9), (-.6, -.7, .1)))
    c.hands(.24, "inout", **both((-4.6, 6.6, -.4), (.1, -1, -.2)))
    c.k(.09, "out", curlL=SPLAYED, curlR=SPLAYED)
    for n in ("handL", "handR", "curlL", "curlR"):
        c.k(.65, "inout", **{n: base[n]})
    c.k(.65, root=base["root"], bell=base["bell"], tongue=(0, 0, 0))
    return c.mark("stroke1", .06)


def sleep_fn(u):
    """Set down on the floor as if nobody had rung it for a hundred years."""
    return {"bell": (-3 + .5 * wave(u), 0, 7), "sit": (1,), "root": (0, -4.3, 0), "still": (1,),
            "handL": hand("L", (-5.4, .72, -2.2), (.1, 0, -1), DOWN), "handR": hand("R", (5.2, .72, -1.4), (-.25, 0, -1), DOWN),
            "curlL": (10, 16, 18, 22, 24), "curlR": (14, 20 + 8 * max(0, wave(u, 1)), 22, 26, 30)}


def wake():
    c = Clip("wake", 2.8)
    s = sleep_fn(0)
    for n in ("handL", "handR", "curlL", "curlR", "bell", "root"):
        c.k(0, "linear", **{n: s[n]})
    c.k(0, "linear", sit=1, tongue=(0, 0, 1), flare=0, still=1)
    c.k(.30, "out", curlR=(14, -36, 22, 26, 30)).k(.42, "in", curlR=(14, 30, 22, 26, 30))
    c.k(.55, "inout", tongue=(-18, 0, 1), still=1).k(.75, "in", tongue=(22, 0, 1)).k(1.05, "inout", tongue=(-23, 0, 1))
    c.k(1.30, "in", tongue=(24, 0, 1), still=0)
    c.k(.42, "linear", bell=(-3, 0, 7)).k(.55, "out", bell=(-8, 0, 13)).k(.75, "in", bell=(5, 0, 1)).k(.92, "out", bell=(10, 0, 14))
    c.k(1.10, "inout", bell=(-7, 0, -2)).k(1.30, "linear", bell=(6, -4, 11)).k(1.45, "out", bell=(9, 4, -6))
    c.hands(.95, "linear", L=s["handL"], R=s["handR"])
    c.hands(1.30, "out", R=hand("R", (5.8, 5.4, -3.0), (0, -1, -.3), (0, 0, 1)))
    c.hands(1.60, "out", L=hand("L", (-6.0, 6.2, -2.6), (0, -1, -.3), (0, 0, 1)))
    c.k(1.45, "linear", sit=1, root=(0, -4.3, 0))
    c.k(2.10, "inout", sit=0, root=(0, .7, 0), bell=(-32, 0, 0), flare=30, tongue=(-22, 0, 1))
    ring_pose(c, 2.05, "inout", 6.6, 10.0, -.4)
    c.k(2.25, "strike", bell=(30, 0, 0), tongue=(24, 0, 1), root=(0, -.1, 0))
    ring_pose(c, 2.25, "strike", 5.4, 7.0, -1.8, CUPPED)
    c.k(2.55, bell=(-13, 0, 0), tongue=(-10, 0, .5), flare=4)
    settle(c, 2.45, 2.8)
    return c.mark("stroke1", .75).mark("stroke2", 1.30).mark("stroke3", 2.25)


def roar():
    """The crack gives: it tolls three times at itself and the leaf of bronze swings out."""
    c = start(Clip("roar", 2.4, own=True))
    c.k(0, "linear", leaf=0)
    ring_pose(c, .35, "out", 5.8, 8.6, -.4, FIST)
    c.k(.35, bell=(-22, 0, -8), tongue=(-20, 0, 1))
    c.k(.50, "strike", bell=(20, 0, 8), tongue=(24, 6, 1), leaf=10)
    c.k(.78, bell=(-26, 0, 10), tongue=(-22, 0, 1), leaf=7)
    c.k(.98, "strike", bell=(24, 0, -10), tongue=(24, -8, 1), leaf=24)
    ring_pose(c, 1.20, "inout", 4.6, 8.0, -2.4, FIST)
    c.k(1.32, "inout", bell=(-34, 0, 0), tongue=(-24, 0, 1), leaf=18, root=(0, .9, .4))
    c.k(1.46, "linear", bell=(-37, 0, 0), leaf=17)
    c.k(1.58, "strike", bell=(34, 0, 0), tongue=(24, 0, 1), leaf=52, root=(0, -.3, -.3))
    ring_pose(c, 1.58, "strike", 7.4, 9.6, -.6)
    c.k(1.68, "out", leaf=44, flare=34).k(1.80, leaf=40).k(1.88, bell=(-16, 0, 0), tongue=(-12, 0, .6))
    c.k(2.12, bell=(7, 0, 0), flare=4)
    ring_pose(c, 1.90, "out", 7.0, 9.0, -.8)
    settle(c, 1.90, 2.4)
    c.k(2.4, leaf=38)
    return c.mark("stroke1", .50).mark("stroke2", .98).mark("stroke3", 1.58)


def phase2():
    c = Clip("phase2", 4.0, fn=lambda u: {"leaf": (38 + 4 * wave(u, 2) + 1.5 * wave(u, 7),)})
    c.only = ("BellLeaf",)
    return c


def death(name, seconds, full):
    """The clapper keeps going after everything else has stopped, strikes once more, and stops."""
    c = start(Clip(name, seconds, own=True))
    c.k(0, "linear", leaf=38, still=0)
    if not full:
        c.k(.12, "out", bell=(-24, 0, 10), root=(0, .9, 0), tongue=(-22, 0, 1))
        c.hands(.14, "out", **both((-7.0, 9.0, -1.0), (-.6, .2, -.8), (0, -.3, -1)))
        c.k(.14, curlL=SPLAYED, curlR=SPLAYED)
        c.k(.14, "linear", sit=0)
        c.k(.45, "in", sit=1, root=(0, -4.0, 0), bell=(10, 0, 18), tongue=(20, 0, 1), leaf=48)
        c.k(.56, "out", sit=0, root=(0, -3.4, 0), bell=(-4, 0, 30))
        c.k(.90, "in", sit=1, bell=(-12, 0, 66), tongue=(0, 0, 1), still=1)
        c.hands(.55, "in", L=FALLEN_L)
        c.hands(.62, "in", R=FALLEN_R)
        return c.mark("stroke1", .45)
    # it tries to stay up twice
    c.k(.20, "out", bell=(-30, 0, 8), root=(0, 1.0, 0), tongue=(-22, 0, 1), flare=-6)
    c.hands(.28, "out", **both((-7.4, 10.0, -.8), (-.7, .3, -.6), (0, -.3, -1)))
    c.k(.28, curlL=SPLAYED, curlR=SPLAYED)
    c.k(.42, "strike", bell=(26, 0, -8), tongue=(24, 0, 1))
    c.k(.80, "inout", bell=(-20, 0, 6), tongue=(-20, 0, 1), root=(0, -1.6, 0))
    c.k(.95, "strike", bell=(16, 0, -4), tongue=(23, 0, 1))
    c.k(1.25, "out", root=(0, -.2, 0), bell=(-13, 0, 4), tongue=(-18, 0, 1), flare=18, leaf=50)
    ring_pose(c, 1.25, "inout", 5.0, 8.6, -2.4, FIST)
    c.k(1.25, "linear", sit=0)
    c.k(1.55, "in", sit=1, root=(0, -4.0, 0), bell=(8, 0, 12), tongue=(20, 6, 1), flare=0)
    c.hands(1.50, "in", L=FALLEN_L)
    c.k(1.50, curlL=(10, 30, 38, 44, 50))
    c.hands(1.70, "linear", R=hand("R", (5.6, 7.6, -2.6), (-.3, .2, -1), (-.3, -1, 0)))
    c.k(1.72, "out", sit=0, root=(0, -3.2, 0), bell=(-7, 0, 20), tongue=(-14, -8, 1))
    c.k(2.02, "in", sit=1, bell=(4, 0, 26), tongue=(12, 10, 1))
    # the other hand reaches for the rope, and falls
    c.hands(2.25, "inout", R=hand("R", (3.6, 4.6, -4.6), (-.4, -.3, -1), (-.3, -1, .1)))
    c.k(2.25, curlR=(20, 10, 12, 16, 20))
    c.hands(2.75, "in", R=FALLEN_R)
    c.k(2.75, "in", curlR=(24, 14, 30, 40, 48))
    c.k(2.50, sit=1, bell=(-6, 6, 40), tongue=(-12, -4, 1))
    c.k(3.05, "in", sit=1, bell=(-18, 16, 74), tongue=(10, 6, 1), leaf=60)
    c.k(3.18, "out", sit=.9, bell=(-16, 16, 68), tongue=(2, 2, 1))
    c.k(3.34, "in", sit=1, bell=(-18, 17, 75))
    c.k(3.60, "inout", tongue=(-21, 0, 1), still=0).k(3.80, "in", tongue=(23, 0, 1), still=1)
    c.k(3.95, "out", tongue=(19, 0, 1)).k(4.4, "linear", tongue=(19, 0, 1))
    c.k(4.4, "linear", bell=(-18, 17, 75), sit=1, leaf=60)
    return c.mark("stroke1", .42).mark("stroke2", .95).mark("stroke3", 1.55).mark("stroke4", 3.80).mark("fall1", 3.05)


def all_clips():
    loops = [Clip("idle", 4.0, fn=idle_fn),
             Clip("walk", 2.4, fn=drift(0, -1, 14, 1, haul=1.5)), Clip("run", 1.6, fn=drift(0, -1.5, 9, 1)),
             Clip("walk_back", 2.4, fn=drift(0, 1, 8, 1, haul=1.2)), Clip("walk_left", 2.4, fn=drift(-1, 0, 9, 1, haul=1.2)),
             Clip("walk_right", 2.4, fn=drift(1, 0, 9, 1, haul=1.2)), Clip("sleep", 4.0, fn=sleep_fn)]
    return loops + [
        wake(), flick(), clap(), palm(), drag(), toll(), under(),
        tolls("attack_toll2", 2.8, (.85, 1.55), (.75, 1.41)), tolls("attack_toll3", 3.6, (1.05, 1.70, 2.35), (.95, 1.58, 2.23)), clap2(),
        flinch("stagger"), flinch("hit_light_front"), flinch("hit_heavy_front"),
        kneel(), rise(), Clip("pinned", 1.0, fn=pinned_fn), roar(), phase2(), death("death", .9, False), death("death_full", 4.4, True)]


# ---------------------------------------------------------------- the stored form

def mix(a, b, x):
    return R.add(R.mul(a, 1 - x), R.mul(b, x))


def store(clip, frames):
    """Like skeleton.store, with the travel of the hands (MobClip's at) on the same frames as their turns."""
    raw = {"length": round(clip.length / 60, 4), "fps": 60, "marks": {n: round(f / 60, 4) for n, f in clip.marks.items()}, "joints": {}, "at": {}}
    names = [n for n in SKELETON.names if clip.only is None or n in clip.only]
    for n in names:
        quats = []
        for f in frames:
            q = f[n].quat()
            if quats and sum(i * j for i, j in zip(quats[-1], q)) < 0:
                q = tuple(-c for c in q)
            quats.append(q)
        room = 1.2 if n.startswith("Rag") or n == "Trail" else 0.5 if n[:-1] in FINGERS else 0.3
        keep = set(C._thin(quats, R.slerp, R.quat_angle, lambda a, b: R.quat_angle(a, b) > C.WIDEST, [room] * len(quats)))
        places = [f[n].p for f in frames]
        moves = n in ("HandL", "HandR")
        if moves:
            keep |= set(C._thin(places, mix, lambda a, b: R.size(R.sub(a, b)) / .02, lambda a, b: False))
        keep = sorted(keep)
        if len(keep) == 1 and R.quat_angle(quats[0], (0, 0, 0, 1)) < 0.1 and not moves and clip.only is None:
            continue
        raw["joints"][n] = [v for i in keep for v in [i] + [round(c * C.QUAT) for c in quats[i]]]
        if moves:
            raw["at"][n] = [v for i in keep for v in [i] + [round(c * C.STUDS) for c in places[i]]]
    places = [(0, 0, 0) if clip.only else f["Root"].p for f in frames]
    keep = C._thin(places, mix, lambda a, b: R.size(R.sub(a, b)) / .012, lambda a, b: False)
    raw["root"] = [v for i in keep for v in [i] + [round(c * C.STUDS) for c in places[i]]]
    return raw


def files(raws):
    S.WHOLE = 120000
    texts = S.files(KIND, {k: {x: y for x, y in v.items() if x != "at"} for k, v in raws.items()})
    for name, text in texts.items():
        text = text.replace("generated by art/mobs/animate.py from", "generated by")
        for clip, raw in raws.items():
            head = f"\t{clip} = {{\n"
            if raw["at"] and head in text:
                line = "\t\tat = {\n" + "".join(f'\t\t\t{j} = "{C.text(v, 3)}",\n' for j, v in raw["at"].items()) + "\t\t},\n"
                text = text.replace(head, head + line, 1)
        texts[name] = text
    return texts


def replay(raw, f):
    """What the game draws at a frame: joint -> CF."""
    out = {}
    for n in SKELETON.names:
        flat = raw["joints"].get(n)
        if not flat:
            out[n] = CF()
            continue
        a, b, x = C._flat(flat, 5, f)
        cf = R.from_quat(R.slerp(flat[a + 1:a + 5], flat[b + 1:b + 5], x) if x else flat[a + 1:a + 5])
        move = raw["at"].get(n)
        if move:
            a, b, x = C._flat(move, 4, f)
            cf = cf.at(tuple((p + (q - p) * x) / 1000 for p, q in zip(move[a + 1:a + 4], move[b + 1:b + 4])))
        out[n] = cf
    a, b, x = C._flat(raw["root"], 4, f)
    out["Root"] = CF(tuple((p + (q - p) * x) / 1000 for p, q in zip(raw["root"][a + 1:a + 4], raw["root"][b + 1:b + 4])))
    return out


# ---------------------------------------------------------------- numbers

def tip(part):
    pivot = next(p for n, _, c, p in SKELETON.joints if c == part)
    return max(POINTS[part], key=lambda q: R.size(R.sub(q, pivot)))


TRACKED = {"R": ("MiddleR", tip("MiddleR")), "L": ("MiddleL", tip("MiddleL")), "lip": ("Bell", min(POINTS["Bell"], key=lambda q: q[1] + q[2] * .3))}


def measure(name, clip, raw):
    bodies = [posed(replay(raw, f)) for f in range(clip.length + 1)]
    lows = {p: min((lowest(b, [p]), f) for f, b in enumerate(bodies)) for p in POINTS}
    under = [f"{p} {v:.2f} at f{f}" for p, (v, f) in lows.items() if v < -.12]
    size = sum(len(j) // 5 for j in raw["joints"].values())
    print(f"{name:18s} {raw['length']:.2f} s {size:4d} keys  " + " ".join(f"{n}={v}" for n, v in raw["marks"].items() if n != "own"))
    if under:
        print("    !! under the floor: " + ", ".join(under))
    track = {k: [b[p].point(q) for b in bodies] for k, (p, q) in TRACKED.items()}
    speed = {k: [R.size(R.sub(v[f], v[f - 1])) * 60 for f in range(1, len(v))] for k, v in track.items()}
    for mark, at in clip.marks.items():
        if not mark.startswith("hit") or not name.startswith("attack"):
            continue
        best = max(speed, key=lambda k: max(speed[k][max(at - 8, 0):at]))
        peak = max(speed[best][max(at - 8, 0):at])
        fast = 0
        while at - fast - 1 >= 0 and speed[best][at - fast - 1] > peak * .35:
            fast += 1
        where = track[best][at]
        after = sum(speed[best][at + 3:at + 9]) / 6
        print(f"    {mark}: {best} {peak:.0f} studs/s, {fast} frames at 60 fast, after it {after:.0f}; "
              f"at contact x={where[0]:.1f} y={where[1]:.1f} forward={-where[2]:.1f}")
    if clip.loop:
        a, b = replay(raw, 0), replay(raw, clip.length)
        seam = max(R.quat_angle(a[n].quat(), b[n].quat()) for n in SKELETON.names)
        jump = max(R.size(R.sub(a[n].p, b[n].p)) for n in a)
        if seam > .8 or jump > .03:
            print(f"    !! the loop jumps by {seam:.1f} degrees, {jump:.2f} studs")


# ---------------------------------------------------------------- strips

def inside(args):
    import bpy
    from mathutils import Matrix, Vector

    import look
    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(MODEL, KIND + ".blend"))
    look.stage(back=(.50, .56, .62))
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 6
    objects = {p: s.objects[p] for p in CARD["parts"]}
    for o in list(s.collection.objects):
        if o.type == "MESH" and o.name not in objects and not o.name.startswith("ground"):
            o.hide_render = True
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    man = stage.block_player()
    cam = look.camera((0, 0, 7), 0, 0, 80, ortho=20)
    cu = bpy.data.curves.new("label", "FONT")
    label = bpy.data.objects.new("label", cu)
    label.parent = cam
    s.collection.objects.link(label)
    cu.materials.append(look.plain("ink", (0.02, 0.02, 0.02)))
    cu.materials.append(look.plain("hot", (0.9, 0.12, 0.0), True))
    label.visible_shadow = False
    made = {c.name: c for c in all_clips()}
    size = 300
    for name in [a for a in args if a in made] or list(made):
        clip = made[name]
        raw = store(clip, build(clip))
        hits = sorted({f for k, f in clip.marks.items() if k.startswith("hit") and name.startswith("attack")})
        if clip.only:
            continue
        picks = [round(i * clip.length / 11) for i in range(12)]
        must = hits + [clip.marks["release"]] if "release" in clip.marks else hits
        for h in must[:7]:
            if h in picks:
                continue
            i = min(range(1, 11), key=lambda i: abs(picks[i] - h) + (999 if picks[i] in must else 0))
            picks[i] = h
        picks.sort()
        rows = {"front": [], "side": []}
        for f in picks:
            turns = replay(raw, f)
            if "own" not in clip.marks:
                turns["BellLeaf"] = CF()
            parts = posed(turns)
            for part, o in objects.items():
                cf = parts[part]
                o.matrix_world = M @ Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1))) @ M.inverted()
            for view, turn, down in (("front", 0, 10), ("side", -90, 6)):
                reach = 29.0 if name == "attack_under" else 21.0
                middle = (0, -3.5 if view == "side" and clip.zone is not None else 0, 7.2)
                stage.stand(man, (0, -(clip.zone if clip.zone else 9), 0) if view == "side" else (13, 0, 0), 0)
                man.hide_render = view == "front"
                look.camera(middle, turn, down, 80, ortho=reach)
                cu.body = f"{f / 60:.2f} " + " ".join(k for k, v in clip.marks.items() if v == f and k != "own")
                cu.size = reach * 0.06
                label.location = (-reach * 0.48, reach * 0.43, -5)
                label.matrix_parent_inverse = Matrix()
                for sp in cu.body_format:
                    sp.material_index = 1 if f in hits else 0
                rows[view].append(look.shoot(size, size))
        look.sheet([rows["front"][:6], rows["front"][6:], rows["side"][:6], rows["side"][6:]], f"{KIND}_{name}.jpg")


def main(args):
    if "--film" in args:
        import build as blender_build
        blender_build.blender(os.path.abspath(__file__), args[args.index("--film") + 1:])
        return
    raws = {}
    for clip in all_clips():
        raws[clip.name] = store(clip, build(clip))
        measure(clip.name, clip, raws[clip.name])
    if "--check" in args:
        return
    texts = files(raws)
    for name, text in texts.items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
    stylua = os.path.expanduser("~/.rokit/bin/stylua")
    if os.path.exists(stylua):
        subprocess.run([stylua, *(os.path.join(CLIPS, n + ".luau") for n in texts)], cwd=os.path.join(HERE, "..", ".."), check=True)
    old = len(texts) + 1
    while os.path.exists(os.path.join(CLIPS, f"{KIND}_{old}.luau")):
        os.remove(os.path.join(CLIPS, f"{KIND}_{old}.luau"))
        old += 1
    print(f"{KIND}: {len(raws)} clips, " + ", ".join(f"{n} {len(t)}" for n, t in texts.items()) + " characters")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        main(sys.argv[1:])
