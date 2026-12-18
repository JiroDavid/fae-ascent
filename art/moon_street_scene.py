"""Moonmere street kit: preview render and export.
blender -b --factory-startup --python art/moon_street_scene.py -- [--norender] [--export] [--view N]
Writes art/out/MoonStreetKit.fbx and src/server/Map/MoonStreetData.luau with --export.
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
exec(open(os.path.join(HERE, "vibe_kit.py")).read())
exec(open(os.path.join(HERE, "moon_street_kit.py")).read())

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PIECES = build_moon()
PREVIEW_ONLY = [house("HouseA", 1, 14, 11, 2, "Slate"), house("HouseB", 2, 11, 9, 1, "SlateRed"), house("HouseC", 3, 12, 12, 1, "Slate")]
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
PARTS = {}
for p in PIECES + PREVIEW_ONLY:
    PARTS[p.name] = (p.objects(kit), p)

placed = []


def put(name, x, y, z=0.0, rz=0.0, s=(1, 1, 1)):
    placed.append((name, (x, y, z), rz, s))


# a stair street between two rows of houses, a canal with a bridge at its foot
for k in range(3):
    put("MFlight", 0, 10 + k * (STEPS * STEP_RUN + 4), k * STEPS * STEP_RISE)
    for x in (-FLIGHT_W / 2 - 0.5, FLIGHT_W / 2 + 0.5):
        put("MRailStair", x, 10 + k * (STEPS * STEP_RUN + 4), k * STEPS * STEP_RISE)
put("HouseA", -14, 22, 3.75, -math.pi / 2)
put("MEave", -14 + 6.9, 22, 3.75 + 5.0, -math.pi / 2, (1.0, 1, 1))
put("MNoren", -14 + 7.2, 22 + 14 / 5, 3.75 + 4.75, -math.pi / 2)
put("HouseB", 13, 21.5, 3.75, math.pi / 2)
put("MPaper", 13 - 5.0, 21.5 + 3.5, 3.75 + 4.2, math.pi / 2)
put("HouseC", 14, 9, 0, math.pi / 2)
put("MBridge", 0, -2, 0, math.pi / 2)
put("MLamp", -6, 3, 0)
put("MLamp", 6, 32, 7.5)
put("MToro", 5.5, 2, 0)
put("MCrystal", -6.5, 9, 0)
put("MCrystalB", 7, 16, 3.75, 1.0)
put("MWell", -12, -14, 0)
put("MShrine", 0, 48, 11.25)
put("MGate", 0, 8.5, 0, 0, (1.05, 1, 1))
put("MWillow", 12, -12, 0)
put("MWillowB", -20, 4, 0, 1.3)
put("MBench", -8, -8, 0, 0.4)
put("MFlowerBox", 7.5, 6, 0, 0.0)
for x in (-26, -22, -18, -14, -10, 10, 14, 18, 22):
    for y in (-5.3, 1.3):
        put("MRail", x, y, 0)

VIEWS = [
    {"pos": (5, -34, 16), "look": (0, 14, 4), "fov": 55},
    {"pos": (-3, 2, 3), "look": (0, 30, 8), "fov": 70},
    {"pos": (-18, -16, 6), "look": (0, 0, 1), "fov": 60},
]
view_i = int(ARGS[ARGS.index("--view") + 1]) if "--view" in ARGS else 0
CAMERA = VIEWS[view_i]

LIGHTS = []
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
bpy.context.view_layer.layer_collection.children["kit"].exclude = True

bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.02))
bpy.context.object.data.materials.append(material("Cobble"))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -2, -1.6))
water = bpy.context.object
water.scale = (80, 6, 1)
wm = bpy.data.materials.new("water")
wm.use_nodes = True
wb = next(n for n in wm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
wb.inputs["Base Color"].default_value = (0.05, 0.25, 0.35, 1)
wb.inputs["Roughness"].default_value = 0.05
water.data.materials.append(wm)

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.08, 0.1, 0.22, 1)
bg.inputs["Strength"].default_value = 0.6
sun = bpy.data.lights.new("moon", "SUN")
sun.energy = 0.8
sun.color = (0.6, 0.7, 1.0)
so = bpy.data.objects.new("moon", sun)
so.rotation_euler = Vector((-0.4, 0.5, -0.7)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(so)
for l in LIGHTS:
    pl = bpy.data.lights.new("l", "POINT")
    pl.energy = 120
    pl.color = (1.0, 0.7, 0.4)
    lo = bpy.data.objects.new("l", pl)
    lo.location = l
    scene.collection.objects.link(lo)

cam = bpy.data.cameras.new("c")
cam.angle = math.radians(CAMERA["fov"])
co = bpy.data.objects.new("c", cam)
co.location = CAMERA["pos"]
co.rotation_euler = (Vector(CAMERA["look"]) - Vector(CAMERA["pos"])).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(co)
scene.camera = co
for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        pass
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.filepath = os.path.join(HERE, "out", "preview", f"moon_street_{view_i}.png")

print("PIECES", len(PIECES), "TRIS", {p.name: sum(t for m, o, c, t in PARTS[p.name][0]) for p in PIECES})
if "--norender" not in ARGS:
    bpy.ops.render.render(write_still=True)

if "--export" in ARGS:
    for o in list(view.objects):
        bpy.data.objects.remove(o)
    bpy.context.view_layer.layer_collection.children["kit"].exclude = False
    bpy.ops.object.select_all(action="DESELECT")
    names = {p.name for p in PIECES}
    for o in kit.objects:
        o.select_set(o.name.split("__")[0] in names)
    bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "out", "MoonStreetKit.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, add_leaf_bones=False, bake_anim=False)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)

    out = ["-- generated by art/moon_street_scene.py", "return {", "\tpieces = {"]
    used = set()
    for p in PIECES:
        parts = PARTS[p.name][0]
        used |= {m for m, o, c, t in parts}
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))} }}' for m, o, c, t in parts)
        ls = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.lights)
        out.append(f"\t\t{p.name} = {{ meshes = {{ {ms} }}, lights = {{ {ls} }}, smoke = {{  }} }},")
    out += ["\t},", "\tcolliders = {"]
    for n, boxes in MOON_COLLIDERS.items():
        rows = [f"{{ {fmt(rb((cx, cy, cz)))}, {fmt((sx, sz, sy))}, {rz:.4f}, {ry:.4f} }}" for cx, cy, cz, sx, sy, sz, rz, ry in boxes]
        out.append(f"\t\t{n} = {{ {', '.join(rows)} }},")
    out += ["\t},", "\tmats = {"]
    for k in sorted(used):
        if k in MATS:
            tex, tile, tint, rough = MATS[k]
            out.append(f'\t\t{k} = {{ tex = "{tex or ""}", tile = {tile}, tint = {{ {fmt(tint)} }} }},')
    out += ["\t},", f"\tstep = {{ rise = {STEP_RISE}, run = {STEP_RUN}, count = {STEPS}, width = {FLIGHT_W} }},", "}"]
    open(os.path.join(HERE, "..", "src", "server", "Map", "MoonStreetData.luau"), "w").write("\n".join(out) + "\n")
    print("EXPORTED", sorted(names))
