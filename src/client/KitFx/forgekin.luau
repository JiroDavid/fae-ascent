--!strict
-- the effects of the forgekin kit: polished steel, grinding sparks and machines. Data/Kits/forgekin.luau names them
-- (fx = "anvil") and Casts.luau calls them, for your own moves and for everybody else's. How to write one:
-- docs/combat/AUTHORING.md
--
-- steel is a real metal and does not glow, only sparks and thin edges do. Every blow leaves its mark where the head of
-- the hammer lies on that frame: in the abilities it is read out of the clip of the block body, the numbers beside it
-- come from art/combat/races/forgekin.py and are for the old one
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local BladeTrail = require(Client:WaitForChild("BladeTrail"))
local Body6 = require(Client:WaitForChild("Body6"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local forgekin = {}

local rgb = Color3.fromRGB
local SILVER, STEEL, IRON = rgb(226, 234, 244), rgb(168, 180, 198), rgb(74, 82, 96)
local SPARK, HOT, WHITE = rgb(255, 200, 96), rgb(255, 128, 36), rgb(255, 246, 224)
-- the two poles of the magnet
local NORTH, SOUTH = rgb(255, 82, 60), rgb(96, 190, 255)
local SHOWER = ColorSequence.new({
	ColorSequenceKeypoint.new(0, WHITE),
	ColorSequenceKeypoint.new(0.3, SPARK),
	ColorSequenceKeypoint.new(1, HOT),
})
local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local METAL, NEON, SLATE = Enum.Material.Metal, Enum.Material.Neon, Enum.Material.Slate
local UP = Vector3.yAxis
local rad = math.rad

local function between(a: number, b: number): number
	return a + (b - a) * math.random()
end

local function later(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- full for your own move, about half for everybody else's
local function many(c: Context, n: number): number
	return if c.mine then n else math.ceil(n * 0.5)
end

-- runs every frame with the seconds passed, until they are over or the function it gives back is called
local function follow(c: Context, seconds: number, run: (number) -> (), done: (() -> ())?): () -> ()
	local passed = 0
	local link: RBXScriptConnection
	local function stop()
		if link.Connected then
			link:Disconnect()
			if done then
				done()
			end
		end
	end
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * c.speed
		if passed >= seconds or not c.root.Parent then
			stop()
			return
		end
		run(passed)
	end)
	return stop
end

-- the ground below a point, seen from where he stands
local function ground(c: Context, x: number, z: number): CFrame
	local at = c.cf:PointToWorldSpace(Vector3.new(x, 0, z))
	local hit = workspace:Raycast(Vector3.new(at.X, c.floor.Y + 6, at.Z), UP * -14, Fx.groundOnly(c.char))
	return c.cf.Rotation + (if hit then hit.Position else Vector3.new(at.X, c.floor.Y, at.Z))
end

type Look = { colour: Color3, clear: number?, material: Enum.Material?, wait: number? }

-- a mesh that opens at once and only then lets go
local function shape(
	c: Context,
	name: string,
	from: CFrame,
	small: Vector3 | number,
	to: CFrame,
	big: Vector3 | number,
	time: number,
	look: Look
): BasePart?
	local p = Fx.mesh(name, from, small, look.colour, look.material or NEON)
	if not p then
		return nil
	end
	p.Transparency = look.clear or 0
	local real, wait = time / c.speed, (look.wait or 0) / c.speed
	local cf, size = Fx.fit(name, to, big)
	local open = TweenInfo.new(real, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	local let = TweenInfo.new(real * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, wait + real * 0.4)
	TweenService:Create(p, open, { CFrame = cf, Size = size }):Play()
	TweenService:Create(p, let, { Transparency = 1 }):Play()
	Debris:AddItem(p, real + wait + 0.05)
	return p
end

type Burst = {
	texture: string?,
	colour: ColorSequence?,
	size: NumberSequence,
	life: number,
	speed: number,
	spread: number,
	pull: number?,
	drag: number?,
	glow: number?,
	clear: number?,
	stretched: number?,
	area: Vector3?,
	rate: number?,
}

-- an emitter in a hidden block; it throws along the look of the block
local function source(c: Context, at: CFrame, b: Burst): (Part, ParticleEmitter)
	local anchor = Fx.neon(b.area or Vector3.one * 0.2, at, SPARK)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = b.texture or Fx.TEX.spark
	e.Color = b.colour or SHOWER
	e.Size = b.size
	e.LightEmission, e.LightInfluence = b.glow or 0.9, if b.glow == 0 then 0.6 else 0
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, b.clear or 0),
		NumberSequenceKeypoint.new(0.6, (b.clear or 0) + 0.15),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(b.life * 0.45, b.life)
	e.Speed = NumberRange.new(b.speed * 0.35, b.speed)
	e.SpreadAngle = Vector2.new(b.spread, b.spread)
	e.Acceleration, e.Drag = UP * (b.pull or 0), b.drag or 0
	e.EmissionDirection = Enum.NormalId.Front
	if b.stretched then
		e.Orientation = Enum.ParticleOrientation.VelocityParallel
		e.Squash = NumberSequence.new(b.stretched)
	else
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-70, 70)
	end
	e.TimeScale = math.min(c.speed, 1)
	e.Rate = b.rate or 0
	e.Parent = anchor
	return anchor, e
end

local function burst(c: Context, at: CFrame, count: number, b: Burst)
	local anchor, e = source(c, at, b)
	e:Emit(many(c, count))
	Debris:AddItem(anchor, b.life / math.min(c.speed, 1) + 0.1)
end

-- what a grinder throws: thin lines that fly fast, fall and go out
local function grind(c: Context, at: CFrame, count: number, speed: number, spread: number, size: number?)
	burst(c, at, count, {
		size = NumberSequence.new((size or 1) * 0.6, 0.05),
		life = 0.65,
		speed = speed,
		spread = spread,
		pull = -75,
		drag = 1.2,
		stretched = 2,
	})
end

-- a white puff that is gone before it can hide anything
local function steam(c: Context, at: CFrame, count: number, speed: number, size: number, spread: number?)
	burst(c, at, count, {
		texture = SMOKE,
		colour = ColorSequence.new(rgb(236, 240, 246), rgb(190, 198, 210)),
		size = NumberSequence.new(size * 0.35, size),
		life = 0.6,
		speed = speed,
		spread = spread or 14,
		drag = 4,
		pull = 5,
		glow = 0.15,
		clear = 0.55,
	})
end

local function dust(c: Context, at: CFrame, count: number, size: number, width: number)
	burst(c, at * CFrame.new(0, 0.3, 0) * CFrame.Angles(rad(90), 0, 0), count, {
		texture = SMOKE,
		colour = ColorSequence.new(rgb(150, 146, 140), rgb(110, 108, 106)),
		size = NumberSequence.new(size * 0.4, size),
		life = 0.8,
		speed = 9,
		spread = 80,
		drag = 3,
		glow = 0,
		clear = 0.6,
		area = Vector3.new(width, width, 0.2),
	})
end

-- one short warm light, small enough to stay where the blow was
local function light(c: Context, at: Vector3, colour: Color3, range: number, time: number)
	if not c.mine then
		return
	end
	local anchor = Fx.neon(Vector3.one * 0.2, CFrame.new(at), colour)
	anchor.Transparency = 1
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Brightness = colour, math.min(range, 14), 2
	lamp.Parent = anchor
	TweenService:Create(lamp, TweenInfo.new(time / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time / c.speed)
end

-- the ring of an anvil: a thin bright line that runs out over the floor, a steel one behind it
local function ring(c: Context, at: CFrame, size: number, time: number, colour: Color3?)
	local flat = at * CFrame.new(0, 0.15, 0)
	Fx.wave(flat.Position, size * 0.95, colour and IRON or HOT, colour or SPARK, WHITE, time)
	shape(
		c,
		"fx2_shockring",
		flat,
		Vector3.new(size * 0.15, 1.4, size * 0.15),
		flat,
		Vector3.new(size * 0.72, 0.2, size * 0.72),
		time * 1.2,
		{ colour = IRON, clear = 0.5, material = METAL }
	)
end

local function crack(c: Context, at: CFrame, long: number, wide: number, stay: number)
	local flat = at * CFrame.new(0, 0.07, 0)
	shape(c, "fx_crack", flat, Vector3.new(wide * 0.5, 1, long * 0.3), flat, Vector3.new(wide, 1, long), 0.4, {
		colour = rgb(44, 46, 52),
		material = SLATE,
		wait = stay,
	})
	local over = flat * CFrame.new(0, 0.05, 0)
	shape(
		c,
		"fx_crack",
		over,
		Vector3.new(wide * 0.3, 1, long * 0.2),
		over,
		Vector3.new(wide * 0.5, 1, long * 0.85),
		0.35,
		{
			colour = HOT,
			clear = if long > 5 then 0.85 else 0.25,
			wait = stay * 0.25,
		}
	)
end

-- something heavy thrown up in a curve that tumbles down again: gears, stones, spent shells
local function toss(
	c: Context,
	name: string,
	from: CFrame,
	way: Vector3,
	high: number,
	size: Vector3 | number,
	colour: Color3,
	time: number
)
	local p = Fx.mesh(name, from, size, colour, if colour == IRON and name == "fx_boulder" then SLATE else METAL)
	if not p then
		return
	end
	local spin = Vector3.new(between(-1, 1), between(-1, 1), between(-1, 1)).Unit
	local turn = between(7, 13)
	Debris:AddItem(p, time / c.speed + 0.3)
	follow(c, time, function(t)
		local u = t / time
		p:PivotTo(
			(from.Rotation + from.Position + way * u + UP * (4 * high * u * (1 - u)))
				* CFrame.fromAxisAngle(spin, t * turn)
		)
		p.Transparency = math.max(0, (u - 0.8) * 5)
	end, function()
		p:Destroy()
	end)
end

local function gears(c: Context, at: CFrame, count: number, far: number, high: number, size: number)
	local n = many(c, count)
	for i = 1, n do
		local way = (at * CFrame.Angles(0, rad(i * 360 / n + between(-25, 25)), 0)).LookVector
		toss(
			c,
			"fx_gear",
			at * CFrame.new(0, 0.5, 0),
			way * far * between(0.6, 1),
			high * between(0.6, 1),
			size * between(0.6, 1),
			if i % 3 == 0 then SPARK else STEEL,
			between(0.5, 0.75)
		)
	end
end

local function stones(c: Context, at: CFrame, count: number, far: number, high: number, size: number)
	local n = many(c, count)
	for i = 1, n do
		local way = (at * CFrame.Angles(0, rad(i * 360 / n + between(-20, 20)), 0)).LookVector
		toss(
			c,
			"fx_boulder",
			at + way * 1.5,
			way * far * between(0.5, 1),
			high * between(0.5, 1),
			size * between(0.5, 1),
			IRON,
			between(0.6, 0.85)
		)
	end
end

local function ownSwing(c: Context): boolean
	return c.char:GetAttribute("Body6") ~= nil and c.move.clip ~= nil and string.sub(c.move.clip, 1, 2) == "m1"
end

-- the floor where the blow is meant to land, or under the head when the block body swings
local function landing(c: Context, x: number, z: number): CFrame
	if ownSwing(c) then
		local at = c.cf:PointToObjectSpace(c.tip())
		return ground(c, at.X, at.Z)
	end
	return ground(c, x, z)
end

-- the head as it goes through somebody: -Z is the way it travels
local function passing(c: Context): CFrame
	local tip = c.tip()
	return CFrame.lookAlong(tip, BladeTrail.way(c.char) or c.cf.LookVector)
end

-- the way of the head through the air: a broad steel band with a hot edge. cf: -Z is where the head is on contact,
-- X is the way it is going
local function sweep(c: Context, cf: CFrame, radius: number, width: number, time: number, edge: Color3?)
	-- the block body swings its own way, and its ribbon is drawn from the real hammer
	if c.char:GetAttribute("Body6") then
		return
	end
	Fx.slash(cf, {
		radius = radius * (1 + c.reach),
		width = width,
		from = -95,
		to = 40,
		deep = IRON,
		body = SILVER,
		edge = edge or SPARK,
		time = time,
		glow = 0.6,
	})
end

-- a plane for sweep out of where the head points on contact and which way it travels, both seen from him
local function along(c: Context, at: Vector3, aim: Vector3, way: Vector3): CFrame
	local a = c.cf:VectorToWorldSpace(aim).Unit
	local w = c.cf:VectorToWorldSpace(way)
	w = (w - a * w:Dot(a)).Unit
	return CFrame.fromMatrix(c.cf:PointToWorldSpace(at), w, w:Cross(a), -a)
end

-- the hammer on the floor: a flat star, the ring, sparks that fly low to all sides and high in the middle
local function clang(c: Context, at: CFrame, size: number)
	local flat = at * CFrame.new(0, 0.25, 0) * CFrame.Angles(0, between(0, 6), 0)
	shape(c, "fx2_starburst", flat, Vector3.new(size * 0.3, 0.8, size * 0.3), flat, Vector3.new(size, 0.3, size), 0.2, {
		colour = WHITE,
		clear = 0.3,
	})
	grind(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(28), 0, 0), math.floor(size * 7), 26 + size * 7, 75)
	light(c, at.Position + UP, SPARK, 6 + size * 2, 0.25)
end

---------------------------------------------------------------- the body it hits

-- two dents in the air and a spray of sparks away from him: a hammer on armour
function forgekin.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAt(at, at + flat) else CFrame.new(at)
	local near = way * CFrame.new(0, 0.3, 1.2)
	local size = if heavy then 1.5 else 1
	local face = near * CFrame.Angles(rad(90), 0, 0)
	for i, layer in { { SILVER, 2.1, 0.24 }, { SPARK, 1.3, 0.16 } } :: { { any } } do
		local p = Fx.mesh("fx2_starburst", face * CFrame.Angles(0, i * 0.6, 0), 0.4 * size, layer[1])
		if p then
			p.Transparency = 0.1
			local big = layer[2] * size
			Fx.morph(
				p,
				"fx2_starburst",
				face * CFrame.Angles(0, i * 0.6 + 0.3, 0),
				Vector3.new(big, 0.4, big),
				layer[3]
			)
		end
	end
	local anchor = Fx.neon(Vector3.one * 0.2, near * CFrame.Angles(rad(20), 0, 0), SPARK)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = Fx.TEX.spark, SHOWER
	e.Size = NumberSequence.new(0.6 * size, 0.05)
	e.LightEmission, e.LightInfluence = 0.9, 0
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Squash = NumberSequence.new(2)
	e.Lifetime, e.Speed = NumberRange.new(0.25, 0.55), NumberRange.new(12, 40 * size)
	e.SpreadAngle, e.EmissionDirection = Vector2.new(42, 42), Enum.NormalId.Front
	e.Acceleration, e.Rate = UP * -70, 0
	e.Parent = anchor
	e:Emit(if heavy then 22 else 12)
	Debris:AddItem(anchor, 0.8)
end

---------------------------------------------------------------- the combo

-- 1: straight down on the floor in front, on the right
function forgekin.anvil(c: Context)
	local at = landing(c, 4, -4)
	sweep(
		c,
		along(c, Vector3.new(1.5, 0.2, -1.2), Vector3.new(0.45, -0.45, -0.77), Vector3.new(0.1, -0.85, 0.45)),
		6.4,
		2.6,
		0.28
	)
	clang(c, at, 3.2)
	ring(c, at, 6 * (1 + c.reach), 0.4)
	crack(c, at * CFrame.Angles(0, rad(-25), 0), 3.4, 2.6, 0.5)
	dust(c, at, 5, 3, 2)
	if ownSwing(c) then
		stones(c, at, 5, 5, 3.5, 0.8)
	end
end

-- 2: flat, from left to right, at the height of the chest
function forgekin.ricochet(c: Context)
	local cf = along(c, Vector3.new(0.2, 0.4, -0.8), Vector3.new(-0.1, 0.08, -1), Vector3.new(1, -0.1, -0.1))
	sweep(c, cf, 7.4, 3, 0.3)
	if ownSwing(c) then
		grind(c, passing(c), 30, 58, 18, 1.2)
		dust(c, landing(c, 0, -5), 5, 2.6, 2)
		return
	end
	grind(c, c.cf * CFrame.new(-1.6, 0.9, -6) * CFrame.Angles(rad(8), rad(-55), 0), 22, 52, 14)
	local n = many(c, 3)
	for i = 1, n do
		later(c, i * 0.025, function()
			local from = c.cf * CFrame.new(1.5 + i, 0.4, -6)
			local way = c.cf:VectorToWorldSpace(Vector3.new(4 + i * 1.5, -2.5, 1.5 - i))
			toss(c, "fx_gear", from, way, 1.6, 0.7, if i == 2 then SPARK else STEEL, 0.45)
		end)
	end
end

-- the head is dragged over the floor before it comes up
function forgekin.scrape(c: Context)
	local anchor, e = source(c, CFrame.new(c.tip()), {
		size = NumberSequence.new(0.5, 0.05),
		life = 0.4,
		speed = 26,
		spread = 24,
		pull = -50,
		stretched = 2,
		rate = many(c, 90),
	})
	follow(c, 0.1, function()
		anchor.CFrame =
			CFrame.lookAt(c.tip() - UP * 0.4, c.tip() - UP * 0.4 + c.cf.RightVector + UP * 0.6 + c.cf.LookVector * 0.6)
	end, function()
		e.Enabled = false
		Debris:AddItem(anchor, 0.5 / math.min(c.speed, 1))
	end)
end

-- 3: up through the front, and the bellows blow after it
function forgekin.bellows(c: Context)
	local cf = along(c, Vector3.new(0.8, -0.2, -0.9), Vector3.new(0.45, 0.05, -0.9), Vector3.new(-0.5, 0.85, -0.2))
	sweep(c, cf, 6.8, 2.8, 0.32)
	if ownSwing(c) then
		local head = passing(c)
		grind(c, head, 30, 62, 16, 1.2)
		for i = 0, 2 do
			later(c, i * 0.03, function()
				steam(c, passing(c), 3, 30 - i * 5, 2.2)
			end)
		end
		return
	end
	local at = ground(c, 1.8, -5.5)
	for i = 0, 2 do
		later(c, i * 0.04, function()
			steam(c, at * CFrame.new(i * 0.5 - 0.5, 0.3, 0) * CFrame.Angles(rad(82), 0, 0), 4, 34 - i * 5, 2.4)
		end)
	end
	grind(c, at * CFrame.new(0, 1.2, 0) * CFrame.Angles(rad(70), rad(15), 0), 20, 58, 16)
	ring(c, at, 3.6, 0.3)
end

-- 4: two raps, the second one means it
function forgekin.tang(c: Context)
	local second = c.index >= 2
	if ownSwing(c) then
		local head = passing(c)
		local size = if second then 1.5 else 1
		grind(c, head, if second then 34 else 20, 62, 20, size)
		Fx.halo(head * CFrame.Angles(rad(90), 0, 0), 1.5 * size, 0.4, SPARK, 0.24, 0.35)
		light(c, head.Position, SPARK, 8 * size, 0.2)
		ring(c, ground(c, 0, 0), if second then 7 else 4.5, 0.4, SILVER)
		return
	end
	local at = if second then ground(c, 5, -2.8) else ground(c, -3.2, -4.8)
	local size = if second then 3.4 else 2
	local lean = if second then 0.8 else -0.6
	sweep(
		c,
		along(c, Vector3.new(lean * 2, 0.3, -1.2), Vector3.new(lean, -0.45, -0.6), Vector3.new(0, -0.85, 0.4)),
		if second then 6.2 else 5.4,
		if second then 2.6 else 1.6,
		0.24
	)
	clang(c, at, size)
	-- the note of the anvil: rings that stand over each other
	for i = 0, if second then 2 else 1 do
		later(c, i * 0.05, function()
			ring(c, at * CFrame.new(0, i * 0.7, 0), size * (1.9 - i * 0.45), 0.34, if i == 0 then SPARK else SILVER)
		end)
	end
	if second then
		crack(c, at * CFrame.Angles(0, rad(-20), 0), 3.2, 2.4, 0.5)
	end
end

-- before 5: the spent shell flies out and the head blows off steam
function forgekin.rack(c: Context)
	local hand = c.hand()
	local from = CFrame.new(hand.Position + UP * 0.4) * CFrame.Angles(0, 0, rad(90))
	toss(
		c,
		"fx_gear",
		from,
		c.cf:VectorToWorldSpace(Vector3.new(3.2, -2.6, -0.6)),
		1.8,
		Vector3.new(0.34, 3, 0.34),
		SPARK,
		0.5
	)
	for _, side in { -1, 1 } do
		steam(c, CFrame.new(c.tip()) * c.cf.Rotation * CFrame.Angles(0, rad(90 * side), 0), 3, 20, 1.6)
	end
end

-- the rocket in the head: it burns against the way the hammer flies
function forgekin.ignite(c: Context)
	local last = c.tip()
	local anchor, e = source(c, CFrame.new(last), {
		texture = FIRE,
		colour = ColorSequence.new({
			ColorSequenceKeypoint.new(0, rgb(190, 226, 255)),
			ColorSequenceKeypoint.new(0.25, SPARK),
			ColorSequenceKeypoint.new(1, rgb(210, 60, 14)),
		}),
		size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1.3),
			NumberSequenceKeypoint.new(0.3, 1.7),
			NumberSequenceKeypoint.new(1, 0.2),
		}),
		life = 0.2,
		speed = 16,
		spread = 9,
		glow = 0.7,
		clear = 0.15,
		rate = many(c, 160),
	})
	c.cleanup(function()
		e.Enabled = false
	end)
	light(c, last, HOT, 10, 0.4)
	local behind = -c.cf.LookVector
	follow(c, c.move.hit - 0.5 + 0.1, function()
		local tip = c.tip()
		local moved = tip - last
		if moved.Magnitude > 0.15 then
			behind = -moved.Unit
		end
		last = tip
		anchor.CFrame = CFrame.lookAt(tip + behind * 0.8, tip + behind * 2)
	end, function()
		e.Enabled = false
		Debris:AddItem(anchor, 0.4 / math.min(c.speed, 1))
	end)
end

-- 5: once round and out to the left, nothing stays standing
function forgekin.kicker(c: Context)
	if ownSwing(c) then
		local at = landing(c, 0, -6)
		clang(c, at, 5)
		ring(c, at, 11 * (1 + c.reach), 0.5)
		later(c, 0.07, function()
			ring(c, at, 14 * (1 + c.reach), 0.5, SILVER)
		end)
		for i = 1, 6 do
			crack(c, at * CFrame.Angles(0, rad(i * 60 + 20), 0) * CFrame.new(0, 0, -3), 4.2, 2, 0.8)
		end
		stones(c, at, 9, 8, 6, 1.1)
		gears(c, at, 5, 6, 5, 0.8)
		dust(c, at, 12, 5, 5)
		light(c, at.Position + UP * 2, HOT, 14, 0.35)
		return
	end
	local cf = along(c, Vector3.new(0, 0, -0.6), Vector3.new(-0.37, 0, -0.93), Vector3.new(-0.93, 0.12, 0.37))
	sweep(c, cf, 8.4, 3.8, 0.36, HOT)
	later(c, 0.04, function()
		sweep(c, cf * CFrame.new(0, -1, 0) * CFrame.Angles(0, rad(12), 0), 6.6, 2, 0.3, HOT)
	end)
	local hit = c.cf * CFrame.new(-2, 0.2, -6)
	local face = hit * CFrame.Angles(rad(90), 0, 0)
	shape(
		c,
		"fx2_starburst",
		face,
		0.8,
		face * CFrame.Angles(0, 0.5, 0),
		Vector3.new(3.2, 0.5, 3.2),
		0.24,
		{ colour = WHITE, clear = 0.35 }
	)
	Fx.halo(face * CFrame.new(0, -1.5, 0), 2.8, 0.7, SPARK, 0.36, 0.3)
	grind(c, hit * CFrame.Angles(rad(14), rad(50), 0), 44, 78, 26, 1.3)
	ring(c, ground(c, 0, -5), 10 * (1 + c.reach), 0.45)
	gears(c, ground(c, -0.5, -6.5), 6, 6, 4, 0.9)
	light(c, hit.Position, HOT, 14, 0.3)
end

---------------------------------------------------------------- what the abilities are made of

local SOOT, GLOW, GREY = rgb(26, 26, 30), rgb(196, 88, 26), rgb(134, 132, 130)
-- from the fist down the haft to the middle of the iron head
local HEAD = CFrame.new(0, 0, -3.7)

-- the hammer at a second of the move, out of the clip itself. An event runs before its frame is posed, so on a hit
-- c.tip() is still up to five studs short of the floor
local function hammer(c: Context, at: number): CFrame?
	local name = if c.char:GetAttribute("Body6") and c.move.clip then `forgekin_{c.move.clip}` else nil
	if not name or not Body6.has(name) then
		return nil
	end
	local cf = Body6.sample(name, at).cf
	return c.cf * cf.Torso * cf.RA * cf.RW
end

-- the second of the hit this event belongs to; whatever comes after the hits belongs to the last one
local function blow(c: Context): number
	local again = c.move.again
	return if again and c.index ~= 1 then again[#again] else c.move.hit
end

-- the floor under the head on a hit. x and z are where the old body puts it
local function struck(c: Context, x: number, z: number, at: number?): CFrame
	local held = hammer(c, at or blow(c))
	if held then
		local head = c.cf:PointToObjectSpace((held * HEAD).Position)
		x, z = head.X, head.Z
	end
	return ground(c, x, z)
end

-- the middle of the head as it is drawn now, for what follows it
local function headNow(c: Context): Vector3
	local tip = c.tip()
	local haft = c.hand().Position - tip
	return if haft.Magnitude > 1 then tip + haft.Unit else tip
end

local function under(c: Context, at: Vector3): Vector3
	local seen = c.cf:PointToObjectSpace(at)
	return ground(c, seen.X, seen.Z).Position
end

-- the splintered star of the hit frame, gone after four
local function flash(at: Vector3, size: number, colour: Color3?)
	Fx.burstStar(at, size, colour or SPARK, 0.08)
end

-- the mark of the head: black, with a heat in it that cools first
local function dent(at: Vector3, size: number, stay: number)
	Fx.scorch(at, size, SOOT, stay)
	Fx.scorch(at + UP * 0.03, size * 0.5, GLOW, stay * 0.4, 0.55)
end

-- a crooked crack that runs from one point to another, piece by piece, thinner towards its end
local function split(c: Context, from: Vector3, to: Vector3, wide: number, run: number, stay: number)
	local way = to - from
	if way.Magnitude < 1 then
		return
	end
	local n = math.clamp(math.round(way.Magnitude / 4.5), 1, 4)
	local side = way.Unit:Cross(UP)
	local last = from
	for i = 1, n do
		local start = last
		local goal = from + way * (i / n) + side * (if i == n then 0 else (i % 2 * 2 - 1) * between(0.4, 1))
		last = goal
		local function open()
			local a, b = under(c, start), under(c, goal)
			local long = (b - a).Magnitude
			local lie = CFrame.lookAt((a + b) / 2, b) + UP * (0.06 + i * 0.01)
			local w = wide * (1 - 0.5 * (i - 1) / n) * between(0.8, 1.2)
			shape(
				c,
				"fx_crack",
				lie * CFrame.new(0, 0, long * 0.4),
				Vector3.new(w * 0.4, 1, long * 0.1),
				lie,
				Vector3.new(w, 1, long * 0.6),
				0.3,
				{ colour = SOOT, material = SLATE, wait = stay }
			)
			grind(c, CFrame.new(b + UP * 0.2) * CFrame.Angles(rad(80), 0, 0), 3, 26, 26, 0.7)
		end
		if i == 1 then
			open()
		else
			later(c, run * (i - 1) / n, open)
		end
	end
end

-- iron that breaks off and is thrown ahead of at, open degrees to both sides
local function splinters(c: Context, at: CFrame, count: number, open: number, far: number, high: number, size: number)
	for i = 1, many(c, count) do
		local out = at * CFrame.Angles(0, rad(between(-open, open)), 0)
		toss(
			c,
			"fx_shard",
			out * CFrame.Angles(between(0, 6.28), between(0, 6.28), 0),
			out.LookVector * far * between(0.45, 1),
			high * between(0.4, 1),
			Vector3.new(between(0.8, 2), between(0.4, 1), between(0.8, 1.6)) * size,
			if i % 3 == 0 then STEEL else IRON,
			between(0.4, 0.65)
		)
	end
end

-- torn iron stands up out of the floor round a blow, no two alike, all leaning away from it
local function teeth(c: Context, centre: CFrame, count: number, radius: number, tall: number, stay: number)
	for i = 1, count do
		local turn = centre * CFrame.Angles(0, rad(i * 360 / count + between(-16, 16)), 0)
		local spot = under(c, (turn * CFrame.new(0, 0, -radius * between(0.8, 1.08))).Position)
		local root = turn.Rotation
				* CFrame.Angles(rad(-between(14, 46)), 0, 0)
				* CFrame.Angles(0, between(0, 6.28), rad(between(-14, 14)))
			+ spot
			- UP * 0.2
		local high, wide = tall * between(0.4, 1.1) / 1.4, between(1.4, 3)
		later(c, between(0, 0.06), function()
			shape(
				c,
				"fx_shard",
				root,
				Vector3.new(wide * 0.6, 0.1, wide * 0.6),
				root,
				Vector3.new(wide, high, wide * between(0.5, 0.9)),
				0.32,
				{ colour = if i % 3 == 0 then STEEL else IRON, material = METAL, wait = stay * between(0.7, 1.2) }
			)
		end)
	end
end

-- how far a blow really hits: a thin line runs out to the edge and the dust rolls after it
local function rim(c: Context, centre: Vector3, radius: number, time: number, puffs: number)
	Fx.wave(centre, radius, IRON, STEEL, SPARK, time)
	Fx.dust(centre, radius, GREY, 0.75, many(c, puffs))
end

-- the head goes into the floor: a star, sparks low to all sides and a jet of them straight up, a mark, dust
local function slam(c: Context, at: CFrame, size: number)
	flash(at.Position + UP * size * 0.4, size * 1.7)
	dent(at.Position, size * 1.4, 1.1)
	grind(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(28), 0, 0), math.floor(size * 6), 26 + size * 7, 75)
	grind(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(86), 0, 0), math.floor(size * 4), 40 + size * 6, 16, 1.2)
	Fx.dust(at.Position, size * 1.8, GREY, 0.6, many(c, 6))
	light(c, at.Position + UP, SPARK, 6 + size * 2, 0.18)
end

-- a current that jumps over a gap: a crooked white thread in a coloured glow, bent anew every few frames
local function jump(c: Context, a: Vector3, b: Vector3, colour: Color3, time: number)
	local PARTS = 5
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(a), colour)
	anchor.Transparency = 1
	local joints: { Attachment } = {}
	for k = 0, PARTS do
		local at = Instance.new("Attachment")
		at.Parent = anchor
		joints[k + 1] = at
		if k > 0 then
			for i, look in { { 0.9, 0.5 }, { 0.3, 0.05 } } do
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = joints[k], at
				beam.Width0, beam.Width1 = look[1], look[1]
				beam.Transparency = NumberSequence.new(look[2])
				beam.Color = ColorSequence.new(if i == 1 then colour else WHITE)
				beam.FaceCamera, beam.Segments, beam.ZOffset = true, 1, i * 0.1
				beam.LightInfluence, beam.LightEmission = 0, 0.7
				beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
				beam.Parent = anchor
			end
		end
	end
	local wild = (b - a).Magnitude * 0.16
	local function bend()
		for k, at in joints do
			local loose = if k == 1 or k == #joints then 0 else wild
			at.WorldPosition = a:Lerp(b, (k - 1) / PARTS)
				+ Vector3.new(between(-loose, loose), between(-loose, loose), between(-loose, loose))
		end
	end
	bend()
	local bent = 0
	Debris:AddItem(anchor, time / c.speed + 0.3)
	follow(c, time, function(t)
		if t - bent > 0.04 then
			bent = t
			bend()
		end
	end, function()
		anchor:Destroy()
	end)
end

local function axis(at: Vector3, x: Vector3): CFrame
	local y = (if math.abs(x.Y) > 0.9 then Vector3.xAxis else UP):Cross(x).Unit
	return CFrame.fromMatrix(at, x, y)
end

-- a line of the field: it rises out of the floor, bends over to the head and is drawn into it
local function fieldLine(c: Context, from: Vector3, to: () -> Vector3, colour: Color3, time: number)
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(from), colour)
	anchor.Transparency = 1
	local tail, front = Instance.new("Attachment"), Instance.new("Attachment")
	tail.Parent, front.Parent = anchor, anchor
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = tail, front
	beam.Color = ColorSequence.new(colour, colour:Lerp(Color3.new(1, 1, 1), 0.6))
	beam.Transparency = NumberSequence.new(1, 0.2)
	beam.FaceCamera, beam.Segments = true, 14
	beam.LightInfluence, beam.LightEmission = 0, 0.6
	beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
	local function place(t: number)
		local u = (t / time) ^ 2
		local head = to()
		local at = from:Lerp(head, u)
		local gap = head - at
		if gap.Magnitude < 0.2 then
			beam.Enabled = false
			return
		end
		tail.WorldCFrame = axis(at, (gap.Unit + UP * 1.4 * (1 - u)).Unit)
		front.WorldCFrame = axis(head, gap.Unit)
		beam.CurveSize0, beam.CurveSize1 = gap.Magnitude * 0.4, gap.Magnitude * 0.3
		beam.Width0, beam.Width1 = 0.2, 0.9 * (1 - u * 0.6)
	end
	place(0)
	beam.Parent = anchor
	Debris:AddItem(anchor, time / c.speed + 0.3)
	follow(c, time, place, function()
		anchor:Destroy()
	end)
end

---------------------------------------------------------------- Q, Anvil Drop

-- the slap that sends him up
function forgekin.spring(c: Context)
	slam(c, struck(c, 5.4, -2, 0.2), 2.2)
	Fx.dust(c.floor, 6, GREY, 0.6, many(c, 7))
end

function forgekin.quake(c: Context)
	local s = 1 + c.reach
	local at = struck(c, 3.6, -4.2)
	sweep(
		c,
		along(c, Vector3.new(1.4, 0.6, -1), Vector3.new(0.42, -0.4, -0.8), Vector3.new(0.1, -0.88, 0.4)),
		7.4,
		3.4,
		0.32
	)
	slam(c, at, 4)
	rim(c, c.floor, c.move.range * s, 0.5, 11)
	local first = between(0, 60)
	for i = 1, 5 do
		local out = at * CFrame.Angles(0, rad(first + i * 72 + between(-18, 18)), 0)
		split(c, out * Vector3.new(0, 0, -0.8), out * Vector3.new(0, 0, -between(4, 7.5) * s), 1.5, 0.1, 0.8)
	end
	stones(c, at, 8, 7, 5, 1)
	splinters(c, at * CFrame.new(0, 0.5, 0), 5, 180, 6, 4, 0.7)
end

-- the hammer comes down once more, without him
function forgekin.bounce(c: Context)
	local at = if c.move.ultimate then struck(c, -4.7, -3.8) else struck(c, 3.6, -4.1)
	Fx.dust(at.Position, 4.5, GREY, 0.5, many(c, 5))
	grind(c, at * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(35), 0, 0), 14, 30, 70)
end

---------------------------------------------------------------- E, Spark Turret

-- where the server unfolds them, one on the left and one on the right
local NEST = { Vector3.new(-5.5, 0, -1), Vector3.new(5.5, 0, -1) }

function forgekin.throw(c: Context)
	local from = c.hand("left").Position
	local to = ground(c, NEST[1].X, NEST[1].Z)
	local core = Fx.mesh("fx_gear", CFrame.new(from), 0.6, SPARK, METAL)
	if not core then
		return
	end
	Debris:AddItem(core, 1.2 / c.speed)
	follow(c, 0.47, function(t)
		local u = math.min(t / 0.2, 1)
		local at = from:Lerp(to.Position + UP * 0.3, u) + UP * (3 * u * (1 - u))
		core:PivotTo(CFrame.new(at) * CFrame.Angles(if u < 1 then t * 20 else 0, t * 24, 0))
	end, function()
		core:Destroy()
	end)
	later(c, 0.2, function()
		Fx.dust(to.Position, 2.4, GREY, 0.4, many(c, 4))
		grind(c, to * CFrame.new(0, 0.3, 0) * CFrame.Angles(rad(50), 0, 0), 6, 20, 60, 0.7)
	end)
end

-- the works bite into the floor and torn iron closes round them where the turret stands up
local function nest(c: Context, at: CFrame)
	for i, way in { 1, -1 } do
		local flat = at * CFrame.new(0, 0.15 + i * 0.25, 0) * CFrame.Angles(rad(between(-7, 7)), 0, rad(between(-7, 7)))
		local size = 2.3 - i * 0.6
		shape(
			c,
			"fx_gear",
			flat * CFrame.Angles(0, rad(-200 * way), 0),
			Vector3.new(0.5, 1, 0.5),
			flat * CFrame.Angles(0, rad(60 * way), 0),
			Vector3.new(size, 1.6, size),
			0.6,
			{ colour = if i == 2 then STEEL else IRON, material = METAL }
		)
	end
	teeth(c, at, 5, 2.1, 1.3, 0.25)
	grind(c, at * CFrame.new(0, 1, 0) * CFrame.Angles(rad(86), 0, 0), 16, 52, 20)
	Fx.dust(at.Position, 5, GREY, 0.6, many(c, 6))
end

function forgekin.plant(c: Context)
	sweep(
		c,
		along(c, Vector3.new(-0.8, 0.8, -0.8), Vector3.new(-0.85, -0.3, -0.35), Vector3.new(-0.35, -0.9, 0)),
		6,
		2.4,
		0.28
	)
	local at = struck(c, NEST[1].X, NEST[1].Z)
	slam(c, at, 3)
	nest(c, ground(c, NEST[1].X, NEST[1].Z))
	rim(c, c.floor, c.move.range * (1 + c.reach), 0.45, 8)
	for i = 1, 3 do
		local out = at * CFrame.Angles(0, rad(i * 120 + between(-25, 25)), 0)
		split(c, out * Vector3.new(0, 0, -0.8), out * Vector3.new(0, 0, -between(3, 5)), 1.3, 0.08, 0.6)
	end
end

function forgekin.crank(c: Context)
	local at = ground(c, NEST[1].X, NEST[1].Z)
	local top = at * CFrame.new(0, 3.4, 0)
	for i = 1, many(c, 4) do
		later(c, i * 0.045, function()
			local out = at * CFrame.Angles(0, between(0, 6.28), 0)
			jump(
				c,
				out * Vector3.new(0, between(0.2, 1), -1.5),
				out * Vector3.new(0, between(2.4, 3.4), -0.5),
				SPARK,
				0.12
			)
		end)
	end
	grind(c, top * CFrame.Angles(rad(80), 0, 0), 10, 30, 40, 0.8)
	grind(c, CFrame.new(c.hand("left").Position) * CFrame.Angles(rad(60), 0, 0), 6, 20, 50, 0.6)
	steam(c, top * CFrame.Angles(rad(80), 0, 0), 3, 16, 1.6)
end

---------------------------------------------------------------- R, Magnet Core

-- scrap out of the ground around him, on its way to the head of the hammer
local function scrap(c: Context, to: () -> Vector3, count: number, far: number)
	for i = 1, many(c, count) do
		local side = between(-1.9, 1.9)
		local from = c.cf * CFrame.new(math.sin(side) * far, between(-2.6, 1), -math.cos(side) * far * 0.9 - 3)
		local gear = i % 4 == 0
		local size = Vector3.new(between(0.6, 1.5), between(0.4, 0.9), between(0.6, 1.3))
		local p = Fx.mesh(
			if gear then "fx_gear" else "fx_shard",
			from,
			if gear then between(0.35, 0.7) else size,
			if i % 3 == 0 then IRON else STEEL,
			METAL
		)
		if p then
			local time, spin = between(0.25, 0.42), between(9, 18)
			Debris:AddItem(p, time / c.speed + 0.3)
			follow(c, time, function(t)
				local u = (t / time) ^ 2
				p:PivotTo(CFrame.new(from.Position:Lerp(to(), u)) * CFrame.Angles(t * spin, t * 11, 0))
			end, function()
				p:Destroy()
			end)
		end
	end
end

-- the head is caught dead in the air, and the lines of its field are drawn in from as far as it reaches
function forgekin.attract(c: Context)
	local range = c.move.range * (1 + c.reach)
	local held = hammer(c, blow(c))
	local caught = if held then (held * HEAD).Position else c.tip()
	local function head(): Vector3
		return headNow(c)
	end
	flash(caught, 3.6, SOUTH)
	light(c, caught, SOUTH, 12, 0.4)
	-- the edge of the pull falls shut over the floor
	Fx.slash(CFrame.new(c.floor + UP * 0.15), {
		radius = 4,
		width = 1.3,
		from = 0,
		to = 330,
		deep = IRON,
		body = SOUTH,
		edge = SILVER,
		time = 0.42,
		stay = 0.2,
		clear = 0.3,
		lean = 14,
		open = range / 4,
	})
	local n, next = 0, 0
	c.cleanup(follow(c, 0.42, function(t)
		if t < next then
			return
		end
		next += 0.085
		n += 1
		for i = 1, many(c, 2) do
			local side = if i % 2 == 0 then 1 else -1
			local out = c.cf * CFrame.Angles(0, rad(side * between(8, 130)), 0)
			local from = under(c, out * Vector3.new(0, 0, -range * between(0.55, 0.92))) + UP * 0.2
			fieldLine(c, from, head, if side > 0 then NORTH else SOUTH, 0.32)
			Fx.dust(from, 2, GREY, 0.4, 1)
		end
		scrap(c, head, 4, range * 0.62)
		if n % 2 == 1 then
			local at = head()
			local off = Vector3.new(between(-1, 1), between(-1, 1), between(-1, 1)).Unit * 2.2
			jump(c, at + off, at, if n % 4 == 1 then SOUTH else NORTH, 0.09)
		end
	end))
end

function forgekin.swap(c: Context)
	local at = headNow(c)
	-- short, he crouches right behind it
	for i, colour in { SOUTH, NORTH } do
		later(c, (i - 1) * 0.07, function()
			flash(headNow(c), 2.6, colour)
		end)
	end
	for i = 1, many(c, 4) do
		later(c, i * 0.035, function()
			local turn = c.cf.Rotation * CFrame.Angles(0, 0, i * 1.7) + at
			jump(
				c,
				turn * Vector3.new(-1.3, 0, 0),
				turn * Vector3.new(1.3, 0.3, 0),
				if i % 2 == 0 then NORTH else SOUTH,
				0.1
			)
		end)
	end
	grind(c, CFrame.new(at) * CFrame.Angles(rad(80), 0, 0), 8, 24, 60, 0.7)
end

-- everything he collected goes out again in front of the hammer
function forgekin.repel(c: Context)
	local s = 1 + c.reach
	local held = hammer(c, blow(c))
	local head = if held then (held * HEAD).Position else c.cf:PointToWorldSpace(Vector3.new(3, -0.2, -6.4))
	-- the face it rams with, a stud and a bit before the middle
	local line = c.cf.Rotation + head + c.cf.LookVector * 1.2
	local range = c.move.range * s
	flash(line.Position, 6.5, WHITE)
	-- the two poles leave as two bent fronts, one over the other, and die at the edge of what they hit
	for i, colour in { NORTH, SOUTH } do
		later(c, (i - 1) * 0.045, function()
			Fx.slash(line * CFrame.new(0, 0, 3) * CFrame.Angles(0, 0, rad(if i == 1 then 13 else -13)), {
				radius = 4 * s,
				width = 1.7 - i * 0.3,
				from = -72,
				to = 72,
				deep = colour:Lerp(Color3.new(), 0.5),
				body = colour,
				edge = WHITE,
				time = 0.3,
				glow = 0.7,
				lean = 24,
				grow = 0.5,
				travel = line.LookVector * 6 * s,
			})
		end)
	end
	splinters(c, line, 11, 30, 9 * s, 1.4, 0.8)
	for i = -1, many(c, 2) - 1 do
		local way = (line * CFrame.Angles(0, rad(i * 24 + 8), 0)).LookVector
		toss(c, "fx_gear", line, way * 8 * s - UP * 1.5, 1.4, between(0.5, 0.9), STEEL, 0.5)
	end
	grind(c, line, 36, 84, 20, 1.2)
	local floor = c.cf.Rotation + under(c, head)
	for i = 1, many(c, 4) do
		later(c, i * 0.025, function()
			Fx.dust(under(c, floor * Vector3.new(between(-1, 1) * i, 0, -i * 1.8)), 3 + i * 0.7, GREY, 0.5, 3)
		end)
	end
	Fx.wave(c.floor, range, IRON, STEEL, SILVER, 0.45)
	light(c, line.Position, NORTH, 13, 0.25)
end

---------------------------------------------------------------- C, Iron Plating

function forgekin.cord(c: Context)
	for _, side in { -1, 1 } do
		steam(c, c.cf * CFrame.new(side * 1.1, -0.2, -0.3) * CFrame.Angles(rad(20), rad(-80 * side), 0), 4, 22, 1.8)
	end
	local fist = c.hand("left").Position
	grind(c, CFrame.new(fist) * c.cf.Rotation * CFrame.Angles(0, rad(80), 0), 8, 24, 30, 0.8)
	-- the cord itself, from the engine at his belt to the fist, until it snaps back
	local belt, fingers = Instance.new("Attachment"), Instance.new("Attachment")
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(fist), STEEL)
	anchor.Transparency = 1
	belt.Parent, fingers.Parent = anchor, anchor
	local cord = Instance.new("Beam")
	cord.Attachment0, cord.Attachment1 = belt, fingers
	cord.Width0, cord.Width1, cord.FaceCamera, cord.Segments = 0.14, 0.14, true, 1
	cord.Color, cord.LightInfluence = ColorSequence.new(STEEL), 0.6
	local function place(t: number)
		local from = c.root.CFrame:PointToWorldSpace(Vector3.new(0.9, -0.8, -0.6))
		belt.WorldPosition = from
		fingers.WorldPosition = c.hand("left").Position:Lerp(from, math.clamp((t - 0.1) / 0.06, 0, 1))
	end
	place(0)
	cord.Parent = anchor
	Debris:AddItem(anchor, 0.16 / c.speed + 0.3)
	c.cleanup(follow(c, 0.16, place, function()
		anchor:Destroy()
	end))
end

type Plate = { at: Vector3, size: Vector3, lean: number, on: { string } }
-- where the plates lie, seen from the piece of the body that wears them, and how big they are
local PLATES: { Plate } = {
	{ at = Vector3.new(-1.75, 0.95, 0), size = Vector3.new(1.3, 0.25, 1.4), lean = 24, on = { "UpperTorso" } },
	{ at = Vector3.new(1.75, 0.95, 0), size = Vector3.new(1.3, 0.25, 1.4), lean = -24, on = { "UpperTorso" } },
	{ at = Vector3.new(0, 0.2, -1.05), size = Vector3.new(1.7, 1.5, 0.2), lean = 0, on = { "UpperTorso" } },
	{ at = Vector3.new(0, 0, -0.62), size = Vector3.new(0.9, 1.3, 0.2), lean = 0, on = { "LeftUpperLeg" } },
	{ at = Vector3.new(0, 0, -0.62), size = Vector3.new(0.9, 1.3, 0.2), lean = 0, on = { "RightUpperLeg" } },
	{ at = Vector3.new(0, 0.3, 1.05), size = Vector3.new(1.7, 1.5, 0.2), lean = 0, on = { "UpperTorso" } },
}
-- the block body: the shoulder plates sit on its arms and go up with them, the others lie close on the flat sides
local PLATES6: { Plate } = {
	{
		at = Vector3.new(-0.1, 0.72, 0),
		size = Vector3.new(1.3, 0.3, 1.35),
		lean = 10,
		on = { "LeftUpperArm", "Left Arm" },
	},
	{
		at = Vector3.new(0.1, 0.72, 0),
		size = Vector3.new(1.3, 0.3, 1.35),
		lean = -10,
		on = { "RightUpperArm", "Right Arm" },
	},
	{ at = Vector3.new(0, 0.05, -0.68), size = Vector3.new(1.7, 1.4, 0.22), lean = 0, on = { "UpperTorso", "Torso" } },
	{
		at = Vector3.new(0, 0, -0.64),
		size = Vector3.new(0.85, 1.1, 0.2),
		lean = 0,
		on = { "LeftUpperLeg", "Left Leg" },
	},
	{
		at = Vector3.new(0, 0, -0.64),
		size = Vector3.new(0.85, 1.1, 0.2),
		lean = 0,
		on = { "RightUpperLeg", "Right Leg" },
	},
	{ at = Vector3.new(0, 0.05, 0.68), size = Vector3.new(1.7, 1.4, 0.22), lean = 0, on = { "UpperTorso", "Torso" } },
}

-- one after the other they fly in, sit down on him and are bolted on when the hammer lands
function forgekin.fold(c: Context)
	for i, plate in if c.char:GetAttribute("Body6") then PLATES6 else PLATES do
		local wearer = c.root
		for _, name in plate.on do
			local found = c.char:FindFirstChild(name)
			if found and found:IsA("BasePart") then
				wearer = found
				break
			end
		end
		local home, lie = plate.at, CFrame.Angles(0, 0, rad(plate.lean))
		-- a dark plate and a bright raised one on it: one box alone looks like a box
		local layers = { Fx.neon(plate.size, wearer.CFrame, IRON) }
		if c.mine then
			table.insert(layers, Fx.neon(plate.size, wearer.CFrame, SILVER))
		end
		local thin = if plate.size.Y < plate.size.Z then Vector3.yAxis else Vector3.zAxis
		local out = if thin == Vector3.yAxis or home.Z > 0 then 1 else -1
		local raised = CFrame.new(thin * 0.08 * out)
		for k, p in layers do
			p.Material, p.Transparency, p.Reflectance = METAL, 1, if k == 2 then 0.15 else 0.05
			if k == 2 then
				p.Size = plate.size * 0.76 + thin * plate.size * 0.24
			end
			Debris:AddItem(p, 3 / c.speed)
		end
		local start = (i - 1) * 0.045
		local away = Vector3.new(home.X, home.Y + 0.6, home.Z).Unit
		c.cleanup(follow(c, 0.75, function(t)
			local u = math.clamp((t - start) / 0.14, 0, 1)
			local far = (1 - u) ^ 2
			local at = wearer.CFrame * CFrame.new(home + away * far * 5) * lie * CFrame.Angles(far * 3, far * 4, 0)
			for k, p in layers do
				p.Transparency = 1 - u
				p.CFrame = if k == 2 then at * raised else at
			end
		end, function()
			for _, p in layers do
				Fx.fade(p, 0.3, {})
			end
		end))
		later(c, start + 0.14, function()
			local p = layers[1]
			if c.mine and p.Parent then
				grind(c, p.CFrame, 4, 16, 90, 0.6)
			end
		end)
	end
end

function forgekin.plated(c: Context)
	local s = 1 + c.reach
	local at = struck(c, 2.5, -0.4)
	slam(c, at, 3)
	local feet = ground(c, 0, 0)
	local range = c.move.range * s
	rim(c, feet.Position, range, 0.5, 12)
	-- the floor tears open round him in two uneven rows, low enough to see him behind them
	teeth(c, feet, many(c, 6), 5.4 * s, 1.5, 0.2)
	later(c, 0.05, function()
		teeth(c, feet, many(c, 8), 9.5 * s, 2.1, 0.22)
	end)
	for i = 1, 4 do
		local out = at * CFrame.Angles(0, rad(i * 90 + between(-28, 28)), 0)
		split(c, out * Vector3.new(0, 0, -1), out * Vector3.new(0, 0, -between(4, 7) * s), 1.3, 0.1, 0.6)
	end
	-- his fist closes the breastplate on the same frame
	grind(c, c.cf * CFrame.new(0, -0.7, -1.1), 8, 26, 60, 0.7)
	grind(c, feet * CFrame.new(0, 0.5, 0) * CFrame.Angles(rad(20), 0, 0), 26, 60, 100)
	gears(c, feet, 4, 7, 3, 0.8)
end

---------------------------------------------------------------- X, Worldsplitter

-- the first blow: the crack runs to both sides and a turret stands up at each end
function forgekin.wake(c: Context)
	local at = struck(c, 3.6, -4.2)
	sweep(
		c,
		along(c, Vector3.new(1.5, 0.4, -1.1), Vector3.new(0.45, -0.42, -0.8), Vector3.new(0.1, -0.88, 0.4)),
		7,
		3,
		0.3
	)
	slam(c, at, 4.2)
	stones(c, at, 5, 5, 4, 0.8)
	for _, spot in NEST do
		local there = ground(c, spot.X, spot.Z)
		local run = 0.016 * (there.Position - at.Position).Magnitude
		split(c, at.Position, there.Position, 1.7, run, 1.1)
		later(c, run, function()
			nest(c, there)
			flash(there.Position + UP, 3.4)
		end)
	end
	local ahead = c.move.shape
	local middle = ground(c, 0, if ahead and ahead.kind == "sphere" then -(ahead.ahead or 0) else 0)
	Fx.wave(middle.Position, c.move.range * (1 + c.reach), IRON, STEEL, SPARK, 0.55)
end

-- the head and the chain of the great hammer, one per caster
type Sky = { floor: CFrame, warn: BasePart?, head: BasePart, veins: BasePart?, links: { BasePart }, falling: boolean }
local skies: { [Model]: Sky } = {}
local AHEAD, HOVER, HUGE = 13, 15, 5.4

-- the face points down, the stump of the haft back to him
local function hung(at: Vector3, look: Vector3, tilt: number): CFrame
	return CFrame.fromMatrix(at, -UP, -look) * CFrame.Angles(0, 0, tilt)
end

local function clear(char: Model)
	local sky = skies[char]
	if sky then
		skies[char] = nil
		sky.head:Destroy()
		if sky.warn then
			sky.warn:Destroy()
		end
		if sky.veins then
			sky.veins:Destroy()
		end
		for _, link in sky.links do
			link:Destroy()
		end
	end
end

-- his free hand closes on a chain that leads up to something behind the clouds
function forgekin.reach(c: Context)
	clear(c.char)
	local look = c.cf.LookVector
	local spot = ground(c, 0, -AHEAD)
	local floor = spot.Position
	local start = hung(floor + UP * 48, look, 0)
	local head = Fx.mesh("fx3_hammer", start, HUGE, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic)
	if not head then
		return
	end
	local veins = Fx.mesh("fx3_hammer_veins", start, HUGE, HOT)
	local links: { BasePart } = {}
	for i = 1, 16 do
		local link = Fx.mesh("fx2_ring", start, Vector3.new(0.55, 7, 0.95), if i % 5 == 0 then SPARK else STEEL, METAL)
		if link then
			table.insert(links, link)
		end
	end
	local sky: Sky = { floor = spot, warn = nil, head = head, veins = veins, links = links, falling = false }
	skies[c.char] = sky
	local waves = c.move.again
	local whole = (if waves then waves[1] else c.move.hit) - c.move.hit - 0.5
	for _, p in { head, veins :: any } do
		Debris:AddItem(p, whole / c.speed + 4)
	end
	for _, link in links do
		Debris:AddItem(link, whole / c.speed + 4)
	end
	-- its shadow on the floor says where it is going to land
	local warn, shade = source(c, CFrame.new(floor + UP * 0.12), {
		texture = Fx.TEX.scorch,
		colour = ColorSequence.new(SOOT),
		size = NumberSequence.new(3, 7),
		life = whole,
		speed = 0.01,
		spread = 0,
		glow = 0,
	})
	sky.warn = warn
	shade.Lifetime, shade.Speed = NumberRange.new(whole), NumberRange.new(0.01)
	shade.Orientation, shade.EmissionDirection = Enum.ParticleOrientation.VelocityPerpendicular, Enum.NormalId.Top
	shade.LightInfluence, shade.RotSpeed = 1, NumberRange.new(0)
	shade.Transparency = NumberSequence.new(0.8, 0.15)
	shade:Emit(1)
	Debris:AddItem(warn, whole / c.speed + 0.3)
	-- and a line runs out once to the edge of what it hits
	Fx.wave(floor, c.move.range * (1 + c.reach), IRON, STEEL, HOT, 0.7)
	local FALL = 0.24
	follow(c, whole, function(t)
		if skies[c.char] ~= sky then
			return
		end
		-- it comes in jerks while he hauls, waits for him, and drops with him
		local high
		if t < whole - FALL then
			local u = math.clamp((t - 0.2) / 0.35, 0, 1)
			high = 48 - (48 - HOVER) * (1 - (1 - u) ^ 3)
		else
			local u = (t - (whole - FALL)) / FALL
			high = HOVER + (HUGE * 1.05 - HOVER) * u * u
		end
		local at = floor + UP * high
		local pose = hung(at, look, math.sin(t * 5) * 0.05)
		head:PivotTo(pose)
		if veins then
			veins:PivotTo(pose)
		end
		-- the chain hangs in a curve between his fist and the stump
		local hand = c.hand("left").Position
		local top = at + UP * 1.5 - look * HUGE * 1.2
		local sag = if t < 0.3 then 0 else math.min((t - 0.3) * 6, 3)
		local function on(u: number): Vector3
			return hand:Lerp(top, u) - UP * (4 * sag * u * (1 - u))
		end
		for i, link in links do
			local u = (i - 0.5) / #links
			local here, there = on(u), on(math.min(u + 0.03, 1.03))
			link:PivotTo(CFrame.lookAt(here, there + Vector3.new(0, 0, 0.001)) * CFrame.Angles(0, 0, rad(i % 2 * 90)))
			link.Transparency = math.clamp(1 - (t * 9 - i * 0.35), 0, 1)
		end
	end)
	-- a move that is broken off takes its hammer with it
	c.cleanup(function()
		if skies[c.char] == sky and not sky.falling then
			clear(c.char)
		end
	end)
end

-- the pull itself: the slack goes out of the chain
function forgekin.haul(c: Context)
	local hand = CFrame.new(c.hand("left").Position)
	grind(c, hand * CFrame.Angles(rad(80), 0, 0), 14, 34, 40)
	Fx.dust(c.floor, 5, GREY, 0.5, many(c, 6))
end

-- off the floor, up along the chain
function forgekin.leap(c: Context)
	Fx.dust(c.floor, 7, GREY, 0.6, many(c, 8))
	stones(c, ground(c, 0, 0), 4, 3.5, 2.5, 0.5)
end

function forgekin.worldsplit(c: Context)
	local s = 1 + c.reach
	local mine = struck(c, -4.7, -3.8)
	local sky = skies[c.char]
	-- where the ring lay, even if he has turned since
	local at = if sky then sky.floor else ground(c, 0, -AHEAD)
	sweep(
		c,
		along(c, Vector3.new(-0.6, 0.8, -1), Vector3.new(-0.75, -0.4, -0.52), Vector3.new(-0.25, -0.9, 0.1)),
		7.4,
		3.4,
		0.32
	)
	-- his body stands before it: a second star above his shoulder line, sparks out to the free side and high up
	slam(c, mine, 3.8)
	flash((mine * CFrame.new(-1.6, 3, 0)).Position, 6)
	grind(
		c,
		mine * CFrame.new(-0.8, 0.6, 0) * CFrame.Angles(0, rad(70), 0) * CFrame.Angles(rad(42), 0, 0),
		20,
		66,
		24,
		1.3
	)
	splinters(c, mine * CFrame.new(-0.5, 0.6, 0) * CFrame.Angles(0, rad(60), 0), 5, 60, 6, 6, 0.8)
	split(c, mine.Position, at.Position, 2, 0.06, 1.3)
	if sky then
		sky.falling = true
		skies[c.char] = nil
		local rest = hung(at.Position + UP * HUGE * 0.95, at.LookVector, 0.08)
		for _, p in { sky.head, sky.veins :: any } do
			p:PivotTo(rest)
			-- it stays where it fell for a moment and then goes into the ground
			later(c, 0.45, function()
				if p.Parent then
					Fx.fade(p, 0.7, { CFrame = p.CFrame - UP * 7 })
				end
			end)
			Debris:AddItem(p, 2.2 / c.speed)
		end
		for i, link in sky.links do
			TweenService:Create(link, TweenInfo.new(0.35 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
				CFrame = link.CFrame - UP * math.min(link.Position.Y - at.Y, 6),
				Transparency = 1,
			}):Play()
			Debris:AddItem(link, 0.4 / c.speed + i * 0.01)
		end
	end
	local range = c.move.range * s
	flash(at.Position + UP * 3, 11)
	dent(at.Position, range * 0.75, 2)
	rim(c, at.Position, range, 0.6, 14)
	later(c, 0.08, function()
		Fx.wave(at.Position, range * 0.6, IRON, STEEL, SILVER, 0.45)
	end)
	for i = 1, 7 do
		local out = at * CFrame.Angles(0, rad(i * 360 / 7 + between(-16, 16)), 0)
		split(c, out * Vector3.new(0, 0, -3), out * Vector3.new(0, 0, -range * between(0.5, 0.92)), 2.6, 0.16, 1.3)
	end
	-- the world splits: broken plates of the ground stand up round the hammer
	for i = 0, 6 do
		-- none on his side, he and what he hit stay in sight
		local turn = at * CFrame.Angles(0, rad((i - 3) * 38 + between(-10, 10)), 0)
		local spot = under(c, (turn * CFrame.new(0, 0, -between(7, 11) * s)).Position)
		-- the edge away from the blow is the one that comes up
		local lean = turn.Rotation * CFrame.Angles(rad(between(24, 58)), rad(between(-20, 20)), rad(between(-18, 18)))
			+ spot
		later(c, between(0, 0.07), function()
			local wide = between(1.5, 2.9)
			shape(
				c,
				"fx_boulder",
				lean - UP * 2.5,
				Vector3.new(wide * 0.7, 0.3, wide * 0.6),
				lean,
				Vector3.new(wide, between(0.4, 0.75), wide * between(0.7, 1.1)),
				0.5,
				{
					colour = if i % 2 == 0 then IRON else rgb(58, 62, 72),
					material = SLATE,
					wait = between(0.6, 0.9),
				}
			)
		end)
	end
	stones(c, at, 12, 14, 9, 1.6)
	gears(c, at, 6, 12, 8, 1.3)
	grind(c, at * CFrame.new(0, 1, 0) * CFrame.Angles(rad(40), 0, 0), 70, 95, 80, 1.8)
	Fx.plume(at.Position, 5, GREY, 1.1, many(c, 5), 12)
	light(c, at.Position + UP * 3, HOT, 14, 0.5)
end

---------------------------------------------------------------- the two blows of a jump

-- in the air: the head tears a fan of sparks off what it hits, along its own way and a little up
function forgekin.air1(c: Context)
	local now, soon = hammer(c, c.move.hit), hammer(c, c.move.hit + 0.02)
	local at = if now then (now * HEAD).Position else c.cf * Vector3.new(0, 1.4, -5.8)
	local way = if soon then (soon * HEAD).Position - at else -c.cf.RightVector
	if way.Magnitude < 0.05 then
		way = -c.cf.RightVector
	end
	local fly = CFrame.lookAlong(at, way.Unit)
	flash(at, 3.4)
	grind(c, fly, 26, 64, 15, 1.2)
	grind(c, fly * CFrame.Angles(rad(20), 0, 0), 10, 34, 40, 0.8)
	splinters(c, fly, 3, 24, 5, 0.8, 0.4)
	light(c, at, SPARK, 9, 0.16)
	-- the metal does not want to let go of the head: two threads hold on to it while it runs on
	for _, pole in { NORTH, SOUTH } do
		later(c, 0.03, function()
			jump(c, at + UP * between(-0.6, 0.6), headNow(c), pole, 0.1)
		end)
	end
end

-- the fall that ends on the ground: a die that closes. What is too much is pressed out flat to all sides, and the iron
-- in the floor stands up round the head for as long as the field holds
function forgekin.air2(c: Context)
	local s = 1 + c.reach
	local range = c.move.range * s
	local at = struck(c, 1.5, -5.9)
	slam(c, at, 4.4)
	-- the seam of the die: sparks that never leave the floor
	for i = 1, 6 do
		local out = at * CFrame.new(0, 0.35, 0) * CFrame.Angles(0, rad(i * 60 + between(-8, 8)), 0)
		grind(c, out * CFrame.Angles(rad(3), 0, 0), 6, 74, 9, 1.3)
	end
	rim(c, c.floor, range, 0.5, 12)
	local first = between(0, 60)
	for i = 1, 6 do
		local out = at * CFrame.Angles(0, rad(first + i * 60 + between(-14, 14)), 0)
		split(c, out * Vector3.new(0, 0, -1), out * Vector3.new(0, 0, -between(4.5, 8) * s), 1.7, 0.12, 0.9)
	end
	teeth(c, at, 7, 3.2 * s, 1.5, 0.35)
	for i, pole in { NORTH, SOUTH, NORTH } do
		later(c, 0.05 + i * 0.03, function()
			local out = at * CFrame.Angles(0, rad(i * 120 + between(-25, 25)), 0)
			jump(c, at.Position + UP * 1.6, under(c, out * Vector3.new(0, 0, -3.2 * s)) + UP * 0.8, pole, 0.14)
		end)
	end
	stones(c, at, 7, 8, 5, 1.1)
	splinters(c, at * CFrame.new(0, 0.5, 0), 5, 180, 7, 3.5, 0.7)
end

return forgekin
