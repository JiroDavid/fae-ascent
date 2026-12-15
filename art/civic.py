"""Civic buildings of the City of Aster in TRUE WORLD COORDINATES: one FBX (out/civic.fbx), insert at the world origin.
  #11 Town Hall           Town_*      limestone, green roof, a columned portico, teal-capped pavilions and a clock lantern
  #13 Hall of Records     Records_*   tall library hall, green roof, a rose window, teal-coned stair turrets, glazed lantern
  #15 Aster Exchange      Exchange_*  rusticated bank, an arcaded loggia, balustrade and a ribbed teal dome
Colours come only from city_palette.py (one stone, tile and timber for the whole city).
Local frame of each: origin at the plot centre on the platform top (plots.json), front door towards local -Y.
Mesh groups (each rolls over to a new mesh before 15000 triangles):
  <B>_Stone_*  <B>_Body_*              collide    walls, floors, steps, linings, ceilings, stairs, galleries
  <B>_Roof*, <B>_Props*, <B>_Glow*     no collide; <B>_Props_*_Banner are flat emblem banners
  <B>_Seat_<n>       one chair, stool or bench each, seat top 2.2 above its floor (game code makes them sittable)
  <B>_Counter_<n>    counters and desks (collide)
  <B>_NPC_<n>        0.5 stud markers where NPCs stand (no collide, hide in game)"""
import json
import math

ART = r"E:\Roblox Games\anime-fighter\art"
LIB = True
exec(open(ART + r"\city.py").read(), globals())
exec(open(ART + r"\civic_kit.py").read(), globals())
PLOTS = {p["id"]: p for p in json.load(open(ART + r"\plan\plots.json"))["plots"]}
A = M = None
BUILT = []


def plot_frame(pid):
    p = PLOTS[pid]
    return frame(p["centre"][0], p["centre"][1], p["floor"], p["yaw"])


def wall_frame(side, pos, at):
    """A frame on an inside wall: local x along the wall, local -y into the room, wall surface at local y = 0."""
    yaw = {"w": PI / 2, "e": -PI / 2, "f": PI, "b": 0.0}[side]
    x, y = ((at, pos) if side in "we" else (pos, at))
    return M @ frame(x, y, 0, yaw)


def cut_walls(OUT, OPEN, base, top, big, courses, colours, rusticate=0.0, bevel=0.0, quoin_size=None, skip_quoins=()):
    """Masonry round an outline with every opening dressed; returns EDGE_OF for the openings."""
    edge_of = {}
    for o in OPEN:
        edge_of[o[0]] = next(i for i in range(len(OUT)) if on_seg(o[0], OUT[i], OUT[(i + 1) % len(OUT)]))
    n = len(OUT)
    for i in range(n):
        F = Face(OUT[i], OUT[(i + 1) % n])
        ops = [o for o in OPEN if edge_of[o[0]] == i]
        masonry(F.f, -F.L / 2, F.L / 2, base + 0.04 * (i % 2), top - 0.04 * (i % 2), [hole(F, o, base) for o in ops],
                big=big, courses=courses, colours=colours, rusticate=rusticate, bevel=bevel)
        for o in ops:
            pt, kind, w, sill, spring, rad = o
            if kind == "rose":
                continue
            if kind == "door":
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, glass=False, tracery=False, jamb_from=sill, sill_stone=False, base=base)
            else:
                arch_dress(F.f, F.lx(pt), sill, spring, w, rad, tracery=w >= 4.0, base=base)
    for i in range(n):
        a, v, c = OUT[i - 1], OUT[i], OUT[(i + 1) % n]
        if turn(a, v, c) > 0 and v not in skip_quoins:
            quoins(v, Face(a, v).n, Face(v, c).n, base, top, *(quoin_size or {}).get(v, (3.4, 2.2)))
    return edge_of


def hole(F, o, floor):
    pt, kind, w, sill, spring, rad = o
    x = F.lx(pt)
    return (x - w / 2 - 0.15, x + w / 2 + 0.15, max(sill, floor), spring + w / 2 + 0.15)


def linings(OUT, ROOM, OPEN, edge_of, fl, ceil, wains=5.5, depths=(2.0,), walls=None, colour=PLASTER_IN, extra=None):
    """Plaster linings with the openings cut, a panelled oak wainscot and a dado rail."""
    n = len(ROOM)
    for i in range(n):
        a, b, c, z = ROOM[i - 1], ROOM[i], ROOM[(i + 1) % n], ROOM[(i + 2) % n]
        F = Face(b, c)
        holes = []
        for o in OPEN:
            eo = edge_of[o[0]]
            for depth in depths:
                ip = Vector(o[0]) - Face(OUT[eo], OUT[(eo + 1) % len(OUT)]).n * depth
                if on_seg(ip, b, c):
                    holes.append(hole(F, (tuple(ip),) + o[1:], fl))
        holes += (extra or {}).get(i, [])
        x0, x1 = -F.L / 2, F.L / 2
        reflex_end, reflex_start = turn(b, c, z) < 0, turn(a, b, c) < 0
        holed_wall(A.body, F.f, x0, x1 - (1.7 if reflex_end else 0.0), -1.7, 0.0, fl, ceil, holes, colour)
        if walls is None or i in walls:
            ws = x0 + (2.0 if reflex_start else 0.3)
            we = x1 - (2.0 if reflex_end else 0.3)
            low = [(h[0] - 0.1, h[1] + 0.1, h[2], h[3]) for h in holes if h[2] < wains + 0.4]
            holed_wall(A.body, F.f, ws, we, 0.0, 0.22, fl, wains, low, OAK2)
            holed_wall(A.body, F.f, ws, we, 0.0, 0.4, wains, wains + 0.4, low, OAK)
            k = int((we - ws) // 3.2)
            for j in range(k):
                px = ws + 1.6 + j * (we - ws) / k
                if not any(h[0] - 1.2 < px < h[1] + 1.2 for h in low):
                    A.box(A.body, F.f, (px, 0.3, (fl + wains) / 2), (2.2, 0.16, wains - fl - 1.2), LIGHTWOOD)


def counter(m, x0, x1, y, fl, depth=2.6, h=3.6, wood=OAK2, top=LIGHTWOOD, trim=GOLD):
    """A counter as its own Counter mesh: local x from x0 to x1, the public face towards local -y."""
    g = A.piece("Counter")
    f = _m(m)
    cx, L = (x0 + x1) / 2, x1 - x0
    A.box(g, f, (cx, y, fl - 0.1 + (h - 0.3) / 2), (L, depth, h - 0.3 + 0.1), wood)
    A.box(g, f, (cx, y - 0.15, fl + h - 0.2), (L + 0.6, depth + 0.6, 0.4), top)
    A.box(g, f, (cx, y - depth / 2 - 0.08, fl + 0.3), (L - 0.2, 0.3, 0.6), OAK)
    k = max(1, round(L / 3.2))
    for j in range(k):
        A.box(g, f, (x0 + (j + 0.5) * L / k, y - depth / 2 - 0.1, fl + h * 0.5), (L / k - 0.7, 0.2, h - 1.9), OAK)
    A.box(A.props, f, (cx, y - depth / 2 - 0.2, fl + h - 0.75), (L - 0.2, 0.12, 0.25), trim)
    return g


def framed(m, x, y, z, w, h, colours, depth=0.4):
    """A gilt-framed painting or map on a wall frame (local -y into the room)."""
    f = _m(m)
    A.box(A.props, f, (x, y - depth / 2, z), (w, depth, h), GOLD)
    A.box(A.props, f, (x, y - depth - 0.05, z), (w - 0.6, 0.1, h - 0.6), colours[0])
    for k in range(5):
        A.box(A.props, f, (x + rng.uniform(-w * 0.3, w * 0.3), y - depth - 0.13 - 0.035 * k, z + rng.uniform(-h * 0.25, h * 0.25)),
              (rng.uniform(0.6, w * 0.3), 0.06, rng.uniform(0.5, h * 0.25)), rng.choice(colours[1:]))


def sconce(m, x, y, z):
    f = _m(m)
    A.box(A.props, f, (x, y - 0.3, z), (0.6, 0.6, 1.2), IRON)
    A.box(A.props, f, (x, y - 0.85, z + 0.35), (0.9, 0.9, 0.2), GOLD)
    A.box(A.glow, f, (x, y - 0.85, z + 0.95), (0.45, 0.45, 1.0), GLOW)


exec(open(ART + r"\civic_town.py").read(), globals())
exec(open(ART + r"\civic_records.py").read(), globals())
exec(open(ART + r"\civic_exchange.py").read(), globals())

import sys  # noqa: E402
ONLY = next((a[5:].split(",") for a in sys.argv if a.startswith("only=")), ["town", "records", "exchange"])
for key, fn in (("town", town_hall), ("records", hall_of_records), ("exchange", exchange)):
    if key in ONLY:
        fn()
        defight(tol=0.03)
        lo = local_bounds()
        p = PLOTS[A.plot]
        c = M @ Vector(((lo[0] + lo[3]) / 2, (lo[1] + lo[4]) / 2, 0))
        w, d = lo[3] - lo[0], lo[4] - lo[1]
        print(f"FIT {A.prefix} plot {A.plot} local x {lo[0]:.2f}..{lo[3]:.2f} y {lo[1]:.2f}..{lo[4]:.2f} z {lo[2]:.2f}..{lo[5]:.2f}"
              f" (limits x +-{p['w'] / 2 - 2} y +-{p['d'] / 2 - 2} top {p['max_height']})")
        print(f"FITBOX {A.plot} {c.x - w / 2:.3f} {c.y - d / 2:.3f} {c.x + w / 2:.3f} {c.y + d / 2:.3f} {p['floor'] + lo[2]:.3f} {p['floor'] + lo[5]:.3f} {math.degrees(p['yaw']):.3f}")
        BUILT.append(A)

publish(BUILT, 0)
SOLIDS = None
_total, _count, _per = 0, 0, {}
for _o in bpy.data.collections["fae_kit"].objects:
    _o.data.calc_loop_triangles()
    _t = len(_o.data.loop_triangles)
    _total += _t
    _count += 1
    _k = _o.name.split("_")[0]
    _per[_k] = _per.get(_k, 0) + _t
    assert _t < 15000, (_o.name, _t)
print(f"CIVIC {_count} meshes, {_total} triangles, per building {_per}")
