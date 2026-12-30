--!strict
-- the effects of the zephyrin kit. Data/Kits/zephyrin.luau names them (fx = "touch") and Casts.luau calls them, for your
-- own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: air drawn with a fine soft brush. A thrust goes away from the camera and is hardly seen, so a lance of light
-- lies on the real blade and wind screws forward round it. A cut is the ribbon of the blade, and the air it tore loose
-- flies on. What is left over is dust and a few leaves. Lines are bright and narrow, nothing glows wide.
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local BladeTrail = require(Client:WaitForChild("BladeTrail"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local JADE = Color3.fromRGB(56, 184, 112)
local MINT = Color3.fromRGB(150, 240, 184)
local PALE = Color3.fromRGB(226, 255, 236)
local MOSS = Color3.fromRGB(30, 112, 72)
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
local function rays(at: CFrame, count: number, wide: number, back: number, ahead: number, width: number, time: number)
	local first = between(0, 6.28)
	for i = 1, count do
		local a = first + i * 6.28 / count + between(-0.35, 0.35)
		local out = Vector3.new(math.cos(a), math.sin(a), 0) * wide * between(0.6, 1.1)
		local from = at * CFrame.new(out + Vector3.zAxis * back * between(0.4, 1))
		local to = at * CFrame.new(out * 0.12 - Vector3.zAxis * ahead * between(0.6, 1))
		line(from.Position, to.Position, width * between(0.6, 1.2), time * between(0.8, 1.1), 0.05, WIND)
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
	e.Lifetime, e.Speed = NumberRange.new(b.life * 0.5, b.life), NumberRange.new(b.speed * 0.4, b.speed)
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
	Debris:AddItem(anchor, b.life / speed + 0.1)
end

local GREEN = ColorSequence.new({
	ColorSequenceKeypoint.new(0, PALE),
	ColorSequenceKeypoint.new(0.35, MINT),
	ColorSequenceKeypoint.new(1, JADE),
})

-- hairs of air thrown on along -Z of at
local function needles(at: CFrame, count: number, speed: number, spread: number, size: number)
	burst(at, count, {
		texture = Fx.TEX.spark,
		colour = GREEN,
		size = NumberSequence.new(0.42 * size, 0.04),
		life = 0.3,
		speed = speed,
		spread = spread,
		drag = 4,
		squash = 2.2,
	})
end

local function dust(c: Context, at: Vector3, size: number, count: number)
	Fx.dust(at, size, DUST, 0.6, some(c, count))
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
	local life = (time or 0.6) / c.speed
	Fx.fling(at, "leaf", JADE, half, far, 0.55, math.clamp(wide * 14, 25, 70), life)
	Fx.fling(at, "leaf", MINT, n - half, far * 0.8, 0.45, math.clamp(wide * 14, 25, 70), life)
end

-- crumbs of the ground where the point went into it
local function chips(c: Context, at: Vector3, count: number, far: number)
	local up = CFrame.lookAlong(at, Vector3.new(0.01, 1, 0))
	Fx.fling(up, "chip", STONE, some(c, count), far, 0.45, 60, 0.6)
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
local function lance(c: Context, size: number, coils: number, reach: number?)
	-- the body takes the pose of this frame right after its effects were called
	task.defer(function()
		local at, long = steel(c)
		local ahead = reach or beyond(c, at.Position)
		local s = strip(at, 7, SPEAR, false)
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
		Fx.burstStar(at.Position, 2.3 * size, PALE, 0.09)
		needles(at, some(c, math.ceil(7 * size)), 62, 8, size)
		rays(at, some(c, 6), 2.3 * size, 4.5, ahead, 0.5 * size, 0.2)
		for i = 1, coils do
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
	play(seconds + look.time, function(t)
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
		local go = if freed then math.clamp((t - freed) / look.time, 0, 1) else 0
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

-- what the point leaves on a body: air goes in as a needle and comes out behind him as a small whorl
function zephyrin.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X, from.Y, at.Z)
	if (flat - from).Magnitude < 0.1 then
		return
	end
	local size = if heavy then 1.45 else 1
	local spot = towards(from, flat).Rotation + at + UP * 0.3
	Fx.burstStar(at + UP * 0.3 - spot.LookVector * 0.5, 2.4 * size, PALE, 0.1)
	line(
		(spot * CFrame.new(0, 0, 1.2 * size)).Position,
		(spot * CFrame.new(0, 0, -3.4 * size)).Position,
		0.6 * size,
		0.18,
		0.06
	)
	coil(spot * CFrame.new(0, 0, -0.8), 2.4 * size, 0.3, 1.5 * size, 0.8, 0.8 * size, 0.24)
	needles(spot * CFrame.new(0, 0, -0.8), if heavy then 12 else 6, 44 * size, 26, size)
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
	lance(c, 1, 1)
end

-- up out of the lunge, from low on the left to high on the right
function zephyrin.flick(c: Context)
	task.defer(function()
		local cut = cutting(c)
		Fx.burstStar(cut.Position, 2.2, PALE, 0.09)
		needles(cut, some(c, 12), 50, 14, 1)
		leaves(c, cut, 2, 0.8, 4)
	end)
end

-- from under the guard: dust jumps off the floor where she drops, and the line climbs
function zephyrin.under(c: Context)
	lance(c, 1.1, 1)
	dust(c, c.floor + c.cf.LookVector * 3.2, 4.2, 6)
end

function zephyrin.two(c: Context)
	if c.index == 1 then
		lance(c, 0.85, 0)
	else
		lance(c, 1.2, 1)
	end
end

-- once round on one foot: the point winds a thread of air over her head
function zephyrin.turn(c: Context)
	wake(c, 0.22, { width = 0.7, time = 0.24, grow = 0.12 })
	dust(c, c.floor + c.cf.LookVector * 0.9, 2.6, 4)
end

function zephyrin.arabesque(c: Context)
	lance(c, 1.65, 2)
	task.defer(function()
		local at = steel(c)
		leaves(c, at, 6, 2.4, 6)
		light(c, at.Position, 10, 0.18)
	end)
	dust(c, c.floor + c.cf.LookVector * 2.7, 5, 6)
end

---------------------------------------------------------------- Q: skylark thrust

-- a wide crescent of wind pressed nearly flat
local function press(cf: CFrame, radius: number, thick: number, way: number, stay: number)
	Fx.arc(cf * CFrame.Angles(rad(-82), 0, 0), {
		radius = radius,
		thick = thick,
		from = -125 * way,
		to = 125 * way,
		body = JADE,
		edge = PALE,
		clear = 0.18,
		texture = Fx.TEX.brush,
		draw = 0.07,
		stay = stay,
	})
end

-- dust pulled along the floor the way the wind goes, from here to there
local function drag(c: Context, from: number, to: number, count: number)
	for i = 1, some(c, count) do
		after(c, i * 0.025, function()
			local z = from + (to - from) * i / count
			local at = c.floor + c.cf.LookVector * z + c.cf.RightVector * between(-1.8, 1.8)
			dust(c, at, 3.4, 4)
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

-- the whole way she goes is one stroke, from where she stood to the point of the blade
function zephyrin.leave(c: Context)
	dust(c, c.floor - c.cf.LookVector * 0.6, 4.6, 7)
	local start = steel(c).Position + c.cf.LookVector * 1.5
	local s = strip(c.cf.Rotation + start, 6, SPEAR, false)
	local stop = start
	local time, stands = 0.42, 0.2
	play(time, function(t)
		if t < stands and c.char.Parent then
			stop = (steel(c) * CFrame.new(0, 0, 3)).Position
		end
		local long = math.max(-s.anchor.CFrame:PointToObjectSpace(stop).Z, 0.5)
		local go = math.clamp((t - 0.12) / (time - 0.12), 0, 1)
		local points, widths = {}, {}
		for k = 1, 6 do
			local x = (k - 1) / 5
			points[k] = s.anchor.CFrame:PointToObjectSpace(start:Lerp(stop, 1 - (1 - 0.9 * go) * (1 - x)))
			widths[k] = 1.1 * math.min(long / 8, 1) * (1 - 0.6 * go) * math.sin(math.pi * (0.1 + 0.9 * x) ^ 1.6)
		end
		lay(s, points, nil, widths, go ^ 1.5)
	end, function()
		s.anchor:Destroy()
	end)
	-- the air closes behind her, a little later than she went through it
	for i = 1, 2 do
		after(c, 0.02 + i * 0.03, function()
			local at = c.cf.Rotation + start + c.cf.LookVector * (i - 1) * 7
			-- a wall may have stopped her earlier
			if at:PointToObjectSpace(c.tip()).Z < 0 then
				coil(at, 6, 0.6, 1.4 + i * 0.3, 0.6, 1, 0.28)
			end
		end)
	end
end

-- she is a bird for three frames: two long wings open from her shoulders
function zephyrin.skylark(c: Context)
	lance(c, 1.45, 2, 6)
	local at = c.cf.Rotation + c.floor + Vector3.new(0, 2.2, 0)
	for i = 1, 3 do
		after(c, i * 0.04, function()
			local turn = CFrame.Angles(0, 0, rad(if i % 2 == 1 then 22 else -26))
			press(
				at * CFrame.new(0, i * 0.5 - 1, -3 - i * 4) * turn,
				4 + i * 0.7,
				2.2,
				if i % 2 == 1 then 1 else -1,
				0.16
			)
		end)
	end
	drag(c, -14, 8, 8)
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
				Fx.feather(root, way, over, long, 1.1 - i * 0.18, 0.42, { MOSS, if i == 1 then MINT else JADE, PALE })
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

type Petal = { strip: Strip, turn: number, scale: number, stop: (() -> ())? }
type Flower = { petals: { Petal } }
local flowers: { [Model]: Flower } = setmetatable({}, { __mode = "k" }) :: any

-- a petal grows along Y of its anchor and lies across the thrust, its tip bends towards her
local function shapePetal(petal: Petal, scale: number, see: number)
	petal.scale = scale
	local points, across, widths = {}, {}, {}
	for k = 1, 5 do
		local x = (k - 1) / 4
		points[k] = Vector3.new(0, 2.7 * x, 0.9 * x * x) * scale
		across[k] = Vector3.xAxis
		widths[k] = 2.3 * scale * math.sin(math.pi * x ^ 0.85)
	end
	lay(petal.strip, points, across, widths, see)
end

local function change(petal: Petal, time: number, run: (number) -> (), done: (() -> ())?)
	if petal.stop then
		petal.stop()
	end
	petal.stop = play(time, function(t)
		run(t / time)
	end, function()
		petal.stop = nil
		if done then
			done()
		end
	end)
end

local function wither(flower: Flower)
	for _, petal in flower.petals do
		local scale = petal.scale
		change(petal, 0.22, function(x)
			shapePetal(petal, scale * (1 - 0.5 * x), x)
		end, function()
			petal.strip.anchor:Destroy()
		end)
	end
	table.clear(flower.petals)
end

-- where the five touches go, to the right and up from the middle of them: see PETALS in zephyrin_skills.py
local TOUCHED = { { 1.8, 0.9 }, { 1.5, -1.6 }, { -1.3, -1.6 }, { -1.8, 0.8 }, { 0.1, 2.6 } }

-- every touch leaves a petal hanging where the point was, five of them make the flower
function zephyrin.petal(c: Context)
	lance(c, 0.8, if c.index % 2 == 1 then 1 else 0)
	do
		local way = if c.index % 2 == 1 then 1 else -1
		local at = c.cf.Rotation + c.floor + Vector3.new(0, 1 + (c.index % 3) * 0.9, 0)
		press(at * CFrame.new(0, 0, -6.5) * CFrame.Angles(0, 0, rad(way * 20)), 4.2, 1.7, way, 0.08)
		drag(c, 2, 11, 2)
		leaves(c, CFrame.new(c.floor + c.cf.LookVector * 7 + Vector3.new(0, 2, 0)) * c.cf.Rotation, 3, 4, 6)
		toss(c, 7, 7, 0.8)
	end
	local flower = flowers[c.char]
	if c.index == 1 or not flower then
		if flower then
			wither(flower)
		end
		local made: Flower = { petals = {} }
		flowers[c.char], flower = made, made
		c.cleanup(function()
			wither(made)
			if flowers[c.char] == made then
				flowers[c.char] = nil
			end
		end)
	end
	task.defer(function()
		if flowers[c.char] ~= flower then
			return
		end
		local spot = TOUCHED[c.index] or TOUCHED[1]
		local turn = math.atan2(-spot[1], spot[2])
		local tip = c.tip()
		-- the low ones stay out of the floor
		tip = Vector3.new(tip.X, math.max(tip.Y, c.floor.Y + 1.6), tip.Z)
		local at = (c.cf.Rotation + tip) * CFrame.Angles(0, 0, turn) * CFrame.new(0, -0.9, 0)
		local petal: Petal = { strip = strip(at, 5, WIND, true), turn = turn, scale = 0.2 }
		table.insert(flower.petals, petal)
		change(petal, 0.12, function(x)
			shapePetal(petal, 0.2 + 0.8 * (1 - (1 - x) ^ 3) + 0.15 * math.sin(math.pi * x), 0)
		end, function()
			shapePetal(petal, 1, 0.12)
		end)
	end)
end

-- the point draws its circle, and the petals turn with it and close to one flower in front of it
function zephyrin.circle(c: Context)
	local flower = flowers[c.char]
	if not flower then
		return
	end
	local heart = c.cf * CFrame.new(0.1, 0.5, -10.2)
	for _, petal in flower.petals do
		petal.turn -= rad(72)
		local info = TweenInfo.new(0.16 / c.speed, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		TweenService:Create(petal.strip.anchor, info, {
			CFrame = heart * CFrame.Angles(0, 0, petal.turn) * CFrame.new(0, 0.55, 0),
		}):Play()
	end
end

-- through the heart of it, and all petals fly
function zephyrin.bloom(c: Context)
	local flower = flowers[c.char]
	flowers[c.char] = nil
	lance(c, 1.6, 2)
	local low = c.cf.Rotation + c.floor + Vector3.new(0, 1.6, 0)
	press(low * CFrame.new(0, 0, -7), 6.5, 3, 1, 0.2)
	press(low * CFrame.new(0, 1.6, -7) * CFrame.Angles(0, 0, rad(-28)), 5, 2.2, -1, 0.16)
	drag(c, 1, 14, 6)
	toss(c, 7, 9, 2.2)
	if flower then
		for i, petal in flower.petals do
			local anchor = petal.strip.anchor
			local from = anchor.CFrame
			local far, spin = 4.5 + (i % 3), rad(50 + i * 25)
			change(petal, 0.42, function(x)
				local out = 1 - (1 - x) ^ 2
				anchor.CFrame = from * CFrame.new(0, far * out, -5 * out) * CFrame.Angles(-0.6 * out, spin * out, 0)
				shapePetal(petal, 1.1 - 0.4 * x, x ^ 1.8)
			end, function()
				anchor:Destroy()
			end)
		end
		table.clear(flower.petals)
	end
	task.defer(function()
		local at = steel(c)
		leaves(c, at, 12, 5, 6)
		light(c, at.Position, 11, 0.2)
	end)
	dust(c, c.floor + c.cf.LookVector * 3.8, 5, 6)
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
	Fx.dust(c.floor, wide * 0.8, DUST, 0.7, some(c, 12))
	leaves(c, axis * CFrame.new(0, 1, 0) * CFrame.Angles(rad(90), 0, 0), 12, wide * 0.55, 3, 0.9)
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
			Fx.dust(at.Position, 2.4 + 2.6 * x, DUST, 0.5, some(c, 3))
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
		Debris:AddItem(cloud, 1.4 / math.min(c.speed, 1))
		play(0.55, function(t)
			local x = t / 0.55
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
		Fx.scorch(spot, 8, SOIL, 1.5)
		Fx.scorch(spot + UP * 0.03, 4, MOSS, 0.5, 0.4)
		chips(c, spot + UP * 0.3, 8, 5)
		light(c, spot + UP * 2, 14, 0.25)
	end)
	Fx.dust(middle.Position, WIDE * 0.85 * reach, DUST, 0.8, some(c, 12))
	leaves(c, middle * CFrame.new(0, 1.5, 0) * CFrame.Angles(rad(90), 0, 0), 10, 9, 6, 0.9)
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
				Fx.scorch(spot, between(4, 5.5), SOIL, 1.6)
				Fx.dust(spot, 3 + i * 0.5, DUST, 0.7, some(c, 3))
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
		Fx.dust(middle.Position, WIDE * 0.85 * reach, DUST, 0.9, some(c, 12))
		leaves(c, middle * CFrame.new(0, 3, 0) * CFrame.Angles(rad(90), 0, 0), 16, 12, 5, 1.5)
	end)
end

---------------------------------------------------------------- the two blows of a jump

-- a breaker of air: it leaves the blade, turns over itself close to the floor and is flat when it comes to the rim
local function roller(from: Vector3, rim: Vector3, high: number, turns: number, width: number, time: number)
	local cf = towards(from, rim)
	local long = (rim - from).Magnitude
	thread(cf, function(u)
		local a, r = u * turns * 6.28, high * (1 - 0.75 * u)
		local over = Vector3.new(0, r * (1 - math.cos(a)), r * math.sin(a))
		return over - Vector3.zAxis * long * u, Vector3.xAxis + UP * 0.35
	end, width, time, { count = 16, draw = time * 0.5, stay = 0.03 })
end

-- the ground splits where the blade went in, uneven and small: it is a needle, not a hammer
local function split(c: Context, spot: Vector3)
	Fx.crackMark(CFrame.new(spot) * CFrame.Angles(0, between(0, 6.28), 0), 5, 5, SOIL, 0.8 / c.speed)
end

-- in the air: once for every hit of it. The first is a prick, the second has her whole length behind it
function zephyrin.air1(c: Context)
	if c.index == 1 then
		lance(c, 0.8, 0)
	else
		lance(c, 1.15, 1)
		task.defer(function()
			leaves(c, steel(c), 2, 0.9, 5)
		end)
	end
end

-- the fall that ends on the ground: the blade nails the wind to the floor and it rolls away to the edge of what it hits
function zephyrin.air2(c: Context)
	local wide = c.move.range * (1 + c.reach)
	local floor = ground(c, 0)
	task.defer(function()
		local at, long = steel(c)
		local guard = (at * CFrame.new(0, 0, long)).Position
		-- the point is deep in the ground by now
		local spot = Vector3.new(at.X, c.floor.Y, at.Z)
		line(guard + UP * 7, spot, 1.1, 0.2, 0.05)
		Fx.burstStar(spot + UP * 0.5, 3.8, PALE, 0.09)
		light(c, spot + UP * 1.5, 11, 0.18)
		Fx.scorch(spot, 4.5, SOIL, 1.2)
		split(c, spot)
		chips(c, spot + UP * 0.3, 6, 3.5)
		local count = some(c, 10)
		for i = 1, count do
			local a = i * 6.28 / count + between(-0.18, 0.18)
			local rim = floor * Vector3.new(-math.sin(a) * wide, 0.3, -math.cos(a) * wide)
			after(c, 0.02 + (i % 3) * 0.025, function()
				roller(spot + UP * 0.3, rim, between(0.8, 1.3), 2, between(1.1, 1.6), 0.42)
			end)
		end
	end)
	Fx.dust(c.floor, wide * 0.8, DUST, 0.7, some(c, 10))
	after(c, 0.06, function()
		leaves(c, floor * CFrame.new(0, 0.6, 0) * CFrame.Angles(rad(90), 0, 0), 6, wide * 0.7, 1.5, 0.8)
	end)
end

return zephyrin
