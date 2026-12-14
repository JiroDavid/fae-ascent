"""Assembles the tower as the builder does. In headless Blender it also renders art/out/spire.png."""
import math

import bpy
from mathutils import Vector

ART = r"E:\Roblox Games\anime-fighter\art"
ORIGIN = Vector(globals().get("AT", (0, 0, 0)))

mat = bpy.data.materials.get("flat_preview")
if not mat:
    mat = bpy.data.materials.new("flat_preview")
    mat.use_nodes = True
    t = mat.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    a = t.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "col"
    t.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9

with bpy.data.libraries.load(ART + r"\out\spire_baked.blend") as (src, dst):
    dst.objects = list(src.objects)
source = {o.name.split(".")[0]: o for o in dst.objects if o and o.type == "MESH"}
coll = bpy.data.collections.new("Tower")
bpy.context.scene.collection.children.link(coll)


lit = bpy.data.materials.new("eerie_preview")
lit.use_nodes = True
b = next(n for n in lit.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0.43, 0.2, 1, 1), 2.0


def put(name, at, scale=1.0, turn=0.0):
    o = source[name].copy()
    if o.get("flat"):
        o.data = o.data.copy()
        o.data.materials.clear()
        o.data.materials.append(lit if "Glow" in name else mat)
    coll.objects.link(o)
    o.location = ORIGIN + Vector(at)
    o.scale = (scale,) * 3
    o.rotation_euler = (0, 0, turn)


for part in ("Spire_Body", "SpireMoss_Body", "SpireGlow_Body", "Boughs_Body", "Canopy_Body", "BoughMoss_Body", "Crown_Body"):
    put(part, (0, 0, 0))
for i in range(5):
    put("Shaft_Body", (0, 0, 630 + i * 610), 1.0 - i * 0.04, i * 0.7)
for z, scale, turn in ((700, 1.0, 0.4), (1420, 0.86, 2.3), (2180, 0.72, 4.4)):
    for part in ("Isle_Body", "IsleTop_Body", "IsleRuin_Body"):
        put(part, (0, 0, z), scale, turn)
for z, scale in ((1060, 1.0), (1800, 0.9), (2600, 0.75)):
    put("Ring_Body", (0, 0, z), scale, z)
for part in ("Portal_Body", "PortalTrim_Body", "PortalDoor_Body", "PortalGlow_Body", "PortalRoots_Body", "PortalMoss_Body", "Skull_Body", "SkullTeeth_Body", "SkullHorn_Body", "SkullSpikes_Body", "SkullGlow_Body"):
    put(part, (0, -290, 0))
if not globals().get("AT"):
    for i in range(9):
        a = math.radians(10 + i * 20)
        name = "Peak" if i % 2 == 0 else "Crag"
        for part in (name + "_Body", name + "Snow_Body"):
            put(part, (math.cos(a) * 1500, math.sin(a) * 1100 + 100, 0), 1.0 + 0.2 * (i % 3))

if bpy.app.background:
    for o in list(bpy.data.objects):
        if o.name not in coll.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    ground = bpy.data.meshes.new("ground")
    ground.from_pydata([(-2400, -2400, -2), (2400, -2400, -2), (2400, 2400, -2), (-2400, 2400, -2)], [], [(0, 1, 2, 3)])
    green = bpy.data.materials.new("green")
    green.diffuse_color = (0.08, 0.18, 0.06, 1)
    green.use_nodes = True
    next(n for n in green.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.08, 0.18, 0.06, 1)
    ground.materials.append(green)
    scene.collection.objects.link(bpy.data.objects.new("ground", ground))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    eye, target = Vector((520, -2100, 130)), Vector((0, 0, 820))
    lens, size = 27, (900, 1300)
    if "--idol" in __import__("sys").argv:
        eye, target = Vector((90, -900, 400)), Vector((0, -340, 430))
        lens, size = 42, (1200, 850)
    cam.location, cam.data.lens, cam.data.clip_end = eye, lens, 20000
    cam.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.rotation_euler = 3.0, (0.85, 0, 0.55)
    scene.collection.objects.link(sun)
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.16, 0.2, 0.34, 1), 0.9
    scene.world = world
    scene.view_settings.view_transform = "Standard"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = ART + r"\out\spire.png"
    bpy.ops.render.render(write_still=True)
