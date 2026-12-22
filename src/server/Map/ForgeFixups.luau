--!strict
-- Hand placements made in the saved place after the Forge build, replayed at the end of ForgeVibeBuild.build() so a
-- rebuild keeps them. Each entry finds the model with that name whose pivot lies within `reach` of `from` (or that
-- already stands at `to`) and moves it to `to`. Chimneys and towers also get their stored pivot attribute updated, so a
-- rerun of ForgeChimney.build() or ForgeTower.build() rebuilds their meshes where they now stand.
-- Run from Studio: require(game.ServerScriptService.Server.Map.ForgeFixups).run()
local ServerStorage = game:GetService("ServerStorage")

local ForgeFixups = {}

type Move = { name: string, from: Vector3, to: CFrame, reach: number?, scale: number?, why: string }

local SW = CFrame.fromMatrix(Vector3.zero, Vector3.new(-0.866185546, 0, -0.499722511), Vector3.yAxis)

ForgeFixups.MOVES = {
	{
		name = "FChimney",
		from = Vector3.new(2333.014, 257.5, -4975.024),
		to = CFrame.new(2399, 264.500031, -4939.2998) * SW,
		why = "caldera chimney, placed by hand 2026-12-21",
	},
	{
		name = "FChimney",
		from = Vector3.new(2531.904, 257.5, -5079.633),
		to = CFrame.new(2536.97949, 260.300049, -5060.2876) * SW,
		why = "caldera chimney, placed by hand 2026-12-21",
	},
	{
		name = "FTower",
		from = Vector3.new(1687.173, 11.541, -3297.256),
		to = CFrame.new(1688.06616, 11.5, -3296.80029, 0.499722451, 0, 0.866185606, 0, 1, 0, -0.866185606, 0, 0.499722451),
		why = "lower town tower off the FHouseD wall",
	},
	{
		name = "FBrazier",
		from = Vector3.new(1696.694, 11.480, -3287.145),
		to = CFrame.new(1697.99329, 11.4797096, -3286.39551, -0.499736577, 0, -0.86617744, 0, 1, 0, 0.86617744, 0, -0.499736577),
		why = "follows the tower",
	},
	{
		name = "FSLamp",
		from = Vector3.new(1693.35, 11.088, -3282.154),
		to = CFrame.new(1694.65186, 11.088295, -3281.40405, 0.499690741, 0, 0.866203904, 0, 1, 0, -0.866203904, 0, 0.499690741),
		why = "follows the tower",
	},
	{
		name = "FlowersP",
		from = Vector3.new(2160.738, 52.578, -3415.814),
		to = CFrame.new(2188.928, 64.131, -3426.074, 0.668659627, 0, -0.743568599, 0, 1, 0, 0.743568599, 0, 0.668659627),
		why = "flower bed hung half over the FForgeHall roof edge; nearest flat basalt bed clear of doors and routes",
	},
	{
		name = "FlowersP",
		from = Vector3.new(1840.679, 62.694, -4002.284),
		to = CFrame.new(1840.679, 62.363, -4020.284, -0.999185085, 0, 0.0403634608, 0, 1, 0, -0.0403634608, 0, -0.999185085),
		why = "flower bed hung half over a step edge by FHouseC; nearest flat basalt bed clear of doors and routes",
	},
	{
		name = "FSEmberTreeB",
		from = Vector3.new(2163.430, 68.497, -3218.426),
		to = CFrame.new(2165.167, 87.199, -3228.274, -0.0369249508, 0, 0.999318063, 0, 1, 0, -0.999318063, 0, -0.0369249508),
		why = "ember tree stood on the cliff face (ground 36 to 78 under its crown), trunk 8 studs clear of the rock; now on the cliff-top edge, trunk 1.4 into the ground",
	},
	{
		name = "FTrough",
		from = Vector3.new(2176.967, 64.504, -3467.250),
		to = CFrame.new(2182.118, 64.001, -3456.411, 0.429229, 0, -0.903196, 0, 1, 0, 0.903196, 0, 0.429229),
		why = "stood 8 studs out in front of the FHouseB 2186,65,-3472 door; slid along the facade out of the doorway lane onto flat ground",
	},
	{
		name = "FTrough",
		from = Vector3.new(1379.848, 40.638, -3864.976),
		to = CFrame.new(1393.699, 40.003, -3867.013, 0.989362, 0, 0.145477, 0, 1, 0, -0.145477, 0, 0.989362),
		why = "stood 8 studs out in front of the FHouseB 1378,41,-3875 door; slid along the facade out of the doorway lane onto flat ground",
	},
	{
		name = "Barrel",
		from = Vector3.new(1719.360, 51.763, -3796.010),
		to = CFrame.new(1723.793, 51.629, -3793.697, 0.886544, 0, -0.462644, 0, 1, 0, 0.462644, 0, 0.886544),
		why = "stood 8 studs out in front of the FHouseD 1711,51,-3789 door; slid along the facade out of the doorway lane onto flat ground",
	},
	{
		name = "FTrough",
		from = Vector3.new(1932.543, 52.847, -3738.667),
		to = CFrame.new(1944.512, 52.003, -3731.403, 0.854884, 0, -0.518820, 0, 1, 0, 0.518820, 0, 0.854884),
		why = "stood 8 studs out in front of the FHouseB 1937,53,-3747 door; slid along the facade out of the doorway lane onto flat ground",
	},
	{
		name = "FTrough",
		from = Vector3.new(1654.569, 53.387, -3963.229),
		to = CFrame.new(1645.958, 52.003, -3949.744, -0.538197, 0, -0.842819, 0, 1, 0, 0.842819, 0, -0.538197),
		why = "stood 8 studs out in front of the FHouseB 1663,53,-3958 door; slid along the facade out of the doorway lane onto flat ground",
	},
	{
		name = "FBench",
		from = Vector3.new(2006.325, 18.779, -3299.619),
		to = CFrame.new(2006.325, 19.215, -3317.619, 0.586850, 0, 0.809696, 0, 1, 0, -0.809696, 0, 0.586850),
		why = "collider sat 6 studs out in the FHouseD 2015,19,-3305 doorway; moved 18 studs to flat ground more than 13 studs from any door",
	},
	{
		name = "FBench",
		from = Vector3.new(2177.723, 64.504, -3475.052),
		to = CFrame.new(2183.723, 64.910, -3485.445, 0.429229, 0, -0.903196, 0, 1, 0, 0.903196, 0, 0.429229),
		why = "collider sat 4 studs out in the FHouseB 2186,65,-3472 doorway; moved 12 studs to flat ground more than 13 studs from any door",
	},
	{
		name = "FLavaFall",
		from = Vector3.new(2328.350, 162.660, -4146.484),
		to = CFrame.new(2279.332520, 167.362213, -4166.919434, -0.173964, 0.336805, 0.925364, 0, 0.939693, -0.342020, -0.984752, -0.059499, -0.163472),
		scale = 0.7,
		why = "91% of the sheet sat inside the flank; lip moved onto a 52-stud drop beside the grand stair, tilted 20 deg to the slope",
	},
	{
		name = "FLavaFall",
		from = Vector3.new(2125.796, 144.102, -4205.618),
		to = CFrame.new(2171.714844, 180.456421, -4220.152344, -0.642542, -0.262073, -0.720040, 0, 0.939693, -0.342020, 0.766250, -0.219762, -0.603792),
		scale = 0.6,
		why = "94% of the sheet sat inside the flank; lip moved onto a 28-stud drop seen from the grand stair, tilted 20 deg to the slope",
	},
	{
		name = "FLavaFall",
		from = Vector3.new(2184.096, 167.616, -4356.701),
		to = CFrame.new(2165.668701, 215.988144, -4334.157227, -0.642542, -0.262073, -0.720040, 0, 0.939693, -0.342020, 0.766250, -0.219762, -0.603792),
		scale = 0.6,
		why = "94% of the sheet sat inside the flank; lip moved onto a 33-stud basalt drop, tilted 20 deg to the slope",
	},
} :: { Move }

-- kit lamps whose pools ran together at night (checked with Play screenshots at ClockOverride 22); the client still
-- caps the range by 0.75 and the lamp brightness by 0.82
ForgeFixups.LIGHTS = {
	FAqueduct = { range = 22.5, brightness = 1.83, why = "ten lava lamps along the aqueduct washed it and the ground red" },
	FRuneStone = { range = 20, brightness = 1.59, why = "the rune circle's four lamps pooled purple over the paving" },
	FLavaFall = {
		range = 20,
		brightness = 1.6,
		why = "the four lava falls lit the whole slope around them red at night; the glowing sheet carries itself",
	},
} :: { [string]: { range: number, brightness: number, why: string } }

local PIVOT_ATTR = { FChimney = "ChimneyPivot", FTower = "TowerPivot" }

-- green lawn left by an earlier terrain pass along the caldera lava channels, and a teal band on the crater wall, read
-- off the ember palette; grass voxels in the caldera and its walls are repainted basalt (only voxels on a grass-based slot change, shape is untouched)
ForgeFixups.CALDERA = { lo = Vector3.new(2248, 228, -5152), hi = Vector3.new(2852, 600, -4448) }
local BASALT_SLOT = 13
local GRASS_BASES = { [Enum.Material.Grass] = true, [Enum.Material.LeafyGrass] = true }

function ForgeFixups.calderaGround(): number
	local terrain = workspace.Terrain
	local grassy: { [number]: boolean } = {}
	for i = 2, 63 do
		local base = terrain:GetMaterialSlot(i)
		if base and GRASS_BASES[base] then
			grassy[i] = true
		end
	end
	local region = Region3.new(ForgeFixups.CALDERA.lo, ForgeFixups.CALDERA.hi):ExpandToGrid(4)
	local ch = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex" })
	local idx = ch.SolidMaterialIndex
	local changed = 0
	for x = 1, #idx do
		for y = 1, #idx[x] do
			for z = 1, #idx[x][y] do
				if grassy[idx[x][y][z]] then
					idx[x][y][z] = BASALT_SLOT
					changed += 1
				end
			end
		end
	end
	if changed > 0 then
		terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = idx })
	end
	return changed
end

-- IslandsDocks puts a bare 1.8 x 2.4 Neon box on a plain post for each harbour lantern; at night they read as flat
-- neon squares. On the Forge landing each one becomes the town's FSLamp (modelled iron lantern with a small glow core),
-- stood on the deck 2.2 or more studs further in so its base stays on the planks. Lights only where the old box had one.
local DOCK_BOX = Vector3.new(1.8, 2.4, 1.8)

function ForgeFixups.dockLamps(): number
	local dock = workspace:FindFirstChild("ForgeDock")
	local town = workspace:FindFirstChild("ForgeVibe")
	local lamps = town and town:FindFirstChild("Lamps")
	local template = lamps and lamps:FindFirstChild("FSLamp")
	if not (dock and template and template:IsA("Model")) then
		return 0
	end
	local boxes, posts, planks, deck = {}, {}, {}, {}
	for _, p in dock:GetChildren() do
		if p:IsA("BasePart") then
			if p.Material == Enum.Material.Neon and (p.Size - DOCK_BOX).Magnitude < 0.01 then
				table.insert(boxes, p)
			elseif math.abs(p.Size.Y - 10) < 0.01 and p.Size.X < 1.5 then
				table.insert(posts, p)
			elseif math.abs(p.Size.Y - 1) < 0.01 then
				table.insert(deck, p)
				if p.Size.X < 20 then
					table.insert(planks, p)
				end
			end
		end
	end
	if #boxes == 0 or #planks == 0 then
		return 0
	end
	local sum = Vector3.zero
	for _, p in planks do
		sum += p.Position
	end
	local rot = boxes[1].CFrame.Rotation
	local frame = CFrame.new(sum / #planks) * rot
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = deck
	local backup = ServerStorage:FindFirstChild("HomelandOld")
	assert(backup, "ServerStorage.HomelandOld missing")
	local keep = backup:FindFirstChild("ForgeDockLampsV1")
	if not keep then
		keep = Instance.new("Folder")
		keep.Name = "ForgeDockLampsV1"
		keep.Parent = backup
	end
	-- the lamp's base is 2.08 square; every corner must land on a plank, not over the water
	local function stand(x: number, z: number): RaycastResult?
		local centre: RaycastResult? = nil
		for _, o in { Vector2.zero, Vector2.new(1, 1), Vector2.new(-1, 1), Vector2.new(1, -1), Vector2.new(-1, -1) } do
			local p = frame * Vector3.new(x + o.X * 1.04, 0, z + o.Y * 1.04)
			local hit = workspace:Raycast(p + Vector3.new(0, 6, 0), Vector3.new(0, -12, 0), params)
			if not hit then
				return nil
			end
			centre = centre or hit
		end
		return centre
	end
	local made = 0
	for _, box in boxes do
		local at = frame:PointToObjectSpace(box.Position)
		local side = math.abs(math.abs(at.X) - 10) < 0.5
		local hit: RaycastResult? = nil
		for step = 0, 8 do
			local x = if side then math.sign(at.X) * (7.8 - step * 0.2) else at.X
			hit = stand(x, at.Z)
			if hit or not side then
				break
			end
		end
		if not hit then
			continue
		end
		local lamp = (template :: Model):Clone()
		lamp:SetAttribute("DockLamp", true)
		lamp:PivotTo(CFrame.new(hit.Position) * rot)
		if not box:FindFirstChildOfClass("PointLight") then
			for _, l in lamp:GetDescendants() do
				if l:IsA("Light") then
					l:Destroy()
				end
			end
		end
		for _, l in lamp:GetDescendants() do
			if l:IsA("Light") then
				l:SetAttribute("LampScaled", nil)
			end
		end
		lamp.Parent = dock
		for _, post in posts do
			if (post.Position - (box.Position - Vector3.new(0, 6, 0))).Magnitude < 0.2 then
				post.Parent = keep
			end
		end
		box.Parent = keep
		made += 1
	end
	return made
end

-- The crater's inner wall was 83 percent one basalt slot and read plain grey. Its exposed rock (basalt 13, rock 8 and
-- slate 3 voxels with open air beside them) is re-coloured by position, never reshaped: strata about 12 studs thick
-- that wander with the slope (dark basalt, warm ash basalt 47, cool rock 46), a few weathered patches (rock 8), ash
-- (47) on ledges, and thin ember cracks (cracked lava 15) on the steep lower wall. Slate and rock 24 read violet in
-- sunlight, so neither is used. Only voxels above the caldera floor change. A rerun changes nothing.
ForgeFixups.CRATER_ROCK = { floor = 266, veinTop = 320, veinWidth = 0.018 }
local WALL_SLOTS = { [13] = true, [8] = true, [3] = true }
local STRATA = { 13, 13, 47, 13, 46 }

local function rockSlot(x: number, y: number, z: number, ledge: boolean): number
	local cfg = ForgeFixups.CRATER_ROCK
	if ledge then
		return if math.noise(x / 30, z / 30, 1.7) > -0.25 then 47 else 13
	end
	if y < cfg.veinTop and math.abs(math.noise(x / 22, y / 22, z / 22)) < cfg.veinWidth then
		return 15
	end
	local patch = math.noise(x / 45, y / 45, z / 45)
	if patch > 0.5 then
		return 8
	end
	local phase = (y + math.noise(x / 120, z / 120, 3.1) * 14) / 12
	return STRATA[math.floor(phase) % #STRATA + 1]
end

function ForgeFixups.craterRock(): number
	local terrain = workspace.Terrain
	local box = ForgeFixups.CALDERA
	local lo = Vector3.new(box.lo.X, math.max(box.lo.Y, ForgeFixups.CRATER_ROCK.floor), box.lo.Z)
	local full = Region3.new(lo, box.hi):ExpandToGrid(4)
	local corner = full.CFrame.Position - full.Size / 2
	local top = corner + full.Size
	local changed = 0
	local x0 = corner.X
	while x0 < top.X do
		local x1 = math.min(x0 + 64, top.X)
		-- one voxel of halo on every side so the open-air test sees the neighbours
		local region =
			Region3.new(Vector3.new(x0 - 4, corner.Y - 4, corner.Z - 4), Vector3.new(x1 + 4, top.Y + 4, top.Z + 4))
		local ch = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" })
		local idx, occ = ch.SolidMaterialIndex, ch.SolidOccupancy
		local nx, ny, nz = #idx, #idx[1], #idx[1][1]
		local here = 0
		for i = 2, nx - 1 do
			for j = 2, ny - 1 do
				for k = 2, nz - 1 do
					local v = idx[i][j][k]
					if not WALL_SLOTS[v] or occ[i][j][k] < 0.5 then
						continue
					end
					local up = occ[i][j + 1][k] < 0.5
					local side = occ[i + 1][j][k] < 0.5
						or occ[i - 1][j][k] < 0.5
						or occ[i][j][k + 1] < 0.5
						or occ[i][j][k - 1] < 0.5
					if not (up or side) then
						continue
					end
					local wx = x0 - 4 + (i - 0.5) * 4
					local wy = corner.Y - 4 + (j - 0.5) * 4
					local wz = corner.Z - 4 + (k - 0.5) * 4
					local want = rockSlot(wx, wy, wz, up and not side)
					if want ~= v then
						idx[i][j][k] = want
						here += 1
					end
				end
			end
		end
		if here > 0 then
			terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = idx })
			changed += here
		end
		x0 = x1
		task.wait()
	end
	return changed
end

-- four small lawns of default Grass were left on the town slopes outside the caldera (found by a sky raycast every
-- 8 studs over the Forge, 71 hits); their grass voxels become the Forge ash slot like the ground around them
ForgeFixups.TOWN_GRASS = {
	{ lo = Vector3.new(1968, 60, -4044), hi = Vector3.new(2008, 100, -4004) },
	{ lo = Vector3.new(2032, 103, -4156), hi = Vector3.new(2072, 143, -4100) },
	{ lo = Vector3.new(2240, 102, -4028), hi = Vector3.new(2288, 142, -3980) },
	{ lo = Vector3.new(2296, 39, -3500), hi = Vector3.new(2336, 77, -3460) },
}
local ASH_SLOT = 47

function ForgeFixups.townGrass(): number
	local terrain = workspace.Terrain
	local grassy: { [number]: boolean } = {}
	for i = 2, 63 do
		local base = terrain:GetMaterialSlot(i)
		if base and GRASS_BASES[base] then
			grassy[i] = true
		end
	end
	local changed = 0
	for _, box in ForgeFixups.TOWN_GRASS do
		local region = Region3.new(box.lo, box.hi):ExpandToGrid(4)
		local idx = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex" }).SolidMaterialIndex
		local here = 0
		for x = 1, #idx do
			for y = 1, #idx[x] do
				for z = 1, #idx[x][y] do
					if grassy[idx[x][y][z]] then
						idx[x][y][z] = ASH_SLOT
						here += 1
					end
				end
			end
		end
		if here > 0 then
			terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = idx })
			changed += here
		end
	end
	return changed
end

-- a voxel shows on the surface if it holds any rock and it or a face neighbour is not full: thin skin voxels below
-- half occupancy still colour the surface, so they must change with the rest
local function surface(occ: { { { number } } }, i: number, j: number, k: number): boolean
	local o = occ[i][j][k]
	if o <= 0 then
		return false
	end
	return o < 1
		or occ[i][j + 1][k] < 1
		or occ[i][j - 1][k] < 1
		or occ[i + 1][j][k] < 1
		or occ[i - 1][j][k] < 1
		or occ[i][j][k + 1] < 1
		or occ[i][j][k - 1] < 1
end

-- An earlier terrain pass left default Cobblestone (slot 17, a salmon red in sun) over the upland mesas and slopes
-- around the town, far from any street: wide flat paving with nothing on it. The streets themselves use slots 44, 45
-- and 47. Exposed slot 17 voxels more than `clear` studs from every door, stair, stall, bridge, landmark, training
-- piece and townsfolk route become the town's ash slot. Shape untouched; the Forge dock and its approach are left alone.
ForgeFixups.MESA = {
	lo = Vector3.new(960, -20, -5820),
	hi = Vector3.new(3760, 600, -2980),
	clear = 25,
	dockClear = 60,
	from = 17,
	folders = {
		"Houses",
		"Stair",
		"Stairs",
		"Stalls",
		"Training",
		"TrainerPosts",
		"Landmarks",
		"Bridges",
		"RoofBridges",
		"Piers",
		"Lamps",
		"Lanterns",
		"Props",
		"Walls",
		"Canals",
	},
}

-- Default Slate (slot 3) reads violet in sunlight and lay in big patches over the volcano flanks and the caldera rock;
-- default Grass (slot 2) survived in a few outer pockets. Exposed voxels of either, anywhere in the Forge box, become
-- dark basalt (13) and the ash (47). The FA rock slots (24, 46) read violet in sun too, so they are not used here.
-- Shape untouched; a rerun changes nothing.
ForgeFixups.FLANK_SWAP = { [3] = 13, [2] = 47 }

function ForgeFixups.flankColours(dry: boolean?): (number, { [number]: { Vector3 } })
	local cfg = ForgeFixups.MESA
	local terrain = workspace.Terrain
	local full = Region3.new(cfg.lo, cfg.hi):ExpandToGrid(4)
	local corner = full.CFrame.Position - full.Size / 2
	local top = corner + full.Size
	local changed: { [number]: { Vector3 } } = {}
	local total = 0
	local x0 = corner.X
	while x0 < top.X do
		local x1 = math.min(x0 + 64, top.X)
		local region =
			Region3.new(Vector3.new(x0 - 4, corner.Y - 4, corner.Z - 4), Vector3.new(x1 + 4, top.Y + 4, top.Z + 4))
		local ch = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" })
		local idx, occ = ch.SolidMaterialIndex, ch.SolidOccupancy
		local nx, ny, nz = #idx, #idx[1], #idx[1][1]
		local here = 0
		for i = 2, nx - 1 do
			for j = 2, ny - 1 do
				for k = 2, nz - 1 do
					local v = idx[i][j][k]
					local want = ForgeFixups.FLANK_SWAP[v]
					if not want or not surface(occ, i, j, k) then
						continue
					end
					idx[i][j][k] = want
					local list = changed[v]
					if not list then
						list = {}
						changed[v] = list
					end
					table.insert(
						list,
						Vector3.new(x0 - 4 + (i - 0.5) * 4, corner.Y - 4 + (j - 0.5) * 4, corner.Z - 4 + (k - 0.5) * 4)
					)
					here += 1
				end
			end
		end
		if here > 0 and not dry then
			terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = idx })
		end
		total += here
		x0 = x1
		task.wait()
	end
	return total, changed
end

function ForgeFixups.mesaGround(root: Instance, dry: boolean?): (number, { Vector3 })
	local cfg = ForgeFixups.MESA
	local cell = 16
	local grid: { [string]: { Vector3 } } = {}
	local function add(p: Vector3)
		local k = math.floor(p.X / cell) .. "," .. math.floor(p.Z / cell)
		local list = grid[k]
		if not list then
			list = {}
			grid[k] = list
		end
		table.insert(list, p)
	end
	for _, top in { root, workspace:FindFirstChild("ForgeCity") } do
		if not top then
			continue
		end
		for _, d in (top :: Instance):GetDescendants() do
			local at = d:GetAttribute("Door")
			if typeof(at) == "Vector3" then
				add(at)
			end
		end
	end
	for _, fname in cfg.folders do
		local f = root:FindFirstChild(fname)
		if f then
			for _, p in f:GetDescendants() do
				if p:IsA("BasePart") then
					add(p.Position)
				end
			end
		end
	end
	local city = workspace:FindFirstChild("ForgeCity")
	if city then
		for _, p in city:GetDescendants() do
			if p:IsA("BasePart") then
				add(p.Position)
			end
		end
	end
	local ReplicatedStorage = game:GetService("ReplicatedStorage")
	local shared = ReplicatedStorage:FindFirstChild("Shared")
	local data = shared and shared:FindFirstChild("Data")
	local folk = data and data:FindFirstChild("NpcTownsfolk")
	if folk and folk:IsA("ModuleScript") then
		for _, t in require(folk) :: any do
			if t.home == "forge" and t.route then
				for i = 1, #t.route - 1 do
					local a = Vector3.new(t.route[i][1], t.route[i][2], t.route[i][3])
					local b = Vector3.new(t.route[i + 1][1], t.route[i + 1][2], t.route[i + 1][3])
					local n = math.max(1, math.ceil((b - a).Magnitude / 8))
					for s = 0, n do
						add(a:Lerp(b, s / n))
					end
				end
			end
		end
	end
	local dockLo, dockHi = Vector3.new(math.huge, 0, math.huge), Vector3.new(-math.huge, 0, -math.huge)
	local dock = workspace:FindFirstChild("ForgeDock")
	if dock and dock:IsA("Model") then
		local cf, size = dock:GetBoundingBox()
		dockLo = cf.Position - size / 2 - Vector3.one * cfg.dockClear
		dockHi = cf.Position + size / 2 + Vector3.one * cfg.dockClear
	end
	local reach = math.ceil(cfg.clear / cell)
	local function nearAnything(p: Vector3): boolean
		if p.X > dockLo.X and p.X < dockHi.X and p.Z > dockLo.Z and p.Z < dockHi.Z then
			return true
		end
		local cx, cz = math.floor(p.X / cell), math.floor(p.Z / cell)
		for i = cx - reach, cx + reach do
			for j = cz - reach, cz + reach do
				local list = grid[i .. "," .. j]
				if list then
					for _, q in list do
						if (q - p).Magnitude < cfg.clear then
							return true
						end
					end
				end
			end
		end
		return false
	end
	local terrain = workspace.Terrain
	local full = Region3.new(cfg.lo, cfg.hi):ExpandToGrid(4)
	local corner = full.CFrame.Position - full.Size / 2
	local top = corner + full.Size
	local changed: { Vector3 } = {}
	local x0 = corner.X
	while x0 < top.X do
		local x1 = math.min(x0 + 64, top.X)
		local region =
			Region3.new(Vector3.new(x0 - 4, corner.Y - 4, corner.Z - 4), Vector3.new(x1 + 4, top.Y + 4, top.Z + 4))
		local ch = terrain:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" })
		local idx, occ = ch.SolidMaterialIndex, ch.SolidOccupancy
		local nx, ny, nz = #idx, #idx[1], #idx[1][1]
		local here = 0
		for i = 2, nx - 1 do
			for j = 2, ny - 1 do
				for k = 2, nz - 1 do
					if idx[i][j][k] ~= cfg.from or not surface(occ, i, j, k) then
						continue
					end
					local p = Vector3.new(x0 - 4 + (i - 0.5) * 4, corner.Y - 4 + (j - 0.5) * 4, corner.Z - 4 + (k - 0.5) * 4)
					if nearAnything(p) then
						continue
					end
					idx[i][j][k] = ASH_SLOT
					table.insert(changed, p)
					here += 1
				end
			end
		end
		if here > 0 and not dry then
			terrain:WriteVoxelChannels(region, 4, { SolidMaterialIndex = idx })
		end
		x0 = x1
		task.wait()
	end
	return #changed, changed
end

-- training-yard walls set on a terrain step hung their outer face up to 5.6 studs over the lower ground. Each gets a
-- footing course of its own wall stone, inside its own footprint, carried 1 stud into the lowest ground under it and
-- 0.8 up into the wall, with a matching collider. Walls already footed (a Footing child) are skipped.
ForgeFixups.FOOTING = { folders = { "Training" }, gap = 1.2 }

function ForgeFixups.wallFootings(root: Instance): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local made = 0
	for _, fname in ForgeFixups.FOOTING.folders do
		local folder = root:FindFirstChild(fname)
		if not folder then
			continue
		end
		for _, m in folder:GetChildren() do
			local body = m:FindFirstChild("StoneDark")
			if m.Name ~= "FWall" or m:FindFirstChild("Footing") or not (body and body:IsA("MeshPart")) then
				continue
			end
			local cf, size = body.CFrame, body.Size
			if math.abs(cf.UpVector.Y) < 0.99 then
				continue
			end
			params.FilterDescendantsInstances = { m }
			local bottom = cf.Y - size.Y / 2
			local worst, low = 0, math.huge
			for t = -0.5, 0.501, 0.1 do
				for _, zz in { -0.5, 0, 0.5 } do
					local w = cf * Vector3.new(t * size.X, 0, zz * size.Z)
					local hit = workspace:Raycast(Vector3.new(w.X, cf.Y + size.Y / 2 + 0.5, w.Z), Vector3.new(0, -60, 0), params)
					if hit then
						worst = math.max(worst, bottom - hit.Position.Y)
						low = math.min(low, hit.Position.Y)
					end
				end
			end
			if worst <= ForgeFixups.FOOTING.gap then
				continue
			end
			local foot = low - 1
			local h = bottom + 0.8 - foot
			local at = cf.Rotation + Vector3.new(cf.X, foot + h / 2, cf.Z)
			local course = body:Clone()
			course.Name = "Footing"
			course.Size = Vector3.new(size.X, h, size.Z)
			course.CFrame = at
			course.CanCollide = false
			course.Parent = m
			local old = m:FindFirstChild("Collider")
			if not (old and old:IsA("BasePart")) then
				course:Destroy()
				continue
			end
			local col = old:Clone()
			col.Size = Vector3.new(size.X - 0.2, h - 0.8, size.Z - 0.5)
			col.CFrame = cf.Rotation + Vector3.new(cf.X, foot + (h - 0.8) / 2, cf.Z)
			col.Parent = m
			made += 1
		end
	end
	return made
end

-- Greenery, trees and lamps whose lowest visible piece hangs more than 0.8 studs over the ground under its own
-- footprint (every probe within 60 percent of its half width) sink by that gap plus 0.3. On a cliff the uphill side
-- then meets the rock, so the plant reads as growing out of the slope. A rerun finds nothing to sink.
ForgeFixups.SETTLE = { folders = { "Greenery", "Trees", "Lamps" }, gap = 0.8, sink = 0.3 }

function ForgeFixups.settle(root: Instance): number
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local moved = 0
	for _, fname in ForgeFixups.SETTLE.folders do
		local folder = root:FindFirstChild(fname)
		if not folder then
			continue
		end
		for _, m in folder:GetChildren() do
			if not m:IsA("Model") then
				continue
			end
			local low, lp = math.huge, nil :: BasePart?
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") and p.Transparency < 0.9 then
					local b = p.Position.Y - p.Size.Y / 2
					if b < low then
						low, lp = b, p
					end
				end
			end
			if not lp then
				continue
			end
			params.FilterDescendantsInstances = { m }
			local gap, any = math.huge, false
			local hx, hz = math.min(lp.Size.X, 4) * 0.3, math.min(lp.Size.Z, 4) * 0.3
			for _, o in { Vector3.zero, Vector3.new(hx, 0, hz), Vector3.new(-hx, 0, hz), Vector3.new(hx, 0, -hz), Vector3.new(-hx, 0, -hz) } do
				local w = lp.CFrame * o
				-- cast from above the piece, so a probe never starts inside the rock and finds a ledge further down
				local hit = workspace:Raycast(Vector3.new(w.X, low + lp.Size.Y + 0.5, w.Z), Vector3.new(0, -60, 0), params)
				if hit then
					any = true
					gap = math.min(gap, low - hit.Position.Y)
				end
			end
			if any and gap > ForgeFixups.SETTLE.gap then
				m:PivotTo(m:GetPivot() - Vector3.new(0, gap + ForgeFixups.SETTLE.sink, 0))
				moved += 1
			end
		end
	end
	return moved
end

-- The forgehouse, beasthall, longhall, bastion and foundry archetypes draw no seeded tones (tenements do), so a street
-- of them read as one stone. Each such house now takes a wall tone and a trim metal from the town's own ember tones,
-- seeded by its position, and no house shares both with a neighbour of the same archetype within 70 studs.
-- Colour only: shapes, doors and colliders are untouched, and a rerun gives the same colours.
local FACADE_KINDS = { forgehouse = true, beasthall = true, longhall = true, bastion = true, foundry = true }
local FACADE_TONES = {
	Color3.fromRGB(84, 80, 78),
	Color3.fromRGB(104, 94, 86),
	Color3.fromRGB(130, 120, 108),
	Color3.fromRGB(96, 84, 78),
	Color3.fromRGB(108, 84, 72),
	Color3.fromRGB(72, 66, 66),
}
local FACADE_TRIMS = { Color3.fromRGB(104, 76, 46), Color3.fromRGB(102, 58, 38), Color3.fromRGB(38, 36, 38) }
local TRIM_NAMES = {
	Band = true,
	HipRib = true,
	Ridge = true,
	Zigzag = true,
	GableTrim = true,
	EaveTrim = true,
	RoofStrap = true,
	TowerBand = true,
}

function ForgeFixups.facades(root: Instance): number
	local houses = root:FindFirstChild("Houses")
	if not houses then
		return 0
	end
	local list = {}
	for _, h in houses:GetChildren() do
		local kind = h:GetAttribute("Dwarf")
		local dcf = h:GetAttribute("DwarfCF")
		if typeof(kind) == "string" and FACADE_KINDS[kind] and typeof(dcf) == "CFrame" and h:FindFirstChild("Dwarf") then
			table.insert(list, { h = h, kind = kind, p = dcf.Position })
		end
	end
	table.sort(list, function(a, b)
		return if a.p.X == b.p.X then a.p.Z < b.p.Z else a.p.X < b.p.X
	end)
	local picked: { { kind: string, p: Vector3, tone: number, trim: number } } = {}
	local changed = 0
	for _, e in list do
		local seed = math.floor(math.abs(e.p.X * 7.31 + e.p.Z * 3.17 + e.p.Y * 1.3)) % 100000 + 1
		local rng = Random.new(seed * 13 + 5)
		local tone, trim = rng:NextInteger(1, #FACADE_TONES), rng:NextInteger(1, #FACADE_TRIMS)
		for _ = 1, #FACADE_TONES do
			local clash = false
			for _, q in picked do
				if q.kind == e.kind and q.tone == tone and (q.p - e.p).Magnitude < 70 then
					clash = true
					break
				end
			end
			if not clash then
				break
			end
			tone = tone % #FACADE_TONES + 1
		end
		table.insert(picked, { kind = e.kind, p = e.p, tone = tone, trim = trim })
		local wall = FACADE_TONES[tone]
		local tier = FACADE_TONES[tone % #FACADE_TONES + 1]
		for _, part in e.h.Dwarf:GetDescendants() do
			if not part:IsA("BasePart") then
				continue
			end
			local want: Color3? = nil
			if part.Name == "Wall" then
				want = wall
			elseif part.Name == "Tier" then
				want = tier
			elseif TRIM_NAMES[part.Name] and part.Material == Enum.Material.Metal then
				want = FACADE_TRIMS[trim]
			end
			if want and part.Color ~= want then
				part.Color = want
				changed += 1
			end
		end
		e.h.Dwarf:SetAttribute("FacadeTone", tone)
	end
	return changed
end

-- Tenements draw their own seeded tone from the same six stones, and 23 pairs within 70 studs still shared a wall
-- tone. In the same position order, a tenement whose wall tone is already taken by an earlier tenement within 70 studs
-- moves to the next free tone (never its own second tier tone), and every part in its wall tone follows. Colour only;
-- a rerun changes nothing.
local function toneIndex(c: Color3): number
	for i, t in FACADE_TONES do
		if math.abs(c.R - t.R) + math.abs(c.G - t.G) + math.abs(c.B - t.B) < 0.004 then
			return i
		end
	end
	return 0
end

function ForgeFixups.tenements(root: Instance): number
	local houses = root:FindFirstChild("Houses")
	if not houses then
		return 0
	end
	local list = {}
	for _, h in houses:GetChildren() do
		local dcf = h:GetAttribute("DwarfCF")
		local dwarf = h:FindFirstChild("Dwarf")
		if h:GetAttribute("Dwarf") == "tenement" and typeof(dcf) == "CFrame" and dwarf then
			local wall, tier = nil :: Color3?, nil :: Color3?
			for _, p in dwarf:GetDescendants() do
				if p:IsA("BasePart") then
					if p.Name == "Wall" and not wall then
						wall = p.Color
					elseif p.Name == "Tier" and not tier then
						tier = p.Color
					end
				end
			end
			if wall then
				table.insert(list, {
					dwarf = dwarf,
					p = dcf.Position,
					wall = wall,
					t = toneIndex(wall),
					tier = if tier then toneIndex(tier) else 0,
				})
			end
		end
	end
	table.sort(list, function(a, b)
		return if a.p.X == b.p.X then a.p.Z < b.p.Z else a.p.X < b.p.X
	end)
	local done: { { p: Vector3, t: number } } = {}
	local changed = 0
	for _, e in list do
		local used = {}
		for _, q in done do
			if (q.p - e.p).Magnitude < 70 then
				used[q.t] = true
			end
		end
		local t = e.t
		if t > 0 and used[t] then
			for k = 1, #FACADE_TONES - 1 do
				local c = (e.t + k - 1) % #FACADE_TONES + 1
				if not used[c] and (c ~= e.tier or e.tier == e.t) then
					t = c
					break
				end
			end
		end
		if t ~= e.t then
			local want = FACADE_TONES[t]
			for _, p in e.dwarf:GetDescendants() do
				if p:IsA("BasePart") and p.Color == e.wall then
					p.Color = want
					changed += 1
				end
			end
		end
		table.insert(done, { p = e.p, t = t })
	end
	return changed
end

local function nearest(root: Instance, name: string, at: Vector3, reach: number): Model?
	local best, bestD = nil, reach
	for _, d in root:GetDescendants() do
		if d.Name == name and d:IsA("Model") then
			local dist = (d:GetPivot().Position - at).Magnitude
			if dist < bestD then
				best, bestD = d, dist
			end
		end
	end
	return best
end

function ForgeFixups.run(
	opts: { root: Instance? }?
): {
	moved: number,
	already: number,
	lights: number,
	ground: number,
	dock: number,
	footings: number,
	mesa: number,
	settled: number,
	facades: number,
	quay: number,
	props: number,
	missing: { string },
}
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local res = {
		moved = 0,
		already = 0,
		lights = 0,
		ground = ForgeFixups.calderaGround() + ForgeFixups.townGrass() + ForgeFixups.craterRock(),
		dock = ForgeFixups.dockLamps(),
		footings = 0,
		mesa = 0,
		settled = 0,
		facades = 0,
		quay = 0,
		props = 0,
		missing = {} :: { string },
	}
	for _, d in (root :: Instance):GetDescendants() do
		if d:IsA("PointLight") then
			local m = d:FindFirstAncestorWhichIsA("Model")
			local rule = m and ForgeFixups.LIGHTS[m.Name]
			if rule then
				d.Range = rule.range
				d.Brightness = rule.brightness
				res.lights += 1
			end
		end
	end
	for _, mv in ForgeFixups.MOVES do
		local m = nearest(root :: Instance, mv.name, mv.to.Position, 0.05)
		if m then
			res.already += 1
		else
			m = nearest(root :: Instance, mv.name, mv.from, mv.reach or 2.5)
			if not m then
				table.insert(res.missing, mv.name .. " at " .. tostring(mv.from))
				continue
			end
			if mv.scale then
				m:ScaleTo(mv.scale)
			end
			m:PivotTo(mv.to)
			res.moved += 1
		end
		local attr = PIVOT_ATTR[mv.name]
		if attr and m then
			m:SetAttribute(attr, mv.to)
		end
	end
	res.footings = ForgeFixups.wallFootings(root :: Instance)
	res.mesa = ForgeFixups.mesaGround(root :: Instance) + ForgeFixups.flankColours()
	res.settled = ForgeFixups.settle(root :: Instance)
	res.facades = ForgeFixups.facades(root :: Instance) + ForgeFixups.tenements(root :: Instance)
	res.quay = require(script.Parent.ForgeQuay).build({ root = root :: Instance }).pieces
	-- street props last, once every move above has settled (a test copy without Props or Houses is skipped)
	if (root :: Instance):FindFirstChild("Props") and (root :: Instance):FindFirstChild("Houses") then
		res.props = require(script.Parent.ForgeProps).dress({ root = root :: Instance }).placed
	end
	return res
end

return ForgeFixups
