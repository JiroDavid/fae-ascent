"""SWORD x MAGIC test street (out/theme.fbx, insert at the world origin): Main Street from the tavern to the inn, plus the
smithy and armoury. Every item is its own mesh, Theme_<Kind>_<nn>, with its glowing part in Theme_<Kind>_<nn>_Glow.
By roof colour: orange = crossed blades over the door and sword finials; teal = crystal finials and door runes;
terracotta = a hanging emblem sign; brown = nothing. Along the street: banner poles with the sword-and-star emblem.
blender.exe -b --factory-startup --python art/build.py -- theme
With "city" (build.py -- themecity) it dresses every other Aster building the same way, finding each front door from
AsterGardenData.doors, and lines Harbour Road with banner poles (out/themecity.fbx, Theme pieces named ThemeCity_*)."""
import json
import sys
import math
import random
import re

from mathutils.bvhtree import BVHTree

ART = r"E:\Roblox Games\anime-fighter\art"
exec(open(ART + r"\dground_lib.py").read(), globals())

LAY = json.load(open(ART + r"\plan\foundation_layout.json"))
PARTS = re.compile(r"^(.*?)_(Stone|Body|Roof|Counter|Station)")
CITY = "city" in sys.argv
SETS = ("social", "civic", "smallshops", "craft", "eastfill1", "eastfill2", "eastfill3", "eastfill4", "eastfill5",
        "rows1", "rows2", "rows3", "rows4", "rows5", "harbourset") + (("housesa", "housesb", "dtowers", "highset") if CITY else ())
FAMILY = {"teal": CITY_TEAL + CITY_TEAL_DARK, "orange": CITY_ORANGE, "terra": CITY_TERRA, "brown": CITY_TIMBER + CITY_TIMBER_DARK}
SWATCH = [(k, Vector(hexc(c)[:3])) for k, codes in FAMILY.items() for c in codes]
ORANGE_SHIELD = tints(*CITY_ORANGE)[1]
STREET = next(s for s in LAY["streets"] if s["name"] == "Main Street")
POLE_STREET = next(s for s in LAY["streets"] if s["name"] == ("Harbour Road" if CITY else "Main Street"))


def read_doors():
    """Front doors from the garden data (Roblox x, z, facing x, z) turned into Blender (x, y, out x, out y)."""
    text = open(ART + r"\..\src\server\Map\AsterGardenData.luau").read()
    block = text[text.index("doors = {"):]
    rows = re.findall(r"\{ (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+), (-?[\d.]+) \}", block)
    return [(-float(x), float(z), -float(fx), float(fz)) for x, z, fx, fz, _ in rows]


DOORS = read_doors() if CITY else []
X_FROM, X_TO = 215.0, 720.0
ALSO = ("Smithy", "Armoury")


def load(blend):
    with bpy.data.libraries.load(ART + "\\out\\" + blend + "_baked.blend") as (src, dst):
        dst.objects = src.objects
    return [o for o in dst.objects if o is not None and o.type == "MESH"]


def bvh(objs):
    verts, tris = [], []
    for o in objs:
        base = len(verts)
        verts += [o.matrix_world @ v.co for v in o.data.vertices]
        tris += [[base + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, tris)


def near_street(x, y):
    best = None
    for a, b in zip(STREET["pts"], STREET["pts"][1:]):
        ax, ay, bx, by = a[0], a[1], b[0], b[1]
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0)))
        px, py = ax + t * dx, ay + t * dy
        d = math.hypot(x - px, y - py)
        if best is None or d < best[0]:
            best = (d, px, py)
    return best


GROUND = bvh([o for o in load("foundation") if not o.name.startswith(("AsterPlots", "AsterTrim", "AsterWall"))])


def ground(x, y):
    hit = GROUND.ray_cast(Vector((x, y, 190.0)), Vector((0, 0, -1)))[0]
    return None if hit is None else hit.z


BUILDINGS, OTHERS = {}, []
for blend in SETS:
    for o in load(blend):
        m = PARTS.match(o.name)
        if m:
            BUILDINGS.setdefault(m.group(1), []).append(o)
for blend in ("dgreen", "dground"):
    OTHERS += load(blend)
STREET_STUFF = bvh(OTHERS + [o for objs in BUILDINGS.values() for o in objs])

COUNT, MADE = {}, []
WALLBOX = []
for _objs in BUILDINGS.values():
    _pts = [o.matrix_world @ v.co for o in _objs if not any(t in o.name for t in ("_Roof", "_Props", "_Glow", "_NPC"))
            for v in o.data.vertices]
    if _pts:
        WALLBOX.append((min(q.x for q in _pts) + 0.25, min(q.y for q in _pts) + 0.25, min(q.z for q in _pts),
                        max(q.x for q in _pts) - 0.25, max(q.y for q in _pts) - 0.25, max(q.z for q in _pts)))


def buried(q):
    """True when a point lies inside some building's walls: an item there would hang indoors."""
    return CITY and any(b[0] < q.x < b[3] and b[1] < q.y < b[4] and b[2] < q.z < b[5] for b in WALLBOX)
MAGIC_TRADES = ("Runecarver", "CrystalCutter", "Mage", "Scholar", "Archivist", "Healer", "Jeweller", "Glasscutter",
                "Lampmaker", "Mapmaker", "Bookbinder", "Midwife", "Herbseller", "Herbalist", "Scribe", "Clockmaker")
SWORD_TRADES = ("Guard", "Swordpolisher", "Mercenary", "Adventurer", "SmithWidow", "Fletcher", "Watchman", "Locksmith",
                "Saddler", "Tanner", "Captain", "Stables", "Bellfounder")


def sign_style(name):
    """Magic trades hang a navy board with a star and a crystal, sword trades a wine board with crossed blades,
    every other shop the city's own timber board with the sword and star."""
    if any(t in name for t in MAGIC_TRADES):
        return "magic"
    if any(t in name for t in SWORD_TRADES):
        return "sword"
    return "city"


def item(kind):
    COUNT[kind] = COUNT.get(kind, 0) + 1
    name = f"{'ThemeCity' if CITY else 'Theme'}_{kind}_{COUNT[kind]:02d}"
    g, glow = Group(name), Group(name + "_Glow")
    MADE.extend((g, glow))
    return g, glow


def sword(g, base, tip, width):
    """Blade from the guard up to the tip, with guard, grip and pommel below the base."""
    base, tip = Vector(base), Vector(tip)
    d = (tip - base).normalized()
    side = d.cross(Vector((0, 1, 0) if abs(d.y) < 0.9 else (1, 0, 0))).normalized()
    length = (tip - base).length
    beam(g, base, base + d * length * 0.86, width, width * 0.35, STONE[2], side)
    beam(g, base + d * length * 0.86, tip, width * 0.55, width * 0.25, STONE[2], side)
    beam(g, base - side * width * 1.9, base + side * width * 1.9, width * 0.6, width * 0.7, GOLD, d)
    beam(g, base - d * length * 0.24, base, width * 0.55, width * 0.55, TIMBER_D[0], side)
    blob(g, base - d * length * 0.27, width * 0.45, GOLD, 1.0, 1)


def plane_box(g, origin, right, out, u, v, w, size, colour):
    """A box in facade coordinates: u along the wall, v out from it, w up."""
    c = origin + right * u + out * v + Vector((0, 0, w))
    yaw = math.atan2(right.y, right.x)
    box(g, c, size, colour, yaw)


dress = random.Random(77)
chosen = {}
for name, objs in sorted(BUILDINGS.items()):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    mid = (lo + hi) / 2
    dist, sx, sy = near_street(mid.x, mid.y)
    reach = math.hypot(hi.x - lo.x, hi.y - lo.y) / 2
    on_test_street = name in ALSO or (X_FROM < mid.x < X_TO and dist < STREET["w"] / 2 + reach + 8)
    if on_test_street == CITY:
        continue
    door = None
    if CITY:
        near = [d for d in DOORS if lo.x - 14 < d[0] < hi.x + 14 and lo.y - 14 < d[1] < hi.y + 14]
        if near:
            door = min(near, key=lambda d: math.hypot(d[0] - mid.x, d[1] - mid.y))
    votes = {}
    roofs = [o for o in objs if "_Roof" in o.name]
    for o in roofs:
        attr = o.data.color_attributes["col"]
        for poly in o.data.polygons:
            c = Vector(attr.data[poly.loop_indices[0]].color[:3])
            family = min(SWATCH, key=lambda s: (s[1] - c).length)[0]
            votes[family] = votes.get(family, 0) + poly.area
    if not votes:
        continue
    family = "orange" if name in ALSO else max(votes, key=votes.get)  # sword trades get the swordsman style
    if CITY and name == "Barracks":
        family = "orange"
    # in the city pass only trades and public buildings hang a sign; plain houses (the EF filler) stay bare
    if CITY and family == "terra" and name.startswith("EF"):
        continue
    chosen[name] = family
    if family == "brown":
        continue
    if name in ALSO and not CITY:
        # these two front Forge Lane, not Main Street
        sx, sy = mid.x, mid.y + 90.0
    out = Vector((sx - mid.x, sy - mid.y, 0)).normalized()
    if CITY and door is None:
        hit = None
    elif CITY:
        out = Vector((door[2], door[3], 0)).normalized()
        # the door lists do not agree on which way they face; a front door always faces away from its building
        if (door[0] - mid.x) * out.x + (door[1] - mid.y) * out.y < 0:
            out = -out
    # buildings stand square to their own axes, so snap the approach to the wall that faces the street
    if CITY:
        # only the outer shell: a ray through a window must not land on the furniture or the inner walls
        inner = ("_Roof", "Interior", "_Props", "_Counter", "_Seat", "_NPC", "_Bed", "_Glow", "_Station")
        walls = bvh([o for o in objs if not any(t in o.name for t in inner)])
    else:
        walls = bvh([o for o in objs if "_Roof" not in o.name])
    if CITY and door is not None:
        floor = ground(door[0] + out.x * 3, door[1] + out.y * 3)
        floor = lo.z if floor is None else max(floor, lo.z)
        side = Vector((-out.y, out.x, 0))
        hit, normal = None, None
        # several rays round the door; the outermost hit is the facade, whatever openings the others went through
        for dz in (4.0, 9.0, 11.5, 14.0):
            for du in (-5.0, -2.5, 0.0, 2.5, 5.0):
                start = Vector((door[0], door[1], floor + dz)) + side * du + out * 14
                h, nrm, _, _ = walls.ray_cast(start, -out)
                if h is not None and (hit is None or (h - start).length < (hit - hit_start).length - 0.05):
                    hit, normal, hit_start = h, nrm, start
        if hit is not None:
            # keep the item on the door's own line, at the facade depth the outermost ray found
            depth = (hit - Vector((door[0], door[1], hit.z))).dot(out)
            hit = Vector((door[0], door[1], floor + 11.5)) + out * depth
    elif CITY:
        hit, normal, floor = None, None, lo.z
    else:
        floor = ground(mid.x + out.x * (reach + 6), mid.y + out.y * (reach + 6))
        floor = lo.z if floor is None else max(floor, lo.z)
        hit, normal, _, _ = walls.ray_cast(Vector((mid.x, mid.y, floor + 11.5)) + out * (reach + 12), -out)
    if hit is not None:
        n = Vector((normal.x, normal.y, 0))
        if n.length > 0.5:
            n.normalize()
            out = n if n.dot(out) > 0 else -n
            if CITY:
                hit = Vector((door[0], door[1], hit.z)) + out * (hit - Vector((door[0], door[1], hit.z))).dot(out)
            else:
                hit2 = walls.ray_cast(hit + out * 10, -out)[0]
                hit = hit2 or hit
        right = Vector((-out.y, out.x, 0))
        o0 = Vector((hit.x, hit.y, floor))
        u = None
        if buried(o0 + out * 1.0 + Vector((0, 0, 11.5))):
            pass
        elif family == "orange":
            g, _ = item("Blades")
            c = o0 + out * 0.55 + Vector((0, 0, 11.5))
            for s in (-1, 1):
                sword(g, c + right * s * 1.7 + Vector((0, 0, -1.7)), c - right * s * 2.2 + Vector((0, 0, 2.2)), 0.5)
                c = c + out * 0.14
            plane_box(g, o0, right, out, 0, 0.45, 11.5, (1.6, 0.4, 1.6), ORANGE_SHIELD)
        elif family == "teal":
            g, glow = item("Runes")
            for s in (-1, 1):
                plane_box(g, o0, right, out, s * 4.4, 0.35, 7.0, (1.3, 0.4, 5.2), STONE_D[1])
                for k in range(3):
                    crystal(glow, tuple(o0 + right * s * 4.4 + out * 0.65 + Vector((0, 0, 5.4 + k * 1.6))), 0.34, 0.8, TEAL[1], 0.0, 4)
        else:
            u = 4.6 if dress.random() < 0.5 else -4.6
            if buried(o0 + right * u + out * 1.6 + Vector((0, 0, 9.0))):
                u = -u
            if buried(o0 + right * u + out * 1.6 + Vector((0, 0, 9.0))):
                u = None
        if family not in ("orange", "teal") and u is not None:
            g, glow = item("Sign")
            a = o0 + right * u + Vector((0, 0, 10.6))
            beam(g, a, a + out * 2.6, 0.22, 0.22, IRON)
            beam(g, a + Vector((0, 0, -1.1)), a + out * 1.3, 0.16, 0.16, IRON)
            yaw = math.atan2(out.y, out.x)
            style = sign_style(name) if CITY else "city"
            board = {"magic": NAVY, "sword": WINE, "city": TIMBER[1]}[style]
            box(g, a + out * 1.6 + Vector((0, 0, -1.55)), (1.9, 0.22, 2.1), board, yaw)
            box(g, a + out * 1.6 + Vector((0, 0, -0.45)), (2.05, 0.28, 0.16), GOLD, yaw)
            box(g, a + out * 1.6 + Vector((0, 0, -2.65)), (2.05, 0.28, 0.16), GOLD, yaw)
            for s in (-1, 1):
                face = a + out * 1.6 + right * s * 0.16 + Vector((0, 0, -1.55))
                if style == "magic":
                    star(g, tuple(face + Vector((0, 0, 0.1))), 0.75, 0.3, 0.1, GOLD, 8, math.atan2(right.y, right.x))
                    crystal(glow, tuple(face + right * s * 0.1 + Vector((0, 0, -0.25))), 0.2, 0.75, TEAL[1], 0.0, 4)
                elif style == "sword":
                    for t in (-1, 1):
                        sword(g, face + out * t * 0.5 + Vector((0, 0, -0.6)), face - out * t * 0.5 + Vector((0, 0, 0.75)), 0.18)
                else:
                    sword(g, face + Vector((0, 0, -0.35)), face + Vector((0, 0, 0.95)), 0.2)
                    star(g, tuple(face + Vector((0, 0, 0.2))), 0.55, 0.22, 0.1, GOLD, 4, math.atan2(right.y, right.x))
    if family in ("orange", "teal"):
        tops = sorted((o.matrix_world @ v.co for o in roofs for v in o.data.vertices), key=lambda p: -p.z)
        spots = []
        for p in tops:
            if len(spots) == 2 or p.z < tops[0].z - 9:
                break
            if all(math.hypot(p.x - q.x, p.y - q.y) > 8 for q in spots):
                spots.append(p)
        for p in spots:
            g, glow = item("Finial")
            revolve(g, [(0, -0.4), (0.55, -0.4), (0.3, 0.5), (0.14, 1.1), (0, 1.1)], GOLD, 8, p.x, p.y, p.z)
            if family == "teal":
                crystal(glow, (p.x, p.y, p.z + 2.1), 0.6, 2.2, TEAL[1])
            else:
                sword(g, (p.x, p.y, p.z + 1.9), (p.x, p.y, p.z + 4.6), 0.34)

# banner poles down both sides of the street
walked, next_at, side, k = 0.0, 20.0, 1, 0
for a, b in zip(POLE_STREET["pts"], POLE_STREET["pts"][1:]):
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    step = (b - a).length
    walked += step
    if not (CITY or X_FROM < b.x < X_TO) or walked < next_at or step < 1e-3:
        continue
    d = (b - a).normalized()
    across = Vector((-d.y, d.x, 0))
    for side in (-1, 1):
        for extra in (-2.5, -4.5, -0.8):
            p = b + across * side * (POLE_STREET["w"] / 2 + extra)
            z = ground(p.x, p.y)
            if z is None:
                continue
            probe = Vector((p.x, p.y, z + 7))
            near = STREET_STUFF.find_nearest(probe, 2.6)[0]
            if near is not None:
                continue
            g, glow = item("BannerPole")
            yaw = math.atan2(across.y, across.x)
            revolve(g, [(0, -0.6), (1.0, -0.6), (0.8, 0.6), (0.35, 0.8), (0.28, 12.6), (0, 12.6)], IRON, 8, p.x, p.y, z)
            arm = -across * side
            beam(g, (p.x, p.y, z + 12.0), Vector((p.x, p.y, z + 12.0)) + arm * 3.2, 0.25, 0.25, IRON)
            mid = Vector((p.x, p.y, z + 9.0)) + arm * 1.75
            # the harbour road alternates the magic navy with the swordsmen's wine, the two halves of the city
            box(g, mid, (2.6, 0.18, 5.6), WINE if CITY and k % 2 else NAVY, yaw)
            k += 1
            box(g, mid + Vector((0, 0, 2.9)), (2.8, 0.3, 0.3), GOLD, yaw)
            box(g, mid + Vector((0, 0, -2.9)), (2.8, 0.26, 0.26), GOLD, yaw)
            for s in (-1, 1):
                face = mid + d * s * 0.16
                sword(g, face + Vector((0, 0, -0.9)), face + Vector((0, 0, 2.0)), 0.34)
                star(g, tuple(face + Vector((0, 0, 0.2))), 1.0, 0.4, 0.12, GOLD, 4, math.atan2(d.y, d.x))
            crystal(glow, (p.x, p.y, z + 13.6), 0.55, 1.9, TEAL[1])
            break
    next_at = walked + 55.0

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
coll = bpy.data.collections.get("fae_kit") or bpy.data.collections.new("fae_kit")
if coll.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(coll)
made = 0
for g in MADE:
    if not g.bm.faces:
        g.bm.free()
        continue
    bmesh.ops.recalc_face_normals(g.bm, faces=g.bm.faces[:])
    me = bpy.data.meshes.new(g.name)
    g.bm.to_mesh(me)
    g.bm.free()
    coll.objects.link(bpy.data.objects.new(g.name, me))
    made += 1
print("THEME buildings", {k: v for k, v in chosen.items()})
print("THEME items", COUNT, "meshes", made)
SOLIDS = None
