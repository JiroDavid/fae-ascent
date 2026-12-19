--!strict
-- what a left click swing looks like when it lands, by the fx name in Swings
-- each one gets the character's frame, the swing and the colour of the race
local Debris = game:GetService("Debris")
local Fx = require(script.Parent:WaitForChild("SkillFx"))

local DEEP = Color3.fromRGB(40, 120, 235)
local FOAM = Color3.fromRGB(190, 240, 255)
local NOTES = {
	Color3.fromRGB(255, 120, 190),
	Color3.fromRGB(255, 205, 90),
	Color3.fromRGB(120, 220, 255),
	Color3.fromRGB(170, 130, 255),
}
local FEET = 2.85

local SwingFx: { [string]: (cf: CFrame, move: any, color: Color3, hit: number) -> () } = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- a hoop facing along the frame, pushed forward
local function hoop(cf: CFrame, radius: number, color: Color3, travel: number, time: number)
	local n = 20
	for i = 1, n do
		local at = cf * CFrame.Angles(0, 0, math.rad(i * 360 / n)) * CFrame.new(0, radius * 0.3, 0)
		local p = Fx.neon(Vector3.new(radius * 0.1, 0.14, 0.14), at, color)
		Fx.fade(p, time, {
			CFrame = at * CFrame.new(0, radius * 0.7, -travel),
			Size = Vector3.new(radius * 0.34, 0.03, 0.03),
		})
	end
end

local function droplets(cf: CFrame, count: number, spread: number, rise: number)
	for _ = 1, count do
		local size = between(0.15, 0.5)
		local at = cf * CFrame.new(between(-spread, spread), between(-0.6, 1), between(-1, 1))
		local p = Fx.neon(Vector3.one * size, at, if math.random() < 0.4 then FOAM else DEEP, Enum.PartType.Ball)
		p.Transparency = 0.15
		Fx.fade(p, between(0.4, 0.8), {
			CFrame = at * CFrame.new(between(-2, 2), between(0, rise), between(-5, -1)),
			Size = Vector3.one * size * 0.2,
		})
	end
end

-- an eighth note: a head, a stem and a flag, floating off
local function note(from: CFrame, to: Vector3, color: Color3, size: number, time: number)
	local face = from.Rotation * CFrame.Angles(0, 0, between(-0.4, 0.4))
	local shift = to - from.Position
	local parts = {
		{ Vector3.new(0.55, 0.4, 0.2), CFrame.new(0, 0, 0) * CFrame.Angles(0, 0, 0.35) },
		{ Vector3.new(0.12, 1.25, 0.12), CFrame.new(0.24, 0.6, 0) },
		{ Vector3.new(0.5, 0.16, 0.12), CFrame.new(0.44, 1.1, 0) * CFrame.Angles(0, 0, -0.6) },
	}
	for _, part in parts do
		local offset = part[2] :: CFrame
		local at = CFrame.new(from.Position) * face * CFrame.new(offset.Position * size) * offset.Rotation
		local p = Fx.neon((part[1] :: Vector3) * size, at, color)
		Fx.fade(p, time, { CFrame = at + shift })
	end
end

local function dust(at: Vector3, radius: number, count: number)
	for i = 1, count do
		local out = CFrame.new(at) * CFrame.Angles(0, math.rad(i * 360 / count + between(-12, 12)), 0)
		local size = between(0.4, 1.1)
		local rock = Fx.neon(Vector3.one * size, out * CFrame.new(0, 0, -radius * 0.25), Color3.fromRGB(112, 96, 80))
		rock.Material = Enum.Material.Slate
		Fx.fade(rock, between(0.5, 0.9), {
			CFrame = out * CFrame.new(0, between(1.5, 4), -radius * between(0.5, 1)) * CFrame.Angles(2, 3, 1),
		})
	end
end

local function rake(cf: CFrame, radius: number, tilt: number, color: Color3)
	local base = cf * CFrame.Angles(0, 0, math.rad(tilt))
	for i = -1, 1 do
		Fx.arc(base * CFrame.new(0, i * 0.75, 0), radius - math.abs(i) * 0.5, 0, color, 0.75, nil, 0.26)
	end
end

function SwingFx.arc(cf, move, color)
	Fx.arc(cf * CFrame.new(0, 0.2, 0), move.radius, move.tilt, color, move.thick, nil, 0.3)
end

function SwingFx.cross(cf, move, color)
	for _, side in { -1, 1 } do
		Fx.arc(cf * CFrame.new(0, 0.2, 0), move.radius, move.tilt * side, color, move.thick, nil, 0.3)
	end
end

function SwingFx.slam(cf, move, color)
	Fx.arc(cf * CFrame.new(0, 0.5, -1), move.radius * 0.75, 90, color, move.thick, nil, 0.4)
	local at = (cf * CFrame.new(0, -FEET, -6)).Position
	Fx.ring(at, move.radius, color, 0.5)
	Fx.ring(at, move.radius * 0.6, Fx.PALE, 0.35)
	Fx.sparks(at, color, 40, 30)
	dust(at, move.radius, 16)
end

-- the ground opens in a line away from the blade
function SwingFx.rift(cf, move, color)
	Fx.arc(cf * CFrame.new(0, 0.5, -1), move.radius * 0.7, 90, color, move.thick, nil, 0.4)
	local far = move.radius * 1.7
	local floor = cf * CFrame.new(0, -FEET, 0)
	Fx.ring((floor * CFrame.new(0, 0, -5)).Position, move.radius * 0.6, Fx.PALE, 0.4)
	local n = 9
	for i = 1, n do
		task.delay(i * 0.025, function()
			local at = floor * CFrame.new(between(-0.8, 0.8), 0, -4 - (far - 4) * i / n)
			local tall = between(3, 4.5) + i * 0.35
			local lean = CFrame.Angles(between(-0.5, 0.1), between(-0.4, 0.4), between(-0.45, 0.45))
			local fang = Fx.neon(Vector3.new(1.5, 0.4, 1.5), at, if i % 3 == 0 then Fx.PALE else color)
			Fx.fade(fang, 0.6, { CFrame = at * lean * CFrame.new(0, tall / 2, 0), Size = Vector3.new(0.3, tall, 0.3) })
			Fx.sparks(at.Position, color, 10, 22)
			dust(at.Position, 4, 4)
		end)
	end
end

function SwingFx.whirl(cf, move, color)
	for _, way in { 0, 180 } do
		Fx.arc(cf * CFrame.Angles(0, math.rad(way), 0), move.radius, move.tilt, color, move.thick, nil, 0.34)
	end
	if move.note then
		for i, shade in NOTES do
			local out = cf * CFrame.Angles(0, math.rad(i * 90), 0)
			note(out * CFrame.new(0, 0.5, -3), (out * CFrame.new(0, 2, -move.radius)).Position, shade, 0.9, 0.8)
		end
	end
end

function SwingFx.water(cf, move)
	local from = cf * CFrame.new(0, 0.3, -1)
	local travel = cf.LookVector * 10
	Fx.arc(from, move.radius * 0.8, move.tilt, DEEP, move.thick, travel, 0.5, FOAM)
	Fx.arc(from * CFrame.new(0, 0, 1), move.radius * 0.6, move.tilt, FOAM, 0.6, travel * 0.7, 0.4)
	droplets(from * CFrame.new(0, 0, -5), 16, 3.5, 2)
end

function SwingFx.tide(cf, move)
	local floor = cf * CFrame.new(0, -FEET, 0)
	Fx.ring(floor.Position, move.radius, DEEP, 0.7)
	task.delay(0.08, Fx.ring, floor.Position, move.radius * 0.7, FOAM, 0.55)
	local n = 14
	for i = 1, n do
		local out = floor * CFrame.Angles(0, math.rad(i * 360 / n), 0)
		task.delay((i % 2) * 0.07, function()
			local tall = between(4, 7)
			local at = out * CFrame.new(0, 0.2, -move.radius * 0.55)
			local jet = Fx.neon(Vector3.new(1.3, 0.4, 1.3), at, if i % 2 == 0 then DEEP else FOAM)
			jet.Transparency = 0.2
			Fx.fade(jet, 0.75, {
				CFrame = out * CFrame.new(0, tall / 2, -move.radius * 0.85) * CFrame.Angles(-0.35, 0, 0),
				Size = Vector3.new(0.25, tall, 0.25),
			})
		end)
	end
	droplets(cf, 26, 6, 6)
end

function SwingFx.music(cf, move)
	local side = if move.note == 1 then 1 else -1
	hoop(cf * CFrame.new(0, 0.2, -2), 4, NOTES[move.note], 8, 0.45)
	hoop(cf * CFrame.new(0, 0.2, -1), 2.5, Fx.PALE, 8, 0.55)
	for i = 1, 4 do
		local from = cf * CFrame.new(between(-1, 1), between(0, 1), -2)
		local to = cf * CFrame.new(side * (i - 2.5) * 2, between(0.5, 3), -between(7, 11))
		note(from, to.Position, NOTES[(i + move.note) % #NOTES + 1], 1, between(0.6, 0.9))
	end
end

function SwingFx.chord(cf, move)
	local floor = (cf * CFrame.new(0, -FEET, 0)).Position
	for i, shade in NOTES do
		task.delay((i - 1) * 0.07, Fx.ring, floor + Vector3.yAxis * (i - 1) * 0.8, move.radius, shade, 0.65)
	end
	for i = 1, 12 do
		local out = cf * CFrame.Angles(0, math.rad(i * 30), 0)
		local to = out * CFrame.new(0, between(1, 4), -move.radius * between(0.6, 1))
		note(out * CFrame.new(0, 0, -2), to.Position, NOTES[i % #NOTES + 1], 1.2, between(0.7, 1.1))
	end
end

function SwingFx.cast(cf, move, color)
	hoop(cf * CFrame.new(0, 0.6, -2), move.radius * 0.35, color, 4, 0.35)
	Fx.sparks((cf * CFrame.new(0, 0.6, -2.4)).Position, color, 14, 14)
end
function SwingFx.bash(cf, move, color)
	local face = cf * CFrame.new(0, 0.2, -3)
	hoop(face, move.radius, color, 2, 0.35)
	hoop(face, move.radius * 0.6, Fx.PALE, 3, 0.3)
	Fx.sparks(face.Position, color, 26, 34)
end

function SwingFx.pierce(cf, _, color)
	local line = cf * CFrame.new(0, 0.2, -7)
	for i = 1, 5 do
		local off = if i == 1 then CFrame.identity else CFrame.new(between(-0.6, 0.6), between(-0.5, 0.7), 0)
		local p = Fx.neon(Vector3.new(0.14, 0.14, 9), line * off, if i == 1 then Fx.PALE else color)
		Fx.fade(p, 0.22, { Size = Vector3.new(0.02, 0.02, 12) })
	end
	hoop(line * CFrame.new(0, 0, -3), 1.8, color, 1.5, 0.28)
	Fx.sparks((line * CFrame.new(0, 0, -4)).Position, color, 12, 16)
end

function SwingFx.claw(cf, move, color)
	rake(cf * CFrame.new(0, -0.8, -0.5), move.radius, move.tilt, color)
end

function SwingFx.wheel(cf, move, color)
	for _, x in { -0.9, 0, 0.9 } do
		local rim = cf * CFrame.new(x, -0.2, 0)
		for _, way in { 0, 180 } do
			local at = rim * CFrame.Angles(math.rad(way), 0, 0)
			Fx.arc(at, move.radius * 0.75, 90, color, 0.6, cf.LookVector * 3, 0.3)
		end
	end
	dust((cf * CFrame.new(0, -FEET, -2)).Position, 4, 6)
end

function SwingFx.maul(cf, move, color)
	for _, side in { -1, 1 } do
		rake(cf * CFrame.new(0, -0.4, -0.5), move.radius, move.tilt * side, color)
	end
	local at = (cf * CFrame.new(0, -FEET, -4)).Position
	Fx.ring(at, 6, color, 0.35)
	dust(at, 6, 10)
end

-- the foot that drives a heavy swing kicks up dirt before the blade lands
function SwingFx.step(cf)
	dust((cf * CFrame.new(0, -FEET, -0.6)).Position, 2.5, 5)
end

-- the hand plucks the strings
function SwingFx.pluck(cf, move)
	local at = cf * CFrame.new(0, 0, -1.6)
	local p = Fx.neon(Vector3.new(0.3, 0.9, 0.3), at, NOTES[move.note])
	Fx.fade(p, 0.2, { Size = Vector3.new(0.05, 2.4, 0.05) })
	Debris:AddItem(p, 0.3)
end

return SwingFx
