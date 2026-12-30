"""The Dust Heir's clips: a duellist, arrogant and precise. He is very still, tilts his head, then he is gone. Speed
comes from the stillness before and the held pose after. docs/combat/DUST_HEIR.md has the table.

    python3 art/mobs/clips_dust_heir.py                   writes MobClips/dust_heir*.luau and prints the measures
    python3 art/mobs/clips_dust_heir.py --strips [names]  the same, then 12 frames of each clip from side and front
    python3 art/mobs/clips_dust_heir.py --dry [names]     measures only

Poses are in skeleton space (art/mobs/pose_biped.py): +x his right, +y up, -z forward. Feet are offsets in the world
from where the clip began, the travel the server does is taken off again. Frames are at 60, times in seconds."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "out")
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
REVIEW = os.path.join(OUT, "review", "creatures", "dust_heir_clips")

import pose_biped as P  # noqa: E402
import skeleton as S  # noqa: E402
from untwist import untwist  # noqa: E402

R = P.R
CF = S.CF
FPS = 60
BALL = .42
NEEDLE = {"Right": (-2.74, -3.45, .85), "Left": (2.62, -2.85, 1.30)}       # the tips in Blender space, as in dust_heir.py
WRIST = {"Right": (-2.12, -.22, 4.02), "Left": (2.12, -.22, 4.02)}
WINGS = ("WingR1", "WingR1Tip", "WingR2", "WingL1", "WingL1Tip", "WingL2")


def rig():
    with open(os.path.join(OUT, "creatures", "dust_heir", "dust_heir.rig.json")) as f:
        card = json.load(f)
    with open(os.path.join(HERE, "work", "dust_heir.points.json")) as f:
        points = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    rg = P.Biped(joints, points)
    rg.tip, rg.root_of = {}, {}
    for side, sx in (("Right", -1), ("Left", 1)):
        rg.tip[side] = P.to_skeleton(NEEDLE[side])
        w = WRIST[side]
        rg.root_of[side] = P.to_skeleton((w[0] + sx * .20, w[1] + .02, w[2] + .06))
    return rg


# ---------------------------------------------------------------- the stance

STILL = dict(hips=(0, -.22, 0), root=(2, -9, 0), waist=(1, 4, 0), neck=(9, 7, -5),
             rh=(2.20, 4.35, -.45), ra=(.05, -1, -.28), rb=(0, 0, 1), rp=(.9, -.1, .5), rn=(.22, -.52, -.82),
             lh=(-1.90, 4.55, -.60), la=(.0, -1, -.45), lb=(0, 0, 1), lp=(-.9, -.2, .4), ln=(-.12, -.55, -.83),
             wr=(-34, -64), wl=(-46, -48), tp=(0,), hd=(-6, -20), fr=(0, 0, 0), fl=(0, 0, 0),
             turn=(0,), jit=(0,), lie=(0,))
STAND = {"r": (.16, .55, -24), "l": (-.02, -.50, 8)}

EASE = {"linear": lambda x: x, "in": lambda x: x ** 2, "strike": lambda x: x ** 1.6, "out": lambda x: 1 - (1 - x) ** 2,
        "snap": lambda x: 1 - (1 - x) ** 3, "heavy": lambda x: x ** 3, "inout": lambda x: x * x * (3 - 2 * x),
        "back": lambda x: 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2}
UNIT = ("ra", "rb", "rp", "rn", "la", "lb", "lp", "ln")
SHOULDER = {"rh": (1.20, 7.78, .10), "lh": (-1.20, 7.78, .10)}
LEAD = {"hips": 3, "root": 3, "waist": 1}


def F(sec):
    return round(sec * FPS)


def _turn(u, v, x):
    u, v = R.unit(u), R.unit(v)
    d = max(-1.0, min(1.0, R.dot(u, v)))
    w = math.acos(d)
    if w < 1e-4:
        return v
    if w > 3.12:
        v = R.unit(R.add(v, (.03, .05, .02)))
    return R.unit(R.add(R.mul(u, math.sin((1 - x) * w) / math.sin(w)), R.mul(v, math.sin(x * w) / math.sin(w))))


def plus(a, b):
    return tuple(i + j for i, j in zip(a, b))


def yawed(v, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)


class Move:
    def __init__(self, name, seconds, phase=1, loop=False, start=None):
        self.name, self.n, self.phase, self.loop = name, F(seconds), phase, loop
        self.stance = {**STILL, **(start or {})}
        self.keys = {c: [(0, self.stance[c], "inout")] for c in STILL}
        self.steps = {"r": [], "l": []}
        self.start = {s: STAND[s] for s in "rl"}
        self.heels = {"r": [], "l": []}
        self.travel, self.marks, self.note = [], {}, {}
        self.pole = None

    def k(self, sec, ease="inout", **channels):
        frame = F(sec)
        for c, v in channels.items():
            v = tuple(v) if isinstance(v, (tuple, list)) else (v,)
            self.keys[c] = [k for k in self.keys[c] if k[0] != frame] + [(frame, v, ease)]
        return self

    def pose(self, sec, pose, ease="inout", **more):
        return self.k(sec, ease, **{**pose, **more})

    def hold(self, sec, *channels):
        """The channels stay as they were at their last key until this moment."""
        for c in channels or [c for c in STILL if len(self.keys[c]) > 1]:
            last = max(self.keys[c], key=lambda k: k[0])
            self.k(sec, "linear", **{c: last[1]})
        return self

    def back(self, sec, ease="inout", **changes):
        return self.k(sec, ease, **{**self.stance, **changes})

    def step(self, side, a, b, x, z, yaw, high=.45):
        self.steps[side].append((F(a), F(b), (x, z, yaw), high))
        return self

    def heel(self, side, *keys):
        self.heels[side] += [(F(t), v) for t, v in keys]
        return self

    def move(self, a, b, dx, dz):
        self.travel.append((F(a), F(b), dx, dz))
        return self

    def mark(self, name, sec):
        self.marks[name] = F(sec)
        return self

    def gone(self, f):
        x = z = 0.0
        for a, b, dx, dz in self.travel:
            u = min(max((f - a) / max(b - a, 1), 0), 1)
            x, z = x + dx * u, z + dz * u
        return (x, 0.0, z)

    def value(self, c, f):
        keys = sorted(self.keys[c], key=lambda k: k[0])
        if f <= keys[0][0]:
            return keys[0][1]
        for (a, p, _), (b, q, ease) in zip(keys, keys[1:]):
            if f < b:
                x = EASE[ease]((f - a) / (b - a))
                if c in UNIT:
                    return _turn(p, q, x)
                if c in SHOULDER:
                    o = SHOULDER[c]
                    u, v = R.sub(p, o), R.sub(q, o)
                    return R.add(o, R.mul(_turn(u, v, x), R.size(u) + (R.size(v) - R.size(u)) * x))
                return tuple(i + (j - i) * x for i, j in zip(p, q))
        return keys[-1][1]

    def jumping(self, f):
        return any(b - a <= 2 and a <= f <= b + 1 for a, b, _, _ in self.travel)

    def foot(self, side, f):
        at = self.start[side]
        lift = 0.0
        for a, b, to, high in sorted(self.steps[side]):
            if f >= b:
                at = to
            elif f > a:
                u = (f - a) / (b - a)
                s = u * u * (3 - 2 * u)
                at = tuple(i + (j - i) * s for i, j in zip(at, to))
                lift = high * math.sin(math.pi * u) ** .7
                break
            else:
                break
        heel = 0.0
        keys = sorted(self.heels[side])
        if keys and f >= keys[0][0]:
            heel = keys[-1][1]
            for (a, p), (b, q) in zip(keys, keys[1:]):
                if a <= f < b:
                    heel = p + (q - p) * (f - a) / (b - a)
                    break
        return at[0], at[1], at[2], lift, heel


# ---------------------------------------------------------------- solving

def shoulders(rg, turns):
    body = rg.parts(turns)["UpperTorso"]
    return {s: body.point(rg.pivot[s + "Shoulder"]) for s in ("Right", "Left")}


def solve_frame(m, rg, f, drop=0.0):
    g = m.gone(f)

    def val(c):
        return m.value(c, min(m.n, f + LEAD.get(c, 0)) if not m.loop else f)
    spin = val("turn")[0]
    hips = yawed(val("hips"), spin)
    root = val("root")
    jit = val("jit")[0]
    shake = math.sin(f * 2.1) * jit
    ry, rl = val("wr")
    ly, ll = val("wl")
    tip = val("tp")[0]
    hind, hy = val("hd")
    pose = dict(hips=(hips[0] + .03 * shake, hips[1] - drop, hips[2]), root=(root[0], root[1] + spin, root[2] + 1.6 * shake),
                waist=R.add(val("waist"), (0, 2.5 * shake, 0)), neck=R.add(val("neck"), (0, -1.5 * shake, 0)),
                WingR1=(0, ry, rl + 3 * shake), WingL1=(0, -ly, -ll + 3 * shake), WingR1Tip=(0, tip, tip * .4), WingL1Tip=(0, -tip, -tip * .4),
                WingR2=(0, hy, hind + 2 * shake), WingL2=(0, -hy, -hind + 2 * shake), RightFeelerJoint=val("fr"),
                LeftFeelerJoint=(val("fl")[0], -val("fl")[1], -val("fl")[2]))
    wanted = {}
    for side, key in (("r", "rfoot"), ("l", "lfoot")):
        x, z, yaw, lift, heel = m.foot(side, f)
        local = (x - g[0], z - g[2])
        pose[key] = dict(x=local[0], z=local[1], yaw=yaw, lift=lift, heel=heel)
        if m.pole:
            # a long stride lays the shin along a level pole and the leg rolls over: the knee is led upward
            pose[key]["pole"] = (m.pole[0] + (.06 if side == "r" else -.06), m.pole[1], m.pole[2])
        wanted[side] = (local, lift)
    hand = {}
    for side, s in (("Right", "r"), ("Left", "l")):
        hand[side] = dict(wrist=yawed(val(s + "h"), spin), along=yawed(val(s + "a"), spin), back=yawed(val(s + "b"), spin),
                          pole=yawed(val(s + "p"), spin))
    turns = rg.solve({**pose, "rhand": hand["Right"], "lhand": hand["Left"]})
    # the hands are written for an upright body: they go along with the shoulders, or a lunge would fold the arms away
    if not hasattr(rg, "stood"):
        rg.stood = shoulders(rg, rg.solve(dict(hips=STILL["hips"], root=STILL["root"], waist=STILL["waist"], neck=STILL["neck"])))
    now = shoulders(rg, turns)
    for side in hand:
        was = yawed(rg.stood[side], spin)
        hand[side]["wrist"] = R.add(hand[side]["wrist"], (now[side][0] - was[0], 0.0, now[side][2] - was[2]))
    turns = rg.solve({**pose, "rhand": hand["Right"], "lhand": hand["Left"]})
    for side, s in (("Right", "r"), ("Left", "l")):
        needle(rg, turns, side, yawed(val(s + "n"), spin))
    lie = val("lie")[0]
    if lie > 0:
        solid = [p for p in rg.points if not p.startswith("Wing") and not p.endswith(("Needle", "Feeler"))]
        low = rg.lowest(turns, solid)
        turns["Root"] = turns["Root"].at(R.add(turns["Root"].p, (0, -low * lie, 0)))
    return turns, wanted


def needle(rg, turns, side, way):
    """The needle points where the move says, and is bent up where it would go through the floor."""
    name = side + "Needle"
    rest = R.unit(R.sub(rg.tip[side], rg.root_of[side]))
    way = R.unit(way)
    for _ in range(24):
        stood = rg.parts(turns)
        want = stood[side + "Hand"].rot().inv().turn(way)
        turns[side + "NeedleJoint"] = P.aim(rest, (1, 0, 0), want, (1, 0, 0))
        if rg.parts(turns)[name].point(rg.tip[side])[1] > .08 or way[1] > .95:
            return
        way = R.unit((way[0], way[1] + .08, way[2]))


def ball_of(rg, parts, side):
    name = {"r": "Right", "l": "Left"}[side]
    ankle = rg.pivot[name + "Ankle"]
    return parts[name + "Foot"].point((ankle[0], 0, ankle[2] - BALL))


def rest_ball(rg, side):
    ankle = rg.pivot[{"r": "Right", "l": "Left"}[side] + "Ankle"]
    return (ankle[0], 0, ankle[2] - BALL)


def solve(m, rg):
    drops = []
    for f in range(m.n + 1):
        d = 0.0
        while True:
            turns, wanted = solve_frame(m, rg, f, d)
            parts = rg.parts(turns)
            miss = 0.0
            for side, ((x, z), lift) in wanted.items():
                if lift < .01 and not m.value("lie", f)[0]:
                    want = R.add(rest_ball(rg, side), (x, 0, z))
                    got = ball_of(rg, parts, side)
                    miss = max(miss, math.hypot(got[0] - want[0], got[2] - want[2]))
            if miss < .02 or d > 1.4:
                break
            d += .06
        drops.append(d)
    n = len(drops)
    at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
    wide = [max(drops[at(i + j)] for j in range(-5, 6)) for i in range(n)]
    frames, gone = [], []
    for f in range(n):
        d = max(sum(wide[at(f + j)] for j in range(-5, 6)) / 11, drops[f])
        frames.append(solve_frame(m, rg, f, d)[0])
        gone.append(m.gone(f))
    untwist(rg.skeleton, frames, m.loop)
    follow(m, rg, frames, gone)
    return frames, gone


def follow(m, rg, frames, gone):
    """Wings and feelers are dragged behind what moves them and ring out afterwards. No wing goes into the floor."""
    n = len(frames)
    loop = m.loop
    span = n - 1 if loop else n
    #        joint           of part       stiff damp pitch roll yaw
    chain = [(j, "UpperTorso", 320, 18, 0.0) for j in ("WingR1", "WingL1")] + \
            [(j, "UpperTorso", 190, 13, 1.0) for j in ("WingR2", "WingL2")] + \
            [(j, j[:5] + "1", 150, 10, 1.0) for j in ("WingR1Tip", "WingL1Tip")] + \
            [(j, "Head", 130, 9, 1.0) for j in ("RightFeelerJoint", "LeftFeelerJoint")]
    for joint, holder, stiff, damp, loose in chain:
        feeler = "Feeler" in joint
        state = [0.0, 0.0, 0.0, 0.0]
        out = [(0.0, 0.0)] * n
        sx = 1 if ("R" in joint[:5]) else -1
        for turn_ in range(3 if loop else 1):
            for f in range(span):
                prev = frames[f - 1] if f else (frames[span - 1] if loop else frames[0])
                here = rg.parts(frames[f])[holder]
                there = rg.parts(prev)[holder]
                tail = R.add(rg.pivot[joint], (sx * (.4 if feeler else 2.2), 1.2 if feeler else -1.0, .6))
                g = gone[f]
                h = gone[f - 1] if f else (R.sub(gone[0], R.sub(gone[-1], gone[-2])) if loop else gone[0])
                vel = R.mul(R.sub(R.add(here.point(tail), g), R.add(there.point(tail), h)), FPS)
                if loop and "speed" in m.note:
                    vel = R.add(vel, m.note["speed"])
                local = here.rot().inv().turn(vel)
                # a jump of the whole body (the blink) is no wind
                if R.size(local) > 60:
                    local = (0, 0, 0)
                if feeler:
                    want_p = max(-30, min(30, -local[2] * 1.6 - local[1] * 1.2))
                    want_r = max(-18, min(18, local[0] * 1.4))
                else:
                    want_p = max(-24, min(24, (local[2] * 1.1 + local[1] * .9) * (.6 + loose)))      # roll: up and down
                    want_r = max(-20, min(20, -local[2] * .9))                                       # yaw: fore and aft
                for i, want in ((0, want_p), (2, want_r)):
                    state[i + 1] += (stiff * (want - state[i]) - damp * state[i + 1]) / FPS
                    state[i] += state[i + 1] / FPS
                out[f] = (state[0], state[2])
        for f in range(n):
            p, r = out[0 if loop and f == n - 1 else f]
            if joint not in frames[f]:
                continue
            if feeler:
                add = P.turn((p, 0, r * sx))
            else:
                add = P.turn((0, r * sx, -p * sx))
            frames[f][joint] = frames[f][joint] * add
    # off the floor: the wing is raised as far as it takes, softly
    for side, sx in (("R", 1), ("L", -1)):
        base = "Wing" + side
        for joint, parts in ((base + "1", (base + "1", base + "1Tip")), (base + "2", (base + "2",))):
            need = []
            for f in range(n):
                was = frames[f][joint]
                a = 0
                while rg.lowest(frames[f], parts) < .04 and a < 90:
                    a += 4
                    frames[f][joint] = was * P.turn((0, 0, sx * a))
                frames[f][joint] = was
                need.append(a)
            if not any(need):
                continue
            at = (lambda i: i % (n - 1)) if loop else (lambda i: min(max(i, 0), n - 1))
            wide = [max(need[at(i + j)] for j in range(-5, 6)) for i in range(n)]
            for f in range(n):
                a = max(sum(wide[at(f + j)] for j in range(-5, 6)) / 11, need[f])
                frames[f][joint] = frames[f][joint] * P.turn((0, 0, sx * a))


# ---------------------------------------------------------------- measures

# what a needle must not pass through: part -> (from joint, to joint or an offset, radius)
BODY = {"UpperTorso": ("Waist", (0, 2.0, 0), .42), "LowerTorso": ("Root", (0, .6, 0), .36), "Head": ("Neck", (0, 1.5, -.2), .36),
        "RightUpperLeg": ("RightHip", "RightKnee", .22), "LeftUpperLeg": ("LeftHip", "LeftKnee", .22),
        "RightLowerLeg": ("RightKnee", "RightAnkle", .17), "LeftLowerLeg": ("LeftKnee", "LeftAnkle", .17)}


def through(rg, parts):
    """How deep the deepest needle point lies inside the body, studs, and in what."""
    worst, where = 0.0, ""
    for side in ("Right", "Left"):
        needle_ = parts[side + "Needle"]
        for t in (.1, .3, .5, .7, .85, 1.0):
            q = needle_.point(R.add(rg.root_of[side], R.mul(R.sub(rg.tip[side], rg.root_of[side]), t)))
            for part, (a, b, radius) in BODY.items():
                p0 = rg.pivot[a]
                p1 = rg.pivot[b] if isinstance(b, str) else R.add(p0, b)
                p0, p1 = parts[part].point(p0), parts[part].point(p1)
                v = R.sub(p1, p0)
                u = max(0, min(1, R.dot(R.sub(q, p0), v) / max(R.dot(v, v), 1e-6)))
                deep = radius - R.size(R.sub(q, R.add(p0, R.mul(v, u))))
                if deep > worst:
                    worst, where = deep, f"{side[0]} in {part}"
    return worst, where


def measure(m, rg, frames, gone):
    slide, floor, last = 0.0, {}, {}
    tips = {s: [] for s in ("Right", "Left")}
    deep, deep_at = 0.0, ""
    for f, turns in enumerate(frames):
        parts = rg.parts(turns)
        g = gone[f]
        if "speed" in m.note:
            g = R.add(g, R.mul(m.note["speed"], f / FPS))
        for s in tips:
            tips[s].append(R.add(parts[s + "Needle"].point(rg.tip[s]), g))
        for side in "rl":
            _, _, _, lift, _ = m.foot(side, f)
            ball = R.add(ball_of(rg, parts, side), g)
            if lift < .01 and side in last and last[side][1] < .01 and not m.value("lie", f)[0] and not m.jumping(f):
                slide = max(slide, math.hypot(ball[0] - last[side][0][0], ball[2] - last[side][0][2]))
            last[side] = (ball, lift)
        if f % 2 == 0:
            d, where = through(rg, parts)
            if d > deep:
                deep, deep_at = d, f"{where} at {f / FPS:.2f}"
        if f % 4 == 0:
            for part, pts in rg.points.items():
                if part in parts:
                    low = min(parts[part].point(q)[1] for q in pts)
                    if low < -.15:
                        floor[part] = min(floor.get(part, 0), low)
    jumps = set()
    for a, b, dx, dz in m.travel:
        if b - a <= 2:
            jumps.update(range(a, b + 1))
    speed = {s: [0 if i in jumps else R.size(R.sub(v[i + 1], v[i])) * FPS for i in range(len(v) - 1)] for s, v in tips.items()}
    hits = []
    for name, at in sorted(m.marks.items(), key=lambda k: k[1]):
        if not name.startswith("hit"):
            continue
        lo, hi = max(at - 7, 0), min(at + 3, m.n)
        s = max(speed, key=lambda s: max(speed[s][lo:hi] or [0]))
        g = gone[at]
        reach, angles = 0.0, []
        for f in range(lo, hi + 1):
            d = R.sub(tips[s][f], gone[f] if "speed" not in m.note else g)
            reach = max(reach, math.hypot(d[0], d[2]))
            angles.append(math.degrees(math.atan2(d[0], -d[2])))
        for i in range(1, len(angles)):
            while angles[i] - angles[i - 1] > 180:
                angles[i] -= 360
            while angles[i] - angles[i - 1] < -180:
                angles[i] += 360
        hits.append(dict(name=name, at=at / FPS, needle=s, reach=reach, arc=(min(angles), max(angles)), speed=max(speed[s][lo:hi] or [0])))
    top = max(max(v or [0]) for v in speed.values())
    return dict(slide=slide, floor=floor, hits=hits, top=top, deep=deep, deep_at=deep_at)


# ---------------------------------------------------------------- loops

def idle(name, seconds, base=None, phase=1, low=False):
    """Still, but never a statue: he breathes from the hips, shifts his weight, looks for you and waits with his head
    tipped, then lifts one needle as if to see it."""
    base = {**STILL, **(base or {})}
    m = Move(name, seconds, phase, loop=True, start=base)
    n = m.n
    amp = .3 if name == "guard" else 1.0

    def step(x):
        x = min(max(x, 0), 1)
        return x * x * (3 - 2 * x)
    for f in range(0, n + 1, 3):
        a = math.tau * f / n
        u = f / n
        breath = math.sin(2 * a)
        late = math.sin(2 * a - .9)
        over = math.sin(a)
        tilt = step((u - .42) / .06) - step((u - .72) / .14)
        look = math.tanh(3.0 * math.sin(a - .5))
        flick = math.sin(math.pi * min(max((u - .76) / .2, 0), 1)) ** 2
        m.k(f / FPS, "linear",
            hips=R.add(base["hips"], (.28 * amp * over, -.14 * amp * breath, .08 * amp * math.sin(a + 1.2))),
            root=R.add(base["root"], (0, 5 * amp * math.sin(a - .4), -6 * amp * over)),
            waist=R.add(base["waist"], (-5.5 * amp * breath, -4 * amp * math.sin(a - .8), 4 * amp * over)),
            neck=R.add(base["neck"], (-3 * breath - 6 * tilt * amp, amp * (24 * look + 12 * tilt), amp * 36 * tilt)),
            rh=R.add(base["rh"], (.16 * amp * flick, amp * (.12 * late + .95 * flick), -.45 * amp * flick)),
            lh=R.add(base["lh"], (0, .12 * amp * math.sin(2 * a - 1.4), 0)),
            wr=plus(base["wr"], (6 * amp * max(late, 0), 18 * amp * max(late, 0))),
            wl=plus(base["wl"], (6 * amp * max(late, 0), 18 * amp * max(math.sin(2 * a - 1.2), 0))),
            tp=(base["tp"][0] + 12 * amp * math.sin(2 * a - 1.7),),
            hd=plus(base["hd"], (0, 10 * amp * math.sin(2 * a - 2.0))),
            fr=(20 * amp * math.sin(3 * a - 1) + 16 * flick, 0, -6 * amp * math.sin(a)),
            fl=(20 * amp * math.sin(3 * a - 2.4), 0, -6 * amp * math.sin(a - 1)))
    return m


def gait(name, seconds, direction, speed, duty, high, hips, run=False, base=None, phase=1, lean=None):
    """A loop walked on the spot: the server moves the body at `speed`, the standing foot goes back exactly as fast."""
    base = {**STILL, **(base or {})}
    m = Move(name, seconds, phase, loop=True, start=base)
    T = m.n
    dx, dz = direction
    stride = speed * seconds
    reach = stride * duty
    side = abs(dx) > .5
    m.note["speed"] = (dx * speed, 0, dz * speed)
    m.note["stride"] = round(stride, 3)
    home = {"r": (.16 + (.3 if side else 0), .15 if side else .12, -10), "l": (-.14 - (.3 if side else 0), -.30 if side else -.12, 8)}

    def foot(s, f):
        p = (f / T + (0 if s == "l" else .5)) % 1
        x0, z0, yaw = home[s]
        if p < duty:
            along, lift = reach / 2 - reach * (p / duty), 0.0
            heel = max(0, p / duty - .7) / .3 * (40 if run else 26)
        else:
            u = (p - duty) / (1 - duty)
            e = u * u * (3 - 2 * u)
            along, lift = -reach / 2 + reach * e, high * math.sin(math.pi * u) ** .8
            heel = (40 if run else 26) * max(0, 1 - u * 2.2)
        return x0 + dx * along, z0 + dz * along, yaw, lift, heel
    m.foot = foot
    tip = lean if lean is not None else -dz * (26 if run else 3)
    for f in (*range(0, T, 2), T):
        t = math.tau * f / T
        over = math.sin(t + math.tau * (.5 - duty) / 2 + .2)
        bob = math.cos(2 * t - math.tau * duty + (math.pi if run else 0))
        sw = math.cos(t)
        keys = dict(hips=R.add(base["hips"], (-.10 * over, hips + (.14 if run else .05) * bob, -.20 if run else -.06 * -dz)),
                    root=(base["root"][0] + tip, base["root"][1] - 6 * sw * -dz - 8 * dx, -4 * dx + 2 * over),
                    waist=R.add(base["waist"], (8 if run else 0, 7 * math.cos(t - .4) * -dz, 0)),
                    neck=R.add(base["neck"], (-tip * .9, 6 * sw * -dz + 4 * dx, 0)))
        if run:
            # the needles trail behind him
            keys.update(rh=(2.30, 4.55 + .15 * math.sin(2 * t), 1.15 + .15 * sw), lh=(-2.10, 4.65 + .15 * math.sin(2 * t), 1.00 - .15 * sw),
                        ra=(.2, -.7, .7), la=(-.2, -.7, .7), rn=(.22, -.28, .93), ln=(-.22, -.28, .93),
                        wr=(-52, -26), wl=(-52, -26), hd=(4, -40))
        else:
            amp = .3 if name.endswith("guard") else 1.0
            drop = math.sin(2 * t - math.tau * duty - .9)
            keys["hips"] = R.add(keys["hips"], (-.08 * amp * over, .10 * amp * bob, 0))
            keys["waist"] = R.add(keys["waist"], (-4 * amp * drop, 8 * amp * math.cos(t - .4), 4 * amp * over))
            # he watches you over every step, and looks past his own shoulder once a stride
            keys["neck"] = R.add(keys["neck"], (3 * amp * drop, amp * (-6 * math.cos(t - .4) + 9 * math.sin(t - 1.6)), 6 * amp * math.sin(t - 1.2)))
            keys.update(rh=R.add(base["rh"], (0, .14 * amp * math.sin(2 * t - 1), .45 * amp * sw)),
                        lh=R.add(base["lh"], (0, .14 * amp * math.sin(2 * t - 1), -.45 * amp * sw)),
                        wr=plus(base["wr"], (5 * amp * math.sin(t - 1.4), 13 * amp * math.sin(2 * t - 2.2))),
                        wl=plus(base["wl"], (-5 * amp * math.sin(t - 1.4), 13 * amp * math.sin(2 * t - 2.2))),
                        tp=(base["tp"][0] + 18 * amp * math.sin(2 * t - 3.0),), hd=plus(base["hd"], (0, 12 * amp * math.sin(2 * t - 2.8))),
                        fr=(16 * amp * math.sin(2 * t - 2.6), 0, 0), fl=(16 * amp * math.sin(2 * t - 3.1), 0, 0))
        m.k(f / FPS, "linear", **keys)
    m.mark("step1", 1 / FPS)
    m.mark("step2", (T // 2 + 1) / FPS)
    return m


def begin(name, seconds, phase=1, start=None):
    m = Move(name, seconds, phase, start=start)
    m.marks["own"] = 0
    return m


def home(m, a, b, dx=0.0, dz=0.0, first="l"):
    """Both feet back to the stance where the body has got to, one after the other."""
    mid = (a + b) / 2
    for side, (s, e) in zip((first, "r" if first == "l" else "l"), ((a, mid), (mid, b))):
        x, z, yaw = STAND[side]
        m.step(side, s, e, x + dx, z + dz, yaw, .3)


# ---------------------------------------------------------------- the attacks

CROSS = dict(hips=(0, -.80, .20), root=(6, 0, 0), waist=(8, 0, 0), neck=(2, 0, 0),
             rh=(-.95, 7.10, -1.55), ra=(-.75, .55, -.2), rb=(0, -.3, -1), rp=(1, -.6, -.2), rn=(-.75, .68, -.15),
             lh=(.95, 6.45, -2.10), la=(.75, .55, -.2), lb=(0, -.3, -1), lp=(-1, -.6, -.2), ln=(.75, .68, -.2),
             wr=(-32, -18), wl=(-32, -18), tp=(-6,), hd=(4, -20))
RSTAB = dict(hips=(0, -1.20, -.90), root=(12, 26, 0), waist=(10, 20, 0), neck=(-18, -40, 0),
             rh=(.75, 6.20, -3.55), ra=(-.06, -.10, -1), rb=(0, 0, 1), rp=(1, -.5, 0), rn=(-.04, -.14, -1),
             lh=(-2.05, 6.05, .55), la=(.1, -.2, -1), lp=(-1, .1, .5), ln=(.35, .2, -1),
             wr=(-58, -14), wl=(-64, -20), tp=(-14,), hd=(12, -44))
LSTAB = dict(hips=(0, -1.35, -1.05), root=(14, -28, 0), waist=(12, -22, 0), neck=(-20, 44, 0),
             rh=(2.10, 6.00, .45), ra=(-.1, -.2, -1), rp=(1, .1, .5), rn=(-.35, .15, -1),
             lh=(-.55, 6.10, -3.55), la=(.06, -.10, -1), lp=(-1, -.5, 0), ln=(.04, -.14, -1),
             wr=(-62, -22), wl=(-52, -8), tp=(-14,), hd=(14, -46))


def needle_pair(name="attack_needle", cross=.62, gap=.42, total=2.2):
    """Arms cross and glint, the right needle, a beat, the left. Late: the crossed arms are simply held."""
    m = begin(name, total)
    c = .30
    m.pose(c, CROSS, "snap")
    m.k(c - .1, "out", fr=(-14, 0, 6), fl=(-14, 0, -6))
    # nothing moves but the head, which tips
    m.pose(cross, CROSS, "linear", hips=(0, -.92, .34), neck=(0, -6, 17))
    m.step("r", .08, .30, .45, .85, -30, .25)
    h1 = cross + .083
    h2 = h1 + gap
    m.step("l", cross - .03, h1 - .01, -.35, -2.05, 8, .2)
    m.move(cross, h1, 0, -1.6)
    m.pose(h1, RSTAB, "strike")
    m.pose(h1 + .16, RSTAB, "out", hips=(0, -1.28, -.98))
    # the other shoulder loads while the first needle is still out
    m.k(h2 - .083, "inout", lh=(-2.20, 6.25, 1.05), rh=(.95, 6.05, -3.20), waist=(8, 30, 0), root=(10, 32, 0), ln=(.45, .3, -1))
    m.step("r", h2 - .10, h2 - .01, .55, -.75, -38, .2)
    m.move(h2 - .09, h2, 0, -1.1)
    m.pose(h2, LSTAB, "strike")
    m.pose(h2 + .38, LSTAB, "out", hips=(0, -1.45, -1.10), neck=(-12, 36, 14))
    m.heel("l", (h2 - .1, 0), (h2, 14), (h2 + .4, 14), (h2 + .6, 0))
    m.back(total, "inout")
    home(m, h2 + .42, total - .04, 0, -2.7, "r")
    m.mark("release", cross).mark("hit1", h1).mark("hit2", h2).mark("glint1", c).mark("trail_on", cross).mark("trail_off", h2 + .08).mark("recover", h2 + .25)
    return m


FLASH = dict(hips=(0, -.35, .10), root=(0, 0, 0), waist=(-7, 0, 0), neck=(14, 0, 0),
             rh=(2.45, 4.30, .35), ra=(.35, -1, .2), rp=(.7, .2, 1), rn=(.55, -.8, .15),
             lh=(-2.45, 4.30, .35), la=(-.35, -1, .2), lp=(-.7, .2, 1), ln=(-.55, -.8, .15),
             wr=(10, 46), wl=(10, 46), tp=(10,), hd=(22, 4), fr=(14, 0, -8), fl=(14, 0, -8))


def blink():
    """The wing eyes flash and ring, he is gone, he stands behind you with the needle already drawn back."""
    m = begin("attack_blink", 2.5)
    m.pose(.26, FLASH, "snap")
    m.pose(.66, FLASH, "linear", neck=(12, 0, 16), wr=(10, 50), wl=(10, 50))
    # the wings clap shut over him in the last frames before he goes
    m.k(.75, "heavy", hips=(0, -1.6, 0), wr=(-20, -70), wl=(-20, -70), hd=(-30, -30), tp=(-10,), waist=(22, 0, 0), neck=(20, 0, 0))
    vanish, appear = .75, .78
    m.move(vanish, appear, 0, -14.0)
    for side in "rl":
        x, z, yaw = STAND[side]
        m.step(side, vanish, appear, x + (.45 if side == "r" else -.4), z + (.7 if side == "r" else -.6) - 14.0, yaw, 0)
    low = dict(hips=(0, -1.85, .25), root=(20, -34, 0), waist=(12, -30, 0), neck=(-20, 58, 0),
               rh=(2.75, 5.20, 1.05), ra=(.5, -.2, -.7), rp=(.6, .1, .8), rn=(.85, .12, .5),
               lh=(-.40, 4.40, -1.95), la=(.45, -.5, -1), lp=(-1, -.2, .3), ln=(.75, -.35, -.55),
               wr=(-50, -10), wl=(0, 6), tp=(-12,), hd=(20, -36))
    m.pose(.84, low, "snap")
    m.pose(1.34, low, "linear", hips=(0, -2.0, .35), neck=(-20, 58, 15), rh=(2.85, 5.35, 1.25))
    h = 1.43
    m.step("l", 1.30, h - .01, -.45, -16.45, 8, .2)
    m.move(1.35, h, 0, -1.2)
    cut = dict(hips=(0, -1.55, -.80), root=(14, 30, 0), waist=(10, 34, 0), neck=(-16, -52, 0),
               rh=(.10, 5.70, -3.50), ra=(-.3, -.05, -.95), rb=(0, 0, 1), rp=(1, -.4, .1), rn=(-.2, -.08, -1),
               lh=(-2.45, 5.2, .9), la=(-.3, -.5, .8), lp=(-.6, -.3, 1), ln=(-.3, -.4, .87),
               wr=(-64, -18), wl=(-56, -10), hd=(10, -48))
    m.pose(h, cut, "strike")
    m.k(h - .04, "linear", rn=(.75, -.02, -.65))
    m.pose(h + .06, cut, "out", rh=(-1.25, 5.3, -2.55), rn=(-.95, -.12, -.3), waist=(10, 44, 0))
    m.pose(2.00, cut, "linear", rh=(-1.35, 5.2, -2.45), rn=(-.96, -.14, -.24), waist=(10, 46, 0), neck=(-12, -58, 12), hips=(0, -1.65, -.85))
    m.back(2.5, "inout")
    home(m, 2.05, 2.46, 0, -15.2, "r")
    m.mark("release", vanish).mark("flash1", .26).mark("vanish1", vanish).mark("appear1", appear).mark("hit1", h).mark("trail_on", h - .1).mark("trail_off", h + .1).mark("recover", 1.65)
    return m


LIFT = dict(hips=(0, -.75, 0), root=(2, -34, -5), waist=(0, -22, -9), neck=(4, 50, 8),
            rh=(1.95, 4.15, .80), ra=(.1, -1, .35), rp=(1, 0, .4), rn=(.55, -.45, .7),
            lh=(-.85, 5.60, -1.80), la=(.2, -.6, -1), lp=(-1, -.4, 0), ln=(.1, -.25, -1),
            wr=(-10, 62), wl=(-40, -30), tp=(-6,), hd=(16, -20))


def wing_cut():
    """One wing goes up and stays. He turns once on the spot with everything held out flat: jump."""
    m = begin("attack_wingcut", 2.35)
    m.pose(.34, LIFT, "snap")
    w = .76
    m.pose(w, LIFT, "linear", wr=(-12, 68), root=(3, -52, -6), waist=(0, -30, -10), neck=(4, 74, 14), hips=(0, -1.0, .05))
    # low: the needles go round at the height of your shins
    flat = dict(hips=(0, -2.45, .15), root=(22, -10, -5), waist=(22, 0, -6), neck=(-34, 8, 4),
                rh=(3.55, 2.55, -.85), ra=(1, -.35, -.2), rb=(0, 1, 0), rp=(.4, .6, .7), rn=(1, -.20, -.2),
                lh=(-3.25, 2.70, .15), la=(-1, -.35, .2), lb=(0, 1, 0), lp=(-.4, .6, .7), ln=(-1, -.19, .2),
                wr=(-6, -4), wl=(-6, -6), tp=(-14,), hd=(30, -10))
    m.pose(w + .05, flat, "strike")
    h = w + .10
    m.k(w, "linear", turn=0)
    m.k(h, "in", turn=170)
    m.k(h + .10, "out", turn=360)
    m.pose(h + .10, flat, "linear", hips=(0, -2.55, .15))
    # the left foot is the pivot, the right one is carried round and put down
    x, z, yaw = STAND["l"]
    m.step("l", w - .02, h + .10, x, z, yaw + 360, .12)
    x, z, yaw = STAND["r"]
    m.step("r", w - .02, h + .12, x + .25, z + .3, yaw + 360, 1.1)
    end = dict(flat, rp=(1, 0, .4), lp=(-1, -.3, .2), hips=(0, -1.55, .1), root=(14, 22, -8), waist=(10, 26, -8), neck=(-10, -40, 6),
               rh=(2.10, 3.90, 1.55), ra=(.3, -.6, .75), rn=(.45, -.25, .86), lh=(-.70, 4.60, -2.10), la=(.3, -.4, -.9), ln=(.55, -.35, -.75),
               wr=(-44, -52), wl=(-20, -30), hd=(-4, -46))
    m.pose(h + .34, end, "out", turn=(360,))
    m.pose(1.68, end, "linear", turn=(360,), neck=(-8, -44, 16))
    m.back(2.35, "inout", turn=(360,))
    home(m, 1.74, 2.3, 0, 0, "r")
    for s in "rl":
        m.steps[s] = [(a, b, (to[0], to[1], to[2] + (360 if a > F(1.7) else 0)), high) for a, b, to, high in m.steps[s]]
    m.mark("release", w).mark("hit1", h).mark("hum1", .34).mark("trail_on", w).mark("trail_off", h + .14).mark("recover", 1.3)
    return m


CROUCH = dict(hips=(0, -2.50, .50), root=(30, 0, 0), waist=(24, 0, 0), neck=(-48, 0, 0),
              rh=(2.45, 2.20, -1.20), ra=(.15, -.7, -.7), rp=(1, .4, .4), rn=(.45, -.12, .88),
              lh=(-2.30, 2.20, -1.40), la=(-.15, -.7, -.7), lp=(-1, .4, .4), ln=(-.45, -.12, .88),
              wr=(-44, 34), wl=(-44, 34), tp=(14,), hd=(34, -52))


def pounce():
    """He folds down to the ground and looks up, orange, holds far too long, and comes down on you needles first."""
    m = begin("attack_pounce", 2.9)
    m.pose(.36, CROUCH, "out")
    m.step("r", .10, .34, .65, .60, -26, .2)
    m.step("l", .18, .40, -.60, -.70, 20, .2)
    m.heel("r", (.2, 0), (.36, 22))
    off = .86
    m.pose(off - .05, CROUCH, "linear", hips=(0, -2.68, .62), neck=(-50, 0, 14))
    up = dict(hips=(0, 3.10, -.60), root=(30, 0, 0), waist=(2, 0, 0), neck=(-30, 0, 0),
              rh=(2.05, 9.90, -1.10), ra=(.1, .35, -1), rp=(1, -.4, .4), rn=(.2, .55, -.8),
              lh=(-2.05, 9.90, -1.10), la=(-.1, .35, -1), lp=(-1, -.4, .4), ln=(-.2, .55, -.8),
              wr=(-30, 40), wl=(-30, 40), tp=(10,), hd=(34, -46))
    m.pose(off + .24, up, "out")
    land = 1.50
    m.pose(land - .09, up, "linear", hips=(0, 2.80, -.75), rh=(2.20, 9.6, -.5), lh=(-2.20, 9.6, -.5), rn=(.2, .8, -.55), ln=(-.2, .8, -.55))
    down = dict(hips=(0, -2.05, -.55), root=(30, 0, 0), waist=(24, 0, 0), neck=(-44, 0, 0),
                rh=(.95, 2.55, -2.60), ra=(-.05, -.6, -.8), rp=(1, .5, .2), rn=(-.05, -.55, -.83),
                lh=(-.95, 2.55, -2.60), la=(.05, -.6, -.8), lp=(-1, .5, .2), ln=(.05, -.55, -.83),
                wr=(-20, 16), wl=(-20, 16), tp=(-12,), hd=(-4, -10))
    m.pose(land, down, "strike")
    for side, x, z, yaw, high in (("r", .55, .50, -26, 3.6), ("l", -.55, -1.00, 16, 4.1)):
        m.step(side, off, land - (.03 if side == "r" else .06), x, z - 12.0, yaw, high)
    m.move(off, land - .05, 0, -12.0)
    m.pose(land + .10, down, "out", hips=(0, -2.30, -.60), wr=(-34, -4), wl=(-34, -4))
    m.pose(2.24, down, "linear", hips=(0, -2.22, -.60), neck=(-38, 0, 16))
    m.back(2.9, "inout")
    home(m, 2.3, 2.82, 0, -12.0, "l")
    m.heel("r", (.5, 22), (off, 40), (land, 0))
    m.mark("release", off).mark("flash1", .36).mark("hit1", land).mark("trail_on", off + .3).mark("trail_off", land + .06).mark("recover", 1.85)
    return m


FOLD = dict(hips=(0, -.90, 0), root=(8, 0, 0), waist=(14, 0, 0), neck=(30, 0, 0),
            rh=(-.55, 5.75, -1.25), ra=(-.8, .5, 0), rb=(0, 0, -1), rp=(1, -.6, 0), rn=(-.65, -.75, -.1),
            lh=(.55, 5.35, -1.40), la=(.8, .5, 0), lb=(0, 0, -1), lp=(-1, -.6, 0), ln=(.85, -.45, -.3),
            wr=(96, -34), wl=(90, -38), tp=(26,), hd=(18, 44))
BURST = dict(hips=(0, -.20, 0), root=(-8, 0, 0), waist=(-14, 0, 0), neck=(-14, 0, 0),
             rh=(3.45, 6.35, .10), ra=(1, .1, 0), rb=(0, 0, 1), rp=(0, -1, .4), rn=(1, -.35, 0),
             lh=(-3.45, 6.35, .10), la=(-1, .1, 0), lb=(0, 0, 1), lp=(0, -1, .4), ln=(-1, -.35, 0),
             wr=(16, 14), wl=(16, 14), tp=(0,), hd=(40, 4), fr=(20, 0, -12), fl=(20, 0, -12))


def veil():
    """He wraps himself in the wings like a man in a coat and shudders, then throws them open: a ring of dust."""
    m = begin("attack_veil", 2.8)
    m.pose(.42, FOLD, "inout")
    m.pose(.88, FOLD, "linear", hips=(0, -1.25, 0), neck=(36, 0, 0))
    m.k(.34, "linear", jit=0)
    m.k(.86, "in", jit=1.6)
    m.k(.90, "linear", jit=0)
    h = .98
    m.step("r", h - .08, h - .01, .70, .30, -30, .2)
    m.step("l", h - .08, h - .01, -.65, -.30, 28, .2)
    m.pose(h, BURST, "strike")
    m.pose(h + .10, BURST, "out", wr=(22, 26), wl=(22, 26), waist=(-18, 0, 0))
    m.pose(1.70, BURST, "linear", wr=(10, 6), wl=(10, 6), neck=(-10, 0, 15))
    m.back(2.8, "inout")
    home(m, 2.1, 2.7, 0, 0, "r")
    m.mark("release", h - .08).mark("hiss1", .42).mark("hit1", h).mark("recover", 1.55)
    return m


POINT = dict(hips=(0, -.15, .10), root=(-2, 26, 0), waist=(-4, 16, 0), neck=(10, -38, 9),
             rh=(.95, 7.30, -3.50), ra=(0, -.06, -1), rp=(1, -.7, 0), rn=(0, -.05, -1),
             lh=(-1.20, 5.05, 1.00), la=(.1, -.6, .8), lp=(-1, 0, -.2), ln=(-.2, -.6, .75),
             wr=(-40, -26), wl=(-40, -26), hd=(2, -20))


def challenge():
    """He points. Then five blows for that one alone, none on the beat of the one before."""
    m = begin("attack_challenge", 4.6)
    m.pose(.30, POINT, "snap")
    m.step("l", .12, .34, -.05, -.90, 4, .2)
    m.pose(.92, POINT, "linear", neck=(10, -38, 24))
    z = [0.0]

    def lunge(h, step, side, dz):
        z[0] += dz
        foot = "l" if side == "Right" else "r"
        x, fz, yaw = STAND[foot]
        m.step(foot, h - .12, h - .01, x + (-.35 if foot == "l" else .35), fz + z[0] + (-.6 if foot == "l" else -.1), yaw, .22)
        m.move(h - .09, h, 0, dz)

    def settle(h, pose, wait):
        m.pose(h + .06, pose, "out")
        m.pose(h + wait, pose, "linear")

    # 1: right stab straight from the pointing arm, drawn back first
    h1 = 1.20
    m.pose(1.08, CROSS, "inout", rh=(2.55, 6.3, .95), ra=(0, -.1, -1), rn=(.1, .05, -1), rp=(1, -.2, .6), lh=(-1.3, 6.2, -1.9),
           la=(.2, .2, -1), ln=(.6, .3, -.74), root=(6, -30, 0), waist=(4, -26, 0), neck=(-4, 50, 0))
    lunge(h1, 1, "Right", -1.8)
    m.pose(h1, RSTAB, "strike")
    # 2: left, fast
    h2 = 1.56
    settle(h1, RSTAB, .14)
    m.k(h2 - .083, "inout", lh=(-2.40, 6.3, 1.0), ln=(.4, .25, -.9), waist=(8, 30, 0))
    lunge(h2, 2, "Left", -1.2)
    m.pose(h2, LSTAB, "strike")
    # 3: right, from high, after a wait
    h3 = 2.24
    settle(h2, LSTAB, .14)
    high = dict(hips=(0, -.55, .1), root=(-8, -24, 0), waist=(-12, -20, 0), neck=(4, 40, 10), rh=(1.55, 9.60, .35), ra=(0, .5, -.3),
                rp=(1, .3, .4), rn=(-.1, .6, .8), lh=(-1.4, 5.9, -1.9), la=(.2, 0, -1), lp=(-1, -.4, 0), ln=(-.3, -.2, -.93), wr=(-30, 20), wl=(-30, 20))
    m.pose(h3 - .20, high, "out")
    m.pose(h3 - .083, high, "linear", rh=(1.6, 9.75, .65))
    chop = dict(hips=(0, -1.75, -.8), root=(24, 18, 0), waist=(20, 18, 0), neck=(-32, -30, 0), rh=(.45, 4.20, -3.35), ra=(-.05, -.5, -.85),
                rp=(1, .2, .2), rn=(-.06, -.48, -.87), lh=(-2.6, 5.2, .9), la=(-.3, -.5, .8), lp=(-1, .2, .5), ln=(-.6, -.2, .77), wr=(-64, -8), wl=(-64, -8))
    lunge(h3, 3, "Right", -1.3)
    m.pose(h3, chop, "strike")
    # 4: left across, low
    h4 = 2.58
    settle(h3, chop, .12)
    side = dict(hips=(0, -1.5, -.3), root=(14, 34, 0), waist=(10, 34, 0), neck=(-18, -60, 0), lh=(-3.25, 5.0, -.2), la=(-1, -.1, -.3),
                lp=(-.3, -.6, .8), ln=(-.95, -.08, .3), rh=(1.2, 5.4, -1.9), ra=(-.3, -.2, -1), rn=(-.8, -.2, -.55))
    m.pose(h4 - .083, side, "inout")
    lunge(h4, 4, "Left", -.9)
    through_ = dict(side, root=(14, -30, 0), waist=(10, -34, 0), neck=(-18, 56, 0), lh=(.15, 5.6, -3.35), la=(.55, -.1, -.85), lp=(-1, -.5, 0),
                    ln=(.75, -.1, -.66), rh=(2.5, 5.0, .9), ra=(.3, -.5, .8), rn=(.5, -.3, .8))
    m.pose(h4, through_, "strike")
    # 5: both, after the longest wait of all
    h5 = 3.32
    m.pose(h4 + .08, through_, "out", lh=(1.0, 5.5, -2.7), ln=(.95, -.12, -.25))
    draw = dict(CROSS, hips=(0, -1.6, .55), root=(14, 0, 0), waist=(12, 0, 0), neck=(-20, 0, 18), rh=(2.55, 6.6, .9), ra=(0, .1, -1), rb=(0, 0, 1),
                rp=(1, 0, .5), rn=(-.15, .1, -1), lh=(-2.55, 6.6, .9), la=(0, .1, -1), lb=(0, 0, 1), lp=(-1, 0, .5), ln=(.15, .1, -1), wr=(-30, 36), wl=(-30, 36))
    m.pose(h5 - .34, draw, "inout")
    m.pose(h5 - .083, draw, "linear", hips=(0, -1.75, .65))
    both = dict(RSTAB, hips=(0, -1.55, -1.3), root=(22, 0, 0), waist=(16, 0, 0), neck=(-30, 0, 0), rh=(.80, 5.7, -3.65), rn=(-.14, -.1, -1),
                lh=(-.80, 5.7, -3.65), la=(.05, -.1, -1), lp=(-1, -.5, 0), ln=(.14, -.1, -1), wr=(-66, -24), wl=(-66, -24))
    lunge(h5, 5, "Right", -2.0)
    m.pose(h5, both, "strike")
    m.pose(h5 + .10, both, "out", hips=(0, -1.70, -1.38))
    m.pose(4.00, both, "linear", hips=(0, -1.75, -1.38), neck=(-26, 0, 15))
    m.back(4.6, "inout")
    home(m, 4.05, 4.55, 0, z[0], "r")
    m.mark("release", .92 + .2).mark("point1", .30)
    for i, h in enumerate((h1, h2, h3, h4, h5)):
        m.mark(f"hit{i + 1}", h)
    m.mark("trail_on", 1.1).mark("trail_off", h5 + .1).mark("recover", h5 + .28)
    return m


def needle_feint():
    """Begins as the wing cut. The wing drops, nothing happens, he tips his head, and the left needle is in you."""
    m = begin("attack_feint", 2.4)
    m.pose(.34, LIFT, "snap")
    m.pose(.60, LIFT, "linear", wr=(-12, 66))
    drop = dict(hips=(0, -.55, .1), root=(2, -26, 0), waist=(0, -14, 0), neck=(6, 34, 20), rh=(2.0, 4.4, .2), rn=(.25, -.55, -.8),
                lh=(-2.05, 6.0, .85), la=(.1, -.2, -1), lp=(-1, .1, .6), ln=(.25, .05, -.97), wr=(-40, -30), wl=(-40, -20), tp=(0,), hd=(-6, -20))
    m.pose(.82, drop, "out")
    h = 1.30
    m.pose(h - .083, drop, "linear", lh=(-2.20, 6.15, 1.10), hips=(0, -.85, .3), neck=(4, 34, 24))
    m.step("r", h - .12, h - .01, .55, -1.70, -36, .25)
    m.move(h - .09, h, 0, -2.6)
    m.step("l", h, h + .14, -.30, -2.30, 8, .2)
    m.pose(h, LSTAB, "strike")
    m.pose(h + .10, LSTAB, "out", hips=(0, -1.45, -1.12))
    m.pose(1.82, LSTAB, "linear", neck=(-12, 36, 16))
    m.back(2.4, "inout")
    home(m, 1.86, 2.36, 0, -2.6, "l")
    m.mark("release", h - .083).mark("hum1", .34).mark("hit1", h).mark("trail_on", h - .1).mark("trail_off", h + .08).mark("recover", 1.55)
    return m


# ---------------------------------------------------------------- everything else

def notice():
    """He does not look round. The head comes first, long before anything else, tips, and he draws himself up."""
    start = dict(neck=(34, -52, 0), waist=(22, -8, 0), root=(10, -9, 0), hips=(0, -1.15, .1), wr=(-30, -70), wl=(-40, -56), rn=(.15, -.9, -.4), ln=(-.1, -.9, -.4))
    m = begin("up", 1.9, start=start)
    m.pose(.30, start, "linear")
    m.k(.37, "snap", neck=(8, 30, 0))
    m.k(.86, "linear", neck=(8, 30, 0))
    m.k(.95, "snap", neck=(6, 24, 24))
    m.k(1.34, "inout", hips=(0, -.02, 0), waist=(-5, 4, 0), root=(-2, -9, 0), rn=(.6, -.5, -.6), ln=(-.5, -.55, -.65),
        rh=(2.55, 4.7, -.6), lh=(-2.3, 4.8, -.7), wr=(-20, -20), wl=(-30, -12), neck=(12, 14, 8))
    m.k(1.50, "linear", wr=(-20, -18), wl=(-30, -10), hips=(0, -.02, 0))
    m.pose(1.9, STILL, "inout")
    m.mark("notice1", .37)
    return m


def flinch(name, way, heavy=False):
    """way: where he is pushed, x and z. Small: he does not give ground, but the whole of him is thrown open."""
    dx, dz = way
    k = 2.2
    m = begin(name, .8 if heavy else .35)
    if not heavy:
        # peak on frame 5, not 2: the hips read three frames ahead and would jump on the first frame
        jolt = dict(hips=(.45 * dx, -.70, .50 * dz), root=(2 - 12 * dz, -9 - 18 * dx, -11 * dx), waist=(1 - 22 * dz, 4 - 16 * dx, -16 * dx),
                    neck=(9 - 34 * dz, 7 - 24 * dx, -5 + 18 * dz - 18 * dx), rh=R.add(STILL["rh"], (.30 + .08 * max(dx, 0), .18, .20 * dz)),
                    lh=R.add(STILL["lh"], (-.30 if dx >= 0 else -.05, .18 if dx >= 0 else 0, .20 * dz)), fr=(34 * dz, 0, 22 * dx), fl=(34 * dz, 0, 22 * dx),
                    wr=plus(STILL["wr"], (10, 48)), wl=plus(STILL["wl"], (10, 48)), tp=(16,), hd=(-10, 8))
        m.k(5 / FPS, "out", **jolt)
        m.k(9 / FPS, "linear", **{**jolt, "wr": plus(STILL["wr"], (8, 40)), "wl": plus(STILL["wl"], (8, 40))})
        # the head comes back past its place and he settles
        m.k(15 / FPS, "inout", neck=(9 + 10 * dz, 7 + 8 * dx, -5 - 6 * dz + 6 * dx), waist=(1 + 7 * dz, 4 + 5 * dx, 5 * dx),
            wr=plus(STILL["wr"], (-4, -6)), wl=plus(STILL["wl"], (-4, -6)))
    else:
        m.k(4 / FPS, "snap",
            hips=(.18 * dx * k, -.22 - .12 * k, .18 * dz * k), waist=(1 - 8 * dz * k, 4 - 7 * dx * k, -5 * dx * k),
            neck=(9 - 12 * dz * k, 7 - 10 * dx * k, -5 - 9 * dx * k), rh=R.add(STILL["rh"], (.12 * dx * k, .14 * k, .16 * dz * k)),
            lh=R.add(STILL["lh"], (.12 * dx * k, .14 * k, .16 * dz * k)), fr=(14 * dz * k, 0, 8 * dx * k), fl=(14 * dz * k, 0, 8 * dx * k),
            wr=plus(STILL["wr"], (6 * k, 8 * k)), wl=plus(STILL["wl"], (6 * k, 8 * k)))
    if heavy:
        m.k(5 / FPS, "snap", root=(2 - 16 * dz, -9 - 18 * dx, -8 * dx), waist=(1 - 24 * dz, 4 - 20 * dx, -10 * dx), neck=(9 - 30 * dz, 7 - 18 * dx, -5 - 14 * dx),
            rh=(3.0, 5.2, .3), lh=(-2.9, 5.3, .2), rn=(.8, -.35, .5), ln=(-.8, -.35, .5), wr=(8, 22), wl=(8, 22), tp=(12,))
        m.k(.36, "out", hips=(.45 * dx, -.95, .55 * dz), root=(2 - 8 * dz, -9 - 14 * dx, -4 * dx), waist=(14, 4 - 14 * dx, -8 * dx), neck=(22, 7 - 8 * dx, 14),
            rh=(2.7, 3.7, -.2), lh=(-2.3, 3.8, -.5), wr=(-24, -20), wl=(-30, -18))
        m.step("r" if dz > 0 or dx > 0 else "l", .05, .30, STAND["r" if dz > 0 or dx > 0 else "l"][0] + .7 * dx, STAND["r" if dz > 0 or dx > 0 else "l"][1] + .9 * dz,
               STAND["r" if dz > 0 or dx > 0 else "l"][2], .3)
        m.step("r" if dz > 0 or dx > 0 else "l", .52, .76, *STAND["r" if dz > 0 or dx > 0 else "l"], .25)
    m.back(m.n / FPS, "inout")
    return m


KNEEL = dict(hips=(.10, -2.60, .35), root=(20, -8, 6), waist=(34, -8, 8), neck=(40, 16, -18),
             rh=(2.70, 1.05, -.55), ra=(.3, -1, -.2), rp=(1, .3, .6), rn=(.62, -.12, -.77),
             lh=(-.90, 1.60, -2.50), la=(.1, -1, -.2), lp=(-1, .4, .3), ln=(.55, -.10, -.83),
             wr=(62, -26), wl=(48, -30), tp=(-18,), hd=(-10, 16), fr=(-46, 0, 10), fl=(-58, 0, 14))


def kneeling(m, at, ease):
    """The left foot planted ahead, the right knee on the ground."""
    m.pose(at, KNEEL, ease)
    m.step("r", 0.02, at, .30, 2.10, -14, .25)
    m.step("l", 0.05, at, -.20, -.95, 10, .2)
    m.heel("r", (0, 0), (at, 58))


def kneel():
    m = begin("kneel", 4.5)
    kneeling(m, .34, "in")
    m.pose(.50, KNEEL, "out", hips=(.10, -2.78, .35), neck=(52, 16, -20))
    for i in range(1, 12):
        t = .5 + i * .36
        m.k(t, "inout", waist=(34 - 7 * (i % 2), -8, 8), neck=(40 - 9 * (i % 2), 16, -18), hips=(.10, -2.66 + .12 * (i % 2), .35),
            wr=(62, -26 + 4 * (i % 2)), wl=(48, -30 + 4 * (i % 2)))
    m.mark("fall1", .34)
    return m


def down_on_knee(name, seconds, phase=1, loop=False, start=None):
    """A clip that begins on the knee."""
    m = begin(name, seconds, phase, start={**KNEEL, **(start or {})})
    m.loop = loop
    m.start = {"r": (.30, 2.10, -14), "l": (-.20, -.95, 10)}
    m.heel("r", (0, 58))
    return m


def rise():
    m = down_on_knee("rise", 1.0)
    m.pose(.22, KNEEL, "linear", neck=(-14, 0, 0))
    m.k(.62, "inout", hips=(0, -1.0, .1), root=(8, -10, 0), waist=(8, 4, 0), neck=(-6, 6, 14), rh=(2.3, 4.0, -.5), lh=(-2.0, 4.2, -.6))
    m.pose(1.0, STILL, "inout")
    m.heel("r", (.2, 58), (.6, 0))
    m.step("l", .35, .60, *STAND["l"][:2], STAND["l"][2], .2)
    m.step("r", .55, .92, *STAND["r"][:2], STAND["r"][2], .4)
    return m


def victim():
    """The finisher holds him: on his knee, thrown back, arms hanging, still trying to lift his head."""
    pose = dict(KNEEL, waist=(-14, -6, 6), neck=(-30, 8, -16), root=(-4, -8, 4), rh=(2.45, 2.60, .25), ra=(.1, -1, .1),
                lh=(-2.35, 2.75, .15), la=(-.1, -1, .1), rn=(.7, -.4, .55), ln=(-.7, -.4, .55), wr=(-40, -46), wl=(-46, -42), tp=(8,))
    m = down_on_knee("pinned", 1.0, loop=True, start=pose)
    for i, t in enumerate((0, .17, .34, .5, .67, .84, 1.0)):
        a = math.sin(math.tau * t)
        m.k(t, "linear", waist=(-14 + 3 * a, -6 + 2 * a, 6), neck=(-30 + 9 * a, 8, -16), rh=(2.45, 2.60 + .08 * a, .25), hips=(.10, -2.55 + .05 * a, .25))
    return m


def wing_loss():
    """Phase 2: he reaches back over his own shoulders, takes hold, and tears them off."""
    m = begin("roar2", 3.4, 2)
    m.pose(.50, FLASH, "out", neck=(-20, 0, 0), waist=(-16, 0, 0), wr=(0, 40), wl=(0, 40))
    reach = dict(hips=(0, -1.5, .1), root=(20, 0, 0), waist=(20, 0, 0), neck=(34, 0, 0), rh=(1.35, 8.35, 1.25), ra=(-.2, -.1, 1), rb=(0, 1, 0),
                 rp=(1, .7, -.3), rn=(.5, -.75, .45), lh=(-1.35, 8.35, 1.25), la=(.2, -.1, 1), lb=(0, 1, 0), lp=(-1, .7, -.3), ln=(-.5, -.75, .45),
                 wr=(-10, 24), wl=(-10, 24), hd=(14, -4))
    m.pose(1.20, reach, "inout")
    m.pose(1.62, reach, "linear", hips=(0, -1.8, .1), neck=(44, 0, 0), waist=(26, 0, 0))
    m.k(.9, "linear", jit=0)
    m.k(1.6, "in", jit=1.4)
    m.k(1.70, "linear", jit=0)
    torn = 1.72
    ripped = dict(hips=(0, -1.0, -.3), root=(26, 0, 0), waist=(22, 0, 0), neck=(-34, 0, 0), rh=(3.55, 5.2, -1.3), ra=(1, -.3, -.5), rp=(.3, .2, 1),
                  rn=(.9, -.3, -.3), lh=(-3.55, 5.2, -1.3), la=(-1, -.3, -.5), lp=(-.3, .2, 1), ln=(-.9, -.3, -.3), wr=(30, -30), wl=(30, -30), hd=(-30, 20))
    m.pose(torn, ripped, "strike")
    m.step("r", torn - .08, torn, .65, .65, -30, .2)
    m.step("l", torn - .08, torn, -.60, -.85, 18, .2)
    m.pose(torn + .10, ripped, "out", hips=(0, -1.35, -.35))
    m.pose(2.55, ripped, "linear", hips=(0, -1.45, -.35), neck=(-30, 0, 18))
    m.pose(3.4, LOW, "inout")
    m.step("r", 2.7, 3.1, *LOW_FEET["r"], .3)
    m.step("l", 2.95, 3.35, *LOW_FEET["l"], .3)
    m.mark("tear1", torn).mark("roar1", .50)
    return m


LOW = dict(STILL, hips=(0, -1.55, -.20), root=(22, -14, 0), waist=(18, -8, 0), neck=(-36, 20, -6),
           rh=(2.85, 3.60, -.35), ra=(.35, -.8, -.5), rp=(.9, .6, .4), rn=(.6, -.2, -.77),
           lh=(-1.45, 4.05, -2.05), la=(.1, -.5, -.9), lp=(-1, .3, .2), ln=(.1, -.3, -.95), wr=(-42, -52), wl=(-42, -52), hd=(-6, -20))
LOW_FEET = {"r": (.45, 1.00, -30), "l": (-.35, -1.15, 14)}


def on_foot(m):
    m.start = {s: LOW_FEET[s] for s in "rl"}
    m.heel("r", (0, 16))
    return m


def idle_low():
    return on_foot(idle("idle2", 2.2, base=LOW, phase=2, low=True))


def walk_low():
    m = gait("walk2", .72, (0, -1), 9.0, .52, .60, -.05, base=LOW, phase=2, lean=0)
    m.pole = (0, 1, -.5)
    return m


UPRIGHT = dict(STILL, hips=(0, -.45, 0), root=(-3, 0, 0), waist=(-5, 0, 0), neck=(8, 0, 0),
               rh=(3.70, 5.75, -.85), ra=(.85, -.45, -.3), rp=(.2, -1, .5), rn=(.75, -.62, -.25),
               lh=(-3.70, 5.75, -.85), la=(-.85, -.45, -.3), lp=(-.2, -1, .5), ln=(-.75, -.62, -.25),
               wr=(-26, -16), wl=(-30, -12), hd=(2, -8), fr=(-10, 0, 8), fl=(-22, 0, 8))


def protect():
    """Last 15%: upright in front of his mother, arms out, everything he has made wide. It does not look for you to
    be fair."""
    m = idle("guard", 2.6, base=UPRIGHT, phase=2)
    m.start = {"r": (.75, .40, -30), "l": (-.70, -.35, 26)}
    for f in range(0, m.n + 1, 3):
        a = math.sin(math.tau * f / m.n * 2)
        m.k(f / FPS, "linear", neck=(8 - 2 * a, 0, 0), waist=(-5 - 2.5 * a, 0, 0), rh=(3.70, 5.75 + .14 * a, -.85), lh=(-3.70, 5.75 + .14 * a, -.85))
    return m


def protect_back():
    """Backing up to her without taking his eyes off you."""
    return gait("walk_back_guard", 1.1, (0, 1), 3.5, .66, .35, -.20, base=UPRIGHT, phase=2)


def death(name, seconds):
    """He drops to one knee, holds a hand out towards her, does not reach, and folds forward."""
    full = seconds > 2
    m = begin(name, seconds, 2)
    if full:
        sag = dict(KNEEL, hips=(.10, -2.55, .25), root=(10, -8, 4), rh=(1.85, 2.30, -1.35), ra=(0, -1, -.1), rn=(.5, -.5, -.7), waist=(14, -6, 6), neck=(-10, 30, -12), lh=(-2.6, 5.2, -1.8), la=(-.3, -.1, -1), ln=(-.3, -.75, -.6))
        m.pose(.55, sag, "in")
        kneeling(m, .55, "in")
        m.pose(.55, sag, "in")
        # one hand out to her
        m.pose(1.9, sag, "inout", lh=(-2.5, 6.4, -2.9), la=(-.2, .1, -1), ln=(-.25, -.92, -.3), neck=(-14, 42, -8), waist=(6, 14, 4))
        m.pose(2.5, sag, "linear", lh=(-2.45, 6.2, -2.85), la=(-.2, 0, -1), neck=(-6, 40, -14), waist=(10, 12, 6))
        t0 = 2.55
    else:
        kneeling(m, .30, "in")
        t0 = .34
    end = t0 + (.55 if not full else 1.0)
    flat = dict(KNEEL, hips=(.1, -3.90, -.30), root=(62, -8, 8), waist=(30, -6, 8), neck=(20, 30, -20), rh=(2.55, .75, -2.3), ra=(.2, -.2, -1),
                rp=(1, .5, .3), rn=(.6, -.05, -.8), lh=(-1.9, .70, -2.7), la=(-.1, -.2, -1), lp=(-1, .5, .3), ln=(-.45, -.05, -.89),
                wr=(-78, -10), wl=(-54, -22), tp=(-20,), hd=(-24, -30), fr=(-60, 0, 10), fl=(-66, 0, 12))
    m.pose(end, flat, "in")
    m.k(t0, "linear", lie=0)
    m.k(end, "in", lie=1)
    m.k(end + .08, "out", neck=(34, 30, -20), hips=(.1, -4.0, -.30))
    if seconds > end + .2:
        m.pose(seconds, flat, "linear", neck=(34, 30, -20), hips=(.1, -4.0, -.30))
    m.mark("fall1", end)
    return m


def all_moves():
    walk = dict(duty=.64, high=.45)
    return [
        idle("idle", 4.0),
        gait("walk", 1.2, (0, -1), 4.5, walk["duty"], walk["high"], -.22),
        gait("walk_back", 1.2, (0, 1), 3.5, .66, .40, -.24),
        gait("walk_left", .9, (-1, 0), 4.0, .64, .40, -.34),
        gait("walk_right", .9, (1, 0), 4.0, .64, .40, -.34),
        gait("run", .60, (0, -1), 24.0, .24, 1.5, -.85, run=True),
        notice(),
        needle_pair(), needle_pair("attack_needle_late", cross=1.12, gap=.30, total=2.6),
        blink(), wing_cut(), pounce(), veil(), challenge(), needle_feint(),
        flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
        flinch("stagger", (0, 1), heavy=True),
        kneel(), rise(), victim(), wing_loss(), idle_low(), walk_low(), protect(), protect_back(),
        death("death", 1.1), death("death_full", 5.0),
    ]


# ---------------------------------------------------------------- out

def store(m, frames):
    marks = dict(m.marks)
    if "stride" in m.note:
        marks["stride"] = m.note["stride"]
    every = {k for f in frames for k in f}
    return S.store(m.name, [{k: f.get(k) or CF() for k in every} for f in frames], marks)


def write(raws):
    files = S.files("dust_heir", raws)
    total = 0
    for name, text in files.items():
        text = text.replace("generated by art/mobs/animate.py from", "generated by")
        with open(os.path.join(ROOT, "src", "shared", "Data", "MobClips", name + ".luau"), "w", newline="\n") as f:
            f.write(text)
        total += len(text)
    return list(files), total


def strips(solved, rg, names):
    job = []
    for m, frames, gone in solved:
        if names and m.name not in names:
            continue
        picks = [round(i * m.n / 11) for i in range(12)]
        hits = sorted(at for k, at in m.marks.items() if k.startswith(("hit", "flash", "tear", "appear")))
        for h in hits[:7]:
            i = min(range(1, 11), key=lambda i: abs(picks[i] - h) + (1000 if picks[i] in hits else 0))
            picks[i] = h
        picks.sort()
        shots = []
        for f in picks:
            parts = rg.parts(frames[f])
            g = gone[f]
            lit = m.name == "attack_blink" and F(.2) < f < F(.75)
            struck = any(m.marks[k] == f for k in m.marks if k.startswith("hit"))
            if max(abs(c) for at in gone for c in at) > 5:
                g = (0, 0, 0)
            shots.append(dict(t=f / FPS, hit=struck, lit=lit, bare=m.phase > 1 and not (m.name == "roar2" and f < m.marks["tear1"]),
                              parts={p: [list(c.x), list(c.y), list(c.z), list(R.add(c.p, g))] for p, c in parts.items() if p != "HumanoidRootPart"}))
        far = max(abs(c) for at in gone for c in at) > 5
        job.append(dict(name=m.name, shots=shots, note=", travel taken out" if far else ""))
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    path = os.path.join(HERE, "work", "dust_heir_strips.json")
    with open(path, "w") as f:
        json.dump(job, f)
    import build
    build.blender(os.path.abspath(__file__), [build.windows(path)], keep=("mob ", "!!", "sheet "))


def render(path):
    import bpy
    import numpy as np
    from mathutils import Matrix

    import look
    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "dust_heir", "dust_heir.blend"))
    with open(path) as f:
        job = json.load(f)
    body = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
    stage.studio(False)
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    os.makedirs(REVIEW, exist_ok=True)
    glows = [n for o in body.values() for m in o.data.materials for n in m.node_tree.nodes
             if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Color"].is_linked]

    def wear(shot):
        for name, (x, y, z, p) in shot["parts"].items():
            if name in body:
                m = Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))
                body[name].matrix_world = swap @ m @ swap.inverted()
                body[name].hide_render = shot["bare"] and name.startswith("Wing")
        for n in glows:
            n.inputs["Emission Strength"].default_value = 2.5 if shot["lit"] else 0.0
        bpy.context.view_layer.update()
    for clip in job:
        pts = []
        for shot in clip["shots"]:
            wear(shot)
            pts.append(stage.corners([o for o in body.values() if not o.hide_render]))
        pts = np.concatenate(pts)
        lo, hi = pts.min(0), pts.max(0)
        box = np.array([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (0, hi[2])])
        rows = []
        for turn, title in ((90, "side"), (10, "front")):
            row = []
            for shot in clip["shots"]:
                wear(shot)
                stage.frame(box, turn, 6, 400, 360, 1.03)
                row.append(stage.titled(look.shoot(400, 360), f"{title} {shot['t']:.2f} s" + (" HIT" if shot["hit"] else "")))
            rows += [row[:6], row[6:]]
        stage.save([[stage.caption(f"{clip['name']}  (side above, front below)" + clip["note"], 400 * 6, 44)]] + rows, os.path.join("dust_heir_clips", clip["name"]))


def main(args):
    rg = rig()
    solved, raws, report = [], {}, {}
    only = [a for a in args if not a.startswith("-")]
    moves = all_moves()
    for m in moves:
        if only and ("--dry" in args or "--strips" in args) and m.name not in only:
            continue
        frames, gone = solve(m, rg)
        solved.append((m, frames, gone))
        got = measure(m, rg, frames, gone)
        report[m.name] = dict(seconds=m.n / FPS, phase=m.phase, marks={k: round(v / FPS, 3) for k, v in m.marks.items()},
                              travel=[(a / FPS, b / FPS, dx, dz) for a, b, dx, dz in m.travel], stride=m.note.get("stride"), **got)
        floor = " ".join(f"{p} {v:.2f}" for p, v in got["floor"].items())
        hits = "; ".join(f"{h['name']} {h['at']:.2f} {h['needle'][0]} reach {h['reach']:.1f} arc {h['arc'][0]:.0f}..{h['arc'][1]:.0f} tip {h['speed']:.0f}/s" for h in got["hits"])
        deep = f"  !! needle {got['deep']:.2f} {got['deep_at']}" if got["deep"] > .12 else ""
        print(f"clip {m.name}: {m.n / FPS:.2f}s slide {got['slide']:.3f} tip max {got['top']:.0f} {hits}" + (f"  !! floor {floor}" if floor else "") + deep)
        if "--dry" not in args:
            raws[m.name] = store(m, frames)
    if raws and len(raws) == len(moves):
        names, size = write(raws)
        print(f"wrote {', '.join(names)}: {size} characters")
        with open(os.path.join(HERE, "work", "dust_heir_clips.json"), "w") as f:
            json.dump(report, f, indent=1)
    if "--strips" in args:
        strips(solved, rg, only)


if __name__ == "__main__":
    if "--" in sys.argv:
        render(sys.argv[sys.argv.index("--") + 1])
    else:
        main(sys.argv[1:])
