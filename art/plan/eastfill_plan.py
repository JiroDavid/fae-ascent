"""East side filler houses (job H): reads east_layout3.json and writes eastfill_lots.json for art/eastfill.py.
For each planned lot: the side whose middle is nearest a road becomes the front (door), the frame is turned so the front
is local -Y, the floor height comes from the baked terrain (fterrain.py), the roof kind is remapped (magic -> red,
sword -> orange), a design is chosen to fit the footprint with no two neighbours alike, and the lot is given to a set.
Also checks every lot against roads, walks, areas, plots, density plots, towers, lanes, squares, walls and academies.
Run with a Python that has shapely: /tmp/gv/bin/python art/plan/eastfill_plan.py"""
import json
import math
import os
import random

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import fterrain as T

HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, "east_layout3.json")))
F = json.load(open(os.path.join(HERE, "foundation_layout.json")))
P = json.load(open(os.path.join(HERE, "plots.json")))["plots"]
D = json.load(open(os.path.join(HERE, "density_plots.json")))
AC = json.load(open(os.path.join(HERE, "east_layout3_academies.json")))
SETS = 5


def rect_poly(cx, cy, w, d, ang):
    return affinity.rotate(box(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2), ang, origin=(cx, cy))


roads = unary_union([LineString([p[:2] for p in s["pts"]]).buffer(s["w"] / 2, cap_style=2) for s in F["streets"]])
walks = unary_union([LineString([s["a"][:2], s["b"][:2]]).buffer(s["w"] / 2, cap_style=2) for s in F["walks"]])
areas = unary_union([Polygon([p[:2] for p in a["poly"]]) for a in F["areas"]])
plots = unary_union([Polygon([c[:2] for c in p["corners"]]) for p in P])
dplots = unary_union([Polygon([c[:2] for c in p["corners"]]) for p in D["plots"]])
dtowers = unary_union([Point(t["centre"][:2]).buffer(t.get("base_radius") or t["radius"]) for t in D["towers"]])
lanes = unary_union([LineString([p[:2] for p in ln["pts"]]).buffer(ln["width"] / 2, cap_style=2) for ln in D["lanes"]])
squares = unary_union([Polygon([p[:2] for p in s["poly"]]) for s in D["squares"]])
walls = unary_union([LineString([c[:2] for c in w["pts"]]).buffer(7) for w in F["walls"] + F["links"]])
towers = unary_union([Point(t["x"], t["y"]).buffer(t["r"] * (1.42 if t["shape"] == "square" else 1.0)) for t in F["towers"]])
acad = unary_union([rect_poly(a["centre"][0], a["centre"][1], a["w"], a["d"], a["turn"]) for a in AC.values()])
BLOCK = {"roads": roads, "walks": walks, "areas": areas, "plots": plots, "density plots": dplots, "density towers": dtowers,
         "density lanes": lanes, "density squares": squares, "walls": walls, "wall towers": towers, "academies": acad}
NEAR = unary_union([roads, walks, lanes, squares])

# designs: name, frontage range, depth range (in studs, after the turn), what it is
DESIGNS = {
    "cottage": (11, 15.5, 15, 26),
    "narrow": (11, 15.5, 18, 26),
    "rowhouse": (14, 20, 16, 23),
    "jettied": (14, 24, 16, 26),
    "corner": (17, 24, 16, 26),
    "shophouse": (14, 24, 16, 26),
    "hallhouse": (14, 20, 21, 26),
    "leanto": (17, 24, 16, 26),
    "courtyard": (18, 24, 22, 26),
    "towerhouse": (13, 19, 15, 23),
    "hiphouse": (16, 24, 16, 24),
    "twingable": (20, 24, 16, 24),
    "porch": (15, 24, 18, 26),
    "catslide": (14, 22, 18, 26),
    "baywindow": (15, 22, 16, 24),
    "barrack": (18, 24, 16, 26),
}


Z = json.load(open(os.path.join(HERE, "density_zones.json")))
dots = [Point(t["at"][:2]).buffer(t.get("r", 1.2) + 0.5) for k in ("tree_wells", "lawn_trees", "furniture") for t in Z[k]]
dots += [affinity.rotate(box(b["at"][0] - b["size"][0] / 2, b["at"][1] - b["size"][1] / 2, b["at"][0] + b["size"][0] / 2, b["at"][1] + b["size"][1] / 2),
                         b.get("heading_deg", 0.0), origin=tuple(b["at"][:2])) for b in Z["flower_beds"]]
BLOCK["density trees, beds and furniture"] = unary_union(dots)
ALL = unary_union(list(BLOCK.values()))
NEAR = unary_union([roads, walks, lanes, squares, unary_union([Polygon([p[:2] for p in a["poly"]]) for a in F["areas"] if a["kind"] == "square"])])


TERR = unary_union([Polygon([p[:2] for p in t["poly"]]) for t in F["terraces"] if t.get("poly")])
ALL2 = unary_union([ALL, TERR])


def clear_lot(h, ALL=ALL, wide=1, dmin=15):
    """The biggest rectangle inside the planned lot (same turn) that keeps 0.5 off everything, or None."""
    a = math.radians(h["yaw"])
    ex, ey = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    best = None
    for w in range(int(h["w"]), 10, -1):
        for d in range(int(h["d"]), dmin - 1, -1):
            if best and w * d <= best[0]:
                continue
            for sx in [k * 0.5 for k in range(-wide * int(h["w"] - w), wide * int(h["w"] - w) + 1)]:
                for sy in [k * 0.5 for k in range(-wide * int(h["d"] - d), wide * int(h["d"] - d) + 1)]:
                    cx, cy = h["c"][0] + ex[0] * sx + ey[0] * sy, h["c"][1] + ex[1] * sx + ey[1] * sy
                    if not rect_poly(cx, cy, w, d, h["yaw"]).buffer(0.5).intersects(ALL):
                        best = (w * d, w, d, [round(cx, 2), round(cy, 2)])
                        break
                if best and best[0] == w * d:
                    break
    return best


def main():
    rnd = random.Random(707)
    out, problems, dropped = [], [], []
    for i, h in enumerate(L):
        h = dict(h)
        poly = rect_poly(h["c"][0], h["c"][1], h["w"], h["d"], h["yaw"])
        hits = [(k, round(poly.intersection(g).area, 2)) for k, g in BLOCK.items() if poly.intersection(g).area > 0.0]
        if hits:
            fix = clear_lot(h)
            problems.append((i + 1, hits, fix and fix[1:]))
            if not fix:
                dropped.append(i + 1)
                continue
            h["w"], h["d"], h["c"] = fix[1], fix[2], fix[3]
            poly = rect_poly(h["c"][0], h["c"][1], h["w"], h["d"], h["yaw"])
        a = math.radians(h["yaw"])
        ex, ey = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        sides = {"-y": (ey, -h["d"] / 2, -1), "+y": (ey, h["d"] / 2, 1), "-x": (ex, -h["w"] / 2, -1), "+x": (ex, h["w"] / 2, 1)}
        best, bd = None, 1e9
        for k, (e, off, sg) in sides.items():
            m = Point(h["c"][0] + e[0] * off, h["c"][1] + e[1] * off)
            dist = m.distance(NEAR)
            if k in ("-x", "+x"):
                dist += 4.0  # prefer the long faces as fronts when it is close
            if dist < bd:
                best, bd = k, dist
        gap = bd - (4.0 if best in ("-x", "+x") else 0)
        how = "nearest road"
        if gap > 8:
            # gap fillers beside a plot: face the way the plot's own door faces, onto the same street
            pl = min(P, key=lambda q: Point(q["centre"][:2]).distance(Point(h["c"])))
            fv = pl["front"]
            best = max(sides, key=lambda k: (sides[k][0][0] * fv[0] + sides[k][0][1] * fv[1]) * sides[k][2])
            how = "faces the way plot %d faces (%s)" % (pl["id"], pl["door_faces"])
        turn = {"-y": 0.0, "+y": 180.0, "-x": -90.0, "+x": 90.0}[best]
        W, Dp = (h["w"], h["d"]) if best in ("-y", "+y") else (h["d"], h["w"])
        yaw = h["yaw"] + turn
        lo, hi, kinds = T.span([tuple(c) for c in list(poly.exterior.coords)[:4]], 1.5)
        ya = math.radians(yaw)
        fx, fy = math.sin(ya), -math.cos(ya)
        street_z = T.h(h["c"][0] + fx * (Dp / 2 + 2.5), h["c"][1] + fy * (Dp / 2 + 2.5))
        kind = {"magic": "red", "sword": "orange"}.get(h["kind"], h["kind"])
        out.append({"id": i + 1, "c": h["c"], "w": W, "d": Dp, "yaw": round(yaw, 2), "front": best, "road_gap": round(gap, 2), "front_rule": how,
                    "kind": kind, "layout_kind": h["kind"], "floor": round(hi + 0.1, 3), "ground_min": round(lo, 3), "ground_max": round(hi, 3),
                    "street_z": round(street_z, 3), "terrain_kinds": sorted(kinds), "_poly": poly})
    # neighbours: lots whose footprints come within 6 studs
    polys = [o.pop("_poly") for o in out]
    nb = {o["id"]: [] for o in out}
    for i in range(len(out)):
        for j in range(i + 1, len(out)):
            if polys[i].distance(polys[j]) < 6:
                nb[out[i]["id"]].append(out[j]["id"])
                nb[out[j]["id"]].append(out[i]["id"])
    used = {}
    count = {k: 0 for k in DESIGNS}
    # place the bigger lots first so the rarer wide designs land where they fit
    for o in sorted(out, key=lambda o: -(o["w"] * o["d"])):
        fits = [k for k, (w0, w1, d0, d1) in DESIGNS.items() if w0 <= o["w"] <= w1 and d0 <= o["d"] <= d1]
        if len(fits) < 3:
            miss = {k: max(0, w0 - o["w"], o["w"] - w1) + max(0, d0 - o["d"], o["d"] - d1) for k, (w0, w1, d0, d1) in DESIGNS.items()}
            fits = sorted(miss, key=miss.get)[:3]
        if o["kind"] == "orange":
            fits = [k for k in fits if k != "shophouse"] or fits
        else:
            fits = [k for k in fits if k != "barrack"] or fits
        taken = {used.get(n) for n in nb[o["id"]]}
        free = [k for k in fits if k not in taken] or fits
        rnd.shuffle(free)
        pick = min(free, key=lambda k: count[k] + rnd.random() * 0.5)
        used[o["id"]] = pick
        count[pick] += 1
        o["design"] = pick
        o["mirror"] = rnd.random() < 0.5
        o["variant"] = rnd.randint(0, 9999)
    for o in out:
        o["neighbours"] = nb[o["id"]]
        o["same_as_neighbour"] = [n for n in nb[o["id"]] if used[n] == o["design"]]
    # sets: split west to east by x so each set covers one stretch of the city
    order = sorted(out, key=lambda o: o["c"][0])
    per = math.ceil(len(order) / SETS)
    for k, o in enumerate(order):
        o["set"] = "eastfill%d" % (k // per + 1)
    # raised plot terraces (found after the designs were dealt): shrink those lots in place, keeping design and set
    for o in out:
        poly = rect_poly(o["c"][0], o["c"][1], o["w"], o["d"], o["yaw"])
        if poly.intersection(TERR).area > 0.01:
            fix = clear_lot(o, ALL2, 2, 13)
            print("terrace refit", o["id"], o["w"], o["d"], "->", fix and fix[1:])
            if fix:
                o["w"], o["d"], o["c"] = fix[1], fix[2], fix[3]
                poly = rect_poly(o["c"][0], o["c"][1], o["w"], o["d"], o["yaw"])
                lo, hi, kinds = T.span([tuple(c) for c in list(poly.exterior.coords)[:4]], 1.5)
                ya = math.radians(o["yaw"])
                o.update(floor=round(hi + 0.1, 3), ground_min=round(lo, 3), ground_max=round(hi, 3),
                         street_z=round(T.h(o["c"][0] + math.sin(ya) * (o["d"] / 2 + 2.5), o["c"][1] - math.cos(ya) * (o["d"] / 2 + 2.5)), 3))
    json.dump({"about": __doc__, "lots": out}, open(os.path.join(HERE, "eastfill_lots.json"), "w"), indent=0)
    from collections import Counter
    print("designs", dict(Counter(o["design"] for o in out)))
    print("kinds", dict(Counter(o["kind"] for o in out)), "sets", dict(Counter(o["set"] for o in out)))
    print("fronts", dict(Counter(o["front"] for o in out)), "max road gap", max(o["road_gap"] for o in out))
    print("same design as a neighbour", sum(1 for o in out if o["same_as_neighbour"]))
    print("min frontage", min(o["w"] for o in out), "slope max", max(o["ground_max"] - o["ground_min"] for o in out))
    print("LOTS FIXED", len(problems))
    for p in problems:
        print("  ", p)
    print("DROPPED", dropped)
    clash = [(a["id"], b["id"]) for k, a in enumerate(out) for b in out[k + 1:] if polys[k].intersection(polys[out.index(b)]).area > 0.05]
    print("lot overlaps", clash, "final lots clear of everything:", all(not p.buffer(0.01).intersection(ALL).area > 0.05 for p in polys))


if __name__ == "__main__":
    main()
