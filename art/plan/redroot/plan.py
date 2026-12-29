"""Plan of the infected zone and the boss court, drawn over the straight top view of Elderwood's south coast."""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
S = 2
MID, STUDS = (-4900.0, 930.0), 2 * 855 * math.tan(math.radians(35)) / 764
src = Image.open(sys.argv[1]).convert("RGB")
W, H = src.size
base = src.resize((W * S, H * S), Image.LANCZOS).convert("RGBA")
font = lambda n: ImageFont.truetype(sys.argv[2], n)


def at(x, z):
    return ((x - MID[0]) / STUDS * S + W * S / 2, (z - MID[1]) / STUDS * S + H * S / 2)


def blob(x, z, rx, rz, seed, rough=0.10):
    rnd = random.Random(seed)
    waves = [(rnd.uniform(0, 6.28), rnd.uniform(0.3, 1) * rough / k, k) for k in range(2, 8)]
    out = []
    for i in range(160):
        a = i / 160 * math.tau
        r = 1 + sum(m * math.sin(k * a + p) for p, m, k in waves)
        out.append(at(x + math.cos(a) * rx * r, z + math.sin(a) * rz * r))
    return out


CORE = (-5105, 1062)
for shape, colour in (
    (blob(-5075, 1040, 262, 152, 3), (196, 150, 84, 70)),
    (blob(-5095, 1052, 192, 116, 5), (150, 46, 40, 105)),
    (blob(*CORE, 104, 74, 8), (104, 12, 22, 190)),
):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon(shape, fill=colour, outline=colour[:3] + (255,))
    base = Image.alpha_composite(base, layer.filter(ImageFilter.GaussianBlur(1.5)))
d = ImageDraw.Draw(base)
rnd = random.Random(4)
for k in range(26):
    a, r = k / 26 * math.tau, 80
    x, z = CORE[0] + math.cos(a) * 70, CORE[1] + math.sin(a) * 52
    line = [at(x, z)]
    for _ in range(rnd.randint(6, 11)):
        a += rnd.uniform(-0.35, 0.35)
        x, z = x + math.cos(a) * 15, z + math.sin(a) * 11
        line.append(at(x, z))
    d.line(line, fill=(140, 18, 26, 230), width=4, joint="curve")

path = [(-4822, 872), (-4880, 930), (-4945, 985), (-5010, 1030), (-5060, 1052), CORE]
d.line([at(*p) for p in path], fill=(255, 240, 205, 255), width=6, joint="curve")
path = [CORE, (-5060, 1105), (-5000, 1140), (-4965, 1150)]
d.line([at(*p) for p in path], fill=(255, 240, 205, 255), width=6, joint="curve")

marks = [
    (1, -4822, 872, "Boar Woods, as today"),
    (2, -4915, 958, "First red veins on the trunks"),
    (3, -5005, 1026, "Robbers' camp, swallowed"),
    (4, -5215, 1035, "Rib arches, boar nests"),
    (5, *CORE, "The Heart, grown round a sword"),
    (6, -4962, 1152, "Warden's Court, the boss"),
]
for n, x, z, _ in marks:
    px, pz = at(x, z)
    d.ellipse((px - 24, pz - 24, px + 24, pz + 24), fill=(24, 20, 24, 255), outline=(255, 240, 205, 255), width=4)
    d.text((px, pz), str(n), font=font(30), fill=(255, 255, 255), anchor="mm")
box = (690, 1190, W * S - 20, H * S - 20)
d.rounded_rectangle(box, 18, fill=(24, 20, 24, 235))
for i, (n, _, _, text) in enumerate(marks):
    d.text((box[0] + 26, box[1] + 22 + i * 46), f"{n}   {text}", font=font(28), fill=(255, 244, 225))
px, pz = 40, H * S - 40
d.line((px, pz, px + 100 / STUDS * S, pz), fill=(255, 255, 255), width=6)
d.text((px, pz - 40), "100 studs", font=font(26), fill=(255, 255, 255))
base.convert("RGB").save(os.path.join(HERE, "redroot_plan.jpg"), quality=90)
