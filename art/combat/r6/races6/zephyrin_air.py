"""The two blows of a jump with the rapier (zephyrin).

air1  two quick thrusts straight ahead: a dart with the knee drawn up, then the whole body one line behind the point
air2  the point drawn up high while she hangs, then she comes down over the blade and it stands upright in the ground
"""
from math import degrees

import rigmath as R
from zephyrin_home import HOME, REST, EDGE
from zephyrin_skills import Point, at, feet, marks


def ahead(hips):
    """A head on a body in the air goes along with it (ride), this turns it back to where the point looks."""
    x, y, z = (degrees(a) for a in R.to_euler(R.motion(hips).rot().inv()))
    return max(-30, min(56, 0.85 * x)), max(-75, min(75, 0.95 * y)), max(-20, min(20, 0.5 * z))


def look(c, first, last):
    hips = {k[0]: k[1] for k in c.tracks["hips"]}
    for f in range(first, last + 1):
        c.key(f, "linear", head=ahead(hips[f]))


def air1():
    c = Point("zephyrin_air1", 42)
    c.guard(0)
    c.sweep({
        0: REST,
        4: at(18, -58, -26, 0, 8, -0.35, lean=-9, y=-0.15, z=0.35, la=128, lu=42, ls=-0.1),
        5: at(18, -56, -26, 0, 7, -0.35, lean=-8, y=-0.12, z=0.35, la=128, lu=42),
        6: at(30, -36, -14, 0, 5, 0.0, lean=6, z=-0.1),
        8: at(70, 0, 7, 0, 4, 0.7, lean=36, y=0.05, z=-1.1, la=176, lu=8, ls=0.12),
        9: at(72, 0, 7, 0, 4, 0.62, lean=37, z=-1.15),
        12: at(24, -52, -18, 0, 5, -0.35, lean=8, y=0.15, z=0.0, la=126, lu=46, ls=-0.1),
        13: at(24, -50, -17, 0, 4, -0.35, lean=10, z=-0.05),
        14: at(34, -30, -10, 0, 2, 0.05, lean=30, z=-0.5),
        16: at(56, 0, 0, 0, -2, 0.7, lean=68, y=0.3, z=-1.7, la=170, lu=16, ls=0.12),
        19: at(60, 0, 0, 0, -3, 0.6, lean=72, y=0.28, z=-1.95, la=172, lu=18, ls=0.12),
        26: at(60, 0, -2, 0, -5, 0.45, lean=66, y=0.15, z=-1.85, la=172, lu=14, ls=0.12),
        34: at(58, -6, -14, 1, 6, 0, lean=18, y=-0.3, z=-0.5, la=170, lu=32, ls=0),
        42: REST}, {0: EDGE, 42: EDGE})
    feet(c, 0, ride=0)
    feet(c, 4, (0.42, -0.5, 0.75, 0), (-0.42, 0.6, 0.55, 0), "inout", ride=1)
    feet(c, 8, (0.42, -1.0, 0.95, 0), (-0.42, 1.0, 0.1, 0), "out", ride=1)
    feet(c, 12, (0.42, -0.6, 0.9, 0), (-0.42, 0.2, 0.75, 0), "inout", ride=1)
    feet(c, 16, (0.42, 0.35, -0.05, 0), (-0.42, -0.8, 0.95, 0), "out", ride=1)
    feet(c, 26, (0.42, 0.45, 0, 0), (-0.42, -0.6, 0.8, 0), "inout", ride=1)
    look(c, 3, 41)
    c.guard(42, "inout", ride=1, right_foot=(0.45, -0.45, 0.5, 0), left_foot=(-0.45, 0.6, 0.45, 0), head=ahead(HOME["hips"]))
    marks(c, trail_on=5, hit1=8, hit2=16, trail_off=19, recover=26)
    return c


def air2():
    c = Point("zephyrin_air2", 63)
    c.follow(air1(), 26)
    c.sweep({
        5: at(40, -34, 26, -6, 62, 0.1, lean=16, y=0.2, z=-0.7, la=150, lu=-10, ls=0),
        10: at(18, -10, 82, 0, 90, 0.65, lean=-14, y=0.42, z=0, la=128, lu=-34, ls=0.12),
        15: at(12, -4, 92, 0, 101, 0.7, lean=-22, y=0.48, z=0.2, la=122, lu=-28, ls=0.12),
        17: at(12, 0, 76, 0, 60, 0.6, lean=-4, y=0.45, z=0.05, la=132, lu=0),
        20: at(12, 0, 34, 0, -56, 0.6, lean=34, y=0.3, z=-0.3, la=155, lu=46, ls=0.12),
        22: at(14, 0, 30, 0, -82, 0.6, lean=42, y=0.0, z=-0.5, la=160, lu=60),
        25: at(24, 0, 46, 0, -84, 0.6, lean=26, y=-0.85, z=-0.7, la=166, lu=56, ls=0.12),
        28: at(26, 0, 50, 0, -85, 0.6, lean=33, y=-1.08, z=-0.85, la=168, lu=62, ls=0.12),
        37: at(26, 0, 50, 0, -84, 0.6, lean=36, y=-1.18, z=-0.85, la=168, lu=58, ls=0.12),
        45: at(36, -8, 34, 0, -62, 0.2, lean=14, y=-0.85, z=-0.3, la=168, lu=40, ls=0),
        52: at(50, -10, 6, 2, -8, 0, lean=3, y=-0.6, z=0.05, la=168, lu=40),
        63: REST}, {63: EDGE})
    feet(c, 10, (0.42, -0.75, 1.0, 0), (-0.42, 0.95, 0.1, 0), "inout", ride=1)
    feet(c, 16, (0.42, -0.85, 1.05, 0), (-0.42, 1.1, 0.15, 0), ride=1)
    feet(c, 21, (0.42, -0.4, 0.55, 0), (-0.42, 0.9, 0.45, 0), "inout", ride=1)
    look(c, 1, 22)
    feet(c, 25, (0.5, -2.7, 0, 0), (-0.6, 1.5, 0, 40), "in", ride=0, head=(0, 0, 0))
    feet(c, 38, (0.5, -2.7, 0, 0), (-0.6, 1.5, 0, 40))
    c.guard(63, "inout")
    marks(c, windup=10, dive=17, trail_on=17, hit1=25, trail_off=30, recover=37)
    return c


CLIPS = {"air1": air1, "air2": air2}
