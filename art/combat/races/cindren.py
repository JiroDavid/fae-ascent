"""The clips of the cindren race. How to write one: docs/combat/AUTHORING.md, worked example: m1_1 below."""
from clip import Clip, guard, mirror

WEAPON = "greatsword"


def m1_1():
    """Heavy M1 number one: hauled up over the right shoulder, thrown down across the body to the left."""
    c = Clip("m1_1", WEAPON, 96)
    c.guard(0)
    # f0-f5: the press is answered, the weight is already dropping onto the back foot
    c.key(5, "out", hips=(0.05, -0.38, 0.12, 0, -26, 0), chest=(4, -14, 2),
          right=((1.05, 0.2, -0.65), (0.2, 0.9, 0.35)))
    c.key(10, "out", grip=1)
    # the sword is heavy, so the hands come up after the body has turned
    c.key(14, "heavy", hips=(0.18, -0.52, 0.34, 3, -40, 2), chest=(9, -34, 4), head=(0, 4, -3))
    c.key(18, "heavy", right=((0.95, 1.0, 0.05), (0.32, 0.72, 0.62)))
    c.key(12, "inout", right_foot=(0.8, 0.95, 0, -38), left_foot=(-0.5, -0.35, 0, 0, 18))
    c.mark("windup", 18)
    # moving hold: a little deeper all the time, never frozen
    c.key(25, "linear", hips=(0.22, -0.58, 0.42, 4, -44, 2), chest=(11, -39, 5), head=(0, 6, -4))
    c.key(28, "linear", right=((0.95, 1.12, 0.12), (0.4, 0.5, 0.77)))
    # the front foot steps in and lands as the stroke starts, hips and chest let go before the hands
    c.key(25, right_foot=(0.8, 0.95, 0, -38), left_foot=(-0.5, -0.35, 0, 0, 18))
    c.key(31, "inout", left_foot=(-0.55, -1.25, 0, 12))
    c.key(33, "in", hips=(-0.1, -0.72, -0.5, -8, 20, -3), chest=(-14, 30, -8), head=(0, 0, 0))
    c.hit(34, right=((-0.02, -0.35, -1.3), (-0.3, -0.3, -0.9)))
    c.mark("trail_on", 30)
    # overshoot: the blade carries on past the target and drags the body round
    c.key(38, "out", hips=(-0.18, -0.85, -0.55, -10, 34, -4), chest=(-17, 44, -10),
          right=((-0.7, -0.95, -1.05), (-0.93, -0.3, -0.12)), right_foot=(0.8, 0.75, 0, -30, 30))
    c.mark("trail_off", 38)
    c.key(43, "inout", hips=(-0.18, -0.8, -0.52, -9, 31, -4), chest=(-15, 40, -9),
          right=((-0.68, -0.87, -1.05), (-0.94, -0.24, -0.16)))
    # held long enough to read, still sinking
    c.key(56, "linear", hips=(-0.16, -0.84, -0.5, -9, 29, -4), chest=(-16, 37, -9),
          right=((-0.7, -0.91, -1.03), (-0.93, -0.28, -0.14)), left_foot=(-0.55, -1.25, 0, 12),
          right_foot=(0.8, 0.75, 0, -30, 30))
    c.mark("recover", 56)
    # home on another path: low in front of the body, then up
    c.key(72, hips=(-0.05, -0.45, -0.2, -3, 4, -1), chest=(-7, 14, -2),
          right=((0.15, -0.35, -1.0), (-0.35, 0.35, -0.87)))
    c.key(70, "inout", right_foot=(0.65, 0.4, 0, -15))
    c.key(74, left_foot=(-0.55, -1.25, 0, 12))
    c.key(80, grip=1)
    c.key(88, "inout", left_foot=(-0.6, -0.5))
    c.guard(96, "inout")
    return c


CLIPS = [m1_1]
