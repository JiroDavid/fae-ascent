--!strict
-- the pack hollow of the ridge wolves (Data/WolfSite), behind Features.NewMobs. Made when the server starts, from
-- terrain and pieces already in the place. The den kit moves into it (Map/ArenaBuild reads ArenaData.middles) and so
-- does the pack's home life; if it cannot be built, the old den stays where it was
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Shared = ReplicatedStorage.Shared
local Site = require(Shared.Data.WolfSite)
local HomeLife = require(Shared.Data.HomeLife)
local Ground = require(Shared.Rules.WolfGround)
local Terrain_ = require(Shared.Rules.CloisterGround)
local ArenaData = require(script.Parent.ArenaData)

local BONE = Color3.fromRGB(158, 146, 120)
local STONE = Color3.fromRGB(122, 116, 104)
local SCAR = Color3.fromRGB(58, 52, 46)
local BLADE = Color3.fromRGB(126, 120, 112)
local GRIP = Color3.fromRGB(96, 62, 44)
local DARK = Color3.fromRGB(34, 44, 30)

local WolfHome = {}

local function ground(x: number, z: number): number?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace.Terrain }
	local hit = workspace:Raycast(Vector3.new(x, 320, z), Vector3.new(0, -320, 0), params)
	return hit and hit.Position.Y
end

local function material(x: number, y: number, z: number): Enum.Material?
	local d = Ground.outside(x, z)
	if d <= 0 then
		return Enum.Material.Ground
	elseif d > Site.wall.crest then
		return nil
	end
	-- the rock in its beds
	local bed = (y + 2 * math.noise(x / 17, z / 17, 7)) % 13
	return if bed < 4 then Enum.Material.Basalt else Enum.Material.Rock
end

-- the terrain to Rules/WolfGround, 4 stud voxels written by occupancy
local function carve()
	local terrain = workspace.Terrain
	local reach = Site.r + Site.wall.out
	local region = Region3.new(
		Vector3.new(Site.x - reach, Site.floor - 24, Site.den.z - Site.den.r - Site.wall.out),
		Vector3.new(Site.x + reach, Site.floor + 100, Site.z + reach)
	):ExpandToGrid(4)
	local materials, occupancy = terrain:ReadVoxels(region, 4)
	local low = region.CFrame.Position - region.Size / 2
	for i = 1, #materials do
		for k = 1, #materials[i][1] do
			local x, z = low.X + (i - 0.5) * 4, low.Z + (k - 0.5) * 4
			local was = ground(x, z)
			if not was then
				continue
			end
			local top, touched = Ground.height(x, z, was)
			if not touched then
				continue
			end
			for j = 1, #materials[i] do
				local fill = Terrain_.fill(top, low.Y + (j - 1) * 4)
				occupancy[i][j][k] = fill
				if fill == 0 then
					materials[i][j][k] = Enum.Material.Air
				else
					local own = material(x, low.Y + j * 4, z)
					if own then
						materials[i][j][k] = own
					elseif materials[i][j][k] == Enum.Material.Air then
						materials[i][j][k] = Enum.Material.Ground
					end
				end
			end
		end
	end
	terrain:WriteVoxels(region, 4, materials, occupancy)
	for _, b in Site.boulders do
		terrain:FillBall(Vector3.new(b[1], Site.floor + b[3], b[2]), b[4], Enum.Material.Rock)
	end
end

local function part(parent: Instance, name: string, at: CFrame, size: Vector3, colour: Color3, mat: Enum.Material): Part
	local made = Instance.new("Part")
	made.Name, made.Size, made.CFrame = name, size, at
	made.Anchored, made.CanTouch = true, false
	made.Color, made.Material = colour, mat
	made.TopSurface, made.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	made.Parent = parent
	return made
end

-- small things lie in the grass and stop nobody
local function loose(made: Part): Part
	made.CanCollide, made.CanQuery, made.CastShadow = false, false, false
	return made
end

-- a slab in three stages, narrower and more askew toward its head, three claw cuts down both its faces
local function standing(parent: Instance, x: number, z: number, y: number, tall: number, lean: number)
	local at = CFrame.new(x, y - 2, z)
		* CFrame.Angles(0, math.atan2(x - Site.x, z - Site.z), 0)
		* CFrame.Angles(0, 0, math.rad(lean))
	-- middle x, middle y, width, height as shares of the whole, depth, tilt
	for _, s in
		{ { 0, 0.3, 4.8, 0.6, 2.8, 0 }, { 0.4, 0.72, 3.6, 0.28, 2.3, -0.07 }, { 0.9, 0.92, 2, 0.18, 1.8, -0.2 } }
	do
		local stage = at * CFrame.new(s[1], tall * s[2], 0) * CFrame.Angles(0, 0, s[6])
		part(parent, "Standing", stage, Vector3.new(s[3], tall * s[4], s[5]), STONE, Enum.Material.Slate)
	end
	for _, face in { -1.34, 1.34 } do
		for i = -1, 1 do
			local cut = at * CFrame.new(i * 1.1, tall * 0.36 - i * 0.3, face * 1.08) * CFrame.Angles(0, 0, math.rad(24))
			loose(part(parent, "Claw", cut, Vector3.new(0.3, 4.4, 0.12), SCAR, Enum.Material.Slate))
		end
	end
end

local function blade(parent: Instance, at: CFrame)
	local meshes = ReplicatedStorage:FindFirstChild("Meshes")
	local held = meshes and meshes:FindFirstChild("HeldWeapons")
	local mesh = held and held:FindFirstChild("HW_blade_iron")
	if mesh and mesh:IsA("BasePart") then
		local made = mesh:Clone()
		-- point down along its longest side
		local size = made.Size
		local turn = if size.Y >= size.X and size.Y >= size.Z
			then CFrame.identity
			elseif size.Z >= size.X then CFrame.Angles(math.pi / 2, 0, 0)
			else CFrame.Angles(0, 0, math.pi / 2)
		made.CFrame = at * CFrame.new(0, 1.4, 0) * turn
		made.Anchored, made.CanCollide, made.CanQuery, made.CanTouch = true, false, false, false
		made.Parent = parent
		return
	end
	loose(part(parent, "Blade", at * CFrame.new(0, 1.3, 0), Vector3.new(0.45, 3.2, 0.14), BLADE, Enum.Material.Metal))
	loose(part(parent, "Blade", at * CFrame.new(0, 2.95, 0), Vector3.new(1.5, 0.25, 0.35), BLADE, Enum.Material.Metal))
	loose(part(parent, "Grip", at * CFrame.new(0, 3.6, 0), Vector3.new(0.35, 1.2, 0.35), GRIP, Enum.Material.Wood))
end

local function kill(parent: Instance, x: number, z: number, blades: number, seed: number)
	local random = Random.new(seed)
	local y = Ground.height(x, z, Site.floor)
	for i = 1, 11 do
		local at = CFrame.new(
			x + random:NextNumber(-2.6, 2.6),
			y + 0.05 + i % 3 * 0.06,
			z + random:NextNumber(-2.6, 2.6)
		) * CFrame.Angles(0, random:NextNumber(0, 6.3), random:NextNumber(-0.15, 0.15))
		-- gnawed down and trodden into the earth
		local long, thick = random:NextNumber(0.9, 2.6), random:NextNumber(0.14, 0.26)
		local bone = loose(part(parent, "Bone", at, Vector3.new(long, thick, thick), BONE, Enum.Material.Limestone))
		bone.Shape = Enum.PartType.Cylinder
	end
	for i = 1, blades do
		local lean =
			CFrame.Angles(random:NextNumber(-0.35, 0.35), random:NextNumber(0, 6.3), random:NextNumber(-0.35, 0.35))
		blade(parent, CFrame.new(x + (i - 1.5) * 1.8, y - 0.4, z) * lean)
	end
end

-- copies of a conifer that stands nearby, darker. Without one there are none
local function pines(parent: Instance)
	local root = workspace:FindFirstChild("ElderVibe")
	local trees = root and root:FindFirstChild("Trees")
	local patterns: { Model } = {}
	for _, spot in Site.patterns do
		for _, child in if trees then trees:GetChildren() else {} do
			if child:IsA("Model") then
				local at = child:GetPivot().Position
				if (at.X - spot[1]) ^ 2 + (at.Z - spot[2]) ^ 2 < 4 then
					table.insert(patterns, child)
					break
				end
			end
		end
	end
	if #patterns == 0 then
		warn("WolfHome: no conifer to copy, the hollow stands without pines")
		return
	end
	for i, row in Site.pines do
		local x, z = Site.at(row[1], Site.r + row[2])
		local pattern = patterns[(i - 1) % #patterns + 1]
		local pivot = pattern:GetPivot()
		local old = pivot.Position
		local foot = ground(old.X, old.Z)
		local y = ground(x, z)
		if not foot or not y or Site.roadDistance(x, z) < 7 then
			continue
		end
		local copy = pattern:Clone()
		copy:ScaleTo(copy:GetScale() * row[3])
		copy:PivotTo(
			CFrame.new(x, y + (old.Y - foot) * row[3] - 0.8, z) * CFrame.Angles(0, i * 2.4, 0) * pivot.Rotation
		)
		for _, d in copy:GetDescendants() do
			if d:IsA("BasePart") then
				d.Color = d.Color:Lerp(DARK, 0.4)
				-- their shade would lie over the whole floor and hide the fight
				d.CastShadow = false
			end
		end
		copy.Parent = parent
	end
end

-- the old trees and grass in the hollow wait in ServerStorage
local function clear()
	local root = workspace:FindFirstChild("ElderVibe")
	if not root then
		return
	end
	local store = Instance.new("Folder")
	store.Name = "WolfHidden"
	store.Parent = ServerStorage
	for _, name in { "Trees", "Flora" } do
		local folder = root:FindFirstChild(name)
		for _, child in if folder then folder:GetChildren() else {} do
			if child:IsA("PVInstance") then
				local at = child:GetPivot().Position
				if Ground.outside(at.X, at.Z) < Site.wall.crest then
					child.Parent = store
				end
			end
		end
	end
end

function WolfHome.build(): boolean
	if workspace:FindFirstChild("WolfHome") or not workspace:FindFirstChild("ElderVibe") then
		return false
	end
	local folder = Instance.new("Folder")
	folder.Name = "WolfHome"
	carve()
	for _, s in Site.stones do
		standing(folder, s[1], s[2], ground(s[1], s[2]) or Site.floor, s[3], s[4])
	end
	for i, k in Site.kills do
		kill(folder, k[1], k[2], k[3], i)
	end
	clear()
	pines(folder)
	folder.Parent = workspace
	ArenaData.middles.wolf = Site.middle
	HomeLife.homes.wolf = Site.home
	HomeLife.homes.ridge_wolf = Site.home
	return true
end

return WolfHome
