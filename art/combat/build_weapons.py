"""Collects the held weapons (art/out/held_weapons/HeldWeapons.fbx, made by art/held_weapons.py) into one small file
the filmstrip renderer can open: art/combat/weapons.blend, and their sizes into weapons.json. Run again only when a weapon mesh changes.

  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --factory-startup \
      --python-exit-code 1 --python art/combat/build_weapons.py

Every mesh ends up in weapon space as the game has it, already turned to Blender axes (x, -z, y): the hand at the
origin, the tip along +Y, the edge along Z.
"""
import bpy, json, os
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
SOURCES = [os.path.join(OUT, "held_weapons"), os.path.join(OUT, "held_weapons_a2b")]

bpy.ops.wm.read_factory_settings(use_empty=True)
kept, sheet = {}, {}
for folder in SOURCES:
    meta = json.load(open(os.path.join(folder, "meta.json")))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(folder, "HeldWeapons.fbx"))
    for ob in [o for o in bpy.data.objects if o not in before]:
        name = ob.name.split(".")[0]
        if ob.type != "MESH" or name not in meta:
            continue
        me = ob.data
        me.transform(ob.matrix_world)
        want_size, want_at = Vector(meta[name]["size"]), Vector(meta[name]["at"])
        # Roblox (x, y, z) = Blender (x, z, -y)
        size = Vector((want_size.x, want_size.z, want_size.y))
        at = Vector((want_at.x, -want_at.z, want_at.y))
        best = None
        # the FBX carries its own axes; take the turn that puts size and middle where the game has them
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    m = (Matrix.Rotation(a * 1.5707963, 3, "X") @ Matrix.Rotation(b * 1.5707963, 3, "Y")
                         @ Matrix.Rotation(c * 1.5707963, 3, "Z"))
                    vs = [m @ v.co for v in me.vertices]
                    lo = Vector([min(v[i] for v in vs) for i in range(3)])
                    hi = Vector([max(v[i] for v in vs) for i in range(3)])
                    err = (hi - lo - size).length + ((hi + lo) / 2 - at).length
                    if best is None or err < best[0] - 1e-3:
                        best = (err, m)
        err, m = best
        print(f"{name:32s} off by {err:.3f}")
        assert err < 0.12, name
        me.transform(m.to_4x4())
        if name in kept:
            # the second folder holds the newer claws and lute
            bpy.data.meshes.remove(kept.pop(name))
        me.name = name
        me.materials.clear()
        mat = bpy.data.materials.new(name)
        png = os.path.join(folder, name + ".png")
        mat.use_nodes = True
        if os.path.exists(png) and "_fae" in name:
            img = bpy.data.images.load(png)
            img.scale(256, 256)
            img.pack()
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = img
            mat.node_tree.nodes.active = node
        me.materials.append(mat)
        me.use_fake_user = True
        kept[name] = me
        sheet[name] = {"size": meta[name]["size"], "at": meta[name]["at"]}
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
for me in list(bpy.data.meshes):
    if me not in kept.values():
        bpy.data.meshes.remove(me)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "weapons.blend"), compress=True)
with open(os.path.join(HERE, "weapons.json"), "w", newline="\n") as f:
    json.dump(sheet, f, indent=1, sort_keys=True)
    f.write("\n")
print("saved", len(kept), "meshes")
