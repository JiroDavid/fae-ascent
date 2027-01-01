--!strict
-- the effects of the terran kit: cut stone, dust and one warm edge. Data/Kits/terran.luau names them (fx = "hew") and
-- Casts.luau calls them, for your own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- stone breaks, it does not shine. Every blow lays a wide layered slash (SlashFx) on the way the drawn sword or shield
-- goes, read out of the block clip itself, in the race's colour (pale for wood and iron), and after it come uneven pieces,
-- a split in the floor and dust that rolls out low. Nothing outlasts the blow by more than 0.3 s, only the ground of an
-- ability that leaves a field behind it (a move with `linger`). Nothing can be touched or stood on.
--
-- frame numbers are game frames of art/combat/r6/races6/sword_shield_new.py
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clip = require(Shared.Rules.Clip)
local Imbue = require(Shared.Rules.Imbue)
local Body6 = require(Client:WaitForChild("Body6"))
local SlashFx = require(Client:WaitForChild("SlashFx"))

local terran = {}

-- the fx of the plain blows also have something to show with a wooden or iron sword, for Casts to ask
terran.plain = {
	hew = true,
	gate = true,
	delve = true,
	breach = true,
	grind = true,
	millstone = true,
	whirl = true,
	air1 = true,
	tumble = true,
	air2 = true,
}

-- the longest anything stays
local LAST = 0.3
-- from the hand to the point of the sword, and how wide a cut is: the outer half of the blade and a little more
local TIP, WIDE = 3.6, 2.6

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

---------------------------------------------------------------- the drawn sword and shield

local function look(c: Context, time: number?): SlashFx.Look
	local player = Players:GetPlayerFromCharacter(c.char)
	local race = (c.move :: any).race or (player and player:GetAttribute("Race")) or "terran"
	return {
		race = race,
		weight = SlashFx.weight("sword_shield", race),
		plain = Imbue.plain(c.char:GetAttribute("Make"), c.move),
		time = time,
	}
end

-- the sword ("RW") or the shield ("LW") on a frame of the clip, as seen on the frame `asked`, which is now. Without a
-- clip it is where the hand is
local function drawn(c: Context, which: string, frame: number, asked: number): CFrame
	local name = "terran_" .. (c.move.clip or "")
	if Body6.has(name) then
		local at = Body6.weapon(Body6.sample(name, frame / 60), which)
		if at then
			local travel = Body6.raw(name).travel
			local x, z = 0, 0
			if travel then
				local x0, z0 = Clip.travel(travel, asked / 60)
				local x1, z1 = Clip.travel(travel, frame / 60)
				x, z = x1 - x0, z1 - z0
			end
			return c.cf * CFrame.new(x, 0, z) * at
		end
	end
	return if which == "LW" then shield(c) else c.hand()
end

local function point(c: Context, frame: number, asked: number): Vector3
	return (drawn(c, "RW", frame, asked) * CFrame.new(0, 0, -TIP)).Position
end

local function face(c: Context, frame: number, asked: number): Vector3
	return drawn(c, "LW", frame, asked).Position
end

-- the top of the rim of the shield
local function edge(c: Context, frame: number, asked: number): Vector3
	local at = drawn(c, "LW", frame, asked)
	return at.Position + at.UpVector * 1.65
end

-- a place, looking the way something went from one place to another
local function onward(from: Vector3, to: Vector3): CFrame
	local way = to - from
	return if way.Magnitude > 1e-3 then CFrame.lookAlong(to, way) else CFrame.new(to)
end

-- a layered slash along the way the point of the sword, or the top of the shield, goes from frame a to frame b. It
-- shows when the clip gets to the middle of that way
local function sweep(c: Context, which: string, a: number, b: number, asked: number, width: number, time: number?)
	local places: { Vector3 }, out: { Vector3 } = {}, {}
	for k = 0, (b - a) * 2 do
		local at = drawn(c, which, a + k / 2, asked)
		local way = if which == "LW" then at.UpVector else at.LookVector
		local place = at.Position + way * (if which == "LW" then 1.65 else TIP)
		local last = places[#places]
		if not last or (place - last).Magnitude > 0.15 then
			table.insert(places, place)
			table.insert(out, way)
		end
	end
	local l = look(c, time or 0.24)
	l.wait = math.max(0, (a + b) / 2 - 3 - asked) / 60
	SlashFx.path(places, out, width, l)
end

local function cut(c: Context, a: number, b: number, asked: number, width: number?, time: number?)
	sweep(c, "RW", a, b, asked, width or WIDE, time)
end

local function board(c: Context, a: number, b: number, asked: number, width: number?, time: number?)
	sweep(c, "LW", a, b, asked, width or 2.8, time)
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
	local life = math.min(b.life or LAST, LAST)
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
		life = LAST,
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
	lamp.Color, lamp.Range, lamp.Brightness = SAND, math.min(4 + size, 9), 1.2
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
	e.Lifetime = NumberRange.new(0.18, LAST)
	e.Speed, e.SpreadAngle = NumberRange.new(speed * 0.4, speed), Vector2.new(spread, spread)
	e.EmissionDirection = Enum.NormalId.Front
	e.Acceleration, e.Drag = UP * -70, 1
	e.TimeScale = labSpeed()
	e.Rate = 0
	e.Parent = anchor
	e:Emit(many(c, count))
	Debris:AddItem(anchor, 0.35 / c.speed)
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

-- pieces out of a stroke: at looks the way they go
local function chips(c: Who, at: CFrame, count: number, far: number, size: number, spread: number)
	local n = many(c, count)
	local half = math.ceil(n / 2)
	Fx.fling(at, "chip", TONES[1], half, far, size * 1.2, math.min(spread, 80), LAST)
	Fx.fling(at, "chip", TONES[2], n - half, far * 0.75, size * 0.85, math.min(spread, 80), 0.26)
end

-- lumps thrown out of the ground all round a point
local function lumps(c: Who, floor: CFrame, count: number, from: number, out: number, size: number, high: number)
	local n = many(c, count)
	for i = 1, n do
		local turn = floor * CFrame.Angles(0, (i + between(-0.4, 0.4)) * 6.28 / n, 0)
		local rise = math.atan2(high * 2, math.max(out, 1))
		Fx.fling(
			turn * CFrame.new(0, 0.3, -from) * CFrame.Angles(rise, 0, 0),
			"chip",
			TONES[i % #TONES + 1],
			2,
			math.max(out, high),
			size * 1.3,
			18,
			LAST
		)
	end
end

-- a part that comes out of the ground, stands, and goes back in. up is where it ends, down how far below it starts
local function rise(c: Context, p: BasePart, up: CFrame, down: number, wait: number, stay: number, sink: number?)
	p.CFrame = up * CFrame.new(0, -down, 0)
	stay = math.min(stay, 0.12)
	TweenService:Create(
		p,
		TweenInfo.new(0.11 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, wait / c.speed),
		{ CFrame = up }
	):Play()
	local gone = math.min(sink or 0.15, 0.18)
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
	-- only an ability that leaves a field behind it may leave its splits on the floor
	if not c.move.linger then
		SlashFx.crack(at.Position, math.max(scale.X, scale.Z) * 1.3, look(c))
		return
	end
	stay = math.min(stay, 1)
	Fx.scorch(at.Position, (scale.X + scale.Z) * 0.8, UMBER, stay)
	local turned = if type(wide) == "number" then at * CFrame.Angles(0, between(0, 6.28), 0) else at
	Fx.crackMark(turned, scale.Z, scale.X, UMBER, stay / c.speed)
	Fx.crackMark(turned * CFrame.new(0, 0.04, 0), scale.Z * 0.6, scale.X * 0.6, EDGE, 0.05)
end

-- the push of a blow running out over the floor to where it still hits: a thin brushed line with dust behind it
local function shock(c: Context, at: Vector3, size: number, time: number)
	Fx.wave(at, size, UMBER, STONE, SAND, math.min(time, LAST))
	dust(c, at, math.ceil(5 + size * 0.5), 1 + size * 0.07, size * 0.5, 10 + size * 2.4, 0.45)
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
	puffs(who, out, if heavy then 5 else 3, { size = 1.1 * size, speed = 15, spread = 55, life = 0.25, clear = 0.4 })
end

---------------------------------------------------------------- the combo

local TREADS: { [string]: string } = { m1_1 = "Left", m1_3 = "Left", m1_4 = "Left", x = "Right" }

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

-- 1: out wide, over and down across the front; three frames later the point is in the floor
function terran.hew(c: Context)
	cut(c, 10, 17, 13, WIDE + 0.2)
	local at = point(c, 14, 13)
	local down = onward(point(c, 12, 13), at)
	flash(c, at, 3.2)
	grit(c, down, 12, 44, 22)
	chips(c, down * CFrame.Angles(rad(35), 0, 0), 3, 4, 0.5, 26)
	later(c, 3 / 60, function()
		local floor = c.cf.Rotation + ground(c, point(c, 16, 13))
		crack(c, floor, 1.6, 0.3)
		dust(c, floor.Position, 5, 1, 0.8, 15)
		chips(c, floor * CFrame.Angles(rad(58), 0, 0), 4, 3.2, 0.5, 34)
	end)
end

-- 2: the shield, left behind him by the hew, is swung round at the height of a head and stops like a door. The sword
-- goes back the other way for the next blow
function terran.gate(c: Context)
	board(c, 7, 15, 13, 3)
	cut(c, 7, 13, 13, WIDE * 0.7, 0.2)
	local at = face(c, 13, 13)
	flash(c, at, 5)
	local away = onward(face(c, 11, 13), at)
	chips(c, away, 7, 6, 0.75, 26)
	grit(c, away, 14, 50, 24)
	puffs(c, away, 6, { size = 1.4, speed = 30, spread = 20 })
	dust(c, ground(c, at), 4, 0.9, 1, 14)
end

-- 3: the shield goes up like a roof and everything goes through the point under it: splinters of stone fly on along the line, as far as it hits
function terran.delve(c: Context)
	local far = 1 + c.reach
	cut(c, 12, 18, 16, WIDE - 0.4)
	local hand = drawn(c, "RW", 17, 16)
	-- the thrust itself is hidden behind the body, the rings round it are not
	SlashFx.thrust(hand, 9 * far, look(c, 0.24))
	local line = hand * CFrame.new(0, 0, -TIP)
	flash(c, line.Position, 3.2)
	Fx.fling(line, "splinter", TONES[1], many(c, 5), 3 * far, 1.5, 24, 0.28)
	grit(c, line, 18, 66 * far, 9)
	puffs(c, line, 5, { size = 1, speed = 38 * far, spread = 9 })
	-- what it pushes aside opens round the point
	puffs(c, line * CFrame.new(0, 0, -0.6), 6, { size = 0.9, speed = 15, spread = 88, clear = 0.45 })
	local floor = c.cf.Rotation + ground(c, line.Position)
	crack(c, floor, Vector3.new(0.9, 1, 3.2 * far), 0.3)
	dust(c, floor.Position, 4, 0.9, 1.4, 12)
end

-- 4: a cross from below. The sword is ripped up from his left to his right, then the rim of the shield the other way
function terran.breach(c: Context)
	if c.index <= 1 then
		-- ripped up off the floor behind him to the sky
		cut(c, 9, 16, 13, WIDE + 0.2)
		local at = point(c, 13, 13)
		local way = onward(point(c, 11, 13), at)
		flash(c, at, 2.8)
		grit(c, way, 14, 48, 20)
		chips(c, way, 4, 4.5, 0.5, 26)
		dust(c, ground(c, point(c, 8, 13)), 4, 0.9, 0.8, 12)
		return
	end
	-- the shield lies on its side, so it is the top of its rim that tears the guard open
	board(c, 19, 27, 23, 3.2, 0.28)
	local at = edge(c, 23, 23)
	local way = onward(edge(c, 21, 23), at)
	flash(c, at, 4.6)
	chips(c, way, 9, 7, 0.75, 34)
	grit(c, way, 16, 56, 26)
	puffs(c, way, 7, { size = 1.4, speed = 36, spread = 16 })
	local stand = foot(c, "Left")
	crack(c, stand, 1.4, 0.3)
	dust(c, stand.Position, 5, 1, 1, 16)
end

-- 5: the leap and the turn in the air, dust is dragged round under the sword
function terran.grind(c: Context)
	local live = true
	c.cleanup(function()
		live = false
	end)
	-- the wheel in the air, drawn in two halves as the sword gets there
	cut(c, 12, 18, 12, WIDE, 0.22)
	cut(c, 17, 23, 12, WIDE, 0.22)
	for i = 0, 3 do
		later(c, i * 3 / 60, function()
			if not live then
				return
			end
			local tip = c.tip()
			dust(c, ground(c, tip), 2, 0.9, 0.8, 11, 0.45)
			grit(c, CFrame.new(tip) * c.cf.Rotation * CFrame.Angles(rad(20), rad(i * 90), 0), 4, 26, 30)
		end)
	end
end

-- and ends low: the shield comes down in front of him with all of him behind it, the sword still going round
function terran.millstone(c: Context)
	local far = 1 + c.reach
	cut(c, 21, 28, 25, WIDE + 0.6, 0.28)
	board(c, 20, 26, 25)
	local at = c.cf.Rotation + ground(c, face(c, 26, 25))
	flash(c, at.Position + UP * 0.8, 5.4)
	Fx.flare(face(c, 26, 25) + UP * 1.6, SlashFx.colours(look(c).race, look(c).plain).body, 2, 0.12)
	shock(c, c.floor, 11.4 * far, 0.3)
	crack(c, at, 4.6 * far, 0.3)
	flags(c, at, 9, 3.2 * far, 1.5, 0.1)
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
	local front = face(c, 20, 20)
	flash(c, front, 7)
	SlashFx.ring(CFrame.lookAlong(front + c.cf.LookVector * 0.6, c.cf.LookVector), 4.5, look(c))
	for side = -1, 1, 2 do
		local wing = CFrame.lookAt(spot(c, -0.2 + side * 1.2, -0.6, -6.2), spot(c, side * 7, 1.4, -9.4))
		SlashFx.speedLines(wing.Position, c.cf.LookVector, look(c))
		chips(c, wing, 6, 7, 0.9, 26)
		puffs(c, wing, 6, { size = 1.7, speed = 38, spread = 18 })
		grit(c, wing, 10, 58, 22)
	end
	shock(c, under(c, -0.2, -5.6).Position, 5 * far, 0.3)
	-- the ground itself breaks: a split down the lane, stone teeth coming up on both sides of it, rubble over all of it
	crack(c, under(c, -0.2, -9 * far), 7 * far, 0.3)
	for i = 1, many(c, 4) do
		later(c, 0.02 + i * 0.025, function()
			local z = -5 - i * 2.2 * far
			for side = -1, 1, 2 do
				local at = under(c, side * (1.4 + i * 0.7), z) * CFrame.Angles(0, rad(side * 20), rad(-side * 22))
				menhir(c, at, 1.3 + i * 0.2, 1.6 + i * 0.45, 0, 0.1, i + side + 2)
			end
			local up = under(c, between(-1, 1), z) * CFrame.new(0, 0.3, 0) * CFrame.Angles(rad(75), 0, 0)
			chips(c, up, 7, 6, 0.9, 40)
		end)
	end
end

-- and up: the ground before the shield is lifted with it
function terran.heave(c: Context)
	board(c, 27, 34, 28)
	cut(c, 36, 45, 28)
	for i = -1, 1 do
		local at = under(c, i * 1.8, -6.6 + math.abs(i) * 0.7) * CFrame.Angles(rad(14), 0, 0)
		menhir(c, at, 1.5, 2.6 - math.abs(i) * 0.9 + between(-0.3, 0.3), math.abs(i) * 0.03, 0.1, i + 2)
	end
	local lift = CFrame.lookAt(spot(c, 0, 0.6, -5.6), spot(c, 0, 5, -7.6))
	chips(c, lift, 6, 5, 0.6, 28)
	puffs(c, lift, 4, { size = 1.2, speed = 24, spread = 20, life = 0.5 })
end

---------------------------------------------------------------- E, Mountain's Oath

-- the sword knocks on the face of the shield
function terran.clang(c: Context)
	cut(c, 8, 14, 13, WIDE - 0.6, 0.2)
	local at = face(c, 13, 13) + c.cf.LookVector * 0.4
	flash(c, at, 2.4)
	grit(c, onward(point(c, 10, 13), at), 18, 36, 48)
	puffs(c, onward(point(c, 10, 13), at), 3, { size = 0.6, speed = 12, spread = 70, life = 0.25 })
end

-- stones leave the ground round him and hang there for as long as the shield is up
function terran.vow(c: Context)
	-- the sword whirled once over his head
	cut(c, 18, 26, 24, WIDE - 0.4, 0.24)
	cut(c, 25, 33, 24, WIDE - 0.4, 0.24)
	local floor = base(c)
	local n = many(c, 8)
	for i = 1, n do
		local a = floor * CFrame.Angles(0, (i + between(0.2, 0.8)) * 6.28 / n, 0) * CFrame.new(0, 0, -between(3.4, 5.8))
		local p = chunk(between(0.7, 1.6), a * CFrame.new(0, -0.5, 0) * CFrame.Angles(0, between(0, 6), 0), i)
		local high = p.CFrame + UP * between(1.4, 3.8)
		TweenService:Create(
			p,
			TweenInfo.new(0.17 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ CFrame = high * CFrame.Angles(between(-0.8, 0.8), between(-1, 1), 0) }
		):Play()
		dust(c, a.Position, 1, 0.7, 0.4, 5, 0.45)
		later(c, 0.175, function()
			if p.Parent then
				-- and they drop with it
				Fx.fade(p, 0.12, { CFrame = high - UP * 4 })
			end
		end)
		Debris:AddItem(p, 0.32 / c.speed)
	end
	Fx.flare(c.tip(), EDGE, 2.2, 0.2)
end

-- the shield goes into the ground on its rim, and a half circle of standing stones answers where the oath ends
function terran.oath(c: Context)
	local floor = base(c)
	local reach = c.move.range * (1 + c.reach)
	board(c, 34, 42, 40, 3)
	local front = c.cf.Rotation + ground(c, face(c, 40, 40))
	flash(c, front.Position + UP * 1.4, 4.6)
	shock(c, c.floor, reach * 0.96, 0.45)
	crack(c, front, 3.6, 0.3)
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
		menhir(c, turn.Rotation + at, between(1.8, 2.7), tall, wait, 0.12, i)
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
			Fx.fade(p, 0.26, { CFrame = p.CFrame * CFrame.Angles(1, 1, 0) + UP * between(1.2, 2.8) }, 0.02)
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
	cut(c, 33, 40, 38, WIDE + 0.4, 0.26)
	board(c, 34, 40, 38)
	flash(c, at.Position + UP * 0.8, 4.8)
	flash(c, point(c, 38, 38), 3)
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
	cut(c, 22, 31, 25, WIDE, 0.26)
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
			Fx.scorch(along.Position, 1.9, UMBER, LAST)
			Fx.crackMark(along, gone.Magnitude * 1.2 + 0.8, 1.6, UMBER, 0.02)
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
	-- the rim torn out up to the sky
	board(c, 30, 38, 36, 3.2, 0.28)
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
			menhir(c, stands, step * between(1, 1.25), tall, wait, 0.12, i + side)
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

-- once round as he rips it up
function terran.wrench(c: Context)
	cut(c, 66, 72, 66, WIDE, 0.22)
	cut(c, 71, 78, 66, WIDE + 0.4, 0.26)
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
	cut(c, 141, 150, 140, WIDE, 0.26)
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
		for _, child in model:GetChildren() do
			if child:IsA("BasePart") then
				local settled = child.CFrame - UP * 0.6
				local lean = settled * CFrame.Angles(between(-0.12, 0.12), 0, between(-0.12, 0.12))
				TweenService:Create(child, TweenInfo.new(0.05 / c.speed), { CFrame = lean }):Play()
				later(c, 0.06, function()
					if child.Parent then
						TweenService:Create(
							child,
							TweenInfo.new(0.24 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
							{ CFrame = lean - UP * 11 }
						):Play()
					end
				end)
			end
		end
		Debris:AddItem(model, 0.32 / c.speed)
	end
	local at = place.Position
	cut(c, 151, 158, 156, WIDE + 0.8, 0.3)
	board(c, 150, 158, 156, 3.4, 0.3)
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
		local root = turn * CFrame.new(0, 0.2, -4.6) * CFrame.Angles(rad(70), math.pi, 0)
		Fx.fling(root, "chip", TONES[i % 3 + 1], 3, 2.5, 1, 20, 0.42)
	end
end

---------------------------------------------------------------- the two blows of a jump

-- 1: once round like a flung stone. The event a few frames before the hit draws the first half of the turn
function terran.whirl(c: Context)
	cut(c, 9, 14, 12, WIDE, 0.2)
end

function terran.air1(c: Context)
	cut(c, 13, 19, 16, WIDE + 0.3, 0.26)
	local at = point(c, 16, 16)
	local way = onward(point(c, 15, 16), at)
	flash(c, at, 3)
	grit(c, way, 12, 48, 20)
	chips(c, way, 4, 4.5, 0.5, 24)
	puffs(c, way, 4, { size = 1, speed = 26, spread = 16, clear = 0.45 })
end

-- 2: head over heels with the sword leading the wheel
function terran.tumble(c: Context)
	cut(c, 20, 27, 20, WIDE, 0.22)
end

-- and down behind the shield, the sword slammed beside it
function terran.air2(c: Context)
	cut(c, 27, 33, 30, WIDE + 0.6, 0.28)
	board(c, 26, 32, 30)
	local at = c.cf.Rotation + ground(c, point(c, 31, 30))
	local reach = c.move.range * (1 + c.reach)
	flash(c, at.Position + UP * 0.9, 5.6)
	shock(c, c.floor, reach * 0.96, 0.3)
	crack(c, at, 4, 0.3)
	flags(c, at, 7, 2.6, 1.3, 0.1)
	later(c, 0.06, function()
		flags(c, base(c) * CFrame.Angles(0, 0.4, 0), 10, reach * 0.62, 1.6, 0.1)
	end)
	lumps(c, at, 9, 1, 7, 0.85, 4.2)
	grit(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(65), 0, 0), 18, 50, 60)
	dust(c, at.Position, 9, 1.7, 2.2, 28)
	-- the leg behind him catches the rest of the weight
	dust(c, under(c, 1.2, 1.1).Position, 4, 1, 0.8, 14)
end

return terran
