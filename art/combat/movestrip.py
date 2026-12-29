"""Draws movement clips, started by moves.py inside its own hidden Blender. The ground and the stone go by under the body."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import filmstrip as F
import movelib as M
import moves

F.VIEWS["wall"] = (-52, 10)
STONE = (0.62, 0.58, 0.52, 1)


class MoveSheet(F.Sheet):
    def __init__(self, c, turns, world, tier, strobe=None):
        super().__init__(c, [M.R.forward(t) for t in turns], tier)
        self.strobe = strobe
        if strobe:
            p = [c.carried(f).p for f in (0, c.length)]
            self.off = M.move(0, 0, -(p[0][2] + p[1][2]) / 2)
            self.bodies = [{n: self.off * cf for n, cf in b.items()} for b in world]
        self.solid = [self.box("stone", (s[0], s[2], s[1]), 0) for _, s in c.blocks]

    def ground(self, place, frame):
        from mathutils import Matrix
        c = self.clip
        home = self.off if self.strobe else c.carried(frame).inv()
        if c.info.get("ground") != "none":
            # one-stud squares that stay where they are in the world
            z = home.inv().p[2]
            at = home * M.move(0, 0, round(z)) if abs(home.x[0]) > 0.99 else home * M.move(0, 0, round(z))
            self.put("floor", self.floor, place @ self.matrix(at) @ Matrix.Translation((0, 0, -3.0)), (0.72, 0.72, 0.75, 1))
        for me, (mid, _) in zip(self.solid, c.blocks if home.z[2] > 0.9 else ()):   # out of the picture once the camera turns
            self.put("stone", me, place @ self.matrix(home * M.CF(mid)), STONE)

    def figure(self, frame, place, black=False, weapon=True):
        for f in self.strobe or [frame]:
            super().figure(f, place, black, weapon or bool(self.strobe))

    def path(self, frames, sides, place):
        """The way of the hips, one dot a frame."""
        from mathutils import Matrix
        dot = self.box("dot", (0.1, 0.1, 0.1), 0)
        for f in frames:
            p = self.bodies[f]["LowerTorso"].p
            self.put("dot", dot, place @ Matrix.Translation(self.vector((p[0] + 2.5, p[1], p[2]))), F.ORANGE)
            self.put("dot", dot, place @ Matrix.Translation(self.vector((p[0] - 2.5, p[1], p[2]))), F.ORANGE)


def main(args):
    def value(name, other=None):
        return args[args.index(name) + 1] if name in args else other
    what = "--path" if "--path" in args else "--sheet"
    names = []
    for a in args[args.index(what) + 1:]:
        if a.startswith("--"):
            break
        names.append(a)
    for (name, kind), c in moves.load(names).items():
        c.weapon = value("--weapon", c.weapon)
        turns, world = M.replayed(c)
        tag = name + ("" if kind == "base" else "_" + kind)
        title = f"{name} {kind}   {c.weapon}   {c.length} frames, {c.length / M.FPS:.2f} s"
        frames = value("--frames")
        frames = F.frames_of(frames, c.length) if frames else None
        if what == "--path":
            frames = frames or [round(i * c.length / 7) for i in range(8)]
            sheet = MoveSheet(c, turns, world, "fae", frames)
            out = value("--out", os.path.join(HERE, "out", f"move_{tag}_path.png"))
            cell = {"frame": 0, "view": value("--views", "side"), "path": list(range(c.length + 1)), "label": f"f{frames}"}
            sheet.draw([cell], 1, out, title, int(value("--size", 1100)), 0)
            continue
        cols = int(value("--cols", 10))
        if not frames:
            chosen = {0, c.length, *c.marks.values()}
            while len(chosen) < min(cols, c.length + 1):
                line = sorted(chosen)
                a, b = max(zip(line, line[1:]), key=lambda p: p[1] - p[0])
                chosen.add((a + b) // 2)
            frames = sorted(chosen)
        cells = []
        for i in range(0, len(frames), cols):
            row = frames[i:i + cols]
            for v in value("--views", "game,side").split(","):
                cells += [{"frame": f, "view": v} for f in row]
                cells += [{"frame": row[-1], "view": v} for _ in range(cols - len(row) if len(frames) > cols else 0)]
        sheet = MoveSheet(c, turns, world, "fae")
        sheet.draw(cells, min(cols, len(frames)), value("--out", os.path.join(HERE, "out", f"move_{tag}.png")), title,
                   int(value("--size", 210)), int(value("--trail", 0)))


main(sys.argv[sys.argv.index("--") + 1:])
