-- runs in Studio, Edit mode, through tools/mapchart.luau. It only reads: what the ground is every 8 studs, and where the
-- trees and houses stand
local CELL = 8
local BOXES = {
	Aster = { -1800, 1400, -660, 716 },
	Elderwood = { -6888, -4168, -1336, 1336 },
	Forge = { 436, 4116, -6348, -2796 },
	Moonmere = { 524, 3964, 2876, 5820 },
}
local box = BOXES[ISLAND]

-- streets are painted into the terrain
local MATERIAL = {
	Cobblestone = "p",
	Brick = "p",
	Pavement = "p",
	Asphalt = "p",
	-- beaches and bare earth
	Ground = "s",
	Mud = "p",
	WoodPlanks = "p",
	Grass = "g",
	LeafyGrass = "m",
	Basalt = "g",
	Sand = "s",
	Rock = "r",
	Slate = "r",
	Limestone = "r",
	Sandstone = "r",
	CrackedLava = "l",
	Water = "w",
}
-- what is built and walked on, by the folder it is in
local PAVED = {
	AsterPaving = true,
	AsterFoundation = true,
	AsterPlaza = true,
	AsterSquares = true,
	AsterDenseGround = true,
	AsterDocks = true,
	AsterBarracksYard = true,
	Stairs = true,
	Stair = true,
	Bridges = true,
	Carve = true,
	Apron = true,
	Quay = true,
	Piers = true,
	Structure = true,
}
local BARE = { AsterIsle = true }

local ground, kindOf = { workspace.Terrain }, {}
local trees, houses = {}, {}
local function near(at)
	return at.X > box[1] and at.X < box[2] and at.Z > box[3] and at.Z < box[4]
end

local CROWNS = {
	Pine = 1,
	Fir = 1,
	Cypress = 1,
	Sakura = 2,
	Ember = 3,
	Dead = 4,
}
local function crown(model)
	local cf, size = model:GetBoundingBox()
	if not near(cf.Position) then
		return
	end
	-- some meshes lie on their side, so the height is whichever axis points up
	local a, b = size.X, size.Z
	if math.abs(cf.RightVector.Y) > 0.7 then
		a, b = size.Y, size.Z
	elseif math.abs(cf.LookVector.Y) > 0.7 then
		a, b = size.X, size.Y
	end
	local r = (a + b) / 4 * 0.92
	if r < 2.5 then
		return
	end
	local kind = 0
	for word, k in CROWNS do
		if string.find(model.Name, word) then
			kind = k
		end
	end
	table.insert(trees, { cf.X, cf.Z, math.min(r, 89), if string.find(model.Name, "Giant") then 5 else kind })
end

local function house(model, great)
	local cf, size = model:GetBoundingBox()
	local _, yaw = cf:ToOrientation()
	if near(cf.Position) and math.min(size.X, size.Z) > 7 then
		table.insert(houses, { cf.X, cf.Z, size.X * 0.92, size.Z * 0.92, -math.deg(yaw), if great then 1 else 0 })
	end
end

-- Aster's roofs are baked with their turn in the mesh, so the outline is felt out with rays
local function roof(part)
	if not near(part.Position) or math.min(part.Size.X, part.Size.Z) < 7 then
		return
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { part }
	local points = {}
	local step = math.max(1.5, math.max(part.Size.X, part.Size.Z) / 24)
	for x = -part.Size.X / 2, part.Size.X / 2, step do
		for z = -part.Size.Z / 2, part.Size.Z / 2, step do
			local from = part.Position + Vector3.new(x, part.Size.Y, z)
			if workspace:Raycast(from, Vector3.new(0, -part.Size.Y * 2, 0), params) then
				table.insert(points, Vector2.new(from.X, from.Z))
			end
		end
	end
	if #points < 6 then
		return
	end
	local best, area = nil, math.huge
	for degrees = 0, 85, 5 do
		local c, s = math.cos(math.rad(degrees)), math.sin(math.rad(degrees))
		local u0, u1, v0, v1 = math.huge, -math.huge, math.huge, -math.huge
		for _, p in points do
			local u, v = p.X * c + p.Y * s, p.Y * c - p.X * s
			u0, u1, v0, v1 = math.min(u0, u), math.max(u1, u), math.min(v0, v), math.max(v1, v)
		end
		if (u1 - u0) * (v1 - v0) < area then
			area = (u1 - u0) * (v1 - v0)
			local u, v = (u0 + u1) / 2, (v0 + v1) / 2
			best = { u * c - v * s, v * c + u * s, u1 - u0 + step, v1 - v0 + step, degrees, 0 }
		end
	end
	table.insert(houses, best)
end

local GREAT =
	{ FHall = true, FGate = true, FFoundry = true, FMonument = true, EHall = true, EBellTower = true, Tower = true }
local function visit(folder, depth)
	for _, child in folder:GetChildren() do
		local name = child.Name
		if PAVED[name] or BARE[name] then
			table.insert(ground, child)
			kindOf[child] = if PAVED[name] then "p" else "r"
		end
		if child:IsA("Folder") or (depth == 0 and child:IsA("Model")) then
			if
				name == "Trees"
				or name == "GrownTrees"
				or name == "Orchard"
				or name == "Mountain"
				or name == "Meadow"
				or name == "Flanks"
			then
				for _, model in child:GetChildren() do
					local n = model.Name
					if
						model:IsA("Model")
						and (
							name == "Trees"
							or name == "GrownTrees"
							or name == "Orchard"
							or string.find(n, "Pine")
							or string.find(n, "Oak")
							or string.find(n, "Sakura")
							or string.find(n, "Tree")
						)
					then
						crown(model)
					end
				end
			elseif name == "Canopy" then
				for _, model in child:GetChildren() do
					if model.Name == "EGiant" or string.find(model.Name, "_Giant%d") then
						crown(model)
					end
				end
			elseif name == "Houses" or name == "Buildings" or name == "Landmarks" or name == "ForgeCity" then
				for _, model in child:GetChildren() do
					local n = model.Name
					if
						model:IsA("Model")
						and not (
							string.find(n, "EGreat")
							or string.find(n, "Shrine")
							or string.find(n, "Aqueduct")
							or n == "Bridge"
						)
					then
						house(model, name == "Landmarks" and GREAT[n])
					end
				end
			elseif string.sub(name, 1, 5) == "Aster" then
				for _, part in child:GetChildren() do
					if part:IsA("BasePart") and string.find(part.Name, "Roof") then
						roof(part)
					end
				end
				visit(child, depth + 1)
			elseif depth < 3 then
				visit(child, depth + 1)
			end
		end
	end
end
visit(workspace, 0)

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = ground

local function kindAt(x, z)
	local hit = workspace:Raycast(Vector3.new(x, 900, z), Vector3.new(0, -1000, 0), params)
	if not hit then
		return "~"
	end
	if hit.Instance:IsA("Terrain") then
		if hit.Material == Enum.Material.Water then
			return if hit.Position.Y > 1.5 then "w" else "~"
		end
		local kind = MATERIAL[hit.Material.Name] or "g"
		return if hit.Normal.Y < 0.72 and kind ~= "l" then "r" else kind
	end
	local at = hit.Instance
	while at and not kindOf[at] do
		at = at.Parent
	end
	local kind = at and kindOf[at] or "p"
	if kind == "r" and hit.Normal.Y > 0.8 and hit.Material == Enum.Material.Grass then
		return "g"
	end
	return kind
end

local function digit(value)
	local byte = 35 + value
	return string.char(if byte >= 92 then byte + 1 else byte)
end
local function two(value)
	value = math.clamp(math.floor(value + 0.5), 0, 8099)
	return digit(value // 90) .. digit(value % 90)
end

local lines = {}
for z = box[3] + CELL / 2, box[4], CELL do
	local row, kind, run = {}, nil, 0
	for x = box[1] + CELL / 2, box[2], CELL do
		local here = kindAt(x, z)
		if here ~= kind or run == 90 then
			if kind then
				table.insert(row, kind .. digit(run - 1))
			end
			kind, run = here, 0
		end
		run += 1
	end
	table.insert(row, kind .. digit(run - 1))
	table.insert(lines, table.concat(row))
	if #lines % 8 == 0 then
		task.wait()
	end
end

local function pack(list, write)
	table.sort(list, function(a, b)
		return if a[1] == b[1] then a[2] < b[2] else a[1] < b[1]
	end)
	local out, row = {}, {}
	for i, item in list do
		table.insert(row, write(item))
		if #row == 20 or i == #list then
			table.insert(out, table.concat(row))
			row = {}
		end
	end
	return table.concat(out, "\n")
end
local woods = pack(trees, function(t)
	return two((t[1] - box[1]) * 2) .. two((t[2] - box[3]) * 2) .. digit(math.floor(t[3] + 0.5)) .. digit(t[4])
end)
local roofs = pack(houses, function(h)
	return two((h[1] - box[1]) * 2)
		.. two((h[2] - box[3]) * 2)
		.. digit(math.clamp(math.floor(h[3] / 2 + 0.5), 1, 89))
		.. digit(math.clamp(math.floor(h[4] / 2 + 0.5), 1, 89))
		.. digit(math.floor(h[5] / 2 + 0.5) % 90)
		.. digit(h[6])
end)
local text =
	`@@{ISLAND} {box[1]} {box[3]} {math.ceil((box[2] - box[1]) / CELL)}\n{table.concat(lines, "\n")}\n@@trees {#trees}\n{woods}\n@@houses {#houses}\n{roofs}\n@@end`
-- the Studio tool only saves an answer to a file when it is long
return text .. string.rep(" ", math.max(0, 90000 - #text))
