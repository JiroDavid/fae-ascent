"""The stance of the terran: low and wide behind the shield, the sword clear of the right shoulder, point up and ahead.

HOME is the pose, REST the same pose as a row of Heavy.sweep, EDGE how the edge lies in it."""
from math import degrees, radians

import rigmath as R
from clip6 import fist
from heavy6 import way
from rigmath import cross, mul, sub, dot, unit

WEAPON = "sword_shield"


def shield(arm, face, up=(0, 1, 0), slide=0.0, space="mix"):
    """The left fist. arm: where the arm points, seen from the body. face: where the front of the shield looks, up: its
    top, seen from the root (with space "chest" from the body too)."""
    face = unit(face)
    up = unit(sub(up, mul(face, dot(up, face))))
    return fist("left", arm, cross(face, up), mul(up, -1), slide, space)


def pose(row, edge):
    """hips and right of a row of Heavy.sweep, as keys."""
    v = {**REST, **row}
    turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
    hips = (v["x"], v["y"], v["z"], *(degrees(a) for a in R.to_euler(turn)))
    arm = R.motion(hips).back(way(v["yaw"] + v["arm"], v["lift"]))
    return dict(hips=hips, right=fist("right", arm, way(v["blade"], v["tilt"]), edge, v["slide"]))


REST = dict(yaw=-30, lean=4, side=1, x=0.05, y=-0.5, z=0.08, arm=0, lift=-24, blade=-30, tilt=52, slide=0, inn=0)
EDGE = (0, -0.6, -0.8)

HOME = {
    **pose({}, EDGE), "head": (0, 0, 0),
    "left": shield((-0.1, -0.3, -0.95), (-0.15, 0, -1)),
    "right_foot": (1.0, 0.8, 0, -40), "left_foot": (-0.85, -0.85, 0, 6)}
