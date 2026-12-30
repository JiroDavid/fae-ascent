"""The motion of the Silk Grub: a humped thing that inches, rears and rolls. It has no feet of its own to plant, the lowest
of it rests on the floor.

    python3 art/mobs/clips_silk_grub.py [--dry] [clip names]"""
import sys

import mob_motion as M

RIG = M.Rig("silk_grub", legs={}, weapons={"jaws": ("Head", (0, .9, -2.63))}, lag={"Jaw": 2, "Seg1": 4}, ground=True)

# arched: the rear falls away from the hump and the head is lifted off the front
STAND = dict(Seg2=(-24, 0, 0), Seg1=(20, 0, 0), Seg4=(24, 0, 0), Head=(-20, 0, 0), Jaw=(6, 0, 0))


def clip(name, seconds, loop=False):
    return M.Clip(name, seconds, STAND, {}, loop)


def shape(hump, head=0, side=0, jaw=6):
    """hump: how high the middle goes. side: the two ends swung the same way."""
    return dict(Seg2=(-24 - hump, side, 0), Seg1=(20 + hump, side * .8, 0), Seg4=(24 + hump * .8, -side, 0), Head=(-20 - hump * .6 + head, -side * .7, 0),
                Jaw=(jaw, 0, 0))


def idle():
    m = clip("idle", 2.0, True)
    m.pose(.6, shape(6, -8, 8, 22))
    m.pose(.8, shape(6, -8, 8, -4), "snap")
    m.pose(1.4, shape(-4, 4, -10, 10))
    m.back(2.0)
    return m


# flatter when it walks, so that all four pairs reach the floor
WALK = dict(Seg2=(-10, 0, 0), Seg1=(8, 0, 0), Seg4=(10, 0, 0), Head=(-10, 0, 0), Jaw=(6, 0, 0))


def crawl(name, seconds, speed, duty, high, head):
    """The pairs of legs lift one after another from the tail forward; a standing foot stays where it is."""
    m = M.Clip(name, seconds, WALK, {}, True)
    T = seconds
    m.pose(T * .5, WALK, Head=(-10 + head, 0, 0), Jaw=(18, 0, 0))
    m.back(T)
    return m.ripple(seconds, speed, duty, high, {"Root": .25, "Seg2": .5, "Seg1": .75, "Seg4": 0.0})


def notice():
    m = clip("up", 1.0)
    m.keys = [(0, dict(m.stance, **shape(-16, 14)), "linear")]
    m.hold(.15)
    m.pose(.28, shape(10, -46, 0, 40), "snap")
    m.hold(.65)
    m.back(1.0)
    return m


def nip():
    """Stays flat and winds itself sideways like a spring, then snaps straight."""
    m = clip("attack_nip", 1.45)
    coil = dict(Seg2=(-4, -34, 0), Seg1=(2, -40, 0), Seg4=(6, 44, 0), Head=(10, 40, 0), Jaw=(46, 0, 0), turn=(0, -14, 0))
    m.pose(.24, coil, "out")
    m.hold(.4, Seg4=(6, 50, 0), Head=(10, 46, 0))
    m.move(.4, .5, 0, -1.4)
    m.pose(.5, dict(Seg2=(-4, 8, 0), Seg1=(2, 14, 0), Seg4=(2, -16, 0), Head=(8, -18, 0), Jaw=(-18, 0, 0), turn=(0, 8, 0)), "strike")
    m.hold(.8)
    m.back(1.45)
    return m.mark("release", .4).mark("hit1", .5).mark("recover", .64)


def curl():
    """It shuts into a ring of spines, waits long enough to be seen, and comes at you."""
    m = clip("attack_curl", 2.6)
    ball = dict(Seg2=(-72, 0, 0), Seg1=(-78, 0, 0), Seg4=(66, 0, 0), Head=(52, 0, 0), Jaw=(-18, 0, 0))
    m.pose(.34, ball, "out")
    m.shake(.34, .7, 3.5, "Seg1", "Seg4")
    m.hold(.6, turn=(0, 0, 0))
    m.key(.72, "in", turn=(-24, 0, 0))
    m.key(1.55, "linear", turn=(1080, 0, 0))
    m.move(.72, 1.55, 0, -11.0)
    m.pose(1.8, shape(20, 20, 16, 30), "out", turn=(1080, 0, 0))
    m.hold(2.1)
    m.pose(2.6, STAND, "inout", turn=(1080, 0, 0))
    return m.mark("release", .72).mark("roll1", .72).mark("hit1", .85).mark("recover", 1.6)


def spit():
    """The whole front third leaves the floor and stands there, mouth open, before it throws."""
    m = clip("attack_spit", 2.0)
    reared = dict(Seg2=(20, 0, 0), Seg1=(4, 0, 0), Seg4=(-58, 0, 0), Head=(-30, 0, 0), Jaw=(62, 0, 0), turn=(-28, 0, 0))
    m.pose(.44, reared, "out")
    m.shake(.44, .76, 3, "Head", "Jaw")
    m.hold(.76, Head=(-40, 0, 0))
    m.pose(.86, dict(shape(-10, 0, 0, 62), Seg4=(2, 0, 0), Head=(10, 0, 0)), "strike")
    m.hold(1.3)
    m.back(2.0)
    return m.mark("release", .86).mark("hit1", .86).mark("spit1", .86).mark("recover", 1.05)


def flinch(name, way, heavy=False):
    dx, dz = way
    k = 2.0 if heavy else 1.0
    m = clip(name, .7 if heavy else .3)
    m.pose(.07 if heavy else .05, shape(14 * k * (1 if dz >= 0 else -.6), 16 * dz * k, 22 * dx * k, 30), "snap",
           root=(.2 * dx * k, 0, .24 * dz * k), turn=(0, 8 * dx * k, 10 * dx * k))
    if heavy:
        m.pose(.3, shape(34, 20, 20 * dx, 44), "out", root=(0, 0, .6 * dz), turn=(0, 0, 24))
    m.back(m.n / M.FPS)
    return m


# posture broken: thrown on its back, the legs working at nothing
BACK = dict(Seg2=(-4, 6, 0), Seg1=(-12, 10, 0), Seg4=(10, -8, 0), Head=(16, -12, 0), Jaw=(34, 0, 0), turn=(0, 14, 152))


def wriggle(i):
    s = 1 if i % 2 else -1
    return dict(BACK, Seg2=(-4 + 14 * s, 6, 0), Seg4=(10 - 16 * s, -8 + 8 * s, 0), Seg1=(-12 - 14 * s, 10, 0), turn=(0, 14, 152 + 9 * s))


def kneel():
    m = clip("kneel", 4.0)
    m.pose(.34, BACK, "in", root=(.3, 0, .2))
    for i in range(1, 11):
        m.pose(.34 + i * .36, wriggle(i), "inout", root=(.3, 0, .2))
    return m.mark("fall1", .34)


def from_back(name, seconds, loop=False):
    m = clip(name, seconds, loop)
    m.keys = [(0, dict(m.stance, **BACK), "linear")]
    return m


def rise():
    m = from_back("rise", 1.0)
    m.pose(.3, dict(BACK, Seg4=(-30, 0, 0), Seg2=(30, 0, 0)), "out")
    m.pose(.55, shape(20, 0, 0, 30), "in", turn=(0, 0, 0))
    m.back(1.0)
    return m


def pinned():
    m = from_back("pinned", .8, True)
    m.pose(.4, wriggle(1), "inout")
    m.pose(.8, BACK, "inout")
    return m


def death():
    m = clip("death", 1.2)
    m.pose(.22, shape(30, -50, 10, 62), "snap")
    m.pose(.75, dict(BACK, Seg2=(-44, 0, 0), Seg1=(-56, 0, 0), Seg4=(48, 0, 0), Head=(40, 0, 0), Jaw=(50, 0, 0), turn=(0, 14, 172)), "heavy")
    m.shake(.75, 1.0, 4, "Seg1", "Head", "Jaw")
    m.hold(1.2)
    return m.mark("fall1", .75)


def launched():
    m = clip("launched", 1.0)
    m.pose(.2, shape(-30, -30, 14, 50), "out", root=(0, 1.0, 0), turn=(-46, 0, 30), air=(1, 0, 0))
    m.hold(1.0, turn=(-70, 0, 46))
    return m


def moves():
    return [idle(), crawl("walk", .4, 3.0, .6, .42, 6), crawl("run", .3, 7.0, .5, .55, 10), notice(), nip(), curl(), spit(),
            flinch("hit_light_front", (0, 1)), flinch("hit_light_back", (0, -1)), flinch("hit_light_left", (1, 0)), flinch("hit_light_right", (-1, 0)),
            flinch("stagger", (0, 1), True), kneel(), rise(), pinned(), launched(), death()]


if __name__ == "__main__":
    M.run(RIG, moves(), sys.argv[1:])
