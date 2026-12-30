-- run once in Edit (command bar) after uploading the maps of art/pbr_sets.py, then save the place. Fill IDS with the
-- image ids; a variant with a missing id is skipped and reported. Running it again updates the same variants
local MaterialService = game:GetService("MaterialService")

local IDS = {
	plaster = { color = 118820370368152, normal = 86689117024418, rough = 90483823706871 },
	rooftile = { color = 70601787729165, normal = 71248503526239, rough = 118215772615152 },
	timber = { color = 77321859466290, normal = 116253886603449, rough = 132349533364008 },
	ground = { color = 75678104318862, normal = 77591283960676, rough = 132548808459093 },
	infected = { color = 0, normal = 0, rough = 0, rough_wet = 0 },
	cobble = { rough_wet = 110570617174734 },
	stone = { rough_wet = 112714509540650 },
	plank = { rough_wet = 83739080733863 },
	rock = { rough_wet = 135100830606169 },
}
local NEW = {
	plaster = { Enum.Material.Plaster, 10 },
	rooftile = { Enum.Material.ClayRoofTiles, 16 },
	timber = { Enum.Material.WoodPlanks, 5 },
	ground = { Enum.Material.Ground, 10 },
	infected = { Enum.Material.Ground, 10 },
}

local function id(n: number): string
	return "rbxassetid://" .. n
end

local function variant(name: string): MaterialVariant
	local v = MaterialService:FindFirstChild(name)
	if v and v:IsA("MaterialVariant") then
		return v
	end
	local made = Instance.new("MaterialVariant")
	made.Name = name
	made.Parent = MaterialService
	return made
end

local made, skipped = {}, {}
for key, info in NEW do
	local ids = IDS[key]
	if ids.color == 0 or ids.normal == 0 or ids.rough == 0 then
		table.insert(skipped, "FA_" .. key)
		continue
	end
	local v = variant("FA_" .. key)
	v.BaseMaterial, v.StudsPerTile = info[1], info[2]
	v.ColorMap, v.NormalMap, v.RoughnessMap = id(ids.color), id(ids.normal), id(ids.rough)
	table.insert(made, v.Name)
end
-- a wet variant is the dry one with the puddle roughness map
for key, ids in IDS :: { [string]: { rough_wet: number? } } do
	local wet = ids.rough_wet
	if not wet then
		continue
	end
	local dry = MaterialService:FindFirstChild("FA_" .. key)
	if wet == 0 or not (dry and dry:IsA("MaterialVariant")) then
		table.insert(skipped, `FA_{key}_wet`)
		continue
	end
	local v = variant(`FA_{key}_wet`)
	v.BaseMaterial, v.StudsPerTile, v.MaterialPattern = dry.BaseMaterial, dry.StudsPerTile, dry.MaterialPattern
	v.ColorMap, v.NormalMap, v.MetalnessMap = dry.ColorMap, dry.NormalMap, dry.MetalnessMap
	v.RoughnessMap = id(wet)
	table.insert(made, v.Name)
end
return `made: {table.concat(made, ", ")}\nskipped: {table.concat(skipped, ", ")}`
