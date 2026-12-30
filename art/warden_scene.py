"""The Warden's post, where Vaelith is fought: places the kit, renders it and exports.
python3 art/warden_scene.py [--views approach,gate,fight,...] [--night gate,fight] [--samples 48] [--out name] [--export]
Textures come from art/warden_tex.py and art/redroot_tex.py. --export writes art/out/warden/WardenKit.fbx and
src/shared/Data/WardenSample.luau."""

import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]

try:
    import bpy
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "mobs"))
    import build
    build.blender(os.path.abspath(__file__), ARGS)
    sys.exit()

from mathutils import Matrix, Vector, noise

# the Redroot scene's materials, sky, figure, camera and renderer, without building Redroot
_path = os.path.join(HERE, "redroot_scene.py")
_src = open(_path).read().rstrip()
assert _src.endswith("main()")
R = {"__file__": _path, "__name__": "redroot_scene_lib"}
exec(compile(_src[: -len("main()")], _path, "exec"), R)

import redroot_kit as K
import warden_kit as W
import warden_leaves as WL

scene, material, MATS = R["scene"], R["material"], R["MATS"]
OUT = os.path.join(HERE, "out", "warden")
TEX = os.path.join(OUT, "tex")
REVIEW = os.path.join(HERE, "out", "review", "warden")
DATA = os.path.join(HERE, "..", "src", "shared", "Data", "WardenSample.luau")
UP = Vector((0, 0, 1))


def arg(flag, default=None):
    return ARGS[ARGS.index(flag) + 1] if flag in ARGS else default


def own(key, metal=False, strength=1.0):
    f = lambda kind: os.path.join(TEX, f"warden_{key}_{kind}.png")
    return material(key, f("color"), f("normal"), f("rough"), f("metal") if metal else None, spec=0.35, strength=strength)


MATS["flags"] = own("floor")
MATS["stone"] = own("stone")
MATS["gear"] = own("gear", True)
MATS["glow"] = material("coals", None, tint=(120, 50, 20), emit=((255, 92, 16), 1.6), vcol=False)


# ---------------------------------------------------------------- layout

H = W.LAND[2]


def layout():
    """(piece, x, y, z, yaw, scale)"""
    out = [(n, 0.0, 0.0, 0.0, 0.0, 1.0) for n in ("Floor", "Edge", "Approach", "Gate", "Tower", "TowerRoots", "GroundOutside")]
    q = W.on_oval(math.radians(116), 6.5)
    out.append(("PostStone", q.x, q.y, 0.0, math.radians(22), 1.0))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        q = W.on_oval(a, 4.7)
        out.append(("Brazier", q.x, q.y, 0.0, a, 1.0))
    for s in (-1, 1):
        out.append(("Brazier", s * 12.4, -92.0, H - 2.0, 0.0, 1.0))
    for i, a in enumerate((-38, -14, 12, 36)):
        q = W.on_oval(math.radians(a))
        yaw = math.atan2(q.y / W.B / W.B, q.x / W.A / W.A)
        out.append(("RootsA" if i % 2 == 0 else "RootsB", q.x, q.y, 0.0, yaw, 1.0))
    g = W.GROUND
    for name, x, y, yaw, s in (
            ("ElderA", -82, 22, 0.4, 1.0), ("ElderB", -73, -22, 2.1, 1.05), ("ElderA", -58, 66, 4.0, 1.1), ("ElderB", -44, 92, 1.1, 1.2),
            ("ElderB", -46, -66, 5.2, 0.9), ("ElderA", -104, -40, 2.9, 1.15), ("ElderA", 46, 108, 5.9, 1.2), ("ElderB", -98, 62, 3.3, 1.3),
            ("DeadRed", 74, -34, 0.7, 1.0), ("DeadRed", 80, 14, 2.5, 1.2), ("DeadRed", 66, 40, 4.4, 0.9),             ("ElderB", 42, -92, 0.2, 1.0), ("ElderA", -40, -108, 1.8, 1.0),
            ("Stump", -66, 2, 0.0, 1.0), ("Stump", -52, 46, 2.4, 1.15), ("Stump", -40, -48, 4.1, 0.85), ("Stump", -38, 68, 1.0, 1.0),
            ("Stump", 46, -46, 3.0, 0.9), ("Stump", -22, -92, 5.0, 1.1), ("Stump", 24, -100, 0.9, 1.0)):
        out.append((name, x, y, g, yaw, s))
    r = random.Random(3)
    for k in range(30):
        a = k / 30 * math.tau + r.uniform(-0.07, 0.07)
        # the sky stays open behind him as the challenger sees him
        if abs(a - math.pi / 2) < 0.34:
            continue
        east = math.cos(a) > 0.6
        q = W.on_oval(a, r.uniform(56, 92) if not east else r.uniform(44, 80))
        out.append(("FarDead" if east else "FarTree", q.x, q.y, g + 3.0, r.uniform(0, 6.3), r.uniform(0.75, 1.25)))
    for x, y, yaw in ((68, -8, 0.2), (70, 30, -0.4), (60, -42, 0.9)):
        out.append(("GroundRoots", x, y, g + 0.4, yaw, 1.0))
    # the second wall, the growth at its feet and behind it, and shapes in the mist. Behind the tower and him
    # (55 to 108 degrees) it stays low and open
    r = random.Random(19)
    for k in range(22):
        deg = k / 22 * 360 + r.uniform(-3, 3)
        if 245 < deg < 295:
            continue
        a = math.radians(deg)
        open_ = 55 < deg < 108
        east = deg < 46 or deg > 318
        q = W.on_oval(a, 26 if open_ else r.uniform(19, 25))
        name = "RampartLow" if open_ else "RampartTorn" if east and k % 2 == 0 else ("RampartA", "RampartB")[k % 2]
        yaw = math.atan2(q.y / W.B / W.B, q.x / W.A / W.A) - math.pi / 2
        out.append((name, q.x, q.y, g, yaw, r.uniform(0.95, 1.08)))
    for row, (n, dist, size) in enumerate(((30, 34, 1.0), (30, 52, 1.25), (26, 82, 1.7))):
        for k in range(n):
            deg = (k + 0.5 * (row % 2)) / n * 360 + r.uniform(-4, 4)
            a = math.radians(deg)
            open_ = 70 < deg < 108
            if (245 < deg < 295 and row == 0) or (open_ and row < 2):
                continue
            q = W.on_oval(a, dist + r.uniform(-4, 4))
            east = deg < 50 or deg > 312
            # behind him only a low line of far canopy in the mist, under his head from the fight camera
            low = (0.4 if row == 2 else 0.55) if open_ else 1.0
            out.append(("ThicketRed" if east else "Thicket", q.x, q.y, g + (4.0 if row == 2 else 0.0), a - math.pi / 2, size * low * r.uniform(0.9, 1.12)))
    for name, deg, dist, lift in (("FarRuinA", 152, 66, 1.0), ("FarRuinB", 214, 70, 1.0), ("FarRuinA", 340, 62, 0.9), ("FarRuinA", 103, 96, 0.55)):
        q = W.on_oval(math.radians(deg), dist)
        out.append((name, q.x, q.y, g + 2.0, math.radians(deg) - math.pi / 2, lift))
    return out


# x, y, z, colour, range (studs), brightness
LIGHTS = [(q.x, q.y, 6.6, (255, 150, 72), 14, 0.9) for q in (W.on_oval(math.radians(22.5 + 45 * k), 4.7) for k in range(8))]
LIGHTS += [(s * 12.4, -92.0, H + 4.6, (255, 150, 72), 14, 0.9) for s in (-1, 1)]
LIGHTS += [(s * 7.0, -51.0, 9.4, (255, 158, 80), 12, 0.8) for s in (-1, 1)]
BOSS = (0.0, 16.0)


# ---------------------------------------------------------------- the boss, for scale and silhouette

def boss(at):
    """his own model from art/out/creatures, phase 1"""
    path = os.path.join(HERE, "out", "creatures", "vaelith", "vaelith.blend")
    with bpy.data.libraries.load(path) as (src, dst):
        dst.objects = list(src.objects)
    group = [o for o in dst.objects if o and o.type == "MESH" and not any(k in o.name for k in ("HeadBroken", "Block", "Player", "Floor", "Plane"))]
    for o in group:
        scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in group for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    print(f"look boss {len(group)} meshes, size {tuple(round(v, 1) for v in hi - lo)}, low {round(lo.z, 2)}")
    move = Matrix.Translation((at[0], at[1], -lo.z))
    for o in group:
        world = o.matrix_world.copy()
        o.parent = None
        o.constraints.clear()
        for m in [m for m in o.modifiers if m.type == "ARMATURE"]:
            o.modifiers.remove(m)
        o.matrix_world = move @ world
    return group


# ---------------------------------------------------------------- views

VIEWS = {
    "approach": dict(pos=(0.0, -95.0, H + 6.5), look=(1.0, 0.0, 8.0), fov=78),
    "stair": dict(pos=(0.0, -80.0, H + 5.0), look=(0.5, 0.0, 6.0), fov=74),
    "gate": dict(pos=(0.0, -54.0, 5.0), look=(2.0, 16.0, 9.0), fov=80),
    "fight": dict(pos=(0.0, -17.0, 9.0), look=(0.5, 14.0, 3.5), fov=74),
    "fight_east": dict(pos=(-16.0, 4.0, 9.0), look=(14.0, 18.0, 3.0), fov=74),
    "warn": dict(pos=(0.0, -20.0, 10.5), look=(-2.0, 8.0, 1.0), fov=74),
    "fight_back": dict(pos=(2.0, 33.0, 9.0), look=(-1.0, 2.0, 3.0), fov=74),
    "edge": dict(pos=(-28.0, -18.0, 5.0), look=(-52.0, 14.0, 2.0), fov=78),
    "tower": dict(pos=(-6.0, 2.0, 5.0), look=(24.0, 62.0, 24.0), fov=72),
    "far": dict(pos=(-95.0, -150.0, 175.0), look=(0.0, 0.0, 0.0), fov=52),
    "top": dict(pos=(0.0, -12.0, 400.0), look=(0.0, -11.999, 0.0), ortho=200),
}
# where the player stands in a view, and where he does
STAND = {"warn": ((0.0, -6.0), BOSS), "fight": ((0.0, -4.0), BOSS), "fight_east": ((-3.0, 10.0), (11.0, 17.0)), "fight_back": ((1.0, 20.0), (-1.0, 4.0))}


def night_sky():
    """dark overhead, a paler moonlit haze along the horizon, so that he stands out against it"""
    w = bpy.data.worlds.new("night")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    geo, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(geo.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    stops = [(0.0, (112, 134, 146)), (0.12, (78, 104, 126)), (0.4, (28, 44, 70)), (1.0, (10, 15, 30))]
    els = ramp.color_ramp.elements
    while len(els) < len(stops):
        els.new(0.5)
    for e, (at, c) in zip(els, stops):
        e.position, e.color = at, (*[(v / 255) ** 2.2 for v in c], 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])


def light_scene(night):
    for o in [o for o in scene.collection.objects if o.type == "LIGHT" or o.name.startswith("haze")]:
        bpy.data.objects.remove(o)
    if night:
        night_sky()
    else:
        R["world"](False)
    lamp = R["lamp"]
    if night:
        lamp("SUN", 1.35, (158, 186, 214), direction=(0.3, 0.35, -0.88), size=0.02)
        lamp("SUN", 0.45, (150, 196, 214), direction=(-0.55, -0.45, -0.45), size=0.1)
        lamp("SUN", 0.55, (130, 150, 196), direction=(0.1, -0.8, -0.35), size=0.3)
    else:
        # late afternoon: a low warm sun from the south west, cool sky fill
        lamp("SUN", 5.2, (255, 206, 150), direction=(0.62, 0.42, -0.5), size=0.03)
        lamp("SUN", 1.5, (156, 186, 232), direction=(-0.5, 0.2, -0.75), size=0.5)
        lamp("SUN", 0.9, (170, 190, 226), direction=(-0.2, -0.8, -0.55), size=0.3)
    for x, y, z, colour, reach, bright in LIGHTS:
        lamp("POINT", bright * reach * (62 if night else 26), colour, (x, y, z), size=0.6)
    lamp("POINT", 700 if night else 250, (255, 80, 60), (50.0, 2.0, -7.0), size=3.0)


def show(objs, placed):
    shown = bpy.data.collections.new("show")
    scene.collection.children.link(shown)
    for name, x, y, z, yaw, s in placed:
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(s, 4)
        for o in objs[name].values():
            c = o.copy()
            c.hide_render = False
            c.matrix_world = m
            shown.objects.link(c)


# ---------------------------------------------------------------- what the game does with particles, drawn for the render

def fires():
    """x, y, z of each flame's root and its size"""
    out = [(x, y, z - 1.2, 1.5) for x, y, z, _, reach, _ in LIGHTS if reach == 14]
    out += [(x, y, z - 0.8, 0.8) for x, y, z, _, reach, _ in LIGHTS if reach == 12]
    return out


def motes():
    """stand-ins for the flame and leaf emitters"""
    r = random.Random(4)
    for x, y, z, size in fires():
        # as large as the client draws them
        size *= 1.6
        for k in range(46):
            t = r.random() ** 1.6
            spread = 0.55 * size * (1 - t * 0.8)
            at = (x + r.gauss(0, spread * 0.5), y + r.gauss(0, spread * 0.5), z + t * 1.9 * size)
            R["orb"](f"flame{int(t * 3)}", at, size * 0.13 * (1 - t * 0.75) * r.uniform(0.6, 1.2), ((255, 190, 90), (255, 130, 34), (220, 70, 20))[min(2, int(t * 3))],
                     (3.2, 2.2, 1.4)[min(2, int(t * 3))])
    colours = ((214, 132, 48), (176, 84, 36), (196, 156, 56))
    made = [bpy.data.materials.new(f"falling{i}") for i in range(3)]
    for m, colour in zip(made, colours):
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*[(v / 255) ** 2.2 for v in colour], 1)
        b.inputs["Roughness"].default_value = 0.8
    for i, m in enumerate(made):
        verts, faces = [], []
        for k in range(40):
            c = Vector((r.uniform(-48, 48), r.uniform(-44, 46), r.uniform(1.0, 17.0)))
            u = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized() * 0.26
            w = u.orthogonal().normalized() * 0.14
            base = len(verts)
            verts += [c - u, c - w, c + u, c + w]
            faces.append([base, base + 1, base + 2, base + 3])
        me = bpy.data.meshes.new(f"falling{i}")
        me.from_pydata(verts, [], faces)
        me.materials.append(m)
        scene.collection.objects.link(bpy.data.objects.new(f"falling{i}", me))


def mists(night):
    """low banks outside the drum, thicker with distance, never on the floor"""
    colour = (132, 152, 168) if night else (206, 190, 174)
    out = []
    for centre, size, density in (((0, -10, -9), (340, 340, 10), 0.045), ((-112, 10, -1), (90, 250, 26), 0.02), ((112, 10, -1), (90, 250, 26), 0.02),
                                  ((0, 128, -1), (134, 74, 26), 0.022), ((0, -150, -1), (134, 60, 26), 0.012)):
        o = R["haze"](centre, size, density * (0.7 if night else 1.0), colour)
        o.name = "haze"
        out.append(o)
    return out


# the colours and clearness of Rules/WarnShape and GroundMark: rim line, soft band, faint face, growing fill
def warnings():
    """a leap's circle (radius 5) and a thrust's strip (half 1.6) as the game lays them, fill at two thirds"""
    def flat(name, colour, clear, neon=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        linear = (*[(v / 255) ** 2.2 for v in colour], 1)
        b.inputs["Base Color"].default_value = linear
        b.inputs["Roughness"].default_value = 0.8
        b.inputs["Specular IOR Level"].default_value = 0.1
        b.inputs["Alpha"].default_value = 1 - clear
        if neon:
            b.inputs["Emission Color"].default_value = linear
            b.inputs["Emission Strength"].default_value = 1.0
        return m

    line, soft = flat("wline", (238, 84, 62), 0.12, True), flat("wsoft", (238, 84, 62), 0.72)
    face, fill = flat("wface", (140, 47, 58), 0.8), flat("wfill", (190, 52, 50), 0.66)
    made = []

    def quads(pts_list, m, z):
        verts, faces = [], []
        for pts in pts_list:
            base = len(verts)
            verts += [Vector((x, y, z)) for x, y in pts]
            faces.append(list(range(base, len(verts))))
        me = bpy.data.meshes.new("warn")
        me.from_pydata(verts, [], faces)
        me.materials.append(m)
        o = bpy.data.objects.new("warn", me)
        scene.collection.objects.link(o)
        made.append(o)

    def outline(pts, width, m, z, inward=0.0):
        bars = []
        c = sum((Vector((x, y, 0)) for x, y in pts), Vector()) / len(pts)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
            d = (b - a).normalized()
            n = Vector((-d.y, d.x, 0))
            if n.dot(c - (a + b) / 2) < 0:
                n = -n
            o0, o1 = (-width / 2, width / 2) if not inward else (0.1, inward)
            bars.append([(q.x, q.y) for q in (a + n * o0, b + n * o0, b + n * o1, a + n * o1)])
        quads(bars, m, z)

    def circle(cx, cy, rad, n=28):
        return [(cx + math.cos(k / n * math.tau) * rad, cy + math.sin(k / n * math.tau) * rad) for k in range(n)]

    for shape, inner in ((circle(-12.0, 5.0, 5.0), circle(-12.0, 5.0, 3.4)),
                         ([(-1.6, 12.0), (1.6, 12.0), (1.6, -8.0), (-1.6, -8.0)], [(-1.07, 12.0), (1.07, 12.0), (1.07, -1.4), (-1.07, -1.4)])):
        quads([shape], face, 0.10)
        quads([inner], fill, 0.15)
        outline(shape, 0.0, soft, 0.17, inward=0.9)
        outline(shape, 0.2, line, 0.2)
    return made


# ---------------------------------------------------------------- collision

def solids():
    """world boxes: centre, size, yaw, pitch (about the box's own x), and whether it is only a fence"""
    out = []

    def box(c, s, yaw=0.0, pitch=0.0, fence=False):
        out.append((c, s, yaw, pitch, fence))

    # one flat floor, in strips that follow the oval out to the kerb
    step = 4.0
    y = -W.B - 1.0
    while y < W.B + 1.0:
        inner = min(abs(y), abs(y + step)) if y * (y + step) > 0 else 0.0
        half = (W.A + 1.0) * math.sqrt(max(0.0, 1 - (inner / (W.B + 1.0)) ** 2))
        if half > 1:
            box((0, y + step / 2, -1.0), (2 * half, step, 2.0))
        y += step
    n = 48
    for k in range(n):
        a0, a1 = k / n * math.tau, (k + 1) / n * math.tau
        if W.in_gate((a0 + a1) / 2, 1.0):
            continue
        c0, c1 = W.on_oval(a0, 2.0), W.on_oval(a1, 2.0)
        d, c = c1 - c0, (c0 + c1) / 2
        yaw = math.atan2(d.y, d.x)
        box((c.x, c.y, 1.8), (d.length + 0.4, 2.6, 3.6), yaw)
        box((c.x, c.y, 16.0), (d.length + 0.4, 1.0, 25.0), yaw, fence=True)
    y0, y1, h = W.LAND
    for s in (-1, 1):
        box((s * 9.6, -50.0, 9.0), (4.2, 4.2, 18.0))
        # between the piers and the kerb, and along the landing
        box((s * 12.5, -48.6, 10.0), (4.0, 1.4, 20.0), s * 0.25, fence=True)
        box((s * 6.9, -52.0, 10.0), (1.4, 8.0, 20.0), fence=True)
        box((s * 6.9, (y0 + y1) / 2, h / 2 + 8.0), (1.4, y0 - y1, h + 20.0), fence=True)
        box((s * 9.4, y1 - 8.0, h + 8.0), (1.4, 16.0, 18.0), fence=True)
        box((s * 8.4, y1, h + 8.0), (3.2, 1.4, 18.0), fence=True)
    box((0, y1 - 16.0, h + 8.0), (20.0, 1.4, 18.0), fence=True)
    box((0, (-47.0 + y0) / 2, -1.0), (14.0, -47.0 - y0, 2.0))
    # the stair is walked as one slope under its steps
    length, pitch = math.hypot(y0 - y1, h), math.atan2(h, y0 - y1)
    up = Vector((0, math.sin(pitch), math.cos(pitch)))
    mid = Vector((0, (y0 + y1) / 2, h / 2)) - up * 0.75 + Vector((0, 0, 0.25))
    box((mid.x, mid.y, mid.z), (13.0, length, 1.5), 0.0, -pitch)
    box((0, y1 - 8.0, h - 1.0), (20.0, 16.0, 2.0))
    return out


# ---------------------------------------------------------------- out

rb, fmt = R["rb"], R["fmt"]
ROBLOX = {
    "flags": ("Cobblestone", "FA_warden_floor", (255, 255, 255)),
    "stone": ("Limestone", "FA_warden_stone", (255, 255, 255)),
    "gear": ("SmoothPlastic", None, (255, 255, 255)),
    "growth": ("SmoothPlastic", None, (255, 255, 255)),
    "leaf": ("SmoothPlastic", None, (214, 188, 92)),
    "bark": ("Wood", "FA_bark", (138, 130, 124)),
    "crust": ("Ground", "FA_redroot_crust", (255, 255, 255)),
    "edge": ("Ground", "FA_redroot_edge", (255, 255, 255)),
    "glow": ("Neon", None, (255, 160, 80)),
}


def ids():
    """ids already typed into the data file survive a rebuild"""
    model, maps = 0, {}
    if os.path.exists(DATA):
        text = open(DATA).read()
        got = re.search(r"model = (\d+)", text)
        model = int(got.group(1)) if got else 0
        for key in ("floor", "stone", "gear"):
            line = re.search(r"\t\t" + key + r" = \{ ([^}]*) \},", text)
            if line:
                maps.update({f"{key}.{k}": int(v) for k, v in re.findall(r"(\w+) = (\d+)", line.group(1))})
    return model, maps


def export(pieces, objs, placed):
    everything, rows = [], {}
    for name, group in objs.items():
        rows[name] = []
        for key, o in group.items():
            o.name = o.data.name = f"W{name}_{key}"
            o.matrix_world = Matrix()
            co = [v.co for v in o.data.vertices]
            lo = Vector([min(c[i] for c in co) for i in range(3)])
            hi = Vector([max(c[i] for c in co) for i in range(3)])
            rows[name].append((key, o, (lo + hi) / 2, hi - lo, K.tris(o)))
            everything.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in everything:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = everything[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "WardenKit.fbx"), use_selection=True, object_types={"MESH"}, global_scale=1.0,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             mesh_smooth_type="FACE", use_triangles=True, colors_type="SRGB", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    total = sum(sum(r[4] for r in rows[p[0]]) for p in placed)
    model, have = ids()
    out = ["--!strict", "-- generated by art/warden_scene.py. Only the ids are typed by hand: keep them when it is built again.",
           "-- Meshes: art/out/warden/WardenKit.fbx (one Model upload, every MeshPart named as below).",
           "-- Maps: art/out/warden/tex/warden_<set>_{color,normal,rough,metal}.png. Red roots, crust and soil reuse RedrootSample's ids.",
           f"-- {len(placed)} placed pieces, {total} triangles when placed. Sizes and places in studs, the court's middle at 0, 0, 0,",
           "-- the floor's top at y 0, the way in from +z.",
           "return {", f"\tmodel = {model},", "\tmaps = {"]
    for key in ("floor", "stone", "gear"):
        kinds = ("color", "normal", "rough") + (("metal",) if key == "gear" else ()) + (("rough_worn",) if key == "floor" else ())
        out.append(f"\t\t{key} = {{ " + ", ".join(f"{k} = {have.get(f'{key}.{k}', 0)}" for k in kinds) + " },")
    out += ["\t},", "\t-- leaf cards are Elderwood's own picture, already uploaded", "\tleafCard = 98514387800402,", "\tpieces = {"]
    for name in sorted({p[0] for p in placed}):
        piece = pieces[name]
        out.append(f"\t\t{name} = {{")
        for key, o, centre, size, tri in rows[name]:
            mat = key.split("_")[0]
            material_, variant, colour = ROBLOX[mat]
            if key == "leaf_leaves_dry":
                colour = (176, 118, 60)
            extra = ", doubleSided = true" if key in piece.two_sided or mat == "leaf" else ""
            if key == "flags_worn":
                variant = "FA_warden_floor_worn"
            var = f', variant = "{variant}"' if variant else ""
            out.append(f'\t\t\t{{ name = "W{name}_{key}", set = "{mat}", material = "{material_}"{var}, color = {{ {fmt(colour)} }}, '
                       f"size = {{ {fmt((size.x, size.z, size.y))} }}, offset = {{ {fmt(rb(centre))} }}, tris = {tri}{extra} }},")
        out.append("\t\t},")
    out += ["\t},", "\t-- piece, x, y, z, yaw (radians), scale", "\tplace = {"]
    for name, x, y, z, yaw, s in placed:
        out.append(f'\t\t{{ "{name}", {fmt(rb((x, y, z)))}, {yaw:.3f}, {s:.2f} }},')
    out += ["\t},", "\t-- collision, in the court's own space: x, y, z, size x, y, z, yaw, pitch, and 1 for a fence the camera may pass", "\tsolid = {"]
    for c, s, yaw, pitch, fence in solids():
        out.append(f"\t\t{{ {fmt(rb(c))}, {fmt((s[0], s[2], s[1]))}, {yaw:.4f}, {-pitch:.4f}, {int(fence)} }},")
    out += ["\t},", "\t-- x, y, z, colour, brightness, range", "\tlights = {"]
    for x, y, z, colour, reach, bright in LIGHTS:
        out.append(f"\t\t{{ {fmt(rb((x, y, z)))}, {fmt(colour)}, {bright}, {reach} }},")
    out += ["\t},", "\t-- particle flames (WardenMood): x, y, z, size", "\tflames = {"]
    for x, y, z, size in fires():
        out.append(f"\t\t{{ {fmt(rb((x, y, z)))}, {size} }},")
    out += ["\t},", "\t-- banks of low mist outside the drum: x, y, z, size x, y, z", "\tmist = {"]
    for k in range(10):
        a = k / 10 * math.tau + 0.3
        q = W.on_oval(a, 24, -5.0)
        out.append(f"\t\t{{ {fmt(rb(q))}, 36, 4, 36 }},")
    out += ["\t},", "\t-- where leaves fall: x, y, z, size x, y, z", f"\tleaves = {{ {{ 0, 18, 0, 96, 2, 88 }} }},"]
    out += ["\t-- where he waits, and where a challenger arrives",
            f"\tboss = {{ {fmt(rb((BOSS[0], BOSS[1], 0)))} }},", f"\tentrance = {{ {fmt(rb((0, W.LAND[1] - 9, H + 3)))} }},", "}"]
    keep = WL.block(open(DATA).read()) if os.path.exists(DATA) else ""
    if keep:
        out.insert(len(out) - 1, keep.rstrip("\n"))
    with open(DATA, "w", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    worst = max((r for g in rows.values() for r in g), key=lambda r: r[4])
    print(f"mob exported {len(everything)} meshes, largest {worst[1].name} {worst[4]} triangles, placed {total}")


def main():
    pieces = W.build_all()
    kit = bpy.data.collections.new("kit")
    scene.collection.children.link(kit)
    objs = {n: K.realise(p, kit, MATS, ground=False) for n, p in pieces.items()}
    for group in objs.values():
        for o in group.values():
            o.hide_render = True
    placed = layout()
    worn = WL.swap(pieces, objs, kit, MATS, R["material"])
    show(worn, placed)
    total = sum(sum(K.tris(o) for o in worn[p[0]].values()) for p in placed)
    by = {}
    for p in placed:
        by[p[0]] = by.get(p[0], 0) + sum(K.tris(o) for o in worn[p[0]].values())
    print("mob cost " + " ".join(f"{n}:{v}" for n, v in sorted(by.items(), key=lambda q: -q[1])))
    print(f"mob placed {len(placed)} pieces, {total} triangles")

    motes()
    him = boss(BOSS)
    figures = []
    for view, ((px, py), (bx, by_)) in STAND.items():
        before = set(scene.collection.objects)
        R["figure"](px, py, math.atan2(-(bx - px), by_ - py))
        made = [o for o in scene.collection.objects if o not in before]
        for o in made:
            o.name = "figure"
            o.matrix_world = Matrix.Translation((0, 0, -R["ground_z"](px, py) - 0.3)) @ o.matrix_world
        figures.append((view, made, (bx, by_)))

    os.makedirs(REVIEW, exist_ok=True)
    name = arg("--out", "sample")
    samples = int(arg("--samples", "48"))
    day = [v for v in arg("--views", "fight").split(",") if v]
    night = [v for v in arg("--night", "").split(",") if v]
    home = [o.matrix_world.copy() for o in him]
    for is_night, views in ((False, day), (True, night)):
        if not views:
            continue
        light_scene(is_night)
        R["NIGHT"][0] = int(is_night)
        air = mists(is_night)
        for v in views:
            for view, made, _ in figures:
                for o in made:
                    o.hide_render = view != v
            where = STAND[v][1] if v in STAND else BOSS
            face = STAND[v][0] if v in STAND else (0.0, -50.0)
            turn = math.atan2(face[0] - where[0], -(face[1] - where[1]))
            for o, m in zip(him, home):
                o.matrix_world = Matrix.Translation((where[0], where[1], 0)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation((-BOSS[0], -BOSS[1], 0)) @ m
            drawn = warnings() if v == "warn" else []
            R["camera"](**VIEWS[v])
            for a in air:
                a.hide_render = v in ("top", "far")
            R["render"](os.path.join(REVIEW, f"{name}_{v}_{'night' if is_night else 'day'}.png"), samples, *((1000, 1000) if v == "top" else (1280, 720)))
            print(f"sheet {name} {v} {'night' if is_night else 'day'}")
            if v == "warn":
                for o in drawn:
                    o.hide_render = True
                R["render"](os.path.join(OUT, f"{name}_bare_{'night' if is_night else 'day'}.png"), samples, 1280, 720)
                for o in drawn:
                    bpy.data.objects.remove(o)
        for a in air:
            bpy.data.objects.remove(a)

    if "--export" in ARGS:
        bpy.context.view_layer.layer_collection.children["show"].exclude = True
        for g in objs.values():
            for o in g.values():
                o.hide_render = False
        export(pieces, objs, placed)


main()
