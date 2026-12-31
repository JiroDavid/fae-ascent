"""The same curves and strip out of one of our own block clips, from the exact poses. Runs with fae-py."""
import os
import sys

sys.dont_write_bytecode = True

import numpy as np

import common as C

sys.path[:0] = [os.path.join(C.REPO, "art", "combat", "r6"), os.path.join(C.REPO, "art", "combat")]


def measure(args):
    import moves6 as M
    import draw6 as D
    import body6 as B
    if args.race:
        names = M.of_race(args.race, args.part)
    else:
        names = {M.KEYS.get(f.__name__, f.__name__): f for f in M.CLIPS}
    if args.clip not in names:
        raise SystemExit("no such clip, there are: " + " ".join(sorted(names)))
    clip = names[args.clip]()
    frames = clip.frames()
    n, fps = len(frames), 60
    P = lambda i, part, at: np.array(frames[i][part].point(at))
    hip = np.array([P(i, "Torso", (0, -1, 0)) for i in range(n)])
    unit = 1.5                                      # studs from the hip line to the shoulder line
    face = np.array([frames[i]["Torso"].turn((0, 0, -1)) for i in range(n)])
    side = np.array([frames[i]["Torso"].turn((-1, 0, 0)) for i in range(n)])     # his left
    # the yaw of the block from the line between its shoulders, so that lean does not count
    yaw = np.degrees(np.unwrap(np.arctan2(side[:, 2], -side[:, 0])))
    yaw = yaw - np.median(yaw[:5])
    series = {"hip_turn": yaw, "shoulder_turn": yaw.copy()}
    del face

    # screen view of the game camera: behind him, so his right is screen right and ahead is away
    view = lambda v: v * np.array([1, 1, -1])
    joints, speeds = {}, []
    for name, part in (("left_wrist", "LA"), ("right_wrist", "RA")):
        rel = view(np.array([P(i, part, (0, B.FIST, 0)) for i in range(n)]) - hip) / unit
        joints[name] = rel
        speeds.append(C.speed(rel, fps))
    series["left_wrist_speed"], series["right_wrist_speed"] = speeds
    series["wrist_speed"] = C.faster(*speeds)
    hand = "LW" if clip.weapon == "lute" else "RW"
    tip = np.array([P(i, hand, (0, 0, -M.TIPS.get(clip.weapon, 2.2))) for i in range(n)])
    joints["weapon_tip"] = view(tip - hip) / unit
    series["weapon_tip_speed"] = C.speed(joints["weapon_tip"], fps)

    feet = {s: np.array([P(i, s + "L", (0, -1, 0)) for i in range(n)]) for s in "RL"}
    series["hip_height"] = (hip[:, 1] - np.minimum(feet["R"][:, 1], feet["L"][:, 1])) / unit
    for s, key in (("R", "right_foot_plant"), ("L", "left_foot_plant")):
        v = C.smooth(C.speed(feet[s] / unit, fps, 1), 2)
        series[key] = ((v < args.plant) & (feet[s][:, 1] < -2.6)).astype(float)
    # only what the clip itself moves: the lunge the kit adds to the root in the game is not in here
    series["travel_x"] = (hip[:, 0] - hip[0, 0]) / unit
    series["travel_depth"] = -(hip[:, 2] - hip[0, 2]) / unit
    series["confidence"] = np.ones(n)

    events = C.strikes(series["wrist_speed"], fps)
    meta = {"kind": "ours", "source": f"{args.race or 'base'}:{args.clip}", "fps": fps, "frames": n, "cols": args.cols, "weapon": clip.weapon,
            "marks": clip.marks}
    C.save(args.folder, meta, series, events, joints)

    tiles = []
    for i in range(n):
        shot = D.Shot(args.tile, args.view, fov=46)
        shot.floor()
        shot.body(frames[i], clip.weapon)
        marks = " ".join(m for m, f in clip.marks.items() if f == i)
        tile = shot.done("")
        if marks:
            from PIL import ImageDraw
            ImageDraw.Draw(tile).text((4, tile.height - 18), marks, font=C.font(14), fill=(20, 20, 24))
        tiles.append(tile)
    for old in os.listdir(args.folder):
        if old.startswith("strip_"):
            os.remove(os.path.join(args.folder, old))
    C.strips(args.folder, "strip", tiles, fps, events, args.cols)
    name = os.path.basename(args.folder)
    C.graph(os.path.join(args.folder, "graph.png"), [(name, (255, 150, 70), C.load(args.folder), 0)],
            f"{name}: our clip {meta['source']}, 60 fps, exact poses, marks {clip.marks}")
