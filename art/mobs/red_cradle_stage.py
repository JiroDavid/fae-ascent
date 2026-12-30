"""The posed frames of the Red Cradle, one for each warning and strike. stage.py poses four legs only, so this body
has its own solver (two legs reach for their places, everything else turns on its joint); the light is stage.py's.

    python3 art/mobs/red_cradle_stage.py [--round N]"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402

# root: (back, up, lean forward) of the pelvis; spine: lean of parts 2 to 5; flare: ribs out; cord: swing of its two
# lengths, minus is forward; petals: how far the pod opens; feet: how far each ankle leaves its place
POSES = {
    "standing": {},
    "root stab, warning": dict(root=(.3, .2, -5), feet={"Left": (.3, -.4, 3.2)}, toe={"Left": -28}),
    "root stab, strike": dict(root=(-1.0, -.6, 9), spine=(3, 3, 2, 2), feet={"Left": (-.4, -3.4, 0)}, cord=(8, 6)),
    "rib trap, warning": dict(root=(.5, .5, -9), spine=(-4, -5, -5, -6), flare=30, cord=(5, 3)),
    "rib trap, strike": dict(root=(-1.6, -1.45, 9), spine=(3, 4, 6, 7), flare=-14, cord=(-6, -4), crawl=38, feet={"Left": (.5, 0, 0), "Right": (-.5, 0, 0)}),
    "pendulum, warning": dict(root=(1.2, -.4, -11), spine=(-3, -3, 0, 0), cord=(22, 12), sac=8, flare=(4, 6, 8, 10, 16, 20)),
    "pendulum, strike": dict(root=(-1.0, -.3, 7), spine=(2, 3, 2, 2), cord=(-46, -16), sac=-14, flare=(0, 4, 8, 14, 30, 36)),
    "spill": dict(root=(0, -.9, 3), flare=8, petals=14, core=1.22),
    "red lines": dict(root=(-.4, -1.3, 13), spine=(3, 3, 4, 5), cord=(-10, -5), crawl=32, feet={"Left": (.9, -1.0, 0), "Right": (-.9, -1.0, 0)}),
    "brood": dict(root=(.4, .2, -6), spine=(-2, -3, -3, -4), flare=16, petals=68, core=.92),
    "phase 2: the cord is cut": dict(root=(.3, -.5, -8), spine=(-3, 2, 5, 9), flare=(10, 34, 4, 28, 12, 22), cord=(14, 22),
                                     fallen_sac=(2.6, -7.2, 24), petals=20, core=1.15, crawl=44),
    "beaten": dict(root=(-.6, -3.6, 15), spine=(6, 6, 6, 4), flare=(20, 26, 34, 34, 28, 20), cord=(-20, -30),
                   feet={"Left": (1.4, .6, 0), "Right": (-1.4, .6, 0)}, fallen_sac=(-.4, -3.6, -30), petals=52, core=.7, crawl=62),
}
VIEWS = {"standing": (34, 8), "root stab, warning": (52, 6), "root stab, strike": (62, 8), "rib trap, warning": (14, 6),
         "rib trap, strike": (22, 10), "pendulum, warning": (90, 4), "pendulum, strike": (90, 4), "spill": (20, 10),
         "red lines": (40, 14), "brood": (6, 4), "phase 2: the cord is cut": (46, 16), "beaten": (30, 18)}


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector

    import look
    import red_cradle as R
    import stage

    folder = os.path.join(stage.OUT, "red_cradle")
    bpy.ops.wm.open_mainfile(filepath=os.path.join(folder, "red_cradle.blend"))
    with open(os.path.join(folder, "red_cradle.rig.json")) as f:
        card = json.load(f)
    body = {p: bpy.context.scene.objects[p] for p in card["parts"]}
    pivot = {j["name"]: Vector(j["pivot"]) for j in card["joints"]}
    co = {p: np.array([v.co for v in o.data.vertices]) for p, o in body.items()}

    def turn(axis, deg):
        return Matrix.Rotation(math.radians(deg), 4, Vector(axis).normalized())

    def about(p, m):
        return Matrix.Translation(p) @ m @ Matrix.Translation(-p)

    def lowest(part, m):
        a = np.array(m)
        return float((co[part] @ a[:3, :3].T + a[:3, 3])[:, 2].min())

    def solve(name, pose):
        out = {}
        back, up, lean = pose.get("root", (0, 0, 0))
        out["Spine1"] = Matrix.Translation((0, back, up)) @ about(pivot["Root"], turn((1, 0, 0), lean))
        for n, a in zip(range(2, 6), pose.get("spine", (0, 0, 0, 0))):
            out[f"Spine{n}"] = out[f"Spine{n - 1}"] @ about(pivot[f"Spine{n}"], turn((1, 0, 0), a))
        flare = pose.get("flare", 0)
        flare = flare if isinstance(flare, tuple) else (flare,) * 6
        parent = {j["child"]: j["parent"] for j in card["joints"]}
        for i in range(6):
            for side, sx in (("Left", 1), ("Right", -1)):
                rib = f"Rib{i + 1}{side}"
                out[rib] = out[parent[rib]] @ about(pivot[rib], turn((0, 1, 0), -sx * flare[i]))
        for side, sx in (("Left", 1), ("Right", -1)):
            m = lambda v: Vector((sx * v.x, v.y, v.z))
            hip, knee, ankle = m(R.HIP), m(R.KNEE), m(R.ANKLE)
            start = out["Spine1"] @ hip
            want = ankle + Vector(pose.get("feet", {}).get(side, (0, 0, 0)))
            a, b = (knee - hip).length, (ankle - knee).length
            way = want - start
            d = min(max(way.length, abs(a - b) + .02), a + b - .02)
            if way.length - d > .15:
                print(f"!! pose {name}: {side} foot cannot reach by {way.length - d:.2f}")
            u = way.normalized()
            side_way = (knee - hip) - u * (knee - hip).dot(u)
            cos = (a * a + d * d - b * b) / (2 * a * d)
            mid = start + u * a * cos + side_way.normalized() * a * math.sqrt(max(0, 1 - cos * cos))
            end = start + u * d
            out[f"Leg{side}Upper"] = Matrix.Translation(start) @ (knee - hip).rotation_difference(mid - start).to_matrix().to_4x4() @ Matrix.Translation(-hip)
            out[f"Leg{side}Lower"] = Matrix.Translation(mid) @ (ankle - knee).rotation_difference(end - mid).to_matrix().to_4x4() @ Matrix.Translation(-knee)
            out[f"Leg{side}Foot"] = Matrix.Translation(end) @ turn((1, 0, 0), pose.get("toe", {}).get(side, 0)) @ Matrix.Translation(-ankle)
            # the rear roots drag: whatever the pelvis does their tips stay on the floor
            part = f"Root{side}"
            best = None
            for a_ in range(-80, 81, 2):
                got = out["Spine1"] @ about(pivot[part], turn((1, 0, 0), a_))
                score = abs(lowest(part, got)) + abs(a_) * .001
                if best is None or score < best[0]:
                    best = (score, got)
            out[part] = best[1]
        c1, c2 = pose.get("cord", (0, 0))
        out["Cord1"] = out["Spine4"] @ about(pivot["Cord1"], turn((1, 0, 0), c1 - lean))
        out["Cord2"] = out["Cord1"] @ about(pivot["Cord2"], turn((1, 0, 0), c2))
        pod = ["Sac", "SacLeft", "SacRight", "Core", "SacRootLeft", "SacRootRight"]
        if "fallen_sac" in pose:
            x, y, tip = pose["fallen_sac"]
            sac = Matrix.Translation((x, y, pivot["Sac"].z)) @ turn((1, 0, 0), tip) @ Matrix.Translation(-pivot["Sac"])
        else:
            sac = out["Cord2"] @ about(pivot["Sac"], turn((1, 0, 0), pose.get("sac", 0)))
        out["Sac"] = sac
        for side, sx in (("Left", 1), ("Right", -1)):
            p = pivot[f"Sac{side}"]
            away = Vector((p.x - R.SAC.x, p.y - R.SAC.y, 0)).normalized()
            out[f"Sac{side}"] = sac @ about(p, turn(Vector((0, 0, -1)).cross(away), pose.get("petals", 0)))
            q = pivot[f"SacRoot{side}"]
            out[f"SacRoot{side}"] = sac @ about(q, turn((0, 1, 0), -sx * pose.get("crawl", 0)))
        k = pose.get("core", 1.0)
        heart = R.SAC + Vector((0, 0, -.1))
        out["Core"] = sac @ about(heart, Matrix.Scale(k, 4))
        if "fallen_sac" in pose:
            # it lies on the floor, not in it
            under = min(lowest(p, out[p]) for p in pod)
            for p in pod:
                out[p] = Matrix.Translation((0, 0, -under)) @ out[p]
        return out

    stage.joint_cover(list(body.values()), card)
    rows, row = [], []
    tiles = [(n, False) for n in POSES] + [("standing", True), ("brood", True), ("spill", True)]
    for name, night in tiles:
        stage.studio(night)
        man = stage.block_player()
        mats = solve(name, POSES[name])
        for part, o in body.items():
            o.matrix_world = mats[part]
        bpy.context.view_layer.update()
        under = [f"{p} {v:.2f}" for p, v in ((p, lowest(p, mats[p])) for p in body) if v < -.25]
        if under and not night:
            print(f"!! pose {name}: under the floor: " + ", ".join(under))
        yaw, down = VIEWS[name]
        pts = stage.corners(list(body.values()))
        stage.stand(man, stage.beside(pts, yaw), yaw)
        stage.frame(np.concatenate([pts, stage.man_points(man), [(0, 0, 0)]]), yaw, down, 1066, 860)
        row.append(stage.titled(look.shoot(1066, 860), name + (", night" if night else "")))
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    stage.save([[stage.caption(f"RedCradle, {card['tris']} triangles: posed test frames   grey block = player, 5 studs", 1066 * 3, 60)]] + rows, "red_cradle_poses" + end)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
