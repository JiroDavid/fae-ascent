"""The motion of the three mobs of Redroot and the hive: clips_<kind>.py says what happens, this solves, measures, writes
and draws it.

    python3 art/mobs/clips_<kind>.py            MobClips/<kind>.luau, the measures and the motion sheets
    python3 art/mobs/clips_<kind>.py --dry      measures only

A pose is angles (pitch, yaw, roll) on the joints and a place for the body. Feet are places on the ground in the world:
the travel of an attack moves the body, not them, so a planted foot cannot slide. Skeleton space: +x his right, +y up,
-z forward. Upright parts lean forward with +pitch, hanging ones swing forward with -pitch."""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import skeleton as S  # noqa: E402
import pose_biped as P  # noqa: E402
from skeleton import C, R, CF  # noqa: E402

FPS = C.FPS
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CREATURES = os.path.join(HERE, "..", "out", "creatures")
REVIEW = os.path.join(HERE, "..", "out", "review", "creatures")


def F(t):
    return round(t * FPS)


EASES = {"linear": lambda t: t, "inout": lambda t: t * t * (3 - 2 * t), "in": lambda t: t * t, "out": lambda t: 1 - (1 - t) ** 2,
         "snap": lambda t: 1 - (1 - t) ** 4, "strike": lambda t: t ** 1.7, "heavy": lambda t: t ** 3}


class Clip:
    def __init__(self, name, seconds, stance, feet, loop=False):
        """stance: channel -> tuple. feet: leg -> (x, z) on the ground."""
        self.name, self.n, self.loop = name, F(seconds), loop
        self.stance = dict(stance)
        self.stance.setdefault("root", (0, 0, 0))
        self.stance.setdefault("turn", (0, 0, 0))
        self.keys = [(0, dict(self.stance), "linear")]
        self.feet = dict(feet)
        self.steps = {leg: [] for leg in feet}
        self.travel, self.marks, self.shakes = [], {}, []
        self.walker, self.speed, self.stride = None, None, None
        self.wave = None
        self.lie = []

    # ---- writing

    def key(self, t, ease="inout", **channels):
        state = dict(self.keys[-1][1])
        state.update(channels)
        assert F(t) > self.keys[-1][0] or F(t) == 0, (self.name, t)
        self.keys.append((F(t), state, ease))
        return self

    def pose(self, t, pose, ease="inout", **channels):
        state = dict(self.stance)
        state.update(pose)
        state.update(channels)
        return self.key(t, ease, **state)

    def hold(self, t, **channels):
        return self.key(t, "linear", **channels)

    def back(self, t, ease="inout"):
        return self.pose(t, {}, ease)

    def step(self, leg, t0, t1, x, z, high=.25):
        self.steps[leg].append((F(t0), F(t1), (x, z), high))
        return self

    def home(self, t0, t1, dz=0.0, high=.25):
        """Both feet back under him, one after the other, after he has travelled dz."""
        mid = (t0 + t1) / 2
        for leg, a, b in zip(self.feet, (t0, mid), (mid, t1)):
            x, z = self.feet[leg]
            self.step(leg, a, b, x, z + dz, high)
        return self

    def move(self, t0, t1, dx, dz):
        self.travel.append((F(t0), F(t1), dx, dz))
        return self

    def mark(self, name, t):
        self.marks[name] = F(t)
        return self

    def shake(self, t0, t1, amount, *joints):
        self.shakes.append((F(t0), F(t1), amount, joints))
        return self

    def down(self, t0, t1):
        """From t1 on he lies: the lowest of him is on the floor."""
        self.lie = (F(t0), F(t1))
        return self

    # ---- reading

    def gone(self, f):
        x = z = 0.0
        for a, b, dx, dz in self.travel:
            u = EASES["inout"](min(max((f - a) / max(b - a, 1), 0), 1))
            x, z = x + dx * u, z + dz * u
        return (x, 0.0, z)

    def value(self, channel, f):
        keys = self.keys
        if f >= keys[-1][0]:
            return keys[-1][1].get(channel, (0, 0, 0))
        i = next(i for i in range(1, len(keys)) if keys[i][0] >= f)
        a, b, ease = keys[i - 1], keys[i], keys[i][2]
        va, vb = a[1].get(channel, (0, 0, 0)), b[1].get(channel, (0, 0, 0))
        u = EASES[ease]((f - a[0]) / max(b[0] - a[0], 1))
        return tuple(p + (q - p) * u for p, q in zip(va, vb))

    def foot(self, leg, f):
        """Where the foot is in the world, and how high it is lifted."""
        if self.walker:
            return self.walker(leg, f)
        at = self.feet[leg]
        for a, b, to, high in sorted(self.steps[leg]):
            if f >= b:
                at = to
            elif f > a:
                u = (f - a) / (b - a)
                e = EASES["inout"](u)
                return (at[0] + (to[0] - at[0]) * e, at[1] + (to[1] - at[1]) * e), high * math.sin(math.pi * u)
            else:
                break
        return at, 0.0

    def ripple(self, seconds, speed, duty, high, phases):
        """A walk for a thing of segments, each with its own legs: they lift one after another. phases: joint -> phase."""
        self.speed, self.stride = (0.0, 0.0, -speed), speed * seconds
        self.gone = lambda f: (0.0, 0.0, -speed * f / FPS)
        span = self.stride * duty

        def at(phase, f):
            u = (f / self.n + phase) % 1
            if u < duty:
                return span / 2 - span * u / duty, 0.0
            w = (u - duty) / (1 - duty)
            return -span / 2 + span * EASES["inout"](w), high * math.sin(math.pi * w)
        self.wave = (dict(phases), at)
        self.mark("step1", 1 / FPS)
        self.mark("step2", seconds / 2 + 1 / FPS)
        return self

    def gait(self, seconds, direction, speed, duty, high):
        """A loop walked on the spot: the server moves the body at `speed`, the standing foot goes back under it."""
        T, (dx, dz) = self.n, direction
        stride = speed * seconds
        legs = list(self.feet)
        offsets = {leg: i / len(legs) for i, leg in enumerate(legs)}
        self.speed, self.stride = (dx * speed, 0.0, dz * speed), stride

        def walker(leg, f):
            u = (f / T + offsets[leg]) % 1
            span = stride * duty
            if u < duty:
                s, lift = span / 2 - span * u / duty, 0.0
            else:
                w = (u - duty) / (1 - duty)
                s, lift = -span / 2 + span * EASES["inout"](w), high * math.sin(math.pi * w)
            x, z = self.feet[leg]
            gone = speed * f / FPS
            return (x + dx * (s + gone), z + dz * (s + gone)), lift
        self.walker = walker
        self.gone = lambda f: (self.speed[0] * f / FPS, 0.0, self.speed[2] * f / FPS)
        self.mark("step1", 1 / FPS)
        self.mark("step2", seconds / 2 + 1 / FPS)
        return self


class Rig:
    """legs: name -> dict(joints=(hip,) or (hip, knee, ankle), foot=point under the leg at rest, part=...)
    weapons: name -> (part, tip at rest). lag: joint -> frames behind. ground: the lowest of him rests on the floor"""

    def __init__(self, kind, legs, weapons, lag=None, ground=False, clear=()):
        """clear: (joint, parts, depth): the joint swings up until the parts are no deeper than that in the floor"""
        with open(os.path.join(CREATURES, kind, kind + ".rig.json")) as f:
            card = json.load(f)
        with open(os.path.join(HERE, "work", kind + ".points.json")) as f:
            self.points = json.load(f)
        self.kind = kind
        self.skeleton = S.Skeleton([(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]])
        self.joints = self.skeleton.joints
        self.pivot = self.skeleton.pivot
        self.child = {n: c for n, _, c, _ in self.joints}
        self.legs = legs
        self.weapons = {n: (part, tip) for n, (part, tip) in weapons.items()}
        self.lag, self.ground, self.clear = lag or {}, ground, clear

    def parts(self, turns):
        return self.skeleton.pose(turns)

    def lowest(self, parts, names=None):
        return min(parts[p].point(q)[1] for p in (names or self.points) if p in parts for q in self.points[p])

    def _frame(self, m, f, drop):
        turns, ats = {}, {}
        root = m.value("root", f)
        turns["Root"] = CF((root[0], root[1] - drop, root[2])) * P.turn(m.value("turn", f))
        for name, _, _, _ in self.joints:
            if name == "Root":
                continue
            a = m.value(name, max(0, f - self.lag.get(name, 0)) if not m.loop else (f - self.lag.get(name, 0)) % m.n)
            for t0, t1, amount, joints in m.shakes:
                if t0 <= f <= t1 and name in joints:
                    a = (a[0] + amount * math.sin(f * 2.3 + len(name)), a[1], a[2] + amount * math.sin(f * 1.7))
            turns[name] = P.turn(a)
        miss = 0.0
        gone = m.gone(f)
        for leg, spec in self.legs.items():
            (wx, wz), lift = m.foot(leg, f)
            goal = (wx - gone[0], lift, wz - gone[2])
            joints = spec["joints"]
            hip = joints[0]
            parent = next(p for n, p, _, _ in self.joints if n == hip)
            body = self.parts(turns)[parent]
            start = body.point(self.pivot[hip])
            if len(joints) == 1:
                rest = R.sub(spec["foot"], self.pivot[hip])
                base = turns.get(hip)
                lying = m.lie and f >= m.lie[0]
                # a tilted block stands on its corner, which must not go through the floor
                for _ in range(1 if lying else 5):
                    want = R.sub(goal, start)
                    way = R.unit(want)
                    q = _arc(R.unit(rest), way)
                    slide = R.size(want) - R.size(rest)
                    ats[hip] = body.rot().inv().turn(R.mul(way, slide))
                    turns[hip] = CF(ats[hip]) * (body.rot().inv() * q)
                    if lying:
                        break
                    low = self.lowest(self.parts(turns), [self.child[hip]])
                    short = lift - spec.get("dig", .05) - low
                    if short <= .01:
                        break
                    goal = (goal[0], goal[1] + short, goal[2])
                miss = max(miss, slide - .12)
            else:
                knee = joints[1]
                ankle = joints[2] if len(joints) == 3 else None
                top, mid = self.pivot[hip], self.pivot[knee]
                end = self.pivot[ankle] if ankle else spec["foot"]
                target = (goal[0], end[1] + lift, goal[2])
                pole = P.turn(m.value("turn", f)).turn(spec.get("pole", (0, 0, -1)))
                l1, l2 = R.size(R.sub(mid, top)), R.size(R.sub(end, mid))
                miss = max(miss, R.size(R.sub(target, start)) - (l1 + l2) * .995)
                side = P.turn(m.value("turn", f)).turn((1, 0, 0))
                for _ in range(1 if ankle else 4):
                    elbow, reach = P.two_bone(start, target, l1, l2, pole)
                    w1 = P.aim(R.sub(mid, top), (1, 0, 0), R.sub(elbow, start), side)
                    w2 = P.aim(R.sub(end, mid), (1, 0, 0), R.sub(reach, elbow), side)
                    if not ankle:
                        # the foot is one piece with the shin: a bent leg must not push its claws into the floor
                        low = elbow[1] + min(w2.turn(R.sub(q, mid))[1] for q in self.points[self.child[knee]])
                        target = (target[0], target[1] - min(low, 0), target[2])
                turns[hip] = body.rot().inv() * w1
                turns[knee] = w1.inv() * w2
                if ankle:
                    turns[ankle] = w2.inv() * P.turn((0, m.value("turn", f)[1], 0))
        if m.wave:
            self._ripple(m, f, turns, ats)
        return turns, ats, miss

    def _ripple(self, m, f, turns, ats):
        phases, at = m.wave
        stood = self.parts(turns)
        delta = {}
        for joint, phase in phases.items():
            s, lift = at(phase, f)
            part = self.child[joint]
            delta[part] = (0.0, lift - self.lowest(stood, [part]), -s)
        for joint, parent, part, _ in self.joints:
            if joint not in phases:
                if parent in delta:
                    delta[part] = delta[parent]
                continue
            rel = R.sub(delta[part], delta.get(parent, (0.0, 0.0, 0.0)))
            if joint == "Root":
                turns[joint] = turns[joint].at(R.add(turns[joint].p, rel))
            else:
                ats[joint] = stood[parent].rot().inv().turn(rel)
                turns[joint] = CF(ats[joint]) * turns.get(joint, CF())

    def solve(self, m):
        drops = []
        for f in range(m.n + 1):
            d = 0.0
            while True:
                if self._frame(m, f, d)[2] <= 0 or d > 1.2 or m.lie and f >= m.lie[0]:
                    break
                d += .05
            drops.append(d)
        n = len(drops)
        at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
        wide = [max(drops[at(i + j)] for j in range(-4, 5)) for i in range(n)]
        frames, slides = [], []
        for f in range(n):
            d = max(sum(wide[at(f + j)] for j in range(-4, 5)) / 9, drops[f])
            turns, ats, _ = self._frame(m, f, d)
            lying = 0.0
            if m.lie:
                lying = EASES["inout"](min(max((f - m.lie[0]) / max(m.lie[1] - m.lie[0], 1), 0), 1))
            if lying or self.ground:
                solid = [p for p in self.points if not self.legs or not p.endswith(("Leg", "Foot"))]
                low = self.lowest(self.parts(turns), solid)
                lift = low - .02
                if not lying:
                    lift = 0 if m.value("air", f)[0] > .5 else lift
                turns["Root"] = turns["Root"].at(R.add(turns["Root"].p, (0, -lift * (1 if self.ground and not lying else lying), 0)))
            frames.append(turns)
            slides.append(ats)
        for joint, parts, depth in self.clear:
            self._lift(m, frames, joint, parts, depth)
        return frames, slides

    def _lift(self, m, frames, joint, names, depth):
        name, parent, _, pivot = next(j for j in self.joints if j[0] == joint)
        n = len(frames)

        def swung(turns, a):
            stood = self.parts(turns)
            body = stood[parent]
            far = stood[names[-1]]
            way = R.sub(far.point(self.points[names[-1]][0]), body.point(pivot))
            axis = R.cross(way, (0, 1, 0))
            if a == 0 or R.size(axis) < 1e-4:
                return turns.get(joint) or CF()
            return body.rot().inv() * S.about(R.unit(axis), a) * body.rot() * (turns.get(joint) or CF())
        need = []
        for turns in frames:
            a = 0.0
            while a < 2.2 and self.lowest(self.parts({**turns, joint: swung(turns, a)}), names) < -depth:
                a += .05
            need.append(a)
        if not any(need):
            return
        at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
        wide = [max(need[at(i + j)] for j in range(-4, 5)) for i in range(n)]
        for f in range(n):
            a = max(sum(wide[at(f + j)] for j in range(-4, 5)) / 9, need[f])
            frames[f][joint] = swung(frames[f], a)

    def tip(self, turns, name):
        part, p = self.weapons[name]
        return self.parts(turns)[part].point(p)

    def measure(self, m, frames):
        gone = [m.gone(f) for f in range(len(frames))]
        slide = 0.0
        for leg, spec in self.legs.items():
            start = None
            for f, turns in enumerate(frames):
                _, lift = m.foot(leg, f)
                if lift > .01 or (m.lie and f >= m.lie[0]):
                    start = None
                    continue
                parts = self.parts(turns)
                part = self.child[spec["joints"][-1]]
                point = self.pivot[spec["joints"][-1]] if len(spec["joints"]) == 3 else spec["foot"]
                here = R.add(parts[part].point(point), gone[f])
                if start is None or R.size(R.sub(here, start)) > 3:
                    start = here
                slide = max(slide, math.hypot(here[0] - start[0], here[2] - start[2]))
        if m.wave:
            phases, at = m.wave
            for joint, phase in phases.items():
                part = self.child[joint]
                stood = self.parts(frames[0])[part]
                foot = min(self.points[part], key=lambda q: stood.point(q)[1])
                start = None
                for f, turns in enumerate(frames):
                    if at(phase, f)[1] > .01:
                        start = None
                        continue
                    here = R.add(self.parts(turns)[part].point(foot), gone[f])
                    start = start or here
                    slide = max(slide, math.hypot(here[0] - start[0], here[2] - start[2]))
        tips = {n: [R.add(self.tip(t, n), g) for t, g in zip(frames, gone)] for n in self.weapons}
        speed = {n: [R.size(R.sub(v[i + 1], v[i])) * FPS for i in range(len(v) - 1)] for n, v in tips.items()}
        hits = []
        for name, at in sorted(m.marks.items(), key=lambda kv: kv[1]):
            if not name.startswith("hit"):
                continue
            lo, hi = max(0, at - 7), min(m.n - 1, at + 2)
            w = max(speed, key=lambda s: max(speed[s][lo:hi] or [0]))
            d = R.sub(tips[w][at], gone[at])
            angles = [math.degrees(math.atan2(R.sub(tips[w][f], gone[f])[0], -R.sub(tips[w][f], gone[f])[2])) for f in range(lo, at + 3 if at + 3 <= m.n else m.n)]
            hits.append(dict(name=name, at=at / FPS, weapon=w, reach=math.hypot(d[0], d[2]), speed=max(speed[w][lo:hi] or [0]),
                             arc=(min(angles), max(angles))))
        low, deep, when = min((min(q2[1] for q2 in [self.parts(t)[p].point(q) for q in self.points[p]]), p, i) for i, t in enumerate(frames) for p in self.points)
        return dict(slide=slide, hits=hits, low=low, deep=f"{deep}@{when / FPS:.2f}", top=max((max(v or [0]) for v in speed.values()), default=0))


def _arc(a, b):
    """The shortest turn that takes one direction to another."""
    axis = R.cross(a, b)
    size = R.size(axis)
    if size < 1e-6:
        return CF()
    return S.about(R.unit(axis), math.atan2(size, R.dot(a, b)))


# ---------------------------------------------------------------- out

def thin_at(vectors):
    keep = C._thin(vectors, lambda a, b, x: R.add(R.mul(a, 1 - x), R.mul(b, x)), lambda a, b: R.size(R.sub(a, b)) / .01, lambda a, b: False)
    return [v for i in keep for v in [i] + [round(c * C.STUDS) for c in vectors[i]]]


def raw_of(m, frames, slides):
    marks = dict(m.marks)
    if m.stride:
        marks["stride"] = m.stride
    raw = S.store(m.name, [{k: CF((0, 0, 0), v.x, v.y, v.z) if k != "Root" else v for k, v in f.items()} for f in frames], marks)
    legs = sorted({k for s in slides for k in s if k != "Root"})
    raw["at"] = {k: thin_at([s.get(k, (0, 0, 0)) for s in slides]) for k in legs}
    return raw


def text(kind, raws):
    out = ["--!strict", f"-- generated by art/mobs/clips_{kind}.py, do not edit", "return {"]
    for name, raw in raws.items():
        out += [f"\t{name} = {{", f"\t\tlength = {raw['length']},", f"\t\tfps = {raw['fps']},",
                "\t\tmarks = { " + ", ".join(f"{n} = {t}" for n, t in raw["marks"].items()) + " }," if raw["marks"] else "\t\tmarks = {},",
                "\t\tjoints = {"]
        out += [f'\t\t\t{j} = "{C.text(flat, 4)}",' for j, flat in raw["joints"].items()]
        out.append("\t\t},")
        if raw["at"]:
            out += ["\t\tat = {"] + [f'\t\t\t{j} = "{C.text(flat, 3)}",' for j, flat in raw["at"].items()] + ["\t\t},"]
        out += [f'\t\troot = "{C.text(raw["root"], 3)}",', "\t},"]
    out.append("}")
    return "\n".join(out) + "\n"


def sheets(rg, solved):
    """One row for every clip, seen from the front quarter; the attacks from the side as well."""
    job = []
    for m, frames, _ in solved:
        picks = [round(i * m.n / 9) for i in range(10)]
        hits = sorted(at for k, at in m.marks.items() if k.startswith("hit"))
        for h in hits:
            i = min(range(1, 9), key=lambda i: abs(picks[i] - h) + (1000 if picks[i] in hits else 0))
            picks[i] = h
        shots = []
        for f in sorted(picks):
            parts = rg.parts(frames[f])
            shots.append(dict(t=f / FPS, hit=f in hits, parts={p: [list(c.x), list(c.y), list(c.z), list(c.p)] for p, c in parts.items() if p != "HumanoidRootPart"}))
        job.append(dict(name=m.name, shots=shots, side=m.name.startswith("attack_")))
    path = os.path.join(HERE, "work", rg.kind + "_motion.json")
    with open(path, "w") as f:
        json.dump(job, f)
    import build
    build.blender(os.path.abspath(__file__), [rg.kind, build.windows(path)], keep=("mob ", "!!", "sheet "))
    subprocess.run(["/mnt/e/tools/fae-py/bin/python3", "-c",
                    "import glob,os,sys\nfrom PIL import Image\nfor p in glob.glob(os.path.join(sys.argv[1], sys.argv[2] + '_motion*.png')):\n"
                    "    Image.open(p).convert('RGB').save(p[:-4] + '.jpg', quality=88); os.remove(p)", REVIEW, rg.kind], check=True)


def render(kind, path):
    import bpy
    import numpy as np
    from mathutils import Matrix

    import look
    import mob_sheet
    import stage
    body, _ = mob_sheet.load(kind)
    with open(path) as f:
        job = json.load(f)
    stage.studio(False)
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def wear(shot):
        for name, (x, y, z, p) in shot["parts"].items():
            if name in body:
                m = Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))
                body[name].matrix_world = swap @ m @ swap.inverted()
        bpy.context.view_layer.update()
    pages = {"_motion_attacks": [c for c in job if c["side"]], "_motion": [c for c in job if not c["side"]]}
    w, h = 250, 220
    for page, clips in pages.items():
        rows = []
        for clip in clips:
            pts = []
            for shot in clip["shots"]:
                wear(shot)
                pts.append(stage.corners(list(body.values())))
            pts = np.concatenate(pts)
            lo, hi = pts.min(0), pts.max(0)
            box = np.array([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (0, hi[2])])
            for turn, title in ((40, ""), (90, " side")) if clip["side"] else ((40, ""),):
                row = []
                for i, shot in enumerate(clip["shots"]):
                    wear(shot)
                    stage.frame(box, turn, 8, w, h, 1.02)
                    label = (clip["name"] + title + "  " if not i else "") + f"{shot['t']:.2f}" + (" HIT" if shot["hit"] else "")
                    row.append(stage.titled(look.shoot(w, h), label))
                rows.append(row)
        stage.save(rows, kind + page)


def run(rg, moves, args):
    solved, raws, report = [], {}, {}
    only = [a for a in args if not a.startswith("-")]
    for m in moves:
        if only and m.name not in only:
            continue
        frames, slides = rg.solve(m)
        solved.append((m, frames, slides))
        got = rg.measure(m, frames)
        report[m.name] = dict(seconds=m.n / FPS, marks={k: round(v / FPS, 3) for k, v in m.marks.items()},
                              travel=[(a / FPS, b / FPS, dx, dz) for a, b, dx, dz in m.travel], stride=m.stride, **got)
        hits = "; ".join(f"{h['name']} {h['at']:.2f} {h['weapon']} reach {h['reach']:.1f} arc {h['arc'][0]:.0f}..{h['arc'][1]:.0f} tip {h['speed']:.0f}/s" for h in got["hits"])
        print(f"clip {m.name}: {m.n / FPS:.2f}s slide {got['slide']:.3f} low {got["low"]:.2f} {got["deep"] if got["low"] < -.15 else ""} {hits}")
        raws[m.name] = raw_of(m, frames, slides)
    if not only and "--dry" not in args:
        with open(os.path.join(ROOT, "src", "shared", "Data", "MobClips", rg.kind + ".luau"), "w", newline="\n") as f:
            f.write(text(rg.kind, raws))
        with open(os.path.join(HERE, "work", rg.kind + "_clips.json"), "w") as f:
            json.dump(report, f, indent=1)
        print(f"wrote MobClips/{rg.kind}.luau: {len(text(rg.kind, raws))} characters")
    if "--dry" not in args:
        sheets(rg, solved)


if __name__ == "__main__" and "--" in sys.argv:
    render(*sys.argv[sys.argv.index("--") + 1:])
