--!strict
-- the effects of the zephyrin kit. Data/Kits/zephyrin.luau names them (fx = "touch") and Casts.luau calls them, for your
-- own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: air drawn with a fine soft brush, in the race's green. Every blow has a wide layered cut (SlashFx) on the
-- way the point really goes, drawn at contact out of the clip of the block body (art/combat/r6/races6/night_rapier*.py),
-- and a thrust lays a lance of light on the steel with rings round it, because it is hidden behind the body. A plain
-- blade (wood, iron) has the same shapes in pale steel and none of the wind. Nothing but the fields of an ability is
-- seen longer than 0.3 s.
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Imbue = require(Shared.Rules.Imbue)

local Client = script.Parent.Parent
local Body6 = require(Client:WaitForChild("Body6"))
local BladeTrail = require(Client:WaitForChild("BladeTrail"))
local Fx = require(Client:WaitForChild("SkillFx"))
local SlashFx = require(Client:WaitForChild("SlashFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local RACE = SlashFx.colours("zephyrin")
local STEEL = SlashFx.colours("zephyrin", true)
local JADE = RACE.body:Lerp(RACE.deep, 0.5)
local MINT = RACE.body
local PALE = RACE.core
local MOSS = RACE.deep
-- the longest anything that is not a field of an ability is seen
local MOST = SlashFx.MOST
local DUST = Color3.fromRGB(168, 186, 172)
local SOIL = Color3.fromRGB(38, 52, 44)
local STONE = Color3.fromRGB(104, 112, 106)
local UP = Vector3.yAxis
local rad = math.rad

local zephyrin = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- the lab's slow motion, 1 everywhere else
local function pace(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

local function after(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- fewer loose pieces for somebody else's move
local function some(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.5)
end

-- runs every frame for some seconds, then or when it is stopped calls done once
local function play(seconds: number, run: (number) -> (), done: () -> ()): () -> ()
	local passed, over = 0, false
	local link: RBXScriptConnection
	local function stop()
		if not over then
			over = true
			link:Disconnect()
			done()
		end
	end
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * pace()
		if passed >= seconds then
			stop()
		else
			run(passed)
		end
	end)
	return stop
end

-- the caster's facing, standing on the ground
local function ground(c: Context, up: number): CFrame
	return CFrame.new(c.floor + Vector3.new(0, up, 0)) * c.cf.Rotation
end

local function towards(from: Vector3, to: Vector3): CFrame
	local steep = math.abs((to - from).Unit.Y) > 0.98
	return CFrame.lookAt(from, to, if steep then Vector3.xAxis else UP)
end

-- the real blade: its point, with -Z on along the steel, and how long it is
local function steel(c: Context): (CFrame, number)
	local blade = c.char:FindFirstChild("Blade")
	if blade and blade:IsA("BasePart") then
		return blade.CFrame * CFrame.new(0, 0, -blade.Size.Z / 2), blade.Size.Z
	end
	local hand, tip = c.hand().Position, c.tip()
	return towards(hand, tip).Rotation + tip, (tip - hand).Magnitude
end

---------------------------------------------------------------- the brush

-- one layer of a stroke: share of its width, how see-through and how bright it is
type Layer = { wide: number, clear: number, glow: number, colour: Color3 }
type Strip = { anchor: Part, joints: { Attachment }, beams: { { Beam } }, layers: { Layer } }

local WIND: { Layer } = {
	{ wide = 1, clear = 0.5, glow = 0.35, colour = JADE },
	{ wide = 0.34, clear = 0.08, glow = 0.75, colour = PALE },
}
local SPEAR: { Layer } = {
	{ wide = 1, clear = 0.52, glow = 0.4, colour = JADE },
	{ wide = 0.5, clear = 0.2, glow = 0.65, colour = MINT },
	{ wide = 0.22, clear = 0, glow = 0.95, colour = PALE },
}
-- the same stroke off a blade with no magic in it
local BARE: { Layer } = {
	{ wide = 1, clear = 0.6, glow = 0.05, colour = STEEL.deep },
	{ wide = 0.5, clear = 0.25, glow = 0.1, colour = STEEL.body },
	{ wide = 0.22, clear = 0, glow = 0.4, colour = STEEL.core },
}
-- far away or in the background
local HAZE: { Layer } = {
	{ wide = 1, clear = 0.66, glow = 0.2, colour = MOSS },
	{ wide = 0.55, clear = 0.55, glow = 0.35, colour = MINT },
}

-- a soft stroke through some joints. flat: it lies the way its joints say, otherwise it turns to the camera
local function strip(cf: CFrame, count: number, layers: { Layer }, flat: boolean): Strip
	local anchor = Fx.neon(Vector3.one * 0.05, cf, JADE)
	anchor.Transparency, anchor.Name = 1, "Wind"
	local s: Strip = { anchor = anchor, joints = {}, beams = {}, layers = layers }
	for k = 1, count do
		local at = Instance.new("Attachment")
		at.Parent = anchor
		s.joints[k] = at
	end
	for i, layer in layers do
		local row = {}
		for k = 1, count - 1 do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = s.joints[k], s.joints[k + 1]
			beam.FaceCamera, beam.Segments = not flat, 4
			beam.LightInfluence, beam.LightEmission = 0, layer.glow
			beam.Color, beam.ZOffset = ColorSequence.new(layer.colour), i * 0.12
			beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
			beam.Width0, beam.Width1 = 0, 0
			beam.Parent = anchor
			row[k] = beam
		end
		s.beams[i] = row
	end
	return s
end

-- lays it out: points in the space of its anchor, see 0 is there and 1 is gone
local function lay(s: Strip, points: { Vector3 }, across: { Vector3 }?, widths: { number }, see: number)
	local count = #s.joints
	-- what passes right in front of the lens thins out
	local eye = s.anchor.CFrame:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position)
	local wide = {}
	for k, at in s.joints do
		wide[k] = widths[k] * math.clamp(((points[k] - eye).Magnitude - 4) / 5, 0, 1)
		local along = points[math.min(k + 1, count)] - points[math.max(k - 1, 1)]
		if along.Magnitude > 1e-3 then
			local x = along.Unit
			local y = if across then across[k] else (if math.abs(x.Y) > 0.9 then Vector3.xAxis else UP)
			y -= x * y:Dot(x)
			if y.Magnitude > 1e-3 then
				at.CFrame = CFrame.fromMatrix(points[k], x, y.Unit)
			end
		end
	end
	for i, layer in s.layers do
		local clear = NumberSequence.new(math.clamp(layer.clear + (1 - layer.clear) * see, 0, 1))
		for k, beam in s.beams[i] do
			local curve = (points[k + 1] - points[k]).Magnitude / 3
			beam.CurveSize0, beam.CurveSize1 = curve, curve
			beam.Width0, beam.Width1 = wide[k] * layer.wide, wide[k + 1] * layer.wide
			beam.Transparency = clear
		end
	end
end

type Path = (number) -> (Vector3, Vector3)
type Run = { layers: { Layer }?, count: number?, draw: number?, stay: number? }

-- wind that runs along a path (0 to 1), pointed at both ends: most of it is there at once, then it is wiped off from
-- its beginning
local function thread(cf: CFrame, path: Path, width: number, time: number, run: Run?)
	local look: Run = run or {}
	local count = look.count or 12
	time = math.min(time, MOST)
	local s = strip(cf, count, look.layers or WIND, true)
	local draw, stay = look.draw or 0.05, look.stay or 0.03
	local gone = math.max(time - draw - stay, 0.05)
	local function place(t: number)
		local fade = math.clamp((t - draw - stay) / gone, 0, 1)
		local head = 0.45 + 0.55 * math.clamp(t / draw, 0, 1)
		local tail = 0.85 * fade ^ 1.4
		local points, across, widths = {}, {}, {}
		for k = 1, count do
			local x = (k - 1) / (count - 1)
			points[k], across[k] = path(tail + (head - tail) * x)
			widths[k] = width * (1 - 0.7 * fade) * math.sin(math.pi * x ^ 1.2)
		end
		lay(s, points, across, widths, fade ^ 1.6)
	end
	place(0)
	play(time, place, function()
		s.anchor:Destroy()
	end)
end

-- a screw of wind round -Z of cf: seen from behind it is a whorl that runs away from you
local function coil(
	cf: CFrame,
	long: number,
	from: number,
	to: number,
	turns: number,
	width: number,
	time: number,
	run: Run?
)
	local first = between(0, 6.28)
	thread(cf, function(u)
		local a, r = first + u * turns * 6.28, from + (to - from) * u
		local out = Vector3.new(math.cos(a), math.sin(a), 0)
		return out * r - Vector3.zAxis * long * u, out * 0.85 - Vector3.zAxis * 0.5
	end, width * between(0.8, 1.2), time, run)
end

-- a ribbon of wind round an upright axis: from and to are angle (to the left, the way she turns), radius and height
local function swirl(axis: CFrame, from: { number }, to: { number }, width: number, time: number, run: Run?)
	local look: Run = run or { draw = time * 0.45, stay = 0.02 }
	thread(axis, function(u)
		local a, r = from[1] + (to[1] - from[1]) * u, from[2] + (to[2] - from[2]) * u
		local out = Vector3.new(-math.sin(a), 0, -math.cos(a))
		return out * r + UP * (from[3] + (to[3] - from[3]) * u), out * 0.6 + UP * 0.8
	end, width * between(0.75, 1.25), time, look)
end

-- a straight soft line that is pointed at both ends, thins out and is gone
local function line(from: Vector3, to: Vector3, width: number, time: number, stay: number, layers: { Layer }?)
	time = math.min(time, MOST)
	local cf = towards(from, to)
	local long = (to - from).Magnitude
	local s = strip(cf, 5, layers or SPEAR, false)
	local function place(t: number)
		local fade = math.clamp((t - stay) / (time - stay), 0, 1)
		local points, widths = {}, {}
		for k = 1, 5 do
			local x = (k - 1) / 4
			points[k] = Vector3.new(0, 0, -long * (0.7 * fade + (1 - 0.7 * fade) * x))
			widths[k] = width * (1 - 0.8 * fade) * math.sin(math.pi * x)
		end
		lay(s, points, nil, widths, fade ^ 1.5)
	end
	place(0)
	play(time, place, function()
		s.anchor:Destroy()
	end)
end

-- streaks that start wide round at and close to one point far ahead: a line that goes straight away from the camera has
-- no length on the screen, these have
local function rays(
	at: CFrame,
	count: number,
	wide: number,
	back: number,
	ahead: number,
	width: number,
	time: number,
	layers: { Layer }?
)
	local first = between(0, 6.28)
	for i = 1, count do
		local a = first + i * 6.28 / count + between(-0.35, 0.35)
		local out = Vector3.new(math.cos(a), math.sin(a), 0) * wide * between(0.6, 1.1)
		local from = at * CFrame.new(out + Vector3.zAxis * back * between(0.4, 1))
		local to = at * CFrame.new(out * 0.12 - Vector3.zAxis * ahead * between(0.6, 1))
		line(from.Position, to.Position, width * between(0.6, 1.2), time * between(0.8, 1.1), 0.05, layers or WIND)
	end
end

---------------------------------------------------------------- loose pieces

type Burst = {
	texture: string,
	colour: ColorSequence,
	size: NumberSequence,
	life: number,
	speed: number,
	spread: number,
	drag: number?,
	pull: number?,
	glow: number?,
	clear: number?,
	-- pressed flat and laid along its way
	squash: number?,
	-- a moving picture
	moving: boolean?,
	-- the space it comes from; inward: from the rim of it to the middle
	area: Vector3?,
	inward: boolean?,
}

local function burst(at: CFrame, count: number, b: Burst)
	local long = math.min(b.life, MOST)
	local anchor = Fx.neon(b.area or Vector3.one * 0.2, at, JADE)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color, e.Size = b.texture, b.colour, b.size
	e.LightEmission, e.LightInfluence = b.glow or 0.6, if b.glow == 0 then 0.7 else 0
	local clear = b.clear or 0
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, if b.inward then 1 else clear),
		NumberSequenceKeypoint.new(0.3, clear),
		NumberSequenceKeypoint.new(0.65, clear + (1 - clear) * 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime, e.Speed = NumberRange.new(long * 0.5, long), NumberRange.new(b.speed * 0.4, b.speed)
	e.SpreadAngle, e.EmissionDirection = Vector2.new(b.spread, b.spread), Enum.NormalId.Front
	e.Drag, e.Acceleration = b.drag or 0, UP * (b.pull or 0)
	if b.squash then
		e.Orientation, e.Squash = Enum.ParticleOrientation.VelocityParallel, NumberSequence.new(b.squash)
	else
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-60, 60)
	end
	if b.moving then
		e.FlipbookLayout, e.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
	end
	if b.inward then
		e.Shape, e.ShapeInOut = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeInOut.Inward
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	end
	local speed = pace()
	e.TimeScale, e.Rate, e.Parent = speed, 0, anchor
	e:Emit(count)
	Debris:AddItem(anchor, long / speed + 0.02)
end

local GREEN = ColorSequence.new({
	ColorSequenceKeypoint.new(0, PALE),
	ColorSequenceKeypoint.new(0.35, MINT),
	ColorSequenceKeypoint.new(1, JADE),
})

-- hairs of air thrown on along -Z of at
local function needles(at: CFrame, count: number, speed: number, spread: number, size: number, bare: boolean?)
	burst(at, count, {
		texture = Fx.TEX.spark,
		colour = if bare then ColorSequence.new(STEEL.core, STEEL.body) else GREEN,
		size = NumberSequence.new(0.42 * size, 0.04),
		life = 0.3,
		speed = speed,
		spread = spread,
		drag = 4,
		squash = 2.2,
	})
end

local DRIFT: { Layer } = { { wide = 1, clear = 0.6, glow = 0, colour = DUST } }

-- dust that the wind pulls along the floor: a flat soft smear, never clouds
local function smear(from: Vector3, to: Vector3, width: number, time: number)
	local way = to - from
	local side = way:Cross(UP)
	if side.Magnitude < 0.1 then
		return
	end
	side = side.Unit
	local bend = between(-0.7, 0.7)
	thread(CFrame.new(from), function(u)
		return way * u + side * bend * math.sin(math.pi * u), side
	end, width, time, { layers = DRIFT, count = 8, draw = 0.08, stay = 0.08 })
end

-- a few smears that leave a place the way she faces
local function dust(c: Context, at: Vector3, size: number, count: number)
	for _ = 1, some(c, math.ceil(count / 2)) do
		local way = CFrame.Angles(0, rad(between(-75, 75)), 0):VectorToWorldSpace(c.cf.LookVector)
		local from = at + UP * 0.15 + way * 0.4
		smear(from, from + way * size * between(0.8, 1.3), size * between(0.3, 0.45), 0.28)
	end
end

-- one short light, small enough to stay where the blow was
local function light(c: Context, at: Vector3, range: number, time: number)
	if not c.mine then
		return
	end
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(at), MINT)
	anchor.Transparency = 1
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Brightness = MINT, math.min(range, 14), 1.6
	lamp.Parent = anchor
	TweenService:Create(lamp, TweenInfo.new(time / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time / c.speed)
end

-- something small on the wind: it is thrown, turns over and sinks

-- leaves go out round -Z of at and on along it
local function leaves(c: Context, at: CFrame, count: number, wide: number, far: number, time: number?)
	local n = some(c, count)
	local half = math.ceil(n / 2)
	local life = math.min(time or MOST, MOST) / c.speed
	Fx.fling(at, "leaf", JADE, half, far, 0.55, math.clamp(wide * 14, 25, 70), life)
	Fx.fling(at, "leaf", MINT, n - half, far * 0.8, 0.45, math.clamp(wide * 14, 25, 70), life)
end

-- crumbs of the ground where the point went into it
local function chips(c: Context, at: Vector3, count: number, far: number)
	local up = CFrame.lookAlong(at, Vector3.new(0.01, 1, 0))
	Fx.fling(up, "chip", STONE, some(c, count), far, 0.45, 60, MOST / c.speed)
end

---------------------------------------------------------------- what the blade does

-- how far ahead of the point the blow still reaches
local function beyond(c: Context, tip: Vector3): number
	local shape = c.move.shape
	if shape and shape.kind == "line" then
		return math.clamp(shape.front * (1 + c.reach) + c.cf:PointToObjectSpace(tip).Z, 3, 8)
	end
	return 5
end

-- a thrust: a bright lance lies on the steel as long as the blow stands, then it leaves the blade forwards. Wind screws
-- on round it and opens, that is what is seen of it from behind
local function lance(c: Context, size: number, coils: number, reach: number?, bare: boolean?)
	-- the body takes the pose of this frame right after its effects were called
	task.defer(function()
		local at, long = steel(c)
		local ahead = reach or beyond(c, at.Position)
		local s = strip(at, 7, if bare then BARE else SPEAR, false)
		local ride = 0.05 + 0.03 * size
		local time = ride + 0.16
		local function place(t: number)
			if t < ride and c.char.Parent then
				s.anchor.CFrame = (steel(c))
			end
			local go = math.clamp((t - ride) / (time - ride), 0, 1)
			local head = -ahead * (0.75 + 0.25 * math.min(t / 0.03, 1))
			local tail = long * 0.85 + (-ahead * 0.7 - long * 0.85) * (1 - (1 - go) ^ 2)
			local points, widths = {}, {}
			for k = 1, 7 do
				local x = (k - 1) / 6
				points[k] = Vector3.new(0, 0, tail + (head - tail) * x)
				widths[k] = 0.95 * size * (1 - 0.7 * go) * math.sin(math.pi * x ^ 1.15)
			end
			lay(s, points, nil, widths, go ^ 1.6)
		end
		place(0)
		play(time, place, function()
			s.anchor:Destroy()
		end)
		Fx.burstStar(at.Position, 2.3 * size, if bare then STEEL.core else PALE, 0.09)
		needles(at, some(c, math.ceil(7 * size)), 62, 8, size, bare)
		rays(at, some(c, 6), 2.3 * size, 4.5, ahead, 0.5 * size, 0.2, if bare then BARE else nil)
		-- wind is the race's, a plain blade has none
		for i = 1, if bare then 0 else coils do
			after(c, 0.018 * i, function()
				local from = steel(c) * CFrame.new(0, 0, 2 - i * 0.7)
				coil(from, ahead + 1.5, 0.5 * size, (1.4 + 0.7 * i) * size, 0.55, 1.2 * size, 0.2 + 0.04 * i)
			end)
		end
	end)
end

-- a soft curve through points, u from 0 to 1
local function on(points: { Vector3 }, u: number): Vector3
	local x = 1 + u * (#points - 1)
	local k = math.clamp(math.floor(x), 1, #points - 1)
	local t = x - k
	local b, d = points[k], points[k + 1]
	local a, e = points[k - 1] or b, points[k + 2] or d
	return b + (d - a) * t / 2 + (a * 2 - b * 5 + d * 4 - e) * t ^ 2 / 2 + (b * 3 - a - d * 3 + e) * t ^ 3 / 2
end

type Wake = { width: number, time: number, grow: number, travel: number?, layers: { Layer }? }

-- the air a cut tears loose: it is drawn where the point really goes for some seconds, then it lets go of the blade,
-- opens and flies on
local function wake(c: Context, seconds: number, look: Wake)
	local count = 16
	local points: { Vector3 } = {}
	local s = strip(CFrame.new(c.cf.Position), count, look.layers or WIND, true)
	local middle = c.cf.Position
	local forward = c.cf.LookVector * (look.travel or 0)
	local freed: number? = nil
	local live = true
	c.cleanup(function()
		live = false
	end)
	local fly = math.min(look.time, MOST)
	play(seconds + fly, function(t)
		if t < seconds and live and not freed then
			local tip = (steel(c) * CFrame.new(0, 0, 0.3)).Position
			local last = points[#points]
			if not last or (tip - last).Magnitude > 0.35 then
				table.insert(points, tip)
			end
			middle = c.root.Position
		else
			freed = freed or t
		end
		if #points < 3 then
			return
		end
		local go = if freed then math.clamp((t - freed) / fly, 0, 1) else 0
		local out = 1 - (1 - go) ^ 2
		local places, across, widths = {}, {}, {}
		for k = 1, count do
			local x = (k - 1) / (count - 1)
			-- the beginning of the cut is wiped off first
			local from = on(points, 0.45 * go + (1 - 0.45 * go) * x) - middle
			across[k] = if from.Magnitude > 0.1 then from.Unit else UP
			places[k] = from * (1 + look.grow * out) + forward * out + middle - s.anchor.Position
			widths[k] = look.width * (1 - 0.6 * go) * math.sin(math.pi * x ^ 1.3)
		end
		lay(s, places, across, widths, go ^ 1.5)
	end, function()
		s.anchor:Destroy()
	end)
end

-- light runs up the blade from the guard and blinks on the point
local function glint(c: Context, time: number)
	local s = strip(c.cf, 3, SPEAR, false)
	play(time, function(t)
		local at, long = steel(c)
		s.anchor.CFrame = at
		local z = long * (1 - t / time)
		lay(s, { Vector3.new(0, 0, z + 1.1), Vector3.new(0, 0, z), Vector3.new(0, 0, z - 0.7) }, nil, { 0, 0.55, 0 }, 0)
	end, function()
		s.anchor:Destroy()
		if c.char.Parent then
			Fx.flare(c.tip(), MINT, 1.5, 0.14)
		end
	end)
end

-- the way the point is going, from the point on
local function cutting(c: Context): CFrame
	local tip = c.tip()
	return towards(tip, tip + (BladeTrail.way(c.char) or c.cf.LookVector))
end

local CUT: { Layer } = {
	{ wide = 1, clear = 0.18, glow = 0.25, colour = JADE },
	{ wide = 0.55, clear = 0.2, glow = 0.45, colour = MINT },
	{ wide = 0.2, clear = 0, glow = 0.8, colour = PALE },
}

-- one wide curved cut in the plane across the look of cf: degrees, 0 is up and positive to the right
local function slice(cf: CFrame, radius: number, from: number, to: number, width: number, time: number)
	thread(cf, function(u)
		local a = rad(from + (to - from) * u)
		local out = Vector3.new(math.sin(a), math.cos(a), 0)
		return out * radius, out
	end, width, time, { layers = CUT, count = 14, draw = 0.05, stay = time * 0.4 })
end

-- what the point leaves on a body: air goes in as a needle and comes out behind him as a small whorl
function zephyrin.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X, from.Y, at.Z)
	if (flat - from).Magnitude < 0.1 then
		return
	end
	local size = if heavy then 1.45 else 1
	local spot = towards(from, flat).Rotation + at + UP * 0.3
	Fx.burstStar(at + UP * 0.3 - spot.LookVector * 0.5, 2.4 * size, PALE, 0.1)
	local turn = between(0, 360)
	local a = rad(turn)
	local off = CFrame.new(-math.sin(a) * 1.6 * size, -math.cos(a) * 1.6 * size, 0)
	slice(spot * CFrame.Angles(rad(between(-25, 25)), 0, 0) * off, 2.2 * size, turn - 75, turn + 75, 0.9 * size, 0.2)
	needles(spot * CFrame.new(0, 0, -0.8), if heavy then 12 else 6, 44 * size, 26, size)
end

---------------------------------------------------------------- where the point goes

local function plain(c: Context): boolean
	return Imbue.plain(c.char:GetAttribute("Make"), c.move)
end

local function lookOf(c: Context): SlashFx.Look
	return { race = "zephyrin", plain = plain(c), weight = SlashFx.weightOf(c.char, "zephyrin") }
end

local function clipName(c: Context): string?
	local name = "zephyrin_" .. (c.move.clip or "")
	return if c.char:GetAttribute("Body6") and Body6.has(name) then name else nil
end

-- the clip frame of the hit this event is on
local function contact(c: Context): number
	local at = if c.index > 1 and c.move.again then c.move.again[c.index - 1] else c.move.hit
	return math.floor((at or 0) * 60 + 0.5)
end

-- the fist on a frame of the clip, -Z towards the point
local function fist(c: Context, name: string, frame: number): CFrame
	local cf = Body6.sample(name, frame / 60).cf
	return c.cf * cf.Torso * cf.RA * cf.RW
end

-- the wide layered cut over the outer half of the blade's way, from `before` frames ahead of contact to `after` past it
local function swept(c: Context, before: number, past: number, wide: number?)
	local name = clipName(c)
	if not name then
		return
	end
	local long = (c.tip() - c.hand().Position).Magnitude
	local hit = contact(c)
	local places: { Vector3 }, out: { Vector3 } = {}, {}
	for half = (hit - before) * 2, (hit + past) * 2 do
		local hand = fist(c, name, half / 2)
		table.insert(places, hand.Position + hand.LookVector * long)
		table.insert(out, hand.LookVector)
	end
	SlashFx.path(places, out, long * 0.55 * (wide or 1), lookOf(c))
end

-- a thrust: from behind the blade is hidden by the body, so wide rings stand round its way
local function pierce(c: Context, size: number)
	local name = clipName(c)
	local long = (c.tip() - c.hand().Position).Magnitude
	local hand = if name then fist(c, name, contact(c)) else (steel(c))
	local from = if name then hand.Position else c.hand().Position
	local cf = CFrame.lookAlong(from, if name then hand.LookVector else (c.tip() - from).Unit)
	local look = lookOf(c)
	SlashFx.thrust(cf, long + 3 * size, look)
	SlashFx.ring(cf * CFrame.new(0, 0, -long * 0.8), 2.4 * size, look)
end

---------------------------------------------------------------- the combo

-- a cut begins: Crosswind, and the two of the ultimate
function zephyrin.edge(c: Context)
	if c.move.ultimate then
		wake(c, 0.18, { width = 2.6, time = 0.36, grow = 0.45, travel = 9, layers = SPEAR })
	else
		wake(c, 0.17, { width = 1.5, time = 0.22, grow = 0.22, travel = 1.5 })
	end
end

function zephyrin.touch(c: Context)
	pierce(c, 1)
	lance(c, 1, 1, nil, plain(c))
end

-- the flat wind cut across
function zephyrin.flick(c: Context)
	swept(c, 2, 3)
	local bare = plain(c)
	task.defer(function()
		local cut = cutting(c)
		Fx.burstStar(cut.Position, 2.2, if bare then STEEL.core else PALE, 0.09)
		needles(cut, some(c, 12), 50, 14, 1, bare)
		if not bare then
			leaves(c, cut, 2, 0.8, 4)
		end
	end)
end

-- from under the guard: dust jumps off the floor where she drops, and the line climbs
function zephyrin.under(c: Context)
	swept(c, 3, 3)
	pierce(c, 1.1)
	lance(c, 1.1, 1, nil, plain(c))
	dust(c, c.floor + c.cf.LookVector * 3.2, 4.2, 6)
end

function zephyrin.two(c: Context)
	local size = if c.index == 1 then 0.85 else 1.2
	pierce(c, size)
	lance(c, size, if c.index == 1 then 0 else 1, nil, plain(c))
end

-- once round on one foot: the point winds a thread of air over her head
function zephyrin.turn(c: Context)
	local bare = plain(c)
	wake(c, 0.22, { width = 1.2, time = 0.2, grow = 0.12, layers = if bare then BARE else nil })
	if not bare then
		SlashFx.after(c.char, { race = "zephyrin", copies = 2, apart = 0.06 })
	end
	dust(c, c.floor + c.cf.LookVector * 0.9, 2.6, 4)
end

-- down to the floor and ripped up to the sky: the widest cut of the five
function zephyrin.arabesque(c: Context)
	local bare = plain(c)
	swept(c, 3, 5, 1.4)
	pierce(c, 1.5)
	lance(c, 1.65, 2, nil, bare)
	if not bare then
		task.defer(function()
			local at = steel(c)
			leaves(c, at, 6, 2.4, 6)
			light(c, at.Position, 10, 0.18)
		end)
	end
	dust(c, c.floor + c.cf.LookVector * 2.7, 5, 6)
end

---------------------------------------------------------------- Q: skylark thrust

-- long smears of dust along her lane, from this far ahead to that far
local function drag(c: Context, from: number, to: number)
	for i = 1, some(c, 3) do
		local side = c.cf.RightVector * (i - 2) * 1.5
		local low = c.floor + side + UP * 0.15
		after(c, i * 0.025, function()
			local look = c.cf.LookVector
			smear(low + look * (from + i), low + look * (to - between(0, 2)), between(1.1, 1.7), 0.28)
		end)
	end
end

-- what stands this far ahead is taken off its feet for a moment
local function toss(c: Context, ahead: number, radius: number, height: number)
	local HitReact = require(Client:WaitForChild("HitReact")) :: any
	HitReact.lift(c.floor + c.cf.LookVector * ahead, radius, height)
end

function zephyrin.salute(c: Context)
	glint(c, 0.13)
end

local GALE: { Layer } = {
	{ wide = 1, clear = 0.22, glow = 0.3, colour = MINT },
	{ wide = 0.34, clear = 0, glow = 0.75, colour = PALE },
}
-- side the ribbon starts on, how far it bows out and up, width
local BLADES = { { 1, 1.8, 1.6, 2.3 }, { -1, -1.6, 0.2, 1.8 }, { 0.3, 0.6, 2.6, 1.1 } }

-- the whole way she goes is one long bent blade of wind: ribbons that cross, from where she stood to where she stops
function zephyrin.leave(c: Context)
	local look, right = c.cf.LookVector, c.cf.RightVector
	local start = c.root.Position - look * 1.5
	local stop = start + look * 3
	local floor = c.floor
	local ribbons = {}
	for i = 1, #BLADES do
		ribbons[i] = strip(CFrame.new(start), 12, GALE, false)
	end
	play(0.3, function(t)
		if t < 0.12 and c.char.Parent then
			stop = c.root.Position + look * 3
		end
		local fade = math.clamp((t - 0.13) / 0.17, 0, 1)
		local tail = 0.85 * fade ^ 1.3
		for i, s in ribbons do
			local side, bow, high, width = table.unpack(BLADES[i])
			local points, widths = {}, {}
			for k = 1, 12 do
				local x = (k - 1) / 11
				local u = tail + (1 - tail) * x
				local arch = math.sin(math.pi * u)
				local out = right * (side * math.cos(math.pi * u) + bow * arch) + UP * high * arch
				points[k] = start:Lerp(stop, u) + out - start
				widths[k] = width * (1 - 0.6 * fade) * math.sin(math.pi * x ^ 1.2)
			end
			lay(s, points, nil, widths, fade ^ 1.5)
		end
	end, function()
		for _, s in ribbons do
			s.anchor:Destroy()
		end
	end)
	-- once she has arrived: stretched air along the way, and the dust under it
	after(c, 0.07, function()
		local way = stop - start
		for i = 1, some(c, 7) do
			local out = right * between(-3.2, 3.2) + UP * between(-1.4, 2.4)
			local from = between(0, 0.45)
			line(
				start + way * from + out,
				start + way * (from + between(0.35, 0.55)) + out,
				between(0.22, 0.4),
				0.22 + i * 0.008,
				0.05,
				WIND
			)
		end
		local long = Vector3.new(way.X, 0, way.Z)
		for i = -1, 1 do
			local from = Vector3.new(start.X, floor.Y + 0.15, start.Z) + right * i * 1.5
			smear(from + long * between(0, 0.2), from + long * between(0.75, 1), between(1.2, 1.8), 0.45)
		end
	end)
end

-- she is a bird for three frames: two long wings open from her shoulders
function zephyrin.skylark(c: Context)
	pierce(c, 1.4)
	lance(c, 1, 0, 6)
	-- she stops: one clean cut across the far end
	local far = c.cf.Rotation + c.root.Position + c.cf.LookVector * 4
	slice(far * CFrame.Angles(rad(-20), 0, rad(-32)) * CFrame.new(0, -4.5, 0), 5.5, -75, 75, 2.4, 0.3)
	drag(c, -12, 8)
	toss(c, 3, 14, 1.8)
	task.defer(function()
		-- she lies flat in the air, her shoulders are an arm behind the fist
		local back = c.cf.Rotation + (c.hand().Position + c.cf:VectorToWorldSpace(Vector3.new(-1.2, 1, 3)))
		for side = -1, 1, 2 do
			for i = 0, some(c, 3) - 1 do
				local lift, long = rad(40 - i * 22), 6.6 - i * 1.5
				local way = back:VectorToWorldSpace(Vector3.new(side * math.cos(lift), math.sin(lift), 0.55).Unit)
				local over = back:VectorToWorldSpace(Vector3.new(-side * math.sin(lift), math.cos(lift), 0))
				local root = back:PointToWorldSpace(Vector3.new(side * 0.9, -i * 0.15, i * 0.35))
				Fx.feather(root, way, over, long, 1.1 - i * 0.18, 0.28, { MOSS, if i == 1 then MINT else JADE, PALE })
			end
		end
		leaves(c, steel(c), 6, 2.6, 6)
		light(c, c.tip(), 11, 0.2)
	end)
end

function zephyrin.land(c: Context)
	dust(c, c.floor + c.cf.LookVector * 3.8, 4.4, 6)
end

---------------------------------------------------------------- E: hundred petals

-- the middle of what the combo cuts, chest high
local function heart(c: Context): CFrame
	return c.cf.Rotation + c.root.Position + c.cf.LookVector * 7
end

-- leaves and blades of grass thrown off the outside of a cut
local function blown(c: Context, at: CFrame, angle: number, far: number, count: number)
	local out = at:VectorToWorldSpace(Vector3.new(math.sin(rad(angle)), math.cos(rad(angle)) + 0.2, 0).Unit)
	local way = CFrame.lookAlong(at.Position + out * 2.5, out)
	Fx.fling(way, "leaf", JADE, some(c, count), far, 0.55, 30, MOST / c.speed)
	Fx.fling(way, "leaf", MOSS, some(c, count), far * 0.8, 0.45, 40, 0.26 / c.speed)
end

-- one cut for every touch: the angle it sits at, and how its plane leans so that it shows from the side as well
local CUTS = {
	{ angle = 40, pitch = -25, yaw = 20 },
	{ angle = -100, pitch = 15, yaw = -30 },
	{ angle = 160, pitch = -40, yaw = -10 },
	{ angle = -35, pitch = 10, yaw = 35 },
	{ angle = 95, pitch = -15, yaw = -35 },
}

function zephyrin.petal(c: Context)
	local cut = CUTS[(c.index - 1) % #CUTS + 1]
	local at = heart(c) * CFrame.Angles(rad(cut.pitch), rad(cut.yaw), 0)
	-- the circle of the cut sits off the middle, so it sweeps past him and not round him
	local a = rad(cut.angle)
	local off = CFrame.new(-math.sin(a) * 1.8, -math.cos(a) * 1.8, 0)
	swept(c, 2, 3)
	-- and its echo on whoever stands in front
	slice(at * off, 4.6, cut.angle - 70, cut.angle + 70, 1.5, 0.24)
	blown(c, at, cut.angle, 6, 3)
	drag(c, 2, 11)
	toss(c, 7, 7, 0.8)
end

-- the point draws its circle: two soft curves gather round him before the last one
function zephyrin.circle(c: Context)
	local at = heart(c)
	for i = 0, 1 do
		thread(at, function(u)
			local a = rad(i * 180 + u * 150)
			local out = Vector3.new(math.sin(a), math.cos(a), 0)
			return out * (5 - 2 * u), out
		end, 1.1, 0.24, { draw = 0.1 })
	end
end

-- the last cut goes through all of it, large, and everything is blown outward
function zephyrin.bloom(c: Context)
	local at = heart(c)
	swept(c, 3, 4, 1.6)
	local tilted = at * CFrame.Angles(rad(-18), 0, rad(-25))
	slice(tilted * CFrame.new(0, -5, 0), 7, -85, 85, 4, MOST)
	for i, cut in CUTS do
		blown(c, at, cut.angle + 25, 9, if i % 2 == 0 then 3 else 4)
	end
	drag(c, 1, 14)
	toss(c, 7, 9, 2.2)
	light(c, at.Position, 11, 0.2)
end

---------------------------------------------------------------- R: gathering gale

-- the air of the whole circle starts to run inwards. The first threads lie on the edge of what it takes
function zephyrin.gather(c: Context)
	local wide = c.move.range * (1 + c.reach)
	local axis = ground(c, 0)
	for i = 1, some(c, 12) do
		after(c, 0.022 * i, function()
			local a, rim = i * 2.4, i % 3 == 1
			local r = if rim then wide * 0.97 else wide * between(0.5, 0.85)
			local y = if rim then 0.35 else between(0.5, 3)
			swirl(
				axis,
				{ a, r, y },
				{ a + (if rim then 1.5 else 2.3), if rim then wide * 0.7 else 3, y + 0.5 },
				if rim then 1.1 else 0.85,
				0.42
			)
		end)
	end
	burst(axis * CFrame.new(0, 1, 0), some(c, 22), {
		texture = Fx.TEX.puff,
		colour = ColorSequence.new(DUST),
		size = NumberSequence.new(1.4, 2.6),
		life = 0.42,
		speed = wide * 1.7,
		spread = 0,
		glow = 0,
		clear = 0.55,
		moving = true,
		area = Vector3.new(wide * 1.8, 1.5, wide * 1.8),
		inward = true,
	})
end

-- shut: the air tightens round the upright blade and stands there with her
function zephyrin.shut(c: Context)
	local axis = ground(c, 0)
	for i = 1, some(c, 4) do
		swirl(axis, { i * 1.57, 5.5, 0.4 + i * 0.5 }, { i * 1.57 + 3.4, 1.9, 1 + i * 0.6 }, 0.8, 0.26, { draw = 0.08 })
	end
	task.defer(function()
		local at, long = steel(c)
		Fx.burstStar(at.Position, 2.8, PALE, 0.1)
		light(c, at.Position, 9, 0.2)
		for i = 0, 1 do
			coil(
				at * CFrame.new(0, 0, long + 0.6),
				long + 2.4,
				1.5 - i * 0.4,
				0.25,
				2,
				0.6,
				0.34 + i * 0.08,
				{ count = 16 }
			)
		end
	end)
	glint(c, 0.14)
	dust(c, c.floor, 4, 6)
	-- a slow thread keeps running while she holds it
	for i = 1, some(c, 3) do
		after(c, 0.03 + i * 0.05, function()
			swirl(axis, { i * 2.1, 2.7, i * 0.8 }, { i * 2.1 + 4, 2.2, 0.6 + i * 1.1 }, 0.5, 0.3)
		end)
	end
end

-- the bow lets go of it: it runs out over the ground to the edge of the circle
function zephyrin.release(c: Context)
	local wide = c.move.range * (1 + c.reach)
	local axis = ground(c, 0)
	swept(c, 2, 4, 1.3)
	task.defer(function()
		local cut = cutting(c)
		Fx.burstStar(cut.Position, 4, PALE, 0.1)
		needles(cut, some(c, 18), 64, 20, 1.3)
		light(c, cut.Position, 12, 0.2)
	end)
	local count = some(c, 12)
	for i = 1, count do
		local a = i * 6.28 / count + between(-0.2, 0.2)
		after(c, (i % 3) * 0.025, function()
			local y = between(0.3, 1.4)
			swirl(
				axis,
				{ a, 2.5, y },
				{ a - between(0.7, 1.2), wide * between(0.85, 0.98), 0.4 },
				1.3,
				0.4,
				{ draw = 0.12 }
			)
		end)
	end
	Fx.dust(c.floor, wide * 0.8, DUST, MOST, some(c, 12))
	leaves(c, axis * CFrame.new(0, 1, 0) * CFrame.Angles(rad(90), 0, 0), 12, wide * 0.55, 3)
end

---------------------------------------------------------------- C: cyclone

-- a screw of air follows the blade from the ground to over her head
function zephyrin.wind(c: Context)
	local axis = ground(c, 0)
	wake(c, 0.33, { width = 1.2, time = 0.26, grow = 0.15 })
	for i = 1, some(c, 6) do
		after(c, 0.05 * i, function()
			-- as high as the point is by then
			local a, y = i * 1.3 - 1.6, 0.2 + i * 0.95
			swirl(axis, { a, 4.4 - i * 0.3, y }, { a + 3.6, 3.4 - i * 0.2, y + 1.2 }, 0.8, 0.36)
		end)
	end
	dust(c, c.floor, 5.5, 8)
end

-- she points, and it goes where she points: it grows on the way until the real one stands there
function zephyrin.send(c: Context)
	local shape = c.move.shape
	local far = if shape and shape.kind == "sphere" then shape.ahead or 13 else 13
	local wide = c.move.range * (1 + c.reach)
	local start = ground(c, 0) * CFrame.new(0.6, 0, -4)
	swept(c, 3, 3, 1.3)
	lance(c, 1.3, 2)
	local TIME = 0.42
	-- the same green as the one that stays (StatusFx)
	local twister = Fx.mesh("fx_tornado", start, 0.5, Color3.fromRGB(34, 110, 78))
	if twister then
		local stop = play(TIME, function(t)
			local x = 1 - (1 - t / TIME) ^ 2
			local at = start * CFrame.new(-0.6 * x, 0, -(far - 4) * x) * CFrame.Angles(0, t * 16, 0)
			local w = 0.8 + 4 * x
			twister.Transparency = 0.75 - 0.2 * x
			twister.CFrame, twister.Size = Fx.fit("fx_tornado", at, Vector3.new(w, 1 + 5.5 * x, w))
		end, function()
			Fx.fade(twister, 0.3, {})
		end)
		c.cleanup(stop)
	end
	for i = 1, 4 do
		after(c, i * 0.075, function()
			local x = 1 - (1 - i * 0.075 / TIME) ^ 2
			local at = start * CFrame.new(0, 0, -(far - 4) * x)
			Fx.dust(at.Position, 2.4 + 2.6 * x, DUST, MOST, some(c, 3))
			for k = 1, some(c, 2) do
				local a = i * 1.9 + k * 3.14
				swirl(at, { a, 0.8 + x, 0.3 }, { a + 4.5, 1.4 + 3.4 * x, 2 + 8 * x }, 1.1, 0.34)
			end
		end)
	end
	-- it has arrived: the ground it takes, once round
	after(c, TIME * 0.7, function()
		local spot = ground(c, 0.35) * CFrame.new(0, 0, -far)
		for i = 1, some(c, 5) do
			swirl(spot, { i * 1.26, wide * 0.97, 0 }, { i * 1.26 + 1.7, wide * 0.8, 0.5 }, 1.1, 0.42)
		end
	end)
end

---------------------------------------------------------------- X: heaven's edge

-- the ground the ultimate really hits: ahead and range in Data/Kits/zephyrin.luau
local AHEAD, WIDE = 12, 18
-- seconds from the salute to the last thrust
local SKY = 2.7

-- the light turns cool and clear on the caster's own screen, and always comes back
local function clearing(c: Context, time: number)
	if not c.mine then
		return
	end
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name, grade.Parent = "ZephyrinSky", Lighting
	TweenService:Create(grade, TweenInfo.new(0.5 / c.speed), {
		Contrast = 0.05,
		Saturation = -0.2,
		TintColor = Color3.fromRGB(214, 240, 226),
	}):Play()
	local lifted = false
	local function lift()
		if lifted then
			return
		end
		lifted = true
		TweenService:Create(grade, TweenInfo.new(0.3 / c.speed), {
			Contrast = 0,
			Saturation = 0,
			TintColor = Color3.new(1, 1, 1),
		}):Play()
		after(c, 0.35, function()
			grade:Destroy()
		end)
	end
	after(c, time, lift)
	c.cleanup(lift)
end

-- arms of cloud turn over the place where it will come down, and the last thrust blows them apart
function zephyrin.heaven(c: Context)
	clearing(c, SKY)
	glint(c, 0.16)
	dust(c, c.floor, 4, 6)
	local axis = ground(c, 24) * CFrame.new(0, 0, -AHEAD)
	local arms: { { strip: Strip, points: { Vector3 }, across: { Vector3 }, widths: { number }, speed: number } } = {}
	for i = 1, some(c, 6) do
		local points, across, widths = {}, {}, {}
		local first, far = i * 1.05 + between(-0.2, 0.2), between(13, 19)
		for k = 1, 11 do
			local x = (k - 1) / 10
			local a, r = first + x * 2.4, far * (1 - 0.8 * x)
			local out = Vector3.new(-math.sin(a), 0, -math.cos(a))
			points[k] = out * r + UP * (i % 3 + 2 * x)
			across[k] = out
			widths[k] = 4.6 * math.sin(math.pi * x ^ 0.9) * between(0.85, 1.15)
		end
		arms[i] = {
			strip = strip(axis, 11, HAZE, true),
			points = points,
			across = across,
			widths = widths,
			speed = 0.8 + 0.25 * (i % 3),
		}
	end
	local cloud = Fx.neon(Vector3.new(26, 2, 26), axis, DUST)
	cloud.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = Fx.TEX.puff, ColorSequence.new(PALE, DUST)
	e.FlipbookLayout, e.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
	e.Size = NumberSequence.new(3, 6.5)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, 0.6),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime, e.Speed = NumberRange.new(0.8, 1.3), NumberRange.new(0.5, 2)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-40, -15)
	e.LightEmission, e.LightInfluence = 0.1, 0.5
	e.Rate, e.TimeScale, e.Parent = some(c, 22), math.min(c.speed, 1), cloud

	local shown = 0
	local stop = play(SKY, function(t)
		local open = math.min(t / 0.9, 1)
		for _, arm in arms do
			arm.strip.anchor.CFrame = axis * CFrame.Angles(0, t * arm.speed, 0)
			if shown < 1 then
				lay(arm.strip, arm.points, arm.across, arm.widths, 1 - open)
			end
		end
		shown = open
	end, function()
		e.Enabled = false
		Debris:AddItem(cloud, MOST / math.min(c.speed, 1))
		play(MOST, function(t)
			local x = t / MOST
			local out = 1 + 0.9 * (1 - (1 - x) ^ 2)
			for _, arm in arms do
				local points = {}
				for k, point in arm.points do
					points[k] = point * out
				end
				lay(arm.strip, points, arm.across, arm.widths, 1 - shown * (1 - x))
			end
		end, function()
			for _, arm in arms do
				arm.strip.anchor:Destroy()
			end
		end)
	end)
	c.cleanup(stop)
end

-- she goes straight up, and the air that carries her goes up round her
function zephyrin.lift(c: Context)
	local axis = ground(c, 0)
	dust(c, c.floor, 7, 9)
	for i = 1, some(c, 6) do
		after(c, 0.03 + 0.035 * i, function()
			local a, y = i * 2.1, 0.2 + i * 0.5
			swirl(axis, { a, 3.4, y }, { a + 4.4, 1.9, y + 5 }, 0.8, 0.44)
		end)
	end
end

-- the sky comes down to the raised point
function zephyrin.peak(c: Context)
	local tip = c.tip()
	line(tip + UP * 14, tip - UP * 1.5, 1.1, 0.4, 0.2)
	for i = 0, 1 do
		after(c, i * 0.05, function()
			coil(
				CFrame.lookAt(tip + UP * 11, tip, Vector3.xAxis),
				10.5,
				3.2 - i,
				0.2,
				2.2,
				0.8,
				0.4,
				{ draw = 0.14, count = 16 }
			)
		end)
	end
	Fx.flare(tip, PALE, 2.4, 0.18)
	light(c, tip, 10, 0.25)
end

-- the storm follows her point down into the ground, and stands round it until she holds still
function zephyrin.plunge(c: Context)
	local reach = 1 + c.reach
	local middle = ground(c, 0) * CFrame.new(0, 0, -AHEAD)
	pierce(c, 1.6)
	lance(c, 1.5, 1, 3)
	task.defer(function()
		local tip = c.tip()
		local spot = Vector3.new(tip.X, c.floor.Y, tip.Z)
		line(spot + UP * 24, spot, 2.4, 0.3, 0.1)
		Fx.burstStar(spot + UP * 0.6, 5.5, PALE, 0.11)
		for i = 0, 1 do
			coil(
				CFrame.lookAt(spot + UP * 15, spot, Vector3.xAxis),
				14.5,
				4.6 - i * 1.4,
				1,
				1.1,
				2,
				0.36,
				{ count = 16 }
			)
		end
		SlashFx.crack(spot, 8, lookOf(c))
		Fx.scorch(spot + UP * 0.03, 4, MOSS, MOST, 0.4)
		chips(c, spot + UP * 0.3, 8, 5)
		light(c, spot + UP * 2, 14, 0.25)
	end)
	Fx.dust(middle.Position, WIDE * 0.85 * reach, DUST, MOST, some(c, 12))
	leaves(c, middle * CFrame.new(0, 1.5, 0) * CFrame.Angles(rad(90), 0, 0), 10, 9, 6)
	-- hit1 at f94, still at f149
	local count = some(c, 14)
	for i = 1, count do
		after(c, 0.04 + 0.6 * (i - 1) / count, function()
			local a, rim = i * 2.4, i % 2 == 1
			local r = (if rim then WIDE * 0.97 else between(9, 13)) * reach
			local low = if rim then 0.4 else between(1, 3)
			-- the high ones stay in the background, the two cuts have to stand out from them
			swirl(
				middle,
				{ a, r, low },
				{ a + 1.9, r * 0.85, if rim then 1.6 else between(6, 11) },
				if rim then 1.3 else 2.4,
				0.48,
				{
					layers = if rim then WIND else HAZE,
					draw = 0.2,
					stay = 0.02,
				}
			)
		end)
	end
end

-- the two cuts on the ground; edge draws the wind that carries them on through the storm
function zephyrin.cross(c: Context)
	swept(c, 3, 3, 1.4)
	task.defer(function()
		local cut = cutting(c)
		Fx.burstStar(cut.Position, 3.6, PALE, 0.1)
		needles(cut, some(c, 18), 66, 16, 1.4)
		leaves(c, cut, 3, 1.5, 6)
		light(c, cut.Position, 10, 0.16)
	end)
	dust(c, c.floor + c.cf.LookVector * 2.6, 4, 4)
end

-- all of it stops. The last air runs in to the point, then only the blade shines
function zephyrin.still(c: Context)
	after(c, 0.05, function()
		if not c.char.Parent then
			return
		end
		burst(CFrame.new(c.tip()), some(c, 14), {
			texture = Fx.TEX.spark,
			colour = GREEN,
			size = NumberSequence.new(0.1, 0.34),
			life = 0.24,
			speed = 15,
			spread = 0,
			squash = 1.8,
			area = Vector3.one * 5.5,
			inward = true,
		})
	end)
	after(c, 0.1, function()
		if c.char.Parent then
			glint(c, 0.15)
		end
	end)
end

-- one thrust through the eye: not a line like the skylark but a tunnel, bored through the whole storm
function zephyrin.eye(c: Context)
	local reach = 1 + c.reach
	local middle = ground(c, 0) * CFrame.new(0, 0, -AHEAD)
	pierce(c, 2.2)
	task.defer(function()
		local at = steel(c)
		-- to the far edge of what it hits
		local far = math.max((AHEAD + WIDE) * reach + c.cf:PointToObjectSpace(at.Position).Z, 10)
		lance(c, 2.6, 0, far)
		Fx.burstStar(at.Position, 6, PALE, 0.12)
		needles(at, some(c, 30), 110, 13, 1.8)
		light(c, at.Position, 14, 0.3)
		-- it opens the further it goes, so it stands round her and never in front of her
		for i = 1, some(c, 5) do
			after(c, (i - 1) * 0.022, function()
				local from = at * CFrame.new(0, 0, 1 - i * 0.8)
				coil(from, far, 1 + 0.3 * i, (4 + i * 1.6) * reach, 0.7, 2.2 + i * 0.25, 0.4 + i * 0.03, {
					layers = if i % 2 == 1 then SPEAR else WIND,
					count = 18,
					draw = 0.09,
					stay = 0.08,
				})
			end)
		end
		-- the storm is torn open to both sides of the line
		for i = 1, some(c, 6) do
			local side = if i % 2 == 0 then 1 else -1
			local out, high = between(9, 16) * reach, between(1, 9)
			after(c, 0.02 + i * 0.012, function()
				thread(at * CFrame.new(0, 0, -i * 1.6), function(u)
					return Vector3.new(side * (1 + out * u ^ 1.7), high * u, -far * 0.6 * u ^ 0.8), UP
				end, 2.8, 0.45, { draw = 0.08, stay = 0.06 })
			end)
		end
		-- the furrow it leaves in the ground, and the dust that jumps out of it
		local floor = ground(c, 0)
		for i = 1, 6 do
			after(c, i * 0.018, function()
				local spot = (floor * CFrame.new(0, 0, -11 - (far - 4) * (i - 1) / 5)).Position
				Fx.scorch(spot, between(4, 5.5), SOIL, MOST)
				Fx.dust(spot, 3 + i * 0.5, DUST, MOST, some(c, 3))
				if i % 2 == 0 then
					chips(c, spot + UP * 0.3, 3, 4)
				end
			end)
		end
	end)
	-- a breath later the push arrives at the edge of the circle, and the leaves come down
	after(c, 0.12, function()
		local count = some(c, 8)
		for i = 1, count do
			local a = i * 6.28 / count
			swirl(
				middle,
				{ a, WIDE * 0.35 * reach, 1 },
				{ a - 1, WIDE * 0.98 * reach, 0.4 },
				1.6,
				0.45,
				{ draw = 0.12 }
			)
		end
		Fx.dust(middle.Position, WIDE * 0.85 * reach, DUST, MOST, some(c, 12))
		leaves(c, middle * CFrame.new(0, 3, 0) * CFrame.Angles(rad(90), 0, 0), 16, 12, 5)
	end)
end

---------------------------------------------------------------- the two blows of a jump

-- a breaker of air: it leaves the blade, turns over itself close to the floor and is flat when it comes to the rim
local function roller(
	from: Vector3,
	rim: Vector3,
	high: number,
	turns: number,
	width: number,
	time: number,
	layers: { Layer }?
)
	local cf = towards(from, rim)
	local long = (rim - from).Magnitude
	thread(cf, function(u)
		local a, r = u * turns * 6.28, high * (1 - 0.75 * u)
		local over = Vector3.new(0, r * (1 - math.cos(a)), r * math.sin(a))
		return over - Vector3.zAxis * long * u, Vector3.xAxis + UP * 0.35
	end, width, time, { count = 16, draw = time * 0.5, stay = 0.03, layers = layers })
end

-- in the air: once for every hit of it. Two flat turns, the second with her whole length behind it
function zephyrin.air1(c: Context)
	local bare = plain(c)
	swept(c, 3, 3, if c.index == 1 then 1 else 1.3)
	lance(c, if c.index == 1 then 0.8 else 1.15, if c.index == 1 then 0 else 1, nil, bare)
	if c.index > 1 and not bare then
		task.defer(function()
			leaves(c, steel(c), 2, 0.9, 5)
		end)
	end
end

-- the fall that ends on the ground: the blade nails the wind to the floor and it rolls away to the edge of what it hits
function zephyrin.air2(c: Context)
	local wide = c.move.range * (1 + c.reach)
	local floor = ground(c, 0)
	local bare = plain(c)
	swept(c, 4, 3, 1.3)
	task.defer(function()
		local at, long = steel(c)
		local guard = (at * CFrame.new(0, 0, long)).Position
		-- the point is deep in the ground by now
		local spot = Vector3.new(at.X, c.floor.Y, at.Z)
		line(guard + UP * 7, spot, 1.1, 0.2, 0.05, if bare then BARE else nil)
		Fx.burstStar(spot + UP * 0.5, 3.8, if bare then STEEL.core else PALE, 0.09)
		if not bare then
			light(c, spot + UP * 1.5, 11, 0.18)
		end
		SlashFx.crack(spot, 5.5, lookOf(c))
		chips(c, spot + UP * 0.3, 6, 3.5)
		local count = some(c, 10)
		for i = 1, count do
			local a = i * 6.28 / count + between(-0.18, 0.18)
			local rim = floor * Vector3.new(-math.sin(a) * wide, 0.3, -math.cos(a) * wide)
			after(c, 0.02 + (i % 3) * 0.025, function()
				local layers = if bare then BARE else nil
				roller(spot + UP * 0.3, rim, between(0.8, 1.3), 2, between(1.1, 1.6), MOST, layers)
			end)
		end
	end)
	Fx.dust(c.floor, wide * 0.8, DUST, MOST, some(c, 10))
	if not bare then
		after(c, 0.06, function()
			leaves(c, floor * CFrame.new(0, 0.6, 0) * CFrame.Angles(rad(90), 0, 0), 6, wide * 0.7, 1.5)
		end)
	end
end

return zephyrin
