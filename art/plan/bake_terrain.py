"""Bake the real island surface for the foundation tools. Run headless:
blender.exe -b --factory-startup --python "E:\\Roblox Games\\anime-fighter\\art\\plan\\bake_terrain.py"
Builds art/isle.py exactly as it ships, ray casts straight down on a 2-stud grid and writes
terrain_h.bin (float32 top surface height), terrain_c.bin (uint8 what was hit: 0 sea, 1 pad, 2 land, 3 rock, 4 core)
and terrain_meta.json (grid, pad outlines and pad heights from the isle.py functions, with their real noise)."""
import array
import json
import math
import time

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ART = r"E:\Roblox Games\anime-fighter\art"
PLAN = ART + r"\plan"
t0 = time.time()
isle = {"__name__": "isle"}
exec(open(ART + r"\isle.py").read(), isle)
print("island built", round(time.time() - t0, 1), "s")

verts, polys, kind = [], [], []
pads = {tuple(round(v, 4) for v in isle["shade"](isle["PAVE"][0], 1.0 + lo)[:3]) for lo in (0.0, -0.03, 0.02, -0.02)}
land = tuple(round(v, 4) for v in isle["LOW"][0][:3])
core = tuple(round(v, 4) for v in isle["CORE"][:3])
for obj in bpy.data.collections["fae_kit"].objects:
    me = obj.data
    mw = obj.matrix_world
    base = len(verts)
    verts += [tuple(mw @ v.co) for v in me.vertices]
    attr = me.color_attributes["col"]
    for p in me.polygons:
        polys.append(tuple(base + i for i in p.vertices))
        c = tuple(round(v, 4) for v in attr.data[p.loop_indices[0]].color[:3])
        kind.append(1 if c in pads else 2 if c == land else 4 if c == core else 3)
tree = BVHTree.FromPolygons(verts, polys)
print("bvh", len(polys), "faces")

X0, Y0, STEP, NX, NY = -1260.0, -560.0, 2.0, 1541, 561
h = array.array("f", [0.0]) * (NX * NY)
c = array.array("B", [0]) * (NX * NY)
down = Vector((0, 0, -1))
for j in range(NY):
    y = Y0 + j * STEP
    for i in range(NX):
        hit = tree.ray_cast(Vector((X0 + i * STEP, y, 600.0)), down, 1000.0)
        if hit[0] is not None:
            h[j * NX + i] = hit[0].z
            c[j * NX + i] = kind[hit[2]]
        else:
            h[j * NX + i] = -200.0
with open(PLAN + r"\terrain_h.bin", "wb") as f:
    h.tofile(f)
with open(PLAN + r"\terrain_c.bin", "wb") as f:
    c.tofile(f)
print("grid done", round(time.time() - t0, 1), "s")

N = 720
meta = {"x0": X0, "y0": Y0, "step": STEP, "nx": NX, "ny": NY, "outlines": {}, "flat": {}}
for name in ("WEST", "DISC", "DISC_IN", "MAIN", "HARB"):
    pt = isle[name]
    meta["outlines"][name] = [list(pt(2 * math.pi * k / N)) for k in range(N)]
meta["outlines"]["RIM"] = [list(isle["rim_pt"](2 * math.pi * k / N)) for k in range(N)]
# edge of the flat top of each pad (where its rolled lip begins), from the lip() profiles in isle.island()
for name, band in (("WEST", 1.3), ("MAIN", 0.7), ("HARB", 1.0)):
    f = 1 - 0.06 * band
    meta["flat"][name] = [list(isle[name](2 * math.pi * k / N, f)) for k in range(N)]
ztop = {"WEST": isle["z_west"], "MAIN": isle["z_main"], "HARB": isle["z_harb"]}
meta["pad_z"] = {k: [fn(*p) for p in meta["flat"][k]] for k, fn in ztop.items()}
meta["disc_z"] = isle["z_disc"](0, 0)
meta["disc_in_z"] = isle["z_disc_in"](0, 0)
meta["west_notch_top"] = isle["z_west"](*isle["WEST"](0.0))
meta["west_notch"] = list(isle["WEST"](0.0))
with open(PLAN + r"\terrain_meta.json", "w") as f:
    json.dump(meta, f)
bpy.ops.wm.save_as_mainfile(filepath=ART + r"\out\foundation_island_ref.blend")
print("DONE", round(time.time() - t0, 1), "s")
