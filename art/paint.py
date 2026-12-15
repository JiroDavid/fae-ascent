"""Bakes the painted look (soft blotches, corner shade, lit edges, ground gradient) into one map per mesh."""
import os

import bpy

OUT = r"E:\Roblox Games\anime-fighter\art\out"
os.makedirs(OUT, exist_ok=True)


def node(tree, kind, **props):
    n = tree.nodes.new(kind)
    for k, v in props.items():
        setattr(n, k, v)
    return n


def math_(tree, op, a, b=None):
    n = node(tree, "ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            tree.links.new(v, n.inputs[i])
    return n.outputs[0]


def painter(name, image, reach=1.8, cracks=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    t = mat.node_tree
    t.nodes.clear()
    attr = node(t, "ShaderNodeAttribute")
    attr.attribute_name = "col"
    geo = node(t, "ShaderNodeNewGeometry")

    def noise(scale):
        n = node(t, "ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 2
        t.links.new(geo.outputs["Position"], n.inputs["Vector"])
        return n.outputs[0]

    # brush blotches, large and small
    blotch = math_(t, "ADD", math_(t, "MULTIPLY", noise(0.28), 0.55), math_(t, "MULTIPLY", noise(1.7), 0.25))
    blotch = math_(t, "ADD", blotch, 0.6)
    ao = node(t, "ShaderNodeAmbientOcclusion", samples=16)
    ao.inputs["Distance"].default_value = reach
    shade = math_(t, "ADD", math_(t, "MULTIPLY", ao.outputs["AO"], 0.55), 0.45)
    sep = node(t, "ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], sep.inputs[0])
    height = node(t, "ShaderNodeMapRange", clamp=True)
    t.links.new(sep.outputs["Z"], height.inputs["Value"])
    height.inputs["From Min"].default_value = 0
    height.inputs["From Max"].default_value = 30
    height.inputs["To Min"].default_value = 0.82
    height.inputs["To Max"].default_value = 1.12
    bevel = node(t, "ShaderNodeBevel", samples=6)
    bevel.inputs["Radius"].default_value = 0.12
    dot = node(t, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    t.links.new(bevel.outputs[0], dot.inputs[0])
    t.links.new(geo.outputs["True Normal"], dot.inputs[1])
    edge = math_(t, "MINIMUM", math_(t, "MULTIPLY", math_(t, "SUBTRACT", 1.0, dot.outputs["Value"]), 8.0), 1.0)
    value = math_(t, "MULTIPLY", math_(t, "MULTIPLY", blotch, shade), height.outputs[0])
    value = math_(t, "ADD", value, math_(t, "MULTIPLY", edge, 0.22))
    if cracks:
        cell = node(t, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
        cell.inputs["Scale"].default_value = 0.045
        warp = node(t, "ShaderNodeVectorMath", operation="ADD")
        t.links.new(geo.outputs["Position"], warp.inputs[0])
        jitter = node(t, "ShaderNodeTexNoise")
        jitter.inputs["Scale"].default_value = 0.09
        t.links.new(geo.outputs["Position"], jitter.inputs["Vector"])
        push = node(t, "ShaderNodeVectorMath", operation="SCALE")
        t.links.new(jitter.outputs["Color"], push.inputs[0])
        push.inputs["Scale"].default_value = 14
        t.links.new(push.outputs[0], warp.inputs[1])
        t.links.new(warp.outputs[0], cell.inputs["Vector"])
        seam = node(t, "ShaderNodeMapRange", clamp=True)
        t.links.new(cell.outputs["Distance"], seam.inputs["Value"])
        seam.inputs["From Max"].default_value = 0.022
        seam.inputs["To Min"].default_value = 0.45
        value = math_(t, "MULTIPLY", value, seam.outputs[0])
    scaled = node(t, "ShaderNodeVectorMath", operation="SCALE")
    t.links.new(attr.outputs["Color"], scaled.inputs[0])
    t.links.new(value, scaled.inputs["Scale"])
    em = node(t, "ShaderNodeEmission")
    t.links.new(scaled.outputs[0], em.inputs["Color"])
    out = node(t, "ShaderNodeOutputMaterial")
    t.links.new(em.outputs[0], out.inputs["Surface"])
    tex = node(t, "ShaderNodeTexImage")
    tex.image = image
    t.nodes.active = tex
    return mat


def flat(name, image, emit):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    t = mat.node_tree
    bsdf = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    tex = node(t, "ShaderNodeTexImage")
    tex.image = image
    t.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    if emit:
        t.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    return mat


scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
for obj in bpy.data.collections["fae_kit"].objects:
    if obj.get("flat"):
        continue
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.002)
    bpy.ops.uv.pack_islands(margin=0.002, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    size = obj.get("size") or 64 if obj.name.endswith("Glow") else obj.get("size") or 1024 if obj.name.split("_")[0] in ("HouseA", "HouseB", "HouseC", "Wall", "WallTower", "Gate", "Doors", "Watch", "Buttress", "Band", "HallFront", "HallSides", "HallBack", "HallFloor", "HallRoof", "HallRoofR", "HallRoofG", "RuinArch", "RuinWall", "Skull", "SkullTeeth", "SkullHorn", "SkullSpikes") else 512 if obj.name.split("_")[0] in ("FountainWater", "Fountain", "RuinColumn", "RuinPillar", "RuinFallen", "Rubble", "Rune", "Shelf", "Goods", "Hearth", "Forge", "Notice", "Rug", "Counter", "Table") else 512 if obj.name.split("_")[0] in ("TreeA", "Blossom", "Pine", "Bush") else 256
    image = bpy.data.images.new(obj.name, size, size)
    obj.data.materials.clear()
    obj.data.materials.append(painter(obj.name + "_bake", image, obj.get("ao", 1.8), obj.name.startswith("Skull")))
    bpy.ops.object.bake(type="EMIT", margin=4)
    image.filepath_raw = os.path.join(OUT, obj.name + ".png")
    image.file_format = "PNG"
    image.save()
    obj.data.materials.clear()
    obj.data.materials.append(flat(obj.name, image, 2.0 if obj.name.endswith("Glow") else 0))
    print("baked", obj.name)
