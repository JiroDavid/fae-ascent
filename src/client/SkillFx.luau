--!strict
-- everything a move throws into the world: slashes, sparks, fire and runes
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local FxMesh = require(Shared.FxMesh)
local Moves = require(Shared.Data.Moves)
-- the textures of art/fx_textures_boss.py, shared with the bosses
local OWNED = require(Shared.Data.BossFx).TEXTURES

local FEET = 2.8
local EMBER = Color3.fromRGB(255, 112, 36)
local GOLD = Color3.fromRGB(255, 206, 110)
local CHAR = Color3.fromRGB(52, 34, 30)
local Fx = {}
Fx.PALE = Color3.fromRGB(230, 215, 255)
-- effect textures v2, white so the emitter colour tints them (art/fx_textures_v2.py, ids in art/out/ids_weapons_v2.json)
Fx.TEX = {
	streak = "rbxassetid://76010056895175",
	spark = "rbxassetid://99095404172095",
	flare = "rbxassetid://76202895184569",
	wisp = "rbxassetid://84454343674612",
	ring = "rbxassetid://123541174507342",
	-- v4 (art/fx_fire_v4.py): the first three are 4x4 moving pictures, blast and flame carry their own colours
	blast = "rbxassetid://94210030034105",
	flame = "rbxassetid://124691413836035",
	puff = "rbxassetid://80829920443928",
	burst = "rbxassetid://85969908578469",
	scorch = "rbxassetid://137877100226130",
	-- hairs across a beam, the same all along it (art/fx_trail_v4.py)
	brush = "rbxassetid://136086340894632",
}

local function owned(key: string): string
	return "rbxassetid://" .. tostring(OWNED[key])
end

function Fx.neon(size: Vector3, cf: CFrame, color: Color3, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	if shape then
		p.Shape = shape
	end
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = Enum.Material.Neon
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Parent = workspace
	return p
end

-- a ray that looks for the ground and goes through everybody who stands on it
function Fx.groundOnly(caster: Model?): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.RespectCanCollide = true
	local through: { Instance } = if caster then { caster } else {}
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(through, player.Character)
		end
	end
	for _, name in { "Dummies", "Mobs", "Npcs", "Fields", "Performer" } do
		local found = workspace:FindFirstChild(name)
		if found then
			table.insert(through, found)
		end
	end
	params.FilterDescendantsInstances = through
	return params
end

-- after is the wait before it starts; both follow the lab's slow motion here, so do not divide them by c.speed
function Fx.fade(p: BasePart, time: number, goal: { [string]: any }, after: number?)
	goal.Transparency = 1
	-- never set in the main game
	local speed = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	local wait = (after or 0) / speed
	time /= speed
	local info = TweenInfo.new(time, Enum.EasingStyle.Quart, Enum.EasingDirection.Out, 0, false, wait)
	TweenService:Create(p, info, goal):Play()
	Debris:AddItem(p, time + wait)
end

function Fx.sparks(position: Vector3, color: Color3, count: number, speed: number)
	local anchor = Fx.neon(Vector3.one * 0.2, CFrame.new(position), color)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	-- the star pressed flat along its way is a thin line, not a star
	e.Texture = Fx.TEX.spark
	e.Color = ColorSequence.new(Fx.PALE, color)
	e.LightEmission = 1
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Squash = NumberSequence.new(1.8)
	e.Size = NumberSequence.new(1.2, 0)
	e.Speed = NumberRange.new(speed * 0.4, speed)
	e.Lifetime = NumberRange.new(0.25, 0.6)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = 4
	e.Rate = 0
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, 1)
end

-- a Blender mesh in the world, or nil when the meshes are not in this place
function Fx.mesh(name: string, cf: CFrame, scale: Vector3 | number, color: Color3, material: Enum.Material?): MeshPart?
	return FxMesh.make(name, cf, scale, color, material)
end

-- tweens a mesh so its own origin ends at cf with the given scale, and fades it out
function Fx.morph(p: BasePart, name: string, cf: CFrame, scale: Vector3 | number, time: number, after: number?)
	local at, size = FxMesh.fit(name, cf, scale)
	Fx.fade(p, time, { CFrame = at, Size = size }, after)
end

Fx.fit = FxMesh.fit
Fx.has = FxMesh.has

local function pace(): number
	-- never set in the main game
	return (workspace:GetAttribute("LabSpeed") :: number?) or 1
end

-- the player's Effects setting: the hit is still shown, the decoration is halved
function Fx.thin(count: number): number
	local player = Players.LocalPlayer
	return if player and player:GetAttribute("Effects") == false then math.ceil(count / 2) else count
end

type Kind = { key: string, grid: number?, glow: number, weight: number, flat: boolean?, squash: number? }
local KINDS: { [string]: Kind } = {
	chip = { key = "chip_2x2", grid = 2, glow = 0, weight = 55 },
	splinter = { key = "splinter_2x2", grid = 2, glow = 0, weight = 50, flat = true },
	bristle = { key = "bristle_2x2", grid = 2, glow = 0.2, weight = 40, flat = true },
	leaf = { key = "leaf", glow = 0.1, weight = 14 },
	ember = { key = "ember", glow = 0.8, weight = 30, flat = true, squash = 1.1 },
	drop = { key = "drop", glow = 0.35, weight = 60, flat = true },
}

-- small things knocked off along -Z of at: they fly, fall and are gone. far is roughly how many studs they reach
function Fx.fling(
	at: CFrame,
	kind: string,
	color: Color3,
	count: number,
	far: number,
	size: number,
	spread: number?,
	life: number?
)
	local k = KINDS[kind] or KINDS.chip
	local span = life or 0.4
	local anchor = Fx.neon(Vector3.one * 0.2, at, color)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = owned(k.key)
	if k.grid then
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2
		e.FlipbookFramerate = NumberRange.new(0)
		e.FlipbookStartRandom = true
	end
	e.Color = ColorSequence.new(color)
	e.LightEmission, e.LightInfluence = k.glow, if k.glow > 0.3 then 0 else 0.7
	-- the pictures do not fill their frame, so a grain is asked for bigger than it is seen
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, size * 1.3),
		NumberSequenceKeypoint.new(0.7, size),
		NumberSequenceKeypoint.new(1, size * 0.3),
	})
	e.Lifetime = NumberRange.new(span * 0.6, span)
	local speed = far / span * 2
	e.Speed = NumberRange.new(speed * 0.45, speed)
	e.Drag = 5
	e.Acceleration = Vector3.new(0, -k.weight, 0)
	e.EmissionDirection = Enum.NormalId.Front
	local wide = spread or 40
	e.SpreadAngle = Vector2.new(wide, wide)
	if k.flat then
		e.Orientation = Enum.ParticleOrientation.VelocityParallel
		e.Squash = NumberSequence.new(k.squash or 0)
		-- the ember is drawn on the diagonal
		e.Rotation = NumberRange.new(if kind == "ember" then 45 else 0)
	else
		e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-360, 360)
	end
	e.ZOffset = 0.6
	e.Rate = 0
	e.TimeScale = pace()
	e.Parent = anchor
	e:Emit(Fx.thin(count))
	Debris:AddItem(anchor, span / pace() + 0.15)
end

-- one picture standing at a place for a moment, facing the camera
local function still(
	at: Vector3,
	key: string,
	color: Color3,
	from: number,
	to: number,
	life: number,
	clear: number,
	glow: number
): ParticleEmitter
	local anchor = Fx.neon(Vector3.one * 0.2, CFrame.new(at), color)
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color = owned(key), ColorSequence.new(color)
	e.LightEmission, e.LightInfluence = glow, 0
	e.Size = NumberSequence.new(from, to)
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, clear),
		NumberSequenceKeypoint.new(0.6, clear + (1 - clear) * 0.4),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime, e.Speed = NumberRange.new(life), NumberRange.new(0.01)
	e.Rotation = NumberRange.new(0, 360)
	e.ZOffset = 1.2
	e.Rate = 0
	e.TimeScale = pace()
	e.Parent = anchor
	e:Emit(1)
	Debris:AddItem(anchor, life / pace() + 0.15)
	return e
end

-- the moment two things touch: two frames of soft light and a ring that opens out of it
function Fx.contact(at: Vector3, color: Color3, size: number)
	still(at, "ember", color:Lerp(Color3.new(1, 1, 1), 0.55), size * 0.9, size * 0.7, 0.05, 0.05, 0.6)
	still(at, "dust_ring", color, size * 0.35, size * 1.25, 0.14, 0.3, 0.35)
end

-- a soft light that swells and goes, where a ball of light would stand
function Fx.glow(at: Vector3, color: Color3, size: number, time: number)
	still(at, "ember", color, size * 0.5, size, time, 0.45, 0.6)
end

-- hides a moving part and lets a small soft light travel in its place
function Fx.soft(p: BasePart, color: Color3, size: number)
	p.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Name = "Soft"
	e.Texture, e.Color = owned("ember"), ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.2), color)
	e.LightEmission, e.LightInfluence = 0.7, 0
	e.Size = NumberSequence.new(size * 1.6, size * 0.6)
	e.Transparency = NumberSequence.new(0.1, 1)
	e.Lifetime, e.Speed = NumberRange.new(0.08), NumberRange.new(0)
	e.LockedToPart = true
	e.Rate = 60
	e.TimeScale = pace()
	e.Parent = p
end

type Arc = {
	radius: number,
	thick: number,
	-- degrees round the look of its frame, 0 is up, positive to the right
	from: number,
	to: number,
	body: Color3,
	edge: Color3?,
	stay: number?,
	gone: number?,
	draw: number?,
	clear: number?,
	texture: string?,
}

-- a solid crescent with a lit outer rim, standing in the plane across the look of cf. It is swept in, stands and goes
function Fx.arc(cf: CFrame, a: Arc)
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(cf.Position), a.body)
	anchor.Transparency, anchor.Name = 1, "Arc"
	local STEPS = 14
	local layers = { { colour = a.body, share = 1, out = 0, clear = a.clear or 0.04, glow = 0 } }
	if a.edge then
		table.insert(layers, { colour = a.edge, share = 0.22, out = 0.5, clear = 0, glow = 0.6 })
	end
	local beams: { { beam: Beam, k: number, clear: number } } = {}
	for i, layer in layers do
		local before: Attachment? = nil
		local narrow = 0
		for k = 0, STEPS do
			local x = k / STEPS
			local turn = math.rad(a.from + (a.to - a.from) * x)
			local out = cf:VectorToWorldSpace(Vector3.new(math.sin(turn), math.cos(turn), 0))
			local along = cf:VectorToWorldSpace(Vector3.new(math.cos(turn), -math.sin(turn), 0))
			local full = a.thick * math.max(0.02, math.sin(math.pi * x)) ^ 0.8
			local at = Instance.new("Attachment")
			at.CFrame = CFrame.fromMatrix(out * (a.radius + full * layer.out), along, out)
			at.Parent = anchor
			local width = full * layer.share
			if before then
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = before, at
				beam.FaceCamera, beam.Segments = false, 4
				local curve = a.radius * math.rad(math.abs(a.to - a.from)) / STEPS / 3
				beam.CurveSize0, beam.CurveSize1 = curve, curve
				beam.Width0, beam.Width1 = narrow, width
				beam.Color = ColorSequence.new(layer.colour)
				beam.LightInfluence, beam.LightEmission = 0, layer.glow
				beam.ZOffset = i * 0.1
				if a.texture then
					beam.Texture, beam.TextureSpeed, beam.TextureMode = a.texture, 0, Enum.TextureMode.Stretch
				end
				beam.Parent = anchor
				table.insert(beams, { beam = beam, k = k, clear = layer.clear })
			end
			before, narrow = at, width
		end
	end
	local draw, stay, gone = a.draw or 0.05, a.stay or 0.12, a.gone or 0.18
	local passed = 0
	local function show()
		local reach = math.min(passed / draw, 1) * STEPS
		local away = math.clamp((passed - draw - stay) / gone, 0, 1)
		for _, one in beams do
			local there = math.clamp(reach - one.k + 1, 0, 1)
			one.beam.Transparency = NumberSequence.new(1 - (1 - one.clear) * there * (1 - away))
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

type Surge = { from: number, to: number, height: number, time: number, body: Color3, foam: Color3 }

-- a wave that rolls out over the ground round a place: a standing wall of water with a foam edge, highest half way
function Fx.surge(centre: Vector3, o: Surge)
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(centre), o.body)
	anchor.Transparency, anchor.Name = 1, "Surge"
	local SIDES = 24
	local low: { Attachment }, high: { Attachment } = {}, {}
	local wall: { Beam }, foam: { Beam } = {}, {}
	for k = 0, SIDES do
		for _, list in { low, high } do
			local at = Instance.new("Attachment")
			at.Parent = anchor
			list[k + 1] = at
		end
	end
	for k = 1, SIDES do
		for _, row in
			{
				{ list = low, into = wall, colour = o.body, glow = 0.15 },
				{ list = high, into = foam, colour = o.foam, glow = 0.45 },
			}
		do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = row.list[k], row.list[k + 1]
			beam.FaceCamera, beam.Segments = false, 3
			beam.Color = ColorSequence.new(row.colour)
			beam.LightInfluence, beam.LightEmission = 0.3, row.glow
			beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
			beam.Parent = anchor
			row.into[k] = beam
		end
	end
	local passed = 0
	local function show()
		local t = math.clamp(passed / o.time, 0, 1)
		local radius = o.from + (o.to - o.from) * (1 - (1 - t) ^ 2)
		local tall = o.height * math.sin(math.pi * (0.12 + 0.88 * t))
		local away = math.clamp((t - 0.6) / 0.4, 0, 1)
		local curve = radius * math.pi * 2 / SIDES / 3
		for k = 0, SIDES do
			local turn = k / SIDES * math.pi * 2
			local out = Vector3.new(math.cos(turn), 0, math.sin(turn))
			local along = Vector3.new(-out.Z, 0, out.X)
			-- uneven along its length, or it is a fence
			local own = tall * (0.82 + 0.18 * math.sin(k % SIDES * 2.3 + t * 9))
			low[k + 1].CFrame = CFrame.fromMatrix(out * radius + Vector3.yAxis * own / 2, along, Vector3.yAxis)
			high[k + 1].CFrame = CFrame.fromMatrix(out * radius * 1.03 + Vector3.yAxis * own, along, Vector3.yAxis)
		end
		for k = 1, SIDES do
			local own = tall * (0.82 + 0.18 * math.sin(k * 2.3 + t * 9))
			wall[k].Width0, wall[k].Width1, foam[k].Width0, foam[k].Width1 = own, own, 0.7, 0.7
			wall[k].CurveSize0, wall[k].CurveSize1, foam[k].CurveSize0, foam[k].CurveSize1 = curve, curve, curve, curve
			wall[k].Transparency = NumberSequence.new(0.12 + 0.88 * away)
			foam[k].Transparency = NumberSequence.new(away)
		end
	end
	show()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * pace()
		if passed >= o.time or not anchor.Parent then
			link:Disconnect()
			anchor:Destroy()
			return
		end
		show()
	end)
end

type Arc = {
	radius: number,
	thick: number,
	-- degrees round the look of its frame, 0 is up, positive to the right
	from: number,
	to: number,
	body: Color3,
	edge: Color3?,
	stay: number?,
	gone: number?,
	draw: number?,
	clear: number?,
	texture: string?,
}

-- a solid crescent with a lit outer rim, standing in the plane across the look of cf. It is swept in, stands and goes
function Fx.arc(cf: CFrame, a: Arc)
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(cf.Position), a.body)
	anchor.Transparency, anchor.Name = 1, "Arc"
	local STEPS = 14
	local layers = { { colour = a.body, share = 1, out = 0, clear = a.clear or 0.04, glow = 0 } }
	if a.edge then
		table.insert(layers, { colour = a.edge, share = 0.22, out = 0.5, clear = 0, glow = 0.6 })
	end
	local beams: { { beam: Beam, k: number, clear: number } } = {}
	for i, layer in layers do
		local before: Attachment? = nil
		local narrow = 0
		for k = 0, STEPS do
			local x = k / STEPS
			local turn = math.rad(a.from + (a.to - a.from) * x)
			local out = cf:VectorToWorldSpace(Vector3.new(math.sin(turn), math.cos(turn), 0))
			local along = cf:VectorToWorldSpace(Vector3.new(math.cos(turn), -math.sin(turn), 0))
			local full = a.thick * math.max(0.02, math.sin(math.pi * x)) ^ 0.8
			local at = Instance.new("Attachment")
			at.CFrame = CFrame.fromMatrix(out * (a.radius + full * layer.out), along, out)
			at.Parent = anchor
			local width = full * layer.share
			if before then
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = before, at
				beam.FaceCamera, beam.Segments = false, 4
				local curve = a.radius * math.rad(math.abs(a.to - a.from)) / STEPS / 3
				beam.CurveSize0, beam.CurveSize1 = curve, curve
				beam.Width0, beam.Width1 = narrow, width
				beam.Color = ColorSequence.new(layer.colour)
				beam.LightInfluence, beam.LightEmission = 0, layer.glow
				beam.ZOffset = i * 0.1
				if a.texture then
					beam.Texture, beam.TextureSpeed, beam.TextureMode = a.texture, 0, Enum.TextureMode.Stretch
				end
				beam.Parent = anchor
				table.insert(beams, { beam = beam, k = k, clear = layer.clear })
			end
			before, narrow = at, width
		end
	end
	local draw, stay, gone = a.draw or 0.05, a.stay or 0.12, a.gone or 0.18
	local passed = 0
	local function show()
		local reach = math.min(passed / draw, 1) * STEPS
		local away = math.clamp((passed - draw - stay) / gone, 0, 1)
		for _, one in beams do
			local there = math.clamp(reach - one.k + 1, 0, 1)
			one.beam.Transparency = NumberSequence.new(1 - (1 - one.clear) * there * (1 - away))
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

type Surge = { from: number, to: number, height: number, time: number, body: Color3, foam: Color3 }

-- a wave that rolls out over the ground round a place: a standing wall of water with a foam edge, highest half way
function Fx.surge(centre: Vector3, o: Surge)
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(centre), o.body)
	anchor.Transparency, anchor.Name = 1, "Surge"
	local SIDES = 24
	local low: { Attachment }, high: { Attachment } = {}, {}
	local wall: { Beam }, foam: { Beam } = {}, {}
	for k = 0, SIDES do
		for _, list in { low, high } do
			local at = Instance.new("Attachment")
			at.Parent = anchor
			list[k + 1] = at
		end
	end
	for k = 1, SIDES do
		for _, row in
			{
				{ list = low, into = wall, colour = o.body, glow = 0.15 },
				{ list = high, into = foam, colour = o.foam, glow = 0.45 },
			}
		do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = row.list[k], row.list[k + 1]
			beam.FaceCamera, beam.Segments = false, 3
			beam.Color = ColorSequence.new(row.colour)
			beam.LightInfluence, beam.LightEmission = 0.3, row.glow
			beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
			beam.Parent = anchor
			row.into[k] = beam
		end
	end
	local passed = 0
	local function show()
		local t = math.clamp(passed / o.time, 0, 1)
		local radius = o.from + (o.to - o.from) * (1 - (1 - t) ^ 2)
		local tall = o.height * math.sin(math.pi * (0.12 + 0.88 * t))
		local away = math.clamp((t - 0.6) / 0.4, 0, 1)
		local curve = radius * math.pi * 2 / SIDES / 3
		for k = 0, SIDES do
			local turn = k / SIDES * math.pi * 2
			local out = Vector3.new(math.cos(turn), 0, math.sin(turn))
			local along = Vector3.new(-out.Z, 0, out.X)
			-- uneven along its length, or it is a fence
			local own = tall * (0.82 + 0.18 * math.sin(k % SIDES * 2.3 + t * 9))
			low[k + 1].CFrame = CFrame.fromMatrix(out * radius + Vector3.yAxis * own / 2, along, Vector3.yAxis)
			high[k + 1].CFrame = CFrame.fromMatrix(out * radius * 1.03 + Vector3.yAxis * own, along, Vector3.yAxis)
		end
		for k = 1, SIDES do
			local own = tall * (0.82 + 0.18 * math.sin(k * 2.3 + t * 9))
			wall[k].Width0, wall[k].Width1, foam[k].Width0, foam[k].Width1 = own, own, 0.7, 0.7
			wall[k].CurveSize0, wall[k].CurveSize1, foam[k].CurveSize0, foam[k].CurveSize1 = curve, curve, curve, curve
			wall[k].Transparency = NumberSequence.new(0.12 + 0.88 * away)
			foam[k].Transparency = NumberSequence.new(away)
		end
	end
	show()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * pace()
		if passed >= o.time or not anchor.Parent then
			link:Disconnect()
			anchor:Destroy()
			return
		end
		show()
	end)
end

-- a thin stroke from a to b, fading out at both ends and shrinking to nothing
function Fx.line(a: Vector3, b: Vector3, width: number, color: Color3, time: number)
	local anchor = Fx.neon(Vector3.one * 0.05, CFrame.new(a), color)
	anchor.Transparency = 1
	local from, to = Instance.new("Attachment"), Instance.new("Attachment")
	to.Position = b - a
	from.Parent, to.Parent = anchor, anchor
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = from, to
	beam.FaceCamera, beam.Segments = true, 8
	beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
	beam.Color = ColorSequence.new(color)
	beam.LightEmission, beam.LightInfluence = 0.55, 0
	beam.Width0, beam.Width1 = width, width
	beam.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.35, 0.05),
		NumberSequenceKeypoint.new(0.75, 0.1),
		NumberSequenceKeypoint.new(1, 1),
	})
	beam.Parent = anchor
	local real = time / pace()
	TweenService:Create(beam, TweenInfo.new(real, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		Width0 = 0,
		Width1 = 0,
	}):Play()
	Debris:AddItem(anchor, real + 0.05)
end

-- the ground split under a blow. at is on the floor, its -Z is where the split runs
function Fx.crackMark(at: CFrame, long: number, wide: number, color: Color3, stay: number)
	local big = math.max(long, wide)
	local key = if big < 6 then "crack_small" elseif big < 11 then "crack_mid" else "crack_large"
	local p = Fx.neon(Vector3.new(wide * 1.25, 0.05, long * 1.25), at * CFrame.new(0, 0.06, 0), color)
	p.Transparency = 1
	local decal = Instance.new("Decal")
	decal.Texture, decal.Color3, decal.Face = owned(key), color, Enum.NormalId.Top
	decal.Parent = p
	local real = stay / pace()
	TweenService
		:Create(decal, TweenInfo.new(0.35, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, 0, false, real), {
			Transparency = 1,
		})
		:Play()
	Debris:AddItem(p, real + 0.4)
end

-- water thrown up where something lands
function Fx.splash(at: Vector3, color: Color3, size: number, time: number)
	local e = still(at + Vector3.new(0, size * 0.4, 0), "water_splash_4x4", color, size, size * 1.15, time, 0.1, 0.25)
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	e.Rotation = NumberRange.new(0)
end

-- soft puffs where a body was a moment ago
function Fx.smokeAt(at: Vector3, color: Color3, size: number, time: number)
	local e = still(at, "smoke_puff_4x4", color, size * 0.8, size * 1.2, time, 0.45, 0.15)
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
end

-- one short burst from a hidden anchor; every v2 effect below is built from this, a handful of particles each
local function emit(
	at: CFrame,
	texture: string,
	color: ColorSequence,
	count: number,
	size: NumberSequence,
	life: number,
	speed: number,
	setup: ((ParticleEmitter) -> ())?
)
	local anchor = Fx.neon(Vector3.one * 0.2, at, Color3.new(1, 1, 1))
	anchor.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Texture = texture
	e.Color = color
	e.LightEmission = 1
	e.LightInfluence = 0
	e.Size = size
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.6, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(life * 0.8, life)
	e.Speed = NumberRange.new(speed * 0.5, speed)
	e.Rotation = NumberRange.new(0, 360)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rate = 0
	if setup then
		setup(e)
	end
	e.TimeScale = pace()
	e.Parent = anchor
	e:Emit(count)
	Debris:AddItem(anchor, life / pace() + 0.2)
end

-- the star of the sword-and-star motif blooming for a moment
-- the engine draws a particle about twice as wide as its Size. Above this a bigger number adds only a little, or the
-- light of one blow covers the bodies it stands between
local function tame(size: number, from: number): number
	return if size > from then from + (size - from) * 0.2 else size
end

function Fx.flare(position: Vector3, color: Color3, size: number, time: number)
	size = tame(size, 3)
	emit(
		CFrame.new(position),
		owned("ember"),
		ColorSequence.new(Color3.new(1, 1, 1), color),
		1,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.3),
			NumberSequenceKeypoint.new(0.2, size),
			NumberSequenceKeypoint.new(1, size * 0.5),
		}),
		time,
		0,
		function(e)
			e.Rotation = NumberRange.new(-12, 12)
			e.RotSpeed = NumberRange.new(-40, 40)
			e.ZOffset = 1
		end
	)
end

-- soft smoke wisps drifting up and out
function Fx.wisps(position: Vector3, color: Color3, count: number, size: number, rise: number)
	size = tame(size, 2)
	emit(
		CFrame.new(position),
		Fx.TEX.wisp,
		ColorSequence.new(color),
		count,
		NumberSequence.new(size * 0.6, size * 1.4),
		0.9,
		rise,
		function(e)
			e.LightEmission = 0.3
			e.Drag = 3
			-- a dozen of them lie on top of each other, and who stands behind has to stay readable
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.45),
				NumberSequenceKeypoint.new(0.4, 0.62),
				NumberSequenceKeypoint.new(1, 1),
			})
			e.RotSpeed = NumberRange.new(-60, 60)
			e.SpreadAngle = Vector2.new(70, 70)
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.4),
				NumberSequenceKeypoint.new(0.5, 0.6),
				NumberSequenceKeypoint.new(1, 1),
			})
		end
	)
end

-- a flat shock ring texture growing over the ground
function Fx.shockDecal(position: Vector3, color: Color3, size: number, time: number)
	emit(
		CFrame.new(position + Vector3.new(0, 0.25, 0)),
		owned("dust_ring"),
		ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.35), color),
		1,
		NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.2), NumberSequenceKeypoint.new(1, size * 2) }),
		time,
		0.01,
		function(e)
			-- lying flat: it faces along its (upward) velocity
			e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
			e.SpreadAngle = Vector2.zero
			-- it lies over the warnings of the enemies: they must show through, so it hardly adds light
			e.LightEmission = 0.35
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.45),
				NumberSequenceKeypoint.new(0.5, 0.65),
				NumberSequenceKeypoint.new(1, 1),
			})
			e.EmissionDirection = Enum.NormalId.Top
			e.Rotation = NumberRange.new(0, 360)
		end
	)
end

local WHITE = Color3.new(1, 1, 1)

-- a moving picture: 4x4 frames that play once over the life of each particle
local function moving(e: ParticleEmitter)
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	e.FlipbookStartRandom = false
end

local function steady(clear: number): NumberSequence
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, clear),
		NumberSequenceKeypoint.new(0.8, clear),
		NumberSequenceKeypoint.new(1, 1),
	})
end

-- an explosion: a small hot core, then a ring and embers that run out along the floor. size is how wide it gets in
-- studs; the fire in the middle stays small so who fights inside it can be seen
function Fx.blast(position: Vector3, size: number, time: number, count: number?)
	time = math.min(time, 0.34)
	emit(
		CFrame.new(position),
		Fx.TEX.blast,
		ColorSequence.new(WHITE),
		1,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.18),
			NumberSequenceKeypoint.new(0.2, size * 0.27),
			NumberSequenceKeypoint.new(1, size * 0.3),
		}),
		time * 0.7,
		0.01,
		function(e)
			moving(e)
			e.Transparency = steady(0.15)
			e.LightEmission = 0.15
			e.RotSpeed = NumberRange.new(-14, 14)
		end
	)
	local hit = workspace:Raycast(position + Vector3.yAxis, Vector3.new(0, -size - 2, 0), Fx.groundOnly(nil))
	local floor = if hit then hit.Position else position - Vector3.new(0, size * 0.24, 0)
	Fx.shockDecal(floor, EMBER, size * 0.55, time)
	local spokes = Fx.thin(math.clamp(math.ceil(size), 4, 8)) * (count or 1)
	local turn = math.random() * 6.28
	for i = 1, spokes do
		local a = turn + i * 6.28 / spokes
		local out = Vector3.new(math.cos(a), 0.12, math.sin(a)).Unit
		local way = CFrame.lookAlong(floor + Vector3.new(0, 0.3, 0), out)
		Fx.fling(way, "ember", if i % 3 == 0 then GOLD else EMBER, 3, size * 0.6, 0.34, 16, 0.38)
	end
end

-- makes an emitter that is on all the time throw the same flames
function Fx.asFlame(e: ParticleEmitter, size: number)
	moving(e)
	e.Texture, e.Color = Fx.TEX.flame, ColorSequence.new(WHITE)
	e.Size =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.6), NumberSequenceKeypoint.new(1, size * 0.8) })
	e.Transparency = steady(0.08)
	e.LightEmission, e.LightInfluence = 0.45, 0
	e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
	e.Rotation, e.RotSpeed = NumberRange.new(-14, 14), NumberRange.new(0)
end

-- a flame that stands on a point and licks upward; count of them side by side make a fire. high is in studs
function Fx.flames(position: Vector3, high: number, time: number, count: number?, width: number?)
	local n = count or 1
	for i = 1, n do
		-- no two alike, and the smaller ones lean out: together they are one fire
		local tall = high * (if i == 1 then 1 else 0.5 + math.random() * 0.4)
		local a, r = math.random() * 6.28, if i == 1 then 0 else (width or high * 0.4) * 0.5
		emit(
			CFrame.new(position + Vector3.new(math.cos(a) * r, tall * 0.36, math.sin(a) * r)),
			Fx.TEX.flame,
			ColorSequence.new(WHITE),
			1,
			NumberSequence.new({ NumberSequenceKeypoint.new(0, tall * 0.5), NumberSequenceKeypoint.new(1, tall * 0.62) }),
			time * (0.75 + math.random() * 0.45),
			tall * 0.4,
			function(e)
				moving(e)
				e.Transparency = steady(0.04)
				e.LightEmission = 0.45
				e.Orientation = Enum.ParticleOrientation.FacingCameraWorldUp
				e.Rotation = NumberRange.new(-16, 16)
				e.EmissionDirection = Enum.NormalId.Top
				e.SpreadAngle = Vector2.new(12, 12)
			end
		)
	end
end

-- fire thrown along -Z of cf, like out of a nozzle
function Fx.jet(cf: CFrame, count: number, size: number, speed: number, spread: number, time: number)
	emit(
		cf,
		Fx.TEX.blast,
		ColorSequence.new(WHITE),
		count,
		NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.18), NumberSequenceKeypoint.new(1, size * 0.42) }),
		time,
		speed,
		function(e)
			moving(e)
			e.Transparency = steady(0.25)
			e.LightEmission = 0.3
			e.EmissionDirection = Enum.NormalId.Front
			e.SpreadAngle = Vector2.new(spread, spread)
			e.Drag = 5
		end
	)
end

-- dust that rolls away over the ground on all sides: the push of a blow, without drawing a circle
function Fx.dust(position: Vector3, size: number, color: Color3, time: number, count: number)
	for i = 1, count do
		local out = CFrame.new(position + Vector3.new(0, size * 0.05, 0))
			* CFrame.Angles(0, (i + math.random() * 0.8) * 6.28 / count, 0)
			* CFrame.Angles(0.12 + math.random() * 0.2, 0, 0)
			* CFrame.new(0, 0, -size * 0.12)
		-- wide and thin, so the clouds run into each other: small and solid they are cotton balls
		local s = size * (0.24 + math.random() * 0.16)
		emit(
			out,
			Fx.TEX.puff,
			ColorSequence.new(color:Lerp(WHITE, 0.05), color:Lerp(Color3.new(), 0.12)),
			1,
			NumberSequence.new({
				NumberSequenceKeypoint.new(0, s * 0.5),
				NumberSequenceKeypoint.new(0.3, s),
				NumberSequenceKeypoint.new(1, s * 1.3),
			}),
			time * (0.8 + math.random() * 0.4),
			size * 3.6,
			function(e)
				moving(e)
				e.Transparency = steady(0.62)
				e.LightEmission, e.LightInfluence = 0, 0.9
				e.Squash = NumberSequence.new(-0.35)
				e.EmissionDirection = Enum.NormalId.Front
				e.SpreadAngle = Vector2.zero
				e.Rotation = NumberRange.new(-30, 30)
				e.RotSpeed = NumberRange.new(-20, 20)
				e.Drag = 5
			end
		)
	end
end

-- slow smoke that climbs away from a place
function Fx.plume(position: Vector3, size: number, color: Color3, time: number, count: number, width: number)
	for _ = 1, count do
		local a, r = math.random() * 6.28, math.sqrt(math.random()) * width * 0.5
		emit(
			CFrame.new(position + Vector3.new(math.cos(a) * r, size * 0.2, math.sin(a) * r)),
			Fx.TEX.puff,
			ColorSequence.new(color:Lerp(WHITE, 0.1), color),
			1,
			NumberSequence.new(size * 0.35, size * 0.75),
			time * (0.7 + math.random() * 0.5),
			size * 1.6,
			function(e)
				moving(e)
				e.Transparency = steady(0.55)
				e.LightEmission, e.LightInfluence = 0, 0.9
				e.EmissionDirection = Enum.NormalId.Top
				e.SpreadAngle = Vector2.new(18, 18)
				e.Rotation = NumberRange.new(-40, 40)
				e.RotSpeed = NumberRange.new(-15, 15)
				e.Drag = 1.6
			end
		)
	end
end

-- the flash of a blow that lands: two frames of light, a ring, a few grains thrown off it
function Fx.burstStar(position: Vector3, size: number, color: Color3, time: number)
	size = tame(size, 4)
	Fx.contact(position, color, size * 0.8)
	local way = CFrame.lookAlong(position, Vector3.new(math.random() - 0.5, 0.6, math.random() - 0.5).Unit)
	Fx.fling(
		way,
		"ember",
		color,
		math.ceil(size * 1.5),
		size * 0.6,
		0.16 + size * 0.025,
		75,
		math.max(time, 0.1) + 0.15
	)
end

-- a mark burnt into the ground. glow above 0 makes it hot instead of black
function Fx.scorch(position: Vector3, size: number, color: Color3, time: number, glow: number?)
	emit(
		CFrame.new(position + Vector3.new(0, 0.12, 0)),
		Fx.TEX.scorch,
		ColorSequence.new(color),
		1,
		NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.35),
			NumberSequenceKeypoint.new(0.06, size * 0.7),
			NumberSequenceKeypoint.new(1, size * 0.72),
		}),
		time,
		0.01,
		function(e)
			e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
			e.EmissionDirection = Enum.NormalId.Top
			e.SpreadAngle = Vector2.zero
			e.LightEmission, e.LightInfluence = glow or 0, if glow then 0 else 1
			e.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0.1),
				NumberSequenceKeypoint.new(0.6, 0.25),
				NumberSequenceKeypoint.new(1, 1),
			})
		end
	)
end

-- streaks of light thrown along a direction, for slashes
function Fx.streaks(cf: CFrame, color: Color3, count: number, length: number)
	-- the star pressed flat along its way. TEX.streak is a wide crescent, a few of those are a white blot
	local size = length * 0.22
	emit(
		cf,
		Fx.TEX.spark,
		ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.5), color),
		count,
		NumberSequence.new({ NumberSequenceKeypoint.new(0, size), NumberSequenceKeypoint.new(1, size * 0.3) }),
		0.3,
		length * 10,
		function(e)
			e.Orientation = Enum.ParticleOrientation.VelocityParallel
			e.EmissionDirection = Enum.NormalId.Front
			e.Rotation = NumberRange.new(0)
			e.Squash = NumberSequence.new(1.8)
			e.LightEmission = 0.5
			e.SpreadAngle = Vector2.new(35, 35)
			e.Drag = 6
		end
	)
end

-- a hit that lands on somebody with no drawing of its own
function Fx.hitStar(position: Vector3, color: Color3, big: boolean?)
	Fx.contact(position, color, if big then 4.5 else 3)
end

-- a ground shock: the v2 ring mesh with its shards, and the flat ring texture under it
function Fx.shock(position: Vector3, size: number, color: Color3, time: number): boolean
	Fx.shockDecal(position, color, size, time)
	Fx.wave(position, size, color:Lerp(Color3.new(), 0.5), color, color:Lerp(Color3.new(1, 1, 1), 0.7), time)
	return true
end

-- one swept blade of light: the outer edge in colour, a pale core inside, sweeping across as it fades
-- one plain cut in the colour of the move; tilt rolls the plane it lies in
function Fx.arc(
	cf: CFrame,
	radius: number,
	tilt: number,
	color: Color3,
	thickness: number,
	travel: Vector3?,
	time: number,
	inside: Color3?
)
	Fx.slash(cf * CFrame.Angles(0, 0, math.rad(tilt)), {
		radius = radius,
		width = radius * 0.12 + thickness * 0.35,
		from = 88,
		to = -80,
		deep = color:Lerp(Color3.new(), 0.45),
		body = color,
		edge = inside or Fx.PALE,
		time = time,
		stay = time * 0.25,
		travel = travel,
	})
end

-- a cut drawn into the air: a thin bright edge with the colour thinning out behind it, pointed at both ends. It runs
-- with the blade from one angle to the other, stands a moment and is then wiped off from its beginning.
-- -Z of cf is angle 0, X is 90 degrees, the cut lies in the XZ plane
export type Slash = {
	radius: number,
	width: number,
	from: number,
	to: number,
	-- the far edge, the body and the thin line in front
	deep: Color3,
	body: Color3,
	edge: Color3,
	time: number,
	-- seconds until it is drawn and seconds it stands; both are part of time
	draw: number?,
	stay: number?,
	-- how much it is see-through, 0 to 1, and how much it glows
	clear: number?,
	glow: number?,
	-- how far the band leans out of its plane in degrees, so it can be seen from the side as well
	lean: number?,
	-- how much it grows until it is gone, 0.05 is five percent
	grow: number?,
	travel: Vector3?,
	-- the share of the radius it starts from when it opens like a wave, 1 when left out
	open: number?,
}
local STROKES = {
	-- width, transparency, glow, in front by
	{ 1, 0.74, 0.35, 0 },
	{ 0.76, 0.62, 0.45, 0.15 },
	{ 0.52, 0.42, 0.6, 0.3 },
	{ 0.2, 0.08, 0.8, 0.5 },
}
-- one piece for so many degrees: longer ones show their corners
local PIECE = 15
-- effects that run with a blade whose own ribbon is drawn (BladeTrail): their cut stands back behind it, or one blow
-- would have two shapes. Casts sets it for the thread an effect starts in
Fx.traced = setmetatable({}, { __mode = "k" }) :: { [thread]: boolean }
local BEHIND = 0.45

type Joint = { at: Attachment, width: number }
type Band = { joints: { Joint }, beams: { Beam }, look: { number } }

-- the brush fades out at both sides, so a stroke is laid on wider than it looks
local SOFT = 1.35

function Fx.slash(cf: CFrame, s: Slash)
	local anchor = Fx.neon(Vector3.one * 0.05, cf, s.body)
	anchor.Transparency, anchor.Name = 1, "Slash"
	local bands: { Band } = {}
	local PARTS = math.clamp(math.ceil(math.abs(s.to - s.from) / PIECE), 7, 18)
	local glow, clear = s.glow or 1, s.clear or 0
	-- rings, waves and what flies off are shapes of their own
	local back = Fx.traced[coroutine.running()] == true and not s.open and not s.travel
	if back then
		glow, clear = glow * 0.6, math.max(clear, BEHIND)
	end
	for i, look in STROKES do
		if back and i == #STROKES then
			break
		end
		local band: Band = { joints = {}, beams = {}, look = look }
		local colour = if i == 1 then s.deep elseif i < #STROKES then s.body else s.edge
		for k = 0, PARTS do
			local at = Instance.new("Attachment")
			at.Parent = anchor
			band.joints[k + 1] = { at = at, width = 0 }
			if k > 0 then
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = band.joints[k].at, at
				beam.FaceCamera, beam.Segments = false, 5
				beam.LightInfluence, beam.LightEmission = 0, look[3] * (if i == #STROKES then 1 else glow)
				beam.Color, beam.ZOffset = ColorSequence.new(colour), look[4]
				beam.Texture, beam.TextureSpeed, beam.TextureMode = Fx.TEX.brush, 0, Enum.TextureMode.Stretch
				beam.Parent = anchor
				band.beams[k] = beam
			end
		end
		bands[i] = band
	end
	local rate = pace()
	local draw, stay = s.draw or 0.05, s.stay or 0.06
	local gone = math.max(s.time - draw - stay, 0.05)
	local lean = math.rad(s.lean or 32)
	local passed = 0
	local function place()
		local out = math.clamp(passed / draw, 0, 1)
		local fade = math.clamp((passed - draw - stay) / gone, 0, 1)
		-- the first picture already shows most of it, a blow is over in two frames
		local head = s.from + (s.to - s.from) * (0.55 + 0.45 * out)
		local tail = s.from + (s.to - s.from) * 0.8 * fade ^ 1.5
		local radius = s.radius * (1 + (s.grow or 0.06) * (1 - (1 - fade) ^ 2))
		if s.open then
			radius = s.radius * (s.open + (1 - s.open) * (1 - (1 - math.min(passed / s.time, 1)) ^ 3))
		end
		local thin = 1 - 0.75 * fade
		local step = math.rad(head - tail) / PARTS
		if s.travel then
			anchor.CFrame = cf + s.travel * (passed / s.time)
		end
		for _, band in bands do
			local points, across = {}, {}
			for k = 0, PARTS do
				local angle = math.rad(tail) + step * k
				local ray = Vector3.new(math.sin(angle), 0, -math.cos(angle))
				local width = s.width * band.look[1] * SOFT * thin * math.sin(math.pi * (k / PARTS) ^ 1.25)
				band.joints[k + 1].width = width
				across[k + 1] = ray * math.cos(lean) + Vector3.yAxis * math.sin(lean)
				-- the outer edge stays on the circle, whatever the width
				points[k + 1] = ray * radius - across[k + 1] * width / 2
			end
			for k, joint in band.joints do
				local along = points[math.min(k + 1, PARTS + 1)] - points[math.max(k - 1, 1)]
				if along.Magnitude > 1e-4 then
					joint.at.CFrame = CFrame.fromMatrix(points[k], along.Unit, across[k])
				end
			end
			local see = clear + (1 - clear) * band.look[2]
			see = see + (1 - see) * fade ^ 1.6
			for k, beam in band.beams do
				local curve = (points[k + 1] - points[k]).Magnitude * 0.34
				beam.Width0, beam.Width1 = band.joints[k].width, band.joints[k + 1].width
				beam.CurveSize0, beam.CurveSize1 = curve, curve
				beam.Transparency = NumberSequence.new(see)
			end
		end
	end
	place()
	local link: RBXScriptConnection
	link = RunService.PreRender:Connect(function(dt)
		passed += dt * rate
		if passed >= s.time or not anchor.Parent then
			link:Disconnect()
			anchor:Destroy()
			return
		end
		place()
	end)
end

-- a wave that runs out over the ground: two low arcs that follow each other round, open and thin
function Fx.wave(at: Vector3, size: number, deep: Color3, body: Color3, edge: Color3, time: number)
	local turn = math.random() * 360
	for i = 0, 1 do
		local from = turn + i * 180
		Fx.slash(CFrame.new(at + Vector3.new(0, 0.12, 0)), {
			radius = size * (1 - i * 0.04),
			width = math.clamp(size * 0.16, 0.7, 2),
			from = from,
			to = from + 225,
			deep = deep,
			body = body,
			edge = edge,
			time = time,
			stay = time * 0.25,
			clear = 0.15,
			lean = 14,
			open = 0.3,
		})
	end
end

-- a thin circle of light across cf, not quite closed. open says how wide it starts, above 1 it falls shut
function Fx.halo(cf: CFrame, radius: number, width: number, colour: Color3, time: number, open: number, wait: number?)
	local turn = math.random() * 360
	Fx.slash(cf, {
		radius = radius,
		width = width,
		from = turn,
		to = turn + 340,
		deep = colour:Lerp(Color3.new(), 0.45),
		body = colour,
		edge = colour:Lerp(Color3.new(1, 1, 1), 0.7),
		time = time + (wait or 0),
		stay = time * 0.35 + (wait or 0),
		lean = 40,
		open = open,
	})
end

-- a feather of light: it leaves root along way and bends away from over. looks are the far edge, the body, the near edge
function Fx.feather(
	root: Vector3,
	way: Vector3,
	over: Vector3,
	long: number,
	wide: number,
	time: number,
	looks: { Color3 }
)
	local bend = long * 0.95
	Fx.slash(CFrame.fromMatrix(root - over * bend, way, (-over):Cross(way), -over), {
		radius = bend,
		width = wide,
		from = 0,
		to = 62,
		deep = looks[1],
		body = looks[2],
		edge = looks[3],
		time = time,
		draw = 0.1,
		stay = 0.16,
		lean = 8,
		grow = 0.12,
		travel = Vector3.yAxis * 1.4,
	})
end

-- where a burn bites: a lick of fire on the body, small, it comes every second
function Fx.lick(position: Vector3)
	Fx.flames(position - Vector3.new(0, 0.6, 0), 3, 0.5, 2, 1.4)
end

function Fx.ring(position: Vector3, size: number, color: Color3, time: number)
	Fx.wave(position, size, color:Lerp(Color3.new(), 0.4), color, color:Lerp(Color3.new(1, 1, 1), 0.6), time)
end

local function flame(parent: Instance, size: number, rise: number, rate: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = "Flame"
	Fx.asFlame(e, size)
	e.Lifetime = NumberRange.new(0.4, 0.75)
	e.Speed = NumberRange.new(rise * 0.15, rise * 0.35)
	e.SpreadAngle = Vector2.new(14, 14)
	e.EmissionDirection = Enum.NormalId.Top
	e.Rate = rate
	e.Parent = parent
	return e
end

-- fire that flares up on the ground, burns for a moment and goes out
local function blaze(position: Vector3, size: number, burst: number, time: number)
	local anchor = Fx.neon(Vector3.new(1.5, 0.2, 1.5), CFrame.new(position), EMBER)
	anchor.Transparency = 1
	local e = flame(anchor, size, 9, 14)
	e:Emit(burst)
	task.delay(time, function()
		e.Enabled = false
	end)
	Debris:AddItem(anchor, time + 0.8)
end

local function smoke(position: Vector3, count: number, size: number)
	Fx.plume(position, size, Color3.fromRGB(96, 82, 76), 1.2, math.ceil(count * 0.5), 4)
end

local function flash(position: Vector3, range: number, time: number)
	local anchor = Fx.neon(Vector3.one * 0.2, CFrame.new(position), EMBER)
	anchor.Transparency = 1
	local light = Instance.new("PointLight")
	-- kept short and soft so a burst lights the caster's spot, not the street (no overwhelming lights)
	light.Color, light.Range, light.Brightness = EMBER, math.min(range, 20), 3.5
	light.Parent = anchor
	TweenService:Create(light, TweenInfo.new(time), { Brightness = 0 }):Play()
	Debris:AddItem(anchor, time)
end

-- the sweep runs right to left with the blade and leaves a half circle of fire as wide as the real hit
local function emberCleave(root: BasePart, reach: number)
	local radius = Moves.emberCleave.range * reach
	local cf = root.CFrame
	local waist = cf * CFrame.new(0, -0.2, 0)
	Fx.arc(waist, radius * 0.72, 4, EMBER, 4.2, nil, 0.45, GOLD)
	Fx.arc(waist * CFrame.new(0, -0.8, 0), radius * 0.5, -3, Color3.fromRGB(214, 56, 20), 2.6, nil, 0.4, EMBER)
	flash((cf * CFrame.new(0, 0, -radius * 0.5)).Position, radius * 2.2, 0.5)
	local steps = 16
	for i = 0, steps do
		local turn = CFrame.Angles(0, math.rad(-88 + 176 * i / steps), 0)
		task.delay(i * 0.009, function()
			local line = cf * turn
			blaze((line * CFrame.new(0, -FEET, -radius * 0.9)).Position, 3.4, 5, 0.7)
			if i % 2 == 0 then
				blaze((line * CFrame.new(0, -FEET, -radius * 0.55)).Position, 2.4, 3, 0.35)
			end
		end)
	end
end

-- a spear of fire that flies the full length of the hit
local function flarebrand(root: BasePart, reach: number)
	local shape = Moves.flarebrand.shape
	local length = (if shape.kind == "line" then shape.front else Moves.flarebrand.range) * reach
	local cf = root.CFrame * CFrame.new(0, 0.6, 0)
	local time = 0.22
	local from, to = cf * CFrame.new(0, 0, -4), cf * CFrame.new(0, 0, -length + 2)
	local travel = TweenInfo.new(time, Enum.EasingStyle.Linear)
	for _, layer in { { 1.1, 9, GOLD, 0 }, { 2.2, 7, EMBER, 0.45 } } :: { any } do
		local spear = Fx.neon(Vector3.new(layer[1], layer[1], layer[2]), from, layer[3], Enum.PartType.Block)
		local tip = Instance.new("SpecialMesh")
		tip.MeshType = Enum.MeshType.Sphere
		tip.Parent = spear
		Fx.soft(spear, layer[3], layer[1])
		TweenService:Create(spear, travel, { CFrame = to }):Play()
		if layer[3] == EMBER then
			flame(spear, 3.6, 5, 220)
			local light = Instance.new("PointLight")
			light.Color, light.Range, light.Brightness = EMBER, 12, 2.5
			light.Parent = spear
		end
		task.delay(time, function()
			for _, d in spear:GetChildren() do
				if d:IsA("ParticleEmitter") then
					d.Enabled = false
				end
			end
			spear.Transparency = 1
		end)
		Debris:AddItem(spear, time + 0.8)
	end
	Fx.ring((cf * CFrame.new(0, -FEET, -2)).Position, 5, EMBER, 0.3)
	local steps = 9
	for i = 1, steps do
		task.delay(time * i / steps, function()
			blaze((cf * CFrame.new(0, -FEET - 0.6, -length * i / steps)).Position, 2.8, 5, 0.6)
		end)
	end
	task.delay(time, function()
		Fx.sparks(to.Position, EMBER, 50, 34)
		flash(to.Position, 20, 0.35)
	end)
end

-- the slam burns a circle of runes into the ground; a bigger blast wakes a second circle
local function cinderfall(root: BasePart, reach: number)
	local radius = Moves.cinderfall.range * reach
	local floor = root.CFrame * CFrame.new(0, -FEET, 0)
	local at = floor.Position
	flash(at + Vector3.new(0, 4, 0), radius * 2.5, 0.8)
	Fx.ring(at, radius, EMBER, 0.6)
	task.delay(0.07, Fx.ring, at, radius * 0.75, GOLD, 0.5)
	Fx.glow(at + Vector3.yAxis, GOLD, radius * 0.45, 0.2)
	blaze(at, 7, 45, 0.9)
	smoke(at, 16, 9)
	Fx.sparks(at + Vector3.yAxis, EMBER, 110, 55)

	Fx.scorch(at, radius * 1.3, CHAR, 1.6)
	Fx.crackMark(floor, radius * 1.4, radius * 1.4, EMBER, 0.7)
	Fx.shockDecal(at, EMBER, radius * 0.9, 0.4)
	for i = 1, 14 do
		local out = floor * CFrame.Angles(0, math.rad(i * 360 / 14), 0)
		task.delay(0.05 + (i % 3) * 0.05, function()
			blaze((out * CFrame.new(0, 0, -radius * 0.9)).Position, 4.2, 8, 0.8)
		end)
		Fx.fling(out * CFrame.new(0, 0.4, -4) * CFrame.Angles(0.9, 0, 0), "chip", CHAR, 2, 5, 0.7, 30, 0.6)
	end
end

-- reach is the full size, 1 is normal and 1.2 is 20% bigger
Fx.skills = {
	EmberCleave = emberCleave,
	Flarebrand = flarebrand,
	Cinderfall = cinderfall,
} :: { [string]: (BasePart, number) -> () }

-- lights the blade while a fire skill is being swung
function Fx.lightBlade(char: Model, on: boolean)
	local blade = char:FindFirstChild("Blade")
	if not blade then
		return
	end
	local fire = blade:FindFirstChild("Flame") :: ParticleEmitter?
	if on and not fire then
		local made = flame(blade, 1.5, 3, 44)
		-- short, or a fast swing leaves flames standing in the air
		made.Lifetime = NumberRange.new(0.14, 0.26)
		fire = made
	end
	if fire then
		fire.Enabled = on
	end
end

-- flames on somebody who is burning; returns what to clean up
function Fx.burn(model: Model): { Instance }
	local root = model:FindFirstChild("HumanoidRootPart")
	if not root then
		return {}
	end
	local body = flame(root, 3, 7, 16)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = Color3.fromRGB(255, 160, 84), 9, 1.1
	light.Parent = root
	return { body, light }
end

return Fx
