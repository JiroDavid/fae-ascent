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
-- one look per buff on players and per curse on enemies
local AURAS: { [string]: Look } = {
	damage = { colour = rgb(255, 110, 50), texture = FIRE, rate = 14, size = 0.9, speed = 3, rise = 4 },
	haste = { colour = rgb(255, 230, 90), texture = SPARK, rate = 22, size = 0.45, speed = 6, rise = 1 },
	armor = { colour = rgb(200, 170, 120), texture = SPARK, rate = 8, size = 0.6, speed = 1, rise = 0.5 },
	speed = { colour = rgb(140, 245, 190), texture = SMOKE, rate = 16, size = 0.8, speed = 5, rise = 0 },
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

type Worn = { auras: { [string]: ParticleEmitter }, outline: Highlight?, bubble: BasePart?, cage: BasePart?, shield: number?, rang: number? }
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
	end
	-- a shield is a bubble that thins out as it soaks up blows
	local shield = (model:GetAttribute("Shield") or 0) :: number
	local shieldMax = math.max(1, (model:GetAttribute("ShieldMax") or 1) :: number)
	local up = shield > 0 and ((model:GetAttribute("ShieldUntil") or 0) :: number) > now
	if up and not state.bubble then
		local b = Instance.new("Part")
		b.Name = "Shield"
		b.Shape = Enum.PartType.Ball
		b.Size = Vector3.one * 7.5
		b.Anchored, b.CanCollide, b.CanQuery, b.CanTouch, b.CastShadow = true, false, false, false, false
		b.Material = Enum.Material.ForceField
		b.Color = rgb(150, 220, 255)
		b.Parent = holder
		state.bubble = b
		state.cage = FxMesh.make("fx_shield", root.CFrame, 3.8, rgb(120, 200, 255), nil, holder)
	elseif not up and state.bubble then
		state.bubble:Destroy()
		state.bubble = nil
		if state.cage then
			state.cage:Destroy()
			state.cage = nil
		end
	end
	if state.bubble then
		local strength = math.clamp(shield / shieldMax, 0, 1)
		state.bubble.Transparency = 0.85 - 0.3 * strength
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
		if state.bubble and root then
			-- with the body, a clip can lift it far off its root
			local torso = model:FindFirstChild("UpperTorso") :: BasePart?
			local middle = CFrame.new(if torso then torso.Position - Vector3.new(0, 0.6, 0) else root.Position)
			state.bubble.CFrame = middle
			if state.cage then
				-- bright for a moment only: a lit cage round the fighter hides every move he makes inside it
				local since = math.min((clock - (state.rang or 0)) / 0.5, 1)
				state.cage.Transparency = 0.5 + 0.47 * since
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
		disc = rgb(255, 110, 40),
		material = Enum.Material.Neon,
		clear = 0.55,
		texture = FIRE,
		tint = rgb(255, 140, 50),
		rate = 60,
		size = 2.2,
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
		disc = rgb(110, 50, 150),
		material = Enum.Material.Neon,
		clear = 0.65,
		texture = SMOKE,
		tint = rgb(140, 200, 90),
		rate = 50,
		size = 6,
		height = 4,
		rise = 1,
		life = 2,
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
	fire = {
		circleOf(rgb(255, 130, 50), 0.4),
		{
			name = "fx_flame",
			count = 7,
			out = 0.75,
			up = 0,
			scale = function(radius)
				return Vector3.one * math.clamp(radius * 0.16, 0.8, 2)
			end,
			colour = rgb(255, 120, 40),
			clear = 0.15,
			spin = 0.4,
			flicker = 0.35,
		},
	},
	rain = { circleOf(rgb(90, 170, 255), 0.3) },
	spring = { circleOf(rgb(110, 240, 220), -0.5) },
	plague = {
		circleOf(rgb(130, 70, 170), 0.3),
		{
			name = "fx_thorn",
			count = 5,
			out = 0.65,
			up = 0,
			scale = function(radius)
				return Vector3.one * math.clamp(radius * 0.2, 1, 2.4)
			end,
			colour = rgb(140, 200, 90),
			clear = 0,
			spin = 0.3,
			flicker = 0.1,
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
			colour = rgb(34, 24, 18),
			clear = 0,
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
			colour = rgb(60, 170, 130),
			clear = 0.3,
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
	if kind == "smoke" then
		e.LightEmission = 0
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(1, 1) })
	elseif kind == "tornado" then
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
				piece.part.Transparency = piece.clear - 0.4 * math.clamp(1 - age / 0.7, 0, 1)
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
