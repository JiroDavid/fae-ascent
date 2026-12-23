--!strict
-- the effects of the undra kit. Data/Kits/undra.luau names them (fx = "ebb") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
-- water is glass with a thin foam edge, so it reads as a body of water at night and does not glow like a lamp
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local MAIN = Color3.fromRGB(48, 136, 245)
local FOAM = Color3.fromRGB(196, 242, 255)
local DEEP = Color3.fromRGB(18, 66, 170)
local GLASS = Enum.Material.Glass
local NEON = Enum.Material.Neon
local FEET = 2.9
local rad = math.rad

local undra = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

local function floorOf(c: Context): CFrame
	return c.cf * CFrame.new(0, -FEET, 0)
end

-- others get fewer pieces, so four healers on one screen stay cheap
local function few(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.5)
end

local function later(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- runs every frame for some seconds, or until the move is over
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
	material: Enum.Material,
	from: CFrame,
	small: Vector3,
	to: CFrame,
	big: Vector3,
	time: number,
	after: number?
)
	local p = Fx.mesh(name, from, small, colour, material)
	if p then
		p.Transparency = clear
		Fx.morph(p, name, to, big, time, after)
	end
end

-- travels at full strength first and only then sinks away, for a wave that has to be seen arriving
local function roll(
	c: Context,
	name: string,
	colour: Color3,
	clear: number,
	material: Enum.Material,
	from: CFrame,
	small: Vector3,
	to: CFrame,
	big: Vector3,
	time: number,
	sink: number
)
	local p = Fx.mesh(name, from, small, colour, material)
	if not p then
		return
	end
	p.Transparency = clear
	local at, size = Fx.fit(name, to, big)
	local t = time / c.speed
	local info = TweenInfo.new(t, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(p, info, { CFrame = at, Size = size }):Play()
	task.delay(t, function()
		Fx.morph(p, name, to * CFrame.new(0, -0.4, -2), big * Vector3.new(1.08, 0.15, 1.3), sink)
	end)
	Debris:AddItem(p, t + sink / c.speed + 1)
end

-- one swept sheet of water: glass body, a deeper one behind it, foam along the lip.
-- way is 1 for a blow that goes to the right and -1 for one that goes to the left
local function sheet(cf: CFrame, radius: number, tilt: number, way: number, thick: number, time: number)
	local name = if Fx.has("fx_slash") then "fx_slash" else "fx2_crescent"
	local base = cf * CFrame.Angles(0, 0, rad(if way > 0 then tilt else 180 + tilt))
	-- size, thickness, transparency, turn at the start and at the end
	local layers = {
		{ 1, thick, 0.25, 34, -30 },
		{ 0.86, thick * 0.7, 0.4, 44, -14 },
		{ 1.04, thick * 0.22, 0.1, 30, -38 },
	}
	for i, layer in layers do
		local r = radius * layer[1]
		flow(
			name,
			if i == 1 then MAIN elseif i == 2 then DEEP else FOAM,
			layer[3],
			if i == 3 then NEON else GLASS,
			base * CFrame.Angles(0, rad(layer[4]), 0),
			Vector3.new(r * 0.78, layer[2], r * 0.78),
			base * CFrame.Angles(0, rad(layer[5]), 0),
			Vector3.new(r * 1.06, layer[2] * 0.25, r * 1.06),
			if i == 3 then time * 0.75 else time
		)
	end
end

local function drops(at: CFrame): (Part, ParticleEmitter)
	local anchor = Fx.neon(Vector3.one * 0.2, at, FOAM)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = Fx.TEX.spark
	e.Color = ColorSequence.new(FOAM, MAIN)
	e.LightEmission, e.LightInfluence = 0.45, 0.2
	-- drawn out along the way they fly, the plain star reads as glitter and not as water
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Squash = NumberSequence.new(1.6)
	e.Rate = 0
	e.Parent = anchor
	return anchor, e
end

-- drops thrown along the look of cf that fall down again
local function spray(cf: CFrame, count: number, speed: number, spread: number, size: number?)
	local anchor, e = drops(cf)
	e.Size = NumberSequence.new(size or 0.9, 0.1)
	e.Lifetime = NumberRange.new(0.3, 0.75)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.Acceleration = Vector3.new(0, -70, 0)
	e.Drag = 1.5
	e.SpreadAngle = Vector2.new(spread, spread)
	e.EmissionDirection = Enum.NormalId.Front
	e:Emit(count)
	Debris:AddItem(anchor, 1)
end

-- a crown of water standing up where something struck
local function crown(at: CFrame, wide: number, tall: number, time: number)
	local small, big = Vector3.new(wide * 0.35, tall * 0.5, wide * 0.35), Vector3.new(wide, tall, wide)
	flow("fx_splash", MAIN, 0.25, GLASS, at, small, at, big, time)
	local turned = at * CFrame.Angles(0, 0.5, 0)
	flow("fx_splash", FOAM, 0.3, NEON, turned, small * 0.6, turned, big * Vector3.new(0.62, 1.1, 0.62), time * 0.6)
end

local function ripple(at: Vector3, size: number, time: number, colour: Color3?)
	Fx.ring(at, size, colour or MAIN, time)
end

-- a bead of water that flies from one point to another and is drunk up there
local function bead(from: Vector3, to: Vector3, size: number, time: number, after: number)
	local way = to - from
	local lie = if way.Magnitude > 0.1
		then CFrame.lookAt(from, to) * CFrame.Angles(rad(-90), 0, 0)
		else CFrame.new(from)
	flow(
		"fx_drop",
		if math.random() < 0.4 then FOAM else MAIN,
		0.15,
		GLASS,
		lie,
		Vector3.new(size, size * 1.6, size),
		lie + way,
		Vector3.new(size * 0.3, size, size * 0.3),
		time,
		after
	)
end

-- what her water leaves on a body: it bursts away from her in drops and one thin round of foam
function undra.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAt(at, at + flat) else CFrame.new(at)
	local near = way * CFrame.new(0, 0.3, 1)
	local size = if heavy then 1.5 else 1
	local burst = near * CFrame.Angles(rad(-90), 0, 0)
	local small, big = Vector3.new(0.8, 0.4, 0.8) * size, Vector3.new(2.6, 1.7, 2.6) * size
	flow("fx_splash", MAIN, 0.15, GLASS, burst, small, burst, big, 0.3)
	flow("fx_splash", FOAM, 0.2, NEON, burst, small * 0.6, burst, big * Vector3.new(0.6, 0.9, 0.6), 0.2)
	spray(near * CFrame.Angles(rad(25), 0, 0), if heavy then 16 else 9, 26, 40, 0.8)
end

---------------------------------------------------------------- the staff is never dry

-- drops run off the head of the staff for as long as she moves it
function undra.flow(c: Context)
	local anchor, e = drops(CFrame.new(c.tip()))
	e.Size = NumberSequence.new(0.55, 0.05)
	e.Lifetime = NumberRange.new(0.25, 0.5)
	e.Speed = NumberRange.new(0.5, 2.5)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Acceleration = Vector3.new(0, -26, 0)
	e.Rate = if c.mine then 45 else 20
	follow(c, c.move.duration, function()
		anchor.CFrame = CFrame.new(c.tip())
	end)
	c.cleanup(function()
		e.Enabled = false
		Debris:AddItem(anchor, 0.6)
	end)
	Debris:AddItem(anchor, (c.move.duration + 1) / c.speed)
end

---------------------------------------------------------------- the combo

-- a rising sheet from low right to high left
function undra.ebb(c: Context)
	sheet(c.cf * CFrame.new(0, 0.2, -1.4), 6.5 * (1 + c.reach), -28, -1, 2.2, 0.32)
	spray(c.cf * CFrame.new(-1, 0.6, -5) * CFrame.Angles(rad(35), rad(60), 0), few(c, 14), 26, 24)
	ripple(c.floor + c.cf.LookVector * 3, 4, 0.35)
end

-- a long flat sheet thrown out to the right, with the backwash running the other way under it
function undra.backwash(c: Context)
	local r = 7.4 * (1 + c.reach)
	sheet(c.cf * CFrame.new(0, 0.7, -1), r, 3, 1, 1.5, 0.34)
	Fx.streaks(c.cf * CFrame.new(1.5, 0.8, -5) * CFrame.Angles(0, rad(-65), 0), FOAM, few(c, 5), 3.2)
	later(c, 0.05, function()
		sheet(c.cf * CFrame.new(0, -1.6, -0.4), r * 0.66, -4, -1, 0.8, 0.3)
	end)
	spray(c.cf * CFrame.new(3, 0.7, -4) * CFrame.Angles(rad(12), rad(-70), 0), few(c, 12), 34, 16)
end

-- the butt end cracks the ground open like a puddle: straight down, a crown stands up
function undra.heel(c: Context)
	local at = floorOf(c) * CFrame.new(-1, 0, -5.5)
	local s = 1 + c.reach
	sheet(c.cf * CFrame.new(-0.4, 0.6, -1.2), 5.4 * s, 84, 1, 1.2, 0.24)
	crown(at, 3.2 * s, 3.4, 0.42)
	ripple(at.Position, 6 * s, 0.4)
	for i = 1, few(c, 6) do
		local out = at * CFrame.Angles(0, rad(i * 60 + 20), 0)
		local up = out * CFrame.new(0, between(2.5, 4.5), -3.4)
		bead((out * CFrame.new(0, 0.4, -1)).Position, up.Position, 0.4, 0.45, 0)
	end
end

-- hit 1 is a ring of water at the knees, hit 2 climbs out of it
function undra.eddy(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	if c.index <= 1 then
		for _, way in { 0, 180 } do
			sheet(floor * CFrame.new(0, 1.1, 0) * CFrame.Angles(0, rad(way), 0), 6.6 * s, 0, -1, 1.6, 0.42)
		end
		local low = floor * CFrame.new(0, 0.2, 0)
		local turned = low * CFrame.Angles(0, rad(170), 0)
		flow("fx_gust", DEEP, 0.35, GLASS, low, Vector3.new(2.5, 2, 2.5), turned, Vector3.new(7 * s, 1, 7 * s), 0.6)
		return
	end
	sheet(c.cf * CFrame.new(0, 0.6, -0.8), 7 * s, -42, -1, 2, 0.36)
	local turned = floor * CFrame.Angles(0, rad(150), 0)
	local tall = Vector3.new(4.6 * s, 2, 4.6 * s)
	flow("fx_funnel", MAIN, 0.5, GLASS, floor, Vector3.new(3.4, 0.5, 3.4), turned, tall, 0.45)
	spray(c.cf * CFrame.new(-1, 1.5, -4) * CFrame.Angles(rad(55), rad(40), 0), few(c, 16), 32, 26)
end

-- before the finisher the staff carries a crest of water round over her head
function undra.crest(c: Context)
	local disc = Fx.mesh("fx_gust", c.cf * CFrame.new(0, 3.2, 0), 2, MAIN, GLASS)
	if not disc then
		return
	end
	disc.Transparency = 0.35
	follow(c, 0.22, function(t)
		local over = c.root.CFrame * CFrame.new(0, 3.2 + t * 2, 0) * CFrame.Angles(rad(8), t * 22, 0)
		disc.CFrame, disc.Size = Fx.fit("fx_gust", over, Vector3.new(2 + t * 12, 2.2, 2 + t * 12))
	end)
	later(c, 0.22, function()
		Fx.fade(disc, 0.16, {})
	end)
	c.cleanup(function()
		Debris:AddItem(disc, 0.3)
	end)
end

-- the breaker: a curl of water falls over her shoulder and bursts in front, the bolt leaves out of it
function undra.breaker(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	local at = floor * CFrame.new(-0.5, 0, -7)
	sheet(c.cf * CFrame.new(-0.3, 1.6, -0.6), 7.6 * s, 78, 1, 2.6, 0.34)
	local curl = floor * CFrame.new(0, 0.6, -2)
	flow("fx_wave", MAIN, 0.2, GLASS, curl, Vector3.new(1.6, 3.2, 1.8), at, Vector3.new(3.4 * s, 1.6, 2.6), 0.5)
	later(c, 0.04, function()
		crown(at, 4.6 * s, 3.4, 0.5)
		ripple(at.Position, 9 * s, 0.5)
	end)
	later(c, 0.12, function()
		ripple(at.Position, 6 * s, 0.5, FOAM)
	end)
	Fx.flare((c.cf * CFrame.new(-1, 0, -6)).Position, FOAM, 4.5, 0.16)
	spray(at * CFrame.new(0, 1, 0) * CFrame.Angles(rad(38), 0, 0), few(c, 26), 40, 38, 1.1)
end

---------------------------------------------------------------- Q, Healing Rain

-- the floor gives its water up: a thin sheet is dragged round her feet and beads run to the staff
function undra.scoop(c: Context)
	local floor = floorOf(c)
	sheet(floor * CFrame.new(0, 0.35, -0.5), 6, 0, 1, 0.7, 0.55)
	for i = 1, few(c, 12) do
		local out = (floor * CFrame.Angles(0, rad(i * 30), 0) * CFrame.new(0, 0.2, -between(5, 8))).Position
		later(c, i * 0.018, function()
			bead(out, c.tip(), between(0.25, 0.45), 0.3, 0)
		end)
	end
end

local THIN = Vector3.new(0.28, 0.9, 0.28)

local function raindrop(c: Context, ground: Vector3, ringed: boolean)
	local drop = Fx.mesh("fx_drop", CFrame.new(ground + Vector3.yAxis * 14), THIN, FOAM, GLASS)
	if not drop then
		return
	end
	drop.Transparency = 0.1
	local fall = 0.22 / c.speed
	local at = Fx.fit("fx_drop", CFrame.new(ground), THIN)
	TweenService:Create(drop, TweenInfo.new(fall, Enum.EasingStyle.Linear), { CFrame = at }):Play()
	Debris:AddItem(drop, fall)
	task.delay(fall, function()
		if ringed then
			ripple(ground, 1.8, 0.4, FOAM)
		else
			crown(CFrame.new(ground), 0.9, 1, 0.3)
		end
	end)
end

-- everything goes up in one thread, opens like a flower and comes down as rain
function undra.rainfall(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	local sky = floor * CFrame.new(0.8, 15, 0)
	local thread = Fx.neon(Vector3.new(0.5, 7, 0.5), CFrame.new(c.tip() + Vector3.yAxis * 2.5), FOAM)
	thread.Transparency = 0.15
	Fx.fade(thread, 0.3, { CFrame = sky, Size = Vector3.new(0.08, 12, 0.08) })
	local foot = floor * CFrame.new(0.8, 0, 0)
	local risen = foot * CFrame.new(0, 1, 0) * CFrame.Angles(0, rad(200), 0)
	flow("fx_funnel", MAIN, 0.4, GLASS, foot, Vector3.new(1.2, 1, 1.2), risen, Vector3.new(2.6, 4.4, 2.6), 0.55)
	later(c, 0.1, function()
		-- the flower in the sky: a wide thin splash, upside down
		local open = sky * CFrame.Angles(math.pi, 0, 0)
		local wide = Vector3.new(11 * s, 1.4, 11 * s)
		flow("fx_splash", MAIN, 0.35, GLASS, open, Vector3.new(1.5, 0.6, 1.5), open, wide, 0.75)
		ripple(sky.Position, 12 * s, 0.7, FOAM)
	end)
	ripple(floor.Position, 15 * s, 0.7)
	for i = 1, few(c, 26) do
		local out = floor * CFrame.Angles(0, between(0, math.pi * 2), 0) * CFrame.new(0, 0, -between(2, 15 * s))
		later(c, 0.22 + i * 0.032, function()
			raindrop(c, out.Position, i % 2 == 0)
		end)
	end
end

---------------------------------------------------------------- E, Bubble Shell

-- two ribbons wind up round her while she turns on her toe
function undra.swirl(c: Context)
	local name = if Fx.has("fx_slash") then "fx_slash" else "fx2_crescent"
	for i, way in { 0, math.pi } do
		local ribbon = Fx.mesh(name, c.cf, 1, if i == 1 then MAIN else FOAM, if i == 1 then GLASS else NEON)
		if ribbon then
			ribbon.Transparency = if i == 1 then 0.25 else 0.35
			follow(c, 0.38, function(t)
				local r = 3.4 + math.sin(t / 0.38 * math.pi) * 1.4
				-- she turns to the right, so does the water
				local at = c.cf * CFrame.new(0, -2.4 + t * 12, 0) * CFrame.Angles(rad(10), way - t * 17, 0)
				ribbon.CFrame, ribbon.Size = Fx.fit(name, at, Vector3.new(r, if i == 1 then 3 else 0.8, r))
			end)
			later(c, 0.38, function()
				Fx.fade(ribbon, 0.2, {})
			end)
			c.cleanup(function()
				Debris:AddItem(ribbon, 0.4)
			end)
		end
	end
end

-- the shell swells out of her palm until it stands over everybody, then thins like a soap bubble
function undra.shell(c: Context)
	local r = 13 * (1 + c.reach)
	local floor = floorOf(c)
	local palm = c.cf * CFrame.new(-1.6, 0.6, -2.4)
	local film = Fx.neon(Vector3.one * 2, palm, MAIN, Enum.PartType.Ball)
	film.Material, film.Transparency = Enum.Material.ForceField, 0.05
	Fx.fade(film, 0.95, { CFrame = floor, Size = Vector3.one * r * 2 })
	local skin = Fx.neon(Vector3.one * 1.6, palm, FOAM, Enum.PartType.Ball)
	-- not glass: a ball that size mirrors the sun as a white blot
	skin.Material, skin.Transparency = NEON, 0.86
	Fx.fade(skin, 0.7, { CFrame = floor, Size = Vector3.one * r * 1.9 })
	local cage = floor * CFrame.Angles(0, 0.8, 0)
	flow("fx_shield", FOAM, 0.6, NEON, palm, Vector3.one * 0.8, cage, Vector3.one * r * 0.82, 0.55)
	-- the foot of the shell pushes a low wave outwards, that is what shoves the foes
	local arms = few(c, 8)
	for i = 1, arms do
		local out = floor * CFrame.Angles(0, rad(i * 360 / arms), 0)
		local near, far = out * CFrame.new(0, 0, -2.5), out * CFrame.new(0, -0.1, -r * 0.92)
		flow("fx_wave", MAIN, 0.3, GLASS, near, Vector3.new(1.2, 0.7, 0.8), far, Vector3.new(4.2, 1.5, 1.4), 0.6)
	end
	ripple(floor.Position, r, 0.55, FOAM)
	-- both arms are thrown open: water leaves the staff and the palm to their own sides
	spray(CFrame.lookAt(c.cf.Position, c.tip()) * CFrame.new(0, 0, -3), few(c, 10), 26, 22)
	spray(palm * CFrame.Angles(rad(15), rad(40), 0), few(c, 10), 26, 26)
	for _ = 1, few(c, 9) do
		local out = floor * CFrame.Angles(0, between(0, 6.28), 0) * CFrame.new(0, between(0.5, 3), -between(4, r))
		local small = Fx.neon(Vector3.one * 0.3, CFrame.new(out.Position), FOAM, Enum.PartType.Ball)
		small.Material, small.Transparency = GLASS, 0.35
		Fx.fade(small, between(0.8, 1.2), {
			CFrame = CFrame.new(out.Position + Vector3.new(between(-1, 1), between(4, 7), between(-1, 1))),
			Size = Vector3.one * between(0.7, 1.4),
		}, 0.15)
	end
end

---------------------------------------------------------------- R, Undertow

local POOL = 13

-- the line goes out: a thin cord of water from the staff to where it bites
function undra.cast(c: Context)
	local at = floorOf(c) * CFrame.new(0, 0, -POOL)
	local tip = c.tip()
	local hook = at.Position + Vector3.yAxis * 0.4
	local long = (hook - tip).Magnitude
	local along = CFrame.lookAt(tip, hook)
	for i, thick in { 0.7, 0.25 } do
		local cord =
			Fx.neon(Vector3.new(thick, thick, 1), along * CFrame.new(0, 0, -0.5), if i == 1 then MAIN else FOAM)
		cord.Material = if i == 1 then GLASS else NEON
		cord.Transparency = 0.2
		TweenService:Create(cord, TweenInfo.new(0.06 / c.speed), {
			Size = Vector3.new(thick, thick, long),
			CFrame = along * CFrame.new(0, 0, -long / 2),
		}):Play()
		later(c, 0.07, function()
			Fx.fade(cord, 0.35, { Size = Vector3.new(0.05, 0.05, long) })
		end)
	end
	later(c, 0.05, function()
		crown(at, 2.8, 2.6, 0.4)
		ripple(at.Position, 6, 0.4, FOAM)
	end)
	sheet(c.cf * CFrame.new(0, 1.4, -0.8), 6, 72, 1, 1, 0.26)
end

-- the pool turns at the far end of the staff, quicker and quicker, and draws the floor in
function undra.whirl(c: Context)
	local at = floorOf(c) * CFrame.new(0, 0.1, -POOL)
	local r = 8 * (1 + c.reach)
	local layers = {
		{ name = "fx_gust", colour = MAIN, clear = 0.3, wide = r, tall = 3, up = 0, material = GLASS },
		{ name = "fx_gust", colour = FOAM, clear = 0.55, wide = r * 0.62, tall = 5, up = 0.5, material = NEON },
		{ name = "fx_funnel", colour = DEEP, clear = 0.45, wide = r * 0.42, tall = 1.1, up = 0, material = GLASS },
	}
	for _, look in layers do
		local spin = Fx.mesh(look.name, at, 1, look.colour, look.material)
		if spin then
			spin.Transparency = look.clear
			follow(c, 0.34, function(t)
				local wide = look.wide * math.min(t / 0.12, 1)
				local turned = at * CFrame.new(0, look.up, 0) * CFrame.Angles(0, t * (9 + t * 26), 0)
				spin.CFrame, spin.Size = Fx.fit(look.name, turned, Vector3.new(wide, look.tall, wide))
			end)
			later(c, 0.34, function()
				local home = at * CFrame.new(0, look.up, POOL * 0.6) * CFrame.Angles(0, 9, 0)
				Fx.morph(spin, look.name, home, Vector3.new(1, look.tall, 1), 0.3)
			end)
			c.cleanup(function()
				Debris:AddItem(spin, 0.7)
			end)
		end
	end
	for i = 1, few(c, 10) do
		local out = at * CFrame.Angles(0, rad(i * 36), 0) * CFrame.new(3, 0.3, -r)
		later(c, i * 0.025, function()
			bead(out.Position, at.Position + Vector3.yAxis * 0.4, 0.45, 0.3, 0)
		end)
	end
end

-- the whole pool comes home: two walls close from the sides and rush past her
function undra.haul(c: Context)
	local floor = floorOf(c)
	local back = floor * CFrame.Angles(0, math.pi, 0)
	for _, side in { -1, 1 } do
		roll(
			c,
			"fx_wave",
			if side < 0 then MAIN else DEEP,
			0.2,
			GLASS,
			floor * CFrame.new(side * 6, 0, -POOL - 3) * CFrame.Angles(0, math.pi + side * rad(16), 0),
			Vector3.new(3.4, 1.4, 1.6),
			-- turned round, so in front of her is the far side of the wave
			back * CFrame.new(side * -2, 0, 4.5),
			Vector3.new(2.2, 2.6, 1.8),
			0.24,
			0.4
		)
	end
	sheet(c.cf * CFrame.new(0, 0, -1), 7, 10, 1, 1.8, 0.36)
	for i = 1, few(c, 7) do
		local from = (floor * CFrame.new(between(-6, 6), between(0.4, 3), -between(9, 18))).Position
		Fx.streaks(CFrame.lookAt(from, c.cf.Position), FOAM, 1, 3)
		bead(from, (c.cf * CFrame.new(between(-1, 1), -1, -3)).Position, 0.5, 0.35, i * 0.015)
	end
	later(c, 0.2, function()
		local at = floor * CFrame.new(0, 0, -3.5)
		crown(at, 4, 3.2, 0.45)
		ripple(at.Position, 7, 0.45, FOAM)
	end)
end

---------------------------------------------------------------- C, Tidal Wave

-- the sea draws back before it comes: rings close on her instead of opening
function undra.ebbing(c: Context)
	local floor = floorOf(c) * CFrame.new(0, 0.2, 0)
	local open, shut = Vector3.new(11, 1.5, 11), Vector3.new(1.2, 1.5, 1.2)
	for i = 0, 2 do
		later(c, i * 0.08, function()
			flow("fx_ring", if i == 1 then FOAM else MAIN, 0.35, NEON, floor, open, floor, shut, 0.5)
		end)
	end
	for i = 1, few(c, 8) do
		local from = floor * CFrame.new(between(-7, 7), 0.3, -between(6, 16))
		bead(from.Position, (floor * CFrame.new(1.5, 0.3, 3)).Position, 0.5, 0.45, i * 0.02)
	end
end

local function wave(c: Context, wide: number, tall: number, far: number, time: number)
	local floor = floorOf(c)
	-- fx_wave is 2.4 wide and 1.54 tall for a scale of 1
	local x, y = wide / 2.4, tall / 1.54
	local function layer(
		colour: Color3,
		clear: number,
		material: Enum.Material,
		from: Vector3,
		small: Vector3,
		to: Vector3,
		big: Vector3,
		slower: number,
		sink: number
	)
		local size = Vector3.new(x, y, y)
		local start, stop = floor * CFrame.new(from), floor * CFrame.new(to)
		roll(c, "fx_wave", colour, clear, material, start, size * small, stop, size * big, time * slower, sink)
	end
	local v = Vector3.new
	layer(MAIN, 0.18, GLASS, v(0, -0.3, -3), v(0.5, 0.4, 0.6), v(0, 0, -far), v(1, 1, 0.9), 1, 0.6)
	layer(DEEP, 0.3, GLASS, v(0, -0.4, -1.4), v(0.6, 0.3, 0.7), v(0, -0.2, 2 - far), v(1.12, 0.7, 1.1), 1.06, 0.7)
	-- foam riding on the lip
	local lip = v(0, tall * 0.06, -far - 0.3)
	layer(FOAM, 0.5, NEON, v(0, 0.2, -3.3), v(0.48, 0.42, 0.2), lip, v(0.96, 0.99, 0.3), 1, 0.25)
	local steps = few(c, 6)
	for i = 1, steps do
		-- the wave eases out, so the spray is placed where it is by then
		local k = i / steps
		local ahead = 3 + (far - 3) * (1 - (1 - k) * (1 - k))
		later(c, time * k, function()
			for _, side in { -1, 1 } do
				local at = floor * CFrame.new(side * wide * (0.25 + 0.25 * k), 0.6, -ahead)
				spray(at * CFrame.Angles(rad(40), rad(-side * 55), 0), few(c, 5), 24, 24, 1)
			end
		end)
	end
end

-- the first wave, scooped up from behind her: narrow and quick, it climbs as it goes
function undra.swell(c: Context)
	sheet(c.cf * CFrame.new(0, -0.4, -1), 7.5, -58, -1, 2.6, 0.4)
	wave(c, 11 * (1 + c.reach), 5.5, 27, 0.42)
	ripple(c.floor + c.cf.LookVector * 3, 7, 0.4)
end

-- the second is a wall as wide as the street, and the floor stays wet after it
function undra.wall(c: Context)
	local s = 1 + c.reach
	local floor = floorOf(c)
	Fx.flare((c.cf * CFrame.new(0, 0.6, -3.6)).Position, FOAM, 5, 0.14)
	wave(c, 21 * s, 10, 34, 0.6)
	Fx.shock((floor * CFrame.new(0, 0, -3)).Position, 9, MAIN, 0.45)
	for i = 1, few(c, 5) do
		later(c, 0.1 + i * 0.08, function()
			local at = floor * CFrame.new(between(-7, 7) * s, 0.1, -i * 6)
			flow("fx_ring", MAIN, 0.45, GLASS, at, Vector3.new(2, 1, 2), at, Vector3.new(6, 1, 6), 0.9)
		end)
	end
	later(c, 0.6, function()
		local at = floor * CFrame.new(0, 0, -34)
		crown(at, 8 * s, 4.6, 0.6)
		spray(at * CFrame.new(0, 2, 0) * CFrame.Angles(rad(55), 0, 0), few(c, 26), 42, 50, 1.2)
	end)
end

---------------------------------------------------------------- X, Moonlit Deluge

-- the tide comes in from all sides while she makes her round
function undra.tide(c: Context)
	local floor = floorOf(c) * CFrame.new(0, 0.15, 0)
	local pool = Fx.mesh("fx_gust", floor, 1, DEEP, GLASS)
	if pool then
		pool.Transparency = 0.5
		follow(c, 0.8, function(t)
			local r = 16 - 11 * (t / 0.8) ^ 1.5
			pool.CFrame, pool.Size = Fx.fit("fx_gust", floor * CFrame.Angles(0, t * 5, 0), Vector3.new(r, 2 + t * 3, r))
		end)
		later(c, 0.8, function()
			Fx.fade(pool, 0.4, {})
		end)
		c.cleanup(function()
			Debris:AddItem(pool, 0.6)
		end)
	end
	for i = 1, few(c, 22) do
		later(c, i * 0.032, function()
			local out = floor * CFrame.Angles(0, i * 1.1, 0) * CFrame.new(0, 0.3, -between(10, 17))
			bead(out.Position, (floor * CFrame.new(0, between(0.3, 2), 0)).Position, between(0.4, 0.8), 0.5, 0)
		end)
	end
	later(c, 0.35, function()
		ripple(floor.Position, 14, 0.8)
	end)
end

-- a pillar of water carries her up and stands under her until she comes down
function undra.rise(c: Context)
	local floor = floorOf(c)
	-- marks rise f62 and fall f150
	local stands = 1.45
	local layers = {
		{ name = "fx_tornado", colour = MAIN, clear = 0.4, wide = 2.3, turn = 7, material = GLASS },
		{ name = "fx_funnel", colour = DEEP, clear = 0.55, wide = 3, turn = -4, material = GLASS },
		{ name = "fx_tornado", colour = FOAM, clear = 0.75, wide = 1.7, turn = 11, material = NEON },
	}
	for i, look in layers do
		local pillar = Fx.mesh(look.name, floor, 1, look.colour, look.material)
		if pillar then
			pillar.Transparency = look.clear
			follow(c, stands, function(t)
				-- she is about four studs up at the top, the pillar ends under her feet
				local tall = math.max(4.6 * math.min(t / 0.36, 1) / 3.05, 0.1)
				local wide = look.wide * (1 + math.sin(t * 7 + i) * 0.06)
				local turned = floor * CFrame.Angles(0, t * look.turn, 0)
				pillar.CFrame, pillar.Size = Fx.fit(look.name, turned, Vector3.new(wide, tall, wide))
			end)
			later(c, stands, function()
				Fx.morph(pillar, look.name, floor, Vector3.new(6, 0.2, 6), 0.35)
			end)
			c.cleanup(function()
				Debris:AddItem(pillar, 0.5)
			end)
		end
	end
	crown(floor, 5, 3, 0.5)
	ripple(floor.Position, 10, 0.5, FOAM)
end

-- the moon answers: a pale disc over her and soft drops of light for everybody on her side
function undra.moon(c: Context)
	local r = 20 * (1 + c.reach)
	local floor = floorOf(c)
	local high = CFrame.new(c.tip() + Vector3.yAxis * 3)
	local disc = Fx.neon(Vector3.new(0.15, 1, 1), high * CFrame.Angles(0, 0, rad(90)), FOAM, Enum.PartType.Cylinder)
	disc.Transparency = 0.45
	local pop = TweenInfo.new(0.25 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	TweenService:Create(disc, pop, { Size = Vector3.new(0.15, 7, 7) }):Play()
	later(c, 0.3, function()
		Fx.fade(disc, 0.8, { Size = Vector3.new(0.05, 9, 9) })
	end)
	local turned = high * CFrame.Angles(0, 1.6, 0)
	flow("fx_rune_circle", MAIN, 0.35, NEON, high, Vector3.one, turned, Vector3.new(6.5, 1, 6.5), 0.9, 0.15)
	Fx.flare(c.tip(), FOAM, 5, 0.25)
	for i = 0, 1 do
		later(c, i * 0.16, function()
			ripple(floor.Position, r * (1 - i * 0.3), 0.8, if i == 0 then MAIN else FOAM)
		end)
	end
	for i = 1, few(c, 24) do
		local out = (floor * CFrame.Angles(0, i * 2.4, 0) * CFrame.new(0, 0, -between(2, r))).Position
		later(c, 0.1 + i * 0.025, function()
			bead(out + Vector3.yAxis * between(9, 12), out, 0.4, 0.6, 0)
		end)
	end
end

-- the wheel over her head gathers the sea into one body
function undra.wheel(c: Context)
	local sea = Fx.neon(Vector3.one, c.cf * CFrame.new(0, 10, 0), MAIN, Enum.PartType.Ball)
	sea.Material, sea.Transparency = GLASS, 0.3
	local belt = Fx.mesh("fx_gust", sea.CFrame, 1, FOAM, NEON)
	if belt then
		belt.Transparency = 0.45
	end
	-- it falls with the staff: marks wheel f108 and hit2 f156
	local lands = 0.8
	follow(c, lands, function(t)
		local size = 2 + 8 * math.min(t / 0.6, 1)
		local fall = math.clamp((t - 0.7) / 0.1, 0, 1)
		local at = c.cf * CFrame.new(0, 11.5 - 9 * fall * fall, -8 * fall)
		sea.Size = Vector3.new(size, size, size)
		sea.CFrame = at * CFrame.Angles(0, t * 9, 0)
		if belt then
			local round = at * CFrame.Angles(rad(12), t * 14, 0)
			belt.CFrame, belt.Size = Fx.fit("fx_gust", round, Vector3.new(size * 0.85, 3, size * 0.85))
		end
	end)
	later(c, lands, function()
		Fx.fade(sea, 0.12, {})
		if belt then
			Fx.fade(belt, 0.12, {})
		end
	end)
	c.cleanup(function()
		Debris:AddItem(sea, 0.2)
		if belt then
			Debris:AddItem(belt, 0.2)
		end
	end)
	for i = 1, few(c, 14) do
		later(c, i * 0.03, function()
			local out = c.cf * CFrame.Angles(0, i * 1.7, 0) * CFrame.new(0, between(-2, 6), -between(7, 11))
			bead(out.Position, (c.cf * CFrame.new(0, 11, 0)).Position, 0.6, 0.35, 0)
		end)
	end
end

-- the sea lands
function undra.deluge(c: Context)
	local r = 22 * (1 + c.reach)
	local at = floorOf(c) * CFrame.new(0, 0, -8)
	Fx.flare(at.Position + Vector3.yAxis * 2, FOAM, 8, 0.16)
	-- the body flattens where it falls
	local mass = Fx.neon(Vector3.new(10, 10, 10), at * CFrame.new(0, 3.5, 0), MAIN, Enum.PartType.Ball)
	mass.Material, mass.Transparency = GLASS, 0.2
	Fx.fade(mass, 0.35, { CFrame = at, Size = Vector3.new(15, 15, 15) })
	crown(at, r * 0.55, 8, 0.7)
	Fx.shock(at.Position, r * 0.9, MAIN, 0.6)
	-- waves run out to the edge of the hit
	local arms = few(c, 12)
	for i = 1, arms do
		local out = at * CFrame.Angles(0, rad(i * 360 / arms), 0)
		local near, far = out * CFrame.new(0, 0, -4), out * CFrame.new(0, 0, -r * 0.88)
		local big = Vector3.new(if c.mine then 5 else 9, 3, 2.2)
		local colour = if i % 3 == 0 then DEEP else MAIN
		roll(c, "fx_wave", colour, 0.22, GLASS, near, Vector3.new(1.6, 1.4, 1.2), far, big, 0.42, 0.6)
	end
	for i = 1, 3 do
		later(c, i * 0.09, function()
			ripple(at.Position, r * (0.5 + i * 0.17), 0.7, if i == 2 then FOAM else MAIN)
		end)
	end
	local jets = few(c, 9)
	for i = 1, jets do
		local out = at * CFrame.Angles(0, rad(i * 360 / jets + 12), 0) * CFrame.new(0, 0, -r * between(0.3, 0.65))
		later(c, 0.05 + (i % 3) * 0.05, function()
			local colour = if i % 2 == 0 then FOAM else MAIN
			local tall = Vector3.new(1, between(4, 6.5), 1)
			flow("fx_drop", colour, 0.25, GLASS, out, Vector3.new(1.8, 0.5, 1.8), out * CFrame.new(0, 1, 0), tall, 0.6)
		end)
	end
	spray(at * CFrame.new(0, 2, 0) * CFrame.Angles(rad(80), 0, 0), few(c, 50), 60, 70, 1.3)
	-- what went up comes down as a last short rain
	for i = 1, few(c, 22) do
		local out = (at * CFrame.Angles(0, i * 2.4, 0) * CFrame.new(0, 0, -between(2, r * 0.9))).Position
		later(c, 0.45 + i * 0.025, function()
			bead(out + Vector3.yAxis * 11, out, 0.35, 0.4, 0)
			if i % 4 == 0 then
				ripple(out, 2.4, 0.5, FOAM)
			end
		end)
	end
end

return undra
