"""Offline look at the wolves' hollow (src/shared/Data/WolfSite.luau): the carved ground, the parts as built, the den
kit from its export, stand-ins for the pines and the rock balls.
python3 art/wolf_scene.py <dump.json> <outdir> [--views south,top] [--samples 16]"""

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
    build.blender(os.path.abspath(__file__), [build.windows(os.path.abspath(a)) if i < 2 else a for i, a in enumerate(ARGS)])
    sys.exit()

from mathutils import Matrix, Vector, noise

_path = os.path.join(HERE, "redroot_scene.py")
_src = open(_path).read().rstrip()
assert _src.endswith("main()")
R = {"__file__": _path, "__name__": "redroot_scene_lib"}
exec(compile(_src[: -len("main()")], _path, "exec"), R)
scene = R["scene"]
data = json.load(open(ARGS[0]))
OUT = ARGS[1]


def arg(flag, default):
    return ARGS[ARGS.index(flag) + 1] if flag in ARGS else default


def bl(x, y, z):
    return Vector((-(x + 5963), z + 650, y - 100))


def plain(name, colour, rough=0.9):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[(v / 255) ** 2.2 for v in colour], 1)
    b.inputs["Roughness"].default_value = rough
    return m


def mottled(name, a, b_, scale):
    m = plain(name, a)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    geo, tex, ramp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 6
    nt.links.new(geo.outputs["Position"], tex.inputs["Vector"])
    for e, (at, c) in zip(ramp.color_ramp.elements, ((0.4, a), (0.62, b_))):
        e.position, e.color = at, (*[(v / 255) ** 2.2 for v in c], 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def obj(name, verts, faces, mats, pick=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    if pick:
        for p, i in zip(me.polygons, pick):
            p.material_index = i
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def ground():
    rows = data["ground"]
    wide = len(rows[0])
    verts = [bl(-6060 + i * 3, y, -760 + j * 3) for j, row in enumerate(rows) for i, y in enumerate(row)]
    faces, pick = [], []
    for j in range(len(rows) - 1):
        for i in range(wide - 1):
            a = j * wide + i
            f = (a, a + wide, a + wide + 1, a + 1)
            faces.append(f)
            hs = [verts[v].z for v in f]
            x, z = -6060 + i * 3, -760 + j * 3
            floor = max(hs) < 3 and (x + 5963) ** 2 + (z + 650) ** 2 < 32 ** 2
            pick.append(2 if floor else 1 if max(hs) - min(hs) > 1.6 else 0)
    obj("land", verts, faces, [mottled("grass", (96, 100, 56), (140, 126, 62), 0.09), mottled("rock", (84, 80, 74), (138, 130, 116), 0.16),
                               mottled("earth", (78, 60, 44), (116, 92, 66), 0.12)], pick)


def boulders():
    for x, z, high, r in data["boulders"]:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=bl(x, data["floor"] + high, z))
        o = bpy.context.object
        for v in o.data.vertices:
            v.co *= 1 + 0.22 * noise.noise(v.co * 0.35)
        o.data.materials.append(mottled("rock", (84, 80, 74), (138, 130, 116), 0.16))


def parts():
    for p in data["parts"]:
        x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22 = p["cf"]
        sx, sy, sz = p["size"]
        colour = [v * 255 for v in p["color"]]
        mat = plain(p["name"], colour)
        rows = ((r00, r01, r02), (r10, r11, r12), (r20, r21, r22))

        def at(a, b, c):
            return bl(x + rows[0][0] * a + rows[0][1] * b + rows[0][2] * c, y + rows[1][0] * a + rows[1][1] * b + rows[1][2] * c,
                      z + rows[2][0] * a + rows[2][1] * b + rows[2][2] * c)

        verts = [at(i * sx / 2, j * sy / 2, k * sz / 2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        obj("p", verts, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [mat])


def den():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "out", "arenas", "HomeWolf.fbx"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    meshes = {}
    for o in [o for o in new if o.type == "MESH"]:
        me = o.data.copy()
        me.transform(o.matrix_world)
        pts = [v.co for v in me.vertices]
        mid = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
        me.transform(Matrix.Translation(-mid))
        meshes[o.name.split(".")[0]] = me
    for o in new:
        bpy.data.objects.remove(o)
    m = plain("den", (255, 255, 255))
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(HERE, "out", "arenas", "HomeWolf.png"))
    m.node_tree.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    mx, my, mz = data["middle"]
    for name, x, y, z in data["den"]:
        me = next((v for k, v in meshes.items() if k.endswith(name)), None)
        if not me:
            print(f"!! no den mesh {name}: {sorted(meshes)}")
            continue
        me.materials.clear()
        me.materials.append(plain("glow", (95, 224, 220)) if name == "Glow" else m)
        o = bpy.data.objects.new(name, me)
        o.location = bl(mx + x, my + y, mz + z)
        scene.collection.objects.link(o)


def pines():
    for x, y, z, s in data["pines"]:
        for base, r, h, kind in ((0, 1.2, 10, "trunk"), (7, 8.5, 14, "needle"), (14, 6.5, 13, "needle"), (21, 4.2, 12, "needle")):
            bpy.ops.mesh.primitive_cone_add(vertices=9, radius1=r * s, radius2=0.3 if kind == "needle" else r * s * 0.7, depth=h * s, location=bl(x, y + (base + h / 2) * s, z))
            bpy.context.object.data.materials.append(plain(kind, (70, 50, 38) if kind == "trunk" else (46, 66, 44)))


VIEWS = {
    "view": dict(pos=(-5950, 122, -625), look=(-5966, 103, -678), fov=76),
    "far": dict(pos=(-5958, 128, -500), look=(-5963, 106, -660), fov=52),
    "door": dict(pos=(-5960, 109, -598), look=(-5964, 106, -680), fov=72),
    "top": dict(pos=(-5963, 420, -650.1), look=(-5963, 100, -650), ortho=150),
}

ground()
boulders()
parts()
den()
pines()
for x, y, z in ((-5958, 100, -645), (-5998, 107, -651)):
    a = bl(x, y, z)
    obj("man", [a + Vector((i, j, k)) for i in (-1, 1) for j in (-0.6, 0.6) for k in (0, 5.5)],
        [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [plain("man", (60, 90, 190))])
R["world"](False)
R["lamp"]("SUN", 4.5, (255, 214, 164), direction=(0.45, -0.55, -0.6), size=0.03)
R["lamp"]("SUN", 1.8, (160, 188, 232), direction=(-0.55, -0.2, -0.7), size=0.5)
os.makedirs(OUT, exist_ok=True)
for name in arg("--views", "view,far,door,top").split(","):
    v = VIEWS[name]
    R["camera"](bl(*v["pos"]), bl(*v["look"]), v.get("fov"), v.get("ortho"))
    path = os.path.join(OUT, f"{name}.png")
    R["render"](path, int(arg("--samples", "16")), 1280, 800)
    print(f"mob shot {path}")
