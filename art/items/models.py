"""The things in a bag: one small model for every material, meal, drink and story item of Data/Items.

Every shape stands round the origin about two units tall, x to the left of the picture, -y towards the eye, z up. At most
400 triangles each; the silhouette has to say what it is on a phone, where the picture is 54 to 90 pixels wide."""
import math

import numpy as np

from kit import mix, noise, ramp, rgb
from shapes import Soft, at, box, curve, join, lathe, lock, rot, sheet, tube, turned

ITEMS = {}


def item(f):
    ITEMS[f.__name__] = f
    return f


def jitter(shape, amount, seed):
    v, f = shape
    r = np.random.default_rng(seed)
    return [tuple(np.array(p) + r.uniform(-amount, amount, 3)) for p in v], f


def whole(pieces, m):
    return [(mat, turned(s, m), smooth) for mat, s, smooth in pieces]


def leaf(a, b, wide, bend=.12, up=(0, -1, 0)):
    a, b, up = np.array(a, float), np.array(b, float), np.array(up, float)
    return lock([tuple(a), tuple((a + b) / 2 + up * bend), tuple(b)], wide, 4, .22, up=tuple(up))


# ---------------------------------------------------------------- what the animals leave

@item
def slime_gel():
    s = Soft()
    s.ball((0, 0, -.42), (.98, .84, .44), .1)
    s.ball((.10, 0, .02), (.60, .56, .50), .35)
    s.bone((.05, 0, .30), (-.16, -.02, .82), .30, .13, .30)
    s.ball((-.34, -.02, .92), (.17, .16, .13), .16)
    s.ball((.80, -.30, -.66), (.34, .30, .20), .15)
    return [("jelly", s.mesh(.075, 380), 80)]


@item
def boar_tusk():
    p = curve([(.62, .04, -.78), (.10, 0, -.62), (-.42, -.06, -.06), (-.50, -.06, .56), (-.16, 0, 1.0)], 11)
    out = [("tusk", tube(p, [.36, .37, .35, .33, .30, .27, .235, .19, .14, .08, 0], 8, .84), 70)]
    out.append(("root", turned(lathe([(.30, -.20), (.42, -.12), (.44, .06), (.38, .14)], 9), at(.62, .04, -.78, rot(0, -72, 0))), 35))
    for i in range(6):
        a = math.tau * i / 6 + .3
        q = np.array((.74, .04 + .24 * math.cos(a), -.80 + .24 * math.sin(a)))
        out.append(("bristle", lock([tuple(q), tuple(q + (.22, .10 * math.cos(a), .08 * math.sin(a) - .02)), tuple(q + (.44, .26 * math.cos(a), .22 * math.sin(a) - .08))], .10, 2, .5), 30))
    return out


@item
def wolf_pelt():
    # a hide hung up by its shoulders: neck, two forelegs, waist, two hind legs, a tail
    rows = [(1.02, .13, 0), (.84, .26, 0), (.62, .62, -.02), (.40, .98, -.10), (.14, .98, -.30), (.10, .50, 0), (-.20, .44, 0), (-.40, .62, -.06), (-.58, .94, -.24), (-.78, .92, -.34), (-.76, .20, 0)]
    grid = []
    for i, (z, w, drop) in enumerate(rows):
        grid.append([(-u * w, -.24 * (1 - u * u) + .10 * math.sin(i * 1.9) * u * u - .04, z + drop * abs(u) ** 1.5) for u in (-1, -.55, 0, .55, 1)])
    out = [("pelt", sheet(grid, .14), 60)]
    tail = curve([(0, -.14, -.66), (.04, -.24, -.92), (.28, -.30, -1.16), (.66, -.26, -1.14)], 6)
    out.append(("tail", tube(tail, [.10, .19, .24, .23, .15, 0], 6, .85), 70))
    # the head lies over the shoulders like a hood: two ears up, the pale muzzle down
    head = lathe([(0, -.46), (.09, -.42), (.13, -.20), (.31, .02), (.30, .20), (.12, .32), (0, .33)], 7, squash=.62)
    out.append(("ruff", turned(head, at(0, -.32, .74, rot(-10, 0, 0))), 45))
    for sx in (1, -1):
        out.append(("ear", tube([(sx * .19, -.30, .90), (sx * .26, -.31, 1.08), (sx * .33, -.28, 1.30)], [.13, .10, 0], 4, .5), 30))
    return out


@item
def oni_horn():
    p = curve([(.34, 0, -.70), (.20, 0, -.22), (-.10, 0, .24), (-.12, 0, .66), (.22, 0, 1.04)], 13)
    r = [.37 * (1 - (i / 12) ** 1.5) * (1.09 if i % 2 else .95) for i in range(13)]
    r[-1] = 0
    out = [("horn", tube(p, r, 8), 28)]
    base = at(.36, 0, -.72, rot(0, 16, 0))
    out.append(("skin", jitter(turned(lathe([(.30, -.22), (.50, -.14), (.47, .02), (.38, .10)], 9), base), .03, 4), 30))
    ring = curve([(.36, 0, -.72), (.30, 0, -.50), (.22, 0, -.26)], 3)
    out.append(("gold", turned(lathe([(.36, -.07), (.43, -.05), (.43, .05), (.36, .07)], 10), at(*ring[1], rot(0, -18, 0))), 30))
    # the red cord a bell hung from
    out.append(("cord", tube(curve([(-.08, -.24, -.50), (-.26, -.30, -.62), (-.34, -.26, -.86)], 4), [.05, .05, .05, .05], 5), 60))
    out.append(("bell", turned(lathe([(0, -.17), (.15, -.12), (.15, .02), (.09, .12), (0, .15)], 6), at(-.35, -.26, -.98)), 40))
    return out


@item
def wendigo_antler():
    main = curve([(.46, .05, -1.0), (.34, 0, -.56), (-.04, -.06, -.16), (-.22, 0, .34), (-.02, .08, .96)], 9)
    out = [("antler", tube(main, [.20, .19, .18, .165, .15, .13, .105, .07, 0], 6), 60)]
    for points, w in (([main[2], (.62, -.10, -.02), (.60, -.14, .50)], .13), ([main[3], (-.44, -.12, -.28), (-.84, -.16, .12)], .12),
                      ([main[5], (-.52, -.02, .44), (-.62, .02, .86)], .11), ([main[6], (.20, .06, .58), (.42, .08, .98)], .09)):
        out.append(("antler", tube(curve(points, 5), [w, w * .95, w * .8, w * .55, 0], 5), 60))
    out.append(("burr", jitter(turned(lathe([(.18, -.12), (.32, -.06), (.31, .06), (.20, .12)], 8), at(.45, .05, -.94, rot(0, -14, 0))), .035, 7), 25))
    for x, y, z, r in ((main[2][0], -.16, main[2][2] + .03, .17), (main[5][0] - .06, -.10, main[5][2] - .02, .15)):
        out.append(("moss", jitter(turned(lathe([(0, -r * .7), (r, -r * .2), (r * .9, r * .3), (0, r * .8)], 6), at(x, y, z)), .03, 3), 30))
    out.append(("moss", lock([(main[3][0] - .2, -.16, -.26), (main[3][0] - .26, -.20, -.48), (main[3][0] - .20, -.18, -.74)], .09, 3, .5), 40))
    return out


@item
def bramble_thorn():
    # one hooked thorn as long as a hand, still on its bit of vine
    p = curve([(.10, -.04, -.50), (-.10, -.06, -.02), (-.10, -.06, .50), (.24, -.02, .92), (.64, .02, .92)], 9)
    out = [("thorn", tube(p, [.40, .36, .31, .26, .21, .155, .10, .05, 0], 7, .80), 55)]
    vine = curve([(1.0, .10, -.42), (.52, .02, -.66), (0, 0, -.66), (-.46, .04, -.80), (-.92, .10, -.58)], 8)
    out.append(("vine", tube(vine, [.13, .16, .19, .20, .19, .17, .14, .11], 6), 45))
    for i, d in ((1, (.2, -.2, -.5)), (5, (-.1, -.3, -.5)), (6, (-.3, -.1, .55))):
        q = np.array(vine[i])
        out.append(("small", tube([tuple(q), tuple(q + np.array(d) * .7)], [.09, 0], 4), 30))
    out.append(("leaf", leaf((-.62, -.08, -.74), (-.98, -.30, -.16), .20), 40))
    out.append(("leaf", leaf((.60, -.06, -.62), (.92, -.30, -.98), .18), 40))
    return out


@item
def golem_heart():
    out = [("stone", jitter(turned(lathe([(0, -.62), (.40, -.36), (.52, .05), (.36, .42), (0, .62)], 7), at(0, .02, .02)), .02, 5), 15)]
    knots = ([(.10, -.52, -.80), (.62, -.40, -.30), (.52, -.44, .34), (-.10, -.56, .62), (-.66, -.20, .52)],
             [(-.30, -.36, -.86), (-.72, -.32, -.20), (-.44, -.50, .26), (.16, -.42, .74), (.62, .06, .66)],
             [(.74, .10, -.36), (.52, .56, .02), (0, .66, .30), (-.58, .44, .10), (-.70, .06, -.42)])
    for i, k in enumerate(knots):
        p = curve(k, 7)
        out.append(("root", tube(p, [.09, .16, .18, .17, .17, .14, .05], 5), 55))
    out.append(("root", tube(curve([(-.10, 0, .52), (.04, -.04, .86), (.30, 0, 1.12)], 4), [.20, .17, .13, .08], 6), 55))
    out.append(("root", tube(curve([(.05, 0, -.52), (-.02, 0, -.86), (.12, -.04, -1.12)], 4), [.22, .16, .10, 0], 5), 55))
    for x, z, a, s in ((.66, -.02, 20, .32), (-.70, .06, -25, .28)):
        out.append(("block", jitter(turned(box((s, .34, s * 1.35), .04), at(x, -.10, z, rot(0, a, 0))), .015, 9), 25))
    return out


# ---------------------------------------------------------------- what the ground gives

@item
def copper_ore():
    v, f = lathe([(0, -.72), (.66, -.66), (.92, -.30), (.80, .14), (.46, .46), (0, .56)], 8)
    out = [("rock", jitter(turned((v, f), at(.05, 0, 0, rot(0, 10, 0))), .085, 12), 12)]
    out.append(("rock", jitter(turned(lathe([(0, -.40), (.40, -.36), (.46, -.02), (.22, .30), (0, .36)], 6), at(-.66, -.34, -.42)), .05, 3), 12))
    # nuggets push out of the front and the crown
    for x, y, z, r, a, t in ((.34, -.68, -.10, .30, 72, 20), (-.10, -.40, .46, .32, 30, -12), (.62, -.10, .36, .27, 24, 40), (-.32, -.74, -.02, .20, 70, -20), (-.70, -.60, -.22, .16, 50, 0)):
        gem = lathe([(0, -r * .7), (r, -r * .3), (r * .86, r * .45), (r * .3, r * .95), (0, r)], 6)
        out.append(("copper", jitter(turned(gem, at(x, y, z, rot(a, t, 0))), .03, int(r * 100)), 12))
    return out


@item
def iron_bar():
    def ingot(m, seed):
        return turned(box((1.72, .74, .46), .055, .74), m)
    top = at(-.02, -.10, .26, rot(34, 0, 0) @ rot(0, 0, 14))
    out = [("iron", ingot(at(.02, .06, -.44, rot(0, 0, -24)), 1), 25), ("iron2", ingot(top, 2), 25)]
    # the Ember Gate stands on the upper one: two posts and a pointed arch
    for sx in (1, -1):
        out.append(("stamp", turned(box((.09, .34, .07), .01), top @ at(sx * .19, -.10, .245)), 25))
        out.append(("stamp", turned(box((.09, .30, .07), .01), top @ at(sx * .10, .13, .245, rot(0, 0, sx * 44))), 25))
    out.append(("stamp", turned(lathe([(0, -.02), (.05, -.02), (.05, .03), (0, .06)], 6), top @ at(0, -.06, .245)), 25))
    for x in (.52, -.52):
        out.append(("stamp", turned(box((.05, .40, .035), .008), top @ at(x, 0, .235)), 25))
    return out


@item
def briar_seed():
    out = [("seed", turned(lathe([(0, -.62), (.36, -.44), (.50, -.06), (.40, .32), (.16, .60), (0, .74)], 10), at(0, 0, 0)), 70)]
    # the husk split into three, thorns outside
    for i in range(3):
        a = math.tau * i / 3 + math.radians(30)
        d = np.array((math.sin(a), -math.cos(a), 0))
        side = np.array((math.cos(a), math.sin(a), 0))
        grid = []
        for u, (z, r, w) in enumerate(((-.78, .10, .10), (-.50, .50, .42), (-.08, .68, .52), (.34, .70, .36), (.74, .86, .04))):
            grid.append([tuple(d * r * (1 - .18 * s * s) + side * w * s + np.array((0, 0, z))) for s in (-1, 0, 1)])
        out.append(("husk", sheet(grid, .08), 45))
        for z, r, s in ((-.42, .58, .5), (-.02, .74, -.5), (-.06, .74, .6), (.32, .74, 0)):
            q = d * (r - .08) + side * .32 * s + np.array((0, 0, z))
            out.append(("thorn", tube([tuple(q), tuple(q + d * .30 + side * .16 * s + np.array((0, 0, .10)))], [.085, 0], 4), 30))
    out.append(("stem", tube(curve([(0, 0, -.66), (.04, 0, -.90), (.22, -.04, -1.10)], 4), [.12, .10, .08, .09], 5), 50))
    return out


@item
def fae_dust():
    # a leaf of the world tree, curled into a boat, with the dust it fell with
    grid = []
    for u in np.linspace(0, 1, 7):
        w = .74 * math.sin(math.pi * (.06 + .90 * u)) ** .8
        x, mid = -1.06 + 2.12 * u, -.62 + .55 * (2 * u - 1) ** 2
        grid.append([(-x, w * s, mid + .46 * w * abs(s) ** 1.6) for s in (-1, -.5, 0, .5, 1)])
    out = [("leaf", sheet([list(reversed(g)) for g in grid], .07), 60)]
    out.append(("leaf", tube(curve([(1.02, 0, -.08), (1.20, 0, .10), (1.18, 0, .32)], 3), [.07, .055, .05], 5), 60))
    out.append(("dust", jitter(turned(lathe([(.62, -.44), (.50, -.20), (.28, .04), (0, .18)], 9), at(-.02, 0, 0)), .03, 8), 40))
    star = lambda r: join(*(turned(lathe([(0, -r), (r * .30, 0), (0, r)], 4), rot(0, a, 0)) for a in (0, 90)))
    for x, y, z, r in ((-.14, -.12, .60, .44), (.48, -.06, .40, .28), (.30, 0, 1.0, .20)):
        out.append(("spark", turned(star(r), at(x, y, z, rot(0, 12, 0))), 10))
    return out


@item
def carrot():
    out = [("carrot", lathe([(0, -1.06), (.06, -.96), (.17, -.62), (.27, -.22), (.36, .14), (.37, .34), (.24, .46), (0, .48)], 9, squash=.95), 60)]
    for i, (dx, dy, h, w) in enumerate(((0, .02, 1.16, .17), (.30, -.04, 1.02, .16), (-.32, -.02, .98, .16), (.14, -.20, .86, .14), (-.15, .16, .90, .14))):
        out.append(("top", lock([(dx * .2, dy * .3, .40), (dx * .7, dy - .02, .40 + (h - .4) * .55), (dx * 1.5, dy * 1.4, h)], w, 4, .30, up=(0, 1, 0)), 40))
    return whole(out, rot(0, -32, 0))


@item
def river_fish():
    s = Soft()
    s.ball((.18, 0, 0), (.78, .24, .42), .1)
    s.bone((-.20, 0, .02), (-.80, 0, .06), .28, .10, .25)
    s.ball((.70, 0, -.03), (.34, .20, .26), .2)
    out = [("fish", s.mesh(.07, 210), 80)]
    fin = lambda outline, y, t: sheet([[(x0, y, z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1, y, z1)] for (x0, z0), (x1, z1) in outline], t)
    # the tail grows out of the body, so it can never float beside it
    out.append(("fin", fin([((-.62, .16), (-.62, -.04)), ((-.86, .28), (-.86, -.16)), ((-1.12, .62), (-.98, .06)), ((-1.20, .76), (-1.16, .52))], .03, .055), 30))
    out.append(("fin", fin([((-.62, .16), (-.62, -.04)), ((-.86, .28), (-.86, -.16)), ((-.98, .06), (-1.10, -.48)), ((-1.14, -.36), (-1.18, -.62))], -.03, .055), 30))
    out.append(("fin", fin([((.52, .32), (.44, .20)), ((.22, .68), (.10, .26)), ((-.14, .60), (-.18, .22)), ((-.40, .40), (-.42, .14))], .025, .05), 30))
    out.append(("fin", fin([((.30, -.34), (.20, -.22)), ((.02, -.62), (-.02, -.26)), ((-.16, -.50), (-.18, -.20))], .025, .05), 30))
    out.append(("side", lock([(.34, -.22, -.08), (.12, -.36, -.18), (-.12, -.36, -.34)], .15, 3, .3, up=(0, 1, 0)), 40))
    return whole(out, rot(0, 14, 0))


# ---------------------------------------------------------------- what somebody cooked, stirred or poured

@item
def pier_stew():
    out = [("bowl", lathe([(.34, -.78), (.40, -.66), (.72, -.44), (.94, -.06), (.98, .14), (.88, .16), (.84, .02), (0, .0)], 12), 45)]
    out.append(("broth", lathe([(.85, -.10), (.86, .05), (0, .08)], 12), 30))
    # half a fish looks out, three slices of carrot, a ladle's worth of green
    tail = [[(x, -.06, z) for x, z in row] for row in (((.10, .02), (-.06, .02), (-.22, .02)), ((.10, .40), (-.02, .40), (-.14, .40)), ((.40, .86), (.02, .66), (-.36, .84)))]
    out.append(("fish", turned(sheet(tail, .10), at(.32, .06, 0, rot(0, 14, 0))), 35))
    for x, y, a in ((-.10, -.50, 24), (-.46, -.28, -20), (.36, -.52, -14)):
        out.append(("slice", turned(lathe([(.17, -.05), (.17, .05)], 7), at(x, y, .13, rot(18, a, 0))), 30))
    out.append(("green", leaf((-.02, -.12, .08), (-.34, -.14, .42), .13), 40))
    spoon = tube(curve([(-.46, .10, .02), (-.76, .06, .50), (-1.06, .02, 1.0)], 4), [.07, .06, .065, .085], 5, .7)
    out.append(("spoon", spoon, 50))
    return out


@item
def mint_salve():
    out = [("pot", lathe([(.52, -.72), (.76, -.56), (.84, -.18), (.74, .14), (.62, .20)], 12), 45)]
    # a cloth tied over the mouth, its hem flares like a skirt
    out.append(("cloth", lathe([(.80, .06), (.66, .24), (.64, .34), (.50, .50), (0, .58)], 12), 35))
    out.append(("cord", lathe([(.66, .17), (.72, .23), (.66, .29)], 12), 60))
    for a, h, w in (((.02, -.30, .54), (-.40, -.40, 1.02), .24), ((.02, -.30, .54), (.46, -.42, .98), .24), ((.02, -.26, .56), (.03, -.24, 1.16), .22)):
        out.append(("mint", leaf(a, h, w, .16), 40))
    out.append(("label", sheet([[(x, -math.sqrt(max(.835 ** 2 - x * x, 0)) - .035, z) for x in (.30, 0, -.30)] for z in (-.02, -.44)], .05), 30))
    return out


@item
def briar_tonic():
    out = [("glass", lathe([(.36, -.92), (.62, -.76), (.72, -.40), (.58, -.02), (.24, .24), (.20, .56), (.29, .60), (.29, .70), (.18, .72)], 10), 45)]
    out.append(("cork", lathe([(.16, .62), (.19, .92), (.17, .98)], 8), 30))
    p = []
    for i in range(13):
        t = i / 12
        a, z = -1.2 + t * 7.2, -.66 + t * 1.10
        r = np.interp(z, (-.92, -.76, -.40, -.02, .24, .56), (.36, .62, .72, .58, .24, .20)) + .05
        p.append((r * math.sin(a), -r * math.cos(a), z))
    out.append(("vine", tube(p, [.03] + [.062] * 11 + [.03], 4), 50))
    for i in (2, 5, 7, 10):
        q = np.array(p[i])
        d = np.array((q[0], q[1], 0)) / max(math.hypot(q[0], q[1]), 1e-6)
        out.append(("thorn", tube([tuple(q), tuple(q + d * .22 + (0, 0, .10))], [.06, 0], 4), 30))
    out.append(("leaf", leaf(p[7], tuple(np.array(p[7]) + (-.36, -.10, .30)), .15), 40))
    out.append(("leaf", leaf(p[11], tuple(np.array(p[11]) + (.40, -.12, .22)), .15), 40))
    return out


@item
def stirrup_cup():
    out = [("silver", lathe([(.50, -1.0), (.50, -.92), (.20, -.80), (.11, -.56), (.17, -.44), (.11, -.32), (.34, -.14), (.58, .20), (.64, .66), (.56, .66), (.50, .40), (0, .36)], 10), 40)]
    out.append(("wine", lathe([(.55, .36), (.565, .54), (0, .56)], 11), 30))
    out.append(("gold", lathe([(.63, .54), (.70, .60), (.68, .72), (.55, .70)], 10), 35))
    for sx in (1, -1):
        out.append(("gold", tube(curve([(sx * .58, 0, .46), (sx * .98, 0, .44), (sx * .94, 0, .02), (sx * .44, 0, -.04)], 6), [.06, .07, .07, .07, .06, .05], 4), 50))
    # the shield of the high quarter gate on its belly
    shield = [[(x * w, -.585 + .05 * abs(x) + d, z) for x in (.24, 0, -.24)] for z, w, d in ((.44, 1, -.05), (.16, .95, .02), (-.08, .12, .16))]
    out.append(("crest", sheet(shield, .07), 30))
    return out


@item
def mirror_tea():
    out = [("pot", lathe([(.40, -.78), (.70, -.62), (.86, -.24), (.74, .12), (.40, .28)], 12), 60)]
    out.append(("lid", lathe([(.44, .24), (.42, .32), (.16, .44), (.07, .48), (.13, .58), (.10, .66), (0, .68)], 10), 50))
    out.append(("pot", tube(curve([(-.66, 0, -.34), (-1.0, 0, -.18), (-1.06, 0, .16), (-1.26, 0, .32)], 5), [.20, .16, .12, .10, .10], 7), 60))
    hoop = curve([(.62, 0, .14), (.74, 0, .66), (0, 0, 1.10), (-.74, 0, .66), (-.62, 0, .14)], 9)
    out.append(("cane", tube(hoop, .065, 5), 40))
    return out


# ---------------------------------------------------------------- the story

@item
def pip_letter():
    m = rot(0, 9, 0)
    out = [("paper", turned(box((1.86, .12, 1.24), .02), m), 25)]
    out.append(("flap", turned(sheet([[(.90, -.085, .60), (0, -.085, .60), (-.90, -.085, .60)], [(.46, -.13, .26), (0, -.13, .24), (-.46, -.13, .26)], [(.03, -.16, -.10), (0, -.16, -.11), (-.03, -.16, -.10)]], .05), m), 25))
    out.append(("wax", turned(jitter(lathe([(.22, -.03), (.28, .0), (.25, .07), (0, .08)], 10), .018, 6), m @ at(0, -.17, -.10, rot(90, 0, 0))), 35))
    # Pip's green cord and the feather he forgot in it
    out.append(("cord", turned(box((.08, .17, 1.28), .02), m @ at(.52, 0, 0)), 25))
    out.append(("feather", lock([(.50, -.10, -.50), (.70, -.24, .24), (.50, -.20, 1.10)], .20, 5, .22, up=(0, 1, 0)), 40))
    return out


@item
def gate_shard():
    # a splinter of the arch: one dressed edge, everything else torn
    prof = [(-1.10, .10, .06), (-.70, .40, .22), (-.10, .52, .30), (.46, .40, .26), (.84, .24, .16), (1.12, .02, .02)]
    rows = []
    verts, faces = [], []
    from shapes import _skin
    for z, w, d in prof:
        rows.append(list(range(len(verts), len(verts) + 6)))
        verts += [(w * x + .10 * math.sin(z * 3), d * y, z + dz) for x, y, dz in ((1, -.5, .05), (.25, -1.1, 0), (-.8, -.8, -.06), (-1, .3, .06), (-.2, 1, 0), (.8, .7, -.05))]
    out = [("stone", jitter((verts, _skin(rows)), .035, 21), 14)]
    # half of a carved ring is left on its face
    ring = [(.05 + .30 * math.cos(a), -.34, -.02 + .30 * math.sin(a)) for a in np.linspace(math.radians(-60), math.radians(205), 8)]
    out.append(("carve", tube(ring, .045, 4), 50))
    return whole(out, rot(0, 12, 0))


@item
def golem_seal():
    face = lambda s: turned(s, at(0, 0, -.22, rot(90, 0, 0)))
    out = [("stone", face(lathe([(.62, -.14), (.76, -.08), (.76, .06), (.66, .12), (.58, .07), (0, .06)], 12)), 30)]
    # Olwen's gate in the middle, a ring of thorns round it
    for sx in (1, -1):
        out.append(("gold", turned(box((.10, .10, .46), .02), at(sx * .20, -.10, -.34)), 25))
        out.append(("gold", turned(box((.10, .10, .30), .02), at(sx * .105, -.10, .0, rot(0, sx * -44, 0))), 25))
    out.append(("ember", turned(lathe([(0, -.10), (.085, 0), (0, .14)], 5), at(0, -.12, -.30)), 20))
    for i in range(6):
        a = math.tau * (i + .5) / 6
        q = np.array((.72 * math.sin(a), 0, -.22 + .72 * math.cos(a)))
        d = np.array((math.sin(a + .5), 0, math.cos(a + .5)))
        out.append(("thorn", tube([tuple(q), tuple(q + d * .30)], [.085, 0], 4), 30))
    out.append(("cord", tube(curve([(.16, 0, .46), (.44, .02, .92), (.02, .04, 1.18), (-.40, .02, .90), (-.14, 0, .46)], 7), .055, 4), 60))
    out.append(("gold", turned(lathe([(.09, -.09), (.15, 0), (.09, .09)], 5), at(0, 0, .50)), 40))
    return out


# ---------------------------------------------------------------- colour

# what it is made of: base, deep (hollows, underside), pale (edges and where the light falls)
CLOTH = {
    "slime_gel.jelly": ("5CCB9C", "268B7C", "BDF3CF"),
    "boar_tusk.tusk": ("F0E4C8", "B79A6E", "FFF8E6"), "boar_tusk.root": ("77503A", "4A3230", "A87A54"), "boar_tusk.bristle": ("4A3230", "2F2430", "77503A"),
    "wolf_pelt.pelt": ("55688A", "2B3549", "8FA0B8"), "wolf_pelt.tail": ("55688A", "2B3549", "C3CCD2"), "wolf_pelt.ruff": ("6F82A2", "3A4862", "A8B6C8"), "wolf_pelt.ear": ("55688A", "2B3549", "8FA0B8"),
    "oni_horn.horn": ("EADCBB", "8A6A50", "FBF2DA"), "oni_horn.skin": ("A83B30", "5A1D2C", "CF5F43"), "oni_horn.gold": ("C2944A", "7C5530", "F2D48C"),
    "oni_horn.cord": ("B23A3C", "6A1F2C", "D8605A"), "oni_horn.bell": ("C2944A", "6E4A2A", "F6DC98"),
    "wendigo_antler.antler": ("CDB48C", "7C5E46", "EFE4CB"), "wendigo_antler.burr": ("A08A6C", "5F4636", "CDB48C"), "wendigo_antler.moss": ("6E7F46", "35452F", "A3AE62"),
    "bramble_thorn.thorn": ("93344A", "3B1A30", "D8707A"), "bramble_thorn.vine": ("66794C", "33432F", "8C9A62"), "bramble_thorn.small": ("EADDBE", "A9764F", "FFF4DA"),
    "bramble_thorn.leaf": ("4C6149", "253630", "8C9A62"),
    "golem_heart.stone": ("FFA53C", "C6432C", "FFF0BE"), "golem_heart.root": ("6B513B", "38291F", "9A7A56"), "golem_heart.block": ("A79F8B", "6A6459", "CEC6B0"),
    "copper_ore.rock": ("6C625E", "3B3638", "948A80"), "copper_ore.copper": ("D07A46", "8A4430", "F8BE88"),
    "iron_bar.iron": ("6E7480", "3A3C46", "A4ACB8"), "iron_bar.iron2": ("8C94A0", "4C505C", "C8D0D8"), "iron_bar.stamp": ("E8823A", "A8402A", "FFC878"),
    "briar_seed.seed": ("FFC254", "C8783A", "FFF0B8"), "briar_seed.husk": ("8E3340", "4A1C2D", "C4705A"), "briar_seed.thorn": ("EBDDBB", "A9764F", "FFF6DC"),
    "briar_seed.stem": ("5E7148", "303F35", "8C9A62"),
    "fae_dust.leaf": ("4F9A78", "24584E", "A4D49A"), "fae_dust.dust": ("F2D680", "C0924A", "FFF8D8"), "fae_dust.spark": ("58C8BE", "2F9A96", "D8FFF4"),
    "carrot.carrot": ("E8823A", "B4502C", "FFB468"), "carrot.top": ("6E9A48", "38603A", "A8C468"),
    "river_fish.fish": ("6A98AC", "2E5468", "D8E6DC"), "river_fish.fin": ("D0784A", "8A4236", "F2B07A"), "river_fish.side": ("D0784A", "8A4236", "F2B07A"),
    "pier_stew.bowl": ("866444", "523A28", "B08A5E"), "pier_stew.broth": ("E0A050", "B06A34", "F6CC80"), "pier_stew.fish": ("6A98AC", "2E5468", "C8DCDC"),
    "pier_stew.slice": ("EE8A3C", "B4502C", "FFC078"), "pier_stew.green": ("6E9A48", "38603A", "A8C468"), "pier_stew.spoon": ("B08A5E", "6E5034", "DCB88A"),
    "mint_salve.pot": ("EFE3C8", "B9A88A", "FFFAEC"), "mint_salve.cloth": ("5FB39A", "2F7468", "A8E0C4"), "mint_salve.cord": ("8C2F3A", "541B2A", "C4585A"),
    "mint_salve.mint": ("4E9A5E", "24563E", "A0D88C"), "mint_salve.label": ("DCD2BF", "B9AD97", "F6F0E0"),
    "briar_tonic.glass": ("6E4A9A", "38265C", "B48CD4"), "briar_tonic.cork": ("C29A6A", "7E5C3C", "E4C498"), "briar_tonic.vine": ("66794C", "33432F", "96A868"),
    "briar_tonic.thorn": ("EADDBE", "A9764F", "FFF4DA"), "briar_tonic.leaf": ("5E8A4E", "2E4C38", "98BC70"),
    "stirrup_cup.silver": ("B4BEC8", "66707E", "F0F4F6"), "stirrup_cup.wine": ("8C2F3A", "541B2A", "C4585A"), "stirrup_cup.gold": ("C2944A", "7C5530", "F6DC98"),
    "stirrup_cup.crest": ("B23A3C", "6A1F2C", "E07060"),
    "mirror_tea.pot": ("38549A", "1F2D5C", "7C9CD8"), "mirror_tea.lid": ("38549A", "1F2D5C", "7C9CD8"), "mirror_tea.cane": ("C9A464", "80603A", "ECD29A"),
    "pip_letter.paper": ("F4E8CC", "CEBE98", "FFFAEA"), "pip_letter.flap": ("E8D8B4", "BCA880", "FFF6E0"), "pip_letter.wax": ("B8383A", "6E1F2C", "E87868"),
    "pip_letter.cord": ("5E8A4E", "2E4C38", "98BC70"), "pip_letter.feather": ("4FA0A8", "24606C", "B4E4DC"),
    "gate_shard.stone": ("8C8798", "4A4658", "C4C0C8"), "gate_shard.carve": ("FFA53C", "C6432C", "FFF0BE"),
    "golem_seal.stone": ("5E7F72", "2F4A44", "9CB8A4"), "golem_seal.gold": ("D2A24C", "7E5528", "F6DC98"), "golem_seal.ember": ("FFA53C", "C6432C", "FFF0BE"),
    "golem_seal.thorn": ("EADDBE", "A9764F", "FFF4DA"), "golem_seal.cord": ("8C2F3A", "541B2A", "C4585A"),
}
SOFT_LIGHT = ("jelly", "ember", "carve", "dust", "spark", "seed", "broth")


def paint(name, mat, P, N, ao, edge, tight):
    """The colour of the texels of one material of one item, P in its own space."""
    base, deep, pale = (rgb(h) for h in CLOTH[f"{name}.{mat}"])
    x, y, z = P.T
    top = N[:, 2]
    cloud, grain = noise(P, 2.6, 3), noise(P * (1, 1, .35), 11, 5)
    key = f"{name}.{mat}"
    c = mix(base, deep, ramp(cloud, .55, .85) * .28 + ramp(-z, .1, 1.1) * .22)
    c = mix(c, pale, ramp(top + .25 * -N[:, 1], .35, 1.1) * .34)

    if key == "slime_gel.jelly":
        c = mix(deep, base, ramp(z, -.9, -.1))
        c = mix(c, pale, ramp(z + .35 * top, .0, .9) * .8)
        c = mix(c, pale, np.exp(-(((x - .25) / .5) ** 2 + ((z + .52) / .16) ** 2)) * ramp(-N[:, 1], .1, .8) * .7)
        for bx, bz, r in ((.45, -.18, .11), (.62, -.48, .07), (.05, -.10, .06), (-.42, -.42, .09)):
            d = np.where(N[:, 1] < 0, np.hypot(x - bx, z - bz), 9)
            c = mix(c, np.ones(3), ramp(-np.abs(d - r), -.026, -.008) * .75)
        d = ((x + .34) / .22) ** 2 + ((z + .10) / .12) ** 2 - (x + .34) * (z + .10) * 9
        c = mix(c, np.ones(3), ramp(-d, -1.2, -.8) * (y < 0) * .95)
    elif key == "boar_tusk.tusk":
        along = ramp(x + z * .2, -.1, .6)
        c = mix(c, deep, along * .55)
        c = mix(c, deep, ramp(np.sin((x - z) * 9 + noise(P, 2, 8) * 5), .72, 1) * .28)
    elif name == "wolf_pelt":
        hair = noise(P * (1, 1, .28), 9, 6)
        c = mix(c, deep, ramp(hair, .5, .7) * .5)
        c = mix(c, pale, ramp(-hair, -.42, -.28) * .45)
        if mat == "pelt":
            c = mix(c, rgb("26304A"), np.exp(-(x / .20) ** 2) * .85)
            c = mix(c, rgb("D8DEDC"), ramp(np.abs(x) + noise(P, 7, 2) * .25, .62, .92) * .9)
            c = np.where((N[:, 1] > .45)[:, None], mix(rgb("D8B48C"), rgb("A87A54"), cloud), c)
        elif mat == "ruff":
            c = mix(c, rgb("F1EADC"), ramp(-z - np.abs(x) * .2, -.72, -.56) * .95)
            c = mix(c, rgb("1A1C26"), ramp(-np.abs(z - .80 - (np.abs(x) - .13) * .45), -.028, -.012) * ramp(-np.abs(np.abs(x) - .13), -.075, -.05))
            c = mix(c, rgb("1A1C26"), ramp(-z, -.40, -.35))
        elif mat == "tail":
            c = mix(c, rgb("F1EADC"), ramp(x, .28, .5) * .95)
    elif key == "oni_horn.horn":
        c = mix(c, rgb("3B2530"), ramp(z, .48, 1.0) * .92)
        c = mix(c, deep, ramp(-ao, -.75, -.35) * .7)
    elif key == "wendigo_antler.antler":
        c = mix(c, deep, ramp(grain, .5, .72) * .5)
        c = mix(c, rgb("F6EEDC"), ramp(z + np.abs(x) * .3, .55, 1.05) * .8)
    elif key == "bramble_thorn.thorn":
        c = mix(deep, base, ramp(z, -.5, .25))
        c = mix(c, pale, ramp(z + x * .5, .55, 1.1) * .85)
        c = mix(c, rgb("FFD9B0"), ramp(x + z, 1.30, 1.55))
        c = mix(c, deep, ramp(grain, .52, .7) * .35)
    elif key == "golem_heart.stone":
        c = mix(base, pale, ramp(-np.hypot(x, z), -.42, -.05))
        c = mix(c, deep, ramp(np.hypot(x, z), .36, .58) * .8)
        c = mix(c, pale, ramp(-np.abs(noise(P, 2.4, 9) - .5), -.045, -.015) * .8)
    elif name == "copper_ore":
        if mat == "rock":
            c = mix(c, rgb("4F9C90"), ramp(noise(P, 3.1, 14), .62, .74) * .75)
            c = mix(c, rgb("D07A46"), ramp(-np.abs(noise(P, 1.9, 4) - .5), -.028, -.010) * .9)
        else:
            c = mix(c, pale, ramp(top - N[:, 1], .7, 1.4) * .7)
    elif name == "iron_bar" and mat != "stamp":
        c = mix(c, deep, ramp(noise(P * (.4, 1, 1), 14, 2), .55, .75) * .3)
        c = mix(c, rgb("C8683A"), ramp(np.abs(x), .74, 1.0) * .35)
    elif key == "briar_seed.seed":
        c = mix(c, pale, ramp(z, .1, .7) * .8)
        c = mix(c, deep, ramp(np.sin(np.arctan2(x, -y) * 7), .6, 1) * .35)
    elif key == "briar_seed.husk":
        inside = ramp(-(x * N[:, 0] + y * N[:, 1]), .05, .25)
        c = mix(c, rgb("D88A6A"), inside * .8)
        c = mix(c, rgb("5E7148"), ramp(-z, .30, .80) * .8 * (1 - inside))
    elif key == "fae_dust.leaf":
        vein = np.abs(np.sin((np.abs(y) * 1.1 + x * 1.0) * 9))
        c = mix(c, pale, ramp(-vein, -.16, -.03) * .55)
        c = mix(c, pale, ramp(-np.abs(y), -.055, -.02) * .8)
        c = mix(c, rgb("D8E8A8"), ramp(z, -.28, .0) * .45)
    elif key == "fae_dust.dust":
        c = mix(c, np.ones(3), (noise(P, 19, 7, 1) > .70) * .85)
        c = mix(c, rgb("7CD0C0"), (noise(P, 15, 13, 1) > .76) * .8)
    elif key == "fae_dust.spark":
        c = mix(base, pale, ramp(-np.minimum(np.abs(N[:, 0]), np.abs(N[:, 2])), -.35, -.05) * .8)
    elif key == "carrot.carrot":
        down = x * math.sin(math.radians(-32)) + z * math.cos(math.radians(32))
        c = mix(c, deep, ramp(np.sin(down * 21 + noise(P, 1.6, 8) * 7), .78, 1) * .65)
        c = mix(c, pale, ramp(-N[:, 0] + top, .5, 1.4) * .5)
    elif name == "river_fish":
        a = math.radians(-14)
        u, w = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
        if mat == "fish":
            c = mix(rgb("F2EAD4"), base, ramp(w, -.16, .06))
            c = mix(c, deep, ramp(w, .10, .34) * .9)
            row = np.floor(w / .10)
            scale = np.hypot((u / .13 + .5 * (row % 2)) % 1 - .5, (w / .10) % 1 - .1)
            c = mix(c, pale, ramp(-np.abs(scale - .52), -.12, -.03) * .55 * ramp(-u, -.42, -.30))
            c = mix(c, rgb("E8946A"), np.exp(-((w + .01) / .045) ** 2) * ramp(-u, -.45, -.3) * .6)
            c = mix(c, deep, ramp(-np.abs(np.hypot(u - .70, w * .9) - .32), -.035, -.012) * (u < .62) * .8)
            d = np.hypot(u - .76, w - .07)
            c = mix(c, rgb("FFF4D8"), ramp(-d, -.115, -.095))
            c = mix(c, rgb("1C2630"), ramp(-d, -.075, -.058))
            c = mix(c, np.ones(3), ramp(-np.hypot(u - .785, w - .10), -.03, -.018))
            c = mix(c, deep, ramp(-np.abs(w + .10 + (u - .9) * .3), -.022, -.008) * (u > .84))
        else:
            c = mix(c, deep, ramp(np.sin((w + np.sign(w) * u * .4) * 34), .4, 1) * .5)
    elif name == "pier_stew":
        if mat == "bowl":
            c = mix(c, deep, ramp(noise(P * (1, 1, 4), 5, 8), .5, .68) * .45)
            c = mix(c, rgb("3FA3AB"), ramp(-np.abs(z + .06), -.075, -.05) * (np.hypot(x, y) > .87) * .95)
        elif mat == "broth":
            c = mix(c, rgb("FFE6A8"), (noise(P, 8, 3, 1) > .66) * .8)
        elif mat == "slice":
            c = mix(c, pale, ramp(cloud, .4, .6) * .5)
    elif name == "mint_salve":
        if mat == "pot":
            c = mix(c, rgb("5FB39A"), ramp(-np.abs(z + .60), -.075, -.05) * .9)
        elif mat == "cloth":
            check = (np.sin(x * 17) > .0).astype(float) + (np.sin(y * 17) > .0)
            c = mix(c, rgb("EFFAEC"), check * .30)
        elif mat == "label":
            u, w = (x - z - .22) * .7, (x + z + .22) * .7
            c = mix(c, rgb("4E9A5E"), ramp(-(np.abs(u) + (w / .17) ** 2 * .10), -.11, -.09))
            c = mix(c, rgb("DCD2BF"), ramp(-np.abs(u), -.02, -.008) * (np.abs(w) < .12))
    elif key == "briar_tonic.glass":
        c = mix(c, rgb("C24E8C"), ramp(-z, .0, .7) * .75)
        c = mix(c, rgb("F09AB8"), np.exp(-(((x + .05) / .30) ** 2 + ((z + .50) / .20) ** 2)) * (y < 0) * .6)
        c = mix(c, rgb("D8CCEC"), ramp(z, .14, .24) * .7)
        c = mix(c, np.ones(3), ramp(-np.abs(np.arctan2(x, -y) - .72), -.13, -.06) * ramp(-np.abs(z + .34), -.32, -.22) * .85)
    elif key == "stirrup_cup.silver":
        a = np.arctan2(x, -y)
        c = mix(c, np.ones(3), ramp(-np.abs(a - .75), -.22, -.08) * (z > -.1) * .7)
        c = mix(c, deep, ramp(-np.abs(a + 1.1), -.35, -.1) * .5)
    elif key == "stirrup_cup.crest":
        c = mix(c, rgb("F6DC98"), ramp(-np.minimum(np.abs(x), np.abs(z - .24)), -.045, -.025))
    elif name == "mirror_tea" and mat != "cane":
        # the lake at night: a moon on the belly, its path on the water below
        if mat == "pot":
            d = np.hypot(x - .06, z + .16)
            c = mix(c, rgb("F6F0DC"), ramp(-d, -.24, -.205) * (y < -.2))
            for i, h in enumerate((-.46, -.54, -.62)):
                c = mix(c, rgb("C8D2E4"), ramp(-np.abs(z - h), -.022, -.008) * ramp(-np.abs(x - .06 + .05 * (-1) ** i), -.34 + i * .06, -.26 + i * .06) * (y < 0) * .9)
            c = mix(c, rgb("C8D2E4"), ramp(-np.abs(z - .20), -.05, -.03) * .85)
        else:
            c = mix(c, rgb("C8D2E4"), ramp(z, .42, .50) * .9)
    elif name == "pip_letter":
        if mat == "paper":
            back = (N[:, 1] < -.5)
            for sx in (1, -1):
                c = mix(c, deep, ramp(-np.abs(z + .58 - (.90 - np.abs(x)) * .62), -.030, -.012) * back * (z < .1) * .7)
        elif mat == "wax":
            d = np.hypot(x + .015, z + .10)
            c = mix(c, deep, ramp(-np.abs(d - .15), -.022, -.008) * .8)
            c = mix(c, pale, ramp(-np.abs(x + .015), -.03, -.012) * (d < .10))
            c = mix(c, pale, ramp(-np.abs(z + .10), -.03, -.012) * (d < .10))
        elif mat == "feather":
            c = mix(c, deep, ramp(np.sin((z * 1.0 + np.abs(x - .58) * 1.4) * 30), .5, 1) * .5)
            c = mix(c, rgb("FFFAEA"), ramp(z, .70, .95) * .7)
    elif key == "gate_shard.stone":
        crack = np.abs(noise(P, 1.7, 23) - .5)
        c = mix(c, rgb("FF9A3C"), ramp(-crack, -.030, -.012))
        c = mix(c, rgb("FFF0BE"), ramp(-crack, -.010, -.004) * .9)
        c = mix(c, rgb("D8805A"), ramp(-crack, -.075, -.03) * .35)
    elif name in ("golem_seal",) and mat == "stone":
        d = np.hypot(x, z + .22)
        c = mix(c, deep, ramp(-d, -.60, -.55) * .55)
        c = mix(c, rgb("677544"), ramp(noise(P, 3.4, 9), .60, .72) * .6)

    if mat in ("leaf", "mint", "top", "green"):
        c = mix(c, pale, ramp(z, -.2, 1.0) * .3)
        c = mix(c, deep, ramp(-tight, -.8, -.4) * .5)
    if mat in SOFT_LIGHT:
        shade = .90 + .10 * np.clip(ao, 0, 1)
    else:
        shade = (.60 + .40 * np.clip(ao * 1.15, 0, 1)) * (.86 + .14 * np.clip(tight * 1.2, 0, 1))
        c = mix(c, pale, edge * .55)
    return c * shade[:, None]
