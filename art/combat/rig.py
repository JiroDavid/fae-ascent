"""The game's R15 body as a real Blender rig, for looking at a clip in 3D or moving it by hand.

    python3 art/combat/rig.py cindren m1_1                    writes art/combat/out/cindren_m1_1.blend
    python3 art/combat/rig.py cindren m1_1 --export FILE      bones of a changed .blend -> races/cindren_m1_1.json
    python3 art/combat/rig.py cindren m1_1 --check            both ways, and says how far the result is from the clip

In the file: 15 bones with the measured pivots, the block body, the weapon in the hand, the exported animation on the
bones, a marker per mark, and the controls (hips, chest, head, hands, feet, elbows, knees) keyed where the clip has keys.
Blender's own IK bends these square arms wrong (the elbow sits half a stud beside the shoulder), so the controls run the
game's solver: open the text live_ik in the file and press Run, from then on the bones follow the controls.
Export writes what the bones do, live or not. Use it in the race file as Baked("cindren", "m1_1").
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "races")]

LIVE = '''"""Press Run: the bones follow the controls, with the solver of the game. Run again to stop."""
import bpy, sys
sys.path[:0] = [r"%s"]
import rig
rig.live(bpy.app.driver_namespace)
'''


def launch(args):
    from filmstrip import BLENDER, windows
    if "--export" in args:
        i = args.index("--export") + 1
        args = args[:i] + [windows(os.path.abspath(args[i]) if ":" not in args[i] else args[i])] + args[i + 1:]
    r = subprocess.run([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python",
                        windows(os.path.abspath(__file__)), "--", *args], capture_output=True, text=True, errors="replace")
    said = [line for line in r.stdout.splitlines() if line.startswith("rig ")]
    print("\n".join(said))
    if r.returncode or not said:
        sys.exit(r.stdout[-3000:] + r.stderr[-3000:])


# ---------------------------------------------------------------- inside Blender

def matrix(cf):
    from mathutils import Matrix
    def b(v): return (v[0], -v[2], v[1])
    x, y, z, p = b(cf.x), b(tuple(-c for c in cf.z)), b(cf.y), b(cf.p)
    return Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))


def frame(m):
    """The other way round: a Blender matrix as a CF."""
    from rigmath import CF, cross, unit
    m = m.normalized()
    def r(v): return (v[0], v[2], -v[1])
    x, y = unit(r(m.col[0])), unit(r(m.col[2]))
    z = cross(x, y)
    return CF(r(m.col[3]), x, cross(z, x), z)


def rest():
    import rigmath as R
    return R.forward({name: R.CF() for name in R.ORDER})


def pose_bones(arm, transforms, key=None):
    """Joint Transforms onto the bones. A bone is called like its joint and moves the joint's child part."""
    import rigmath as R
    parts, still = R.forward(transforms), rest()
    posed = {}
    for name in R.ORDER:
        bone = arm.data.bones[name]
        want = matrix(parts[R.JOINTS[name][1]]) @ matrix(still[R.JOINTS[name][1]]).inverted() @ bone.matrix_local
        base = bone.matrix_local
        if bone.parent:
            base = posed[bone.parent.name] @ bone.parent.matrix_local.inverted() @ bone.matrix_local
        posed[name] = want
        pb = arm.pose.bones[name]
        q = pb.rotation_quaternion.copy()
        pb.matrix_basis = base.inverted() @ want
        if pb.rotation_quaternion.dot(q) < 0:
            pb.rotation_quaternion.negate()
        if key is not None:
            pb.keyframe_insert("rotation_quaternion", frame=key)
            if name == "Root":
                pb.keyframe_insert("location", frame=key)


def read_bones(arm):
    import rigmath as R
    still = rest()
    parts = {"HumanoidRootPart": R.CF()}
    for name in R.ORDER:
        child = R.JOINTS[name][1]
        parts[child] = frame(arm.pose.bones[name].matrix @ arm.data.bones[name].matrix_local.inverted() @ matrix(still[child]))
    return {name: R.between(parts[R.JOINTS[name][0]], name, parts[R.JOINTS[name][1]]) for name in R.ORDER}


CONTROLS = ["hips", "chest", "head", "right", "left", "right_foot", "left_foot",
            "right_elbow", "left_elbow", "right_knee", "left_knee"]


def place_controls(pose):
    """Where every control stands for a sampled pose, as CFs."""
    import rigmath as R
    lower, upper = R.torso(pose["hips"], pose["chest"])
    whole = R.motion(pose["hips"])
    out = {"hips": whole * R.HIPS, "chest": upper, "head": upper * R.CF((0, 1.4, 0)) * R.euler(pose["head"]),
           "right": pose["right"], "left": pose["left"]}
    for side in ("right", "left"):
        big = side.capitalize()
        out[side + "_foot"] = R.sole(pose[side + "_foot"], (pose["ride"], whole))
        out[side + "_elbow"] = R.CF(R.add(upper.point(R.c0(big + "Shoulder")), R.mul(R.unit(upper.turn(pose[side + "_elbow"])), 2)))
        out[side + "_knee"] = R.CF(R.add(lower.point(R.c0(big + "Hip")), R.mul(R.unit(lower.turn(pose[side + "_knee"])), 2)))
    return out


def read_controls(objects, holder):
    import rigmath as R
    from math import degrees
    c = {name: frame(objects["ctl_" + name].matrix_world) for name in CONTROLS}
    hips = c["hips"]
    turn = [degrees(a) for a in R.to_euler(hips)]
    pose = {"hips": (hips.p[0], hips.p[1] + 1, hips.p[2], *turn)}
    lower = R.torso(pose["hips"], (0, 0, 0))[0]
    pose["chest"] = tuple(degrees(a) for a in R.to_euler(lower.rot().inv() * c["chest"].rot()))
    upper = R.torso(pose["hips"], pose["chest"])[1]
    pose["head"] = tuple(degrees(a) for a in R.to_euler(upper.rot().inv() * c["head"].rot()))
    props = objects["ctl_hips"]
    for name in ("gaze", "grip", "grip_at", "ride"):
        pose[name] = props[name]
    pose["holder"] = holder
    for side in ("right", "left"):
        big = side.capitalize()
        pose[side], pose[side + "_foot"] = c[side], c[side + "_foot"]
        pose[side + "_elbow"] = upper.back(R.sub(c[side + "_elbow"].p, upper.point(R.c0(big + "Shoulder"))))
        pose[side + "_knee"] = lower.back(R.sub(c[side + "_knee"].p, lower.point(R.c0(big + "Hip"))))
    return pose


def live(space):
    import bpy
    import rigmath as R
    arm = bpy.data.objects["R15"]
    handlers = (bpy.app.handlers.frame_change_post, bpy.app.handlers.depsgraph_update_post)
    if space.get("fae_live"):
        for group in handlers:
            if space["fae_live"] in group:
                group.remove(space["fae_live"])
        space["fae_live"] = None
        return
    # the exported keys would fight the solver
    if arm.animation_data:
        arm.animation_data.action = None
    state = {"busy": False, "sides": {}, "last": None}

    def follow(scene, _=None):
        if state["busy"]:
            return
        now = tuple(round(v, 5) for n in CONTROLS for row in bpy.data.objects["ctl_" + n].matrix_world for v in row) \
            + tuple(bpy.data.objects["ctl_hips"][n] for n in ("gaze", "grip", "grip_at", "ride"))
        if now == state["last"]:
            return
        state["busy"], state["last"] = True, now
        try:
            pose_bones(arm, R.solve(read_controls(bpy.data.objects, arm["holder"]), state["sides"]))
        finally:
            state["busy"] = False
    for group in handlers:
        group.append(follow)
    space["fae_live"] = follow
    follow(bpy.context.scene)


def build(race, name, path):
    import bpy
    import author
    import clip as C
    import filmstrip as F
    import rigmath as R
    bpy.ops.wm.read_factory_settings(use_empty=True)
    made = author.load(race)[name]
    raw = C.export(made)
    scene = bpy.context.scene
    scene.render.fps, scene.frame_start, scene.frame_end = C.FPS, 0, made.length
    for mark, f in made.marks.items():
        scene.timeline_markers.new(mark, frame=f)
    sheet = F.Sheet(made, [R.forward(C.replay(raw, 0))], "fae")

    data = bpy.data.armatures.new("R15")
    arm = bpy.data.objects.new("R15", data)
    scene.collection.objects.link(arm)
    arm["weapon"], arm["race"], arm["clip"] = made.weapon, race, name
    arm["holder"] = getattr(made, "holder", "right")
    arm["marks"] = json.dumps(raw["marks"])
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    still = rest()
    for joint in R.ORDER:
        parent, child, a, _ = R.JOINTS[joint]
        bone = data.edit_bones.new(joint)
        bone.head = sheet.vector(still[parent].point(a))
        way = (0, 1, 0) if joint in ("Root", "Waist", "Neck") else (0, -1, 0)
        bone.tail = bone.head + sheet.vector(R.mul(way, 0.35 if joint.endswith(("Wrist", "Ankle")) else 0.7))
        above = next((n for n in R.ORDER if R.JOINTS[n][1] == parent), None)
        if above:
            bone.parent = data.edit_bones[above]
    bpy.ops.object.mode_set(mode="OBJECT")
    data.display_type, arm.show_in_front = "STICK", True

    def hang(ob, joint, at):
        """Follows a bone, from where it is in the resting body."""
        ob.parent, ob.parent_type, ob.parent_bone = arm, "BONE", joint
        tail = data.bones[joint].matrix_local.copy()
        tail.translation = data.bones[joint].tail_local
        ob.matrix_parent_inverse = tail.inverted()
        ob.matrix_basis = at
    sheet.scene = scene
    joint_of = {child: j for j, (_, child, _, _) in R.JOINTS.items()}
    from mathutils import Matrix
    for part, me in sheet.boxes.items():
        colour = F.SKIN["Right"] if part.startswith("Right") else F.SKIN["Left"] if part.startswith("Left") else F.GREY
        if part == "face":
            ob = sheet.put("face", me, Matrix(), F.FACE)
            hang(ob, "Neck", matrix(still["Head"]) @ Matrix.Translation((0, 0.62, 0.08)))
        else:
            ob = sheet.put(part, me, Matrix(), colour)
            hang(ob, joint_of[part], matrix(still[part]))
    for mesh, side in sheet.held:
        ob = sheet.put(mesh, bpy.data.meshes[mesh], Matrix(), F.STEEL)
        hang(ob, side + "Wrist", matrix(still[side + "Hand"] * R.CF(R.WEAPON_AT)))

    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    for f in range(made.length + 1):
        pose_bones(arm, C.replay(raw, f), f)

    if isinstance(made, C.Clip):
        shapes = {"hips": ("CUBE", 1.3), "chest": ("CIRCLE", 1.4), "head": ("CIRCLE", 0.9), "right": ("ARROWS", 0.9),
                  "left": ("ARROWS", 0.9), "right_foot": ("CUBE", 0.55), "left_foot": ("CUBE", 0.55)}
        controls = {}
        for n in CONTROLS:
            ob = bpy.data.objects.new("ctl_" + n, None)
            ob.empty_display_type, ob.empty_display_size = shapes.get(n, ("SPHERE", 0.15))
            ob.rotation_mode, ob.show_in_front = "QUATERNION", True
            scene.collection.objects.link(ob)
            controls[n] = ob
        frames = sorted({min(max(round(k[0]), 0), made.length) for track in made._resolve().values() for k in track})
        for f in frames:
            pose = made.sample(f)
            for n, cf in place_controls(pose).items():
                ob = controls[n]
                before = ob.rotation_quaternion.copy()
                ob.matrix_world = matrix(cf)
                if ob.rotation_quaternion.dot(before) < 0:
                    ob.rotation_quaternion.negate()
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_quaternion", frame=f)
            for n in ("gaze", "grip", "grip_at", "ride"):
                controls["hips"][n] = float(pose[n])
                controls["hips"].keyframe_insert(f'["{n}"]', frame=f)
        text = bpy.data.texts.new("live_ik")
        text.write(LIVE % HERE)
    scene.frame_set(0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("rig " + path.replace("\\", "/"))
    return made


def export(path, race, name, out):
    import bpy
    import clip as C
    bpy.ops.wm.open_mainfile(filepath=path)
    arm, scene = bpy.data.objects["R15"], bpy.context.scene
    frames = []
    for f in range(scene.frame_end + 1):
        scene.frame_set(f)
        frames.append(read_bones(arm))

    class Made:
        pass
    made = Made()
    made.name, made.length = name, scene.frame_end
    made.marks = {m.name: m.frame for m in scene.timeline_markers}
    raw = C.pack(made, frames)
    raw["weapon"], raw["frames"] = arm["weapon"], scene.frame_end
    if out:
        with open(out, "w", newline="\n") as f:
            json.dump(raw, f)
        print("rig " + out.replace("\\", "/"))
    return raw, frames


def inside(args):
    import clip as C
    import rigmath as R
    race, name = args[0], args[1]
    if "--export" in args:
        export(args[args.index("--export") + 1], race, name, os.path.join(HERE, "races", f"{race}_{name}.json"))
        return
    path = os.path.join(HERE, "out", f"{race}_{name}.blend")
    made = build(race, name, path)
    if "--check" not in args:
        return
    want = C.export(made)
    _, frames = export(path, race, name, None)
    worst = max((R.quat_angle(got[j].quat(), C.replay(want, f)[j].quat()), j, f)
                for f, got in enumerate(frames) for j in R.ORDER)
    print(f"rig round trip: worst joint is {worst[0]:.3f} degrees off ({worst[1]} at f{worst[2]})")
    # the controls through the solver, at the frames that have keys
    import bpy
    if isinstance(made, C.Clip):
        keyed = sorted({round(k[0]) for t in made._resolve().values() for k in t})
        solved, _ = made.solve()
        worst = (0,)
        for f in keyed:
            bpy.context.scene.frame_set(f)
            got = R.solve(read_controls(bpy.data.objects, made.holder), {})
            worst = max([worst] + [(R.quat_angle(got[j].quat(), solved[f][j].quat()), j, f) for j in R.ORDER])
        print(f"rig controls: worst joint is {worst[0]:.3f} degrees off" + (f" ({worst[1]} at f{worst[2]})" if len(worst) > 1 else ""))
        space = {}
        live(space)
        bpy.context.scene.frame_set(keyed[len(keyed) // 2])
        got = read_bones(bpy.data.objects["R15"])
        off = max(R.quat_angle(got[j].quat(), solved[keyed[len(keyed) // 2]][j].quat()) for j in R.ORDER)
        print(f"rig live ik: {off:.3f} degrees off at f{keyed[len(keyed) // 2]}")


if __name__ == "__main__":
    if "--" in sys.argv:
        inside(sys.argv[sys.argv.index("--") + 1:])
    elif len(sys.argv) > 2:
        launch(sys.argv[1:])
    else:
        sys.exit(__doc__)
