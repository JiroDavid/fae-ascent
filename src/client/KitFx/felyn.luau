--!strict
-- the effects of the felyn kit. Data/Kits/felyn.luau names them (fx = "rake") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: claws, not a blade. Every cut is a set of thin torn lines side by side that arrive one after the other and
-- come apart into slivers. Gold with a cream edge and an amber shadow. The spirit beasts are see-through and gone at once.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

-- darker than they look: neon in daylight comes out about twice as bright, and a real gold turns lemon yellow
local GOLD = Color3.fromRGB(220, 118, 44)
local AMBER = Color3.fromRGB(182, 86, 14)
local CREAM = Color3.fromRGB(212, 168, 116)
local EARTH = Color3.fromRGB(74, 54, 36)
local DUST = Color3.fromRGB(150, 128, 96)
local rad = math.rad
-- the shard mesh stands up; this lays it along the way it flies
local LAY = CFrame.Angles(rad(-90), 0, 0)

local felyn = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- like task.delay, but in step with the lab's slow motion
local function after(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- fewer loose pieces for somebody else's move
local function some(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.55)
end

local function towards(from: Vector3, to: Vector3): CFrame
	local way = to - from
	if way.Magnitude < 0.01 then
		return CFrame.new(from)
	end
	return CFrame.lookAt(from, to, if math.abs(way.Unit.Y) > 0.98 then Vector3.xAxis else Vector3.yAxis)
end

local function chest(c: Context): CFrame
	return c.cf * CFrame.new(0, 0.2, 0)
end

-- the caster's facing, standing on the ground
local function ground(c: Context, up: number): CFrame
	return CFrame.new(c.floor + Vector3.new(0, up, 0)) * c.cf.Rotation
end

-- runs every frame with the seconds since it began, in step with the lab's slow motion, and always stops
local function drive(c: Context, time: number, step: (t: number) -> (), done: () -> ())
	local start = os.clock()
	local link: RBXScriptConnection? = nil
	link = RunService.PreRender:Connect(function()
		local t = (os.clock() - start) * c.speed
		if t >= time then
			if link then
				link:Disconnect()
				link = nil
				done()
			end
			return
		end
		step(t)
	end)
end

-- a splinter along the line it flies
local function sliver(from: Vector3, to: Vector3, length: number, width: number, colour: Color3, time: number)
	local way = to - from
	if way.Magnitude < 0.05 then
		return
	end
	local look = towards(from, to)
	local scale = Vector3.new(width, length / 1.4, width)
	local shard = Fx.mesh("fx_shard", look * LAY, scale, colour)
	if shard then
		Fx.morph(shard, "fx_shard", (look + way) * LAY, scale * Vector3.new(0.15, 0.6, 0.15), time)
	else
		local p = Fx.neon(Vector3.new(0.12 * width, 0.12 * width, length), look, colour)
		Fx.fade(p, time, { CFrame = look + way, Size = Vector3.new(0.03, 0.03, length) })
	end
end

-- nest: the lines lie inside each other instead of side by side, for a ring seen along its axis
type Rake = { lines: number?, gap: number?, late: number?, hold: number?, slivers: number?, nest: boolean? }

-- one paw: thin crescents side by side, the middle claw first and longest, each a blink later than the last.
-- tilt rolls the paw (right side up), way is 1 for right to left and -1 for left to right
local function paw(c: Context, cf: CFrame, radius: number, tilt: number, way: number, how: Rake?)
	local o: Rake = how or {}
	local lines, gap, late = o.lines or 3, o.gap or 0.62, o.late or 0.012
	local hold = o.hold or 0.08
	local base = cf * CFrame.Angles(0, 0, rad(tilt))
	for i = 1, lines do
		local off = i - (lines + 1) / 2
		after(c, math.abs(off) * late, function()
			local reach = if o.nest then radius + off * gap else radius * (1 - 0.09 * math.abs(off))
			local at = base * CFrame.new(0, if o.nest then 0 else off * gap, 0)
			local from = at * CFrame.Angles(0, rad(-40 * way), 0)
			local to = at * CFrame.Angles(0, rad((14 - 5 * math.abs(off)) * way), 0)
			local colour = if math.abs(off) < 0.6 and not o.nest then CREAM else GOLD
			local edge = Fx.mesh("fx_slash", from, Vector3.new(reach, 1.5, reach * 0.94), colour)
			local shade =
				Fx.mesh("fx_slash", from * CFrame.new(0, -0.1, 0.12), Vector3.new(reach * 0.97, 3, reach * 0.9), AMBER)
			if edge and shade then
				edge.Transparency, shade.Transparency = 0.05, 0.35
				if o.nest then
					-- its broad side faces the camera, so at full strength it is a disc of light over the enemy
					edge.Transparency, shade.Transparency = 0.5, 0.75
				end
				-- it runs with the paw first, at full strength, and only then thins out where it stopped
				local run = TweenInfo.new(0.05 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
				local edgeAt, edgeSize = Fx.fit("fx_slash", to, Vector3.new(reach, 1.5, reach * 0.94))
				TweenService:Create(edge, run, { CFrame = edgeAt, Size = edgeSize }):Play()
				local under = to * CFrame.new(0, -0.1, 0.12)
				local shadeAt, shadeSize = Fx.fit("fx_slash", under, Vector3.new(reach * 0.97, 3, reach * 0.9))
				TweenService:Create(shade, run, { CFrame = shadeAt, Size = shadeSize }):Play()
				after(c, hold, function()
					Fx.morph(edge, "fx_slash", to, Vector3.new(reach * 1.05, 0.3, reach), 0.16)
					Fx.morph(shade, "fx_slash", to, Vector3.new(reach * 1.03, 0.5, reach * 0.9), 0.24)
				end)
			else
				Fx.arc(at, reach, 0, GOLD, 0.6, nil, 0.2, CREAM)
			end
		end)
	end
	local count = some(c, o.slivers or 5)
	if count == 0 then
		return
	end
	after(c, hold + 0.02, function()
		for i = 1, count do
			local turn = base * CFrame.Angles(0, rad((-46 + 92 * (i - 0.5) / count + between(-6, 6)) * way), 0)
			local at = turn * CFrame.new(0, between(-gap, gap), -radius * between(0.84, 1))
			local out = turn * CFrame.new(-1.4 * way, between(-1, 1), -radius * between(1.1, 1.35))
			sliver(
				at.Position,
				out.Position,
				between(0.6, 1.3),
				between(0.35, 0.7),
				if i % 3 == 0 then CREAM else GOLD,
				0.25
			)
		end
	end)
end

-- torn marks standing in the air, facing the caster
local function gash(at: CFrame, size: number, roll: number, time: number, hold: number, colour: Color3?)
	local turned = at * CFrame.Angles(0, 0, rad(roll))
	local mark = Fx.mesh("fx_claw", turned, Vector3.new(size, size * 0.5, 1), colour or CREAM)
	if mark then
		mark.Transparency = 0.05
		Fx.morph(
			mark,
			"fx_claw",
			turned * CFrame.new(0, -size * 0.25, 0),
			Vector3.new(size * 0.8, size * 1.35, 0.4),
			time,
			hold
		)
		return
	end
	for i = -1, 1 do
		local line = turned * CFrame.new(i * 0.55 * size, 0, 0)
		local p = Fx.neon(Vector3.new(0.16 * size, 1.6 * size, 0.06), line, colour or CREAM)
		Fx.fade(p, time, { Size = Vector3.new(0.02, 2.4 * size, 0.02) }, hold)
	end
end

-- the same place, set down on whatever ground is there: stairs and slopes, not only the caster's own floor
local function settle(c: Context, at: CFrame): CFrame
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances =
		{ c.char, workspace:FindFirstChild("Dummies") :: any, workspace:FindFirstChild("Mobs") :: any }
	local hit = workspace:Raycast(at.Position + Vector3.new(0, 5, 0), Vector3.new(0, -14, 0), params)
	return if hit then at.Rotation + hit.Position else at
end

-- the same marks torn into the ground; along is the way the claws went
local function furrows(at: CFrame, length: number, width: number, stay: number)
	for i = -1, 1 do
		local line = at * CFrame.new(i * width, 0.05, 0) * CFrame.Angles(0, rad(i * -4), 0)
		local long = length * (1 - 0.14 * math.abs(i))
		-- torn earth stays for a moment, only the cut itself is lit
		local dark = Fx.neon(Vector3.new(0.34, 0.05, long), line, EARTH)
		dark.Material, dark.Transparency = Enum.Material.SmoothPlastic, 0.2
		Fx.fade(dark, 0.4, { Size = Vector3.new(0.05, 0.03, long * 0.8) }, stay)
		local lit = Fx.neon(Vector3.new(0.1, 0.07, long * 0.92), line, CREAM)
		lit.Transparency = 0.1
		Fx.fade(lit, 0.3, { Size = Vector3.new(0.02, 0.03, long) }, 0.05)
	end
end

local function dust(c: Context, at: Vector3, count: number, size: number)
	Fx.wisps(at + Vector3.new(0, 0.4, 0), DUST, some(c, count), size, 3)
end

-- the wolf, facing -Z with its paws on the ground: each piece runs from one point to another. width, depth in studs;
-- leg says which way it swings in a gallop
type Limb = { mesh: string, from: Vector3, to: Vector3, wide: number, deep: number, leg: number? }
local V = Vector3.new
local WOLF: { Limb } = {
	{ mesh = "fx_boulder", from = V(0, 2.5, 0.5), to = V(0, 2.55, -2.1), wide = 1.45, deep = 1.75 },
	{ mesh = "fx_boulder", from = V(0, 2.35, 2.1), to = V(0, 2.5, -0.3), wide = 1.1, deep = 1.2 },
	{ mesh = "fx_shard", from = V(0, 2.3, -0.9), to = V(0, 3.9, -2.9), wide = 1.1, deep = 1.4 },
	{ mesh = "fx_boulder", from = V(0, 3.3, -2), to = V(0, 3.25, -3.15), wide = 0.95, deep = 0.85 },
	{ mesh = "fx_shard", from = V(0, 3.2, -2.5), to = V(0, 2.85, -4.2), wide = 0.6, deep = 0.6 },
	{ mesh = "fx_thorn", from = V(-0.32, 3.55, -2.35), to = V(-0.45, 4.4, -2.1), wide = 0.4, deep = 0.3 },
	{ mesh = "fx_thorn", from = V(0.32, 3.55, -2.35), to = V(0.45, 4.4, -2.1), wide = 0.4, deep = 0.3 },
	{ mesh = "fx_shard", from = V(0, 2.5, 1.7), to = V(0, 3.1, 4.3), wide = 0.7, deep = 0.7 },
	{ mesh = "fx_shard", from = V(-0.45, 2.5, -1.4), to = V(-0.5, 0, -1.6), wide = 0.55, deep = 0.75, leg = 1 },
	{ mesh = "fx_shard", from = V(0.45, 2.5, -1.4), to = V(0.5, 0, -1.6), wide = 0.55, deep = 0.75, leg = 0.75 },
	{ mesh = "fx_shard", from = V(-0.45, 2.5, 1.4), to = V(-0.5, 0, 1.8), wide = 0.6, deep = 0.95, leg = -1 },
	{ mesh = "fx_shard", from = V(0.45, 2.5, 1.4), to = V(0.5, 0, 1.8), wide = 0.6, deep = 0.95, leg = -0.75 },
}
-- how tall, wide and deep the meshes are at scale 1; the boulder's origin is its middle, the others stand on theirs
local TALL = { fx_boulder = 1.56, fx_shard = 1.4, fx_thorn = 1.35 }
local WIDE = { fx_boulder = 1.64, fx_shard = 0.38, fx_thorn = 0.62 }

-- a spirit beast that follows a path for a moment: at(x) is where it stands, x from 0 to 1. It bounds, stretches out
-- in the air and gathers on the ground, and it is gone when the path is
local function beast(c: Context, at: (x: number) -> CFrame, size: number, time: number, bounds: number)
	local parts: { { limb: Limb, p: BasePart } } = {}
	for i, limb in WOLF do
		local p = Fx.mesh(limb.mesh, at(0), 0.1, if i % 3 == 0 then GOLD else AMBER)
		if p then
			p.Transparency = 1
			table.insert(parts, { limb = limb, p = p })
		end
	end
	local eyes: { BasePart } = {}
	for _ = 1, 2 do
		table.insert(eyes, Fx.neon(Vector3.new(0.13, 0.13, 0.4) * size, at(0), CREAM))
	end
	drive(c, time, function(t)
		local x = t / time
		local beat = x * bounds * math.pi
		local up = math.abs(math.sin(beat))
		local place = at(x) * CFrame.new(0, up * 1.5 * size, 0) * CFrame.Angles(math.sin(2 * beat) * 0.3, 0, 0)
		-- comes in fast, goes out slowly
		local seen = math.min(1, x / 0.12) * math.min(1, (1 - x) / 0.35)
		-- in the air the legs reach out to both ends, on the ground they cross under the belly
		local swing = if bounds > 0 then 0.95 * up - 0.35 else 0
		for _, item in parts do
			local limb = item.limb
			local way = limb.to - limb.from
			if limb.leg then
				way = CFrame.Angles(swing * limb.leg, 0, 0) * way
			end
			local tall = way.Magnitude
			local origin = limb.from + (if limb.mesh == "fx_boulder" then way / 2 else Vector3.zero)
			local y = way.Unit
			local z = (V(0, 0.02, 1) - y * y:Dot(V(0, 0.02, 1)))
			z = if z.Magnitude > 0.05 then z.Unit else Vector3.yAxis
			local turned = CFrame.fromMatrix(origin * size, y:Cross(z), y, z)
			local scale = V(limb.wide / WIDE[limb.mesh], tall / TALL[limb.mesh], limb.deep / WIDE[limb.mesh]) * size
			item.p.CFrame, item.p.Size = Fx.fit(limb.mesh, place * turned, scale)
			item.p.Transparency = 1 - 0.62 * seen
		end
		for i, eye in eyes do
			eye.CFrame = place * CFrame.new((if i == 1 then -0.36 else 0.36) * size, 3.4 * size, -2.95 * size)
			eye.Transparency = 1 - seen
		end
	end, function()
		-- what is left of it blows on the way it ran
		local last = at(1)
		for _ = 1, some(c, 4) do
			local from = (last * CFrame.new(between(-0.6, 0.6), between(0.8, 2.4) * size, between(-2, 1.5) * size)).Position
			sliver(
				from,
				from + last.LookVector * between(2, 4) + Vector3.new(0, between(0.3, 1.2), 0),
				1,
				0.45,
				GOLD,
				0.3
			)
		end
		for _, item in parts do
			item.p:Destroy()
		end
		for _, eye in eyes do
			eye:Destroy()
		end
	end)
end

-- what claws leave on a body: three short torn lines across it, no star
function felyn.impact(at: Vector3, from: Vector3, heavy: boolean)
	local look = towards(from, Vector3.new(at.X, from.Y, at.Z))
	local near = CFrame.new(at) * look.Rotation * CFrame.new(0, between(0, 0.8), 1.1)
	local size = if heavy then 1.45 else 0.95
	local roll = between(28, 58) * (if math.random() < 0.5 then 1 else -1)
	local tilted = near * CFrame.Angles(0, 0, rad(roll))
	for i = -1, 1 do
		local line = tilted * CFrame.new(i * -0.35 * size, i * 0.62 * size, 0)
		local long = size * (if i == 0 then 4.4 else 3.3)
		for layer, colour in { AMBER, if i == 0 then CREAM else GOLD } do
			local wide = size * (if layer == 1 then 0.3 else 0.12)
			local p = Fx.neon(Vector3.new(long * 0.55, wide, 0.05), line * CFrame.new(0, 0, layer * 0.04), colour)
			p.Transparency = if layer == 1 then 0.3 else 0
			Fx.fade(p, 0.17, { Size = Vector3.new(long * 1.2, 0.02, 0.02) }, 0.05)
		end
	end
	for _ = 1, if heavy then 5 else 3 do
		local out = near
			* CFrame.Angles(0, 0, rad(roll + between(-35, 35)))
			* CFrame.new(between(1.6, 2.8) * size, 0, -between(0.4, 1.6))
		sliver(near.Position, out.Position, between(0.5, 1), 0.4, if math.random() < 0.4 then CREAM else GOLD, 0.24)
	end
end

---------------------------------------------------------------- the combo

-- high right to low left
function felyn.rake(c: Context)
	paw(c, chest(c) * CFrame.new(0.3, 0.5, -1.3), 5.4, 40, 1)
end

-- out of the ground, straight up the left side
function felyn.rip(c: Context)
	paw(c, chest(c) * CFrame.new(-1.6, 0.5, -1.5), 5.6, -72, 1, { gap = 0.55 })
	dust(c, (ground(c, 0) * CFrame.new(-1, 0, -2.5)).Position, 3, 1.4)
end

-- half a turn of the drill for each paw, the second closes the ring
function felyn.screw(c: Context)
	local first = c.index == 1
	local at = chest(c) * CFrame.new(0, 0.2, -3) * CFrame.Angles(rad(90), 0, 0)
	-- standing on edge: the ring faces the way he flies
	paw(c, at * CFrame.Angles(0, rad(if first then 0 else 180), 0), 3.4, 0, 1, { lines = 1, slivers = 4, nest = true })
	if not first then
		-- the other paw goes over the top at the same time and closes the ring
		paw(c, at, 3.7, 0, 1, { lines = 1, slivers = 3, nest = true })
		Fx.streaks(chest(c) * CFrame.new(0, 0.2, -3), GOLD, some(c, 5), 1.8)
	end
end

function felyn.paws(c: Context)
	for _, side in { -1.2, 1.1 } do
		dust(c, (ground(c, 0) * CFrame.new(side, 0, -2.4)).Position, 3, 1.5)
	end
end

function felyn.scratch(c: Context)
	local at = chest(c) * CFrame.new(0, 0.3, -1.5)
	if c.index == 1 then
		paw(c, at * CFrame.new(0.3, 0, 0), 4.4, 32, 1, { gap = 0.45, slivers = 2, hold = 0.06 })
	elseif c.index == 2 then
		paw(c, at * CFrame.new(-0.3, 0.3, 0), 4.6, -22, -1, { gap = 0.45, slivers = 2, hold = 0.06 })
	else
		paw(c, at * CFrame.new(0.2, 0.5, 0), 5.8, -36, 1, { gap = 0.7, slivers = 6 })
	end
end

-- both paws at once, side by side, straight down
function felyn.maul(c: Context)
	local reach = 1 + c.reach
	for _, side in { -1, 1 } do
		-- the left paw comes down a blink after the right one
		after(c, if side == 1 then 0 else 0.045, function()
			local at = chest(c) * CFrame.new(side * 1.7, 0.4, -1.6)
			paw(c, at, 6 * reach, side * 81, side, { gap = 0.55, slivers = 5, hold = 0.09 })
		end)
	end
end

function felyn.furrow(c: Context)
	local at = ground(c, 0) * CFrame.new(0, 0, -5)
	for _, side in { -1.5, 1.5 } do
		furrows(at * CFrame.new(side, 0, 0) * CFrame.Angles(0, rad(side * -4), 0), 5, 0.5, 0.35)
	end
	Fx.shock(at.Position, 6 * (1 + c.reach), AMBER, 0.35)
	dust(c, at.Position, 8, 2.4)
end

---------------------------------------------------------------- Q: pounce

-- he digs his toes in
function felyn.stalk(c: Context)
	for i = 1, 3 do
		after(c, i * 0.05, function()
			local side = if i % 2 == 0 then -1 else 1
			dust(c, (ground(c, 0) * CFrame.new(side * 0.9, 0, 0.6)).Position, 2, 1.1)
		end)
	end
end

function felyn.leap(c: Context)
	local at = ground(c, 0.1)
	dust(c, at.Position, 6, 2)
	for _, side in { -0.8, 0.8 } do
		furrows(at * CFrame.new(side, 0, -0.6), 2.4, 0.3, 0.25)
	end
	-- three thin lines after him, no longer than the camera is away
	drive(c, 0.17, function() end, function()
		local now = c.root.CFrame
		for i = -1, 1 do
			local line = now * CFrame.new(i * 0.8, 0.8 - math.abs(i) * 0.5, 1.5)
			local p = Fx.neon(Vector3.new(0.09, 0.09, 5), line, if i == 0 then CREAM else GOLD)
			p.Transparency = 0.2
			Fx.fade(p, 0.22, { CFrame = line * CFrame.new(0, 0, -2.5), Size = Vector3.new(0.02, 0.02, 2) }, 0.03)
		end
	end)
end

function felyn.pounce(c: Context)
	local reach = 1 + c.reach
	local at = chest(c) * CFrame.new(0.5, 0.8, -1.4)
	paw(c, at, 6.6 * reach, 66, 1, { lines = 4, gap = 0.6, slivers = 7, hold = 0.09 })
	-- the head of the beast goes through ahead of him, one bound long
	local from = ground(c, 0) * CFrame.new(0, 0, -5.5)
	beast(c, function(x)
		return from * CFrame.new(0, 0, -7 * x)
	end, 0.75, 0.32, 1)
end

function felyn.skid(c: Context)
	local at = ground(c, 0)
	furrows(at * CFrame.new(0.5, 0, -2.6), 4.4, 0.42, 0.4)
	Fx.shock(at.Position, 6 * (1 + c.reach), AMBER, 0.35)
	dust(c, (at * CFrame.new(-1, 0, 0.6)).Position, 7, 2.2)
end

---------------------------------------------------------------- E: open wounds

function felyn.sink(c: Context)
	local at = chest(c) * CFrame.new(0, 0.1, -4)
	for _, side in { -1, 1 } do
		gash(at * CFrame.new(side * 1, 0.1, 0) * CFrame.Angles(0, 0, rad(-side * 12)), 0.8, 0, 0.18, 0.06, GOLD)
		for i = 1, 3 do
			local spot = at * CFrame.new(side * 0.9, (i - 2) * 0.4, 0)
			sliver(
				spot.Position,
				(spot * CFrame.new(side * between(1, 2), between(-0.6, 0.9), 2)).Position,
				0.7,
				0.4,
				CREAM,
				0.22
			)
		end
	end
end

-- it holds, and threads of light stretch between the claws and the wound
function felyn.strain(c: Context)
	for i = 1, some(c, 9) do
		after(c, i * 0.022, function()
			local side = if i % 2 == 0 then "left" else "right"
			local tip = c.tip(side)
			local out = c.root.CFrame.RightVector * (if side == "left" then -1 else 1) * between(0.8, 1.8)
			sliver(
				tip,
				tip + out + Vector3.new(0, between(-0.4, 1.3), 0),
				between(0.6, 1.1),
				0.35,
				if i % 3 == 0 then CREAM else GOLD,
				0.2
			)
		end)
	end
end

-- everything opens from the middle to both sides
function felyn.tear(c: Context)
	local reach = 1 + c.reach
	local at = chest(c) * CFrame.new(0, 0.5, -1.4)
	paw(
		c,
		at * CFrame.new(0.9, 0, 0) * CFrame.Angles(0, rad(-30), 0),
		6 * reach,
		26,
		-1,
		{ gap = 0.75, slivers = 6, hold = 0.1 }
	)
	paw(
		c,
		at * CFrame.new(-0.9, 0, 0) * CFrame.Angles(0, rad(30), 0),
		6 * reach,
		26,
		1,
		{ gap = 0.75, slivers = 6, hold = 0.1 }
	)
	gash(at * CFrame.new(0, 0.2, -3.4), 1.7, 0, 0.3, 0.1)
end

---------------------------------------------------------------- R: hunter's mark

-- a thin line from the pointing claw to where it will go
function felyn.aim(c: Context)
	local at = chest(c) * CFrame.new(-0.4, 0.3, -4)
	local far = 24 * (1 + c.reach)
	local line = Fx.neon(Vector3.new(0.05, 0.05, 0.2), at, GOLD)
	line.Transparency = 0.5
	local info = TweenInfo.new(0.22 / c.speed, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	TweenService:Create(line, info, { CFrame = at * CFrame.new(0, 0, -far / 2), Size = Vector3.new(0.05, 0.05, far) })
		:Play()
	after(c, 0.3, function()
		Fx.fade(line, 0.08, { Size = Vector3.new(0.01, 0.01, far) })
	end)
	c.cleanup(function()
		line:Destroy()
	end)
end

-- an eye that opens ahead of him: two lids and a slit
function felyn.eyes(c: Context)
	local at = chest(c) * CFrame.new(0, 2.6, -5)
	local open = TweenInfo.new(0.07 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	-- opens, looks at the prey, and is gone
	local function show(p: BasePart, goal: { [string]: any }, thin: Vector3)
		TweenService:Create(p, open, goal):Play()
		after(c, 0.17, function()
			Fx.fade(p, 0.16, { Size = thin })
		end)
	end
	for _, side in { -1, 1 } do
		for half = -1, 1, 2 do
			local lid = Fx.neon(Vector3.new(1.6, 0.07, 0.05), at * CFrame.new(half * 0.75, side * 0.08, 0), GOLD)
			show(lid, {
				CFrame = at * CFrame.new(half * 0.75, side * 0.42, 0) * CFrame.Angles(0, 0, rad(-half * side * 26)),
			}, Vector3.new(1.7, 0.02, 0.05))
		end
	end
	show(
		Fx.neon(Vector3.new(0.12, 0.1, 0.06), at, CREAM),
		{ Size = Vector3.new(0.16, 1.1, 0.06) },
		Vector3.new(0.02, 1.1, 0.06)
	)
end

-- three claws of light run down the line, tearing the ground under them
function felyn.loose(c: Context)
	local far = 28 * (1 + c.reach)
	local from = chest(c) * CFrame.new(0.2, 0.3, -4)
	local time = 0.2
	for i = -1, 1 do
		after(c, math.abs(i) * 0.02, function()
			local start = from * CFrame.new(i * 0.9, i * -0.35, 0)
			local long = if i == 0 then 6 else 4.4
			local info = TweenInfo.new(time / c.speed, Enum.EasingStyle.Linear)
			for layer, colour in { AMBER, if i == 0 then CREAM else GOLD } do
				local wide = if layer == 1 then 0.42 else 0.16
				local p = Fx.neon(Vector3.new(wide, wide * 1.6, long), start, colour)
				p.Transparency = if layer == 1 then 0.45 else 0.05
				TweenService:Create(p, info, { CFrame = start * CFrame.new(i * 2.6, 0, -far) }):Play()
				after(c, time, function()
					Fx.fade(p, 0.16, { Size = Vector3.new(0.02, 0.02, long * 1.6) })
				end)
			end
		end)
	end
	paw(c, chest(c) * CFrame.new(0.9, 0.3, -0.8) * CFrame.Angles(0, rad(-25), 0), 4.2, 8, 1, { slivers = 4 })
	local steps = if c.mine then 5 else 3
	for i = 1, steps do
		after(c, time * i / steps, function()
			local along = ground(c, 0) * CFrame.new(0, 0, -4 - (far - 4) * (i - 0.4) / steps)
			along = settle(c, along)
			furrows(along, 3.6, 0.8, 0.25)
			gash(along * CFrame.new(0, 3, 0), 0.7 + 0.2 * i, if i % 2 == 0 then 24 else -24, 0.2, 0.05, GOLD)
		end)
	end
end

---------------------------------------------------------------- C: spirit maw

type Jaws = { wide: number, turn: number, aside: number, over: boolean }
local jaws: { [Model]: Jaws } = setmetatable({}, { __mode = "k" }) :: any

local TEETH = 9
-- the jaws stand round his arms: two bows of teeth on one hinge, and a pair of eyes above. bite and shake move them
function felyn.maw(c: Context)
	local mouth: Jaws = { wide = 62, turn = 0, aside = 0, over = false }
	jaws[c.char] = mouth
	local size = 1 + c.reach
	local teeth: { { p: BasePart, up: boolean, a: number, tall: number } } = {}
	for row = 1, 2 do
		for i = 1, TEETH do
			local a = -1 + 2 * (i - 1) / (TEETH - 1)
			-- the eye teeth are the long ones
			local fang = math.abs(math.abs(a) - 0.5) < 0.05
			local tall = if fang then 1.75 else 0.95
			local colour = if fang then CREAM else GOLD
			local p = Fx.mesh("fx_thorn", c.cf, 0.1, colour) or Fx.neon(Vector3.one * 0.1, c.cf, colour)
			p.Transparency = 1
			table.insert(teeth, { p = p, up = row == 1, a = a, tall = tall })
		end
	end
	local eyes = {
		Fx.neon(Vector3.new(0.9, 0.16, 0.1), c.cf, CREAM),
		Fx.neon(Vector3.new(0.9, 0.16, 0.1), c.cf, CREAM),
	}
	local wide, turn, aside, last, gone = 4, 0, 0, 0, 1
	local meshes = Fx.has("fx_thorn")
	local function clear()
		for _, tooth in teeth do
			tooth.p:Destroy()
		end
		for _, eye in eyes do
			eye:Destroy()
		end
		if jaws[c.char] == mouth then
			jaws[c.char] = nil
		end
	end
	local began = false
	c.cleanup(function()
		mouth.over = true
	end)
	drive(c, 1.35, function(t)
		local step = t - last
		last = t
		if not began then
			began = true
			step = 0
		end
		-- opens slowly, shuts at once
		local quick = if mouth.wide < wide then 45 else 7
		wide += (mouth.wide - wide) * math.min(1, step * quick)
		turn += (mouth.turn - turn) * math.min(1, step * 26)
		aside += (mouth.aside - aside) * math.min(1, step * 26)
		gone += ((if mouth.over then 1 else 0) - gone) * math.min(1, step * (if mouth.over then 14 else 9))
		local hinge = c.root.CFrame * CFrame.new(aside, 0.2, -0.6) * CFrame.Angles(0, rad(turn), rad(turn * 0.35))
		for _, tooth in teeth do
			local side = if tooth.up then 1 else -1
			local lift = hinge * CFrame.Angles(rad(if tooth.up then wide * 0.78 else -wide * 0.22), 0, 0)
			-- a bow: far at the front teeth, near at the back ones
			local reach = (7.6 - 3 * tooth.a * tooth.a) * size
			local at = lift * CFrame.new(tooth.a * 2.9 * size, side * 0.95 * size, -reach)
			local down = if tooth.up then at * CFrame.Angles(rad(180), 0, 0) else at
			local scale = Vector3.new(0.95, tooth.tall * 1.15, 0.8) * size
			if meshes then
				tooth.p.CFrame, tooth.p.Size = Fx.fit("fx_thorn", down, scale)
			else
				tooth.p.CFrame = down * CFrame.new(0, tooth.tall * 0.7, 0)
				tooth.p.Size = Vector3.new(0.35, tooth.tall * 1.4, 0.35) * size
			end
			tooth.p.Transparency = 0.2 + 0.8 * gone
		end
		for i, eye in eyes do
			local side = if i == 1 then -1 else 1
			local brow = hinge
				* CFrame.Angles(rad(wide * 0.78), 0, 0)
				* CFrame.new(side * 1.5 * size, 2.6 * size, -5 * size)
			eye.CFrame = brow * CFrame.Angles(0, 0, rad(side * 24))
			eye.Transparency = gone
		end
	end, clear)
end

function felyn.bite(c: Context)
	local mouth = jaws[c.char]
	if mouth then
		mouth.wide = -6
	end
	local at = chest(c) * CFrame.new(0, 0, -6.4 * (1 + c.reach))
	for i = 1, some(c, 10) do
		local out = at * CFrame.Angles(0, 0, rad(i * 36 + between(-12, 12)))
		sliver(
			at.Position,
			(out * CFrame.new(between(2.6, 4.4), 0, between(0, 1.5))).Position,
			between(0.9, 1.6),
			0.6,
			if i % 3 == 0 then CREAM else GOLD,
			0.28
		)
	end
	Fx.shock((ground(c, 0) * CFrame.new(0, 0, -6)).Position, 7 * (1 + c.reach), AMBER, 0.35)
end

function felyn.shake(c: Context)
	local mouth = jaws[c.char]
	local side = if c.index == 2 then -1 else 1
	if mouth then
		mouth.turn, mouth.aside = -side * 26, side * 0.8
	end
	local at = chest(c) * CFrame.new(side * 1.5, 0.2, -5)
	for _ = 1, some(c, 6) do
		local way = Vector3.new(side * between(2.5, 4.5), between(-0.6, 1.6), between(-1.5, 0.5))
		sliver(
			at.Position,
			(at * CFrame.new(way)).Position,
			between(0.8, 1.4),
			0.5,
			if math.random() < 0.3 then CREAM else GOLD,
			0.26
		)
	end
	if c.index == c.count then
		paw(c, chest(c) * CFrame.new(0.4, 0.8, -1.4), 6, 52, -1, { lines = 4, hold = 0.09 })
		if mouth then
			-- lets go and is gone
			after(c, 0.05, function()
				mouth.wide, mouth.over = 50, true
			end)
		end
	end
end

---------------------------------------------------------------- X: wild hunt

-- a low sun on the caster's own screen, and it always goes again
function felyn.dusk(c: Context)
	if not c.mine then
		return
	end
	local low = Instance.new("ColorCorrectionEffect")
	low.Name, low.Parent = "FelynDusk", Lighting
	TweenService:Create(low, TweenInfo.new(0.45 / c.speed), {
		Contrast = 0.06,
		Saturation = -0.18,
		TintColor = Color3.fromRGB(255, 224, 178),
	}):Play()
	local lifted = false
	local function lift()
		if lifted then
			return
		end
		lifted = true
		TweenService:Create(low, TweenInfo.new(0.35 / c.speed), {
			Contrast = 0,
			Saturation = 0,
			TintColor = Color3.new(1, 1, 1),
		}):Play()
		after(c, 0.4, function()
			low:Destroy()
		end)
	end
	after(c, 2.6, lift)
	c.cleanup(lift)
end

-- where the pack waits: to the sides and ahead, never behind, where the camera is
local PACK = { { -5.5, -1 }, { 5.5, -1.5 }, { -9.5, -5 }, { 9.5, -5.5 } }

function felyn.howl(c: Context)
	local mouth = (c.cf * CFrame.new(0, 1.6, 0)).Position
	for i = 0, 2 do
		after(c, i * 0.14, function()
			local flat = CFrame.new(mouth) * CFrame.Angles(rad(8), 0, rad(-6 + 6 * i))
			local ring = Fx.mesh("fx_ring", flat, Vector3.new(1, 2, 1), GOLD)
			if ring then
				ring.Transparency = 0.35
				local wide = (4.6 + 1.2 * i) * (1 + c.reach)
				Fx.morph(ring, "fx_ring", flat, Vector3.new(wide, 0.6, wide), 0.5)
			end
		end)
	end
	local count = if c.mine then 4 else 2
	for i = 1, count do
		after(c, 0.08 * i, function()
			local spot = PACK[i]
			local at = ground(c, 0) * CFrame.new(spot[1], 0, spot[2]) * CFrame.Angles(0, rad(spot[1] * 1.6), 0)
			-- it rises out of the ground, leans back and howls along
			beast(c, function(x)
				local rise = math.min(1, x / 0.25)
				return at * CFrame.new(0, -1.6 * (1 - rise), 0) * CFrame.Angles(rad(16 * rise), 0, 0)
			end, 0.72, 0.62 - 0.06 * i, 0)
			dust(c, at.Position, 3, 1.6)
		end)
	end
end

function felyn.run(c: Context)
	dust(c, c.floor, 8, 2.2)
	local count = if c.mine then 4 else 2
	for i = 1, count do
		local spot = PACK[i]
		after(c, (i - 1) * 0.045, function()
			local from = ground(c, 0) * CFrame.new(spot[1], 0, spot[2])
			-- the lanes draw together towards the prey
			beast(c, function(x)
				local place = from * CFrame.new(-spot[1] * 0.55 * x, 0, -24 * (1 + c.reach) * x)
				return place * CFrame.Angles(0, rad(spot[1] * 0.9), 0)
			end, 0.8, 0.62, 3)
		end)
	end
end

function felyn.chase(c: Context)
	local reach = 1 + c.reach
	local at = chest(c)
	if c.index == 1 then
		paw(c, at * CFrame.new(-0.8, 0, -1.6), 6.4 * reach, 6, 1, { lines = 4, gap = 0.55 })
	elseif c.index == 2 then
		paw(c, at * CFrame.new(0.8, 1, -1.6), 6.6 * reach, -58, -1, { lines = 4, gap = 0.55 })
	else
		-- right to left past the front, open towards the camera
		for i = 1, 2 do
			after(c, (i - 1) * 0.035, function()
				local turned = at * CFrame.new(0, 0.3, 0) * CFrame.Angles(0, rad(-70 + 70 * i), 0)
				paw(c, turned, 6.6 * reach, 5, 1, { gap = 0.5, slivers = 4 })
			end)
		end
	end
	-- and one of the pack crosses from the other side
	local side = if c.index == 2 then 1 else -1
	local from = ground(c, 0) * CFrame.new(side * 9, 0, -8.5 * reach) * CFrame.Angles(0, rad(side * 90), 0)
	beast(c, function(x)
		return from * CFrame.new(0, 0, -17 * x)
	end, 0.8, 0.4, 1)
end

-- the pack springs in from the rim while he falls
function felyn.converge(c: Context)
	local middle = ground(c, 0) * CFrame.new(0, 0, -9)
	local ways = if c.mine then { 60, 120, -60, -120, 180 } else { 75, -75, 180 }
	for i, way in ways do
		after(c, i * 0.012, function()
			local rim = middle * CFrame.Angles(0, rad(way), 0) * CFrame.new(0, 0, 11)
			beast(c, function(x)
				return rim * CFrame.new(0, 0, -9.5 * x)
			end, 0.78, 0.3, 1)
		end)
	end
end

function felyn.kill(c: Context)
	local reach = 1 + c.reach
	local floor = ground(c, 0) * CFrame.new(0, 0, -5)
	-- his own paw first, then the paw of the pack from the other side
	paw(c, chest(c) * CFrame.new(1.8, 0.8, -1.8), 8.4 * reach, 78, 1, { gap = 0.8, slivers = 8, hold = 0.12 })
	after(c, 0.05, function()
		paw(c, chest(c) * CFrame.new(-2, 1, -2.4), 7.6 * reach, -62, -1, { gap = 0.7, slivers = 6, hold = 0.1 })
	end)
	gash(chest(c) * CFrame.new(0, 1.6, -6), 1.8, 10, 0.35, 0.1)
	Fx.shock(floor.Position, 12 * reach, AMBER, 0.45)
	-- the ground is torn open away from him, one paw mark after the other
	for i, way in { 0, 38, -38, 78, -78 } do
		after(c, 0.03 * i, function()
			local along = floor * CFrame.Angles(0, rad(way), 0) * CFrame.new(0, 0, -6 * reach)
			furrows(settle(c, along), 8 * reach, 0.85, 0.6)
			if i <= 3 then
				local spray = some(c, 4)
				for _ = 1, spray do
					local from = (along * CFrame.new(between(-1.2, 1.2), 0.2, between(-3, 3))).Position
					sliver(
						from,
						from + along.LookVector * between(1, 3) + Vector3.new(0, between(3, 6), 0),
						between(1, 2),
						0.7,
						if math.random() < 0.3 then CREAM else GOLD,
						0.4
					)
				end
			end
		end)
	end
	dust(c, floor.Position, 14, 3.6)
end

return felyn
