"""python3 art/arenas/build.py court gate walls floor growth [--size 1024] [--look]     kit pieces, colour maps, cards
python3 art/arenas/build.py court --shots       pictures of the whole arena on its ground, with its boss"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mobs"))


def inside(args):
    import bpy
    sys.path.insert(0, HERE)
    import plot
    place = importlib.import_module(args[0])
    if "--shots" in args:
        import shots
        return shots.arena(args[0], place)
    for name in [a for a in args[1:] if a in place.PLOTS]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        size = int(args[args.index("--size") + 1]) if "--size" in args else getattr(place, "MAP", {}).get(name, 1024)
        b = place.PLOTS[name]().build(size)
        mossy = getattr(place, "MOSSY", {}).get(name, .5)
        b.paint(lambda c: plot.colours(c, place.ground, mossy) if b.mats != ["glow"] else c.P * 0)
        b.export()
        b.save(os.path.join(HERE, "work", b.name + ".blend"))


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import runpy
        blender = runpy.run_path(os.path.join(HERE, "..", "mobs", "build.py"))["blender"]
        os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
        blender(os.path.abspath(__file__), sys.argv[1:])
