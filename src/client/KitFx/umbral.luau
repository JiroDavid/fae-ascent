--!strict
-- the effects of the umbral kit. Data/Kits/umbral.luau names them (fx = "slit") and Casts.luau calls them, for your own
-- moves and for everybody else's. How to write one: docs/combat/AUTHORING.md
--
-- the look: ink, not light. A blow is a brush stroke of ink that lies on the way the dagger really went, with one thin
-- violet rim that is bright for three frames; then it is wiped off and breaks into slivers. Nothing glows wide.
-- Where a blade is comes out of the clip of the block body itself, so the frames below are those of
-- art/combat/r6/races6/umbral_combo.py and umbral_skills.py.
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Client = script.Parent.Parent
local Body6 = require(Client:WaitForChild("Body6"))
local Fx = require(Client:WaitForChild("SkillFx"))
local FxContext = require(Client:WaitForChild("FxContext"))
type Context = FxContext.Context

local INK = Color3.fromRGB(13, 11, 20)
local DUSK = Color3.fromRGB(44, 38, 64)
local EDGE = Color3.fromRGB(128, 108, 214)
local PALE = Color3.fromRGB(208, 200, 250)
local MATTE = Enum.Material.SmoothPlastic
local UP = Vector3.yAxis
local rad = math.rad
-- the shard mesh stands up; this lays it along the way it flies
local LAY = CFrame.Angles(rad(-90), 0, 0)
-- from the fist to the point of a dagger
local LONG = 2.1
-- the brush fades out at both sides, so a stroke is laid on wider than it looks
local SOFT = 1.35

local umbral = {}

local function between(low: number, high: number): number
	return low + (high - low) * math.random()
end

-- the lab's slow motion, never set in the main game
local function pace(): number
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

local function towards(from: Vector3, to: Vector3): CFrame
	local steep = math.abs((to - from).Unit.Y) > 0.98
	return CFrame.lookAt(from, to, if steep then Vector3.xAxis else Vector3.yAxis)
end

-- a long thin splinter lying along the line it flies, black or lit
local function sliver(from: Vector3, to: Vector3, length: number, width: number, colour: Color3, time: number)
	local way = to - from
	if way.Magnitude < 0.05 then
		return
	end
	local half = way.Unit * length / 2
	local mid = from + way * 0.6
	Fx.line(mid - half, mid + half, width * 0.45, colour, time)
end

---------------------------------------------------------------- where he really is

local function six(c: Context): string?
	local name = "umbral_" .. (c.move.clip or "")
	return if c.char:GetAttribute("Body6") and Body6.has(name) then name else nil
end

-- the dagger of one hand on a frame of the clip: the fist, -Z towards the point. root: somebody else who does the same
local function steel(c: Context, side: string, frame: number, root: CFrame?): CFrame
	local name = six(c)
	if not name then
		local hand, tip = c.hand(side).Position, c.tip(side)
		return if (tip - hand).Magnitude > 0.1 then towards(hand, tip) else CFrame.new(hand) * c.cf.Rotation
	end
	local cf = Body6.sample(name, frame / 60).cf
	-- the katana has no left blade, its strokes all leave the right hand
	local left = side == "left" and cf.LW ~= nil
	local limb, held = if left then cf.LA else cf.RA, if left then cf.LW else cf.RW
	return (root or c.cf) * cf.Torso * limb * held
end

-- the middle of his body on that frame; in the air it is far from his root
local function middle(c: Context, frame: number): CFrame
	local name = six(c)
	return if name then c.cf * Body6.sample(name, frame / 60).cf.Torso else c.cf
end

local function floorAt(c: Context, at: Vector3): Vector3
	local hit = workspace:Raycast(Vector3.new(at.X, c.floor.Y + 6, at.Z), UP * -14, Fx.groundOnly(c.char))
	return if hit then hit.Position else Vector3.new(at.X, c.floor.Y, at.Z)
end

-- the caster's facing, standing on the ground
local function ground(c: Context, up: number): CFrame
	return CFrame.new(c.floor + Vector3.new(0, up, 0)) * c.cf.Rotation
end

-- the round area this move hits, on the ground
local function area(c: Context): (CFrame, number)
	local shape = c.move.shape
	local ahead = if shape and shape.kind == "sphere" then shape.ahead or 0 else 0
	local at = floorAt(c, (c.cf * CFrame.new(0, 0, -ahead)).Position)
	return c.cf.Rotation + at, c.move.range * (1 + c.reach)
end

---------------------------------------------------------------- ink

type Stroke = {
	wide: number,
	-- how much of it is there at once, and seconds until all of it is, it stands and it is wiped off
	head: number?,
	draw: number?,
	stay: number?,
	gone: number?,
	clear: number?,
}
-- width, transparency, glow
local LAYERS = { { 1, 0.42, 0 }, { 0.62, 0.14, 0 }, { 0.17, 0, 0.75 } }

-- a brush stroke through these places. outs: which way its lit rim looks at each of them
local function brush(places: { Vector3 }, outs: { Vector3 }, s: Stroke)
	local count = #places
	local origin = places[1]
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(origin), INK)
	anchor.Transparency, anchor.Name = 1, "Ink"
	local beams: { { Beam } } = {}
	for i, layer in LAYERS do
		local row: { Beam } = {}
		local before: Attachment? = nil
		local narrow, last = 0, origin
		for k = 1, count do
			local along = places[math.min(k + 1, count)] - places[math.max(k - 1, 1)]
			local x = if along.Magnitude > 1e-3 then along.Unit else Vector3.xAxis
			local out = outs[k] - x * outs[k]:Dot(x)
			local y = if out.Magnitude > 1e-3 then out.Unit else x:Cross(UP)
			-- pointed at both ends, fullest a little after the middle
			local full = s.wide * math.max(0.02, math.sin(math.pi * ((k - 1) / (count - 1)) ^ 1.25))
			local width = full * layer[1] * SOFT
			local at = Instance.new("Attachment")
			-- every layer ends on the same outer edge
			local place = places[k] + y * full * (1 - layer[1]) * 0.5
			at.CFrame = CFrame.fromMatrix(place - origin, x, y)
			at.Parent = anchor
			if before then
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = before, at
				beam.FaceCamera, beam.Segments = false, 5
				local curve = (place - last).Magnitude / 3
				beam.CurveSize0, beam.CurveSize1 = curve, curve
				beam.Width0, beam.Width1 = narrow, width
				beam.LightInfluence, beam.LightEmission = 0, layer[3]
				beam.Color = ColorSequence.new(if i == #LAYERS then PALE else INK)
				beam.Brightness = if i == #LAYERS then 2 else 1
				beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
				beam.ZOffset = i * 0.12
				beam.Parent = anchor
				row[k - 1] = beam
			end
			before, narrow, last = at, width, place
		end
		beams[i] = row
	end
	local head, draw, stay, gone = s.head or 1, s.draw or 0.03, s.stay or 0.06, s.gone or 0.16
	local passed, hot = 0, true
	local function show()
		local reach = head + (1 - head) * math.min(passed / draw, 1)
		local wiped = math.clamp((passed - draw - stay) / gone, 0, 1)
		for i, row in beams do
			local clear = LAYERS[i][2] + (1 - LAYERS[i][2]) * (s.clear or 0)
			for k, beam in row do
				local x = (k - 1) / (count - 1)
				local there = math.clamp((reach - x) * (count - 1), 0, 1)
				local left = 1 - math.clamp(wiped * 1.7 - x * 0.7, 0, 1)
				beam.Transparency = NumberSequence.new(1 - (1 - clear) * there * left)
			end
		end
		if hot and passed > 0.05 then
			hot = false
			for _, beam in beams[#LAYERS] do
				beam.Color, beam.Brightness = ColorSequence.new(EDGE), 1.3
			end
		end
	end
	show()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * pace()
		if passed >= draw + stay + gone or not anchor.Parent then
			link:Disconnect()
			anchor:Destroy()
			return
		end
		show()
	end)
end

-- a short straight stroke with a point at both ends that thins away to a hair: thrusts, runs, threads
local function streak(from: Vector3, to: Vector3, wide: number, time: number, core: Color3?, belly: number?)
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(from), INK)
	anchor.Transparency, anchor.Name = 1, "Ink"
	local ends = {}
	for i, share in { 0, belly or 0.4, 1 } do
		local at = Instance.new("Attachment")
		at.Position = (to - from) * share
		at.Parent = anchor
		ends[i] = at
	end
	local speed = pace()
	local thin = TweenInfo.new(time / speed, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.04 / speed)
	for layer = 1, if core then 2 else 1 do
		for half = 1, 2 do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = ends[half], ends[half + 1]
			beam.FaceCamera, beam.Segments = true, 1
			local full = wide * SOFT * (if layer == 1 then 1 else 0.28)
			beam.Width0, beam.Width1 = if half == 1 then 0 else full, if half == 1 then full else 0
			beam.LightInfluence, beam.LightEmission = 0, if layer == 1 then 0 else 0.75
			beam.Color = ColorSequence.new(if layer == 1 then INK else core or EDGE)
			beam.Transparency = NumberSequence.new(if layer == 1 then 0.12 else 0)
			beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
			beam.ZOffset = layer * 0.15
			beam.Parent = anchor
			TweenService:Create(beam, thin, { Width0 = 0, Width1 = 0 }):Play()
		end
	end
	Debris:AddItem(anchor, (time + 0.05) / speed)
end

-- a cut that hangs in the air by itself, -Z of cf is its lit side
local function gash(cf: CFrame, long: number, wide: number, stay: number)
	local places, outs = {}, {}
	local radius = long / 1.75
	for k = 0, 6 do
		local ray = CFrame.Angles(0, rad(-50 + 100 * k / 6), 0).LookVector
		places[k + 1] = cf * (ray * radius + Vector3.zAxis * radius)
		outs[k + 1] = cf:VectorToWorldSpace(ray)
	end
	brush(places, outs, { wide = wide, head = 0.5, draw = 0.03, stay = stay })
end

-- a cut of the old body, which has a clip of its own: where it lies, how big, and its roll. way is 1 for right to left
type Old = { cf: CFrame, radius: number, tilt: number, way: number }
local function cut(o: Old)
	Fx.slash(o.cf * CFrame.Angles(0, 0, rad(o.tilt)), {
		radius = o.radius,
		width = o.radius * 0.24,
		from = 88 * o.way,
		to = -80 * o.way,
		deep = INK,
		body = INK,
		edge = EDGE,
		time = 0.28,
		stay = 0.08,
		glow = 0,
	})
end

-- the blow of one dagger from frame first to last. Its ribbon ends at the point of the blade, the ink goes on from there
-- as far out as the blow reaches, and comes off in slivers the way the blade was going
type Blow = { side: string, first: number, hit: number, last: number, out: number, slivers: number, stay: number? }
local function blow(c: Context, b: Blow, old: Old, root: CFrame?)
	if not six(c) then
		cut(old)
		return
	end
	local out = b.out + c.move.range * c.reach
	local places, dirs = {}, {}
	local count = math.clamp(math.ceil((b.last - b.first) * 1.6), 6, 11)
	for k = 0, count - 1 do
		local held = steel(c, b.side, b.first + (b.last - b.first) * k / (count - 1), root)
		places[k + 1], dirs[k + 1] = held * Vector3.new(0, 0, -LONG - out * 0.5 + 0.35), held.LookVector
	end
	-- leaning a little towards the sky, or a flat cut is a line for the camera behind him
	local half = math.ceil(count / 2)
	local over = (places[half + 1] - places[half]):Cross(dirs[half])
	local lean = if over.Y < 0 then -0.45 else 0.45
	local outs = {}
	for k, dir in dirs do
		local along = places[math.min(k + 1, count)] - places[math.max(k - 1, 1)]
		local side = along:Cross(dir)
		outs[k] = if side.Magnitude > 1e-3 then dir + side.Unit * lean else dir
	end
	local draw, stay = (b.last - b.hit) / 60 + 0.02, b.stay or 0.06
	brush(places, outs, {
		wide = out + 0.7,
		head = math.clamp((b.hit + 0.5 - b.first) / (b.last - b.first), 0.3, 1),
		draw = draw,
		stay = stay,
	})
	after(c, draw + stay, function()
		for i = 1, some(c, b.slivers) do
			local k = math.random(math.ceil(count * 0.3), count - 1)
			local along = (places[k + 1] - places[k]).Unit
			local from = places[k]:Lerp(places[k + 1], math.random()) + dirs[k] * between(0, out * 0.5)
			local to = from + along * between(1, 2.6) + dirs[k] * between(0.3, 1.3) + UP * between(-0.6, 0.5)
			local size = between(0.35, 1)
			sliver(from, to, 0.5 + size, 0.35 + size * 0.5, if i % 3 == 0 then EDGE else INK, between(0.18, 0.3))
		end
	end)
end

-- slivers driven out of one point to all sides of a way, none of them like the other
local function splinter(c: Context, at: CFrame, count: number, far: number, ahead: number, half: number)
	for i = 1, some(c, count) do
		local out = at * CFrame.Angles(0, 0, rad(between(-half, half)))
		local to = (out * CFrame.new(0, far * between(0.45, 1), -ahead * between(0.2, 1))).Position
		local size = between(0.4, 1)
		sliver(
			at.Position,
			to,
			0.6 + size * 1.2,
			0.3 + size * 0.6,
			if i % 4 == 0 then EDGE else INK,
			between(0.2, 0.36)
		)
	end
end

---------------------------------------------------------------- the ground

-- a pool of shadow with a torn edge: a few soft blots, never a disc. They thin out towards the end, so legs and the
-- red warnings show through a wide one
local function stain(c: Context, at: Vector3, radius: number, time: number)
	Fx.scorch(at, radius * 0.95, INK, time)
	local blots = if radius > 3 then some(c, 5) else 0
	local turn = between(0, 360)
	for i = 1, blots do
		local out = CFrame.Angles(0, rad(turn + i * 360 / blots + between(-22, 22)), 0).LookVector
		local size = radius * between(0.45, 0.75)
		after(c, between(0.01, 0.07), function()
			Fx.scorch(floorAt(c, at + out * (radius - size * 0.55)), size, INK, time * between(0.7, 1))
		end)
	end
end

-- the ground split open: black, and lit inside for a moment
local function crack(at: CFrame, long: number, wide: number, stay: number)
	Fx.crackMark(at, long * 0.6, wide * 0.6, INK, stay)
	Fx.crackMark(at * CFrame.new(0, 0.04, 0), long * 0.4, wide * 0.4, EDGE, stay * 0.3)
end

-- a tooth of black stone. It stands for a moment and goes back into the ground
local function tooth(c: Context, root: CFrame, wide: number, tall: number, stay: number)
	local p = Fx.mesh("fx_rock_spike", root, Vector3.new(wide * 0.7, 0.1, wide * 0.7), INK, MATTE)
	if p then
		local cf, size = Fx.fit("fx_rock_spike", root, Vector3.new(wide, tall, wide))
		local info = TweenInfo.new(0.08 / c.speed, Enum.EasingStyle.Back)
		TweenService:Create(p, info, { CFrame = cf, Size = size }):Play()
		after(c, 0.1 + stay, function()
			if p.Parent then
				Fx.fade(p, 0.35, { CFrame = cf - UP * tall * 1.6 })
			end
		end)
	end
end

type Roll = { from: number, to: number, count: number, size: number, life: number, rise: number?, clear: number? }
-- dark smoke that rolls over the ground from one distance to another and stops there: the last of it shows how far a
-- blow reaches
local function roll(c: Context, at: Vector3, r: Roll)
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(at), DUSK)
	anchor.Transparency = 1
	local count = some(c, r.count)
	local drag = 4
	local speed = (r.to - r.from) * drag * 0.693 / (1 - 2 ^ (-drag * r.life))
	local clear = r.clear or 0.42
	for i = 1, count do
		local out = CFrame.Angles(0, rad((i + between(-0.35, 0.35)) * 360 / count), 0)
		local place = Instance.new("Attachment")
		place.CFrame = out * CFrame.new(0, r.size * 0.3, -r.from) * CFrame.Angles(rad(r.rise or 4), 0, 0)
		place.Parent = anchor
		local size = r.size * between(0.6, 1)
		local e = Instance.new("ParticleEmitter")
		e.Texture = Fx.TEX.puff
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode, e.FlipbookStartRandom = Enum.ParticleFlipbookMode.OneShot, false
		e.Color = ColorSequence.new(DUSK, INK)
		e.LightEmission, e.LightInfluence = 0, 0.5
		e.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.3),
			NumberSequenceKeypoint.new(0.3, size * 0.55),
			NumberSequenceKeypoint.new(1, size * 0.75),
		})
		e.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, clear),
			NumberSequenceKeypoint.new(0.6, clear + (1 - clear) * 0.3),
			NumberSequenceKeypoint.new(1, 1),
		})
		e.Lifetime = NumberRange.new(r.life * 0.8, r.life)
		-- pulled inwards the speed is below nothing, and a range wants its lower end first
		e.Speed = NumberRange.new(math.min(speed * 0.8, speed), math.max(speed * 0.8, speed))
		e.Drag, e.SpreadAngle = drag, Vector2.zero
		e.EmissionDirection = Enum.NormalId.Front
		e.Rotation, e.RotSpeed = NumberRange.new(-40, 40), NumberRange.new(-25, 25)
		e.Rate, e.TimeScale = 0, c.speed
		e.Parent = place
		e:Emit(1)
	end
	Debris:AddItem(anchor, r.life / c.speed + 0.1)
end

---------------------------------------------------------------- his shadows

local BLOCKS: { [string]: Vector3 } = {
	Torso = Vector3.new(2, 2, 1),
	Head = Vector3.new(1.2, 1.2, 1.2),
	RA = Vector3.new(1, 2, 1),
	LA = Vector3.new(1, 2, 1),
	RL = Vector3.new(1, 2, 1),
	LL = Vector3.new(1, 2, 1),
}

-- his own shape in ink, coming apart: on this frame of the clip, standing at root
local function ghost(c: Context, root: CFrame, frame: number, drift: Vector3, time: number, clear: number)
	-- ink smoke in the shape he left, one puff to a part: copies of the blocks read as boxes
	local function piece(size: Vector3, at: CFrame)
		local high = math.max(size.X, size.Y, size.Z)
		Fx.smokeAt(at.Position + drift * between(0.2, 0.5), INK:Lerp(DUSK, clear), high * 0.9 + 0.3, time)
	end
	local name = six(c)
	if name then
		local pose = Body6.sample(name, frame / 60)
		local torso = root * pose.cf.Torso
		for part, size in BLOCKS do
			piece(size, if part == "Torso" then torso else torso * pose.cf[part])
		end
		for _, side in { "right", "left" } do
			local held = steel(c, side, frame, root)
			sliver(held.Position, held.Position + held.LookVector * 1.2 + drift, 2.4, 0.7, INK, time)
		end
		return
	end
	local now = c.root.CFrame
	for _, p in c.char:GetChildren() do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 1 then
			piece(p.Size, root * now:ToObjectSpace(p.CFrame))
		end
	end
end

-- an after picture of the body itself, ink with a violet edge, standing where root would be
local function echo(c: Context, root: CFrame, time: number, clear: number)
	local model = Instance.new("Model")
	model.Name = "Echo"
	local now = c.root.CFrame
	for _, d in c.char:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.9 then
			local p = d:Clone()
			if not p then
				continue
			end
			for _, child in p:GetChildren() do
				if child:IsA("SpecialMesh") then
					child.TextureId = ""
				else
					child:Destroy()
				end
			end
			if p:IsA("MeshPart") then
				p.TextureID = ""
			end
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.LocalTransparencyModifier = 0
			p.Color, p.Material, p.Transparency = INK, MATTE, clear
			p.CFrame = root * now:ToObjectSpace(d.CFrame)
			p.Parent = model
			TweenService:Create(p, TweenInfo.new(time / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
				Transparency = 1,
			}):Play()
		end
	end
	local rim = Instance.new("Highlight")
	rim.FillTransparency, rim.OutlineColor = 1, EDGE
	rim.DepthMode = Enum.HighlightDepthMode.Occluded
	rim.Parent = model
	TweenService:Create(rim, TweenInfo.new(time / c.speed, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		OutlineTransparency = 1,
	}):Play()
	model.Parent = workspace
	Debris:AddItem(model, time / c.speed + 0.05)
end

-- a black crescent with a violet edge
local function crescent(cf: CFrame, radius: number, thick: number, from: number, to: number, stay: number)
	Fx.crescent(cf, { radius = radius, thick = thick, from = from, to = to, body = INK, edge = EDGE, stay = stay })
end

-- gone for a few frames; whatever happens he is back when the move ends
local function vanish(c: Context, time: number)
	local hidden: { any } = {}
	for _, d in c.char:GetDescendants() do
		if (d:IsA("BasePart") or d:IsA("Decal")) and (d :: any).LocalTransparencyModifier < 1 then
			(d :: any).LocalTransparencyModifier = 1
			table.insert(hidden, d)
		end
	end
	local function back()
		for _, d in hidden do
			d.LocalTransparencyModifier = 0
		end
		table.clear(hidden)
	end
	after(c, time, back)
	c.cleanup(back)
end

-- the night falls on the caster's own screen only, and always lifts again
local function night(c: Context, time: number)
	if not c.mine then
		return
	end
	local dark = Instance.new("ColorCorrectionEffect")
	dark.Name, dark.Parent = "UmbralNight", Lighting
	TweenService:Create(dark, TweenInfo.new(0.5 / c.speed), {
		-- colder and greyer rather than darker: he and his shadows are black already
		Brightness = 0.01,
		Contrast = -0.04,
		Saturation = -0.55,
		TintColor = Color3.fromRGB(176, 168, 214),
	}):Play()
	local lifted = false
	local function lift()
		if lifted then
			return
		end
		lifted = true
		TweenService:Create(dark, TweenInfo.new(0.35 / c.speed), {
			Brightness = 0,
			Contrast = 0,
			Saturation = 0,
			TintColor = Color3.new(1, 1, 1),
		}):Play()
		after(c, 0.4, function()
			dark:Destroy()
		end)
	end
	after(c, time, lift)
	c.cleanup(lift)
end

local function chest(c: Context): CFrame
	return c.cf * CFrame.new(0, 0.2, 0)
end

---------------------------------------------------------------- the body it hits

-- what a blade leaves on a body: two crossed strokes of ink, one of them lit, no star and no white
function umbral.impact(at: Vector3, from: Vector3, heavy: boolean)
	local look = towards(from, Vector3.new(at.X, from.Y, at.Z))
	local near = CFrame.new(at) * look.Rotation * CFrame.new(0, between(-0.1, 0.7), 1.1)
	local size = if heavy then 1.5 else 1
	local lean = between(25, 60) * (if math.random() < 0.5 then 1 else -1)
	for i, turn in if heavy then { lean, lean - 85, lean + 42 } else { lean, lean - 80 } do
		local line = near * CFrame.Angles(0, 0, rad(turn))
		local long = size * (if i == 1 then 5 else 3.4) * 0.5
		streak(
			line * Vector3.new(-long, 0, 0),
			line * Vector3.new(long, 0, 0),
			size * (if i == 1 then 0.75 else 0.5),
			0.13,
			if i == 1 then PALE else EDGE,
			between(0.35, 0.6)
		)
	end
	for _ = 1, if heavy then 6 else 3 do
		local out = near
			* CFrame.Angles(0, 0, rad(between(0, 360)))
			* CFrame.new(between(1.6, 2.8) * size, 0, -between(0.5, 2))
		local colour = if math.random() < 0.3 then EDGE else INK
		sliver(near.Position, out.Position, between(0.5, 1.3), between(0.3, 0.6), colour, between(0.18, 0.3))
	end
end

---------------------------------------------------------------- the combo

function umbral.slit(c: Context)
	blow(
		c,
		{ side = "right", first = 7, hit = 10, last = 13, out = 1.2, slivers = 5 },
		{ cf = chest(c) * CFrame.new(0.2, 0.4, -1.2), radius = 5.4, tilt = 34, way = 1 }
	)
end

-- ripped up out of the low coil
function umbral.backfang(c: Context)
	blow(
		c,
		{ side = "left", first = 8, hit = 11, last = 14, out = 1.2, slivers = 6 },
		{ cf = chest(c) * CFrame.new(-0.3, 0.2, -1.4), radius = 5.6, tilt = -58, way = 1 }
	)
end

-- once round the ankles, one blade after the other
function umbral.reap(c: Context)
	local at = ground(c, 0.7)
	for i, side in { "right", "left" } do
		blow(
			c,
			{ side = side, first = 11.5, hit = 15, last = 18.5, out = 1.6, slivers = 5 },
			{ cf = at * CFrame.Angles(0, rad(i * 170), 0), radius = 6.4 * (1 + c.reach), tilt = 3, way = -1 }
		)
	end
	roll(
		c,
		c.floor,
		{ from = 3.5, to = c.move.range * (1 + c.reach) - 0.8, count = 8, size = 2, life = 0.5, clear = 0.55 }
	)
end

function umbral.fang(c: Context)
	if c.index == 1 then
		-- from over his head into the ground in front
		blow(
			c,
			{ side = "left", first = 7.5, hit = 10, last = 11.5, out = 1.2, slivers = 3 },
			{ cf = chest(c) * CFrame.new(-1.3, 0.4, -1.4), radius = 5.2, tilt = -84, way = 1 }
		)
		local foot = floorAt(c, steel(c, "left", 11) * Vector3.new(0, 0, -LONG))
		crack(CFrame.new(foot) * c.cf.Rotation, 2.6, 1.8, 0.25)
		Fx.dust(foot, 2.6, DUSK, 0.45, some(c, 5))
		splinter(c, CFrame.new(foot + UP * 0.2) * c.cf.Rotation, 5, 2.6, 1.6, 75)
		return
	end
	-- straight through. His own back hides the blade from the camera behind him, so what it drives out of the far side
	-- opens up and to both sides
	local held = steel(c, "right", 23)
	local far = 1 + c.reach
	local point = held * Vector3.new(0, 0, -LONG)
	streak((held * CFrame.new(0, 0, 2.6)).Position, held * Vector3.new(0, 0, -LONG - 1.6 * far), 1.3, 0.16, PALE, 0.6)
	Fx.flare(point, EDGE, 2.2, 0.09)
	splinter(c, CFrame.new(point) * c.cf.Rotation, 9, 3.4, 2, 115)
	Fx.streaks(CFrame.new(point) * held.Rotation, EDGE, some(c, 4), 1.8)
	roll(c, floorAt(c, point), { from = 0.6, to = 2.8, count = 5, size = 1.5, life = 0.45, clear = 0.5 })
end

-- the coil comes apart as smoke, and he is not there
function umbral.gone(c: Context)
	ghost(c, c.cf, 19, Vector3.new(0, 0.6, 0), 0.4, 0.25)
	Fx.wisps(middle(c, 19).Position, DUSK, some(c, 6), 2, 4)
	vanish(c, 0.05)
end

-- through him with both arms: two strokes that start in one point ahead and open to both sides
function umbral.cross(c: Context)
	for i, side in { "right", "left" } do
		blow(c, { side = side, first = 22, hit = 24, last = 27.5, out = 2.8, slivers = 7, stay = 0.09 }, {
			cf = chest(c) * CFrame.new(0, 0.2, -1),
			radius = 6.6 * (1 + c.reach),
			tilt = if i == 1 then 34 else -36,
			way = if i == 1 then 1 else -1,
		})
	end
	local point = steel(c, "right", 24):Lerp(steel(c, "left", 24), 0.5) * Vector3.new(0, 0, -LONG)
	Fx.flare(point, EDGE, 2.8, 0.09)
	splinter(c, CFrame.new(point) * c.cf.Rotation, 5, 2.4, 3, 100)
	roll(c, floorAt(c, point), { from = 1, to = 4.5, count = 7, size = 2, life = 0.55, clear = 0.5 })
end

---------------------------------------------------------------- Q: blackglass rush

-- where each caster began his rush, so the wound can open along the way he really went
local began: { [Model]: CFrame } = setmetatable({}, { __mode = "k" }) :: any

function umbral.coil(c: Context)
	stain(c, c.floor, 2.8, 0.5)
	roll(c, c.floor, { from = 3.4, to = 1.6, count = 5, size = 1.5, life = 0.35, clear = 0.55 })
end

function umbral.rush(c: Context)
	began[c.char] = c.cf
	ghost(c, c.cf, 11, c.cf.LookVector * 1.5, 0.45, 0.25)
	roll(c, c.floor, { from = 0.8, to = 4, count = 6, size = 2, life = 0.5, clear = 0.5 })
	vanish(c, 0.08)
end

-- the way he went, on the ground: from is where he began
local function trailOf(c: Context, now: CFrame): (CFrame, number)
	local from = began[c.char] or c.cf * CFrame.new(0, 0, 24)
	local way = (now.Position - from.Position) * Vector3.new(1, 0, 1)
	if way.Magnitude < 2 then
		return now, 2
	end
	return CFrame.lookAt(now.Position, now.Position + way), way.Magnitude
end

function umbral.pass(c: Context)
	-- his dash ends in this very frame, but only after its effects were asked for
	local beside = c.root.CFrame:ToObjectSpace(c.cf)
	RunService.PreRender:Wait()
	local now = c.root.CFrame * beside
	local line, length = trailOf(c, now)
	blow(
		c,
		{ side = "right", first = 14.5, hit = 17, last = 20, out = 1.6, slivers = 6 },
		{ cf = now * CFrame.new(0, 0.3, 0.5), radius = 5.2, tilt = 6, way = -1 },
		now
	)
	-- the run itself, low and as high as his shoulders. Only the last of it: the camera follows a dozen studs behind and
	-- would have the rest in its lens
	local seen = math.min(length, 8)
	for i = 1, 3 do
		local x, y = between(-0.9, 0.9), -2.1 + i * 0.75
		local back = line * CFrame.new(x * 1.5, y, seen * between(0.75, 1))
		streak(
			back.Position,
			line * Vector3.new(x, y, -0.5),
			between(0.4, 0.9),
			0.18,
			if i == 2 then EDGE else nil,
			0.7
		)
	end
	for i = 1, some(c, 3) do
		echo(c, line * CFrame.new(0, 0, length * i / 4), 0.35 + i * 0.1, 0.1 + i * 0.12)
	end
	-- the beat before the cuts: the light goes off his own screen, the floor tears open behind him and every cut that is
	-- to come stands as a hair of violet
	night(c, 0.8)
	local halfway = floorAt(c, line * Vector3.new(0, 0, length / 2))
	local along = CFrame.new(halfway) * line.Rotation
	Fx.crackMark(along, length * 1.05, 5.5, INK, 0.9)
	Fx.crackMark(along * CFrame.new(0, 0.05, 0), length, 1.6, EDGE, 0.45)
	for i = 1, some(c, 7) do
		local at = line * Vector3.new(between(-3.5, 3.5), between(-0.6, 1.4), length * (i - 0.5) / 7)
		local way = line:VectorToWorldSpace(Vector3.new(between(-1, 1), between(-1, 1), between(-0.3, 0.3)).Unit)
		Fx.line(at - way * 2.2, at + way * 2.2, 0.16, EDGE, 0.55)
	end
	-- everything he went through is marked, as wide as the wound will be
	for i = 1, some(c, 6) do
		local spot = line * Vector3.new(between(-3.5, 3.5), 0, length * (i - 0.5) / 6)
		Fx.scorch(floorAt(c, spot), between(2.4, 4), INK, 0.65)
	end
end

-- the blade is clean, and everything he went through comes open at once, front to back
function umbral.wound(c: Context)
	local line, length = trailOf(c, c.cf)
	began[c.char] = nil
	blow(
		c,
		{ side = "right", first = 39.5, hit = 42, last = 44, out = 0.7, slivers = 3 },
		{ cf = chest(c) * CFrame.new(0.8, 0, -0.6), radius = 3.6, tilt = 60, way = -1 }
	)
	local far = c.move.range * c.reach
	-- big ones beside and ahead of him, none where the camera stands; the ground says the rest
	local count = if c.mine then 6 else 4
	for i = 1, count do
		-- all of them in one frame, that is the blow
		task.spawn(function()
			local even = i % 2 == 0
			local x = (if even then 1 else -1) * between(1.6, 4.4)
			local at = line * CFrame.new(x, between(-0.9, 1.2), 5 - (8.5 + far) * (i - 0.5) / count)
			local lie = at
				* CFrame.Angles(0, rad(between(-25, 25)), rad(if even then between(25, 65) else between(-65, -25)))
			gash(lie, between(5, 7), between(1.4, 2), 0.14)
			splinter(c, at, 3, 2, 1, 180)
		end)
	end
	for i = 1, some(c, 6) do
		task.spawn(function()
			local spot = floorAt(c, line * Vector3.new(between(-4.5, 4.5), 0, length * i / 6))
			local turn = CFrame.new(spot) * line.Rotation * CFrame.Angles(0, rad(between(-35, 35)), 0)
			crack(turn, between(2.5, 4), 1.6, 0.3)
			sliver(spot, spot + Vector3.new(between(-0.8, 0.8), between(1.5, 3), 0), between(0.8, 1.6), 0.6, INK, 0.3)
		end)
	end
	-- and two great crescents across the way he went, one high one low
	for i, share in { 0.25, 0.7 } do
		local at = line * CFrame.new(0, 0.2, length * share) * CFrame.Angles(0, 0, rad(if i == 1 then 35 else -40))
		crescent(at, 4.6 + far * 0.2, 2.8, -110, 110, 0.16)
	end
	Fx.flare(steel(c, "right", 42) * Vector3.new(0, 0, -LONG), PALE, 1.8, 0.1)
end

---------------------------------------------------------------- E: knife fan

-- one shadow knife with a hair of light behind it. stick: it stays in the ground for a blink before it crumbles
local function knife(c: Context, from: Vector3, to: Vector3, time: number, stick: boolean)
	local look = towards(from, to)
	local scale = Vector3.new(1.9, between(2, 2.5), 0.8)
	local way = to - from
	local info = TweenInfo.new(time / c.speed, Enum.EasingStyle.Linear)
	local blade = Fx.mesh("fx_shard", look * LAY, scale, INK, MATTE)
	if blade then
		TweenService:Create(blade, info, { CFrame = blade.CFrame + way }):Play()
	end
	Fx.line(from, from + way * 0.85, 0.9, INK, time + 0.14)
	local tail = Fx.neon(Vector3.one * 0.05, look, EDGE)
	tail.Transparency = 1
	local front, back = Instance.new("Attachment"), Instance.new("Attachment")
	front.Position, back.Position = Vector3.new(0, 0, -1), Vector3.new(0, 0, -0.9)
	front.Parent, back.Parent = tail, tail
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = front, back
	beam.FaceCamera, beam.Segments, beam.Width0, beam.Width1 = true, 1, 0.42, 0
	beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
	beam.LightInfluence, beam.LightEmission = 0, 0.6
	beam.Color, beam.Transparency = ColorSequence.new(PALE, EDGE), NumberSequence.new(0, 0.5)
	beam.Parent = tail
	TweenService:Create(tail, info, { CFrame = look + way }):Play()
	-- it grows out of the hand, not back through him
	TweenService:Create(back, TweenInfo.new(0.07 / c.speed), { Position = Vector3.new(0, 0, 3.4) }):Play()
	after(c, time, function()
		TweenService:Create(back, TweenInfo.new(0.08 / c.speed), { Position = front.Position }):Play()
		Debris:AddItem(tail, 0.09 / c.speed)
		if blade then
			local thin = scale * Vector3.new(0.3, 1, 0.3)
			Fx.morph(blade, "fx_shard", (look + way) * LAY, thin, 0.3, if stick then 0.35 else 0)
		end
	end)
end

-- the lane of this move: how far it goes and how wide it is to each side
local function lane(c: Context): (number, number)
	local shape = c.move.shape
	if shape and shape.kind == "line" then
		return shape.front * (1 + c.reach), shape.halfWidth
	end
	return c.move.range * (1 + c.reach), 8
end

function umbral.fan(c: Context)
	local front, half = lane(c)
	if c.index == 1 then
		-- they leave the blade one by one while the arm opens from right to left, so the fan is as wide as his reach and
		-- stands clear of his back
		blow(
			c,
			{ side = "left", first = 11.5, hit = 13, last = 16, out = 0.8, slivers = 2 },
			{ cf = chest(c) * CFrame.new(0, 0.4, 0), radius = 3.6, tilt = -6, way = 1 }
		)
		for i = 0, 6 do
			local held = steel(c, "left", 12.4 + i * 0.45)
			after(c, i * 0.007, function()
				local to = c.cf * Vector3.new((half - 0.8) * (1 - i / 3), between(-0.9, 0.3), -front)
				knife(c, held * Vector3.new(0, 0, -LONG), to, 0.22, false)
			end)
		end
		Fx.flare(steel(c, "left", 13) * Vector3.new(0, 0, -LONG), EDGE, 1.8, 0.08)
		-- the sweep of the arm stays in the air as one crescent, ahead of him
		crescent(c.cf * CFrame.new(0, -0.3, -5) * CFrame.Angles(rad(-62), 0, 0), 4.6, 2.6, -105, 105, 0.14)
		return
	end
	-- both arms come down from over his head, and every knife stands in the ground of the lane that is hit
	for i, side in { "right", "left" } do
		blow(c, { side = side, first = 33.5, hit = 36, last = 38.5, out = 1, slivers = 3 }, {
			cf = chest(c) * CFrame.new(if i == 1 then 1.4 else -1.4, 1.4, -1),
			radius = 4,
			tilt = 84,
			way = 1,
		})
	end
	for i, turn in { 38, -38 } do
		local at = c.cf * CFrame.new(0, 0.4, -5.5 - i) * CFrame.Angles(0, 0, rad(turn))
		crescent(at, 3.8, 2.4, -115, 115, 0.14)
	end
	for i = 0, 8 do
		local x = -1 + i / 4
		local held = steel(c, if x < 0 then "left" else "right", 36)
		local far = front * (0.38 + 0.29 * (i % 3)) + between(-0.8, 0.8)
		local foot = floorAt(c, c.cf * Vector3.new(x * (half - 0.8), 0, -far))
		local time = 0.12 + far * 0.004
		knife(c, held * Vector3.new(0, 0, -LONG), foot + UP * 0.45, time, true)
		after(c, time + 0.06, function()
			tooth(c, CFrame.new(foot) * c.cf.Rotation, 0.7, between(1.8, 3), 0.3)
			crack(CFrame.new(foot) * CFrame.Angles(0, between(0, 6), 0), 3.4, 2.2, 0.5)
		end)
		after(c, time, function()
			Fx.scorch(foot, between(1.4, 2.2), INK, 0.6)
			if c.mine or i % 2 == 0 then
				Fx.dust(foot, 2, DUSK, 0.4, 2)
			end
		end)
	end
end

function umbral.land(c: Context)
	roll(c, c.floor, { from = 1.4, to = 4, count = 7, size = 1.7, life = 0.5, clear = 0.5 })
end

---------------------------------------------------------------- R: smoke veil

-- the bomb at the end of the raised fist, already leaking, until it is thrown
function umbral.bomb(c: Context)
	local ball = Fx.neon(Vector3.one * 0.4, c.hand(), INK)
	Fx.soft(ball, EDGE, 0.9)
	local leak = Instance.new("ParticleEmitter")
	leak.Texture, leak.Color = Fx.TEX.wisp, ColorSequence.new(EDGE, DUSK)
	leak.LightEmission, leak.LightInfluence = 0.2, 0
	leak.Size = NumberSequence.new(0.35, 0.9)
	leak.Transparency = NumberSequence.new(0.35, 1)
	leak.Lifetime, leak.Speed = NumberRange.new(0.2, 0.35), NumberRange.new(0.5, 2)
	leak.SpreadAngle, leak.Rotation = Vector2.new(180, 180), NumberRange.new(0, 360)
	leak.Rate, leak.TimeScale = some(c, 50), c.speed
	leak.Parent = ball
	local passed = 0
	local step: RBXScriptConnection? = nil
	local function drop()
		if step then
			step:Disconnect()
			step = nil
			leak.Enabled = false
			ball.Transparency = 1
			Debris:AddItem(ball, 0.4 / c.speed)
		end
	end
	step = RunService.PreRender:Connect(function(dt)
		passed += dt * c.speed
		if passed > 0.225 then
			drop()
			return
		end
		ball.CFrame = c.hand() * CFrame.new(0, -0.55, 0)
		ball.Size = Vector3.one * math.min(0.4 + passed * 6, 1)
	end)
	c.cleanup(drop)
end

function umbral.smash(c: Context)
	local at = floorAt(c, steel(c, "right", 14).Position)
	local _, radius = area(c)
	Fx.flare(at + UP * 0.5, PALE, 2.6, 0.1)
	crack(CFrame.new(at) * c.cf.Rotation * CFrame.Angles(0, rad(between(-30, 30)), 0), 4, 3, 0.4)
	stain(c, at, 4.5, 0.9)
	splinter(c, CFrame.new(at + UP * 0.3) * c.cf.Rotation, 8, 4.5, 2.5, 80)
	-- it bursts where it fell, then the front of it runs out round him as far as the veil will hang. It starts well away
	-- from him, he has to be seen as he jumps back
	roll(c, at, { from = 1, to = 4.5, count = 7, size = 3, life = 0.6, rise = 35 })
	for wave = 1, 2 do
		after(c, 0.05 * wave, function()
			local from, to = radius * 0.3 * wave, radius * (if wave == 1 then 0.68 else 0.92)
			roll(c, c.floor, { from = from, to = to, count = 9 + wave * 2, size = 4, life = 0.9, clear = 0.36 })
		end)
	end
end

---------------------------------------------------------------- C: mirror of night

-- both blades in his own shadow: it spreads out from under him to both sides
function umbral.stab(c: Context)
	stain(c, c.floor, 5, 0.95)
	for _, side in { "right", "left" } do
		local at = floorAt(c, steel(c, side, 12).Position)
		local out = CFrame.new(at) * c.cf.Rotation * CFrame.Angles(0, rad(if side == "right" then -70 else 70), 0)
		crack(out * CFrame.new(0, 0, -1), 4, 2, 0.35)
		splinter(c, CFrame.new(at + UP * 0.2) * c.cf.Rotation, 4, 2, 1.4, 80)
		Fx.dust(at, 2.4, DUSK, 0.45, some(c, 4))
		Fx.flare(at + UP * 0.3, PALE, 1.5, 0.08)
	end
end

-- the shadow holds on to him: threads stretch from the ground to his shoulders while he pulls, and snap
function umbral.strain(c: Context)
	for i = 1, some(c, 9) do
		after(c, i * 0.024, function()
			local side = if i % 2 == 0 then 1 else -1
			local foot = floorAt(c, c.cf * Vector3.new(side * between(1.4, 4.2), 0, between(-2.8, 0.6)))
			local hold = middle(c, 12 + i * 1.5) * Vector3.new(side * between(0.4, 1.4), between(0.2, 0.9), 0)
			streak(foot, hold, between(0.25, 0.5), 0.14, if i % 3 == 0 then EDGE else nil, 0.2)
		end)
	end
end

function umbral.rip(c: Context)
	local floor, radius = area(c)
	for i, side in { "right", "left" } do
		local way = if i == 1 then 1 else -1
		blow(
			c,
			{ side = side, first = 27, hit = 30, last = 34, out = 2, slivers = 6, stay = 0.08 },
			{ cf = c.cf * CFrame.new(way * 2.6, 0.4, -0.8), radius = 3.8, tilt = 84 * way, way = way }
		)
		-- two of him step out sideways and settle into the clones the server makes, the right one a moment earlier
		after(c, if way == 1 then 0 else 0.04, function()
			local root = c.cf * CFrame.new(way * 1.8, 0, 0) * CFrame.Angles(0, rad(-way * 25), 0)
			ghost(c, root, 31, c.cf.RightVector * way * 3.6, 0.6, 0.12)
		end)
		local at = floorAt(c, steel(c, side, 26).Position)
		splinter(c, CFrame.new(at) * c.cf.Rotation, 6, 5, 1.5, 40)
		crack(
			CFrame.new(at) * c.cf.Rotation * CFrame.Angles(0, rad(-70 * way), 0) * CFrame.new(0, 0, -2.6),
			6.5,
			2.4,
			0.4
		)
	end
	-- the torn shadow runs out to the edge of the hit and stands up there in rags
	roll(
		c,
		floor.Position,
		{ from = radius * 0.3, to = radius * 0.92, count = 14, size = 3, life = 0.75, clear = 0.45 }
	)
	local count = some(c, 11)
	for i = 1, count do
		after(c, between(0.03, 0.1), function()
			local turn = floor * CFrame.Angles(0, rad(i * 360 / count + between(-14, 14)), 0)
			local foot = floorAt(c, turn * Vector3.new(0, 0, -radius * between(0.55, 0.95)))
			local lean = turn.LookVector * between(0, 1.2)
			local tall = between(2, 5)
			sliver(foot, foot + UP * tall + lean, tall * 0.5, between(0.5, 0.9), if i % 4 == 0 then EDGE else INK, 0.4)
		end)
	end
end

---------------------------------------------------------------- X: thousand shadows

function umbral.nightfall(c: Context)
	night(c, 2.75)
	stain(c, c.floor, 3.5, 1.2)
	after(c, 0.3, function()
		stain(c, c.floor, 6.5, 1.4)
	end)
	-- the dark climbs up round him in a slow turning cage, as high as he will hang
	for i = 1, some(c, 13) do
		after(c, 0.06 * i, function()
			local turn = ground(c, 0) * CFrame.Angles(0, rad(i * 137), 0)
			local from = turn * CFrame.new(0, 0, -between(3, 5.5))
			local to = turn * CFrame.Angles(0, rad(30), 0) * CFrame.new(0, between(5, 8.5), -between(1.6, 2.6))
			local colour = if i % 5 == 0 then EDGE else INK
			sliver(from.Position, to.Position, between(1, 2.8), between(0.4, 0.9), colour, between(0.6, 0.9))
		end)
	end
end

-- everything is drawn into him, up where he hangs
function umbral.fold(c: Context)
	local heart = CFrame.new(middle(c, 64).Position)
	local count = some(c, 12)
	for i = 1, count do
		after(c, between(0, 0.07), function()
			local turn = heart * CFrame.Angles(0, rad(i * 360 / count), 0) * CFrame.Angles(rad(between(-50, 50)), 0, 0)
			local from = turn * Vector3.new(0, 0, -between(4.5, 7.5))
			streak(
				from,
				heart.Position:Lerp(from, 0.18),
				between(0.25, 0.6),
				0.12,
				if i % 4 == 0 then EDGE else nil,
				0.75
			)
		end)
	end
end

function umbral.needles(c: Context)
	local floor, radius = area(c)
	local heart = middle(c, 70)
	Fx.flare((heart * CFrame.new(0, 0, -1)).Position, EDGE, 3, 0.12)
	for i, side in { "right", "left" } do
		blow(c, { side = side, first = 67, hit = 70, last = 72, out = 1.8, slivers = 5, stay = 0.08 }, {
			cf = c.cf * CFrame.new(0, 2, -0.5),
			radius = 5,
			tilt = if i == 1 then 24 else -58,
			way = if i == 1 then -1 else 1,
		})
	end
	splinter(c, CFrame.new(heart.Position) * c.cf.Rotation, 7, 5, 3, 180)
	-- the edge of what is hit, at once; then the thousand fall all over it
	roll(
		c,
		floor.Position,
		{ from = radius * 0.62, to = radius * 0.94, count = 14, size = 3.2, life = 0.7, clear = 0.45 }
	)
	local count = some(c, 30)
	for i = 1, count do
		after(c, 0.4 * (i - 1) / count, function()
			-- the last piece of the area is dealt out in a spiral, so they lie even however many there are
			local out = radius * 0.97 * math.sqrt((i - 0.5) / count)
			local spot = floor * CFrame.Angles(0, rad(i * 137.5), 0) * Vector3.new(0, 0, -out)
			local foot = floorAt(c, spot)
			local time = 0.13
			knife(c, foot + Vector3.new(between(-3, 3), 20, between(-3, 3)), foot + UP * 0.5, time, true)
			after(c, time, function()
				if i % 3 == 0 then
					Fx.dust(foot, 2.4, DUSK, 0.4, some(c, 3))
				else
					Fx.scorch(foot, between(1.4, 2.4), INK, 0.6)
				end
			end)
		end)
	end
end

-- gone from one place and there in another: the clip jumps over these frames, and only this hides it
function umbral.blink(c: Context)
	local from, to = 81, 86
	if c.index == 3 then
		from, to = 96, 101
	end
	ghost(c, c.cf, from, Vector3.new(0, 0.5, 0), 0.4, 0.2)
	Fx.wisps(middle(c, from).Position, DUSK, some(c, 4), 1.8, 3)
	vanish(c, 0.085)
	after(c, 0.06, function()
		local at = middle(c, to)
		Fx.wisps(at.Position, DUSK, some(c, 4), 1.8, 3)
		splinter(c, CFrame.new(at.Position) * c.cf.Rotation, 4, 2.2, 1, 180)
	end)
end

-- he cuts from one side, his shadows do the same from two others
function umbral.strike(c: Context)
	local low = c.index == 2
	local hit = if low then 91 else 106
	local side = if low then "right" else "left"
	local b: Blow = { side = side, first = hit - 2.5, hit = hit, last = hit + 3.5, out = 2, slivers = 5 }
	blow(c, b, {
		cf = chest(c) * CFrame.new(if low then -1.4 else 1.4, if low then -0.6 else 1, -2),
		radius = 6.5,
		tilt = if low then 14 else -56,
		way = if low then -1 else 1,
	})
	local floor, radius = area(c)
	local heart = CFrame.new(floor.X, c.cf.Y, floor.Z) * c.cf.Rotation
	for i, angle in if low then { 70, 265 } else { 20, 215 } do
		after(c, 0.03 * i, function()
			-- each stands in the area and runs inwards
			local at = heart * CFrame.Angles(0, rad(angle), 0) * CFrame.new(0, 0, radius * 0.6)
			ghost(c, at, hit, at.LookVector * 4, 0.35, 0.2)
			local theirs = table.clone(b)
			theirs.slivers = 3
			blow(
				c,
				theirs,
				{ cf = at * CFrame.new(0, 0, -2), radius = 6.5, tilt = 14, way = if i == 1 then 1 else -1 },
				at
			)
		end)
	end
end

function umbral.fall(c: Context)
	local floor, radius = area(c)
	local held = steel(c, "right", 138)
	local at = floorAt(c, held.Position)
	-- the line he came down on
	local high = middle(c, 131).Position
	streak(high, at, 1.4, 0.2, PALE, 0.75)
	Fx.flare(at + UP * 0.6, PALE, 3, 0.1)
	stain(c, at, 4, 1.1)
	splinter(c, CFrame.new(at + UP * 0.3) * c.cf.Rotation, 8, 5, 3, 80)
	roll(c, at, { from = 1.5, to = 5, count = 7, size = 2.4, life = 0.6 })
	-- from the blade the night breaks open over everything ahead of him
	local way = CFrame.lookAt(at, Vector3.new(floor.X, at.Y, floor.Z))
	for i = -2, 2 do
		local long = radius * (if i == 0 then 0.9 else between(0.45, 0.7))
		crack(
			way * CFrame.Angles(0, rad(i * 27 + between(-6, 6)), 0) * CFrame.new(0, 0, -long * 0.5 - 1),
			long,
			2.6,
			0.55
		)
	end
	after(c, 0.05, function()
		stain(c, floor.Position, radius * 0.55, 1.2)
		roll(
			c,
			floor.Position,
			{ from = radius * 0.45, to = radius * 0.94, count = 18, size = 4, life = 0.95, clear = 0.4 }
		)
	end)
	-- black teeth, one after the other the further they are from the blade, no two alike, all leaning away from it
	local count = some(c, 26)
	for i = 1, count do
		local out = radius * 0.93 * math.sqrt((i - 0.5) / count)
		local spot = floor * CFrame.Angles(0, rad(i * 137.5 + between(-10, 10)), 0) * Vector3.new(0, 0, -out)
		local gap = (spot - at) * Vector3.new(1, 0, 1)
		-- none under him, he stands there
		if gap.Magnitude > 4 and ((spot - c.floor) * Vector3.new(1, 0, 1)).Magnitude > 3.5 then
			after(c, gap.Magnitude / 170, function()
				local foot = floorAt(c, spot)
				local lean = CFrame.lookAlong(foot - UP * 0.35, gap.Unit)
					* CFrame.Angles(rad(between(-38, -12)), 0, rad(between(-14, 14)))
				tooth(c, lean, between(0.8, 2), between(0.7, 1.9), between(0.3, 0.5))
				if i % 4 == 0 then
					sliver(foot, foot + UP * between(3, 5) + gap.Unit, between(0.8, 1.6), 0.6, EDGE, 0.35)
				end
			end)
		end
	end
end

---------------------------------------------------------------- the two blows of a jump

-- in the air: once for every hit of it. The right blade down across, then the left one up out of the same turn
function umbral.air1(c: Context)
	local right = c.index == 1
	local hit = if right then 10 else 17
	blow(c, {
		side = if right then "right" else "left",
		first = hit - 2.5,
		hit = hit,
		last = hit + 2.5,
		out = 1,
		slivers = 4,
	}, { cf = chest(c) * CFrame.new(0, 0.3, -1.2), radius = 5.4, tilt = if right then 28 else -24, way = 1 })
end

-- the fall that ends on the ground: both blades shut like shears, and the ground opens along the same cross
function umbral.air2(c: Context)
	local floor, radius = area(c)
	for i, side in { "right", "left" } do
		blow(c, { side = side, first = 20.5, hit = 23, last = 23.5, out = 0.9, slivers = 4, stay = 0.07 }, {
			cf = chest(c) * CFrame.new(if i == 1 then 0.8 else -0.8, 0.2, -1.4),
			radius = 5,
			tilt = if i == 1 then 60 else -60,
			way = 1,
		})
	end
	local point = steel(c, "right", 23):Lerp(steel(c, "left", 23), 0.5) * Vector3.new(0, 0, -LONG)
	local at = floorAt(c, point)
	local way = CFrame.new(at) * c.cf.Rotation
	Fx.flare(at + UP * 0.5, PALE, 2.2, 0.08)
	stain(c, at, 3.2, 0.8)
	for i = -1, 1, 2 do
		crack(way * CFrame.Angles(0, rad(i * 38 + between(-5, 5)), 0), radius * between(0.75, 0.9), 2.2, 0.35)
	end
	splinter(c, way + UP * 0.2, 8, 3.6, 2.6, 85)
	Fx.dust(at, 2.6, DUSK, 0.45, some(c, 4))
	-- low round his feet, the last of it stands where the blow ends
	roll(
		c,
		floor.Position,
		{ from = radius * 0.35, to = radius * 0.92, count = 11, size = 2.4, life = 0.6, clear = 0.48 }
	)
	-- splinters of the ground thrown out past the blades, uneven
	for i = 1, some(c, 7) do
		after(c, between(0.02, 0.07), function()
			local out = way * CFrame.Angles(0, rad(between(-75, 75)), 0)
			local foot = floorAt(c, out * Vector3.new(0, 0, -between(1, radius * 0.45)))
			local to = foot + out.LookVector * between(0.6, 1.6) + UP * between(1, 2.6)
			sliver(foot, to, between(0.5, 1.3), between(0.4, 0.8), if i % 4 == 0 then EDGE else INK, between(0.25, 0.4))
		end)
	end
end

return umbral
