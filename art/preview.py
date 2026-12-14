"""Flat colour preview of the kit: run after kit.py, hides the houses and lines the props up."""
import bpy

m = bpy.data.materials.get("kit_preview")
if not m:
    m = bpy.data.materials.new("kit_preview")
    m.use_nodes = True
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    a = t.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "col"
    t.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9

POS = {"TreeA": (0, 0), "Blossom": (15, 0), "Pine": (29, 0), "Lamp": (39, 0), "Stall": (50, 0),
       "Barrel": (2, -18), "Crate": (8, -18), "Bench": (16, -18), "Fence": (28, -18), "Bush": (39, -18), "Rock": (49, -18)}
for o in bpy.data.collections["fae_kit"].objects:
    o.data.materials.clear()
    o.data.materials.append(m)
    n = o.name.split("_")[0]
    o.hide_set(n.startswith("House"))
    o.hide_render = n.startswith("House")
    if n in POS:
        o.location = (*POS[n], 0)
