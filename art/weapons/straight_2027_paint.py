"""The painted pictures of the straight scythe and umbrella (2027-01-01): every canopy seen from above and every scythe
blade seen from the side. straight_2027.py lays them on the meshes by position while it makes the maps.

    /mnt/e/tools/fae-py/bin/python3 art/weapons/straight_2027_paint.py     art/out/straight_weapons/work/art_*.png

What a picture covers is SPAN and BOX in straight_2027_lines.py; x right and y or z up."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

import straight_2027_lines as L

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "straight_weapons", "work")
TAU = math.tau
SPAN = L.SPAN
SIZE, SS = 1600, 3
BOX, PPS = L.BOX, 220        # pixels a stud

CREAM, LINEN = (238, 229, 205), (226, 212, 178)
BROWN, OAK = (84, 54, 32), (150, 106, 64)
RED, DEEP, WINE = (150, 40, 50), (104, 24, 36), (66, 14, 24)
GOLD, PALE = (206, 158, 74), (240, 210, 138)
TIDE, SEA, NIGHT = (70, 146, 214), (36, 88, 150), (20, 46, 88)
STEEL, INK = (206, 210, 218), (40, 38, 46)


class Disc:
    """a picture in polar terms: r as a share of the cloth's radius, a in turns"""

    def __init__(self, ground):
        self.n = SIZE * SS
        self.im = Image.new("RGB", (self.n, self.n), ground)
        self.d = ImageDraw.Draw(self.im)

    def xy(self, x, y):
        return ((x / SPAN + 1) / 2 * self.n, (1 - y / SPAN) / 2 * self.n)

    def at(self, r, a):
        return self.xy(r * math.cos(TAU * a), r * math.sin(TAU * a))

    def w(self, share):
        return max(1, round(share / SPAN / 2 * self.n))

    def circle(self, r, fill, c=(0, 0)):
        x0, y0 = self.xy(c[0] - r, c[1] + r)
        x1, y1 = self.xy(c[0] + r, c[1] - r)
        self.d.ellipse((x0, y0, x1, y1), fill=fill)

    def ring(self, r, width, fill, c=(0, 0)):
        h = width / 2
        x0, y0 = self.xy(c[0] - r - h, c[1] + r + h)
        x1, y1 = self.xy(c[0] + r + h, c[1] - r - h)
        self.d.ellipse((x0, y0, x1, y1), outline=fill, width=self.w(width))

    def line(self, pts, width, fill, taper=False):
        """pts in (x, y); round joints; taper: runs out to a point"""
        n = len(pts) - 1
        for i, p in enumerate(pts):
            k = 1 - i / n if taper else 1
            r = self.w(width * max(k, .12)) / 2
            x, y = self.xy(*p)
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
            if i < n:
                self.d.line([(x, y), self.xy(*pts[i + 1])], fill=fill, width=max(1, round(2 * r)))

    def outline(self, k, f, steps, r_in=None, fill=None):
        """a closed line r = f(u) k times round, filled out to beyond the rim (or in to the middle)"""
        pts = [self.at(f((i / steps) % 1), (i / steps) / k) for i in range(steps * k)]
        if r_in is None:
            self.d.polygon(pts, fill=fill)
        return pts

    def radial(self, inner, outer, r0, r1):
        """a soft change of colour from the middle to the rim"""
        for i in range(160, -1, -1):
            u = i / 160
            self.circle(L.lerp(r0, r1, u), tuple(round(L.lerp(a, b, u)) for a, b in zip(inner, outer)))

    def star(self, r, a, size, fill, points=4):
        cx, cy = r * math.cos(TAU * a), r * math.sin(TAU * a)
        pts = []
        for i in range(points * 2):
            q = size if i % 2 == 0 else size * .26
            b = TAU * (a + i / (points * 2))
            pts.append(self.xy(cx + q * math.cos(b), cy + q * math.sin(b)))
        self.d.polygon(pts, fill=fill)

    def save(self, name):
        self.im.resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(OUT, name))


# one breaking wave: u along the water 0..1, v its height; the crest curls over forwards
CURL = L.spline([(-.34, 0), (-.05, .16), (.2, .46), (.42, .82), (.68, 1.0), (.9, .96), (1.02, .8), (.98, .64)], 6)
UNDER = L.spline([(.98, .64), (.92, .76), (.82, .79), (.73, .7), (.73, .54), (.84, .4), (1.02, .3)], 6)


def waves(d, k, r0, high, body, foam, inner, shift=0.0, width=.011, lines=2, turn=1):
    """k waves round, standing on the radius r0 and breaking towards the middle; everything out of r0 is water"""
    place = lambda u, v, j: ((r0 - v * high) * math.cos(TAU * turn * (j + u + shift) / k), (r0 - v * high) * math.sin(TAU * turn * (j + u + shift) / k))
    big = d.n * 2
    ring = Image.new("L", d.im.size, 0)
    q = ImageDraw.Draw(ring)
    q.rectangle((0, 0, big, big), fill=255)
    a, b = d.xy(-r0, r0), d.xy(r0, -r0)
    q.ellipse((*a, *b), fill=0)
    for j in range(k):
        q.polygon([d.xy(*place(u, v, j)) for u, v in CURL + UNDER[1:] + [(1.0, -.3), (.3, -.3), (-.34, -.3)]], fill=255)
    d.im.paste(body, mask=ring)
    d.d = ImageDraw.Draw(d.im)
    for j in range(k):
        # the water's own lines, following the back of the wave
        for i in range(lines):
            s = .78 - .24 * i
            pts = [place(.02 + .1 * i + u * s, v * s - .04, j) for u, v in CURL[3:-13]]
            d.line(pts[::-1], width * .7, inner, True)
        d.line([place(u, v, j) for u, v in CURL][:3:-1], width, foam, True)
        d.line([place(u, v, j) for u, v in CURL[14:]], width, foam)
        d.line([place(u, v, j) for u, v in UNDER[:16]], width * .8, foam, True)
        # drops off the crest
        for u, v, size in ((1.14, .92, .5), (1.2, .68, .36)):
            x, y = place(u, v, j)
            d.circle(width * size, foam, (x, y))


def scales(d, k, r0, r1, rows, ground, line, width):
    """seigaiha: rows of scales of concentric arcs, each row over the one further in"""
    step = (r1 - r0) / rows
    for row in range(rows):
        r = r0 + step * (row + 1)
        size = math.pi * r / k * 1.04
        for j in range(k):
            a = (j + (.5 if row % 2 else 0)) / k
            c = (r * math.cos(TAU * a), r * math.sin(TAU * a))
            for share, colour in ((1, line), (1 - width / size * 1.1, ground), (.68, line), (.68 - width / size, ground), (.36, line), (.36 - width / size, ground)):
                if share > 0:
                    d.circle(size * share, colour, c)


def crescent(d, R, off, r, fill, turn=.0):
    """a moon round the middle: a disc with another cut out of it, off to one side"""
    mask = Image.new("L", d.im.size, 0)
    q = ImageDraw.Draw(mask)
    q.ellipse((*d.xy(-R, R), *d.xy(R, -R)), fill=255)
    c = (off * math.cos(TAU * turn), off * math.sin(TAU * turn))
    q.ellipse((*d.xy(c[0] - r, c[1] + r), *d.xy(c[0] + r, c[1] - r)), fill=0)
    d.im.paste(fill, mask=mask)
    d.d = ImageDraw.Draw(d.im)


def gores(d, dark, amount):
    """each gore a touch darker along its ribs, as waxed paper pulled tight is"""
    n = 720
    im = Image.new("L", (n, 1))
    for i in range(n):
        f = (i / n * L.RIBS) % 1
        im.putpixel((i, 0), round(255 * amount * abs(f - .5) ** 2 * 4))
    shade = Image.new("L", (900, 900), 0)
    px = shade.load()
    for y in range(900):
        for x in range(900):
            a = math.atan2(450 - y, x - 450) / TAU % 1
            px[x, y] = im.getpixel((int(a * n) % n, 0))
    d.im.paste(Image.new("RGB", d.im.size, dark), mask=shade.resize(d.im.size, Image.BICUBIC))
    d.d = ImageDraw.Draw(d.im)


def canopy_wood():
    d = Disc(CREAM)
    d.radial((240, 231, 208), (222, 204, 164), .2, 1.0)
    scales(d, 32, .60, .84, 3, (229, 214, 180), (162, 120, 78), .009)
    # the next row would hang over the band, which covers it
    for r, w in ((.855, .02), (.905, .0)):
        d.ring(r, w or .01, BROWN)
    pts = d.im
    mask = Image.new("L", d.im.size, 255)
    ImageDraw.Draw(mask).ellipse((*d.xy(-.875, .875), *d.xy(.875, -.875)), fill=0)
    pts.paste((98, 64, 38), mask=mask)
    d.d = ImageDraw.Draw(d.im)
    d.ring(.895, .007, (176, 132, 84))
    d.ring(.575, .012, BROWN)
    d.ring(.548, .005, BROWN)
    d.circle(.2, (98, 64, 38))
    d.ring(.235, .008, BROWN)
    d.ring(.176, .007, (176, 132, 84))
    gores(d, (120, 84, 48), .30)
    d.save("art_wood_canopy.png")


def canopy_iron():
    d = Disc(CREAM)
    d.radial((244, 236, 216), (228, 212, 184), .2, .8)
    # thin rings on calm water
    for r, w in ((.31, .005), (.345, .008), (.385, .004)):
        d.ring(r, w, (176, 72, 74))
    waves(d, 16, .80, .25, RED, (246, 236, 214), (196, 92, 88), 0, .013, 2)
    d.ring(.865, .008, (246, 236, 214))
    mask = Image.new("L", d.im.size, 255)
    ImageDraw.Draw(mask).ellipse((*d.xy(-.915, .915), *d.xy(.915, -.915)), fill=0)
    d.im.paste(DEEP, mask=mask)
    d.d = ImageDraw.Draw(d.im)
    d.ring(.915, .008, (214, 182, 150))
    d.circle(.215, DEEP)
    d.circle(.2, RED)
    d.ring(.165, .006, (246, 236, 214))
    for j in range(16):
        d.star(.262, (j + .5) / 16, .024, RED, 2)
    gores(d, (60, 20, 24), .26)
    d.save("art_iron_canopy.png")


def canopy_fae():
    d = Disc(CREAM)
    d.radial((250, 244, 228), (196, 220, 232), .25, .8)
    # the path of the moon, and the moon itself round the crown
    for r, w in ((.535, .004), (.565, .007), (.595, .004)):
        d.ring(r, w, GOLD)
    # its dark part holds the night
    d.circle(.475, GOLD)
    c = (.082 * math.cos(TAU * .125), .082 * math.sin(TAU * .125))
    d.circle(.458, (250, 226, 156))
    d.circle(.368, GOLD, c)
    d.circle(.356, NIGHT, c)
    for i in range(60, -1, -1):
        u = i / 60
        d.circle(.2 + .15 * u, tuple(round(L.lerp(a, b, u)) for a, b in zip(SEA, NIGHT)), tuple(q * u for q in c))
    for j in range(22):
        a = j / 22 + .01 * (j % 3)
        r = .255 + .05 * (j * 7 % 5) / 4
        d.star(r, a, .012 if j % 3 else .024, (250, 232, 180))
    rnd = random.Random(4)
    for j in range(46):
        a, r = rnd.random(), rnd.uniform(.5, .66)
        d.circle(rnd.uniform(.003, .0065), GOLD, (r * math.cos(TAU * a), r * math.sin(TAU * a)))
    for j in range(8):
        d.star(.565, (j + .5) / 8, .036, GOLD)
    # two waters, the far one pale
    waves(d, 16, .83, .24, (124, 178, 214), (244, 244, 236), (176, 212, 232), .5, .009, 1)
    waves(d, 16, .885, .215, SEA, PALE, TIDE, 0, .012, 2)
    d.ring(.915, .006, TIDE)
    mask = Image.new("L", d.im.size, 255)
    ImageDraw.Draw(mask).ellipse((*d.xy(-.945, .945), *d.xy(.945, -.945)), fill=0)
    d.im.paste(NIGHT, mask=mask)
    d.d = ImageDraw.Draw(d.im)
    d.ring(.945, .009, GOLD)
    # a gold hem along the petals
    R = 1.0
    hem = [(R * L.rim("fae", i / 24) * .991, i / 24 / 16) for i in range(24 * 16 + 1)]
    d.line([(r * math.cos(TAU * a), r * math.sin(TAU * a)) for r, a in hem], .02, GOLD)
    d.circle(.212, GOLD)
    d.circle(.2, RED)
    d.ring(.16, .006, PALE)
    for j in range(16):
        d.star(.185, (j + .5) / 16, .02, PALE, 2)
    gores(d, (40, 60, 96), .24)
    d.save("art_fae_canopy.png")


def lily(d, r, a, size, petal, thread, glow):
    """a red spider lily seen from above: six ribbons curling back, long threads out past them"""
    c = (r * math.cos(TAU * a), r * math.sin(TAU * a))
    place = lambda q, b: (c[0] + q * math.cos(TAU * b), c[1] + q * math.sin(TAU * b))
    for j in range(12):
        b = a + (j + .5) / 12
        tip = []
        for i in range(9):
            u = i / 8
            tip.append(place(size * 1.28 * u, b + .05 * u * u * (1 if j % 2 else -1)))
        for q in (d, glow):
            q.line(tip, .005, thread)
            q.circle(.0095, (255, 176, 120), tip[-1])
    for j in range(6):
        b = a + j / 6
        rib = [place(size * (1.02 * math.sin(u / 10 * 2.05)), b + .075 * (u / 10) ** 2) for u in range(11)]
        d.line(rib, .03, (88, 12, 22), True)
        d.line(rib, .021, petal, True)
        glow.line(rib, .009, (150, 24, 28), True)
    d.circle(size * .13, (88, 12, 22), c)


def canopy_warden():
    d, g = Disc(WINE), Disc((0, 0, 0))
    d.radial((120, 24, 34), (34, 9, 16), .25, .98)
    crescent(d, .47, .09, .35, (112, 78, 42), .125)
    crescent(d, .458, .087, .352, (160, 118, 66), .125)
    for r, w in ((.505, .005), (.53, .009)):
        d.ring(r, w, (132, 94, 52))
    # brambles woven round under the flowers
    for way in (0, .5):
        pts = []
        for i in range(481):
            a = i / 480
            r = .735 + .055 * math.sin(TAU * (a * 8 + way))
            pts.append((r * math.cos(TAU * a), r * math.sin(TAU * a)))
        d.line(pts, .016, (16, 8, 12))
        for i in range(0, 480, 10):
            (x, y), (x1, y1) = pts[i], pts[i + 1]
            s = 1 if (i // 10) % 2 else -1
            n = math.hypot(x1 - x, y1 - y)
            tx, ty = (x1 - x) / n, (y1 - y) / n
            d.d.polygon([d.xy(x - tx * .016, y - ty * .016), d.xy(x + tx * .016, y + ty * .016), d.xy(x - ty * s * .045 + tx * .02, y + tx * s * .045 + ty * .02)],
                        fill=(16, 8, 12))
    for j in range(8):
        lily(d, .735, (j + .5) / 8 + 1 / 32, .125, (214, 42, 46), (226, 84, 66), g)
    d.ring(.9, .006, (132, 94, 52))
    hem = [(L.rim("warden", i / 24) * .985, i / 24 / 16) for i in range(24 * 16 + 1)]
    d.line([(r * math.cos(TAU * a), r * math.sin(TAU * a)) for r, a in hem], .034, (128, 92, 50))
    d.line([(r * math.cos(TAU * a), r * math.sin(TAU * a)) for r, a in [(r * .972, a) for r, a in hem]], .006, (190, 148, 90))
    d.circle(.23, (132, 94, 52))
    d.circle(.215, (30, 10, 16))
    for j in range(16):
        d.star(.2, (j + .5) / 16, .05, (188, 146, 88), 2)
    gores(d, (8, 3, 6), .45)
    d.save("art_warden_canopy.png")
    g.save("art_warden_canopy_glow.png")


# ============================================================================== blades

class Side:
    def __init__(self):
        x0, z0, x1, z1 = BOX
        self.size = (round((x1 - x0) * PPS), round((z1 - z0) * PPS))
        self.im = Image.new("RGBA", (self.size[0] * 2, self.size[1] * 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def xy(self, p):
        return ((p[0] - BOX[0]) * PPS * 2, (BOX[3] - p[1]) * PPS * 2)

    def poly(self, pts, fill):
        self.d.polygon([self.xy(p) for p in pts], fill=(*fill, 255))

    def line(self, pts, width, fill, taper=False):
        n = len(pts) - 1
        for i, p in enumerate(pts):
            r = max(1.0, width * PPS * (max(1 - i / n, .15) if taper else 1))
            x, y = self.xy(p)
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=(*fill, 255))
            if i < n:
                self.d.line([(x, y), self.xy(pts[i + 1])], fill=(*fill, 255), width=max(1, round(2 * r)))

    def save(self, name):
        # the colour runs on under the clear part, so that no dark seam shows round a shape
        im = self.im.resize(self.size, Image.LANCZOS)
        im.save(os.path.join(OUT, name))


BEVEL = .72


def along(tier, w, t0, t1, n=60):
    return [L.across(tier, L.lerp(t0, t1, i / n), w) for i in range(n + 1)]


def honed(s, tier, dull, bright, t0=.0):
    """the ground edge: dull where it starts, a soft line of light half way, brightest at the very edge"""
    n = 16
    for i in range(n):
        u = (i + .5) / n
        k = .75 * u ** 1.6 + .25 * math.exp(-((u - .34) / .1) ** 2)
        s.poly(along(tier, L.lerp(BEVEL, 1.02, i / n) - .004, t0, .998) + along(tier, L.lerp(BEVEL, 1.02, (i + 1) / n), t0, .998)[::-1],
               tuple(round(L.lerp(a, b, k)) for a, b in zip(dull, bright)))


def blade_wood():
    s = Side()
    for w, fat in ((.2, .016), (.29, .008)):
        s.line(along("wood", w, .11, .86), fat, (176, 132, 84))
    s.save("art_wood_blade.png")


def blade_iron():
    """a saw line of bright steel bitten into the dark"""
    s = Side()
    n, t0, t1 = 8, .1, .94
    top, pts = along("iron", 1.02, t0, t1), []
    t = t0
    step = (t1 - t0) / n
    for i in range(n):
        reach = L.lerp(.3, .46, i / (n - 1))
        pts += [L.across("iron", t0 + step * i, .78), L.across("iron", t0 + step * (i + .3), reach), L.across("iron", t0 + step * (i + .98), .7)]
    s.poly(pts + top[::-1], (206, 210, 216))
    honed(s, "iron", (172, 176, 186), (236, 240, 244))
    s.line(pts, .014, (30, 30, 36))
    s.line(along("iron", .13, .09, .9), .012, (150, 152, 160))
    s.save("art_iron_blade.png")


def blade_fae():
    """red water breaking along the edge, its crests drawn in gold"""
    s = Side()
    n, t0, t1 = 7, .1, .93
    step = (t1 - t0) / n
    size = lambda i: L.lerp(.44, .3, i / (n - 1))
    at = lambda i, u, v: L.across("fae", t0 + step * (i + u), .8 - v * size(i))
    s.poly(along("fae", .74, t0, t1) + along("fae", 1.02, t0, t1)[::-1], (128, 32, 42))
    for i in range(n):
        s.poly([at(i, u, v) for u, v in CURL + UNDER[1:] + [(1.0, 0)]], (150, 40, 50))
    for i in range(n):
        k = L.lerp(1, .6, i / (n - 1))
        s.line([at(i, .1 + u * .74, v * .74 - .05) for u, v in CURL[3:-13]][::-1], .009 * k, (214, 120, 84), True)
        s.line([at(i, u, v) for u, v in CURL][:3:-1], .019 * k, (222, 176, 92), True)
        s.line([at(i, u, v) for u, v in CURL[14:]], .017 * k, (222, 176, 92))
        s.line([at(i, u, v) for u, v in UNDER[:18]], .014 * k, (222, 176, 92), True)
    honed(s, "fae", (170, 180, 196), (246, 249, 252))
    s.line(along("fae", BEVEL, .02, .97), .011, (222, 176, 92))
    s.save("art_fae_blade.png")


def blade_warden():
    """a bramble chased into the steel, its thorns and leaves, running out towards the tip"""
    s = Side()
    bronze, light = (128, 90, 50), (196, 152, 92)
    path = []
    for i in range(121):
        u = i / 120
        path.append(L.across("warden", L.lerp(.1, .86, u), .5 + .13 * math.sin(u * TAU * 3.5) * (1 - u * .4)))
    s.line(path, .03, bronze, True)
    s.line(path, .015, light, True)
    for i in range(5, 112, 6):
        (x, y), (x1, y1) = path[i], path[i + 1]
        side = 1 if (i // 6) % 2 else -1
        n = math.hypot(x1 - x, y1 - y)
        tx, ty = (x1 - x) / n, (y1 - y) / n
        k = (1 - i / 150)
        o = (-ty * side, tx * side)
        leaf = [(x - tx * .03, y - ty * .03), (x + (o[0] * .1 + tx * .02) * k, y + (o[1] * .1 + ty * .02) * k),
                (x + (o[0] * .22 + tx * .17) * k, y + (o[1] * .22 + ty * .17) * k), (x + (o[0] * .05 + tx * .12) * k, y + (o[1] * .05 + ty * .12) * k)]
        s.poly(leaf, light if side > 0 else bronze)
    honed(s, "warden", (128, 136, 158), (232, 238, 248))
    s.line(along("warden", BEVEL, .02, .97), .012, (10, 10, 14))
    s.save("art_warden_blade.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (canopy_wood, canopy_iron, canopy_fae, canopy_warden, blade_wood, blade_iron, blade_fae, blade_warden):
        f()
    tiles = [Image.open(os.path.join(OUT, f"art_{t}_canopy.png")).resize((640, 640), Image.LANCZOS) for t in L.ALL]
    blades = [Image.open(os.path.join(OUT, f"art_{t}_blade.png")).resize((640, 494), Image.LANCZOS) for t in L.ALL]
    sheet = Image.new("RGB", (2560, 1134), (70, 70, 76))
    for i, (a, b) in enumerate(zip(tiles, blades)):
        sheet.paste(a, (i * 640, 0))
        sheet.paste(b, (i * 640, 640), b)
    sheet.save(os.path.join(OUT, "art_sheet.png"))
