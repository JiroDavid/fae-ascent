"""How Hesta Koll moves. Plain Python: no Blender and no numpy.

python3 art/mobs/clips_hesta.py            writes src/shared/Data/MobClips/hesta.luau and prints the measurements
python3 art/mobs/clips_hesta.py --check    measurements only
python3 art/mobs/clips_hesta.py --film     also dumps 12 frames of every clip for python3 art/mobs/hesta.py --only film

The hammer leads: hips first, a long drag, a dead stop, and the body catches up. Times are seconds, places are design
units in skeleton space (+x her right, y up, -z forward), the game draws her SIZE times larger."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pose_biped  # noqa: E402
import skeleton as S  # noqa: E402
from untwist import untwist  # noqa: E402

R = pose_biped.R
CF = S.CF


def _quat(cf):
    q = cf.quat()
    return tuple(-v for v in q) if q[3] < 0 else q


def drape(rig, turns, lying=False):
    """The leather apron: the first length gives way to the thighs, the ones below fold and hang by their weight."""
    hips = rig.parts(turns)["LowerTorso"].rot()
    ahead = hips.turn((0, 0, -1))
    level = R.ry(math.atan2(-ahead[0], -ahead[2]))
    for chain, way in ((("ApronFront", "ApronFront2", "ApronFront3"), 1), (("ApronBack", "ApronBack2"), -1)):
        top = chain[0]
        if top in turns and not lying:
            kept = turns[top]
            turns[top] = R.from_quat(R.slerp((0, 0, 0, 1), _quat(kept), .80))
            if rig.lowest(turns, [top]) < -.08:
                turns[top] = kept
        for n, joint in enumerate(chain[1:]):
            if joint not in rig.child:
                continue
            parent = rig.parts(turns)[rig.parent_part[joint]].rot()
            hung = parent.inv() * level
            base = R.from_quat(R.slerp((0, 0, 0, 1), _quat(hung), 0 if lying else (.62, .80)[n]))
            turns[joint] = base
            corners = rig.points[rig.child[joint]]
            body = rig.parts(turns)[rig.parent_part[joint]]
            pivot = rig.pivot[joint]

            def low(turn):
                at = body * CF(pivot) * turn * CF(R.mul(pivot, -1))
                return min(at.point(q)[1] for q in corners)
            # the first of the two keeps high enough for the one under it to lie on the ground
            floor = .30 if n == 0 and len(chain) > 2 else -.02
            best, high = base, low(base)
            for step in range(1, 19):
                if high >= floor:
                    break
                turn = R.rx(way * step * .1) * base
                got = low(turn)
                if got > high:
                    best, high = turn, got
            turns[joint] = best
    return turns


SIZE = 1.3333
FPS = 60
OUT = os.path.join(HERE, "..", "out")
CLIPS = os.path.join(HERE, "..", "..", "src", "shared", "Data", "MobClips")
HEAD = 3.30     # from the right hand to the middle of the hammer head, along the haft


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def lerp(a, b, x):
    return tuple(p + (q - p) * x for p, q in zip(a, b))


def unit(v):
    return R.unit(v)


def swing(a, b, x):
    """A direction on its way from a to b, along the arc."""
    a, b = unit(a), unit(b)
    d = max(-1.0, min(1.0, R.dot(a, b)))
    if d > .9999:
        return b
    if d < -.999:
        b = unit(add(b, (.02, .05, .02)))
        d = R.dot(a, b)
    w = math.acos(d)
    return tuple((math.sin((1 - x) * w) * p + math.sin(x * w) * q) / math.sin(w) for p, q in zip(a, b))


EASE = {"lin": lambda x: x, "in": lambda x: x * x, "in3": lambda x: x * x * x, "out": lambda x: 1 - (1 - x) ** 2,
        "inout": lambda x: x * x * (3 - 2 * x), "snap": lambda x: 1 - (1 - x) ** 3, "drag": lambda x: x ** 1.6}

# ---------------------------------------------------------------- the stance: she rests on the hammer

GRIP, POINT = (2.24, 1.74, -.30), (.40, -.29, -.87)


def hand(grip=GRIP, point=POINT, edge=None, pole=(.8, -.3, .5)):
    point = unit(point)
    if edge is None:
        # the striking face looks the way the head is travelling in most blows: down, or forward when the haft is steep
        edge = R.cross(point, (0, 1, 0)) if abs(point[1]) < .9 else (1, 0, 0)
    return dict(grip=grip, point=point, edge=unit(edge), pole=pole)


def two(s=1.1, pole=(-1, -.4, .1)):
    """The left hand on the haft, s further up it."""
    return dict(on=s, pole=pole)


def loose(wrist=(-2.16, 2.20, -.10), along=(0, -1, 0), pole=(-1, -.3, .5), world=False):
    """A free hand, placed as if the chest stood at rest: it rides with the chest. world: the place is the floor's."""
    return dict(wrist=wrist, along=along, pole=pole, world=world)


ZERO = (0, 0, 0)
FOOT = dict(x=0.0, z=0.0, lift=0.0, yaw=0.0, heel=0.0)


def foot(x=0.0, z=0.0, lift=0.0, yaw=0.0, heel=0.0):
    return dict(x=x, z=z, lift=lift, yaw=yaw, heel=heel)


def wide(a=0.0):
    return dict(rfoot=foot(.30 + a, .45, yaw=-22), lfoot=foot(-.25 - a, -.55, yaw=14))


BONES = ("hips", "root", "waist", "neck", "Door", "ChimneyL", "ChimneyR", "Bellows")
STANCE = {**{k: ZERO for k in BONES}, "rfoot": FOOT, "lfoot": FOOT, "rhand": hand(), "lhand": loose()}


def mix(a, b, x, y):
    """Between two full poses; y is the eased share for the hammer, x for the body."""
    out = {k: lerp(a[k], b[k], x) for k in BONES}
    for k in ("rfoot", "lfoot"):
        fa, fb = a[k], b[k]
        if "knee" in fa or "knee" in fb:
            ka, kb = fa if "knee" in fa else None, fb if "knee" in fb else None
            out[k] = dict(blend=(fa, fb, x)) if (ka is None) != (kb is None) else {n: lerp(fa[n], fb[n], x) for n in ("knee", "ankle", "foot")}
        else:
            out[k] = {n: fa[n] + (fb[n] - fa[n]) * x for n in FOOT}
    ha, hb = a["rhand"], b["rhand"]
    out["rhand"] = dict(grip=lerp(ha["grip"], hb["grip"], y), point=swing(ha["point"], hb["point"], y),
                        edge=swing(ha["edge"], hb["edge"], y), pole=lerp(ha["pole"], hb["pole"], y))
    out["lhand"] = dict(blend=(a["lhand"], b["lhand"], x))
    return out


class Clip:
    """Keys on top of each other: what a key does not name stays as the key before had it."""

    def __init__(self, name, length, start=None):
        self.name, self.length = name, length
        self.keys = [(0.0, {**STANCE, **(start or {})}, "lin", "lin")]
        self.marks, self.notes, self.layers = {}, {}, []
        self.loop = False

    def key(self, t, ease="inout", hammer=None, **change):
        self.keys.append((t, {**self.keys[-1][1], **change}, ease, hammer or ease))
        return self

    def home(self, t, ease="inout"):
        self.keys.append((t, dict(STANCE), ease, ease))
        return self

    def layer(self, f):
        """f(t, pose) changes a frame: breathing, shudder."""
        self.layers.append(f)
        return self

    def at(self, t):
        keys = self.keys
        for (ta, a, _, _), (tb, b, ease, hammer) in zip(keys, keys[1:]):
            if ta <= t <= tb and tb > ta:
                x = (t - ta) / (tb - ta)
                pose = mix(a, b, EASE[ease](x), EASE[hammer](x))
                break
        else:
            pose = mix(keys[-1][1], keys[-1][1], 0, 0)
        for f in self.layers:
            f(t, pose)
        return pose


def bump(t, a, b):
    """0 outside a..b, rises and falls inside."""
    return math.sin(math.pi * (t - a) / (b - a)) ** 2 if a < t < b else 0.0


def shudder(a, b, size=2.0, rate=13.0):
    """The pack and the body shake between a and b."""
    def f(t, pose):
        k = bump(t, a, b) ** .5 * size
        s, c = math.sin(2 * math.pi * rate * t), math.cos(2 * math.pi * rate * 1.3 * t)
        pose["ChimneyL"] = add(pose["ChimneyL"], (k * s, 0, k * 1.4 * c))
        pose["ChimneyR"] = add(pose["ChimneyR"], (k * c, 0, -k * 1.4 * s))
        pose["Bellows"] = add(pose["Bellows"], (0, 0, k * 2 * s))
        pose["waist"] = add(pose["waist"], (k * .25 * s, k * .2 * c, 0))
    return f


def pump(times, size=14.0):
    """The bellows close at these moments, the chest and chimneys answer."""
    def f(t, pose):
        for at_ in times:
            k = bump(t, at_ - .12, at_ + .16)
            pose["Bellows"] = add(pose["Bellows"], (0, 0, size * k))
            pose["ChimneyL"] = add(pose["ChimneyL"], (-2.5 * k, 0, -3 * k))
            pose["ChimneyR"] = add(pose["ChimneyR"], (-2.5 * k, 0, 4 * k))
            pose["waist"] = add(pose["waist"], (-2.0 * k, 0, 0))
    return f


# ---------------------------------------------------------------- one frame

class Rig:
    def __init__(self):
        with open(os.path.join(OUT, "creatures", "hesta", "hesta.rig.json")) as f:
            card = json.load(f)
        with open(os.path.join(HERE, "work", "hesta.points.json")) as f:
            points = json.load(f)
        self.card = card
        joints = [(j["name"], j["parent"], j["child"], j["pivot"]) for j in card["joints"]]
        pivot = {j["name"]: j["pivot"] for j in card["joints"]}
        grip = pivot["RightGrip"]
        head = pivot["HammerHot"]
        d = unit(tuple(b - a for a, b in zip(grip, head)))
        edge = R.cross(d, (0, 0, 1))
        self.rig = pose_biped.Biped(joints, points, weapon=dict(grip=tuple(grip), point=d, edge=unit(edge)),
                                    cloth=dict(front="ApronFront", back="ApronBack"), hang=("Lamp",))
        self.grip = pose_biped.to_skeleton(grip)
        self.head = pose_biped.to_skeleton(head)
        # pose_biped asks for the lowest corner of one part again and again: only walk the joints above that part
        up = {c: (n, p, v) for n, p, c, v in self.rig.skeleton.joints}

        def lowest(turns, names=None):
            done = {"HumanoidRootPart": CF()}

            def where(part):
                if part not in done:
                    name, parent, pivot = up[part]
                    t = turns.get(name)
                    at = where(parent) * CF(pivot)
                    done[part] = (at * t if t else at) * CF(R.mul(pivot, -1))
                return done[part]
            return min(where(p).point(q)[1] for p in (names or points) if p in up or p in done for q in points[p])
        self.rig.lowest = lowest

    def solve(self, pose, floor_hammer=True):
        rig = self.rig
        body = {k: pose[k] for k in ("hips", "root", "waist", "neck")}
        for k in ("Door", "ChimneyL", "ChimneyR", "Bellows"):
            body[k] = pose[k]
        feet, blends = {}, {}
        for k in ("rfoot", "lfoot"):
            if "blend" in pose[k]:
                blends[k] = pose[k]["blend"]
                feet[k] = blends[k][0]
            else:
                feet[k] = pose[k]
        hold = dict(pose["rhand"])
        left = pose["lhand"]["blend"]

        def one(left_spec, hold_):
            p = dict(body, rhand=hold_, **feet)
            if "on" in left_spec:
                p["lhand"] = left_spec
            turns = rig.solve(dict(p))
            if "on" not in left_spec and left_spec["world"]:
                rig.arm(turns, "Left", {k: v for k, v in left_spec.items() if k != "world"}, None)
            elif "on" not in left_spec:
                chest = rig.parts(turns)["UpperTorso"]
                spec = dict(left_spec, wrist=chest.point(left_spec["wrist"]), along=chest.turn(left_spec["along"]),
                            pole=chest.turn(left_spec["pole"]))
                rig.arm(turns, "Left", spec, None)
            return turns

        turns = one(left[0], hold)
        if floor_hammer and rig.lowest(turns, ["Hammer"]) <= -.06:
            start, lo, hi = hold["point"], 0.0, 1.4
            for _ in range(8):
                mid = (lo + hi) / 2
                hold = dict(hold, point=unit(add(start, (0, mid, 0))))
                lo, hi = (lo, mid) if rig.lowest(one(left[0], hold), ["Hammer"]) > -.06 else (mid, hi)
            hold = dict(hold, point=unit(add(start, (0, hi, 0))))
            turns = one(left[0], hold)
        x = left[2]
        if x > 0:
            other = one(left[1], hold)
            for j in ("LeftShoulder", "LeftElbow", "LeftWrist"):
                turns[j] = R.from_quat(R.slerp(_quat(turns[j]), _quat(other[j]), x))
        for k, (a, b, x) in blends.items():
            side = "Right" if k == "rfoot" else "Left"
            if x > 0:
                other = dict(turns)
                rig.leg(other, side, b)
                for j in (side + "Hip", side + "Knee", side + "Ankle"):
                    turns[j] = R.from_quat(R.slerp(_quat(turns[j]), _quat(other[j]), x))
        # the plaits are heavy: they hang from the head whichever way she bends
        for joint in ("BraidL", "BraidR"):
            body = rig.parts(turns)
            parent = body["Head"].rot()
            if parent.turn((0, -1, 0))[2] > .02:
                turns[joint] = R.from_quat(R.slerp((0, 0, 0, 1), _quat(parent.inv()), .9))
            else:
                turns[joint] = parent.inv() * body["UpperTorso"].rot()
        drape(rig, turns)
        return turns

    def hammer_head(self, turns):
        return self.rig.parts(turns)["Hammer"].point(self.head)

    def grate(self, pose, hint):
        """The hand and haft that put the hammer head into her own fire, wherever the pack is just now."""
        turns = self.solve(pose, False)
        mouth = self.rig.parts(turns)["Boiler"].point((0, 2.75, 2.65))
        point = unit(R.sub(mouth, hint))
        return hand(R.sub(mouth, R.mul(point, HEAD)), point, pole=(1, -.6, .2))


LAGGED = {"BraidL": .30, "BraidR": .26, "Lamp": .22, "ApronFront2": .45, "ApronFront3": .34, "ApronBack2": .40}


def bake(m, clip):
    """Every frame at 60: joint -> CF. What hangs follows a little late."""
    rig = m.rig
    n = int(round(clip.length * FPS)) + 1
    frames = [m.solve(clip.at(i / FPS)) for i in range(n)]
    untwist(rig.skeleton, frames, clip.loop)
    for joint, share in LAGGED.items():
        state = None
        for _ in range(2 if clip.loop else 1):
            for i, turns in enumerate(frames):
                parent = rig.parts(turns)[rig.parent_part[joint]].rot()
                want = parent * turns.get(joint, CF()).rot()
                q = _quat(want)
                if state is not None and sum(a * b for a, b in zip(state, q)) < 0:
                    q = tuple(-v for v in q)
                state = q if state is None else R.slerp(state, q, share)
                if _ == (1 if clip.loop else 0):
                    turns[joint] = parent.inv() * R.from_quat(state)
    for turns in frames:
        for joint in LAGGED:
            rest_on_floor(rig, turns, joint)
    # where the body sinks on to the cloth the way out of the floor changes side from one frame to the next: ease it
    if clip.name == "overheated":
        for joint in ("ApronFront2", "ApronFront3", "BraidL"):
            state = None
            for i in list(range(n)) * (2 if clip.loop else 1):
                q = _quat(frames[i].get(joint, CF()))
                if state is not None and sum(a * b for a, b in zip(state, q)) < 0:
                    q = tuple(-v for v in q)
                state = q if state is None else R.slerp(state, q, .2)
                frames[i][joint] = R.from_quat(state)
    if clip.loop:
        frames[-1] = frames[0]
    return frames


def rest_on_floor(rig, turns, joint):
    """What would hang through the ground lies on it: the least turn that brings it out."""
    part = [rig.child[joint]]
    was = turns.get(joint, CF())
    high = rig.lowest(turns, part)
    if high >= -.06:
        return
    best = was
    for step in range(1, 19):
        for turn in (R.rx(step * .1), R.rx(-step * .1), R.rz(step * .1), R.rz(-step * .1)):
            turns[joint] = turn * was
            got = rig.lowest(turns, part)
            if got > high:
                best, high = turns[joint], got
        if high >= -.06:
            break
    turns[joint] = best


# ---------------------------------------------------------------- what she does

# the hammer's places, met again and again
BACK = hand((2.15, 2.00, .35), (.45, -.34, .83), pole=(.8, -.2, .5))
TOP = hand((.34, 5.92, -.55), (.02, .93, .37), (0, .37, -.93), (1, 0, -.2))
SUNK = hand((.34, 5.66, -.15), (.02, .66, .75), (0, .75, -.66), (1, 0, -.2))
SLAMMED = hand((.30, 2.20, -2.35), (.02, -.34, -.94), (0, -.94, .34), (1, .1, .2))
WOUND = hand((1.65, 3.55, .65), (.60, .22, .77), (.79, 0, -.61), (.8, -.6, .2))
OUTR = hand((1.90, 3.35, -.75), (1, .04, -.10), (-.10, 0, -1), (1, -.6, .2))
AHEAD = hand((.55, 3.30, -1.85), (.22, -.02, -.98), (-.98, 0, -.22), (1, -.6, .1))
ACROSS = hand((-1.05, 3.45, -1.60), (-.98, .06, -.20), (-.20, 0, .98), (1, -.6, .1))
ROUND = hand((-1.00, 3.55, -.60), (-.80, .12, .58), (.58, 0, .80), (1, -.6, .1))


def anvil(m, name="attack_anvil", again=False):
    c = Clip(name, 3.5 if again else 2.9)
    # hips first: down and back, the head stays where it lies
    c.key(.22, "inout", hips=(.10, -.42, .32), root=(2, -12, 0), waist=(6, -10, 0), neck=(2, 16, 0), **wide(-.05),
          hammer="drag", rhand=hand((2.20, 1.75, .00), (.44, -.33, -.83)))
    c.key(.46, "inout", hips=(0, -.50, -.12), root=(8, -4, 0), waist=(4, -4, 0), lhand=two(1.1),
          rhand=hand((1.35, 2.65, -1.30), (.42, -.48, -.77), pole=(1, -.2, .1)))
    c.key(.70, "in", hips=(0, -.42, -.05), root=(0, 0, 0), waist=(-4, 0, 0), rhand=hand((.60, 4.55, -1.55), (.14, .32, -.94), pole=(1, -.1, -.1)))
    c.key(.90 if not again else .84, "out", hips=(0, -.35, .12), root=(-4, 0, 0), waist=(-12, 0, 0), neck=(6, 0, 0), rhand=TOP)
    release = 1.10 if not again else .95
    c.key(release - .02, "inout", hips=(0, -.46, .34), root=(-7, 0, 0), waist=(-17, 0, 0), neck=(10, 0, 0), rhand=SUNK)
    c.layer(shudder(.86, release, 1.0, 9))
    # the hips drop first, the hammer comes after them
    c.key(release + .03, "in", hips=(0, -.62, -.10), root=(4, 0, 0), waist=(-10, 0, 0), rhand=hand((.34, 5.62, -.75), (.02, .97, -.22), pole=(1, 0, -.2)))
    hit = release + .10
    c.key(release + .06, "lin", waist=(6, 0, 0), rhand=hand((.32, 4.90, -2.10), (.02, .42, -.91), pole=(1, 0, -.1)))
    c.key(hit, "lin", hips=(0, -.80, -.55), root=(20, 0, 0), waist=(28, 0, 0), neck=(-26, 0, 0), rhand=SLAMMED)
    # dead stop; the body catches up afterwards
    c.key(hit + .16, "snap", hips=(0, -1.02, -.66), root=(24, 0, 0), waist=(36, 0, 0), neck=(-14, 0, 0), rhand=SLAMMED)
    if again:
        c.key(1.45, "inout", hips=(0, -.70, -.20), root=(8, 8, 0), waist=(10, 10, 0), neck=(-4, -10, 0), rhand=hand((1.10, 3.10, -1.85), (.35, -.30, -.89)))
        c.key(1.74, "out", hips=(0, -.35, .15), root=(-5, -6, 0), waist=(-14, -6, 0), neck=(6, 8, 0), rhand=TOP)
        c.key(1.88, "inout", hips=(0, -.45, .30), waist=(-17, -4, 0), rhand=SUNK)
        c.key(1.92, "in", hips=(0, -.66, -.10), root=(4, 0, 0), rhand=hand((.34, 5.62, -.75), (.02, .97, -.22), pole=(1, 0, -.2)))
        c.key(1.96, "lin", rhand=hand((.32, 4.90, -2.10), (.02, .42, -.91), pole=(1, 0, -.1)))
        c.key(2.02, "lin", hips=(0, -.95, -.60), root=(22, 0, 0), waist=(32, 0, 0), neck=(-26, 0, 0), rhand=SLAMMED)
        c.key(2.20, "snap", hips=(0, -1.18, -.70), root=(27, 0, 0), waist=(40, 0, 0), neck=(-8, 0, 0))
        end = 2.55
        c.marks.update(release=release, hit1=hit, hit2=2.02, recover=2.25)
    else:
        end = 1.95
        c.marks.update(release=release, hit1=hit, recover=1.45)
    c.layer(shudder(hit, hit + .25, 1.6, 11))
    c.key(end, "inout", hips=(0, -.94, -.60), waist=(33, 0, 0), neck=(-22, 0, 0))
    # she hauls it back: it does not want to come
    c.key(end + .28, "inout", hips=(0, -.75, .15), root=(8, -8, 0), waist=(14, -8, 0), rhand=hand((.80, 2.00, -1.60), (.14, -.34, -.93)))
    c.key(end + .62, "inout", hips=(.05, -.35, .20), root=(2, -6, 0), waist=(4, -6, 0), neck=(-4, 6, 0), lhand=loose(), rhand=hand((1.90, 1.75, -.60), (.34, -.30, -.89)))
    c.home(c.length)
    return c


def beats(m, third=False):
    c = Clip("attack_beats3" if third else "attack_beats", 3.9 if third else 3.2)
    lift = hand((1.45, 3.90, -1.25), (.10, .30, -.95), pole=(1, -.3, .3))
    tap = hand((1.25, 2.20, -1.60), (-.28, -.62, -.73), (-.2, -.8, .6), (1, -.3, .3))
    c.key(.22, "inout", hips=(0, -.28, .05), root=(4, 8, 0), waist=(6, 8, 0), neck=(6, -10, 0), rhand=lift, **wide(-.1))
    c.key(.32, "in3", rhand=tap, waist=(18, 10, 0), hips=(0, -.45, -.05))
    c.key(.46, "out", rhand=lift, waist=(0, 6, 0), hips=(0, -.20, .08))
    c.key(.62, "in3", rhand=tap, waist=(19, 10, 0), hips=(0, -.48, -.05))
    # hips turn first, the head is dragged round behind them
    c.key(.80, "inout", hips=(.15, -.50, .10), root=(5, -36, 0), waist=(6, -20, 0), neck=(0, 40, 0), lhand=two(1.0, (-1, -1, -.4)),
          hammer="drag", rhand=hand((2.00, 3.00, -.60), (.92, -.10, -.38), (-.38, 0, -.92), (1, -.5, .2)))
    c.key(1.04, "out", hips=(.18, -.58, .14), root=(5, -42, 0), waist=(2, -32, 0), neck=(0, 60, 0), rhand=WOUND)
    c.key(1.07, "in", hips=(-.05, -.52, -.15), root=(5, -10, 0), waist=(4, -20, 0), neck=(-2, 30, 0))
    c.key(1.10, "lin", waist=(5, 0, 0), rhand=OUTR)
    c.key(1.15, "lin", hips=(-.10, -.46, -.30), root=(5, 16, 0), waist=(7, 14, 0), neck=(-3, -28, 0), rhand=AHEAD)
    c.key(1.20, "lin", root=(5, 24, 0), waist=(6, 26, 0), neck=(-4, -44, 0), rhand=ACROSS)
    # the weight carries her on past it
    c.key(1.40, "snap", hips=(-.28, -.55, -.25), root=(6, 42, -4), waist=(4, 40, -4), neck=(-4, -70, 4), rhand=ROUND)
    c.key(1.72, "inout", hips=(-.30, -.62, -.10), root=(8, 46, -4), waist=(10, 40, -4), neck=(-6, -74, 4), rhand=hand((-.95, 3.20, -.70), (-.86, -.02, .50), (.5, 0, .86), (1, -.6, .1)))
    c.key(1.81, "in", hips=(-.05, -.56, -.25), root=(6, 22, 0), waist=(7, 22, 0), neck=(-4, -40, 0), rhand=ACROSS)
    c.key(1.86, "lin", rhand=AHEAD, waist=(7, 4, 0), neck=(-3, -10, 0))
    c.key(1.91, "lin", hips=(.12, -.50, -.30), root=(5, -16, 0), waist=(6, -16, 0), neck=(-3, 30, 0), rhand=OUTR)
    c.key(2.10, "snap", hips=(.28, -.60, -.10), root=(5, -40, 3), waist=(4, -36, 3), neck=(0, 66, -3), rhand=WOUND)
    c.marks.update(stroke1=.32, stroke2=.62, release=1.05, hit1=1.15, hit2=1.87)
    if third:
        c.key(2.46, "inout", hips=(.24, -.66, .12), root=(6, -44, 4), waist=(0, -36, 4), neck=(0, 70, -4), rhand=WOUND)
        c.key(2.52, "in", hips=(.0, -.60, -.20), root=(6, -14, 0), waist=(6, -18, 0), neck=(-2, 34, 0), rhand=OUTR)
        c.key(2.57, "lin", hips=(-.10, -.66, -.40), root=(8, 14, 0), waist=(14, 12, 0), neck=(-8, -26, 0), rhand=AHEAD)
        c.key(2.62, "lin", root=(8, 26, 0), waist=(12, 28, 0), neck=(-8, -46, 0), rhand=ACROSS)
        c.key(2.82, "snap", hips=(-.34, -.80, -.20), root=(10, 46, -6), waist=(12, 40, -6), neck=(-8, -74, 6), rhand=ROUND)
        c.marks["hit3"] = 2.57
        c.marks["recover"] = 2.75
        back = 3.05
    else:
        c.marks["recover"] = 2.15
        back = 2.38
    c.key(back, "inout", hips=(0 if not third else -.3, -.75, -.05), neck=(6, 30 if not third else -40, 0))
    c.key(back + .40, "inout", hips=(.08, -.40, .15), root=(4, -10, 0), waist=(10, -8, 0), neck=(0, 6, 0), lhand=loose(), hammer="drag",
          rhand=hand((2.25, 2.00, -.35), (.50, -.36, -.79)))
    c.home(c.length)
    return c


def rush(m):
    c = Clip("attack_rush", 2.4)
    trail = hand((2.35, 2.35, .65), (.30, -.40, .87), (.94, .1, -.3), (.8, -.2, .6))
    c.key(.24, "inout", hips=(0, -.40, .15), root=(4, -6, 0), waist=(12, -6, 0), neck=(14, 6, 0), hammer="drag", rhand=BACK, **wide(-.1))
    # the pack fills: chest up and back, the arm flung wide
    c.key(.62, "inout", hips=(0, -.12, .40), root=(-12, -16, 0), waist=(-26, -10, 0), neck=(-24, 18, 0), ChimneyL=(-6, 0, -6), ChimneyR=(-6, 0, 8),
          rhand=hand((2.65, 3.30, .45), (.55, -.45, .70), (.9, .1, -.3), (.8, -.4, .5)), lhand=loose((-2.90, 3.90, -.50), (-.7, .2, -.6), (-1, -.8, .2)))
    c.key(.85, "in", hips=(0, -.90, .50), root=(8, -28, 0), waist=(10, -22, 0), neck=(-16, 48, 0), ChimneyL=ZERO, ChimneyR=ZERO, rhand=trail, lhand=loose((-1.90, 2.80, -.90), (.2, -.5, -.8), (-1, .2, 0)))
    c.layer(pump((.42, .70), 16))
    c.layer(shudder(.45, .86, 2.4, 14))
    # off: shoulder first, the hammer left behind
    c.key(.96, "snap", hips=(0, -.66, -.75), root=(18, -30, 0), waist=(22, -22, 0), neck=(-28, 46, 0), rfoot=foot(.15, 1.20, .0, -34, 40), lfoot=foot(-.1, -1.05, .55, 4, 0),
          rhand=hand((2.15, 2.45, 1.05), (.35, -.22, .91), (.93, 0, -.36), (.8, .1, .5)), lhand=loose((-1.35, 2.75, -.95), (.7, -.5, -.3), (-1, .2, -.2)))
    c.key(1.10, "lin", hips=(0, -.80, -.85), rfoot=foot(.2, .55, .5, -28, 30), lfoot=foot(-.1, -1.05, 0, 4, 0), waist=(26, -22, 0))
    c.key(1.25, "lin", hips=(0, -.72, -.70), rfoot=foot(.15, -.90, .10, -10, 0), lfoot=foot(-.2, .60, .35, 12, 20))
    # she cannot stop it: the hammer swings on past her and drags her round
    c.key(1.46, "snap", hips=(0, -.95, -.15), root=(4, 8, 0), waist=(12, 14, 0), neck=(-8, -8, 0), rfoot=foot(.25, -.60, 0, -14, 0), lfoot=foot(-.30, .65, 0, 20, 0),
          hammer="in", rhand=hand((2.20, 2.20, -.60), (.90, -.34, -.27), pole=(.9, -.2, .4)))
    c.key(1.70, "out", hips=(0, -1.0, .05), root=(8, 18, 0), waist=(18, 22, 0), neck=(2, -20, 0), rhand=hand((.60, 1.80, -1.75), (-.30, -.34, -.89)), lhand=loose((-2.30, 2.00, .10)))
    c.key(2.02, "inout", hips=(0, -.55, .05), root=(4, 6, 0), waist=(10, 6, 0), neck=(4, -4, 0), lhand=loose(), rfoot=foot(0, 0, .15), rhand=hand((1.80, 1.75, -.80), (.20, -.30, -.93)))
    c.home(c.length)
    c.marks.update(stroke1=.42, stroke2=.70, release=.85, hit1=1.10, recover=1.50)
    return c


def ring(m):
    c = Clip("attack_ring", 3.0)
    c.key(.26, "inout", hips=(.12, -.55, .15), root=(8, -32, 3), waist=(12, -20, 3), neck=(-6, 44, -3), lhand=two(.9, (-1, -.6, -.2)), hammer="drag",
          rhand=hand((1.95, 2.05, .80), (.42, -.28, .86), (.91, 0, -.41), (.8, .2, .2)), **wide(.08))
    # she drags it round on the floor, hips first, sparks under the head
    c.key(.56, "in", hips=(.0, -.66, -.05), root=(10, -10, 0), waist=(16, -6, 0), neck=(-12, 14, 0), hammer="lin",
          rhand=hand((2.10, 1.85, -.30), (.97, -.25, -.05), pole=(.9, -.1, .4)))
    c.key(.80, "lin", hips=(-.10, -.72, -.15), root=(12, 12, 0), waist=(18, 12, 0), neck=(-16, -18, 0), rhand=hand((1.20, 1.90, -1.55), (.34, -.34, -.88)))
    # and heaves it up in one pull
    c.key(1.00, "out", hips=(0, -.25, .15), root=(-6, 0, 0), waist=(-14, 0, 0), neck=(8, 0, 0), lhand=two(1.1, (-1, 0, -.2)), hammer="inout",
          rhand=hand((.45, 5.55, -.85), (.04, .90, .43), pole=(1, 0, -.2)))
    c.key(1.06, "in", hips=(0, -.55, .10), waist=(-12, 0, 0), rhand=hand((.45, 5.45, -1.05), (.04, .96, -.20), pole=(1, 0, -.2)))
    c.key(1.10, "lin", waist=(8, 0, 0), rhand=hand((.50, 4.10, -2.10), (.02, .30, -.95), pole=(1, .1, -.1)))
    c.key(1.15, "lin", hips=(0, -1.12, -.15), root=(20, 4, 0), waist=(28, 4, 0), neck=(-32, -6, 0), rhand=hand((.55, 1.95, -2.05), (0, -.34, -.94), (0, -.94, .34), (1, .2, .2)))
    c.key(1.30, "snap", hips=(0, -1.30, -.25), root=(23, 4, 0), waist=(36, 4, 0), neck=(-18, -6, 0))
    c.layer(shudder(1.15, 1.50, 2.6, 12))
    c.key(1.95, "inout", hips=(0, -1.22, -.20), waist=(32, 3, 0), neck=(-24, -6, 0))
    c.key(2.35, "inout", hips=(.05, -.60, .20), root=(6, -8, 0), waist=(12, -8, 0), neck=(-4, 8, 0), lhand=loose(), rhand=hand((1.55, 1.90, -1.10), (.22, -.32, -.92)), **wide(.08))
    c.home(c.length)
    c.marks.update(stroke1=.45, stroke2=.62, stroke3=.78, release=1.05, hit1=1.15, recover=1.50)
    return c


def coals(m):
    c = Clip("attack_coals", 2.6)
    low = hand((2.05, 2.00, -.85), (.35, -.30, -.89), (.93, 0, .36), (1, -.2, .5))
    c.key(.28, "inout", hips=(-.08, -.55, .05), root=(6, 16, -3), waist=(10, 22, -4), neck=(-2, -30, 3), Door=(0, -112, 0), rhand=low, **wide(),
          lhand=loose((-1.90, 2.20, .60), (0, -.7, .7), (-1, .2, -.2)))
    c.key(.52, "inout", hips=(-.12, -.76, .12), root=(10, 30, -6), waist=(14, 40, -8), neck=(-4, -52, 6), lhand=loose((-.95, 2.35, 1.55), (.5, -.2, .85), (-1, .3, -.2)))
    c.key(.74, "inout", hips=(-.08, -.82, .20), root=(10, 36, -6), waist=(12, 44, -8), neck=(-4, -60, 6), lhand=loose((-1.90, 1.70, 1.10), (-.3, -.7, .6), (-1, .3, .3)))
    c.key(.84, "in", hips=(.0, -.66, -.05), root=(6, 12, 0), waist=(4, 16, 0), neck=(-2, -22, 0), lhand=loose((-3.15, 5.10, .35), (-.7, .7, .1), (-1, -.3, .6)))
    c.key(.90, "lin", hips=(.08, -.50, -.28), root=(0, -12, 0), waist=(-4, -14, 0), neck=(0, 22, 0), lhand=loose((-2.90, 5.00, -.90), (-.6, .7, -.4), (-1, -.3, .4)))
    c.key(.96, "lin", hips=(.12, -.46, -.42), root=(6, -32, 0), waist=(8, -32, 0), neck=(-6, 52, 0), lhand=loose((-1.50, 5.00, -2.20), (.1, .35, -.93), (-1, -.3, .3)))
    c.key(1.18, "snap", hips=(.15, -.62, -.45), root=(14, -40, 0), waist=(20, -36, 0), neck=(-12, 62, 0), lhand=loose((-.30, 3.00, -2.45), (.6, -.4, -.7), (-1, -.4, .3)))
    c.key(1.55, "inout", hips=(.12, -.70, -.35), waist=(22, -32, 0))
    c.key(1.95, "inout", hips=(0, -.45, .05), root=(4, -6, 0), waist=(10, -6, 0), neck=(0, 8, 0), Door=(0, -20, 0), lhand=loose())
    c.layer(shudder(1.90, 2.08, 1.8, 10))
    c.home(c.length)
    c.marks.update(stroke1=.52, release=.85, hit1=.96, recover=1.35)
    return c


def vent(m):
    c = Clip("attack_vent", 3.4)
    hold = hand((1.75, 1.55, -1.95), (.30, -.30, -.91), (.95, 0, .32), (1, .4, .2))
    arm_ = loose((-1.85, .85, -1.70), (0, -1, -.5), (-1, .5, .2), True)
    c.key(.34, "inout", hips=(0, -.45, .25), root=(-4, 0, 0), waist=(-10, 0, 0), neck=(-8, 0, 0), ChimneyL=(0, 0, 3), ChimneyR=(0, 0, -3), hammer="drag", rhand=hand((2.25, 1.90, -.70), (.42, -.34, -.84)), **wide(.2))
    c.key(.82, "inout", hips=(0, -1.0, -.20), root=(24, 0, 0), waist=(32, 0, 0), neck=(-4, 0, 0), ChimneyL=(0, 0, 0), ChimneyR=(0, 0, 0), rhand=hold, lhand=arm_)
    c.key(1.02, "inout", hips=(0, -1.22, -.22), root=(28, 0, 0), waist=(38, 0, 0), neck=(6, 0, 0))
    c.layer(pump((.50, .74, .94), 16))
    c.layer(shudder(.55, 1.04, 3.6, 15))
    # the burst: the door bangs open, the stacks splay, she is thrown up off her knees
    c.key(1.10, "snap", hips=(0, -.78, -.05), root=(14, 0, 0), waist=(16, 0, 0), neck=(-18, 0, 0), Door=(0, -126, 0), ChimneyL=(4, 0, -11), ChimneyR=(4, 0, 12), Bellows=(0, 0, 14))
    c.key(1.40, "out", hips=(0, -1.15, -.25), root=(27, 0, 0), waist=(36, 0, 0), neck=(14, 0, 0), Door=(0, -112, 0), ChimneyL=(0, 0, -4), ChimneyR=(0, 0, 5), Bellows=(0, 0, 4))

    def heave(t, pose):
        k = bump(t, 1.4, 2.7) ** .3
        pose["waist"] = add(pose["waist"], (k * 3 * math.sin(2 * math.pi * 1.6 * t), 0, 0))
    c.layer(heave)
    c.key(2.60, "inout", waist=(34, 0, 0), neck=(18, 0, 0))
    c.key(3.00, "inout", hips=(0, -.55, .10), root=(8, 0, 0), waist=(10, 0, 0), neck=(-4, 0, 0), Door=(0, 0, 0), ChimneyL=ZERO, ChimneyR=ZERO, Bellows=ZERO, lhand=loose())
    c.home(c.length)
    c.marks.update(release=1.02, hit1=1.10, recover=1.45)
    return c


def idle(m):
    c = Clip("idle", 3.6)
    c.loop = True

    def breathe(t, pose):
        # in slowly, the pack sighs out fast
        u = (t / c.length * 1.0) % 1
        k = EASE["inout"](u / .62) if u < .62 else 1 - EASE["snap"]((u - .62) / .38)
        a = 2 * math.pi * u
        # her weight goes over to the left leg and comes back to the haft
        over = .5 - .5 * math.cos(a)
        pose["hips"] = add(pose["hips"], (-.22 * over, .18 * k - .10 * over, 0))
        pose["root"] = add(pose["root"], (0, 7 * math.sin(a), 6 * over))
        pose["waist"] = add(pose["waist"], (-9.0 * k, -5 * math.sin(a), -4 * over))
        # she looks for somebody: one side, holds, the other, holds
        look = math.tanh(3.2 * math.sin(a - 1.0))
        pose["neck"] = add(pose["neck"], (9 * k, 24 * look, -3 * look))
        pose["Bellows"] = add(pose["Bellows"], (0, 0, 24 * k))
        haft = dict(pose["rhand"])
        haft["grip"] = add(haft["grip"], (-.12 * over, 0, 0))
        pose["rhand"] = haft
        pose["ChimneyL"] = add(pose["ChimneyL"], (0, 0, -7 * bump(t / c.length, .62, .86)))
        pose["ChimneyR"] = add(pose["ChimneyR"], (0, 0, 8 * bump(t / c.length, .66, .94)))
        sw = math.sin(a - .8)
        pose["lhand"] = dict(blend=(loose((-2.22, 2.26 + .16 * k, -.10 + .45 * sw), (0, -1, .15 * sw)), loose(), 0))

    def thud(t, pose):
        # once a loop she picks the haft up and lets the head drop back
        if t < 1.75 or t > 2.6:
            return
        up = EASE["inout"]((t - 1.75) / .45) if t < 2.2 else max(1 - EASE["in3"]((t - 2.2) / .10), 0)
        down = bump(t, 2.28, 2.6)
        h = dict(pose["rhand"])
        h["grip"] = add(h["grip"], (.02 * up, .38 * up, 0))
        h["point"] = unit(add(h["point"], (0, .16 * up, 0)))
        pose["rhand"] = h
        pose["waist"] = add(pose["waist"], (-4 * up + 8 * down, -6 * up, 0))
        pose["neck"] = add(pose["neck"], (12 * down, 0, 0))
        pose["hips"] = add(pose["hips"], (0, -.14 * down, 0))
    c.key(c.length, "lin")
    # her weight lies on the right leg and the haft
    c.keys = [(t, {**p, "hips": (.10, -.10, 0), "root": (2, -3, 1.5), "waist": (6, -4, 2), "neck": (6, 6, 0)}, e, h) for t, p, e, h in c.keys]
    c.layer(breathe)
    c.layer(thud)
    return c


def stepping(c, stride, duty, lift, hips_y, sway, lean, chest):
    """Feet that stay where they are put while the body passes over them."""
    reach = stride * duty

    def place(u):
        if u < duty:
            return -reach / 2 + reach * (u / duty), 0.0, 0.0
        s = (u - duty) / (1 - duty)
        return reach / 2 - reach * EASE["inout"](s), lift * math.sin(math.pi * min(s, 1)) ** .9, 22 * math.sin(math.pi * s)

    def f(t, pose):
        u = t / c.length
        for key, phase, side in (("rfoot", 0.0, 1), ("lfoot", .5, -1)):
            z, up, heel = place((u + phase) % 1)
            pose[key] = foot(.06 * side, z, up, -8 * side, heel)
        beat = math.cos(4 * math.pi * (u - .06))
        shift = math.sin(2 * math.pi * (u + .06))
        # heavy: she drops onto each foot and hauls herself up over it
        pose["hips"] = (sway * shift, hips_y - .11 * max(beat, 0) ** 2 + .05 * max(-beat, 0), 0)
        pose["root"] = (lean, 10 * math.cos(2 * math.pi * u), -7 * shift)
        pose["waist"] = (chest + 7 * max(math.cos(4 * math.pi * (u - .12)), 0), -13 * math.cos(2 * math.pi * u), -3 * shift)
        pose["neck"] = (-lean - chest * .6 - 4 * max(math.cos(4 * math.pi * (u - .2)), 0), 3 * math.cos(2 * math.pi * u), 3 * shift)
        for k, ph in (("ChimneyL", 0), ("ChimneyR", .08)):
            pose[k] = (0, 0, 2.4 * max(math.cos(4 * math.pi * (u - .12 - ph)), 0) * (1 if k == "ChimneyR" else -1))
        pose["Bellows"] = (0, 0, 7 * max(beat, 0))
    c.layer(f)
    c.stride = stride


def walk(m, name="walk", length=.90, stride=2.30, duty=.62, lift=.50, hips_y=-.38, lean=9, chest=8):
    c = Clip(name, length)
    c.loop = True
    c.key(length, "lin")
    drag = hand((2.12, 1.95, .15), (.40, -.38, .83), (.95, 0, -.32), (.8, -.2, .5))
    c.keys = [(t, {**p, "rhand": drag, "lhand": loose((-2.20, 2.25, .10))}, e, h) for t, p, e, h in c.keys]
    stepping(c, stride, duty, lift, hips_y, .17, lean, chest)

    def trail(t, pose):
        u = t / c.length
        # it catches on the ground and jerks after her, a little behind each step
        tug = math.cos(4 * math.pi * (u - .2))
        h = dict(pose["rhand"])
        h["grip"] = add(h["grip"], (0, .05 * tug, -.10 * tug))
        h["point"] = unit(add(h["point"], (.03 * math.sin(2 * math.pi * u), .03 * max(tug, 0), 0)))
        pose["rhand"] = h
        sw = math.sin(2 * math.pi * (u + .1))
        pose["lhand"] = dict(blend=(loose((-2.22, 2.28, .05 + .55 * sw), (0, -1, .2 * sw)), loose(), 0))
    c.layer(trail)

    def roll_(t, pose):
        u = t / c.length
        a = 2 * math.pi * u
        land = max(math.cos(2 * a - 2 * math.pi * .12), 0) ** 2
        pose["hips"] = add(pose["hips"], (.08 * math.sin(a + .4), -.12 * land + .06, 0))
        pose["root"] = add(pose["root"], (1.5 * land, 0, -2 * math.sin(a + .4)))
        pose["waist"] = add(pose["waist"], (2 * land, -2 * math.cos(a - .5), 0))
        # the eyes stay on whoever she is after
        pose["neck"] = add(pose["neck"], (-7 * land, 3 * math.cos(a - .5), 0))
        pose["Bellows"] = add(pose["Bellows"], (0, 0, 12 * land))
        h = dict(pose["rhand"])
        tug = math.cos(2 * a - 2 * math.pi * .42)
        h["grip"] = add(h["grip"], (.08 * math.sin(a + .4), .05 * max(tug, 0) - .14 * land, -.04 * tug))
        pose["rhand"] = h
        sw = math.sin(a + .15)
        pose["lhand"] = dict(blend=(loose((-2.30, 2.30 + .16 * abs(sw), .08 + 1.0 * sw), (0, -1, .42 * sw)), loose(), 0))
    c.layer(roll_)
    return c


def turn_clip(m):
    """A turn on the spot: she steps round, the head of the hammer stays behind and is dragged."""
    c = Clip("turn", 1.1)
    c.key(.20, "inout", hips=(.10, -.34, 0), waist=(8, 12, 0), neck=(0, 30, 0))
    c.key(.38, "inout", lfoot=foot(-.1, -.35, .35, 30), waist=(10, 18, 0), hips=(.18, -.28, 0), hammer="drag", rhand=hand((2.30, 1.85, .05), (.55, -.34, -.76)))
    c.key(.56, "in", lfoot=foot(-.15, -.45, 0, 38), hips=(-.05, -.48, -.1), root=(4, 14, 0), neck=(0, 8, 0))
    c.key(.76, "inout", rfoot=foot(.05, -.20, .32, 12), hips=(-.14, -.30, 0), waist=(8, -10, 0), hammer="drag", rhand=hand((2.30, 1.90, -.10), (.60, -.34, -.72)))
    c.key(.90, "in", rfoot=foot(0, 0, 0, 0), hips=(0, -.40, 0), root=(3, 4, 0), waist=(10, -6, 0))
    c.key(1.00, "inout", lfoot=foot(-.06, -.2, .2, 14), hips=(.05, -.26, 0))
    c.home(1.1)
    return c


def notice(m):
    """She has seen somebody: the head first, then the back, then the hammer is dragged up off the floor."""
    start = dict(hips=(.10, -.10, 0), root=(2, -3, 1.5), waist=(6, -4, 2), neck=(6, 6, 0))
    c = Clip("up", 1.7, start)
    c.key(.24, "inout", neck=(-4, -26, -4))
    c.key(.55, "inout", waist=(-4, -10, 0), neck=(-6, -8, 0), hips=(0, -.06, 0), root=ZERO)
    c.key(.86, "inout", hips=(0, -.45, .20), root=(6, -12, 0), waist=(12, -12, 0), neck=(-6, 14, 0), lhand=two(1.0, (-1, -.8, -.2)), hammer="drag", **wide(-.1),
          rhand=hand((1.60, 2.00, -1.00), (.34, -.40, -.85)))
    c.key(1.12, "out", hips=(0, -.20, 0), root=(-3, 0, 0), waist=(-8, 6, 0), neck=(4, -4, 0), rhand=hand((1.20, 3.35, -1.30), (.30, .10, -.95), pole=(1, -.4, .2)))
    c.key(1.30, "in", hips=(0, -.50, -.05), waist=(8, 4, 0), rhand=hand((1.50, 2.30, -1.20), (.36, -.34, -.87), pole=(1, -.3, .3)))
    c.layer(pump((.62,), 18))
    c.layer(shudder(1.30, 1.50, 1.6, 11))
    c.home(1.7)
    c.marks.update(stroke1=.62)
    return c


def flinch(m):
    c = Clip("hit_light_front", .35)
    c.key(.05, "snap", hips=(0, -.10, .14), root=(-3, 3, -2), waist=(-10, 5, -4), neck=(-14, 8, -5), Bellows=(0, 0, 10), ChimneyL=(3, 0, -4), ChimneyR=(3, 0, 5))
    c.key(.14, "inout", waist=(-4, 2, -1), neck=(-5, 3, -2))
    c.key(.24, "inout", hips=(0, -.12, 0), root=ZERO, waist=(6, -1, 1), neck=(5, -2, 1), Bellows=ZERO, ChimneyL=ZERO, ChimneyR=ZERO)
    c.home(.35)
    return c


def overheated(m):
    """The opening: knees gone, chest thrown open, head lolling, the arms no use to her and the pack boiling over."""
    c = Clip("overheated", 2.4)
    c.loop = True
    base = dict(hips=(0, -.88, .10), root=(-4, -3, 0), waist=(-22, -3, 2), neck=(-40, 4, 6), Door=(0, -38, 0), ChimneyL=(0, 0, -9), ChimneyR=(0, 0, 11),
                rhand=hand((2.55, 1.80, -.45), (.40, -.40, -.83), (.9, 0, .4), (.8, -.2, .5)), lhand=loose((-2.95, 2.25, .20), (-.35, -.94, 0)),
                rfoot=foot(.45, .45, yaw=-18), lfoot=foot(-.50, -.50, yaw=-16))
    c.keys = [(0.0, {**STANCE, **base}, "lin", "lin"), (c.length, {**STANCE, **base}, "lin", "lin")]

    def boil(t, pose):
        a = 2 * math.pi * t / c.length
        # two heaves a loop, big enough to be seen across the arena
        gasp = math.sin(2 * a)
        sway, late = math.sin(a), math.sin(a - .7)
        # once a loop a knee nearly goes and she only just catches it
        give = bump(t, 1.30, 2.10)
        pose["hips"] = add(pose["hips"], (.30 * sway, .12 * gasp - .30 * give, .16 * math.cos(a)))
        pose["root"] = add(pose["root"], (3 * gasp, 6 * late, -7 * sway - 8 * give))
        pose["waist"] = add(pose["waist"], (-11 * gasp + 24 * give, 6 * late, -10 * late))
        pose["neck"] = add(pose["neck"], (-10 * gasp + 34 * bump(t, 1.40, 2.25), 16 * math.sin(a - 1.4), 24 * math.sin(a - 1.1)))
        pose["Bellows"] = (0, 0, 20 * gasp)
        # the haft goes where the body goes, or the arm folds shut under her and the elbow flips over
        h = dict(pose["rhand"])
        h["grip"] = add(h["grip"], (.34 * sway - .15 * give, .10 * gasp - .20 * give, .14 * math.cos(a) - .10 * gasp))
        pose["rhand"] = h
        pose["rfoot"] = dict(pose["rfoot"], pole=(0, 1, -.5))
        r = math.sin(24 * a)
        pose["ChimneyL"] = add(pose["ChimneyL"], (1.8 * r, 0, 1.5 * math.cos(23 * a) - 5 * gasp))
        pose["ChimneyR"] = add(pose["ChimneyR"], (1.5 * math.cos(26 * a), 0, 1.8 * r + 6 * gasp))
        swing_ = math.sin(a - 1.5)
        pose["lhand"] = dict(blend=(loose((-2.95 + .40 * swing_, 2.25 + .2 * abs(swing_), .20 + .50 * math.cos(a - 1.5)), (-.35 + .25 * swing_, -.94, .2 * swing_)), loose(), 0))
    c.layer(boil)
    return c


# one knee on the floor, the left one, the hammer planted and leaned on
KNEEL = dict(hips=(-.12, -1.16, .10), root=(6, 8, 9), waist=(20, 4, 2), neck=(24, -8, 6), rfoot=foot(.30, -.45, 0, -18),
             lfoot=dict(knee=(-.95, .45, -.45), ankle=(-.95, 1.76, .78), foot=(58, 0, 0)),
             rhand=hand((1.55, 2.75, -1.55), (.20, -.80, -.56), pole=(1, -.2, .4)), lhand=loose((-2.05, 1.05, -.90), (0, -1, -.4), (-1, .5, .4), True))


def kneel(m):
    c = Clip("kneel", 5.0)
    c.key(.12, "snap", hips=(0, -.30, .30), root=(-6, 0, 0), waist=(-14, 6, -6), neck=(-18, 8, -8))
    c.key(.42, "in", **KNEEL)
    c.key(.60, "out", hips=(-.12, -1.24, .10), waist=(27, 4, 5), neck=(32, -6, 5))
    c.key(.95, "inout", hips=KNEEL["hips"], waist=KNEEL["waist"], neck=KNEEL["neck"])

    def breathe(t, pose):
        if t < .95:
            return
        k = min((t - .95) * 2, 1)
        a = 2 * math.pi * (t - .95) / 1.45
        pose["waist"] = add(pose["waist"], (-7 * k * math.sin(a), 0, 0))
        pose["hips"] = add(pose["hips"], (0, .07 * k * math.sin(a), 0))
        pose["neck"] = add(pose["neck"], (-9 * k * math.sin(a - .7), 3 * k * math.sin(a / 2), 0))
        pose["Bellows"] = (0, 0, 10 * k * math.sin(a))
    c.layer(breathe)
    c.key(5.0, "lin")
    c.marks.update(down=.42)
    return c


def rise(m):
    c = Clip("rise", 1.2, KNEEL)
    c.key(.34, "inout", hips=(0, -1.10, -.20), root=(14, 0, 0), waist=(30, 0, 0), neck=(4, 0, 0))
    c.key(.66, "inout", hips=(0, -.70, -.15), root=(10, -6, 0), waist=(20, -8, 0), neck=(-6, 6, 0), lfoot=foot(-.2, -.25, .25, 12),
          rhand=hand((1.75, 2.30, -1.35), (.24, -.55, -.80), pole=(1, -.2, .4)), lhand=loose())
    c.key(.92, "inout", hips=(0, -.35, .08), root=(-3, 0, 0), waist=(-6, 2, 0), neck=(4, 0, 0), lfoot=foot(), rfoot=foot(), rhand=hand((2.25, 1.90, -.45), (.42, -.34, -.84)))
    c.home(1.2)
    return c


def pinned(m):
    c = Clip("pinned", 1.0, KNEEL)
    c.loop = True
    c.key(1.0, "lin")
    up = dict(hips=(0, -1.00, .22), root=(-6, 4, 0), waist=(-12, -6, 3), neck=(-24, 10, 8), lhand=loose((-2.45, 2.90, -.55), (-.5, .2, -.84), (-1, -.4, .3)),
              rhand=hand((1.80, 2.55, -1.30), (.28, -.75, -.60), pole=(1, -.2, .4)))
    c.keys = [(t, {**p, **up}, e, h) for t, p, e, h in c.keys]

    def fight(t, pose):
        a = 2 * math.pi * t
        pose["waist"] = add(pose["waist"], (2.5 * math.sin(a), 3 * math.sin(2 * a), 2 * math.sin(7 * a)))
        pose["neck"] = add(pose["neck"], (4 * math.sin(a + .6), 7 * math.sin(2 * a), 0))
        pose["ChimneyL"] = (1.5 * math.sin(9 * a), 0, -3)
        pose["ChimneyR"] = (1.5 * math.cos(8 * a), 0, 4)
    c.layer(fight)
    return c


def death(m):
    """She gets the hammer in front of her, sinks over it and the fire goes out."""
    c = Clip("death", 3.6)
    c.key(.10, "snap", hips=(0, -.16, .30), root=(-8, 4, 0), waist=(-18, 8, -4), neck=(-26, 10, -8), Door=(0, -112, 0), ChimneyL=(3, 0, -7), ChimneyR=(3, 0, 8))
    c.key(.55, "inout", hips=(.1, -.55, .15), root=(4, -8, 0), waist=(12, -10, 4), neck=(14, 8, 8), lfoot=foot(-.2, .45, 0, 8), lhand=loose((-2.2, 1.9, -.4)),
          hammer="drag", rhand=hand((1.60, 2.40, -1.35), (.26, -.45, -.85)))
    # one push of the bellows to stay up, and it is not enough
    c.key(1.05, "inout", hips=(0, -.30, .10), root=(-4, 0, 0), waist=(-8, 0, -3), neck=(-10, -6, 0), rhand=hand((1.10, 3.90, -1.75), (-.10, -.93, -.34), pole=(1, -.3, .3)), lhand=two(-.55, (-1, -.5, .2)))
    c.key(1.50, "in", hips=(0, -1.45, .35), root=(0, 0, 3), waist=(12, 0, -6), neck=(8, -6, -6), rfoot=dict(knee=(1.00, .50, -1.00), ankle=(1.00, 1.60, .34), foot=(58, 0, 0)),
          lfoot=dict(knee=(-1.00, .50, -1.00), ankle=(-1.00, 1.60, .34), foot=(58, 0, 0)), rhand=hand((.55, 3.10, -1.60), (0, -.90, -.44), (1, 0, 0), (1, -.5, .2)))
    c.key(1.70, "out", hips=(0, -1.38, .36), waist=(9, 0, -6))
    # and over to her left: the haft leans, the arm drops open, the head goes last
    c.key(2.20, "inout", root=(10, 0, 12), lhand=loose((-2.95, 3.00, -.40), (-.55, -.83, -.2)))
    c.key(2.60, "in", hips=(-.25, -1.42, .10), root=(18, 0, 22), waist=(50, -6, -24), neck=(42, -12, -16), ChimneyL=(6, 0, -9), ChimneyR=(14, 0, 14), Door=(0, -122, 0),
          rhand=hand((.30, 2.55, -2.25), (-.20, -.86, -.46), (1, 0, 0), (1, .3, 0)), lhand=loose((-3.10, .55, -.70), (-.7, -.5, -.6), world=True))
    c.key(2.85, "out", waist=(46, -6, -22), neck=(46, -13, -17))
    c.key(3.60, "inout", waist=(50, -7, -24), neck=(50, -14, -18), hips=(-.27, -1.44, .10), root=(19, 0, 23))
    c.layer(pump((.85,), 20))
    c.layer(shudder(.1, .9, 3.0, 13))
    c.marks.update(out=2.60)
    return c


def change(m):
    """Into the second half: she jams the hammer head into her own fire and drags it out hot."""
    c = Clip("roar", 3.0)
    c.key(.30, "inout", hips=(.12, -.50, .10), root=(4, -16, 0), waist=(6, -18, 0), neck=(0, 30, 0), Door=(0, -118, 0), hammer="drag",
          rhand=hand((2.20, 2.10, .30), (.55, -.20, .81)), **wide())
    c.key(.66, "inout", hips=(.05, -.62, -.15), root=(10, -30, 0), waist=(12, -30, -4), neck=(-4, 52, 0), rhand=hand((2.45, 3.00, .55), (.10, .05, .99), pole=(1, -.6, .2)))
    hint = (2.60, 3.40, -.30)
    body = {**c.keys[-1][1], "hips": (0, -.78, -.12), "root": (12, -34, 0), "waist": (15, -34, -5), "neck": (-2, 56, 0)}
    body = mix(body, body, 0, 0)
    into = m.grate(body, hint)
    c.key(.86, "in3", hips=(0, -.78, -.12), root=(12, -34, 0), waist=(15, -34, -5), neck=(-2, 56, 0), rhand=into)
    c.layer(shudder(.90, 1.75, 4.2, 16))
    c.layer(pump((1.05, 1.32, 1.56), 20))
    c.key(1.60, "inout", waist=(20, -34, -5), neck=(8, 50, 0))
    # out, white of heat, and round over her head
    c.key(1.74, "snap", hips=(0, -.50, .05), root=(0, -20, 0), waist=(-6, -20, 0), neck=(4, 30, 0), Door=(0, -40, 0), rhand=hand((2.35, 3.40, .25), (.70, .55, .45), pole=(1, -.6, .2)))
    c.key(2.02, "inout", hips=(0, -.20, .15), root=(-6, 0, 0), waist=(-14, 0, 0), neck=(-18, 0, 0), Door=(0, 0, 0), lhand=two(1.1, (-1, 0, -.2)), rhand=TOP)
    c.key(2.14, "in", hips=(0, -.50, .20), rhand=hand((.40, 5.40, -1.20), (.04, .90, -.43), pole=(1, 0, -.2)))
    c.key(2.22, "lin", hips=(0, -1.00, -.35), root=(18, 0, 0), waist=(26, 0, 0), neck=(-24, 0, 0), rhand=hand((.55, 1.95, -2.05), (0, -.34, -.94), (0, -.94, .34), (1, .2, .2)))
    c.key(2.38, "snap", hips=(0, -1.12, -.42), waist=(32, 0, 0), neck=(-12, 0, 0))
    c.layer(shudder(2.22, 2.55, 2.0, 12))
    c.key(2.72, "inout", hips=(0, -.45, 0), root=(3, -4, 0), waist=(8, -4, 0), neck=(-4, 4, 0), lhand=loose(), rhand=hand((1.90, 1.80, -.80), (.30, -.30, -.90)))
    c.home(3.0)
    c.marks.update(stroke1=.86, heat=1.74)
    return c


def clips(m):
    return [idle(m), walk(m), walk(m, "run", .57, 3.00, .50, .50, -.42, 15, 10), turn_clip(m), notice(m), anvil(m), beats(m), rush(m), ring(m), coals(m), vent(m),
            anvil(m, "attack_anvil2", True), beats(m, True), flinch(m), overheated(m), kneel(m), rise(m), pinned(m), death(m), change(m)]


# ---------------------------------------------------------------- measurements

def head_path(m, frames):
    return [m.hammer_head(f) for f in frames]


def speeds(path):
    return [R.size(R.sub(b, a)) * FPS * SIZE for a, b in zip(path, path[1:])]


def slide(m, clip, frames):
    """The most a foot that stands moves, studs. A walk is measured against the ground going by."""
    worst = 0.0
    for key, side in (("rfoot", "Right"), ("lfoot", "Left")):
        part = m.rig.child[side + "Ankle"]
        ankle = m.rig.pivot[side + "Ankle"]
        ball = (ankle[0], 0, ankle[2] - .42)
        anchor, before = None, None
        for i, f in enumerate(frames):
            spec = clip.at(i / FPS)[key]
            still = "knee" not in spec and "blend" not in spec and spec["lift"] < (1e-6 if clip.loop else .012)
            where = m.rig.parts(f)[part].point(ball)
            if clip.loop and hasattr(clip, "stride"):
                where = R.add(where, (0, 0, -clip.stride * i / FPS / clip.length))
            same = before is not None and (hasattr(clip, "stride") or all(abs(spec.get(n, 0) - before.get(n, 0)) < .012 for n in ("x", "z", "yaw")))
            if not still or not same:
                anchor = None
            if still:
                if anchor is None:
                    anchor = where
                worst = max(worst, math.hypot(where[0] - anchor[0], where[2] - anchor[2]) * SIZE)
            before = spec if still else None
    return worst


def reach_arc(m, clip, frames):
    """Of the hammer head while it strikes: how far out from her middle, over how many degrees."""
    path = head_path(m, frames)
    out = {}
    for n in ("hit1", "hit2", "hit3"):
        if n not in clip.marks:
            continue
        a, b = max(int((clip.marks[n] - .12) * FPS), 0), min(int((clip.marks[n] + .14) * FPS), len(path) - 1)
        far = max(math.hypot(p[0], p[2]) for p in path[a:b]) + .9
        turns, last = 0.0, None
        for p in path[a:b]:
            ang = math.degrees(math.atan2(p[0], -p[2]))
            if last is not None:
                turns += (ang - last + 180) % 360 - 180
            last = ang
        out[n] = (far * SIZE, abs(turns), path[int(clip.marks[n] * FPS)][1] * SIZE)
    return out


def check(m, clip, frames):
    path = head_path(m, frames)
    v = speeds(path)
    peak = max(v) if v else 0
    low = {}
    for i, f in enumerate(frames):
        parts = m.rig.parts(f)
        for p, qs in m.rig.points.items():
            if p in parts:
                y = min(parts[p].point(q)[1] for q in qs)
                if y < low.get(p, (-.10,))[0]:
                    low[p] = (y, i / FPS)
    miss = (0, 0)
    for i, f in enumerate(frames):
        pose = clip.at(i / FPS)
        got = m.rig.parts(f)["Hammer"].point(m.grip)
        d = R.size(R.sub(got, pose["rhand"]["grip"]))
        miss = max(miss, (d, i / FPS))
    print(f"{clip.name:16s} {clip.length:.2f} s  hammer head peak {peak:5.1f} st/s at {v.index(peak) / FPS if v else 0:.2f}  slide {slide(m, clip, frames):.2f} st  "
          + " ".join(f"{k}={t:.2f}" for k, t in sorted(clip.marks.items(), key=lambda kv: kv[1])))
    for n, (far, arc, h) in reach_arc(m, clip, frames).items():
        a = int(clip.marks[n] * FPS)
        print(f"    {n}: reach {far:.1f} st, arc {arc:.0f} deg, head {h:.1f} st up, {max(v[max(a - 6, 0):a + 2]):.0f} st/s")
    for p, (y, t) in sorted(low.items()):
        print(f"    !! {p} {y:.2f} under at {t:.2f}")
    if miss[0] > .2:
        print(f"    !! the right hand misses the grip by {miss[0]:.2f} at {miss[1]:.2f}")


def stored(clip, frames):
    marks = {n: int(round(t * FPS)) for n, t in clip.marks.items()}
    if hasattr(clip, "stride"):
        marks["stride"] = round(clip.stride * SIZE, 3)
    return S.store(clip.name, frames, marks)


def main(args):
    m = Rig()
    only = args[args.index("--only") + 1].split(",") if "--only" in args else None
    raws, film = {}, {}
    for clip in clips(m):
        if only and clip.name not in only:
            continue
        frames = bake(m, clip)
        check(m, clip, frames)
        raws[clip.name] = stored(clip, frames)
        if "--film" in args:
            # twelve frames as the game replays them; a strike keeps its contact frames
            last = int(round(clip.length * FPS))
            take = [round(i * last / 12) for i in range(12)] if clip.loop else [round(i * last / 11) for i in range(12)]
            for n, t in clip.marks.items():
                if n.startswith("hit") and clip.name.startswith("attack"):
                    f = int(round(t * FPS))
                    take[min(range(12), key=lambda i: abs(take[i] - f))] = f
            shots = []
            for f in take:
                turns, _ = S.replay(raws[clip.name], f, m.rig.skeleton.names)
                parts = m.rig.parts(turns)
                shots.append(dict(t=f / FPS, parts={p: [cf.x, cf.y, cf.z, cf.p] for p, cf in parts.items()}))
            film[clip.name] = shots
    if film:
        os.makedirs(os.path.join(OUT, "hesta"), exist_ok=True)
        with open(os.path.join(OUT, "hesta", "frames.json"), "w") as f:
            json.dump(film, f)
    if "--check" in args or only:
        return
    texts = S.files("hesta", raws)
    for name, text in texts.items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
    print(f"hesta: {len(raws)} clips, " + ", ".join(f"{n} {len(t)}" for n, t in texts.items()) + " characters")


if __name__ == "__main__":
    main(sys.argv[1:])
