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

-- a part nobody sees that carries the light and the trails of a bolt
local function carrier(colour: Color3, size: number): Part
	local p = Fx.neon(Vector3.one * 0.2, CFrame.identity, colour)
	Fx.soft(p, colour, size)
	return p
end

type Maker = (big: number) -> ({ Piece }, Vector3, (Vector3, CFrame) -> ())
local MAKERS: { [string]: Maker } = {}

function MAKERS.water(big)
	local core = carrier(DEEP:Lerp(FOAM, 0.3), 1.4 * big)
	trail(core, SMOKE, FOAM, DEEP, 1.6 * big, 60, 0.5)
	trail(core, SPARK, Color3.new(1, 1, 1), FOAM, 0.8 * big, 26, 1)
	return { { part = core, offset = CFrame.identity } },
		Vector3.new(0, 0, 9),
		function(at)
			Fx.contact(at, FOAM, 4 * big)
			Fx.splash(at, DEEP:Lerp(FOAM, 0.4), 4 * big, 0.4)
			local up = CFrame.lookAlong(at, Vector3.new(0.01, 1, 0))
			Fx.fling(up, "drop", FOAM, math.floor(10 * big), 3.6 * big, 0.45, 75, 0.55)
		end
end

-- a crescent torn out of the night
function MAKERS.dark(big)
	local heart = carrier(VIOLET, 1.6 * big)
	trail(heart, SMOKE, VIOLET, NIGHT, 2.2 * big, 70, 0)
	trail(heart, SPARK, VIOLET, VIOLET, 0.9 * big, 20, 1)
	return { { part = heart, offset = CFrame.identity } },
		Vector3.new(0, 16, 0),
		function(at, frame)
			-- pulled in first, then let go
			for i = 1, 8 do
				local dir = CFrame.new(at) * CFrame.Angles(math.rad(i * 77), math.rad(i * 139), 0)
				Fx.line((dir * CFrame.new(0, 0, -3.4 * big)).Position, at, 0.5, VIOLET, 0.24)
			end
			Fx.contact(at, VIOLET, 4 * big)
			Fx.dust(at, 4.5 * big, NIGHT, 0.4, 5)
			Fx.arc(CFrame.new(at) * frame.Rotation * CFrame.new(0, 0, 2), 3.6 * big, 35, VIOLET, 1.2 * big, nil, 0.3)
			Fx.arc(CFrame.new(at) * frame.Rotation * CFrame.new(0, 0, 2), 3.6 * big, -35, VIOLET, 1.2 * big, nil, 0.3)
		end
end

function MAKERS.note(big)
	count += 1
	local colour = NOTES[count % #NOTES + 1]
	local head = carrier(colour, 0.8 * big)
	local note = Fx.mesh("fx_note", CFrame.identity, big, colour, Enum.Material.SmoothPlastic)
	local pieces = { { part = head :: BasePart, offset = CFrame.identity } }
	if note then
		table.insert(pieces, { part = note, offset = CFrame.new(0, -0.6 * big, 0) })
	end
	trail(head, SPARK, Color3.new(1, 1, 1), colour, 1.3 * big, 46, 1)
	return pieces,
		Vector3.new(0, 7, 0),
		function(at)
			Fx.contact(at, colour, 4.5 * big)
			Fx.sparks(at, colour, math.floor(14 * big), 18)
		end
end

-- out of a staff or a lute without magic in it: a push of air, pale dust and no light
function MAKERS.air(big)
	local head = Fx.neon(Vector3.one * 0.2, CFrame.identity, WIND)
	head.Transparency = 1
	trail(head, SMOKE, WIND, WIND, 1.2 * big, 36, 0)
	return { { part = head, offset = CFrame.identity } }, Vector3.zero, function(at)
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
