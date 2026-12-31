"""Curves, events, graphs and strips shared by the reference and the "ours" mode. numpy and Pillow only.

A series is one value per frame, NaN where nothing was measured. A gap stays a gap: nothing is filled across more
than two frames, and no curve is drawn over it.
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "art", "out", "work", "night31", "motion")
# event -> colour of its line and tile border
EVENTS = {"windup": (80, 150, 255), "strike": (255, 210, 40), "contact": (255, 60, 60), "freeze": (200, 90, 255),
          "end": (70, 220, 110)}
PANELS = (("hip_turn", "hip turn, deg from start (+ = to own left)"), ("shoulder_turn", "shoulder turn, deg from start"),
          ("wrist_speed", "faster wrist, trunk lengths / s"), ("hip_height", "hip above lower foot, trunk lengths"),
          ("travel_x", "hip travel to screen right, trunk lengths"), ("travel_depth", "hip travel away from camera: reference from apparent size (rough ratio), ours in trunk lengths"),
          ("confidence", "confidence 0..1"),
          ("picture_motion", "reference only: how much the picture changed inside the fighter's box (effects count)"))


def font(size):
    return ImageFont.load_default(size=size)


def smooth(v, r=1):
    """Mean over +-r frames of what is there. A NaN stays NaN."""
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if np.isfinite(v[i]):
            w = v[max(0, i - r):i + r + 1]
            out[i] = np.mean(w[np.isfinite(w)])
    return out


def unwrap(deg, limit=75.0, fps=60):
    """Angles without the 360 jumps, from zero at the start. A step no body makes in one frame is a swap of left and
    right by the estimator: those frames are taken out, not repaired."""
    out = np.array(deg, float)
    last, at, base = None, 0, 0.0
    for i, a in enumerate(out):
        if not np.isfinite(a):
            continue
        if last is not None:
            d = (a - last + 180) % 360 - 180
            if abs(d) > limit * min(i - at, 3) * 60 / fps:
                out[i] = np.nan
                if i - at < fps // 6:
                    continue
                a = out[i] = (a - base + 180) % 360 - 180 + base      # it has stayed there long enough: believe it, but the curve breaks here
                last, at = a, i
                out[i - 1] = np.nan
                continue
            a = last + d
            if i - at > fps // 6:       # after a long gap the turns made in it are unknown: take the reading nearest the start
                a = (out[i] - base + 180) % 360 - 180 + base
        else:
            base = a
        out[i] = a
        last, at = a, i
    first = out[np.isfinite(out)][:5]
    return out - (np.median(first) if len(first) else 0)


def speed(path, fps, step=2):
    """path: frames x n. Length of the change per second, central difference, NaN if either end is missing."""
    n = len(path)
    out = np.full(n, np.nan)
    for i in range(n):
        a, b = max(0, i - step), min(n - 1, i + step)
        if b > a and np.isfinite(path[[a, i, b]]).all():
            out[i] = np.linalg.norm(path[b] - path[a]) / (b - a) * fps
    return out


def faster(a, b):
    return np.where(np.isfinite(a) | np.isfinite(b), np.fmax(a, b), np.nan)


def strikes(v, fps, picture=None):
    """Proposed frames of every strike found in the wrist speed v. Proposals, to be checked on the strip."""
    s = smooth(v, 1)
    good = s[np.isfinite(s)]
    if not len(good) or good.max() <= 0:
        return []
    top = np.percentile(good, 98)
    n = len(s)
    peaks = []
    for i in np.argsort(-np.nan_to_num(s, nan=-1)):
        if not np.isfinite(s[i]) or s[i] < max(0.45 * top, 4.0):
            break
        if all(abs(i - p) > 0.45 * fps for p in peaks):
            peaks.append(int(i))

    def walk(i, step, limit, hold, stop):
        """The first frame from i on, going step, that begins `hold` frames under the limit."""
        run, first = 0, None
        while 0 <= i + step < n and i != stop:
            i += step
            if not np.isfinite(s[i]):
                return None
            if s[i] < limit:
                first = i if first is None else first
                run += 1
                if run >= hold:
                    return first
            else:
                run, first = 0, None
        return None

    out = []
    peaks.sort()
    for k, p in enumerate(peaks):
        lo = peaks[k - 1] if k else 0
        hi = peaks[k + 1] if k + 1 < len(peaks) else n - 1
        top_here = s[p]
        start = walk(p, -1, 0.3 * top_here, 1, lo)
        contact = walk(p, 1, 0.5 * top_here, 1, hi)
        windup = None
        if start is not None:
            # back over the hold at the top, then back over the pull itself to where it was still before
            i, low = start, 0.12 * top_here
            while i > lo and np.isfinite(s[i]) and s[i] < 0.3 * top_here and start - i < fps:
                i -= 1
            windup = walk(i, -1, low, max(3, fps // 12), lo)
            if windup is None and lo == 0 and np.isfinite(s[:i + 1]).all():
                windup = 0
        freeze, freeze_len = None, 0
        if contact is not None:
            look = range(contact, min(hi, contact + int(0.3 * fps)))
            still = [i for i in look if (np.isfinite(s[i]) and s[i] < 0.12 * top_here)
                     or (picture is not None and picture[i] < 0.12 * np.nanmax(picture))]
            if still:
                freeze = still[0]
                freeze_len = 1
                while freeze + freeze_len in still:
                    freeze_len += 1
                if freeze_len < max(2, fps // 20):
                    freeze, freeze_len = None, 0
        end = None
        if contact is not None:
            # he holds, then comes back: the recovery ends where that second movement stops
            i = freeze + freeze_len if freeze is not None else contact
            while i < hi and np.isfinite(s[i]) and s[i] < 0.15 * top_here:
                i += 1
            if i < hi and np.isfinite(s[i]):
                end = walk(i, 1, 0.12 * top_here, max(4, fps // 8), hi)
        near = s[max(0, p - fps // 6):p + fps // 6]
        out.append({"peak": p, "windup": windup, "strike": start, "contact": contact, "freeze": freeze,
                    "freeze_frames": freeze_len, "end": end, "peak_speed": round(float(top_here), 1),
                    "trust": "ok" if np.isfinite(near).mean() > 0.9 else "low: gaps around the peak"})
    return out


def picture_peaks(v, fps, most=8):
    """Frames where the picture changed most: a second opinion on where the blows are, from no pose at all."""
    s = smooth(v, 2)
    if not np.isfinite(s).any():
        return []
    peaks, floor = [], np.nanpercentile(s, 75)
    for i in np.argsort(-np.nan_to_num(s, nan=-1)):
        if len(peaks) >= most or not s[i] > floor:
            break
        if all(abs(i - p) > 0.4 * fps for p in peaks):
            peaks.append(int(i))
    return sorted(peaks)


def jsonable(v):
    return [None if not np.isfinite(x) else round(float(x), 3) for x in v]


def save(folder, meta, series, events, joints):
    os.makedirs(folder, exist_ok=True)
    data = dict(meta, events=events, series={k: jsonable(v) for k, v in series.items()},
                paths={k: [jsonable(p) for p in v] for k, v in joints.items()})
    with open(os.path.join(folder, "motion.json"), "w") as f:
        json.dump(data, f, separators=(",", ":"))


def load(folder):
    if not os.path.isdir(folder):
        folder = os.path.join(OUT, folder)
    with open(os.path.join(folder, "motion.json")) as f:
        d = json.load(f)
    d["series"] = {k: np.array([np.nan if x is None else x for x in v]) for k, v in d["series"].items()}
    d["paths"] = {k: np.array([[np.nan if x is None else x for x in p] for p in v]) for k, v in d["paths"].items()}
    d["folder"] = folder
    return d


def graph(path, tracks, title, seconds=True):
    """tracks: [(name, colour, data, zero_frame)]. The first is drawn thick. One panel per signal, then the wrist
    paths and the foot plants."""
    W, H, left = 1600, 170, 60
    times = [(np.arange(t[2]["frames"]) - t[3]) / t[2]["fps"] for t in tracks]
    t0, t1 = min(t[0] for t in times), max(t[-1] for t in times)
    page = Image.new("RGB", (W, 50 + H * len(PANELS) + 90 * len(tracks) + 520), (24, 24, 28))
    d = ImageDraw.Draw(page)
    d.text((10, 6), title, font=font(22), fill=(255, 255, 255))
    for i, (name, colour, _, _) in enumerate(tracks):
        d.text((900 + 340 * i, 10), name[:30], font=font(18), fill=colour)

    def x(t):
        return left + (t - t0) / max(t1 - t0, 1e-6) * (W - left - 20)

    def marks(top, bottom):
        if len(tracks) > 1:
            d.line((x(0), top, x(0), bottom), fill=(255, 255, 255))
        for _, _, data, zero in tracks[:1] if len(tracks) == 1 else []:
            for ev in data["events"]:
                for name, col in EVENTS.items():
                    if ev.get(name) is not None:
                        at = x((ev[name] - zero) / data["fps"])
                        d.line((at, top, at, bottom), fill=col, width=1)
        step = 0.25 if t1 - t0 < 4 else 1.0
        for k in np.arange(np.ceil(t0 / step) * step, t1 + 1e-9, step):
            d.line((x(k), bottom - 5, x(k), bottom), fill=(150, 150, 150))
            d.text((x(k) - 14, bottom - 18), f"{k:.2f}", font=font(11), fill=(120, 120, 120))

    top = 40
    for key, label in PANELS:
        values = [t[2]["series"].get(key) for t in tracks]
        finite = [v[np.isfinite(v)] for v in values if v is not None]
        finite = np.concatenate(finite) if finite else np.array([])
        lo, hi = (np.min(finite), np.max(finite)) if len(finite) else (0, 1)
        if key in ("wrist_speed", "confidence"):
            lo = 0
        if key == "confidence":
            hi = 1
        if hi - lo < 0.1:
            lo, hi = lo - 0.05, hi + 0.05
        y0, y1 = top + 22, top + H - 8
        d.rectangle((left, y0, W - 20, y1), outline=(70, 70, 76))
        d.text((left, top + 2), label, font=font(15), fill=(220, 220, 220))
        d.text((6, y0 - 6), f"{hi:.1f}", font=font(12), fill=(150, 150, 150))
        d.text((6, y1 - 12), f"{lo:.1f}", font=font(12), fill=(150, 150, 150))
        marks(y0, y1)
        for i, ((name, colour, data, zero), v) in enumerate(zip(tracks, values)):
            if v is None:
                continue
            run = []
            for f, val in enumerate(list(v) + [np.nan]):
                if np.isfinite(val):
                    run.append((x((f - zero) / data["fps"]), y1 - (val - lo) / (hi - lo) * (y1 - y0)))
                    continue
                if len(run) > 1:
                    d.line(run, fill=colour, width=3 if i == 0 else 2)
                elif run:
                    d.point(run[0], fill=colour)
                run = []
        top += H
    for name, colour, data, zero in tracks:
        d.text((left, top + 4), f"foot plants, {name} (bar = standing still; thin grey = not measured)", font=font(14), fill=colour)
        for row, key in enumerate(("right_foot_plant", "left_foot_plant")):
            y = top + 26 + 24 * row
            d.text((8, y), "right" if row == 0 else "left", font=font(12), fill=(180, 180, 180))
            v = data["series"][key]
            for f, val in enumerate(v):
                a, b = x((f - zero) / data["fps"]), x((f + 1 - zero) / data["fps"])
                if not np.isfinite(val):
                    d.line((a, y + 8, b, y + 8), fill=(80, 80, 84))
                elif val > 0.5:
                    d.rectangle((a, y, b, y + 16), fill=colour)
        marks(top + 24, top + 88)
        top += 90
    # the wrists seen from the viewer, relative to the hip
    for col, (key, label) in enumerate((("right_wrist", "right wrist path (trunk lengths from hip, screen view)"),
                                        ("left_wrist", "left wrist path"))):
        cx, cy, k = 400 + 800 * col, top + 290, 90
        d.text((cx - 350, top + 6), label + "   dot = contact, square = first frame", font=font(15), fill=(220, 220, 220))
        d.line((cx - 250, cy, cx + 250, cy), fill=(60, 60, 66))
        d.line((cx, cy - 220, cx, cy + 220), fill=(60, 60, 66))
        for i, (name, colour, data, zero) in enumerate(tracks):
            p = data["paths"][key]
            last = None
            for f, q in enumerate(p):
                if not np.isfinite(q).all():
                    last = None
                    continue
                at = (cx + q[0] * k, cy - q[1] * k)
                shade = 0.35 + 0.65 * f / max(1, len(p) - 1)
                if last:
                    d.line((last, at), fill=tuple(int(c * shade) for c in colour), width=3 if i == 0 else 2)
                last = at
            seen = [q for q in p if np.isfinite(q).all()]
            if seen:
                a = (cx + seen[0][0] * k, cy - seen[0][1] * k)
                d.rectangle((a[0] - 5, a[1] - 5, a[0] + 5, a[1] + 5), outline=colour, width=2)
            for ev in data["events"]:
                f = ev.get("contact")
                if f is not None and np.isfinite(p[f]).all():
                    a = (cx + p[f][0] * k, cy - p[f][1] * k)
                    d.ellipse((a[0] - 6, a[1] - 6, a[0] + 6, a[1] + 6), fill=EVENTS["contact"], outline=colour)
    page.save(path)


def strips(folder, prefix, tiles, fps, events, cols=10, per_page=60):
    """tiles: one Image per frame. Pages of numbered tiles, the event frames framed in their colour."""
    tags = {}
    for i, ev in enumerate(events):
        for name in EVENTS:
            if ev.get(name) is not None:
                tags.setdefault(ev[name], []).append(f"{name}{i + 1}")
    w, h = tiles[0].size
    paths = []
    for page_no, a in enumerate(range(0, len(tiles), per_page)):
        part = tiles[a:a + per_page]
        page = Image.new("RGB", (w * cols, h * ((len(part) + cols - 1) // cols)), (60, 60, 66))
        for k, tile in enumerate(part):
            f = a + k
            tile = tile.copy()
            d = ImageDraw.Draw(tile)
            label = " ".join([f"{f}"] + tags.get(f, []))
            d.rectangle((0, 0, d.textlength(label, font=font(16)) + 8, 20), fill=(0, 0, 0))
            d.text((4, 1), label, font=font(16), fill=(255, 255, 255))
            if f in tags:
                d.rectangle((0, 0, w - 1, h - 1), outline=EVENTS[tags[f][0].rstrip("0123456789")], width=5)
            page.paste(tile, (k % cols * w, k // cols * h))
        path = os.path.join(folder, f"{prefix}_{page_no + 1}.jpg")
        page.save(path, quality=87)
        paths.append(path)
    return paths
