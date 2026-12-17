"""The Forge grand stair: 56 wide hewn flights, landings, stepped side walls and ember pylons that climb into the volcano.
Sizes match ForgeBuild.Stair (run 70, rise 32.9, 30 steps). Flights climb toward +Y from a pivot at the foot.
blender.exe -b --factory-startup --python art/forge_grandstair.py   then forge_export.py -- forge_grandstair_raw.blend Forge_Grand
"""
import math
import random

import bpy

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\forge_stairs.py").read().split("def build_flight():")[0].replace("cuts=2", "cuts=1"))

WIDE, FLIGHT_RUN, FLIGHT_RISE, N_STEPS, LANDING = 56.0, 70.0, 32.9, 30, 39.7
STEP_RUN, STEP_RISE = FLIGHT_RUN / N_STEPS, FLIGHT_RISE / N_STEPS


def steps(name, first, last):
    bm = bmesh.new()
    for i in range(first, last):
        top = (i + 1) * STEP_RISE
        cuts = [0.0]
        while cuts[-1] < WIDE - 13:
            cuts.append(cuts[-1] + rng.uniform(6.5, 11.5))
        cuts.append(WIDE)
        for a, b in zip(cuts, cuts[1:]):
            slab(bm, ((a + b) / 2 - WIDE / 2, i * STEP_RUN + STEP_RUN / 2 + 0.2, top - 3.0 + rng.uniform(-0.05, 0.03)),
                 (b - a - 0.12, STEP_RUN + 0.6, 6.0), chip=0.08, yaw=rng.uniform(-0.006, 0.006), bevel=0.16)
    return new_obj(name, bm, mat("plain", BASALT[0] if first == 0 else BASALT[2]))


def rail():
    bm = bmesh.new()
    n = 7
    for k in range(n):
        z = (k + 1) / n * FLIGHT_RISE + 3.5
        slab(bm, (0, (k + 0.5) * FLIGHT_RUN / n, z - 6.5), (7.0, FLIGHT_RUN / n + 0.3, 13.0), chip=0.16, bevel=0.35)
        slab(bm, (0, (k + 0.5) * FLIGHT_RUN / n, z + 0.6), (8.4, FLIGHT_RUN / n - 0.6, 1.4), chip=0.1, bevel=0.3)
    return new_obj("Forge_Grand_Rail", bm, mat("plain", ROCK[1]))


def landing():
    bm = bmesh.new()
    nx, ny = 6, 4
    for i in range(nx):
        for j in range(ny):
            w, d = WIDE / nx, LANDING / ny
            slab(bm, (-WIDE / 2 + (i + 0.5) * w, (j + 0.5) * d, -3.0 + rng.uniform(-0.04, 0.02)),
                 (w - 0.14, d - 0.14, 6.0), chip=0.08, bevel=0.18)
    return new_obj("Forge_Grand_Landing", bm, mat("plain", COBBLE[1]))


def pylon():
    bm = bmesh.new()
    for centre, size in (((0, 0, 2), (11, 11, 4)), ((0, 0, 10), (8, 8, 12)), ((0, 0, 17), (10, 10, 2)),
                         ((0, 0, 21), (7, 7, 6)), ((0, 0, 27), (9.5, 9.5, 2))):
        slab(bm, centre, size, chip=0.14, bevel=0.45)
    for x in (-2.6, 2.6):
        for y in (-2.6, 2.6):
            slab(bm, (x, y, 29.5), (1.8, 1.8, 3.4), chip=0.08, bevel=0.25)
    return new_obj("Forge_Grand_Pylon", bm, mat("plain", BASALT[1]))


def glow():
    bm = bmesh.new()
    slab(bm, (0, 0, 29.4), (2.6, 2.6, 2.6), chip=0.0, bevel=0.4)
    for x, y, sx, sy in ((0, -4.15, 1.2, 0.2), (0, 4.15, 1.2, 0.2), (-4.15, 0, 0.2, 1.2), (4.15, 0, 0.2, 1.2)):
        slab(bm, (x, y, 10), (sx, sy, 7), chip=0.0, bevel=0.0)
    return new_obj("Forge_Grand_Glow", bm, mat("plain", EMBER))


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "NONE"
MATS.clear()
pieces = [steps("Forge_Grand_FlightLow", 0, 15), steps("Forge_Grand_FlightHigh", 15, 30), rail(), landing(), pylon(), glow()]
for ob in pieces:
    finish(ob)
    pts = [ob.data.vertices[i].co for i in range(len(ob.data.vertices))]
    lo = [min(p[a] for p in pts) for a in range(3)]
    hi = [max(p[a] for p in pts) for a in range(3)]
    print("CENTRE", ob.name, [round((a + b) / 2, 3) for a, b in zip(lo, hi)], "tris", sum(len(p.vertices) - 2 for p in ob.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=ART + r"\out\forge_grandstair_raw.blend")
