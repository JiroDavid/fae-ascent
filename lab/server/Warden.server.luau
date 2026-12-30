--!strict
-- lab only: the Warden's post, where Vaelith is fought, far north of the dummies and raised clear of the baseplate.
-- A pad by the lab spawn takes you to the head of its stair. Meshes come from ServerStorage.WardenKit (made by
-- tools/warden_studio.luau, which also adds the SurfaceAppearances a game script may not), else from the uploaded
-- model, else they are drawn as plain blocks. workspace LabWarden says which.
local CollectionService = game:GetService("CollectionService")
local InsertService = game:GetService("InsertService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Data = require(Shared:WaitForChild("Data"):WaitForChild("WardenSample")) :: any

-- the court's floor top; its forest floor is 14 below and must clear the baseplate
local ORIGIN = CFrame.new(0, 24, -520)
local PAD_AT = Vector3.new(24, 0.6, 40)
local PLAIN: { [string]: Color3 } = {
	flags = Color3.fromRGB(160, 152, 136),
	stone = Color3.fromRGB(150, 142, 126),
	gear = Color3.fromRGB(94, 127, 114),
	growth = Color3.fromRGB(96, 40, 44),
	leaf = Color3.fromRGB(96, 110, 60),
	crust = Color3.fromRGB(96, 56, 48),
	edge = Color3.fromRGB(112, 100, 66),
}

local templates: { [string]: BasePart } = {}
local function collect(from: Instance)
	for _, d in from:GetDescendants() do
		if d:IsA("MeshPart") then
			templates[d.Name] = d
		end
	end
end

local stash = ServerStorage:FindFirstChild("WardenKit")
if stash then
	collect(stash)
elseif Data.model ~= 0 then
	local ok, loaded = pcall(function()
		return InsertService:LoadAsset(Data.model)
	end)
	if ok then
		collect(loaded)
	else
		warn(`Warden: model {Data.model} did not load`)
	end
end

local folder = Instance.new("Folder")
folder.Name = "Warden"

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
		if info.set == "leaf" or info.set == "glow" then
			return nil
		end
		part = Instance.new("Part")
		part.Color = PLAIN[info.set] or Color3.fromRGB(info.color[1], info.color[2], info.color[3])
		part.Material = Enum.Material.SmoothPlastic
		part.Transparency = if info.name:find("Floor") then 0 else 0.6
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
	local base = ORIGIN * CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0)
	local model = Instance.new("Model")
	model.Name = name
	for _, info in Data.pieces[name] do
		local part = mesh(info, scale)
		if not part then
			missing += 1
			continue
		end
		part.CFrame = base * CFrame.new(Vector3.new(info.offset[1], info.offset[2], info.offset[3]) * scale)
		-- the flags lie flat and the far trees are only a backdrop
		part.CastShadow = not (name == "Floor" or name:find("^Far") or name:find("^Ground"))
		part.Parent = model
		drawn += 1
	end
	model.Parent = folder
end

for i, row in Data.solid do
	local solid = Instance.new("Part")
	local fence = row[9] == 1
	solid.Name = if fence then `Fence{i}` else `Solid{i}`
	solid.Size = Vector3.new(row[4], row[5], row[6])
	solid.CFrame = ORIGIN
		* CFrame.new(row[1], row[2], row[3])
		* CFrame.Angles(0, row[7], 0)
		* CFrame.Angles(row[8], 0, 0)
	solid.Transparency = 1
	solid.CastShadow = false
	still(solid, true)
	-- a fence only stops a body: the camera and rays go through it
	solid.CanQuery = not fence
	solid.Parent = folder
end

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

-- invisible holders the client's WardenMood fills with particles
local function holder(tag: string, row: { number }, size: Vector3)
	local part = Instance.new("Part")
	part.Name = tag
	part.Size = size
	part.CFrame = ORIGIN * CFrame.new(row[1], row[2], row[3])
	part.Transparency = 1
	part.CastShadow = false
	still(part, false)
	if tag == "WardenFlame" then
		part:SetAttribute("Size", row[4])
	end
	CollectionService:AddTag(part, tag)
	part.Parent = folder
end
for _, row in Data.flames do
	holder("WardenFlame", row, Vector3.new(row[4] * 0.6, 0.2, row[4] * 0.6))
end
for _, row in Data.mist do
	holder("WardenMist", row, Vector3.new(row[4], row[5], row[6]))
end
for _, row in Data.leaves do
	holder("WardenLeaves", row, Vector3.new(row[4], row[5], row[6]))
end

local arrive = ORIGIN * CFrame.new(Data.entrance[1], Data.entrance[2], Data.entrance[3])
local pad = Instance.new("Part")
pad.Name = "ToWarden"
pad.Size = Vector3.new(6, 0.4, 6)
pad.Position = PAD_AT
pad.Anchored = true
pad.Color = Color3.fromRGB(94, 127, 114)
pad.Material = Enum.Material.Slate
pad.Parent = folder
local sign = Instance.new("BillboardGui")
sign.Size = UDim2.fromOffset(160, 32)
sign.StudsOffsetWorldSpace = Vector3.new(0, 4, 0)
sign.MaxDistance = 60
local label = Instance.new("TextLabel")
label.Size = UDim2.fromScale(1, 1)
label.BackgroundTransparency = 1
label.Text = "Warden's post"
label.TextColor3 = Color3.fromRGB(236, 228, 212)
label.TextStrokeTransparency = 0.3
label.TextScaled = true
label.Parent = sign
sign.Parent = pad
pad.Touched:Connect(function(hit)
	local character = hit:FindFirstAncestorOfClass("Model")
	if character and Players:GetPlayerFromCharacter(character) then
		-- face down the stair, toward the court
		character:PivotTo(CFrame.lookAt(arrive.Position, Vector3.new(ORIGIN.X, arrive.Y, ORIGIN.Z)))
	end
end)

folder.Parent = workspace
-- Vaelith himself: a field of MobService, its middle the middle of the court (Spots makes the folder)
local fight = Instance.new("Part")
fight.Name, fight.Anchored, fight.Transparency = "vaelith", true, 1
fight.CanCollide, fight.CanQuery, fight.CanTouch = false, false, false
fight.Size, fight.Position = Vector3.new(128, 1, 128), ORIGIN.Position
fight:SetAttribute("Count", 1)
fight.Parent = workspace:WaitForChild("MobSpots")

workspace:SetAttribute(
	"LabWarden",
	`{if stash then "stash" elseif next(templates) then "model" else "blocks"}: {drawn} parts, {missing} left out`
)
