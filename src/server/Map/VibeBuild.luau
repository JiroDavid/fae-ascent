--!strict
-- builds the dockside look sample from art/vibe_scene.py; run from Studio, not at game start
local InsertService = game:GetService("InsertService")
local MaterialService = game:GetService("MaterialService")

local VibeData = require(script.Parent.VibeData) :: any
local VibeWater = require(script.Parent.VibeWater) :: any
local Flora = require(script.Parent.Flora) :: any

local VibeBuild = {}
VibeBuild.Origin = Vector3.new(9000, 0, 0)
VibeBuild.Scale = 1.6

local KIT = 104356242146538

local TEXTURES: { [string]: { number } } = {
	stone = { 93055750515393, 122931178338828, 120044419064568 },
	cobble = { 128007284509832, 126863310189346, 92536451331079 },
	plank = { 111003824631953, 81036262115621, 78799864588528 },
	slate = { 99786922751055, 73389991886977, 108193665948750 },
	rock = { 126025657918108, 126268425618061, 118663595595062 },
	bark = { 121428084807014, 80870675598442, 137496978222827 },
}
local BASE: { [string]: Enum.Material } = {
	stone = Enum.Material.Brick,
	cobble = Enum.Material.Cobblestone,
	plank = Enum.Material.WoodPlanks,
	slate = Enum.Material.Slate,
	rock = Enum.Material.Rock,
	bark = Enum.Material.Wood,
}
local CARDS: { [string]: number } = {
	Leaves = 98514387800402,
	LeavesFine = 85305255509373,
	Vine = 100466183103562,
	FlowerPink = 81057870942438,
	FlowerWhite = 106034884840722,
	Blossom = 134949379720669,
}
local GLOW = Color3.fromRGB(255, 128, 36)

local function uri(id: number): string
	return "rbxassetid://" .. id
end

local function variants()
	for name, maps in TEXTURES do
		local existing = MaterialService:FindFirstChild("FA_" .. name)
		local v = (existing or Instance.new("MaterialVariant")) :: MaterialVariant
		v.Name = "FA_" .. name
		v.BaseMaterial = BASE[name]
		v.ColorMap = uri(maps[1])
		v.NormalMap = uri(maps[2])
		v.RoughnessMap = uri(maps[3])
		v.MaterialPattern = if name == "rock" then Enum.MaterialPattern.Organic else Enum.MaterialPattern.Regular
		for _, info in VibeData.mats do
			if info.tex == name then
				v.StudsPerTile = info.tile * VibeBuild.Scale
				break
			end
		end
		v.Parent = MaterialService
	end
end

function VibeBuild.loadKit(): { [string]: MeshPart }
	local model = InsertService:LoadAsset(KIT)
	local found: { [string]: MeshPart } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			found[d.Name] = d
		end
	end
	return found
end

local function dress(part: MeshPart, mat: string)
	part.Anchored = true
	part.CanTouch = false
	part.TextureID = ""
	local card = CARDS[mat]
	if card then
		part.Material = Enum.Material.SmoothPlastic
		part.Color = Color3.new(1, 1, 1)
		part.DoubleSided = true
		part.CanCollide = false
		part.CanQuery = false
		local look = Instance.new("SurfaceAppearance")
		look.AlphaMode = Enum.AlphaMode.Transparency
		look.ColorMap = uri(card)
		look.Parent = part
		return
	end
	local info = VibeData.mats[mat]
	part.Color = Color3.fromRGB(info.tint[1], info.tint[2], info.tint[3])
	if mat == "Glow" then
		part.Material = Enum.Material.Neon
		part.Color = GLOW
		part.CanCollide = false
		part.CastShadow = false
	elseif mat == "Foam" or mat == "LipWater" then
		part.Material = if mat == "Foam" then Enum.Material.SmoothPlastic else Enum.Material.Glass
		part.Transparency = if mat == "Foam" then 0.15 else 0.45
		part.CanCollide = false
		part.CanQuery = false
		part.CastShadow = false
	elseif info.tex ~= "" then
		part.Material = BASE[info.tex]
		part.MaterialVariant = "FA_" .. info.tex
	elseif mat == "Sail" then
		part.Material = Enum.Material.Fabric
		part.DoubleSided = true
	elseif mat == "Snow" then
		part.Material = Enum.Material.Snow
	else
		part.Material = Enum.Material.SmoothPlastic
	end
end

local function folder(name: string, parent: Instance): Folder
	local f = parent:FindFirstChild(name) :: Folder?
	if f then
		return f
	end
	local new = Instance.new("Folder")
	new.Name = name
	new.Parent = parent
	return new
end

-- one kit piece at `at`; size stretches the piece's own axes, scale is studs per scene unit
-- home picks the flower palette (elder, moon, forge or sample), default the one set by the running build
function VibeBuild.piece(kit: { [string]: MeshPart }, name: string, at: CFrame, size: Vector3, scale: number, home: string?): Model
	local piece = VibeData.pieces[name]
	local model = Instance.new("Model")
	model.Name = name
	for _, mesh in piece.meshes do
		local mat: string = mesh[1]
		local card = Flora.isCard(mat)
		if card then
			Flora.card(model, name, mat, at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * size * scale), size * scale, home)
			if not Flora.keepsCard(name, mat) then
				continue
			end
		end
		local source = kit[name .. "__" .. mat]
		assert(source, "missing mesh " .. name .. "__" .. mat)
		local part = source:Clone()
		part:ClearAllChildren()
		part.Name = mat
		dress(part, mat)
		if card then
			Flora.foliage(part, home)
		end
		if name == "Ship" or name == "Skiff" then
			part.DoubleSided = true
		end
		if name:match("^Weeds") then
			part.CanCollide = false
		end
		part.Size = source.Size * size * scale
		part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * size * scale)
		part.Parent = model
	end
	local boxes = VibeData.colliders[name]
	if boxes then
		for _, mesh in model:GetChildren() do
			if mesh:IsA("BasePart") then
				mesh.CanCollide = false
			end
		end
		for _, box in boxes do
			local wall = Instance.new("Part")
			wall.Name = "Collider"
			wall.Anchored = true
			wall.CanTouch = false
			wall.CastShadow = false
			wall.Transparency = 1
			wall.Size = Vector3.new(box[4], box[5], box[6]) * size * scale
			wall.CFrame = at
				* CFrame.new(Vector3.new(box[1], box[2], box[3]) * size * scale)
				* CFrame.Angles(0, box[7], 0)
				* CFrame.Angles(0, 0, box[8])
			wall.Parent = model
		end
	end
	for _, light in piece.lights do
		local holder = Instance.new("Part")
		holder.Name = "Lamp"
		holder.Anchored = true
		holder.CanCollide = false
		holder.CanQuery = false
		holder.CanTouch = false
		holder.Transparency = 1
		holder.Size = Vector3.one
		holder.CFrame = at * CFrame.new(Vector3.new(light[1], light[2], light[3]) * size * scale + Vector3.new(0, 0, -1.4))
		local lamp = Instance.new("PointLight")
		lamp.Color = Color3.fromRGB(255, 152, 62)
		lamp.Range = 22
		lamp.Brightness = 1.6
		lamp.Shadows = false
		lamp.Parent = holder
		holder.Parent = model
	end
	return model
end

VibeBuild.variants = variants

-- cliff rock is placed for the outside view; push it back out of any room it pokes into
function VibeBuild.clearRooms(houses: { Model }, rocks: Instance)
	local only = OverlapParams.new()
	only.FilterType = Enum.RaycastFilterType.Include
	only.FilterDescendantsInstances = { rocks }
	local moved = 0
	for _, house in houses do
		local mesh = house:FindFirstChild("Plaster") :: BasePart?
		if not mesh then
			continue
		end
		-- the colliders cover every storey, the plaster mesh only the upper ones
		local turn = CFrame.new(mesh.Position) * mesh.CFrame.Rotation
		local low, high = Vector3.one * math.huge, -Vector3.one * math.huge
		for _, c in house:GetChildren() do
			if c.Name == "Collider" then
				local p = turn:PointToObjectSpace((c :: BasePart).Position)
				low, high = low:Min(p), high:Max(p)
			end
		end
		if low.X > high.X then
			continue
		end
		low += Vector3.yAxis * 2
		local room = turn * CFrame.new((low + high) / 2)
		local size = (high - low) * Vector3.new(0.85, 1, 0.85)
		for _ = 1, 6 do
			local hits = workspace:GetPartsInPart((function()
				local probe = Instance.new("Part")
				probe.Anchored = true
				probe.Size = size
				probe.CFrame = room
				probe.Transparency = 1
				probe.Parent = workspace
				task.defer(probe.Destroy, probe)
				return probe
			end)(), only)
			if #hits == 0 then
				break
			end
			local done: { [Instance]: boolean } = {}
			for _, hit in hits do
				local rock = hit.Parent :: Model
				if not done[rock] then
					done[rock] = true
					local away = (rock:GetPivot().Position - room.Position) * Vector3.new(1, 0, 1)
					rock:PivotTo(rock:GetPivot() + (if away.Magnitude > 0.1 then away.Unit else Vector3.zAxis) * 2.5)
					moved += 1
				end
			end
		end
	end
	return moved
end

-- opts: origin, name, onLake (keep the existing lake terrain), noPeaks, home (flora palette, default sample)
function VibeBuild.build(opts: { origin: Vector3?, name: string?, onLake: boolean?, noPeaks: boolean?, home: string? }?)
	local options = opts or {}
	local rootName = options.name or "VibeSample"
	local old = workspace:FindFirstChild(rootName)
	if old then
		old:Destroy()
	end
	variants()
	Flora.homeland = options.home or "sample"
	local kit = VibeBuild.loadKit()
	local root = Instance.new("Folder")
	root.Name = rootName
	local o, s = options.origin or VibeBuild.Origin, VibeBuild.Scale
	local lamps = 0

	for index, item in VibeData.placed do
		local name: string = item[1]
		if options.noPeaks and name:sub(1, 4) == "Peak" then
			continue
		end
		local piece = VibeData.pieces[name]
		local at = CFrame.new(o + Vector3.new(item[2], item[3], item[4]) * s) * CFrame.Angles(0, item[5], 0)
		local size = Vector3.new(item[6], item[7], item[8])
		local model = VibeBuild.piece(kit, name, at, size, s)
		lamps += #piece.lights
		if index % 2 == 0 then
			for _, spot in piece.smoke do
				local vent = Instance.new("Part")
				vent.Name = "Chimney"
				vent.Anchored = true
				vent.CanCollide = false
				vent.CanQuery = false
				vent.CanTouch = false
				vent.Transparency = 1
				vent.Size = Vector3.one
				vent.CFrame = CFrame.new(at:PointToWorldSpace(Vector3.new(spot[1], spot[2], spot[3]) * size * s))
				local puff = Instance.new("ParticleEmitter")
				puff.Texture = "rbxasset://textures/particles/smoke_main.dds"
				puff.Color = ColorSequence.new(Color3.fromRGB(226, 218, 214))
				puff.Size = NumberSequence.new(1.5, 7)
				puff.Transparency = NumberSequence.new(0.6, 1)
				puff.Lifetime = NumberRange.new(5, 7)
				puff.Rate = 3
				puff.Speed = NumberRange.new(2, 3)
				puff.Acceleration = Vector3.new(0.5, 0.2, 0.2)
				puff.RotSpeed = NumberRange.new(-20, 20)
				puff.Rotation = NumberRange.new(0, 360)
				puff.Parent = vent
				vent.Parent = model
			end
		end
		if name:sub(1, 4) == "Peak" then
			model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
		end
		local group = if name:match("^Rock") then "Cliffs"
			elseif name:match("^Bush") or name:match("^Flowers") or name:match("^Vines") or name:match("^Reeds") or name:match("^Lilies") then "Greenery"
			elseif name:match("^Oak") or name:match("^Sakura") then "Trees"
			elseif name:match("^House") or name:match("^Tower") or name:match("^Bridge") or name:match("^Stall") then "Buildings"
			elseif name:match("^Peak") then "Mountains"
			else "Props"
		model.Parent = folder(group, root)
		if index % 60 == 0 then
			task.wait()
		end
	end

	root.Parent = workspace
	local houses = {}
	for _, m in root:GetDescendants() do
		if m:IsA("Model") and m.Name:match("^House") then
			table.insert(houses, m)
		end
	end
	local rocks = root:FindFirstChild("Cliffs")
	if rocks then
		VibeBuild.clearRooms(houses, rocks)
	end
	VibeWater.apply(root, o, s, VibeData.falls, options.onLake)
	return { placed = #VibeData.placed, lamps = lamps, root = root }
end

return VibeBuild
