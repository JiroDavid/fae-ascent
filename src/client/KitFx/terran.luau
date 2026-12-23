--!strict
-- the effects of the terran kit: cut stone, dust and one warm edge. Data/Kits/terran.luau names them (fx = "hew") and
-- Casts.luau calls them, for your own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- stone has corners. A stroke is a dark slab of an arc with a thin lit rim that breaks into chips, the ground answers in
-- square flagstones, and dust rolls out low. Only edges glow. Nothing here can be touched or stood on, so nobody is
-- ever shut in by a wall.
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local terran = {}

local rgb, rad = Color3.fromRGB, math.rad
local STONE, CLAY, UMBER = rgb(150, 118, 84), rgb(112, 82, 56), rgb(66, 50, 38)
local DUST, SAND = rgb(176, 148, 112), rgb(236, 208, 156)
-- the lit edge, the only thing that is neon
local EDGE = rgb(255, 178, 84)
local SLATE, ROCK = Enum.Material.Slate, Enum.Material.Rock
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local UP = Vector3.yAxis

local function between(a: number, b: number): number
	return a + (b - a) * math.random()
end

local function later(c: Context, time: number, run: () -> ())
	if time <= 0 then
		run()
	else
		task.delay(time / c.speed, run)
	end
end

-- full for your own move, about half for everybody else's
local function many(c: Context, n: number): number
	return if c.mine then n else math.ceil(n * 0.5)
end

local function labSpeed(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

-- the caster's facing, standing on the ground
local function base(c: Context): CFrame
	return c.cf.Rotation + c.floor
end

-- the ground below a point, so a line of stones follows a slope
local function ground(c: Context, at: Vector3): Vector3
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.RespectCanCollide = true
	params.FilterDescendantsInstances =
		{ c.char, workspace:FindFirstChild("Dummies") :: any, workspace:FindFirstChild("Mobs") :: any }
	local hit = workspace:Raycast(Vector3.new(at.X, c.floor.Y + 6, at.Z), UP * -14, params)
	return if hit then hit.Position else Vector3.new(at.X, c.floor.Y, at.Z)
end

---------------------------------------------------------------- materials

-- a plain block of stone, nothing touches it
local function block(size: Vector3, cf: CFrame, colour: Color3, material: Enum.Material?): Part
	local p = Fx.neon(size, cf, colour)
	p.Material = material or SLATE
	return p
end

local function dust(c: Context, at: Vector3, count: number, size: number, width: number, speed: number, clear: number?)
	local anchor = block(Vector3.new(width, 0.2, width), CFrame.new(at + UP * 0.3), DUST)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = SMOKE
	e.Color = ColorSequence.new(DUST, CLAY)
	e.LightEmission, e.LightInfluence = 0, 0.7
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, size * 0.3),
		NumberSequenceKeypoint.new(0.35, size * 0.85),
		NumberSequenceKeypoint.new(1, size),
	})
	local thin = clear or 0.55
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, thin),
		NumberSequenceKeypoint.new(0.4, thin + 0.15),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(0.45, 0.85)
	-- it rolls out along the floor, a cloud that climbs hides the fight
	e.EmissionDirection, e.SpreadAngle = Enum.NormalId.Top, Vector2.new(88, 88)
	e.Speed, e.Drag = NumberRange.new(speed * 0.4, speed), 4.5
	e.Acceleration = UP * -5
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-40, 40)
	e.TimeScale = labSpeed()
	e.Rate = 0
	e.Parent = anchor
	e:Emit(many(c, count))
	Debris:AddItem(anchor, 1 / c.speed)
end

-- grit: short dark strokes that fly out of a blow and fall like stones
local function grit(c: Context, at: CFrame, count: number, speed: number, spread: number)
	local anchor = block(Vector3.one * 0.2, at, STONE)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = Fx.TEX.spark
	e.Color = ColorSequence.new(SAND, EDGE)
	e.LightEmission, e.LightInfluence = 0.35, 0.3
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Squash = NumberSequence.new(1.6)
	e.Size = NumberSequence.new(0.42, 0.05)
	e.Lifetime = NumberRange.new(0.25, 0.5)
	e.Speed, e.SpreadAngle = NumberRange.new(speed * 0.4, speed), Vector2.new(spread, spread)
	e.EmissionDirection = Enum.NormalId.Front
	e.Acceleration, e.Drag = UP * -70, 1
	e.TimeScale = labSpeed()
	e.Rate = 0
	e.Parent = anchor
	e:Emit(many(c, count))
	Debris:AddItem(anchor, 0.6 / c.speed)
end

-- pieces of stone that are thrown, tumble, fall and shrink away at the very end. One connection moves the whole lot
type Chip = { part: BasePart, from: CFrame, to: Vector3, high: number, spin: Vector3, time: number }
local function throw(c: Context, list: { Chip })
	local began = os.clock()
	local move: RBXScriptConnection
	move = RunService.PreRender:Connect(function()
		local live = false
		for _, chip in list do
			local t = (os.clock() - began) * c.speed / chip.time
			if t >= 1 then
				chip.part.Transparency = 1
				continue
			end
			live = true
			local at = chip.from.Position:Lerp(chip.to, t) + UP * 4 * chip.high * t * (1 - t)
			chip.part.CFrame = CFrame.new(at) * chip.from.Rotation * CFrame.fromAxisAngle(chip.spin, t * 9)
			chip.part.Transparency = math.max(0, (t - 0.8) * 5)
		end
		if not live then
			move:Disconnect()
			for _, chip in list do
				chip.part:Destroy()
			end
		end
	end)
end

-- chips out of a stroke: at looks the way they go
local function chips(c: Context, at: CFrame, count: number, far: number, size: number, spread: number)
	local list = {}
	for i = 1, many(c, count) do
		local way = at * CFrame.Angles(rad(between(-spread, spread)), rad(between(-spread, spread)), 0)
		local s = size * between(0.5, 1)
		local p =
			block(Vector3.new(s, s * between(0.3, 0.6), s * between(0.6, 1)), way, if i % 2 == 0 then STONE else CLAY)
		local to = (way * CFrame.new(0, 0, -far * between(0.5, 1))).Position
		table.insert(list, {
			part = p,
			from = way,
			to = to - UP * between(0.5, 2),
			high = between(0.3, 1),
			spin = Vector3.new(between(-1, 1), between(-1, 1), 0.3).Unit,
			time = between(0.32, 0.5),
		})
	end
	throw(c, list)
end

-- lumps thrown out of the ground all round a point
local function lumps(c: Context, floor: CFrame, count: number, from: number, out: number, size: number, high: number)
	local list, n = {}, many(c, count)
	for i = 1, n do
		local turn = floor * CFrame.Angles(0, (i + between(-0.3, 0.3)) * 6.28 / n, 0)
		local s = size * between(0.5, 1)
		local start = turn * CFrame.new(0, 0, -from)
		local p = Fx.mesh("fx_boulder", start, s, if i % 3 == 0 then STONE else CLAY, SLATE)
			or block(Vector3.one * s * 1.4, start, CLAY)
		table.insert(list, {
			part = p,
			from = start,
			to = (turn * CFrame.new(0, 0, -from - out * between(0.7, 1.1))).Position,
			high = high * between(0.6, 1),
			spin = Vector3.new(between(-1, 1), between(-1, 1), 0.3).Unit,
			time = between(0.55, 0.8),
		})
	end
	throw(c, list)
end

-- a part that comes out of the ground, stands, and goes back in. up is where it ends, down how far below it starts
local function rise(c: Context, p: BasePart, up: CFrame, down: number, wait: number, stay: number, sink: number?)
	p.CFrame = up * CFrame.new(0, -down, 0)
	TweenService:Create(
		p,
		TweenInfo.new(0.11 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, wait / c.speed),
		{ CFrame = up }
	):Play()
	local gone = sink or 0.4
	later(c, wait + 0.12 + stay, function()
		if p.Parent then
			TweenService:Create(
				p,
				TweenInfo.new(gone / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
				{ CFrame = up * CFrame.new(0, -down - 0.5, 0) }
			):Play()
		end
	end)
	Debris:AddItem(p, (wait + 0.14 + stay + gone) / c.speed)
end

-- flagstones: square plates of the floor that jump up and tilt away from the blow
local function flags(c: Context, floor: CFrame, count: number, radius: number, size: number, stay: number)
	local n = many(c, count)
	for i = 1, n do
		local turn = floor * CFrame.Angles(0, (i + between(-0.25, 0.25)) * 6.28 / n, 0)
		local s = size * between(0.75, 1.15)
		local spot = ground(c, (turn * CFrame.new(0, 0, -radius * between(0.85, 1.1))).Position)
		local plate = block(Vector3.new(s * 1.25, s * 0.35, s), CFrame.new(spot), if i % 2 == 0 then STONE else CLAY)
		local up = CFrame.new(spot + UP * s * 0.18)
			* turn.Rotation
			* CFrame.Angles(rad(between(22, 40)), rad(between(-20, 20)), 0)
		rise(c, plate, up, s, radius * 0.006, stay + between(0, 0.15))
	end
end

-- a crack that opens at once, glows for a moment and stays dark
local function crack(c: Context, at: CFrame, long: number, wide: number, stay: number)
	local size = Vector3.new(wide, 1, long)
	local dark = Fx.mesh("fx_crack", at * CFrame.new(0, 0.06, 0), size, UMBER, Enum.Material.SmoothPlastic)
	if dark then
		Fx.fade(dark, 0.6, {}, stay / c.speed)
	end
	local lit = Fx.mesh("fx_crack", at * CFrame.new(0, 0.1, 0), size * Vector3.new(0.45, 1, 0.75), EDGE)
	if lit then
		lit.Transparency = 0.15
		Fx.fade(lit, 0.45, { Color = CLAY }, 0.06 / c.speed)
	end
end

-- a mesh that opens at once and only then lets go
local function shape(
	name: string,
	from: CFrame,
	small: Vector3,
	to: CFrame,
	big: Vector3,
	colour: Color3,
	clear: number,
	time: number,
	material: Enum.Material?
): BasePart?
	local p = Fx.mesh(name, from, small, colour, material)
	if p then
		p.Transparency = clear
		local real = time / labSpeed()
		local cf, size = Fx.fit(name, to, big)
		TweenService
			:Create(
				p,
				TweenInfo.new(real, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
				{ CFrame = cf, Size = size }
			)
			:Play()
		TweenService:Create(
			p,
			TweenInfo.new(real * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, real * 0.4),
			{ Transparency = 1 }
		):Play()
		Debris:AddItem(p, real + 0.05)
	end
	return p
end

-- a low wall of pushed air and grit that runs out over the floor
local function shock(at: Vector3, size: number, time: number)
	local flat = CFrame.new(at + UP * 0.1) * CFrame.Angles(0, between(0, 6.28), 0)
	shape(
		"fx2_shockring",
		flat,
		Vector3.new(size * 0.2, 1.3, size * 0.2),
		flat,
		Vector3.new(size, 0.3, size),
		DUST,
		0.25,
		time,
		SLATE
	)
	shape(
		"fx_ring",
		flat,
		Vector3.new(size * 0.25, 2, size * 0.25),
		flat,
		Vector3.new(size * 1.04, 0.6, size * 1.04),
		EDGE,
		if size > 9 then 0.6 else 0.25,
		time * 0.6
	)
end

-- where a stroke lies: aim is where the weapon is on contact, way the way it is going, both as the caster sees them
local function stroke(
	c: Context,
	at: Vector3,
	aim: Vector3,
	way: Vector3,
	radius: number,
	width: number,
	time: number
): CFrame
	local a = c.cf:VectorToWorldSpace(aim).Unit
	local w = c.cf:VectorToWorldSpace(way)
	w = (w - a * w:Dot(a)).Unit
	local cf = CFrame.fromMatrix(c.cf:PointToWorldSpace(at), w, w:Cross(a), -a)
	local r = radius * (1 + c.reach)
	local lag, over = CFrame.Angles(0, rad(44), 0), CFrame.Angles(0, rad(8), 0)
	for _, layer in
		{
			-- the slab, its lighter face and the lit rim
			{ 0.96, 1, CLAY, 0.12, 1.1, SLATE },
			{ 0.86, 1.25, STONE, 0.2, 0.9, SLATE },
			{ 1.03, 0.5, EDGE, 0.05, 0.75, Enum.Material.Neon },
		} :: { { any } }
	do
		local s = r * layer[1]
		shape(
			"fx_crescent",
			cf * lag,
			Vector3.new(s * 0.9, width * layer[2], s * 0.9),
			cf * over,
			Vector3.new(s * 1.05, width * layer[2] * 0.25, s * 1.05),
			layer[3],
			layer[4],
			time * layer[5],
			layer[6]
		)
	end
	return cf
end

-- what a blow of his leaves on a body: four square plates burst off it, a lit frame behind them and a puff of dust
function terran.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(from.X - at.X, 0, from.Z - at.Z)
	local face = (if flat.Magnitude > 0.1 then CFrame.lookAt(at, at + flat) else CFrame.new(at))
		* CFrame.new(0, 0.3, -1.1)
	local size = if heavy then 1.5 else 1
	local turn = rad(between(15, 75))
	for i = 1, 4 do
		local arm = face * CFrame.Angles(0, 0, turn + i * math.pi / 2)
		local plate = block(
			Vector3.new(0.9, 0.7, 0.22) * size,
			arm * CFrame.new(0, 0.35 * size, 0),
			if i % 2 == 0 then STONE else CLAY
		)
		Fx.fade(plate, 0.3, {
			CFrame = arm * CFrame.new(0, 2.3 * size, 0.6) * CFrame.Angles(rad(70), 0, rad(35)),
			Size = Vector3.new(0.5, 0.35, 0.12) * size,
		}, 0.03)
		local rim = Fx.neon(Vector3.new(1.5, 0.1, 0.08) * size, arm * CFrame.new(0, 0.9 * size, 0.1), EDGE)
		Fx.fade(
			rim,
			0.18,
			{ CFrame = arm * CFrame.new(0, 1.9 * size, 0.1), Size = Vector3.new(2.1 * size, 0.02, 0.02) },
			0.04
		)
	end
	local puff = block(Vector3.one * 0.2, face, DUST)
	puff.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = SMOKE, ColorSequence.new(DUST, CLAY)
	e.LightEmission = 0
	e.Size = NumberSequence.new(0.6 * size, 2.2 * size)
	e.Transparency = NumberSequence.new(0.55, 1)
	e.Lifetime, e.Speed = NumberRange.new(0.25, 0.45), NumberRange.new(4, 11)
	e.SpreadAngle, e.Drag, e.Rate = Vector2.new(180, 180), 5, 0
	e.Rotation = NumberRange.new(0, 360)
	e.TimeScale = labSpeed()
	e.Parent = puff
	e:Emit(if heavy then 9 else 5)
	Debris:AddItem(puff, 0.6 / labSpeed())
end

---------------------------------------------------------------- the combo

-- a foot comes down
function terran.tread(c: Context)
	local at = (base(c) * CFrame.new(
		if c.move.clip == "m1_4" then 0.9 elseif c.move.ultimate then 1.3 else -0.8,
		0,
		-1.8
	)).Position
	local big = if c.move.ultimate then 1.8 else 1
	dust(c, at, 5 * big, 2.2 * big, 1.2, 12)
	chips(c, CFrame.new(at) * CFrame.Angles(rad(75), 0, 0), 3 * big, 2 * big, 0.35, 55)
end

function terran.hew(c: Context)
	local cf = stroke(
		c,
		Vector3.new(0.9, 0.5, -1.2),
		Vector3.new(0.5, 0.24, -0.83),
		Vector3.new(-0.06, -0.73, -0.68),
		5.6,
		2.8,
		0.26
	)
	later(c, 0.05, function()
		chips(c, cf * CFrame.new(1, 0, -4.2) * CFrame.Angles(0, -1, 0), 5, 4, 0.45, 25)
	end)
end

-- the shield as a door: a square leaf of stone swings shut across the front, left to right
function terran.gate(c: Context)
	local hinge = c.cf * CFrame.new(-0.4, 0.9, -0.6)
	for i, layer in { { 1, STONE, 0.1, 0.26 }, { 1.06, EDGE, 0.1, 0.18 } } :: { { any } } do
		local k = layer[1]
		local size = if i == 1 then Vector3.new(0.3, 3.4, 3) else Vector3.new(0.12, 3.7 * k, 0.16)
		local out = if i == 1 then -3.2 else -5
		local leaf = block(
			size,
			hinge * CFrame.Angles(0, rad(38), rad(-12)) * CFrame.new(0, 0, out),
			layer[2],
			if i == 1 then SLATE else Enum.Material.Neon
		)
		leaf.Transparency = layer[3]
		TweenService:Create(
			leaf,
			TweenInfo.new(0.1 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ CFrame = hinge * CFrame.Angles(0, rad(-34), rad(-12)) * CFrame.new(0, 0, out) }
		):Play()
		later(c, 0.09, function()
			if leaf.Parent then
				Fx.fade(leaf, layer[4], { Size = size * 0.7 })
			end
		end)
	end
	stroke(c, Vector3.new(-0.2, 1, -0.8), Vector3.new(-0.1, 0.1, -1), Vector3.new(1, 0.15, 0), 5.2, 2.4, 0.24)
	later(c, 0.06, function()
		chips(c, c.cf * CFrame.new(0.8, 1, -5) * CFrame.Angles(0, rad(-60), 0), 6, 4.5, 0.55, 28)
	end)
	dust(c, (base(c) * CFrame.new(0, 0, -4)).Position, 4, 2.4, 2, 12)
end

-- a point driven through rock: a square bore of plates opens round one line
function terran.delve(c: Context)
	local far = 1 + c.reach
	local line = CFrame.lookAt(
		c.cf:PointToWorldSpace(Vector3.new(1.45, 0.2, -4.4)),
		c.cf:PointToWorldSpace(Vector3.new(2, 0.9, -13))
	)
	for i, k in { 1, 0.45 } do
		local ray = Fx.neon(
			Vector3.new(0.5 * k, 0.5 * k, 8.5 * far),
			line * CFrame.new(0, 0, -4.2 * far),
			if i == 1 then EDGE else SAND
		)
		ray.Transparency = 0.15
		Fx.fade(ray, 0.2 - i * 0.03, { Size = Vector3.new(0.04, 0.04, 9.5 * far) }, 0.04 / c.speed)
	end
	for ring = 0, 1 do
		later(c, ring * 0.035, function()
			local at = line * CFrame.new(0, 0, -2.6 - ring * 3.4) * CFrame.Angles(0, 0, rad(ring * 45))
			for i = 1, 4 do
				local arm = at * CFrame.Angles(0, 0, i * math.pi / 2)
				local plate =
					block(Vector3.new(1, 0.2, 1.2), arm * CFrame.new(0, 0.5, 0), if i % 2 == 0 then STONE else CLAY)
				Fx.fade(plate, 0.3, {
					CFrame = arm * CFrame.new(0, 1.9 - ring * 0.5, 1) * CFrame.Angles(rad(-40), 0, 0),
					Size = Vector3.new(0.7, 0.1, 0.6),
				}, 0.03 / c.speed)
			end
		end)
	end
	grit(c, line * CFrame.new(0, 0, -4), 14, 58, 10)
end

function terran.breach(c: Context)
	if c.index <= 1 then
		stroke(
			c,
			Vector3.new(0.6, 0.6, -1),
			Vector3.new(0.63, 0.22, -0.75),
			Vector3.new(0.8, 0.28, 0.53),
			5.6,
			2.4,
			0.24
		)
		return
	end
	-- the boot: a flat sole of stone slams forward and leaves a dent in the air
	local sole = c.cf * CFrame.new(1.05, -0.7, -3.9) * CFrame.Angles(rad(8), 0, 0)
	for i = 0, 2 do
		later(c, i * 0.025, function()
			local at = sole * CFrame.new(0, 0, -i * 1.5) * CFrame.Angles(math.pi / 2, 0, 0)
			local r = 2.6 - i * 0.6
			shape(
				"fx_ring",
				at,
				Vector3.new(0.5, 2, 0.5),
				at,
				Vector3.new(r, 0.6, r),
				if i == 0 then EDGE else SAND,
				0.1,
				0.24
			)
		end)
	end
	local plate = block(Vector3.new(1.7, 2.3, 0.4), sole, STONE)
	Fx.fade(plate, 0.28, { CFrame = sole * CFrame.new(0, 0, -4.5), Size = Vector3.new(2.6, 3.2, 0.1) }, 0.02)
	chips(c, sole * CFrame.new(0, 0, -1), 7, 6, 0.55, 30)
	dust(c, (base(c) * CFrame.new(1, 0, -4)).Position, 6, 2.8, 2, 14)
end

-- the wheel starts: grit is ground out of the floor all the way round
function terran.grind(c: Context)
	local floor = base(c) * CFrame.new(0.3, 0.3, -1.6)
	for i = 0, 5 do
		later(c, i * 0.028, function()
			local a = floor * CFrame.Angles(0, rad(20 + i * 62), 0) * CFrame.new(0, 0, -3.2)
			grit(c, a * CFrame.Angles(rad(25), rad(90), 0), 5, 30, 18)
		end)
	end
	dust(c, floor.Position, 6, 2.8, 4, 14, 0.62)
end

function terran.millstone(c: Context)
	-- the wheel itself, a thick round of stone at the height of the shield, one lit rim, still turning as it goes
	local hub = c.cf * CFrame.new(0.1, 0.2, -1.6)
	local size = 6.6 * (1 + c.reach)
	for i = 0, 2 do
		local at = hub * CFrame.Angles(0, rad(20 + i * 120), 0)
		shape(
			"fx_crescent",
			at,
			Vector3.new(size * 0.82, 4, size * 0.82),
			at * CFrame.Angles(0, 1.6, 0),
			Vector3.new(size * 1.04, 0.7, size * 1.04),
			if i == 1 then STONE else CLAY,
			0.08 + i * 0.1,
			0.32,
			SLATE
		)
	end
	local edge = hub * CFrame.Angles(0, rad(20), 0)
	shape(
		"fx_crescent",
		edge,
		Vector3.new(size * 0.9, 1.6, size * 0.9),
		edge * CFrame.Angles(0, 2, 0),
		Vector3.new(size * 1.12, 0.2, size * 1.12),
		EDGE,
		0.05,
		0.26
	)
	local floor = base(c) * CFrame.new(-0.4, 0, -4.4)
	shock(floor.Position, 6.5 * (1 + c.reach), 0.36)
	flags(c, floor, 8, 3.1, 1.3, 0.3)
	lumps(c, floor, 6, 1, 5, 0.6, 3)
	dust(c, floor.Position, 10, 3.6, 4, 20)
	chips(c, c.cf * CFrame.new(-1.6, 0.6, -5) * CFrame.Angles(0, rad(70), 0), 6, 6, 0.6, 25)
end

---------------------------------------------------------------- Q, Shield Bash

-- the push off: the ground he stood on breaks backwards. It stays low, the camera is right behind it
function terran.charge(c: Context)
	local floor = base(c) * CFrame.new(0.5, 0, -0.6)
	dust(c, floor.Position, 7, 2.6, 1.6, 14)
	crack(c, floor, 2, 1.3, 0.5)
	flags(c, floor, 4, 1.5, 0.8, 0.25)
end

function terran.bash(c: Context)
	-- a wall that was not there a moment ago: his shield, twice as tall, in stone
	local front = c.cf * CFrame.new(-0.3, 0.3, -4.6)
	local far = 1 + c.reach
	for i, layer in { { 1, STONE, 0.06, 0.34, 0.5 }, { 1.12, EDGE, 0.15, 0.22, 0.12 } } :: { { any } } do
		local k = layer[1]
		local at = front * CFrame.new(0, 0, if i == 2 then 0.25 else 0)
		local size = Vector3.new(3.6 * k, 4.4 * k, layer[5])
		local wall = block(size * Vector3.new(0.7, 0.7, 1), at, layer[2], if i == 1 then SLATE else Enum.Material.Neon)
		wall.Transparency = layer[3]
		Fx.fade(
			wall,
			layer[4],
			{ CFrame = at * CFrame.new(0, 0.3, -3.5 * far), Size = size * Vector3.new(1.35, 1.3, 0.4) },
			0.03 / c.speed
		)
	end
	local burst = front * CFrame.new(0, 0, -0.6) * CFrame.Angles(math.pi / 2, 0, 0)
	shape("fx_ring", burst, Vector3.new(1.2, 3, 1.2), burst, Vector3.new(5.4, 0.8, 5.4) * far, SAND, 0.15, 0.28)
	chips(c, front * CFrame.new(0, 0, -0.5), 11, 9, 0.75, 38)
	grit(c, front, 20, 62, 32)
	local floor = base(c) * CFrame.new(0, 0, -4)
	shock(floor.Position, 5 * far, 0.32)
	for i = -1, 1 do
		crack(c, floor * CFrame.Angles(0, rad(i * 30), 0) * CFrame.new(0, 0, -3), 4, 1.7, 0.6)
	end
	dust(c, floor.Position, 10, 3.4, 3, 22)
end

-- and up: a row of plates follows the shield
function terran.heave(c: Context)
	local floor = base(c)
	for i = -1, 1 do
		local spot = ground(c, (floor * CFrame.new(-0.4 + i * 1.7, 0, -6 - math.abs(i) * -0.6)).Position)
		local tall = 2.8 - math.abs(i) * 0.8
		local up = CFrame.new(spot + UP * tall * 0.35) * floor.Rotation * CFrame.Angles(rad(24), 0, rad(-i * 10))
		rise(
			c,
			block(Vector3.new(1.5, tall, 0.7), up, if i == 0 then STONE else CLAY),
			up,
			tall,
			math.abs(i) * 0.03,
			0.3
		)
	end
	chips(c, floor * CFrame.new(-0.4, 0.4, -5.5) * CFrame.Angles(rad(65), 0, 0), 6, 5, 0.5, 24)
end

---------------------------------------------------------------- E, Mountain's Oath

function terran.clang(c: Context)
	local at = c.cf * CFrame.new(-0.6, 0.5, -2.4)
	local ring = at * CFrame.Angles(math.pi / 2, 0, 0)
	shape("fx_ring", ring, Vector3.new(0.4, 2, 0.4), ring, Vector3.new(2.6, 0.5, 2.6), EDGE, 0.1, 0.28)
	grit(c, at * CFrame.Angles(rad(30), 0, 0), 16, 34, 55)
end

-- stones leave the ground round him and hang there for as long as the shield is up
function terran.vow(c: Context)
	local floor = base(c)
	local n = many(c, 7)
	for i = 1, n do
		local a = floor * CFrame.Angles(0, (i + 0.5) * 6.28 / n, 0) * CFrame.new(0, 0, -between(3.6, 5.4))
		local s = between(0.4, 0.8)
		local p = Fx.mesh("fx_boulder", a * CFrame.new(0, -0.5, 0), s, if i % 2 == 0 then STONE else CLAY, SLATE)
		if p then
			local high = p.CFrame + UP * between(1.6, 3.4)
			TweenService:Create(
				p,
				TweenInfo.new(0.26 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
				{ CFrame = high * CFrame.Angles(0.6, 1, 0) }
			):Play()
			later(c, 0.265, function()
				if p.Parent then
					-- and they drop with it
					Fx.fade(p, 0.14, { CFrame = high - UP * 4 })
				end
			end)
			Debris:AddItem(p, 0.6 / c.speed)
		end
	end
	Fx.flare(c.tip(), EDGE, 3, 0.25)
end

-- the crest: a great shield of light and stone stands before him for a breath, and a ring of small ones round the team
function terran.oath(c: Context)
	local floor = base(c)
	local reach = c.move.range * (1 + c.reach)
	local front = floor * CFrame.new(-0.9, 0, -2.6)
	shock(front.Position, reach * 0.95, 0.5)
	crack(c, front * CFrame.new(0, 0, -1.6), 3.6, 2, 0.8)
	dust(c, front.Position, 14, 4, 5, 26)
	flags(c, front, 7, 2.6, 1.1, 0.35)

	-- shields of stone, each with one lit edge, come out of the ground shoulder to shoulder and go back into it.
	-- The ones behind him are left out, that is where the camera stands
	local n = if c.mine then 11 else 7
	for i = 0, n - 1 do
		local x = i / (n - 1)
		local turn = floor * CFrame.Angles(0, rad(105 - 210 * x), 0)
		local spot = ground(c, (turn * CFrame.new(0, 0, -reach * 0.62)).Position)
		local wait = math.abs(x - 0.5) * 0.22
		local tall = 3 - math.abs(x - 0.5) * 1.6
		local up = CFrame.new(spot + UP * tall * 0.42) * turn.Rotation * CFrame.Angles(rad(-8), 0, 0)
		rise(c, block(Vector3.new(2.3, tall, 0.45), up, if i % 2 == 0 then STONE else CLAY), up, tall, wait, 0.55)
		local line = up * CFrame.new(0, tall * 0.5, 0)
		local lit = Fx.neon(Vector3.new(2.3, 0.1, 0.5), line, EDGE)
		rise(c, lit, line, tall, wait, 0.55)
	end
	-- the oath itself: one round mark in the ground, thin, that turns once and fades
	local flat = floor * CFrame.new(0, 0.14, 0)
	local mark = Fx.mesh("fx_rune_circle", flat, 2, EDGE)
	if mark then
		mark.Transparency = 0.35
		local cf, size =
			Fx.fit("fx_rune_circle", flat * CFrame.Angles(0, 0.7, 0), Vector3.new(reach * 0.5, 1, reach * 0.5))
		TweenService:Create(
			mark,
			TweenInfo.new(0.22 / c.speed, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
			{ CFrame = cf, Size = size }
		):Play()
		Fx.fade(mark, 0.6, { Color = CLAY }, 0.4 / c.speed)
	end
end

---------------------------------------------------------------- R, Earthquake

-- while the leg hangs in the air, sand runs up from the floor
function terran.lift(c: Context)
	local floor = base(c) * CFrame.new(1.3, 0, -1)
	for i = 1, many(c, 6) do
		later(c, i * 0.035, function()
			local at = floor * CFrame.new(between(-3, 3), 0, between(-3.5, 0.5))
			local s = between(0.25, 0.5)
			local p = block(Vector3.new(s, s * 0.6, s), at, if i % 2 == 0 then STONE else CLAY)
			Fx.fade(p, 0.42, { CFrame = at * CFrame.new(0, between(1.4, 2.6), 0) * CFrame.Angles(1, 1, 0) }, 0.02)
		end)
	end
end

function terran.quake(c: Context)
	local floor = base(c) * CFrame.new(1.2, 0, -1.6)
	local reach = c.move.range * (1 + c.reach)
	shock(floor.Position, reach * 0.5, 0.3)
	later(c, 0.07, function()
		shock(floor.Position, reach, 0.5)
	end)
	for i = 1, 7 do
		crack(c, floor * CFrame.Angles(0, i * 0.898 + 0.2, 0) * CFrame.new(0, 0, -4.4), 5.4, 2, 1)
	end
	-- the floor goes up in rings of flagstones that run away from the foot, the far ones bigger
	for ring = 1, 3 do
		later(c, 0.02 + ring * 0.06, function()
			local r = reach * (0.12 + ring * 0.24)
			flags(c, floor * CFrame.Angles(0, ring * 0.4, 0), 5 + ring * 3, r, 1 + ring * 0.35, 0.28)
			dust(c, floor.Position, 5, 3 + ring * 0.5, r * 1.3, 10, 0.66)
		end)
	end
	lumps(c, floor, 10, 1.5, 8, 0.95, 5)
	dust(c, floor.Position, 12, 4.5, 4, 32)
	grit(c, floor * CFrame.new(0, 0.4, 0) * CFrame.Angles(math.pi / 2, 0, 0), 24, 60, 60)
end

---------------------------------------------------------------- C, Raise the Ramparts

function terran.dig(c: Context)
	local at = base(c) * CFrame.new(-1.9, 0, 0.6)
	chips(c, at * CFrame.Angles(rad(60), 0, 0), 5, 2.2, 0.4, 40)
	dust(c, at.Position, 4, 2, 1, 9)
end

-- the rim ploughs: a groove follows the shield and clods jump out of it
function terran.furrow(c: Context)
	local live = true
	c.cleanup(function()
		live = false
	end)
	local last = c.hand("left").Position
	for i = 1, 11 do
		later(c, i / 60, function()
			local hand = c.hand("left").Position
			if not live or hand.Y > c.floor.Y + 2.9 then
				return
			end
			local a, b = Vector3.new(last.X, c.floor.Y + 0.08, last.Z), Vector3.new(hand.X, c.floor.Y + 0.08, hand.Z)
			local long = (b - a).Magnitude
			if long > 0.2 then
				local groove = block(Vector3.new(0.9, 0.12, long + 0.3), CFrame.lookAt((a + b) / 2, b), UMBER)
				Fx.fade(groove, 0.5, {}, 0.6 / c.speed)
				chips(c, CFrame.lookAt(b, b + (b - a)) * CFrame.Angles(rad(50), 0, 0), 2, 2.6, 0.5, 30)
				last = hand
			end
		end)
	end
end

function terran.ramparts(c: Context)
	local floor = base(c)
	local area = c.move.shape
	local long = (if area and area.kind == "line" then area.front else c.move.range) * (1 + c.reach)
	-- the tear in the ground that opens between them
	local steps = if c.mine then 6 else 4
	for i = 1, steps do
		local x = i / steps
		later(c, x * 0.22, function()
			local at = ground(c, (floor * CFrame.new(between(-0.6, 0.6), 0, -2 - (long - 5) * x)).Position)
			crack(c, CFrame.new(at) * floor.Rotation * CFrame.Angles(0, between(-0.25, 0.25), 0), 3.6, 2.4, 0.7)
			chips(c, CFrame.new(at) * floor.Rotation * CFrame.Angles(rad(48), 0, 0), 4, 6, 0.8, 32)
			dust(c, at, 5, 3.6, 5, 16, 0.62)
		end)
	end
	-- two walls run away from him, every piece taller than the one before, with battlements and a lit top.
	-- They stand to the sides so the road between them can be seen, and they are pictures only: nothing stops at them
	local pieces = if c.mine then 7 else 5
	local step = (long - 5) / pieces
	for i = 1, pieces do
		local wait = 0.02 + i * 0.032
		local tall = 3 + i * 0.42
		for side = -1, 1, 2 do
			local spot = ground(c, (floor * CFrame.new(side * (5.4 + i * 0.32), 0, -3.4 - (i - 0.5) * step)).Position)
			local up = CFrame.new(spot)
				* floor.Rotation
				* CFrame.Angles(0, rad(side * -between(1, 5)), rad(-side * between(4, 9)))
				* CFrame.new(0, tall * 0.44, 0)
			local colour = if (i + side) % 4 == 0 then CLAY else STONE
			local wall = block(Vector3.new(1.5, tall, step * 0.94), up, colour)
			rise(c, wall, up, tall, wait, 0.75, 0.5)
			for k = -1, 1, 2 do
				local tooth = up * CFrame.new(0, tall * 0.5 + 0.35, k * step * 0.29)
				rise(c, block(Vector3.new(1.5, 0.75, step * 0.3), tooth, colour), tooth, tall, wait, 0.75, 0.5)
			end
			local line = up * CFrame.new(-side * 0.78, tall * 0.5 - 0.35, 0)
			rise(c, Fx.neon(Vector3.new(0.06, 0.1, step * 0.94), line, EDGE), line, tall, wait, 0.4, 0.5)
			later(c, wait, function()
				dust(c, spot, 3, 3, 2.4, 13, 0.6)
			end)
		end
	end
	-- the last blow of it, at the far end
	later(c, 0.25, function()
		local far = CFrame.new(ground(c, (floor * CFrame.new(0, 0, -long + 3)).Position)) * floor.Rotation
		shock(far.Position, 7, 0.4)
		lumps(c, far, 7, 1, 5, 0.9, 5)
	end)
end

---------------------------------------------------------------- X, Fall of the Mountain

-- a mountain made of what we have: a broad boulder with peaks on it and torn roots under it
type Peak = { part: BasePart, at: CFrame }
type Hill = { model: Model, peaks: { Peak }, cf: CFrame, place: CFrame, size: number, stop: () -> (), falling: boolean }
local hills: { [Model]: Hill } = setmetatable({}, { __mode = "k" }) :: any

local function set(hill: Hill, cf: CFrame)
	hill.cf = cf
	for _, peak in hill.peaks do
		peak.part.CFrame = cf * peak.at
	end
end

local function under(c: Context): CFrame
	local area = c.move.shape
	local ahead = if area and area.kind == "sphere" then area.ahead or 0 else 0
	return c.cf.Rotation + ground(c, (c.cf * CFrame.new(0, 0, -ahead)).Position)
end

local function build(c: Context, place: CFrame): Hill
	local model = Instance.new("Model")
	model.Name = "Mountain"
	local peaks: { Peak } = {}
	local size = 1 + c.reach * 0.5
	local function add(p: BasePart?, colour: Color3?)
		if p then
			p.Parent = model
			if colour then
				p.Color = colour
			end
			table.insert(peaks, { part = p, at = p.CFrame })
		end
	end
	add(
		Fx.mesh("fx_boulder", CFrame.new(0, -0.6, 0), Vector3.new(5.6, 2.9, 5.2) * size, CLAY, ROCK)
			or block(Vector3.new(10, 4.6, 9.6) * size, CFrame.new(0, -0.6, 0), CLAY, ROCK)
	)
	-- x, z, width, height of the peaks, and the same turned over for the roots
	for i, p in
		{
			{ 0, 0, 5.4, 4.6 },
			{ -2.8, 0.6, 3.8, 3 },
			{ 2.7, -0.8, 4, 3.4 },
			{ 0.8, 2.6, 3.4, 2.3 },
			{ -1.1, -2.6, 3.6, 2.6 },
		}
	do
		local at = CFrame.new(p[1] * size, 0.6 * size, p[2] * size)
			* CFrame.Angles(rad(p[2] * 5), i * 1.3, rad(-p[1] * 5))
		add(
			Fx.mesh("fx_rock_spike", at, Vector3.new(p[3], p[4], p[3]) * size, if i % 2 == 0 then CLAY else STONE, ROCK)
		)
	end
	for i, p in { { 0, 0, 3.4, 2.2 }, { -2.2, 1, 2.2, 1.4 }, { 2.1, -1, 2.4, 1.6 } } do
		local at = CFrame.new(p[1] * size, -1.6 * size, p[2] * size) * CFrame.Angles(math.pi, i * 2, 0)
		add(Fx.mesh("fx_rock_spike", at, Vector3.new(p[3], p[4], p[3]) * size, UMBER, ROCK))
	end
	-- a warm seam where it was torn off
	add(Fx.mesh("fx_ring", CFrame.new(0, -1.5, 0), Vector3.new(4.3, 3, 4) * size, EDGE))
	model.Parent = workspace
	local hill: Hill
	hill = {
		model = model,
		peaks = peaks,
		cf = place,
		place = place,
		size = size,
		falling = false,
		stop = function()
			model:Destroy()
			if hills[c.char] == hill then
				hills[c.char] = nil
			end
		end,
	}
	return hill
end

-- both hands go under it: the ground where it will tear begins to open
function terran.grasp(c: Context)
	local place = under(c)
	shock(c.floor, 6, 0.4)
	dust(c, c.floor, 8, 3, 3, 18)
	-- it gives a little with every pull
	for pull = 0, 3 do
		later(c, 0.08 + pull * 0.16, function()
			for i = 1, many(c, 4) do
				local turn = place * CFrame.Angles(0, (i + pull * 0.3) * 1.57, 0)
				crack(c, turn * CFrame.new(0, 0, -3 - pull * 1.2), 3 + pull, 1.5, 0.75 - pull * 0.15)
			end
			dust(c, place.Position, 4, 3, 9, 8, 0.65)
			flags(c, place, 5 + pull, 3.4 + pull * 0.9, 1, 0.12)
		end)
	end
end

function terran.uproot(c: Context)
	local old = hills[c.char]
	if old then
		old.stop()
	end
	local place = under(c)
	local hill = build(c, place)
	hills[c.char] = hill
	local low, high = place * CFrame.new(0, -3, 0), place * CFrame.new(0, 12, 8)
	set(hill, low)
	local began = os.clock()
	local step: RBXScriptConnection
	local fell: number? = nil
	local from = high
	step = RunService.PreRender:Connect(function()
		if not hill.model.Parent then
			step:Disconnect()
			return
		end
		local t = (os.clock() - began) * c.speed
		if hill.falling then
			local started = fell or t
			if not fell then
				fell, from = started, hill.cf
			end
			-- hangs while he bends back, then it is there with his hands
			local x = math.clamp((t - started) / 0.267, 0, 1) ^ 3
			set(hill, from:Lerp(hill.place * CFrame.new(0, 1.2, 0), x))
			return
		end
		-- up at once, a little too far, and then it sways the way he sways
		local x = math.min(t / 0.34, 1)
		local lift = 1 + 2.2 * (x - 1) ^ 3 + 1.2 * (x - 1) ^ 2
		local sway = math.clamp(t - 0.3, 0, 1)
		set(
			hill,
			low:Lerp(high, lift)
				* CFrame.new(math.sin(t * 5.2) * 0.45 * sway, math.sin(t * 7.4) * 0.3 * sway - 0.6 * sway, 0)
				* CFrame.Angles(0, t * 0.12, math.sin(t * 5.2) * 0.035 * sway)
		)
	end)
	-- cut short: it is not left hanging in the sky
	c.cleanup(function()
		if hills[c.char] == hill then
			hill.stop()
		end
	end)

	shock(place.Position, 13, 0.5)
	lumps(c, place, 12, 3, 8, 1.1, 7)
	dust(c, place.Position, 16, 6, 11, 26)
	-- the hole it leaves, and clods that keep dropping out of its roots
	local hole =
		Fx.mesh("fx_crack", place * CFrame.new(0, 0.07, 0), Vector3.new(9, 1, 9), UMBER, Enum.Material.SmoothPlastic)
	if hole then
		Fx.fade(hole, 0.3, {}, 1.2 / c.speed)
	end
	for i = 1, many(c, 9) do
		later(c, 0.35 + i * 0.09, function()
			if hills[c.char] ~= hill or hill.falling then
				return
			end
			local at = hill.cf * CFrame.new(between(-3.5, 3.5), -4, between(-3, 3))
			local s = between(0.4, 0.9)
			local clod = block(Vector3.new(s, s * 0.7, s), at, if i % 2 == 0 then CLAY else UMBER)
			local down = (at.Position.Y - place.Position.Y) / c.speed
			TweenService:Create(
				clod,
				TweenInfo.new(0.05 * down, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
				{ CFrame = CFrame.new(at.X, place.Position.Y, at.Z) * CFrame.Angles(2, 1, 2) }
			):Play()
			Debris:AddItem(clod, 0.05 * down)
		end)
	end
	-- everybody can see where it is going to come down
	local reach = c.move.range * (1 + c.reach)
	local flat = place * CFrame.new(0, 0.13, 0)
	local mark = Fx.mesh("fx_ring", flat, Vector3.new(2, 1, 2), EDGE)
	if mark then
		mark.Transparency = 0.85
		local cf, size = Fx.fit("fx_ring", flat, Vector3.new(reach * 0.92, 1, reach * 0.92))
		TweenService:Create(
			mark,
			TweenInfo.new(1.1 / c.speed, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
			{ CFrame = cf, Size = size }
		):Play()
		Fx.fade(mark, 0.2, {}, 1.2 / c.speed)
		c.cleanup(function()
			mark:Destroy()
		end)
	end
end

function terran.fall(c: Context)
	local hill = hills[c.char]
	if hill then
		-- he may have turned with it: it comes down where the blow will land
		hill.place = under(c)
		hill.falling = true
	end
end

function terran.mountain(c: Context)
	local hill = hills[c.char]
	local place = under(c)
	local reach = c.move.range * (1 + c.reach)
	if hill then
		hills[c.char] = nil
		hill.falling = false
		-- it stands where it fell for a breath, broken into its peaks, and goes under one by one
		set(hill, place * CFrame.new(0, 1.2, 0))
		local model = hill.model:Clone()
		hill.stop()
		model.Parent = workspace
		for i, child in model:GetChildren() do
			if child:IsA("BasePart") then
				local settled = child.CFrame - UP * 0.6
				local lean = settled * CFrame.Angles(between(-0.12, 0.12), 0, between(-0.12, 0.12))
				TweenService:Create(child, TweenInfo.new(0.1 / c.speed), { CFrame = lean }):Play()
				later(c, 0.42 + i * 0.03, function()
					if child.Parent then
						TweenService:Create(
							child,
							TweenInfo.new(0.55 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
							{ CFrame = lean - UP * 11 }
						):Play()
					end
				end)
			end
		end
		Debris:AddItem(model, 1.5 / c.speed)
	end
	local at = place.Position
	shock(at, reach * 0.6, 0.35)
	later(c, 0.08, function()
		shock(at, reach * 0.98, 0.6)
	end)
	for i = 1, 8 do
		crack(c, place * CFrame.Angles(0, i * 0.785 + 0.2, 0) * CFrame.new(0, 0, -reach * 0.42), 7.4, 2.8, 1.6)
	end
	-- the land folds up round it in rising rings of plates
	for ring = 1, 3 do
		later(c, 0.03 + ring * 0.06, function()
			local r = reach * (0.28 + ring * 0.2)
			flags(c, place * CFrame.Angles(0, ring * 0.35, 0), 6 + ring * 3, r, 1.7 + ring * 0.4, 0.5)
		end)
	end
	lumps(c, place, 18, 4, 13, 1.6, 9)
	dust(c, at, 20, 8, 14, 40, 0.5)
	later(c, 0.12, function()
		dust(c, at, 14, 6, reach * 1.3, 16, 0.62)
	end)
	grit(c, place * CFrame.new(0, 1, 0) * CFrame.Angles(math.pi / 2, 0, 0), 46, 85, 65)
	-- and stone closes over him: the shield of the kit, four plates that snap to his sides and are gone
	for i = 1, 4 do
		local side = CFrame.Angles(0, i * math.pi / 2 + math.pi / 4, 0)
		local out, near = c.cf * side * CFrame.new(0, -0.4, -4.4), c.cf * side * CFrame.new(0, -0.4, -2.3)
		local plate = block(Vector3.new(2.2, 3.4, 0.3), out, if i % 2 == 0 then STONE else CLAY)
		plate.Transparency = 0.25
		Fx.fade(plate, 0.4, { CFrame = near, Size = Vector3.new(1.6, 3, 0.1) }, 0.04 / c.speed)
	end
end

return terran
