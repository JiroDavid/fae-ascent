"""Clips for creatures on two legs, written like the player's (docs/combat/AUTHORING.md) on their own proportions.

    m = Biped(joints, weapon=(front, back), stance={...})
    c = m.clip("attack_swing", 96); c.guard(0); c.key(...); c.hit(43, ...)
Two things the player's clips do not have: c.extra("Jaw", frame, (pitch, yaw, roll)) for joints of its own, and
m.made(name, length, function) for loops, where the function gives the channels of a frame."""
import importlib.util
import json
import os
import sys

import skeleton as S

COMBAT = os.path.join(S.HERE, "..", "combat")


def _fresh(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(COMBAT, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    return spec, mod


LOOPS = ("idle", "walk", "run", "downed", "pinned")


def about(axis, degrees):
    from math import cos, radians, sin
    a, h = radians(degrees), None
    x, y, z = axis
    c, s, t = cos(a), sin(a), 1 - cos(a)
    return S.CF((0, 0, 0), (t * x * x + c, t * x * y + s * z, t * x * z - s * y), (t * x * y - s * z, t * y * y + c, t * y * z + s * x),
                (t * x * z + s * y, t * y * z - s * x, t * z * z + c))


class Biped:
    def __init__(self, joints, weapon=None, stance=None, sizes=None, extras=(), kind=None, ball=0.4):
        """joints: (name, parent, child, pivot) in Blender space with the hips turning at 2.0 and the floor at 0."""
        # rigmath and clip keep their proportions in the module, so every creature gets its own copy of both
        spec, self.R = _fresh("rigmath")
        spec.loader.exec_module(self.R)
        spec, self.C = _fresh("clip")
        before = sys.modules.get("rigmath")
        sys.modules["rigmath"] = self.R
        spec.loader.exec_module(self.C)
        sys.modules["rigmath"] = before
        R, C = self.R, self.C
        self.skeleton = S.Skeleton(joints)
        p = {n: (v[0], v[1] - 3, v[2]) for n, v in self.skeleton.pivot.items()}
        middle = {"HumanoidRootPart": (0, 0, 0), "LowerTorso": (0, -0.8, 0), "UpperTorso": (0, 0.4, 0),
                  "Head": R.add(p["Neck"], (0, 0.6, 0))}
        half = lambda a, b: R.mul(R.add(p[a], p[b]), 0.5)
        for side in ("Right", "Left"):
            middle.update({side + "UpperArm": half(side + "Shoulder", side + "Elbow"), side + "LowerArm": half(side + "Elbow", side + "Wrist"),
                           side + "Hand": R.add(p[side + "Wrist"], (0, -0.32, 0)), side + "UpperLeg": half(side + "Hip", side + "Knee"),
                           side + "LowerLeg": half(side + "Knee", side + "Ankle"), side + "Foot": R.add(p[side + "Ankle"], (0, -0.10194, 0))})
        for name, (up, low, _, _) in list(R.JOINTS.items()):
            R.JOINTS[name] = (up, low, R.sub(p[name], middle[up]), R.sub(p[name], middle[low]))
        R.WEAPON_AT = (0, 0, 0)
        if sizes:
            R.SIZES.update(sizes)
        self.weapon, self.extras = weapon, extras
        with open(os.path.join(S.HERE, "work", kind + ".points.json")) as f:
            points = json.load(f)
        skeleton = self.skeleton

        def sole(spec, ride):
            """The player's, with the ball of the foot where this creature has it."""
            if isinstance(spec, R.CF):
                return spec
            lift = max(spec[2], 0)
            at = R.move(spec[0], R.FLOOR + lift, spec[1]) * R.ry(R.radians(spec[3])) * R.rx(-R.radians(min(lift * 45, 55)))
            at = R.move(0, 0.10 * R.sin(R.radians(min(lift * 45, 55) + abs(spec[4]))), 0) * at
            if spec[4]:
                at = at * R.move(0, 0, -ball) * R.rx(-R.radians(spec[4])) * R.move(0, 0, ball)
            return R.blend(at, ride[1] * at, ride[0]) if ride[0] > 0 else at
        R.sole = sole

        def low(frame, *names):
            parts = skeleton.pose(frame)
            return min(parts[n].point(q)[1] for n in names for q in points[n])

        def soft(line, loop, wide=3, times=2):
            """Never less than it was, and without corners."""
            n = len(line)
            at = (lambda i: line[i % (n - 1)]) if loop else (lambda i: line[min(max(i, 0), n - 1)])
            line = [max(at(i + d) for d in range(-wide, wide + 1)) for i in range(n)]
            for _ in range(times):
                old = line
                get = (lambda i: old[i % (n - 1)]) if loop else (lambda i: old[min(max(i, 0), n - 1)])
                line = [sum(get(i + d) for d in range(-wide, wide + 1)) / (2 * wide + 1) for i in range(n)]
            return line

        def turned(frame, joint, by):
            """The joint turned further by a rotation given in the world."""
            up, down = next((p, c) for n, p, c, _ in skeleton.joints if n == joint)
            over = skeleton.pose(frame)[up].rot()
            out = dict(frame)
            out[joint] = (over.inv() * by * over * frame[joint].rot()).at(frame[joint].p)
            return out

        def rest_on_floor(clip, frames):
            """A weapon that would go through the ground lies on it: the wrist gives way as far as it has to."""
            if not weapon:
                return
            need, ways = [], []
            for f in frames:
                at = skeleton.pose(f)["Club"]
                way = R.mul(at.z, -1)
                axis = R.unit(R.cross(way, (0, 1, 0))) if abs(way[1]) < 0.999 else (1, 0, 0)
                ways.append(axis)
                a = 0
                if low(f, "Club") < 0:
                    lo, hi = 0, 90
                    for _ in range(9):
                        a = (lo + hi) / 2
                        if low(turned(f, "RightWrist", about(axis, a)), "Club") < 0:
                            lo = a
                        else:
                            hi = a
                    a = hi
                need.append(a)
            clip.gave = max(need)
            need = soft(need, clip.name in LOOPS, 2, 1)
            for i, f in enumerate(frames):
                if need[i] > 0.1:
                    f["RightWrist"] = turned(f, "RightWrist", about(ways[i], need[i]))["RightWrist"]

        def lie_on_floor(clip, frames):
            """Clips that end on the ground: the body is lifted out of it, arms left to themselves."""
            body = [p for p in points if p not in ("Jaw", "Club", "Flap")]
            need = soft([max(0, -low(f, *body) - 0.06) for f in frames], clip.name in LOOPS, 1, 1)
            for i, f in enumerate(frames):
                f["Root"] = f["Root"].at(R.add(f["Root"].p, (0, need[i], 0)))
        if weapon:
            front, back = weapon
            C.WEAPONS["HW_mob_fae"] = {"at": [0, 0, (back - front) / 2], "size": [0.9, 0.9, front + back]}
        else:
            C.WEAPONS["HW_mob_fae"] = {"at": [0, 0, -0.3], "size": [0.1, 0.1, 0.8]}
        C.GUARDS["mob"] = stance
        self.stance = stance
        self.made_ = {}

        class Clip(C.Clip):
            def __init__(clip, name, length):
                super().__init__(name, "mob", length)
                clip.loose, clip.fn, clip.heels, clip.lies = {}, None, False, False

            def extra(clip, joint, frame, turn, ease="inout"):
                clip.loose.setdefault(joint, []).append((frame, tuple(turn), ease, True, "chest"))
                clip.loose[joint].sort(key=lambda k: k[0])
                return clip

            def sample(clip, frame, resolved=True):
                if not clip.fn:
                    return super().sample(frame, resolved)
                pose = {**{n: C.REST[n] for n in C.REST}, **C.guard("mob"), **clip.fn(frame)}
                upper = R.torso(pose["hips"], pose["chest"])[1]
                whole = R.motion(pose["hips"])
                for n in C.HANDS:
                    v = pose[n]
                    if isinstance(v, R.CF):
                        continue
                    side = "Right" if n == "right" else "Left"
                    space = v[-1] if isinstance(v[-1], str) else "root"
                    chest = upper if space == "root" else R.torso(C.REST["hips"], C.REST["chest"])[1]
                    push = v[2] if len(v) > 2 and not isinstance(v[2], str) else R.sub(v[0], chest.point(R.c0(side + "Shoulder")))
                    cf = R.grasp(v[0], v[1], push)
                    pose[n] = cf if space == "root" else whole * cf if space == "hips" else upper * chest.inv() * cf
                for n in C.FEET:
                    pose[n] = C._foot(pose[n])
                for n in ("gaze", "grip", "grip_at", "ride"):
                    pose[n] = pose[n][0] if isinstance(pose[n], (tuple, list)) else pose[n]
                pose["holder"] = clip.holder
                return pose

            def frames(clip):
                frames, clip.miss = clip.solve()
                poses = [clip.sample(f) for f in range(clip.length + 1)]
                for joint, keys in clip.loose.items():
                    for f in range(clip.length + 1):
                        frames[f][joint] = R.euler(C._sample(keys, f))
                if clip.lies:
                    lie_on_floor(clip, frames)
                rest_on_floor(clip, frames)
                if "Flap" in extras and "Flap" not in clip.loose:
                    hang(clip, frames, poses)
                if clip.name in LOOPS:
                    frames[-1] = dict(frames[0])
                return frames

        def hang(clip, frames, poses):
            """The front cloth falls straight down, lags a little and never goes into a thigh."""
            from math import degrees, radians
            now, speed = None, 0
            loop = clip.name in ("idle", "walk", "run")
            seq = list(range(clip.length + 1))
            for f in (seq[:-1] + seq if loop else seq):
                tilt = -poses[f]["hips"][3]
                legs = max(degrees(R.to_euler(frames[f][s + "Hip"].rot())[0]) for s in ("Right", "Left"))
                want = max(min(tilt, 100), legs * 0.8 - (30 if clip.lies else 14))
                want = min(max(want, -12), 100)
                if now is None:
                    now = want
                speed += (want - now) * 0.05 - speed * 0.24
                now = max(now + speed, min(legs * 0.8 - (30 if clip.lies else 14), 100))
                a = now
                for _ in range(40):
                    frames[f]["Flap"] = R.rx(radians(a))
                    if low(frames[f], "Flap") > -0.02 or a < -15:
                        break
                    a -= 3
                now = a
        self.Clip = Clip

    def clip(self, name, length):
        return self.Clip(name, length)

    def made(self, name, length, fn):
        c = self.Clip(name, length)
        c.fn = fn
        return c
