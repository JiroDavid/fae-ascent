--!strict
-- the weight of the block body: it tilts into setting off, braking and curves, goes a little too far and settles.
-- Worked out in the space of the world, so turning the camera does not swing the tilt round
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Lean = require(Shared.Rules.Lean)
local Body6 = require(script.Parent:WaitForChild("Body6"))

local FAR = 80
local UP, STRAIGHT = Vector3.new(0, 1, 0), CFrame.new()
local QUICK, DAMP = 18, 0.7
-- he tilts round this point below his hips, so they swing out a little the other way
local PIVOT = Vector3.new(0, -2, 0)
-- how much of the tilt the head does not take part in
local LEVEL = 0.7
-- faster than this he was put somewhere else
local JUMPED = 140

local SHARE: { [string]: number } = { ground = 1, cast = 0.12, roll = 0, other = 0.15 }
-- the movement clips where his own legs carry him; on a wall, in the water or on a ladder nothing tilts
local FREE = { "jump", "land", "fall", "rise", "dash", "sprint", "turn", "crouch" }
local shares: { [string]: number } = {}
local function shareOf(kind: string, clip: string?): number
	if kind ~= "play" or not clip then
		return SHARE[kind] or 0
	end
	local share = shares[clip]
	if not share then
		share = 0
		for _, name in FREE do
			if string.find(clip, name, 1, true) then
				share = 0.5
			end
		end
		shares[clip] = share
	end
	return share
end

-- the shortest turn from one way to another
local function between(from: Vector3, to: Vector3): CFrame
	local axis = from:Cross(to)
	if axis.Magnitude < 1e-5 then
		return CFrame.identity
	end
	return CFrame.fromAxisAngle(axis.Unit, math.atan2(axis.Magnitude, from:Dot(to)))
end

local function tilt(pose: Body6.Pose, turn: CFrame, planted: boolean)
	local cf = pose.cf
	local before = cf.Torso
	local whole = CFrame.new(PIVOT) * turn * CFrame.new(-PIVOT)
	local torso = whole * before
	if planted then
		for name, side in { RL = 1, LL = -1 } do
			local old = before * cf[name]
			local new = torso * Body6.leg(torso, side, CFrame.new(old * Vector3.new(0, -1, 0)), 1)
			local block = between(old.YVector, new.YVector) * old.Rotation + new.Position
			cf[name] = torso:ToObjectSpace(block)
		end
	end
	for name, held in pose.hold do
		if held == "N" and cf[name] then
			cf[name] = whole * cf[name]
		end
	end
	local head = cf.Head
	local neck = head * Vector3.new(0, -0.5, 0)
	local level = STRAIGHT:Lerp(turn:Inverse(), LEVEL)
	cf.Head = CFrame.new(neck)
		* (before.Rotation:Inverse() * level * before.Rotation)
		* head.Rotation
		* CFrame.new(0, 0.5, 0)
	cf.Torso = torso
end

Body6.layer("BodyLean", function(at: Body6.Layer, pose: Body6.Pose)
	local s, dt = at.state, at.dt
	local camera = workspace.CurrentCamera
	if dt <= 0 or not camera or (camera.CFrame.Position - at.root.Position).Magnitude > FAR then
		s.oldX = nil
		return
	end
	local velocity = at.root.AssemblyLinearVelocity
	local x, z = velocity.X, velocity.Z
	if not s.oldX or at.kind == "roll" or x * x + z * z > JUMPED * JUMPED then
		if not s.oldX then
			s.x, s.z, s.speedX, s.speedZ, s.share = 0, 0, 0, 0, 0
		end
		s.oldX, s.oldZ, s.usedX, s.usedZ = x, z, 0, 0
	end
	s.oldX, s.usedX = Lean.remember(s.oldX, s.usedX, x, dt)
	s.oldZ, s.usedZ = Lean.remember(s.oldZ, s.usedZ, z, dt)
	local goalX, goalZ = Lean.target(x, z, s.oldX, s.oldZ)
	s.x, s.speedX = Lean.spring(s.x, s.speedX, goalX, QUICK, DAMP, dt)
	s.z, s.speedZ = Lean.spring(s.z, s.speedZ, goalZ, QUICK, DAMP, dt)
	local share = shareOf(at.kind, at.clip)
	-- a roll and a blow take over at once, giving the tilt back takes its time
	s.share += (share - s.share) * (1 - math.exp(-dt * (if share < s.share then 40 else 12)))

	local way = at.root.CFrame:VectorToObjectSpace(Vector3.new(s.x, 0, s.z)) * s.share
	local angle = way.Magnitude
	if angle < 0.003 then
		return
	end
	local turn = CFrame.fromAxisAngle(UP:Cross(way).Unit, angle)
	local hum = at.hum
	tilt(pose, turn, not hum or hum.FloorMaterial ~= Enum.Material.Air)
end)

return {}
