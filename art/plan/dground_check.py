"""Walk test for the three lower flights: drop rays every 0.1 along each flight (on the axis and 4.5 either side) onto
the foundation and the dground set together, and report the biggest height jump, the jump where the new treads meet the
existing stair end, and the jump from the foot to the island. blender.exe -b --factory-startup --python art/plan/dground_check.py"""
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = r"E:\Roblox Games\anime-fighter\art\out"
PLAN = r"E:\Roblox Games\anime-fighter\art\plan"
sys.path.insert(0, PLAN)
import fterrain as T  # noqa: E402

LAY = json.load(open(PLAN + r"\dground_layout.json"))
trees = []
for path in (OUT + r"\foundation_baked.blend", OUT + r"\dground_baked.blend"):
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = [n for n in src.objects]
    for o in dst.objects:
        if o is None or o.type != "MESH" or "_Props" in o.name or "_Glow" in o.name or "_Water" in o.name:
            continue
        me = o.data
        vs = [o.matrix_world @ v.co for v in me.vertices]
        trees.append(BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons]))


def ground(x, y, ztop):
    best = None
    for t in trees:
        hit = t.ray_cast(Vector((x, y, ztop)), Vector((0, 0, -1)), 60.0)
        if hit[0] is not None and (best is None or hit[0].z > best):
            best = hit[0].z
    return best


ok = True
for name, run in LAY["stairs"]["runs"].items():
    a, d = run["a"], run["d"]
    n = (-d[1], d[0])
    s0, s1 = run["s"][0] - 2.0, run["s"][1]
    worst, junction = 0.0, None
    for t in (-4.5, 0.0, 4.5):
        prev = None
        s = s0
        while s <= s1:
            x, y = a[0] + d[0] * s + n[0] * t, a[1] + d[1] * s + n[1] * t
            z = ground(x, y, run["z_exist"] + 6.0)
            if z is None:
                z = T.h(x, y)
            if prev is not None:
                jump = abs(z - prev)
                if jump > 1.25:
                    print(f"    jump {jump:.3f} at s {s:.1f} ({x:.1f}, {y:.1f}) from {prev:.2f} to {z:.2f}")
                worst = max(worst, jump)
            prev = z
            s += 0.1
        foot_x, foot_y = a[0] + d[0] * s1 + n[0] * t, a[1] + d[1] * s1 + n[1] * t
        foot_gap = prev - T.h(foot_x, foot_y)
        print(f"  {name} line {t:+.1f}: biggest step {worst:.3f}, last sample {prev:.2f} vs island {T.h(foot_x, foot_y):.2f} (gap {foot_gap:.2f})")
    verdict = "PASS" if worst <= 1.25 + 1e-3 else "FAIL"
    ok = ok and verdict == "PASS"
    print(f"STAIRS {name}: biggest height jump walking down {worst:.3f} -> {verdict}")
print("STAIRS ALL", "PASS" if ok else "FAIL")
