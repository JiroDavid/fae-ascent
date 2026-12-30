# inside Blender: builds the outfit kit of art/npc_kit.py (nothing is exported or rendered there) and writes its
# triangles in Roblox rest space, for the pictures of art/combat/r6/npc_film.py
import json
import os
import runpy
import sys

ART = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = sys.argv[sys.argv.index("--") + 1]
sys.argv = ["blender", "--"]
kit = runpy.run_path(os.path.join(ART, "npc_kit.py"), run_name="__main__")
pieces = {}
for name, parts in kit["PARTS"].items():
    rows = []
    for mat, part, ob, *_ in parts:
        me = ob.data
        me.calc_loop_triangles()
        rows.append({"mat": mat, "part": part, "v": [[round(c, 3) for c in kit["rb"](ob.matrix_world @ v.co)] for v in me.vertices],
                     "t": [list(t.vertices) for t in me.loop_triangles]})
    pieces[name] = rows
with open(out, "w") as f:
    json.dump(pieces, f)
print("mob dumped", len(pieces))
