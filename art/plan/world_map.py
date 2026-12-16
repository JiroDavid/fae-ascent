import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
FONT = "/mnt/c/Windows/Fonts/segoeui.ttf"
BOLD = "/mnt/c/Windows/Fonts/segoeuib.ttf"
SEA_SPEED = 55


def coast(cx, cz, rx, rz, seed, jag=0.14, n=96, bays=()):
    rng = random.Random(seed)
    waves = [(k, rng.random() * math.tau, jag / (k ** 0.6)) for k in (2, 3, 5, 9, 17)]
    pts = []
    for i in range(n):
        a = i / n * math.tau
        r = 1 + sum(amp * math.sin(k * a + ph) * 0.6 for k, ph, amp in waves)
        for ba, width, depth in bays:
            d = math.atan2(math.sin(a - ba), math.cos(a - ba))
            r -= depth * math.exp(-((d / width) ** 2))
        pts.append((cx + math.cos(a) * rx * r, cz + math.sin(a) * rz * r))
    return pts


ASTER = [(-1190, -260), (-900, -560), (-300, -650), (300, -600), (900, -520), (1340, -300),
         (1450, 100), (1380, 480), (900, 600), (100, 590), (-500, 640), (-1000, 560),
         (-1200, 250)]
ASTER_DOCK = (-1330, 430)
EAST_LANDING = (1500, 150)

ISLANDS = {
    "Elderwood": dict(
        centre=(-4690, 0), size=(1250, 1100), seed=11, fill=(40, 120, 78), rim=(120, 255, 190),
        races="Zephyrin, Felyn, Melodin",
        zones=[
            ("Elder Tree (landmark, flight perch)", -150, -120, 260, (90, 220, 140)),
            ("Spawn village + quest masters", 420, -180, 200, (240, 220, 150)),
            ("Vendors: potions, herbs, tea", 300, 180, 160, (240, 180, 120)),
            ("Meadow combat 1-4", -100, 520, 260, (220, 110, 100)),
            ("Deep wood combat 4-8", -650, 150, 300, (200, 80, 80)),
            ("Root hollow dungeon 8-10", -620, -480, 200, (150, 70, 120)),
        ],
        dock=(1180, 0)),
    "Forge Mountains": dict(
        centre=(2060, -3900), size=(1150, 1150), seed=23, fill=(78, 52, 48), rim=(255, 120, 40),
        races="Cindren, Terran, Forgekin",
        zones=[
            ("Caldera (landmark, flight perch)", 100, -250, 300, (255, 90, 30)),
            ("Forge town spawn + quest masters", -250, 420, 220, (240, 220, 150)),
            ("Vendors: weapons, armour", 150, 480, 160, (240, 180, 120)),
            ("Ash fields combat 1-4", -600, -50, 260, (220, 110, 100)),
            ("Magma river combat 4-8", 550, 50, 280, (200, 80, 80)),
            ("Deep mine dungeon 8-10", -350, -600, 200, (150, 70, 120)),
        ],
        dock=(-160, 1140)),
    "Moonmere": dict(
        centre=(2060, 3900), size=(1200, 1050), seed=37, fill=(52, 56, 110), rim=(150, 190, 255),
        races="Undra, Noxling, Umbral",
        zones=[
            ("Moon lake (landmark)", 0, 0, 330, (110, 190, 255)),
            ("Stilt town spawn + quest masters", -480, -380, 210, (240, 220, 150)),
            ("Vendors: magic, scrolls, finds", -180, -520, 150, (240, 180, 120)),
            ("Glow marsh combat 1-4", -620, 250, 250, (220, 110, 100)),
            ("Sunken ruins combat 4-8", 520, 260, 280, (200, 80, 80)),
            ("Crystal cave dungeon 8-10", 450, -430, 220, (170, 90, 240)),
        ],
        dock=(-150, -1040)),
}


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


class Canvas:
    def __init__(self, x0, z0, x1, z1, px):
        self.x0, self.z0, self.px = x0, z0, px
        self.img = Image.new("RGB", (int((x1 - x0) / px), int((z1 - z0) / px)), (14, 34, 58))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def p(self, x, z):
        return ((x - self.x0) / self.px, (z - self.z0) / self.px)

    def poly(self, pts, fill, outline=None, width=1):
        q = [self.p(*v) for v in pts]
        self.d.polygon(q, fill=fill)
        if outline:
            self.d.line(q + q[:1], fill=outline, width=width, joint="curve")

    def circle(self, x, z, r, fill=None, outline=None, width=2):
        cx, cy = self.p(x, z)
        rr = r / self.px
        self.d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=fill, outline=outline, width=width)

    def text(self, x, z, s, size=20, fill=(255, 255, 255), bold=False, anchor="mm"):
        self.d.text(self.p(x, z), s, font=font(size, bold), fill=fill, anchor=anchor,
                    stroke_width=3, stroke_fill=(8, 14, 26))

    def lane(self, pts, fill=(170, 220, 255, 200)):
        for a, b in zip(pts, pts[1:]):
            length = math.dist(a, b)
            for i in range(int(length // 160)):
                t0, t1 = i * 160 / length, (i * 160 + 90) / length
                self.d.line([self.p(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                             self.p(a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)],
                            fill=fill, width=3)


def island_parts(name):
    i = ISLANDS[name]
    cx, cz = i["centre"]
    rx, rz = i["size"]
    outline = coast(cx, cz, rx, rz, i["seed"])
    dock = (cx + i["dock"][0], cz + i["dock"][1])
    return i, outline, dock


def draw_island(c, name, detail):
    i, outline, dock = island_parts(name)
    cx, cz = i["centre"]
    shallow = coast(cx, cz, i["size"][0] * 1.14, i["size"][1] * 1.14, i["seed"])
    c.poly(shallow, i["rim"] + (45,))
    c.poly(outline, i["fill"], i["rim"], 4 if detail else 3)
    for n, (label, dx, dz, r, col) in enumerate(i["zones"], 1):
        c.circle(cx + dx, cz + dz, r, fill=col + (105,), outline=col + (255,))
        c.text(cx + dx, cz + dz, label if detail else str(n), size=22 if detail else 18, bold=True)
    c.circle(*dock, 70, fill=(255, 255, 255), outline=(20, 20, 20))
    c.text(dock[0], dock[1] + 130, "Dock + fast travel", size=20 if detail else 16)


def world():
    c = Canvas(-6500, -5900, 5500, 5600, 8)
    east_dock = EAST_LANDING
    routes = {
        "Elderwood": [ASTER_DOCK, island_parts("Elderwood")[2]],
        "Forge Mountains": [east_dock, island_parts("Forge Mountains")[2]],
        "Moonmere": [east_dock, island_parts("Moonmere")[2]],
    }
    times = {}
    for name, pts in routes.items():
        c.lane(pts)
        length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
        times[name] = (round(length), round(length / SEA_SPEED))
    for name in ISLANDS:
        draw_island(c, name, False)
        i = ISLANDS[name]
        cx, cz = i["centre"]
        top = cz - i["size"][1] - 330
        c.text(cx, top, name, size=38, bold=True, fill=i["rim"])
        c.text(cx, top + 270, f"{i['races']}  |  {times[name][1]} s by boat", size=21)
    c.poly(ASTER, (128, 128, 140), (255, 225, 140), 5)
    c.text(100, -40, "ASTER", size=44, bold=True, fill=(255, 225, 140))
    c.text(100, 260, "built: main world city", size=20)
    c.circle(-1640, 329, 80, fill=(255, 240, 180))
    c.circle(*ASTER_DOCK, 80, fill=(255, 255, 255), outline=(20, 20, 20))
    c.text(-2150, 700, "Harbour (built)", size=20)
    c.circle(*east_dock, 80, fill=(255, 190, 90), outline=(20, 20, 20))
    c.text(2250, 150, "East landing (new)", size=20)
    for x, z, label in [(-2300, -2900, "future sea finds"), (-2300, 2900, "future sea finds"),
                        (4600, 0, "room for a later region")]:
        c.circle(x, z, 420, outline=(170, 220, 255, 120))
        c.text(x, z, label, size=18, fill=(180, 210, 235))
    c.text(-6300, -5650, "Fae Ascent world map, draft 1", size=34, bold=True, anchor="lm")
    c.text(-6300, -5350, "North is up. Boat speed assumed "
           f"{SEA_SPEED} studs/s.", size=20, anchor="lm")
    c.d.line([c.p(-6300, 5300), c.p(-4300, 5300)], fill=(255, 255, 255), width=5)
    c.text(-5300, 5150, "2,000 studs", size=20)
    c.img.save(HERE / "world_map.png")
    return times


def detail(name):
    i = ISLANDS[name]
    cx, cz = i["centre"]
    rx, rz = i["size"]
    c = Canvas(cx - rx * 1.45, cz - rz * 1.45, cx + rx * 1.45, cz + rz * 1.45, 2.4)
    draw_island(c, name, True)
    c.text(cx, cz - rz * 1.34, f"{name}: {i['races']}", size=36, bold=True, fill=i["rim"])
    c.img.save(HERE / f"island_{name.split()[0].lower()}.png")


if __name__ == "__main__":
    times = world()
    for n in ISLANDS:
        detail(n)
    (HERE / "world_map.json").write_text(json.dumps(
        {n: dict(centre=i["centre"], size=i["size"], dock=island_parts(n)[2]) for n, i in ISLANDS.items()},
        indent=1))
    print(times)
