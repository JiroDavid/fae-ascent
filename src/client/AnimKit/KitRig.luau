--!nonstrict
-- puts what PoseKit draws on our bodies. PoseKit.play writes Motor6Ds itself, but here the weapon hangs on a joint of
-- the torso and client/Body6 has the last word on every joint, so the pose goes through Body6.give instead. That also
-- makes it the same for Motor6D and AnimationConstraint bodies.
local RunService = game:GetService("RunService")

local Body6 = require(script.Parent.Parent:WaitForChild("Body6"))
local PoseKit = require(script.Parent:WaitForChild("PoseKit"))

local KitShape = require(script.Parent:WaitForChild("KitShape"))

local KitRig = {}

KitRig.weapons, KitRig.new, KitRig.pose = KitShape.weapons, KitShape.new, KitShape.pose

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
