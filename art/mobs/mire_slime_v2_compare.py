"""python3 art/mobs/mire_slime_v2_compare.py [N]    the old Mire Slime (left) and the new one (right), as round N."""
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def inside(args):
    import bpy
    import numpy as np
    import look
    import stage
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sides = []
    for kind, shift in (("mire_slime", -4.6), ("mire_slime_v2", 4.6)):
        with open(os.path.join(stage.OUT, kind, kind + ".rig.json")) as f:
            card = json.load(f)
        with bpy.data.libraries.load(os.path.join(stage.OUT, kind, kind + ".blend")) as (src, dst):
            dst.objects = [n for n in card["parts"]]
        obs = dst.objects
        for o in obs:
            bpy.context.scene.collection.objects.link(o)
        from mathutils import Matrix
        for o in obs:
            name = o.name.split(".")[0]
            part = next((p for p in card["parts"] if name == p), name)
            o.data.transform(Matrix.Scale(1.1, 4))
            if kind.endswith("v2"):
                import mire_slime_v2
                clear = mire_slime_v2.CLEAR.get(part)
                if clear and o.data.materials:
                    m = o.data.materials[0].copy()
                    shader = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    for link in list(shader.inputs["Alpha"].links):
                        m.node_tree.links.remove(link)
                    shader.inputs["Alpha"].default_value = 1 - clear
                    if hasattr(m, "surface_render_method"):
                        m.surface_render_method = "DITHERED"
                    o.data.materials[0] = m
            if part == "Puddle":
                o.hide_render = True
        sides.append(([o for o in obs if not o.hide_render], shift, card["tris"]))
    bpy.context.view_layer.update()
    end = f"_round{args[0]}" if args else ""

    def place(turn):
        t = np.radians(turn)
        for obs, shift, _ in sides:
            for o in obs:
                o.location = (shift * np.cos(t), shift * np.sin(t), 0)
                o.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()

    rows = []
    body = [o for s in sides for o in s[0]]
    for night in (False, True):
        stage.studio(night)
        row = []
        for title, turn in (("three quarter", 35), ("front", 0), ("back", 180)):
            place(turn)
            stage.frame(stage.corners(body), turn, 6, 1000, 640)
            row.append(stage.titled(look.shoot(1000, 640), f"{title}, {'night' if night else 'day'}   old | new"))
        rows.append(row)
    stage.studio(False)
    man = stage.block_player()
    ground = bpy.context.scene.objects["ground"]
    row = []
    for title, turn in (("front", 0), ("three quarter", 40), ("side", 90)):
        place(turn)
        t = np.radians(turn)
        man.location = (0, 0, 0)
        man.rotation_euler = (0, 0, t)
        bpy.context.view_layer.update()
        cam = stage.frame(np.concatenate([stage.corners(body), stage.corners([man])]), turn, 12, 1000, 300)
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.ortho_scale = 1000 / (64 / stage.PLAYER)
        tile = look.shoot(1000, 300)
        black = look.plain("black", (0, 0, 0))
        keep = {o: o.data.materials[0] for o in body + [man]}
        ground.hide_render = True
        for o in keep:
            o.data.materials[0] = black
        dark = look.shoot(1000, 300)
        ground.hide_render = False
        for o, m in keep.items():
            o.data.materials[0] = m
        row.append(stage.titled(np.concatenate([tile, dark], 0), f"{title} at 60 studs, true size   old | player | new"))
    rows.append(row)
    stage.save([[stage.caption(f"Mire Slime: old {sides[0][2]} triangles (left), new {sides[1][2]} triangles (right)", 3000, 60)]] + rows,
               "mire_slime_v2_compare" + end)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
        out = os.path.join(HERE, "..", "out", "review", "creatures")
        subprocess.run(["/mnt/e/tools/fae-py/bin/python3", "-c",
                        "import glob,os,sys\nfrom PIL import Image\nfor p in glob.glob(os.path.join(sys.argv[1], 'mire_slime_v2*.png')):\n"
                        "    Image.open(p).convert('RGB').save(p[:-4] + '.jpg', quality=88); os.remove(p)", out], check=True)
