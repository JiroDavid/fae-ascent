"""The Assayer and its Witnesses move like stone: a slow start that is plain to see, then all of the weight at once.
Numbers: docs/combat/ASSAYER.md.

    python3 art/mobs/clips_assayer.py                       src/shared/Data/MobClips/assayer*.luau and the measurements
    python3 art/mobs/clips_assayer.py --check               only the measurements
    python3 art/mobs/clips_assayer.py --film [clip ...]     strips of the clips and the warnings in black

It runs inside Blender because the measures of the body live in assayer.py. Poses are given in Blender space (x its left,
-y its front, z up); clips are stored in the rig's space (+x its right, +y up, -z forward)."""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

def outer(args):
    """Plain Python: starts Blender, then formats what it wrote."""
    import build as blender_build
    clips_ = os.path.normpath(os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips"))
    blender_build.blender(os.path.abspath(__file__), args)
    if "--check" in args or "--film" in args:
        return
    stylua = os.path.expanduser("~/.rokit/bin/stylua")
    if os.path.exists(stylua):
        subprocess.run([stylua, *(os.path.join(clips_, f) for f in os.listdir(clips_) if f.startswith("assayer"))], cwd=os.path.join(HERE, "..", ".."), check=True)


if __name__ == "__main__" and "--" not in sys.argv:      # outside Blender there is no numpy for the body below
    outer(sys.argv[1:])
    sys.exit()

import assayer as A  # noqa: E402
import assayer_witness as W  # noqa: E402
import pose_biped as PB  # noqa: E402
import skeleton as S  # noqa: E402
from skeleton import C, CF  # noqa: E402

R = PB.R
sk = PB.to_skeleton
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CLIPS = os.path.join(ROOT, "src", "shared", "Data", "MobClips")
OUT = os.path.join(ROOT, "art", "out", "creatures")
REVIEW = os.path.join(ROOT, "art", "out", "review", "creatures")
HIDDEN = ("Skirt", "Rubble1", "Rubble2", "Rubble3")


def load(kind):
    with open(os.path.join(OUT, kind, kind + ".rig.json")) as f:
        card = json.load(f)
    with open(os.path.join(HERE, "work", kind + ".points.json")) as f:
        points = json.load(f)
    return card, points


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def mix(a, b, x):
    return tuple(p + (q - p) * x for p, q in zip(a, b))


def _signs():
    a = .5
    for yaw in (1, -1):
        if R.size(R.sub(R.ry(yaw * a).turn(sk((1, 0, 0))), sk((math.cos(a), math.sin(a), 0)))) < 1e-6:
            break
    for tilt in (1, -1):
        if R.size(R.sub(R.rz(tilt * a).turn(sk((1, 0, 0))), sk((math.cos(a), 0, math.sin(a))))) < 1e-6:
            break
    return yaw, tilt


YAW, TILT = _signs()


def beam_turn(way):
    """The turn of the beam from its rest to a direction: swung round, then raised. It never rolls, and has no point
    where it flips except straight up."""
    x, y, z = way
    azimuth = math.atan2(y, x)
    height = math.atan2(z, math.hypot(x, y))
    return R.ry(YAW * azimuth) * R.rz(TILT * (height - A.TILT))


# ---------------------------------------------------------------- the pose of the judge

def rest_pose():
    g = A.GRIP
    return dict(stand=(0,), kneel=(0,), grip=tuple(g), way=tuple(A.BEAM_DIR), hold=(0, -6.0),
                left=tuple(A.WRIST_L), along=(-.10, -1, -.10), back=(0, .10, -1), torso=(0, 0, 0), head=(0, 0, 0),
                swR=(0, 0), swL=(0, 0), tipR=(0, 0), tipL=(0, 0), rub1=(0, 0, 0), rub2=(0, 0, 0), rub3=(0, 0, 0), shake=(0, 0, 0))


class Judge:
    def __init__(self, card, points):
        joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
        self.points = points
        judge = self

        class Seated(PB.Biped):
            def leg(self, turns, side, spec, ext):
                hip, knee, ankle = side + "Hip", side + "Knee", side + "Ankle"
                pose = self.parts(turns)
                start = pose[self.parent_part[hip]].point(self.pivot[hip])
                thigh = R.sub(self.pivot[knee], self.pivot[hip])
                shin = R.sub(self.pivot[ankle], self.pivot[knee])
                l1, l2 = R.size(thigh) + ext, R.size(shin) + ext
                mid, end = PB.two_bone(start, spec["ankle"], l1, l2, R.sub(spec["knee"], mix(start, spec["ankle"], .5)))
                if spec.get("free"):
                    mid = R.add(start, R.mul(R.unit(R.sub(spec["knee"], start)), l1))
                    end = R.add(mid, R.mul(R.unit(R.sub(spec["ankle"], mid)), l2))
                self._bones(turns, pose[self.parent_part[hip]], hip, knee, ankle, start, mid, end, (0, 1, -1), (0, 1, -1), R.ry(0))
                # the bones grow under the robe: the joint below each one moves along it
                turns[knee] = turns[knee].at(R.mul(R.unit(thigh), ext))
                turns[ankle] = turns[ankle].at(R.mul(R.unit(shin), ext))
        self.solver = Seated(joints, points, weapon=dict(grip=A.GRIP, point=tuple(A.BEAM_DIR), edge=(0, -1, 0)))
        self.judge = judge

    def solve(self, pose, pans=True):
        """turns of every joint for one pose. With pans, they hang straight unless the pose swings them."""
        sv = self.solver
        p = {**rest_pose(), **pose}
        stand, kneel = p["stand"][0], p["kneel"][0]
        lift, out = A.HIPS_UP * stand, A.HIPS_OUT * stand
        lift -= 3.2 * kneel * stand
        turns = {}
        turns["Root"] = R.ry(0).at(R.add(sk((0, -out, lift)), sk(p["shake"])))
        turns["Waist"] = PB.turn(p["torso"])
        turns["Neck"] = PB.turn(p["head"])
        hip_y, hip_z = A.HIP[1] - out, A.HIP[2] + lift
        ext = A.LEG_EXT * stand
        up = smooth((stand - .08) / .5)
        for side, x in (("Right", -1), ("Left", 1)):
            seat_knee = (x * A.KNEE[0], A.KNEE[1], A.KNEE[2])
            ankle = (x * A.ANKLE[0], A.ANKLE[1] - .5 * stand, A.ANKLE[2])
            knee = mix(seat_knee, (x * 2.3, (hip_y + A.ANKLE[1]) / 2 - 1.2, (hip_z + A.ANKLE[2]) / 2), up)
            spec = dict(knee=sk(knee), ankle=sk(ankle))
            if up < 1e-6:
                spec["free"] = True
            if kneel > 0 and side == "Right":
                spec = dict(knee=sk(mix(knee, (x * 2.8, -7.0, 1.2), kneel)), ankle=sk(mix(ankle, (x * 2.8, -1.4, 1.4), kneel)))
            elif kneel > 0:
                spec = dict(knee=sk(mix(knee, (x * 2.6, -10.0, 9.0), kneel)), ankle=sk(mix(ankle, (x * 2.6, -8.6, 2.0), kneel)))
            sv.leg(turns, side, spec, ext)
        # the right arm: the fist on the ring, or further along on the beam itself, held like a maul
        h, s = p["hold"]
        beam_rot = beam_turn(p["way"])
        quarter = R.ry(math.radians(90 * h))               # on the shaft the fingers close across it, not along it
        hand_rot = beam_rot * quarter.inv()
        goal = R.add(sk(p["grip"]), hand_rot.turn(R.sub(sv.pivot["RightWrist"], sv.weapon["grip"])))
        sv._limb(turns, "RightShoulder", "RightElbow", "RightWrist", goal, sk((-1, .3, -.2)), (0, 0, 1), hand_rot)
        held = sk(tuple(mix(A.GRIP, tuple(A.BEAM_MID + A.BEAM_DIR * s), h)))
        turns["RightGrip"] = quarter.at(R.mul(quarter.turn(R.sub(held, sv.weapon["grip"])), -1))
        wrist, along, back = sk(p["left"]), sk(p["along"]), sk(p["back"])
        rot = PB.aim(R.unit(sk((-.10, -1, -.10))), R.unit(sk((0, .10, -1))), R.unit(along), R.unit(back))
        sv._limb(turns, "LeftShoulder", "LeftElbow", "LeftWrist", wrist, sk((1, .5, -.5)), (0, 0, 1), rot)
        # the robe: the lap turns down off the thighs, the standing robe comes up round it and the seated cloth goes inside
        fold = math.radians(min(1.0, stand * 1.6) * 85)
        gone = smooth((stand - .48) / .30)
        turns["Lap"] = S.about((1, 0, 0), -fold).at((0, -34 * gone, 2.0 * gone))
        lap = sv.parts(turns)["Lap"].rot()
        for name, flare in (("FallC", 0), ("FallR", 1), ("FallL", -1)):
            turns[name] = lap.inv() * R.rz(math.radians(flare * 4 * min(1, stand * 3))) if stand > 0 else CF()
            if 0 < stand and gone < 1:
                for k in range(12):
                    if sv.lowest(turns, [name]) >= -.02:
                        break
                    turns[name] = lap.inv() * S.about((1, 0, 0), math.radians(7 * (k + 1)))
        turns["Train"] = CF().at((0, -34 * gone, 0))
        turns["Skirt"] = CF().at((0, (A.HIDE - A.HIPS_UP) * smooth(stand * 2.2), 0))
        for i in range(3):
            turns[f"Rubble{i + 1}"] = CF().at(sk(p[f"rub{i + 1}"]))
        if pans:
            self.hang(turns, p)
        return turns

    def hang(self, turns, p, lag=((0, 0), (0, 0)), extra=(0, 0)):
        """The pans hang from their hooks whatever the beam does: lag is how far behind each one is, in degrees to its
        left and to its front; extra swings it further out until it clears the floor."""
        sv = self.solver
        beam = sv.parts(turns)["Beam"].rot()
        for i, pan in enumerate(("PanR", "PanL")):
            sx, sy = p["swR" if i == 0 else "swL"]
            tip, tway = p["tipR" if i == 0 else "tipL"]
            x, y = sx + lag[i][0], sy + lag[i][1]
            size = math.hypot(x, y)
            if size < 1e-3:
                x, y, size = 0, 1, 1e-3
            out = sk((x / size, -y / size, 0))
            axis = R.unit(R.cross((0, -1, 0), out))
            turns[pan] = beam.inv() * S.about(axis, math.radians(min(size + extra[i], 105)))
            if tip > .01:                                    # the pan itself tipped to pour
                t = math.radians(tway)
                towards = sk((math.sin(t), -math.cos(t), 0))
                pour = S.about(R.unit(R.cross((0, -1, 0), towards)), math.radians(tip))
                turns[pan] = beam.inv() * pour * S.about(axis, math.radians(min(size + extra[i], 105)))

    def clearance(self, turns, p, lag):
        """The least extra swing that keeps each pan out of the floor."""
        got = [0, 0]
        for i, pan in enumerate(("PanR", "PanL")):
            for extra in range(0, 106, 4):
                e = [0, 0]
                e[i] = extra
                self.hang(turns, p, lag, e)
                if self.solver.lowest(turns, [pan]) >= -.05:
                    break
            got[i] = extra
        return got

    def pose(self, turns):
        return self.solver.parts(turns)


# ---------------------------------------------------------------- keys

EASE = {"linear": lambda t: t, "in": lambda t: t ** 2.4, "out": lambda t: 1 - (1 - t) ** 2.4, "inout": smooth,
        "stone": lambda t: t ** 3 * (2.2 - 1.2 * t), "fall": lambda t: t * t, "hold": lambda t: 1.0 if t >= 1 else 0.0,
        "settle": lambda t: 1 + 1.7 * (t - 1) ** 3 + .7 * (t - 1) ** 2}
LOOPS = ("idle", "walk", "sleep", "phase2", "pinned", "pinned2")


class Swing(tuple):
    pass


class Clip:
    def __init__(self, name, seconds, base, own=False, fn=None, only=None):
        self.name, self.length, self.fn, self.only = name, round(seconds * 60), fn, only
        self.base, self.keys, self.marks = base, {}, {}
        self.loop = name in LOOPS
        self.shakes = []
        if own:
            self.marks["own"] = 0
        self.k(0, "linear", **base)

    def k(self, t, ease="inout", **channels):
        f = round(t * 60)
        for n, v in channels.items():
            v = tuple(v) if isinstance(v, (tuple, list)) else (v,)
            if n in ("swR", "swL") and not isinstance(v, Swing):
                # (degrees, compass way) is kept as a point, so a pan swings through the bottom and not round the side
                v = Swing((v[0] * math.sin(math.radians(v[1])), v[0] * math.cos(math.radians(v[1]))))
            keys = self.keys.setdefault(n, [])
            keys[:] = [key for key in keys if key[0] != f]
            keys.append((f, ease, v))
            keys.sort(key=lambda key: key[0])
        return self

    def to(self, t, pose, ease="inout"):
        return self.k(t, ease, **pose)

    def hold(self, t, *names):
        """What it has at this moment it keeps: the next key starts from here."""
        for n in names or list(self.keys):
            self.k(t, "linear", **{n: self.value(n, round(t * 60))})
        return self

    def mark(self, name, t):
        self.marks[name] = round(t * 60)
        return self

    def thud(self, t, size=.16):
        self.shakes.append((round(t * 60), size))
        return self

    def value(self, name, f):
        keys = self.keys.get(name)
        if not keys:
            return rest_pose()[name]
        if f <= keys[0][0]:
            return keys[0][2]
        for a, b in zip(keys, keys[1:]):
            if f <= b[0]:
                t = EASE[b[1]]((f - a[0]) / max(b[0] - a[0], 1))
                return tuple(x + (y - x) * t for x, y in zip(a[2], b[2]))
        return keys[-1][2]

    def at(self, f):
        p = {n: self.value(n, f) for n in {**rest_pose(), **self.keys}}
        if self.fn:
            for n, v in self.fn(f / max(self.length, 1), p).items():
                p[n] = v
        for when, size in self.shakes:
            d = (f - when) / 60
            if 0 <= d < .8:
                z = -size * math.exp(-d * 7) * math.cos(d * 34)
                p["shake"] = (p["shake"][0], p["shake"][1], p["shake"][2] + z)
        return p


def follow(target, hz, damp, loop):
    n, w, dt = len(target), 2 * math.pi * hz, 1 / 60
    x, v, out = target[0], 0.0, list(target)
    for lap in range(4 if loop else 1):
        for f in range(n):
            goal = target[f % (n - 1) if loop else f]
            v += (w * w * (goal - x) - 2 * damp * w * v) * dt
            x += v * dt
            out[f] = x
    if loop:
        out[-1] = out[0]
    return out


def smoothed(need, loop, wide=5):
    n = len(need)
    at = (lambda i: i % (n - 1)) if loop else (lambda i: min(max(i, 0), n - 1))
    top = [max(need[at(i + d)] for d in range(-wide, wide + 1)) for i in range(n)]
    return [max(sum(top[at(i + d)] for d in range(-wide, wide + 1)) / (2 * wide + 1), need[i]) for i in range(n)]


def build(judge, clip):
    """joint -> CF for every frame. The pans are late: they are weights on long chains."""
    n, loop = clip.length + 1, clip.loop
    poses = [clip.at(f) for f in range(n)]
    frames = [judge.solve(p, pans=False) for p in poses]
    lags = []
    for pan in ("PanR", "PanL"):
        pivot = judge.solver.pivot[pan]
        spots = [judge.pose(t)["Beam"].point(pivot) for t in frames]
        got = []
        for axis in (0, 2):
            line = [s[axis] for s in spots]
            late = follow(line, .55, .16, loop)
            # behind it: clip x is its right, clip -z its front; the swing is given to its left and to its front
            got.append([clamp(math.degrees(math.atan2((late[f] - line[f]) * (1 if axis == 0 else 1), 7.0)), -32, 32) for f in range(n)])
        lags.append(got)
    lag_at = [((lags[0][0][f], lags[0][1][f]), (lags[1][0][f], lags[1][1][f])) for f in range(n)]
    need = [judge.clearance(t, p, lag_at[f]) for f, (t, p) in enumerate(zip(frames, poses))]
    need = [smoothed([x[i] for x in need], loop) for i in range(2)]
    for f, (t, p) in enumerate(zip(frames, poses)):
        judge.hang(t, p, lag_at[f], (need[0][f], need[1][f]))
    return frames


# ---------------------------------------------------------------- what it looks like at rest, seated and standing

def P(**kw):
    return {k: tuple(v) if isinstance(v, (tuple, list)) else (v,) for k, v in kw.items()}


G = tuple(A.GRIP)
IDLE = {k: v for k, v in rest_pose().items() if not k.startswith(("rub", "shake"))}
SLEEP = {**IDLE, **P(grip=(-4.4, -4.4, 20.6), way=(1, 0, 0), torso=(8, 0, 0), head=(24, 0, 0))}

STAND = {**IDLE, **P(stand=1, hold=(1, -6.0), grip=(-8.4, -8.2, 22.0), way=(-.30, -.22, .93), torso=(4, -6, 0), head=(10, 0, 0),
                     left=(6.4, -6.4, 18.6), along=(.05, -.15, -1), back=(1, 0, 0), swR=(10, 160), swL=(6, 20))}


def seated_idle(u, p):
    w = math.sin(2 * math.pi * u)
    v = math.sin(2 * math.pi * (u - .2))
    return dict(grip=(G[0], G[1], G[2] + .16 * w), way=(math.cos(math.radians(7 + 2.2 * v)), 0, math.sin(math.radians(7 + 2.2 * v))),
                torso=(.9 * w, 0, 0), head=(1.2 * v, 4 * math.sin(2 * math.pi * u * 1 + 1.0), 0))


def standing_idle(u, p):
    w = math.sin(2 * math.pi * u)
    v = math.sin(2 * math.pi * (u - .2))
    s = STAND
    return dict(grip=(s["grip"][0], s["grip"][1], s["grip"][2] + .30 * w), torso=(s["torso"][0] + 1.6 * w, s["torso"][1], 0),
                head=(10 + 2 * v, 0, 0), left=(6.4, -6.4, 18.6 + .25 * v))


def sleeping(u, p):
    w = math.sin(2 * math.pi * u)
    return dict(torso=(8 + .5 * w, 0, 0), head=(24 + .6 * w, 0, 0))


def falling_rubble(c, start, spots=((-2.2, -5.6, 9.0), (1.8, -5.9, 9.3), (.2, -5.0, 9.6))):
    """Three handfuls slide off its lap and drop: they jump from under the floor to the lap, fall, lie, and sink."""
    for i, (x, y, z) in enumerate(spots):
        home = A.RUBBLE[i]
        t = start + .28 * i
        at_ = lambda px, py, pz: (px - home[0], py - home[1], pz - home[2])
        key = f"rub{i + 1}"
        c.k(t - 1 / 60, "linear", **{key: (0, 0, 0)})
        c.k(t, "hold", **{key: at_(x, y, z)})
        c.k(t + .30, "linear", **{key: at_(x * 1.15, y - 1.1, z - .7)})
        c.k(t + .80, "fall", **{key: at_(x * 1.5, y - 2.3, .55)})
        c.k(t + .95, "out", **{key: at_(x * 1.62, y - 2.6, .9)})
        c.k(t + 1.08, "in", **{key: at_(x * 1.72, y - 2.8, .45)})
        c.mark(f"dust{i + 2}", t + .80)
        if c.length / 60 - (t + 1.1) > .9:
            c.hold(c.length / 60 - .7, key)
            c.k(c.length / 60, "in", **{key: at_(x * 1.72, y - 2.8, -2.4)})


# ---------------------------------------------------------------- seated

def sleep():
    return Clip("sleep", 5.0, SLEEP, fn=sleeping)


def idle():
    return Clip("idle", 6.0, IDLE, fn=seated_idle)


def walk():
    """It never walks; the game asks for the clip."""
    return Clip("walk", 6.0, IDLE, fn=seated_idle)


def wake():
    c = Clip("wake", 3.2, SLEEP)
    c.k(.35, "linear", head=(24, 0, 0)).mark("dust1", .35).thud(.35, .05)
    c.k(1.25, "stone", head=(-6, 0, 0), torso=(4, 0, 0))
    c.k(.90, "linear", grip=(-4.4, -4.4, 20.6), way=(1, 0, 0))
    c.k(2.05, "stone", grip=(-4.8, -3.8, 24.4), way=(1, 0, .42), torso=(-6, 6, 0), head=(-4, 8, 0))
    c.k(2.20, "linear", grip=(-4.8, -3.8, 24.5), way=(1, 0, .44))
    c.k(2.55, "in", grip=(G[0], G[1], G[2] - .5), way=(1, 0, -.04))
    c.thud(2.55, .10).mark("stroke1", 2.55)
    c.to(3.2, {**IDLE}, "settle")
    return c


def roar():
    """A toll: the balance goes up and comes down level, and the hall hears it."""
    c = Clip("roar", 2.4, IDLE)
    c.k(.85, "stone", grip=(-5.6, -3.4, 25.0), way=(1, 0, .10), torso=(-9, 0, 0), head=(-14, 0, 0), left=(6.8, -4.6, 13.0))
    c.k(1.05, "linear", grip=(-5.6, -3.4, 25.2))
    c.k(1.30, "in", grip=(-3.4, -5.6, 20.0), way=(1, 0, 0), torso=(12, 0, 0), head=(10, 0, 0), left=(3.6, -4.8, 9.6))
    c.thud(1.30, .22).mark("stroke1", 1.30).mark("dust1", 1.30).mark("release", 1.05)
    c.hold(1.75, "grip", "way", "torso", "head", "left")
    c.to(2.4, IDLE)
    return c


def pan_drop():
    """The gold pan goes up and up over its right shoulder, the beam steep: then it comes down on the floor."""
    c = Clip("attack_pan_drop", 3.0, IDLE)
    c.k(.30, "linear", grip=(-3.0, -4.3, 22.6))
    c.k(.95, "stone", grip=(-5.8, -3.0, 24.9), way=(1, 0, -.85), torso=(-9, -4, -7), head=(-14, -26, 0), left=(5.6, -2.8, 11.5), swR=(8, 180))
    c.k(1.10, "linear", grip=(-5.9, -2.8, 25.0), way=(1, 0, -.90), torso=(-10, -4, -8))
    c.k(1.32, "fall", grip=(-4.6, -8.2, 14.2), way=(1, .05, .84), torso=(28, -8, 9), head=(16, -24, 0), left=(3.4, -4.6, 9.2), swR=(0, 0))
    c.thud(1.32, .30).mark("shadow", .45).mark("release", 1.10).mark("hit1", 1.32).mark("dust1", 1.32).mark("recover", 1.45)
    c.k(1.55, "out", grip=(-4.6, -8.1, 14.9), way=(1, .05, .76))
    c.k(2.10, "linear", grip=(-4.6, -8.1, 14.8), way=(1, .05, .77), torso=(26, -8, 8))
    c.to(3.0, IDLE, "inout")
    return c


def sweep():
    """The beam turns level and goes out to its right, low: a long flat line. Then it crosses the floor to its left."""
    c = Clip("attack_sweep", 3.2, IDLE)
    c.k(1.00, "stone", grip=(-9.8, -1.0, 12.8), way=(.28, 1, 0), torso=(10, -50, -4), head=(8, 40, 0), left=(6.4, -3.6, 10.6))
    c.k(1.20, "linear", grip=(-10.0, -.6, 12.6), way=(.22, 1, 0), torso=(11, -53, -4))
    c.k(1.38, "in", grip=(-7.6, -9.4, 8.2), way=(1, .42, 0), torso=(34, -12, -4), head=(-4, 8, 0), swR=(64, -70), swL=(30, 60))
    c.k(1.55, "linear", grip=(-2.0, -11.2, 7.8), way=(1, -.20, 0), torso=(37, 24, -4), head=(-12, -14, 0), swR=(76, -40), swL=(70, 30))
    c.k(1.72, "out", grip=(.6, -9.6, 8.6), way=(.55, -1, 0), torso=(33, 40, -4), head=(-8, -26, 0), swR=(56, 40), swL=(62, 80))
    c.mark("release", 1.20).mark("hit1", 1.48).mark("trail_on", 1.22).mark("trail_off", 1.72).mark("dust1", 1.45).mark("recover", 1.75).thud(1.72, .14)
    c.k(2.25, "inout", grip=(.4, -9.4, 9.4), way=(.6, -1, .05), torso=(28, 34, -3), swR=(12, 40), swL=(16, 80))
    c.to(3.2, IDLE)
    return c


def counterweight():
    """The beam turns end on: one pan is drawn far back behind its shoulder, glints, and swings through at you."""
    c = Clip("attack_counterweight", 2.4, IDLE)
    c.k(.62, "stone", grip=(-6.6, -4.4, 22.0), way=(-.10, 1, .30), torso=(-4, -30, 0), head=(2, 28, 0), left=(5.8, -4.2, 10.4), swL=(58, 180))
    c.k(.78, "linear", grip=(-6.7, -4.2, 22.1), way=(-.10, 1, .34), swL=(66, 180), torso=(-5, -32, 0))
    c.k(.98, "fall", grip=(-6.2, -7.4, 14.4), way=(.05, -1, -.50), torso=(28, 14, 0), head=(2, -8, 0), swL=(78, 0))
    c.k(.88, "linear", way=(-1, .05, .15), grip=(-7.8, -5.4, 20.6))
    c.mark("glint", .50).mark("release", .78).mark("hit1", .98).mark("trail_on", .80).mark("trail_off", 1.12).mark("recover", 1.15)
    c.k(1.20, "out", grip=(-5.6, -7.6, 14.6), way=(.25, -1, -.50), swL=(46, 0), torso=(29, 22, 0))
    c.k(1.60, "inout", swL=(20, 180))
    c.to(2.4, IDLE)
    return c


def coins():
    """The gold pan is brought high out in front and tipped, and shaken: the hall below it is rained on."""
    c = Clip("attack_coins", 3.2, IDLE)
    c.k(.80, "stone", grip=(-4.8, -4.2, 24.4), way=(.14, 1, -.62), torso=(-6, 10, -4), head=(-20, -8, 0), left=(3.6, -8.6, 17.0), along=(-.2, -1, .5), back=(0, .4, -1))
    c.k(1.00, "linear", tipR=(8, 0), grip=(-4.8, -4.3, 24.5))
    for i, t in enumerate((1.10, 1.18, 1.26, 1.34, 1.42)):
        c.k(t, "linear", tipR=(36 + i * 6, 0), grip=(-4.8 + .5 * (-1) ** i, -4.3, 24.5 - .25 * (i % 2)), swR=(9, 90 if i % 2 else -90))
    for t, roll in ((1.62, -1), (1.86, 1), (2.10, -1)):
        c.k(t, "inout", tipR=(74, 0), grip=(-4.8 + .7 * roll, -4.6, 24.1), swR=(12, 90 * roll), torso=(4, 10 + 6 * roll, -4))
    c.mark("rattle", 1.05).mark("release", 1.00).mark("hit1", 1.45).mark("hit2", 1.85).mark("hit3", 2.25).mark("recover", 2.30)
    c.to(3.2, IDLE)
    return c


def verdict():
    """The bell: the empty hand goes straight up, open, and stays. Whoever strikes while it is up is struck."""
    c = Clip("attack_verdict", 3.8, IDLE)
    c.k(1.00, "stone", grip=(-6.6, -3.8, 22.4), way=(1, 0, 0), left=(7.4, -2.4, 22.6), along=(.02, -.05, 1), back=(0, 1, 0), torso=(-7, 6, 4), head=(-6, 0, 0))
    c.k(1.20, "linear", left=(7.5, -2.4, 22.9), grip=(-6.6, -3.8, 22.4))
    c.hold(2.60, "grip", "way", "torso", "head", "left", "along", "back")
    c.mark("bell", .40).mark("stroke1", .40).mark("release", 1.30).mark("guard_on", 1.30).mark("guard_off", 2.70)
    c.k(2.90, "in", left=(5.0, -7.6, 13.0), along=(-.1, -1, -.3), back=(0, -.3, 1), torso=(10, -6, 0), head=(14, 0, 0))
    c.thud(2.90, .12).mark("recover", 2.90)
    c.to(3.8, IDLE)
    c.mark("hit1", 2.7)
    return c


def court():
    """The lamps go out: it covers its eyes, folds in on itself and lays the balance across its knees. Move and it knows."""
    c = Clip("attack_court", 4.2, IDLE)
    hide = P(grip=(-8.8, -4.4, 12.4), way=(.86, -.50, -.04), left=(1.3, -4.7, 16.2), along=(-.42, -.05, 1), back=(0, -1, 0), torso=(16, 0, 0), head=(20, 0, 0))
    c.to(.95, hide, "stone")
    c.k(1.15, "linear", head=(22, 0, 0))
    c.hold(1.15, "grip", "way", "left", "along", "back", "torso")
    # it listens: the head turns behind the hand, one way and the other
    c.k(1.75, "inout", head=(16, 24, 0)).k(2.45, "inout", head=(16, -26, 0)).k(3.00, "inout", head=(20, 0, 0))
    c.hold(3.10, "grip", "way", "left", "along", "back", "torso")
    c.mark("lamps_out", .35).mark("release", 1.15).mark("watch_on", 1.15).mark("watch_off", 3.10).mark("recover", 3.20)
    c.to(4.2, IDLE)
    c.mark("hit1", 3.1)
    return c


SLUMP = P(grip=(-6.4, -8.6, 11.6), way=(.80, -.20, -.56), torso=(36, -12, 10), head=(30, 12, 8), left=(5.4, -5.2, 7.4), along=(.1, -.5, -1), back=(1, 0, 0))


def kneel():
    """Posture broken, seated: it pitches forward over its knees, the balance falls, a pan lies on the floor."""
    c = Clip("kneel", 5.0, IDLE)
    c.k(.10, "out", torso=(-8, 6, -4), head=(-20, 0, 0), grip=(-4.0, -3.8, 24.0))
    c.to(.55, {**IDLE, **SLUMP}, "fall")
    c.thud(.55, .28).mark("fall", .55).mark("dust1", .55).mark("stroke1", .55)
    c.k(.75, "out", torso=(32, -12, 10), head=(24, 12, 8))
    for i, t in enumerate((1.3, 2.0, 2.7, 3.4, 4.2, 5.0)):
        s = 1 if i % 2 else -1
        c.k(t, "inout", torso=(36 + 2 * s, -12, 10), head=(30 + 3 * s, 12 - 5 * s, 8))
    return c


def rise():
    c = Clip("rise", 1.7, {**IDLE, **SLUMP})
    c.k(.45, "stone", head=(6, 8, 4))
    c.k(1.05, "inout", torso=(12, -4, 2), grip=(-6.6, -6.0, 18.0), way=(1, -.05, -.20), left=(4.2, -5.6, 10.6))
    c.to(1.7, IDLE, "settle")
    return c


def pinned():
    c = Clip("pinned", 1.0, {**IDLE, **SLUMP}, fn=lambda u, p: dict(
        torso=(34 + 3 * math.sin(2 * math.pi * u), -12, 10 + 2 * math.sin(4 * math.pi * u)), head=(20 + 6 * math.sin(2 * math.pi * u), 14, 8)))
    return c


BEATEN = P(grip=(-1.6, -11.2, 13.8), way=(1, 0, 0), torso=(20, 0, 0), head=(34, 0, 0), left=(3.4, -4.8, 9.4), along=(-.1, -1, -.1), back=(0, 0, -1))


def death(name, seconds):
    """For the first time in three hundred years the balance comes level. It looks at it, bows its head and is stone."""
    c = Clip(name, seconds, IDLE)
    s = seconds / 4.4
    c.k(.5 * s, "out", torso=(-8, 0, 0), head=(-18, 0, 0), grip=(-4.0, -4.0, 24.4), way=(1, 0, .22))
    c.k(1.7 * s, "stone", grip=(-2.6, -9.6, 16.6), way=(1, 0, -.10), torso=(16, 0, 0), head=(8, -4, 0), left=BEATEN["left"], along=BEATEN["along"], back=BEATEN["back"])
    c.k(2.5 * s, "out", grip=(-1.6, -11.2, 14.0), way=(1, 0, .03))
    c.k(3.0 * s, "inout", way=(1, 0, 0), grip=(-1.6, -11.2, 13.8), head=(10, 0, 0))
    c.k(4.2 * s, "stone", head=(34, 0, 0), torso=(20, 0, 0))
    c.mark("dust1", 2.5 * s).mark("stroke1", 2.5 * s).thud(2.5 * s, .14).thud(4.2 * s, .10)
    return c


# ---------------------------------------------------------------- standing up

def stand_up():
    """Phase 2. Grit runs from its lap; the head comes up; it gets to its feet as slowly as a door of stone, and then all
    at once stands over the arch it sat under, the balance in its fist by the beam."""
    c = Clip("roar2", 4.8, IDLE, own=True)
    c.mark("dust1", .30).thud(.30, .08)
    c.k(.30, "linear", head=(0, 0, 0))
    c.k(1.00, "stone", head=(-14, 0, 0), torso=(-5, 0, 0), grip=(G[0], G[1], G[2] + .6), left=(5.6, -3.6, 9.2), along=(.1, -1, -.6), back=(0, .5, -1))
    # it leans on its hand and begins to get up
    c.k(1.20, "linear", stand=0)
    c.k(2.50, "stone", stand=.34, torso=(30, 0, 0), head=(-18, 0, 0), grip=(-9.0, -7.6, 18.0), way=(.7, -.3, -.3), hold=(1, -6.0),
        left=(5.6, -7.0, 10.0), along=(0, -.4, -1), back=(1, 0, 0))
    falling_rubble(c, 1.45)
    c.k(2.75, "linear", stand=.38, torso=(32, 0, 0))
    c.k(3.45, "in", stand=1.0, torso=(-6, 0, 0), head=(-10, 0, 0), grip=(-9.2, -6.0, 29.0), way=(-.15, .25, .95), left=(8.0, -5.6, 22.0), along=(.5, -.2, -.8), swR=(30, 150), swL=(24, 20))
    c.thud(3.45, .45).mark("stroke1", 3.45).mark("dust5", 3.45)
    c.k(3.85, "out", grip=(-9.0, -5.6, 30.4), way=(-.20, .10, .97), torso=(-9, -4, 0), head=(-16, 0, 0))
    c.k(4.15, "linear", grip=(-9.0, -5.6, 30.4), way=(-.20, .10, .97))
    c.to(4.8, STAND, "inout")
    c.thud(4.45, .25).mark("dust6", 4.45)
    return c


def phase2():
    """What stays different while it stands, laid over the seated clips: the legs, the robe and the arm with the beam."""
    only = ("Root", "Lap", "FallC", "FallR", "FallL", "Train", "Skirt", "RightShoulder", "RightElbow", "RightWrist", "RightGrip", "PanR", "PanL") + tuple(
        s + j for s in ("Right", "Left") for j in ("Hip", "Knee", "Ankle"))
    return Clip("phase2", 4.0, STAND, fn=standing_idle, only=only)


# ---------------------------------------------------------------- standing

def pan_drop2():
    """The whole beam goes up behind its head, then comes down with the far pan first."""
    c = Clip("attack_pan_drop2", 3.0, STAND, own=True)
    c.k(.95, "stone", grip=(-6.0, -3.2, 31.0), way=(.05, .72, .70), torso=(-14, -8, 0), head=(-6, 0, 0), left=(7.0, -10.0, 24.0), along=(0, -1, .3), back=(0, 0, 1))
    c.k(1.15, "linear", grip=(-6.0, -2.9, 31.1), way=(.05, .80, .62), torso=(-16, -9, 0))
    c.k(1.40, "fall", grip=(-6.6, -13.4, 18.4), way=(.10, -.80, -.60), torso=(40, 6, 0), head=(-6, 0, 0), left=(6.0, -8.0, 17.0), along=(0, -.3, -1), back=(1, 0, 0), swR=(0, 0), swL=(20, 0))
    c.k(1.27, "linear", way=(-1, .05, .55), grip=(-7.6, -8.6, 26.0))
    c.mark("shadow", .45).mark("release", 1.15).mark("hit1", 1.40).mark("dust1", 1.40).mark("trail_on", 1.18).mark("trail_off", 1.45).mark("recover", 1.55).thud(1.40, .45)
    c.k(2.10, "out", grip=(-6.6, -13.2, 19.0), way=(.10, -.82, -.56), torso=(36, 6, 0))
    c.to(3.0, STAND)
    return c


def sweep2():
    """It draws the beam back like a scythe, stoops, and mows the floor from its right to its left."""
    c = Clip("attack_sweep2", 3.2, STAND, own=True)
    c.k(1.05, "stone", grip=(-10.4, -2.4, 21.0), way=(-.35, .92, -.16), torso=(12, -52, 0), head=(6, 42, 0), left=(5.6, -10.6, 20.0), along=(-.3, -1, 0), back=(0, 0, 1))
    c.k(1.25, "linear", grip=(-10.5, -2.0, 21.1), way=(-.30, .94, -.14), torso=(12, -55, 0))
    c.k(1.42, "in", grip=(-10.2, -10.8, 15.4), way=(-.92, -.20, -.33), torso=(36, -20, 0), head=(-6, 14, 0), swR=(50, 100), swL=(40, 100))
    c.k(1.58, "linear", grip=(-4.6, -14.0, 14.6), way=(-.05, -.92, -.38), torso=(44, 10, 0), head=(-12, -6, 0), swR=(56, 90), swL=(56, 90))
    c.k(1.78, "out", grip=(.4, -13.2, 15.8), way=(.90, -.34, -.30), torso=(36, 44, 0), head=(-6, -28, 0), swR=(40, 100), swL=(34, 100))
    c.mark("release", 1.25).mark("hit1", 1.52).mark("trail_on", 1.27).mark("trail_off", 1.80).mark("dust1", 1.55).mark("recover", 1.85).thud(1.78, .2)
    c.k(2.30, "inout", grip=(0, -12.8, 17.2), way=(.85, -.40, -.20), torso=(28, 36, 0), swR=(8, 100), swL=(8, 100))
    c.to(3.2, STAND)
    return c


def counterweight2():
    """The beam goes end on over its right shoulder, the pan hanging far behind, and it drives it forward like a ram."""
    c = Clip("attack_counterweight2", 2.5, STAND, own=True)
    c.k(.70, "stone", grip=(-9.6, -1.6, 25.6), way=(-.08, 1, .14), torso=(-8, -38, 0), head=(0, 34, 0), left=(5.2, -10.8, 23.0), along=(0, -1, 0), back=(0, 0, 1), swL=(52, 180))
    c.k(.86, "linear", grip=(-9.7, -1.3, 25.7), way=(-.08, 1, .17), swL=(62, 180))
    c.k(1.08, "fall", grip=(-7.6, -12.6, 15.4), way=(.04, -1, -.56), torso=(36, 20, 0), head=(0, -12, 0), left=(8.0, -2.6, 20.0), swL=(76, 0))
    c.k(.97, "linear", way=(-1, 0, .05), grip=(-10.2, -7.0, 22.6))
    c.mark("glint", .55).mark("release", .86).mark("hit1", 1.08).mark("trail_on", .88).mark("trail_off", 1.22).mark("recover", 1.25).thud(1.08, .15)
    c.k(1.32, "out", grip=(-6.8, -12.8, 15.4), way=(.16, -1, -.56), swL=(44, 0), torso=(36, 26, 0))
    c.to(2.5, STAND)
    return c


def coins2():
    """It lifts the gold high over the hall and shakes it out."""
    c = Clip("attack_coins2", 3.2, STAND, own=True)
    c.k(.85, "stone", grip=(-4.4, -10.0, 33.0), way=(.14, 1, -.04), hold=(1, 0.0), torso=(-8, 6, -3), head=(-26, -6, 0), left=(5.6, -10.6, 30.0), along=(-.2, -.6, .8), back=(0, 1, 0))
    c.k(1.05, "linear", tipR=(8, 0), grip=(-4.4, -10.1, 33.1))
    for i, t in enumerate((1.15, 1.23, 1.31, 1.39, 1.47)):
        c.k(t, "linear", tipR=(36 + i * 7, 0), grip=(-4.4 + .7 * (-1) ** i, -10.1, 33.1 - .4 * (i % 2)), swR=(10, 90 if i % 2 else -90))
    for t, roll in ((1.68, -1), (1.94, 1), (2.20, -1)):
        c.k(t, "inout", tipR=(76, 0), grip=(-4.4 + 1.0 * roll, -10.4, 32.4), swR=(14, 90 * roll), torso=(0, 6 + 7 * roll, -3))
    c.mark("rattle", 1.10).mark("release", 1.05).mark("hit1", 1.50).mark("hit2", 1.92).mark("hit3", 2.34).mark("recover", 2.40)
    c.to(3.2, STAND)
    return c


def verdict2():
    c = Clip("attack_verdict2", 3.8, STAND, own=True)
    high = P(grip=(-9.4, -8.0, 20.0), way=(1, -.05, .06), hold=(1, -4.0), left=(9.0, -4.0, 33.4), along=(.05, -.05, 1), back=(0, 1, 0), torso=(-6, 4, 3), head=(-4, 0, 0))
    c.to(1.05, high, "stone")
    c.k(1.25, "linear", left=(9.1, -4.0, 33.8))
    c.hold(2.60, "grip", "way", "torso", "head", "left", "along", "back")
    c.mark("bell", .40).mark("stroke1", .40).mark("release", 1.30).mark("guard_on", 1.30).mark("guard_off", 2.70)
    c.k(2.90, "in", left=(5.6, -11.6, 19.0), along=(-.1, -1, -.4), back=(0, -.3, 1), torso=(18, -10, 0), head=(16, 0, 0))
    c.thud(2.90, .16).mark("recover", 2.90)
    c.to(3.8, STAND)
    c.mark("hit1", 2.7)
    return c


def court2():
    c = Clip("attack_court2", 4.2, STAND, own=True)
    hide = P(grip=(-9.6, -10.0, 17.6), way=(.55, -.45, -.70), left=(1.3, -10.6, 27.6), along=(-.42, -.05, 1), back=(0, -1, 0), torso=(20, 0, 0), head=(20, 0, 0))
    c.to(1.00, hide, "stone")
    c.k(1.20, "linear", head=(22, 0, 0))
    c.hold(1.20, "grip", "way", "left", "along", "back", "torso")
    c.k(1.80, "inout", head=(16, 24, 0)).k(2.50, "inout", head=(16, -26, 0)).k(3.05, "inout", head=(20, 0, 0))
    c.hold(3.15, "grip", "way", "left", "along", "back", "torso")
    c.mark("lamps_out", .35).mark("release", 1.20).mark("watch_on", 1.20).mark("watch_off", 3.15).mark("recover", 3.25)
    c.to(4.2, STAND)
    c.mark("hit1", 3.15)
    return c


KNEES = {**STAND, **P(kneel=1, stand=.66, grip=(-8.6, -12.6, 8.4), way=(.66, -.66, -.34), torso=(34, -14, 10), head=(26, 10, 8), left=(5.6, -12.0, 3.0), along=(-.2, -1, -.2), back=(0, 0, 1), swR=(0, 0), swL=(0, 0))}


def kneel2():
    """Standing, a cracked Witness in the pan: the scale goes over and takes it down on one knee."""
    c = Clip("kneel2", 5.0, STAND, own=True)
    c.k(.20, "out", torso=(-8, 10, -10), head=(-20, 0, 0), grip=(-10.4, -5.0, 19.0), way=(-.6, -.3, -.7))
    c.to(.80, KNEES, "fall")
    c.thud(.80, .5).mark("fall", .80).mark("dust1", .80).mark("stroke1", .80)
    falling_rubble(c, .85, ((-3.0, -10.0, 8.0), (2.6, -10.4, 8.4), (.4, -9.6, 9.0)))
    c.k(1.05, "out", torso=(30, -14, 10), head=(20, 10, 8))
    for i, t in enumerate((1.6, 2.3, 3.0, 3.7, 4.3, 5.0)):
        s = 1 if i % 2 else -1
        c.k(t, "inout", torso=(34 + 2 * s, -14, 10), head=(26 + 3 * s, 10 - 5 * s, 8))
    return c


def rise2():
    c = Clip("rise2", 1.7, KNEES, own=True)
    c.k(.45, "stone", head=(0, 6, 4))
    c.k(.55, "linear", kneel=1, stand=.66)
    c.to(1.7, STAND, "inout")
    c.thud(1.6, .2).mark("dust1", 1.6)
    return c


def pinned2():
    return Clip("pinned2", 1.0, KNEES, own=True, fn=lambda u, p: dict(
        torso=(32 + 3 * math.sin(2 * math.pi * u), -14, 10 + 2 * math.sin(4 * math.pi * u)), head=(18 + 6 * math.sin(2 * math.pi * u), 12, 8)))


def death2(name, seconds):
    """From its feet: to the knee, the beam level along the floor, and its head down over it."""
    c = Clip(name, seconds, STAND, own=True)
    s = seconds / 4.4
    c.k(.55 * s, "out", torso=(-12, 0, 0), head=(-22, 0, 0), grip=(-8.0, -7.0, 27.0))
    c.to(1.9 * s, {**KNEES, **P(grip=(-6.0, -13.6, 8.6), way=(1, 0, -.10), torso=(18, 0, 0), head=(6, 0, 0))}, "stone")
    c.k(2.6 * s, "out", way=(1, 0, .02), grip=(-4.4, -13.8, 8.0))
    c.k(3.1 * s, "inout", way=(1, 0, 0))
    c.k(4.2 * s, "stone", head=(36, 0, 0), torso=(28, 0, 0))
    c.mark("fall", 1.9 * s).mark("dust1", 1.9 * s).mark("stroke1", 2.6 * s).thud(1.9 * s, .45).thud(4.2 * s, .12)
    falling_rubble(c, 1.95 * s, ((-3.0, -10.0, 8.0), (2.6, -10.4, 8.4), (.4, -9.6, 9.0)))
    return c


def clips():
    return [sleep(), idle(), walk(), wake(), roar(), pan_drop(), sweep(), counterweight(), coins(), verdict(), court(),
            kneel(), rise(), pinned(), death("death", .9), death("death_full", 4.4), stand_up(), phase2(),
            pan_drop2(), sweep2(), counterweight2(), coins2(), verdict2(), court2(), kneel2(), rise2(), pinned2(),
            death2("death2", .9), death2("death_full2", 4.4)]


# ---------------------------------------------------------------- the Witnesses

W_REST = dict(at=(0, 0, 0), lean=(0,), yaw=(0,), roll=(0,), head=(0, 0), headoff=(0, 0, 0), arm=(0, 0, 0), spin=(0, 0, 0),
              headfall=(0,), fall=(0,))


class Witness:
    """A stone clerk. It has no legs: it walks by rocking over the corners of its own base."""

    def __init__(self, card, points):
        joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
        self.sk = S.Skeleton(joints)
        self.points = points
        self.body = points["Body"]

    def solve(self, p):
        rx = lambda d: R.rx(-math.radians(d))
        turns = {}
        rot = R.ry(math.radians(p["yaw"][0])) * rx(p["lean"][0]) * R.rz(math.radians(p["roll"][0]))
        turns["Root"] = rot
        turns["Neck"] = (R.ry(math.radians(p["head"][1])) * rx(p["head"][0]) * R.ry(0)).at(sk(p["headoff"]))
        pitch, yaw, roll = p["arm"]
        turns["Arm"] = R.ry(math.radians(yaw)) * rx(pitch) * R.rz(math.radians(roll))
        for thing in W.THINGS:
            a, b, c = p["spin"]
            turns[thing] = R.ry(math.radians(b)) * rx(a) * R.rz(math.radians(c))
        parts = self.sk.pose(turns)
        low = min(parts["Body"].point(q)[1] for q in self.body)
        turns["Root"] = rot.at(R.add(sk(p["at"]), (0, -low, 0)))
        # what comes loose drops to the floor, wherever the fallen body has carried it
        for joint, child, share in (("Neck", "Head", p["headfall"][0]), *((t, t, p["fall"][0]) for t in W.THINGS)):
            if share <= 0:
                continue
            parts = self.sk.pose(turns)
            low = min(parts[child].point(q)[1] for q in self.points[child])
            parent = "Body" if joint == "Neck" else "Arm"
            move = parts[parent].rot().inv().turn((0, -low * share, 0))
            turns[joint] = turns[joint].at(R.add(turns[joint].p, move))
        return turns

    def pose(self, turns):
        return self.sk.pose(turns)


class WClip(Clip):
    def __init__(self, name, seconds, base=None, fn=None):
        self.name, self.length, self.fn, self.only = name, round(seconds * 60), fn, None
        self.base, self.keys, self.marks = base or W_REST, {}, {}
        self.loop = name in LOOPS
        self.shakes = []
        self.k(0, "linear", **self.base)

    def value(self, name, f):
        if name not in self.keys:
            return W_REST[name]
        return super().value(name, f)

    def at(self, f):
        p = {n: self.value(n, f) for n in W_REST}
        if self.fn:
            p.update(self.fn(f / max(self.length, 1), p))
        return p


def witness_clips():
    out = []
    out.append(WClip("sleep", 4.0))
    out.append(WClip("idle", 8.0, fn=lambda u, p: dict(
        head=(2 * math.sin(2 * math.pi * u), 22 * smooth((u - .15) / .1) - 40 * smooth((u - .45) / .12) + 18 * smooth((u - .80) / .12)))))

    c = WClip("wake", 2.6)                                  # it steps down from the wall
    c.k(.30, "linear", head=(0, 0))
    c.k(.80, "stone", head=(-10, 0), lean=-3)
    c.k(1.05, "inout", roll=-7, yaw=8, at=(0, -.1, .25))
    c.k(1.30, "in", roll=0, at=(0, -.6, 0), yaw=4)
    c.k(1.60, "out", roll=8, yaw=-8, at=(0, -1.1, .30))
    c.k(1.90, "in", roll=0, at=(0, -1.8, 0), yaw=0)
    c.k(2.20, "out", lean=7, arm=(-8, 0, 0), head=(6, 0))
    c.k(2.60, "inout", lean=0, arm=(0, 0, 0), head=(0, 0))
    c.mark("dust1", .30).mark("step1", 1.30).mark("step2", 1.90)
    out.append(c)

    def walking(u, p):
        s = math.sin(2 * math.pi * u)
        return dict(roll=(10 * s,), yaw=(11 * math.sin(2 * math.pi * u + .5),), lean=(3 + 2 * abs(math.cos(2 * math.pi * u)),),
                    head=(2, -9 * math.sin(2 * math.pi * u + .5)), arm=(3 * math.sin(4 * math.pi * u), 0, -4 * s))
    c = WClip("walk", 1.5, fn=walking)
    c.marks["stride"] = 3.2                                  # studs a round, kept as studs
    c.mark("step1", .001).mark("step2", .75)
    out.append(c)

    c = WClip("attack_smash", 2.3)                          # what it holds goes up over its head and comes down
    c.k(.75, "stone", arm=(-112, 0, 0), lean=-12, head=(-16, 0), at=(0, .1, 0))
    c.k(.95, "linear", arm=(-118, 0, 0), lean=-13)
    c.k(1.12, "fall", arm=(2, 0, 0), lean=24, head=(18, 0), at=(0, -1.1, 0))
    c.k(1.50, "linear", arm=(0, 0, 0), lean=22)
    c.k(2.30, "inout", arm=(0, 0, 0), lean=0, head=(0, 0), at=(0, 0, 0))
    c.mark("release", .95).mark("hit1", 1.12).mark("dust1", 1.12).mark("trail_on", .96).mark("trail_off", 1.15).mark("recover", 1.25)
    out.append(c)

    c = WClip("attack_jab", 1.8)                            # drawn back to its chest, then driven straight into you
    c.k(.45, "stone", arm=(-34, 0, 0), lean=-9, head=(-8, 0), at=(0, .3, 0))
    c.k(.55, "linear", arm=(-38, 0, 0), lean=-10)
    c.k(.72, "fall", arm=(-62, 0, 0), lean=17, head=(8, 0), at=(0, -1.6, 0))
    c.k(1.10, "linear", arm=(-58, 0, 0), lean=15)
    c.k(1.80, "inout", arm=(0, 0, 0), lean=0, head=(0, 0), at=(0, 0, 0))
    c.mark("release", .55).mark("hit1", .72).mark("recover", .80)
    out.append(c)

    c = WClip("attack_sweep", 2.3)                          # it winds round, arms level, and turns through you
    c.k(.70, "stone", yaw=-80, arm=(-46, -28, 0), head=(0, 56), lean=-3, roll=5)
    c.k(.88, "linear", yaw=-90, arm=(-48, -32, 0), head=(0, 62))
    c.k(1.12, "in", yaw=40, arm=(-40, 20, 0), head=(4, -10), roll=-6, lean=8, at=(0, -.7, 0))
    c.k(1.35, "out", yaw=104, arm=(-30, 30, 0), head=(4, -46))
    c.k(2.30, "inout", yaw=0, arm=(0, 0, 0), head=(0, 0), lean=0, roll=0, at=(0, 0, 0))
    c.mark("release", .88).mark("hit1", 1.08).mark("trail_on", .90).mark("trail_off", 1.30).mark("recover", 1.35)
    out.append(c)

    c = WClip("stagger", .7)
    c.k(.10, "out", lean=-12, roll=7, head=(-20, 14), arm=(-20, 0, 12))
    c.k(.32, "inout", lean=6, roll=-5, head=(10, -8), arm=(6, 0, -6))
    c.k(.70, "inout", lean=0, roll=0, head=(0, 0), arm=(0, 0, 0))
    out.append(c)

    for name, seconds in (("death", .9), ("death_full", 2.2)):       # it breaks: topples, the head rolls, the thing falls
        c = WClip(name, seconds)
        s = seconds / 2.2
        c.k(.30 * s, "out", lean=-8, roll=6, head=(-24, 20), arm=(-24, 0, 10))
        c.k(1.00 * s, "fall", lean=-84, roll=16, at=(.6, 1.6, 0), arm=(-60, 20, 30), head=(-10, 40))
        c.k(1.15 * s, "out", lean=-78, roll=18, head=(30, 70), headoff=(.5, .3, .5))
        c.k(1.35 * s, "in", lean=-86, head=(70, 110), headoff=(1.6, -.6, .2), headfall=.7, fall=.55, spin=(70, 40, 30))
        c.k(1.9 * s, "out", head=(96, 150), headoff=(2.6, -1.0, -.1), headfall=1, fall=1, spin=(120, 70, 60))
        c.mark("fall", 1.00 * s).mark("dust1", 1.00 * s).mark("stroke1", 1.35 * s)
        out.append(c)
    return out


def witness_build(body, clip):
    return [body.solve(clip.at(f)) for f in range(clip.length + 1)]


# ---------------------------------------------------------------- the stored form

def line(a, b, x):
    return R.add(R.mul(a, 1 - x), R.mul(b, x))


def store(skeleton, clip, frames):
    """skeleton.store, with the travel of the joints that move (MobClip's at) on the same frames as their turns. The
    hips travel as the joint Root, not as the clip's root, so the robe of phase 2 carries them over the seated clips."""
    marks = {n: (f if n == "stride" else round(f / 60, 4)) for n, f in clip.marks.items()}
    raw = {"length": round(clip.length / 60, 4), "fps": 60, "marks": marks, "joints": {}, "at": {}}
    for n in skeleton.names:
        if clip.only and n not in clip.only:
            continue
        quats = []
        for f in frames:
            q = f[n].quat() if n in f else (0, 0, 0, 1)
            if quats and sum(i * j for i, j in zip(quats[-1], q)) < 0:
                q = tuple(-c for c in q)
            quats.append(q)
        places = [tuple(f[n].p) if n in f else (0, 0, 0) for f in frames]
        moves = any(R.size(p) > .004 for p in places)
        room = 1.3 if n.startswith(("Pan", "Fall", "Rubble")) else .5
        keep = set(C._thin(quats, R.slerp, R.quat_angle, lambda a, b: R.quat_angle(a, b) > C.WIDEST, [room] * len(quats)))
        if moves:
            keep |= set(C._thin(places, line, lambda a, b: R.size(R.sub(a, b)) / .03, lambda a, b: False))
        keep = sorted(keep)
        still = not moves and all(R.quat_angle(q, (0, 0, 0, 1)) < .1 for q in quats)
        if still and not clip.only:
            continue
        raw["joints"][n] = [v for i in keep for v in [i] + [round(c * C.QUAT) for c in quats[i]]]
        if moves:
            raw["at"][n] = [v for i in keep for v in [i] + [round(c * C.STUDS) for c in places[i]]]
    raw["root"] = [0, 0, 0, 0]
    return raw


def files(kind, raws):
    S.WHOLE = 110000                                        # the travel of the joints is added on top
    texts = S.files(kind, {k: {x: y for x, y in v.items() if x != "at"} for k, v in raws.items()})
    for name, text in texts.items():
        text = text.replace(f"generated by art/mobs/animate.py from art/mobs/clips_{kind}.py", "generated by art/mobs/clips_assayer.py")
        for clip, raw in raws.items():
            head = f"\t{clip} = {{\n"
            if raw["at"] and head in text:
                line_ = "\t\tat = {\n" + "".join(f'\t\t\t{j} = "{C.text(v, 3)}",\n' for j, v in raw["at"].items()) + "\t\t},\n"
                text = text.replace(head, head + line_, 1)
        texts[name] = text
    return texts


def replay(skeleton, raw, f):
    out = {}
    for n in skeleton.names:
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
    return out


# ---------------------------------------------------------------- numbers

def measure(skeleton, points, clip, raw, watch):
    """The lowest every part gets, and the fastest the watched ends move before each blow."""
    bodies = [skeleton.pose(replay(skeleton, raw, f)) for f in range(clip.length + 1)]
    lows = {}
    for part, pts in points.items():
        if part in HIDDEN or part == "Plinth" or (part in ("Lap", "FallC", "FallR", "FallL", "Train")):
            continue
        low = min((min(b[part].point(q)[1] for q in pts), f) for f, b in enumerate(bodies))
        if low[0] < -.20:
            lows[part] = low
    size = sum(len(j) // 5 for j in raw["joints"].values())
    print(f"mob {clip.name:22s} {raw['length']:.2f} s {size:5d} keys  " + " ".join(f"{n}={v}" for n, v in raw["marks"].items() if n != "own"))
    if lows:
        print("!!    under the floor: " + ", ".join(f"{p} {v:.2f} at {f / 60:.2f}" for p, (v, f) in lows.items()))
    for mark, f in clip.marks.items():
        if not mark.startswith("hit") or not clip.name.startswith("attack"):
            continue
        best = (0, "")
        for label, (part, q) in watch.items():
            track = [b[part].point(q) for b in bodies]
            for i in range(max(1, f - 10), f + 1):
                best = max(best, (R.size(R.sub(track[i], track[i - 1])) * 60, label))
        print(f"mob     {mark}: {best[1]} {best[0]:.0f} studs/s")
    if clip.loop:
        a, b = replay(skeleton, raw, 0), replay(skeleton, raw, clip.length)
        seam = max(R.quat_angle(a[n].quat(), b[n].quat()) for n in skeleton.names)
        if seam > 1.5:
            print(f"!!    the loop jumps by {seam:.1f} degrees")


# ---------------------------------------------------------------- the pictures

def matrix(cf):
    from mathutils import Matrix
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
    return M @ m @ M.inverted()


def film(kind, skeleton, made, names, out, turn, centre, reach, size, warnings):
    """Strips of each clip in colour, and one sheet of the warnings as black shapes."""
    import bpy

    import look
    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, kind, kind + ".blend"))
    stage.studio(False)
    s = bpy.context.scene
    s.eevee.taa_render_samples = 8
    objects = {o.name: o for o in s.objects if o.type == "MESH" and not o.name.startswith("ground")}
    if kind == "assayer_witness":
        for n, o in objects.items():
            o.hide_render = n in W.THINGS and n != "Hammer"
    man = stage.block_player()
    stage.stand(man, (-reach * .40, -reach * .10, 0), turn)

    def pose(raw, f):
        parts = skeleton.pose(replay(skeleton, raw, f))
        for n, o in objects.items():
            if n in parts:
                o.matrix_world = matrix(parts[n])
        bpy.context.view_layer.update()

    look.camera(centre, turn, 8, 200, ortho=reach)
    rows, sheet = [], 0
    for name in names:
        clip, raw = made[name]
        picks = [round(i * clip.length / 7) for i in range(8)]
        for mark in ("release", "hit1"):
            if mark in clip.marks:
                i = min(range(1, 7), key=lambda i: abs(picks[i] - clip.marks[mark]))
                picks[i] = clip.marks[mark]
        row = []
        for f in sorted(picks):
            pose(raw, f)
            label = f"{f / 60:.2f} " + " ".join(k for k, v in clip.marks.items() if v == f and k not in ("own", "stride"))
            row.append(stage.titled(look.shoot(*size), label))
        rows.append([stage.caption(name, size[0] * 8, 40)])
        rows.append(row)
        if len(rows) >= 12:
            sheet += 1
            stage_save(rows, f"{out}_{sheet}")
            rows = []
    if rows:
        sheet += 1
        stage_save(rows, f"{out}_{sheet}")
    if not warnings:
        return
    black = look.plain("black", (0, 0, 0), True)
    for o in list(s.collection.objects):
        if o.name.startswith("ground"):
            o.hide_render = True
    bpy.context.view_layer.material_override = black
    for n in s.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs[0].default_value = (.75, .73, .68, 1)
            n.inputs[1].default_value = 1.0
    rows, row = [], []
    for name in warnings:
        if name not in made:
            continue
        clip, raw = made[name]
        pose(raw, clip.marks.get("release", 0))
        for o in objects.values():
            o.hide_render = max((o.matrix_world @ v.co).z for v in o.data.vertices) < -.05
        row.append(stage.titled(look.shoot(size[0] * 4 // 3, size[1] * 4 // 3), name.replace("attack_", "") + ", at release"))
        if len(row) == 6:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    bpy.context.view_layer.material_override = None
    stage_save(rows, f"{out}_warnings")


def stage_save(rows, name):
    import assayer_stage
    assayer_stage.save_jpg(rows, name)


def inside(args):
    jobs = (("assayer", Judge, clips(), build), ("assayer_witness", Witness, witness_clips(), witness_build))
    filming = "--film" in args
    wanted = [a for a in args if not a.startswith("--")]
    for kind, maker, made, how in jobs:
        card, points = load(kind)
        body = maker(card, points)
        skeleton = body.solver.skeleton if kind == "assayer" else body.sk
        raws, have = {}, {}
        for clip in made:
            if filming and wanted and clip.name not in wanted:
                continue
            raws[clip.name] = store(skeleton, clip, how(body, clip))
            have[clip.name] = (clip, raws[clip.name])
        if filming:
            if kind == "assayer":
                film(kind, skeleton, have, list(have), "assayer_clips", 34, (0, -5, 17), 50, (440, 440),
                     [n for n in have if n.startswith("attack")])
            else:
                film(kind, skeleton, have, list(have), "assayer_witness_clips", 40, (0, -1.0, 4.4), 14, (380, 400), [])
            continue
        if kind == "assayer":
            watch = {"PanR": ("PanR", min(points["PanR"], key=lambda q: q[1])), "PanL": ("PanL", min(points["PanL"], key=lambda q: q[1])),
                     "beam end": ("Beam", min(points["Beam"], key=lambda q: q[0]))}
        else:
            watch = {"hand": ("Arm", min(points["Arm"], key=lambda q: q[2]))}
        for name, (clip, raw) in have.items():
            measure(skeleton, points, clip, raw, watch)
        if "--check" in args:
            continue
        texts = files(kind, raws)
        for name, text in texts.items():
            with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
                f.write(text)
        old = len(texts) + 1
        while os.path.exists(os.path.join(CLIPS, f"{kind}_{old}.luau")):
            os.remove(os.path.join(CLIPS, f"{kind}_{old}.luau"))
            old += 1
        print(f"mob {kind}: {len(raws)} clips, " + ", ".join(f"{n} {len(t)}" for n, t in texts.items()) + " characters")


if __name__ == "__main__":
    inside(sys.argv[sys.argv.index("--") + 1:])
