"""Aurel's clips: a calm master. Stillness, then one exact blow. The way of writing a move follows clips_vaelith.py.

    python3 art/mobs/clips_aurel.py                  writes MobClips/aurel*.luau, prints the measures and the table rows
    python3 art/mobs/clips_aurel.py --strips [names] the same, then 12 frames of each clip from side and front

Poses are in skeleton space (art/mobs/pose_biped.py): +x his right, +y up, -z forward. Feet are written as offsets in the
world from where the clip began: the body's travel is taken off again, so a planted foot cannot slide. Frames are at 60.
The first phase holds the estoc in both hands, the second in the right with the left behind his back."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "out")
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))

import pose_biped as P  # noqa: E402
import reach as Reach  # noqa: E402
import skeleton as S  # noqa: E402

R = P.R
CF = S.CF
FPS = 60
BALL = .42
GRIP_B = (-1.47, -.02, 4.488)                        # Blender space, as in aurel.py
POINT_B = R.unit((0, -.90, -.44))
EDGE_B = R.unit((0, -.44, .90))
LONG = 6.98
GRIP_AT, BLADE = P.to_skeleton(GRIP_B), R.unit(P.to_skeleton(POINT_B))
TIP = R.add(GRIP_AT, R.mul(BLADE, LONG))
MANTLE = ("Mantle1", "Mantle2", "Mantle3", "Mantle4", "Mantle5")
CHAIN = ("TabardF2", "TabardB2")
CLOTH = ("TabardF", "TabardB") + CHAIN
SEAT_LEFT = (-3.4, 0, 1.1)                           # where the seat stands beside him: phase change


def rig():
    with open(os.path.join(OUT, "creatures", "aurel", "aurel.rig.json")) as f:
        card = json.load(f)
    with open(os.path.join(HERE, "work", "aurel.points.json")) as f:
        points = json.load(f)
    points = {k: v for k, v in points.items() if k != "HeadBurst"}
    joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
    return P.Biped(joints, points, weapon=dict(grip=GRIP_B, point=POINT_B, edge=EDGE_B),
                   cloth=dict(front="TabardF", back="TabardB"), hang=CHAIN, fore=("TabardF2",))


# ---------------------------------------------------------------- how a move is written

def unit(v):
    return R.unit(v)


GUARD = dict(hips=(0, -.14, 0), root=(2, -12, 0), waist=(2, 4, 0), neck=(6, 8, 0),
             grip=(.30, 5.55, -1.45), point=(.03, -.73, -.68), edge=(.72, .47, -.52), pole=(.9, -.35, .35),
             lh=(-1.55, 4.55, .10), along=(0, -1, -.1), lpole=(-.8, -.3, .6), two=(1,),
             full=(0,), air=(0,), spin=(0,))
# phase 2: one hand, the point out to the side and low, the left arm folded behind him
BEHIND = dict(lh=(-.30, 5.25, 1.05), along=(1, -.25, -.1), lpole=(-1, -.2, .5), two=(0,))
GUARD2 = {**GUARD, **BEHIND, "root": (2, -30, 0), "waist": (2, -6, 0), "neck": (5, 34, 0),
          "grip": (1.75, 4.95, -1.15), "point": (.22, -.62, -.75), "edge": (.9, 0, .28), "pole": (.8, -.4, .45)}
STAND = {"r": (.10, -.30, -10), "l": (-.14, .42, 24)}

EASE = {"linear": lambda x: x, "in": lambda x: x ** 2, "strike": lambda x: x ** 2.4, "out": lambda x: 1 - (1 - x) ** 2,
        "heavy": lambda x: 1 - (1 - x) ** 3, "inout": lambda x: x * x * (3 - 2 * x), "snap": lambda x: x ** 4}
UNIT = ("point", "edge", "along", "pole", "lpole")
SHOULDER = {"grip": (1.17, 7.9, .04), "lh": (-1.17, 7.9, .04)}
# how many frames a part of the body runs ahead of the blade: hips, then chest, then arm, then blade
LEAD = {"hips": 7, "root": 5, "waist": 3, "neck": 0, "grip": 1, "lh": 1, "full": 1}


class Move:
    def __init__(self, name, seconds, phase=1, loop=False, base=None):
        self.name, self.n, self.phase, self.loop = name, round(seconds * FPS), phase, loop
        self.base = {"full": (0,), "air": (0,), "spin": (0,), **(base or (GUARD2 if phase > 1 else GUARD))}
        self.keys = {c: [] for c in self.base}
        self.steps = {"r": [], "l": []}
        self.start = {s: STAND[s] for s in "rl"}
        self.heels = {"r": [], "l": []}
        self.travel = []            # (from, to, dx, dz) in frames and studs, what the server must do
        self.marks = {}
        self.extra = {}             # joint -> [(frame, (p, y, r))], turned by name
        self.carry = []             # (joint, from, to, lift, place(pose of parts) -> CF of the part in the world)
        self.drag = 1.0
        self.note = {}
        self.lie = None             # from this frame on the body is let down onto the floor

    def k(self, frame, ease="inout", **channels):
        # a hand written without saying so is not held at full reach
        if "grip" in channels:
            channels.setdefault("full", (0,))
        for c, v in channels.items():
            self.keys[c].append((frame, tuple(v), ease))
        return self

    def guard(self, frame, ease="inout", **changes):
        return self.k(frame, ease, **{**self.base, **changes})

    def joint(self, name, *keys):
        self.extra.setdefault(name, []).extend(keys)
        return self

    def step(self, side, a, b, x, z, yaw, high=.35):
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
            u = u * u * (3 - 2 * u)
            x, z = x + dx * u, z + dz * u
        return (x, 0.0, z)

    def value(self, c, f):
        keys = sorted(self.keys[c], key=lambda k: k[0]) or [(0, self.base[c], "inout")]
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
        return at[0], at[1], at[2], lift, _line(sorted(self.heels[side]), f, 0.0)


def _line(keys, f, before):
    if not keys or f < keys[0][0]:
        return before
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if a <= f < b:
            x = (f - a) / (b - a)
            x = x * x * (3 - 2 * x)
            return tuple(i + (j - i) * x for i, j in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * x
    return keys[-1][1]


def _turn(u, v, x):
    u, v = unit(u), unit(v)
    d = max(-1.0, min(1.0, R.dot(u, v)))
    w = math.acos(d)
    if w < 1e-4:
        return v
    if w > 3.12:
        v = unit(R.add(v, (.03, .05, .02)))
    return unit(R.add(R.mul(u, math.sin((1 - x) * w) / math.sin(w)), R.mul(v, math.sin(x * w) / math.sin(w))))


# ---------------------------------------------------------------- solving

def solve_frame(m, rg, f, drop=0.0):
    g = m.gone(f)
    val = lambda c: m.value(c, min(m.n, f + LEAD.get(c, 0)) if not m.loop else f)
    hips = val("hips")
    root, waist, neck = val("root"), val("waist"), val("neck")
    # the blow rings out through the body instead of stopping dead (docs/combat/study/PIPELINE.md)
    if m.name.startswith("attack_"):
        for name, h in m.marks.items():
            if name.startswith("hit") and name not in m.note.get("ghost", ()):
                root = (root[0] + ring(f, h, 5), root[1] + ring(f, h, 6), root[2])
                waist = (waist[0] + ring(f, h + 2, 4), waist[1] + ring(f, h + 2, 5), waist[2])
                neck = (neck[0] - ring(f, h + 3, 7), neck[1] - ring(f, h + 3, 5), neck[2])
    pose = dict(hips=(hips[0], hips[1] - drop, hips[2]), root=root, waist=waist, neck=neck,
                rhand=dict(grip=val("grip"), point=val("point"), edge=val("edge"), pole=val("pole")),
                lhand=dict(wrist=val("lh"), along=val("along"), pole=val("lpole")))
    full = val("full")[0]
    if full > 0:
        straighten(rg, pose, full)
    for name, keys in m.extra.items():
        pose[name] = _line(sorted(keys), f, (0, 0, 0))
    wanted = {}
    for side, key in (("r", "rfoot"), ("l", "lfoot")):
        x, z, yaw, lift, heel = m.foot(side, f)
        local = (x - g[0], z - g[2])
        pose[key] = dict(x=local[0], z=local[1], yaw=yaw, lift=lift, heel=heel)
        wanted[side] = (local, lift)
    turns = rg.solve(pose)
    two = m.value("two", f)[0]
    if two > 0:
        other = rg.solve({**pose, "lhand": dict(on=-.50, pole=(-.8, -.6, .2))})
        for j in ("LeftShoulder", "LeftElbow", "LeftWrist"):
            turns[j] = R.from_quat(R.slerp(turns[j].quat(), other[j].quat(), min(two, 1)))
    # a leap and a full turn carry the whole body, legs and all, so they are laid over the finished pose
    air, spin = m.value("air", f)[0], m.value("spin", f)[0]
    if air or spin % 360:
        root = R.ry(math.radians(spin)) * turns["Root"]
        turns["Root"] = CF(R.add(root.p, (0, air, 0)), root.x, root.y, root.z)
    return turns, wanted


def ring(f, at, amp, tau=10.0, half=9.0):
    """A damped spring kicked at frame at."""
    t = f - at
    return 0.0 if t <= 0 else amp * math.exp(-t / tau) * math.sin(math.pi * t / half)


def straighten(rg, pose, full):
    """Moves the grip out along the arm, from where the shoulder really is in this pose."""
    torso = rg.parts({"Root": P.turn(pose["root"]).at(pose["hips"]), "Waist": P.turn(pose["waist"])})["UpperTorso"]
    hand = pose["rhand"]
    rot = rg.hand_rot(hand["point"], hand["edge"])
    wrist = R.add(hand["grip"], rot.turn(R.sub(rg.pivot["RightWrist"], rg.weapon["grip"])))
    sh, el, wr = (rg.pivot["Right" + n] for n in ("Shoulder", "Elbow", "Wrist"))
    length = R.size(R.sub(el, sh)) + R.size(R.sub(wr, el))
    out = Reach.stretched(torso.point(sh), wrist, length, full)
    hand["grip"] = R.add(hand["grip"], R.sub(out, wrist))


def grounded(m, f):
    return abs(m.value("air", f)[0]) < .01 and abs(m.value("spin", f)[0] % 360) < .5


def ball_of(rg, parts, side):
    name = {"r": "Right", "l": "Left"}[side]
    ankle = rg.pivot[name + "Ankle"]
    return parts[name + "Foot"].point((ankle[0], 0, ankle[2] - BALL))


def rest_ball(rg, side):
    ankle = rg.pivot[{"r": "Right", "l": "Left"}[side] + "Ankle"]
    return (ankle[0], 0, ankle[2] - BALL)


def solve(m, rg):
    """Every frame: joint turns and the body's travel."""
    drops = []
    for f in range(m.n + 1):
        # the hips give way where a leg would not reach its place
        d = 0.0
        while True:
            turns, wanted = solve_frame(m, rg, f, d)
            parts = rg.parts(turns)
            miss = 0.0
            for side, ((x, z), lift) in wanted.items():
                if lift < .01 and grounded(m, f):
                    want = R.add(rest_ball(rg, side), (x, 0, z))
                    got = ball_of(rg, parts, side)
                    miss = max(miss, math.hypot(got[0] - want[0], got[2] - want[2]))
            if miss < .02 or d > 1.2:
                break
            d += .05
        drops.append(d)
    n = len(drops)
    at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
    wide = [max(drops[at(i + j)] for j in range(-5, 6)) for i in range(n)]
    frames, gone = [], []
    for f in range(n):
        d = max(sum(wide[at(f + j)] for j in range(-5, 6)) / 11, drops[f])
        frames.append(solve_frame(m, rg, f, d)[0])
        gone.append(m.gone(f))
    follow(m, rg, frames, gone)
    drape(m, rg, frames, gone)
    for c in m.carry:
        carry(rg, frames, gone, m.n, *c)
    return frames, gone


def follow(m, rg, frames, gone):
    """Mantle and tabards: dragged behind what moves them and settling after, never into the floor."""
    #        joint, stiff, damping, looseness, least and most pitch (positive is forward)
    chain = (("TabardF", 130, 16, .45, -8, 40), ("TabardF2", 70, 10, .5, -12, 45), ("TabardB", 120, 15, .55, -40, 8), ("TabardB2", 65, 10, .4, -20, 15))
    n = len(frames)
    rounds = 3 if m.loop else 1
    state = {c[0]: [0.0, 0.0, 0.0, 0.0] for c in chain}      # pitch, its speed, roll, its speed
    history = {}
    for _ in range(rounds):
        for f in range(n - 1 if m.loop else n):
            parts = rg.parts(frames[f])
            prev = rg.parts(frames[f - 1] if f else frames[-2 if m.loop else 0])
            g, h = gone[f], gone[f - 1] if f else (gone[0] if not m.loop else R.sub(gone[0], R.sub(gone[-1], gone[-2])))
            for joint, stiff, damp, loose, least, most in chain:
                part = rg.parent_part[joint]
                tail = R.add(rg.pivot[joint], (0, -1.4, .1))
                now, was = R.add(parts[part].point(tail), g), R.add(prev[part].point(tail), h)
                vel = R.mul(R.sub(now, was), FPS)
                if m.loop:
                    vel = R.add(vel, m.note.get("speed", (0, 0, 0)))
                local = parts[part].rot().inv().turn(vel)
                want_p = max(least, min(most, (local[2] * 3.2 - abs(local[1]) * .7) * loose * m.drag))
                want_r = max(-18, min(18, -local[0] * 2.0 * loose * m.drag))
                s = state[joint]
                for i, want in ((0, want_p), (2, want_r)):
                    s[i + 1] += (stiff * (want - s[i]) - damp * s[i + 1]) / FPS
                    low, high = (least - 5, most + 5) if i == 0 else (-20, 20)
                    s[i] = max(low, min(high, s[i] + s[i + 1] / FPS))
                history[(f, joint)] = (s[0], s[2])
    for f in range(n):
        key = f if (not m.loop or f < n - 1) else 0
        turns = frames[f]
        for joint, *_ in chain:
            base = turns.get(joint) or CF()
            p, r = history[(key, joint)]
            if joint.startswith("TabardB") and m.note.get("seat"):
                p += ((82 if joint == "TabardB" else 0) - p) * _line(m.note.get("tuck", m.note.get("side", [])), f, 0.0)
            child = rg.child[joint]
            floor = _line(m.note.get("floor", []), f, 0.0) - .04
            turns[joint] = base * R.rx(math.radians(p)) * R.rz(math.radians(r))
            # a hem that would go under the floor is laid out along it: back behind him, forward for the front cloth
            lay = 9 if joint.startswith("TabardF") else -9
            for _ in range(10):
                if rg.lowest(turns, [child]) >= floor:
                    break
                p += lay
                turns[joint] = base * R.rx(math.radians(p)) * R.rz(math.radians(r))


# the mantle as one curve: degrees back from straight down as it hangs, how it lies when he is low and lower still,
# and how it goes out to his left beside the seat
HANG = (5, 4, 3, 3, 2)
# tried in this order, each clearing more than the last: the tail alone, the whole cloth leaning, then laid flat
CURLS = ((6, 8, 22, 60, 88), (22, 34, 44, 62, 88), (32, 60, 88, 90, 90), (55, 90, 90, 90, 90))
# seated: out over the arm of the chair and down beside it
SIDE, SWING = (35, 60, 20, 72, 90), (-75, -90, -90, -90, -90)
BEND = 35
# what trails: how much of the drag each length takes, and its spring
TRAIL = ((.45, 80, 12), (.75, 65, 10), (.95, 52, 8.5), (1.05, 42, 7), (1.1, 34, 6))
SOLID = ("UpperTorso", "LowerTorso", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot")
# the seat in its own place: half width, bottom, top, front, back (skeleton space)
SEAT_BOXES = ((1.75, 0, .76, -1.45, 1.45), (1.25, 0, 2.28, -1.05, 1.15), (1.3, 0, 5.8, .65, 1.15))


def cloth_model(rg):
    """Once: the places on each length that are tested, the body as boxes, and the angle each length was built at."""
    if hasattr(rg, "cloth_"):
        return rg.cloth_
    samples, built = [], []
    for i, j in enumerate(MANTLE):
        top = rg.pivot[j]
        pts = rg.points[rg.child[j]]
        end = rg.pivot[MANTLE[i + 1]] if i + 1 < len(MANTLE) else min(pts, key=lambda q: q[1])
        d = R.sub(end, top)
        built.append(math.degrees(math.atan2(d[2], -d[1])))
        lo, hi = min(q[0] for q in pts) + .15, max(q[0] for q in pts) - .15
        samples.append([(lo + (hi - lo) * a / 3, top[1] + d[1] * t, top[2] + d[2] * t) for t in (.3, .65, 1.0) for a in range(4)])
    boxes = {}
    for part in SOLID:
        axes = list(zip(*rg.points[part]))
        box = [[min(a), max(a)] for a in axes]
        if part.endswith("Torso"):
            box[0] = [max(box[0][0], -.85), min(box[0][1], .85)]
            box[2][1] = min(box[2][1], .55)
        boxes[part] = box
    rg.cloth_ = samples, built, boxes
    return rg.cloth_


def inside(rg, body, chain, gone, m, floor):
    """How many of the tested places are through the body, the floor or the seat."""
    samples, _, boxes = cloth_model(rg)
    bad = 0
    seat = m.note.get("seat")
    for i, (cf, pts) in enumerate(zip(chain, samples)):
        for q in pts:
            at = cf.point(q)
            # the raised floor is the step under the seat, beside it the cloth reaches the ground
            beside = seat and abs(at[0] + gone[0] - seat[0]) > 1.75
            if at[1] < (0 if beside else floor) - .04:
                bad += 1
                continue
            if seat:
                x, y, z = R.sub(R.add(at, gone), seat)
                if any(abs(x) < w and a < y < b and c < z < d for w, a, b, c, d in SEAT_BOXES):
                    bad += 1
                    continue
            for part, ((x0, x1), (y0, y1), (z0, z1)) in boxes.items():
                if i == 0 and part == "UpperTorso":
                    continue
                x, y, z = body[part].inv().point(at)
                if x0 < x < x1 and y0 < y < y1 and z0 - .9 < z < z1 - .04:
                    bad += 1
                    break
    return bad


def drape(m, rg, frames, gone):
    """Each length is aimed in the world, so the bend is shared and no hinge passes 35 degrees. Where it would cross the
    body, the floor or the seat, the whole curve swings further out until it lies clear."""
    n = len(frames)
    _, built, _ = cloth_model(rg)
    bodies = [rg.parts(t) for t in frames]
    neck = rg.pivot["Mantle1"]
    torso_part = rg.parent_part["Mantle1"]
    state = [[0.0, 0.0, 0.0, 0.0] for _ in MANTLE]
    history = [None] * n
    for _ in range(3 if m.loop else 1):
        for f in range(n - 1 if m.loop else n):
            now = R.add(bodies[f][torso_part].point(neck), gone[f])
            if f:
                was = R.add(bodies[f - 1][torso_part].point(neck), gone[f - 1])
            elif m.loop:
                was = R.add(bodies[-2][torso_part].point(neck), R.sub(gone[0], R.sub(gone[-1], gone[-2])))
            else:
                was = now
            vel = R.mul(R.sub(now, was), FPS)
            if m.loop:
                vel = R.add(vel, m.note.get("speed", (0, 0, 0)))
            ahead = bodies[f][torso_part].rot().turn((0, 0, -1))
            local = R.ry(math.atan2(-ahead[0], -ahead[2])).inv().turn(vel)
            back = max(-12.0, min(62.0, -local[2] * 3.4 + max(-local[1], 0) * 1.2)) * m.drag
            roll = max(-12.0, min(12.0, -local[0] * 1.5)) * m.drag
            for s, (share, stiff, damp) in zip(state, TRAIL):
                for i, want in ((0, back * share), (2, roll * share)):
                    s[i + 1] += (stiff * (want - s[i]) - damp * s[i + 1]) / FPS
                    s[i] = max(-20.0, min(75.0, s[i] + s[i + 1] / FPS))
            history[f] = [(s[0], s[2]) for s in state]
    if m.loop:
        history[n - 1] = history[0]

    def wear(f, curl):
        aside = _line(m.note.get("side", []), f, 0.0)
        body = bodies[f]
        rot = body[torso_part].rot()
        ahead, down = rot.turn((0, 0, -1)), rot.turn((0, -1, 0))
        heading = R.ry(math.atan2(-ahead[0], -ahead[2]))
        flat = heading.inv().turn(down)
        above = math.degrees(math.atan2(flat[2], -flat[1]))
        cf, parent, turns, chain = body[torso_part], rot, {}, []
        for i, j in enumerate(MANTLE):
            p, r = history[f][i]
            a = HANG[i] + p
            for k, stage in enumerate(CURLS):
                a += (max(stage[i], a) - a) * max(0.0, min(curl - k, 1.0))
            a += (SIDE[i] - a) * aside
            limit = BEND + 20 * aside
            a = max(above - limit, min(above + limit, a))
            want = heading * R.ry(math.radians(SWING[i] * aside)) * R.rx(math.radians(built[i] - a)) * R.rz(math.radians(r * (1 - aside)))
            q = _near((parent.inv() * want).quat())
            lean = math.degrees(math.acos(max(-1.0, min(1.0, -R.from_quat(q).turn((0, -1, 0))[1]))))
            turns[j] = R.from_quat(R.slerp((0, 0, 0, 1), q, min(1.0, .96 * BEND / max(lean, 1e-6))))
            parent, above = parent * turns[j], a
            pivot = CF(rg.pivot[j])
            cf = cf * pivot * turns[j] * pivot.inv()
            chain.append(cf)
        return turns, chain

    need = []
    floor = lambda f: _line(m.note.get("floor", []), f, 0.0)
    for f in range(n):
        best = None
        for step in range(len(CURLS) * 10 + 1):
            bad = inside(rg, bodies[f], wear(f, step / 10)[1], gone[f], m, floor(f))
            if best is None or bad < best[0]:
                best = (bad, step / 10)
            if not bad:
                break
        need.append(best[1])
    at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
    wide = [max(need[at(i + j)] for j in range(-5, 6)) for i in range(n)]
    worst, through = [0.0] * len(MANTLE), 0
    for f in range(n):
        soft = sum(wide[at(f + j)] for j in range(-5, 6)) / 11
        turns, chain = wear(f, max(soft, need[f]))
        bad = inside(rg, bodies[f], chain, gone[f], m, floor(f))
        if bad:
            other, again = wear(f, need[f])
            less = inside(rg, bodies[f], again, gone[f], m, floor(f))
            if less < bad:
                turns, bad = other, less
        through += bad > 0 and f < min([c[1] for c in m.carry if c[0] in MANTLE], default=n)
        for i, j in enumerate(MANTLE):
            frames[f][j] = turns[j]
            worst[i] = max(worst[i], math.degrees(math.acos(max(-1.0, min(1.0, -turns[j].turn((0, -1, 0))[1])))))
    m.note["cloth"] = dict(bend=[round(w) for w in worst], through=through)


def _near(q):
    return tuple(-c for c in q) if q[3] < 0 else q


def world(rg, turns, part, gone):
    c = rg.parts(turns)[part]
    return CF(R.add(c.p, gone), c.x, c.y, c.z)


def stand_at(rg, joint, place, turn):
    """The CF of a joint's child part that puts its pivot at place, turned so."""
    pivot = rg.pivot[joint]
    return CF(R.sub(place, turn.turn(pivot)), turn.x, turn.y, turn.z)


def carry(rg, frames, gone, n, joint, a, b, lift, place):
    """Takes a part off its parent: from where it is at a to place by b, over an arc, and leaves it there."""
    pivot = rg.pivot[joint]
    part, parent = rg.child[joint], rg.parent_part[joint]
    start = world(rg, frames[a], part, gone[a])
    s_at, s_q = start.point(pivot), start.rot().quat()
    e_at, e_q = place.point(pivot), place.rot().quat()
    for f in range(a, n + 1):
        u = min((f - a) / max(b - a, 1), 1)
        u = u * u * (3 - 2 * u)
        at = R.add(R.add(R.mul(s_at, 1 - u), R.mul(e_at, u)), (0, lift * math.sin(math.pi * u), 0))
        rot = R.from_quat(R.slerp(s_q, e_q, u))
        want = stand_at(rg, joint, R.sub(at, gone[f]), rot)
        above = rg.parts(frames[f])[parent]
        frames[f][joint] = (above * CF(pivot)).inv() * want * CF(pivot)


# ---------------------------------------------------------------- measures

def measure(m, rg, frames, gone):
    slide, worst_floor, tips = 0.0, {}, []
    last = {}
    # a loop is walked on the spot: the ground under it goes by at the speed the server moves him
    ground = m.note.get("speed", (0, 0, 0))
    for f, turns in enumerate(frames):
        parts = rg.parts(turns)
        g = gone[f]
        tips.append(R.add(parts["Weapon"].point(TIP), g))
        for side in "rl":
            lift = m.foot(side, f)[3]
            ball = R.add(R.add(ball_of(rg, parts, side), g), R.mul(ground, f / FPS))
            lift = lift if grounded(m, f) else 1.0
            if lift < .01 and side in last and last[side][1] < .01 and not m.note.get("skid"):
                slide = max(slide, math.hypot(ball[0] - last[side][0][0], ball[2] - last[side][0][2]))
            last[side] = (ball, lift)
        if f % 4 == 0:
            for part, pts in rg.points.items():
                if part in ("Weapon", "Crown") or part.startswith(("Mantle", "Tabard")) or part not in parts:
                    continue
                low = min(parts[part].point(q)[1] for q in pts)
                if low < -.15:
                    worst_floor[part] = min(worst_floor.get(part, 0), low)
            low = min(parts["Weapon"].point(q)[1] for q in rg.points["Weapon"])
            if low < -.15:
                worst_floor["Weapon"] = min(worst_floor.get("Weapon", 0), low)
    speed = [R.size(R.sub(tips[i + 1], tips[i])) * FPS for i in range(len(tips) - 1)]
    hits = []
    for name, at in sorted(m.marks.items(), key=lambda k: k[1]):
        if not name.startswith("hit"):
            continue
        lo, hi = max(at - 6, 0), min(at + 5, m.n)
        g = gone[at]
        reach, angles, high = 0.0, [], []
        for f in range(lo, hi + 1):
            parts = rg.parts(frames[f])
            for t in (.3, .55, .8, 1.0):
                point = R.add(parts["Weapon"].point(R.add(GRIP_AT, R.mul(BLADE, LONG * t))), gone[f])
                d = R.sub(point, g)
                if d[1] < 6.0:
                    reach = max(reach, math.hypot(d[0], d[2]))
            d = R.sub(R.add(parts["Weapon"].point(TIP), gone[f]), g)
            angles.append(math.degrees(math.atan2(d[0], -d[2])))
            high.append(d[1])
        for i in range(1, len(angles)):
            while angles[i] - angles[i - 1] > 180:
                angles[i] -= 360
            while angles[i] - angles[i - 1] < -180:
                angles[i] += 360
        hits.append(dict(name=name, at=at / FPS, reach=reach, arc=(min(angles), max(angles)), low=min(high),
                         speed=max(speed[lo:max(hi, lo + 1)] or [0])))
    return dict(slide=slide, floor=worst_floor, hits=hits, top=max(speed or [0]))


# ---------------------------------------------------------------- the moves: standing, walking

def F(sec):
    return round(sec * FPS)


def idle(name, seconds, base=GUARD, amount=1.5, phase=1):
    """Stillness. Only the breath, and a point that drifts by a finger."""
    m = Move(name, seconds, phase, loop=True, base=base)
    for f in range(0, m.n + 1, 4):
        t = math.tau * f / m.n
        b, sway = math.sin(2 * t) * amount, math.sin(t) * amount
        g, h = base["grip"], base["hips"]
        m.k(f, "linear", hips=(h[0] + .03 * sway, h[1] - .025 * b, h[2]), waist=(base["waist"][0] - 1.1 * b, base["waist"][1], 0),
            neck=(base["neck"][0] + .6 * math.sin(2 * t - 1) * amount, base["neck"][1], 0), grip=(g[0], g[1] + .03 * math.sin(2 * t - .8) * amount, g[2]))
    for c in ("root", "point", "edge", "pole", "lh", "along", "lpole", "two"):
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
    home_ = {"r": (.12 + (.22 if side else 0), .0, -6 if not run else 0), "l": (-.12 - (.22 if side else 0), -.0, 6 if not run else 0)}

    def foot(s, f):
        p = (f / T + (0 if s == "l" else .5)) % 1
        x0, z0, yaw = home_[s]
        if p < duty:
            u = p / duty
            along, lift = reach / 2 - reach * u, 0.0
            heel = max(0, u - .7) / .3 * (34 if run else 22)
        else:
            u = (p - duty) / (1 - duty)
            e = u * u * (3 - 2 * u)
            along, lift = -reach / 2 + reach * e, high * math.sin(math.pi * u) ** .8
            heel = (34 if run else 22) * max(0, 1 - u * 2.2)
        return x0 + dx * along, z0 + dz * along, yaw, lift, heel
    m.foot = foot
    for f in range(0, T + 1, 2):
        t = math.tau * f / T
        over = math.sin(t + math.tau * (.5 - duty) / 2 + .2)
        bob = math.cos(2 * t - math.tau * duty + (math.pi if run else 0))
        m.k(f, "linear",
            hips=(-.10 * over, hips + (.14 if run else .05) * bob, 0),
            root=((14 if run else 3 * -dz + 1), -8 - 6 * dx - (4 if run else 7) * math.cos(t) * -dz, -3 * dx + 1.2 * over),
            waist=((10 if run else 2), 4 + (5 if run else 12) * math.cos(t - .4) * -dz + 3 * dx, 0),
            neck=((-10 if run else 3), 6 + 3 * dx - (0 if run else 5 * math.cos(t - .5) * -dz), 0),
            # he does not let the point wag: it travels with him, low and ahead
            grip=(1.45, 5.0 + .05 * math.sin(2 * t - 1), -1.05) if not run else (1.95, 4.6 + .12 * math.sin(2 * t), .25 + .2 * math.cos(t)),
            point=(.10, -.46, -.88) if not run else (.34, -.30, .89),
            lh=(-1.62, 4.75, .15 + .48 * math.cos(t + math.pi)) if not run else (-1.55, 5.1, .2 + .8 * math.cos(t + math.pi)))
    m.k(0, "linear", edge=(0, .88, -.47) if not run else (0, .95, .30), pole=(.7, -.2, .7), along=(0, -1, .1), lpole=(-.7, -.2, .7), two=(0,))
    m.mark("step1", 1)
    m.mark("step2", T // 2 + 1)
    return m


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
        m.step(side, a, b, x + dx, z + dz, yaw, .25)


def lunge(m, r, far, deep=1.4, foot="r"):
    """The long step under a thrust: the front foot flies, the back heel rises, the server carries the body."""
    x, z, yaw = STAND[foot]
    other = "l" if foot == "r" else "r"
    m.step(foot, r - 4, r + 7, x + .05, z - far - deep, -4, .30 + far * .04)
    m.step(other, r - 1, r + 11, STAND[other][0] - .1, STAND[other][1] - far + .35, 40, .25 + far * .03)
    m.move(r - 2, r + 10, 0, -far)
    m.heel(other, (r - 5, 0), (r - 1, 32), (r + 11, 0))


# ---------------------------------------------------------------- the moves: blows
# every strike: the wind up is held and creeps, the blade crosses in 6 frames at 60 (3 at 30), then runs on and settles

# drawn back beside the eye, point at you
DRAWN = dict(hips=(.22, -1.6, .90), root=(24, -64, 3), waist=(12, -30, 2), neck=(-18, 90, 0), grip=(2.15, 6.3, 1.45), point=(-.10, -.06, -.99),
             edge=(0, 1, -.1), pole=(1, -.6, .3), lh=(-.35, 5.6, -2.7), along=(.25, 0, -1), lpole=(-1, -.6, .1), two=(0,), full=(0,))
# the whole body behind the point
OUT_ = dict(full=(1,), hips=(-.04, -1.05, -.65), root=(16, 22, 0), waist=(9, 18, 0), neck=(-16, -36, 0), grip=(.62, 5.95, -5.05), point=(.05, -.10, -.994),
            edge=(0, .97, -.24), pole=(.6, -.7, .1), lh=(-2.1, 4.9, 1.2), along=(-.4, -.5, .75), lpole=(-.5, -1, .2), two=(0,))


def keep(m, pose):
    """Phase 2: the left arm stays behind him whatever the right one does."""
    return {**pose, **BEHIND} if m.phase > 1 else pose


def thrust_at(m, r, far=9.0):
    """One exact thrust released at frame r. Returns the frame it lands."""
    hit = r + 6
    m.k(hit, "strike", **keep(m, {k: v for k, v in OUT_.items()}))
    m.k(hit + 7, "out", **keep(m, {**OUT_, "hips": (-.06, -1.15, -.75), "grip": (.58, 5.82, -5.2)}))
    lunge(m, r, far)
    return hit


def measure_(name, delayed=False, feint=False, phase=1):
    """The point lifts to your eye and glints, then one thrust. Delayed: it waits until you have moved."""
    q = .85 if phase > 1 else 1.0
    wind = .74 * q + (.0 if not delayed else .42) + (.45 if feint else 0)
    # phase 2 waits for the water to strike after him
    m = begin(name, wind + 1.25 * q + (.6 if phase > 1 else 0), phase)
    m.k(F(.10), "out", **keep(m, {"hips": (.05, -.30, .10), "grip": (1.2, 5.7, -1.7), "point": (-.02, -.25, -.97), "edge": (0, .97, -.25)}))
    m.k(F(.46 * q), "heavy", **keep(m, DRAWN))
    r = F(wind)
    if feint:
        # a half thrust that goes nowhere, and back
        a = F(.62 * q)
        m.k(a, "linear", **keep(m, DRAWN))
        m.k(a + 6, "strike", **keep(m, {**OUT_, "grip": (1.0, 6.0, -2.1), "hips": (0, -.8, -.1), "root": (8, -12, 0), "waist": (4, -4, 0), "neck": (-6, 10, 0)}))
        m.step("r", a, a + 6, .12, -1.0, -8, .18)
        m.step("r", a + 12, a + 22, .10, -.30, -10, .15)
        m.k(a + 20, "inout", **keep(m, DRAWN))
        m.mark("feint1", a)
    creep = {**DRAWN, "hips": (.26, -1.9, 1.1), "grip": (2.25, 6.0, 1.8), "root": (28, -70, 4)}
    m.k(r, "linear", **keep(m, creep))
    hit = thrust_at(m, r)
    m.mark("glint1", F(wind - .2)).mark("release", r).mark("hit1", hit).mark("trail_on", r).mark("trail_off", hit + 8)
    m.mark("recover", hit + F(.62 * q))
    m.k(hit + F(.5 * q), "linear", **keep(m, {**OUT_, "hips": (-.04, -1.0, -.62), "grip": (.62, 5.8, -4.8)}))
    m.guard(m.n)
    home(m, m.n - F(.45), m.n - 1, 0, -9.0, "r")
    return m


def tides(name, delayed=False, phase=1):
    """Hands low: thrust, flat cut, then all the way round into the third. Each one walks him on. Delayed: the third hangs."""
    q = .82 if phase > 1 else 1.0
    beat = .52 * q if phase > 1 else .55
    first = .68 * q
    late = .40 if delayed else 0.0
    m = begin(name, first + 2 * beat + late + 1.25 * q + (.05 if phase > 1 else 0), phase)
    low = dict(hips=(.10, -.75, .30), root=(8, -34, 0), waist=(8, -18, 0), neck=(-4, 50, 0), grip=(1.45, 4.35, .10), point=(-.06, .04, -.998),
               edge=(0, 1, .04), pole=(.8, -.3, .6), lh=(-1.0, 4.6, -1.5), along=(.3, -.2, -1), lpole=(-1, -.6, .2), two=(1,))
    m.k(F(.42 * q), "heavy", **keep(m, low))
    r1 = F(first)
    m.k(r1, "linear", **keep(m, {**low, "grip": (1.55, 4.3, .35), "hips": (.12, -.90, .46)}))
    # one: low thrust
    h1 = r1 + 6
    one = {**OUT_, "grip": (.75, 5.05, -4.7), "point": (.04, -.10, -.994), "edge": (0, 1, -.1), "lh": (-1.6, 4.6, .6)}
    m.k(h1, "strike", **keep(m, one))
    m.k(h1 + 8, "out", **keep(m, {**one, "hips": (-.05, -1.15, -.75)}))
    m.step("r", r1 - 4, r1 + 7, .12, -4.3, -6, .35)
    m.step("l", r1 + 2, r1 + 13, -.20, -2.4, 30, .25)
    m.move(r1 - 2, r1 + 10, 0, -3.0)
    # two: the wrist turns, the chest opens, a flat cut from his left to his right
    r2 = F(first + beat) - 1
    back = dict(hips=(-.20, -.85, -.20), root=(8, 40, -4), waist=(6, 34, -4), neck=(-4, -60, 0), grip=(-1.15, 5.45, -1.15), point=(-.90, .08, .42),
                edge=(.42, 0, .90), pole=(.5, -1, .1), lh=(-1.5, 4.8, -.4), along=(-.3, -.4, -.8), lpole=(-1, -.4, .3), two=(1,))
    m.k(r2 - 8, "out", **keep(m, back))
    m.k(r2, "linear", **keep(m, {**back, "root": (8, 48, -5), "grip": (-1.25, 5.5, -.9)}))
    h2 = r2 + 6
    m.step("r", r2 - 4, r2 + 7, .25, -7.3, -10, .35)
    m.step("l", r2 + 3, r2 + 13, -.35, -4.9, 34, .22)
    m.move(r2 - 2, r2 + 10, 0, -3.0)
    m.k(h2, "strike", **keep(m, {"grip": (.9, 5.4, -3.8), "point": (.10, -.08, -.99), "edge": (1, 0, .1), "pole": (.7, -.7, .1), "full": (1,), "two": (0,)}))
    m.k(h2 + 6, "out", **keep(m, {"grip": (3.4, 5.5, -1.2), "point": (.93, -.02, .36), "edge": (-.36, 0, .93), "pole": (.4, -1, .2), "full": (1,), "two": (0,)}))
    m.k(h2 - 3, "in", hips=(.06, -1.05, -.85), root=(13, 6, 2), waist=(11, 4, 2), neck=(-10, -8, 0))
    m.k(h2 + 6, "out", hips=(.08, -.92, -.60), root=(8, -44, 4), waist=(6, -30, 3), neck=(-8, 62, 0))
    # three: he does not come back, he goes on round to the right and the thrust comes out of the turn
    r3 = F(first + 2 * beat + late) - 1
    h3 = r3 + 6
    turn_from, turn_to = r3 - 20, r3 + 2
    wound = {**DRAWN, "grip": (1.75, 5.7, .35), "point": (-.06, -.06, -.996), "hips": (.14, -.95, .25)}
    if delayed:
        # round, and then he waits with his back half turned to you, sinking
        turn_from, turn_to = r3 - 24, r3 + 2
        m.k(h2 + 14, "inout", **keep(m, {**wound, "grip": (2.4, 5.6, -.2)}))
    m.k(turn_from, "linear", spin=(0,), air=(0,))
    m.k((turn_from + turn_to) // 2, "inout", spin=(-190,), air=(1.3,))
    m.k(turn_to, "inout", spin=(-360,), air=(0,))
    m.k(r3 - 8, "inout", **keep(m, wound))
    m.k(r3, "linear", **keep(m, {**wound, "grip": (1.85, 5.65, .65), "hips": (.18, -1.15, .45), "root": (8, -52, 0)}))
    m.k(h3, "strike", **keep(m, OUT_))
    m.k(h3 + 8, "out", **keep(m, {**OUT_, "hips": (-.06, -1.25, -.8)}))
    m.step("r", r3 - 4, r3 + 7, .12, -12.6, -4, .5)
    m.step("l", r3 + 1, r3 + 14, -.30, -9.6, 40, .3)
    m.move(r3 - 6, r3 + 10, 0, -5.0)
    m.heel("l", (r3 - 4, 0), (r3 + 1, 30), (r3 + 16, 0))
    m.mark("release", r1).mark("hit1", h1).mark("hit2", h2).mark("hit3", h3).mark("trail_on", r1).mark("trail_off", h3 + 8)
    m.mark("recover", h3 + F(.62 * q))
    m.k(h3 + F(.55 * q), "linear", **keep(m, {**OUT_, "hips": (-.05, -1.05, -.66), "grip": (.62, 5.75, -4.8)}))
    m.guard(m.n, spin=(-360,))
    home(m, m.n - F(.45), m.n - 1, 0, -11.0, "r")
    return m


def ebb(name, phase=1):
    """He leaps back out of reach, lands low, and comes along the floor at you."""
    q = .85 if phase > 1 else 1.0
    wind = .90 * q
    m = begin(name, wind + 1.45 * q + (.3 if phase > 1 else 0), phase)
    r = F(wind)
    hit = r + 7
    land = F(.44 * q)
    m.step("l", F(.08), land, -.20, 6.4, 40, .2)
    m.step("r", F(.10), land + 2, .14, 5.0, -12, .2)
    m.move(F(.08), land, 0, 6.0)
    m.k(F(.08), "linear", air=(0,))
    m.k(F(.25 * q), "out", air=(2.4,), **keep(m, {"hips": (0, -1.0, .2), "grip": (1.9, 5.6, -.6), "point": (.3, -.1, -.95)}))
    m.k(land, "in", air=(0,))
    deep = {**DRAWN, "hips": (.20, -1.45, .65), "root": (18, -56, 0), "neck": (-10, 82, 0), "grip": (1.60, 4.9, 1.0), "lh": (-1.2, 4.2, -1.7)}
    m.k(F(.52 * q), "heavy", **keep(m, deep))
    m.k(r, "linear", **keep(m, {**deep, "hips": (.24, -1.7, .85), "grip": (1.70, 4.8, 1.25)}))
    low = {**OUT_, "hips": (-.05, -1.75, -.95), "root": (26, 26, 0), "grip": (.62, 4.2, -5.5), "point": (.03, -.07, -.997), "edge": (0, .998, -.07)}
    m.k(hit, "strike", **keep(m, low))
    m.k(hit + 10, "out", **keep(m, {**low, "hips": (-.08, -1.85, -1.1)}))
    # carried a long way: both feet leave the floor and he skims it
    end = 6.0 - 16.0
    m.k(r, "linear", air=(0,))
    m.k(r + 5, "out", air=(.7,))
    m.k(hit, "in", air=(0,))
    m.step("r", r - 2, r + 8, .12, end - 2.0, -4, .35)
    m.step("l", r, r + 10, -.30, end + 1.2, 40, .25)
    m.move(r - 1, r + 10, 0, -16.0)
    m.heel("l", (r - 4, 0), (r + 1, 30), (r + 13, 0))
    m.drag = 1.2
    m.mark("release", r).mark("hit1", hit).mark("trail_on", r).mark("trail_off", hit + 9).mark("recover", hit + F(.80 * q))
    m.k(hit + F(.68 * q), "linear", **keep(m, {**low, "hips": (-.06, -1.6, -.9), "root": (22, 24, 0)}))
    m.guard(m.n)
    home(m, m.n - F(.45), m.n - 1, 0, end, "r")
    return m


def spring_tide(name, phase=1):
    """The closer: down on his haunches, up and over, and down point first where you stand."""
    q = .85 if phase > 1 else 1.0
    m = begin(name, 2.40 * (.88 if phase > 1 else 1.0), phase)
    r = F(.80 * q)
    hit = r + F(.45 if phase == 1 else .42)
    crouch = dict(hips=(.05, -1.75, .35), root=(24, -20, 0), waist=(16, -10, 0), neck=(-26, 26, 0), grip=(2.3, 5.0, .9), point=(.35, -.05, .94),
                  edge=(0, .96, .27), pole=(1, -.3, .4), lh=(-2.0, 4.4, -1.2), along=(-.3, -.6, -.7), lpole=(-1, -.3, .4), two=(0,))
    m.k(F(.45 * q), "heavy", **keep(m, crouch))
    m.k(r - 4, "linear", **keep(m, {**crouch, "hips": (.05, -1.95, .45)}))
    top = dict(hips=(0, -1.35, 0), root=(-20, 0, 0), waist=(-14, 0, 0), neck=(20, 0, 0), grip=(.45, 9.9, .25), point=(-.02, .30, .95),
               edge=(0, .95, -.30), pole=(1, -.1, -.3), lh=(-1.0, 8.6, -.9), along=(.3, .5, -.8), lpole=(-1, -.3, .2), two=(1,))
    mid = r + F(.22)
    m.k(mid, "out", full=(.9,), **keep(m, {k: v for k, v in top.items() if k != "full"}))
    down = dict(hips=(0, -2.05, -.35), root=(30, 0, 0), waist=(18, 0, 0), neck=(-36, 0, 0), grip=(.45, 5.2, -3.9), point=(-.02, -.04, -.999),
                edge=(0, -.99, .14), pole=(1, -.2, .1), lh=(-2.4, 4.2, .9), along=(-.6, -.4, .6), lpole=(-.8, -.6, .2), two=(0,))
    m.k(hit - 7, "linear", **keep(m, {**top, "full": (1,)}))
    m.k(hit, "strike", full=(1,), **keep(m, down))
    m.k(hit + 14, "out", full=(1,), **keep(m, {**down, "hips": (0, -2.15, -.42)}))
    m.k(r - 2, "linear", air=(0,), spin=(0,))
    m.k(mid, "out", air=(7.0,), spin=(-200,))
    m.k(hit - 8, "inout", air=(5.8,), spin=(-360,))
    m.k(hit, "snap", air=(0,), spin=(-360,))
    # ahead: what the server carries him, shortened to where you are
    far = 28.0
    m.step("r", r, hit, .12, -far - 1.9, -8, .2)
    m.step("l", r + 1, hit + 1, -.30, -far + 1.9, 46, .2)
    m.move(r - 2, hit - 1, 0, -far)
    m.heel("l", (hit - 8, 0), (hit, 40), (hit + F(.7 * q), 30))
    m.drag = 1.3
    m.mark("glint1", r - F(.22)).mark("release", r).mark("hit1", hit).mark("hit2", hit + F(.20)).mark("trail_on", mid).mark("trail_off", hit + 6)
    m.note["ghost"] = ("hit2",)
    m.mark("recover", hit + F(.62 * q))
    m.k(hit + F(.55 * q), "inout", full=(1,), **keep(m, {**down, "hips": (0, -1.9, -.35)}))
    m.guard(m.n, spin=(-360,))
    home(m, m.n - F(.45), m.n - 1, 0, -far, "r")
    return m


def undertow(name, phase=1):
    """The point scrapes behind him, comes up round in a full turn, and goes down through you."""
    q = .84 if phase > 1 else 1.0
    wind = .86 * q
    m = begin(name, wind + 1.73 * q + (.15 if phase > 1 else 0), phase)
    drag = dict(hips=(.20, -1.25, .25), root=(20, -44, 3), waist=(14, -24, 3), neck=(-14, 62, 0), grip=(2.05, 3.95, .35), point=(.22, -.50, .84),
                edge=(0, .86, .52), pole=(.8, -.2, .6), lh=(-.9, 5.0, -1.7), along=(.2, -.2, -1), lpole=(-1, -.6, .2), two=(0,))
    m.k(F(.18 * q), "linear", **keep(m, {"grip": (2.3, 4.7, -.8), "point": (.95, -.28, -.05), "edge": (0, .2, .98)}))
    m.k(F(.46 * q), "heavy", **keep(m, drag))
    r = F(wind)
    m.k(r, "linear", **keep(m, {**drag, "hips": (.24, -1.45, .35), "grip": (2.10, 3.8, .60), "root": (24, -52, 4)}))
    h1 = r + 6
    h2 = h1 + F(.51 if phase > 1 else .58)
    m.k(r + 2, "linear", **keep(m, {"grip": (2.25, 3.95, -.55), "point": (.94, -.33, .06), "edge": (0, .2, .98)}))
    m.k(h1, "linear", full=(1,), **keep(m, {"grip": (.8, 5.2, -3.8), "point": (.08, .0, -.997), "edge": (0, 1, 0), "pole": (.9, -.5, .1), "two": (0,)}))
    m.k(h1 + 10, "out", full=(1,), **keep(m, {"grip": (1.2, 10.4, -1.4), "point": (.0, .9, -.43), "edge": (0, .43, .9), "pole": (1, -.2, .2)}))
    m.k(h1, "linear", hips=(-.06, -.75, -.50), root=(2, 16, -3), waist=(-4, 20, -3), neck=(-2, -30, 0), lh=(-2.1, 4.7, .9), along=(-.4, -.5, .8), lpole=(-.6, -1, .2))
    m.k(h1 + 12, "out", hips=(-.08, -.30, -.40), root=(-12, 18, -4), waist=(-14, 20, -4), neck=(8, -30, 0))
    m.k(h1, "linear", spin=(0,), air=(0,))
    m.k((h1 + h2) // 2, "inout", spin=(-200,), air=(2.6,))
    m.k(h2 - 8, "inout", spin=(-360,), air=(2.0,))
    m.k(h2, "snap", spin=(-360,), air=(0,))
    m.k(h2 - 8, "inout", full=(1,), **keep(m, {"grip": (.8, 10.3, -.6), "point": (.0, .75, .66), "edge": (0, .66, -.75), "hips": (0, -.6, 0),
                                                "root": (-14, 0, 0), "waist": (-12, 0, 0), "neck": (12, 0, 0)}))
    fall = dict(hips=(-.02, -1.65, -.65), root=(28, 14, 0), waist=(22, 10, 0), neck=(-30, -20, 0), grip=(.5, 4.0, -4.4), point=(.0, -.22, -.975),
                edge=(0, -.975, .22), pole=(1, -.2, .1), two=(0,))
    m.k(h2, "strike", full=(1,), **keep(m, fall))
    m.k(h2 + 10, "out", full=(1,), **keep(m, {**fall, "hips": (-.03, -1.8, -.72)}))
    m.step("r", r - 5, r + 6, .14, -5.4, -6, .35)
    m.step("l", r + 1, r + 12, -.3, -3.4, 38, .2)
    m.move(r - 2, r + 10, 0, -4.0)
    m.step("r", h2 - 14, h2, .14, -10.6, -6, .3)
    m.step("l", h2 - 12, h2 + 2, -.3, -7.9, 38, .3)
    m.move(h2 - 16, h2 - 1, 0, -5.0)
    m.mark("scrape1", r).mark("release", r).mark("hit1", h1).mark("hit2", h2).mark("trail_on", r).mark("trail_off", h2 + 8)
    m.mark("recover", h2 + F(.60 * q))
    m.k(h2 + F(.5 * q), "inout", full=(1,), **keep(m, {**fall, "hips": (-.02, -1.5, -.6)}))
    m.guard(m.n, spin=(-360,))
    home(m, m.n - F(.46), m.n - 1, 0, -9.0, "r")
    return m


def flood_line(name, phase=2):
    """Both hands, point down: into the floor, and water runs out from it in a ring. He wrenches it, and a second goes."""
    m = begin(name, 2.95, phase)
    r = F(.90)
    hit, second = F(1.05), F(1.95)
    high = dict(hips=(0, -.3, .2), root=(-10, 0, 0), waist=(-12, 0, 0), neck=(14, 0, 0), grip=(.3, 9.6, -1.8), point=(.0, -.98, -.2),
                edge=(0, .2, -.98), pole=(1, -.2, .2), lh=(-1.2, 8.4, -1.4), along=(.4, .3, -.9), lpole=(-1, -.3, .2), two=(1,))
    stab = dict(hips=(0, -1.9, -.3), root=(30, 0, 0), waist=(20, 0, 0), neck=(-30, 0, 0), grip=(.3, 5.0, -4.0), point=(.0, -.94, -.34),
                edge=(0, .34, -.94), pole=(1, -.3, .2), lh=(-1.2, 5.4, -3.2), along=(.4, -.2, -.9), lpole=(-1, -.4, .2), two=(1,))
    m.k(F(.55), "heavy", **high)
    m.k(r, "linear", **{**high, "grip": (.3, 10.0, -1.5), "hips": (0, -.1, .3)})
    m.k(r - 2, "linear", air=(0,))
    m.k(r + 4, "out", air=(1.6,))
    m.k(hit, "in", air=(0,))
    m.k(hit, "snap", full=(1,), **stab)
    m.k(hit + 12, "out", full=(1,), **{**stab, "hips": (0, -2.05, -.35)})
    # he turns the blade where it stands, rises with it, and drives it home again
    m.k(F(1.55), "inout", full=(1,), **{**stab, "edge": (.94, .1, -.3), "root": (26, 26, 0), "waist": (16, 20, 0), "neck": (-24, -36, 0)})
    m.k(second - 8, "inout", full=(.6,), **{**stab, "grip": (.3, 6.9, -3.2), "hips": (0, -1.1, -.1), "root": (8, -24, 0), "waist": (4, -18, 0), "neck": (-6, 34, 0)})
    m.k(second, "strike", full=(1,), **stab)
    m.k(second + 14, "out", full=(1,), **{**stab, "hips": (0, -2.0, -.35)})
    m.step("r", r - 2, hit, .55, -2.0, -14, .5)
    m.step("l", r, hit + 1, -.60, .9, 34, .4)
    m.heel("l", (r, 0), (hit, 30), (second + 30, 30))
    m.mark("flash1", r - F(.26)).mark("release", r).mark("hit1", hit).mark("hit2", second).mark("trail_on", r).mark("trail_off", hit + 8)
    m.mark("recover", second + F(.55))
    m.k(second + F(.5), "inout", full=(1,), **{**stab, "hips": (0, -1.8, -.3)})
    m.guard(m.n)
    home(m, m.n - F(.42), m.n - 1, 0, 0, "r")
    return m


def backwash(name, phase=1):
    """For whoever is behind him: the grip turned over, one blind turn all round, and a hop away."""
    q = .88 if phase > 1 else 1.0
    m = begin(name, 1.50 * q + (.25 if phase > 1 else 0), phase)
    r = F(.55 * q)
    hit = r + 4
    coil = dict(hips=(0, -1.0, 0), root=(10, 30, 0), waist=(8, 26, 0), neck=(-6, -30, 0), grip=(-.9, 5.2, -1.6), point=(-.75, -.1, -.65),
                edge=(.65, 0, -.75), pole=(.6, -.8, .1), lh=(-1.8, 5.0, -.4), along=(-.6, -.4, -.6), lpole=(-1, -.3, .3), two=(0,))
    m.k(F(.30 * q), "heavy", **keep(m, coil))
    m.k(r - 4, "linear", **keep(m, {**coil, "root": (12, 42, 0), "hips": (0, -1.2, .1)}))
    wide = dict(hips=(0, -1.3, 0), root=(12, -20, 0), waist=(8, -20, 0), neck=(-8, 30, 0), grip=(3.6, 5.3, -.9), point=(.96, -.05, -.28),
                edge=(.28, 0, .96), pole=(.3, -1, .1), lh=(-2.4, 5.2, .4), along=(-.8, -.3, .4), lpole=(-.8, -.6, .2), two=(0,))
    m.k(r + 1, "linear", full=(1,), **keep(m, wide))
    m.k(hit + 14, "out", full=(1,), **keep(m, {**wide, "root": (8, -34, 0)}))
    m.k(r - 4, "linear", spin=(0,))
    m.k(hit, "in", spin=(-180,))
    m.k(hit + 14, "out", spin=(-360,))
    hop = hit + 16
    m.k(hop, "linear", air=(0,))
    m.k(hop + 9, "out", air=(2.0,))
    m.k(hop + 18, "in", air=(0,))
    m.step("r", hop, hop + 17, .10, 7.7, -10, .2)
    m.step("l", hop + 2, hop + 19, -.14, 8.42, 24, .2)
    m.move(hop, hop + 18, 0, 8.0)
    m.mark("release", r).mark("hit1", hit).mark("trail_on", r - 2).mark("trail_off", hit + 14).mark("recover", hop + 20)
    m.guard(m.n, spin=(-360,))
    return m


def tide_step(name, phase=2):
    """He goes down into the floor and comes up behind you with the blade already travelling."""
    m = begin(name, 2.05, phase)
    r = F(.95)
    hit = F(1.05)
    fold = dict(hips=(0, -2.0, 0), root=(30, -10, 0), waist=(20, -6, 0), neck=(-20, 12, 0), grip=(.9, 3.6, -2.0), point=(.1, -.8, -.6),
                edge=(.0, .6, -.8), pole=(.9, -.4, .4), two=(0,))
    m.k(F(.30), "inout", air=(0,), **keep(m, fold))
    m.k(F(.50), "in", air=(-10.5,), **keep(m, fold))
    m.k(F(.80), "linear", air=(-10.5,))
    back = dict(hips=(-.20, -.95, -.20), root=(10, 44, -4), waist=(8, 36, -4), neck=(-6, -66, 0), grip=(-1.15, 5.6, -1.15), point=(-.90, .10, .42),
                edge=(.42, 0, .90), pole=(.5, -1, .1), two=(0,))
    m.k(F(.80), "linear", **keep(m, back))
    m.k(F(.92), "out", air=(0,))
    m.k(r, "linear", **keep(m, {**back, "root": (10, 52, -5)}))
    m.k(hit, "strike", full=(1,), **keep(m, {"grip": (1.0, 5.3, -3.9), "point": (.12, -.08, -.99), "edge": (1, 0, .1), "pole": (.7, -.7, .1), "two": (0,)}))
    m.k(hit + 7, "out", full=(1,), **keep(m, {"grip": (3.5, 5.5, -1.1), "point": (.93, -.02, .36), "edge": (-.36, 0, .93), "pole": (.4, -1, .2), "two": (0,)}))
    m.k(hit - 3, "in", hips=(.06, -1.2, -.85), root=(14, 4, 2), waist=(12, 2, 2), neck=(-12, -6, 0))
    m.k(hit + 9, "out", hips=(.08, -1.0, -.6), root=(8, -48, 4), waist=(6, -32, 3), neck=(-8, 66, 0))
    m.step("r", r - 2, hit + 1, .25, -1.9, -10, .3)
    m.mark("vanish1", F(.45)).mark("appear1", F(.80)).mark("release", r).mark("hit1", hit).mark("trail_on", r).mark("trail_off", hit + 8)
    m.mark("recover", hit + F(.4))
    m.k(hit + F(.35), "inout", full=(1,), **keep(m, {"grip": (3.4, 5.4, -1.0), "point": (.9, -.1, .42), "edge": (-.42, 0, .9), "two": (0,)}))
    m.guard(m.n)
    home(m, m.n - F(.36), m.n - 1, 0, 0, "r")
    return m


def retreat(m, back=8.0):
    """He does not stand in your face: a moment after the last blow he is out again, both feet at once."""
    last = max(at for name, at in m.marks.items() if name.startswith("hit"))
    long_ = F(.34)
    a = min(last + F(.42), m.n - long_ - 2)
    b = a + long_
    for side in "rl":
        m.steps[side] = [step for step in m.steps[side] if step[0] < last + 6]
    gone = m.gone(m.n)
    for side, late in (("r", 0), ("l", 2)):
        x, z, yaw = STAND[side]
        m.step(side, a + late, b + late, x + gone[0], z + gone[2] + back, yaw, .2)
    m.move(a, b, 0, back)
    m.k(a, "linear", air=(0,))
    m.k((a + b) // 2, "out", air=(1.6,))
    m.k(b, "in", air=(0,))
    return m


def wake_of(m):
    """Phase 2: what the blade did, black water does again half a second later. The clip only says when."""
    at = m.marks["hit1"]
    m.mark("wake1", at + F(.30)).mark("hit2", at + F(.55))
    m.note["ghost"] = (*m.note.get("ghost", ()), "hit2")
    return m


def breakwater(name, phase=1):
    """The counter out of his guard: your blow slides off, and the answer is already on its way."""
    q = .9 if phase > 1 else 1.0
    wind = .50
    m = begin(name, wind + 1.1 * q, phase)
    stand_ = dict(hips=(.06, -.55, .15), root=(4, -34, 0), waist=(0, -12, 0), neck=(0, 46, 0), grip=(.95, 6.2, -1.9), point=(-.52, -.12, -.85),
                  edge=(0, .99, -.14), pole=(1, -.6, .2), lh=(-.9, 5.4, -1.8), along=(.3, 0, -1), lpole=(-1, -.6, .2), two=(0,))
    # the take: the blade rolls over yours
    m.k(5, "strike", **keep(m, {**stand_, "point": (-.90, .26, -.35), "grip": (.55, 6.45, -2.0)}))
    m.k(13, "out", **keep(m, {**stand_, "point": (-.55, .75, -.36), "grip": (1.25, 6.7, -1.4), "hips": (.12, -.70, .40), "root": (2, -40, 2)}))
    r = F(wind)
    m.k(r, "linear", **keep(m, {**DRAWN, "grip": (1.65, 6.6, .5)}))
    hit = thrust_at(m, r, far=4.5)
    m.mark("parry1", 5).mark("release", r).mark("hit1", hit).mark("trail_on", r).mark("trail_off", hit + 8).mark("recover", hit + F(.55 * q))
    m.k(hit + F(.45 * q), "linear", **keep(m, {**OUT_, "grip": (.62, 5.85, -4.8)}))
    m.guard(m.n)
    home(m, m.n - F(.42), m.n - 1, 0, -4.5, "r")
    return m


def highwater(name, delayed=False, phase=1):
    """Both hands over his head, a long stillness, the flash, and everything comes down."""
    q = .82 if phase > 1 else 1.0
    wind = .90 * q + (.45 if delayed else 0.0)
    m = begin(name, wind + 1.55 * q, phase)
    up = dict(hips=(.08, -.20, .22), root=(-10, -10, 0), waist=(-14, -6, 0), neck=(12, 14, 0), grip=(.55, 10.45, -.35), point=(-.04, .62, .78),
              edge=(0, .78, -.62), pole=(1, -.1, -.3), lh=(-1.2, 6.2, -1.9), along=(.2, .3, -1), lpole=(-1, -.3, .2), two=(1,), full=(.9,))
    if phase > 1:
        up = {**up, "grip": (2.1, 10.3, .0), "root": (-8, -34, 4), "neck": (8, 40, 0), "point": (.10, .60, .79), **BEHIND}
    m.k(F(.52 * q), "heavy", **up)
    r = F(wind)
    m.k(r, "linear", **{**up, "hips": (up["hips"][0], -.14, .34), "grip": R.add(up["grip"], (0, .12, .25)), "waist": (-19, -6, 0), "point": (-.03, .44, .90)})
    hit = r + 6
    m.k(r + 3, "in", full=(1,), grip=(.55, 8.3, -3.2), point=(-.02, .52, -.85), edge=(0, -.85, -.52))
    m.k(hit, "linear", full=(1,), grip=(.50, 4.3, -4.5), point=(-.02, -.17, -.985), edge=(0, -.985, .17), pole=(1, -.2, .1))
    m.k(hit + 7, "out", full=(1,), grip=(.45, 3.2, -4.1), point=(-.02, -.24, -.97), edge=(0, -.97, .24))
    m.k(hit, "in", hips=(-.02, -1.40, -.60), root=(26, 6, 0), waist=(24, 4, 0), neck=(-28, -8, 0))
    m.k(hit + 12, "out", hips=(-.03, -1.62, -.68), root=(30, 8, 0), waist=(28, 4, 0), neck=(-32, -10, 0))
    m.step("r", r - 8, r + 4, .14, -5.9, -6, .7)
    m.step("l", r - 1, r + 11, -.28, -4.1, 34, .45)
    m.move(r - 2, r + 8, 0, -5.0)
    m.heel("l", (r, 0), (r + 6, 34), (r + 24, 0))
    m.mark("flash1", F(wind - .26)).mark("release", r).mark("hit1", hit).mark("trail_on", r).mark("trail_off", hit + 9)
    m.mark("recover", hit + F(.95 * q))
    m.k(hit + F(.72 * q), "linear", hips=(-.03, -1.55, -.64), root=(28, 8, 0), waist=(26, 4, 0), neck=(-30, -10, 0), grip=(.45, 3.25, -4.05),
        point=(-.02, -.24, -.97), edge=(0, -.97, .24), full=(1,))
    m.guard(m.n)
    home(m, m.n - F(.50), m.n - 1, 0, -5.0, "r")
    return m


def riposte(name, phase=1):
    """Out of his parry: no wind up to speak of, a wrist and a step."""
    m = begin(name, 1.45, phase)
    r = F(.45)
    wind = {**DRAWN, "grip": (1.75, 6.0, .15), "hips": (.12, -.6, .25), "root": (2, -36, 0), "waist": (0, -24, 0), "neck": (2, 56, 0)}
    m.k(F(.30), "heavy", **keep(m, wind))
    m.k(r, "linear", **keep(m, {**wind, "grip": (1.85, 6.0, .35)}))
    hit = thrust_at(m, r, far=4.5)
    m.mark("release", r).mark("hit1", hit).mark("trail_on", r).mark("trail_off", hit + 8).mark("recover", hit + F(.45))
    m.k(hit + F(.40), "linear", **keep(m, OUT_))
    m.guard(m.n)
    home(m, m.n - F(.40), m.n - 1, 0, -4.5, "r")
    return m


def parry(name, phase=1):
    """Your blow meets the flat: the blade snaps up across him, he gives a little and is already set."""
    m = begin(name, .50, phase)
    m.k(3, "strike", **keep(m, dict(grip=(.45, 6.6, -2.15), point=(-.93, .34, -.14), edge=(0, -.3, -.95), pole=(1, -.6, .2), hips=(.04, -.30, .10),
                                    root=(0, -24, 2), waist=(-5, -6, 3), neck=(5, 28, 0), lh=(-1.0, 6.2, -1.9), along=(.3, .4, -1), lpole=(-1, -.5, .2), two=(0,))))
    m.k(8, "out", grip=(.55, 6.45, -1.85), point=(-.92, .38, -.02), hips=(.08, -.46, .26), root=(-2, -28, 4), waist=(-8, -8, 4))
    m.k(17, "inout", grip=(.60, 6.35, -1.95), hips=(.05, -.36, .18))
    m.guard(m.n)
    m.mark("parry1", 3)
    return m


def held_guard():
    """Breakwater, waiting: point out at your throat."""
    base = {**GUARD, **dict(hips=(.06, -.50, .12), root=(3, -32, 0), waist=(0, -10, 0), neck=(0, 42, 0), grip=(.95, 6.15, -1.9), point=(-.52, -.12, -.85),
                            edge=(0, .99, -.14), pole=(1, -.6, .2), lh=(-1.0, 5.4, -1.8), along=(.3, 0, -1), lpole=(-1, -.6, .2), two=(0,))}
    return idle("guard", 1.6, base, .75)


def backstep():
    m = begin("backstep", .80)
    low = dict(hips=(.05, -.85, .25), root=(12, -18, 0), waist=(10, 2, 0), neck=(-8, 14, 0), grip=(.9, 5.0, -1.9), point=(-.12, -.34, -.93), edge=(0, .94, -.34))
    m.k(F(.12), "out", **low)
    m.k(F(.30), "out", hips=(0, -.35, .15), root=(-2, -16, 0), waist=(-4, 2, 0), grip=(.9, 5.6, -2.0))
    m.k(F(.50), "in", hips=(0, -.95, .05), root=(10, -16, 0), waist=(8, 2, 0))
    m.step("l", F(.10), F(.36), -.14, 5.42, 24, .55)
    m.step("r", F(.14), F(.40), .10, 4.70, -10, .50)
    m.move(F(.10), F(.40), 0, 5.0)
    m.drag = 1.3
    m.guard(m.n)
    return m


def flinch(name, way):
    """A jerk of the chest and the head, the guard never comes down."""
    m = begin(name, .35)
    fx, fz = way
    g = GUARD
    m.k(2, "out", hips=(.12 * fx, -.29, .21 * fz), root=(2 - 9 * fz, -12, 7.5 * fx), waist=(2 - 16 * fz, 4 + 12 * fx, 9 * fx), neck=(6 + 16 * fz, 8 - 16 * fx, 7.5 * fx),
        grip=(g["grip"][0] + .33 * fx, g["grip"][1] + .18, g["grip"][2] + .42 * fz))
    m.k(8, "out", waist=(2 - 7.5 * fz, 4 + 4.5 * fx, 4.5 * fx), neck=(6 + 6 * fz, 8 - 6 * fx, 3 * fx))
    m.guard(m.n)
    return m


# ---------------------------------------------------------------- the moves: broken, the change, the seat, the end

KNELT = dict(hips=(0, -2.45, .25), root=(8, -6, 0), waist=(14, -2, 3), neck=(30, -6, 2), grip=(.30, 3.75, -2.0), point=(0, -.55, -.835), edge=(1, 0, 0),
             pole=(.9, -.7, .1), lh=(-.6, 3.4, -1.8), along=(.3, -.6, -.7), lpole=(-1, -.4, .2), two=(1,))


def knee_down(m, at, end):
    """One knee to the ground, the right one."""
    m.step("r", at, end - 6, .30, 2.10, -14, .25)
    m.step("l", at + 2, end - 10, -.20, -1.25, 10, .2)
    m.heel("r", (at, 0), (end - 4, 66))


def kneel(name="kneel", phase=1):
    """Posture broken: down in a third of a second, leaning on the hilt, breathing hard."""
    m = begin(name, 5.0, phase)
    m.k(6, "out", hips=(.05, -.75, .45), root=(-9, -20, 7), waist=(-12, -2, 9), neck=(15, 14, -7), grip=(2.4, 5.6, -.6), point=(.4, -.3, -.86), two=(0,))
    knee_down(m, 4, 26)
    m.k(22, "in", **KNELT)
    m.k(30, "out", hips=(0, -2.55, .25), waist=(19, -2, 3), neck=(36, -6, 2))
    for f in range(56, m.n - 20, 56):
        m.k(f - 26, "inout", waist=(8.5, -2, 2), neck=(20, -5, 2), hips=(0, -2.40, .25), grip=(.30, 3.89, -2.0))
        m.k(f, "inout", waist=(19, -2, 3), neck=(37, -7, 3), hips=(0, -2.52, .25), grip=(.30, 3.69, -2.0))
    m.mark("down1", 22)
    return m


def rise():
    m = Move("rise", 1.0)
    m.start = {"r": (.30, 2.10, -14), "l": (-.20, -1.25, 10)}
    m.k(0, **KNELT)
    m.heel("r", (0, 66), (22, 40), (36, 0))
    m.k(14, "in", hips=(0, -2.55, .2), waist=(20, -2, 2), neck=(28, -5, 2))
    m.k(34, "out", hips=(.04, -.80, 0), root=(10, -12, 0), waist=(6, 2, 0), neck=(2, 8, 0), grip=(.5, 5.2, -1.7), point=(.03, -.66, -.75), edge=(.72, .5, -.48))
    m.guard(m.n)
    m.step("r", 26, 48, .10, -.30, -10, .45)
    m.step("l", 38, 58, -.14, .42, 24, .25)
    return m


def pinned():
    """Held for the finisher: on one knee, arched back over the blade, the sword hand dragging."""
    m = Move("pinned", 1.0, loop=True)
    m.start = {"r": (.30, 2.10, -14), "l": (-.20, -1.25, 10)}
    base = {**KNELT, "hips": (0, -2.35, .40), "root": (-10, -3, 0), "waist": (-17, 0, 4), "neck": (30, -5, 6), "grip": (2.6, 3.1, -.3),
            "point": (.45, -.38, -.81), "edge": (.8, 0, .45), "lh": (-1.85, 2.5, .15), "along": (-.1, -1, -.2), "lpole": (-1, -.2, .5), "two": (0,)}
    m.k(0, **base)
    m.k(18, "inout", waist=(-23, 6, 5.5), neck=(41, -11, 9), hips=(.06, -2.27, .45))
    m.k(40, "inout", waist=(-11, -4.5, 2.5), neck=(24, 0, 3), hips=(-.045, -2.42, .36))
    m.k(60, "inout", **base)
    m.heel("r", (0, 66))
    return m


def lay_down(rg, joint, place, angles=(0, 0, 0)):
    return stand_at(rg, joint, place, P.turn(angles))


def change(rg):
    """To phase 2: the crown to the arm of the seat, the mantle over its back, one hand behind him, and the helm bursts."""
    m = Move("roar2", 5.2, 2, base=GUARD)
    m.guard(0)
    sx, _, sz = SEAT_LEFT
    m.note["seat"] = SEAT_LEFT
    # one step towards the seat, sword held out of the way
    out = dict(grip=(2.2, 5.0, -.7), point=(.30, -.66, -.69), edge=(.9, 0, .39), pole=(.8, -.4, .4), two=(0,))
    m.k(F(.40), "inout", **out, root=(4, 20, 0), waist=(2, 14, 0), neck=(14, 30, 0), lh=(-1.6, 5.2, -.4))
    m.step("l", F(.15), F(.55), -1.25, .70, 50, .4)
    # the hand to the crown, a breath, lifts it off
    m.k(F(1.00), "inout", lh=(-.75, 9.6, -.55), along=(.8, .5, -.2), lpole=(-1, -.3, -.3), neck=(22, -8, 6), waist=(4, 8, 0), hips=(-.2, -.3, 0))
    m.k(F(1.20), "linear", lh=(-.75, 9.65, -.55))
    m.k(F(1.90), "inout", lh=(-2.9, 5.0, -.1), along=(-.9, -.4, .2), lpole=(-.3, -1, .3), root=(14, 40, -4), waist=(14, 30, -4), neck=(22, 16, 0),
        hips=(-.75, -1.15, .35))
    crown_at = (sx + .9, 3.75, sz - .5)
    m.carry.append(("Crown", F(1.20), F(1.90), .5, lay_down(rg, "Crown", crown_at, (20, 30, -12))))
    m.mark("crown1", F(1.90))
    # to the clasp, and the mantle goes over the back of the chair
    m.k(F(2.35), "inout", lh=(.15, 7.5, -1.45), along=(1, .2, -.2), lpole=(-.8, -.6, -.2), root=(4, 6, 0), waist=(2, -6, 0), neck=(16, -6, 0), hips=(-.4, -.4, .15))
    m.k(F(2.90), "strike", lh=(-3.0, 7.0, .2), along=(-.9, .2, .3), lpole=(-.3, -1, .3), root=(2, 36, -3), waist=(0, 34, -3), neck=(8, 10, 0), hips=(-.65, -.55, .3))
    m.mark("lay1", F(2.35))
    top = (sx + .1, 6.2, sz + 1.2)
    m.carry.append(("Mantle1", F(2.40), F(3.05), 1.6, lay_down(rg, "Mantle1", top, (-10, 0, 0))))
    # it falls down the back of the seat, over the seat itself and off the front
    for joint, place, angles, lift in (("Mantle2", (sx + .1, 4.8, sz + .92), (-6, 0, 0), 1.3), ("Mantle3", (sx + .1, 3.3, sz + .76), (-55, 0, 0), 1.0),
                                       ("Mantle4", (sx + .1, 2.45, sz - .52), (-70, 0, 0), .7), ("Mantle5", (sx + .1, 1.95, sz - 1.95), (-4, 0, 0), .5)):
        m.carry.append((joint, F(2.44), F(3.18), lift, lay_down(rg, joint, place, angles)))
    # steps off, the free hand goes behind him
    m.step("l", F(3.15), F(3.50), -.14, .42, 24, .4)
    m.k(F(3.55), "inout", **{**GUARD2, "hips": (0, -.55, .1), "neck": (34, 10, 0), "waist": (16, -6, 0)})
    burst = F(4.05)
    m.k(burst - 9, "linear", **{**GUARD2, "hips": (0, -.72, .12), "neck": (42, 4, 0), "waist": (21, -4, 0), "grip": (1.9, 4.6, -.9)})
    m.k(burst + 3, "strike", hips=(0, -.20, .18), root=(-8, -12, 0), waist=(-18, 0, 0), neck=(-6, 2, 0), grip=(3.0, 6.0, -.2), point=(.78, -.40, -.48),
        edge=(.4, .9, -.1), pole=(.5, -1, .3), lh=(-2.3, 5.3, .5), along=(-.9, -.3, .1), lpole=(-.3, -1, .4))
    for i in range(8):
        f = burst + 5 + i * 4
        j = .5 if i % 2 else -.5
        m.k(f, "linear", neck=(-6 + 2.5 * j, 4 * j, 3 * j), waist=(-17 + 1.2 * j, 1.5 * j, 0))
    m.mark("burst1", burst).mark("roar1", burst + 3).mark("release", F(4.0))
    m.k(F(4.65), "linear", hips=(0, -.22, .18), root=(-7, -12, 0), waist=(-16, 0, 0), neck=(-4, 2, 0), grip=(2.95, 5.9, -.25), lh=(-2.25, 5.3, .5))
    m.guard(m.n, **GUARD2)
    m.drag = .6
    return m


# on the second step of the seat, which stands behind him. The sword lies across his knees
SIT = dict(hips=(0, -3.62, .45), root=(-4, 0, 0), waist=(10, 0, 0), neck=(34, 0, 0), grip=(1.35, 2.55, -1.45), point=(-.998, .02, -.06), edge=(0, .2, -.98),
           pole=(1, -.6, .4), lh=(-.95, 2.55, -1.15), along=(.2, -.5, -.85), lpole=(-1, -.3, .4), two=(0,))
SEATED = {"r": (.45, -1.75, -12), "l": (-.45, -1.60, 14)}


def sleep():
    """Waiting, for longer than anybody: on the step below the seat, eyes down."""
    m = Move("sleep", 6.0, loop=True, base=SIT)
    m.start = SEATED
    m.note.update(floor=[(0, .8)], seat=(0, 0, 1.6), side=[(0, 1.0)])
    for f in range(0, m.n + 1, 6):
        b = math.sin(math.tau * f / m.n * 2)
        m.k(f, "linear", waist=(10 - .9 * b, 0, 0), neck=(34 + .7 * b, 0, 0), grip=(1.35, 2.55 + .012 * b, -1.45))
    for c in ("hips", "root", "point", "edge", "pole", "lh", "along", "lpole", "two"):
        m.k(0, "linear", **{c: SIT[c]})
    m.drag = 0
    return m


def wake():
    """The head comes up. He stands without using a hand, and only then takes the sword in both."""
    m = Move("wake", 3.0)
    m.start = SEATED
    m.note.update(floor=[(F(1.1), .8), (F(2.0), 0.0)], seat=(0, 0, 1.6), side=[(0, 1.0), (F(1.2), 1.0), (F(2.2), 0.0)])
    m.k(0, **SIT)
    m.k(F(.55), "inout", neck=(2, 0, 0), waist=(8, 0, 0))
    m.k(F(.80), "linear", neck=(0, 0, 0))
    m.k(F(1.30), "inout", hips=(0, -3.2, -.25), root=(22, 0, 0), waist=(18, 0, 0), neck=(-16, 0, 0), grip=(1.6, 3.3, -1.9), point=(-.94, .02, -.34), lh=(-1.3, 3.0, -.9))
    m.step("r", F(.90), F(1.20), .25, -1.05, -10, .15)
    m.step("l", F(.98), F(1.28), -.22, -.35, 20, .2)
    m.k(F(2.15), "inout", hips=(0, -.35, -.15), root=(6, -6, 0), waist=(2, 2, 0), neck=(4, 4, 0), grip=(1.6, 5.1, -1.25), point=(.12, -.62, -.78),
        edge=(.8, .4, -.4), pole=(.9, -.35, .35), lh=(-1.55, 4.55, .1), along=(0, -1, -.1))
    m.guard(m.n)
    m.step("r", F(2.30), F(2.62), .10, -.30, -10, .25)
    m.step("l", F(2.60), F(2.90), -.14, .42, 24, .2)
    m.mark("stand1", F(2.15))
    return m


def salute(name="salute"):
    """The sword upright before the visor, held for as long as it takes you to decide what you are."""
    m = begin(name, 3.0)
    hold = dict(hips=(0, -.05, 0), root=(0, -4, 0), waist=(-2, 2, 0), neck=(-2, 2, 0), grip=(.25, 6.95, -1.75), point=(0, 1, -.03), edge=(1, 0, 0),
                pole=(.9, -.6, .2), lh=(-1.0, 6.5, -1.6), along=(.3, .2, -1), lpole=(-1, -.6, .2), two=(1,))
    m.step("r", F(.05), F(.40), .02, .10, -6, .2)
    m.k(F(.70), "inout", **hold)
    m.k(F(1.45), "linear", **{**hold, "neck": (10, 2, 0)})
    m.k(F(2.10), "linear", **hold)
    m.mark("salute1", F(.70))
    m.guard(m.n)
    m.step("r", F(2.35), F(2.75), .10, -.30, -10, .2)
    return m


def death(rg, name, seconds):
    """Not thrown down: he lays the sword across the arms of the seat, sits on the step again and closes his eyes."""
    full = seconds > 2
    m = Move(name, seconds, 2, base=GUARD2)
    m.guard(0)
    if not full:
        m.k(F(.30), "out", hips=(.04, -.8, .35), root=(-8, -18, 5), waist=(-10, 0, 6), neck=(16, 14, 0), grip=(2.4, 4.4, -.6), two=(0,))
        m.k(F(.85), "in", **{**KNELT, "neck": (42, -6, 4)})
        knee_down(m, F(.05), F(.62))
        return m
    m.note.update(floor=[(F(2.8), 0.0), (F(3.7), .8)], seat=(0, 0, 1.6), tuck=[(F(2.8), 0.0), (F(3.7), 1.0)])
    # staggers, holds himself, and turns the sword flat
    m.k(F(.35), "out", hips=(.04, -.55, .25), root=(-6, -18, 4), waist=(-9, 0, 6), neck=(14, 14, 0), grip=(2.3, 4.6, -.7))
    m.k(F(1.10), "inout", hips=(0, -.45, 0), root=(6, -4, 0), waist=(8, 0, 0), neck=(24, 0, 0), grip=(1.7, 5.0, -1.9), point=(-.98, -.10, -.18),
        edge=(0, .9, -.45), lh=(-1.6, 4.8, -1.8), along=(0, -.3, -1), lpole=(-1, -.5, .2))
    # turns his back on you to lay it down: the seat is behind him
    arms = (2.75, 3.42, 1.25)
    sword = lay_down(rg, "RightGrip", arms)
    turn_ = rg.hand_rot((-1, 0, 0), (0, 1, 0))
    sword = stand_at(rg, "RightGrip", arms, turn_)
    m.k(F(1.95), "inout", hips=(0, -1.0, .45), root=(4, -52, 0), waist=(10, -38, 0), neck=(18, -20, 0), grip=(2.45, 3.7, .75), point=(-.96, -.06, .27),
        edge=(0, 1, 0), pole=(1, -.4, -.2), lh=(-1.3, 4.6, -.9))
    m.carry.append(("RightGrip", F(1.95), F(2.30), .1, sword))
    m.mark("lay1", F(2.30))
    m.step("r", F(1.4), F(1.9), .45, .15, -30, .2)
    m.k(F(2.55), "inout", hips=(0, -1.0, .35), root=(4, -16, 0), waist=(10, -8, 0), neck=(14, 0, 0), grip=(2.0, 3.8, -.4), point=(.1, -.99, -.1), edge=(1, 0, 0),
        pole=(1, -.4, .4), lh=(-1.4, 4.2, -.5))
    m.step("r", F(2.45), F(2.85), .45, -1.60, -12, .25)
    m.step("l", F(2.80), F(3.15), -.45, -1.50, 14, .25)
    seat = {**SIT, "grip": (.95, 2.35, -1.25), "point": (-.2, -.5, -.85), "edge": (1, 0, -.2), "lh": (-.95, 2.35, -1.25), "pole": (1, -.3, .5)}
    m.k(F(3.00), "linear", hips=(0, -1.6, .2), root=(20, 0, 0), waist=(16, 0, 0), neck=(-6, 0, 0))
    m.k(F(3.70), "in", **{**seat, "neck": (4, 0, 0)})
    m.k(F(3.85), "out", hips=(0, -3.70, .47), waist=(14, 0, 0))
    m.k(F(4.20), "inout", **{**seat, "neck": (2, 0, 0)})
    m.k(F(5.10), "inout", neck=(36, 4, 3), waist=(12, 0, 2))
    m.mark("sit1", F(3.70)).mark("fall1", F(3.70)).mark("nod1", F(5.10))
    return m


def overlay():
    """Phase 2 wears this over idle and walk: the left arm behind his back."""
    m = Move("phase2", 2.0, 2, loop=True, base=GUARD2)
    m.guard(0)
    m.guard(m.n)
    m.note["only"] = ("LeftShoulder", "LeftElbow", "LeftWrist")
    return m


# these hold the left arm themselves: phase 2 does not lay its own over it
OWN = ("roar2", "kneel", "rise", "pinned", "death", "death_full")


def all_moves(rg):
    moves = [
        idle("idle", 4.0), idle("ready", 3.0, amount=.75), held_guard(), idle("idle2", 3.2, GUARD2, phase=2),
        gait("walk", 1.3, (0, -1), 5.0, .60, .42, -.40),
        gait("walk_back", 1.3, (0, 1), 3.6, .64, .36, -.42),
        gait("walk_left", 1.2, (-1, 0), 3.4, .64, .34, -.48),
        gait("walk_right", 1.2, (1, 0), 3.4, .64, .34, -.48),
        gait("run", .72, (0, -1), 16.0, .30, 1.2, -.66, run=True),
        sleep(), wake(), salute(),
        # he does not roar: the salute is what the game plays where another boss would
        salute("roar"),
        measure_("attack_measure"), measure_("attack_measure_delayed", delayed=True), tides("attack_tides"), tides("attack_tides_delayed", delayed=True),
        ebb("attack_ebb"), undertow("attack_undertow"), breakwater("attack_breakwater"), highwater("attack_highwater"), highwater("attack_highwater_delayed", delayed=True),
        riposte("attack_riposte"), spring_tide("attack_spring_tide"), backwash("attack_backwash"), parry("parry"), backstep(),
        flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
        kneel(), rise(), pinned(), change(rg), overlay(),
        wake_of(measure_("attack_measure2", phase=2)), wake_of(measure_("attack_feint2", feint=True, phase=2)), tides("attack_tides2", phase=2),
        wake_of(ebb("attack_ebb2", phase=2)), undertow("attack_undertow2", phase=2), breakwater("attack_breakwater2", phase=2),
        highwater("attack_highwater2", phase=2), riposte("attack_riposte2", phase=2), parry("parry2", phase=2),
        spring_tide("attack_spring_tide2", phase=2), tide_step("attack_tide_step2"), backwash("attack_backwash2", phase=2),
        flood_line("attack_highwater_double2"),
        death(rg, "death", .9), death(rg, "death_full", 6.0),
    ]
    for m in moves:
        # backwash hops on its own
        if m.name.startswith("attack_") and not m.name.startswith("attack_backwash"):
            retreat(m, 7.0 if m.name.startswith(("attack_riposte", "attack_breakwater")) else 9.0)
        if m.name in OWN:
            m.mark("own", 0)
    return moves


# ---------------------------------------------------------------- out

def store(m, rg, frames):
    marks = dict(m.marks)
    if "stride" in m.note:
        marks["stride"] = m.note["stride"]
    only = m.note.get("only")
    names = [{k: v for k, v in f.items() if not only or k in only or k == "Root"} for f in frames]
    used = {k for f in names for k in f}
    names = [{**{k: CF() for k in used}, **f} for f in names]
    raw = S.store(m.name, names, marks)
    if only:
        raw["joints"].pop("Root", None)
    for joint, a, *_ in m.carry:
        flat = []
        for i in list(range(0, len(frames), 2)):
            p = (frames[i].get(joint) or CF()).p
            flat += [i] + [round(c * 1000) for c in p]
        raw.setdefault("at", {})[joint] = flat
    return raw


def write(raws):
    files = S.files("aurel", {k: {x: y for x, y in v.items() if x != "at"} for k, v in raws.items()})
    total = 0
    for name, text in files.items():
        text = text.replace("generated by art/mobs/animate.py from", "generated by")
        for clip, raw in raws.items():
            head = f"\t{clip} = {{\n"
            if "at" in raw and head in text:
                lines = ", ".join(f"{j} = {{ " + ", ".join(map(str, v)) + " }" for j, v in raw["at"].items())
                text = text.replace(head, head + f"\t\tat = {{ {lines} }},\n", 1)
        with open(os.path.join(ROOT, "src", "shared", "Data", "MobClips", name + ".luau"), "w", newline="\n") as f:
            f.write(text)
        total += len(text)
    return list(files), total


def strips(solved, rg, names):
    """Hands the 12 frames of each clip to Blender as part transforms."""
    job = []
    for m, frames, gone in solved:
        if (names and m.name not in names) or m.note.get("only"):
            continue
        picks = [round(i * m.n / 11) for i in range(12)]
        hits = sorted(at for k, at in m.marks.items() if k.startswith("hit"))
        for h in hits[:6]:
            # the blow itself is always one of the twelve
            i = min(range(1, 11), key=lambda i: abs(picks[i] - h) + (1000 if picks[i] in hits else 0))
            picks[i] = h
        picks.sort()
        shots = []
        for f in picks:
            parts = rg.parts(frames[f])
            g = gone[f]
            shots.append(dict(t=f / FPS, hit=f in hits, parts={p: [list(c.x), list(c.y), list(c.z), list(R.add(c.p, g))] for p, c in parts.items() if p != "HumanoidRootPart"}))
        burst = m.marks.get("burst1")
        job.append(dict(name=m.name, phase=m.phase, shots=shots, burst=None if burst is None else burst / FPS,
                        seat={"sleep": (0, 0, 1.6), "wake": (0, 0, 1.6), "death_full": (0, 0, 1.6), "roar2": SEAT_LEFT}.get(m.name)))
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    path = os.path.join(HERE, "work", "aurel_strips.json")
    with open(path, "w") as f:
        json.dump(job, f)
    import build
    build.blender(os.path.abspath(__file__), [build.windows(path)], keep=("mob ", "!!", "sheet ", "Error", "Trace", "line "))
    from PIL import Image
    for entry in job:
        png = os.path.join(OUT, "review", "creatures", "aurel_clips", entry["name"] + ".png")
        if os.path.exists(png):
            Image.open(png).convert("RGB").save(png[:-4] + ".jpg", quality=88)
            os.remove(png)


def render(path):
    import bpy
    import numpy as np
    from mathutils import Matrix

    import look
    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "aurel", "aurel.blend"))
    with open(path) as f:
        job = json.load(f)
    body = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
    seat = None
    seat_file = os.path.join(stage.OUT, "aurel_seat", "aurel_seat.blend")
    with bpy.data.libraries.load(seat_file) as (src, dst):
        dst.objects = ["Seat"]
    seat = dst.objects[0]
    bpy.context.scene.collection.objects.link(seat)
    stage.studio(False)
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def wear(clip, shot):
        for name, (x, y, z, p) in shot["parts"].items():
            obj = body.get(name)
            if obj:
                m = Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))
                obj.matrix_world = swap @ m @ swap.inverted()
        body["HeadBurst"].matrix_world = body["Head"].matrix_world
        second = clip["phase"] > 1
        burst = second and (clip["burst"] is None or shot["t"] >= clip["burst"])
        body["HeadBurst"].hide_render = not burst
        body["Head"].hide_render = burst
        changing = clip["name"] == "roar2"
        body["Crown"].hide_render = second and not changing
        for i in range(1, 6):
            body[f"Mantle{i}"].hide_render = second and not changing
        bpy.context.view_layer.update()
    for clip in job:
        seat.hide_render = not clip["seat"]
        if clip["seat"]:
            x, y, z = clip["seat"]
            seat.matrix_world = Matrix.Translation((-x, z, y))
        pts = []
        for shot in clip["shots"]:
            wear(clip, shot)
            pts.append(stage.corners([o for o in body.values() if not o.hide_render and o.name != "Weapon"]))
        if clip["seat"]:
            bpy.context.view_layer.update()
            pts.append(stage.corners([seat]))
        pts = np.concatenate(pts)
        lo, hi = pts.min(0), pts.max(0)
        box = np.array([(x, y, z) for x in (lo[0] - 1, hi[0] + 1) for y in (lo[1] - 1, hi[1] + 1) for z in (0, hi[2] + 1)])
        rows = []
        # the last one is about what somebody locked on to him sees
        for turn, lift, title in ((90, 6, "from his side"), (8, 6, "from the front"), (28, 20, "player")):
            row = []
            for shot in clip["shots"]:
                wear(clip, shot)
                stage.frame(box, turn, lift, 420, 400)
                row.append(stage.titled(look.shoot(420, 400), f"{shot['t']:.2f} s" + (" HIT" if shot["hit"] else "")))
            rows += [row[:6], row[6:]]
        stage.save([[stage.caption(f"{clip['name']}  (side, front, player)", 420 * 6, 44)]] + rows, os.path.join("aurel_clips", clip["name"]))


def main(args):
    rg = rig()
    solved, raws, report = [], {}, {}
    short = []
    only = [a for a in args if not a.startswith("-")]
    for m in all_moves(rg):
        if "--only" in args and m.name not in only:
            continue
        frames, gone = solve(m, rg)
        solved.append((m, frames, gone))
        got = measure(m, rg, frames, gone)
        if m.name.startswith("attack_"):
            blade = {k: v for k, v in m.marks.items() if k.startswith("hit") and k not in m.note.get("ghost", ())}
            found = Reach.check(lambda f: Reach.rig_arm(rg, frames[f]), blade, m.n)
            got["extension"] = {k: [round(a, 3), round(b, 3)] for k, (a, b) in found.items()}
            short += [f"{m.name}: {t}" for t in Reach.failures(found)]
            print("  arm", m.name, " ".join(f"{k} {a * 100:.0f}/{b * 100:.0f}%" for k, (a, b) in found.items()))
        report[m.name] = dict(seconds=m.n / FPS, phase=m.phase, marks={k: round(v / FPS, 3) for k, v in m.marks.items()},
                              travel=[(a / FPS, b / FPS, dx, dz) for a, b, dx, dz in m.travel], stride=m.note.get("stride"), cloth=m.note["cloth"], **got)
        floor = " ".join(f"{p} {v:.2f}" for p, v in got["floor"].items())
        hits = "; ".join(f"{h['name']} {h['at']:.2f}s reach {h['reach']:.1f} arc {h['arc'][0]:.0f}..{h['arc'][1]:.0f} y {h['low']:.1f} tip {h['speed']:.0f}/s" for h in got["hits"])
        print(f"clip {m.name}: {m.n / FPS:.2f}s slide {got['slide']:.3f} tip max {got['top']:.0f} {hits}" + (f"  !! floor {floor}" if floor else "") + f"  mantle bend {max(m.note['cloth']['bend'])} through {m.note['cloth']['through']}/{len(frames)}")
        if "--dry" not in args:
            raws[m.name] = store(m, rg, frames)
    if short:
        print("REACH GATE, nothing written:\n  " + "\n  ".join(short))
        if "--dry" not in args and "--force" not in args:
            raws = {}
    if raws and "--only" not in args:
        names, size = write(raws)
        print(f"wrote {', '.join(names)}: {size} characters")
        with open(os.path.join(HERE, "work", "aurel_clips.json"), "w") as f:
            json.dump(report, f, indent=1)
    if "--strips" in args:
        strips(solved, rg, only)


if __name__ == "__main__":
    if "--" in sys.argv:
        render(sys.argv[sys.argv.index("--") + 1])
    else:
        main(sys.argv[1:])
