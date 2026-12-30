"""A two bone limb aimed with a pole rolls half a turn about its own length in one frame when a bone passes the pole.
The bones and the end of the limb are where they should be, only the roll jumps: take the jump out of the roll."""
import math

import skeleton as S

R = S.R
LIMBS = tuple((side + a, side + b, side + c) for side in ("Right", "Left") for a, b, c in (("Shoulder", "Elbow", "Wrist"), ("Hip", "Knee", "Ankle")))
FOUR = tuple(tuple(end + side + part for part in ("Upper", "Lower", "Foot")) for end in ("Front", "Back") for side in ("Left", "Right"))


def _twist(q, axis):
    """Degrees of the turn q that go round the axis."""
    if q[3] < 0:
        q = tuple(-v for v in q)
    return math.degrees(2 * math.atan2(sum(a * b for a, b in zip(q[:3], axis)), q[3]))


def _wrap(a):
    return (a + 180) % 360 - 180


def untwist(skeleton, frames, loop=False, limbs=LIMBS, limit=25.0, home=5.0):
    """frames: joint -> CF for every frame, changed in place. A roll that changes faster than `limit` degrees a frame
    is held back, and what is held back runs out at `home` degrees a frame."""
    joints = {n: (p, c) for n, p, c, _ in skeleton.joints}
    limbs = [limb for limb in limbs if all(j in joints for j in limb)]
    posed = [skeleton.pose(t) for t in frames]
    for upper, lower, end in limbs:
        above, first, second, last = joints[upper][0], joints[upper][1], joints[lower][1], joints[end][1]
        solved = [[parts[first].rot() for parts in posed], [parts[second].rot() for parts in posed]]
        rolls = [[0.0] * len(frames), [0.0] * len(frames)]
        axes = [R.unit(R.sub(skeleton.pivot[b], skeleton.pivot[a])) for a, b in ((upper, lower), (lower, end))]
        for which in (0, 1):
            axis = axes[which]
            was, off = None, 0.0
            order = list(range(len(frames)))
            # a loop whose last frame repeats its first is walked round until its end meets its start
            closed = loop and abs(sum(x * y for x, y in zip(solved[which][0].quat(), solved[which][-1].quat()))) > .999
            if closed:
                order = order[:-1] * 4
            elif loop:
                order = order * 4
            for i in order:
                got = solved[which][i]
                off = off - max(-home, min(home, off))
                if was is not None:
                    step = _twist((was.inv() * (got * S.about(axis, math.radians(off)))).quat(), axis)
                    off = _wrap(off + max(-limit, min(limit, step)) - step)
                was = got * S.about(axis, math.radians(off))
                rolls[which][i] = off
            if closed:
                rolls[which][-1] = rolls[which][0]
        for i, turns in enumerate(frames):
            off = rolls[0][i], rolls[1][i]
            if not any(abs(x) > .01 for x in off):
                continue
            w1, w2 = (solved[k][i] * S.about(axes[k], math.radians(off[k])) for k in (0, 1))
            turns[upper] = posed[i][above].rot().inv() * w1
            turns[lower] = w1.inv() * w2
            turns[end] = w2.inv() * posed[i][last].rot()
    return frames
