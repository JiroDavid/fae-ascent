--!strict
-- Studio-only: plants Elderwood with the uploaded flora set.
local ServerStorage = game:GetService("ServerStorage")

local Islands = require(script.Parent.IslandsBuild).Islands
local Data = require(script.Parent.FloraData) :: { [string]: Vector3 }

local IslandsForest = {}

local function templates(): { [string]: { MeshPart } }
	local groups: { [string]: { MeshPart } } = {}
	for _, part in (ServerStorage:FindFirstChild("FaeKit") :: Instance):GetDescendants() do
		if part:IsA("MeshPart") and Data[part.Name] then
			local asset = string.match(part.Name, "^(.-)_") :: string
			groups[asset] = groups[asset] or {}
			table.insert(groups[asset], part)
		end
	end
	return groups
end

local function plant(group: { MeshPart }, at: Vector3, yaw: number, scale: number, parent: Instance, name: string, solid: boolean)
	local model = Instance.new("Model")
	model.Name = name
	local base = CFrame.new(at) * CFrame.Angles(0, yaw, 0)
	for _, source in group do
		local part = source:Clone()
		part.Size = source.Size * scale
		part.CFrame = base * CFrame.new(Data[source.Name] * scale) * source.CFrame.Rotation
		part.Anchored = true
		local bark = string.find(source.Name, "_Bark") ~= nil
		part.CanCollide = solid and bark
		part.CanQuery = solid and bark
		part.CanTouch = false
		part.CastShadow = scale > 0.3
		part.Parent = model
	end
	model.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM
	model.Parent = parent
end

local function ground(x: number, z: number): (number?, Enum.Material?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	params.IgnoreWater = false
	local hit = workspace:Raycast(Vector3.new(x, 900, z), Vector3.new(0, -960, 0), params)
	if not hit then
		return nil, nil
	end
	return hit.Position.Y, hit.Material
end

-- local x, z, radius: places that stay open
local CLEAR = {
	{ 420, -180, 170 },
	{ 300, 180, 120 },
	{ -100, 520, 250 },
	{ -150, -120, 270 },
	{ 1140, 0, 190 },
	{ -620, -480, 130 },
}

local function open(x: number, z: number): boolean
	for _, c in CLEAR do
		if (x - c[1]) ^ 2 + (z - c[2]) ^ 2 < c[3] ^ 2 then
			return false
		end
	end
	return true
end

function IslandsForest.elderwood(): string
	local isle = Islands.Elderwood
	local old = workspace:FindFirstChild("Elderwood")
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = "Elderwood"
	folder.Parent = workspace
	local groups = templates()
	local rng = Random.new(isle.seed)

	local y = ground(isle.x - 150, isle.z - 120)
	plant(groups.Elder2, Vector3.new(isle.x - 150, (y or 120) - 6, isle.z - 120), 0.4, 1.75, folder, "ElderTree", true)

	local function scatter(kinds: { string }, step: number, chance: number, low: number, high: number, name: string, solid: boolean): number
		local count = 0
		for gx = -isle.rx, isle.rx, step do
			for gz = -isle.rz, isle.rz, step do
				local x = gx + rng:NextNumber(-0.45, 0.45) * step
				local z = gz + rng:NextNumber(-0.45, 0.45) * step
				local patch = math.noise(x / 260, z / 260, 2.2)
				if rng:NextNumber() < chance + patch * 0.5 and open(x, z) then
					local h, material = ground(isle.x + x, isle.z + z)
					if h and h > 8 and (material == Enum.Material.Grass or material == Enum.Material.LeafyGrass) then
						local scale = rng:NextNumber(low, high) * (if x < -350 then 1.3 else 1)
						local kind = kinds[rng:NextInteger(1, #kinds)]
						plant(groups[kind], Vector3.new(isle.x + x, h - 1.5, isle.z + z), rng:NextNumber(0, math.pi * 2), scale, folder, name, solid)
						count += 1
						if count % 40 == 0 then
							task.wait()
						end
					end
				end
			end
		end
		return count
	end

	local trees = scatter({ "Elder1", "Elder3", "Elder4", "Elder5", "Elder6" }, 82, 0.72, 0.22, 0.54, "Tree", true)
	local young = scatter({ "Elder1", "Elder3", "Elder6" }, 54, 0.34, 0.07, 0.15, "Sapling", false)
	local shrubs = scatter({ "Shrub1", "Shrub2", "Shrub3" }, 42, 0.34, 0.7, 2.1, "Shrub", false)
	return `trees={trees} young={young} shrubs={shrubs}`
end

return IslandsForest
