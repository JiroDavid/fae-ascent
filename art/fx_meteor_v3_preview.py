"""Preview of art/out/fx_v3/fx_v3.blend: meteor and hammer with their maps, veins in Neon orange, tail see-through red.
blender -b art/out/fx_v3/fx_v3.blend -P art/fx_meteor_v3_preview.py   -> art/out/fx_v3/preview.png
"""
import bpy, os, math
from mathutils import Vector

OUT = os.path.join(os.path.dirname(bpy.data.filepath), "preview.png")
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        continue
if sc.render.engine == "CYCLES":
    sc.cycles.samples = 24


def mat(name, color, strength=0.0, alpha=1.0, image=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = 0.85
    if image:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(image)
        nt.links.new(t.outputs[0], bsdf.inputs["Base Color"])
    if strength:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = strength
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
    return m


d = os.path.dirname(bpy.data.filepath)
looks = {
    "fx3_meteor": mat("pm", (1, 1, 1), image=os.path.join(d, "fx3_meteor.png")),
    "fx3_meteor_veins": mat("pv", (1.0, 0.27, 0.02), 6),
    "fx3_meteor_tail": mat("pt", (0.7, 0.08, 0.01), 2.5, 0.55),
    "fx3_hammer": mat("ph", (1, 1, 1), image=os.path.join(d, "fx3_hammer.png")),
    "fx3_hammer_veins": mat("phv", (1.0, 0.35, 0.03), 6),
}
place = {"fx3_meteor": (0, 0, 0), "fx3_meteor_veins": (0, 0, 0), "fx3_meteor_tail": (0, 0, 0),
         "fx3_hammer": (4.2, 0, -0.4), "fx3_hammer_veins": (4.2, 0, -0.4)}
for o in bpy.data.objects:
    if o.name in looks:
        o.data.materials.clear()
        o.data.materials.append(looks[o.name])
        o.location = place[o.name]
w = bpy.data.worlds.new("w")
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.03, 0.035, 0.06, 1)
bg.inputs[1].default_value = 0.6
sc.world = w
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.location = (6.5, 8.5, 3.6)
cam.rotation_euler = (Vector((1.6, -0.8, 0.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1100, 620
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("PREVIEW", OUT)
