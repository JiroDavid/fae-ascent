"""Offline look at the cloister home (src/shared/Data/CloisterSite.luau): the court's kit as art/warden_scene.py
builds it, the toll kit and the wendigo's kit from their exports, the levelled ground.
python3 art/cloister_scene.py <dump.json> <outdir> [--views top,road,gate] [--night gate] [--samples 24]"""

import json
import math
import os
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
    paths = [build.windows(os.path.abspath(a)) if i < 2 else a for i, a in enumerate(ARGS)]
    build.blender(os.path.abspath(__file__), paths)
    sys.exit()

from mathutils import Matrix, Vector

_path = os.path.join(HERE, "warden_scene.py")
_src = open(_path).read().rstrip()
assert _src.endswith("main()")
S = {"__file__": _path, "__name__": "warden_scene_lib"}
exec(compile(_src[: -len("main()")], _path, "exec"), S)

K, W, WL, R, MATS, scene = S["K"], S["W"], S["WL"], S["R"], S["MATS"], S["scene"]
DUMP, OUT = ARGS[0], ARGS[1]
data = json.load(open(DUMP))


def arg(flag, default):
    return ARGS[ARGS.index(flag) + 1] if flag in ARGS else default


def bl(x, y, z):
    """Roblox studs to Blender, about the cloister's middle so that numbers stay small"""
    return Vector((-(x + 6745), z - 140, y - 78))


def plain(name, colour, rough=0.9, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    linear = (*[(v / 255) ** 2.2 for v in colour], 1)
    b.inputs["Base Color"].default_value = linear
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = linear
        b.inputs["Emission Strength"].default_value = emit
    return m


def mesh(name, verts, faces, mat, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    if uvs:
        layer = me.uv_layers.new()
        for loop, uv in zip(layer.data, uvs):
            loop.uv = uv
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def textured(name, key):
    m = plain(name, (255, 255, 255))
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(HERE, "out", "warden", "tex", f"warden_{key}_color.png"))
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    return m


def block(cx, cy, cz, sx, sy, sz, mat):
    c, h = bl(cx, cy, cz), Vector((sx / 2, sz / 2, sy / 2))
    corners = [c + Vector((i * h.x, j * h.y, k * h.z)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    uvs = []
    for f in faces:
        pts = [corners[i] for i in f]
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        axis = max(range(3), key=lambda a: abs(n[a]))
        uvs += [(p[(axis + 1) % 3] / 14, p[(axis + 2) % 3] / 14) for p in pts]
    mesh("block", corners, faces, mat, uvs)


def ground():
    rows = data["ground"]
    verts, faces = [], []
    wide = len(rows[0])
    for j, row in enumerate(rows):
        for i, y in enumerate(row):
            verts.append(bl(-6840 + i * 4, y, 20 + j * 4))
    for j in range(len(rows) - 1):
        for i in range(wide - 1):
            a = j * wide + i
            faces.append((a, a + wide, a + wide + 1, a + 1))
    mesh("land", verts, faces, plain("land", (92, 92, 62)))
    mesh("sea", [bl(-6840 - 900, 8, -900), bl(-6840 - 900, 8, 1200), bl(-6800, 8, 1200), bl(-6800, 8, -900)], [(0, 1, 2, 3)], plain("sea", (52, 82, 96), 0.3))


def trees():
    bark, crown = plain("trunk", (90, 66, 50)), plain("crown", (128, 118, 52))
    for t in data["trees"]:
        x, z, r = t["x"], t["z"], t["r"]
        base = 80 if not (-6840 <= x <= -6640 and 20 <= z <= 260) else data["ground"][int((z - 20) // 4)][int((x + 6840) // 4)]
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=max(1.5, r * 0.09), depth=r * 1.2, location=bl(x, base + r * 0.6, z))
        bpy.context.object.data.materials.append(bark)
        # the crown as loose clumps, so that what stands under it can still be seen from above
        for k in range(14):
            a = k * 2.4
            out = r * (0.25 + 0.6 * ((k * 7) % 14) / 14)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r * 0.2, location=bl(x + math.cos(a) * out, base + r * (1.15 + 0.25 * ((k * 5) % 7) / 7), z + math.sin(a) * out))
            bpy.context.object.data.materials.append(crown)


def court():
    pieces = W.build_all()
    kit = bpy.data.collections.new("kit")
    scene.collection.children.link(kit)
    objs = {n: K.realise(p, kit, MATS, ground=False) for n, p in pieces.items()}
    for group in objs.values():
        for o in group.values():
            o.hide_render = True
    worn = WL.swap(pieces, objs, kit, MATS, R["material"])
    placed = []
    for name, x, y, z, yaw, s in data["pieces"]:
        m = Matrix.Translation(bl(x, y, z)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(s, 4)
        pivot = data["pivot"].get(name) if isinstance(data["pivot"], dict) else None
        if pivot:
            m = m @ Matrix.Translation((pivot[0], -pivot[2], -pivot[1]))
        for o in worn[name].values():
            c = o.copy()
            c.hide_render = False
            c.matrix_world = m
            scene.collection.objects.link(c)


def imported(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    out = {}
    for o in [o for o in new if o.type == "MESH"]:
        me = o.data.copy()
        me.transform(o.matrix_world)
        pts = [v.co for v in me.vertices]
        lo = Vector([min(p[i] for p in pts) for i in range(3)])
        hi = Vector([max(p[i] for p in pts) for i in range(3)])
        me.transform(Matrix.Translation(-(lo + hi) / 2))
        out[o.name.split(".")[0]] = me
    for o in new:
        bpy.data.objects.remove(o)
    return out


def paint(me, mat):
    me.materials.clear()
    me.materials.append(mat)


def put(me, at, yaw=0.0):
    o = bpy.data.objects.new("put", me)
    o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    scene.collection.objects.link(o)


def camp_things():
    meshes = imported(os.path.join(HERE, "out", "toll", "TollKit.fbx"))
    m = plain("toll", (255, 255, 255))
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(HERE, "out", "toll", "tex", "toll_color.png"))
    m.node_tree.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    for name, x, y, z, yaw, ax, ay, az in data["gear"]:
        me = meshes.get(name) or meshes.get(name[1:])
        if not me:
            print(f"!! no toll mesh {name}: {sorted(meshes)}")
            continue
        paint(me, m)
        offset = Matrix.Rotation(yaw, 4, "Z") @ Vector((-ax, az, ay))
        put(me, bl(x, y, z) + offset, yaw)


def lair():
    meshes = imported(os.path.join(HERE, "out", "arenas", "HomeWendigo.fbx"))
    m = plain("wendigo", (255, 255, 255))
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(HERE, "out", "arenas", "HomeWendigo.png"))
    m.node_tree.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    mx, my, mz = data["middle"]
    for name, x, y, z in data["wendigo"]:
        me = next((v for k, v in meshes.items() if k.endswith(name)), None)
        if not me:
            print(f"!! no lair mesh {name}: {sorted(meshes)}")
            continue
        paint(me, m)
        put(me, bl(mx + x, my + y, mz + z))


def fires():
    for x, y, z, size in data["flames"]:
        at = bl(x, y, z)
        for k in range(16):
            t = k / 16
            a = k * 2.4
            p = at + Vector((math.cos(a) * size * 0.35 * (1 - t), math.sin(a) * size * 0.35 * (1 - t), t * size * 2.4))
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=size * 0.3 * (1 - t * 0.7), location=p)
            bpy.context.object.data.materials.append(bpy.data.materials.get("flame") or plain("flame", (255, 130, 40), emit=3.0))


def man(x, y, z):
    skin = bpy.data.materials.get("man") or plain("man", (60, 90, 190))
    block(x, y + 2.75, z, 2, 5.5, 1.2, skin)


def light(night):
    for o in [o for o in scene.collection.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    lamp = R["lamp"]
    if night:
        S["night_sky"]()
        lamp("SUN", 1.2, (158, 186, 214), direction=(0.3, 0.35, -0.88), size=0.02)
        lamp("SUN", 0.4, (130, 150, 196), direction=(0.1, -0.8, -0.35), size=0.3)
    else:
        R["world"](False)
        lamp("SUN", 4.5, (255, 212, 160), direction=(0.55, -0.4, -0.6), size=0.03)
        lamp("SUN", 1.6, (156, 186, 232), direction=(-0.5, 0.3, -0.7), size=0.5)
    for x, y, z, size in data["flames"]:
        lamp("POINT", size * (2600 if night else 900), (255, 150, 72), bl(x, y + 1.5, z), size=0.8)


# pos and look in Roblox studs
VIEWS = {
    "top": dict(pos=(-6745, 500, 139.9), look=(-6745, 78, 140), ortho=170),
    "road": dict(pos=(-6650, 86, 133), look=(-6760, 92, 124), fov=68),
    "gate": dict(pos=(-6684, 84, 126), look=(-6760, 90, 124), fov=78),
    "court": dict(pos=(-6714, 88, 130), look=(-6782, 90, 122), fov=80),
    "back": dict(pos=(-6766, 92, 122), look=(-6700, 80, 130), fov=80),
    "lair": dict(pos=(-6716, 88, 170), look=(-6752, 85, 186), fov=75),
    "high": dict(pos=(-6660, 150, 60), look=(-6750, 80, 145), fov=55),
}

ground()
trees()
court()
for cx, cy, cz, sx, sy, sz in data["stones"]:
    block(cx, cy, cz, sx, sy, sz, bpy.data.materials.get("wallstone") or textured("wallstone", "stone"))
camp_things()
lair()
fires()
man(-6728, 78, 122)
man(-6766, 83, 122)

os.makedirs(OUT, exist_ok=True)
samples = int(arg("--samples", "24"))
day = [v for v in arg("--views", "top,road,gate,court,lair,high").split(",") if v]
night = [v for v in arg("--night", "").split(",") if v]
for night_, views in ((False, day), (True, night)):
    if not views:
        continue
    light(night_)
    for name in views:
        v = VIEWS[name]
        R["camera"](bl(*v["pos"]), bl(*v["look"]), v.get("fov"), v.get("ortho"))
        path = os.path.join(OUT, f"{name}{'_night' if night_ else ''}.png")
        R["render"](path, samples, 1280, 800)
        print(f"mob shot {path}")
