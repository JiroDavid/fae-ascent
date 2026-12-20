"""Previews of the squares kit into out/Aster0720/squares_*.png.
blender.exe -b --factory-startup --python art/squares_render.py"""
import math

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\Aster0720\squares_"
bpy.ops.wm.open_mainfile(filepath=ART + r"\out\squares_baked.blend")
sc = bpy.context.scene
src = {o.name: o for o in bpy.data.collections["fae_kit"].objects}
for o in src.values():
    o.hide_render = True
paint = next(iter(src.values())).data.materials[0]
glow = bpy.data.materials.new("glow")
glow.use_nodes = True
nt = glow.node_tree
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.07, 0.62, 0.66, 1)
em.inputs["Strength"].default_value = 1.15
nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
for o in src.values():
    if o.name.endswith("_Glow"):
        o.data.materials[0] = glow


def plain(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 1.0
    return m


lawn, player = plain("lawn", (0.15, 0.22, 0.08)), plain("player", (0.75, 0.12, 0.08))
stage = bpy.data.collections.new("stage")
sc.collection.children.link(stage)


def put(names, at=(0, 0, 0), yaw=0.0):
    for n in names:
        o = src[n].copy()
        o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
        o.hide_render = False
        stage.objects.link(o)


def capsule(x, y, z):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.9, depth=3.2, location=(x, y, z + 2.5))
    parts = [bpy.context.object]
    for dz in (0.9, 4.1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(x, y, z + dz))
        parts.append(bpy.context.object)
    for p in parts:
        p.data.materials.append(player)
        for c in p.users_collection:
            c.objects.unlink(p)
        stage.objects.link(p)


def clear():
    for o in list(stage.objects):
        bpy.data.objects.remove(o)


bpy.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, -0.01))
ground = bpy.context.object
ground.data.materials.append(lawn)
for name, rot, power in (("key", (48, 0, -38), 3.2), ("fill", (62, 0, 62), 1.0), ("rim", (55, 0, 165), 1.6)):
    light = bpy.data.lights.new(name, "SUN")
    light.energy = power
    light.angle = 0.05
    ob = bpy.data.objects.new(name, light)
    ob.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(ob)
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.33, 0.47, 0.66, 1)
bg.inputs["Strength"].default_value = 0.75
cam = bpy.data.cameras.new("cam")
cam_ob = bpy.data.objects.new("cam", cam)
sc.collection.objects.link(cam_ob)
sc.camera = cam_ob
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"


def shot(name, target, size, yaw=-28, pitch=16, res=(1200, 1200), ortho=True):
    d = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)), -math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)), math.sin(math.radians(pitch))))
    cam.type = "ORTHO" if ortho else "PERSP"
    cam.ortho_scale = size
    cam.lens = 40
    cam.clip_end = 3000
    dist = 300 if ortho else size
    cam_ob.location = Vector(target) + d * dist
    cam_ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = OUT + name + ".png"
    bpy.ops.render.render(write_still=True)


FOUNTAIN = ["Square_Fountain", "Square_Fountain_Glow"]
LAMP = ["Square_Lamp", "Square_Lamp_Glow"]
BOLLARD = ["Square_Bollard", "Square_Bollard_Glow"]
put(FOUNTAIN, (-9, 0, 0))
put(LAMP, (2.5, 0, 0))
put(["Square_Planter"], (8.5, 0, 0))
put(["Square_Bench"], (17, 0, 0))
put(BOLLARD, (23, 0, 0))
capsule(-0.2, -3, 0)
capsule(12.6, -1, 0)
shot("sheet", (4.5, 0, 6), 45, yaw=-10, pitch=16, res=(2200, 1000))
clear()
put(FOUNTAIN)
put(LAMP, (10.5, -2, 0))
capsule(6, -8.5, 0)
shot("hero", (1.5, 0, 6), 25, yaw=-28, pitch=22, res=(1500, 1200))
shot("front", (0, 0, 7), 17.5, yaw=0, pitch=8, res=(1200, 1200))
shot("top", (0, 0, 3), 19, yaw=-20, pitch=52, res=(1200, 1100))
clear()
put(["Square_Planter"], (-6.5, 0, 0))
put(["Square_Bench"], (1.5, 0, 0))
put(BOLLARD, (7.5, 0, 0))
put(LAMP, (12, 0, 0))
capsule(9.8, 0, 0)
shot("props", (2.5, 0, 3.5), 25, yaw=-30, pitch=22, res=(2000, 1100))
