"""Elderwood street buildings: four enterable types that break up the house rows.
EShop (living-tree shopfront: a tree grows out of its back corner, striped leaf awning, goods out front, counter, loft),
ETerrace (three storeys with an outside stair to its own upper door), EBellTower (square landmark with stacked flights
to an open bell deck), EHerbHall (herbalist's hall with double doors, hoist and drying loft).
The masonry and interiors come from the Forge generators in art/parts/forge_buildings.py; here they are re-dressed in
the Elderwood materials (pale ashlar, teal cloth, living bark) and grown over with roots, vines, moss and elven lanterns.
"""
import math, random
from mathutils import Vector

ES_MATMAP = [("Coals", "Glow"), ("Magma", "Glow"), ("Ember", "Glow"), ("Crystal", "Rune"), ("Ash", "StoneDark"),
             ("BasaltLight", "StoneDark"), ("Basalt", "RockDark"), ("ClothBlue", "ClothRed")]
ES_PROPMAP = {"FIngots": "EPCrate", "FRack": "EPBarrel", "FCart": "EPBasket", "FBrazierLow": "EPLamp", "FAnvil": "EPChest",
              "FCoal": "EPBasket", "FGrind": "EPBarrel", "FTrough": "EPPlant"}


def es_rename(p, name):
    old = p.name
    p.name = name
    COLLIDERS[name] = COLLIDERS.pop(old, [])
    p.col = COLLIDERS[name]
    MARKS[name] = MARKS.pop(old, [])
    p.marks = MARKS[name]
    props = [(ES_PROPMAP.get(n, n), x, y, z, rz) for n, x, y, z, rz in PROPS.pop(old, []) if ES_PROPMAP.get(n, n).startswith("EP")]
    PROPS[name] = props
    p.props = props
    p.__class__ = EPiece
    p.spirits = []
    for a, b in ES_MATMAP:
        eb_merge(p, a, b)


def es_grow(p, r, x0, x1, y0, y1, eave, door_x, back=True):
    """roots on the back corners, vines and a creeper down the side walls, moss on the eave line, a hanging planter"""
    for sx in (-1, 1):
        if back:
            eb_roots(p, r, (x1 + 0.2) if sx > 0 else (x0 - 0.2), y1 + 0.2, sx, 0.8, h=min(5.0, eave * 0.45), s=0.9)
        x = x1 if sx > 0 else x0
        eb_vines(p, r, (x + sx * 0.12, y0 + 0.8, 0), (x + sx * 0.12, y1 - 0.8, 0), eave - 0.2, sx * math.pi / 2, lo=1.2, hi=3.4)
    eb_creeper(p, r, (x0 - 0.15, y0 + 1.0, 0.2), (x0 - 0.15, (y0 + y1) / 2, eave - 0.6), -math.pi / 2, 0.3, 0.5)
    for k in range(int((x1 - x0) / 1.6)):
        xx = x0 + 0.6 + k * 1.6 + r.uniform(-0.3, 0.3)
        if abs(xx - door_x) > 2.2:
            es_tuft(p, r, (xx, y0 - 0.35, eave + r.uniform(-0.1, 0.2)), r.uniform(0.3, 0.5))
    px = x1 - 1.4 if door_x < 0 else x0 + 1.4
    eb_planter(p, r, (px, y0 - 0.9, eave - 0.3), 1.2, 0.75)


def es_living_tree(p, r, x, y, z_top, crown):
    """a living tree growing out of the building's corner and spreading its crown over the roof"""
    pts = [Vector((x, y, -0.6)), Vector((x + 0.2, y + 0.1, z_top * 0.35)), Vector((x - 0.1, y - 0.2, z_top * 0.7)), Vector((x + 0.3, y - 0.4, z_top))]
    p.tube("Bark", pts, [1.5, 1.15, 1.0, 0.8], 10)
    p.solid((2.2, 2.2, z_top), (x, y, z_top / 2))
    for k in range(4):
        a = k / 4 * math.tau + 0.4
        root(p, (x + math.cos(a) * 1.0, y + math.sin(a) * 1.0, 1.6), (math.cos(a), math.sin(a)), r.uniform(2.0, 3.2), 0.6, 20 + k, drop=0.6)
    tips = []
    for k in range(7):
        a = k / 7 * math.tau + r.uniform(-0.3, 0.3)
        start = pts[2 + k % 2]
        tip = start + Vector((math.cos(a), math.sin(a), 0)) * r.uniform(crown * 0.45, crown * 0.8) + Vector((0, 0, r.uniform(2.0, 4.5)))
        p.tube("Bark", [start, start.lerp(tip, 0.5) + Vector((0, 0, 0.8)), tip], [0.45, 0.28, 0.1], 7)
        tips.append(tip)
    tips.append(pts[3] + Vector((0, 0, 3.0)))
    for c in tips:
        for k in range(9):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.5))).normalized() * r.uniform(0.3, crown * 0.32)
            s = r.uniform(2.6, 3.8)
            p.card("Leaves" if k % 3 else "LeavesGold", c + d, s, s, r.uniform(0, math.tau), r.uniform(-1.2, 0.5))
        if r.random() < 0.5:
            p.card("Wisteria", c + Vector((0, 0, -1.6)), 1.0, 2.6, r.uniform(0, 3), 0)


def es_shop():
    p = fb_shop()
    es_rename(p, "EShop")
    r = random.Random(713)
    es_grow(p, r, -7.0, 7.0, -5.5, 5.5, 6.0, -2.6, back=False)
    eb_roots(p, r, 7.2, 5.7, 1, 0.8, h=4.0, s=0.9)
    es_living_tree(p, r, -7.4, 4.6, 16.5, 9.0)
    for x in (-6.4, 6.4):
        eb_bracket(p, (x, -6.3, 8.6), 0, 1.4, 1.2, 0.6, glow="Spirit")
    p.prop("EPPlant", 6.2, -7.6, 0.0, 0.3)
    p.prop("EPBasket", -6.2, -7.8, 0.0, 0.6)
    return p


def es_terrace():
    p = fb_terrace()
    es_rename(p, "ETerrace")
    r = random.Random(714)
    es_grow(p, r, -6.6, 3.0, -4.8, 5.4, 10.4, -1.8, back=True)
    for k in range(10):
        p.card("FlowerPink" if k % 2 else "Vine", (r.uniform(-6.2, 2.6), -5.6, r.uniform(9.2, 10.2)), 1.2, r.uniform(1.0, 1.8), r.uniform(-0.2, 0.2), 0)
    eb_bracket(p, (-6.6, -4.9, 7.6), 0, 1.6, 1.2, 0.65)
    return p


def es_bell_tower():
    p = fb_bell_tower()
    es_rename(p, "EBellTower")
    r = random.Random(715)
    for sx in (-1, 1):
        for sy in (-1, 1):
            if sy > 0 or sx > 0:
                eb_roots(p, r, sx * 5.5, sy * 5.5, sx, sy, h=6.0, s=1.1)
        eb_vines(p, r, (sx * 5.42, -4.4, 0), (sx * 5.42, 4.4, 0), 12.0, sx * math.pi / 2, lo=2.0, hi=5.5)
    eb_creeper(p, r, (5.45, 3.5, 0.2), (5.45, 0.5, 14.0), math.pi / 2, 0.36, 0.8)
    for k in range(5):
        p.spirit((r.uniform(-4, 4), -6.0, r.uniform(2.5, 4.0)))
    return p


def es_herb_hall():
    p = fb_warehouse()
    es_rename(p, "EHerbHall")
    r = random.Random(716)
    es_grow(p, r, -11.0, 11.0, -7.0, 7.0, 7.5, 0.0, back=True)
    for k in range(6):
        x = -9.0 + k * 3.6
        if abs(x) > 3.2:
            p.prop("EPHerbs", x, -7.4, 4.2, 0.0)
    for x in (-3.4, 3.4):
        eb_bracket(p, (x, -7.0, 6.2), 0, 1.5, 1.4, 0.7)
    return p


def build_buildings():
    out = [es_shop(), es_terrace(), es_bell_tower(), es_herb_hall()]
    for p in out:
        eb_compact(p, 14)
    return out
