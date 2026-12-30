--!strict
-- what the magic weapons throw: water, darkness and music, flying to an enemy and bursting there
-- only the drawing lives here, the server works out the same flight for itself
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Moves = require(Shared.Data.Moves)
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local DEEP, FOAM = Color3.fromRGB(34, 116, 236), Color3.fromRGB(190, 240, 255)
local NIGHT, VIOLET = Color3.fromRGB(26, 8, 44), Color3.fromRGB(150, 60, 240)
local NOTES = {
	Color3.fromRGB(255, 110, 186),
	Color3.fromRGB(255, 200, 80),
	Color3.fromRGB(110, 214, 255),
	Color3.fromRGB(168, 126, 255),
}
local WIND = Color3.fromRGB(232, 238, 240)
local BALL = Enum.PartType.Ball

type Piece = { part: BasePart, offset: CFrame }
type Flight = {
	pieces: { Piece },
	start: Vector3,
	goal: Vector3,
	target: BasePart?,
	time: number,
	age: number,
	spin: Vector3,
	-- how far the path bows sideways and up
	bow: Vector3,
	land: (Vector3, CFrame) -> (),
}

local Bolts = {}
local flights: { Flight } = {}
local count = 0

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

local function trail(
	parent: BasePart,
	texture: string,
	from: Color3,
	to: Color3,
	size: number,
	rate: number,
	glow: number
)
	local e = Instance.new("ParticleEmitter")
	e.Texture = texture
	e.Color = ColorSequence.new(from, to)
	e.LightEmission, e.LightInfluence = glow, 0
	e.Size = NumberSequence.new(size, 0)
	e.Transparency = NumberSequence.new(0.35, 1)
	e.Lifetime = NumberRange.new(0.25, 0.5)
	e.Speed = NumberRange.new(0, 2)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-120, 120)
	e.Rate = rate
	e.Parent = parent
end

local function hoop(at: CFrame, radius: number, colour: Color3, time: number)
	for i = 1, 18 do
		local spoke = at * CFrame.Angles(0, 0, math.rad(i * 20))
		local p = Fx.neon(Vector3.new(radius * 0.12, 0.16, 0.16), spoke * CFrame.new(0, radius * 0.25, 0), colour)
		Fx.fade(p, time, {
			CFrame = spoke * CFrame.new(0, radius, 0),
			Size = Vector3.new(radius * 0.36, 0.03, 0.03),
		})
	end
end

type Maker = (big: number) -> ({ Piece }, Vector3, (Vector3, CFrame) -> ())
local MAKERS: { [string]: Maker } = {}

function MAKERS.water(big)
	local pieces = {}
	local core = Fx.neon(Vector3.one * 1.1 * big, CFrame.identity, DEEP, BALL)
	core.Transparency = 0.1
	local shell = Fx.neon(Vector3.one * 1.7 * big, CFrame.identity, FOAM, BALL)
	shell.Transparency = 0.72
	trail(core, SMOKE, FOAM, DEEP, 1.6 * big, 60, 0.5)
	trail(core, SPARK, Color3.new(1, 1, 1), FOAM, 0.8 * big, 26, 1)
	table.insert(pieces, { part = core, offset = CFrame.identity })
	table.insert(pieces, { part = shell, offset = CFrame.identity })
	for i = 1, 3 do
		local drop = Fx.neon(Vector3.one * 0.42 * big, CFrame.identity, FOAM, BALL)
		local offset = CFrame.Angles(0, 0, math.rad(i * 120)) * CFrame.new(0, 1.25 * big, 0)
		table.insert(pieces, { part = drop, offset = offset })
	end
	return pieces,
		Vector3.new(0, 0, 9),
		function(at)
			Fx.burstStar(at, 5 * big, FOAM, 0.1)
			Fx.dust(at, 4.5 * big, FOAM, 0.4, 6)
			for _ = 1, math.floor(12 * big) do
				local size = between(0.25, 0.6)
				local drop =
					Fx.neon(Vector3.one * size, CFrame.new(at), if math.random() < 0.5 then FOAM else DEEP, BALL)
				local out = Vector3.new(between(-1, 1), between(0.2, 1.3), between(-1, 1)) * 3.6 * big
				Fx.fade(drop, between(0.35, 0.65), { CFrame = CFrame.new(at + out), Size = Vector3.one * 0.08 })
			end
		end
end

-- a crescent torn out of the night
function MAKERS.dark(big)
	local pieces = {}
	local heart = Fx.neon(Vector3.one * 0.9 * big, CFrame.identity, NIGHT, BALL)
	heart.Material = Enum.Material.SmoothPlastic
	trail(heart, SMOKE, VIOLET, NIGHT, 2.2 * big, 70, 0)
	trail(heart, SPARK, VIOLET, VIOLET, 0.9 * big, 20, 1)
	table.insert(pieces, { part = heart, offset = CFrame.identity })
	for i = -4, 4 do
		local thick = math.cos(i / 4.6 * math.pi / 2)
		local turn = CFrame.Angles(0, math.rad(i * 19), 0) * CFrame.new(0, 0, -1.7 * big)
		local blade = Fx.neon(Vector3.new(0.66 * big, 0.14, 0.95 * big * thick), CFrame.identity, VIOLET)
		local edge = Fx.neon(Vector3.new(0.66 * big, 0.16, 0.22 * big * thick), CFrame.identity, Fx.PALE)
		table.insert(pieces, { part = blade, offset = turn })
		table.insert(pieces, { part = edge, offset = turn * CFrame.new(0, 0, -0.46 * big * thick) })
	end
	return pieces,
		Vector3.new(0, 16, 0),
		function(at, frame)
			-- pulled in first, then let go
			for i = 1, 14 do
				local dir = CFrame.new(at) * CFrame.Angles(math.rad(i * 77), math.rad(i * 139), 0)
				local shard = Fx.neon(Vector3.new(0.12, 0.12, 1.8 * big), dir * CFrame.new(0, 0, -3.4 * big), VIOLET)
				Fx.fade(shard, 0.28, { CFrame = dir, Size = Vector3.new(0.02, 0.02, 0.3) })
			end
			Fx.burstStar(at, 4.6 * big, VIOLET, 0.1)
			Fx.dust(at, 4.5 * big, NIGHT, 0.5, 7)
			Fx.arc(CFrame.new(at) * frame.Rotation * CFrame.new(0, 0, 2), 3.6 * big, 35, VIOLET, 1.2 * big, nil, 0.35)
			Fx.arc(CFrame.new(at) * frame.Rotation * CFrame.new(0, 0, 2), 3.6 * big, -35, VIOLET, 1.2 * big, nil, 0.35)
			Fx.sparks(at, VIOLET, math.floor(16 * big), 20)
		end
end

function MAKERS.note(big)
	count += 1
	local colour = NOTES[count % #NOTES + 1]
	local head = Fx.neon(Vector3.new(1.15, 0.85, 0.5) * big, CFrame.identity, colour, BALL)
	head.Size = Vector3.one * 0.95 * big
	local stem = Fx.neon(Vector3.new(0.2, 1.9, 0.2) * big, CFrame.identity, colour)
	local flag = Fx.neon(Vector3.new(0.85, 0.26, 0.2) * big, CFrame.identity, Fx.PALE)
	trail(head, SPARK, Color3.new(1, 1, 1), colour, 1.3 * big, 46, 1)
	return {
		{ part = head, offset = CFrame.new(0, -0.6 * big, 0) },
		{ part = stem, offset = CFrame.new(0.4 * big, 0.35 * big, 0) },
		{ part = flag, offset = CFrame.new(0.74 * big, 1.1 * big, 0) * CFrame.Angles(0, 0, -0.6) },
	},
		Vector3.new(0, 7, 0),
		function(at, frame)
			local face = CFrame.new(at) * frame.Rotation
			hoop(face, 2.4 * big, colour, 0.35)
			task.delay(0.07, hoop, face, 3.8 * big, NOTES[(count + 1) % #NOTES + 1], 0.4)
			Fx.sparks(at, colour, math.floor(18 * big), 18)
		end
end

-- out of a staff or a lute without magic in it: a push of air, seen only by its pale rim
function MAKERS.air(big)
	local pieces = {}
	for i = -3, 3 do
		local thick = math.cos(i / 3.8 * math.pi / 2)
		local rim = Fx.neon(Vector3.new(0.62 * big, 0.07, 0.24 * big * thick), CFrame.identity, WIND)
		rim.Material, rim.Transparency = Enum.Material.SmoothPlastic, 0.55
		table.insert(
			pieces,
			{ part = rim, offset = CFrame.Angles(0, math.rad(i * 20), 0) * CFrame.new(0, 0, -1.5 * big) }
		)
	end
	trail(pieces[4].part, SMOKE, WIND, WIND, 0.9 * big, 24, 0)
	return pieces, Vector3.zero, function(at)
		Fx.sparks(at, WIND, 8, 16)
	end
end

-- flies from the caster to the target, or straight ahead until it runs out. tip: where the weapon lets go of it
function Bolts.fire(bolt: Moves.Bolt, from: CFrame, target: BasePart?, reach: number, tip: Vector3?, plain: boolean?)
	local big = math.max(1, bolt.splash / 5.15)
	local pieces, spin, land = MAKERS[if plain then "air" else bolt.look](big)
	local start = tip or (from * CFrame.new(0.4, 0.4, -2.2)).Position
	local goal = if target then target.Position else (from * CFrame.new(0, 0.4, -reach)).Position
	count += 1
	local side = if count % 2 == 0 then 1 else -1
	local far = (goal - start).Magnitude
	table.insert(flights, {
		pieces = pieces,
		start = start,
		goal = goal,
		target = target,
		time = math.max(0.05, (goal - from.Position).Magnitude / bolt.speed),
		age = 0,
		spin = spin,
		bow = from:VectorToWorldSpace(Vector3.new(side * 0.09, 0.06, 0)) * far,
		land = land,
	})
end

RunService.PreRender:Connect(function(dt: number)
	for i = #flights, 1, -1 do
		local flight = flights[i]
		flight.age += dt
		local target = flight.target
		if target and target.Parent then
			flight.goal = target.Position
		end
		local x = math.min(1, flight.age / flight.time)
		local straight = flight.goal - flight.start
		local at = flight.start + straight * x + flight.bow * math.sin(x * math.pi)
		local way = straight + flight.bow * math.cos(x * math.pi) * math.pi
		local frame = CFrame.lookAt(at, at + (if way.Magnitude > 0.01 then way else Vector3.zAxis))
		local turn = flight.spin * flight.age
		local body = frame * CFrame.Angles(turn.X, turn.Y, turn.Z)
		for _, piece in flight.pieces do
			piece.part.CFrame = body * piece.offset
		end
		if x >= 1 then
			table.remove(flights, i)
			for _, piece in flight.pieces do
				for _, d in piece.part:GetChildren() do
					if d:IsA("ParticleEmitter") then
						d.Enabled = false
					end
				end
				piece.part.Transparency = 1
				Debris:AddItem(piece.part, 0.5)
			end
			flight.land(at, frame)
		end
	end
end)

return Bolts
