"""stage.py for a rig that is scaled up in the game (stage draws design units): the player block is shrunk to match."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage

SCALE = 1.2

if __name__ == "__main__":
    plain = stage.block_player

    def block_player():
        man = plain()
        man.data.transform(__import__("mathutils").Matrix.Scale(1 / SCALE, 4))
        return man

    stage.block_player, stage.PLAYER = block_player, stage.PLAYER / SCALE
    if "--" in sys.argv:
        stage.inside(sys.argv[sys.argv.index("--") + 1:])
    else:
        import build
        build.blender(os.path.abspath(__file__), sys.argv[1:], keep=("mob ", "!!", "sheet "))
