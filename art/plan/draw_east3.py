"""East side overhaul layout v3: fitted to the REAL roads, areas and plots in foundation_layout.json.
Run with a Python that has shapely and Pillow. Output east_layout3.png and east_layout3.json (Blender x,y; Roblox = -x, y).
North is drawn at the BOTTOM to match Jiro's reference pictures."""
import json
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont
from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union

import draw_plan as D

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, "foundation_layout.json")))
BUILT_PLOTS_KEEP = None  # all placed plots stay except the three unbuilt harbour ones the Sword Academy covers
UNBUILT = {22, 23, 24, 25}

streets = {s["name"]: s for s in F["streets"] if s["name"] in ("Main Street", "Harbour Road", "Forge Lane", "Garden Lane", "Courtyard Lane")}
road_poly = {n: LineString([p[:2] for p in s["pts"]]).buffer(s["w"] / 2, cap_style=2) for n, s in streets.items()}
areas = {a["name"]: Polygon([p[:2] for p in a["poly"]]) for a in F["areas"]}
plots = {p["id"]: Polygon([c[:2] for c in p["corners"]]) for p in F["plots"] if p["centre"][0] > 100}
land = unary_union([Polygon(D.ring(D.T["MAIN"])), Polygon(D.ring(D.T["HARB"]))]).buffer(-8)
walls = unary_union([LineString([c[:2] for c in w["pts"]]).buffer(7) for w in F["walls"] + F["links"]])
docks = unary_union([Polygon([c[:2] for c in dk["poly"]]) for dk in F["docks"]]).buffer(3)


def around(geoms, m):
    return unary_union([g.buffer(m) for g in geoms])


ROADS = unary_union(list(road_poly.values()))


def centre_line(name):
    return LineString([p[:2] for p in streets[name]["pts"]])


def best_rect(free, thetas, step=6, min_side=40, aspect=(1.0, 1.25, 1.5, 1.8)):
    best = None
    minx, miny, maxx, maxy = free.bounds
    for th in thetas:
        x = minx
        while x < maxx:
            y = miny
            while y < maxy:
                c = Point(x, y)
                if free.contains(c):
                    lo, hi = 0.0, 400.0
                    for r in aspect:
                        lo, hi = 0.0, 300.0
                        while hi - lo > 2:
                            mid = (lo + hi) / 2
                            rc = affinity.rotate(box(x - mid * r / 2, y - mid / 2, x + mid * r / 2, y + mid / 2), th, origin=(x, y))
                            if free.contains(rc):
                                lo = mid
                            else:
                                hi = mid
                        if lo >= min_side:
                            area = lo * lo * r
                            if not best or area > best[0]:
                                best = (area, th, x, y, lo * r, lo)
                y += step
            x += step
    return best


def rect_poly(cx, cy, w, d, ang):
    return affinity.rotate(box(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2), ang, origin=(cx, cy))


def main():
    rnd = random.Random(11)
    keep = [p for i, p in plots.items() if i not in UNBUILT]
    # Magic Academy: the block inside Garden Lane, bounded by Main Street and Harbour Road
    gl = centre_line("Garden Lane")
    ms = centre_line("Main Street")
    msx = [ms.interpolate(t, normalized=True) for t in [i / 80 for i in range(81)]]
    pts = [Point(c) for c in gl.coords] + [Point(p.x, p.y + 16) for p in msx if 110 < p.x < 500]
    hull = MultiPoint(pts).convex_hull
    blockers_m = unary_union([ROADS.buffer(7), around(list(areas.values()), 4), around(keep, 4), walls])
    free_m = hull.difference(blockers_m).buffer(-1)
    mag = best_rect(free_m, [-22, -18, -14, -10, -6], step=8)
    # Sword Academy: the wedge between Harbour Road, Main Street, Lantern Garden and the wall, over the unbuilt harbour plots
    wedge = box(690, -170, 950, 80).intersection(land)
    blockers_s = unary_union([ROADS.buffer(7), around([areas["Lantern Garden"], areas["Harbour Quay"]], 5), around([p for i, p in plots.items() if i not in UNBUILT and i in (26, 27, 38, 37, 39, 5)], 4), walls, docks])
    free_s = wedge.difference(blockers_s).buffer(-1)
    swd = best_rect(free_s, [-26, -18, -10, 0, 10, 18], step=8, aspect=(1.0, 1.25, 1.5))
    print("magic", [round(v, 1) for v in mag])
    print("sword", [round(v, 1) for v in swd])
    acad = {"magic": rect_poly(mag[2], mag[3], mag[4], mag[5], mag[1]), "sword": rect_poly(swd[2], swd[3], swd[4], swd[5], swd[1])}
    json.dump({"magic": {"centre": [round(mag[2], 1), round(mag[3], 1)], "w": round(mag[4], 1), "d": round(mag[5], 1), "turn": mag[1]},
               "sword": {"centre": [round(swd[2], 1), round(swd[3], 1)], "w": round(swd[4], 1), "d": round(swd[5], 1), "turn": swd[1]}}, open(os.path.join(HERE, "east_layout3_academies.json"), "w"), indent=1)

    # houses: rows along real road edges, turned to the road, never on roads, areas, plots, walls or academies
    occupied = unary_union([ROADS, around(list(areas.values()), 3), around(keep, 2.5), walls, docks, acad["magic"].buffer(7), acad["sword"].buffer(7)])
    placed = []

    def kind_for(c):
        dm = c.distance(acad["magic"])
        ds = c.distance(acad["sword"])
        r = rnd.random()
        if r < 0.2:
            return "brown"
        if dm < 70 and dm < ds:
            return "magic" if r < 0.7 else "red"
        if ds < 70:
            return "sword" if r < 0.8 else "red"
        return "red"

    def try_put(cx, cy, w, d, ang):
        poly = rect_poly(cx, cy, w, d, ang)
        if not land.contains(poly) or poly.intersects(occupied):
            return False
        for q in placed:
            if poly.buffer(0.3).intersects(q["poly"]) and poly.intersection(q["poly"]).area > 0.5:
                return False
        placed.append({"poly": poly, "kind": kind_for(poly.centroid), "w": round(w, 1), "d": round(d, 1), "yaw": round(ang, 1), "c": (round(cx, 1), round(cy, 1))})
        return True

    for name in ("Main Street", "Harbour Road", "Garden Lane", "Forge Lane"):
        cl = centre_line(name)
        wdt = streets[name]["w"]
        L = cl.length
        for side in (-1, 1):
            t = 4.0
            while t < L - 6:
                w_ = rnd.randint(14, 24)
                d_ = rnd.randint(18, 26)
                p0 = cl.interpolate(t)
                p1 = cl.interpolate(min(L, t + w_))
                ang = math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x))
                nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
                mx, my = (p0.x + p1.x) / 2, (p0.y + p1.y) / 2
                off = wdt / 2 + 3.5 + d_ / 2
                if try_put(mx + nx * side * off, my + ny * side * off, w_, d_, ang):
                    t += w_ + rnd.choice((0, 0, 2))
                else:
                    t += 6
    # gap fillers beside each existing plot, turned like the plot
    for i, p in plots.items():
        if i in UNBUILT or i in (1, 2, 5):
            continue
        pl = [q for q in F["plots"] if q["id"] == i][0]
        a = math.radians(pl["yaw"] * 180 / math.pi if abs(pl["yaw"]) < 7 else pl["yaw"])
        ang = math.degrees(pl["yaw"]) if abs(pl["yaw"]) < 7 else pl["yaw"]
        ex, ey = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for side in (-1, 1):
            for k in range(8):
                w_, d_ = rnd.randint(11, 20), rnd.randint(16, 24)
                off = pl["w"] / 2 + 0.5 + k * 1.5 + w_ / 2
                if try_put(pl["centre"][0] + ex * side * off, pl["centre"][1] + ey * side * off, w_, d_, ang):
                    break

    # draw, north at the bottom
    S = 1.5
    X0, X1, Y0, Y1 = 100, 1010, -380, 340
    W, H = int((X1 - X0) * S), int((Y1 - Y0) * S)
    im = Image.new("RGB", (W, H + 70), (244, 238, 224))
    g = ImageDraw.Draw(im, "RGBA")
    P = lambda x, y: ((x - X0) * S, (Y1 - y) * S)  # noqa: E731

    def poly_pts(geom):
        return [P(*c) for c in geom.exterior.coords]

    g.rectangle([0, 0, W, H], fill=(58, 104, 138))
    for geom in (land.buffer(8),):
        for gg in getattr(geom, "geoms", [geom]):
            g.polygon(poly_pts(gg), fill=(150, 143, 128))
    for gg in getattr(land.buffer(2), "geoms", [land.buffer(2)]):
        g.polygon(poly_pts(gg), fill=(226, 220, 204))
    for n, a in areas.items():
        g.polygon(poly_pts(a), fill=(160, 190, 120, 235) if "Garden" in n else (214, 200, 168, 235), outline=(110, 100, 80))
    for n, r in road_poly.items():
        for gg in getattr(r, "geoms", [r]):
            g.polygon(poly_pts(gg), fill=(166, 132, 96))
    for w in F["walls"] + F["links"]:
        g.line([P(*c[:2]) for c in w["pts"]], fill=(78, 72, 66), width=6, joint="curve")
    col = {"magic": (64, 150, 150), "sword": (226, 128, 48), "red": (190, 70, 60), "brown": (126, 94, 66)}
    for q in placed:
        g.polygon(poly_pts(q["poly"]), fill=col[q["kind"]] + (240,), outline=(30, 26, 24, 255))
    for i, p in plots.items():
        tier = [q for q in F["plots"] if q["id"] == i][0]["tier"]
        g.polygon(poly_pts(p), fill=((60, 60, 60, 60) if i in UNBUILT else {1: (196, 58, 58, 255), 2: (230, 152, 42, 255), 3: (74, 128, 196, 255)}[tier]), outline=(30, 26, 24, 255))
        c = P(p.centroid.x, p.centroid.y)
        f = ImageFont.truetype(D.FONT + "DejaVuSans-Bold.ttf", 16)
        g.text(c, str(i), font=f, fill=(255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(30, 26, 24))
    for k, lab in (("magic", "MAGIC ACADEMY"), ("sword", "SWORD ACADEMY")):
        a = acad[k]
        g.polygon(poly_pts(a), fill=col[k] + (215,), outline=(30, 26, 24, 255), width=3)
        inner = a.buffer(-9)
        g.polygon(poly_pts(inner), outline=(255, 255, 255, 200))
        c = P(a.centroid.x, a.centroid.y)
        g.text(c, lab, font=ImageFont.truetype(D.FONT + "DejaVuSans-Bold.ttf", 22), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(30, 26, 24))
    f = ImageFont.truetype(D.FONT + "DejaVuSans.ttf", 17)
    for i, (k, t) in enumerate((("magic", "magic dormitories and houses (teal roofs)"), ("sword", "sword barracks and housing (orange roofs)"), ("red", "neutral houses and shops (red roofs)"), ("brown", "unclaimed houses (brown, unmarked)"))):
        g.rectangle([30, 20 + i * 28, 56, 40 + i * 28], fill=col[k], outline=(30, 26, 24))
        g.text((66, 20 + i * 28), t, font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 50, 66))
    g.text((30, 20 + 4 * 28 + 4), "North at the BOTTOM. Numbered = existing plots (grey = not built yet).", font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 50, 66))
    im.crop((0, 0, W, H)).save(os.path.join(HERE, "east_layout3.png"))
    json.dump([{k: v for k, v in q.items() if k != "poly"} for q in placed], open(os.path.join(HERE, "east_layout3.json"), "w"), indent=0)
    from collections import Counter
    print(Counter(q["kind"] for q in placed), len(placed))


if __name__ == "__main__":
    main()
