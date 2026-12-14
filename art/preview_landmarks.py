"""Renders the landmark kit to art/out/landmarks.png. Run on art/out/landmarks_baked.blend."""
import bpy
from mathutils import Vector

POS = {"Wall": (0, 0), "WallTower": (30, 0), "Gate": (70, 0), "Watch": (112, 0),
       "Doors": (170, 0), "Window": (212, -10), "Buttress": (250, 60), "Band": (20, 190)}
for o in bpy.data.collections["fae_kit"].objects:
    o.location = (*POS[o.name.split("_")[0]], 0)

scene = bpy.context.scene
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
target, eye = Vector((104, 0, 30)), Vector((125, -290, 110))
cam.location = eye
cam.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
scene.camera = cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 2.5
sun.rotation_euler = (0.8, 0, 0.5)
scene.collection.objects.link(sun)
world = bpy.data.worlds.new("sky")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.45, 0.6, 0.8, 1)
bg.inputs[1].default_value = 0.7
scene.world = world
scene.view_settings.view_transform = "Standard"
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.render.resolution_x, scene.render.resolution_y = 1800, 900
scene.render.filepath = r"E:\Roblox Games\anime-fighter\art\out\landmarks.png"
bpy.ops.render.render(write_still=True)
