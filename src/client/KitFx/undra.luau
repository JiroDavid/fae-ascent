--!strict
-- the effects of the undra kit, the umbrella. Data/Kits/undra.luau names them (fx = "ebb") and Casts.luau calls them,
-- for your own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- a cut is read out of the block clip itself, so it lies where the drawn umbrella goes, open, spinning or thrown.
-- Frame numbers are those of art/combat/r6/races6/night_umbrella.py and night_umbrella_skills.py. Nothing outlives
-- 0.3 s but what an ability lays down as its field
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local Clip = require(Shared.Rules.Clip)
local Imbue = require(Shared.Rules.Imbue)
local Client = script.Parent.Parent
local Body6 = require(Client:WaitForChild("Body6"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
local SlashFx = require(Client:WaitForChild("SlashFx"))
type Context = FxContext.Context

local MAIN = Color3.fromRGB(48, 136, 245)
local FOAM = Color3.fromRGB(196, 242, 255)
local DEEP = Color3.fromRGB(18, 66, 170)
local GLASS = Enum.Material.Glass
local UP = Vector3.yAxis
local TAU = math.pi * 2
local rad = math.rad
local v3 = Vector3.new

-- studs from the fist along the shaft: the ferrule and the middle of the canopy
local TIP, HEAD = 5.4, 3.6
-- longest anything is seen that is not a field
local GONE = SlashFx.MOST

local undra = {}

-- the fx of the plain blows also have something to show with a wooden or iron umbrella, for Casts to ask
undra.plain = {
	ebb = true,
	backwash = true,
	heel = true,
	eddy = true,
	breaker = true,
	air1 = true,
	air2 = true,
}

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
	local life = math.min(look.life, GONE)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, clear),
		NumberSequenceKeypoint.new(0.6, clear + (1 - clear) * 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(life * 0.45, life)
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
		life = GONE,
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
	Debris:AddItem(anchor, (GONE + 0.05) / math.min(pace(), 1))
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
	Debris:AddItem(anchor, (math.min(life, GONE) + 0.05) / math.min(pace(), 1))
end

-- a flat mark on the ground that opens and is gone, only the thin picture of a ripple
local function ringlet(at: CFrame, size: number, time: number)
	local anchor = hidden(at * CFrame.new(0, 0.14, 0))
	local e = emitter(anchor, {
		texture = Fx.TEX.ring,
		colour = ColorSequence.new(FOAM),
		size = NumberSequence.new(size * 0.08, size * 0.5),
		life = time,
		speed = 0.01,
		spread = 0,
		glow = 0.3,
		clear = 0.45,
	})
	e.Lifetime, e.RotSpeed = NumberRange.new(math.min(time, GONE)), NumberRange.new(0)
	e.Orientation, e.EmissionDirection = Enum.ParticleOrientation.VelocityPerpendicular, Enum.NormalId.Top
	e.ZOffset = 0.3
	e:Emit(1)
	Debris:AddItem(anchor, (GONE + 0.05) / math.min(pace(), 1))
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
	TweenService:Create(lamp, TweenInfo.new(math.min(time, GONE) / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, math.min(time, GONE) / c.speed)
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
	local real = math.min(time, GONE) / pace()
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
	Fx.fling(CFrame.lookAt(from, to), "drop", colour, 1, way.Magnitude, size * 1.6, 0, math.min(time, GONE))
end

-- water that stands up where something struck: a glint, drops and foam, leaning along the way of the blow
local function splash(c: Context, at: CFrame, wide: number, tall: number, lean: Vector3?)
	Fx.burstStar(at.Position + UP * 0.6, wide * 0.9, FOAM, 0.08)
	local over = lean or Vector3.zero
	Fx.splash(at.Position + over * 0.4, MAIN:Lerp(FOAM, 0.35), math.max(wide, tall) * 0.9, GONE / c.speed)
	local anchor = hidden(CFrame.lookAlong(at.Position + UP * 0.4, (UP * 1.3 + over).Unit))
	emitter(anchor, dropLook(16 + tall * 5, 38, 0.6 + wide * 0.05)):Emit(few(c, math.ceil(6 + wide * 2.4)))
	local white = emitter(anchor, foamLook(wide * 0.42, 9 + tall, 65, GONE))
	flip(white)
	white:Emit(few(c, 5))
	Debris:AddItem(anchor, (GONE + 0.05) / math.min(pace(), 1))
	ringlet(at, wide * 1.8, GONE)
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
	-- only a field lies there longer than a blink
	time = if stay then time else math.min(time, GONE)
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
	end, function()
		for _, piece in parts do
			piece.part:Destroy()
		end
		torn.Enabled, flying.Enabled = false, false
		Debris:AddItem(crest, GONE / c.speed)
	end)
end

---------------------------------------------------------------- the umbrella, as the clip draws it

local function look(c: Context, time: number?): SlashFx.Look
	local player = Players:GetPlayerFromCharacter(c.char)
	local race = (player and player:GetAttribute("Race") or "undra") :: string
	return {
		race = race,
		weight = SlashFx.weight("umbrella", race),
		plain = Imbue.plain(c.char:GetAttribute("Make"), c.move),
		time = time,
	}
end

-- wood and iron throw no water
local function wetted(c: Context): boolean
	return not look(c).plain
end

-- the umbrella on a frame of the clip, -Z towards the ferrule. asked: the frame it is now
local function tool(c: Context, frame: number, asked: number): CFrame?
	local name = "undra_" .. (c.move.clip or "")
	if not Body6.has(name) then
		return nil
	end
	local held = Body6.weapon(Body6.sample(name, frame / 60), "RW")
	if not held then
		return nil
	end
	local travel = Body6.raw(name).travel
	if not travel then
		return c.cf * held
	end
	local x, z = Clip.travel(travel, frame / 60)
	local nx, nz = Clip.travel(travel, asked / 60)
	return c.cf * CFrame.new(x - nx, 0, z - nz) * held
end

-- where a point of the shaft is on a frame, or where it would be without the clip
local function along(c: Context, frame: number, asked: number, far: number): Vector3
	local at = tool(c, frame, asked)
	return if at then (at * CFrame.new(0, 0, -far)).Position else c.tip()
end

-- a layered slash along the way the ferrule (or the point far up the shaft) goes from frame a to frame b
local function sweep(c: Context, a: number, b: number, asked: number, width: number, time: number?, far: number?)
	local places: { Vector3 }, out: { Vector3 } = {}, {}
	for k = 0, (b - a) * 2 do
		local at = tool(c, a + k / 2, asked)
		if at then
			local tip = (at * CFrame.new(0, 0, -(far or TIP))).Position
			local last = places[#places]
			if not last or (tip - last).Magnitude > 0.15 then
				table.insert(places, tip)
				table.insert(out, at.LookVector)
			end
		end
	end
	SlashFx.path(places, out, width, look(c, time or 0.24))
end

-- the rim of the open canopy, as a ring across the shaft
local function disc(c: Context, frame: number, asked: number, radius: number, time: number?)
	local at = tool(c, frame, asked)
	if at then
		SlashFx.ring(at * CFrame.new(0, 0, -HEAD), radius, look(c, time or 0.2))
	end
end

-- runs when the clip comes to a later frame than the one asked for
local function cue(c: Context, asked: number, frame: number, run: () -> ())
	later(c, (frame - asked) / 60, function()
		if c.root.Parent then
			run()
		end
	end)
end

-- drops run off the canopy while she moves it, and the faster it goes the more is torn off, all along its way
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
	foam(back, if heavy then 5 else 3, 1.8 * size, 13, 40, GONE)
end

---------------------------------------------------------------- the combo

-- Ebb: the point comes round low from behind into one straight line, and the canopy blooms on the touch
function undra.ebb(c: Context)
	sweep(c, 12, 20, 18, 2.6)
	local at = tool(c, 19, 18)
	if at then
		SlashFx.thrust(at, TIP + 3, look(c, 0.24))
	end
	-- the thrust is hidden behind her, the bloom is what shows it
	disc(c, 20, 18, 3.6, 0.22)
	if wetted(c) then
		local tip = along(c, 19, 18, TIP)
		spray(CFrame.lookAlong(tip, c.cf.LookVector), few(c, 14), 34, 24, 0.8)
		foam(CFrame.lookAlong(tip, c.cf.LookVector), few(c, 4), 1.7, 18, 26, GONE)
	end
end

-- Backwash: whipped flat across to full reach
function undra.backwash(c: Context)
	sweep(c, 11, 19, 16, 3)
	SlashFx.speedLines(along(c, 16, 16, TIP), c.cf.RightVector, look(c))
	if wetted(c) then
		local way = c.cf.RightVector
		spray(CFrame.lookAlong(along(c, 16, 16, TIP), way), few(c, 14), 40, 18, 0.8)
	end
end

-- Heel: over her head and half a circle down into the floor
function undra.heel(c: Context)
	sweep(c, 16, 25, 24, 3.2, 0.28)
	local tip = along(c, 24, 24, TIP)
	local foot = v3(tip.X, c.floor.Y, tip.Z)
	SlashFx.crack(foot, 4.5, look(c))
	if wetted(c) then
		local at = ground(c, foot)
		splash(c, at, 4.4 * (1 + c.reach), 4, c.cf.LookVector * 0.7)
		light(c, at.Position + UP * 1.5, 9, 0.22)
	end
end

-- Eddy: hit 1 scoops the open canopy up through them, hit 2 is the thrown wheel cutting on its way home
function undra.eddy(c: Context)
	if c.index <= 1 then
		sweep(c, 9, 17, 14, 3.4, 0.24)
		-- the wheel in flight shows its rim
		for _, frame in { 20, 25, 30 } do
			cue(c, 14, frame, function()
				disc(c, frame, 14, 3.2, 0.16)
			end)
		end
		return
	end
	sweep(c, 29, 40, 36, 3.8, 0.28, HEAD)
	disc(c, 36, 36, 3.6, 0.22)
	if wetted(c) then
		local at = along(c, 36, 36, HEAD)
		spray(CFrame.lookAlong(at, -c.cf.RightVector), few(c, 14), 36, 40, 0.8)
		foam(CFrame.new(at), few(c, 4), 1.7, 14, 180, GONE)
	end
end

-- she goes up with the umbrella drawn back, and the floor sends its water after it
function undra.crest(c: Context)
	local params = Fx.groundOnly(c.char)
	for i = 1, few(c, 8) do
		local out = c.cf * CFrame.Angles(0, i * 2.4, 0) * CFrame.new(0, 0, -between(2, 5))
		local at = ground(c, out.Position, params)
		bead(at.Position + UP * 0.2, along(c, 26, 18, HEAD), between(0.3, 0.5), 0.2)
	end
end

-- Breaker: down the longest lunge into the ground, the canopy thrown open ahead, a second pump of water after it
function undra.breaker(c: Context)
	sweep(c, 26, 35, 32, 3.6, GONE)
	local tip = along(c, 33, 32, TIP)
	local foot = v3(tip.X, c.floor.Y, tip.Z)
	SlashFx.crack(foot, 6, look(c))
	SlashFx.speedLines(tip, c.cf.LookVector, look(c))
	disc(c, 33, 32, 5, 0.26)
	cue(c, 32, 48, function()
		disc(c, 48, 32, 3.6, 0.2)
	end)
	if wetted(c) then
		local at = ground(c, foot)
		splash(c, at, 6 * (1 + c.reach), 5, c.cf.LookVector * 0.6)
		light(c, at.Position + UP * 2, 12, 0.26)
		spray(CFrame.lookAlong(at.Position + UP, (c.cf.LookVector + UP * 0.5).Unit), few(c, 16), 46, 26, 1)
	end
end

---------------------------------------------------------------- in the air

-- Spindrift: the open canopy round her twice and climbing
function undra.air1(c: Context)
	sweep(c, 14, 23, 20, 3, 0.24)
	disc(c, 20, 20, 3, 0.18)
	cue(c, 20, 25, function()
		sweep(c, 23, 33, 25, 3, 0.22)
		disc(c, 27, 25, 3, 0.18)
	end)
end

-- the roll forward under the canopy, then the long hang with it spinning overhead
function undra.brim(c: Context)
	disc(c, 14, 12, 3.4)
	cue(c, 12, 22, function()
		disc(c, 22, 12, 3.8)
	end)
end

-- Downpour: straight down, ferrule first
function undra.air2(c: Context)
	sweep(c, 28, 34, 34, 3.8, GONE)
	local at = tool(c, 33, 34)
	if at then
		SlashFx.thrust(at, TIP + 1.5, look(c, 0.24))
	end
	local tip = along(c, 34, 34, TIP)
	local foot = v3(tip.X, c.floor.Y, tip.Z)
	SlashFx.crack(foot, 7, look(c))
	SlashFx.ring(CFrame.lookAlong(foot + UP * 0.3, UP), 7 * (1 + c.reach), look(c))
	if wetted(c) then
		local land = ground(c, foot)
		splash(c, land, 6, 5)
		light(c, land.Position + UP * 2, 12, 0.26)
	end
end

---------------------------------------------------------------- Q, Healing Rain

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
			ringlet(at, between(1.6, 2.6), GONE)
		else
			spray(CFrame.lookAlong(floor + UP * 0.1, UP), 4, 11, 35, 0.4)
		end
	end)
end

function undra.scoop(c: Context)
	-- the long low scoop from behind and up, then it leaves her hand
	cue(c, 14, 22, function()
		sweep(c, 16, 27, 22, 3.2, 0.26)
	end)
end

-- the umbrella hangs over her and turns, rain falls under it
function undra.rainfall(c: Context)
	local r = c.move.range * (1 + c.reach)
	local linger = c.move.linger
	local pool = if linger then linger.radius or r else r
	local land = survey(c, c.floor, math.max(r, pool))
	for _, frame in { 32, 40, 48, 56 } do
		cue(c, 32, frame, function()
			disc(c, frame, 32, 4, 0.22)
		end)
	end
	local high = along(c, 34, 32, HEAD)
	Fx.burstStar(high, 4.4, FOAM, 0.1)
	light(c, high, 11, 0.3)
	spray(CFrame.lookAlong(high, UP), few(c, 14), 30, 60, 0.9)
	Fx.surge(c.floor, { from = 1.5, to = r * 0.95, height = 3, time = GONE, body = MAIN, foam = FOAM })
	-- the field: a thin line on the ground for as long as the rain keeps falling
	tideline(c, land, 2, pool, 1.1, 0.3, if linger then linger.time else 0.6)
	for i = 1, few(c, 26) do
		later(c, i * 0.03, function()
			local a, out = between(0, TAU), r * math.sqrt(between(0.02, 1))
			raindrop(c, land.lie(land.centre + v3(math.cos(a) * out, 0, math.sin(a) * out)), i % 2 == 0)
		end)
	end
	-- what heals: bright beads that rise round her
	local anchor = hidden(CFrame.lookAlong(c.floor + UP * 0.4, UP), v3(5, 5, 0.4))
	local e = emitter(anchor, { size = NumberSequence.new(0.4, 0), life = GONE, speed = 16, spread = 6, glow = 0.7 })
	e:Emit(few(c, 16))
	Debris:AddItem(anchor, 0.4 / c.speed)
end

---------------------------------------------------------------- E, Bubble Shell

-- once round with the canopy skimming the floor
function undra.swirl(c: Context)
	sweep(c, 10, 17, 10, 3, 0.26)
	cue(c, 10, 17, function()
		sweep(c, 17, 24, 17, 3, 0.26)
	end)
end

-- up out of the ball with both arms flung wide: a shell of water swells to the edge of the hit and is gone
function undra.shell(c: Context)
	local r = c.move.range * (1 + c.reach)
	local land = survey(c, c.floor, r)
	sweep(c, 30, 36, 34, 3.6, 0.26, HEAD)
	disc(c, 34, 34, 4.5, 0.24)
	local heart = c.floor + UP * 2.5
	local skin = Fx.neon(Vector3.one * 4, CFrame.new(heart), MAIN, Enum.PartType.Ball)
	skin.Material, skin.Transparency = Enum.Material.ForceField, 0.2
	Fx.fade(skin, GONE, { Size = Vector3.one * r * 1.7 })
	SlashFx.ring(CFrame.lookAlong(c.floor + UP * 0.4, UP), r, look(c))
	SlashFx.ring(CFrame.lookAlong(heart, c.cf.LookVector), r * 0.5, look(c))
	tideline(c, land, 2.5, r, 1.8, GONE)
	light(c, heart, 12, 0.28)
	local arms = few(c, 9)
	for i = 1, arms do
		local a = (i + between(-0.3, 0.3)) * TAU / arms
		local out = v3(math.cos(a), 0, math.sin(a))
		local at = land.lie(land.centre + out * r * 0.35)
		foam(CFrame.lookAlong(at.Position + UP * 0.6, out + UP * 0.08), 2, 2.6, r * 2.6, 8, GONE)
		spray(CFrame.lookAlong(at.Position + UP * 0.4, (out + UP * 0.35).Unit), 3, r * 2, 12, 0.8)
	end
end

---------------------------------------------------------------- R, Undertow

-- the pool that turns round it covers the length of the hit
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
	-- the near end stays in her hand
	follow(c, time, function()
		a.WorldPosition = c.hand("right").Position
	end, function()
		anchor:Destroy()
	end)
end

-- cast over her shoulder: it flies out and lands on its point
function undra.cast(c: Context)
	sweep(c, 11, 19, 18, 3, 0.26)
	local tip = along(c, 19, 18, TIP)
	local at = ground(c, tip)
	splash(c, at, 3.6 * (1 + c.reach), 3.4, c.cf.LookVector * 0.8)
	SlashFx.ring(CFrame.lookAlong(at.Position + UP * 0.3, UP), 4, look(c))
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
	ringlet(land.lie(land.centre), r * 1.6, GONE)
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
			foam(CFrame.lookAlong(at + UP * 0.4, way), 1, 2, 20, 10, GONE)
			spray(CFrame.lookAlong(at + UP * 0.3, way), 3, 26, 12, 0.7)
		end)
	end
end

-- she throws her weight back and the whole pool comes home over the ground with the umbrella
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
	sweep(c, 42, 52, 43, 3.6, GONE, HEAD)
	rope(c, c.hand("right").Position, along(c, 43, 43, HEAD), 0.2)
	SlashFx.speedLines((floor * CFrame.new(0, 1.5, -7)).Position, c.cf.LookVector, look(c))
	for i = 1, few(c, 7) do
		local from = (floor * CFrame.new(between(-6, 6), between(0.4, 2.5), -between(9, front))).Position
		bead(from, (floor * CFrame.new(between(-1.5, 1.5), 1, -3.5)).Position, 0.5, 0.25 + i * 0.005)
	end
	later(c, 0.2, function()
		splash(c, ground(c, (floor * CFrame.new(0, 0, -4)).Position), 4.2, 3.2, -c.cf.LookVector * 0.5)
	end)
end

---------------------------------------------------------------- C, Tidal Wave

-- the sea draws back before it comes: the line of foam closes on her
function undra.ebbing(c: Context)
	tideline(c, survey(c, c.floor, 11), 11, 2.5, 1.4, GONE)
	local params = Fx.groundOnly(c.char)
	for i = 1, few(c, 9) do
		later(c, i * 0.025, function()
			local from = ground(c, (c.cf * CFrame.new(between(-7, 7), 0, -between(6, 16))).Position, params)
			local to = c.hand("right").Position
			bead(from.Position + UP * 0.3, to, 0.5, GONE)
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

-- the bucket heave: dug in behind her and flung up over her head, the first wave leaves with it
function undra.swell(c: Context)
	local front, wide = lane(c)
	sweep(c, 30, 41, 35, 4, GONE)
	disc(c, 37, 35, 4, 0.22)
	local at = along(c, 35, 35, TIP)
	spray(CFrame.lookAlong(at, (c.cf.LookVector + UP).Unit), few(c, 18), 40, 24, 0.9)
	surf(c, base(c) * CFrame.new(0, 0, -5), {
		narrow = 7,
		wide = wide,
		tall = 4.6,
		far = front - 6,
		time = 0.46,
		pieces = 5,
	})
end

-- the shove with the shaft lying across, as wide as the street from the start
function undra.wall(c: Context)
	local front, wide = lane(c)
	local shaft = CFrame.lookAlong(along(c, 66, 66, HEAD / 2), c.cf.LookVector)
	foam(shaft, few(c, 8), 2.2, 26, 14, GONE, v3(7, 0.6, 0.4))
	spray(shaft * CFrame.Angles(rad(14), 0, 0), few(c, 22), 48, 26, 1)
	disc(c, 66, 66, 5, 0.26)
	SlashFx.slash(shaft * CFrame.new(0, 0, 1), { radius = 6, from = -75, to = 75, race = "undra", weight = 1.4 })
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
end

---------------------------------------------------------------- X, Moonlit Deluge

-- two wide rakes, the tide comes in from as far as it will later reach
function undra.tide(c: Context)
	cue(c, 12, 22, function()
		sweep(c, 20, 30, 22, 3.6, 0.26)
	end)
	cue(c, 12, 38, function()
		sweep(c, 36, 45, 38, 3.6, 0.26)
	end)
	local land = survey(c, c.floor, 18)
	for i = 0, 1 do
		later(c, 0.15 + i * 0.3, function()
			tideline(c, land, 18, 3, 2, GONE)
		end)
	end
	local n = few(c, 20)
	for i = 1, n do
		later(c, i * 0.7 / n, function()
			local a, out = i * 2.4, between(9, 16)
			local from = land.point(land.centre.X + math.cos(a) * out, land.centre.Z + math.sin(a) * out)
			local to = land.centre + UP * between(0.4, 1.6)
			bead(from + UP * 0.3, to, between(0.4, 0.75), GONE)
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
		life = GONE,
		speed = 17,
		spread = 7,
		long = 1.8,
	})
	local foot = emitter(core, foamLook(2.3, 9, 75, GONE))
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
		Debris:AddItem(core, 0.35 / c.speed)
	end)
	splash(c, floor, 5, 3.4)
	ringlet(floor, 11, GONE)
end

-- where the hit has its middle: ahead of her
local function middle(c: Context): Vector3
	local shape = c.move.shape
	local ahead = if shape and shape.kind == "sphere" then shape.ahead or 0 else 0
	return (base(c) * CFrame.new(0, 0, -ahead)).Position
end

-- the moon answers over the raised umbrella, and its light comes down as slow drops on everybody on her side
function undra.moon(c: Context)
	local r = c.move.range * (1 + c.reach)
	local land = survey(c, middle(c), r)
	local high = along(c, 88, 85, TIP) + UP * 2.6
	local ball = Fx.neon(Vector3.one * 0.4, CFrame.new(high), FOAM, Enum.PartType.Ball)
	ball.Transparency = 0.25
	local pop = TweenInfo.new(0.2 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
	TweenService:Create(ball, pop, { Size = Vector3.one * 2.8 }):Play()
	-- it dissolves when the wheel begins
	later(c, 0.36, function()
		Fx.fade(ball, 0.25, { Size = Vector3.one * 3.4 })
		spray(CFrame.lookAlong(high, UP), few(c, 14), 16, 180, 0.8)
	end)
	c.cleanup(function()
		Debris:AddItem(ball, 0.7)
	end)
	Fx.burstStar(high, 6, FOAM, 0.1)
	light(c, high, 13, 0.3)
	disc(c, 88, 85, 4.5, GONE)
	tideline(c, land, 3, r, 1.4, GONE)
	for i = 1, few(c, 24) do
		later(c, 0.08 + i * 0.025, function()
			local a, out = i * 2.4, r * math.sqrt(between(0.02, 0.95))
			local at = land.lie(land.centre + v3(math.cos(a) * out, 0, math.sin(a) * out))
			bead(at.Position + UP * between(9, 12), at.Position, 0.34, GONE)
			if i % 4 == 0 then
				later(c, 0.25, function()
					ringlet(at, 2.6, GONE)
				end)
			end
		end)
	end
end

-- the wheels over her head gather the sea into one body, which comes down with the umbrella
function undra.wheel(c: Context)
	-- marks wheel f108, fall f150 and hit2 f156
	for i, from in { 112, 120, 128, 136 } do
		cue(c, 108, from + 2, function()
			sweep(c, from, from + 8, from + 2, 3.4, 0.22)
			if i % 2 == 0 then
				disc(c, from + 2, from + 2, 4, 0.2)
			end
		end)
	end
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
	local torn = emitter(sea, foamLook(2.6, 3, 40, GONE))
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
		Debris:AddItem(sea, GONE / c.speed)
		if belt then
			belt:Destroy()
		end
	end)
	for i = 1, few(c, 14) do
		later(c, i * 0.035, function()
			-- half of it comes off the umbrella, the rest out of the air
			local out = c.cf * CFrame.Angles(0, i * 1.7, 0) * CFrame.new(0, between(2, 8), -between(7, 11))
			bead(if i % 2 == 0 then c.tip() else out.Position, hang, 0.6, GONE)
		end)
	end
end

-- the sea lands where the umbrella strikes and runs out to the edge of the hit
function undra.deluge(c: Context)
	local r = c.move.range * (1 + c.reach)
	local land = survey(c, middle(c), r)
	local centre = land.lie(land.centre)
	sweep(c, 149, 158, 156, 4.4, GONE)
	local tip = along(c, 157, 156, TIP)
	local foot = v3(tip.X, c.floor.Y, tip.Z)
	SlashFx.crack(foot, 9, look(c))
	SlashFx.ring(CFrame.lookAlong(centre.Position + UP * 0.3, UP), r, look(c))
	disc(c, 157, 156, 6, GONE)
	splash(c, centre, 11, 9)
	splash(c, ground(c, foot), 5, 4, c.cf.LookVector * 0.5)
	Fx.burstStar(centre.Position + UP * 2, 12, FOAM, 0.1)
	light(c, centre.Position + UP * 3, 13, 0.3)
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
	tideline(c, land, 4, r, 2.4, GONE)
	-- the water that was thrown up stands for a moment in single jets
	for i = 1, few(c, 4) do
		later(c, 0.05 + (i % 3) * 0.05, function()
			local a, far = i * 2.4, r * between(0.35, 0.65)
			local at = land.lie(land.centre + v3(math.cos(a) * far, 0, math.sin(a) * far))
			splash(c, at, between(2.4, 3.6), between(3.5, 5.5))
		end)
	end
end

return undra
