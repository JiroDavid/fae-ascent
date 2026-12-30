"""The Wendigo of the cloister in motion (kind wendigo_v2): a starved hunter that moves wrong. Low and on all fours when
it hunts, up to its whole height before it strikes, dead still and then suddenly elsewhere, the head twitching.

    python3 art/mobs/clips_wendigo_v2.py [--dry] [clip names]     after pbr.py wendigo_v2

A hand is written as r / l = (azimuth, elevation, share of the full reach) from the shoulder, its claws as rh / lh =
(azimuth, elevation); azimuth 0 is ahead, +90 its right. rg / lg = (w, 0, 0): how much the hand stands on the ground,
where it is walked like a foot."""
import math
import random
import sys

import mob_motion as M
import pose_biped as P
import skeleton as S
from skeleton import CF, R

KIND = "wendigo_v2"
FEET = {"r": (.85, .45), "l": (-.85, .45)}
HANDS = {"r": (2.0, -2.9), "l": (-2.0, -2.9)}
WRIST_DOWN = 1.12
RIG = M.Rig(KIND,
            legs={"r": dict(joints=("RightHip", "RightKnee", "RightAnkle"), foot=(.72, 1.0, .5), pole=(.35, 0, -1)),
                  "l": dict(joints=("LeftHip", "LeftKnee", "LeftAnkle"), foot=(-.72, 1.0, .5), pole=(-.35, 0, -1))},
            weapons={"right": ("RightHand", (2.0, .2, -.75)), "left": ("LeftHand", (-2.0, .2, -.75))})
PIVOT = RIG.pivot
PARENT = {n: p for n, p, _, _ in RIG.joints}
SIDES = {"r": ("Right", 1), "l": ("Left", -1)}
CLAWS = {s: R.unit(R.sub(RIG.weapons[n.lower()][1], PIVOT[n + "Wrist"])) for s, (n, _) in SIDES.items()}

LEAD = {"turn": 4, "root": 3, "Waist": 2, "rh": -1, "lh": -1}
SHARP = ("strike", "heavy", "snap", "linear")


def pose(**k):
    return k


STAND = pose(root=(0, -.35, .1), turn=(8, 0, 0), Waist=(20, 0, 0), Neck=(-18, 0, 0), Jaw=(5, 0, 0),
             r=(66, -70, .9), rh=(20, -80, 0), rg=(0, 0, 0), rp=(.8, -.2, .55),
             l=(-66, -70, .9), lh=(-20, -80, 0), lg=(0, 0, 0), lp=(-.8, -.2, .55))
# on all fours: the back level, the elbows high like a spider's, the skull held up out of it
HUNT = dict(STAND, root=(0, -1.05, .35), turn=(30, 0, 0), Waist=(46, 0, 0), Neck=(-64, 0, 0),
            rg=(1, 0, 0), lg=(1, 0, 0), rp=(1.0, .55, .35), lp=(-1.0, .55, .35),
            r=(30, -60, .7), l=(-30, -60, .7), rh=(10, -36, 0), lh=(-10, -36, 0))
FLAT = dict(HUNT, root=(0, -1.85, .7), turn=(44, 0, 0), Waist=(46, 0, 0), Neck=(-84, 0, 0), rp=(1.0, .8, .2), lp=(-1.0, .8, .2))
TALL = dict(STAND, root=(0, .2, 0), turn=(-4, 0, 0), Waist=(-9, 0, 0), Neck=(10, 0, 0), r=(96, -62, .95), l=(-96, -62, .95),
            rh=(80, -80, 0), lh=(-80, -80, 0))


def way(az, el):
    az, el = math.radians(az), math.radians(el)
    return (math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el))


class Clip(M.Clip):
    def __init__(self, name, seconds, stance=STAND, loop=False):
        super().__init__(name, seconds, stance, FEET, loop)
        self.hands = {s: [] for s in HANDS}
        self.handwalk = None

    def value(self, channel, f):
        f += LEAD.get(channel, 0)
        f = f % self.n if self.loop else min(max(f, 0), self.n)
        keys = self.keys
        if f >= keys[-1][0]:
            return keys[-1][1].get(channel, (0, 0, 0))
        i = max(next(i for i in range(len(keys)) if keys[i][0] >= f), 1)
        (a, sa, _), (b, sb, ease) = keys[i - 1], keys[i]
        va, vb = sa.get(channel, (0, 0, 0)), sb.get(channel, (0, 0, 0))
        u = (f - a) / max(b - a, 1)
        if ease in SHARP:
            e = M.EASES[ease](u)
            return tuple(p + (q - p) * e for p, q in zip(va, vb))

        def slope(j, k):
            if j <= 0 or j >= len(keys) - 1:
                return 0.0
            t0, t1, t2 = keys[j - 1][0], keys[j][0], keys[j + 1][0]
            p0, p1, p2 = (keys[x][1].get(channel, (0, 0, 0))[k] for x in (j - 1, j, j + 1))
            d0, d1 = (p1 - p0) / max(t1 - t0, 1), (p2 - p1) / max(t2 - t1, 1)
            return 0.0 if d0 * d1 <= 0 else 2 * d0 * d1 / (d0 + d1)

        h = b - a
        u2, u3 = u * u, u * u * u
        return tuple((2 * u3 - 3 * u2 + 1) * va[k] + (u3 - 2 * u2 + u) * h * slope(i - 1, k)
                     + (-2 * u3 + 3 * u2) * vb[k] + (u3 - u2) * h * slope(i, k) for k in range(len(va)))

    def hand(self, side, t0, t1, x, z, high=.6):
        self.hands[side].append((M.F(t0), M.F(t1), (x, z), high))
        return self

    def hand_at(self, side, f):
        if self.handwalk:
            return self.handwalk(side, f)
        at = HANDS[side]
        for a, b, to, high in sorted(self.hands[side]):
            if f >= b:
                at = to
            elif f > a:
                u = (f - a) / (b - a)
                e = M.EASES["inout"](u)
                return (at[0] + (to[0] - at[0]) * e, at[1] + (to[1] - at[1]) * e), high * math.sin(math.pi * u)
            else:
                break
        return at, 0.0

    def limbs(self, seconds, direction, speed, duty, high, phases, arm_high=.9):
        """A loop on the spot with all four limbs, or two. phases: (side, "hand" or "foot") -> phase."""
        T, (dx, dz) = self.n, direction
        stride = speed * seconds
        self.speed, self.stride = (dx * speed, 0.0, dz * speed), stride

        def at(base, phase, f, lift_):
            u = (f / T + phase) % 1
            span = stride * duty
            if u < duty:
                s, lift = span / 2 - span * u / duty, 0.0
            else:
                w = (u - duty) / (1 - duty)
                s, lift = -span / 2 + span * M.EASES["inout"](w), lift_ * math.sin(math.pi * w)
            gone = speed * f / M.FPS
            return (base[0] + dx * (s + gone), base[1] + dz * (s + gone)), lift
        self.walker = lambda leg, f: at(FEET[leg], phases[(leg, "foot")], f, high)
        if (("r", "hand")) in phases:
            self.handwalk = lambda side, f: at(HANDS[side], phases[(side, "hand")], f, arm_high)
        self.gone = lambda f: (self.speed[0] * f / M.FPS, 0.0, self.speed[2] * f / M.FPS)
        self.mark("step1", 1 / M.FPS)
        self.mark("step2", seconds / 2 + 1 / M.FPS)
        return self

    def twitch(self, t, yaw=18, roll=26, hold=.1):
        """The head is somewhere else between two frames, stays, and is back."""
        base = self.keys[-1][1]
        n = base.get("Neck", (0, 0, 0))
        start = self.keys[-1][0] / M.FPS
        if t - .02 > start:
            self.hold(t - .02)
        self.key(t + .02, "linear", Neck=(n[0] - 4, n[1] + yaw, n[2] + roll))
        self.hold(t + hold)
        return self.key(t + hold + .04, "linear", Neck=n)


def arm(turns, side, stood, goal_local, free, ext, hand, pole):
    name, sx = SIDES[side]
    upper, lower, wrist = name + "Shoulder", name + "Elbow", name + "Wrist"
    body = stood[PARENT[upper]]
    top, mid, end = PIVOT[upper], PIVOT[lower], PIVOT[wrist]
    l1, l2 = R.size(R.sub(mid, top)), R.size(R.sub(end, mid))
    start = body.point(top)
    goal = R.add(start, R.mul(way(*free), (l1 + l2) * min(ext, .999)))
    if goal_local:
        w, to = goal_local
        goal = R.add(R.mul(goal, 1 - w), R.mul(to, w))
    d = R.unit(R.sub(goal, start))
    pole = body.rot().turn(R.unit(pole))
    if abs(R.dot(pole, d)) > .92:
        pole = body.rot().turn(R.unit((.4 * sx, -.9, -.1)))
    elbow, reach = P.two_bone(start, goal, l1, l2, pole)
    rest = R.unit((.3 * sx, 0, 1))
    w1 = P.aim(R.sub(mid, top), rest, R.sub(elbow, start), pole)
    w2 = P.aim(R.sub(end, mid), rest, R.sub(reach, elbow), pole)
    turns[upper] = body.rot().inv() * w1
    turns[lower] = w1.inv() * w2
    # the claws point where the key says, and no lower than the floor
    az, el = hand
    at = RIG.parts(turns)[name + "LowerArm"].point(end)
    least = math.degrees(math.asin(max(-1.0, min(1.0, (.12 - at[1]) / 1.8))))
    turns[wrist] = w2.inv() * M._arc(w2.turn(CLAWS[side]), way(az, max(el, least))) * w2


def limbs(m, f, turns):
    stood = RIG.parts(turns)
    gone = m.gone(f)
    for side, (name, _) in SIDES.items():
        free = m.value(side, f)
        w = min(max(m.value(side + "g", f)[0], 0), 1)
        ground = None
        (hx, hz), lift = m.hand_at(side, f)
        if w > 0:
            ground = (w, (hx - gone[0], WRIST_DOWN + lift, hz - gone[2]))
        el = free[1]
        for _ in range(30):
            arm(turns, side, stood, ground, (free[0], el), free[2], m.value(side + "h", f)[:2], m.value(side + "p", f))
            if RIG.lowest(RIG.parts(turns), [name + "LowerArm", name + "UpperArm"]) >= -.08:
                break
            el += 3 if el < 90 else -3


def hang(m, frames):
    """The front cloth falls and is pushed by the thighs; the charms in the antlers stay upright and swing late."""
    n = len(frames)
    swing, heads = [], []
    for turns in frames:
        parts = RIG.parts(turns)
        hips = parts["LowerTorso"]
        most = 0.0
        for side in ("Right", "Left"):
            thigh = parts[side + "UpperLeg"]
            line = R.sub(thigh.point(PIVOT[side + "Knee"]), thigh.point(PIVOT[side + "Hip"]))
            local = hips.rot().inv().turn(line)
            most = max(most, math.atan2(-local[2], -local[1]))
        down = hips.rot().inv().turn((0, -1, 0))
        fall = math.atan2(-down[2], -down[1])
        swing.append(max(most - .25, fall, 0.0))
        heads.append(parts["Head"].point(PIVOT["Charm"]))
    at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
    for f, turns in enumerate(frames):
        a = sum(swing[at(f + j)] for j in range(-7, 2)) / 9
        turns["Flap"] = S.about((1, 0, 0), min(a, 1.5))
        head = RIG.parts(turns)["Head"]
        v = R.sub(heads[at(f)], heads[at(f - 7)]) if f >= 7 or m.loop else (0, 0, 0)
        lag = S.about((1, 0, 0), max(-.6, min(.6, -v[2] * .35))) * S.about((0, 0, 1), max(-.6, min(.6, v[0] * .35)))
        turns["Charm"] = head.rot().inv() * lag


_solve = RIG.solve


def solve(m):
    frames, slides = _solve(m)
    lie = m.lie
    for f, turns in enumerate(frames):
        # the body stays out of the floor, and lies on it in the clips that end there
        low = RIG.lowest(RIG.parts(turns), ["UpperTorso", "LowerTorso", "Head"])
        k = 0 if not lie else min(max((f - lie[0]) / max(lie[1] - lie[0], 1), 0), 1)
        lift = -low + .03 if low < 0 else -k * (low - .03)
        if lift:
            turns["Root"] = turns["Root"].at(R.add(turns["Root"].p, (0, lift, 0)))
        limbs(m, f, turns)
    hang(m, frames)
    return frames, slides


RIG.solve = solve


def lies(m, t0, t1):
    m.lie_ = (M.F(t0), M.F(t1))
    m.down(t0, t1)
    return m


# ---------------------------------------------------------------- loops

def add(base, **change):
    return {k: tuple(a + b for a, b in zip(base.get(k, (0, 0, 0)), change.get(k, (0, 0, 0)))) for k in set(base) | set(change)}


def idle():
    """Hunched and too still. A breath that shudders, the head snapping over, one hand flexing."""
    m = Clip("idle", 6.0, loop=True)
    m.pose(1.0, add(STAND, root=(.25, -.12, 0), turn=(0, -5, -4), Waist=(5, 3, 2)))
    m.twitch(1.5, 20, 34, .5)
    m.pose(2.6, add(STAND, root=(.1, .05, 0), Waist=(-5, 0, 0), Neck=(-6, -10, -6), r=(8, 6, 0), rh=(14, 14, 0)))
    m.pose(3.3, add(STAND, root=(-.3, -.3, 0), turn=(3, 6, 4), Waist=(9, -4, -3), Neck=(12, -22, 8)))
    m.twitch(3.9, -16, -30, .07)
    m.twitch(4.1, 10, 16, .07)
    m.pose(5.0, add(STAND, root=(-.1, -.05, 0), Waist=(-3, 0, 0), Neck=(-4, 12, -12), l=(-10, 8, 0), lh=(-16, 18, 0)))
    m.pose(6.0, STAND)
    return m


CRAWL = {("l", "hand"): 0.0, ("r", "foot"): .08, ("r", "hand"): .5, ("l", "foot"): .58}


def walk(name="walk", direction=(0, -1), seconds=1.1, speed=5.0):
    """The hunting walk: on all fours, the shoulders rolling, the skull held level and fixed on its prey."""
    m = Clip(name, seconds, HUNT, True)
    T = seconds
    m.pose(0, add(HUNT, root=(.2, 0, 0), turn=(0, -9, -6), Waist=(0, 12, 6), Neck=(0, -3, -4)))
    m.pose(T * .25, add(HUNT, root=(0, .2, 0), Waist=(-5, 0, 0)))
    m.pose(T * .5, add(HUNT, root=(-.2, 0, 0), turn=(0, 9, 6), Waist=(0, -12, -6), Neck=(0, 3, 4)))
    m.pose(T * .62, add(HUNT, root=(-.1, .1, 0), Neck=(-4, 12, 26)))
    m.pose(T * .72, add(HUNT, root=(0, .2, 0), Waist=(-5, 0, 0), Neck=(0, 0, -2)))
    m.key(T, **dict(m.keys[0][1]))
    m.limbs(seconds, direction, speed, .64, .8, CRAWL, 1.1)
    return m


def run():
    """A broken gallop: hands then feet, the back folding and throwing itself long."""
    m = Clip("run", .56, HUNT, True)
    T = .56
    low = dict(HUNT, root=(0, -1.15, .2), turn=(36, 0, 0), Waist=(52, 0, 0), Neck=(-74, 0, 0))
    long_ = dict(HUNT, root=(0, -.35, .1), turn=(26, 0, 0), Waist=(30, 0, 0), Neck=(-44, 0, 0))
    m.pose(0, add(low, turn=(0, -6, -3), Jaw=(14, 0, 0)))
    m.pose(T * .5, add(long_, turn=(0, 6, 3), Jaw=(22, 0, 0)))
    m.key(T, **dict(m.keys[0][1]))
    m.limbs(T, (0, -1), 15, .3, 1.5, {("l", "hand"): 0.0, ("r", "hand"): .12, ("l", "foot"): .5, ("r", "foot"): .62}, 1.9)
    return m


def notice():
    """Low and unmoving, then the skull snaps to you, and it unfolds to its whole height."""
    m = Clip("up", 1.3)
    m.keys = [(0, dict(m.stance, **HUNT), "linear")]
    m.twitch(.16, 26, 40, .12)
    m.pose(.4, HUNT, "linear", Neck=(-70, 0, 0))
    m.pose(.62, TALL, "snap", Neck=(-16, 0, -28), Jaw=(34, 0, 0))
    m.pose(.95, TALL, "inout", root=(0, .25, .15), Neck=(-22, 0, -34), Jaw=(40, 0, 0), r=(100, -40, .97), l=(-100, -40, .97))
    m.pose(1.3, STAND)
    return m


def up_stare():
    m = Clip("up_stare", .7)
    m.keys = [(0, dict(m.stance, **TALL), "linear")]
    m.twitch(.08, -22, 38, .16)
    m.pose(.7, STAND)
    return m


def home_stare():
    """Standing at its whole height among the graves, motionless for far too long."""
    m = Clip("home_stare", 10.0, TALL, True)
    m.pose(2.6, add(TALL, root=(.15, -.05, 0), Neck=(0, -8, 0)))
    m.twitch(3.4, 24, 40, 1.4)
    m.pose(6.4, add(TALL, root=(-.15, -.05, 0), Waist=(4, 0, 0), Neck=(4, 26, 0)))
    m.twitch(7.3, -18, -30, .08)
    m.pose(10.0, TALL)
    return m


# ---------------------------------------------------------------- blows

def claw():
    """Up to its whole height, then two rakes, each with the whole of the arm and a lunge behind it."""
    m = Clip("attack_claw", 1.9)
    m.pose(.3, TALL, "inout", turn=(-6, -24, -3), Waist=(-12, -30, -5), Neck=(4, 44, 0), r=(128, 40, .92), rh=(150, 56, 0), l=(-22, -16, .72), lh=(0, -30, 0), Jaw=(20, 0, 0))
    m.pose(.5, TALL, "inout", root=(0, .1, .25), turn=(-8, -32, -4), Waist=(-16, -40, -6), Neck=(8, 58, -20), r=(142, 52, .93), rh=(166, 66, 0), l=(-14, -10, .72), lh=(0, -26, 0), Jaw=(30, 0, 0))
    m.pose(.65, STAND, "strike", root=(0, -.9, -.4), turn=(20, 14, 0), Waist=(30, 20, 0), Neck=(-42, -18, 0), r=(-6, -16, .995), rh=(-10, -26, 0), l=(-118, 6, .96), lh=(-140, 10, 0), Jaw=(40, 0, 0))
    m.pose(.76, STAND, "linear", root=(-.15, -1.05, -.45), turn=(22, 30, 3), Waist=(33, 40, 4), Neck=(-44, -40, 0), r=(-64, -34, .98), rh=(-86, -40, 0), l=(-134, 34, .96), lh=(-156, 40, 0))
    m.pose(.9, STAND, "inout", root=(-.2, -.85, -.35), turn=(14, 36, 4), Waist=(14, 46, 5), Neck=(-30, -52, 14), r=(-80, -40, .9), rh=(-110, -40, 0), l=(-140, 52, .94), lh=(-164, 60, 0))
    m.pose(1.05, STAND, "strike", root=(.1, -1.05, -.45), turn=(22, -14, 0), Waist=(32, -20, 0), Neck=(-44, 18, 0), l=(6, -18, .995), lh=(10, -28, 0), r=(112, -4, .96), rh=(132, -4, 0), Jaw=(44, 0, 0))
    m.pose(1.17, STAND, "linear", root=(.3, -1.15, -.45), turn=(23, -30, -3), Waist=(34, -42, -4), Neck=(-44, 42, 0), l=(66, -36, .98), lh=(90, -40, 0), r=(132, 10, .95), rh=(150, 12, 0))
    m.pose(1.38, STAND, "out", root=(.3, -1.3, -.35), turn=(24, -36, -4), Waist=(36, -48, -5), Neck=(-46, 52, -16), l=(80, -46, .92), lh=(104, -44, 0), r=(136, 4, .9), Jaw=(16, 0, 0))
    m.pose(1.9, STAND)
    m.step("r", .1, .45, 1.1, .9, .5)
    # two bursts forward
    m.step("l", .52, .66, -.95, -2.0, .7)
    m.step("r", .54, .7, 1.05, -.9, .25)
    m.move(.52, .68, 0, -2.0)
    m.step("r", .9, 1.06, .95, -4.4, .8)
    m.step("l", .92, 1.1, -1.05, -2.9, .25)
    m.move(.9, 1.08, 0, -2.0)
    m.step("l", 1.4, 1.66, -.85, -3.55, .5)
    m.step("r", 1.6, 1.86, .85, -3.55, .5)
    for s, (x, z) in HANDS.items():
        m.hand(s, 1.3, 1.5, x, z - 4.0)
    return m.mark("release", .55).mark("hit1", .65).mark("hit2", 1.05).mark("trail_on", .58).mark("trail_off", 1.14).mark("recover", 1.27)


def pounce():
    """Flat to the ground and still but for the head. Then it is in the air with both claws ahead of it."""
    m = Clip("attack_lunge", 2.3)
    m.pose(.3, FLAT)
    m.twitch(.38, 22, 38, .08)
    m.twitch(.56, -18, -30, .08)
    m.pose(.78, FLAT, "linear", root=(0, -2.0, .9), turn=(46, 0, 0), Jaw=(26, 0, 0))
    m.pose(.98, TALL, "snap", root=(0, 2.2, -.3), turn=(34, 0, 0), Waist=(8, 0, 0), Neck=(-40, 0, 0), r=(118, 46, .97), l=(-118, 46, .97), rh=(130, 66, 0), lh=(-130, 66, 0), Jaw=(46, 0, 0))
    m.pose(1.12, TALL, "inout", root=(0, 2.7, -.2), turn=(36, 0, 0), Waist=(0, 0, 0), Neck=(-40, 0, 0), r=(52, 62, .97), l=(-52, 62, .97), rh=(34, 70, 0), lh=(-34, 70, 0), Jaw=(50, 0, 0))
    m.pose(1.25, FLAT, "strike", root=(0, -1.2, -.4), turn=(36, 0, 0), Waist=(34, 0, 0), Neck=(-66, 0, 0), rg=(0, 0, 0), lg=(0, 0, 0), r=(12, -36, .995), l=(-12, -36, .995), rh=(6, -30, 0), lh=(-6, -30, 0), Jaw=(20, 0, 0))
    m.pose(1.4, FLAT, "linear", root=(0, -1.75, -.45), turn=(40, 0, 0), Waist=(40, 0, 0), rg=(0, 0, 0), lg=(0, 0, 0), r=(16, -42, .98), l=(-16, -42, .98), rh=(8, -24, 0), lh=(-8, -24, 0))
    m.pose(1.6, HUNT, "out", root=(0, -1.6, -.3), Neck=(-60, 0, 22))
    m.twitch(1.75, -20, -40, .1)
    m.pose(2.3, STAND)
    for leg, (x, z) in FEET.items():
        m.step(leg, .84 if leg == "l" else .8, 1.3 if leg == "l" else 1.24, x * 1.25, z - 24.0 + (-.6 if leg == "l" else .5), 2.6)
        m.step(leg, 1.8 if leg == "r" else 2.0, 2.0 if leg == "r" else 2.2, x, z - 24.0, .4)
    for s, (x, z) in HANDS.items():
        m.hand(s, .8, 1.25, x * .7, z - 24.0, 3.0)
    m.move(.8, 1.25, 0, -24.0)
    return m.mark("release", .8).mark("hit1", 1.25).mark("trail_on", 1.1).mark("trail_off", 1.32).mark("recover", 1.5)


def scream():
    """It rears up, taller than it has any right to be, and screams with the whole of itself."""
    m = Clip("attack_quake", 2.5)
    m.pose(.45, HUNT, "inout", root=(0, -1.7, .4), Neck=(-30, 0, 0))
    m.pose(1.0, TALL, "inout", root=(0, .2, .3), turn=(-10, 0, 0), Waist=(-22, 0, 0), Neck=(-6, 0, 24), r=(104, 30, .95), l=(-104, 30, .95), rh=(110, 56, 0), lh=(-110, 56, 0), Jaw=(12, 0, 0))
    m.pose(1.38, TALL, "inout", root=(0, .3, .45), turn=(-13, 0, 0), Waist=(-30, 0, 0), Neck=(-10, 0, -26), r=(120, 44, .96), l=(-120, 44, .96), rh=(140, 68, 0), lh=(-140, 68, 0), Jaw=(8, 0, 0))
    m.pose(1.5, STAND, "strike", root=(0, -.8, -.5), turn=(20, 0, 0), Waist=(30, 0, 0), Neck=(-62, 0, 0), r=(96, -14, .995), l=(-96, -14, .995), rh=(112, -10, 0), lh=(-112, -10, 0), Jaw=(62, 0, 0))
    m.pose(1.95, STAND, "linear", root=(0, -.95, -.6), turn=(23, 0, 0), Waist=(33, 0, 0), Neck=(-66, 0, 8), r=(100, -20, .99), l=(-100, -20, .99), rh=(118, -14, 0), lh=(-118, -14, 0), Jaw=(58, 0, 0))
    m.pose(2.5, STAND)
    m.shake(1.5, 1.98, 4.5, "Neck", "Jaw")
    m.shake(1.5, 1.98, 2.0, "Waist")
    m.step("r", 1.0, 1.3, 1.5, .5, .4)
    m.step("l", 1.36, 1.5, -1.45, -.6, .5)
    m.step("r", 2.0, 2.3, .85, .45, .35)
    m.step("l", 2.15, 2.45, -.85, .45, .35)
    return m.mark("release", 1.4).mark("hit1", 1.5).mark("trail_on", 1.42).mark("trail_off", 1.55).mark("recover", 1.9)


def stalk():
    """It drops out of sight into the grass, comes at you flat and crooked, and rises into the blow."""
    m = Clip("attack_stalk", 2.7)
    low = dict(FLAT, root=(0, -2.2, .5), turn=(56, 0, 0), Waist=(40, 0, 0), Neck=(-92, 0, 0))
    m.pose(.28, low, "snap")
    m.twitch(.42, 24, 36, .1)
    m.pose(.8, low, "inout", turn=(56, 12, 8))
    m.pose(.98, low, "inout", turn=(56, -22, -10), root=(1.3, -2.1, .3))
    m.pose(1.2, low, "inout", turn=(56, 22, 10), root=(-1.3, -2.1, .3))
    m.pose(1.42, FLAT, "inout", turn=(34, -26, -4), Waist=(34, -30, 0), Neck=(-58, 40, 0), root=(0, -1.8, .2), rg=(0, 0, 0), r=(110, -40, .9), rh=(140, -24, 0))
    m.pose(1.62, TALL, "strike", root=(0, -.3, -.6), turn=(4, 18, 0), Waist=(-4, 28, 0), Neck=(-14, -28, 0), r=(-8, 26, .995), rh=(-14, 34, 0), l=(-118, -30, .96), lh=(-140, -36, 0), Jaw=(46, 0, 0))
    m.pose(1.78, TALL, "linear", root=(-.1, .15, -.65), turn=(-2, 30, 3), Waist=(-14, 44, 4), Neck=(-8, -46, 0), r=(-60, 62, .98), rh=(-90, 74, 0), l=(-134, -40, .95))
    m.pose(2.1, TALL, "out", root=(-.1, .05, -.5), turn=(-3, 34, 4), Waist=(-16, 50, 5), Neck=(-6, -54, 18), r=(-74, 66, .9), rh=(-110, 70, 0))
    m.pose(2.7, STAND)
    # the scuttle: a hand and the other foot at a time, faster than the eye sorts it out
    for i in range(8):
        t = .8 + .08 * i
        u = min(max((t + .14 - .8) / .7, 0), 1)
        ahead = -14.0 * u * u * (3 - 2 * u)
        pair = "r" if i % 2 == 0 else "l"
        other = "l" if pair == "r" else "r"
        x, z = HANDS[pair]
        m.hand(pair, t, t + .11, x, z + ahead - .6, .9)
        x, z = FEET[other]
        m.step(other, t, t + .11, x * 1.3, z + ahead - .5, .9)
    m.step("l", 1.48, 1.62, -.95, -15.2, .7)
    m.step("r", 1.45, 1.6, 1.2, -13.0, .4)
    m.hand("l", 1.44, 1.6, -2.0, -16.6)
    m.move(.8, 1.5, 0, -14.0)
    m.step("l", 2.15, 2.4, -.85, -13.55, .4)
    m.step("r", 2.35, 2.6, .85, -13.55, .4)
    for s, (x, z) in HANDS.items():
        m.hand(s, 2.1, 2.4, x, z - 14.0)
    return m.mark("release", .8).mark("hit1", 1.62).mark("trail_on", 1.46).mark("trail_off", 1.8).mark("recover", 2.0)


# ---------------------------------------------------------------- hurt and death

def flinch(name, at, heavy=False):
    """at: (x, z) where the blow throws it, +x its right, +z back."""
    dx, dz = at
    m = Clip(name, .8 if heavy else .35)
    k = 1.0 if heavy else .6
    m.pose(.08, STAND, "snap", turn=(8 - 24 * dz * k, -24 * dx * k, -14 * dx * k), Waist=(20 - 44 * dz * k, -30 * dx * k, -22 * dx * k),
           Neck=(-18 - 36 * dz * k, 42 * dx * k, -40 * dx * k - 18 * (dz != 0)), root=(.6 * dx * k, -.35 - .35 * k, .1 + .8 * dz * k), Jaw=(38 * k, 0, 0),
           r=(80 + 30 * dx, -70 + 80 * k, .96), l=(-80 + 30 * dx, -70 + 62 * k, .96), rh=(60 + 40 * dx, -80 + 90 * k, 0), lh=(-60 + 40 * dx, -80 + 70 * k, 0))
    if heavy:
        leg = "r" if dx >= 0 else "l"
        x, z = FEET[leg]
        m.step(leg, .06, .28, x + .9 * dx, z + 1.6 * dz, .8)
        m.pose(.34, HUNT, "out", turn=(30 - 8 * dz, -14 * dx, -9 * dx), Neck=(-50, 20 * dx, 24), root=(.4 * dx, -1.4, .3 + .6 * dz), rg=(.6, 0, 0), lg=(.6, 0, 0))
        m.step(leg, .5, .76, x, z, .4)
    else:
        m.pose(.16, STAND, "out", turn=(8 - 10 * dz, -10 * dx, -6 * dx), root=(.3 * dx, -.55, .1 + .4 * dz), Neck=(-20, 16 * dx, 30))
    m.pose(m.n / M.FPS, STAND)
    return m


def stagger():
    m = Clip("stagger", .8)
    m.pose(.1, TALL, "snap", turn=(-22, 10, 8), Waist=(-30, 14, 10), Neck=(-34, 20, 36), root=(.2, -.3, .9), r=(120, 26, .95), l=(-96, -20, .96), Jaw=(46, 0, 0))
    m.pose(.36, HUNT, "out", Neck=(-20, -26, -30), root=(-.2, -1.5, .6), rg=(.5, 0, 0), lg=(1, 0, 0))
    m.pose(.8, STAND)
    m.step("r", .06, .3, 1.2, 1.9, .9)
    m.step("r", .5, .74, .85, .45, .4)
    return m


KNEEL = dict(HUNT, root=(0, -1.8, .5), turn=(32, -8, 6), Waist=(48, -6, 6), Neck=(-34, 10, 22), Jaw=(26, 0, 0), rp=(1, .1, .4), lp=(-1, .1, .4))


def kneel():
    """Down on its knuckles, heaving."""
    m = Clip("kneel", 1.6, KNEEL, True)
    m.pose(.5, KNEEL, root=(0, -1.6, .55), Waist=(40, -6, 6), Neck=(-44, 10, 14), Jaw=(36, 0, 0))
    m.pose(.8, KNEEL, root=(0, -1.85, .45), Neck=(-28, 4, 30))
    m.pose(1.6, KNEEL)
    return m


def rise():
    m = Clip("rise", .6)
    m.keys = [(0, dict(m.stance, **KNEEL), "linear")]
    m.pose(.22, FLAT, "inout", Neck=(-70, 0, -30))
    m.pose(.42, TALL, "snap", Jaw=(44, 0, 0), r=(104, -20, .97), l=(-104, -20, .97))
    m.pose(.6, STAND)
    return m


def launched():
    m = Clip("launched", .62)
    m.pose(.16, TALL, "out", turn=(-44, -10, 14), Waist=(-30, 0, 0), Neck=(-40, 0, 26), root=(0, .7, .5), r=(70, 50, .97), l=(-112, 24, .97), rh=(60, 80, 0), lh=(-130, 30, 0), Jaw=(50, 0, 0))
    m.pose(.62, TALL, "linear", turn=(-60, -10, 18), Waist=(-18, 0, 0), Neck=(-16, 0, 30), root=(0, .6, .5), r=(96, 30, .93), l=(-130, 8, .93), rh=(100, 40, 0), lh=(-150, 10, 0))
    for leg, (x, z) in FEET.items():
        m.step(leg, .02, .62, x * 1.4, z - 1.8, 1.9)
    return m


# on its back, the long limbs thrown about
BACK = dict(STAND, root=(0, -2.6, .4), turn=(-86, 0, 4), Waist=(-4, 8, 0), Neck=(14, 26, 10), Jaw=(34, 0, 0),
            r=(104, 4, .9), l=(-80, 10, .82), rh=(130, -6, 0), lh=(-50, -8, 0))


def lying(m, t):
    for leg, (x, z) in FEET.items():
        m.step(leg, max(t - .3, 0), t, x * 1.5, z - 1.9 - (.5 if leg == "l" else 0), .9)


def downed():
    m = Clip("downed", 1.5)
    m.keys = [(0, dict(m.stance, **BACK), "linear")]
    m.pose(.6, BACK, Neck=(8, 30, 14), r=(104, 8, .92))
    m.twitch(.9, -24, -20, .08)
    m.pose(1.5, BACK)
    for leg, (x, z) in FEET.items():
        m.feet[leg] = (x * 1.5, z - 1.9)
    return lies(m, 0, .02)


def slammed():
    m = Clip("slammed", .14)
    m.pose(.14, BACK, "out")
    lying(m, .14)
    return lies(m, 0, .12)


def pinned():
    m = Clip("pinned", 1.0, BACK, True)
    m.pose(.25, BACK, "snap", r=(80, 40, .96), Neck=(26, -20, 0), Jaw=(50, 0, 0))
    m.pose(.55, BACK, "snap", l=(-60, 44, .96), Neck=(6, 30, 20), Jaw=(20, 0, 0))
    m.pose(1.0, BACK)
    for leg, (x, z) in FEET.items():
        m.feet[leg] = (x * 1.5, z - 1.9)
    return lies(m, 0, .02)


def death():
    """A last reach to its whole height, then it folds up out of the joints and lies down small."""
    m = Clip("death", 1.7)
    m.pose(.3, TALL, "out", turn=(-12, 8, 4), Waist=(-28, 10, 4), Neck=(-26, 0, 30), r=(60, 70, .98), l=(-108, -10, .96), rh=(40, 84, 0), Jaw=(54, 0, 0))
    m.twitch(.42, 30, -44, .07)
    m.pose(.75, KNEEL, "in", Neck=(-10, 14, 30), Jaw=(30, 0, 0))
    m.pose(1.15, FLAT, "heavy", root=(.3, -2.55, -.4), turn=(68, 8, 30), Waist=(26, 0, 12), Neck=(-40, 30, 40), rg=(0, 0, 0), lg=(0, 0, 0), r=(70, -30, .7), l=(-40, -14, .8), rh=(100, -20, 0), lh=(-20, -16, 0), Jaw=(40, 0, 0))
    m.pose(1.7, FLAT, "out", root=(.3, -2.65, -.4), turn=(70, 8, 32), Waist=(24, 0, 12), Neck=(-34, 30, 42), rg=(0, 0, 0), lg=(0, 0, 0), r=(76, -34, .68), l=(-36, -18, .78), rh=(104, -22, 0), lh=(-18, -18, 0), Jaw=(30, 0, 0))
    return lies(m, .8, 1.15)


def moves():
    return [idle(), walk(), walk("walk_left", (-1, 0)), walk("walk_right", (1, 0)), run(), notice(), up_stare(), home_stare(),
            claw(), pounce(), scream(), stalk(),
            flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
            flinch("hit_heavy_front", (0, 1), True), flinch("hit_heavy_back", (0, -1), True), flinch("hit_heavy_left", (1, 0), True), flinch("hit_heavy_right", (-1, 0), True),
            stagger(), kneel(), rise(), launched(), downed(), slammed(), pinned(), death()]


def gate(clips):
    """No rake with a bent arm: at each hit mark the striking arm reaches 97% or more."""
    bad = []
    for m, hand in [(m, h) for m in clips for h in ({"attack_claw": (("hit1", "Right"), ("hit2", "Left")), "attack_lunge": (("hit1", "Right"), ("hit1", "Left")),
                                                      "attack_quake": (("hit1", "Right"),), "attack_stalk": (("hit1", "Right"),)}.get(m.name, ()),)]:
        frames, _ = RIG.solve(m)
        for mark, side in hand:
            top, mid, end = PIVOT[side + "Shoulder"], PIVOT[side + "Elbow"], PIVOT[side + "Wrist"]
            full = R.size(R.sub(mid, top)) + R.size(R.sub(end, mid))
            at = m.marks[mark]
            parts = RIG.parts(frames[at])
            share = R.size(R.sub(parts[side + "LowerArm"].point(end), parts["UpperTorso"].point(top))) / full
            tip = parts[side + "Hand"].point(RIG.weapons[side.lower()][1])
            print(f"gate {m.name} {mark} {side}: reach {share * 100:.1f}%, claws {-tip[2]:.1f} ahead {tip[0]:.1f} right {tip[1]:.1f} up")
            if share < .97:
                bad.append(f"{m.name} {mark}")
    if bad:
        print("!! bent blows: " + ", ".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    args = sys.argv[1:]
    only = [a for a in args if not a.startswith("-")]
    made = moves()
    gate([m for m in made if not only or m.name in only])
    M.run(RIG, made, args)
