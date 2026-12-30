"""The new Thorn Golem moves like a piece of the city wall: it winds up slowly where everybody can see it, then the
whole weight arrives at once. Attack names, lengths and marks are those of the old golem, so the fight table stays right.

    python3 art/mobs/clips_thorn_golem_new.py                 src/shared/Data/MobClips/thorn_golem_new*.luau
    python3 art/mobs/clips_thorn_golem_new.py --check         only the measurements
    python3 art/mobs/clips_thorn_golem_new.py --film [clip]   strips in art/out/review/creatures

Poses are in skeleton space: +x its right, +y up, -z forward, the floor at 0. Angles (pitch forward, yaw left, roll
left)."""
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pose_biped as PB  # noqa: E402
import skeleton as S  # noqa: E402
from skeleton import C, CF  # noqa: E402

R = PB.R
KIND = "thorn_golem_new"
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CLIPS = os.path.join(ROOT, "src", "shared", "Data", "MobClips")
OUT = os.path.join(ROOT, "art", "out", "creatures", KIND)
REVIEW = os.path.join(ROOT, "art", "out", "review", "creatures")
LOOPS = ("idle", "walk", "run", "sleep", "pinned", "phase2", "phase3")
UNDER = (0, -30, 0)

with open(os.path.join(OUT, KIND + ".rig.json")) as f:
    CARD = json.load(f)
with open(os.path.join(HERE, "work", KIND + ".points.json")) as f:
    POINTS = json.load(f)
RIG = PB.Biped([(j["name"], j["parent"], j["child"], j["pivot"]) for j in CARD["joints"]], POINTS, hang=("Ring",))
SK = RIG.skeleton
CHILD = RIG.child

# ---------------------------------------------------------------- poses

STAND = dict(
    hips=(0, -.3, 0), root=(0, 0, 0), waist=(7, 0, 0), neck=(2, 0, 0),
    rw=(7.2, 4.3, -1.3), ra=(.06, -1, -.12), rp=(.75, -.3, .6),
    lw=(-6.2, 4.8, -1.0), la=(-.08, -1, -.1), lp=(-.75, -.3, .6),
    rf=(.25, 0, 0, -6), lf=(-.25, 0, 0, 6), heel=(0, 0), shake=(0, 0, 0),
)


def P(**kw):
    return {k: tuple(v) for k, v in kw.items()}


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


EASE = {"linear": lambda t: t, "in": lambda t: t ** 2.6, "out": lambda t: 1 - (1 - t) ** 2.4, "inout": smooth,
        "stone": lambda t: t ** 2.6 * (1.9 - .9 * t), "fall": lambda t: t * t,
        "settle": lambda t: 1 + 2.0 * (t - 1) ** 3 + 1.0 * (t - 1) ** 2}


class Clip:
    def __init__(self, name, seconds, base=None, own=False, fn=None):
        self.name, self.length, self.fn = name, round(seconds * 60), fn
        self.keys, self.marks, self.shakes, self.moves = {}, {}, [], []
        self.loop = name in LOOPS
        if own:
            self.marks["own"] = 0
        self.k(0, "linear", **{**STAND, **(base or {})})

    def k(self, t, ease="inout", **channels):
        f = round(t * 60)
        for n, v in channels.items():
            keys = self.keys.setdefault(n, [])
            keys[:] = [key for key in keys if key[0] != f]
            keys.append((f, ease, tuple(v)))
            keys.sort(key=lambda key: key[0])
        return self

    def to(self, t, pose=None, ease="inout"):
        return self.k(t, ease, **{**STAND, **(pose or {})})

    def hold(self, t, *names):
        for n in names or list(self.keys):
            self.k(t, "linear", **{n: self.value(n, round(t * 60))})
        return self

    def mark(self, name, t):
        self.marks[name] = round(t * 60)
        return self

    def thud(self, t, size=.22):
        self.shakes.append((t, size))
        return self

    def value(self, name, f):
        keys = self.keys[name]
        if f <= keys[0][0]:
            return keys[0][2]
        for a, b in zip(keys, keys[1:]):
            if f <= b[0]:
                t = EASE[b[1]]((f - a[0]) / max(b[0] - a[0], 1))
                return tuple(x + (y - x) * t for x, y in zip(a[2], b[2]))
        return keys[-1][2]

    def at(self, f):
        p = {n: self.value(n, f) for n in self.keys}
        if self.fn:
            p.update(self.fn(f / max(self.length, 1), p))
        for when, size in self.shakes:
            d = f / 60 - when
            if 0 <= d < .8:
                z = -size * math.exp(-d * 8) * math.cos(d * 36)
                p["shake"] = (p["shake"][0], p["shake"][1] + z, p["shake"][2])
        return p


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def solve(p):
    """One pose as joint turns. A fist or a trunk of briar that would go into the floor lifts its wrist."""
    rw, lw = p["rw"], p["lw"]
    for _ in range(5):
        pose = dict(hips=add(p["hips"], p["shake"]), root=p["root"], waist=p["waist"], neck=p["neck"],
                    rhand=dict(wrist=rw, along=R.unit(p["ra"]), pole=p["rp"]), lhand=dict(wrist=lw, along=R.unit(p["la"]), pole=p["lp"]))
        for key, foot, heel in (("rfoot", p["rf"], p["heel"][0]), ("lfoot", p["lf"], p["heel"][1])):
            pose[key] = dict(x=foot[0], z=foot[1], lift=foot[2], yaw=foot[3], heel=heel)
        if "rknee" in p and p["rknee"][3] > .5:
            pose["rfoot"] = dict(knee=p["rknee"][:3], ankle=p["rankle"], yaw=0)
        turns = RIG.solve(pose)
        low_r = RIG.lowest(turns, ["RightHand", "RightLowerArm"])
        low_l = RIG.lowest(turns, ["LeftHand", "LeftLowerArm"])
        if low_r > -.06 and low_l > -.06:
            break
        rw = add(rw, (0, max(0, -low_r), 0))
        lw = add(lw, (0, max(0, -low_l), 0))
    return turns


# ---------------------------------------------------------------- parts that come loose

def centre(part):
    pts = POINTS[part]
    return tuple(sum(q[i] for q in pts) / len(pts) for i in range(3))


def shift(v):
    return CF(v)


def turned(axis, degrees):
    return S.about(R.unit(axis), math.radians(degrees))


def lay_down(part, spot, spin):
    """Where the part lies: its middle over spot (x, z), turned by spin, resting on the floor."""
    c = centre(part)
    low = min(spin.point(R.sub(q, c))[1] for q in POINTS[part])
    return shift((spot[0], -low - .03, spot[1])) * spin * shift(R.mul(c, -1))


def between(a, b, part, x, rise):
    """From one placing of a part to another, its middle falling."""
    c = centre(part)
    pa, pb = a.point(c), b.point(c)
    q = R.slerp(a.rot().quat(), b.rot().quat(), smooth(x))
    rot = R.from_quat(q)
    pos = (pa[0] + (pb[0] - pa[0]) * x, pa[1] + (pb[1] - pa[1]) * x * x + rise * math.sin(math.pi * x), pa[2] + (pb[2] - pa[2]) * x)
    return shift(pos) * rot * shift(R.mul(c, -1))


def rejoint(turns, worlds):
    """Joint turns that put the given parts where worlds says; all others keep their own turn."""
    out = dict(turns)
    pose = {"HumanoidRootPart": CF()}
    for name, parent, child, pivot in SK.joints:
        base = pose[parent] * shift(pivot)
        if child in worlds:
            out[name] = base.inv() * worlds[child] * shift(pivot)
            pose[child] = worlds[child]
        else:
            t = out.get(name)
            pose[child] = (base * t if t else base) * shift(R.mul(pivot, -1))
    return out


def move(turns, joint, by):
    t = turns.get(joint, CF())
    turns[joint] = t.at(R.add(t.p, by))


SLAB_ON_FLOOR = lay_down("Slab", (.6, -6.6), turned((1, 0, .15), -86))


def slab_gone(turns):
    move(turns, "Slab", UNDER)


def slab_falls(f, turns, start=1.12, land=1.62, sink=2.05, gone=2.55):
    t = f / 60
    if t < start:
        # it splits from the wall first: a shudder and a gap
        x = smooth((t - .75) / .35)
        move(turns, "Slab", (.07 * x * math.sin(t * 70), -.12 * x, -.3 * x))
        return turns
    if t >= gone:
        slab_gone(turns)
        return turns
    body = SK.pose(turns)
    first = body["Slab"] * shift((0, -.12, -.3))
    x = clamp((t - start) / (land - start))
    world = between(first, SLAB_ON_FLOOR, "Slab", x, .0)
    if t > land:
        bounce = .5 * math.sin(math.pi * clamp((t - land) / .2))
        world = shift((0, bounce - 3.0 * smooth((t - sink) / (gone - sink)), 0)) * SLAB_ON_FLOOR
    return rejoint(turns, {"Slab": world})


# each part: where it ends up (x, z), about which axis and how far it turns, and when it lets go
RUBBLE = {
    "Head": ((.8, -5.6), (1, 0, .4), 115, 1.45), "Slab": None,
    "RightUpperArm": ((7.2, -.8), (.2, 0, 1), -95, 1.38), "RightLowerArm": ((8.6, -4.4), (1, 0, .5), 80, 1.55),
    "RightHand": ((6.0, -7.2), (.6, 0, -.4), 55, 1.42), "Ring": ((3.6, -8.6), (1, 0, 0), 90, 1.66),
    "LeftUpperArm": ((-6.8, .8), (.1, 0, 1), 100, 1.42), "LeftLowerArm": ((-8.0, -3.6), (1, 0, -.6), 85, 1.58),
    "LeftHand": ((-5.6, -7.0), (.5, 0, .7), 60, 1.44), "UpperTorso": ((.2, -1.6), (1, 0, .12), 72, 1.75),
    "Heart": ((-.4, -4.4), (0, 1, .3), 40, 1.95), "LowerTorso": ((0, 1.4), (1, 0, -.2), -24, 2.0),
    "RightUpperLeg": ((3.6, .6), (0, 0, 1), -70, 2.05), "LeftUpperLeg": ((-3.4, 1.0), (0, 0, 1), 78, 2.12),
    "RightFoot": ((2.9, -.6), (0, 1, 0), 18, 2.2), "LeftFoot": ((-3.0, -.4), (0, 1, 0), -24, 2.26),
    "RightLowerLeg": ((3.2, -1.6), (.3, 0, 1), -40, 2.2), "LeftLowerLeg": ((-3.5, -1.4), (.6, 0, 1), 50, 2.26),
}


def comes_apart(f, turns, start):
    """From the pose of the moment each part lets go, it drops to its place on the floor. The feet stay standing."""
    t = f / 60
    body = SK.pose(turns)
    worlds = {}
    for part, spec in RUBBLE.items():
        if spec is None:
            continue
        spot, axis, angle, when = spec
        when += start - 1.38
        if t <= when:
            continue
        rest = lay_down(part, spot, turned(axis, angle))
        x = clamp((t - when) / .55)
        world = between(body[part], rest, part, x, .6 if part in ("Head", "Heart") else 0)
        if x >= 1:
            late = clamp((t - when - .55) / .22)
            world = shift((0, .35 * math.sin(math.pi * late) * (1 - late * .3), 0)) * rest
        worlds[part] = world
    return rejoint(turns, worlds)


# ---------------------------------------------------------------- the clips

def clips():
    out = []

    def new(name, seconds, base=None, own=False, fn=None):
        c = Clip(name, seconds, base, own, fn)
        out.append(c)
        return c

    tau = 2 * math.pi

    # ---- loops
    def idle(u, p):
        b = math.sin(tau * u)
        settle = math.exp(-((u - .62) / .025) ** 2)
        return dict(hips=(.14 * math.sin(tau * u - 1), -.34 - .12 * b - .14 * settle, 0), waist=(7 + 1.8 * b, 2.5 * math.sin(tau * u + 1), 0),
                    neck=(2 - 2 * b + 4 * settle, 9 * math.sin(tau * u) ** 3, 0),
                    rw=(7.2 + .1 * b, 4.3 + .16 * math.sin(tau * u - .7) - .22 * settle, -1.3), lw=(-6.2 - .1 * b, 4.8 + .14 * math.sin(tau * u - 1.1) - .18 * settle, -1.0))
    c = new("idle", 4.0, fn=idle)

    def legs(u, stride, duty, lift):
        def one(q):
            q %= 1
            reach = stride * duty / 2
            if q < duty:
                return (-reach + 2 * reach * q / duty, 0.0, 0.0)
            x = (q - duty) / (1 - duty)
            back = (reach - 2 * reach * smooth(x))
            # up quickly, hangs, comes down like a dropped stone
            up = lift * (math.sin(math.pi * clamp(x * 1.15, 0, 1) ** .8) if x < .87 else 0.0)
            return (back, max(up, 0.0), 14 * math.sin(math.pi * x))
        return one(u), one(u + .5)

    def gait(stride, duty, lift, sink, lean, swing):
        def fn(u, p):
            (lz, ll, lh), (rz, rl, rh) = legs(u - .04, stride, duty, lift)
            thud = sum(math.exp(-(((u - at + .5) % 1 - .5) / .07) ** 2) for at in (.04, .54))
            side = math.sin(tau * (u - .04))          # +1: the weight over the left foot
            fore = math.cos(tau * (u - .04))
            return dict(lf=(-.25, lz, ll, 6), rf=(.25, rz, rl, -6), heel=(rh, lh),
                        hips=(-.45 * side, -sink - .42 * thud, 0), root=(lean * .4, -5 * fore, 3.5 * side),
                        waist=(lean + 4 * thud, 9 * fore, 3 * side), neck=(-lean * .5 - 3 * thud, -5 * fore, 0),
                        rw=(7.3 - .2 * side, 4.4 + .9 * abs(fore) * swing - .3 * thud, -1.3 - 3.2 * swing * fore),
                        lw=(-6.4 - .2 * side, 4.9 + .7 * abs(fore) * swing - .3 * thud, -1.0 + 3.0 * swing * fore),
                        ra=(.06, -1, -.12 - .3 * swing * fore), la=(-.08, -1, -.1 + .3 * swing * fore))
        return fn
    c = new("walk", 1.4, fn=gait(6.4, .62, 1.3, .7, 9, .55))
    c.mark("step1", .06).mark("step2", .76)
    c.marks["stride"] = 6.4
    c = new("run", .7333, fn=gait(8.0, .45, 1.7, .8, 20, .95))
    c.mark("step1", .0333).mark("step2", .4)
    c.marks["stride"] = 8.0

    # ---- attacks
    # sweep: the sound arm goes far out behind, the briar fist is planted, then the hips pull the pier through
    c = new("attack_sweep", 2.2)
    wound = P(hips=(.7, -.7, .5), root=(0, -24, -3), waist=(2, -32, -6), neck=(4, 36, 0), rw=(10.0, 9.0, 3.4), ra=(.6, -.3, .75), rp=(.4, .2, 1),
              lw=(-4.0, 4.6, -4.4), la=(.1, -1, -.3), rf=(.6, 1.0, 0, -28), lf=(-.3, -.9, 0, 8))
    c.to(.55, wound, "stone")
    c.k(.82, "linear", waist=(1, -37, -7), rw=(10.2, 9.4, 3.8), hips=(.75, -.75, .6))
    c.k(.93, "in", waist=(14, -6, -2), root=(2, -4, 0), rw=(9.6, 5.4, -5.0), ra=(.35, -.3, -.9))
    c.k(1.00, "linear", hips=(-.1, -1.1, -.9), root=(4, 8, 2), waist=(24, 12, 2), neck=(-4, -10, 0), rw=(3.4, 3.6, -9.6), ra=(-.45, -.25, -.85), rp=(.8, .2, .2),
        lw=(-7.4, 6.0, .6), la=(-.4, -.8, .4))
    c.k(1.20, "out", hips=(-.7, -1.1, -.7), root=(4, 24, 4), waist=(20, 34, 6), neck=(-2, -30, 0), rw=(-4.6, 4.6, -6.6), ra=(-.95, -.2, -.1), rp=(.6, .3, -.3), lw=(-8.0, 6.4, 1.8))
    c.hold(1.50)
    c.to(2.2)
    c.thud(1.0, .12)
    c.mark("release", .85).mark("trail_on", .8833).mark("hit1", 1.0).mark("trail_off", 1.2).mark("recover", 1.5333)

    # the fists over the head: the pound holds them there, the hammer lets one sink and fools whoever rolls
    up = P(hips=(0, -.2, .5), root=(-4, 0, 0), waist=(-17, 0, 0), neck=(-16, 0, 0), rw=(5.2, 17.0, -.8), ra=(-.12, 1, .25), rp=(1, .2, .2),
           lw=(-4.4, 15.4, -.8), la=(.12, 1, .2), lp=(-1, .2, .2), rf=(.7, .7, 0, -10), lf=(-.7, -.7, 0, 10))
    down = P(hips=(0, -1.8, -1.7), root=(16, 0, 0), waist=(34, 0, 0), neck=(-26, 0, 0), rw=(3.0, 2.8, -9.4), ra=(-.1, -.55, -.85), rp=(1, .4, .2),
             lw=(-2.8, 3.2, -9.0), la=(.1, -.55, -.85), lp=(-1, .4, .2), rf=(.9, .9, 0, -12), lf=(-.9, -1.4, 0, 12))

    def tremble(c, a, b):
        t = a
        i = 0
        while t < b:
            i += 1
            c.k(t, "linear", hips=(.07 * (-1) ** i, -.2, .5), waist=(-17 - 1.2 * (-1) ** i, 0, 0))
            t += .09

    for name, release, hit, recover, end in (("attack_pound", 1.5, 1.65, 2.2, 3.2), ("attack_hammer", 2.3, 2.45, 3.0, 4.0)):
        c = new(name, end)
        c.k(.18, "out", waist=(16, 0, 0), hips=(0, -.8, 0))
        c.to(.60, up, "inout")
        if name == "attack_hammer":
            sunk = {**up, **P(rw=(6.6, 11.0, -3.0), ra=(.2, .3, -.9), waist=(-8, -10, -5), neck=(-6, 8, 0))}
            c.hold(.95)
            c.to(1.30, sunk, "in")
            c.hold(1.55)
            c.to(2.05, up, "inout")
        tremble(c, release - .42, release - .06)
        c.to(release, {**up, **P(waist=(-20, 0, 0), hips=(0, -.1, .6))}, "out")
        c.to(hit - .07, {**up, **P(waist=(8, 0, 0), rw=(4.0, 13.0, -7.6), lw=(-3.6, 12.0, -7.4), ra=(0, .1, -1), la=(0, .1, -1), hips=(0, -.8, -.8))}, "in")
        c.to(hit, down, "linear")
        c.k(hit + .12, "out", hips=(0, -2.05, -1.7), waist=(37, 0, 0))
        c.hold(recover)
        c.to(end - .1)
        c.thud(hit, .45)
        c.mark("release", release).mark("trail_on", release + .0167).mark("hit1", hit).mark("trail_off", hit + .0333).mark("recover", recover)

    # stomp: one knee up as high as it will go, hangs there, and drops
    c = new("attack_stomp", 2.8)
    knee = P(hips=(-1.1, -.3, .1), root=(-4, 0, 7), waist=(-6, 0, 8), neck=(6, 0, -8), rf=(.5, -.8, 3.4, -6), heel=(-6, 0),
             rw=(9.4, 9.0, -.8), ra=(.45, -.9, 0), lw=(-7.8, 8.4, -.6), la=(-.45, -.9, 0))
    c.to(.75, knee, "stone")
    c.to(1.10, {**knee, **P(rf=(.5, -.9, 3.9, -6), waist=(-9, 0, 9), hips=(-1.15, -.2, .15))}, "linear")
    c.k(1.25, "in", hips=(.35, -1.7, -.3), root=(8, 0, -3), waist=(24, 0, -4), neck=(-14, 0, 0), rf=(.7, -1.2, 0, -8), heel=(0, 0), rw=(8.4, 3.6, -3.0), lw=(-7.2, 4.2, -2.6))
    c.k(1.40, "out", hips=(.35, -1.9, -.3))
    c.hold(1.80)
    c.to(2.7)
    c.thud(1.25, .5)
    c.mark("release", 1.1).mark("hit1", 1.25).mark("recover", 1.8)

    # boulder: the sound hand bites into the ground, tears a block out, and it goes over the shoulder
    c = new("attack_boulder", 2.4)
    dig = P(hips=(.5, -1.7, -.8), root=(14, -8, -4), waist=(34, -16, -6), neck=(-18, 12, 0), rw=(4.6, 2.6, -7.4), ra=(-.1, -1, -.35),
            lw=(-7.8, 6.6, 1.6), la=(-.4, -.8, .4), rf=(.6, .8, 0, -18), lf=(-.6, -1.2, 0, 10))
    c.to(.36, dig, "in")
    c.k(.50, "linear", rw=(4.6, 2.4, -7.2))
    cock = P(hips=(.6, -.6, .8), root=(-6, -20, -2), waist=(-14, -30, -5), neck=(-4, 34, 0), rw=(8.2, 14.6, 3.6), ra=(.2, .5, .85), rp=(1, .2, .3),
             lw=(-5.0, 9.6, -7.0), la=(.1, -.2, -1), rf=(.6, 1.0, 0, -22), lf=(-.5, -1.4, 0, 8))
    c.to(1.00, cock, "inout")
    c.k(1.10, "linear", waist=(-17, -33, -5), rw=(8.3, 14.8, 4.0))
    c.k(1.25, "in", hips=(-.2, -1.2, -1.2), root=(8, 10, 2), waist=(22, 20, 3), neck=(-8, -14, 0), rw=(3.0, 11.0, -9.0), ra=(-.1, -.2, -1), lw=(-8.2, 6.0, .8), la=(-.3, -.9, .2))
    c.k(1.45, "out", waist=(32, 30, 5), rw=(-1.0, 5.0, -7.4), ra=(-.4, -.9, -.2))
    c.hold(1.67)
    c.to(2.35)
    c.mark("grab", .3667).mark("release", 1.1).mark("trail_on", 1.1333).mark("hit1", 1.25).mark("trail_off", 1.3667).mark("recover", 1.6667)

    # call: bent double, it shakes the seed off its back like a dog shakes water, then throws itself upright
    c = new("attack_call", 2.8)
    bent = P(hips=(0, -1.7, .5), root=(16, 0, 0), waist=(36, 0, 0), neck=(12, 0, 0), rw=(6.4, 2.8, -3.0), lw=(-5.6, 3.6, -2.8), rf=(.9, .3, 0, -14), lf=(-.9, -.3, 0, 14))
    c.to(.55, bent, "inout")
    for i in range(8):
        s = (-1) ** i
        c.k(.66 + i * .08, "inout", waist=(34, 13 * s, 9 * s), neck=(12, -10 * s, -6 * s), hips=(.35 * s, -1.6, .5), rw=(6.4 + .5 * s, 3.2, -3.0), lw=(-5.6 + .5 * s, 4.0, -2.8))
    c.k(1.36, "linear", waist=(38, 0, 0), hips=(0, -1.8, .5))
    burst = P(hips=(0, -.5, .2), root=(-6, 0, 0), waist=(-22, 0, 0), neck=(-24, 0, 0), rw=(11.0, 10.6, -1.0), ra=(1, -.1, 0), lw=(-9.6, 10.0, -1.0), la=(-1, -.1, 0),
              rf=(.9, .3, 0, -14), lf=(-.9, -.3, 0, 14))
    c.to(1.50, burst, "in")
    c.hold(2.0)
    c.to(2.7)
    c.thud(1.5, .2)
    c.mark("release", 1.3).mark("hit1", 1.5).mark("recover", 2.0)

    # spines: both hands driven into the ground; a wrench of the wrists and the second fan
    c = new("attack_spines", 3.8)
    cross = P(hips=(0, -.4, .4), waist=(-12, 0, 0), neck=(-6, 0, 0), rw=(11.2, 11.4, -.6), ra=(1, .15, 0), lw=(-9.8, 10.6, -.6), la=(-1, .15, 0),
              rf=(.8, .2, 0, -12), lf=(-.8, -.2, 0, 12))
    c.to(.80, cross, "inout")
    c.k(1.25, "out", waist=(-16, 0, 0), rw=(11.4, 12.2, -.4), lw=(-10.0, 11.4, -.4))
    planted = P(hips=(0, -2.3, -1.0), root=(18, 0, 0), waist=(36, 0, 0), neck=(-28, 0, 0), rw=(5.6, 2.2, -7.6), ra=(-.05, -1, -.2), rp=(1, .5, 0),
                lw=(-5.0, 2.8, -7.4), la=(.05, -1, -.2), lp=(-1, .5, 0), rf=(1.0, .5, 0, -14), lf=(-1.0, -.8, 0, 14))
    c.to(1.40, planted, "in")
    c.k(1.55, "out", hips=(0, -2.5, -1.0))
    c.hold(2.05)
    c.k(2.35, "inout", waist=(30, -12, 0), root=(16, -6, 0), hips=(.3, -2.0, -.8), ra=(.45, -.85, -.2), la=(.45, -.85, -.2))
    c.k(2.50, "in", waist=(40, 16, 0), root=(19, 8, 0), hips=(-.3, -2.6, -1.1), ra=(-.5, -.82, -.2), la=(-.5, -.82, -.2))
    c.hold(3.03)
    c.to(3.75)
    c.thud(1.4, .45).thud(2.5, .4)
    c.mark("release", 1.25).mark("hit1", 1.4).mark("hit2", 2.5).mark("recover", 3.0333)

    # heart: it opens its arms like the two leaves of a gate and stands there, beating, and then everything goes out
    c = new("attack_heart", 7.0, own=True)
    c.k(.40, "out", waist=(20, 0, 0), hips=(0, -1.2, .3), rw=(3.4, 8.4, -5.4), ra=(-.8, -.4, -.4), lw=(-3.0, 8.0, -5.2), la=(.8, -.4, -.4), neck=(16, 0, 0))
    gate = P(hips=(0, -.6, .2), root=(-5, 0, 0), waist=(-18, 0, 0), neck=(-6, 0, 0), rw=(11.6, 9.8, .6), ra=(1, -.15, .1), rp=(.3, -.6, .8),
             lw=(-10.0, 9.4, .6), la=(-1, -.15, .1), lp=(-.3, -.6, .8), rf=(1.0, .4, 0, -16), lf=(-1.0, -.4, 0, 16))
    c.to(1.10, gate, "stone")
    strokes = (1.1667, 2.1, 2.9333, 3.6667, 4.2667, 4.7)
    for i, t in enumerate(strokes):
        hard = .5 + .15 * i
        c.k(t + .04, "out", waist=(-18 - 5 * hard, 0, 0), neck=(-6 - 6 * hard, 0, 0), rw=(11.6 + .3 * hard, 9.8 + .7 * hard, .9), lw=(-10.0 - .3 * hard, 9.4 + .7 * hard, .9))
        c.k(t + .32, "inout", waist=(-15, 0, 0), neck=(-4, 0, 0), rw=(11.4, 9.6, .5), lw=(-9.8, 9.2, .5))
        c.thud(t, .06 + .02 * i)
        c.mark(f"stroke{i + 1}", t)
    c.k(5.00, "inout", waist=(12, 0, 0), hips=(0, -1.6, .4), neck=(20, 0, 0), rw=(5.0, 7.4, -4.8), ra=(-.6, -.6, -.5), lw=(-4.4, 7.0, -4.6), la=(.6, -.6, -.5))
    c.k(5.20, "in", waist=(-26, 0, 0), hips=(0, -.2, -.3), root=(-8, 0, 0), neck=(-28, 0, 0), rw=(11.2, 13.6, 2.6), ra=(.8, .55, .2), lw=(-9.8, 12.8, 2.6), la=(-.8, .55, .2))
    c.hold(5.73)
    c.to(6.9)
    c.thud(5.2, .5)
    c.mark("release", 5.0).mark("hit1", 5.2).mark("recover", 5.7333)

    # ---- asleep it is part of the wall, then it steps out
    asleep = P(hips=(0, -1.5, 2.6), root=(0, 0, 0), waist=(13, 0, 0), neck=(30, 0, 0), rw=(5.9, 3.4, 1.6), ra=(0, -1, 0), lw=(-5.2, 4.2, 1.8), la=(0, -1, 0),
               rf=(.1, 2.6, 0, 0), lf=(-.1, 2.6, 0, 0))
    new("sleep", 4.0, asleep, own=True, fn=lambda u, p: dict(waist=(13 + .5 * math.sin(tau * u), 0, 0)))
    c = new("wake", 3.0, asleep, own=True)
    c.hold(.35)
    c.k(.45, "out", rw=(6.3, 3.8, .9), neck=(28, -5, 0))
    c.k(.62, "in", rw=(5.9, 3.4, 1.5))
    c.k(.80, "inout", lw=(-5.8, 5.0, 1.0))
    c.k(1.15, "stone", neck=(-4, 0, 0), waist=(10, 0, 0))
    for i, t in enumerate((1.3, 1.38, 1.46, 1.54)):
        s = (-1) ** i
        c.k(t, "inout", waist=(9, 5 * s, 3 * s), neck=(-4, -4 * s, 0))
    c.k(1.95, "stone", hips=(.6, -.7, 2.0), waist=(-10, 0, 0), neck=(-8, 0, 0), rw=(9.0, 6.6, .4), ra=(.35, -.9, 0), lw=(-8.0, 6.8, .4), la=(-.35, -.9, 0))
    # one great step out of the wall, then the other foot
    c.k(2.10, "out", lf=(-.5, .6, 1.8, 6), hips=(.8, -.6, 1.4))
    c.k(2.32, "in", lf=(-.45, -.3, 0, 6), hips=(-.2, -1.3, .4), waist=(14, 0, 0), neck=(-6, 0, 0))
    c.k(2.55, "out", rf=(.45, .7, 1.2, -6), hips=(-.6, -.6, .2))
    c.k(2.75, "in", rf=(.25, 0, 0, -6), hips=(0, -.8, 0))
    c.to(3.0)
    c.thud(2.32, .35).thud(2.75, .3)
    c.mark("dust1", .62).mark("dust2", 1.3).mark("step1", 2.32).mark("step2", 2.75)

    # ---- the change of phase: it grips its own chest, the face stone splits and falls
    c = new("roar", 2.6, own=True)
    clutch = P(hips=(0, -1.3, .2), waist=(24, 0, 0), neck=(16, 0, 0), rw=(3.2, 7.8, -5.6), ra=(-.9, .1, -.4), lw=(-2.8, 8.0, -5.4), la=(.9, .1, -.4),
               rp=(1, -.2, .2), lp=(-1, -.2, .2), rf=(.8, .4, 0, -12), lf=(-.8, -.4, 0, 12))
    c.to(.60, clutch, "inout")
    for i, t in enumerate((.7, .8, .9, 1.0)):
        s = (-1) ** i
        c.k(t, "linear", waist=(24, 5 * s, 3 * s), hips=(.15 * s, -1.3, .2))
    wide = P(hips=(0, -.4, .3), root=(-6, 0, 0), waist=(-20, 0, 0), neck=(-26, 0, 0), rw=(11.2, 11.0, .2), ra=(1, .1, .1), lw=(-9.6, 10.4, .2), la=(-1, .1, .1),
             rf=(.9, .4, 0, -14), lf=(-.9, -.4, 0, 14))
    c.to(1.18, wide, "in")
    c.k(1.50, "out", waist=(-24, 0, 0), neck=(-30, 0, 0))
    c.hold(1.90)
    c.to(2.55)
    c.thud(1.18, .3).thud(1.62, .25)
    c.mark("dust1", 1.62)
    c.moves.append(lambda f, t: slab_falls(f, t))

    # phase three: it beats its chest twice with the sound fist
    c = new("roar3", 2.6, own=True)
    for t in (.55, 1.05):
        c.k(t - .2, "inout", hips=(.3, -.6, .3), waist=(-10, -16, 0), neck=(-8, 10, 0), rw=(8.6, 12.0, -4.0), ra=(-.3, .3, -.9), lw=(-8.6, 6.6, -.6))
        c.k(t, "in", hips=(0, -1.2, 0), waist=(12, 8, 0), neck=(10, 0, 0), rw=(1.8, 8.2, -5.4), ra=(-1, -.2, -.2))
        c.thud(t, .25)
    c.to(1.50, P(hips=(0, -.4, .3), root=(-8, 0, 0), waist=(-22, 0, 0), neck=(-30, 0, 0), rw=(10.8, 7.0, 1.6), ra=(.8, -.5, .3), lw=(-9.4, 7.0, 1.6), la=(-.8, -.5, .3),
                 rf=(.9, .4, 0, -14), lf=(-.9, -.4, 0, 14)), "out")
    c.hold(2.05)
    c.to(2.55)
    c.moves.append(lambda f, t: (slab_gone(t), t)[1])

    # ---- hurt
    c = new("stagger", 1.0)
    back = P(hips=(.4, -.8, 1.3), root=(-10, 6, -5), waist=(-18, 10, -8), neck=(-18, -8, 6), rw=(10.0, 8.4, 1.8), ra=(.7, -.6, .4), lw=(-8.6, 9.0, 1.4), la=(-.7, -.6, .4),
             rf=(.4, 2.0, 0, -12), lf=(-.3, -.2, 0, 6))
    c.to(.16, back, "out")
    c.k(.42, "inout", hips=(.5, -1.3, 1.4), waist=(6, 6, -4), neck=(10, 0, 0))
    c.to(1.0)
    c.thud(.18, .25)

    knelt = P(hips=(.6, -3.0, .5), root=(10, -6, -5), waist=(28, -4, -7), neck=(30, 8, 0), rw=(5.6, 2.4, -6.0), ra=(0, -1, -.25), lw=(-5.0, 4.0, -5.6), la=(.25, -1, -.3),
              rf=(.7, 2.8, 0, -4), lf=(-.7, -1.8, 0, 8), heel=(68, 0))
    c = new("kneel", .3)
    c.to(.3, knelt, "fall")
    c.thud(.28, .3)
    c = new("rise", .6, knelt)
    c.k(.25, "in", hips=(.3, -2.3, .3), neck=(-6, 0, 0))
    c.to(.6, None, "out")
    new("pinned", 1.0, knelt, fn=lambda u, p: dict(waist=(20 + 4 * math.sin(tau * u), -4, -5 + 2.5 * math.sin(2 * tau * u)), neck=(20 + 7 * math.sin(tau * u), 10 * math.sin(tau * u + 1), 0)))

    # ---- the end
    c = new("death", .9, own=True)
    c.k(.3, "out", waist=(-12, 0, 0), neck=(-20, 0, 0), hips=(0, -.6, .6))
    c.to(.9, {**knelt, **P(waist=(36, -4, -8), neck=(40, 6, 0), hips=(.7, -3.3, .5))}, "fall")
    c.thud(.85, .4)
    c.moves.append(lambda f, t: (slab_gone(t), t)[1])
    c = new("death_full", 4.5, own=True)
    c.k(.25, "out", waist=(-16, 4, 0), neck=(-24, 0, 0), hips=(0, -.6, .8), rw=(9.0, 7.0, .4), lw=(-8.0, 7.4, .4))
    c.k(.55, "inout", waist=(-10, -6, 4), neck=(-12, 8, 0))
    c.to(1.33, {**knelt, **P(waist=(30, -4, -8), neck=(34, 6, 0))}, "fall")
    c.thud(1.3, .45)
    c.mark("stroke1", 1.3333)
    c.moves.append(lambda f, t: comes_apart(f, (slab_gone(t), t)[1], 1.38))

    for name in ("phase2", "phase3"):
        c = new(name, 2.0 if name == "phase2" else 1.5)
        c.moves.append(lambda f, t: {"Slab": CF().at(UNDER)})
    return out


def frames_of(clip):
    out = []
    for f in range(clip.length + 1):
        if clip.name.startswith("phase"):
            out.append({"Slab": CF().at(UNDER)})
            continue
        turns = solve(clip.at(f))
        for fn in clip.moves:
            turns = fn(f, turns)
        out.append(turns)
    if clip.loop:
        out[-1] = out[0]
    return out


# ---------------------------------------------------------------- the stored form (as clips_assayer.py)

def line(a, b, x):
    return R.add(R.mul(a, 1 - x), R.mul(b, x))


def store(clip, frames):
    marks = {n: (v if n == "stride" else round(v / 60, 4)) for n, v in clip.marks.items()}
    raw = {"length": round(clip.length / 60, 4), "fps": 60, "marks": marks, "joints": {}, "at": {}}
    for n in SK.names:
        if clip.name.startswith("phase") and n != "Slab":
            continue
        quats = []
        for f in frames:
            q = f[n].quat() if n in f else (0, 0, 0, 1)
            if quats and sum(i * j for i, j in zip(quats[-1], q)) < 0:
                q = tuple(-c for c in q)
            quats.append(q)
        places = [tuple(f[n].p) if n in f else (0, 0, 0) for f in frames]
        moves = any(R.size(p) > .004 for p in places)
        room = .12 if n.endswith(("Hip", "Knee", "Ankle")) else 1.2 if n == "Ring" else .45
        keep = set(C._thin(quats, R.slerp, R.quat_angle, lambda a, b: R.quat_angle(a, b) > C.WIDEST, [room] * len(quats)))
        if moves:
            keep |= set(C._thin(places, line, lambda a, b: R.size(R.sub(a, b)) / .03, lambda a, b: False))
        keep = sorted(keep)
        if not moves and all(R.quat_angle(q, (0, 0, 0, 1)) < .1 for q in quats) and not clip.name.startswith("phase"):
            continue
        raw["joints"][n] = [v for i in keep for v in [i] + [round(c * C.QUAT) for c in quats[i]]]
        if moves:
            raw["at"][n] = [v for i in keep for v in [i] + [round(c * C.STUDS) for c in places[i]]]
    raw["root"] = [0, 0, 0, 0]
    return raw


def files(raws):
    S.WHOLE = 110000
    texts = S.files(KIND, {k: {x: y for x, y in v.items() if x != "at"} for k, v in raws.items()})
    for name, text in texts.items():
        text = text.replace(f"generated by art/mobs/animate.py from art/mobs/clips_{KIND}.py", f"generated by art/mobs/clips_{KIND}.py")
        for clip, raw in raws.items():
            head = f"\t{clip} = {{\n"
            if raw["at"] and head in text:
                block = "\t\tat = {\n" + "".join(f'\t\t\t{j} = "{C.text(v, 3)}",\n' for j, v in raw["at"].items()) + "\t\t},\n"
                text = text.replace(head, head + block, 1)
        texts[name] = text
    return texts


def replay(raw, f):
    out = {}
    for n in SK.names:
        flat = raw["joints"].get(n)
        if not flat:
            out[n] = CF()
            continue
        a, b, x = C._flat(flat, 5, f)
        cf = R.from_quat(R.slerp(flat[a + 1:a + 5], flat[b + 1:b + 5], x) if x else flat[a + 1:a + 5])
        where = raw["at"].get(n)
        if where:
            a, b, x = C._flat(where, 4, f)
            cf = cf.at(tuple((p + (q - p) * x) / 1000 for p, q in zip(where[a + 1:a + 4], where[b + 1:b + 4])))
        out[n] = cf
    return out


# ---------------------------------------------------------------- numbers

def measure(clip, raw):
    if clip.name.startswith("phase"):
        return
    bodies = [SK.pose(replay(raw, f)) for f in range(clip.length + 1)]
    lows = {}
    for part, pts in POINTS.items():
        if part == "Slab":
            continue
        low = min((min(b[part].point(q)[1] for q in pts), f) for f, b in enumerate(bodies))
        if low[0] < -.25:
            lows[part] = low
    size = sum(len(j) // 5 for j in raw["joints"].values())
    print(f"mob {clip.name:16s} {raw['length']:.2f} s {size:5d} keys  " + " ".join(f"{n}={v}" for n, v in raw["marks"].items() if n != "own"))
    if lows:
        print("!!    under the floor: " + ", ".join(f"{p} {v:.2f} at {f / 60:.2f}" for p, (v, f) in lows.items()))
    for mark in ("hit1", "hit2"):
        f = clip.marks.get(mark)
        if f is None or not clip.name.startswith("attack"):
            continue
        fastest, spots = 0, []
        for part in ("RightHand", "LeftHand", "RightFoot"):
            q = min(POINTS[part], key=lambda q: q[1])
            track = [b[part].point(q) for b in bodies]
            fastest = max([fastest] + [R.size(R.sub(track[i], track[i - 1])) * 60 for i in range(max(1, f - 10), f + 1)])
            spots.append(f"{part} {-track[f][2]:.1f} ahead {track[f][0]:+.1f} high {track[f][1]:.1f}")
        print(f"mob     {mark}: {fastest:.0f} studs/s; " + "; ".join(spots))
    if clip.loop:
        a, b = replay(raw, 0), replay(raw, clip.length)
        seam = max(R.quat_angle(a[n].quat(), b[n].quat()) for n in SK.names)
        if seam > 1.5:
            print(f"!!    the loop jumps by {seam:.1f} degrees")


# ---------------------------------------------------------------- the pictures

def film(args):
    import bpy
    from mathutils import Matrix

    import look
    import stage
    wanted = [a for a in args if not a.startswith("--")]
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, KIND + ".blend"))
    stage.studio(False)
    s = bpy.context.scene
    s.eevee.taa_render_samples = 8
    objects = {o.name: o for o in s.objects if o.type == "MESH" and not o.name.startswith("ground")}
    man = stage.block_player()
    M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    turn = 42
    # the player stands where the blows land
    stage.stand(man, (-2.0, -13.0, 0), turn)
    look.camera((0, -3.5, 7.4), turn, 9, 200, ortho=30)
    rows, sheet = [], 0
    w, h = 400, 360
    todo = [c for c in clips() if not c.name.startswith("phase") and (not wanted or c.name in wanted)]
    for i, clip in enumerate(todo):
        raw = store(clip, frames_of(clip))
        picks = [round(k * clip.length / 7) for k in range(8)]
        for mark in ("release", "hit1", "hit2"):
            if mark in clip.marks:
                k = min(range(1, 7), key=lambda k: abs(picks[k] - clip.marks[mark]) + (1000 if picks[k] in clip.marks.values() else 0))
                picks[k] = clip.marks[mark]
        row = []
        for f in sorted(picks):
            parts = SK.pose(replay(raw, f))
            for n, o in objects.items():
                if n in parts:
                    cf = parts[n]
                    m = Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1)))
                    o.matrix_world = M @ m @ M.inverted()
            bpy.context.view_layer.update()
            label = f"{f / 60:.2f} " + " ".join(k for k, v in clip.marks.items() if v == f and k not in ("own", "stride"))
            row.append(stage.titled(look.shoot(w, h), label))
        rows += [[stage.caption(clip.name, w * 8, 36)], row]
        if len(rows) >= 10 or i == len(todo) - 1:
            sheet += 1
            stage.save(rows, f"{KIND}_clips_{sheet}" if not wanted else f"{KIND}_look_{sheet}")
            rows = []


def write():
    raws = {}
    for clip in clips():
        raw = store(clip, frames_of(clip))
        raws[clip.name] = raw
        measure(clip, raw)
    if "--check" in sys.argv:
        return
    texts = files(raws)
    for name, text in texts.items():
        with open(os.path.join(CLIPS, name + ".luau"), "w", newline="\n") as f:
            f.write(text)
    old = len(texts) + 1
    while os.path.exists(os.path.join(CLIPS, f"{KIND}_{old}.luau")):
        os.remove(os.path.join(CLIPS, f"{KIND}_{old}.luau"))
        old += 1
    stylua = os.path.expanduser("~/.rokit/bin/stylua")
    subprocess.run([stylua, *(os.path.join(CLIPS, n + ".luau") for n in texts)], cwd=ROOT, check=True)
    print(f"mob {KIND}: {len(raws)} clips, " + ", ".join(f"{n} {len(t)}" for n, t in texts.items()) + " characters")


if __name__ == "__main__":
    if "--" in sys.argv:
        film(sys.argv[sys.argv.index("--") + 1:])
    elif "--film" in sys.argv:
        import build
        build.blender(os.path.abspath(__file__), [a for a in sys.argv[1:] if a != "--film"], keep=("mob ", "!!", "sheet "))
    else:
        write()
