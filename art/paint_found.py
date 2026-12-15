"""Foundation paint: the island's flat-palette paint (paint_flat.py: GAIN and WARM darken and warm the stone so it matches the
island in game), except the AsterPlots_* marking meshes, whose bright flat colours are kept as they are.
Every face takes one swatch of a small palette PNG (FoundationPalette.png)."""
import os

import bpy

OUT = r"E:\Roblox Games\anime-fighter\art\out"
os.makedirs(OUT, exist_ok=True)
CELL, GRID = 8, 64
STEP = 40
GAIN = 0.36
WARM = (1.3, 1.02, 0.66)


def enc(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def snap(rgb, bright):
    if bright:
        return tuple(round(enc(v) * STEP) / STEP for v in rgb[:3])
    return tuple(round(enc(v * GAIN * w) * STEP) / STEP for v, w in zip(rgb[:3], WARM))


palette = {}
objs = list(bpy.data.collections["fae_kit"].objects)
for obj in objs:
    bright = obj.name.startswith("AsterPlots")
    attr = obj.data.color_attributes["col"]
    for poly in obj.data.polygons:
        palette.setdefault(snap(attr.data[poly.loop_indices[0]].color, bright), len(palette))
assert len(palette) <= GRID * GRID, f"palette too big: {len(palette)}"
print("palette swatches", len(palette))

size = CELL * GRID
image = bpy.data.images.new("FoundationPalette", size, size)
pixels = [0.0] * (size * size * 4)
for rgb, idx in palette.items():
    gx, gy = idx % GRID, idx // GRID
    for yy in range(CELL):
        for xx in range(CELL):
            o = ((gy * CELL + yy) * size + gx * CELL + xx) * 4
            pixels[o:o + 4] = [rgb[0], rgb[1], rgb[2], 1.0]
image.pixels = pixels
image.filepath_raw = os.path.join(OUT, "FoundationPalette.png")
image.file_format = "PNG"
image.save()

mat = bpy.data.materials.new("FoundationPalette")
mat.use_nodes = True
t = mat.node_tree
bsdf = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
tex = t.nodes.new("ShaderNodeTexImage")
tex.image = image
tex.interpolation = "Closest"
t.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.9

for obj in objs:
    me = obj.data
    bright = obj.name.startswith("AsterPlots")
    attr = me.color_attributes["col"]
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        idx = palette[snap(attr.data[poly.loop_indices[0]].color, bright)]
        u = (idx % GRID + 0.5) / GRID
        v = (idx // GRID + 0.5) / GRID
        for li in poly.loop_indices:
            uv.data[li].uv = (u, v)
    me.materials.clear()
    me.materials.append(mat)
print("painted", len(objs), "meshes")
