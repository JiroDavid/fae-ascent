"""What a hand holds outside a fight (Rules/Act): tools, vessels, bread. Same painted look as art/items.

Real studs, in the frame of the hand that holds it: -y is the way it points, z is up out of the back of the hand, x is
the hand's left. The anvil stands in the frame of the body, its ground at z -3. In the game that is (-x, z, y).
At most 600 triangles each."""
import math

import numpy as np

from kit import mix, noise, ramp, rgb
from shapes import at, box, curve, lathe, rot, sheet, tube, turned

TOOLS = {}
# up of a lathe becomes the way the hand points
OUT = rot(90, 0, 0)


def tool(f):
    TOOLS[f.__name__] = f
    return f


def out(shape, y=0.0, x=0.0, z=0.0):
    return turned(shape, at(x, y, z, OUT))


def haft(a, b, r, segs=7, swell=1.25):
    """A handle from y = a to y = b, a little thicker at the end that is held."""
    n = 5
    pts = [(0, a + (b - a) * i / n, .025 * math.sin(i * 2.1)) for i in range(n + 1)]
    return tube(pts, [r * swell, r * 1.08, r, r * .96, r, r * 1.05], segs)


def wrap(a, b, r):
    """A band of leather or iron round a handle."""
    return out(lathe([(r * .9, 0), (r * 1.12, .03), (r * 1.12, abs(b - a) - .03), (r * .9, abs(b - a))], 8), max(a, b))


@tool
def pickaxe():
    o = [("wood", haft(1.2, -2.86, .115), 50), ("leather", wrap(.45, -.35, .15), 40), ("leather", wrap(1.18, .92, .16), 40)]
    # one long bow with two points
    p = curve([(0, -2.28, 1.12), (0, -2.56, .62), (0, -2.66, 0), (0, -2.56, -.62), (0, -2.30, -1.06)], 10)
    o.append(("iron", tube(p, [0, .075, .12, .15, .18, .18, .16, .14, .11, .06], 5, 1.0, up=(1, 0, 0)), 30))
    o.append(("iron2", turned(box((.36, .42, .46), .05), at(0, -2.64, 0)), 30))
    o.append(("wedge", turned(box((.10, .10, .22), .015), at(0, -2.90, 0)), 25))
    return o


@tool
def hammer():
    o = [("wood", haft(.62, -1.36, .10), 50), ("leather", wrap(.30, -.30, .13), 40)]
    o.append(("iron2", turned(box((.34, .36, .34), .045), at(0, -1.25, 0)), 30))
    # the flat face below, the narrow one above
    o.append(("iron", turned(lathe([(0, -.52), (.20, -.52), (.225, -.47), (.225, -.34), (.165, -.27), (.165, -.12)], 8), at(0, -1.25, 0)), 30))
    o.append(("iron", turned(box((.34, .32, .34), .04, .42), at(0, -1.25, .30)), 30))
    o.append(("wedge", turned(box((.07, .07, .18), .01), at(0, -1.45, 0)), 25))
    return o


HOOP, WIDE, DEEP = -3.92, .80, .78


@tool
def net():
    o = [("wood", haft(.75, HOOP + WIDE - .05, .10), 50), ("leather", wrap(.30, -.30, .13), 40)]
    ring = [(WIDE * math.sin(a), HOOP + WIDE * math.cos(a), 0) for a in np.linspace(0, math.tau, 13)[:-1]]
    o.append(("cane", tube(ring, .058, 4, closed=True), 50))
    o.append(("cord", wrap(HOOP + WIDE + .34, HOOP + WIDE - .02, .135), 40))
    # a real net: nine strands down to one knot, two rings that tie them together
    down = lambda t: (WIDE * .97 * math.cos(t * math.pi / 2) ** .62, -DEEP * math.sin(t * math.pi / 2))
    for i in range(9):
        a = math.tau * (i + .5) / 9
        pts = []
        for t in (0, .32, .66, 1):
            r, z = down(t)
            twist = a + (.22 if i % 2 else -.22) * t
            pts.append((r * math.sin(twist), HOOP + r * math.cos(twist), z))
        o.append(("mesh", tube(pts, .026, 3), 60))
    for t in (.30, .62):
        r, z = down(t)
        o.append(("mesh", tube([(r * math.sin(a), HOOP + r * math.cos(a), z) for a in np.linspace(0, math.tau, 11)[:-1]], .026, 3, closed=True), 60))
    o.append(("cord", turned(lathe([(0, -.07), (.07, 0), (0, .07)], 5), at(0, HOOP, -DEEP)), 40))
    return o


@tool
def anvil():
    # the face lies where the hammer of the clip forge comes down
    x, y, top = -.11, -2.4, -.855
    put = lambda s, z: turned(s, at(x, y, z))
    o = [("log", put(lathe([(.62, -3.0), (.56, -2.80), (.53, -2.2), (.55, -1.72), (.50, -1.66)], 10), 0), 40), ("ring", put(lathe([(.51, -1.67), (0, -1.64)], 10), 0), 30)]
    for z in (-2.72, -1.90):
        o.append(("band", put(lathe([(.54, z - .07), (.60, z - .06), (.60, z + .06), (.53, z + .07)], 10), 0), 30))
    o.append(("iron", put(box((1.0, .62, .16), .04, .84), -1.57), 30))
    o.append(("iron", put(box((.56, .38, .30), .03, 1.0), -1.36), 30))
    o.append(("iron", put(box((1.02, .56, .36), .035), top - .18), 30))
    # the horn to his left, the heel to his right
    horn = tube([(x + .48, y, top - .15), (x + .72, y, top - .12), (x + .92, y, top - .08), (x + 1.08, y, top - .03)], [.20, .16, .10, 0], 7, .8)
    o.append(("iron", horn, 45))
    o.append(("iron", turned(box((.30, .46, .18), .03), at(x - .62, y, top - .09)), 30))
    return o


@tool
def tongs():
    o = []
    for s in (1, -1):
        p = curve([(s * .14, .62, 0), (s * .12, .10, 0), (s * .05, -.38, 0), (-s * .02, -.60, 0), (-s * .10, -.80, 0), (-s * .07, -1.08, 0)], 7)
        o.append(("iron", tube([(q[0], q[1], q[2] + s * .025) for q in p], [.05, .05, .048, .055, .07, .055, .04], 5), 50))
    o.append(("iron2", turned(lathe([(0, -.11), (.075, -.10), (.075, .10), (0, .11)], 7), at(0, -.58, 0)), 30))
    return o


@tool
def hot():
    # the piece in the tongs, it glows in the game: a blade that is not one yet
    return [("hot", turned(box((.17, .62, .13), .03, .75), at(0, -1.27, 0)), 25)]


@tool
def mug():
    staves = lathe([(.27, 0), (.315, .02), (.33, .30), (.30, .70), (.285, .80), (.245, .80), (.24, .68)], 10)
    o = [("staves", out(staves), 35), ("wood", out(lathe([(0, 0), (.27, 0)], 10)), 30), ("ale", out(lathe([(.245, .68), (.13, .735), (0, .72)], 10)), 50)]
    for z, r in ((.12, .325), (.62, .312)):
        o.append(("band", out(lathe([(r - .02, z - .05), (r + .02, z - .04), (r + .02, z + .04), (r - .02, z + .05)], 10)), 30))
    o.append(("wood", tube(curve([(.30, -.64, 0), (.52, -.62, 0), (.55, -.36, 0), (.31, -.17, 0)], 6), [.05, .055, .055, .055, .055, .05], 5, 1.3), 50))
    return o


@tool
def tea_bowl():
    o = [("glaze", out(lathe([(.15, 0), (.17, .06), (.15, .07), (.29, .15), (.37, .32), (.385, .48), (.35, .49), (.33, .38)], 14)), 60)]
    o.append(("foot", out(lathe([(0, .02), (.15, 0)], 14)), 30))
    o.append(("tea", out(lathe([(.338, .385), (0, .395)], 14)), 30))
    return o


@tool
def wine_cup():
    o = [("silver", out(lathe([(0, 0), (.21, 0), (.21, .04), (.08, .09), (.045, .22), (.045, .34), (.15, .42), (.25, .58), (.27, .79), (.235, .79), (.222, .62)], 12)), 45)]
    o.append(("wine", out(lathe([(.226, .70), (0, .71)], 12)), 30))
    rim = [(.256 * math.sin(a), -.79, .256 * math.cos(a)) for a in np.linspace(0, math.tau, 13)[:-1]]
    o.append(("gold", tube(rim, .032, 4, closed=True), 40))
    o.append(("gold", out(lathe([(.07, .25), (.10, .28), (.07, .31)], 8)), 40))
    return o


@tool
def bread():
    loaf = lathe([(0, 0), (.13, .03), (.20, .14), (.225, .33), (.20, .53), (.12, .64), (0, .67)], 10, squash=.86)
    o = [("crust", out(loaf, -.08), 60)]
    # three cuts that opened in the oven
    for i, y in enumerate((-.25, -.41, -.57)):
        o.append(("crumb", turned(box((.25 - .04 * abs(i - 1), .075, .05), .02, .7), at(0, y, .171 - .010 * abs(i - 1), rot(0, 0, 24))), 40))
    return o


# ---------------------------------------------------------------- colour: base, deep, pale, out of art/items
WOOD, IRON, IRON2 = ("8A5E3C", "523A28", "BE8E5C"), ("6E7480", "3A3C46", "B4BCC6"), ("8C94A0", "4C505C", "D0D8DE")
LEATHER, GOLD = ("7A3B34", "4A2028", "B0685A"), ("C2944A", "7C5530", "F6DC98")
CLOTH = {
    "wood": WOOD, "wedge": ("C29A6A", "7E5C3C", "E8CC9C"), "leather": LEATHER, "iron": IRON, "iron2": IRON2, "band": ("5C6470", "33353E", "A4ACB8"),
    "cane": ("C9A464", "80603A", "F0D8A0"), "cord": ("8C2F3A", "541B2A", "C4585A"), "mesh": ("E4D4AC", "B09A70", "FFF4D8"),
    "log": ("77543C", "43302A", "A67E58"), "ring": ("C8A070", "8A6442", "EACB98"),
    "hot": ("FFA53C", "E2602C", "FFF0BE"),
    "staves": ("A87446", "6A4830", "D6A872"), "ale": ("FBEFD2", "E2B868", "FFFFFF"),
    "glaze": ("38549A", "1F2D5C", "86A6DE"), "foot": ("C9B698", "8E7A60", "E8DCC4"), "tea": ("A8B45A", "6E8038", "D8DC8C"),
    "silver": ("B4BEC8", "66707E", "F4F8FA"), "wine": ("8C2F3A", "541B2A", "C4585A"), "gold": GOLD,
    "crust": ("C88A48", "8A5530", "EBC084"), "crumb": ("EBCB92", "CFA062", "FBE8BE"),
}
SOFT_LIGHT = ("hot", "ale", "tea", "wine")


def paint(name, mat, P, N, ao, edge, tight):
    base, deep, pale = (rgb(h) for h in CLOTH[mat])
    x, y, z = P.T
    cloud = noise(P, 4.0, 3)
    # what a hand holds is seen from everywhere, the light falls only a little from above
    top = N[:, 2]
    c = mix(base, deep, ramp(cloud, .55, .85) * .30)
    c = mix(c, pale, ramp(top, .2, 1.0) * .28)
    if mat == "wood":
        grain = noise(P * (6, .8, 6), 3.0, 5)
        c = mix(c, deep, ramp(grain, .52, .70) * .55)
        c = mix(c, pale, ramp(-grain, -.40, -.28) * .35)
    elif mat == "staves":
        a = np.arctan2(x, z) / math.tau * 10
        c = mix(c, deep, ramp(-np.abs(a % 1 - .5), -.07, -.02) * .8)
        c = mix(c, deep, ramp(noise(P * (5, 1, 5), 4, 9), .55, .75) * .35)
    elif mat == "log":
        c = mix(c, deep, ramp(noise(P * (5, 5, .7), 2.4, 7), .48, .66) * .7)
        c = mix(c, rgb("6E7F46"), ramp(-z, 2.72, 2.96) * ramp(cloud, .45, .6) * .7)
    elif mat == "ring":
        r = np.hypot(x + .11, y + 2.4)
        c = mix(c, deep, ramp(np.sin(r * 62 + noise(P, 3, 4) * 4), .4, 1) * .55)
    elif mat in ("iron", "iron2", "band"):
        c = mix(c, deep, ramp(noise(P, 7, 12), .55, .72) * .35)
        c = mix(c, rgb("9A6A4C"), ramp(noise(P, 3.2, 21), .66, .80) * .30)
        if name == "anvil":
            c = mix(c, rgb("C8D0D8"), ramp(z, -.90, -.865) * ramp(top, .5, .9) * .75)
        elif name == "tongs":
            c = mix(c, rgb("E8823A"), ramp(-y, .86, 1.06) * .8)
        elif name == "pickaxe":
            c = mix(c, rgb("DDE4E8"), ramp(np.abs(z), .80, 1.06) * .7)
        elif name == "hammer":
            c = mix(c, rgb("DDE4E8"), ramp(-z, .47, .52) * .6)
    elif mat == "leather":
        c = mix(c, deep, ramp(-np.abs(((y + z * .35) / .13) % 1 - .5), -.10, -.03) * .85)
    elif mat == "cord":
        c = mix(c, pale, ramp(np.sin((y + x) * 46), .2, 1) * .5)
    elif mat == "hot":
        c = mix(c, pale, ramp(-y, 1.15, 1.45) * .8)
    elif mat == "ale":
        c = mix(c, rgb("E2B868"), (noise(P, 13, 3, 1) > .68) * .45)
    elif mat == "glaze":
        c = mix(c, rgb("C8D2E4"), ramp(-y, .40, .46) * .9)
        a = np.arctan2(x, z)
        wave = .23 + .030 * np.sin(a * 5)
        c = mix(c, rgb("F6F0DC"), ramp(-np.abs(-y - wave), -.026, -.012) * .9)
    elif mat == "silver":
        a = np.arctan2(x, z)
        c = mix(c, np.ones(3), ramp(-np.abs(np.sin(a * 1.5 + .6)), -.20, -.05) * .55)
    elif mat == "crust":
        c = mix(c, deep, ramp(-z, .02, .16) * .5)
        c = mix(c, rgb("FFF4DC"), ramp(noise(P, 9, 6), .60, .74) * ramp(top, .2, .8) * .55)
    if mat in SOFT_LIGHT:
        shade = .92 + .08 * np.clip(ao, 0, 1)
    elif mat == "mesh":
        shade = .84 + .16 * np.clip(ao, 0, 1)
    else:
        shade = (.60 + .40 * np.clip(ao * 1.15, 0, 1)) * (.86 + .14 * np.clip(tight * 1.2, 0, 1))
        c = mix(c, pale, edge * .55)
    return c * shade[:, None]
