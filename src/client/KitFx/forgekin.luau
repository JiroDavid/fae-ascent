--!strict
-- the effects of the forgekin kit: polished steel, grinding sparks and machines. Data/Kits/forgekin.luau names them
-- (fx = "anvil") and Casts.luau calls them, for your own moves and for everybody else's. How to write one:
-- docs/combat/AUTHORING.md
--
-- steel is a real metal and does not glow, only sparks and thin edges do. Every blow leaves its mark where the head of
-- the hammer lies on that frame, the places come from art/combat/races/forgekin.py
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local BladeTrail = require(Client:WaitForChild("BladeTrail"))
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
	if ownSwing(c) then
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

---------------------------------------------------------------- Q, Anvil Drop

-- the slap that sends him up
function forgekin.spring(c: Context)
	local at = ground(c, 5.4, -2)
	clang(c, at, 2.4)
	ring(c, at, 4.6, 0.35)
	local feet = ground(c, 0, 0)
	ring(c, feet, 5, 0.4, SILVER)
	dust(c, feet, 6, 3, 2.5)
end

function forgekin.quake(c: Context)
	local s = 1 + c.reach
	local at = ground(c, 3.6, -4.2)
	sweep(
		c,
		along(c, Vector3.new(1.4, 0.6, -1), Vector3.new(0.42, -0.4, -0.8), Vector3.new(0.1, -0.88, 0.4)),
		7.4,
		3.4,
		0.32
	)
	clang(c, at, 3.8)
	ring(c, at, 9 * s, 0.5)
	later(c, 0.07, function()
		ring(c, at, 12 * s, 0.5, SILVER)
	end)
	for i = 1, 5 do
		local out = at * CFrame.Angles(0, rad(i * 72 + 15), 0) * CFrame.new(0, 0, -3)
		crack(c, out, 3.8 * s, 1.8, 0.8)
	end
	stones(c, at, 8, 7, 5, 1)
	dust(c, at, 10, 4.5, 5)
end

-- the hammer comes down once more, without him
function forgekin.bounce(c: Context)
	local at = if c.move.ultimate then ground(c, -4.7, -3.8) else ground(c, 3.6, -4.1)
	ring(c, at, 3.6, 0.3)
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
end

-- three flat gears that bite into the floor where the turret stands up
local function nest(c: Context, at: CFrame)
	clang(c, at, 3)
	ring(c, at, 6, 0.4)
	for i, way in { 1, -1, 1 } do
		local flat = at * CFrame.new(0, 0.2 + i * 0.3, 0)
		local size = 2.9 - i * 0.6
		shape(
			c,
			"fx_gear",
			flat * CFrame.Angles(0, rad(-200 * way), 0),
			Vector3.new(0.5, 1, 0.5),
			flat * CFrame.Angles(0, rad(60 * way), 0),
			Vector3.new(size, 1.2, size),
			0.7,
			{ colour = if i == 3 then SPARK else STEEL, material = METAL }
		)
	end
	grind(c, at * CFrame.new(0, 1, 0) * CFrame.Angles(rad(86), 0, 0), 18, 52, 20)
	dust(c, at, 5, 3, 3)
end

function forgekin.plant(c: Context)
	sweep(
		c,
		along(c, Vector3.new(-0.8, 0.8, -0.8), Vector3.new(-0.85, -0.3, -0.35), Vector3.new(-0.35, -0.9, 0)),
		6,
		2.4,
		0.28
	)
	nest(c, ground(c, NEST[1].X, NEST[1].Z))
	crack(c, ground(c, NEST[1].X, NEST[1].Z), 4, 3.2, 0.6)
end

-- thin arcs of current that jump up something and are gone
local function current(c: Context, at: CFrame, count: number, wide: number, tall: number, colour: Color3)
	for i = 1, many(c, count) do
		later(c, i * 0.04, function()
			local turn = at * CFrame.Angles(0, between(0, 6.28), 0) * CFrame.new(0, between(0, tall * 0.4), -wide)
			shape(
				c,
				"fx2_bolt",
				turn,
				tall * 0.35,
				turn * CFrame.new(0, tall * 0.3, 0),
				Vector3.new(0.9, tall * 0.5, 1),
				0.16,
				{
					colour = colour,
					clear = 0.05,
				}
			)
		end)
	end
end

function forgekin.crank(c: Context)
	local at = ground(c, NEST[1].X, NEST[1].Z)
	current(c, at, 6, 1.3, 2.4, SPARK)
	local top = at * CFrame.new(0, 3.4, 0)
	Fx.halo(top * CFrame.new(0, 0.4, 0), 1.3, 0.3, SPARK, 0.35, 0.3)
	steam(c, top * CFrame.Angles(rad(80), 0, 0), 3, 16, 1.6)
end

---------------------------------------------------------------- R, Magnet Core

-- scrap out of the ground around him, on its way to the head of the hammer
local function scrap(c: Context, to: () -> Vector3, count: number, far: number)
	for i = 1, many(c, count) do
		local side = between(-1.9, 1.9)
		local from = c.cf * CFrame.new(math.sin(side) * far, between(-2.6, 1), -math.cos(side) * far * 0.9 - 3)
		local name = if i % 3 == 0 then "fx_gear" else "fx_shard"
		local p = Fx.mesh(name, from, between(0.4, 0.8), if i % 4 == 0 then SPARK else STEEL, METAL)
		if p then
			local time = between(0.25, 0.42)
			Debris:AddItem(p, time / c.speed + 0.3)
			follow(c, time, function(t)
				local u = (t / time) ^ 2
				p:PivotTo(CFrame.new(from.Position:Lerp(to(), u)) * CFrame.Angles(t * 16, t * 11, 0))
			end, function()
				p:Destroy()
			end)
		end
	end
end

-- rings that fall shut round the head, one after the other, as long as the pull lasts
function forgekin.attract(c: Context)
	local head = c.tip
	local far = 1 + c.reach
	light(c, head(), SOUTH, 12, 0.5)
	local n = 0
	local next = 0
	local function wave()
		n += 1
		local red = n % 2 == 0
		local tilt = CFrame.Angles(rad(between(-26, 26)), 0, rad(between(-26, 26)))
		Fx.halo(CFrame.new(head()) * tilt, 0.5, 0.75, if red then NORTH else SOUTH, 0.34, 7 * far)
		scrap(c, head, 4, 9 * far)
	end
	c.cleanup(follow(c, 0.4, function(t)
		if t >= next then
			next += 0.085
			wave()
		end
	end))
	-- on the floor the lines of the field, thin, all of them pointing at him
	for i = -2, 2 do
		local out = c.cf * CFrame.Angles(0, rad(i * 34), 0) * CFrame.new(0, -2.8, -9 * far)
		Fx.streaks(out * CFrame.Angles(0, rad(180), 0), if i % 2 == 0 then SOUTH else NORTH, many(c, 3), 2.4)
	end
end

function forgekin.swap(c: Context)
	local at = CFrame.new(c.tip())
	for i, colour in { SOUTH, NORTH } do
		later(c, (i - 1) * 0.07, function()
			-- lying flat round the head, on edge it would be a star right in front of the camera
			Fx.halo(CFrame.new(c.tip()), 1.6, 0.4, colour, 0.22, 0.2)
		end)
	end
	current(c, at * CFrame.new(0, -1, 0), 5, 0.8, 1.6, SILVER)
end

-- everything he collected goes out again in front of the hammer
function forgekin.repel(c: Context)
	local far = 1 + c.reach
	local line = c.cf * CFrame.new(3, -0.2, -6.4)
	local face = line * CFrame.Angles(rad(90), 0, 0)
	shape(
		c,
		"fx2_starburst",
		face,
		0.6,
		face * CFrame.Angles(0, 0.4, 0),
		Vector3.new(3.6, 0.5, 3.6),
		0.2,
		{ colour = WHITE, clear = 0.1 }
	)
	for i = 0, 3 do
		later(c, i * 0.045, function()
			local from = face * CFrame.new(0, -i * 1.5, 0)
			local size = (2.4 + i * 1.1) * far
			Fx.halo(from * CFrame.new(0, -2, 0), size * 0.7, 1, if i % 2 == 0 then NORTH else SOUTH, 0.36, 0.35)
		end)
	end
	for i = 1, many(c, 12) do
		local out = line * CFrame.Angles(rad(between(-10, 22)), rad(between(-32, 32)), 0)
		local to = out * CFrame.new(0, 0, -between(7, 11) * far) * CFrame.Angles(between(-4, 4), between(-4, 4), 0)
		local size = between(0.5, 1)
		local lie = CFrame.Angles(rad(-90), 0, 0)
		shape(c, if i % 3 == 0 then "fx_gear" else "fx_shard", out * lie, size, to * lie, size * 0.6, 0.42, {
			colour = if i % 4 == 0 then SPARK else STEEL,
			material = METAL,
		})
	end
	grind(c, line, 34, 84, 22, 1.2)
	ring(c, ground(c, 1, -6), 8 * far, 0.45, SILVER)
	light(c, line.Position, NORTH, 13, 0.3)
end

---------------------------------------------------------------- C, Iron Plating

function forgekin.cord(c: Context)
	for _, side in { -1, 1 } do
		steam(c, c.cf * CFrame.new(side * 1.1, -0.2, -0.3) * CFrame.Angles(rad(20), rad(-80 * side), 0), 4, 22, 1.8)
	end
	grind(c, CFrame.new(c.hand("left").Position) * c.cf.Rotation * CFrame.Angles(0, rad(80), 0), 8, 24, 30, 0.8)
end

-- where the plates lie on him, seen from his middle, and how big they are
local PLATES: { { any } } = {
	{ Vector3.new(-1.75, 0.95, 0), Vector3.new(1.3, 0.25, 1.4), 24 },
	{ Vector3.new(1.75, 0.95, 0), Vector3.new(1.3, 0.25, 1.4), -24 },
	{ Vector3.new(0, 0.2, -1.05), Vector3.new(1.7, 1.5, 0.2), 0 },
	{ Vector3.new(0, 0, -0.62), Vector3.new(0.9, 1.3, 0.2), 0, "LeftUpperLeg" },
	{ Vector3.new(0, 0, -0.62), Vector3.new(0.9, 1.3, 0.2), 0, "RightUpperLeg" },
	{ Vector3.new(0, 0.3, 1.05), Vector3.new(1.7, 1.5, 0.2), 0 },
}

-- one after the other they fly in, sit down on him and are bolted on when the hammer lands
function forgekin.fold(c: Context)
	for i, plate in PLATES do
		local wearer = c.char:FindFirstChild(plate[4] or "UpperTorso") :: BasePart? or c.root
		local lie = CFrame.Angles(0, 0, rad(plate[3] :: number))
		local home = plate[1] :: Vector3
		local p = Fx.neon(plate[2] :: Vector3, wearer.CFrame, SILVER)
		p.Material, p.Transparency, p.Reflectance = METAL, 1, 0.15
		local start = (i - 1) * 0.045
		Debris:AddItem(p, 3 / c.speed)
		local stop = follow(c, 0.75, function(t)
			local u = math.clamp((t - start) / 0.14, 0, 1)
			local far = (1 - u) ^ 2
			local out = Vector3.new(home.X, home.Y + 0.6, home.Z).Unit * far * 5
			p.Transparency = 1 - u
			p.CFrame = wearer.CFrame * CFrame.new(home + out) * lie * CFrame.Angles(far * 3, far * 4, 0)
		end, function()
			Fx.fade(p, 0.35, { Size = p.Size * 1.12 })
		end)
		c.cleanup(stop)
		later(c, start + 0.14, function()
			if c.mine and p.Parent then
				grind(c, p.CFrame, 4, 16, 90, 0.6)
			end
		end)
	end
end

function forgekin.plated(c: Context)
	local s = 1 + c.reach
	local at = ground(c, 2.5, -0.4)
	clang(c, at, 3)
	local feet = ground(c, 0, 0)
	ring(c, feet, 11 * s, 0.5, SILVER)
	-- a wheel of steel teeth goes up out of the floor round him and sinks back
	local n = 8
	for i = 1, n do
		local out = feet
			* CFrame.Angles(0, rad(i * 360 / n + 22), 0)
			* CFrame.new(0, 0, -5.6 * s)
			* CFrame.Angles(rad(-18), 0, 0)
		later(c, 0.03, function()
			shape(
				c,
				"fx_rock_spike",
				out * CFrame.new(0, -1.5, 0),
				Vector3.new(1.3, 0.4, 0.8),
				out,
				Vector3.new(1.5, 0.9, 0.9),
				0.4,
				{
					colour = STEEL,
					material = METAL,
					wait = 0.12,
				}
			)
		end)
	end
	grind(c, feet * CFrame.new(0, 0.5, 0) * CFrame.Angles(rad(20), 0, 0), 30, 60, 100)
	gears(c, feet, 5, 7, 3, 0.8)
end

---------------------------------------------------------------- X, Worldsplitter

-- the first blow: the crack runs to both sides and a turret stands up at each end
function forgekin.wake(c: Context)
	local at = ground(c, 3.6, -4.2)
	sweep(
		c,
		along(c, Vector3.new(1.5, 0.4, -1.1), Vector3.new(0.45, -0.42, -0.8), Vector3.new(0.1, -0.88, 0.4)),
		7,
		3,
		0.3
	)
	clang(c, at, 4)
	ring(c, at, 8, 0.45)
	for i, spot in NEST do
		later(c, 0.05 + i * 0.05, function()
			nest(c, ground(c, spot.X, spot.Z))
		end)
	end
	for _, spot in NEST do
		local there = ground(c, spot.X, spot.Z).Position
		crack(c, CFrame.lookAt(at.Position:Lerp(there, 0.5), there), (there - at.Position).Magnitude * 0.55, 2, 1.2)
	end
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
	local shade = CFrame.new(floor + UP * 0.12)
	local circle = Fx.mesh("fx2_ring", shade, Vector3.new(7, 1.5, 7), HOT)
	if circle then
		sky.warn = circle
		circle.Transparency = 0.6
		Fx.morph(circle, "fx2_ring", shade, Vector3.new(4.6, 1.5, 4.6), 0.35, whole - 0.35)
	end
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
	ring(c, ground(c, 0, 0), 5, 0.4, SILVER)
	dust(c, ground(c, 0, 0), 4, 2.5, 2.5)
end

function forgekin.worldsplit(c: Context)
	local s = 1 + c.reach
	local mine = ground(c, -4.7, -3.8)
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
	clang(c, mine, 3.6)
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
	local flat = at * CFrame.new(0, 0.3, 0)
	shape(
		c,
		"fx2_starburst",
		flat,
		Vector3.new(3, 1.5, 3),
		flat,
		Vector3.new(7 * s, 0.6, 7 * s),
		0.24,
		{ colour = WHITE, clear = 0.8 }
	)
	for i = 0, 2 do
		later(c, i * 0.08, function()
			ring(c, at, (10 + i * 5) * s, 0.6, if i == 1 then SILVER else SPARK)
		end)
	end
	for i = 1, 7 do
		local out = at * CFrame.Angles(0, rad(i * 360 / 7 + 12), 0) * CFrame.new(0, 0, -8 * s)
		crack(c, out, between(6, 8) * s, 3, 1.3)
	end
	-- the world splits: plates of ground stand up round the hammer
	for i = 0, 6 do
		-- none on his side, he and what he hit stay in sight
		local out = at
			* CFrame.Angles(0, rad((i - 3) * 38 + between(-8, 8)), 0)
			* CFrame.new(0, -0.4, -between(7.5, 10) * s)
		local lean = out * CFrame.Angles(rad(between(18, 34)), 0, 0)
		later(c, between(0, 0.07), function()
			local wide, tall = between(1.8, 2.8), between(1.2, 2)
			shape(
				c,
				"fx_rock_spike",
				lean * CFrame.new(0, -2, 0),
				Vector3.new(wide, 0.3, wide),
				lean,
				Vector3.new(wide, tall, wide),
				0.5,
				{
					colour = IRON,
					material = SLATE,
					wait = 0.75,
				}
			)
		end)
	end
	stones(c, at, 12, 14, 9, 1.6)
	gears(c, at, 8, 12, 8, 1.4)
	grind(c, at * CFrame.new(0, 1, 0) * CFrame.Angles(rad(40), 0, 0), 70, 95, 80, 1.8)
	dust(c, at, 18, 7, 12)
	light(c, at.Position + UP * 3, HOT, 14, 0.5)
end

return forgekin
