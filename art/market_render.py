"""Previews of the market kit into out/Aster0720/market_*.png.
blender.exe -b --factory-startup --python art/market_render.py"""
import math

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\Aster0720\market_"
bpy.ops.wm.open_mainfile(filepath=ART + r"\out\market_baked.blend")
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


lawn, player = plain("lawn", (0.28, 0.25, 0.2)), plain("player", (0.75, 0.12, 0.08))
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



def piece(name, x=0.0, y=0.0):
    put([n for n in (name, name + "_Glow") if n in src], (x, y, 0))


STALLS = ["Stall_Produce", "Stall_Cloth", "Stall_Potions", "Stall_Blades"]
for n in STALLS + ["Market_Well"]:
    clear()
    piece(n)
    capsule(6.6, -3.5, 0)
    shot(n.split("_")[1].lower(), (0.6, 0, 5.4), 17, yaw=-28, pitch=14, res=(1100, 1000))
clear()
for i, n in enumerate(["Market_Crates_1", "Market_Crates_2", "Market_Barrels_1"]):
    piece(n, -6 + i * 6, 0)
capsule(10, -1, 0)
shot("props", (1.5, 0, 1.8), 20, pitch=22, res=(1400, 700))
clear()
for i, n in enumerate(STALLS):
    piece(n, -24 + i * 14, 4)
piece("Market_Well", -20, -13)
for i, n in enumerate(["Market_Crates_1", "Market_Crates_2", "Market_Barrels_1"]):
    piece(n, -6 + i * 8, -13)
capsule(-12, -11, 0)
shot("sheet", (-3, -3, 4.5), 62, yaw=-10, pitch=20, res=(2200, 1100))
shot("distance", (-3, -3, 5), 70, yaw=18, pitch=9, res=(1600, 700), ortho=False)
