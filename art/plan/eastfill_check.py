"""Checks the built east filler houses (FITBOX lines from the eastfill builds) against roads, walks, areas, plots,
density plots, towers, lanes, squares, trees, walls, academies and each other.
/tmp/gv/bin/python art/plan/eastfill_check.py <build log> [<build log> ...]"""
import sys

from shapely.geometry import box
from shapely import affinity

import eastfill_plan as P

boxes = {}
for path in sys.argv[1:]:
    for line in open(path, errors="ignore"):
        if line.startswith("FITBOX"):
            _, i, cx, cy, w, d, yaw, z0, z1 = line.split()
            cx, cy, w, d, yaw = float(cx), float(cy), float(w), float(d), float(yaw)
            boxes[int(i)] = affinity.rotate(box(cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2), yaw, origin=(cx, cy))
print("houses checked", len(boxes))
bad = 0
for i, b in sorted(boxes.items()):
    for k, g in P.BLOCK.items():
        a = b.intersection(g).area
        if a > 0.01:
            print("  house", i, "overlaps", k, round(a, 2))
            bad += 1
ids = sorted(boxes)
for n, i in enumerate(ids):
    for j in ids[n + 1:]:
        a = boxes[i].intersection(boxes[j]).area
        if a > 0.01:
            print("  house", i, "overlaps house", j, round(a, 2))
            bad += 1
print("OVERLAPS", bad)
