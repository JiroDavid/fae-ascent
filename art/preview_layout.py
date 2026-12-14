"""Renders the baked kit to art/out/preview.png. Run on art/out/kit_baked.blend."""
import bpy
from mathutils import Vector

POS = {"HouseA": (0, 0), "HouseB": (26, 0), "HouseC": (52, 0), "TreeA": (70, 0), "Blossom": (84, 0), "Pine": (97, 0),
       "Lamp": (2, -26), "Stall": (14, -26), "Barrel": (26, -26), "Crate": (33, -26), "Bench": (43, -26),
       "Fence": (57, -26), "Bush": (71, -26), "Rock": (84, -26)}
for o in bpy.data.collections["fae_kit"].objects:
    o.location = (*POS[o.name.split("_")[0]], 0)

scene = bpy.context.scene
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
target, eye = Vector((49, -6, 9)), Vector((58, -150, 75))
cam.location = eye
cam.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 58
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
scene.render.filepath = r"E:\Roblox Games\anime-fighter\art\out\preview.png"
bpy.ops.render.render(write_still=True)
