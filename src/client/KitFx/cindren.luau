--!strict
-- the effects of the cindren kit: iron and ember. Data/Kits/cindren.luau names them (fx = "haul") and Casts.luau calls
-- them, for your own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- every blow is built the same way: fx "reap" watches the drawn blade from a few frames before contact, the contact fx
-- lays a wide layered slash along that way (docs/combat/SLASHFX.md) and lets it run a few frames on. Nothing is left
-- after 0.3 s but the sun and the crater of Falling Sun.
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Imbue = require(Shared.Rules.Imbue)
local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
local SlashFx = require(Client:WaitForChild("SlashFx"))
type Context = FxContext.Context

local cindren = {}

-- the fx of the plain blows also have something to show with a wooden or iron sword. Casts has to ask for this: today it
-- calls no fx at all for a plain weapon
cindren.plain =
	{ reap = true, haul = true, rip = true, pierce = true, wheel = true, fell = true, air1 = true, air2 = true }

local rgb = Color3.fromRGB
local EMBER, GOLD, BLOOD = rgb(255, 112, 36), rgb(255, 206, 110), rgb(170, 34, 12)
local HOT = rgb(255, 232, 170)
-- for neon on the ground: the engine turns a plain red or orange there into signal red and yellow
local FLAME = rgb(196, 78, 24)
local CHAR, ASH = rgb(52, 34, 30), rgb(112, 96, 86)
local BURNT = rgb(22, 15, 13)
local HEAT = ColorSequence.new({
	ColorSequenceKeypoint.new(0, rgb(255, 226, 150)),
	ColorSequenceKeypoint.new(0.35, EMBER),
	ColorSequenceKeypoint.new(1, BLOOD),
})
local UP = Vector3.yAxis
local WEIGHT = SlashFx.weight("greatsword", "cindren")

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

-- abilities are always fire, the plain blows only when the weapon has it
local function isPlain(c: Context): boolean
	return Imbue.plain(c.char:GetAttribute("Make"), c.move)
end

local function look(c: Context, time: number?): SlashFx.Look
	return { race = "cindren", weight = WEIGHT, plain = isPlain(c), time = time }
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

-- ---------------------------------------------------------------- the drawn blade

-- the tip as it is drawn, frame after frame, with the way from the hand to it. seen says when to stop
local function follow(
	c: Context,
	limit: number,
	seen: (places: { Vector3 }, out: { Vector3 }, over: boolean) -> boolean
)
	local places: { Vector3 }, out: { Vector3 } = {}, {}
	local passed = 0
	local link: RBXScriptConnection? = nil
	local function stop()
		if link then
			link:Disconnect()
			link = nil
		end
	end
	local function look_()
		local tip = c.tip()
		local last = places[#places]
		if last and (tip - last).Magnitude < 0.3 then
			return
		end
		local way = tip - c.hand().Position
		table.insert(places, tip)
		table.insert(out, if way.Magnitude > 1e-3 then way.Unit else UP)
	end
	look_()
	link = RunService.PreRender:Connect(function(dt: number)
		passed += dt * c.speed
		look_()
		local over = passed >= limit
		if seen(places, out, over) or over then
			stop()
		end
	end)
	c.cleanup(stop)
	return places, out, stop
end

type Reap = { places: { Vector3 }, out: { Vector3 }, stop: () -> () }
local reaps: { [Model]: Reap } = setmetatable({}, { __mode = "k" }) :: any

-- a few frames before contact: start watching
function cindren.reap(c: Context)
	local old = reaps[c.char]
	if old then
		old.stop()
	end
	local places, out, stop = follow(c, 0.25, function(at, way)
		if #at > 12 then
			table.remove(at, 1)
			table.remove(way, 1)
		end
		return false
	end)
	reaps[c.char] = { places = places, out = out, stop = stop }
end

-- on contact: the wide slash along the way the blade came, brightest now, then the few frames it goes on
local function wake(c: Context, width: number): Vector3
	local tip = c.tip()
	local reap = reaps[c.char]
	reaps[c.char] = nil
	local way = Vector3.zero
	if reap then
		reap.stop()
		local places, out = reap.places, reap.out
		local last = places[#places]
		if not last or (tip - last).Magnitude >= 0.3 then
			table.insert(places, tip)
			table.insert(out, (tip - c.hand().Position).Unit)
		end
		SlashFx.path(places, out, width, look(c, 0.28))
		if #places >= 2 then
			way = places[#places] - places[#places - 1]
		end
	end
	local done = false
	follow(c, 0.1, function(at, out, over)
		if done or (#at < 4 and not over) then
			return false
		end
		done = true
		SlashFx.path(at, out, width * 0.75, look(c, 0.18))
		return true
	end)
	return if way.Magnitude > 0.05 then way.Unit else c.cf.LookVector
end

-- a long turn drawn in pieces while it goes
local function whirl(c: Context, time: number, width: number)
	follow(c, time, function(at, out, over)
		if #at >= 5 or (over and #at >= 2) then
			-- the slash reads its list every frame, and this one is emptied for the next piece
			SlashFx.path(table.clone(at), table.clone(out), width, look(c, 0.22))
			local tip, way = at[#at], out[#out]
			table.clear(at)
			table.clear(out)
			at[1], out[1] = tip, way
		end
		return false
	end)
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
			NumberSequenceKeypoint.new(0, 0.5),
			NumberSequenceKeypoint.new(0.4, 0.3),
			NumberSequenceKeypoint.new(1, 0),
		}),
		life = 0.28,
		speed = speed,
		spread = spread,
		pull = UP * -46,
		drag = 1.5,
		stretched = true,
	})
end

-- one short warm light, small enough to stay on the caster
local function glow(c: Context, at: Vector3)
	if not c.mine then
		return
	end
	local anchor = hidden(CFrame.new(at))
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = EMBER, 10, 1.8
	light.Parent = anchor
	TweenService:Create(light, TweenInfo.new(0.22 / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, 0.25 / c.speed)
end

local function dust(c: Context, at: Vector3, size: number, count: number)
	Fx.dust(at, size, ASH, 0.24, many(c, count))
end

-- a tongue of fire: it shoots out of the ground, licks upwards and is gone
local function tongue(at: Vector3, high: number)
	Fx.flames(at, high * between(0.9, 1.1), 0.19, if high > 5 then 4 else 2, high * 0.55)
end

-- where the blade meets the ground: it splits, stones jump and dust rolls off; fire only with a sword that has it
local function split(c: Context, at: Vector3, size: number)
	SlashFx.crack(at, size, look(c))
	dust(c, at, size, 8)
	if not isPlain(c) then
		tongue(at, size * 0.45)
		Fx.flare(at + UP, GOLD, size * 0.5, 0.14)
		glow(c, at + UP * 2)
	end
end

-- under the point of the blade
local function struck(c: Context): Vector3
	return ground(c, c.tip())
end

local function sparks(c: Context, at: Vector3, way: Vector3, count: number)
	if isPlain(c) then
		Fx.fling(CFrame.lookAlong(at, way), "chip", ASH, many(c, math.ceil(count / 2)), 4, 0.3, 30, 0.28)
	else
		embers(c, CFrame.lookAlong(at, way), count, 40, 24)
	end
end

-- a tooth of rock that breaks out of the ground and goes straight back into it
local function spike(c: Context, root: CFrame, wide: number, tall: number)
	local rock = Fx.mesh("fx_rock_spike", root, Vector3.new(wide * 0.7, 0.1, wide * 0.7), CHAR, Enum.Material.Slate)
	if rock then
		local cf, size = Fx.fit("fx_rock_spike", root, Vector3.new(wide, tall, wide))
		TweenService:Create(
			rock,
			TweenInfo.new(0.07 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
			{ CFrame = cf, Size = size }
		):Play()
		later(c, 0.15, function()
			if rock.Parent then
				Fx.fade(rock, 0.14, { CFrame = cf - UP * 2.5 })
			end
		end)
	end
end

-- ---------------------------------------------------------------- the body it hits

-- embers and fire driven out of the back of what the blade bites. The burst and the cut line are ContactFx's
function cindren.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAt(at, at + flat) else CFrame.new(at)
	local size = if heavy then 1.3 else 1
	Fx.jet(way * CFrame.new(0, 0.4, 0) * CFrame.Angles(0.2, 0, 0), if heavy then 3 else 2, 2 * size, 26, 24, 0.22)
	local anchor = hidden(way * CFrame.new(0, 0.4, 0.8) * CFrame.Angles(0.35, 0, 0))
	local grains = emitter(anchor, {
		size = NumberSequence.new(0.4 * size, 0),
		life = 0.28,
		speed = 34 * size,
		spread = 38,
		pull = UP * -52,
		drag = 1.5,
		stretched = true,
	})
	grains.Squash = NumberSequence.new(1.6)
	grains:Emit(if heavy then 14 else 8)
	Debris:AddItem(anchor, 0.35 / ((workspace:GetAttribute("LabSpeed") :: number?) or 1))
end

-- ---------------------------------------------------------------- the combo

-- m1_1, the overhead wheel
function cindren.haul(c: Context)
	local way = wake(c, 3.4)
	sparks(c, c.tip(), way, 14)
	if c.tip().Y < c.floor.Y + 2 then
		dust(c, struck(c), 4, 6)
	end
end

-- m1_2, out of the ground and up to the sky: what it was dragged through comes up with it
function cindren.rip(c: Context)
	local way = wake(c, 3.4)
	sparks(c, c.tip(), way, 14)
	local at = ground(c, (c.cf * CFrame.new(-1.5, 0, -4)).Position)
	dust(c, at, 4.5, 6)
	sparks(c, at + UP * 0.3, (UP + c.cf.RightVector * 0.5).Unit, 10)
end

-- m1_3, the spear thrust: a thrust is hidden behind the caster, the rings along it show it
function cindren.pierce(c: Context)
	local from, tip = c.hand().Position, c.tip()
	local way = tip - from
	if way.Magnitude < 0.5 then
		return
	end
	local line = CFrame.lookAlong(from, way.Unit)
	local long = way.Magnitude + 4 * (1 + c.reach)
	SlashFx.thrust(line, long, look(c, 0.26))
	SlashFx.speedLines(tip, way.Unit, look(c))
	if not isPlain(c) then
		Fx.jet(line * CFrame.new(0, 0, -way.Magnitude), many(c, 6), 2.6, 60, 6, 0.22)
		sparks(c, tip, way.Unit, 12)
	end
end

-- m1_4, two turns: the second one skims the floor
function cindren.wheel(c: Context)
	local second = c.index > 1
	local way = wake(c, if second then 3.9 else 3.4)
	sparks(c, c.tip(), way, 12)
	if second then
		dust(c, c.floor, 8 * (1 + c.reach), 10)
		SlashFx.ring(CFrame.lookAlong(c.floor + UP * 0.3, UP), 8 * (1 + c.reach), look(c))
	end
end

-- m1_5, the anvil
function cindren.fell(c: Context)
	local way = wake(c, 4.2)
	local at = struck(c)
	split(c, at, 7 * (1 + c.reach))
	SlashFx.speedLines(c.tip(), way, look(c))
	sparks(c, at + UP * 0.5, UP, 22)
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
	local way = wake(c, 4.4)
	sparks(c, c.tip(), way, 18)
	-- a second, lower wave rolls out to the edge of the hit and the ground spits fire behind it, right to left
	local floor = base(c)
	local reach = c.move.range * (1 + c.reach)
	SlashFx.slash(floor * CFrame.new(0, 0.7, 0), {
		race = "cindren",
		weight = WEIGHT,
		radius = reach * 0.85,
		width = 2,
		from = 85,
		to = -85,
		time = 0.28,
	})
	local n = many(c, 9)
	for i = 0, n - 1 do
		local x = i / math.max(n - 1, 1)
		later(c, x * 0.08, function()
			local out = floor * CFrame.Angles(0, math.rad(-80 + 160 * x), 0)
			tongue(ground(c, (out * CFrame.new(0, 0, -reach * 0.86)).Position), between(3.4, 4.6))
		end)
	end
	glow(c, (c.cf * CFrame.new(0, 0, -5)).Position)
end

-- ---------------------------------------------------------------- E, Furnace Road

-- the tip ploughs the floor behind him: a glowing groove and a spray of sparks
function cindren.plough(c: Context)
	local live = true
	c.cleanup(function()
		live = false
	end)
	local last = c.tip()
	for i = 1, 16 do
		later(c, i * 0.0167, function()
			if not live then
				return
			end
			local tip = c.tip()
			local gone = tip - last
			if gone.Magnitude < 0.1 or tip.Y > c.floor.Y + 1.2 then
				last = tip
				return
			end
			local a, b = Vector3.new(last.X, c.floor.Y + 0.08, last.Z), Vector3.new(tip.X, c.floor.Y + 0.08, tip.Z)
			Fx.scorch((a + b) / 2, 2.2, FLAME, 0.28, 0.5)
			if i % 2 == 0 then
				dust(c, b, 2.2, 2)
				embers(c, CFrame.lookAt(b + UP * 0.2, b + UP * 0.9 - gone.Unit), 6, 34, 20)
			end
			last = tip
		end)
	end
end

function cindren.furnace(c: Context)
	local way = wake(c, 4)
	sparks(c, c.tip(), way, 16)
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
			Fx.scorch(at, 3.4 * big, FLAME, 0.28, 0.5)
			for k = -1, 1, 2 do
				local root = here
					* CFrame.new(k * between(2.2, 3.4) * big, -0.3, between(-0.8, 0.8))
					* CFrame.Angles(-0.35, 0, -k * between(0.25, 0.5))
				spike(c, root, 1.35 * big, between(1, 1.5) * big)
			end
			tongue(at, 3.8 * big)
			if i % 2 == 1 then
				embers(c, here * CFrame.Angles(1.2, 0, 0), 9, 46 * big, 28)
			end
			if i == steps then
				tongue(at, 7.5)
				split(c, at, 7 * (1 + c.reach))
			end
		end)
	end
end

-- ---------------------------------------------------------------- R, Phoenix Breath

-- curled round the upright blade: embers are drawn in to it
function cindren.kindle(c: Context)
	Fx.lightBlade(c.char, true)
	Fx.scorch(c.floor, 7, FLAME, 0.28, 0.6)
	for i = 1, many(c, 6) do
		later(c, i * 0.05, function()
			local out = base(c) * CFrame.Angles(0, i * 2.4, 0) * CFrame.new(0, 0, -between(1.8, 3))
			tongue(ground(c, out.Position), between(1, 1.6))
		end)
	end
	burst(c, c.cf * CFrame.new(0, 0, -1.4), 26, {
		size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(1, 0.5) }),
		life = 0.28,
		speed = 18,
		spread = 0,
		area = Vector3.one * 9,
		inward = true,
	})
	c.cleanup(function()
		Fx.lightBlade(c.char, false)
	end)
end

function cindren.phoenix(c: Context)
	local floor = base(c)
	local reach = c.move.range * (1 + c.reach)
	SlashFx.ring(CFrame.lookAlong(c.floor + UP * 0.4, UP), reach, look(c))
	split(c, c.floor, reach * 0.7)
	-- wings: feathers of fire open behind the shoulders, the longest ones on top, and ride up with the body
	local back = c.cf * CFrame.new(0, 0.9, 0.7)
	local n = if c.mine then 6 else 4
	for side = -1, 1, 2 do
		for i = 1, n do
			local x = (i - 1) / (n - 1)
			later(c, x * 0.05, function()
				-- a feather leaves the shoulder upwards and bends over outwards
				local lift, long = math.rad(66 - 70 * x), 6.6 - 3.4 * x
				local way = back:VectorToWorldSpace(Vector3.new(side * math.cos(lift), math.sin(lift), 0.12))
				local over = back:VectorToWorldSpace(Vector3.new(-side * math.sin(lift), math.cos(lift), 0))
				local root = back:PointToWorldSpace(Vector3.new(side * 0.95, 0.3 - 0.5 * x, 0))
				Fx.feather(
					root,
					way,
					over,
					long,
					1.1 - 0.35 * x,
					0.26,
					{ BLOOD, EMBER, if i % 2 == 1 then GOLD else EMBER }
				)
			end)
		end
	end
	for i = 1, many(c, 12) do
		later(c, 0.04 + (i % 3) * 0.03, function()
			local out = floor * CFrame.Angles(0, i * 0.5236, 0) * CFrame.new(0, 0, -reach * between(0.6, 0.92))
			tongue(ground(c, out.Position), between(2.4, 3.8))
		end)
	end
	-- what heals: gold grains that rise into the caster while the fire goes out
	later(c, 0.08, function()
		local anchor = hidden(c.cf, Vector3.new(4, 0.5, 4))
		anchor.Anchored, anchor.Massless = false, true
		local weld = Instance.new("WeldConstraint")
		anchor.CFrame = c.root.CFrame * CFrame.new(0, -2.5, 0)
		weld.Part0, weld.Part1, weld.Parent = anchor, c.root, anchor
		emitter(anchor, {
			colour = ColorSequence.new(rgb(255, 236, 176), GOLD),
			size = NumberSequence.new(0.42, 0),
			life = 0.3,
			speed = 18,
			spread = 8,
			face = Enum.NormalId.Top,
		}):Emit(many(c, 22))
		Debris:AddItem(anchor, 0.35 / c.speed)
	end)
	embers(c, floor * CFrame.new(0, 1, 0) * CFrame.Angles(math.pi / 2, 0, 0), 26, 50, 70)
end

function cindren.alight(c: Context)
	Fx.lightBlade(c.char, false)
	dust(c, c.floor, 5, 8)
end

-- ---------------------------------------------------------------- C, Cinderfall

function cindren.spring(c: Context)
	dust(c, c.floor, 7, 8)
	SlashFx.ring(CFrame.lookAlong(c.floor + UP * 0.3, UP), 5, look(c))
	Fx.jet(CFrame.new(c.floor + UP) * CFrame.Angles(-math.pi / 2, 0, 0), many(c, 4), 3, 30, 30, 0.24)
	Fx.lightBlade(c.char, true)
	c.cleanup(function()
		Fx.lightBlade(c.char, false)
	end)
end

-- the breath at the top: one glint on the point of the sword, and the place it is going to
function cindren.glint(c: Context)
	Fx.flare(c.tip(), GOLD, 3.4, 0.14)
	Fx.scorch((base(c) * CFrame.new(0, 0, -4)).Position, 8, FLAME, 0.26, 0.6)
end

function cindren.plunge(c: Context)
	wake(c, 4.6)
	local at = struck(c)
	local reach = c.move.range * (1 + c.reach)
	split(c, at, reach * 0.65)
	SlashFx.ring(CFrame.lookAlong(at + UP * 0.3, UP), reach, look(c))
	-- the molten runes: marks all round where the point went in
	local floor = CFrame.new(at) * c.cf.Rotation
	for i = 1, many(c, 8) do
		local mark = floor * CFrame.Angles(0, i * 6.28 / many(c, 8), 0) * CFrame.new(0, 0, -reach * 0.45)
		Fx.scorch(ground(c, mark.Position), 2.4, FLAME, 0.3, 0.6)
	end
	for i = 1, many(c, 12) do
		later(c, 0.04 + (i % 4) * 0.02, function()
			local out = floor * CFrame.Angles(0, i * 0.5236, 0) * CFrame.new(0, 0, -reach * 0.8)
			tongue(ground(c, out.Position), between(2.6, 4.2))
		end)
	end
	embers(c, floor * CFrame.new(0, 0.5, 0) * CFrame.Angles(math.pi / 2, 0, 0), 22, 62, 60)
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

-- two turns screw him up into the air, the blade draws them
function cindren.spiral(c: Context)
	Fx.lightBlade(c.char, true)
	c.cleanup(function()
		Fx.lightBlade(c.char, false)
	end)
	dust(c, c.floor, 8, 10)
	SlashFx.ring(CFrame.lookAlong(c.floor + UP * 0.3, UP), 7, look(c))
	whirl(c, 0.6, 3)
end

function cindren.ignite(c: Context)
	-- the blow goes straight up
	local tip = c.tip()
	Fx.flare(tip, GOLD, 6, 0.16)
	local place = under(c)
	local high = place.Position + UP * 18
	Fx.jet(CFrame.lookAt(tip, high), many(c, 8), 3, 90, 2, 0.26)
	Fx.burstStar(tip, 5, HOT, 0.14)
	SlashFx.ring(CFrame.lookAlong(tip, UP), 6, look(c))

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
	for _, p in { crust :: any, veins :: any } do
		if p then
			p.Parent = body
		end
	end
	body.Parent = workspace
	local licks = emitter(crust, {
		texture = Fx.TEX.blast,
		colour = ColorSequence.new(Color3.new(1, 1, 1)),
		size = NumberSequence.new(2.2, 4.2),
		life = 0.6,
		speed = 6,
		glow = 0.3,
		clear = 0.1,
	})
	licks.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	licks.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	licks.Shape = Enum.ParticleEmitterShape.Sphere
	licks.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	licks.Rate = many(c, 30)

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
	local flat = place
	local reach = c.move.range * (1 + c.reach)
	-- it stays until the sun is down: part of the ability
	Fx.scorch(flat.Position, reach * 1.6, FLAME, 1.2, 0.5)
	for i = 1, many(c, 14) do
		later(c, 0.1 + i * 0.05, function()
			local out = place * CFrame.Angles(0, i * 2.4, 0) * CFrame.new(0, 0, -reach * between(0.75, 0.9))
			tongue(ground(c, out.Position), between(1.4, 2.4))
		end)
	end
	dust(c, place.Position, reach, 10)
end

-- the blade comes down and the sun with it
function cindren.sunfall(c: Context)
	local sun = suns[c.char]
	if not sun then
		return
	end
	local place, high = sun.place, sun.at
	-- it tears fire out of itself on the way down
	local licks = sun.body:FindFirstChildWhichIsA("ParticleEmitter", true)
	if licks then
		licks.Rate = many(c, 90)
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
	end)
end

function cindren.sunbreak(c: Context)
	local way = wake(c, 4.8)
	sparks(c, c.tip(), way, 20)
	local sun = suns[c.char]
	local place = if sun then sun.place else under(c)
	if sun then
		sun.stop()
	end
	local at = place.Position
	local reach = c.move.range * (1 + c.reach)

	-- it breaks open: one hot core for a moment, then black pieces of crust
	Fx.burstStar(at + UP * 4, 24, HOT, 0.14)
	Fx.blast(at + UP * 4.5, 20, 0.3)
	SlashFx.crack(at, 9, look(c))
	SlashFx.ring(CFrame.lookAlong(at + UP * 0.4, UP), reach, look(c))
	if c.mine then
		SlashFx.frame(2)
	end
	for i = 1, many(c, 16) do
		local out = place * CFrame.Angles(0, i * 0.39, 0) * CFrame.new(0, 0.6, -2) * CFrame.Angles(0.7, 0, 0)
		Fx.fling(out, "chip", CHAR, 2, 10, 0.9, 25, 0.28)
	end
	dust(c, at, reach * 1.1, 14)
	-- the fire it was made of stands up in one pillar and opens like a flower
	tongue(at, 15)
	later(c, 0.04, function()
		local n = many(c, 8)
		for i = 1, n do
			local out = (place * CFrame.Angles(0, i * 6.28 / n + 0.3, 0)).LookVector
			local lean = (UP * 1.5 + out).Unit
			local over = (UP - out * 1.5).Unit
			Fx.feather(
				at + out * 1.5 + UP * 0.5,
				lean,
				over,
				9,
				2,
				0.26,
				{ BLOOD, EMBER, if i % 2 == 0 then GOLD else EMBER }
			)
		end
	end)
	-- a crown of fire that opens outward in three steps
	for ring = 1, 3 do
		later(c, ring * 0.05, function()
			local n = many(c, 3 + ring * 2)
			for i = 1, n do
				local out = place
					* CFrame.Angles(0, (i + ring * 0.5) * 6.28 / n, 0)
					* CFrame.new(0, 0, -reach * (0.16 + ring * 0.24))
				tongue(ground(c, out.Position), (8.5 - ring * 1.8) * between(0.8, 1.1))
			end
		end)
	end
	embers(c, place * CFrame.new(0, 1, 0) * CFrame.Angles(math.pi / 2, 0, 0), 70, 85, 65)
	glow(c, at + UP * 5)

	-- the crater keeps burning as long as it hurts: this is the burnt ground, StatusFx draws its flames
	local linger = c.move.linger
	if not linger then
		return
	end
	local wide = linger.radius or 16
	local floor = place * CFrame.new(0, 0.05, 0)
	Fx.scorch(floor.Position, wide * 1.9, BURNT, linger.time)
	-- it flares up with every tick of the damage
	for tick = 1, math.floor(linger.time / linger.every + 1e-6) do
		later(c, tick * linger.every - 0.2, function()
			for _ = 1, many(c, 4) do
				local out = place * CFrame.Angles(0, between(0, 6.28), 0) * CFrame.new(0, 0, -wide * between(0.2, 0.85))
				tongue(ground(c, out.Position), between(2, 3.2))
			end
		end)
	end
end

---------------------------------------------------------------- the two blows of a jump

-- out of the two wheels, the cut down: fire is flung off the far end the way it is really going
function cindren.air1(c: Context)
	local way = wake(c, 3.8)
	sparks(c, c.tip(), way, 16)
end

-- the blade splits the ground where its point goes in and the push of the landing runs out to the edge
function cindren.air2(c: Context)
	wake(c, 4.4)
	local at = struck(c)
	local reach = c.move.range * (1 + c.reach)
	split(c, at, reach * 0.55)
	dust(c, c.floor, reach, 12)
	sparks(c, at + UP * 0.5, UP, 22)
	if isPlain(c) then
		return
	end
	for i = 1, many(c, 8) do
		later(c, 0.03 + (i % 3) * 0.02, function()
			local out = base(c) * CFrame.Angles(0, i * 6.28 / many(c, 8), 0) * CFrame.new(0, 0, -reach * 0.75)
			tongue(ground(c, out.Position), between(1.6, 2.6))
		end)
	end
end

return cindren
