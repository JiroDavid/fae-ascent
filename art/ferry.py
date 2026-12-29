"""The ferry between the islands: the boat, a bell post for each homeland, Moonmere's pier tile and the ferryman's desk.

The idea they share: magic mist lies between the four islands and only a blade parts it. So the boat's stem is a
great sword, edge to the sea, with the marks of the four homelands lit along it, and every dock calls the boat with a
bell hung from a weapon standing in the shore: Aster's longsword in cream stone, Elderwood's blade-leaf on living
wood, the Forge's hammer head down, Moonmere's curved moon-blade in rock.

Blender (x, y, z) arrives in Roblox as (-x, z, y). Boat: origin on the waterline, bow towards -y (Roblox -z), +x is port.
Posts and desk: origin on the ground, the side to be read faces -y. Pier: origin in the middle of the walking surface.
Meshes are named <Piece>__<Material>, take the place's own materials and need no textures. What a player can touch is a
list of plain boxes written to src/server/Map/FerryData.luau.

blender.exe -b --factory-startup --python art/ferry.py -- [--render all|boat,aster,...] [--export]"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "ferry_lib.py"), encoding="utf-8").read(), globals())
OUT = os.path.join(HERE, "out", "ferry")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# colours: Aster and the boat from art/city_palette.py and the one timber tone 57483A, the homelands from the tones
# their own docks already have (IslandsDockKit, MoonWaterside, ForgeStoneStyle, ElderVibeBuild)
BOAT = {
    "Hull": ((236, 236, 236), "plank"), "Frame": ((150, 150, 150), "plank"), "Deck": ((146, 124, 100), "wood"),
    "DeckB": ((130, 110, 89), "wood"), "Trim": ((140, 47, 58), "smooth"), "Gold": ((185, 138, 62), "metal"),
    "Iron": ((58, 54, 52), "metal"), "Steel": ((150, 160, 170), "metal"), "Edge": ((222, 228, 234), "metal"), "Rope": ((178, 156, 120), "rope"),
    "Sail": ((236, 228, 212), "cloth"), "Mark": ((140, 47, 58), "cloth"), "Glow": ((255, 172, 92), "neon"),
    "Rune": ((96, 196, 204), "neon"), "Parchment": ((236, 226, 210), "smooth"),
}
PALETTES = {
    "boat": BOAT,
    "aster": {**BOAT, "Stone": ((220, 210, 191), "limestone"), "StoneB": ((195, 183, 161), "limestone"),
              "Wood": ((236, 236, 236), "plank"), "Cloth": ((52, 151, 159), "cloth"), "Accent": ((52, 151, 159), "smooth")},
    "elder": {**BOAT, "Stone": ((136, 134, 112), "slate"), "StoneB": ((112, 150, 62), "slate"),
              "Wood": ((176, 134, 92), "wood"), "Frame": ((150, 118, 88), "grain"), "Steel": ((104, 146, 66), "smooth"), "Edge": ((148, 180, 88), "smooth"),
              "Accent": ((92, 142, 64), "smooth"), "Gold": ((214, 172, 84), "metal"), "Cloth": ((92, 142, 64), "cloth"),
              "Rope": ((168, 140, 96), "rope"), "Rune": ((130, 236, 178), "neon"), "Glow": ((240, 172, 92), "neon")},
    "forge": {**BOAT, "Stone": ((96, 92, 98), "basalt"), "StoneB": ((134, 130, 134), "slate"),
              "Wood": ((150, 110, 78), "wood"), "Frame": ((96, 70, 52), "grain"), "Steel": ((74, 70, 74), "metal"), "Edge": ((168, 160, 158), "metal"),
              "Accent": ((176, 74, 34), "metal"), "Gold": ((168, 112, 56), "metal"), "Cloth": ((150, 98, 46), "cloth"),
              "Rope": ((150, 124, 88), "rope"), "Rune": ((255, 112, 40), "neon"), "Glow": ((255, 142, 52), "neon")},
    "moon": {**BOAT, "Stone": ((126, 122, 138), "slate"), "StoneB": ((176, 170, 182), "slate"),
             "Wood": ((122, 90, 74), "wood"), "Frame": ((78, 56, 54), "grain"), "Steel": ((150, 160, 190), "metal"), "Edge": ((228, 234, 248), "metal"),
             "Accent": ((84, 74, 146), "smooth"), "Gold": ((172, 180, 204), "metal"), "Cloth": ((104, 92, 176), "cloth"),
             "Rope": ((190, 170, 136), "rope"), "Rune": ((150, 196, 255), "neon"), "Glow": ((255, 196, 128), "neon")},
}
PIECES = {}


def piece(name, loose=False):
    PIECES[name] = Piece(name, loose)
    return PIECES[name]


# ---------------------------------------------------------------- the boat. s runs forward, so y = -s
BOW, STERN = 25.6, -28.0
AFT = -17.0
DECK, HIGH = 2.8, 5.8
CROSS = [(0, 0.03), (0.12, 0.44), (0.26, 0.72), (0.4, 0.87), (0.53, 0.95), (0.66, 0.99), (0.79, 1.0), (0.9, 0.995), (1, 0.98)]


def half(s):
    if s > 4:
        return max(0.34, 8.45 * (1 - ((s - 4) / 21.6) ** 2.3))
    if s < -12:
        return 8.45 * (1 - 0.24 * ((-12 - s) / 16) ** 2)
    return 8.45


def sheer(s):
    z = 5.0 + 4.2 * (max(0, s - 2) / 23.6) ** 2.1
    lift = min(1, max(0, (AFT + 2.2 - s) / 2.6))
    return z + 1.7 * lift * lift * (3 - 2 * lift) + 1.0 * (max(0, AFT - s) / 11) ** 2


def keel(s):
    return -2.6 + 3.0 * (max(0, s - 12) / 13.6) ** 2.4 + 1.9 * (max(0, -20 - s) / 8) ** 2


def width(f):
    for (f0, w0), (f1, w1) in zip(CROSS, CROSS[1:]):
        if f <= f1:
            return w0 + (w1 - w0) * (f - f0) / (f1 - f0)
    return CROSS[-1][1]


def side_at(s, z):
    """the hull's half width at height z"""
    return half(s) * width(max(0, min(1, (z - keel(s)) / (sheer(s) - keel(s)))))


def hull():
    p = piece("FerryHull")
    stations = [STERN + (BOW - STERN) * i / 26 for i in range(27)]
    edges = [f for f, _ in CROSS]
    for x in (-1, 1):
        for k, (f0, f1) in enumerate(zip(edges, edges[1:])):
            mat = "Trim" if k == 7 else ("Frame" if k == 5 else "Hull")
            rings = []
            for s in stations:
                z0, z1 = (keel(s) + (sheer(s) - keel(s)) * f for f in (f0 - 0.012, f1))
                w0, w1 = half(s) * width(max(0, f0 - 0.012)) + 0.2, half(s) * width(f1) + 0.04
                rings.append([Vector((x * w0, -s, z0)), Vector((x * w1, -s, z1)), Vector((x * max(0.05, w1 - 0.36), -s, z1)), Vector((x * max(0.04, w0 - 0.52), -s, z0))])
            p.loft(mat, rings)
        # the cap rail, and a gold line under the painted strake
        cap = [Vector((x * (half(s) * 0.98 - 0.12), -s, sheer(s) + 0.1)) for s in stations]
        for a, b in zip(cap, cap[1:]):
            p.beam("Frame", a, b + (b - a).normalized() * 0.05, 0.92, 0.3, bevel=0.05)
        for f, mat, w, h in ((0.9, "Gold", 0.2, 0.16), (0.62, "Frame", 0.42, 0.42)):
            line = [Vector((x * (half(s) * width(f) + 0.2), -s, keel(s) + (sheer(s) - keel(s)) * f)) for s in stations]
            for a, b in zip(line, line[1:]):
                p.beam(mat, a, b + (b - a).normalized() * 0.04, w, h)
        # ribs along the inside of the bulwark
        s = AFT + 2.4
        while s < 20:
            top = sheer(s) - 0.05
            w = side_at(s, (DECK + top) / 2) - 0.62
            p.box("Frame", (0.4, 0.44, top - DECK), (x * w, -s, (DECK + top) / 2), bevel=0.05)
            s += 2.9
    # a shield from each homeland hangs along the rail: the promise that nobody is harmed aboard
    for x in (-1, 1):
        for i, s in enumerate((12.4, 7.9, 1.6, -2.4)):
            z = sheer(s) - 0.75
            w = side_at(s, z) + 0.42
            out = Vector((x * 1.0, -(side_at(s - 0.5, z) - side_at(s + 0.5, z)), 0.16)).normalized()
            flat = Vector((0, 0, 1)).cross(out).normalized()
            f = frame((x * w, -s, z), flat, out.cross(flat))
            p.lathe("Trim" if i % 2 else "Steel", [(1.12, -0.14), (1.12, 0.02), (0.6, 0.14), (0.02, 0.18)], m=f, sides=16)
            p.lathe("Gold", [(1.05, -0.18), (1.24, -0.18), (1.24, 0.08), (1.05, 0.08)], m=f, sides=16, closed=True)
            mark = (star(4, 0.62, 0.2, long=1.3), moved(leaf(1.3, 0.66), v=-0.65), hammer(1.15), moved(crescent(0.52), a=math.pi / 2))[i]
            p.prism("Gold", mark, 0.16, f @ Matrix.Translation((0, 0, 0.16)))
    # transom: planked, with the four homelands' crossed blades between two lit windows
    rows = [STERN]
    ring = [(half(STERN) * w, keel(STERN) + (sheer(STERN) - keel(STERN)) * f) for f, w in CROSS]
    outline = ring + [(-u, v) for u, v in ring[::-1]]
    p.prism("Hull", outline, 0.5, frame((0, -STERN + 0.05, 0), (1, 0, 0), (0, 0, 1)))
    back = -STERN + 0.42
    for z in (2.6, 5.5):
        p.box("Frame", (side_at(STERN, z) * 2 + 0.2, 0.45, 0.4), (0, back - 0.05, z), bevel=0.06)
    p.box("Gold", (side_at(STERN, 6) * 2 + 0.1, 0.3, 0.14), (0, back, 5.8))
    for x in (-3.4, 3.4):
        p.box("Glow", (1.5, 0.2, 1.5), (x, back - 0.08, 4.05))
        for dx in (-0.85, 0, 0.85):
            p.box("Frame", (0.24 if dx else 0.12, 0.34, 1.9), (x + dx, back, 4.05))
        for dz in (-0.9, 0.05, 0.9):
            p.box("Frame", (2.1 if abs(dz) > 0.5 else 1.6, 0.34 if abs(dz) > 0.5 else 0.3, 0.24 if abs(dz) > 0.5 else 0.12), (x, back, 4.05 + dz))
    for a in (-1, 1):
        m = Matrix.Translation((0, back + 0.02, 4.05)) @ turn(ry=a * 0.72) @ Matrix.Scale(1.45, 4)
        tip, hilt = m @ Vector((0, 0, 1.3)), m @ Vector((0, 0, -0.55))
        p.blade("Steel", [hilt, m @ Vector((0, 0, 0.8)), tip], [0.42, 0.38, 0.03], 0.18, m.to_3x3() @ Vector((1, 0, 0)))
        p.beam("Gold", m @ Vector((-0.42, 0, -0.6)), m @ Vector((0.42, 0, -0.6)), 0.16, 0.14)
        p.beam("Trim", hilt, m @ Vector((0, 0, -1.15)), 0.14, 0.14)
    p.prism("Gold", star(8, 0.75, 0.3, long=1.3), 0.3, frame((0, back + 0.1, 4.2), (-1, 0, 0), (0, 0, 1)), bevel=0.05)
    # rudder
    p.box("Frame", (0.4, 1.7, 5.4), (0, -STERN + 1.1, 0.7), bevel=0.08)
    for z in (-0.6, 1.9):
        p.box("Iron", (0.5, 1.9, 0.3), (0, -STERN + 0.9, z))
    solids_hull(p)
    return p


def solids_hull(p):
    step = 3.35
    n = round((BOW - STERN) / step)
    step = (BOW - STERN) / n
    for i in range(n):
        s0, s1 = STERN + i * step, STERN + (i + 1) * step
        mid = (s0 + s1) / 2
        top = HIGH if s1 <= AFT + 0.6 else DECK
        wide = min(side_at(s0, 1.5), side_at(s1, 1.5), side_at(mid, 1.5))
        low = keel(mid) + 0.5
        p.solid((wide * 2, step, top - low), (0, -mid, (top + low) / 2))
        for x in (-1, 1):
            base = keel(mid) + (sheer(mid) - keel(mid)) * 0.3
            for q0, q1 in ((s0, mid), (mid, s1)):
                a = Vector((x * (half(q0) * 0.99 - 0.28), -q0, sheer(q0) - 0.35))
                b = Vector((x * (half(q1) * 0.99 - 0.28), -q1, sheer(q1) - 0.35))
                d = b - a
                h = min(a.z, b.z)
                c = (a + b) / 2
                p.solid((d.to_2d().length + 0.1, 0.84, h - base), (c.x, c.y, (h + base) / 2), turn(rz=math.atan2(d.y, d.x)))
                p.solid((d.length + 0.1, 0.84, 1.2), c, along(d))


def along(d):
    """x along d, y level"""
    d = Vector(d).normalized()
    side = Vector((0, 0, 1)).cross(d).normalized()
    return Matrix((d, side, d.cross(side))).transposed().to_4x4()


def deck():
    p = piece("FerryDeck")
    rng = random.Random(58)

    def boards(z, s0, s1, thick=0.22):
        w = 1.02
        for k in range(-8, 9):
            x = k * w
            inside = [s0 + i * 0.25 for i in range(int((s1 - s0) / 0.25) + 1) if side_at(s0 + i * 0.25, z) - 0.42 > abs(x) + w / 2 - 0.3]
            if len(inside) < 6:
                continue
            a, end = inside[0], inside[-1]
            while a < end - 0.4:
                b = min(end, a + rng.uniform(6.5, 11))
                if end - b < 2:
                    b = end
                p.box(rng.choice(("Deck", "Deck", "DeckB")), (w - 0.07, b - a - 0.05, thick), (x, -(a + b) / 2, z - thick / 2 - rng.choice((0, 0.015, 0.03))))
                a = b
        # the dark margin the boards run into
        n = max(4, int((s1 - s0) / 1.6))
        for x in (-1, 1):
            line = [Vector((x * (side_at(s, z) - 0.72), -s, z - 0.06)) for s in (s0 + (s1 - s0) * i / n for i in range(n + 1))]
            for a, b in zip(line, line[1:]):
                p.beam("Frame", a, b, 1.0, 0.2)

    for z, s0, s1 in ((DECK, AFT, 24.0), (HIGH, STERN + 0.3, AFT + 0.4)):
        n = 14
        cut = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
        w = [max(0.15, side_at(s, z - 0.3) - 0.35) for s in cut]
        p.prism("Frame", [(-a, -s) for a, s in zip(w, cut)] + [(a, -s) for a, s in zip(w[::-1], cut[::-1])], 0.14, Matrix.Translation((0, 0, z - 0.34)))
    boards(DECK, AFT, 21.4)
    boards(HIGH, STERN + 0.2, AFT + 0.5)
    # solid breast hook in the bow, a step up to look over the sword
    for s, z in ((19.6, DECK + 0.45),):
        w = side_at(s, z) - 0.4
        pts = [(-w, -s), (w, -s), (side_at(22.5, z) - 0.35, -22.5), (0.3, -24.4), (-0.3, -24.4), (-(side_at(22.5, z) - 0.35), -22.5)]
        p.prism("Deck", pts, 0.9, Matrix.Translation((0, 0, z)), bevel=0.06)
        p.box("Frame", (w * 2 + 0.1, 0.4, 0.96), (0, -s + 0.05, z), bevel=0.05)
        p.solid((w * 1.7, 4.0, 0.92), (0, -s - 2.0, z))
    # break of the steering deck: carved panels each side of the stair
    z0, z1 = DECK, HIGH
    w = side_at(AFT, HIGH) - 0.35
    y = -AFT - 0.5
    p.box("Hull", (w * 2, 0.3, z1 - z0 - 0.1), (0, y + 0.1, (z0 + z1) / 2 - 0.05))
    p.box("Frame", (w * 2 + 0.2, 0.7, 0.4), (0, y - 0.05, z1 - 0.14), bevel=0.06)
    p.box("Gold", (w * 2, 0.16, 0.12), (0, y - 0.38, z1 - 0.42))
    p.box("Frame", (w * 2, 0.5, 0.3), (0, y - 0.05, z0 + 0.12))
    for x in (-1, 1):
        for i in range(4):
            c = 2.35 + i * (w - 2.35) / 3
            p.box("Frame", (0.34, 0.5, z1 - z0), (x * c, y - 0.05, (z0 + z1) / 2), bevel=0.05)
            if i < 3:
                m = x * (c + (w - 2.35) / 6)
                p.box("DeckB", (1.35, 0.14, 1.7), (m, y - 0.1, (z0 + z1) / 2 - 0.05), bevel=0.05)
                mark = (star(4, 0.42, 0.14, long=1.35), moved(leaf(1.1, 0.5), v=-0.55), crescent(0.4))[i]
                p.prism("Gold", mark, 0.1, frame((m, y - 0.2, (z0 + z1) / 2 - 0.05), (1, 0, 0), (0, 0, 1)))
    p.solid((w * 2, 0.6, z1 - z0), (0, y, (z0 + z1) / 2))
    # stair
    steps = 5
    for i in range(steps):
        z = z1 - (i + 1) * (z1 - z0) / (steps + 1)
        yy = y - 0.35 - (i + 0.5) * 0.82
        p.box("Deck", (3.3, 0.96, 0.2), (0, yy, z), bevel=0.04)
        p.box("Frame", (3.1, 0.14, 0.5), (0, yy + 0.4, z - 0.3))
        p.solid((3.4, 0.84, z + 0.1 - z0), (0, yy, (z + 0.1 + z0) / 2))
    for x in (-1.75, 1.75):
        a, b = Vector((x, y - 0.1, z1 - 0.1)), Vector((x, y - 0.35 - steps * 0.82, z0 + 0.35))
        p.beam("Frame", a, b, 0.3, 0.75)
        for q in (a, b):
            p.box("Frame", (0.42, 0.42, 2.7), (x, q.y, q.z + 1.1), bevel=0.06)
            p.lathe("Gold", [(0.12, 0), (0.26, 0.12), (0.28, 0.3), (0.12, 0.52)], (x, q.y, q.z + 2.44), sides=8)
        p.beam("Trim", a + Vector((0, 0, 2.1)), b + Vector((0, 0, 2.1)), 0.24, 0.2, bevel=0.04)
        p.solid(((b - a).length, 0.34, 2.6), (a + b) / 2 + Vector((0, 0, 0.95)), Matrix(((b - a).normalized(), Vector((-1, 0, 0)), (b - a).normalized().cross(Vector((-1, 0, 0))))).transposed().to_4x4())

    # rails of the steering deck
    def rail(points, solid=True):
        for a, b in zip(points, points[1:]):
            a, b = Vector(a), Vector(b)
            p.beam("Trim", a + Vector((0, 0, 1.95)), b + Vector((0, 0, 1.95)), 0.42, 0.22, bevel=0.05)
            n = max(1, round((b - a).length / 0.95))
            for i in range(n):
                q = a.lerp(b, (i + 0.5) / n)
                p.lathe("Deck", [(0.11, 0), (0.11, 0.4), (0.2, 0.75), (0.11, 1.15), (0.11, 1.9)], q, sides=6)
            if solid:
                d = b - a
                p.solid((d.length, 0.4, 2.1), (a + b) / 2 + Vector((0, 0, 1.05)), along(d))
        for a in points:
            p.box("Frame", (0.42, 0.42, 2.3), Vector(a) + Vector((0, 0, 1.15)), bevel=0.06)

    for x in (-1, 1):
        rail([(x * 1.75, y, HIGH), (x * 4.9, y, HIGH), (x * (side_at(AFT, HIGH) - 0.55), y, HIGH)])
        rail([(x * (half(s) * 0.98 - 0.3), -s, sheer(s) + 0.2) for s in (-17.6, -21, -24.4, -27.6)])
    w = half(-27.6) * 0.98 - 0.3
    rail([(x, 27.75, sheer(-27.6) + 0.2) for x in (-w, -w / 2, 0, w / 2, w)])
    # cargo hatch
    p.box("Frame", (4.4, 3.8, 0.7), (0, -1.6, DECK + 0.3), bevel=0.08, solid=True)
    for i in range(6):
        p.box("DeckB", (0.26, 3.3, 0.16), (-1.65 + i * 0.66, -1.6, DECK + 0.7))
        p.box("DeckB", (3.9, 0.26, 0.14), (0, -3.0 + i * 0.56, DECK + 0.72))
    # ladders for a swimmer, one each side
    for x in (-1, 1):
        w = 8.45 + 0.35
        for i in range(7):
            p.box("Deck", (0.3, 1.7, 0.16), (x * (w + 0.02 * i), 7.5, -0.7 + i * 0.85))
        for dy in (-0.8, 0.8):
            p.tube("Rope", [(x * (w + 0.1), 7.5 + dy, -1.0), (x * (w + 0.16), 7.5 + dy, 5.1), (x * (w - 0.5), 7.5 + dy, 5.35)], 0.08, 5)
        p.solid((0.6, 1.8, 6.2), (x * (w + 0.12), 7.5, 1.9), shape="climb")
    return p


def benches():
    p = piece("FerryBench")
    for x in (-1, 1):
        for i in range(2):
            y = 3.2 + i * 6.4
            c = x * 6.75
            for k in range(3):
                p.box("Deck", (0.46, 5.2, 0.16), (c - x * 0.5 + x * k * 0.5, y, DECK + 1.5), bevel=0.03)
            for dy in (-2.2, 0, 2.2):
                p.box("Frame", (1.3, 0.3, 0.25), (c, y + dy, DECK + 1.32))
                p.box("Frame", (0.34, 0.34, 1.35), (c - x * 0.4, y + dy, DECK + 0.65), taper=(0.75, 1))
                p.box("Frame", (0.34, 0.34, 1.35), (c + x * 0.4, y + dy, DECK + 0.65))
            p.solid((1.5, 5.2, 1.6), (c, y, DECK + 0.8))
    return p


def sword():
    """the stem: a great sword, edge to the sea, hilt up over the bow"""
    p = piece("FerrySword")
    lean = Vector((0, -0.12, 1)).normalized()
    foot = Vector((0, -25.1, -2.0))
    at = lambda t: foot + lean * t
    edge = Vector((0, -1, 0))
    push = Vector((0, -0.55, 0))
    p.blade("Steel", [at(-0.6) + push, at(0.8) + push, at(5) + push, at(10.4) + push], [0.8, 2.3, 2.9, 3.1], 0.8, edge, side=0.3)
    p.beam("Iron", at(0.6) + Vector((0, 0.7, 0)), at(10) + Vector((0, 0.9, 0)), 0.8, 0.9)
    # fuller, with the four homelands' marks lit in it
    n = lean.cross(Vector((0, 1, 0))).normalized()
    marks = [moved(crescent(0.36), a=math.pi / 2), hammer(0.86), moved(leaf(0.95, 0.5), v=-0.47), star(4, 0.4, 0.14, long=1.4)]
    for x in (-1, 1):
        for i, mark in enumerate(marks):
            c = at(3.2 + i * 1.75) + Vector((x * 0.4, -0.62, 0))
            f = frame(c, Vector((0, -x, 0)), lean)
            p.prism("Gold", star(8, 0.72, 0.64), 0.1, f)
            p.prism("Rune", mark, 0.16, f)
    # guard: two wings swept back, a star boss between them
    g = at(10.6)
    p.box("Gold", (1.1, 2.7, 0.8), g, turn(rx=0.12), bevel=0.14)
    for x in (-1, 1):
        pts = [g + Vector((x * a, b, c)) for a, b, c in ((0.3, 0, 0), (0.9, 0.02, 0.03), (1.6, 0.2, 0.2), (2.3, 0.5, 0.55), (2.9, 0.95, 1.1), (3.25, 1.45, 1.75), (3.35, 1.9, 2.4))]
        p.tube("Gold", pts, [0.44, 0.44, 0.4, 0.34, 0.26, 0.16, 0.04], 10)
        # three feathers of steel under each wing, laid back along the bow
        for k in range(3):
            q = pts[4 - k] + Vector((0, 0.1, -0.05))
            l = 2.5 - 0.35 * k
            p.blade("Steel", [q, q + Vector((x * l * 0.34, l * 0.55, l * 0.16)), q + Vector((x * l * 0.5, l * 1.05, l * 0.42))], [0.62, 0.55, 0.04], 0.16, (0, 0, 1))
        p.prism("Rune", star(4, 0.42, 0.15), 0.16, frame(g + Vector((x * 0.56, 0, 0)), (0, -x, 0), (0, 0, 1)))
    # grip and pommel lamp
    top = at(13.3)
    p.tube("Trim", [at(10.8), at(12), at(13.5)], [0.34, 0.4, 0.33], 10)
    for i in range(6):
        p.lathe("Gold", [(0.4, -0.05), (0.44, 0), (0.4, 0.05)], at(11.15 + i * 0.38), turn(rx=0.12 + 0.25), sides=8)
    p.lathe("Gold", [(0.3, 0), (0.62, 0.12), (0.62, 0.3), (0.36, 0.42)], top, turn(rx=0.12), sides=8)
    p.lathe("Rune", [(0.12, 0), (0.44, 0.42), (0.44, 0.7), (0.06, 1.35)], top + Vector((0, -0.04, 0.4)), turn(rx=0.12), sides=6)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        r = [top + Vector((math.cos(a) * rr, math.sin(a) * rr - zz * 0.12, zz)) for rr, zz in ((0.5, 0.3), (0.68, 0.9), (0.42, 1.55), (0.05, 1.95))]
        p.tube("Gold", r, [0.1, 0.09, 0.07, 0.03], 5)
    p.solid((0.9, 2.4, 14.5), at(6.6), turn(rx=0.12))
    p.solid((3.4, 0.9, 0.9), g + Vector((0, 0.1, 0.1)))
    for x in (-1, 1):
        p.solid((1.9, 0.7, 0.7), g + Vector((x * 2.4, 0.75, 0.8)), along((x * 0.62, 0.45, 0.6)))
    return p


MAST = -8.6
SAIL_TOP, SAIL_LOW, SAIL_WIDE = 28.6, 14.0, 15.4


def sail_at(u, v):
    """u across -1..1, v down 0..1: the point of the sail and the way it faces"""
    def f(u, v):
        belly = 2.7 * math.sin(v * math.pi * 0.86) * (1 - 0.72 * u * u)
        wide = SAIL_WIDE / 2 * (0.93 + 0.07 * v)
        return Vector((u * wide, MAST - 0.75 - belly, SAIL_TOP - v * (SAIL_TOP - SAIL_LOW) + 0.75 * v * v * (1 - u * u)))
    e = 0.01
    a, b = f(u + e, v) - f(u - e, v), f(u, v + e) - f(u, v - e)
    n = b.cross(a).normalized()
    if n.y > 0:
        n = -n
    return f(u, v), n


def on_sail(p, mat, outline, thick, lift):
    """a shape cut from cloth and sewn to both faces of the sail. outline in studs from the sail's middle"""
    for face in (1, -1):
        bm = bmesh.new()
        f = bm.faces.new([bm.verts.new((u, v, 0)) for u, v in outline])
        bm.normal_update()
        bmesh.ops.triangulate(bm, faces=[f])
        for _ in range(3):
            long = [e for e in bm.edges if e.calc_length() > 1.3]
            if not long:
                break
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        both = []
        for v in bm.verts:
            at, n = sail_at(v.co.x / (SAIL_WIDE / 2), 0.5 - v.co.y / (SAIL_TOP - SAIL_LOW))
            both.append((at + n * face * lift, at + n * face * (lift + thick)))
        bm.verts.index_update()
        count = len(both)
        tris = [[v.index for v in f.verts] for f in bm.faces]
        rim = [e for e in bm.edges if e.is_boundary]
        faces = [[i + count for i in t] for t in tris] + [[a, b, b + count, a + count] for a, b in ([v.index for v in e.verts] for e in rim)] + [t[::-1] for t in tris]
        p.add(mat, [b[0] for b in both] + [b[1] for b in both], faces)
        bm.free()


def rig():
    p = piece("FerryMast")
    foot = Vector((0, MAST, DECK))
    p.tube("Frame", [foot, foot + Vector((0, 0, 14)), foot + Vector((0, 0, 30))], [0.82, 0.68, 0.42], 12)
    for z, r in ((0.35, 1.25), (1.0, 1.02), (8, 0.86), (16, 0.74), (24.2, 0.66)):
        p.lathe("Iron" if z > 1 else "Frame", [(r, -0.22), (r, 0.22)], foot + Vector((0, 0, z)), sides=12)
    p.lathe("Gold", [(0.5, 0), (0.62, 0.2), (0.3, 0.5), (0.34, 0.9), (0.02, 2.4)], foot + Vector((0, 0, 30)), sides=8)
    p.solid((1.5, 1.5, 30), foot + Vector((0, 0, 15)))
    # yard and boom, tapered, with rope lashings
    for z, wide in ((SAIL_TOP + 0.25, 8.5), (SAIL_LOW + 0.1, 8.3)):
        y = MAST - 0.75
        if z < 20:
            continue
        p.tube("Frame", [(-wide, y, z), (-wide * 0.5, y, z), (0, y, z), (wide * 0.5, y, z), (wide, y, z)], [0.2, 0.33, 0.42, 0.33, 0.2], 8)
        for k in range(-7, 8):
            p.lathe("Rope", [(0.42, -0.09), (0.42, 0.09)], (k * 1.08, y, z), turn(ry=math.pi / 2), sides=8)
        for x in (-1, 1):
            p.lathe("Gold", [(0.24, 0), (0.34, 0.2), (0.05, 0.7)], (x * wide, y, z), turn(ry=x * math.pi / 2), sides=8)
            p.tube("Rope", [(0, MAST, DECK + 29.4), (x * wide * 0.92, y, z + 0.2)], 0.07, 4)
    # shrouds with ratlines, sheets from the sail's feet to the rail
    for x in (-1, 1):
        head = Vector((x * 0.5, MAST, DECK + 23.6))
        feet = [Vector((x * (half(-y) - 0.3), y, sheer(-y) + 0.3)) for y in (MAST + 0.6, MAST + 2.6, MAST + 4.6)]
        for f in feet:
            p.tube("Rope", [head, f], 0.09, 5)
            p.lathe("Iron", [(0.2, -0.3), (0.26, 0), (0.2, 0.3)], f + Vector((0, 0, 0.15)), sides=6)
        for k in range(1, 15):
            t = k / 15.5
            p.tube("Rope", [f.lerp(head, t) for f in feet], 0.05, 4)
        clew, _ = sail_at(x * 0.99, 1.0)
        end = Vector((x * (half(3) - 0.2), -3.0, sheer(3) + 0.3))
        p.tube("Rope", [clew, end], 0.07, 4)
        p.lathe("Iron", [(0.16, -0.2), (0.24, 0), (0.16, 0.2)], end, sides=6)
    p.tube("Rope", [(0, MAST, DECK + 29), (0, -24.2, 9.4)], 0.09, 5)
    return p


def sail():
    p = piece("FerrySail")
    nu, nv = 14, 14
    front, back = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            at, n = sail_at(i / nu * 2 - 1, j / nv)
            front.append(at + n * 0.05)
            back.append(at - n * 0.05)
    c = len(front)
    faces = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            quad = [a, a + 1, a + nu + 2, a + nu + 1]
            faces += [quad, [k + c for k in quad[::-1]]]
    rim = [i for i in range(nu)] + [j * (nu + 1) + nu for j in range(nv)] + [nv * (nu + 1) + i for i in range(nu, 0, -1)] + [j * (nu + 1) for j in range(nv, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        faces.append([a, a + c, b + c, b])
    p.add("Sail", front + back, faces)
    # sewn seams and a bolt rope round the edge
    for u in (-0.72, -0.43, -0.145, 0.145, 0.43, 0.72):
        p.tube("Sail", [sail_at(u, v / 10)[0] for v in range(11)], 0.085, 4)
    edge = [(-1 + i / 5, 0) for i in range(10)] + [(1, j / 10) for j in range(10)] + [(1 - i / 5, 1) for i in range(10)] + [(-1, 1 - j / 10) for j in range(11)]
    p.tube("Rope", [sail_at(u, v)[0] for u, v in edge], 0.13, 5)
    # the mark: a sword standing in a compass of four long points, one for each island, over a red band
    on_sail(p, "Mark", [(-7.35, -6.3), (7.35, -6.3), (7.35, -5.5), (-7.35, -5.5)], 0.04, 0.06)
    for k in range(4):
        on_sail(p, "Mark", moved([(-0.42, 1.0), (0, 5.2), (0.42, 1.0)], v=0.9, a=k * math.pi / 2 + math.pi / 4), 0.04, 0.06)
    outer, inner = (arc((0, 0.9), r, 0, math.tau, 40)[:-1] for r in (3.5, 3.12))
    for i in range(40):
        j = (i + 1) % 40
        on_sail(p, "Mark", [outer[i], outer[j], inner[j], inner[i]], 0.04, 0.06)
    on_sail(p, "Mark", [(-0.42, 2.3), (-0.42, -3.4), (0, -4.9), (0.42, -3.4), (0.42, 2.3)], 0.05, 0.1)
    on_sail(p, "Mark", [(-1.9, 2.3), (1.9, 2.3), (2.3, 3.0), (0, 2.75), (-2.3, 3.0)], 0.05, 0.1)
    on_sail(p, "Mark", [(-0.26, 2.7), (0.26, 2.7), (0.22, 4.7), (-0.22, 4.7)], 0.05, 0.1)
    on_sail(p, "Mark", moved(star(4, 0.75, 0.32), v=5.3), 0.05, 0.1)
    # short reefing ropes in a row
    for k in range(10):
        u = -0.86 + k * 0.191
        at, n = sail_at(u, 0.86)
        for face in (1, -1):
            p.tube("Rope", [at + n * face * 0.05, at + n * face * 0.2 + Vector((0, 0, -0.35)), at + n * face * 0.14 + Vector((0.05, 0, -1.0))], 0.05, 4)
    return p


def wheel():
    """the steering wheel: eight swords through a ring, their grips are the handles"""
    p = piece("FerryWheel")
    y, z = 20.6, HIGH + 2.75
    p.box("Frame", (0.9, 0.8, 2.5), (0, y + 0.55, HIGH + 1.25), bevel=0.08, taper=(0.75, 0.8))
    p.box("Frame", (1.7, 1.5, 0.35), (0, y + 0.55, HIGH + 0.17), bevel=0.06)
    p.prism("Gold", star(4, 0.4, 0.14, long=1.3), 0.12, frame((0, y + 0.13, HIGH + 1.3), (1, 0, 0), (0, 0, 1)))
    m = Matrix.Translation((0, y, z)) @ turn(rx=math.pi / 2)
    p.lathe("Frame", [(1.28, -0.16), (1.62, -0.16), (1.62, 0.16), (1.28, 0.16)], m=m, sides=16, closed=True)
    for zz in (-0.17, 0.17):
        p.lathe("Gold", [(1.4, zz - 0.03), (1.5, zz - 0.03), (1.5, zz + 0.03), (1.4, zz + 0.03)], m=m, sides=16, closed=True)
    p.lathe("Gold", [(0.36, -0.28), (0.42, 0), (0.36, 0.28)], m=m, sides=10)
    p.tube("Iron", [(0, y - 0.1, z), (0, y + 0.6, z)], 0.16, 8)
    for k in range(8):
        a = k / 8 * math.tau
        d = Vector((math.cos(a), 0, math.sin(a)))
        t = Vector((-math.sin(a), 0, math.cos(a)))
        c = Vector((0, y, z))
        p.blade("Steel", [c + d * 1.3, c + d * 0.3], [0.24, 0.1], 0.1, t)
        p.beam("Gold", c + d * 1.7 - t * 0.28, c + d * 1.7 + t * 0.28, 0.12, 0.12, up=d)
        p.tube("Deck", [c + d * 1.7, c + d * 2.0, c + d * 2.35], [0.1, 0.13, 0.1], 6)
        p.lathe("Gold", [(0.13, -0.1), (0.13, 0.1)], c + d * 2.4, turn(rx=math.pi / 2), sides=6)
    p.solid((1.7, 1.5, 3.2), (0, y + 0.55, HIGH + 1.6))
    p.solid((3.4, 0.5, 3.4), (0, y, z))
    return p


def pennant():
    p = piece("FerryPennant")
    z = DECK + 29.4
    rows = []
    for i in range(15):
        t = i / 14
        rows.append((MAST + 0.4 + t * 9.5, math.sin(t * 7) * 0.65 * t, z - 0.5 * t, 1.15 * (1 - t) + 0.12))
    verts = [Vector((x + e, y, zz + h * k)) for y, x, zz, h in rows for e, k in ((-0.04, -1), (-0.04, 1), (0.04, 1), (0.04, -1))]
    rings = [verts[i:i + 4] for i in range(0, len(verts), 4)]
    p.loft("Mark", rings)
    return p


# ---------------------------------------------------------------- loose things
def lantern(p, pos, s=1.0, mat="Frame", hook=True):
    """a hexagonal ship's lantern, pos = its hanging point"""
    x, y, z = pos
    top = z - 0.35 * s
    p.lathe("Glow", [(0.36 * s, -1.42 * s), (0.42 * s, -0.8 * s), (0.36 * s, -0.42 * s)], (x, y, top), sides=6)
    for k in range(6):
        a = (k + 0.5) / 6 * math.tau
        c, n = math.cos(a), math.sin(a)
        p.beam("Gold", (x + c * 0.45 * s, y + n * 0.45 * s, top - 1.5 * s), (x + c * 0.45 * s, y + n * 0.45 * s, top - 0.35 * s), 0.09 * s, 0.09 * s, up=(c, n, 0))
    p.lathe("Gold", [(0.3 * s, -1.68 * s), (0.56 * s, -1.56 * s), (0.56 * s, -1.42 * s)], (x, y, top), sides=6)
    p.lathe("Gold", [(0.66 * s, -0.42 * s), (0.62 * s, -0.32 * s), (0.2 * s, -0.02 * s), (0.1 * s, 0.1 * s)], (x, y, top), sides=6)
    if hook:
        ring = [(x + math.cos(k / 8 * math.tau) * 0.16 * s, y, z - 0.16 * s + math.sin(k / 8 * math.tau) * 0.16 * s) for k in range(9)]
        p.tube("Iron", ring, 0.04 * s, 4)


def small():
    p = piece("FerryLantern", loose=True)
    lantern(p, (0, 0, 0), 1.0)
    p = piece("FerrySternLamp")
    z = sheer(-27.6) + 2.4
    p.tube("Iron", [(0, 27.75, z), (0, 28.3, z + 1.6), (0, 28.9, z + 2.6), (0, 29.3, z + 2.65)], [0.16, 0.14, 0.12, 0.08], 6)
    lantern(p, (0, 29.2, z + 2.62), 1.45)
    # two crooks at the break of the steering deck carry the lanterns that light the stair
    for x in (-1, 1):
        q = Vector((x * 4.9, -AFT - 0.5, HIGH + 2.2))
        p.tube("Iron", [q, q + Vector((0, 0, 2.6)), q + Vector((0, -0.35, 3.2)), q + Vector((0, -0.95, 3.15)), q + Vector((0, -1.05, 2.85))], 0.09, 6)

    p = piece("FerryCrate", loose=True)
    s = 2.1
    p.box("Deck", (s - 0.16, s - 0.16, s - 0.16), (0, 0, s / 2))
    for i in range(4):
        for a in range(4):
            m = turn(rz=a * math.pi / 2)
            p.box("DeckB" if i % 2 else "Deck", (0.44, 0.1, s - 0.3), m @ Vector((-0.75 + i * 0.5, -s / 2 + 0.05, s / 2)), m)
    for a in range(4):
        m = turn(rz=a * math.pi / 2)
        for z in (0.14, s - 0.14):
            p.box("Frame", (s, 0.2, 0.28), m @ Vector((0, -s / 2 + 0.02, z)), m, bevel=0.03)
        p.box("Frame", (0.28, 0.28, s - 0.02), m @ Vector((s / 2 - 0.1, -s / 2 + 0.1, s / 2)), m, bevel=0.03)
    for i in range(4):
        p.box("Deck", (s - 0.2, 0.44, 0.1), (0, -0.75 + i * 0.5, s - 0.03))
    p.prism("Mark", moved(star(4, 0.5, 0.17, long=1.3)), 0.06, frame((0, -s / 2 - 0.02, s / 2), (1, 0, 0), (0, 0, 1)))
    p.solid((s, s, s), (0, 0, s / 2))

    p = piece("FerryBarrel", loose=True)
    p.lathe("Hull", [(0.74, 0), (0.92, 0.6), (0.97, 1.15), (0.92, 1.7), (0.74, 2.3), (0.66, 2.3), (0.66, 2.2), (0.02, 2.2)], sides=14)
    for z, r in ((0.32, 0.86), (0.95, 0.98), (1.38, 0.98), (1.98, 0.86)):
        p.lathe("Iron", [(r, z - 0.09), (r + 0.03, z), (r, z + 0.09)], sides=14)
    p.solid((1.7, 1.7, 2.3), (0, 0, 1.15))

    p = piece("FerryCoil", loose=True)
    for j, (r, z) in enumerate(((0.95, 0.13), (0.72, 0.13), (0.93, 0.37), (0.69, 0.36), (0.88, 0.6))):
        p.tube("Rope", [(math.cos(k / 16 * math.tau) * r, math.sin(k / 16 * math.tau) * r, z) for k in range(17)], 0.14, 6)
    p.tube("Rope", [(0.88, 0, 0.6), (1.05, 0.4, 0.4), (1.25, 0.6, 0.12), (1.7, 0.5, 0.12), (2.0, 0.9, 0.12)], 0.13, 6)
    p.solid((1.9, 1.9, 0.7), (0, 0, 0.35))


# ---------------------------------------------------------------- the bell posts
def sign(name, hang, wide=3.3, high=1.7, lamp=False):
    """a hanging board: the ferry's own shape in metal above the words. hang = the two points it hangs from"""
    p = piece(name)
    (x0, z0), (x1, z1) = hang
    c = (x0 + x1) / 2
    top = min(z0, z1) - 0.75
    for x, z in hang:
        p.link("Iron", (x, 0, z), (x, 0, top + 0.02))
    mid = top - high / 2
    p.box("Wood", (wide, 0.2, high), (c, 0, mid), bevel=0.05)
    p.box("Frame", (wide + 0.3, 0.34, 0.26), (c, 0, top), bevel=0.05)
    p.box("Frame", (wide + 0.3, 0.34, 0.26), (c, 0, top - high), bevel=0.05)
    for x in (-1, 1):
        p.box("Frame", (0.24, 0.32, high), (c + x * wide / 2, 0, mid))
        p.lathe("Gold", [(0.13, -0.19), (0.13, 0.19)], (c + x * wide / 2, 0, top), turn(rx=math.pi / 2), sides=6)
        p.lathe("Gold", [(0.13, -0.19), (0.13, 0.19)], (c + x * wide / 2, 0, top - high), turn(rx=math.pi / 2), sides=6)
    p.solid((wide + 0.3, 0.34, high + 0.26), (c, 0, mid))
    BOARDS[name] = (c, 0, mid - 0.4)
    return p, c, mid


def boat_mark(p, mat, c, z, s=1.0, y=-0.14):
    if p.name.startswith("Sign") and y < 0:
        boat_mark(p, mat, c, z, s, -y)
    f = frame((c, y, z), (-math.copysign(1, y), 0, 0), (0, 0, 1))
    hull_line = [(-1.0, 0.1), (-0.72, -0.32), (0.66, -0.32), (1.1, 0.34), (0.72, 0.1)]
    p.prism(mat, moved(hull_line, s=s), 0.1, f)
    p.prism(mat, moved([(-0.06, 0.1), (0.06, 0.1), (0.06, 1.1), (-0.06, 1.1)], s=s), 0.1, f)
    p.prism(mat, moved([(-0.62, 0.95), (0.55, 0.95), (0.72, 0.3), (-0.5, 0.3)], s=s), 0.08, f)


def bell(name, profile, hang, sides=16, shape=None, mat="Gold", band=None):
    """the bell's origin is where it hangs, so it can swing"""
    p = piece(name)
    p.link("Iron", (0, 0, 0.02), (0, 0, -0.55))
    p.lathe(mat, [(r, z - 0.5) for r, z in profile], sides=sides, shape=shape)
    low = profile[-1][1] - 0.5
    # the clapper is a small blade
    p.blade("Steel", [(0, 0, low + 0.5), (0, 0, low - 0.1), (0, 0, low - 0.55)], [0.1, 0.24, 0.03], 0.1, (1, 0, 0))
    if band:
        for r, z in band:
            p.lathe("Accent", [(r, z - 0.56), (r + 0.05, z - 0.5), (r, z - 0.44)], sides=sides, shape=shape)
    HANGS[name] = hang
    return p


HANGS = {}
BOARDS = {}


def post_aster():
    p = piece("PostAster")
    for r, z0, z1, mat in ((1.75, 0, 0.42, "StoneB"), (1.42, 0.42, 1.0, "Stone")):
        p.lathe(mat, [(r, z0), (r, z1 - 0.1), (r - 0.1, z1)], sides=8)
    p.lathe("Stone", [(1.0, 1.0), (0.95, 1.5), (1.12, 1.62), (1.12, 1.86), (0.8, 2.0)], sides=8)
    p.lathe("Accent", [(1.0, 1.18), (1.06, 1.24), (0.99, 1.36)], sides=8)
    p.solid((3.1, 3.1, 1.0), (0, 0, 0.5))
    p.solid((2.0, 2.0, 1.0), (0, 0, 1.5))
    p.blade("Steel", [(0, 0, 1.7), (0, 0, 2.6), (0, 0, 9.0)], [0.75, 1.0, 1.3], 0.42, (1, 0, 0))
    for y in (-1, 1):
        p.prism("Gold", [(-0.13, 2.7), (0.13, 2.7), (0.13, 8.6), (0, 8.8), (-0.13, 8.6)], 0.08, frame((0, y * 0.21, 0), (-y, 0, 0), (0, 0, 1)))
        for i, mark in enumerate((moved(crescent(0.2), a=math.pi / 2), hammer(0.48), moved(leaf(0.5, 0.3), v=-0.25), star(4, 0.24, 0.09, long=1.4))):
            p.prism("Rune", mark, 0.12, frame((0, y * 0.23, 3.6 + i * 1.25), (-y, 0, 0), (0, 0, 1)))
    # guard, long enough to carry the bell and the board
    p.box("Gold", (1.7, 0.9, 0.75), (0, 0, 9.25), bevel=0.12)
    for x in (-1, 1):
        p.tube("Gold", [(x * 0.7, 0, 9.25), (x * 2.0, 0, 9.4), (x * 3.3, 0, 9.35), (x * 4.1, 0, 9.05), (x * 4.45, 0, 8.6)], [0.36, 0.3, 0.27, 0.25, 0.12], 8)
        p.prism("Gold", star(4, 0.5, 0.2, long=1.0), 0.24, frame((x * 4.45, 0, 8.5), (1, 0, 0), (0, 0, 1)))
        p.prism("Accent", star(4, 0.34, 0.14, long=1.3), 0.98, frame((0, 0, 9.25), (1, 0, 0), (0, 0, 1)))
    p.tube("Accent", [(0, 0, 9.6), (0, 0, 10.7), (0, 0, 11.7)], [0.3, 0.36, 0.28], 8)
    for i in range(6):
        p.lathe("Gold", [(0.36, -0.04), (0.4, 0), (0.36, 0.04)], (0, 0, 9.85 + i * 0.32), turn(ry=0.28), sides=8)
    p.lathe("Gold", [(0.26, 11.6), (0.5, 11.75), (0.5, 11.95), (0.3, 12.1)], sides=8)
    p.prism("Gold", star(8, 0.85, 0.42, long=1.2), 0.3, frame((0, 0, 12.75), (1, 0, 0), (0, 0, 1)), bevel=0.05)
    p.lathe("Rune", [(0.05, -0.28), (0.3, 0), (0.05, 0.28)], (0, 0, 12.75), turn(rx=math.pi / 2), sides=8)
    p.solid((1.3, 0.5, 11), (0, 0, 7.4))
    p.solid((7.0, 0.6, 0.7), (0, 0, 9.35))
    for x in (-1, 1):
        p.solid((1.2, 0.5, 0.6), (x * 4.0, 0, 9.0), turn(ry=x * 0.5))
    bell("BellAster", [(0.16, 0.02), (0.42, -0.1), (0.56, -0.45), (0.64, -0.95), (0.86, -1.35), (0.92, -1.5), (0.8, -1.5), (0.55, -0.95)], (-2.9, 0, 9.15), band=((0.58, -0.6), (0.86, -1.36)))
    s, c, z = sign("SignAster", ((1.55, 9.2), (3.85, 9.0)))
    boat_mark(s, "Gold", c, z + 0.2, 0.6)
    # a short banner in Aster's teal on the shore face
    for y in (-1, 1):
        p.prism("Cloth", [(-0.75, 2.3), (0, 1.75), (0.75, 2.3), (0.75, 4.9), (-0.75, 4.9)], 0.06, frame((0, y * 0.36, 0.1), (-y, 0, 0), (0, 0, 1)))
        p.box("Gold", (1.7, 0.16, 0.16), (0, y * 0.34, 5.0))
        p.prism("Gold", moved(star(4, 0.42, 0.15, long=1.4), v=3.5), 0.09, frame((0, y * 0.38, 0.1), (-y, 0, 0), (0, 0, 1)))


def post_elder():
    p = piece("PostElder")
    rng = random.Random(11)
    for i in range(7):
        a = i / 7 * math.tau + 0.2
        r = rng.uniform(1.1, 1.5)
        p.box("Stone", (rng.uniform(0.9, 1.3), rng.uniform(0.7, 1.0), rng.uniform(0.6, 0.9)), (math.cos(a) * r * 0.9, math.sin(a) * r * 0.9, 0.25), turn(rz=a + 0.4, rx=rng.uniform(-0.2, 0.2)), bevel=0.14)
        p.box("StoneB", (0.8, 0.6, 0.14), (math.cos(a) * r * 0.86, math.sin(a) * r * 0.86, 0.68), turn(rz=a), bevel=0.05)
    p.solid((2.9, 2.9, 0.7), (0, 0, 0.35))
    # four stems wound round each other, rooted over the stones
    for i in range(4):
        a0 = i / 4 * math.tau
        pts, rad = [], []
        for k in range(17):
            t = k / 16
            z = -0.25 + t * 9.6
            spread = 1.75 * (1 - min(1, t / 0.16)) ** 1.5 + 0.34 - 0.12 * t
            a = a0 + t * 4.6
            pts.append((math.cos(a) * spread, math.sin(a) * spread, z if t else -0.1))
            rad.append(0.2 if k == 0 else 0.4 - 0.13 * t)
        p.tube("Frame", pts, rad, 8)
    for i in range(5):
        a = i / 5 * math.tau + 0.5
        p.tube("Frame", [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.3, 1.5), (0.9, 0.95), (1.6, 0.62), (2.0, 0.05))], [0.3, 0.26, 0.18, 0.07], 7)
    p.solid((1.3, 1.3, 9.4), (0, 0, 4.7))
    # the guard: two boughs, curling at their ends
    for x in (-1, 1):
        pts = [(x * a, b, c) for a, b, c in ((0.1, 0, 8.7), (1.1, 0.05, 9.25), (2.2, -0.05, 9.5), (3.2, 0.05, 9.4), (4.0, 0, 9.7), (4.25, 0, 10.35), (3.8, 0, 10.75), (3.35, 0, 10.5), (3.5, 0, 10.15))]
        p.tube("Frame", pts, [0.42, 0.36, 0.3, 0.27, 0.23, 0.19, 0.15, 0.11, 0.05], 8)
        for k, (bx, bz, l, tilt) in enumerate(((1.6, 9.55, 1.2, 0.7), (2.5, 9.7, 1.0, 0.2), (3.0, 9.3, 0.9, 2.4), (4.2, 10.2, 1.1, 1.3), (0.9, 9.35, 1.0, 1.0), (2.0, 9.2, 0.8, 2.7))):
            u = Vector((x * math.cos(tilt), 0, -math.sin(tilt)))
            v = Vector((x * math.sin(tilt), (-1) ** k * 0.45, math.cos(tilt)))
            p.prism("Accent", leaf(l, l * 0.44), 0.08, frame((x * bx, 0, bz), u, v))
    # the blade-leaf: a leaf of the world tree, ground to an edge
    spine = [(0, 0, 9.0), (0, 0, 9.8), (0.04, 0, 11), (0.08, 0, 12.4), (0.02, 0, 13.6), (-0.1, 0, 14.7)]
    p.blade("Steel", spine, [0.5, 1.5, 2.0, 1.7, 0.95, 0.05], 0.4, (1, 0, 0), side=0.26)
    p.tube("Gold", [(x, 0, z) for x, _, z in spine], [0.2, 0.24, 0.23, 0.21, 0.19, 0.06], 6)
    for y in (-1, 1):
        for k in range(4):
            z = 10.1 + k * 0.95
            l = 0.78 - 0.13 * k
            for x in (-1, 1):
                p.tube("Rune", [(0.06, y * 0.2, z), (0.06 + x * l * 0.55, y * 0.19, z + 0.3), (0.06 + x * l, y * 0.07, z + 0.55)], [0.07, 0.06, 0.03], 4)
    p.solid((1.8, 0.4, 5.6), (0, 0, 11.7))
    p.solid((6.6, 0.6, 0.6), (0, 0, 9.35))
    for x in (-1, 1):
        p.solid((0.9, 0.5, 1.5), (x * 4.0, 0, 10.1))
    # moss and a vine up the stems
    p.tube("Accent", [(math.cos(-t * 0.8 + 1) * (0.72 - 0.02 * t), math.sin(-t * 0.8 + 1) * (0.72 - 0.02 * t), 0.7 + t * 0.62) for t in range(13)], 0.07, 5)
    for t in range(12):
        a = -t * 0.8 + 0.7
        d = Vector((math.cos(a), math.sin(a), 0))
        p.prism("Accent", leaf(0.62, 0.36), 0.05, frame(d * 0.74 + Vector((0, 0, 1.0 + t * 0.62)), Vector((-d.y, d.x, 0)), d * 0.8 + Vector((0, 0, 0.5 if t % 2 else -0.5))))
    # a bellflower: five petals
    petal = lambda t, i: 1 + (0.16 if i >= 4 else 0.05) * abs(math.cos(t * 2.5)) - (0.05 if i >= 4 else 0)
    bell("BellElder", [(0.12, 0.04), (0.5, -0.12), (0.66, -0.5), (0.62, -0.95), (0.74, -1.2), (0.8, -1.4), (0.7, -1.4), (0.5, -0.95)], (-2.75, 0, 9.35), sides=20, shape=petal)
    b = PIECES["BellElder"]
    for k in range(5):
        a = k / 5 * math.tau
        d = Vector((math.cos(a), math.sin(a), 0))
        e = Vector((-d.y, d.x, 0))
        rows = []
        for i in range(6):
            t = i / 5
            c = d * (0.62 + 0.62 * t * t) + Vector((0, 0, -1.55 - 0.55 * t + 0.42 * t * t * t))
            h = 0.46 * math.sin(math.pi * (0.3 + 0.7 * t)) + 0.01
            up = (d * 0.6 + Vector((0, 0, 0.8))).normalized() * 0.05
            rows.append([c - e * h - up + d * -0.08, c + up, c + e * h - up + d * -0.08, c - up * 1.6])
        b.loft("Gold", rows)
        b.prism("Accent", leaf(0.62, 0.34), 0.06, frame(d * 0.12 + Vector((0, 0, -0.42)), Vector((-d.y, d.x, 0)), d + Vector((0, 0, -0.55))))
    s, c, z = sign("SignElder", ((1.5, 9.35), (3.55, 9.4)))
    boat_mark(s, "Gold", c, z + 0.2, 0.6)
    for x in (-1, 1):
        s.prism("Accent", leaf(0.8, 0.4), 0.08, frame((c + x * 1.75, -0.2, z + 0.75), (0.7, 0, x * 0.7), (x * 0.7, 0, -0.7)))


def post_forge():
    p = piece("PostForge")
    p.box("Stone", (4.0, 3.2, 0.5), (0, 0, 0.25), bevel=0.12, solid=True)
    # the hammer's head, face down in the rock
    p.box("Steel", (3.0, 2.3, 1.7), (0, 0, 1.55), bevel=0.22, solid=True)
    p.box("Gold", (3.24, 2.5, 0.3), (0, 0, 0.78), bevel=0.06)
    p.box("Gold", (3.24, 2.5, 0.3), (0, 0, 2.32), bevel=0.06)
    p.box("Steel", (1.7, 1.6, 0.7), (0, 0, 2.75), bevel=0.14, taper=(0.75, 0.75))
    for y in (-1, 1):
        f = frame((0, y * 1.16, 1.55), (-y, 0, 0), (0, 0, 1))
        p.prism("Rune", hammer(0.95), 0.12, f)
        for x in (-1, 1):
            p.prism("Rune", moved([(-0.09, -0.4), (0.09, -0.5), (0.09, 0.4), (-0.09, 0.5)], u=x * 0.85), 0.1, f)
            p.prism("Rune", moved([(-0.07, -0.25), (0.07, -0.35), (0.07, 0.25), (-0.07, 0.35)], u=x * 1.12), 0.1, f)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (0.95, 2.15):
                p.lathe("Accent", [(0.12, -0.06), (0.1, 0.06)], (x * 1.3, y * 1.17, z), turn(rx=y * -math.pi / 2), sides=6)
    # haft with iron straps and a leather grip
    p.box("Frame", (0.86, 0.86, 6.6), (0, 0, 6.2), bevel=0.14, solid=True)
    for z in (3.3, 5.0, 8.3):
        p.box("Steel", (1.02, 1.02, 0.4), (0, 0, z), bevel=0.05)
        for y in (-1, 1):
            p.lathe("Gold", [(0.13, -0.05), (0.09, 0.06)], (0, y * 0.53, z), turn(rx=y * -math.pi / 2), sides=6)
    for i in range(7):
        p.box("Cloth", (0.96, 0.96, 0.17), (0, 0, 5.45 + i * 0.36), turn(ry=0.1 * (-1) ** i))
    # crane arm: two iron beams, braces, a gear each side
    p.box("Steel", (8.6, 0.5, 0.5), (0, 0, 9.35), bevel=0.06, solid=True)
    p.box("Gold", (8.7, 0.3, 0.14), (0, 0, 9.66))
    p.box("Steel", (1.4, 1.1, 1.1), (0, 0, 9.35), bevel=0.12)
    for x in (-1, 1):
        p.beam("Steel", (x * 0.4, 0, 7.6), (x * 2.0, 0, 9.2), 0.3, 0.3, up=(0, 1, 0))
        teeth = []
        for k in range(10):
            a = k / 10 * math.tau
            for da, r in ((-0.2, 0.52), (-0.13, 0.7), (0.13, 0.7), (0.2, 0.52)):
                teeth.append((math.cos(a + da) * r, math.sin(a + da) * r))
        p.prism("Accent", teeth, 0.26, frame((x * 1.05, -0.42, 9.35), (1, 0, 0), (0, 0, 1)))
        p.lathe("Gold", [(0.2, -0.2), (0.14, 0.12)], (x * 1.05, -0.5, 9.35), turn(rx=math.pi / 2), sides=8)
        p.box("Steel", (0.34, 0.7, 0.9), (x * 4.25, 0, 9.3), bevel=0.08)
    # brazier of ember crystal on the haft's end
    p.lathe("Steel", [(0.3, 9.8), (0.42, 10.1), (0.9, 10.45), (1.0, 10.9), (0.84, 10.9), (0.7, 10.55)], sides=8)
    for k in range(4):
        a = k * math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        p.blade("Accent", [d * 0.92 + Vector((0, 0, 10.6)), d * 1.12 + Vector((0, 0, 11.2)), d * 0.86 + Vector((0, 0, 11.9))], [0.4, 0.34, 0.04], 0.16, (-d.y, d.x, 0))
    for k, (x, y, h, r) in enumerate(((0, 0, 1.35, 0.32), (0.36, 0.16, 0.85, 0.24), (-0.3, 0.26, 0.95, 0.24), (-0.08, -0.36, 0.8, 0.25), (0.3, -0.28, 0.6, 0.2))):
        p.lathe("Rune", [(r * 0.8, 0), (r, h * 0.55), (0.03, h)], (x, y, 10.55), turn(ry=x * 0.5, rx=-y * 0.5), sides=5)
    p.solid((1.9, 1.9, 1.5), (0, 0, 10.4))
    # a square dwarven bell
    b = bell("BellForge", [(0.22, 0.02), (0.72, -0.08), (0.86, -0.5), (0.94, -1.1), (1.2, -1.5), (1.24, -1.66), (1.08, -1.66), (0.76, -1.0)], (-2.95, 0, 9.12), sides=4, mat="Steel", band=((0.9, -0.62), (1.18, -1.42)))
    for a in range(4):
        m = turn(rz=a * math.pi / 2)
        b.prism("Gold", hammer(0.5), 0.1, frame(m @ Vector((0, -0.66, -1.42)), m @ Vector((1, 0, 0)), m @ Vector((0, 0.05, 1))))
    s, c, z = sign("SignForge", ((1.75, 9.1), (3.85, 9.1)))
    boat_mark(s, "Accent", c, z + 0.2, 0.6)


def post_moon():
    p = piece("PostMoon")
    # rock, rough and low
    rng = random.Random(4)
    for r, z0, z1, mat in ((1.55, 0, 0.7, "Stone"), (1.12, 0.6, 1.4, "Stone"), (0.7, 1.3, 1.85, "StoneB")):
        wob = [rng.uniform(0.84, 1.1) for _ in range(9)]
        p.lathe(mat, [(r, z0), (r * 1.02, (z0 + z1) / 2), (r * 0.84, z1)], sides=9, shape=lambda t, i, w=wob: w[int(t / math.tau * 9) % 9] * (1 + 0.05 * i))
    p.solid((2.7, 2.7, 0.7), (0, 0, 0.35))
    p.solid((1.9, 1.9, 1.2), (0, 0, 1.2))
    # rope with paper folds round the stone, the mark of a thing left alone
    p.lathe("Rope", [(1.16, 0.98), (1.28, 1.06), (1.16, 1.14)], sides=12, closed=True)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.62
        d = Vector((math.cos(a), math.sin(a), 0))
        t = Vector((-d.y, d.x, 0))
        p.prism("Parchment", [(-0.13, 0), (0.13, 0), (0.13, -0.2), (0.27, -0.2), (0.27, -0.42), (0.13, -0.42), (0.2, -0.62), (-0.06, -0.62), (-0.06, -0.3), (-0.13, -0.3)], 0.03, frame(d * 1.32 + Vector((0, 0, 1.06)), t, (0, 0, 1)))
    # the moon-blade, curved, edge to the water
    n = 9
    curve = lambda t: Vector((0.62 * math.sin(t * math.pi) - 0.1, 0, 1.6 + t * 7.0))
    p.blade("Steel", [curve(i / n) for i in range(n + 1)], [0.55, 0.78] + [0.9] * (n - 1), 0.3, (1, 0, 0), side=0.24)
    for y in (-1, 1):
        p.tube("Rune", [curve(0.14 + 0.78 * i / 11) + Vector((0.02, y * 0.14, 0)) for i in range(12)], 0.045, 4)
    p.solid((1.3, 0.4, 7.2), (0.25, 0, 5.2))
    # round guard, then the beam it carries, swept up at both ends
    p.lathe("Gold", [(1.0, 8.55), (1.08, 8.65), (1.0, 8.75)], sides=16)
    p.lathe("Accent", [(0.7, 8.45), (0.7, 8.85)], sides=12)
    beam_line = [(-4.5, 9.95), (-3.4, 9.5), (-1.8, 9.25), (0, 9.2), (1.8, 9.25), (3.4, 9.5), (4.5, 9.95)]
    for a, b in zip(beam_line, beam_line[1:]):
        p.beam("Frame", (a[0], 0, a[1]), (b[0], 0, b[1]), 0.62, 0.46, bevel=0.04)
        p.beam("Accent", (a[0], 0, a[1] + 0.32), (b[0], 0, b[1] + 0.32), 0.95, 0.2, bevel=0.03)
    for x in (-1, 1):
        p.box("Gold", (0.2, 0.74, 0.58), (x * 4.45, 0, 9.93), turn(ry=-x * 0.38))
    p.solid((6.8, 0.8, 0.8), (0, 0, 9.35))
    for x in (-1, 1):
        p.solid((1.4, 0.8, 0.8), (x * 3.95, 0, 9.78), turn(ry=-x * 0.38))
    # hilt with its wrapping, crescent on the end
    p.box("Parchment", (0.62, 0.42, 2.5), (0, 0, 10.75), bevel=0.1)
    for i in range(5):
        for y in (-1, 1):
            for a in (-1, 1):
                p.beam("Accent", (-0.33, y * 0.22, 10.75 - 1.05 + i * 0.48 + a * 0.24), (0.33, y * 0.22, 10.75 - 1.05 + i * 0.48 - a * 0.24), 0.08, 0.16, up=(0, 0, 1))
    p.box("Gold", (0.74, 0.54, 0.24), (0, 0, 12.05), bevel=0.05)
    p.prism("Gold", moved(crescent(0.95, bite=0.5), a=math.pi / 2), 0.24, frame((0, 0, 13.0), (1, 0, 0), (0, 0, 1)), bevel=0.04)
    p.lathe("Rune", [(0.03, -0.3), (0.26, 0), (0.03, 0.34)], (0, 0, 13.18), sides=6)
    p.solid((0.8, 0.6, 3.6), (0, 0, 11.4))
    # a tall temple bell with rows of studs, and the log that strikes it
    b = bell("BellMoon", [(0.14, 0.04), (0.5, -0.04), (0.64, -0.24), (0.7, -0.9), (0.76, -1.6), (0.82, -1.72), (0.68, -1.72), (0.55, -0.9)], (-2.85, 0, 9.2), band=((0.7, -0.92), (0.77, -1.5)))
    for z in (-0.9, -1.12):
        for k in range(12):
            a = k / 12 * math.tau
            b.lathe("Gold", [(0.06, 0), (0.02, 0.08)], (math.cos(a) * 0.67, math.sin(a) * 0.67, z), turn(rz=a) @ turn(ry=math.pi / 2), sides=5)
    s, c, z = sign("SignMoon", ((1.75, 9.05), (3.7, 9.35)))
    boat_mark(s, "Gold", c, z + 0.2, 0.6)


# ---------------------------------------------------------------- Moonmere's pier, one tile
TILE_WIDE, TILE_LONG = 12.6, 13.4


def pier():
    p = piece("PierDeck")
    rng = random.Random(134)
    # boards across the way, uneven ends
    n = 15
    step = TILE_LONG / n
    for i in range(n):
        y = -TILE_LONG / 2 + (i + 0.5) * step
        gap = 2.15 if abs(y) < 2.2 else 0
        ends = (-TILE_WIDE / 2 + rng.uniform(0, 0.22), TILE_WIDE / 2 - rng.uniform(0, 0.22))
        mat = "WoodB" if rng.random() < 0.35 else "Wood"
        if gap:
            gap = math.sqrt(max(0, 2.2 ** 2 - (abs(y) - step / 2) ** 2)) - 0.1 if abs(y) - step / 2 < 2.2 else 0
        for a, b in (((ends[0], -gap), (gap, ends[1])) if gap > 0.3 else ((ends[0], ends[1]),)):
            p.box(mat, (b - a, step - 0.07, 0.34), ((a + b) / 2, y, -0.17 - rng.choice((0, 0.012, 0.025))), bevel=0.03)
    # beams under it
    for x in (-4.9, 0, 4.9):
        p.box("Frame", (0.7, TILE_LONG, 0.7), (x, 0, -0.68))
    for y in (-4.6, 4.6):
        p.box("Frame", (TILE_WIDE + 0.9, 0.8, 0.8), (0, y, -1.4), bevel=0.08)
        for x in (-1, 1):
            lean = Vector((x * 0.6, 0, 0))
            p.tube("Frame", [Vector((x * 5.9, y, -0.1)), Vector((x * 5.9, y, -4)) + lean * 0.5, Vector((x * 5.9, y, -14)) + lean], [0.52, 0.56, 0.62], 9)
            p.lathe("Gold", [(0.6, -0.2), (0.6, 0.2)], (x * 5.92, y, -2.3), sides=9)
        for x in (-1, 1):
            p.beam("Frame", (x * 5.9, y, -1.8), (x * 1.2, y, -5.4), 0.34, 0.34, up=(0, 1, 0))
    # low kerb in two lengths, so there is a way through to a boat on either side
    for x in (-1, 1):
        for y in (-4.6, 4.6):
            p.box("Frame", (0.55, 3.7, 0.42), (x * 5.95, y, 0.36), bevel=0.08)
            for dy in (-1.4, 1.4):
                p.box("Frame", (0.5, 0.4, 0.2), (x * 5.95, y + dy, 0.08))
            p.lathe("Rope", [(0.36, -0.2), (0.4, 0), (0.36, 0.2)], (x * 5.95, y, 0.36), turn(rx=math.pi / 2), sides=8)
            p.solid((0.55, 3.7, 0.57), (x * 5.95, y, 0.285))
    p.solid((TILE_WIDE, TILE_LONG, 1.0), (0, 0, -0.5))
    for y in (-4.6, 4.6):
        for x in (-1, 1):
            p.solid((1.1, 1.1, 13), (x * 6.05, y, -7.5))
    # the round plate in each tile: the moon fills as you walk out to the boat
    for i, name in enumerate(("PierMoonNew", "PierMoonHalf", "PierMoonFull")):
        q = piece(name)
        top = Matrix.Translation((0, 0, 0))
        q.lathe("Frame", [(2.22, -0.36), (2.22, -0.02), (1.92, -0.02), (1.92, -0.36)], sides=28, closed=True)
        q.lathe("Accent", [(1.94, -0.36), (1.94, -0.05)], sides=28)
        q.lathe("Gold", [(1.86, -0.08), (1.86, 0), (1.74, 0), (1.74, -0.08)], sides=28, closed=True)
        if i == 0:
            q.prism("Gold", moved(crescent(1.3, bite=0.42, n=14), a=math.pi / 4), 0.1, Matrix.Translation((0, 0, -0.045)))
        elif i == 1:
            q.prism("Gold", moved(arc((0, 0), 1.3, math.pi / 2, math.pi * 1.5, 16), a=math.pi / 4), 0.1, Matrix.Translation((0, 0, -0.045)))
        else:
            q.prism("Gold", arc((0, 0), 1.3, 0, math.tau, 28)[:-1], 0.1, Matrix.Translation((0, 0, -0.045)))
        for k in range(12):
            a = k / 12 * math.tau
            q.prism("Rune", [(-0.05, 1.42), (0.05, 1.42), (0.05, 1.62), (-0.05, 1.62)], 0.05, turn(rz=a) @ Matrix.Translation((0, 0, -0.03)))


# ---------------------------------------------------------------- the ferryman's desk
def desk():
    p = piece("FerryDesk", loose=True)
    for x in (-1, 1):
        for y in (-1, 1):
            p.box("Frame", (0.3, 0.3, 3.0), (x * 1.35, y * 0.62, 1.5), bevel=0.05)
        p.box("Frame", (0.2, 1.3, 0.24), (x * 1.35, 0, 0.6))
        p.box("Wood", (0.14, 1.1, 1.5), (x * 1.35, 0, 2.1))
    p.box("Frame", (2.6, 0.2, 0.24), (0, 0.55, 0.6))
    for k in range(5):
        p.box("Wood", (0.5, 0.14, 1.9), (-1.02 + k * 0.51, -0.6, 2.0), bevel=0.03)
    p.box("Frame", (3.0, 0.3, 0.26), (0, -0.62, 1.02), bevel=0.04)
    p.box("Frame", (3.3, 1.75, 0.24), (0, 0, 3.05), bevel=0.05)
    top = turn(rx=0.2)
    p.box("Wood", (3.1, 1.6, 0.2), (0, 0.02, 3.32), top, bevel=0.04)
    p.box("Frame", (3.1, 0.14, 0.3), (0, 0.82, 3.52), top)
    # runner in the homeland's cloth, with the ferry's mark
    p.box("Cloth", (1.5, 0.05, 1.5), (0, -0.74, 2.35))
    p.box("Cloth", (1.5, 1.62, 0.05), (0, 0.0, 3.44), top)
    p.prism("Cloth", [(-0.75, 1.62), (0, 1.2), (0.75, 1.62)], 0.05, frame((0, -0.74, 0), (1, 0, 0), (0, 0, 1)))
    f = PIECES["FerryDesk"]
    boat_mark(f, "Gold", 0, 2.3, 0.52, y=-0.79)
    p.solid((3.3, 1.75, 3.5), (0, 0, 1.75))

    p = piece("FerryLedger", loose=True)
    for x in (-1, 1):
        p.box("Trim", (0.86, 1.2, 0.05), (x * 0.43, 0, 0.03), turn(ry=x * 0.05))
        p.box("Parchment", (0.76, 1.08, 0.14), (x * 0.41, 0, 0.12), turn(ry=x * 0.1), bevel=0.03)
        for k in range(5):
            p.box("Iron", (0.5, 0.035, 0.02), (x * 0.41, 0.34 - k * 0.16, 0.195), turn(ry=x * 0.1))
    p.tube("Steel", [(0.75, -0.3, 0.24), (1.05, 0.1, 0.5), (1.12, 0.4, 0.95)], [0.02, 0.04, 0.02], 5)

    p = piece("FerryStool", loose=True)
    p.lathe("Wood", [(0.78, 1.55), (0.84, 1.65), (0.78, 1.78)], sides=12)
    for k in range(3):
        a = k / 3 * math.tau + 0.3
        p.beam("Frame", (math.cos(a) * 0.45, math.sin(a) * 0.45, 1.6), (math.cos(a) * 0.72, math.sin(a) * 0.72, 0.0), 0.2, 0.2)
    p.lathe("Frame", [(0.52, 0.62), (0.6, 0.62), (0.6, 0.76), (0.52, 0.76)], sides=9, closed=True)
    p.solid((1.45, 1.45, 1.78), (0, 0, 0.89))

    p = piece("FerryCrook", loose=True)
    p.lathe("Iron", [(0.62, 0), (0.62, 0.12), (0.2, 0.3), (0.12, 0.6)], sides=8)
    p.tube("Frame", [(0, 0, 0.3), (0, 0, 4.0), (0, 0, 6.8), (0.1, 0, 7.5), (0.55, 0, 7.9), (1.05, 0, 7.75), (1.2, 0, 7.35)], [0.17, 0.15, 0.13, 0.12, 0.11, 0.1, 0.07], 8)
    p.lathe("Gold", [(0.2, 6.5), (0.2, 6.75)], sides=8)
    p.solid((0.4, 0.4, 7.6), (0, 0, 3.8))
    p.solid((1.0, 1.0, 0.3), (0, 0, 0.15))


for home in ("aster", "elder", "forge", "moon"):
    PALETTES[home]["WoodB"] = (tuple(round(c * 0.86) for c in PALETTES[home]["Wood"][0]), PALETTES[home]["Wood"][1])
hull(), deck(), benches(), sword(), rig(), sail(), wheel(), pennant(), small()
post_aster(), post_elder(), post_forge(), post_moon(), pier(), desk()

HOMES = {n: h for h, k in (("aster", "Aster"), ("elder", "Elder"), ("forge", "Forge"), ("moon", "Moon")) for n in PIECES if n.endswith(k)}
HOMES.update({n: "moon" for n in PIECES if n.startswith("Pier")})


def meshes(p):
    """one mesh per material, faces turned outwards"""
    out = {}
    for mat, (verts, faces) in p.mats.items():
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in verts]
        for f in faces:
            bm.faces.new([vs[i] for i in f])
        bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges[:])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        me = bpy.data.meshes.new("%s__%s" % (p.name, mat))
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(38))
        out[mat] = me
    return out


MESHES = {n: meshes(p) for n, p in PIECES.items()}
exec(open(os.path.join(HERE, "ferry_out.py"), encoding="utf-8").read(), globals())
