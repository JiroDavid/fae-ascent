"""The motion of the Cloister Oni: a heavy guard who drags his club and puts his whole back into it.

    python3 art/mobs/clips_cloister_oni.py [--dry] [clip names]     after pbr.py cloister_oni"""
import math
import sys

import mob_motion as M
import skeleton as S
from skeleton import CF, R

FEET = {"r": (1.2, -.35), "l": (-1.2, .3)}
RIG = M.Rig("cloister_oni",
            legs={"r": dict(joints=("RightHip", "RightKnee"), foot=(1.12, 0, -.05), pole=(.25, 0, -1)),
                  "l": dict(joints=("LeftHip", "LeftKnee"), foot=(-1.12, 0, -.05), pole=(-.25, 0, -1))},
            weapons={"club": ("Club", (3.03, .5, 2.25))},
            lag={"Neck": 4},
            clear=(("RightShoulder", ("RightArm", "RightForearm"), .2), ("LeftShoulder", ("LeftArm", "LeftForearm"), .2)))

# angles: the chest and hips lean forward with +pitch, arms swing forward with -pitch. +roll takes the right arm out,
# -roll the left one. The club hangs back and down: Grip -57 points it straight down, +33 straight back
STAND = dict(root=(0, -.16, .05), turn=(2, 0, 0), Waist=(4, 0, 0), Neck=(-4, 0, 0), RightShoulder=(4, 0, 5), RightElbow=(-8, 0, 0),
             Grip=(0, 0, 0), LeftShoulder=(-6, 0, -7), LeftElbow=(-18, 0, 0))


def clip(name, seconds, loop=False, stance=STAND):
    return M.Clip(name, seconds, stance, FEET, loop)


def add(base, **change):
    return {k: tuple(a + b for a, b in zip(base.get(k, (0, 0, 0)), change.get(k, (0, 0, 0)))) for k in set(base) | set(change)}


def idle():
    """From one foot to the other, slowly, the club head resting on the ground behind him."""
    m = clip("idle", 4.0, True)
    m.pose(1.0, add(STAND, root=(.46, -.1, 0), turn=(0, -7, -8), Waist=(-2, 5, 5), Neck=(2, 10, 3), LeftShoulder=(-3, 0, -3), Grip=(4, 0, 0)))
    m.pose(2.0, add(STAND, root=(0, .02, 0), Waist=(4, 0, 0), Neck=(-4, 0, 0), RightElbow=(-4, 0, 0)))
    m.pose(3.0, add(STAND, root=(-.46, -.1, 0), turn=(0, 7, 8), Waist=(-2, -5, -5), Neck=(2, -12, -3), LeftShoulder=(3, 0, 0)))
    m.back(4.0)
    return m


def walk(name="walk", seconds=1.3, speed=4.0, lean=6, high=.55, duty=.6, arm=22):
    m = clip(name, seconds, True)
    T = seconds
    base = add(STAND, turn=(lean * .5, 0, 0), Waist=(lean * .5, 0, 0), Neck=(-lean * .6, 0, 0))
    m.keys = [(0, dict(m.stance, **add(base, root=(.16, -.12, 0), turn=(0, -7, -4), Waist=(0, 9, 2), LeftShoulder=(-arm, 0, 0), RightShoulder=(arm * .5, 0, 0))), "linear")]
    m.pose(T * .25, add(base, root=(0, .08, 0), RightShoulder=(0, 0, 0)))
    m.pose(T * .5, add(base, root=(-.16, -.12, 0), turn=(0, 7, 4), Waist=(0, -9, -2), LeftShoulder=(arm, 0, 0), RightShoulder=(-arm * .5, 0, 0), Grip=(4, 0, 0)))
    m.pose(T * .75, add(base, root=(0, .08, 0)))
    m.key(T, **dict(m.keys[0][1]))
    return m.gait(seconds, (0, -1), speed, duty, high)


def run():
    return walk("run", .72, 11, lean=28, high=1.0, duty=.4, arm=46)


def notice():
    m = clip("up", 1.4)
    m.keys = [(0, dict(m.stance, turn=(16, 0, 4), Waist=(20, 0, 0), Neck=(26, -20, 0)), "linear")]
    m.key(.4, "linear")
    m.key(.55, "snap", Neck=(-20, 14, 0), Waist=(-6, 6, 0), turn=(-2, 0, 0))
    m.hold(.95)
    m.back(1.4)
    return m


def sweep():
    """Drawn far round behind him on his right, then all the way across at the height of your ribs."""
    m = clip("attack_swing", 1.6)
    m.pose(.46, STAND, "out", root=(.25, -.45, .25), turn=(4, -30, -3), Waist=(8, -38, -4), Neck=(-6, 50, 0), RightShoulder=(-58, -40, 62),
           RightElbow=(-22, 0, 0), Grip=(-22, 0, 0), LeftShoulder=(-60, 0, -26), LeftElbow=(-40, 0, 0))
    m.step("r", .1, .42, 1.45, .45, .35)
    m.hold(.60, turn=(4, -34, -3), Waist=(8, -42, -4))
    m.step("l", .6, .72, -1.2, -.95, .4)
    m.move(.62, .74, 0, -2.0)
    m.key(.72, "strike", root=(0, -.55, -.2), turn=(10, 6, 0), Waist=(16, 8, 0), Neck=(-14, -6, 0), RightShoulder=(-76, 24, 30),
          RightElbow=(-8, 0, 0), Grip=(-64, 0, 0), LeftShoulder=(20, 0, -44))
    m.key(.88, "out", root=(-.2, -.6, -.2), turn=(12, 34, 4), Waist=(18, 40, 3), Neck=(-12, -46, 0), RightShoulder=(-70, 58, 14),
          RightElbow=(-28, 0, 0), Grip=(-40, 0, 0), LeftShoulder=(34, 0, -34))
    m.hold(1.05)
    m.back(1.6)
    m.home(1.08, 1.54, -2.0, .35)
    return m.mark("release", .62).mark("hit1", .72).mark("trail_on", .6).mark("trail_off", .88).mark("recover", .95)


RAISED = dict(STAND, root=(.1, -.1, .35), turn=(-8, -10, 0), Waist=(-18, -12, 0), Neck=(16, 14, 0), RightShoulder=(-168, 0, 16),
              RightElbow=(-34, 0, 0), Grip=(-92, 0, 0), LeftShoulder=(-72, 0, -34), LeftElbow=(-44, 0, 0))
DOWN = dict(STAND, root=(.05, -.95, -.45), turn=(22, 6, 0), Waist=(30, 8, 0), Neck=(-34, -6, 0), RightShoulder=(-66, 0, -4),
            RightElbow=(-10, 0, 0), Grip=(-92, 0, 0), LeftShoulder=(34, 0, -40), LeftElbow=(-24, 0, 0))


def smash():
    m = clip("attack_slam", 2.3)
    m.pose(.55, RAISED, "out")
    m.step("r", .1, .5, 1.3, .3, .3)
    m.hold(.96, turn=(-10, -12, 0), Waist=(-22, -14, 0))
    m.step("l", .9, 1.06, -1.15, -1.0, .5)
    m.move(.96, 1.1, 0, -1.8)
    m.pose(1.1, DOWN, "heavy")
    m.pose(1.22, DOWN, "out", root=(.05, -1.06, -.45), Waist=(34, 8, 0))
    m.hold(1.65)
    m.back(2.3)
    m.home(1.7, 2.22, -1.8, .35)
    return m.mark("release", .98).mark("hit1", 1.1).mark("slam1", 1.1).mark("glint1", .55).mark("trail_on", .98).mark("trail_off", 1.14).mark("recover", 1.3)


def delayed():
    """It goes up like the other one and then does not come down. He trembles under the weight, sinks, and only then."""
    m = clip("attack_hold", 2.9)
    m.pose(.55, RAISED, "out")
    m.step("r", .1, .5, 1.3, .3, .3)
    m.key(1.0, "inout", Waist=(-24, -18, 0), turn=(-10, -14, 0), RightShoulder=(-176, 0, 20), Grip=(-112, 0, 0))
    m.key(1.45, "inout", root=(.1, -.5, .4), Neck=(22, 22, -8), Waist=(-26, -20, 0))
    m.shake(.95, 1.45, 1.6, "RightShoulder", "RightElbow", "Waist")
    m.step("l", 1.4, 1.54, -1.15, -1.15, .6)
    m.move(1.46, 1.6, 0, -2.2)
    m.pose(1.6, DOWN, "heavy")
    m.pose(1.72, DOWN, "out", root=(.05, -1.12, -.45), Waist=(36, 8, 0))
    m.hold(2.2)
    m.back(2.9)
    m.home(2.25, 2.8, -2.2, .35)
    return m.mark("release", 1.47).mark("hit1", 1.6).mark("slam1", 1.6).mark("glint1", 1.1).mark("trail_on", 1.47).mark("trail_off", 1.63).mark("recover", 1.8)


def charge():
    """Shoulder down and head behind it, the club trailing."""
    m = clip("attack_charge", 2.6)
    low = dict(STAND, root=(0, -.85, .1), turn=(16, 34, 0), Waist=(26, 20, 6), Neck=(-22, -44, 0), LeftShoulder=(20, 0, -20),
               LeftElbow=(-96, 0, 0), RightShoulder=(34, 0, 6), RightElbow=(-6, 0, 0), Grip=(-62, 0, 0))
    m.pose(.5, low, "out", root=(0, -.9, .55))
    m.step("r", .15, .45, 1.35, .9, .35)
    m.hold(.9, root=(0, -1.0, .65))
    # running: the feet alternate under him while the server carries him
    t, leg = .9, "r"
    while t < 1.74:
        x = FEET[leg][0] * .85
        m.step(leg, t, t + .2, x, -1.0, .8)
        m.step(leg, t + .2, t + .42, x, .9, .05)
        m.pose(t + .1, low, root=(0, -.62, -.15), RightShoulder=(24, 0, 6))
        m.pose(t + .21, low, root=(0, -.95, -.2), RightShoulder=(42, 0, 8))
        t, leg = t + .21, "l" if leg == "r" else "r"
    m.pose(2.0, low, "out", turn=(2, 20, -8), Waist=(10, 6, 0), root=(0, -.7, .3))
    m.back(2.6)
    for i, leg in enumerate(FEET):
        x, z = FEET[leg]
        m.step(leg, 1.86 + .2 * i, 2.08 + .2 * i, x, z, .3)
    return m.mark("release", .9).mark("trail_on", .9).mark("trail_off", 1.75).mark("recover", 1.8)


# the club crossed before him, both fists low, the head behind it
GUARD = dict(STAND, root=(0, -.55, .15), turn=(4, 16, 0), Waist=(8, 14, 0), Neck=(6, -24, 0), RightShoulder=(-72, 56, 6),
             RightElbow=(-62, 0, 0), Grip=(-168, 0, 0), LeftShoulder=(-84, -34, -12), LeftElbow=(-58, 0, 0))


def guard():
    m = clip("guard", 1.2)
    m.pose(.18, GUARD, "snap")
    m.pose(.7, GUARD, root=(0, -.62, .15), Waist=(10, 16, 0))
    m.hold(1.2)
    return m


def parry():
    m = clip("parry", .5)
    m.keys = [(0, dict(m.stance, **GUARD), "linear")]
    m.pose(.1, GUARD, "snap", root=(0, -.4, -.25), Waist=(14, -6, 0), RightShoulder=(-96, 40, 10), LeftShoulder=(-100, -20, -14))
    m.pose(.5, GUARD)
    return m


def flinch(name, way, heavy=False):
    """way: (x, z) where the blow throws him, +x his right, +z back."""
    dx, dz = way
    m = clip(name, .9 if heavy else .4)
    k = 1.0 if heavy else .6
    m.key(.08, "snap", turn=(2 - 16 * dz * k, -14 * dx, -10 * dx * k), Waist=(4 - 26 * dz * k, -22 * dx * k, -14 * dx * k),
          Neck=(-4 - 34 * dz * k + (14 if dx else 0), 26 * dx * k, -18 * dx * k), root=(.45 * dx * k, -.4 * k - .16, .05 + .5 * dz * k),
          LeftShoulder=(-6 - 36 * k, 0, -7 - 40 * k), LeftElbow=(-18 - 30 * k, 0, 0), RightShoulder=(4 - 20 * k, 0, 5 + 30 * k))
    if heavy:
        x, z = FEET["r" if dx >= 0 else "l"]
        m.step("r" if dx >= 0 else "l", .08, .32, x + .6 * dx, z + 1.0 * dz, .45)
        m.key(.34, "out", Waist=(4 - 20 * dz, -14 * dx, -9 * dx), root=(.3 * dx, -.75, .05 + .4 * dz))
        m.step("r" if dx >= 0 else "l", .56, .84, x, z, .3)
    else:
        m.hold(.17)
    m.back(m.n / M.FPS)
    return m


KNEEL = dict(STAND, root=(0, -1.45, .2), turn=(12, -6, 0), Waist=(22, -6, 4), Neck=(14, 0, -10), RightShoulder=(-46, 0, 14),
             RightElbow=(-20, 0, 0), Grip=(-30, 0, 0), LeftShoulder=(-30, 0, -22), LeftElbow=(-34, 0, 0))
KFEET = {"r": (1.3, -1.0), "l": (-1.25, 1.5)}


def kneel():
    m = clip("kneel", 4.0)
    m.pose(.36, KNEEL, "in")
    for leg, (x, z) in KFEET.items():
        m.step(leg, .03, .32, x, z, .3)
    m.pose(.55, KNEEL, "out", root=(0, -1.6, .2), Waist=(30, -6, 4))
    for i in range(1, 8):
        m.pose(.55 + i * .49, KNEEL, "inout", Waist=(22 - 7 * (i % 2), -6, 4), Neck=(14 - 8 * (i % 2), 8 * (i % 2), -10), root=(0, -1.45 - .08 * (i % 2), .2))
    return m.mark("fall1", .36)


def rise():
    m = M.Clip("rise", 1.0, STAND, KFEET)
    m.keys = [(0, dict(m.stance, **KNEEL), "linear")]
    m.hold(.18)
    m.key(.55, "in", root=(0, -.9, .1), Waist=(28, 0, 0), RightShoulder=(-20, 0, 12))
    m.back(1.0, "out")
    for leg, (x, z) in FEET.items():
        m.step(leg, .35 if leg == "r" else .55, .6 if leg == "r" else .85, x, z, .35)
    return m


def launched():
    m = clip("launched", 1.0)
    m.key(.2, "out", turn=(-30, -6, 8), Waist=(-18, 0, 0), Neck=(-24, 0, 0), root=(0, .4, .3), RightShoulder=(-120, 0, 44),
          LeftShoulder=(-96, 0, -54), LeftElbow=(-30, 0, 0))
    m.hold(1.0, turn=(-40, -6, 10))
    for leg, (x, z) in FEET.items():
        m.step(leg, .02, 1.0, x, z - 1.1, 1.3)
    return m


def death():
    """The knees go first, then the whole weight of him comes down on his face."""
    m = clip("death", 1.6)
    m.key(.24, "out", Waist=(-16, 8, 0), Neck=(-30, 0, 8), RightShoulder=(14, 0, 30), LeftShoulder=(-20, 0, -34))
    m.pose(.62, KNEEL, "in", Neck=(30, 0, -12))
    for leg, (x, z) in KFEET.items():
        m.step(leg, .1, .5, x, z, .25)
    m.hold(.74, Waist=(14, -6, 8))
    m.key(1.18, "heavy", root=(.1, -2.45, -1.0), turn=(62, -6, 8), Waist=(24, 0, 0), Neck=(-30, 26, 0), RightShoulder=(-112, 0, 56),
          RightElbow=(-24, 0, 0), Grip=(-40, 0, 0), LeftShoulder=(-96, 0, -60), LeftElbow=(-30, 0, 0))
    m.hold(1.6)
    m.down(.74, 1.18)
    return m.mark("fall1", 1.18)


def moves():
    return [idle(), walk(), run(), notice(), sweep(), smash(), delayed(), charge(), guard(), parry(),
            flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
            flinch("stagger", (0, 1), True), kneel(), rise(), launched(), death()]


TIP = (3.03, .5, 2.25)


def carry(m, frames, depth=.12):
    """The club head lies on the ground and never goes into it: the wrist gives. mob_motion's own lift measures the
    butt of a long weapon, so the club is held up here by its head."""
    grip, parent = RIG.pivot["Grip"], next(p for n, p, _, _ in RIG.joints if n == "Grip")

    def swung(turns, a):
        stood = RIG.parts(turns)
        body = stood[parent]
        way = R.sub(stood["Club"].point(TIP), body.point(grip))
        axis = R.cross(way, (0, 1, 0))
        if a == 0 or R.size(axis) < 1e-4:
            return turns.get("Grip") or CF()
        return body.rot().inv() * S.about(R.unit(axis), a) * body.rot() * (turns.get("Grip") or CF())
    need = []
    for turns in frames:
        a = 0.0
        while a < 2.6 and RIG.lowest(RIG.parts({**turns, "Grip": swung(turns, a)}), ["Club"]) < -depth:
            a += .04
        need.append(a)
    n = len(frames)
    at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
    wide = [max(need[at(i + j)] for j in range(-3, 4)) for i in range(n)]
    for f in range(n):
        a = max(sum(wide[at(f + j)] for j in range(-3, 4)) / 7, need[f])
        if a > 0:
            frames[f]["Grip"] = swung(frames[f], a)


def drape(solve):
    """The thighs push the two flaps of the skirt aside, and they are a little late about it."""
    sides = (("RightHip", "RightKnee"), ("LeftHip", "LeftKnee"))

    def solved(m):
        frames, slides = solve(m)
        front, back = [], []
        for turns in frames:
            parts = RIG.parts(turns)
            hips = parts["Hips"]
            swings = []
            for hip, knee in sides:
                thigh = parts[RIG.child[hip]]
                way = R.sub(thigh.point(RIG.pivot[knee]), thigh.point(RIG.pivot[hip]))
                local = hips.rot().inv().turn(way)
                swings.append(math.atan2(-local[2], -local[1]))
            front.append(max(0.0, max(swings) - .12))
            back.append(max(0.0, -min(swings) - .2))
        carry(m, frames)
        n = len(frames)
        at = (lambda i: i % (n - 1)) if m.loop else (lambda i: min(max(i, 0), n - 1))
        for joint, values, sign in (("SkirtFront", front, -1), ("SkirtBack", back, 1)):
            for f, turns in enumerate(frames):
                a = sum(values[at(f + j)] for j in range(-6, 3)) / 9
                if m.lie:
                    # lying, the flaps lie along him
                    a *= 1 - min(max((f - m.lie[0]) / max(m.lie[1] - m.lie[0], 1), 0), 1)
                turns[joint] = S.about((1, 0, 0), -sign * min(a, 1.35))
        return frames, slides
    return solved


RIG.solve = drape(RIG.solve)

if __name__ == "__main__":
    M.run(RIG, moves(), sys.argv[1:])
