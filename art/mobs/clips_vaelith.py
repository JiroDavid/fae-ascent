"""Vaelith's clips: a duel after Sekiro and Elden Ring, every pose drawn here. One long readable wind up, a fast cut,
a full follow through and a window.

    python3 art/mobs/clips_vaelith.py                 writes MobClips/vaelith*.luau, prints the measures and the table rows
    python3 art/mobs/clips_vaelith.py --strips [names] the same, then 12 frames of each clip from side and front

Poses are in skeleton space (art/mobs/pose_biped.py): +x his right, +y up, -z forward. Feet are written as offsets in the
WORLD from where the clip began: the body's travel is taken off again, so a planted foot cannot slide. Frames are at 60."""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "out")
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
REVIEW = os.path.join(OUT, "review", "creatures", "vaelith_clips")

import pose_biped as P  # noqa: E402
import skeleton as S  # noqa: E402
from untwist import untwist  # noqa: E402
import reach  # noqa: E402

R = P.R
CF = S.CF
FPS = 60
GRIP_AT = (1.69, 2.52, -.15)
BLADE = R.unit((.27, -.52, -.80))
TIP = R.add(GRIP_AT, R.mul(BLADE, 4.78))
BALL = .42


def rig():
    with open(os.path.join(OUT, "creatures", "vaelith", "vaelith.rig.json")) as f:
        card = json.load(f)
    with open(os.path.join(HERE, "work", "vaelith.points.json")) as f:
        points = json.load(f)
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    over = (-.2, .84, -.5)
    return P.Biped(joints, points, weapon=dict(grip=(-1.69, -.15, 2.52), point=(-.27, -.80, -.52), edge=(over[0] * -1, over[2], over[1])),
                   cloth=dict(front="Flap"), hang=("Cloak1", "Cloak2", "Cloak3"))


# ---------------------------------------------------------------- how a move is written

GUARD = dict(hips=(0, -.20, 0), root=(3, -18, 0), waist=(3, 6, 0), neck=(2, 11, 0),
             grip=(1.55, 3.45, -1.45), point=(-.22, -.18, -.96), edge=(0, .98, -.18), pole=(.8, -.3, .5),
             lh=(-1.30, 3.35, -.35), along=(.1, -1, -.25), lpole=(-.8, -.3, .6), two=(0,), turn=(0,))
STAND = {"r": (.10, .42, -30), "l": (-.04, -.62, 6)}

EASE = {"linear": lambda x: x, "in": lambda x: x ** 2, "strike": lambda x: x ** 2.4, "out": lambda x: 1 - (1 - x) ** 2,
        "heavy": lambda x: 1 - (1 - x) ** 3, "inout": lambda x: x * x * (3 - 2 * x), "snap": lambda x: x ** 4,
        "back": lambda x: 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2}
UNIT = ("point", "edge", "along", "pole", "lpole")
SHOULDER = {"grip": (.84, 5.3, 0.0), "lh": (-.84, 5.5, 0.0)}
# how many frames a part of the body runs ahead of the blade: hips first, then the chest
LEAD = {"hips": 4, "root": 4, "waist": 2, "neck": 0}


class Move:
    def __init__(self, name, seconds, phase=1, loop=False):
        self.name, self.n, self.phase, self.loop = name, round(seconds * FPS), phase, loop
        self.keys = {c: [] for c in GUARD}
        self.steps = {"r": [], "l": []}
        self.start = {s: STAND[s] for s in "rl"}
        self.heels = {"r": [], "l": []}
        self.travel = []            # (from, to, dx, dz) in frames and studs, what the server must do
        self.marks = {}
        self.planted = None         # (from, to, fade): the sword stays where it was at from
        self.drag = 1.0
        self.note = {}

    def k(self, frame, ease="inout", **channels):
        for c, v in channels.items():
            self.keys[c].append((frame, tuple(v), ease))
        return self

    def guard(self, frame, ease="inout", **changes):
        return self.k(frame, ease, **{**GUARD, **changes})

    def step(self, side, a, b, x, z, yaw, high=.45):
        self.steps[side].append((a, b, (x, z, yaw), high))
        return self

    def heel(self, side, *keys):
        self.heels[side] += keys
        return self

    def move(self, a, b, dx, dz):
        self.travel.append((a, b, dx, dz))
        return self

    def mark(self, name, frame):
        self.marks[name] = frame
        return self

    # ---- reading it

    def gone(self, f):
        x = z = 0.0
        for a, b, dx, dz in self.travel:
            u = min(max((f - a) / max(b - a, 1), 0), 1)
            x, z = x + dx * u, z + dz * u
        return (x, 0.0, z)

    def value(self, c, f):
        keys = sorted(self.keys[c], key=lambda k: k[0]) or [(0, GUARD[c], "inout")]
        if f <= keys[0][0]:
            return keys[0][1]
        for (a, p, _), (b, q, ease) in zip(keys, keys[1:]):
            if f < b:
                x = EASE[ease]((f - a) / (b - a))
                if c in UNIT:
                    return _turn(p, q, x)
                if c in SHOULDER:
                    # the hand goes round the shoulder, not through it: long arcs
                    o = SHOULDER[c]
                    u, v = R.sub(p, o), R.sub(q, o)
                    return R.add(o, R.mul(_turn(u, v, x), R.size(u) + (R.size(v) - R.size(u)) * x))
                return tuple(i + (j - i) * x for i, j in zip(p, q))
        return keys[-1][1]

    def foot(self, side, f):
        """World x, z, yaw, lift, heel of a foot."""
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


def _turn(u, v, x):
    u, v = R.unit(u), R.unit(v)
    d = max(-1.0, min(1.0, R.dot(u, v)))
    w = math.acos(d)
    if w < 1e-4:
        return v
    if w > 3.12:
        v = R.unit(R.add(v, (.03, .05, .02)))
    return R.unit(R.add(R.mul(u, math.sin((1 - x) * w) / math.sin(w)), R.mul(v, math.sin(x * w) / math.sin(w))))


# ---------------------------------------------------------------- solving

def shoulder(rg, turns):
    return rg.parts(turns)["UpperTorso"].point(rg.pivot["RightShoulder"])


def solve_frame(m, rg, f, drop=0.0):
    g = m.gone(f)
    val = lambda c: m.value(c, min(m.n, f + LEAD.get(c, 0)) if not m.loop else f)
    hips = val("hips")
    heading = m.value("turn", f)[0]
    H = R.ry(math.radians(heading))
    root = val("root")
    pose = dict(hips=H.turn((hips[0], hips[1] - drop, hips[2])), root=(root[0], root[1] + heading, root[2]), waist=val("waist"), neck=val("neck"),
                rhand={k: H.turn(val(k)) for k in ("grip", "point", "edge", "pole")},
                lhand=dict(wrist=H.turn(val("lh")), along=H.turn(val("along")), pole=H.turn(val("lpole"))))
    wanted = {}
    for side, key in (("r", "rfoot"), ("l", "lfoot")):
        x, z, yaw, lift, heel = m.foot(side, f)
        local = (x - g[0], z - g[2])
        pose[key] = dict(x=local[0], z=local[1], yaw=yaw, lift=lift, heel=heel)
        wanted[side] = (local, lift)
    turns = rg.solve(pose)
    # the hand's place is written for an upright body: it goes with the shoulder, or a lunge would fold the arm away
    if not hasattr(rg, "guard_shoulder"):
        stand = {"rfoot": dict(x=.10, z=.42, yaw=-30), "lfoot": dict(x=-.04, z=-.62, yaw=6)}
        rg.guard_shoulder = shoulder(rg, rg.solve({**stand, "hips": GUARD["hips"], "root": GUARD["root"], "waist": GUARD["waist"], "neck": GUARD["neck"]}))
    now = shoulder(rg, turns)
    base = H.turn(rg.guard_shoulder)
    carry = (now[0] - base[0], 0.0, now[2] - base[2])
    pose["rhand"]["grip"] = R.add(pose["rhand"]["grip"], carry)
    turns = rg.solve(pose)
    full = max((min(1.0, (f - at + 4) / 3, (at + 11 - f) / 3) for name, at in m.marks.items() if name.startswith("hit") and m.name.startswith("attack_")), default=0.0)
    for _ in range(3 if full > 0 else 0):
        sh, el, wr = reach.rig_arm(rg, turns)
        out = reach.stretched(sh, wr, R.size(R.sub(el, sh)) + R.size(R.sub(wr, el)), full)
        pose["rhand"]["grip"] = R.add(pose["rhand"]["grip"], R.sub(out, wr))
        turns = rg.solve(pose)
    two = m.value("two", f)[0]
    if two > 0:
        other = rg.solve({**pose, "lhand": dict(on=-.55, pole=H.turn((-.8, -.6, .2)))})
        for j in ("LeftShoulder", "LeftElbow", "LeftWrist"):
            turns[j] = R.from_quat(R.slerp(turns[j].quat(), other[j].quat(), min(two, 1)))
    return turns, wanted


def ball_of(rg, parts, side):
    name = {"r": "Right", "l": "Left"}[side]
    ankle = rg.pivot[name + "Ankle"]
    return parts[name + "Foot"].point((ankle[0], 0, ankle[2] - BALL))


def rest_ball(rg, side):
    ankle = rg.pivot[{"r": "Right", "l": "Left"}[side] + "Ankle"]
    return (ankle[0], 0, ankle[2] - BALL)


def solve(m, rg):
    """Every frame: joint turns, the body's travel, and how far a foot missed its place."""
    frames, gone, misses = [], [], []
    drop = 0.0
    drops = []
    for f in range(m.n + 1):
        # the hips give way where a leg would not reach its place
        d = 0.0
        while True:
            turns, wanted = solve_frame(m, rg, f, d)
            parts = rg.parts(turns)
            miss = 0.0
            for side, ((x, z), lift) in wanted.items():
                if lift < .01:
                    want = R.add(rest_ball(rg, side), (x, 0, z))
                    got = ball_of(rg, parts, side)
                    miss = max(miss, math.hypot(got[0] - want[0], got[2] - want[2]))
            if miss < .02 or d > 1.2:
                break
            d += .06
        drops.append(d)
    n = len(drops)
    at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
    wide = [max(drops[at(i + j)] for j in range(-5, 6)) for i in range(n)]
    for f in range(n):
        d = max(sum(wide[at(f + j)] for j in range(-5, 6)) / 11, drops[f])
        turns, wanted = solve_frame(m, rg, f, d)
        frames.append(turns)
        gone.append(m.gone(f))
        misses.append(wanted)
    if m.note.get("inroot"):
        for turns, g in zip(frames, gone):
            turns["Root"] = turns["Root"].at(R.add(turns["Root"].p, g))
        gone = [(0.0, 0.0, 0.0)] * len(gone)
    untwist(rg.skeleton, frames, m.loop)
    follow(m, rg, frames, gone)
    if m.planted:
        plant(m, rg, frames, gone)
    return frames, gone


LIMITS = {"Cloak1": (-4, 30, 14), "Cloak2": (0, 20, 10), "Cloak3": (0, 16, 10), "HairTail": (-10, 24, 16), "Flap": (-30, 12, 12)}
# p counts backwards (a turn about x below nought); off the floor the cloak goes further back, the tabard forwards
AWAY = {"Cloak1": -1, "Cloak2": -1, "Cloak3": -1, "HairTail": -1, "Flap": 1}


def follow(m, rg, frames, gone):
    """Cloak, hair, tabard and scabbard: dragged behind what moves them and settling after, lying on the floor."""
    chain = (("Cloak1", 80, 11, 1.0), ("Cloak2", 55, 8, 1.3), ("Cloak3", 40, 6.5, 1.5), ("HairTail", 110, 12, 1.2), ("Flap", 130, 13, .7))
    n = len(frames)
    rounds = 3 if m.loop else 1
    state = {j: [0.0, 0.0, 0.0, 0.0] for j, *_ in chain}      # pitch, its speed, roll, its speed
    history = {}
    for turn_ in range(rounds):
        for f in range(n - 1 if m.loop else n):
            parts = rg.parts(frames[f])
            prev = rg.parts(frames[f - 1] if f else frames[-2 if m.loop else 0])
            g, h = gone[f], gone[f - 1] if f else (gone[0] if not m.loop else R.sub(gone[0], R.sub(gone[-1], gone[-2])))
            for joint, stiff, damp, loose in chain:
                part = rg.parent_part[joint]
                tail = R.add(rg.pivot[joint], (0, -1.6, .2))
                now, was = R.add(parts[part].point(tail), g), R.add(prev[part].point(tail), h)
                vel = R.mul(R.sub(now, was), FPS)
                if m.loop:
                    vel = R.add(vel, m.note.get("speed", (0, 0, 0)))
                local = parts[part].rot().inv().turn(vel)
                lo, hi, roll = LIMITS[joint]
                want_p = max(lo, min(hi, -local[2] * 1.8 * loose * m.drag + max(-local[1], 0) * .8 * loose))
                want_r = max(-roll, min(roll, -local[0] * 1.3 * loose * m.drag))
                s = state[joint]
                for i, want in ((0, want_p), (2, want_r)):
                    s[i + 1] += (stiff * (want - s[i]) - damp * s[i + 1]) / FPS
                    s[i] += s[i + 1] / FPS
                history[(f, joint)] = (s[0], s[2])
    lifts, worn = {}, {}
    for f in range(n):
        key = f if (not m.loop or f < n - 1) else 0
        turns = frames[f]
        parts = rg.parts(turns)
        # the hair hangs by its weight
        over = parts[rg.parent_part["HairTail"]].rot()
        level = over.inv() * R.ry(math.atan2(-over.turn((0, 0, -1))[0], -over.turn((0, 0, -1))[2]))
        turns["HairTail"] = R.from_quat(R.slerp((0, 0, 0, 1), _near(level.quat()), .35))
        scab = 0.0
        turns["Scabbard"] = R.rx(0)
        while rg.lowest(turns, ["Scabbard"]) < .02 and scab < 1.5:
            scab += .08
            turns["Scabbard"] = R.rx(scab)
        for joint in ("HairTail", "Flap"):
            base = turns.get(joint) or CF()
            p, r = history[(key, joint)]
            child = rg.child[joint]

            def wear(extra):
                turns[joint] = base * R.rx(math.radians(AWAY[joint] * extra - p)) * R.rz(math.radians(r))
                return rg.lowest(turns, [child])
            need = 0.0
            # no further than lying flat: past that the cloth would stand up off the floor
            while wear(need) < -.04 and need < 80 and rg.parts(turns)[child].rot().turn((0, -1, 0))[1] < -.12:
                need += 5
            wear(need)
            lifts.setdefault(joint, []).append(need)
            worn.setdefault(joint, []).append((base, p, r))
    drape(m, rg, frames, history)
    # the lift off the floor comes and goes softly, or the cloth would twitch
    for joint, need in lifts.items():
        at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
        wide = [max(need[at(i + j)] for j in range(-4, 5)) for i in range(n)]
        for f in range(n):
            base, p, r = worn[joint][f]
            lift = max(sum(wide[at(f + j)] for j in range(-4, 5)) / 9, need[f])
            frames[f][joint] = base * R.rx(math.radians(AWAY[joint] * lift - p)) * R.rz(math.radians(r))


CLOAK = ("Cloak1", "Cloak2", "Cloak3")
# degrees back from straight down: how it hangs, how it lies when he is low, and when he is lower still
HANG, FLAT, LOWEST = (8, 10, 12), (48, 74, 92), (66, 90, 92)
BEND = 35
# under the sitting man it swings out to his left and lies there
SIDE, SWING = (42, 82, 94), (-22, -48, -70)


def drape(m, rg, frames, history):
    """The cloak as one curve: each piece is aimed in the world, so the bend is shared by all three hinges. Where it
    would go through the floor the whole curve swings out until it lies on it."""
    n = len(frames)
    tail = [R.sub(rg.pivot["Cloak2"], rg.pivot["Cloak1"]), R.sub(rg.pivot["Cloak3"], rg.pivot["Cloak2"]),
            R.sub(min(rg.points["Cloak3"], key=lambda q: q[1]), rg.pivot["Cloak3"])]
    built = [math.degrees(math.atan2(d[2], -d[1])) for d in tail]

    def aside(f):
        if "side" not in m.note:
            return 0.0
        a, b = m.note["side"]
        x = min(max((f - a) / (b - a), 0), 1)
        return x * x * (3 - 2 * x)

    def wear(f, curl):
        key = f if (not m.loop or f < n - 1) else 0
        turns = frames[f]
        for j in CLOAK:
            turns[j] = CF()
        torso = rg.parts(turns)["UpperTorso"].rot()
        ahead, down = torso.turn((0, 0, -1)), torso.turn((0, -1, 0))
        heading = R.ry(math.atan2(-ahead[0], -ahead[2]))
        flat = heading.inv().turn(down)
        above = math.degrees(math.atan2(flat[2], -flat[1]))
        parent, back = torso, 0.0
        for i, j in enumerate(CLOAK):
            p, r = history[(key, j)]
            back += p
            a = HANG[i] + back
            goal = FLAT[i] + (LOWEST[i] - FLAT[i]) * max(curl - 1, 0)
            a += (max(goal, a) - a) * min(curl, 1)
            w = aside(f)
            a += (SIDE[i] - a) * w
            limit = BEND + 25 * w
            a = max(above - limit, min(above + limit, a))
            want = heading * R.ry(math.radians(SWING[i] * w)) * R.rx(math.radians(built[i] - a)) * R.rz(math.radians(r * (1 - w)))
            q = _near((parent.inv() * want).quat())
            # the corner is what the next piece leans away by, a twist about its own length is not one
            lean = math.degrees(math.acos(max(-1.0, min(1.0, -R.from_quat(q).turn((0, -1, 0))[1]))))
            turns[j] = R.from_quat(R.slerp((0, 0, 0, 1), q, min(1.0, limit / max(lean, 1e-6))))
            parent, above = parent * turns[j], a
        return rg.lowest(turns, list(CLOAK))

    need = []
    for f in range(n):
        curl = 0.0
        while wear(f, curl) < -.05 and curl < 2:
            curl += .1
        need.append(curl)
    at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
    wide = [max(need[at(i + j)] for j in range(-5, 6)) for i in range(n)]
    for f in range(n):
        wear(f, max(sum(wide[at(f + j)] for j in range(-5, 6)) / 11, need[f]))


def bends(rg, frames):
    """The sharpest corner at each hinge of the cloak, in degrees."""
    worst = [0.0, 0.0, 0.0]
    for turns in frames:
        parts = rg.parts(turns)
        chain = ["UpperTorso", *CLOAK]
        for i in range(3):
            a = parts[chain[i]].rot().turn((0, -1, 0))
            b = (parts[chain[i]].rot().inv() * parts[chain[i + 1]].rot()).turn((0, -1, 0))
            worst[i] = max(worst[i], math.degrees(math.acos(max(-1.0, min(1.0, -b[1])))))
    return [round(w) for w in worst]


def _near(q):
    return tuple(-c for c in q) if q[3] < 0 else q


def plant(m, rg, frames, gone):
    """The sword is left standing: the grip joint takes it away from the hand (the clip's `at` of RightGrip)."""
    a, b, fade = m.planted
    pivot = rg.pivot["RightGrip"]
    hold = rg.parts(frames[a])["Sword"]
    hold = CF(R.add(hold.p, gone[a]), hold.x, hold.y, hold.z)
    for f in range(a, min(b + fade, m.n) + 1):
        parts = rg.parts(frames[f])
        want = CF(R.sub(hold.p, gone[f]), hold.x, hold.y, hold.z)
        local = (parts["RightHand"] * CF(pivot)).inv() * want * CF(pivot)
        if f > b:
            x = (f - b) / fade
            own = frames[f].get("RightGrip") or CF()
            q = R.slerp(local.quat(), own.quat(), x)
            local = R.from_quat(q, R.add(R.mul(local.p, 1 - x), R.mul(own.p, x)))
        frames[f]["RightGrip"] = local


# ---------------------------------------------------------------- measures

BODY = ("Head", "UpperTorso", "LowerTorso", "LeftUpperArm", "LeftLowerArm", "LeftHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot",
        "RightUpperLeg", "RightLowerLeg", "RightFoot")


def boxes(rg):
    """A box round the middle nine tenths of each part's points: horns, spikes and tatters do not count."""
    if not hasattr(rg, "boxes"):
        rg.boxes = {}
        for part in BODY:
            pts = rg.points[part]
            axes = [sorted(q[i] for q in pts) for i in range(3)]
            rg.boxes[part] = [(a[len(a) // 20], a[-1 - len(a) // 20]) for a in axes]
    return rg.boxes


def clearance(rg, parts):
    """Least distance from the blade (past the guard) to the body, below nought is inside. Returns it and the part."""
    best = (99.0, "")
    blade = [parts["Sword"].point(R.add(GRIP_AT, R.mul(BLADE, 4.78 * i / 16))) for i in range(3, 17)]
    for part, box in boxes(rg).items():
        back = parts[part].inv()
        for q in blade:
            p = back.point(q)
            out = [max(lo - p[i], p[i] - hi, 0) for i, (lo, hi) in enumerate(box)]
            d = math.hypot(*out) if any(out) else -min(min(p[i] - lo, hi - p[i]) for i, (lo, hi) in enumerate(box))
            if d < best[0]:
                best = (d, part)
    return best


def measure(m, rg, frames, gone):
    slide, worst_floor, tips = 0.0, {}, []
    last = {}
    for f, turns in enumerate(frames):
        parts = rg.parts(turns)
        g = gone[f]
        if "speed" in m.note:
            # a loop: the server moves him, so the measure has to as well
            g = R.add(g, R.mul(m.note["speed"], f / FPS))
        tips.append(R.add(parts["Sword"].point(TIP), g))
        for side in "rl":
            _, _, yaw, lift, heel = m.foot(side, f)
            ball = R.add(ball_of(rg, parts, side), g)
            if lift < .01 and side in last and last[side][1] < .01 and not m.note.get("skid"):
                slide = max(slide, math.hypot(ball[0] - last[side][0][0], ball[2] - last[side][0][2]))
            last[side] = (ball, lift)
        if f % 4 == 0:
            for part, pts in rg.points.items():
                if part in ("Sword", "Cloak1", "Cloak2", "Cloak3", "Flap", "Scabbard") or part not in parts:
                    continue
                low = min(parts[part].point(q)[1] for q in pts)
                if low < -.15:
                    worst_floor[part] = min(worst_floor.get(part, 0), low)
    speed = [R.size(R.sub(tips[i + 1], tips[i])) * FPS for i in range(len(tips) - 1)]
    hits = []
    for name, at in sorted(m.marks.items(), key=lambda k: k[1]):
        if not name.startswith("hit"):
            continue
        lo, hi = max(at - 6, 0), min(at + 5, m.n)
        g = gone[at]
        reach, angles = 0.0, []
        for f in range(lo, hi + 1):
            parts = rg.parts(frames[f])
            for t in (.3, .55, .8, 1.0):
                point = R.add(parts["Sword"].point(R.add(GRIP_AT, R.mul(BLADE, 4.78 * t))), gone[f])
                d = R.sub(point, g)
                if d[1] < 7.5:
                    reach = max(reach, math.hypot(d[0], d[2]))
            d = R.sub(R.add(parts["Sword"].point(TIP), gone[f]), g)
            angles.append(math.degrees(math.atan2(d[0], -d[2])))
        for i in range(1, len(angles)):
            while angles[i] - angles[i - 1] > 180:
                angles[i] -= 360
            while angles[i] - angles[i - 1] < -180:
                angles[i] += 360
        hits.append(dict(name=name, at=at / FPS, reach=reach, arc=(min(angles), max(angles)), speed=max(speed[lo:max(hi, lo + 1)] or [0]),
                         path=sum(speed[lo:hi]) / FPS))
    near = min((*clearance(rg, rg.parts(t)), f / FPS) for f, t in enumerate(frames))
    return dict(slide=slide, floor=worst_floor, hits=hits, top=max(speed or [0]), near=near)


# ---------------------------------------------------------------- the moves

def idle(name, seconds, phase=1, heavy=1.0, base=None):
    """Guard: the breath from the hips up, the weight going from foot to foot, the eyes hunting for you, and once a loop
    the head tips and the blade comes up to meet it."""
    m = Move(name, seconds, phase, loop=True)
    base = {**GUARD, **(base or {})}
    n = m.n

    amp = .35 if name == "guard" else 1.0

    def step(x):
        x = min(max(x, 0), 1)
        return x * x * (3 - 2 * x)

    def add(f):
        t = math.tau * f / n
        u = f / n
        breath, sway = math.sin(2 * t), math.sin(t)
        g = base["grip"]
        look = math.tanh(3.0 * math.sin(t - .9))
        tilt = amp * (step((u - .59) / .05) - step((u - .72) / .1))
        m.k(f, "linear",
            hips=(base["hips"][0] + amp * .48 * sway, base["hips"][1] - amp * (.16 * heavy * breath + .10 * abs(sway)), base["hips"][2] + amp * .22 * math.sin(t + 1.3)),
            root=(base["root"][0] + amp * 2.5 * breath, base["root"][1] + amp * 9 * math.sin(t - .5), -amp * 5 * sway),
            waist=(base["waist"][0] - amp * 7 * heavy * math.sin(2 * t - .5), base["waist"][1] - amp * 6 * math.sin(t - .9), amp * 3 * sway),
            neck=(base["neck"][0] + amp * (3 * math.sin(2 * t - 1) - 6 * tilt), base["neck"][1] + amp * (13 * look - 4 * math.sin(t - .5)), 18 * tilt),
            grip=(g[0] + amp * .22 * math.sin(t - 1), g[1] + amp * (.32 * math.sin(2 * t - 1.1) + .45 * tilt), g[2] + amp * .2 * math.sin(t + .4)),
            point=(base["point"][0] + amp * .16 * math.sin(3 * t), base["point"][1] + amp * (.16 * math.sin(2 * t - 1.9) + .06 * math.sin(5 * t) + .34 * tilt), base["point"][2]),
            lh=(base["lh"][0], base["lh"][1] + amp * .34 * math.sin(2 * t - 1.6), base["lh"][2] + amp * .25 * math.sin(t - 1)))
    for f in range(0, n + 1, 3):
        add(f)
    for c in ("edge", "pole", "along", "lpole", "two"):
        m.k(0, "linear", **{c: base[c]})
    return m


def gait(name, seconds, direction, speed, duty, high, hips, run=False):
    """A loop walked on the spot: the server moves the body at `speed`, the standing foot goes back exactly as fast."""
    m = Move(name, seconds, loop=True)
    T = m.n
    dx, dz = direction
    stride = speed * seconds
    reach = stride * duty
    side = abs(dx) > .5
    m.note["speed"] = (dx * speed, 0, dz * speed)
    m.note["stride"] = stride
    # where each foot passes under the body: side by side they must not cross
    home = {"r": (.10 + (.25 if side else 0), .10 if side else .15, -12 if not run else 0), "l": (-.10 - (.25 if side else 0), -.25 if side else -.15, 8 if not run else 0)}

    def foot(s, f):
        p = (f / T + (0 if s == "l" else .5)) % 1
        x0, z0, yaw = home[s]
        if p < duty:
            u = p / duty
            along, lift = reach / 2 - reach * u, 0.0
            heel = max(0, u - .7) / .3 * (38 if run else 24)
        else:
            u = (p - duty) / (1 - duty)
            e = u * u * (3 - 2 * u)
            along, lift = -reach / 2 + reach * e, high * math.sin(math.pi * u) ** .8
            heel = (38 if run else 24) * max(0, 1 - u * 2.2)
        return x0 + dx * along, z0 + dz * along, yaw, lift, heel
    m.foot = foot
    lean = -dz * (16 if run else 4)
    for f in range(0, T + 1, 2):
        t = math.tau * f / T
        # the weight goes over a foot before the other one leaves the ground
        over = math.sin(t + math.tau * (.5 - duty) / 2 + .2)
        bob = math.cos(2 * t - math.tau * duty + (math.pi if run else 0))
        keys = dict(
            hips=(-.30 * over if not run else -.07 * over, hips + (.16 if run else .17) * bob, -.12 * -dz),
            root=(lean + 3, (-14 if not run else 0) - (8 if run else 13) * math.cos(t) * -dz - (8 * dx), -(5 if run else 7) * dx + (2 if run else 4) * over),
            waist=(3 + (8 if run else -3 * bob), 6 + (9 if run else 17) * math.cos(t - .4) * -dz + 4 * dx, 0 if run else -3 * over),
            neck=(2 - lean * .8 + (0 if run else 4 * math.cos(2 * t - math.tau * duty - .8)), 8 + 4 * dx - (0 if run else 5 * math.cos(t - .7) * -dz), 0),
            grip=(1.62 + .24 * math.sin(t - .5), 3.45 + .30 * math.sin(2 * t - 1.4), -1.35 + .24 * math.cos(t)) if not run else (2.05, 3.0 + .2 * math.sin(2 * t), .2 + .35 * math.cos(t)),
            point=(-.18 + .14 * math.sin(t - 1.1), -.20 + .12 * math.sin(2 * t - 2), -.96) if not run else (.30, -.42, .86),
            lh=(-1.48, 3.40 + .18 * math.sin(2 * t - 1), -.35 + .42 * math.cos(t + math.pi)) if not run else (-1.20, 3.9 + .3 * math.sin(2 * t), -.3 + 1.1 * math.cos(t + math.pi)))
        m.k(f, "linear", **keys)
    m.k(0, "linear", edge=(0, .98, -.18) if not run else (0, .9, .44), pole=(.8, -.3, .5), along=(.1, -1, -.25), lpole=(-.8, -.3, .6), two=(0,))
    m.mark("step1", 1)
    m.mark("step2", T // 2 + 1)
    return m


def F(sec):
    return round(sec * FPS)


def begin(name, seconds, phase=1):
    m = Move(name, seconds, phase)
    m.guard(0)
    return m


def home(m, at, end, dx=0.0, dz=0.0, first="l"):
    """Both feet back to the stance, round where the body has got to, one after the other."""
    mid = (at + end) // 2
    order = (first, "r" if first == "l" else "l")
    for side, (a, b) in zip(order, ((at, mid), (mid, end))):
        x, z, yaw = STAND[side]
        m.step(side, a, b, x + dx, z + dz, yaw, .35)


def leaves():
    m = begin("attack_leaves", 3.55)
    # one: from the right shoulder down across. Weight to the back foot first
    wind = dict(hips=(.22, -.40, .42), root=(-2, -46, 4), waist=(-6, -28, 4), neck=(4, 66, 0), grip=(2.05, 6.55, .75), point=(.35, .42, .84), edge=(-.5, -.7, -.5), pole=(1, -.2, .2), lh=(-.55, 5.0, -1.7), along=(.25, 0, -1), lpole=(-1, -.5, .2))
    m.k(F(.08), "out", hips=(.25, -.30, .25), grip=(1.9, 3.9, -.5))
    m.k(F(.42), "out", **wind)
    m.k(F(.60), "linear", **{**wind, "hips": (.24, -.48, .50), "grip": (2.1, 6.7, .9), "root": (-3, -50, 5)})
    r = F(.60)
    m.step("l", F(.54), r + 4, -.10, -2.35, 4, .3)
    m.move(r, r + 8, 0, -1.8)
    m.k(r + 4, "strike", grip=(.75, 4.7, -2.35), point=(-.15, -.08, -.99), edge=(-.8, -.55, 0))
    m.k(r + 9, "out", grip=(-1.05, 3.05, -1.35), point=(-.82, -.48, .30), edge=(-.3, -.3, .9))
    m.k(r + 4, "in", hips=(-.10, -.75, -.30), root=(12, 14, -4), waist=(14, 16, -4), neck=(-8, -24, 0), lh=(-1.7, 4.0, .6), along=(-.4, -.8, .4))
    m.k(r + 14, "out", hips=(-.22, -.86, -.45), root=(14, 34, -6), waist=(14, 24, -6), neck=(-10, -52, 0))
    m.step("r", r + 6, r + 20, .12, -1.05, -34, .25)
    m.mark("release", r).mark("hit1", r + 5)
    # two: back up and across the other way, short
    r2 = F(1.12)
    m.k(F(.95), "out", grip=(-1.20, 3.35, -.65), point=(-.66, -.34, .67), edge=(.3, .55, -.78), pole=(.5, -1, .3), hips=(-.28, -.80, -.30), root=(10, 44, -6), waist=(8, 30, -4), neck=(-6, -66, 0))
    m.k(r2, "linear", grip=(-1.25, 3.3, -.55), point=(-.60, -.38, .72))
    m.step("r", r2 - 4, r2 + 5, .28, -3.05, -6, .3)
    m.move(r2, r2 + 8, 0, -1.6)
    m.k(r2 + 4, "strike", grip=(.55, 4.35, -2.45), point=(-.05, .02, -1), edge=(.9, .4, 0))
    m.k(r2 + 10, "out", grip=(2.70, 6.0, -.35), point=(.82, .50, .28), edge=(.3, -.2, .93), pole=(.5, -1, .3))
    m.k(r2 + 4, "in", hips=(.08, -.78, -.35), root=(8, -12, 4), waist=(4, -14, 4), neck=(-4, 20, 0), lh=(-1.4, 4.2, -.9))
    m.k(r2 + 16, "out", hips=(.20, -.62, -.10), root=(2, -38, 6), waist=(-4, -26, 4), neck=(0, 60, 0))
    m.mark("hit2", r2 + 5)
    # three: the sword goes up and STAYS. Who presses now is cut
    # side on, both hands at the right shoulder, the blade straight up
    m.k(F(1.52), "out", grip=(1.65, 5.55, -.15), point=(.08, 1, .08), edge=(0, .08, -1), pole=(1, -.6, .2), hips=(.20, -.55, .25), root=(-2, -62, 2), waist=(-4, -26, 2), neck=(2, 84, 0), lh=(-.2, 4.6, -1.6), along=(.6, .2, -.8), lpole=(-.4, -1, -.3))
    m.k(F(1.35), "linear", two=(0,))
    m.k(F(1.55), "linear", two=(1,))
    r3 = F(2.12)
    m.k(r3, "linear", grip=(1.75, 5.7, .05), point=(.10, 1, .14), edge=(0, .14, -1), hips=(.24, -.60, .34), waist=(-6, -28, 2), root=(-3, -66, 2))
    m.k(r3, "linear", two=(1,))
    m.k(r3 + 4, "linear", two=(0,))
    m.step("l", r3 - 8, r3 + 3, -.30, -5.45, 8, .5)
    m.move(r3, r3 + 8, 0, -2.0)
    m.k(r3 + 4, "strike", grip=(.55, 4.6, -2.55), point=(-.08, -.12, -.99), edge=(0, -1, .1))
    m.k(r3 + 8, "out", grip=(.15, 2.20, -1.85), point=(-.16, -.42, -.89), edge=(0, -.9, .43))
    m.k(r3 + 3, "in", hips=(-.05, -1.15, -.55), root=(30, 8, -3), waist=(24, 6, -3), neck=(-30, -10, 0), lh=(-1.9, 4.3, .9), along=(-.3, -.6, .7))
    m.k(r3 + 26, "out", hips=(-.08, -1.32, -.60), root=(33, 10, -3), waist=(27, 8, -3), neck=(-36, -14, 0), grip=(.05, 2.05, -1.75), point=(-.2, -.38, -.9))
    m.heel("r", (r3 - 4, 0), (r3 + 4, 34), (F(2.7), 34), (F(2.9), 0))
    m.mark("hit3", r3 + 5).mark("recover", F(2.65))
    m.mark("trail_on", F(.60)).mark("trail_off", r3 + 12)
    m.k(F(2.75), "linear", hips=(-.08, -1.28, -.58), root=(32, 10, -3), waist=(26, 8, -3), neck=(-34, -14, 0), grip=(.05, 2.1, -1.8), point=(-.2, -.36, -.9), edge=(0, -.9, .43), lh=(-1.8, 4.1, .8))
    m.guard(m.n)
    home(m, F(2.78), F(3.45), 0, -5.4, "r")
    return m


def thrust():
    """The blade drawn back level with the eye, a long stillness with a glint, and the whole body behind the point."""
    m = begin("attack_thrust", 2.55)
    back = dict(hips=(.20, -.85, .60), root=(5, -54, 0), waist=(2, -30, 0), neck=(2, 84, 0), grip=(1.95, 6.35, 1.20), point=(-.08, -.02, -.99), edge=(0, 1, 0), pole=(1, -.5, .4), lh=(-.45, 5.6, -2.1), along=(.2, .05, -1), lpole=(-1, -.6, .1))
    m.k(F(.10), "out", hips=(.10, -.45, .10), grip=(1.7, 4.4, -1.0), point=(-.15, -.05, -.99), edge=(0, 1, 0))
    m.k(F(.46), "out", **back)
    r = F(.82)
    m.k(r, "linear", **{**back, "hips": (.24, -1.0, .78), "grip": (2.0, 6.3, 1.38), "root": (6, -58, 0)})
    m.step("r", F(.2), F(.4), .55, 1.20, -62, .25)
    m.step("l", r - 2, r + 6, -.20, -5.2, 2, .35)
    # the back foot comes after him, low over the ground
    m.step("r", r, r + 9, .55, -2.75, -62, .16)
    m.move(r, r + 8, 0, -4.4)
    m.k(r + 6, "strike", grip=(.45, 5.20, -2.95), point=(-.04, -.02, -1), edge=(0, 1, 0), pole=(1, -.6, .1))
    m.k(r + 6, "in", hips=(-.05, -1.35, -.75), root=(20, 24, 0), waist=(12, 20, 0), neck=(-20, -38, 0), lh=(-2.0, 4.6, 1.4), along=(-.4, -.4, .8), lpole=(-.5, -1, .2))
    m.heel("r", (r, 0), (r + 6, 42), (F(1.6), 42), (F(1.85), 0))
    m.k(r + 24, "out", hips=(-.07, -1.45, -.82), grip=(.42, 5.05, -3.0), point=(-.04, -.05, -1))
    m.k(F(1.62), "linear", hips=(-.06, -1.38, -.76), root=(19, 22, 0), waist=(11, 18, 0), neck=(-18, -34, 0), grip=(.45, 4.9, -2.9), point=(-.04, -.10, -.99), lh=(-1.95, 4.3, 1.2))
    m.mark("release", r).mark("hit1", r + 6).mark("glint1", F(.55)).mark("trail_on", r).mark("trail_off", r + 12).mark("recover", F(1.5))
    m.guard(m.n)
    m.step("r", F(1.65), F(2.0), .12, -3.9, -30, .4)
    m.step("l", F(2.05), F(2.4), -.04, -5.02, 6, .25)
    return m


def slam():
    """The root arm goes up past his head and comes down with everything he weighs: the ground takes it."""
    m = begin("attack_slam", 3.0, 2)
    # the arm far out to the side and up, the body laid back from it, the empty hand held open at the player
    up = dict(hips=(-.20, -.35, .30), root=(-12, -6, 14), waist=(-18, 0, 12), neck=(14, 6, -12), grip=(4.6, 7.0, .2), point=(.80, .60, .05), edge=(.6, -.8, 0), pole=(.2, -1, .3), lh=(-2.5, 5.3, -2.3), along=(-.5, .5, -.7), lpole=(-.6, -1, .2))
    m.k(F(.10), "out", hips=(0, -.65, .2), root=(8, -14, 6), grip=(3.3, 3.8, 0), point=(.9, -.3, .3), pole=(.2, -1, .3), lh=(-1.8, 4.2, -1.4))
    m.k(F(.34), "out", **up)
    r = F(.88)
    m.k(r, "linear", **{**up, "hips": (-.24, -.26, .42), "grip": (4.7, 7.2, .35), "waist": (-23, 0, 13)})
    m.step("l", F(.66), r + 2, -.35, -2.3, 14, .9)
    m.move(r, r + 8, 0, -1.6)
    m.k(r + 4, "strike", grip=(1.35, 5.6, -2.55), point=(.1, .35, -.93), edge=(0, -.93, -.35))
    m.k(r + 8, "in", grip=(.95, 1.15, -2.85), point=(.22, -.06, -.97), edge=(0, -1, 0), pole=(1, .6, .2))
    m.k(r + 6, "in", hips=(.05, -1.75, -.55), root=(36, 12, -4), waist=(36, 8, -4), neck=(-52, -16, 0), lh=(-2.3, 4.2, .9), along=(-.5, -.5, .7))
    m.heel("r", (r, 0), (r + 8, 48), (F(1.9), 48), (F(2.2), 0))
    m.k(r + 14, "out", hips=(.05, -1.62, -.48), waist=(32, 8, -4), grip=(.98, 1.28, -2.8))
    m.k(F(1.75), "linear", hips=(.05, -1.68, -.50), root=(35, 12, -4), waist=(34, 8, -4), neck=(-48, -14, 0), grip=(.95, 1.15, -2.85), point=(.22, -.07, -.97), lh=(-2.2, 4.0, .8))
    m.mark("release", r).mark("hit1", r + 8).mark("trail_on", r).mark("trail_off", r + 12).mark("recover", F(1.9))
    # he has to drag it out of the ground
    m.k(F(2.15), "in", hips=(.0, -1.30, -.10), root=(22, -6, 0), waist=(16, -8, 0), neck=(-22, 8, 0), grip=(1.5, 1.7, -2.0), point=(.2, -.3, -.93))
    m.guard(m.n)
    m.step("r", F(2.1), F(2.45), .12, -1.2, -30, .35)
    m.step("l", F(2.5), F(2.85), -.04, -2.22, 6, .25)
    return m


def leap():
    """Falling branch: sinks, springs, hangs with both hands over his head and comes down on the spot you stand on."""
    m = begin("attack_leap", 3.1)
    sink = dict(hips=(0, -1.45, .25), root=(26, -20, 0), waist=(24, -12, 0), neck=(-36, 22, 0), grip=(2.2, 2.7, .7), point=(.45, -.2, .87), edge=(0, 1, .2), pole=(.8, -.2, .6), lh=(-1.7, 3.0, .2), along=(-.2, -1, .1))
    m.k(F(.38), "out", **sink)
    off = F(.62)
    m.k(off - 6, "linear", **{**sink, "hips": (0, -1.62, .30)})
    m.k(off + 2, "out", hips=(0, -.20, -.15), root=(6, -8, 0), waist=(0, -6, 0), neck=(-6, 8, 0))
    top = F(1.02)
    m.k(top, "out", hips=(0, 2.35, -.20), root=(-14, 0, 0), waist=(-18, 0, 0), neck=(26, 0, 0), grip=(.30, 9.55, .55), point=(-.03, .1, 1), edge=(0, 1, -.1), pole=(1, .1, -.3), two=(1,))
    r = F(1.22)
    m.k(r, "linear", hips=(0, 2.10, -.30), waist=(-24, 0, 0), grip=(.28, 9.5, .9), point=(-.02, -.12, .99))
    m.k(r + 5, "strike", grip=(.40, 6.0, -2.55), point=(-.03, .3, -.95), edge=(0, -.95, -.3))
    land = r + 9
    m.k(land, "in", hips=(0, -1.70, -.45), root=(34, 4, 0), waist=(30, 2, 0), neck=(-42, -4, 0), grip=(.35, 2.05, -2.55), point=(-.02, -.30, -.95), edge=(0, -.95, .3), pole=(1, .3, .2))
    m.k(land + 8, "out", hips=(0, -1.92, -.50), waist=(34, 2, 0), grip=(.35, 1.85, -2.5))
    for side, x, z, yaw in (("r", .35, .35, -24), ("l", -.35, -1.30, 14)):
        m.step(side, off, land - (2 if side == "l" else 0), x, z - 28.0, yaw, 2.6 if side == "r" else 3.0)
    m.move(off, land, 0, -28.0)
    m.note["skid"] = False
    m.two = None
    m.k(0, "linear", two=(0,))
    m.k(F(.8), "linear", two=(0,))
    m.k(F(1.95), "linear", two=(1,))
    m.k(F(2.3), "inout", two=(0,))
    m.k(F(2.0), "linear", hips=(0, -1.80, -.46), root=(33, 4, 0), waist=(31, 2, 0), neck=(-40, -4, 0), grip=(.35, 1.9, -2.5), point=(-.02, -.30, -.95))
    m.mark("release", r).mark("hit1", land).mark("trail_on", r).mark("trail_off", land + 6).mark("recover", F(2.15))
    m.guard(m.n)
    m.step("r", F(2.2), F(2.55), .12, -8.55, -30, .35)
    m.step("l", F(2.6), F(2.95), -.04, -9.62, 6, .3)
    return m


def roots():
    """Down on one knee, the sword driven into the ground: three cracks leave it."""
    m = begin("attack_roots", 3.6, 2)
    high = dict(hips=(.10, -.35, .20), root=(-6, -10, 0), waist=(-10, -6, 0), neck=(14, 14, 0), grip=(.35, 7.3, -1.05), point=(0, -1, -.04), edge=(1, 0, 0), pole=(1, -.2, .2), two=(1,))
    m.k(F(.55), "out", **high)
    r = F(.86)
    m.k(r, "linear", **{**high, "grip": (.35, 7.5, -.95), "waist": (-14, -6, 0)})
    down = dict(hips=(.0, -1.75, -.15), root=(20, -6, 0), waist=(24, 0, 0), neck=(-22, 6, 0), grip=(.40, 3.45, -2.20), point=(0, -1, -.06), edge=(1, 0, 0), pole=(1, -.3, .3), two=(1,))
    m.step("r", F(.6), r + 6, .45, 1.55, -40, .3)
    m.heel("r", (r, 0), (r + 8, 62), (F(2.4), 62), (F(2.7), 0))
    m.k(r + 8, "strike", **down)
    m.k(r + 14, "out", **{**down, "hips": (0, -1.90, -.18), "grip": (.40, 3.2, -2.20)})
    at = r + 8
    for i, t in enumerate((1.22, 1.72, 2.22)):
        f = F(t)
        m.k(f - 9, "inout", grip=(.40, 3.45, -2.20), waist=(16, -2 + 4 * i, 0), neck=(-16, 6, 0))
        m.k(f, "strike", grip=(.40, 3.05, -2.20), waist=(28, -6 + 6 * i, 0), neck=(-28, 8, 0))
        m.mark(f"hit{i + 1}", f)
    m.planted = (at, F(2.4), 1)
    m.drag = .8
    m.mark("release", r).mark("plant1", at).mark("recover", F(2.45))
    m.k(F(2.45), "linear", **down)
    m.guard(m.n)
    m.k(F(2.75), "inout", two=(0,))
    m.step("r", F(2.75), F(3.25), .10, .42, -30, .4)
    return m


def evade(name, dx, dz, cut):
    """A short spring out of the way, and the cut comes out of the landing."""
    m = begin(name, 2.05)
    side = dx != 0
    off = F(.20)
    land = F(.40)
    m.k(F(.14), "out", hips=(-.3 * dx / 4, -.95, .25 if dz > 0 else 0), root=(14, -18, -10 * dx / 4), waist=(12, 6, 0), grip=(1.9, 3.4, .1), point=(.3, -.3, .9))
    m.k(F(.30), "out", hips=(0, -.35, 0), root=(4, -20, 12 * dx / 4))
    m.step("r", off, land, .30 + dx, .55 + dz, -34, .55)
    m.step("l", off + 3, land + 2, -.20 + dx, -.75 + dz, 6, .45)
    m.move(off, land, dx, dz)
    wind = dict(hips=(.25, -1.05, .25), root=(14, -48, 0), waist=(10, -30, 0), neck=(-8, 70, 0), grip=(2.55, 4.3, 1.05), point=(.55, -.05, .83), edge=(-.85, 0, .55), pole=(.7, -.4, .6), lh=(-.8, 4.6, -1.8), along=(.3, -.1, -1), lpole=(-1, -.6, .1))
    r = F(.78)
    loaded = {"grip": (2.65, 4.35, 1.2), "root": (15, -52, 0)}
    if dz > 0:
        # the one from range: he sits back and trails the tip along the floor, so it can never be read as the side cut
        wind.update(hips=(.25, -1.35, .45), root=(-4, -46, 0), waist=(-15, -28, 0), neck=(8, 68, 0), grip=(2.35, 2.55, 1.15), point=(.40, -.42, .81))
        loaded = {"grip": (2.45, 2.55, 1.3), "root": (-5, -50, 0)}
    m.k(F(.55), "out", **wind)
    m.k(r, "linear", **{**wind, **loaded})
    lunge = -3.4
    m.step("l", r - 4, r + 6, -.20 + dx, -.75 + dz + lunge - .5, 10, .3)
    m.step("r", r, r + 10, .30 + dx, .45 + dz + lunge, -34, .16)
    m.move(r, r + 9, 0, lunge)
    m.k(r + 4, "strike", grip=(.75, 4.0, -2.55), point=(-.10, 0, -.99), edge=(-1, 0, 0))
    m.k(r + 9, "out", grip=(-1.20, 4.6, -1.0), point=(-.86, .20, .47), edge=(-.45, 0, -.9), pole=(.5, -1, .2))
    m.k(r + 4, "in", hips=(-.05, -1.25, -.45), root=(16, 20, -4), waist=(12, 22, -4), neck=(-12, -36, 0), lh=(-1.9, 4.4, .9), along=(-.3, -.5, .8))
    m.k(r + 18, "out", hips=(-.15, -1.30, -.50), root=(16, 40, -6), waist=(10, 32, -6), neck=(-10, -66, 0), grip=(-1.30, 4.8, -.6))
    m.heel("r", (r, 0), (r + 6, 36), (F(1.3), 36), (F(1.5), 0))
    m.k(F(1.35), "linear", hips=(-.13, -1.22, -.45), root=(15, 36, -5), waist=(9, 29, -5), neck=(-9, -60, 0), grip=(-1.25, 4.6, -.75), point=(-.85, .05, .52), lh=(-1.8, 4.2, .8))
    m.mark("release", r).mark("hit1", r + 5).mark("trail_on", r).mark("trail_off", r + 12).mark("recover", F(1.25))
    m.guard(m.n)
    home(m, F(1.45), F(1.98), dx, dz + lunge, "r")
    return m


def riposte():
    """The answer out of his parry: no wind up to speak of, a wrist and a step."""
    m = begin("attack_riposte", 1.75)
    r = F(.46)
    wind = dict(hips=(.12, -.55, .25), root=(2, -36, 0), waist=(0, -26, 0), neck=(2, 52, 0), grip=(2.0, 5.2, .5), point=(.5, .3, .8), edge=(-.7, -.5, .5), pole=(.8, -.4, .5))
    m.k(F(.28), "out", **wind)
    m.k(r, "linear", **{**wind, "grip": (2.1, 5.3, .65)})
    m.step("l", r - 4, r + 4, -.10, -2.9, 6, .25)
    m.move(r, r + 7, 0, -2.3)
    m.k(r + 4, "strike", grip=(.7, 4.35, -2.55), point=(-.15, -.02, -.99), edge=(-.95, -.3, 0))
    m.k(r + 9, "out", grip=(-1.15, 3.6, -1.1), point=(-.9, -.25, .35), edge=(-.35, 0, -.93))
    m.k(r + 4, "in", hips=(-.08, -.90, -.35), root=(10, 24, -4), waist=(8, 20, -3), neck=(-8, -40, 0), lh=(-1.7, 3.8, .7))
    m.k(F(1.05), "linear", hips=(-.12, -.95, -.38), root=(11, 30, -4), waist=(8, 22, -3), neck=(-8, -48, 0), grip=(-1.2, 3.55, -1.0), point=(-.9, -.28, .34))
    m.mark("release", r).mark("hit1", r + 5).mark("trail_on", r).mark("trail_off", r + 12).mark("recover", F(.9))
    m.guard(m.n)
    home(m, F(1.08), F(1.68), 0, -2.3, "r")
    return m


def parry():
    """Your blow meets his flat: the blade snaps up across him, he gives a little and is already set."""
    m = begin("parry", .50)
    m.k(3, "strike", grip=(.25, 5.55, -2.10), point=(-.93, .34, -.14), edge=(0, -.3, -.95), pole=(1, -.6, .2), hips=(.05, -.45, .12), root=(0, -30, 4), waist=(-6, -8, 4), neck=(6, 34, 0), lh=(-1.0, 5.2, -1.5), along=(.3, .4, -1), lpole=(-1, -.5, .2))
    m.k(8, "out", grip=(.35, 5.35, -1.80), point=(-.92, .38, -.02), hips=(.10, -.60, .30), root=(-3, -34, 6), waist=(-10, -10, 6))
    m.k(16, "inout", grip=(.45, 5.2, -1.9), hips=(.06, -.52, .2))
    m.guard(m.n)
    m.mark("parry1", 3)
    return m


def held_guard():
    m = idle("guard", 1.6, heavy=.6, base=dict(hips=(.05, -.50, .12), root=(3, -30, 2), waist=(0, -8, 0), neck=(2, 36, 0), grip=(.75, 4.9, -1.95),
                                               point=(-.80, .58, -.14), edge=(0, -.23, -.97), pole=(1, -.6, .2), lh=(-1.0, 4.7, -1.5), along=(.3, .3, -1), lpole=(-1, -.5, .2)))
    return m


def grab():
    """The sword is left standing, the red hand opens: it cannot be blocked, only left."""
    m = begin("attack_grab", 3.2, 2)
    m.k(F(.22), "out", grip=(1.7, 3.3, -1.4), point=(.05, -.97, -.2), edge=(1, 0, 0), hips=(.1, -.55, 0), root=(14, -10, 0), waist=(10, -6, 0))
    stab = F(.30)
    m.planted = (stab, F(2.3), 10)
    coil = dict(hips=(.25, -.95, .55), root=(10, -40, 0), waist=(8, -30, 0), neck=(-6, 62, 0), grip=(2.75, 5.3, 1.15), point=(.2, .5, .84), edge=(0, .86, -.5), pole=(.6, -.6, .6), lh=(-.6, 4.6, -1.9), along=(.3, .1, -1), lpole=(-1, -.5, .2))
    m.k(F(.62), "out", **coil)
    r = F(1.02)
    m.k(r, "linear", **{**coil, "hips": (.28, -1.20, .72), "grip": (2.8, 5.45, 1.35), "waist": (10, -34, 0)})
    m.step("r", r - 6, r + 8, .35, -3.0, -8, .5)
    m.step("l", r - 2, r + 12, -.45, -5.4, 16, .4)
    m.move(r, r + 12, 0, -5.0)
    m.k(r + 7, "strike", grip=(.55, 5.05, -3.05), point=(-.35, .9, -.25), edge=(0, -.25, -.97), pole=(1, .1, .2))
    m.k(r + 7, "in", hips=(-.05, -1.25, -.75), root=(24, 28, 0), waist=(18, 22, 0), neck=(-24, -44, 0), lh=(-2.1, 4.0, 1.3), along=(-.4, -.5, .8))
    # closes, holds, finds nothing
    m.k(r + 20, "out", grip=(.30, 5.5, -2.55), point=(-.45, .88, .1), hips=(-.08, -1.15, -.60), waist=(8, 30, 0), neck=(-14, -52, 0))
    m.k(F(1.85), "linear", grip=(.35, 5.35, -2.5), hips=(-.08, -1.2, -.58), root=(22, 28, 0), waist=(10, 28, 0), neck=(-16, -50, 0))
    m.mark("release", r).mark("hit1", r + 7).mark("plant1", stab).mark("recover", F(1.7))
    m.k(F(2.3), "inout", grip=(1.7, 3.3, -1.4), point=(.05, -.97, -.2), edge=(1, 0, 0), hips=(.1, -.8, 0), root=(18, -8, 0), waist=(14, -4, 0), neck=(-10, 8, 0))
    m.guard(m.n)
    # back to where the blade stands
    m.move(F(1.9), F(2.3), 0, 5.0)
    m.step("l", F(1.85), F(2.08), -.04, -.62, 6, .6)
    m.step("r", F(2.02), F(2.3), .10, .42, -30, .6)
    return m


def flurry():
    """Five cuts, none on the beat of the one before. The fifth waits longest and ends the chance."""
    m = begin("attack_flurry", 4.7, 2)
    z = [0.0]

    def cut(release, wind_at, wind, mid, end, foot, step=1.7, low=-.85, body=40):
        r = F(release)
        m.k(F(wind_at), "out", **wind)
        m.k(r, "linear", grip=R.add(wind["grip"], (0, .08, .14)))
        z[0] -= step
        x0, z0, yaw = STAND[foot]
        m.step(foot, r - 6, r + 4, x0 * 1.6, z[0] + (z0 - .7 if foot == "l" else z0 - 1.0), yaw * .6, .3)
        m.move(r, r + 8, 0, -step)
        m.k(r + 4, "strike", **mid)
        m.k(r + 9, "out", **end)
        sign = 1 if end["grip"][0] < 0 else -1
        m.k(r + 4, "in", hips=(-.08 * sign, low, -.35), root=(12, 16 * sign, -3 * sign), waist=(10, 18 * sign, -3 * sign), neck=(-10, -30 * sign, 0))
        m.k(r + 11, "out", root=(14, body * sign, -5 * sign), waist=(10, .7 * body * sign, -4 * sign), neck=(-10, -1.4 * body * sign, 0))
        return r

    a = cut(.66, .42, dict(hips=(.25, -.5, .35), root=(0, -44, 3), waist=(-4, -30, 3), neck=(2, 66, 0), grip=(2.3, 6.3, .7), point=(.45, .4, .8), edge=(-.6, -.6, -.5), pole=(1, -.2, .2), lh=(-.6, 4.9, -1.7), along=(.3, 0, -1), lpole=(-1, -.5, .2)),
            dict(grip=(.75, 4.6, -2.45), point=(-.12, -.08, -.99), edge=(-.85, -.5, 0)), dict(grip=(-1.15, 3.1, -1.2), point=(-.85, -.4, .33), edge=(-.3, -.3, .9)), "l")
    b = cut(.98, .86, dict(hips=(-.25, -.85, -.1), root=(10, 44, -5), waist=(8, 30, -4), neck=(-6, -64, 0), grip=(-1.2, 3.3, -.6), point=(-.6, -.4, .7), edge=(.3, .55, -.78), pole=(.5, -1, .3), lh=(-1.7, 4.0, .5), along=(-.4, -.7, .5), lpole=(-.8, -.6, .2)),
            dict(grip=(.55, 4.3, -2.5), point=(-.05, 0, -1), edge=(.9, .4, 0)), dict(grip=(2.65, 5.9, -.2), point=(.82, .48, .3), edge=(.3, -.2, .93), pole=(.5, -1, .3)), "r")
    c_ = cut(1.82, 1.36, dict(hips=(.20, -1.35, .30), root=(24, -52, 4), waist=(16, -28, 4), neck=(-22, 76, 0), grip=(2.9, 2.45, 1.0), point=(.45, -.40, .80), edge=(0, .9, .44), pole=(.8, -.2, .6), lh=(-1.5, 2.6, -1.5), along=(-.2, -.6, -.8), lpole=(-1, -.4, .1)),
             dict(grip=(.55, 4.6, -2.55), point=(-.08, -.12, -.99), edge=(0, 1, -.1)), dict(grip=(-.6, 6.4, -1.5), point=(-.45, .80, -.40), edge=(-.3, .4, .87), pole=(.6, -1, 0)), "l", 1.9, -.75, 26)
    d = cut(2.16, 2.02, dict(hips=(-.1, -.6, -.2), root=(2, 36, -3), waist=(-4, 28, -3), neck=(0, -54, 0), grip=(-.9, 6.3, -.9), point=(-.6, .7, .38), edge=(.6, .7, -.4), pole=(.6, -1, .2), lh=(-1.8, 4.4, .4), along=(-.3, -.6, .7), lpole=(-.8, -.6, .2)),
            dict(grip=(.7, 4.6, -2.45), point=(.05, -.15, -.99), edge=(.7, -.7, 0)), dict(grip=(2.4, 3.2, -.4), point=(.7, -.45, .55), edge=(.3, -.8, -.5), pole=(1, -.5, .3)), "r", 1.5, -1.0, 30)
    # the last: a whole turn of the shoulders, and he waits with it
    e = cut(3.12, 2.52, dict(hips=(.3, -1.15, .5), root=(12, -70, 0), waist=(8, -42, 0), neck=(-8, 104, 0), grip=(2.4, 4.5, 1.6), point=(.15, .0, .99), edge=(-1, 0, .1), pole=(.7, -.4, .6), lh=(-.5, 4.8, -1.9), along=(.3, 0, -1), lpole=(-1, -.6, .1)),
            dict(grip=(.75, 4.1, -2.6), point=(-.1, -.02, -.99), edge=(-1, 0, 0)), dict(grip=(-1.25, 4.7, -.9), point=(-.85, .2, .48), edge=(-.45, 0, -.9), pole=(.5, -1, .2)), "l", 2.6, -1.35, 52)
    m.k(e + 26, "out", hips=(-.15, -1.40, -.55), grip=(-1.3, 4.9, -.5), root=(18, 56, -6))
    for i, f in enumerate((a, b, c_, d, e)):
        m.mark(f"hit{i + 1}", f + 5)
    m.mark("release", a).mark("trail_on", a).mark("trail_off", e + 14).mark("recover", F(3.55))
    m.k(F(3.75), "linear", hips=(-.13, -1.3, -.5), root=(17, 50, -5), waist=(10, 36, -4), neck=(-10, -74, 0), grip=(-1.25, 4.7, -.65), point=(-.85, .1, .5), lh=(-1.8, 4.2, .8))
    m.heel("r", (e, 0), (e + 6, 38), (F(3.7), 38), (F(3.9), 0))
    m.guard(m.n)
    home(m, F(3.95), F(4.55), 0, z[0], "r")
    return m


def flinch(name, way):
    """A jerk of the chest and the head, the guard never comes down."""
    m = begin(name, .35)
    fx, fz = way
    m.k(2, "out", hips=(.10 * fx, -.30, .16 * fz), root=(3 - 7 * fz, -18, 6 * fx), waist=(3 - 14 * fz, 6 + 10 * fx, 8 * fx), neck=(2 + 14 * fz, 11 - 14 * fx, 6 * fx),
        grip=(1.55 + .25 * fx, 3.65, -1.45 + .35 * fz), lh=(-1.40, 3.6, -.35 + .35 * fz))
    m.k(8, "out", waist=(3 - 7 * fz, 6 + 4 * fx, 4 * fx), neck=(2 + 5 * fz, 11 - 5 * fx, 2 * fx))
    m.guard(m.n)
    return m


def stagger():
    m = begin("stagger", .80)
    m.k(5, "out", hips=(.15, -.45, .55), root=(-12, -30, 8), waist=(-18, -6, 10), neck=(20, 22, -8), grip=(2.7, 4.6, -.2), point=(.7, .1, -.7), edge=(.7, -.1, .7), lh=(-2.1, 4.6, -.6), along=(-.6, -.4, -.4), lpole=(-.4, -1, .4))
    m.step("r", 3, 16, .35, 1.55, -40, .3)
    m.k(20, "out", hips=(.10, -.80, .45), root=(10, -26, 2), waist=(12, 0, 3), neck=(-4, 18, 0), grip=(2.3, 3.0, -.9))
    m.guard(m.n)
    m.step("r", 30, 46, .10, .42, -30, .3)
    return m


KNELT = dict(hips=(.0, -2.02, .25), root=(8, -8, 0), waist=(19, -4, 5), neck=(32, -10, 4), grip=(2.05, 1.30, -1.05), point=(.30, -.22, -.93), edge=(1, 0, .3), pole=(1, .1, .5),
             lh=(-.62, 2.25, -1.45), along=(.1, -1, -.2), lpole=(-1, -.3, .2))


def knee_down(m, at, end):
    """One knee to the ground, the right one."""
    m.step("r", at, end - 6, .30, 1.85, -18, .25)
    m.step("l", at + 2, end - 10, -.20, -1.15, 12, .2)
    m.heel("r", (at, 0), (end - 4, 68))


def kneel():
    """Posture broken: drops in a third of a second and hangs there, breathing hard, for as long as the window lasts."""
    m = begin("kneel", 5.0)
    m.k(6, "out", hips=(.05, -.7, .5), root=(-10, -24, 8), waist=(-14, -4, 10), neck=(16, 16, -8), grip=(2.6, 4.0, -.2), lh=(-2.0, 4.2, -.4))
    knee_down(m, 4, 26)
    m.k(22, "in", **KNELT)
    m.k(30, "out", hips=(0, -2.12, .25), waist=(24, -4, 5), neck=(38, -10, 4))
    for i, f in enumerate(range(54, m.n, 54)):
        up = f - 24
        m.k(up, "inout", waist=(14, -4, 4), neck=(24, -8, 4), hips=(0, -1.99, .25), grip=(2.05, 1.38, -1.05))
        m.k(f, "inout", waist=(22, -4, 5), neck=(36, -12, 5), hips=(0, -2.07, .25), grip=(2.05, 1.28, -1.05))
    m.mark("down1", 22)
    return m


def rise():
    m = Move("rise", .9)
    m.start = {"r": (.30, 1.85, -18), "l": (-.20, -1.15, 12)}
    m.k(0, **KNELT)
    m.heel("r", (0, 68), (20, 40), (34, 0))
    m.k(14, "in", hips=(0, -2.10, .2), waist=(26, -4, 4), neck=(30, -8, 3))
    m.k(30, "out", hips=(.05, -.80, 0), root=(12, -14, 0), waist=(8, 2, 0), neck=(-2, 12, 0), grip=(2.0, 3.0, -1.2), point=(.05, -.45, -.89), edge=(0, .9, -.44), lh=(-1.4, 3.2, -.6))
    m.guard(m.n)
    m.step("r", 24, 44, .10, .42, -30, .5)
    m.step("l", 34, 52, -.04, -.62, 6, .25)
    return m


def change():
    """To phase 2: kneels as if beaten, the left hand takes the wraps and tears them off, the root drags him up, the helm
    bursts and he roars. The game swaps the meshes at tear1 and burst1."""
    m = begin("roar2", 3.6, 2)
    knee_down(m, F(.05), F(.55))
    m.k(F(.45), "in", **{**KNELT, "grip": (2.0, 1.25, -1.1)})
    m.k(F(.80), "inout", waist=(24, -8, 5), neck=(40, -10, 4))
    # the free hand crosses to the sick arm
    m.k(F(1.12), "out", lh=(.95, 3.9, -1.25), along=(.9, -.2, -.3), lpole=(-.5, -.8, -.4), waist=(20, -34, 6), neck=(22, -20, 6), grip=(1.9, 2.3, -1.3), point=(.2, -.9, -.4))
    m.k(F(1.36), "linear", lh=(1.10, 3.7, -1.3), waist=(22, -38, 6))
    tear = F(1.48)
    m.k(tear, "strike", lh=(-2.45, 5.6, .2), along=(-.9, .3, .2), lpole=(-.3, -1, .4), waist=(6, 20, -6), neck=(4, 10, -4), hips=(-.1, -1.75, .25))
    m.mark("tear1", F(1.40))
    # the arm moves by itself: up, and he is pulled after it
    m.k(F(1.72), "out", grip=(2.2, 4.2, -1.5), point=(.1, -.99, -.1), edge=(1, 0, 0), waist=(16, -14, 0), neck=(30, 0, 8), lh=(-1.9, 3.0, -.3), along=(-.2, -1, 0))
    m.heel("r", (F(1.8), 68), (F(2.05), 0))
    m.k(F(2.18), "in", grip=(1.9, 7.9, -.2), point=(.15, .95, .28), edge=(1, 0, 0), pole=(1, -.2, .2), hips=(.2, -.25, .1), root=(-8, -8, 8), waist=(-12, -8, 12), neck=(26, 4, 14), lh=(-1.7, 3.6, .2))
    m.step("r", F(1.88), F(2.14), .55, .65, -30, .5)
    m.step("l", F(2.2), F(2.42), -.65, -.75, 18, .4)
    burst = F(2.5)
    m.k(burst - 8, "inout", waist=(26, 0, 0), neck=(34, 0, 0), hips=(0, -1.0, .1), root=(14, -6, 0), grip=(1.9, 6.2, -1.4), lh=(-1.6, 4.0, -.8))
    m.k(burst + 3, "strike", hips=(0, -.55, .15), root=(-10, 0, 0), waist=(-22, 0, 0), neck=(-24, 0, 0), grip=(3.2, 6.4, .5), point=(.75, .62, .22), edge=(.5, -.77, .4), pole=(.5, -1, .3),
        lh=(-2.7, 5.7, .4), along=(-.9, .1, .2), lpole=(-.3, -1, .4))
    for i in range(10):
        f = burst + 5 + i * 4
        j = .5 if i % 2 else -.5
        m.k(f, "linear", neck=(-24 + 3 * j, 4 * j, 3 * j), waist=(-23 + 1.5 * j, 2 * j, 0), grip=(3.2 + .06 * j, 6.4 + .08 * j, .5))
    m.mark("burst1", burst).mark("roar1", burst + 3).mark("release", F(1.36))
    m.k(F(3.15), "linear", hips=(0, -.55, .15), root=(-9, 0, 0), waist=(-20, 0, 0), neck=(-22, 0, 0), grip=(3.15, 6.3, .45), lh=(-2.65, 5.6, .4))
    m.guard(m.n)
    m.step("r", F(3.1), F(3.35), .10, .42, -30, .35)
    m.step("l", F(3.3), F(3.55), -.04, -.62, 6, .25)
    return m


def pinned():
    """Held on the player's blade: arched over it, the sword hand dragging, small struggles."""
    m = Move("pinned", 1.0, loop=True)
    m.start = {"r": (.30, 1.85, -18), "l": (-.20, -1.15, 12)}
    base = {**KNELT, "hips": (0, -1.95, .35), "root": (-10, -4, 0), "waist": (-16, 0, 4), "neck": (34, -6, 6), "grip": (2.35, 1.6, -.5), "lh": (-.20, 3.35, -1.15), "along": (.9, -.2, -.5), "lpole": (-1, -.6, .3)}
    m.k(0, **base)
    m.k(18, "inout", waist=(-20, 4, 5), neck=(40, -10, 8), hips=(.04, -1.9, .38), lh=(-.15, 3.45, -1.2))
    m.k(40, "inout", waist=(-13, -3, 3), neck=(30, -2, 4), hips=(-.03, -1.99, .33))
    m.k(60, "inout", **base)
    m.heel("r", (0, 68))
    m.heel("l", (0, 0))
    return m


def death(name, seconds):
    """The arm goes first. He looks at the empty hand, sits down against the stone behind him and nods."""
    full = seconds > 2
    m = begin(name, seconds, 2)
    k = 1.0 if full else .36

    def t(s):
        return F(s * k)
    m.k(t(.35), "out", hips=(.05, -.55, .25), root=(-6, -20, 4), waist=(-10, 0, 6), neck=(14, 14, 0), grip=(2.4, 3.2, -.6), point=(.2, -.95, -.25), edge=(1, 0, 0))
    m.step("r", t(.3), t(.8), .45, 1.05, -30, .3)
    m.k(t(1.0), "inout", hips=(0, -1.35, .30), root=(16, -10, 0), waist=(20, -10, 0), neck=(34, -20, 0), grip=(1.55, 3.2, -1.7), point=(.1, -.99, -.1), lh=(-.7, 3.0, -1.6), along=(.6, -.6, -.6))
    m.k(t(1.5), "linear", neck=(38, -24, 3), grip=(1.45, 3.35, -1.75))
    # down to sit
    m.step("l", t(1.5), t(1.9), -.55, -1.55, 26, .35)
    m.step("r", t(1.75), t(2.15), .60, -.95, -26, .4)
    m.k(t(2.3), "in", hips=(0, -3.30, .55), root=(-20, 4, 0), waist=(-4, 0, 4), neck=(20, -8, 3), grip=(2.3, .55, -.4), point=(.4, -.05, -.92), edge=(1, 0, .4), pole=(1, .2, .4), lh=(-.9, 1.3, -.9), along=(.5, -.4, -.7), lpole=(-1, .1, .3))
    m.k(t(2.45), "out", hips=(0, -3.40, .55), root=(-23, 4, 0), waist=(4, 0, 4), neck=(30, -8, 3))
    if full:
        m.k(F(3.0), "inout", waist=(0, 2, 5), neck=(6, -4, 2))
        m.k(F(3.45), "inout", neck=(24, -4, 2))
        m.k(F(3.95), "inout", neck=(12, -6, 4), waist=(6, 0, 7))
        m.mark("nod1", F(3.45))
        m.planted = (t(1.0), m.n, 1)
    m.mark("fall1", t(2.3))
    m.note["skid"] = True
    return m


def stance(rg, side, turned, x=0.0, z=0.0, yaw=0.0):
    """A foot's place when the whole man stands turned: offsets from rest in the world."""
    ball = rest_ball(rg, side)
    to = R.ry(math.radians(turned)).turn(R.add(ball, (x, 0, z)))
    return to[0] - ball[0], to[2] - ball[2], yaw + turned


def wake(rg):
    """Back to the stair, looking at the shrine. Only the head comes round first, then the man, a warden's salute, and
    the sick arm drags him into guard by itself."""
    m = Move("wake", 6.2)
    at = lambda side, turned: stance(rg, side, turned, 0, 0, -8 if side == "r" else 8)
    m.start = {s: at(s, -180) for s in "rl"}
    rest = dict(turn=(-180,), hips=(0, -.05, 0), root=(0, 0, 0), waist=(3, 0, 0), neck=(14, 0, 0), grip=(1.75, 3.35, -.75), point=(.22, -.60, -.77), edge=(0, .79, -.61), pole=(.8, -.2, .6),
                lh=(-1.25, 3.0, -.15), along=(.05, -1, -.05), lpole=(-.8, -.2, .6), two=(0,))
    m.k(0, **rest)
    for f, up in ((50, 1), (96, 0), (150, 1), (196, 0)):
        m.k(f, "inout", hips=(0, -.05 - .07 * up, 0), waist=(3 - 2.5 * up, 0, 0), grip=(1.75, 3.35 + .08 * up, -.75))
    m.k(100, "inout", neck=(14, 0, 0))
    m.k(150, "inout", neck=(-2, 96, 0), waist=(2, 10, 0))
    m.k(196, "linear", neck=(-2, 98, 0), waist=(1, 12, 0), turn=(-180,))
    m.k(240, "inout", turn=(-70,), neck=(0, 40, 0), hips=(0, -.35, 0), waist=(4, 16, 0))
    m.k(280, "out", turn=(0,), neck=(0, 0, 0), hips=(0, -.12, 0), waist=(2, 0, 0))
    m.step("r", 200, 226, *at("r", -115), .4).step("l", 218, 248, *at("l", -55), .45)
    m.step("r", 242, 268, *at("r", 0), .35).step("l", 262, 286, *at("l", 0), .3)
    salute = dict(grip=(.25, 4.75, -1.75), point=(0, 1, -.04), edge=(1, 0, 0), pole=(1, -.7, .2), lh=(-.45, 4.85, -1.0), along=(1, .25, -.1), lpole=(-1, -.6, .1), neck=(0, 0, 0), root=(0, 0, 0))
    m.k(298, "inout", **salute)
    m.k(316, "inout", neck=(20, 0, 0), waist=(10, 0, 0))
    m.k(336, "linear", **{**salute, "neck": (20, 0, 0), "waist": (10, 0, 0), "hips": (0, -.12, 0), "turn": (0,), "two": (0,)})
    # the arm moves first and the rest of him is pulled after it
    m.k(344, "strike", grip=(3.4, 4.6, .2), point=(.75, -.25, .6), edge=(0, 1, .3), pole=(.5, -1, .4))
    m.k(350, "out", hips=(.45, -.45, .1), root=(8, -38, -10), waist=(6, -16, -8), neck=(8, -52, 6), lh=(-1.7, 4.6, -.2))
    m.guard(m.n)
    m.step("r", 346, 364, STAND["r"][0], STAND["r"][1], STAND["r"][2], .3).step("l", 352, 368, *STAND["l"], .2)
    m.mark("look1", 150).mark("salute1", 316).mark("pull1", 344)
    return m


LAST = dict(hips=(0, -.62, .05), root=(9, -26, 0), waist=(13, 6, 0), neck=(-12, 18, 0), grip=(.95, 3.75, -1.95), point=(-.16, .12, -.98), edge=(0, .99, .12), pole=(.8, -.6, .3), two=(1,))


def bind():
    """The last form: the last bandage goes round the hilt and the wrist, twice, and is pulled tight."""
    m = begin("roar3", 2.6, 2)
    front = dict(hips=(0, -.45, 0), root=(8, -6, 0), waist=(12, -4, 0), neck=(26, -8, 0), grip=(.35, 4.0, -2.05), point=(-.45, -.35, -.82), edge=(0, .92, -.39), pole=(.8, -.5, .4))
    m.k(F(.35), "out", **front, lh=(-.7, 4.0, -1.5), along=(1, 0, -.4), lpole=(-1, -.6, .1))
    ring = [(1.25, 4.55, -1.75), (.85, 4.6, -2.45), (.45, 3.55, -2.3), (.85, 3.45, -1.6)]
    for i in range(9):
        m.k(F(.45) + i * 7, "linear", lh=ring[i % 4])
    tie = F(1.5)
    m.k(tie, "strike", lh=(-1.9, 4.9, -1.2), along=(-.6, .5, -.6), grip=(.55, 3.8, -2.0), neck=(18, 4, 0), waist=(8, 10, 0))
    m.k(tie + 8, "out", lh=(-2.1, 5.05, -1.0))
    m.k(F(1.85), "inout", lh=(-1.5, 4.6, -1.0))
    m.k(F(2.05), "inout", two=(0,))
    m.k(m.n, "inout", **LAST)
    m.mark("tie1", tie)
    return m


def idle_last():
    m = idle("idle_last", 2.0, 2, heavy=2.2, base=LAST)
    m.keys["two"] = [(0, (1,), "linear")]
    return m


def walk_last():
    m = gait("walk_last", 1.0, (0, -1), 5.0, .60, .45, -.70)
    m.phase = 2
    for c in ("grip", "point", "edge", "pole", "two"):
        m.keys[c] = [(0, LAST[c], "linear")]
    m.keys["root"] = [(f, (v[0] + 7, v[1] - 8, v[2]), e) for f, v, e in m.keys["root"]]
    return m


def draw():
    """The draw cut: the blade is put away at the hip, one foot forward, and he does not move. Then all of it at once."""
    m = begin("attack_draw", 3.4)
    away = dict(hips=(-.15, -.95, .15), root=(16, 34, -3), waist=(14, 24, -3), neck=(-20, -56, 0), grip=(-.75, 3.35, -.95), point=(-.30, -.28, .91), edge=(0, .96, .29), pole=(.9, -.3, -.3),
                lh=(-1.45, 3.15, -.25), along=(.3, -.5, -.8), lpole=(-1, -.2, .5))
    m.k(F(.18), "out", grip=(.6, 4.6, -2.1), point=(-.9, .1, -.4), edge=(0, 1, 0))
    m.k(F(.55), "out", **away)
    r = F(1.60)
    m.k(F(1.30), "linear", **{**away, "hips": (-.16, -1.0, .18)})
    m.k(r, "linear", **{**away, "hips": (-.17, -1.04, .20)})
    m.step("r", F(.12), F(.42), -.05, -1.15, -16, .3)
    m.step("r", r - 2, r + 6, .05, -4.6, -16, .2)
    m.step("l", r + 2, r + 12, -.20, -3.15, 20, .15)
    m.move(r, r + 8, 0, -3.0)
    m.k(r + 5, "strike", grip=(.35, 4.25, -2.6), point=(-.12, 0, -.99), edge=(.99, 0, -.12), pole=(1, -.6, 0))
    m.k(r + 10, "out", grip=(2.75, 4.7, -.7), point=(.86, .12, .50), edge=(.5, 0, -.86), pole=(.6, -1, .3))
    m.k(r + 5, "in", hips=(.05, -1.15, -.45), root=(12, -16, 3), waist=(8, -20, 3), neck=(-10, 24, 0), lh=(-1.9, 3.6, .9), along=(-.4, -.6, .7))
    m.k(r + 20, "out", hips=(.15, -1.2, -.48), root=(10, -38, 5), waist=(4, -28, 4), neck=(-6, 62, 0), grip=(2.9, 4.9, -.35))
    m.k(F(2.55), "linear", hips=(.14, -1.15, -.45), root=(10, -35, 4), waist=(4, -26, 4), neck=(-6, 58, 0), grip=(2.85, 4.8, -.4), point=(.86, .10, .5), lh=(-1.8, 3.5, .8))
    m.mark("release", r).mark("glint1", F(1.30)).mark("hit1", r + 5).mark("trail_on", r).mark("trail_off", r + 14).mark("recover", F(2.55))
    m.guard(m.n)
    home(m, F(2.7), F(3.35), 0, -3.0, "r")
    return m


def farewell():
    """Two dragging steps back to where he stood watch, short of it on one knee. The blade will not go up any more: the
    arm leaves it standing and he sits down beside it."""
    m = Move("death_full", 6.4, 2)
    m.guard(0)
    m.note.update(inroot=True, skid=True)
    m.k(20, "out", hips=(.05, -.55, .25), root=(-6, -20, 4), waist=(-10, 0, 6), neck=(14, 14, 0), grip=(2.4, 3.2, -.8), point=(.3, -.55, -.78), edge=(0, .82, -.57))
    drag = dict(root=(14, -8, 0), waist=(18, -6, 0), neck=(16, 8, 0), grip=(2.1, 2.9, -.9), point=(.2, -.5, .84), edge=(0, .86, .5), lh=(-1.2, 3.2, -.6), along=(.2, -1, -.2), pole=(.8, -.3, .5))
    m.k(48, "inout", **drag, hips=(.10, -.75, 0))
    m.k(72, "inout", hips=(-.14, -.60, 0), neck=(20, 2, 0), waist=(22, -12, 0))
    m.k(100, "inout", hips=(.14, -.85, 0), neck=(8, 8, 0), waist=(16, 0, 0))
    m.move(30, 118, 0, -2.0)
    m.step("r", 32, 58, .12, -1.0, -22, .18).step("l", 70, 98, -.12, -2.75, 8, .14)
    # short of it: the knee gives
    knee = {**KNELT, "waist": (14, -4, 3), "neck": (20, -6, 3), "grip": (1.9, 2.0, -1.3), "point": (.15, -.40, -.90), "edge": (1, 0, .17)}
    knee["hips"] = (0, -2.02, .25)
    m.step("r", 112, 132, .30, -.15, -18, .2).step("l", 114, 128, -.20, -3.15, 12, .12)
    m.heel("r", (114, 0), (132, 68))
    m.k(134, "in", **{k: v for k, v in knee.items()})
    m.k(142, "out", hips=(0, -2.14, .25))
    # the salute he tries
    m.k(152, "inout", grip=(1.6, 2.2, -1.5), neck=(10, -4, 0), waist=(10, -4, 2))
    lift = dict(grip=(.55, 4.3, -1.75), point=(0, .99, -.12), edge=(1, 0, 0), pole=(1, -.7, .2), neck=(-4, 0, 0), waist=(2, -4, 0))
    m.k(186, "out", **lift)
    for f, j in ((192, 1), (198, -1), (204, 1), (210, -1)):
        m.k(f, "linear", grip=(.55 + .08 * j, 4.2 - .1 * (f - 186) / 12, -1.75), point=(.05 * j, .99, -.12))
    down = (.0, -1, -.06)
    m.k(232, "in", grip=(1.35, 3.55, -2.0), point=down, edge=(1, 0, 0), neck=(28, -10, 4), waist=(20, -6, 4))
    let = 236
    m.planted = (let, m.n, 1)
    m.k(let, "linear", grip=(1.35, 3.5, -2.0), point=down, lh=(-.62, 2.25, -1.45))
    # the arm lets go by itself
    m.k(256, "out", grip=(2.7, 3.0, -.9), point=(.4, -.9, -.2), neck=(10, -52, 4))
    m.k(270, "inout", grip=(2.6, 2.2, -.7))
    sit = dict(hips=(0, -3.30, .55), root=(-20, 4, 0), waist=(-4, 0, 4), neck=(18, -10, 3), grip=(2.3, .55, -.4), point=(.4, -.05, -.92), edge=(1, 0, .4), pole=(1, .2, .4), lh=(-.9, 1.3, -.9), along=(.5, -.4, -.7), lpole=(-1, .1, .3))
    m.heel("r", (270, 68), (290, 0))
    m.step("l", 262, 288, -.55, -3.55, 26, .3).step("r", 278, 300, .60, -2.95, -26, .35)
    m.k(304, "in", **sit)
    m.k(314, "out", hips=(0, -3.40, .55), root=(-23, 4, 0), waist=(4, 0, 4), neck=(30, -10, 3))
    m.k(336, "inout", neck=(4, -30, 2), waist=(0, 2, 5))
    m.k(356, "inout", neck=(26, -28, 2))
    m.k(376, "inout", neck=(14, -22, 4), waist=(6, 0, 7))
    m.note["side"] = (276, 316)
    m.mark("knee1", 134).mark("salute1", 186).mark("let1", let).mark("fall1", 304).mark("nod1", 356)
    return m


# where he goes once the last blow is in: back and round, never a long stand in front of the player
EXITS = {"attack_leaves": (6.0, 5.0), "attack_thrust": (-6.0, 3.0), "attack_leap": (0.0, 0.0), "attack_sidecut": (0.0, 0.0),
         "attack_backcut": (-5.0, 3.0), "attack_riposte": (5.0, 4.0), "attack_slam": (-6.0, 4.0), "attack_roots": (6.0, 2.0),
         "attack_flurry": (-6.0, 6.0), "attack_draw": (6.0, 4.0)}


def away(m):
    if m.name not in EXITS:
        return m
    dx, dz = EXITS[m.name]
    last = max(at for name, at in m.marks.items() if name.startswith("hit"))
    keep, a, b = last + F(.30), last + F(.34), last + F(.72)
    m.n = last + F(1.0)
    for c in m.keys:
        m.keys[c] = [k for k in m.keys[c] if k[0] <= keep]
    for side in "rl":
        m.steps[side] = [step for step in m.steps[side] if step[0] < last + 6]
        m.heels[side] = [h for h in m.heels[side] if h[0] <= keep]
        if m.heels[side]:
            m.heel(side, (a, 0))
    m.travel = [t for t in m.travel if t[0] <= last + 6]
    gone = m.gone(m.n)
    for side, late in (("r", 0), ("l", 3)):
        x, z, yaw = STAND[side]
        m.step(side, a + late, b + late, x + gone[0] + dx, z + gone[2] + dz, yaw, .5)
    m.move(a, b, dx, dz)
    m.marks = {name: min(at, m.n - 2) for name, at in m.marks.items()}
    m.guard(m.n)
    return m


def all_moves(rg):
    moves = [
        idle("idle", 3.2), idle("ready", 2.4),
        held_guard(),
        gait("walk", 1.1, (0, -1), 5.0, .58, .55, -.42),
        gait("walk_back", 1.1, (0, 1), 4.0, .62, .45, -.45),
        gait("walk_left", .8, (-1, 0), 4.0, .62, .42, -.50),
        gait("walk_right", .8, (1, 0), 4.0, .62, .42, -.50),
        gait("run", .66, (0, -1), 17.0, .28, 1.3, -.62, run=True),
        leaves(), thrust(), slam(), leap(), roots(),
        evade("attack_sidecut", -4.0, 0.0, True), evade("attack_backcut", 0.0, 4.5, True),
        riposte(), parry(), grab(), flurry(),
        flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
        stagger(), kneel(), rise(), change(), pinned(), death("death", .9), farewell(),
        wake(rg), bind(), idle_last(), walk_last(), draw(),
    ]
    return [away(m) for m in moves]


# ---------------------------------------------------------------- out

def store(m, frames):
    marks = dict(m.marks)
    if "stride" in m.note:
        marks["stride"] = m.note["stride"]
    every = {k for f in frames for k in f}
    names = [{k: f.get(k) or CF() for k in every} for f in frames]
    raw = S.store(m.name, names, marks)
    if m.planted:
        flat = []
        for i in range(0, len(frames), 2):
            p = (frames[i].get("RightGrip") or CF()).p
            flat += [i] + [round(c * 1000) for c in p]
        raw["at"] = {"RightGrip": flat}
    return raw


def write(raws):
    files = S.files("vaelith", {k: {x: y for x, y in v.items() if x != "at"} for k, v in raws.items()})
    total = 0
    for name, text in files.items():
        text = text.replace("generated by art/mobs/animate.py from", "generated by")
        for clip, raw in raws.items():
            head = f"\t{clip} = {{\n"
            if "at" in raw and head in text:
                line = "\t\tat = { RightGrip = { " + ", ".join(map(str, raw["at"]["RightGrip"])) + " } },\n"
                text = text.replace(head, head + line, 1)
        with open(os.path.join(ROOT, "src", "shared", "Data", "MobClips", name + ".luau"), "w", newline="\n") as f:
            f.write(text)
        total += len(text)
    return list(files), total


def strips(solved, rg, names):
    """Hands the 12 frames of each clip to Blender as part transforms."""
    job = []
    for m, frames, gone in solved:
        if names and m.name not in names:
            continue
        picks = [round(i * m.n / 11) for i in range(12)]
        hits = sorted(at for k, at in m.marks.items() if k.startswith("hit"))
        for h in hits[:6]:
            # the blow itself is always one of the twelve
            i = min(range(1, 11), key=lambda i: abs(picks[i] - h) + (100 if picks[i] in hits else 0))
            picks[i] = h
        picks.sort()
        shots = []
        for f in picks:
            parts = rg.parts(frames[f])
            g = gone[f]
            shots.append(dict(t=f / FPS, hit=f in hits, parts={p: [list(c.x), list(c.y), list(c.z), list(R.add(c.p, g))] for p, c in parts.items() if p != "HumanoidRootPart"}))
        job.append(dict(name=m.name, phase=m.phase, shots=shots))
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    path = os.path.join(HERE, "work", "vaelith_strips.json")
    with open(path, "w") as f:
        json.dump(job, f)
    import build
    build.blender(os.path.abspath(__file__), [build.windows(path)], keep=("mob ", "!!", "sheet "))
    for one in job:
        from_png(one["name"])


def from_png(name):
    png = os.path.join(REVIEW, name + ".png")
    if os.path.exists(png) and "bpy" not in sys.modules:
        from PIL import Image
        Image.open(png).convert("RGB").save(png[:-4] + ".jpg", quality=88)
        os.remove(png)


# the heavy blows as the player meets them: a third into the warning and at the end of it
WARNINGS = (("leaves 1st", "attack_leaves", .23, .55), ("thrust", "attack_thrust", .31, .75), ("leap", "attack_leap", .46, 1.05),
            ("slam", "attack_slam", .34, .85), ("leaves 3rd", "attack_leaves", 1.53, 2.08), ("flurry 3rd", "attack_flurry", 1.35, 1.78),
            ("draw cut", "attack_draw", .55, 1.55))


def black(solved, rg):
    rows = []
    for title, name, a, b in WARNINGS:
        m, frames, _ = next(one for one in solved if one[0].name == name)
        for t in (a, b):
            parts = rg.parts(frames[F(t)])
            rows.append(dict(t=t, title=title, phase=m.phase, parts={p: [list(c.x), list(c.y), list(c.z), list(c.p)] for p, c in parts.items() if p != "HumanoidRootPart"}))
    path = os.path.join(HERE, "work", "vaelith_black.json")
    with open(path, "w") as f:
        json.dump([dict(name="warnings_black", black=True, shots=rows)], f)
    import build
    build.blender(os.path.abspath(__file__), [build.windows(path)], keep=("mob ", "!!", "sheet "))
    from_png("warnings_black")


def render(path):
    import bpy
    import numpy as np
    from mathutils import Matrix

    import look
    import stage
    import vaelith
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "vaelith", "vaelith.blend"))
    with open(path) as f:
        job = json.load(f)
    body = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
    stage.studio(False)
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    os.makedirs(REVIEW, exist_ok=True)

    def wear(shot):
        for name, (x, y, z, p) in shot["parts"].items():
            if name in body:
                m = Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))
                body[name].matrix_world = swap @ m @ swap.inverted()
        bpy.context.view_layer.update()
    if job[0].get("black"):
        ink = bpy.data.materials.new("ink")
        ink.use_nodes = True
        nodes = ink.node_tree.nodes
        flat = nodes.new("ShaderNodeEmission")
        flat.inputs[0].default_value = (0, 0, 0, 1)
        ink.node_tree.links.new(flat.outputs[0], next(n for n in nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
        for o in body.values():
            o.data.materials.clear()
            o.data.materials.append(ink)
        for o in bpy.context.scene.objects:
            if o.name == "ground":
                o.hide_render = True
        world = bpy.context.scene.world
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value, bg.inputs[1].default_value = (.75, .73, .68, 1), 1.0
        # 40 studs off, a man of 8 studs stands about 155 pixels high
        box = np.array([(x, y, z) for x in (-8, 8) for y in (-2, 2) for z in (-.5, 12.5)])
        tiles = [[], []]
        for i, shot in enumerate(job[0]["shots"]):
            wear(shot)
            for o in body.values():
                o.hide_render = vaelith.hidden(o.name, shot["phase"] > 1)
            stage.frame(box, 0, 4, 330, 290)
            tiles[i % 2].append(stage.titled(look.shoot(330, 290), f"{shot['title']} {shot['t']:.2f} s"))
        stage.save([[stage.caption("from the front at 40 studs: a third into the warning above, its end below", 330 * len(tiles[0]), 44)]] + tiles,
                   os.path.join("vaelith_clips", job[0]["name"]))
        return
    for clip in job:
        vaelith.glow(clip["phase"] > 1)
        shown = [o for o in body.values() if not vaelith.hidden(o.name, clip["phase"] > 1)]
        for o in body.values():
            o.hide_render = o not in shown
        pts = []
        for shot in clip["shots"]:
            wear(shot)
            pts.append(stage.corners([o for o in shown if o.name != "Sword"]))
        pts = np.concatenate(pts)
        lo, hi = pts.min(0), pts.max(0)
        box = np.array([(x, y, z) for x in (lo[0] - 1, hi[0] + 1) for y in (lo[1] - 1, hi[1] + 1) for z in (0, hi[2] + 1)])
        rows = []
        for turn, title in ((90, "from his side"), (8, "from the front")):
            row = []
            for shot in clip["shots"]:
                wear(shot)
                stage.frame(box, turn, 6, 420, 380)
                row.append(stage.titled(look.shoot(420, 380), f"{shot['t']:.2f} s" + (" HIT" if shot["hit"] else "")))
            rows += [row[:6], row[6:]]
        stage.save([[stage.caption(f"{clip['name']}  (side above, front below)", 420 * 6, 44)]] + rows, os.path.join("vaelith_clips", clip["name"]))


def main(args):
    rg = rig()
    solved, raws, report = [], {}, {}
    only = [a for a in args if not a.startswith("-")]
    for m in all_moves(rg):
        if "--only" in args and m.name not in only:
            continue
        frames, gone = solve(m, rg)
        solved.append((m, frames, gone))
        got = measure(m, rg, frames, gone)
        report[m.name] = dict(seconds=m.n / FPS, phase=m.phase, marks={k: round(v / FPS, 3) for k, v in m.marks.items()},
                              travel=[(a / FPS, b / FPS, dx, dz) for a, b, dx, dz in m.travel], stride=m.note.get("stride"), **got)
        floor = " ".join(f"{p} {v:.2f}" for p, v in got["floor"].items())
        hits = "; ".join(f"{h['name']} {h['at']:.2f}s reach {h['reach']:.1f} arc {h['arc'][0]:.0f}..{h['arc'][1]:.0f} tip {h['speed']:.0f}/s" for h in got["hits"])
        low = min(rg.lowest(t, list(CLOAK)) for t in frames)
        print(f"cloak {m.name}: hinges {bends(rg, frames)} lowest {low:.2f}")
        print(f"blade {m.name}: {got['near'][0]:+.2f} {got['near'][1]} at {got['near'][2]:.2f}s")
        print(f"clip {m.name}: {m.n / FPS:.2f}s slide {got['slide']:.3f} tip max {got['top']:.0f} {hits}" + (f"  !! floor {floor}" if floor else ""))
        if "--dry" not in args:
            raws[m.name] = store(m, frames)
    if raws and "--only" not in args:
        names, size = write(raws)
        print(f"wrote {', '.join(names)}: {size} characters")
        with open(os.path.join(HERE, "work", "vaelith_clips.json"), "w") as f:
            json.dump(report, f, indent=1)
    if "--black" in args:
        black(solved, rg)
    if "--strips" in args:
        strips(solved, rg, only)


if __name__ == "__main__":
    if "--" in sys.argv:
        render(sys.argv[sys.argv.index("--") + 1])
    else:
        main(sys.argv[1:])
