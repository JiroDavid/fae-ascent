--!strict
-- the effects of the felyn kit. Data/Kits/felyn.luau names them (fx = "rake") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: claws, not a blade. Every cut is a set of thin torn lines side by side that lie where the paw really goes:
-- white hot for three frames, then gold, then wiped off. What stays is torn earth and dust. The spirit beasts are
-- see-through and gone at once.
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Body6 = require(Client:WaitForChild("Body6"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

-- darker than they look: neon in daylight comes out about twice as bright, and a real gold turns lemon yellow
local GOLD = Color3.fromRGB(220, 118, 44)
local AMBER = Color3.fromRGB(182, 86, 14)
local CREAM = Color3.fromRGB(212, 168, 116)
local HOT = Color3.fromRGB(255, 238, 200)
local EARTH = Color3.fromRGB(58, 42, 30)
local DUST = Color3.fromRGB(150, 128, 96)
local UP = Vector3.yAxis
local rad = math.rad

local felyn = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

local function pace(): number
	-- never set in the main game
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

-- like task.delay, but in step with the lab's slow motion
local function after(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- fewer loose pieces for somebody else's move
local function some(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.55)
end

-- the caster's facing, standing on the ground
local function ground(c: Context): CFrame
	return CFrame.new(c.floor) * c.cf.Rotation
end

-- the same place, set down on whatever ground is there: stairs and slopes, not only the caster's own floor
local function settle(c: Context, at: Vector3): Vector3
	local hit = workspace:Raycast(Vector3.new(at.X, c.floor.Y + 5, at.Z), UP * -14, Fx.groundOnly(c.char))
	return if hit then hit.Position else Vector3.new(at.X, c.floor.Y, at.Z)
end

-- runs every frame with the seconds since it began, in step with the lab's slow motion, and always stops: when the time
-- is over or when the function it gives back is called
local function drive(c: Context, time: number, step: (t: number) -> (), done: () -> ()): () -> ()
	local start = os.clock()
	local link: RBXScriptConnection
	local function stop()
		if link.Connected then
			link:Disconnect()
			done()
		end
	end
	link = RunService.PreRender:Connect(function()
		local t = (os.clock() - start) * c.speed
		if t >= time then
			stop()
			return
		end
		step(t)
	end)
	return stop
end

local function hidden(at: CFrame): Part
	local p = Fx.neon(Vector3.one * 0.1, at, GOLD)
	p.Transparency = 1
	return p
end

---------------------------------------------------------------- torn lines

type Tear = {
	-- of the middle line at its widest, the others are a little thinner
	width: number,
	time: number,
	-- part of time: until it is drawn, and how long it stands before it is wiped off
	draw: number?,
	hold: number?,
	-- the share of it that is there in the first picture
	from: number?,
	lines: number?,
	gap: number?,
	-- lies on the ground, dark
	flat: boolean?,
	-- flies this far within so many seconds
	travel: Vector3?,
	run: number?,
	-- without the soft shadow under it, for somebody else's
	plain: boolean?,
}
-- width, transparency, glow
local AIR = { { 2.6, 0.58, 0.35 }, { 1, 0, 0.75 } }
local SOIL = { { 1.7, 0.12, 0 }, { 0.5, 0.15, 0.6 } }
local PIECES = 8
-- the brush fades out at both sides, so a line is laid on wider than it looks
local SOFT = 1.35

-- a point and what it faces, at a share of the length of a drawn way
local function along(points: { Vector3 }, faces: { Vector3 }, far: { number }, share: number): (Vector3, Vector3)
	local want = share * far[#far]
	for k = 2, #points do
		if want <= far[k] or k == #points then
			local x = math.clamp((want - far[k - 1]) / math.max(far[k] - far[k - 1], 1e-4), 0, 1)
			return points[k - 1]:Lerp(points[k], x), faces[k - 1]:Lerp(faces[k], x)
		end
	end
	return points[1], faces[1]
end

local function lengths(points: { Vector3 }): { number }
	local far = { 0 }
	for k = 2, #points do
		far[k] = far[k - 1] + (points[k] - points[k - 1]).Magnitude
	end
	return far
end

-- soft lines side by side along points. faces: where the claw points there, the lines lie across that
local function tear(points: { Vector3 }, faces: { Vector3 }, m: Tear)
	local far = lengths(points)
	if far[#far] < 0.1 then
		return
	end
	local count = if m.flat then PIECES // 2 else PIECES
	local lines, gap = m.lines or 3, m.gap or 0.6
	local origin = points[1]
	local anchor = hidden(CFrame.new(origin))
	anchor.Name = "Claws"
	local looks = if m.flat then SOIL else AIR
	type Piece = { beam: Beam, at: number, late: number, wide0: number, wide1: number, layer: number, tint: Color3 }
	local pieces: { Piece } = {}
	for i = 1, lines do
		local off = i - (lines + 1) / 2
		local aside = math.abs(off)
		local main = i == (lines + 1) // 2
		-- no claw begins or ends where the one next to it does
		local first = if main then 0 else between(0.03, 0.12)
		local last = if main then 1 else between(0.84, 0.96)
		local joints: { Attachment }, wide: { number } = {}, {}
		local spots: { Vector3 }, across: { Vector3 } = {}, {}
		for k = 0, count do
			local u = first + (last - first) * k / count
			local p, face = along(points, faces, far, u)
			local a, b =
				along(points, faces, far, math.max(u - 0.04, 0)), along(points, faces, far, math.min(u + 0.04, 1))
			local side = (b - a):Cross(face)
			if side.Magnitude < 1e-3 then
				side = across[k] or Vector3.xAxis
			end
			side = side.Unit
			if across[k] and side:Dot(across[k]) < 0 then
				side = -side
			end
			across[k + 1] = side
			-- the paw opens in the middle of the stroke
			spots[k + 1] = p + side * off * gap * (0.7 + 0.3 * math.sin(math.pi * u))
			wide[k + 1] = m.width * SOFT * (1 - 0.14 * aside) * math.sin(math.pi * math.min((k / count) ^ 1.3, 1))
		end
		for k = 1, count + 1 do
			local way = (spots[math.min(k + 1, count + 1)] - spots[math.max(k - 1, 1)]).Unit
			local y = across[k] - way * across[k]:Dot(way)
			local at = Instance.new("Attachment")
			at.CFrame = CFrame.fromMatrix(spots[k] - origin, way, if y.Magnitude > 1e-3 then y.Unit else across[k])
			at.Parent = anchor
			joints[k] = at
		end
		for layer, look in looks do
			if layer == 1 and m.plain and not m.flat then
				continue
			end
			for k = 1, count do
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = joints[k], joints[k + 1]
				beam.FaceCamera, beam.Segments = not m.flat, 4
				local curve = (spots[k + 1] - spots[k]).Magnitude / 3
				beam.CurveSize0, beam.CurveSize1 = curve, curve
				beam.LightEmission, beam.LightInfluence = look[3], if look[3] == 0 then 1 else 0
				beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
				beam.ZOffset = layer * 0.15
				beam.Transparency = NumberSequence.new(1)
				beam.Parent = anchor
				table.insert(pieces, {
					beam = beam,
					at = (k - 0.5) / count,
					late = aside * 0.14,
					wide0 = wide[k] * look[1],
					wide1 = wide[k + 1] * look[1],
					layer = layer,
					tint = if layer == 1 then (if m.flat then EARTH else AMBER) elseif main then CREAM else GOLD,
				})
			end
		end
	end
	local speed = pace()
	local draw, hold = m.draw or 0.03, m.hold or 0.07
	local rest = math.max(m.time - draw - hold, 0.05)
	local from = m.from or 0.55
	local passed = 0
	local function place()
		local head = from + (1.3 - from) * math.min(passed / draw, 1)
		local fade = math.clamp((passed - draw - hold) / rest, 0, 1)
		local hot = 1 - math.clamp((passed - 0.035) / 0.05, 0, 1)
		if m.travel then
			anchor.CFrame = CFrame.new(origin + m.travel * math.min(passed / (m.run or m.time), 1))
		end
		for _, piece in pieces do
			local lit = piece.layer == 2
			-- in the ground only the first moment glows, the torn earth stays
			local gone = if m.flat and lit then math.clamp((passed - draw) / 0.16, 0, 1) else fade
			local tail = if m.flat then 0 else 0.9 * gone ^ 1.4
			local shown = if piece.at <= head - piece.late then 1 else 0
			if tail > 0 then
				shown *= math.clamp((piece.at - tail) / 0.25 + 0.5, 0, 1)
			end
			local clear = looks[piece.layer][2]
			local see = 1 - (1 - clear) * (1 - gone ^ 1.6) * shown
			local thin = if m.flat then 1 else 1 - 0.65 * gone
			local beam = piece.beam
			beam.Enabled = see < 0.99
			beam.Transparency = NumberSequence.new(see)
			beam.Width0, beam.Width1 = piece.wide0 * thin, piece.wide1 * thin
			beam.Color = ColorSequence.new(if lit then piece.tint:Lerp(HOT, hot) else piece.tint)
		end
	end
	place()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * speed
		if passed >= m.time or not anchor.Parent then
			link:Disconnect()
			anchor:Destroy()
			return
		end
		place()
	end)
end

type Rake = {
	lines: number?,
	gap: number?,
	width: number?,
	hold: number?,
	-- studs past the tips of the claws
	out: number?,
	-- studs to the side, seen from him: a blow straight ahead is hidden behind his own back
	aside: number?,
	-- how much wider than the real circle, for a turn round his own length
	round: number?,
}
local LONG = 2.3
local LOOKS = 14

-- the way one paw really goes round this hit, read from the clip: from so many frames before it to so many after.
-- Gives back where it ends and which way it is going there
local function claws(c: Context, side: string, before: number, on: number, how: Rake?): CFrame
	local o: Rake = how or {}
	local again = c.move.again
	local hit = if c.index > 1 and again then again[c.index - 1] else c.move.hit
	local name = `felyn_{c.move.clip}`
	local arm, held = if side == "left" then "LA" else "RA", if side == "left" then "LW" else "RW"
	local chest = c.cf.Position
	local points: { Vector3 }, faces: { Vector3 } = {}, {}
	local reached = 1
	if not Body6.has(name) then
		return CFrame.lookAlong(c.tip(side), c.cf.LookVector)
	end
	for k = 0, LOOKS do
		local frame = -before + (before + on) * k / LOOKS
		local pose = Body6.sample(name, hit + frame / 60)
		local paw = pose.cf.Torso * pose.cf[arm] * pose.cf[held]
		local at = paw * Vector3.new(0, 0, -LONG - (o.out or 0.5))
		if o.round then
			at = Vector3.new(at.X * o.round, (at.Y + 0.2) * o.round - 0.2, at.Z)
		end
		at += Vector3.new(o.aside or 0, 0, 0)
		local place = chest + c.cf:VectorToWorldSpace(at) * (1 + c.reach)
		points[k + 1] = Vector3.new(place.X, math.max(place.Y, c.floor.Y + 0.2), place.Z)
		faces[k + 1] = c.cf:VectorToWorldSpace(paw.LookVector)
		if frame <= 0 then
			reached = k + 1
		end
	end
	local far = lengths(points)
	local hold = o.hold or 0.07
	tear(points, faces, {
		width = o.width or 0.42,
		time = 0.2 + hold,
		hold = hold,
		draw = math.max(on / 60, 0.02),
		from = if before > 0 then far[reached] / math.max(far[#far], 0.1) else 0,
		lines = o.lines,
		gap = o.gap,
		plain = not c.mine,
	})
	local last = points[#points]
	local way = last - points[#points - 3]
	return CFrame.lookAlong(last, if way.Magnitude > 0.05 then way else c.cf.LookVector)
end

-- the same torn lines standing in the air, X of cf is across them and they run down; bow bends them out to its side
local function scar(cf: CFrame, long: number, m: Tear, bow: number?)
	local points: { Vector3 }, faces: { Vector3 } = {}, {}
	for k = 0, 6 do
		local u = k / 6
		points[k + 1] = cf * Vector3.new((bow or 0.1 * long) * 4 * u * (1 - u), (0.5 - u) * long, 0)
		faces[k + 1] = cf.LookVector
	end
	tear(points, faces, m)
end

-- and torn into the ground: from a point along the way the claws went, over steps and slopes
local function furrows(c: Context, from: CFrame, long: number, gap: number, stay: number, width: number?)
	local points: { Vector3 }, faces: { Vector3 } = {}, {}
	for k = 0, 3 do
		points[k + 1] = settle(c, from * Vector3.new(0, 0, -long * k / 3)) + UP * 0.09
		faces[k + 1] = UP
	end
	tear(points, faces, {
		width = width or 0.42,
		time = stay + 0.5,
		hold = stay,
		draw = 0.05,
		from = 0.3,
		gap = gap,
		flat = true,
	})
end

---------------------------------------------------------------- what flies off and what stays

-- thin gold grains along -Z of cf: they fly fast, fall and go out
local function grains(at: CFrame, count: number, speed: number, spread: number, size: number)
	local anchor = hidden(at)
	local e = Instance.new("ParticleEmitter")
	e.Texture = Fx.TEX.spark
	e.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, HOT),
		ColorSequenceKeypoint.new(0.3, GOLD),
		ColorSequenceKeypoint.new(1, AMBER),
	})
	e.Size = NumberSequence.new(0.5 * size, 0.04)
	e.LightEmission, e.LightInfluence = 0.7, 0
	e.Lifetime, e.Speed = NumberRange.new(0.18, 0.45), NumberRange.new(speed * 0.35, speed)
	e.SpreadAngle, e.EmissionDirection = Vector2.new(spread, spread), Enum.NormalId.Front
	e.Acceleration, e.Drag, e.Rate = UP * -48, 1.5, 0
	e.Orientation, e.Squash = Enum.ParticleOrientation.VelocityParallel, NumberSequence.new(1.9)
	e.TimeScale = pace()
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, 0.5 / pace())
end

local function chips(c: Context, at: CFrame, count: number, speed: number, spread: number, size: number?)
	grains(at, some(c, count), speed, spread, size or 1)
end

local function dust(c: Context, at: Vector3, size: number, count: number)
	Fx.dust(settle(c, at), size, DUST, 0.7, some(c, count))
end

-- lumps of earth thrown up out of the torn ground, uneven, tumbling, and down again
local function clods(c: Context, at: Vector3, count: number, out: number, high: number, size: number)
	type Clod = { p: BasePart, way: Vector3, high: number, spin: Vector3, turn: number }
	local lumps: { Clod } = {}
	local from = settle(c, at)
	local n = some(c, count)
	for i = 1, n do
		local a = (i + between(-0.4, 0.4)) * 6.28 / n
		local s = size * between(0.4, 1)
		local shape = Vector3.new(s, s * between(0.6, 0.9), s * between(0.8, 1.3))
		local p = Fx.mesh("fx_boulder", CFrame.new(from), shape, EARTH, Enum.Material.Slate)
		if p then
			table.insert(lumps, {
				p = p,
				way = Vector3.new(math.cos(a), 0, math.sin(a)) * out * between(0.5, 1),
				high = high * between(0.5, 1),
				spin = Vector3.new(between(-1, 1), between(-1, 1), 0.3).Unit,
				turn = between(5, 11),
			})
		end
	end
	if #lumps == 0 then
		return
	end
	local time = 0.55
	drive(c, time, function(t)
		local u = t / time
		for _, lump in lumps do
			local place = from + lump.way * (0.15 + u) + UP * (4 * lump.high * u * (1 - u))
			lump.p:PivotTo(CFrame.new(place) * CFrame.fromAxisAngle(lump.spin, t * lump.turn))
			lump.p.Transparency = math.max(0, (u - 0.8) * 5)
		end
	end, function()
		for _, lump in lumps do
			lump.p:Destroy()
		end
	end)
end

-- the blink of a blow that bites, two or three frames
local function bitten(c: Context, at: Vector3, size: number)
	Fx.burstStar(at, size, HOT, 0.09)
	if not c.mine or size < 4 then
		return
	end
	local anchor = hidden(CFrame.new(at))
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = GOLD, 11, 1.8
	light.Parent = anchor
	TweenService:Create(light, TweenInfo.new(0.2 / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, 0.2 / c.speed)
end

-- the ground that was hit, as wide as the blow: worn earth and dust that rolls to its edge
local function worn(c: Context, at: Vector3, radius: number)
	local floor = settle(c, at)
	-- the picture is drawn about 1.4 times as wide as it is asked for
	Fx.scorch(floor, radius * 1.4, EARTH, 0.9)
	Fx.dust(floor, radius, DUST, 0.75, some(c, 12))
end

-- the wolf, facing -Z with its paws on the ground: each piece runs from one point to another. width, depth in studs;
-- leg says which way it swings in a gallop
type Limb = { mesh: string, from: Vector3, to: Vector3, wide: number, deep: number, leg: number? }
local V = Vector3.new
local WOLF: { Limb } = {
	{ mesh = "fx_boulder", from = V(0, 2.5, 0.5), to = V(0, 2.55, -2.1), wide = 1.45, deep = 1.75 },
	{ mesh = "fx_boulder", from = V(0, 2.35, 2.1), to = V(0, 2.5, -0.3), wide = 1.1, deep = 1.2 },
	{ mesh = "fx_shard", from = V(0, 2.3, -0.9), to = V(0, 3.9, -2.9), wide = 1.1, deep = 1.4 },
	{ mesh = "fx_boulder", from = V(0, 3.3, -2), to = V(0, 3.25, -3.15), wide = 0.95, deep = 0.85 },
	{ mesh = "fx_shard", from = V(0, 3.2, -2.5), to = V(0, 2.85, -4.2), wide = 0.6, deep = 0.6 },
	{ mesh = "fx_thorn", from = V(-0.32, 3.55, -2.35), to = V(-0.45, 4.4, -2.1), wide = 0.4, deep = 0.3 },
	{ mesh = "fx_thorn", from = V(0.32, 3.55, -2.35), to = V(0.45, 4.4, -2.1), wide = 0.4, deep = 0.3 },
	{ mesh = "fx_shard", from = V(0, 2.5, 1.7), to = V(0, 3.1, 4.3), wide = 0.7, deep = 0.7 },
	{ mesh = "fx_shard", from = V(-0.45, 2.5, -1.4), to = V(-0.5, 0, -1.6), wide = 0.55, deep = 0.75, leg = 1 },
	{ mesh = "fx_shard", from = V(0.45, 2.5, -1.4), to = V(0.5, 0, -1.6), wide = 0.55, deep = 0.75, leg = 0.75 },
	{ mesh = "fx_shard", from = V(-0.45, 2.5, 1.4), to = V(-0.5, 0, 1.8), wide = 0.6, deep = 0.95, leg = -1 },
	{ mesh = "fx_shard", from = V(0.45, 2.5, 1.4), to = V(0.5, 0, 1.8), wide = 0.6, deep = 0.95, leg = -0.75 },
}
-- how tall, wide and deep the meshes are at scale 1; the boulder's origin is its middle, the others stand on theirs
local TALL: { [string]: number } = { fx_boulder = 1.56, fx_shard = 1.4, fx_thorn = 1.35 }
local WIDE: { [string]: number } = { fx_boulder = 1.64, fx_shard = 0.38, fx_thorn = 0.62 }

-- a spirit beast that follows a path for a moment: at(x) is where it stands, x from 0 to 1. It bounds, stretches out
-- in the air and gathers on the ground, and it is gone when the path is
local function beast(c: Context, at: (x: number) -> CFrame, size: number, time: number, bounds: number)
	local parts: { { limb: Limb, p: BasePart } } = {}
	for i, limb in WOLF do
		local p = Fx.mesh(limb.mesh, at(0), 0.1, if i % 3 == 0 then GOLD else AMBER)
		if p then
			p.Transparency = 1
			table.insert(parts, { limb = limb, p = p })
		end
	end
	-- three soft streaks torn off its back and flanks: the run is what is seen, the body only fills it
	local spine = Fx.neon(Vector3.one * 0.1, at(0), GOLD)
	spine.Transparency = 1
	for i = -1, 1 do
		local one, two = Instance.new("Attachment"), Instance.new("Attachment")
		one.Position = Vector3.new(i * 0.6, (if i == 0 then 3.3 else 2.4), 0.4) * size
		two.Position = one.Position + Vector3.new(0, 0.7 * size, 0)
		local streak = Instance.new("Trail")
		streak.Attachment0, streak.Attachment1 = one, two
		streak.FaceCamera, streak.Texture, streak.TextureMode = true, Fx.TEX.brush, Enum.TextureMode.Stretch
		streak.Color = ColorSequence.new(if i == 0 then CREAM else GOLD, AMBER)
		streak.Transparency = NumberSequence.new(0.35, 1)
		streak.WidthScale = NumberSequence.new(1, 0.1)
		streak.Lifetime, streak.LightEmission, streak.LightInfluence = 0.16 / c.speed, 0.6, 0
		one.Parent, two.Parent, streak.Parent = spine, spine, spine
	end
	local eyes: { BasePart } = {}
	for _ = 1, 2 do
		table.insert(eyes, Fx.neon(Vector3.new(0.13, 0.13, 0.4) * size, at(0), CREAM))
	end
	drive(c, time, function(t)
		local x = t / time
		local beat = x * bounds * math.pi
		local up = math.abs(math.sin(beat))
		local place = at(x) * CFrame.new(0, up * 1.5 * size, 0) * CFrame.Angles(math.sin(2 * beat) * 0.3, 0, 0)
		-- comes in fast, goes out slowly
		local seen = math.min(1, x / 0.12) * math.min(1, (1 - x) / 0.35)
		-- in the air the legs reach out to both ends, on the ground they cross under the belly
		local swing = if bounds > 0 then 0.95 * up - 0.35 else 0
		spine.CFrame = place
		for _, item in parts do
			local limb = item.limb
			local way = limb.to - limb.from
			if limb.leg then
				way = CFrame.Angles(swing * limb.leg, 0, 0) * way
			end
			local tall = way.Magnitude
			local origin = limb.from + (if limb.mesh == "fx_boulder" then way / 2 else Vector3.zero)
			local y = way.Unit
			local z = (V(0, 0.02, 1) - y * y:Dot(V(0, 0.02, 1)))
			z = if z.Magnitude > 0.05 then z.Unit else Vector3.yAxis
			local turned = CFrame.fromMatrix(origin * size, y:Cross(z), y, z)
			local scale = V(limb.wide / WIDE[limb.mesh], tall / TALL[limb.mesh], limb.deep / WIDE[limb.mesh]) * size
			item.p.CFrame, item.p.Size = Fx.fit(limb.mesh, place * turned, scale)
			item.p.Transparency = 1 - 0.5 * seen
		end
		for i, eye in eyes do
			eye.CFrame = place * CFrame.new((if i == 1 then -0.36 else 0.36) * size, 3.4 * size, -2.95 * size)
			eye.Transparency = 1 - seen
		end
	end, function()
		-- what is left of it blows on the way it ran
		local last = at(1)
		chips(c, last * CFrame.new(0, 1.8 * size, 0) * CFrame.Angles(0.2, 0, 0), 7, 26, 24)
		Debris:AddItem(spine, 0.2 / c.speed)
		for _, item in parts do
			item.p:Destroy()
		end
		for _, eye in eyes do
			eye:Destroy()
		end
	end)
end

-- what claws leave on a body: three short torn lines across it, no star
function felyn.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	local look = if flat.Magnitude > 0.1 then CFrame.lookAlong(at, flat) else CFrame.new(at)
	local size = if heavy then 1.45 else 1
	local roll = between(28, 58) * (if math.random() < 0.5 then 1 else -1)
	local near = look * CFrame.new(0, between(0.1, 0.7), 1.1) * CFrame.Angles(0, 0, rad(roll))
	scar(near, 4.4 * size, { width = 0.36 * size, gap = 0.62 * size, time = 0.24, hold = 0.06, draw = 0.02 })
	-- the way the claws ran, and a little out of the back
	grains(near * CFrame.Angles(rad(-65), 0, 0), if heavy then 12 else 7, 30 * size, 22, size)
end

---------------------------------------------------------------- the combo

-- high right to low left, the claws end in the dirt
function felyn.rake(c: Context)
	local last = claws(c, "right", 2.5, 4, { out = 0.9 })
	bitten(c, c.tip("right"), 2.4)
	after(c, 0.04, function()
		chips(c, last, 8, 34, 22)
		dust(c, last.Position, 2.6, 4)
	end)
end

-- out of the ground, straight up the left side
function felyn.rip(c: Context)
	local last = claws(c, "left", 3, 4, { aside = -1.3, gap = 0.75, width = 0.46 })
	bitten(c, c.tip("left"), 2.4)
	chips(c, last, 8, 34, 20)
	local from = c.cf * CFrame.new(-1.8, 0, -1.2)
	furrows(c, from, 3, 0.4, 0.2, 0.3)
	dust(c, from * Vector3.new(0, 0, -1.5), 2.8, 4)
end

-- half a turn of the drill for each hit: both paws, two claws each, as wide as the lane it hits
function felyn.screw(c: Context)
	local first = c.index == 1
	for _, side in { "right", "left" } do
		local last = claws(c, side, 3, 3.5, { lines = 2, gap = 0.55, round = 1.35, width = 0.4 })
		chips(c, last, 4, 28, 24)
	end
	if not first then
		bitten(c, c.cf * Vector3.new(0, 0, -8), 3)
	end
end

-- dust where the paws touch the ground, or where he left it when they are in the air
function felyn.paws(c: Context)
	local low = false
	for _, side in { "right", "left" } do
		local tip = c.tip(side)
		if tip.Y < c.floor.Y + 2 then
			low = true
			dust(c, tip, 2.6, 4)
		end
	end
	if not low then
		dust(c, c.floor, 4, 7)
		clods(c, c.floor, 4, 2.5, 2, 0.4)
	end
end

function felyn.scratch(c: Context)
	if c.index == 1 then
		chips(c, claws(c, "right", 2.5, 2.5, { gap = 0.5, hold = 0.05, out = 0.9 }), 4, 30, 20)
	elseif c.index == 2 then
		chips(c, claws(c, "left", 2.5, 2.5, { gap = 0.5, hold = 0.05, out = 0.9 }), 4, 30, 20)
	else
		local last = claws(c, "right", 3, 3.5, { gap = 0.75, width = 0.5, out = 0.8 })
		bitten(c, c.tip("right"), 3)
		chips(c, last, 9, 38, 20)
	end
end

-- both paws at once, side by side, straight down
function felyn.maul(c: Context)
	for _, side in { "right", "left" } do
		local out = if side == "right" then 1 else -1
		claws(c, side, 2.5, 1.5, { aside = out * 1.1, gap = 0.7, width = 0.52, hold = 0.1, out = 0.7 })
		bitten(c, c.tip(side), 3)
	end
end

function felyn.furrow(c: Context)
	local far = c.move.range * (1 + c.reach)
	for _, side in { "right", "left" } do
		local out = if side == "right" then 1 else -1
		local tip = c.tip(side)
		-- from where the claws went in, out to the edge of the hit
		local from = CFrame.new(tip) * c.cf.Rotation * CFrame.Angles(0, rad(-9 * out), 0) * CFrame.new(0, 0, 1.4)
		local long = math.max(far + c.cf:PointToObjectSpace(from.Position).Z, 3)
		furrows(c, from, long, 0.62, 0.45, 0.55)
		chips(c, from * CFrame.Angles(rad(50), 0, 0), 8, 36, 24)
		dust(c, tip, 4.2, 6)
		clods(c, tip, 4, 3, 2.6, 0.55)
	end
end

---------------------------------------------------------------- Q: pounce

-- where his toes are when he crouches: far behind him
local TOES = { Vector3.new(0.9, 0, 2.2), Vector3.new(-0.9, 0, 1.7) }

-- he digs his toes in
function felyn.stalk(c: Context)
	for i = 1, 3 do
		after(c, i * 0.05, function()
			dust(c, c.cf * TOES[i % 2 + 1], 1.7, 2)
		end)
	end
end

function felyn.leap(c: Context)
	for _, toe in TOES do
		-- pushed backwards out of the ground
		furrows(c, c.cf * CFrame.new(toe) * CFrame.Angles(0, math.pi, 0), 2.2, 0.3, 0.3, 0.3)
		dust(c, c.cf * toe, 3.4, 4)
	end
	clods(c, c.cf * Vector3.new(0, 0, 2.4), 5, 2.4, 2, 0.4)
	-- three thin lines after him, no longer than the camera is away
	after(c, 0.13, function()
		local now = c.root.CFrame
		local back = (c.cf.Position - now.Position)
		local long = math.min(back.Magnitude, 5)
		if long < 1 then
			return
		end
		local points, faces = {}, {}
		for k = 0, 2 do
			points[k + 1] = now.Position + UP * 0.9 + back.Unit * long * (1 - k / 2)
			faces[k + 1] = UP
		end
		tear(points, faces, { width = 0.26, gap = 0.95, time = 0.24, hold = 0.03, from = 1, plain = true })
	end)
end

function felyn.pounce(c: Context)
	for _, side in { "right", "left" } do
		local out = if side == "right" then 1 else -1
		claws(c, side, 2.5, 2, { aside = out * 0.9, gap = 0.7, width = 0.52, hold = 0.09, out = 0.7 })
	end
	bitten(c, c.tip("right"):Lerp(c.tip("left"), 0.5), 5)
	-- everything round him is hit
	worn(c, c.floor, c.move.range * (1 + c.reach))
	-- the head of the beast goes through ahead of him, one bound long
	local from = ground(c) * CFrame.new(0, 0, -5.5)
	beast(c, function(x)
		return from * CFrame.new(0, 0, -7 * x)
	end, 0.75, 0.32, 1)
end

-- the claws are in the ground and he slides on behind them
function felyn.skid(c: Context)
	for _, side in { "right", "left" } do
		local tip = c.tip(side)
		furrows(c, CFrame.new(tip) * c.cf.Rotation * CFrame.new(0, 0, 1), 4.2, 0.5, 0.5, 0.5)
		dust(c, tip, 4, 5)
		clods(c, tip, 4, 2.8, 2.4, 0.5)
	end
end

---------------------------------------------------------------- E: open wounds

-- hooked in from both sides
function felyn.sink(c: Context)
	for _, side in { "right", "left" } do
		claws(c, side, 2.2, 0.4, { gap = 0.5, width = 0.4, out = 0.2 })
		local tip = c.tip(side)
		bitten(c, tip, 2.6)
		chips(c, CFrame.new(tip) * c.cf.Rotation * CFrame.Angles(rad(30), math.pi, 0), 6, 26, 40)
	end
end

-- it holds: threads stretch between the claws and where they went in, until everything opens
function felyn.strain(c: Context)
	local anchor = hidden(CFrame.new(c.cf.Position))
	local origin = c.cf.Position
	type Thread = { from: Attachment, to: Attachment, beam: Beam, side: string, off: Vector3, beat: number }
	local threads: { Thread } = {}
	for _, side in { "right", "left" } do
		for i = -1, 1 do
			local from, to, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
			-- the claws stand over each other in this grip
			local off = UP * i * 0.42
			from.Position = c.tip(side) + c.cf.LookVector * 0.5 + off * 1.5 - origin
			beam.Attachment0, beam.Attachment1 = from, to
			beam.FaceCamera, beam.Segments = true, 8
			beam.LightEmission, beam.LightInfluence = 0.7, 0
			beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
			beam.Color = ColorSequence.new(if i == 0 then CREAM else GOLD, AMBER)
			beam.Transparency = NumberSequence.new(0.15)
			from.Parent, to.Parent, beam.Parent = anchor, anchor, anchor
			table.insert(threads, {
				from = from,
				to = to,
				beam = beam,
				side = side,
				off = off,
				beat = between(0, 6),
			})
		end
	end
	local stop = drive(c, 0.227, function(t)
		for _, thread in threads do
			thread.to.Position = c.tip(thread.side) + thread.off - origin
			-- the longer it gets the thinner it is, and it trembles
			local long = (thread.to.Position - thread.from.Position).Magnitude
			local wide = 0.34 / (1 + 0.35 * long)
			thread.beam.Width0, thread.beam.Width1 = wide * 1.6, wide
			local shiver = math.sin(t * 90 + thread.beat) * 0.25
			thread.beam.CurveSize0, thread.beam.CurveSize1 = shiver, -shiver
		end
	end, function()
		anchor:Destroy()
	end)
	c.cleanup(stop)
	for i = 1, 3 do
		after(c, i * 0.06, function()
			local tip = c.tip(if i % 2 == 0 then "left" else "right")
			chips(c, CFrame.new(tip) * c.cf.Rotation * CFrame.Angles(rad(35), 0, 0), 3, 14, 50, 0.8)
		end)
	end
end

-- everything opens from the middle to both sides
function felyn.tear(c: Context)
	local size = 1 + c.reach
	for _, side in { "right", "left" } do
		local out = if side == "right" then 1 else -1
		local last = claws(c, side, 3, 1.4, { gap = 0.7, width = 0.55, hold = 0.09, out = 0.7 })
		chips(c, last, 8, 40, 22)
		-- the wound itself, ahead of him, wide enough to be seen on both sides of his back
		local from, to = Vector3.new(0.3 * out, 0.3, -6.6) * size, Vector3.new(5 * out, 1.3, -5.6) * size
		local points, faces = {}, {}
		for k = 0, 4 do
			local u = k / 4
			points[k + 1] = c.cf * (from:Lerp(to, u) + UP * 0.5 * math.sin(math.pi * u))
			faces[k + 1] = c.cf.LookVector
		end
		tear(points, faces, { width = 0.6, gap = 0.85, time = 0.32, hold = 0.09, from = 0.45, plain = not c.mine })
	end
	bitten(c, c.cf * Vector3.new(0, 0.3, -6.4), 5)
	dust(c, c.cf * Vector3.new(0, 0, -4), 5, 7)
end

---------------------------------------------------------------- R: hunter's mark

-- a thin line from the pointing claw to where it will go
function felyn.aim(c: Context)
	local shape = c.move.shape
	local far = (if shape and shape.kind == "line" then shape.front else c.move.range) * (1 + c.reach)
	local origin = c.cf.Position
	local anchor = hidden(CFrame.new(origin))
	local from, to, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	beam.Attachment0, beam.Attachment1, beam.FaceCamera = from, to, true
	beam.LightEmission, beam.LightInfluence = 0.6, 0
	beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
	beam.Color, beam.Width0, beam.Width1 = ColorSequence.new(CREAM, GOLD), 0.16, 0.1
	from.Parent, to.Parent, beam.Parent = anchor, anchor, anchor
	local stop = drive(c, 0.31, function(t)
		local tip = c.tip("left")
		local out = 1 - (1 - math.min(t / 0.2, 1)) ^ 4
		-- level, whatever the hand does
		local long = math.max(far + c.cf:PointToObjectSpace(tip).Z, 1) * out
		from.Position, to.Position = tip - origin, tip + c.cf.LookVector * long - origin
		local gone = math.clamp((t - 0.23) / 0.08, 0, 1)
		beam.Transparency = NumberSequence.new(0.3 + 0.7 * gone, 0.55 + 0.45 * gone)
	end, function()
		anchor:Destroy()
	end)
	c.cleanup(stop)
end

-- an eye that opens over the pointing claw: two lids and a slit
function felyn.eyes(c: Context)
	local at = c.cf * CFrame.new(0, 2.8, -5)
	for _, lid in { 1, -1 } do
		local points, faces = {}, {}
		for k = 0, 8 do
			local x = -1 + k / 4
			-- the outer corners are drawn up a little, or it would be the eye of a man
			points[k + 1] = at * Vector3.new(1.7 * x, lid * 0.48 * (1 - x * x) + 0.22 * math.abs(x), 0)
			faces[k + 1] = at.LookVector
		end
		tear(points, faces, { width = 0.24, lines = 1, time = 0.32, hold = 0.12, draw = 0.06, from = 0.3 })
	end
	scar(at, 1.15, { width = 0.4, lines = 1, time = 0.32, hold = 0.12, draw = 0.06 }, 0)
end

-- three claws of light run down the line, tearing the ground under them
function felyn.loose(c: Context)
	local shape = c.move.shape
	local line = if shape and shape.kind == "line" then shape else nil
	local far = (if line then line.front else c.move.range) * (1 + c.reach)
	local half = (if line then line.halfWidth else 4) * (1 + c.reach)
	local time = 0.2
	claws(c, "right", 1.8, 0.5, { gap = 0.6, width = 0.5, hold = 0.09 })
	local tip = c.tip("right")
	bitten(c, tip, 4)
	local start = c.cf:PointToObjectSpace(tip)
	for i = -1, 1 do
		local long = if i == 0 then 7 else 5
		-- they draw apart until they are as far from each other as the lane is wide
		local from = c.cf * Vector3.new(start.X + i * 0.8, start.Y + 0.9 - i * 0.35, start.Z + 2)
		local goal = c.cf * Vector3.new(i * half * 0.75, 0, long - far)
		local way = (goal - from).Unit
		tear({ from, from + way * long / 2, from + way * long }, { UP, UP, UP }, {
			width = if i == 0 then 0.95 else 0.7,
			lines = 1,
			time = time + 0.14,
			hold = time - 0.03,
			from = 1,
			travel = goal - from,
			run = time,
			plain = not c.mine,
		})
	end
	local steps = if c.mine then 5 else 3
	for i = 1, steps do
		after(c, time * i / steps, function()
			local x = (i - 0.5) / steps
			local at = c.cf * CFrame.new(0, 0, -7 - (far - 9) * x)
			furrows(c, at * CFrame.new(0, 0, 2.4), 4.8, half * (0.25 + 0.5 * x), 0.35, 0.5)
			chips(c, CFrame.new(settle(c, at.Position)) * c.cf.Rotation * CFrame.Angles(rad(40), 0, 0), 5, 32, 34)
			dust(c, at.Position, 3.6, 3)
		end)
	end
end

---------------------------------------------------------------- C: spirit maw

type Jaws = { shut: boolean, over: boolean }
local jaws: { [Model]: Jaws } = setmetatable({}, { __mode = "k" }) :: any

local TEETH = 9
type Soft = { beam: Beam, clear: number }

local function soft(
	into: { Soft },
	parent: Part,
	from: Vector3,
	to: Vector3,
	wide: { number },
	colour: Color3,
	clear: number,
	hook: number
)
	local way = (to - from).Unit
	local one, two, beam = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	-- a tooth leaves the jaw leaning forward and bends back to its point
	local lean = (way + Vector3.new(0, 0, -hook)).Unit
	local bent = (way + Vector3.new(0, 0, hook)).Unit
	local flat = if math.abs(way.X) > 0.7 then UP else Vector3.xAxis
	one.CFrame = CFrame.fromMatrix(from, lean, (flat - lean * flat:Dot(lean)).Unit)
	two.CFrame = CFrame.fromMatrix(to, bent, (flat - bent * flat:Dot(bent)).Unit)
	beam.Attachment0, beam.Attachment1, beam.FaceCamera, beam.Segments = one, two, true, 5
	beam.CurveSize0, beam.CurveSize1 = (to - from).Magnitude / 3, (to - from).Magnitude / 3
	beam.Width0, beam.Width1 = wide[1], wide[2]
	beam.LightEmission, beam.LightInfluence = 0.6, 0
	beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
	beam.Color, beam.Transparency = ColorSequence.new(colour), NumberSequence.new(1)
	one.Parent, two.Parent, beam.Parent = parent, parent, parent
	table.insert(into, { beam = beam, clear = clear })
end

-- the jaws of the beast lie round his arms and do what the arms do: the right one is the upper jaw, the left the lower.
-- Two bows of drawn teeth and a pair of eyes above
function felyn.maw(c: Context)
	local mouth: Jaws = { shut = false, over = false }
	jaws[c.char] = mouth
	local size = 1.15 * (1 + c.reach)
	local upper, lower = hidden(c.cf), hidden(c.cf)
	local drawn: { Soft } = {}
	for _, up in { true, false } do
		local jaw = if up then upper else lower
		local side = if up then 1 else -1
		local before: Vector3? = nil
		for i = 1, TEETH do
			local a = -1 + 2 * (i - 1) / (TEETH - 1)
			-- the eye teeth are the long ones, and no two of the others are alike
			local fang = math.abs(math.abs(a) - 0.5) < 0.05
			local tall = if fang then 2.7 else between(1.1, 1.7)
			local wide = if fang then 1.25 else 0.85
			-- a bow: far at the front teeth, near at the back ones
			local root = Vector3.new(a * 2.9, side * 0.95, -(7.6 - 3 * a * a)) * size
			local point = root + Vector3.new(-a * 0.3, -side * tall, 0) * size
			if c.mine then
				soft(drawn, jaw, root, point, { wide * 1.5 * size, 0.1 }, AMBER, 0.5, 0.35)
			end
			soft(drawn, jaw, root, point, { wide * 0.8 * size, 0 }, if fang then HOT else CREAM, 0.08, 0.35)
			if before then
				soft(drawn, jaw, before, root, { 0.75, 0.75 }, GOLD, 0.35, 0)
			end
			before = root
		end
	end
	for _, side in { -1, 1 } do
		local inner, outer = Vector3.new(side * 0.9, 2.3, -5.4) * size, Vector3.new(side * 2.1, 3, -4.6) * size
		soft(drawn, upper, inner, outer, { 0.2, 0.75 }, HOT, 0.05, 0)
	end
	local lift, drop, turn, gone, shown, last = 10, -8, 0, 1, 1, 0
	-- how high and how far to his left a paw is, in degrees
	local function where(side: string): (number, number)
		local p = c.root.CFrame:PointToObjectSpace(c.tip(side))
		return math.deg(math.atan2(p.Y - 0.3, -p.Z)), math.deg(math.atan2(-p.X, -p.Z))
	end
	local stop: () -> ()
	stop = drive(c, 1.35, function(t)
		local step = math.min(t - last, 0.1)
		last = t
		local rightUp, rightTurn = where("right")
		local leftUp, leftTurn = where("left")
		if mouth.over then
			lift += (40 - lift) * math.min(1, step * 14)
		elseif mouth.shut then
			local quick = math.min(1, step * 45)
			lift += (-3 - lift) * quick
			drop += (3 - drop) * quick
			turn += (math.clamp((rightTurn + leftTurn) * 0.375, -50, 50) - turn) * math.min(1, step * 40)
		else
			-- the arm goes over his head to behind, the jaw must not
			lift = math.clamp(rightUp * 0.42, 0, 56)
			drop = math.clamp(leftUp * 0.25, -20, 0)
		end
		gone += ((if mouth.over then 1 else 0) - gone) * math.min(1, step * (if mouth.over then 16 else 9))
		local hinge = c.root.CFrame * CFrame.new(0, 0.1, -0.8) * CFrame.Angles(0, rad(turn), 0)
		upper.CFrame = hinge * CFrame.Angles(rad(lift), 0, 0)
		lower.CFrame = hinge * CFrame.Angles(rad(drop), 0, 0)
		if math.abs(gone - shown) > 0.01 then
			shown = gone
			for _, one in drawn do
				one.beam.Transparency = NumberSequence.new(one.clear + (1 - one.clear) * gone)
			end
		end
		if mouth.over and gone > 0.97 then
			stop()
		end
	end, function()
		upper:Destroy()
		lower:Destroy()
		if jaws[c.char] == mouth then
			jaws[c.char] = nil
		end
	end)
	c.cleanup(function()
		mouth.over = true
	end)
end

function felyn.bite(c: Context)
	local mouth = jaws[c.char]
	if mouth then
		mouth.shut = true
	end
	local size = 1 + c.reach
	claws(c, "right", 2.4, 1.5, { aside = 0.9, gap = 0.7, width = 0.5, hold = 0.09 })
	claws(c, "left", 2.4, 1.5, { aside = -1.1, gap = 0.7, width = 0.5, hold = 0.09 })
	-- the bite closes round the prey from both sides, past his own shoulders
	for _, side in { -1, 1 } do
		local at = c.cf * CFrame.new(side * 3.2 * size, -0.1, -6.8 * size) * CFrame.Angles(0, 0, rad(side * 10))
		scar(
			at,
			5.6 * size,
			{ width = 0.62, gap = 0.8, time = 0.3, hold = 0.09, draw = 0.03, plain = not c.mine },
			side * 0.9
		)
	end
	local middle = c.cf * CFrame.new(0, -0.3, -6.6 * size)
	bitten(c, middle.Position, 5)
	chips(c, middle * CFrame.Angles(rad(20), rad(75), 0), 7, 36, 30)
	chips(c, middle * CFrame.Angles(rad(20), rad(-75), 0), 7, 36, 30)
	dust(c, middle.Position, 6 * size, 8)
end

-- the whole body throws it to one side: both paws go with it
function felyn.shake(c: Context)
	local mouth = jaws[c.char]
	local final = c.index == c.count
	for _, side in { "right", "left" } do
		local last = claws(c, side, 3, if final then 1.6 else 2.5, {
			lines = if final and side == "right" then 4 else 3,
			gap = 0.6,
			width = if final then 0.55 else 0.44,
			hold = if final then 0.09 else 0.06,
			out = 0.8,
			-- to his left, out from behind his own back
			aside = if final then 0 else -1.3,
		})
		chips(c, last, if final then 8 else 5, 38, 22)
	end
	if final then
		bitten(c, c.tip("right"), 4)
		dust(c, c.tip("right"), 4.5, 6)
		if mouth then
			-- lets go and is gone
			after(c, 0.05, function()
				mouth.over = true
			end)
		end
	end
end

---------------------------------------------------------------- X: wild hunt

-- a low sun on the caster's own screen, and it always goes again
function felyn.dusk(c: Context)
	if not c.mine then
		return
	end
	local low = Instance.new("ColorCorrectionEffect")
	low.Name, low.Parent = "FelynDusk", Lighting
	TweenService:Create(low, TweenInfo.new(0.45 / c.speed), {
		Contrast = 0.06,
		Saturation = -0.18,
		TintColor = Color3.fromRGB(255, 224, 178),
	}):Play()
	local lifted = false
	local function lift()
		if lifted then
			return
		end
		lifted = true
		TweenService:Create(low, TweenInfo.new(0.35 / c.speed), {
			Contrast = 0,
			Saturation = 0,
			TintColor = Color3.new(1, 1, 1),
		}):Play()
		after(c, 0.4, function()
			low:Destroy()
		end)
	end
	after(c, 2.6, lift)
	c.cleanup(lift)
end

-- where the pack waits: to the sides and ahead, never behind, where the camera is
local PACK = { { -5.5, -1 }, { 5.5, -1.5 }, { -9.5, -5 }, { 9.5, -5.5 } }

function felyn.howl(c: Context)
	local size = 1 + c.reach
	-- the voice goes up out of the open throat and rolls the dust away from him
	local mouth = c.cf * CFrame.new(0, 1.8, 0.3)
	for i = 0, 2 do
		after(c, i * 0.14, function()
			local flat = mouth * CFrame.new(0, i * 0.7, 0) * CFrame.Angles(rad(10), 0, rad(-6 + 6 * i))
			Fx.halo(flat, (3.4 + 1.1 * i) * size, 0.55, GOLD, 0.42, 0.2)
			dust(c, c.floor, (5 + 1.5 * i) * size, 6)
		end)
	end
	local count = if c.mine then 4 else 2
	for i = 1, count do
		after(c, 0.08 * i, function()
			local spot = PACK[i]
			local at = ground(c) * CFrame.new(spot[1], 0, spot[2]) * CFrame.Angles(0, rad(spot[1] * 1.6), 0)
			-- it rises out of the ground, leans back and howls along
			beast(c, function(x)
				local rise = math.min(1, x / 0.25)
				return at * CFrame.new(0, -1.6 * (1 - rise), 0) * CFrame.Angles(rad(16 * rise), 0, 0)
			end, 0.72, 0.62 - 0.06 * i, 0)
			dust(c, at.Position, 2.8, 4)
		end)
	end
end

function felyn.run(c: Context)
	for _, toe in TOES do
		dust(c, c.cf * toe, 3.6, 4)
	end
	clods(c, c.cf * Vector3.new(0, 0, 2), 5, 2.6, 2.2, 0.45)
	local count = if c.mine then 4 else 2
	for i = 1, count do
		local spot = PACK[i]
		after(c, (i - 1) * 0.045, function()
			local from = ground(c) * CFrame.new(spot[1], 0, spot[2])
			-- the lanes draw together towards the prey
			beast(c, function(x)
				local place = from * CFrame.new(-spot[1] * 0.55 * x, 0, -24 * (1 + c.reach) * x)
				return place * CFrame.Angles(0, rad(spot[1] * 0.9), 0)
			end, 0.8, 0.62, 3)
		end)
	end
end

function felyn.chase(c: Context)
	local wild: Rake = { lines = 4, gap = 0.65, width = 0.52, out = 1, hold = 0.08 }
	if c.index == 1 then
		chips(c, claws(c, "right", 2, 3, wild), 9, 38, 22)
		bitten(c, c.tip("right"), 3.4)
	elseif c.index == 2 then
		chips(c, claws(c, "left", 2.5, 3, wild), 9, 38, 22)
		bitten(c, c.tip("left"), 3.4)
	else
		-- the whirl: the right paw goes past the front, the left one comes round after it
		chips(c, claws(c, "right", 2.8, 2.2, wild), 7, 38, 22)
		chips(c, claws(c, "left", -1.8, 5, wild), 7, 38, 22)
		bitten(c, c.tip("right"), 3.4)
		dust(c, c.floor, 5.5, 8)
	end
	-- and one of the pack crosses from the other side
	local side = if c.index == 2 then 1 else -1
	local from = ground(c) * CFrame.new(side * 9, 0, -8.5 * (1 + c.reach)) * CFrame.Angles(0, rad(side * 90), 0)
	beast(c, function(x)
		return from * CFrame.new(0, 0, -17 * x)
	end, 0.8, 0.4, 1)
end

-- the pack springs in from the rim while he falls
function felyn.converge(c: Context)
	local middle = ground(c) * CFrame.new(0, 0, -9)
	local ways = if c.mine then { 60, 120, -60, -120, 180 } else { 75, -75, 180 }
	for i, way in ways do
		after(c, i * 0.012, function()
			local rim = middle * CFrame.Angles(0, rad(way), 0) * CFrame.new(0, 0, 11)
			beast(c, function(x)
				return rim * CFrame.new(0, 0, -9.5 * x)
			end, 0.78, 0.3, 1)
		end)
	end
end

function felyn.kill(c: Context)
	local size = 1 + c.reach
	-- his right paw comes down out of the sky, and the paw of the pack next to it from the other side
	claws(c, "right", 2, 1.8, { lines = 4, aside = 1.3, gap = 0.85, width = 0.72, out = 1.2, hold = 0.12 })
	after(c, 0.035, function()
		local at = c.cf * CFrame.new(-3.6 * size, 0.8, -7 * size) * CFrame.Angles(0, 0, rad(-24))
		scar(at, 7.4 * size, { width = 0.75, gap = 1, time = 0.36, hold = 0.11, plain = not c.mine })
	end)
	local tip = c.tip("right")
	bitten(c, tip, 7)
	-- the claws are in the ground two frames after the hit
	after(c, 0.03, function()
		local floor = CFrame.new(settle(c, tip)) * c.cf.Rotation
		worn(c, floor.Position, 10 * size)
		clods(c, floor.Position, 10, 6.5, 5, 0.9)
		chips(c, floor * CFrame.new(0, 0.4, 0) * CFrame.Angles(rad(70), 0, 0), 20, 58, 50, 1.3)
	end)
	-- the ground is torn open away from him, one paw mark after the other
	local long = 8.5 * size
	for i, way in { 0, 38, -38, 78, -78 } do
		after(c, 0.03 * i, function()
			local out = CFrame.new(tip) * c.cf.Rotation * CFrame.Angles(0, rad(way + between(-5, 5)), 0)
			local far = long * between(0.85, 1.1)
			furrows(c, out * CFrame.new(0, 0, -1.2), far, 0.95, 0.8, 0.75)
			if i <= 3 then
				chips(c, out * CFrame.new(0, 0.4, -far * 0.6) * CFrame.Angles(rad(55), 0, 0), 6, 34, 26)
			end
		end)
	end
end

---------------------------------------------------------------- the two blows of a jump

-- the ground torn open where a paw is really dragged over it, from the hit until so many frames after
local function dragged(c: Context, side: string, on: number)
	local name = `felyn_{c.move.clip}`
	if not Body6.has(name) then
		return
	end
	local arm, held = if side == "left" then "LA" else "RA", if side == "left" then "LW" else "RW"
	local points: { Vector3 }, faces: { Vector3 } = {}, {}
	for k = 0, 5 do
		local pose = Body6.sample(name, c.move.hit + on * k / 5 / 60)
		local paw = pose.cf.Torso * pose.cf[arm] * pose.cf[held]
		local at = c.cf * ((paw * Vector3.new(0, 0, -LONG)) * (1 + c.reach))
		points[k + 1] = settle(c, at) + UP * 0.09
		faces[k + 1] = UP
	end
	tear(points, faces, { width = 0.6, gap = 0.65, time = 1.15, hold = 0.6, draw = on / 60, from = 0.1, flat = true })
end

-- in the air, once for every hit: the right paw down across him, then the left one up out of the turn
function felyn.air1(c: Context)
	local side = if c.index == 1 then "right" else "left"
	local last = claws(c, side, 2.5, 3, { gap = 0.65, width = 0.46, hold = 0.06, out = 0.8 })
	bitten(c, c.tip(side), 2.6)
	chips(c, last, 7, 34, 20)
end

-- down on all fours: both paws bite into the ground and are dragged apart
function felyn.air2(c: Context)
	for _, side in { "right", "left" } do
		local out = if side == "right" then 1 else -1
		claws(c, side, 2.5, 0.5, { aside = out * 0.9, gap = 0.7, width = 0.52, hold = 0.08, out = 0.5 })
		dragged(c, side, 9)
		local tip = c.tip(side)
		clods(c, tip, 5, 3.4, 3, 0.6)
		chips(c, CFrame.new(settle(c, tip) + UP * 0.3) * c.cf.Rotation * CFrame.Angles(rad(50), 0, 0), 8, 40, 34)
		-- the earth follows the claws out to both sides
		after(c, 0.09, function()
			dust(c, c.tip(side), 3.4, 4)
		end)
	end
	bitten(c, c.tip("right"):Lerp(c.tip("left"), 0.5), 4.5)
	worn(c, c.floor, c.move.range * (1 + c.reach))
end

return felyn
