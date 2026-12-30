"""The motion of the Swallowed Bandit: slow, heavy, the root arm does what it wants and the man is dragged after it.

    python3 art/mobs/clips_swallowed_bandit.py [--dry] [clip names]"""
import sys

import mob_motion as M

FEET = {"r": (.55, -.25), "l": (-.65, .15)}
RIG = M.Rig("swallowed_bandit",
            legs={"r": dict(joints=("RightHip",), foot=(.5, 0, 0)), "l": dict(joints=("LeftHip",), foot=(-.5, 0, 0), dig=.18)},
            weapons={"fist": ("LeftHand", (-2.65, .5, -.6)), "cleaver": ("Cleaver", (1.5, 1.9, -2.8))},
            lag={"Neck": 4},
            clear=(("LeftShoulder", ("LeftArm", "LeftForearm", "LeftHand"), .15), ("Grip", ("Cleaver",), .1),
                   ("RightShoulder", ("RightArm", "Cleaver"), .1)))

# +x is the man's side. Hunched, the weight hanging over the root arm, the cleaver low and forgotten
STAND = dict(root=(-.1, -.22, .05), turn=(16, -8, 7), Neck=(10, 14, -16), RightShoulder=(-12, 0, 8), Grip=(30, 0, 0),
             LeftShoulder=(-26, 0, -6), LeftElbow=(-10, 0, 0), LeftWrist=(4, 0, 0))


def clip(name, seconds, loop=False, stance=STAND):
    return M.Clip(name, seconds, stance, FEET, loop)


def add(base, **change):
    return {k: tuple(a + b for a, b in zip(base.get(k, (0, 0, 0)), change.get(k, (0, 0, 0)))) for k in set(base) | set(change)}


def idle():
    m = clip("idle", 3.6, True)
    m.pose(1.3, add(STAND, root=(0, -.08, 0), turn=(3, 0, 1), Neck=(4, 0, 0), LeftElbow=(-3, 0, 0)))
    m.hold(1.9)
    # the arm twitches on its own and the man looks away from it
    m.key(2.0, "snap", LeftElbow=(-34, 0, -6), LeftWrist=(-20, 0, 0))
    m.key(2.3, "out", LeftElbow=(-12, 0, 0), LeftWrist=(6, 0, 0), Neck=(12, -12, -8))
    m.back(3.6)
    return m


def walk(name="walk", seconds=1.0, speed=3.0, turn=(18, -8, 7), high=.3, duty=.55):
    m = clip(name, seconds, True)
    T = seconds
    m.pose(T * .25, STAND, root=(-.22, -.30, .05), turn=(turn[0] + 3, -14, 10), LeftShoulder=(-8, 0, -8), LeftElbow=(0, 0, 0), RightShoulder=(8, 0, 8))
    m.pose(T * .5, STAND, root=(-.1, -.2, .05), turn=turn, LeftShoulder=(8, 0, -8), LeftElbow=(-4, 0, 0), LeftWrist=(18, 0, 0), RightShoulder=(-4, 0, 8))
    m.pose(T * .75, STAND, root=(.04, -.26, .05), turn=(turn[0], -2, 4), LeftShoulder=(-44, 0, -8), LeftElbow=(-24, 0, 0), RightShoulder=(-22, 0, 8))
    m.back(T)
    return m.gait(seconds, (0, -1), speed, duty, high)


def run():
    m = walk("run", .56, 9, turn=(30, -6, 6), high=.7, duty=.34)
    return m


def notice():
    m = clip("up", 1.6, stance=STAND)
    m.keys = [(0, dict(m.stance, turn=(52, -4, 14), root=(-.3, -.9, .1), Neck=(44, 0, -24), RightShoulder=(-40, 0, 30), LeftShoulder=(-46, 0, -20)), "linear")]
    m.key(.35, "linear")
    m.key(.45, "snap", Neck=(-6, -34, 8))
    m.hold(.9)
    m.key(1.3, "heavy", turn=(8, -12, 4), root=(-.05, -.1, 0), LeftShoulder=(-46, 0, -14), LeftElbow=(-40, 0, 0))
    m.back(1.6)
    return m


def drag_swing():
    """The fist scrapes back along the ground, then comes up under you."""
    m = clip("attack_drag", 2.6)
    m.pose(.45, STAND, root=(-.1, -.6, .3), turn=(26, 32, 4), LeftShoulder=(46, 0, -20), LeftElbow=(8, 0, 0), LeftWrist=(24, 0, 0),
           RightShoulder=(-50, 0, 20), Neck=(-6, -28, 0))
    m.step("r", .1, .38, .6, -.55, .2)
    m.hold(.86, turn=(28, 38, 4), root=(-.1, -.68, .36))
    m.step("l", .84, .96, -.75, -1.0, .25)
    m.move(.86, .97, 0, -1.4)
    m.key(.97, "strike", turn=(8, -30, -4), root=(.05, -.3, -.5), LeftShoulder=(-82, 0, -14), LeftElbow=(-12, 0, 0), LeftWrist=(-10, 0, 0),
          RightShoulder=(30, 0, 34), Neck=(-10, 24, 0))
    m.key(1.1, "out", turn=(-16, -46, -8), LeftShoulder=(-154, 0, -30), LeftElbow=(-36, 0, 0))
    m.hold(1.45)
    m.key(1.75, "heavy", turn=(24, -20, 12), root=(-.2, -.45, 0), LeftShoulder=(-40, 0, -14), LeftElbow=(-6, 0, 0), LeftWrist=(10, 0, 0))
    m.back(2.6)
    m.home(1.9, 2.5, -1.4)
    return m.mark("release", .86).mark("hit1", .97).mark("scrape1", .3).mark("trail_on", .86).mark("trail_off", 1.1).mark("recover", 1.2)


def cleaver():
    """The cleaver goes up and stays there far too long. It comes down when you have stopped believing in it."""
    m = clip("attack_cleaver", 3.0)
    up = dict(STAND, root=(.05, -.12, .2), turn=(-6, -26, -2), RightShoulder=(-164, 0, 14), Grip=(-34, 0, 0), LeftShoulder=(-18, 0, -18),
              LeftElbow=(-8, 0, 0), Neck=(4, 24, -6))
    m.pose(.55, up, "out")
    m.step("l", .1, .4, -.7, .45, .2)
    m.hold(1.30, turn=(-10, -30, -2), Neck=(4, 26, -20))
    m.shake(.8, 1.3, 1.2, "RightShoulder")
    m.step("r", 1.26, 1.38, .55, -1.35, .3)
    m.move(1.30, 1.41, 0, -1.6)
    m.key(1.41, "strike", turn=(40, 10, 8), root=(.1, -.6, -.35), RightShoulder=(-46, 0, 4), Grip=(46, 0, 0), LeftShoulder=(52, 0, -40),
          LeftElbow=(-16, 0, 0), Neck=(-24, -6, 0))
    m.key(1.5, "out", turn=(46, 12, 8), root=(.1, -.72, -.4), RightShoulder=(-28, 0, 2))
    m.hold(2.0)
    m.back(3.0)
    m.home(2.2, 2.9, -1.6)
    return m.mark("release", 1.30).mark("hit1", 1.41).mark("glint1", .55).mark("trail_on", 1.3).mark("trail_off", 1.46).mark("recover", 1.65)


def burst():
    """The arm heaves and shakes, goes over his head and takes the ground around him with it."""
    m = clip("attack_burst", 3.2)
    m.pose(.4, STAND, root=(-.15, -.55, .1), turn=(30, -6, 12), LeftShoulder=(-24, 0, -46), LeftElbow=(-50, 0, 0), RightShoulder=(20, 0, 26),
           Neck=(24, 20, -16))
    m.shake(.4, .95, 4.5, "LeftShoulder", "LeftElbow", "LeftWrist", "Neck")
    m.hold(.72, turn=(34, -6, 14))
    m.key(.98, "inout", turn=(-18, 8, -4), root=(.05, .05, .25), LeftShoulder=(-172, 0, -30), LeftElbow=(-30, 0, 0), LeftWrist=(-16, 0, 0),
          RightShoulder=(-60, 0, 46), Neck=(-20, 0, 0))
    m.step("l", .5, .8, -1.05, -.35, .3)
    m.step("r", .6, .9, .95, -.45, .25)
    m.hold(1.08)
    m.key(1.19, "strike", turn=(44, -14, 10), root=(-.25, -.95, -.35), LeftShoulder=(-70, 0, -12), LeftElbow=(-2, 0, 0), LeftWrist=(14, 0, 0),
          RightShoulder=(50, 0, 50), Neck=(-28, 0, 0))
    m.key(1.3, "out", turn=(48, -14, 10), root=(-.28, -1.05, -.4))
    m.hold(2.15)
    m.key(2.6, "inout", turn=(30, -10, 10), root=(-.2, -.5, -.1))
    m.back(3.2)
    m.home(2.3, 3.0, 0)
    return m.mark("release", 1.08).mark("flash1", .4).mark("hit1", 1.19).mark("slam1", 1.19).mark("recover", 1.4)


def flinch(name, way, heavy=False):
    dx, dz = way
    k = 2.0 if heavy else 1.0
    m = clip(name, .9 if heavy else .35)
    # thrown the way the blow goes: the trunk, the head, the man's arm flung out, a jolt down into the knees
    m.key(.07 if heavy else .06, "snap", turn=(16 + 30 * dz * (1 if heavy else 1.15), -8 + 30 * dx, 7 - 20 * dx),
          Neck=(10 + 36 * dz + (0 if dz else -20), 14 + 30 * dx, -16 - 18 * dx), root=(-.1 + .42 * dx, -.5, .05 + .45 * dz),
          RightShoulder=(-54, 0, 46), Grip=(10, 0, 0), LeftShoulder=(-26 - 16 * dz, 0, -30), LeftElbow=(-30, 0, 0))
    if heavy:
        m.key(.3, "out", turn=(16 + 30 * dz, -8 + 18 * dx, 7), root=(-.1 + .3 * dx, -.55, .05 + .45 * dz), RightShoulder=(-60, 0, 44),
              LeftShoulder=(-4, 0, -30), LeftElbow=(-30, 0, 0), Neck=(26, 0, -24))
        x, z = FEET["r"]
        m.step("r", .08, .3, x + .5 * dx, z + .8 * dz, .3)
        m.step("r", .55, .84, x, z, .2)
    else:
        m.hold(.14)
    m.back(m.n / M.FPS)
    return m


KNEEL = dict(STAND, root=(-.3, -1.35, .15), turn=(34, -12, 14), Neck=(32, 0, -18), RightShoulder=(-30, 0, 26), Grip=(60, 0, 0),
             LeftShoulder=(-40, 0, -34), LeftElbow=(6, 0, 0), LeftWrist=(30, 0, 0))
KFEET = {"r": (.8, -1.1), "l": (-1.0, .95)}


def kneel():
    m = clip("kneel", 4.0)
    m.pose(.34, KNEEL, "in")
    for leg, (x, z) in KFEET.items():
        m.step(leg, .03, .3, x, z, .2)
    m.pose(.5, KNEEL, "out", root=(-.3, -1.5, .15), Neck=(44, 0, -22))
    for i in range(1, 8):
        m.pose(.5 + i * .5, KNEEL, "inout", turn=(34 - 6 * (i % 2), -12, 14), Neck=(34 - 8 * (i % 2), 6 * (i % 2), -18), root=(-.3, -1.35 - .1 * (i % 2), .15))
    return m.mark("fall1", .34)


def from_knee(name, seconds, loop=False):
    m = M.Clip(name, seconds, STAND, KFEET, loop)
    m.keys = [(0, dict(m.stance, **{k: v for k, v in KNEEL.items()}), "linear")]
    return m


def rise():
    m = from_knee("rise", 1.0)
    m.hold(.18)
    m.key(.5, "in", root=(-.2, -.7, .1), turn=(30, -10, 10), LeftShoulder=(-52, 0, -18), LeftElbow=(-30, 0, 0))
    m.back(1.0, "out")
    for leg, (x, z) in FEET.items():
        m.step(leg, .35 if leg == "r" else .55, .6 if leg == "r" else .85, x, z, .3)
    return m


def pinned():
    """Held for the finishing blow: hauled up and bent back, the root arm spread wide and useless, the face to the sky."""
    held = dict(STAND, root=(-.15, -.75, .3), turn=(-30, 22, -12), Neck=(-46, -10, 14), RightShoulder=(44, 0, 58), Grip=(80, 0, 0),
                LeftShoulder=(-14, 0, -104), LeftElbow=(0, 0, 36), LeftWrist=(0, 0, 24))
    m = M.Clip("pinned", 1.2, STAND, {"r": (1.0, .35), "l": (-1.05, -.6)}, True)
    m.keys = [(0, dict(m.stance, **held), "linear")]
    m.key(.3, "inout", turn=(-36, 26, -14), LeftShoulder=(-14, 0, -112), Neck=(-50, 6, 8))
    m.key(.7, "inout", turn=(-28, 16, -10), LeftShoulder=(-18, 0, -96), Neck=(-38, -18, 18))
    m.key(1.2, "inout", turn=(-30, 22, -12), LeftShoulder=(-14, 0, -104), Neck=(-46, -10, 14))
    return m


def death(name="death", seconds=1.6):
    """The man lets go first. The arm holds him up a moment longer, then falls with everything."""
    m = clip(name, seconds)
    m.key(.3, "in", turn=(30, -10, 6), root=(-.1, -.8, .1), Neck=(34, 0, -6), RightShoulder=(-6, 0, 16), Grip=(70, 0, 0))
    for leg, (x, z) in KFEET.items():
        m.step(leg, .05, .3, x, z, .2)
    m.hold(.65, turn=(24, -16, 16), LeftElbow=(-26, 0, 0))
    m.key(seconds - .45, "heavy", turn=(84, -8, 18), root=(-.6, -2.0, -.5), Neck=(-20, 30, -10), RightShoulder=(-150, 0, 34),
          LeftShoulder=(-120, 0, -50), LeftElbow=(-6, 0, 0), LeftWrist=(0, 0, 0))
    m.hold(seconds)
    m.down(.65, seconds - .45)
    return m.mark("fall1", seconds - .45)


def launched():
    m = clip("launched", 1.0)
    m.key(.2, "out", turn=(-40, -8, 14), root=(0, .2, .2), Neck=(-20, 0, 0), RightShoulder=(-130, 0, 46), LeftShoulder=(-60, 0, -60))
    m.hold(1.0, turn=(-52, -8, 18))
    for leg, (x, z) in FEET.items():
        m.step(leg, .02, 1.0, x, z - .9, 1.2)
    return m


def moves():
    return [idle(), walk(), run(), notice(), drag_swing(), cleaver(), burst(),
            flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
            flinch("stagger", (0, 1), True), kneel(), rise(), pinned(), launched(), death()]


if __name__ == "__main__":
    M.run(RIG, moves(), sys.argv[1:])
