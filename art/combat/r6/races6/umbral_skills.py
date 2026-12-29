"""The abilities of the umbral race for the six block body: two daggers, low and quick, and after every blow a pose that
stands still long enough to be read as a black shape.

Each one has a shape of its own: Q a long low line and then a man standing straight, E a leap with both arms over his head,
R a hop back into a low guard, C both blades torn out of the ground to a wide V, X a burst in the air, two cuts and a spike.
"""
from math import asin, atan2, cos, degrees, radians, sin

import body6 as B
import rigmath as R
from clip6 import Six
from heavy6 import Heavy, least_roll, smooth, way
from rigmath import add, mul, sub, unit

from umbral_home import HOME as STANCE, WEAPON

BODY = ("yaw", "lean", "side", "x", "y", "z")
ARM = ("arm", "lift", "blade", "tilt", "slide")
SIDES = (("right", "r", "RA", "RW", 1.5), ("left", "l", "LA", "LW", -1.5))


class Twin(Heavy):
    """A sweep for two blades. Rows are { frame: dict(yaw, lean, side, x, y, z, r=(...), l=(...)) }, r and l are
    (arm, lift, blade, tilt, slide): where the arm and the blade point, seen from the root and not from the chest, so an
    arm and its blade are in line when the numbers are the same. What is left out goes on to its next key.
    cuts: the frames (first, last) of every blow. Only there the edge has to lead; a quick wind-up may go sideways through
    the air, which nobody sees, or the short blades would turn round in the fist to follow it."""

    def dance(self, rows, edges, cuts):
        tracks = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in BODY}
        for _, s, *_ in SIDES:
            for i, n in enumerate(ARM):
                tracks[s + n] = [(f, r[s][i]) for f, r in sorted(rows.items()) if s in r]
        at = lambda n, f: smooth(tracks[n], f)
        first, last = min(rows), max(rows)
        bodies = {}
        for f in range(first, last + 1):
            v = {n: at(n, f) for n in BODY}
            turn = R.rx(-radians(v["lean"])) * R.rz(radians(v["side"])) * R.ry(radians(v["yaw"]))
            x, y, z = (degrees(a) for a in R.to_euler(turn))
            y += 360 * round((v["yaw"] - y) / 360)
            bodies[f] = (v["x"], v["y"], v["z"], x, y, z)
            self.key(f, "linear", hips=bodies[f])
        for name, s, _, _, x in SIDES:
            aim = lambda f: way(at(s + "blade", f), at(s + "tilt", f))
            lead = lambda f: 1 if any(a <= f <= b for a, b in cuts) else 0
            found = least_roll([(f, aim(f), mul(sub(aim(f + 0.5), aim(f - 0.5)), lead(f))) for f in bodies],
                               {f: e[s] for f, e in edges.items()})
            for (f, hips), edge in zip(bodies.items(), found):
                torso = R.motion(hips)
                arm = way(at(s + "arm", f), at(s + "lift", f))
                fist = add(torso.point((x, B.SHOULDER, 0)), mul(arm, B.REACH + at(s + "slide", f)))
                self.key(f, "linear", **{name: torso.inv() * R.grasp(fist, aim(f), edge)})
        return self


def stance():
    """HOME as a row, and how both edges lie in it."""
    c = Six("home", WEAPON, 1, STANCE)
    c.guard(0)
    p = c.sample(0)
    torso, h = R.motion(p["hips"]), p["hips"]
    side = asin(-torso.y[0])
    lean = atan2(-torso.y[2], torso.y[1])
    flat = (R.rx(-lean) * R.rz(side)).inv() * torso
    row = dict(yaw=degrees(atan2(flat.z[0], flat.z[2])), lean=degrees(lean), side=degrees(side), x=h[0], y=h[1], z=h[2])
    edges = {}

    def angles(v):
        v = unit(v)
        return degrees(atan2(-v[0], -v[2])), degrees(asin(v[1]))
    for name, s, _, _, x in SIDES:
        arm = sub(p[name].p, torso.point((x, B.SHOULDER, 0)))
        row[s] = (*angles(arm), *angles(mul(p[name].z, -1)), R.size(arm) - B.REACH)
        edges[s] = mul(p[name].y, -1)
    return row, edges


HOME, EDGE = stance()


def over(limb):
    """The same place for the blade, but named as if it had come there over his head."""
    arm, lift, blade, tilt, slide = limb
    return (arm, lift, blade + 180 if blade < 0 else blade - 180, 180 - tilt, slide)


def begin(name, length):
    c = Twin(f"umbral_{name}", WEAPON, length, STANCE)
    c.guard(0)
    return c


def finish(c, back, marks):
    """Home, each blade with the edge that is nearer."""
    both = {}
    for name, s, *_ in SIDES:
        hand = STANCE[name]
        _, value, *_ = c.tracks[name][-1]
        now = R.motion(c.tracks["hips"][-1][1]).turn(value.y)
        if R.dot(now, EDGE[s]) > 0:
            hand = (hand[0], hand[1], mul(hand[2], -1), *hand[3:])
        both[name] = hand
    c.guard(c.length, back, **both)
    for name, f in marks.items():
        c.mark(name, f)
    return c


def feet(c, frame, right, left, ease=None, **more):
    c.key(frame, ease, right_foot=right, left_foot=left, **more)


HR, HL = STANCE["right_foot"], STANCE["left_foot"]


def blackglass_rush():
    """Q. Wound up like a spring behind his own shoulder, through them in one long low line, and then he stands up with
    his back to them and flicks the blade clean: that is when they come open."""
    c = begin("q", 74)
    c.dance({
        0: HOME,
        6: dict(yaw=66, lean=24, side=0, x=0.1, y=-1.15, z=0.5, r=(80, -14, 140, 4, 0.0), l=(172, -4, 186, 10, 0.2)),
        11: dict(yaw=76, lean=30, y=-1.2, z=0.65, r=(88, -18, 152, 0, 0.0), l=(176, 4, 190, 16, 0.3)),
        14: dict(yaw=46, lean=38, z=-0.3, r=(66, -14, 104, -2, 0.3), l=(168, 6, 180, 14, 0.4)),
        17: dict(yaw=-14, lean=42, y=-1.2, z=-1.0, r=(0, -6, 0, -4, 0.7), l=(140, 4, 156, 10, 0.5)),
        19: dict(yaw=-44, r=(-66, 0, -76, 0, 0.7), l=(120, 2, 136, 8, 0.5)),
        22: dict(yaw=-62, lean=40, side=-4, y=-1.22, z=-1.2, r=(-104, 8, -114, 8, 0.7), l=(104, 0, 122, 4, 0.5)),
        33: dict(yaw=-66, lean=41, side=-5, y=-1.3, z=-1.22, r=(-110, 9, -121, 9, 0.62), l=(102, -4, 120, 0, 0.4)),
        38: dict(yaw=8, lean=8, side=0, y=-0.5, z=-0.5, r=(36, 24, 96, 40, 0.1), l=(140, -30, 160, -10, 0.2)),
        40: dict(yaw=2, lean=2, y=-0.2, r=(16, 14, 40, 20, 0.4), l=(146, -40, 172, -20, 0.2)),
        42: dict(yaw=-24, lean=-2, y=-0.02, z=-0.4, r=(-44, -26, -44, -30, 0.7), l=(150, -46, 180, -28, 0.2)),
        44: dict(yaw=-32, lean=-4, y=0.0, r=(-62, -38, -66, -46, 0.6), l=(150, -48, 182, -30, 0.2)),
        55: dict(yaw=-33, lean=-3, side=0, x=0, y=-0.04, z=-0.4, r=(-63, -42, -67, -50, 0.5), l=(150, -50, 182, -32, 0.2)),
        70: HOME}, {0: EDGE, 70: EDGE}, [(13, 22), (39, 44)])
    feet(c, 1, HR, HL)
    feet(c, 7, (0.7, -1.3, 0, 20), (-0.7, 1.6, 0, 60))
    feet(c, 11, (0.7, -1.3, 0, 20), (-0.7, 1.6, 0, 60))
    feet(c, 17, (0.9, 1.05, 0, -50), (-0.6, -3.3, 0, -5))
    feet(c, 33, (0.9, 1.05, 0, -50), (-0.6, -3.3, 0, -5))
    feet(c, 41, (0.55, 0.1, 0, -30), (-0.5, -0.7, 0, -5))
    feet(c, 56, (0.55, 0.1, 0, -30), (-0.5, -0.7, 0, -5))
    c.key(11, head=(6, 0, 0))
    c.key(33, head=(4, 0, 0))
    c.key(43, head=(-14, 0, 0))
    c.key(55, head=(-16, 0, 0))
    return finish(c, "inout", dict(windup=5, gone=11, trail_on=13, hit1=17, trail_off=22, hit2=42, recover=54))


def knife_fan():
    """E. The left arm opens flat across, and he goes up after it: bent back like a bow with both arms behind his head,
    everything thrown down at the ground, and he lands behind it."""
    c = begin("e", 72)
    c.dance({
        0: HOME,
        6: dict(yaw=-52, lean=12, side=0, x=0.1, y=-1.0, z=0.3, r=(-140, 10, -150, 40, 0.2), l=(-62, -4, -124, 4, 0.1)),
        9: dict(yaw=-58, lean=14, y=-1.1, z=0.3, r=(-144, 12, -154, 44, 0.2), l=(-66, -4, -132, 2, 0.1)),
        11: dict(yaw=-30, lean=18, z=-0.2, l=(-46, -2, -80, 0, 0.3)),
        13: dict(yaw=20, lean=20, y=-1.1, z=-0.7, r=(-130, 6, -142, 30, 0.4), l=(4, 2, 2, 0, 0.7)),
        15: dict(yaw=50, l=(70, 6, 80, 4, 0.7)),
        18: dict(yaw=64, lean=16, y=-1.2, z=-0.7, r=(-104, -10, -120, 8, 0.4), l=(118, 10, 130, 8, 0.6)),
        22: dict(yaw=50, lean=24, y=-1.15, z=-0.6, r=(-70, -40, -100, -10, 0.1), l=(120, -14, 140, 4, 0.3)),
        26: dict(yaw=14, lean=4, y=0.2, z=-0.5, r=(-30, 40, -30, 80, 0.3), l=(40, 40, 30, 80, 0.3)),
        29: dict(yaw=2, lean=-22, y=1.6, r=(-12, 108, -8, 170, 0.4), l=(12, 108, 8, 170, 0.4)),
        32: dict(yaw=0, lean=-28, y=2.0, z=-0.4, r=(-10, 122, -6, 196, 0.4), l=(10, 122, 6, 196, 0.4)),
        34: dict(lean=-6, y=1.9, r=(-10, 92, -6, 130, 0.5), l=(10, 92, 6, 130, 0.5)),
        36: dict(yaw=0, lean=30, y=1.4, z=-0.7, r=(-10, 6, -8, -4, 0.7), l=(10, 6, 8, -4, 0.7)),
        38: dict(lean=42, y=0.3, r=(-16, -32, -20, -34, 0.6), l=(16, -32, 20, -34, 0.6)),
        41: dict(yaw=0, lean=40, y=-1.05, z=-0.8, r=(-52, -26, -66, -16, 0.5), l=(52, -26, 66, -16, 0.5)),
        44: dict(lean=44, y=-1.2, r=(-72, -18, -88, -6, 0.5), l=(72, -18, 88, -6, 0.5)),
        56: dict(yaw=0, lean=42, side=0, x=0, y=-1.16, z=-0.8, r=(-76, -16, -92, -4, 0.45), l=(76, -16, 92, -4, 0.45)),
        68: HOME}, {0: EDGE, 68: EDGE}, [(10, 16), (33, 40)])
    feet(c, 1, HR, HL)
    feet(c, 7, (0.9, 0.9, 0, -50), (-0.7, -1.0, 0, -10))
    feet(c, 14, (0.8, 0.9, 0, -20), (-0.8, -1.9, 0, 15))
    feet(c, 23, (0.8, 0.9, 0, -20), (-0.8, -1.9, 0, 15), ride=0)
    feet(c, 26, (0.6, 0.8, 0.0, 0), (-0.6, -0.4, 0.2, 0), "linear", ride=1)
    feet(c, 32, (0.6, 1.3, 0.9, 0), (-0.6, 0.9, 1.2, 0))
    feet(c, 36, (0.6, 0.2, 0.5, 0), (-0.6, -0.6, 0.7, 0), ride=1)
    feet(c, 41, (1.3, 0.95, 0, -40), (-1.0, -2.3, 0, 10), "linear", ride=0)
    feet(c, 57, (1.3, 0.95, 0, -40), (-1.0, -2.3, 0, 10))
    c.key(24, head=(0, 0, 0))
    c.key(32, head=(10, 0, 0))
    c.key(41, head=(-6, 0, 0))
    c.key(56, head=(-8, 0, 0))
    return finish(c, "inout", dict(trail_on=9, hit1=13, throw1=13, trail_off=17, hit2=36, throw2=36, land=41, recover=54))


def smoke_veil():
    """R. The bomb goes up in the right hand and straight down before his right foot. He is off it backwards at once,
    folded behind both blades, and lands low with one hand down and the other blade up behind him."""
    c = begin("r", 72)
    c.dance({
        0: HOME,
        6: dict(yaw=-24, lean=-10, side=-4, x=0.1, y=-0.12, z=0.2, r=(-40, 74, -60, 120, 0.4), l=(40, -6, 80, 10, 0.2)),
        9: dict(yaw=-30, lean=-16, side=-6, y=0.0, z=0.25, r=(-60, 88, -60, 140, 0.5), l=(34, 4, 70, 16, 0.3)),
        11: dict(yaw=-14, lean=8, y=-0.5, z=-0.1, r=(-40, 66, -50, 90, 0.6), l=(20, 4, 20, 20, 0.2)),
        14: dict(yaw=24, lean=44, side=0, y=-1.15, z=-0.6, r=(-12, -38, -4, 0, 0.6), l=(-14, 0, -60, 4, 0.35)),
        16: dict(yaw=28, lean=47, y=-1.22, r=(-10, -38, 0, 0, 0.4), l=(-20, 6, -70, 8, 0.35)),
        24: dict(yaw=28, lean=45, y=-1.18, z=-0.55, r=(-10, -38, 0, 0, 0.4), l=(-20, 4, -70, 6, 0.35)),
        26: dict(y=-0.2),
        28: dict(yaw=16, lean=6, y=0.3, z=0.1, r=(20, -10, 40, 30, 0.2), l=(30, 0, 20, 40, 0.2)),
        33: dict(yaw=0, lean=-12, y=1.3, z=0.3, r=(26, 14, 44, 50, 0.1), l=(-26, 6, -44, 50, 0.1)),
        37: dict(yaw=-10, lean=-4, y=0.7, r=(10, 14, 30, 50, 0.1), l=(-14, 0, -40, 40, 0.1)),
        42: dict(yaw=-16, lean=30, side=0, x=0.5, y=-1.1, z=0.5, r=(-104, 30, -108, 36, 0.5), l=(40, -46, 78, -4, 0.4)),
        45: dict(yaw=-22, lean=38, side=6, y=-1.32, r=(-116, 46, -118, 56, 0.65), l=(44, -50, 84, 0, 0.3)),
        57: dict(yaw=-21, lean=37, side=6, x=0.5, y=-1.28, z=0.5, r=(-115, 43, -118, 52, 0.6), l=(44, -50, 84, 0, 0.27)),
        69: HOME}, {0: EDGE, 69: EDGE}, [(10, 14)])
    feet(c, 1, HR, HL)
    feet(c, 7, (0.6, -0.5, 0, -10), (-0.6, 0.7, 0, 20))
    feet(c, 9, (0.6, -0.5, 0, -10), (-0.6, 0.7, 0, 20))
    feet(c, 14, (0.9, -2.0, 0, 0), (-0.9, 1.1, 0, 45), "in")
    feet(c, 24, (0.9, -2.0, 0, 0), (-0.9, 1.1, 0, 45), ride=0)
    feet(c, 28, (0.6, -0.6, 0.2, 0), (-0.6, 0.5, 0.2, 0), "linear", ride=1)
    feet(c, 33, (0.6, -1.0, 1.1, 0), (-0.6, -0.6, 1.5, 0))
    feet(c, 38, (0.7, -0.4, 0.4, 0), (-0.7, -0.8, 0.6, 0), ride=1)
    feet(c, 42, (1.7, 0.0, 0, -30), (-1.9, 0.5, 0, 30), "linear", ride=0)
    feet(c, 58, (1.7, 0.0, 0, -30), (-1.9, 0.5, 0, 30))
    c.key(9, head=(-8, 0, 0))
    c.key(33, head=(10, 0, 0))
    c.key(45, head=(-10, 0, 0))
    c.key(57, head=(-10, 0, 0))
    return finish(c, "inout", dict(hit1=14, smash=14, land=42, recover=54))


def mirror_of_night():
    """C. Both blades into his own shadow. It holds, he pulls till he shakes, and it tears: up and out to both sides."""
    c = begin("c", 78)
    pull = {}
    for i, f in enumerate(range(17, 26, 2)):
        k = i / 4
        pull[f] = dict(lean=44 - 12 * k + (2.0 if i % 2 else 0), y=-1.2 + 0.2 * k + (0.06 if i % 2 else 0),
                       r=(-34, -60 - 4 * k, -30, -80, 0.4 + 0.3 * k), l=(34, -60 - 4 * k, 30, -80, 0.4 + 0.3 * k))
    c.dance({
        0: HOME,
        6: dict(yaw=0, lean=-16, side=0, x=0, y=0.0, z=0.2, r=(-16, 84, -10, 106, 0.3), l=(16, 84, 10, 106, 0.3)),
        8: dict(lean=-18, y=0.05, r=(-16, 92, -10, 116, 0.4), l=(16, 92, 10, 116, 0.4)),
        12: dict(yaw=0, lean=44, y=-1.1, z=-0.3, r=(-32, -54, -30, -76, 0.6), l=(32, -54, 30, -76, 0.6)),
        14: dict(lean=47, y=-1.22, r=(-34, -60, -30, -80, 0.4), l=(34, -60, 30, -80, 0.4)),
        **pull,
        27: dict(lean=16, y=-0.9, r=(-40, -58, -44, -74, 0.7), l=(40, -58, 44, -74, 0.7)),
        30: dict(yaw=0, lean=-10, y=0.0, z=-0.1, r=(-70, 6, -72, 4, 0.7), l=(70, 6, 72, 4, 0.7)),
        32: dict(lean=-18, y=0.2, r=(-84, 34, -86, 40, 0.7), l=(84, 34, 86, 40, 0.7)),
        35: dict(lean=-22, y=0.24, r=(-92, 44, -94, 52, 0.65), l=(92, 44, 94, 52, 0.65)),
        49: dict(yaw=0, lean=-20, side=0, x=0, y=0.14, z=-0.1, r=(-92, 40, -94, 47, 0.55), l=(92, 40, 94, 47, 0.55)),
        72: HOME}, {0: EDGE, 72: EDGE}, [(10, 12), (27, 34)])
    feet(c, 1, HR, HL)
    feet(c, 7, (1.25, -0.5, 0, -25), (-1.25, 0.6, 0, 25))
    feet(c, 50, (1.25, -0.5, 0, -25), (-1.25, 0.6, 0, 25))
    c.key(7, head=(-6, 0, 0))
    c.key(13, head=(14, 0, 0))
    c.key(26, head=(18, 0, 0))
    c.key(33, head=(-16, 0, 0))
    c.key(49, head=(-14, 0, 0))
    return finish(c, "inout", dict(stab=12, trail_on=26, hit1=30, trail_off=36, recover=48))


def thousand_shadows():
    """X. He hangs in the dark with open arms, folds up, and bursts. Gone, a cut low on the left; gone, a cut up on the
    right; then he hangs high over them bent like a bow, and comes down as a spike."""
    c = begin("x", 196)
    c.dance({
        0: HOME,
        12: dict(yaw=8, lean=28, side=0, x=0, y=-1.05, z=0.1, r=(-40, -40, -70, -10, 0.1), l=(50, -40, 90, -10, 0.1)),
        17: dict(yaw=4, lean=20, y=-0.95, r=(-50, -46, -70, -30, 0.1), l=(50, -46, 80, -30, 0.1)),
        26: dict(yaw=0, lean=-4, y=1.0, z=0, r=(-80, -40, -86, -60, 0.2), l=(80, -40, 86, -60, 0.2)),
        40: dict(lean=-12, y=2.6, r=(-90, -10, -92, -34, 0.4), l=(90, -10, 92, -34, 0.4)),
        52: dict(yaw=0, lean=-18, y=3.1, r=(-94, 10, -94, -6, 0.5), l=(94, 10, 94, -6, 0.5)),
        56: dict(lean=-14, y=3.1, r=(-88, 10, -88, 0, 0.5), l=(88, 10, 88, 0, 0.5)),
        62: dict(yaw=0, lean=40, y=2.5, r=(22, -16, 70, 10, 0.0), l=(-22, -44, -70, -10, 0.0)),
        67: dict(lean=46, y=2.4, r=(28, -20, 80, 8, 0.0), l=(-28, -50, -80, -16, 0.0)),
        70: dict(yaw=-6, lean=-6, y=2.7, z=-0.2, r=(-40, 6, -40, 8, 0.7), l=(24, 24, 24, 28, 0.7)),
        72: dict(yaw=-10, lean=-14, side=-8, y=2.9, r=(-90, 16, -96, 20, 0.7), l=(60, 58, 66, 64, 0.7)),
        81: dict(yaw=-12, lean=-16, side=-10, y=2.85, z=-0.2, x=0, r=(-98, 17, -104, 21, 0.65), l=(66, 62, 72, 68, 0.65)),
        85: dict(yaw=66, lean=20, side=0, x=-1.3, y=-1.1, z=0.2, r=(76, -4, 124, 6, 0.0), l=(100, -8, 150, -4, 0.3)),
        88: dict(yaw=72, lean=22, y=-1.2, z=0.2, r=(80, -4, 132, 6, 0.0), l=(106, -8, 160, -6, 0.3)),
        91: dict(yaw=-6, lean=26, y=-1.2, z=-1.0, r=(0, -4, 0, -4, 0.7), l=(28, -14, 34, -14, 0.5)),
        93: dict(yaw=-44, r=(-70, 6, -80, 8, 0.7), l=(-26, -10, -36, -10, 0.6)),
        96: dict(yaw=-60, lean=22, x=-1.3, y=-1.25, z=-1.0, r=(-108, 14, -120, 18, 0.65), l=(-62, -6, -76, -4, 0.6)),
        98: dict(y=0.0),
        100: dict(yaw=-58, lean=22, x=1.2, y=0.4, z=-0.2, r=(-150, 10, -160, 30, 0.2), l=(-62, -40, -110, -46, 0.1)),
        103: dict(yaw=-60, lean=22, y=0.6, r=(-150, 12, -160, 32, 0.2), l=(-66, -42, -118, -48, 0.1)),
        106: dict(yaw=6, lean=0, y=1.4, z=-0.7, r=(-134, -10, -146, 0, 0.4), l=(0, 8, 0, 8, 0.7)),
        108: dict(yaw=36, lean=-8, y=1.9, r=(-126, -20, -138, -16, 0.5), l=(60, 46, 66, 52, 0.7)),
        111: dict(yaw=44, lean=-10, x=1.2, y=2.1, z=-0.7, r=(-124, -24, -136, -20, 0.5), l=(84, 58, 90, 64, 0.65)),
        120: dict(yaw=10, lean=-14, x=0.4, y=4.0, z=0, r=(-20, 96, -10, 150, 0.4), l=(40, 86, 30, 120, 0.4)),
        131: dict(yaw=-8, lean=-26, x=0.2, y=4.3, z=0.1, r=(-14, 116, -8, 186, 0.4), l=(24, 104, 16, 160, 0.4)),
        134: dict(yaw=-2, lean=-4, y=3.6, z=0, r=(-14, 96, -10, 120, 0.5), l=(60, 70, 60, 90, 0.4)),
        138: dict(yaw=34, lean=44, x=0.6, y=-1.1, z=-0.6, r=(-26, -33, -24, -70, 0.7), l=(150, 30, 160, 38, 0.6)),
        140: dict(yaw=40, lean=50, y=-1.25, r=(-26, -33, -24, -72, 0.45), l=(166, 46, 170, 54, 0.65)),
        162: dict(yaw=40, lean=49, x=0.6, y=-1.2, z=-0.6, side=0, r=(-26, -33, -24, -72, 0.45), l=(166, 42, 170, 50, 0.55)),
        188: HOME}, {0: EDGE, 188: EDGE}, [(67, 72), (89, 95), (104, 109), (133, 138)])
    feet(c, 1, HR, HL)
    feet(c, 11, (1.1, -0.9, 0, -20), (-1.1, 0.9, 0, 30))
    feet(c, 17, (1.1, -0.9, 0, -20), (-1.1, 0.9, 0, 30), ride=0)
    feet(c, 22, (0.55, 0.3, 0.0, 0), (-0.55, 0.5, 0.0, 0), "linear", ride=1)
    feet(c, 40, (0.5, 0.5, 0.2, 0), (-0.5, 0.2, 0.7, 0))
    feet(c, 55, (0.5, 0.5, 0.3, 0), (-0.5, 0.2, 0.9, 0))
    feet(c, 63, (0.5, -1.4, 1.5, 0), (-0.5, -1.1, 1.8, 0))
    feet(c, 67, (0.5, -1.4, 1.5, 0), (-0.5, -1.1, 1.8, 0))
    feet(c, 71, (1.2, 0.9, 0.2, 0), (-0.7, -0.6, 1.3, 0), "linear")
    feet(c, 81, (1.2, 0.9, 0.2, 0), (-0.7, -0.6, 1.3, 0), ride=1)
    feet(c, 85, (-0.9, -1.8, 0, 20), (-1.9, 1.9, 0, 50), "linear", ride=0)
    feet(c, 88, (-0.9, -1.8, 0, 20), (-1.9, 1.9, 0, 50))
    feet(c, 92, (-0.4, 0.9, 0, -50), (-1.9, -3.0, 0, 0))
    feet(c, 96, (-0.4, 0.9, 0, -50), (-1.9, -3.0, 0, 0), ride=0)
    feet(c, 100, (0.7, 0.9, 0.5, 0), (-0.6, -0.7, 0.8, 0), "linear", ride=1)
    feet(c, 108, (0.7, 0.8, 0.0, 0), (-0.6, -0.6, 1.1, 0))
    feet(c, 120, (0.6, 0.8, 0.5, 0), (-0.6, 0.2, 1.0, 0))
    feet(c, 131, (0.6, 1.2, 0.9, 0), (-0.6, 0.8, 1.2, 0))
    feet(c, 135, (0.6, 0.5, 0.3, 0), (-0.6, 0.6, 0.6, 0), ride=1)
    feet(c, 138, (1.5, -2.1, 0, -5), (-0.6, 1.1, 0, 45), "linear", ride=0)
    feet(c, 163, (1.5, -2.1, 0, -5), (-0.6, 1.1, 0, 45))
    c.key(17, head=(4, 0, 0))
    c.key(50, head=(-18, 0, 0))
    c.key(64, head=(20, 0, 0))
    c.key(72, head=(-10, 0, 0))
    c.key(88, head=(0, 0, 0))
    c.key(118, head=(0, 0, 0))
    c.key(131, head=(12, 0, 0))
    c.key(140, head=(10, 0, 0))
    c.key(160, head=(12, 0, 0))
    return finish(c, "inout", dict(lift=16, fold=57, trail_on=66, hit1=70, hit2=91, hit3=106, peak=120, hit4=138,
                                   trail_off=142, recover=160))


CLIPS = {"q": blackglass_rush, "e": knife_fan, "r": smoke_veil, "c": mirror_of_night, "x": thousand_shadows}
