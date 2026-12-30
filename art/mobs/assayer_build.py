"""pbr.py gives one atlas. The Assayer with its throne is too big for one, so this runs pbr.py's own steps once per half
(as silk_matron_build.py does): assayer_*.png for the figure and assayer_throne_*.png for the throne, the arch, the beam
and the pans. One FBX, one rig file.

    python3 art/mobs/assayer_build.py [--fast]"""
import copy
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402

KIND = "assayer"


def inside(args):
    import bpy

    import pbr
    import assayer as M

    fast = "--fast" in args
    size = 512 if fast else 1024
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = M.creature()
    folder = os.path.join(pbr.OUT, KIND)
    os.makedirs(folder, exist_ok=True)
    obs, cut = {}, 0
    for part, pieces in c.parts.items():
        obs[part], n = pbr.build_part(c, part, pieces)
        cut += n
    halves = {KIND: [p for p in obs if p in M.FRONT], KIND + "_throne": [p for p in obs if p not in M.FRONT]}
    means, every = {}, {}
    for name, parts in halves.items():
        half = copy.copy(c)
        half.kind = name
        group = {p: obs[p] for p in parts}
        pbr.unwrap(group, {p: v for p, v in c.dense.items() if p in group})
        images, got, info = pbr.maps(half, group, size, folder)
        means.update(got)
        mat = pbr.pbr_material(name, images)
        for o in group.values():
            o.data.materials.clear()
            o.data.materials.append(mat)
            for f in o.data.polygons:
                f.material_index = 0
        for im in images.values():
            im.pack()
        every.update(group)
        print(f"mob set {name}: atlas {info['fill']:.0%} full at {size}, AO on {info['device']}")
    card_ = pbr.card(c, every, means)
    card_["sets"] = {name: sorted(parts) for name, parts in halves.items()}
    pbr.points_file(c, every)
    if not fast:
        pbr.write_rig(c, card_)
        pbr.export(c, every, folder)
    with open(os.path.join(folder, KIND + ".rig.json"), "w", newline="\n") as f:
        json.dump(card_, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, KIND + ".blend"), compress=True)
    print(f"mob {c.name}: {card_['tris']} triangles, {cut} buried left out, {time.time() - start:.0f} s")
    print("mob " + ", ".join(f"{p} {v['tris']}" for p, v in card_["parts"].items()))


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:])
