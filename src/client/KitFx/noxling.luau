--!strict
-- the effects of the noxling kit. Data/Kits/noxling.luau names them (fx = "beckon") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: a harvest. Deep magical purple with one pale cutting edge, thorns instead of splinters, and what he takes is
-- drawn in: furrows run home, souls fly to the hook. Every cut is drawn from where the hook of the real scythe went
-- (reap), and where the hook is in the ground, the ground is torn open under it.
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local BladeTrail = require(Client:WaitForChild("BladeTrail"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local rgb = Color3.fromRGB
local VOID, INK = rgb(30, 8, 52), rgb(16, 9, 24)
-- darker than they look: neon in daylight comes out about twice as bright, and a real purple turns magenta
local GRAPE = rgb(84, 12, 116)
local ROYAL = rgb(110, 30, 165)
local BLOOM = rgb(196, 140, 210)
local DUSK = rgb(88, 74, 100)
local SLATE = Enum.Material.Slate
local UP = Vector3.yAxis
local rad = math.rad

local noxling = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- like task.delay, but in step with the lab's slow motion
local function after(c: Context, time: number, run: () -> ())
	task.delay(time / c.speed, run)
end

-- fewer loose pieces for somebody else's move
local function some(c: Context, count: number): number
	return if c.mine then count else math.ceil(count * 0.5)
end

-- an event comes before the body is posed for its frame. This waits for the pose, still in the same frame, so that the
-- hook is asked for where it is seen and not where it was
local function posed(c: Context, run: () -> ())
	RunService.PreRender:Once(function()
		if c.root.Parent then
			run()
		end
	end)
end

-- runs every frame for some seconds, then calls done once; kept: it goes on when the move is cut short
local function during(c: Context, seconds: number, run: (number) -> (), done: () -> (), kept: boolean?)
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
		passed += dt * c.speed
		if passed >= seconds or not c.root.Parent then
			stop()
		else
			run(passed)
		end
	end)
	if not kept then
		c.cleanup(stop)
	end
end

---------------------------------------------------------------- where the scythe is

-- the scythe as the fist holds it: -Z is up the haft, -Y the side the blade hangs on
local function scythe(c: Context): CFrame
	local strip = c.char:FindFirstChild("Blade")
	if strip and strip:IsA("BasePart") then
		-- the strip runs along the haft and ends where the haft does (Data/Looks), 4.6 from the fist
		return strip.CFrame * CFrame.new(0, 0.05, 4.6 - strip.Size.Z / 2)
	end
	return c.hand()
end

-- the point of the blade, the end of the haft it hangs from, and the other end
local POINT, HEEL, BUTT = Vector3.new(0, -3, -3.3), Vector3.new(0, 0, -4.6), Vector3.new(0, 0.2, 2.19)

local function hook(c: Context): Vector3
	return (scythe(c):PointToWorldSpace(POINT))
end

local function hooked(c: Context): () -> Vector3
	return function()
		return (scythe(c):PointToWorldSpace(Vector3.new(0, -1.6, -4.1)))
	end
end

-- the ground below a point, so nothing hangs over a slope
local function ground(c: Context, at: Vector3): Vector3
	local hit = workspace:Raycast(Vector3.new(at.X, c.floor.Y + 6, at.Z), UP * -14, Fx.groundOnly(c.char))
	return if hit then hit.Position else Vector3.new(at.X, c.floor.Y, at.Z)
end

-- the caster's facing, standing on the ground
local function base(c: Context): CFrame
	return c.cf.Rotation + c.floor
end

-- which way the blade is going
local function going(c: Context): Vector3
	return BladeTrail.way(c.char) or c.cf.LookVector
end

---------------------------------------------------------------- strokes

-- a stroke through any points: soft bands that lie side by side, thin at both ends. Its rows grow old and go out from the
-- beginning. at is the outer edge, across points outwards from the stroke
type Lane = { wide: number, clear: number, glow: number, colour: Color3, over: number }
type Row = { at: Vector3, across: Vector3, wide: number, show: number, age: number, fresh: boolean, loose: boolean }
type Stroke = {
	rows: { Row },
	life: number,
	-- the share of its life in which a row stands before it goes out
	hold: number,
	-- how fast it grows old
	pace: number,
	open: boolean,
	dirty: boolean,
}

local CUT: { Lane } = {
	{ wide = 1, clear = 0.42, glow = 0.1, colour = VOID, over = 0.1 },
	{ wide = 0.62, clear = 0.28, glow = 0.45, colour = ROYAL, over = 0.25 },
	{ wide = 0.17, clear = 0.02, glow = 0.8, colour = BLOOM, over = 0.4 },
}
-- the ground torn open: a dark ditch with a little light deep in it
local DITCH: { Lane } = {
	{ wide = 1, clear = 0.08, glow = 0, colour = INK, over = 0.1 },
	{ wide = 0.34, clear = 0.25, glow = 0.45, colour = ROYAL, over = 0.2 },
}
-- the brush fades out at both sides, so a stroke is laid on wider than it looks
local SOFT, ROWS = 1.4, 42

local function stroke(c: Context, lanes: { Lane }, life: number, hold: number): Stroke
	local holder = Fx.neon(Vector3.one * 0.05, CFrame.identity, VOID)
	holder.Transparency, holder.Name = 1, "Reap"
	local s: Stroke = { rows = {}, life = life, hold = hold, pace = 1, open = true, dirty = true }
	local joints: { { Attachment } } = {}
	local beams: { { Beam } } = {}
	for i in lanes do
		joints[i], beams[i] = {}, {}
	end

	local function grow(count: number)
		for i, lane in lanes do
			for k = #joints[i] + 1, count do
				local at = Instance.new("Attachment")
				at.Parent = holder
				joints[i][k] = at
				if k > 1 then
					local beam = Instance.new("Beam")
					beam.Attachment0, beam.Attachment1 = joints[i][k - 1], at
					beam.FaceCamera, beam.Segments = false, 4
					beam.LightInfluence, beam.LightEmission = if lane.glow > 0 then 0 else 0.5, lane.glow
					beam.Color, beam.ZOffset = ColorSequence.new(lane.colour), lane.over
					beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
					beam.Parent = holder
					beams[i][k - 1] = beam
				end
			end
		end
	end

	local function draw()
		local rows = s.rows
		local count = #rows
		grow(count)
		for i, lane in lanes do
			local places, widths, sees = {}, {}, {}
			for k, row in rows do
				local old = math.clamp((row.age / s.life - s.hold) / (1 - s.hold), 0, 1)
				local ends = math.min(1, 0.12 + (count - k) / 3, 0.3 + (k - 1) / 3)
				widths[k] = row.wide * lane.wide * SOFT * ends * (1 - 0.65 * old)
				places[k] = row.at - row.across * widths[k] / 2
				sees[k] = 1 - (1 - lane.clear) * (1 - old ^ 0.8) * row.show
			end
			for k = 1, count do
				local along = places[math.min(k + 1, count)] - places[math.max(k - 1, 1)]
				local across = rows[k].across
				along -= across * along:Dot(across)
				if along.Magnitude > 1e-3 then
					joints[i][k].CFrame = CFrame.fromMatrix(places[k], along.Unit, across)
				end
			end
			for k, beam in beams[i] do
				local on = k < count and not rows[k + 1].fresh and math.min(sees[k], sees[k + 1]) < 0.99
				beam.Enabled = on
				if on then
					local curve = (places[k + 1] - places[k]).Magnitude / 3
					beam.CurveSize0, beam.CurveSize1 = curve, curve
					beam.Width0, beam.Width1 = widths[k], widths[k + 1]
					beam.Transparency = NumberSequence.new(sees[k], sees[k + 1])
				end
			end
		end
	end

	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		local rows = s.rows
		for _, row in rows do
			row.age += dt * c.speed * s.pace
			if row.age > s.life * s.hold then
				s.dirty = true
			end
		end
		while rows[1] and rows[1].age >= s.life do
			table.remove(rows, 1)
			s.dirty = true
		end
		if not c.root.Parent or (#rows == 0 and not s.open) then
			link:Disconnect()
			holder:Destroy()
			return
		end
		-- a line that only lies there costs nothing
		if s.dirty then
			s.dirty = false
			draw()
		end
	end)
	return s
end

-- fresh: it does not hang together with the row before. A row close to the last one takes its place
local function lay(s: Stroke, at: Vector3, across: Vector3, wide: number, show: number?, fresh: boolean?, near: number?)
	local rows = s.rows
	local last = rows[#rows]
	local begins = fresh == true or last == nil
	if last and last.loose and not begins then
		begins = last.fresh
		table.remove(rows)
	end
	local kept = rows[#rows]
	local loose = kept ~= nil and not begins and (kept.at - at).Magnitude < (near or 1.3)
	table.insert(rows, {
		at = at,
		across = across,
		wide = wide,
		show = show or 1,
		age = 0,
		fresh = begins,
		loose = loose,
	})
	if #rows > ROWS then
		table.remove(rows, 1)
	end
	s.dirty = true
end

-- lets go of a stroke that was waiting: all of it goes out in so many seconds
local function release(s: Stroke, time: number)
	s.open = false
	for _, row in s.rows do
		row.age = math.max(row.age, s.life * s.hold)
	end
	s.pace = s.life * (1 - s.hold) / time
end

---------------------------------------------------------------- stuff

type Burst = {
	texture: string?,
	colour: ColorSequence?,
	size: NumberSequence,
	life: number,
	speed: number,
	spread: number,
	pull: number?,
	drag: number?,
	-- how wide the ball is it falls into, for grains that are drawn inwards
	inward: number?,
}

local MOTE = ColorSequence.new({
	ColorSequenceKeypoint.new(0, rgb(232, 206, 244)),
	ColorSequenceKeypoint.new(0.3, BLOOM),
	ColorSequenceKeypoint.new(1, ROYAL),
})

local function labSpeed(): number
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

local function hidden(at: CFrame, size: number?): Part
	local p = Fx.neon(Vector3.one * (size or 0.2), at, VOID)
	p.Transparency = 1
	return p
end

-- slivers of light that fly along -Z of at
local function burst(at: CFrame, count: number, b: Burst)
	local anchor = hidden(at, b.inward)
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color, e.Size = b.texture or Fx.TEX.spark, b.colour or MOTE, b.size
	e.LightEmission, e.LightInfluence = 0.7, 0
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.05),
		NumberSequenceKeypoint.new(0.6, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(b.life * 0.5, b.life)
	e.Speed = NumberRange.new(b.speed * 0.35, b.speed)
	e.SpreadAngle = Vector2.new(b.spread, b.spread)
	e.Acceleration, e.Drag = UP * (b.pull or 0), b.drag or 0
	e.EmissionDirection = Enum.NormalId.Front
	e.Orientation, e.Squash = Enum.ParticleOrientation.VelocityParallel, NumberSequence.new(1.7)
	if b.inward then
		e.Shape, e.ShapeInOut = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeInOut.Inward
		e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	end
	local pace = labSpeed()
	e.TimeScale, e.Rate = pace, 0
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, b.life / pace + 0.1)
end

local function slivers(c: Context, at: CFrame, count: number, speed: number, spread: number, size: number?)
	burst(at, some(c, count), {
		size = NumberSequence.new((size or 1) * 0.55, 0.05),
		life = 0.42,
		speed = speed,
		spread = spread,
		pull = -26,
		drag = 2,
	})
end

-- what hangs in the air round a place falls into it
local function drawn(c: Context, at: Vector3, count: number, width: number, time: number)
	burst(CFrame.new(at), some(c, count), {
		size = NumberSequence.new(0.12, 0.5),
		life = time,
		speed = width * 0.5 / time,
		spread = 0,
		inward = width,
	})
end

-- one short light, small enough to stay where the blow was
local function lamp(c: Context, at: Vector3, range: number, time: number)
	if not c.mine then
		return
	end
	local anchor = hidden(CFrame.new(at))
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = ROYAL, math.min(range, 13), 2
	light.Parent = anchor
	TweenService:Create(light, TweenInfo.new(time / c.speed), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time / c.speed)
end

-- a mark in the ground: black, with a light in it that goes out first
local function scar(at: Vector3, size: number, stay: number)
	Fx.scorch(at, size, INK, stay)
	Fx.scorch(at + UP * 0.03, size * 0.6, GRAPE, stay * 0.5, 0.55)
end

-- lumps of earth thrown up in a curve, all of them moved by one loop
local function clods(c: Context, at: Vector3, count: number, far: number, high: number, size: number, way: Vector3?)
	local lumps: { { p: BasePart, out: Vector3, high: number, spin: Vector3, from: Vector3 } } = {}
	local n = some(c, count)
	for i = 1, n do
		local turn = CFrame.Angles(0, (i + between(-0.35, 0.35)) * 6.28 / n, 0).LookVector
		local out = turn * far * between(0.4, 1)
		if way then
			out = out * 0.45 + way * far * between(0.5, 1)
		end
		local big = size * between(0.45, 1)
		local from = at + turn * size * 0.6
		local scale = Vector3.new(big, big * between(0.6, 1), big * between(0.7, 1.2))
		local p = Fx.mesh("fx_boulder", CFrame.new(from), scale, if i % 3 == 0 then VOID else rgb(62, 54, 68), SLATE)
		if p then
			local spin = Vector3.new(between(-1, 1), between(-1, 1), 0.3).Unit
			table.insert(lumps, { p = p, out = out, high = high * between(0.5, 1), spin = spin, from = from })
		end
	end
	local time = 0.6
	during(c, time, function(t)
		local x = t / time
		for _, l in lumps do
			local place = l.from + l.out * x + UP * (4 * l.high * x * (1 - x))
			l.p:PivotTo(CFrame.new(place) * CFrame.fromAxisAngle(l.spin, t * 11))
			l.p.Transparency = math.max(0, (x - 0.8) * 5)
		end
	end, function()
		for _, l in lumps do
			l.p:Destroy()
		end
	end, true)
end

-- the hook in the ground: a splinter of light for three frames, then earth, and the scar stays
local function split(c: Context, at: Vector3, size: number, way: Vector3?)
	Fx.burstStar(at + UP * size * 0.16, size * 0.95, BLOOM, 0.1)
	scar(at, size * 1.25, 0.7 + size * 0.12)
	Fx.dust(at, size * 1.1, DUSK, 0.7, some(c, 8))
	clods(c, at, math.ceil(size * 0.9), size * 0.8, size * 0.55, 0.3 + size * 0.06, way)
end

-- a soul: a pale drop with a tail that swings out and comes to where `to` is by then
local function soul(c: Context, from: Vector3, to: () -> Vector3, time: number, swing: Vector3, size: number?)
	local big = size or 1
	local head = Fx.neon(Vector3.one * 0.26 * big, CFrame.new(from), BLOOM, Enum.PartType.Ball)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Position, b.Position = UP * 0.16 * big, UP * -0.16 * big
	a.Parent, b.Parent = head, head
	local tail = Instance.new("Trail")
	tail.Attachment0, tail.Attachment1 = a, b
	tail.FaceCamera, tail.LightEmission, tail.LightInfluence = true, 0.6, 0
	tail.Color = ColorSequence.new(BLOOM, ROYAL)
	tail.Transparency = NumberSequence.new(0.15, 1)
	tail.WidthScale = NumberSequence.new(1, 0)
	tail.Lifetime = 0.17 / c.speed
	tail.Parent = head
	during(c, time, function(t)
		local x = t / time
		-- slow to leave, quick to arrive
		x = x * x * (1.6 - 0.6 * x)
		head.CFrame = CFrame.new(from:Lerp(to(), x) + swing * math.sin(x * math.pi))
	end, function()
		Fx.fade(head, 0.17, { Size = Vector3.one * 0.05 })
	end)
end

-- a thorn that shoots out of its root, stands, and draws back into it
local function thorn(c: Context, root: CFrame, height: number, wide: number, stay: number, lit: boolean?)
	local colour, material = if lit then GRAPE else VOID, if lit then nil else SLATE
	local p = Fx.mesh("fx_thorn", root, Vector3.new(wide * 0.6, 0.2, wide * 0.6), colour, material)
	if not p then
		return
	end
	local cf, size = Fx.fit("fx_thorn", root, Vector3.new(wide, height / 1.35, wide * between(0.75, 1.1)))
	TweenService:Create(
		p,
		TweenInfo.new(0.08 / c.speed, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ CFrame = cf, Size = size }
	):Play()
	after(c, 0.08 + stay, function()
		Fx.morph(p, "fx_thorn", root * CFrame.new(0, -0.4, 0), Vector3.new(wide * 0.3, height * 0.4, wide * 0.3), 0.26)
	end)
end

-- briar: one long thorn and one or two that lag behind it, none like the other. They lean the way of lean
local function briar(c: Context, at: Vector3, lean: Vector3, height: number, stay: number)
	local flat = Vector3.new(lean.X, 0, lean.Z)
	local face = if flat.Magnitude > 0.1 then CFrame.lookAlong(at, flat) else CFrame.new(at)
	scar(at, height * 0.75, stay + 0.4)
	for i = 1, if c.mine then math.random(2, 3) else 1 do
		local small = if i == 1 then 1 else between(0.35, 0.65)
		local aside = if i == 1 then 0 else between(0.35, 0.8) * (if i == 2 then 1 else -1)
		local root = face
			* CFrame.new(aside, -0.25, between(-0.3, 0.3))
			* CFrame.Angles(rad(-between(12, 34)), rad(between(-25, 25)), rad(-aside * between(18, 40)))
		after(c, if i == 1 then 0 else between(0.01, 0.05), function()
			thorn(c, root, height * small * between(0.9, 1.1), (0.45 + height * 0.26) * small, stay, i == 2)
		end)
	end
end

-- a rim that falls shut over the ground: everything inside belongs to him
local function closing(at: Vector3, radius: number, time: number, width: number?)
	Fx.halo(CFrame.new(at + UP * 0.35), radius * 0.3, width or 1.3, ROYAL, time, 1 / 0.3)
end

---------------------------------------------------------------- the cut

type Reap = { cut: Stroke, open: boolean }
local reaps: { [Model]: Reap } = setmetatable({}, { __mode = "k" }) :: any

local function rest(char: Model)
	local r = reaps[char]
	if r then
		reaps[char] = nil
		r.open, r.cut.open = false, false
	end
end

-- follows the hook until rest: a crescent on its way through the air, a ditch where it goes through the ground.
-- slow: the blade is drawn even when it moves slowly
local function reap(c: Context, life: number, slow: boolean?): Reap
	rest(c.char)
	local cut = stroke(c, if c.mine then CUT else { CUT[2], CUT[3] }, life, 0.3)
	local ditch: Stroke? = nil
	local r: Reap = { cut = cut, open = true }
	reaps[c.char] = r
	c.cleanup(function()
		if reaps[c.char] == r then
			rest(c.char)
		end
	end)

	local before: CFrame? = nil
	local fresh, buried = true, false
	local still, spill = 0, 0
	local side = c.cf.RightVector
	local low = c.floor.Y

	-- the hook or the end of the haft in the ground
	local function tear(at: CFrame, way: Vector3)
		local a, b = at:PointToWorldSpace(POINT), at:PointToWorldSpace(HEEL)
		local deep = if a.Y < b.Y then a else b
		local flat = Vector3.new(way.X, 0, way.Z)
		if deep.Y > low + 0.45 or flat.Magnitude < 0.35 then
			buried = buried and deep.Y <= low + 0.45
			return
		end
		local d = ditch or stroke(c, DITCH, 0.95, 0.45)
		ditch = d
		local place = Vector3.new(deep.X, low + 0.09, deep.Z)
		lay(d, place, flat.Unit:Cross(UP), 1.15, 1, not buried, 0.9)
		buried = true
		spill += way.Magnitude
		if spill > (if c.mine then 1.6 else 3.2) then
			spill = 0
			Fx.dust(place, 2, DUSK, 0.5, 2)
			slivers(c, CFrame.lookAlong(place, flat.Unit * 0.8 + UP), 3, 26, 22, 0.8)
		end
	end

	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		if not r.open or not c.root.Parent then
			link:Disconnect()
			if ditch then
				ditch.open = false
			end
			return
		end
		local now = scythe(c)
		local last = before
		before = now
		if not last then
			return
		end
		local from, to = last:PointToWorldSpace(POINT), now:PointToWorldSpace(POINT)
		local gone = (to - from).Magnitude
		local speed = gone / math.max(dt * c.speed, 1e-3)
		local least = if slow then 6 else 22
		local show = math.clamp((speed - least) / (if slow then 8 else 26), 0, 1)
		if show <= 0.05 or gone > 30 then
			-- while the blow stands still the cut stands with it, for a moment
			still += dt * c.speed
			cut.pace = if still < 0.14 then 0.4 else 1
			fresh = true
			return
		end
		still, cut.pace = 0, 1
		-- the blade turns up to a quarter round in one frame: what it went through in between is drawn as well
		local turned = math.deg(last.LookVector:Angle(now.LookVector))
		local steps = math.clamp(math.ceil(math.max(turned / 11, gone / 1.6)), 1, 14)
		local spot, at = from, last
		local camera = workspace.CurrentCamera
		local eye = if camera then camera.CFrame.Position else c.root.Position + UP * 6
		for i = 1, steps do
			local here = last:Lerp(now, i / steps)
			local point = here:PointToWorldSpace(POINT)
			local way = point - spot
			if way.Magnitude > 0.05 then
				local along = way.Unit
				local haft, edge = here.LookVector, -here.UpVector
				local across = haft - along * haft:Dot(along)
				local wide = 2.1
				if across.Magnitude < 0.45 then
					-- pulled along the haft: the whole length of the blade goes through
					across, wide = edge - along * edge:Dot(along), 2.6
				end
				if across.Magnitude > 0.05 then
					across = across.Unit
					-- leaned over, or a cut seen along its plane is only a line: a level one upwards, a steep one
					-- towards the eye
					local over, broad = along:Cross(across), along:Cross(eye - point)
					local level = math.clamp((math.abs(over.Y) - 0.5) / 0.3, 0, 1)
					broad = if broad.Magnitude > 0.1 then broad.Unit else across
					if broad:Dot(across + (UP + side * 0.4) * 0.6) < 0 then
						broad = -broad
					end
					over *= if over.Y < 0 then -1 else 1
					across = (across * 0.8 + (over * level + broad * (1 - level)) * 0.6).Unit
					lay(cut, point, across, wide, show, fresh)
					fresh = false
				end
				tear(here, here:PointToWorldSpace(HEEL):Lerp(point, 0.5) - at:PointToWorldSpace(HEEL):Lerp(spot, 0.5))
			end
			spot, at = point, here
		end
	end)
	return r
end

function noxling.reap(c: Context)
	reap(c, if c.move.finisher then 0.27 else 0.23)
end

function noxling.rest(c: Context)
	rest(c.char)
end

-- the point goes through somebody: a splinter of light beside him, and slivers that fly on with the blade
local function bite(c: Context, size: number, count: number): Vector3
	local at, way = hook(c), going(c)
	Fx.burstStar(at, size, BLOOM, 0.1)
	slivers(c, CFrame.lookAlong(at, way), count, 46, 17, size * 0.32)
	lamp(c, at, 6 + size, 0.18)
	return at
end

-- the hook goes in and pulls: a small closing crescent, and slivers that come back to him with it
function noxling.impact(at: Vector3, from: Vector3, heavy: boolean)
	local flat = Vector3.new(at.X - from.X, 0, at.Z - from.Z)
	local look = if flat.Magnitude > 0.1 then CFrame.lookAlong(at, flat) else CFrame.new(at)
	local near = look * CFrame.new(0, between(0, 0.6), 1.1)
	local size = if heavy then 1.45 else 1
	local lean = between(20, 60) * (if math.random() < 0.5 then 1 else -1)
	Fx.burstStar(near.Position, 2.7 * size, BLOOM, 0.1)
	Fx.slash(near * CFrame.Angles(0, 0, rad(lean)) * CFrame.Angles(rad(68), 0, 0), {
		radius = size * 1.9,
		width = size * 0.75,
		from = 100,
		to = -85,
		deep = VOID,
		body = ROYAL,
		edge = BLOOM,
		time = 0.26,
		stay = 0.05,
		grow = -0.4,
	})
	burst(near * CFrame.Angles(rad(24), rad(180), 0), if heavy then 14 else 8, {
		size = NumberSequence.new(0.42 * size, 0.04),
		life = 0.4,
		speed = 24 * size,
		spread = 34,
		pull = -34,
		drag = 2.5,
	})
	if heavy then
		Fx.wisps(at, GRAPE, 2, 1.3, 3)
	end
end

---------------------------------------------------------------- the combo

-- what he called comes: small souls drift from both sides to the hook while it cuts
function noxling.beckon(c: Context)
	posed(c, function()
		local at = bite(c, 3.4, 16)
		Fx.dust(ground(c, at), 3, DUSK, 0.5, some(c, 4))
	end)
	for i, x in { -5.5, 5, -2.5 } do
		if i <= some(c, 3) then
			local from = (c.cf * CFrame.new(x, between(-0.6, 1.4), -8.5)).Position
			soul(c, from, hooked(c), 0.2 + 0.05 * i, UP * 1.3, 0.8)
		end
	end
end

-- the scythe comes up out of the ground on his left and the briar stands up behind it, higher and higher to the right
function noxling.exhume(c: Context)
	posed(c, function()
		bite(c, 3.6, 18)
	end)
	local floor = base(c)
	clods(c, (floor * CFrame.new(-3.6, 0.2, -4.6)).Position, 6, 5, 3.6, 0.75, c.cf.RightVector * 0.8 + UP * 0.2)
	local count = some(c, 6)
	for i = 1, count do
		local x = (i - 1) / math.max(count - 1, 1)
		after(c, 0.015 * i, function()
			local turn = floor * CFrame.Angles(0, rad(52 - 104 * x + between(-6, 6)), 0)
			local at = ground(c, (turn * CFrame.new(0, 0, -between(6, 8.4))).Position)
			briar(c, at, c.cf.RightVector + c.cf.LookVector * 0.4, 1.3 + 1.5 * x + between(-0.2, 0.4), 0.14)
		end)
	end
end

-- four more furrows run home beside the one the blade tears
function noxling.tear(c: Context)
	local lines: { { s: Stroke, x: number, late: number } } = {}
	for _, x in if c.mine then { -4.4, -2.1, 2, 4.2 } else { -3, 3 } do
		table.insert(lines, { s = stroke(c, DITCH, 0.7, 0.35), x = x, late = between(0.2, 1.4) })
	end
	local floor = base(c)
	local across = c.cf.RightVector
	during(c, 0.13, function()
		local at = floor:PointToObjectSpace(hook(c))
		for _, line in lines do
			-- they come together towards him
			local z = math.min(at.Z - line.late, -1.6)
			local x = at.X * 0.5 + line.x * (0.45 + 0.07 * -z)
			lay(line.s, (floor * CFrame.new(x, 0.1, z)).Position, across, 0.8, 1, false, 0.8)
		end
	end, function()
		for _, line in lines do
			line.s.open = false
		end
	end)
end

function noxling.harrow(c: Context)
	if c.index == 1 then
		-- over the head and straight down, and the point in the ground
		posed(c, function()
			local at = ground(c, hook(c))
			split(c, at, 5)
			for i = 1, some(c, 4) do
				local out = CFrame.Angles(0, rad(i * 90 + between(5, 50)), 0).LookVector
				briar(c, ground(c, at + out * between(1.6, 3.2)), out, between(1.1, 2.2), 0.12)
			end
			lamp(c, at + UP, 10, 0.2)
		end)
		return
	end
	-- torn home: the hook stops beside his hip and what it took comes after it
	posed(c, function()
		local at = ground(c, hook(c))
		Fx.burstStar(at + UP * 0.8, 3, BLOOM, 0.1)
		Fx.dust(at, 4.4, DUSK, 0.6, some(c, 7))
		clods(c, at + c.cf.LookVector * 1.5, 4, 3.4, 2.4, 0.6, -c.cf.LookVector)
	end)
	for i = 1, some(c, 9) do
		local from = c.cf * CFrame.new(between(-4.5, 4.5), between(-2.4, -0.6), -between(5, 11))
		burst(from * CFrame.Angles(rad(8), rad(180), 0), 2, {
			size = NumberSequence.new(if i % 2 == 0 then 0.6 else 0.4, 0.05),
			life = 0.3,
			speed = 34,
			spread = 8,
		})
	end
end

-- once round at the height of a neck: the ribbon is the ring. The street's dust turns with him and falls in
function noxling.widow(c: Context)
	local reach = c.move.range * (1 + c.reach)
	posed(c, function()
		bite(c, 4, 22)
	end)
	closing(c.floor, reach, 0.3)
	drawn(c, c.cf.Position, 26, reach * 1.8, 0.3)
	Fx.dust(c.floor, 8, DUSK, 0.7, some(c, 9))
end

-- while it hangs over him the dead of the street come to look
function noxling.toll(c: Context)
	for i = 1, some(c, 6) do
		after(c, 0.035 * i, function()
			local side = if i % 2 == 0 then 1 else -1
			local from = (base(c) * CFrame.new(side * between(3.5, 6), 0.4, -between(1, 4))).Position
			soul(c, from, hooked(c), 0.3, UP + c.cf.RightVector * side * 1.5)
		end)
	end
end

-- from high on the right to low on the left, and the point goes through the ground there
function noxling.rites(c: Context)
	posed(c, function()
		local at = ground(c, hook(c))
		split(c, at, 7.5, -c.cf.RightVector * 0.6)
		slivers(c, CFrame.lookAlong(at + UP, going(c) + UP * 0.9), 26, 58, 26, 1.3)
		lamp(c, at + UP * 2, 13, 0.25)
		-- the briar follows the furrow round to his left, and a little to the right, where he does not hide it
		local floor = base(c)
		local count = some(c, 7)
		for i = 1, count do
			after(c, 0.02 * i, function()
				local turn = floor * CFrame.Angles(0, rad(-34 + 104 * (i - 1) / math.max(count - 1, 1)), 0)
				local root = ground(c, (turn * CFrame.new(between(-0.6, 0.6), 0, -between(8.6, 11.4))).Position)
				briar(c, root, floor.Position - root, between(1.8, 3.4), 0.24)
			end)
		end
	end)
	after(c, 0.08, function()
		Fx.plume((base(c) * CFrame.new(-2.5, 0, -7)).Position, 3.6, DUSK, 0.9, some(c, 4), 5)
	end)
end

---------------------------------------------------------------- Q: widow's crescent

-- the edge comes off where the hook is and flies on at the height it was cut at
function noxling.crescent(c: Context)
	local shape = c.move.shape
	local far = (if shape and shape.kind == "line" then shape.front else c.move.range) * (1 + c.reach)
	local time, radius = 0.3, 6.4
	posed(c, function()
		bite(c, 4, 20)
	end)
	local height = c.cf:PointToObjectSpace(hook(c)).Y
	local from = c.cf * CFrame.new(0, math.clamp(height, -1.4, 0.4), -2.6) * CFrame.Angles(0, 0, rad(5))
	local way = c.cf.LookVector
	-- the second one is the breath behind the first
	for i, look in { { 1, 1.9, 0, 0.5 }, { 0.84, 2.6, 0.45, 0.2 } } do
		local wide, late = look[1], (i - 1) * 2.2
		Fx.slash(from * CFrame.new(0, 0, late), {
			radius = radius * wide,
			width = look[2],
			from = 95,
			to = -95,
			deep = VOID,
			body = if i == 1 then ROYAL else GRAPE,
			edge = if i == 1 then BLOOM else ROYAL,
			time = time + 0.14,
			stay = time - 0.05,
			glow = look[4],
			clear = look[3],
			lean = 40,
			grow = 0.12,
			travel = way * (far - 3.4 - radius) * (time + 0.14) / time,
		})
	end
	-- it ploughs the ground under it, and the poison it drips stands up as briar on both sides of its way
	local floor = base(c)
	local lines = { stroke(c, DITCH, 0.75, 0.3), stroke(c, DITCH, 0.75, 0.3) }
	local across, shed = c.cf.RightVector, 0
	during(c, time, function(t)
		local z = 4 + (far - 6) * t / time
		for i, line in lines do
			local x = (if i == 1 then -1 else 1) * (4.2 + 0.7 * math.sin(z * 0.8 + i * 2))
			lay(line, ground(c, (floor * CFrame.new(x, 0, -z)).Position) + UP * 0.09, across, 0.9, 1, false, 2)
		end
		if z > shed then
			shed = z + (if c.mine then 4.5 else 9)
			local side = if math.floor(z / 4.5) % 2 == 0 then 1 else -1
			local at = ground(c, (floor * CFrame.new(side * between(3.8, 6), 0, -z)).Position)
			briar(c, at, way + c.cf.RightVector * side * 0.6, between(1.3, 2.6), 0.2)
			Fx.dust(at, 2.6, DUSK, 0.5, 3)
			slivers(c, from.Rotation + from.Position + way * z, 4, 30, 70)
		end
	end, function()
		for _, line in lines do
			line.open = false
		end
	end, true)
end

---------------------------------------------------------------- E: gravepull

-- a hand out of the grave: a wrist, four fingers and a thumb, no two hands alike. open 1 is spread, 0 is a fist
local function hand(at: CFrame, size: number): ((CFrame, number) -> (), (number) -> ())
	local parts: { { p: MeshPart, name: string, scale: Vector3, place: (number) -> CFrame } } = {}
	local function add(name: string, scale: Vector3, colour: Color3, place: (number) -> CFrame)
		local p = Fx.mesh(name, at, scale * size, colour, SLATE)
		if p then
			table.insert(parts, { p = p, name = name, scale = scale * size, place = place })
		end
	end
	add("fx_shard", Vector3.new(1.5, 1.5, 1.2), VOID, function()
		return CFrame.identity
	end)
	for i = 1, 4 do
		local x = (i - 2.5) * 0.24
		local long = (if i == 1 or i == 4 then 0.85 else 1.05) * between(0.85, 1.15)
		local crook = between(-14, 14)
		add("fx_thorn", Vector3.new(0.42, long, 0.42), if i % 2 == 0 then rgb(58, 20, 88) else VOID, function(open)
			return CFrame.new(x * size, 1.5 * size, 0)
				* CFrame.Angles(rad(-95 + 80 * open + crook * open), 0, rad(-x * 70 * open))
		end)
	end
	add("fx_thorn", Vector3.new(0.45, 0.7, 0.45), VOID, function(open)
		return CFrame.new(0.4 * size, size, 0) * CFrame.Angles(rad(-50 + 40 * open), 0, rad(-25 - 35 * open))
	end)
	local function place(cf: CFrame, open: number)
		for _, part in parts do
			part.p.CFrame = Fx.fit(part.name, cf * part.place(open), part.scale)
		end
	end
	local function gone(time: number)
		for _, part in parts do
			Fx.fade(part.p, time, { Size = part.p.Size * 0.3 })
		end
	end
	place(at, 1)
	return place, gone
end

type Grave = { at: CFrame, place: (CFrame, number) -> (), gone: (number) -> () }
local graves: { [Model]: { Grave } } = setmetatable({}, { __mode = "k" }) :: any

local function fill(c: Context)
	for _, g in graves[c.char] or {} do
		g.gone(0.2)
	end
	graves[c.char] = nil
end

-- the butt of the scythe knocks on the ground
function noxling.knock(c: Context)
	posed(c, function()
		local at = ground(c, scythe(c):PointToWorldSpace(BUTT))
		scar(at, 2.6, 0.8)
		Fx.dust(at, 3, DUSK, 0.5, some(c, 5))
		closing(at, 5, 0.3, 0.6)
	end)
end

-- as his claw comes up theirs do, all round, reaching over the middle
function noxling.hands(c: Context)
	fill(c)
	local mine: { Grave } = {}
	graves[c.char] = mine
	local reach = c.move.range * (1 + c.reach)
	local count = some(c, 8)
	-- the rim of what they can reach
	Fx.wave(c.floor, reach * 0.97, VOID, GRAPE, ROYAL, 0.42)
	for i = 1, count do
		-- none straight behind him, that is where the camera is
		local angle = -128 + 256 * (i - 1) / math.max(count - 1, 1) + between(-7, 7)
		local turn = base(c) * CFrame.Angles(0, rad(angle), 0)
		local far = (if i % 2 == 0 then between(0.44, 0.54) else between(0.72, 0.84)) * reach
		local spot = ground(c, (turn * CFrame.new(0, 0, -far)).Position)
		local root = turn.Rotation * CFrame.Angles(0, rad(180 + between(-18, 18)), rad(between(-9, 9))) + spot
		local place, gone = hand(root * CFrame.new(0, -4, 0), between(1.35, 2.15))
		table.insert(mine, { at = root, place = place, gone = gone })
		local late = 0.02 * (i % 4)
		during(c, 0.2 + late, function(t)
			local x = math.clamp((t - late) / 0.18, 0, 1)
			x = 1 - (1 - x) ^ 3
			place(root * CFrame.new(0, -4 + 3.7 * x, 0) * CFrame.Angles(rad(-14 * x), 0, 0), 0.3 + 0.7 * x)
		end, function() end)
		after(c, late, function()
			scar(spot, 3.4, 1)
			Fx.dust(spot, 3, DUSK, 0.6, some(c, 4))
			if c.mine then
				clods(c, spot, 2, 1.8, 2.4, 0.5)
			end
		end)
	end
	posed(c, function()
		local palm = c.hand("left").Position
		Fx.burstStar(palm, 2.4, BLOOM, 0.1)
		slivers(c, CFrame.lookAlong(palm, UP), 10, 24, 30)
	end)
	c.cleanup(function()
		if graves[c.char] == mine then
			fill(c)
		end
	end)
end

-- he makes a fist and so do they, and the ground goes with them
function noxling.drag(c: Context)
	local mine = graves[c.char] or {}
	graves[c.char] = nil
	local floor = c.floor
	for i, g in mine do
		local from = g.at
		local home = floor + (from.Position - floor).Unit * 3.6
		local to = from.Rotation + home
		local furrow = stroke(c, DITCH, 0.75, 0.35)
		local across = from.RightVector
		during(c, 0.2, function(t)
			local x = t / 0.2
			local now = from:Lerp(to, x * x)
			g.place(now * CFrame.new(0, -0.3 - 1.4 * x, 0) * CFrame.Angles(rad(-14 - 34 * x), 0, 0), 1 - x)
			lay(furrow, now.Position + UP * 0.09, across, 1.3, 1, false, 1.4)
		end, function()
			g.gone(0.18)
			furrow.open = false
			if i % 2 == 0 then
				Fx.dust(home, 2.6, DUSK, 0.5, 3)
			end
		end, true)
	end
	posed(c, function()
		local at = ground(c, hook(c))
		split(c, at, 6.5, -c.cf.LookVector * 0.5)
		slivers(c, CFrame.lookAlong(at + UP * 0.6, UP * 1.1 - c.cf.LookVector), 22, 48, 34, 1.2)
		lamp(c, at + UP * 1.5, 12, 0.22)
	end)
	closing(floor, c.move.range * (1 + c.reach), 0.3, 1.7)
	drawn(c, floor + UP * 1.2, 24, 15, 0.26)
end

---------------------------------------------------------------- R: withering hex

-- the edge of the hex or of the eclipse, one per caster: it lies there until the blow lands
local rims: { [Model]: Stroke } = setmetatable({}, { __mode = "k" }) :: any

local function rim(c: Context): Stroke
	local old = rims[c.char]
	if old then
		release(old, 0.2)
	end
	local s = stroke(c, DITCH, 4, 0.7)
	rims[c.char] = s
	c.cleanup(function()
		if rims[c.char] == s then
			rims[c.char] = nil
			release(s, 0.3)
		end
	end)
	return s
end

local function lift(c: Context, time: number)
	local s = rims[c.char]
	if s then
		rims[c.char] = nil
		release(s, time)
	end
end

-- a place on a circle over the ground, and which way is out
local function round(c: Context, middle: CFrame, angle: number, radius: number): (Vector3, Vector3)
	local out = (middle * CFrame.Angles(0, angle, 0)).LookVector
	return ground(c, middle.Position + out * radius) + UP * 0.1, out
end

-- the haft goes in
function noxling.stake(c: Context)
	posed(c, function()
		local at = ground(c, scythe(c):PointToWorldSpace(BUTT))
		split(c, at, 4.4)
		for i = 1, 3 do
			local out = CFrame.Angles(0, rad(i * 120 + between(0, 60)), 0).LookVector
			briar(c, at + out * between(1, 1.7), out, between(0.8, 1.4), 0.5)
		end
	end)
end

-- his claw opens the floor as he goes round, and far out the edge of the hex is drawn by the same hand
function noxling.scratch(c: Context)
	local claw = stroke(c, DITCH, 1, 0.5)
	local edge = rim(c)
	local pole = ground(c, scythe(c):PointToWorldSpace(BUTT))
	local middle = base(c)
	local reach = c.move.range * (1 + c.reach)
	local function where(): (Vector3, number)
		local at = c.hand("left").Position
		local seen = middle:VectorToObjectSpace(at - pole)
		return at, math.atan2(-seen.X, -seen.Z)
	end
	local _, last = where()
	local angle, gone, shed = last, 0, 0
	during(c, 0.62, function()
		if gone > 6.2 then
			return
		end
		local at, now = where()
		local step = (now - last + math.pi) % (2 * math.pi) - math.pi
		last = now
		if math.abs(step) < 1e-3 then
			return
		end
		local n = math.max(1, math.ceil(math.abs(step) / rad(11)))
		for _ = 1, n do
			angle += step / n
			local place, out = round(c, middle, angle, reach)
			lay(edge, place, out, 1.7, 1, false, reach * 0.17)
		end
		gone += math.abs(step)
		local flat = Vector3.new(at.X, c.floor.Y + 0.1, at.Z)
		local out = (flat - pole) * Vector3.new(1, 0, 1)
		if out.Magnitude > 0.1 then
			lay(claw, flat, out.Unit, 0.8, 1, false, 0.9)
		end
		if gone > shed then
			shed += if c.mine then 0.5 else 1
			Fx.dust(flat, 1.8, DUSK, 0.45, 2)
			slivers(c, CFrame.lookAlong(flat, out + UP * 2), 3, 18, 30, 0.7)
		end
	end, function()
		claw.open = false
	end)
end

-- the claw goes up and the curse stands up out of the ring, leaning in over everybody inside
function noxling.hex(c: Context)
	local reach = c.move.range * (1 + c.reach)
	local floor = base(c)
	lift(c, 0.45)
	closing(c.floor, reach, 0.4, 1.8)
	local count = some(c, 11)
	for i = 1, count do
		local outer = i % 3 ~= 0
		after(c, if outer then between(0, 0.05) else between(0.05, 0.1), function()
			-- none straight behind him, that is where the camera is
			local turn = floor * CFrame.Angles(0, rad(-140 + 280 * (i - 0.5) / count + between(-7, 7)), 0)
			local far = reach * (if outer then between(0.84, 0.95) else between(0.42, 0.54))
			local at = ground(c, (turn * CFrame.new(0, 0, -far)).Position)
			briar(c, at, c.floor - at, if outer then between(3, 5) else between(1.6, 2.6), 0.3)
			if i % 2 == 0 then
				Fx.dust(at, 3.4, DUSK, 0.6, 3)
			end
		end)
	end
	posed(c, function()
		local palm = c.hand("left").Position + UP * 0.5
		Fx.burstStar(palm, 3.6, BLOOM, 0.11)
		slivers(c, CFrame.lookAlong(palm, UP), 14, 30, 60)
		lamp(c, palm, 11, 0.25)
		-- where the haft was, the ground lets go of it
		local at = ground(c, scythe(c):PointToWorldSpace(BUTT))
		Fx.dust(at, 4, DUSK, 0.6, some(c, 6))
	end)
	for i = 1, some(c, 7) do
		local turn = floor * CFrame.Angles(0, rad(-120 + 40 * (i - 1)), 0)
		soul(c, (turn * CFrame.new(0, 1, -reach * between(0.5, 0.8))).Position, function()
			return c.hand("left").Position + UP * 0.5
		end, 0.36 + 0.03 * i, UP * 2.5)
	end
end

---------------------------------------------------------------- C: soul sip

function noxling.sip(c: Context)
	local reach = c.move.range * (1 + c.reach)
	posed(c, function()
		local at = bite(c, 4.6, 26)
		Fx.dust(ground(c, at), 4, DUSK, 0.6, some(c, 5))
	end)
	-- the grass bends out to where it still cuts, from left to right with the blade
	local floor = base(c)
	Fx.slash(floor * CFrame.new(0, 0.6, 0), {
		radius = reach * 0.94,
		width = 1.8,
		from = -80,
		to = 80,
		deep = VOID,
		body = GRAPE,
		edge = ROYAL,
		time = 0.36,
		draw = 0.09,
		clear = 0.12,
		glow = 0.4,
		lean = 48,
	})
	-- what came out hangs in the air for a moment before he calls it
	local count = some(c, 8)
	for i = 1, count do
		local x = (i - 1) / math.max(count - 1, 1)
		after(c, 0.03 + 0.09 * x, function()
			local turn = floor * CFrame.Angles(0, rad(62 - 124 * x), 0)
			local far = reach * between(0.45, 0.85)
			local from = (turn * CFrame.new(0, between(1.8, 4), -far)).Position
			if i % 2 == 0 then
				Fx.dust(ground(c, from), 2.6, DUSK, 0.5, 3)
			end
			slivers(c, turn.Rotation * CFrame.Angles(0, rad(-90), 0) + from, 3, 22, 24)
			after(c, 0.06, function()
				soul(c, from, function()
					return c.hand("left").Position
				end, 0.38, UP * between(0.8, 2.2), 1.15)
			end)
		end)
	end
end

-- he leans back and it runs out of his hand into him
function noxling.drink(c: Context)
	local function mouth(): Vector3
		local head = c.char:FindFirstChild("Head") :: BasePart?
		return if head
			then (head.CFrame * CFrame.new(0, -0.2, -0.6)).Position
			else (c.cf * CFrame.new(0, 1.6, -0.6)).Position
	end
	for i = 1, some(c, 5) do
		-- the hand is at his mouth a tenth of a second after the mark
		after(c, 0.06 + 0.04 * i, function()
			local swing = c.cf.RightVector * between(-0.8, 0.8) + UP * 0.6
			soul(c, c.hand("left").Position + UP * 0.4, mouth, 0.13, swing, 0.7)
		end)
	end
	after(c, 0.3, function()
		if not c.root.Parent then
			return
		end
		Fx.flare(mouth(), ROYAL, 1.8, 0.2)
		drawn(c, c.root.Position, 16, 6.5, 0.34)
		closing(c.floor, 5, 0.4, 0.8)
	end)
end

---------------------------------------------------------------- X: black eclipse

local MOON = 5.4

-- the middle of the area that is really hit, and how wide it is
local function doomed(c: Context): (CFrame, number)
	local shape = c.move.shape
	local ahead = if shape and shape.kind == "sphere" then shape.ahead or 0 else 0
	local at = ground(c, (c.cf * CFrame.new(0, 0, -ahead)).Position)
	return c.cf.Rotation + at, c.move.range * (1 + c.reach)
end

type Moon = {
	crust: BasePart,
	veins: BasePart?,
	lights: { ParticleEmitter },
	cords: Part?,
	at: Vector3,
	-- which of the moves of the moon is the one that counts
	act: number,
}
local moons: { [Model]: Moon } = setmetatable({}, { __mode = "k" }) :: any

local function hang(m: Moon, at: Vector3, spin: number, size: number)
	m.at = at
	local cf = CFrame.new(at) * CFrame.Angles(0.4 + spin * 0.5, spin, 0)
	m.crust.CFrame, m.crust.Size = Fx.fit("fx3_meteor", cf, MOON * size)
	if m.veins then
		m.veins.CFrame, m.veins.Size = Fx.fit("fx3_meteor_veins", cf, MOON * size * 1.012)
	end
end

local function uncord(m: Moon)
	if m.cords then
		m.cords:Destroy()
		m.cords = nil
	end
end

-- it goes out where it is, or sinks
local function set(m: Moon, time: number, down: number)
	m.act += 1
	uncord(m)
	for _, light in m.lights do
		light:Destroy()
	end
	table.clear(m.lights)
	for _, p in { m.crust, m.veins :: any } do
		Fx.fade(p, time, { CFrame = p.CFrame - UP * down, Size = p.Size * 0.7 })
	end
end

-- the light round the edge of a black moon. It lies behind the moon and goes where the moon goes
local function corona(parent: BasePart, texture: string, colour: Color3, size: number, clear: number, turn: number)
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = texture, ColorSequence.new(colour)
	e.LightEmission, e.LightInfluence, e.LockedToPart = 0.8, 0, true
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, size * 1.6),
		NumberSequenceKeypoint.new(0.04, size),
		NumberSequenceKeypoint.new(1, size),
	})
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.04, clear),
		NumberSequenceKeypoint.new(1, clear),
	})
	e.Speed, e.Lifetime, e.Rate = NumberRange.new(0), NumberRange.new(3.5), 0
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(turn)
	e.TimeScale = labSpeed()
	e.Parent = parent
	e:Emit(1)
	return e
end

-- the sky goes the colour of a bruise, on the caster's own screen only, and always comes back
local function dusk(c: Context, time: number)
	if not c.mine then
		return
	end
	local grade = Instance.new("ColorCorrectionEffect")
	grade.Name, grade.Parent = "NoxlingEclipse", Lighting
	TweenService:Create(grade, TweenInfo.new(0.7 / c.speed), {
		Brightness = 0.01,
		Contrast = 0.04,
		Saturation = -0.3,
		TintColor = Color3.fromRGB(206, 168, 236),
	}):Play()
	local lifted = false
	local function clear()
		if lifted then
			return
		end
		lifted = true
		TweenService:Create(grade, TweenInfo.new(0.4 / c.speed), {
			Brightness = 0,
			Contrast = 0,
			Saturation = 0,
			TintColor = Color3.new(1, 1, 1),
		}):Play()
		after(c, 0.45, function()
			grade:Destroy()
		end)
	end
	after(c, time, clear)
	c.cleanup(clear)
end

-- he leaves the ground
function noxling.vigil(c: Context)
	dusk(c, 2.35)
	Fx.dust(c.floor, 6, DUSK, 0.7, some(c, 8))
	scar(c.floor, 4, 1.2)
	for i = 1, some(c, 14) do
		after(c, 0.07 * i, function()
			local side = if i % 2 == 0 then 1 else -1
			local from = (base(c) * CFrame.new(side * between(3, 7), 0.3, -between(0, 6))).Position
			soul(c, from, hooked(c), 0.45, c.cf.RightVector * side * 2 + UP)
		end)
	end
end

-- the ring he draws in the sky stays there until it is whole, and the same ring is drawn on the ground where it will
-- come down, so nobody has to guess
function noxling.ring(c: Context)
	reap(c, 1.6, true)
	local edge = rim(c)
	local middle, reach = doomed(c)
	local laid, step = 0, if c.mine then 11 else 18
	during(c, 0.87, function(t)
		-- the same pace as his arm: slow at first
		local x = math.min(t / 0.85, 1)
		local angle = 360 * (0.7 * x + 0.3 * x ^ 3)
		while laid <= angle do
			local place, out = round(c, middle, rad(20 - laid), reach * 0.98)
			lay(edge, place, out, 2.2, 1, false, 0)
			laid += step
		end
	end, function() end)
end

-- the ring he drew shuts, and there is the moon, black
function noxling.eclipse(c: Context)
	local drawnRing = reaps[c.char]
	if drawnRing then
		rest(c.char)
		release(drawnRing.cut, 0.22)
	end
	posed(c, function()
		local at = hook(c)
		Fx.burstStar(at, 4.4, BLOOM, 0.11)
		slivers(c, CFrame.lookAlong(at, c.cf.LookVector + UP * 0.4), 18, 60, 14, 1.2)
	end)
	local old = moons[c.char]
	if old then
		moons[c.char] = nil
		set(old, 0.1, 0)
	end
	local middle = doomed(c)
	local at = (middle * CFrame.new(-3.5, 16.5, -9)).Position
	local crust = Fx.mesh("fx3_meteor", CFrame.new(at), 0.5, INK, SLATE)
		or Fx.neon(Vector3.one, CFrame.new(at), INK, Enum.PartType.Ball)
	local m: Moon = {
		crust = crust,
		veins = Fx.mesh("fx3_meteor_veins", CFrame.new(at), 0.5, GRAPE),
		lights = {
			corona(crust, Fx.TEX.ring, BLOOM, MOON * 1.3, 0.1, 14),
			corona(crust, Fx.TEX.wisp, ROYAL, MOON * 1.9, 0.45, -9),
			corona(crust, Fx.TEX.wisp, GRAPE, MOON * 2.2, 0.5, 16),
		},
		cords = nil,
		at = at,
		act = 0,
	}
	moons[c.char] = m
	during(c, 0.7, function(t)
		if m.act == 0 then
			local x = math.min(t / 0.16, 1)
			hang(m, at, t * 0.5, 0.3 + 0.7 * (1 - (1 - x) ^ 3))
		end
	end, function() end)
	drawn(c, at, 30, 26, 0.24)
	Fx.flare(at, ROYAL, 8, 0.2)
	c.cleanup(function()
		if moons[c.char] == m then
			moons[c.char] = nil
			set(m, 0.4, 0)
		end
	end)
end

-- the hook is in: cords run from it to the moon, and it comes a little way
function noxling.wrench(c: Context)
	local m = moons[c.char]
	if not m then
		return
	end
	m.act = 1
	local from = m.at
	local to = from + (c.cf.Position - from).Unit * 3.5 - UP
	uncord(m)
	local cords = hidden(CFrame.identity)
	m.cords = cords
	local near = Instance.new("Attachment")
	near.Parent = cords
	local ends: { Attachment } = {}
	for i = 1, 3 do
		local far = Instance.new("Attachment")
		far.Parent = cords
		ends[i] = far
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = near, far
		beam.FaceCamera, beam.Segments = true, 1
		beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
		beam.Color = ColorSequence.new(BLOOM, if i == 1 then BLOOM else ROYAL)
		beam.LightEmission, beam.LightInfluence = 0.7, 0
		beam.Width0, beam.Width1 = 0.22, if i == 1 then 0.8 else 0.5
		beam.Transparency = NumberSequence.new(0.05, 0.3)
		beam.Parent = cords
	end
	-- no longer than the move itself, whatever becomes of the rest of it
	during(c, 0.8, function(t)
		if m.act ~= 1 then
			return
		end
		local x = 1 - (1 - math.min(t / 0.12, 1)) ^ 3
		-- it strains against him as long as he hangs there
		local shake = Vector3.new(math.sin(t * 90), math.cos(t * 70), 0) * 0.14
		hang(m, from:Lerp(to, x) + shake, 0.35 + t * 0.4, 1)
		local tip = hook(c)
		near.WorldPosition = tip
		for i, far in ends do
			local turn = CFrame.lookAt(m.at, tip) * CFrame.Angles(0, 0, rad(120 * i))
			far.WorldPosition = (turn * CFrame.new(0, MOON * 0.7, -MOON * 0.55)).Position
		end
	end, function()
		uncord(m)
	end)
	posed(c, function()
		local tip = hook(c)
		Fx.burstStar(tip, 4, BLOOM, 0.11)
		slivers(c, CFrame.lookAt(tip, m.at), 16, 50, 24)
		lamp(c, tip, 10, 0.2)
	end)
	-- the ground feels it already
	local middle, reach = doomed(c)
	closing(middle.Position, reach, 0.45, 1.8)
	Fx.dust(middle.Position, 10, DUSK, 0.8, some(c, 8))
end

-- from here on it falls; told a moment before the blow so that both arrive together
function noxling.plunge(c: Context)
	local m = moons[c.char]
	if not m then
		return
	end
	m.act = 2
	uncord(m)
	local from = m.at
	local to = doomed(c).Position + UP * 1.5
	during(c, 0.2, function(t)
		if m.act == 2 then
			local x = t / 0.2
			hang(m, from:Lerp(to, x * x), 0.6 + t * 3, 1 + 0.1 * x)
		end
	end, function() end)
end

function noxling.black(c: Context)
	local middle, reach = doomed(c)
	local at = middle.Position
	local m = moons[c.char]
	moons[c.char] = nil
	if m then
		hang(m, at + UP * 1.5, 1.2, 1.1)
		-- it does not burst, it goes under
		set(m, 0.55, 8)
	end
	lift(c, 0.6)
	-- his own blade, a dozen studs nearer
	posed(c, function()
		split(c, ground(c, hook(c)), 5.5)
	end)

	Fx.burstStar(at + UP * 3, 15, BLOOM, 0.12)
	lamp(c, at + UP * 3, 13, 0.4)
	scar(at, reach * 1.25, 2.2)
	Fx.wave(at, reach * 0.97, VOID, GRAPE, BLOOM, 0.5)
	Fx.dust(at, reach * 0.95, DUSK, 1.1, some(c, 16))
	clods(c, at, 10, 12, 8, 1.5)
	-- the ground breaks from the middle to the edge
	local lines = some(c, 6)
	for i = 1, lines do
		local s = stroke(c, DITCH, 1.7, 0.5)
		local angle, long = rad(i * 360 / lines + between(-16, 16)), reach * between(0.62, 0.92)
		for k = 0, 6 do
			angle += rad(between(-9, 9)) * (if k > 0 then 1 else 0)
			local place, out = round(c, middle, angle, 2 + (long - 2) * k / 6)
			lay(s, place, out:Cross(UP), 2.6 - 0.25 * k, 1, false, 0)
		end
		s.open = false
	end
	-- a crown closes over the place, from the outside in. Low: whoever is caught inside must stay in sight
	for ring = 1, 2 do
		after(c, 0.07 * (ring - 1), function()
			local count = some(c, if ring == 1 then 9 else 5)
			for i = 1, count do
				local angle = rad(360 * i / count + ring * 23 + between(-9, 9))
				local root =
					round(c, middle, angle, reach * (if ring == 1 then between(0.86, 0.96) else between(0.45, 0.58)))
				briar(c, root, at - root, if ring == 1 then between(2.6, 4.2) else between(1.6, 2.6), 0.42)
			end
		end)
	end
	after(c, 0.1, function()
		drawn(c, at + UP * 2, 34, reach * 1.2, 0.4)
		Fx.plume(at, 5, DUSK, 1.2, some(c, 7), 14)
	end)
	-- and what was in it goes home to the hook
	for i = 1, some(c, 10) do
		after(c, 0.25 + 0.03 * i, function()
			local from = (middle * CFrame.Angles(0, rad(36 * i), 0) * CFrame.new(0, 1, -between(4, 12))).Position
			soul(c, from, hooked(c), 0.45, UP * between(3, 6), 1.3)
		end)
	end
end

---------------------------------------------------------------- the two blows of a jump

-- in the air: the dark leaves the point of the hook straight ahead, and the air closes behind it
function noxling.air1(c: Context)
	posed(c, function()
		local at = hook(c)
		local ahead = c.cf.LookVector
		Fx.burstStar(at, 3.2, BLOOM, 0.09)
		slivers(c, CFrame.lookAlong(at, ahead), 12, 54, 9, 1.1)
		slivers(c, CFrame.lookAlong(at, going(c)), 6, 34, 18, 0.8)
		drawn(c, at, 8, 5, 0.2)
		Fx.wisps(at, GRAPE, 2, 1.2, 2)
		lamp(c, at, 8, 0.16)
	end)
end

-- the ground torn from the point of the hook out to the rim of what it hits
local function cracks(c: Context, from: Vector3, reach: number, count: number)
	local middle = base(c)
	for i = 1, count do
		-- none straight behind him, that is where the camera is
		local angle = rad(-130 + 260 * (i - 0.5) / count + between(-10, 10))
		local goal = round(c, middle, angle, reach * between(0.78, 0.95))
		local way = (goal - from) * Vector3.new(1, 0, 1)
		if way.Magnitude > 2 then
			local across = way.Unit:Cross(UP)
			local s = stroke(c, DITCH, 0.95, 0.4)
			local bend = 0
			for k = 0, 5 do
				local x = k / 5
				local place = from:Lerp(goal, x) + across * bend
				lay(s, ground(c, place) + UP * 0.1, across, 1.9 - 1.1 * x, 1, false, 0)
				bend += between(-0.8, 0.8)
			end
			s.open = false
		end
	end
end

-- he folds shut round the hook and the ground gives way under it: cracks out to the rim, briar where they end, and what
-- lay below comes up to the blade
function noxling.air2(c: Context)
	local reach = c.move.range * (1 + c.reach)
	local floor = base(c)
	posed(c, function()
		local at = ground(c, hook(c))
		split(c, at, 6)
		slivers(c, CFrame.lookAlong(at + UP * 0.5, UP * 1.2 + c.cf.LookVector * 0.5), 18, 46, 38, 1.1)
		lamp(c, at + UP * 1.5, 12, 0.2)
		cracks(c, at, reach, some(c, 6))
		for i = 1, some(c, 4) do
			after(c, 0.05 + 0.03 * i, function()
				local out = CFrame.Angles(0, rad(i * 90 + between(-30, 30)), 0).LookVector
				soul(c, at + out * between(2, 4.5), hooked(c), 0.32, UP * between(1.5, 2.6), 0.9)
			end)
		end
	end)
	-- his own weight, where his feet come down
	Fx.dust(c.floor, 7, DUSK, 0.7, some(c, 8))
	closing(c.floor, reach, 0.3, 1.2)
	local count = some(c, 6)
	for i = 1, count do
		after(c, between(0.03, 0.08), function()
			local turn = floor * CFrame.Angles(0, rad(-120 + 240 * (i - 0.5) / count + between(-9, 9)), 0)
			local root = ground(c, (turn * CFrame.new(0, 0, -reach * between(0.76, 0.92))).Position)
			briar(c, root, root - c.floor, between(1.4, 2.6), 0.16)
		end)
	end
end

return noxling
