--!strict
-- hears every foot that is set down and every body that lands, from where the parts really are after the pose of this
-- frame: yours, the other players', the townsfolk's and the enemies' that walk on two feet. What is heard and thrown up
-- depends on the ground (Data/SoundMap.GROUND, Rules/Footfall, StepFx)
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Footfall = require(Shared.Rules.Footfall)
local Stand = require(Shared.Rules.Stand)
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local ShoulderCamera = require(script.Parent:WaitForChild("ShoulderCamera"))
local StepFx = require(script.Parent:WaitForChild("StepFx"))

local me = Players.LocalPlayer
local FAR = 45
-- a sole may be this much over what it stands on, those who float are higher and stay silent. A foot that stopped above
-- the level of the root has to be right on something
local OVER, CLOSE = 0.45, 0.16
-- in the air this long he lands, and right after it his feet are part of the landing
local AIR, QUIET = 0.12, 0.14
-- how fast somebody else has to come down to be heard landing: on stairs they fall a little all the time
local FELL = 22
local FLAT, UP = Vector3.new(1, 0, 1), Vector3.yAxis
local SIDES = { { "LeftFoot", "Left Leg" }, { "RightFoot", "Right Leg" } }

type Body = {
	char: Instance,
	parts: { BasePart },
	feet: { Footfall.Foot },
	air: number,
	down: number,
	quiet: number,
	low: any,
	-- seconds in which his feet find their level again
	settle: number,
	-- for those who are carried along by their CFrame and have no velocity
	last: Vector3,
	velocity: Vector3,
	frame: number,
}

local Steps = {}
local bodies: { [Instance]: Body } = {}
local frame = 0

local function partsOf(char: Instance): { BasePart }
	local out = {}
	for _, names in SIDES do
		local part = char:FindFirstChild(names[1]) or char:FindFirstChild(names[2])
		if part and part:IsA("BasePart") then
			table.insert(out, part)
		end
	end
	return out
end

local function bodyOf(char: Instance, at: Vector3): Body
	local body = bodies[char]
	if not body then
		body = {
			char = char,
			parts = partsOf(char),
			feet = { Footfall.foot(), Footfall.foot() },
			air = 0,
			down = 0,
			quiet = 0,
			low = nil,
			settle = 0,
			last = at,
			velocity = Vector3.zero,
			frame = frame,
		}
		bodies[char] = body
	elseif #body.parts < 2 or not body.parts[1].Parent or not body.parts[2].Parent then
		body.parts = partsOf(char)
	end
	-- somebody who was too far away for a while begins anew
	if frame - body.frame > 1 then
		body.last, body.velocity, body.air = at, Vector3.zero, 0
		body.feet = { Footfall.foot(), Footfall.foot() }
	end
	body.frame = frame
	return body
end

-- how fast somebody without a velocity of his own is
local function goes(body: Body, at: Vector3, dt: number)
	body.velocity = body.velocity:Lerp((at - body.last) / math.max(dt, 1e-3), math.min(1, dt * 10))
	body.last = at
end

local function sole(part: BasePart): number
	local cf, size = part.CFrame, part.Size
	return Footfall.sole(cf.Position.Y, size.X / 2, size.Y / 2, size.Z / 2, cf.XVector.Y, cf.YVector.Y, cf.ZVector.Y)
end

export type Who = { mine: boolean, soft: boolean, loud: number, pitch: number }

-- level: the height of the ground his root stands on
local function foot(part: BasePart, state: Footfall.Foot, level: number, velocity: Vector3, who: Who, dt: number)
	local low = sole(part)
	local what = Footfall.feel(state, low - level, dt)
	if not what then
		return
	end
	local speed = (velocity * FLAT).Magnitude
	local volume = Footfall.volume(speed, who.soft)
	if volume <= 0 then
		return
	end
	local at = part.Position
	local top = math.max(low, level) + 2.5
	local floor = StepFx.floor(Vector3.new(at.X, top, at.Z), top - low + OVER)
	if not floor or (what == "stair" and math.abs(low - floor.at.Y) > CLOSE) then
		return
	elseif what == "stair" then
		Footfall.set(state)
	end
	Sfx.play("step", {
		at = if who.mine then nil else floor.at,
		ground = floor.ground,
		volume = volume * who.loud,
		pitch = Footfall.pitch(speed, who.soft) * who.pitch,
	})
	local kick = Footfall.kick(floor.ground, speed, who.soft)
	if kick then
		StepFx.step(floor, velocity, kick)
	end
end

-- a body that comes down on its feet. down: how fast, above 0. long: it was a real fall
function Steps.land(root: BasePart, stand: number, down: number, long: boolean, mine: boolean)
	local floor = StepFx.floor(root.Position, stand + 1.5)
	if not floor then
		return
	end
	local landing = Footfall.land(floor.ground, down, long)
	Sfx.play(if landing.hard then "land_hard" else "land", {
		at = if mine then nil else floor.at,
		ground = floor.ground,
		volume = landing.volume,
		pitch = landing.pitch,
	})
	StepFx.land(floor, root.AssemblyLinearVelocity, landing)
	if mine and landing.trauma > 0 and not ShoulderCamera.steady() then
		ShoulderCamera.trauma(landing.trauma)
	end
end

local MINE: Who = { mine = true, soft = false, loud = 0.6, pitch = 1 }
local OTHER: Who = { mine = false, soft = false, loud = 0.8, pitch = 1 }
local TOWN: Who = { mine = false, soft = false, loud = 0.6, pitch = 1 }
local MOB: Who = { mine = false, soft = false, loud = 0.9, pitch = 0.9 }

local BORNE = {
	[Enum.HumanoidStateType.Climbing] = true,
	[Enum.HumanoidStateType.Swimming] = true,
	[Enum.HumanoidStateType.Seated] = true,
	[Enum.HumanoidStateType.Dead] = true,
}

local function walker(char: Model, root: BasePart, hum: Humanoid, mine: boolean, dt: number)
	local body = bodyOf(char, root.Position)
	local state = hum:GetState()
	if BORNE[state] or hum.Health <= 0 or #body.parts < 2 then
		body.air, body.down = 0, 0
		return
	end
	local velocity = root.AssemblyLinearVelocity
	local stand = Stand.of(hum, root)
	local flying = state == Enum.HumanoidStateType.Freefall or state == Enum.HumanoidStateType.Jumping
	if flying then
		if body.air == 0 and velocity.Y > 20 and not mine then
			StepFx.puff(root.Position - UP * stand)
		end
		body.air += dt
		body.down = math.max(-velocity.Y, body.down * 0.9)
		if body.air > AIR then
			return
		end
	elseif body.air > 0 then
		if body.air > AIR then
			body.quiet = QUIET
			body.feet[1], body.feet[2] = Footfall.foot(), Footfall.foot()
			-- your own is told by Movement, which knows better
			if not mine and body.down > FELL then
				Steps.land(root, stand, body.down, body.air > 0.3, false)
			end
		end
		body.air, body.down = 0, 0
	end
	local low = char:GetAttribute("Low")
	if low ~= body.low then
		-- crouching moves the root towards the feet, and of others nobody here knows how far
		body.low, body.settle = low, 0.4
	end
	if body.settle > 0 then
		body.settle -= dt
		body.feet[1].low, body.feet[2].low = math.huge, math.huge
	end
	body.quiet -= dt
	if body.quiet > 0 then
		return
	end
	local who = if mine then MINE else OTHER
	who.soft = low ~= nil
	local level = root.Position.Y - stand
	for i, part in body.parts do
		foot(part, body.feet[i], level, velocity, who, dt)
	end
end

-- the townsfolk near the camera, looked for now and then
local town: { { model: Model, root: BasePart, lift: number } } = {}
local lookAt = 0
local function lookRound(eye: Vector3)
	table.clear(town)
	local folder = workspace:FindFirstChild("Townsfolk")
	for _, model in if folder then folder:GetChildren() else {} do
		local root = model:FindFirstChild("HumanoidRootPart")
		if model:IsA("Model") and root and root:IsA("BasePart") and (root.Position - eye).Magnitude < FAR then
			local lift = model:GetAttribute("Lift")
			table.insert(town, { model = model, root = root, lift = if type(lift) == "number" then lift else 3 })
		end
	end
	for char, body in bodies do
		if frame - body.frame > 600 then
			bodies[char] = nil
		end
	end
end

local function townsman(model: Model, root: BasePart, lift: number, dt: number)
	local at = root.Position
	local body = bodyOf(model, at)
	goes(body, at, dt)
	for i, part in body.parts do
		foot(part, body.feet[i], at.Y - lift, body.velocity, TOWN, dt)
	end
end

-- an enemy on its feet, or on its hind ones (MobBeats). level: the height of the ground under it
function Steps.mob(key: Instance, left: BasePart, right: BasePart, level: number, dt: number)
	local at = (left.Position + right.Position) / 2
	if (at - workspace.CurrentCamera.CFrame.Position).Magnitude > FAR then
		return
	end
	local body = bodyOf(key, at)
	goes(body, at, dt)
	foot(left, body.feet[1], level, body.velocity, MOB, dt)
	foot(right, body.feet[2], level, body.velocity, MOB, dt)
end

local started = false
function Steps.start()
	if started then
		return
	end
	started = true
	Players.PlayerRemoving:Connect(function(player)
		if player.Character then
			bodies[player.Character] = nil
		end
	end)
	RunService.PostSimulation:Connect(function(dt)
		frame += 1
		local eye = workspace.CurrentCamera.CFrame.Position
		for _, player in Players:GetPlayers() do
			local char = player.Character
			local root = char and char:FindFirstChild("HumanoidRootPart")
			local hum = char and char:FindFirstChildOfClass("Humanoid")
			if char and hum and root and root:IsA("BasePart") and (root.Position - eye).Magnitude < FAR then
				walker(char, root, hum, player == me, dt)
			end
		end
		local now = os.clock()
		if now >= lookAt then
			lookAt = now + 0.5
			lookRound(eye)
		end
		for _, one in town do
			if one.root.Parent then
				townsman(one.model, one.root, one.lift, dt)
			end
		end
	end)
end

return Steps
