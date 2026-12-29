"""The stance of undra, from the spear film: side on in a wide low stance, the staff across the hips, its head at the foe.
The right fist holds the rear part at the hip, the left one runs along the shaft in front of it.

HOME is for guard(), REST is the same pose as angles for the first and last row of a sweep, EDGE how the staff lies in it
(edges={0: EDGE}). LEAD is where the left fist is on the shaft (grip_at), minus is towards the head of the staff."""
from clip6 import fist
from heavy6 import Heavy

WEAPON = "staff"
EDGE = (0, -1, 0)
LEAD = -1.7
REST = dict(yaw=-48, lean=4, side=0, x=0.05, y=-0.6, z=0.1, arm=22, lift=-52, blade=14, tilt=14, slide=0, inn=0)


def stand(**changes):
    c = Heavy("rest", WEAPON, 2)
    row = {**REST, **changes}
    c.sweep({0: row, 1: row}, {0: EDGE, 1: EDGE})
    pose = c.sample(0, resolved=False)
    return dict(hips=pose["hips"], right=pose["right"])


HOME = {**stand(), "head": (0, 0, 0), "grip": 1, "grip_at": LEAD, "left": fist("left", (0.35, -0.4, -0.85), (0.1, 0.6, -0.8)),
        "right_foot": (0.95, 1.05, 0, -55), "left_foot": (-0.75, -1.15, 0, -4)}
