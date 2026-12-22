#!/usr/bin/env python3
"""Compare perf spot captures against the reference set.

Usage:
  python3 tools/perf_diff.py BEFORE.jpg AFTER.jpg
  python3 tools/perf_diff.py --dir art/out/perf/before art/out/perf/after

Prints, at full resolution, the mean absolute pixel difference (0-255, averaged over RGB) and
the percent of pixels whose largest channel difference exceeds 12/255. Terrain grass sways and
JPEG blocks shimmer, so two unchanged captures of the same spot already differ by about 2.6
percent at full resolution (noise floor, docs/PERF.md). The PASS test therefore uses the gated
metric: both images box-downscaled by 4 (--scale) and a pixel counts when its largest channel
difference exceeds 24/255 (--delta). Unchanged pairs measure about 0.6 percent on that metric;
a pair passes when it is under --threshold (default 1.5).
"""
import argparse
import os
import sys

from PIL import Image, ImageChops

PIXEL_DELTA = 12


def _peak_over(a: Image.Image, b: Image.Image, delta: int) -> tuple[float, float]:
    diff = ImageChops.difference(a, b)
    total = a.size[0] * a.size[1]
    hist = diff.histogram()
    mean = sum(i * hist[c * 256 + i] for c in range(3) for i in range(256)) / (total * 3)
    r, g, bl = diff.split()
    peak = ImageChops.lighter(ImageChops.lighter(r, g), bl)
    over = sum(peak.histogram()[delta + 1:])
    return mean, 100.0 * over / total


def compare(before_path: str, after_path: str, scale: int = 4, delta: int = 24) -> tuple[float, float, float, tuple[int, int]]:
    a = Image.open(before_path).convert("RGB")
    b = Image.open(after_path).convert("RGB")
    if a.size != b.size:
        b = b.resize(a.size, Image.BILINEAR)
    mean, raw_pct = _peak_over(a, b, PIXEL_DELTA)
    small = (max(1, a.size[0] // scale), max(1, a.size[1] // scale))
    _, gated_pct = _peak_over(a.resize(small, Image.BOX), b.resize(small, Image.BOX), delta)
    return mean, raw_pct, gated_pct, a.size


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--dir", action="store_true", help="compare every matching file name in two folders")
    ap.add_argument("--threshold", type=float, default=1.5, help="max gated percent (see --scale/--delta)")
    ap.add_argument("--scale", type=int, default=4, help="box downscale factor for the gated metric")
    ap.add_argument("--delta", type=int, default=24, help="per-pixel channel delta for the gated metric")
    args = ap.parse_args()

    pairs = []
    if args.dir:
        for name in sorted(os.listdir(args.before)):
            if name.lower().endswith((".jpg", ".jpeg", ".png")):
                other = os.path.join(args.after, name)
                if os.path.exists(other):
                    pairs.append((name, os.path.join(args.before, name), other))
                else:
                    print(f"{name}: MISSING in {args.after}")
    else:
        pairs.append((os.path.basename(args.after), args.before, args.after))

    failed = 0
    for name, b, a in pairs:
        mean, raw_pct, gated, size = compare(b, a, args.scale, args.delta)
        ok = gated < args.threshold
        failed += 0 if ok else 1
        print(
            f"{name}: mean_abs={mean:.2f} full_res_differing>{PIXEL_DELTA}={raw_pct:.2f}% "
            f"gated(1/{args.scale},>{args.delta})={gated:.2f}% size={size[0]}x{size[1]} {'PASS' if ok else 'FAIL'}"
        )
    if len(pairs) > 1:
        print(f"{len(pairs) - failed}/{len(pairs)} pass (threshold {args.threshold}%)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
