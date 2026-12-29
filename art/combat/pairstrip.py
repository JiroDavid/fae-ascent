"""Pictures of a pair, started by pairs.py inside its own hidden Blender. Real perspective cameras: the one behind the shoulder
and the four shots of src/client/Finishers.luau (film)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import bpy
import numpy as np
from mathutils import Matrix, Vector

import filmstrip as F
import pairlib as P
import pairs
from pairlib import C, M, R, CF

RACE = {"cindren": (.86, .26, .14), "forgekin": (.62, .66, .72), "umbral": (.22, .2, .28), "zephyrin": (.3, .72, .4), "felyn": (.9, .74, .25),
        "undra": (.25, .5, .85), "noxling": (.5, .28, .72), "melodin": (.95, .6, .72), "terran": (.55, .38, .22)}


class Stage(F.Sheet):
    def __init__(self, p, black):
        self.p = p
        self.bodies_, self.black = p.solved()[1], black
        super().__init__(p.a, self.bodies_, "fae")
        self.scene = bpy.data.scenes.new("pair")
        blend = os.path.join(P.MOBS, "work", p.rig.data["rig"] + ".blend")
        with bpy.data.libraries.load(blend) as (have, take):
            take.objects = [n for n in have.objects if n in p.rig.size]
        self.meat = {o.name.split(".")[0]: o for o in take.objects}
        self.mid = {}
        for n, o in self.meat.items():
            self.scene.collection.objects.link(o)
            o.parent = None
            o.modifiers.clear()
            co = [v.co for v in o.data.vertices]
            self.mid[n] = Vector([(min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3)])
            c = p.rig.colour[n]
            o.color = (0, 0, 0, 1) if black else (*(min(1, v * 1.5 + .08) for v in c), 1)
        grid = self.wide_grid()
        self.put("ground", grid, Matrix(), (.55, .58, .6, 1))
        plate = bpy.data.meshes.new("plate")
        plate.from_pydata([(-60, -60, -.02), (60, -60, -.02), (60, 60, -.02), (-60, 60, -.02)], [], [(0, 1, 2, 3)])
        self.put("plate", plate, Matrix(), (.95, .96, .97, 1) if not black else (1, 1, 1, 1))
        self.moving = []
        s = self.scene
        s.render.engine = "BLENDER_WORKBENCH"
        s.display.render_aa = "5"
        sh = s.display.shading
        sh.light, sh.color_type, sh.background_type = "FLAT" if black else "STUDIO", "OBJECT", "WORLD"
        sh.show_object_outline, sh.object_outline_color = not black, (.06, .06, .08)
        sh.show_shadows, sh.shadow_intensity = not black, .3
        sh.show_cavity = not black
        w = bpy.data.worlds.new("pair")
        w.color = (.86, .88, .9)
        s.world = w
        s.view_settings.view_transform = "Standard"
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        cam.data.sensor_fit, cam.data.angle, cam.data.clip_end = "VERTICAL", 1.2217, 300
        s.collection.objects.link(cam)
        s.camera = self.cam = cam

    def wide_grid(self):
        verts, faces = [], []
        for i in range(-14, 15, 2):
            for a, b in ((0, 1), (1, 0)):
                q = [(i - .02, -14), (i + .02, -14), (i + .02, 14), (i - .02, 14)]
                n = len(verts)
                verts += [(c[a], c[b], 0.0) for c in q]
                faces.append((n, n + 1, n + 2, n + 3))
        me = bpy.data.meshes.new("wide")
        me.from_pydata(verts, [], faces)
        return me

    def pose(self, f, trail):
        for o in self.moving:
            bpy.data.objects.remove(o)
        before = set(self.scene.collection.objects)
        self.figure(f, Matrix(), self.black)
        if trail and not self.black:
            for side in C.HELD.get(self.p.weapon, ("Right",)):
                self.ribbon(f - trail, f, side, Matrix(), (*RACE[self.p.race], 1))
        self.moving = [o for o in self.scene.collection.objects if o not in before]
        if not self.black:
            for o in self.moving:
                if o.name.startswith("UpperTorso") or o.name.startswith("LowerTorso"):
                    o.color = (*RACE[self.p.race], 1)
        one, s = self.p.seen()[f], self.p.rig.scale
        B = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        for n, o in self.meat.items():
            cf, q = one["parts"][n], one["squash"]
            m = B @ Matrix(((cf.x[0], cf.y[0], cf.z[0], cf.p[0]), (cf.x[1], cf.y[1], cf.z[1], cf.p[1]), (cf.x[2], cf.y[2], cf.z[2], cf.p[2]), (0, 0, 0, 1))) @ B.inverted()
            sq = Matrix.Diagonal((q[0], q[2], q[1], 1))
            local = Matrix.Translation(sq @ (m @ self.mid[n])) @ m.to_3x3().to_4x4() @ sq @ Matrix.Translation(-self.mid[n])
            o.matrix_world = Matrix.Rotation(np.pi, 4, "Z") @ Matrix.Scale(s, 4) @ local

    def ribbon(self, first, last, side, place, colour):
        verts, faces = [], []
        for f in range(max(first, 0), last + 1):
            for q in C.tip(self.bodies_[f], self.p.weapon, side):
                verts.append(self.vector(q))
        for i in range(0, len(verts) - 2, 2):
            faces.append((i, i + 1, i + 3, i + 2))
        if faces:
            me = bpy.data.meshes.new("ribbon")
            me.from_pydata(verts, [], faces)
            self.put("ribbon", me, place, colour)

    def look(self, view, f):
        """Where a camera stands and looks, in pair space."""
        p, data = self.p, self.p.rig.data
        b = p.beats
        root = p.home
        if p.way and view != "side":
            root = p.home * p.a.place(f)
        far = p.far
        size = 1 + max(0, data["height"] - 6) * 0.07
        look = (0, (data["height"] - 5) * 0.25, -far * 0.5)
        shots = {"right": (7.5, 1.2, 2.2), "left": (-7.5, 1.2, 2.2), "low": (5.5, -1, -4.5), "high": (3.5, 5.5, 6)}
        if view == "pick":
            return self.at[:3], self.at[3:]
        if view in shots:
            eye = R.add(look, R.mul(shots[view], size))
        elif view == "game":
            down = 0.2
            focus = (2.2, 1.5 + 0.9, 0)
            eye, look = R.add(focus, (0, 8.5 * R.sin(down), 8.5 * R.cos(down))), R.add(focus, (0, 0, -.001))
        else:
            eye, look = {"side": ((14, 1, -far * .6), (0, .5, -far * .6)), "top": ((0, 16, -far * .6 + .01), (0, 0, -far * .6)),
                         "front": ((-7, 2, -far - 9), (0, .5, -far * .5))}[view]
        return root.point(eye), root.point(look)

    def shoot(self, view, f, w, h):
        eye, at = (self.vector(q) for q in self.look(view, f))
        self.cam.location = eye
        self.cam.rotation_euler = (at - eye).to_track_quat("-Z", "Y").to_euler()
        s = self.scene
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
        path = os.path.join(bpy.app.tempdir, "shot.png")
        s.render.filepath, s.render.image_settings.file_format = path, "PNG"
        bpy.ops.render.render(write_still=True, scene=s.name)
        im = bpy.data.images.load(path, check_existing=False)
        px = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(px)
        bpy.data.images.remove(im)
        return px.reshape(h, w, 4)[::-1, :, :3].copy()


def inside(q, tri):
    """Which points are inside a mesh that may be made of several shells: the winding number."""
    a, b, c = (tri[None, :, i] - q[:, None] for i in range(3))
    la, lb, lc = (np.linalg.norm(v, axis=2) for v in (a, b, c))
    top = np.einsum("ijk,ijk->ij", a, np.cross(b, c))
    low = la * lb * lc + np.einsum("ijk,ijk->ij", a, b) * lc + np.einsum("ijk,ijk->ij", b, c) * la + np.einsum("ijk,ijk->ij", c, a) * lb
    return np.abs(np.arctan2(top, low).sum(1)) / (2 * np.pi) > .5


def press(stage, p, step):
    """How deep each held thing and each part of the victim are in each other between contact and hold, on the real meshes."""
    from mathutils.bvhtree import BVHTree

    def mesh(o):
        o.data.calc_loop_triangles()
        v = np.array([o.matrix_world @ q.co for q in o.data.vertices])
        return v, np.array([t.vertices[:] for t in o.data.loop_triangles])

    def deep(q, v, tri):
        near = ((q > v.min(0)) & (q < v.max(0))).all(1)
        q = q[near]
        if not len(q):
            return 0
        q = q[inside(q, v[tri])]
        tree = BVHTree.FromPolygons(v.tolist(), tri.tolist())
        return max((tree.find_nearest(c.tolist())[3] for c in q), default=0)

    b, worst, line = p.beats, {}, {}
    for f in range(b["contact"], b["hold"] + 1, step):
        stage.pose(f, 0)
        bpy.context.view_layer.update()
        for o in stage.moving:
            if not o.name.startswith("HW_") or "Glow" in o.name:
                continue
            kind = o.name.split("_")[1]
            v, tri = mesh(o)
            for n, m in stage.meat.items():
                w, other = mesh(m)
                d = max(deep(v, w, other), deep(w, v, tri))
                if d > .05:
                    line.setdefault((kind, n), []).append(f"{d:.2f}")
                    worst[kind, n] = max(worst.get((kind, n), (0, 0)), (d, f))
    print(f"sheet {p.race} {p.size} on {p.made}: " + "; ".join(f"{k} in {n} {d:.2f} (f{f}, {len(line[k, n])} looks)" for (k, n), (d, f) in sorted(worst.items(), key=lambda i: -i[1][0])))


DIGITS = {"0": "757", "1": "262", "2": "517", "3": "717", "4": "571", "5": "747", "6": "477", "7": "711", "8": "777", "9": "771"}
FONT = {"0": ("111", "101", "101", "101", "111"), "1": ("010", "110", "010", "010", "111"), "2": ("111", "001", "111", "100", "111"),
        "3": ("111", "001", "111", "001", "111"), "4": ("101", "101", "111", "001", "001"), "5": ("111", "100", "111", "001", "111"),
        "6": ("111", "100", "111", "101", "111"), "7": ("111", "001", "010", "010", "010"), "8": ("111", "101", "111", "101", "111"),
        "9": ("111", "101", "111", "001", "111")}


def stamp(px, text, colour, big=3):
    x = 5
    for ch in text:
        for r, row in enumerate(FONT[ch]):
            for c, on in enumerate(row):
                if on == "1":
                    px[5 + r * big:5 + (r + 1) * big, x + c * big:x + (c + 1) * big] = colour
        x += 4 * big


def main(args):
    def value(name, other=None):
        return args[args.index(name) + 1] if name in args else other
    for name in args[args.index("--sheet") + 1:]:
        if name.startswith("--"):
            break
        for p, _ in pairs.load(name):
            b = p.beats
            stage = Stage(p, "--black" in args)
            if "--press" in args:
                press(stage, p, int(value("--press")))
                continue
            stage.at = [float(c) for c in value("--at", "0,0,0,0,0,0").split(",")]
            views = value("--views", "right,left,low,high" if "--shots" in args else "game,right").split(",")
            if value("--frames"):
                frames = F.frames_of(value("--frames"), b["length"])
            elif "--shots" in args or "--black" in args:
                frames = [b["contact"] - 4, b["contact"], (b["contact"] + b["hold"]) // 2, b["hold"], b["cut"], b["cut"] + 8]
            else:
                c, h, k, n = b["contact"], b["hold"], b["cut"], b["length"]
                frames = [0, c - 6, c - 3, c, c + 4, (c + h) // 2, h, (h + k) // 2, k, k + 4, k + 10, (k + 10 + n) // 2]
            w = int(value("--width", 260))
            h, cols = round(w * 9 / 16), int(value("--cols", 6))
            marks = {b[n] for n in ("contact", "cut")}
            shots = {}
            for f in frames:
                stage.pose(f, int(value("--trail", 4)))
                for v in views:
                    px = stage.shoot(v, f, w, h)
                    stamp(px, str(f), (.9, .25, .0) if f in marks else (.1, .1, .12))
                    px[:, -2:] = px[-2:, :] = 1
                    shots[v, f] = px
            rows = []
            for i in range(0, len(frames), cols):
                for v in views:
                    row = [shots[v, f] for f in frames[i:i + cols]]
                    row += [np.ones_like(row[0])] * (cols - len(row))
                    rows.append(np.concatenate(row, 1))
            img = np.concatenate(rows, 0)[::-1]
            im = bpy.data.images.new("sheet", img.shape[1], img.shape[0], alpha=False)
            px = np.ones((*img.shape[:2], 4), np.float32)
            px[..., :3] = img
            im.pixels.foreach_set(px.ravel())
            tag = "_shots" if "--shots" in args else "_black" if "--black" in args else ""
            path = value("--out") or os.path.join(HERE, "out", f"pair_{p.race}_{p.size}{tag}.jpg")
            im.filepath_raw, im.file_format = path, "JPEG"
            im.save()
            print("sheet " + path.replace("\\", "/"))


main(sys.argv[sys.argv.index("--") + 1:])
