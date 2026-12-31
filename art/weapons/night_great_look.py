"""Review pictures of the night 31 great weapons, from the exported FBX files and their maps (so the pictures also
check the export), and art/weapons/night_great.json.

    python3 art/weapons/night_great_look.py [lineup,holds,far,close]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
ROOT = os.path.dirname(ART)
sys.path.insert(0, os.path.join(ART, "mobs"))
SRC = os.path.join(HERE, "out", "night_great")
OUT = os.path.join(ART, "out", "work", "night31", "models", "great")
TYPES = ("greatsword", "light_greatsword", "scythe")
TIERS = ("wood", "iron", "fae", "warden")
# where the hands are, in studs along the weapon from the main fist toward the tip (kit z)
HANDS = dict(greatsword=dict(main=0.0, off=-0.9, ricasso=1.4), light_greatsword=dict(main=0.0), scythe=dict(main=0.0, off=-1.1))
EDGE = dict(greatsword=[0.8, 7.0], light_greatsword=[0.7, 6.1], scythe=[2.6, 5.7])


def write_json():
    with open(os.path.join(SRC, "meta.json")) as f:
        held = json.load(f)
    with open(os.path.join(SRC, "meta_warden.json")) as f:
        warden = json.load(f)
    rel = lambda name: os.path.relpath(os.path.join(SRC, name), ROOT)
    glowing = os.path.exists(os.path.join(SRC, "night_warden_glowmask.png"))
    maps = dict(color=rel("night_warden_colorglow.png" if glowing else "night_warden_color.png"),
                normal=rel("night_warden_normal.png"), roughness=rel("night_warden_roughness.png"),
                metalness=rel("night_warden_metalness.png"))
    if glowing:
        maps["glow"] = rel("night_warden_glowmask.png")
    out = {
        "about": "Longer greatswords and scythe, night 31. Made by art/weapons/night_great*.py. Not uploaded.",
        "space": "size and at are in the game's weapon space (studs): hand at 0, the tip toward -z, the edge along y. "
                 "at is the bounding box centre from the hand. pivot is the hand (0,0,0). grip and tip are points in that space.",
        "upload_note": "the upload tool only takes files under art/out: copy art/weapons/out/night_great there first",
        "meshes": {},
    }
    for kind in TYPES:
        for tier in TIERS:
            name = f"HW_{kind}_{tier}"
            table, export = (warden, "NightWarden.fbx") if tier == "warden" else (held, "NightGreat.fbx")
            for mesh in (name, name + "_Glow"):
                if mesh not in table:
                    continue
                m = table[mesh]
                row = dict(type=kind, tier=tier, export=rel(export), size=m["size"], at=m["at"], mean=m["mean"], tris=m["tris"])
                if mesh.endswith("_Glow"):
                    row["glow"] = "Neon, HeldWeapons.GLOW, no map"
                else:
                    tip = m["at"][2] - m["size"][2] / 2
                    butt = m["at"][2] + m["size"][2] / 2
                    row.update(pivot=[0, 0, 0], tip=[0, 0, round(tip, 3)], butt=[0, 0, round(butt, 3)],
                               length=round(butt - tip, 3), hands={k: [0, 0, round(-v, 3)] for k, v in HANDS[kind].items()},
                               maps=maps if tier == "warden" else dict(color=rel(mesh + ".png")))
                    if kind == "scythe":
                        # the tip of a scythe is the end of its blade, off the haft
                        row["tip"] = [0, round(m["at"][1] - m["size"][1] / 2, 3), -3.55]
                        row["head"] = [0, 0, -5.3]
                out["meshes"][mesh] = row
    out["looks_edge"] = EDGE
    with open(os.path.join(HERE, "night_great.json"), "w", newline="\n") as f:
        json.dump(out, f, indent=1)
    print("set wrote night_great.json")


if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("set ", "!!"))
    write_json()
    sys.exit()

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

sys.path.insert(0, HERE)
sys.path.insert(0, ART)
sys.path.insert(0, os.path.join(ART, "combat"))
sys.path.insert(0, os.path.join(ART, "combat", "r6"))
import warden_look as L  # noqa: E402
import body6 as B  # noqa: E402
from clip6 import Six, fist  # noqa: E402
import pbr  # noqa: E402

UP, TO_WEAPON, TO_EXPORT, matrix, flat = L.UP, L.TO_WEAPON, L.TO_EXPORT, L.matrix, L.flat


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    out = {}
    for o in set(bpy.data.objects) - before:
        o.data.transform(o.matrix_world)
        o.parent, o.matrix_world = None, Matrix()
        o.data.transform(TO_EXPORT.inverted())
        out[o.name.split(".")[0]] = o
        o.hide_render = True
    return out


def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    held = import_fbx(os.path.join(SRC, "NightGreat.fbx"))
    warden = import_fbx(os.path.join(SRC, "NightWarden.fbx"))
    for name, o in held.items():
        o.data.materials.clear()
        if name.endswith("_Glow"):
            m = flat(name, (90, 222, 226))
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Emission Color"].default_value = (0.1, 0.73, 0.76, 1)
            b.inputs["Emission Strength"].default_value = 1.2
        else:
            m = flat(name, (200, 200, 200), .5, .3, os.path.join(SRC, name + ".png"))
        o.data.materials.append(m)
    files = {k: os.path.join(SRC, f"night_warden_{k}.png") for k in ("color", "normal", "roughness", "metalness", "emissive")}
    images = {}
    for k, path in files.items():
        if os.path.exists(path):
            images[k] = bpy.data.images.load(path)
            if k != "color" and k != "emissive":
                images[k].colorspace_settings.name = "Non-Color"
    mat = pbr.pbr_material("night_warden", images)
    for o in warden.values():
        o.data.materials.clear()
        o.data.materials.append(mat)
    meshes = {**held, **warden}
    old = import_fbx(os.path.join(ART, "out", "held_weapons", "HeldWeapons.fbx"))
    for name, o in old.items():
        o.data.materials.clear()
        png = os.path.join(ART, "out", "held_weapons", name + ".png")
        o.data.materials.append(flat("old" + name, (200, 200, 200), .5, .3, png if os.path.exists(png) else None))
    return meshes, old


def clear():
    for o in list(bpy.context.scene.collection.objects):
        o.hide_render = True


def put(meshes, name, m):
    for n in (name, name + "_Glow"):
        if n in meshes:
            L.copy(meshes[n], m)


def lineup(meshes, old):
    clear()
    x = 0.0
    for kind in TYPES:
        rows = [(f"HW_{kind}_{t}", t) for t in TIERS]
        was = "greatsword" if "great" in kind else "scythe"
        rows.append((f"old:HW_{was}_iron", "old iron"))
        for name, label in rows:
            src, name = (old, name[4:]) if name.startswith("old:") else (meshes, name)
            xs = [v.co.x for v in src[name].data.vertices]
            put(src, name, Matrix.Translation((x - min(xs), 0, 0)))
            L.text(label, (x + (max(xs) - min(xs)) / 2, 0, -3.4), .34)
            x += max(xs) - min(xs) + .45
        x += 1.4
    wide = x - 1.4
    L.shot(os.path.join(OUT, "lineup.png"), (wide / 2 - .2, 0, 2.0), wide * 1.03, (3000, int(3000 * 11.8 / (wide * 1.03))), samples=40)


def close(meshes, old):
    for kind in TYPES:
        clear()
        x = 0.0
        for tier in TIERS:
            name = f"HW_{kind}_{tier}"
            xs = [v.co.x for v in meshes[name].data.vertices]
            put(meshes, name, Matrix.Translation((x - min(xs), 0, 0)))
            x += max(xs) - min(xs) + .5
        wide = x - .5
        high = 9.4
        px = 1900
        L.shot(os.path.join(OUT, f"close_{kind}.png"), (wide / 2, 0, (7.1 - 1.8) / 2 if kind == "greatsword" else (6.2 - 1.25) / 2 if kind == "light_greatsword" else 1.8),
               max(wide * 1.06, high), (px, int(px * high / max(wide * 1.06, high))), (-.3, -1, .12), samples=48)


def stances():
    import moves6
    from races6 import noxling_home
    great = moves6.idle().sample(0)
    reaper = noxling_home.Scythe("x", 2).sample(0)
    # no clip of the light greatsword was there when this was drawn: a one handed ready, blade forward and up
    c = Six("light", "greatsword", 2, {
        "hips": (0.05, -0.3, 0.05, -4, -26, 1), "head": (0, 0, 0),
        "right": fist("right", (0.35, -0.75, -0.6), (0.15, 0.62, -0.77), (0, -0.6, -0.8)),
        "left": fist("left", (-0.5, -0.8, -0.3), (0.1, 0.3, -0.9)),
        "right_foot": (0.85, 0.6, 0, -30), "left_foot": (-0.7, -0.75, 0, 8)})
    c.guard(0)
    return dict(greatsword=great, light_greatsword=c.sample(0), scythe=reaper)


def body(pose, at):
    parts, _ = B.solve(pose)
    skin, cloth, leg = flat("skin", (214, 170, 140)), flat("torso", (88, 92, 104)), flat("leg", (62, 60, 66))
    for name in B.PARTS:
        colour = cloth if name == "Torso" else leg if name in ("RL", "LL") else skin
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.data.transform(at @ UP @ matrix(parts[name]) @ Matrix.Diagonal((*B.SIZES[name], 1)))
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = .07, 2
        o.data.materials.append(colour)
    return parts


def ground(y, wide):
    bpy.ops.mesh.primitive_plane_add(size=wide, location=(0, 0, y))
    o = bpy.context.object
    o.data.materials.append(flat("floor", (120, 112, 100), .95))


def holds(meshes, old, far=False):
    pose = stances()
    for kind in TYPES:
        clear()
        parts = None
        for i, tier in enumerate(TIERS):
            at = Matrix.Translation((i * 8.0, 0, 0))
            parts = body(pose[kind], at)
            put(meshes, f"HW_{kind}_{tier}", at @ UP @ matrix(parts["RW"]) @ TO_WEAPON)
        ground(-3.0, 200)
        if far:
            # as the player sees others: 30 studs off, a 70 degree camera at 1080p
            wide = 2 * 30 * math.tan(math.radians(35)) * 16 / 9
            L.shot(os.path.join(OUT, f"far_{kind}.png"), (12, 0, 0), wide, (1920, 1080), (.55, -1, .32), True, 40)
        else:
            L.shot(os.path.join(OUT, f"hold_{kind}.png"), (12, 0, .8), 31, (2400, 900), (.6, 1, .22), samples=32)
            L.shot(os.path.join(OUT, f"hold_{kind}_back.png"), (12, 0, .8), 31, (2400, 900), (.3, -1, .35), samples=32)
            # one tier from the side, for length against the body
            for o in list(bpy.context.scene.collection.objects):
                o.hide_render = o.hide_render or o.name in ("cam",)
            clear()
            at = Matrix.Translation((0, 0, 0))
            parts = body(pose[kind], at)
            put(meshes, f"HW_{kind}_iron", at @ UP @ matrix(parts["RW"]) @ TO_WEAPON)
            ground(-3.0, 200)
            L.shot(os.path.join(OUT, f"side_{kind}.png"), (0, 0, 1.2), 13, (1100, 1100), (1, .12, .08), samples=32)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    want = args[0].split(",") if args else ("lineup", "close", "holds", "far")
    os.makedirs(OUT, exist_ok=True)
    meshes, old = load()
    for what in want:
        if what == "far":
            holds(meshes, old, True)
        else:
            dict(lineup=lineup, close=close, holds=holds)[what](meshes, old)
