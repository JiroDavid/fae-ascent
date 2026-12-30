"""Review pictures of the new Thorn Golem: the turnaround by day and night, play size, close views and the chest with its
slab gone (phase 2).

    python3 art/mobs/thorn_golem_new_stage.py [--round 1]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402

KIND = "thorn_golem_new"
CLOSE = (("the slit", (.35, -2.6, 11.5), 12, 4, 5.0), ("the cleft", (0, -2.2, 9.4), 8, 4, 6.0), ("the sound arm", (-6.6, -.6, 6.0), -52, 8, 11.0),
         ("the briar arm", (5.8, -.6, 6.4), 56, 8, 11.0), ("the back", (0, 1.8, 10.0), 165, 16, 13.0), ("feet", (0, -1.0, 2.0), 24, 16, 10.0))


def inside(args):
    import bpy
    import numpy as np

    import look
    import stage
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "..", "out", "creatures", KIND, KIND + ".blend"))
    stage.studio(False)
    s = bpy.context.scene
    body = [o for o in s.objects if o.type == "MESH" and not o.name.startswith("ground")]
    tag = args[args.index("--round") + 1] if "--round" in args else ""
    stage.sheet(body, "Thorn Golem", KIND + (f"_round{tag}" if tag else "_sheet"))
    bpy.data.objects.remove(bpy.context.scene.objects["player"])
    rows, row = [], []
    for slab in (True, False):
        stage.studio(False)
        next(o for o in body if o.name == "Slab").hide_render = not slab
        for title, centre, turn, down, reach in (CLOSE if slab else (("phase 2: the heart bare", (0, -2.2, 9.4), 14, 4, 8.0), ("phase 2, night", (0, -2.2, 9.4), -18, 6, 11.0))):
            if "night" in title:
                stage.studio(True)
            look.camera(centre, turn, down, 90, ortho=reach)
            row.append(stage.titled(look.shoot(600, 560), title))
            if len(row) == 4:
                rows.append(row)
                row = []
    if row:
        rows.append(row + [np.zeros_like(row[0])] * (4 - len(row)))
    stage.save(rows, KIND + (f"_close{tag}" if tag else "_close"))


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:])
