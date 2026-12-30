-- run once in Edit (command bar) in the lab after uploading art/out/redroot/RedrootKit.fbx and its maps and putting
-- their ids into src/shared/Data/RedrootSample.luau. Makes ServerStorage.RedrootKit (the meshes with their
-- SurfaceAppearances) and the ground and flesh MaterialVariants, then save the place. Running it again rebuilds both
local InsertService = game:GetService("InsertService")
local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Data = require(ReplicatedStorage.Shared.Data.RedrootSample:Clone()) :: any

local function id(n: number): string
	return "rbxassetid://" .. n
end

for _, spec in
	{
		{ "edge", Enum.Material.Ground, 12, "rough" },
		{ "crust", Enum.Material.Ground, 12, "rough_wet" },
		{ "flesh", Enum.Material.Fabric, 11, "rough_wet" },
	}
do
	local key = spec[1] :: string
	local maps = Data.maps[key]
	if maps.color == 0 or maps.normal == 0 or maps[spec[4]] == 0 then
		warn(`no ids for {key}`)
		continue
	end
	local name = "FA_redroot_" .. key
	local v = MaterialService:FindFirstChild(name) or Instance.new("MaterialVariant")
	assert(v:IsA("MaterialVariant"))
	v.Name = name
	v.BaseMaterial = spec[2] :: Enum.Material
	v.StudsPerTile = spec[3] :: number
	v.ColorMap, v.NormalMap, v.RoughnessMap = id(maps.color), id(maps.normal), id(maps[spec[4]])
	v.Parent = MaterialService
end

-- the city's own bark and cobbles (ids as in src/server/Map/VibeBuild.luau), which the lab does not build by itself.
-- The bark borrows the planks' roughness map: moderation refused its own
for _, spec in
	{
		{ "FA_bark", Enum.Material.Wood, 9.6, 121428084807014, 80870675598442, 78799864588528 },
		{ "FA_cobble", Enum.Material.Cobblestone, 12.8, 128007284509832, 126863310189346, 92536451331079 },
	} :: { { any } }
do
	local v = MaterialService:FindFirstChild(spec[1]) or Instance.new("MaterialVariant")
	v.Name, v.BaseMaterial, v.StudsPerTile = spec[1], spec[2], spec[3]
	v.ColorMap, v.NormalMap, v.RoughnessMap = id(spec[4]), id(spec[5]), id(spec[6])
	v.Parent = MaterialService
end

assert(Data.model ~= 0, "no model id")
local loaded = InsertService:LoadAsset(Data.model)
local old = ServerStorage:FindFirstChild("RedrootKit")
if old then
	old:Destroy()
end
local stash = Instance.new("Folder")
stash.Name = "RedrootKit"
local bare = 0
for _, d in loaded:GetDescendants() do
	if not d:IsA("MeshPart") then
		continue
	end
	local part = d:Clone()
	local set = part.Name:match("^%a+_(%a+)_")
	if set == "growth" or set == "props" then
		local maps = Data.maps[set]
		if maps.color == 0 then
			bare += 1
		else
			local look = Instance.new("SurfaceAppearance")
			look.ColorMap, look.NormalMap, look.RoughnessMap = id(maps.color), id(maps.normal), id(maps.rough)
			if set == "props" then
				look.MetalnessMap = id(maps.metal)
			end
			look.Parent = part
		end
	elseif set == "leaf" then
		local look = Instance.new("SurfaceAppearance")
		look.AlphaMode = Enum.AlphaMode.Transparency
		look.ColorMap = id(Data.leafCard)
		look.Color = if part.Name:find("dry") then Color3.fromRGB(232, 138, 66) else Color3.fromRGB(214, 164, 92)
		look.Parent = part
	end
	part.Parent = stash
end
stash.Parent = ServerStorage
loaded:Destroy()
print(`RedrootKit: {#stash:GetChildren()} meshes, {bare} without maps`)
