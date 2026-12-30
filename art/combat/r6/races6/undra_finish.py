"""Undra, tide staff, carries nothing by force: a whirlpool round her, a waterspout under it, three waves, and one long
wave up to the furnace. The enemies and the beats: ../finishers/undra.py. Written with the helpers of pair6.py.

The thrust is the whole length of her: coiled side on with the butt behind, then the back leg straight, both arms and the
staff in one line. While she holds, the water keeps moving her."""
from math import atan2, cos, degrees, radians, sin

from both_fists import both_fists, thin
from clip6 import fist
from undra_home import EDGE, HOME, LEAD, REST

RIGHT, LEFT = HOME["right_foot"], HOME["left_foot"]
# from the fist to the chest: the end of the staff is about a stud past the middle of it
IN = 4.0
# a thick beast takes more of the staff before the end is where it should be
DEEP = {"slime": 0.2, "wolf": 0.2, "boar": 0.45, "oni": 0.55, "wendigo": 0.95}


def start(d):
    d.reach = IN + DEEP.get(d.kind, 0)
    d.guard(0)
    d.key(0, grip=1, grip_at=LEAD)
    return d.pair.beats


def planter(d):
    """A foot on a spot of the ground told from the root in one frame, and never further out than the leg of the body there."""
    def plant(side, first, last, x, z, turn, mid=None):
        d.baked = None
        m = first if mid is None else mid
        root = d.root(m)
        hips = root.point(d.sample(m, resolved=False)["hips"][:3])
        dx, dz = root.p[0] + x - hips[0], root.p[2] + z - hips[2]
        near = min(1.0, 1.35 / max(0.01, (dx * dx + dz * dz) ** 0.5))
        d.foot(side, first, last, hips[0] + dx * near, hips[2] + dz * near, turn)
    return plant


def finish(d, keep):
    both_fists(d)
    thin(d, 2, keep)


def free_hand(d, f, ease, way, left_aim=(-0.4, 0.2, -0.9), slide=0.3):
    d.key(f, ease, grip=0, left=fist("left", way, left_aim, None, slide))


def small(d):
    """spears it, swings it once all round herself on the end of the staff, and lets the whirlpool throw it"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    plant = planter(d)

    def bearing(f):
        x, _, z = d.chest(f)
        return degrees(atan2(-x, -z))

    around, last = {}, 0.0
    for f in range(c, h + 1):
        a = bearing(f)
        a += 360 * round((last - a) / 360)
        around[f] = last = a
    rows = {
        0: {**REST, "on": 0, "depth": d.reach},
        6: dict(yaw=-70, lean=2, side=-4, x=0.15, y=-0.88, z=0.45, arm=40, lift=-30, blade=2, tilt=6, slide=-0.2),
        c - 4: dict(yaw=-76, lean=0, y=-0.94, z=0.6, arm=46, lift=-28, blade=0, tilt=6, slide=-0.25, on=0),
        c - 2: dict(yaw=-36, lean=18, side=0, x=0, y=-0.92, z=-0.4, arm=24, lift=-28, tilt=-4, slide=0.4, on=0.5),
        c: dict(yaw=around[c] - 4, lean=28, y=-0.88, z=-0.9, arm=8, lift=-22, blade=0, tilt=-14, slide=0.45, inn=10, on=1, depth=d.reach),
    }
    for f in range(c + 4, h - 2, 3):
        t = (f - c) / (h - c)
        lag = around[f] - around[max(c, f - 4)]
        # the hips are ahead of the staff while it is slow, and it drags her round once it is fast
        rows[f] = dict(yaw=around[f] - 18 + lag * 0.3, lean=max(-18, 22 - 46 * t), side=-10 * min(1, t * 2), x=0,
                       y=-0.9 + 0.35 * sin(t * 7), z=-0.3 + 0.5 * t, arm=16, lift=-18 + 26 * t, blade=around[f], tilt=-6 + 16 * t,
                       slide=0.55, inn=12, on=1)
    end = around[h]
    turns = 360 if end > 180 else 0
    rows.update({
        h: dict(yaw=end - 16, lean=-18, side=-10, y=-0.8, z=0.25, arm=14, lift=6, blade=end, tilt=8, slide=0.55, inn=12, on=1, depth=d.reach),
        k: dict(yaw=turns + 22, lean=6, side=0, y=-0.5, z=-0.2, arm=6, lift=40, blade=turns + 10, tilt=50, slide=0.45, inn=0, on=0),
        k + 4: dict(yaw=turns + 62, lean=-14, side=8, y=-0.84, z=-0.1, arm=-10, lift=46, blade=turns + 50, tilt=62, slide=0.45),
        k + 12: dict(yaw=turns + 56, lean=-10, y=-0.88, z=0.0, arm=-14, lift=40, blade=turns + 66, tilt=56),
        free + 4: dict(yaw=turns - 20, lean=6, side=2, y=-0.86, z=0.1, arm=10, lift=-20, blade=turns + 30, tilt=26, slide=0.3),
        n: {**REST, "yaw": REST["yaw"] + turns, "blade": REST["blade"] + turns}})
    d.sweep(rows, {0: EDGE})
    d.key(0, left=HOME["left"], head=(0, 0, 0))
    d.key(c, head=(4, 0, 0))
    d.key(h, head=(-6, 10, 0))
    d.key(k - 4, grip=1)
    free_hand(d, k + 3, "out", (-0.95, 0.35, 0.15))
    free_hand(d, k + 12, "inout", (-0.9, 0.1, 0.4))
    d.key(free + 6, "inout", grip=0, left=fist("left", (-0.7, -0.5, -0.5), (0, 0.4, -0.9)), head=(4, 0, 0))
    d.key(free + 14, "inout", grip=1)
    plant("right", 0, 4, RIGHT[0], RIGHT[1], RIGHT[3])
    plant("left", 0, 9, LEFT[0], LEFT[1], LEFT[3])
    plant("right", 7, c, 0.8, 1.25, -52)
    plant("left", c, c + 4, -0.55, -2.0, 0)

    def turned(x, z, a):
        a = radians(a)
        return x * cos(a) + z * sin(a), -x * sin(a) + z * cos(a)

    # she steps round with it, one foot always on the ground
    f, side, stops = c + 6, "right", []
    while f < h - 2:
        span = max(4, int(9 - 5 * (f - c) / (h - c)))
        stops.append((side, f, min(h, f + span)))
        side = "left" if side == "right" else "right"
        f += span
    for side, first, last_ in stops:
        a = around[min(h, last_)] - 18
        x, z = turned(0.95, 0.7, a) if side == "right" else turned(-0.75, -0.95, a)
        plant(side, first, last_, x, z, (RIGHT[3] if side == "right" else LEFT[3]) + a)
    for side, x, z, at in (("left", -1.0, -0.9, k), ("right", 1.0, 0.8, k + 3)):
        x, z = turned(x, z, turns + 40)
        plant(side, at, free, x, z, (RIGHT[3] if side == "right" else LEFT[3]) + turns + 40)
    d.foot("left", n - 8, n, LEFT[0], LEFT[1], LEFT[3] + turns)
    d.foot("right", n - 14, n, RIGHT[0], RIGHT[1], RIGHT[3] + turns)
    d.guard(n, "inout", turns=1 if turns else 0)
    finish(d, ((c - 4, c + 2), (h - 2, k + 4)))


def big(d):
    """out of a crouch up under its ribs, stirs it high in the air on the end of the staff, then pours it out over her side"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    plant = planter(d)
    s = d.nearer(c, -4.03)
    rows = {
        0: {**REST, "on": 0, "depth": d.reach},
        8: dict(yaw=-72, lean=18, side=-6, x=0.15, y=-0.96, z=0.45 + s, arm=40, lift=-42, blade=4, tilt=-4, slide=-0.2),
        c - 4: dict(yaw=-78, lean=20, y=-1.02, z=0.55 + s, arm=44, lift=-44, blade=2, tilt=0, slide=-0.25, on=0),
        c - 2: dict(yaw=-38, lean=20, side=0, x=0, y=-0.92, z=-0.3 + s, arm=24, lift=-18, tilt=20, slide=0.4, on=0.5),
        c: dict(yaw=-8, lean=16, y=-0.8, z=-0.7 + s, arm=8, lift=6, blade=0, tilt=28, slide=0.45, inn=12, on=1, depth=d.reach),
        c + 6: dict(yaw=-10, lean=-4, y=-0.45, z=-0.7 + s, lift=26, tilt=40),
    }
    # stirs: the hips draw a ring under the thing, two and a half times
    for i, f in enumerate(range(c + 11, h - 3, 6)):
        a = i * 1.55
        rows[f] = dict(yaw=-14 + 18 * sin(a), lean=-12 + 9 * cos(a), side=9 * sin(a), x=0.32 * sin(a), y=-0.65 + 0.25 * cos(a),
                       z=-0.55 + s + 0.3 * cos(a), arm=12, lift=46 + 8 * cos(a), tilt=56, slide=0.6, on=1)
    rows.update({
        h: dict(yaw=-18, lean=-12, side=0, x=0, y=-0.82, z=-0.4 + s, arm=12, lift=50, blade=0, tilt=58, slide=0.55, inn=12, on=1, depth=d.reach),
        k: dict(yaw=-52, lean=-8, side=-6, y=-0.55, z=-0.4 + s, arm=34, lift=62, blade=-60, tilt=66, slide=0.6, inn=6, on=0),
        k + 3: dict(yaw=-12, lean=10, side=4, y=-0.55, arm=10, lift=60, blade=20, tilt=70, slide=0.45),
        k + 7: dict(yaw=42, lean=30, side=14, y=-0.94, z=-0.8 + s, arm=4, lift=-4, blade=72, tilt=8, slide=0.45),
        k + 11: dict(yaw=58, lean=32, side=16, y=-1.02, z=-0.8 + s, arm=10, lift=-28, blade=104, tilt=-14, slide=0.6),
        k + 20: dict(yaw=52, lean=28, side=12, y=-1.0, z=-0.75 + s, arm=12, lift=-30, blade=110, tilt=-12),
        free + 14: dict(yaw=0, lean=12, side=2, y=-0.84, z=-0.1, arm=20, lift=-36, blade=50, tilt=8, slide=0.2),
        n: {**REST}})
    d.sweep(rows, {0: EDGE})
    d.key(0, left=HOME["left"], head=(0, 0, 0))
    d.key(c - 4, head=(10, 0, 0))
    d.key(c + 2, head=(-12, 0, 0))
    d.key(h, head=(-22, 0, 0))
    d.key(k + 9, head=(10, -18, 0))
    d.key(k - 1, grip=1)
    free_hand(d, k + 4, "out", (-0.95, 0.2, -0.1))
    free_hand(d, k + 16, "inout", (-0.9, -0.2, -0.3))
    d.key(free + 12, "inout", grip=0, left=fist("left", (-0.7, -0.5, -0.5), (0, 0.4, -0.9)), head=(0, 0, 0))
    d.key(free + 20, "inout", grip=1)
    plant("right", 0, 4, RIGHT[0], RIGHT[1], RIGHT[3])
    plant("left", 0, c - 6, LEFT[0], LEFT[1], LEFT[3])
    plant("right", 7, c + 14, 1.05, 1.15 + s, -52)
    plant("left", c - 1, k + 2, -0.9, -1.75 + s, 8, c)
    plant("right", c + 20, k + 2, 1.1, 0.7 + s, -44, c + 24)
    plant("right", k + 8, free + 8, 1.05, 0.6, -20, k + 12)
    plant("left", k + 7, free + 8, -0.75, -1.3, 34, k + 12)
    plant("right", n - 8, n, RIGHT[0], RIGHT[1], RIGHT[3], n)
    plant("left", n - 12, n, LEFT[0], LEFT[1], LEFT[3], n)
    d.guard(n, "inout")
    finish(d, ((c - 4, c + 2), (k - 2, k + 12)))


def surf(d, frames, lean=0.0):
    """Feet on the water: they go with the body."""
    for f, tuck in frames:
        d.key(f, "inout", ride=1, right_foot=(0.85, 0.75 - lean, 0.35 * tuck, -40), left_foot=(-0.65, -0.8 - lean, 0.6 * tuck, 10))


def boss(d):
    """steps onto the water and comes down on her with three waves, each from higher up, then throws her arms open"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    plant = planter(d)
    rows = {
        0: {**REST, "on": 0, "depth": IN},
        10: dict(yaw=-70, lean=0, side=-4, x=0.15, y=-0.86, z=0.5, arm=42, lift=-30, blade=4, tilt=4, slide=-0.2),
        c - 5: dict(yaw=-78, lean=-6, y=-0.6, z=0.6, arm=46, lift=-16, blade=2, tilt=4, slide=-0.25, on=0),
        c - 2: dict(yaw=-36, lean=16, side=0, x=0, y=-0.6, z=-0.4, arm=24, lift=-12, tilt=-6, slide=0.45, on=0.5),
        c: dict(yaw=-4, lean=24, y=-0.7, z=-0.8, arm=8, lift=-10, blade=0, tilt=-8, slide=0.45, inn=10, on=1, depth=IN),
        c + 4: dict(lean=28, y=-0.82, z=-0.85),
        # the water draws her back and up, then all of her falls in behind the staff
        32: dict(yaw=-56, lean=-8, y=-0.35, z=0.3, arm=34, lift=-8, slide=0.0, depth=IN + 0.8, inn=6),
        37: dict(yaw=2, lean=34, y=-0.84, z=-0.9, arm=8, lift=-30, slide=0.45, depth=IN - 0.3, inn=10),
        44: dict(yaw=-60, lean=-10, y=-0.3, z=0.35, arm=36, lift=-18, slide=0.0, depth=IN + 0.8, inn=6),
        50: dict(yaw=4, lean=42, y=-0.88, z=-0.95, arm=8, lift=-52, slide=0.45, depth=IN - 0.4, inn=10),
        54: dict(yaw=-22, lean=30, y=-0.6, z=-0.4, arm=18, lift=-50, slide=0.4, depth=IN),
        h: dict(yaw=6, lean=46, side=0, x=0, y=-0.9, z=-1.0, arm=8, lift=-56, blade=0, tilt=-40, slide=0.45, inn=10, on=1, depth=IN - 0.5),
        k: dict(yaw=-18, lean=-2, y=-0.3, z=-0.3, arm=-24, lift=20, blade=-30, tilt=30, slide=0.55, inn=0, on=0),
        k + 6: dict(yaw=0, lean=-22, y=0.1, z=0.1, arm=-40, lift=64, blade=-50, tilt=70, slide=0.45),
        k + 14: dict(yaw=2, lean=-16, y=0.0, arm=-42, lift=60, blade=-54, tilt=72),
        free - 2: dict(yaw=-10, lean=8, y=-0.98, z=0.1, arm=-10, lift=10, blade=-30, tilt=50, slide=0.4),
        free + 10: dict(yaw=-40, lean=8, side=2, y=-0.84, arm=18, lift=-36, blade=0, tilt=24, slide=0.2),
        n: {**REST}}
    d.sweep(rows, {0: EDGE})
    d.key(0, left=HOME["left"], head=(0, 0, 0))
    d.key(c, head=(10, 0, 0))
    d.key(32, head=(2, 0, 0))
    d.key(50, head=(20, 0, 0))
    d.key(h, head=(26, 0, 0))
    d.key(k + 7, head=(-20, 0, 0))
    d.key(free + 10, head=(0, 0, 0))
    d.key(k - 2, grip=1)
    free_hand(d, k + 4, "out", (-0.85, 0.45, -0.2))
    free_hand(d, k + 14, "inout", (-0.9, 0.4, -0.1))
    d.key(free - 2, "inout", grip=0, left=fist("left", (-0.8, -0.4, -0.45), (0, 0.4, -0.9)))
    d.key(free + 9, "inout", grip=1)
    plant("right", 0, 12, RIGHT[0], RIGHT[1], RIGHT[3])
    plant("left", 0, 12, LEFT[0], LEFT[1], LEFT[3])
    d.key(14, ride=0)
    surf(d, ((c - 3, 1.0), (c, 0.4), (28, 0.2), (32, 1.4), (37, 0.5), (44, 1.5), (50, 0.4), (54, 0.9), (h, 0.3)), 0.2)
    surf(d, ((k + 2, 1.6), (k + 12, 1.2), (free - 8, 0.4)))
    d.key(free - 2, ride=0)
    plant("right", free, free + 16, 1.0, 1.0, -52)
    plant("left", free - 1, free + 16, -0.8, -1.0, 8)
    plant("right", n - 12, n, RIGHT[0], RIGHT[1], RIGHT[3], n)
    plant("left", n - 8, n, LEFT[0], LEFT[1], LEFT[3], n)
    d.guard(n, "inout")
    finish(d, ((c - 4, c + 2), (h - 2, k + 6)))


def giant(d):
    """rides one long wave up, lies back with the staff behind her as far as it goes, and puts it into the furnace"""
    b = start(d)
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    plant = planter(d)
    rows = {
        0: {**REST, "on": 0, "depth": IN},
        11: dict(yaw=-66, lean=20, side=-6, y=-0.98, z=0.3, arm=36, lift=-40, blade=4, tilt=0, slide=0.0),
        15: dict(yaw=-70, lean=22, y=-1.02, z=0.35, arm=38, lift=-42, blade=2, tilt=-4),
        22: dict(yaw=-56, lean=-8, side=-8, y=-0.3, z=0.0, arm=30, lift=10, blade=-10, tilt=30, slide=0.2),
        31: dict(yaw=-82, lean=-28, side=-10, y=-0.1, z=0.55, arm=52, lift=20, blade=-4, tilt=22, slide=-0.25),
        c - 4: dict(yaw=-74, lean=-22, y=0.0, z=0.45, arm=48, lift=16, tilt=8, slide=-0.2, on=0),
        c - 2: dict(yaw=-30, lean=16, side=0, x=0, y=-0.3, z=-0.5, arm=22, lift=-6, tilt=-6, slide=0.45, on=0.5),
        c: dict(yaw=4, lean=36, y=-0.7, z=-1.0, arm=8, lift=-18, blade=0, tilt=-10, slide=0.45, inn=10, on=1, depth=IN + 2.6),
        c + 4: dict(lean=40, y=-0.82, z=-1.05, depth=IN + 2.4),
        # the sea pushes and she goes with every push, never still
        c + 11: dict(yaw=-18, lean=20, side=5, x=0.15, y=-0.4, z=-0.6, depth=IN + 2.8),
        c + 18: dict(yaw=10, lean=38, side=-3, x=-0.1, y=-0.8, z=-1.05, depth=IN + 2.35),
        c + 25: dict(yaw=-20, lean=18, side=-5, x=-0.15, y=-0.35, z=-0.6, depth=IN + 2.8),
        h: dict(yaw=12, lean=40, side=0, x=0, y=-0.82, z=-1.1, arm=8, lift=-20, blade=0, tilt=-10, slide=0.45, inn=10, on=1, depth=IN + 2.3),
        k: dict(yaw=-30, lean=0, y=-0.4, z=-0.2, arm=20, lift=20, blade=-44, tilt=36, slide=0.55, inn=0, on=0),
        k + 7: dict(yaw=-20, lean=-24, y=0.1, z=0.1, arm=-40, lift=60, blade=-56, tilt=70, slide=0.45),
        k + 16: dict(yaw=-10, lean=-18, y=0.0, arm=-42, lift=62, blade=-50, tilt=72),
        free - 4: dict(yaw=-10, lean=10, y=-1.0, z=0.0, arm=-6, lift=4, blade=-24, tilt=46, slide=0.4),
        free + 8: dict(yaw=-44, lean=8, side=2, y=-0.86, z=0.1, arm=18, lift=-36, blade=4, tilt=26, slide=0.2),
        n: {**REST}}
    d.sweep(rows, {0: EDGE})
    d.key(0, left=HOME["left"], head=(0, 0, 0))
    d.key(15, head=(-14, 0, 0))
    d.key(31, head=(14, 30, 0))
    d.key(c, head=(16, 0, 0))
    d.key(h, head=(18, 0, 0))
    d.key(k + 7, head=(-18, 0, 0))
    d.key(free + 8, head=(0, 0, 0))
    d.key(k - 2, grip=1)
    free_hand(d, k + 5, "out", (-0.85, 0.45, -0.2))
    free_hand(d, k + 16, "inout", (-0.9, 0.4, -0.1))
    d.key(free - 4, "inout", grip=0, left=fist("left", (-0.8, -0.4, -0.45), (0, 0.4, -0.9)))
    d.key(free + 6, "inout", grip=1)
    plant("right", 0, 14, RIGHT[0], RIGHT[1], RIGHT[3])
    plant("left", 0, 14, LEFT[0], LEFT[1], LEFT[3])
    d.key(16, ride=0)
    surf(d, ((20, 1.2), (24, 0.6), (31, 1.5), (c, 0.8), (c + 4, 0.3), (c + 11, 1.0), (c + 18, 0.4), (c + 25, 1.0), (h, 0.3)), 0.2)
    surf(d, ((k + 4, 1.6), (k + 16, 1.2), (free - 10, 0.4)))
    d.key(free - 4, ride=0)
    plant("right", free - 2, free + 14, 1.0, 1.0, -52)
    plant("left", free - 3, free + 14, -0.8, -1.0, 8)
    plant("right", n - 12, n, RIGHT[0], RIGHT[1], RIGHT[3], n)
    plant("left", n - 8, n, LEFT[0], LEFT[1], LEFT[3], n)
    d.guard(n, "inout")
    finish(d, ((c - 4, c + 2), (h - 2, k + 6)))


def person(v, b):
    """Somebody on one knee: lifted on the staff, flown once round her with everything trailing, and thrown."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))
    far = 4.5
    v.guard(0)
    v.key(c - 6, "inout", hips=(0.05, -1.3, 0.1, -16, -12, 4), head=(24, 0, 4))
    v.key(c - 1, "linear", hips=(0.05, -1.3, 0.12, -12, -12, 4), right=KNEE["right"], left=KNEE["left"], right_foot=KNEE["right_foot"], left_foot=KNEE["left_foot"], ride=0)

    def orbit(f):
        t = min(max((f - 17) / 34, 0), 1)
        return 360 * (t * t * (2.0 - t))

    def on_the_water(f, lift, out, roll):
        # faces the middle of the whirl all the way round, on his back, feet to the outside
        g = orbit(f)
        t = min(max((f - 17) / 34, 0), 1)
        x, z = out * sin(radians(g)), -far + out * cos(radians(g))
        return (x, lift, z, 24 + 40 * t, g, roll)

    # folds over the thrust first
    v.key(c + 2, "out", hips=(0, -0.9, 0.5, -34, 0, 0), head=(-24, 0, 6), right=r((0.6, -0.2, -0.8), (0.3, -0.4, -0.8)), left=l((-0.6, -0.2, -0.8), 0.2))
    for f in range(c + 5, h + 4, 3):
        t = (f - c) / (h - c)
        hips = on_the_water(f, -0.6 + 1.6 * sin(radians(min(t * 1.35, 1) * 90)), far - 0.1 + 0.5 * min(t, 1), 8 * sin(f * 0.4))
        v.key(f, "linear", hips=hips, ride=1, head=(-18, 10 * sin(f * 0.3), 0), right=r((0.95, 0.25 * t, 0.2), (0.8, 0.3, -0.2)),
              left=l((-0.95, 0.2 * t, 0.2), 0.2), right_foot=(0.7, -0.5 - 0.8 * t, 0.6 + 0.6 * t, -10), left_foot=(-0.8, -0.3 - 0.8 * t, 0.3 + 0.5 * t, 10))
    v.key(61, "out", hips=(3.6, 3.6, 2.2, 190, 392, 0), head=(20, 0, 0))
    v.key(67, "linear", hips=(4.4, 2.2, 2.7, 300, 397, 0))
    down = 73
    v.key(down, "in", **{**FLAT, "hips": (5.0, -1.45, 3.0, 450, 400, 0), "ride": 1})
    v.key(down + 4, "out", hips=(5.1, -1.1, 3.2, 440, 403, 3), head=(24, 10, 0), right_foot=(0.6, -1.0, 0.7, -10), left_foot=(-0.7, -0.7, 0.4, 10))
    v.key(down + 9, "in", **{**FLAT, "hips": (5.1, -1.45, 3.4, 449, 400, 0), "ride": 1})
    v.key(n, "linear", **{**FLAT, "hips": (5.1, -1.45, 3.4, 449, 400, 0), "ride": 1})
