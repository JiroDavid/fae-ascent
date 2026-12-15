"""Crosshair pieces, drawn at 8x and shrunk so every edge is clean. Writes art/emblems/xh_*.png (256px)."""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

SS, N = 8, 256
W = N * SS
WHITE = (255, 255, 255)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "emblems")


def canvas():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def stroke(img, pts, width, closed=False):
    d = ImageDraw.Draw(img)
    q = [(x * SS, y * SS) for x, y in pts]
    if closed:
        q = q + [q[0]]
    d.line(q, fill=WHITE + (255,), width=int(width * SS), joint="curve")
    r = width * SS / 2
    for x, y in q if not closed else q[:-1]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE + (255,))


def finish(img, name):
    shadow = Image.new("RGBA", (W, W), (10, 14, 20, 0))
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(1.6 * SS)).point(lambda v: min(255, int(v * 0.9)))
    shadow.putalpha(a)
    shadow.alpha_composite(img)
    shadow.resize((N, N), Image.LANCZOS).save(os.path.join(out, name))


c = N / 2

core = canvas()
d = ImageDraw.Draw(core)
d.ellipse(((c - 7) * SS, (c - 7) * SS, (c + 7) * SS, (c + 7) * SS), fill=WHITE + (255,))
r = 25
stroke(core, [(c + r * math.cos(t / 90 * 2 * math.pi), c + r * math.sin(t / 90 * 2 * math.pi)) for t in range(90)], 2.4, True)
finish(core, "xh_core.png")

dia = canvas()
R = 66
corners = [(c, c - R), (c + R, c), (c, c + R), (c - R, c)]
for i in range(4):
    a, b = corners[i], corners[(i + 1) % 4]
    ux, uy = (b[0] - a[0]) / (2 * R * 0.7071), (b[1] - a[1]) / (2 * R * 0.7071)
    gap = 20
    stroke(dia, [(a[0] + ux * gap, a[1] + uy * gap), (b[0] - ux * gap, b[1] - uy * gap)], 2.4)
    for p, s in ((a, 1), (b, -1)):
        pass
for i, p in enumerate(corners):
    prev, nxt = corners[i - 1], corners[(i + 1) % 4]
    for q in (prev, nxt):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        stroke(dia, [p, (p[0] + (q[0] - p[0]) / L * 11, p[1] + (q[1] - p[1]) / L * 11)], 3.6)
finish(dia, "xh_diamond.png")

chev = canvas()
stroke(chev, [(c - 12, c - 98 + 11), (c, c - 98), (c + 12, c - 98 + 11)], 3.4)
finish(chev, "xh_chevron.png")
print("ok")
