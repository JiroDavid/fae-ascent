"""Does a building fit its plot? Prints PASS or FAIL for each check.

  python3 check_fit.py --plot 12 --box X0 Y0 X1 Y1 Z0 Z1 [--yaw DEG] [--door-yaw DEG]
      a building's world bounding box in Blender studs (x, y, bottom z, top z); --yaw turns the box about its centre
  python3 check_fit.py --plot 10 --set plaza --at -300 -25 173.0815 [--objects PlazaFloor,Arcade]
      a built Blender set: reads art/out/<set>_baked.blend through headless Blender, places it at --at;
      --objects keeps only meshes whose names start with one of the given words
  python3 check_fit.py --plot all
      checks every plot outline against the terrain, walls, streets, the plaza and its neighbours

Checks: footprint inside the plot, ground slope under it, front door facing the plot's street, height under the limit,
clearance from the city wall, towers and the plaza ring, and (for a set) that its base sits on the plot floor."""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fterrain as T  # noqa: E402

LAY = json.load(open(os.path.join(HERE, "foundation_layout.json")))
PLOTS = {p["id"]: p for p in LAY["plots"]}
BLENDER = "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
OUT = os.path.join(HERE, "..", "out")
WALL_CLEAR = 6.0
RESULTS = []


def check(name, ok, detail):
    RESULTS.append(ok)
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")


def rect(cx, cy, w, d, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + c * x - s * y, cy + s * x + c * y) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def edge_points(poly, step=2.0):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        n = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out


def plot_shape(p):
    if p.get("round"):
        r = p["round"]
        return [(p["centre"][0] + r * math.cos(2 * math.pi * k / 48), p["centre"][1] + r * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    return [tuple(q) for q in p["corners"]]


def inside(pt, p, tol=0.5):
    if p.get("round"):
        return math.dist(pt, p["centre"]) <= p["round"] + tol
    c = p["corners"]
    cx, cy = p["centre"]
    yaw = p["yaw"]
    lx = (pt[0] - cx) * math.cos(yaw) + (pt[1] - cy) * math.sin(yaw)
    ly = -(pt[0] - cx) * math.sin(yaw) + (pt[1] - cy) * math.cos(yaw)
    return abs(lx) <= p["w"] / 2 + tol and abs(ly) <= p["d"] / 2 + tol and len(c) == 4


def wall_clearance(foot):
    worst, what = 1e9, ""
    for wl in LAY["walls"]:
        for i in range(len(wl["pts"]) - 1):
            for q in foot:
                d = T.dist_seg(q, wl["pts"][i], wl["pts"][i + 1]) - wl["T"] / 2
                if d < worst:
                    worst, what = d, wl["name"]
    for t in LAY["towers"]:
        for q in foot:
            d = math.dist(q, (t["x"], t["y"])) - t["r"] * (1.42 if t["shape"] == "square" else 1.0)
            if d < worst:
                worst, what = d, f"tower {t['id']}"
    return worst, what


def plaza_clear(foot):
    k = LAY["keepout"][0]
    cx, cy, r = k["circle"]
    return min(math.dist(q, (cx, cy)) for q in foot) - r


def common(p, foot, front=None):
    """Checks shared by a building and a bare plot."""
    lo, hi, kinds = T.span(foot, 2.0)
    if p.get("levelled") or p["id"] in (4, 5, 6, 7, 10):
        check("ground", True, f"plot is levelled or built as a platform, floor {p['floor']:.2f}")
    else:
        check("ground slope", hi - lo <= 3.0, f"{hi - lo:.2f} studs across the footprint (limit 3)")
    if p["id"] not in (5, 7):
        w, what = wall_clearance(foot)
        check("clear of the city wall", w >= WALL_CLEAR, f"{w:.1f} studs from {what} (need {WALL_CLEAR:g})")
    if p["id"] not in (4, 10):
        c = plaza_clear(foot)
        check("clear of the plaza ring", c >= 0, f"{c:.1f} studs outside the plaza keep-out ring")
    if front is not None and p.get("front"):
        f = p["front"]
        ang = math.degrees(math.acos(max(-1.0, min(1.0, front[0] * f[0] + front[1] * f[1]))))
        check("door faces the street", ang <= 30, f"door direction is {ang:.0f} deg off the plot's front ({p.get('door_faces')}, "
                                                   f"{p.get('street')})")


def check_box(p, box, yaw_deg, door_yaw_deg):
    x0, y0, x1, y1, z0, z1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, d = abs(x1 - x0), abs(y1 - y0)
    yaw = math.radians(yaw_deg)
    foot = rect(cx, cy, w, d, yaw)
    if p.get("round"):
        # a round plot takes a round building: its footprint is the circle that fills the bounding box
        r = max(w, d) / 2
        foot = [(cx + r * math.cos(2 * math.pi * k / 64), cy + r * math.sin(2 * math.pi * k / 64)) for k in range(64)]
    pts = foot + edge_points(foot)
    bad = [q for q in pts if not inside(q, p)]
    check("footprint inside plot", not bad, f"{len(bad)} of {len(pts)} edge samples outside" if bad else
          f"{w:.1f} x {d:.1f} inside the {p.get('round') and 'round r' + str(p['round']) or str(p['w']) + ' x ' + str(p['d'])} plot")
    dy = math.radians(door_yaw_deg if door_yaw_deg is not None else yaw_deg)
    front = (math.sin(dy), -math.cos(dy))
    common(p, foot, front)
    floor = p["floor"]
    check("base on the plot floor", floor - 12.0 <= z0 <= floor + 0.5,
          f"base {z0:.2f}, plot floor {floor:.2f} (a base may sink into the floor up to 12 as footing, never float)")
    check("height under limit", z1 - floor <= p["max_height"], f"{z1 - floor:.1f} above the floor (limit {p['max_height']})")


SET_PROBE = r'''
import bpy, sys
path = sys.argv[sys.argv.index("--") + 1]
only = [k for k in sys.argv[sys.argv.index("--") + 2:] if k]
with bpy.data.libraries.load(path) as (src, dst):
    dst.objects = list(src.objects)
lo, hi = [1e9] * 3, [-1e9] * 3
for o in dst.objects:
    if o is None or o.type != "MESH" or (only and not any(o.name.startswith(k) for k in only)):
        continue
    for v in o.data.vertices:
        for i in range(3):
            lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
print("BOUNDS", *lo, *hi)
'''


def set_bounds(name, only=()):
    probe = os.path.join(OUT, "_fit_probe.py")
    open(probe, "w").write(SET_PROBE)
    blend = os.path.join(OUT, f"{name}_baked.blend")
    win = lambda p: subprocess.check_output(["wslpath", "-w", os.path.abspath(p)]).decode().strip()  # noqa: E731
    try:
        res = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", win(probe), "--", win(blend)] + list(only), capture_output=True, text=True,
                             timeout=300)
    finally:
        os.remove(probe)
    line = next(ln for ln in res.stdout.splitlines() if ln.startswith("BOUNDS"))
    v = [float(x) for x in line.split()[1:]]
    return v[:3], v[3:]


def check_plot_itself(p):
    foot = plot_shape(p)
    front = p.get("front")
    common(p, foot + edge_points(foot), front if front else None)
    if p["id"] in (4, 5, 6, 7, 10):
        return
    others = []
    for q in LAY["plots"]:
        if q["id"] == p["id"] or not q.get("corners") and not q.get("round"):
            continue
        g = min(math.dist(a, b) for a in edge_points(foot, 3.0) for b in edge_points(plot_shape(q), 3.0))
        if any(inside(a, q, 0.0) for a in foot) or any(inside(b, p, 0.0) for b in plot_shape(q)):
            g = -1.0
        others.append((g, q["id"]))
    g, qid = min(others)
    check("gap to the next plot", g >= 6.0, f"{g:.1f} studs to plot #{qid} (need 6)")
    worst, sname = 1e9, ""
    for s in LAY["streets"]:
        for a in edge_points(foot, 2.0):
            d = min(T.dist_seg(a, s["pts"][i], s["pts"][i + 1]) for i in range(0, len(s["pts"]) - 1)) - s["w"] / 2
            if d < worst:
                worst, sname = d, s["name"]
    check("off the street", worst >= 0.0, f"{worst:.1f} studs from the edge of {sname}")


def main():
    a = sys.argv[1:]
    if "--plot" not in a:
        print(__doc__)
        return 2
    pid = a[a.index("--plot") + 1]
    if pid == "all":
        for p in sorted(LAY["plots"], key=lambda q: q["id"]):
            print(f"plot #{p['id']} {p['name']}")
            check_plot_itself(p)
    else:
        p = PLOTS[int(pid)]
        print(f"plot #{p['id']} {p['name']}  (tier {p['tier']}, floor {p['floor']:.2f}, max height {p['max_height']})")
        yaw = float(a[a.index("--yaw") + 1]) if "--yaw" in a else 0.0
        door = float(a[a.index("--door-yaw") + 1]) if "--door-yaw" in a else None
        if "--box" in a:
            i = a.index("--box")
            check_box(p, [float(v) for v in a[i + 1:i + 7]], yaw, door)
        elif "--set" in a:
            name = a[a.index("--set") + 1]
            at = [float(v) for v in a[a.index("--at") + 1:a.index("--at") + 4]] if "--at" in a else [0.0, 0.0, 0.0]
            only = a[a.index("--objects") + 1].split(",") if "--objects" in a else []
            lo, hi = set_bounds(name, only)
            print(f"  set '{name}' bounds {[round(v, 2) for v in lo]} to {[round(v, 2) for v in hi]}, placed at {at}")
            box = [lo[0] + at[0], lo[1] + at[1], hi[0] + at[0], hi[1] + at[1], lo[2] + at[2], hi[2] + at[2]]
            check_box(p, box, yaw, door if door is not None else math.degrees(p["yaw"]))
        else:
            check_plot_itself(p)
    n_bad = RESULTS.count(False)
    print(f"RESULT: {'PASS' if not n_bad else 'FAIL'} ({len(RESULTS) - n_bad} passed, {n_bad} failed)")
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.exit(main())
