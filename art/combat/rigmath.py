"""The game's R15 body in plain Python: frames, joints and the two-bone solver. A port of src/client/Rig.luau, so an
arm bends in a clip exactly like it bends in the old swings. No Blender and no numpy needed.

Space is Roblox space in studs from the middle of the body: +x right, +y up, -z forward, the floor is at y = -3.
"""
from math import sqrt, sin, cos, acos, asin, atan2, radians, pi

FLOOR = -3.0
GRIP = 0.8          # Swings.GRIP: how far below the right hand the left one holds on
WEAPON_AT = (0, -0.05, 0)  # ItemModel GRIP: where a weapon sits in the hand


def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def size(a): return sqrt(dot(a, a))
def unit(a):
    s = size(a)
    return mul(a, 1 / s) if s > 1e-9 else (0.0, 0.0, 0.0)
def clamp(x, lo, hi): return max(lo, min(hi, x))


class CF:
    """A CFrame: p is the position, x y z are the axes (the columns of the rotation)."""
    __slots__ = ("p", "x", "y", "z")

    def __init__(self, p=(0, 0, 0), x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)):
        self.p, self.x, self.y, self.z = p, x, y, z

    def turn(self, v):
        return add(add(mul(self.x, v[0]), mul(self.y, v[1])), mul(self.z, v[2]))

    def point(self, v):
        return add(self.p, self.turn(v))

    def back(self, v):
        """A direction from the outside, seen from in here."""
        return (dot(self.x, v), dot(self.y, v), dot(self.z, v))

    def __mul__(self, o):
        return CF(self.point(o.p), self.turn(o.x), self.turn(o.y), self.turn(o.z))

    def inv(self):
        return CF(mul(self.back(self.p), -1), (self.x[0], self.y[0], self.z[0]),
                  (self.x[1], self.y[1], self.z[1]), (self.x[2], self.y[2], self.z[2]))

    def rot(self):
        return CF((0, 0, 0), self.x, self.y, self.z)

    def at(self, p):
        return CF(p, self.x, self.y, self.z)

    def quat(self):
        x, y, z = self.x, self.y, self.z
        t = x[0] + y[1] + z[2]
        if t > 0:
            s = sqrt(t + 1) * 2
            return ((y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, s / 4)
        if x[0] > y[1] and x[0] > z[2]:
            s = sqrt(max(1 + x[0] - y[1] - z[2], 1e-12)) * 2
            return (s / 4, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s)
        if y[1] > z[2]:
            s = sqrt(max(1 + y[1] - x[0] - z[2], 1e-12)) * 2
            return ((y[0] + x[1]) / s, s / 4, (z[1] + y[2]) / s, (z[0] - x[2]) / s)
        s = sqrt(max(1 + z[2] - x[0] - y[1], 1e-12)) * 2
        return ((z[0] + x[2]) / s, (z[1] + y[2]) / s, s / 4, (x[1] - y[0]) / s)


def move(x, y, z): return CF((x, y, z))


def from_quat(q, p=(0, 0, 0)):
    n = sqrt(sum(c * c for c in q))
    x, y, z, w = (c / n for c in q)
    return CF(p, (1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)),
              (2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)),
              (2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)))


def rx(a): return CF((0, 0, 0), (1, 0, 0), (0, cos(a), sin(a)), (0, -sin(a), cos(a)))
def ry(a): return CF((0, 0, 0), (cos(a), 0, -sin(a)), (0, 1, 0), (sin(a), 0, cos(a)))
def rz(a): return CF((0, 0, 0), (cos(a), sin(a), 0), (-sin(a), cos(a), 0), (0, 0, 1))


def euler(deg):
    """CFrame.fromEulerAnglesYXZ of { pitch, yaw, roll } in degrees."""
    return ry(radians(deg[1])) * rx(radians(deg[0])) * rz(radians(deg[2]))


def to_euler(cf):
    """CFrame:ToEulerAnglesYXZ, radians."""
    x = asin(clamp(-cf.z[1], -1, 1))
    return x, atan2(cf.z[0], cf.z[2]), atan2(cf.x[1], cf.y[1])


def slerp(a, b, x):
    d = sum(i * j for i, j in zip(a, b))
    if d < 0:
        b, d = tuple(-c for c in b), -d
    if d > 0.9995:
        q = tuple(i + (j - i) * x for i, j in zip(a, b))
    else:
        t = acos(min(d, 1))
        q = tuple((sin((1 - x) * t) * i + sin(x * t) * j) / sin(t) for i, j in zip(a, b))
    n = sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def quat_angle(a, b):
    """Degrees between two rotations."""
    d = abs(sum(i * j for i, j in zip(a, b)))
    d /= sqrt(sum(c * c for c in a)) * sqrt(sum(c * c for c in b))
    return 2 * acos(min(d, 1)) * 180 / pi


# measured in Studio on the live character: joint -> (parent, child, attachment in the parent, attachment in the child)
JOINTS = {
    "Root": ("HumanoidRootPart", "LowerTorso", (0, -1, 0), (0, -0.2, 0)),
    "Waist": ("LowerTorso", "UpperTorso", (0, 0.2, 0), (0, -0.8, 0)),
    "Neck": ("UpperTorso", "Head", (0, 0.8, 0), (0, -0.586, 0)),
}
for _side, _s in (("Right", 1), ("Left", -1)):
    JOINTS.update({
        _side + "Shoulder": ("UpperTorso", _side + "UpperArm", (_s, 0.563017, 0), (-_s * 0.5, 0.394327, 0)),
        _side + "Elbow": (_side + "UpperArm", _side + "LowerArm", (0, -0.334165, 0), (0, 0.258579, 0)),
        _side + "Wrist": (_side + "LowerArm", _side + "Hand", (0, -0.500929, 0), (0, 0.125045, 0)),
        _side + "Hip": ("LowerTorso", _side + "UpperLeg", (_s * 0.5, -0.199972, 0), (0, 0.420782, 0)),
        _side + "Knee": (_side + "UpperLeg", _side + "LowerLeg", (0, -0.400946, 0), (0, 0.379174, 0)),
        _side + "Ankle": (_side + "LowerLeg", _side + "Foot", (0, -0.547157, 0), (0, 0.10194, 0)),
    })
ORDER = ["Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow", "LeftWrist",
         "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle"]
SIZES = {"LowerTorso": (2, 0.4, 1), "UpperTorso": (2, 1.6, 1), "Head": (1.196, 1.203, 1.198)}
for _side in ("Right", "Left"):
    SIZES.update({_side + "UpperArm": (1, 1.1687, 1), _side + "LowerArm": (1, 1.0519, 1), _side + "Hand": (1, 0.3, 1),
                  _side + "UpperLeg": (1, 1.2166, 1), _side + "LowerLeg": (1, 1.1931, 1), _side + "Foot": (1, 0.3, 1)})

HIPS, HIPS_BACK = move(0, -1, 0), move(0, 1, 0)
FOOT = move(0, 0.25, 0)


def c0(name): return JOINTS[name][2]
def c1(name): return JOINTS[name][3]


def motion(hips):
    """How far the whole body is from standing still, turning about the hips."""
    return move(*hips[:3]) * HIPS * euler(hips[3:6]) * HIPS_BACK


def torso(hips, chest):
    lower = motion(hips) * CF(c0("Root")) * CF(mul(c1("Root"), -1))
    return lower, lower * CF(c0("Waist")) * euler(chest) * CF(mul(c1("Waist"), -1))


def grasp(at, aim, push):
    """-z of the hand is where the weapon points, -y is where the knuckles push."""
    z = mul(unit(aim), -1)
    y = mul(push, -1)
    y = sub(y, mul(z, dot(y, z)))
    if size(y) < 0.05:
        y = sub((0, 1, 0), mul(z, z[1]))
        if size(y) < 0.05:
            y = (0, 0, 1)
    y = unit(y)
    return CF(at, cross(y, z), y, z)


def limb(sides, start, socket, hinge, tip, target, bend, back):
    s = start.point(c0(socket))
    first = sub(c0(hinge), c1(socket))
    second = size(sub(c0(tip), c1(hinge)))
    length = size(first)
    ex, ey = first[0] / length, first[1] / length
    most = sqrt(first[0] ** 2 + (abs(first[1]) + second) ** 2) * 0.998
    line = sub(target, s)
    long = abs(first[1])
    least = sqrt(first[0] ** 2 + long ** 2 + second ** 2 - 2 * long * second * 0.88)
    distance = clamp(size(line), least, most)
    dir_ = unit(line) if size(line) > 1e-3 else (0, -1, 0)
    pole = sub(bend, mul(dir_, dot(bend, dir_)))
    pole = unit(pole) if size(pole) > 0.02 else unit(cross(dir_, (1, 0, 0)))
    along = (length ** 2 + distance ** 2 - second ** 2) / (2 * distance)
    out = sqrt(max(length ** 2 - along ** 2, 0))
    elbow = add(s, add(mul(dir_, along), mul(pole, out)))
    a = unit(sub(elbow, s))
    f = unit(sub(add(s, mul(dir_, distance)), elbow))
    n = cross(a, f)
    n = unit(n) if size(n) > 1e-3 else unit(cross(a, pole))
    p = cross(n, a)
    fp = dot(f, p)
    beta = clamp(-ex * dot(f, a) / fp if abs(fp) > 1e-3 else 0, -1, 1)
    room = sqrt(max(1 - ex * ex, 0))
    beta = clamp(beta, -room, room)
    gamma = sqrt(max(1 - ex * ex - beta * beta, 0))
    found, fits = {}, {}
    for side in (-1, 1):
        x = unit(add(add(mul(a, ex), mul(p, beta)), mul(n, gamma * side)))
        y = mul(sub(a, mul(x, ex)), 1 / ey)
        y = unit(sub(y, mul(x, dot(y, x))))
        z = cross(x, y)
        found[side] = CF(s, x, y, z)
        fits[side] = dot(f, z) * (1 if back else -1)
    side = sides.get(socket, 1)
    if fits[-side] > fits[side] + 0.3 or (socket not in sides and fits[-side] > fits[side]):
        side = -side
    sides[socket] = side
    best = found[side]
    upper = best * CF(mul(c1(socket), -1))
    ly = mul(f, -1)
    lx = best.x
    lx = unit(sub(lx, mul(ly, dot(lx, ly))))
    lower = CF(elbow, lx, ly, cross(lx, ly)) * CF(mul(c1(hinge), -1))
    return upper, lower


def between(a, name, b):
    return CF(mul(c0(name), -1)) * a.inv() * b * CF(c1(name))


def sole(spec, ride):
    """spec is x, z, height, turn, heel. A lifted foot points its toes down; heel raises only the heel, on the ball."""
    if isinstance(spec, CF):
        return spec
    lift = max(spec[2], 0)
    at = move(spec[0], FLOOR + lift, spec[1]) * ry(radians(spec[3])) * rx(-radians(min(lift * 45, 55)))
    if spec[4]:
        at = at * move(0, 0, -0.4) * rx(-radians(spec[4])) * move(0, 0, 0.4)
    return blend(at, ride[1] * at, ride[0]) if ride[0] > 0 else at


def blend(a, b, x):
    if x <= 0:
        return a
    if x >= 1:
        return b
    return from_quat(slerp(a.quat(), b.quat(), x), add(mul(a.p, 1 - x), mul(b.p, x)))


def solve(pose, sides, miss=None):
    """pose: hips chest head gaze right left (CF) grip grip_at holder ride right_foot left_foot and the poles.
    Returns joint -> CF, the Transform of every joint."""
    out = {}
    lower, upper = torso(pose["hips"], pose["chest"])
    out["Root"] = between(CF(), "Root", lower)
    out["Waist"] = between(lower, "Waist", upper)
    share = pose["ride"]
    whole = motion(pose["hips"])
    face = blend(CF(), whole.rot(), share)
    x, y, z = to_euler(upper.rot().inv() * face)
    gaze, h = pose["gaze"], pose["head"]
    out["Neck"] = (ry(clamp(y * 0.85, -1.25, 1.25) * gaze + radians(h[1]))
                   * rx(clamp(x * 0.8, -0.9, 0.9) * gaze + radians(h[0]))
                   * rz(clamp(z * 0.5, -0.4, 0.4) * gaze + radians(h[2])))
    hands = {"Right": pose["right"], "Left": pose["left"]}
    if pose["grip"] > 0:
        lead, other = ("Right", "Left") if pose["holder"] == "right" else ("Left", "Right")
        shoulder = upper.point(c0(other + "Shoulder"))
        at = hands[lead].point((0, 0, pose["grip_at"]))
        held = grasp(at, mul(hands[lead].z, -1), sub(at, shoulder))
        hands[other] = blend(hands[other], held, pose["grip"])
    for side, sign in (("Right", 1), ("Left", -1)):
        goal = hands[side]
        low = side.lower()
        target = goal.point(c1(side + "Wrist"))
        arm, fore = limb(sides, upper, side + "Shoulder", side + "Elbow", side + "Wrist", target,
                         upper.turn(pose[low + "_elbow"]), False)
        out[side + "Shoulder"] = between(upper, side + "Shoulder", arm)
        out[side + "Elbow"] = between(arm, side + "Elbow", fore)
        wrist = fore.point(c0(side + "Wrist"))
        if miss is not None:
            miss[side] = size(sub(wrist, target))
        at = goal.at(wrist) * CF(mul(c1(side + "Wrist"), -1))
        out[side + "Wrist"] = between(fore, side + "Wrist", at)
        ground = sole(pose[low + "_foot"], (share, whole)) * FOOT
        thigh, shin = limb(sides, lower, side + "Hip", side + "Knee", side + "Ankle", ground.p,
                           lower.turn(pose[low + "_knee"]), True)
        out[side + "Hip"] = between(lower, side + "Hip", thigh)
        out[side + "Knee"] = between(thigh, side + "Knee", shin)
        ankle = shin.point(c0(side + "Ankle"))
        if miss is not None:
            miss[side + "Foot"] = size(sub(ankle, ground.p))
        at = ground.at(ankle) * CF(mul(c1(side + "Ankle"), -1))
        out[side + "Ankle"] = between(shin, side + "Ankle", at)
    return out


def forward(transforms):
    """Part name -> CF, from the joint Transforms, the way Roblox puts the body together."""
    parts = {"HumanoidRootPart": CF()}
    for name in ORDER:
        parent, child, a, b = JOINTS[name]
        parts[child] = parts[parent] * CF(a) * transforms[name] * CF(mul(b, -1))
    return parts
