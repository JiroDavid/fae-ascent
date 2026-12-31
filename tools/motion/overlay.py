"""Reference and ours in one picture, both set to zero at the contact of one strike."""
import os

from PIL import Image

import common as C


def contact(data, given, strike):
    if given is not None:
        return given
    mark = data.get("marks", {}).get(f"hit{strike}")
    if mark is not None:
        return mark
    if len(data["events"]) >= strike:
        ev = data["events"][strike - 1]
        return ev["contact"] if ev["contact"] is not None else ev["peak"]
    raise SystemExit(f"{data['folder']}: no contact found for strike {strike}, give it with --ref-contact / --ours-contact")


def tiles(data):
    """The tiles of a strip, cut back out of its pages."""
    pages = sorted((f for f in os.listdir(data["folder"]) if f.startswith("strip_")), key=lambda f: int(f[6:-4]))
    ims = [Image.open(os.path.join(data["folder"], f)).convert("RGB") for f in pages]
    cols = data.get("cols", 10)
    w = ims[0].width // cols
    out = []
    for im in ims:
        for y in range(0, im.height, w):
            for x in range(cols):
                if len(out) < data["frames"]:
                    out.append(im.crop((x * w, y, x * w + w, y + w)))
    return out


def measure(args):
    ref, ours = C.load(args.ref), C.load(args.ours)
    a, b = contact(ref, args.ref_contact, args.strike), contact(ours, args.ours_contact, args.strike)
    os.makedirs(args.folder, exist_ok=True)
    graph = os.path.join(args.folder, "overlay_graph.png")
    C.graph(graph, [("REF " + os.path.basename(ref["folder"]), (90, 190, 255), ref, a),
                    ("OURS " + os.path.basename(ours["folder"]), (255, 150, 70), ours, b)],
            f"time in s from contact (ref frame {a}, ours frame {b})")
    rows = [(tiles(ref), ref, a, "REF"), (tiles(ours), ours, b, "OURS")]
    offsets = [int(v) for v in args.offsets.split(",")]           # in 60ths of a second
    size = 220
    cols = 6
    bands = (len(offsets) + cols - 1) // cols
    page = Image.new("RGB", (size * cols, bands * (size * 2 + 8)), (255, 255, 255))
    from PIL import ImageDraw
    for r, (cells, data, zero, who) in enumerate(rows):
        for k, off in enumerate(offsets):
            f = zero + round(off * data["fps"] / 60)
            tile = cells[f].resize((size, size), Image.LANCZOS) if 0 <= f < len(cells) else Image.new("RGB", (size, size))
            d = ImageDraw.Draw(tile)
            label = f"{who} {off:+d}/60 (f{f})"
            d.rectangle((0, size - 22, d.textlength(label, font=C.font(15)) + 8, size), fill=(0, 0, 0))
            d.text((4, size - 20), label, font=C.font(15), fill=(255, 210, 60) if off == 0 else (255, 255, 255))
            page.paste(tile, (k % cols * size, k // cols * (size * 2 + 8) + r * size))
    strip = os.path.join(args.folder, "overlay_strip.jpg")
    page.save(strip, quality=90)
    print(graph)
    print(strip)
