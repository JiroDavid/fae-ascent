"""Previews of the monument kit into out/Aster0720/monument_*.png.
blender.exe -b --factory-startup --python art/monument_render.py"""
import math

import bpy
from mathutils import Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
OUT = ART + r"\out\Aster0720\monument_"
bpy.ops.wm.open_mainfile(filepath=ART + r"\out\monument_baked.blend")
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


def monument(x=0.0, y=0.0):
    put(["Monument_Dais", "Monument_Steps"], (x, y, 0))
    put(["Monument_Blade", "Monument_Blade_Glow", "Monument_Rings_Glow", "Monument_RingFrame"], (x, y, 3))
    put(["Monument_Plaque"], (x, y - 8.2, 3))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        put([f"Monument_Lamp_{i + 1}", f"Monument_Lamp_{i + 1}_Glow"], (x + math.cos(a) * 11.3, y + math.sin(a) * 11.3, 2))


def circle(x=0.0, y=0.0):
    put(["Circle_Floor", "Circle_Runes_Glow", "Circle_Obelisk", "Circle_Obelisk_Glow"], (x, y, 0))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        put([f"Circle_Bench_{i + 1}"], (x + math.cos(a) * 17.2, y + math.sin(a) * 17.2, 0.6), a + math.pi / 2 + math.pi)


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


monument()
capsule(5, -16.5, 0)
shot("hero", (0, 0, 18.5), 42, res=(1000, 1400))
shot("front", (0, 0, 18.5), 42, yaw=0, pitch=6, res=(1000, 1400))
shot("player_view", (0, 0, 15), 46, yaw=-18, pitch=-6, res=(1100, 1300), ortho=False)
shot("close_guard", (0, 0, 27), 19, yaw=-20, pitch=8)
shot("close_base", (0, -3, 5), 25, yaw=-25, pitch=28)
clear()
put(["Gate_PlinthA", "Gate_PlinthA_Glow"], (-6, 0, 0))
put(["Gate_PlinthB", "Gate_PlinthB_Glow"], (6, 0, 0))
capsule(0, -5, 0)
shot("plinths", (0, 0, 3.6), 24, yaw=-20, res=(1400, 800))
clear()
circle()
capsule(7, -12, 0.6)
shot("circle", (0, 0, 6), 46, pitch=30, res=(1400, 1100))
shot("obelisk", (0, 0, 10.5), 23, res=(800, 1200))
clear()
put(["Circle_Bench_1"])
put(["Monument_Lamp_1", "Monument_Lamp_1_Glow"], (8, 0, 0))
put(["Monument_Plaque"], (-9, 0, 0))
capsule(4, -2, 0)
shot("props", (0, 0, 4.5), 28, pitch=18, res=(1400, 800))
clear()
monument(-52, 0)
put(["Gate_PlinthA", "Gate_PlinthA_Glow"], (-26, -6, 0))
put(["Gate_PlinthB", "Gate_PlinthB_Glow"], (-14, -6, 0))
circle(16, 0)
put(["Monument_Plaque"], (-30, -20, 0))
put(["Circle_Bench_2"], (-20, -20, 0))
put(["Monument_Lamp_2", "Monument_Lamp_2_Glow"], (-10, -20, 0))
capsule(-40, -17, 0)
shot("sheet", (-14, -4, 14), 118, yaw=-14, pitch=22, res=(2200, 1100))
