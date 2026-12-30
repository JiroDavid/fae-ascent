--!strict
-- the head of every six block body turns to where its player looks, and a little of the chest goes with it: the last layer
-- of Body6. The own look is the camera's, that of others comes from the server (Services/LookService). The numbers are in
-- Rules/HeadLook
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local HeadLook = require(Shared.Rules.HeadLook)
local Net = require(Shared.Net)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local BodyFeet = require(script.Parent:WaitForChild("BodyFeet"))

local BodyLook = {}

local FAR = 80
-- the own head is quick, that of others also smooths over the time between two messages
local MINE, THEIRS = 16, 10

type Heard = { yaw: number, pitch: number, at: number }
local heard: { [Model]: Heard } = setmetatable({}, { __mode = "k" }) :: any
local remote: UnreliableRemoteEvent? = nil
local said = HeadLook.quiet()

task.spawn(function()
	local look = Net.unreliable("Look")
	look.OnClientEvent:Connect(function(char: Model?, yaw: number, pitch: number)
		if char then
			heard[char] = { yaw = math.rad(yaw), pitch = math.rad(pitch), at = os.clock() }
		end
	end)
	remote = look
end)

local function goal(at: Body6.Layer): (number, number)
	if not at.mine then
		local it = heard[at.char]
		if it and os.clock() - it.at < HeadLook.STALE then
			return it.yaw, it.pitch
		end
		return 0, 0
	end
	local camera = workspace.CurrentCamera
	if not camera then
		return 0, 0
	end
	local way = at.root.CFrame:VectorToObjectSpace(camera.CFrame.LookVector)
	local yaw, pitch = HeadLook.aim(way.X, way.Y, way.Z)
	if remote then
		local y, p = HeadLook.tell(said, yaw, pitch, os.clock())
		if y and p then
			remote:FireServer(y, p)
		end
	end
	return yaw, pitch
end

-- of something that may lie on its back or belly, where a yaw means nothing
local function yawOf(cf: CFrame): number
	local z = cf.ZVector
	return if z.X * z.X + z.Z * z.Z > 0.1 then math.atan2(z.X, z.Z) else 0
end

Body6.layer("BodyLook", function(at: Body6.Layer, pose)
	local state, dt = at.state, at.dt
	local camera = workspace.CurrentCamera
	if not at.mine and camera and (camera.CFrame.Position - at.root.Position).Magnitude > FAR then
		state.share = 0
		return
	end
	local yaw, pitch = goal(at)
	if not state.yaw then
		state.yaw, state.pitch, state.yawSpeed, state.pitchSpeed, state.share = yaw, pitch, 0, 0, 0
	end
	local stiff = if at.mine then MINE else THEIRS
	state.yaw, state.yawSpeed = HeadLook.spring(state.yaw, state.yawSpeed, yaw, stiff, dt)
	state.pitch, state.pitchSpeed = HeadLook.spring(state.pitch, state.pitchSpeed, pitch, stiff, dt)

	local dead = at.hum ~= nil and at.hum.Health <= 0
	local want = if dead or at.char:GetAttribute("Finisher") == true then 0 else HeadLook.share(at.kind, at.pace)
	state.share += (want - state.share) * (1 - math.exp(-dt * 9))
	local share = state.share
	if share < 0.01 then
		return
	end
	local cf = pose.cf
	local torso = cf.Torso
	local head = torso * cf.Head
	yaw, pitch = HeadLook.within(state.yaw, yawOf(head), yawOf(torso)) * share, state.pitch * share
	if math.abs(yaw) < 0.002 and math.abs(pitch) < 0.002 then
		return
	end

	-- a chest that lies or leans far forward stays with its clip
	local chest = HeadLook.chest(yaw) * (1 - at.pace) * math.clamp((torso.YVector.Y - 0.7) * 5, 0, 1)
	if math.abs(chest) > 0.001 then
		local turned = CFrame.new(torso.Position) * CFrame.Angles(0, chest, 0) * torso.Rotation
		local right, left = torso * cf.RL * Vector3.new(0, -1, 0), torso * cf.LL * Vector3.new(0, -1, 0)
		Body6.turn(pose, turned, 0)
		cf.RL = BodyFeet.leg(cf.RL, torso, turned, 1, right, 0)
		cf.LL = BodyFeet.leg(cf.LL, torso, turned, -1, left, 0)
		torso = turned
	end
	-- round the neck, on top of what the clip does with the head
	local neck = cf.Head * Vector3.new(0, -0.5, 0)
	local looks = CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0) * head.Rotation
	cf.Head = CFrame.new(neck) * (torso.Rotation:Inverse() * looks) * CFrame.new(0, 0.5, 0)
end)

return BodyLook
