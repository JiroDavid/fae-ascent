--!strict
-- the effects of the melodin kit. Data/Kits/melodin.luau names them (fx = "downbeat") and Casts.luau calls them, for your
-- own moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- sound made visible: strings that quiver and go slack, thin rings of sound, notes that jump off them. Pink is the voice,
-- cream the string itself, gold is kept for what helps the team. Her body stands between the lute and the camera, so
-- whatever matters runs out past her sides or stands over her.
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local BladeTrail = require(Client:WaitForChild("BladeTrail"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local rgb = Color3.fromRGB
-- for neon, darker than they look: in daylight it comes out about twice as bright, real pink turns magenta and real gold
-- lemon
local ROSE, HOT, CREAM, GOLD = rgb(208, 106, 132), rgb(196, 72, 106), rgb(214, 174, 138), rgb(220, 124, 54)
-- for beams and particles, which show the colour they are given
local PINK, BLUSH, SHELL, AMBER = rgb(255, 116, 158), rgb(255, 170, 192), rgb(255, 232, 208), rgb(255, 194, 104)
local WINE, PETAL, STONE = rgb(150, 44, 98), rgb(206, 168, 176), rgb(92, 78, 86)
local WOOD = rgb(176, 122, 84)
local NEON, SMOOTH, SLATE = Enum.Material.Neon, Enum.Material.SmoothPlastic, Enum.Material.Slate
local UP = Vector3.yAxis
local rad = math.rad
local v3 = Vector3.new

local melodin = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- never set in the main game
local function pace(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

-- others get fewer pieces, so four bards on one screen stay cheap
local function few(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.5)
end

local function later(c: Context, time: number, run: () -> ())
	if time <= 0 then
		run()
	else
		task.delay(time / c.speed, run)
	end
end

---------------------------------------------------------------- where things are

-- her facing, standing on the ground
local function base(c: Context): CFrame
	return c.cf.Rotation + c.floor
end

local function ground(c: Context, at: Vector3): Vector3
	local hit = workspace:Raycast(v3(at.X, c.floor.Y + 6, at.Z), UP * -14, Fx.groundOnly(c.char))
	return if hit then hit.Position else v3(at.X, c.floor.Y, at.Z)
end

-- the ground the move hits: its middle and how far it goes from there
local function area(c: Context): (CFrame, number)
	local shape = c.move.shape
	local ahead = if shape and shape.kind == "sphere" then shape.ahead or 0 else 0
	return base(c) * CFrame.new(0, 0, -ahead), c.move.range * (1 + c.reach)
end

-- the hand is turned like the arm and not like the lute, so its line comes from the two ends
local function neck(c: Context): (Vector3, Vector3)
	local fist, tip = c.hand().Position, c.tip()
	local way = tip - fist
	return fist, if way.Magnitude > 0.1 then way.Unit else c.cf.LookVector
end

local function bowl(c: Context): Vector3
	local fist, way = neck(c)
	return fist + way * 2.7
end

-- the bowl as it goes through somebody: -Z is the way it travels
local function passing(c: Context): CFrame
	return CFrame.lookAlong(bowl(c), BladeTrail.way(c.char) or c.cf.LookVector)
end

local function facing(at: Vector3): CFrame
	local camera = workspace.CurrentCamera
	local eye = if camera then camera.CFrame.Position else at + Vector3.zAxis
	return if (eye - at).Magnitude > 0.1 then CFrame.lookAt(at, eye) else CFrame.new(at)
end

---------------------------------------------------------------- what they are made of

local function hidden(at: CFrame, area_: Vector3?): Part
	local p = Fx.neon(area_ or Vector3.one * 0.2, at, PINK)
	p.Transparency = 1
	return p
end

local function thread(parent: Instance, from: Attachment, to: Attachment, colour: Color3, glow: number): Beam
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = from, to
	beam.FaceCamera, beam.Segments = true, 8
	beam.LightInfluence, beam.LightEmission = 0, glow
	beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
	beam.Color = ColorSequence.new(colour)
	beam.Parent = parent
	return beam
end

-- swing: how far it quivers to the side up; nodes: how many bellies the wave has; wait: seconds until it is plucked
type Line = {
	from: Vector3,
	to: Vector3,
	up: Vector3?,
	colour: Color3,
	wide: number?,
	swing: number?,
	nodes: number?,
	wait: number?,
}

-- the strings: each shoots out from one end, quivers like one that was plucked and goes slack. leave is how far its
-- beginning runs after the other end, so the sound flies off
local function strings(lines: { Line }, time: number, shoot: number, leave: number?)
	local anchor = hidden(CFrame.identity)
	anchor.Name = "Strings"
	local speed = pace()
	local made: { { line: Line, up: Vector3, side: Vector3, at: { Attachment }, beams: { Beam } } } = {}
	local last = 0
	for _, line in lines do
		local way = line.to - line.from
		if way.Magnitude < 0.1 then
			continue
		end
		way = way.Unit
		local up = line.up or UP
		up -= way * up:Dot(way)
		up = if up.Magnitude > 0.05 then up.Unit else way:Cross(Vector3.xAxis).Unit
		local at: { Attachment }, beams: { Beam } = {}, {}
		for k = 0, line.nodes or 2 do
			local joint = Instance.new("Attachment")
			joint.Parent = anchor
			at[k + 1] = joint
			if k > 0 then
				beams[k] = thread(anchor, at[k], joint, line.colour, 0.55)
			end
		end
		table.insert(made, { line = line, up = up, side = way:Cross(up), at = at, beams = beams })
		last = math.max(last, line.wait or 0)
	end
	local passed = 0
	local function place()
		for _, one in made do
			local line, n = one.line, #one.beams
			local t = passed - (line.wait or 0)
			local on = t >= 0 and t < time
			local x = math.clamp(t / time, 0, 1)
			-- the first picture already shows a good part of it
			local head = 0.35 + 0.65 * (1 - (1 - math.clamp(t / shoot, 0, 1)) ^ 2)
			local tail = math.min((leave or 0) * x ^ 1.5, head - 0.05)
			local a, b = line.from:Lerp(line.to, tail), line.from:Lerp(line.to, head)
			local step = (b - a) / n
			local swing = one.up * ((line.swing or 0.5) * math.cos(t * 68) * (1 - x) ^ 1.6)
			local see = 0.05 + 0.95 * x ^ 2
			for k, joint in one.at do
				local slope = step / 3 + swing * (if k % 2 == 1 then 1 else -1)
				joint.CFrame = CFrame.fromMatrix(a + step * (k - 1), slope.Unit, one.side)
				local beam = one.beams[k]
				if beam then
					beam.Enabled = on
					beam.CurveSize0, beam.CurveSize1 = slope.Magnitude, slope.Magnitude
					local wide = (line.wide or 0.3) * (1 - 0.6 * x)
					beam.Width0, beam.Width1 = wide, wide
					beam.Transparency = NumberSequence.new({
						NumberSequenceKeypoint.new(0, if k == 1 then 1 else see),
						NumberSequenceKeypoint.new(0.25, see),
						NumberSequenceKeypoint.new(0.75, see),
						NumberSequenceKeypoint.new(1, if k == n then 1 else see),
					})
				end
			end
		end
	end
	place()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * speed
		if passed >= time + last or not anchor.Parent then
			link:Disconnect()
			anchor:Destroy()
			return
		end
		place()
	end)
end

-- the way a hand or the lute really went, as a soft ribbon with a pale string in it; broad only where it is fast
local ROWS = 40
local function trace(c: Context, seconds: number, where: () -> Vector3, wide: number, colour: Color3, life: number)
	local anchor = hidden(CFrame.identity)
	anchor.Name = "Strum"
	local rows: { { at: Vector3, age: number, wide: number } } = {}
	local joints: { Attachment } = {}
	local layers: { { Beam } } = { {}, {} }
	local passed, last = 0, where()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		local gone = dt * c.speed
		passed += gone
		for _, row in rows do
			row.age += gone
		end
		while rows[1] and rows[1].age >= life do
			table.remove(rows, 1)
		end
		if passed < seconds and c.root.Parent then
			local now = where()
			local far = (now - last).Magnitude
			if far > 0.12 then
				local fast = math.clamp(far / math.max(gone, 1e-3) / 80, 0.12, 1)
				table.insert(rows, { at = now, age = 0, wide = fast })
				last = now
				if #rows > ROWS then
					table.remove(rows, 1)
				end
			end
		elseif #rows == 0 then
			link:Disconnect()
			anchor:Destroy()
			return
		end
		for k = #joints + 1, #rows do
			local joint = Instance.new("Attachment")
			joint.Parent = anchor
			joints[k] = joint
			if k > 1 then
				layers[1][k - 1] = thread(anchor, joints[k - 1], joint, colour, 0.4)
				layers[2][k - 1] = thread(anchor, joints[k - 1], joint, SHELL, 0.7)
				layers[2][k - 1].ZOffset = 0.2
			end
		end
		for k, row in rows do
			local way = rows[math.min(k + 1, #rows)].at - rows[math.max(k - 1, 1)].at
			if way.Magnitude > 1e-3 then
				joints[k].CFrame = CFrame.lookAlong(row.at, way) * CFrame.Angles(0, rad(90), 0)
			end
		end
		for i, beams in layers do
			for k, beam in beams do
				local a, b = rows[k], rows[k + 1]
				beam.Enabled = b ~= nil
				if b then
					local curve = (b.at - a.at).Magnitude / 3
					local full = if i == 1 then wide else wide * 0.22
					local old, young = a.age / life, b.age / life
					local clear = if i == 1 then 0.35 else 0.05
					beam.CurveSize0, beam.CurveSize1 = curve, curve
					beam.Width0, beam.Width1 = full * a.wide * (1 - old), full * b.wide * (1 - young)
					beam.Transparency = NumberSequence.new(clear + (1 - clear) * old, clear + (1 - clear) * young)
				end
			end
		end
	end)
	c.cleanup(function()
		passed = math.max(passed, seconds)
	end)
end

-- one ring of sound, standing across the look of at. Radii in studs; the drawn ring fills 0.83 of its picture
local function pulse(at: CFrame, small: number, big: number, colour: Color3, time: number, clear: number?)
	local anchor = hidden(at)
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = Fx.TEX.ring, ColorSequence.new(colour:Lerp(SHELL, 0.6), colour)
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, small * 1.2),
		NumberSequenceKeypoint.new(0.35, (small + (big - small) * 0.72) * 1.2),
		NumberSequenceKeypoint.new(1, big * 1.2),
	})
	local see = clear or 0.15
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, see),
		NumberSequenceKeypoint.new(0.4, see + (1 - see) * 0.35),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.LightEmission, e.LightInfluence = 0.45, 0
	e.Orientation, e.EmissionDirection = Enum.ParticleOrientation.VelocityPerpendicular, Enum.NormalId.Front
	e.Rotation, e.SpreadAngle = NumberRange.new(0, 360), Vector2.zero
	-- it lies across its own way, so it has to have one
	e.Lifetime, e.Speed, e.Rate = NumberRange.new(time), NumberRange.new(0.01), 0
	e.TimeScale = pace()
	e.Parent = anchor
	e:Emit(1)
	Debris:AddItem(anchor, time / pace() + 0.2)
end

-- the same lying on the ground
local function ripple(at: Vector3, big: number, colour: Color3, time: number, clear: number?)
	pulse(CFrame.new(at + UP * 0.25) * CFrame.Angles(rad(90), 0, 0), big * 0.2, big, colour, time, clear)
end

local function sparks(
	cf: CFrame,
	count: number,
	speed: number,
	spread: number,
	colour: Color3,
	size: number?,
	fall: number?
)
	local anchor = hidden(cf)
	local e = Instance.new("ParticleEmitter")
	e.Texture = Fx.TEX.spark
	e.Color = ColorSequence.new(SHELL, colour)
	e.LightEmission, e.LightInfluence = 0.6, 0
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Squash = NumberSequence.new(1.6)
	e.Size = NumberSequence.new(size or 0.55, 0.03)
	e.Lifetime = NumberRange.new(0.25, 0.6)
	e.Speed = NumberRange.new(speed * 0.35, speed)
	e.Drag, e.Acceleration = 2.5, UP * -(fall or 26)
	e.SpreadAngle = Vector2.new(spread, spread)
	e.EmissionDirection = Enum.NormalId.Front
	e.TimeScale = pace()
	e.Rate = 0
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, 0.8 / pace())
end

-- small lights drawn in to a point from all sides
local function gather(c: Context, at: Vector3, wide: number, count: number, time: number, colour: Color3)
	local anchor = hidden(CFrame.new(at), Vector3.one * wide * 2)
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = Fx.TEX.spark, ColorSequence.new(colour, SHELL)
	e.LightEmission, e.LightInfluence = 0.6, 0
	e.Shape, e.ShapeInOut = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeInOut.Inward
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	e.Size = NumberSequence.new(0.12, 0.5)
	e.Transparency = NumberSequence.new(0.5, 0)
	e.Lifetime, e.Speed = NumberRange.new(time * 0.7, time), NumberRange.new(wide / time * 0.9)
	e.TimeScale, e.Rate = pace(), 0
	e.Parent = anchor
	e:Emit(few(c, count))
	Debris:AddItem(anchor, time / c.speed + 0.1)
end

-- one short light, small enough to stay where the chord was
local function glow(c: Context, at: Vector3, colour: Color3, range: number, time: number)
	if not c.mine then
		return
	end
	local anchor = hidden(CFrame.new(at))
	local lamp = Instance.new("PointLight")
	lamp.Color, lamp.Range, lamp.Brightness = colour, math.min(range, 13), 1.6
	lamp.Parent = anchor
	TweenService:Create(lamp, TweenInfo.new(time / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time / c.speed)
end

-- a mesh that opens at once and only then lets go
local function shape(
	name: string,
	from: CFrame,
	small: Vector3 | number,
	to: CFrame,
	big: Vector3 | number,
	colour: Color3,
	time: number,
	wait: number,
	material: Enum.Material,
	clear: number?
)
	local p = Fx.mesh(name, from, small, colour, material)
	if not p then
		return
	end
	p.Transparency = clear or 0
	local real, hold = time / pace(), wait / pace()
	local cf, size = Fx.fit(name, to, big)
	TweenService
		:Create(p, TweenInfo.new(real, Enum.EasingStyle.Quart, Enum.EasingDirection.Out), { CFrame = cf, Size = size })
		:Play()
	TweenService:Create(
		p,
		TweenInfo.new(real * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, hold + real * 0.4),
		{ Transparency = 1 }
	):Play()
	Debris:AddItem(p, real + hold + 0.05)
end

-- the floor splits under a chord and a little of its colour stands in the split
local function crack(at: CFrame, long: number, wide: number, stay: number)
	local flat = at * CFrame.new(0, 0.07, 0)
	shape(
		"fx_crack",
		flat,
		v3(wide * 0.5, 1, long * 0.3),
		flat,
		v3(wide, 1, long),
		STONE:Lerp(Color3.new(), 0.4),
		0.4,
		stay,
		SLATE
	)
	local over = flat * CFrame.new(0, 0.05, 0)
	shape(
		"fx_crack",
		over,
		v3(wide * 0.3, 1, long * 0.2),
		over,
		v3(wide * 0.5, 1, long * 0.85),
		HOT,
		0.35,
		stay * 0.3,
		NEON,
		0.3
	)
end

-- chips of the floor and of painted wood that jump up and out, no two alike
local function chips(c: Context, at: CFrame, count: number, far: number, size: number)
	local n = few(c, count)
	for i = 1, n do
		local out = at * CFrame.Angles(0, rad(i * 360 / n + between(-25, 25)), 0)
		local s = size * between(0.4, 1)
		local reach = far * between(0.4, 1)
		local tilt = CFrame.Angles(between(-3, 3), between(-3, 3), between(-3, 3))
		local plank = i % 3 == 0
		shape(
			if plank then "fx_shard" else "fx_boulder",
			out * CFrame.new(0, 0.2, -0.6) * tilt,
			if plank then v3(s, s * 0.9, s * 0.4) else s * 0.8,
			out * CFrame.new(0, between(0.4, 2.6), -reach) * tilt * CFrame.Angles(between(-3, 3), 0, between(-3, 3)),
			s * 0.3,
			if plank then WOOD else STONE,
			between(0.4, 0.65),
			0,
			if plank then SMOOTH else SLATE
		)
	end
end

-- one note hops from a to b: it pops to full size, stands for a moment and shrinks away without a fade that would
-- turn it into a pink smudge. tail: it draws a soft streak behind it
local function note(from: Vector3, to: Vector3, size: number, colour: Color3, time: number, tail: boolean?)
	size *= between(0.8, 1.15)
	local tilt = CFrame.Angles(0, 0, between(-0.45, 0.45))
	local p = Fx.mesh("fx_note", facing(from) * tilt, size * 0.4, colour, NEON)
	if not p then
		return
	end
	p.Transparency = 0.05
	if tail then
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Position, b.Position = UP * size * 0.22, UP * size * -0.22
		local streak = Instance.new("Trail")
		streak.Attachment0, streak.Attachment1 = a, b
		streak.FaceCamera, streak.Lifetime = true, 0.2 / pace()
		streak.Color = ColorSequence.new(colour:Lerp(SHELL, 0.4), colour)
		streak.Transparency, streak.WidthScale = NumberSequence.new(0.35, 1), NumberSequence.new(1, 0)
		streak.LightEmission, streak.LightInfluence = 0.4, 0
		a.Parent, b.Parent, streak.Parent = p, p, p
	end
	local speed = pace()
	local rise = time * 0.45 / speed
	local at, full = Fx.fit("fx_note", facing(to) * tilt, v3(size, size, size))
	TweenService:Create(p, TweenInfo.new(rise, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		CFrame = at,
		Size = full,
	}):Play()
	task.delay(rise, function()
		local over = facing(to + UP * 0.8) * tilt * CFrame.Angles(0, 0, between(-0.4, 0.4))
		Fx.morph(p, "fx_note", over, size * 0.25, time * 0.55)
	end)
	Debris:AddItem(p, time / speed + 0.5)
end

local function tone(i: number): Color3
	return if i % 3 == 0 then GOLD elseif i % 3 == 1 then HOT else CREAM
end

local function hue(i: number): Color3
	return if i % 3 == 0 then AMBER elseif i % 3 == 1 then PINK else SHELL
end

-- a handful of notes thrown out of a point along the look of cf
local function spill(c: Context, cf: CFrame, count: number, far: number, spread: number, size: number, time: number)
	for i = 1, few(c, count) do
		later(c, (i - 1) * 0.025, function()
			local way = cf * CFrame.Angles(rad(between(-spread, spread) * 0.6), rad(between(-spread, spread)), 0)
			note(cf.Position, (way * CFrame.new(0, 0, -far * between(0.7, 1.1))).Position, size, tone(i), time, i == 1)
		end)
	end
end

-- the instant of the blow: a white star for a few frames and a ring of sound round it
local function clap(at: Vector3, look: CFrame, size: number, colour: Color3)
	Fx.burstStar(at, 2.4 * size, SHELL, 0.08)
	pulse(look.Rotation + at, 1.1 * size, 2.7 * size, colour, 0.28)
end

-- strings that run from round a place to the edge of what the move hits, whatever way it lies from there
local function choir(
	c: Context,
	from: Vector3,
	count: number,
	time: number,
	shoot: number,
	turn: number,
	swing: number,
	leave: number
)
	local middle, reach = area(c)
	local lines: { Line } = {}
	local n = few(c, count)
	for i = 1, n do
		local out = (middle * CFrame.Angles(0, rad(i * 360 / n + turn), 0)).LookVector
		local edge = middle.Position + out * reach * between(0.86, 1)
		edge = v3(edge.X, from.Y - 0.6, edge.Z)
		local way = (edge - from).Unit
		-- towards the camera they stay short, or they would lie across the lens
		local behind = way:Dot(-c.cf.LookVector)
		if behind > 0.5 then
			edge = from + way * math.min((edge - from).Magnitude, 6.5)
		end
		table.insert(lines, {
			from = from + way * 2.4,
			to = edge,
			colour = hue(i),
			wide = if i % 2 == 0 then 0.32 else 0.2,
			swing = swing * between(0.7, 1.1) * (if behind > 0.5 then 0.35 else 1),
			nodes = 3,
		})
	end
	strings(lines, time, shoot, leave)
end

---------------------------------------------------------------- the body it hits

-- what a note leaves on a body: a white star, a ring of sound that opens on it, and the note itself jumping off
function melodin.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = v3(at.X - from.X, 0, at.Z - from.Z)
	local way = if flat.Magnitude > 0.1 then CFrame.lookAt(at, at + flat) else CFrame.new(at)
	local near = way * CFrame.new(0, 0.3, 1.2)
	clap(near.Position, way, if heavy then 1.4 else 0.95, PINK)
	sparks(near * CFrame.Angles(rad(20), 0, 0), if heavy then 14 else 7, 30, 40, PINK)
	local side = if math.random() < 0.5 then -1 else 1
	note(near.Position, (near * CFrame.new(side * 1.9, 2.4, 0)).Position, if heavy then 1.2 else 0.85, GOLD, 0.45)
	if heavy then
		local lines: { Line } = {}
		for i = -1, 1, 2 do
			local line = near * CFrame.Angles(0, 0, rad(i * between(14, 34)))
			table.insert(lines, {
				from = (line * CFrame.new(-3, 0, 0)).Position,
				to = (line * CFrame.new(3, 0, 0)).Position,
				up = line.UpVector,
				colour = if i < 0 then SHELL else BLUSH,
				swing = 0.6,
			})
		end
		strings(lines, 0.3, 0.03)
	end
end

---------------------------------------------------------------- the combo. The ribbon of the lute is the stroke itself

-- strings torn off the lute the way it is going
local function torn(c: Context, count: number, long: number, time: number)
	local head = passing(c)
	local _, along = neck(c)
	local across = head:VectorToObjectSpace(along)
	local lines: { Line } = {}
	for i = 1, few(c, count) do
		local k = (i - 1) / math.max(count - 1, 1) - 0.5
		local start = head.Position + along * k * 2.4
		-- they open like a fan away from her
		local way = (head.LookVector + head:VectorToWorldSpace(across) * k * 0.7).Unit
		table.insert(lines, {
			from = start,
			to = start + way * long * between(0.8, 1.1),
			up = along,
			colour = hue(i + 1),
			wide = 0.34,
			swing = 0.45,
		})
	end
	strings(lines, time, 0.06, 0.6)
	return head
end

-- where the blow meets the air: a little ahead of the bowl, which she hides from behind
local function meets(c: Context, head: CFrame): Vector3
	return c.tip() + head.LookVector * 1.4
end

-- notes leave the way the bowl went, and a little upwards, or she and the floor would hide them
local function upward(head: CFrame, lift: number): CFrame
	return CFrame.lookAlong(head.Position, (head.LookVector + UP * lift).Unit)
end

-- chopped across from high left to low right
function melodin.downbeat(c: Context)
	local head = torn(c, 3, 5, 0.32)
	clap(meets(c, head), c.cf, 1, PINK)
	spill(c, upward(head, 0.7), 3, 5, 24, 0.95, 0.5)
end

-- slung up over the left shoulder
function melodin.backbeat(c: Context)
	local head = torn(c, 4, 5.6, 0.34)
	clap(meets(c, head), c.cf, 1.1, PINK)
	sparks(head, few(c, 14), 38, 18, AMBER)
	spill(c, upward(head, 0.3), 3, 5.5, 20, 1, 0.55)
end

-- a straight thrust: the strings of the lute run on ahead to the end of the lane, through rings that open
function melodin.cue(c: Context)
	local front = if c.move.shape.kind == "line" then c.move.shape.front else c.move.range
	local tip = c.tip()
	local at = c.cf.Rotation + tip
	local far = math.max(front * (1 + c.reach) + c.cf:PointToObjectSpace(tip).Z, 3)
	local lines: { Line } = {}
	for i = -2, 2 do
		if c.mine or i % 2 == 0 then
			table.insert(lines, {
				from = (at * CFrame.new(i * 0.2, i * 0.12, 1.6)).Position,
				to = (at * CFrame.new(i * 1.1, i * 0.2, -far)).Position,
				colour = if i == 0 then AMBER elseif i % 2 == 0 then SHELL else PINK,
				wide = if i == 0 then 0.55 else 0.3,
				swing = 0.4,
				nodes = 3,
			})
		end
	end
	strings(lines, 0.36, 0.07, 0.75)
	Fx.burstStar(tip, 3.4, SHELL, 0.08)
	sparks(at, few(c, 12), 60, 9, PINK)
	for i = 0, 2 do
		later(c, i * 0.035, function()
			local on = at * CFrame.new(0, 0, -far * i / 2)
			pulse(on, 0.8, 2.2 + i * 0.7, if i == 1 then AMBER else PINK, 0.3)
		end)
	end
end

-- hit 1 is the turn, notes fly off the bowl all the way round; hit 2 the stamp that ends it
function melodin.twirl(c: Context)
	local middle, reach = area(c)
	if c.index <= 1 then
		clap(meets(c, passing(c)), c.cf, 1, PINK)
		Fx.ring(middle.Position, reach, ROSE, 0.42)
		for i = 0, few(c, 7) - 1 do
			later(c, i * 0.2 / few(c, 7), function()
				local at = bowl(c)
				local out = (at - c.root.Position) * v3(1, 0, 1)
				if out.Magnitude > 0.5 then
					note(at, at + out.Unit * reach * 0.35 + UP * between(0.6, 1.8), 0.95, tone(i), 0.5, true)
				end
			end)
		end
		return
	end
	local head = torn(c, 4, 6, 0.36)
	clap(meets(c, head), c.cf, 1.3, AMBER)
	Fx.ring(middle.Position, reach, GOLD, 0.45)
	Fx.dust(ground(c, head.Position), 4, PETAL, 0.55, few(c, 6))
	spill(c, upward(head, 0.8), 4, 5.5, 30, 1.05, 0.55)
	sparks(upward(head, 0.4), few(c, 14), 36, 26, PINK)
end

-- the bowl hangs down her back and the band stops: every sound goes back into it. It is close to the camera, so small
function melodin.hush_before(c: Context)
	local at = bowl(c)
	gather(c, at, 2.2, 16, 0.16, PINK)
	pulse(facing(at), 2, 0.3, PINK, 0.16, 0.45)
end

-- the lute breaks the stage and the chord runs on through the floor, one bar after the other
function melodin.encore(c: Context)
	local lane = c.move.shape
	local front = if lane.kind == "line" then lane.front else c.move.range
	local wide = if lane.kind == "line" then lane.halfWidth else 5
	local place = ground(c, bowl(c))
	local at = c.cf.Rotation + place
	local start = -c.cf:PointToObjectSpace(place).Z
	local far = front * (1 + c.reach) - start
	Fx.burstStar(place + UP * 0.9, 6, SHELL, 0.09)
	ripple(place, 5.5, PINK, 0.35)
	Fx.dust(place, 8, PETAL, 0.75, few(c, 11))
	chips(c, at, 10, 5, 0.9)
	for i, turn in { 0, 62, -58, 150 } do
		crack(at * CFrame.Angles(0, rad(turn), 0) * CFrame.new(0, 0, -1.8), if i == 1 then 5 else 3, 2, 0.7)
	end
	sparks(at * CFrame.new(0, 0.6, 0) * CFrame.Angles(rad(52), 0, 0), few(c, 20), 48, 36, AMBER, 0.7)
	glow(c, place + UP * 2, PINK, 13, 0.3)

	local lines: { Line } = {}
	for i = -2, 2 do
		if c.mine or i % 2 == 0 then
			table.insert(lines, {
				from = (at * CFrame.new(i * 0.5, 0.5, 0)).Position,
				to = (at * CFrame.new(i * wide * 0.44, 0.5, -far)).Position,
				colour = if i == 0 then AMBER elseif i % 2 == 0 then SHELL else PINK,
				wide = if i == 0 then 0.6 else 0.4,
				swing = 0.75,
				nodes = 5,
			})
		end
	end
	strings(lines, 0.62, 0.2, 0.5)
	for i = 1, 4 do
		later(c, i * 0.045, function()
			local bar = at * CFrame.new(0, 0, -far * i / 4)
			local on = c.cf.Rotation + ground(c, bar.Position)
			-- half of every ring is in the floor, it stands over the lane like a gate as wide as the hit
			pulse(on, 1, wide * (0.55 + 0.11 * i), if i % 2 == 0 then AMBER else PINK, 0.4)
			crack(on * CFrame.Angles(0, between(-0.6, 0.6), 0), 2.6, 1.6 + i * 0.3, 0.45)
			Fx.dust(on.Position, 3.5 + i * 0.5, PETAL, 0.55, few(c, 4))
			for _, side in { -1, 1 } do
				local from = (on * CFrame.new(side * wide * between(0.4, 0.8), 0.5, 0)).Position
				note(from, from + UP * between(2.6, 4.4), 1.15, tone(i + side), 0.6, i % 2 == 0)
			end
		end)
	end
	-- the pick hand flies up off the strings and the last of the chord with it
	later(c, 0.2, function()
		spill(c, CFrame.new(bowl(c) + UP) * CFrame.Angles(rad(74), 0, 0), 3, 5, 34, 0.9, 0.7)
	end)
end

---------------------------------------------------------------- the songs

-- the pick hand as it goes through the strings, from just before the chord to just after it
function melodin.strum(c: Context)
	local slow = c.id == "melodin_r"
	trace(c, if slow then 0.2 else 0.16, function()
		return c.hand("right").Position
	end, if slow then 0.9 else 1.2, if slow then BLUSH else PINK, if slow then 0.3 else 0.2)
end

-- a chord as everybody sees it: a star at the hand on the strings and a ring that opens round her whole body
local function chime(c: Context, size: number, colour: Color3)
	local hand = c.hand("right").Position
	Fx.burstStar(hand, 3 * size, SHELL, 0.09)
	local at = facing(c.hand().Position:Lerp(hand, 0.5))
	pulse(at, 1.4, 4.6 * size, colour, 0.32, 0.3)
end

---------------------------------------------------------------- Q, Battle Hymn

-- the arm goes round once, down behind her, over the top and through the strings: one wheel, drawn by the hand itself
function melodin.windmill(c: Context)
	trace(c, 0.53, function()
		return c.hand("right").Position
	end, 1.4, PINK, 0.26)
end

-- the power chord: strings fly out on every side to the edge of the hit and the floor answers
function melodin.hymn(c: Context)
	local middle, reach = area(c)
	local her = c.cf.Position - UP * 0.4
	chime(c, 1.25, PINK)
	choir(c, her, 14, 0.5, 0.11, 13, 0.9, 0.6)
	Fx.ring(middle.Position, reach, HOT, 0.5)
	later(c, 0.08, function()
		ripple(middle.Position, reach * 0.8, AMBER, 0.45, 0.35)
	end)
	Fx.dust(c.floor, 9, PETAL, 0.7, few(c, 11))
	Fx.scorch(c.floor, 8, WINE, 0.8, 0.1)
	chips(c, middle, 7, 5, 0.7)
	local count = few(c, 7)
	for i = 1, count do
		later(c, i * 0.012, function()
			local out = middle * CFrame.Angles(0, rad(i * 360 / count + 25), 0)
			local from, to = out * CFrame.new(0, 2.2, -3), out * CFrame.new(0, between(3, 5.4), -reach * 0.55)
			note(from.Position, to.Position, 1.2, tone(i), 0.65, true)
		end)
	end
	glow(c, c.hand("right").Position, PINK, 13, 0.25)
end

-- the fist goes up and the hymn stands over the team: gold strings climb round her, a star over the fist
function melodin.rally(c: Context)
	local middle, reach = area(c)
	local lines: { Line } = {}
	local count = few(c, 9)
	for i = 1, count do
		local out = middle * CFrame.Angles(0, rad(i * 360 / count), 0)
		local foot = (out * CFrame.new(0, 0.2, -between(3, 3.8))).Position
		table.insert(lines, {
			from = foot,
			to = foot + UP * between(5, 8),
			up = out.RightVector,
			colour = if i % 3 == 0 then SHELL else AMBER,
			wide = 0.32,
			swing = 0.35,
			nodes = 3,
			wait = (i % 3) * 0.03,
		})
	end
	strings(lines, 0.75, 0.2, 0.85)
	local fist = c.hand("right").Position + UP * 1.1
	Fx.flare(fist, AMBER, 2.8, 0.35)
	pulse(facing(fist), 0.4, 2.6, AMBER, 0.45, 0.2)
	-- as far as the song is heard
	Fx.ring(middle.Position, reach, GOLD, 0.7)
	for i = 1, few(c, 6) do
		later(c, 0.05 + i * 0.03, function()
			local out = middle * CFrame.Angles(0, rad(i * 60 + 30), 0) * CFrame.new(0, 1.5, -4.8)
			note(out.Position, out.Position + UP * between(3, 4.8), 1.1, if i % 2 == 0 then GOLD else HOT, 0.75)
		end)
	end
end

---------------------------------------------------------------- E, Allegro

local function tapped(c: Context, x: number, z: number, size: number, colour: Color3)
	local at = c.cf.Rotation + ground(c, c.cf:PointToWorldSpace(v3(x, 0, z)))
	ripple(at.Position, 3 * size, colour, 0.3)
	Fx.dust(at.Position, 2.8 * size, PETAL, 0.45, few(c, 5))
	sparks(at * CFrame.new(0, 0.3, 0) * CFrame.Angles(rad(64), 0, 0), few(c, 7), 20, 55, colour, 0.45)
end

-- she lands on both feet
function melodin.tap(c: Context)
	tapped(c, -0.8, -0.5, 0.8, AMBER)
	tapped(c, 0.9, 0.4, 0.8, PINK)
end

-- three beats: right heel, left foot, heels clicked in the air. Every one rings out to the edge of the hit
function melodin.allegro(c: Context)
	local middle, reach = area(c)
	if c.index <= 2 then
		local first = c.index <= 1
		if first then
			tapped(c, 1.1, -0.5, 1, PINK)
		else
			tapped(c, -0.75, 0.1, 1, AMBER)
		end
		chime(c, if first then 0.85 else 1, if first then PINK else AMBER)
		choir(c, c.cf.Position - UP * 1.1, 8, 0.36, 0.09, if first then 0 else 22, 0.55, 0.8)
		Fx.ring(middle.Position, reach, if first then ROSE else GOLD, 0.4)
		local count = few(c, 6)
		for i = 1, count do
			local out = middle * CFrame.Angles(0, rad((i + c.index * 0.5) * 360 / count), 0)
			local near = (out * CFrame.new(0, 1, -2.6)).Position
			local far = (out * CFrame.new(0, between(2, 3.4), -reach * (0.32 + 0.14 * c.index))).Position
			note(near, far, 0.85, tone(i), 0.45, i % 2 == 0)
		end
		return
	end
	-- both heels are out at her right side, over the ground
	local heels = c.cf:PointToWorldSpace(v3(1.8, 0.9, 0.4))
	Fx.burstStar(heels, 4, SHELL, 0.1)
	Fx.flare(heels, AMBER, 2.4, 0.22)
	pulse(facing(heels), 0.6, 4.2, PINK, 0.36, 0.2)
	sparks(CFrame.new(heels) * CFrame.Angles(rad(50), 0, 0), few(c, 14), 30, 80, AMBER)
	choir(c, c.cf.Position + UP * 0.6, 10, 0.45, 0.1, 8, 0.7, 0.8)
	Fx.ring(middle.Position, reach, GOLD, 0.55)
	local count = few(c, 9)
	for i = 1, count do
		later(c, (i % 3) * 0.04, function()
			local out = c.cf * CFrame.Angles(0, rad(i * 360 / count), 0)
			local far = (out * CFrame.new(0, between(-0.5, 3.4), -reach * 0.65)).Position
			note((out * CFrame.new(0, 1, -2.4)).Position, far, 1.1, tone(i), 0.6, i % 2 == 0)
		end)
	end
	-- wings of haste at the feet of the team: short gold strokes that all run the same way round
	local lines: { Line } = {}
	local wings = few(c, 9)
	for i = 1, wings do
		local out = middle * CFrame.Angles(0, rad(i * 360 / wings), 0) * CFrame.new(0, 0.6, -between(4.8, 6.4))
		table.insert(lines, {
			from = out.Position,
			to = (out * CFrame.new(3.6, 1.5, 0.6)).Position,
			colour = AMBER,
			wide = 0.3,
			swing = 0.5,
			nodes = 1,
			wait = 0.06 + i * 0.012,
		})
	end
	strings(lines, 0.42, 0.12, 0.9)
end

---------------------------------------------------------------- R, Lullaby

-- a low mist the colour of an evening, in patches: who stands in it has to stay readable
local function mist(c: Context, wide: number, count: number, time: number)
	local middle = area(c)
	local n = few(c, count)
	for i = 1, n do
		local out = middle * CFrame.Angles(0, rad(i * 137), 0) * CFrame.new(0, 0, -wide * math.sqrt(i / n) * 0.85)
		Fx.plume(ground(c, out.Position), 2.6, rgb(222, 164, 186), time, 1, 1)
	end
end

-- the rocking of the lute pulls slow threads of rose out of the floor
function melodin.sway(c: Context)
	mist(c, 4, 5, 0.9)
	local floor = base(c)
	local lines: { Line } = {}
	local count = few(c, 6)
	for i = 1, count do
		local out = floor * CFrame.Angles(0, rad(i * 360 / count + 20), 0) * CFrame.new(0, 0.1, -between(2.6, 4))
		table.insert(lines, {
			from = out.Position,
			-- they lean to the left with her
			to = (out + UP * between(2.6, 4) - c.cf.RightVector * 0.9).Position,
			up = c.cf.RightVector,
			colour = if i % 2 == 0 then SHELL else BLUSH,
			wide = 0.24,
			swing = 0.2,
			wait = i * 0.03,
		})
	end
	strings(lines, 0.7, 0.35, 0.8)
	for i = 1, few(c, 3) do
		later(c, i * 0.07, function()
			local side = if i % 2 == 0 then -1 else 1
			local at = c.cf * CFrame.new(side * between(2, 3), -0.8, between(-2.5, 0))
			note(at.Position, (at * CFrame.new(-0.5, 2.6, 0)).Position, 0.75, if i % 2 == 0 then ROSE else CREAM, 0.8)
		end)
	end
end

-- one long ribbon goes round with her as she turns, drawn by the arm she holds out, and a thin gold one by the lute
function melodin.ribbon(c: Context)
	trace(c, 0.5, function()
		return c.hand("right").Position
	end, 1.5, BLUSH, 0.42)
	trace(c, 0.5, function()
		return c.tip()
	end, 0.6, AMBER, 0.3)
end

-- hit 1 is a small wave, hit 2 the one that puts them to sleep: it lies down over the floor and the notes sink with it
function melodin.lullaby(c: Context)
	local middle, reach = area(c)
	local last = c.index >= 2
	chime(c, if last then 1.15 else 0.8, BLUSH)
	choir(c, c.cf.Position - UP * 1.2, if last then 12 else 8, if last then 0.95 else 0.6, 0.3, 10, 0.5, 0.5)
	Fx.ring(middle.Position, reach, ROSE, if last then 1 else 0.7)
	if not last then
		return
	end
	for i = 1, 2 do
		later(c, i * 0.12, function()
			ripple(middle.Position, reach * (1 - i * 0.24), if i == 1 then SHELL else PINK, 0.9, 0.35)
		end)
	end
	mist(c, reach, 12, 1.5)
	local count = few(c, 15)
	for i = 1, count do
		local out = middle * CFrame.Angles(0, rad(i * 137), 0) * CFrame.new(0, 0, -reach * math.sqrt(i / (count + 1)))
		later(c, 0.08 + i * 0.02, function()
			-- downwards: these are eyelids, not fireworks
			note((out * CFrame.new(0, 5.5, 0)).Position, (out * CFrame.new(0, 1.8, 0)).Position, 1, tone(i), 1)
		end)
	end
end

-- a finger on the lips: the last ring falls shut round her head and one small star goes out
function melodin.hush(c: Context)
	local lips = c.cf:PointToWorldSpace(v3(-0.1, 0.4, -0.9))
	local at = facing(lips)
	pulse(at, 2.6, 0.7, BLUSH, 0.4, 0.3)
	later(c, 0.22, function()
		Fx.flare(lips + UP * 1.6, SHELL, 1.2, 0.4)
		note(lips + UP * 2.6, lips + UP * 1.8, 0.6, CREAM, 0.6)
	end)
end

---------------------------------------------------------------- C, Arrow of Song

-- the string runs from the bowl over the drawing hand to the pegs, the arrow grows between hand and bow
function melodin.draw(c: Context)
	local anchor = hidden(CFrame.identity)
	anchor.Name = "Bow"
	local joints: { Attachment } = {}
	for i = 1, 4 do
		joints[i] = Instance.new("Attachment")
		joints[i].Parent = anchor
	end
	local TIP, HAND, PEGS, POINT = 1, 2, 3, 4
	local bow = { thread(anchor, joints[TIP], joints[HAND], SHELL, 0.6) }
	bow[2] = thread(anchor, joints[PEGS], joints[HAND], SHELL, 0.6)
	bow[3] = thread(anchor, joints[HAND], joints[POINT], PINK, 0.5)
	bow[4] = thread(anchor, joints[HAND], joints[POINT], SHELL, 0.8)
	bow[4].ZOffset = 0.2
	for _, beam in bow do
		beam.Segments = 1
	end
	local head = Fx.mesh("fx_note", c.cf, 0.2, GOLD, NEON)
	local passed = 0
	local link: RBXScriptConnection
	local function done()
		link:Disconnect()
		anchor:Destroy()
		if head then
			head:Destroy()
		end
	end
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * c.speed
		-- until the hand lets go
		if passed > 0.39 or not c.root.Parent then
			done()
			return
		end
		local fist, along = neck(c)
		local pull = c.hand("right").Position
		local grown = math.min(passed / 0.3, 1)
		local point = fist + c.cf.LookVector * (0.5 + 1.6 * grown)
		-- it trembles while she holds her breath
		point += UP * math.sin(passed * 90) * 0.05 * grown
		joints[TIP].Position, joints[HAND].Position = c.tip(), pull
		joints[PEGS].Position, joints[POINT].Position = fist - along * 1.7, point
		bow[1].Width0, bow[1].Width1, bow[2].Width0, bow[2].Width1 = 0.14, 0.2, 0.14, 0.2
		bow[3].Width0, bow[3].Width1 = 0.2, 0.3 + 0.6 * grown
		bow[4].Width0, bow[4].Width1 = 0.08, 0.1 + 0.16 * grown
		if head then
			local size = 0.3 + 0.5 * grown
			head.CFrame, head.Size = Fx.fit("fx_note", facing(point), v3(size, size, size))
		end
	end)
	c.cleanup(done)
	gather(c, c.hand().Position + c.cf.LookVector * 1.5, 3, 20, 0.36, PINK)
end

-- the note is let go: a stave of five strings that go on quivering, the note at their head, rings where it broke the air
function melodin.arrow(c: Context)
	local lane = c.move.shape
	local front = (if lane.kind == "line" then lane.front else c.move.range) * (1 + c.reach)
	local wide = if lane.kind == "line" then lane.halfWidth else 4
	local at = c.cf * CFrame.new(-0.1, 0.1, -4)
	local far = front - 4
	local flight = 0.12
	Fx.burstStar(at.Position, 5.5, SHELL, 0.09)
	pulse(at, 0.8, 4.4, PINK, 0.34)
	sparks(at, few(c, 16), 70, 14, PINK, 0.7, 10)
	glow(c, at.Position, PINK, 12, 0.22)
	-- she is thrown into the lunge off the back foot
	Fx.dust(ground(c, c.cf:PointToWorldSpace(v3(0.4, 0, 1.4))), 4, PETAL, 0.55, few(c, 6))

	local lines: { Line } = {}
	for i = -2, 2 do
		if c.mine or i % 2 == 0 then
			local line = at * CFrame.new(0, i * 0.42, 0)
			table.insert(lines, {
				from = line.Position,
				to = (line * CFrame.new(0, i * 0.3, -far)).Position,
				colour = if i == 0 then AMBER elseif i % 2 == 0 then SHELL else PINK,
				wide = if i == 0 then 0.5 else 0.26,
				swing = 0.4,
				nodes = 5,
			})
		end
	end
	strings(lines, 0.6, flight, 0.35)
	-- the shaft itself, there only while it flies
	strings({
		{
			from = at.Position,
			to = (at * CFrame.new(0, 0, -far)).Position,
			colour = BLUSH,
			wide = 1.7,
			swing = 0,
			nodes = 1,
		},
	}, 0.2, flight, 0.95)

	local arrow = Fx.mesh("fx_note", facing(at.Position), 1.7, HOT, NEON)
	if arrow then
		local there = Fx.fit("fx_note", facing(at.Position) - at.Position + at * v3(0, 0, -far), 1.7)
		local time = flight / c.speed
		TweenService:Create(arrow, TweenInfo.new(time, Enum.EasingStyle.Linear), { CFrame = there }):Play()
		Debris:AddItem(arrow, time)
	end
	local steps = few(c, 5)
	for i = 1, steps do
		later(c, flight * i / steps, function()
			local on = at * CFrame.new(0, 0, -far * i / (steps + 0.4))
			pulse(on, 0.8, wide * between(0.75, 1), if i % 2 == 0 then AMBER else PINK, 0.4)
			for _, side in { -1, 1 } do
				local to = on * CFrame.new(side * between(1.8, 3.2), between(0.8, 2.6), 0)
				note(on.Position, to.Position, 0.95, tone(i + side), 0.6)
			end
		end)
	end
	later(c, flight, function()
		local stop = at * CFrame.new(0, 0, -far)
		Fx.burstStar(stop.Position, 5, SHELL, 0.12)
		pulse(stop, 0.8, wide, AMBER, 0.4)
		sparks(stop, few(c, 14), 34, 60, PINK, 0.7)
	end)
end

---------------------------------------------------------------- X, Grand Finale

-- the right foot, then the left one. Only the fist says which: it goes over to the left with the second
function melodin.stamp(c: Context)
	local side = if c.cf:PointToObjectSpace(c.hand().Position).X > -1.2 then 1 else -1
	local at = c.cf.Rotation + ground(c, c.cf:PointToWorldSpace(v3(side * 1.2, 0, -0.6)))
	Fx.burstStar(at.Position + UP * 0.4, 3, SHELL, 0.08)
	ripple(at.Position, 5, if side > 0 then PINK else AMBER, 0.35)
	Fx.dust(at.Position, 5, PETAL, 0.6, few(c, 8))
	crack(at * CFrame.Angles(0, between(0, 6), 0), 3.2, 2.6, 0.9)
	chips(c, at, 5, 3, 0.6)
	local lines: { Line } = {}
	for i = -1, 1 do
		local out = at * CFrame.Angles(0, rad(-side * 85 + i * 26), 0)
		table.insert(lines, {
			from = (out * CFrame.new(0, 0.4, -0.8)).Position,
			to = (out * CFrame.new(0, 0.7, -7)).Position,
			colour = hue(i + 2),
			swing = 0.5,
		})
	end
	strings(lines, 0.36, 0.08, 0.7)
	chime(c, 0.8, PINK)
end

-- she goes up in one turn: both hands draw the stave that winds round her, and the strings of the floor go with her
function melodin.rise(c: Context)
	local floor = base(c)
	trace(c, 0.52, function()
		return c.hand("right").Position
	end, 1.3, PINK, 0.4)
	trace(c, 0.52, function()
		return c.tip()
	end, 1, AMBER, 0.34)
	Fx.dust(c.floor, 8, PETAL, 0.7, few(c, 10))
	ripple(c.floor, 8, PINK, 0.45)
	local lines: { Line } = {}
	local count = few(c, 8)
	for i = 1, count do
		local out = floor * CFrame.Angles(0, rad(-i * 360 / count), 0) * CFrame.new(0, 0.2, -between(3, 4))
		if c.cf:PointToObjectSpace(out.Position).Z > 2 then
			continue
		end
		table.insert(lines, {
			from = out.Position,
			to = (out * CFrame.new(1.6, between(6, 9), 0)).Position,
			up = out.RightVector,
			colour = hue(i),
			swing = 0.3,
			nodes = 3,
			wait = i * 0.03,
		})
	end
	strings(lines, 0.6, 0.25, 0.9)
	for i = 1, few(c, 7) do
		later(c, i * 0.045, function()
			local out = floor * CFrame.Angles(0, rad(-i * 75), 0) * CFrame.new(0, 0.5 + i * 0.4, -4)
			note(out.Position, (out * CFrame.new(1.5, 5.5, 0.6)).Position, 1, tone(i), 0.7, i % 2 == 0)
		end)
	end
end

-- the chord that heals: gold falls in threads on everybody it reaches while the ring of it runs out over the floor.
-- nothing big runs level at the height of her head: it would go through the lens behind her
function melodin.chord(c: Context)
	local middle, reach = area(c)
	chime(c, 1.5, PINK)
	Fx.flare(c.hand("right").Position, AMBER, 3, 0.3)
	Fx.ring(middle.Position, reach, GOLD, 0.8)
	later(c, 0.07, function()
		ripple(middle.Position, reach * 0.75, PINK, 0.6, 0.35)
	end)
	local lines: { Line } = {}
	local count = few(c, 20)
	for i = 1, count do
		local out = middle * CFrame.Angles(0, rad(i * 137), 0) * CFrame.new(0, 0, -reach * 0.95 * math.sqrt(i / count))
		-- not between her and the camera
		if c.cf:PointToObjectSpace(out.Position).Z > 5 then
			continue
		end
		local foot = out.Position + UP * 0.2
		table.insert(lines, {
			from = foot + UP * between(9, 12),
			to = foot,
			up = out.RightVector,
			colour = if i % 3 == 0 then SHELL else AMBER,
			wide = 0.3,
			swing = 0.25,
			nodes = 2,
			wait = 0.05 + i * 0.012,
		})
	end
	strings(lines, 0.65, 0.18, 0.92)
	for i = 1, few(c, 6) do
		later(c, i * 0.02, function()
			local her = c.cf * CFrame.new(0, 3.6, 0) * CFrame.Angles(0, rad(i * 60), 0)
			note(
				(her * CFrame.new(0, 0, -2.4)).Position,
				(her * CFrame.new(0, 2, -6)).Position,
				1.2,
				tone(i),
				0.7,
				true
			)
		end)
	end
	glow(c, c.hand("right").Position, AMBER, 13, 0.35)
end

-- a heavy note that drops out of the sky with a streak behind it and bursts on the floor
local function bomb(c: Context, floor: Vector3, size: number, colour: Color3, shine: Color3)
	local from = floor + UP * 13
	local p = Fx.mesh("fx_note", facing(from), size, colour, NEON)
	if not p then
		return
	end
	p.Transparency = 0.05
	local fall = 0.16 / c.speed
	local low = floor + UP
	local at = Fx.fit("fx_note", facing(from) - from + low, v3(size, size, size))
	TweenService:Create(p, TweenInfo.new(fall, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { CFrame = at }):Play()
	Debris:AddItem(p, fall)
	task.delay(fall, function()
		Fx.burstStar(low, size * 1.3, SHELL, 0.09)
		ripple(floor, size * 1.7, shine, 0.36)
		Fx.dust(floor, size * 1.5, PETAL, 0.5, few(c, 4))
		sparks(CFrame.new(low) * CFrame.Angles(rad(90), 0, 0), few(c, 6), 28, 45, shine)
	end)
end

-- the verses: heavy notes drop on the foes, each verse closer to the middle and a step brighter
function melodin.verse(c: Context)
	local middle, reach = area(c)
	local turn = c.index
	local colour = if turn <= 2 then ROSE elseif turn == 3 then HOT else GOLD
	local shine = if turn >= 4 then AMBER elseif turn == 3 then PINK else BLUSH
	chime(c, 1 + turn * 0.08, shine)
	local far = reach * (1.12 - turn * 0.17)
	local count = few(c, 7)
	local streaks: { Line } = {}
	for i = 1, count do
		local out = middle
			* CFrame.Angles(0, rad(i * 360 / count + turn * 25), 0)
			* CFrame.new(0, 0, -far * between(0.7, 1))
		-- not between her and the camera
		if c.cf:PointToObjectSpace(out.Position).Z > 5 then
			continue
		end
		local floor = ground(c, out.Position)
		table.insert(streaks, {
			from = floor + UP * 14,
			to = floor + UP,
			colour = shine,
			wide = 0.5,
			swing = 0,
			nodes = 1,
			wait = i * 0.018,
		})
		later(c, i * 0.018, function()
			bomb(c, floor, 2.2 + turn * 0.25, colour, shine)
		end)
	end
	strings(streaks, 0.3, 0.16, 0.95)
end

-- one wheel of the arm while everything waits, and every note comes back to her
function melodin.crescendo(c: Context)
	local her = c.cf * CFrame.new(0, 4.6, 0)
	-- on through the last chord
	trace(c, 0.37, function()
		return c.hand("right").Position
	end, 1.5, AMBER, 0.24)
	local lines: { Line } = {}
	local count = few(c, 14)
	for i = 1, count do
		local out = her * CFrame.Angles(0, rad(i * 360 / count), 0) * CFrame.Angles(rad(between(-40, 30)), 0, 0)
		if c.cf:PointToObjectSpace(out * v3(0, 0, -9)).Z > 5 then
			continue
		end
		table.insert(lines, {
			from = out * v3(0, 0, -9),
			to = out * v3(0, 0, -1.4),
			colour = hue(i),
			swing = 0.3,
			wait = i * 0.01,
		})
	end
	strings(lines, 0.26, 0.12, 0.92)
	pulse(facing(her.Position), 5.5, 1, AMBER, 0.3, 0.3)
	gather(c, her.Position, 4.5, 22, 0.28, PINK)
end

-- she drops out of the air with the last chord in her hand
function melodin.plunge(c: Context)
	local lines: { Line } = {}
	for i = 1, few(c, 7) do
		local out = base(c) * CFrame.Angles(0, rad(i * 51), 0) * CFrame.new(0, 0, -between(1.4, 2.6))
		-- behind her they would cross her back
		if c.cf:PointToObjectSpace(out.Position).Z > 0.8 then
			continue
		end
		table.insert(lines, {
			from = out.Position + UP * between(9, 11),
			to = out.Position + UP * 0.6,
			up = out.RightVector,
			colour = hue(i),
			wide = 0.26,
			swing = 0.08,
			nodes = 1,
		})
	end
	strings(lines, 0.3, 0.11, 0.95)
end

-- the last chord comes down with her
function melodin.finale(c: Context)
	local middle, reach = area(c)
	local floor = base(c)
	local hand = c.hand("right").Position
	Fx.burstStar(hand + c.cf.LookVector, 7, SHELL, 0.08)
	pulse(facing(c.cf.Position), 2, 8, PINK, 0.36, 0.35)
	-- one ring from under her, and the one that shows how far it hits
	Fx.shock(c.floor, 9, HOT, 0.5)
	Fx.ring(middle.Position, reach, GOLD, 0.8)
	for i = 1, 2 do
		later(c, i * 0.09, function()
			ripple(middle.Position, reach * (1 - i * 0.22), if i == 1 then SHELL else PINK, 0.65, 0.3)
		end)
	end
	choir(c, c.floor + UP * 1.4, 16, 0.75, 0.16, 15, 1, 0.55)
	Fx.scorch(c.floor, 12, WINE, 1.4, 0.1)
	Fx.dust(c.floor, 14, PETAL, 1, few(c, 15))
	for i = 1, 6 do
		local turn = floor * CFrame.Angles(0, rad(i * 60 + between(-14, 14)), 0)
		crack(turn * CFrame.new(0, 0, -between(3, 4)), between(4.4, 6.2), between(1.8, 2.6), 1)
	end
	chips(c, floor, 14, 9, 1.1)
	sparks(floor * CFrame.new(0, 1, 0) * CFrame.Angles(rad(90), 0, 0), few(c, 26), 62, 65, AMBER, 0.75, 40)
	glow(c, c.floor + UP * 3, PINK, 13, 0.4)
	-- fountains of notes in two rounds, low enough to look over
	local count = few(c, 12)
	for i = 1, count do
		local far = reach * (if i % 2 == 0 then 0.42 else 0.76)
		later(c, far * 0.012, function()
			local at = ground(c, (middle * CFrame.Angles(0, rad(i * 360 / count), 0) * CFrame.new(0, 0, -far)).Position)
			ripple(at, 3.2, if i % 2 == 0 then PINK else AMBER, 0.4)
			Fx.dust(at, 3.6, PETAL, 0.6, few(c, 3))
			note(at, at + UP * between(3.5, 6.5), 1.7, tone(i), 0.9, true)
		end)
	end
	-- then the fist goes up to the sky, and what is left of the song drifts down
	later(c, 0.28, function()
		local fist = c.hand("right").Position + UP
		Fx.flare(fist, AMBER, 2.6, 0.45)
		pulse(facing(fist), 0.4, 3, AMBER, 0.5, 0.25)
		for i = 1, few(c, 6) do
			local out = middle * CFrame.Angles(0, rad(i * 60 + 20), 0) * CFrame.new(0, 7, -reach * between(0.3, 0.7))
			note(out.Position, out.Position - UP * 3.5, 0.9, tone(i), 1.1)
		end
	end)
end

---------------------------------------------------------------- the two blows of a jump

-- in the air: once for every hit of it
-- the strum throws the bowl ahead and the note leaves from its tip. The note itself is drawn by Bolts
function melodin.air1(c: Context)
	local tip = c.tip()
	local at = c.cf.Rotation + tip
	Fx.burstStar(tip + c.cf.LookVector * 0.5, 2.8, SHELL, 0.08)
	pulse(at, 0.5, 2.6, PINK, 0.26)
	later(c, 0.05, function()
		pulse(at * CFrame.new(0, 0, -2.6), 0.4, 1.7, AMBER, 0.24, 0.3)
	end)
	local lines: { Line } = {}
	for i = -1, 1 do
		table.insert(lines, {
			from = (at * CFrame.new(i * 0.25, 0, 1.4)).Position,
			to = (at * CFrame.new(i * 1.5, i * 0.25, -between(5, 6.5))).Position,
			colour = hue(i + 1),
			wide = if i == 0 then 0.36 else 0.24,
			swing = 0.4,
		})
	end
	strings(lines, 0.28, 0.06, 0.8)
	sparks(at, few(c, 7), 34, 16, PINK)
end

-- the fall that ends on the ground
-- the lute breaks on the stage: its strings snap up off the bowl and one ring of sound runs out along the floor
function melodin.air2(c: Context)
	local middle, reach = area(c)
	local place = ground(c, bowl(c))
	local at = c.cf.Rotation + place
	Fx.burstStar(place + UP * 0.8, 5.5, SHELL, 0.08)
	glow(c, place + UP * 2, PINK, 12, 0.25)
	for i, turn in { 8, 74, -66, 146, -138 } do
		local out = at * CFrame.Angles(0, rad(turn + between(-9, 9)), 0)
		local long = if i == 1 then 5 else between(2.8, 4)
		crack(out * CFrame.new(0, 0, -long * 0.42), long, between(1.5, 2.2), 0.8)
	end
	chips(c, at, 9, 5.5, 0.85)
	sparks(at * CFrame.new(0, 0.6, 0) * CFrame.Angles(rad(70), 0, 0), few(c, 14), 44, 46, AMBER, 0.65, 36)
	Fx.dust(place, 7, PETAL, 0.75, few(c, 9))

	-- snapped, so they whip about more than strings that were only plucked
	local lines: { Line } = {}
	for i = 1, 4 do
		local from = at * CFrame.new((i - 2.5) * 0.35, 0.5, between(-0.8, 0.8))
		table.insert(lines, {
			from = from.Position,
			to = (from * CFrame.new((i - 2.5) * 1.7, between(3.2, 5), -between(0.4, 1.8))).Position,
			up = c.cf.RightVector,
			colour = hue(i),
			wide = 0.26,
			swing = 0.8,
			nodes = 3,
			wait = i * 0.015,
		})
	end
	strings(lines, 0.42, 0.07, 0.5)

	-- the wave shows how far it hits; the thinner one behind it is the echo
	Fx.ring(middle.Position, reach, HOT, 0.5)
	later(c, 0.09, function()
		ripple(middle.Position, reach * 0.85, AMBER, 0.5, 0.35)
	end)
	-- notes hop up where the ring has just been, no two at the same distance
	local count = few(c, 8)
	for i = 1, count do
		local far = reach * between(0.5, 0.85)
		later(c, 0.04 + far * 0.012, function()
			local out = middle * CFrame.Angles(0, rad(i * 360 / count + between(-14, 14)), 0) * CFrame.new(0, 0, -far)
			local on = ground(c, out.Position)
			Fx.dust(on, 2.6, PETAL, 0.5, few(c, 3))
			note(on + UP * 0.4, on + UP * between(2.2, 3.8), between(0.85, 1.15), tone(i), 0.55, i % 2 == 0)
		end)
	end
end

return melodin
