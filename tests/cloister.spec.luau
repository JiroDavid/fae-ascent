-- Map/CloisterHome run outside Studio on lune's instances: what it costs, that nobody appears inside something, and
-- that one can walk in from the area's edge. The terrain is the map's own, levelled by Rules/CloisterGround
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Site = require("../src/shared/Data/CloisterSite")
local Ground = require("../src/shared/Rules/CloisterGround")
local HomeLife = require("../src/shared/Data/HomeLife")
local MapLayout = require("../src/shared/Data/MapLayout")
local WorldMap = require("../src/shared/Data/WorldMap")

local function load(path: string, environment: { [string]: any })
	return luau.load(fs.readFile(path), { debugName = path, environment = environment })()
end
local Warden = load("src/shared/Data/WardenSample.luau", {})
local TollKit = load("src/shared/Data/TollKit.luau", { Vector3 = roblox.Vector3 })

local function build()
	local stash = roblox.Instance.new("Folder")
	local function note(meshes)
		for _, info in meshes do
			local part = roblox.Instance.new("MeshPart")
			part.Name, part.Parent = info.name, stash
		end
	end
	for _, piece in Warden.pieces do
		note(piece)
	end
	for _, piece in Warden.crowns.pieces do
		note(piece)
	end
	local root = roblox.Instance.new("Folder")
	local modules = {
		CloisterSite = Site,
		TollKit = TollKit,
		CloisterGround = Ground,
		WardenSample = Warden,
		RedrootSample = { model = 0, pieces = {} },
		Crowns = require("../src/shared/Rules/Crowns"),
		ArenaData = { middles = {} },
	}
	local function named()
		local node = {}
		function node.WaitForChild(_, name)
			return if modules[name] then name else named()
		end
		return setmetatable(node, {
			__index = function(_, name)
				return if modules[name] then name else named()
			end,
		})
	end
	local services = {
		ReplicatedStorage = named(),
		ServerStorage = {
			FindFirstChild = function(_, name)
				return if name == "WardenKit" then stash else nil
			end,
		},
		CollectionService = { AddTag = function() end },
		InsertService = {},
	}
	local environment: { [string]: any } = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = { ArenaData = "ArenaData", InfectedBuild = "InfectedBuild" } },
		require = function(name)
			return modules[name]
		end,
		workspace = {
			Terrain = {
				ReadVoxels = function()
					return {}, {}
				end,
				WriteVoxels = function() end,
			},
			FindFirstChild = function()
				return nil
			end,
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Region3 = {
			new = function()
				local region = { CFrame = roblox.CFrame.new(), Size = roblox.Vector3.zero }
				function region.ExpandToGrid()
					return region
				end
				return region
			end,
		},
		Instance = roblox.Instance,
		CFrame = roblox.CFrame,
		Vector3 = roblox.Vector3,
		Color3 = roblox.Color3,
		Enum = roblox.Enum,
	}
	modules.InfectedBuild = load("src/server/Map/InfectedBuild.luau", environment)
	local source = fs.readFile("src/server/Map/CloisterHome.luau")
	source = source:gsub("folder%.Parent = workspace\n", "folder.Parent = ROOT\n")
	source = source:gsub('or not workspace:FindFirstChild%("ElderVibe"%)', "")
	environment.ROOT = root
	local CloisterHome = luau.load(source, { debugName = "CloisterHome", environment = environment })()
	assert(CloisterHome.build(), "not built")
	return root:FindFirstChild("CloisterHome"), modules.ArenaData, CloisterHome
end

local folder, arenaData, home = build()

local solids = {}
for _, d in folder:GetDescendants() do
	if d:IsA("BasePart") and d.CanCollide then
		table.insert(solids, { frame = d.CFrame, half = d.Size / 2 })
	end
end

local function over(solid, x: number, z: number, wide: number): (number?, number?)
	-- every solid here is upright, so its height range holds over its whole footprint
	local at = solid.frame:PointToObjectSpace(roblox.Vector3.new(x, solid.frame.Position.Y, z))
	if math.abs(at.X) > solid.half.X + wide or math.abs(at.Z) > solid.half.Z + wide then
		return nil
	end
	return solid.frame.Position.Y - solid.half.Y, solid.frame.Position.Y + solid.half.Y
end

local function terrain(x: number, z: number): number
	return Ground.height(x, z, WorldMap.height(x, z))
end

local STEP, BODY, TALL = 2.1, 1.8, 7

-- where a walker coming from a height stands at (x, z), nothing when something is in the way
local function stand(x: number, z: number, from: number): number?
	local y = terrain(x, z)
	for _, solid in solids do
		local _, top = over(solid, x, z, 0)
		if top and top > y and top <= from + STEP then
			y = top
		end
	end
	if math.abs(y - from) > STEP then
		return nil
	end
	for _, solid in solids do
		local bottom, top = over(solid, x, z, BODY)
		if bottom and top > y + STEP and bottom < y + TALL then
			return nil
		end
	end
	return y
end

local function reach(from: { number }, goals: { { number } })
	local cell = 2
	local function key(i, k)
		return `{i},{k}`
	end
	local start = terrain(from[1], from[2])
	local seen = { [key(0, 0)] = start }
	local queue = { { 0, 0, start } }
	local head = 1
	while queue[head] do
		local i, k, y = table.unpack(queue[head])
		head += 1
		for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do
			local ni, nk = i + d[1], k + d[2]
			local x, z = from[1] + ni * cell, from[2] + nk * cell
			if seen[key(ni, nk)] or math.abs(x + 6750) > 80 or math.abs(z - 146) > 90 then
				continue
			end
			local ny = stand(x, z, y)
			if ny then
				seen[key(ni, nk)] = ny
				table.insert(queue, { ni, nk, ny })
			end
		end
	end
	local missed = {}
	for _, goal in goals do
		local i, k = math.round((goal[1] - from[1]) / cell), math.round((goal[2] - from[2]) / cell)
		if not (seen[key(i, k)] or seen[key(i + 1, k)] or seen[key(i, k + 1)] or seen[key(i - 1, k)]) then
			table.insert(missed, `{goal[1]},{goal[2]}`)
		end
	end
	return missed
end

local function homeSpots()
	local out = {}
	for kind, life in { oni = HomeLife.homes.cloister_oni, wendigo = HomeLife.homes.wendigo_new } do
		local middle = Site.middles[kind]
		for _, rest in life.rest do
			table.insert(out, { middle[1] + rest[1], middle[3] + rest[2], kind .. " rest" })
		end
		for _, slot in life.slots do
			table.insert(out, { middle[1] + slot.x, middle[3] + slot.z, kind .. " " .. slot.act })
			for _, way in slot.way do
				table.insert(out, { middle[1] + way[1], middle[3] + way[2], kind .. " way" })
			end
		end
	end
	return out
end

return {
	["it costs no more than the court and nothing is missing"] = function()
		local parts, meshes = 0, 0
		for _, d in folder:GetDescendants() do
			if d:IsA("BasePart") then
				parts += 1
				meshes += if d:IsA("MeshPart") then 1 else 0
			end
		end
		print(`  cloister: {parts} parts, {meshes} meshes of the kit (the toll kit's {#Site.gear} come on top)`)
		assert(parts + #Site.gear <= 400, `{parts}`)
		assert(arenaData.middles.oni == Site.middles.oni and home.den ~= nil)
	end,
	["nobody appears inside something or off the field"] = function()
		local field = MapLayout.areas.cloister
		for kind, list in Site.spawns do
			for _, point in list do
				local x, z = point[1], point[3]
				assert((x - field.x) ^ 2 + (z - field.z) ^ 2 <= field.r ^ 2, `{kind} {x},{z} off its field`)
				assert(math.abs(terrain(x, z) - point[2]) < 2.2, `{kind} {x},{z} ground at {terrain(x, z)}`)
				for _, solid in solids do
					local bottom, top = over(solid, x, z, 3)
					assert(not (bottom and top > point[2] + 1 and bottom < point[2] + 9), `{kind} {x},{z} in a part`)
				end
			end
		end
	end,
	["the places of their home life are free"] = function()
		for _, spot in homeSpots() do
			local y = if spot[3]:find("^oni") then Site.TERRACE else terrain(spot[1], spot[2])
			for _, solid in solids do
				local bottom, top = over(solid, spot[1], spot[2], 0.2)
				assert(
					not (bottom and top > y + 2 and bottom < y + 7),
					`{spot[3]} at {spot[1]},{spot[2]} is inside something`
				)
			end
		end
	end,
	["the levelled ground ends where it is asked to, under the flags"] = function()
		for top = 76, 84, 0.4 do
			local surface = 0
			for low = 64, 92, 4 do
				local fill = Ground.fill(top, low)
				if fill > 0 then
					surface = low + 2 + 4 * fill
				end
			end
			assert(math.abs(surface - top) < 0.01, `{top} came out at {surface}`)
		end
	end,
	["the middle of the court is clear"] = function()
		local clear = Site.clear
		for x = clear.x - clear.r, clear.x + clear.r, 2 do
			for z = clear.z - clear.r, clear.z + clear.r, 2 do
				if (x - clear.x) ^ 2 + (z - clear.z) ^ 2 > clear.r ^ 2 then
					continue
				end
				assert(terrain(x, z) <= Site.COURT, `ground over the flags at {x},{z}`)
				for _, solid in solids do
					local _, top = over(solid, x, z, 0)
					assert(not top or top <= Site.COURT + 0.1, `something stands at {x},{z}`)
				end
			end
		end
	end,
	["one walks in from the edge of the area to every part of it"] = function()
		local goals = { { Site.clear.x, Site.clear.z }, { -6770, 124 }, { -6736, 176 } }
		for _, list in Site.spawns do
			for _, point in list do
				table.insert(goals, { point[1], point[3] })
			end
		end
		for _, from in { { -6684, 124 }, { -6692, 160 }, { -6700, 92 } } do
			local missed = reach(from, goals)
			assert(#missed == 0, `from {from[1]},{from[2]} no way to {table.concat(missed, " ")}`)
		end
	end,
}
