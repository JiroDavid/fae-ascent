"""Felyn's abilities for the six block body: two claws, and the whole back behind each of them.

Both arms are drawn with plain angles for every frame, like a sweep in heavy6.py, so a paw can go over the head or right
round him without cutting a corner. The gauntlet stays one line with its arm. Only in a rake (rakes=) the palm turns to
where the paw goes, everywhere else it turns as little as it can.

Times and marks are those of the kit (src/shared/Data/Kits/felyn.luau).
"""
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin, tan

import body6 as B
import rigmath as R
from clip6 import Six
from heavy6 import Heavy, smooth, way
from rigmath import add, cross, dot, mul, size, sub, unit

from felyn_home import HOME, WEAPON

BODY = ("yaw", "lean", "side", "x", "y", "z")
ARM = ("arm", "up", "out", "slide")
SIDES = {"right": 1, "left": -1}


def _tilt(lean, side):
    return R.rx(-radians(lean)) * R.rz(radians(side))


def _stance():
    """HOME as the angles of prowl(), and how the gauntlets sit in it."""
    torso = R.motion(HOME["hips"])
    y = torso.y
    side, lean = -asin(y[0]), atan2(-y[2], y[1])
    flat = _tilt(degrees(lean), degrees(side)).inv() * torso.rot()
    yaw = degrees(atan2(flat.z[0], flat.z[2]))
    row, wrists = dict(yaw=yaw, lean=degrees(lean), side=degrees(side), x=HOME["hips"][0], y=HOME["hips"][1], z=HOME["hips"][2]), {}
    pose = Six("rest", WEAPON, 1, HOME).guard(0).sample(0)
    for name, s in SIDES.items():
        d = sub(pose[name].p, torso.point((1.5 * s, B.SHOULDER, 0)))
        far, d = size(d), unit(d)
        up, turn = degrees(asin(d[1])), degrees(atan2(-d[0], -d[2]))
        row[name] = dict(arm=(turn - yaw + 180) % 360 - 180, up=up, out=0, slide=far - B.REACH)
        wrists[name] = pose[name].rot()
    return row, wrists


REST, WRISTS = _stance()


def palms(aims, wants, pins):
    """The way of the palm for every frame: wants { frame: way } where a paw rakes, pins { frame: way } where it has to be so."""
    refs, before = [], None
    for aim in aims:
        if before is None:
            ref = pins[0]
        else:
            axis = cross(before, aim)
            if size(axis) > 1e-7:
                k, c, s = unit(axis), dot(before, aim), size(axis)
                ref = add(add(mul(ref, c), mul(cross(k, ref), s)), mul(k, dot(k, ref) * (1 - c)))
        ref = unit(sub(ref, mul(aim, dot(ref, aim))))
        before = aim
        refs.append(ref)
    n, stiff, last = len(aims), 40, 0
    diag, right = [stiff * ((i > 0) + (i < n - 1)) for i in range(n)], [0.0] * n
    for f in range(n):
        want, w = (pins[f], 1e4) if f in pins else (wants.get(f), 1)
        if not want:
            continue
        want = sub(want, mul(aims[f], dot(want, aims[f])))
        if size(want) < 0.05:
            continue
        a = atan2(dot(want, cross(aims[f], refs[f])), dot(want, refs[f]))
        a -= 2 * pi * round((a - last) / (2 * pi))
        last = a
        diag[f] += w
        right[f] += a * w
    for i in range(1, n):
        k = -stiff / diag[i - 1]
        diag[i] += k * stiff
        right[i] -= k * right[i - 1]
    best = [0.0] * n
    for i in reversed(range(n)):
        best[i] = (right[i] + (stiff * best[i + 1] if i < n - 1 else 0)) / diag[i]
    return [add(mul(r, cos(a)), mul(cross(aim, r), sin(a))) for r, aim, a in zip(refs, aims, best)]


class Cat(Heavy):
    def prowl(self, rows, rakes=(), held=(), turns=0, loose=5):
        """rows: { frame: { yaw lean side x y z, right={}, left={} } }, all as in sweep, from HOME at 0 to HOME at the end.
        A paw: arm, its way round the body from where the chest looks (positive is his left); up, how high, over 90 is over
        the head; out, it leans away from the head; slide, how far it comes out of the shoulder.
        rakes: (side, from, to), the frames where the palm leads. held: the same, where the
        palms look at each other, for claws that are stuck in something. turns: whole turns he has made by the end.
        loose: how many frames the wrists take out of the stance and back into it."""
        end = self.length
        rows = {0: REST, **rows, end: {**REST, "yaw": REST["yaw"] + 360 * turns}}
        keys = {n: [(f, r[n]) for f, r in sorted(rows.items()) if n in r] for n in BODY}
        for s in SIDES:
            keys.update({(s, n): [(f, r[s][n]) for f, r in sorted(rows.items()) if n in r.get(s, {})] for n in ARM})
        body, arms = [], {"right": [], "left": []}
        for f in range(end + 1):
            v = {n: smooth(k, f) for n, k in keys.items()}
            turn = _tilt(v["lean"], v["side"]) * R.ry(radians(v["yaw"]))
            x, y, z = (degrees(a) for a in R.to_euler(turn))
            y += 360 * round((v["yaw"] - y) / 360)
            hips = (v["x"], v["y"], v["z"], x, y, z)
            torso = R.motion(hips)
            body.append((hips, torso))
            for name, s in SIDES.items():
                aside = torso.turn((s * tan(radians(v[name, "out"])), 0, 0))
                aim = unit(add(way(v["yaw"] + v[name, "arm"], v[name, "up"]), aside))
                arms[name].append((aim, B.REACH + v[name, "slide"]))
        for name, s in SIDES.items():
            aims = [a for a, _ in arms[name]]
            wants = {f: sub(aims[f + 1], aims[f - 1]) for who, a, b in rakes if who == name for f in range(a, b + 1)}
            for who, a, b in held:
                if who == name:
                    wants.update({f: mul(cross(aims[f], (0, 1, 0)), -s) for f in range(a, b + 1)})
            push = mul(WRISTS[name].y, -1)
            found = palms(aims, wants, {0: push, end: push})
            for f, (aim, far) in enumerate(arms[name]):
                hips, torso = body[f]
                fist = add(torso.point((1.5 * s, B.SHOULDER, 0)), mul(aim, far))
                hand = R.grasp(fist, aim, found[f])
                k = max(0, 1 - f / loose, 1 - (end - f) / (3 * loose))
                k = k * k * (3 - 2 * k)
                if k > 0:
                    # in the stance the claws are lifted a little off the line of the arm
                    hand = R.from_quat(R.slerp(hand.quat(), WRISTS[name].quat(), k), fist)
                self.key(f, "linear", **{name: torso.inv() * hand})
        for f, (hips, _) in enumerate(body):
            self.key(f, "linear", hips=hips)
        return self

    def feet(self, frame, right=None, left=None, ease=None, ride=None):
        if right:
            self.key(frame, ease, right_foot=right)
        if left:
            self.key(frame, ease, left_foot=left)
        if ride is not None:
            self.key(frame, "linear", ride=ride)
        return self

    def looks(self, **frames):
        """f12=(x, y, z): the head."""
        for f, turn in frames.items():
            self.key(int(f[1:]), head=turn)
        return self

    def times(self, **marks):
        for name, f in marks.items():
            self.mark(name, f)
        return self


def begin(name, length):
    c = Cat("felyn_" + name, WEAPON, length, HOME)
    still = {n: HOME[n] for n in ("head", "right_foot", "left_foot")}
    c.key(0, **still)
    c.key(length, "inout", **still)
    return c


def paw(arm, up, out=0, slide=0.0):
    return dict(arm=arm, up=up, out=out, slide=slide)


def pounce():
    """Q. Down on all fours with the haunches up, a wriggle, one long flat bound, and both paws nail the prey to the ground."""
    c = begin("q", 72)
    c.prowl({
        7: dict(yaw=-4, lean=52, side=5, x=0.12, y=-1.15, z=0.75, right=paw(-22, -26, 0, 0.1), left=paw(22, -26, 0, 0.1)),
        10: dict(yaw=4, side=-6, x=-0.14),
        13: dict(yaw=0, lean=56, side=2, x=0.05, y=-1.3, z=0.95, right=paw(-26, -28, 0, 0.0), left=paw(26, -28, 0, 0.0)),
        16: dict(yaw=0, lean=54, side=0, x=0, y=-0.2, z=0.0, right=paw(-8, 20, 6, 0.4), left=paw(8, 20, 6, 0.4)),
        19: dict(yaw=-6, lean=60, y=1.5, z=-0.6, right=paw(0, 118, 26, 0.6), left=paw(0, 112, 26, 0.6)),
        21: dict(yaw=-6, lean=54, y=1.6, z=-0.9, right=paw(0, 128, 26, 0.6), left=paw(0, 120, 26, 0.6)),
        23: dict(yaw=2, lean=58, y=0.5, z=-1.3, right=paw(2, 48, 10, 0.7), left=paw(0, 62, 14, 0.7)),
        24: dict(yaw=5, lean=60, y=-0.3, z=-1.45, right=paw(2, -2, 4, 0.7), left=paw(0, 14, 6, 0.7)),
        26: dict(yaw=7, lean=58, y=-0.9, z=-1.5, right=paw(-12, -28, 0, 0.6), left=paw(14, -20, 0, 0.6)),
        29: dict(yaw=8, lean=60, y=-1.32, z=-1.55, right=paw(-22, -26, 0, 0.5), left=paw(24, -24, 0, 0.5)),
        46: dict(yaw=8, lean=63, side=0, y=-1.4, z=-1.7, right=paw(-26, -23, 0, 0.45), left=paw(28, -22, 0, 0.45)),
        60: dict(yaw=-14, lean=26, side=1, x=0.02, y=-0.95, z=-0.5)},
        [("right", 21, 26), ("left", 21, 26)])
    c.feet(6, (0.9, 2.3, 0, -14), (-0.9, 1.7, 0, 10))
    c.feet(15, (0.9, 2.3, 0, -14), (-0.9, 1.7, 0, 10), ride=0)
    c.feet(18, (0.6, 1.2, 0.2, 0), (-0.6, 0.6, 0.3, 0), "linear", ride=1)
    c.feet(22, (0.55, 0.7, 0.2, 0), (-0.6, -0.6, 0.6, 0), "linear", ride=1)
    c.feet(27, (1.05, 0.35, 0, -30), (-1.0, -3.1, 0, 10), "linear", ride=0)
    c.feet(48, (1.05, 0.35, 0, -30), (-1.0, -3.1, 0, 10))
    c.looks(f7=(14, 0, 0), f14=(16, 0, 0), f20=(8, 0, 0), f27=(10, 0, 0), f46=(14, 0, 0))
    return c.times(windup=4, leap=15, trail_on=20, hit1=24, land=28, trail_off=29, recover=46)


def open_wounds():
    """E. Both claws straight in, a foot against the prey, he hangs his weight on them, and then everything opens at once."""
    c = begin("e", 78)
    c.prowl({
        7: dict(yaw=0, lean=-8, side=0, x=0, y=-0.7, z=0.45, right=paw(-118, -18, 0, 0.0), left=paw(118, -18, 0, 0.0)),
        10: dict(lean=8, y=-0.75, z=0.0, right=paw(-100, -8, 0, 0.2), left=paw(100, -8, 0, 0.2)),
        12: dict(lean=26, z=-1.0, right=paw(-36, 6, 0, 0.6), left=paw(36, 6, 0, 0.6)),
        13: dict(lean=32, y=-0.9, z=-1.3, right=paw(-3, 4, 0, 0.7), left=paw(3, 4, 0, 0.7)),
        15: dict(lean=33, y=-0.92, z=-1.35, right=paw(0, 2, 0, 0.6), left=paw(0, 2, 0, 0.6)),
        17: dict(y=-0.42),
        20: dict(lean=6, y=-0.6, z=-0.7, right=paw(-2, 6, 0, 0.7), left=paw(2, 6, 0, 0.7)),
        27: dict(yaw=0, lean=-14, y=-0.95, z=-0.1, right=paw(-5, 12, 0, 0.7), left=paw(5, 12, 0, 0.7)),
        29: dict(lean=-18, y=-0.75, z=0.15, right=paw(-26, 14, 0, 0.7), left=paw(26, 14, 0, 0.7)),
        30: dict(lean=-22, y=-0.6, z=0.4, right=paw(-62, 18, 0, 0.7), left=paw(62, 18, 0, 0.7)),
        32: dict(lean=-28, y=-0.5, z=0.8, right=paw(-108, 20, 0, 0.7), left=paw(108, 20, 0, 0.7)),
        36: dict(lean=-30, y=-0.6, z=1.0, right=paw(-124, 14, 0, 0.65), left=paw(124, 14, 0, 0.65)),
        52: dict(yaw=0, lean=-24, side=0, x=0, y=-0.8, z=1.0, right=paw(-122, 2, 0, 0.5), left=paw(122, 2, 0, 0.5)),
        64: dict(yaw=-18, lean=6, y=-0.85, z=0.5)},
        held=[("right", 11, 40), ("left", 11, 40)])
    c.feet(7, left=(-0.75, -0.8, 0, 6))
    c.feet(8, (0.95, 0.85, 0, -25))
    c.feet(13, left=(-0.8, -2.5, 0, 5), ease="in")
    c.feet(14, (0.8, 0.7, 0, -15))
    c.feet(19, (0.5, -2.4, 1.3, 0), ease="inout")
    c.feet(28, (0.5, -2.4, 1.3, 0), (-0.8, -1.2, 0, 5))
    c.feet(34, (0.95, -1.0, 0, -10), (-0.9, 1.4, 0, 30), "out")
    c.feet(54, (0.95, -1.0, 0, -10), (-0.9, 1.4, 0, 30))
    c.looks(f7=(6, 0, 0), f14=(8, 0, 0), f27=(-4, 0, 0), f33=(-14, 0, 0), f52=(-8, 0, 0))
    return c.times(hit1=13, stuck=14, trail_on=28, hit2=30, trail_off=36, recover=52)


def hunters_mark():
    """R. Side on, one claw laid along the line as a sight, the other drawn back like a bow; then it is loosed from the hip up."""
    c = begin("r", 74)
    c.prowl({
        8: dict(yaw=-74, lean=0, side=-8, x=0, y=-0.95, z=0.35, right=paw(-88, 4, 0, 0.0), left=paw(74, 8, 0, 0.5)),
        16: dict(yaw=-86, lean=0, side=-12, y=-1.15, z=0.6, right=paw(-102, 6, 0, 0.1), left=paw(86, 9, 0, 0.7)),
        22: dict(yaw=-92, lean=2, side=-13, y=-1.22, z=0.68, right=paw(-106, 6, 0, 0.1), left=paw(91, 9, 0, 0.7)),
        24: dict(yaw=-52, lean=12, side=-4, y=-1.1, z=0.0, right=paw(-96, 0, 0, 0.4), left=paw(110, 6, 0, 0.6)),
        26: dict(yaw=34, lean=24, side=0, z=-1.1, right=paw(-62, -2, 0, 0.7), left=paw(110, 0, 0, 0.5)),
        27: dict(yaw=60, lean=28, y=-1.05, z=-1.5, right=paw(-58, 2, 0, 0.7), left=paw(106, 0, 0, 0.5)),
        29: dict(yaw=78, lean=28, side=2, z=-1.7, right=paw(-76, 4, 0, 0.7), left=paw(100, 4, 0, 0.6)),
        46: dict(yaw=82, lean=29, side=3, x=0, y=-1.15, z=-1.75, right=paw(-84, 1, 0, 0.62), left=paw(98, 0, 0, 0.5)),
        60: dict(yaw=10, lean=12, y=-0.85, z=-0.6)},
        [("right", 24, 27)])
    c.feet(8, (0.85, 1.35, 0, -80), (-0.6, -1.3, 0, 0))
    c.feet(22, (0.85, 1.35, 0, -80), (-0.6, -1.3, 0, 0))
    c.feet(27, (0.7, -3.2, 0, 15), (-0.7, 0.4, 0, 40), "inout")
    c.feet(32, left=(-0.75, 0.8, 0, 60), ease="out")
    c.feet(48, (0.7, -3.2, 0, 15), (-0.75, 0.8, 0, 60))
    c.looks(f22=(0, 0, 0), f29=(4, 0, 0), f46=(5, 0, 0))
    return c.times(draw=8, full=16, trail_on=23, hit1=27, trail_off=33, recover=46)


def spirit_maw():
    """C. His arms are the jaws, one over the other. They open slowly, snap shut on the prey, and shake it: left, then away."""
    c = begin("c", 96)
    c.prowl({
        8: dict(yaw=-4, lean=10, side=0, x=0, y=-1.0, z=0.35, right=paw(4, 30, 0, 0.1), left=paw(-4, -34, 0, 0.1)),
        20: dict(yaw=-10, lean=-14, y=-0.8, z=0.55, right=paw(0, 98, 10, 0.5), left=paw(-4, -58, 0, 0.4)),
        26: dict(yaw=-10, lean=-22, y=-0.85, z=0.65, right=paw(0, 112, 12, 0.6), left=paw(-4, -64, 0, 0.5)),
        28: dict(yaw=-10, lean=2, y=-0.9, z=-0.3, right=paw(8, 88, 0, 0.7), left=paw(-2, -52, 0, 0.6)),
        30: dict(yaw=0, lean=30, y=-1.0, z=-1.5, right=paw(14, 10, 0, 0.7), left=paw(-14, -12, 0, 0.7)),
        32: dict(lean=36, y=-1.12, z=-1.6, right=paw(16, -1, 0, 0.6), left=paw(-16, -20, 0, 0.6)),
        35: dict(yaw=-10, lean=32, y=-1.1, z=-1.5, right=paw(16, 0, 0, 0.6), left=paw(-16, -20, 0, 0.6)),
        39: dict(yaw=64, lean=20, side=12, x=-0.25, y=-0.95, right=paw(12, 14, 0, 0.7), left=paw(-14, -6, 0, 0.65)),
        42: dict(yaw=80, lean=17, side=15, y=-0.95, z=-1.45, right=paw(12, 18, 0, 0.65), left=paw(-14, -2, 0, 0.6)),
        45: dict(yaw=70, lean=20, right=paw(12, 20, 0, 0.65), left=paw(-14, 0, 0, 0.6)),
        49: dict(yaw=-40, lean=34, side=-6, x=0.1, y=-1.15, z=-1.5, right=paw(-6, -10, 0, 0.7), left=paw(-8, 8, 0, 0.7)),
        52: dict(yaw=-78, lean=30, side=-10, y=-1.2, right=paw(-34, -14, 0, 0.7), left=paw(-22, 8, 0, 0.7)),
        68: dict(yaw=-84, lean=30, side=-11, x=0.12, y=-1.28, z=-1.45, right=paw(-40, -18, 0, 0.6), left=paw(-24, 2, 0, 0.62)),
        82: dict(yaw=-42, lean=14, side=0, y=-0.9, z=-0.5)},
        [("right", 27, 30), ("left", 27, 30), ("right", 47, 51), ("left", 47, 51)])
    c.feet(10, (0.95, 1.1, 0, -30), (-0.8, -0.8, 0, 6))
    c.feet(26, (0.95, 1.1, 0, -30), (-0.8, -0.8, 0, 6))
    c.feet(30, left=(-0.95, -2.7, 0, 5), ease="in")
    c.feet(35, (1.05, 0.4, 0, -20), (-0.95, -2.7, 0, 5))
    c.feet(47, (1.05, 0.4, 0, -20), (-0.95, -2.7, 0, 5))
    c.feet(53, (1.15, 0.6, 0, -55), (-0.95, -2.7, 0, -20), "out")
    c.feet(70, (1.15, 0.6, 0, -55), (-0.95, -2.7, 0, -20))
    c.looks(f8=(10, 0, 0), f26=(-6, 0, 0), f31=(8, 0, 0), f39=(4, 0, 0), f52=(6, 0, 0), f68=(8, 0, 0))
    return c.times(maw=8, trail_on=26, hit1=30, hit2=39, hit3=49, trail_off=58, recover=68)


def wild_hunt():
    """X. Curls up, throws the chest open and howls; runs in low with a rake for each paw, one whirl with both, up, and falls on it."""
    c = begin("x", 196)
    c.prowl({
        14: dict(yaw=0, lean=40, side=0, x=0, y=-1.2, z=0.2, right=paw(40, -40, 0, 0.0), left=paw(-40, -46, 0, 0.0)),
        19: dict(lean=42, y=-1.22, z=0.25, right=paw(44, -42, 0, 0.0), left=paw(-44, -48, 0, 0.0)),
        26: dict(yaw=0, lean=-26, y=-0.25, z=-0.3, right=paw(-98, -14, 0, 0.6), left=paw(98, -14, 0, 0.6)),
        31: dict(lean=-33, y=-0.32, z=-0.35, right=paw(-112, -36, 0, 0.7), left=paw(112, -36, 0, 0.7)),
        38: dict(lean=-31, y=-0.36, right=paw(-108, -31, 0, 0.65), left=paw(108, -31, 0, 0.65)),
        46: dict(yaw=0, lean=-35, y=-0.3, z=-0.35, right=paw(-114, -38, 0, 0.7), left=paw(114, -38, 0, 0.7)),
        56: dict(yaw=-6, lean=54, y=-1.25, z=0.7, right=paw(-6, -32, 0, 0.0), left=paw(8, -32, 0, 0.0)),
        61: dict(yaw=-10, lean=58, y=-1.35, z=0.85, right=paw(-10, -34, 0, 0.0), left=paw(8, -34, 0, 0.0)),
        66: dict(yaw=-50, lean=50, side=0, y=-0.9, z=-0.5, right=paw(-80, -4, 0, 0.4), left=paw(50, 0, 0, 0.5)),
        69: dict(yaw=-54, lean=42, y=-0.95, z=-0.9, right=paw(-84, 0, 0, 0.5), left=paw(70, 0, 0, 0.5)),
        71: dict(yaw=8, lean=40, z=-1.3, right=paw(-40, 0, 0, 0.7), left=paw(100, 4, 0, 0.5)),
        72: dict(yaw=34, lean=40, y=-1.1, z=-1.4, right=paw(-24, -2, 0, 0.7), left=paw(110, 8, 0, 0.5)),
        74: dict(yaw=62, lean=38, side=6, right=paw(6, -4, 0, 0.7), left=paw(116, 8, 0, 0.5)),
        78: dict(yaw=68, lean=38, side=6, y=-1.15, z=-1.4, right=paw(12, -8, 0, 0.6), left=paw(110, -20, 0, 0.4)),
        82: dict(yaw=58, lean=34, y=-1.2, right=paw(6, -10, 0, 0.5), left=paw(88, -32, 0, 0.4)),
        85: dict(yaw=-2, lean=18, side=0, y=-0.7, z=-1.4, right=paw(-60, -10, 0, 0.4), left=paw(22, -14, 0, 0.7)),
        86: dict(yaw=-22, lean=10, y=-0.5, right=paw(-80, -10, 0, 0.4), left=paw(14, 14, 0, 0.7)),
        88: dict(yaw=-52, lean=0, side=-8, y=-0.25, z=-1.4, right=paw(-96, -14, 0, 0.5), left=paw(4, 52, 0, 0.7)),
        91: dict(yaw=-62, lean=-2, y=-0.3, right=paw(-100, -14, 0, 0.5), left=paw(0, 60, 0, 0.65)),
        96: dict(yaw=-70, lean=14, side=-4, y=-1.0, z=-1.2, right=paw(-92, -8, 0, 0.4), left=paw(20, 20, 0, 0.5)),
        99: dict(yaw=-20, lean=24, side=0, y=-1.15, right=paw(-88, -4, 0, 0.6), left=paw(70, 4, 0, 0.6)),
        103: dict(yaw=110, lean=26, y=-1.1, z=-1.3, right=paw(-88, -2, 0, 0.7), left=paw(88, 0, 0, 0.7)),
        106: dict(yaw=240, lean=22, y=-1.05, z=-1.1, right=paw(-88, -2, 0, 0.7), left=paw(88, 0, 0, 0.7)),
        109: dict(yaw=318, lean=26, y=-1.2, z=-0.7, right=paw(-80, -14, 0, 0.5), left=paw(80, -10, 0, 0.5)),
        114: dict(yaw=342, lean=38, side=0, y=-1.4, z=-0.2, right=paw(-60, -56, 0, 0.0), left=paw(50, -50, 0, 0.0)),
        118: dict(yaw=350, lean=8, y=1.6, z=-0.2, right=paw(0, 60, 10, 0.4), left=paw(0, 70, 10, 0.4)),
        124: dict(yaw=325, lean=-22, y=4.2, z=0, right=paw(0, 142, 10, 0.5), left=paw(20, 40, 10, 0.6)),
        134: dict(yaw=310, lean=-30, y=4.8, z=0.2, right=paw(0, 158, 10, 0.6), left=paw(36, 30, 10, 0.7)),
        137: dict(yaw=316, lean=-10, y=4.2, z=0, right=paw(0, 150, 10, 0.6), left=paw(50, 24, 0, 0.7)),
        141: dict(yaw=364, lean=38, y=1.6, z=-0.9, right=paw(0, 84, 0, 0.7), left=paw(80, 30, 0, 0.6)),
        143: dict(yaw=384, lean=50, y=-0.6, z=-1.4, right=paw(-18, -10, 0, 0.7), left=paw(100, 34, 0, 0.6)),
        145: dict(yaw=392, lean=54, side=0, y=-1.15, z=-1.5, right=paw(-26, -25, 0, 0.6), left=paw(110, 44, 0, 0.7)),
        150: dict(lean=50, y=-1.05, right=paw(-28, -24, 0, 0.55), left=paw(112, 46, 0, 0.7)),
        168: dict(yaw=396, lean=54, side=0, y=-1.2, z=-1.55, right=paw(-30, -23, 0, 0.55), left=paw(112, 36, 0, 0.6)),
        182: dict(yaw=356, lean=26, side=1, y=-0.95, z=-0.5)},
        [("right", 69, 73), ("left", 84, 88), ("right", 100, 107), ("left", 100, 107), ("right", 139, 144)], turns=1)
    c.feet(12, (0.85, 0.7, 0, -20), (-0.8, -0.6, 0, 10))
    c.feet(20, (0.85, 0.7, 0, -20), (-0.8, -0.6, 0, 10))
    c.feet(26, (1.05, 0.5, 0, -25), (-1.05, -0.9, 0, 20))
    c.feet(47, (1.05, 0.5, 0, -25), (-1.05, -0.9, 0, 20))
    c.feet(55, (0.9, 2.3, 0, -14), (-0.9, 1.7, 0, 10))
    c.feet(63, (0.9, 2.3, 0, -14), (-0.9, 1.7, 0, 10))
    c.feet(72, (0.85, -2.9, 0, 10), (-0.75, 0.4, 0, 30), "inout")
    c.feet(80, (0.85, -2.9, 0, 10), (-0.8, 0.7, 0, 40))
    c.feet(87, (0.85, -0.2, 0, -30), (-0.75, -2.7, 0, -10), "inout")
    c.feet(97, (0.85, -0.2, 0, -30), (-0.75, -2.7, 0, -10))
    c.feet(106, (0.95, 0.5, 0, -30), (-0.95, -0.9, 0, 10), "inout")
    c.feet(115, (0.95, 0.5, 0, -30), (-0.95, -0.9, 0, 10), ride=0)
    c.feet(118, (0.7, 0.6, 0.1, 0), (-0.65, -0.3, 0.1, 0), "linear", ride=1)
    c.feet(126, (0.65, 1.0, 0.8, 0), (-0.65, -0.9, 1.1, 0))
    c.feet(136, (0.65, 1.1, 0.9, 0), (-0.65, -1.0, 1.2, 0), ride=1)
    c.feet(141, (0.8, -0.2, 0.3, 0), (-0.8, -0.2, 0.5, 0), "linear", ride=1)
    c.feet(143, (0.95, -3.1, 0, 10), (-0.95, 0.1, 0, 35), "linear", ride=0)
    c.feet(149, left=(-0.95, 0.4, 0, 45), ease="out")
    c.feet(170, (0.95, -3.1, 0, 10), (-0.95, 0.4, 0, 45))
    c.looks(f14=(-10, 0, 0), f20=(-14, 0, 0), f27=(48, 0, 0), f47=(56, 0, 0), f55=(12, 0, 0), f72=(8, 0, 0), f96=(0, 0, 0),
            f114=(6, 0, 0), f126=(-6, 0, 0), f143=(6, 0, 0), f168=(12, 0, 0))
    return c.times(howl=26, coil=56, run=64, trail_on=68, hit1=72, hit2=86, hit3=103, peak=124, hit4=143, trail_off=146, recover=166)


CLIPS = {"q": pounce, "e": open_wounds, "r": hunters_mark, "c": spirit_maw, "x": wild_hunt}
