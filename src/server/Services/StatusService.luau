--!strict
-- buffs and shields on player characters, curses on enemies, the fields skills leave behind and the summons that hunt
local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local FxMesh = require(game:GetService("ReplicatedStorage").Shared.FxMesh)
local Status = require(game:GetService("ReplicatedStorage").Shared.Rules.Status)

local StatusService = {}

local function now(): number
	return workspace:GetServerTimeNow()
end

local fields: Folder
local function holder(): Folder
	if not fields or not fields.Parent then
		fields = Instance.new("Folder")
		fields.Name = "Fields"
		fields.Parent = workspace
	end
	return fields
end

function StatusService.get(model: Instance?, stat: string): number
	if not model then
		return 0
	end
	local amountKey, endsKey = Status.key(stat)
	return Status.value(model:GetAttribute(amountKey) :: number?, model:GetAttribute(endsKey) :: number?, now())
end

-- every cast that still runs, the attributes only show the strongest
local layers: { [Instance]: { [string]: { Status.Layer } } } = setmetatable({}, { __mode = "k" }) :: any

local function show(model: Instance, stat: string)
	local amountKey, endsKey = Status.key(stat)
	local held = layers[model]
	local top = held and held[stat] and Status.top(held[stat], now())
	model:SetAttribute(amountKey, top and top.amount)
	model:SetAttribute(endsKey, top and top.ends)
end

function StatusService.apply(model: Instance, stat: string, amount: number, seconds: number)
	local t = now()
	local held = layers[model] or {}
	layers[model] = held
	held[stat] = Status.add(held[stat] or {}, stat, amount, t + seconds, t)
	show(model, stat)
	-- a weaker one underneath comes up when this one is over
	task.delay(seconds + 0.02, function()
		if model.Parent then
			show(model, stat)
		end
	end)
end

-- a shield is health on top of health: the bigger one stays and it fades after a while
-- element says what it is made of, clients draw it that way
function StatusService.shield(model: Model, amount: number, element: string?)
	local t = now()
	local left = if ((model:GetAttribute("ShieldUntil") or 0) :: number) > t
		then (model:GetAttribute("Shield") or 0) :: number
		else 0
	model:SetAttribute("Shield", math.max(left, math.round(amount)))
	model:SetAttribute("ShieldMax", math.max(left, math.round(amount)))
	model:SetAttribute("ShieldElement", element)
	model:SetAttribute("ShieldUntil", t + Status.SHIELD_TIME)
end

-- what is left of a blow once the shield took its part
function StatusService.absorb(model: Instance?, damage: number): number
	if not model or ((model:GetAttribute("ShieldUntil") or 0) :: number) <= now() then
		return damage
	end
	local left, rest = Status.absorb((model:GetAttribute("Shield") or 0) :: number, damage)
	model:SetAttribute("Shield", left)
	if left <= 0 then
		model:SetAttribute("ShieldUntil", nil)
	end
	return rest
end

-- living player characters near a point, the caster included
function StatusService.allies(at: Vector3, radius: number): { Model }
	local out = {}
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local hum = character and character:FindFirstChildOfClass("Humanoid")
		if character and root and hum and hum.Health > 0 and (root.Position - at).Magnitude <= radius then
			table.insert(out, character)
		end
	end
	return out
end

-- an invisible marker every client dresses up as smoke, rain, a tornado and so on
function StatusService.field(kind: string, element: string?, at: CFrame, radius: number, seconds: number): BasePart
	local marker = Instance.new("Part")
	marker.Name = kind
	marker.Anchored, marker.CanCollide, marker.CanQuery, marker.CanTouch = true, false, false, false
	marker.Transparency = 1
	marker.Size = Vector3.one
	marker.CFrame = at
	marker:SetAttribute("Kind", kind)
	marker:SetAttribute("Element", element or "")
	marker:SetAttribute("Radius", radius)
	marker:SetAttribute("Ends", now() + seconds)
	CollectionService:AddTag(marker, "Field")
	marker.Parent = holder()
	Debris:AddItem(marker, seconds + 0.5)
	return marker
end

---------------------------------------------------------------- summons

export type Summon = { model: Model, owner: Model, goal: CFrame, still: boolean, slot: number }
local moving: { Summon } = {}
local stepping: RBXScriptConnection? = nil

local function stepAll(dt: number)
	for i = #moving, 1, -1 do
		local s = moving[i]
		if not s.model.Parent then
			table.remove(moving, i)
			continue
		end
		local at = s.model:GetPivot()
		s.model:PivotTo(at:Lerp(s.goal, math.min(1, dt * 9)))
	end
	if #moving == 0 and stepping then
		stepping:Disconnect()
		stepping = nil
	end
end

local function dress(model: Model, colour: Color3)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			d.CastShadow = false
		end
	end
	local glow = Instance.new("Highlight")
	glow.FillColor, glow.FillTransparency = colour, 0.15
	glow.OutlineColor, glow.OutlineTransparency = colour:Lerp(Color3.new(1, 1, 1), 0.5), 0.2
	glow.DepthMode = Enum.HighlightDepthMode.Occluded
	glow.Parent = model
end

local function piece(model: Model, size: Vector3, at: CFrame, colour: Color3, shape: Enum.PartType?): BasePart
	local p = Instance.new("Part")
	p.Size, p.CFrame, p.Color = size, at, colour
	p.Material = Enum.Material.Neon
	p.Shape = shape or Enum.PartType.Block
	p.Parent = model
	return p
end

-- a copy of the caster made of shadow
local SHADOW = Color3.fromRGB(24, 18, 40)
local SHADOW_EDGE = Color3.fromRGB(120, 90, 210)

-- a copy of the caster made of shadow: no clothes, no face, no colour, only a dark shape with a violet edge
local function shadowOf(owner: Model): Model
	local was = owner.Archivable
	owner.Archivable = true
	local copy = owner:Clone()
	owner.Archivable = was
	for _, d in copy:GetDescendants() do
		if
			d:IsA("Script")
			or d:IsA("LocalScript")
			or d:IsA("Humanoid")
			or d:IsA("ForceField")
			or d:IsA("Clothing")
			or d:IsA("ShirtGraphic")
			or d:IsA("Decal")
			or d:IsA("Texture")
			or d:IsA("SurfaceAppearance")
			or d:IsA("ParticleEmitter")
			or d:IsA("Highlight")
			or d:IsA("Light")
			or d:IsA("Trail")
			or d:IsA("BillboardGui")
		then
			d:Destroy()
		elseif d:IsA("MeshPart") then
			d.TextureID = ""
		elseif d:IsA("SpecialMesh") then
			d.TextureId = ""
		end
	end
	for _, d in copy:GetDescendants() do
		if d:IsA("BasePart") then
			d.Color = SHADOW
			d.Material = Enum.Material.SmoothPlastic
			d.Transparency = if d.Name == "HumanoidRootPart" then 1 else math.max(d.Transparency, 0.15)
		end
	end
	copy.PrimaryPart = copy:FindFirstChild("HumanoidRootPart") :: BasePart?
	dress(copy, SHADOW)
	local glow = copy:FindFirstChildOfClass("Highlight") :: Highlight
	-- a full fill is a flat hole in the picture, half of it keeps the folds of the body
	glow.FillTransparency, glow.OutlineColor, glow.OutlineTransparency = 0.5, SHADOW_EDGE, 0.15
	local root = copy.PrimaryPart
	if root then
		local wisps = Instance.new("ParticleEmitter")
		wisps.Texture = "rbxasset://textures/particles/smoke_main.dds"
		wisps.Color = ColorSequence.new(Color3.fromRGB(40, 28, 70))
		wisps.Rate, wisps.Lifetime = 18, NumberRange.new(0.6, 1)
		wisps.Speed, wisps.SpreadAngle = NumberRange.new(0.5, 1.5), Vector2.new(180, 180)
		wisps.Acceleration = Vector3.new(0, 3, 0)
		wisps.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2), NumberSequenceKeypoint.new(1, 0) })
		wisps.Transparency =
			NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
		wisps.Parent = root
	end
	return copy
end

local function beast(colour: Color3): Model
	local model = Instance.new("Model")
	-- the spirit wolf from Blender: see-through light with a bright edge
	local spirit = FxMesh.make("fx_beast", CFrame.new(), 0.85, colour, Enum.Material.Neon, model)
	if spirit then
		spirit.Transparency = 0.3
		model.PrimaryPart = spirit
		dress(model, colour)
		local glow = model:FindFirstChildOfClass("Highlight") :: Highlight
		glow.FillTransparency, glow.OutlineTransparency = 0.6, 0
		return model
	end
	local o = CFrame.new()
	local body = piece(model, Vector3.new(1.8, 1.6, 4), o * CFrame.new(0, 2.2, 0), colour)
	piece(model, Vector3.new(1.6, 1.4, 1.6), o * CFrame.new(0, 3, -2.4), colour)
	for _, x in { -0.5, 0.5 } do
		piece(model, Vector3.new(0.4, 0.8, 0.3), o * CFrame.new(x, 4, -2.3) * CFrame.Angles(0, 0, x * 0.4), colour)
	end
	for _, at in
		{
			Vector3.new(-0.6, 0.8, -1.4),
			Vector3.new(0.6, 0.8, -1.4),
			Vector3.new(-0.6, 0.8, 1.4),
			Vector3.new(0.6, 0.8, 1.4),
		}
	do
		piece(model, Vector3.new(0.5, 1.6, 0.5), o + at, colour)
	end
	piece(model, Vector3.new(0.4, 0.4, 2.2), o * CFrame.new(0, 2.9, 2.6) * CFrame.Angles(0.6, 0, 0), colour)
	model.PrimaryPart = body
	for _, p in model:GetChildren() do
		(p :: BasePart).Transparency = 0.25
	end
	dress(model, colour)
	return model
end

local function turret(colour: Color3): Model
	local model = Instance.new("Model")
	local frame = FxMesh.make("fx_turret", CFrame.new(), 1.4, Color3.fromRGB(140, 148, 166), Enum.Material.Metal, model)
	local core = FxMesh.make("fx_turret_core", CFrame.new(), 1.4, colour, Enum.Material.Neon, model)
	if frame and core then
		model.PrimaryPart = frame
		return model
	end
	if frame then
		frame:Destroy()
	end
	if core then
		core:Destroy()
	end
	local iron, steel, brass = Color3.fromRGB(70, 76, 90), Color3.fromRGB(150, 160, 178), Color3.fromRGB(196, 140, 62)
	local function plate(size: Vector3, cf: CFrame, tone: Color3, shape: Enum.PartType?): BasePart
		local p = piece(model, size, cf, tone, shape)
		p.Material = Enum.Material.Metal
		return p
	end
	local lying = CFrame.Angles(0, 0, math.rad(90))
	local base = plate(Vector3.new(0.5, 1.7, 1.7), CFrame.new(0, 1, 0) * lying, iron, Enum.PartType.Cylinder)
	plate(Vector3.new(0.25, 2.1, 2.1), CFrame.new(0, 1.35, 0) * lying, brass, Enum.PartType.Cylinder)
	for i = 0, 3 do
		local out = CFrame.Angles(0, math.rad(45 + i * 90), 0)
		plate(Vector3.new(0.4, 0.4, 1.7), out * CFrame.new(0, 0.6, -1) * CFrame.Angles(math.rad(-32), 0, 0), steel)
		plate(Vector3.new(0.7, 0.2, 0.7), out * CFrame.new(0, 0.1, -1.7), iron)
	end
	plate(Vector3.new(1.5, 1, 1.7), CFrame.new(0, 2, 0.1), steel)
	plate(Vector3.new(1.1, 0.35, 1.3), CFrame.new(0, 2.65, 0.15), iron)
	for side = -1, 1, 2 do
		plate(Vector3.new(0.22, 1.2, 1.3), CFrame.new(side * 0.88, 2, 0.1) * CFrame.Angles(0, 0, side * 0.16), brass)
		local barrel = CFrame.new(side * 0.36, 2.05, -1.5) * CFrame.Angles(0, math.rad(90), 0)
		plate(Vector3.new(1.9, 0.38, 0.38), barrel, iron, Enum.PartType.Cylinder)
		plate(Vector3.new(0.3, 0.56, 0.56), barrel * CFrame.new(0.8, 0, 0), brass, Enum.PartType.Cylinder)
	end
	piece(model, Vector3.new(0.7, 0.16, 0.16), CFrame.new(0, 2.2, 0.98), colour)
	piece(model, Vector3.new(0.5, 0.5, 0.5), CFrame.new(0, 2.95, 0.15), colour, Enum.PartType.Ball)
	-- the drum lies on its side, the turret as a whole stands upright on the ground
	base.PivotOffset = base.CFrame:Inverse()
	model.PrimaryPart = base
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
		end
	end
	return model
end

-- never behind him: that is where his camera is
local SPOTS = { Vector3.new(-5.5, 0, -1), Vector3.new(5.5, 0, -1), Vector3.new(-9, 0, -4), Vector3.new(9, 0, -4) }
-- round an enemy each has a side of its own, seen from the owner, whose own place stays free
local SIDES = { 80, -80, 145, -145 }

-- where a summon waits next to its owner
local function beside(owner: Model, slot: number, feet: number): CFrame
	local root = owner:FindFirstChild("HumanoidRootPart") :: BasePart?
	local at = if root then root.CFrame else owner:GetPivot()
	local spot = SPOTS[(slot - 1) % #SPOTS + 1]
	return at * CFrame.new(spot.X, feet, spot.Z)
end

function StatusService.summon(kind: string, owner: Model, colour: Color3, slot: number, seconds: number): Summon
	local model = if kind == "shadow" then shadowOf(owner) elseif kind == "turret" then turret(colour) else beast(colour)
	model.Name = if kind == "shadow" then "Shadow Clone" elseif kind == "turret" then "Spark Turret" else "Spirit Beast"
	-- a copied character stands on its root, the built ones stand on the ground
	local feet = if kind == "shadow" then 0 else -3
	local start = beside(owner, slot, feet)
	model:PivotTo(start)
	model:SetAttribute("Summon", kind)
	model.Parent = holder()
	Debris:AddItem(model, seconds + 0.5)
	local s: Summon = { model = model, owner = owner, goal = start, still = kind == "turret", slot = slot }
	table.insert(moving, s)
	if not stepping then
		stepping = RunService.Heartbeat:Connect(stepAll)
	end
	return s
end

-- somebody who can be hit, and where the middle of the body is on the server
export type Foe = { model: Model, hum: Humanoid, at: Vector3 }

-- the summon runs at the target, or a turret turns and shoots
function StatusService.strike(s: Summon, target: Vector3?)
	local at = s.model:GetPivot()
	local feet = if s.model:GetAttribute("Summon") == "shadow" then 0 else -3
	if not target then
		if not s.still then
			s.goal = beside(s.owner, s.slot, feet)
		end
		return
	end
	local flat = Vector3.new(target.X, at.Y, target.Z)
	if s.still then
		s.goal = CFrame.lookAt(at.Position, flat)
		local from = at.Position + Vector3.new(0, 2.2, 0)
		local length = (target - from).Magnitude
		local beam = Instance.new("Part")
		beam.Anchored, beam.CanCollide, beam.CanQuery, beam.CanTouch = true, false, false, false
		beam.Material, beam.Color = Enum.Material.Neon, Color3.fromRGB(255, 220, 110)
		beam.Name = "TurretShot"
		beam.Size = Vector3.new(0.14, 0.14, length)
		beam.CFrame = CFrame.lookAt(from, target) * CFrame.new(0, 0, -length / 2)
		beam.Parent = holder()
		Debris:AddItem(beam, 0.12)
		return
	end
	local side = (s.owner:GetPivot().Position - target) * Vector3.new(1, 0, 1)
	side = if side.Magnitude > 0.1 then side.Unit else Vector3.zAxis
	side = CFrame.Angles(0, math.rad(SIDES[(s.slot - 1) % #SIDES + 1]), 0) * side
	local stand = target + side * 3.2
	stand = Vector3.new(stand.X, target.Y + feet, stand.Z)
	s.goal = CFrame.lookAt(stand, Vector3.new(target.X, stand.Y, target.Z))
end

-- the nearest living enemy to a point
function StatusService.nearest(foes: { Foe }, at: Vector3, radius: number): Foe?
	local best: Foe?, closest = nil, radius
	for _, foe in foes do
		local d = (foe.at - at).Magnitude
		if d <= closest then
			best, closest = foe, d
		end
	end
	return best
end

return StatusService
