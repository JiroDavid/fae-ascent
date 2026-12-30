"""The posed frames of the Drowned Toll. stage.py poses four legs only, so this body has its own solver; the sheet,
the close views and the light are stage.py's.

    python3 art/mobs/toll_stage.py [--round N]"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Euler, Matrix, Vector

    import drowned_toll as T
    import look
    import stage

    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, "drowned_toll", "drowned_toll.blend"))
    with open(os.path.join(stage.OUT, "drowned_toll", "drowned_toll.rig.json")) as f:
        card = json.load(f)
    body = {p: bpy.context.scene.objects[p] for p in card["parts"]}
    pivot = {j["name"]: Vector(j["pivot"]) for j in card["joints"]}
    co = {p: np.array([v.co for v in o.data.vertices]) for p, o in body.items()}

    def euler(d):
        return Euler([math.radians(a) for a in d], "XYZ").to_matrix().to_4x4()

    def about(p, m):
        return Matrix.Translation(p) @ m @ Matrix.Translation(-p)

    def lowest(part, m):
        a = np.array(m)
        return float((co[part] @ a[:3, :3].T + a[:3, 3])[:, 2].min())

    def tilt(axis, deg):
        return Matrix.Rotation(math.radians(deg), 4, Vector(axis).normalized())

    def outward(part):
        p = pivot[part]
        return Vector((0, 0, -1)).cross(Vector((p.x, p.y, 0)).normalized())

    def solve(pose):
        out = {}
        bell = pose.get("Bell", (0, 0, 0, 0, 0, 0))
        drop = bell[5] == "floor"
        turn = about(pivot["Bell"], euler(bell[:3]))
        m = Matrix.Translation((bell[3], bell[4], 0 if drop else bell[5])) @ turn
        if drop:
            m = Matrix.Translation((0, 0, -lowest("Bell", m))) @ m
        out["Bell"] = m
        out["Clapper"] = m @ about(pivot["Clapper"], euler(pose.get("Clapper", (0, 0, 0))))
        if drop or lowest("Clapper", out["Clapper"]) < -.05:
            # it hangs no lower than the floor the bell lies on
            for a in range(0, 130, 3):
                out["Clapper"] = m @ about(pivot["Clapper"], euler((-a, 0, 0)))
                if lowest("Clapper", out["Clapper"]) > -.05:
                    break
        leaf = pose.get("BellLeaf", (0, 0, 0))
        if leaf[0] == "lies":
            lm = Matrix.Translation(Vector(leaf[1])) @ euler(leaf[2]) @ Matrix.Translation(-Vector(co["BellLeaf"].mean(0)))
            out["BellLeaf"] = Matrix.Translation((0, 0, -lowest("BellLeaf", lm))) @ lm
        elif leaf[0] == "out":
            out["BellLeaf"] = m @ about(pivot["BellLeaf"], tilt(outward("BellLeaf"), leaf[1]))
        else:
            out["BellLeaf"] = m @ about(pivot["BellLeaf"], euler(leaf))
        flare = pose.get("Rags", 0)
        # cloth wants to hang straight however the bell leans
        hang = euler(bell[:3]).to_quaternion().inverted()
        hang = Matrix.Identity(4) if flare == "floor" else Matrix.Identity(3).to_quaternion().slerp(hang, .65).to_matrix().to_4x4()
        for name in [f"Rag{i + 1}" for i in range(5)] + ["Trail"]:
            if flare != "floor":
                out[name] = m @ about(pivot[name], hang @ tilt(outward(name), flare))
                low = lowest(name, out[name])
                if low > -.05:
                    continue
            best = None
            for a in range(-160, 161, 4):
                got = m @ about(pivot[name], tilt(outward(name), a))
                low = lowest(name, got)
                score = (0 if low > -.05 else 100 - low) + abs(low) + abs(a) * .002
                if best is None or score < best[0]:
                    best = (score, got)
            out[name] = best[1]
        if drop:
            # the rope and weed lie out along the floor, away from the mouth
            p = m @ pivot["Trail"]
            best = None
            for yaw in range(0, 360, 20):
                for lift in range(-180, 181, 10):
                    got = Matrix.Translation(p) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(lift), 4, "X") @ Matrix.Translation(-pivot["Trail"])
                    a_ = np.array(got)
                    z_ = (co["Trail"] @ a_[:3, :3].T + a_[:3, 3])[:, 2]
                    score = max(0, -.05 - z_.min()) * 100 + z_.max()
                    if best is None or score < best[0]:
                        best = (score, got)
            out["Trail"] = best[1]
        for side, rest in (("L", T.REST_L), ("R", T.REST_R)):
            wrist, ang = pose.get("Hand" + side, rest)
            hm = Matrix.Translation(Vector(wrist)) @ euler(ang) @ euler(rest[1]).inverted() @ Matrix.Translation(-pivot["Hand" + side])
            out["Hand" + side] = hm
            curl = pose.get("curl" + side, {})
            for name, _, way, *_ in T.FINGERS:
                axis = T.HAND.to_3x3() @ Vector(way).normalized().cross(Vector((0, 1, 0)))
                if side == "R":
                    axis = Vector((axis.x, -axis.y, -axis.z))
                out[name + side] = hm @ about(pivot[name + side], tilt(axis, curl.get(name, 0)))
            # a hand that would dig in rests on its fingers instead
            group = ["Hand" + side] + [n + side for n, *_ in T.FINGERS]
            under = min(lowest(g, out[g]) for g in group)
            if under < 0:
                for g in group:
                    out[g] = Matrix.Translation((0, 0, -under)) @ out[g]
        return out

    man = stage.block_player()
    views = {"standing": (30, 8), "swing of the bell": (66, 8), "hand slam": (48, 14), "hand grab": (58, 12), "ring": (16, 6),
             "split open": (-12, 6), "beaten": (30, 14), "dead": (14, 24)}
    tiles = [(n, False) for n in T.POSES] + [("split open", True)]
    rows, row = [], []
    for name, night in tiles:
        stage.studio(night)
        man = stage.block_player()
        mats = solve(T.POSES[name])
        # the light goes out with the spirit: in the game this is the SurfaceAppearance's emissive strength
        for node in body["Bell"].data.materials[0].node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                node.inputs["Emission Strength"].default_value = 0.0 if T.POSES[name].get("dim") else 2.0
        for part, o in body.items():
            o.matrix_world = mats[part]
        bpy.context.view_layer.update()
        low = {p: lowest(p, mats[p]) for p in body}
        under = [f"{p} {v:.2f}" for p, v in low.items() if v < -.08]
        if under and not night:
            print(f"!! pose {name}: under the floor: " + ", ".join(under))
        turn, down = views.get(name, (30, 8))
        pts = stage.corners(list(body.values()))
        stage.stand(man, stage.beside(pts, turn), turn)
        stage.frame(np.concatenate([pts, stage.man_points(man), [(0, 0, 0)]]), turn, down, 1066, 820)
        row.append(stage.titled(look.shoot(1066, 820), name + (", night" if night else "")))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    stage.save([[stage.caption(f"DrownedToll, {card['tris']} triangles: posed test frames", 1066 * 3, 60)]] + rows, "drowned_toll_poses" + end)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
