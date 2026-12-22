--!strict
-- Hand placements made in the saved place after the Forge build, replayed at the end of ForgeVibeBuild.build() so a
-- rebuild keeps them. Each entry finds the model with that name whose pivot lies within `reach` of `from` (or that
-- already stands at `to`) and moves it to `to`. Chimneys and towers also get their stored pivot attribute updated, so a
-- rerun of ForgeChimney.build() or ForgeTower.build() rebuilds their meshes where they now stand.
-- Run from Studio: require(game.ServerScriptService.Server.Map.ForgeFixups).run()
local ServerStorage = game:GetService("ServerStorage")

local ForgeFixups = {}

type Move = { name: string, from: Vector3, to: CFrame, reach: number?, why: string }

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
): { moved: number, already: number, lights: number, ground: number, dock: number, props: number, missing: { string } }
	local root = (opts and opts.root) or workspace:FindFirstChild("ForgeVibe")
	assert(root, "workspace.ForgeVibe missing")
	local res = {
		moved = 0,
		already = 0,
		lights = 0,
		ground = ForgeFixups.calderaGround() + ForgeFixups.townGrass(),
		dock = ForgeFixups.dockLamps(),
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
			m:PivotTo(mv.to)
			res.moved += 1
		end
		local attr = PIVOT_ATTR[mv.name]
		if attr and m then
			m:SetAttribute(attr, mv.to)
		end
	end
	-- street props last, once every move above has settled (a test copy without Props or Houses is skipped)
	if (root :: Instance):FindFirstChild("Props") and (root :: Instance):FindFirstChild("Houses") then
		res.props = require(script.Parent.ForgeProps).dress({ root = root :: Instance }).placed
	end
	return res
end

return ForgeFixups
