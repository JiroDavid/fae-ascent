"""The posed frames of the Silk Matron. stage.py poses four legs only, so she has her own solver: forward kinematics on the
rig's joints, and a two bone reach for each leg so the planted feet stay where they are while the body moves. The sheet's
light and camera are stage.py's. Every attack of her table has its warning and its strike.

    python3 art/mobs/silk_matron_stage.py [--round N] [--only attacks,phases]"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402

LEGS = {"Fore": ("ForeHip", "ForeElbow", "ForeWrist", "ForeUpper", "ForeShin", "ForeBlade"),
        "Mid": ("MidHip", "MidKnee", "MidAnkle", "MidUpper", "MidShin", "MidFoot"),
        "Hind": ("HindHip", "HindKnee", "HindAnkle", "HindUpper", "HindShin", "HindFoot")}

# Degrees, Blender space: x the creature's left, -y its front, z up.
#   a positive x turn tips the front down (the head nods, a feeler swings forward)
#   a positive y turn rolls towards her right (-x), a positive z turn swings her front to her right
# A foot entry is (x, y, z) of the point of that leg in the world, or "carry" to leave the leg hanging from the body.
P = {
    "standing": {},
    "stab: warning": {"Thorax": (-20, 0, -18), "Head": (20, 0, 8), "Feeler1L": (26, 0, 6), "Feeler1R": (2, 0, 24), "root": (0, 1.0, .4),
                      "Veil1": (14, 0, 0), "ForeL": (6.0, -3.5, 22.5, (1.0, .7, .1), (0, -.25, 1.0))},
    "stab: strike": {"Thorax": (32, 0, 18), "Neck": (8, 0, 0), "Head": (-22, 0, -10), "Feeler1L": (34, 0, -8), "Feeler1R": (34, 0, 8),
                     "root": (0, -2.0, -.4), "Veil1": (-30, 0, 0), "ForeL": (1.2, -19.5, .3, (.7, .2, 1.0), (.0, -1.0, -.3)),
                     "ForeR": (-6.8, -9.0, .3)},
    "roll: warning (swells to her left)": {"Body1": (0, 20, 0), "Body2": (0, 8, 7), "Body3": (0, 8, 7), "Body4": (0, 0, 8), "Thorax": (0, -24, 0),
                                           "Head": (6, -10, 14), "swell": {"Body2": 1.3, "Body3": 1.36, "Body4": 1.15},
                                           "Feeler1L": (0, 34, 0), "Feeler1R": (0, 34, 0), "ForeR": (-9.6, -7.0, .3)},
    "roll: strike": {"Body1": (0, -64, 0), "Body2": (0, -16, -8), "Body3": (0, -10, -8), "Body4": (0, -8, -10), "Thorax": (8, 38, 0),
                     "Head": (0, 14, 0), "MidL": "carry", "HindL": "carry", "Feeler1L": (0, -24, 0), "Feeler1R": (0, -24, 0)},
    "silk line: warning": {"root": (0, 1.6, 0), "Thorax": (-34, 0, 0), "Neck": (-30, 0, 0), "Head": (14, 0, 0), "Feeler1L": (-18, 0, 14),
                           "Feeler1R": (-18, 0, -14), "Feeler2L": (-24, 0, 0), "Feeler2R": (-24, 0, 0), "Veil1": (30, 0, 0),
                           "ForeL": (3.0, -9.0, 8.0, (1, .3, .5), (-.2, -.4, -1)), "ForeR": (-3.0, -9.0, 8.0, (-1, .3, .5), (.2, -.4, -1))},
    "silk line: strike": {"root": (0, -2.4, -.8), "Thorax": (40, 0, 0), "Neck": (26, 0, 0), "Head": (-52, 0, 0), "Feeler1L": (10, 0, -30),
                          "Feeler1R": (10, 0, 30), "Veil1": (-40, 0, 0), "Chain": (-40, 0, 0), "thread": True,
                          "ForeL": (9.0, -8.0, .3, (1, .2, .7), (0, -1, -.2)), "ForeR": (-9.0, -8.0, .3, (-1, .2, .7), (0, -1, -.2))},
    "dust fall: warning": {"Thorax": (-22, 0, 0), "Head": (26, 0, 0), "WingL": (0, -72, 14), "WingR": (0, 72, -14), "Veil1": (56, 0, 0),
                           "Veil2": (30, 0, 0), "Feeler1L": (10, -30, 0), "Feeler1R": (10, 30, 0), "swell": {"WingL": 1.0},
                           "ForeL": (10.5, -6.0, 19.0, (.3, 0, 1), (.7, -.2, .7)), "ForeR": (-10.5, -6.0, 19.0, (-.3, 0, 1), (-.7, -.2, .7))},
    "dust fall: strike": {"root": (0, 0, -1.2), "Thorax": (28, 0, 0), "Head": (10, 0, 0), "WingL": (0, 26, -46), "WingR": (0, -26, 46),
                          "Veil1": (-14, 0, 0), "Body3": (14, 0, 0), "Body4": (22, 0, 0), "Feeler1L": (22, 34, 0), "Feeler1R": (22, -34, 0),
                          "ForeL": (11.0, -7.5, .3, (.5, .2, 1), (.3, -1, -.3)), "ForeR": (-11.0, -7.5, .3, (-.5, .2, 1), (-.3, -1, -.3))},
    "egg burst: warning (sac pulses)": {"Body2": (6, 0, 0), "Body3": (18, 0, 0), "Body4": (34, 0, 0), "Sac": (10, 0, 0),
                                        "swell": {"Sac": 1.9, "Body4": 1.16}, "Thorax": (-10, 0, 14), "Head": (0, 0, 40),
                                        "Feeler1L": (-30, 0, -26), "Feeler1R": (-30, 0, -26)},
    "egg burst: strike": {"Body3": (-4, 0, 0), "Body4": (-10, 0, 8), "Sac": (-18, 0, 0), "swell": {"Sac": .7}, "Thorax": (14, 0, 16),
                          "Head": (16, 0, 34), "root": (0, 0, -.3)},
    "shriek: warning (feelers straight up)": {"Thorax": (-26, 0, 0), "Head": (-24, 0, 0), "Feeler1L": (-8, -40, 0), "Feeler1R": (-8, 40, 0),
                                              "Feeler2L": (0, -32, 0), "Feeler2R": (0, 32, 0), "Veil1": (20, 0, 0),
                                              "ForeL": (5.0, -7.5, 21.0, (1, .4, 0), (-.15, -.2, 1)), "ForeR": (-5.0, -7.5, 21.0, (-1, .4, 0), (.15, -.2, 1))},
    "shriek: strike": {"Thorax": (30, 0, 0), "Head": (-30, 0, 0), "root": (0, -.6, -1.6), "Feeler1L": (16, 40, 0), "Feeler1R": (16, -40, 0),
                       "WingL": (0, -40, 20), "WingR": (0, 40, -20), "ForeL": (7.0, -13.0, .3, (1, .2, .8), (0, -.5, -1)),
                       "ForeR": (-7.0, -13.0, .3, (-1, .2, .8), (0, -.5, -1))},
    "phase 2: stays torn, she drags": {"root": (0, -2.4, .5), "Body1": (-6, 0, -7), "Body2": (2, 0, 9), "Body3": (4, 0, 11), "Body4": (0, 0, 12),
                                       "Thorax": (18, 0, 6), "Head": (-10, 0, -8), "drop": ("Anchor1", "Anchor2", "Anchor3"),
                                       "ForeL": (5.6, -17.0, .3, (1, .2, .9), (0, -.7, -.3)), "ForeR": (-4.0, -12.0, .3),
                                       "MidL": (10.4, -5.6, .15), "HindL": (10.6, 13.6, .15)},
    "phase 3: she shields the last cocoon": {"root": (0, 0, -.6), "Thorax": (24, 0, 0), "Neck": (18, 0, 0), "Head": (10, 0, 0),
                                             "Feeler1L": (34, 0, -38), "Feeler1R": (34, 0, 38), "Feeler2L": (10, 0, -30), "Feeler2R": (10, 0, 30),
                                             "WingL": (0, -30, -58), "WingR": (0, 30, 58), "Veil1": (-24, 0, 0), "cocoon": True,
                                             "ForeL": (-1.6, -14.6, .6, (1, -.1, .5), (-.6, -1, -.3)), "ForeR": (1.6, -15.6, .6, (-1, -.1, .5), (.6, -1, -.3))},
    "beaten": {"root": (0, 0, -1.6), "Thorax": (50, 0, 8), "Neck": (30, 0, 0), "Head": (6, 16, 0),
               "Feeler1L": (30, 30, 0), "Feeler1R": (30, -36, 0), "Feeler2L": (10, 14, 0), "Feeler2R": (24, -14, 0), "Veil1": (-56, 0, 0),
               "WingL": (0, 40, -10), "WingR": (0, -40, 10), "Chain": (-50, 0, 0),
               "ForeL": (9.6, -10.6, .3, (1, .2, .5), (0, -1, -.1)), "ForeR": (-7.4, -12.6, .3, (-1, .2, .5), (0, -1, -.1))},
}
SHEETS = {"attacks": [n for n in P if ":" in n and not n.startswith("phase")],
          "phases": ["standing"] + [n for n in P if n.startswith("phase")] + ["beaten"]}
NOTES = {"attacks": "warnings left, strikes right", "phases": "standing, phase 2, phase 3, beaten"}


def inside(args):
    import bpy
    import numpy as np
    from mathutils import Euler, Matrix, Vector

    import look
    import stage

    kind = "silk_matron"
    bpy.ops.wm.open_mainfile(filepath=os.path.join(stage.OUT, kind, kind + ".blend"))
    with open(os.path.join(stage.OUT, kind, kind + ".rig.json")) as f:
        card = json.load(f)
    body = {p: bpy.context.scene.objects[p] for p in card["parts"]}
    joint = {j["name"]: j for j in card["joints"]}
    pivot = {n: Vector(j["pivot"]) for n, j in joint.items()}
    co = {p: np.array([v.co for v in o.data.vertices]) for p, o in body.items()}
    tips = {}
    for p, o in body.items():
        if p.startswith(("ForeBlade", "MidFoot", "HindFoot")):
            own = joint[("ForeWrist" if p.startswith("Fore") else p[:-5] + "Ankle") + p[-1]]["pivot"]
            i = int(np.argmin(co[p][:, 2] + .001 * np.linalg.norm(co[p] - np.array(own), axis=1)))
            tips[p] = Vector(co[p][i])

    def about(p, m):
        return Matrix.Translation(p) @ m @ Matrix.Translation(-p)

    def euler(d):
        return Euler([math.radians(a) for a in d], "XYZ").to_matrix().to_4x4()

    def about_line(axis, k):
        """Stretches k times along the axis, through the origin."""
        d = axis.normalized()
        m = Matrix.Identity(3)
        for r in range(3):
            for c in range(3):
                m[r][c] += (k - 1) * d[r] * d[c]
        return m.to_4x4()

    def frame_of(axis, up):
        x = axis.normalized()
        y = up - x * up.dot(x)
        y.normalize()
        return Matrix((x, y, x.cross(y))).transposed().to_4x4()

    def swing(a0, a1, up0, b0, b1, up1):
        """The move that takes the rest bone a0-a1 to b0-b1, keeping its bend plane."""
        return Matrix.Translation(b0) @ frame_of(b1 - b0, up1) @ frame_of(a1 - a0, up0).inverted() @ Matrix.Translation(-a0)

    def reach(out, pose, name, side):
        hipj, kneej, ankj, upper, shin, foot = LEGS[name]
        hip, knee, ankle = pivot[hipj + side], pivot[kneej + side], pivot[ankj + side]
        tip = tips[foot + side]
        parent = out[joint[hipj + side]["parent"]]
        want = pose.get(name + side)
        if want == "carry":
            for part in (upper, shin, foot):
                out[part + side] = parent
            return
        sx = 1 if side == "L" else -1
        rest_foot = tip - ankle
        rest_pole = (knee - (hip + ankle) / 2).normalized()
        goal = Vector(want[:3]) if want else tip.copy()
        pole = Vector(want[3]).normalized() if want and len(want) > 3 else rest_pole
        way = Vector(want[4]).normalized() if want and len(want) > 4 else None
        h = parent @ hip
        if way is None:
            way = rest_foot.normalized()
        a, b = (knee - hip).length, (ankle - knee).length
        target = goal - way * rest_foot.length
        d = target - h
        far = min(max(d.length, abs(a - b) + .05), a + b - .02)
        if not want and not pose.get("drop_quiet") and d.length > a + b + .4:
            print(f"!! {name}{side} cannot reach: {d.length - a - b:.2f}")
        d.normalize()
        target = h + d * far
        cos = (a * a + far * far - b * b) / (2 * a * far)
        bend = (pole - d * pole.dot(d)).normalized()
        k = h + d * (a * cos) + bend * (a * math.sqrt(max(1 - cos * cos, 0)))
        normal0 = (knee - hip).cross(ankle - knee).normalized()
        normal1 = (k - h).cross(target - k).normalized()
        if normal1.dot(normal0) * sx < -10:
            normal1 = -normal1
        out[upper + side] = swing(hip, knee, normal0, h, k, normal1)
        out[shin + side] = swing(knee, ankle, normal0, k, target, normal1)
        side0 = rest_foot.cross(Vector((1, 0, 0)))
        turn = rest_foot.rotation_difference(way).to_matrix().to_4x4()
        out[foot + side] = Matrix.Translation(target) @ turn @ Matrix.Translation(-ankle)

    order = [j["name"] for j in card["joints"]]
    leg_joints = {j + s for v in LEGS.values() for j in v[:3] for s in "LR"}

    def lowest(part, m):
        am = np.array(m)
        return float((co[part] @ am[:3, :3].T + am[:3, 3])[:, 2].min())

    def solve(pose, lift=0.0):
        out = {"HumanoidRootPart": Matrix.Translation(Vector(pose.get("root", (0, 0, 0))) + Vector((0, 0, lift)))}
        for name in order:
            if name in leg_joints:
                continue
            j = joint[name]
            child = j["child"]
            turn = pose.get(child, (0, 0, 0))
            out[child] = out[j["parent"]] @ about(pivot[name], euler(turn))
        for part, k in pose.get("swell", {}).items():
            j = next(n for n in order if joint[n]["child"] == part)
            out[part] = out[part] @ about(pivot[j], Matrix.Diagonal((k, k if part == "Sac" else 1 + (k - 1) * .3, k, 1)))
        sunk = min(lowest(p, out[p]) for p in ("Body1", "Body2", "Body3", "Body4", "Sac"))
        if sunk < -.35 and not lift:
            return solve(pose, -.25 - sunk)
        for name in LEGS:
            for side in "LR":
                reach(out, pose, name, side)
        # cloth, chain and stays do not go through the floor
        for part in ("Veil2", "Veil1", "Chain"):
            pj = next(n for n in order if joint[n]["child"] == part)
            for a in range(0, 90, 5):
                m = out[part] @ about(pivot[pj], euler((a, 0, 0)))
                am = np.array(m)
                if (co[part] @ am[:3, :3].T + am[:3, 3])[:, 2].min() > -.1:
                    out[part] = m
                    break
        for part in ("Anchor1", "Anchor2", "Anchor3"):
            # a stay stretches between her side and its foot on the ground (in the game: a Beam, or hidden when torn)
            top = pivot[part]
            am = co[part]
            foot_end = Vector(am[am[:, 2] < am[:, 2].min() + .2].mean(0))
            a, b = top - foot_end, out[joint[part]["parent"]] @ top - foot_end
            out[part] = Matrix.Translation(foot_end) @ a.rotation_difference(b).to_matrix().to_4x4() @ about_line(a, b.length / a.length) @ Matrix.Translation(-foot_end)
        for part in pose.get("drop", ()):
            am = co[part]
            foot_end = am[am[:, 2] < .4].mean(0)
            flat = Matrix.Translation((foot_end[0], foot_end[1], .15)) @ Matrix.Diagonal((1, 1, .1, 1)) @ Matrix.Translation((-foot_end[0], -foot_end[1], 0))
            out[part] = flat
        return out

    def mock(name, shape, colour):
        v, f = shape
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(q) for q in v], [], f)
        me.materials.append(look.plain(name, colour))
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        return o

    only = args[args.index("--only") + 1].split(",") if "--only" in args else list(SHEETS)
    end = f"_round{args[args.index('--round') + 1]}" if "--round" in args else ""
    for sheet_name in only:
        rows, row = [], []
        per = 2 if sheet_name == "attacks" else 2
        for name in SHEETS[sheet_name]:
            stage.studio(False)
            man = stage.block_player()
            mats = solve(P[name])
            for part, o in body.items():
                o.matrix_world = mats[part]
            bpy.context.view_layer.update()
            low = []
            for part in body:
                am = np.array(mats[part])
                z = float((co[part] @ am[:3, :3].T + am[:3, 3])[:, 2].min())
                if z < -.45:
                    low.append(f"{part} {z:.2f}")
            if low:
                print(f"!! pose {name}: under the floor: " + ", ".join(low))
            pts = stage.corners(list(body.values()))
            props = []
            if P[name].get("thread"):
                from shapes import tube
                a = mats["Head"] @ Vector((0, -6.0, 12.6))
                props.append(mock("thread", tube([a, a.lerp(Vector((1.0, -24, 3.0)), .5) + Vector((0, 0, -.6)), Vector((1.0, -24, 3.0))], [.16, .12, .16], 6), (.85, .83, .76)))
            if P[name].get("cocoon"):
                from shapes import lathe
                v, f = lathe([(0, 0), (1.5, .5), (2.2, 2.0), (2.0, 3.8), (1.1, 5.2), (0, 5.8)], 12)
                props.append(mock("cocoon", ([(x, y - 11.2, z) for x, y, z in v], f), (.72, .66, .52)))
            tiles = []
            # as the fighting player sees her, from the front left, and from the side
            for turn, down, w in ((24, 9, 760), (78, 6, 940)):
                stage.stand(man, stage.beside(pts, turn, -1, 1.6), turn)
                stage.frame(np.concatenate([pts, stage.man_points(man), [(0, 0, 0)]]), turn, down, w, 680, 1.03)
                tiles.append(look.shoot(w, 680))
            row.append(stage.titled(np.concatenate(tiles, 1), name + ("   (stand-in prop, not part of the model)" if props else "")))
            for o in props:
                bpy.data.objects.remove(o)
            if len(row) == per:
                rows.append(row)
                row = []
        if row:
            rows.append(row)
        title = f"SilkMatron, {card['tris']} triangles: {NOTES[sheet_name]}"
        stage.save([[stage.caption(title, 1700 * per, 60)]] + rows, f"{kind}_{sheet_name}{end}")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
