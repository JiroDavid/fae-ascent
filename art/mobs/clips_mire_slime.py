"""The motion of the Mire Slime: squash and stretch with the volume kept, the lantern late behind the gel.

    python3 art/mobs/clips_mire_slime.py [--dry] [--round N]     after pbr.py mire_slime

Writes MobClips and MobRigs of both sizes: mire_slime (small) and mire_slime_big share the meshes."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mob_motion as M  # noqa: E402
import skeleton as S  # noqa: E402
from loose import Clip, flat  # noqa: E402
from skeleton import C, CF, R  # noqa: E402

KIND = "mire_slime"
SIZES = {"mire_slime": 1.1, "mire_slime_big": 1.9}
# the puddle of the death waits this much further down than modelled, so that a slime knocked into the air does not show it
DEEP = 3.6
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "src", "shared", "Data")
OUT = os.path.join(HERE, "..", "out", "creatures", KIND)


def F(t):
    return round(t * 60)


def clip(name, seconds):
    c = Clip(name, F(seconds))
    c.other = ("sink", "lamp", "lampturn", "rise")
    return c


def keys(c, *rows):
    """(seconds, ease, channels)"""
    for t, ease, channels in rows:
        c.key(F(t), ease, **channels)
    return c


def still(**change):
    return dict(dict(at=(0, 0, 0), size=(1, 1, 1), Body=(0, 0, 0), Core=(0, 0, 0)), **change)


def idle():
    """Never a still lump: it slumps, gathers itself up and wobbles."""
    c = clip("idle", 3.2)
    keys(c, (0, "inout", still()),
         (.7, "inout", still(size=flat(1.2), Body=(4, 0, 6), Core=(2, 0, -7))),
         (1.5, "inout", still(size=flat(.8), Body=(-4, 0, -2), Core=(-7, 0, 5))),
         (2.0, "out", still(size=flat(1.14), Body=(0, 4, -6), Core=(5, 0, 7), at=(0, .12, 0))),
         (2.5, "inout", still(size=flat(.9), Body=(2, -4, 3), Core=(-4, 0, -3))),
         (3.2, "inout", still()))
    c.shake(F(1.5), .06, 3.5, 2.5)
    return c


def walk():
    """It heaves its front up and out, slaps it down, and drags the rest up after it."""
    c = clip("walk", 1.1)
    keys(c, (0, "inout", still(size=flat(.84))),
         (.28, "out", still(size=flat(1.34, 1.1), Body=(-14, 0, 6), Core=(10, 0, -7), at=(0, .35, -.28))),
         (.50, "in", still(size=flat(.62, 1.45), Body=(-10, 0, 0), Core=(-10, 0, 0), at=(0, 0, -.34))),
         (.72, "out", still(size=flat(.92, 1.1), Body=(6, 0, -4), Core=(9, 0, 5), at=(0, 0, -.05))),
         (.92, "inout", still(size=flat(1.14, .84), Body=(12, 0, -5), Core=(-9, 0, 5), at=(0, .05, .14))),
         (1.1, "inout", still(size=flat(.84))))
    c.shake(F(.52), .07, 6, 7)
    return c.mark("step1", F(.5)).mark("step2", F(.92))


def run():
    """Bounds: squashed down, thrown up long and thin, splatted on landing."""
    c = clip("run", .62)
    keys(c, (0, "inout", still(size=flat(.6, 1.1), Core=(-10, 0, 0))),
         (.09, "out", still(size=flat(.66), Body=(8, 0, 0), Core=(-6, 0, 0), at=(0, 0, .1))),
         (.18, "snap", still(size=flat(1.5), Body=(-20, 0, 0), Core=(16, 0, 0), at=(0, .65, -.1))),
         (.32, "out", still(size=flat(1.1, 1.1), Body=(-6, 0, 0), Core=(4, 0, 0), at=(0, 1.35, 0))),
         (.46, "in", still(size=flat(1.36), Body=(10, 0, 0), Core=(-14, 0, 0), at=(0, .45, 0))),
         (.53, "snap", still(size=flat(.48, 1.15), Body=(4, 0, 0), Core=(10, 0, 0))),
         (.62, "inout", still(size=flat(.6, 1.1), Core=(-10, 0, 0))))
    return c.mark("step1", 1).mark("step2", F(.53))


def bump():
    c = clip("attack_bump", 1.5)
    keys(c, (0, "inout", still()),
         (.45, "out", still(size=flat(.62, .8), Body=(24, 0, 0), Core=(-12, 0, 0), at=(0, 0, .75))),
         (.58, "linear", still(size=flat(.58, .8), Body=(27, 0, 0), Core=(-13, 0, 0), at=(0, 0, .82))),
         (.70, "in", still(size=flat(1.1, 1.95), Body=(-36, 0, 0), Core=(26, 0, 0), at=(0, .35, -1.35))),
         (.85, "out", still(size=flat(.6, 1.3), Body=(-18, 0, 0), Core=(-16, 0, 0), at=(0, 0, -.6))),
         (1.05, "inout", still(size=flat(1.2, .9), Body=(8, 0, 0), Core=(10, 0, 0))),
         (1.5, "inout", still()))
    c.shake(F(.85), .14, 4.5, 4)
    return c.mark("release", F(.58)).mark("hit1", F(.70)).mark("trail_on", F(.58)).mark("trail_off", F(.8)).mark("recover", F(.9))


def pounce():
    """Draws itself down to a low dome, trembles, leaps high as a long drop and comes down flat."""
    c = clip("attack_pounce", 2.1)
    keys(c, (0, "inout", still()),
         (.45, "out", still(size=flat(.5), Body=(8, 0, 0), Core=(0, 0, 12), at=(0, 0, .3))),
         (.80, "inout", still(size=flat(.4), Body=(12, 0, 0), Core=(0, 0, -12), at=(0, 0, .4))),
         (.90, "snap", still(size=flat(1.85), Body=(-20, 0, 0), Core=(18, 0, 0), at=(0, 1.4, -.2))),
         (1.06, "out", still(size=flat(1.15, 1.1), Body=(-6, 0, 0), Core=(6, 0, 0), at=(0, 3.9, 0))),
         (1.18, "in", still(size=flat(1.55), Body=(8, 0, 0), Core=(-14, 0, 0), at=(0, 2.1, 0))),
         (1.25, "linear", still(size=flat(.28, 1.15), Body=(-4, 0, 0), Core=(-20, 0, 0))),
         (1.42, "out", still(size=flat(1.3), Body=(4, 0, 0), Core=(12, 0, 0), at=(0, .35, 0))),
         (1.60, "inout", still(size=flat(.7))),
         (1.82, "inout", still(size=flat(1.12))),
         (2.1, "inout", still()))
    for t in (.45, .55, .65, .73):
        c.shake(F(t), .045, 12, 14)
    c.shake(F(1.25), .12, 4.5, 4.5)
    return c.mark("release", F(.80)).mark("hit1", F(1.25)).mark("slam1", F(1.25)).mark("recover", F(1.45))


def slam():
    """Rears up as tall as it can, hangs there, hops and falls flat: a splat all round."""
    c = clip("attack_slam", 2.3)
    keys(c, (0, "inout", still()),
         (.4, "out", still(size=flat(.6), Body=(-8, 0, 0))),
         (1.0, "inout", still(size=flat(1.85), Body=(18, 0, 6), Core=(-14, 0, 0), at=(0, .15, .3))),
         (1.30, "inout", still(size=flat(2.05), Body=(22, 0, -6), Core=(-16, 0, 0), at=(0, .25, .35))),
         (1.37, "out", still(size=flat(1.7), Body=(8, 0, 0), Core=(-8, 0, 0), at=(0, 1.2, .1))),
         (1.45, "in", still(size=flat(.22, 1.05), Body=(-6, 0, 0), Core=(12, 0, 0))),
         (1.62, "out", still(size=flat(.5), Core=(-10, 0, 0), at=(0, .1, 0))),
         (1.80, "inout", still(size=flat(.34))),
         (2.05, "inout", still(size=flat(1.18), Core=(8, 0, 0))),
         (2.3, "inout", still()))
    c.shake(F(.7), .045, 9, 3)
    c.shake(F(1.45), .14, 5.5, 3.5)
    return c.mark("release", F(1.35)).mark("hit1", F(1.45)).mark("slam1", F(1.45)).mark("glint1", F(1.0)).mark("recover", F(1.7))


def spit():
    """Swells behind, then throws a gob of itself out over the window."""
    c = clip("attack_spit", 1.6)
    keys(c, (0, "inout", still()),
         (.55, "out", still(size=flat(1.22, .86), Body=(20, 0, 0), Core=(-10, 0, 0), at=(0, 0, .35))),
         (.70, "inout", still(size=flat(1.28, .84), Body=(22, 0, 0), Core=(-12, 0, 0), at=(0, 0, .4))),
         (.80, "snap", still(size=flat(.74, 1.34), Body=(-24, 0, 0), Core=(18, 0, 0), at=(0, 0, -.45))),
         (1.0, "out", still(size=flat(1.06), Body=(8, 0, 0), Core=(-10, 0, 0))),
         (1.6, "inout", still()))
    c.shake(F(.82), .07, 5, 5)
    return c.mark("release", F(.70)).mark("hit1", F(.80)).mark("glint1", F(.35)).mark("recover", F(1.0))


def flinch(way, side):
    """The dent goes in where the blow came and the wave runs away from it. side: (pitch, roll) it is thrown."""
    pitch, roll = side
    c = clip("hit_light_" + way, .45)
    squeeze = flat(.7, .72) if pitch else (.68, .82, 1.42)
    keys(c, (0, "inout", still()),
         (.06, "snap", still(size=squeeze, Body=(pitch * 26, 0, roll * 26), Core=(-pitch * 8, 0, -roll * 8), at=(-roll * .28, 0, pitch * .28))),
         (.17, "out", still(size=flat(1.3, 1.16 if pitch else .84), Body=(-pitch * 7, 0, -roll * 7), Core=(pitch * 14, 0, roll * 14))),
         (.29, "inout", still(size=flat(.84), Body=(pitch * 3, 0, roll * 3), Core=(-pitch * 7, 0, -roll * 7))),
         (.45, "inout", still()))
    return c


def stagger():
    c = clip("stagger", 1.1)
    keys(c, (0, "inout", still()),
         (.12, "snap", still(size=flat(.44), Body=(14, 0, 6), Core=(-18, 0, 14), at=(0, 0, .4))),
         (.55, "inout", still(size=flat(.52), Body=(9, 0, -4), Core=(-6, 0, -8), at=(0, 0, .35))),
         (.82, "inout", still(size=flat(1.14), Body=(-5, 0, 0), Core=(8, 0, 0))),
         (1.1, "inout", still()))
    c.shake(F(.14), .1, 4.0, 3.5)
    return c


def launched():
    c = clip("launched", 1.0)
    return keys(c, (0, "inout", still()),
                (.2, "out", still(size=flat(1.4), Body=(22, 0, 8), Core=(-20, 0, 0), at=(0, .4, .1))),
                (1.0, "inout", still(size=flat(1.22), Body=(30, 0, 10), Core=(-24, 0, 0), at=(0, .4, .1))))


def death():
    """It swells, bursts to a low puddle, and the lantern rolls out of what was holding it."""
    c = clip("death", 1.6)

    def d(size, sink, rise, lamp, turn, body=(0, 0, 0)):
        return dict(size=size, Body=body, Core=(0, 0, 0), at=(0, 0, 0), sink=(sink,), rise=(rise,), lamp=lamp, lampturn=turn)
    keys(c, (0, "inout", d((1, 1, 1), 0, 0, (0, 0, 0), (0, 0))),
         (.16, "out", d(flat(1.75), 0, 0, (0, .05, -.1), (-6, 0), (8, 0, 0))),
         (.34, "in", d(flat(.24), .15, DEEP + .25, (0, -.1, -.9), (-30, 0))),
         (.55, "out", d((1.2, .8, 1.2), 1.9, DEEP + .5, (0, -.42, -1.75), (-78, 0))),
         (.72, "in", d((1, 1, 1), 3.6, DEEP + .5, (.05, -.66, -2.1), (-90, 0))),
         (.95, "out", d((1, 1, 1), 3.6, DEEP + .5, (.14, -.62, -2.35), (-90, 65))),
         (1.25, "out", d((1, 1, 1), 3.6, DEEP + .5, (.2, -.66, -2.48), (-90, 98))),
         (1.6, "inout", d((1, 1, 1), 3.6, DEEP + .5, (.2, -.66, -2.5), (-90, 92))))
    return c.mark("fall1", F(.34))


def clips():
    return [idle(), walk(), run(), bump(), pounce(), slam(), spit(),
            flinch("front", (1, 0)), flinch("back", (-1, 0)), flinch("left", (0, -1)), flinch("right", (0, 1)),
            stagger(), launched(), death()]


def card():
    with open(os.path.join(OUT, KIND + ".rig.json")) as f:
        return json.load(f)


def solve(c, skeleton, lamp_at):
    """Frames of joint -> CF with places, and the squash of each."""
    frames = c.frames()
    if c.name != "death":
        # a hop is the slime's, not the puddle's
        for frame in frames:
            x, y, z = frame["Root"].p
            frame["Root"] = frame["Root"].at((x, 0, z))
            frame["Skirt"] = CF((0, y, 0))
        return frames, c.squash()
    for i, frame in enumerate(frames):
        sink, rise = c.value("sink", i)[0], c.value("rise", i)[0]
        frame["Root"] = frame["Root"].at((0, rise, 0))
        frame["Skirt"] = CF((0, -sink - rise, 0))
        pitch, roll = c.value("lampturn", i)
        dx, dy, dz = c.value("lamp", i)
        # where the lantern is from where it stood, whatever the gel round it does
        turn = S.about((1, 0, 0), pitch * 3.14159265 / 180)
        turn = S.about((0, 0, 1), roll * 3.14159265 / 180) * turn
        goal = CF(R.add(lamp_at, (dx, dy, dz))) * turn * CF(R.mul(lamp_at, -1))
        frame.pop("Core", None)
        parent = skeleton.pose(frame)["Body"]
        frame["Core"] = CF(R.mul(lamp_at, -1)) * parent.inv() * goal * CF(lamp_at)
    return frames, c.squash()


def text(kind, raws):
    out = ["--!strict", "-- generated by art/mobs/clips_mire_slime.py, do not edit", "return {"]
    for name, raw in raws.items():
        out += [f"\t{name} = {{", f"\t\tlength = {raw['length']},", f"\t\tfps = {raw['fps']},",
                "\t\tmarks = { " + ", ".join(f"{n} = {t}" for n, t in raw["marks"].items()) + " }," if raw["marks"] else "\t\tmarks = {},",
                "\t\tjoints = {"]
        out += [f'\t\t\t{j} = "{C.text(flat_, 4)}",' for j, flat_ in raw["joints"].items()]
        out.append("\t\t},")
        if raw.get("at"):
            out += ["\t\tat = {"] + [f'\t\t\t{j} = "{C.text(flat_, 3)}",' for j, flat_ in raw["at"].items()] + ["\t\t},"]
        out.append(f'\t\troot = "{C.text(raw["root"], 3)}",')
        out.append("\t\tscale = { " + ", ".join(map(str, raw["scale"])) + " },")
        out.append("\t},")
    out.append("}")
    return "\n".join(out) + "\n"


def rigs():
    """One set of meshes, two sizes."""
    with open(os.path.join(DATA, "MobRigs", KIND + ".luau")) as f:
        made = f.read()
    if "-- deepened" not in made:
        made = deepen(made.replace("return {", "-- deepened and sized by art/mobs/clips_mire_slime.py\nreturn {", 1))
    for name, size in SIZES.items():
        with open(os.path.join(DATA, "MobRigs", name + ".luau"), "w", newline="\n") as f:
            f.write(re.sub(r"\tscale = [\d.]+,", f"\tscale = {size},", made))


def deepen(rig):
    """The puddle rests DEEP further down, the skirt that hangs on it stays where it was."""
    for name, down in (("Root", -DEEP), ("Skirt", DEEP)):
        rig = re.sub(rf'(name = "{name}",\s+part0 = "\w+",\s+part1 = "\w+",\s+c0 = {{ [-\d.]+, )([-\d.]+)',
                     lambda m: m[1] + f"{float(m[2]) + down:.4f}", rig)
    return rig


def sheets(skeleton, centres, solved, end):
    job = []
    for c, frames, sizes in solved:
        picks = {round(i * c.length / 8) for i in range(9)}
        picks |= {f for n, f in c.marks.items() if n.startswith("hit")}
        shots = []
        for f in sorted(picks):
            parts, sq = skeleton.pose(frames[f]), sizes[f]
            out = {}
            for p, centre in centres.items():
                cf = parts[p]
                cols = [R.mul(col, s) for col, s in zip((cf.x, cf.y, cf.z), sq)]
                middle = tuple(a * s for a, s in zip(cf.point(centre), sq))
                back = R.add(R.add(R.mul(cols[0], centre[0]), R.mul(cols[1], centre[1])), R.mul(cols[2], centre[2]))
                if p == "Puddle":
                    middle = R.add(middle, (0, -DEEP * sq[1], 0))
                out[p] = [list(cols[0]), list(cols[1]), list(cols[2]), list(R.sub(middle, back))]
            shots.append(dict(t=f / 60, hit=f == c.marks.get("hit1"), parts=out))
        job.append(dict(name=c.name, shots=shots, side=c.name.startswith(("attack_", "death"))))
    path = os.path.join(HERE, "work", KIND + "_motion.json")
    with open(path, "w") as f:
        json.dump(job, f)
    import subprocess

    import build
    build.blender(os.path.abspath(__file__), [build.windows(path), end], keep=("mob ", "!!", "sheet "))
    subprocess.run(["/mnt/e/tools/fae-py/bin/python3", "-c",
                    "import glob,os,sys\nfrom PIL import Image\nfor p in glob.glob(os.path.join(sys.argv[1], 'mire_slime_motion*.png')):\n"
                    "    Image.open(p).convert('RGB').save(p[:-4] + '.jpg', quality=88); os.remove(p)", M.REVIEW], check=True)


def render(path, end):
    """In Blender: one row for every clip over a floor, so what has sunk under it is gone."""
    import bpy
    import numpy as np
    from mathutils import Matrix

    import look
    import mob_sheet
    import stage
    body, _ = mob_sheet.load(KIND)
    with open(path) as f:
        job = json.load(f)
    stage.studio(False)
    ground = bpy.data.meshes.new("floor")
    ground.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
    floor = bpy.data.objects.new("floor", ground)
    paint = bpy.data.materials.new("floor")
    paint.diffuse_color = (.3, .34, .22, 1)
    paint.use_nodes = True
    shader = next(n for n in paint.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (.16, .19, .11, 1)
    shader.inputs["Roughness"].default_value = .9
    ground.materials.append(paint)
    bpy.context.scene.collection.objects.link(floor)
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def wear(shot):
        for name, (x, y, z, p) in shot["parts"].items():
            m = Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))
            body[name].matrix_world = swap @ m @ swap.inverted()
        bpy.context.view_layer.update()
    w, h = 250, 210
    for page, side in (("_motion_attacks", True), ("_motion", False)):
        rows = []
        for one in (c for c in job if c["side"] == side):
            box = np.array([(x, y, z) for x in (-3.0, 3.0) for y in (-3.4, 2.6) for z in (0, 6.0 if side else 4.2)])
            for turn, title in ((35, ""), (90, " side")) if side else ((35, ""),):
                row = []
                for i, shot in enumerate(one["shots"]):
                    wear(shot)
                    stage.frame(box, turn, 14, w, h, 1.0)
                    label = (one["name"] + title + "  " if not i else "") + f"{shot['t']:.2f}" + (" HIT" if shot["hit"] else "")
                    row.append(stage.titled(look.shoot(w, h), label))
                rows.append(row)
        stage.save(rows, KIND + page + end)


def main(args):
    info = card()
    skeleton = S.Skeleton([(j["name"], j["parent"], j["child"], j["pivot"]) for j in info["joints"]])
    centres = {j["child"]: R.sub(skeleton.pivot[j["name"]], tuple(j["c1"])) for j in info["joints"]}
    lamp_at = skeleton.pivot["Core"]
    solved, raws = [], {name: {} for name in SIZES}
    for c in clips():
        frames, sizes = solve(c, skeleton, lamp_at)
        solved.append((c, frames, sizes))
        places = {j: [f[j].p for f in frames] for j in ("Skirt", "Core") if any(max(map(abs, f.get(j, CF()).p)) > .01 for f in frames)}
        turned = [{j: (v if j == "Root" else CF((0, 0, 0), v.x, v.y, v.z)) for j, v in f.items()} for f in frames]
        raw = S.store(c.name, turned, dict(c.marks), sizes)
        low = min(skeleton.pose(f)["Lantern"].point(centres["Lantern"])[1] * s[1] for f, s in zip(frames, sizes))
        print(f"clip {c.name}: {raw['length']:.2f}s height {min(s[1] for s in sizes):.2f}..{max(s[1] for s in sizes):.2f} "
              f"volume {min(s[0] * s[1] * s[2] for s in sizes):.2f}..{max(s[0] * s[1] * s[2] for s in sizes):.2f} lantern low {low:.2f}")
        for name, size in SIZES.items():
            raws[name][c.name] = dict(raw, at={j: M.thin_at([R.mul(p, size) for p in v]) for j, v in places.items()})
    if "--dry" in args:
        return
    for name in SIZES:
        t = text(name, raws[name])
        with open(os.path.join(DATA, "MobClips", name + ".luau"), "w", newline="\n") as f:
            f.write(t)
        print(f"wrote MobClips/{name}.luau: {len(t)} characters")
    rigs()
    sheets(skeleton, centres, solved, "_round" + args[args.index("--round") + 1] if "--round" in args else "")


if __name__ == "__main__":
    if "--" in sys.argv:
        render(*sys.argv[sys.argv.index("--") + 1:])
    else:
        main(sys.argv[1:])
