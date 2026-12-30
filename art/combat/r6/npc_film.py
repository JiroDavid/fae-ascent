"""Pictures of the six block people with their clothes and hair, without Blender or Studio.

    python3 -B npc_film.py OUT_DIR       needs OUT_DIR/kit.json (npc_dump.py) and OUT_DIR/looks.json (npc_looks.luau)

The kit's meshes are drawn triangle for triangle on the posed blocks; lighting, materials and the weapon meshes are
not the game's (a spear is a plain pole here).
"""
import json
import os
import sys

import numpy as np

import draw6 as D
import npc6 as N
from rigmath import move

KIT_REST = {"Torso": (0, 3.242, 0), "Head": (0, 4.867, 0), "RA": (1.5, 3.242, 0), "LA": (-1.5, 3.242, 0),
            "RL": (0.5, 1.242, 0), "LL": (-0.5, 1.242, 0)}
FALLBACK = {"C1": (200, 200, 204), "C2": (120, 120, 126), "C3": (60, 60, 66), "Leather": (70, 52, 40), "Metal": (110, 110, 116),
            "Trim": (192, 146, 70), "Wrap": (226, 222, 214), "Hair": (60, 44, 34), "Fur": (236, 228, 212), "Wood": (87, 72, 58),
            "Paper": (240, 236, 226), "Glow": (255, 214, 120), "Ink": (28, 24, 28), "Eye": (60, 70, 90), "Skin": (230, 200, 170),
            "Blush": (236, 150, 140), "Horn": (58, 44, 40), "Coral": (96, 150, 226)}


def block_of(part):
    if part.startswith("Right"):
        return "RA" if ("Arm" in part or "Hand" in part) else "RL"
    if part.startswith("Left"):
        return "LA" if ("Arm" in part or "Hand" in part) else "LL"
    return "Head" if part == "Head" else "Torso"


def mesh(shot, cf, verts, tris, colour):
    """verts are in the space of cf."""
    rot, at = D.frame(cf)
    world = np.array(verts) @ rot.T + at
    colour = np.array(colour, float)
    for a, b, c in tris:
        p, q, r = world[a], world[b], world[c]
        n = np.cross(q - p, r - p)
        size = np.linalg.norm(n)
        if size < 1e-9:
            continue
        n /= size
        if n @ (shot.eye - p) < 0:
            n = -n
        light = .5 + .5 * max(0, n @ shot.sun) + .1 * n[1]
        shot.quad(np.array([p, q, r, r]), np.clip(colour * light, 0, 255))


def person(shot, kit, look, parts, activity):
    skin, shirt, pants = look["skin"], look["shirt"], look["pants"]
    torso = skin if look["bareTorso"] else shirt
    arm = skin if look["bareArms"] else shirt
    colours = {"Torso": torso, "Head": skin, "RA": arm, "LA": arm, "RL": pants, "LL": pants}
    for name, size in N.B.SIZES.items():
        shot.box(parts[name], size, colours[name])
    for side in ("RA", "LA"):
        shot.box(parts[side] * move(0, -.85, 0), (1.02, .32, 1.02), skin)

    def put(piece, only=None):
        for m in kit[piece]:
            block = block_of(m["part"])
            local = np.array(m["v"]) - np.array(KIT_REST[block])
            mesh(shot, parts[block], local, m["t"], look["colours"].get(m["mat"], FALLBACK.get(m["mat"], (255, 255, 255))))

    for piece in look["wear"]:
        if piece == "LuteBack" and activity == "lute":
            # turned across the chest, as Services/NpcRigService does it
            ut = np.array(KIT_REST["Torso"]) + (0, .2, 0)
            turn = move(0, -.2, -.3) * N.R.euler((0, 0, 50)) * N.R.euler((0, 180, 0))
            for m in kit[piece]:
                mesh(shot, parts["Torso"] * move(0, .2, 0) * turn, np.array(m["v"]) - ut, m["t"],
                     look["colours"].get(m["mat"], FALLBACK.get(m["mat"], (255, 255, 255))))
        else:
            put(piece)

    def tool(name, frame):
        rows = N.TOOLS.get(name) or N.WORN.get(name)
        if isinstance(rows, dict):
            turn = N.R.euler(rows["turn"])
            anchor = np.array(rows["anchor"])
            for m in kit[rows["kit"]]:
                # the game turns a piece about its anchor and scales it
                base = frame * move(*rows["at"]) * turn
                local = (np.array(m["v"]) - anchor) * rows["scale"]
                mesh(shot, base, local, m["t"], look["colours"].get(m["mat"], FALLBACK.get(m["mat"], (255, 255, 255))))
        else:
            for p in rows or []:
                shot.box(frame * N.part_cf(p), p["size"], p["colour"])

    if N.HOLDS.get(activity):
        tool(N.HOLDS[activity], parts["RW"])
    if N.ALSO.get(activity):
        tool(N.ALSO[activity], parts["LW"])
    if activity == "drum":
        tool("drum", parts["Torso"] * move(0, .2, 0))
    if look["pole"]:
        shot.box(parts["RW"] * move(0, 0, -1.3), (.18, .18, 6.8), (110, 86, 62))
        shot.box(parts["RW"] * move(0, 0, -5.0), (.22, .42, .9), D.STEEL)


def shown(activity):
    return activity if activity in N.CLIPS else "stand"


def film(folder):
    kit = json.load(open(os.path.join(folder, "kit.json")))
    looks = json.load(open(os.path.join(folder, "looks.json")))
    # everybody, as he is, from the front
    fresh = lambda name: os.path.exists(os.path.join(folder, name)) and os.path.getmtime(
        os.path.join(folder, name)) > os.path.getmtime(os.path.join(folder, "looks.json"))
    cells = []
    for look in [] if fresh("people.jpg") else looks:
        clip = shown(look["activity"])
        frames = N.made(clip).frames()
        s = D.Shot(300, "threeq", fov=40)
        s.floor()
        for p in N.PROPS.get(N.BY.get(clip), []):
            s.box(N.part_cf(p), p["size"], p["colour"])
        person(s, kit, look, frames[len(frames) // 5], look["activity"])
        cells.append(s.done(f"{look['role']}: {look['id']} ({look['race']})"))
    if cells:
        D.sheet(cells, 6, os.path.join(folder, "people.jpg"))
    # and the new loops and moments, a strip each, on somebody who does them
    by = {l["activity"]: l for l in looks}
    plain = next(l for l in looks if l["id"] == "corin")
    for name in [*N.CLIPS, *N.ONCE]:
        if fresh(f"{name}.jpg"):
            continue
        c = N.made(name)
        frames = c.frames()
        activity = {"walk_hold": "lantern", "walk_carry": "carry", "walk_pole": "guard", "walk": "stand"}.get(name, name)
        look = by.get(activity, plain)
        cells = []
        for view in ("threeq", "side"):
            for i in range(8):
                f = round(i * c.length / 8)
                s = D.Shot(240, view, fov=40)
                s.floor()
                for p in N.PROPS.get(N.BY.get(name), []):
                    s.box(N.part_cf(p), p["size"], p["colour"])
                person(s, kit, look, frames[f], activity)
                cells.append(s.done(f"{name} {f / 60:.1f}s"))
        D.sheet(cells, 8, os.path.join(folder, f"{name}.jpg"))
        print(name, flush=True)


if __name__ == "__main__":
    film(sys.argv[1])
