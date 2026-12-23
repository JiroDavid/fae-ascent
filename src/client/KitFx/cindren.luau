--!strict
-- the effects of the cindren kit: iron and ember. Data/Kits/cindren.luau names them (fx = "haul") and Casts.luau calls
-- them, for your own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- every blow is built the same way: a stroke that lies exactly where the blade went (bright, gone in a quarter second),
-- iron splinters it breaks into, then what stays on the ground (dark, up to a second). Glow is on small things only.
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local cindren = {}

local rgb = Color3.fromRGB
local EMBER, GOLD, BLOOD = rgb(255, 112, 36), rgb(255, 206, 110), rgb(170, 34, 12)
local HOT = rgb(255, 232, 170)
-- for neon on the ground: the engine turns a plain red or orange there into signal red and yellow
local FLAME = rgb(196, 78, 24)
local CHAR, ASH, COOL = rgb(52, 34, 30), rgb(96, 78, 70), rgb(70, 22, 14)
local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local HEAT = ColorSequence.new({
	ColorSequenceKeypoint.new(0, rgb(255, 226, 150)),
	ColorSequenceKeypoint.new(0.35, EMBER),
	ColorSequenceKeypoint.new(1, BLOOD),
})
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

-- the ground below a point, so a line of fire follows a slope
local function ground(c: Context, at: Vector3): Vector3
	local hit = workspace:Raycast(Vector3.new(at.X, c.floor.Y + 6, at.Z), UP * -14, Fx.groundOnly(c.char))
	return if hit then hit.Position else Vector3.new(at.X, c.floor.Y, at.Z)
end

-- the caster's facing, standing on the ground
local function base(c: Context): CFrame
	return c.cf.Rotation + c.floor
end

type Burst = {
	texture: string?,
	colour: ColorSequence?,
	size: NumberSequence,
	life: number,
	speed: number,
	spread: number?,
	pull: Vector3?,
	drag: number?,
	glow: number?,
	clear: number?,
	face: Enum.NormalId?,
	area: Vector3?,
	inward: boolean?,
	stretched: boolean?,
}

local function emitter(parent: Instance, b: Burst): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = b.texture or Fx.TEX.spark
	e.Color = b.colour or HEAT
	e.Size = b.size
	e.LightEmission, e.LightInfluence = b.glow or 0.8, 0
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, b.clear or 0),
		NumberSequenceKeypoint.new(0.55, (b.clear or 0) + 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(b.life * 0.5, b.life)
	e.Speed = NumberRange.new(b.speed * 0.35, b.speed)
	e.SpreadAngle = Vector2.new(b.spread or 180, b.spread or 180)
	e.Acceleration, e.Drag = b.pull or Vector3.zero, b.drag or 0
	e.EmissionDirection = b.face or Enum.NormalId.Front
	if b.inward then
		e.Shape, e.ShapeInOut = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeInOut.Inward
	end
	if b.stretched then
		e.Orientation = Enum.ParticleOrientation.VelocityParallel
	else
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-90, 90)
	end
	e.TimeScale = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	e.Rate = 0
	e.Parent = parent
	return e
end

local function hidden(at: CFrame, area: Vector3?): Part
	local p = Fx.neon(area or Vector3.one * 0.2, at, EMBER)
	p.Transparency = 1
	return p
end

local function burst(c: Context, at: CFrame, count: number, b: Burst)
	local anchor = hidden(at, b.area)
	emitter(anchor, b):Emit(many(c, count))
	Debris:AddItem(anchor, b.life / c.speed + 0.1)
end

-- glowing grains that fly and fall: they show the weight of the blow
local function embers(c: Context, at: CFrame, count: number, speed: number, spread: number)
	burst(c, at, count, {
		size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.55),
			NumberSequenceKeypoint.new(0.4, 0.32),
			NumberSequenceKeypoint.new(1, 0),
		}),
		life = 0.75,
		speed = speed,
		spread = spread,
		pull = UP * -46,
		drag = 1.5,
	})
end

local function smoke(c: Context, at: Vector3, count: number, size: number, width: number)
	burst(c, CFrame.new(at), count, {
		texture = SMOKE,
		colour = ColorSequence.new(CHAR, ASH),
		size = NumberSequence.new(size * 0.45, size),
		life = 1.1,
		speed = 7,
		spread = 70,
		drag = 2.5,
		glow = 0,
		clear = 0.62,
		face = Enum.NormalId.Top,
		area = Vector3.new(width, 0.2, width),
	})
end

-- one short warm light, small enough to stay on the caster
local function glow(c: Context, at: Vector3, range: number, time: number)
	if not c.mine then
		return
	end
	local anchor = hidden(CFrame.new(at))
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = EMBER, math.min(range, 16), 2.2
	light.Parent = anchor
	TweenService:Create(light, TweenInfo.new(time / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time / c.speed)
end

-- a mesh that appears at one size and ends at another
local function shape(
	name: string,
	from: CFrame,
	small: Vector3 | number,
	to: CFrame,
	big: Vector3 | number,
	colour: Color3,
	clear: number,
	time: number,
	after: number?,
	material: Enum.Material?
): BasePart?
	local p = Fx.mesh(name, from, small, colour, material)
	if p then
		p.Transparency = clear
		-- it opens at once and only then lets go: one curve for both would have it half gone before it is half open
		local real, wait = time / (((workspace:GetAttribute("LabSpeed") :: number?) or 1) :: number), after or 0
		local cf, size = Fx.fit(name, to, big)
		TweenService:Create(
			p,
			TweenInfo.new(real, Enum.EasingStyle.Quart, Enum.EasingDirection.Out, 0, false, wait),
			{ CFrame = cf, Size = size }
		):Play()
		TweenService:Create(
			p,
			TweenInfo.new(real * 0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, wait + real * 0.35),
			{ Transparency = 1 }
		):Play()
		Debris:AddItem(p, real + wait)
	end
	return p
end

-- splinters thrown out of a stroke: black iron and a few hot ones, tumbling and falling
local function splinters(c: Context, at: CFrame, count: number, far: number, size: number)
	for i = 1, many(c, count) do
		local out = at * CFrame.Angles(between(-0.5, 0.5), between(-0.7, 0.7), between(0, 6.28))
		local s = size * between(0.5, 1)
		local hot = i % 3 == 0
		local to = out * CFrame.new(0, 0, -far * between(0.5, 1)) * CFrame.Angles(between(-3, 3), between(-3, 3), 0)
		shape(
			"fx_shard",
			out * CFrame.Angles(-math.pi / 2, 0, 0),
			s,
			to - UP * between(0.5, 2),
			s * 0.35,
			if hot then GOLD else CHAR,
			0,
			between(0.3, 0.5),
			nil,
			if hot then nil else Enum.Material.Slate
		)
	end
end

-- where a stroke lies: -Z is where the blade is on contact, X the way it is going, Y the flat of the arc
type Stroke = { at: Vector3, aim: Vector3, way: Vector3 }

local function plane(c: Context, s: Stroke): CFrame
	local aim = c.cf:VectorToWorldSpace(s.aim).Unit
	local way = c.cf:VectorToWorldSpace(s.way)
	way = (way - aim * way:Dot(aim)).Unit
	return CFrame.fromMatrix(c.cf:PointToWorldSpace(s.at), way, way:Cross(-aim) * -1, -aim)
end

-- the stroke itself: it starts behind the blade, runs on past it and is wiped off. back is how many degrees it reaches back
local function stroke(c: Context, s: Stroke, radius: number, width: number, time: number, back: number?)
	local cf = plane(c, s)
	Fx.slash(cf, {
		radius = radius * (1 + c.reach),
		width = width,
		from = -(back or 100),
		to = 42,
		deep = BLOOD,
		body = EMBER,
		edge = HOT,
		time = time,
	})
	return cf
end

-- a second movement of the same part. It is only started when it is due, or it would cancel the first one
local function sink(c: Context, p: BasePart, wait: number, time: number, goal: { [string]: any })
	later(c, wait, function()
		if p.Parent then
			Fx.fade(p, time, goal)
		end
	end)
end

-- a crack in the ground: burnt stone that stays, with heat in it that cools
local function crack(c: Context, at: CFrame, long: number, wide: number, stay: number)
	local flat = at * CFrame.new(0, 0.06, 0)
	shape(
		"fx_crack",
		flat,
		Vector3.new(wide, 1, long),
		flat,
		Vector3.new(wide, 1, long),
		CHAR,
		0,
		0.5,
		stay / c.speed,
		Enum.Material.Slate
	)
	local hot = Fx.mesh("fx_crack", flat * CFrame.new(0, 0.05, 0), Vector3.new(wide * 0.62, 1, long * 0.72), EMBER)
	if hot then
		hot.Transparency = 0.05
		Fx.fade(hot, 0.7, { Color = COOL }, stay * 0.45)
	end
end

-- a tongue of fire: it shoots out of the ground, licks upwards and is gone
local function tongue(at: Vector3, high: number, time: number)
	local pace = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local anchor = hidden(CFrame.new(at + UP * 0.3), Vector3.new(high * 0.16, 0.2, high * 0.16))
	emitter(anchor, {
		texture = FIRE,
		size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, high * 0.34),
			NumberSequenceKeypoint.new(0.25, high * 0.5),
			NumberSequenceKeypoint.new(1, high * 0.1),
		}),
		life = time * 1.2,
		speed = high * 3.4,
		spread = 7,
		drag = 3,
		glow = 0.55,
		clear = 0.12,
		face = Enum.NormalId.Top,
	}):Emit(9)
	Debris:AddItem(anchor, time * 1.2 / pace + 0.1)
end

-- a feather of fire: it leaves root along way and bends away from over
local function feather(
	root: Vector3,
	way: Vector3,
	over: Vector3,
	long: number,
	wide: number,
	time: number,
	edge: Color3
)
	local bend = long * 0.95
	Fx.slash(CFrame.fromMatrix(root - over * bend, way, (-over):Cross(way), -over), {
		radius = bend,
		width = wide,
		from = 0,
		to = 62,
		deep = BLOOD,
		body = EMBER,
		edge = edge,
		time = time,
		draw = 0.1,
		stay = 0.16,
		lean = 8,
		grow = 0.12,
		travel = UP * 1.4,
	})
end

-- a tooth of rock that breaks out of the ground, stands for a moment and goes back into it
local function spike(c: Context, root: CFrame, wide: number, tall: number, stay: number)
	local rock = Fx.mesh("fx_rock_spike", root, Vector3.new(wide * 0.7, 0.1, wide * 0.7), CHAR, Enum.Material.Slate)
	if rock then
		local cf, size = Fx.fit("fx_rock_spike", root, Vector3.new(wide, tall, wide))
		TweenService:Create(
			rock,
			TweenInfo.new(0.09 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
			{ CFrame = cf, Size = size }
		):Play()
		sink(c, rock, 0.1 + stay, 0.35, { CFrame = cf - UP * 2.5 })
	end
end

local function boulders(c: Context, floor: CFrame, count: number, from: number, out: number, size: number)
	local n = many(c, count)
	for i = 1, n do
		local turn = floor * CFrame.Angles(0, (i + between(-0.3, 0.3)) * 6.28 / n, 0)
		local s = size * between(0.5, 1)
		local start = turn * CFrame.new(0, 0, -from)
		local p = Fx.mesh("fx_boulder", start, s, CHAR, Enum.Material.Slate)
		if p then
			local time, high = between(0.55, 0.8), between(3, 6)
			local spin = Vector3.new(between(-1, 1), between(-1, 1), 0.3).Unit
			local began = os.clock()
			local move: RBXScriptConnection
			move = RunService.PreRender:Connect(function()
				local t = (os.clock() - began) * c.speed / time
				if t >= 1 or not p.Parent then
					move:Disconnect()
					p:Destroy()
					return
				end
				-- up and down again like something heavy, shrinking only at the very end
				local lift = 4 * high * t * (1 - t)
				p:PivotTo((turn * CFrame.new(0, lift, -from - out * t)) * CFrame.fromAxisAngle(spin, t * 7))
				p.Transparency = math.max(0, (t - 0.8) * 5)
			end)
		end
	end
end

local function shock(at: Vector3, size: number, time: number)
	Fx.wave(at, size, BLOOD, EMBER, HOT, time)
	Fx.shockDecal(at, EMBER, size * 0.8, time * 0.9)
end

-- ---------------------------------------------------------------- the body it hits

-- a hot gash across the body, embers torn out of it away from him, and a lick of fire for the heavy ones
function cindren.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAt(at, at + flat) else CFrame.new(at)
	local size = if heavy then 1.45 else 1
	local gash = way * CFrame.new(0, 0.5, 1.3) * CFrame.Angles(0, 0, between(-0.9, 0.9))
	for _, layer in { { 5, 0.42, EMBER, 0.25, 0.24 }, { 4, 0.16, HOT, 0, 0.18 } } :: { { any } } do
		local cut = Fx.neon(Vector3.new(layer[1] * 0.5, layer[2], layer[2]) * size, gash, layer[3])
		local round = Instance.new("SpecialMesh")
		round.MeshType = Enum.MeshType.Sphere
		round.Parent = cut
		cut.Transparency = layer[4]
		Fx.fade(cut, layer[5], { Size = Vector3.new(layer[1], layer[2] * 0.2, layer[2] * 0.2) * size }, 0.03)
	end
	local anchor = hidden(way * CFrame.new(0, 0.4, 0.8) * CFrame.Angles(0.35, 0, 0))
	local grains = emitter(anchor, {
		size = NumberSequence.new(0.42 * size, 0),
		life = 0.5,
		speed = 34 * size,
		spread = 38,
		pull = UP * -52,
		drag = 1.5,
		stretched = true,
	})
	grains.Squash = NumberSequence.new(1.6)
	grains:Emit(if heavy then 16 else 9)
	if heavy then
		emitter(anchor, {
			texture = FIRE,
			size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.3, 2.4),
				NumberSequenceKeypoint.new(1, 0.4),
			}),
			life = 0.38,
			speed = 9,
			spread = 60,
			pull = UP * 14,
			glow = 0.6,
			clear = 0.2,
		}):Emit(7)
	end
	Debris:AddItem(anchor, 0.7 / ((workspace:GetAttribute("LabSpeed") :: number?) or 1))
end

-- ---------------------------------------------------------------- the combo

function cindren.haul(c: Context)
	local cf = stroke(c, {
		at = Vector3.new(0.6, -0.1, -0.9),
		aim = Vector3.new(0.33, -0.33, -0.88),
		way = Vector3.new(-0.12, -0.97, -0.2),
	}, 7.4, 3, 0.26)
	embers(c, cf * CFrame.new(1, 0, -5.5) * CFrame.Angles(0, -0.9, 0), 16, 34, 28)
	later(c, 0.05, function()
		splinters(c, cf * CFrame.new(2, 0, -4.5) * CFrame.Angles(0, -1.1, 0), 5, 5, 0.6)
	end)
end

function cindren.rip(c: Context)
	local cf = stroke(
		c,
		{ at = Vector3.new(0, 0.4, -0.6), aim = Vector3.new(0.34, 0.37, -0.87), way = Vector3.new(0.93, 0.31, 0.17) },
		7.2,
		3,
		0.26
	)
	-- the ground it was dragged through comes up with it
	local floor = base(c)
	embers(c, floor * CFrame.new(-2, 0.4, -4) * CFrame.Angles(0.9, -0.7, 0), 20, 42, 22)
	for i = 0, 3 do
		later(c, i * 0.02, function()
			local root = floor
				* CFrame.new(-3 + i * 1.5, -0.2, -2.6 - i * 1.4)
				* CFrame.Angles(0, -0.8, 0)
				* CFrame.Angles(-0.5, 0, 0)
			spike(c, root, 0.7 + i * 0.12, 0.8 + i * 0.3, 0.22)
		end)
	end
	later(c, 0.05, function()
		splinters(c, cf * CFrame.new(1.5, 0, -5) * CFrame.Angles(0.3, -0.9, 0), 4, 5, 0.6)
	end)
end

function cindren.pierce(c: Context)
	-- no arc here: everything goes through one point ahead of the blade
	local line = c.cf * CFrame.new(1.2, -0.3, -3.6) * CFrame.Angles(-0.05, -0.28, 0) * CFrame.new(0, 0, -2.5)
	local far = 1 + c.reach
	for _, layer in { { 0.8, FLAME, 0.45, 0.26 }, { 0.42, EMBER, 0.2, 0.22 }, { 0.16, HOT, 0, 0.18 } } :: { { any } } do
		local wide, long = layer[1], 12 * far
		local p = Fx.neon(Vector3.new(wide, wide, long), line * CFrame.new(0, 0, -long / 2 + 1.5), layer[2])
		local round = Instance.new("SpecialMesh")
		round.MeshType = Enum.MeshType.Sphere
		round.Parent = p
		p.Transparency = layer[3]
		Fx.fade(p, layer[4], {
			CFrame = line * CFrame.new(0, 0, -long * 0.75),
			Size = Vector3.new(wide * 0.1, wide * 0.1, long * 0.6),
		}, 0.05)
	end
	-- the air it went through burns in a ring round the blade
	for i = 0, 1 do
		later(c, i * 0.04, function()
			Fx.slash(line * CFrame.new(0, 0, -2.6 - i * 2.8) * CFrame.Angles(math.pi / 2, 0, 0), {
				radius = 2.9 - i * 0.7,
				width = 0.8,
				from = 40 + i * 150,
				to = 330 + i * 150,
				deep = BLOOD,
				body = EMBER,
				edge = HOT,
				time = 0.26,
				lean = 60,
				open = 0.45,
			})
		end)
	end
	burst(c, line * CFrame.new(0, 0, -3), 10, {
		texture = FIRE,
		size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.8),
			NumberSequenceKeypoint.new(0.3, 1.8),
			NumberSequenceKeypoint.new(1, 0.3),
		}),
		life = 0.32,
		speed = 34,
		spread = 7,
		drag = 3,
		glow = 0.6,
		clear = 0.15,
	})
	embers(c, line * CFrame.new(0, 0, -5), 14, 60, 9)
end

function cindren.wheel(c: Context)
	if c.index <= 1 then
		local cf = stroke(c, {
			at = Vector3.new(0.5, -0.7, -0.4),
			aim = Vector3.new(0.74, 0.27, -0.61),
			way = Vector3.new(-0.36, 0.04, -0.93),
		}, 7.2, 2.6, 0.24)
		embers(c, cf * CFrame.new(1, 0, -5.5) * CFrame.Angles(0, -1.2, 0), 10, 34, 20)
		return
	end
	-- the second time round the whole wheel burns, a hand above the ground
	local floor = base(c) * CFrame.new(0.5, 0, -0.5)
	local size = 7.6 * (1 + c.reach)
	-- two arcs chase each other round him, low, so the fight stays in sight
	for i = 0, 1 do
		Fx.slash(floor * CFrame.new(0, 1.3 + i * 0.4, 0), {
			radius = size * (1 - i * 0.12),
			width = 1.9 - i * 0.5,
			from = 150 - i * 175,
			to = -20 - i * 165,
			deep = BLOOD,
			body = EMBER,
			edge = HOT,
			time = 0.34,
			lean = 40,
		})
	end
	for i = 1, many(c, 8) do
		local out = floor * CFrame.Angles(0, i * 0.785, 0) * CFrame.new(0, 0.1, -size * 0.92)
		later(c, i * 0.012, function()
			tongue(out.Position, between(1.6, 2.4), 0.34)
		end)
	end
	smoke(c, c.floor, 8, 4, 8)
	embers(c, floor * CFrame.new(-2, 0.8, -5) * CFrame.Angles(0.2, 1.2, 0), 18, 46, 24)
end

function cindren.fell(c: Context)
	stroke(c, {
		at = Vector3.new(0.8, 0.2, -0.9),
		aim = Vector3.new(0.34, -0.34, -0.88),
		way = Vector3.new(0.1, -0.95, 0.04),
	}, 7.8, 3.4, 0.28)
	local floor = base(c)
	local hit = floor * CFrame.new(3.3, 0, -6.8) * CFrame.Angles(0, -0.35, 0)
	shock(hit.Position, 7 * (1 + c.reach), 0.38)
	crack(c, hit * CFrame.new(0, 0, -2.5), 5.5, 2.6, 0.7)
	crack(c, hit * CFrame.Angles(0, 0.75, 0) * CFrame.new(0, 0, -1.5), 2.6, 1.4, 0.5)
	crack(c, hit * CFrame.Angles(0, -0.8, 0) * CFrame.new(0, 0, -1.5), 2.8, 1.4, 0.5)
	boulders(c, hit, 7, 1, 4.5, 0.85)
	for i = 1, 3 do
		later(c, 0.03 + i * 0.045, function()
			tongue((hit * CFrame.new(between(-0.6, 0.6), 0, -i * 2.2)).Position, 2.2 + i * 0.8, 0.4)
		end)
	end
	later(c, 0.05, function()
		smoke(c, hit.Position, 10, 5, 5)
	end)
	embers(c, hit * CFrame.new(0, 0.5, 0) * CFrame.Angles(1.1, 0, 0), 26, 52, 42)
	glow(c, hit.Position + UP * 3, 14, 0.3)
end

-- ---------------------------------------------------------------- Q, Ember Cleave

function cindren.stoke(c: Context)
	Fx.lightBlade(c.char, true)
	c.cleanup(function()
		Fx.lightBlade(c.char, false)
	end)
end

function cindren.quench(c: Context)
	Fx.lightBlade(c.char, false)
end

function cindren.cleave(c: Context)
	local s =
		{ at = Vector3.new(0, -0.3, -0.4), aim = Vector3.new(0.68, 0.19, -0.70), way = Vector3.new(0.93, -0.05, 0.37) }
	local cf = stroke(c, s, 9, 4.2, 0.32)
	later(c, 0.04, function()
		splinters(c, cf * CFrame.new(3, 0, -6) * CFrame.Angles(0, -1.1, 0), 7, 7, 0.8)
	end)
	-- a second, lower wave rolls out to the edge of the hit, and the ground catches fire behind it from left to right
	local floor = base(c)
	local reach = c.move.range * (1 + c.reach)
	Fx.slash(floor * CFrame.new(0, 0.6, 0), {
		radius = reach * 0.9,
		width = 1.6,
		from = -85,
		to = 85,
		deep = BLOOD,
		body = BLOOD,
		edge = EMBER,
		time = 0.4,
		clear = 0.15,
		grow = 0.1,
		lean = 50,
	})
	local n = many(c, 13)
	for i = 0, n - 1 do
		local x = i / (n - 1)
		later(c, 0.02 + x * 0.13, function()
			local out = floor * CFrame.Angles(0, math.rad(80 - 160 * x), 0)
			local at = ground(c, (out * CFrame.new(0, 0, -reach * 0.86)).Position)
			tongue(at, between(2.4, 3.6), between(0.42, 0.6))
			if i % 3 == 1 then
				crack(c, CFrame.new(at) * out.Rotation * CFrame.new(0, 0, 1.2), 1.9, 1.1, 0.5)
			end
		end)
	end
	embers(c, cf * CFrame.new(2, 0, -6) * CFrame.Angles(0, -0.9, 0), 26, 52, 24)
	glow(c, (c.cf * CFrame.new(0, 0, -5)).Position, 16, 0.3)
end

-- ---------------------------------------------------------------- E, Furnace Road

-- the tip ploughs the ground on its way round: a groove that glows and a spray of sparks behind it
function cindren.plough(c: Context)
	local live = true
	c.cleanup(function()
		live = false
	end)
	local last = c.tip()
	for i = 1, 13 do
		later(c, i * 0.0167, function()
			if not live then
				return
			end
			local tip = c.tip()
			local gone = tip - last
			if gone.Magnitude < 0.25 or tip.Y > c.floor.Y + 1.2 then
				return
			end
			local a, b = Vector3.new(last.X, c.floor.Y + 0.08, last.Z), Vector3.new(tip.X, c.floor.Y + 0.08, tip.Z)
			local long = (b - a).Magnitude
			if long > 0.1 then
				local groove = Fx.neon(Vector3.new(0.32, 0.08, long + 0.1), CFrame.lookAt((a + b) / 2, b), FLAME)
				Fx.fade(groove, 0.6, { Color = COOL, Size = Vector3.new(0.1, 0.06, long) }, 0.35)
				if i % 2 == 0 then
					embers(c, CFrame.lookAt(b + UP * 0.2, b + UP * 0.9 - gone.Unit), 6, 34, 20)
				end
			end
			last = tip
		end)
	end
end

function cindren.furnace(c: Context)
	local cf = stroke(c, {
		at = Vector3.new(0.3, 0.1, -0.6),
		aim = Vector3.new(0.84, 0.27, -0.47),
		way = Vector3.new(0.01, 0.96, -0.27),
	}, 7.6, 3.4, 0.3)
	embers(c, cf * CFrame.new(0, 0, -5), 14, 44, 24)
	local floor = base(c)
	local move = c.move.shape
	local long = (if move and move.kind == "line" then move.front else c.move.range) * (1 + c.reach)
	local steps = if c.mine then 9 else 6
	for i = 1, steps do
		local x = i / steps
		later(c, 0.02 + x * 0.26, function()
			-- every eruption is bigger than the one before it and leans on along the road
			local side = if i % 2 == 0 then 1 else -1
			local at = ground(c, (floor * CFrame.new(side * between(0.4, 1.4), 0, -3 - (long - 5) * x)).Position)
			local here = CFrame.new(at) * floor.Rotation
			local big = 0.7 + 0.7 * x
			crack(c, here * CFrame.Angles(0, between(-0.4, 0.4), 0), 2.6 * big, 2 * big, 0.75)
			for k = -1, 1, 2 do
				local root = here
					* CFrame.new(k * between(2.2, 3.4) * big, -0.3, between(-0.8, 0.8))
					* CFrame.Angles(-0.35, 0, -k * between(0.25, 0.5))
				local tall = between(1, 1.5) * big
				spike(c, root, 1.35 * big, tall, 0.6 + between(0, 0.2))
			end
			tongue(at, 3.4 * big, 0.45)
			if i % 2 == 1 then
				embers(c, here * CFrame.Angles(1.2, 0, 0), 9, 46 * big, 28)
			end
			if i == steps then
				tongue(at, 7.5, 0.55)
				shock(at, 6 * (1 + c.reach), 0.4)
				boulders(c, here, 6, 1, 4, 0.8)
				smoke(c, at, 9, 6, 5)
				glow(c, at + UP * 3, 16, 0.35)
			end
		end)
	end
end

-- ---------------------------------------------------------------- R, Phoenix Breath

-- kneeling: embers are drawn in to the blade
function cindren.kindle(c: Context)
	Fx.lightBlade(c.char, true)
	local floor = base(c) * CFrame.new(0, 0.12, 0)
	local ring = Fx.mesh("fx_rune_circle", floor, 1, FLAME)
	if ring then
		ring.Transparency = 0.55
		local cf, size = Fx.fit("fx_rune_circle", floor * CFrame.Angles(0, 1.6, 0), Vector3.new(4, 1, 4))
		TweenService:Create(
			ring,
			TweenInfo.new(0.36 / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ CFrame = cf, Size = size, Color = EMBER }
		):Play()
		Fx.fade(ring, 0.3, {}, 0.36)
	end
	burst(c, c.cf * CFrame.new(0, 0, -1.4), 26, {
		size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(1, 0.5) }),
		life = 0.4,
		speed = 13,
		spread = 0,
		area = Vector3.one * 9,
		inward = true,
	})
	c.cleanup(function()
		Fx.lightBlade(c.char, false)
		if ring then
			ring:Destroy()
		end
	end)
end

function cindren.phoenix(c: Context)
	local floor = base(c)
	local reach = c.move.range * (1 + c.reach)
	shock(c.floor, reach, 0.45)
	-- wings: feathers of fire open behind the shoulders, the longest ones on top, and ride up with the body
	local back = c.cf * CFrame.new(0, 0.9, 0.7)
	local n = if c.mine then 6 else 4
	for side = -1, 1, 2 do
		for i = 1, n do
			local x = (i - 1) / (n - 1)
			later(c, x * 0.05, function()
				-- a feather leaves the shoulder upwards and bends over outwards
				local lift, long = math.rad(88 - 92 * x), 6.6 - 3.4 * x
				local way = back:VectorToWorldSpace(Vector3.new(side * math.cos(lift), math.sin(lift), 0.12))
				local over = back:VectorToWorldSpace(Vector3.new(-side * math.sin(lift), math.cos(lift), 0))
				local root = back:PointToWorldSpace(Vector3.new(side * 0.45, 0.3 - 0.5 * x, 0))
				feather(root, way, over, long, 1.5 - 0.5 * x, 0.62, if i % 2 == 1 then HOT else GOLD)
			end)
		end
	end
	for i = 1, many(c, 12) do
		later(c, 0.05 + (i % 3) * 0.04, function()
			local out = floor * CFrame.Angles(0, i * 0.5236, 0) * CFrame.new(0, 0, -reach * between(0.6, 0.92))
			tongue(ground(c, out.Position), between(2.4, 3.8), 0.5)
		end)
	end
	-- what heals: gold grains that rise into the caster while the fire goes out
	later(c, 0.12, function()
		local anchor = hidden(c.cf, Vector3.new(4, 0.5, 4))
		anchor.Anchored, anchor.Massless = false, true
		local weld = Instance.new("WeldConstraint")
		anchor.CFrame = c.root.CFrame * CFrame.new(0, -2.5, 0)
		weld.Part0, weld.Part1, weld.Parent = anchor, c.root, anchor
		emitter(anchor, {
			colour = ColorSequence.new(rgb(255, 236, 176), GOLD),
			size = NumberSequence.new(0.42, 0),
			life = 0.9,
			speed = 9,
			spread = 8,
			face = Enum.NormalId.Top,
		}):Emit(many(c, 22))
		Debris:AddItem(anchor, 1 / c.speed)
	end)
	embers(c, floor * CFrame.new(0, 1, 0) * CFrame.Angles(math.pi / 2, 0, 0), 26, 50, 70)
	glow(c, c.cf.Position + UP * 2, 16, 0.4)
end

function cindren.alight(c: Context)
	Fx.lightBlade(c.char, false)
	shock(c.floor, 4, 0.3)
	smoke(c, c.floor, 5, 3, 3)
end

-- ---------------------------------------------------------------- C, Cinderfall

function cindren.spring(c: Context)
	shock(c.floor, 5, 0.3)
	smoke(c, c.floor, 8, 5, 4)
	boulders(c, base(c), 5, 1.2, 2.5, 0.55)
	Fx.lightBlade(c.char, true)
	c.cleanup(function()
		Fx.lightBlade(c.char, false)
	end)
end

-- the somersault: the blade draws a burning wheel in the air
function cindren.somersault(c: Context)
	local at = c.cf * CFrame.new(1, 4.6, 0) * CFrame.Angles(0, 0, math.pi / 2)
	for i = 0, 1 do
		Fx.slash(at, {
			radius = 6.4 - i * 0.6,
			width = 1.7,
			from = i * 180,
			to = i * 180 + 165,
			deep = BLOOD,
			body = EMBER,
			edge = HOT,
			time = 0.34,
			draw = 0.12,
		})
	end
end

-- the breath at the top: one glint on the point of the sword, and the place it is going to
function cindren.glint(c: Context)
	Fx.flare(c.tip(), GOLD, 3.4, 0.22)
	local floor = base(c) * CFrame.new(0, 0.12, -4)
	local mark = Fx.mesh("fx_rune_circle", floor, 1.5, FLAME)
	if mark then
		mark.Transparency = 0.5
		local cf, size = Fx.fit("fx_rune_circle", floor * CFrame.Angles(0, 0.7, 0), Vector3.new(5, 1, 5))
		TweenService:Create(mark, TweenInfo.new(0.22 / c.speed), { CFrame = cf, Size = size }):Play()
		Fx.fade(mark, 0.1, {}, 0.22)
	end
end

function cindren.plunge(c: Context)
	-- the line it came down on
	for _, layer in { { 1.1, EMBER, 0.2, 0.28 }, { 0.45, GOLD, 0, 0.18 } } :: { { any } } do
		local fall = Fx.neon(
			Vector3.new(layer[1], 11, layer[1]),
			c.cf * CFrame.new(1.6, 3.2, -1.7) * CFrame.Angles(0.06, 0, 0),
			layer[2]
		)
		fall.Transparency = layer[3]
		Fx.fade(fall, layer[4], { Size = Vector3.new(0.05, 13, 0.05) })
	end
	local floor = base(c) * CFrame.new(0, 0, -4)
	local reach = c.move.range * (1 + c.reach)
	shock(floor.Position, reach * 0.95, 0.45)
	for i = 1, 5 do
		local turn = floor * CFrame.Angles(0, i * 1.257 + 0.3, 0)
		crack(c, turn * CFrame.new(0, 0, -3.6), 4.2, 1.7, 0.85)
	end
	boulders(c, floor, 11, 1.5, 6, 1.1)
	-- two rings of runes burn in the ground, the outer one a moment later
	for i, r in { 0.42, 0.8 } do
		later(c, (i - 1) * 0.08, function()
			local flat = floor * CFrame.new(0, 0.14 + i * 0.03, 0)
			local ring = Fx.mesh("fx_rune_circle", flat, reach * r * 0.6, if i == 1 then EMBER else FLAME)
			if ring then
				ring.Transparency = if i == 1 then 0.5 else 0.6
				local cf, size = Fx.fit(
					"fx_rune_circle",
					flat * CFrame.Angles(0, if i == 1 then 0.6 else -0.4, 0),
					Vector3.new(reach * r, 1, reach * r)
				)
				TweenService:Create(
					ring,
					TweenInfo.new(0.16 / c.speed, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
					{ CFrame = cf, Size = size }
				):Play()
				Fx.fade(ring, 0.6, { Color = COOL }, 0.45)
			end
		end)
	end
	-- fire bursts out of the middle, then all along the edge
	tongue(floor.Position, 8, 0.4)
	for i = 1, many(c, 12) do
		later(c, 0.1 + (i % 4) * 0.025, function()
			local out = floor * CFrame.Angles(0, i * 0.5236, 0) * CFrame.new(0, 0, -reach * 0.8)
			tongue(ground(c, out.Position), between(2.6, 4.2), 0.5)
		end)
	end
	later(c, 0.05, function()
		smoke(c, floor.Position, 14, 8, 8)
	end)
	embers(c, floor * CFrame.new(0, 0.5, 0) * CFrame.Angles(math.pi / 2, 0, 0), 40, 62, 60)
	glow(c, floor.Position + UP * 4, 16, 0.4)
end

-- ---------------------------------------------------------------- X, Falling Sun

-- at is where it hangs, place the ground it was called down on: turning round does not move either
type Sun = { body: Model, at: Vector3, place: CFrame, stop: () -> () }
-- the sun a caster has in the sky: it is lit by one hit and brought down by the next
local suns: { [Model]: Sun } = setmetatable({}, { __mode = "k" }) :: any

local function under(c: Context): CFrame
	local shape_ = c.move.shape
	local ahead = if shape_ and shape_.kind == "sphere" then shape_.ahead or 0 else 0
	return c.cf.Rotation + ground(c, (c.cf * CFrame.new(0, 0, -ahead)).Position)
end

-- the rising turn leaves a staircase of strokes
function cindren.spiral(c: Context)
	Fx.lightBlade(c.char, true)
	c.cleanup(function()
		Fx.lightBlade(c.char, false)
	end)
	shock(c.floor, 6, 0.4)
	smoke(c, c.floor, 8, 5, 5)
	for i = 0, 4 do
		later(c, i * 0.075, function()
			local at = c.root.CFrame
				* CFrame.new(0, -1.6 + i * 0.95, 0)
				* CFrame.Angles(0, math.rad(110 - i * 88), 0)
				* CFrame.Angles(0.12, 0, 0)
			Fx.slash(at, {
				radius = 6,
				width = 1.5,
				from = 60,
				to = -100,
				deep = BLOOD,
				body = EMBER,
				edge = HOT,
				time = 0.34,
				draw = 0.08,
				travel = UP * 0.8,
			})
		end)
	end
end

function cindren.ignite(c: Context)
	-- the blow goes straight up
	local tip = c.tip()
	Fx.flare(tip, GOLD, 6, 0.25)
	local place = under(c)
	local high = place.Position + UP * 18
	local beam = Fx.neon(Vector3.new(0.5, 0.5, (high - tip).Magnitude), CFrame.lookAt((tip + high) / 2, high), GOLD)
	beam.Transparency = 0.1
	Fx.fade(beam, 0.22, { Size = Vector3.new(0.05, 0.05, (high - tip).Magnitude), Color = EMBER })

	local old = suns[c.char]
	if old then
		old.stop()
	end
	local body = Instance.new("Model")
	body.Name = "FallingSun"
	-- a dark crust with fire in its cracks; a ball of plain light would bleach the sky and hide its own shape
	local crust = Fx.mesh("fx3_meteor", CFrame.new(high), 0.6, rgb(66, 32, 22), Enum.Material.Slate)
		or Fx.neon(Vector3.one * 1.2, CFrame.new(high), rgb(66, 32, 22), Enum.PartType.Ball)
	local veins = Fx.mesh("fx3_meteor_veins", CFrame.new(high), 0.6, GOLD)
	local halo = Fx.mesh("fx_ring", CFrame.new(high), 0.8, EMBER)
	for _, p in { crust :: any, veins :: any, halo :: any } do
		if p then
			p.Parent = body
		end
	end
	body.Parent = workspace
	local licks = emitter(crust, {
		texture = FIRE,
		size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 2.2),
			NumberSequenceKeypoint.new(0.4, 3.4),
			NumberSequenceKeypoint.new(1, 0.6),
		}),
		life = 0.55,
		speed = 5,
		glow = 0.5,
		clear = 0.35,
	})
	licks.Rate = many(c, 60)

	-- heat gathers in it until it is as wide as a house
	local began, size = os.clock(), 0.6
	local full = 5.2 * (1 + c.reach * 0.5)
	local crustSize = crust.Size / 0.6
	local veinSize = if veins then veins.Size / 0.6 else Vector3.one
	local sun: Sun
	local swell: RBXScriptConnection
	swell = RunService.PreRender:Connect(function()
		local t = (os.clock() - began) * c.speed
		local x = math.min(t / 0.75, 1)
		size = 0.6 + (full - 0.6) * (1 - (1 - x) ^ 3) + math.sin(t * 11) * 0.06
		local cf = CFrame.new(sun.at) * CFrame.Angles(t * 0.5, t * 0.8, 0)
		crust.Size = crustSize * size
		crust:PivotTo(cf)
		if veins then
			veins.Size = veinSize * size * 1.015
			veins:PivotTo(cf)
		end
		if halo then
			-- a ring of the sun's own light runs outward again and again
			local r = (t * 1.1) % 1
			halo.Size = Vector3.new(size * (2.2 + r * 1.6), 0.12, size * (2.2 + r * 1.6))
			halo.CFrame = CFrame.new(sun.at) * CFrame.Angles(0.35, 0, 0.2)
			halo.Transparency = 0.35 + 0.65 * r
		end
	end)
	local landed = false
	sun = {
		body = body,
		at = high,
		place = place,
		stop = function()
			if landed then
				return
			end
			landed = true
			swell:Disconnect()
			body:Destroy()
			if suns[c.char] == sun then
				suns[c.char] = nil
			end
		end,
	}
	suns[c.char] = sun
	c.cleanup(sun.stop)

	-- everybody can see where it is going to come down
	local flat = place * CFrame.new(0, 0.12, 0)
	local reach = c.move.range * (1 + c.reach)
	for i, r in { 0.95, 0.5 } do
		local mark = Fx.mesh("fx_rune_circle", flat * CFrame.new(0, i * 0.03, 0), reach * r * 0.3, FLAME)
		if mark then
			mark.Transparency = 0.6
			local cf, wide = Fx.fit(
				"fx_rune_circle",
				flat * CFrame.new(0, i * 0.03, 0) * CFrame.Angles(0, if i == 1 then 1.2 else -1.6, 0),
				Vector3.new(reach * r, 1, reach * r)
			)
			TweenService:Create(
				mark,
				TweenInfo.new(0.9 / c.speed, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
				{ CFrame = cf, Size = wide }
			):Play()
			Fx.fade(mark, 0.25, { Color = EMBER }, 0.95)
			c.cleanup(function()
				mark:Destroy()
			end)
		end
	end
	shock(place.Position, reach * 0.8, 0.5)
end

-- the blade comes down and the sun with it
function cindren.sunfall(c: Context)
	local sun = suns[c.char]
	if not sun then
		return
	end
	local place, high = sun.place, sun.at
	local tail = Fx.mesh("fx3_meteor_tail", CFrame.lookAt(high, place.Position), 5, FLAME)
	if tail then
		tail.Transparency = 0.45
		tail.Parent = sun.body
	end
	local began = os.clock()
	local fall: RBXScriptConnection
	fall = RunService.PreRender:Connect(function()
		if not sun.body.Parent then
			fall:Disconnect()
			return
		end
		-- hangs for the first half and is there with the blade
		local x = math.min((os.clock() - began) * c.speed / 0.433, 1) ^ 3.2
		sun.at = high - UP * (high.Y - place.Y - 2) * x
		if tail then
			tail:PivotTo(CFrame.lookAt(sun.at, sun.at - UP, place.LookVector))
			tail.Transparency = 0.9 - 0.5 * x
		end
	end)
end

function cindren.sunbreak(c: Context)
	stroke(c, {
		at = Vector3.new(0.9, 0.3, -0.9),
		aim = Vector3.new(0.36, -0.37, -0.86),
		way = Vector3.new(0.1, -0.96, 0.17),
	}, 8, 3.6, 0.3)
	local sun = suns[c.char]
	local place = if sun then sun.place else under(c)
	if sun then
		sun.stop()
	end
	local at = place.Position
	local reach = c.move.range * (1 + c.reach)

	-- it breaks open: one hot core for a moment, then black pieces of crust
	local core = Fx.neon(Vector3.one * 5, CFrame.new(at + UP * 1.5), GOLD, Enum.PartType.Ball)
	core.Transparency = 0.1
	Fx.fade(core, 0.2, { Size = Vector3.one * 10, Color = EMBER })
	boulders(c, place, 16, 2, 10, 1.7)
	shock(at, reach * 0.95, 0.55)
	later(c, 0.09, function()
		shock(at, reach * 0.6, 0.45)
	end)
	for i = 1, 7 do
		crack(c, place * CFrame.Angles(0, i * 0.898, 0) * CFrame.new(0, 0, -6), 6.4, 2.4, 1.6)
	end
	-- the fire it was made of stands up in one pillar and opens like a flower
	tongue(at, 15, 0.7)
	later(c, 0.05, function()
		for i = 1, many(c, 8) do
			local out = (place * CFrame.Angles(0, i * 6.28 / many(c, 8) + 0.3, 0)).LookVector
			local way = (UP * 1.5 + out).Unit
			local over = (UP - out * 1.5).Unit
			feather(at + out * 1.5 + UP * 0.5, way, over, 11, 2.4, 0.6, if i % 2 == 0 then HOT else GOLD)
		end
	end)
	-- a crown of fire that opens outward in three steps
	for ring = 1, 3 do
		later(c, 0.04 + ring * 0.055, function()
			local n = many(c, 3 + ring * 2)
			for i = 1, n do
				local out = place
					* CFrame.Angles(0, (i + ring * 0.5) * 6.28 / n, 0)
					* CFrame.new(0, 0, -reach * (0.16 + ring * 0.24))
				tongue(ground(c, out.Position), (8.5 - ring * 1.8) * between(0.8, 1.1), 0.55)
			end
		end)
	end
	later(c, 0.06, function()
		smoke(c, at, 22, 11, 14)
	end)
	embers(c, place * CFrame.new(0, 1, 0) * CFrame.Angles(math.pi / 2, 0, 0), 70, 85, 65)
	splinters(c, c.cf * CFrame.new(0, -1.5, -5) * CFrame.Angles(0.5, 0, 0), 6, 7, 0.8)
	glow(c, at + UP * 5, 16, 0.5)

	-- the crater keeps burning as long as it hurts: this is the burnt ground, StatusFx draws its flames
	local linger = c.move.linger
	if not linger then
		return
	end
	local wide = linger.radius or 16
	local floor = place * CFrame.new(0, 0.05, 0)
	local scorch = Fx.mesh("fx_crack", floor, Vector3.new(wide * 0.9, 1, wide * 0.9), CHAR, Enum.Material.Slate)
	if scorch then
		Fx.fade(scorch, 1, {}, linger.time)
	end
	-- it flares up with every tick of the damage
	for tick = 1, math.floor(linger.time / linger.every + 1e-6) do
		later(c, tick * linger.every, function()
			for _ = 1, many(c, 4) do
				local out = place * CFrame.Angles(0, between(0, 6.28), 0) * CFrame.new(0, 0, -wide * between(0.2, 0.85))
				tongue(ground(c, out.Position), between(2, 3.2), 0.5)
			end
		end)
	end
end

return cindren
