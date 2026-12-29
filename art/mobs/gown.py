"""What follows the Bramble Witch: the whip, the hanging rose and the point of the hat. Put on a Biped clip after the body
is solved.

The whip is written as shapes: ten (yaw, pitch) in degrees, one for each piece from the hand outwards, seen from outside:
yaw 0 ahead and + to her left, pitch + up; over 90 it goes back over her head. A piece that would go through the ground
lies on it."""
from math import asin, atan2, cos, degrees, pi, radians, sin, sqrt

import skeleton as S
from biped import about
from skeleton import LOOPS

N = 10


def ring(turns=0, tight=31, first=-112, drop=-62):
    """Lies at her right side and round behind her, so nobody in front of her stands in it."""
    return [(360 * turns - 100, drop)] + [(360 * turns + first - tight * i, -12) for i in range(N - 1)]


def ahead(yaw=0, pitch=-4, sag=0):
    return [(yaw, pitch - sag * i) for i in range(N)]


def cobra(yaw=0, base=100, curl=9, first=None):
    """Stands up from the hand and bends over at the top."""
    return [(yaw, (base if first is None or i else first) + curl * i) for i in range(N)]


def coil(yaw=0, step=60, pitch=12, first=-20):
    """Climbs round her like a spring."""
    return [(-yaw - 105, first)] + [(-yaw - 130 - step * i, pitch) for i in range(N - 1)]


def trail(t=0, swing=16, yaw=180):
    return [(yaw - 14, -58)] + [(yaw + swing * sin(t - .75 * i) * min(1, .4 + i * .12), -12) for i in range(1, N)]


def dress(m, Clip):
    R, C, skeleton = m.R, m.C, m.skeleton
    CF = R.CF
    points = m.points
    rest = {f"Skirt{i}": n for i, n in ((1, (0, -1)), (2, (-1, 0)), (3, (0, 1)), (4, (1, 0)))}     # x, z outwards
    L = R.size(R.sub(skeleton.pivot["Whip2"], skeleton.pivot["Whip1"]))
    bell = ((0, .30), (.26, .70), (.70, 1.0), (1.22, 1.14), (1.72, 1.26), (2.12, 1.5), (9, 1.5))

    def wide(drop):
        for (a, p), (b, q) in zip(bell, bell[1:]):
            if drop <= b:
                return p + (q - p) * max(0, drop - a) / (b - a)
        return 1.5

    def soft(line, loop, wide_=3, peak=True):
        n = len(line)
        get = (lambda s, i: s[i % (n - 1)]) if loop else (lambda s, i: s[min(max(i, 0), n - 1)])
        if peak:
            line = [max(get(line, i + d) for d in range(-wide_, wide_ + 1)) for i in range(n)]
        for _ in range(2):
            old = line
            line = [sum(get(old, i + d) for d in range(-wide_, wide_ + 1)) / (2 * wide_ + 1) for i in range(n)]
        return line

    class Gown(Clip):
        def __init__(self, name, length):
            super().__init__(name, length)
            self.whips, self.splits, self.splays, self.flares, self.whip_fn = [], [(0, 0, "linear", 0)], [(0, 0, "linear", 0)], [(0, (0,), "inout", True, "chest")], None

        def whip(self, frame, shape, ease="inout", wave=0.0):
            """wave: frames each piece is later than the one before; the end arrives at frame."""
            self.whips.append((frame, shape, ease, wave))
            return self

        def split(self, frame, degrees_, ease="inout", wave=0.0):
            self.splits.append((frame, degrees_, ease, wave))
            return self

        def splay(self, frame, degrees_, ease="inout", wave=0.0):
            """Like split, for a whip that stands up: the outer strands lean to the sides."""
            self.splays.append((frame, degrees_, ease, wave))
            return self

        def flare(self, frame, degrees_, ease="inout"):
            self.flares.append((frame, (degrees_,), ease, True, "chest"))
            return self

        @staticmethod
        def at_(keys, f, i, pick):
            last = pick(keys[0][1], i)
            t0 = -1e9
            for frame, shape, ease, wave in keys:
                t = frame - (N - 1 - i) * wave
                goal = pick(shape, i)
                if f >= t:
                    last, t0 = goal, t
                    continue
                x = max(0, min(1, (f - max(t0, 0)) / max(t - max(t0, 0), 1e-6)))
                x = C.EASES[ease](x)
                return tuple(a + (b - a) * x for a, b in zip(last, goal))
            return last

        def frames(self):
            out = super().frames()
            loop = self.name in LOOPS or self.name == "sleep"
            n = len(out)
            self.skirt(out, loop, n)
            self.point(out, loop, n)
            for i in range(1, 7):
                self.raised(out, f"Sword{i}", loop)
            for f, frame in enumerate(out):
                frame.pop("RightGrip", None)
                hand = skeleton.pose(frame)["Handle"]
                for strand, sign in (("Whip", 0), ("WhipA", 1), ("WhipB", -1)):
                    at, turn = hand.point(skeleton.pivot["Whip1"]), hand.rot()
                    for i in range(N):
                        yaw, pitch = self.whip_fn(f)[i] if self.whip_fn else self.at_(self.whips, f, i, lambda s, k: s[k])
                        apart = self.at_(self.splits, f, i, lambda s, k: (s,))[0]
                        y, p = radians(yaw + sign * apart), radians(pitch)
                        d = (-sin(y) * cos(p), sin(p), -cos(y) * cos(p))
                        lean = radians(sign * self.at_(self.splays, f, i, lambda s, k: (s,))[0])
                        if lean:
                            d = (d[0] * cos(lean) - d[1] * sin(lean), d[0] * sin(lean) + d[1] * cos(lean), d[2])
                        floor = .165 - .009 * i
                        if at[1] + d[1] * L < floor:
                            up = max(-1, min(1, (floor - at[1]) / L))
                            flat = sqrt(max(1 - up * up, 0)) * (1 if cos(p) >= 0 else -1)
                            d = (-sin(y) * flat, up, -cos(y) * flat)
                        now = R.mul(turn.z, -1)
                        axis = R.cross(now, d)
                        a = degrees(atan2(R.size(axis), R.dot(now, d)))
                        axis = R.unit(axis) if R.size(axis) > 1e-6 else turn.x
                        new = about(axis, a) * turn
                        frame[f"{strand}{i + 1}"] = turn.inv() * new
                        turn, at = new, R.add(at, R.mul(d, L))
            if loop:
                out[-1] = dict(out[0])
            return out

        def raised(self, out, name, loop):
            """A sword that would go into the ground gives way backwards."""
            need, axes = [], []
            for f in out:
                p = skeleton.pose(f)
                over, hinge = p["UpperTorso"].rot(), p["UpperTorso"].point(skeleton.pivot[name])
                turn = over * f.get(name, CF()).rot()
                side = R.unit((turn.x[0], 0, turn.x[2]))
                a = 0
                while a < 100:
                    world = about(side, -a) * turn
                    if min(R.add(hinge, world.turn(R.sub(q, skeleton.pivot[name])))[1] for q in points[name]) > .03:
                        break
                    a += 3
                need.append(a)
                axes.append((over, side, turn))
            if max(need) == 0:
                return
            for f, a, (over, side, turn) in zip(out, soft(need, loop, 2), axes):
                f[name] = over.inv() * about(side, -a) * turn

        def skirt(self, out, loop, n):
            poses = [skeleton.pose(f) for f in out]
            hang = []
            for p in poses:
                low = p["LowerTorso"]
                up = R.unit(R.add(R.mul(low.y, .30), (0, .70, 0)))
                fwd = R.sub(low.z, R.mul(up, R.dot(low.z, up)))
                if R.size(fwd) < .3:
                    fwd = R.mul(low.y, -1 if low.z[1] > 0 else 1)
                    fwd = R.sub(fwd, R.mul(up, R.dot(fwd, up)))
                z = R.unit(fwd)
                hang.append(CF((0, 0, 0), R.cross(up, z), up, z))
            q, late = hang[0].quat(), []
            for f in (list(range(n - 1)) * 2 if loop else []) + list(range(n)):
                q = R.slerp(q, hang[f].quat(), .20)
                late.append(q)
            late = [R.from_quat(q) for q in late[-n:]]
            high = [p["LowerTorso"].point(skeleton.pivot["Root"])[1] for p in poses]
            for name, (nx, nz) in rest.items():
                need, least = [], []
                for f in range(n):
                    p = poses[f]
                    hinge = p["LowerTorso"].point(skeleton.pivot[name])
                    a = 0
                    for side in ("Right", "Left"):
                        for part, joint in (("LowerLeg", "Knee"), ("Foot", "Ankle")):
                            v = late[f].back(R.sub(p[side + part].point(skeleton.pivot[side + joint]), hinge))
                            out_, across = v[0] * nx + v[2] * nz, abs(v[0] * nz) + abs(v[2] * nx)
                            if out_ > 0 and across < 1.1:
                                a = max(a, degrees(atan2(out_ + .16, max(-v[1], .05)) - atan2(wide(max(-v[1], .05)) - .28, max(-v[1], .05))))
                    a = min(a, 62)
                    rise = (high[min(f + 1, n - 1)] - high[max(f - 1, 0)]) / 2
                    a = max(a, min(38, -rise * 330)) + C._sample(self.flares, f)[0] - max(0, min(9, rise * 90))
                    turn = lambda t: late[f] * about((-nz, 0, nx), t)
                    want = a
                    while a < 96:
                        world = turn(a)
                        if min(R.add(hinge, world.turn(R.sub(q_, skeleton.pivot[name])))[1] for q_ in points[name]) > -.05:
                            break
                        a += 3
                    need.append(want)
                    least.append(a if a > want else -30)
                need = [max(p) for p in zip(soft(need, loop, 2, False), soft(least, loop, 2))]
                for f in range(n):
                    out[f][name] = poses[f]["LowerTorso"].rot().inv() * late[f] * about((-nz, 0, nx), need[f])

        def point(self, out, loop, n):
            """The hat's point comes after the head and swings once."""
            head = [skeleton.pose(f)["Hat"].rot().quat() for f in out]
            q, late = head[0], []
            for f in (list(range(n - 1)) * 2 if loop else []) + list(range(n)):
                q = R.slerp(q, head[f], .17)
                late.append(q)
            for f, q in enumerate(late[-n:]):
                a = R.quat_angle(q, head[f])
                q = R.slerp(head[f], q, min(1, 34 / a)) if a > .01 else head[f]
                out[f]["HatTip"] = R.from_quat(head[f]).inv() * R.from_quat(q)
    return Gown
