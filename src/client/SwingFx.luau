--!strict
-- what a left click swing looks like when it lands, by the fx name in Swings
-- each one gets the character's frame, the swing and the colour of the race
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

-- a ring of dust facing along the frame, driven forward
local function hoop(cf: CFrame, radius: number, color: Color3, travel: number, time: number)
	local at = (cf * CFrame.new(0, 0, -travel * 0.3)).Position
	Fx.contact(at, color, radius * 1.1)
	Fx.fling(cf, "ember", color, 6, travel, 0.3, 45, time)
end

local function droplets(cf: CFrame, count: number, spread: number, rise: number)
	for i = 1, 3 do
		local at = cf * CFrame.new((i - 2) * spread * 0.6, 0, 0) * CFrame.Angles(math.rad(10 + rise * 4), 0, 0)
		Fx.fling(at, "drop", if i == 2 then FOAM else DEEP, math.ceil(count / 3), 4 + rise, 0.4, 35, 0.6)
	end
end

local function note(from: CFrame, to: Vector3, color: Color3, size: number, time: number)
	local face = from.Rotation * CFrame.Angles(0, 0, between(-0.4, 0.4))
	local p = Fx.mesh("fx_note", CFrame.new(from.Position) * face, size * 0.8, color, Enum.Material.SmoothPlastic)
	if p then
		p.Transparency = 0.15
		Fx.fade(p, time, { CFrame = p.CFrame + (to - from.Position) })
	end
end

local function dust(at: Vector3, radius: number, count: number)
	Fx.dust(at, radius, Color3.fromRGB(150, 134, 112), 0.55, Fx.thin(math.ceil(count * 0.5)))
	local up = CFrame.lookAlong(at + Vector3.new(0, 0.2, 0), Vector3.new(0.01, 1, 0))
	Fx.fling(up, "chip", Color3.fromRGB(96, 80, 66), count, radius * 0.5, 0.45, 65, 0.55)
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
			local up = CFrame.lookAlong(at.Position, Vector3.new(between(-0.2, 0.2), 1, between(-0.2, 0.2)))
			Fx.crackMark(at, 4, 3.4, color:Lerp(Color3.new(), 0.55), 0.5)
			Fx.fling(up, "splinter", color, 4, tall, 1.1, 14, 0.4)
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
			Fx.splash(at.Position, if i % 2 == 0 then DEEP else FOAM, tall * 0.55, 0.45)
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
	for i = 1, 3 do
		local off = if i == 1 then CFrame.identity else CFrame.new(between(-0.6, 0.6), between(-0.5, 0.7), 0)
		local mid = line * off
		Fx.line(
			(mid * CFrame.new(0, 0, 5)).Position,
			(mid * CFrame.new(0, 0, -6)).Position,
			if i == 1 then 0.9 else 0.5,
			color,
			0.2
		)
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
	Fx.line((at * CFrame.new(0, -1, 0)).Position, (at * CFrame.new(0, 1.2, 0)).Position, 0.5, NOTES[move.note], 0.18)
end

return SwingFx
