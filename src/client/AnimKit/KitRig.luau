--!nonstrict
-- puts what PoseKit draws on our bodies. PoseKit.play writes Motor6Ds itself, but here the weapon hangs on a joint of
-- the torso and client/Body6 has the last word on every joint, so the pose goes through Body6.give instead. That also
-- makes it the same for Motor6D and AnimationConstraint bodies.
local RunService = game:GetService("RunService")

local Body6 = require(script.Parent.Parent:WaitForChild("Body6"))
local PoseKit = require(script.Parent:WaitForChild("PoseKit"))

local KitRig = {}

-- every weapon mesh has the hand at 0 and the tip along -Z (Data/HeldWeapons). EDGE is right for the two edged ones too
local TIP, EDGE = -Vector3.zAxis, -Vector3.yAxis
-- the blades with one sharp side have it here (art/weapons: kit +x); the left dagger is mirrored, the scythe is not
local SPINED = Vector3.yAxis

-- length: hand to tip, studs. offhand: between the two fists. tipRadius: half the head of a hammer.
-- flyCentre: the middle of a thrown weapon. edgeAxis: what goes first, where that is not the edge: the hammer has a
-- spike on that side and hits with the blunt face
KitRig.weapons = {
	blade = { kit = "blade", length = 4.3 },
	greatsword = { kit = "greatsword", length = 7.1, offhand = 1.25, edgeAxis = SPINED },
	light_greatsword = { kit = "lightGreatsword", length = 6.2, offhand = 0.95, edgeAxis = SPINED },
	katana = { kit = "katana", length = 5.2, offhand = 1.05, edgeAxis = SPINED },
	rapier = { kit = "rapier", length = 4.85 },
	claws = { kit = "claws", length = 2.4, both = true },
	umbrella = { kit = "umbrella", length = 5.6, flyCentre = 1.8 },
	scythe = { kit = "scythe", length = 6.3, offhand = 1.7, flyCentre = 2 },
	fan = { kit = "fan", length = 3.25 },
	-- the shield: its face looks away from the arm, its top is up
	sword_shield = { kit = "swordShield", length = 3.5, both = true, bladeAxis2 = -Vector3.xAxis, edgeAxis2 = Vector3.yAxis },
	hammer = { kit = "hammer", length = 5.2, offhand = 1.2, tipRadius = 1.8, edgeAxis = Vector3.yAxis },
	dual_blades = { kit = "dualBlades", length = 2.6, both = true, edgeAxis = SPINED, edgeAxis2 = EDGE },
}

-- the joints of a standard R6 body; PoseKit only reads C0 and C1. The fist is where Body6 has it
local function joint(c0, c1)
	return { C0 = CFrame.new(c0), C1 = CFrame.new(c1) }
end
local V = Vector3.new
function KitRig.new(weaponType)
	local w = KitRig.weapons[weaponType]
	return {
		root = joint(V(), V()),
		neck = joint(V(0, 1, 0), V(0, -0.5, 0)),
		rs = joint(V(1, 0.5, 0), V(-0.5, 0.5, 0)),
		ls = joint(V(-1, 0.5, 0), V(0.5, 0.5, 0)),
		rh = joint(V(1, -1, 0), V(0.5, 1, 0)),
		lh = joint(V(-1, -1, 0), V(-0.5, 1, 0)),
		grip = joint(V(0, -0.8, 0), V()),
		grip2 = if w.both then joint(V(0, -0.8, 0), V()) else nil,
		bladeAxis = TIP,
		edgeAxis = w.edgeAxis or EDGE,
		bladeAxis2 = w.bladeAxis2,
		edgeAxis2 = w.edgeAxis2,
		offhand = w.offhand,
		length = w.length,
		tipRadius = w.tipRadius,
		flyCentre = w.flyCentre,
	}
end

-- a PoseKit pose in the terms of Body6: limbs seen from the torso, a weapon seen from the arm that holds it
function KitRig.pose(rig, pose)
	local _, at = PoseKit.solve(rig, pose)
	local back = at.root:Inverse()
	local out = { cf = { Torso = at.root }, hold = { RW = "R" }, grip = 0, gripAt = 0.8 }
	for name, part in { Head = "neck", RA = "rs", LA = "ls", RL = "rh", LL = "lh" } do
		out.cf[name] = back * at[part]
	end
	out.cf.RW = at.rs:Inverse() * at.grip
	if at.grip2 then
		out.cf.LW, out.hold.LW = at.ls:Inverse() * at.grip2, "L"
	end
	return out
end

-- from the pose on screen into this one. The weapon goes by where it is seen, not by how the arm is rolled
local function blend(from, to, x)
	local out = { cf = {}, hold = to.hold, grip = 0, gripAt = 0.8 }
	for name, goal in to.cf do
		out.cf[name] = if from.cf[name] then from.cf[name]:Lerp(goal, x) else goal
	end
	for name, limb in { RW = "RA", LW = "LA" } do
		local before, after = Body6.weapon(from, name), Body6.weapon(to, name)
		if before and after then
			out.cf[name] = (out.cf.Torso * out.cf[limb]):Inverse() * before:Lerp(after, x)
		end
	end
	return out
end

-- an umbrella and a fan are two models in the hand, one of them unseen. ItemModel writes on each which it is
function KitRig.form(char, form)
	for _, part in char:GetChildren() do
		local its = part.Name == "Weapon" and part:GetAttribute("Form")
		if its then
			part.Transparency = if its == form then 0 else 1
		end
	end
end
local FORMS = { open = "open", close = "closed", shut = "closed" }

-- bodyRig: BodyPose.rig() of your own body. opts: speed (number or a function), stop (the frame it ends at),
-- onEvent(name), onFrame(frame), onEnd(). The character itself goes along with the steps and dashes
function KitRig.play(char, bodyRig, rig, attack, opts)
	local frame, fired, shape = 0, {}, nil
	local last = opts.stop or PoseKit.length(attack)
	local from = Body6.now(bodyRig)
	local moved = Vector3.zero
	local root = char:FindFirstChild("HumanoidRootPart")
	local aim = RaycastParams.new()
	aim.FilterDescendantsInstances = { char }
	local conn
	local handle = {}
	function handle.stop()
		conn:Disconnect()
	end
	function handle.playing()
		return conn.Connected
	end
	conn = RunService.PreAnimation:Connect(function(dt)
		if not root.Parent or not char.Parent then
			conn:Disconnect()
			return
		end
		local speed = opts.speed or 1
		frame = math.min(last, frame + dt * 60 * (if type(speed) == "function" then speed() else speed))
		for at, name in attack.events or {} do
			if frame >= at and not fired[at] then
				fired[at] = true
				shape = FORMS[name] or shape
				if opts.onEvent then
					opts.onEvent(name)
				end
			end
		end
		local pose = PoseKit.pose(attack, frame)
		local flat = Vector3.new(pose.go.X, 0, pose.go.Z)
		local step = root.CFrame:VectorToWorldSpace(flat - moved)
		if step.Magnitude > 1e-3 and not workspace:Raycast(root.Position, step + step.Unit * 1.5, aim) then
			root.CFrame += step
		end
		moved = flat
		pose.go -= flat
		pose.flyAt -= flat
		local now = KitRig.pose(rig, pose)
		if from and frame < 3 then
			now = blend(from, now, frame / 3)
		end
		Body6.give(bodyRig, now)
		if shape then
			KitRig.form(char, shape)
		end
		if opts.onFrame then
			opts.onFrame(frame)
		end
		if frame >= last then
			conn:Disconnect()
			if opts.onEnd then
				opts.onEnd()
			end
		end
	end)
	return handle
end

return KitRig
