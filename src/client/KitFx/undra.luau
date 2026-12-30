--!strict
-- the effects of the undra kit. Data/Kits/undra.luau names them (fx = "ebb") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the ribbon of the staff is the stroke. Everything here is the water it moves: thrown off the head along the way it
-- really goes, standing up where it strikes, then foam and wet ground. Water is dark glass with foam, it is no lamp.
-- What lies on the ground is laid over rays or tilted like the slope, so uneven ground does not cut it
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local BladeTrail = require(Client:WaitForChild("BladeTrail"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local MAIN = Color3.fromRGB(48, 136, 245)
local FOAM = Color3.fromRGB(196, 242, 255)
local DEEP = Color3.fromRGB(18, 66, 170)
local WET = Color3.fromRGB(14, 40, 92)
local GLASS = Enum.Material.Glass
local UP = Vector3.yAxis
local TAU = math.pi * 2
local rad = math.rad
local v3 = Vector3.new

local undra = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- never set in the main game
local function pace(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

-- others get fewer pieces, so four healers on one screen stay cheap
local function few(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.5)
end

local function later(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- an effect is called before the body is put into the pose of its frame. The staff goes up to six studs in one frame,
-- so whatever needs the head of it on the very hit waits for the next picture
local function posed(c: Context, run: () -> ())
	RunService.PreRender:Once(function()
		if c.root.Parent then
			run()
		end
	end)
end

-- runs every frame for some seconds, or until the move is over; done comes once, however it ends
local function follow(c: Context, seconds: number, run: (number, number) -> (), done: (() -> ())?)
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
		dt *= c.speed
		passed += dt
		if passed >= seconds or not c.root.Parent then
			stop()
			return
		end
		run(passed, dt)
	end)
	c.cleanup(stop)
end

---------------------------------------------------------------- the ground

-- the caster's facing, standing on the ground
local function base(c: Context): CFrame
	return c.cf.Rotation + c.floor
end

-- a frame that lies on a slope and still looks ahead
local function lying(at: Vector3, normal: Vector3, look: Vector3): CFrame
	local side = look:Cross(normal)
	if side.Magnitude < 0.05 then
		return CFrame.new(at)
	end
	return CFrame.fromMatrix(at, side.Unit, normal)
end

local function cast(from: Vector3, params: RaycastParams): (Vector3, Vector3)
	local hit = workspace:Raycast(from + UP * 6, UP * -14, params)
	-- the top of a wall or a railing is not the ground
	if hit and math.abs(hit.Position.Y - from.Y) < 4.5 and hit.Normal.Y > 0.5 then
		return hit.Position, hit.Normal
	end
	return from, UP
end

-- the ground below a point, tilted like it. It is walked to in steps, a street that climbs is far up after thirty studs
local STRIDE = 9
local function ground(c: Context, at: Vector3, params: RaycastParams?): CFrame
	local rays = params or Fx.groundOnly(c.char)
	local flat = v3(at.X - c.floor.X, 0, at.Z - c.floor.Z)
	local steps = math.max(1, math.ceil(flat.Magnitude / STRIDE))
	local where, normal = c.floor, UP
	for i = 1, steps do
		local next = c.floor + flat * i / steps
		where, normal = cast(v3(next.X, where.Y, next.Z), rays)
	end
	return lying(where, normal, c.cf.LookVector)
end

-- the ground in a circle, looked at once: anything wide can then follow it without more rays
type Land = { centre: Vector3, point: (x: number, z: number) -> Vector3, lie: (at: Vector3) -> CFrame }
local RINGS = 4
local function survey(c: Context, centre: Vector3, radius: number): Land
	local params = Fx.groundOnly(c.char)
	local spokes = if c.mine then 12 else 8
	local middle = ground(c, centre, params).Position
	local high: { { number } } = {}
	for i = 1, spokes do
		local a = i * TAU / spokes
		high[i] = {}
		local level = middle.Y
		for k = 1, RINGS do
			local r = radius * k / RINGS
			level = cast(v3(middle.X + math.cos(a) * r, level, middle.Z + math.sin(a) * r), params).Y
			high[i][k] = level
		end
	end
	local function point(x: number, z: number): Vector3
		local dx, dz = x - middle.X, z - middle.Z
		local out = math.min(math.sqrt(dx * dx + dz * dz) / radius, 1) * RINGS
		local turn = (math.atan2(dz, dx) / TAU % 1) * spokes
		local i, k = math.floor(turn), math.min(math.floor(out), RINGS - 1)
		local function along(spoke: number): number
			local line = high[(spoke - 1) % spokes + 1]
			local a, b = if k == 0 then middle.Y else line[k], line[k + 1]
			return a + (b - a) * (out - k)
		end
		local a, b = along(i), along(i + 1)
		return v3(x, a + (b - a) * (turn - i), z)
	end
	return {
		centre = middle,
		point = point,
		lie = function(at: Vector3): CFrame
			local e = point(at.X + 1.5, at.Z) - point(at.X - 1.5, at.Z)
			local n = point(at.X, at.Z - 1.5) - point(at.X, at.Z + 1.5)
			return lying(point(at.X, at.Z), e:Cross(n).Unit, c.cf.LookVector)
		end,
	}
end

---------------------------------------------------------------- particles

type Look = {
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
	-- drawn out along the way it flies
	long: number?,
}

local WATER = ColorSequence.new(FOAM, MAIN)
local SPRAYED = ColorSequence.new(FOAM, FOAM:Lerp(MAIN, 0.45))

local function hidden(at: CFrame, area: Vector3?): Part
	local p = Fx.neon(area or Vector3.one * 0.2, at, FOAM)
	p.Transparency = 1
	return p
end

local function emitter(parent: Instance, look: Look): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = look.texture or Fx.TEX.spark
	e.Color, e.Size = look.colour or WATER, look.size
	e.LightEmission, e.LightInfluence = look.glow or 0.45, 0.2
	local clear = look.clear or 0
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, clear),
		NumberSequenceKeypoint.new(0.6, clear + (1 - clear) * 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(look.life * 0.45, look.life)
	e.Speed = NumberRange.new(look.speed * 0.35, look.speed)
	e.SpreadAngle = Vector2.new(look.spread, look.spread)
	e.Acceleration, e.Drag = UP * (look.pull or 0), look.drag or 0
	e.EmissionDirection = Enum.NormalId.Front
	if look.long then
		e.Orientation, e.Squash = Enum.ParticleOrientation.VelocityParallel, NumberSequence.new(look.long)
	else
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-40, 40)
	end
	e.TimeScale = math.min(pace(), 1)
	e.Rate = 0
	e.Parent = parent
	return e
end

local function dropLook(speed: number, spread: number, size: number): Look
	return {
		size = NumberSequence.new(size, 0.08),
		life = 0.75,
		speed = speed,
		spread = spread,
		pull = -70,
		drag = 1.4,
		-- the plain star reads as glitter and not as water
		long = 1.7,
	}
end

-- torn white water: the moving puff, blue where it thins out
local function foamLook(size: number, speed: number, spread: number, life: number): Look
	return {
		texture = Fx.TEX.puff,
		colour = SPRAYED,
		size = NumberSequence.new(size * 0.4, size),
		life = life,
		speed = speed,
		spread = spread,
		pull = -14,
		drag = 3.5,
		glow = 0.12,
		clear = 0.35,
	}
end

local function flip(e: ParticleEmitter)
	e.FlipbookLayout, e.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
	e.LightInfluence = 0.6
end

-- drops thrown along the look of cf that fall down again
local function spray(cf: CFrame, count: number, speed: number, spread: number, size: number?)
	local anchor = hidden(cf)
	emitter(anchor, dropLook(speed, spread, size or 0.8)):Emit(count)
	Debris:AddItem(anchor, 0.8 / math.min(pace(), 1))
end

local function foam(
	cf: CFrame,
	count: number,
	size: number,
	speed: number,
	spread: number,
	life: number,
	area: Vector3?
)
	local anchor = hidden(cf, area)
	local e = emitter(anchor, foamLook(size, speed, spread, life))
	flip(e)
	e:Emit(count)
	Debris:AddItem(anchor, life / math.min(pace(), 1) + 0.1)
end

-- one picture that lies on the ground, tilted like it. size is how wide it gets in studs
local function decal(
	at: CFrame,
	texture: string,
	colour: Color3,
	from: number,
	size: number,
	time: number,
	clear: number,
	glow: number?,
	on: Part?
): Part
	local anchor = on or hidden(at * CFrame.new(0, 0.14, 0))
	local e = emitter(anchor, {
		texture = texture,
		colour = ColorSequence.new(colour),
		size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, from * 0.5),
			NumberSequenceKeypoint.new(if from < size * 0.4 and time < 1 then 0.5 else 0.1, size * 0.47),
			NumberSequenceKeypoint.new(1, size * 0.5),
		}),
		life = time,
		speed = 0.01,
		spread = 0,
		glow = glow or 0,
		clear = clear,
	})
	e.Lifetime, e.RotSpeed = NumberRange.new(time), NumberRange.new(0)
	e.LightInfluence = if glow then 0.2 else 1
	e.Orientation, e.EmissionDirection = Enum.ParticleOrientation.VelocityPerpendicular, Enum.NormalId.Top
	e.ZOffset = if on then 0.4 else 0.3
	e:Emit(1)
	if not on then
		Debris:AddItem(anchor, time / math.min(pace(), 1) + 0.1)
	end
	return anchor
end

-- wet ground that dries, with foam on it that is gone much sooner
local function wet(at: CFrame, size: number, stay: number)
	local on = decal(at, Fx.TEX.scorch, WET, size * 0.5, size, stay, 0.35)
	decal(at, Fx.TEX.scorch, FOAM, size * 0.35, size * 0.75, math.min(stay * 0.4, 0.4), 0.3, 0.25, on)
end

local function ringlet(at: CFrame, size: number, time: number)
	decal(at, Fx.TEX.ring, FOAM, size * 0.15, size, time, 0.45, 0.3)
end

-- one short cool light, small enough to stay where the blow was
local function light(c: Context, at: Vector3, range: number, time: number)
	if not c.mine then
		return
	end
	local anchor = hidden(CFrame.new(at))
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Brightness = MAIN:Lerp(FOAM, 0.4), math.min(range, 13), 1.6
	lamp.Parent = anchor
	TweenService:Create(lamp, TweenInfo.new(time / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time / c.speed)
end

---------------------------------------------------------------- bodies of water

-- a mesh that opens at once and only then lets go
local function flow(
	name: string,
	colour: Color3,
	clear: number,
	from: CFrame,
	small: Vector3,
	to: CFrame,
	big: Vector3,
	time: number
)
	local p = Fx.mesh(name, from, small, colour, GLASS)
	if not p then
		return
	end
	p.Transparency = clear
	local real = time / pace()
	local cf, size = Fx.fit(name, to, big)
	local open = TweenInfo.new(real, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)
	local let = TweenInfo.new(real * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, real * 0.4)
	TweenService:Create(p, open, { CFrame = cf, Size = size }):Play()
	TweenService:Create(p, let, { Transparency = 1 }):Play()
	Debris:AddItem(p, real)
end

-- a bead of water that flies from one point to another and is drunk up there
local function bead(from: Vector3, to: Vector3, size: number, time: number)
	local way = to - from
	if way.Magnitude < 0.1 then
		return
	end
	local colour = if math.random() < 0.4 then FOAM else MAIN
	Fx.fling(CFrame.lookAt(from, to), "drop", colour, 1, way.Magnitude, size * 1.6, 0, time)
end

-- water that stands up where something struck: a glint for a blink, tongues of uneven height leaning out of it, drops
-- and foam, then the wet ground. lean bends all of it along the way of the blow
local function splash(c: Context, at: CFrame, wide: number, tall: number, lean: Vector3?)
	Fx.burstStar(at.Position + UP * 0.6, wide * 0.9, FOAM, 0.08)
	local over = lean or Vector3.zero
	Fx.splash(at.Position + over * 0.4, MAIN:Lerp(FOAM, 0.35), math.max(wide, tall) * 0.9, 0.42 / c.speed)
	local anchor = hidden(CFrame.lookAlong(at.Position + UP * 0.4, (UP * 1.3 + over).Unit))
	emitter(anchor, dropLook(16 + tall * 5, 38, 0.6 + wide * 0.05)):Emit(few(c, math.ceil(6 + wide * 2.4)))
	local white = emitter(anchor, foamLook(wide * 0.42, 9 + tall, 65, 0.6))
	flip(white)
	white:Emit(few(c, 5))
	Debris:AddItem(anchor, 0.8 / math.min(pace(), 1))
	wet(at, wide * 1.5, 1.1)
end

type Line = { width: number, colour: Color3, clear: number, glow: number }
type Band = { ends: { Attachment }, beams: { Beam }, line: Line }
local TIDE: { Line } = {
	{ width = 1, colour = MAIN, clear = 0.5, glow = 0.2 },
	{ width = 0.34, colour = FOAM, clear = 0.2, glow = 0.45 },
}

-- the line of foam a wave draws on a beach: it runs over the ground as it is from one radius to another and shows how
-- far a move reaches. stay leaves it there for some seconds
local function tideline(c: Context, land: Land, from: number, to: number, wide: number, time: number, stay: number?)
	local n = few(c, math.clamp(math.ceil(math.max(from, to) * 1.6), 14, 30))
	local anchor = hidden(CFrame.new(land.centre))
	local rough: { number } = {}
	local bands: { Band } = {}
	for i = 1, n do
		rough[i] = 1 - between(0, 0.07)
	end
	for b, line in TIDE do
		local ends: { Attachment }, beams: { Beam } = {}, {}
		for i = 1, n do
			ends[i] = Instance.new("Attachment")
			ends[i].Parent = anchor
		end
		for i = 1, n do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = ends[i], ends[i % n + 1]
			beam.FaceCamera, beam.Segments = false, 4
			beam.LightInfluence, beam.LightEmission = 0.2, line.glow
			beam.Color, beam.ZOffset = ColorSequence.new(line.colour), 0.4 + b * 0.15
			beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
			beam.Parent = anchor
			beams[i] = beam
		end
		bands[b] = { ends = ends, beams = beams, line = line }
	end
	local settled: { Vector3 }? = nil
	local function place(r: number, shown: number, thin: number)
		local points: { Vector3 } = settled or {}
		for i = 1, if settled then 0 else n do
			local a, far = i * TAU / n, r * rough[i]
			points[i] = land.point(land.centre.X + math.cos(a) * far, land.centre.Z + math.sin(a) * far) + UP * 0.22
		end
		for b, band in bands do
			for i = 1, n do
				local next, last = points[i % n + 1], points[(i - 2) % n + 1]
				local along = (next - last).Unit
				local flat = points[i] - land.centre
				local out = v3(flat.X, 0, flat.Z).Unit
				out = (out - along * out:Dot(along)).Unit
				-- the foam runs in front
				local ahead = if b == 2 then out * wide * 0.3 * (if to >= from then 1 else -1) else Vector3.zero
				band.ends[i].WorldCFrame = CFrame.fromMatrix(points[i] + ahead, along, out)
			end
			for i, beam in band.beams do
				local bend = (points[i % n + 1] - points[i]).Magnitude * 0.34
				beam.CurveSize0, beam.CurveSize1 = bend, bend
				local width = wide * band.line.width * 1.35 * thin
				beam.Width0, beam.Width1 = width * rough[i] ^ 6, width * rough[i % n + 1] ^ 6
				local see: number = 1 - (1 - band.line.clear) * shown
				beam.Transparency = NumberSequence.new(see)
			end
		end
	end
	place(from, 1, 1)
	follow(c, time, function(t)
		local x = t / time
		local gone = if stay then 0 else math.clamp((x - 0.45) / 0.55, 0, 1)
		place(from + (to - from) * (1 - (1 - x) ^ 3), 1 - gone ^ 1.4, 1 - 0.5 * gone)
	end, function()
		if not stay then
			anchor:Destroy()
			return
		end
		-- a line that stays is looked at for long: every point of it gets a ray of its own
		local params = Fx.groundOnly(c.char)
		local exact: { Vector3 } = {}
		for i = 1, n do
			local a, far = i * TAU / n, to * rough[i]
			local at = land.point(land.centre.X + math.cos(a) * far, land.centre.Z + math.sin(a) * far)
			exact[i] = cast(at, params) + UP * 0.22
		end
		settled = exact
		place(to, 1, 1)
		-- it only lies there: a few steps at the end are enough to let it go
		for i = 1, 8 do
			later(c, stay - 0.8 + i * 0.1, function()
				if anchor.Parent then
					place(to, 1 - i / 8, 1)
				end
			end)
		end
		Debris:AddItem(anchor, stay / c.speed + 0.1)
	end)
end

type Swell = {
	-- how wide it starts and ends, how tall and how far it runs along -Z of its lane
	narrow: number,
	wide: number,
	tall: number,
	far: number,
	time: number,
	pieces: number,
}

-- a wave that runs along a lane and over the ground of it: pieces of uneven height side by side, none quite level with
-- the next, foam torn off the lip and wet ground behind it
type Piece = { part: MeshPart, x: number, high: { number }, tall: number, lag: number, turn: number, thick: number }
local LOOKS = 5
local function surf(c: Context, lane: CFrame, s: Swell)
	local n = math.max(1, few(c, s.pieces))
	local params = Fx.groundOnly(c.char)
	local parts: { Piece } = {}
	for i = 1, n do
		local x = if n == 1 then 0 else (i - 0.5) / n * 2 - 1
		local colour = if i % 2 == 0 then DEEP else MAIN
		local p = Fx.mesh("fx_wave", lane, 0.1, colour, GLASS)
		if p then
			local high: { number } = {}
			local level = ground(c, lane.Position, params).Y
			for k = 0, LOOKS do
				local side = (s.narrow + (s.wide - s.narrow) * k / LOOKS) / 2 * x
				local at = (lane * CFrame.new(side, 0, -s.far * k / LOOKS)).Position
				level = cast(v3(at.X, level, at.Z), params).Y
				high[k + 1] = level
			end
			table.insert(parts, {
				part = p,
				x = x,
				high = high,
				tall = s.tall * between(0.72, 1) * (1 - 0.22 * x * x),
				lag = between(0, 1.1),
				turn = between(-0.12, 0.12) - x * 0.16,
				thick = between(0.8, 1.1),
			})
		end
	end
	local crest = hidden(lane, v3(s.narrow, 0.6, 0.6))
	local torn = emitter(crest, foamLook(math.clamp(s.tall * 0.42, 1, 2.6), 7, 40, 0.5))
	flip(torn)
	torn.EmissionDirection = Enum.NormalId.Top
	local flying = emitter(crest, dropLook(14 + s.tall * 1.5, 45, 0.7))
	flying.EmissionDirection = Enum.NormalId.Top
	torn.Rate, flying.Rate = few(c, 70), few(c, 50)
	local dried = 0
	follow(c, s.time, function(t)
		local x = t / s.time
		-- quick off the staff, slower at the end, where it falls over
		local far = 1 - (1 - x) ^ 1.8
		local grown = math.min(0.35 + x * 2.2, 1)
		local fall = math.clamp((x - 0.72) / 0.28, 0, 1)
		local wide = s.narrow + (s.wide - s.narrow) * far
		local k = math.min(math.floor(far * LOOKS), LOOKS - 1)
		local level = lane.Position.Y
		for i, piece in parts do
			local y = piece.high[k + 1] + (piece.high[k + 2] - piece.high[k + 1]) * (far * LOOKS - k)
			if i == math.ceil(#parts / 2) then
				level = y
			end
			local at = lane * CFrame.new(piece.x * wide / 2, 0, piece.lag - s.far * far)
			local cf = lane.Rotation * CFrame.Angles(0, piece.turn, 0) + v3(at.X, y - 0.2, at.Z)
			local tall = piece.tall * grown * (1 - 0.6 * fall * fall) / 1.54
			local across = wide / #parts * 1.45 / 2.4
			piece.part.CFrame, piece.part.Size =
				Fx.fit("fx_wave", cf, v3(across, tall, s.tall / 1.54 * piece.thick * 0.8))
			piece.part.Transparency = 0.18 + 0.82 * fall
		end
		local lip = lane * CFrame.new(0, 0, -s.far * far - s.tall * 0.12)
		crest.Size = v3(wide * 0.9, 0.6, 0.6)
		crest.CFrame = lane.Rotation + v3(lip.X, level + s.tall * grown * 0.8 * (1 - 0.6 * fall), lip.Z)
		if x * 3 > dried + 0.4 then
			dried += 1
			local at = (lane * CFrame.new(between(-0.25, 0.25) * wide, 0, 1 - s.far * far)).Position
			wet(ground(c, at, params), math.min(wide * 0.8, 9), 1.2)
		end
	end, function()
		for _, piece in parts do
			piece.part:Destroy()
		end
		torn.Enabled, flying.Enabled = false, false
		Debris:AddItem(crest, 0.8 / c.speed)
	end)
end

---------------------------------------------------------------- the staff in the water

-- the way the head of the staff is going; at rest, the way that is given, as seen from the caster
local function heading(c: Context, x: number, y: number, z: number): Vector3
	return BladeTrail.way(c.char) or c.cf:VectorToWorldSpace(v3(x, y, z)).Unit
end

-- what flies off the head when it goes through somebody
local function fling(c: Context, way: Vector3, count: number, speed: number)
	local tip = c.tip()
	Fx.burstStar(tip, 2.6, FOAM, 0.08)
	local on = CFrame.lookAlong(tip, way)
	spray(on * CFrame.Angles(rad(8), 0, 0), few(c, count), speed, 20, 0.85)
	foam(on, few(c, 4), 1.7, speed * 0.6, 22, 0.42)
end

-- the head runs low over the ground and ploughs water out of it
local function skim(c: Context, seconds: number, low: number, step: number)
	local params = Fx.groundOnly(c.char)
	local last = c.tip()
	local count = 0
	follow(c, seconds, function()
		local tip = c.tip()
		local gone = tip - last
		if gone.Magnitude < step then
			return
		end
		last = tip
		count += 1
		local at = ground(c, tip, params)
		if tip.Y - at.Y > low or (not c.mine and count % 2 == 0) then
			return
		end
		wet(at, 3.4, 0.8)
		local way = (gone.Unit + UP * 0.7).Unit
		spray(CFrame.lookAlong(at.Position + UP * 0.3, way), 4, 20, 22, 0.6)
		foam(CFrame.lookAlong(at.Position + UP * 0.4, way), 1, 1.8, 7, 20, 0.5)
	end)
end

-- water from the ground runs to the head of the staff, wherever that is by then
local function gather(c: Context, count: number, near: number, far: number, over: number, size: number)
	local params = Fx.groundOnly(c.char)
	local n = few(c, count)
	for i = 1, n do
		later(c, over * i / n, function()
			local out = c.cf * CFrame.Angles(0, i * 2.4, 0) * CFrame.new(0, 0, -between(near, far))
			local at = ground(c, out.Position, params)
			bead(at.Position + UP * 0.2, c.tip(), size * between(0.7, 1.2), 0.3)
			if i % 3 == 0 then
				ringlet(at, 2.2, 0.4)
			end
		end)
	end
end

-- drops run off the head while she moves it, and the faster it goes the more is torn off, all along its way
function undra.flow(c: Context)
	local last = c.tip()
	local anchor = hidden(CFrame.new(last))
	local fine = emitter(anchor, dropLook(5, 24, 0.55))
	local torn = emitter(anchor, foamLook(1.5, 5, 30, 0.34))
	flip(torn)
	torn.Transparency = NumberSequence.new(0.55, 1)
	local owed = 0
	follow(c, c.move.duration, function(_, dt)
		local tip = c.tip()
		local gone = tip - last
		if dt <= 0 or gone.Magnitude < 0.02 then
			return
		end
		local quick = math.min(gone.Magnitude / dt, 260)
		anchor.Size = v3(0.3, 0.3, math.max(gone.Magnitude, 0.2))
		anchor.CFrame = CFrame.lookAlong((last + tip) / 2, gone.Unit)
		last = tip
		-- about four a frame in a quick swing of mine, hardly any while she stands
		owed += dt * (10 + quick * 0.9) * (if c.mine then 1 else 0.45)
		local now = math.floor(owed)
		owed -= now
		if now > 0 then
			fine.Speed = NumberRange.new(1, 3 + quick * 0.09)
			fine:Emit(now)
			if quick > 60 then
				torn:Emit(math.ceil(now / 3))
			end
		end
	end, function()
		Debris:AddItem(anchor, 0.8 / c.speed)
	end)
end

-- what her water leaves on a body: a glint, then it bursts away from her
function undra.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = v3(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAt(at, at + flat) else CFrame.new(at)
	local size = if heavy then 1.45 else 1
	Fx.burstStar((way * CFrame.new(0, 0.4, 0.6)).Position, 3 * size, FOAM, 0.1)
	local back = way * CFrame.new(0, 0.3, 0.6)
	for i = 1, if heavy then 5 else 3 do
		local out = back * CFrame.Angles(0, 0, i * 2.2 + between(-0.4, 0.4)) * CFrame.Angles(between(0.35, 0.8), 0, 0)
		local stand = out * CFrame.Angles(rad(-90), 0, 0)
		local thick, long = between(0.3, 0.5) * size, between(0.9, 1.7) * size
		local thin = v3(thick * 0.4, long, thick * 0.4)
		flow(
			"fx_drop",
			if i % 2 == 0 then FOAM else MAIN,
			0.15,
			stand,
			v3(thick, long * 0.3, thick),
			stand * CFrame.new(0, 1.2 * size, 0),
			thin,
			between(0.2, 0.3)
		)
	end
	spray(back * CFrame.Angles(rad(22), 0, 0), if heavy then 18 else 10, 30 * size, 34, 0.75)
	foam(back, if heavy then 5 else 3, 1.8 * size, 13, 40, 0.42)
end

---------------------------------------------------------------- the combo

-- up from the floor on her right to high left: the head has just left the ground, which comes up after it
function undra.ebb(c: Context)
	skim(c, 0.05, 2, 1)
	posed(c, function()
		local way = heading(c, -0.85, 0.45, -0.2)
		fling(c, way, 16, 38)
		local under = ground(c, c.tip())
		wet(under, 4.5, 0.9)
		local along = v3(way.X, 0, way.Z)
		for i = 1, 3 do
			later(c, i * 0.025, function()
				local at = ground(c, under.Position - along * (5 - i * 2))
				spray(CFrame.lookAlong(at.Position + UP * 0.2, (along + UP * 1.4).Unit), few(c, 5), 24, 18, 0.7)
				foam(CFrame.lookAlong(at.Position + UP * 0.4, UP + along * 0.4), 1, 2, 9, 20, 0.5)
			end)
		end
	end)
end

-- flat round to the right, and what it pushed aside washes back the other way under it
function undra.backwash(c: Context)
	posed(c, function()
		local way = heading(c, 0.95, 0.08, -0.2)
		fling(c, way, 16, 44)
		local low = ground(c, c.tip())
		local back = -v3(way.X, 0, way.Z)
		later(c, 0.05, function()
			for i = 0, 2 do
				local at = ground(c, low.Position + back * (i * 2.6 - 2) + c.cf.LookVector * between(-1.5, 0.5))
				foam(CFrame.lookAlong(at.Position + UP * 0.4, back + UP * 0.15), few(c, 2), 2.2, 17, 16, 0.6)
				wet(at, 3.6, 0.9)
			end
		end)
	end)
end

-- thrust into the ground at full stretch: the head bites ten studs out, water stands up there and runs on ahead
function undra.heel(c: Context)
	posed(c, function()
		local s = 1 + c.reach
		local ahead = c.cf.LookVector
		local at = ground(c, c.tip())
		splash(c, at, 4.4 * s, 4, ahead * 0.7)
		ringlet(at, 8 * s, 0.4)
		light(c, at.Position + UP * 1.5, 9, 0.22)
		-- the line it was thrust along, on both sides of the shaft
		for i = 1, few(c, 4) do
			local side = if i % 2 == 0 then 1 else -1
			local along = ground(c, at.Position - ahead * i * 1.7 + c.cf.RightVector * side * between(0.8, 2.2))
			wet(along, between(2.6, 3.6), 0.9)
			local out = (c.cf.RightVector * side + UP * 0.9 + ahead * 0.5).Unit
			spray(CFrame.lookAlong(along.Position + UP * 0.2, out), 4, 20, 20, 0.6)
		end
	end)
end

-- hit 1 goes once round her with the head on the floor, hit 2 climbs out of it
function undra.eddy(c: Context)
	local s = 1 + c.reach
	if c.index <= 1 then
		-- from this hit until the head comes up again
		skim(c, 0.18, 2.2, 1.5)
		tideline(c, survey(c, c.floor, c.move.range * s), 5, c.move.range * s, 1.5, 0.42)
		return
	end
	posed(c, function()
		local way = heading(c, -0.85, 0.5, -0.2)
		fling(c, way, 18, 42)
		-- the last of the ring is pulled up under the head
		local at = ground(c, c.tip())
		splash(c, at, 3.2 * s, 4.6, v3(way.X, 0, way.Z) * 0.5)
	end)
end

-- she goes up with the staff behind her back, and the floor sends its water after the head of it
function undra.crest(c: Context)
	gather(c, 12, 2, 5, 0.12, 0.4)
	local at = ground(c, c.floor)
	wet(at, 5, 0.8)
	foam(CFrame.new(at.Position + UP * 0.4) * CFrame.Angles(rad(90), 0, 0), few(c, 5), 2, 10, 60, 0.5)
end

-- the wave falls: it breaks where the head lands and runs on to the end of the line, the bolt leaves out of it
function undra.breaker(c: Context)
	posed(c, function()
		local s = 1 + c.reach
		local ahead = c.cf.LookVector
		local at = ground(c, c.tip())
		local out = (at.Position - c.floor):Dot(ahead)
		splash(c, at, 6 * s, 5, ahead * 0.6)
		ringlet(at, 9 * s, 0.45)
		light(c, at.Position + UP * 2, 12, 0.26)
		surf(c, c.cf.Rotation + at.Position + ahead * 0.5, {
			narrow = 4,
			wide = 8,
			tall = 2.8,
			far = math.max(c.move.range * s - out, 4),
			time = 0.22,
			pieces = 3,
		})
		spray(CFrame.lookAlong(at.Position + UP, (ahead + UP * 0.5).Unit), few(c, 16), 46, 26, 1)
	end)
end

---------------------------------------------------------------- Q, Healing Rain

-- the head draws a slow crescent over the floor, and the floor gives its water up to it
-- the floor stays dark and wet where the wave ran
local function soak(c: Context, land: any, radius: number, time: number)
	for i = 1, few(c, 11) do
		local a, out = i * 2.4, radius * math.sqrt(i / 11) * 0.85
		local at = land.lie(land.centre + v3(math.cos(a) * out, 0, math.sin(a) * out))
		decal(at, Fx.TEX.scorch, WET, 3, between(radius * 0.55, radius * 0.75), time * between(0.8, 1), 0.3)
	end
end

-- water stands up in a crown of splashes round a place
local function crown(c: Context, centre: Vector3, radius: number, size: number)
	local n = few(c, 9)
	for i = 1, n do
		local a = i / n * TAU
		Fx.splash(
			centre + v3(math.cos(a) * radius, 0, math.sin(a) * radius),
			FOAM,
			size * between(0.8, 1.2),
			0.45 / c.speed
		)
	end
end

function undra.scoop(c: Context)
	skim(c, 0.22, 2, 0.9)
	gather(c, 14, 5, 9, 0.2, 0.36)
end

local THIN = v3(0.2, 1, 0.2)

local function raindrop(c: Context, at: CFrame, ringed: boolean)
	local floor = at.Position
	local drop = Fx.mesh("fx_drop", CFrame.new(floor + UP * 14), THIN, FOAM, GLASS)
	if not drop then
		return
	end
	drop.Transparency = 0.1
	local fall = 0.2 / c.speed
	local cf = Fx.fit("fx_drop", CFrame.new(floor), THIN)
	TweenService:Create(drop, TweenInfo.new(fall, Enum.EasingStyle.Linear), { CFrame = cf }):Play()
	Debris:AddItem(drop, fall)
	task.delay(fall, function()
		if ringed then
			ringlet(at, between(1.6, 2.6), 0.45)
		else
			spray(CFrame.lookAlong(floor + UP * 0.1, UP), 4, 11, 35, 0.4)
		end
	end)
end

-- everything goes up from the head of the staff, hangs over them as one cloud and comes down as rain
function undra.rainfall(c: Context)
	local r = c.move.range * (1 + c.reach)
	local linger = c.move.linger
	local pool = if linger then linger.radius or r else r
	local land = survey(c, c.floor, math.max(r, pool))
	posed(c, function()
		local tip = c.tip()
		Fx.burstStar(tip, 4.4, FOAM, 0.1)
		light(c, tip, 11, 0.3)
		local up = CFrame.lookAlong(tip, UP)
		spray(up, few(c, 18), 70, 5, 1)
		foam(up, few(c, 6), 1.8, 46, 7, 0.45)
		later(c, 0.1, function()
			local sky = CFrame.new(land.centre + UP * 15)
			foam(sky * CFrame.Angles(rad(-90), 0, 0), few(c, 14), 5, 3, 60, 1.1, v3(r * 1.3, r * 1.3, 1))
		end)
	end)
	Fx.surge(c.floor, { from = 1.5, to = r * 0.95, height = 3, time = 0.65, body = MAIN, foam = FOAM })
	later(c, 0.3, function()
		crown(c, c.floor, r * 0.7, 4.5)
	end)
	soak(c, land, pool, 2.4)
	-- it lies on the ground as the ground is, for as long as the rain keeps falling
	tideline(c, land, 2, pool, 1.7, 0.45, if linger then linger.time else 0.6)
	local stay = if linger then linger.time else 1.4
	local n = few(c, 15)
	for i = 1, n do
		later(c, 0.12 + 0.3 * i / n, function()
			-- spread evenly, however many there are
			local a, out = i * 2.4, pool * 0.88 * math.sqrt(i / n)
			local at = land.lie(land.centre + v3(math.cos(a) * out, 0, math.sin(a) * out))
			decal(at, Fx.TEX.scorch, WET:Lerp(MAIN, 0.3), 2, between(6, 8.5), stay * between(0.85, 1), 0.55)
		end)
	end
	for i = 1, few(c, 26) do
		later(c, 0.2 + i * 0.03, function()
			local a, out = between(0, TAU), r * math.sqrt(between(0.02, 1))
			raindrop(c, land.lie(land.centre + v3(math.cos(a) * out, 0, math.sin(a) * out)), i % 2 == 0)
		end)
	end
	-- what heals: slow bright beads that rise round her
	later(c, 0.25, function()
		local anchor = hidden(CFrame.lookAlong(c.floor + UP * 0.4, UP), v3(5, 5, 0.4))
		local e = emitter(anchor, {
			size = NumberSequence.new(0.4, 0),
			life = 1,
			speed = 8,
			spread = 6,
			glow = 0.7,
		})
		e:Emit(few(c, 16))
		Debris:AddItem(anchor, 1.1 / c.speed)
	end)
end

---------------------------------------------------------------- E, Bubble Shell

-- the head goes once round her a hand above the ground and drags the water into a ring
function undra.swirl(c: Context)
	skim(c, 0.26, 2.6, 2)
	tideline(c, survey(c, c.floor, 9), 9, 4.5, 1.3, 0.36)
end

-- the butt is driven into the ground, the shell swells out of it until it stands over everybody, then thins like a bubble
function undra.shell(c: Context)
	local r = c.move.range * (1 + c.reach)
	local land = survey(c, c.floor, r)
	Fx.surge(c.floor, { from = 2, to = r, height = 4, time = 0.55, body = MAIN, foam = FOAM })
	crown(c, c.floor, 3, 5)
	later(c, 0.3, function()
		crown(c, c.floor, r * 0.85, 4)
	end)
	soak(c, land, r, 2.4)
	posed(c, function()
		local foot = ground(c, c.hand("right").Position)
		splash(c, foot, 3.6, 3)
		light(c, foot.Position + UP * 2, 12, 0.28)
		Fx.shockDecal(land.centre, MAIN, r, 0.6 / c.speed)
		-- both arms are thrown open: water leaves the palm as well
		local palm = c.hand("left").Position
		local away = v3(palm.X - c.cf.X, 0, palm.Z - c.cf.Z)
		local way = if away.Magnitude > 0.2 then away.Unit else -c.cf.RightVector
		spray(CFrame.lookAlong(palm, (way + UP * 0.2).Unit), few(c, 10), 30, 24)
	end)
	-- the skin of it is drops that stand on the dome for a moment and run down
	later(c, 0.14, function()
		local dome = hidden(CFrame.new(land.centre), Vector3.one * r * 1.9)
		local e = emitter(dome, {
			size = NumberSequence.new(0.75, 0.15),
			life = 0.8,
			speed = 3,
			spread = 0,
			pull = -12,
			long = 1.3,
		})
		e.Shape, e.ShapeStyle = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeStyle.Surface
		e:Emit(few(c, 60))
		Debris:AddItem(dome, 0.9 / c.speed)
	end)
	-- its foot runs out over the ground, that is what shoves the foes
	tideline(c, land, 2.5, r, 2.2, 0.5)
	local arms = few(c, 9)
	for i = 1, arms do
		local a = (i + between(-0.3, 0.3)) * TAU / arms
		local out = v3(math.cos(a), 0, math.sin(a))
		later(c, between(0.02, 0.07), function()
			local at = land.lie(land.centre + out * r * 0.35)
			foam(CFrame.lookAlong(at.Position + UP * 0.6, out + UP * 0.08), 2, 2.6, r * 2.2, 8, 0.6)
			spray(CFrame.lookAlong(at.Position + UP * 0.4, (out + UP * 0.35).Unit), 3, r * 1.3, 12, 0.8)
		end)
		later(c, 0.2, function()
			wet(land.lie(land.centre + out * r * 0.82), between(3.4, 5), 1)
		end)
	end
end

---------------------------------------------------------------- R, Undertow

-- the head of the staff bites here, and the pool that turns round it covers the length of the hit
local POOL = 11

local function rope(c: Context, from: Vector3, to: Vector3, time: number)
	local anchor = hidden(CFrame.new(from))
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Parent, b.Parent = anchor, anchor
	b.WorldPosition = to
	for i, look in TIDE do
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = a, b
		beam.FaceCamera, beam.Segments = true, 1
		beam.Color, beam.LightEmission, beam.LightInfluence = ColorSequence.new(look.colour), look.glow, 0.2
		beam.Width0, beam.Width1 = 1.1 * look.width, 0.5 * look.width
		beam.Transparency, beam.ZOffset = NumberSequence.new(look.clear * 0.6), i * 0.1
		beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
		beam.Parent = anchor
	end
	-- the near end stays on the staff
	follow(c, time, function()
		a.WorldPosition = c.tip()
	end, function()
		anchor:Destroy()
	end)
end

-- the line goes out: the head slaps down, and water jumps up along the lane to the far end of it
function undra.cast(c: Context)
	posed(c, function()
		local ahead = c.cf.LookVector
		local s = 1 + c.reach
		local at = ground(c, c.tip())
		splash(c, at, 3.6 * s, 3.4, ahead * 0.8)
		local front = (if c.move.shape and c.move.shape.kind == "line" then c.move.shape.front else 19) * s
		local out = (at.Position - c.floor):Dot(ahead)
		for i = 1, few(c, 4) do
			later(c, i * 0.02, function()
				local far = out + (front - 1 - out) * i / few(c, 4)
				local here = ground(c, c.floor + ahead * far + c.cf.RightVector * between(-1, 1))
				wet(here, 3.4, 0.9)
				spray(CFrame.lookAlong(here.Position + UP * 0.2, (ahead * 0.6 + UP).Unit), 5, 22, 20, 0.7)
			end)
		end
	end)
end

-- three arms of foam wind into the middle, quicker and quicker, and draw the floor in
local ARMS, STEPS = 3, 7
function undra.whirl(c: Context)
	local r = 8 * (1 + c.reach)
	local land = survey(c, (base(c) * CFrame.new(0, 0, -POOL)).Position, r)
	local anchor = hidden(CFrame.new(land.centre))
	local arms = {}
	for i = 1, ARMS do
		local joints, beams = {}, {}
		for k = 0, STEPS do
			joints[k + 1] = Instance.new("Attachment")
			joints[k + 1].Parent = anchor
			for b, look in if k > 0 then TIDE else {} :: { Line } do
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = joints[k], joints[k + 1]
				beam.FaceCamera, beam.Segments = false, 4
				beam.Color, beam.LightEmission, beam.LightInfluence = ColorSequence.new(look.colour), look.glow, 0.2
				local function width(at: number): number
					return (0.4 + 2.2 * math.sin(math.pi * at / STEPS)) * look.width
				end
				beam.Width0, beam.Width1, beam.ZOffset = width(k - 1), width(k), 0.4 + b * 0.15
				beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
				beam.Transparency = NumberSequence.new(look.clear)
				beam.Parent = anchor
				table.insert(beams, beam)
			end
		end
		arms[i] = { joints = joints, start = i * TAU / ARMS + between(-0.25, 0.25), beams = beams }
	end
	wet(land.lie(land.centre), r * 1.3, 1.2)
	local turning = 0.35
	follow(c, turning, function(t)
		local open = math.min(t / 0.1, 1)
		local turn = t * (7 + t * 24)
		for _, arm in arms do
			local points = {}
			for k = 0, STEPS do
				local x = k / STEPS
				local a, out = arm.start + turn + x * 2.6, (0.6 + (r - 0.6) * (1 - x) ^ 0.8) * open
				points[k + 1] = land.point(land.centre.X + math.cos(a) * out, land.centre.Z + math.sin(a) * out)
					+ UP * (0.25 + 0.5 * x)
			end
			for k, joint in arm.joints do
				local along = (points[math.min(k + 1, STEPS + 1)] - points[math.max(k - 1, 1)]).Unit
				local flat = land.centre - points[k]
				local inward = v3(flat.X, 0.4, flat.Z).Unit
				local across = inward - along * inward:Dot(along)
				if across.Magnitude > 0.05 then
					joint.WorldCFrame = CFrame.fromMatrix(points[k], along, across.Unit)
				end
			end
		end
	end, function()
		anchor:Destroy()
	end)
	for i = 1, few(c, 12) do
		later(c, i * 0.026, function()
			local a = i * 2.4
			local out = v3(math.cos(a), 0, math.sin(a))
			local at = land.point(land.centre.X + out.X * r * 0.9, land.centre.Z + out.Z * r * 0.9)
			-- the way the arms turn, and a little inwards
			local way = (v3(-out.Z, 0.25, out.X) - out * 0.6).Unit
			foam(CFrame.lookAlong(at + UP * 0.4, way), 1, 2, 20, 10, 0.4)
			spray(CFrame.lookAlong(at + UP * 0.3, way), 3, 26, 12, 0.7)
		end)
	end
end

-- she hangs her weight on the staff and the whole pool comes home over the ground
function undra.haul(c: Context)
	local s = 1 + c.reach
	local floor = base(c)
	local front = 18 * s
	-- its lane runs from the far end back to her
	surf(c, floor * CFrame.new(0, 0, -front) * CFrame.Angles(0, math.pi, 0), {
		narrow = 15,
		wide = 5,
		tall = 3.4,
		far = front - 3.5,
		time = 0.26,
		pieces = 4,
	})
	posed(c, function()
		rope(c, c.tip(), (floor * CFrame.new(0, 0.6, -POOL)).Position, 0.12)
		fling(c, heading(c, 0, 0.45, 0.85), 14, 34)
	end)
	for i = 1, few(c, 7) do
		later(c, i * 0.015, function()
			local from = (floor * CFrame.new(between(-6, 6), between(0.4, 2.5), -between(9, front))).Position
			bead(from, (floor * CFrame.new(between(-1.5, 1.5), 1, -3.5)).Position, 0.5, 0.32)
		end)
	end
	later(c, 0.2, function()
		splash(c, ground(c, (floor * CFrame.new(0, 0, -4)).Position), 4.2, 3.2, -c.cf.LookVector * 0.5)
	end)
end

---------------------------------------------------------------- C, Tidal Wave

-- the sea draws back before it comes: the line of foam closes on her and the floor ahead runs dry towards the staff
function undra.ebbing(c: Context)
	tideline(c, survey(c, c.floor, 11), 11, 2.5, 1.6, 0.42)
	local params = Fx.groundOnly(c.char)
	for i = 1, few(c, 9) do
		later(c, i * 0.025, function()
			local from = ground(c, (c.cf * CFrame.new(between(-7, 7), 0, -between(6, 16))).Position, params)
			local to = ground(c, c.tip(), params).Position + UP * 0.4
			bead(from.Position + UP * 0.3, to, 0.5, 0.42)
			foam(CFrame.lookAlong(from.Position + UP * 0.4, to - from.Position), 1, 1.8, 16, 8, 0.5)
		end)
	end
end

local function lane(c: Context): (number, number)
	local shape = c.move.shape
	local s = 1 + c.reach
	if shape and shape.kind == "line" then
		return shape.front * s, shape.halfWidth * 2
	end
	return c.move.range * s, 22
end

-- the first wave is scooped up from behind her: it leaves the staff narrow and opens to the width of the hit
function undra.swell(c: Context)
	posed(c, function()
		local front, wide = lane(c)
		fling(c, heading(c, -0.66, 0.74, -0.1), 18, 40)
		local at = ground(c, c.tip())
		wet(at, 5, 1)
		surf(c, base(c) * CFrame.new(0, 0, -5), {
			narrow = 7,
			wide = wide,
			tall = 4.6,
			far = front - 6,
			time = 0.46,
			pieces = 5,
		})
	end)
end

-- the second is shoved off the staff lying across, as wide as the street from the start, and leaves the lane wet
function undra.wall(c: Context)
	posed(c, function()
		local front, wide = lane(c)
		-- the shaft itself pushes: foam leaves it along its whole length
		local shaft = CFrame.lookAlong((c.hand("right").Position + c.tip()) / 2, c.cf.LookVector)
		foam(shaft, few(c, 8), 2.2, 26, 14, 0.45, v3(7, 0.6, 0.4))
		spray(shaft * CFrame.Angles(rad(14), 0, 0), few(c, 22), 48, 26, 1)
		Fx.burstStar((shaft * CFrame.new(0, 0, -0.8)).Position, 4.6, FOAM, 0.09)
		light(c, shaft.Position + UP, 12, 0.28)
		surf(c, base(c) * CFrame.new(0, 0, -6), {
			narrow = wide * 0.8,
			wide = wide,
			tall = 7.6,
			far = front - 7,
			time = 0.6,
			pieces = 7,
		})
		-- where it ends it falls over
		later(c, 0.5, function()
			for i = -1, 1 do
				local at = ground(c, (base(c) * CFrame.new(i * wide * 0.32, 0, 1.5 - front + math.abs(i) * 2)).Position)
				splash(c, at, between(4, 5.5), between(3.4, 5), c.cf.LookVector * 0.7)
			end
		end)
	end)
end

---------------------------------------------------------------- X, Moonlit Deluge

-- she rakes the tide in from her right and from her left: it comes from as far as it will later reach
function undra.tide(c: Context)
	skim(c, 0.55, 2, 1.3)
	local land = survey(c, c.floor, 18)
	for i = 0, 1 do
		later(c, i * 0.32, function()
			tideline(c, land, 18, 3, 2, 0.55)
		end)
	end
	local n = few(c, 20)
	for i = 1, n do
		later(c, i * 0.7 / n, function()
			local a, out = i * 2.4, between(9, 16)
			local from = land.point(land.centre.X + math.cos(a) * out, land.centre.Z + math.sin(a) * out)
			local to = land.centre + UP * between(0.4, 1.6)
			bead(from + UP * 0.3, to, between(0.4, 0.75), 0.5)
			if i % 2 == 0 then
				foam(CFrame.lookAlong(from + UP * 0.4, to - from), 1, 2.4, 24, 8, 0.6)
			end
		end)
	end
end

-- how high the soles are above the ground: the clip lifts the body, the root stays
local function lifted(c: Context): number
	local torso = c.char:FindFirstChild("UpperTorso") or c.char:FindFirstChild("Torso")
	return if torso and torso:IsA("BasePart") then torso.Position.Y - c.floor.Y - 3.1 else 0
end

type Column = { name: string, colour: Color3, clear: number, wide: number, turn: number }
local COLUMN: { Column } = {
	{ name = "fx_tornado", colour = MAIN, clear = 0.42, wide = 1.9, turn = 7 },
	{ name = "fx_funnel", colour = DEEP, clear = 0.55, wide = 2.3, turn = -4 },
}

-- a pillar of water carries her up and stands under her until she comes down
function undra.rise(c: Context)
	local floor = ground(c, c.floor)
	local up = CFrame.new(floor.Position)
	-- marks rise f62 and fall f150
	local stands = 1.45
	local parts: { { part: MeshPart, look: Column } } = {}
	for _, look in COLUMN do
		local p = Fx.mesh(look.name, up, 0.1, look.colour, GLASS)
		if p then
			p.Transparency = look.clear
			table.insert(parts, { part = p, look = look })
		end
	end
	-- the glass is only its core: water shoots up in it and hangs round the foot as foam
	local core = hidden(CFrame.lookAlong(floor.Position + UP * 0.3, UP), v3(2.4, 2.4, 0.3))
	local shoots = emitter(core, {
		size = NumberSequence.new(0.8, 0.3),
		life = 0.42,
		speed = 17,
		spread = 7,
		long = 1.8,
	})
	local foot = emitter(core, foamLook(2.3, 9, 75, 0.6))
	flip(foot)
	shoots.Rate, foot.Rate = few(c, 60), few(c, 22)
	follow(c, stands, function(t)
		local high = math.max(lifted(c), 0.3)
		for i, piece in parts do
			local look = piece.look
			local wide = look.wide * (1 + math.sin(t * 7 + i * 2) * 0.08)
			local turned = up * CFrame.Angles(0, t * look.turn, 0)
			piece.part.CFrame, piece.part.Size = Fx.fit(look.name, turned, v3(wide, high / 3.05, wide))
		end
		shoots.Speed = NumberRange.new(high * 1.6, high * 2.6 + 2)
	end, function()
		-- it loses its hold and falls together
		for _, piece in parts do
			Fx.morph(piece.part, piece.look.name, up, v3(4, 0.2, 4), 0.3)
		end
		shoots.Enabled, foot.Enabled = false, false
		Debris:AddItem(core, 0.7 / c.speed)
	end)
	splash(c, floor, 5, 3.4)
	ringlet(floor, 11, 0.5)
end

-- where the hit has its middle: ahead of her
local function middle(c: Context): Vector3
	local shape = c.move.shape
	local ahead = if shape and shape.kind == "sphere" then shape.ahead or 0 else 0
	return (base(c) * CFrame.new(0, 0, -ahead)).Position
end

-- the moon answers over the staff, and its light comes down as slow drops on everybody on her side
function undra.moon(c: Context)
	local r = c.move.range * (1 + c.reach)
	local land = survey(c, middle(c), r)
	posed(c, function()
		local high = c.tip() + UP * 3.4
		local ball =
			Fx.neon(Vector3.one * 0.4, CFrame.new(high), FOAM:Lerp(Color3.new(1, 1, 1), 0.4), Enum.PartType.Ball)
		ball.Transparency = 0.12
		local pop = TweenInfo.new(0.2 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
		TweenService:Create(ball, pop, { Size = Vector3.one * 3.2 }):Play()
		-- it dissolves when the wheel begins
		later(c, 0.36, function()
			Fx.fade(ball, 0.3, { Size = Vector3.one * 3.9 })
			spray(CFrame.lookAlong(high, UP), few(c, 14), 16, 180, 0.8)
		end)
		c.cleanup(function()
			Debris:AddItem(ball, 0.7)
		end)
		Fx.burstStar(high, 7, FOAM, 0.12)
		light(c, high, 13, 0.6)
		-- the water she brought up hangs round it for a moment
		foam(CFrame.new(high), few(c, 6), 2.4, 6, 180, 0.8)
	end)
	tideline(c, land, 3, r, 2, 0.7)
	for i = 1, few(c, 24) do
		later(c, 0.08 + i * 0.025, function()
			local a, out = i * 2.4, r * math.sqrt(between(0.02, 0.95))
			local at = land.lie(land.centre + v3(math.cos(a) * out, 0, math.sin(a) * out))
			bead(at.Position + UP * between(9, 12), at.Position, 0.34, 0.6)
			if i % 4 == 0 then
				later(c, 0.3, function()
					ringlet(at, 2.6, 0.5)
				end)
			end
		end)
	end
end

-- the wheel over her head gathers the sea into one body, which comes down with the head of the staff
function undra.wheel(c: Context)
	-- marks wheel f108, fall f150 and hit2 f156
	local falls, lands = 0.7, 0.8
	local goal = middle(c) + UP * 2.5
	local hang = c.cf.Position + UP * 13.5
	local sea = Fx.neon(Vector3.one, CFrame.new(hang), DEEP:Lerp(MAIN, 0.5), Enum.PartType.Ball)
	sea.Material, sea.Transparency = GLASS, 0.25
	local belt = Fx.mesh("fx_gust", sea.CFrame, 1, FOAM, GLASS)
	if belt then
		belt.Transparency = 0.35
	end
	-- the ball itself is smooth: torn water all over it takes the edge away
	local torn = emitter(sea, foamLook(2.6, 3, 40, 0.42))
	flip(torn)
	local flying = emitter(sea, dropLook(9, 40, 0.8))
	for _, e in { torn, flying } do
		e.Shape, e.ShapeStyle = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeStyle.Surface
	end
	torn.Rate, flying.Rate = few(c, 60), few(c, 40)
	follow(c, lands, function(t)
		local size = 1.5 + 7.5 * math.min(t / 0.6, 1) ^ 0.7
		local fall = math.clamp((t - falls) / (lands - falls), 0, 1)
		local at = hang:Lerp(goal, fall * fall)
		-- never quite round
		local swell = math.sin(t * 13) * 0.05
		sea.Size = Vector3.one * size * (1 + swell)
		sea.CFrame = CFrame.new(at) * CFrame.Angles(0.3, t * 9, 0)
		if belt then
			local round = CFrame.new(at) * CFrame.Angles(rad(14), t * 14, 0)
			belt.CFrame, belt.Size = Fx.fit("fx_gust", round, v3(size * 0.62, 3, size * 0.7))
		end
	end, function()
		torn.Enabled, flying.Enabled = false, false
		sea.Transparency = 1
		Debris:AddItem(sea, 0.8 / c.speed)
		if belt then
			belt:Destroy()
		end
	end)
	for i = 1, few(c, 14) do
		later(c, i * 0.035, function()
			-- half of it comes off the head of the staff, the rest out of the air
			local out = c.cf * CFrame.Angles(0, i * 1.7, 0) * CFrame.new(0, between(2, 8), -between(7, 11))
			bead(if i % 2 == 0 then c.tip() else out.Position, hang, 0.6, 0.32)
		end)
	end
end

-- the sea lands, under the head of the staff, and runs out to the edge of the hit
function undra.deluge(c: Context)
	local r = c.move.range * (1 + c.reach)
	local land = survey(c, middle(c), r)
	local centre = land.lie(land.centre)
	posed(c, function()
		splash(c, centre, 11, 9)
		splash(c, ground(c, c.tip()), 5, 4, c.cf.LookVector * 0.5)
		Fx.burstStar(centre.Position + UP * 2, 15, FOAM, 0.1)
		light(c, centre.Position + UP * 3, 13, 0.4)
	end)
	-- a front of its own for every direction, no two alike
	local arms = few(c, 8)
	for i = 1, arms do
		local a = (i + between(-0.2, 0.2)) * TAU / arms
		local out = v3(math.cos(a), 0, math.sin(a))
		surf(c, CFrame.lookAlong(land.centre + out * 4, out), {
			narrow = 3,
			wide = r * TAU / arms * 0.75,
			tall = between(2.6, 3.8),
			far = r - 5,
			time = between(0.4, 0.5),
			pieces = 1,
		})
	end
	tideline(c, land, 4, r, 2.6, 0.6)
	later(c, 0.14, function()
		tideline(c, land, 3, r * 0.7, 1.8, 0.55)
	end)
	-- the water that was thrown up stands for a moment in single jets
	for i = 1, few(c, 4) do
		later(c, 0.05 + (i % 3) * 0.05, function()
			local a, far = i * 2.4, r * between(0.35, 0.65)
			local at = land.lie(land.centre + v3(math.cos(a) * far, 0, math.sin(a) * far))
			splash(c, at, between(2.4, 3.6), between(3.5, 5.5))
		end)
	end
	later(c, 0.15, function()
		foam(CFrame.lookAlong(land.centre + UP * 1.5, UP), few(c, 14), 4.4, 10, 80, 1.1, v3(r * 0.9, r * 0.9, 1))
	end)
	-- what went up comes down as a last short rain on wet ground
	for i = 1, few(c, 20) do
		later(c, 0.4 + i * 0.025, function()
			local a, far = i * 2.4 + 1, r * math.sqrt(between(0.03, 0.9))
			local at = land.lie(land.centre + v3(math.cos(a) * far, 0, math.sin(a) * far))
			bead(at.Position + UP * 11, at.Position, 0.32, 0.4)
			if i % 3 == 0 then
				wet(at, between(4, 6), 1.4)
			elseif i % 3 == 1 then
				ringlet(at, 2.6, 0.5)
			end
		end)
	end
end

---------------------------------------------------------------- the two blows of a jump

-- a tongue of water that shoots off along a way and thins out as it goes
local function tongue(
	at: Vector3,
	way: Vector3,
	long: number,
	thick: number,
	gone: number,
	time: number,
	colour: Color3
)
	local up = if math.abs(way.Y) > 0.95 then Vector3.xAxis else UP
	local stand = CFrame.fromMatrix(at, way:Cross(up).Unit, way)
	flow(
		"fx_drop",
		colour,
		0.18,
		stand,
		v3(thick, long * 0.25 / 1.6, thick),
		stand * CFrame.new(0, gone, 0),
		v3(thick * 0.35, long / 1.6, thick * 0.35),
		time
	)
end

local function tint(i: number): Color3
	return if i % 3 == 0 then FOAM elseif i % 3 == 1 then MAIN else DEEP
end

-- a low wave that breaks away from her on all sides, over the ground as it is: taller and first in front, where the
-- staff came down, lower and later behind her
type Roll = { part: MeshPart, out: Vector3, tall: number, wait: number, far: number, turn: number }
local function breakers(c: Context, land: Land, from: number, to: number, tall: number, time: number)
	local n = if c.mine then 11 else 7
	local rolls: { Roll } = {}
	for i = 1, n do
		local a = (i + between(-0.18, 0.18)) * TAU / n
		local out = (c.cf.Rotation * CFrame.Angles(0, a, 0)).LookVector
		local front = (out:Dot(c.cf.LookVector) + 1) / 2
		local p = Fx.mesh("fx_wave", CFrame.new(land.centre), 0.1, if i % 2 == 0 then DEEP else MAIN, GLASS)
		if p then
			table.insert(rolls, {
				part = p,
				out = out,
				tall = tall * (0.5 + 0.5 * front) * between(0.8, 1.1),
				wait = 0.07 * (1 - front),
				far = to * between(0.9, 0.97),
				turn = between(-0.14, 0.14),
			})
		end
	end
	local function place(t: number)
		for _, roll in rolls do
			local x = math.clamp((t - roll.wait) / (time - 0.07), 0, 1)
			local r = from + (roll.far - from) * (1 - (1 - x) ^ 2)
			local fall = math.clamp((x - 0.55) / 0.45, 0, 1)
			local at = land.point(land.centre.X + roll.out.X * r, land.centre.Z + roll.out.Z * r)
			local high = roll.tall * math.min(0.3 + x * 3.5, 1) * (1 - 0.8 * fall)
			local cf = CFrame.lookAlong(at - UP * 0.15, roll.out) * CFrame.Angles(0, roll.turn, 0)
			local size = v3(r * TAU / n * 1.3 / 2.4, high / 1.54, roll.tall / 1.54 * 0.9)
			roll.part.CFrame, roll.part.Size = Fx.fit("fx_wave", cf, size)
			roll.part.Transparency = if x <= 0 then 1 else 0.2 + 0.8 * fall ^ 1.5
		end
	end
	place(0)
	follow(c, time, place, function()
		for _, roll in rolls do
			roll.part:Destroy()
		end
	end)
	-- the lip is torn into drops on its way, and where it ends it leaves the ground wet
	for i, roll in rolls do
		later(c, roll.wait + time * 0.35, function()
			local at = land.centre + roll.out * (from + (roll.far - from) * 0.6)
			local lip = land.point(at.X, at.Z) + UP * roll.tall * 0.8
			spray(CFrame.lookAlong(lip, (roll.out + UP * 0.6).Unit), few(c, 5), 24, 26, 0.65)
		end)
		if i % 2 == 0 then
			later(c, roll.wait + time * 0.6, function()
				wet(land.lie(land.centre + roll.out * roll.far * 0.85), between(4, 5.5), 1.1)
			end)
		end
	end
end

-- in the air: the staff stops dead and its water does not, it goes on ahead as the bolt. A little is still carried round
-- the way the head came
function undra.air1(c: Context)
	posed(c, function()
		local tip = c.tip()
		local ahead = c.cf.LookVector
		local round = -c.cf.RightVector
		Fx.burstStar(tip, 2.8, FOAM, 0.08)
		for i = 1, few(c, 5) do
			local off = c.cf.RightVector * between(-0.22, 0.22) + UP * between(-0.16, 0.2)
			local way = (ahead + off).Unit
			tongue(tip, way, between(2.2, 3.8), between(0.3, 0.55), between(3, 5.5), between(0.2, 0.32), tint(i))
		end
		spray(CFrame.lookAlong(tip, ahead), few(c, 16), 58, 9, 0.8)
		spray(CFrame.lookAlong(tip, (round + ahead * 0.5 + UP * 0.1).Unit), few(c, 8), 30, 20, 0.6)
	end)
end

-- she hangs under the raised staff, and the wet air runs together at the head of it
function undra.brim(c: Context)
	local n = few(c, 9)
	for i = 1, n do
		later(c, 0.1 * i / n, function()
			local tip = c.tip()
			local a = i * 2.4
			local out = v3(math.cos(a), between(-0.5, 0.7), math.sin(a)).Unit
			bead(tip + out * between(2.6, 4.2), tip, between(0.3, 0.5), 0.16)
		end)
	end
end

-- the fall that ends on the ground: the head breaks on it like a wave, a crown of water stands up there, and the wave
-- runs out from under her to the edge of the hit
function undra.air2(c: Context)
	local r = c.move.range * (1 + c.reach)
	local land = survey(c, c.floor, r)
	breakers(c, land, 3, r, 2.9, 0.44)
	tideline(c, land, 3, r, 1.8, 0.46)
	posed(c, function()
		local ahead = c.cf.LookVector
		local at = ground(c, c.tip())
		Fx.burstStar(at.Position + UP * 0.7, 5, FOAM, 0.08)
		light(c, at.Position + UP * 2, 12, 0.24)
		-- the ground gives under it and the water stands in the split
		local split = at * CFrame.new(0, 0.05, 0) * CFrame.Angles(0, between(-0.3, 0.3), 0)
		Fx.crackMark(split, 5, 4, WET, 0.8 / c.speed)
		wet(at, 8, 1.3)
		local n = few(c, 9)
		for i = 1, n do
			local out = CFrame.Angles(0, (i + between(-0.35, 0.35)) * TAU / n, 0).LookVector
			local way = (UP * between(0.9, 1.8) + out * between(0.6, 1.1) + ahead * 0.45).Unit
			local long = between(2.2, 4.6)
			tongue(
				at.Position + out * between(0.5, 1.2),
				way,
				long,
				between(0.45, 0.9),
				long * 0.45,
				between(0.3, 0.46),
				tint(i)
			)
		end
		spray(CFrame.lookAlong(at.Position + UP * 0.4, (UP * 1.2 + ahead * 0.6).Unit), few(c, 24), 40, 42, 0.95)
	end)
end

return undra
