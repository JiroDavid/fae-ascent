"""The motion of the Needle Drone: a soldier. Stiff, upright, quick, everything the same length every time.

    python3 art/mobs/clips_needle_drone.py [--dry] [clip names]"""
import sys

import mob_motion as M

FEET = {"r": (.95, .35), "l": (-.95, .35)}
RIG = M.Rig("needle_drone",
            legs={"r": dict(joints=("RightHip", "RightKnee"), foot=(.95, .42, .35)), "l": dict(joints=("LeftHip", "LeftKnee"), foot=(-.95, .42, .35))},
            weapons={"lance": ("Lance", (1.55, 2.55, -3.9)), "tail": ("Tail1", (0, 4.35, 1.15))},
            lag={"Tail1": 5, "Neck": 3},
            clear=(("RightElbow", ("Lance",), .1), ("Tail1", ("Tail1",), .1)))

STAND = dict(root=(0, -.12, 0), turn=(6, 8, 0), Waist=(4, 0, 0), Neck=(-4, -8, 0), RightShoulder=(-6, 4, 6), RightElbow=(-4, 0, 0),
             LeftShoulder=(-18, 0, -10), Tail1=(0, 0, 0), RightWing=(0, 0, 0), LeftWing=(0, 0, 0))
OPEN = dict(RightWing=(62, 20, 46), LeftWing=(62, -20, -46))


def clip(name, seconds, loop=False):
    return M.Clip(name, seconds, STAND, FEET, loop)


def add(base, **change):
    return {k: tuple(a + b for a, b in zip(base.get(k, (0, 0, 0)), change.get(k, (0, 0, 0)))) for k in set(base) | set(change)}


def idle():
    m = clip("idle", 2.8, True)
    m.pose(1.2, add(STAND, root=(0, -.06, 0), Waist=(2, 0, 0), Tail1=(6, 0, 0)))
    # the head snaps round, waits, snaps back
    m.key(1.32, "snap", Neck=(-4, 34, 10))
    m.hold(1.9)
    m.key(2.02, "snap", Neck=(-4, -8, 0))
    m.back(2.8)
    return m


def walk(name="walk", seconds=.8, speed=5.0, duty=.58, high=.55, lean=6):
    m = clip(name, seconds, True)
    T = seconds
    for i, side in ((1, 1), (3, -1)):
        m.pose(T * i / 4, STAND, turn=(lean, 8 + 5 * side, 3 * side), root=(.08 * side, -.2, 0), RightShoulder=(-6 + 10 * side, 4, 6), Tail1=(-5, 6 * side, 0))
        m.pose(T * (i + 1) / 4, STAND, turn=(lean, 8, 0))
    m.keys[0] = (0, dict(m.keys[0][1], turn=(lean, 8, 0)), "linear")
    return m.gait(seconds, (0, -1), speed, duty, high)


def run():
    m = walk("run", .56, 14, .3, 1.0, 24)
    m.keys = [(f, dict(s, RightShoulder=(34, 6, 16), RightElbow=(-24, 0, 0), Tail1=(-24, 0, 0), **OPEN), e) for f, s, e in m.keys]
    m.shake(0, .56, 9, "RightWing", "LeftWing")
    return m


def notice():
    m = clip("up", 1.4)
    m.keys = [(0, dict(m.stance, turn=(22, 8, 0), root=(0, -.5, .1), Neck=(24, -8, 0)), "linear")]
    m.key(.2, "linear")
    m.key(.3, "snap", Neck=(-18, -34, 12))
    m.hold(.6)
    m.key(.72, "snap", turn=(-6, 8, 0), root=(0, .05, 0), Neck=(-6, -8, 0), RightShoulder=(-40, 14, 10), RightElbow=(-28, 0, 0), **OPEN)
    m.shake(.72, 1.05, 8, "RightWing", "LeftWing")
    m.hold(1.05)
    m.back(1.4)
    return m.mark("buzz1", .72)


def lance():
    m = clip("attack_lance", 2.0)
    drawn = dict(STAND, root=(.05, -.45, .5), turn=(2, -34, -3), Waist=(2, -14, 0), Neck=(-4, 40, 6), RightShoulder=(62, 12, 16),
                 RightElbow=(-66, 0, 0), LeftShoulder=(-60, 0, -26), Tail1=(14, 0, 0))
    m.pose(.36, drawn, "out")
    m.step("r", .08, .3, 1.05, .95, .4)
    m.hold(.66, root=(.05, -.55, .6))
    m.step("l", .64, .74, -.85, -.9, .35)
    m.move(.66, .76, 0, -1.2)
    m.key(.76, "strike", root=(0, -.3, -.4), turn=(14, 30, 4), Waist=(12, 16, 0), Neck=(-20, -34, 0), RightShoulder=(-104, 14, 0),
          RightElbow=(48, 0, 0), LeftShoulder=(36, 0, -34), Tail1=(-20, 0, 0))
    m.key(.86, "out", root=(0, -.35, -.5))
    m.hold(1.25)
    m.back(2.0)
    m.home(1.35, 1.9, -1.2, .4)
    return m.mark("release", .66).mark("glint1", .3).mark("hit1", .76).mark("trail_on", .66).mark("trail_off", .84).mark("recover", .95)


def hop():
    """The wings buzz, and it is in the air coming down on you."""
    m = clip("attack_hop", 2.4)
    crouch = dict(STAND, root=(0, -1.0, .2), turn=(24, 8, 0), Neck=(-30, -8, 0), RightShoulder=(30, 8, 20), RightElbow=(-40, 0, 0),
                  Tail1=(-22, 0, 0), **OPEN)
    m.pose(.42, crouch, "out")
    m.shake(.2, 1.25, 10, "RightWing", "LeftWing")
    m.hold(.74, root=(0, -1.15, .2))
    air = dict(STAND, root=(0, 2.1, -.2), turn=(16, 8, 0), Neck=(10, -8, 0), RightShoulder=(-118, 8, 14), RightElbow=(-10, 0, 0),
               LeftShoulder=(-60, 0, -40), Tail1=(20, 0, 0), **OPEN)
    m.pose(.98, air, "out")
    for leg, (x, z) in FEET.items():
        m.step(leg, .76, 1.17 if leg == "r" else 1.14, x, z - 7.0 + (-.5 if leg == "l" else .2), 2.6)
    m.move(.76, 1.16, 0, -7.0)
    m.pose(1.1, air, "linear", root=(0, 1.9, -.3))
    m.pose(1.19, dict(STAND, **OPEN), "strike", root=(0, -.95, -.5), turn=(30, 18, 0), Waist=(16, 8, 0), Neck=(-38, -18, 0),
           RightShoulder=(-46, 14, 0), RightElbow=(42, 0, 0), LeftShoulder=(30, 0, -40), Tail1=(-30, 0, 0))
    m.key(1.3, "out", root=(0, -1.15, -.55))
    m.hold(1.75)
    m.back(2.4)
    m.home(1.8, 2.3, -7.0, .4)
    return m.mark("release", .76).mark("buzz1", .2).mark("hit1", 1.19).mark("trail_on", 1.05).mark("trail_off", 1.25).mark("recover", 1.4)


def tail():
    """It turns side on and waits, then the whole of it goes round with the tail at your shins."""
    m = clip("attack_tail", 2.3)
    side = dict(STAND, root=(0, -.85, 0), turn=(-4, 86, 0), Neck=(-8, -70, 0), RightShoulder=(20, 0, 34), LeftShoulder=(-30, 0, -40), Tail1=(-46, 24, 0))
    m.pose(.36, side, "out")
    m.step("r", .08, .3, .2, -.95, .4)
    m.step("l", .14, .38, -.2, 1.0, .4)
    m.hold(.72, root=(0, -.95, 0), turn=(-4, 74, 0))
    m.key(.86, "strike", turn=(-8, 270, 0), Tail1=(-52, -20, 0), Neck=(-8, 40, 0), root=(0, -1.05, 0))
    m.step("r", .72, .85, -.2, .95, .35)
    m.step("l", .73, .87, .2, -1.0, .35)
    m.key(1.0, "out", turn=(-6, 296, 0), Tail1=(-44, -34, 0))
    m.hold(1.4)
    m.pose(1.95, STAND, "inout", turn=(6, 368, 0))
    m.step("r", 1.45, 1.7, *FEET["r"], .4)
    m.step("l", 1.68, 1.93, *FEET["l"], .4)
    m.pose(2.3, STAND, "linear", turn=(6, 368, 0))
    return m.mark("release", .72).mark("hit1", .80).mark("trail_on", .72).mark("trail_off", .92).mark("recover", 1.1)


def flinch(name, way, heavy=False):
    dx, dz = way
    k = 2.2 if heavy else 1.4
    m = clip(name, .8 if heavy else .3)
    m.key(.07 if heavy else .05, "snap", turn=(6 + 14 * dz * k, 8 + 12 * dx * k, -8 * dx * k), Neck=(-4 + 18 * dz * k, -8 + 18 * dx * k, 8),
          root=(.14 * dx * k, -.12 - .1 * k, .2 * dz * k), RightShoulder=(-6 - 16 * k, 4, 6 + 10 * k), Tail1=(10 * k, 0, 0))
    if heavy:
        m.key(.28, "out", root=(.4 * dx, -.6, .6 * dz), turn=(6 + 26 * dz, 8 + 20 * dx, -12 * dx), Neck=(20, -8, 18), Waist=(14, 0, 0),
              LeftShoulder=(-70, 0, -50), RightShoulder=(16, 0, 46))
        x, z = FEET["r"]
        m.step("r", .06, .28, x + .6 * dx, z + 1.0 * dz, .45)
        m.step("r", .5, .76, x, z, .3)
    m.back(m.n / M.FPS)
    return m


KNEEL = dict(STAND, root=(0, -1.55, .2), turn=(26, 8, 6), Waist=(18, 0, 0), Neck=(30, -8, 18), RightShoulder=(-30, 10, 30), RightElbow=(30, 0, 0),
             LeftShoulder=(-60, 0, -30), Tail1=(-40, 14, 0), RightWing=(20, 0, 30), LeftWing=(34, 0, -44))
KFEET = {"r": (1.25, -.55), "l": (-1.15, 1.2)}


def kneel():
    m = clip("kneel", 4.0)
    m.pose(.34, KNEEL, "in")
    for leg, (x, z) in KFEET.items():
        m.step(leg, .03, .3, x, z, .3)
    m.pose(.5, KNEEL, "out", root=(0, -1.7, .2))
    for i in range(1, 8):
        m.pose(.5 + i * .5, KNEEL, "inout", Neck=(30 - 10 * (i % 2), -8, 18), Waist=(18 - 6 * (i % 2), 0, 0), root=(0, -1.55 - .12 * (i % 2), .2))
    return m.mark("fall1", .34)


def from_knee(name, seconds, loop=False, pose=KNEEL):
    m = M.Clip(name, seconds, STAND, KFEET, loop)
    m.keys = [(0, dict(m.stance, **pose), "linear")]
    return m


def rise():
    m = from_knee("rise", 1.0)
    m.hold(.2)
    m.pose(.55, dict(STAND, **OPEN), "in", root=(0, -.7, .1))
    m.shake(.3, .7, 10, "RightWing", "LeftWing")
    m.back(1.0, "out")
    for leg, (x, z) in FEET.items():
        m.step(leg, .3 if leg == "r" else .55, .55 if leg == "r" else .82, x, z, .4)
    return m


def pinned():
    held = dict(KNEEL, turn=(-14, 8, 4), Waist=(-12, 0, 0), Neck=(-32, 6, 12), RightShoulder=(20, 0, 44), LeftShoulder=(10, 0, -52))
    m = from_knee("pinned", .9, True, held)
    m.key(.45, "inout", Neck=(-22, -20, 4), Tail1=(-22, -14, 0))
    m.key(.9, "inout", Neck=(-32, 6, 12), Tail1=(-32, 14, 0))
    return m


def death():
    m = clip("death", 1.5)
    m.key(.25, "snap", turn=(-20, 8, 0), Neck=(-30, 20, 14), RightShoulder=(-60, 0, 40), LeftShoulder=(-70, 0, -50), **OPEN)
    m.shake(.1, .6, 14, "RightWing", "LeftWing", "Tail1")
    m.hold(.45)
    m.key(1.05, "heavy", root=(.5, -2.4, .2), turn=(10, 8, -84), Neck=(20, 0, -18), RightShoulder=(-30, 0, 10), RightElbow=(10, 0, 0),
          LeftShoulder=(-80, 0, -20), Tail1=(-60, 30, 0), RightWing=(10, 0, 6), LeftWing=(50, 0, -60))
    m.hold(1.5)
    for leg, (x, z) in FEET.items():
        m.step(leg, .5, .95, x - 1.4, z + (-.6 if leg == "r" else .5), .9)
    m.down(.45, 1.05)
    return m.mark("fall1", 1.05)


def launched():
    m = clip("launched", 1.0)
    m.pose(.2, dict(STAND, **OPEN), "out", turn=(-44, 8, 12), root=(0, .2, .3), Neck=(-24, 0, 0), RightShoulder=(-110, 0, 46),
           LeftShoulder=(-80, 0, -60), Tail1=(30, 0, 0))
    m.hold(1.0, turn=(-56, 8, 16))
    for leg, (x, z) in FEET.items():
        m.step(leg, .02, 1.0, x, z - 1.0, 1.4)
    return m


def moves():
    return [idle(), walk(), run(), notice(), lance(), hop(), tail(),
            flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
            flinch("stagger", (0, 1), True), kneel(), rise(), pinned(), launched(), death()]


if __name__ == "__main__":
    M.run(RIG, moves(), sys.argv[1:])
