"""Forge street kit: preview renders and export.
blender -b --factory-startup --python art/forge_street_scene.py -- [--norender] [--export] [--view N[,M]] [--only NAME] [--inside]
--only NAME renders one piece from four sides (and from inside with --inside). Writes art/out/forge_street_*.png.
--export writes art/out/ForgeStreetKit.fbx and src/server/Map/ForgeStreetData.luau.
"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
exec(open(os.path.join(HERE, "forge_kit.py")).read())
exec(open(os.path.join(HERE, "forge_street_kit.py")).read())
BUILDINGS = os.path.join(HERE, "parts", "forge_buildings.py")
if os.path.exists(BUILDINGS):
    exec(open(BUILDINGS).read())

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ONLY = ARGS[ARGS.index("--only") + 1] if "--only" in ARGS else None

PIECES = build_streets() + (build_buildings() if "build_buildings" in globals() else [])
if ONLY:
    PIECES = [p for p in PIECES if p.name == ONLY]
NEW = {p.name for p in PIECES}
SUPPORT = [] if ONLY else [forge_house("FHouseA", 11, 14, 11, 2), forge_house("FHouseC", 13, 12, 12, 1), anvil_piece("FAnvil"), ingots("FIngots"),
                           coal("FCoal"), rack("FRack"), bench("FBench"), trough("FTrough"), grind("FGrind"), cart("FCart"), brazier("FBrazierLow", False)]
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
PARTS = {}
for p in PIECES + SUPPORT:
    PARTS[p.name] = (p.objects(kit), p)

placed = []


def put(name, x, y, z=0.0, rz=0.0, s=1.0):
    if name not in PARTS:
        return
    placed.append((name, (x, y, z), rz, (s, s, s)))
    p = PARTS[name][1]
    for prop in getattr(p, "props", []):
        n, px, py, pz, prz = prop
        c, sn = math.cos(rz), math.sin(rz)
        if n in PARTS:
            placed.append((n, (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s, z + pz * s), rz + prz, (s, s, s)))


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
        VIEWS.append({"pos": (c.x + (hi.x - lo.x) * 0.3, lo.y + 2.2, 2.6), "look": (c.x - (hi.x - lo.x) * 0.2, hi.y - 1, 2.0), "fov": 85})
        VIEWS.append({"pos": (c.x, lo.y - 7, 2.5), "look": (c.x, c.y + 2, 2.5), "fov": 70})
else:
    # a stair street with the new buildings on both sides, a slag channel and bridge at its foot
    for k in range(3):
        put("FSFlight", 0, 12 + k * (STEPS_S * STEP_RUN_S + 4), k * STEPS_S * STEP_RISE_S)
        for x in (-FLIGHT_W_S / 2 - 0.5, FLIGHT_W_S / 2 + 0.5):
            put("FSRailStair", x, 12 + k * (STEPS_S * STEP_RUN_S + 4), k * STEPS_S * STEP_RISE_S)
    put("FForgeHall", -16, 18, 3.75, -math.pi / 2)
    put("FShop", 15, 16, 3.75, math.pi / 2)
    put("FTerrace", -14, 38, 7.5, -math.pi / 2)
    put("FWarehouse", 18, 40, 7.5, math.pi / 2)
    put("FBellTower", -10, -16, 0, 0.3)
    put("FHouseA", 14, -14, 0, math.pi / 2)
    put("FSBridge", 0, 2, 0, math.pi / 2)
    put("FSLamp", -6, 6, 0)
    put("FSLamp", 6, 34, 7.5)
    put("FSWallLantern", 9.3, 22, 7.5, math.pi / 2)
    put("FSGrand", 40, -30, 0, 0)
    put("FSGrandLanding", 40, -30 + 6 * GRAND_RUN, 6 * GRAND_RISE, 0)
    put("FSEmberTree", -24, -6, 0, 0.4)
    put("FSEmberTreeB", -30, 8, 0, 1.4)
    put("FSVent", -22, -24, 0)
    put("FSScree", -34, -20, 0)
    put("FSColumns", -40, 20, 0)
    put("FSColumnsB", -36, 34, 0, 0.6)
    put("FSShrine", 26, 2, 0, math.pi / 2)
    for x in (-26, -22, -18, -14, -10, 10, 14, 18, 22):
        for y in (-1.3, 5.3):
            put("FSRail", x, y, 0)
    VIEWS = [
        {"pos": (6, -40, 20), "look": (0, 16, 4), "fov": 58},
        {"pos": (-2, 4, 3), "look": (0, 34, 8), "fov": 70},
        {"pos": (-48, -36, 18), "look": (-28, 4, 3), "fov": 58},
        {"pos": (56, -52, 16), "look": (40, -12, 6), "fov": 55},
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

bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.03))
bpy.context.object.data.materials.append(material("Cobble"))
if not ONLY:
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2, -1.4))
    lava = bpy.context.object
    lava.scale = (80, 6, 1)
    lava.data.materials.append(material("Magma"))

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.32, 0.16, 0.12, 1)
bg.inputs["Strength"].default_value = 0.55
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 2.2
sun.color = (1.0, 0.6, 0.38)
sun.angle = 0.05
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = Vector((-0.5, 0.6, -0.35)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(so)
for l in LIGHTS + FIRES:
    pl = bpy.data.lights.new("l", "POINT")
    pl.energy = 160
    pl.color = (1.0, 0.55, 0.22)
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
    print("  ", n, sum(t for _, _, _, t in parts), "tris", len(parts), "meshes", len(COLLIDERS.get(n, [])), "colliders", len(MARKS.get(n, [])), "marks")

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
        scene.render.filepath = os.path.join(HERE, "out", "forge_street_%s%d.png" % ((ONLY + "_") if ONLY else "", i))
        bpy.ops.render.render(write_still=True)

if "--export" in ARGS and not ONLY:
    bpy.context.view_layer.layer_collection.children["kit"].exclude = False
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.select_set(o.name.split("__")[0] in NEW)
    bpy.context.view_layer.objects.active = next(o for o in kit.objects if o.select_get())
    bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "out", "ForgeStreetKit.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, add_leaf_bones=False, bake_anim=False)

    def rb(v):
        return (-v[0], v[2], v[1])

    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)

    out = ["-- generated by art/forge_street_scene.py", "return {", "\tpieces = {"]
    used = set()
    for p in PIECES:
        parts = PARTS[p.name][0]
        used |= {m for m, o, c, t in parts}
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))} }}' for m, o, c, t in parts)
        ls = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.lights)
        sm = ", ".join(f"{{ {fmt(rb(l))} }}" for l in p.smoke)
        fi = ", ".join(f"{{ {fmt(rb(l))} }}" for l in getattr(p, "fires", []))
        out.append(f"\t\t{p.name} = {{ meshes = {{ {ms} }}, lights = {{ {ls} }}, smoke = {{ {sm} }}, fires = {{ {fi} }} }},")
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
    out += ["\t},", f"\tstep = {{ rise = {STEP_RISE_S}, run = {STEP_RUN_S}, count = {STEPS_S}, width = {FLIGHT_W_S} }},",
            f"\tgrand = {{ rise = {GRAND_RISE:.5f}, run = {GRAND_RUN:.5f}, width = {GRAND_W} }},", "}"]
    open(os.path.join(HERE, "..", "src", "server", "Map", "ForgeStreetData.luau"), "w").write("\n".join(out) + "\n")
    print("EXPORTED", sorted(NEW))
