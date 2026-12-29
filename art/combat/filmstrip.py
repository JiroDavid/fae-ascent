"""Draws a clip as contact sheets, without Studio and without anybody's open Blender. Safe to run many at once.

    python3 art/combat/filmstrip.py cindren m1_1             the three sheets below, into art/combat/out/
    python3 art/combat/filmstrip.py cindren m1_1 --frames 20:40 --views front,side,game,top
    python3 art/combat/filmstrip.py cindren m1_1 --frames 0,5,18,34 --size 420 --cols 4 --out E:/tmp/look.png

<clip>_strip.png  the whole move, front three-quarter and side
<clip>_hit.png    every frame from four before to five after each hit, game camera and side
<clip>_pose.png   the hit pose in black and the path of the tip, from the game camera, the side, the front and above
combo             in place of a clip: the whole M1 combo as the game chains it, every clip up to its `open` in the kit,
                  sampled evenly over real time, from the game camera and the side (--cols, --every frames)
<clip>.txt        the numbers of author.py --check

--views  front side game back left top (the game camera stands behind the right shoulder)
--frames a:b, a:b:step or a list; without it the sheets above are made
--tier   wood, iron or fae weapon (fae)     --blender  path of blender.exe
Orange frame number and border: a hit. Red limbs are the right side, blue the left, the dark dot is the face.
The ribbon is where the outer part of the weapon was in the last frames. What is drawn is the exported data, so it is
what the game plays; movement that the kit adds (push, dash, leap) is not in it.
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "races")]
BLENDER = "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
# nice does not reach a Windows program: Blender puts itself below normal priority, and takes four threads
QUIET = "import ctypes;k=ctypes.windll.kernel32;k.GetCurrentProcess.restype=ctypes.c_void_p;k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()),0x4000);print('quiet',hex(k.GetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()))))"
CALM = ["--background", "--factory-startup", "--threads", "4", "--python-exit-code", "1", "--python-expr", QUIET]


def options(args):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("race")
    p.add_argument("clip")
    p.add_argument("--frames")
    p.add_argument("--every", type=int, default=4)
    p.add_argument("--views", default="front,side")
    p.add_argument("--cols", type=int, default=0)
    p.add_argument("--size", type=int, default=420)
    p.add_argument("--trail", type=int, default=7)
    p.add_argument("--tier", default="fae")
    p.add_argument("--out")
    p.add_argument("--blender", default=BLENDER)
    return p.parse_args(args)


def windows(path):
    if path.startswith("/mnt/"):
        return path[5].upper() + ":" + path[6:]
    return path


def launch(args):
    o = options(args)
    if o.out:
        # Blender runs on Windows and starts in its own folder
        at = args.index("--out") + 1
        args = args[:at] + [windows(o.out if ":" in o.out else os.path.abspath(o.out))] + args[at + 1:]
    r = subprocess.run(["nice", "-n", "15", o.blender, *CALM, "--python",
                        windows(os.path.abspath(__file__)), "--", *args], capture_output=True, text=True, errors="replace")
    said = [line for line in r.stdout.splitlines() if line.startswith("sheet ")]
    print("\n".join(said))
    if r.returncode or not said:
        sys.exit(r.stdout[-3000:] + r.stderr[-3000:])


# ---------------------------------------------------------------- inside Blender

VIEWS = {  # turn of the body about the upright axis, then how far the camera looks down, degrees
    "front": (180 + 38, 12), "side": (-90, 4), "left": (90, 4), "game": (-11, 14), "back": (0, 8), "top": (0, 88),
}
SKIN = {"Right": (0.78, 0.33, 0.28, 1), "Left": (0.30, 0.45, 0.72, 1)}
GREY, HEAD, FACE = (0.62, 0.62, 0.64, 1), (0.72, 0.70, 0.67, 1), (0.05, 0.05, 0.06, 1)
STEEL, ORANGE, INK = (0.34, 0.33, 0.36, 1), (0.95, 0.42, 0.05, 1), (0.12, 0.12, 0.14, 1)


class Sheet:
    def __init__(self, clip, bodies, tier):
        import bpy
        import clip as C
        self.bpy, self.C, self.clip, self.bodies, self.tier = bpy, C, clip, bodies, tier
        self.hits = sorted(f for n, f in clip.marks.items() if n.startswith("hit"))
        self.names = {}
        for name, f in clip.marks.items():
            self.names.setdefault(f, []).append(name)
        self.held = C.meshes(clip.weapon, tier)
        wanted = {n for n, _ in self.held}
        with bpy.data.libraries.load(os.path.join(HERE, "weapons.blend")) as (have, take):
            take.meshes = [n for n in have.meshes if n in wanted]
        self.boxes = {}
        for part, size in C.R.SIZES.items():
            self.boxes[part] = self.box(part, (size[0], size[2], size[1]), 0.06)
        self.boxes["face"] = self.box("face", (0.5, 0.06, 0.22), 0)
        self.floor = self.grid()

    def box(self, name, size, soft):
        import bmesh
        me = self.bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = [c * s for c, s in zip(v.co, size)]
        if soft:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=soft, segments=2, affect="EDGES")
        bm.to_mesh(me)
        bm.free()
        return me

    def grid(self):
        """One-stud squares on the floor, so a sliding foot shows."""
        verts, faces = [], []
        for i in range(-4, 5):
            for a, b in ((0, 1), (1, 0)):
                w = 0.05 if i == 0 else 0.022
                quad = [(i - w, -4), (i + w, -4), (i + w, 4), (i - w, 4)]
                n = len(verts)
                verts += [((q[a], q[b], 0)) for q in quad]
                faces.append((n, n + 1, n + 2, n + 3))
        me = self.bpy.data.meshes.new("floor")
        me.from_pydata(verts, [], faces)
        return me

    def matrix(self, cf):
        """Roblox (x, y, z) is Blender (x, -z, y); meshes are already turned, so the basis is changed on both sides."""
        from mathutils import Matrix
        def b(v): return (v[0], -v[2], v[1])
        x, y, z, p = b(cf.x), b(tuple(-c for c in cf.z)), b(cf.y), b(cf.p)
        return Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))

    def view(self, name):
        from math import radians
        from mathutils import Matrix
        turn, down = VIEWS[name]
        return Matrix.Rotation(radians(down), 4, "X") @ Matrix.Rotation(radians(turn), 4, "Z")

    def put(self, name, data, matrix, colour):
        ob = self.bpy.data.objects.new(name, data)
        self.scene.collection.objects.link(ob)
        ob.matrix_world = matrix
        ob.color = colour
        return ob

    def text(self, body, x, z, size, colour, align="LEFT"):
        from mathutils import Matrix
        cu = self.bpy.data.curves.new("text", "FONT")
        cu.body, cu.size, cu.align_x = body, size, align
        self.put("text", cu, Matrix.Translation((x, -30, z)) @ Matrix.Rotation(1.5707963, 4, "X"), colour)

    def ribbon(self, first, last, side, place, colour):
        from mathutils import Vector
        verts, faces = [], []
        for f in range(max(first, 0), last + 1):
            for p in self.C.tip(self.bodies[f], self.clip.weapon, side):
                verts.append(Vector((p[0], -p[2], p[1])))
        for i in range(0, len(verts) - 2, 2):
            faces.append((i, i + 1, i + 3, i + 2))
        if faces:
            me = self.bpy.data.meshes.new("ribbon")
            me.from_pydata(verts, [], faces)
            self.put("ribbon", me, place, colour)

    def figure(self, frame, place, black=False, weapon=True):
        body = self.bodies[frame]
        from mathutils import Matrix
        for part, me in self.boxes.items():
            if part == "face":
                at = place @ self.matrix(body["Head"]) @ Matrix.Translation((0, 0.62, 0.08))
                colour = FACE
            else:
                at = place @ self.matrix(body[part])
                colour = SKIN["Right"] if part.startswith("Right") else SKIN["Left"] if part.startswith("Left") else \
                    HEAD if part == "Head" else GREY
            self.put(part, me, at, (0, 0, 0, 1) if black else colour)
        if weapon:
            for name, side in self.held:
                hand = body[side + "Hand"] * self.C.CF(self.C.R.WEAPON_AT)
                # the entries already carry their own middle, see build_weapons.py
                self.put(name, self.bpy.data.meshes[name], place @ self.matrix(hand),
                         (0, 0, 0, 1) if black else (0.25, 0.8, 0.85, 1) if "Glow" in name else STEEL)

    def ground(self, place, frame):
        from mathutils import Matrix
        self.put("floor", self.floor, place @ Matrix.Translation((0, 0, -3.0)), (0.72, 0.72, 0.75, 1))

    def reach(self, cells):
        """Half width and the lowest and highest point any cell needs, so nothing is cut off and nothing is tiny."""
        wide, low, high = 2.2, -3.2, 2.6
        for cell in cells:
            turn = self.view(cell["view"])
            for f in cell.get("path") or [cell["frame"]]:
                body = self.bodies[f]
                points = [body[p].p for p in ("Head", "RightHand", "LeftHand", "RightFoot", "LeftFoot")]
                for side in self.C.HELD.get(self.clip.weapon, ("Right",)):
                    points += self.C.tip(body, self.clip.weapon, side)
                for p in points:
                    q = turn @ self.vector(p)
                    wide, low, high = max(wide, abs(q.x) + 0.5), min(low, q.z - 0.5), max(high, q.z + 0.6)
        return wide, low, high

    def vector(self, p):
        from mathutils import Vector
        return Vector((p[0], -p[2], p[1]))

    def draw(self, cells, cols, path, title, pixels, trail, flat=False):
        """cells: dicts with frame, view and maybe black, path (frames of a tip path), label"""
        from mathutils import Matrix
        bpy = self.bpy
        self.scene = bpy.data.scenes.new("sheet")
        wide, low, high = self.reach(cells)
        w, h = wide * 2 + 0.3, high - low + 1.1
        rows = (len(cells) + cols - 1) // cols
        for i, cell in enumerate(cells):
            f, x, z = cell["frame"], (i % cols) * w, -(i // cols) * h
            place = Matrix.Translation((x, 0, z)) @ self.view(cell["view"])
            hit = f in self.hits and not cell.get("path")
            plate = bpy.data.meshes.new("plate")
            a, b, c, d = -w / 2 + 0.06, w / 2 - 0.06, low, high + 1.0
            plate.from_pydata([(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)], [], [(0, 1, 2, 3)])
            self.put("plate", plate, Matrix.Translation((x, 60, z)), (1, 0.86, 0.68, 1) if hit else (0.93, 0.93, 0.94, 1))
            if hit:
                for lo, hi in (((a, c), (b, c + 0.12)), ((a, d - 0.12), (b, d)), ((a, c), (a + 0.12, d)), ((b - 0.12, c), (b, d))):
                    edge = bpy.data.meshes.new("edge")
                    edge.from_pydata([(lo[0], 0, lo[1]), (hi[0], 0, lo[1]), (hi[0], 0, hi[1]), (lo[0], 0, hi[1])], [], [(0, 1, 2, 3)])
                    self.put("edge", edge, Matrix.Translation((x, -29, z)), ORANGE)
            if not cell.get("black"):
                self.ground(place, f)
            sides = self.C.HELD.get(self.clip.weapon, ("Right",))
            if cell.get("path"):
                self.path(cell["path"], sides, place)
                self.figure(f, place, weapon=False)
            else:
                self.figure(f, place, cell.get("black"))
                if trail and not cell.get("black"):
                    for side in sides:
                        self.ribbon(f - trail, f, side, place, (0.98, 0.62, 0.2, 1) if side == "Right" else (0.4, 0.75, 0.95, 1))
            label = cell.get("label") or f"f{f}  {f / self.C.FPS:.2f}s"
            self.text(label, x + a + 0.25, z + d - 0.75, 0.62, ORANGE if hit else INK)
            marks = [n for n in self.names.get(f, []) if not cell.get("path")]
            self.text(" ".join(marks) if marks else cell["view"], x + b - 0.25, z + d - 0.75, 0.55 if marks else 0.42,
                      ORANGE if hit else INK, "RIGHT")
        self.text(title, -w / 2 + 0.1, high + 1.35, 0.8, INK)
        top, bottom = high + 2.3, -(rows - 1) * h + low - 0.1
        width, height = cols * w, top - bottom
        cam = bpy.data.cameras.new("cam")
        cam.type, cam.clip_end = "ORTHO", 500
        cam.ortho_scale = max(width, height)
        ob = self.put("cam", cam, Matrix.Translation(((cols - 1) * w / 2, -100, (top + bottom) / 2)) @ Matrix.Rotation(1.5707963, 4, "X"), INK)
        s = self.scene
        s.camera = ob
        scale = pixels / w
        s.render.resolution_x, s.render.resolution_y = int(width * scale), int(height * scale)
        s.render.engine = "BLENDER_WORKBENCH"
        s.display.render_aa = "8"
        sh = s.display.shading
        sh.light, sh.color_type, sh.background_type = "FLAT" if flat else "STUDIO", "OBJECT", "WORLD"
        sh.show_cavity = not flat
        if not flat:
            sh.cavity_type = "SCREEN"
        sh.show_object_outline, sh.object_outline_color = True, (0, 0, 0) if flat else (0.08, 0.08, 0.1)
        world = bpy.data.worlds.new("sheet")
        world.color = (0.8, 0.8, 0.82)
        s.world = world
        s.view_settings.view_transform = "Standard"
        s.render.image_settings.file_format = "PNG"
        s.render.filepath = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.render.render(write_still=True, scene=s.name)
        for ob in list(s.collection.objects):
            bpy.data.objects.remove(ob)
        bpy.data.scenes.remove(s)
        print("sheet " + path.replace("\\", "/"))

    def path(self, frames, sides, place):
        """The way of the tip: a dot per frame, dark at the start and bright at the end, the hits orange and large."""
        from mathutils import Matrix
        dot = self.bpy.data.meshes.get("dot") or self.box("dot", (0.13, 0.13, 0.13), 0)
        for side in sides:
            for i, f in enumerate(frames):
                p = self.C.tip(self.bodies[f], self.clip.weapon, side)[1]
                hit, x = f in self.hits, i / max(len(frames) - 1, 1)
                colour = ORANGE if hit else (0.1 + 0.2 * x, 0.15 + 0.6 * x, 0.35 + 0.45 * x, 1) if side == "Right" else \
                    (0.45 + 0.4 * x, 0.1 + 0.4 * x, 0.4 + 0.4 * x, 1)
                self.put("dot", dot, place @ Matrix.Translation(self.vector(p)) @ Matrix.Scale(3 if hit else 1, 4), colour)


def frames_of(text, last):
    if ":" in text:
        parts = [int(p) for p in text.split(":")]
        return [f for f in range(parts[0], parts[1] + 1, parts[2] if len(parts) > 2 else 1) if f <= last]
    return [min(int(p), last) for p in text.split(",")]


def combo(o, clips, C):
    """The M1 clips after each other, each blending into the next over BLEND_IN of Casts.luau like in the game."""
    import re
    with open(os.path.join(HERE, "..", "..", "src", "shared", "Data", "Kits", o.race + ".luau"), encoding="utf-8") as f:
        kit = f.read()
    blend = 0.05
    names = sorted(n for n in clips if n.startswith("m1_"))

    def mixed(a, b):
        at = C.R.add(C.R.mul(a.p, 1 - x), C.R.mul(b.p, x))
        return C.R.from_quat(C.R.slerp(a.quat(), b.quat(), x), at)
    frames, labels, marks = [], [], {}
    for name in names:
        c = clips[name]
        # the entry of this move, and the first `open` in it
        entry = kit[re.search(rf"\b{o.race}_{name} = ", kit).end():]
        stop = re.search(r"\bopen = ([\d.]+)", entry)
        last = c.length if name == names[-1] or not stop else min(c.length, round(float(stop.group(1)) * C.FPS))
        raw, before = C.export(c), frames[-1] if frames else None
        for n, f in c.marks.items():
            if n.startswith("hit") and f <= last:
                marks[len(frames) + f] = f"{name} {n}"
        for f in range(last + 1):
            now = C.replay(raw, f)
            x = min(f / (blend * C.FPS), 1)
            if before and x < 1:
                now = {j: mixed(before[j], now[j]) for j in now}
            frames.append(now)
            labels.append(f"{name} f{f}")
    whole = C.Clip("combo", clips[names[0]].weapon, len(frames) - 1)
    whole.marks = {n: f for f, n in marks.items()}
    sheet = Sheet(whole, [C.R.forward(t) for t in frames], o.tier)
    sheet.hits = set(marks)
    chosen = sorted(set(range(0, len(frames), o.every)) | set(marks))
    cols = o.cols or 14
    cells = []
    for i in range(0, len(chosen), cols):
        row = chosen[i:i + cols]
        for v in ("game", "side"):
            cells += [{"frame": f, "view": v, "label": labels[f]} for f in row]
            cells += [{"frame": row[-1], "view": v, "label": labels[row[-1]]} for _ in range(cols - len(row))]
    path = o.out or os.path.join(HERE, "out", f"{o.race}_combo.png")
    sheet.draw(cells, cols, path, f"{o.race} combo   {len(frames) / C.FPS:.2f} s, every {o.every} frames", min(o.size, 260), o.trail)


def inside(args):
    o = options(args)
    import author
    import clip as C
    clips = author.load(o.race)
    if o.clip == "combo":
        combo(o, clips, C)
        return
    if o.clip not in clips:
        raise SystemExit(f"{o.race} has no clip {o.clip}, only {', '.join(clips) or 'none yet'}")
    c = clips[o.clip]
    raw = C.export(c)
    bodies = [C.R.forward(C.replay(raw, f)) for f in range(c.length + 1)]
    sheet = Sheet(c, bodies, o.tier)
    base = os.path.join(HERE, "out", f"{o.race}_{o.clip}")
    title = f"{o.race} {o.clip}   {c.weapon}   {c.length} frames, {c.length / C.FPS:.2f} s"
    views = o.views.split(",")
    if o.frames:
        frames = frames_of(o.frames, c.length)
        cols = o.cols or min(len(frames), 12)
        cells = []
        for start in range(0, len(frames), cols):
            row = frames[start:start + cols]
            for v in views:
                cells += [{"frame": f, "view": v} for f in row]
                # a short last row is filled up, so every row stays one view
                cells += [{"frame": row[-1], "view": v} for _ in range(cols - len(row))]
        sheet.draw(cells, cols, o.out or f"{base}_frames.png", title, o.size, o.trail)
        return
    cols = o.cols or 6
    marks = sorted(set(sheet.names) | {0, c.length})
    chosen = set(marks)
    # the emptiest stretch gets the next frame until two rows per view are full
    want = max(18, -(-len(chosen) // cols) * cols)
    while len(chosen) < min(want, c.length + 1):
        line = sorted(chosen)
        a, b = max(zip(line, line[1:]), key=lambda p: p[1] - p[0])
        chosen.add((a + b) // 2)
    line = sorted(chosen)
    cells = [{"frame": f, "view": v} for i in range(0, len(line), cols) for v in views for f in line[i:i + cols]]
    sheet.draw(cells, cols, f"{base}_strip.png", title, o.size, o.trail)
    near = [[max(0, min(c.length, h + d)) for d in range(-4, 6)] for h in sheet.hits]
    if near:
        cells = [{"frame": f, "view": v} for row in near for part in (row[:5], row[5:])
                 for v in ("game", "side") for f in part]
        sheet.draw(cells, 5, f"{base}_hit.png", title + "   every frame around the hit", o.size + 80, o.trail)
        cells = []
        for h in sheet.hits:
            first = max(0, h - 24)
            whole = list(range(first, min(c.length, h + 16) + 1))
            cells += [{"frame": h, "view": v, "black": True} for v in ("game", "side", "front")]
            cells += [{"frame": h, "view": v, "path": whole, "label": f"tip f{whole[0]}-f{whole[-1]}"}
                      for v in ("game", "side", "top")]
        sheet.draw(cells, 3, f"{base}_pose.png", title + "   hit pose in black, path of the tip", o.size + 220, 0, True)
    with open(base + ".txt", "w", newline="\n") as f:
        f.write("\n".join(C.report(c)) + "\n")
    print("sheet " + (base + ".txt").replace("\\", "/"))


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        launch(sys.argv[1:])
