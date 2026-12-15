"""City of Aster masterplan diagram. python3 draw_plan.py -> city_plan.png. Blender x,y; map north = Blender -Y (top of the image)."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

import terrain

T = terrain.load()
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/"

# (number, tier, short name, centre x, centre y, width along x, depth along y, turn in degrees)
BUILDINGS = [
    (1, 1, "Aster Castle", -850, -30, 230, 190, 0),
    (2, 1, "Cathedral of the Star", 200, -300, 220, 90, 0),
    (3, 1, "Adventurers' Guild Hall", 40, 55, 96, 70, 0),
    (4, 1, "Star Fountain", -300, -25, 50, 50, 0),
    (5, 1, "Main Gate", 905, -275, 80, 40, 0),
    (6, 1, "Lighthouse", 1640, 330, 36, 36, 0),
    (7, 2, "Castle Gatehouse", -598, -12, 44, 70, 0),
    (8, 2, "Royal Barracks", -720, -220, 100, 46, 8),
    (9, 2, "Star Tower (observatory)", -985, 175, 46, 46, 0),
    (10, 2, "Plaza Colonnade", -300, -25, 0, 0, 0),
    (11, 2, "Town Hall", 110, -160, 90, 60, 0),
    (12, 2, "Silver Stag Tavern", 245, -118, 74, 56, -10),
    (13, 2, "Hall of Records (library)", 342, -140, 66, 50, -12),
    (14, 2, "Apothecary", 428, -158, 48, 40, -14),
    (15, 2, "Aster Exchange (bank)", 505, -180, 60, 48, -18),
    (16, 2, "Tailor and Outfitter", 600, -205, 50, 40, -20),
    (17, 2, "Wayfarer's Inn", 690, -245, 84, 58, -22),
    (18, 2, "General Store", 175, 25, 56, 44, -6),
    (19, 2, "Smithy", 375, -318, 76, 56, -4),
    (20, 2, "Artisans' Workshop", 470, -312, 72, 54, -8),
    (21, 2, "Armoury", 563, -304, 60, 46, -14),
    (22, 2, "Harbourmaster's Office", 955, 15, 52, 42, 0),
    (23, 2, "Great Warehouse", 790, 40, 96, 54, 18),
    (24, 2, "Fish Market (open hall)", 885, 90, 56, 36, 25),
    (25, 2, "Shipwright's Yard", 815, 205, 76, 46, 30),
    (26, 2, "Gate Guard Barracks", 985, -205, 44, 60, 0),
    (27, 2, "Stables", 900, -160, 58, 34, 0),
    (28, 3, "Herbalist's Cottage", 90, 250, 44, 34, 6),
    (29, 3, "Scholar's House", 185, 335, 44, 34, -4),
    (30, 3, "Tower House", 225, 160, 38, 38, 0),
    (31, 3, "Twin-Gable Family House", 280, 335, 52, 36, 4),
    (32, 3, "Wine Merchant's House", 455, 290, 46, 36, -6),
    (33, 3, "Old Adventurer's House", 380, 368, 42, 30, 3),
    (34, 3, "Bakery House", 410, 95, 44, 36, 8),
    (35, 3, "Carpenter's House", 545, 305, 52, 38, -10),
    (36, 3, "Garden Villa", 645, 270, 56, 40, -18),
    (37, 3, "Captain's House", 715, 185, 44, 36, -24),
    (38, 3, "Merchant's Townhouse", 645, -312, 42, 36, -20),
    (39, 3, "Fisherman's Cottage", 755, 268, 34, 28, 35),
    (40, 3, "Keeper's Cottage", 1625, 287, 26, 18, 0),
]

STREETS = [
    ("Main Street", 30, [(-110, -25), (40, -30), (150, -42), (260, -60), (360, -82), (460, -106), (560, -135), (660, -170),
                         (760, -205), (840, -235), (900, -250), (905, -280)]),
    ("Harbour Road", 22, [(490, 10), (600, 45), (700, 80), (800, 112), (900, 140), (990, 150)]),
    ("Forge Lane", 16, [(190, -50), (190, -215), (300, -225), (420, -240), (545, -250), (552, -140)]),
    ("Garden Lane", 16, [(80, 95), (120, 170), (200, 235), (320, 250), (450, 215), (560, 180), (615, 60)]),
    ("Chapel Walk", 16, [(-100, -120), (-30, -220)]),
    ("Courtyard Lane", 14, [(320, 250), (345, 290)]),
    ("Castle Stair", 34, [(-455, -20), (-580, -14)]),
]

OPEN = [  # squares and gardens: (label, centre, rx, ry, colour key)
    ("Cathedral Forecourt", (10, -265), 70, 70, "sq"),
    ("Cloister Garden", (210, -372), 90, 18, "gr"),
    ("Market Square", (420, -25), 78, 52, "sq"),
    ("Lantern Garden", (650, -45), 60, 55, "gr"),
    ("Well Court", (370, 300), 44, 36, "sq"),
    ("Royal Garden", (-800, 175), 120, 70, "gr"),
    ("Castle Lawn", (-690, 120), 50, 60, "gr"),
    ("Harbour Quay", (965, 85), 40, 34, "sq"),
]

TIER_COL = {1: (196, 58, 58), 2: (230, 152, 42), 3: (74, 128, 196)}
C = {
    "sea": (58, 104, 138), "sea2": (66, 114, 150), "rim": (150, 143, 128), "low": (199, 192, 176), "main": (226, 220, 204),
    "west": (236, 222, 190), "disc": (240, 234, 216), "discin": (249, 244, 230), "harb": (214, 208, 192),
    "sq": (214, 200, 168), "gr": (156, 186, 120), "street": (166, 132, 96), "wall": (78, 72, 66), "ink": (34, 30, 28),
}

S = 0.82
X0, X1, Y0, Y1 = -1230, 1760, -560, 520
PAD = 40
MAP_W, MAP_H = int((X1 - X0) * S), int((Y1 - Y0) * S)
LEG_H = 560
W, H = MAP_W + 2 * PAD, MAP_H + 2 * PAD + 110 + LEG_H


def P(x, y):
    return (PAD + (x - X0) * S, PAD + 110 + (y - Y0) * S)


def font(size, bold=False, serif=False):
    name = ("DejaVuSerif" if serif else "DejaVuSans") + ("-Bold" if bold else "") + ".ttf"
    return ImageFont.truetype(FONT + name, size)


def ring(pt, n=360, f=1.0):
    return [pt(2 * math.pi * i / n, f) for i in range(n)]


def rect(b):
    _, _, _, cx, cy, w, d, ang = b
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + ca * x - sa * y, cy + sa * x + ca * y) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def inpoly(p, poly):
    x, y = p
    hit = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def ground(x, y):
    return T["ground"](x, y)


PADS = {"WEST": ring(T["WEST"]), "DISC": ring(T["DISC"]), "MAIN": ring(T["MAIN"]), "HARB": ring(T["HARB"])}
OUTCROP = [(1640 + 70 * math.cos(t), 330 + 70 * math.sin(t)) for t in (2 * math.pi * i / 90 for i in range(90))]


def pad_of(p):
    for k in ("HARB", "DISC", "WEST", "MAIN"):
        if inpoly(p, PADS[k]):
            return k
    if inpoly(p, OUTCROP):
        return "OUTCROP"
    return None


def height(p):
    k = pad_of(p)
    x, y = p
    if k == "WEST":
        return ground(x, y) + 62
    if k == "DISC":
        return ground(-300, -25) + 31
    if k == "MAIN":
        return ground(x, y) + 20
    if k == "HARB":
        return ground(x, y) + 7
    if k == "OUTCROP":
        return 80
    return ground(x, y)


def checks():
    bad = []
    for b in BUILDINGS:
        if b[5] == 0 or b[0] == 5:
            continue
        corners = rect(b)
        pads = {pad_of(c) for c in corners}
        if None in pads or len(pads) > 1:
            bad.append(f"#{b[0]} {b[2]} not on one pad: {pads}")
    for i, a in enumerate(BUILDINGS):
        for b in BUILDINGS[i + 1:]:
            if a[5] == 0 or b[5] == 0 or a[0] == 4 or b[0] == 4:
                continue
            ra, rb = rect(a), rect(b)
            if any(inpoly(p, rb) for p in ra) or any(inpoly(p, ra) for p in rb):
                bad.append(f"#{a[0]} overlaps #{b[0]}")
    for name, wid, pts in STREETS:
        for j in range(len(pts) - 1):
            for k in range(9):
                u = k / 8
                p = (pts[j][0] * (1 - u) + pts[j + 1][0] * u, pts[j][1] * (1 - u) + pts[j + 1][1] * u)
                for b in BUILDINGS:
                    if b[5] and b[0] not in (4, 5, 7) and inpoly(p, rect(b)):
                        bad.append(f"{name} runs through #{b[0]}")
    return sorted(set(bad))


def wall_line():
    pts = ring(T["rim_pt"], 720, 0.95)
    return pts


def main():
    im = Image.new("RGB", (W, H), (244, 238, 224))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([PAD - 6, PAD + 104, PAD + MAP_W + 6, PAD + 116 + MAP_H], fill=C["sea"])
    for k in range(0, MAP_W + 200, 46):
        d.line([(PAD + k, PAD + 110), (PAD + k - 200, PAD + 110 + MAP_H)], fill=C["sea2"], width=2)
    d.rectangle([PAD - 6, PAD + 104, PAD + MAP_W + 6, PAD + 116 + MAP_H], outline=C["ink"], width=3)

    d.text((PAD, 18), "CITY OF ASTER - MASTERPLAN (draft for approval)", font=font(46, True, True), fill=C["ink"])
    d.text((PAD, 78), "Top-down, to scale on the approved island. North is up. Grid squares are 100 studs (a player is 5 studs tall). "
           "Heights are studs above the sea floor of the build.", font=font(21), fill=(70, 62, 56))

    rim = ring(T["rim_pt"], 720)
    d.polygon([P(*p) for p in ring(T["rim_pt"], 720, 1.04)], fill=C["rim"])
    d.polygon([P(*p) for p in rim], fill=C["low"], outline=C["ink"])
    d.polygon([P(*p) for p in OUTCROP], fill=C["low"], outline=C["ink"])
    d.polygon([P(*p) for p in PADS["MAIN"]], fill=C["main"], outline=(120, 112, 100))
    d.polygon([P(*p) for p in PADS["HARB"]], fill=C["harb"], outline=(120, 112, 100))
    d.polygon([P(*p) for p in PADS["WEST"]], fill=C["west"], outline=(120, 112, 100))
    d.polygon([P(*p) for p in PADS["DISC"]], fill=C["disc"], outline=(120, 112, 100))
    d.polygon([P(*p) for p in ring(T["DISC_IN"])], fill=C["discin"], outline=(150, 140, 125))

    for x in range(-1200, 1800, 100):
        d.line([P(x, Y0 + 10), P(x, Y1 - 10)], fill=(255, 255, 255, 34))
    for y in range(-500, 501, 100):
        d.line([P(X0 + 10, y), P(X1 - 10, y)], fill=(255, 255, 255, 34))

    for label, (cx, cy), rx, ry, key in OPEN:
        box = [P(cx - rx, cy - ry), P(cx + rx, cy + ry)]
        d.rounded_rectangle(box, radius=int(14 * S), fill=C[key] + (230,), outline=(120, 110, 90))

    for name, wid, pts in STREETS:
        d.line([P(*p) for p in pts], fill=C["street"], width=int(wid * S), joint="curve")
        for p in (pts[0], pts[-1]):
            r = wid * S / 2
            q = P(*p)
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=C["street"])

    wall = wall_line()
    gate = P(905, -292)
    bay = P(1000, 150)
    segs, cur = [], []
    for p in wall:
        q = P(*p)
        near_gate = math.dist(q, gate) < 46 * S
        near_bay = math.dist(q, bay) < 150 * S
        if near_gate or near_bay:
            if cur:
                segs.append(cur)
            cur = []
        else:
            cur.append(q)
    if cur:
        segs.append(cur)
    if len(segs) > 1 and math.dist(segs[0][0], segs[-1][-1]) < 10:
        segs[0] = segs[-1] + segs[0]
        segs.pop()
    for s in segs:
        d.line(s, fill=C["wall"], width=7, joint="curve")
    pts, cum = T["samples"](lambda t, f=1.0: T["rim_pt"](t, 0.95), 1.0, 1400)
    s = 60.0
    while s < cum[-1]:
        i = min(range(len(cum)), key=lambda k: abs(cum[k] - s))
        q = P(*pts[i])
        if math.dist(q, gate) > 90 * S and math.dist(q, bay) > 175 * S:
            r = 9
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=C["wall"], outline=(240, 236, 226), width=2)
        s += 190

    # plaza colonnade: a ring with four openings
    cx, cy = P(-300, -25)
    rr = 168 * S
    for a0 in (20, 110, 200, 290):
        d.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0, a0 + 50, fill=TIER_COL[2], width=int(16 * S))

    # docks down in the bay
    for k, (dy, ln) in enumerate(((-36, 150), (20, 190), (78, 140))):
        a = P(1000, 150 + dy)
        b = P(1000 + ln, 150 + dy + ln * 0.18)
        d.line([a, b], fill=(120, 86, 52), width=int(14 * S))
        for j in range(2):
            sx, sy = P(1040 + j * 70 + k * 6, 150 + dy + 22 + (40 + j * 70) * 0.18)
            d.polygon([(sx - 22, sy - 6), (sx + 22, sy - 6), (sx + 30, sy), (sx + 22, sy + 6), (sx - 22, sy + 6)],
                      fill=(110, 76, 46), outline=(60, 40, 24))
            d.line([(sx - 4, sy - 12), (sx - 4, sy + 12)], fill=(250, 246, 236), width=3)
    sx, sy = P(1350, 430)
    d.text((sx - 60, sy - 20), "ships at anchor", font=font(18), fill=(225, 235, 245))

    tiny = []
    for b in BUILDINGS:
        if b[5] == 0:
            continue
        col = TIER_COL[b[1]]
        poly = [P(*p) for p in rect(b)]
        if b[0] in (4, 6, 9):
            q = P(b[3], b[4])
            r = b[5] * S / 2
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col, outline=C["ink"], width=2)
        else:
            d.polygon(poly, fill=col, outline=C["ink"])
            d.line(poly + [poly[0]], fill=C["ink"], width=2)
        q = P(b[3], b[4])
        f = font(17 if b[1] == 3 else 19, True)
        txt = str(b[0])
        tw = d.textlength(txt, font=f)
        if min(b[5], b[6]) * S < 26 or b[0] in (4, 6):
            tiny.append((q, txt, f, tw))
        else:
            d.text((q[0] - tw / 2, q[1] - 11), txt, font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=C["ink"])
    for q, txt, f, tw in tiny:
        ox, oy = q[0] + 18, q[1] - 26
        d.line([q, (ox, oy + 10)], fill=C["ink"], width=2)
        d.ellipse([ox - 14, oy - 4, ox + 14, oy + 24], fill=(255, 255, 255), outline=C["ink"], width=2)
        d.text((ox - tw / 2, oy - 1), txt, font=f, fill=C["ink"])

    # labels: districts and streets
    def label(xy, text, size=24, col=(60, 50, 44, 200), bold=True, anchor="mm", angle=0):
        q = P(*xy)
        light = sum(col[:3]) > 600
        d.text(q, text, font=font(size, bold, True), fill=col, anchor=anchor, stroke_width=3,
               stroke_fill=(30, 50, 66, 255) if light else (250, 246, 236, 210))

    label((-820, -290), "CASTLE HILL", 30)
    label((-820, -262), "the high end, about 225", 18, bold=False)
    label((-300, -175), "CENTRAL PLAZA (spawn)", 24)
    label((-300, 190), "plaza disc, about 170", 18, bold=False)
    label((60, -440), "CATHEDRAL PRECINCT", 24)
    label((470, -395), "CRAFT QUARTER", 22)
    label((470, 390), "RESIDENTIAL QUARTER", 24)
    label((860, 290), "HARBOUR", 26)
    label((1250, 50), "DOCKS (down at the water,", 18, bold=False, col=(235, 242, 248, 255))
    label((1250, 76), "Harbour Steps lead down)", 18, bold=False, col=(235, 242, 248, 255))
    label((925, -380), "MAIN GATE - road north to the meadow", 22, col=(250, 246, 236, 255))
    label((925, -110), "gate terrace, about 92", 16, bold=False)
    label((1600, 435), "LIGHTHOUSE ROCK", 20, col=(250, 246, 236, 255))
    label((-1050, -480), "city wall along the cliff edge, towers about every 190 studs", 17, bold=False, col=(250, 246, 236, 255), anchor="lm")
    for (x, y), t in (((300, -72), "Main Street (rises to the west)"), ((690, 112), "Harbour Road"), ((360, -243), "Forge Lane"),
                      ((180, 240), ""), ((-520, 30), "Castle Stair")):
        if t:
            label((x, y), t, 15, col=(90, 58, 30, 255), bold=True)
    label((300, 225), "Garden Lane", 15, col=(90, 58, 30, 255))
    for xy, t in (((-120, -320), "about 156"), ((650, 30), "about 120"), ((960, -30), "")):
        if t:
            label(xy, t, 16, bold=False)

    for name, (cx, cy), rx, ry, key in OPEN:
        if name in ("Castle Lawn", "Harbour Quay"):
            continue
        q = P(cx, cy + (ry + 9 if ry < 30 else 0))
        d.text(q, name, font=font(13, True), fill=(52, 70, 34) if key == "gr" else (92, 70, 44), anchor="mm",
               stroke_width=2, stroke_fill=(250, 246, 236))
    # spawn marker and the route
    sp = P(-250, -25)
    d.polygon([(sp[0], sp[1] - 16), (sp[0] + 14, sp[1] + 10), (sp[0] - 14, sp[1] + 10)], fill=(40, 170, 90), outline=C["ink"])
    d.text((sp[0] + 16, sp[1] - 8), "SPAWN", font=font(16, True), fill=(20, 110, 50), stroke_width=2, stroke_fill=(255, 255, 255))

    # compass and scale
    nx, ny = PAD + MAP_W - 70, PAD + 110 + 70
    d.polygon([(nx, ny - 40), (nx + 14, ny + 10), (nx, ny), (nx - 14, ny + 10)], fill=(250, 246, 236), outline=C["ink"])
    d.text((nx, ny - 58), "N", font=font(22, True), fill=(250, 246, 236), anchor="mm")
    bx, by = PAD + 30, PAD + 110 + MAP_H - 36
    d.rectangle([bx, by, bx + 200 * S, by + 10], fill=(250, 246, 236), outline=C["ink"])
    d.rectangle([bx, by, bx + 100 * S, by + 10], fill=C["ink"])
    d.text((bx, by - 26), "0          100          200 studs", font=font(16), fill=(250, 246, 236))

    # legend
    ly = PAD + 110 + MAP_H + 24
    keys = [(TIER_COL[1], "Tier 1 - landmark"), (TIER_COL[2], "Tier 2 - important building"), (TIER_COL[3], "Tier 3 - house"),
            (C["street"], "street"), (C["sq"], "square / courtyard"), (C["gr"], "garden"), (C["wall"], "city wall and towers")]
    x = PAD
    for col, t in keys:
        d.rectangle([x, ly, x + 26, ly + 20], fill=col, outline=C["ink"])
        d.text((x + 34, ly - 1), t, font=font(19), fill=C["ink"])
        x += 46 + d.textlength(t, font=font(19))
    cols = [[], [], []]
    rows = [b for b in BUILDINGS]
    per = math.ceil(len(rows) / 3)
    for i, b in enumerate(rows):
        cols[i // per].append(b)
    cw = (W - 2 * PAD) / 3
    for c, items in enumerate(cols):
        y = ly + 46
        for b in items:
            x = PAD + c * cw
            d.ellipse([x, y + 1, x + 22, y + 23], fill=TIER_COL[b[1]], outline=C["ink"])
            d.text((x + 32, y), f"{b[0]}.  {b[2]}", font=font(20), fill=C["ink"])
            y += 31

    im.save(os.path.join(HERE, "city_plan.png"))
    for b in BUILDINGS:
        if b[5]:
            print(f"#{b[0]:>2} {b[2]:<28} pad {pad_of((b[3], b[4])) or '-':<7} height ~{height((b[3], b[4])):.0f}")
    print("problems:", checks() or "none")


if __name__ == "__main__":
    main()
