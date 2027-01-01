"""The outlines of the straight scythe and umbrella of 2027-01-01, one design a tier. Plain tuples and no Blender, so
that the silhouette sheet, the painted maps and the meshes all read the same lines.

    /mnt/e/tools/fae-py/bin/python3 art/weapons/straight_2027_lines.py     art/out/straight_weapons/shots/silhouettes.png

Kit space: the hand at the origin, the weapon along +z, the scythe blade towards -x. Scythe lines are (x, z)."""
import math
import os

TAU = math.tau
ALL = ("wood", "iron", "fae", "warden")
# what the painted pictures cover: a canopy -SPAN..SPAN of the cloth's radius, a blade x0, z0, x1, z1 in studs
SPAN = 1.08
BOX = (-5.0, 2.0, 2.0, 7.4)


def lerp(a, b, t):
    return a + (b - a) * t


def spline(points, n):
    """Catmull-Rom through the points, n steps a span"""
    p = [tuple(q) for q in points]
    p = [tuple(2 * a - b for a, b in zip(p[0], p[1]))] + p + [tuple(2 * a - b for a, b in zip(p[-1], p[-2]))]
    out = []
    for k in range(1, len(p) - 2):
        a, b, c, d = p[k - 1:k + 3]
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - s) * t * t + (3 * q - o - 3 * r + s) * t ** 3)
                             for o, q, r, s in zip(a, b, c, d)))
    out.append(p[-2])
    return out


# ============================================================================== scythe

HEAD = 5.2
TIP = (-4.52, 2.36)
# the blade from the head to the tip: its back, and its sharp inside
BACK = {
    "wood": [(0, 5.56), (-.9, 5.98), (-1.95, 6.08), (-3.0, 5.68), (-3.86, 4.82), (-4.42, 3.66), TIP],
    "iron": [(0, 5.66), (-.9, 6.1), (-1.95, 6.2), (-3.02, 5.8), (-3.9, 4.9), (-4.45, 3.7), TIP],
    "fae": [(0, 5.66), (-.9, 6.14), (-1.95, 6.26), (-3.04, 5.86), (-3.92, 4.94), (-4.47, 3.72), TIP],
    "warden": [(0, 5.66), (-.9, 6.1), (-1.95, 6.2), (-3.04, 5.82), (-3.92, 4.92), (-4.47, 3.72), TIP],
}
EDGE = {
    "wood": [(0, 4.84), (-.85, 5.1), (-1.8, 5.1), (-2.72, 4.74), (-3.52, 4.1), (-4.12, 3.28), TIP],
    "iron": [(0, 4.72), (-.85, 4.98), (-1.8, 5.02), (-2.74, 4.7), (-3.55, 4.08), (-4.15, 3.28), TIP],
    "fae": [(0, 4.74), (-.85, 4.98), (-1.8, 5.02), (-2.76, 4.72), (-3.57, 4.1), (-4.17, 3.28), TIP],
    "warden": [(0, 4.66), (-.85, 4.92), (-1.8, 4.98), (-2.76, 4.69), (-3.57, 4.08), (-4.17, 3.28), TIP],
}
STEPS = 8       # of every span of the two lines


def back_line(tier):
    return spline(BACK[tier], STEPS)


def edge_line(tier):
    return spline(EDGE[tier], STEPS)


def on(line, t):
    """a point t 0..1 of the way along a line of points"""
    f = max(0.0, min(1.0, t)) * (len(line) - 1)
    i = min(int(f), len(line) - 2)
    return tuple(lerp(a, b, f - i) for a, b in zip(line[i], line[i + 1]))


def across(tier, t, w):
    """t from the head to the tip, w from the back (0) to the edge (1); w may run past either"""
    a, b = on(back_line(tier), t), on(edge_line(tier), t)
    return (lerp(a[0], b[0], w), lerp(a[1], b[1], w))


def raked(tier, t, long, lean, foot):
    """a raked thorn on the back of the blade at t: `long` out, its point leaning back to the head by `lean`"""
    p, q = on(back_line(tier), t - .012), on(back_line(tier), t + .012)
    d = math.hypot(q[0] - p[0], q[1] - p[1])
    a = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)     # along, to the tip
    o = (a[1], -a[0])
    if o[0] * p[0] + o[1] * (p[1] - 3.2) < 0:      # away from the middle of the crescent
        o = (-o[0], -o[1])
    at = lambda u, v: (p[0] + a[0] * u + o[0] * v, p[1] + a[1] * u + o[1] * v)
    return [at(foot * .8, -.07), at(foot * .5, .01), at(-lean * .3, long * .5), at(-lean, long), at(-foot * .3, long * .34), at(-foot * .5, .0), at(-foot * .6, -.07)]


def horn(a, b, c, wide):
    """a tapering curved blade from a over b to the point c, `wide` at its foot; closed outline"""
    mid = [a, b, c]
    path = spline(mid, 9)
    left, right = [], []
    for i, p in enumerate(path[:-1]):
        q = path[i + 1]
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        n = (-(q[1] - p[1]) / d, (q[0] - p[0]) / d)
        w = wide / 2 * (1 - (i / (len(path) - 1)) ** 1.5)
        left.append((p[0] + n[0] * w, p[1] + n[1] * w))
        right.append((p[0] - n[0] * w, p[1] - n[1] * w))
    return left + [path[-1]] + right[::-1]


def moon(c, R, a0, a1, fat, n=18):
    """a crescent about c whose horns stand at the angles a0 and a1 (degrees), `fat` across its belly"""
    out, inner = [], []
    for i in range(n + 1):
        u = i / n
        a = math.radians(lerp(a0, a1, u))
        w = fat * math.sin(math.pi * u) ** .8
        out.append((c[0] + R * math.cos(a), c[1] + R * math.sin(a)))
        inner.append((c[0] + (R - w) * math.cos(a), c[1] + (R - w) * math.sin(a)))
    return out + inner[-2:0:-1]


def fins(tier):
    """{name: outline}: the flat blades that stand on the head and on the back of the blade"""
    if tier == "wood":
        return {"heel": [(.1, 5.46), (.56, 5.4), (.72, 5.22), (.56, 5.04), (.1, 5.0)]}
    if tier == "iron":
        return {
            "pick": [(.1, 5.5), (.52, 5.44), (1.36, 5.12), (.52, 5.06), (.1, 5.0)],
            "beard": [(-.3, 5.0), (-1.2, 5.16), (-1.02, 4.92), (-.8, 4.4), (-.56, 4.72), (-.3, 4.7)],
            "neck": [(-.3, 5.78), (-.66, 6.06), (-1.02, 6.2), (-1.26, 6.16), (-1.08, 5.86), (-.3, 5.5)],
        }
    if tier == "fae":
        crest = spline([(-1.9, 6.3), (-1.3, 6.27), (-.55, 6.1), (.1, 6.12), (.62, 6.4), (1.06, 6.84)], 4)
        under = spline([(1.06, 6.84), (.72, 6.27), (.2, 5.82), (-.5, 5.8), (-1.25, 6.06), (-1.9, 6.3)], 4)
        return {"moon": moon((.06, 5.16), .92, -150, 48, .27), "wave": crest + under[1:-1]}
    return {
        "sickle": horn((.05, 5.42), (.98, 5.46), (1.56, 4.46), .58),
        "barb": horn((-.26, 4.92), (-.62, 4.62), (-.72, 4.02), .33),
        "thorn0": [(.16, 5.6), (.14, 5.95), (.3, 6.56), (-.04, 6.1), (-.14, 5.6)],
        "thorn1": raked(tier, .15, .52, .3, .4),
        "thorn2": raked(tier, .28, .44, .26, .36),
        "thorn3": raked(tier, .41, .36, .22, .31),
        "thorn4": raked(tier, .54, .28, .18, .26),
        "thorn5": raked(tier, .66, .2, .13, .2),
    }


# the slit that parts the blade from the rail along its back: t from, t to, w of its two sides at the middle
SLIT = {"fae": (.1, .7, .11, .29), "warden": (.14, .55, .16, .27)}

BLOCK = {
    "wood": [(-.4, 4.74), (-.4, 5.62), (.28, 5.56), (.28, 4.8)],
    "iron": [(-.5, 4.66), (-.5, 5.68), (-.34, 5.8), (.2, 5.8), (.34, 5.66), (.34, 4.86), (.2, 4.66)],
    "fae": [(-.42, 4.76), (-.5, 5.2), (-.42, 5.66), (-.1, 5.84), (.24, 5.66), (.34, 5.2), (.24, 4.76), (-.1, 4.58)],
    "warden": [(-.5, 4.58), (-.42, 5.15), (-.54, 5.72), (-.12, 5.84), (.28, 5.66), (.36, 5.1), (.2, 4.6)],
}
SHAFT = .115
# (radius, z) from the butt's point up
BUTT = {
    "wood": [(0, -2.5), (.13, -2.47), (.18, -2.36), (.17, -2.24), (.12, -2.14)],
    "iron": [(0, -2.5), (.05, -2.38), (.15, -2.12), (.17, -2.0), (.12, -1.94)],
    "fae": [(0, -2.5), (.07, -2.28), (.13, -2.1), (.07, -1.97), (.17, -1.91), (.17, -1.85), (.12, -1.79)],
    "warden": [(0, -2.5), (.08, -2.2), (.15, -1.98), (.09, -1.9), (.2, -1.82), (.12, -1.72)],
}

# ============================================================================== umbrella

RIBS = 16
APEX, DROP = 4.9, 1.3
DIAMETER = dict(wood=6.2, iron=6.8, fae=7.4, warden=7.6)
STICK = dict(wood=.36, iron=.44, fae=.48, warden=.5)
# how far the cloth is drawn in between two ribs, as a share of the cloth's own radius
# (under 0: it swells out, a petal a gore)
SCALLOP = dict(wood=0.0, iron=.04, fae=-.05, warden=.095)
# one rib's point seen flat, half of it: (along 0..1, half width)
POINT = {
    "wood": [(0, .05), (.3, .07), (1, 0)],
    "iron": [(0, .04), (.14, .04), (.32, .145), (.6, .085), (1, 0)],
    "fae": [(0, .035), (.12, .035), (.2, .11), (.38, .2), (.6, .09), (1, 0)],
    "warden": [(0, .045), (.1, .06), (.16, .2), (.3, .07), (.5, .085), (1, 0)],
}
# closed: z where the cloth ends, z of the points' tips, radius of the spindle there, radius of the tips
SHUT = dict(wood=(1.75, 1.12, .37, .45), iron=(1.8, .9, .4, .54), fae=(1.8, .78, .42, .585), warden=(1.8, .72, .42, .6))
# one blade of the shut ring: (along, half width); sixteen stand side by side
LEAF = {
    "wood": [(0, .055), (.3, .075), (1, 0)],
    "iron": [(0, .05), (.1, .05), (.3, .094), (.62, .074), (1, 0)],
    "fae": [(0, .05), (.08, .05), (.18, .08), (.4, .1), (.7, .068), (1, 0)],
    "warden": [(0, .05), (.1, .06), (.16, .1), (.27, .065), (.48, .086), (1, 0)],
}


def cloth_radius(tier):
    return DIAMETER[tier] / 2 - STICK[tier]


def spindle(tier, z):
    """radius of the shut canopy"""
    foot, _, r, _ = SHUT[tier]
    return lerp(r, .108, max(0.0, min(1.0, (z - foot) / (4.74 - foot))) ** .92)


def rim(tier, u):
    """share of the cloth's radius at u ribs round: 1 on a rib, drawn in between two"""
    f = u - math.floor(u)
    return 1 - SCALLOP[tier] * math.sin(math.pi * f) ** .9


# ============================================================================== the sheet

def sheet():
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "out", "straight_weapons", "shots")
    os.makedirs(out, exist_ok=True)
    k, W, H = 3, 560, 860
    img = Image.new("RGB", (W * 4 * k, (H + 620 + 900) * k), (232, 230, 224))
    d = ImageDraw.Draw(img)
    ink = (22, 22, 28)
    for i, tier in enumerate(ALL):
        s = 88 * k
        px = lambda p: ((i * W + 440) * k + p[0] * s, 620 * k - p[1] * s)
        poly = lambda pts, c=ink: d.polygon([px(p) for p in pts], fill=c)
        poly(back_line(tier) + edge_line(tier)[::-1])
        if tier in SLIT:
            t0, t1, a, b = SLIT[tier]
            hi, lo = [], []
            for j in range(25):
                u = j / 24
                fat = math.sin(math.pi * u) ** .6
                hi.append(across(tier, lerp(t0, t1, u), a))
                lo.append(across(tier, lerp(t0, t1, u), lerp(a, b, fat)))
            poly(hi + lo[::-1], (232, 230, 224))
        for o in fins(tier).values():
            poly(o)
        poly(BLOCK[tier])
        poly([(-SHAFT, -2.2), (-SHAFT, 5.6), (SHAFT, 5.6), (SHAFT, -2.2)])
        poly([(-r, z) for r, z in BUTT[tier]] + [(r, z) for r, z in BUTT[tier][::-1]])
        poly([(-.14, -1.5), (-.14, .56), (.14, .56), (.14, -1.5)])
        # open, from above
        s = 74 * k
        px = lambda p: ((i * W + 280) * k + p[0] * s, (H + 310) * k - p[1] * s)
        R = cloth_radius(tier)
        ring = []
        for j in range(RIBS * 8):
            u = j / 8
            r = R * rim(tier, u)
            ring.append((r * math.cos(TAU * u / RIBS), r * math.sin(TAU * u / RIBS)))
        poly(ring)
        for j in range(RIBS):
            a = TAU * j / RIBS
            c, n = math.cos(a), math.sin(a)
            L = STICK[tier] + .1
            pts = [(R - .1 + u * L, w) for u, w in POINT[tier]] + [(R - .1 + u * L, -w) for u, w in POINT[tier][::-1]]
            poly([(x * c - y * n, x * n + y * c) for x, y in pts])
        # closed, lying on its side
        s = 110 * k
        px = lambda p: ((i * W + 280) * k + p[0] * s, (H + 620 + 640) * k - p[1] * s)
        foot, end, r0, r1 = SHUT[tier]
        prof = [(spindle(tier, z), z) for z in [lerp(foot, 4.74, q / 10) for q in range(11)]] + [(.17, 4.8), (.1, 4.95), (.06, 5.1), (0, 5.6)]
        poly([(r, z) for r, z in prof] + [(-r, z) for r, z in prof[::-1]])
        poly([(-.11, -1.7), (-.11, foot), (.11, foot), (.11, -1.7)])
        poly([(-.14, -1.45), (-.14, .6), (.14, .6), (.14, -1.45)])
        poly([(0, -2.0), (.1, -1.7), (-.1, -1.7)])
        for j in range(RIBS):
            a = TAU * (j + .5) / RIBS
            c, n = math.cos(a), math.sin(a)
            pts = []
            for side in (1, -1):
                row = []
                for u, w in LEAF[tier]:
                    r, z = lerp(r0, r1, u), lerp(foot + .1, end, u)
                    row.append((r * c - side * w * n, z))
                pts += row if side == 1 else row[::-1]
            poly(pts)
    img = img.resize((W * 4, H + 1520), Image.LANCZOS)
    img.save(os.path.join(out, "silhouettes.png"))


if __name__ == "__main__":
    sheet()
