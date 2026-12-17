import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
exec(open(os.path.join(HERE, "vibe_kit.py")).read())
FALLS = [((-18, 90, 49), 8), ((35, 92, 38), 10), ((52, 92, 39), 5), ((9, 143, 32), 11), ((-27, 58, 28), 5), ((66, 62, 26), 5)]
COLLIDERS = {}
for _part in ("cliffs", "ship", "interiors", "water"):
    _path = os.path.join(HERE, "parts", _part + ".py")
    if os.path.exists(_path):
        exec(open(_path).read())

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PIECES = [rock("RockA", 1), rock("RockB", 2), rock("RockC", 3, 0.8),
          bush("BushA", 1, "Leaves", 2.6, 16, 3.4), bush("BushB", 2, "LeavesFine", 2.0, 16, 2.6),
          bush("FlowersP", 3, "FlowerPink", 1.5, 8, 2.0), bush("FlowersW", 4, "FlowerWhite", 1.5, 8, 2.0),
          vines("VinesA", 5, 9, 12), vines("VinesB", 6, 6, 7),
          tree("OakA", 1, "Leaves", 18), tree("OakB", 2, "LeavesFine", 14), tree("Sakura", 3, "Blossom", 17),
          step("StepA", 1, 10), step("StepB", 2, 10), wall("WallA", 1, 12, 8), wall("WallB", 2, 12, 8, "StoneDark"),
          fence("Fence", 1), lantern_post("LampPost"), hanging("Hanging"), barrel("Barrel"), crate("Crate"),
          deck("Deck", 1), pierpost("PostLamp", True), pierpost("PostBare", False),
          house("HouseA", 1, 14, 11, 2, "Slate"), house("HouseB", 2, 11, 9, 1, "SlateRed"), house("HouseC", 3, 12, 12, 1, "Slate"),
          bridge("Bridge", 40, 1), tower("Tower", 1), boat("Ship", False), boat("Skiff", True),
          mountain("PeakA", 1), mountain("PeakB", 5),
          walkway("Walk", 1), garland("Garland", 46, 1), reeds("Reeds", 1), lilies("Lilies", 1), stall("Stall", 1, "SlateRed")]

PIECES += EXTRA_PIECES
kit = bpy.data.collections.new("kit")
scene.collection.children.link(kit)
PARTS = {}
SMOKE = {}
for p in PIECES:
    PARTS[p.name] = (p.objects(kit), p.lights)
    SMOKE[p.name] = p.smoke

placed = []
def put(name, x, y, z, rz=0.0, s=(1, 1, 1)):
    if isinstance(s, (int, float)):
        s = (s, s, s)
    placed.append((name, (x, y, z), rz, s))

R = random.Random(42)
def rnd(a, b):
    return R.uniform(a, b)

def mass(x0, x1, y0, y1, top, step_=6.0, size=1.0):
    y = y0
    while y <= y1:
        x = x0
        while x <= x1:
            z = top - 4 * size
            while z > -8:
                put(R.choice(["RockA", "RockB", "RockC"]), x + rnd(-2, 2), y + rnd(-2, 2), z, rnd(0, 6.28),
                    (size * rnd(0.85, 1.25), size * rnd(0.85, 1.25), size * rnd(0.9, 1.4)))
                if y < 115 and R.random() < 0.16:
                    put(R.choice(["BushA", "BushB", "BushB", "FlowersP"]), x + rnd(-3, 3), y - 4 * size + rnd(-1.5, 1), z + rnd(1, 4), rnd(0, 6.28), rnd(0.55, 1.0))
                if y < 115 and R.random() < 0.07:
                    put("VinesB", x + rnd(-3, 3), y - 5 * size, z + rnd(2, 5), rnd(-0.6, 0.6), rnd(0.7, 1.2))
                z -= 7.5 * size
            x += step_ * size
        y += step_ * size

def dress(x, y, z, spread, n, kinds=("BushA", "BushB", "BushB", "FlowersP", "FlowersW")):
    for _ in range(n):
        put(R.choice(kinds), x + rnd(-spread, spread), y + rnd(-spread, spread), z + rnd(-0.3, 0.8), rnd(0, 6.28), rnd(0.6, 1.25))

# stairs from the viewer's ledge down to the dock
top, rise, run = 27.0, 1.0, 1.75
y, z, i = -46.0, top, 0
while z > 3.0:
    landing = i in (8, 17)
    for _ in range(3 if landing else 1):
        cx = -17 + 3.0 * math.sin((y + 46) * 0.085)
        put(R.choice(["StepA", "StepB"]), cx, y, z, rnd(-0.02, 0.02))
        y += 2.2 if landing else run
    if i % 2 == 0:
        put("WallB", cx - 0.5, y, z - 9.2, rnd(-0.04, 0.04), (0.9, 2.4, 1.0))
    if i % 4 == 1:
        put("Fence", cx + 5.6, y, z - 0.6, math.pi / 2 + rnd(-0.06, 0.06), 0.85)
    if i % 7 == 2:
        put("LampPost", cx + 5.6, y + 3, z - 2.2, rnd(-0.3, 0.3))
    if i % 3 == 0:
        dress(cx - 6.2, y, z - 0.2, 1.1, 3)
        dress(cx + 6.8, y, z - 2.5, 1.2, 1, ("BushB",))
    z -= rise
    i += 1
foot_y = y
dress(-25, -40, top, 3, 9)
put("Crate", -13, -37, 19.0, 0.3)
put("Barrel", -21.5, -27, 13.5)
put("Barrel", -20, -25, 13.2, 0.5, 0.8)

# left cliff with house, balcony lanterns and vines
mass(-46, -34, -44, 40, 40, 8.0, 1.15)
mass(-30, -27, -44, 6, 14, 6.0, 0.9)
put("WallA", -25.5, -20, 8, math.pi / 2, 1.2)
put("WallB", -25.5, -6, 0, math.pi / 2, 1.3)
for yy in (-40, -28, -14, 0, 14, 30):
    put("VinesA", -29.5 + rnd(-1.5, 1.5), yy, rnd(26, 38), math.pi / 2 + rnd(-0.2, 0.2), rnd(0.9, 1.3))
    dress(-30, yy + 4, rnd(18, 36), 2, 4, ("BushA", "BushB"))
put("Hanging", -23, -30, 33, 0, 1.05)
put("Hanging", -27, -4, 23, 0.15, 0.8)
put("HouseC", -33, -2, 24, math.pi / 2)
put("HouseB", -29, 26, 14, math.pi / 2 - 0.25)
mass(-30, -26, 20, 34, 14, 6.0, 0.9)
put("HouseB", -22, foot_y + 24, 3, math.pi / 2 - 0.5, 1.0)
put("OakB", -38, 14, 34, 1.0, 1.1)
put("OakA", -40, -34, 36, 2.0)

# balconies linking the left-hand houses
for x, yy, z, a in ((-25, -20, 19, 0), (-25, -8, 19, 0), (-24.5, 8, 16, 0), (-22.5, 20, 12, -0.25), (-26, -30, 27, 0.05), (-25, 34, 10, 0.1)):
    put("Walk", x, yy, z, math.pi / 2 + a)

# dock, pier and boats
y = foot_y
while y < foot_y + 34:
    put("Deck", -14, y + 4, 3.0, rnd(-0.02, 0.02))
    if not foot_y + 17 < y + 4 < foot_y + 31:
        put("PostLamp" if int(y) % 3 == 0 else "PostBare", -9.6, y + 4, 2.6)
    put("PostBare", -18.4, y + 0.5, 2.4)
    y += 8
for k in range(5):
    put("Deck", -6 + k * 8, foot_y + 24, 2.9, math.pi / 2 + rnd(-0.02, 0.02))
    put("PostLamp" if k % 2 == 0 else "PostBare", -4 + k * 8, foot_y + 19.6, 2.5)
    put("PostBare", -8 + k * 8, foot_y + 28.4, 2.5)
put("PostLamp", 30, foot_y + 28, 2.5)
put("Crate", -15, foot_y + 9, 3.0, 0.5)
put("Barrel", -16.5, foot_y + 12, 3.0)
put("Barrel", 6, foot_y + 22, 2.9)
put("Crate", 24, foot_y + 25, 2.9, 0.2, 0.8)
put("Ship", 17, foot_y + 40, 0.0, 0.12)
put("Skiff", -1, foot_y + 9, 0.0, 1.2)
put("Skiff", 14, -18, 0.0, -0.4)
put("Skiff", 26, 58, 0.0, 2.3)

# right side: rock islet in front, terraced town cliffs behind
mass(22, 28, -30, -24, 5, 5.0, 0.8)
put("LampPost", 24, -27, 4.6)
dress(26, -27, 5, 3, 7)
for bx, byy, h, hz in ((40, 40, 14, "HouseA"), (49, 14, 24, "HouseB"), (48, 70, 26, "HouseC"), (58, 42, 34, "HouseB")):
    mass(bx - 6, bx + 8, byy - 6, byy + 6, h, 7.0, 1.1)
    put(hz, bx - 2, byy, h - 0.5, -math.pi / 2 + rnd(-0.3, 0.3))
    put("Sakura", bx + 4, byy + 7, h, rnd(0, 6), rnd(0.8, 1.1))
    put("OakB", bx + 2, byy - 9, h - 2, rnd(0, 6))
    dress(bx - 7, byy, h, 4, 8)
    put("VinesA", bx - 9, byy, h - 1, -math.pi / 2, 1.2)

# right-hand waterfront
for k in range(4):
    put("Deck", 29, 26 + k * 8, 2.6, rnd(-0.03, 0.03))
    put("PostLamp" if k % 2 == 0 else "PostBare", 24.8, 26 + k * 8, 2.2)
put("Crate", 30, 30, 2.6, 0.4)
put("Barrel", 31, 44, 2.6)
mass(30, 36, 2, 14, 7, 5.0, 0.8)
put("HouseB", 34, 8, 6, -math.pi / 2 + 0.35, 1.0)
put("Sakura", 31, -1, 7, 1.0, 0.65)
dress(30, 10, 7, 5, 10)
put("StepA", 28, 14, 5.5, math.pi / 2, 0.6)
put("Skiff", 8, -2, 0.0, 0.7, 1.1)

put("Garland", 8, foot_y + 16, 24, 0.12)
put("Garland", 14, 62, 27, -0.08, 1.15)
put("Stall", -15, foot_y + 29, 3.0, 0.9, 0.9)
put("Stall", 29.5, 37, 2.6, -math.pi / 2, 0.85)
# near right shore
for k in range(3):
    put("Deck", 22 + k * 8, -10, 2.4, math.pi / 2 + rnd(-0.03, 0.03))
    put("PostLamp" if k != 1 else "PostBare", 20 + k * 8, -14.2, 2.0)
    put("PostBare", 24 + k * 8, -5.8, 2.0)
put("Stall", 33, -9.5, 2.4, -0.2, 0.8)
put("Crate", 26, -8, 2.4, 0.7, 0.8)
put("Barrel", 28, -12, 2.4, 0, 0.8)
put("Skiff", 16, -3, 0.0, 0.3)
mass(36, 42, -36, -18, 14, 6.0, 0.9)
put("OakB", 37, -24, 13, 2.2, 0.8)
dress(34, -26, 9, 4, 10)
for x, yy in ((-9, -20), (-8, 2), (21, -30), (29, -22), (-22, 40), (27, 62), (-16, 66), (34, 20), (-10, -38)):
    put("Reeds", x + rnd(-1, 1), yy, 0.0, rnd(0, 6), rnd(0.7, 1.2))
    put("Lilies", x + (rnd(2, 5) if x < 0 else -rnd(2, 5)), yy + rnd(-3, 3), 0.0, rnd(0, 6), rnd(0.7, 1.1))

# back: cliff wall with gap, stone arch bridge, waterfalls and a high tower
mass(-52, -12, 100, 118, 52, 9.0, 1.45)
mass(30, 76, 104, 122, 40, 9.0, 1.4)
mass(70, 82, 70, 100, 34, 9.0, 1.3)
mass(-46, -34, 52, 90, 30, 8.0, 1.2)
for x, yy, h in ((-24, 92, 24), (40, 94, 18), (64, 96, 20), (-40, 56, 12), (60, 66, 14)):
    put("HouseB", x, yy - 6, h, rnd(-0.4, 0.4), 0.7)
    mass(x - 2, x + 2, yy - 5, yy - 3, h, 4.0, 0.75)
    dress(x, yy - 10, h, 3, 6)
put("Bridge", 9, 96, 22)
for x, yy, h in ((-44, 92, 31), (-24, 90, 52), (-14, 112, 54), (38, 96, 40), (62, 98, 42), (-36, 62, 30)):
    put("VinesA", x, yy, h, rnd(-0.3, 0.3), rnd(1.3, 2.1))
    dress(x, yy + 3, h + 1, 5, 8, ("BushA", "BushA", "BushB"))
    put(R.choice(["OakA", "Sakura", "OakB"]), x + rnd(-6, 6), yy + rnd(8, 14), h - 1, rnd(0, 6), rnd(0.8, 1.25))
for x, yy, h in ((-48, 108, 50), (-30, 116, 52), (48, 112, 40), (70, 110, 40), (74, 80, 33), (-42, 76, 29)):
    put(R.choice(["OakA", "OakB", "Sakura"]), x, yy, h, rnd(0, 6), rnd(0.9, 1.4))
put("Tower", 56, 110, 39, 0.3, 1.1)
put("HouseA", -26, 108, 51, 0.2, 0.9)
put("HouseB", 34, 108, 39, -0.3, 0.9)
put("HouseB", -38, 66, 29, 0.9, 0.9)
mass(-4, 24, 150, 160, 34, 9.0, 1.3)
put("Tower", 8, 156, 33, 0, 0.9)
put("PeakA", -130, 330, -10, 0.4, 1.25)
put("PeakB", 60, 420, -10, 2.0, 1.5)
put("PeakA", 210, 300, -15, 3.1, 1.0)
put("PeakB", -260, 200, -15, 1.0, 0.9)

CAMERA = {"pos": (-4, -68, 52), "look": (-4, 8, 13), "fov": 68}

placed += EXTRA_PLACED

LIGHTS = []
view = bpy.data.collections.new("view")
scene.collection.children.link(view)
for name, pos, rz, s in placed:
    m = Matrix.Translation(pos) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((*s, 1))
    parts, lights = PARTS[name]
    for mat, ob, centre, tris in parts:
        o = bpy.data.objects.new(ob.name + "_i", ob.data)
        o.matrix_world = m
        view.objects.link(o)
    for l in lights:
        LIGHTS.append(m @ Vector(l))
bpy.context.view_layer.layer_collection.children["kit"].exclude = True

def emissive(name, col, strength=1.0, rough=0.1, metallic=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Alpha"].default_value = alpha
    if strength:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

bpy.ops.mesh.primitive_plane_add(size=1400, location=(0, 200, 0))
bpy.context.object.data.materials.append(emissive("water", (0.01, 0.2, 0.2), 0.15, 0.06, 0.4))
for (x, y, z), w in FALLS:
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z / 2), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.scale = (w, z, 1)
    m = emissive("fall", (0.55, 0.75, 0.9), 0.6, 0.4, 0, 0.75)
    o.data.materials.append(m)

cam = bpy.data.cameras.new("cam")
cam.sensor_fit = "VERTICAL"
cam.angle = math.radians(CAMERA["fov"])
co = bpy.data.objects.new("cam", cam)
co.location = CAMERA["pos"]
co.rotation_euler = (Vector(CAMERA["look"]) - Vector(CAMERA["pos"])).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(co)
scene.camera = co
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 4.2
sun.color = (1.0, 0.68, 0.4)
sun.angle = 0.03
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = Vector((-0.65, -0.35, -0.55)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(so)
for i, l in enumerate(LIGHTS):
    if l.y < 70:
        pl = bpy.data.lights.new("l", "POINT")
        pl.energy = 260
        pl.color = (1.0, 0.55, 0.2)
        o = bpy.data.objects.new("l", pl)
        o.location = l + Vector((0.9, -0.9, 0))
        scene.collection.objects.link(o)
w = bpy.data.worlds.new("w")
scene.world = w
w.use_nodes = True
nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.0, (0.95, 0.6, 0.36, 1)
ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.5, (0.12, 0.25, 0.55, 1)
e = ramp.color_ramp.elements.new(0.16)
e.color = (0.62, 0.55, 0.62, 1)
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.7
fill = bpy.data.lights.new("fill", "SUN")
fill.energy = 1.3
fill.color = (0.75, 0.72, 1.0)
fo = bpy.data.objects.new("fill", fill)
fo.rotation_euler = Vector((0.35, 0.75, -0.55)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(fo)

scene.render.engine = "CYCLES"
scene.cycles.samples = 48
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
scene.render.resolution_x, scene.render.resolution_y = 1000, 1250
scene.render.filepath = os.path.join(HERE, "out", "vibe_preview.png")
tris = {(n, m): t for n, (parts, _) in PARTS.items() for m, o, c, t in parts}
print("PLACED", len(placed), "MESHES", len(tris), "DEVICE", scene.cycles.device,
      "TRIS", sum(t for n, *_ in placed for m, o, c, t in PARTS[n][0]))
if "--norender" not in sys.argv:
    bpy.ops.render.render(write_still=True)
if "--export" in sys.argv:
    bpy.context.view_layer.layer_collection.children["kit"].exclude = False
    bpy.ops.object.select_all(action="DESELECT")
    for o in kit.objects:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(HERE, "out", "VibeKit.fbx"), use_selection=True, object_types={"MESH"},
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, mesh_smooth_type="FACE", use_triangles=True, add_leaf_bones=False, bake_anim=False)
    def rb(v):
        return (-v[0], v[2], v[1])
    def fmt(v):
        return ", ".join(f"{a:.3f}".rstrip("0").rstrip(".") for a in v)
    out = ["-- generated by art/vibe_scene.py", "return {", "\tpieces = {"]
    for n, (parts, lights) in PARTS.items():
        ms = ", ".join(f'{{ "{m}", {fmt(rb(c))} }}' for m, o, c, t in parts)
        ls = ", ".join(f"{{ {fmt(rb(l))} }}" for l in lights)
        sm = ", ".join(f"{{ {fmt(rb(l))} }}" for l in SMOKE[n])
        out.append(f"\t\t{n} = {{ meshes = {{ {ms} }}, lights = {{ {ls} }}, smoke = {{ {sm} }} }},")
    out += ["\t},", "\tcolliders = {"]
    for n, boxes in COLLIDERS.items():
        rows = []
        for cx, cy, cz, sx, sy, sz, rz, ry in boxes:
            rows.append(f"{{ {fmt(rb((cx, cy, cz)))}, {fmt((sx, sz, sy))}, {rz:.4f}, {ry:.4f} }}")
        out.append(f"\t\t{n} = {{ {', '.join(rows)} }},")
    out += ["\t},", "\tmats = {"]
    for k, (tex, tile, tint, rough) in MATS.items():
        out.append(f'\t\t{k} = {{ tex = "{tex or ""}", tile = {tile}, tint = {{ {fmt(tint)} }} }},')
    out.append("\t},")
    out.append("\tplaced = {")
    for n, pos, rz, s in placed:
        out.append(f'\t\t{{ "{n}", {fmt(rb(pos))}, {rz:.3f}, {fmt((s[0], s[2], s[1]))} }},')
    out.append("\t},")
    out.append("\tfalls = { " + ", ".join(f"{{ {fmt(rb(p))}, {w} }}" for p, w in FALLS) + " },")
    out.append(f'\tcamera = {{ pos = {{ {fmt(rb(CAMERA["pos"]))} }}, look = {{ {fmt(rb(CAMERA["look"]))} }}, fov = {CAMERA["fov"]} }},')
    out.append("}")
    open(os.path.join(HERE, "..", "src", "server", "Map", "VibeData.luau"), "w").write("\n".join(out) + "\n")
