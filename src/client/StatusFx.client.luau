--!strict
-- what buffs, shields and curses look like on everybody, and the fields skills leave on the ground
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
-- combat is built in the lab for now (lab/README.md)
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Fx = require(script.Parent:WaitForChild("SkillFx"))
local FxMesh = require(Shared.FxMesh)
local Status = require(Shared.Rules.Status)

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local rgb = Color3.fromRGB

local holder = Instance.new("Folder")
holder.Name = "StatusFx"
holder.Parent = workspace

type Look = { colour: Color3, texture: string, rate: number, size: number, speed: number, rise: number }
-- one look per buff on players and per curse on enemies. The buffs stay on for ten seconds and more, so they only glint
local AURAS: { [string]: Look } = {
	damage = { colour = rgb(255, 110, 50), texture = FIRE, rate = 5, size = 0.6, speed = 3, rise = 4 },
	haste = { colour = rgb(255, 214, 150), texture = SPARK, rate = 6, size = 0.35, speed = 6, rise = 1 },
	armor = { colour = rgb(200, 170, 120), texture = SPARK, rate = 8, size = 0.6, speed = 1, rise = 0.5 },
	speed = { colour = rgb(226, 222, 212), texture = SMOKE, rate = 4, size = 0.45, speed = 5, rise = 0 },
	weaken = { colour = rgb(130, 110, 150), texture = SMOKE, rate = 10, size = 1.1, speed = 1, rise = -2 },
	expose = { colour = rgb(255, 60, 70), texture = SPARK, rate = 12, size = 0.6, speed = 2, rise = 2 },
	slow = { colour = rgb(120, 190, 255), texture = SMOKE, rate = 10, size = 1, speed = 0.5, rise = -1 },
}
-- the outline that names the strongest curse, so a marked foe is easy to find in a crowd
local OUTLINE: { [string]: Color3 } =
	{ expose = rgb(255, 60, 70), weaken = rgb(150, 110, 190), slow = rgb(110, 180, 255) }

local function emitter(parent: Instance, look: Look): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = look.texture
	e.Color = ColorSequence.new(look.colour)
	e.LightEmission = 0.7
	e.Rate = look.rate
	e.Lifetime = NumberRange.new(0.5, 0.9)
	e.Speed = NumberRange.new(look.speed * 0.5, look.speed)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Acceleration = Vector3.new(0, look.rise, 0)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, look.size), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
	e.Parent = parent
	return e
end

---------------------------------------------------------------- auras on players and enemies

-- one plate of a stone shield and the lit edge on top of it
type Stone = { plate: BasePart, edge: BasePart }
local STONES = 5

type Worn = {
	auras: { [string]: ParticleEmitter },
	outline: Highlight?,
	bubble: BasePart?,
	cage: BasePart?,
	stones: { Stone }?,
	shield: number?,
	rang: number?,
}
local worn: { [Model]: Worn } = setmetatable({}, { __mode = "k" }) :: any

local function bodies(): { Model }
	local out = {}
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(out, player.Character)
		end
	end
	for _, name in { "Mobs", "Dummies" } do
		local folder = workspace:FindFirstChild(name)
		if folder then
			for _, model in folder:GetChildren() do
				if model:IsA("Model") then
					table.insert(out, model)
				end
			end
		end
	end
	return out
end

-- a shield of earth is a few plates of stone that go round him at the hip, nothing in front of the body
local function stonesFor(): { Stone }
	local out = {}
	for i = 1, STONES do
		local function part(size: Vector3, colour: Color3, material: Enum.Material): BasePart
			local p = Instance.new("Part")
			p.Name = "ShieldStone"
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.Size, p.Color, p.Material = size, colour, material
			p.Parent = holder
			return p
		end
		local tone = if i % 2 == 0 then rgb(122, 100, 80) else rgb(96, 76, 60)
		local scale = Vector3.new(0.42 + 0.08 * (i % 3), 0.5 - 0.06 * (i % 2), 0.3)
		local rock = FxMesh.make("fx_boulder", CFrame.new(), scale, tone, Enum.Material.Slate, holder)
			or part(Vector3.new(0.9, 0.9, 0.5), tone, Enum.Material.Slate)
		-- a split in it, dark with a dull warmth, no lit edge
		local split = part(Vector3.new(0.07, 0.6, 0.62), rgb(150, 84, 44), Enum.Material.SmoothPlastic)
		table.insert(out, { plate = rock, edge = split })
	end
	return out
end

local function dropStones(state: Worn)
	for _, stone in state.stones or {} do
		stone.plate:Destroy()
		stone.edge:Destroy()
	end
	state.stones = nil
end

local function dress(model: Model, now: number)
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = model:FindFirstChildOfClass("Humanoid")
	local state = worn[model]
	if not root or not hum or hum.Health <= 0 then
		if state then
			for _, e in state.auras do
				e:Destroy()
			end
			if state.outline then
				state.outline:Destroy()
			end
			if state.bubble then
				state.bubble:Destroy()
			end
			if state.cage then
				state.cage:Destroy()
			end
			dropStones(state)
			worn[model] = nil
		end
		return
	end
	if not state then
		state = { auras = {} }
		worn[model] = state
	end
	local strongest, top = nil :: string?, 0
	for _, stat in Status.STATS do
		local amountKey, endsKey = Status.key(stat)
		local value =
			Status.value(model:GetAttribute(amountKey) :: number?, model:GetAttribute(endsKey) :: number?, now)
		local e = state.auras[stat]
		if value > 0 and not e then
			state.auras[stat] = emitter(root, AURAS[stat])
		elseif value <= 0 and e then
			e:Destroy()
			state.auras[stat] = nil
		end
		if value > top and OUTLINE[stat] then
			strongest, top = stat, value
		end
	end
	if strongest and not state.outline then
		local h = Instance.new("Highlight")
		h.FillTransparency, h.OutlineTransparency = 0.85, 0
		h.Parent = model
		state.outline = h
	elseif not strongest and state.outline then
		state.outline:Destroy()
		state.outline = nil
	end
	if state.outline and strongest then
		state.outline.OutlineColor, state.outline.FillColor = OUTLINE[strongest], OUTLINE[strongest]
		-- a boss keeps its own picture, a rim is enough
		state.outline.FillTransparency = if model:GetAttribute("BossMiddle") then 1 else 0.85
	end
	-- a shield is a bubble that thins out as it soaks up blows
	local shield = (model:GetAttribute("Shield") or 0) :: number
	local shieldMax = math.max(1, (model:GetAttribute("ShieldMax") or 1) :: number)
	local up = shield > 0 and ((model:GetAttribute("ShieldUntil") or 0) :: number) > now
	local stone = model:GetAttribute("ShieldElement") == "earth"
	if state.stones and not (up and stone) then
		dropStones(state)
	elseif up and stone and not state.stones then
		state.stones = stonesFor()
	end
	if up and not stone and not state.bubble then
		local b = Instance.new("Part")
		b.Name = "Shield"
		b.Shape = Enum.PartType.Ball
		b.Size = Vector3.one * 7.5
		b.Anchored, b.CanCollide, b.CanQuery, b.CanTouch, b.CastShadow = true, false, false, false, false
		b.Material = Enum.Material.ForceField
		b.Color = rgb(150, 220, 255)
		b.Parent = holder
		state.bubble = b
	elseif (not up or stone) and state.bubble then
		state.bubble:Destroy()
		state.bubble = nil
		if state.cage then
			state.cage:Destroy()
			state.cage = nil
		end
	end
	if state.bubble then
		local strength = math.clamp(shield / shieldMax, 0, 1)
		-- a faint rim, it must not stand between the camera and the body
		state.bubble.Transparency = 0.93 - 0.08 * strength
	end
	if state.bubble or state.stones then
		-- it rings when it goes up and whenever it takes a blow
		if shield ~= state.shield then
			state.shield, state.rang = shield, os.clock()
		end
	else
		state.shield = nil
	end
end

local lastScan = 0
RunService.PreRender:Connect(function()
	local clock = os.clock()
	if clock - lastScan > 0.2 then
		lastScan = clock
		local now = workspace:GetServerTimeNow()
		for _, model in bodies() do
			dress(model, now)
		end
		for model in worn do
			if not model.Parent then
				dress(model, now)
			end
		end
	end
	for model, state in worn do
		local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
		if state.stones and root then
			local torso = model:FindFirstChild("LowerTorso") :: BasePart?
			local middle = CFrame.new(if torso then torso.Position else root.Position)
			-- a blow makes them jump outwards and light up, then they close in again
			local since = math.min((clock - (state.rang or 0)) / 0.45, 1)
			local jump = (1 - since) * (1 - since)
			local left = math.clamp(
				((model:GetAttribute("Shield") or 0) :: number)
					/ math.max(1, (model:GetAttribute("ShieldMax") or 1) :: number),
				0,
				1
			)
			for i, stone in state.stones do
				-- they break off one by one as the shield wears down
				local there = i <= math.ceil(left * STONES)
				local cf = middle
					* CFrame.Angles(0, clock * 0.9 + i * math.pi * 2 / STONES, 0)
					* CFrame.new(0, math.sin(clock * 1.7 + i * 1.3) * 0.15 - 0.3, -2.9 - 0.9 * jump)
					* CFrame.Angles(math.rad(-8), 0, 0)
				stone.plate.CFrame = cf * CFrame.Angles(i * 0.7, i * 1.9, i * 0.4)
				stone.edge.CFrame = cf * CFrame.Angles(0, 0, 0.5 - i * 0.23)
				stone.plate.Transparency = if there then 0 else 1
				stone.edge.Transparency = if there then 0.55 - 0.45 * jump else 1
			end
		end
		if state.bubble and root then
			-- with the body, a clip can lift it far off its root
			local torso = model:FindFirstChild("UpperTorso") :: BasePart?
			local middle = CFrame.new(if torso then torso.Position - Vector3.new(0, 0.6, 0) else root.Position)
			state.bubble.CFrame = middle
			if state.cage then
				-- bright for a moment only: a lit cage round the fighter hides every move he makes inside it
				local since = math.min((clock - (state.rang or 0)) / 0.5, 1)
				state.cage.Transparency = 0.9 + 0.08 * since
				state.cage:PivotTo(middle * CFrame.Angles(0, clock * 0.8, 0))
			end
		end
	end
end)

---------------------------------------------------------------- fields on the ground

type FieldLook = {
	disc: Color3,
	material: Enum.Material,
	clear: number,
	texture: string,
	tint: Color3,
	rate: number,
	size: number,
	height: number,
	rise: number,
	life: number,
}
local FIELDS: { [string]: FieldLook } = {
	fire = {
		disc = rgb(120, 48, 20),
		material = Enum.Material.Neon,
		clear = 0.95,
		texture = FIRE,
		tint = rgb(255, 140, 50),
		rate = 34,
		size = 2.8,
		height = 1,
		rise = 6,
		life = 0.8,
	},
	smoke = {
		disc = rgb(40, 34, 60),
		material = Enum.Material.SmoothPlastic,
		clear = 0.6,
		texture = SMOKE,
		tint = rgb(30, 26, 44),
		rate = 34,
		size = 5,
		height = 1.6,
		rise = 0.4,
		life = 2.4,
	},
	rain = {
		disc = rgb(60, 150, 255),
		material = Enum.Material.Neon,
		clear = 0.75,
		texture = SPARK,
		tint = rgb(190, 235, 255),
		rate = 120,
		size = 0.4,
		height = 18,
		rise = -60,
		life = 0.4,
	},
	spring = {
		disc = rgb(80, 220, 210),
		material = Enum.Material.Neon,
		clear = 0.55,
		texture = SPARK,
		tint = rgb(200, 255, 240),
		rate = 40,
		size = 0.7,
		height = 1,
		rise = 5,
		life = 1.4,
	},
	plague = {
		disc = rgb(30, 8, 52),
		material = Enum.Material.SmoothPlastic,
		clear = 0.85,
		texture = SPARK,
		tint = rgb(176, 90, 240),
		rate = 9,
		size = 0.5,
		height = 1,
		rise = 2.5,
		life = 1.5,
	},
	song = {
		disc = rgb(255, 120, 190),
		material = Enum.Material.Neon,
		clear = 0.7,
		texture = SPARK,
		tint = rgb(255, 200, 240),
		rate = 35,
		size = 0.9,
		height = 6,
		rise = 3,
		life = 1.6,
	},
	quake = {
		disc = rgb(150, 110, 70),
		material = Enum.Material.Slate,
		clear = 0.35,
		texture = SMOKE,
		tint = rgb(170, 140, 100),
		rate = 40,
		size = 4,
		height = 1,
		rise = 3,
		life = 1,
	},
	tornado = {
		disc = rgb(160, 245, 200),
		material = Enum.Material.Neon,
		clear = 0.8,
		texture = SMOKE,
		tint = rgb(220, 255, 235),
		rate = 110,
		size = 4,
		height = 26,
		rise = 4,
		life = 1.2,
	},
}

local function plain(size: Vector3): BasePart
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size = size
	p.Transparency = 1
	p.Parent = holder
	return p
end

-- Blender meshes that stand in a field and turn with it
type Piece = {
	part: BasePart,
	name: string,
	offset: CFrame,
	scale: Vector3,
	spin: number,
	flicker: number,
	clear: number,
}
type PieceLook = {
	name: string,
	count: number,
	out: number,
	up: number,
	scale: (radius: number) -> Vector3,
	colour: Color3,
	clear: number,
	spin: number,
	flicker: number,
	material: Enum.Material?,
}
local function circleOf(colour: Color3, spin: number): PieceLook
	return {
		name = "fx_rune_circle",
		count = 1,
		out = 0,
		up = 0.15,
		scale = function(radius)
			return Vector3.new(radius, 2, radius)
		end,
		colour = colour,
		-- a thin mark on the floor; it flashes as it opens, see dressField
		clear = 0.9,
		spin = spin,
		flicker = 0,
	}
end
local PIECES: { [string]: { PieceLook } } = {
	spring = { circleOf(rgb(110, 240, 220), -0.5) },
	plague = {
		circleOf(rgb(110, 30, 165), 0.3),
		{
			-- a low crown on the rim, the fight inside stays clear
			name = "fx_thorn",
			count = 9,
			out = 0.96,
			up = 0,
			scale = function(radius)
				return Vector3.one * math.clamp(radius * 0.09, 0.8, 1.4)
			end,
			colour = rgb(58, 16, 100),
			clear = 0,
			spin = 0.12,
			flicker = 0.06,
			material = Enum.Material.SmoothPlastic,
		},
	},
	song = {
		circleOf(rgb(255, 130, 200), 0.8),
		{
			name = "fx_note",
			count = 4,
			out = 0.55,
			up = 2.5,
			scale = function()
				return Vector3.one * 1.4
			end,
			colour = rgb(255, 210, 240),
			clear = 0,
			spin = 1.5,
			flicker = 0.15,
		},
	},
	quake = {
		{
			name = "fx_crack",
			count = 1,
			out = 0,
			up = 0.15,
			scale = function(radius)
				return Vector3.new(radius, 0.6, radius)
			end,
			colour = rgb(62, 48, 36),
			clear = 0.5,
			spin = 0,
			flicker = 0,
			material = Enum.Material.SmoothPlastic,
		},
		{
			name = "fx_rock_spike",
			count = 5,
			out = 0.6,
			up = -0.4,
			scale = function(radius)
				return Vector3.one * math.clamp(radius * 0.13, 0.8, 1.8)
			end,
			colour = rgb(150, 112, 76),
			clear = 0,
			spin = 0,
			flicker = 0.2,
			material = Enum.Material.Slate,
		},
	},
	tornado = {
		{
			name = "fx_tornado",
			count = 1,
			out = 0,
			up = 0,
			scale = function(radius)
				return Vector3.new(radius * 0.8, 26 / 3.1, radius * 0.8)
			end,
			colour = rgb(34, 110, 78),
			clear = 0.5,
			spin = 7,
			flicker = 0,
		},
		{
			name = "fx_funnel",
			count = 1,
			out = 0,
			up = 0,
			scale = function(radius)
				return Vector3.new(radius * 0.7, 26 / 3.0, radius * 0.7)
			end,
			colour = rgb(150, 235, 200),
			clear = 0.6,
			spin = -5,
			flicker = 0,
			material = Enum.Material.Glass,
		},
	},
}

local function piecesOf(kind: string, radius: number): { Piece }
	local out: { Piece } = {}
	for _, look in PIECES[kind] or {} do
		local scale = look.scale(radius)
		for i = 1, look.count do
			local offset = CFrame.Angles(0, math.pi * 2 * i / look.count, 0)
				* CFrame.new(0, look.up, -radius * look.out)
			local part = FxMesh.make(look.name, CFrame.new(0, -1000, 0), scale, look.colour, look.material, holder)
			if not part then
				return out
			end
			part.Transparency = look.clear
			table.insert(out, {
				part = part,
				name = look.name,
				offset = offset,
				scale = scale,
				spin = look.spin,
				flicker = look.flicker,
				clear = look.clear,
			})
		end
	end
	return out
end

local function dressField(marker: BasePart)
	local kind = (marker:GetAttribute("Kind") or "") :: string
	local look = FIELDS[kind]
	local radius = (marker:GetAttribute("Radius") or 10) :: number
	if not look then
		return
	end
	local disc = plain(Vector3.new(0.3, radius * 2, radius * 2))
	disc.Shape = Enum.PartType.Cylinder
	disc.Color, disc.Material, disc.Transparency = look.disc, look.material, look.clear
	local cloud = plain(Vector3.new(radius * 1.6, look.height, radius * 1.6))
	local e = emitter(cloud, {
		colour = look.tint,
		texture = look.texture,
		rate = look.rate,
		size = look.size,
		speed = 1,
		rise = look.rise,
	})
	e.Shape = Enum.ParticleEmitterShape.Cylinder
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Lifetime = NumberRange.new(look.life * 0.7, look.life)
	if kind == "fire" then
		-- the flames say where it burns, a disc or a drawn circle under them only looks flat
		disc.Transparency = 1
		Fx.asFlame(e, look.size)
		e.Lifetime = NumberRange.new(0.5, look.life)
		e.Acceleration = Vector3.zero
	elseif kind == "rain" then
		-- the pool that lies on the ground is the kit's own, it follows the slopes
		disc.Transparency = 1
	elseif kind == "smoke" then
		e.LightEmission = 0
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(1, 1) })
	elseif kind == "tornado" then
		disc.Transparency = 1
		cloud.Size = Vector3.new(radius * 0.7, look.height, radius * 0.7)
		e.RotSpeed = NumberRange.new(200, 360)
		e.SpreadAngle = Vector2.new(10, 10)
		e.Speed = NumberRange.new(6, 10)
	end
	-- smoke lies knee deep where people fight and stands head high only on the rim, so a fight inside can be seen
	local rim: ParticleEmitter? = nil
	if kind == "smoke" then
		cloud.Size = Vector3.new(radius * 1.7, look.height, radius * 1.7)
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 3), NumberSequenceKeypoint.new(1, look.size) })
		e.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.25, 0.45),
			NumberSequenceKeypoint.new(1, 1),
		})
		e.RotSpeed = NumberRange.new(-25, 25)
		local wall = e:Clone()
		wall.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
		wall.Rate = 46
		wall.Acceleration = Vector3.new(0, 1.4, 0)
		wall.Parent = cloud
		rim = wall
	end
	local pieces = piecesOf(kind, radius)
	if #pieces > 0 then
		disc.Transparency = math.max(disc.Transparency, 0.85)
	end
	if #pieces > 0 and (kind == "quake" or kind == "tornado") then
		-- the mesh carries the shape, the dust only fills it in
		e.Rate = look.rate * 0.3
	end
	local born = os.clock()
	local follow: RBXScriptConnection
	follow = RunService.PreRender:Connect(function()
		if not marker.Parent then
			follow:Disconnect()
			e.Enabled = false
			if rim then
				rim.Enabled = false
			end
			disc:Destroy()
			for _, piece in pieces do
				piece.part:Destroy()
			end
			task.delay(look.life, function()
				cloud:Destroy()
			end)
			return
		end
		local at = marker.CFrame
		local floor = CFrame.new(at.Position - Vector3.new(0, 2.8, 0))
		local age = os.clock() - born
		if rim then
			-- the puffs right in front of the lens would cover everything
			local eye = workspace.CurrentCamera.CFrame.Position - at.Position
			local close = math.clamp((radius + 6 - Vector3.new(eye.X, 0, eye.Z).Magnitude) / 8, 0, 1)
			rim.LocalTransparencyModifier = 0.55 * close
			e.LocalTransparencyModifier = 0.25 * close
		end
		local spin = if kind == "tornado" or kind == "song" then age * 2 else 0
		local swell = math.min(1, age * 4)
		disc.Size = Vector3.new(0.3, radius * 2 * swell, radius * 2 * swell)
		disc.CFrame = floor * CFrame.Angles(0, spin, math.rad(90))
		if kind == "quake" then
			disc.CFrame += Vector3.new((math.random() - 0.5) * 0.4, 0, (math.random() - 0.5) * 0.4)
		end
		local lift = if kind == "rain" then look.height else look.height / 2
		cloud.CFrame = floor * CFrame.new(0, lift, 0) * CFrame.Angles(0, spin, 0)
		for i, piece in pieces do
			if piece.name == "fx_rune_circle" then
				piece.part.Transparency = piece.clear - 0.15 * math.clamp(1 - age / 0.7, 0, 1)
			end
			local beat = 1 + piece.flicker * math.sin(age * 9 + i * 1.7)
			local cf = floor * CFrame.Angles(0, age * piece.spin, 0) * piece.offset
			piece.part.CFrame, piece.part.Size =
				FxMesh.fit(piece.name, cf, piece.scale * Vector3.new(swell, swell * beat, swell))
		end
	end)
end

CollectionService:GetInstanceAddedSignal("Field"):Connect(function(marker)
	if marker:IsA("BasePart") then
		dressField(marker)
	end
end)
for _, marker in CollectionService:GetTagged("Field") do
	if marker:IsA("BasePart") then
		dressField(marker)
	end
end

-- a turret's shot: the server sends a bare bar of light from the muzzle to the enemy. Here it becomes a flash at the
-- muzzle, a tracer, and a hit that throws sparks and scorches the floor
local function shot(beam: Instance)
	if beam.Name ~= "TurretShot" or not beam:IsA("BasePart") then
		return
	end
	beam.LocalTransparencyModifier = 1
	local half = beam.CFrame.LookVector * beam.Size.Z / 2
	local from, to = beam.Position - half, beam.Position + half
	local way = CFrame.lookAt(from, to)
	Fx.contact(from, rgb(255, 190, 90), 2.2)
	Fx.line(from, to, 0.75, rgb(255, 170, 60), 0.16)
	Fx.line(from, to, 0.25, rgb(255, 244, 200), 0.12)
	Fx.fling(way, "ember", rgb(255, 150, 60), 5, 3, 0.5, 30)
	Fx.contact(to, rgb(255, 200, 110), 3)
	Fx.fling(way - from + to, "chip", rgb(120, 96, 76), 6, 4, 0.55, 75)
	local floor = workspace:Raycast(to, Vector3.new(0, -10, 0), Fx.groundOnly(nil))
	if floor then
		Fx.crackMark(CFrame.new(floor.Position), 2.6, 2.6, rgb(46, 34, 26), 0.7)
	end
end
task.spawn(function()
	workspace:WaitForChild("Fields").ChildAdded:Connect(shot)
end)
