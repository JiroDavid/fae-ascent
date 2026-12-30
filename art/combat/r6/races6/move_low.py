"""Low down: a crouch and a crawl, standing still and on the way, and the short ways between them and standing.

The floor is where it always is, 3 under the root. client/Low.luau lowers the root and lifts the picture by as much.
Tops above the floor, which its colliders go by: crouch about 3.8, crawl about 2.1.
"""
import os
import sys
from math import cos, degrees, pi, radians, sin, tau

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import clip6
import rigmath as R
from clip6 import Six, fist

# a clip of the movement has no weapon in it, see Body6.play
clip6.TRACKS = tuple(t for t in clip6.TRACKS if t not in ("RW", "LW"))



def level(hips, pitch=-12, yaw=0):
    """The head of a body that lies: it looks this way whatever the torso does. Goes with gaze 0."""
    torso = R.motion(hips).rot()
    return tuple(degrees(a) for a in R.to_euler(torso.inv() * R.ry(radians(yaw)) * R.rx(radians(pitch))))


STAND = {
    "hips": (0, -0.2, 0, -4, 0, 0), "head": (0, 0, 0),
    "right": fist("right", (0.25, -0.9, -0.3), (0, 0, -1)), "left": fist("left", (-0.25, -0.9, -0.3), (0, 0, -1)),
    "right_foot": (0.6, 0.35, 0, -12), "left_foot": (-0.6, -0.35, 0, 6)}

# on his haunches over the back foot, chest over the front one, hands low and ready
CROUCH = {
    "hips": (0, -0.98, 0.42, -34, -14, 0), "head": (3, 0, 0),
    "right": fist("right", (0.5, -0.72, -0.62), (0, 0, -1)), "left": fist("left", (-0.4, -0.5, -0.88), (0, 0, -1)),
    "right_foot": (0.95, 1.5, 0, -26), "left_foot": (-0.75, -0.75, 0, 8)}

# flat on his belly, up on the forearms, legs apart behind him
LIES = (0, -1.42, 1.35, -80, 0, 0)
CRAWL = {
    "hips": LIES, "head": level(LIES), "gaze": (0,),
    "right": ((1.35, -2.62, -1.0), (0, 0, -1)), "left": ((-1.5, -2.62, -0.75), (0, 0, -1)),
    "right_foot": (1.05, 3.2, 0.12, 0), "left_foot": (-1.35, 3.0, 0.12, 0)}


def crouch_idle():
    """Breathes, and the weight goes a little from one leg to the other."""
    c = Six("move_crouch_idle", None, 150, CROUCH, loop=True)
    c.guard(0)
    c.key(38, "inout", hips=(0.06, -1.05, 0.44, -36, -16, 1), head=(4, 6, 0),
          right=fist("right", (0.5, -0.76, -0.58), (0, 0, -1)), left=fist("left", (-0.42, -0.55, -0.84), (0, 0, -1)))
    c.key(76, "inout", hips=(0.0, -0.95, 0.4, -32, -12, 0), head=(2, -3, 0))
    c.key(114, "inout", hips=(-0.06, -1.04, 0.4, -36, -11, -1), head=(4, -7, 0),
          right=fist("right", (0.48, -0.75, -0.6), (0, 0, -1)), left=fist("left", (-0.4, -0.55, -0.85), (0, 0, -1)))
    c.guard(150, "inout")
    return c


# studs one cycle carries him, the same numbers as in Rules/Low.luau
CROUCHED, CRAWLED = 7.0, 4.2


def crouch_walk():
    """Long stalking steps: the hips stay low and level, the shoulders go against the legs."""
    n = 40
    c = Six("move_crouch_walk", None, n, CROUCH, loop=True)
    duty, front = 0.46, -1.45
    back = front + CROUCHED * duty

    def foot(phase, x):
        t = phase % 1
        if t < duty:
            k = t / duty
            return (x, front + (back - front) * k, 0.5 * max(0, k - 0.8), 0)
        k = (t - duty) / (1 - duty)
        s = k * k * (3 - 2 * k)
        # out round the other leg: under him there is no room for a stiff one
        return (x * (1 + 0.85 * sin(pi * k)), back + (front - back) * s, 0.1 * (1 - k) ** 2 + 0.62 * sin(pi * k ** 0.85) ** 1.2, 0)

    for f in range(n + 1):
        a = tau * f / n
        # above 0 while the right leg is ahead
        ahead = cos(a - 0.35)
        late = cos(a - 0.75)
        c.key(f, "linear",
              hips=(0.12 * sin(a), -0.93 - 0.08 * cos(2 * (a - pi * duty)), 0.3, -36 - 2 * cos(2 * a - 2.2), 13 * ahead, 4 * sin(a)),
              head=(4, -9 * ahead, -3 * sin(a)),
              right=fist("right", (0.55, -0.72, -0.35 + 0.42 * late), (0, 0, -1)),
              left=fist("left", (-0.55, -0.72, -0.35 - 0.42 * late), (0, 0, -1)),
              right_foot=foot(f / n, 0.72), left_foot=foot(f / n + 0.5, -0.72))
    c.mark("right", 0)
    c.mark("left", n // 2)
    return c


def crawl_idle():
    """Lies on his forearms, looks to one side and the other."""
    c = Six("move_crawl_idle", None, 170, CRAWL, loop=True)
    c.guard(0)

    def look(frame, hips, pitch, yaw, **more):
        c.key(frame, "inout", hips=hips, head=level(hips, pitch, yaw), **more)
    look(40, (0.03, -1.39, 1.35, -78, 3, 0), -6, 24)
    look(62, (0.03, -1.41, 1.35, -79, 3, 0), -8, 22)
    look(90, (0, -1.43, 1.35, -80, 0, 0), -14, 0, left_foot=(-1.25, 3.08, 0.12, 0))
    look(124, (-0.03, -1.39, 1.35, -78, -3, 0), -6, -26, right_foot=(1.15, 3.12, 0.12, 0))
    look(144, (-0.03, -1.4, 1.35, -79, -3, 0), -8, -22)
    c.guard(170, "inout")
    return c


def crawl_walk():
    """An arm reaches out while the leg of the other side is drawn up, then both push and the shoulders roll over them."""
    n = 44
    c = Six("move_crawl_walk", None, n, CRAWL, loop=True)
    duty = 0.52
    pull = CRAWLED * duty

    def beat(phase):
        """How far back the limb is, 0 to 1, and how far off the ground."""
        t = phase % 1
        if t < duty:
            return t / duty, 0
        k = (t - duty) / (1 - duty)
        return 1 - k * k * (3 - 2 * k), sin(pi * k)

    def hand(phase, s):
        back, up = beat(phase)
        return ((s * (1.35 + 0.25 * back + 0.85 * sin(pi * back)), -2.66 + 0.42 * up, -1.55 + pull * back), (0, 0, -1))

    def foot(phase, s):
        back, up = beat(phase)
        # drawn up it points out to the side: a stiff leg has no other way to come forward
        return (s * (2.3 - 1.35 * back), 1.75 + pull * 0.8 * back, 0.12 + 0.22 * up, 0)

    for f in range(n + 1):
        a = tau * f / n
        ahead = cos(a - 0.3)
        hips = (0.16 * sin(a - 0.3), -1.4 + 0.05 * cos(2 * a), 1.35, -79 + 1.5 * cos(2 * a), 13 * ahead, 0)
        c.key(f, "linear", hips=hips, head=level(hips, -10 - 3 * cos(2 * a - 1), 4 * ahead), gaze=0, right=hand(f / n, 1), left=hand(f / n + 0.5, -1),
              right_foot=foot(f / n + 0.5, 1), left_foot=foot(f / n, -1))
    c.mark("right", 0)
    c.mark("left", n // 2)
    return c


def low_down():
    """The knees give way at once: he drops a little too deep and comes up into the crouch."""
    c = Six("move_low_down", None, 14, CROUCH)
    c.guard(0, **STAND)
    c.key(7, "out", hips=(0, -1.18, 0.4, -42, -14, 0), head=(12, 0, 0), right_foot=(0.95, 1.5, 0, -26), left_foot=(-0.75, -0.75, 0, 8),
          right=fist("right", (0.7, -0.35, -0.55), (0, 0, -1)), left=fist("left", (-0.65, -0.2, -0.8), (0, 0, -1)))
    c.guard(14, "inout")
    return c


def low_up():
    """Pushed up off the back leg, a little higher than he stands."""
    c = Six("move_low_up", None, 13, STAND)
    c.guard(0, **CROUCH)
    c.key(7, "out", hips=(0, -0.04, -0.06, 2, -4, 0), head=(-3, 0, 0), right_foot=(0.6, 0.35, 0, -12), left_foot=(-0.6, -0.35, 0, 6),
          right=fist("right", (0.4, -0.88, 0.1), (0, 0, -1)), left=fist("left", (-0.4, -0.88, 0.1), (0, 0, -1)))
    c.guard(13, "inout")
    return c


def crawl_down():
    """Falls forward onto his hands, the legs shoot out behind him, the chest lands last and gives."""
    c = Six("move_crawl_down", None, 18, CRAWL)
    c.guard(0, **CROUCH)
    c.key(0, gaze=0, head=level(CROUCH["hips"], -4))
    c.key(6, "in", hips=(0, -0.95, 0.75, -58, -6, 0), head=level((0, -0.95, 0.75, -58, -6, 0), 4), gaze=0,
          right=((1.35, -2.6, -1.25), (0, 0, -1)), left=((-1.45, -2.6, -1.15), (0, 0, -1)),
          right_foot=(0.95, 2.3, 0.25, 0), left_foot=(-0.85, 0.9, 0.5, 0))
    c.key(11, "out", hips=(0, -1.5, 1.3, -82, 0, 0), head=level((0, -1.5, 1.3, -82, 0, 0), -22),
          right=((1.4, -2.68, -1.05), (0, 0, -1)), left=((-1.5, -2.68, -0.85), (0, 0, -1)),
          right_foot=(1.05, 3.3, 0.12, 0), left_foot=(-1.3, 3.0, 0.3, 0))
    c.guard(18, "inout")
    return c


def crawl_up():
    """The hands push the chest up, one leg swings through under him."""
    c = Six("move_crawl_up", None, 17, CROUCH)
    c.guard(0, **CRAWL)
    c.key(7, "out", hips=(0, -0.95, 0.85, -56, -4, 0), head=level((0, -0.95, 0.85, -56, -4, 0), -14), gaze=0,
          right=((1.45, -2.5, -0.8), (0, 0, -1)), left=((-1.5, -2.5, -0.7), (0, 0, -1)),
          right_foot=(1.0, 2.3, 0.1, 0), left_foot=(-0.95, 1.0, 0.45, 0))
    c.key(12, "inout", hips=(0, -0.85, 0.4, -32, -14, 0), head=level((0, -0.85, 0.4, -32, -14, 0), -4),
          left_foot=(-0.75, -0.75, 0, 8), right_foot=(0.95, 1.5, 0, -26), right=CROUCH["right"], left=CROUCH["left"])
    c.guard(17, "inout", head=level(CROUCH["hips"], -4), gaze=0)
    return c


CLIPS = {"crouch_idle": crouch_idle, "crouch_walk": crouch_walk, "crawl_idle": crawl_idle, "crawl_walk": crawl_walk,
         "low_down": low_down, "low_up": low_up, "crawl_down": crawl_down, "crawl_up": crawl_up}
