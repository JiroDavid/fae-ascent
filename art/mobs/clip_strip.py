"""film.py for a creature of pbr.py: python3 art/mobs/clip_strip.py <kind> <clip> [<clip> ...] [film.py's options]
The strips go where film.py puts them."""
import importlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build  # noqa: E402
import film  # noqa: E402

if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        import animate

        def load(kind, only=None):
            card, skeleton, clips = importlib.import_module("clips_" + kind).build()
            return card, skeleton, {n: c for n, c in clips.items() if not only or n in only}

        animate.load = load
        film.inside(args)
    else:
        kind = sys.argv[1]
        work = os.path.join(HERE, "work", kind + ".blend")
        shutil.copyfile(os.path.join(HERE, "..", "out", "creatures", kind, kind + ".blend"), work)
        build.blender(os.path.abspath(__file__), sys.argv[1:])
