"""Melodin, lute: two blows. The whole body winds the lute up, holds, and puts the bowl in; it stops dead there, the pick hand
climbs over the head and comes down through everything. Enemies, beats and travel: ../../finishers/melodin.py. The body is
placed by stuck6, and press() keeps the bowl a little way into whatever it lies on."""
import rigmath as R
from melodin_home import HOME
from stuck6 import draw, home_row, press

# where the pick hand is on the handle when it strums: down by the bowl
STRUM = -0.8


def legs(d, first, last, right=None, left=None):
    """Planted feet, (beside, ahead of, turn) from the middle of where the hip goes meanwhile."""
    for side, x, spot in (("right", 0.5, right), ("left", -0.5, left)):
        if spot:
            hips = []
            for f in range(first, last + 1):
                q, root = R.motion(d.sample(f, resolved=False)["hips"]).point((x, -1, 0)), d.root(f).p
                hips.append((root[0] + q[0], root[2] + q[2]))
            mx, mz = ((min(h[i] for h in hips) + max(h[i] for h in hips)) / 2 for i in (0, 1))
            d.foot(side, first, last, mx + spot[0], mz - spot[1], spot[2])


def stance(d, first, last, at=0):
    p = d.root(at).p
    for side in ("right", "left"):
        x, z, _, turn = HOME[side + "_foot"][:4]
        d.foot(side, first, last, x + p[0], z + p[2], turn)


def head(d, *keys):
    for f, p, gaze in keys:
        d.key(f, "inout", head=(p, 0, 0), gaze=gaze)


def turned(t, **row):
    """A row of a body that has gone t degrees round: everything that is a way goes round with it."""
    for name in ("w", "ay", "by", "fy"):
        if name in row:
            row[name] += t
    return row


def small(d):
    """wound right back over her head, down flat on it in three frames, dead still on the bowl, then the pick arm comes down on it"""
    b = d.pair.beats
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    home = home_row(d)
    stuck = dict(on=1, depth=2.7, level=1, join=1, at=1.05)
    hit = dict(**dict(stuck, at=0.2, join=0), x=0, y=-0.65, z=-0.2, p=-40, w=-12, r=-4, ay=-20, al=20, s=0.75, by=0, bt=-20, fy=-140, fl=-5, fs=0.4)
    wound = dict(x=0.1, y=-0.4, z=0.5, p=16, w=-62, r=6, ay=-40, al=87, s=0.5, by=8, bt=196, join=1, at=-0.6, fy=-60, fl=30, fs=0)
    creep = dict(wound, y=-0.48, z=0.6, p=21, w=-70, al=89, bt=204)
    knots = [0, 6, 10, c - 4, c - 2, c, c + 6, c + 8, c + 10, c + 13, c + 16, c + 21, h - 7, h - 3, h + 1, k, k + 3, n]
    # the plant's chest is high: the bowl comes in tilted up at it, or he is lifted off the floor after it
    up = {"spitter": 34, "boar": 24, "wolf": 24}.get(d.kind, 0)
    # and against the near side of it, not on top
    back = (0, 0.3, 1) if up else (0, 1, 0.25)
    hit = dict(hit, bt=hit["bt"] + up)
    draw(d, offset=press(d, back, knots, (c, c + 5, c + 1), bite=0.24, most=2.2), keep=(c, h + 1, (0, 0.3 if up else 1, 1 if up else 0.25), 0.33), rows={
        0: home,
        6: dict(x=0.1, y=-0.6, z=0.4, p=0, w=-30, r=2, ay=-60, al=10, s=0.2, by=-60, bt=60, join=0.8, at=1.0, fy=-40, fl=-30, fs=0),
        10: wound,
        c - 3: creep,
        c - 2: dict(y=-0.35, z=0.1, p=4, w=-36, al=86, bt=122, at=0.2, on=0),
        c - 1: dict(y=-0.6, p=-20, w=-8, al=55, bt=44, on=0.5, depth=2.7),
        c: hit,
        c + 6: hit,
        c + 10: dict(hit, y=-0.56, p=-30, w=-18, s=0.5, r=-2),
        c + 16: dict(hit, y=-0.4, p=-10, w=-28, join=0, fy=-70, fl=55, fs=0.4, r=3),
        h - 7: dict(hit, y=-0.25, z=0, p=8, w=-48, r=7, s=0.55, join=0, at=STRUM, fy=0, fl=104, fs=0.65),
        h + 1: dict(hit, y=-0.3, z=0.05, p=13, w=-54, r=8, s=0.55, join=0, at=STRUM, fy=0, fl=114, fs=0.7),
        k - 1: dict(hit, p=-26, w=-14, join=0.35, at=STRUM, fy=0, fl=25, fs=0.6),
        k: dict(hit, y=-0.62, p=-52, w=30, r=-9, s=0.35, bt=up - 26, join=1, at=STRUM, fy=0, fl=-30),
        k + 3: dict(on=0, x=0, y=-0.7, z=0.2, p=-30, w=36, r=-6, ay=-10, al=45, s=0.6, by=10, bt=60, join=0, fy=150, fl=-55, fs=0.6),
        k + 9: dict(y=-0.55, z=0.6, p=12, w=-30, r=0, ay=-35, al=44, by=10, bt=68, fy=80, fl=-30),
        free: dict(y=-0.6, z=0.65, p=10, al=40, bt=62, fy=110, fl=20),
        82: dict(y=-0.4, z=0.2, p=2, w=-20, ay=-30, al=2, s=0.2, by=-40, bt=24, fy=20, fl=-35, fs=0),
        92: dict(y=-0.5, z=0.1, at=1.05),
        n: home})
    stance(d, 0, 4)
    d.key(8, "inout", right_foot=(0.85, 0.2, 0.4, -55, 0))
    legs(d, 10, c - 3, right=(0.8, -0.95, -55), left=(-0.5, 1.05, -14))
    d.key(c - 2, "linear", left_foot=(-0.6, -1.6, 0.9, 6, 10))
    legs(d, c, h - 7, right=(0.4, -0.65, -30), left=(-0.25, 0.65, 8))
    legs(d, h - 5, h + 1, right=(0.4, -0.65, -36), left=(-0.25, 0.6, 8))
    # she comes off her feet with the strum
    for f, ease in ((k - 1, "linear"), (k + 3, "out")):
        d.key(f, ease, ride=1, right_foot=(0.55, -0.7, 0.9, -20, 30), left_foot=(-0.55, 0.7, 0.9, 10, 30))
    legs(d, k + 7, k + 10, right=(0.4, -0.7, -32), left=(-0.3, 0.6, 12))
    d.key(h + 1, ride=0).key(k + 7, ride=0)
    legs(d, free - 2, 80, right=(0.4, -0.7, -32), left=(-0.3, 0.6, 12))
    stance(d, 92, n)
    d.key(86, "inout", right_foot=(0.75, 0.35, 0.3, -30, 0))
    head(d, (0, 0, 1), (10, -6, 1), (c - 3, -14, 1), (c, 6, 1), (c + 6, 6, 1), (h - 7, -14, 1), (h + 1, -18, 1), (k, 20, 1), (k + 9, -14, 0.4), (n, 0, 1))


def person(v, b):
    """Somebody on one knee: knocked onto his back under the bowl, dead still there, and the chord bounces him off the floor."""
    from bandit6 import FLAT, KNEE, l, r
    c, h, k, n = (b[x] for x in ("contact", "hold", "cut", "length"))
    v.guard(0)
    v.key(c - 7, "inout", hips=(0.05, -1.3, 0.1, -16, -12, 4), head=(30, 0, 4))
    v.key(c - 1, "linear", hips=(0.05, -1.3, 0.12, -4, -12, 4), head=(38, 0, 0), right=KNEE["right"], left=KNEE["left"],
          right_foot=KNEE["right_foot"], left_foot=KNEE["left_foot"])
    under = dict(left=l((-0.9, 0.35, -0.3), 0.2), right=r((0.95, 0.3, -0.3), (0.7, 0.5, -0.5)))
    for f, ease in ((c + 2, "out"), (c + 7, "linear")):
        v.key(f, ease, hips=(0, -1.95, 0.55, 58, -4, 0), head=(-22, 0, 6), **under)
    for f, p, roll in ((c + 14, 46, -5), (c + 21, 56, 4), (h - 4, 48, -3), (h, 58, 0)):
        v.key(f, "inout", hips=(0, -1.95 - (p - 50) * 0.01, 0.55, p, -4, roll), head=(-4 + roll, roll, 6))
    v.key(h, "inout", right_foot=(0.7, 0.9, 0.1, -10), left_foot=(-0.7, -1.0, 0, 6), **under)
    v.key(k, "linear", hips=(0, -1.9, 0.65, 66, -4, 0), head=(20, 0, 0))
    v.key(k + 5, "out", ride=0.8, hips=(-0.1, 0.3, 2.2, 80, 4, 14), head=(30, 0, 0), left=l((-0.85, 0.4, -0.4), 0.2),
          right=r((0.9, 0.4, -0.4), (0.7, 0.6, -0.2)), right_foot=(0.6, -0.7, 0.7, 0), left_foot=(-0.6, -1.0, 0.4, 0))
    down = k + 14
    v.key(down, "in", **{**FLAT, "hips": (-0.3, -1.44, 3.9, 92, 8, 0), "ride": 1})
    v.key(down + 4, "out", hips=(-0.3, -1.1, 4.25, 84, 10, 3), head=(20, 14, 0))
    v.key(down + 9, "in", **{**FLAT, "hips": (-0.3, -1.44, 4.4, 88, 10, 0), "ride": 1})
    v.key(n, "inout", **{**FLAT, "hips": (-0.3, -1.44, 4.4, 86, 10, 0), "ride": 1})


def big(d):
    """a running turn that winds her low, a swing from underneath that takes her off the floor with it, the chord on landing"""
    b = d.pair.beats
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    home = home_row(d)
    stuck = dict(on=1, depth=2.7, level=1, join=1, at=1.05)
    hit = turned(360, **dict(stuck, at=0.2, join=0), x=0, y=1.1, z=-0.2, p=4, w=-16, r=-8, ay=-20, al=32, s=0.75, by=2, bt=40, fy=-150, fl=20, fs=0.5)
    wound = turned(360, x=0.1, y=-0.36, z=0.5, p=-20, w=-75, r=9, ay=-160, al=-25, s=0.55, by=-168, bt=-8, join=1, at=-0.6, fy=-70, fl=-30, fs=0)
    creep = dict(wound, y=-0.42, z=0.62, p=-25, w=wound["w"] - 8, al=-28, bt=-16)
    knots = [0, 6, 10, c - 3, c - 1, c, c + 6, c + 8, c + 10, c + 16, h - 8, h + 1, k, k + 3, n]
    draw(d, offset=press(d, (0, -0.7, 1), knots, (c, c + 6, c + 4)), rows={
        0: home,
        3: dict(x=0, y=-0.45, z=0.1, p=-8, w=90, r=4, ay=-10, al=-10, s=0.3, by=-20, bt=10, join=0.7, at=0.8, fy=30, fl=-30, fs=0),
        6: dict(y=-0.4, z=0.2, p=-10, w=195, ay=95, al=-20, by=80, bt=0),
        10: wound,
        c - 3: creep,
        c - 2: turned(360, y=-0.75, z=0.2, p=-20, w=-40, ay=-70, al=-55, by=-95, bt=-34, on=0),
        c - 1: turned(360, y=-0.3, p=-10, w=-8, ay=-35, al=-25, by=-30, bt=-4, on=0.5, depth=2.7),
        c: hit,
        c + 6: hit,
        c + 10: dict(hit, y=-0.6, p=-26, w=hit["w"] - 5, r=-3, bt=26, s=0.5),
        c + 16: dict(hit, y=-0.45, p=-8, w=350, join=0, fy=290, fl=55, fs=0.4, r=3, al=16, bt=30),
        h - 8: dict(hit, y=-0.25, z=0, p=10, w=318, r=7, al=16, s=0.55, bt=30, join=0, at=STRUM, fy=360, fl=104, fs=0.65),
        h + 1: dict(hit, y=-0.2, z=0.05, p=14, w=310, r=8, al=16, s=0.55, bt=32, join=0, at=STRUM, fy=360, fl=114, fs=0.7),
        k - 1: dict(hit, y=-0.5, p=-20, w=355, al=14, join=0.35, at=STRUM, fy=360, fl=25, fs=0.6, bt=30),
        k: dict(hit, y=-0.65, p=-48, w=390, r=-9, al=12, s=0.35, bt=20, join=1, at=STRUM, fy=360, fl=-30),
        k + 3: turned(360, on=0, x=0, y=-0.75, z=0.2, p=-28, w=42, r=-6, ay=-5, al=45, s=0.6, by=15, bt=62, join=0, fy=150, fl=-55, fs=0.6),
        k + 9: turned(360, y=-0.6, z=0.75, p=14, w=-26, r=0, ay=-40, al=62, by=25, bt=98, fy=85, fl=-25),
        free + 6: turned(360, y=-0.65, z=0.8, p=12, w=-30, al=58, bt=106, fy=110, fl=15),
        90: turned(360, y=-0.45, z=0.3, p=2, w=-20, ay=-30, al=4, s=0.2, by=-40, bt=24, fy=20, fl=-35, fs=0),
        100: dict(y=-0.5, z=0.1, at=1.05),
        n: home_row(d, turn=360)})
    stance(d, 0, 1)
    d.key(1, ride=0)
    # round on one foot while she runs in, the other drawn up
    for f, up in ((3, 0.7), (6, 0.9)):
        d.key(f, "inout", ride=1, right_foot=(0.45, 0.0, 0.1, 0, 0), left_foot=(-0.8, 0.2, up, 0, 0))
    d.key(9, "linear", ride=1)
    legs(d, 10, c - 3, right=(0.8, -0.95, -55), left=(-0.55, 1.05, -20))
    d.key(c - 2, ride=0)
    # off the floor with the swing, hangs there for the stop, lands hard
    for f, ease in ((c, "out"), (c + 6, "linear")):
        d.key(f, ease, ride=1, right_foot=(0.55, -0.7, 0.9, -10, 40), left_foot=(-0.55, 0.7, 1.2, 10, 30))
    legs(d, c + 10, h - 8, right=(0.4, -0.65, -40), left=(-0.25, 0.65, 6))
    d.key(c + 10, ride=0)
    legs(d, h - 6, k + 1, right=(0.4, -0.65, -36), left=(-0.25, 0.6, 8))
    legs(d, free - 2, 86, right=(0.4, -0.7, -36), left=(-0.3, 0.55, 10))
    d.key(93, "inout", right_foot=(0.75, 0.35, 0.3, -30, 0))
    stance(d, 100, n)
    head(d, (0, 0, 1), (10, 4, 1), (c - 3, -4, 1), (c, -16, 1), (c + 6, -16, 1), (h - 8, -18, 1), (h + 1, -20, 1), (k, 16, 1), (k + 9, -12, 0.5), (n, 0, 1))


def boss(d):
    """one turn that winds her, the lute round in three frames into its chest, then rides the bowl down with her as she folds"""
    b = d.pair.beats
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    home = home_row(d)
    stuck = dict(on=1, depth=2.7, level=1, join=1, at=1.05)
    hit = turned(360, **dict(stuck, at=0.2, join=0), x=0, y=-0.5, z=-0.2, p=-28, w=-16, r=-7, ay=-24, al=22, s=0.75, by=0, bt=6, fy=-145, fl=0, fs=0.4, oy=0)
    wound = turned(360, x=0.1, y=-0.36, z=0.4, p=-10, w=-95, r=9, ay=-162, al=4, s=0.55, by=-166, bt=10, join=1, at=-0.6, fy=-70, fl=-20, fs=0, oy=0)
    creep = dict(wound, y=-0.42, z=0.52, p=-14, w=wound["w"] - 8, al=8, bt=15)
    knots = [0, 8, 13, c - 3, c - 1, c, c + 6, c + 8, 36, 44, 50, h - 7, h + 1, k, k + 3, n]
    draw(d, offset=press(d, (0, 0.15, 1), knots, (c, c + 6, c + 2)), rows={
        0: home,
        4: dict(x=0.05, y=-0.6, z=0.3, p=-10, w=80, r=3, ay=0, al=-15, s=0.3, by=-10, bt=-8, join=0.7, at=0.9, fy=20, fl=-30, fs=0),
        8: dict(y=-0.45, z=0.2, p=-6, w=180, ay=90, al=-8, by=80, bt=2),
        13: wound,
        c - 3: creep,
        c - 2: turned(360, y=-0.7, z=0.2, p=-16, w=-55, ay=-70, al=12, by=-100, bt=10, on=0),
        c - 1: turned(360, y=-0.55, p=-22, w=-12, ay=-40, al=18, by=-40, bt=8, on=0.5, depth=2.7),
        c: hit,
        c + 6: hit,
        36: dict(hit, y=-0.6, p=-34, w=345, s=0.6, bt=-12),
        44: dict(hit, y=-0.68, p=-44, w=342, r=-3, s=0.5, bt=-30, oy=-0.15),
        50: dict(hit, y=-0.72, p=-32, w=348, r=3, s=0.55, bt=-30, join=0, fy=290, fl=55, fs=0.4, oy=-0.1),
        h - 7: dict(hit, y=-0.45, p=-16, w=330, r=7, s=0.55, bt=-28, join=0, at=STRUM, fy=360, fl=104, fs=0.65),
        h + 1: dict(hit, y=-0.4, p=-12, w=322, r=8, s=0.55, bt=-28, join=0, at=STRUM, fy=360, fl=114, fs=0.7),
        k - 1: dict(hit, y=-0.62, p=-34, w=362, join=0.35, at=STRUM, fy=360, fl=25, fs=0.6, bt=-32),
        k: dict(hit, y=-0.68, p=-52, w=390, r=-9, s=0.35, bt=-36, join=1, at=STRUM, fy=360, fl=-30, oy=-0.15),
        k + 3: turned(360, on=0, x=0, y=-0.75, z=0.2, p=-32, w=40, r=-6, ay=-5, al=40, s=0.6, by=15, bt=40, join=0, fy=150, fl=-55, fs=0.6, oy=0),
        k + 12: turned(360, y=-0.6, z=0.6, p=14, w=-36, r=0, ay=-40, al=60, by=25, bt=100, fy=85, fl=-25),
        free + 8: turned(360, y=-0.65, z=0.6, p=10, al=56, bt=108, fy=110, fl=15),
        112: turned(360, y=-0.45, z=0.2, p=2, w=-20, ay=-30, al=4, s=0.2, by=-40, bt=24, fy=20, fl=-35, fs=0),
        120: dict(y=-0.5, z=0.1, at=1.05),
        n: home_row(d, turn=360)})
    stance(d, 0, 1)
    d.key(1, ride=0)
    for f, up in ((4, 0.6), (8, 0.9)):
        d.key(f, "inout", ride=1, right_foot=(0.45, 0.0, 0.1, 0, 0), left_foot=(-0.8, 0.2, up, 0, 0))
    d.key(11, "linear", ride=1)
    legs(d, 13, c - 3, right=(0.8, -0.95, -55), left=(-0.55, 1.05, -20))
    d.key(c - 2, ride=0)
    d.key(c - 1, "linear", left_foot=(-0.6, -1.7, 0.7, 6, 10))
    legs(d, c, 34, right=(0.35, -0.65, -36), left=(-0.2, 0.55, 4))
    legs(d, 37, h - 7, right=(0.35, -0.7, -36), left=(-0.2, 0.55, 4))
    legs(d, h - 5, k + 1, right=(0.35, -0.65, -36), left=(-0.2, 0.6, 6))
    legs(d, free - 2, 108, right=(0.4, -0.7, -36), left=(-0.3, 0.55, 10))
    d.key(115, "inout", right_foot=(0.75, d.root(n).p[2] + 0.35, 0.3, -30, 0))
    stance(d, 122, n, n)
    head(d, (0, 0, 1), (13, 6, 1), (c - 3, 2, 1), (c, -6, 1), (c + 6, -6, 1), (44, 14, 1), (h - 7, -10, 1), (h + 1, -14, 1), (k, 22, 1), (k + 12, -14, 0.5), (n, 0, 1))


def giant(d):
    """up onto its open hand, reared right back, the bowl rammed into the open gate and left there, one strum and it blows her off"""
    b = d.pair.beats
    c, h, k, free, n = (b[x] for x in ("contact", "hold", "cut", "free", "length"))
    home = home_row(d)
    stuck = dict(on=1, depth=2.7, level=1, join=1, at=1.05, oz=0.6)
    hit = dict(**dict(stuck, join=0), x=0, y=-0.7, z=-0.1, p=-36, w=8, r=-4, ay=-24, al=-12, s=0.75, by=0, bt=-8, fy=-145, fl=0, fs=0.4)

    def landed(f, x, height, z):
        """x, y, z of a row for a spot of the pair while the root is still up on the hand."""
        p = d.seen(f, d.pair.spot(x, 3 + height, z))
        return dict(x=p[0], y=p[1], z=p[2])
    far = d.pair.far
    draw(d, rows={
        0: home,
        11: dict(x=0, y=-0.65, z=0.3, p=-12, w=-20, r=0, ay=-60, al=-30, s=0.1, by=-60, bt=20, join=0.8, at=1.05, fy=-40, fl=-40, fs=0),
        18: dict(y=0.3, z=0, p=-18, ay=-40, al=20, s=0.4, by=-20, bt=70, join=1),
        c - 12: dict(x=0, y=-0.6, z=0.5, p=18, w=-80, r=6, ay=-90, al=90, s=0.55, by=-10, bt=196, join=1, at=-0.6),
        c - 3: dict(y=-0.7, z=0.66, p=23, w=-88, r=7, al=96, bt=207),
        c - 2: dict(y=-0.4, z=0.2, p=4, w=-48, al=80, bt=118, on=0),
        c - 1: dict(p=-20, w=-14, al=30, bt=34, on=0.5, depth=2.7, oz=0.6),
        c: hit,
        c + 7: hit,
        c + 12: dict(hit, y=-0.6, p=-28, w=0, s=0.55),
        c + 18: dict(hit, y=-0.4, p=-12, w=-28, join=0, fy=-70, fl=55, fs=0.4, r=3),
        h - 6: dict(hit, y=-0.2, p=6, w=-46, r=7, s=0.55, join=0, at=STRUM, fy=0, fl=104, fs=0.65),
        h + 4: dict(hit, y=-0.15, p=12, w=-54, r=8, s=0.55, join=0, at=STRUM, fy=0, fl=114, fs=0.7),
        k - 1: dict(hit, y=-0.5, p=-22, w=-14, join=0.35, at=STRUM, fy=0, fl=25, fs=0.6),
        k: dict(hit, y=-0.8, p=-50, w=18, r=-9, s=0.35, bt=-14, join=1, at=STRUM, fy=0, fl=-30),
        k + 6: dict(on=0, x=0, y=0.4, z=1.2, p=28, w=-20, r=0, ay=-15, al=40, s=0.5, by=10, bt=70, join=0, fy=60, fl=20, fs=0.5),
        k + 14: dict(**landed(k + 14, 0.3, 1.6, -far + 2.4), p=30, w=-20, al=64, by=25, bt=110, fy=80, fl=30),
        k + 24: dict(**landed(k + 24, 0.2, -0.95, -far + 1.0), p=-14, w=-30, ay=-30, al=20, s=0.3, by=-20, bt=60, fy=90, fl=-25),
        k + 32: dict(**landed(k + 32, 0.1, -0.5, -far + 0.7), p=10, al=56, by=20, bt=104, fy=110, fl=10),
        124: dict(**landed(124, 0, -0.45, -far + 0.1), p=2, w=-20, ay=-30, al=4, s=0.2, by=-40, bt=24, fy=20, fl=-35, fs=0, at=1.05),
        n: home})
    spot = d.pair.spot
    stance(d, 0, 9)
    d.key(9, "linear", ride=0)
    d.key(15, "inout", ride=1, right_foot=(0.55, -0.6, 1.0, -10, 0), left_foot=(-0.55, 0.3, 0.6, 10, 0))
    palm = d.pair.on(26, "RightHand", -0.35, -6.5), d.pair.on(26, "RightHand", 0.45, -6.5)
    d.tread("right", 22, k - 1, palm[0], turn=-20)
    d.tread("left", 24, k - 1, palm[1], turn=8)
    d.key(21, ride=0).key(k - 1, ride=0)
    # blown off backwards, the legs fly up
    d.key(k + 6, "out", ride=1, right_foot=(0.55, -1.0, 0.8, -10, 0), left_foot=(-0.55, -0.6, 0.4, 10, 0))
    d.key(k + 15, "inout", ride=1, right_foot=(0.55, -0.3, 0.9, -20, 0), left_foot=(-0.55, 0.5, 0.5, 10, 0))
    for side, x, z, turn in (("right", 0.65, -0.3, -35), ("left", -0.65, -1.6, 10)):
        p = d.seen(0, spot(x, 0, -far + 0.7 - z))
        d.foot(side, k + 23, 112, p[0], p[2], turn)
    d.key(k + 22, ride=0)
    d.key(118, "inout", right_foot=(0.75, 0.35, 0.3, -30, 0))
    stance(d, n - 14, n, n)
    head(d, (0, 0, 1), (18, -16, 1), (c - 3, -14, 1), (c, 6, 1), (c + 7, 6, 1), (h - 6, -14, 1), (h + 4, -18, 1), (k, 18, 1), (k + 14, -10, 0.2), (k + 30, -6, 0.6), (n, 0, 1))

