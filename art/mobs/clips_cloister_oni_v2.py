"""The Cloister Oni built again, in motion: a gate guard with a long iron club. Every blow is at full reach, starts in the
hips and drags the club head after it, and carries him forward.

    python3 art/mobs/clips_cloister_oni_v2.py [--dry] [clip names]     after pbr.py cloister_oni_v2

The arms are not written as joint angles. A key says where the hand goes: r and l = (azimuth, elevation, share of the
full reach) from the shoulder, blade = (azimuth, elevation) of the club. Azimuth 0 is ahead, +90 his right. Elevation
over 90 is up and behind, so an overhead is one number falling."""
import math
import sys

import mob_motion as M
import pose_biped as P
import skeleton as S
from skeleton import CF, R

KIND = "cloister_oni_v2"
FEET = {"r": (1.25, -.3), "l": (-1.25, .35)}
RIG = M.Rig(KIND,
            legs={"r": dict(joints=("RightHip", "RightKnee"), foot=(1.36, 0, -.02), pole=(.25, 0, -1)),
                  "l": dict(joints=("LeftHip", "LeftKnee"), foot=(-1.36, 0, -.02), pole=(-.25, 0, -1))},
            weapons={"club": ("Club", (3.02 + .10 * 3.9, 2.18 - .34 * 3.9, -.58 + .87 * 3.9))},
            lag={"Neck": 4})

STAND = dict(root=(0, -.22, .05), turn=(3, 0, 0), Waist=(7, 0, 0), Neck=(-7, 0, 0),
             r=(104, -73, .955), blade=(176, -29, 0), l=(-98, -72, .93))
# frames a channel runs ahead of the hand: the hips start a blow, the chest follows, the club head comes last
LEAD = {"turn": 5, "root": 4, "Waist": 3}
SHARP = ("strike", "heavy", "snap", "linear")


class Clip(M.Clip):
    def value(self, channel, f):
        f += LEAD.get(channel, 0)
        f = f % self.n if self.loop else min(max(f, 0), self.n)
        out = self._curve(channel, f)
        if channel == "Waist":
            for name, at in self.marks.items():
                t = (f - at) / M.FPS
                if name.startswith("hit") and 0 < t < .5:
                    k = math.exp(-t / .11) * math.sin(t * 24)
                    out = (out[0] + 5 * k, out[1] + 3 * k, out[2])
        return out

    def _curve(self, channel, f):
        """Smooth through the keys without overshooting any of them; a strike keeps its own sharp ease."""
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


def way(az, el):
    az, el = math.radians(az), math.radians(el)
    return (math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el))


PIVOT = RIG.pivot
SIDES = {"r": ("RightShoulder", "RightElbow", PIVOT["Grip"], 1), "l": ("LeftShoulder", "LeftElbow", None, -1)}
g = PIVOT["Grip"]
SIDES["l"] = ("LeftShoulder", "LeftElbow", (-g[0], g[1], g[2]), -1)
PARENT = {n: p for n, p, _, _ in RIG.joints}
CLUB_REST = R.unit(R.sub(RIG.weapons["club"][1], PIVOT["Grip"]))


def arm(turns, side, spec, stood):
    upper, lower, end, sx = SIDES[side]
    body = stood[PARENT[upper]]
    top, mid = PIVOT[upper], PIVOT[lower]
    l1, l2 = R.size(R.sub(mid, top)), R.size(R.sub(end, mid))
    start = body.point(top)
    d = way(spec[0], spec[1])
    goal = R.add(start, R.mul(d, (l1 + l2) * min(spec[2], .999)))
    # the elbow goes out, back and down of the chest, whichever of those is not along the arm
    pole = body.rot().turn(R.unit((.7 * sx, -.45, .55)))
    if abs(R.dot(pole, d)) > .9:
        pole = body.rot().turn(R.unit((.4 * sx, -.9, -.1)))
    elbow, reach = P.two_bone(start, goal, l1, l2, pole)
    rest = R.unit((.3 * sx, 0, 1))
    w1 = P.aim(R.sub(mid, top), rest, R.sub(elbow, start), pole)
    w2 = P.aim(R.sub(end, mid), rest, R.sub(reach, elbow), pole)
    turns[upper] = body.rot().inv() * w1
    turns[lower] = w1.inv() * w2
    return w2


def hold_club(turns, w2, az, el):
    """The wrist puts the club where the key says, and higher if its head would go into the floor."""
    hand = RIG.parts(turns)["RightForearm"].point(PIVOT["Grip"])
    least = math.degrees(math.asin(max(-1.0, min(1.0, (.8 - hand[1]) / 3.4))))
    el = (el + 90) % 360 - 90
    el = max(el, least) if el <= 90 else min(el, 180 - least)
    turns["Grip"] = w2.inv() * M._arc(w2.turn(CLUB_REST), way(az, el)) * w2


def keep_out(turns, side, spec, stood):
    """The arm to its place, and higher if it would go into the floor."""
    az, el, ext = spec
    names = ("RightArm", "RightForearm") if side == "r" else ("LeftArm", "LeftForearm")
    for _ in range(40):
        w2 = arm(turns, side, (az, el, ext), stood)
        if RIG.lowest(RIG.parts(turns), list(names)) >= -.1:
            break
        el += 3 if el < 90 else -3
    return w2


def solve_arms(m, frames):
    for f, turns in enumerate(frames):
        stood = RIG.parts(turns)
        w2 = keep_out(turns, "r", m.value("r", f), stood)
        keep_out(turns, "l", m.value("l", f), stood)
        blade = m.value("blade", f)
        hold_club(turns, w2, blade[0], blade[1])


def drape(m, frames):
    """The thighs push the two flaps of the skirt aside, and they are late about it."""
    front, back = [], []
    for turns in frames:
        parts = RIG.parts(turns)
        hips = parts["Hips"]
        swings = []
        for hip, knee in (("RightHip", "RightKnee"), ("LeftHip", "LeftKnee")):
            thigh = parts[RIG.child[hip]]
            line = R.sub(thigh.point(PIVOT[knee]), thigh.point(PIVOT[hip]))
            local = hips.rot().inv().turn(line)
            swings.append(math.atan2(-local[2], -local[1]))
        front.append(max(0.0, max(swings) - .12))
        back.append(max(0.0, -min(swings) - .2))
    n = len(frames)
    at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
    for joint, values, sign in (("SkirtFront", front, -1), ("SkirtBack", back, 1)):
        for f, turns in enumerate(frames):
            a = sum(values[at(f + j)] for j in range(-7, 2)) / 9
            if m.lie:
                a *= 1 - min(max((f - m.lie[0]) / max(m.lie[1] - m.lie[0], 1), 0), 1)
            turns[joint] = S.about((1, 0, 0), -sign * min(a, 1.35))


_solve = RIG.solve


def solve(m):
    frames, slides = _solve(m)
    solve_arms(m, frames)
    drape(m, frames)
    return frames, slides


RIG.solve = solve


# ---------------------------------------------------------------- loops

def clip(name, seconds, loop=False):
    return Clip(name, seconds, STAND, FEET, loop)


def add(base, **change):
    return {k: tuple(a + b for a, b in zip(base.get(k, (0, 0, 0)), change.get(k, (0, 0, 0)))) for k in set(base) | set(change)}


def idle():
    """Heavy breathing, the weight from foot to foot; he hefts the club once and rolls his head."""
    m = clip("idle", 5.0, True)
    m.pose(.8, add(STAND, root=(.4, -.1, 0), turn=(0, -6, -6), Waist=(-5, 4, 3), Neck=(3, 14, 4), l=(0, 6, 0)))
    m.pose(1.6, add(STAND, root=(.1, .05, 0), Waist=(5, 0, 0), Neck=(-3, 0, 0), l=(-8, -3, 0), blade=(4, 2, 0)))
    # the heft
    m.pose(2.2, add(STAND, root=(-.2, -.3, .05), turn=(0, 6, 3), Waist=(4, 10, 0), r=(-14, 6, -.02), blade=(-4, -3, 0)))
    m.pose(2.75, add(STAND, root=(-.35, .02, 0), turn=(0, 4, 4), Waist=(-7, -8, -3), Neck=(-5, -6, -10), r=(-40, 36, -.1), blade=(-18, 66, 0), l=(10, 8, -.04)))
    m.pose(3.35, add(STAND, root=(-.4, -.25, 0), turn=(0, 7, 6), Waist=(6, -4, -5), Neck=(4, -16, 8), r=(-4, -2, 0), blade=(3, 0, 0)))
    m.pose(4.2, add(STAND, root=(-.1, -.02, 0), Waist=(-4, 2, 0), Neck=(-6, -4, -5), l=(6, 4, 0)))
    m.back(5.0)
    return m


def walk():
    """Long heavy paces; the club head scrapes along behind him and the free arm swings."""
    m = clip("walk", 1.3, True)
    T = 1.3
    base = dict(STAND, turn=(7, 0, 0), Waist=(12, 0, 0), Neck=(-14, 0, 0), r=(138, -60, .97), blade=(179, -24, 0), l=(-70, -74, .93))
    m.keys = [(0, dict(m.stance, **add(base, root=(.3, -.3, 0), turn=(0, -11, -6), Waist=(0, 16, 4), Neck=(0, -5, -3), l=(52, 4, 0))), "linear")]
    m.pose(T * .25, add(base, root=(0, .14, 0), Waist=(-4, 0, 0), r=(0, 5, 0)))
    m.pose(T * .5, add(base, root=(-.3, -.3, 0), turn=(0, 11, 6), Waist=(0, -16, -4), Neck=(0, 5, 3), l=(-48, 2, 0), r=(6, -2, 0)))
    m.pose(T * .75, add(base, root=(0, .14, 0), Waist=(-4, 0, 0), r=(0, 5, 0)))
    m.key(T, **dict(m.keys[0][1]))
    return m.gait(T, (0, -1), 4.0, .62, .7)


def run():
    """Bent forward, the club carried high behind his right shoulder, ready to fall."""
    m = clip("run", .72, True)
    T = .72
    base = dict(STAND, turn=(20, 0, 0), Waist=(24, 0, 0), Neck=(-34, 0, 0), r=(100, -18, .72), blade=(172, 36, 0), l=(-60, -55, .8))
    m.keys = [(0, dict(m.stance, **add(base, root=(.22, -.55, 0), turn=(0, -15, -5), Waist=(4, 24, 0), Neck=(0, -8, 0), l=(64, 22, 0))), "linear")]
    m.pose(T * .25, add(base, root=(0, .3, 0), Waist=(-6, 0, 0), blade=(0, 10, 0)))
    m.pose(T * .5, add(base, root=(-.22, -.55, 0), turn=(0, 15, 5), Waist=(4, -24, 0), Neck=(0, 8, 0), l=(-70, -6, 0), blade=(0, -6, 0)))
    m.pose(T * .75, add(base, root=(0, .3, 0), Waist=(-6, 0, 0), blade=(0, 10, 0)))
    m.key(T, **dict(m.keys[0][1]))
    return m.gait(T, (0, -1), 11, .4, 1.25)


def notice():
    """He was waiting. The head comes up, then the whole chest, and the club leaves the ground."""
    m = clip("up", 1.6)
    m.keys = [(0, dict(m.stance, turn=(16, 0, 4), Waist=(30, 0, 0), Neck=(24, -20, 0)), "linear")]
    m.key(.35, "linear")
    m.pose(.55, STAND, "snap", Neck=(-18, 14, 0), Waist=(14, 6, 0))
    m.pose(.95, STAND, "out", root=(0, .05, .2), turn=(-6, 0, 0), Waist=(-22, 0, 0), Neck=(-24, 0, 0), r=(96, -8, .97), blade=(120, 62, 0), l=(-96, -10, .97))
    m.pose(1.2, STAND, "inout", root=(0, -.25, .2), turn=(-7, 0, 0), Waist=(-25, 0, 0), Neck=(-20, -8, 0), r=(98, -5, .97), blade=(128, 66, 0), l=(-98, -6, .97))
    m.back(1.6)
    m.shake(.95, 1.25, 1.8, "Neck", "Waist")
    return m


# ---------------------------------------------------------------- blows

def settle(m, t0, t1, dz):
    m.home(t0, t1, dz, .4)


def swing():
    """Forehand: the club head left far behind his right hip, then all the way round to past his left side."""
    m = clip("attack_swing", 1.6)
    m.pose(.36, STAND, "inout", root=(.35, -.55, .4), turn=(3, -30, -3), Waist=(8, -42, -4), Neck=(-9, 54, 0), r=(122, -4, .9), blade=(158, 12, 0), l=(12, -18, .82))
    m.pose(.53, STAND, "inout", root=(.4, -.78, .48), turn=(3, -38, -3), Waist=(9, -50, -4), Neck=(-9, 66, 0), r=(134, 2, .9), blade=(186, 18, 0), l=(0, -14, .85))
    m.pose(.72, STAND, "strike", root=(-.1, -.8, -.25), turn=(12, 16, 0), Waist=(17, 20, 0), Neck=(-18, -18, 0), r=(4, -15, .995), blade=(10, -12, 0), l=(-128, -28, .96))
    m.pose(.82, STAND, "linear", root=(-.25, -.86, -.3), turn=(13, 30, 4), Waist=(19, 42, 3), Neck=(-18, -46, 0), r=(-52, -18, .99), blade=(-68, -14, 0), l=(-148, -30, .92))
    m.pose(1.06, STAND, "out", root=(-.3, -.98, -.3), turn=(14, 38, 5), Waist=(22, 52, 4), Neck=(-20, -56, 0), r=(-78, -34, .93), blade=(-138, -22, 0), l=(-156, -36, .88))
    m.back(1.6)
    m.step("r", .08, .36, 1.6, .55, .35)
    m.step("l", .5, .7, -1.2, -4.4, .55)
    m.step("r", .56, .8, 1.6, -2.4, .15)
    m.move(.52, .76, 0, -3.5)
    settle(m, 1.1, 1.56, -3.5)
    return m.mark("release", .57).mark("hit1", .72).mark("trail_on", .58).mark("trail_off", .9).mark("recover", .95)


def rend():
    """Two in one: a backhand from across his left side, and out of its end the club goes over his head and down."""
    m = clip("attack_rend", 2.45)
    m.pose(.42, STAND, "inout", root=(-.35, -.6, .35), turn=(5, 28, 3), Waist=(11, 40, 4), Neck=(-10, -48, 0), r=(-58, -6, .86), blade=(-128, 10, 0), l=(-38, -30, .7))
    m.pose(.57, STAND, "inout", root=(-.4, -.82, .42), turn=(5, 36, 3), Waist=(12, 50, 4), Neck=(-10, -60, 0), r=(-68, -2, .87), blade=(-158, 16, 0), l=(-28, -28, .7))
    m.pose(.76, STAND, "strike", root=(.05, -.75, -.2), turn=(11, -14, 0), Waist=(15, -18, 0), Neck=(-16, 16, 0), r=(8, -12, .995), blade=(2, -10, 0), l=(-102, -34, .96))
    m.pose(.98, STAND, "out", root=(.3, -.8, -.15), turn=(8, -34, -4), Waist=(8, -46, -4), Neck=(-10, 52, 0), r=(108, -2, .98), blade=(146, 8, 0), l=(-20, -22, .9))
    # up and over without ever coming back to guard
    m.pose(1.22, STAND, "inout", root=(.2, -.2, .25), turn=(-7, -16, 0), Waist=(-24, -20, 0), Neck=(16, 20, 0), r=(34, 98, .92), blade=(20, 152, 0), l=(-24, 62, .85))
    m.pose(1.32, STAND, "inout", root=(.15, -.35, .3), turn=(-9, -14, 0), Waist=(-28, -18, 0), Neck=(19, 18, 0), r=(24, 112, .92), blade=(14, 174, 0), l=(-18, 72, .85))
    m.pose(1.48, STAND, "strike", root=(0, -.85, -.35), turn=(14, 8, 0), Waist=(25, 10, 0), Neck=(-28, -8, 0), r=(4, -25, .995), blade=(2, -28, 0), l=(-112, -20, .97))
    m.pose(1.6, STAND, "linear", root=(0, -1.0, -.4), turn=(16, 10, 0), Waist=(29, 12, 0), Neck=(-30, -10, 0), r=(2, -36, .99), blade=(0, -34, 0), l=(-134, -24, .95))
    m.pose(1.85, STAND, "out", root=(0, -1.08, -.35), turn=(17, 12, 0), Waist=(30, 14, 0), Neck=(-28, -12, 0), r=(2, -40, .97), blade=(-2, -34, 0), l=(-140, -28, .9))
    m.back(2.45)
    m.step("r", .1, .42, 1.45, .5, .3)
    m.step("r", .56, .8, 1.3, -4.2, .55)
    m.step("l", .6, .86, -1.35, -2.9, .2)
    m.move(.56, .8, 0, -3.5)
    m.step("l", 1.24, 1.46, -1.3, -8.0, .8)
    m.move(1.24, 1.5, 0, -3.5)
    m.step("r", 1.26, 1.52, 1.6, -6.2, .15)
    settle(m, 1.9, 2.4, -7.0)
    return (m.mark("release", .6).mark("hit1", .76).mark("hit2", 1.48).mark("slam2", 1.48).mark("trail_on", .62)
            .mark("trail_off", 1.55).mark("recover", 1.7))


RAISED = dict(STAND, root=(.15, -.2, .4), turn=(-9, -12, 0), Waist=(-24, -16, 0), Neck=(18, 18, 0), r=(20, 108, .9), blade=(12, 160, 0), l=(-28, 66, .86))
DOWN = dict(STAND, root=(.05, -.85, -.35), turn=(15, 9, 0), Waist=(25, 11, 0), Neck=(-28, -9, 0), r=(4, -26, .995), blade=(2, -28, 0), l=(-118, -20, .97))


def overhead(m, up_at, fall, hit, dz):
    """The last part the two smashes share: the step, the fall of the club, the hold in the ground."""
    m.step("l", fall - .08, hit, -1.3, dz - .9, 1.0)
    m.move(fall - .08, hit + .02, 0, dz)
    m.pose(fall, RAISED, "inout", root=(.15, -.5, .5), Waist=(-30, -18, 0), r=(16, 120, .9), blade=(8, 184, 0))
    m.pose(hit, DOWN, "strike")
    m.pose(hit + .12, DOWN, "linear", root=(.05, -1.0, -.38), Waist=(30, 12, 0), r=(2, -37, .99), blade=(0, -34, 0))
    m.pose(hit + .5, DOWN, "out", root=(.05, -1.08, -.32), Waist=(32, 14, 0), r=(2, -40, .97), blade=(-2, -33, 0), l=(-140, -30, .9))
    m.step("r", fall - .06, hit + .06, 1.6, dz + .9, .2)


def smash():
    m = clip("attack_slam", 2.4)
    m.pose(.6, RAISED, "inout")
    m.pose(.8, RAISED, "linear", root=(.15, -.42, .46), turn=(-10, -17, 0), Waist=(-27, -22, 0))
    m.step("r", .1, .52, 1.5, .55, .35)
    overhead(m, .6, .96, 1.12, -3.5)
    m.back(2.4)
    settle(m, 1.8, 2.34, -3.5)
    return m.mark("release", .98).mark("hit1", 1.12).mark("slam1", 1.12).mark("glint1", .6).mark("trail_on", .98).mark("trail_off", 1.18).mark("recover", 1.34)


def delayed():
    """It goes up like the other one and does not come down. He sinks and shakes under it, the foot drags, and only then."""
    m = clip("attack_hold", 3.0)
    m.pose(.55, RAISED, "inout")
    m.step("r", .1, .5, 1.5, .55, .35)
    m.pose(1.0, RAISED, "inout", root=(.2, -.5, .5), turn=(-10, -20, 0), Waist=(-27, -26, 0), Neck=(20, 26, -6), r=(26, 112, .9), blade=(18, 168, 0))
    m.pose(1.42, RAISED, "inout", root=(.25, -.85, .6), turn=(-11, -26, 0), Waist=(-29, -32, 0), Neck=(24, 34, -10), r=(32, 116, .9), blade=(24, 176, 0))
    m.shake(.95, 1.45, 2.2, "Waist", "Neck")
    m.step("l", 1.1, 1.35, -1.3, -.45, .08)
    overhead(m, 1.0, 1.48, 1.63, -4.0)
    m.back(3.0)
    settle(m, 2.35, 2.92, -4.0)
    return m.mark("release", 1.48).mark("hit1", 1.63).mark("slam1", 1.63).mark("glint1", 1.1).mark("trail_on", 1.48).mark("trail_off", 1.68).mark("recover", 1.86)


def leap():
    """He sinks, goes up with the club behind his head, and brings it down with the landing."""
    m = clip("attack_leap", 2.8)
    crouch = dict(STAND, root=(0, -1.5, .4), turn=(18, -10, 0), Waist=(30, -14, 0), Neck=(-34, 14, 0), r=(128, -36, .9), blade=(170, -6, 0), l=(-130, -42, .9))
    m.pose(.5, crouch, "inout")
    m.pose(.7, crouch, "linear", root=(0, -1.75, .5), turn=(21, -14, 0), r=(136, -30, .9))
    m.pose(.95, STAND, "out", root=(0, 2.2, -.3), turn=(2, -6, 0), Waist=(-14, -8, 0), Neck=(2, 8, 0), r=(40, 80, .94), blade=(30, 132, 0), l=(-30, 70, .95))
    m.pose(1.2, RAISED, "inout", root=(.1, 3.4, 0), Waist=(-32, -16, 0), r=(16, 116, .92), blade=(8, 180, 0), l=(-22, 82, .9))
    m.pose(1.45, DOWN, "strike", root=(0, -1.5, -.4))
    m.pose(1.58, DOWN, "linear", root=(0, -1.3, -.35), Waist=(32, 12, 0), r=(2, -37, .99), blade=(0, -34, 0))
    m.pose(2.05, DOWN, "out", root=(0, -1.2, -.3), Waist=(31, 14, 0), r=(2, -40, .97), blade=(-2, -33, 0), l=(-140, -30, .9))
    m.back(2.8)
    for leg, (x, z) in FEET.items():
        first = leg == "l"
        m.step(leg, .72, 1.42 if first else 1.47, x * 1.15, -18 + (-.9 if first else .8), 3.0)
    m.move(.74, 1.45, 0, -18.0)
    settle(m, 2.1, 2.72, -18.0)
    return (m.mark("release", .74).mark("hit1", 1.45).mark("slam1", 1.45).mark("glint1", .5).mark("trail_on", 1.22)
            .mark("trail_off", 1.5).mark("recover", 1.75))


def charge():
    """Behind the bell on his left shoulder, the club dragged behind; at the end he rips it round as he stops."""
    m = clip("attack_charge", 2.7)
    low = dict(STAND, root=(0, -1.0, .1), turn=(20, -30, 0), Waist=(30, -24, -6), Neck=(-32, 48, 0), l=(46, -48, .66), r=(150, -34, .96), blade=(182, -8, 0))
    m.pose(.45, low, "inout", root=(0, -1.05, .6))
    m.pose(.88, low, "inout", root=(0, -1.35, .8), turn=(24, -36, 0), r=(156, -30, .96))
    m.step("r", .15, .45, 1.45, 1.0, .4)
    m.step("l", .6, .82, -1.35, -.7, .1)
    t, leg = .9, "r"
    while t < 1.6:
        x = FEET[leg][0] * .85
        m.step(leg, t, t + .19, x, -1.2, 1.0)
        m.step(leg, t + .19, t + .4, x, 1.0, .05)
        m.pose(t + .09, low, "inout", root=(0, -.65, -.3), r=(146, -26, .96))
        m.pose(t + .19, low, "inout", root=(0, -1.1, -.35), r=(154, -38, .96))
        t, leg = t + .19, "l" if leg == "r" else "r"
    m.pose(1.68, low, "inout", root=(0, -.9, -.2), turn=(14, -38, 0), Waist=(14, -44, 0), r=(132, -2, .92), blade=(176, 14, 0))
    m.pose(1.86, STAND, "strike", root=(0, -.9, -.2), turn=(11, 14, 0), Waist=(16, 18, 0), Neck=(-16, -18, 0), r=(4, -14, .995), blade=(10, -12, 0), l=(-126, -30, .95))
    m.pose(2.05, STAND, "out", root=(-.2, -1.0, -.2), turn=(12, 36, 4), Waist=(20, 50, 3), Neck=(-18, -52, 0), r=(-76, -30, .98), blade=(-130, -22, 0), l=(-150, -34, .9))
    m.back(2.7)
    for i, leg in enumerate(FEET):
        x, z = FEET[leg]
        m.step(leg, 1.66 + .12 * i, 1.84 + .12 * i, x * 1.15, z - (.9 if leg == "l" else -.6), .35)
        m.step(leg, 2.2 + .18 * i, 2.45 + .18 * i, x, z, .35)
    return (m.mark("release", .9).mark("trail_on", .9).mark("trail_off", 2.0).mark("recover", 2.05))


# ---------------------------------------------------------------- defence, hurt, death

GUARD = dict(STAND, root=(0, -.75, .15), turn=(5, 18, 0), Waist=(11, 16, 0), Neck=(2, -28, 0), r=(-22, -30, .68), blade=(-72, 34, 0), l=(14, -16, .72))


def guard():
    m = clip("guard", 1.2)
    m.pose(.16, GUARD, "snap")
    m.pose(.65, GUARD, "inout", root=(0, -.85, .2), Waist=(14, 19, 0))
    m.pose(1.2, GUARD)
    return m


def parry():
    m = clip("parry", .55)
    m.keys = [(0, dict(m.stance, **GUARD), "linear")]
    m.pose(.12, GUARD, "snap", root=(0, -.5, -.35), turn=(8, -8, 0), Waist=(16, -16, 0), r=(16, 4, .92), blade=(38, 44, 0), l=(-70, -10, .9))
    m.pose(.55, GUARD)
    return m


def flinch(name, at, heavy=False):
    """at: (x, z) where the blow throws him, +x his right, +z back."""
    dx, dz = at
    m = clip(name, 1.0 if heavy else .48)
    k = 1.0 if heavy else .72
    m.pose(.09, STAND, "snap", turn=(3 - 20 * dz * k, -18 * dx * k, -12 * dx * k), Waist=(7 - 34 * dz * k, -28 * dx * k, -18 * dx * k),
           Neck=(-7 - 40 * dz * k + (18 if dx else 0), 34 * dx * k, -22 * dx * k), root=(.55 * dx * k, -.22 - .45 * k, .05 + .7 * dz * k),
           l=(-98 + 30 * dx, -72 + 60 * k, .97), r=(104 + 20 * dx, -73 + 34 * k, .96), blade=(176 + 24 * dx, -29 + 40 * k, 0))
    if heavy:
        leg = "r" if dx >= 0 else "l"
        x, z = FEET[leg]
        m.step(leg, .08, .34, x + .8 * dx, z + 1.5 * dz, .6)
        m.pose(.38, STAND, "out", turn=(3 - 8 * dz, -10 * dx, -6 * dx), Waist=(14 - 6 * dz, -16 * dx, -10 * dx), Neck=(10, 14 * dx, -8 * dx),
               root=(.4 * dx, -1.05, .05 + .6 * dz), l=(-70, -62, .9), r=(108, -60, .97))
        m.step(leg, .62, .92, x, z, .35)
    else:
        m.pose(.2, STAND, "out", turn=(3 - 9 * dz, -8 * dx, -5 * dx), Waist=(7 - 14 * dz, -12 * dx, -8 * dx), root=(.25 * dx, -.5, .05 + .35 * dz),
               l=(-98, -48, .95))
    m.back(m.n / M.FPS)
    return m


KNEEL = dict(STAND, root=(0, -1.55, .2), turn=(14, -6, 0), Waist=(26, -6, 4), Neck=(14, 0, -12), r=(74, -46, .9), blade=(96, 62, 0), l=(-40, -66, .9))
KFEET = {"r": (1.4, -1.1), "l": (-1.3, 1.6)}


def kneel():
    m = clip("kneel", 4.0)
    m.pose(.36, KNEEL, "in")
    for leg, (x, z) in KFEET.items():
        m.step(leg, .03, .32, x, z, .3)
    m.pose(.55, KNEEL, "out", root=(0, -1.75, .2), Waist=(36, -6, 4))
    for i in range(1, 8):
        m.pose(.55 + i * .49, KNEEL, "inout", Waist=(27 - 9 * (i % 2), -6, 4), Neck=(14 - 10 * (i % 2), 10 * (i % 2), -12), root=(0, -1.55 - .1 * (i % 2), .2))
    return m.mark("fall1", .36)


def rise():
    m = Clip("rise", 1.1, STAND, KFEET)
    m.keys = [(0, dict(m.stance, **KNEEL), "linear")]
    m.pose(.2, KNEEL, "inout", root=(0, -1.7, .2))
    m.pose(.6, STAND, "inout", root=(0, -.9, .1), Waist=(32, 0, 0), r=(90, -54, .92), blade=(130, 8, 0))
    m.pose(.84, STAND, "out", root=(0, -.05, .1), Waist=(-16, 0, 0), Neck=(-22, 0, 0), l=(-100, -30, .97), r=(100, -40, .97))
    m.back(1.1)
    for leg, (x, z) in FEET.items():
        m.step(leg, .35 if leg == "r" else .55, .6 if leg == "r" else .85, x, z, .4)
    return m


def launched():
    m = clip("launched", 1.0)
    m.pose(.2, STAND, "out", turn=(-32, -8, 10), Waist=(-24, 0, 0), Neck=(-30, 0, 0), root=(0, .5, .4), r=(112, 34, .97), blade=(130, 70, 0), l=(-106, 46, .97))
    m.pose(1.0, STAND, "linear", turn=(-46, -8, 12), Waist=(-18, 0, 0), Neck=(-16, 0, 0), root=(0, .4, .4), r=(132, 20, .95), blade=(160, 40, 0), l=(-130, 24, .95))
    for leg, (x, z) in FEET.items():
        m.step(leg, .02, 1.0, x, z - 1.3, 1.5)
    return m


def death():
    """The blow rocks him back, the club falls behind, the knees go, and the whole weight comes down on his face."""
    m = clip("death", 2.0)
    m.pose(.28, STAND, "out", turn=(-10, 10, 0), Waist=(-24, 12, 0), Neck=(-36, 0, 10), root=(.1, -.2, .7), r=(128, -24, .97), blade=(170, -12, 0), l=(-70, 6, .97))
    m.pose(.62, STAND, "inout", turn=(-4, 6, 0), Waist=(-8, 4, 0), Neck=(8, -12, 0), root=(.1, -.7, .5), r=(120, -58, .97), blade=(172, -16, 0), l=(-88, -60, .9))
    m.pose(.98, KNEEL, "in", Neck=(32, 0, -14), r=(100, -66, .97), blade=(150, -18, 0))
    for leg, (x, z) in KFEET.items():
        m.step(leg, .3 if leg == "l" else .5, .72 if leg == "l" else .92, x, z, .3)
    m.pose(1.14, KNEEL, "inout", Waist=(14, -6, 8), r=(98, -70, .97), blade=(146, -18, 0))
    m.pose(1.55, STAND, "heavy", root=(.1, -2.6, -1.1), turn=(66, -6, 8), Waist=(22, 0, 0), Neck=(-32, 28, 0), r=(62, -22, .97), blade=(88, -12, 0), l=(-58, -20, .97))
    m.pose(1.68, STAND, "out", root=(.1, -2.48, -1.1), turn=(61, -6, 8), Waist=(18, 0, 0), Neck=(-22, 28, 0), r=(64, -24, .97), blade=(92, -12, 0), l=(-60, -22, .97))
    m.pose(2.0, STAND, "inout", root=(.1, -2.6, -1.1), turn=(65, -6, 8), Waist=(21, 0, 0), Neck=(-26, 30, 0), r=(62, -23, .97), blade=(90, -12, 0), l=(-58, -21, .97))
    m.down(1.14, 1.55)
    return m.mark("fall1", 1.55)


def moves():
    return [idle(), walk(), run(), notice(), swing(), rend(), smash(), delayed(), leap(), charge(), guard(), parry(),
            flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
            flinch("stagger", (0, 1), True), kneel(), rise(), launched(), death()]


def gate(clips):
    """No blow with a bent arm: at each hit mark and the six frames after it, reach 97% or more; at the mark itself the
    club within 40 degrees of the arm."""
    top, mid, end = PIVOT["RightShoulder"], PIVOT["RightElbow"], PIVOT["Grip"]
    full = R.size(R.sub(mid, top)) + R.size(R.sub(end, mid))
    bad = []
    for m in clips:
        if not m.name.startswith("attack_"):
            continue
        frames, _ = RIG.solve(m)
        for name, at in sorted(m.marks.items()):
            if not name.startswith("hit"):
                continue
            worst, off = 1.0, 0
            for f in range(at, min(at + 7, m.n + 1)):
                parts = RIG.parts(frames[f])
                shoulder = parts["Chest"].point(top)
                hand = parts["RightForearm"].point(end)
                worst = min(worst, R.size(R.sub(hand, shoulder)) / full)
                if f == at:
                    a = R.unit(R.sub(hand, shoulder))
                    b = R.unit(R.sub(parts["Club"].point(RIG.weapons["club"][1]), hand))
                    off = math.degrees(math.acos(max(-1, min(1, R.dot(a, b)))))
                    tip = parts["Club"].point(RIG.weapons["club"][1])
            gone = m.gone(at)
            print(f"gate {m.name} {name}: reach {worst * 100:.1f}% arm to club {off:.0f} deg, head {-tip[2]:.1f} ahead {tip[1]:.1f} up")
            if worst < .97 or off > 40:
                bad.append(f"{m.name} {name}")
    if bad:
        print("!! bent blows: " + ", ".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    args = sys.argv[1:]
    made = moves()
    gate([m for m in made if not [a for a in args if not a.startswith("-")] or m.name in args])
    M.run(RIG, made, args)
