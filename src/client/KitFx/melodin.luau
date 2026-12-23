--!strict
-- the effects of the melodin kit. Data/Kits/melodin.luau names them (fx = "downbeat") and Casts.luau calls them, for your
-- own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
-- sound made visible: the strings of the lute (thin lines, always in a group) carry the blow and notes jump off them.
-- Pink is the voice, cream the string itself, gold is kept for what helps the team
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

-- darker than they look: neon in daylight comes out about twice as bright, real pink turns magenta and real gold lemon
local ROSE = Color3.fromRGB(208, 106, 132)
local HOT = Color3.fromRGB(196, 72, 106)
local WINE = Color3.fromRGB(150, 44, 98)
local CREAM = Color3.fromRGB(214, 174, 138)
local GOLD = Color3.fromRGB(220, 124, 54)
local NEON = Enum.Material.Neon
local SMOOTH = Enum.Material.SmoothPlastic
local FEET = 2.9
local rad = math.rad
local v3 = Vector3.new

local melodin = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

local function floorOf(c: Context): CFrame
	return c.cf * CFrame.new(0, -FEET, 0)
end

-- others get fewer pieces, so four bards on one screen stay cheap
local function few(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.5)
end

local function later(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

local function follow(c: Context, seconds: number, run: (number) -> ())
	local passed = 0
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * c.speed
		if passed > seconds or not c.root.Parent then
			link:Disconnect()
			return
		end
		run(passed)
	end)
	c.cleanup(function()
		link:Disconnect()
	end)
end

-- a mesh that goes from one place and size to another while it fades
local function flow(
	name: string,
	colour: Color3,
	clear: number,
	from: CFrame,
	small: Vector3,
	to: CFrame,
	big: Vector3,
	time: number,
	material: Enum.Material?
)
	local p = Fx.mesh(name, from, small, colour, material or NEON)
	if p then
		p.Transparency = clear
		Fx.morph(p, name, to, big, time)
	end
end

local function facing(at: Vector3): CFrame
	local camera = workspace.CurrentCamera
	local eye = if camera then camera.CFrame.Position else at + Vector3.zAxis
	return if (eye - at).Magnitude > 0.1 then CFrame.lookAt(at, eye) else CFrame.new(at)
end

-- one note hops from a to b: it pops to full size, stands for a moment and shrinks away without a fade that would
-- turn it into a pink smudge
local function note(from: Vector3, to: Vector3, size: number, colour: Color3, time: number)
	local tilt = CFrame.Angles(0, 0, between(-0.35, 0.35))
	local p = Fx.mesh("fx_note", facing(from) * tilt, size * 0.4, colour, NEON)
	if not p then
		return
	end
	p.Transparency = 0.05
	local speed = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local rise = time * 0.45 / speed
	local at, full = Fx.fit("fx_note", facing(to) * tilt, v3(size, size, size))
	TweenService:Create(p, TweenInfo.new(rise, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		CFrame = at,
		Size = full,
	}):Play()
	task.delay(rise, function()
		local over = facing(to + Vector3.yAxis * 0.8) * tilt
		Fx.morph(p, "fx_note", over, size * 0.25, time * 0.55)
	end)
	Debris:AddItem(p, time / speed + 0.5)
end

local function tone(i: number): Color3
	return if i % 3 == 0 then GOLD elseif i % 3 == 1 then HOT else CREAM
end

-- a handful of notes thrown out of a point along the look of cf
local function spill(c: Context, cf: CFrame, count: number, far: number, spread: number, size: number, time: number)
	local total = few(c, count)
	for i = 1, total do
		later(c, (i - 1) * 0.025, function()
			local way = cf * CFrame.Angles(rad(between(-spread, spread) * 0.6), rad(between(-spread, spread)), 0)
			note(cf.Position, (way * CFrame.new(0, 0, -far * between(0.7, 1.1))).Position, size, tone(i), time)
		end)
	end
end

-- the strings: lines side by side that shoot out along the look of cf and go slack
local function strings(
	cf: CFrame,
	count: number,
	wide: number,
	long: number,
	colour: Color3,
	time: number,
	fan: number?
)
	for i = 1, count do
		local k = if count > 1 then (i - 1) / (count - 1) - 0.5 else 0
		local line = cf * CFrame.new(k * wide, 0, 0) * CFrame.Angles(0, rad(-k * (fan or 0)), 0)
		local thick = if i % 2 == 1 then 0.16 else 0.1
		local p = Fx.neon(v3(thick, thick, long * 0.35), line * CFrame.new(0, 0, -long * 0.175), colour)
		p.Transparency = 0.05
		Fx.fade(p, time * (0.8 + 0.4 * math.abs(k)), {
			Size = v3(0.03, 0.03, long),
			CFrame = line * CFrame.new(0, 0, -long * 0.62),
		})
	end
end

-- a strum: one body of colour and three strings bowed along it, all in one swing.
-- way is 1 for a blow that goes to the right and -1 for one that goes to the left
local function strum(cf: CFrame, radius: number, tilt: number, way: number, colour: Color3, time: number)
	local name = if Fx.has("fx_slash") then "fx_slash" else "fx2_crescent"
	local base = cf * CFrame.Angles(0, 0, rad(if way > 0 then tilt else 180 + tilt))
	-- size, thickness, transparency, turn at the start and at the end
	local layers = {
		{ 0.94, 1.5, 0.2, 36, -26 },
		{ 1.1, 0.22, 0.15, 30, -34 },
		{ 1.0, 0.18, 0.6, 36, -30 },
		{ 0.78, 0.2, 0.7, 44, -20 },
	}
	-- a level strum shows the camera its broad side, where four layers add up to a white disc
	local level = if math.abs(tilt) < 15 then 0.3 else 0
	for i, layer in layers do
		local r = radius * layer[1]
		flow(
			name,
			if i == 1 or level > 0 and i > 2 then colour else CREAM,
			math.min(layer[3] + level, 0.85),
			base * CFrame.Angles(0, rad(layer[4]), 0),
			v3(r * 0.8, layer[2], r * 0.8),
			base * CFrame.Angles(0, rad(layer[5]), 0),
			v3(r * 1.06, layer[2] * 0.25, r * 1.06),
			if i == 1 then time else time * 0.8
		)
	end
end

local function star(at: Vector3, colour: Color3, size: number, time: number)
	local from = facing(at)
	local to = from * CFrame.Angles(0, 0, 0.7)
	flow("fx2_star4", colour, 0.05, from, v3(size * 0.3, size * 0.3, size * 0.3), to, v3(size, size, size), time)
end

-- a hoop standing upright, the way the note travels through it
local function hoop(cf: CFrame, small: number, big: number, colour: Color3, time: number)
	local up = CFrame.Angles(rad(90), 0, 0)
	flow(
		"fx_ring",
		colour,
		0.2,
		cf * up,
		v3(small, 1.6, small),
		cf * CFrame.new(0, 0, -1.5) * up,
		v3(big, 0.6, big),
		time
	)
end

local function sparks(cf: CFrame, count: number, speed: number, spread: number, colour: Color3, size: number?)
	local anchor = Fx.neon(Vector3.one * 0.2, cf, colour)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = Fx.TEX.spark
	e.Color = ColorSequence.new(CREAM, colour)
	e.LightEmission, e.LightInfluence = 0.5, 0.2
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Squash = NumberSequence.new(1.4)
	e.Size = NumberSequence.new(size or 0.8, 0.05)
	e.Lifetime = NumberRange.new(0.25, 0.55)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.Drag = 3
	e.SpreadAngle = Vector2.new(spread, spread)
	e.EmissionDirection = Enum.NormalId.Front
	e.Rate = 0
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, 1)
end

-- what a note leaves on a body: a round of sound, a star, and the note itself jumping off
function melodin.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = v3(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAt(at, at + flat) else CFrame.new(at)
	local near = way * CFrame.new(0, 0.3, 1.2)
	star(near.Position, CREAM, if heavy then 1.1 else 0.7, 0.2)
	hoop(near, 0.5, if heavy then 3 else 1.9, HOT, 0.26)
	sparks(near * CFrame.Angles(rad(20), 0, 0), if heavy then 14 else 7, 26, 42, ROSE)
	local side = if math.random() < 0.5 then -1 else 1
	note(near.Position, (near * CFrame.new(side * 1.8, 2.4, 0)).Position, if heavy then 1.2 else 0.85, GOLD, 0.45)
end

---------------------------------------------------------------- the combo

-- one strum downwards, left high to right low, close to the hip
function melodin.downbeat(c: Context)
	strum(c.cf * CFrame.new(0, 0.5, -1.2), 8.2 * (1 + c.reach), -26, 1, ROSE, 0.3)
	spill(c, c.cf * CFrame.new(1.4, 0.6, -4) * CFrame.Angles(rad(18), rad(-38), 0), 3, 4, 26, 0.9, 0.5)
	Fx.ring(c.floor + c.cf.LookVector * 2, 3.6, ROSE, 0.3)
end

-- the bowl is slung up from the right hip over the left shoulder
function melodin.backbeat(c: Context)
	local s = 1 + c.reach
	strum(c.cf * CFrame.new(0, 0.9, -1), 8.4 * s, -52, -1, HOT, 0.34)
	sparks(c.cf * CFrame.new(-1.5, 1.6, -4) * CFrame.Angles(rad(58), rad(30), 0), few(c, 14), 34, 20, GOLD)
	spill(c, c.cf * CFrame.new(-1.8, 1.6, -3.5) * CFrame.Angles(rad(62), rad(24), 0), 3, 5, 18, 1, 0.55)
end

-- a straight thrust: strings run out ahead through two hoops
function melodin.cue(c: Context)
	local s = 1 + c.reach
	local at = c.cf * CFrame.new(-1.4, 0.9, -4)
	strings(at, 5, 1.5, 11 * s, CREAM, 0.3)
	flow("fx_bolt", HOT, 0.15, at, v3(1.2, 1.2, 1), at * CFrame.new(0, 0, -6 * s), v3(0.3, 0.3, 2.4), 0.26)
	hoop(at * CFrame.new(0, 0, -1), 0.8, 2.6, ROSE, 0.3)
	later(c, 0.05, function()
		hoop(at * CFrame.new(0, 0, -6 * s), 0.6, 2, GOLD, 0.3)
		star((at * CFrame.new(0, 0, -8 * s)).Position, CREAM, 0.9, 0.2)
	end)
end

-- hit 1 is the ribbon that goes round with her, hit 2 the stamp and the strum that end it
function melodin.twirl(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	if c.index <= 1 then
		for i, way in { 0, 180 } do
			local at = c.cf * CFrame.new(0, 0.6, 0) * CFrame.Angles(0, rad(way), 0)
			strum(at, 8.6 * s, 5, 1, if i == 1 then HOT else ROSE, 0.42)
		end
		for i = 1, few(c, 6) do
			later(c, i * 0.03, function()
				-- she turns to the right, so do the notes
				local out = c.cf * CFrame.Angles(0, rad(-i * 60), 0)
				local to = out * CFrame.Angles(0, rad(-50), 0) * CFrame.new(0, 1.8, -6 * s)
				note((out * CFrame.new(0, 0.4, -3.6)).Position, to.Position, 0.9, tone(i), 0.5)
			end)
		end
		return
	end
	strum(c.cf * CFrame.new(0.3, 0.3, -1), 7.2 * s, -34, 1, HOT, 0.32)
	Fx.ring((floor * CFrame.new(0.6, 0, -1)).Position, 8 * s, GOLD, 0.4)
	sparks(c.cf * CFrame.new(1.5, 0, -4) * CFrame.Angles(rad(16), rad(-34), 0), few(c, 14), 30, 28, ROSE)
end

-- both arms are up and the band stops: hoops close on the bowl
function melodin.hush_before(c: Context)
	local at = c.tip()
	for i = 0, 1 do
		later(c, i * 0.06, function()
			local flat = facing(at) * CFrame.Angles(rad(90), 0, 0)
			flow("fx_ring", if i == 0 then ROSE else GOLD, 0.35, flat, v3(4, 1, 4), flat, v3(0.4, 0.6, 0.4), 0.26)
		end)
	end
end

-- the lute breaks over the stage and the chord runs on through the floor, one bar after the other
function melodin.encore(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	local at = floor * CFrame.new(1.4, 0, -4.6)
	strum(c.cf * CFrame.new(0.6, 1, -1), 7.4 * s, 78, 1, HOT, 0.28)
	Fx.shock(at.Position, 7 * s, ROSE, 0.45)
	star(at.Position + Vector3.yAxis * 1.4, CREAM, 1.9, 0.2)
	strings(floor * CFrame.new(0, 0.25, -3), 5, 5, 20 * s, CREAM, 0.5, 14)
	for i = 1, 4 do
		later(c, 0.03 + i * 0.045, function()
			local bar = floor * CFrame.new(0, 0, -4 - i * 4.4 * s)
			local wide = 2.4 + i * 0.75
			flow(
				"fx2_starburst",
				if i % 2 == 0 then HOT else ROSE,
				0.2,
				bar,
				v3(wide * 0.3, 0.6, wide * 0.3),
				bar * CFrame.Angles(0, 0.5, 0),
				v3(wide, 1.1, wide),
				0.36
			)
			for _, side in { -1, 1 } do
				local from = (bar * CFrame.new(side * wide * 0.5, 0.5, 0)).Position
				note(from, from + v3(0, between(2.6, 4.2), 0), 1.2, tone(i + side), 0.6)
			end
		end)
	end
	sparks(at * CFrame.new(0, 0.6, 0) * CFrame.Angles(rad(48), 0, 0), few(c, 22), 42, 40, GOLD, 1)
end

---------------------------------------------------------------- Q, Battle Hymn

-- the hand draws two wheels beside her, the second one bright
function melodin.windmill(c: Context)
	local last = c.hand("right").Position
	local step = 0
	follow(c, 0.45, function(t)
		local now = c.hand("right").Position
		step += 1
		if (now - last).Magnitude < 0.25 or (not c.mine and step % 2 == 0) then
			return
		end
		local mid = CFrame.lookAt(last, now) * CFrame.new(0, 0, -(now - last).Magnitude / 2)
		local thick = 0.12 + t * 0.5
		local p = Fx.neon(v3(thick, thick, (now - last).Magnitude * 1.15), mid, if t > 0.25 then GOLD else ROSE)
		p.Transparency = 0.15
		Fx.fade(p, 0.24, { Size = v3(0.03, 0.03, (now - last).Magnitude) })
		last = now
	end)
end

-- the power chord: strings fly out to every side at chest height and the floor answers
function melodin.hymn(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	strum(c.cf * CFrame.new(0.2, 0.4, -1), 7.6 * s, -40, 1, HOT, 0.34)
	local rays = few(c, 10)
	for i = 1, rays do
		local out = c.cf * CFrame.new(0, -0.9, 0) * CFrame.Angles(0, rad(i * 360 / rays + 18), 0)
		strings(out * CFrame.new(0, 0, -2.6), 3, 0.9, 11 * s, if i % 2 == 0 then CREAM else ROSE, 0.42, 10)
	end
	Fx.shock(floor.Position, 12 * s, HOT, 0.5)
	later(c, 0.08, function()
		Fx.ring(floor.Position, 14 * s, GOLD, 0.5)
	end)
	spill(c, c.cf * CFrame.new(1, 1, -3.5) * CFrame.Angles(rad(30), rad(-20), 0), 5, 6, 60, 1.2, 0.6)
end

-- the fist goes up and the hymn stands over the team: gold strings climb round her, one star over the fist
function melodin.rally(c: Context)
	local floor = floorOf(c)
	local count = few(c, 10)
	for i = 1, count do
		later(c, i * 0.015, function()
			local foot = floor * CFrame.Angles(0, rad(i * 360 / count), 0) * CFrame.new(0, 0, -3.4)
			local p = Fx.neon(v3(0.14, 1, 0.14), foot * CFrame.new(0, 0.5, 0), if i % 2 == 0 then GOLD else CREAM)
			p.Transparency = 0.1
			Fx.fade(p, 0.6, { Size = v3(0.03, 5, 0.03), CFrame = foot * CFrame.new(0, 5.5, 0) })
		end)
	end
	local fist = c.hand("right").Position + Vector3.yAxis * 1.4
	star(fist, GOLD, 1.7, 0.35)
	for i = 1, few(c, 6) do
		later(c, 0.05 + i * 0.03, function()
			local out = floor * CFrame.Angles(0, rad(i * 60 + 30), 0) * CFrame.new(0, 1.5, -4.6)
			note(out.Position, out.Position + v3(0, 4, 0), 1.1, if i % 2 == 0 then GOLD else HOT, 0.75)
		end)
	end
	Fx.ring(floor.Position, 7, GOLD, 0.6)
end

---------------------------------------------------------------- E, Allegro

local function tapped(c: Context, side: number, colour: Color3)
	local at = floorOf(c) * CFrame.new(side, 0.05, 0)
	Fx.ring(at.Position, 3.4, colour, 0.28)
	sparks(at * CFrame.Angles(rad(70), 0, 0), few(c, 7), 18, 50, colour, 0.6)
end

function melodin.tap(c: Context)
	tapped(c, 0, GOLD)
end

-- three beats: right foot, left foot, heels in the air. Every beat sends its notes a step further out
function melodin.allegro(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	if c.index <= 2 then
		local side = if c.index <= 1 then 1 else -1
		tapped(c, side, if side > 0 then HOT else GOLD)
		strum(c.cf * CFrame.new(side * 0.4, 0.4, -1), 5.6 * s, if side > 0 then -24 else -38, side, ROSE, 0.28)
		local count = few(c, 8)
		for i = 1, count do
			local out = floor * CFrame.Angles(0, rad((i + c.index * 0.5) * 360 / count), 0)
			local near = (out * CFrame.new(0, 0.4, -2.5 * c.index)).Position
			local far = (out * CFrame.new(0, 2, -4 - 2.6 * c.index)).Position
			note(near, far, 0.8, tone(i), 0.42)
		end
		return
	end
	-- the click: a star between the heels, two hoops of sound that tilt against each other
	local heels = c.cf * CFrame.new(1.4, -0.2, -0.3)
	star(heels.Position, CREAM, 1.8, 0.24)
	for i, lean in { 24, -20 } do
		local at = c.cf * CFrame.new(0, 1, 0) * CFrame.Angles(rad(lean * 0.4), 0, rad(lean))
		flow(
			"fx_ring",
			if i == 1 then HOT else GOLD,
			0.15,
			at,
			v3(2, 2.4, 2),
			at * CFrame.Angles(0, 1, 0),
			v3(11 * s, 0.8, 11 * s),
			if i == 1 then 0.42 else 0.55
		)
	end
	local count = few(c, 12)
	for i = 1, count do
		later(c, (i % 3) * 0.04, function()
			local out = c.cf * CFrame.Angles(0, rad(i * 360 / count), 0)
			local far = (out * CFrame.new(0, between(-1, 2.5), -9 * s)).Position
			note((out * CFrame.new(0, 0, -2)).Position, far, 1.1, tone(i), 0.6)
		end)
	end
	-- wings of haste at the feet of the team: short gold strokes that all lean one way
	for i = 1, few(c, 10) do
		local out = floor * CFrame.Angles(0, rad(i * 36), 0) * CFrame.new(0, 0.6, -5.5)
		later(c, 0.08 + i * 0.012, function()
			strings(out * CFrame.Angles(rad(24), rad(90), 0), 1, 0, 3, GOLD, 0.45)
		end)
	end
end

---------------------------------------------------------------- R, Lullaby

-- the rocking of the lute pulls slow threads of rose out of the floor
function melodin.sway(c: Context)
	local floor = floorOf(c)
	flow(
		"fx_gust",
		WINE,
		0.6,
		floor * CFrame.new(0, 0.1, 0),
		v3(6, 0.8, 6),
		floor * CFrame.Angles(0, -1.4, 0),
		v3(2.4, 1.6, 2.4),
		0.45,
		SMOOTH
	)
	for i = 1, few(c, 4) do
		later(c, i * 0.06, function()
			local at = c.cf * CFrame.new(between(-3, 3), -1.5, between(-3.5, -1.5))
			note(at.Position, (at * CFrame.new(0, 2.4, 0)).Position, 0.7, if i % 2 == 0 then ROSE else CREAM, 0.8)
		end)
	end
end

-- one long ribbon goes round with her as she turns, and stays open like a skirt
function melodin.ribbon(c: Context)
	local name = if Fx.has("fx_slash") then "fx_slash" else "fx2_crescent"
	for i, half in { 0, math.pi } do
		local p = Fx.mesh(name, c.cf, 1, if i == 1 then ROSE else HOT, NEON)
		if p then
			p.Transparency = if i == 1 then 0.45 else 0.55
			follow(c, 0.36, function(t)
				local r = 3.2 + t * 7
				local turned = c.cf * CFrame.new(0, -1.6 + t * 3, 0) * CFrame.Angles(0, half - t * 15, rad(6))
				p.CFrame, p.Size = Fx.fit(name, turned, v3(r, if i == 1 then 1.3 else 0.4, r))
			end)
			later(c, 0.36, function()
				Fx.fade(p, 0.25, {})
			end)
			c.cleanup(function()
				Debris:AddItem(p, 0.5)
			end)
		end
	end
end

-- hit 1 is a small wave, hit 2 the one that puts them to sleep: it lies down over the floor and the notes sink with it
function melodin.lullaby(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	local last = c.index >= 2
	strum(c.cf * CFrame.new(0.3, 0.2, -1), if last then 7 else 5.8, -20, 1, ROSE, if last then 0.5 else 0.36)
	local r = (if last then 17 else 9) * s
	for i = 0, if last then 2 else 1 do
		later(c, i * 0.11, function()
			Fx.ring(floor.Position, r * (1 - i * 0.22), if i == 1 then CREAM else ROSE, 0.8)
		end)
	end
	if not last then
		return
	end
	local rune = floor * CFrame.new(0, 0.12, 0)
	flow(
		"fx_rune_circle",
		ROSE,
		0.86,
		rune,
		v3(3, 1, 3),
		rune * CFrame.Angles(0, -0.7, 0),
		v3(r * 0.5, 1, r * 0.5),
		1.1
	)
	for i = 1, few(c, 16) do
		local out = floor * CFrame.Angles(0, rad(i * 137), 0) * CFrame.new(0, 0, -r * math.sqrt(i / 17))
		later(c, 0.08 + i * 0.02, function()
			-- downwards: these are eyelids, not fireworks
			note((out * CFrame.new(0, 5.5, 0)).Position, (out * CFrame.new(0, 1.8, 0)).Position, 1, tone(i), 1)
		end)
	end
end

-- a finger on the lips: one small star that goes out
function melodin.hush(c: Context)
	local lips = (c.cf * CFrame.new(-0.5, 0.8, -1.6)).Position
	star(lips, CREAM, 0.6, 0.5)
	local at = facing(lips) * CFrame.Angles(rad(90), 0, 0)
	flow("fx_ring", ROSE, 0.4, at, v3(1.8, 0.6, 1.8), at, v3(0.3, 0.4, 0.3), 0.4)
end

---------------------------------------------------------------- C, Arrow of Song

-- the string of the bow runs from the bowl over the drawing hand to the peghead, the arrow grows on it
function melodin.draw(c: Context)
	local parts = {}
	for i = 1, 3 do
		local p = Fx.neon(v3(0.09, 0.09, 1), c.cf, if i == 3 then HOT else CREAM)
		p.Transparency = 0.05
		table.insert(parts, p)
	end
	local head = Fx.mesh("fx2_star4", c.cf, 0.2, GOLD, NEON)
	local function span(p: BasePart, from: Vector3, to: Vector3, thick: number)
		local long = math.max((to - from).Magnitude, 0.05)
		p.Size = v3(thick, thick, long)
		p.CFrame = CFrame.lookAt(from, to) * CFrame.new(0, 0, -long / 2)
	end
	local time = 0.41
	follow(c, time, function(t)
		local bow, pull = c.hand(), c.hand("right").Position
		local grown = math.min(t / 0.25, 1)
		local point = bow.Position + c.cf.LookVector * (0.6 + 1.4 * grown)
		if (pull - point).Magnitude < 0.2 then
			return
		end
		span(parts[1], c.tip(), pull, 0.08)
		span(parts[2], (bow * CFrame.new(0, 0, 1.8)).Position, pull, 0.08)
		-- it trembles while she holds her breath
		span(parts[3], pull, point + Vector3.yAxis * math.sin(t * 90) * 0.05 * grown, 0.12 + 0.12 * grown)
		if head then
			local size = 0.25 + 0.45 * grown
			head.CFrame, head.Size =
				Fx.fit("fx2_star4", facing(point) * CFrame.Angles(0, 0, t * 5), v3(size, size, size))
		end
	end)
	local function done()
		for _, p in parts do
			p:Destroy()
		end
		if head then
			head:Destroy()
		end
	end
	later(c, time, done)
	c.cleanup(done)
end

-- the note is let go: a stave of five lines for one blink, the arrow through it, hoops where it broke the air
function melodin.arrow(c: Context)
	local far = 40 * (1 + c.reach)
	local at = c.cf * CFrame.new(-0.4, 0.8, -3)
	star(at.Position, CREAM, 2, 0.18)
	hoop(at, 0.8, 4.2, HOT, 0.32)
	for i = -2, 2 do
		local line = at * CFrame.new(0, i * 0.42, 0)
		local p = Fx.neon(v3(0.09, 0.09, 2), line, if i == 0 then GOLD else CREAM)
		p.Transparency = 0.1
		TweenService:Create(p, TweenInfo.new(0.09 / c.speed, Enum.EasingStyle.Linear), {
			Size = v3(0.09, 0.09, far),
			CFrame = line * CFrame.new(0, 0, -far / 2),
		}):Play()
		later(c, 0.1, function()
			Fx.fade(p, 0.35, { Size = v3(0.02, 0.02, far), CFrame = line * CFrame.new(0, i * 0.25, -far / 2) })
		end)
	end
	local arrow = Fx.mesh("fx_bolt", at, v3(1.6, 1.6, 2.2), HOT, NEON)
	if arrow then
		arrow.Transparency = 0.05
		local there, size = Fx.fit("fx_bolt", at * CFrame.new(0, 0, -far), v3(1.1, 1.1, 3.4))
		local flight = 0.12 / c.speed
		TweenService:Create(arrow, TweenInfo.new(flight, Enum.EasingStyle.Linear), { CFrame = there, Size = size })
			:Play()
		later(c, 0.12, function()
			Fx.fade(arrow, 0.12, {})
		end)
		Debris:AddItem(arrow, flight + 1)
	end
	local steps = few(c, 6)
	for i = 1, steps do
		later(c, 0.12 * i / steps, function()
			local on = at * CFrame.new(0, 0, -far * i / (steps + 0.4))
			hoop(on, 0.7, 2.6 - i * 0.2, if i % 2 == 0 then GOLD else ROSE, 0.36)
			for _, side in { -1, 1 } do
				local to = on * CFrame.new(side * between(1.6, 2.8), between(0.6, 2.4), 0)
				note(on.Position, to.Position, 0.95, tone(i + side), 0.6)
			end
		end)
	end
	later(c, 0.12, function()
		local stop = at * CFrame.new(0, 0, -far)
		star(stop.Position, GOLD, 2.2, 0.26)
		sparks(stop, few(c, 14), 26, 60, ROSE)
	end)
end

---------------------------------------------------------------- X, Grand Finale

function melodin.stamp(c: Context)
	local side = if c.cf:PointToObjectSpace(c.tip()).X > 0 then 1 else -1
	local at = floorOf(c) * CFrame.new(side, 0, 0)
	Fx.shock(at.Position, 6, HOT, 0.35)
	strings(at * CFrame.new(0, 0.3, 0) * CFrame.Angles(0, rad(-side * 80), 0), 5, 2, 7, CREAM, 0.35, 40)
end

-- a stave winds up round her and carries her off the floor
function melodin.rise(c: Context)
	local name = if Fx.has("fx_slash") then "fx_slash" else "fx2_crescent"
	local floor = floorOf(c)
	for i = 1, 3 do
		local p = Fx.mesh(name, floor, 1, if i == 1 then HOT elseif i == 2 then ROSE else GOLD, NEON)
		if p then
			p.Transparency = if i == 1 then 0.35 else 0.5
			follow(c, 0.46, function(t)
				local r = 3.4 + i * 0.7
				local at = floor * CFrame.new(0, i * 0.9 + t * 9, 0) * CFrame.Angles(0, i * 2.1 - t * 15, rad(8))
				p.CFrame, p.Size = Fx.fit(name, at, v3(r, if i == 1 then 1.2 else 0.35, r))
			end)
			later(c, 0.46, function()
				Fx.fade(p, 0.2, {})
			end)
			c.cleanup(function()
				Debris:AddItem(p, 0.4)
			end)
		end
	end
	Fx.ring(floor.Position, 8, ROSE, 0.5)
	for i = 1, few(c, 8) do
		later(c, i * 0.04, function()
			local out = floor * CFrame.Angles(0, rad(-i * 75), 0) * CFrame.new(0, 0.5, -4)
			note(out.Position, (out * CFrame.new(0, 7, 1)).Position, 1, tone(i), 0.7)
		end)
	end
end

-- the chord that heals: gold falls in threads on everybody under her while the hot ring runs out.
-- nothing runs at the height of her head: it would go through the lens behind her
function melodin.chord(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	local high = floor * CFrame.new(0, 2, 0)
	star(c.tip(), CREAM, 2.6, 0.3)
	flow("fx_ring", HOT, 0.15, high, v3(2, 2.4, 2), high * CFrame.Angles(0, 1, 0), v3(16 * s, 1, 16 * s), 0.55)
	Fx.ring(floor.Position, 20 * s, GOLD, 0.8)
	local count = few(c, 20)
	for i = 1, count do
		local out = floor * CFrame.Angles(0, rad(i * 137), 0) * CFrame.new(0, 0, -16 * s * math.sqrt(i / count))
		if floor:PointToObjectSpace(out.Position).Z > 6 then
			continue
		end
		later(c, 0.06 + i * 0.012, function()
			local top = out * CFrame.new(0, 9, 0)
			local p = Fx.neon(v3(0.12, 0.6, 0.12), top, if i % 3 == 0 then CREAM else GOLD)
			p.Transparency = 0.1
			Fx.fade(p, 0.7, { Size = v3(0.03, 7, 0.03), CFrame = out * CFrame.new(0, 3.5, 0) })
		end)
	end
end

local function bomb(c: Context, ground: Vector3, size: number, colour: Color3)
	local from = ground + v3(0, 13, 0)
	local p = Fx.mesh("fx_note", facing(from), size, colour, NEON)
	if not p then
		return
	end
	p.Transparency = 0.05
	local fall = 0.16 / c.speed
	local low = ground + v3(0, 1, 0)
	local at = Fx.fit("fx_note", facing(from) - from + low, v3(size, size, size))
	TweenService:Create(p, TweenInfo.new(fall, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { CFrame = at }):Play()
	Debris:AddItem(p, fall)
	task.delay(fall, function()
		Fx.ring(ground, size * 1.7, colour, 0.35)
		sparks(CFrame.new(low) * CFrame.Angles(rad(90), 0, 0), few(c, 6), 24, 50, colour)
	end)
end

-- the verses: heavy notes drop on the foes, each verse closer to the middle and a step brighter
function melodin.verse(c: Context)
	local s = 1 + c.reach
	local turn = c.index
	local colour = if turn <= 2 then ROSE elseif turn == 3 then HOT else GOLD
	local middle = CFrame.new(c.floor) * c.cf.Rotation * CFrame.new(0, 0.1, -8)
	-- only the pose is in the air, the root stays on the ground
	local tilt, way = if turn == 3 then -40 elseif turn >= 4 then -12 else -24, if turn <= 2 then 1 else -1
	strum(c.cf * CFrame.new(0, 4.2, -1), 6.4, tilt, way, colour, 0.3)
	local count = few(c, 7)
	for i = 1, count do
		local out = middle
			* CFrame.Angles(0, rad(i * 360 / count + turn * 25), 0)
			* CFrame.new(0, 0, -(17 - turn * 3) * s * between(0.7, 1))
		later(c, i * 0.018, function()
			bomb(c, out.Position, 2.2 + turn * 0.25, colour)
		end)
	end
end

-- she waits at the top and every note comes back to her
function melodin.crescendo(c: Context)
	local her = c.cf * CFrame.new(0, 4.6, 0)
	local count = few(c, 14)
	for i = 1, count do
		later(c, i * 0.014, function()
			local out = her * CFrame.Angles(rad(between(-40, 30)), rad(i * 360 / count), 0) * CFrame.new(0, 0, -9)
			local line = CFrame.lookAt(out.Position, her.Position)
			strings(line, 1, 0, 6, tone(i), 0.3)
		end)
	end
	local ring = her * CFrame.Angles(rad(12), 0, 0)
	flow("fx_ring", GOLD, 0.25, ring, v3(10, 1, 10), ring, v3(1, 1.4, 1), 0.34)
end

-- the last chord comes down with her
function melodin.finale(c: Context)
	local s = 1 + c.reach
	local floor = CFrame.new(c.floor) * c.cf.Rotation
	star((floor * CFrame.new(0, 2.6, -2.5)).Position, CREAM, 4.2, 0.24)
	Fx.shock(floor.Position, 20 * s, HOT, 0.65)
	for i = 0, 2 do
		later(c, 0.05 + i * 0.09, function()
			Fx.ring(floor.Position, (22 - i * 5) * s, if i == 1 then CREAM elseif i == 0 then GOLD else ROSE, 0.65)
		end)
	end
	local rays = few(c, 12)
	for i = 1, rays do
		local out = floor * CFrame.Angles(0, rad(i * 360 / rays + 15), 0)
		strings(out * CFrame.new(0, 0.3, -3), 5, 1.6, 20 * s, if i % 2 == 0 then CREAM else ROSE, 0.6, 12)
	end
	-- fountains of colour in two rounds, low enough to look over
	for i = 1, few(c, 12) do
		local far = if i % 2 == 0 then 8 else 14
		later(c, far * 0.012, function()
			local at = floor * CFrame.Angles(0, rad(i * 30), 0) * CFrame.new(0, 0, -far * s)
			flow(
				"fx2_starburst",
				if i % 2 == 0 then HOT else ROSE,
				0.25,
				at,
				v3(0.8, 0.6, 0.8),
				at * CFrame.Angles(0, 0.6, 0),
				v3(3.4, 1.8, 3.4),
				0.45
			)
			note(at.Position, at.Position + v3(0, between(4, 7), 0), 1.7, tone(i), 0.9)
		end)
	end
	sparks(floor * CFrame.new(0, 1, 0) * CFrame.Angles(rad(90), 0, 0), few(c, 34), 60, 60, GOLD, 1.2)
end

return melodin
