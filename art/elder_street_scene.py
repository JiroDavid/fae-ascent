"""Elderwood street kit: preview renders and export.
blender -b --factory-startup --python art/elder_street_scene.py -- [--norender] [--export] [--view N[,M]] [--only NAME] [--inside]
--only NAME renders one piece from four sides (and from inside with --inside). Writes art/out/elder/street_*.png.
--export writes art/out/ElderStreetKit.fbx and src/server/Map/ElderStreetData.luau.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
exec(open(os.path.join(HERE, "elder_kit.py")).read())
exec(open(os.path.join(HERE, "forge_street_kit.py")).read())
exec(open(os.path.join(HERE, "parts", "forge_buildings.py")).read())
exec(open(os.path.join(HERE, "elder_street_kit.py")).read())
exec(open(os.path.join(HERE, "parts", "elder_street_buildings.py")).read())

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ONLY = ARGS[ARGS.index("--only") + 1] if "--only" in ARGS else None
OUTDIR = os.path.join(HERE, "out", "elder")
os.makedirs(OUTDIR, exist_ok=True)

PIECES = build_streets() + build_buildings()
if ONLY:
    PIECES = [p for p in PIECES if p.name == ONLY]
NEW = {p.name for p in PIECES}
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
PARTS = {}
for p in PIECES:
    PARTS[p.name] = (p.objects(kit), p)

placed = []


def put(name, x, y, z=0.0, rz=0.0, s=1.0):
    if name not in PARTS:
        return
    placed.append((name, (x, y, z), rz, (s, s, s)))


def bounds(name):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for mat, ob, centre, tris in PARTS[name][0]:
        for v in ob.data.vertices:
            lo = Vector(tuple(min(a, b) for a, b in zip(lo, v.co)))
            hi = Vector(tuple(max(a, b) for a, b in zip(hi, v.co)))
    return lo, hi


if ONLY:
    put(ONLY, 0, 0, 0, 0)
    lo, hi = bounds(ONLY)
    c = (lo + hi) / 2
    R = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z) * 1.25 + 6
    VIEWS = [{"pos": (c.x + dx * R, c.y + dy * R, c.z + R * 0.45), "look": tuple(c), "fov": 55}
             for dx, dy in ((-0.35, -1), (1, -0.3), (0.3, 1), (-1, 0.35))]
    if "--inside" in ARGS:
        VIEWS.append({"pos": (c.x + (hi.x - lo.x) * 0.25, lo.y + 3.0, 2.6), "look": (c.x - (hi.x - lo.x) * 0.2, hi.y - 1, 2.0), "fov": 85})
        VIEWS.append({"pos": (c.x - 2, lo.y - 7, 2.5), "look": (c.x - 2, c.y + 2, 2.5), "fov": 70})
else:
    rise = STEPS_S * STEP_RISE_S
    run = STEPS_S * STEP_RUN_S
    for k in range(3):
        y = 14 + k * (run + 4)
        put("ESFlight", 0, y, k * rise)
        for x in (-FLIGHT_W_S / 2 - 0.5, FLIGHT_W_S / 2 + 0.5):
            put("ESRailStair", x, y, k * rise)
    put("EShop", -16, 22, rise, -math.pi / 2)
    put("ETerrace", 13, 18, rise * 0.5, math.pi / 2)
    put("EHerbHall", 22, 44, rise * 2, math.pi / 2)
    put("EBellTower", -12, -14, 0, 0.3)
    put("ESBridge", 0, 4, 0, math.pi / 2)
    put("ESPlank", 30, 4, 0, math.pi / 2)
    put("ESLamp", -6, 8, 0, math.pi / 2)
    put("ESLamp", 6, 36, rise * 2, -math.pi / 2)
    put("ESStoneLantern", 8, -6, 0)
    put("ESShrine", 26, -10, 0, math.pi / 2)
    put("ESWall", -34, 6, 0, 0)
    put("ESWall", -46, 6, 0, 0)
    put("ESMoss", -24, -6, 0)
    put("ESMossB", -20, -2, 0)
    put("ESGlowCaps", -27, 0, 0)
    put("ESWallLantern", 9.6, 26, rise, math.pi / 2)
    for x in (-24, -20, -16, 16, 20):
        for y in (-0.5, 8.5):
            put("ESRail", x, y, 0)
    VIEWS = [
        {"pos": (8, -44, 22), "look": (0, 18, 4), "fov": 58},
        {"pos": (-2, 6, 3), "look": (0, 36, 8), "fov": 70},
        {"pos": (-52, -30, 16), "look": (-30, 4, 3), "fov": 58},
        {"pos": (40, -40, 14), "look": (20, 0, 4), "fov": 55},
    ]

LIGHTS, SPIRITS = [], []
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
    for l in getattr(p, "spirits", []):
        SPIRITS.append(m @ Vector(l))
bpy.context.view_layer.layer_collection.children["kit"].exclude = True

bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.03))
gm = bpy.data.materials.new("ground")
gm.use_nodes = True
gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
gb.inputs["Base Color"].default_value = (0.11, 0.2, 0.06, 1)
gb.inputs["Roughness"].default_value = 1
bpy.context.object.data.materials.append(gm)
if not ONLY:
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 4, -1.6))
    water = bpy.context.object
    water.scale = (90, 6, 1)
    water.data.materials.append(material("Water"))

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.42, 0.52, 0.36, 1)
bg.inputs["Strength"].default_value = 0.7
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 3.0
sun.color = (1.0, 0.86, 0.6)
sun.angle = 0.06
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = Vector((-0.6, 0.5, -0.55)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(so)
for pts, col in ((LIGHTS, (1.0, 0.7, 0.36)), (SPIRITS, (0.45, 1.0, 0.7))):
    for l in pts[:200]:
        pl = bpy.data.lights.new("l", "POINT")
        pl.energy = 120
        pl.color = col
        o = bpy.data.objects.new("l", pl)
        o.location = l
        scene.collection.objects.link(o)

scene.render.engine = "CYCLES"
scene.cycles.samples = 32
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

for n in NEW:
    parts, p = PARTS[n]
    print("  ", n, sum(t for _, _, _, t in parts), "tris", len(parts), "meshes", len(COLLIDERS.get(n, [])), "colliders", len(MARKS.get(n, [])), "marks",
          [m for m in MARKS.get(n, []) if m[0].startswith("Door")])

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
        scene.render.filepath = os.path.join(OUTDIR, "street_%s%d.png" % ((ONLY + "_") if ONLY else "", i))
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS and not ONLY:
    bpy.context.view_layer.layer_collection.children["kit"].exclude = False
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.select_set(o.name.split("__")[0] in NEW)
    bpy.context.view_layer.objects.active = next(o for o in kit.objects if o.select_get())
    bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "out", "ElderStreetKit.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, add_leaf_bones=False, bake_anim=False)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)

    out = ["-- generated by art/elder_street_scene.py", "return {", "\tpieces = {"]
    used = set()
    for p in PIECES:
        parts = PARTS[p.name][0]
        used |= {m for m, o, c, t in parts}
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))}, {fmt((o.dimensions.x, o.dimensions.z, o.dimensions.y))} }}' for m, o, c, t in parts)
        ls = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.lights)
        sp = ", ".join(f"{{ {fmt(rb(l))} }}" for l in getattr(p, "spirits", []))
        sm = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.smoke)
        fi = ", ".join(f"{{ {fmt(rb(l))} }}" for l in getattr(p, "fires", []))
        out.append(f"\t\t{p.name} = {{ meshes = {{ {ms} }}, lights = {{ {ls} }}, spirits = {{ {sp} }}, smoke = {{ {sm} }}, fires = {{ {fi} }} }},")
    out += ["\t},", "\tcolliders = {"]
    for p in PIECES:
        boxes = COLLIDERS.get(p.name, [])
        if boxes:
            rows = [f"{{ {fmt(rb((cx, cy, cz)))}, {fmt((sx, sz, sy))}, {rz:.4f}, {ry:.4f} }}" for cx, cy, cz, sx, sy, sz, rz, ry in boxes]
            out.append(f"\t\t{p.name} = {{ {', '.join(rows)} }},")
    out += ["\t},", "\tprops = {"]
    for p in PIECES:
        props = PROPS.get(p.name, [])
        if props:
            rows = ", ".join(f'{{ "{q}", {fmt(rb((x, y, z)))}, {rz:.4f} }}' for q, x, y, z, rz in props)
            out.append(f"\t\t{p.name} = {{ {rows} }},")
    out += ["\t},", "\tmarks = {"]
    for p in PIECES:
        marks = MARKS.get(p.name, [])
        if marks:
            rows = ", ".join(f'{{ "{k}", {fmt(rb((x, y, z)))}, {rz:.4f} }}' for k, x, y, z, rz in marks)
            out.append(f"\t\t{p.name} = {{ {rows} }},")
    out += ["\t},", "\tmats = {"]
    for k in sorted(used):
        if k in MATS:
            tex, tile, tint, rough = MATS[k]
            out.append(f'\t\t{k} = {{ tex = "{tex or ""}", tile = {tile}, tint = {{ {fmt(tint)} }} }},')
    out += ["\t},", f"\tstep = {{ rise = {STEP_RISE_S}, run = {STEP_RUN_S}, count = {STEPS_S}, width = {FLIGHT_W_S} }},", "}"]
    open(os.path.join(HERE, "..", "src", "server", "Map", "ElderStreetData.luau"), "w").write("\n".join(out) + "\n")
    print("EXPORTED", sorted(NEW))
