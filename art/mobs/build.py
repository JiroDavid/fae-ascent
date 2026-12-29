"""python3 art/mobs/build.py oni [--fast] [--size 1024]     model, atlas, FBX, rig card and turnaround"""
import importlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"


# nice does not reach a Windows program, so Blender puts itself behind everything else
QUIET = "import ctypes;k=ctypes.windll.kernel32;k.GetCurrentProcess.restype=ctypes.c_void_p;k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()),0x4000);print('mob quiet',hex(k.GetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()))))"


def windows(path):
    return path[5].upper() + ":" + path[6:] if path.startswith("/mnt/") else path


def blender(script, args, keep=("mob ", "look ", "!!", "sheet ")):
    r = subprocess.run(["nice", "-n", "15", BLENDER, "--background", "--factory-startup", "--threads", "4", "--python-exit-code", "1", "--python-expr", QUIET, "--python", windows(script), "--", *args],
                       capture_output=True, text=True, errors="replace")
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith(keep)))
    if r.returncode:
        sys.exit(r.stdout[-2500:] + r.stderr[-2500:])


def inside(args):
    import bpy
    sys.path.insert(0, HERE)
    import look
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = args[0]
    mod = importlib.import_module(name)
    size = int(args[args.index("--size") + 1]) if "--size" in args else getattr(mod, "ATLAS", 1024)
    b = mod.body().build(size)
    b.paint(mod.paint)
    if hasattr(mod, "finish"):
        mod.finish(b)
    b.export()
    if hasattr(mod, "LITE"):
        b.lite(mod.LITE)
    os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
    b.save(os.path.join(HERE, "work", name + ".blend"))
    look.stage()
    tall = max(v.co.z for o in b.objects.values() for v in o.data.vertices)
    # a whip would make everything else tiny
    ys = [v.co.y for p, o in b.objects.items() if not p.startswith("Whip") for v in o.data.vertices]
    long = max(ys) - min(ys)
    look.turnaround(b, name, tall, wide=max(1, long * .80 / tall))
    if hasattr(b, "lites"):
        look.compare(b, name, tall)
    if "--fast" not in args:
        look.silhouette(list(b.objects.values()), name, tall)


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        blender(os.path.abspath(__file__), sys.argv[1:])
