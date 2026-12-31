"""The warden set's heavy greatsword, light greatsword and scythe, longer and bigger (night 31). Vaelith's steel, root
wood and red buds, with the parts and the bake of art/weapons/warden_set.py, on one atlas of their own.

    python3 art/weapons/night_great_warden.py [--fast]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ART, "mobs"))
if __name__ == "__main__" and "--" not in sys.argv:
    import build
    build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("CHECK", "set ", "!!"))
    args = ["--fast"] if "--fast" in sys.argv else []
    if not args:
        import subprocess
        subprocess.run(["/mnt/e/tools/fae-py/bin/python3", os.path.join(ART, "mobs", "glow.py"), "../../weapons/out/night_great"], check=True)
    sys.exit()

sys.path.insert(0, HERE)
sys.path.insert(0, ART)
import pbr  # noqa: E402
import warden_bake  # noqa: E402
import warden_set as W  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapes import curve, tube  # noqa: E402

OUT = os.path.join(HERE, "out", "night_great")
# not "greatsword": warden_bake paints a groove for the old blade under that name
PARTS = ("great", "light", "reaper")
EXPORT = dict(great="HW_greatsword_warden", light="HW_light_greatsword_warden", reaper="HW_scythe_warden")
V, table, blade, spin, bar, horn, thorn, root, rootlet, coil, bud, vine, fuller, grip, band, pommel, rings = (
    getattr(W, n) for n in ("V", "table", "blade", "spin", "bar", "horn", "thorn", "root", "rootlet", "coil", "bud",
                            "vine", "fuller", "grip", "band", "pommel", "rings"))


def great(c, part="great"):
    """The Last Watch, grown: a bound ricasso for the upper hand, a slab of a blade with a bite out of it."""
    # z, x of the back, x of the edge, half thickness
    rows = [(0.72, -.27, .27, .125), (2.0, -.27, .27, .12), (2.2, -.58, .58, .115), (2.7, -.52, .52, .11),
            (3.5, -.55, .55, .1), (4.55, -.66, .66, .09), (5.35, -.7, .68, .08), (5.52, -.7, .36, .078),
            (5.78, -.68, .3, .074), (6.02, -.64, .42, .07), (6.14, -.62, .76, .068), (6.5, -.52, .58, .058),
            (6.8, -.3, .32, .048)]
    blade(c, part, rows, fuller=(2.4, 5.25), tip=(0, 0, 7.1))
    w = table([(r[0], r[2], r[3]) for r in rows])
    vine(c, part, 2.4, 5.1, .2, fuller(lambda z: (w(z), w(z, 1))), mat="gold", turns=2.5, thick=.048)
    for s, lift in ((1, .5), (-1, .36)):
        horn(c, part, "steel", [(s * .22, 0, 1.94), (s * .56, 0, 1.98), (s * .76, 0, 2.18), (s * .78, 0, 2.18 + lift)], .13, 6, 9, .45)
        bar(c, part, "iron", [(s * .18, 0, .68), (s * .62, 0, .58), (s * 1.06, 0, .7), (s * 1.25, 0, 1.02)], [.17, .125, .095, .085], 6, 10, .75)
        spin(c, part, "bronze", [(0, -.12), (.125, -.03), (.095, .11), (0, .26)], 7, (s * 1.25, 0, 1.04), (s * .35, 0, 1))
    spin(c, part, "iron", [(.22, .4), (.38, .64), (.33, .86), (.2, 1.0), (0, 1.2)], 8, squash=.55)
    for s in (-1, 1):
        spin(c, part, "bronze", [(0, -.06), (.18, -.04), (.15, .04), (0, .06)], 8, (0, s * .21, .66), (0, s, 0))
    grip(c, part, 1.02, 1.76, .17, 2, 1.7)
    grip(c, part, -1.34, .5, .165, 6, .9)
    pommel(c, part, -1.36, .148)
    rx, ry = lambda z: w(z) + .03, lambda z: w(z, 1) + .085
    root(c, part, coil(1.95, 3.9, 1.7, .05, rx, ry, n=20), .14, .022, 121, 6, 28, 3, .3)
    root(c, part, coil(2.0, 3.4, 1.4, .55, rx, ry, n=16), .1, .018, 122, 6, 24, 1, .25)
    root(c, part, [(-1.0, -.06, .8), (-.55, -.2, .62), (-.05, -.25, .95), (.34, -.2, 1.55), (.3, -.16, 2.3), (-.1, -.15, 2.75)], .1, .022, 123, 6, 22, 2, .2)
    root(c, part, coil(-1.42, -1.66, 1.2, .1, lambda z: .2, lambda z: .15), .05, .012, 124, 5, 16)
    rootlet(c, part, [(.1, -.18, 1.0), (-.28, -.14, 1.7), (-.1, -.15, 2.45), (.34, -.11, 2.9), (.46, -.04, 3.25)], 125, .034)
    rootlet(c, part, [(.05, .18, .9), (.32, .15, 1.6), (-.02, .15, 2.35), (-.32, .1, 2.85)], 126, .032)
    bud(c, part, (.3, -.2, 1.55), (.6, -.7, .4), .125)
    bud(c, part, (-.5, .1, 3.2), (-.8, .3, .5), .09)


def light(c, part="light"):
    """The warden's falchion: one edge swelling to a heavy point, a slot held open, one root up its back."""
    rows = [(.68, -.25, .25, .09), (1.05, -.22, .22, .088), (1.55, -.24, .28, .082), (2.6, -.26, .3, .076),
            (3.6, -.28, .36, .07), (4.45, -.31, .5, .062), (4.95, -.36, .56, .056), (5.12, -.56, .57, .052),
            (5.28, -.3, .55, .05), (5.6, -.34, .42, .044), (5.9, -.4, .18, .036)]
    blade(c, part, rows, fuller=(1.6, 4.2), tip=(-.48, 0, 6.2))
    w = table([(r[0], (r[2] - r[1]) / 2, r[3]) for r in rows])
    vine(c, part, 1.7, 4.3, .09, fuller(lambda z: (w(z), w(z, 1))), mat="gold", turns=2.0, thick=.028)
    bar(c, part, "iron", [(.14, 0, .62), (.6, 0, .54), (.84, 0, .82), (.82, 0, 1.3)], [.11, .08, .06, .045], 6, 10, .75)
    spin(c, part, "bronze", [(0, -.08), (.085, -.02), (.065, .08), (0, .18)], 7, (.82, 0, 1.32), (-.1, 0, 1))
    bar(c, part, "iron", [(-.14, 0, .62), (-.5, 0, .68), (-.64, 0, .5), (-.6, 0, .26)], [.11, .085, .07, .06], 6, 10, .75)
    spin(c, part, "iron", [(.15, .42), (.25, .58), (.21, .76), (.11, .9), (0, 1.0)], 8, squash=.6)
    grip(c, part, -.72, .48, .125, 4, .85)
    pommel(c, part, -.75, .128)
    mid = lambda z: (np_at(rows, z, 1) + np_at(rows, z, 2)) / 2
    rx, ry = lambda z: (np_at(rows, z, 2) - np_at(rows, z, 1)) / 2 + .025, lambda z: np_at(rows, z, 3) + .05
    root(c, part, coil(.55, 2.5, 1.5, .0, rx, ry, mid, 18), .085, .016, 131, 6, 28, 3, .2)
    root(c, part, [(-.55, -.05, .66), (-.3, -.14, .55), (.04, -.16, .66), (.18, -.1, .95), (.02, -.11, 1.35)], .068, .02, 132, 6, 14, 1, .14)
    rootlet(c, part, [(-.22, -.1, 1.9), (-.3, -.02, 2.5), (-.27, .07, 3.0), (-.3, .01, 3.45)], 133, .026)
    rootlet(c, part, [(.0, .11, .66), (.16, .1, 1.1), (-.05, .1, 1.6), (-.2, .05, 2.0)], 134, .024)
    bud(c, part, (.22, -.12, .92), (.55, -.7, .45), .088)
    bud(c, part, (-.3, .05, 2.75), (-.85, .3, .45), .062)


def np_at(rows, z, i):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0]:
            return a[i] + (b[i] - a[i]) * (z - a[0]) / max(b[0] - a[0], 1e-6)
    return rows[0][i] if z < rows[0][0] else rows[-1][i]


def snath(z):
    return .3 * math.sin(math.pi * max(0.0, min(1.0, (z - .9) / 4.3))) ** 1.5


def reaper(c, part="reaper"):
    """Bramble Vigil, grown: a great reaper on a bowed root haft, a hand hold for each fist, thorns along its back."""
    zs = [-2.2, -1.6, -.5, .6, 1.4, 2.2, 3.0, 3.8, 4.6, 5.3]
    bar(c, part, "root", [(snath(z), 0, z) for z in zs], [.14, .14, .13, .13, .135], 8, 30)
    for k in range(2):
        root(c, part, coil(1.0, 5.2, 2.0, k / 2, lambda z: .105, cx=snath, n=26), .062, .048, 171 + k, 6, 36)
    spin(c, part, "iron", [(0, -2.5), (.09, -2.38), (.2, -2.2), (.19, -2.04), (.14, -1.92)], 8)
    grip(c, part, -1.55, -.62, .165, 4)
    grip(c, part, -.5, .56, .165, 4)
    for z in (-.56, 1.0, -1.66):
        band(c, part, z, .19)
    hx = snath(5.2)
    spin(c, part, "iron", [(.15, 4.72), (.25, 4.86), (.21, 5.04), (.27, 5.2), (.28, 5.48), (.19, 5.64), (0, 5.86)], 9, (hx, 0, 0))

    def path(u):
        a = u * 1.2
        return V(-(.12 + 4.2 * math.sin(a) / math.sin(1.2)), 0, 5.28 + .42 * math.sin(u * math.pi) - 1.8 * u ** 2.1)

    def frame(u):
        d = (path(min(u + .01, 1)) - path(max(u - .01, 0))).normalized()
        down = V(d.z, 0, -d.x)
        return path(u), -down if down.z > 0 else down
    loops, back = [], []
    for u in (0, .09, .2, .3, .4, .5, .6, .7, .8, .88, .95):
        p, down = frame(u)
        wide = .92 * (1 - u ** 1.7) + .04
        t = .085 * (1 - u * .65)
        spine = p - down * wide * .42
        back.append((spine, -down))
        sec = ((-.45, 0), (-.36, 1.25), (-.15, .6), (.1, .42), (.34, .72), (.62, 0), (.34, -.72), (.1, -.42), (-.15, -.6), (-.36, -1.25))
        loops.append([p + down * wide * a_ + V(0, b * t, 0) for a_, b in sec])
    loops.append([path(1.0)])
    rings(c, part, "steel", loops, 26)
    for side in (1, -1):
        pts = []
        for i in range(22):
            u = .07 + i / 21 * .6
            p, down = frame(u)
            pts.append(tuple(p + down * math.sin(i / 21 * 5 * math.pi) * .14 * (1 - u * .5) + V(0, side * .05 * (1 - u * .5), 0)))
        c.mesh(part, "bronze", tube(pts, [.028 * (1 - i / 21 * .6) for i in range(22)], 3, .8, up=(0, 1, 0)), 70)
    for i, long in ((1, .5), (3, .4), (5, .3), (7, .2)):
        p, up = back[i]
        thorn(c, part, p - up * .05, up + V(-.55, 0, 0), long, .11, "steel")
    horn(c, part, "steel", [(.16, 0, 5.34), (.62, 0, 5.52), (1.06, 0, 5.36), (1.34, 0, 4.86)], .2, 6, 10, .45)
    out = lambda p: (0, p.y, .4)
    root(c, part, [(.06, .12, 3.7), (.24, .03, 4.5), (.14, -.24, 5.1), (-.34, -.16, 5.55), (-.9, .1, 5.52), (-1.5, -.09, 5.55), (-2.0, .08, 5.6)],
         .14, .016, 173, 6, 36, 4, .24, out=out)
    root(c, part, [(-.02, -.12, 3.6), (-.16, .1, 4.4), (.16, .23, 5.1), (-.16, .17, 5.48), (-.6, -.09, 5.44), (-1.15, .07, 5.34)],
         .095, .014, 174, 5, 28, 2, .18, out=out)
    root(c, part, [(.14, .02, 1.1), (-.06, .16, 1.8), (-.12, -.1, 2.5), (.3, -.05, 3.3)], .055, .014, 175, 5, 16, 3, .2)
    rootlet(c, part, [(.16, -.17, 4.8), (-.3, -.11, 5.2), (-.72, -.09, 5.34), (-1.2, -.04, 5.42)], 177, .028)
    bud(c, part, (hx - .14, -.26, 5.05), (-.4, -.75, -.3), .12)
    bud(c, part, (snath(3.0) + .1, .1, 3.0), (1, .3, .6), .08)


def make(size, fast):
    import bpy
    import kit_check
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    W.PARTS, W.BUILD = PARTS, dict(great=great, light=light, reaper=reaper)
    c = W.creature()
    obs = {}
    for part, pieces in c.parts.items():
        obs[part], _ = pbr.build_part(c, part, pieces)
    meta = W.meta(obs)
    for part, o in obs.items():
        rep = kit_check.report(o, grounded=False, alone=False)
        print("CHECK", EXPORT[part], {k: rep[k] for k in ("tris", "inside_out", "zero_area_faces", "coplanar_pairs")},
              "size", meta[part]["size"], "at", meta[part]["at"])
    W.unwrap(obs)
    images, fill = warden_bake.bake(c, obs, size, OUT, "night_warden", W.BUDS, PARTS, warden_bake.sources())
    mat = pbr.pbr_material("night_warden", images)
    for part, o in obs.items():
        o.data.materials.clear()
        o.data.materials.append(mat)
        for f in o.data.polygons:
            f.material_index = 0
        o.name = EXPORT[part]
        o.data.transform(W.TO_EXPORT)
    pbr.select(list(obs.values()))
    bpy.ops.export_scene.fbx(
        filepath=os.path.join(OUT, "NightWarden.fbx"), use_selection=True, object_types={"MESH"}, global_scale=1.0,
        apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
        bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_triangles=True,
        colors_type="NONE", add_leaf_bones=False, bake_anim=False, path_mode="STRIP")
    with open(os.path.join(OUT, "meta_warden.json"), "w", newline="\n") as f:
        json.dump({EXPORT[p]: meta[p] for p in PARTS}, f, indent=1)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    fast = "--fast" in args
    make(512 if fast else 2048, fast)
