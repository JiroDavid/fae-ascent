--!strict
-- the effects of the terran kit: cut stone, dust and one warm edge. Data/Kits/terran.luau names them (fx = "hew") and
-- Casts.luau calls them, for your own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- stone breaks, it does not shine. A blow is a white blink of a few frames, then uneven pieces that fly and fall, a crack
-- with a dark stain round it, and dust that rolls out low. The sword draws its own ribbon (BladeTrail), the way of the
-- shield is drawn here. Nothing can be touched or stood on, so nobody is ever shut in by a wall.
--
-- a beat runs before the pose of its frame is written, so on a blow the hands still stand where they were a frame ago,
-- and in a swing that is up to three studs. The places of contact are therefore the ones of the hit frame in
-- art/combat/r6/races6/terran_*.py, seen from the root. What follows a hand or a foot reads the real one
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
local DUST, SAND = rgb(176, 148, 112), rgb(210, 160, 104)
-- the lit edge, the only thing that is neon. Darker than it looks: neon in daylight comes out about twice as bright
local EDGE = rgb(218, 112, 42)
local PALE = rgb(255, 236, 206)
local SLATE, ROCK = Enum.Material.Slate, Enum.Material.Rock
local TONES = { STONE, CLAY, STONE, UMBER, CLAY }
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

-- the part of a context a loose piece needs
type Who = { speed: number, mine: boolean }

-- full for your own move, about half for everybody else's
local function many(c: Who, n: number): number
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
	local hit = workspace:Raycast(Vector3.new(at.X, c.floor.Y + 6, at.Z), UP * -14, Fx.groundOnly(c.char))
	return if hit then hit.Position else Vector3.new(at.X, c.floor.Y, at.Z)
end

-- a place seen from the root, x to his right and z behind him
local function spot(c: Context, x: number, y: number, z: number): Vector3
	return c.cf:PointToWorldSpace(Vector3.new(x, y, z))
end

-- the floor below such a place, looking the way he looks
local function under(c: Context, x: number, z: number): CFrame
	return c.cf.Rotation + ground(c, spot(c, x, 0, z))
end

-- the shield as it is held: it stands along Y, its front looks to -X
local function shield(c: Context): CFrame
	local grip = c.char:FindFirstChild("LeftGrip")
	return if grip and grip:IsA("BasePart") then grip.CFrame else c.hand("left")
end

-- the corner of the shield that is lowest
local function rim(c: Context): Vector3
	local at = shield(c)
	local low = at.Position
	for y = -1, 1, 2 do
		for z = -1, 1, 2 do
			local corner = at:PointToWorldSpace(Vector3.new(-0.4, y * 1.65, z * 1.05))
			if corner.Y < low.Y then
				low = corner
			end
		end
	end
	return low
end

-- the floor under one of his feet
local function foot(c: Context, side: string): CFrame
	local part = c.char:FindFirstChild(side .. "Foot")
	local at = if part and part:IsA("BasePart") then part.Position else c.floor
	return c.cf.Rotation + ground(c, at)
end

---------------------------------------------------------------- materials

-- a plain block of stone, nothing touches it
local function block(size: Vector3, cf: CFrame, colour: Color3, material: Enum.Material?): Part
	local p = Fx.neon(size, cf, colour)
	p.Material = material or SLATE
	return p
end

type Puffs =
	{ size: number, speed: number, spread: number, width: number?, life: number?, clear: number?, pull: number? }

-- rolling dust, thrown along -Z of at
local function puffs(c: Who, at: CFrame, count: number, b: Puffs)
	local width = b.width or 0.2
	local anchor = block(Vector3.new(width, width, 0.2), at, DUST)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = Fx.TEX.puff
	e.FlipbookLayout, e.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
	e.FlipbookStartRandom = false
	e.Color = ColorSequence.new(DUST:Lerp(PALE, 0.2), CLAY:Lerp(DUST, 0.4))
	e.LightEmission, e.LightInfluence = 0, 0.75
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, b.size * 0.4, b.size * 0.15),
		NumberSequenceKeypoint.new(0.3, b.size * 0.85, b.size * 0.25),
		NumberSequenceKeypoint.new(1, b.size * 1.1, b.size * 0.3),
	})
	local thin = b.clear or 0.35
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, thin),
		NumberSequenceKeypoint.new(0.6, thin + 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	local life = b.life or 0.7
	e.Lifetime = NumberRange.new(life * 0.6, life)
	e.EmissionDirection, e.SpreadAngle = Enum.NormalId.Front, Vector2.new(b.spread, b.spread)
	e.Speed, e.Drag = NumberRange.new(b.speed * 0.4, b.speed), 4.5
	e.Acceleration = UP * (b.pull or -4)
	e.Rotation, e.RotSpeed = NumberRange.new(-180, 180), NumberRange.new(-30, 30)
	e.TimeScale = labSpeed()
	e.Rate = 0
	e.Parent = anchor
	e:Emit(many(c, count))
	Debris:AddItem(anchor, life / c.speed + 0.1)
end

-- dust that rolls out over the floor: a cloud that climbs hides the fight
local function dust(c: Who, at: Vector3, count: number, size: number, width: number, speed: number, clear: number?)
	puffs(c, CFrame.new(at + UP * 0.35) * CFrame.Angles(math.pi / 2, 0, 0), count, {
		size = size,
		speed = speed,
		spread = 86,
		width = width,
		life = 0.85,
		clear = clear,
	})
end

-- the blink of the blow itself, three or four frames, and a warm light that does not leave the place
local function flash(c: Who, at: Vector3, size: number)
	Fx.burstStar(at, size, PALE, 0.07)
	if not c.mine then
		return
	end
	local anchor = block(Vector3.one * 0.2, CFrame.new(at), DUST)
	anchor.Transparency = 1
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Brightness = SAND, math.min(4 + size, 12), 1.8
	lamp.Parent = anchor
	local time = 0.14 / c.speed
	TweenService:Create(lamp, TweenInfo.new(time), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time)
end

-- grit: short dark strokes that fly out of a blow and fall like stones
local function grit(c: Who, at: CFrame, count: number, speed: number, spread: number)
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
local function throw(c: Who, list: { Chip })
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

-- a broken piece: no two are as wide, as thick or as pointed
local function chunk(size: number, cf: CFrame, i: number): BasePart
	local colour = TONES[i % #TONES + 1]
	local p = if i % 3 == 0
		then Fx.mesh(
			"fx_shard",
			cf,
			Vector3.new(between(1, 1.7), between(0.6, 0.95), between(0.8, 1.4)) * size,
			colour,
			SLATE
		)
		else Fx.mesh(
			"fx_boulder",
			cf,
			Vector3.new(between(0.35, 0.6), between(0.2, 0.42), between(0.3, 0.6)) * size,
			colour,
			SLATE
		)
	return p or block(Vector3.new(1, 0.5, 0.8) * size, cf, colour)
end

local function spin(): Vector3
	return Vector3.new(between(-1, 1), between(-1, 1), 0.3).Unit
end

-- pieces out of a stroke: at looks the way they go
local function chips(c: Who, at: CFrame, count: number, far: number, size: number, spread: number)
	local list = {}
	for i = 1, many(c, count) do
		local way = at * CFrame.Angles(rad(between(-spread, spread)), rad(between(-spread, spread)), 0)
		local to = (way * CFrame.new(0, 0, -far * between(0.45, 1))).Position
		local from = way * CFrame.Angles(between(-3, 3), between(-3, 3), 0)
		table.insert(list, {
			part = chunk(size * between(0.4, 1.1), from, i),
			from = from,
			to = to - UP * between(0.5, 2),
			high = between(0.3, 1),
			spin = spin(),
			time = between(0.32, 0.55),
		})
	end
	throw(c, list)
end

-- lumps thrown out of the ground all round a point
local function lumps(c: Who, floor: CFrame, count: number, from: number, out: number, size: number, high: number)
	local list, n = {}, many(c, count)
	for i = 1, n do
		local turn = floor * CFrame.Angles(0, (i + between(-0.4, 0.4)) * 6.28 / n, 0)
		local start = turn * CFrame.new(0, 0, -from)
		table.insert(list, {
			part = chunk(size * between(0.8, 2.1), start, i),
			from = start,
			to = (turn * CFrame.new(0, 0, -from - out * between(0.5, 1.1))).Position,
			high = high * between(0.45, 1),
			spin = spin(),
			time = between(0.5, 0.8),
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

-- the floor breaks round a blow: plates of all sizes jump up and lean away from it
local function flags(c: Context, floor: CFrame, count: number, radius: number, size: number, stay: number)
	local n = many(c, count)
	for i = 1, n do
		local turn = floor * CFrame.Angles(0, (i + between(-0.35, 0.35)) * 6.28 / n, 0)
		local s = size * between(0.6, 1.35)
		local at = ground(c, (turn * CFrame.new(0, 0, -radius * between(0.78, 1.12))).Position)
		local up = CFrame.new(at + UP * s * 0.14)
			* turn.Rotation
			* CFrame.Angles(rad(between(12, 48)), 0, rad(between(-16, 16)))
			* CFrame.Angles(0, between(0, 6.28), 0)
		local plate = Fx.mesh(
			"fx_boulder",
			up,
			Vector3.new(between(0.55, 0.85), between(0.15, 0.26), between(0.45, 0.7)) * s,
			TONES[i % #TONES + 1],
			SLATE
		) or block(Vector3.new(s * 1.25, s * 0.35, s), up, CLAY)
		rise(c, plate, plate.CFrame, s, radius * 0.006, stay + between(0, 0.18))
	end
end

-- a stone as tall as a man that breaks out of the ground, with a splinter leaning on it. at: its foot
local function menhir(c: Context, at: CFrame, wide: number, tall: number, wait: number, stay: number, i: number)
	local lean = at * CFrame.Angles(rad(between(-7, 3)), rad(between(-18, 18)), rad(between(-7, 7)))
	local body = lean * CFrame.new(0, tall * 0.42, 0)
	local stone = Fx.mesh(
		"fx_boulder",
		body,
		Vector3.new(wide * 0.54, tall * 0.68, wide * between(0.28, 0.38)),
		TONES[i % 3 + 1],
		SLATE
	) or block(Vector3.new(wide, tall, wide * 0.5), body, STONE)
	rise(c, stone, stone.CFrame, tall, wait, stay, 0.5)
	local side = if i % 2 == 0 then 1 else -1
	local root = at
		* CFrame.new(side * wide * between(0.35, 0.5), -0.2, wide * between(-0.3, 0.1))
		* CFrame.Angles(rad(between(-14, 4)), between(0, 6), rad(-side * between(10, 24)))
	local low = tall * between(0.35, 0.6)
	local splinter = Fx.mesh(
		"fx_rock_spike",
		root,
		Vector3.new(wide * 0.5, low / 2.2, wide * 0.42),
		if i % 2 == 0 then CLAY else UMBER,
		SLATE
	)
	if splinter then
		rise(c, splinter, splinter.CFrame, low, wait + 0.03, stay, 0.45)
	end
end

-- the floor splits outward from a point: the lines run out in five frames, are warm for a moment, and a stain stays
-- round them. wide is how far they reach, or by how much for every side
local function crack(c: Context, at: CFrame, wide: number | Vector3, stay: number)
	local scale = if type(wide) == "number" then Vector3.new(wide, 1, wide) else wide
	local far = math.max(scale.X, scale.Z)
	Fx.scorch(at.Position, (scale.X + scale.Z) * 0.8, UMBER, stay + 0.5)
	local turned = if type(wide) == "number" then at * CFrame.Angles(0, between(0, 6.28), 0) else at
	for i, look in { { UMBER, 0.07, 1, stay }, { EDGE, 0.11, 0.6, 0.05 } } :: { { any } } do
		local cf = turned * CFrame.new(0, look[2], 0)
		local small = Vector3.new(scale.X * 0.3, 1, scale.Z * 0.3) * look[3]
		local p = Fx.mesh("fx_crack", cf, small, look[1], if i == 1 then Enum.Material.SmoothPlastic else nil)
		if p then
			p.Transparency = if i == 1 then 0.1 else 0.25
			local goal, size = Fx.fit("fx_crack", cf, Vector3.new(scale.X * look[3], 1, scale.Z * look[3]))
			local time = (0.05 + far * 0.006) / c.speed
			TweenService:Create(p, TweenInfo.new(time, Enum.EasingStyle.Quad), { CFrame = goal, Size = size }):Play()
			Fx.fade(p, if i == 1 then 0.6 else 0.3, {}, look[4])
		end
	end
end

-- the push of a blow running out over the floor to where it still hits: a thin brushed line with dust behind it
local function shock(c: Context, at: Vector3, size: number, time: number)
	Fx.wave(at, size, UMBER, STONE, SAND, time)
	dust(c, at, math.ceil(5 + size * 0.5), 1 + size * 0.07, size * 0.5, 10 + size * 2.4, 0.45)
end

-- the way of the shield through the air, a band as tall as the shield with its upper rim lit. hub: the middle of the
-- turn with the plane of the swing in XZ, 0 degrees is -Z and 90 is X
type Band = { radius: number, tall: number, from: number, to: number, draw: number, time: number }
local function band(hub: CFrame, b: Band)
	-- in a thread of its own: Casts lets the cuts of this one stand back behind the ribbon of the sword, and the shield has
	-- no ribbon
	task.spawn(Fx.slash, hub * CFrame.new(0, b.tall / 2, 0), {
		radius = b.radius,
		width = b.tall,
		from = b.from,
		to = b.to,
		deep = UMBER,
		body = STONE,
		edge = SAND,
		time = b.time,
		draw = b.draw,
		stay = 0.04,
		clear = 0.1,
		glow = 0.15,
		lean = 86,
		grow = 0.03,
	})
end

-- what a blow of his leaves on a body: a blink, pieces knocked out of the far side and a puff of dust
function terran.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAlong(at, flat) else CFrame.new(at)
	local size = if heavy then 1.45 else 1
	local who: Who = { speed = labSpeed(), mine = true }
	Fx.burstStar(at + UP * 0.3 - way.LookVector * 0.7, 3 * size, PALE, 0.08)
	local out = way * CFrame.new(0, 0.3, 0.3) * CFrame.Angles(rad(18), 0, 0)
	chips(who, out, if heavy then 6 else 3, 4.5 * size, 0.55 * size, 42)
	grit(who, out, if heavy then 14 else 8, 38 * size, 40)
	puffs(who, out, if heavy then 5 else 3, { size = 1.1 * size, speed = 15, spread = 55, life = 0.45, clear = 0.4 })
end

---------------------------------------------------------------- the combo

local TREADS: { [string]: string } = { m1_1 = "Left", m1_3 = "Left", m1_4 = "Right", x = "Right" }

-- a foot comes down
function terran.tread(c: Context)
	local clip = c.move.clip or ""
	local at = foot(c, TREADS[clip] or "Left")
	local big = if c.move.ultimate then 1.9 elseif clip == "m1_4" then 1.3 else 1
	dust(c, at.Position, math.ceil(4 * big), 0.8 * big, 0.8 * big, 13 * big)
	chips(c, at * CFrame.Angles(rad(75), 0, 0), math.ceil(2 * big), 2 * big, 0.35 * big, 55)
	if big > 1 then
		crack(c, at, 1.1 * big, 0.35)
	end
end

-- 1: over the rim and straight down in front of him; a frame later the point is in the floor
function terran.hew(c: Context)
	local at = spot(c, 0.2, -0.7, -7)
	local down = CFrame.lookAt(at, spot(c, -0.7, -2.4, -8.2))
	flash(c, at, 3.2)
	grit(c, down, 12, 44, 22)
	chips(c, down * CFrame.Angles(rad(35), 0, 0), 3, 4, 0.5, 26)
	later(c, 1 / 60, function()
		local floor = under(c, -1, -7.3)
		crack(c, floor * CFrame.Angles(0, rad(8), 0), Vector3.new(1, 1, 2), 0.4)
		dust(c, floor.Position, 5, 1, 0.8, 15)
		chips(c, floor * CFrame.Angles(rad(58), 0, 0), 4, 3.2, 0.5, 34)
	end)
end

-- 2: the shield swung shut like a door, from behind his left side to the front. He stands before the hit himself, so
-- the band comes in from the left of him and the pieces leave to the right
function terran.gate(c: Context)
	band(c.cf * CFrame.new(0.1, -0.4, -1.8), {
		radius = 4.2,
		tall = 3.1,
		from = -150,
		to = 6,
		draw = 0.035,
		time = 0.24,
	})
	flash(c, spot(c, 0.2, 0.7, -6), 5)
	local right = CFrame.lookAt(spot(c, 0.3, 0, -5.9), spot(c, 5, 1.6, -8.4))
	chips(c, right, 7, 6, 0.75, 26)
	grit(c, right, 14, 50, 24)
	puffs(c, right, 6, { size = 1.4, speed = 30, spread = 20, life = 0.55 })
	puffs(c, right * CFrame.Angles(rad(50), 0, 0), 3, { size = 1.1, speed = 20, spread = 26, life = 0.5 })
	dust(c, under(c, -0.7, -3.4).Position, 4, 0.9, 1, 14)
end

-- 3: everything goes through the point: splinters of stone fly on along the line, as far as it hits
function terran.delve(c: Context)
	local far = 1 + c.reach
	local line = CFrame.lookAt(spot(c, 1.05, -0.8, -9.2), spot(c, 1.15, -0.7, -13))
	flash(c, line.Position, 3.2)
	for i = 1, many(c, 5) do
		local lies = line
			* CFrame.Angles(0, 0, i * 1.9)
			* CFrame.new(0, between(0.1, 0.4), between(-0.4, 0.6))
			* CFrame.Angles(rad(between(-88, -78)), 0, 0)
		local long = between(0.9, 1.7)
		local p = Fx.mesh(
			"fx_shard",
			lies,
			Vector3.new(between(0.5, 0.9), long, between(0.4, 0.8)),
			TONES[i % #TONES + 1],
			SLATE
		)
		if p then
			local way = (lies.UpVector + line.LookVector * 1.5).Unit
			Fx.fade(p, 0.26, { CFrame = p.CFrame + way * between(2, 3.6) * far, Size = p.Size * 0.5 })
		end
	end
	grit(c, line, 18, 66 * far, 9)
	puffs(c, line, 5, { size = 1, speed = 38 * far, spread = 9, life = 0.45 })
	-- what it pushes aside opens round the point
	puffs(c, line * CFrame.new(0, 0, -0.6), 6, { size = 0.9, speed = 15, spread = 88, life = 0.4, clear = 0.45 })
	local floor = under(c, 1.1, -9.6 * far)
	crack(c, floor, Vector3.new(0.9, 1, 3.2 * far), 0.4)
	dust(c, floor.Position, 4, 0.9, 1.4, 12)
end

function terran.breach(c: Context)
	if c.index <= 1 then
		-- the backhand, from left to right and a little up
		local at = spot(c, 2.7, 0.6, -6)
		local way = CFrame.lookAt(at, spot(c, 6, 1.6, -4.6))
		flash(c, at, 2.8)
		grit(c, way, 14, 48, 20)
		chips(c, way, 4, 4.5, 0.5, 26)
		return
	end
	-- the boot goes through the gap, straight ahead at the height of the hip
	local sole = CFrame.lookAt(spot(c, 0.75, 0, -4.9), spot(c, 0.75, 0.4, -9))
	flash(c, sole.Position, 4.6)
	chips(c, sole, 9, 7, 0.75, 34)
	grit(c, sole, 16, 56, 26)
	puffs(c, sole, 7, { size = 1.4, speed = 36, spread = 16, life = 0.55 })
	puffs(c, sole, 7, { size = 1, speed = 17, spread = 88, life = 0.42, clear = 0.4 })
	-- and the leg he stands on is pushed into the floor
	local stand = foot(c, "Left")
	crack(c, stand, 1.4, 0.4)
	dust(c, stand.Position, 5, 1, 1, 16)
end

-- 5: the wheel starts. The sword leaves its ribbon, the shield its band, and dust is dragged round under them
function terran.grind(c: Context)
	local live = true
	c.cleanup(function()
		live = false
	end)
	for i = 0, 3 do
		later(c, i * 2 / 60, function()
			if not live then
				return
			end
			for _, at in { shield(c).Position, c.tip() } do
				local floor = c.cf.Rotation + ground(c, at)
				dust(c, floor.Position, 2, 0.9, 0.8, 11, 0.45)
			end
			grit(c, CFrame.new(c.tip()) * c.cf.Rotation * CFrame.Angles(rad(20), rad(i * 90), 0), 4, 26, 30)
		end)
	end
	-- it comes round his right side to the front and only then falls
	later(c, 4 / 60, function()
		if live then
			band(c.cf * CFrame.new(0, 0.5, -1.1), {
				radius = 4,
				tall = 2.9,
				from = -153,
				to = -335,
				draw = 0.042,
				time = 0.24,
			})
		end
	end)
end

-- and ends with the rim of the shield in the floor before him
function terran.millstone(c: Context)
	local far = 1 + c.reach
	local at = under(c, -1.4, -5)
	flash(c, at.Position + UP * 1.3, 5.4)
	shock(c, c.floor, 11.4 * far, 0.36)
	crack(c, at, 4.6 * far, 0.8)
	flags(c, at, 9, 3.2 * far, 1.5, 0.3)
	lumps(c, at, 8, 1, 6, 0.8, 3.6)
	dust(c, at.Position, 9, 1.7, 2.5, 26)
	grit(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(60), 0, 0), 18, 48, 60)
end

---------------------------------------------------------------- Q, Shield Bash

-- the push off: the ground under his back foot breaks backwards. It stays low, the camera is right behind it
function terran.charge(c: Context)
	local back = foot(c, "Right")
	crack(c, back, 1.7, 0.5)
	flags(c, back, 4, 1.4, 0.8, 0.2)
	puffs(c, back * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(14), math.pi, 0), 6, {
		size = 1.2,
		speed = 24,
		spread = 28,
		life = 0.6,
	})
	-- he tears dust along with him
	local live = true
	c.cleanup(function()
		live = false
	end)
	for i = 1, 3 do
		later(c, i * 0.035, function()
			if live then
				dust(c, ground(c, c.root.Position), 3, 0.9, 1.4, 9, 0.45)
			end
		end)
	end
end

-- shield, shoulder and man in one piece. He hides the shield completely, so the blow is seen on both sides of him and
-- in the ground that breaks open ahead, as wide and as far as it hits
function terran.bash(c: Context)
	local far = 1 + c.reach
	flash(c, spot(c, -0.2, 0.2, -6.4), 7)
	for side = -1, 1, 2 do
		local wing = CFrame.lookAt(spot(c, -0.2 + side * 1.2, -0.6, -6.2), spot(c, side * 7, 1.4, -9.4))
		chips(c, wing, 6, 7, 0.9, 26)
		puffs(c, wing, 6, { size = 1.7, speed = 38, spread = 18, life = 0.6 })
		grit(c, wing, 10, 58, 22)
	end
	shock(c, under(c, -0.2, -5.6).Position, 5 * far, 0.3)
	crack(c, under(c, -0.2, -6), 2.4, 0.7)
	for i = 1, 3 do
		later(c, i * 0.03, function()
			local z = -5.4 - i * 2.1 * far
			local wide = (1.5 + i * 1.05) * far
			crack(c, under(c, between(-0.6, 0.6), z), Vector3.new(wide * 0.8, 1, 1.7), 0.7)
			for side = -1, 1, 2 do
				local at = under(c, side * wide, z) * CFrame.Angles(0, rad(-side * 38), 0)
				flags(c, at, 2, 0.6, 1.1 + i * 0.25, 0.25)
				puffs(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(30), 0, 0), 2, {
					size = 1.2 + i * 0.15,
					speed = 18,
					spread = 24,
				})
			end
		end)
	end
end

-- and up: the ground before the shield is lifted with it
function terran.heave(c: Context)
	for i = -1, 1 do
		local at = under(c, i * 1.8, -6.6 + math.abs(i) * 0.7) * CFrame.Angles(rad(14), 0, 0)
		menhir(c, at, 1.5, 2.6 - math.abs(i) * 0.9 + between(-0.3, 0.3), math.abs(i) * 0.03, 0.28, i + 2)
	end
	local lift = CFrame.lookAt(spot(c, 0, 0.6, -5.6), spot(c, 0, 5, -7.6))
	chips(c, lift, 6, 5, 0.6, 28)
	puffs(c, lift, 4, { size = 1.2, speed = 24, spread = 20, life = 0.5 })
end

---------------------------------------------------------------- E, Mountain's Oath

-- the flat of the sword on the face of the shield
function terran.clang(c: Context)
	local at = spot(c, -1.1, 0.5, -2.5)
	flash(c, at, 2.4)
	grit(c, CFrame.lookAt(at, spot(c, -1.6, 1.8, -5)), 18, 36, 48)
	puffs(c, CFrame.lookAt(at, spot(c, -1.4, 0.6, -5)), 3, { size = 0.6, speed = 12, spread = 70, life = 0.35 })
end

-- stones leave the ground round him and hang there for as long as the shield is up
function terran.vow(c: Context)
	local floor = base(c)
	local n = many(c, 8)
	for i = 1, n do
		local a = floor * CFrame.Angles(0, (i + between(0.2, 0.8)) * 6.28 / n, 0) * CFrame.new(0, 0, -between(3.4, 5.8))
		local p = chunk(between(0.7, 1.6), a * CFrame.new(0, -0.5, 0) * CFrame.Angles(0, between(0, 6), 0), i)
		local high = p.CFrame + UP * between(1.4, 3.8)
		TweenService:Create(
			p,
			TweenInfo.new(0.26 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ CFrame = high * CFrame.Angles(between(-0.8, 0.8), between(-1, 1), 0) }
		):Play()
		dust(c, a.Position, 1, 0.7, 0.4, 5, 0.45)
		later(c, 0.265, function()
			if p.Parent then
				-- and they drop with it
				Fx.fade(p, 0.14, { CFrame = high - UP * 4 })
			end
		end)
		Debris:AddItem(p, 0.6 / c.speed)
	end
	Fx.flare(c.tip(), EDGE, 2.2, 0.2)
end

-- the shield goes into the ground on its rim, and a half circle of standing stones answers where the oath ends
function terran.oath(c: Context)
	local floor = base(c)
	local reach = c.move.range * (1 + c.reach)
	local front = under(c, -1.6, -3.5)
	flash(c, front.Position + UP * 1.4, 4.6)
	shock(c, c.floor, reach * 0.96, 0.45)
	crack(c, front, 3.6, 0.9)
	flags(c, front, 7, 2.4, 1.2, 0.35)
	grit(c, front * CFrame.new(0, 0.3, 0) * CFrame.Angles(rad(65), 0, 0), 16, 44, 60)
	dust(c, front.Position, 8, 1.6, 2.5, 26)
	-- the ones behind him are left out, that is where the camera stands
	local n = if c.mine then 11 else 7
	for i = 0, n - 1 do
		local x = i / (n - 1)
		local turn = floor * CFrame.Angles(0, rad(105 - 210 * x + between(-4, 4)), 0)
		local at = ground(c, (turn * CFrame.new(0, 0, -reach * between(0.8, 0.88))).Position)
		local wait = 0.04 + math.abs(x - 0.5) * 0.2
		local tall = 3.4 - math.abs(x - 0.5) * 1.8 + between(-0.6, 0.6)
		menhir(c, turn.Rotation + at, between(1.8, 2.7), tall, wait, 0.5, i)
		later(c, wait, function()
			dust(c, at, 2, 1.1, 1.6, 10, 0.45)
		end)
	end
end

---------------------------------------------------------------- R, Earthquake

-- while the leg hangs in the air, sand and pebbles run up from the floor under it
function terran.lift(c: Context)
	local at = under(c, 1.7, -0.8)
	for i = 1, many(c, 8) do
		later(c, i * 0.028, function()
			local a = at * CFrame.new(between(-2.2, 2.2), 0, between(-2.4, 1.2))
			local p = chunk(between(0.3, 0.75), a * CFrame.Angles(0, between(0, 6), 0), i)
			Fx.fade(p, 0.42, { CFrame = p.CFrame * CFrame.Angles(1, 1, 0) + UP * between(1.2, 2.8) }, 0.02)
		end)
	end
	puffs(c, at * CFrame.new(0, 0.2, 0) * CFrame.Angles(math.pi / 2, 0, 0), 4, {
		size = 0.8,
		speed = 7,
		spread = 14,
		width = 3,
		pull = 3,
		clear = 0.5,
	})
end

function terran.quake(c: Context)
	local at = under(c, 1.8, -1.1)
	local reach = c.move.range * (1 + c.reach)
	flash(c, at.Position + UP * 0.8, 4.8)
	shock(c, at.Position, reach * 0.45, 0.28)
	later(c, 0.07, function()
		shock(c, c.floor, reach * 0.97, 0.5)
	end)
	crack(c, at, 5, 1)
	for i = 1, 5 do
		later(c, 0.05 + (i % 2) * 0.03, function()
			local out = base(c) * CFrame.Angles(0, rad(i * 72 + between(-14, 14)), 0) * CFrame.new(0, 0, -reach * 0.55)
			crack(c, CFrame.new(ground(c, out.Position)) * out.Rotation, between(3, 4.6), 0.8)
		end)
	end
	-- the floor goes up in rings that run away from the foot, the far ones bigger
	for ring = 1, 3 do
		later(c, 0.02 + ring * 0.06, function()
			flags(
				c,
				base(c) * CFrame.Angles(0, ring * 0.4, 0),
				5 + ring * 3,
				reach * (0.14 + ring * 0.26),
				1 + ring * 0.4,
				0.28
			)
		end)
	end
	lumps(c, at, 11, 1.6, 9, 0.8, 5)
	dust(c, at.Position, 10, 2, 2.4, 34)
	grit(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(math.pi / 2, 0, 0), 24, 58, 60)
end

---------------------------------------------------------------- C, Raise the Ramparts

-- the rim is stabbed into the ground behind him
function terran.dig(c: Context)
	local at = c.cf.Rotation + ground(c, rim(c))
	chips(c, at * CFrame.Angles(rad(62), 0, 0), 5, 2.4, 0.45, 40)
	dust(c, at.Position, 5, 0.8, 0.6, 12)
	crack(c, at, 1.1, 0.5)
end

-- and ploughs: a groove follows it and clods jump out, until it leaves the ground
function terran.furrow(c: Context)
	local live = true
	c.cleanup(function()
		live = false
	end)
	local last = ground(c, rim(c))
	for i = 1, 11 do
		later(c, i / 60, function()
			local now = rim(c)
			if not live or now.Y > c.floor.Y + 0.5 then
				return
			end
			local at = ground(c, now)
			local gone = Vector3.new(at.X - last.X, 0, at.Z - last.Z)
			if gone.Magnitude < 0.25 then
				return
			end
			local along = CFrame.lookAlong((at + last) / 2, gone)
			Fx.scorch(along.Position, 1.9, UMBER, 0.9)
			local groove = Fx.mesh(
				"fx_crack",
				along * CFrame.new(0, 0.08, 0),
				Vector3.new(0.7, 1, gone.Magnitude * 0.6 + 0.4),
				UMBER,
				Enum.Material.SmoothPlastic
			)
			if groove then
				Fx.fade(groove, 0.5, {}, 0.6)
			end
			chips(c, CFrame.lookAlong(at, gone) * CFrame.Angles(rad(50), 0, 0), 2, 2.8, 0.55, 32)
			puffs(c, CFrame.lookAlong(at + UP * 0.3, gone) * CFrame.Angles(rad(40), 0, 0), 2, {
				size = 0.8,
				speed = 13,
				spread = 34,
				life = 0.5,
			})
			last = at
		end)
	end
end

-- the rim is ripped out up to the sky, the ground tears on from there and two walls stand up along the tear
function terran.ramparts(c: Context)
	local floor = base(c)
	local area = c.move.shape
	local long = (if area and area.kind == "line" then area.front else c.move.range) * (1 + c.reach)
	-- upright, round the shoulder that throws it: -88 is where it left the ground, 32 where it stops
	band(c.cf * CFrame.new(-1, 0.6, -1.2) * CFrame.Angles(0, 0, math.pi / 2), {
		radius = 4,
		tall = 2,
		from = -90,
		to = 32,
		draw = 0.03,
		time = 0.26,
	})
	local out = under(c, -1.1, -4.4)
	flash(c, out.Position + UP * 1.6, 4.8)
	chips(c, out * CFrame.Angles(rad(66), 0, 0), 7, 6, 0.8, 26)
	puffs(c, out * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(70), 0, 0), 5, { size = 1.5, speed = 34, spread = 18 })
	-- the tear that opens between them
	local steps = if c.mine then 6 else 4
	for i = 1, steps do
		local x = i / steps
		later(c, x * 0.22, function()
			local at = under(c, -1.1 * (1 - x) + between(-0.6, 0.6), -3 - (long - 6) * x)
			crack(c, at * CFrame.Angles(0, between(-0.3, 0.3), 0), Vector3.new(between(1.6, 2.6), 1, 3.2), 0.8)
			chips(c, at * CFrame.Angles(rad(52), 0, 0), 4, 6, 0.95, 32)
			dust(c, at.Position, 4, 1.7, 3, 18, 0.45)
		end)
	end
	-- the walls run away from him along both edges of what is hit, every stone taller than the one before. The road
	-- between them stays open to the eye, and they are pictures only: nothing stops at them
	local pieces = if c.mine then 8 else 5
	local step = (long - 5) / pieces
	for i = 1, pieces do
		local wait = 0.02 + i * 0.03
		for side = -1, 1, 2 do
			local x = side * (6.9 + between(-0.4, 0.5))
			local at = under(c, x, -3.6 - (i - 0.5) * step + between(-0.4, 0.4))
			local tall = 2.8 + i * 0.42 + between(-0.7, 0.7)
			-- the broad side looks at the road
			local stands = at * CFrame.Angles(0, rad(90), 0) * CFrame.Angles(rad(side * between(2, 9)), 0, 0)
			menhir(c, stands, step * between(1, 1.25), tall, wait, 0.75, i + side)
			later(c, wait, function()
				dust(c, at.Position, 2, 1.5, 2, 13, 0.45)
			end)
		end
	end
	-- the last blow of it, at the far end
	later(c, 0.25, function()
		local far = ground(c, (floor * CFrame.new(0, 0, -long + 3)).Position)
		shock(c, far, 7, 0.4)
		lumps(c, CFrame.new(far) * floor.Rotation, 7, 1, 5, 1.2, 5)
	end)
end

---------------------------------------------------------------- X, Fall of the Mountain

-- a mountain made of what we have: broad boulders, peaks that lean their own way, and torn roots under it
type Peak = { part: BasePart, at: CFrame }
type Hill = { model: Model, peaks: { Peak }, cf: CFrame, place: CFrame, size: number, stop: () -> (), falling: boolean }
local hills: { [Model]: Hill } = setmetatable({}, { __mode = "k" }) :: any

local function set(hill: Hill, cf: CFrame)
	hill.cf = cf
	for _, peak in hill.peaks do
		peak.part.CFrame = cf * peak.at
	end
end

local function target(c: Context): CFrame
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
	-- shoulders of rock, so it is no ball with cones on it: x, y, z, size
	for i, p in { { -3.6, 0.4, 1.2, 2.3 }, { 3.4, 0.7, 0.4, 2.6 }, { 0.6, 0.2, -3.4, 2.2 } } do
		local at = CFrame.new(Vector3.new(p[1], p[2], p[3]) * size) * CFrame.Angles(i, i * 2.1, 0.4)
		add(Fx.mesh("fx_boulder", at, Vector3.new(1, 0.8, 0.9) * p[4] * size, TONES[i + 1], ROCK))
	end
	-- x, z, width, height of the peaks, and the same turned over for the roots
	for i, p in { { 0.3, 0.2, 5.6, 4.4 }, { -2.7, 0.9, 3.9, 2.6 }, { 2.9, -0.9, 3.5, 3.3 }, { -0.6, -2.7, 3.2, 1.9 } } do
		local at = CFrame.new(p[1] * size, 0.6 * size, p[2] * size)
			* CFrame.Angles(rad(p[2] * 6), 0, rad(-p[1] * 6))
			* CFrame.Angles(0, i * 1.3, 0)
		local wide = Vector3.new(p[3], p[4], p[3] * 0.8) * size
		add(Fx.mesh("fx_rock_spike", at, wide, if i % 2 == 0 then CLAY else STONE, ROCK))
	end
	for i, p in { { 0, 0, 3.4, 2.2 }, { -2.4, 1, 2.2, 1.3 }, { 2.1, -1.2, 2.6, 1.7 } } do
		local at = CFrame.new(p[1] * size, -1.6 * size, p[2] * size) * CFrame.Angles(math.pi + 0.12 * i, i * 2, 0.15)
		add(Fx.mesh("fx_rock_spike", at, Vector3.new(p[3], p[4], p[3] * 0.8) * size, UMBER, ROCK))
	end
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

-- how he pulls at it, in seconds after sword and shield went under: the clip straightens up at these
local PULLS = { 0.083, 0.233, 0.4, 0.567 }

-- the sword as a lever and the shield as a shovel go into the ground, and it begins to open where it will tear
function terran.grasp(c: Context)
	local place = target(c)
	for _, at in { under(c, 1.7, -6.1), under(c, -2.5, -4.3) } do
		crack(c, at, 1.6, 0.8)
		dust(c, at.Position, 5, 1, 0.8, 16)
		chips(c, at * CFrame.Angles(rad(60), 0, 0), 4, 3, 0.55, 36)
	end
	flash(c, under(c, -0.4, -5.2).Position + UP * 0.8, 4)
	-- it gives a little with every pull
	for pull, wait in PULLS do
		later(c, wait, function()
			local wide = 3 + pull * 1.5
			crack(c, place, wide, 0.75 - pull * 0.12)
			flags(c, place, 4 + pull, wide * 0.8, 1.1, 0.1)
			dust(c, place.Position, 5, 1.3, wide, 9, 0.45)
			-- and the ground at his tools comes up with it
			chips(c, under(c, 0, -5.6) * CFrame.Angles(rad(66), 0, 0), 2, 2.4, 0.5, 40)
		end)
	end
end

function terran.uproot(c: Context)
	local old = hills[c.char]
	if old then
		old.stop()
	end
	local place = target(c)
	local hill = build(c, place)
	hills[c.char] = hill
	local low, high = place * CFrame.new(0, -3, 0), place * CFrame.new(0, 12, 10)
	set(hill, low)
	local began = os.clock()
	local step: RBXScriptConnection
	local fell: number? = nil
	local from = high
	-- it lies on his hands: from here on it goes where they go, down with his knees and aside with his step
	local function carried(): Vector3
		return c.root.CFrame:PointToObjectSpace((c.hand("left").Position + c.hand("right").Position) / 2)
	end
	local held: Vector3? = nil
	local off = Vector3.zero
	step = RunService.PreRender:Connect(function(dt)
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
		-- up at once and a little too far
		local x = math.min(t / 0.34, 1)
		local lift = 1 + 2.2 * (x - 1) ^ 3 + 1.2 * (x - 1) ^ 2
		if x >= 1 then
			local now = carried()
			local first = held or now
			held = first
			off = off:Lerp(now - first, 1 - math.exp(-14 * dt * c.speed))
		end
		set(hill, low:Lerp(high, lift) * CFrame.new(off) * CFrame.Angles(0, t * 0.05, -off.X * 0.12))
	end)
	-- cut short: it is not left hanging in the sky
	c.cleanup(function()
		if hills[c.char] == hill then
			hill.stop()
		end
	end)

	local reach = c.move.range * (1 + c.reach)
	flash(c, place.Position + UP * 1.5, 8)
	shock(c, place.Position, reach * 0.96, 0.5)
	lumps(c, place, 12, 3, 8, 1.5, 7)
	flags(c, place, 9, 5.6, 1.7, 0.5)
	dust(c, place.Position, 14, 3, 9, 30)
	-- the hole it leaves, and clods that keep dropping out of its roots
	crack(c, place, 8.5, 1.3)
	for i = 1, many(c, 9) do
		later(c, 0.35 + i * 0.09, function()
			if hills[c.char] ~= hill or hill.falling then
				return
			end
			local at = hill.cf * CFrame.new(between(-3.5, 3.5), -4, between(-3, 3))
			local clod = chunk(between(0.6, 1.5), at, i)
			local down = (at.Position.Y - place.Position.Y) / c.speed
			TweenService:Create(
				clod,
				TweenInfo.new(0.05 * down, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
				{ CFrame = CFrame.new(at.X, place.Position.Y, at.Z) * CFrame.Angles(2, 1, 2) }
			):Play()
			Debris:AddItem(clod, 0.05 * down)
		end)
	end
	-- everybody can see where it is going to come down: its shadow lies there, and pebbles jump along the edge
	Fx.scorch(place.Position, reach * 1.5, UMBER, 1.5)
	for i = 1, 3 do
		later(c, i * 0.36, function()
			if hills[c.char] == hill then
				flags(c, place * CFrame.Angles(0, i * 0.5, 0), 8, reach * 0.92, 0.7, 0.1)
				dust(c, place.Position, 4, 1.4, reach * 1.2, 6, 0.5)
			end
		end)
	end
end

function terran.fall(c: Context)
	local hill = hills[c.char]
	if hill then
		-- he may have turned with it: it comes down where the blow will land
		hill.place = target(c)
		hill.falling = true
	end
end

function terran.mountain(c: Context)
	local hill = hills[c.char]
	local place = target(c)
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
	flash(c, at + UP * 2.5, 12)
	shock(c, at, reach * 0.6, 0.35)
	later(c, 0.08, function()
		shock(c, at, reach * 0.98, 0.6)
	end)
	crack(c, place, reach * 0.55, 1.7)
	for i = 1, many(c, 6) do
		later(c, 0.04 + (i % 3) * 0.03, function()
			local out = place * CFrame.Angles(0, i * 6.28 / many(c, 6) + 0.2, 0) * CFrame.new(0, 0, -reach * 0.66)
			crack(c, CFrame.new(ground(c, out.Position)) * out.Rotation, between(4, 6), 1.4)
		end)
	end
	-- the land folds up round it in rising rings
	for ring = 1, 3 do
		later(c, 0.03 + ring * 0.06, function()
			local r = reach * (0.28 + ring * 0.21)
			flags(c, place * CFrame.Angles(0, ring * 0.35, 0), 5 + ring * 3, r, 1.6 + ring * 0.4, 0.35)
		end)
	end
	lumps(c, place, 18, 4, 13, 2, 9)
	dust(c, at, 18, 3.6, 10, 44, 0.3)
	later(c, 0.12, function()
		dust(c, at, 14, 3, reach * 1.3, 16, 0.45)
	end)
	grit(c, place * CFrame.new(0, 1, 0) * CFrame.Angles(math.pi / 2, 0, 0), 46, 85, 65)
	-- sword and shield are in the floor with it
	for _, x in { 2.8, -2.1 } do
		dust(c, under(c, x, -5).Position, 4, 1.1, 1, 16)
	end
	-- and stone closes over him, the shield of the kit: pieces that snap to his sides and are gone, never above his belt
	for i = 1, many(c, 6) do
		local turn = c.cf.Rotation * CFrame.Angles(0, i * 6.28 / many(c, 6) + 0.5, 0) + c.floor
		local tall = between(1.8, 2.8)
		local p = Fx.mesh(
			"fx_boulder",
			turn * CFrame.new(0, tall * 0.4, -4.6),
			Vector3.new(0.9, tall * 0.62, 0.4),
			TONES[i % 3 + 1],
			SLATE
		)
		if p then
			p.Transparency = 0.15
			Fx.fade(p, 0.42, { CFrame = p.CFrame + turn.LookVector * -2.2, Size = p.Size * 0.8 }, 0.05)
		end
	end
end

---------------------------------------------------------------- the two blows of a jump

-- 1: from high on his right down across the front. Nothing but air under it, so the pieces fly on along the cut
function terran.air1(c: Context)
	local at = spot(c, 0.5, 0.4, -6.4)
	local way = CFrame.lookAt(at, spot(c, -3.2, -1.9, -6))
	flash(c, at, 3)
	grit(c, way, 12, 48, 20)
	chips(c, way, 4, 4.5, 0.5, 24)
	puffs(c, way, 4, { size = 1, speed = 26, spread = 16, life = 0.42, clear = 0.45 })
end

-- 2: the rim of the shield bites into the ground with all of him on it, and the floor breaks up round that place
function terran.air2(c: Context)
	local at = under(c, -1.4, -3.2)
	local reach = c.move.range * (1 + c.reach)
	flash(c, at.Position + UP * 0.9, 5.6)
	shock(c, c.floor, reach * 0.96, 0.4)
	-- the split runs on the way the rim stands, and a short one crosses it
	crack(c, at * CFrame.Angles(0, rad(-32), 0), Vector3.new(2, 1, 5), 0.9)
	crack(c, at * CFrame.Angles(0, rad(50), 0), Vector3.new(1.4, 1, 3.2), 0.8)
	flags(c, at, 7, 2.6, 1.3, 0.35)
	later(c, 0.06, function()
		flags(c, base(c) * CFrame.Angles(0, 0.4, 0), 10, reach * 0.62, 1.6, 0.25)
	end)
	lumps(c, at, 9, 1, 7, 0.85, 4.2)
	grit(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(65), 0, 0), 18, 50, 60)
	dust(c, at.Position, 9, 1.7, 2.2, 28)
	-- the leg behind him catches the rest of the weight
	dust(c, under(c, 1.2, 1.1).Position, 4, 1, 0.8, 14)
end

return terran
