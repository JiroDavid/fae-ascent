"""The forest round the Redroot sample, laid out from pieces of the two uploaded kits (Redroot and Warden): no new
meshes. Writes the forest, ground, glades, shafts and cool mist into src/shared/Data/RedrootSample.luau between two
markers and leaves everything else, the typed ids included, as it is.
python3 art/redroot_forest.py
Everything here is in Roblox studs local to the sample's middle: the walk-in comes from -z, the mound is at +z."""

import math
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "src", "shared", "Data")
BEGIN, END = "\t-- forest: begin (art/redroot_forest.py)", "\t-- forest: end"

MOUND = (-1.0, 20.0)
# the way in: from the open lab, round a bend, so the clearing shows late
PATH = [(-58, -108), (-36, -94), (-22, -74), (-8, -57), (2, -45), (3, -37), (2, -29)]
PATH_HALF = 7.0
# open ground for a fight, 24 studs across, each with a way in from the clearing
GLADES = [("west", 45.0, -6.0), ("east", -45.0, 6.0), ("south", 25.0, -43.0)]
GLADE_R = 12.0
# trunk or stems, at scale 1
FOOT = {"Thicket": 10.0, "ThicketRed": 10.0, "ElderA": 4.0, "ElderB": 4.0, "FarTree": 3.0, "FarDead": 3.0, "DeadRed": 4.0, "Stump": 4.0,
        "SickTree": 3.5, "DeadTreeB": 4.0, "RootKnot": 4.0, "VeinRunB": 3.0, "VeinRunC": 2.0, "TuftA": 1.0, "GrassA": 1.0, "GrassB": 1.0, "GrassC": 1.0}
WARDEN = {"Thicket", "ThicketRed", "ElderA", "ElderB", "FarTree", "FarDead", "DeadRed", "Stump"}


def to_line(x, z, line):
    best = 1e9
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        dx, dz = bx - ax, bz - az
        t = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
        best = min(best, math.hypot(x - ax - dx * t, z - az - dz * t))
    return best


def square(x, z):
    """how far out, round a rounded square the shape of the sample"""
    return (abs(x) ** 4 + abs(z) ** 4) ** 0.25


def clear(x, z, foot):
    if to_line(x, z, PATH) < PATH_HALF + foot:
        return False
    for _, gx, gz in GLADES:
        if math.hypot(x - gx, z - gz) < GLADE_R + foot * 0.8:
            return False
        near = square(gx, gz)
        if to_line(x, z, [(gx, gz), (gx * 26 / near, gz * 26 / near)]) < 5.0 + foot * 0.6:
            return False
    return abs(x) > 30 + foot * 0.4 or abs(z) > 30 + foot * 0.4


def layout():
    """(piece, x, y, z, yaw, scale, tilt x, tilt z, layer): layer 1 is near (shadows, solid trunks), 2 and 3 are not"""
    r = random.Random(4021)
    out = []

    def twin(name, x, z, yaw, s):
        """the same piece close by, turned and sized alike"""
        for n, x2, _, z2, yaw2, s2, *_ in out:
            if n == name and math.hypot(x - x2, z - z2) < 26:
                if abs((yaw - yaw2 + math.pi) % math.tau - math.pi) < 0.9 and abs(s - s2) < 0.16:
                    return True
        return False

    def put(names, x, z, lo, hi, layer, tilt=0.05, spacing=0.0):
        name = r.choice(names)
        for _ in range(8):
            s, yaw = r.uniform(lo, hi), r.uniform(0, math.tau)
            if not twin(name, x, z, yaw, s):
                break
        if not clear(x, z, FOOT[name] * s):
            return False
        if spacing and any(o[8] == layer and o[0] == name and math.hypot(x - o[1], z - o[3]) < spacing for o in out):
            return False
        out.append((name, x, -0.3, z, yaw, s, r.uniform(-tilt, tilt), r.uniform(-tilt, tilt), layer))
        return True

    def band(inner, outer, step):
        """points in a band round the sample, a jittered walk so no two rows line up"""
        mid = (inner + outer) / 2
        n = int(math.tau * mid * 1.08 / step)
        for k in range(n):
            a = (k + r.uniform(-0.3, 0.3)) / n * math.tau
            c, s = math.cos(a), math.sin(a)
            d = r.uniform(inner, outer) / square(c, s)
            yield c * d, s * d

    # the side of the mound is red and dead, the side you come from only sickening
    def red(z):
        return z + r.uniform(-12, 12) > 14

    # near: the wall of leaves at head height, trunks and fallen ones in front of it
    for x, z in band(38, 44, 9.0):
        put(("ThicketRed", "Thicket") if red(z) else ("Thicket",), x, z, 0.65, 0.95, 1)
    for x, z in band(33, 41, 11.0):
        put(("DeadRed", "Stump", "Stump") if red(z) else ("Stump", "SickTree", "Stump"), x, z, 0.5, 0.85, 1, 0.09)
    # middle: the big trees whose crowns close the sky, but for the hole over the mound
    for x, z in band(46, 56, 17.0):
        put(("ElderA", "ElderB"), x, z, 0.6, 0.95, 2, 0.05)
    for x, z in band(49, 58, 12.0):
        put(("ThicketRed", "Thicket", "Thicket") if red(z) else ("Thicket",), x, z, 1.15, 1.6, 2)
    # far: cheap, tall, staggered
    for x, z in band(64, 70, 17.0):
        put(("Thicket",), x, z, 1.8, 2.3, 3)
    for x, z in band(70, 80, 15.0):
        put(("FarDead", "FarTree", "FarTree") if z > 40 else ("FarTree",), x, z, 0.8, 1.25, 3)
    for x, z in band(80, 88, 23.0):
        put(("Thicket",), x, z, 2.3, 2.9, 3)
    # the walk-in has walls of its own where it leaves the ring
    for (ax, az), (bx, bz) in zip(PATH, PATH[1:]):
        length = math.hypot(bx - ax, bz - az)
        nx, nz = -(bz - az) / length, (bx - ax) / length
        for k in range(int(length / 8) + 1):
            t = (k + r.uniform(0.2, 0.8)) / (int(length / 8) + 1)
            px, pz = ax + (bx - ax) * t, az + (bz - az) * t
            for side in (-1, 1):
                off = side * r.uniform(15, 19)
                if square(px + nx * off, pz + nz * off) > 40:
                    put(("Thicket",), px + nx * off, pz + nz * off, 0.7, 1.05, 1)
                    off = side * r.uniform(24, 31)
                    put(("Thicket", "Thicket", "ElderB"), px + nx * off, pz + nz * off, 0.8, 1.1, 2)
    # the floor: the square edge of the sample's own ground is buried under roots and grass
    grass = 0
    for _ in range(3000):
        if grass >= 150:
            break
        x, z = r.uniform(-46, 46), r.uniform(-52, 46)
        if not 28 < max(abs(x), abs(z)) < 44 or to_line(x, z, PATH) < 4:
            continue
        out.append((r.choice(("GrassA", "GrassB", "GrassC", "GrassB")), x, -0.1, z, r.uniform(0, math.tau), r.uniform(0.7, 1.35), 0.0, 0.0, 2))
        grass += 1
    for x, z in band(31, 35, 13.0):
        if to_line(x, z, PATH) > 9:
            name = r.choice(("RootKnot", "VeinRunB", "VeinRunC", "RootKnot")) if z > -6 else r.choice(("VeinRunC", "TuftA"))
            out.append((name, x, -0.2, z, r.uniform(0, math.tau), r.uniform(0.6, 1.1), 0.0, 0.0, 2))
    return out


# soft cool light through the crown hole: from x, y, z, to x, y, z, width at the top, at the foot
SHAFTS = [(12, 62, 0, -12, 0, 12, 3, 9), (16, 60, 14, 7, 0, 24, 2, 7), (-4, 66, -12, -15, 0, -1, 2.5, 8), (6, 64, 30, -9, 0, 33, 1.5, 5), (20, 58, -8, 10, 0, -2, 1.5, 6)]
# banks of cool mist between the near wall and the far one: x, y, z, size x, y, z
MIST = [(round(52 * math.cos(a) / square(math.cos(a), math.sin(a)), 1), 3, round(52 * math.sin(a) / square(math.cos(a), math.sin(a)), 1), 22, 4, 22)
        for a in (k / 10 * math.tau + 0.2 for k in range(10))]
# the forest floor under all of it: centre x, z, size x, z (top a hair over the lab's plain)
GROUND = (-8, -12, 204, 216)


def num(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def rows(items):
    return "\n".join("\t\t{ " + ", ".join(num(v) for v in item) + " }," for item in items)


def write():
    items = layout()
    text = [BEGIN, "\t-- kit (\"W\" is the Warden's), piece, x, y, z, yaw, scale, tilt x, tilt z, layer (1 near: shadows and trunks)", "\tforest = {"]
    for name, x, y, z, yaw, s, tx, tz, layer in items:
        kit = "W" if name in WARDEN else "R"
        text.append(f'\t\t{{ "{kit}", "{name}", {x:.2f}, {y:.2f}, {z:.2f}, {yaw:.3f}, {s:.2f}, {tx:.3f}, {tz:.3f}, {layer} }},')
    text += ["\t},", "\t-- centre x, z, size x, z of the forest floor", f"\tground = {{ {', '.join(map(str, GROUND))} }},",
             "\t-- open fighting ground: x, z, radius", "\tglades = {", *[f"\t\t{n} = {{ {num(x)}, {num(z)}, {num(GLADE_R)} }}," for n, x, z in GLADES], "\t},",
             "\t-- light shafts: from x, y, z, to x, y, z, width top, width foot", "\tshafts = {", rows(SHAFTS), "\t},",
             "\t-- cool mist between the layers: x, y, z, size", "\tcool = {", rows(MIST), "\t},", END]
    path = os.path.join(DATA, "RedrootSample.luau")
    data = open(path).read()
    if BEGIN in data:
        data = data[: data.index(BEGIN)] + data[data.index(END) + len(END) + 1:]
    cut = data.rindex("\n}")
    data = data[: cut + 1] + "\n".join(text) + "\n" + data[cut + 1:]
    open(path, "w", newline="\n").write(data)
    return items


# ---------------------------------------------------------------- what it costs

def meshes():
    """(piece, is the Warden's) -> [(mesh name, triangles)] as the data files have them"""
    out = {}
    for file, warden in (("RedrootSample", False), ("WardenSample", True)):
        data = open(os.path.join(DATA, file + ".luau")).read()
        # the new crowns replace leaf meshes, they do not add to them: count the kit as first uploaded
        data = data.split("\t-- leaves: begin")[0]
        for found in re.finditer(r'name = "(\w+)",\s*set = .*?tris = (\d+)', data, re.S):
            full, tris = found.group(1), int(found.group(2))
            piece = full.split("_")[0]
            out.setdefault((piece[1:] if warden else piece, warden), []).append((full, tris))
    return out


def cost(items):
    table = meshes()
    data = open(os.path.join(DATA, "RedrootSample.luau")).read()
    placed = re.findall(r'\{ "(\w+)", [^}]*\}', data[data.index("place = {"):data.index("lights = {")])

    def total(parts):
        return sum(t for _, t in parts)

    base = [table[n, False] for n in placed]
    casts = sum(total(table[n, False]) for n in placed if not n.startswith(("Grass", "Cilia", "Ground")))
    before = (sum(map(total, base)), sum(map(len, base)), casts, {m for p in base for m, _ in p})
    add = [(table[o[0], o[0] in WARDEN], o) for o in items]
    tris = sum(total(p) for p, _ in add)
    parts = sum(len(p) for p, _ in add)
    shadow = sum(total(p) for p, o in add if o[8] == 1)
    unique = before[3] | {m for p, _ in add for m, _ in p}
    print(f"before: {before[0]} triangles, {before[1]} mesh parts, {before[2]} triangles casting shadows, {len(before[3])} different meshes")
    print(f"after: {before[0] + tris} triangles, {before[1] + parts} mesh parts, {before[2] + shadow} triangles casting shadows, {len(unique)} different meshes")
    for layer in (1, 2, 3):
        here = [(p, o) for p, o in add if o[8] == layer]
        print(f"  layer {layer}: {len(here)} pieces, {sum(len(p) for p, _ in here)} parts, {sum(total(p) for p, _ in here)} triangles")


if __name__ == "__main__":
    cost(write())
