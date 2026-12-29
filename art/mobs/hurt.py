"""What every creature on two legs does when it is hit, thrown, held and killed, around its own stance.
wide: how far out its shoulders are, arm: how long the arm is, sag: how far the knees can give."""
from math import cos, pi, sin


def shifted(base, *d):
    return tuple(a + b for a, b in zip(base, d))


def reactions(m, add, s, wide=1.0, arm=2.2, stiff=1.0, jaw=20, foot=.5, lie_hips=-1.22, low=-1.02, claw=False):
    h, c0, d0, k = s["hips"], s["chest"], s["head"], stiff
    rf, lf = s["right_foot"], s["left_foot"]

    def gape(c, *keys):
        for f, w in keys:
            c.extra("Jaw", f, (-w * jaw / 20, 0, 0))

    def arms(c, f, ease, right, left):
        """Places from the shoulder line: x outward, y up from the shoulder, z back, in arm lengths."""
        c.key(f, ease, right=((wide + right[0] * arm, .95 + right[1] * arm, right[2] * arm), (.35, right[3] if len(right) > 3 else -.1, -1)),
              left=((-wide - left[0] * arm, .95 + left[1] * arm, left[2] * arm), (-.35, left[3] if len(left) > 3 else -.1, -1)))

    ways = {"front": (0, 1), "back": (0, -1), "right": (-1, 0), "left": (1, 0)}
    for side, (x, z) in ways.items():
        yaw = -14 if side in ("front", "right") else 14
        c = add(m.clip("hit_light_" + side, 21))
        c.guard(0)
        c.key(2, "expo", hips=shifted(h, x * .26, -.07, z * .28, z * 13, yaw * .6, -x * 12), chest=shifted(c0, z * 30 * k, yaw * 1.5, -x * 25 * k), head=shifted(d0, z * 26 * k, yaw, -x * 26 * k))
        arms(c, 3, "expo", (.35 + x * .15, -.50, -.18 + z * .22, .3), (.38 - x * .15, -.40, -.22 + z * .22, .4))
        c.key(8, "inout", hips=shifted(h, x * .20, -.10, z * .22, z * 8, yaw * .4, -x * 8), chest=shifted(c0, z * 14 * k, yaw, -x * 12 * k), head=shifted(d0, z * 6, yaw * .4, -x * 6))
        c.key(14, "inout", hips=shifted(h, -x * .04, -.05, -z * .04, -z * 3, 0, x * 2), chest=shifted(c0, -z * 6, 0, x * 5), head=shifted(d0, -z * 5, 0, x * 4))
        c.guard(21, "inout")
        gape(c, (0, 2), (3, 24), (12, 8), (21, 2))

    for side, (x, z) in ways.items():
        yaw = -26 if side in ("front", "right") else 26
        c = add(m.clip("hit_heavy_" + side, 48))
        c.guard(0)
        c.key(2, "expo", hips=shifted(h, x * .5, -.14, z * .5, z * 24, yaw * .7, -x * 22), chest=shifted(c0, z * 40 * k, yaw * 1.4, -x * 33 * k), head=shifted(d0, z * 32 * k, yaw * .8, -x * 32 * k))
        arms(c, 4, "expo", (.55 + x * .2, -.15, -.10 + z * .30, .6), (.58 - x * .2, -.05, -.18 + z * .30, .7))
        if side == "front":
            a, b = {"right_foot": (rf[0], rf[1] + .75, 0, rf[3], 0)}, {"left_foot": (lf[0], lf[1] + .57, 0, lf[3], 0)}
        elif side == "back":
            a, b = {"left_foot": (lf[0], lf[1] - .83, 0, lf[3], 0)}, {"right_foot": (rf[0], rf[1] - .77, 0, rf[3], 0)}
        elif side == "right":
            a, b = {"left_foot": (lf[0] - .75, lf[1] + .1, 0, lf[3] + 10, 0)}, {"right_foot": (rf[0] - .55, rf[1], 0, rf[3], 0)}
        else:
            a, b = {"right_foot": (rf[0] + .75, rf[1], 0, rf[3] - 10, 0)}, {"left_foot": (lf[0] + .55, lf[1], 0, lf[3], 0)}
        first, second = next(iter(a)), next(iter(b))
        c.key(3, **{first: s[first]})
        c.key(11, **a)
        c.key(11, **{second: s[second]})
        c.key(18, **b)
        c.key(12, "out", hips=shifted(h, x * .62, -.34, z * .62, z * 12, yaw * .5, -x * 11), chest=shifted(c0, z * 10, yaw, -x * 12), head=shifted(d0, z * 2, yaw * .3, -x * 8))
        arms(c, 16, "inout", (.25 + x * .2, -.62, -.25 + z * .25), (.30 - x * .2, -.60, -.30 + z * .25))
        c.key(24, "inout", hips=shifted(h, x * .55, -.32, z * .55, -7, yaw * .2, -x * 3), chest=shifted(c0, -13, 0, 0), head=shifted(d0, 4, 0, 0))
        c.key(28, **a)
        c.key(28, **b)
        c.key(38, **{first: s[first]})
        c.key(38, **b)
        c.guard(48, "inout")
        gape(c, (0, 2), (3, 36), (16, 12), (30, 16), (48, 2))

    c = add(m.clip("stagger", 48))
    c.guard(0)
    c.key(4, "expo", hips=shifted(h, .1, -.12, .35, 22, -16, 6), chest=shifted(c0, 27 * k, -18, 8), head=shifted(d0, 14, -22, 14))
    arms(c, 5, "expo", (.60, -.20, -.05, .5), (.55, -.05, -.10, .7))
    c.key(4, right_foot=rf)
    c.key(13, right_foot=(rf[0] + .15, rf[1] + .55, 0, rf[3] - 8, 0))
    c.key(20, "inout", hips=shifted(h, -.18, -.38, .26, -5, 20, -7), chest=shifted(c0, -16, 16, -9), head=shifted(d0, -20, 14, -16))
    arms(c, 21, "inout", (.15, -.78, -.15), (.05, -.85, -.22))
    c.key(33, "inout", hips=shifted(h, .14, -.42, .28, -7, 2, 6), chest=shifted(c0, -18, -4, 7), head=shifted(d0, -24, -12, 14))
    arms(c, 34, "inout", (.05, -.84, -.18), (.18, -.80, -.12))
    c.key(48, "inout", hips=shifted(h, -.04, -.44, .28, -7, 12, -3), chest=shifted(c0, -20, 8, -4), head=shifted(d0, -26, 2, -8))
    gape(c, (0, 2), (4, 32), (20, 14), (34, 20), (48, 16))

    kneel = dict(hips=(0, low, .30, -12, -6, 0), chest=(-34, 5, 4), head=(-24, 6, 9), right_foot=(foot + .1, 1.30, .12, -6, 60), left_foot=(-foot - .1, -.72, 0, 10, 0))
    c = add(m.clip("kneel", 18))
    c.guard(0)
    c.key(3, "expo", hips=shifted(h, 0, -.08, .24, 15, -6, 2), chest=shifted(c0, 20 * k, -8, 4), head=shifted(d0, 14, -10, 6))
    arms(c, 4, "expo", (.5, -.3, .05, .4), (.5, -.2, 0, .5))
    c.key(9, right_foot=(foot + .15, 1.15, .10, -8, 48))
    c.key(14, "in", **kneel)
    # one fist on the ground, the other hanging
    c.key(15, "in", right=((wide * .9, -2.55, -1.45), (.2, .1, -1)), left=((-wide * 1.1, -2.05, -.70), (-.2, -.2, -1)))
    c.key(18, "out", chest=(-38, 5, 4), head=(-28, 6, 9))
    gape(c, (0, 2), (4, 30), (18, 14))

    r = lambda *a: ((wide + a[0] * arm, .7 + a[1] * arm, a[2] * arm), (.5, a[3], -.5), "hips")
    l = lambda *a: ((-wide - a[0] * arm, .7 + a[1] * arm, a[2] * arm), (-.5, a[3], -.5), "hips")
    lie = dict(hips=(0, lie_hips, .55, 86, 6, 0), chest=(-8, 4, 0), head=(-26, 14, 0), gaze=0.0, ride=1.0, right=r(.62, -.28, -.10, .2), left=l(.70, .10, -.10, .5),
               right_foot=(foot + .15, -.35, .20, -20, 0), left_foot=(-foot - .05, -.08, 0, 18, 0))
    c = add(m.clip("launched", 37))
    c.lies = True
    c.guard(0)
    c.key(2, "expo", hips=(0, .5, .2, 26, -10, 0), chest=(22, -10, 0), head=(26, 0, 0), ride=.6)
    c.key(4, "expo", right=r(.72, -.15, -.05, .3), left=l(.70, 0, -.1, .6))
    c.key(8, "out", ride=1, gaze=0, right_foot=(foot + .1, -.62, .55, -14, 0), left_foot=(-foot - .05, -.10, .30, 12, 0))
    c.key(16, "out", hips=(0, 3.0, .42, 70, -4, 3), chest=(-14, 0, 0), head=(-20, 0, 0))
    c.key(20, "flow", right=r(.50, .25, -.62, .6), left=l(.45, .30, -.66, .7), right_foot=(foot + .1, -1.0, .80, -14, 0), left_foot=(-foot - .05, -.70, .60, 12, 0))
    c.key(33, "in", **{n: lie[n] for n in ("hips", "right_foot", "left_foot")})
    c.key(33, "in", chest=(-4, 4, 0), head=(-18, 14, 0))
    c.key(35, "out", right=lie["right"], left=lie["left"])
    c.key(37, "out", **lie)
    gape(c, (0, 2), (3, 34), (30, 20), (37, 26))

    def downed(f):
        b = sin(2 * pi * f / 90)
        return dict(lie, chest=(-8 + 3 * b, 4, 0), head=(-26 - 2 * b, 14, 0))
    c = add(m.made("downed", 90, downed))
    c.lies = True
    gape(c, (0, 26), (45, 18), (90, 26))

    c = add(m.clip("rise", 36))
    c.lies = True
    c.key(0, **lie)
    for n in ("grip", "grip_at", "right_elbow", "left_elbow", "right_knee", "left_knee"):
        c.key(0, **{n: s[n]})
    c.key(10, "inout", hips=(0, -1.25, .45, 40, 10, -8), chest=(-30, 6, 0), head=(-26, 0, 0), right=r(.45, -.40, -.25, 0), left=l(.35, -.20, .42, .2))
    c.key(9, ride=.55, gaze=.3)
    c.key(17, "inout", ride=0, gaze=1)
    c.key(12, right_foot=(foot + .2, -.55, .10, -20, 0), left_foot=(-foot - .15, -.75, .05, 16, 0))
    c.key(18, "inout", hips=(0, low + .02, .18, -24, 0, 0), chest=(-34, 0, 0), head=(6, 0, 0), right=((wide * 1.05, -2.35, -1.15), (.2, 0, -1)), left=((-wide * 1.05, -2.35, -1.25), (-.2, 0, -1)), right_foot=(foot + .2, -.25, 0, -20, 0), left_foot=(-foot - .15, -.62, 0, 16, 0))
    c.key(27, "inout", hips=shifted(h, 0, -.24, 0, -8, 4, 0), chest=shifted(c0, -10, 4, 0), head=shifted(d0, 2, 0, 0), right_foot=rf)
    c.guard(36, "inout")
    gape(c, (0, 26), (18, 20), (36, 2))

    face = dict(hips=(0, lie_hips - .10, -.35, -84, 0, 4), chest=(-4, 0, 4), head=(20, 34, 0), gaze=0.0, ride=1.0, right=r(.45, .35, -.25, .6), left=l(.50, .30, -.10, .7),
                right_foot=(foot + .15, .10, 0, -24, 0), left_foot=(-foot - .05, .28, .22, 16, 0))
    c = add(m.clip("slammed", 8))
    c.lies = True
    c.guard(0)
    c.key(2, "linear", ride=.7, gaze=0, hips=(0, -.45, -.15, -42, 0, 2), chest=(-26, 0, 0), head=(-14, 6, 0))
    c.key(5, "in", **face)
    c.key(8, "out", **{**face, "hips": (0, lie_hips - .06, -.35, -83, 0, 4), "chest": (2, 0, 4)})
    gape(c, (0, 2), (5, 30), (8, 18))

    def pinned(f):
        t = 2 * pi * f / 60
        q = .02 * sin(9 * t)
        return dict(hips=(q, h[1] - .06 + .03 * sin(t), .12, 14 + 1.5 * sin(t), -6, 2), chest=(20 + 3 * sin(t + .4), -6, 2 + .8 * sin(9 * t)), head=(24 + 4 * sin(2 * t), 0, 8), gaze=.2,
                    right=((wide + .30 * arm, .95 - .62 * arm + q, .10 * arm), (.3, .2, -1)), left=((-wide - .30 * arm, .95 - (.45 - .03 * sin(3 * t)) * arm, -.25 * arm), (-.3, .6, -1)),
                    right_foot=(rf[0], rf[1] + .1, 0, rf[3], 28), left_foot=(lf[0], lf[1] + .1, 0, lf[3], 20))
    c = add(m.made("pinned", 60, pinned))
    gape(c, (0, 30), (30, 22), (60, 30))

    c = add(m.clip("death", 54))
    c.lies = True
    c.guard(0)
    c.key(3, "expo", hips=shifted(h, 0, .03, .26, 24, -8, 3), chest=shifted(c0, 34 * k, -6, 4), head=shifted(d0, 20, 0, 6))
    arms(c, 4, "expo", (.55, -.25, .05, .4), (.55, -.1, 0, .6))
    c.key(14, "in", hips=(0, low - .03, .25, -4, -4, 0), chest=(-10, 0, 0), head=(-18, 0, 4), right=((wide * 1.2, -1.75, -.25), (.2, -.1, -1)), left=((-wide * 1.2, -1.75, -.30), (-.2, -.2, -1)))
    c.key(14, right_foot=(foot + .05, 1.18, .12, -8, 58), left_foot=(-foot - .05, 1.08, .12, 8, 58))
    c.key(24, "inout", hips=(0, low - .06, .20, -12, 0, 0), chest=(-20, 0, 2), head=(-34, 0, 6))
    c.key(24, ride=0, gaze=.3)
    c.key(37, "in", ride=1, gaze=0, hips=face["hips"], chest=(-6, 0, 4), head=(14, 30, 0), right=face["right"], left=face["left"], right_foot=(foot + .05, .15, .15, -12, 0), left_foot=(-foot - .05, .25, .10, 12, 0))
    c.key(42, "out", hips=(0, lie_hips, -.35, -82, 0, 5), chest=(3, 0, 4))
    c.key(48, "in", hips=face["hips"], chest=(-3, 0, 4), head=(20, 36, 0), right_foot=(foot + .12, .10, 0, -20, 0), left_foot=(-foot - .06, .20, 0, 18, 0))
    c.key(54, "linear", hips=shifted(face["hips"], 0, -.01, 0, 0, 0, 0))
    gape(c, (0, 2), (4, 36), (24, 22), (54, 14))
