--!strict
-- the effects of the umbral kit. Data/Kits/umbral.luau names them (fx = "slit") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: ink, not light. Every shape is black with one thin violet edge, stands for two or three frames and then
-- breaks into slivers. Nothing glows wide, only edges and needle tips are bright.
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local INK = Color3.fromRGB(13, 11, 20)
local DUSK = Color3.fromRGB(44, 38, 64)
local EDGE = Color3.fromRGB(128, 108, 214)
local PALE = Color3.fromRGB(208, 200, 250)
local MATTE = Enum.Material.SmoothPlastic
local rad = math.rad
-- the shard mesh stands up; this lays it along the way it flies
local LAY = CFrame.Angles(rad(-90), 0, 0)

local umbral = {}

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

local function finish(colour: Color3): Enum.Material?
	return if colour == INK or colour == DUSK then MATTE else nil
end

local function towards(from: Vector3, to: Vector3): CFrame
	local steep = math.abs((to - from).Unit.Y) > 0.98
	return CFrame.lookAt(from, to, if steep then Vector3.xAxis else Vector3.yAxis)
end

-- a long thin splinter lying along the line it flies, black or lit
local function sliver(from: Vector3, to: Vector3, length: number, width: number, colour: Color3, time: number)
	local way = to - from
	if way.Magnitude < 0.05 then
		return
	end
	local look = towards(from, to)
	local scale = Vector3.new(width, length / 1.4, width)
	local shard = Fx.mesh("fx_shard", look * LAY, scale, colour, finish(colour))
	if shard then
		Fx.morph(shard, "fx_shard", (look + way) * LAY, scale * Vector3.new(0.2, 0.7, 0.2), time)
	else
		local p = Fx.neon(Vector3.new(0.14 * width, 0.14 * width, length), look, colour)
		Fx.fade(p, time, { CFrame = look + way, Size = Vector3.new(0.03, 0.03, length) })
	end
end

-- a cut: a black crescent with a lit rim that turns on through the blow, then breaks into slivers along its edge.
-- tilt rolls it (right side up), way is 1 for right to left and -1 for left to right
local function cut(c: Context, cf: CFrame, radius: number, tilt: number, way: number, slivers: number, hold: number?)
	local base = cf * CFrame.Angles(0, 0, rad(tilt))
	local stay = (hold or 0.05) + 0.03
	local from = base * CFrame.Angles(0, rad(-34 * way), 0)
	local to = base * CFrame.Angles(0, rad(20 * way), 0)
	local rim = Fx.mesh("fx_slash", from, Vector3.new(radius, 1.4, radius), EDGE)
	local body = Fx.mesh("fx_slash", from, Vector3.new(radius * 0.94, 2.6, radius * 0.94), INK, MATTE)
	if rim and body then
		Fx.morph(rim, "fx_slash", to, Vector3.new(radius * 1.05, 0.5, radius * 1.05), 0.17, stay)
		Fx.morph(body, "fx_slash", to, Vector3.new(radius * 1.02, 0.8, radius * 0.98), 0.22, stay)
	else
		Fx.arc(cf, radius, tilt, INK, 1.4, nil, 0.2, EDGE)
	end
	if slivers == 0 then
		return
	end
	after(c, stay + 0.03, function()
		local count = some(c, slivers)
		for i = 1, count do
			local turn = to * CFrame.Angles(0, rad(-62 + 124 * (i - 0.5) / count + between(-6, 6)), 0)
			local at = turn * CFrame.new(0, 0, -radius * between(0.86, 1.02))
			local out = turn * CFrame.new(-1.6 * way, between(-0.5, 0.7), -radius * between(1.1, 1.35))
			local colour = if i % 3 == 0 then EDGE else INK
			sliver(at.Position, out.Position, between(0.7, 1.5), between(0.5, 0.9), colour, 0.26)
		end
	end)
end

-- a thrust: one needle of ink with a lit core
local function needle(cf: CFrame, length: number, width: number, time: number)
	for i, colour in { INK, PALE } do
		local wide = if i == 1 then width else width * 0.35
		local p = Fx.mesh("fx_shard", cf * LAY, Vector3.new(wide, length / 2.4, wide), colour, finish(colour))
		if p then
			local goal = Vector3.new(wide * 0.15, length / 1.4, wide * 0.15)
			Fx.morph(p, "fx_shard", cf * CFrame.new(0, 0, -length * 0.12) * LAY, goal, time)
		end
	end
end

-- a black stain that spreads on the ground, stays and shrinks away
local function stain(c: Context, at: Vector3, radius: number, grow: number, stay: number)
	local flat = CFrame.new(at + Vector3.new(0, 0.07, 0)) * CFrame.Angles(0, 0, rad(90))
	local pool = Fx.neon(Vector3.new(0.06, 1, 1), flat, INK, Enum.PartType.Cylinder)
	-- a wide pool swallows everybody's legs unless the ground shows through
	pool.Material, pool.Transparency = MATTE, math.clamp(0.12 + radius * 0.035, 0.2, 0.55)
	local info = TweenInfo.new(grow / c.speed, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	TweenService:Create(pool, info, { Size = Vector3.new(0.06, radius * 2, radius * 2) }):Play()
	after(c, grow + stay, function()
		Fx.fade(pool, 0.5, { Size = Vector3.new(0.06, radius * 1.5, radius * 1.5) })
	end)
end

-- a lit crack in the ground that opens and goes out
local function split(at: CFrame, from: Vector3, to: Vector3, time: number)
	local crack = Fx.mesh("fx_crack", at, from, EDGE)
	if crack then
		crack.Transparency = 0.25
		Fx.morph(crack, "fx_crack", at, to, time, 0.08)
	end
end

-- what is left standing where he was: his own shape in ink, coming apart
local function ghost(c: Context, move: CFrame, drift: Vector3, time: number, clear: number)
	local root = c.root.CFrame
	for _, p in c.char:GetChildren() do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 1 then
			local at = root * move * root:ToObjectSpace(p.CFrame)
			local shade = Fx.neon(p.Size * 0.98, at, INK)
			shade.Material, shade.Transparency = MATTE, clear
			Fx.fade(shade, time, { CFrame = at + drift, Size = p.Size * 0.45, Color = DUSK })
		end
	end
end

-- gone for a few frames; whatever happens he is back when the move ends
local function vanish(c: Context, time: number)
	local hidden: { any } = {}
	for _, d in c.char:GetDescendants() do
		if (d:IsA("BasePart") or d:IsA("Decal")) and (d :: any).LocalTransparencyModifier < 1 then
			(d :: any).LocalTransparencyModifier = 1
			table.insert(hidden, d)
		end
	end
	local function back()
		for _, d in hidden do
			d.LocalTransparencyModifier = 0
		end
		table.clear(hidden)
	end
	after(c, time, back)
	c.cleanup(back)
end

-- the night falls on the caster's own screen only, and always lifts again
local function night(c: Context, time: number)
	if not c.mine then
		return
	end
	local dark = Instance.new("ColorCorrectionEffect")
	dark.Name, dark.Parent = "UmbralNight", Lighting
	TweenService:Create(dark, TweenInfo.new(0.5 / c.speed), {
		-- colder and greyer rather than darker: he and his shadows are black already
		Brightness = 0.01,
		Contrast = -0.04,
		Saturation = -0.55,
		TintColor = Color3.fromRGB(176, 168, 214),
	}):Play()
	local lifted = false
	local function lift()
		if lifted then
			return
		end
		lifted = true
		TweenService:Create(dark, TweenInfo.new(0.35 / c.speed), {
			Brightness = 0,
			Contrast = 0,
			Saturation = 0,
			TintColor = Color3.new(1, 1, 1),
		}):Play()
		after(c, 0.4, function()
			dark:Destroy()
		end)
	end
	after(c, time, lift)
	c.cleanup(lift)
end

local function chest(c: Context): CFrame
	return c.cf * CFrame.new(0, 0.2, 0)
end

-- the caster's facing, standing on the ground
local function ground(c: Context, up: number): CFrame
	return CFrame.new(c.floor + Vector3.new(0, up, 0)) * c.cf.Rotation
end

-- what a blade leaves on a body: two crossed black splinters with one lit edge, no star and no white
function umbral.impact(at: Vector3, from: Vector3, heavy: boolean)
	local look = towards(from, Vector3.new(at.X, from.Y, at.Z))
	local near = CFrame.new(at) * look.Rotation * CFrame.new(0, between(-0.1, 0.7), 1.1)
	local size = if heavy then 1.5 else 1
	local lean = between(25, 60) * (if math.random() < 0.5 then 1 else -1)
	for i, roll in if heavy then { lean, lean - 85, lean + 42 } else { lean, lean - 80 } do
		local line = near * CFrame.Angles(0, 0, rad(roll))
		local long = size * (if i == 1 then 5 else 3.4)
		for layer, colour in { INK, if i == 1 then PALE else EDGE } do
			local wide = size * (if layer == 1 then 0.34 else 0.1)
			local p = Fx.neon(Vector3.new(long * 0.5, wide, 0.05), line * CFrame.new(0, 0, layer * 0.04), colour)
			if layer == 1 then
				p.Material = MATTE
			end
			Fx.fade(p, 0.16, { Size = Vector3.new(long * 1.25, 0.02, 0.02) }, 0.045)
		end
	end
	for _ = 1, if heavy then 6 else 3 do
		local out = near * CFrame.Angles(0, 0, rad(between(0, 360))) * CFrame.new(between(1.6, 2.8) * size, 0, -between(0.5, 2))
		sliver(near.Position, out.Position, between(0.6, 1.2), 0.5, if math.random() < 0.3 then EDGE else INK, 0.26)
	end
end

---------------------------------------------------------------- the combo

function umbral.slit(c: Context)
	cut(c, chest(c) * CFrame.new(0.2, 0.4, -1.2), 5.4, 34, 1, 5)
end

-- the reversed blade opens from low right to high left, steep and thin, a second claw of ink right behind it
function umbral.backfang(c: Context)
	local at = chest(c) * CFrame.new(-0.3, 0.2, -1.4)
	cut(c, at, 5.6, -58, 1, 5)
	after(c, 0.03, function()
		cut(c, at * CFrame.new(0.7, -0.3, 0.5), 4.2, -66, 1, 3)
	end)
end

-- a ring round the ankles in two halves, one chasing the other
function umbral.reap(c: Context)
	local at = ground(c, 0.7)
	local reach = 6.4 * (1 + c.reach)
	cut(c, at, reach, 3, -1, 7, 0.06)
	after(c, 0.04, function()
		cut(c, at * CFrame.Angles(0, rad(170), 0), reach * 0.9, -3, -1, 5, 0.04)
	end)
	Fx.wisps(c.floor + Vector3.new(0, 0.4, 0), DUSK, some(c, 7), 2, 5)
end

function umbral.fang(c: Context)
	if c.index == 1 then
		-- straight down on the left: a tooth driven in from above
		local top = (chest(c) * CFrame.new(-1.3, 2.6, -2.8)).Position
		local foot = Vector3.new(top.X, c.floor.Y + 0.2, top.Z)
		needle(towards(top, foot), top.Y - foot.Y + 1, 1.8, 0.2)
		for i = 1, some(c, 5) do
			local turn = CFrame.new(foot) * CFrame.Angles(0, rad(i * 72 + between(-20, 20)), 0)
			sliver(foot, (turn * CFrame.new(0, between(1, 2), -2.4)).Position, 1, 0.7, INK, 0.28)
		end
	else
		-- a lance from the right shoulder, and the small dark mouth it leaves
		local at = chest(c) * CFrame.new(1.8, 0.7, -1.5) * CFrame.Angles(0, rad(12), 0)
		needle(at, 8.5, 1.6, 0.2)
		cut(c, at * CFrame.new(0, 0, -4) * CFrame.Angles(rad(90), 0, 0), 1.5, 0, 1, 0)
		Fx.streaks(at * CFrame.new(0, 0, -3), EDGE, some(c, 4), 1.6)
	end
end

-- the coil comes apart as smoke, and he is not there
function umbral.gone(c: Context)
	ghost(c, CFrame.new(), Vector3.new(0, 0.6, 0), 0.4, 0.25)
	Fx.wisps(c.cf.Position, DUSK, some(c, 8), 2.4, 4)
	vanish(c, 0.05)
end

function umbral.cross(c: Context)
	local at = chest(c) * CFrame.new(0, 0.2, -1)
	local reach = 6.6 * (1 + c.reach)
	cut(c, at, reach, 34, 1, 7, 0.07)
	after(c, 0.02, function()
		cut(c, at * CFrame.new(0, 0, -0.3), reach * 0.9, -36, -1, 7, 0.07)
	end)
	Fx.flare((at * CFrame.new(0, 0, -reach * 0.8)).Position, EDGE, 4.5, 0.16)
	Fx.wisps(c.floor + Vector3.new(0, 0.5, 0), DUSK, some(c, 6), 2.2, 5)
end

---------------------------------------------------------------- Q: blackglass rush

-- where each caster began his rush, so the wound can open along the way he really went
local began: { [Model]: CFrame } = setmetatable({}, { __mode = "k" }) :: any

function umbral.coil(c: Context)
	stain(c, c.floor, 2.6, 0.14, 0.12)
	Fx.wisps(c.floor + Vector3.new(0, 0.3, 0), DUSK, some(c, 5), 1.6, 2)
end

function umbral.rush(c: Context)
	began[c.char] = c.cf
	ghost(c, CFrame.new(), c.cf.LookVector * 1.5, 0.45, 0.25)
	vanish(c, 0.08)
end

function umbral.pass(c: Context)
	local from = began[c.char] or c.cf * CFrame.new(0, 0, 24)
	local way = c.cf.Position - from.Position
	local length = way.Magnitude
	if length > 2 then
		-- one sheet of black glass as long as the run, its upper edge lit
		-- only the last of it: the camera follows a dozen studs behind and would have the rest in its lens
		local seen = math.min(length, 9)
		local middle = CFrame.lookAt(c.cf.Position, c.cf.Position + way) * CFrame.new(0, 0.1, seen / 2)
		local sheet = Fx.neon(Vector3.new(0.05, 0.9, seen), middle, INK)
		sheet.Material = MATTE
		Fx.fade(sheet, 0.22, { Size = Vector3.new(0.02, 0.02, seen) }, 0.05)
		local edge = Fx.neon(Vector3.new(0.05, 0.05, seen), middle * CFrame.new(0, 0.45, 0), EDGE)
		Fx.fade(edge, 0.16, { CFrame = middle, Size = Vector3.new(0.02, 0.02, seen) }, 0.05)
		for i = 1, some(c, 3) do
			ghost(c, CFrame.new(0, 0, length * i / 4), way.Unit * 1.2, 0.2 + i * 0.05, 0.45 + i * 0.1)
		end
	end
	cut(c, chest(c) * CFrame.new(0, 0.1, 0.5), 5.2, 6, -1, 6, 0.06)
	Fx.wisps(c.floor + Vector3.new(0, 0.3, 0), DUSK, some(c, 6), 2, 3)
end

-- the blade is clean, and everything he went through comes open at once, front to back
function umbral.wound(c: Context)
	local from = began[c.char] or c.cf * CFrame.new(0, 0, 24)
	began[c.char] = nil
	local way = c.cf.Position - from.Position
	-- not further back than the camera stands
	local length = math.clamp(way.Magnitude, 6, 11)
	local line = if way.Magnitude > 2
		then CFrame.lookAt(c.cf.Position, c.cf.Position + way) * CFrame.new(0, 0, length)
		else c.cf * CFrame.new(0, 0, length)
	local count = if c.mine then 5 else 3
	for i = 1, count do
		after(c, (i - 1) * 0.025, function()
			local at = line * CFrame.new(between(-0.8, 0.8), between(-0.2, 1.2), 2 - length * (i - 0.4) / count)
			local even = i % 2 == 0
			cut(c, at, 4.2, if even then between(28, 48) else between(-48, -28), if even then 1 else -1, 5, 0.06)
		end)
	end
	Fx.flare(c.tip(), PALE, 2.4, 0.14)
end

---------------------------------------------------------------- E: knife fan

-- one shadow knife: it flies, sticks for a blink and crumbles
local function knife(c: Context, from: Vector3, to: Vector3, time: number, stick: boolean)
	local look = towards(from, to)
	local scale = Vector3.new(1, 1.35, 1)
	local way = to - from
	local blade = Fx.mesh("fx_shard", look * LAY, scale, INK, MATTE)
	local line = Fx.neon(Vector3.new(0.05, 0.05, 1.8), look, EDGE)
	local info = TweenInfo.new(time / c.speed, Enum.EasingStyle.Linear)
	TweenService:Create(line, info, { CFrame = look + way * 0.94 }):Play()
	if blade then
		TweenService:Create(blade, info, { CFrame = blade.CFrame + way }):Play()
	end
	after(c, time, function()
		Fx.fade(line, 0.12, { Size = Vector3.new(0.02, 0.02, 2.6) })
		if blade then
			local thin = scale * Vector3.new(0.3, 1, 0.3)
			Fx.morph(blade, "fx_shard", (look + way) * LAY, thin, 0.3, if stick then 0.35 else 0)
		end
	end)
end

function umbral.fan(c: Context)
	local reach = 1 + c.reach
	if c.index == 1 then
		-- flat, from the right to the left as the arm opens
		local at = chest(c) * CFrame.new(-0.6, 0.4, -1.6)
		for i = 0, 6 do
			after(c, i * 0.008, function()
				local turn = at * CFrame.Angles(0, rad(-18 + 6 * i), 0)
				knife(c, turn.Position, (turn * CFrame.new(0, 0, -21 * reach)).Position, 0.24, false)
			end)
		end
		cut(c, chest(c) * CFrame.new(0, 0.4, 0), 3.6, -6, 1, 0)
	else
		-- from above, into the ground
		local at = c.cf * CFrame.new(0.2, 2.2, -1.4)
		for i = 0, 8 do
			local far = (10 + (i % 3) * 5) * reach
			local spot = c.cf * CFrame.new((-7 + 14 * i / 8) * far / 16, 0, -far)
			local foot = Vector3.new(spot.X, c.floor.Y + 0.5, spot.Z)
			knife(c, at.Position, foot, 0.16 + far * 0.005, true)
		end
		cut(c, at * CFrame.new(0, -0.6, 0.6), 3.8, 58, 1, 4)
	end
end

function umbral.land(c: Context)
	Fx.wisps(c.floor + Vector3.new(0, 0.3, 0), DUSK, some(c, 6), 1.8, 3)
end

---------------------------------------------------------------- R: smoke veil

-- the bomb in the raised hand, until it is thrown
function umbral.bomb(c: Context)
	local ball = Fx.neon(Vector3.one * 0.4, c.hand(), INK, Enum.PartType.Ball)
	ball.Material = MATTE
	local ring = Fx.mesh("fx_ring", c.hand(), Vector3.new(0.9, 1.5, 0.9), EDGE)
	local start = os.clock()
	local step: RBXScriptConnection? = nil
	local function drop()
		if step then
			step:Disconnect()
			step = nil
			ball:Destroy()
			if ring then
				ring:Destroy()
			end
		end
	end
	step = RunService.PreRender:Connect(function()
		local t = (os.clock() - start) * c.speed
		if t > 0.23 then
			drop()
			return
		end
		local at = c.hand() * CFrame.new(0, -0.6, 0)
		ball.CFrame, ball.Size = at, Vector3.one * math.min(0.4 + t * 6, 1)
		if ring then
			local turning = CFrame.new(at.Position) * CFrame.Angles(t * 14, t * 9, 0)
			ring.CFrame = Fx.fit("fx_ring", turning, Vector3.new(0.9, 1.5, 0.9))
		end
	end)
	c.cleanup(drop)
end

function umbral.smash(c: Context)
	local at = c.floor + c.cf.LookVector * 1.8 + c.cf.RightVector * 1.2
	stain(c, at, 7, 0.2, 0.5)
	Fx.shock(at, 9 * (1 + c.reach), DUSK, 0.4)
	-- the cloud goes up in two rolls: a low ring outward and a column in the middle
	Fx.wisps(at + Vector3.new(0, 1.5, 0), INK, some(c, 14), 6, 12)
	local rolls = some(c, 8)
	for i = 1, rolls do
		local out = CFrame.new(at) * CFrame.Angles(0, rad(i * 360 / rolls), 0) * CFrame.new(0, 0.8, -4)
		Fx.wisps(out.Position, DUSK, 2, 4, 5)
	end
	local splinters = some(c, 9)
	for i = 1, splinters do
		local turn = CFrame.new(at) * CFrame.Angles(0, rad(i * 360 / splinters + between(-12, 12)), 0)
		local top = (turn * CFrame.new(0, between(1.5, 4), -between(5, 8))).Position
		sliver(at + Vector3.new(0, 0.4, 0), top, 1.3, 0.9, if i % 3 == 0 then EDGE else INK, 0.35)
	end
end

---------------------------------------------------------------- C: mirror of night

-- blades in his own shadow: it spreads out from under him to both sides
function umbral.stab(c: Context)
	stain(c, c.floor, 5, 0.3, 0.5)
	for _, side in { -1, 1 } do
		local at = ground(c, 0.12) * CFrame.new(side * 2.4, 0, -1) * CFrame.Angles(0, rad(side * 80), 0)
		split(at, Vector3.new(0.6, 1, 0.6), Vector3.new(1.6, 1, 2.4), 0.55)
	end
	Fx.flare((c.cf * CFrame.new(0, -2.4, -1.6)).Position, PALE, 2.2, 0.12)
end

-- threads of shadow stretch between the ground and his hands while he pulls
function umbral.strain(c: Context)
	for i = 1, some(c, 8) do
		after(c, i * 0.025, function()
			local x = between(-3.4, 3.4)
			local foot = (ground(c, 0.1) * CFrame.new(x, 0, -between(0.5, 2.6))).Position
			sliver(foot, foot + Vector3.new(0, between(1.6, 2.8), 0), between(1.2, 2.2), 0.6, INK, 0.3)
		end)
	end
end

function umbral.rip(c: Context)
	local right = c.cf.RightVector
	-- two of him step out sideways and settle into the clones the server makes, the right one a moment earlier
	for _, side in { 1, -1 } do
		after(c, if side == 1 then 0 else 0.04, function()
			local turn = CFrame.new(side * 1.6, 0.3, 0) * CFrame.Angles(0, rad(-side * 25), 0)
			ghost(c, turn, right * side * 3.6, 0.6, 0.12)
			-- what tears open under the hands
			local at = c.cf * CFrame.new(side * 2.6, 0.4, -0.8) * CFrame.Angles(0, rad(-side * 50), 0)
			cut(c, at, 3.8, 84 * side, side, 5, 0.07)
		end)
	end
	local count = some(c, 12)
	for i = 1, count do
		local turn = ground(c, 0.2) * CFrame.Angles(0, rad(i * 360 / count + between(-10, 10)), 0)
		local foot = (turn * CFrame.new(0, 0, -between(2.5, 5))).Position
		local colour = if i % 4 == 0 then EDGE else INK
		sliver(foot, foot + Vector3.new(0, between(4, 7.5), 0), between(1.4, 2.4), 0.8, colour, 0.42)
	end
	Fx.shock(c.floor, 8 * (1 + c.reach), DUSK, 0.45)
	Fx.wisps(c.cf.Position, DUSK, some(c, 10), 3, 9)
end

---------------------------------------------------------------- X: thousand shadows

-- the area the ultimate really hits: ahead and range in Data/Kits/umbral.luau
local AHEAD, WIDE = 13, 16

function umbral.nightfall(c: Context)
	night(c, 2.75)
	stain(c, c.floor, 8, 0.9, 1.6)
	-- the dark climbs up around him in a slow turning cage
	for i = 1, some(c, 14) do
		after(c, 0.06 * i, function()
			local turn = ground(c, 0) * CFrame.Angles(0, rad(i * 137), 0)
			local from = turn * CFrame.new(0, 0, -between(3, 5.5))
			local to = turn * CFrame.Angles(0, rad(30), 0) * CFrame.new(0, between(5, 8), -between(1.4, 2.4))
			local colour = if i % 5 == 0 then EDGE else INK
			sliver(from.Position, to.Position, between(1.4, 2.6), 0.7, colour, 0.8)
		end)
	end
end

-- everything is drawn into him
function umbral.fold(c: Context)
	local middle = CFrame.new((c.cf * CFrame.new(0, 2, 0)).Position)
	local count = some(c, 12)
	for i = 1, count do
		local way = middle * CFrame.Angles(0, rad(i * 360 / count), 0) * CFrame.Angles(rad(between(-50, 50)), 0, 0)
		local from = (way * CFrame.new(0, 0, -between(5, 7))).Position
		sliver(from, middle.Position, 1.6, 0.6, if i % 4 == 0 then EDGE else INK, 0.24)
	end
end

function umbral.needles(c: Context)
	local reach = 1 + c.reach
	local middle = c.cf * CFrame.new(0, 2, 0)
	Fx.flare((middle * CFrame.new(0, 0, -1)).Position, EDGE, 5, 0.18)
	cut(c, middle * CFrame.new(0, 0, -0.5), 5, 24, -1, 5, 0.06)
	cut(c, middle * CFrame.new(0, 0, -0.5), 5, -58, 1, 5, 0.06)
	-- the thousand: they fall all over the ground that is really hit
	local count = some(c, 30)
	for i = 1, count do
		after(c, 0.05 + 0.4 * i / count, function()
			local out = WIDE * reach * math.sqrt(i / count)
			local spot = c.cf * CFrame.new(0, 0, -AHEAD) * CFrame.Angles(0, rad(i * 137.5), 0) * CFrame.new(0, 0, -out)
			local foot = Vector3.new(spot.X, c.floor.Y + 0.6, spot.Z)
			knife(c, foot + Vector3.new(between(-2, 2), 20, between(-2, 2)), foot, 0.15, true)
		end)
	end
end

function umbral.blink(c: Context)
	ghost(c, CFrame.new(), Vector3.new(0, 0.5, 0), 0.45, 0.2)
	vanish(c, 0.075)
end

-- he cuts from one side, his shadows from two others
function umbral.strike(c: Context)
	local left = c.index == 2
	local reach = 1 + c.reach
	if left then
		cut(c, chest(c) * CFrame.new(-1.4, -0.6, -2), 6.5, 14, -1, 6, 0.06)
	else
		cut(c, chest(c) * CFrame.new(1.4, 1, -2), 6.5, -56, 1, 6, 0.06)
	end
	local middle = c.cf * CFrame.new(0, 0, -AHEAD * 0.75)
	local places = if left then { { 150, 12 }, { 265, -14 } } else { { 35, -40 }, { 215, 26 } }
	for i, place in places do
		after(c, 0.03 * i, function()
			-- each stands on the rim and runs inwards
			local at = middle * CFrame.Angles(0, rad(place[1]), 0) * CFrame.new(0, 0, 7 * reach)
			ghost(c, c.root.CFrame:ToObjectSpace(at), at.LookVector * 4, 0.35, 0.2)
			cut(c, at * CFrame.new(0, 0, -2), 7, place[2], if i == 1 then 1 else -1, 4, 0.05)
		end)
	end
end

function umbral.fall(c: Context)
	local reach = 1 + c.reach
	local floor = ground(c, 0.14) * CFrame.new(2.3, 0, -2.4)
	local at = floor.Position
	Fx.flare(at + Vector3.new(0, 0.8, 0), PALE, 6, 0.16)
	stain(c, at, WIDE * 0.8 * reach, 0.16, 0.5)
	Fx.shock(at, WIDE * reach, EDGE, 0.5)
	for i = 1, 3 do
		split(floor * CFrame.Angles(0, rad(i * 120 + 20), 0), Vector3.new(3, 1, 3), Vector3.new(7, 1, 7), 0.7)
	end
	-- black teeth come out of the ground, ring after ring, leaning away from the blade
	for ring = 1, 3 do
		after(c, 0.045 * ring, function()
			local count = some(c, 5 + ring * 2)
			for i = 1, count do
				local turn = floor * CFrame.Angles(0, rad(360 * i / count + ring * 17), 0)
				local base = turn * CFrame.new(0, -0.5, -ring * 3.6 * reach) * CFrame.Angles(rad(-24), 0, 0)
				local tall = Vector3.new(1.9, 1.6 + ring * 0.75, 1.9)
				local tooth = Fx.mesh("fx_shard", base, Vector3.new(1.4, 0.4, 1.4), INK, MATTE)
				if tooth then
					local goal, size = Fx.fit("fx_shard", base, tall)
					local info = TweenInfo.new(0.07 / c.speed, Enum.EasingStyle.Back)
					TweenService:Create(tooth, info, { CFrame = goal, Size = size }):Play()
					after(c, 0.45, function()
						local thin = tall * Vector3.new(0.4, 0.8, 0.4)
						Fx.morph(tooth, "fx_shard", base * CFrame.new(0, -1.2, 0), thin, 0.35)
					end)
				end
			end
		end)
	end
	Fx.wisps(at + Vector3.new(0, 1, 0), DUSK, some(c, 14), 4.5, 10)
end

return umbral
