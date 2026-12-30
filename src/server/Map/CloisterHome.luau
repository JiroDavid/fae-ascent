--!strict
-- the home of the Cloister Oni and the Wendigo (Data/CloisterSite), behind Features.NewMobs. Made when the server
-- starts, from pieces already in the place: nothing saved is touched. When it stands, the oni's old den and the old
-- place of the wendigo's lair give way to it (Map/ArenaBuild, Map/SpawnMarks)
local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")

local Shared = game:GetService("ReplicatedStorage").Shared
local Site = require(Shared.Data.CloisterSite)
local TollKit = require(Shared.Data.TollKit)
local Ground = require(Shared.Rules.CloisterGround)
local ArenaData = require(script.Parent.ArenaData)
local InfectedBuild = require(script.Parent.InfectedBuild)

local STONE = Color3.fromRGB(196, 190, 176)
local FLAGS = Color3.fromRGB(178, 172, 160)
local TIMBER = Color3.fromRGB(104, 74, 52)
local STEPS = 5

-- den: stands in the old den's place among Map/ArenaBuild's homes
local CloisterHome: { den: Folder?, build: () -> boolean } = { den = nil } :: any

-- the terrain to Rules/CloisterGround, 4 stud voxels written by occupancy
local function level()
	local terrain = workspace.Terrain
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { terrain }
	local rect, feather = Site.level.rect, Site.level.feather
	local south = Site.lair.z + Site.lair.r + Site.lair.feather
	local region = Region3.new(
		Vector3.new(rect[1] - feather, Site.COURT - 24, rect[3] - feather),
		Vector3.new(rect[2] + feather, Site.COURT + 40, south)
	):ExpandToGrid(4)
	local materials, occupancy = terrain:ReadVoxels(region, 4)
	local low = region.CFrame.Position - region.Size / 2
	for i = 1, #materials do
		for k = 1, #materials[i][1] do
			local x, z = low.X + (i - 0.5) * 4, low.Z + (k - 0.5) * 4
			local _, weight = Ground.target(x, z)
			if weight == 0 then
				continue
			end
			local hit = workspace:Raycast(Vector3.new(x, Site.COURT + 120, z), Vector3.new(0, -200, 0), params)
			if not hit then
				continue
			end
			local top = Ground.height(x, z, hit.Position.Y)
			for j = 1, #materials[i] do
				local fill = Ground.fill(top, low.Y + (j - 1) * 4)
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

local function inside(x: number, z: number): boolean
	local rect = Site.floor
	if x > Site.terrace[1] - 2 and x < rect[2] + 2 and z > rect[3] - 2 and z < rect[4] + 2 then
		return true
	end
	local road = Site.road
	if x > road[1] and x < road[2] and z > road[3] and z < road[4] then
		return true
	end
	return (x - Site.lair.x) ^ 2 + (z - Site.lair.z) ^ 2 < (Site.lair.r - 2) ^ 2
end

-- the old trees and grass that would stand in the court or the lair wait in ServerStorage
local function clear()
	local root = workspace:FindFirstChild("ElderVibe")
	if not root then
		return
	end
	local store = Instance.new("Folder")
	store.Name = "CloisterHidden"
	store.Parent = ServerStorage
	for _, name in { "Trees", "Flora" } do
		local folder = root:FindFirstChild(name)
		for _, child in if folder then folder:GetChildren() else {} do
			if child:IsA("PVInstance") then
				local at = child:GetPivot().Position
				if inside(at.X, at.Z) then
					child.Parent = store
				end
			end
		end
	end
end

local function part(parent: Instance, name: string, at: CFrame, size: Vector3, solid: boolean): Part
	local made = Instance.new("Part")
	made.Name, made.Size, made.CFrame = name, size, at
	made.Anchored, made.CanTouch = true, false
	made.CanCollide, made.CanQuery = solid, solid
	made.Parent = parent
	return made
end

local function hidden(parent: Instance, name: string, at: CFrame, size: Vector3, solid: boolean): Part
	local made = part(parent, name, at, size, solid)
	made.Transparency, made.CastShadow = 1, false
	return made
end

-- dressed stone from x0..x1 and z0..z1, its top at top
local function block(
	parent: Instance,
	x0: number,
	x1: number,
	z0: number,
	z1: number,
	top: number,
	tall: number,
	colour: Color3
)
	local size = Vector3.new(x1 - x0, tall, z1 - z0)
	local made = part(parent, "Stone", CFrame.new((x0 + x1) / 2, top - tall / 2, (z0 + z1) / 2), size, true)
	made.Material, made.MaterialVariant, made.Color = Enum.Material.Limestone, "FA_warden_stone", colour
end

local function masonry(parent: Instance)
	-- what may be stood on (Services/Ground)
	local floors = Instance.new("Folder")
	floors.Name = "Floors"
	floors.Parent = parent
	local floor, terrace, stair = Site.floor, Site.terrace, Site.stair
	-- under the flags: the flags of the kit are thin and ragged at their edge
	block(floors, floor[1], floor[2], floor[3], floor[4], Site.COURT, 2, FLAGS)
	block(floors, terrace[1], terrace[2], terrace[3], terrace[4], Site.TERRACE, Site.TERRACE - Site.COURT + 8, STONE)
	local rise = Site.TERRACE - Site.COURT
	local run = (stair[1] - stair[2]) / STEPS
	for i = 1, STEPS do
		local top = Site.COURT + rise * i / STEPS
		block(floors, stair[2], stair[1] - (i - 1) * run, stair[3], stair[4], top, top - Site.COURT + 1, STONE)
	end
	for _, d in Site.daises do
		block(floors, d[1], d[2], d[3], d[4], Site.COURT + d[5], d[5] + 1, STONE)
	end
	for _, s in Site.stones do
		block(parent, s[1] - s[4] / 2, s[1] + s[4] / 2, s[3] - s[6] / 2, s[3] + s[6] / 2, s[2] + s[5] / 2, s[5], STONE)
	end
end

local function pieces(folder: Instance): (number, number)
	local drawn, missing = 0, 0
	for _, entry in Site.pieces do
		local name, scale = entry[1], entry[6]
		local at = CFrame.new(entry[2], entry[3], entry[4]) * CFrame.Angles(0, entry[5], 0)
		local pivot = Site.pivot[name]
		local own = if pivot then at * CFrame.new(-Vector3.new(pivot[1], pivot[2], pivot[3]) * scale) else at
		local made, lost = InfectedBuild.court(folder, name, own, scale)
		drawn, missing = drawn + made, missing + lost
		for _, box in Site.solids[name] or {} do
			local middle = Vector3.new(box[1], box[2], box[3]) * scale
			local size = Vector3.new(box[4], box[5], box[6]) * scale
			hidden(folder, "Solid", own * CFrame.new(middle), size, true)
		end
	end
	return drawn, missing
end

-- the camp things: the toll kit's meshes, or plain timber where it is not in the place
local function gear(folder: Instance)
	local store = ServerStorage:FindFirstChild("TollKit")
	for _, entry in Site.gear do
		local data = (TollKit.pieces :: any)[entry[1]]
		local frame = CFrame.new(entry[2], entry[3], entry[4]) * CFrame.Angles(0, entry[5], 0)
		local template = store and store:FindFirstChild(entry[1])
		if template then
			local mesh = template:Clone() :: MeshPart
			mesh.Anchored, mesh.CanCollide, mesh.CanQuery, mesh.CanTouch = true, false, false, false
			mesh.CFrame = frame * CFrame.new(data.at)
			mesh.Parent = folder
		end
		for _, box in data.solid do
			local made = part(folder, "Collider", frame * CFrame.new(box[1]), box[2], true)
			made.Material, made.Color = Enum.Material.Wood, TIMBER
			made.Transparency = if template then 1 else 0
		end
	end
end

local function atmosphere(folder: Instance)
	for _, row in Site.flames do
		local holder = hidden(
			folder,
			"Flame",
			CFrame.new(row[1], row[2], row[3]),
			Vector3.new(row[4] * 0.6, 0.2, row[4] * 0.6),
			false
		)
		holder:SetAttribute("Size", row[4])
		holder:SetAttribute("Reach", row[5])
		CollectionService:AddTag(holder, "WardenFlame")
	end
	for _, row in Site.mist do
		local bank =
			hidden(folder, "Mist", CFrame.new(row[1], row[2], row[3]), Vector3.new(row[4], row[5], row[6]), false)
		bank:SetAttribute("Color", Color3.fromRGB(150, 172, 180))
		CollectionService:AddTag(bank, "WardenMist")
	end
end

-- false when the kit is not there: then the old den and lair stay as they were
function CloisterHome.build(): boolean
	if workspace:FindFirstChild("CloisterHome") or not workspace:FindFirstChild("ElderVibe") then
		return false
	end
	local folder = Instance.new("Folder")
	folder.Name = "CloisterHome"
	local drawn, missing = pieces(folder)
	if drawn == 0 or missing > 0 then
		warn(`CloisterHome: {missing} meshes of the court's kit are missing, the old den stays`)
		folder:Destroy()
		return false
	end
	masonry(folder)
	gear(folder)
	atmosphere(folder)
	level()
	clear()
	folder.Parent = workspace
	for name, middle in Site.middles do
		ArenaData.middles[name] = middle
	end
	local den = Instance.new("Folder")
	den.Name = "oni"
	CloisterHome.den = den
	return true
end

return CloisterHome
