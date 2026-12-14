"""The movement animation pack on the real R15 proportions.

Poses are in Roblox joint space, degrees: a limb hanging down swings forward with +x, the right arm lifts
out with +z (left with -z), a knee bends with -x, a torso leans forward with -x.

Run headless to write art/out/anims/*.rbxmx, or exec in Blender to watch them (space plays)."""
import json
import math
import os

from mathutils import Euler, Matrix, Vector

ART = r"E:\Roblox Games\anime-fighter\art"
TAU = math.tau

SIZES = {
    "HumanoidRootPart": (2, 2, 1), "LowerTorso": (1.99, 0.4, 1.0), "UpperTorso": (1.94, 1.7, 1.0), "Head": (1.16, 1.18, 1.16),
    "UpperArm": (1.0, 1.24, 1.0), "LowerArm": (1.0, 1.12, 1.0), "Hand": (0.98, 0.32, 1.03),
    "UpperLeg": (0.99, 1.36, 0.97), "LowerLeg": (0.99, 1.3, 0.97), "Foot": (1.0, 0.31, 1.0),
}
# joint, parent, child, attachment on the parent, attachment on the child
JOINTS = [
    ("Root", "HumanoidRootPart", "LowerTorso", (0, -1, 0), (0, -0.2, 0)),
    ("Waist", "LowerTorso", "UpperTorso", (0, 0.2, 0), (0, -0.849, 0)),
    ("Neck", "UpperTorso", "Head", (0, 0.849, 0), (0, -0.576, 0)),
]
for side, s in (("Right", 1), ("Left", -1)):
    JOINTS += [
        (side + "Shoulder", "UpperTorso", side + "UpperArm", (s * 0.972, 0.598, 0), (s * -0.5, 0.419, 0)),
        (side + "Elbow", side + "UpperArm", side + "LowerArm", (0, -0.355, 0), (0, 0.275, 0)),
        (side + "Wrist", side + "LowerArm", side + "Hand", (0, -0.532, 0), (0, 0.132, 0)),
        (side + "Hip", "LowerTorso", side + "UpperLeg", (s * 0.498, -0.2, 0), (0, 0.471, 0)),
        (side + "Knee", side + "UpperLeg", side + "LowerLeg", (0, -0.449, 0), (0, 0.413, 0)),
        (side + "Ankle", side + "LowerLeg", side + "Foot", (0, -0.597, 0), (0, 0.106, 0)),
    ]
FLOOR = -3.19  # soles, below the middle of the HumanoidRootPart


def size(part):
    return SIZES.get(part) or SIZES[part.replace("Right", "").replace("Left", "")]


def rotation(angles):
    """Roblox CFrame.Angles order: x outermost."""
    x, y, z = (math.radians(a) for a in angles)
    return Matrix.Rotation(x, 3, "X") @ Matrix.Rotation(y, 3, "Y") @ Matrix.Rotation(z, 3, "Z")


def solve(pose, lift):
    """World placement of every part for a pose; lift moves the hips."""
    place = {"HumanoidRootPart": (Matrix.Identity(3), Vector((0, 0, 0)))}
    for joint, parent, child, a, b in JOINTS:
        turn, at = place[parent]
        pivot = at + turn @ Vector(a)
        if joint == "Root":
            pivot = pivot + Vector(lift)
        spin = turn @ rotation(pose.get(joint, (0, 0, 0)))
        place[child] = (spin, pivot - spin @ Vector(b))
    return place


def lowest(pose, lift):
    place = solve(pose, lift)
    low = 1e9
    for part in ("RightFoot", "LeftFoot"):
        turn, at = place[part]
        w, h, d = size(part)
        for x in (-w / 2, w / 2):
            for z in (-d / 2, d / 2):
                low = min(low, (at + turn @ Vector((x, -h / 2, z))).y)
    return low


def V(x=0.0, y=0.0, z=0.0):
    return (x, y, z)


def mix(a, b, t):
    return {k: tuple(x + (y - x) * t for x, y in zip(a.get(k, (0, 0, 0)), b.get(k, (0, 0, 0)))) for k in set(a) | set(b)}


def ease(t):
    return t * t * (3 - 2 * t)


def keys(frames, p):
    """frames: (time 0..1, pose) pairs, eased between."""
    for (t0, a), (t1, b) in zip(frames, frames[1:]):
        if t0 <= p <= t1:
            return mix(a, b, ease((p - t0) / (t1 - t0)) if t1 > t0 else 1)
    return frames[-1][1]


def wave(p, shift=0.0, speed=1):
    return math.sin(TAU * (p * speed + shift))


def limbs(pose, side, shoulder=None, elbow=None, hip=None, knee=None, ankle=None, wrist=None):
    for name, value in (("Shoulder", shoulder), ("Elbow", elbow), ("Hip", hip), ("Knee", knee), ("Ankle", ankle), ("Wrist", wrist)):
        if value is not None:
            pose[side + name] = value


def both(pose, **parts):
    """The same on both sides, mirrored in y and z."""
    for side, s in (("Right", 1), ("Left", -1)):
        limbs(pose, side, **{k: (v[0], v[1] * s, v[2] * s) for k, v in parts.items()})


# -- on the ground ------------------------------------------------------------

def idle(p):
    breath, sway = wave(p, 0, 2), wave(p)
    glance = keys([(0, {"a": V()}), (0.3, {"a": V()}), (0.42, {"a": V(1)}), (0.62, {"a": V(1)}), (0.75, {"a": V()}), (1, {"a": V()})], p)["a"][0]
    pose = {
        "Root": V(-1, -12 + sway * 2, sway * 1.5),
        "Waist": V(breath * 1.6, 8, -sway * 2),
        "Neck": V(-breath * 1.2, 4 + glance * 26, sway),
        "RightShoulder": V(4 + breath, 0, 11 + breath * 1.5), "LeftShoulder": V(-2 + breath, 0, -12 - breath * 1.5),
        "RightElbow": V(16 + breath * 2), "LeftElbow": V(12 + breath * 2),
        "RightHip": V(-5, -8, 7 - sway * 1.5), "LeftHip": V(9, 6, -7 - sway * 1.5),
        "RightKnee": V(-5), "LeftKnee": V(-13 - sway * 2), "RightAnkle": V(8, 0, -4), "LeftAnkle": V(4, 0, 4),
        "RightWrist": V(0, 0, -6), "LeftWrist": V(0, 0, 6),
    }
    return pose, (sway * 0.06, breath * 0.025, 0)


def gait(p, stride, knee, lean, arm, elbow, twist, hop):
    pose = {
        "Root": V(-lean * 0.55, wave(p, 0.25) * twist, -wave(p) * twist * 0.35),
        "Waist": V(-lean * 0.45 + wave(p, 0, 2) * 2, -wave(p, 0.25) * twist * 2.1, wave(p) * twist * 0.3),
        "Neck": V(lean * 0.75 - wave(p, 0, 2) * 2, wave(p, 0.25) * twist * 0.9, 0),
    }
    for side, s, shift in (("Right", 1, 0.0), ("Left", -1, 0.5)):
        q = (p + shift) % 1
        swing = math.cos(TAU * q)
        fold = max(0.0, -math.sin(TAU * q)) ** 0.8  # leg coming through
        load = max(0.0, math.sin(TAU * q * 2)) if q < 0.5 else 0.0
        hip = swing * stride + lean * 0.35
        bend = -(6 + fold * knee + load * knee * 0.16)
        limbs(pose, side,
              hip=V(hip, 0, s * 3),
              knee=V(bend),
              ankle=V(-(hip + bend) * 0.55 - (18 * max(0.0, -swing - 0.6) if q > 0.4 else 0)),
              shoulder=V(-swing * arm + lean * 0.3, s * -wave(q) * 6, s * (10 - swing * 2)),
              elbow=V(elbow + max(0.0, -swing) * arm * 0.55),
              wrist=V(-swing * 8))
    return pose, (wave(p) * 0.07, hop * abs(wave(p)), 0)


def walk(p):
    return gait(p, 32, 62, 5, 34, 18, 7, 0.0)


def run(p):
    return gait(p, 50, 100, 16, 55, 68, 10, 0.34)


def sprint(p):
    pose, lift = gait(p, 66, 122, 32, 82, 84, 13, 0.46)
    return pose, lift


# -- in the air ---------------------------------------------------------------

def crouch(depth):
    pose = {"Root": V(-14 * depth), "Waist": V(-18 * depth), "Neck": V(22 * depth)}
    both(pose, shoulder=V(-42 * depth, 0, 24 * depth), elbow=V(34 * depth), hip=V(70 * depth, 0, 9 * depth), knee=V(-112 * depth), ankle=V(44 * depth))
    return pose


STRETCH = {
    "Root": V(4), "Waist": V(8), "Neck": V(-8),
    "RightShoulder": V(150, 0, 24), "LeftShoulder": V(-18, 0, -38), "RightElbow": V(28), "LeftElbow": V(30),
    "RightHip": V(64, 0, 4), "RightKnee": V(-104), "LeftHip": V(-14, 0, -4), "LeftKnee": V(-18), "RightAnkle": V(-10), "LeftAnkle": V(-40),
}
TUCK = {
    "Root": V(-12), "Waist": V(-34), "Neck": V(-18),
    "RightShoulder": V(70, 0, 20), "LeftShoulder": V(70, 0, -20), "RightElbow": V(92), "LeftElbow": V(92),
    "RightHip": V(112, 0, 8), "LeftHip": V(104, 0, -8), "RightKnee": V(-128), "LeftKnee": V(-120),
}
AIR = {
    "Root": V(-4), "Waist": V(2), "Neck": V(4),
    "RightShoulder": V(26, 0, 66), "LeftShoulder": V(10, 0, -74), "RightElbow": V(38), "LeftElbow": V(30),
    "RightHip": V(42, 0, 6), "LeftHip": V(-6, 0, -6), "RightKnee": V(-70), "LeftKnee": V(-34), "RightAnkle": V(-14), "LeftAnkle": V(-24),
}


def jump(p):
    return keys([(0, crouch(0.55)), (0.3, STRETCH), (1, AIR)], p), (0, 0, 0)


def doublejump(p):
    pose = keys([(0, AIR), (0.16, TUCK), (0.72, TUCK), (1, AIR)], p)
    spin = -360 * ease(min(1.0, max(0.0, (p - 0.08) / 0.72)))
    pose["Root"] = (pose["Root"][0] + spin, pose["Root"][1], pose["Root"][2])
    return pose, (0, 0, 0)


def fall(p):
    a, b = wave(p), wave(p, 0.25)
    pose = {
        "Root": V(-6 + b * 2), "Waist": V(4 + a * 2, a * 4), "Neck": V(-18),
        "RightShoulder": V(20 + a * 14, 0, 112 + b * 12), "LeftShoulder": V(20 - a * 14, 0, -112 + b * 12),
        "RightElbow": V(30 + b * 10), "LeftElbow": V(30 - b * 10),
        "RightHip": V(24 + a * 12, 0, 12), "LeftHip": V(-6 - a * 12, 0, -12),
        "RightKnee": V(-48 - b * 12), "LeftKnee": V(-30 + b * 12), "RightAnkle": V(-18), "LeftAnkle": V(-18),
    }
    return pose, (0, 0, 0)


def land(p):
    deep = crouch(1.0)
    deep.update({"RightShoulder": V(36, 0, 52), "LeftShoulder": V(30, 0, -48), "RightElbow": V(30), "LeftElbow": V(30)})
    return keys([(0, crouch(0.35)), (0.22, deep), (0.55, crouch(0.45)), (1, idle(0)[0])], p), (0, 0, 0)


def roll(p):
    pose = keys([(0, crouch(0.6)), (0.18, TUCK), (0.74, TUCK), (0.88, crouch(0.8)), (1, run(0.0)[0])], p)
    spin = -360 * ease(min(1.0, max(0.0, (p - 0.08) / 0.72)))
    pose["Root"] = (pose["Root"][0] + spin, pose["Root"][1], pose["Root"][2])
    dip = math.sin(math.pi * min(1.0, p / 0.85))
    return pose, (0, -1.35 * dip, 0)


def dash(p):
    lunge = {
        "Root": V(-30, 16), "Waist": V(-14, 14), "Neck": V(36, -22),
        "RightShoulder": V(-72, 0, 34), "LeftShoulder": V(62, 0, -20), "RightElbow": V(14), "LeftElbow": V(76),
        "RightHip": V(-38, 0, 6), "RightKnee": V(-22), "LeftHip": V(86, 0, -6), "LeftKnee": V(-104), "LeftAnkle": V(20), "RightAnkle": V(-40),
    }
    return keys([(0, crouch(0.5)), (0.2, lunge), (0.75, lunge), (1, run(0.25)[0])], p), (0, -0.55 * math.sin(math.pi * p), 0)


def climb(p):
    pose = {"Root": V(-4, wave(p) * 9, wave(p, 0.25) * 4), "Waist": V(-4, -wave(p) * 12), "Neck": V(24, wave(p) * 6)}
    for side, s, shift in (("Right", 1, 0.0), ("Left", -1, 0.5)):
        q = math.cos(TAU * (p + shift))
        limbs(pose, side,
              shoulder=V(132 + q * 34, 0, s * 14), elbow=V(52 - q * 40), wrist=V(-24),
              hip=V(50 - q * 36, 0, s * 17), knee=V(-72 + q * 44), ankle=V(20))
    return pose, (wave(p) * 0.12, wave(p, 0, 2) * 0.1, 0)


# -- water --------------------------------------------------------------------

def swimidle(p):
    pose = {"Root": V(-14 + wave(p) * 2), "Waist": V(2, wave(p) * 4), "Neck": V(14)}
    for side, s, shift in (("Right", 1, 0.0), ("Left", -1, 0.5)):
        a, b = wave(p, shift), wave(p, shift + 0.25)
        limbs(pose, side,
              shoulder=V(52 + a * 16, s * b * 22, s * (44 + b * 24)), elbow=V(48 - a * 14), wrist=V(0, 0, s * b * 20),
              hip=V(24 + a * 30, 0, s * (10 + b * 8)), knee=V(-52 - b * 34), ankle=V(-20))
    return pose, (0, wave(p, 0, 2) * 0.16, 0)


def swim(p):
    pose = {"Root": V(-72, wave(p) * 14), "Waist": V(-4, wave(p) * 10), "Neck": V(62, -wave(p) * 16)}
    for side, s, shift in (("Right", 1, 0.0), ("Left", -1, 0.5)):
        q = (p + shift) % 1
        # a full overarm circle: reach, pull under, recover high
        limbs(pose, side,
              shoulder=V((180 - 360 * q) % 360, 0, s * (8 + 34 * max(0.0, -wave(q)))),
              elbow=V(10 + 62 * max(0.0, -wave(q))),
              hip=V(wave(p, shift, 3) * 22, 0, s * 4), knee=V(-14 - max(0.0, -wave(p, shift, 3)) * 34), ankle=V(-52))
    return pose, (0, wave(p, 0, 2) * 0.08, 0)


# -- flight -------------------------------------------------------------------

def takeoff(p):
    launch = {
        "Root": V(-6), "Waist": V(10), "Neck": V(14),
        "RightShoulder": V(-28, 0, 22), "LeftShoulder": V(-28, 0, -22), "RightElbow": V(14), "LeftElbow": V(14),
        "RightHip": V(8, 0, 3), "LeftHip": V(-6, 0, -3), "RightKnee": V(-12), "LeftKnee": V(-22), "RightAnkle": V(-46), "LeftAnkle": V(-46),
    }
    return keys([(0, idle(0)[0]), (0.3, crouch(0.85)), (0.55, launch), (1, hover(0)[0])], p), (0, 0, 0)


def hover(p):
    a, b = wave(p), wave(p, 0.25)
    pose = {
        "Root": V(-5 + a * 2, b * 3, b * 2), "Waist": V(3 - a * 2), "Neck": V(2 + a * 2, -b * 5),
        "RightShoulder": V(8 + b * 6, 0, 34 + a * 8), "LeftShoulder": V(8 - b * 6, 0, -34 - a * 8),
        "RightElbow": V(30 + a * 8), "LeftElbow": V(30 + a * 8), "RightWrist": V(0, 0, 16 + b * 10), "LeftWrist": V(0, 0, -16 - b * 10),
        "RightHip": V(26 + b * 6, 0, 3), "RightKnee": V(-58 - b * 8), "RightAnkle": V(-28),
        "LeftHip": V(-2 - b * 5, 0, -4), "LeftKnee": V(-16 + a * 6), "LeftAnkle": V(-34),
    }
    return pose, (0, a * 0.22, 0)


def fly(p):
    a, b = wave(p), wave(p, 0.25)
    pose = {
        "Root": V(-74 + a * 3, 0, b * 3), "Waist": V(6 - a * 2), "Neck": V(56 - a * 2),
        "RightShoulder": V(-16 + a * 4, 0, 26 + b * 5), "LeftShoulder": V(-16 + a * 4, 0, -26 + b * 5),
        "RightElbow": V(12), "LeftElbow": V(12), "RightWrist": V(0, 0, 10), "LeftWrist": V(0, 0, -10),
        "RightHip": V(-2 + wave(p, 0, 2) * 7, 0, 4), "LeftHip": V(-2 - wave(p, 0, 2) * 7, 0, -4),
        "RightKnee": V(-10 - max(0.0, b) * 16), "LeftKnee": V(-26 - max(0.0, -b) * 16), "RightAnkle": V(-44), "LeftAnkle": V(-44),
    }
    return pose, (0, a * 0.12, 0)


def boost(p):
    shake = wave(p, 0, 3)
    pose = {
        "Root": V(-84, 0, shake * 1.5), "Waist": V(4, -8), "Neck": V(70, 6),
        "RightShoulder": V(174, 0, 8), "RightElbow": V(2), "RightWrist": V(0),
        "LeftShoulder": V(-10, 0, -14 - shake), "LeftElbow": V(6),
        "RightHip": V(2 + shake, 0, 2), "LeftHip": V(14 - shake, 0, -3), "RightKnee": V(-6), "LeftKnee": V(-42), "RightAnkle": V(-52), "LeftAnkle": V(-52),
    }
    return pose, (0, shake * 0.03, 0)


# name: (pose function, seconds, loops, frames, feet on the ground)
CLIPS = {
    "idle": (idle, 5.0, True, 60, True), "walk": (walk, 1.0, True, 24, True), "run": (run, 0.68, True, 20, True),
    "sprint": (sprint, 0.56, True, 20, True), "jump": (jump, 0.42, False, 16, False), "doublejump": (doublejump, 0.55, False, 22, False),
    "fall": (fall, 0.9, True, 20, False), "land": (land, 0.45, False, 16, True), "roll": (roll, 0.62, False, 24, False),
    "dash": (dash, 0.36, False, 14, False), "climb": (climb, 0.9, True, 22, False), "swimidle": (swimidle, 1.6, True, 26, False),
    "swim": (swim, 1.2, True, 30, False), "takeoff": (takeoff, 0.6, False, 20, False), "hover": (hover, 2.4, True, 30, False),
    "fly": (fly, 1.8, True, 26, False), "boost": (boost, 0.7, True, 18, False),
}


def sample(name):
    """(time, pose, lift) for every frame; ground clips keep the lowest sole on the floor."""
    fn, seconds, loops, frames, grounded = CLIPS[name]
    out = []
    for i in range(frames + 1):
        p = i / frames
        pose, lift = fn(0.0 if loops and i == frames else p)
        if grounded:
            hop = lift[1]  # a running gait leaves the ground between steps
            lift = (lift[0], FLOOR - lowest(pose, (lift[0], 0, lift[2])) + hop, lift[2])
        out.append((p * seconds, pose, lift))
    return out


def ground_speed(name):
    """How fast the floor must pass for the planted foot not to slide, studs a second."""
    frames = sample(name)
    total = count = 0
    for (t0, a, la), (t1, b, lb) in zip(frames, frames[1:]):
        for side in ("Right", "Left"):
            za = solve(a, la)[side + "Foot"][1]
            zb = solve(b, lb)[side + "Foot"][1]
            back = (zb.z - za.z) / (t1 - t0)  # +z is behind the character
            if back > 0 and min(za.y, zb.y) < FLOOR + 0.45:
                total, count = total + back, count + 1
    return total / max(count, 1)


# -- Roblox file -------------------------------------------------------------

CHILDREN = {}
for joint, parent, child, _, _ in JOINTS:
    CHILDREN.setdefault(parent, []).append((joint, child))


def cframe(position, angles):
    m = rotation(angles)
    tags = dict(zip("X Y Z".split(), position))
    tags.update({f"R{i}{j}": m[i][j] for i in range(3) for j in range(3)})
    body = "".join(f"<{k}>{v:.6f}</{k}>" for k, v in tags.items())
    return f'<CoordinateFrame name="CFrame">{body}</CoordinateFrame>'


def item(kind, props, children=""):
    return f'<Item class="{kind}"><Properties>{props}</Properties>{children}</Item>'


def pose_item(part, joint, pose, lift):
    angles = pose.get(joint, (0, 0, 0)) if joint else (0, 0, 0)
    position = lift if joint == "Root" else (0, 0, 0)
    inner = "".join(pose_item(child, j, pose, lift) for j, child in CHILDREN.get(part, []))
    return item("Pose", f'<string name="Name">{part}</string><float name="Weight">1</float>{cframe(position, angles)}', inner)


def rbxmx(name):
    fn, seconds, loops, frames, grounded = CLIPS[name]
    rows = ""
    for t, pose, lift in sample(name):
        rows += item("Keyframe", f'<string name="Name">Keyframe</string><float name="Time">{t:.4f}</float>', pose_item("HumanoidRootPart", None, pose, lift))
    priority = 0 if name == "idle" else 1
    head = f'<string name="Name">{name}</string><bool name="Loop">{"true" if loops else "false"}</bool><token name="Priority">{priority}</token>'
    return '<roblox version="4">' + item("KeyframeSequence", head, rows) + "</roblox>"


def export():
    folder = ART + "\\out\\anims"
    os.makedirs(folder, exist_ok=True)
    speeds = {}
    for name in CLIPS:
        with open(folder + "\\" + name + ".rbxmx", "w", encoding="utf-8") as f:
            f.write(rbxmx(name))
        if name in ("walk", "run", "sprint"):
            speeds[name] = round(ground_speed(name), 2)
    print("speeds", json.dumps(speeds))


# -- watching them in Blender -------------------------------------------------

def show(origin=(0, 0, 0), fps=30, length=10.0):
    import bpy

    scene = bpy.context.scene
    old = bpy.data.collections.get("Animations")
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new("Animations")
    scene.collection.children.link(coll)

    def material(name, rgb):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.use_nodes = True
        next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*rgb, 1)
        return m

    colours = {
        "skin": material("anim_skin", (0.8, 0.55, 0.38)), "top": material("anim_top", (0.1, 0.25, 0.55)),
        "right": material("anim_right", (0.55, 0.12, 0.1)), "left": material("anim_left", (0.1, 0.4, 0.18)),
        "leg": material("anim_leg", (0.08, 0.08, 0.12)),
    }

    def mesh(part):
        w, h, d = size(part)
        hw, hh, hd = w * 0.47, h * 0.49, d * 0.47
        verts = [(x, z, y) for x in (-hw, hw) for y in (-hh, hh) for z in (-hd, hd)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        data = bpy.data.meshes.new("anim_" + part)
        data.from_pydata(verts, [], faces)
        key = "skin" if part in ("Head",) or "Hand" in part else "leg" if "Leg" in part or "Foot" in part or part == "LowerTorso" else "right" if part.startswith("Right") else "left" if part.startswith("Left") else "top"
        data.materials.append(colours[key])
        return data

    # Roblox (x, y up, z behind) into Blender (x, y, z up), facing -Y
    basis = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
    flip = basis.inverted()
    total = int(length * fps)
    scene.render.fps, scene.frame_start, scene.frame_end = fps, 0, total - 1
    parts = [child for _, _, child, _, _ in JOINTS]
    for index, name in enumerate(CLIPS):
        fn, seconds, loops, frames, grounded = CLIPS[name]
        column, row = index % 6, index // 6
        at = Vector(origin) + Vector((column * 9, row * 14, -FLOOR))
        data = sample(name)
        objs = {}
        for part in parts:
            o = bpy.data.objects.new(f"{name}_{part}", mesh(part))
            o.rotation_mode = "QUATERNION"
            coll.objects.link(o)
            objs[part] = o
        label = bpy.data.curves.new(name, "FONT")
        label.body, label.size, label.align_x = name, 1.2, "CENTER"
        text = bpy.data.objects.new("label_" + name, label)
        text.location = at + Vector((0, 0, FLOOR - 1.6))
        text.rotation_euler = (math.radians(90), 0, 0)
        coll.objects.link(text)
        previous = {}
        for f in range(total):
            t = f / fps
            # one-shot clips hold their end briefly, then play again
            u = t % seconds if loops else min(t % (seconds + 0.8), seconds)
            i = min(int(u / seconds * frames), frames - 1)
            t0, a, la = data[i]
            t1, b, lb = data[i + 1]
            k = (u - t0) / (t1 - t0)
            place = solve(mix(a, b, k), [x + (y - x) * k for x, y in zip(la, lb)])
            for part, o in objs.items():
                turn, pos = place[part]
                m = basis @ turn @ flip
                quat = m.to_quaternion()
                if part in previous:
                    quat.make_compatible(previous[part])
                previous[part] = quat
                o.location = at + basis @ pos
                o.rotation_quaternion = quat
                o.keyframe_insert("location", frame=f)
                o.keyframe_insert("rotation_quaternion", frame=f)
    return coll


if __name__ == "__main__":
    export()
