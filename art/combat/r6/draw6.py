"""Small pictures of six block bodies without Blender: boxes with a depth buffer. Needs numpy and Pillow."""
import numpy as np
from math import radians, sin, cos, tan
from PIL import Image, ImageDraw

CORNERS = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
FACES = [((0, 1, 3, 2), (-1, 0, 0)), ((4, 6, 7, 5), (1, 0, 0)), ((0, 4, 5, 1), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)),
         ((0, 2, 6, 4), (0, 0, -1)), ((1, 5, 7, 3), (0, 0, 1))]
COLOURS = {"Torso": (92, 98, 120), "Head": (240, 205, 80), "RA": (240, 120, 90), "LA": (90, 160, 240), "RL": (196, 84, 60),
           "LL": (60, 110, 190)}
STEEL, GOLD, DARK, FACE = (225, 228, 236), (214, 160, 66), (70, 60, 60), (30, 30, 36)
SHIELD = [((.5, 3.4, 2.3), (-.4, .08, 0), (150, 120, 80)), ((.3, .9, .9), (-.75, .08, 0), GOLD)]
WEAPONS = {
    "sword": [((.1, .42, 3.3), (0, 0, -2.6), STEEL), ((.34, 1.1, .2), (0, 0, -.85), DARK), ((.24, .24, 1.3), (0, 0, 0), DARK),
              ((.36, .36, .3), (0, 0, .8), DARK)],
    "greatsword": [((.26, 1.0, 4.9), (0, 0, -3.45), STEEL), ((.42, 2.2, .36), (0, 0, -.85), GOLD),
                   ((.3, .3, 1.9), (0, 0, .2), DARK), ((.46, .46, .4), (0, 0, 1.4), GOLD)],
    "hammer": [((1.1, 2.7, 1.3), (0, 0, -3.7), STEEL), ((.26, .26, 5.2), (0, 0, -1.1), DARK), ((.4, .4, .3), (0, 0, 1.5), GOLD)],
    "daggers": [((.12, .42, 1.7), (0, 0, -1.3), STEEL), ((.26, .7, .16), (0, 0, -.42), GOLD), ((.2, .2, .9), (0, 0, .05), DARK),
                ((.26, .26, .2), (0, 0, .6), GOLD)],
    "claws": [((1.0, .2, 1.8), (0, .2, -1.35), STEEL), ((1.2, .5, .9), (0, .24, -.12), GOLD)],
    "rapier": [((.16, .16, 4.4), (0, 0, -2.8), STEEL), ((1.1, 1.1, .3), (0, .1, -.6), GOLD), ((.26, .26, .92), (0, 0, .07), DARK)],
    "scythe": [((.26, .3, 6.7), (0, .3, -1.16), DARK), ((.2, 3.4, .8), (0, -1.4, -4.2), STEEL), ((.4, .5, .5), (0, .3, -4.2), GOLD)],
    "staff": [((.32, .32, 6.6), (0, 0, -1.0), DARK), ((1.2, 1.1, 1.1), (0, -.1, -4.5), STEEL), ((.5, .5, .4), (0, 0, 2.2), GOLD)],
    "sword_shield": [((.2, .6, 3.6), (0, 0, -2.5), STEEL), ((.4, 1.4, .3), (0, 0, -.7), GOLD), ((.3, .3, 1.2), (0, 0, 0), DARK)],
}
# the newer types, drawn like the model each borrows until it has its own (docs/combat/WEAPON_TYPES.md)
for new, old in (("katana", "sword"), ("light_greatsword", "greatsword"), ("dual_blades", "sword"), ("spear", "staff"),
                 ("umbrella", "staff")):
    WEAPONS[new] = WEAPONS[old]
WEAPONS["fan"] = [((.1, 1.6, 1.6), (0, 0, -2.0), GOLD), ((.2, .2, 1.2), (0, 0, -.5), DARK)]
# what is in the left fist, where that is not the same as in the right one
LEFTS = {"lute": [((.66, 1.8, 2.6), (0, 0, -2.7), (190, 120, 70)), ((.24, .34, 3.4), (0, 0, .2), DARK), ((.4, .7, .7), (0, 0, 1.8), GOLD)],
         "sword_shield": SHIELD}
LEFTS["fan"] = WEAPONS["fan"]
# parts["open"] (flow6): only then are the umbrella and the fan drawn open or shut
STATES = {
    ("umbrella", True): [((.26, .26, 6.0), (0, 0, -1.9), DARK), ((3.6, 3.6, .25), (0, 0, -3.6), (190, 70, 70)),
                         ((1.6, 1.6, .25), (0, 0, -3.95), (190, 70, 70))],
    ("umbrella", False): [((.26, .26, 6.0), (0, 0, -1.9), DARK), ((.65, .65, 3.6), (0, 0, -3.0), (190, 70, 70))],
    ("fan", True): [((.1, 2.8, 1.7), (0, 0, -2.0), GOLD), ((.2, .2, 1.4), (0, 0, -.5), DARK)],
    ("fan", False): [((.24, .4, 2.5), (0, 0, -1.6), GOLD), ((.2, .2, 1.0), (0, 0, -.3), DARK)],
}
# degrees round the body from straight ahead of it (180 is behind), degrees up, studs away
VIEWS = {"game": (155, 14, 15), "back": (180, 12, 15), "side": (90, 4, 15), "left": (-90, 4, 15), "front": (28, 10, 15), "top": (180, 80, 17),
         "threeq": (50, 12, 15)}


def frame(cf):
    return np.array([cf.x, cf.y, cf.z]).T, np.array(cf.p)


class Shot:
    def __init__(self, px, view, look=(0, -.6, 0), fov=30, bg=(150, 158, 172)):
        self.n = px * 2
        a, e, d = VIEWS[view]
        a, e = radians(a), radians(e)
        back = np.array([sin(a) * cos(e), sin(e), -cos(a) * cos(e)])
        self.eye = np.array(look) + back * d
        right = np.cross([0, 1, 0], back)
        right /= np.linalg.norm(right)
        self.axes = np.array([right, np.cross(back, right), back])
        self.f = self.n / 2 / tan(radians(fov / 2))
        self.im = np.empty((self.n, self.n, 3))
        self.im[:] = bg
        self.z = np.full((self.n, self.n), 1e9)
        self.sun = np.array([.35, .85, .4])
        self.sun /= np.linalg.norm(self.sun)

    def project(self, p):
        q = (p - self.eye) @ self.axes.T
        z = -q[:, 2]
        return np.stack([self.n / 2 + q[:, 0] / z * self.f, self.n / 2 - q[:, 1] / z * self.f, z], 1)

    def quad(self, corners, colour):
        p = self.project(corners)
        if (p[:, 2] < .2).any():
            return
        for tri in ((0, 1, 2), (0, 2, 3)):
            a, b, c = p[list(tri)]
            lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)[:2]).astype(int), 0)
            hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)[:2]).astype(int) + 1, self.n)
            if (hi <= lo).any():
                continue
            xs, ys = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
            area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(area) < 1e-6:
                continue
            u = ((b[0] - xs) * (c[1] - ys) - (b[1] - ys) * (c[0] - xs)) / area
            v = ((c[0] - xs) * (a[1] - ys) - (c[1] - ys) * (a[0] - xs)) / area
            w = 1 - u - v
            z = 1 / (u / a[2] + v / b[2] + w / c[2])
            win = (slice(lo[1], hi[1]), slice(lo[0], hi[0]))
            on = (u >= 0) & (v >= 0) & (w >= 0) & (z < self.z[win])
            self.z[win][on] = z[on]
            self.im[win][on] = colour

    def box(self, cf, size, colour):
        rot, at = frame(cf)
        pts = (CORNERS * np.array(size)) @ rot.T + at
        for idx, normal in FACES:
            n = rot @ np.array(normal)
            mid = at + rot @ (np.array(normal) * np.array(size) / 2)
            if n @ (self.eye - mid) <= 0:
                continue
            light = .5 + .5 * max(0, n @ self.sun) + .1 * n[1]
            self.quad(pts[list(idx)], np.clip(np.array(colour) * light, 0, 255))

    def floor(self, shift=0.0):
        for i in range(-7, 7):
            for j in range(-7, 7):
                z = j * 2 + shift % 4
                c = 128 if (i + j) % 2 else 118
                self.quad(np.array([(i * 2, -3, z), (i * 2 + 2, -3, z), (i * 2 + 2, -3, z + 2), (i * 2, -3, z + 2)]), (c, c, c + 6))

    def body(self, parts, weapon, black=False):
        import body6 as B
        from rigmath import move
        for name in B.PARTS:
            self.box(parts[name], B.SIZES[name], (20, 20, 24) if black else COLOURS[name])
        self.box(parts["Head"] * move(0, .1, -.56), (.8, .3, .12), FACE)
        self.box(parts["Torso"] * move(0, .3, -.5), (.5, .5, .06), (150, 150, 170))
        for hand in ("RW", "LW"):
            if hand == "RW" and weapon in WEAPONS or hand == "LW" and (weapon in LEFTS or weapon in ("daggers", "claws", "dual_blades")):
                pieces = WEAPONS[weapon] if hand == "RW" else LEFTS.get(weapon) or WEAPONS[weapon]
                pieces = STATES.get((weapon, parts.get("open")), pieces)
                for s, at, col in pieces:
                    self.box(parts[hand] * move(*at), s, (20, 20, 24) if black else col)

    def done(self, label="", mark=False):
        im = Image.fromarray(self.im.astype(np.uint8)).resize((self.n // 2, self.n // 2), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.text((5, 3), label, fill=(20, 20, 24))
        if mark:
            d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(255, 140, 20), width=3)
        return im


def sheet(cells, cols, path):
    w, h = cells[0].size
    rows = (len(cells) + cols - 1) // cols
    out = Image.new("RGB", (w * cols, h * rows), (60, 60, 66))
    for i, im in enumerate(cells):
        out.paste(im, (i % cols * w, i // cols * h))
    out.save(path, quality=88)
