"""Guild and city emblems, drawn as flat vector-style art with 4x supersampling. Outputs 512px transparent PNGs to art/emblems/."""
import math
import sys
from PIL import Image, ImageDraw, ImageFilter

SS = 4
N = 1024
W = N * SS

GOLD, GOLD_D, GOLD_L = (222, 183, 92), (160, 120, 48), (250, 228, 150)
CREAM, CREAM_D = (244, 234, 206), (205, 190, 154)
STEEL, STEEL_D, STEEL_L = (186, 196, 204), (104, 116, 128), (232, 238, 242)
INK = (28, 36, 40)


def P(pts):
    return [(x * SS, y * SS) for x, y in pts]


def bez(p0, p1, p2, p3, n=28):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def rot(pts, ang, c=(0, 0)):
    s, k = math.sin(ang), math.cos(ang)
    return [(c[0] + (x - c[0]) * k - (y - c[1]) * s, c[1] + (x - c[0]) * s + (y - c[1]) * k) for x, y in pts]


def move(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def scale(pts, k, c=(512, 520)):
    return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in pts]


class Art:
    def __init__(self):
        self.img = Image.new("RGBA", (W, W), (0, 0, 0, 0))

    def fill(self, pts, top, bottom=None, shadow=0):
        """Polygon in 1024 space; a vertical gradient from top to bottom colour."""
        m = Image.new("L", (W, W), 0)
        ImageDraw.Draw(m).polygon(P(pts), fill=255)
        ys = [p[1] for p in pts]
        y0, y1 = min(ys) * SS, max(ys) * SS
        if shadow:
            sh = m.filter(ImageFilter.GaussianBlur(shadow * SS)).point(lambda v: int(v * 0.5))
            blank = Image.new("RGBA", (W, W), INK + (0,))
            blank.putalpha(sh)
            self.img.alpha_composite(blank, (0, int(shadow * SS * 0.6)))
        bottom = bottom or top
        layer = Image.new("RGBA", (W, W), top + (255,))
        if bottom != top:
            g = Image.linear_gradient("L").resize((W, max(2, int(y1 - y0)))).point(lambda v: v)
            col = Image.new("RGBA", (W, W), bottom + (255,))
            full = Image.new("L", (W, W), 0)
            full.paste(g, (0, int(y0)))
            full.paste(255, (0, int(y1)), Image.new("L", (W, W - int(y1)), 255)) if int(y1) < W else None
            layer = Image.composite(col, layer, full)
        layer.putalpha(m)
        self.img.alpha_composite(layer)

    def line(self, pts, colour, width):
        d = ImageDraw.Draw(self.img)
        q = P(pts)
        d.line(q, fill=colour + (255,), width=int(width * SS), joint="curve")
        r = width * SS / 2
        for x, y in (q[0], q[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=colour + (255,))

    def disc(self, cx, cy, r, colour, ring=None, rw=0):
        d = ImageDraw.Draw(self.img)
        if ring:
            rw = min(rw, r * 0.45)
            d.ellipse(((cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS), fill=ring + (255,))
            r -= rw
        d.ellipse(((cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS), fill=colour + (255,))

    def clip(self, r, cx=512, cy=512):
        m = Image.new("L", (W, W), 0)
        ImageDraw.Draw(m).ellipse(((cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS), fill=255)
        a = self.img.getchannel("A")
        from PIL import ImageChops
        self.img.putalpha(ImageChops.multiply(a, m))

    def result(self, size=512):
        return self.img.resize((size, size), Image.LANCZOS)


def shield_pts():
    top = bez((176, 214), (300, 196), (420, 168), (512, 176))
    top += bez((512, 176), (604, 168), (724, 196), (848, 214))[1:]
    right = bez((848, 214), (860, 470), (820, 640), (512, 900))[1:]
    left = bez((512, 900), (204, 640), (164, 470), (176, 214))[1:]
    return top + right + left


def diamond(cx, cy, r, tall=1.25):
    return [(cx, cy - r * tall), (cx + r, cy), (cx, cy + r * tall), (cx - r, cy)]


def frame(a, base, base_d, rim=GOLD, rim_d=GOLD_D):
    sh = shield_pts()
    a.fill(sh, rim, rim_d, shadow=14)
    a.fill(scale(sh, 0.93), base, base_d)
    a.line(scale(sh, 0.93) + [scale(sh, 0.93)[0]], rim_d, 3.5)
    a.line(scale(sh, 0.86) + [scale(sh, 0.86)[0]], rim, 2.0)
    for cx, cy in ((512, 150), (512, 905)):
        a.fill(diamond(cx, cy, 34), GOLD_L, GOLD_D, shadow=6)
        a.fill(diamond(cx, cy, 17), GOLD_D, GOLD)


def sword(a, cx, cy, ang, length=640):
    h = length / 2
    blade = [(-15, -h), (15, -h), (15, h - 30), (0, h + 18), (-15, h - 30)]
    blade = [(x, -y) for x, y in blade]
    a.fill(move(rot(blade, ang), cx, cy), STEEL_L, STEEL, shadow=5)
    fuller = [(-3, -h + 24), (3, -h + 24), (3, h - 70), (-3, h - 70)]
    a.fill(move(rot([(x, -y) for x, y in fuller], ang), cx, cy), STEEL_D)
    guard = [(-62, h - 68), (62, h - 68), (70, h - 52), (0, h - 38), (-70, h - 52)]
    guard = [(x, -y + 2 * 0) for x, y in guard]
    a.fill(move(rot([(x, y + 0) for x, y in guard], ang, (0, 0)), cx, cy), GOLD_L, GOLD_D, shadow=4)


def swords(a, cy=470, spread=0.62, length=620):
    for s in (-1, 1):
        ang = s * spread
        h = length / 2
        pts = lambda p: move(rot(p, ang), 512, cy)
        blade = [(-17, h - 40), (17, h - 40), (17, -h + 40), (0, -h), (-17, -h + 40)]
        a.fill(pts(blade), STEEL_L, STEEL_D, shadow=6)
        a.fill(pts([(-3, h - 60), (3, h - 60), (3, -h + 70), (-3, -h + 70)]), STEEL_D)
        a.fill(pts([(-62, h - 38), (62, h - 38), (70, h - 14), (0, h + 4), (-70, h - 14)]), GOLD_L, GOLD_D, shadow=3)
        a.fill(pts([(-9, h - 4), (9, h - 4), (9, h + 100), (-9, h + 100)]), (132, 84, 52), (88, 52, 32))
        for k in range(5):
            a.line(pts([(-9, h + 14 + k * 18), (9, h + 24 + k * 18)]), (60, 36, 24), 2.2)
        a.disc(*[sum(c) for c in zip(pts([(0, h + 112)])[0], (0, 0))], 16, GOLD, GOLD_D, 4)


def feather(a, base, ang, length, width, light, dark):
    leaf = bez((0, 0), (width, -length * 0.25), (width * 0.9, -length * 0.8), (0, -length))
    leaf += bez((0, -length), (-width * 0.9, -length * 0.8), (-width, -length * 0.25), (0, 0))[1:]
    a.fill(move(rot(leaf, ang), *base), light, dark, shadow=3)
    a.line(move(rot([(0, -length * 0.06), (0, -length * 0.92)], ang), *base), dark, 2.0)


def wing(a, side, cx=512, cy=560):
    rows = ((8, 215, 40), (7, 175, 36), (6, 140, 32))
    for r, (n, length, width) in enumerate(rows):
        for i in range(n):
            t = i / (n - 1)
            ang = side * (0.35 + t * 0.95 - r * 0.04)
            feather(a, (cx + side * (322 + r * 8), cy - 50 + r * 34 - t * 20), ang, length * (1 - t * 0.2), width, CREAM, CREAM_D if r else GOLD)
    for i in range(5):
        feather(a, (cx + side * 330, cy - 100 - i * 4), side * (0.1 + i * 0.18), 105 - i * 9, 22, (252, 246, 228), CREAM)


def leaf(a, x, y, ang, size, c1=(116, 170, 96), c2=(60, 112, 72)):
    p = bez((0, 0), (size * 0.5, -size * 0.2), (size * 0.5, -size * 0.8), (0, -size))
    p += bez((0, -size), (-size * 0.5, -size * 0.8), (-size * 0.5, -size * 0.2), (0, 0))[1:]
    a.fill(move(rot(p, ang), x, y), c1, c2)
    a.line(move(rot([(0, -size * 0.08), (0, -size * 0.85)], ang), x, y), c2, 1.6)


def vine(a, pts_ctrl, count, size=42, flip=1):
    path = bez(*pts_ctrl, n=count * 2)
    a.line(path, (70, 118, 78), 3.2)
    for i in range(1, len(path) - 1, 2):
        x, y = path[i]
        dx, dy = path[i + 1][0] - path[i - 1][0], path[i + 1][1] - path[i - 1][1]
        base = math.atan2(dy, dx) + math.pi / 2
        leaf(a, x, y, base + flip * 0.9 * (1 if (i // 2) % 2 else -1), size - (i // 2) * 1.4)


def star(a, cx, cy, r, points=8, inner=0.42, c1=GOLD_L, c2=GOLD_D):
    pts = []
    for i in range(points * 2):
        rr = r if i % 2 == 0 else r * inner
        ang = math.pi * i / points - math.pi / 2
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    a.fill(pts, c1, c2, shadow=3)
    a.disc(cx, cy, r * 0.28, c2, c1, 4)


def guild():
    a = Art()
    wing(a, -1)
    wing(a, 1)
    frame(a, (44, 112, 78), (22, 74, 52))
    vine(a, [(250, 330), (270, 480), (300, 640), (420, 800)], 12, 40)
    vine(a, [(774, 330), (754, 480), (724, 640), (604, 800)], 12, 40, -1)
    swords(a)
    star(a, 512, 330, 92)
    a.fill([(512, 700), (540, 740), (512, 800), (484, 740)], GOLD, GOLD_D)
    return a


def aster():
    a = Art()
    frame(a, (36, 76, 146), (20, 44, 96), CREAM, CREAM_D)
    for r, c in ((300, (70, 112, 190)), (230, (90, 134, 210))):
        a.line([(512 + r * math.cos(t / 20 * 2 * math.pi), 470 + r * 0.42 * math.sin(t / 20 * 2 * math.pi) + 150) for t in range(21)], c, 2.6)
    tiers = [(512, 800, 150), (512, 700, 122), (512, 600, 98), (512, 510, 76), (512, 430, 56)]
    top = 330
    bot = 770
    base_w = 170
    for i in range(6):
        y1 = bot - i * 76
        y0 = y1 - 70
        w0 = base_w * (1 - i * 0.13)
        a.fill([(512 - w0, y1), (512 + w0, y1), (512 + w0 * 0.88, y0), (512 - w0 * 0.88, y0)], CREAM, CREAM_D, shadow=3)
        a.fill([(512 - w0 * 1.06, y0 + 8), (512 + w0 * 1.06, y0 + 8), (512 + w0 * 1.0, y0 - 4), (512 - w0 * 1.0, y0 - 4)], GOLD_L, GOLD_D)
        a.fill([(512 - 9, y1 - 14), (512 + 9, y1 - 14), (512 + 9, y0 + 18), (512 - 9, y0 + 18)], (36, 76, 146))
    a.fill([(512 - 34, bot - 456), (512 + 34, bot - 456), (512, top - 40)], CREAM, CREAM_D)
    star(a, 512, 296, 58, 8, 0.4)
    for s in (-1, 1):
        for k in range(3):
            feather(a, (512 + s * 190, 600 - k * 10), s * (0.7 + k * 0.28), 190 - k * 25, 36, CREAM, CREAM_D)
    for cx, cy, r in ((338, 250, 13), (686, 250, 13), (300, 520, 10), (724, 520, 10)):
        star(a, cx, cy, r, 4, 0.3)
    return a


def anvil(a, cx, cy, k=1.0):
    body = [(-170, -50), (130, -50), (190, -20), (130, 0), (80, 8), (70, 70), (150, 90), (150, 130), (-150, 130), (-150, 90), (-70, 70), (-80, 8), (-150, -10)]
    body = [(cx + x * k, cy + y * k) for x, y in body]
    a.fill(body, (150, 160, 170), (62, 70, 82), shadow=8)
    a.fill([(cx - 170 * k, cy - 50 * k), (cx + 130 * k, cy - 50 * k), (cx + 150 * k, cy - 36 * k), (cx - 160 * k, cy - 34 * k)], STEEL_L, STEEL)


def flame(a, cx, cy, h, c1=(255, 214, 90), c2=(232, 92, 30)):
    p = bez((0, 0), (h * 0.45, -h * 0.2), (h * 0.3, -h * 0.65), (h * 0.05, -h))
    p += bez((h * 0.05, -h), (-h * 0.05, -h * 0.65), (-h * 0.4, -h * 0.4), (-h * 0.3, -h * 0.15))[1:]
    p += bez((-h * 0.3, -h * 0.15), (-h * 0.25, -h * 0.05), (-h * 0.1, 0), (0, 0))[1:]
    a.fill(move(p, cx, cy), c1, c2)


def blacksmith():
    a = Art()
    frame(a, (52, 56, 66), (30, 32, 40), STEEL, STEEL_D)
    a.fill([(512 - 190, 700), (512 - 190, 480)] + bez((322, 480), (322, 330), (702, 330), (702, 480))[1:] + [(702, 700)], (112, 70, 56), (66, 38, 32))
    for r in range(5):
        for c in range(4):
            x = 336 + c * 88 + (r % 2) * 44
            a.line([(x, 360 + r * 66), (x + 70, 360 + r * 66)], (44, 28, 26), 2.5)
    for fx, fh in ((512, 220), (440, 150), (584, 160)):
        flame(a, fx, 650, fh)
    flame(a, 512, 650, 120, (255, 244, 170), (255, 170, 60))
    anvil(a, 512, 640, 1.05)
    ang = 0.62
    handle = [(-12, 250), (12, 250), (12, -170), (-12, -170)]
    a.fill(move(rot(handle, ang), 560, 560), (140, 92, 56), (88, 56, 34), shadow=5)
    head = [(-82, -240), (82, -240), (82, -170), (-82, -170)]
    a.fill(move(rot(head, ang), 560, 560), STEEL_L, STEEL_D, shadow=5)
    return a


def tankard(a, cx, cy, k=1.0):
    body = [(cx + x * k, cy + y * k) for x, y in ((-110, -130), (110, -130), (96, 140), (-96, 140))]
    a.fill(body, (170, 112, 66), (112, 70, 40), shadow=8)
    for yy in (-70, 20, 100):
        a.fill([(cx + (-104 + (yy + 130) * 0.03) * k, cy + yy * k), (cx + (104 - (yy + 130) * 0.03) * k, cy + yy * k), (cx + 100 * k, cy + (yy + 18) * k), (cx - 100 * k, cy + (yy + 18) * k)], STEEL, STEEL_D)
    handle = bez((cx + 106 * k, cy - 80 * k), (cx + 210 * k, cy - 90 * k), (cx + 210 * k, cy + 90 * k), (cx + 96 * k, cy + 80 * k))
    a.line(handle, STEEL_D, 24 * k)
    a.line(handle, STEEL, 12 * k)
    foam = bez((cx - 120 * k, cy - 120 * k), (cx - 130 * k, cy - 230 * k), (cx + 130 * k, cy - 230 * k), (cx + 120 * k, cy - 120 * k))
    a.fill(foam + [(cx + 112 * k, cy - 126 * k), (cx - 112 * k, cy - 126 * k)], (255, 252, 240), (236, 226, 196), shadow=3)


def wheat(a, x, y, ang, h=300):
    a.line(move(rot([(0, 0), (0, -h)], ang), x, y), (176, 140, 60), 4)
    for i in range(7):
        for s in (-1, 1):
            leaf(a, *move(rot([(0, -h * 0.5 - i * h * 0.07)], ang), x, y)[0], ang + s * 0.7, 54 - i * 3, (236, 202, 96), (176, 134, 50))


def tavern():
    a = Art()
    a.disc(512, 512, 400, (140, 90, 52), STEEL, 0)
    a.disc(512, 512, 390, (150, 96, 56), (96, 60, 34), 20)
    for i in range(-6, 7):
        a.line([(512 + i * 60, 140), (512 + i * 60, 884)], (112, 70, 40), 2.4)
    d = ImageDraw.Draw(a.img)
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse((122 * SS, 122 * SS, 902 * SS, 902 * SS), outline=255, width=0)
    for ang in (45, 135, 225, 315):
        c = (512 + 372 * math.cos(math.radians(ang)), 512 + 372 * math.sin(math.radians(ang)))
        a.fill(rot([(-34, -26), (34, -26), (34, 26), (-34, 26)], math.radians(ang + 90), (0, 0)) and move(rot([(-34, -26), (34, -26), (34, 26), (-34, 26)], math.radians(ang + 90)), *c), STEEL, STEEL_D, shadow=3)
    wheat(a, 268, 700, -0.25)
    wheat(a, 756, 700, 0.25)
    for s in (-1, 1):
        a.line([(512 + s * 40, 300), (512 + s * 120, 230)], GOLD_D, 10)
        a.disc(512 + s * 140, 220, 28, GOLD, GOLD_D, 8)
    tankard(a, 512, 610, 1.05)
    a.clip(402)
    return a


def fairy_wing(a, side, cx=512, cy=520):
    up = bez((0, 0), (side * 150, -260), (side * 330, -330), (side * 380, -150))
    up += bez((side * 380, -150), (side * 360, -40), (side * 180, 10), (0, 0))[1:]
    a.fill(move(up, cx, cy - 40), (206, 238, 214), (124, 196, 164), shadow=4)
    low = bez((0, 0), (side * 120, 60), (side * 260, 170), (side * 190, 270))
    low += bez((side * 190, 270), (side * 100, 270), (side * 30, 150), (0, 0))[1:]
    a.fill(move(low, cx, cy - 10), (216, 244, 222), (138, 206, 176), shadow=4)
    for i in range(4):
        a.line(move([(0, 0)] + bez((0, 0), (side * 100, -150 - i * 22), (side * 220, -190), (side * (300 - i * 20), -140 + i * 20))[1:], cx, cy - 40), (84, 150, 124), 2.2)


def sylvareth():
    a = Art()
    a.disc(512, 512, 410, (38, 98, 72), GOLD, 22)
    a.disc(512, 512, 372, (30, 86, 62), GOLD_D, 6)
    ring = [(512 + 344 * math.cos(t / 60 * 6.2832), 512 + 344 * math.sin(t / 60 * 6.2832)) for t in range(61)]
    a.line(ring, GOLD_L, 2.5)
    fairy_wing(a, -1)
    fairy_wing(a, 1)
    a.fill([(512, 330), (540, 560), (512, 640), (484, 560)], GOLD_L, GOLD_D, shadow=3)
    star(a, 512, 330, 36, 4, 0.3)
    for s in (-1, 1):
        vine(a, [(512 + s * 120, 800), (512 + s * 250, 790), (512 + s * 310, 680), (512 + s * 330, 560)], 9, 40, s)
    for cx, cy in ((330, 300), (700, 300), (260, 440), (770, 440)):
        star(a, cx, cy, 15, 4, 0.28)
    return a


def harbour():
    a = Art()
    a.disc(512, 512, 410, (22, 104, 116), CREAM, 24)
    a.disc(512, 512, 372, (18, 88, 102), (140, 90, 52), 12)
    for i in range(8):
        ang = i * math.pi / 4
        a.fill(rot([(0, -392), (26, -330), (0, -300), (-26, -330)], ang, (0, 0)) and move(rot([(0, -392), (26, -330), (0, -300), (-26, -330)], ang), 512, 512), GOLD_L, GOLD_D)
    wave = [(180 + i * 16, 760 + math.sin(i * 0.55) * 24) for i in range(46)]
    a.fill(wave + [(900, 960), (180, 960)], (84, 168, 178), (30, 112, 130))
    a.line(wave, (222, 244, 240), 5)
    a.disc(512, 500, 190, (150, 96, 56), (92, 58, 34), 34)
    a.disc(512, 500, 70, (150, 96, 56), GOLD, 14)
    for i in range(8):
        ang = i * math.pi / 4
        a.line(move(rot([(0, -70), (0, -238)], ang), 512, 500), (112, 70, 40), 24)
        a.disc(512 + 238 * math.sin(ang), 500 - 238 * math.cos(ang), 20, GOLD, GOLD_D, 5)
    a.line([(512, 560), (512, 800)], STEEL_D, 26)
    a.line([(440, 640), (584, 640)], STEEL_D, 22)
    a.line(bez((396, 740), (420, 840), (604, 840), (628, 740)), STEEL_D, 26)
    a.disc(512, 800, 20, STEEL, STEEL_D, 6)
    a.clip(404)
    return a


def provisions():
    a = Art()
    a.disc(512, 512, 410, (118, 148, 84), CREAM, 22)
    a.disc(512, 512, 372, (104, 134, 74), (176, 140, 60), 8)
    pack = [(380, 360), (644, 360), (690, 760), (334, 760)]
    a.fill(pack, (176, 112, 62), (120, 70, 40), shadow=8)
    a.fill(bez((400, 360), (410, 240), (614, 240), (624, 360)) + [(400, 360)], (200, 140, 80), (150, 96, 54), shadow=4)
    a.fill([(400, 520), (624, 520), (630, 640), (394, 640)], (150, 92, 52), (110, 66, 38))
    for x in (452, 572):
        a.fill([(x - 12, 500), (x + 12, 500), (x + 12, 660), (x - 12, 660)], STEEL, STEEL_D)
    wheat(a, 280, 720, -0.45, 330)
    wheat(a, 744, 720, 0.45, 330)
    return a


SETS = {"guild": guild, "aster": aster, "blacksmith": blacksmith, "tavern": tavern, "sylvareth": sylvareth, "harbour": harbour, "provisions": provisions}

if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "emblems")
    os.makedirs(out, exist_ok=True)
    names = sys.argv[1:] or list(SETS)
    sheet = Image.new("RGBA", (512 * 4, 512 * 2), (236, 226, 200, 255))
    for i, n in enumerate(names):
        im = SETS[n]().result()
        im.save(os.path.join(out, n + ".png"))
        sheet.alpha_composite(im, ((i % 4) * 512, (i // 4) * 512))
    sheet.convert("RGB").resize((1400, 700), Image.LANCZOS).save(os.path.join(out, "sheet.png"))
    print("ok", names)
