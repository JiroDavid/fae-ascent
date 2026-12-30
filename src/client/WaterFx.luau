--!strict
-- a block body in the water, your own and everybody else's: it turns into the way it swims, up and down too, and lies in the
-- surface; splashes when he goes in and comes out, rings where a hand goes in, bubbles from the mouth and the hands under
-- water. Under water the world sounds dull. Act (swim, tread, dive) says that somebody swims, the clip that Body6 plays
-- tells it here
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Swim = require(Shared.Rules.Swim)
local Body6 = require(script.Parent:WaitForChild("Body6"))
local Sfx = require(script.Parent:WaitForChild("Sfx"))
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local WaterFx = {}

local player = Players.LocalPlayer
local UP = Vector3.yAxis
local FAR = 80
-- how quickly he turns into his way, and leans into a curve
local TURN, BANK, MOST = 7, 0.12, 0.45
-- how far under the surface the middle of the torso lies, swimming and treading
local LIES: { [string]: number } = { move_swim = 0.3, move_tread = 0.75 }
local WET = { move_swim = true, move_tread = true, move_dive = true }
-- seconds between two looks for the surface, between two rings of somebody who stays, and out of the water before it counts
local LOOK, IDLES, OUT = 0.12, 1.1, 0.25
local WHITE, FOAM = Color3.new(1, 1, 1), Color3.fromRGB(214, 236, 246)

---------------------------------------------------------------- the water

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { workspace.Terrain }
params.IgnoreWater = false

local function sunk(at: Vector3): boolean
	-- a body can be sent to a place that is none, and ReadVoxels throws there
	if not (at.Magnitude < 1e5) then
		return false
	end
	local cell = Vector3.new(at.X // 4, at.Y // 4, at.Z // 4) * 4
	local materials, share = workspace.Terrain:ReadVoxels(Region3.new(cell, cell + Vector3.new(4, 4, 4)), 4)
	return materials[1][1][1] == Enum.Material.Water and share[1][1][1] >= 0.5
end

-- height of the surface near a point. Nothing when there is none within reach: far below it, or no water at all
local REACH = 7
local function surface(at: Vector3): number?
	local hit = workspace:Raycast(at + UP * REACH, UP * -2 * REACH, params)
	return if hit and hit.Material == Enum.Material.Water then hit.Position.Y else nil
end

-- is somebody who swims here under water
function WaterFx.under(at: Vector3, was: boolean): boolean
	local top = surface(at)
	return Swim.under(top and top - at.Y, was)
end

---------------------------------------------------------------- what it is made of

type Wet = {
	folder: { Attachment },
	top: Attachment,
	hands: { Attachment },
	mouth: Attachment,
	ring: ParticleEmitter,
	drops: ParticleEmitter,
	foam: ParticleEmitter,
	streams: { ParticleEmitter },
	breath: ParticleEmitter,
	at: Vector3,
	seen: number,
	-- height of the surface, and whether he is under it
	level: number?,
	deep: boolean,
	dipped: { boolean },
	idled: number,
	pulled: boolean,
	breathed: number,
}
local wets: { [Model]: Wet } = {}

local function shown(): boolean
	return player:GetAttribute("Effects") ~= false
end

local function spot(name: string): Attachment
	local at = Instance.new("Attachment")
	at.Name = name
	at.Parent = workspace.Terrain
	return at
end

local function emitter(parent: Attachment, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.LightInfluence, e.Rate, e.Rotation = 1, 0, NumberRange.new(0, 360)
	for name, value in props do
		(e :: any)[name] = value
	end
	e.Parent = parent
	return e
end

local function fade(from: number, to: number): NumberSequence
	return NumberSequence.new(from, to)
end

-- a thin ring is a bubble when it is small, and a ripple when it lies on the water
local function bubbles(parent: Attachment, size: number): ParticleEmitter
	return emitter(parent, {
		Name = "Bubbles",
		Texture = Fx.TEX.ring,
		Color = ColorSequence.new(FOAM),
		Size = fade(size * 0.6, size),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.15),
			NumberSequenceKeypoint.new(0.8, 0.35),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Lifetime = NumberRange.new(0.5, 1),
		Speed = NumberRange.new(0.4, 1.6),
		SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, 5, 0),
		Drag = 1.5,
		LightEmission = 0.3,
	})
end

local function make(at: Vector3): Wet
	local top, mouth = spot("WaterTop"), spot("WaterMouth")
	local hands = { spot("WaterHand"), spot("WaterHand") }
	return {
		folder = { top, mouth, hands[1], hands[2] },
		top = top,
		hands = hands,
		mouth = mouth,
		ring = emitter(top, {
			Name = "Ring",
			Texture = Fx.TEX.ring,
			Color = ColorSequence.new(FOAM),
			Size = fade(0.8, 6),
			Transparency = fade(0.55, 1),
			Lifetime = NumberRange.new(0.9, 1.3),
			-- it lies flat because it looks along the way it hardly moves
			Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
			Speed = NumberRange.new(0.02),
			SpreadAngle = Vector2.zero,
		}),
		drops = emitter(top, {
			Name = "Drops",
			Texture = Fx.TEX.spark,
			Color = ColorSequence.new(WHITE, FOAM),
			Size = fade(0.4, 0.12),
			Transparency = fade(0.1, 0.7),
			Lifetime = NumberRange.new(0.4, 0.75),
			Speed = NumberRange.new(13, 25),
			SpreadAngle = Vector2.new(30, 30),
			Acceleration = Vector3.new(0, -80, 0),
		}),
		foam = emitter(top, {
			Name = "Foam",
			Texture = "rbxasset://textures/particles/smoke_main.dds",
			Color = ColorSequence.new(WHITE, FOAM),
			Size = fade(1, 3.2),
			Transparency = fade(0.5, 1),
			Lifetime = NumberRange.new(0.35, 0.6),
			Speed = NumberRange.new(3, 8),
			SpreadAngle = Vector2.new(70, 70),
			Drag = 4,
		}),
		streams = { bubbles(hands[1], 0.22), bubbles(hands[2], 0.22) },
		breath = bubbles(mouth, 0.34),
		at = at,
		seen = os.clock(),
		level = nil,
		deep = false,
		dipped = { true, true },
		idled = os.clock(),
		pulled = false,
		breathed = 0,
	}
end

local function rings(wet: Wet, at: Vector3, level: number, drops: number)
	if shown() then
		wet.top.WorldPosition = Vector3.new(at.X, level + 0.06, at.Z)
		wet.ring:Emit(1)
		if drops > 0 then
			wet.drops:Emit(drops)
		end
	end
end

-- into the water or out of it. big: 0.25 to 1
local function splash(wet: Wet, at: Vector3, big: number, into: boolean)
	local level = wet.level or surface(at)
	if not level then
		return
	end
	Sfx.play(if into then "splash_in" else "splash_out", {
		at = Vector3.new(at.X, level, at.Z),
		volume = if into then 0.45 + 0.65 * big else 0.7,
		pitch = if into then 1.15 - 0.3 * big else 1,
	})
	if not shown() then
		return
	end
	rings(wet, at, level, math.round(26 * big))
	wet.foam:Emit(math.round(10 * big))
	if big > 0.5 then
		task.delay(0.14, function()
			wet.ring:Emit(1)
		end)
	end
end

local function done(char: Model, wet: Wet)
	wets[char] = nil
	for _, e in wet.streams do
		e.Rate = 0
	end
	wet.breath.Rate = 0
	-- what flies already comes down first
	task.delay(1.5, function()
		for _, at in wet.folder do
			at:Destroy()
		end
	end)
end

---------------------------------------------------------------- the body

local function turned(at: Body6.Layer, pose: Body6.Pose, wet: Wet, velocity: Vector3)
	local s, dt = at.state, at.dt
	local clip = at.clip or ""
	local local_ = at.root.CFrame:VectorToObjectSpace(velocity)
	local yaw, pitch = 0, 0
	if clip ~= "move_tread" and velocity.Magnitude > Swim.SLOW then
		-- on the surface the bobbing is not a dive
		yaw, pitch = Swim.heading(local_.X, local_.Y, local_.Z, if clip == "move_dive" then 1 else 0.45)
	end
	local before = s.yaw
	s.yaw = Swim.follow(s.yaw, yaw, TURN, dt)
	s.pitch += (pitch - s.pitch) * (1 - math.exp(-TURN * dt))
	-- how fast he turns in the world, the camera may turn the root under him
	local _, facing = at.root.CFrame:ToEulerAnglesYXZ()
	local turning = (facing - (s.facing or facing) + s.yaw - before + math.pi) % (2 * math.pi) - math.pi
	s.facing = facing
	local bank = if clip == "move_tread" then 0 else math.clamp(turning / dt * BANK, -MOST, MOST)
	s.bank += (bank - s.bank) * (1 - math.exp(-5 * dt))
	local lies, lift = LIES[clip], 0
	if lies and wet.level then
		lift = Swim.lift(wet.level - at.root.Position.Y, lies)
	end
	s.lift += (lift - s.lift) * (1 - math.exp(-6 * dt))
	local whole = CFrame.new(0, s.lift, 0)
		* CFrame.Angles(0, s.yaw, 0)
		* CFrame.Angles(s.pitch, 0, 0)
		* CFrame.Angles(0, 0, s.bank)
	Body6.turn(pose, whole * pose.cf.Torso, 0)
end

local function wetted(at: Body6.Layer, pose: Body6.Pose, wet: Wet, clock: number)
	local root = at.root.CFrame
	local torso = root * pose.cf.Torso
	local deep = at.clip == "move_dive"
	local level = if deep then nil else wet.level
	local seen = shown()
	for i, limb in { "RA", "LA" } do
		local hand = torso * pose.cf[limb] * Vector3.new(0, -1, 0)
		wet.hands[i].WorldPosition = hand
		local dips = level ~= nil and hand.Y < level
		if level and dips and not wet.dipped[i] and at.clip == "move_swim" then
			rings(wet, hand, level, 5)
			Sfx.play("swim_stroke", { at = hand, volume = if at.mine then 0.8 else 0.6 })
			wet.idled = clock
		end
		wet.dipped[i] = dips or level == nil
		wet.streams[i].Rate = if seen and deep
			then 14
			elseif seen and dips and level and hand.Y < level - 0.7 then 7
			else 0
	end
	local head = torso * pose.cf.Head
	wet.mouth.WorldPosition = head * Vector3.new(0, -0.3, -0.65)
	if deep then
		-- the hands pass the shoulders: that is the pull, and he breathes out with it
		local pulled = pose.cf.RA.YVector.Y > 0
		if pulled and not wet.pulled then
			Sfx.play("swim_under", { at = head.Position, volume = if at.mine then 0.8 else 0.6 })
		end
		wet.pulled = pulled
	end
	if (deep or (level and head.Y < level - 0.8)) and clock > wet.breathed then
		wet.breathed = clock + 0.9 + math.random() * 0.7
		if seen then
			wet.breath:Emit(math.random(4, 8))
		end
	end
	if level and clock - wet.idled > IDLES then
		wet.idled = clock
		rings(wet, torso.Position, level, 0)
	end
end

Body6.layer("BodyWater", function(at: Body6.Layer, pose: Body6.Pose)
	local s, clip = at.state, at.clip
	local velocity = at.root.AssemblyLinearVelocity
	-- the fall before it: the water has taken most of it by the time he swims
	s.fall = math.max(-velocity.Y, (s.fall or 0) * math.exp(-5 * at.dt))
	if not (clip and WET[clip]) or at.dt <= 0 then
		s.yaw = nil
		return
	end
	local place = at.root.Position
	if (place - workspace.CurrentCamera.CFrame.Position).Magnitude > FAR then
		s.yaw = nil
		return
	end
	local clock = os.clock()
	if not s.yaw then
		s.yaw, s.pitch, s.bank, s.lift, s.facing, s.looked = 0, 0, 0, 0, nil, 0
	end
	local wet = wets[at.char]
	if not wet then
		wet = make(place)
		wets[at.char] = wet
		wet.level = surface(place)
		splash(wet, place, Swim.splash(s.fall), true)
	end
	wet.at, wet.seen = place, clock
	if clock - s.looked > LOOK then
		s.looked, wet.level = clock, surface(place)
	end
	turned(at, pose, wet, velocity)
	wetted(at, pose, wet, clock)
end)

---------------------------------------------------------------- out of it, and the ears

local dull = false
local reverb = SoundService.AmbientReverb
local function hear()
	local char = player.Character
	local mine = char and wets[char]
	local eye = workspace.CurrentCamera.CFrame.Position
	local now = false
	if mine or dull then
		local top = surface(eye)
		now = if top then eye.Y < top - 0.2 else sunk(eye)
	end
	if now ~= dull then
		dull = now
		Sfx.dull(now)
		-- the old sounds of the place, wind and music, go through the engine's own room
		if now then
			reverb = SoundService.AmbientReverb
		end
		SoundService.AmbientReverb = if now then Enum.ReverbType.UnderWater else reverb
	end
end

local waited = 0
RunService.Heartbeat:Connect(function(dt: number)
	waited += dt
	if waited < 0.1 then
		return
	end
	waited = 0
	local clock = os.clock()
	for char, wet in wets do
		local off = clock - wet.seen
		if off <= OUT then
			continue
		end
		for _, e in wet.streams do
			e.Rate = 0
		end
		local root = char:FindFirstChild("HumanoidRootPart")
		local eye = workspace.CurrentCamera.CFrame.Position
		if
			not char:IsDescendantOf(workspace)
			or not root
			or not root:IsA("BasePart")
			or (root.Position - eye).Magnitude > FAR + 10
		then
			done(char, wet)
		elseif off > 3 or not sunk(root.Position) then
			-- a blow or a roll in the water is not a way out of it
			wet.level = surface(wet.at)
			splash(wet, root.Position, 0.45, false)
			done(char, wet)
		end
	end
	hear()
end)

return WaterFx
