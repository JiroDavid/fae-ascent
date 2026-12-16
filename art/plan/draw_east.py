"""East side overhaul draft layout v2, drawn with north at the BOTTOM to match Jiro's reference picture.
python3 draw_east.py -> east_layout.png and east_layout.json (proposed footprints, Blender x,y)."""
import json
import math
import os
import random

import draw_plan as D
from PIL import Image, ImageDraw

D.S = 1.5
D.X0, D.X1, D.Y0, D.Y1 = 150, 1060, -430, 440
D.MAP_W, D.MAP_H = int((D.X1 - D.X0) * D.S), int((D.Y1 - D.Y0) * D.S)
D.W, D.H = D.MAP_W + 2 * D.PAD, D.MAP_H + 2 * D.PAD + 110 + 330
_plots = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plots.json")))["plots"]
D.BUILDINGS = [(q["id"], q["tier"], q["name"], q["centre"][0], q["centre"][1], q["w"], q["d"], q["yaw_deg"]) for q in _plots if q["centre"][0] > 150]
HERE = os.path.dirname(os.path.abspath(__file__))
D.HERE = HERE
_rr = ImageDraw.ImageDraw.rounded_rectangle


def _rr_sorted(self, xy, *a, **k):
    (x0, y0), (x1, y1) = xy
    return _rr(self, [(min(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1))], *a, **k)


ImageDraw.ImageDraw.rounded_rectangle = _rr_sorted
_P = D.P
D.P = lambda x, y: (D.PAD + (x - D.X0) * D.S, D.PAD + 110 + (D.Y1 - y) * D.S)  # north at the bottom

MAGIC = (225, -50, 470, 130)      # x0, y0, x1, y1
SWORD = (690, -140, 925, 60)
ACAD = [("MAGIC ACADEMY", "magic", MAGIC), ("SWORD ACADEMY", "sword", SWORD)]
NEWLANES = [  # (name, width, points)
    
    
    ("Sword Yard Lane", 10, [(670, -150), (670, 70), (930, 70)]),
    ("Spine Lane", 10, [(420, 205), (520, 205), (640, 170), (700, 120)]),
]
COL = {"magic": (64, 150, 150), "sword": (226, 128, 48), "red": (190, 70, 60), "brown": (126, 94, 66)}


def rect_of(cx, cy, w, d, ang):
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    return [(cx + c * x - s * y, cy + s * x + c * y) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def seg(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def blocked(poly, placed, margin=16):
    pts = poly + [((poly[i][0] + poly[(i + 1) % 4][0]) / 2, (poly[i][1] + poly[(i + 1) % 4][1]) / 2) for i in range(4)]
    for p in pts:
        if D.pad_of(p) != "MAIN":
            return True
        for b in D.BUILDINGS:
            if b[5] and (D.inpoly(p, D.rect(b)) or min(seg(p, D.rect(b)[k], D.rect(b)[(k + 1) % 4]) for k in range(4)) < margin):
                return True
        for n, w, ln in D.STREETS + NEWLANES:
            if any(seg(p, ln[k], ln[k + 1]) < w / 2 + 1 for k in range(len(ln) - 1)):
                return True
        for lab, (cx, cy), rx, ry, key in D.OPEN:
            if abs(p[0] - cx) < rx + 2 and abs(p[1] - cy) < ry + 2:
                return True
        for lab, kind, (x0, y0, x1, y1) in ACAD:
            if x0 - 6 < p[0] < x1 + 6 and y0 - 6 < p[1] < y1 + 6:
                return True
        for q in placed:
            if D.inpoly(p, q["poly"]):
                return True
    return False


def kind_for(x, y, rnd):
    dm = math.hypot((x - (MAGIC[0] + MAGIC[2]) / 2), (y - (MAGIC[1] + MAGIC[3]) / 2))
    ds = math.hypot((x - (SWORD[0] + SWORD[2]) / 2), (y - (SWORD[1] + SWORD[3]) / 2))
    r = rnd.random()
    if r < 0.22:
        return "brown"
    if dm < 140 and dm < ds:
        return "magic" if r < 0.8 else "red"
    if ds < 150:
        return "sword" if r < 0.8 else "red"
    return "red"


def adjacent(placed, rnd):
    """Small filler houses tucked into the gaps beside and between existing buildings, same turn as the neighbour."""
    for b in D.BUILDINGS:
        if b[1] == 1 or b[0] in (4, 5, 22, 23, 24, 25, 26, 27, 34, 18):
            continue
        bx, by, w, d, ang = b[3], b[4], b[5], b[6], b[7]
        a = math.radians(ang)
        ex, ey = math.cos(a), math.sin(a)
        for side in (-1, 1):
            for tries in range(10):
                hw = rnd.randint(11, 22)
                hd = rnd.randint(18, min(26, int(d) + 4))
                gap = 0.5 + tries * 1.5
                off = w / 2 + gap + hw / 2
                cx, cy = bx + ex * side * off, by + ey * side * off
                poly = rect_of(cx, cy, hw, hd, ang)
                if not blocked(poly, placed, 0.5):
                    placed.append({"kind": kind_for(cx, cy, rnd), "poly": poly, "c": (round(cx, 1), round(cy, 1)), "w": hw, "d": hd, "yaw": round(ang, 1), "lane": "beside #%d" % b[0]})
                    break


def fill(placed, rnd):
    lanes = [(n, w, ln) for n, w, ln in D.STREETS if n in ("Main Street", "Harbour Road", "Garden Lane")] + NEWLANES
    for n, w, ln in lanes:
        for k in range(len(ln) - 1):
            (x0, y0), (x1, y1) = ln[k], ln[k + 1]
            L = math.hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / L, (y1 - y0) / L
            nx, ny = -uy, ux
            ang = math.degrees(math.atan2(uy, ux))
            for side in (-1, 1):
                t = 6.0
                while t < L - 6:
                    w_ = rnd.randint(18, 30)
                    d_ = rnd.randint(20, 28)
                    off = w / 2 + 2.5 + d_ / 2
                    cx = x0 + ux * (t + w_ / 2) + nx * side * off
                    cy = y0 + uy * (t + w_ / 2) + ny * side * off
                    poly = rect_of(cx, cy, w_, d_, ang)
                    if not blocked(poly, placed):
                        placed.append({"kind": kind_for(cx, cy, rnd), "poly": poly, "c": (round(cx, 1), round(cy, 1)), "w": w_, "d": d_, "yaw": round(ang + (180 if side == 1 else 0), 1), "lane": n})
                        t += w_ + rnd.choice((0, 0, 3))
                    else:
                        t += 8


def main():
    rnd = random.Random(7)
    D.main()
    placed = []
    adjacent(placed, rnd)
    fill(placed, rnd)
    im = Image.open(os.path.join(HERE, "city_plan.png")).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for n, w, ln in NEWLANES:
        d.line([D.P(*p) for p in ln], fill=D.C["street"], width=int(w * D.S), joint="curve")
    for q in placed:
        d.polygon([D.P(*p) for p in q["poly"]], fill=COL[q["kind"]] + (235,), outline=(30, 26, 24, 255))
    for lab, kind, (x0, y0, x1, y1) in ACAD:
        d.polygon([D.P(x0, y0), D.P(x1, y0), D.P(x1, y1), D.P(x0, y1)], fill=COL[kind] + (210,), outline=(30, 26, 24, 255), width=3)
        d.text(D.P((x0 + x1) / 2, (y0 + y1) / 2), lab, font=D.font(22, True), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(30, 26, 24))
    lx, ly = 880, 150
    for i, (k, t) in enumerate((("magic", "magic dormitories and houses (teal roofs)"), ("sword", "sword barracks and dormitories (orange roofs)"),
                                ("red", "neutral houses and shops (red roofs)"), ("brown", "unclaimed houses (brown, unmarked)"))):
        d.rectangle([lx, ly + i * 34, lx + 28, ly + i * 34 + 24], fill=COL[k], outline=(30, 26, 24))
        d.text((lx + 40, ly + i * 34), t, font=D.font(17), fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 50, 66))
    d.text((lx, ly + 4 * 34 + 6), "North is at the BOTTOM, like your picture. Your two marked areas.", font=D.font(17), fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 50, 66))
    d.text((lx, ly + 4 * 34 + 30), "Numbered boxes are existing buildings, they stay.", font=D.font(17), fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 50, 66))
    im.save(os.path.join(HERE, "east_layout.png"))
    json.dump([{k: v for k, v in q.items() if k != "poly"} for q in placed], open(os.path.join(HERE, "east_layout.json"), "w"), indent=0)
    from collections import Counter
    print(Counter(q["kind"] for q in placed), len(placed))


if __name__ == "__main__":
    main()
