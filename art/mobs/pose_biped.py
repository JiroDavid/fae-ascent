"""Pose solver for creatures on two legs. Plain Python: no Blender, no numpy. fourleg.py is the four legged one.

    rig = Biped(joints, points, weapon=dict(grip=(x, y, z), point=(x, y, z), edge=(x, y, z)), cloth=..., hang=...)
    turns = rig.solve(pose)          joint name -> CF, what a clip would store as the joint's Transform
    parts = rig.skeleton.pose(turns) part name  -> CF, how each part moved from the resting body

joints   (name, parent, child, pivot) as pbr.py writes them into <kind>.rig.json (Blender space: x the creature's left,
         -y its front, z up). The R15 names are expected: Root (to LowerTorso), Waist, Neck, Right/Left + Shoulder, Elbow,
         Wrist, Hip, Knee, Ankle. Any other joint (RightGrip, Mantle1, Crown) is turned by name.
points   part -> a few corners of the mesh in skeleton space (art/mobs/work/<kind>.points.json)
weapon   in Blender space at rest: grip = the point of the handle the right hand holds, point = from grip towards the
         tip, edge = across the blade (the crossguard)
cloth    {"front": joint, "back": joint}: panels hung on the hips that the thighs push aside
hang     [joint, ...]: a chain that hangs by its own weight (a cloak), parents first. It lies back instead of going
         into the floor
fore     joints of hang that lie forward instead (the lower half of a front tabard). Both may hang under a cloth panel

A pose is a dict, everything optional. Positions and directions are in SKELETON space: +x the creature's RIGHT, +y up,
-z forward, the floor at 0. Angles are degrees (pitch, yaw, roll): pitch bends forward, yaw turns to its left, roll
leans to its left.

    hips=(x, y, z)                  moves the pelvis from rest
    root, waist, neck=(p, y, r)     pelvis, chest, head
    rfoot, lfoot=dict(x=, z=, lift=, yaw=, heel=, pole=)     offsets from where the foot rests; the leg follows
                 or dict(knee=(x,y,z), ankle=(x,y,z))        the two bones are aimed at these places (kneeling, lying)
    rhand, lhand=dict(grip=(x,y,z), point=, edge=, pole=)    the hand holds there, blade towards point
                 or dict(on=s)                                lhand only: on the weapon, s studs from the right hand
                 or dict(wrist=(x,y,z), along=, pole=)        a free hand: wrist there, fingers towards along
    <JointName>=(p, y, r)           any other joint
    lie=True                        the whole body is lifted or dropped until its lowest corner touches the floor
    floor=False                     leaves a part that dips below the floor
"""
import importlib.util
import math
import os

import skeleton as S

_spec = importlib.util.spec_from_file_location("rigmath_biped", os.path.join(S.HERE, "..", "combat", "rigmath.py"))
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
CF = S.CF


def to_skeleton(v):
    """Blender space to skeleton space."""
    return (-v[0], v[2], v[1])


def turn(angles):
    p, y, r = angles
    return R.ry(math.radians(y)) * R.rx(-math.radians(p)) * R.rz(math.radians(r))


def frame_of(way, side):
    """A rotation whose y is way and whose z is as near to side as it can be."""
    y = R.unit(way)
    z = R.sub(side, R.mul(y, R.dot(side, y)))
    if R.size(z) < 1e-5:
        z = R.cross(y, (1, 0, 0) if abs(y[0]) < .9 else (0, 0, 1))
    z = R.unit(z)
    return CF((0, 0, 0), R.cross(y, z), y, z)


def aim(rest_way, rest_side, way, side):
    """The rotation that carries the rest pair onto the new pair."""
    return frame_of(way, side) * frame_of(rest_way, rest_side).inv()


def two_bone(start, goal, l1, l2, pole):
    """(middle, end): the joint between two bones that reach from start towards goal, bent towards pole."""
    line = R.sub(goal, start)
    far = R.size(line)
    along = R.unit(line) if far > 1e-6 else (0, -1, 0)
    far = min(max(far, abs(l1 - l2) + .02), (l1 + l2) * .999)
    out = R.sub(pole, R.mul(along, R.dot(pole, along)))
    out = R.unit(out) if R.size(out) > 1e-5 else R.unit(R.cross(along, (1, 0, 0)))
    d = (l1 * l1 - l2 * l2 + far * far) / (2 * far)
    h = math.sqrt(max(l1 * l1 - d * d, 0))
    return R.add(start, R.add(R.mul(along, d), R.mul(out, h))), R.add(start, R.mul(along, far))


class Biped:
    def __init__(self, joints, points, weapon=None, cloth=None, hang=(), fore=()):
        self.skeleton = S.Skeleton(joints)
        self.points = points
        self.pivot = self.skeleton.pivot
        self.child = {n: c for n, _, c, _ in self.skeleton.joints}
        self.parent_part = {n: p for n, p, _, _ in self.skeleton.joints}
        self.cloth, self.hang, self.fore = cloth or {}, list(hang), set(fore)
        self.weapon = None
        if weapon:
            self.weapon = dict(grip=to_skeleton(weapon["grip"]), point=R.unit(to_skeleton(weapon["point"])),
                               edge=R.unit(to_skeleton(weapon["edge"])))

    # ---- helpers

    def parts(self, turns):
        return self.skeleton.pose(turns)

    def lowest(self, turns, names=None):
        pose = self.parts(turns)
        return min(pose[p].point(q)[1] for p in (names or self.points) if p in pose for q in self.points[p])

    def joint_at(self, turns, name):
        return self.parts(turns)[self.parent_part[name]].point(self.pivot[name])

    def _limb(self, turns, upper, lower, end_joint, goal, pole, rest_pole, end_rot=None):
        """Aims a two bone limb at goal. Returns where the end joint arrived."""
        pose = self.parts(turns)
        body = pose[self.parent_part[upper]]
        top, mid, end = self.pivot[upper], self.pivot[lower], self.pivot[end_joint]
        start = body.point(top)
        l1, l2 = R.size(R.sub(mid, top)), R.size(R.sub(end, mid))
        elbow, reach = two_bone(start, goal, l1, l2, pole)
        self._bones(turns, body, upper, lower, end_joint, start, elbow, reach, pole, rest_pole, end_rot)
        return reach

    def _bones(self, turns, body, upper, lower, end_joint, start, elbow, reach, pole, rest_pole, end_rot):
        top, mid, end = self.pivot[upper], self.pivot[lower], self.pivot[end_joint]
        w1 = aim(R.sub(mid, top), rest_pole, R.sub(elbow, start), pole)
        w2 = aim(R.sub(end, mid), rest_pole, R.sub(reach, elbow), pole)
        turns[upper] = body.rot().inv() * w1
        turns[lower] = w1.inv() * w2
        turns[end_joint] = w2.inv() * (end_rot or w2)

    # ---- limbs

    def leg(self, turns, side, spec):
        sx = 1 if side == "Right" else -1
        hip, knee, ankle = side + "Hip", side + "Knee", side + "Ankle"
        rest = self.pivot[ankle]
        rest_pole = (0, 0, -1)
        rot = R.ry(math.radians(spec.get("yaw", 0))) * R.rx(-math.radians(spec.get("heel", 0)))
        if "foot" in spec:
            rot = turn(spec["foot"])
        if "knee" in spec:
            pose = self.parts(turns)
            body = pose[self.parent_part[hip]]
            start = body.point(self.pivot[hip])
            l1 = R.size(R.sub(self.pivot[knee], self.pivot[hip]))
            l2 = R.size(R.sub(rest, self.pivot[knee]))
            mid = R.add(start, R.mul(R.unit(R.sub(spec["knee"], start)), l1))
            end = R.add(mid, R.mul(R.unit(R.sub(spec["ankle"], mid)), l2))
            pole = spec.get("pole", (0, 0, -1))
            self._bones(turns, body, hip, knee, ankle, start, mid, end, pole, rest_pole, rot)
            return
        # the foot turns about its ball, so a raised heel lifts the ankle
        ball = (rest[0], 0, rest[2] - .42)
        place = (ball[0] + spec.get("x", 0), spec.get("lift", 0), ball[2] + spec.get("z", 0))
        goal = R.add(place, rot.turn(R.sub(rest, ball)))
        low = min(rot.point(R.sub(q, ball))[1] + place[1] for q in self._foot_points(side))
        if low < 0:
            goal = R.add(goal, (0, -low, 0))
        yaw = math.radians(spec.get("yaw", 0))
        pole = spec.get("pole", (-math.sin(yaw) + .06 * sx, 0, -math.cos(yaw)))
        self._limb(turns, hip, knee, ankle, goal, pole, rest_pole, rot)

    def _foot_points(self, side):
        return self.points[self.child[side + "Ankle"]]

    def hand_rot(self, point, edge):
        """How the right hand must turn so the weapon points this way."""
        w = self.weapon
        return aim(w["point"], w["edge"], point, edge)

    def arm(self, turns, side, spec, held):
        sx = 1 if side == "Right" else -1
        sh, el, wr = side + "Shoulder", side + "Elbow", side + "Wrist"
        rest_pole = (0, 0, 1)
        pole = spec.get("pole", (sx * .75, -.45, .5))
        if "on" in spec:
            # the second hand: the mirror of the first one's hold, moved down the handle
            rot, grip = held
            point = rot.turn(self.weapon["point"])
            goal_grip = R.add(grip, R.mul(point, spec["on"]))
            mine = self._mirror(self.weapon["grip"])
            wrist = R.add(goal_grip, rot.turn(R.sub(self.pivot[wr], mine)))
            self._limb(turns, sh, el, wr, wrist, pole, rest_pole, rot)
            return None
        if "grip" in spec:
            rot = self.hand_rot(spec.get("point", self.weapon["point"]), spec.get("edge", self.weapon["edge"]))
            own = self.weapon["grip"] if side == "Right" else self._mirror(self.weapon["grip"])
            wrist = R.add(spec["grip"], rot.turn(R.sub(self.pivot[wr], own)))
            got = self._limb(turns, sh, el, wr, wrist, pole, rest_pole, rot)
            grip = R.add(got, rot.turn(R.sub(own, self.pivot[wr])))
            return rot, grip
        rot = None
        if "along" in spec:
            rot = aim((0, -1, 0), (0, 0, 1), spec["along"], spec.get("back", (0, 0, 1)))
        self._limb(turns, sh, el, wr, spec["wrist"], pole, rest_pole, rot)
        return None

    def _mirror(self, v):
        return (-v[0], v[1], v[2])

    # ---- what follows the body

    def _cloth(self, turns, lying):
        pose = self.parts(turns)
        hips = pose[self.child["Root"]].rot()
        fore, aft = 0.0, 0.0
        for side in ("Right", "Left"):
            thigh = pose[self.child[side + "Hip"]].rot()
            d = hips.inv().turn(thigh.turn((0, -1, 0)))
            a = math.degrees(math.atan2(-d[2], -d[1]))
            fore, aft = max(fore, a), max(aft, -a)
        # the panel behind is long, a little of the thigh's swing is enough for it
        for joint, way, lean, share in ((self.cloth.get("front"), 1, fore, .6), (self.cloth.get("back"), -1, aft, .3)):
            # lying down the panels stay with the body, nothing is left to push them
            if not joint or joint in turns or lying:
                continue
            # cloth gives way to the thigh only part of the way, it is not a board on the leg
            start = math.radians(min(lean, 80) * share) * way
            turns[joint] = R.rx(start)
            part = [self.child[joint]]
            if self.lowest(turns, part) < 0:
                lo, hi = 0.0, math.radians(110)
                for _ in range(14):
                    mid = (lo + hi) / 2
                    turns[joint] = R.rx(start + way * mid)
                    lo, hi = (mid, hi) if self.lowest(turns, part) < 0 else (lo, mid)
                turns[joint] = R.rx(start + way * hi)

    def _hang(self, turns):
        for n, joint in enumerate(self.hang):
            pose = self.parts(turns)
            parent = pose[self.parent_part[joint]].rot()
            ahead = parent.turn((0, 0, -1))
            yaw = math.atan2(-ahead[0], -ahead[2]) if abs(ahead[1]) < .9 else 0
            level = R.ry(yaw)
            turns[joint] = parent.inv() * level
            # each length of it minds only itself, so it bends where it meets the floor
            below = [self.child[joint]]
            if self.lowest(turns, below) >= 0:
                continue
            side = level.turn((-1 if joint in self.fore else 1, 0, 0))
            lo, hi = 0.0, 1.62
            for _ in range(14):
                mid = (lo + hi) / 2
                turns[joint] = parent.inv() * S.about(side, -mid) * level
                if self.lowest(turns, below) < 0:
                    lo = mid
                else:
                    hi = mid
            turns[joint] = parent.inv() * S.about(side, -hi) * level

    # ---- the pose

    def solve(self, pose):
        turns = {}
        turns["Root"] = turn(pose.get("root", (0, 0, 0))).at(pose.get("hips", (0, 0, 0)))
        for key, joint in (("waist", "Waist"), ("neck", "Neck")):
            if key in pose:
                turns[joint] = turn(pose[key])
        for name, value in pose.items():
            if name in self.child and name != "Root":
                turns[name] = turn(value)
        for side, key in (("Right", "rfoot"), ("Left", "lfoot")):
            self.leg(turns, side, pose.get(key, {}))
        held = None
        if "rhand" in pose:
            held = self.arm(turns, "Right", pose["rhand"], None)
        if "lhand" in pose:
            self.arm(turns, "Left", pose["lhand"], held)
        self._cloth(turns, pose.get("lie"))
        if pose.get("lie"):
            low = self.lowest(turns, [p for p in self.points if p not in self._soft_parts()])
            turns["Root"] = turns["Root"].at(R.add(turns["Root"].p, (0, -low, 0)))
        self._hang(turns)
        return turns

    def _soft_parts(self):
        return {self.child[j] for j in self.hang} | {self.child[j] for j in self.cloth.values()}
