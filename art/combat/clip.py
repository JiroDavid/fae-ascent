"""How a move is written down: docs/combat/AUTHORING.md has the whole story and a worked example.

    c = Clip("m1_1", "greatsword", 96)          # 96 frames at 60 fps
    c.guard(0)                                  # the pose the weapon idles in
    c.key(10, hips=(0, -.4, .3, 0, -35, 0), right=((1.2, .8, .1), (.3, .6, .7)), grip=1, ease="out")
    c.hit(34, ...)                              # a key and the mark hit1
    c.mark("recover", 60)
    c.guard(96)

Every channel has its own keys. A key only touches the channels it names; the others pass through that frame undisturbed.
"""
import json
import os
from math import sqrt, sin, pi, acos, degrees

import rigmath as R
from rigmath import CF, move

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 60
GUARDS = json.load(open(os.path.join(HERE, "guards.json")))
WEAPONS = json.load(open(os.path.join(HERE, "weapons.json")))
# which hands hold a weapon mesh; a shield is the extra piece on the left arm
HELD = {"daggers": ("Right", "Left"), "claws": ("Right", "Left"), "lute": ("Left",)}

REST = {
    "hips": (0, 0, 0, 0, 0, 0), "chest": (0, 0, 0), "head": (0, 0, 0), "gaze": (1,),
    "right": ((1.5, -0.9, 0), (0, 0, -1)), "left": ((-1.5, -0.9, 0), (0, 0, -1)),
    "grip": (0,), "grip_at": (R.GRIP,), "ride": (0,),
    "right_foot": (0.5, 0, 0, 0, 0), "left_foot": (-0.5, 0, 0, 0, 0),
    "right_elbow": (0.75, -1, 0.45), "left_elbow": (-0.75, -1, 0.45),
    "right_knee": (0.35, 0, -1), "left_knee": (-0.35, 0, -1),
}
HANDS, FEET = ("right", "left"), ("right_foot", "left_foot")
STRIKERS = ("RightHand", "LeftHand", "RightFoot", "LeftFoot", "Butt")
WIDTH = {name: len(value) for name, value in REST.items() if name not in HANDS}

def _back(x):
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2

# how a key is reached. "flow" is not in here: it runs through its keys without stopping
EASES = {
    "linear": lambda x: x,
    "in": lambda x: x * x,                       # speeds up into the key
    "strike": lambda x: x ** 3,                  # hard into contact, the biggest step is the last one
    "snap": lambda x: x ** 5,                    # almost nothing, then everything
    "out": lambda x: 1 - (1 - x) ** 2,           # slows down into the key
    "heavy": lambda x: 1 - (1 - x) ** 3,
    "expo": lambda x: 1 - 2 ** (-9 * x) * (1 - x),  # there at once, then drifts
    "inout": lambda x: x * x * (3 - 2 * x),
    "back": _back,                               # goes a little too far and comes home
    "hold": lambda x: 1 if x >= 1 else 0,        # stepped: stays on the old key until this one
}


# the race whose clips are being made, set by author.load
RACE = None


def guard(weapon):
    """The channels of the pose a weapon idles in, as a dict to change and pass to key(). A race with a stance.ready in
    its kit has its own, see guards.luau."""
    pose = GUARDS.get(f"{RACE}:{weapon}") or GUARDS[weapon]
    return {name: tuple(v) if isinstance(v, list) else v for name, v in pose.items()}


def mirror(pose):
    """The same pose seen in a mirror, for a swing that comes back the other way."""
    def v(p): return (-p[0],) + tuple(p[1:])
    out = {}
    for name, value in pose.items():
        other = name.replace("right", "#").replace("left", "right").replace("#", "left")
        if name == "hips":
            out[name] = (-value[0], value[1], value[2], value[3], -value[4], -value[5])
        elif name in ("chest", "head"):
            out[name] = (value[0], -value[1], -value[2])
        elif name in HANDS:
            out[other] = tuple(v(p) if isinstance(p, (tuple, list)) else p for p in value)
        elif name in FEET:
            f = _foot(value)
            out[other] = (-f[0], f[1], f[2], -f[3], f[4])
        elif name.endswith(("elbow", "knee")):
            out[other] = v(value)
        else:
            out[name] = value
    return out


def _foot(value):
    return tuple(float(c) for c in value) + (0.0,) * (5 - len(value))


class Baked:
    """A clip that was moved by hand in Blender and saved with rig.py --export: races/<race>_<name>.json"""

    def __init__(self, race, name):
        with open(os.path.join(HERE, "races", f"{race}_{name}.json")) as f:
            self.raw = json.load(f)
        self.name, self.weapon, self.length = name, self.raw["weapon"], self.raw["frames"]
        self.marks = {n: round(t * FPS) for n, t in self.raw["marks"].items()}


class Clip:
    def __init__(self, name, weapon, length, holder=None):
        self.name, self.weapon, self.length = name, weapon, length
        self.holder = holder or ("left" if weapon == "lute" else "right")
        self.tracks = {name: [] for name in REST}   # (frame, value, ease, pinned)
        self.marks, self.lags = {}, {}
        # hit number -> the part that strikes it, for a blow that is not given with the held weapon
        self.strikers = {}
        self.baked = None
        # True lifts the heel of a standing foot as far as it takes to keep the shin out of the floor
        self.heels = False

    # ---- writing
    def key(self, frame, ease=None, path="chest", pin=False, **channels):
        """ease: a name for every channel of this key, or a dict { channel: name, "*": name }.
        path: "chest" carries the hands with the turning chest on the way to this key, "root" moves them straight,
        for a thrust or a weapon stuck in the ground. pin: lag() leaves this key where it is."""
        assert 0 <= frame <= self.length, f"{self.name}: frame {frame} is outside the clip"
        for name, value in channels.items():
            assert name in REST, f"{self.name}: no channel called {name}, there are {', '.join(REST)}"
            if name in FEET:
                value = _foot(value)
            elif name not in HANDS:
                value = tuple(value) if isinstance(value, (tuple, list)) else (value,)
                assert len(value) == WIDTH[name], f"{self.name} frame {frame}: {name} takes {WIDTH[name]} numbers"
            how = (ease.get(name, ease.get("*")) if isinstance(ease, dict) else ease)
            how = how or ("inout" if name in FEET else "flow")
            assert how == "flow" or how in EASES, f"{self.name}: no ease called {how}"
            track = self.tracks[name]
            track[:] = [k for k in track if k[0] != frame] + [(frame, value, how, pin, path)]
            track.sort(key=lambda k: k[0])
        self.baked = None
        return self

    def guard(self, frame, ease=None, turns=0, **changes):
        """The idle pose of the weapon. turns: how many whole turns to the left the body has made by now."""
        pose = {**{n: REST[n] for n in REST}, **guard(self.weapon), **changes}
        h = pose["hips"]
        pose["hips"] = (*h[:4], h[4] + 360 * turns, h[5])
        return self.key(frame, ease, pin=True, **pose)

    def start_from(self, other, frame):
        """Begin where another clip is at that frame, for a combo hit that winds up out of the last one."""
        pose = other.sample(frame, resolved=False)
        for name, value in pose.items():
            if name in REST:
                self.key(0, pin=True, **{name: value})
        return self

    def hit(self, frame, ease="strike", **channels):
        n = sum(1 for m in self.marks if m.startswith("hit")) + 1
        self.mark(f"hit{n}", frame)
        return self.key(frame, ease, pin=True, **channels)

    def mark(self, name, frame):
        assert 0 <= frame <= self.length, f"{self.name}: mark {name} is outside the clip"
        self.marks[name] = frame
        return self

    def striker(self, hit, part):
        """Says that this hit is a kick, a cast or a blow with the back end of the weapon (Butt). The report then measures
        that part instead of the tip."""
        assert part in STRIKERS, f"{self.name}: {part} cannot strike, there are {', '.join(STRIKERS)}"
        self.strikers[hit] = part
        return self

    def lag(self, **frames):
        """Shift all keys of a channel that are not pinned: lag(right=2, chest=-1) lets the hand follow the body."""
        self.lags.update(frames)
        self.baked = None
        return self

    # ---- reading
    def _track(self, name):
        keys, late = self.tracks[name], self.lags.get(name, 0)
        if not keys:
            return [(0, _foot(REST[name]) if name in FEET else REST[name], "flow", True, "chest")]
        out = []
        for frame, value, ease, pin, path in keys:
            if not pin and 0 < frame < self.length:
                frame = max(0, min(self.length, frame + late))
            if out and frame <= out[-1][0]:
                frame = out[-1][0] + 0.01
            out.append((frame, value, ease, pin, path))
        return out

    def _resolve(self):
        if self.baked:
            return self.baked
        tracks = {name: self._track(name) for name in REST}
        for name in HANDS:
            sign, side = (1, "Right") if name == "right" else (-1, "Left")
            keys = []
            for frame, value, ease, pin, path in tracks[name]:
                if not isinstance(value, CF):
                    hips = _sample(tracks["hips"], frame)
                    upper = R.torso(hips, _sample(tracks["chest"], frame))[1]
                    rest = R.torso(REST["hips"], REST["chest"])[1]
                    at, aim = value[0], value[1]
                    space = value[-1] if isinstance(value[-1], str) else "root"
                    push = value[2] if len(value) > 2 and not isinstance(value[2], str) else None
                    chest = rest if space in ("chest", "hips") else upper
                    if space == "hips":
                        turned = R.motion(hips)
                    push = push or R.sub(at, chest.point(R.c0(side + "Shoulder")))
                    cf = R.grasp(at, aim, push)
                    if space == "hips":
                        cf, chest = turned * cf, upper
                    value = chest.inv() * cf
                keys.append((frame, value, ease, pin, path))
            tracks[name] = keys
        self.baked = tracks
        return tracks

    def sample(self, frame, resolved=True):
        """Every channel at a frame; hands as frames from the middle of the body, or in chest space."""
        tracks = self._resolve()
        pose = {name: _sample(tracks[name], frame) for name in REST if name not in HANDS}
        for name in FEET:
            pose[name] = _step(tracks[name], frame, pose[name], pose["ride"][0])
        upper = R.torso(pose["hips"], pose["chest"])[1]

        def torso_at(f):
            return R.torso(_sample(tracks["hips"], f), _sample(tracks["chest"], f))[1]
        for name in HANDS:
            cf = _hand(tracks[name], frame, R.c0("RightShoulder" if name == "right" else "LeftShoulder"), upper, torso_at)
            pose[name] = upper * cf if resolved else cf
        if resolved:
            for name in ("gaze", "grip", "grip_at", "ride"):
                pose[name] = pose[name][0]
            pose["holder"] = self.holder
        return pose

    def solve(self):
        """Joint Transforms of every frame, and how far hands and feet stayed from where they were asked to be."""
        sides, frames, misses = {}, [], []
        poses = [self.sample(f) for f in range(self.length + 1)]
        for pose in lift_heels(poses) if self.heels else poses:
            miss = {}
            frames.append(R.solve(pose, sides, miss))
            misses.append(miss)
        return frames, misses


def _segment(keys, frame):
    if frame <= keys[0][0]:
        return 0, 0, 0
    for i in range(len(keys) - 1):
        if frame < keys[i + 1][0]:
            return i, i + 1, (frame - keys[i][0]) / (keys[i + 1][0] - keys[i][0])
    return len(keys) - 1, len(keys) - 1, 0


def _hermite(times, values, i, x):
    """Through all keys without a stop, but never past them: a channel turns round exactly on its key."""
    dt = times[i + 1] - times[i]
    out = []
    for c in range(len(values[0])):
        def slope(k):
            if k <= 0 or k >= len(times) - 1:
                return 0.0
            a = (values[k][c] - values[k - 1][c]) / (times[k] - times[k - 1])
            b = (values[k + 1][c] - values[k][c]) / (times[k + 1] - times[k])
            if a * b <= 0:
                return 0.0
            wa, wb = 2 * (times[k + 1] - times[k]) + (times[k] - times[k - 1]), (times[k + 1] - times[k]) + 2 * (times[k] - times[k - 1])
            return (wa + wb) / (wa / a + wb / b)
        p, q, m, n = values[i][c], values[i + 1][c], slope(i) * dt, slope(i + 1) * dt
        x2, x3 = x * x, x * x * x
        out.append((2 * x3 - 3 * x2 + 1) * p + (x3 - 2 * x2 + x) * m + (3 * x2 - 2 * x3) * q + (x3 - x2) * n)
    return tuple(out)


def _sample(keys, frame):
    a, b, x = _segment(keys, frame)
    if a == b:
        return keys[a][1]
    if keys[b][2] == "flow":
        return _hermite([k[0] for k in keys], [k[1] for k in keys], a, x)
    e = EASES[keys[b][2]](x)
    return tuple(p + (q - p) * e for p, q in zip(keys[a][1], keys[b][1]))


def _step(keys, frame, spec, ride):
    """A foot that has to go somewhere is lifted on the way, unless its keys already lift it."""
    a, b, x = _segment(keys, frame)
    if a == b:
        return spec
    p, q = keys[a][1], keys[b][1]
    far = sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)
    if far < 0.02 or p[2] > 0.02 or q[2] > 0.02:
        return spec
    # up before it travels and down after it has arrived, so it does not scrape
    lift = min(1, sin(pi * x) * 1.7) * min(0.45, max(0.12, far * 0.3))
    return (spec[0], spec[1], spec[2] + lift * (1 - ride), spec[3], spec[4])


def _hand(keys, frame, shoulder, upper, torso_at):
    a, b, x = _segment(keys, frame)
    if a == b:
        return keys[a][1]
    ease, path = keys[b][2], keys[b][4]
    p, q = keys[a][1], keys[b][1]
    if path == "root":
        e = EASES.get(ease, EASES["inout"])(x)
        p, q = torso_at(keys[a][0]) * p, torso_at(keys[b][0]) * q
        cf = R.from_quat(R.slerp(p.quat(), q.quat(), e), R.add(R.mul(p.p, 1 - e), R.mul(q.p, e)))
        return upper.inv() * cf
    if ease != "flow":
        e = EASES[ease](x)
        at = R.add(shoulder, _swing(R.sub(p.p, shoulder), R.sub(q.p, shoulder), e))
        return R.from_quat(R.slerp(p.quat(), q.quat(), e), at)
    times = [k[0] for k in keys]
    turns, arms = [], []
    for k in keys:
        quat = k[1].quat()
        if turns and sum(i * j for i, j in zip(turns[-1], quat)) < 0:
            quat = tuple(-c for c in quat)
        turns.append(quat)
        arm = R.sub(k[1].p, shoulder)
        arms.append((*R.unit(arm), R.size(arm)))
    turn, arm = _hermite(times, turns, a, x), _hermite(times, arms, a, x)
    way = R.unit(arm[:3]) if R.size(arm[:3]) > 0.1 else R.unit(R.add(R.mul(arms[a], 1 - x), R.mul(arms[b], x)))
    return R.from_quat(turn, R.add(shoulder, R.mul(way, arm[3])))


def _swing(p, q, e):
    """From one arm position to another around the shoulder instead of through it."""
    a, b = R.size(p), R.size(q)
    straight = R.add(R.mul(p, 1 - e), R.mul(q, e))
    if a < 0.05 or b < 0.05:
        return straight
    angle = acos(R.clamp(R.dot(p, q) / (a * b), -1, 1))
    if angle < 0.05 or angle > 3:
        return straight
    s = sin(angle)
    way = R.add(R.mul(R.unit(p), sin((1 - e) * angle) / s), R.mul(R.unit(q), sin(e * angle) / s))
    return R.mul(way, a + (b - a) * e)


# ---------------------------------------------------------------- the exported form

QUAT, STUDS = 10000, 1000
# how far a blend between two kept keys may be off, in degrees and studs. A leg is 3.3 studs long and hangs on the hips:
# half a degree there is a foot that shivers, half a degree in a wrist is nothing
TOLERANCE = {"Root": 0.05, "Waist": 0.2, "Neck": 0.4, "Shoulder": 0.25, "Elbow": 0.3, "Wrist": 0.4, "Hip": 0.25, "Knee": 0.25, "Ankle": 0.4}
# the leg of a foot that stands on the ground
PLANTED = {"Hip": 0.05, "Knee": 0.05, "Ankle": 0.1}
# the arm of a hand that holds on to a ledge
HOLDING = {"Waist": 0.05, "Shoulder": 0.05, "Elbow": 0.05, "Wrist": 0.1}
WITHIN_DEGREES, WITHIN_STUDS, WIDEST = 0.25, 0.002, 80


def _thin(values, rebuild, error, far, room=None):
    """Which frames to keep so that blending between them stays close to every frame: error under 1, or under room[i]."""
    keep = {0, len(values) - 1}
    stack = [(0, len(values) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        worst, where = 0, None
        for i in range(a + 1, b):
            e = error(rebuild(values[a], values[b], (i - a) / (b - a)), values[i]) / (room[i] if room else 1)
            if e > worst:
                worst, where = e, i
        if worst > 1 or far(values[a], values[b]):
            where = where if worst > 1 else (a + b) // 2
            keep.add(where)
            stack += [(a, where), (where, b)]
    keep = sorted(keep)
    if len(keep) == 2 and error(values[0], values[-1]) < 0.1:
        keep = [0]
    return keep


def export(clip):
    """The raw clip of src/shared/Rules/Clip.luau as a dict."""
    if isinstance(clip, Baked):
        return clip.raw
    frames, _ = clip.solve()
    return pack(clip, frames)


def standing(bodies, side):
    """For every frame whether the ball of this foot is on the ground."""
    return [b[side + "Foot"].point((0, -0.15, -0.4))[1] < R.FLOOR + 0.04 for b in bodies]


def pack(clip, frames, down=None, held=None):
    """down, held: side -> for every frame whether that foot stands or that hand holds on to something, for clips whose
    contacts are not on the floor. Without them standing() says it and no hand is held."""
    raw = {"length": round(clip.length / FPS, 4), "fps": FPS,
           "marks": {n: round(f / FPS, 4) for n, f in sorted(clip.marks.items(), key=lambda m: m[1])}, "joints": {}}
    bodies = [R.forward(t) for t in frames]
    down = down or {side: standing(bodies, side) for side in ("Right", "Left")}
    held = held or {}
    for name in R.ORDER:
        quats = []
        for t in frames:
            q = t[name].quat()
            if quats and sum(i * j for i, j in zip(quats[-1], q)) < 0:
                q = tuple(-c for c in q)
            quats.append(q)
            if name != "Root":
                assert R.size(t[name].p) < 1e-3, f"{clip.name}: {name} came loose"
        side = "Right" if name.startswith("Right") else "Left" if name.startswith("Left") else ""
        kind = name[len(side):]
        room = [TOLERANCE[kind]] * len(quats)
        if kind in PLANTED:
            room = [PLANTED[kind] if any(down[side][max(0, f - 1):f + 2]) else TOLERANCE[kind] for f in range(len(quats))]
        grips = [held[s] for s in held if s == side or kind == "Waist"] if kind in HOLDING else []
        if any(map(any, grips)):
            room = [HOLDING[kind] if any(any(g[max(0, f - 1):f + 2]) for g in grips) else room[f] for f in range(len(quats))]
        keep = _thin(quats, R.slerp, R.quat_angle, lambda a, b: R.quat_angle(a, b) > WIDEST, room)
        flat = []
        for i in keep:
            flat += [i] + [round(c * QUAT) for c in quats[i]]
        raw["joints"][name] = flat
    places = [t["Root"].p for t in frames]
    keep = _thin(places, lambda a, b, x: R.add(R.mul(a, 1 - x), R.mul(b, x)),
                 lambda a, b: R.size(R.sub(a, b)) / WITHIN_STUDS, lambda a, b: False)
    raw["root"] = [n for i in keep for n in [i] + [round(c * STUDS) for c in places[i]]]
    return raw


# Data/Clips stores a track as text, about a third of the size of the numbers. Rules/Clip.luau reads it back.
# digits are printable characters from # on, without the backslash: 90 of them
BASE, HALF = 90, 0.7072


def _digits(n, count):
    out = ""
    for _ in range(count):
        d = 35 + n % BASE
        out = chr(d + 1 if d >= 92 else d) + out
        n //= BASE
    assert n == 0
    return out


def text(flat, width):
    """A joint (width 4): frame x 4 + the place of the largest part, then the other three parts, two digits each. The
    root (width 3): two digits for the frame, three for each of x, y, z in tenths of a thousandth."""
    out = ""
    for i in range(0, len(flat), width + 1):
        frame, value = flat[i], flat[i + 1:i + 1 + width]
        if width == 3:
            out += _digits(frame, 2) + "".join(_digits(round(c * 10) + 364500, 3) for c in value)
            continue
        size = sqrt(sum(c * c for c in value))
        q = [c / size for c in value]
        big = max(range(4), key=lambda j: abs(q[j]))
        q = [-c for c in q] if q[big] < 0 else q
        out += _digits(frame * 4 + big, 2)
        out += "".join(_digits(round((c / HALF + 1) / 2 * (BASE * BASE - 1)), 2) for j, c in enumerate(q) if j != big)
    return out


def replay(raw, frame):
    """Joint Transforms out of an exported clip, blended like ClipPlayer.luau does it."""
    out = {}
    for name in R.ORDER:
        flat = raw["joints"].get(name) or [0, 0, 0, 0, QUAT]
        a, b, x = _flat(flat, 5, frame)
        out[name] = R.from_quat(R.slerp(flat[a + 1:a + 5], flat[b + 1:b + 5], x) if x else flat[a + 1:a + 5])
    flat = raw["root"] or [0, 0, 0, 0]
    a, b, x = _flat(flat, 4, frame)
    at = tuple((p + (q - p) * x) / STUDS for p, q in zip(flat[a + 1:a + 4], flat[b + 1:b + 4]))
    out["Root"] = out["Root"].at(at)
    return out


def _flat(flat, width, frame):
    last = len(flat) - width
    if frame >= flat[last]:
        return last, last, 0
    for i in range(0, last, width):
        if flat[i] <= frame < flat[i + width]:
            return i, i + width, (frame - flat[i]) / (flat[i + width] - flat[i])
    return 0, 0, 0


# ---------------------------------------------------------------- weapons and checks

def meshes(weapon, tier="fae"):
    """(mesh name, hand) of everything held."""
    out = []
    for name in WEAPONS:
        kind = name.replace("_Glow", "")
        if kind == f"HW_{weapon}_{tier}":
            out += [(name, side) for side in HELD.get(weapon, ("Right",))]
        elif weapon == "sword_shield" and kind == f"HW_shield_{tier}":
            out.append((name, "Left"))
    return out


def blade(weapon, tier="fae"):
    """How far in front of the hand a weapon starts and ends, along the way it points."""
    w = WEAPONS[f"HW_{weapon}_{tier}"]
    tip = -(w["at"][2] - w["size"][2] / 2)
    return tip * 0.35, tip


def butt(weapon, tier="fae"):
    """How far a weapon sticks out behind the hand."""
    w = WEAPONS[f"HW_{weapon}_{tier}"]
    return w["at"][2] + w["size"][2] / 2


def butt_end(parts, weapon, side="Right"):
    return (parts[side + "Hand"] * CF(R.WEAPON_AT)).point((0, 0, butt(weapon)))


def tip(parts, weapon, side="Right"):
    near, far = blade(weapon)
    hand = parts[side + "Hand"] * CF(R.WEAPON_AT)
    if weapon == "scythe":
        # the blade stands out sideways from the end of the haft
        w = WEAPONS["HW_scythe_fae"]
        edge = w["at"][1] + (w["size"][1] / 2 if w["at"][1] > 0 else -w["size"][1] / 2)
        return hand.point((0, edge * 0.25, -far + 0.7)), hand.point((0, edge, -far + 0.7))
    return hand.point((0, 0, -near)), hand.point((0, 0, -far))


def report(clip):
    """What can be measured about a clip, as lines of text. Lines with !! deserve a look."""
    raw = export(clip)
    bodies = [R.forward(replay(raw, f)) for f in range(clip.length + 1)]
    drawn = isinstance(clip, Clip)
    misses = clip.solve()[1] if drawn else []
    named = {int(n[3:]): f for n, f in clip.marks.items() if n.startswith("hit")}
    hits = [f for _, f in sorted(named.items())]
    strikers = getattr(clip, "strikers", {})
    lines = [f"{clip.name}  {clip.weapon}  {clip.length} frames = {clip.length / FPS:.2f} s, "
             f"first hit at {hits[0] / clip.length:.0%}" if hits else f"!! {clip.name} has no hit",
             "marks  " + "  ".join(f"{n} f{f} ({f / FPS:.3f} s)" for n, f in sorted(clip.marks.items(), key=lambda m: m[1]))]
    speeds = {side: _speed([tip(b, clip.weapon, side)[1] for b in bodies]) for side in HELD.get(clip.weapon, ("Right",))}
    for part in set(strikers.values()):
        speeds[part] = _speed([butt_end(b, clip.weapon) if part == "Butt" else b[part].p for b in bodies])
    before_it = -99
    for n, h in sorted(named.items()):
        # with a weapon in each hand the one that is faster as the blow lands gives it
        by = strikers.get(n) or max((s for s in speeds if s not in STRIKERS), key=lambda s: max(speeds[s][max(1, h - 3):h + 2]))
        speed = speeds[by]
        # the follow through of the hit before is not the way to this one
        near = range(max(1, h - 12, before_it + 3), min(len(speed), h + 5))
        before_it = h
        top = max(near, key=lambda f: speed[f])
        before = speed[1:max(2, h - 6)]
        calm = sum(before) / len(before)
        warn = "" if h - 2 <= top <= h else "!! "
        lines.append(f"   {warn}hit f{h} by the {by if by in STRIKERS else by.lower() + ' weapon'}: fastest at f{top} "
                     f"({top - h:+d}) with {speed[top]:.2f}, {speed[top] / max(calm, 1e-3):.1f}x the wind-up average")
    for side in HELD.get(clip.weapon, ("Right",)):
        tips = [tip(b, clip.weapon, side)[1] for b in bodies]
        speed = speeds[side]
        lines.append(f"tip speed, {side.lower()} hand, studs per frame:")
        for i in range(0, len(speed), 12):
            lines.append(f"   f{i:3d}  " + " ".join(f"{s:5.2f}" for s in speed[i:i + 12]))
        low = [(f, t[1] - R.FLOOR) for f, t in enumerate(tips) if t[1] < R.FLOOR - 0.05]
        if low:
            lines.append(f"!! the tip is under the floor at f{low[0][0]}-f{low[-1][0]}, deepest {min(d for _, d in low):.2f}")
        inside = _through(bodies, clip.weapon, side)
        if inside:
            lines.append(f"!! the weapon runs through the body: {_runs(inside)}")
        back = butt(clip.weapon)
        if back > 0.6:
            ends = [(b[side + "Hand"] * CF(R.WEAPON_AT)).point((0, 0, back))[1] - R.FLOOR for b in bodies]
            low = [f for f, y in enumerate(ends) if y < -0.05]
            if low:
                lines.append(f"!! the butt end is under the floor: {_runs(low)}, deepest {min(ends):.2f}")
            inside = _through(bodies, clip.weapon, side, (-0.8, -back))
            if inside:
                lines.append(f"!! the butt end runs through the body: {_runs(inside)}")
    for side in ("Right", "Left"):
        balls = [b[side + "Foot"].point((0, -0.15, -0.4)) for b in bodies]
        for a, b in _stands(standing(bodies, side)):
            far = [sqrt((p[0] - balls[a][0]) ** 2 + (p[2] - balls[a][2]) ** 2) for p in balls[a:b + 1]]
            way = sum(sqrt((q[0] - p[0]) ** 2 + (q[2] - p[2]) ** 2) for p, q in zip(balls[a:b], balls[a + 1:b + 1]))
            if max(far) > SLIDE:
                lines.append(f"!! {side.lower()} foot slides {max(far):.2f} studs while it stands f{a}-f{b}, farthest at f{a + far.index(max(far))}")
            elif way > SLIDE * 2:
                lines.append(f"!! {side.lower()} foot shivers, {way:.2f} studs of small moves while it stands f{a}-f{b}")
        deep = [_under(b, side) for b in bodies]
        low = [f for f, d in enumerate(deep) if d > DEEP]
        if low:
            lines.append(f"!! the {side.lower()} leg is under the floor: {_runs(low)}, deepest {max(deep):.2f}")
        for what, label in ((side, "hand"), (side + "Foot", "foot")):
            far = [(m[what], f) for f, m in enumerate(misses) if m[what] > 0.06]
            if label == "foot":
                # a foot that is meant to be in the air may be anywhere near its place, one meant to stand may not
                far = [(d, f) for d, f in far if not _lifted(clip.sample(f), side.lower() + "_foot")]
            if far:
                lines.append(f"!! the {side.lower()} {label} cannot reach its place: {_runs([f for _, f in far])}, "
                             f"worst {max(far)[0]:.2f} studs at f{max(far)[1]}")
    turns = [replay(raw, f) for f in range(clip.length + 1)]
    for name in R.ORDER:
        for f in range(1, clip.length + 1):
            angle = R.quat_angle(turns[f - 1][name].quat(), turns[f][name].quat())
            if angle > 60:
                lines.append(f"!! {name} jumps {angle:.0f} degrees at f{f}")
    for side in ("Right", "Left"):
        for part, axis in ((side + "Hand", "z"), (side + "LowerArm", "y")):
            for f, roll, way in _rolls(bodies, part, axis):
                lines.append(f"!! {part} spins {roll:.0f} degrees round its length at f{f} while it moves {way:.2f} studs")
    keys = sum(len(v) // 5 for v in raw["joints"].values()) + len(raw["root"]) // 4
    lines.append(f"{keys} keys exported")
    if not drawn:
        return lines
    first, end = clip.sample(0), clip.sample(clip.length)
    ys = [b["LowerTorso"].p[1] + 0.8 for b in bodies]
    lines.append(f"hips move {min(ys):+.2f} to {max(ys):+.2f} studs, "
                 f"yaw {min(clip.sample(f)['hips'][4] for f in range(clip.length + 1)):.0f} to "
                 f"{max(clip.sample(f)['hips'][4] for f in range(clip.length + 1)):.0f}")
    home = Clip("guard", clip.weapon, 1).guard(0).sample(0)
    for label, pose in (("starts", first), ("ends", end)):
        off = R.size(R.sub(pose["right"].p, home["right"].p)) + R.size(R.sub(pose["left"].p, home["left"].p))
        if off > 0.05:
            lines.append(f"{'!! ' if label == 'ends' else ''}{label} {off:.2f} studs away from the guard")
    return lines


# a hand or forearm that turns more than this round its own length in one frame, without a wide stroke to carry it, reads
# as a flip: the weapon in it changes sides between two pictures
SPIN, CARRIED = 60, 1.0


def _speed(places):
    return [0] + [R.size(R.sub(b, a)) for a, b in zip(places, places[1:])]


def _lifted(pose, foot):
    at = pose[foot]
    if isinstance(at, CF):
        return pose["ride"] > 0 or at.point((0, 0, -0.4))[1] > R.FLOOR + 0.04
    return pose["ride"] > 0 or at[2] > 0.04


def _rolls(bodies, part, axis):
    """(frame, degrees round the own length, studs moved) of every frame that spins."""
    out = []
    for f, (a, b) in enumerate(zip(bodies, bodies[1:]), 1):
        a, b = a[part], b[part]
        swing = degrees(acos(R.clamp(R.dot(getattr(a, axis), getattr(b, axis)), -1, 1)))
        roll = sqrt(max(0, R.quat_angle(a.quat(), b.quat()) ** 2 - swing ** 2))
        way = R.size(R.sub(b.p, a.p))
        if roll > SPIN and way < CARRIED:
            out.append((f, roll, way))
    return out


# how far the ball of a foot may drift while it stands, and how deep a corner of a leg may sink into the floor
SLIDE, DEEP = 0.05, 0.2


def lift_heels(poses):
    """The same poses with the heels of standing feet raised, on a ball that stays where it is, until the shins are clear
    of the floor. A deep lunge does this in life too."""
    out = [dict(p) for p in poses]
    for side, name in (("Right", "right_foot"), ("Left", "left_foot")):
        need = [0.0] * len(poses)
        for f, pose in enumerate(poses):
            if pose["ride"] > 0:
                continue
            flat = R.sole(pose[name], (0, CF()))
            if flat.p[1] > R.FLOOR + 0.3:
                continue
            best = None
            for heel in range(0, 56, 5):
                miss = {}
                body = R.forward(R.solve({**pose, name: _heel(flat, heel)}, {}, miss))
                bad = max(0, _under(body, side) - DEEP + 0.05) + 3 * max(0, miss[side + "Foot"] - 0.02) + heel * 0.0015
                if best is None or bad < best:
                    best, need[f] = bad, heel
                if bad <= heel * 0.0015:
                    break
        # wide enough that the heel rises before it is needed, then soft
        wide = [max(need[max(0, f - 3):f + 4]) for f in range(len(need))]
        for _ in range(3):
            wide = [(wide[max(0, f - 1)] + 2 * wide[f] + wide[min(len(wide) - 1, f + 1)]) / 4 for f in range(len(wide))]
        for f, heel in enumerate(wide):
            if heel > 0.5 and poses[f]["ride"] == 0:
                out[f][name] = _heel(R.sole(poses[f][name], (0, CF())), heel)
    # where the heel was not enough the hips come up instead
    rise = []
    for pose in out:
        up = 0.0
        if pose["ride"] == 0:
            for up in (0, 0.08, 0.16, 0.24, 0.32, 0.4):
                body = R.forward(R.solve({**pose, "hips": _raised(pose["hips"], up)}, {}))
                if max(_under(body, side) for side in ("Right", "Left")) <= DEEP - 0.02:
                    break
        rise.append(up)
    rise = [max(rise[max(0, f - 2):f + 3]) for f in range(len(rise))]
    for _ in range(4):
        rise = [(rise[max(0, f - 1)] + 2 * rise[f] + rise[min(len(rise) - 1, f + 1)]) / 4 for f in range(len(rise))]
    for pose, up in zip(out, rise):
        if up > 0.005:
            pose["hips"] = _raised(pose["hips"], up)
            for hand in HANDS:
                pose[hand] = move(0, up, 0) * pose[hand]
    return out


def _raised(hips, up):
    return (hips[0], hips[1] + up, *hips[2:])


def _heel(sole, degrees_up):
    return sole * move(0, 0, -0.4) * R.rx(-degrees_up * pi / 180) * move(0, 0, 0.4)


def _stands(down):
    """First and last frame of every stretch in which a foot stands."""
    out, start = [], None
    for f, on in enumerate([*down, False]):
        if on and start is None:
            start = f
        elif not on and start is not None:
            out.append((start, f - 1))
            start = None
    return out


def _under(body, side):
    """How far the lowest corner of the thigh or shin is below the floor."""
    deep = 0
    for part in (side + "UpperLeg", side + "LowerLeg"):
        box, (w, h, d) = body[part], R.SIZES[part]
        deep = max(deep, R.FLOOR - box.p[1] + (abs(box.x[1]) * w + abs(box.y[1]) * h + abs(box.z[1]) * d) / 2)
    return deep


def _through(bodies, weapon, side, span=None):
    """span: from and to, studs ahead of the hand; the blade when left out."""
    near, far = span or (0.8, blade(weapon)[1])
    bad = []
    for f, b in enumerate(bodies):
        hand = b[side + "Hand"] * CF(R.WEAPON_AT)
        for part in ("Head", "UpperTorso", "LowerTorso", "RightUpperLeg", "LeftUpperLeg", "RightLowerLeg", "LeftLowerLeg"):
            box, half = b[part], R.SIZES[part]
            hit = False
            for i in range(9):
                p = box.back(R.sub(hand.point((0, 0, -(near + (far - near) * i / 8))), box.p))
                hit = hit or all(abs(c) < s / 2 - 0.05 for c, s in zip(p, half))
            if hit:
                bad.append(f)
                break
    return bad


def _runs(frames):
    out, start = [], frames[0]
    for a, b in zip(frames, frames[1:] + [None]):
        if b != a + 1:
            out.append(f"f{start}" if start == a else f"f{start}-f{a}")
            start = b
    return ", ".join(out)
