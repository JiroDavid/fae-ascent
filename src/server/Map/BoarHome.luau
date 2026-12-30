--!strict
-- the home of the boars in Boar Woods (Data/BoarSite), behind Features.NewMobs. Made when the server starts, from
-- pieces already in the place: nothing saved is touched. When it stands, the old wallow gives way to it (Map/ArenaBuild)
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")

local Shared = game:GetService("ReplicatedStorage").Shared
local Arenas = require(Shared.Data.Arenas)
local Site = require(Shared.Data.BoarSite)
local HomeLife = require(Shared.Data.HomeLife)
local WorldMap = require(Shared.Data.WorldMap)
local Ground = require(Shared.Rules.CloisterGround)
local ArenaData = require(script.Parent.ArenaData)
local ElderVibeData = require(script.Parent.ElderVibeData) :: any
local InfectedBuild = require(script.Parent.InfectedBuild)
local retry = require(script.Parent.Parent.Services.Retry)

-- ElderVibe's kit is drawn this much bigger than its data (Map/ElderVibeBuild)
local ELDER = 1.6
-- what of each piece is used: the wood and the stone, none of its cards, motes or blossom
local MATS = { Bark = true, BarkPale = true, Moss = true, Rock = true, RockDark = true }
local FOLDERS = { "Flora", "Rocks", "Trees" }

-- den: stands in the old wallow's place among Map/ArenaBuild's homes
local BoarHome: { den: Folder?, build: () -> boolean } = { den = nil } :: any

local function terrainOnly(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	return params
end

-- the mud lies level in the bowl and one sinks into it a little. A part: the map paints its terrain mud blue
local function mud(parent: Instance)
	local middle, deep = Site.middle, 0.6
	-- several rounds over each other make a torn edge
	for i, row in { { 0, 0, 1 }, { 5, 3, 0.8 }, { -6, 2, 0.75 }, { 2, -7, 0.7 }, { -3, 7, 0.72 } } do
		local made = Instance.new("Part")
		made.Name, made.Shape = "Mud", Enum.PartType.Cylinder
		local wide = Site.bowl.mud * 2 * 0.86 * row[3]
		made.Size = Vector3.new(1, wide, wide)
		made.CFrame = CFrame.new(middle[1] + row[1], middle[2] + deep - 0.5 - i * 0.015, middle[3] + row[2])
			* CFrame.Angles(0, 0, math.pi / 2)
		made.Material, made.Color, made.Reflectance = Enum.Material.Mud, Color3.fromRGB(84, 62, 44), 0.04
		made.Anchored, made.CanCollide, made.CanTouch, made.CanQuery = true, false, false, false
		made.CastShadow = false
		made.Parent = parent
	end
end

-- the terrain to Site.target, 4 stud voxels written by occupancy
local function level()
	local terrain = workspace.Terrain
	local params = terrainOnly()
	local middle, H = Site.middle, Site.HEIGHT
	local reach = Site.level.r + Site.level.feather
	local region = Region3.new(
		Vector3.new(middle[1] - reach, H - 28, middle[3] - reach),
		Vector3.new(middle[1] + reach, H + 40, middle[3] + reach)
	):ExpandToGrid(4)
	local materials, occupancy = terrain:ReadVoxels(region, 4)
	local low = region.CFrame.Position - region.Size / 2
	for i = 1, #materials do
		for k = 1, #materials[i][1] do
			local x, z = low.X + (i - 0.5) * 4, low.Z + (k - 0.5) * 4
			local _, weight = Site.target(x, z)
			if weight == 0 then
				continue
			end
			local hit = workspace:Raycast(Vector3.new(x, H + 120, z), Vector3.new(0, -200, 0), params)
			if not hit then
				continue
			end
			local top = Site.ground(x, z, hit.Position.Y)
			for j = 1, #materials[i] do
				local bottom = low.Y + (j - 1) * 4
				local fill = Ground.fill(top, bottom)
				occupancy[i][j][k] = fill
				if fill == 0 then
					materials[i][j][k] = Enum.Material.Air
				elseif weight == 1 or materials[i][j][k] == Enum.Material.Air then
					materials[i][j][k] = Enum.Material.Ground
				end
			end
		end
	end
	terrain:WriteVoxels(region, 4, materials, occupancy)
end

-- where the ground will be at a point once it is levelled
local function floorAt(x: number, z: number): number
	local target, weight = Site.target(x, z)
	if weight == 1 then
		return target
	end
	local hit = workspace:Raycast(Vector3.new(x, Site.HEIGHT + 120, z), Vector3.new(0, -200, 0), terrainOnly())
	return Site.ground(x, z, if hit then hit.Position.Y else WorldMap.height(x, z))
end

local function solid(parent: Instance, at: CFrame, size: Vector3)
	local made = Instance.new("Part")
	made.Name, made.Size, made.CFrame = "Solid", size, at
	made.Anchored, made.CanTouch, made.CastShadow = true, false, false
	made.Transparency, made.Material = 1, Enum.Material.Wood
	made.Parent = parent
end

local function still(part: BasePart)
	part.Anchored, part.CanCollide, part.CanTouch = true, false, false
	part.CanQuery = false
end

-- the meshes of one of Elderwood's pieces, taken from any that stands in the map
local function template(name: string): { BasePart }
	local root = workspace:FindFirstChild("ElderVibe")
	for _, where in FOLDERS do
		local folder = root and root:FindFirstChild(where)
		local model = folder and folder:FindFirstChild(name)
		if model then
			local out = {}
			for _, child in model:GetChildren() do
				if child:IsA("MeshPart") and MATS[child.Name] then
					table.insert(out, child)
				end
			end
			return out
		end
	end
	return {}
end

-- false when one of the pieces is not in the map
local function elder(folder: Instance): boolean
	local known: { [string]: { BasePart } } = {}
	for _, row in Site.elder do
		local sources = known[row.name] or template(row.name)
		known[row.name] = sources
		if #sources == 0 then
			warn(`BoarHome: no {row.name} in ElderVibe`)
			return false
		end
		local s = row.k * ELDER
		local at = CFrame.new(row.x, floorAt(row.x, row.z) + row.lift, row.z) * CFrame.Angles(0, row.yaw, 0)
		local model = Instance.new("Model")
		model.Name = row.name
		for _, mesh in ElderVibeData.pieces[row.name].meshes do
			for _, source in sources do
				if source.Name == mesh[1] then
					local part = source:Clone()
					still(part)
					part.Size = Vector3.new(mesh[5], mesh[6], mesh[7]) * s
					part.CFrame = at * CFrame.new(Vector3.new(mesh[2], mesh[3], mesh[4]) * s)
					part.Parent = model
					break
				end
			end
		end
		for _, box in ElderVibeData.colliders[row.name] do
			local middle = Vector3.new(box[1], box[2], box[3]) * s
			solid(model, at * CFrame.new(middle) * CFrame.Angles(0, box[7], 0), Vector3.new(box[4], box[5], box[6]) * s)
		end
		model.Parent = folder
	end
	return true
end

local function load(name: string): { [string]: BasePart }?
	local id = 0
	for _, home in Arenas.homes do
		if home.kits[name] then
			id = home.kits[name].model
		end
	end
	local model = retry(`BoarHome: {name}`, function()
		return InsertService:LoadAsset(id)
	end)
	if not model then
		return nil
	end
	local out = {}
	for _, d in model:GetDescendants() do
		if d:IsA("MeshPart") then
			out[d.Name] = d
		end
	end
	return out
end

local function map(name: string): number
	for _, home in Arenas.homes do
		if home.kits[name] then
			return home.kits[name].map
		end
	end
	return 0
end

-- the parts of the old homes' kits, with what stops a body in them
local function cuts(folder: Instance): boolean
	local kits: { [string]: { [string]: BasePart } } = {}
	for _, row in Site.cuts do
		local pieces = kits[row.kit] or load(row.kit)
		local source = pieces and pieces[row.part]
		if not (pieces and source) then
			warn(`BoarHome: no {row.kit} {row.part}`)
			return false
		end
		kits[row.kit] = pieces
		local data = ArenaData.kits[row.kit]
		local p = data.parts[row.part]
		local at = CFrame.new(row.x, floorAt(row.x, row.z) + row.lift, row.z) * CFrame.Angles(0, row.yaw, 0)
		local pivot = Vector3.new(row.pivot[1], row.pivot[2], row.pivot[3])
		local part = source:Clone()
		still(part)
		part.Name = row.part
		part.Size = Vector3.new(p[4], p[5], p[6]) * row.k
		part.CFrame = at * CFrame.new((Vector3.new(p[1], p[2], p[3]) - pivot) * row.k)
		part.TextureID, part.Color = `rbxassetid://{map(row.kit)}`, Color3.new(1, 1, 1)
		part.Material = Enum.Material.Plastic
		part.Parent = folder
		-- briar stops nobody, and the boar's own shields and banks are walked over
		if row.kit ~= "HomeBoar" or row.part == "Earth" then
			continue
		end
		for _, s in data.solids do
			local inside = math.abs(s[2] - p[1]) <= p[4] / 2
				and math.abs(s[3] - p[2]) <= p[5] / 2 + 1
				and math.abs(s[4] - p[3]) <= p[6] / 2
			if inside then
				local turned = CFrame.new(0, 0, 0, s[8], s[9], s[10], s[11], s[12], s[13], s[14], s[15], s[16])
				local middle = (Vector3.new(s[2], s[3], s[4]) - pivot) * row.k
				solid(folder, at * CFrame.new(middle) * turned, Vector3.new(s[5], s[6], s[7]) * row.k)
			end
		end
	end
	return true
end

local function thickets(folder: Instance): boolean
	for _, row in Site.thickets do
		local at = CFrame.new(row[1], floorAt(row[1], row[2]) - 1, row[2]) * CFrame.Angles(0, row[3], 0)
		local drawn, missing = InfectedBuild.court(folder, "Thicket", at, row[4])
		if drawn == 0 or missing > 0 then
			warn("BoarHome: the Warden's thicket is missing")
			return false
		end
	end
	return true
end

local function near(at: Vector3, name: string): boolean
	local open = Site.open
	local reach = if name == "EGiant"
		then open.giant
		elseif string.sub(name, 1, 5) == "ETree" or name == "EFir" then open.tree
		else open.small
	if (at.X - Site.middle[1]) ^ 2 + (at.Z - Site.middle[3]) ^ 2 < reach ^ 2 then
		return true
	end
	for _, cover in Site.covers do
		if (at.X - cover[1]) ^ 2 + (at.Z - cover[2]) ^ 2 < Site.path ^ 2 then
			return true
		end
	end
	return false
end

-- the old wood that would stand in the wallow or the stretch waits in ServerStorage
local function clear()
	local root = workspace:FindFirstChild("ElderVibe")
	if not root then
		return
	end
	local store = Instance.new("Folder")
	store.Name = "BoarHidden"
	store.Parent = ServerStorage
	for _, name in FOLDERS do
		local folder = root:FindFirstChild(name)
		for _, child in if folder then folder:GetChildren() else {} do
			if child:IsA("PVInstance") and near(child:GetPivot().Position, child.Name) then
				child.Parent = store
			end
		end
	end
end

-- false when a piece is not there: then the old wallow stays as it was
function BoarHome.build(): boolean
	if workspace:FindFirstChild("BoarHome") or not workspace:FindFirstChild("ElderVibe") then
		return false
	end
	local folder = Instance.new("Folder")
	folder.Name = "BoarHome"
	if not (elder(folder) and cuts(folder) and thickets(folder)) then
		folder:Destroy()
		return false
	end
	mud(folder)
	level()
	clear()
	folder.Parent = workspace
	ArenaData.middles.boar = Site.middle
	HomeLife.homes.boar, HomeLife.homes.bristle_boar = Site.life, Site.life
	local den = Instance.new("Folder")
	den.Name = "boar"
	BoarHome.den = den
	return true
end

return BoarHome
