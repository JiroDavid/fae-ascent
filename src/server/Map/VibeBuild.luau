--!strict
-- builds the dockside look sample from art/vibe_scene.py; run from Studio, not at game start
local InsertService = game:GetService("InsertService")
local MaterialService = game:GetService("MaterialService")

local VibeData = require(script.Parent.VibeData) :: any

local VibeBuild = {}
VibeBuild.Origin = Vector3.new(9000, 0, 0)
VibeBuild.Scale = 1.6

local KIT = 104317914836871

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
local FALLS = 137011369076839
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

local function loadKit(): { [string]: MeshPart }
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

local function water()
	local o, s = VibeBuild.Origin, VibeBuild.Scale
	local terrain = workspace.Terrain
	terrain:FillBlock(CFrame.new(o + Vector3.new(0, -20, 180 * s)), Vector3.new(1000, 8, 1200), Enum.Material.Sand)
	terrain:FillBlock(CFrame.new(o + Vector3.new(0, -8, 180 * s)), Vector3.new(1000, 16, 1200), Enum.Material.Water)
end

local function falls(root: Instance)
	local o, s = VibeBuild.Origin, VibeBuild.Scale
	local f = folder("Waterfalls", root)
	for i, fall in VibeData.falls do
		local top = o + Vector3.new(fall[1], fall[2], fall[3]) * s
		local width = fall[4] * s
		local holder = Instance.new("Part")
		holder.Name = "Fall" .. i
		holder.Anchored = true
		holder.CanCollide = false
		holder.CanQuery = false
		holder.Transparency = 1
		holder.Size = Vector3.new(width, 1, 4)
		holder.CFrame = CFrame.new(top.X, 0.5, top.Z)
		holder.Parent = f
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Parent, b.Parent = holder, holder
		a.WorldPosition = top
		b.WorldPosition = Vector3.new(top.X, -1, top.Z)
		for layer = 1, 2 do
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1 = a, b
			beam.Texture = uri(FALLS)
			beam.TextureMode = Enum.TextureMode.Static
			beam.TextureLength = 22 * layer
			beam.TextureSpeed = -0.9 * layer
			beam.Width0 = width * (if layer == 1 then 0.9 else 0.6)
			beam.Width1 = width * (if layer == 1 then 1.35 else 0.9)
			beam.Transparency = NumberSequence.new(0.05)
			beam.FaceCamera = true
			beam.LightInfluence = 0.6
			beam.Brightness = 1.4
			beam.Segments = 1
			beam.ZOffset = layer * 0.5
			beam.Parent = holder
		end
		local mist = Instance.new("ParticleEmitter")
		mist.Texture = "rbxasset://textures/particles/smoke_main.dds"
		mist.Color = ColorSequence.new(Color3.fromRGB(214, 232, 245))
		mist.Size = NumberSequence.new(width * 0.5, width * 1.3)
		mist.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.2, 0.78),
			NumberSequenceKeypoint.new(1, 1),
		})
		mist.Lifetime = NumberRange.new(3, 5)
		mist.Rate = 6
		mist.Speed = NumberRange.new(1, 4)
		mist.SpreadAngle = Vector2.new(60, 60)
		mist.LightInfluence = 0.8
		mist.Parent = holder
	end
end

function VibeBuild.build()
	local old = workspace:FindFirstChild("VibeSample")
	if old then
		old:Destroy()
	end
	variants()
	local kit = loadKit()
	local root = Instance.new("Folder")
	root.Name = "VibeSample"
	local o, s = VibeBuild.Origin, VibeBuild.Scale
	local lamps = 0

	for index, item in VibeData.placed do
		local name: string = item[1]
		local piece = VibeData.pieces[name]
		local at = CFrame.new(o + Vector3.new(item[2], item[3], item[4]) * s) * CFrame.Angles(0, item[5], 0)
		local size = Vector3.new(item[6], item[7], item[8])
		local model = Instance.new("Model")
		model.Name = name
		for _, mesh in piece.meshes do
			local mat: string = mesh[1]
			local source = kit[name .. "__" .. mat]
			assert(source, "missing mesh " .. name .. "__" .. mat)
			local part = source:Clone()
			part:ClearAllChildren()
			part.Name = mat
			dress(part, mat)
			if name == "Ship" or name == "Skiff" then
				part.DoubleSided = true
			end
			part.Size = source.Size * size * s
			part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * size * s)
			part.Parent = model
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
			holder.CFrame = at * CFrame.new(Vector3.new(light[1], light[2], light[3]) * size * s + Vector3.new(0, 0, -1.4))
			local lamp = Instance.new("PointLight")
			lamp.Color = Color3.fromRGB(255, 152, 62)
			lamp.Range = 22
			lamp.Brightness = 1.6
			lamp.Shadows = false
			lamp.Parent = holder
			holder.Parent = model
			lamps += 1
		end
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

	falls(root)
	root.Parent = workspace
	water()
	return { placed = #VibeData.placed, lamps = lamps }
end

return VibeBuild
