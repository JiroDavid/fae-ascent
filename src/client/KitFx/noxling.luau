--!strict
-- the effects of the noxling kit. Data/Kits/noxling.luau names them (fx = "beckon") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: a harvest. Deep magical purple with one pale cutting edge, thorns instead of splinters, and everything is
-- drawn in towards the blade: cuts close, hands drag, souls fly to him. Nothing of his bursts outward.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local VOID = Color3.fromRGB(30, 8, 52)
-- darker than they look: neon in daylight comes out about twice as bright, and a real purple turns magenta
local GRAPE = Color3.fromRGB(84, 12, 116)
local ROYAL = Color3.fromRGB(110, 30, 165)
local BLOOM = Color3.fromRGB(196, 140, 210)
local MATTE = Enum.Material.SmoothPlastic
local rad = math.rad

local noxling = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- like task.delay, but in step with the lab's slow motion
local function after(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- fewer loose pieces for somebody else's move
local function some(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.5)
end

-- runs every frame for some seconds, then calls done once; kept: it goes on when the move is cut short
local function during(c: Context, seconds: number, run: (number) -> (), done: () -> (), kept: boolean?)
	local passed, over = 0, false
	local link: RBXScriptConnection
	local function stop()
		if not over then
			over = true
			link:Disconnect()
			done()
		end
	end
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * c.speed
		if passed >= seconds or not c.root.Parent then
			stop()
		else
			run(passed)
		end
	end)
	if not kept then
		c.cleanup(stop)
	end
end

local function tween(c: Context, p: BasePart, time: number, goal: { [string]: any }, style: Enum.EasingStyle?)
	local info = TweenInfo.new(time / c.speed, style or Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	TweenService:Create(p, info, goal):Play()
end

local function towards(from: Vector3, to: Vector3): CFrame
	local steep = math.abs((to - from).Unit.Y) > 0.98
	return CFrame.lookAt(from, to, if steep then Vector3.xAxis else Vector3.yAxis)
end

-- where the point of the scythe is, asked again every frame
local function blade(c: Context): () -> Vector3
	return function()
		return c.tip()
	end
end

local function chest(c: Context): CFrame
	return c.cf * CFrame.new(0, 0.3, 0)
end

-- the caster's facing, standing on the ground
local function ground(c: Context, up: number): CFrame
	return CFrame.new(c.floor + Vector3.new(0, up, 0)) * c.cf.Rotation
end

-- a line of light between two points
local function thread(from: Vector3, to: Vector3, width: number, colour: Color3): Part
	local length = math.max((to - from).Magnitude, 0.1)
	return Fx.neon(Vector3.new(width, width, length), towards(from, to) * CFrame.new(0, 0, -length / 2), colour)
end

-- a soul: a pale drop with a tail that swings out and comes to where `to` is by then
local function soul(c: Context, from: Vector3, to: () -> Vector3, time: number, swing: Vector3, size: number?)
	local big = size or 1
	local head = Fx.neon(Vector3.one * 0.34 * big, CFrame.new(from), BLOOM, Enum.PartType.Ball)
	local tail = Fx.neon(Vector3.new(0.16, 0.16, 0.5) * big, CFrame.new(from), ROYAL)
	tail.Transparency = 0.25
	local last = from
	during(c, time, function(t)
		local x = t / time
		-- slow to leave, quick to arrive
		x = x * x * (1.6 - 0.6 * x)
		local at = from:Lerp(to(), x) + swing * math.sin(x * math.pi)
		local way = at - last
		if way.Magnitude > 0.01 then
			local long = math.clamp(way.Magnitude * 6, 0.5, 2.6) * big
			tail.Size = Vector3.new(0.15, 0.15, long) * (1 - 0.4 * x)
			tail.CFrame = towards(at, at + way) * CFrame.new(0, 0, long / 2)
		end
		head.CFrame, last = CFrame.new(at), at
	end, function()
		Fx.fade(head, 0.1, { Size = Vector3.one * 0.7 * big })
		Fx.fade(tail, 0.1, { Size = Vector3.new(0.03, 0.03, 0.4) })
	end)
end

-- a thorn that shoots out of base and draws back into it
local function thorn(c: Context, base: CFrame, height: number, wide: number, colour: Color3, stay: number)
	local p = Fx.mesh(
		"fx_thorn",
		base,
		Vector3.new(wide * 0.6, 0.2, wide * 0.6),
		colour,
		if colour == VOID then MATTE else nil
	)
	if not p then
		return
	end
	local goal, size = Fx.fit("fx_thorn", base, Vector3.new(wide, height / 1.35, wide))
	tween(c, p, 0.07, { CFrame = goal, Size = size }, Enum.EasingStyle.Back)
	after(c, 0.07 + stay, function()
		Fx.morph(p, "fx_thorn", base * CFrame.new(0, -0.3, 0), Vector3.new(wide * 0.2, height * 0.5, wide * 0.2), 0.24)
	end)
end

-- the reaping cut: a purple crescent, dark behind and pale along the inside where a scythe is sharp. It stands for a few
-- frames and then closes like a hook. tilt rolls it (right side up), way is 1 for right to left and -1 for left to right
local function hook(c: Context, cf: CFrame, radius: number, tilt: number, way: number, thorns: number, hold: number?)
	local base = cf * CFrame.Angles(0, 0, rad(tilt))
	local stay = hold or 0.085
	local from = base * CFrame.Angles(0, rad(-38 * way), 0)
	local to = base * CFrame.Angles(0, rad(26 * way), 0)
	local layers: { any } = {
		{ 1.04, 3.2, VOID, 0.05 },
		{ 1, 2, ROYAL, 0.02 },
		{ 0.9, 1.2, BLOOM, 0 },
	}
	-- a level cut shows the camera its broad side, at full strength that is a disc of light round him
	local clear = if math.abs(tilt) < 15 then 0.45 else 0
	local drawn = false
	for i, layer in layers do
		local size = radius * layer[1]
		local p = Fx.mesh("fx_slash", from, Vector3.new(size, layer[2], size), layer[3], if i == 1 then MATTE else nil)
		if p then
			drawn = true
			p.Transparency = if i == 3 then clear * 1.5 else clear
			local shut = radius * (0.72 - 0.06 * i)
			Fx.morph(p, "fx_slash", to, Vector3.new(shut, 0.4, shut), 0.2, stay - layer[4])
		end
	end
	if not drawn then
		Fx.arc(cf, radius, tilt, ROYAL, 1.4, nil, 0.22, BLOOM)
	end
	-- its barbs point back to him, that is the way the hook pulls
	local count = some(c, thorns)
	for i = 1, count do
		local turn = to * CFrame.Angles(0, rad(-64 + 128 * (i - 0.5) / count), 0)
		local barb = turn * CFrame.new(0, 0, -radius * 0.98) * CFrame.Angles(rad(90 + 14 * way), 0, 0)
		thorn(c, barb, radius * between(0.2, 0.3), 0.7, if i % 3 == 0 then ROYAL else VOID, stay)
	end
end

-- a hand out of the grave: a wrist, four fingers and a thumb of thorn. open 1 is spread, 0 is a fist
local function hand(at: CFrame, size: number, colour: Color3): ((CFrame, number) -> (), (number) -> ())
	local parts: { { any } } = {}
	local function add(name: string, scale: Vector3, place: (number) -> CFrame)
		local tint = if name == "fx_thorn" then colour else VOID
		local p = Fx.mesh(name, at, scale * size, tint, if tint == VOID then MATTE else nil)
		if p then
			table.insert(parts, { p, name, scale * size, place })
		end
	end
	add("fx_shard", Vector3.new(1.5, 1.5, 1.2), function()
		return CFrame.new(0, 0, 0)
	end)
	for i = 1, 4 do
		local x = (i - 2.5) * 0.24
		add("fx_thorn", Vector3.new(0.42, if i == 1 or i == 4 then 0.85 else 1.05, 0.42), function(open)
			return CFrame.new(x * size, 1.5 * size, 0) * CFrame.Angles(rad(-95 + 80 * open), 0, rad(-x * 70 * open))
		end)
	end
	add("fx_thorn", Vector3.new(0.45, 0.7, 0.45), function(open)
		return CFrame.new(0.4 * size, 1 * size, 0) * CFrame.Angles(rad(-50 + 40 * open), 0, rad(-25 - 35 * open))
	end)
	local function place(cf: CFrame, open: number)
		for _, part in parts do
			local fitted = Fx.fit(part[2], cf * part[4](open), part[3])
			part[1].CFrame = fitted
		end
	end
	local function gone(time: number)
		for _, part in parts do
			Fx.fade(part[1], time, { Size = part[1].Size * 0.3 })
		end
	end
	place(at, 1)
	return place, gone
end

-- a purple crack in the ground, thin and dim, that goes out
local function rift(at: CFrame, from: Vector3, to: Vector3, time: number)
	local p = Fx.mesh("fx_crack", at, from, ROYAL)
	if p then
		p.Transparency = 0.3
		Fx.morph(p, "fx_crack", at, to, time, 0.1)
	end
end

-- a ring on the ground that shrinks to its middle
local function closing(at: Vector3, radius: number, time: number, colour: Color3)
	local flat = CFrame.new(at + Vector3.new(0, 0.12, 0))
	local p = Fx.mesh("fx_ring", flat, Vector3.new(radius, 1.4, radius), colour)
	if p then
		p.Transparency = 0.3
		Fx.morph(p, "fx_ring", flat, Vector3.new(radius * 0.12, 1, radius * 0.12), time)
	end
end

-- the hook goes in and pulls: a small closing crescent, two barbs through it and one drop of what it took
function noxling.impact(at: Vector3, from: Vector3, heavy: boolean)
	local look = towards(from, Vector3.new(at.X, from.Y, at.Z))
	local near = CFrame.new(at) * look.Rotation * CFrame.new(0, between(-0.1, 0.6), 1.2)
	local size = if heavy then 1.5 else 1
	local lean = between(20, 65) * (if math.random() < 0.5 then 1 else -1)
	-- the crescent faces the caster, its points come towards him
	local face = near * CFrame.Angles(0, 0, rad(lean)) * CFrame.Angles(rad(90), 0, 0)
	for i, colour in { GRAPE, BLOOM } do
		local r = size * (if i == 1 then 1.9 else 1.6)
		local p = Fx.mesh("fx_slash", face, Vector3.new(r, if i == 1 then 2.4 else 1.2, r), colour)
		if p then
			local shut = face * CFrame.Angles(0, rad(50), 0)
			Fx.morph(p, "fx_slash", shut, Vector3.new(r * 0.5, 0.4, r * 0.5), 0.17, 0.06)
		end
	end
	for i = 1, if heavy then 5 else 3 do
		local turn = near * CFrame.Angles(0, 0, rad(lean + i * 360 / (if heavy then 5 else 3)))
		local start = turn * CFrame.new(0, 2.5 * size, 0) * CFrame.Angles(rad(180), 0, 0)
		local barb = Fx.mesh("fx_thorn", start, Vector3.new(0.5, 1, 0.5) * size, if i % 2 == 0 then ROYAL else VOID)
		if barb then
			local inside = turn * CFrame.new(0, 0.7 * size, 0) * CFrame.Angles(rad(180), 0, 0)
			Fx.morph(barb, "fx_thorn", inside, Vector3.new(0.15, 0.6, 0.15) * size, 0.2, 0.05)
		end
	end
	if heavy then
		Fx.flare(near.Position, ROYAL, 3.4, 0.14)
	end
end

---------------------------------------------------------------- the combo

-- what he called comes: small souls drift from the front to the blade while it cuts
function noxling.beckon(c: Context)
	hook(c, chest(c) * CFrame.new(0.2, 0.3, -1.2), 7.2, 14, 1, 5)
	for i = 1, some(c, 3) do
		local from = (c.cf * CFrame.new(-4 + 2.6 * i, between(-1, 0.6), -8)).Position
		soul(c, from, blade(c), 0.24 + 0.05 * i, Vector3.new(0, 1.4, 0), 0.8)
	end
end

-- the ground opens along the way of the blade, left to right, and lets thorns out
function noxling.exhume(c: Context)
	hook(c, chest(c) * CFrame.new(0, 0.3, -1.2), 7.4, 38, -1, 4)
	local count = some(c, 7)
	for i = 1, count do
		after(c, 0.016 * i, function()
			local side = -1 + 2 * (i - 1) / math.max(count - 1, 1)
			local at = ground(c, -0.2) * CFrame.new(side * 6, 0, -6.4 + 2 * side * side)
			local lean = at * CFrame.Angles(rad(18), 0, rad(-side * 24))
			thorn(c, lean, between(2, 2.8) + side * 0.8, 1.3, if i % 3 == 0 then ROYAL else VOID, 0.16)
		end)
	end
end

function noxling.harrow(c: Context)
	if c.index == 1 then
		-- straight down, and the point in the ground
		hook(c, chest(c) * CFrame.new(0.4, 1.2, -1), 6.8, 82, 1, 3)
		local at = ground(c, 0.1) * CFrame.new(-0.8, 0, -5.4)
		rift(at, Vector3.new(0.8, 1, 0.8), Vector3.new(2.6, 1, 3), 0.6)
		for i = 1, some(c, 5) do
			local turn = at * CFrame.Angles(0, rad(i * 72 + 20), 0) * CFrame.new(0, -0.2, -0.9)
			thorn(c, turn * CFrame.Angles(rad(-26), 0, 0), between(1.2, 2), 0.9, VOID, 0.12)
		end
	else
		-- torn home: five furrows run towards him, each with a barb at its head
		local count = some(c, 5)
		for i = 1, count do
			local x = (i - (count + 1) / 2) * 1.7
			local from = ground(c, 0.15) * CFrame.new(x * 1.3, 0, -10.5 + math.abs(x) * 0.5)
			local to = ground(c, 0.15) * CFrame.new(x * 0.7, 0, -3)
			local line = thread(from.Position, to.Position, 0.12, ROYAL)
			line.Transparency = 0.2
			Fx.fade(line, 0.3, { CFrame = to, Size = Vector3.new(0.04, 0.04, 0.4) }, 0.08)
			local claw = Fx.mesh("fx_thorn", from, Vector3.new(1.2, 1.7, 1.2), if i % 2 == 0 then ROYAL else VOID)
			if claw then
				Fx.morph(claw, "fx_thorn", to, Vector3.new(0.7, 0.8, 0.7), 0.26)
			end
		end
		hook(c, chest(c) * CFrame.new(0.4, 0, -1.4), 5.4, 66, -1, 0)
	end
end

-- a whole ring at the height of a neck, and the threads of a web that snap towards the middle
function noxling.widow(c: Context)
	local at = chest(c) * CFrame.new(0, 0.5, 0)
	local reach = 7.6 * (1 + c.reach)
	hook(c, at, reach, 6, 1, 5, 0.1)
	after(c, 0.03, function()
		hook(c, at * CFrame.Angles(0, rad(170), 0), reach * 0.92, 4, 1, 0, 0.05)
	end)
	local count = some(c, 10)
	for i = 1, count do
		local turn = at * CFrame.Angles(0, rad(360 * i / count + 12), 0)
		local from = (turn * CFrame.new(0, between(-0.4, 0.4), -reach * 0.95)).Position
		local to = (turn * CFrame.new(0, 0, -1.6)).Position
		local line = thread(from, to, 0.05, if i % 3 == 0 then BLOOM else ROYAL)
		Fx.fade(
			line,
			0.24,
			{ CFrame = CFrame.new(to) * line.CFrame.Rotation, Size = Vector3.new(0.02, 0.02, 0.3) },
			0.09
		)
	end
end

-- while it hangs over him the dead of the street come to look
function noxling.toll(c: Context)
	for i = 1, some(c, 6) do
		after(c, 0.05 * i, function()
			local side = if i % 2 == 0 then 1 else -1
			local from = (ground(c, 0.4) * CFrame.new(side * between(3.5, 6), 0, -between(1, 4))).Position
			soul(c, from, blade(c), 0.34, Vector3.new(0, 1, 0) + c.cf.RightVector * side * 1.5)
		end)
	end
end

function noxling.rites(c: Context)
	local at = chest(c) * CFrame.new(0, 0.7, -1.4)
	local reach = 8.6 * (1 + c.reach)
	hook(c, at, reach, 52, 1, 8, 0.12)
	after(c, 0.035, function()
		hook(c, at * CFrame.new(0.6, 0.2, 0.6), reach * 0.7, 60, 1, 0, 0.06)
	end)
	local floor = ground(c, 0.1) * CFrame.new(-1.6, 0, -6)
	rift(floor * CFrame.Angles(0, rad(35), 0), Vector3.new(1, 1, 1.4), Vector3.new(3, 1, 4.6), 0.7)
	closing(floor.Position, 7, 0.32, ROYAL)
	Fx.flare((at * CFrame.new(-1, -0.4, -reach * 0.8)).Position, ROYAL, 4.6, 0.16)
end

---------------------------------------------------------------- Q: widow's crescent

-- a thin halo follows the point while the scythe wheels over his head
function noxling.wheel(c: Context)
	local last = c.tip()
	during(c, 0.26, function()
		local at = c.tip()
		if (at - last).Magnitude > 0.5 then
			Fx.fade(thread(last, at, 0.1, ROYAL), 0.2, { Transparency = 1 }, 0.04)
			last = at
		end
	end, function() end)
end

function noxling.crescent(c: Context)
	local reach = 1 + c.reach
	local far, time = 30 * reach, 0.3
	local from = chest(c) * CFrame.new(0, 0.2, -2) * CFrame.Angles(0, 0, rad(12))
	hook(c, chest(c) * CFrame.new(0.1, 0.4, -1), 6.6, 20, 1, 0, 0.05)
	-- the edge that came off: it turns slowly and widens until it is as broad as the hit
	for i, layer in { { 1, 3, VOID }, { 0.96, 1.9, ROYAL }, { 0.86, 1.1, BLOOM } } :: { any } do
		local size = 4.6 * layer[1]
		local p = Fx.mesh("fx_slash", from, Vector3.new(size, layer[2], size), layer[3], if i == 1 then MATTE else nil)
		if p then
			local goal = from * CFrame.new(0, 0, -far + 5) * CFrame.Angles(0, 0, rad(-24))
			local cf, big = Fx.fit("fx_slash", goal, Vector3.new(7 * layer[1], layer[2], 7 * layer[1]))
			tween(c, p, time, { CFrame = cf, Size = big }, Enum.EasingStyle.Sine)
			after(c, time, function()
				Fx.morph(p, "fx_slash", goal * CFrame.new(0, 0, -1), Vector3.new(4, 0.3, 4), 0.2)
			end)
		end
	end
	-- the poison it drips stands up as thorns on both sides of its way
	local count = some(c, 12)
	for i = 1, count do
		after(c, time * i / count, function()
			local side = if i % 2 == 0 then 1 else -1
			local wide = 2 + 3.6 * i / count
			local at = ground(c, -0.2) * CFrame.new(side * wide, 0, -3 - (far - 4) * i / count)
			local lean = at * CFrame.Angles(rad(-16), 0, rad(side * 26))
			thorn(c, lean, between(1.4, 2.4), 1, if i % 3 == 0 then ROYAL else VOID, 0.22)
		end)
	end
end

---------------------------------------------------------------- E: gravepull

type Grave = { at: CFrame, place: (CFrame, number) -> (), gone: (number) -> () }
local graves: { [Model]: { Grave } } = setmetatable({}, { __mode = "k" }) :: any

local function fill(c: Context)
	for _, g in graves[c.char] or {} do
		g.gone(0.2)
	end
	graves[c.char] = nil
end

-- the butt of the scythe knocks on the ground
function noxling.knock(c: Context)
	local at = ground(c, 0.1) * CFrame.new(1.8, 0, -1.1)
	closing(at.Position, 4.5, 0.3, ROYAL)
	rift(at, Vector3.new(0.5, 1, 0.5), Vector3.new(1.5, 1, 1.7), 0.5)
end

-- as his claw comes up theirs do, all round, reaching over the middle
function noxling.hands(c: Context)
	fill(c)
	local mine: { Grave } = {}
	graves[c.char] = mine
	local reach = 1 + c.reach
	local count = some(c, 9)
	closing(c.floor, 15 * reach, 0.5, GRAPE)
	for i = 1, count do
		-- none straight behind him, that is where the camera is
		local turn = ground(c, 0) * CFrame.Angles(0, rad(-128 + 256 * (i - 1) / math.max(count - 1, 1)), 0)
		local far = (if i % 2 == 0 then 8 else 12.5) * reach
		local base = turn * CFrame.new(0, 0, -far) * CFrame.Angles(0, rad(180 + between(-18, 18)), 0)
		local size = between(1.5, 2.1)
		local place, gone = hand(base * CFrame.new(0, -4, 0), size, if i % 3 == 0 then ROYAL else GRAPE)
		local g = { at = base, place = place, gone = gone }
		table.insert(mine, g)
		local late = 0.02 * (i % 4)
		during(c, 0.2 + late, function(t)
			local x = math.clamp((t - late) / 0.18, 0, 1)
			x = 1 - (1 - x) ^ 3
			place(base * CFrame.new(0, -4 + 3.7 * x, 0) * CFrame.Angles(rad(-14 * x), 0, 0), 0.3 + 0.7 * x)
		end, function() end)
		rift(base * CFrame.new(0, 0.1, 0), Vector3.new(0.5, 1, 0.5), Vector3.new(1.4, 1, 1.4), 0.5)
	end
	c.cleanup(function()
		if graves[c.char] == mine then
			fill(c)
		end
	end)
end

-- he makes a fist and so do they, and the ground goes with them
function noxling.drag(c: Context)
	local mine = graves[c.char] or {}
	graves[c.char] = nil
	local floor = ground(c, 0)
	for _, g in mine do
		local from = g.at
		local home = floor.Position + (from.Position - floor.Position).Unit * 3.6
		local to = CFrame.new(home) * from.Rotation
		during(c, 0.2, function(t)
			local x = t / 0.2
			g.place(
				from:Lerp(to, x * x) * CFrame.new(0, -0.3 - 1.4 * x, 0) * CFrame.Angles(rad(-14 - 34 * x), 0, 0),
				1 - x
			)
		end, function()
			g.gone(0.18)
		end, true)
		local line = thread(from.Position + Vector3.new(0, 0.15, 0), home + Vector3.new(0, 0.15, 0), 0.14, ROYAL)
		line.Transparency = 0.2
		Fx.fade(
			line,
			0.34,
			{ CFrame = CFrame.new(home) * line.CFrame.Rotation, Size = Vector3.new(0.03, 0.03, 0.4) },
			0.1
		)
	end
	hook(c, chest(c) * CFrame.new(0.3, 0.6, -1.2), 7.6, 72, 1, 6, 0.11)
	closing(floor.Position, 17 * (1 + c.reach), 0.3, ROYAL)
	Fx.flare((c.cf * CFrame.new(-0.4, 0.4, -5)).Position, ROYAL, 5, 0.16)
end

---------------------------------------------------------------- R: withering hex

-- the haft goes in and the circle is laid out, thin as chalk
function noxling.stake(c: Context)
	local at = CFrame.new(c.floor + Vector3.new(0, 0.12, 0))
	local size = 13.5 * (1 + c.reach)
	rift(ground(c, 0.1) * CFrame.new(0.8, 0, -1.1), Vector3.new(0.6, 1, 0.6), Vector3.new(2.2, 1, 2.4), 0.6)
	local rune = Fx.mesh("fx_rune_circle", at, Vector3.new(size, 1, size), GRAPE)
	if rune then
		rune.Transparency = 1
		local turn = at * CFrame.Angles(0, rad(-70), 0)
		tween(
			c,
			rune,
			0.72,
			{ Transparency = 0.72, CFrame = Fx.fit("fx_rune_circle", turn, Vector3.new(size, 1, size)) },
			Enum.EasingStyle.Quad
		)
		after(c, 0.74, function()
			rune.Color = ROYAL
			rune.Transparency = 0.35
			Fx.morph(
				rune,
				"fx_rune_circle",
				turn * CFrame.Angles(0, rad(-40), 0),
				Vector3.new(size * 0.5, 1, size * 0.5),
				0.6,
				0.06
			)
		end)
	end
end

-- his claw leaves a lit scratch in the floor as he goes round
function noxling.scratch(c: Context)
	local function low(): Vector3
		local at = c.hand("left").Position
		return Vector3.new(at.X, c.floor.Y + 0.14, at.Z)
	end
	local last = low()
	during(c, 0.38, function()
		local at = low()
		if (at - last).Magnitude > 0.35 then
			Fx.fade(
				thread(last, at, 0.16, if math.random() < 0.3 then BLOOM else ROYAL),
				0.35,
				{ Transparency = 1 },
				0.35
			)
			last = at
		end
	end, function() end)
end

-- the claw goes up and the curse stands up out of the ring, leaning in over everybody inside
function noxling.hex(c: Context)
	local reach = 1 + c.reach
	local floor = ground(c, -0.3)
	for ring = 1, 2 do
		after(c, 0.05 * (ring - 1), function()
			local count = some(c, if ring == 1 then 9 else 14)
			for i = 1, count do
				local angle = -140 + 280 * (i - 0.5) / count
				local far = (if ring == 1 then 6.5 else 12.5) * reach
				local at = floor * CFrame.Angles(0, rad(angle), 0) * CFrame.new(0, 0, -far)
				local lean = at * CFrame.Angles(rad(24), rad(between(-20, 20)), 0)
				thorn(
					c,
					lean,
					(if ring == 1 then 2.6 else 4.4) + between(-0.5, 0.7),
					1.9,
					if i % 3 == 0 then ROYAL else VOID,
					0.3
				)
			end
		end)
	end
	-- the word of it, for a moment, over the open hand
	local palm = c.hand("left").Position
	for i, size in { 1.5, 0.95 } do
		local face = CFrame.new(palm + Vector3.new(0, 0.8, 0)) * c.cf.Rotation * CFrame.Angles(rad(90), 0, 0)
		local seal = Fx.mesh("fx_rune_circle", face, Vector3.new(size, 1, size) * 0.5, if i == 1 then ROYAL else BLOOM)
		if seal then
			local turn = face * CFrame.Angles(0, rad(if i == 1 then 80 else -80), 0)
			Fx.morph(seal, "fx_rune_circle", turn, Vector3.new(size, 1, size), 0.4, 0.05)
		end
	end
	for i = 1, some(c, 7) do
		local from = (floor * CFrame.Angles(0, rad(-120 + 40 * (i - 1)), 0) * CFrame.new(0, 1, -between(7, 11))).Position
		soul(c, from, function()
			return c.hand("left").Position
		end, 0.36 + 0.03 * i, Vector3.new(0, 2.5, 0))
	end
end

---------------------------------------------------------------- C: soul sip

function noxling.sip(c: Context)
	local reach = 10.5 * (1 + c.reach)
	local at = chest(c) * CFrame.new(0, 0.1, -0.6)
	hook(c, at, reach, 13, -1, 9, 0.12)
	after(c, 0.03, function()
		hook(c, at * CFrame.new(0, 0.3, 0.8), reach * 0.66, 18, -1, 0, 0.05)
	end)
	-- what came out hangs in the air for a moment before he calls it
	local count = some(c, 9)
	for i = 1, count do
		local turn = at * CFrame.Angles(0, rad(-62 + 124 * (i - 1) / math.max(count - 1, 1)), 0)
		local from = (turn * CFrame.new(0, between(-0.8, 1.4), -between(5.5, 9))).Position
		after(c, 0.05 + 0.03 * i, function()
			soul(c, from, function()
				return c.hand("left").Position
			end, 0.42, Vector3.new(0, between(0.8, 2.2), 0), 1.15)
		end)
	end
end

-- it goes down: the cup in his hand closes, and one warm ring runs through him
function noxling.drink(c: Context)
	local function mouth(): Vector3
		local head = c.char:FindFirstChild("Head") :: BasePart?
		return if head
			then (head.CFrame * CFrame.new(0, -0.2, -0.6)).Position
			else (c.cf * CFrame.new(0, 1.6, -0.6)).Position
	end
	for i = 1, some(c, 4) do
		after(c, 0.05 * i, function()
			soul(c, c.hand("left").Position, mouth, 0.14, Vector3.new(0, 0.5, 0), 0.7)
		end)
	end
	after(c, 0.26, function()
		Fx.flare(mouth(), ROYAL, 2.6, 0.2)
		closing(c.floor, 5, 0.4, ROYAL)
	end)
end

---------------------------------------------------------------- X: black eclipse

-- the middle of the area that is really hit: ahead and range in Data/Kits/noxling.luau
local AHEAD, WIDE = 13, 20
local MOON = 5.4

type Moon = { body: Part, rings: { MeshPart }, at: Vector3, lines: { Part } }
local moons: { [Model]: Moon } = setmetatable({}, { __mode = "k" }) :: any

-- the rings face the camera, so the moon always has its rim
local function hang(m: Moon, at: Vector3, spin: number, size: number)
	m.at = at
	m.body.CFrame = CFrame.new(at)
	local camera = workspace.CurrentCamera
	local eye = if camera then camera.CFrame.Position else at + Vector3.zAxis
	local face = CFrame.lookAt(at, eye) * CFrame.Angles(rad(90), 0, 0)
	for i, ring in m.rings do
		local r = MOON * size * (if i == 1 then 1.06 else 1.3)
		local fitted, big =
			Fx.fit("fx_ring", face * CFrame.Angles(0, spin * (if i == 1 then 1 else -0.6), 0), Vector3.new(r, 1, r))
		ring.CFrame, ring.Size = fitted, big
	end
end

local function set(m: Moon, time: number)
	Fx.fade(m.body, time, { Size = Vector3.one * MOON })
	for _, ring in m.rings do
		Fx.fade(ring, time, { Size = ring.Size * 0.5 })
	end
	for _, line in m.lines do
		line:Destroy()
	end
	table.clear(m.lines)
end

-- the sky goes the colour of a bruise, on the caster's own screen only, and always comes back
local function dusk(c: Context, time: number)
	if not c.mine then
		return
	end
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name, grade.Parent = "NoxlingEclipse", Lighting
	TweenService:Create(grade, TweenInfo.new(0.7 / c.speed), {
		Brightness = 0.01,
		Contrast = 0.04,
		Saturation = -0.3,
		TintColor = Color3.fromRGB(206, 168, 236),
	}):Play()
	local lifted = false
	local function lift()
		if lifted then
			return
		end
		lifted = true
		TweenService:Create(grade, TweenInfo.new(0.4 / c.speed), {
			Brightness = 0,
			Contrast = 0,
			Saturation = 0,
			TintColor = Color3.new(1, 1, 1),
		}):Play()
		after(c, 0.45, function()
			grade:Destroy()
		end)
	end
	after(c, time, lift)
	c.cleanup(lift)
end

function noxling.vigil(c: Context)
	dusk(c, 2.35)
	-- where it will come down, so nobody has to guess
	local middle = ground(c, 0.12) * CFrame.new(0, 0, -AHEAD)
	local size = WIDE * (1 + c.reach)
	local mark = Fx.mesh("fx_rune_circle", middle, Vector3.new(size, 1, size), GRAPE)
	if mark then
		mark.Transparency = 1
		local goal, big = Fx.fit("fx_rune_circle", middle * CFrame.Angles(0, rad(120), 0), Vector3.new(size, 1, size))
		tween(c, mark, 2.1, { Transparency = 0.82, CFrame = goal, Size = big }, Enum.EasingStyle.Sine)
		local function close()
			Fx.fade(mark, 0.3, {})
		end
		after(c, 2.25, close)
		c.cleanup(close)
	end
	for i = 1, some(c, 14) do
		after(c, 0.07 * i, function()
			local side = if i % 2 == 0 then 1 else -1
			local from = (ground(c, 0.3) * CFrame.new(side * between(3, 7), 0, -between(0, 6))).Position
			soul(c, from, blade(c), 0.5, c.cf.RightVector * side * 2 + Vector3.new(0, 1, 0))
		end)
	end
end

-- the ring he drew shuts, and there is the moon, black
function noxling.eclipse(c: Context)
	local old = moons[c.char]
	if old then
		set(old, 0.1)
	end
	local at = (ground(c, 16.5) * CFrame.new(-3.5, 0, -AHEAD - 9)).Position
	local body = Fx.neon(Vector3.one * MOON * 2, CFrame.new(at), VOID, Enum.PartType.Ball)
	body.Material = MATTE
	local rings: { MeshPart } = {}
	for i = 1, 2 do
		local ring = Fx.mesh("fx_ring", CFrame.new(at), Vector3.new(1, 1, 1), if i == 1 then BLOOM else ROYAL)
		if ring then
			ring.Transparency = if i == 1 then 0.05 else 0.45
			table.insert(rings, ring)
		end
	end
	local m: Moon = { body = body, rings = rings, at = at, lines = {} }
	moons[c.char] = m
	during(c, 0.7, function(t)
		local x = math.min(t / 0.16, 1)
		local size = 1 + 0.9 * (1 - x) * (1 - x)
		body.Size = Vector3.one * MOON * 2 * math.min(1, 0.3 + x)
		hang(m, at, t * 0.8, size)
	end, function() end)
	Fx.flare(at, ROYAL, 22, 0.24)
	c.cleanup(function()
		if moons[c.char] == m then
			moons[c.char] = nil
			set(m, 0.4)
		end
	end)
end

-- the hook is in: threads run from the point to the moon, and it comes a little way
function noxling.wrench(c: Context)
	local m = moons[c.char]
	if not m then
		return
	end
	local from = m.at
	local to = from + (c.cf.Position - from).Unit * 3.5 - Vector3.new(0, 1, 0)
	for i = 1, 3 do
		table.insert(m.lines, thread(c.tip(), from, if i == 1 then 0.16 else 0.07, if i == 1 then BLOOM else ROYAL))
	end
	during(c, 0.52, function(t)
		local x = 1 - (1 - math.min(t / 0.12, 1)) ^ 3
		-- it strains against him as long as he hangs there
		local shake = Vector3.new(math.sin(t * 90), math.cos(t * 70), 0) * 0.14
		hang(m, from:Lerp(to, x) + shake, 0.6 + t, 1)
		local tip = c.tip()
		for i, line in m.lines do
			local turn = CFrame.lookAt(m.at, tip) * CFrame.Angles(0, 0, rad(120 * i))
			local hold = (turn * CFrame.new(0, MOON * 0.8, 0)).Position
			local length = (hold - tip).Magnitude
			line.Size = Vector3.new(line.Size.X, line.Size.Y, length)
			line.CFrame = towards(tip, hold) * CFrame.new(0, 0, -length / 2)
		end
	end, function() end)
	Fx.flare(c.tip(), BLOOM, 3.5, 0.16)
	closing((ground(c, 0) * CFrame.new(0, 0, -AHEAD)).Position, WIDE * (1 + c.reach), 0.45, ROYAL)
end

-- from here on it falls; told a moment before the blow so that both arrive together
function noxling.plunge(c: Context)
	local m = moons[c.char]
	if not m then
		return
	end
	local from = m.at
	local to = (ground(c, 1.5) * CFrame.new(0, 0, -AHEAD)).Position
	for _, line in m.lines do
		Fx.fade(line, 0.15, { Size = Vector3.new(0.02, 0.02, line.Size.Z) })
	end
	table.clear(m.lines)
	during(c, 0.2, function(t)
		local x = t / 0.2
		hang(m, from:Lerp(to, x * x), 1.2 + t * 3, 1 + 0.1 * x)
	end, function() end)
end

function noxling.black(c: Context)
	local reach = 1 + c.reach
	local floor = ground(c, 0) * CFrame.new(0, 0, -AHEAD)
	local m = moons[c.char]
	moons[c.char] = nil
	if m then
		hang(m, floor.Position + Vector3.new(0, 1.5, 0), 2, 1.1)
		for _, line in m.lines do
			line:Destroy()
		end
		-- it does not burst, it goes under
		Fx.fade(m.body, 0.5, { CFrame = floor * CFrame.new(0, -5, 0), Size = Vector3.one * MOON * 1.5 }, 0.12)
		for i, ring in m.rings do
			local flat = floor * CFrame.new(0, 0.3 * i, 0)
			local r = WIDE * reach * (if i == 1 then 1 else 0.7)
			Fx.morph(ring, "fx_ring", flat, Vector3.new(r, 1, r), 0.5)
		end
	end
	Fx.flare(floor.Position + Vector3.new(0, 2, 0), ROYAL, 16, 0.18)
	hook(c, chest(c) * CFrame.new(0, 0.8, -1), 8, 80, 1, 0, 0.1)
	for i = 1, 4 do
		rift(
			floor * CFrame.new(0, 0.12, 0) * CFrame.Angles(0, rad(i * 90 + 25), 0),
			Vector3.new(3, 1, 3),
			Vector3.new(9, 1, 9),
			0.8
		)
	end
	-- a crown closes over the place, ring after ring from the outside in
	for ring = 1, 3 do
		after(c, 0.06 * (ring - 1), function()
			local count = some(c, 17 - ring * 3)
			for i = 1, count do
				local turn = floor * CFrame.Angles(0, rad(360 * i / count + ring * 13), 0)
				local base = turn
					* CFrame.new(0, -0.5, -WIDE * reach * (1.08 - 0.25 * ring))
					* CFrame.Angles(rad(20 + ring * 6), 0, 0)
				thorn(
					c,
					base,
					3.6 + ring * 1.3 + between(-0.6, 0.8),
					2.3,
					if i % 4 == 0 then ROYAL else VOID,
					0.5 - 0.05 * ring
				)
			end
		end)
	end
	-- and what was in it goes home to the blade
	for i = 1, some(c, 10) do
		after(c, 0.25 + 0.03 * i, function()
			local from = (floor * CFrame.Angles(0, rad(36 * i), 0) * CFrame.new(0, 1, -between(4, 12))).Position
			soul(c, from, blade(c), 0.45, Vector3.new(0, between(3, 6), 0), 1.3)
		end)
	end
end

return noxling
