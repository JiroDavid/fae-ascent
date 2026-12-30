"""Keeps the left fist of a two handed weapon on the haft. The weapon stays where it was drawn; the body turns and leans in
under it until both shoulders can reach, and the change is spread over the frames around so that nothing jerks."""
from math import asin, cos, degrees, radians, sin

import body6 as B
import rigmath as R
from rigmath import CF, add, sub, mul, size

LOW, HIGH = B.REACH + B.SLIDE[0], B.REACH + B.SLIDE[1]


def off(joint, at):
    far = size(sub(at, joint))
    return max(0.0, far - HIGH + 0.05, LOW - 0.05 - far)


def moved(torso, turn, shift):
    return CF(add(torso.p, shift), R.ry(radians(turn)).turn(torso.x), R.ry(radians(turn)).turn(torso.y), R.ry(radians(turn)).turn(torso.z))


def cost(torso, fist, grip_at):
    left = off(torso.point((-1.5, B.SHOULDER, 0)), fist.point((0, 0, grip_at)))
    right = off(torso.point((1.5, B.SHOULDER, 0)), fist.p)
    return left * left + right * right * 1.5


def both_fists(d, floor=-1.1):
    d.baked = None
    poses = [d.sample(f, resolved=False) for f in range(d.length + 1)]
    best = []
    for pose in poses:
        torso = R.motion(pose["hips"])
        fist, ga = torso * pose["right"], pose["grip_at"]
        found = (0, 0, 0, 0, ga)
        if pose["grip"] > 0.95 and cost(torso, fist, ga) > 0.01:
            # walks downhill from the pose as drawn, turning costs little and leaving the spot a lot
            def total(v):
                turn, x, y, z, at = v
                return (cost(moved(torso, turn, (x, y, z)), fist, at) + (turn / 110) ** 2 + 0.12 * (x * x + z * z) + 0.2 * y * y
                        + 0.25 * (at - ga) ** 2 + (max(0, floor - torso.p[1] - y) * 2) ** 2)
            now = total(found)
            for step in (1.0, 0.5, 0.25, 0.12, 0.06, 0.03):
                better = True
                while better:
                    better = False
                    for i, size_ in enumerate((24, 0.6, 0.5, 0.6, 0.35)):
                        for way in (-1, 1):
                            v = list(found)
                            v[i] += way * size_ * step
                            if i == 4 and not (0.6 <= v[i] <= 1.3 if ga > 0 else ga - 0.4 <= v[i] <= ga + 1.0) or i == 0 and abs(v[i]) > 60:
                                continue
                            t = total(v)
                            if t < now - 1e-4:
                                found, now, better = tuple(v), t, True
        best.append((*found[:4], found[4] - ga))
    weights = (1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1)
    last = None
    for f, pose in enumerate(poses):
        # the first and the last frame stay the guard
        ends = min(1, f / 6, (d.length - f) / 6)
        near = [(best[min(d.length, max(0, f + i - 5))], w) for i, w in enumerate(weights)]
        turn, x, y, z, at = (sum(v[i] * w for v, w in near) / 36 * ends for i in range(5))
        torso = R.motion(pose["hips"])
        new = moved(torso, turn, (x, y, z))
        rx, ry, rz = (degrees(a) for a in R.to_euler(new))
        was = last if last is not None else pose["hips"][4]
        ry += 360 * round((was - ry) / 360)
        last = ry
        d.key(f, "linear", hips=(*new.p, rx, ry, rz), right=new.inv() * (torso * pose["right"]), grip_at=pose["grip_at"] + at)
    d.made = None
    return d


def rest_head(d, first, last, reach, rest=None, into=2, out=2):
    """A blunt head lies on the body with its middle `rest` studs from the chest on the side of the up of the hand, `reach`
    studs from the fist along the haft, which is how Finisher.lead looks for it in the game. A number or { frame: number }."""
    d.baked = None
    rest = d.pair.rest if rest is None else rest
    frames = range(max(0, first - into), min(d.length, last + out) + 1)
    poses = {f: d.sample(f, resolved=False) for f in frames}
    for f, pose in poses.items():
        weight = min(1.0, (f - first + into + 1) / (into + 1), (last + out + 1 - f) / (out + 1))
        torso = R.motion(pose["hips"])
        old = torso * pose["right"]
        long = value(reach, f)
        flat = R.unit((d.chest(f)[0] - old.p[0], 0, d.chest(f)[2] - old.p[2]))
        aim = flat
        for _ in range(6):
            n = R.unit(sub((0, 1, 0), mul(aim, aim[1])))
            head = add(d.chest(f), mul(n, value(rest, f)))
            # the haft comes from the height of the hip, wherever the arm happens to have the fist, and never steeply
            up = asin(max(-0.65, min(0.55, (head[1] - (pose["hips"][1] + 0.45)) / long)))
            aim = (flat[0] * cos(up), sin(up), flat[2] * cos(up))
        n = R.unit(sub((0, 1, 0), mul(aim, aim[1])))
        new = R.grasp(sub(head, mul(aim, long)), aim, mul(n, -1))
        cf = R.from_quat(R.slerp(old.quat(), new.quat(), weight), add(mul(old.p, 1 - weight), mul(new.p, weight)))
        # the body goes after the fist where the arm is too short, but never down through its own legs
        hips = pose["hips"]
        joint = torso.point((1.5, B.SHOULDER, 0))
        far = sub(cf.p, joint)
        short = size(far) - max(LOW + 0.05, min(HIGH - 0.05, size(far)))
        by = mul(R.unit(far), short * weight)
        by = (by[0], max(by[1], min(0.0, -1.25 - hips[1])), by[2])
        hips = (*add(hips[:3], by), *hips[3:])
        d.key(f, "linear", hips=hips, right=R.motion(hips).inv() * cf)
    d.made = None
    return d


def value(of, f):
    if not isinstance(of, dict):
        return of
    keys = sorted(of.items())
    if f <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if f <= b:
            return x + (y - x) * (f - a) / (b - a)
    return keys[-1][1]


def thin(d, step=3, keep=()):
    """Fewer keys for the body and the hand, so the nine clips stay inside what one script may hold. Every frame stays round
    the blows (keep), elsewhere every few, which also takes the shiver of the two solvers above out."""
    d.baked = None
    dense = {f for a, b in keep for f in range(a, b + 1)}
    frames = sorted({*range(0, d.length + 1, step), d.length, *(f for f in dense if 0 <= f <= d.length)})
    poses = {f: d.sample(f, resolved=False) for f in frames}
    for name in ("hips", "right", "grip_at"):
        d.tracks[name].clear()
        for f in frames:
            d.key(f, "linear", **{name: poses[f][name]})
    d.made = None
    return d
