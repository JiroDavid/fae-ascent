#!/usr/bin/env python3
"""The motion measuring tool, see docs/combat/MOTION_TOOL.md. Run from anywhere; it picks the right python itself.

    motion.py ref VIDEO START END --name N [--fps 60] [--who 0.5,0.55] [--roi w:h:x:y]
    motion.py ours CLIP --name N [--race umbral] [--part combo]
    motion.py overlay REF_NAME OURS_NAME --name N [--strike 1] [--ref-contact F] [--ours-contact F]
"""
import argparse
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PYTHONS = {"ref": "/mnt/e/tools/motion-py/bin/python3", "ours": "/mnt/e/tools/fae-py/bin/python3",
           "overlay": "/mnt/e/tools/fae-py/bin/python3"}


def seconds(text):
    """12.5 or 1:23 or 1:23.5"""
    total = 0.0
    for part in text.split(":"):
        total = total * 60 + float(part)
    return total


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)
    r = sub.add_parser("ref")
    r.add_argument("video")
    r.add_argument("start", type=seconds)
    r.add_argument("end", type=seconds)
    r.add_argument("--fps", type=int, default=60, choices=(30, 60))
    r.add_argument("--who", default="0.5,0.55", type=lambda t: tuple(float(v) for v in t.split(",")),
                   help="where the fighter is in the first frame and after a cut, as shares of the picture")
    r.add_argument("--roi", help="w:h:x:y in source pixels: look only in here")
    r.add_argument("--width", type=int, default=1920, help="frames are scaled down to at most this")
    r.add_argument("--margin", type=float, default=1.5, help="room round the fighter in the strip")
    r.add_argument("--plant", type=float, default=1.2, help="a foot slower than this (trunk lengths / s) is planted")
    o = sub.add_parser("ours")
    o.add_argument("clip")
    o.add_argument("--race")
    o.add_argument("--part", default="combo")
    o.add_argument("--view", default="game", choices=("game", "back", "side", "left", "front", "threeq", "top"))
    o.add_argument("--plant", type=float, default=1.2)
    for s in (r, o):
        s.add_argument("--tile", type=int, default=240)
        s.add_argument("--cols", type=int, default=10)
    v = sub.add_parser("overlay")
    v.add_argument("ref")
    v.add_argument("ours")
    v.add_argument("--strike", type=int, default=1)
    v.add_argument("--ref-contact", type=int)
    v.add_argument("--ours-contact", type=int)
    v.add_argument("--offsets", default="-24,-18,-12,-8,-4,-2,0,2,4,8,16,30")
    for s in (r, o, v):
        s.add_argument("--name", required=True)
    args = p.parse_args()

    want = PYTHONS[args.mode]
    if os.path.realpath(sys.prefix) != os.path.realpath(os.path.dirname(os.path.dirname(want))):
        sys.exit(subprocess.call([want, "-B", os.path.abspath(__file__), *sys.argv[1:]]))

    import common as C
    args.folder = os.path.join(C.OUT, args.name)
    os.makedirs(args.folder, exist_ok=True)
    if args.mode == "ref":
        if not os.path.isfile(args.video):
            sys.exit("no such film: " + args.video)
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of",
                                "csv=p=0", args.video], capture_output=True, text=True, check=True)
        args.source_width = int(probe.stdout.strip().split(",")[0])
        import ref
        ref.measure(args)
    elif args.mode == "ours":
        import ours
        ours.measure(args)
    else:
        import overlay
        overlay.measure(args)
        return
    data = C.load(args.folder)
    import json
    with open(os.path.join(args.folder, "motion.json")) as f:
        raw = json.load(f)
    print(args.folder)
    for i, ev in enumerate(data["events"], 1):
        print(f"strike {i}: " + "  ".join(f"{k} {ev[k]}" for k in ("windup", "strike", "peak", "contact", "freeze", "end"))
              + f"  freeze_frames {ev['freeze_frames']}  {ev['trust']}")
    if args.mode == "ref":
        print("picture change peaks:", raw["picture_peaks"])
        print("measured share:", data["measured_share"], "cuts:", data["cuts"], "repeated pictures:", data["repeated_picture_share"])
    else:
        print("marks:", data["marks"])


if __name__ == "__main__":
    main()
