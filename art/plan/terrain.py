"""Pure-math copy of the island outline and pads, read straight from art/isle.py so the plan always matches the terrain."""
import ast
import math
import os

ISLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "isle.py")
WANT_FN = {"taper", "rim_pt", "main_pt", "inside", "blob", "ground", "samples"}
WANT_VAR = {"BX", "BY", "EXP", "WEST", "DISC_C", "DISC", "DISC_IN", "MAIN_C", "MAIN", "HARB_C", "HARB"}


class _Noise:
    @staticmethod
    def noise(v):
        return 0.0


def load():
    tree = ast.parse(open(ISLE, encoding="utf-8").read())
    keep = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in WANT_FN:
            keep.append(node)
        elif isinstance(node, ast.Assign):
            names = [t.id for t in node.targets if isinstance(t, ast.Name)]
            names += [e.id for t in node.targets if isinstance(t, ast.Tuple) for e in t.elts if isinstance(e, ast.Name)]
            if names and set(names) <= WANT_VAR | {"BUCKET", "CHANNELS"}:
                keep.append(node)
    env = {"math": math, "noise": _Noise, "Vector": lambda v: v}
    exec(compile(ast.Module(body=keep, type_ignores=[]), ISLE, "exec"), env)
    return env
