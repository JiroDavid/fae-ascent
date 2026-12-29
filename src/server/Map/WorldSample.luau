--!strict
-- Samples the built place into the rows that shared/Data/WorldGrid keeps, and checks that those are still true.
-- To renew them after the terrain or the floors change: docs/WORLDGRID.md
local Players = game:GetService("Players")

local WorldSample = {}

local CELL = 16
-- the box around each island: x from, x to, z from, z to. Widen one when its island grows past it
WorldSample.BOXES = {
	Aster = { -1800, 1400, -660, 716 },
	Elderwood = { -6888, -4168, -1336, 1336 },
	Forge = { 436, 4116, -6348, -2796 },
	Moonmere = { 524, 3964, 2876, 5820 },
} :: { [string]: { number } }

local ROCK, PATH, ROOF, TREE, WATER = 1, 2, 3, 4, 5
-- what is walked on, by the folder in Workspace or the one inside it. Anything else is a roof or a tree over the ground
local GROUND: { [string]: number } = {
	AsterIsle = ROCK,
	Cliffs = ROCK,
	Rocks = ROCK,
	Mountain = ROCK,
	Flanks = ROCK,
	Meadow = ROCK,
	Setting = ROCK,
	Crystals = ROCK,
	Slag = ROCK,
	Shore = ROCK,
	AsterPaving = PATH,
	AsterFoundation = PATH,
	AsterPlaza = PATH,
	AsterSquares = PATH,
	AsterDenseGround = PATH,
	AsterDocks = PATH,
	AsterBarracksYard = PATH,
	ElderwoodDock = PATH,
	ElderwoodDockRoute = PATH,
	ForgeDock = PATH,
	Stairs = PATH,
	Stair = PATH,
	Bridges = PATH,
	Carve = PATH,
	GroundDressing = PATH,
	Quay = PATH,
	Piers = PATH,
	Structure = PATH,
	Water = PATH,
	Waterside = PATH,
	Canals = PATH,
	Walls = PATH,
}
local TREES: { [string]: boolean } = {
	Trees = true,
	Canopy = true,
	Tree = true,
	Flora = true,
	Greenery = true,
	LeafDensity = true,
	CanopyBridges = true,
	AsterGarden = true,
	AsterGreen = true,
	AsterDenseGreen = true,
	AsterDoorPlants = true,
}

local function kindOf(part: Instance): (number, boolean)
	local top = part
	while top.Parent and top.Parent ~= workspace and (top.Parent :: Instance).Parent ~= workspace do
		top = top.Parent :: Instance
	end
	local folder = if top.Parent and top.Parent ~= workspace then (top.Parent :: Instance).Name else top.Name
	local ground = GROUND[folder] or GROUND[top.Name]
	if ground then
		return ground, true
	end
	return if TREES[folder] or TREES[top.Name] then TREE else ROOF, false
end

local function passing(): { Instance }
	local out: { Instance } = {}
	for _, name in { "Ferry", "Npcs", "Mobs", "GatherNodes" } do
		local found = workspace:FindFirstChild(name)
		if found then
			table.insert(out, found)
		end
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(out, player.Character)
		end
	end
	return out
end

-- the packed cell at a point: kind * 1240 + (height + 20) * 2, nil for open sea
function WorldSample.cell(x: number, z: number): number?
	local params = RaycastParams.new()
	params.RespectCanCollide = true
	-- boats and people are not part of the place
	params.FilterDescendantsInstances = passing()
	local kind: number?, height: number? = nil, nil
	for _ = 1, 14 do
		local hit = workspace:Raycast(Vector3.new(x, 900, z), Vector3.new(0, -1000, 0), params)
		if not hit then
			break
		end
		local y = hit.Position.Y
		if hit.Instance:IsA("Terrain") then
			if hit.Material ~= Enum.Material.Water then
				kind, height = kind or (if hit.Normal.Y < 0.72 then ROCK else 0), y
			elseif kind and kind ~= TREE then
				height = y
			elseif y > 1.5 then
				kind, height = WATER, y
			end
			break
		end
		local found, ground = kindOf(hit.Instance)
		kind = kind or found
		if ground then
			height = y
			break
		end
		params:AddToFilter(hit.Instance)
	end
	if not (kind and height) then
		return nil
	end
	return kind * 1240 + math.clamp(math.floor((height + 20) * 2 + 0.5), 0, 1239)
end

local function digit(value: number): string
	local byte = 35 + value
	-- no backslash inside the strings
	return string.char(if byte >= 92 then byte + 1 else byte)
end

-- one island as text: a head line, then its rows from north to south
function WorldSample.dump(island: string): string
	local box = WorldSample.BOXES[island]
	local lines = {}
	local width = 0
	for z = box[3] + CELL / 2, box[4] + CELL / 2, CELL do
		local row, sea = {}, 0
		local function flush()
			while sea > 0 do
				local run = math.min(sea, 90)
				table.insert(row, "~" .. digit(run - 1))
				sea -= run
			end
		end
		width = 0
		for x = box[1] + CELL / 2, box[2] + CELL / 2, CELL do
			width += 1
			local value = WorldSample.cell(x, z)
			if value then
				flush()
				table.insert(row, digit(value // 90) .. digit(value % 90))
			else
				sea += 1
			end
		end
		flush()
		table.insert(lines, table.concat(row))
		if #lines % 6 == 0 then
			task.wait()
		end
	end
	return `@@{island} {box[1] + CELL / 2} {box[3] + CELL / 2} {width}\n{table.concat(lines, "\n")}\n@@end`
end

-- compares every `skip`th cell with what WorldMap answers. Returns the share that is off per island, and the points
-- where land stands outside every box
function WorldSample.check(WorldMap: any, skip: number?): ({ [string]: number }, { Vector3 })
	local step = CELL * (skip or 8)
	local stale: { [string]: number } = {}
	for island, box in WorldSample.BOXES do
		local seen, off = 0, 0
		for z = box[3] + CELL / 2, box[4] + CELL / 2, step do
			for x = box[1] + CELL / 2, box[2] + CELL / 2, step do
				local value = WorldSample.cell(x, z)
				local height = if value then value % 1240 / 2 - 20 else 0
				seen += 1
				if (value == nil) ~= (WorldMap.kind(x, z) == "sea") or math.abs(height - WorldMap.height(x, z)) > 2 then
					off += 1
				end
			end
			task.wait()
		end
		stale[island] = off / seen
	end
	local strays = {}
	for z = -7000, 7000, 250 do
		for x = -7000, 7000, 250 do
			if not WorldMap.island(x, z) and WorldSample.cell(x, z) then
				table.insert(strays, Vector3.new(x, 0, z))
			end
		end
		task.wait()
	end
	return stale, strays
end

-- a server started from Studio says so in the Output when the sample no longer fits the place
function WorldSample.warn(WorldMap: any)
	if not workspace:FindFirstChild("AsterIsle") then
		return
	end
	local stale, strays = WorldSample.check(WorldMap)
	for island, share in stale do
		if share > 0.02 then
			warn(
				`WorldGrid/{island} is stale: {math.round(share * 100)}% of the ground has moved. See docs/WORLDGRID.md`
			)
		end
	end
	if #strays > 0 then
		warn(`WorldGrid: land outside every sampled box, first at {strays[1]}. Widen WorldSample.BOXES`)
	end
end

return WorldSample
