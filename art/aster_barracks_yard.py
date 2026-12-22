"""Barracks Yard drill kit (sword x magic): practice dummy, archery butt, mana target post, sparring ring and a yard
banner. Every object is built at the origin (pivot at the centre of its base, front facing -Y); <Name>_Glow objects
become Neon. Colours from art/city_palette.py only.
blender.exe -b --factory-startup --python art/aster_barracks_yard.py [-- --dry]
writes art/out/barracksyard.fbx and src/server/Map/AsterBarracksYardData.luau"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
# the shared lathe, plate and blade helpers of the square furniture, without building the squares themselves
_src = open(ART + r"\aster_squares.py").read()
exec(_src[:_src.index("# ---------------------------------------------------------------- fountain")], globals())
STRAW = PLASTER[1]
STRAW_D = shade(PLASTER[1], 0.86)
ROPE = TIMBER_D[1]


def lumpy(g, z0, z1, r, colour, n=12, seed=0):
    """A stuffed bolster: rings of slightly uneven radius, so the wrap reads as sacking, not a turned post."""
    import random
    rr = random.Random(seed)
    rings = []
    steps = 7
    for i in range(steps + 1):
        z = z0 + (z1 - z0) * i / steps
        bulge = math.sin(PI * i / steps) ** 0.6
        base = r * (0.78 + 0.22 * bulge)
        rings.append([(base * (1 + rr.uniform(-0.04, 0.04)) * math.cos(2 * PI * k / n),
                       base * 0.9 * (1 + rr.uniform(-0.04, 0.04)) * math.sin(2 * PI * k / n), z) for k in range(n)])
    loft(g, rings, colour)


# ---------------------------------------------------------------- practice dummy
def dummy():
    g = group("Yard_Dummy")
    # squared stone socket the post is wedged into
    octa(g, 0.95, 0.0, 0.42, STONE_D[1], 0.06)
    octa(g, 0.72, 0.4, 0.62, STONE_D[0], 0.05)
    for k in range(4):
        a = k * PI / 2 + PI / 4
        bx(g, (0.62 * math.cos(a), 0.62 * math.sin(a), 0.7), (0.34, 0.16, 0.34), TIMBER_D[0], 0.03, yaw=a)
    bx(g, (0, 0, 3.4), (0.46, 0.46, 5.6), TIMBER_D[0], 0.06)
    # the stuffed torso, roped at chest, belly and waist
    lumpy(g, 2.45, 5.15, 1.0, STRAW, 12, 11)
    for z, r in ((2.75, 0.93), (3.85, 1.03), (4.85, 0.9)):
        annulus(g, r * 0.86, r * 1.02, z - 0.08, z + 0.08, ROPE, 12)
    # crossbar arms with wrapped ends
    bar(g, (-2.3, 0, 4.55), (2.3, 0, 4.55), 0.34, 0.34, TIMBER[1], 0.05)
    for s in (-1, 1):
        turned(g, [(0.26, 4.3), (0.32, 4.42), (0.32, 4.7), (0.26, 4.82)], STRAW_D, 8, cx=s * 2.05)
    # sacking head under a kettle helm
    turned(g, [(0.3, 5.15), (0.52, 5.35), (0.6, 5.7), (0.52, 6.08), (0.28, 6.3)], STRAW, 10)
    # a conical nasal helm
    turned(g, [(0.6, 5.84), (0.68, 5.88), (0.66, 6.0), (0.52, 6.28), (0.3, 6.55), (0.06, 6.78)], IRON, 10)
    bx(g, (0, -0.6, 5.68), (0.12, 0.1, 0.5), IRON)
    # painted strike marks on the chest: a wine diamond on cream
    diamond(g, (0, -0.93, 4.05), 0.46, 0.46, 0.08, TRIM[0])
    diamond(g, (0, -0.97, 4.05), 0.24, 0.24, 0.08, WINE)
    # a navy kite shield with a gold sword hung on the left arm
    sh = [(-0.8, 0.9), (0.8, 0.9), (0.72, -0.2), (0.0, -1.3), (-0.72, -0.2)]
    plate(g, [(x - 2.0, z + 4.05) for x, z in sh], -0.36, -0.2, NAVY, 0.03)
    plate(g, [(x * 1.08 - 2.0, z * 1.06 + 4.05) for x, z in sh], -0.22, -0.15, GOLD)
    plate(g, [(-2.06, 4.55), (-1.94, 4.55), (-1.94, 3.3), (-2.0, 3.12), (-2.06, 3.3)], -0.41, -0.35, GOLD)
    plate(g, [(-2.32, 4.62), (-1.68, 4.62), (-1.68, 4.5), (-2.32, 4.5)], -0.42, -0.345, GOLD)


# ---------------------------------------------------------------- archery butt
def butt():
    g = group("Yard_Butt")
    # timber easel: two front legs and a back prop
    for s in (-1, 1):
        bar(g, (s * 1.35, -0.55, 0.0), (s * 0.95, 0.05, 4.4), 0.24, 0.24, TIMBER_D[0], 0.04)
    bar(g, (0, 1.6, 0.0), (0, 0.25, 4.2), 0.24, 0.24, TIMBER_D[0], 0.04)
    bar(g, (-1.3, -0.36, 1.2), (1.3, -0.36, 1.2), 0.2, 0.2, TIMBER[0], 0.03)
    # the straw boss, its face painted in rings
    rings = []
    for y, r in ((0.55, 1.75), (0.32, 1.95), (-0.32, 1.95), (-0.48, 1.8)):
        rings.append([(r * math.cos(2 * PI * k / 20), y, 3.0 + r * math.sin(2 * PI * k / 20)) for k in range(20)])
    loft(g, rings, STRAW)
    for r0, r1, col, y in ((1.36, 1.72, TRIM[0], -0.47), (0.96, 1.34, WINE, -0.475), (0.56, 0.94, TRIM[0], -0.48),
                           (0.22, 0.54, NAVY, -0.485)):
        ring = []
        for k in range(20):
            t = 2 * PI * k / 20
            c, s = math.cos(t), math.sin(t)
            ring.append([(r * c, yy, 3.0 + r * s) for r, yy in ((r0, y), (r1, y), (r1, y - 0.04), (r0, y - 0.04))])
        loft(g, ring, col, closed=True)
    plate(g, [(0.2 * math.cos(2 * PI * k / 10), 3.0 + 0.2 * math.sin(2 * PI * k / 10)) for k in range(10)],
          -0.535, -0.47, GOLD)
    # three spent arrows in the boss
    for x, z, tx, tz in ((0.62, 3.35, 0.1, 0.06), (-0.4, 2.55, -0.08, -0.04), (0.18, 2.8, 0.05, -0.1)):
        bar(g, (x, -0.3, z), (x + tx, -2.1, z + tz), 0.06, 0.06, TIMBER[2])
        for s in (-1, 1):
            plate(g, [(x + tx - 0.02, z + tz), (x + tx + s * 0.16, z + tz + 0.05), (x + tx + s * 0.16, z + tz + 0.3),
                      (x + tx - 0.02, z + tz + 0.22)], -2.05, -1.7, WINE)


# ---------------------------------------------------------------- mana target post
def manapost():
    g, glow = group("Yard_ManaPost"), group("Yard_ManaPost_Glow")
    octa(g, 1.15, 0.0, 0.4, STONE_D[1], 0.07)
    octa(g, 0.82, 0.38, 3.9, STONE[1], 0.06)
    octslabs(g, 0.66, 1.0, 3.85, 4.2, 1, [TRIM[0], TRIM[1]], 0.06, 0.06)
    octa(g, 0.9, 0.36, 0.7, STONE_D[0], 0.05)
    octa(g, 0.76, 3.88, 4.16, TRIM[1], 0.04)
    # four iron prongs cradle the crystal the novices aim their spells at
    for k in range(4):
        a = k * PI / 2 + PI / 4
        bar(g, (0.55 * math.cos(a), 0.55 * math.sin(a), 4.1), (0.62 * math.cos(a), 0.62 * math.sin(a), 4.95), 0.12, 0.12, IRON)
        bar(g, (0.62 * math.cos(a), 0.62 * math.sin(a), 4.9), (0.3 * math.cos(a), 0.3 * math.sin(a), 5.35), 0.1, 0.1, IRON)
    # a carved sword on each face, point down: swords and magic trained side by side
    for k in range(4):
        rot = Matrix.Rotation(k * PI / 2, 3, "Z")

        def carve(gg):
            y = -0.82
            plate(gg, [(-0.06, 3.35), (0.06, 3.35), (0.06, 1.35), (0.0, 1.15), (-0.06, 1.35)], y - 0.035, y + 0.02, GOLD)
            plate(gg, [(-0.3, 3.38), (0.3, 3.38), (0.3, 3.28), (-0.3, 3.28)], y - 0.05, y + 0.025, GOLD)
        moved(g, rot, (0, 0, 0), carve)
    gem(glow, (0, 0, 4.7), 0.36, 1.05, CRYSTAL, 6)


# ---------------------------------------------------------------- sparring ring
def ring():
    g = group("Yard_Ring")
    seg = 24
    for k in range(seg):
        t0 = 2 * PI * k / seg + 0.012
        t1 = 2 * PI * (k + 1) / seg - 0.012
        arc(g, 7.3, 8.0, t0, t1, 0.0, 0.42, STONE_D[k % 3], 0.05, 2)
    # the inlaid medallion at the centre: a gold sword across a teal rune ring
    annulus(g, 1.55, 1.95, 0.0, 0.1, STONE_D[0], 32)
    annulus(g, 1.2, 1.53, 0.0, 0.08, TEAL_D[0], 32)
    for k in range(8):
        t = 2 * PI * k / 8
        diamond(g, (1.38 * math.cos(t), 1.38 * math.sin(t), 0.08), 0.1, 0.1, 0.06, TRIM[0], (0, 0, 1))
    slab(g, [(-0.09, -0.62), (0.09, -0.62), (0.09, 0.75), (0.0, 0.98), (-0.09, 0.75)], 0.0, 0.1, GOLD)
    slab(g, [(-0.42, -0.72), (0.42, -0.72), (0.42, -0.6), (-0.42, -0.6)], 0.01, 0.11, GOLD)
    slab(g, [(-0.07, -1.18), (0.07, -1.18), (0.07, -0.7), (-0.07, -0.7)], 0.02, 0.12, WINE)


# ---------------------------------------------------------------- yard banner
def banner():
    g = group("Yard_Banner")
    octa(g, 0.55, 0.0, 0.5, STONE_D[1], 0.05)
    bx(g, (0, 0, 6.3), (0.3, 0.3, 11.8), TIMBER_D[0], 0.04)
    bar(g, (-1.45, 0, 11.4), (1.45, 0, 11.4), 0.18, 0.18, TIMBER_D[1], 0.03)
    # sword-point finial
    plate(g, [(-0.05, 12.15), (0.05, 12.15), (0.05, 13.0), (0.0, 13.25), (-0.05, 13.0)], -0.08, 0.08, GOLD)
    plate(g, [(-0.28, 12.25), (0.28, 12.25), (0.28, 12.12), (-0.28, 12.12)], -0.1, 0.1, GOLD)
    # navy cloth with a swallow tail, gold border, gold sword and a teal star
    cloth = [(-1.25, 11.4), (1.25, 11.4), (1.25, 6.4), (0.0, 7.1), (-1.25, 6.4)]
    plate(g, cloth, -0.25, -0.08, NAVY)
    plate(g, [(-1.12, 11.18), (1.12, 11.18), (1.12, 10.98), (-1.12, 10.98)], -0.29, -0.24, GOLD)
    plate(g, [(-0.07, 10.6), (0.07, 10.6), (0.07, 8.2), (0.0, 7.95), (-0.07, 8.2)], -0.3, -0.235, GOLD)
    plate(g, [(-0.42, 10.25), (0.42, 10.25), (0.42, 10.12), (-0.42, 10.12)], -0.32, -0.245, GOLD)
    diamond(g, (0, -0.28, 9.1), 0.34, 0.34, 0.05, TEAL[3])
    for s in (-1, 1):
        bx(g, (s * 1.2, -0.22, 11.36), (0.14, 0.2, 0.2), IRON)


dummy()
butt()
manapost()
ring()
banner()

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit") or bpy.data.collections.new("fae_kit")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
OBJS = {}
for name, g in MADE.items():
    bmesh.ops.dissolve_degenerate(g.bm, dist=0.0005, edges=g.bm.edges[:])
    OBJS[name] = g.build(coll)
OBJS["Yard_ManaPost_Glow"]["kit_float_ok"] = True

import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("kit_check", ART + r"\kit_check.py")
kc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kc)

FAILED, total = [], 0
for o in OBJS.values():
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    total += tris
    co = [v.co for v in o.data.vertices]
    size = [max(c[i] for c in co) - min(c[i] for c in co) for i in range(3)]
    flipped, closed = kc.inside_out(o)
    faces, edges = kc.degenerate(o)
    cop, islands = kc.coplanar(o)
    opened = kc.open_edges(o)["open_edges"]
    print(f"CHECK {o.name} tris={tris} size={size[0]:.2f},{size[1]:.2f},{size[2]:.2f} zmin={min(c.z for c in co):.3f} "
          f"islands={islands} insideout={flipped}/{closed} zero={faces},{edges} coplanar={len(cop)} open={opened}")
    for d in sorted(cop.values(), key=lambda d: -d["area"])[:6]:
        print("   coplanar at", d["at"], round(d["area"], 3))
    if tris > 10000 or flipped or faces or edges or cop or opened:
        FAILED.append(o.name)
for names in (["Yard_Dummy"], ["Yard_Butt"], ["Yard_ManaPost", "Yard_ManaPost_Glow"], ["Yard_Ring"], ["Yard_Banner"]):
    r = kc.floating([OBJS[n] for n in names])
    print("GROUND", names[0], "floating", r["floating"], "ground_z", r.get("ground_z"), r["floating_top"][:3])
    if not r["ok"]:
        FAILED.append(names[0] + " floating")
print("CHECK total tris", total, "FAILED", FAILED)

if "--dry" not in sys.argv:
    exec(open(ART + r"\paint_flat.py").read().replace("TerrainPalette", "BarracksYardPalette"), {"__name__": "paint"})
    exec(open(ART + r"\export.py").read(), {"__name__": "export", "ART": ART, "NAME": "barracksyard",
                                             "MODULE": "AsterBarracksYardData", "SOLIDS": None})
