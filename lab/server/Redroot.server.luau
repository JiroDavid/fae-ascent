--!strict
-- lab only: the Redroot sample west of the dummies, 60 x 60 studs, walked in from +z. Meshes come from
-- ServerStorage.RedrootKit (made by tools/redroot_studio.luau, which also adds the SurfaceAppearances a game script
-- may not), else from the uploaded model, else they are drawn as plain blocks. workspace LabRedroot says which.
local CollectionService = game:GetService("CollectionService")
local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Data = require(Shared:WaitForChild("Data"):WaitForChild("RedrootSample")) :: any

local ORIGIN = CFrame.new(-170, 0, -120)
-- blocks standing in for missing meshes
local PLAIN: { [string]: Color3 } = {
	edge = Color3.fromRGB(150, 130, 90),
	crust = Color3.fromRGB(96, 56, 48),
	flesh = Color3.fromRGB(110, 40, 48),
	growth = Color3.fromRGB(140, 47, 58),
	props = Color3.fromRGB(226, 214, 192),
	leaf = Color3.fromRGB(150, 130, 70),
}

local templates: { [string]: BasePart } = {}
local function collect(from: Instance)
	for _, d in from:GetDescendants() do
		if d:IsA("MeshPart") then
			templates[d.Name] = d
		end
	end
end

local stash = ServerStorage:FindFirstChild("RedrootKit")
if stash then
	collect(stash)
elseif Data.model ~= 0 then
	local ok, loaded = pcall(function()
		return InsertService:LoadAsset(Data.model)
	end)
	if ok then
		collect(loaded)
	else
		warn(`Redroot: model {Data.model} did not load`)
	end
end

local folder = Instance.new("Folder")
folder.Name = "Redroot"

local function still(part: BasePart, solid: boolean)
	part.Anchored = true
	part.CanCollide = solid
	part.CanQuery = solid
	part.CanTouch = false
end

local function mesh(info: any, scale: number): BasePart?
	local template = templates[info.name]
	local part: BasePart
	if template then
		part = template:Clone()
	else
		-- small blades and leaves as blocks would only hide the layout
		if info.set == "leaf" or math.max(info.size[1], info.size[3]) < 2.5 or info.name:find("^Grass") then
			return nil
		end
		part = Instance.new("Part")
		part.Color = PLAIN[info.set] or Color3.fromRGB(info.color[1], info.color[2], info.color[3])
		part.Material = Enum.Material.SmoothPlastic
		part.Transparency = if info.name:find("^Ground") then 0 else 0.6
	end
	part.Name = info.name
	part.Size = Vector3.new(info.size[1], info.size[2], info.size[3]) * scale
	if template and part:IsA("MeshPart") then
		part.Color = Color3.fromRGB(info.color[1], info.color[2], info.color[3])
		part.Material = (Enum.Material :: any)[info.material]
		if info.variant then
			part.MaterialVariant = info.variant
		end
		part.DoubleSided = info.doubleSided == true
	end
	still(part, false)
	return part
end

local drawn, missing = 0, 0
for _, entry in Data.place do
	local name, x, y, z, yaw, scale = entry[1], entry[2], entry[3], entry[4], entry[5], entry[6]
	local piece = Data.pieces[name]
	local base = ORIGIN * CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0)
	local model = Instance.new("Model")
	model.Name = name
	for _, info in piece.meshes do
		local part = mesh(info, scale)
		if not part then
			missing += 1
			continue
		end
		part.CFrame = base * CFrame.new(Vector3.new(info.offset[1], info.offset[2], info.offset[3]) * scale)
		part.CastShadow = not (name:find("^Grass") or name:find("^Cilia") or piece.floor)
		if info.beat then
			CollectionService:AddTag(part, "RedrootBeat")
		end
		if info.hinge then
			local hinge = Vector3.new(info.hinge[1], info.hinge[2], info.hinge[3]) * scale
			part:SetAttribute("Hinge", (base * CFrame.new(hinge)).Position)
			part:SetAttribute("Axis", base:VectorToWorldSpace(Vector3.new(info.axis[1], info.axis[2], info.axis[3])))
			part:SetAttribute("Opens", info.opens)
		end
		if info.tears then
			part:SetAttribute("Tears", true)
		end
		if info.hinge or info.twitch or info.tears then
			CollectionService:AddTag(part, "RedrootSac")
		end
		part.Parent = model
		drawn += 1
	end
	for i, box in piece.solid do
		local solid = Instance.new("Part")
		solid.Name = `Solid{i}`
		solid.Size = Vector3.new(box[4], box[5], box[6]) * scale
		solid.CFrame = base * CFrame.new(Vector3.new(box[1], box[2], box[3]) * scale) * CFrame.Angles(0, box[7], 0)
		solid.Transparency = 1
		solid.CastShadow = false
		still(solid, true)
		solid.Parent = model
	end
	model.Parent = folder
end

-- one flat floor to walk on: the ground meshes heave a little but never more than half a stud
local floor = Instance.new("Part")
floor.Name = "Floor"
floor.Size = Vector3.new(60, 1, 60)
floor.CFrame = ORIGIN * CFrame.new(0, -0.3, 0)
floor.Transparency = 1
still(floor, true)
floor.Parent = folder

for _, row in Data.lights do
	local holder = Instance.new("Part")
	holder.Name = "Light"
	holder.Size = Vector3.one * 0.2
	holder.CFrame = ORIGIN * CFrame.new(row[1], row[2], row[3])
	holder.Transparency = 1
	still(holder, false)
	local light = Instance.new("PointLight")
	light.Color = Color3.fromRGB(row[4], row[5], row[6])
	light.Brightness = row[7]
	light.Range = row[8]
	light.Shadows = false
	light.Parent = holder
	holder.Parent = folder
end

for _, row in Data.mist do
	local zone = Instance.new("Part")
	zone.Name = "Mist"
	zone.Size = Vector3.new(row[4], row[5], row[6])
	zone.CFrame = ORIGIN * CFrame.new(row[1], row[2], row[3])
	zone.Transparency = 1
	still(zone, false)
	CollectionService:AddTag(zone, "InfectedZone")
	zone.Parent = folder
end

folder.Parent = workspace
workspace:SetAttribute(
	"LabRedroot",
	`{if stash then "stash" elseif next(templates) then "model" else "blocks"}: {drawn} parts, {missing} left out`
)
