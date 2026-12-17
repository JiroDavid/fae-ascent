import bpy
OUT = r"E:\Roblox Games\anime-fighter\art\out"
bpy.ops.wm.open_mainfile(filepath=OUT + r"\forge_stairs_baked.blend")
s = bpy.context.scene
from mathutils import Vector
cam = s.camera
for name, (loc, tgt) in {"b_3q": ((-15, -16, 9), (0, 10, 4)), "b_sheet": ((6, -30, 14), (3, 6, 2)), "b_close": ((-6, -9, 5), (0, 4, 2))}.items():
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = OUT + "\\forge_stairs_" + name + ".png"
    bpy.ops.render.render(write_still=True)
