"""The Silk Matron moves like a queen who cannot leave: the back half is tons that drag and arrive late, the front half is
fast, exact and curious, and the feelers are never still. Numbers: docs/combat/SILK_MATRON.md.

    python3 art/mobs/clips_silk_matron.py            src/shared/Data/MobClips/silk_matron*.luau and the measurements
    python3 art/mobs/clips_silk_matron.py --check    only the measurements
    python3 art/mobs/clips_silk_matron.py --film [clip ...]   strips of 12 frames, side and front: art/mobs/renders
    python3 art/mobs/clips_silk_matron.py --film --black   every attack's warning in black, side by side

Poses are written in Blender space (x her left, -y her front, z up): a positive x turn tips the front down, a positive y
turn rolls towards her right, a positive z turn swings her front to her right. Feet are places on the floor."""
import json
import os
import sys
from math import acos, atan2, cos, exp, pi, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skeleton as S  # noqa: E402
from skeleton import C, CF, R  # noqa: E402

KIND = "silk_matron"
MODEL = os.path.join(HERE, "..", "out", "creatures", KIND)
CLIPS = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))

with open(os.path.join(MODEL, KIND + ".rig.json")) as _f:
    CARD = json.load(_f)
with open(os.path.join(HERE, "work", KIND + ".points.json")) as _f:
    POINTS = json.load(_f)
SKELETON = S.Skeleton([(j["name"], j["parent"], j["child"], j["pivot"]) for j in CARD["joints"]])
PIVOT = SKELETON.pivot
BPIVOT = {j["name"]: tuple(j["pivot"]) for j in CARD["joints"]}
CHILD = {j["name"]: j["child"] for j in CARD["joints"]}
PARENT = {j["name"]: j["parent"] for j in CARD["joints"]}


def V(p):
    """Blender space to the clips' own."""
    return (-p[0], p[2], p[1])


def neg(p):
    return (-p[0], p[1], p[2])


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(*vs):
    return tuple(sum(x) for x in zip(*vs))


def mul(a, k):
    return tuple(x * k for x in a)


# ---------------------------------------------------------------- the legs

LEGS = {}
_TIPS = {"Fore": (5.9, -11.2, .25), "Mid": (11.6, -2.6, .15), "Hind": (11.4, 13.0, .15)}
_NAMES = {"Fore": ("ForeHip", "ForeElbow", "ForeWrist"), "Mid": ("MidHip", "MidKnee", "MidAnkle"),
          "Hind": ("HindHip", "HindKnee", "HindAnkle")}
for _leg, _j in _NAMES.items():
    for _side in "LR":
        _joints = tuple(n + _side for n in _j)
        _hip, _knee, _ankle = (BPIVOT[n] for n in _joints)
        _tip = _TIPS[_leg] if _side == "L" else neg(_TIPS[_leg])
        _mid = mul(add(_hip, _ankle), .5)
        LEGS[_leg.lower() + _side] = dict(joints=_joints, hip=_hip, knee=_knee, ankle=_ankle, tip=_tip,
                                          pole=R.unit(sub(_knee, _mid)), blade=R.unit(sub(_tip, _ankle)))
LEGNAMES = tuple(LEGS)


def frame(direction, side):
    x = R.unit(direction)
    z = R.unit(R.cross(x, side))
    return CF((0, 0, 0), x, R.cross(z, x), z)


def euler(r):
    """Blender's XYZ euler, degrees, as a turn in clip space."""
    x, y, z = (radians(a) for a in r)
    return S.about((0, 1, 0), z) * S.about((0, 0, 1), y) * S.about((-1, 0, 0), x)


def reach(turns, pose, name, goal, pole, blade):
    """Two bones from the hip to the ankle, the last part held in the world. Returns how far short it fell."""
    leg = LEGS[name]
    hip_j, knee_j, ankle_j = leg["joints"]
    hip, knee, ankle, tip = (V(leg[k]) for k in ("hip", "knee", "ankle", "tip"))
    rest_pole, rest_blade = V(leg["pole"]), V(leg["blade"])
    pole, blade = R.unit(V(pole)), R.unit(V(blade))
    normal = R.unit(R.cross(R.sub(ankle, hip), rest_pole))
    over = pose[PARENT[hip_j]]
    start = over.point(hip)
    # the last part points along blade and keeps to the plane of the leg
    want_normal = R.cross(R.sub(V(goal), start), pole)
    last = frame(blade, want_normal) * frame(rest_blade, normal).inv()
    end = R.sub(V(goal), last.turn(R.sub(tip, ankle)))
    l1, l2 = R.size(R.sub(knee, hip)), R.size(R.sub(ankle, knee))
    line = R.sub(end, start)
    far = R.size(line)
    most, least = (l1 + l2) * .998, abs(l1 - l2) * 1.02 + .05
    short = max(0.0, far - most)
    used = min(max(far, least), most)
    along = R.mul(line, 1 / max(far, 1e-6))
    side = R.unit(R.sub(pole, R.mul(along, R.dot(pole, along))))
    d = (l1 * l1 - l2 * l2 + used * used) / (2 * used)
    h = max(l1 * l1 - d * d, 0.0) ** .5
    mid = R.add(start, R.add(R.mul(along, d), R.mul(side, h)))
    end = R.add(start, R.mul(along, used))
    bend = R.cross(along, side)
    rest_bend = R.cross(R.unit(R.sub(ankle, hip)), R.unit(R.sub(rest_pole, R.mul(R.unit(R.sub(ankle, hip)), R.dot(rest_pole, R.unit(R.sub(ankle, hip)))))))
    w1 = frame(R.sub(mid, start), bend) * frame(R.sub(knee, hip), rest_bend).inv()
    w2 = frame(R.sub(end, mid), bend) * frame(R.sub(ankle, knee), rest_bend).inv()
    turns[hip_j] = over.rot().inv() * w1
    turns[knee_j] = w1.inv() * w2
    turns[ankle_j] = w2.inv() * last
    return short


# ---------------------------------------------------------------- keys

EASE = {"linear": lambda t: t, "in": lambda t: t ** 2.2, "out": lambda t: 1 - (1 - t) ** 2.2, "inout": lambda t: t * t * (3 - 2 * t),
        "strike": lambda t: t ** 1.6, "snap": lambda t: 1 - (1 - t) ** 3.5, "back": lambda t: 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2}

TURNED = ("thorax", "neck", "head", "body1", "body2", "body3", "body4", "sac", "orchard", "wingL", "wingR", "veil1", "veil2", "chain",
          "feeler1L", "feeler2L", "feeler1R", "feeler2R")
JOINT = dict(zip(TURNED, ("Thorax", "Neck", "Head", "Body1", "Body2", "Body3", "Body4", "Sac", "Orchard", "WingL", "WingR", "Veil1",
                          "Veil2", "Chain", "Feeler1L", "Feeler2L", "Feeler1R", "Feeler2R")))
DEFAULT = {name: (0.0, 0.0, 0.0) for name in ("root", *TURNED)}
DEFAULT.update(still=(0.0,), loose=(0.0,), torn=(0.0,), mask=(0.0,))
for _name, _leg in LEGS.items():
    DEFAULT[_name] = tuple(_leg["tip"]) + tuple(_leg["pole"]) + tuple(_leg["blade"])


def foot(name, x, y, z=None, pole=None, blade=None):
    """A place for one leg's point. pole: where the knee looks. blade: which way the last part points."""
    leg = LEGS[name]
    return (x, y, leg["tip"][2] if z is None else z) + tuple(pole or leg["pole"]) + tuple(blade or leg["blade"])


def rest(name):
    return DEFAULT[name]


class Clip:
    def __init__(self, name, seconds, own=False, fn=None, loop=False):
        self.name, self.length, self.fn, self.loop = name, round(seconds * 60), fn, loop
        self.keys, self.marks, self.only = {}, {}, None
        self.slides = True
        if own:
            self.marks["own"] = 0

    def k(self, t, ease="inout", **channels):
        for n, v in channels.items():
            assert n in DEFAULT, n
            v = tuple(v) if isinstance(v, (tuple, list)) else (v,)
            self.keys.setdefault(n, []).append((round(t * 60), ease, v))
            self.keys[n].sort(key=lambda key: key[0])
        return self

    def hold(self, t0, t1, ease="linear", **channels):
        return self.k(t0, ease, **channels).k(t1, "linear", **channels)

    def rest(self, t, names, ease="inout"):
        for n in names:
            self.k(t, ease, **{n: DEFAULT[n]})
        return self

    def step(self, leg, t0, t1, to, lift=1.6, ease="inout"):
        """Pick a point up at t0 and set it down at to at t1. It stays where it was until t0."""
        was = self.value(leg, round(t0 * 60))
        self.k(t0, "linear", **{leg: was})
        half = tuple((a + b) / 2 for a, b in zip(was, to))
        self.k((t0 + t1) / 2, "out", **{leg: half[:2] + (half[2] + lift,) + half[3:]})
        return self.k(t1, "in" if ease == "in" else "inout", **{leg: to})

    def mark(self, name, t):
        if name == "release":
            # the warning is held to here: nothing sets off for the blow before it
            at = round(t * 60)
            for keys in self.keys.values():
                before = [k for k in keys if k[0] <= at]
                if before and before[-1][0] < at and any(k[0] > at and k[1] == "strike" for k in keys):
                    keys.append((at, "linear", before[-1][2]))
                    keys.sort(key=lambda key: key[0])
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
            return DEFAULT[name]
        if f < keys[0][0]:
            t = EASE["inout"](f / keys[0][0])
            return tuple(x + (y - x) * t for x, y in zip(DEFAULT[name], keys[0][2]))
        for a, b in zip(keys, keys[1:]):
            if f <= b[0]:
                t = EASE[b[1]]((f - a[0]) / max(b[0] - a[0], 1))
                return tuple(x + (y - x) * t for x, y in zip(a[2], b[2]))
        return keys[-1][2]


def follow(target, hz, damp, loop):
    """A weight on a spring that chases target."""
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


def wave(u, turns=1, lag=0.0):
    return sin(2 * pi * (u * turns - lag))


# ---------------------------------------------------------------- one frame after another

FEELERS = ("feeler1L", "feeler2L", "feeler1R", "feeler2R")
BODIES = ("Body1", "Body2", "Body3", "Body4", "Sac")
VEILS = ("Veil1", "Veil2")


def lowest(cf, part):
    return min(cf.point(q)[1] for q in POINTS[part])


def posed(turns):
    parts = SKELETON.pose(turns)
    off = turns["Root"].p
    return {p: cf.at(R.add(cf.p, off)) for p, cf in parts.items()}


def smoothed(need, loop, wide=4):
    n = len(need)
    at = (lambda i: i % (n - 1)) if loop else (lambda i: min(max(i, 0), n - 1))
    top = [max(need[at(i + d)] for d in range(-wide, wide + 1)) for i in range(n)]
    return [max(sum(top[at(i + d)] for d in range(-wide, wide + 1)) / (2 * wide + 1), need[i]) for i in range(n)]


def build(clip):
    """joint -> CF for every frame, Root among them as the offset of the whole body. Also where the legs were wanted."""
    n, loop = clip.length + 1, clip.loop
    ch = {name: [clip.value(name, f) for f in range(n)] for name in DEFAULT}
    seconds = clip.length / 60

    # the back half arrives late: it lags whatever the front does
    swing = [ch["thorax"][f][2] * .5 + ch["root"][f][0] * 4 for f in range(n)]
    nod = [ch["thorax"][f][0] + ch["root"][f][1] * 3 for f in range(n)]
    drag_z = [s - l for s, l in zip(follow(swing, .7, .45, loop), swing)]
    drag_x = [s - l for s, l in zip(follow(nod, .9, .5, loop), nod)]
    # what hangs from her head swings on behind it
    pitch = [sum(ch[k][f][0] for k in ("thorax", "neck", "head")) for f in range(n)]
    cloth = [l - p for l, p in zip(follow(pitch, 1.3, .3, loop), pitch)]
    yaw = [sum(ch[k][f][2] for k in ("thorax", "neck", "head")) for f in range(n)]
    cloth_z = [l - p for l, p in zip(follow(yaw, 1.2, .3, loop), yaw)]
    late = [l - p for l, p in zip(follow(pitch, 2.4, .25, loop), pitch)]

    posing = []
    for f in range(n):
        r = {name: list(ch[name][f]) for name in TURNED}
        for i, name in enumerate(("body2", "body3", "body4", "sac")):
            r[name][2] += max(-7, min(7, drag_z[f] * (.12 + .05 * i)))
            r[name][0] += max(-3, min(3, drag_x[f] * .05 * i))
        r["veil1"][0] += max(-30, min(30, cloth[f] * .7))
        r["veil2"][0] += max(-35, min(35, cloth[f] * .9))
        r["veil1"][2] += max(-20, min(20, cloth_z[f] * .5))
        r["veil2"][2] += max(-24, min(24, cloth_z[f] * .7))
        r["chain"][0] += max(-40, min(40, cloth[f] * .8 - sum(ch[k][f][0] for k in ("thorax",)) * .7))
        # the feelers: never still, each its own round, and late after every nod
        alive = 1 - ch["still"][f][0]
        t = f / 60
        for i, name in enumerate(FEELERS):
            if loop:
                u = f / clip.length
                k1, k2 = max(1, round(seconds * (.45 + .07 * i))), max(2, round(seconds * (1.3 + .11 * i)))
                a, b = wave(u, k1, .23 * i), wave(u, k2, .41 * i)
            else:
                a, b = sin(2 * pi * ((.45 + .07 * i) * t - .23 * i)), sin(2 * pi * ((1.3 + .11 * i) * t - .41 * i))
            far = 1.0 if i % 2 == 0 else 1.4
            r[name][0] += alive * far * (7 * a + 3.5 * b) + max(-25, min(25, late[f] * .6 * far))
            r[name][1] += alive * far * 4 * b * (1 if "L" in name else -1)
            r[name][2] += alive * far * (6 * b - 3 * a) * (1 if "L" in name else -1)
        for i, name in enumerate(("wingL", "wingR")):
            s = 1 if i == 0 else -1
            quiver = sin(2 * pi * f / clip.length * round(seconds * 7)) if loop else sin(2 * pi * 7 * t)
            r[name][1] += s * (1.2 * quiver * alive)

        posing.append(r)

    # the mask stops at the floor: her chest gives back as much as it takes
    need = []
    for f, r in enumerate(posing):
        def head_low(back):
            turns = {JOINT[k]: euler((r[k][0] - back, r[k][1], r[k][2]) if k == "thorax" else r[k]) for k in FRONTAL}
            turns["Root"] = CF(V(ch["root"][f]))
            return lowest(posed(turns)["Head"], "Head")
        back = 0.0
        if head_low(0) < -.05:
            lo, hi = 0.0, 90.0
            for _ in range(9):
                back = (lo + hi) / 2
                lo, hi = (back, hi) if head_low(back) < -.05 else (lo, back)
            back = hi
        need.append(back)
    if any(need):
        for r, back in zip(posing, smoothed(need, loop, 3)):
            r["thorax"][0] -= back

    frames, goals, shorts = [], [], []
    for f, r in enumerate(posing):
        turns = {JOINT[name]: euler(r[name]) for name in TURNED}
        root = V(ch["root"][f])
        turns["Root"] = CF(root)
        pose = posed(turns)
        # the abdomen lies on the floor and does not go into it
        sunk = min(lowest(pose[p], p) for p in BODIES)
        if sunk < -.35:
            root = R.add(root, (0, -.35 - sunk, 0))
            turns["Root"] = CF(root)
            pose = posed(turns)
        goal, short = {}, {}
        for name in LEGNAMES:
            v = ch[name][f]
            goal[name], pole, blade = v[0:3], v[3:6], v[6:9]
            legturns = {}
            got = reach(legturns, pose, name, goal[name], pole, blade)
            turns.update(legturns)
            if got > .03:
                short[name] = got
        # the mask laid on the floor: her neck gives until it touches
        want = ch["mask"][f][0]
        if want > 0:
            def gap(more):
                bent = dict(turns, Neck=euler((r["neck"][0] + more * .6,) + tuple(r["neck"][1:])),
                            Head=euler((r["head"][0] + more * .4,) + tuple(r["head"][1:])))
                return lowest(posed(bent)["Head"], "Head")
            best = min(range(-30, 91, 2), key=lambda a: abs(gap(a)) + (10 if gap(a) < -.06 else 0))
            turns["Neck"] = euler((r["neck"][0] + best * .6 * want,) + tuple(r["neck"][1:]))
            turns["Head"] = euler((r["head"][0] + best * .4 * want,) + tuple(r["head"][1:]))
        frames.append(turns)
        goals.append(goal)
        shorts.append(short)

    anchors(frames, ch)
    hang(clip, frames)
    return frames, goals, shorts


def anchors(frames, ch):
    """A stay holds its foot to the ground while it can, and lies slack once it has torn."""
    for f, turns in enumerate(frames):
        pose = posed(turns)
        torn = ch["torn"][f][0]
        for i, name in enumerate(("Anchor1", "Anchor2", "Anchor3")):
            top = PIVOT[name]
            at = pose[PARENT[name]]
            foot_end = min((V_point for V_point in POINTS[name]), key=lambda q: q[1])
            aim = R.sub(foot_end, top)
            now = R.sub(foot_end, at.point(top))
            give = max(0.0, min(1.0, torn * 3 - i))
            if give > 0:
                flat = R.unit((aim[0], 0, aim[2]))
                long = R.size(aim)
                high = at.point(top)[1] - .2
                down = -min(high, long * .98)
                along = (flat[0] * max(long * long - down * down, 0) ** .5, down, flat[2] * max(long * long - down * down, 0) ** .5)
                now = R.add(R.mul(now, 1 - give), R.mul(along, give))
            over = at.rot()
            a, b = R.unit(over.turn(aim)), R.unit(now)
            axis = R.cross(a, b)
            size = R.size(axis)
            swung = S.about(R.mul(axis, 1 / size), atan2(size, R.dot(a, b))) if size > 1e-5 else CF()
            local = over.inv() * swung * over
            gap = R.size(now) - R.size(aim)
            slide = over.inv().turn(R.mul(R.unit(now), max(-1.5, min(1.5, gap)) * (1 - give)))
            turns[name] = local.at(slide)


HANGS = (("Veil1", ((1, 0, 0),)), ("Veil2", ((1, 0, 0),)), ("Chain", ((1, 0, 0), (0, 0, 1))), ("Feeler1L", ((1, 0, 0), (0, 0, 1))),
         ("Feeler1R", ((1, 0, 0), (0, 0, 1))), ("Feeler2L", ((1, 0, 0), (0, 0, 1))), ("Feeler2R", ((1, 0, 0), (0, 0, 1))),
         ("WingL", ((0, 0, 1),)), ("WingR", ((0, 0, 1),)))


def drape(clip, frames):
    """Once her head is bowed past upright the veil no longer goes with it: it falls back along her and lies there."""
    weight, angle, yaw = [], [], []
    for turns in frames:
        head = posed(turns)["Head"].rot()
        up, side = head.turn((0, 1, 0)), head.turn((1, 0, 0))
        w = max(0.0, min(1.0, (acos(max(-1.0, min(1.0, up[1]))) - radians(42)) / radians(28)))
        weight.append(w)
        yaw.append(atan2(-side[2], side[0]))
        if not w:
            angle.append(None)
            continue

        def cost(a):
            down = head.inv() * S.about((0, 1, 0), yaw[-1]) * S.about((1, 0, 0), radians(a))
            pose = posed({**turns, "Veil1": down, "Veil2": CF()})
            low = min(lowest(pose[v], v) for v in VEILS)
            high = max(pose[v].point(q)[1] for v in VEILS for q in POINTS[v])
            return high + 20 * max(0.0, -low - .05)
        angle.append(min(range(-130, 131, 5), key=cost))
    if not any(weight):
        return
    first = next(a for a in angle if a is not None)
    for i, a in enumerate(angle):
        first = a if a is not None else first
        angle[i] = first
    n = len(frames)
    at = (lambda i: i % (n - 1)) if clip.loop else (lambda i: min(max(i, 0), n - 1))
    angle = [sum(angle[at(i + d)] for d in range(-4, 5)) / 9 for i in range(n)]
    for turns, w, a, y in zip(frames, weight, angle, yaw):
        if not w:
            continue
        head = posed(turns)["Head"].rot()
        down = head.inv() * S.about((0, 1, 0), y) * S.about((1, 0, 0), radians(a))
        turns["Veil1"] = R.from_quat(R.slerp(turns["Veil1"].quat(), down.quat(), w))
        turns["Veil2"] = R.from_quat(R.slerp(turns["Veil2"].quat(), CF().quat(), w))


def lift(clip, frames, name):
    """Whatever of a soft part is still under the floor is turned up from its root, by as little as it takes."""
    tip = far_point(name)

    def raised(turns, vector):
        size = R.size(vector)
        if size < 1e-4:
            return turns
        over = posed(turns)[PARENT[name]].rot()
        world = S.about(R.mul(vector, 1 / size), size)
        return {**turns, name: over.inv() * world * over * turns[name]}

    for _ in range(3):
        need = []
        for turns in frames:
            pose = posed(turns)
            if lowest(pose[name], name) >= -.05:
                need.append((0.0, 0.0, 0.0))
                continue
            along = R.sub(pose[name].point(tip), pose[PARENT[name]].point(PIVOT[name]))
            flat = R.cross(along, (0, 1, 0))
            ways = [R.unit(flat) if R.size(flat) > .1 else (1, 0, 0), (1, 0, 0), (0, 0, 1)]
            best = None
            for axis in ways:
                for s in (1, -1):
                    for a in range(3, 160, 3):
                        v = R.mul(axis, radians(a * s))
                        low = lowest(posed(raised(turns, v))[name], name)
                        if best is None or (low >= -.05 and a < best[0]) or (best[1] < -.05 and low > best[1]):
                            best = (a, low, v)
                        if low >= -.05:
                            break
            need.append(best[2])
        sizes = [R.size(v) for v in need]
        if not any(sizes):
            return
        wide = smoothed(sizes, clip.loop, 3)
        n = len(need)
        at = (lambda i: i % (n - 1)) if clip.loop else (lambda i: min(max(i, 0), n - 1))
        for i, turns in enumerate(frames):
            if wide[i] < 1e-3:
                continue
            total = need[i]
            if sizes[i] < 1e-4:
                near = [need[at(i + d)] for d in range(-6, 7)]
                total = tuple(map(sum, zip(*near)))
            size = R.size(total)
            if size > 1e-4:
                frames[i] = raised(turns, R.mul(total, wide[i] / size))


def hang(clip, frames):
    """Cloth, chain, feelers and wings lie on the floor and do not go through it."""
    drape(clip, frames)
    for name, ways in HANGS:
        sunk = [i for i, t in enumerate(frames) if lowest(posed(t)[name], name) < -.05]
        if not sunk:
            continue
        probe = [sunk[round(k * (len(sunk) - 1) / 4)] for k in range(5)]
        best = None
        for axis in ways:
            for s in (1, -1):
                got = [clear(frames[i], name, axis, s) for i in probe]
                score = (sum(max(0.0, -low) for _, low in got), sum(a for a, _ in got))
                if best is None or score < best[0]:
                    best = (score, axis, s)
        _, axis, s = best
        hit = set(sunk)
        need = [clear(t, name, axis, s)[0] if i in hit else 0.0 for i, t in enumerate(frames)]
        for t, a in zip(frames, smoothed(need, clip.loop, 3)):
            if a > .3:
                t[name] = S.about(axis, radians(a * s)) * t[name]
    for name in ("Veil1", "Veil2", "Chain", *("Feeler1L", "Feeler1R", "Feeler2L", "Feeler2R")):
        lift(clip, frames, name)


def clear(turns, name, axis, s):
    best = (0, lowest(posed(turns)[name], name))
    if best[1] >= -.05:
        return best
    for a in range(5, 175, 5):
        low = lowest(posed({**turns, name: S.about(axis, radians(a * s)) * turns[name]})[name], name)
        if low >= -.05:
            return a, low
        if low > best[1]:
            best = (a, low)
    return best


# ---------------------------------------------------------------- the clips

L4 = ("midL", "midR", "hindL", "hindR")
FRONTAL = ("thorax", "neck", "head")


def from_zero(u, turns=1, lag=0.0):
    """A wave that is nothing where the loop begins, so every other clip can meet it."""
    return wave(u, turns, lag) - wave(0, turns, lag)


def bump(u, at, wide):
    w = max(0.0, 1 - abs(u - at) / wide)
    return w * w * (3 - 2 * w)


def idle_fn(u):
    breath, slow = wave(u, 2), wave(u, 1)
    curious = max(0.0, wave(u, 1, .3)) ** 2 - max(0.0, wave(u, 1, .8)) ** 2
    peck = exp(-((u - .62) / .03) ** 2)
    out = dict(root=(1.3 * slow, .5 * from_zero(u, 2, .2), .42 * breath), thorax=(4.5 * breath, 7 * slow, 8 * curious + 4 * from_zero(u, 1, .1)),
               neck=(-3 * wave(u, 2, .1), 0, 8 * curious), head=(3 * wave(u, 2, .2) + 14 * peck, 9 * curious + 14 * exp(-((u - .65) / .05) ** 2), 13 * curious),
               body1=(0, -3 * from_zero(u, 1, .1), 0), body2=(2 * breath, -2 * from_zero(u, 1, .15), 5 * from_zero(u, 2, .1)),
               body3=(3 * from_zero(u, 2, .2), 0, 8 * from_zero(u, 2, .22)), body4=(4 * from_zero(u, 2, .3), 0, 10 * from_zero(u, 2, .34)),
               sac=(9 * wave(u, 3), 0, 16 * from_zero(u, 2, .46)), wingL=(0, -7 * breath, 0), wingR=(0, 7 * breath, 0))
    # the feelers taste the air: down and out in front, held, flicked back up; one, then the other
    for side, turn, times in (("L", 1, (.08, .40, .71)), ("R", -1, (.24, .55, .88))):
        dab = sum(bump(u, t, .085) for t in times)
        sweep = from_zero(u, 3, .0 if turn > 0 else .5)
        out["feeler1" + side] = (44 * dab, 10 * sweep * turn, -24 * dab * turn + 12 * sweep)
        out["feeler2" + side] = (26 * sum(bump(u, t + .025, .085) for t in times), 0, 10 * sweep)
    # one blade at a time is lifted, turned over and set down where it was
    for name, at in (("foreL", .22), ("foreR", .74)):
        w = bump(u, at, .11)
        tip = LEGS[name]["tip"]
        out[name] = foot(name, tip[0] * (1 - .14 * w), tip[1] - 1.8 * w, tip[2] + 3.6 * w, blade=add(LEGS[name]["blade"], (0, -.35 * w, .1 * w)))
    # and she shifts her weight off a leg to set it better
    for name, at in (("midL", .36), ("hindR", .47), ("midR", .86), ("hindL", .93)):
        w = bump(u, at, .055)
        x, y, z = LEGS[name]["tip"]
        out[name] = foot(name, x * (1 - .06 * w), y - .9 * w, z + 2.4 * w)
    return out


def stride_of(name, p, long, duty, lift, ahead=0.0):
    """One leg through a gait. On the floor for duty of it, going back at the body's own speed."""
    p %= 1
    x, y, z = LEGS[name]["tip"]
    span = long * duty
    if p < duty:
        return foot(name, x, y + ahead - span / 2 + span * (p / duty))
    u = (p - duty) / (1 - duty)
    # leaves and lands at the floor's own pace
    m = long * (1 - duty)
    at = span / 2 * (1 - 2 * u * u * (3 - 2 * u)) + m * (u * (1 - u) * (1 - u) - u * u * (1 - u))
    return foot(name, x, y + ahead + at, z + lift * sin(pi * u) ** .9)


GAIT = {"hindL": 0.0, "midL": .22, "hindR": .5, "midR": .72, "foreL": .36, "foreR": .86}


def drag(sign, long):
    """sign 1 forward. The forelegs take hold and pull, the four behind follow one at a time, the abdomen is hauled."""
    def fn(u):
        t = u * sign
        pull = wave(t, 2, .08)
        out = dict(root=(.85 * wave(u, 1, .1), sign * .7 * pull, -.2 + .42 * wave(u, 4, .1)),
                   thorax=(sign * (9 + 8 * pull), 8 * wave(u, 1, .1), 9 * wave(u, 1, .36)), neck=(-sign * 5 * pull, 0, -5 * wave(u, 1, .36)),
                   head=(-sign * (7 + 5 * pull), 0, -4 * wave(u, 1, .36)),
                   body1=(0, 4 * wave(u, 1, .25), 2 * wave(u, 1, .2)), body2=(0, 3 * wave(u, 1, .4), 5 * wave(u, 1, .45)),
                   body3=(3 * wave(u, 2, .4), 0, 8 * wave(u, 1, .58)), body4=(4 * wave(u, 2, .52), -4 * wave(u, 1, .7), 11 * wave(u, 1, .7)),
                   sac=(6 * wave(u, 2, .66), 0, 18 * wave(u, 1, .82)), torn=0)
        # the feelers feel the ground ahead, turn and turn about
        for side, turn, lag in (("L", 1, 0.0), ("R", -1, .5)):
            dab = max(0.0, wave(u, 2, lag)) ** 2
            out["feeler1" + side] = (36 * dab - 6, 8 * wave(u, 1, lag), -18 * dab * turn)
            out["feeler2" + side] = (22 * max(0.0, wave(u, 2, lag + .05)) ** 2, 0, 10 * wave(u, 2, lag + .2))
        for name, off in GAIT.items():
            front = name.startswith("fore")
            p = (t + off) % 1 if sign > 0 else (u + off) % 1
            if sign < 0:
                got = stride_of(name, 1 - p, long, .70 if front else .76, 3.8 if front else 2.6, -1.0 if front else 0)
            else:
                got = stride_of(name, p, long, .70 if front else .76, 4.4 if front else 2.6, -1.0 if front else 0)
            out[name] = got
        return out
    return fn


TURN = 30.0         # degrees a second she is drawn turning


def turning(sign, seconds):
    arc = TURN * seconds

    def fn(u):
        out = dict(root=(.15 * sign * wave(u, 1), 0, -.1 + .07 * wave(u, 4)), thorax=(3, 3 * wave(u, 1), 14 * sign), neck=(-1, 0, 9 * sign),
                   head=(-2, -5 * sign, 10 * sign), body2=(0, 0, -2.5 * sign), body3=(0, 1.5 * sign, -4 * sign + wave(u, 2)),
                   body4=(0, 2 * sign, -5 * sign + 1.5 * wave(u, 2, .2)), sac=(2 * wave(u, 2), 0, -8 * sign + 3 * wave(u, 2, .4)))
        for name in GAIT:
            off = .5 if name in ("foreR", "midL", "hindR") else 0.0
            front = name.startswith("fore")
            duty = .60
            x, y, z = LEGS[name]["tip"]
            p = (u + off) % 1
            half = arc * duty / 2
            if p < duty:
                a, high = -half + arc * duty * (p / duty), 0.0
            else:
                v = (p - duty) / (1 - duty)
                m = arc * (1 - duty)
                a = half * (1 - 2 * v * v * (3 - 2 * v)) + m * (v * (1 - v) * (1 - v) - v * v * (1 - v))
                high = (3.0 if front else 1.7) * sin(pi * v) ** .9
            a = radians(a * sign)

            def round_(v):
                return (v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a), v[2])
            out[name] = foot(name, x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z + high,
                             pole=round_(LEGS[name]["pole"]), blade=round_(LEGS[name]["blade"]))
        return out
    return fn


def spread(name, out, ahead, up=0.0, **more):
    """A foreleg place written for the left one."""
    s = 1 if name.endswith("L") else -1
    return foot(name, s * out, ahead, up if up else None, **{k: ((s * v[0],) + tuple(v[1:])) for k, v in more.items()})


FRONTALS = ("thorax", "neck", "head", "veil1", "veil2", "chain", "wingL", "wingR", "root", "feeler1L", "feeler2L", "feeler1R", "feeler2R",
            "body1", "body2", "body3", "body4", "sac", "still")


def recover(c, t0, t1, legs=("foreL", "foreR"), gap=.18):
    """Back to where the idle begins. The blades are picked up and set down, one after the other."""
    base = idle_fn(0)
    for n in FRONTALS:
        if n in c.keys:
            c.k(t0, "inout", **{n: c.value(n, round(t0 * 60))})
            c.k(t1, "inout", **{n: base.get(n, DEFAULT[n])})
    for i, name in enumerate(legs):
        to = base.get(name, DEFAULT[name])
        if max(abs(a - b) for a, b in zip(c.value(name, c.length)[:3], to[:3])) > .05:
            span = max(.34, (t1 - t0) - gap * (len(legs) - 1))
            c.step(name, t0 + i * gap, min(t1, t0 + i * gap + span), tuple(to), 2.0)


def notice():
    c = Clip("alert", 2.2)
    # the feelers find you first, the head after them, the body last
    c.k(.12, "out", feeler1L=(30, 0, -18), feeler1R=(30, 0, 18), feeler2L=(14, 0, -8), feeler2R=(14, 0, 8), still=.8)
    c.k(.28, "linear", head=(0, 0, 0))
    c.k(.46, "snap", head=(12, 14, 6))
    c.k(.62, "linear", head=(12, 14, 6), thorax=(0, 0, 0), neck=(0, 0, 0))
    # she rears to her full height with both blades opened, then sets them down wide
    show = dict(pole=(.4, 0, 1), blade=(.55, -.45, .7))
    for name in ("foreL", "foreR"):
        c.k(.55, "linear", **{name: rest(name)})
        c.k(1.05, "out", **{name: spread(name, 10.8, -8.2, 13.0, **show)})
        c.k(1.40, "linear", **{name: spread(name, 11.0, -8.0, 13.6, **show)})
    c.k(1.05, "inout", root=(0, .9, 0), thorax=(-24, 0, 0), neck=(-8, 0, 0), head=(32, 0, 0), wingL=(0, -66, 14), wingR=(0, 66, -14),
        feeler1L=(-6, -18, 0), feeler1R=(-6, 18, 0), feeler2L=(0, -10, 0), feeler2R=(0, 10, 0), body3=(6, 0, 0), sac=(12, 0, 0), still=.2)
    c.k(1.40, "linear", root=(0, 1.0, 0), thorax=(-26, 0, 4), neck=(-9, 0, 0), head=(34, -12, 0), wingL=(0, -66, 14), wingR=(0, 66, -14),
        body3=(6, 0, 0), sac=(12, 0, 0))
    recover(c, 1.45, 2.2, gap=.14)
    return c


def stab_wind(c, t, side, high=25.0):
    """One blade laid back high over the shoulder, the whole chest turned away from it."""
    s = 1 if side == "L" else -1
    arm = "fore" + side
    c.k(t, "inout", thorax=(-18, 4 * s, -20 * s), neck=(0, 0, 8 * s), head=(22, 0, 14 * s), root=(-.3 * s, .9, 0),
        **{arm: foot(arm, 8.6 * s, -3.6, high - 1.0, pole=(s, .3, -.1), blade=(.05 * s, -.12, 1.0))})


def stab():
    c = Clip("attack_stab", 2.2)
    c.k(.10, "linear", foreL=rest("foreL"))
    c.k(.14, "out", thorax=(5, 0, 4), head=(-3, 0, 0), feeler1L=(18, 0, -20), feeler1R=(18, 0, 20))
    c.k(.30, "out", foreL=foot("foreL", 7.6, -8.0, 9.0))
    stab_wind(c, .52, "L")
    c.k(.62, "linear", thorax=(-21, 5, -23), head=(24, 0, 16), neck=(0, 0, 9), root=(-.34, 1.0, 0),
        foreL=foot("foreL", 9.0, -3.0, 25.0, pole=(1, .3, -.1), blade=(.05, -.05, 1.0)), feeler1L=(30, 0, -26), feeler1R=(30, 0, 14))
    c.k(.72, "strike", thorax=(34, -3, 16), neck=(8, 0, 0), head=(-26, 0, -10), root=(0, -1.9, -.3), body3=(6, 0, 0),
        foreL=foot("foreL", 2.8, -17.6, .25, pole=(1.5, .1, .5), blade=(0, -.75, -.66)), feeler1L=(34, 0, 6), feeler1R=(34, 0, -6))
    c.k(.84, "out", thorax=(38, -3, 19), root=(0, -2.1, -.45), head=(-30, 0, -12))
    c.k(1.30, "linear", thorax=(35, -3, 18), root=(0, -2.0, -.4), head=(-20, 8, -4), neck=(6, 0, 0), body3=(4, 0, 0),
        foreL=foot("foreL", 2.8, -17.6, .25, pole=(1.5, .1, .5), blade=(0, -.75, -.66)))
    # the point is stuck: two tugs before it comes free
    c.k(1.45, "out", thorax=(27, -2, 14), root=(0, -1.5, -.2)).k(1.54, "in", thorax=(33, -3, 17), root=(0, -1.8, -.35))
    c.mark("glint", .34).mark("release", .62).mark("hit1", .72).mark("trail_on", .63).mark("trail_off", .80).mark("recover", 1.55)
    recover(c, 1.56, 2.2, legs=("foreL",))
    return c


def feint():
    c = Clip("attack_feint", 2.7)
    c.k(.10, "linear", foreL=rest("foreL"), foreR=rest("foreR"))
    c.k(.30, "out", foreL=foot("foreL", 7.6, -8.0, 9.0))
    stab_wind(c, .50, "L")
    c.k(.62, "snap", thorax=(6, -3, -2), head=(-4, 0, 2), neck=(0, 0, 0), root=(0, -.4, -.1), foreL=foot("foreL", 5.6, -12.4, 6.4))
    c.step("foreL", .64, .86, rest("foreL"), .2)
    c.k(.70, "linear", foreR=rest("foreR"))
    c.k(.86, "out", foreR=foot("foreR", -7.8, -9.4, 9.2))
    stab_wind(c, 1.02, "R", 26.0)
    c.k(1.12, "linear", thorax=(-22, -5, 24), head=(25, 0, -17), neck=(0, 0, -9), root=(.36, 1.05, 0),
        foreR=foot("foreR", -9.0, -2.8, 26.0, pole=(-1, .3, -.1), blade=(-.05, 0, 1.0)), feeler1L=(30, 0, -14), feeler1R=(30, 0, 26))
    c.k(1.22, "strike", thorax=(34, 3, -16), neck=(8, 0, 0), head=(-26, 0, 10), root=(0, -1.9, -.3), body3=(6, 0, 0),
        foreR=foot("foreR", -2.8, -17.6, .25, pole=(-1.5, .1, .5), blade=(0, -.75, -.66)), feeler1L=(34, 0, 6), feeler1R=(34, 0, -6))
    c.k(1.34, "out", thorax=(38, 3, -19), root=(0, -2.1, -.45), head=(-30, 0, 12))
    c.k(1.75, "linear", thorax=(35, 3, -18), root=(0, -2.0, -.4), head=(-20, -8, 4),
        foreR=foot("foreR", -2.8, -17.6, .25, pole=(-1.5, .1, .5), blade=(0, -.75, -.66)))
    c.k(1.90, "out", thorax=(27, 2, -14), root=(0, -1.5, -.2)).k(2.00, "in", thorax=(33, 3, -17), root=(0, -1.8, -.35))
    c.mark("release", 1.12).mark("hit1", 1.22).mark("trail_on", 1.13).mark("trail_off", 1.30).mark("recover", 2.00)
    recover(c, 2.02, 2.7, legs=("foreR",))
    return c


def silk():
    c = Clip("attack_silk", 2.6)
    # head down and forward along the floor, the blades planted as wide as she can set them
    c.step("foreL", .08, .44, spread("foreL", 14.2, -7.4, pole=(1, .2, .9), blade=(.75, -.6, -.3)), 3.2)
    c.step("foreR", .22, .58, spread("foreR", 14.2, -7.4, pole=(1, .2, .9), blade=(.75, -.6, -.3)), 3.2)
    c.k(.14, "out", head=(-10, 0, 0))
    c.k(.62, "inout", root=(0, -.6, -.3), thorax=(62, 0, 0), neck=(18, 0, 0), head=(-64, 0, 0), feeler1L=(34, 30, -34), feeler1R=(34, -30, 34),
        feeler2L=(16, 14, -10), feeler2R=(16, -14, 10), body3=(-3, 0, 0), sac=(-6, 0, 0), wingL=(0, 16, -10), wingR=(0, -16, 10), still=.7)
    c.k(.95, "linear", root=(0, .5, -.3), thorax=(58, 0, 0), neck=(2, 0, 0), head=(-44, 0, 0), body3=(2, 0, 0), sac=(9, 0, 0),
        feeler1L=(38, 34, -38), feeler1R=(38, -34, 38), still=.85)
    c.k(1.05, "strike", root=(0, -2.4, -.5), thorax=(66, 0, 0), neck=(34, 0, 0), head=(-92, 0, 0), sac=(-8, 0, 0), feeler1L=(-26, 10, -10),
        feeler1R=(-26, -10, 10))
    c.k(1.16, "out", root=(0, -2.7, -.55), thorax=(68, 0, 0), neck=(36, 0, 0), head=(-96, 0, 0))
    c.k(1.45, "linear", root=(0, -2.6, -.5), thorax=(66, 0, 0), neck=(34, 0, 0), head=(-90, 0, 0))
    # she draws the thread in with her whole front
    c.k(1.75, "inout", root=(0, .6, 0), thorax=(8, 0, 0), neck=(-14, 0, 0), head=(2, 0, 0), feeler1L=(-10, 0, 0), feeler1R=(-10, 0, 0))
    c.mark("release", .95).mark("hit1", 1.05).mark("recover", 1.75)
    recover(c, 1.75, 2.6, legs=("foreL", "foreR"), gap=.2)
    return c


def dust():
    c = Clip("attack_dust", 3.2)
    high = dict(pole=(.25, 0, 1), blade=(.75, -.2, .65))
    c.k(.20, "out", thorax=(9, 0, 0), head=(-4, 0, 0))
    c.k(.10, "linear", foreL=rest("foreL"), foreR=rest("foreR"))
    for name in ("foreL", "foreR"):
        c.k(.45, "out", **{name: spread(name, 9.6, -8.0, 10.0)})
        c.k(.80, "inout", **{name: spread(name, 11.6, -4.4, 18.0, **high)})
    c.k(.80, "inout", root=(0, 1.0, 0), thorax=(-24, 0, 0), neck=(-4, 0, 0), head=(30, 0, 0), wingL=(0, -74, 16), wingR=(0, 74, -16),
        veil1=(44, 0, 0), veil2=(24, 0, 0), feeler1L=(16, 48, 8), feeler1R=(16, -48, -8), feeler2L=(8, 26, 0), feeler2R=(8, -26, 0),
        body3=(6, 0, 0), body4=(8, 0, 0), sac=(10, 0, 0))
    # the wings shiver, faster and faster
    t, way = .80, 1
    while t < 1.21:
        gap = .085 - .04 * (t - .8) / .4
        t += gap
        way = -way
        c.k(min(t, 1.22), "inout", wingL=(0, -74 + 11 * way, 16 - 6 * way), wingR=(0, 74 - 11 * way, -16 + 6 * way))
    c.k(1.25, "linear", wingL=(0, -84, 22), wingR=(0, 84, -22), thorax=(-28, 0, 0), head=(34, 0, 0), root=(0, 1.3, 0))
    for name in ("foreL", "foreR"):
        c.k(1.25, "linear", **{name: spread(name, 11.8, -4.0, 18.6, **high)})
        c.k(1.37, "strike", **{name: spread(name, 11.0, -9.6, .25, pole=(.6, .2, 1), blade=(.25, -.8, -.55))})
    c.k(1.37, "strike", root=(0, -.7, -.9), thorax=(30, 0, 0), neck=(8, 0, 0), head=(4, 0, 0), wingL=(0, 34, -52), wingR=(0, -34, 52),
        veil1=(-14, 0, 0), veil2=(-8, 0, 0), body3=(-2, 0, 0), body4=(-6, 0, 0), sac=(-10, 0, 0), feeler1L=(24, 34, 0), feeler1R=(24, -34, 0))
    c.k(1.52, "out", thorax=(34, 0, 0), wingL=(0, 40, -58), wingR=(0, -40, 58), root=(0, -.9, -1.0))
    c.k(2.25, "linear", thorax=(30, 0, 0), wingL=(0, 30, -44), wingR=(0, -30, 44), root=(0, -.8, -.9), head=(0, 10, 0))
    for name in ("foreL", "foreR"):
        c.k(2.25, "linear", **{name: spread(name, 11.0, -9.6, .25, pole=(.6, .2, 1), blade=(.25, -.8, -.55))})
    c.mark("release", 1.25).mark("hit1", 1.37).mark("hit2", 1.95).mark("hit3", 2.50).mark("recover", 2.30)
    recover(c, 2.35, 3.2, gap=.22)
    return c


def eggs():
    c = Clip("attack_eggs", 3.3)
    c.k(.18, "out", body3=(-2, 0, 0), sac=(-12, 0, 0), thorax=(-4, 0, 0))
    # the tail comes up and over her own back and hangs there: the late one
    c.k(.70, "inout", root=(0, -.6, 0), body2=(36, 0, 0), body3=(68, 0, 0), body4=(54, 0, 0), sac=(34, 0, 0), thorax=(46, 0, 0), neck=(10, 0, 0),
        head=(-36, 0, 14), feeler1L=(-10, 30, -30), feeler1R=(-6, -30, -40), wingL=(0, 10, -18), wingR=(0, -10, 18))
    for t, a in ((.86, -7), (.98, 3), (1.08, -8), (1.16, 3)):
        c.k(t, "inout", sac=(34 + a, 0, 0))
    c.k(1.30, "linear", body2=(40, 0, 0), body3=(72, 0, 0), body4=(56, 0, 0), sac=(44, 0, 0), thorax=(50, 0, 0), head=(-40, 0, 22))
    c.k(1.42, "strike", body2=(0, 0, 0), body3=(-1, 0, 0), body4=(-3, 0, 0), sac=(-8, 0, 0), thorax=(-12, 0, 8), head=(16, 0, 20), root=(0, -.2, -.25))
    c.k(1.55, "out", body2=(4, 0, 0), body3=(10, 0, 0), body4=(11, 0, 0), sac=(10, 0, 0))
    c.k(1.72, "in", body2=(0, 0, 0), body3=(-1, 0, 0), body4=(-2, 0, 0), sac=(-5, 0, 0))
    # she lays where it fell, and cannot haul it back at once
    c.k(2.45, "linear", body2=(0, 0, 0), body3=(-1, 0, 0), body4=(-2, 0, 0), sac=(-4, 0, 6), thorax=(14, 0, 30), neck=(2, 0, 12), head=(8, 0, 22))
    for name, x in (("foreL", 8.0), ("foreR", -8.0)):
        c.step(name, .30 if x > 0 else .46, .70 if x > 0 else .86, foot(name, x, -9.6), 2.2)
    c.mark("release", 1.30).mark("hit1", 1.42).mark("recover", 2.45)
    recover(c, 2.45, 3.3, gap=.2)
    return c


def shriek():
    c = Clip("attack_shriek", 2.5)
    # the blades cross over the chest, the left in front
    c.step("foreL", .08, .50, foot("foreL", -5.0, -9.5, 14.8, pole=(.8, -.2, -.55), blade=(-.8, -.1, .6)), 1.0)
    c.step("foreR", .16, .58, foot("foreR", 5.0, -6.2, 12.4, pole=(-.8, -.2, -.55), blade=(.8, -.1, .6)), 1.0)
    c.k(.20, "out", feeler1L=(16, 0, -14), feeler1R=(16, 0, 14))
    c.k(.62, "inout", root=(0, .8, 0), thorax=(-22, 0, 0), neck=(-6, 0, 0), head=(-10, 0, 0), feeler1L=(-10, -42, 0), feeler1R=(-10, 42, 0),
        feeler2L=(0, -34, 0), feeler2R=(0, 34, 0), wingL=(0, 8, -20), wingR=(0, -8, 20), body3=(4, 0, 0), sac=(9, 0, 0), still=1)
    c.k(.85, "linear", thorax=(-27, 0, 0), head=(-18, 0, 0), root=(0, 1.1, 0), still=1)
    fling = dict(pole=(1, .2, .7), blade=(.3, -.55, -.8))
    for name in ("foreL", "foreR"):
        c.k(.95, "strike", **{name: spread(name, 9.0, -12.6, .25, **fling)})
        c.k(1.75, "linear", **{name: spread(name, 9.0, -12.6, .25, **fling)})
    c.k(.95, "strike", root=(0, -1.4, -.6), thorax=(30, 0, 0), neck=(6, 0, 0), head=(-40, 0, 0), feeler1L=(20, 46, 0), feeler1R=(20, -46, 0),
        feeler2L=(6, 24, 0), feeler2R=(6, -24, 0), wingL=(0, -56, 20), wingR=(0, 56, -20), sac=(-8, 0, 0))
    t, way = .95, 1
    while t < 1.6:
        t += .07
        way = -way
        c.k(t, "inout", head=(-40, 3.5 * way, 2.5 * way), thorax=(30 + way, 0, 0))
    c.k(1.85, "inout", head=(8, 0, 0), thorax=(16, 0, 0), wingL=(0, 8, -6), wingR=(0, -8, 6), still=0)
    c.mark("release", .85).mark("hit1", .95).mark("recover", 1.75)
    recover(c, 1.80, 2.5, gap=.16)
    return c


def roll():
    c = Clip("attack_roll", 3.4)
    # the legs of her right side give first, one after another; she leans onto them, away from where she will go, and holds
    c.step("foreR", .08, .34, foot("foreR", -6.4, -8.2), 1.4)
    c.step("midR", .16, .42, foot("midR", -7.4, -2.0), 1.2)
    c.step("hindR", .24, .50, foot("hindR", -7.8, 10.2), 1.2)
    c.k(.45, "inout", root=(-.8, 0, -1.5), body1=(0, 10, 0), thorax=(8, -14, -3), head=(0, -4, -6))
    c.step("foreL", .46, .80, foot("foreL", 5.0, -11.4), 3.4)
    for name, z, out_, when in (("midL", 10.0, .4, .50), ("hindL", 8.8, .2, .58)):
        x, y, _ = LEGS[name]["tip"]
        c.k(when, "linear", **{name: rest(name)})
        c.k(.85, "out", **{name: foot(name, x + out_, y, z)})
    lean = dict(root=(-2.6, 0, -.8), body1=(0, 32, 0), orchard=(0, -16, 0), body2=(0, 12, 10), body3=(0, 13, 13), body4=(0, 0, 14), sac=(18, 0, 22),
                thorax=(2, -46, -14), neck=(0, -10, -7), head=(4, -14, -22), feeler1L=(10, 40, 26), feeler1R=(10, 40, 26), wingL=(0, -52, 0),
                wingR=(0, -6, 0))
    c.k(.85, "out", still=.9, **lean)
    c.k(1.15, "linear", still=.9, **lean)
    for name, z in (("midL", 10.0), ("hindL", 8.8)):
        x, y, _ = LEGS[name]["tip"]
        c.k(1.15, "linear", **{name: foot(name, x + (.4 if name == "midL" else .2), y, z)})
    c.k(1.27, "strike", orchard=(0, 0, 0), root=(3.6, 0, -.5), body1=(0, -46, 0), body2=(0, -14, -8), body3=(0, -10, -10), body4=(0, -8, -12), sac=(0, 0, -20),
        thorax=(10, 36, 8), neck=(0, 8, 0), head=(6, 12, 8), feeler1L=(6, -26, -10), feeler1R=(6, -26, -10), wingL=(0, 24, 0), wingR=(0, 8, 0), still=0)
    for name in ("midL", "hindL"):
        x, y, z = LEGS[name]["tip"]
        c.k(1.27, "strike", **{name: foot(name, x + 3.0, y, 3.4)})
    c.k(1.40, "out", body1=(0, -54, 0), root=(4.0, 0, -.6), thorax=(12, 42, 10))
    c.k(2.10, "linear", root=(3.9, 0, -.6), body1=(0, -51, 0), body2=(0, -13, -8), body3=(0, -9, -10), thorax=(12, 40, 9), head=(8, 4, -6))
    for name in ("midL", "hindL"):
        x, y, z = LEGS[name]["tip"]
        c.k(2.10, "linear", **{name: foot(name, x + 3.0, y, 3.0)})
        # two tries to push herself upright
        c.k(2.35, "inout", **{name: foot(name, x + 1.6, y, 4.6)}).k(2.75, "inout", **{name: foot(name, x, y, 2.0)}).k(3.0, "in", **{name: rest(name)})
    c.k(2.35, "out", body1=(0, -30, 0), thorax=(8, 22, 4), root=(2.0, 0, -.3)).k(2.48, "in", body1=(0, -38, 0), thorax=(9, 28, 6), root=(2.6, 0, -.4))
    for name, at in (("midR", 2.40), ("hindR", 2.62)):
        c.step(name, at, at + .4, rest(name), 1.6)
    c.mark("release", 1.15).mark("hit1", 1.27).mark("recover", 2.35)
    recover(c, 2.55, 3.4, gap=.22)
    return c


def flinch():
    c = Clip("flinch", .45)
    c.k(.06, "snap", thorax=(-9, 4, 6), neck=(-7, 0, 0), head=(-10, 10, 8), root=(.15, .45, 0), feeler1L=(-30, 0, 8), feeler1R=(-30, 0, -8),
        sac=(7, 0, -5), wingL=(0, -16, 0), wingR=(0, 16, 0), still=1)
    c.k(.20, "inout", thorax=(3, -1, -2), head=(5, -3, -2), root=(0, -.1, 0), sac=(-3, 0, 2), feeler1L=(12, 0, 0), feeler1R=(12, 0, 0))
    c.rest(.45, ("thorax", "neck", "head", "root", "sac", "wingL", "wingR", "feeler1L", "feeler1R", "still"))
    return c


def broken_pose(breath=0.0, twitch=0.0):
    """The front has given way: the mask on the floor, the blades thrown out, the feelers along the ground."""
    out = dict(root=(0, -.4, -.3), thorax=(84 + breath, 0, 9), neck=(30, 0, 4), head=(-2 + twitch, 22, 6), feeler1L=(44, 40, -20 + twitch),
               feeler1R=(44, -46, 26), feeler2L=(24, 20, 0), feeler2R=(30, -16, 0), wingL=(0, 36, -8), wingR=(0, -30, 6), body2=(0, 4, -2),
               body3=(.6 * breath, 6, -3), body4=(.9 * breath, 7, -4), sac=(breath * 2, 8, -6 + twitch), still=.6)
    out["mask"] = 1
    out["foreL"] = foot("foreL", 13.2, -6.4, .5, pole=(.9, .1, .4), blade=(.5, -.86, -.1))
    out["foreR"] = foot("foreR", -10.4, -12.6, .7, pole=(-.9, .1, .4), blade=(.1, -1, -.05))
    return out


def fall_front(c, t):
    """She goes down in pieces: one blade skids, then the other, then the chest, the mask last."""
    down = broken_pose()
    c.step("foreL", t + .02, t + .34, down["foreL"], .7)
    c.step("foreR", t + .10, t + .42, down["foreR"], .5)
    c.k(t + .10, "out", thorax=(-10, 0, -5), head=(-16, 0, 0), root=(0, .7, 0), feeler1L=(-30, 0, 0), feeler1R=(-30, 0, 0))
    c.k(t + .46, "in", **{n: down[n] for n in ("thorax", "neck", "root", "wingL", "wingR", "body2", "body3", "body4", "sac")})
    c.k(t + .46, "in", head=(-24, 10, 0))
    c.k(t + .56, "out", head=down["head"], thorax=(79, 0, 9))
    c.k(t + .70, "in", thorax=down["thorax"])
    c.k(t + .46, "linear", mask=0).k(t + .70, "inout", mask=1)
    c.k(t + .66, "in", feeler1L=down["feeler1L"], feeler1R=down["feeler1R"], feeler2L=down["feeler2L"], feeler2R=down["feeler2R"], still=.6)


def kneel():
    c = Clip("kneel", 5.0)
    fall_front(c, 0)
    t = .9
    for i in range(6):
        # she is beaten, not dead: the abdomen heaves and the feelers still feel along the floor
        c.k(t + .34, "inout", thorax=(76, 0, 9), body3=(6, 8, -3), body4=(9, 7, -4), sac=(14, 8, -6), head=(-2, 22, 6),
            feeler1L=(44, 54, -20), feeler1R=(44, -34, 26))
        c.k(t + .68, "inout", thorax=(84, 0, 9), body3=(-.6, 6, -3), body4=(0, 7, -4), sac=(-4, 8, -6 + (14 if i % 3 == 1 else 0)),
            feeler1L=(44, 30, -20), feeler1R=(44, -56, 26))
        t += .68
    for at in (1.6, 3.1, 4.3):
        c.k(at - .14, "linear", head=(-2, 22, 6)).k(at, "snap", head=(-8, 17, 2)).k(at + .2, "inout", head=(-2, 22, 6))
    c.mark("fall1", .46)
    return c


def lying(c, t=0.0):
    for n, v in broken_pose().items():
        c.k(t, "linear", **{n: v})


def rise():
    c = Clip("rise", 1.6)
    lying(c)
    base = idle_fn(0)
    c.step("foreL", .05, .45, foot("foreL", 7.6, -10.0), 2.6)
    c.step("foreR", .22, .62, foot("foreR", -7.6, -10.0), 2.6)
    c.k(.62, "linear", head=(20, 8, 0), thorax=(78, 0, 8), neck=(10, 0, 0))
    c.k(.30, "linear", mask=1).k(.62, "inout", mask=0)
    c.k(1.10, "inout", thorax=(-14, 0, -4), neck=(-6, 0, 0), head=(20, -8, 0), root=(0, .7, 0), wingL=(0, -60, 14), wingR=(0, 60, -14),
        feeler1L=(-18, -24, 0), feeler1R=(-18, 24, 0), feeler2L=(0, -10, 0), feeler2R=(0, 10, 0), body2=(0, 0, 0), body3=(4, 0, 0),
        body4=(5, 0, 0), sac=(10, 0, 0), still=0)
    for n in FRONTALS:
        if n in c.keys:
            c.k(1.6, "inout", **{n: base.get(n, DEFAULT[n])})
    c.step("foreL", 1.05, 1.42, tuple(base["foreL"]), 2.0)
    c.step("foreR", 1.20, 1.58, tuple(base["foreR"]), 2.0)
    return c


def pinned_fn(u):
    breath = wave(u, 2)
    twitch = 4 * exp(-((u - .55) / .05) ** 2)
    heave = bump(u, .28, .2) + .7 * bump(u, .76, .16)
    out = broken_pose(3.2 * breath, twitch * 3)
    out["root"] = (.8 * wave(u, 1), -.4, -.3 + .5 * heave)
    out["thorax"] = (84 - 9 * heave + 2 * breath, 6 * wave(u, 1), 9 + 5 * wave(u, 1, .2))
    out["head"] = (-14 - twitch * 3 - 14 * heave, 24, 8 + 10 * wave(u, 1, .1))
    out["neck"] = (22 - 2 * breath - 8 * heave, 0, 4)
    out["mask"] = 1 - min(1.0, heave)
    out["body2"] = (0, 4, -2 + 4 * wave(u, 1, .2))
    out["body3"] = (2.5 * breath, 6, -3 + 8 * wave(u, 1, .3))
    out["body4"] = (4 * breath, 7, -4 + 11 * wave(u, 1, .42))
    out["sac"] = (9 * breath, 8, -6 + 16 * wave(u, 1, .55) + twitch)
    for side, turn, lag in (("L", 1, 0.0), ("R", -1, .4)):
        out["feeler1" + side] = (44 - 30 * max(0.0, wave(u, 1, lag)), 40 * turn, (-20 if turn > 0 else 26) + 30 * wave(u, 2, lag))
        out["feeler2" + side] = (24 + 18 * wave(u, 2, lag + .2), 18 * turn, 14 * wave(u, 2, lag + .3))
    # the blades scrape for a hold and the legs behind push at the floor
    w = bump(u, .2, .18)
    out["foreR"] = foot("foreR", -10.4 - .4 * w, -12.6 + 1.0 * w - .6 * heave, .7 + 1.0 * w + 1.0 * heave, pole=(-.9, .1, .4), blade=(.1, -1, -.05))
    w = bump(u, .68, .18)
    out["foreL"] = foot("foreL", 13.2 + .8 * w, -6.4 - 2.6 * w, .5 + 1.6 * w, pole=(.9, .1, .4), blade=(.5, -.86, -.1))
    for name, at in (("midL", .3), ("hindR", .46), ("midR", .8), ("hindL", .88)):
        w = bump(u, at, .1)
        x, y, z = LEGS[name]["tip"]
        out[name] = foot(name, x * (1 - .08 * w), y + 1.4 * w, z + 2.2 * w)
    return out


def phase2():
    """Laid over every other clip from 55%: the stays are torn and lie slack. Holds only what differs."""
    def fn(u):
        return dict(torn=1.0, orchard=(0, 6, 0))
    c = Clip("phase2", 1.0, fn=fn, loop=True)
    c.only = ("Anchor1", "Anchor2", "Anchor3", "Orchard")
    return c


def phase3():
    def fn(u):
        return dict(torn=1.0, orchard=(0, 11, 4))
    c = Clip("phase3", 1.0, fn=fn, loop=True)
    c.only = ("Anchor1", "Anchor2", "Anchor3", "Orchard")
    return c


def roar2():
    """She pulls against her own silk until it parts, one stay after another, and drags her front forward."""
    c = Clip("roar2", 3.2, own=True)
    c.k(0, torn=0, orchard=(0, 0, 0))
    c.step("foreL", .10, .46, foot("foreL", 8.0, -14.6, pole=(1, .2, .8)), 3.6)
    c.step("foreR", .30, .66, foot("foreR", -8.0, -14.6, pole=(-1, .2, .8)), 3.6)
    # hauls, is held, hauls again harder
    c.k(.90, "inout", root=(0, -1.5, -.3), thorax=(34, 0, 7), neck=(8, 0, 0), head=(-26, 0, -6), body2=(0, 0, -5), body3=(0, 0, 8),
        body4=(0, 0, 10), sac=(0, 0, 14), feeler1L=(26, 0, -10), feeler1R=(26, 0, 10))
    c.k(.98, "linear", torn=0).k(1.06, "snap", torn=.34, root=(0, -2.1, -.3), head=(-32, 8, -6))
    c.k(1.30, "inout", root=(0, -.5, 0), thorax=(10, 0, -4), head=(-6, 0, 4), body3=(0, 0, -3), sac=(0, 0, -6))
    c.k(1.70, "inout", root=(0, -2.0, -.4), thorax=(40, 0, -8), head=(-30, 0, 6), body2=(0, 0, 6), body3=(0, 0, -9), body4=(0, 0, -11),
        sac=(0, 0, -16), torn=.34)
    c.k(1.78, "snap", torn=.67, root=(0, -2.5, -.4), head=(-36, -8, 6))
    c.k(1.92, "linear", torn=.67).k(2.00, "snap", torn=1.0, root=(0, -3.0, -.4))
    c.k(2.00, "linear", orchard=(0, 0, 0)).k(2.12, "out", orchard=(0, 10, 0)).k(2.5, "inout", orchard=(0, 6, 0))
    # free of them: she rears and screams
    c.k(2.40, "out", root=(0, -.9, 0), thorax=(-28, 0, 0), neck=(-10, 0, 0), head=(-22, 0, 0), body2=(0, 0, 0), body3=(3, 0, 0),
        body4=(4, 0, 0), sac=(12, 0, 0), wingL=(0, -72, 16), wingR=(0, 72, -16), feeler1L=(-12, -40, 0), feeler1R=(-12, 40, 0))
    t, way = 2.4, 1
    while t < 2.75:
        t += .07
        way = -way
        c.k(t, "inout", head=(-22, 4 * way, 5 * way))
    recover(c, 2.75, 3.2, gap=.1)
    c.mark("tear1", 1.06).mark("tear2", 1.78).mark("tear3", 2.00).mark("stroke1", 2.40)
    return c


def roar3():
    """She draws herself round the last cocoon: blades crossed low in front of it, chest over it, feelers closed."""
    c = Clip("roar3", 3.2, own=True)
    c.k(0, torn=1.0, orchard=(0, 6, 0))
    c.k(.30, "out", thorax=(-18, 0, 0), head=(-30, 0, 0), wingL=(0, -56, 12), wingR=(0, 56, -12), feeler1L=(-30, -30, 0), feeler1R=(-30, 30, 0))
    for name in ("foreL", "foreR"):
        c.step(name, .2 if name == "foreL" else .4, 1.0 if name == "foreL" else 1.2,
               spread(name, 7.4, -11.6, pole=(1, .1, .9), blade=(-.55, -.7, -.45)), 6.0)
    c.k(1.55, "inout", root=(0, -.8, -.4), thorax=(40, 0, 0), neck=(20, 0, 0), head=(2, 0, 0), wingL=(0, -26, -52), wingR=(0, 26, 52),
        feeler1L=(34, 0, -38), feeler1R=(34, 0, 38), feeler2L=(14, 0, -30), feeler2R=(14, 0, 30), body3=(6, 4, 0), body4=(10, 6, 0),
        sac=(16, 0, 0), still=.4)
    c.k(2.20, "linear", thorax=(43, 0, 0), head=(-14, 0, 0))
    c.k(2.40, "snap", head=(-30, 0, 0), neck=(6, 0, 0), thorax=(34, 0, 0))
    recover(c, 2.65, 3.2, gap=.1)
    c.k(3.2, torn=1.0, orchard=(0, 11, 4))
    c.mark("stroke1", 2.40)
    return c


def death(name, seconds, full):
    c = Clip(name, seconds)
    c.slides = False
    q = seconds / 5.0 if full else 1.0
    if not full:
        fall_front(c, 0)
        c.k(.86, "out", still=1)
        return c
    # one last reach for the orchard side, then everything lets go from the back
    c.k(.35, "out", thorax=(-30, 0, 0), neck=(-12, 0, 0), head=(-24, 0, 0), root=(0, 1.0, 0), wingL=(0, -76, 16), wingR=(0, 76, -16),
        feeler1L=(-30, -36, 0), feeler1R=(-30, 36, 0))
    t, way = .35, 1
    while t < 1.0:
        t += .08
        way = -way
        c.k(t, "inout", head=(-24, 4 * way, 6 * way), thorax=(-30 + 2 * way, 0, 0))
    c.k(1.75, "inout", thorax=(-6, 6, -34), neck=(10, 0, -20), head=(18, 8, -30), root=(0, .2, -.2), wingL=(0, -20, 0), wingR=(0, 20, 0),
        feeler1L=(20, 0, -40), feeler1R=(20, 0, -20), body3=(0, 8, -6), body4=(0, 12, -9), sac=(-6, 14, -14), still=.5)
    c.step("foreR", 1.15, 1.85, foot("foreR", 5.0, -5.0, 9.0, pole=(-.8, -.3, -.3), blade=(.7, .4, .5)), 2.0)
    c.k(2.40, "linear", thorax=(-4, 6, -36), head=(22, 8, -32))
    fall_front(c, 2.45)
    c.k(3.3, "inout", orchard=(0, 0, 0))
    c.k(3.9, "in", body1=(0, -9, 0), body2=(0, 8, -2), body3=(-3, 14, -4), body4=(-6, 16, -6), sac=(-16, 16, -8), orchard=(0, 18, 6), torn=1.0)
    for name_ in L4:
        x, y, z = LEGS[name_]["tip"]
        c.k(2.7, "linear", **{name_: rest(name_)})
        c.k(3.9 + .15 * L4.index(name_), "in", **{name_: foot(name_, x * 1.2, y * 1.08)})
    c.k(3.5, "linear", still=.6).k(4.3, "inout", still=1)
    # the last thing that moves is one feeler
    c.k(4.1, "inout", feeler1R=(10, -30, 20)).k(4.7, "in", feeler1R=(46, -48, 30))
    c.mark("fall1", 2.91)
    return c


def asleep(breath=0.0):
    """Folded over her brood: the mask bowed, the feelers laid back along her own head."""
    return dict(thorax=(38 + 1.6 * breath, 0, 0), neck=(16, 0, 0), head=(-6 - breath, 0, 8), root=(0, 0, -.05),
                feeler1L=(-44, 14, 0), feeler1R=(-44, -14, 0), feeler2L=(-30, 0, 0), feeler2R=(-30, 0, 0),
                body3=(.8 * breath, 0, 0), body4=(1.2 * breath, 0, 0), sac=(2 * breath, 0, 0), still=.85)


def sleep_fn(u):
    out = asleep(wave(u, 1))
    for name in ("foreL", "foreR"):
        out[name] = spread(name, 4.4, -9.0, pole=(1, .1, .8), blade=(-.3, -.8, -.5))
    return out


def wake():
    c = Clip("wake", 3.0)
    down = sleep_fn(0)
    for n, v in down.items():
        c.k(0, "linear", **{n: v})
    # one feeler, then the other, then the head, and only then the weight of her
    c.k(.35, "out", feeler1L=(24, 0, -16), feeler2L=(10, 0, 0))
    c.k(.40, "linear", feeler1R=down["feeler1R"]).k(.70, "out", feeler1R=(24, 0, 16), feeler2R=(10, 0, 0))
    c.k(.80, "linear", head=down["head"]).k(1.05, "snap", head=(18, 14, 6))
    c.k(1.10, "linear", thorax=down["thorax"], neck=down["neck"], root=down["root"], still=.85)
    c.k(2.00, "inout", thorax=(-22, 0, 0), neck=(-8, 0, 0), head=(28, 0, 0), root=(0, .8, 0), wingL=(0, -60, 14), wingR=(0, 60, -14),
        feeler1L=(-6, -18, 0), feeler1R=(-6, 18, 0), feeler2L=(0, -10, 0), feeler2R=(0, 10, 0), body3=(5, 0, 0), sac=(10, 0, 0), still=.2)
    c.k(2.40, "linear", thorax=(-24, 0, 0), head=(30, -10, 0), wingL=(0, -60, 14), wingR=(0, 60, -14))
    base = idle_fn(0)
    for n in FRONTALS:
        if n in c.keys:
            c.k(3.0, "inout", **{n: base.get(n, DEFAULT[n])})
    c.step("foreL", 1.20, 1.80, spread("foreL", 9.0, -11.0), 4.0)
    c.step("foreR", 1.45, 2.05, spread("foreR", 9.0, -11.0), 4.0)
    c.step("foreL", 2.45, 2.80, tuple(base["foreL"]), 1.6)
    c.step("foreR", 2.62, 2.98, tuple(base["foreR"]), 1.6)
    return c


def roar():
    """She rears over the court with both blades out and screams it at them."""
    c = Clip("roar", 3.2, own=True)
    c.k(.30, "out", thorax=(20, 0, 0), head=(-10, 0, 0), feeler1L=(-30, 0, 0), feeler1R=(-30, 0, 0))
    wide = dict(pole=(.5, 0, 1), blade=(.7, -.5, .45))
    for name, t in (("foreL", 0.0), ("foreR", .1)):
        c.k(.30 + t, "linear", **{name: rest(name)})
        c.k(1.00 + t, "out", **{name: spread(name, 10.8, -9.0, 12.0, **wide)})
        c.k(2.30, "linear", **{name: spread(name, 11.0, -8.8, 12.6, **wide)})
    c.k(1.05, "inout", root=(0, 1.0, 0), thorax=(-28, 0, 0), neck=(-10, 0, 0), head=(-18, 0, 0), wingL=(0, -74, 16), wingR=(0, 74, -16),
        feeler1L=(-12, -40, 0), feeler1R=(-12, 40, 0), body3=(6, 0, 0), sac=(14, 0, 0), still=.3)
    t, way = 1.05, 1
    while t < 2.2:
        t += .07
        way = -way
        c.k(t, "inout", head=(-20, 4 * way, 5 * way), thorax=(-28 + 1.5 * way, 0, 0))
    c.k(2.30, "linear", root=(0, 1.0, 0), thorax=(-28, 0, 0), wingL=(0, -74, 16), wingR=(0, 74, -16))
    recover(c, 2.35, 3.2, gap=.14)
    c.mark("cry1", 1.05)
    return c


def airborne(c, keys, tuck=1.0):
    """The server carries her here (Data/BossFights): keys are (seconds, height, ease) of the whole of her off the floor."""
    was = c.value

    def value(name, f):
        got = was(name, f)
        t, h = f / 60, 0.0
        for a, b in zip(keys, keys[1:]):
            if a[0] <= t <= b[0]:
                h = a[1] + (b[1] - a[1]) * EASE[b[2]]((t - a[0]) / (b[0] - a[0]))
        if h <= 0:
            return got
        if name == "root":
            return (got[0], got[1], got[2] + h)
        if name in LEGNAMES:
            k = min(1.0, h / 4) * tuck
            return (got[0] * (1 - .25 * k), got[1] * (1 - .15 * k), got[2] + h) + tuple(got[3:])
        return got
    c.value = value
    return c


def scuttle(c, t0, t1, hz=3.5, long=7.0):
    """Eight legs as fast as they go, from t0 to t1, over whatever the clip has them doing."""
    was = c.value

    def value(name, f):
        got = was(name, f)
        t = f / 60
        if name not in GAIT or not t0 < t < t1:
            return got
        w = min(1.0, (t - t0) / .12, (t1 - t) / .2)
        to = stride_of(name, (t - t0) * hz + GAIT[name], long, .6, 3.4)
        return tuple(a + (b - a) * w for a, b in zip(got, to))
    c.value = value
    return c


REARED = dict(root=(0, .9, 0), thorax=(-22, 0, 0), neck=(-6, 0, 0), head=(28, 0, 0), wingL=(0, -60, 12), wingR=(0, 60, -12), body3=(5, 0, 0), sac=(10, 0, 0))
LOW = dict(root=(0, -.6, -2.0), thorax=(10, 0, 0), neck=(-4, 0, 0), head=(-12, 0, 0), wingL=(0, 22, 0), wingR=(0, -22, 0), body3=(-3, 0, 0), sac=(-8, 0, 0))
LEVEL = {n: (0, 0, 0) for n in ("root", "thorax", "neck", "head", "wingL", "wingR", "body3", "sac")}
OPEN = dict(pole=(.4, 0, 1), blade=(.55, -.45, .7))


def both(c, t, ease, out_, ahead, up, **more):
    for name in ("foreL", "foreR"):
        c.k(t, ease, **{name: spread(name, out_, ahead, up, **more)})


def rush():
    c = Clip("attack_rush", 3.4)
    both(c, .06, "linear", 5.9, -11.2, 0)
    # reared with both blades raised high: this is the warning
    up = dict(REARED, root=(0, 2.0, 1.2), thorax=(-34, 0, 0), head=(36, 0, 0))
    c.k(.55, "out", **up)
    c.k(1.0, "linear", **up)
    for name, s_ in (("foreL", 1), ("foreR", -1)):
        aloft = dict(pole=(s_, .3, -.1), blade=(.3 * s_, -.12, 1.0))
        c.k(.55, "out", **{name: foot(name, 10.0 * s_, -5.0, 20.0, **aloft)})
        c.k(1.0, "linear", **{name: foot(name, 10.4 * s_, -4.4, 22.0, **aloft)})
    c.k(1.14, "snap", **LOW)
    c.k(1.9, "linear", **LOW)
    both(c, 1.14, "snap", 6.4, -15.0, 3.0)
    both(c, 1.9, "linear", 6.4, -15.0, 3.0)
    c.k(2.3, "out", root=(0, 1.0, -1.2), thorax=(-10, 0, 0), head=(14, 0, 0), sac=(9, 0, 8))
    both(c, 2.25, "out", 6.6, -12.4, .25)
    c.k(2.7, "inout", **LEVEL)
    c.mark("glint", .55).mark("release", 1.0).mark("trail_on", 1.1).mark("trail_off", 2.0).mark("recover", 2.3)
    recover(c, 2.7, 3.4, gap=.16)
    return scuttle(c, 1.0, 2.3)


def pounce():
    c = Clip("attack_pounce", 3.2)
    both(c, .06, "linear", 5.9, -11.2, 0)
    crouch = dict(LOW, root=(0, 1.2, -2.6), head=(8, 0, 0), sac=(14, 0, 0))
    c.k(.6, "out", **crouch)
    c.k(.9, "linear", **crouch)
    # low, and the blades drawn out wide: that is the warning
    for name, s_ in (("foreL", 1), ("foreR", -1)):
        aloft = dict(pole=(s_, .3, -.1), blade=(.6 * s_, -.12, 1.0))
        c.k(.6, "out", **{name: foot(name, 11.0 * s_, -7.0, 13.0, **aloft)})
        c.k(.9, "linear", **{name: foot(name, 11.4 * s_, -6.6, 14.0, **aloft)})
    c.k(1.2, "snap", **REARED)
    both(c, 1.2, "snap", 10.6, -9.0, 8.0, **OPEN)
    c.k(1.55, "in", **LOW)
    both(c, 1.6, "strike", 3.4, -15.5, .25, pole=(1.5, .1, .5), blade=(0, -.75, -.66))
    c.k(1.72, "out", root=(0, -.6, -2.6), thorax=(22, 0, 0), sac=(-12, 0, 0))
    c.k(2.3, "linear", root=(0, -.5, -2.3), thorax=(20, 0, 0), sac=(-4, 0, 0))
    both(c, 2.3, "linear", 3.4, -15.5, .25, pole=(1.5, .1, .5), blade=(0, -.75, -.66))
    c.k(2.6, "inout", **LEVEL)
    c.mark("glint", .5).mark("release", .9).mark("hit1", 1.6).mark("thud1", 1.6).mark("recover", 2.3)
    recover(c, 2.6, 3.2, gap=.14)
    return airborne(c, ((.9, 0, "linear"), (1.22, 11, "out"), (1.57, 0, "in")))


def drop():
    c = Clip("attack_drop", 4.0)
    both(c, .06, "linear", 5.9, -11.2, 0)
    # she gathers, and goes up her own thread out of reach
    c.k(.6, "out", **dict(LOW, root=(0, .4, -2.4)))
    c.k(.9, "linear", **dict(LOW, root=(0, .4, -2.4)))
    hung = dict(root=(0, 0, 0), thorax=(18, 0, 0), neck=(10, 0, 0), head=(20, 0, 0), sac=(16, 0, 0), body3=(8, 0, 0), wingL=(0, 30, 0), wingR=(0, -30, 0))
    c.k(1.4, "inout", **hung)
    c.k(1.95, "linear", **hung)
    both(c, 1.4, "inout", 5.0, -6.0, 4.0)
    c.k(2.2, "in", **dict(LOW, root=(0, -.3, -3.0), thorax=(16, 0, 0)))
    both(c, 2.2, "strike", 10.5, -13.0, .25)
    c.k(2.34, "out", root=(0, 0, -1.6), sac=(14, 0, 0))
    c.k(3.0, "linear", root=(0, -.3, -2.4), thorax=(14, 0, 0), sac=(-6, 0, 0))
    both(c, 3.0, "linear", 10.5, -13.0, .25)
    c.k(3.3, "inout", **LEVEL)
    c.mark("glint", .5).mark("release", 1.6).mark("hit1", 2.2).mark("thud1", 2.2).mark("recover", 3.0)
    recover(c, 3.3, 4.0, gap=.14)
    return airborne(c, ((.9, 0, "linear"), (1.4, 30, "inout"), (1.95, 31, "linear"), (2.2, 0, "in")))


def all_clips():
    walk = Clip("walk", 3.6, fn=drag(1, 6.0), loop=True)
    back = Clip("walk_back", 4.0, fn=drag(-1, 4.4), loop=True)
    walk.marks = {"step1": round(walk.length * .42), "step2": round(walk.length * .92), "stride": 6.0}
    run = Clip("run", .9, fn=drag(1, 7.5), loop=True)
    run.marks = {"step1": round(run.length * .42), "step2": round(run.length * .92), "stride": 7.5}
    back.marks = {"step1": round(back.length * .4), "step2": round(back.length * .9), "stride": 4.4}
    lefts = Clip("turn_left", 1.2, fn=turning(-1, 1.2), loop=True)
    rights = Clip("turn_right", 1.2, fn=turning(1, 1.2), loop=True)
    return [Clip("idle", 8.0, fn=idle_fn, loop=True), Clip("sleep", 6.0, fn=sleep_fn, loop=True), wake(), roar(), walk, run, back, lefts, rights, notice(), airborne(stab(), ((.56, 0, "linear"), (.65, 1.0, "out"), (.74, 0, "in")), .5),
            airborne(feint(), ((1.04, 0, "linear"), (1.13, 1.0, "out"), (1.24, 0, "in")), .5), rush(), pounce(), drop(), silk(), dust(), eggs(), shriek(),
            airborne(roll(), ((1.0, 0, "linear"), (1.13, 2.0, "out"), (1.27, 0, "in")), .6), flinch(), kneel(), rise(), Clip("pinned", 1.6, fn=pinned_fn, loop=True), phase2(), phase3(), roar2(), roar3(),
            death("death", .9, False), death("death_full", 5.0, True)]


# ---------------------------------------------------------------- the stored form

def mix(a, b, x):
    return R.add(R.mul(a, 1 - x), R.mul(b, x))


def store(clip, frames):
    """Like skeleton.store, with the travel of the stays (MobClip's at) on the same frames as their turns."""
    raw = {"length": round(clip.length / 60, 4), "fps": 60,
           "marks": {n: round(f / 60, 4) if n != "stride" else f for n, f in clip.marks.items()}, "joints": {}, "at": {}}
    names = [n for n in SKELETON.names if clip.only is None or n in clip.only]
    for n in names:
        quats = []
        for f in frames:
            q = f[n].quat()
            if quats and sum(i * j for i, j in zip(quats[-1], q)) < 0:
                q = tuple(-c for c in q)
            quats.append(q)
        room = .12 if n[:3] in ("Mid", "For", "Hin") else .9 if n.startswith(("Feeler", "Veil", "Wing", "Chain")) else .3
        keep = set(C._thin(quats, R.slerp, R.quat_angle, lambda a, b: R.quat_angle(a, b) > C.WIDEST, [room] * len(quats)))
        moves = n.startswith("Anchor")
        places = [f[n].p for f in frames]
        if moves:
            keep |= set(C._thin(places, mix, lambda a, b: R.size(R.sub(a, b)) / .05, lambda a, b: False))
        keep = sorted(keep)
        if len(keep) == 1 and R.quat_angle(quats[0], (0, 0, 0, 1)) < 0.1 and not moves and clip.only is None:
            continue
        raw["joints"][n] = [v for i in keep for v in [i] + [round(c * C.QUAT) for c in quats[i]]]
        if moves:
            raw["at"][n] = [v for i in keep for v in [i] + [round(c * C.STUDS) for c in places[i]]]
    places = [(0, 0, 0) if clip.only else f["Root"].p for f in frames]
    keep = C._thin(places, mix, lambda a, b: R.size(R.sub(a, b)) / .01, lambda a, b: False)
    raw["root"] = [v for i in keep for v in [i] + [round(c * C.STUDS) for c in places[i]]]
    return raw


def files(raws):
    S.WHOLE = 120000
    S.LOOPS = S.LOOPS + ("sleep", "walk_back", "turn_left", "turn_right", "phase2", "phase3")
    texts = S.files(KIND, {k: {x: y for x, y in v.items() if x != "at"} for k, v in raws.items()})
    for name, text in texts.items():
        text = text.replace("generated by art/mobs/animate.py from", "generated by")
        for clip, raw in raws.items():
            head = f"\t{clip} = {{\n"
            if raw["at"] and head in text:
                line = "\t\tat = { " + ", ".join(f'{j} = "{C.text(v, 3)}"' for j, v in raw["at"].items()) + " },\n"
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

# ellipsoids of the body in rest places: part, centre and radii in Blender space
SOLID = (("Body1", (0, 3.0, 3.5), (2.5, 2.5, 2.7)), ("Body2", (0, 6.2, 4.25), (3.9, 3.1, 3.8)), ("Body3", (0, 10.3, 4.35), (4.1, 3.2, 3.9)),
         ("Body4", (0, 14.0, 3.35), (2.9, 2.8, 2.7)), ("Thorax", (0, -2.7, 9.4), (1.45, 1.2, 2.4)), ("Head", (0, -3.9, 14.4), (1.1, 1.0, 1.5)))


def limbs(pose, name):
    """Points along a leg, the hip's own end left out."""
    leg = LEGS[name]
    hip_j, knee_j, ankle_j = leg["joints"]
    out = []
    for part, a, b, first in ((CHILD[hip_j], leg["hip"], leg["knee"], .45), (CHILD[knee_j], leg["knee"], leg["ankle"], 0),
                              (CHILD[ankle_j], leg["ankle"], leg["tip"], 0)):
        for i in range(9):
            u = first + (1 - first) * i / 8
            out.append((part, pose[part].point(V(tuple(p + (q - p) * u for p, q in zip(a, b))))))
    return out


def inside_body(pose, name):
    """Parts of one leg that are inside her: (depth 0..1, leg part, body part)."""
    worst = (0.0, "", "")
    for part, p in limbs(pose, name):
        for solid, centre, radii in SOLID:
            if solid == "Thorax" and name.startswith("fore") and part.startswith("ForeUpper"):
                continue
            q = pose[solid].inv().point(p)
            c = V(centre)
            d = sum(((q[i] - c[i]) / r) ** 2 for i, r in enumerate((radii[0], radii[2], radii[1]))) ** .5
            if 1 - d > worst[0]:
                worst = (1 - d, part, solid)
    return worst


def tip_of(pose, name):
    leg = LEGS[name]
    return pose[CHILD[leg["joints"][2]]].point(V(leg["tip"]))


def far_point(part):
    pivot = next(p for n, _, c, p in SKELETON.joints if c == part)
    return max(POINTS[part], key=lambda q: R.size(R.sub(q, pivot)))


TRACKED = {"mask": ("Head", min(POINTS["Head"], key=lambda q: q[2])), "tail": ("Sac", max(POINTS["Sac"], key=lambda q: q[2])),
           "feelers": ("Feeler2L", far_point("Feeler2L")), "back": ("Body3", (0, 8.4, 10.3))}


def measure(clip, raw, goals, shorts):
    name = clip.name
    bodies = [posed(replay(raw, f)) for f in range(clip.length + 1)]
    size = sum(len(j) // 5 for j in raw["joints"].values())
    print(f"{name:16s} {raw['length']:.2f} s {size:4d} keys  " + " ".join(f"{n}={v}" for n, v in raw["marks"].items() if n != "own"))
    if clip.only:
        return
    lows = {p: min((lowest(b[p], p), f) for f, b in enumerate(bodies)) for p in POINTS if not p.startswith("Anchor")}
    under = [f"{p} {v:.2f} at f{f}" for p, (v, f) in lows.items() if v < (-.45 if p in BODIES else -.25)]
    if under:
        print("    !! under the floor: " + ", ".join(under))
    short = {}
    for f, one in enumerate(shorts):
        for leg, v in one.items():
            if v > short.get(leg, (0, 0))[0]:
                short[leg] = (v, f)
    for leg, (v, f) in short.items():
        if v > .15:
            print(f"    !! {leg} cannot reach its place by {v:.2f} at f{f}")
    if clip.slides:
        slide = (0.0, "", 0)
        stride = clip.marks.get("stride")
        for leg in LEGNAMES:
            for f in range(1, clip.length + 1):
                a, b = goals[f - 1][leg], goals[f][leg]
                if b[2] > LEGS[leg]["tip"][2] + .02 or abs(a[2] - b[2]) > .02:
                    continue
                moved = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5
                if not stride and not name.startswith("turn") and moved > .001:
                    continue
                got = tip_of(bodies[f], leg)
                d = R.size(R.sub(got, V(b)))
                if d > slide[0] and leg not in shorts[f]:
                    slide = (d, leg, f)
        print(f"    planted feet off their place at most {slide[0]:.2f} ({slide[1]} f{slide[2]})")
    deep = {}
    for f, b in enumerate(bodies):
        for leg in LEGNAMES:
            d, part, solid = inside_body(b, leg)
            if d > .12 and d > deep.get((part, solid), (0, 0))[0]:
                deep[part, solid] = (d, f)
    for (part, solid), (d, f) in deep.items():
        print(f"    !! {part} into {solid}: {d:.2f} of its radius at f{f}")
    near, at_ = 99.0, 0
    for f, b in enumerate(bodies):
        one, other = ([q for part, q in limbs(b, leg) if part == CHILD[LEGS[leg]["joints"][2]]] for leg in ("foreL", "foreR"))
        d = min(R.size(R.sub(p, q)) for p in one for q in other)
        if d < near:
            near, at_ = d, f
    if near < .8:
        print(f"    !! the blades come within {near:.2f} of each other at f{at_}")
    if name in ("kneel", "pinned", "death_full", "death"):
        print(f"    mask lowest at the end: {lowest(bodies[-1]['Head'], 'Head'):.2f}")
    track = {leg: [tip_of(b, leg) for b in bodies] for leg in ("foreL", "foreR", "midL", "hindL")}
    track.update({k: [b[p].point(q) for b in bodies] for k, (p, q) in TRACKED.items()})
    speed = {k: [R.size(R.sub(v[f], v[f - 1])) * 60 for f in range(1, len(v))] for k, v in track.items()}
    for mark, at in clip.marks.items():
        if mark != "hit1":
            continue
        best = max((k for k in speed if k != "feelers"), key=lambda k: max(speed[k][max(at - 8, 0):at]))
        peak = max(speed[best][max(at - 8, 0):at])
        fast = 0
        while at - fast - 1 >= 0 and speed[best][at - fast - 1] > peak * .35:
            fast += 1
        where = track[best][at]
        after = sum(speed[best][at + 8:at + 24]) / 16
        print(f"    {mark}: {best} {peak:.0f} studs/s, fast for {fast / 2:.1f} frames at 30, after it {after:.1f}; "
              f"at contact right={where[0]:.1f} up={where[1]:.1f} forward={-where[2]:.1f}")
    if not clip.loop:
        print("    peak: " + ", ".join(f"{k} {max(v):.0f}" for k, v in speed.items()) + " studs/s")
    else:
        a, b = replay(raw, 0), replay(raw, clip.length)
        seam = max(R.quat_angle(a[n].quat(), b[n].quat()) for n in SKELETON.names)
        jump = max(R.size(R.sub(a[n].p, b[n].p)) for n in a)
        if seam > .9 or jump > .05:
            print(f"    !! the loop jumps by {seam:.1f} degrees, {jump:.2f} studs")
        print("    peak: " + ", ".join(f"{k} {max(v):.0f}" for k, v in speed.items()) + " studs/s")


# ---------------------------------------------------------------- strips

def inside(args):
    import bpy
    from mathutils import Matrix

    import look
    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(MODEL, KIND + ".blend"))
    look.stage(back=(.50, .56, .62))
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = 5
    objects = {p: s.objects.get(p) or s.objects[f"{KIND}_{p}"] for p in CARD["parts"]}
    for o in list(s.collection.all_objects):
        if o.type == "MESH" and o not in objects.values() and not o.name.startswith("ground"):
            o.hide_render = True
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    man = stage.block_player()
    cam = look.camera((0, 0, 9), 0, 0, 90, ortho=34)
    cu = bpy.data.curves.new("label", "FONT")
    label = bpy.data.objects.new("label", cu)
    label.parent = cam
    s.collection.objects.link(label)
    cu.materials.append(look.plain("ink", (0.02, 0.02, 0.02)))
    cu.materials.append(look.plain("hot", (0.9, 0.12, 0.0), True))
    label.visible_shadow = False
    made = {c.name: c for c in all_clips()}
    size = 360
    black = "--black" in args
    if black:
        ink = look.plain("black", (0, 0, 0), True)
        for o in objects.values():
            o.data.materials.clear()
            o.data.materials.append(ink)
        man.hide_render = True
    sheet = {"front": [], "side": []}
    for name in [a for a in args if a in made] or [n for n, c in made.items() if not c.only and (not black or n.startswith("attack"))]:
        clip = made[name]
        raw = store(clip, build(clip)[0])
        hits = sorted({f for k, f in clip.marks.items() if k == "hit1"})
        picks = [round(i * clip.length / 11) for i in range(12)]
        must = hits + ([clip.marks["release"]] if "release" in clip.marks else [])
        for h in must:
            if h in picks:
                continue
            i = min(range(1, 11), key=lambda i: abs(picks[i] - h) + (999 if picks[i] in must else 0))
            picks[i] = h
        picks.sort()
        if black:
            # the warning alone, as it is held
            picks = [clip.marks["release"]]
        rows = {"side": [], "front": []}
        for f in picks:
            turns = replay(raw, f)
            parts = posed(turns)
            for part, o in objects.items():
                cf = parts[part]
                o.matrix_world = M @ Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]),
                                             (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1))) @ M.inverted()
            for view, turn, down in (("side", -90, 6), ("front", 0, 9)):
                reach_ = 40.0
                middle = (0, 1.5 if view == "side" else 0, 12.5)
                stage.stand(man, (0, -20.5, 0) if view == "side" else (14.5, -8, 0), 0)
                look.camera(middle, turn, down, 90, ortho=reach_)
                cu.body = f"{f / 60:.2f} " + " ".join(k for k, v in clip.marks.items() if v == f and k not in ("own", "stride"))
                cu.size = reach_ * 0.055
                label.location = (-reach_ * 0.48, reach_ * 0.43, -5)
                label.matrix_parent_inverse = Matrix()
                for sp in cu.body_format:
                    sp.material_index = 1 if f in hits else 0
                rows[view].append(look.shoot(size, size))
        if black:
            for v in sheet:
                sheet[v] += rows[v]
            continue
        look.sheet([rows["side"][:6], rows["side"][6:], rows["front"][:6], rows["front"][6:]], f"{KIND}_{name}.jpg")
    if black:
        look.sheet([sheet["front"], sheet["side"]], f"{KIND}_warnings.jpg")


def main(args):
    if "--film" in args:
        import build as blender_build
        blender_build.blender(os.path.abspath(__file__), args[args.index("--film") + 1:])
        return
    raws = {}
    only = [a for a in args if not a.startswith("--")]
    for clip in all_clips():
        if only and clip.name not in only:
            continue
        frames, goals, shorts = build(clip)
        raws[clip.name] = store(clip, frames)
        measure(clip, raws[clip.name], goals, shorts)
    if "--check" in args or only:
        return
    texts = files(raws)
    for name, text in texts.items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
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
