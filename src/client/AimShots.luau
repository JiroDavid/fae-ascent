--!strict
-- what each race throws in aim mode, and how it looks when it leaves the hand and when it is in the enemy: a thin line
-- of light for one frame that fades, and the thing itself, which stays stuck for a moment. No race throws an arrow.
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Races = require(Shared.Data.Races)
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local AimShots = {}

-- pieces of a thing that flies along -Z: size, place, and what it is made of. "hue" is the colour of the race
type Piece = { size: Vector3, at: CFrame, colour: Color3 | string, stuff: Enum.Material, shape: Enum.PartType? }
type Thing = { pieces: { Piece }, spin: number?, sparks: number }

local NEON, STEEL, ROCK, PLAIN =
	Enum.Material.Neon, Enum.Material.Metal, Enum.Material.Slate, Enum.Material.SmoothPlastic
local BALL = Enum.PartType.Ball
local INK, PALE = Color3.fromRGB(18, 14, 30), Color3.fromRGB(244, 250, 246)

local function piece(
	x: number,
	y: number,
	z: number,
	at: CFrame,
	colour: Color3 | string,
	stuff: Enum.Material,
	shape: Enum.PartType?
): Piece
	return { size = Vector3.new(x, y, z), at = at, colour = colour, stuff = stuff, shape = shape }
end
local function turn(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

local THINGS: { [string]: Thing } = {
	-- a brand pulled out of the fire: a black crust that is open along one side
	cindren = {
		sparks = 7,
		pieces = {
			piece(0.26, 0.3, 1.5, CFrame.new(0, 0.05, 0), Color3.fromRGB(44, 32, 30), ROCK),
			piece(0.14, 0.14, 1.75, CFrame.new(0, -0.12, -0.08), "hue", NEON),
			piece(0.18, 0.2, 0.5, CFrame.new(0, 0, -0.95) * turn(0, 0, 45), "hue", NEON),
		},
	},
	-- a needle of ink with one lit edge
	umbral = {
		sparks = 4,
		pieces = {
			piece(0.1, 0.16, 2.5, CFrame.identity, INK, PLAIN),
			piece(0.03, 0.05, 2.5, CFrame.new(0, 0.1, 0), "hue", NEON),
			piece(0.32, 0.05, 0.3, CFrame.new(0, 0, 0.9) * turn(0, 45, 0), INK, PLAIN),
		},
	},
	-- a feather: a quill and two vanes that lean back
	zephyrin = {
		sparks = 4,
		pieces = {
			piece(0.06, 0.06, 2.2, CFrame.identity, PALE, NEON),
			piece(0.3, 0.03, 1.3, CFrame.new(0.17, 0, 0.3) * turn(0, -9, 14), "hue", NEON),
			piece(0.24, 0.03, 1.1, CFrame.new(-0.14, 0, 0.36) * turn(0, 9, -14), "hue", NEON),
		},
	},
	-- three nails that fly as they would tear
	felyn = {
		sparks = 6,
		pieces = {
			piece(0.09, 0.2, 1.1, CFrame.new(-0.34, 0, 0.12) * turn(10, 0, 0), "hue", NEON),
			piece(0.1, 0.24, 1.4, CFrame.new(0, 0.06, 0) * turn(10, 0, 0), PALE, NEON),
			piece(0.09, 0.2, 1.1, CFrame.new(0.34, 0, 0.12) * turn(10, 0, 0), "hue", NEON),
		},
	},
	-- a drop drawn long by its own speed
	undra = {
		sparks = 6,
		pieces = {
			piece(0.42, 0.42, 0.42, CFrame.new(0, 0, -0.5), "hue", NEON, BALL),
			piece(0.26, 0.26, 0.26, CFrame.new(0, 0, -0.05), "hue", NEON, BALL),
			piece(0.09, 0.09, 1.7, CFrame.new(0, 0, 0.4), PALE, NEON),
			piece(0.16, 0.16, 0.16, CFrame.new(0, 0, 0.75), "hue", NEON, BALL),
		},
	},
	-- a small sickle that turns over and over
	noxling = {
		sparks = 5,
		spin = 2400,
		pieces = {
			piece(0.1, 0.34, 0.75, CFrame.new(0, 0.42, -0.1) * turn(-28, 0, 0), INK, STEEL),
			piece(0.1, 0.24, 0.7, CFrame.new(0, 0.1, -0.52) * turn(-72, 0, 0), INK, STEEL),
			piece(0.04, 0.06, 0.8, CFrame.new(0, 0.6, -0.14) * turn(-28, 0, 0), "hue", NEON),
			piece(0.04, 0.06, 0.72, CFrame.new(0, 0.14, -0.66) * turn(-72, 0, 0), "hue", NEON),
			piece(0.08, 0.08, 0.7, CFrame.new(0, 0.2, 0.5) * turn(50, 0, 0), Color3.fromRGB(72, 52, 60), PLAIN),
		},
	},
	-- one note: the head flies first
	melodin = {
		sparks = 5,
		pieces = {
			piece(0.5, 0.36, 0.4, CFrame.new(0, 0, -0.55) * turn(0, 0, 18), "hue", NEON, BALL),
			piece(0.07, 0.07, 1.3, CFrame.new(0.17, 0.04, 0.08), PALE, NEON),
			piece(0.07, 0.42, 0.26, CFrame.new(0.17, -0.18, 0.6) * turn(24, 0, 0), "hue", NEON),
		},
	},
	-- a shard with a vein of amber
	terran = {
		sparks = 6,
		pieces = {
			piece(0.5, 0.46, 1.1, turn(0, 0, 20), Color3.fromRGB(112, 96, 80), ROCK),
			piece(0.3, 0.3, 0.6, CFrame.new(0, 0, -0.75) * turn(0, 0, 45), Color3.fromRGB(128, 110, 92), ROCK),
			piece(0.08, 0.5, 0.9, CFrame.new(0.05, 0, 0.05) * turn(0, 0, 20), "hue", NEON),
		},
	},
	-- a rivet, still hot at the tip
	forgekin = {
		sparks = 9,
		pieces = {
			piece(0.24, 0.24, 1.3, CFrame.identity, Color3.fromRGB(120, 128, 140), STEEL),
			piece(0.52, 0.52, 0.2, CFrame.new(0, 0, 0.7) * turn(0, 0, 45), Color3.fromRGB(150, 158, 170), STEEL),
			piece(0.2, 0.2, 0.4, CFrame.new(0, 0, -0.7) * turn(0, 0, 45), "hue", NEON),
		},
	},
}

-- how long the thing stays in the enemy, and how long the line takes to fade
local STUCK, FADE, LINE = 0.45, 0.2, 0.25

type Flying = {
	parts: { { part: Part, at: CFrame, clear: number } },
	from: Vector3,
	to: Vector3,
	target: BasePart?,
	-- where it sits on the target once it is in
	hold: CFrame?,
	time: number,
	length: number,
	spin: number,
	landed: () -> (),
}
local flying: { Flying } = {}

function AimShots.hue(race: string?): Color3
	local kin = Races[race or ""]
	local glow = kin and kin.glow
	return if glow then Color3.fromRGB(glow[1], glow[2], glow[3]) else Color3.fromRGB(150, 70, 255)
end

-- throws it from a hand to a point (on target, if there is one); landed runs when it is there
function AimShots.throw(race: string?, from: Vector3, to: Vector3, target: BasePart?, length: number, landed: () -> ())
	local way = to - from
	if way.Magnitude < 0.5 then
		landed()
		return
	end
	local hue = AimShots.hue(race)
	local thing = THINGS[race or ""] or THINGS.terran
	local parts = {}
	for i, p in thing.pieces do
		local colour = if typeof(p.colour) == "Color3" then p.colour else hue
		local part = Fx.neon(p.size, CFrame.lookAt(from, to) * p.at, colour, p.shape)
		part.Material, part.Name = p.stuff, "AimShot"
		parts[i] = { part = part, at = p.at, clear = 0 }
	end
	-- the line of light is there in the same frame and only gets thinner
	local line =
		Fx.neon(Vector3.new(0.16, 0.16, way.Magnitude), CFrame.lookAt(from:Lerp(to, 0.5), to), hue:Lerp(PALE, 0.35))
	line.Transparency = 0.15
	Fx.fade(line, LINE, { Size = Vector3.new(0.02, 0.02, way.Magnitude) })
	table.insert(flying, {
		parts = parts,
		from = from,
		to = to,
		target = target,
		hold = nil,
		time = 0,
		length = math.max(length, 1 / 60),
		spin = thing.spin or 0,
		landed = function()
			Fx.sparks(to, hue, thing.sparks, 16)
			landed()
		end,
	})
end

-- the cloud somebody leaves behind who is not there any more: three soft puffs and what falls out of them
function AimShots.cloud(race: string?, at: Vector3)
	local hue = AimShots.hue(race)
	Fx.wisps(at + Vector3.new(0, 0.6, 0), hue:Lerp(INK, 0.45), 7, 3.2, 5)
	Fx.wisps(at - Vector3.new(0, 1.4, 0), hue, 5, 2.4, 4)
	Fx.sparks(at, hue, 8, 14)
end

RunService.PreRender:Connect(function(dt: number)
	dt *= (workspace:GetAttribute("LabSpeed") :: number?) or 1
	for i = #flying, 1, -1 do
		local f = flying[i]
		f.time += dt
		local x = math.min(f.time / f.length, 1)
		local at = CFrame.lookAt(f.from:Lerp(f.to, x), f.to + (f.to - f.from))
		if x >= 1 then
			local target = f.target
			if not f.hold then
				f.hold = if target then target.CFrame:ToObjectSpace(at) else at
				task.spawn(f.landed)
			end
			local hold = f.hold :: CFrame
			at = if target and target.Parent then target.CFrame * hold else at
		else
			at *= CFrame.Angles(-math.rad(f.spin * f.time), 0, 0)
		end
		local gone = math.clamp((f.time - f.length - STUCK) / FADE, 0, 1)
		for _, p in f.parts do
			p.part.CFrame = at * p.at
			p.part.Transparency = gone
		end
		if gone >= 1 then
			for _, p in f.parts do
				p.part:Destroy()
			end
			table.remove(flying, i)
		end
	end
end)

return AimShots
