"""Pictures of the night blades beside the six block body: in the hold, from 30 studs, standing upright and flat.

    python3 art/weapons/night_blades_look.py [--tiers wood,iron,fae,warden] [--views hold,far,tall,flat]
    (renders in Blender, then builds the sheets with fae-py into art/out/work/night31/models/blades/)"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import night_blades as N  # noqa: E402

SHOTS = os.path.join(N.WORK, "shots")
KINDS = ("katana", "dual_blades", "spear")


def poses():
    """Body and weapon frames per hold, out of the game's own block body (art/combat/r6)."""
    sys.path[:0] = [os.path.join(ART, "combat", "r6"), os.path.join(ART, "combat")]
    from clip6 import Six, fist
    base = {"hips": (0, -0.28, 0, -6, 20, 0), "head": (0, 0, 0), "right_foot": (0.75, -0.8, 0, -8), "left_foot": (-0.85, 0.55, 0, 35)}
    holds = {
        # blade forward and up beside him, the other hand at the scabbard
        "katana": dict(right=fist("right", (0.65, -0.55, -0.55), (0.82, 0.5, -0.27)), left=fist("left", (-0.25, -0.85, -0.3), (-0.2, -0.3, 0.9))),
        "dual_blades": dict(right=fist("right", (0.75, -0.6, -0.3), (0.8, 0.45, -0.4)), left=fist("left", (-0.75, -0.55, -0.3), (-0.8, 0.5, -0.33))),
        # both hands on it, level across the body, point ahead and up
        "spear": dict(right=fist("right", (0.25, -0.9, -0.1), (-0.42, 0.42, -0.8)), grip=(1,), grip_at=(-1.55,)),
    }
    out = {}
    for kind, pose in holds.items():
        home = {**base, "left": fist("left", (-0.4, -0.8, -0.4), (0, 0, -1)), **pose}
        c = Six(f"look_{kind}", "daggers" if kind == "dual_blades" else "sword", 2, home)
        c.guard(0)
        c.guard(2)
        out[kind] = c.frames()[0]
    return out


def shoot(tiers, views):
    import bpy
    from mathutils import Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    objs, sheathed = {}, {}
    for path in (os.path.join(N.OUT, "night_blades.blend"), os.path.join(N.OUT, "warden", "warden.blend")):
        if not os.path.exists(path):
            continue
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith("HW_")]
        for o in dst.objects:
            objs[o.name] = o
            o.location = (0, 0, 0)

    def B(v):
        return Vector((v[0], -v[2], v[1]))

    def place(cf):
        """a Roblox CFrame (clip6's CF) as a Blender matrix acting on Roblox-space points mapped by B"""
        cols = [B(cf.x), B(cf.y), B(cf.z)]
        conv = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
        rot = Matrix((cols[0], cols[1], cols[2])).transposed() @ conv.transposed()
        m = rot.to_4x4()
        m.translation = B(cf.p)
        return m
    # kit -> weapon space, then into Blender's axes, with the grip offset of ItemModel
    conv = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()
    kit = Matrix(((0, 1, 0, 0), (1, 0, 0, -0.05), (0, 0, -1, 0), (0, 0, 0, 1)))

    def held(cf):
        return place(cf) @ conv @ kit

    def mat(name, rgb, rough=0.75):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = [(c / 255) ** 2.2 for c in rgb] + [1]
        b.inputs["Roughness"].default_value = rough
        return m
    skin, cloth, dark = mat("skin", (226, 182, 148)), mat("cloth", (62, 60, 78)), mat("dark", (44, 40, 46))
    floor = mat("floor", (150, 146, 138), 0.9)

    def box(size, m4, m):
        sx, sy, sz = (s / 2 for s in size)
        vs = [B((x, y, z)) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me = bpy.data.meshes.new("b")
        me.from_pydata(vs, [], faces)
        me.materials.append(m)
        o = bpy.data.objects.new("body", me)
        scene.collection.objects.link(o)
        o.matrix_world = m4
        o.modifiers.new("bv", "BEVEL").width = 0.06
        return o
    frames = poses()
    import rigmath as R
    import body6
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.3, 0.36, 0.45, 1)
    bg.inputs[1].default_value = 0.8
    scene.view_settings.view_transform = "Standard"
    for energy, rot in ((2.8, (52, 0, 150)), (1.1, (65, 0, -40))):
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy = energy
        sun.rotation_euler = [math.radians(a) for a in rot]
        scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam

    def look(at, azim, elev, dist, vfov, res):
        """azim: degrees round him from straight ahead (his front is +y here)."""
        a, e = math.radians(azim), math.radians(elev)
        d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
        cam.location = Vector(at) + d * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.sensor_fit = "VERTICAL"
        cam.data.angle = math.radians(vfov)
        scene.render.resolution_x, scene.render.resolution_y = res

    def render(name):
        scene.render.filepath = os.path.join(SHOTS, name + ".png")
        bpy.ops.render.render(write_still=True)

    made = []

    def clear():
        for o in made:
            bpy.data.objects.remove(o)
        made.clear()

    def put(name, m4):
        for n in (name, name + "_Glow"):
            if n in objs:
                o = objs[n].copy()
                scene.collection.objects.link(o)
                o.matrix_world = m4
                made.append(o)

    def body(parts):
        for name in body6.PARTS:
            made.append(box(body6.SIZES[name], place(parts[name]), skin if name in ("Head", "RA", "LA") else cloth if name == "Torso" else dark))
        # a face, so the front reads
        h = parts["Head"]
        for x in (-0.22, 0.22):
            made.append(box((0.14, 0.22, 0.06), place(h.at(h.point((x, 0.05, -0.62)))), dark))

    def ground():
        made.append(box((60, 0.4, 60), place(R.CF((0, R.FLOOR - 0.2, 0))), floor))

    def standing():
        return frames["katana"]
    idle = {"Torso": R.CF((0, 0, 0)), "Head": R.CF((0, 1.6, 0)), "RA": R.CF((1.5, 0, 0)), "LA": R.CF((-1.5, 0, 0)),
            "RL": R.CF((0.5, -2, 0)), "LL": R.CF((-0.5, -2, 0))}
    scene.render.film_transparent = False
    for tier in tiers:
        for kind in KINDS:
            if f"HW_{kind}_{tier}" not in objs:
                continue
            parts = frames[kind]
            clear()
            body(parts)
            ground()
            put(f"HW_{kind}_{tier}", held(parts["RW"]))
            if kind == "dual_blades":
                put(f"HW_dual_blades_off_{tier}", held(parts["LW"]))
            if kind == "katana":
                t = parts["Torso"]
                # Data/WeaponTypes katana.sheath
                pts, edge = R.unit((0, -0.3, 0.95)), (0, 1, 0)
                z = R.mul(pts, -1)
                x = R.unit(R.cross(edge, z))
                put(f"HW_katana_sheath_{tier}", held(t * R.CF((-1.15, -0.65, -0.55), x, R.cross(z, x), z)))
            if "hold" in views:
                look((0.9, 0.3, 0.3), 20, 10, 20, 40, (760, 760))
                render(f"hold_{kind}_{tier}")
                look((0.8, 0, 0.3), 162, 14, 20, 40, (760, 760))
                render(f"back_{kind}_{tier}")
            if "far" in views:
                # 30 studs on a 1080p screen at the game's 70 degrees: the middle 270 x 270 of the picture, as it is
                vf = math.degrees(2 * math.atan(math.tan(math.radians(35)) * 270 / 1080))
                look((0, 0, -0.2), 30, 12, 30, vf, (270, 270))
                render(f"far_{kind}_{tier}")
        if "tall" in views:
            clear()
            body(idle)
            ground()
            x = 2.9
            floor_y = R.FLOOR
            for name, low in (("katana", -1.8), ("katana_sheath", 0.66), ("dual_blades", -0.85), ("dual_blades_off", -0.85), ("spear", -3.02)):
                # upright beside him, resting on the floor, the flat of the blade to the front
                m4 = Matrix.Translation(B((x, floor_y - low, 0))) @ Matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1))).to_4x4()
                put(f"HW_{name}_{tier}", m4)
                x += 1.5
            look((3.3, 0, 1.25), 0, 2, 44, 16.5, (1100, 900))
            render(f"tall_{tier}")
        if "flat" in views:
            clear()
            x = 0.0
            for name in ("katana", "katana_sheath", "dual_blades", "dual_blades_off", "spear"):
                put(f"HW_{name}_{tier}", Matrix.Translation((x, 0, 0)))
                x += 1.55
            cam.data.type = "ORTHO"
            look((3.1, 0, 1.2), 0, 0, 30, 30, (900, 1150))
            cam.data.sensor_fit = "VERTICAL"
            cam.data.ortho_scale = 9.2
            render(f"flat_{tier}")
            cam.data.type = "PERSP"


def sheets(tiers):
    from PIL import Image, ImageDraw

    def load(n):
        p = os.path.join(SHOTS, n + ".png")
        return Image.open(p).convert("RGB") if os.path.exists(p) else None

    def grid(name, rows, cell):
        rows = [(lab, ims) for lab, ims in rows if any(i is not None for i in ims)]
        if not rows:
            return
        cols = max(len(i) for _, i in rows)
        out = Image.new("RGB", (cols * cell[0], len(rows) * cell[1]), (40, 40, 44))
        d = ImageDraw.Draw(out)
        for r, (lab, ims) in enumerate(rows):
            for c, im in enumerate(ims):
                if im is None:
                    continue
                if im.size != cell:
                    im = im.resize(cell, Image.NEAREST if im.width < cell[0] else Image.LANCZOS)
                out.paste(im, (c * cell[0], r * cell[1]))
            d.text((6, r * cell[1] + 6), lab, fill=(255, 255, 255))
        out.save(os.path.join(N.WORK, name + ".jpg"), quality=92)
    for kind in KINDS:
        grid(f"hold_{kind}", [(t, [load(f"hold_{kind}_{t}"), load(f"back_{kind}_{t}")]) for t in tiers], (600, 600))
    # true size on a 1080p screen, then twice as large for reading the sheet
    grid("far_true", [(t, [load(f"far_{k}_{t}") for k in KINDS]) for t in tiers], (270, 270))
    grid("tall", [(t, [load(f"tall_{t}")]) for t in tiers], (880, 720))
    grid("flat", [("", [load(f"flat_{t}") for t in tiers])], (700, 895))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    tiers = (a[a.index("--tiers") + 1] if "--tiers" in a else "wood,iron,fae,warden").split(",")
    views = (a[a.index("--views") + 1] if "--views" in a else "hold,far,tall,flat").split(",")
    if "--" in sys.argv:
        os.makedirs(SHOTS, exist_ok=True)
        shoot(tiers, views)
    elif "--sheets" in a:
        sheets(tiers)
    else:
        sys.path.insert(0, os.path.join(ART, "mobs"))
        import subprocess
        import build as B
        B.blender(os.path.abspath(__file__), a, keep=("mob ", "!!"))
        subprocess.run(["/mnt/e/tools/fae-py/bin/python3", "-B", os.path.abspath(__file__), "--sheets", "--tiers", ",".join(tiers)], check=True)
