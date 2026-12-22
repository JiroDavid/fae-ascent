--!strict
-- Studio-only: the ground layer and landscaping of Aster, the main city.
-- The old painted lawn tiles, scattered tufts and fruit bulbs and the random mini trees go to
-- ServerStorage.HomelandOld.AsterGreenV1. In their place, all terrain: cobbled lanes and kerbs where the
-- city plan (AsterGardenData) puts its streets, flagstone squares, stone aprons round the buildings,
-- a packed yard for the barracks, and lawn everywhere else; formal park greens (square gravel walk,
-- cross paths, clipped hedges, a central tree in a planted bed), street trees of one species per street,
-- orchard rows on the old garden plots, a rose garden by the cathedral and a botanical garden by the academies.
-- Safe to rerun: it clears its own terrain slots and its own folder before building.
local ServerStorage = game:GetService("ServerStorage")

local Flora = require(script.Parent.Flora) :: any
local Plan = require(script.Parent.AsterGardenData) :: any
local Trees = require(script.Parent.AsterTrees) :: any

local AsterGarden = {}

local X0, Z0 = -1680, -392
local CELL = 4
local NX, NZ = 738, 233
-- deep enough that the coarser terrain drawn at a distance still reaches the surface over the isle
local DEPTH = 14
local FLOOR_Y, CEIL_Y = 16, 268
local LIFT = 0.35

local SLOT = { lawn = 52, lawn2 = 53, kerb = 54, gravel = 55, soil = 56, street = 57, flag = 58, apron = 59, yard = 60 }
AsterGarden.Slot = SLOT

-- a terrain slot tint renders much paler than its hex, so the lawn keeps the CITY_LAWN hue with more saturation
local function turf(hex: string, v: number): Color3
	local h = Color3.fromHex(hex):ToHSV()
	return Color3.fromHSV(h, 0.57, v)
end

-- art/city_palette.py: CITY_LAWN, CITY_PAVE, CITY_STONE, CITY_STONE_DARK, CITY_TIMBER (the yard is timber and stone mixed)
local LAWN = turf("8FA66E", 0.56)
local LAWN2 = turf("95AC74", 0.6)
local KERB = Color3.fromHex("C3B7A1")
local GRAVEL = Color3.fromHex("B9AD97")
local SOIL = Color3.fromHex("866444")
local STREET = Color3.fromHex("D5CEBE")
local FLAG = Color3.fromHex("C3B7A1")
local APRON = Color3.fromHex("C3B7A1")
local YARD = Color3.fromHex("A48D72")

local K_NONE, K_SOFT, K_PAVED, K_WALL, K_FOOT, K_EAVE, K_STEEP, K_SLAB = 0, 1, 2, 3, 4, 5, 6, 7
-- the open rim of a building's own stone base or grounds: pale stone that read as a white halo round the house
local SLAB_NAMES = { "Stone_Base", "Stone_Grounds" }
local CORNERS = { { 1.8, 1.8 }, { -1.8, 1.8 }, { 1.8, -1.8 }, { -1.8, -1.8 } }
local M_NONE, M_LAWN, M_LAWN2, M_KERB, M_GRAVEL, M_SOIL, M_STREET, M_FLAG, M_APRON, M_YARD =
	0, 1, 2, 3, 4, 5, 6, 7, 8, 9
local MAT_SLOT = {
	[M_LAWN] = SLOT.lawn,
	[M_LAWN2] = SLOT.lawn2,
	[M_KERB] = SLOT.kerb,
	[M_GRAVEL] = SLOT.gravel,
	[M_SOIL] = SLOT.soil,
	[M_STREET] = SLOT.street,
	[M_FLAG] = SLOT.flag,
	[M_APRON] = SLOT.apron,
	[M_YARD] = SLOT.yard,
}

local GROUND_MODELS = { "AsterIsle", "AsterFoundation", "AsterDenseGround", "AsterPlaza" }
local OLD_DENSE_GREEN =
	{ "_Tree_Props_", "_Trunk_", "_Garden_Props_", "_Flower_Props_", "_Grass_Props_", "_Bush_Props_", "_Planter_" }
local OLD_DENSE_GROUND = { "_Lawn_Props_", "_Soil_" }

type Grid = {
	kind: buffer,
	mat: buffer,
	gy: { number },
	plot: buffer,
	garden: buffer,
	dLawn: { number },
	dPaved: { number },
	dFoot: { number },
	dWalk: { number },
	street: { [number]: string },
	inside: (number, number) -> boolean,
}

local function idx(i: number, j: number): number
	return j * NX + i
end

local function cellCentre(i: number, j: number): (number, number)
	return X0 + i * CELL + CELL / 2, Z0 + j * CELL + CELL / 2
end

local function folder(name: string, parent: Instance): Instance
	local f = parent:FindFirstChild(name)
	if f then
		return f
	end
	local new = Instance.new("Folder")
	new.Name = name
	new.Parent = parent
	return new
end

local function matches(name: string, list: { string }): boolean
	for _, s in list do
		if string.find(name, s, 1, true) then
			return true
		end
	end
	return false
end

function AsterGarden.backupFolder(): Instance
	return folder("AsterGreenV1", folder("HomelandOld", ServerStorage))
end

-- moves every old plant and painted ground tile into the backup, keeping where it came from
function AsterGarden.backup(): { [string]: number }
	local bk = AsterGarden.backupFolder()
	local counts: { [string]: number } = {}
	local function stash(inst: Instance, from: string)
		local into = folder(from, bk)
		inst:SetAttribute("AsterFrom", from)
		inst.Parent = into
		local n = if inst:IsA("BasePart") then 1 else 0
		for _, d in inst:GetDescendants() do
			if d:IsA("BasePart") then
				n += 1
			end
		end
		counts[from] = (counts[from] or 0) + n
	end
	local ground = workspace:FindFirstChild("AsterGround")
	if ground then
		for _, c in ground:GetChildren() do
			stash(c, "AsterGround")
		end
	end
	local green = workspace:FindFirstChild("AsterGreen")
	if green then
		for _, c in green:GetChildren() do
			if string.sub(c.Name, 1, 5) == "Tree_" then
				stash(c, "AsterGreen")
			end
		end
	end
	local dense = workspace:FindFirstChild("AsterDenseGreen")
	if dense then
		for _, c in dense:GetChildren() do
			if matches(c.Name, OLD_DENSE_GREEN) then
				stash(c, "AsterDenseGreen")
			end
		end
	end
	local dground = workspace:FindFirstChild("AsterDenseGround")
	if dground then
		for _, c in dground:GetChildren() do
			if matches(c.Name, OLD_DENSE_GROUND) then
				stash(c, "AsterDenseGround")
			end
		end
	end
	return counts
end

function AsterGarden.slots()
	local t = workspace.Terrain
	t:SetMaterialSlot(SLOT.lawn, Enum.Material.Grass, "", LAWN)
	t:SetMaterialSlot(SLOT.lawn2, Enum.Material.Grass, "", LAWN2)
	t:SetMaterialSlot(SLOT.kerb, Enum.Material.Cobblestone, "FA_cobble", KERB)
	t:SetMaterialSlot(SLOT.gravel, Enum.Material.Pavement, "", GRAVEL)
	t:SetMaterialSlot(SLOT.soil, Enum.Material.Ground, "", SOIL)
	t:SetMaterialSlot(SLOT.street, Enum.Material.Cobblestone, "FA_cobble", STREET)
	t:SetMaterialSlot(SLOT.flag, Enum.Material.Pavement, "", FLAG)
	t:SetMaterialSlot(SLOT.apron, Enum.Material.Cobblestone, "FA_cobble", APRON)
	t:SetMaterialSlot(SLOT.yard, Enum.Material.Ground, "", YARD)
end

local function groundModels(): { Instance }
	local list = {}
	for _, n in GROUND_MODELS do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(list, m)
		end
	end
	return list
end

local function plotBoxes(): { BasePart }
	local list = {}
	local bk = AsterGarden.backupFolder():FindFirstChild("AsterDenseGround")
	for _, root in { workspace:FindFirstChild("AsterDenseGround"), bk } do
		if root then
			for _, c in root:GetChildren() do
				if c:IsA("BasePart") and string.find(c.Name, "_Soil_", 1, true) then
					table.insert(list, c)
				end
			end
		end
	end
	return list
end

local function inPlot(boxes: { BasePart }, x: number, z: number): boolean
	for _, b in boxes do
		local p = b.CFrame:PointToObjectSpace(Vector3.new(x, b.Position.Y, z))
		if math.abs(p.X) < b.Size.X / 2 - 2 and math.abs(p.Z) < b.Size.Z / 2 - 2 then
			return true
		end
	end
	return false
end

local function classify(hit: BasePart): number
	local top: Instance = hit
	while top.Parent and top.Parent ~= workspace do
		top = top.Parent
	end
	local n = hit.Name
	if top.Name == "AsterIsle" then
		return K_SOFT
	elseif top.Name == "AsterDenseGround" then
		if
			string.find(n, "_Soil_", 1, true)
			or string.find(n, "_Dirt_", 1, true)
			or string.find(n, "_Lawn", 1, true)
		then
			return K_SOFT
		end
		return K_PAVED
	elseif top.Name == "AsterFoundation" then
		if string.find(n, "AsterWall", 1, true) or string.find(n, "AsterTrim", 1, true) then
			return K_WALL
		end
		return K_PAVED
	end
	return K_PAVED
end

-- two-pass chamfer distance (in cells) from every cell where seed is true
local function chamfer(seed: (number) -> boolean): { number }
	local d: { number } = table.create(NX * NZ, 1e6)
	for k = 0, NX * NZ - 1 do
		if seed(k) then
			d[k + 1] = 0
		end
	end
	local A, B = 1, 1.4142
	for j = 0, NZ - 1 do
		for i = 0, NX - 1 do
			local k = idx(i, j) + 1
			local v = d[k]
			if i > 0 then
				v = math.min(v, d[k - 1] + A)
			end
			if j > 0 then
				v = math.min(v, d[k - NX] + A)
				if i > 0 then
					v = math.min(v, d[k - NX - 1] + B)
				end
				if i < NX - 1 then
					v = math.min(v, d[k - NX + 1] + B)
				end
			end
			d[k] = v
		end
	end
	for j = NZ - 1, 0, -1 do
		for i = NX - 1, 0, -1 do
			local k = idx(i, j) + 1
			local v = d[k]
			if i < NX - 1 then
				v = math.min(v, d[k + 1] + A)
			end
			if j < NZ - 1 then
				v = math.min(v, d[k + NX] + A)
				if i < NX - 1 then
					v = math.min(v, d[k + NX + 1] + B)
				end
				if i > 0 then
					v = math.min(v, d[k + NX - 1] + B)
				end
			end
			d[k] = v
		end
	end
	return d
end

-- everything that is not ground or planting: buildings, walls, props
local function standing(): ({ Instance }, OverlapParams)
	local skip: { Instance } = { workspace.Terrain }
	for _, g in groundModels() do
		table.insert(skip, g)
	end
	for _, n in { "AsterGround", "AsterGreen", "AsterDenseGreen", "AsterGarden" } do
		local m = workspace:FindFirstChild(n)
		if m then
			table.insert(skip, m)
		end
	end
	local over = OverlapParams.new()
	over.FilterType = Enum.RaycastFilterType.Exclude
	over.FilterDescendantsInstances = skip
	over.RespectCanCollide = true
	return skip, over
end

function AsterGarden.scan(): Grid
	local grounds = groundModels()
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	rays.FilterDescendantsInstances = grounds
	rays.RespectCanCollide = true
	local skip, over = standing()
	-- mesh bounds are far bigger than the meshes (an academy's base is 208 studs square), so a bounds hit is
	-- confirmed against the real collision shape with this probe
	local probe = Instance.new("Part")
	probe.Name = "AsterGroundProbe"
	probe.Anchored = true
	probe.CanCollide = false
	probe.CanTouch = false
	probe.CanQuery = false
	probe.Transparency = 1
	probe.Size = Vector3.new(3.6, 5.6, 3.6)
	probe.Parent = workspace
	table.insert(skip, probe)
	over.FilterDescendantsInstances = skip
	local roof = RaycastParams.new()
	roof.FilterType = Enum.RaycastFilterType.Exclude
	roof.FilterDescendantsInstances = skip
	local up = Vector3.new(0, 36, 0)
	local boxes = plotBoxes()
	local grid: Grid = {
		kind = buffer.create(NX * NZ),
		mat = buffer.create(NX * NZ),
		gy = table.create(NX * NZ, 0),
		plot = buffer.create(NX * NZ),
		garden = buffer.create(NX * NZ),
		dLawn = {},
		dPaved = {},
		dFoot = {},
		dWalk = {},
		street = {},
		inside = function()
			return true
		end,
	}
	local down = Vector3.new(0, -420, 0)
	local box = Vector3.new(3.6, 5.6, 3.6)
	for j = 0, NZ - 1 do
		for i = 0, NX - 1 do
			local x, z = cellCentre(i, j)
			local hit = workspace:Raycast(Vector3.new(x, 440, z), down, rays)
			local k = idx(i, j)
			if hit and hit.Position.Y > 24 then
				local kind = classify(hit.Instance)
				grid.gy[k + 1] = hit.Position.Y
				if kind == K_SOFT then
					-- the isle mesh is lumpy inside a cell: take the highest corner so the terrain covers it
					local top = hit.Position.Y
					for _, o in CORNERS do
						local h = workspace:Raycast(Vector3.new(x + o[1], 440, z + o[2]), down, rays)
						if h and h.Position.Y > top and classify(h.Instance) == K_SOFT then
							top = h.Position.Y
						end
					end
					grid.gy[k + 1] = math.min(top, hit.Position.Y + 4)
					if hit.Normal.Y < 0.5 then
						kind = K_STEEP
					else
						local found = workspace:GetPartBoundsInBox(CFrame.new(x, hit.Position.Y + 3.4, z), box, over)
						if #found > 0 then
							probe.CFrame = CFrame.new(x, hit.Position.Y + 3.4, z)
							found = workspace:GetPartsInPart(probe, over)
						end
						if #found > 0 then
							kind = K_FOOT
							local seen = workspace:Raycast(Vector3.new(x, 440, z), down, roof)
							if
								seen
								and seen.Normal.Y > 0.9
								and seen.Position.Y < hit.Position.Y + 4
								and matches(seen.Instance.Name, SLAB_NAMES)
							then
								kind = K_SLAB
								grid.gy[k + 1] = seen.Position.Y
							end
						elseif workspace:Raycast(hit.Position + Vector3.new(0, 0.5, 0), up, roof) then
							kind = K_EAVE
						elseif inPlot(boxes, x, z) then
							buffer.writeu8(grid.plot, k, 1)
						end
					end
				elseif kind == K_PAVED then
					grid.street[k] = hit.Instance.Name
				end
				buffer.writeu8(grid.kind, k, kind)
			end
		end
		if j % 6 == 0 then
			task.wait()
		end
	end
	probe:Destroy()
	local kind = grid.kind
	grid.dPaved = chamfer(function(k)
		return buffer.readu8(kind, k) == K_PAVED
	end)
	task.wait()
	grid.dFoot = chamfer(function(k)
		local v = buffer.readu8(kind, k)
		return v == K_FOOT or v == K_WALL or v == K_EAVE or v == K_SLAB
	end)
	return grid
end

local function segDist(x: number, z: number, s: { number }): number
	local ax, az, bx, bz = s[1], s[2], s[3], s[4]
	local dx, dz = bx - ax, bz - az
	local t = math.clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz + 1e-9), 0, 1)
	return math.sqrt((x - ax - t * dx) ^ 2 + (z - az - t * dz) ^ 2)
end

local function inPoly(x: number, z: number, poly: { { number } }): boolean
	local hit = false
	local n = #poly
	for i = 1, n do
		local a, b = poly[i], poly[(i - 2) % n + 1]
		if (a[2] > z) ~= (b[2] > z) and x < a[1] + (z - a[2]) * (b[1] - a[1]) / (b[2] - a[2]) then
			hit = not hit
		end
	end
	return hit
end

-- the plan's ground: cobbled street, kerb, flagstone square, barracks yard, or a named garden
local function planner(): (number, number) -> (number, string?, number, number)
	local buckets: { [number]: { { any } } } = {}
	for _, st in Plan.streets do
		for n = 1, #st.pts - 1 do
			local a, c = st.pts[n], st.pts[n + 1]
			local seg = { a[1], a[2], c[1], c[2], st.w / 2, st.name }
			for gx = math.floor((math.min(a[1], c[1]) - 20) / 40), math.floor((math.max(a[1], c[1]) + 20) / 40) do
				for gz = math.floor((math.min(a[2], c[2]) - 20) / 40), math.floor((math.max(a[2], c[2]) + 20) / 40) do
					local key = (gx + 200) * 1000 + gz + 200
					buckets[key] = buckets[key] or {}
					table.insert(buckets[key], seg)
				end
			end
		end
	end
	local boxes = {}
	for n, a in Plan.areas do
		local x0, z0, x1, z1 = math.huge, math.huge, -math.huge, -math.huge
		for _, p in a.poly do
			x0, z0, x1, z1 = math.min(x0, p[1]), math.min(z0, p[2]), math.max(x1, p[1]), math.max(z1, p[2])
		end
		boxes[n] = { x0, z0, x1, z1 }
	end
	return function(x: number, z: number): (number, string?, number, number)
		local edge, name = math.huge, nil
		for _, seg in buckets[(math.floor(x / 40) + 200) * 1000 + math.floor(z / 40) + 200] or {} do
			local e = segDist(x, z, seg) - seg[5]
			if e < edge then
				edge, name = e, seg[6]
			end
		end
		if edge < 0 then
			return M_STREET, name, 0, edge
		elseif edge < 1.8 then
			return M_KERB, name, 0, edge
		end
		for n, a in Plan.areas do
			local b = boxes[n]
			if x >= b[1] and x <= b[3] and z >= b[2] and z <= b[4] and inPoly(x, z, a.poly) then
				if a.name == "Barracks Yard" then
					return M_YARD, nil, 0, edge
				elseif a.kind == "garden" then
					return M_LAWN, nil, n, edge
				end
				return M_FLAG, nil, 0, edge
			end
		end
		return M_NONE, nil, 0, edge
	end
end

-- inside the city wall: looking north and south (the city is long east to west) a ray meets the wall on both sides,
-- tried at a few heights because the wall climbs with the ground towards the castle
local wallRays: RaycastParams? = nil
local function inside(x: number, y: number, z: number): boolean
	if not wallRays then
		local walls = {}
		local f = workspace:FindFirstChild("AsterFoundation")
		if f then
			for _, c in f:GetChildren() do
				if string.find(c.Name, "AsterWall", 1, true) then
					table.insert(walls, c)
				end
			end
		end
		local r = RaycastParams.new()
		r.FilterType = Enum.RaycastFilterType.Include
		r.FilterDescendantsInstances = walls
		wallRays = r
	end
	for _, side in { 1, -1 } do
		local hit = false
		for _, lift in { 4, 30, 70 } do
			for _, a in { 0, 0.35, -0.35 } do
				local d = Vector3.new(math.sin(a), 0, math.cos(a) * side)
				if workspace:Raycast(Vector3.new(x, y + lift, z), d * 1000, wallRays) then
					hit = true
					break
				end
			end
			if hit then
				break
			end
		end
		if not hit then
			return false
		end
	end
	return true
end

-- the inside test on every second cell, read back for any cell
local function insideMap(grid: Grid)
	local w = NX // 2 + 1
	local map = buffer.create(w * (NZ // 2 + 1))
	for j = 0, NZ - 1, 2 do
		for i = 0, NX - 1, 2 do
			local k = idx(i, j)
			if buffer.readu8(grid.kind, k) ~= K_NONE or grid.gy[k + 1] > 24 then
				local x, z = cellCentre(i, j)
				if inside(x, grid.gy[k + 1], z) then
					buffer.writeu8(map, (j // 2) * w + i // 2, 1)
				end
			end
		end
		if j % 12 == 0 then
			task.wait()
		end
	end
	grid.inside = function(i: number, j: number): boolean
		return buffer.readu8(map, (math.clamp(j, 0, NZ - 1) // 2) * w + math.clamp(i, 0, NX - 1) // 2) == 1
	end
end

-- the castle's two gardens get their own formal planting (see formal), never a park green or street trees
local FORMAL = { ["Royal Garden"] = true, ["Castle Lawn"] = true }
local function formalCell(grid: Grid, k: number): boolean
	local g = buffer.readu8(grid.garden, k)
	return g > 0 and FORMAL[Plan.areas[g].name] == true
end

local ROYAL = { x = 808, z = 168, sx = 100, sz = 58 }

-- the four parterre beds of the Royal Garden, inside their hedges: the lawn stops at the hedge and the soil lies
-- on the floor itself, because a flat bed cannot follow the lawn's soft voxel surface
local function inRoyalBed(x: number, z: number): boolean
	local dx, dz = math.abs(x - ROYAL.x), math.abs(z - ROYAL.z)
	return dx > 11.5 and dx < 60.5 and dz > 11.5 and dz < 36.5
end

-- every open cell inside the wall gets its ground: the plan first, then kerbs on the paving, aprons round the
-- buildings, lawn; outside the wall the rock of the isle stays bare
local function ground(grid: Grid)
	local plan = planner()
	local kind, mat = grid.kind, grid.mat
	local skip, over = standing()
	local probe = Instance.new("Part")
	probe.Name = "AsterGroundProbe"
	probe.Anchored = true
	probe.CanCollide = false
	probe.CanTouch = false
	probe.CanQuery = false
	probe.Transparency = 1
	probe.Size = Vector3.new(3.6, 5.6, 3.6)
	probe.Parent = workspace
	table.insert(skip, probe)
	over.FilterDescendantsInstances = skip
	local function occupied(x: number, y: number, z: number): boolean
		probe.CFrame = CFrame.new(x, y + 3.4, z)
		return #workspace:GetPartBoundsInBox(probe.CFrame, probe.Size, over) > 0
			and #workspace:GetPartsInPart(probe, over) > 0
	end
	local lane = buffer.create(NX * NZ)
	local laneY: { [number]: number } = {}
	for j = 0, NZ - 1 do
		for i = 0, NX - 1 do
			local k = idx(i, j)
			local v = buffer.readu8(kind, k)
			if not grid.inside(i, j) then
				continue
			end
			if v == K_PAVED then
				local x, z = cellCentre(i, j)
				local m, _, garden, edge = plan(x, z)
				local floor = string.sub(grid.street[k] or "", 1, 10) == "AsterFloor"
				if m == M_LAWN and garden > 0 then
					-- the castle's formal gardens sit on the floor mesh, whose painted lawn is a flat checker: grass
					-- goes over it, lifted clear of the flat floor right under it
					if not inRoyalBed(x, z) and not occupied(x, grid.gy[k + 1], z) then
						buffer.writeu8(grid.garden, k, garden)
						buffer.writeu8(mat, k, M_LAWN)
						grid.gy[k + 1] += 1.3
					end
				elseif floor and (m == M_NONE or m == M_KERB or (m == M_STREET and edge > -0.6)) then
					-- the pale flags the floor mesh lays beside its lanes read as a white halo: the lane keeps its
					-- own flags and kerb, everything beside it gets the city's cobble
					if not occupied(x, grid.gy[k + 1], z) then
						buffer.writeu8(mat, k, if m == M_NONE then M_APRON else M_KERB)
						grid.gy[k + 1] += 0.5
					end
				elseif m == M_STREET then
					buffer.writeu8(lane, k, 1)
					laneY[k] = grid.gy[k + 1]
				end
				-- a lane gets a hidden layer of cobble a little under its surface: far away, where terrain is drawn
				-- coarse, the ground either side would otherwise bridge over it
				if buffer.readu8(lane, k) == 1 and not occupied(x, grid.gy[k + 1], z) then
					buffer.writeu8(mat, k, M_STREET)
					grid.gy[k + 1] -= 1.2
				end
				continue
			elseif v == K_SLAB then
				buffer.writeu8(mat, k, M_APRON)
				continue
			elseif v ~= K_SOFT and v ~= K_EAVE and v ~= K_STEEP then
				continue
			end
			if v == K_EAVE then
				local open = false
				for _, o in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } } do
					local a, b = i + o[1], j + o[2]
					if a >= 0 and b >= 0 and a < NX and b < NZ and buffer.readu8(kind, idx(a, b)) == K_SOFT then
						open = true
						break
					end
				end
				if open then
					buffer.writeu8(mat, k, M_APRON)
				end
				continue
			end
			local x, z = cellCentre(i, j)
			local m, name, garden = plan(x, z)
			if name then
				grid.street[k] = name
			end
			if garden > 0 then
				buffer.writeu8(grid.garden, k, garden)
			end
			if m == M_NONE or m == M_LAWN then
				if v ~= K_STEEP and grid.dPaved[k + 1] <= 1.01 then
					m = M_KERB
				elseif v ~= K_STEEP and grid.dFoot[k + 1] <= 2.01 and garden == 0 then
					m = M_APRON
				else
					m = M_LAWN
				end
			end
			buffer.writeu8(mat, k, m)
		end
		if j % 40 == 0 then
			task.wait()
		end
	end
	probe:Destroy()
	-- a paved strip runs under the edges of whatever stands on the ground, so no bare isle shows round the walls
	local dGround = chamfer(function(k)
		return buffer.readu8(mat, k) ~= M_NONE
	end)
	for k = 0, NX * NZ - 1 do
		if buffer.readu8(kind, k) == K_FOOT and dGround[k + 1] <= 2.01 and buffer.readu8(mat, k) == M_NONE then
			buffer.writeu8(mat, k, M_APRON)
		end
	end
	task.wait()
	-- the isle mesh is drawn a little above its collision shape, so the ground sits clear of it; a little lower
	-- next to a wall so nothing creeps in at a door
	for k = 0, NX * NZ - 1 do
		local v = buffer.readu8(kind, k)
		if buffer.readu8(mat, k) ~= M_NONE and (v == K_SOFT or v == K_STEEP) then
			grid.gy[k + 1] += if grid.dFoot[k + 1] > 1.5 then 0.6 else 0.4
		end
	end
	-- where a cobbled street runs on to a flagged lane of the floor mesh, a band of kerb stone marks the join and
	-- tucks just under the lane's edge, so the lane's own crisp edge draws the line instead of a ragged lip
	local dLane = chamfer(function(k)
		return buffer.readu8(lane, k) == 1
	end)
	for j = 0, NZ - 1 do
		for i = 0, NX - 1 do
			local k = idx(i, j)
			local m = buffer.readu8(mat, k)
			if
				dLane[k + 1] > 1.5
				or buffer.readu8(lane, k) == 1
				or (m ~= M_STREET and m ~= M_KERB and m ~= M_APRON)
			then
				continue
			end
			if m == M_STREET then
				buffer.writeu8(mat, k, M_KERB)
			end
			local low = math.huge
			for dj = -2, 2 do
				for di = -2, 2 do
					local a, b = i + di, j + dj
					local y = if a >= 0 and b >= 0 and a < NX and b < NZ then laneY[idx(a, b)] else nil
					if y then
						low = math.min(low, y)
					end
				end
			end
			if low < math.huge then
				grid.gy[k + 1] = math.min(grid.gy[k + 1], low - 0.3)
			end
		end
	end
	task.wait()
	grid.dLawn = chamfer(function(k)
		return buffer.readu8(mat, k) ~= M_LAWN
	end)
	task.wait()
	grid.dWalk = chamfer(function(k)
		local m = buffer.readu8(mat, k)
		return m == M_STREET or m == M_KERB or m == M_FLAG or buffer.readu8(kind, k) == K_PAVED
	end)
end

type Park = { i: number, j: number, r: number, ring: number, style: string }

-- park greens sit where the lawn is widest; each claims a square around its centre
local function findParks(grid: Grid): { Park }
	local cand = {}
	for k = 0, NX * NZ - 1 do
		local d = grid.dLawn[k + 1]
		if
			d >= 8
			and d < 1e5
			and buffer.readu8(grid.plot, k) == 0
			and buffer.readu8(grid.garden, k) == 0
			and buffer.readu8(grid.kind, k) ~= K_STEEP
		then
			table.insert(cand, k)
		end
	end
	table.sort(cand, function(a, b)
		return grid.dLawn[a + 1] > grid.dLawn[b + 1]
	end)
	local parks: { Park } = {}
	local seed: { [number]: number } = {}
	for k = 0, NX * NZ - 1 do
		local g = buffer.readu8(grid.garden, k)
		if
			g > 0
			and not FORMAL[Plan.areas[g].name]
			and buffer.readu8(grid.kind, k) ~= K_STEEP
			and buffer.readu8(grid.mat, k) == M_LAWN
			and (not seed[g] or grid.dLawn[k + 1] > grid.dLawn[seed[g] + 1])
		then
			seed[g] = k
		end
	end
	for g, k in seed do
		local d = grid.dLawn[k + 1]
		if d >= 5 then
			local name = Plan.areas[g].name
			local style = if name == "Cloister Garden" then "rose" else "green"
			table.insert(
				parks,
				{ i = k % NX, j = k // NX, r = d, ring = math.clamp(math.floor(d * 0.6), 4, 11), style = style }
			)
		end
	end
	for _, k in cand do
		local i, j = k % NX, k // NX
		local d = grid.dLawn[k + 1]
		local ok = true
		for _, p in parks do
			local sep = (p.r + d) * 1.15
			if (p.i - i) ^ 2 + (p.j - j) ^ 2 < sep * sep then
				ok = false
				break
			end
		end
		-- the lawn distance does not see past the edge of the grid, so keep parks well inside it
		local margin = i >= 14 and j >= 14 and i < NX - 14 and j < NZ - 14
		if ok and margin and grid.inside(i, j) then
			table.insert(parks, { i = i, j = j, r = d, ring = math.clamp(math.floor(d * 0.6), 5, 11), style = "green" })
			if #parks >= 16 then
				break
			end
		end
	end
	local function nearest(x: number, z: number): Park?
		local best, bd = nil, math.huge
		for _, p in parks do
			local px, pz = cellCentre(p.i, p.j)
			local dd = (px - x) ^ 2 + (pz - z) ^ 2
			if dd < bd and p.style == "green" then
				best, bd = p, dd
			end
		end
		return best
	end
	local botanic = nearest(-294, 108)
	if botanic then
		botanic.style = "botanic"
	end
	return parks
end

type Spot = { x: number, z: number, y: number, kind: string, extra: any? }

local DOOR_IN, DOOR_OUT, DOOR_HALF = 14, 6, 3.5

-- keep-clear zones: a box 7 wide and 6 deep in front of every planned door (the plan's door can sit a few studs
-- proud of the real wall, so the box also runs back into the house), and the footprint of every civic piece,
-- banner pole and lamp with a margin; overhead bunting and garlands do not count
-- layer and margin; the slim towers keep a wider ring so no crown brushes the shaft
local CIVIC = {
	AsterUnity = 3,
	AsterTheme = 3,
	AsterBanners = 3,
	AsterGreen = 3,
	AsterDenseGreen = 3,
	AsterTowers = 12,
}
local function blockers(): (number, number, number) -> boolean
	local doors = Plan.doors or {}
	local boxes: { { number } } = {}
	local down = RaycastParams.new()
	down.FilterType = Enum.RaycastFilterType.Include
	down.FilterDescendantsInstances = groundModels()
	for layer, margin in CIVIC do
		local civic = workspace:FindFirstChild(layer)
		if not civic then
			continue
		end
		for _, d in civic:GetDescendants() do
			if d:IsA("BasePart") then
				local hit = workspace:Raycast(d.Position + Vector3.new(0, 2, 0), Vector3.new(0, -60, 0), down)
				local _, _, _, r00, r01, r02, r10, r11, r12, r20, r21, r22 = d.CFrame:GetComponents()
				local sx, sy, sz = d.Size.X / 2, d.Size.Y / 2, d.Size.Z / 2
				local hx = math.abs(r00) * sx + math.abs(r01) * sy + math.abs(r02) * sz
				local hy = math.abs(r10) * sx + math.abs(r11) * sy + math.abs(r12) * sz
				local hz = math.abs(r20) * sx + math.abs(r21) * sy + math.abs(r22) * sz
				if (hit and d.Position.Y - hy > hit.Position.Y + 7) or math.max(hx, hz) > 30 then
					continue
				end
				table.insert(boxes, { d.Position.X, d.Position.Z, math.max(hx, hz) + margin })
			end
		end
	end
	return function(x: number, z: number, r: number): boolean
		for _, d in doors do
			local dx, dz = x - d[1], z - d[2]
			local along = dx * d[3] + dz * d[4]
			if along > -DOOR_IN - r and along < DOOR_OUT + r and math.abs(dz * d[3] - dx * d[4]) < DOOR_HALF + r then
				return true
			end
		end
		for _, b in boxes do
			if math.abs(x - b[1]) < b[3] + r and math.abs(z - b[2]) < b[3] + r then
				return true
			end
		end
		return false
	end
end

local RADIUS: { [string]: number } = { parkTree = 3, streetTree = 2.5, orchard = 2, bed = 1.5, hedge = 1.5 }

-- decides the material of every cell and the spots for trees, hedges and flowers
local function layout(grid: Grid, parks: { Park }): { Spot }
	local spots: { Spot } = {}
	local blocked = blockers()
	local mat = grid.mat
	local claimed = buffer.create(NX * NZ)
	local GREEN = { [M_LAWN] = true, [M_LAWN2] = true, [M_SOIL] = true, [M_GRAVEL] = true }
	local function soft(i: number, j: number): boolean
		return i >= 0
			and j >= 0
			and i < NX
			and j < NZ
			and GREEN[buffer.readu8(mat, idx(i, j))] == true
			and buffer.readu8(grid.kind, idx(i, j)) ~= K_STEEP
	end
	local function y(i: number, j: number): number
		return grid.gy[idx(i, j) + 1] + LIFT
	end
	local function add(i: number, j: number, kind: string, extra: any?): boolean
		local x, z = cellCentre(i, j)
		if blocked(x, z, RADIUS[kind]) then
			return false
		end
		table.insert(spots, { x = x, z = z, y = y(i, j), kind = kind, extra = extra })
		return true
	end
	local function addAt(x: number, z: number, kind: string, extra: any?)
		local i, j = math.floor((x - X0) / CELL), math.floor((z - Z0) / CELL)
		if soft(i, j) and not blocked(x, z, RADIUS[kind]) then
			table.insert(spots, { x = x, z = z, y = y(i, j), kind = kind, extra = extra })
		end
	end
	for pi, p in parks do
		local R = p.ring
		local edge = R + 2
		for dj = -edge, edge do
			for di = -edge, edge do
				local i, j = p.i + di, p.j + dj
				if not soft(i, j) then
					continue
				end
				local k = idx(i, j)
				local r = math.sqrt(di * di + dj * dj)
				local cheb = math.max(math.abs(di), math.abs(dj))
				local spoke = math.abs(di) <= 0 or math.abs(dj) <= 0
				buffer.writeu8(claimed, k, pi)
				local m = buffer.readu8(mat, k)
				if m ~= M_LAWN or buffer.readu8(grid.plot, k) == 1 then
					continue
				end
				if r <= 2.3 then
					m = M_SOIL
				elseif r <= 3.4 or spoke or cheb == R then
					m = M_GRAVEL
				end
				buffer.writeu8(mat, k, m)
			end
		end
		add(p.i, p.j, "parkTree", { style = p.style })
		local flowers = if p.style == "rose" then "asterrose" else "aster"
		local px, pz = cellCentre(p.i, p.j)
		-- one ring of big rows and clumps round the tree, close enough that the blooms run together
		local ring = 6.2
		for a = 0, 7 do
			local ang = a * math.pi / 4 + pi * 0.37
			addAt(px + math.cos(ang) * ring, pz + math.sin(ang) * ring, "bed", {
				home = flowers,
				piece = if p.style == "rose" then "FlRose" elseif a % 2 == 0 then "FlRow" else "FlClumpA",
				yaw = ang + math.pi / 2,
				scale = 1.8,
			})
		end
		local h = R - 1
		for _, q in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
			for _, run in { { 1, 0 }, { 0, 1 } } do
				local cells = {}
				for t = 1, h do
					local di = if run[1] == 1 then q[1] * t else q[1] * h
					local dj = if run[2] == 1 then q[2] * t else q[2] * h
					local i, j = p.i + di, p.j + dj
					local k = idx(i, j)
					local cx, cz = cellCentre(i, j)
					if
						soft(i, j)
						and not blocked(cx, cz, RADIUS.hedge)
						and grid.dFoot[k + 1] >= 3
						and grid.dPaved[k + 1] >= 1.5
						and buffer.readu8(mat, k) ~= M_GRAVEL
					then
						table.insert(cells, { i, j })
					else
						if #cells > 0 then
							add(cells[1][1], cells[1][2], "hedge", { cells = cells })
						end
						cells = {}
					end
				end
				if #cells > 0 then
					add(cells[1][1], cells[1][2], "hedge", { cells = cells })
				end
			end
			local ci, cj = p.i + q[1] * math.ceil(h / 2), p.j + q[2] * math.ceil(h / 2)
			-- a corner bed in one colour per quarter: one big planting on a patch of soil
			if soft(ci, cj) then
				local homes = { "astergold", "astercream", "asternavy", "aster" }
				local quarter = (q[1] + 1) + (q[2] + 1) // 2 + 1
				local home = if p.style == "rose" then "asterrose" else homes[quarter]
				local pieces = if p.style == "rose"
					then { "FlRose", "FlRose", "FlRose", "FlRose" }
					elseif p.style == "botanic" then { "FlLily", "FlHead", "FlBuds", "FlRose" }
					else { "FlClumpB", "FlClumpA", "FlBuds", "FlClumpA" }
				if add(ci, cj, "bed", { home = home, piece = pieces[quarter], yaw = quarter, scale = 2.3 }) then
					buffer.writeu8(mat, idx(ci, cj), M_SOIL)
				end
			end
		end
	end
	-- street trees: one species per street, a steady rhythm, off the road and clear of every wall and door
	local taken: { Vector3 } = {}
	for _, s in spots do
		if s.kind == "parkTree" then
			table.insert(taken, Vector3.new(s.x, 0, s.z))
		end
	end
	local function free(x: number, z: number, r: number): boolean
		for _, t in taken do
			if (t.X - x) ^ 2 + (t.Z - z) ^ 2 < r * r then
				return false
			end
		end
		return true
	end
	for j = 0, NZ - 1 do
		for i = 0, NX - 1 do
			local k = idx(i, j)
			if
				buffer.readu8(mat, k) ~= M_LAWN
				or buffer.readu8(claimed, k) ~= 0
				or buffer.readu8(grid.kind, k) == K_STEEP
				or buffer.readu8(grid.plot, k) == 1
				or formalCell(grid, k)
			then
				continue
			end
			local dw, df = grid.dWalk[k + 1], grid.dFoot[k + 1]
			if dw >= 2 and dw < 3.2 and df >= 3.5 and grid.dLawn[k + 1] >= 1.9 then
				local x, z = cellCentre(i, j)
				if free(x, z, 44) and grid.inside(i, j) then
					local street = "street"
					for r = 2, 4 do
						for _, o in { { r, 0 }, { -r, 0 }, { 0, r }, { 0, -r } } do
							local n = grid.street[idx(math.clamp(i + o[1], 0, NX - 1), math.clamp(j + o[2], 0, NZ - 1))]
							if n then
								street = n
								break
							end
						end
						if street ~= "street" then
							break
						end
					end
					if add(i, j, "streetTree", { street = street }) then
						table.insert(taken, Vector3.new(x, 0, z))
					end
				end
			end
		end
	end
	-- orchard rows on the old garden plots
	local orchardCount = 0
	for j = 0, NZ - 1 do
		for i = 0, NX - 1 do
			local k = idx(i, j)
			if buffer.readu8(grid.plot, k) == 1 then
				local x, z = cellCentre(i, j)
				if
					(z - Z0) % 16 == 10
					and buffer.readu8(mat, k) == M_LAWN
					and buffer.readu8(grid.kind, k) ~= K_STEEP
				then
					buffer.writeu8(mat, k, M_SOIL)
					if
						(x - X0) % 16 == 10
						and grid.dFoot[k + 1] >= 2.5
						and grid.dPaved[k + 1] >= 2
						and free(x, z, 14)
						and orchardCount < 48
						and grid.inside(i, j)
						and add(i, j, "orchard")
					then
						orchardCount += 1
						table.insert(taken, Vector3.new(x, 0, z))
					end
				end
			end
		end
	end
	return spots
end

-- lawn is one green with broad soft patches of the second shade; the castle lawns are mown in wide stripes
local function lawnSlot(grid: Grid, i: number, j: number): number
	local x, z = cellCentre(i, j)
	local g = buffer.readu8(grid.garden, idx(i, j))
	local name = if g > 0 then Plan.areas[g].name else ""
	if name == "Royal Garden" then
		return if ((x + z) // 24) % 2 == 0 then SLOT.lawn else SLOT.lawn2
	elseif name == "Castle Lawn" then
		return if (x // 16) % 2 == 0 then SLOT.lawn else SLOT.lawn2
	end
	return if math.noise(x / 110, z / 110, 7.3) > 0.18 then SLOT.lawn2 else SLOT.lawn
end

-- writes the terrain layer in 64-cell tiles, leaving any terrain that is not Aster's own alone
local function paint(grid: Grid)
	local t = workspace.Terrain
	local mine: { [number]: boolean } = {}
	for _, s in SLOT do
		mine[s] = true
	end
	for tj = 0, NZ - 1, 64 do
		for ti = 0, NX - 1, 64 do
			local lo, hi = math.huge, -math.huge
			local i1, j1 = math.min(ti + 63, NX - 1), math.min(tj + 63, NZ - 1)
			for j = tj, j1 do
				for i = ti, i1 do
					local k = idx(i, j)
					if buffer.readu8(grid.mat, k) ~= M_NONE then
						local g = grid.gy[k + 1]
						lo, hi = math.min(lo, g), math.max(hi, g)
					end
				end
			end
			-- read the whole height of the isle so earlier builds' voxels on lower ledges are cleared too
			local y0 = if lo == math.huge then FLOOR_Y else math.min(FLOOR_Y, math.floor((lo - DEPTH) / 4) * 4)
			local y1 = if hi == -math.huge then CEIL_Y else math.max(CEIL_Y, math.ceil((hi + 4) / 4) * 4)
			local x0, z0 = X0 + ti * CELL, Z0 + tj * CELL
			local region =
				Region3.new(Vector3.new(x0, y0, z0), Vector3.new(X0 + (i1 + 1) * CELL, y1, Z0 + (j1 + 1) * CELL))
			local v = t:ReadVoxelChannels(region, 4, { "SolidMaterialIndex", "SolidOccupancy" }) :: any
			local mi, occ = v.SolidMaterialIndex, v.SolidOccupancy
			local sx, sy, sz = v.Size.X, v.Size.Y, v.Size.Z
			for x = 1, sx do
				for z = 1, sz do
					for yy = 1, sy do
						if mine[mi[x][yy][z]] then
							mi[x][yy][z] = 0
							occ[x][yy][z] = 0
						end
					end
					local k = idx(ti + x - 1, tj + z - 1)
					local m = buffer.readu8(grid.mat, k)
					if m ~= M_NONE then
						-- a voxel's surface renders half a voxel above its occupancy level
						local top = grid.gy[k + 1] + LIFT - 2
						local bottom = top - DEPTH
						local slot = if m == M_LAWN then lawnSlot(grid, ti + x - 1, tj + z - 1) else MAT_SLOT[m]
						for yy = 1, sy do
							local vy = y0 + (yy - 1) * 4
							if vy + 4 <= bottom or vy >= top then
								continue
							end
							local o = if vy + 4 <= top then 1 else math.max(0.15, (top - vy) / 4)
							if mi[x][yy][z] == 0 or mine[mi[x][yy][z]] then
								mi[x][yy][z] = slot
								occ[x][yy][z] = o
							end
						end
					end
				end
			end
			t:WriteVoxelChannels(region, 4, { SolidMaterialIndex = mi, SolidOccupancy = occ })
			task.wait()
		end
	end
end

local function hash(s: string): number
	local h = 0
	for c = 1, #s do
		h = (h * 31 + string.byte(s, c)) % 1000003
	end
	return h
end

local function cellHash(x: number, z: number): number
	return hash(string.format("%d,%d", math.floor(x), math.floor(z)))
end

-- which tree grows where: park oaks, a willow in the botanical garden, a cypress in the cloister garden, one species
-- per street (lime, plane or cypress, two cuts of each so neighbours differ), olive-like fruit trees in the orchards,
-- cypresses round the Royal Garden and clipped standards on the Castle Lawn
local STREET_SPECIES =
	{ { "AStreetLime", "AStreetLimeB", 0.85 }, { "APlane", "APlane", 0.72 }, { "ACypress", "ACypressB", 0.95 } }
local function species(kind: string, extra: any, x: number, z: number): (string, number)
	local h = cellHash(x, z)
	local ab = h % 2 == 0
	local jitter = 0.94 + (h % 13) / 100
	if kind == "parkTree" then
		local style = extra and extra.style or "green"
		if style == "botanic" then
			return "AWillow", 1.0
		elseif style == "rose" then
			return "ACypressB", 1.05
		end
		return if ab then "AParkOak" else "AParkOakB", 0.8 * jitter
	elseif kind == "streetTree" then
		local sp = STREET_SPECIES[hash(extra and extra.street or "street") % #STREET_SPECIES + 1]
		return if ab then sp[1] else sp[2], sp[3] * jitter
	elseif kind == "royal" then
		return if ab then "ACypress" else "ACypressB", jitter
	elseif kind == "castleLawn" then
		return "ATopiary", 1.25
	end
	return if ab then "AOrchard" else "AOrchardB", jitter
end
AsterGarden.species = species

-- the crown must not run into a building, and the trunk needs 3 clear studs round it at walking height
local function canopyClear(m: Model, over: OverlapParams): boolean
	local cf, size = Trees.crownBox(m)
	if cf and #workspace:GetPartBoundsInBox(cf :: CFrame, (size :: Vector3) * 0.85, over) > 0 then
		return false
	end
	local c = m.PrimaryPart :: BasePart
	local base = c.Position - Vector3.new(0, c.Size.X / 2, 0)
	local w = c.Size.Y + 6
	return #workspace:GetPartBoundsInBox(CFrame.new(base + Vector3.new(0, 7, 0)), Vector3.new(w, 8, w), over) == 0
end

-- one tree on the ground at at, shrunk step by step until its crown clears every wall; nil if it never fits
-- spreading trees keep their leaves above head height over a path (a park tree stands in its own bed, a little lower); where a full crown does not fit, a street gets a
-- narrow cypress instead of a stunted tree
local HEADROOM = 6.8
local NARROW = { ACypress = true, ACypressB = true, ATopiary = true, AOrchard = true, AOrchardB = true }
local function headroom(m: Model, at: Vector3): number
	local lo = math.huge
	for _, p in m:GetChildren() do
		if p:IsA("MeshPart") and string.sub(p.Name, 1, 6) == "Leaves" then
			lo = math.min(lo, p.Position.Y - p.Size.Y / 2)
		end
	end
	return lo - at.Y
end

local function grow(into: Instance, kind: string, extra: any, at: Vector3, rng: Random, over: OverlapParams): Model?
	local name, k = species(kind, extra, at.X, at.Z)
	local yaw = rng:NextNumber(0, math.pi * 2)
	local tries = { { name, k }, { name, k * 0.85 } }
	if kind == "parkTree" and name == "AParkOakB" then
		table.insert(tries, { "AParkOak", k })
		table.insert(tries, { "AParkOak", k * 0.85 })
	end
	if kind == "streetTree" or kind == "parkTree" then
		local alt = if cellHash(at.Z, at.X) % 2 == 0 then "ACypress" else "ACypressB"
		table.insert(tries, { alt, 0.95 })
		table.insert(tries, { alt, 0.78 })
	else
		table.insert(tries, { name, k * 0.7 })
	end
	for _, t in tries do
		local m = Trees.place(t[1], CFrame.new(at) * CFrame.Angles(0, yaw, 0), t[2], nil)
		m.Parent = into
		local need = if kind == "parkTree" then HEADROOM - 1.3 else HEADROOM
		if canopyClear(m, over) and (NARROW[t[1]] or headroom(m, at) >= need) then
			m:SetAttribute("AsterKind", kind)
			if extra and extra.street then
				m:SetAttribute("Street", extra.street)
			end
			if extra and extra.style then
				m:SetAttribute("Style", extra.style)
			end
			return m
		end
		m:Destroy()
	end
	return nil
end
AsterGarden.grow = grow

-- the real ground under a spot once the terrain is painted
local function surface(x: number, z: number, y: number, rays: RaycastParams): number
	local hit = workspace:Raycast(Vector3.new(x, y + 6, z), Vector3.new(0, -14, 0), rays)
	return if hit then hit.Position.Y else y
end

-- a clipped hedge: a row of overlapping leaf bushes over one plain collider the size of the hedge
local function floorRays(): RaycastParams
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Include
	local floor: { Instance } = { workspace.Terrain }
	for _, g in groundModels() do
		table.insert(floor, g)
	end
	rays.FilterDescendantsInstances = floor
	return rays
end

-- one clipped hedge mesh per stretch of about 8 studs, each a little taller or shorter so the row is lumpy
local function hedgeLeaves(
	model: Model,
	frame: CFrame,
	midY: number,
	heights: { number },
	n: number,
	len: number,
	seg: number,
	rng: Random
)
	for t = 1, n do
		local f = (t - 0.5) / n - 0.5
		local tall = rng:NextNumber(3.5, 4.1)
		local long = math.max(5, seg + 1.0)
		local piece = if t % 2 == 0 then "AHedgeB" else "AHedge"
		local flip = if rng:NextNumber() < 0.5 then math.pi else 0
		local at = frame
			* CFrame.new(rng:NextNumber(-0.08, 0.08), heights[t] - 0.35 - midY, f * (len - 1.6))
			* CFrame.Angles(0, math.pi / 2 + flip + rng:NextNumber(-0.03, 0.03), 0)
		local h = Trees.place(piece, at, Vector3.new(long / 8, tall / 3.6, rng:NextNumber(0.98, 1.08)), nil, false)
		for _, part in h:GetChildren() do
			part.Name = "HedgeLeaves_" .. part.Name
			part.Parent = model
		end
		h:Destroy()
	end
	local rel = table.create(n, "0")
	for t = 1, n do
		rel[t] = string.format("%.2f", heights[t] - midY)
	end
	model:SetAttribute("Heights", table.concat(rel, ","))
end
AsterGarden.hedgeLeaves = hedgeLeaves

local function hedgeLine(parent: Instance, x1: number, z1: number, x2: number, z2: number, base: number, rng: Random)
	local along = Vector3.new(x2 - x1, 0, z2 - z1)
	local len = along.Magnitude
	local dir = if len > 0.1 then along.Unit else Vector3.xAxis
	local n = math.max(1, math.ceil((len - 1) / 8.5))
	local seg = (len - 1.6) / n
	-- every bush sits on the ground under it, so the hedge follows a slope instead of sinking into it
	local rays = floorRays()
	local heights = table.create(n, base)
	local sum = 0
	for t = 1, n do
		local f = (t - 0.5) / n - 0.5
		-- hedgeLeaves lays bush t at local +Z, which runs against dir in the lookAt frame below
		local at = Vector3.new((x1 + x2) / 2, base, (z1 + z2) / 2) - dir * f * (len - 1.6)
		local hit = workspace:Raycast(at + Vector3.new(0, 8, 0), Vector3.new(0, -16, 0), rays)
		heights[t] = if hit then hit.Position.Y else base
		sum += heights[t]
	end
	local mid = Vector3.new((x1 + x2) / 2, sum / n + 1.5, (z1 + z2) / 2)
	local model = Instance.new("Model")
	model.Name = "Hedge"
	local p = Instance.new("Part")
	p.Name = "HedgeCollider"
	p.Anchored = true
	p.CanTouch = false
	p.Transparency = 1
	p.CastShadow = false
	p.Size = Vector3.new(2.6, 3.4, len - 0.6)
	p.CFrame = CFrame.lookAt(mid, mid + dir)
	p.Parent = model
	hedgeLeaves(model, p.CFrame, mid.Y, heights, n, len, seg, rng)
	model.PrimaryPart = p
	model.Parent = parent
end

local function hedge(parent: Instance, cells: { { number } }, grid: Grid, rng: Random)
	local a, b = cells[1], cells[#cells]
	local x1, z1 = cellCentre(a[1], a[2])
	local x2, z2 = cellCentre(b[1], b[2])
	local lowest = math.huge
	for _, c in cells do
		lowest = math.min(lowest, grid.gy[idx(c[1], c[2]) + 1])
	end
	local d = Vector3.new(x2 - x1, 0, z2 - z1)
	local u = if d.Magnitude > 0.1 then d.Unit * (CELL / 2) else Vector3.new(CELL / 2, 0, 0)
	hedgeLine(parent, x1 - u.X, z1 - u.Z, x2 + u.X, z2 + u.Z, lowest + LIFT, rng)
end

local STAT = { parkTree = "parkTrees", streetTree = "streetTrees", orchard = "orchard" }

local function plantOver(root: Instance): OverlapParams
	local skip: { Instance } = { workspace.Terrain, root }
	for _, g in groundModels() do
		table.insert(skip, g)
	end
	local over = OverlapParams.new()
	over.FilterType = Enum.RaycastFilterType.Exclude
	over.FilterDescendantsInstances = skip
	return over
end

local function plant(spots: { Spot }, grid: Grid, root: Instance): { [string]: number }
	local stats = { parkTrees = 0, streetTrees = 0, orchard = 0, hedges = 0, beds = 0, rejected = 0 }
	local trees = folder("Trees", root)
	local hedges = folder("Hedges", root)
	local beds = folder("Flowerbeds", root)
	local orchard = folder("Orchard", root)
	local over = plantOver(root)
	local rng = Random.new(19)
	local noGlow = { Glow = true, Glow2 = true }
	local rays = floorRays()
	for n, s in spots do
		local at = Vector3.new(s.x, surface(s.x, s.z, s.y, rays) - 0.2, s.z)
		if s.kind == "parkTree" or s.kind == "streetTree" or s.kind == "orchard" then
			local into = if s.kind == "orchard" then orchard else trees
			if grow(into, s.kind, s.extra, at, rng, over) then
				stats[STAT[s.kind]] += 1
			else
				stats.rejected += 1
			end
		elseif s.kind == "hedge" then
			hedge(hedges, s.extra.cells, grid, rng)
			stats.hedges += 1
		elseif s.kind == "bed" then
			local e = s.extra
			local sc = e.scale or 1.35
			Flora.place(
				e.piece,
				CFrame.new(at) * CFrame.Angles(0, e.yaw + rng:NextNumber(-0.3, 0.3), 0),
				sc,
				e.home,
				beds,
				rng,
				noGlow
			)
			stats.beds += 1
		end
		if n % 40 == 0 then
			task.wait()
		end
	end
	return stats
end

local CLOISTER = { x0 = -282, x1 = -128, z = -366 }
local CASTLE_LAWN = { x = 674, z = 118, sx = 30, sz = 44 }

-- formal planting on the lawn parts of two plan gardens: a parterre in the castle's Royal Garden (a ring of trees,
-- four hedged beds in one colour each, roses round the middle) and rose rows along the cathedral's Cloister Garden
local function formal(root: Instance, over: OverlapParams, rays: RaycastParams, rng: Random): { [string]: number }
	local stats = { trees = 0, beds = 0, hedges = 0 }
	local blocked = blockers()
	local trees = folder("Trees", root)
	local beds = folder("Flowerbeds", root)
	local hedges = folder("Hedges", root)
	local trunks = OverlapParams.new()
	trunks.FilterType = Enum.RaycastFilterType.Include
	trunks.FilterDescendantsInstances = { trees, folder("Orchard", root), hedges }
	local noGlow = { Glow = true, Glow2 = true }
	local bare = RaycastParams.new()
	bare.FilterType = Enum.RaycastFilterType.Include
	bare.FilterDescendantsInstances = groundModels()
	local function floorAt(x: number, z: number): number?
		local hit = workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -400, 0), rays)
		if not hit or classify(hit.Instance) == K_WALL then
			return nil
		end
		return hit.Position.Y
	end
	local function clear(x: number, y: number, z: number, r: number): boolean
		local box = CFrame.new(x, y + 2.5, z)
		local size = Vector3.new(r * 2, 4, r * 2)
		return not blocked(x, z, r)
			and #workspace:GetPartBoundsInBox(box, size, over) == 0
			and #workspace:GetPartBoundsInBox(box, size, trunks) == 0
	end
	local function flower(piece: string, home: string, x: number, z: number, yaw: number, sc: number, base: number?)
		local y = floorAt(x, z)
		if y and base then
			y = math.max(y, base)
		end
		if y and clear(x, y, z, 1.2) then
			Flora.place(piece, CFrame.new(x, y - 0.1, z) * CFrame.Angles(0, yaw, 0), sc, home, beds, rng, noGlow)
			stats.beds += 1
		end
	end
	local function hedgeRun(x1: number, z1: number, x2: number, z2: number)
		local y = floorAt((x1 + x2) / 2, (z1 + z2) / 2)
		if y then
			hedgeLine(hedges, x1, z1, x2, z2, y, rng)
			stats.hedges += 1
		end
	end
	local R = ROYAL
	for _, side in { -1, 1 } do
		for t = 0, 6 do
			local x, z = R.x - 84 + t * 28, R.z + side * (R.sz - 8)
			local y = floorAt(x, z)
			if y and clear(x, y, z, 3) then
				if grow(trees, "royal", nil, Vector3.new(x, y - 0.2, z), rng, over) then
					stats.trees += 1
				end
			end
		end
	end
	local colours = { "astergold", "astercream", "asternavy", "aster" }
	local n = 0
	for _, qx in { -1, 1 } do
		for _, qz in { -1, 1 } do
			n += 1
			local x0, x1 = R.x + qx * 10, R.x + qx * 62
			local z0, z1 = R.z + qz * 10, R.z + qz * 38
			local lo, hi = math.min(x0, x1), math.max(x0, x1)
			local zlo, zhi = math.min(z0, z1), math.max(z0, z1)
			hedgeRun(lo, zlo, hi, zlo)
			hedgeRun(lo, zhi, hi, zhi)
			hedgeRun(lo, zlo + 2.6, lo, zhi - 2.6)
			hedgeRun(hi, zlo + 2.6, hi, zhi - 2.6)
			-- the bed follows the slope of the floor under it: a plane through its four corners
			local cx, cz = (lo + hi) / 2, (zlo + zhi) / 2
			local h: { number } = {}
			for _, c in { { lo + 2, zlo + 2 }, { hi - 2, zlo + 2 }, { lo + 2, zhi - 2 }, { hi - 2, zhi - 2 } } do
				local hit = workspace:Raycast(Vector3.new(c[1], 400, c[2]), Vector3.new(0, -400, 0), bare)
				if hit then
					table.insert(h, hit.Position.Y)
				end
			end
			if #h == 4 then
				local y = (h[1] + h[2] + h[3] + h[4]) / 4
				local sx = ((h[2] + h[4]) - (h[1] + h[3])) / 2 / (hi - lo - 4)
				local sz = ((h[3] + h[4]) - (h[1] + h[2])) / 2 / (zhi - zlo - 4)
				local up = Vector3.new(-sx, 1, -sz).Unit
				local soil = Instance.new("Part")
				soil.Name = "BedSoil"
				soil.Anchored = true
				soil.CanCollide = false
				soil.CanQuery = false
				soil.CanTouch = false
				soil.Material = Enum.Material.Ground
				soil.Color = SOIL
				soil.Size = Vector3.new(hi - lo - 2.4, 1.2, zhi - zlo - 2.4)
				soil.CFrame = CFrame.fromMatrix(Vector3.new(cx, y - 0.15, cz), Vector3.new(1, sx, 0).Unit, up)
				soil.Parent = beds
				-- three rows of big low clumps per bed, close enough that the blooms read as one massed planting
				for row = 1, 3 do
					local z = zlo + row * (zhi - zlo) / 4
					for x = lo + 5 + (row % 2) * 2.5, hi - 4, 6.4 do
						local top = y + 0.45 + sx * (x - cx) + sz * (z - cz)
						flower("FlClumpB", colours[n], x, z, rng:NextNumber(0, math.pi * 2), 2.7, top)
					end
				end
			end
		end
	end
	for a = 0, 5 do
		local ang = a * math.pi / 3
		flower("FlRose", "asterrose", R.x + math.cos(ang) * 5, R.z + math.sin(ang) * 5, ang, 1.8)
	end
	local L = CASTLE_LAWN
	for _, q in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
		local x, z = L.x + q[1] * (L.sx - 9), L.z + q[2] * (L.sz - 10)
		local y = floorAt(x, z)
		if y and clear(x, y, z, 3) then
			if grow(trees, "castleLawn", nil, Vector3.new(x, y - 0.2, z), rng, over) then
				stats.trees += 1
			end
		end
	end
	for a = 0, 7 do
		local ang = a * math.pi / 4
		local ring = if a % 2 == 0 then 4.5 else 6.5
		flower(
			if a % 2 == 0 then "FlClumpA" else "FlRow",
			if a % 2 == 0 then "astergold" else "asternavy",
			L.x + math.cos(ang) * ring,
			L.z + math.sin(ang) * ring,
			ang + math.pi / 2,
			1.8
		)
	end
	local C = CLOISTER
	for _, dz in { -5, 5 } do
		for x = C.x0, C.x1, 5.4 do
			if (x - C.x0) % 32 < 26 then
				flower("FlRose", "asterrose", x, C.z + dz, rng:NextNumber(0, math.pi * 2), 1.75)
			end
		end
	end
	return stats
end

-- swaps the planted trees and hedges for the tree kit in place, without repainting the ground: each old tree's kind
-- is read from its attributes or, for the first kit, from where it stands (orchard folder, the castle gardens, the
-- flower ring of a park green, otherwise the nearest street). The old folders go to a new HomelandOld backup.
-- from names a HomelandOld backup to plant from instead (the live planting is then thrown away, not backed up again)
function AsterGarden.replant(from: string?): { [string]: any }
	local root = workspace:FindFirstChild("AsterGarden")
	assert(root, "no AsterGarden")
	local old = folder("HomelandOld", ServerStorage)
	if from then
		local src = old:FindFirstChild(from)
		assert(src, "no backup " .. from)
		for _, n in { "Trees", "Orchard", "Hedges" } do
			local live = root:FindFirstChild(n)
			if live then
				live:Destroy()
			end
		end
		local tmp = Instance.new("Folder")
		tmp.Name = "BuildTmpGreen"
		for _, n in { "Trees", "Orchard", "Hedges" } do
			local f = src:FindFirstChild(n)
			if f then
				f:Clone().Parent = tmp
			end
		end
		local stats = AsterGarden.replantFrom(
			root,
			tmp:FindFirstChild("Trees"),
			tmp:FindFirstChild("Orchard"),
			tmp:FindFirstChild("Hedges")
		)
		tmp:Destroy()
		stats.backup = from
		return stats
	end
	local n = 1
	while old:FindFirstChild("AsterTreesV" .. n) do
		n += 1
	end
	local bk = Instance.new("Folder")
	bk.Name = "AsterTreesV" .. n
	local srcTrees, srcOrchard, srcHedges =
		root:FindFirstChild("Trees"), root:FindFirstChild("Orchard"), root:FindFirstChild("Hedges")
	for _, f in { srcTrees, srcOrchard, srcHedges } do
		if f then
			f.Parent = bk
		end
	end
	bk.Parent = old
	local stats = AsterGarden.replantFrom(root, srcTrees, srcOrchard, srcHedges)
	stats.backup = bk.Name
	return stats
end

function AsterGarden.replantFrom(
	root: Instance,
	srcTrees: Instance?,
	srcOrchard: Instance?,
	srcHedges: Instance?
): { [string]: any }
	local stats: { [string]: any } =
		{ parkTrees = 0, streetTrees = 0, orchard = 0, royal = 0, castleLawn = 0, hedges = 0, rejected = 0 }
	local beds = root:FindFirstChild("Flowerbeds")
	local blooms: { { any } } = {}
	for _, b in (if beds then beds:GetChildren() else {}) do
		if b:IsA("Model") then
			table.insert(blooms, { b:GetPivot().Position, b.Name })
		end
	end
	local function near(at: Vector3, r: number, test: (string) -> boolean): number
		local c = 0
		for _, b in blooms do
			local d = b[1] - at
			if Vector3.new(d.X, 0, d.Z).Magnitude < r and test(b[2]) then
				c += 1
			end
		end
		return c
	end
	local function street(x: number, z: number): string
		local best, bd = "street", math.huge
		for _, st in Plan.streets do
			for i = 1, #st.pts - 1 do
				local a, c = st.pts[i], st.pts[i + 1]
				local d = segDist(x, z, { a[1], a[2], c[1], c[2] })
				if d < bd then
					best, bd = st.name, d
				end
			end
		end
		return best
	end
	local trees = folder("Trees", root)
	local orchard = folder("Orchard", root)
	local hedges = folder("Hedges", root)
	local over = plantOver(root)
	local rng = Random.new(19)
	local count = 0
	for _, f in { srcTrees, srcOrchard } do
		for _, m in (if f then f:GetChildren() else {}) do
			local c = m:IsA("Model") and (m.PrimaryPart or m:FindFirstChild("TrunkCollider")) :: BasePart?
			if not c then
				continue
			end
			local at = c.Position - Vector3.new(0, c.Size.X / 2, 0)
			local kind: string = m:GetAttribute("AsterKind") or ""
			local extra: { [string]: any } = { street = m:GetAttribute("Street"), style = m:GetAttribute("Style") }
			if kind == "" then
				if f == srcOrchard then
					kind = "orchard"
				elseif math.abs(at.X - ROYAL.x) < ROYAL.sx + 10 and math.abs(at.Z - ROYAL.z) < ROYAL.sz + 2 then
					kind = "royal"
				elseif
					math.abs(at.X - CASTLE_LAWN.x) < CASTLE_LAWN.sx + 2
					and math.abs(at.Z - CASTLE_LAWN.z) < CASTLE_LAWN.sz + 2
				then
					kind = "castleLawn"
				elseif near(at, 9, function()
					return true
				end) >= 3 then
					kind = "parkTree"
					if near(at, 9, function(nm)
						return nm == "FloraRose"
					end) >= 3 then
						extra.style = "rose"
					elseif
						near(at, 20, function(nm)
							return nm == "FloraLily" or nm == "FloraHead"
						end) > 0
					then
						extra.style = "botanic"
					else
						extra.style = "green"
					end
				else
					kind = "streetTree"
					extra.street = street(at.X, at.Z)
				end
			end
			if grow(if kind == "orchard" then orchard else trees, kind, extra, at, rng, over) then
				local key = STAT[kind] or kind
				stats[key] += 1
			else
				stats.rejected += 1
			end
			count += 1
			if count % 20 == 0 then
				task.wait()
			end
		end
	end
	for _, h in (if srcHedges then srcHedges:GetChildren() else {}) do
		local col = h:FindFirstChild("HedgeCollider") :: BasePart?
		if not (h:IsA("Model") and col) then
			continue
		end
		local heights = {}
		local saved = h:GetAttribute("Heights")
		if type(saved) == "string" then
			for v in string.gmatch(saved, "[^,]+") do
				table.insert(heights, tonumber(v) :: number)
			end
		else
			local leaves = {}
			for _, l in h:GetChildren() do
				if l:IsA("BasePart") and l ~= col then
					table.insert(leaves, l)
				end
			end
			table.sort(leaves, function(a, b)
				return col.CFrame:PointToObjectSpace(a.Position).Z < col.CFrame:PointToObjectSpace(b.Position).Z
			end)
			for t, l in leaves do
				heights[t] = col.CFrame:PointToObjectSpace(l.Position).Y - l.Size.Y / 2 + 0.4
			end
		end
		if #heights == 0 then
			continue
		end
		local len = col.Size.Z + 0.6
		local model = Instance.new("Model")
		model.Name = "Hedge"
		local p = col:Clone()
		p.Parent = model
		hedgeLeaves(model, p.CFrame, 0, heights, #heights, len, (len - 1.6) / #heights, rng)
		model.PrimaryPart = p
		model.Parent = hedges
		stats.hedges += 1
		if stats.hedges % 20 == 0 then
			task.wait()
		end
	end
	stats.parts = AsterGarden.parts(root)
	return stats
end

function AsterGarden.parts(root: Instance?): number
	local n = 0
	if root then
		for _, d in root:GetDescendants() do
			if d:IsA("BasePart") then
				n += 1
			end
		end
	end
	return n
end

function AsterGarden.build(): { [string]: any }
	local report: { [string]: any } = {}
	report.backup = AsterGarden.backup()
	AsterGarden.slots()
	local old = workspace:FindFirstChild("AsterGarden")
	if old then
		old:Destroy()
	end
	local grid = AsterGarden.scan()
	insideMap(grid)
	ground(grid)
	local parks = findParks(grid)
	report.parks = #parks
	local spots = layout(grid, parks)
	paint(grid)
	-- the repaint raises ground over the laid street stone; put the corridors back under it before planting
	if workspace:FindFirstChild("AsterPaving") then
		local Paving = require(script.Parent.AsterPaving) :: any
		report.corridors = Paving.lowerCorridors()
	end
	-- freshly written voxels take a moment to reach the physics world; planting raycasts the new ground
	task.wait(3)
	local root = Instance.new("Model")
	root.Name = "AsterGarden"
	root.Parent = workspace
	report.planted = plant(spots, grid, root)
	report.formal = formal(root, plantOver(root), floorRays(), Random.new(23))
	-- knee-high blooms add nothing to the shadow map but hundreds of casters
	local beds = root:FindFirstChild("Flowerbeds")
	if beds then
		for _, d in beds:GetDescendants() do
			if d:IsA("BasePart") then
				d.CastShadow = false
				-- leaf texture on the stems and leaves so beds do not read as flat plastic up close
				if d.Name == "Green" and d.Material == Enum.Material.SmoothPlastic then
					d.Material = Enum.Material.LeafyGrass
				end
			end
		end
	end
	report.parts = AsterGarden.parts(root)
	local counts = {}
	for k = 0, NX * NZ - 1 do
		local m = buffer.readu8(grid.mat, k)
		counts[m] = (counts[m] or 0) + 1
	end
	report.cells = counts
	return report
end

return AsterGarden
