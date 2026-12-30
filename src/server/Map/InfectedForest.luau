--!strict
-- the infected forest and Vaelith's court on Elderwood (Data/InfectedSite), behind Features.NewMobs. Everything is
-- made when the server starts: nothing in the saved place is touched, with the switch off all of it is gone
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Shared = ReplicatedStorage.Shared
local Features = require(Shared.Features)
local Site = require(Shared.Data.InfectedSite)
local Infected = require(Shared.Rules.InfectedGround)
local InfectedBuild = require(script.Parent.InfectedBuild)
local SpawnMarks = require(script.Parent.SpawnMarks)

local InfectedForest = {}

-- how far past a scene its flat ground runs out into the old one
local FEATHER = 20
-- east of this the village begins: its trees stay as they are
local VILLAGE_EDGE = -5475
local SICK = Color3.fromRGB(122, 74, 66)
local STAIR_WIDTH = 13
-- players this near the middle of the forest count for the size of its packs
local NEAR = 220

-- levels the terrain to one height, running out into the old ground round it. 4 stud voxels, written by occupancy
local function level(cx: number, cz: number, radius: number, height: number)
	local terrain = workspace.Terrain
	local reach = radius + FEATHER
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { terrain }
	local region =
		Region3.new(Vector3.new(cx - reach, height - 24, cz - reach), Vector3.new(cx + reach, height + 40, cz + reach))
			:ExpandToGrid(4)
	local materials, occupancy = terrain:ReadVoxels(region, 4)
	local low = region.CFrame.Position - region.Size / 2
	for i = 1, #materials do
		for k = 1, #materials[i][1] do
			local x, z = low.X + (i - 0.5) * 4, low.Z + (k - 0.5) * 4
			local d = math.sqrt((x - cx) ^ 2 + (z - cz) ^ 2)
			if d >= reach then
				continue
			end
			local hit = workspace:Raycast(Vector3.new(x, height + 120, z), Vector3.new(0, -200, 0), params)
			if not hit then
				continue
			end
			local weight = math.clamp((reach - d) / FEATHER, 0, 1)
			local top = hit.Position.Y + (height - hit.Position.Y) * weight
			for j = 1, #materials[i] do
				local fill = math.clamp((top - (low.Y + (j - 1) * 4)) / 4, 0, 1)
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

-- the old trees: gone where the scenes stand, sicker the nearer they are
local function sicken()
	local root = workspace:FindFirstChild("ElderVibe")
	if not root then
		return
	end
	local store = Instance.new("Folder")
	store.Name = "InfectedHidden"
	store.Parent = ServerStorage
	for _, name in { "Trees", "Flora" } do
		local folder = root:FindFirstChild(name)
		for _, child in if folder then folder:GetChildren() else {} do
			if not child:IsA("PVInstance") then
				continue
			end
			local at = child:GetPivot().Position
			if at.X > VILLAGE_EDGE then
				continue
			end
			local sickness = Infected.sickness(at.X, at.Z)
			if sickness >= 1 then
				child.Parent = store
			elseif sickness > 0 then
				local parts = child:GetDescendants()
				table.insert(parts, child)
				for _, part in parts do
					if part:IsA("BasePart") then
						part.Color = part.Color:Lerp(SICK, sickness * 0.85)
					end
				end
			end
		end
	end
end

local function frame(scene: Site.Scene, height: number): CFrame
	return CFrame.new(scene.x, height, scene.z) * CFrame.Angles(0, scene.yaw, 0)
end

-- from the forest floor to the back of the court's landing
local function stair(parent: Instance, court: CFrame)
	local top = court:PointToWorldSpace(Vector3.new(Site.landing[1], Site.landing[2], Site.landing[3] - 16))
	local foot = Vector3.new(Site.stairFoot[1], Site.floor, Site.stairFoot[2])
	local run = Vector3.new(top.X - foot.X, 0, top.Z - foot.Z)
	local rise = top.Y - foot.Y
	local steps = math.ceil(rise)
	local model = Instance.new("Model")
	model.Name = "CourtStair"
	model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	for i = 1, steps do
		local high = foot.Y + rise * i / steps
		local tall = high - (Site.floor - 6)
		local middle = foot + run * ((i - 0.5) / steps)
		local at = Vector3.new(middle.X, high - tall / 2, middle.Z)
		local step = Instance.new("Part")
		step.Name = "Step"
		step.Anchored, step.CanTouch = true, false
		step.Size = Vector3.new(STAIR_WIDTH, tall, run.Magnitude / steps + 0.2)
		step.CFrame = CFrame.lookAt(at, at + run)
		step.Material = Enum.Material.Limestone
		step.MaterialVariant = "FA_warden_stone"
		step.Color = Color3.fromRGB(196, 190, 176)
		step.Parent = model
	end
	model.Parent = parent
end

local function roots(parent: Instance)
	local folder = Instance.new("Folder")
	folder.Name = "Creep"
	folder.Parent = parent
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	for i, root in Infected.roots() do
		local hit = workspace:Raycast(Vector3.new(root[1], 200, root[2]), Vector3.new(0, -300, 0), params)
		if hit then
			local at = CFrame.new(hit.Position) * CFrame.Angles(0, i * 2.4, 0)
			InfectedBuild.single(folder, if i % 3 == 0 then "TuftA" else "VeinRunC", at, root[3])
		end
	end
end

local function mark(marks: Instance, kind: string, at: Vector3, wide: number, count: number): BasePart
	local part = Instance.new("Part")
	part.Name = kind
	part.Size = Vector3.new(wide, 0.05, wide)
	part.Position = at
	part.Anchored, part.Transparency, part.CastShadow = true, 1, false
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part:SetAttribute("Count", count)
	part.Parent = marks
	return part
end

local function near(at: Vector3): number
	local n = 0
	for _, player in Players:GetPlayers() do
		local root = player.Character and player.Character.PrimaryPart
		if root and (root.Position - at).Magnitude < NEAR then
			n += 1
		end
	end
	return n
end

-- fills the fields through MobService and keeps the packs the size of the party. Kinds without a body wait
local function populate(court: CFrame)
	local marks = workspace:WaitForChild("MobSpots", 60)
	if not marks then
		return
	end
	local all = workspace:GetAttribute("StandIns") == true
	local sized: { [BasePart]: Site.Field } = {}
	for _, field in Site.fields do
		if all or SpawnMarks.drawn(field.kind) then
			local x, z = Infected.world(Site.forest, field.x, field.z)
			local at = Vector3.new(x, Site.floor, z)
			sized[mark(marks, field.kind, at, field.half * 2, field.count[1])] = field
		else
			warn(`InfectedForest: {field.kind} waits for its meshes`)
		end
	end
	if all or SpawnMarks.drawn("vaelith") then
		local boss = Site.vaelith
		mark(marks, "vaelith", court:PointToWorldSpace(Vector3.new(boss.x, 0, boss.z)), boss.half * 2, 1)
	end
	local middle = Vector3.new(Site.forest.x, Site.floor, Site.forest.z)
	while task.wait(5) do
		local players = near(middle)
		for part, field in sized do
			local count = Infected.count(field, players)
			if part:GetAttribute("Count") ~= count then
				part:SetAttribute("Count", count)
			end
		end
	end
end

local function make()
	local forest = frame(Site.forest, Site.floor)
	local court = frame(Site.court, Site.courtFloor)
	level(Site.forest.x, Site.forest.z, Site.radius, Site.floor)
	level(Site.court.x, Site.court.z, Site.courtClear, Site.courtGround)
	sicken()
	local folder = Instance.new("Folder")
	folder.Name = "InfectedForest"
	folder.Parent = workspace
	stair(folder, court)
	roots(folder)
	InfectedBuild.redroot(forest, { floor = false }).folder.Parent = folder
	local built = InfectedBuild.warden(court, {
		floor = true,
		keep = function(x: number, z: number): boolean
			return x * x + z * z <= Site.courtOuter ^ 2
		end,
	})
	built.folder.Parent = folder
	if Features.Combat then
		populate(court)
	end
end

function InfectedForest.build()
	if not Features.NewMobs or Features.Lab or not workspace:FindFirstChild("ElderVibe") then
		return
	end
	task.spawn(make)
end

return InfectedForest
