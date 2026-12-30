"""The air and the ground around it: take-off, rise, fall, the landings, the second jump, the dash, the glide, the wall run,
and how a sprint starts, stops and turns round.

The code moves the root (by the travel of the old clips where they have one), here is only the body. Lengths and marks are
those of Data/Clips/movement and movement_more. What goes on into the sprint is laid over the sprint itself, so the feet
are in step when it takes over: Body6 goes on at the phase in its JOINS."""
from math import sin, cos, pi, tau, radians

import clip6
from clip6 import Six, fist
import rigmath as R
from rigmath import CF, unit
import body6 as B
from heavy6 import smooth

# only what is in the right fist has a way of its own here (Air.blade): laid along the arm as Body6 does it, a long weapon
# would whirl about in every jump. What is in the left one, and claws, go along with the arm
clip6.TRACKS = tuple(t for t in clip6.TRACKS if t != "LW")


def arm(side, out, up, ahead, slide=0.0):
    """Out to its own side, up, and ahead, as the chest sees it."""
    go = (out if side == "right" else -out, up, -ahead)
    # an arm that comes out of its shoulder sideways leaves a gap beside the chest
    slide *= 1 - 0.85 * abs(out) / R.size(go)
    return fist(side, go, go, None, slide)


def leg(side, ahead, out=4, long=2.0):
    """A leg as the body sees it (ride 1): degrees to the front, degrees to its own side, how long. 1.25 is a tucked knee."""
    s, a, o = 1 if side == "right" else -1, radians(ahead), radians(out)
    return ((0.5 + long * sin(o)) * s, -long * sin(a) * cos(o), 2 - long * cos(a) * cos(o), 0)


STAND = {"hips": (0, -0.12, 0, -4, 0, 0), "head": (0, 0, 0), "right": arm("right", 0.18, -0.95, 0.12), "left": arm("left", 0.18, -0.95, 0.12),
         "right_foot": (0.62, -0.42, 0, -8), "left_foot": (-0.62, 0.36, 0, 12)}


TRAIL = (0.25, 0.14, 0.95)


class Air(Six):
    def __init__(self, name, length, loop=False):
        super().__init__("move_" + name, None, length, STAND, loop)
        self.points, self.turning = {0: TRAIL}, False

    def blade(self, points, turning=False):
        """{ frame: way }: where a weapon in the right fist points, seen from the root, or from the body if turning."""
        self.points, self.turning = points, turning
        return self

    def frames(self):
        if not getattr(self, "swung", None):
            self.swung = [dict(parts) for parts in super().frames()]
            keys = [[(f, unit(way)[i]) for f, way in sorted(self.points.items())] for i in range(3)]
            for f, parts in enumerate(self.swung):
                torso = parts["Torso"]
                aim = unit([smooth(k, f) for k in keys])
                push = (0, -1, 0)
                if self.turning:
                    aim, push = torso.turn(aim), torso.turn(push)
                at = parts["RA"].point((0, B.FIST, 0))
                parts["RA"], parts["RW"], _ = B.arm(torso, "R", R.grasp(at, aim, push))
        return self.swung

    def pose(self, frame, ease=None, hips=None, head=0, ra=None, la=None, rl=None, ll=None):
        """A pose in the air. ra, la: arm(...) without the side; rl, ll: leg(...) without it."""
        parts = {"ride": 1}
        if hips:
            parts["hips"], parts["head"] = hips, head if isinstance(head, tuple) else (head, 0, 0)
        for name, side, make, what in (("right", "right", arm, ra), ("left", "left", arm, la),
                                       ("right_foot", "right", leg, rl), ("left_foot", "left", leg, ll)):
            if what:
                parts[name] = make(side, *what)
        return self.key(frame, ease or "flow", **parts)


def mirrored(clip, name):
    def cf(c):
        return CF((-c.p[0], c.p[1], c.p[2]), (c.x[0], -c.x[1], -c.x[2]), (-c.y[0], c.y[1], c.y[2]), (-c.z[0], c.z[1], c.z[2]))
    other = {"RA": "LA", "LA": "RA", "RL": "LL", "LL": "RL", "RW": "LW", "LW": "RW"}
    out = Air(name, clip.length, clip.loop)
    out.made = [{other.get(k, k): cf(v) if isinstance(v, CF) else v for k, v in parts.items()} for parts in Six.frames(clip)]
    out.misses = [{other.get(k, k): v for k, v in m.items()} for m in clip.misses]
    for name, frame in clip.marks.items():
        out.mark(name, frame)
    return out


def sprint(phase):
    """The pose of the sprint at this part of its cycle, to put keys on. 0 is the right foot landing, 0.5 the left one."""
    from moves6 import run
    clip = sprint.clip = getattr(sprint, "clip", None) or run()
    return clip.sample(phase % 1 * clip.length, resolved=False)


def onto(pose, y=0.0, pitch=0.0, z=0.0):
    h = pose["hips"]
    out = {**pose, "hips": (h[0], h[1] + y, h[2] + z, h[3] + pitch, h[4], h[5])}
    # a foot in the air has to go over the ground also while he is down
    for name in ("right_foot", "left_foot"):
        x, at, up, *rest = pose[name]
        out[name] = (x * (1 - 0.25 * min(0, y)), at, up + min(1, up * 2) * -y * 0.75, *rest)
    return out


# ---------------------------------------------------------------- the air
def jump_r():
    """Off the right leg: it stays behind him, long, the left knee shoots up and the right arm goes over his head."""
    c = Air("jump_r", 18)
    c.pose(0, hips=(0, -0.3, 0, -20, 6, 0), head=12, ra=(0.35, -0.75, -0.6), la=(0.4, -0.7, -0.5), rl=(-6, 4, 1.7), ll=(10, 4, 1.6))
    c.pose(4, "out", hips=(0, 0.24, 0, -5, 16, -3), head=(10, -10, 0), ra=(0.12, 0.95, 0.35, 0.45), la=(0.5, -0.6, -0.65, 0.2),
           rl=(-26, 3, 2.15), ll=(82, 4, 1.4))
    c.pose(9, hips=(0, 0.26, 0, -3, 14, -2), head=(8, -9, 0), ra=(0.2, 0.95, 0.25, 0.4), la=(0.62, -0.5, -0.55, 0.15),
           rl=(-30, 4, 2.1), ll=(78, 5, 1.4))
    c.pose(18, "inout", hips=(0, 0.1, 0, -9, 4, 0), head=2, ra=(0.8, 0.5, 0.2, 0.2), la=(0.88, 0.12, 0.05, 0.1),
           rl=(-14, 7, 1.85), ll=(46, 7, 1.6))
    c.mark("leave", 1)
    c.blade({0: (0.55, -0.05, 0.8), 4: (0.55, -0.25, 0.8), 9: (0.6, -0.15, 0.75), 18: (0.72, 0.35, 0.6)})
    return c


def jump_l():
    return mirrored(jump_r(), "jump_l").blade({0: (0.55, -0.05, 0.8), 4: (0.3, 0.1, 0.92), 9: (0.35, 0.15, 0.9), 18: (0.72, 0.35, 0.6)})


def rise():
    """Still on his way up: long, one knee high, everything drawn down a little by the speed."""
    c = Air("rise", 48, True)
    for f in range(49):
        a = tau * f / 48
        c.pose(f, "linear", hips=(0, 0.14 + 0.05 * sin(a), 0, -7 + 2 * sin(a - 0.6), 6 + 3 * sin(a), 0), head=(7, -5, 0),
               ra=(0.5 + 0.06 * sin(3 * a), 0.8, 0.2, 0.25 + 0.05 * sin(a)), la=(0.8, -0.35 + 0.12 * sin(3 * a + 1), -0.3, 0.12),
               rl=(-20 + 5 * sin(a), 5, 2.0), ll=(56 - 6 * sin(a + 0.8), 6, 1.5))
    c.blade({0: (0.6, -0.2, 0.75)})
    return c


def fall():
    """The arms are pushed up and out by the air and flutter in it, the legs feel for the ground, one ahead of the other."""
    c = Air("fall", 40, True)
    for f in range(41):
        a = tau * f / 40
        c.pose(f, "linear", hips=(0, 0.06 + 0.04 * sin(a), 0, -10 + 2 * sin(a), 3 * sin(a + 1), 2 * sin(a + 2)), head=-6,
               ra=(0.85, 0.5 + 0.13 * sin(3 * a), 0.12 + 0.08 * cos(3 * a), 0.3), la=(0.85, 0.58 + 0.13 * sin(3 * a + 1.9), 0.02 + 0.08 * cos(3 * a + 1.9), 0.3),
               rl=(34 + 8 * sin(a - 0.7), 8, 1.9), ll=(-4 - 9 * sin(a - 0.7), 9, 1.95))
    c.blade({f: (0.72, 0.5 + 0.05 * sin(3 * tau * f / 40), 0.5) for f in range(41)})
    return c


def fall_fast():
    """A long way down: he tips over his chest, the arms are torn up behind him and the legs run on nothing."""
    c = Air("fall_fast", 36, True)
    for f in range(37):
        a = tau * f / 36
        c.pose(f, "linear", hips=(0, 0.1 + 0.05 * sin(2 * a), 0, -24 + 3 * sin(a), 5 * sin(2 * a), 4 * sin(a + 1)), head=(-2, -4 * sin(2 * a), 0),
               ra=(0.62 + 0.14 * sin(4 * a), 0.85, -0.18 + 0.2 * cos(4 * a), 0.5), la=(0.62 + 0.14 * sin(4 * a + 2.2), 0.85, -0.18 + 0.2 * cos(4 * a + 2.2), 0.5),
               rl=(16 + 30 * sin(2 * a), 9, 1.8 - 0.25 * cos(2 * a)), ll=(16 - 30 * sin(2 * a), 9, 1.8 + 0.25 * cos(2 * a)))
    c.blade({f: (0.55, 0.75 + 0.07 * sin(4 * tau * f / 36), 0.35) for f in range(37)})
    return c


def double_jump():
    """One hard kick down, then a ball that goes over once in a quarter of a second and bursts open."""
    c = Air("double_jump", 27)
    c.pose(0, hips=(0, -0.1, 0, -14, 0, 0), head=6, ra=(0.55, 0.6, 0.4), la=(0.55, 0.6, 0.4), rl=(-8, 5, 2.0), ll=(6, 5, 2.0))
    c.pose(3, "out", ra=(0.2, -0.3, 0.95, 0.1), la=(0.2, -0.3, 0.95, 0.1), rl=(30, 4, 1.7), ll=(38, 4, 1.7))
    ball = dict(ra=(-0.05, -0.72, 0.7, -0.1), la=(-0.05, -0.72, 0.7, -0.1), rl=(108, 3, 1.25), ll=(112, 3, 1.25))
    c.pose(6, "out", **ball)
    c.pose(16, "linear", **ball)
    for f, pitch, y, nod in ((2, -26, 0.15, -10), (5, -84, 0.75, -38), (10, -200, 1.4, -42), (15, -314, 0.85, -36), (18, -362, 0.35, -8),
                             (21, -374, 0.2, 8), (27, -368, 0.1, 0)):
        c.pose(f, "flow", hips=(0, y, 0, pitch, 0, 0), head=nod)
    c.pose(20, "back", ra=(0.75, 0.68, 0.1, 0.5), la=(0.8, 0.6, 0.0, 0.5), rl=(40, 9, 1.8), ll=(-14, 9, 2.0))
    c.pose(27, "inout", ra=(0.85, 0.5, 0.12, 0.3), la=(0.85, 0.58, 0.02, 0.3), rl=(34, 8, 1.9), ll=(-4, 9, 1.95))
    c.mark("kick", 1)
    c.blade({0: (0.7, 0.0, 0.7), 4: (1, 0.05, 0.15), 15: (1, 0.05, 0.15), 21: (0.72, 0.45, 0.5), 27: (0.72, 0.5, 0.5)}, turning=True)
    return c


# ---------------------------------------------------------------- the landings
def landing(name, down, lean, wide, swing, low, up):
    """down: how deep the hips go; wide: how far apart the feet are; low, up: frames until he is down, and up again."""
    c = Air(name, 24)
    feet = dict(right_foot=(0.55 + 0.3 * wide, -0.95 * wide, 0, -14), left_foot=(-0.6 - 0.3 * wide, 0.95 * wide, 0, 24))
    c.guard(0, **feet, hips=(0, -0.3 * down, 0, -10, 0, 0), right=arm("right", 0.85, 0.4, 0.1, 0.3), left=arm("left", 0.85, 0.45, 0, 0.3))
    c.key(low, {"*": "out"}, hips=(0, -down, 0.08, -lean, 5, 0), head=(-8, 0, 0),
          right=arm("right", 0.5, -0.7, -swing, 0.25), left=arm("left", 0.75, -0.55, -0.8 * swing, 0.25))
    c.key(low + 3, "out", hips=(0, -down * 1.04, 0.08, -lean - 2, 6, 0), head=(-6, 0, 0),
          right=arm("right", 0.55, -0.72, -swing * 0.8, 0.2), left=arm("left", 0.8, -0.55, -0.6 * swing, 0.2))
    c.key(low + 3, **feet)
    c.key(up, "inout", hips=(0, 0.04 + 0.04 * down, 0, 3 * down, -2, 0), head=(3, 0, 0),
          right=arm("right", 0.5, -0.85, 0.35, 0.1), left=arm("left", 0.55, -0.8, 0.35, 0.1))
    c.key(up + 1, "inout", right_foot=(0.62, -0.42, 0, -8), left_foot=(-0.62, 0.36, 0, 12))
    c.mark("contact", 0)
    c.mark("open", 7)
    c.guard(24, "inout")
    c.blade({0: (0.72, 0.45, 0.5), low: (0.45, 0.16, 0.88), low + 3: (0.45, 0.12, 0.88), up: (0.8, 0.35, 0.35), 24: (0.75, 0.35, 0.45)})
    return c


def land():
    """Folds deep over wide legs, the arms go down past him, and he comes up a little too far."""
    return landing("land", 1.12, 34, 1.1, 0.75, 4, 15)


def land_soft():
    """Down from a step: only the knees give."""
    return landing("land_soft", 0.5, 14, 0.62, 0.35, 4, 13)


def land_deep():
    """From higher up: nearly sits on the ground and needs a moment longer."""
    return landing("land_deep", 1.38, 42, 1.32, 0.95, 5, 17)


def land_run():
    """The right foot catches him in the middle of a stride; he sinks into it and is thrown on."""
    c = Air("land_run", 13)
    for f in range(14):
        k = sin(pi * min(1, (f + 1.5) / 11)) * (1 - f / 13) ** 0.5 if f < 10 else 0
        c.key(f, "linear", **onto(sprint(0.5 * f / 13), y=-0.66 * k, pitch=-13 * k))
    # the arms are still up from the fall and are pulled down into the pumping
    c.key(0, right=arm("right", 0.85, 0.3, 0.0, 0.3), left=arm("left", 0.85, 0.35, 0.0, 0.3))
    for f in (1, 2, 3, 4):
        for side in ("right", "left"):
            c.tracks[side] = [k for k in c.tracks[side] if k[0] != f]
    c.key(5, "out", right=sprint(0.5 * 5 / 13)["right"], left=sprint(0.5 * 5 / 13)["left"])
    c.mark("contact", 0)
    c.mark("open", 4)
    c.blade({0: (0.7, 0.4, 0.55), 5: (0.3, 0.2, 0.92), 13: TRAIL})
    return c


def land_heavy():
    """Down on one fist, the other arm thrown up behind him. He stays there until it has gone through him, then he rises."""
    c = Air("land_heavy", 46)
    feet = dict(right_foot=(1.0, -1.25, 0, -18), left_foot=(-0.8, 1.15, 0, 20))
    c.guard(0, **feet, hips=(0, -0.55, 0, -14, 0, 0), right=arm("right", 0.8, 0.6, 0, 0.4), left=arm("left", 0.6, 0.8, 0.2, 0.4))

    def hand(slide=0.0):
        at = (-0.95, -2.76 - slide, -1.5)
        return (at, (0, -1, 0), (0, 0, -1), "root")
    c.key(4, {"*": "in"}, hips=(0.02, -1.42, 0.1, -52, -16, 4), head=(-12, 8, 0), left=hand(), right=arm("right", 0.75, 0.05, -0.9, 0.5))
    c.key(8, "out", hips=(0.02, -1.55, 0.14, -57, -18, 4), head=(-18, 8, 0), left=hand(), right=arm("right", 0.68, 0.3, -0.9, 0.6))
    c.key(14, "inout", hips=(0.02, -1.46, 0.1, -52, -15, 3), head=(2, 8, 0), left=hand(), right=arm("right", 0.75, 0.12, -0.85, 0.45))
    c.key(20, "inout", hips=(0.02, -1.42, 0.08, -49, -14, 3), head=(8, 6, 0), left=hand(), right=arm("right", 0.75, 0.0, -0.8, 0.4))
    c.key(22, **feet)
    c.key(29, "inout", hips=(0, -0.62, 0, -22, -4, 0), head=(4, 0, 0), left=arm("left", 0.4, -0.85, 0.35, 0.1), right=arm("right", 0.6, -0.7, -0.35, 0.15))
    c.key(36, "inout", hips=(0, 0.04, 0, 3, 2, 0), head=(3, 0, 0), left=arm("left", 0.45, -0.88, 0.1), right=arm("right", 0.45, -0.88, 0.2))
    c.key(34, "inout", right_foot=(0.62, -0.42, 0, -8), left_foot=(-0.62, 0.36, 0, 12))
    c.mark("contact", 0)
    c.mark("slam", 4)
    c.mark("open", 20)
    c.guard(46, "inout")
    c.blade({0: (0.7, 0.5, 0.5), 4: (0.42, 0.35, 0.82), 8: (0.42, 0.45, 0.78), 20: (0.45, 0.25, 0.85), 30: (0.8, 0.25, 0.5), 46: (0.75, 0.35, 0.45)})
    return c


# ---------------------------------------------------------------- the dash
def dash():
    """Shot out flat along the ground, both arms and legs trailing; then the right foot catches him and he runs on."""
    c = Air("dash", 24)
    c.pose(0, hips=(0, -0.35, 0.1, -30, 0, 0), head=18, ra=(0.35, -0.6, 0.7), la=(0.35, -0.6, 0.7), rl=(20, 4, 1.6), ll=(-8, 4, 1.9))
    c.pose(3, "out", hips=(0, 0.05, 0.75, -76, -10, 5), head=(46, 5, 0), ra=(0.42, -0.9, -0.12, 0.45), la=(0.5, -0.85, -0.05, 0.4),
           rl=(0, 5, 2.0), ll=(24, 6, 1.75))
    c.pose(10, "linear", hips=(0, -0.05, 0.55, -72, -6, 3), head=(44, 3, 0), ra=(0.5, -0.86, -0.18, 0.5), la=(0.58, -0.82, -0.1, 0.45),
           rl=(6, 6, 2.0), ll=(18, 7, 1.85))
    c.key(10, "linear", ride=1)
    for f in range(13, 25):
        k = max(0, 1 - (f - 13) / 9)
        c.key(f, "linear", **onto(sprint(0.5 * (f - 13) / 11), y=-0.5 * k * min(1, (f - 12) / 2), pitch=-14 * k))
    c.mark("line", 3)
    c.mark("brake", 13)
    c.mark("open", 13)
    c.blade({0: (0.5, 0.1, 0.85), 3: (0.12, 0.14, 0.98), 11: (0.12, 0.14, 0.98), 24: TRAIL})
    return c


def dash_b():
    """Thrown back while he looks ahead: he lies on the air behind him, legs and arms are left in front."""
    c = Air("dash_b", 24)
    c.pose(0, hips=(0, -0.45, 0, -14, 0, 0), head=6, ra=(0.4, -0.7, 0.5), la=(0.4, -0.7, 0.5), rl=(10, 5, 1.6), ll=(-6, 5, 1.7))
    c.pose(3, "out", hips=(0, -0.1, -0.5, 46, 8, 0), head=(-34, -6, 0), ra=(0.5, 0.12, 0.95, 0.4), la=(0.6, 0.3, 0.85, 0.45),
           rl=(16, 7, 2.0), ll=(44, 7, 1.6))
    c.pose(11, "linear", hips=(0, -0.2, -0.4, 38, 5, 0), head=(-28, -4, 0), ra=(0.55, 0.05, 0.95, 0.35), la=(0.65, 0.2, 0.85, 0.4),
           rl=(14, 8, 2.0), ll=(34, 8, 1.7))
    c.pose(24, "inout", hips=(0, -0.3, 0, -8, 0, 0), head=2, ra=(0.5, -0.8, 0.3), la=(0.5, -0.8, 0.3), rl=(14, 6, 1.8), ll=(-8, 6, 1.8))
    c.blade({0: (0.7, 0.2, 0.3), 3: (0.3, 0.45, -0.85), 11: (0.3, 0.4, -0.85), 24: (0.7, 0.2, 0.3)})
    return c


def dash_l():
    """To his left: tipped over that way, the legs together behind him, the arm on that side out of the way ahead."""
    c = Air("dash_l", 24)
    c.pose(0, hips=(0, -0.45, 0, -12, 0, 8), head=6, ra=(0.4, -0.7, 0.5), la=(0.4, -0.7, 0.5), rl=(4, 5, 1.7), ll=(4, 5, 1.6))
    c.pose(3, "out", hips=(0.55, 0.12, 0, -14, 16, 60), head=(6, -8, -34), ra=(0.5, -0.8, 0.1, 0.4), la=(0.85, 0.25, 0.4, 0.4),
           rl=(-6, 2, 2.0), ll=(30, 0, 1.6))
    c.pose(11, "linear", hips=(0.45, 0.0, 0, -14, 12, 52), head=(6, -6, -30), ra=(0.6, -0.72, 0.05, 0.45), la=(0.85, 0.15, 0.45, 0.35),
           rl=(-4, 6, 2.0), ll=(24, 2, 1.7))
    c.pose(24, "inout", hips=(0, -0.3, 0, -8, 0, 4), head=2, ra=(0.5, -0.8, 0.3), la=(0.5, -0.8, 0.3), rl=(8, 6, 1.8), ll=(-4, 6, 1.8))
    c.blade({0: (0.7, 0.2, 0.3), 3: (0.95, 0.25, 0.15), 24: (0.8, 0.2, 0.3)})
    return c


def dash_r():
    return mirrored(dash_l(), "dash_r").blade({0: (0.7, 0.2, 0.3), 3: (0.35, 0.45, -0.8), 11: (0.35, 0.4, -0.8), 24: (0.7, 0.2, 0.0)})


def glide():
    """Lies on the air with the arms for wings and leans slowly from one to the other, the feet beat a little."""
    c = Air("glide", 90, True)
    for f in range(91):
        a = tau * f / 90
        c.pose(f, "linear", hips=(0.05 * sin(a), 0.32 + 0.08 * sin(a), 0.7, -66 + 3 * sin(a + 1), 2 * sin(a), 6 * sin(a)), head=(42, 0, -5 * sin(a)),
               ra=(0.95, 0.2 + 0.07 * sin(a + 0.5) + 0.025 * sin(6 * a), -0.16, 0.45), la=(0.95, 0.2 - 0.07 * sin(a + 0.5) + 0.025 * sin(6 * a + 1.5), -0.16, 0.45),
               rl=(8 + 6 * sin(3 * a), 6, 2.0), ll=(8 - 6 * sin(3 * a), 6, 2.0))
    return c


def wall_run_r():
    """The wall is 1.3 studs to his right. He leans off it and runs along it, every sole flat on it."""
    c = Air("wall_run_r", 22, True)
    WALL, DUTY, FRONT, BACK, HIGH = 1.3, 0.2, -1.15, 1.35, -2.05

    def foot(phase, y):
        """x is the way to the wall, z along it; as in stride of moves6, only on its side."""
        t = phase % 1
        if t < DUTY:
            return (WALL, y, FRONT + (BACK - FRONT) * t / DUTY)
        k = (t - DUTY) / (1 - DUTY)
        s = k * k * (3 - 2 * k)
        off = 0.95 * sin(pi * k ** 0.85)
        return (WALL - off, y + 0.35 * off, BACK + (FRONT - BACK) * s)
    for f in range(23):
        a = tau * (f - 3) / 22
        ahead, load = cos(a), cos(2 * (a - pi * DUTY))
        hips = (0.02 - 0.05 * load, -0.02 - 0.05 * load, 0.1, -20 - 2 * load, 4 - 9 * ahead, 39 + 2 * load)
        body = R.motion(hips).inv()
        parts = {}
        for name, phase, y in (("right_foot", (f - 3) / 22, HIGH), ("left_foot", (f - 3) / 22 + 0.5, HIGH - 0.15)):
            p = body.point(foot(phase, y))
            parts[name] = (p[0], p[2], p[1] + 3, 0)
        late = cos(a - 0.25)
        c.key(f, "linear", ride=1, hips=hips, head=(14, -4 + 6 * ahead, -20), **parts,
              right=arm("right", 0.12, -0.75, -0.2 - 0.85 * late, 0.1), left=arm("left", 0.75, -0.35, -0.1 + 0.7 * late, 0.25))
    c.mark("step_right", 3)
    c.mark("step_left", 14)
    return c


def wall_run_l():
    return mirrored(wall_run_r(), "wall_run_l")


# ---------------------------------------------------------------- the ends of a sprint
def sprint_start():
    """Drops onto the left leg and is out of it like out of the blocks."""
    c = Air("sprint_start", 12)
    c.guard(0, hips=(0, -0.5, 0, -24, 4, 0), left_foot=(-0.55, 0.3, 0, 8), right_foot=(0.5, 0.1, 0.2, 0),
            right=arm("right", 0.2, -0.8, 0.5), left=arm("left", 0.2, -0.8, -0.5))
    c.key(4, {"*": "out", "left_foot": "linear", "right_foot": "out"}, hips=(0, -0.3, -0.25, -46, 14, 0), head=(20, -10, 0),
          left_foot=(-0.45, 1.75, 0.1, 0), right_foot=(0.42, -1.2, 1.0, 0),
          right=arm("right", 0.3, -0.35, -0.95, 0.3), left=arm("left", 0.1, -0.15, 0.98, 0.3))
    c.key(12, {"*": "inout"}, **sprint(0))
    c.key(8, {"*": "inout"}, left_foot=(-0.4, 1.5, 1.05, 0), right_foot=(0.4, -1.35, 0.5, 0))
    c.mark("open", 4)
    c.blade({0: (0.6, 0.15, 0.7), 4: (0.5, 0.25, 0.8), 12: TRAIL})
    return c


def sprint_stop():
    """Heels in, the body is left behind them, the arms fly on; then the weight comes over the feet and he stands up."""
    c = Air("sprint_stop", 26)
    c.guard(0, hips=(0, -0.35, 0, -16, 0, 0), right_foot=(0.5, -1.2, 0.5, 0), left_foot=(-0.5, 0.9, 0.3, 0),
            right=arm("right", 0.3, -0.7, -0.5), left=arm("left", 0.3, -0.7, 0.5))
    c.key(4, {"*": "out", "right_foot": "in"}, hips=(0, -0.72, 0.25, 20, -14, 0), head=(-8, 10, 0),
          right_foot=(0.65, -1.7, 0, -14), left_foot=(-0.6, 0.1, 0.15, 10), right=arm("right", 0.5, 0.05, 0.85, 0.35), left=arm("left", 0.65, 0.3, 0.75, 0.35))
    c.key(8, "out", hips=(0, -0.85, 0.1, 9, -16, 0), head=(-6, 10, 0), right=arm("right", 0.55, 0.12, 0.85, 0.4), left=arm("left", 0.7, 0.35, 0.7, 0.4))
    c.key(7, {"*": "out"}, left_foot=(-0.75, 0.85, 0, 22), right_foot=(0.65, -1.45, 0, -14))
    c.key(12, {"*": "out"}, right_foot=(0.65, -1.05, 0, -14), left_foot=(-0.75, 0.9, 0, 22), hips=(0, -0.82, -0.05, -15, -6, 0), head=(0, 4, 0),
          right=arm("right", 0.5, -0.7, 0.45, 0.15), left=arm("left", 0.6, -0.55, 0.45, 0.15))
    c.key(18, "inout", hips=(0, 0.03, 0, 2, 0, 0), head=(2, 0, 0), right=arm("right", 0.4, -0.9, -0.1), left=arm("left", 0.45, -0.88, -0.05))
    c.key(20, "inout", right_foot=(0.62, -0.42, 0, -8), left_foot=(-0.62, 0.36, 0, 12))
    c.mark("brake", 4)
    c.mark("open", 12)
    c.guard(26, "inout")
    c.blade({0: (0.5, 0.15, 0.85), 4: (0.95, 0.15, 0.3), 8: (0.95, 0.2, 0.0), 12: (0.85, 0.2, 0.4), 26: (0.75, 0.35, 0.45)})
    return c


# how the old clip carries and turns the root (Data/Clips/movement_more turn_180): z, degrees to the left
TURN = ((0, 0), (-0.55, 0.99), (-1, 8.39), (-1.35, 21.82), (-1.58, 39.87), (-1.72, 61.11), (-1.78, 84.13), (-1.78, 107.51), (-1.7, 129.82),
        (-1.54, 149.64), (-1.28, 165.56), (-0.92, 176.15), (-0.45, 180), (0.08, 180), (0.66, 180), (1.26, 180), (1.86, 180), (2.46, 180))


def turn_180():
    """The right foot is rammed into the ground ahead of him; he sits down over it, swings round it and is thrown back."""
    c = Air("turn_180", 17)
    c.guard(0, hips=(0, -0.4, 0, -14, 0, 0), right_foot=(0.4, -1.3, 0.4, 0), left_foot=(-0.45, 1.2, 0.4, 0),
            right=arm("right", 0.3, -0.7, -0.5), left=arm("left", 0.3, -0.7, 0.5))
    # the foot stays on one spot of the world while the root goes round it
    spot = (-0.1, 0, -2.75)
    for f in range(3, 12):
        z, yaw = TURN[f]
        p = (CF((0, 0, z)) * R.ry(radians(yaw))).inv().point(spot)
        c.key(f, "linear", right_foot=(p[0], p[2], 0 if f < 10 else 0.12 * (f - 9), 0))
    c.key(3, {"*": "out"}, hips=(0, -0.78, 0.15, 16, 8, 6), head=(-6, 10, 0), right=arm("right", 0.75, 0.0, 0.7, 0.3), left=arm("left", 0.85, 0.1, 0.4, 0.3),
          left_foot=(-0.8, 1.1, 0.6, 0))
    c.key(7, "inout", hips=(0, -0.92, 0, -14, 16, 10), head=(0, 12, 0), right=arm("right", 0.8, -0.35, 0.5, 0.3), left=arm("left", 0.8, -0.3, -0.5, 0.3),
          left_foot=(-0.95, 0.2, 1.05, 0))
    c.key(11, "inout", hips=(0, -0.62, -0.2, -42, -8, 0), head=(20, 4, 0), right=arm("right", 0.15, -0.3, 0.95, 0.25), left=arm("left", 0.3, -0.45, -0.9, 0.25),
          left_foot=(-0.42, -1.05, 1.05, 0))
    c.key(17, {"*": "inout"}, **sprint(0.5))
    c.mark("brake", 3)
    c.mark("open", 11)
    c.blade({0: (0.5, 0.15, 0.85), 4: (0.9, 0.15, 0.35), 9: (0.85, 0.15, 0.45), 17: TRAIL})
    return c


CLIPS = {f.__name__: f for f in (jump_l, jump_r, rise, fall, fall_fast, land, land_soft, land_deep, land_run, land_heavy, double_jump,
                                 dash, dash_b, dash_l, dash_r, glide, wall_run_l, wall_run_r, sprint_start, sprint_stop, turn_180)}
