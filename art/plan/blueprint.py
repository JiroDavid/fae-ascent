"""Top-down blueprint of the foundation layer, drawn to scale from foundation_layout.json on the baked island.
python3 blueprint.py [out.png] [x0 x1 y0 y1 scale]   -> art/plan/blueprint.png. Map north (up) is Blender -Y."""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fterrain as T  # noqa: E402

LAY = json.load(open(os.path.join(HERE, "foundation_layout.json")))
FONT = "/usr/share/fonts/truetype/dejavu/"
TIER = {1: (214, 48, 48), 2: (240, 140, 20), 3: (40, 110, 220)}


def font(size, bold=False, serif=False):
    return ImageFont.truetype(FONT + ("DejaVuSerif" if serif else "DejaVuSans") + ("-Bold" if bold else "") + ".ttf", size)


def legend_rows():
    rows = ["PLOTS  (#  name, tier, footprint w x d, floor height, door side)"]
    for p in sorted(LAY["plots"], key=lambda q: q["id"]):
        if p.get("round"):
            size = f"round r{p['round']:g}"
        else:
            size = f"{p['w']:g} x {p['d']:g}"
        lev = " levelled" if p.get("levelled") else ""
        rows.append(f"#{p['id']:<3}{p['name'][:24]:<25} T{p['tier']}  {size:<10} floor {p['floor']:.1f}{lev}  door {p.get('door_faces', '-')}")
    rows.append("")
    rows.append("KEY DIMENSIONS (studs)")
    g = LAY["gates"]
    for gt in g:
        rows.append(f"{gt['name']}: opening {gt['width']:g} wide x {gt['crown']:g} high, floor {gt['floor']:.1f}")
    br = LAY["bridge"]
    rows.append(f"North Bridge: deck {br['w']:g} wide ({br['clear']:g} clear), deck height {br['z']:.1f}, {abs(br['y1'] - br['y0']):.0f} long")
    rows.append(f"  far end for the viaduct: Blender ({br['x']:g}, {br['y1']:g}, {br['z']:.1f}), heading north")
    rows.append("City wall: 10 thick, walk 18 above inside ground, 7.3 clear walk, parapet 4")
    rows.append("Castle curtain: 8 thick, walk 12 above castle ground")
    rows.append("Towers about every 190 along the wall, round r10, square 18 wide, big r14")
    for w in LAY["walks"]:
        if w["name"] in ("Castle Stair", "Harbour Steps", "Harbour Steps Lower", "Plaza East Steps", "Lighthouse Stair"):
            rows.append(f"{w['name']}: {w['w']:g} wide, rise {w['info'].get('rise', 0):.2f} per step")
    for s in LAY["streets"]:
        if s["name"] in ("Main Street", "Harbour Road", "Forge Lane", "Garden Lane"):
            rows.append(f"{s['name']}: {s['w']:g} wide, surface {s['off']:g} above ground, kerbs 1.3")
    rows.append("Docks: quay 60 x 40 at deck 4, piers 12 wide, posts every 10")
    rows.append("Markings: outline 1.4 wide, 0.4 high, no collision")
    rows.append("Magenta dashes: keep buildings outside (plaza ring, wall clearance)")
    return rows


def draw(path, X0=-1260, X1=1820, Y0=-640, Y1=560, S=0.85, legend=True):
    MW, MH = int((X1 - X0) * S), int((Y1 - Y0) * S)
    top, pad = 120, 30
    legend_h = 640 if legend else 0
    W, H = MW + 2 * pad, MH + top + pad + legend_h
    im = Image.new("RGB", (W, H), (244, 240, 230))

    def P(x, y):
        return (pad + (x - X0) * S, top + (y - Y0) * S)

    # terrain shaded by height, rock darker
    tw, th = MW // 2 + 1, MH // 2 + 1
    ter = Image.new("RGB", (tw, th))
    px = ter.load()
    for j in range(th):
        for i in range(tw):
            x, y = X0 + i * 2 / S, Y0 + j * 2 / S
            k = T.kind(x, y)
            z = T.h(x, y)
            if k == 0:
                px[i, j] = (62, 104, 140) if (i + j) % 23 else (70, 114, 150)
                continue
            f = 0.62 + 0.38 * max(0.0, min(1.0, (z - 60) / 180))
            base = {1: (236, 230, 214), 2: (196, 190, 174), 3: (150, 142, 128), 4: (90, 90, 90)}[k]
            if k == 1 and int(z // 4) % 2:
                f *= 0.985
            px[i, j] = tuple(int(c * f) for c in base)
    ter = ter.resize((MW, MH), Image.BILINEAR)
    im.paste(ter, (pad, top))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(-1200, 1801, 100):
        d.line([P(x, Y0), P(x, Y1)], fill=(255, 255, 255, 40))
    for y in range(-600, 551, 100):
        d.line([P(X0, y), P(X1, y)], fill=(255, 255, 255, 40))
    for x in range(-1200, 1801, 200):
        d.text(P(x + 3, Y0 + 3), str(x), font=font(13), fill=(255, 255, 255))
    for y in range(-600, 551, 200):
        d.text(P(X0 + 3, y + 3), str(y), font=font(13), fill=(255, 255, 255))

    def poly(pts, fill=None, outline=None, width=1):
        q = [P(*p) for p in pts]
        if fill:
            d.polygon(q, fill=fill)
        if outline:
            d.line(q + [q[0]], fill=outline, width=width)

    def band(pts, w, fill):
        d.line([P(*p) for p in pts], fill=fill, width=max(1, int(w * S)), joint="curve")

    # floors: terraces, squares and gardens, streets, stairs
    for t in LAY["terraces"]:
        if "circle" in t:
            q = P(t["circle"][0], t["circle"][1])
            r = t["circle"][2] * S
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(222, 206, 176, 255), outline=(120, 100, 80, 255), width=2)
        else:
            poly(t["poly"], (222, 206, 176, 255), (120, 100, 80, 255), 2)
    for a in LAY["areas"]:
        col = (150, 190, 110, 255) if a["kind"] == "garden" else (226, 210, 178, 255)
        poly(a["poly"], col, (60, 150, 60, 255) if a["kind"] == "garden" else (40, 160, 60, 255), 2)
    for s in LAY["streets"]:
        band(s["pts"], s["w"] + 2.4, (120, 96, 70, 255))
        band(s["pts"], s["w"], (184, 150, 112, 255))
        d.line([P(*p) for p in s["pts"]], fill=(255, 255, 255, 200), width=1)
    for wk in LAY["walks"]:
        a, b, w = wk["a"], wk["b"], wk["w"]
        Ln = math.dist(a, b)
        tx, ty = (b[0] - a[0]) / Ln, (b[1] - a[1]) / Ln
        nx, ny = -ty, tx
        for s0, s1, z in wk["treads"]:
            pa = (a[0] + tx * s0, a[1] + ty * s0)
            pb = (a[0] + tx * s1, a[1] + ty * s1)
            q = [(pa[0] + nx * w / 2, pa[1] + ny * w / 2), (pb[0] + nx * w / 2, pb[1] + ny * w / 2),
                 (pb[0] - nx * w / 2, pb[1] - ny * w / 2), (pa[0] - nx * w / 2, pa[1] - ny * w / 2)]
            poly(q, (214, 196, 160, 255), (110, 90, 70, 255), 1)
    br = LAY.get("bridge")
    if br:
        poly(br["poly"], (200, 186, 160, 255), (60, 50, 40, 255), 2)
    for dk in LAY["docks"]:
        poly(dk["poly"], (150, 110, 70, 255), (70, 50, 30, 255), 2)
    # walls and towers
    for w in LAY["walls"] + LAY["links"]:
        band(w["pts"], w["T"], (70, 64, 58, 255))
    for t in LAY["towers"]:
        q = P(t["x"], t["y"])
        r = t["r"] * S
        if t["shape"] == "round":
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(60, 54, 48), outline=(245, 240, 228), width=2)
        else:
            d.rectangle([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(60, 54, 48), outline=(245, 240, 228), width=2)
    for g in LAY["gates"]:
        c, s = math.cos(g["yaw"]), math.sin(g["yaw"])
        hw, hd = g["block_w"] / 2, g["depth"] / 2
        poly([(g["x"] + c * x - s * y, g["y"] + s * x + c * y) for x, y in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))], (60, 54, 48, 255))
        pw = g["width"] / 2
        poly([(g["x"] + c * x - s * y, g["y"] + s * x + c * y) for x, y in ((-pw, -hd - 1), (pw, -hd - 1), (pw, hd + 1), (-pw, hd + 1))], (190, 160, 120, 255))
        for sx in (-1, 1):
            x, y = sx * g["tower_dx"], 0
            q = P(g["x"] + c * x - s * y, g["y"] + s * x + c * y)
            r = (g.get("tower_r") or g.get("tower_side", 16) / 2) * S
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(60, 54, 48), outline=(245, 240, 228), width=2)
    # keep-out zones and plots
    for k in LAY["keepout"]:
        poly(k["poly"], None, (200, 40, 160, 255), 2)
    for lp in LAY["lamps"]:
        q = P(lp[0], lp[1])
        d.rectangle([q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2], fill=(250, 200, 60))
    for p in LAY["plots"]:
        col = TIER[p["tier"]]
        if p.get("round"):
            q = P(*p["centre"])
            r = p["round"] * S
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], outline=col + (255,), width=3)
        else:
            poly(p["corners"], col + (70,), col + (255,), 3)
            a, b = p["corners"][0], p["corners"][1]
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            fx, fy = p["front"]
            tip = (m[0] + fx * 9, m[1] + fy * 9)
            d.line([P(*m), P(*tip)], fill=col + (255,), width=3)
        q = P(*p["centre"])
        txt = str(p["id"])
        f = font(16, True)
        d.text(q, txt, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=col)
    d.text((pad, 16), "CITY OF ASTER - FOUNDATION BLUEPRINT", font=font(40, True, True), fill=(34, 30, 28))
    d.text((pad, 66), "Top-down to scale. Up is plan north (Blender -Y, Roblox -Z). Grid 100 studs. Plot colours: red tier 1, orange tier 2, "
           "blue tier 3. The short tick on each plot marks its front door side.", font=font(17), fill=(70, 62, 56))
    if legend:
        y = top + MH + pad + 10
        rows = legend_rows()
        col_w = (W - 2 * pad) // 3
        for k, line in enumerate(rows):
            d.text((pad + (k // 30) * col_w, y + (k % 30) * 20), line, font=font(15), fill=(40, 36, 32))
    im.save(path)
    print("wrote", path, im.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    out = a[0] if a else os.path.join(HERE, "blueprint.png")
    if len(a) >= 6:
        draw(out, *[float(v) for v in a[1:5]], float(a[5]), legend=False)
    else:
        draw(out)
