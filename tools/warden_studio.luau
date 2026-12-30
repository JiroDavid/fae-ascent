-- run once in Edit (command bar) in the lab after uploading art/out/warden/WardenKit.fbx and its maps and putting their
-- ids into src/shared/Data/WardenSample.luau (and Redroot's, into RedrootSample.luau). Makes ServerStorage.WardenKit
-- (the meshes with their SurfaceAppearances) and the floor, wall and red ground MaterialVariants, then save the place.
-- Running it again rebuilds both
local InsertService = game:GetService("InsertService")
local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Data = require(ReplicatedStorage.Shared.Data.WardenSample:Clone()) :: any
local Red = require(ReplicatedStorage.Shared.Data.RedrootSample:Clone()) :: any

local function id(n: number): string
	return "rbxassetid://" .. n
end

local function variant(name: string, base: Enum.Material, tile: number, color: number, normal: number, rough: number)
	if color == 0 or normal == 0 or rough == 0 then
		warn(`no ids for {name}`)
		return
	end
	local v = MaterialService:FindFirstChild(name) or Instance.new("MaterialVariant")
	assert(v:IsA("MaterialVariant"))
	v.Name = name
	v.BaseMaterial = base
	v.StudsPerTile = tile
	v.ColorMap, v.NormalMap, v.RoughnessMap = id(color), id(normal), id(rough)
	v.Parent = MaterialService
end

local floor, stone = Data.maps.floor, Data.maps.stone
variant("FA_warden_floor", Enum.Material.Cobblestone, 14, floor.color, floor.normal, floor.rough)
variant("FA_warden_floor_worn", Enum.Material.Cobblestone, 14, floor.color, floor.normal, floor.rough_worn)
variant("FA_warden_stone", Enum.Material.Limestone, 12, stone.color, stone.normal, stone.rough)
local edge, crust = Red.maps.edge, Red.maps.crust
variant("FA_redroot_edge", Enum.Material.Ground, 12, edge.color, edge.normal, edge.rough)
variant("FA_redroot_crust", Enum.Material.Ground, 12, crust.color, crust.normal, crust.rough_wet)

assert(Data.model ~= 0, "no model id")
local loaded = InsertService:LoadAsset(Data.model)
local old = ServerStorage:FindFirstChild("WardenKit")
if old then
	old:Destroy()
end
local stash = Instance.new("Folder")
stash.Name = "WardenKit"
local bare = 0
for _, d in loaded:GetDescendants() do
	if not d:IsA("MeshPart") then
		continue
	end
	local part = d:Clone()
	local set = part.Name:match("^W%a+_(%a+)_")
	if set == "gear" or set == "growth" then
		local maps = if set == "gear" then Data.maps.gear else Red.maps.growth
		if maps.color == 0 then
			bare += 1
		else
			local look = Instance.new("SurfaceAppearance")
			look.ColorMap, look.NormalMap, look.RoughnessMap = id(maps.color), id(maps.normal), id(maps.rough)
			if set == "gear" then
				look.MetalnessMap = id(maps.metal)
			end
			look.Parent = part
		end
	elseif set == "leaf" then
		local look = Instance.new("SurfaceAppearance")
		look.AlphaMode = Enum.AlphaMode.Transparency
		look.ColorMap = id(Data.leafCard)
		look.Color = if part.Name:find("dry") then Color3.fromRGB(176, 118, 60) else Color3.fromRGB(214, 188, 92)
		look.Parent = part
	end
	part.Parent = stash
end
-- the new crowns, painted in their own colours (art/warden_leaves.py)
local crowns = Data.crowns
if crowns and crowns.model ~= 0 and crowns.olive ~= 0 and crowns.gold ~= 0 then
	for _, d in InsertService:LoadAsset(crowns.model):GetDescendants() do
		if d:IsA("MeshPart") then
			local part = d:Clone()
			local look = Instance.new("SurfaceAppearance")
			look.AlphaMode = Enum.AlphaMode.Transparency
			look.ColorMap = id(if part.Name:find("_gold$") then crowns.gold else crowns.olive)
			-- fully rough, or a card seen edge on mirrors the pale sky; the wall stone's map is near enough until then
			look.RoughnessMap = id(if (crowns.rough or 0) ~= 0 then crowns.rough else Data.maps.stone.rough)
			look.Parent = part
			part.Parent = stash
		end
	end
else
	warn("no ids for the new crowns: the old round ones stay")
end
stash.Parent = ServerStorage
loaded:Destroy()
print(`WardenKit: {#stash:GetChildren()} meshes, {bare} without maps. FA_bark must already be in MaterialService`)
