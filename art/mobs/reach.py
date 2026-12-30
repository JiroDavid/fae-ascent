"""The reach gate for humanoid attacks: on a hit frame and the frames after it the sword arm is out. Any rig can use it:
hand in a function that gives (shoulder, elbow, wrist) for a frame."""
import math

NEED = .97      # |wrist - shoulder| / (upper arm + lower arm)
HOLD = 6        # frames after the hit that must keep it, at 60


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _size(a):
    return math.sqrt(sum(v * v for v in a))


def extension(shoulder, elbow, wrist):
    return _size(_sub(wrist, shoulder)) / (_size(_sub(elbow, shoulder)) + _size(_sub(wrist, elbow)))


def stretched(shoulder, wrist, length, full, most=.996):
    """Where the wrist goes to when a key asks for a straight arm: out along the line it already has. full: 0 to 1."""
    line = _sub(wrist, shoulder)
    far = _size(line)
    if far < 1e-5 or full <= 0:
        return wrist
    k = (far + (length * most - far) * min(full, 1)) / far
    return (shoulder[0] + line[0] * k, shoulder[1] + line[1] * k, shoulder[2] + line[2] * k)


def rig_arm(rg, turns, side="Right"):
    """For a rig with parts(turns) and pivot (pose_biped.Biped and whatever looks like it)."""
    parts = rg.parts(turns)
    return (parts["UpperTorso"].point(rg.pivot[side + "Shoulder"]), parts[side + "UpperArm"].point(rg.pivot[side + "Elbow"]),
            parts[side + "LowerArm"].point(rg.pivot[side + "Wrist"]))


def check(arm_at, hits, last, hold=HOLD):
    """hits: {mark: frame}. Returns {mark: (on the hit, least from the hit to hold frames after)}."""
    out = {}
    for name, at in sorted(hits.items()):
        row = [extension(*arm_at(f)) for f in range(at, min(at + hold, last) + 1)]
        out[name] = (row[0], min(row))
    return out


def failures(found, need=NEED):
    return [f"{name} arm {on * 100:.0f}% on the hit, {least * 100:.0f}% after" for name, (on, least) in found.items() if least < need]
