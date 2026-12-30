"""python3 art/mobs/mob_sheet.py <kind> [--round N]      sheet and close views of one of the three mobs, as JPG.

needle_drone and silk_grub share one atlas (hive.py): their parts are D_ and G_ in hive.blend."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
    out = os.path.join(HERE, "..", "out", "review", "creatures")
    subprocess.run(["/mnt/e/tools/fae-py/bin/python3", "-c",
                    "import glob,os,sys\nfrom PIL import Image\nfor p in glob.glob(os.path.join(sys.argv[1], sys.argv[2] + '*.png')):\n"
                    "    Image.open(p).convert('RGB').save(p[:-4] + '.jpg', quality=88); os.remove(p)", out, sys.argv[1]], check=True)
    sys.exit()

SHARED = {"needle_drone": ("hive", "D_"), "silk_grub": ("hive", "G_")}


def load(kind):
    """The parts of one mob, under their own names, standing at the origin."""
    import bpy
    import stage
    source, prefix = SHARED.get(kind, (kind, ""))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, source, source + ".blend"))
    with open(os.path.join(stage.OUT, source, source + ".rig.json")) as f:
        card = json.load(f)
    body = {}
    shift = 0.0
    if source == "hive":
        import hive
        shift = hive.SHIFT[prefix]
    for name in card["parts"]:
        o = bpy.context.scene.objects[name]
        if name.startswith(prefix):
            body[name[len(prefix):]] = o
        else:
            bpy.data.objects.remove(o)
    for name, o in body.items():
        o.name = name
        if shift:
            from mathutils import Matrix
            o.data.transform(Matrix.Translation((-shift, 0, 0)))
    tris = sum(len(o.data.polygons) for o in body.values())
    return body, tris


def inside(args):
    import stage
    kind = args[0]
    body, tris = load(kind)
    obs = list(body.values())
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    stage.TILE_W, stage.TILE_H = 560, 500
    stage.sheet(obs, f"{kind}, {tris} triangles, {len(obs)} parts", kind + end)


if __name__ == "__main__":
    inside(sys.argv[sys.argv.index("--") + 1:])
