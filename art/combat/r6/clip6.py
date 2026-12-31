"""Clips for the six block body. A Six is a Clip (../clip.py) with the same channels, eases and marks, only that
- the torso is one block, so hips turn all of it and chest does nothing;
- hands: (place, aim), (place, aim, push) and at the end the space: "root" (default), "chest" (everything as if the body
  stood still) or "mix" (the arm goes with the body, the weapon points where it is told in the root's space);
- a weapon may leave the hand: toss();
- a rolling body lies on the floor by itself: tumble().
"""
import os
import sys
from math import pi, radians

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import clip as C
import rigmath as R
import body6 as B
from rigmath import CF, add, sub, mul, move, unit

FPS = 60


def reach(side, way, slide=0.0):
    """Where the fist is when the arm points this way, on a body that stands still."""
    s = 1 if side == "right" else -1
    return add((1.5 * s, 0.5, 0), mul(unit(way), B.REACH + slide))


def fist(side, way, aim, push=None, slide=0.0, space="mix"):
    return (reach(side, way, slide), aim, push or (0, -1, 0), space)


class Six(C.Clip):
    def __init__(self, name, weapon, length, home=None, loop=False):
        super().__init__(name, weapon, length)
        self.home, self.loop, self.flights, self.floors, self.spins = home, loop, [], [], []

    def guard(self, frame, ease=None, turns=0, **changes):
        pose = {**{n: C.REST[n] for n in C.REST}, **self.home, **changes}
        h = pose["hips"]
        pose["hips"] = (*h[:4], h[4] + 360 * turns, h[5])
        return self.key(frame, ease, pin=True, **pose)

    def toss(self, start, catch, frm, to, high, turns, axis=(1, 0, 0), drift=(0, 0, 0)):
        """The weapon in fist frm ("R" or "L") flies from frame start to frame catch into fist to, high studs over the
        straight way, turning so many times round an axis of its own."""
        self.flights.append((start, catch, frm, to, high, turns, axis, drift))
        self.mark(f"toss{len(self.flights)}", start)
        self.mark(f"catch{len(self.flights)}", catch)
        return self

    def twirl(self, start, end, hand, turns, axis=(1, 0, 0)):
        """The weapon goes round in the fist that holds it."""
        self.spins.append((start, end, hand, turns, axis))
        return self

    def tumble(self, start, end, soft=5):
        """Between these frames the lowest corner of the body is put on the floor."""
        self.floors.append((start, end, soft))
        return self

    def _resolve(self):
        if self.baked:
            return self.baked
        tracks = {name: self._track(name) for name in C.REST}
        for name in C.HANDS:
            s = 1 if name == "right" else -1
            keys = []
            for frame, value, ease, pin, path in tracks[name]:
                if not isinstance(value, CF):
                    torso = R.motion(C._sample(tracks["hips"], frame))
                    space = value[-1] if isinstance(value[-1], str) else "root"
                    at, aim = value[0], value[1]
                    push = value[2] if len(value) > 2 and not isinstance(value[2], str) else (0, -1, 0)
                    if space == "chest":
                        value = R.grasp(at, aim, push)
                    elif space == "mix":
                        value = torso.inv() * R.grasp(torso.point(at), aim, push)
                    else:
                        value = torso.inv() * R.grasp(at, aim, push)
                keys.append((frame, value, ease, pin, path))
            tracks[name] = keys
        self.baked = tracks
        return tracks

    def sample(self, frame, resolved=True):
        tracks = self._resolve()
        pose = {name: C._sample(tracks[name], frame) for name in C.REST if name not in C.HANDS}
        for name in C.FEET:
            pose[name] = C._step(tracks[name], frame, pose[name], pose["ride"][0])
        torso = R.motion(pose["hips"])
        for name in C.HANDS:
            s = 1.5 if name == "right" else -1.5
            cf = C._hand(tracks[name], frame, (s, 0.5, 0), torso, lambda f: R.motion(C._sample(tracks["hips"], f)))
            pose[name] = torso * cf if resolved else cf
        for name in ("gaze", "grip", "grip_at", "ride"):
            pose[name] = pose[name][0]
        return pose

    def _solve(self, pose, done):
        """done: the frames before this one. flow6.Flow looks at them."""
        return B.solve(pose)

    def frames(self):
        """Every frame: the parts, and for RW and LW who holds it (R, L or N for nobody)."""
        if getattr(self, "made", None):
            return self.made
        out, self.misses = [], []
        poses = [self.sample(f) for f in range(self.length + 1)]
        for start, end, soft in self.floors:
            ups = []
            for pose in poses:
                parts, _ = B.solve(pose)
                ups.append(R.FLOOR - 0.06 - low(parts))
            for f, up in enumerate(ups):
                k = min(1, max(0, (f - start) / soft), max(0, (end - f) / soft)) if start <= f <= end else 0
                k = k * k * (3 - 2 * k)
                if k > 0:
                    h = poses[f]["hips"]
                    poses[f]["hips"] = (h[0], h[1] + up * k, *h[2:])
                    for name in C.HANDS:
                        poses[f][name] = move(0, up * k, 0) * poses[f][name]
        for pose in poses:
            parts, miss = self._solve(pose, out)
            parts["hold"] = {"RW": "R", "LW": "L"}
            parts["grip"], parts["grip_at"] = pose["grip"], pose["grip_at"]
            self.misses.append(miss)
            out.append(parts)
        for start, end, hand, turns, axis in self.spins:
            for f in range(start, self.length + 1):
                x = min(1, (f - start) / (end - start))
                key = hand + "W"
                out[f][key] = out[f][key] * about(axis, 2 * pi * turns * x)
        swapped = {"RW": "RW", "LW": "LW"}
        # which weapon (by the fist it began in) is where; a catch hands it to another fist for good
        fists = [{"R": p["RW"], "L": p["LW"]} for p in out]
        where = {"RW": "R", "LW": "L"}
        plan = {"RW": [], "LW": []}
        for start, catch, frm, to, high, turns, axis, drift in sorted(self.flights):
            who = next(w for w in where if where[w] == frm and not any(a <= start < b for a, b, *_ in plan[w]))
            plan[who].append((start, catch, frm, to, high, turns, axis, drift))
            where[who] = to
        for who, flights in plan.items():
            at = "R" if who == "RW" else "L"
            for f in range(self.length + 1):
                state = at
                cf = None
                for start, catch, frm, to, high, turns, axis, drift in flights:
                    if f >= catch:
                        state = to
                    elif f > start:
                        a, b = fists[start][frm], fists[catch][to]
                        x = (f - start) / (catch - start)
                        p = add(add(mul(a.p, 1 - x), mul(b.p, x)), mul(add((0, high, 0), drift), 4 * x * (1 - x)))
                        cf = R.from_quat(R.slerp(a.quat(), b.quat(), x), p) * about(axis, 2 * pi * turns * x)
                        state = "N"
                out[f][who] = cf if state == "N" else fists[f][state]
                out[f]["hold"][who] = state
        self.made = out
        return out


def about(axis, a):
    turn = {(1, 0, 0): R.rx, (0, 1, 0): R.ry, (0, 0, 1): R.rz}[tuple(axis)]
    return turn(a)


def corners(cf, s):
    return [cf.point((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]


def low(parts):
    return min(p[1] for name in B.PARTS for p in corners(parts[name], B.SIZES[name]))


# ---------------------------------------------------------------- the exported form
# parts are kept relative to the torso, a weapon relative to the arm that holds it (or the root while it flies), so a
# blend between two clips can never pull it out of the fist
TRACKS = ("Torso", "Head", "RA", "LA", "RL", "LL", "RW", "LW")
# the weapons with something in the left fist: a second one, the shield, or the lute, which is held by its neck. The fan
# is there while the lute's clips stand in for it. daggers and lute stay for the scripts that still draw those clips
LEFT = ("dual_blades", "claws", "sword_shield", "fan", "daggers", "lute")
ROOM = {"Torso": (0.12, 0.006), "RL": (0.2, 0.01), "LL": (0.2, 0.01)}


def local(parts, name):
    if name == "Torso":
        return parts[name]
    if name in ("RW", "LW"):
        hold = parts["hold"][name]
        return parts[name] if hold == "N" else parts[hold + "A"].inv() * parts[name]
    return parts["Torso"].inv() * parts[name]


def pack(clip, loose=1):
    """loose: so many times further off than usual a frame may be before it gets a key."""
    frames = clip.frames()
    raw = {"length": round(clip.length / FPS, 4), "loop": clip.loop, "marks": {n: round(f / FPS, 4) for n, f in clip.marks.items()},
           "tracks": {}, "hold": {}, "grip": []}
    for name in TRACKS:
        if name == "LW" and clip.weapon not in LEFT:
            continue
        cfs = [local(p, name) for p in frames]
        degrees, studs = (loose * v for v in ROOM.get(name, (0.4, 0.008)))
        holds = [p["hold"][name] for p in frames] if name in ("RW", "LW") else ["T"] * len(frames)
        runs, a = [], 0
        for f in range(1, len(frames) + 1):
            if f == len(frames) or holds[f] != holds[a]:
                runs.append((a, f - 1))
                a = f
        keep = []
        for a, b in runs:
            part = [(cf.quat(), cf.p) for cf in cfs[a:b + 1]]

            def mixed(p, q, x):
                return R.slerp(p[0], q[0], x), add(mul(p[1], 1 - x), mul(q[1], x))

            def off(p, q):
                return max(R.quat_angle(p[0], q[0]) / degrees, R.size(sub(p[1], q[1])) / studs)
            # never one key alone: the last frame before somebody else holds it has to be there
            found = C._thin(part, mixed, off, lambda p, q: R.quat_angle(p[0], q[0]) > 80)
            keep += sorted({a + k for k in found} | {a, b})
        flat = []
        for f in keep:
            q = cfs[f].quat()
            flat += [f] + [round(c * 1000) for c in cfs[f].p] + [round(c * 10000) for c in q]
        raw["tracks"][name] = flat
        if name in ("RW", "LW"):
            raw["hold"][name] = [(a, holds[a]) for a, _ in runs]
    last = None
    for f, p in enumerate(frames):
        now = (round(p["grip"], 2), round(p["grip_at"], 2))
        if now != last:
            raw["grip"].append((f, *now))
            last = now
    if getattr(clip, "travels", None):
        raw["travel"] = [(a, b, round(d, 3)) for a, b, d in sorted(clip.travels)]
    return raw


def lua(name, raw):
    out = [f"\t{name} = {{", f"\t\tlength = {raw['length']},", f"\t\tloop = {str(raw['loop']).lower()},",
           "\t\tmarks = { " + ", ".join(f"{k} = {v}" for k, v in sorted(raw["marks"].items(), key=lambda m: (m[1], m[0]))) + " },",
           "\t\tgrip = { " + ", ".join("{ %d, %g, %g }" % g for g in raw["grip"]) + " },",
           "\t\thold = { " + ", ".join(f"{k} = {{ " + ", ".join('{ %d, "%s" }' % h for h in v) + " }" for k, v in raw["hold"].items()) + " },",
           "\t\ttracks = {"]
    for track, flat in raw["tracks"].items():
        out.append(f"\t\t\t{track} = {{ {', '.join(map(str, flat))} }},")
    out += ["\t\t},"]
    if "travel" in raw:
        out.append("\t\ttravel = { " + ", ".join("{ %d, %d, %g }" % t for t in raw["travel"]) + " },")
    out += ["\t},"]
    return "\n".join(line if line != "\t\tmarks = {  }," else "\t\tmarks = {}," for line in out)
