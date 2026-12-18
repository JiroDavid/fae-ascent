"""Forge kit: preview renders and export.
blender -b --factory-startup --python art/forge_scene.py -- [--norender] [--export] [--view N]
Writes art/out/ForgeKit.fbx and src/server/Map/ForgeVibeData.luau with --export.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
exec(open(os.path.join(HERE, "forge_kit.py")).read())

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PIECES = build_all()
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
PARTS = {}
for p in PIECES:
    PARTS[p.name] = (p.objects(kit), p)

placed = []


def put(name, x, y, z=0.0, rz=0.0, s=1.0):
    placed.append((name, (x, y, z), rz, (s, s, s)))
    p = PARTS[name][1]
    for prop in getattr(p, "props", []):
        n, px, py, pz, prz = prop
        c, sn = math.cos(rz), math.sin(rz)
        placed.append((n, (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s, z + pz * s), rz + prz, (s, s, s)))


R = random.Random(3)
# a small forge street to judge the pieces together
put("FHall", 0, 70, 2, 0)
put("FHouseA", -26, 18, 0, 0.25)
put("FHouseD", -30, 40, 1, -0.2)
put("FSmithy", 18, 16, 0, -0.15)
put("FHouseB", 38, 26, 0.5, -0.5)
put("FHouseC", -8, 36, 1, 0.1)
put("FFoundry", 40, 52, 1, -0.6)
put("FChimney", 58, 70, 2, 0)
put("FTower", -46, 62, 2, 0.3)
put("FMonument", 0, -4, 0, 0.0, 1.0)
put("FBrazier", -6, -8, 0)
put("FBrazier", 6, -8, 0)
put("FLamp", -12, 6, 0, 0.3)
put("FLamp", 12, 30, 0, 2.0)
put("FCart", 8, 2, 0, 0.4)
put("FIngots", 12, 6, 0, 0.2)
put("FStall", -16, -6, 0, 0.6)
put("FBannerS", -4, 50, 1, 0)
put("FBannerM", 4, 50, 1, 0)
put("FRuneStone", 22, -6, 0, 0.4)
put("FBoiler", 30, 4, 0, -0.3)
put("FCrane", -40, -10, 0, 0.7)
put("FBasaltA", -62, 30, -2, 0.0)
put("FBasaltB", 56, 20, -1, 1.0)
put("FBasaltC", -20, -18, -1, 0.5)
put("FCrystalA", -56, 38, 6, 0.3)
put("FCrystalB", 52, 26, 5, 1.2)
put("FLavaFall", -70, 50, 0, 0.5)
put("FDeadTree", 28, -14, 0, 0.3)
put("FPine", -34, -2, 0, 0.2)
put("FPineB", -48, 6, 0, 1.1)
put("FDeadTreeB", 44, 2, 0, 2.0)
put("FShrine", -26, 66, 2, 0.4)
put("FGate", 0, 120, 2, 0)
for k in range(3):
    for x in (-12, 0, 12):
        put("FStairs" if (k + x) % 2 else "FStairsB", x, 90 + k * 6 * STEP_RUN, 2 + k * 6 * STEP_RISE, 0)
put("FBridgeS", 60, 100, 2, 1.57)
put("FWall", -30, 92, 2, 0.1)
put("FArchway", -16, 28, 0, 0.3)
put("FAqueduct", 50, 40, 0, 1.2)
put("FRail", 24, -2, 0, 0.0)

VIEWS = [
    {"pos": (-6, -62, 26), "look": (0, 40, 8), "fov": 60},
    {"pos": (34, -12, 6), "look": (14, 18, 4), "fov": 62},
    {"pos": (3, 50.5, 5.5), "look": (0, 88, 5), "fov": 75},
    {"pos": (6, 78, 16), "look": (0, 122, 20), "fov": 68},
]

LIGHTS, FIRES = [], []
view = bpy.data.collections.new("view")
scene.collection.children.link(view)
for name, pos, rz, s in placed:
    m = Matrix.Translation(pos) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((*s, 1))
    parts, p = PARTS[name]
    for mat, ob, centre, tris in parts:
        o = bpy.data.objects.new(ob.name + "_i", ob.data)
        o.matrix_world = m
        view.objects.link(o)
    for l in p.lights:
        LIGHTS.append(m @ Vector(l))
    for f in getattr(p, "fires", []):
        FIRES.append(m @ Vector(f))
bpy.context.view_layer.layer_collection.children["kit"].exclude = True

bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 40, -0.05))
ground = bpy.context.object
ground.data.materials.append(material("Cobble"))

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.32, 0.16, 0.12, 1)
bg.inputs["Strength"].default_value = 0.55
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 2.2
sun.color = (1.0, 0.55, 0.32)
sun.angle = 0.05
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = Vector((-0.5, 0.6, -0.35)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(so)
for l in LIGHTS + FIRES:
    pl = bpy.data.lights.new("l", "POINT")
    pl.energy = 220
    pl.color = (1.0, 0.5, 0.18)
    o = bpy.data.objects.new("l", pl)
    o.location = l + Vector((0, -0.6, 0))
    scene.collection.objects.link(o)

scene.render.engine = "CYCLES"
scene.cycles.samples = 40
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                scene.cycles.device = "GPU"
                break
        except TypeError:
            pass
except KeyError:
    pass
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x, scene.render.resolution_y = 1200, 800

tris = sum(t for n, *_ in placed for m, o, c, t in PARTS[n][0])
print("PLACED", len(placed), "PIECES", len(PIECES), "MESHES", sum(len(v[0]) for v in PARTS.values()), "DEVICE", scene.cycles.device, "TRIS", tris)
for n, (parts, p) in PARTS.items():
    print("  ", n, sum(t for _, _, _, t in parts), "tris", len(parts), "meshes", len(COLLIDERS.get(n, [])), "colliders")

if "--norender" not in ARGS:
    which = [int(a) for a in ARGS[ARGS.index("--view") + 1].split(",")] if "--view" in ARGS else range(len(VIEWS))
    cam = bpy.data.cameras.new("cam")
    cam.sensor_fit = "HORIZONTAL"
    co = bpy.data.objects.new("cam", cam)
    scene.collection.objects.link(co)
    scene.camera = co
    for i in which:
        v = VIEWS[i]
        cam.angle = math.radians(v["fov"])
        co.location = v["pos"]
        co.rotation_euler = (Vector(v["look"]) - Vector(v["pos"])).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(HERE, "out", "forge_preview_%d.png" % i)
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    bpy.context.view_layer.layer_collection.children["kit"].exclude = False
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(kit.objects))
    bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "out", "ForgeKit.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, add_leaf_bones=False, bake_anim=False)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)

    out = ["-- generated by art/forge_scene.py", "return {", "\tpieces = {"]
    for n, (parts, p) in PARTS.items():
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))} }}' for m, o, c, t in parts)
        ls = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.lights)
        sm = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.smoke)
        fi = ", ".join(f"{{ {fmt(rb(l))} }}" for l in getattr(p, "fires", []))
        out.append(f"\t\t{n} = {{ meshes = {{ {ms} }}, lights = {{ {ls} }}, smoke = {{ {sm} }}, fires = {{ {fi} }} }},")
    out += ["\t},", "\tcolliders = {"]
    for n, boxes in COLLIDERS.items():
        if not boxes:
            continue
        rows = []
        for cx, cy, cz, sx, sy, sz, rz, ry in boxes:
            rows.append(f"{{ {fmt(rb((cx, cy, cz)))}, {fmt((sx, sz, sy))}, {rz:.4f}, {ry:.4f} }}")
        out.append(f"\t\t{n} = {{ {', '.join(rows)} }},")
    out += ["\t},", "\tprops = {"]
    for n, props in PROPS.items():
        if props:
            rows = ", ".join(f'{{ "{q}", {fmt(rb((x, y, z)))}, {rz:.4f} }}' for q, x, y, z, rz in props)
            out.append(f"\t\t{n} = {{ {rows} }},")
    out += ["\t},", "\tmats = {"]
    for k, (tex, tile, tint, rough) in MATS.items():
        out.append(f'\t\t{k} = {{ tex = "{tex or ""}", tile = {tile}, tint = {{ {fmt(tint)} }} }},')
    out.append("\t},")
    out.append("}")
    open(os.path.join(HERE, "..", "src", "server", "Map", "ForgeVibeData.luau"), "w").write("\n".join(out) + "\n")
    print("EXPORTED")
