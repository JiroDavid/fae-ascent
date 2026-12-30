-- Map/BoarHome run outside Studio on lune's instances: what it costs, that nobody appears inside something, that the
-- wallow is clear, and that one walks in from the edge of the woods
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Site = require("../src/shared/Data/BoarSite")
local Ground = require("../src/shared/Rules/CloisterGround")
local HomeLife = require("../src/shared/Data/HomeLife")
local MapLayout = require("../src/shared/Data/MapLayout")
local Spawns = require("../src/shared/Data/Spawns")
local WorldMap = require("../src/shared/Data/WorldMap")

local function load(path: string, environment: { [string]: any })
	return luau.load(fs.readFile(path), { debugName = path, environment = environment })()
end
local Warden = load("src/shared/Data/WardenSample.luau", {})
local ElderVibeData = load("src/server/Map/ElderVibeData.luau", {})
local ArenaData = load("src/server/Map/ArenaData.luau", {})
local Arenas = require("../src/shared/Data/Arenas")

local function mesh(name: string, parent)
	local part = roblox.Instance.new("MeshPart")
	part.Name, part.Parent = name, parent
	part.CFrame = roblox.CFrame.new(-4000, 0, 0)
	part.Size = roblox.Vector3.one
	return part
end

local function folderIn(parent, name: string)
	local folder = roblox.Instance.new("Folder")
	folder.Name, folder.Parent = name, parent
	return folder
end

local function build()
	local world = roblox.Instance.new("Folder")
	local storage = roblox.Instance.new("Folder")
	local stash = folderIn(storage, "WardenKit")
	for _, set in { Warden.pieces, Warden.crowns.pieces } do
		for _, meshes in set do
			for _, info in meshes do
				mesh(info.name, stash)
			end
		end
	end
	-- the map's own wood, as far as the home reads it
	local vibe = folderIn(world, "ElderVibe")
	local flora, rocks, trees = folderIn(vibe, "Flora"), folderIn(vibe, "Rocks"), folderIn(vibe, "Trees")
	for name, where in { ELog = flora, EStump = flora, EMossRockA = rocks, EMossRockB = rocks } do
		local model = roblox.Instance.new("Model")
		model.Name, model.Parent = name, where
		for _, row in ElderVibeData.pieces[name].meshes do
			mesh(row[1], model).CFrame = roblox.CFrame.new(-4000, 0, 0)
		end
	end
	for name, x in { ETreeA = Site.middle[1] + 30, ETreeB = Site.middle[1] + 70 } do
		local model = roblox.Instance.new("Model")
		model.Name, model.Parent = name, trees
		mesh("Bark", model).CFrame = roblox.CFrame.new(x, 50, Site.middle[3])
	end
	local modules = {
		Arenas = Arenas,
		BoarSite = Site,
		HomeLife = { homes = table.clone(HomeLife.homes) },
		WorldMap = WorldMap,
		CloisterGround = Ground,
		ArenaData = { middles = {}, kits = ArenaData.kits },
		ElderVibeData = ElderVibeData,
		WardenSample = Warden,
		RedrootSample = { model = 0, pieces = {} },
		Crowns = require("../src/shared/Rules/Crowns"),
		Retry = function(_, run)
			return run()
		end,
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
		ServerStorage = storage,
		CollectionService = { AddTag = function() end },
		InsertService = {
			LoadAsset = function()
				local model = roblox.Instance.new("Folder")
				for _, kit in { "HomeBoar", "HomeSpitter" } do
					for name in ArenaData.kits[kit].parts do
						mesh(name, model)
					end
				end
				return model
			end,
		},
	}
	local function itself(_, name)
		return name
	end
	local environment: { [string]: any } = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = {
			Parent = setmetatable({ Parent = { Services = { Retry = "Retry" } } }, { __index = itself }),
		},
		require = function(name)
			return modules[name]
		end,
		warn = warn,
		workspace = {
			Terrain = {
				ReadVoxels = function()
					return {}, {}
				end,
				WriteVoxels = function() end,
			},
			FindFirstChild = function(_, name)
				return world:FindFirstChild(name)
			end,
			Raycast = function()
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
	local source = fs
		.readFile("src/server/Map/BoarHome.luau")
		:gsub("folder%.Parent = workspace\n", "folder.Parent = ROOT\n")
		-- lune's models have no pivot
		:gsub("child:GetPivot%(%)%.Position", "PIVOT(child)")
	environment.PIVOT = function(model)
		return model:FindFirstChildWhichIsA("BasePart").CFrame.Position
	end
	environment.ROOT = world
	local BoarHome = luau.load(source, { debugName = "BoarHome", environment = environment })()
	assert(BoarHome.build(), "not built")
	return world:FindFirstChild("BoarHome"), modules.ArenaData, BoarHome, storage, modules.HomeLife
end

local folder, arenaData, home, storage, life = build()

local solids = {}
for _, d in folder:GetDescendants() do
	if d:IsA("BasePart") and d.CanCollide then
		table.insert(solids, { frame = d.CFrame, half = d.Size / 2 })
	end
end

-- the height range of a part over a point, nothing when it is not over it. wide grows its footprint
local function over(solid, x: number, z: number, wide: number): (number?, number?)
	local half, frame = solid.half, solid.frame
	local right, up, back = frame.RightVector, frame.UpVector, frame.LookVector
	local function reach(axis: string): number
		return math.abs((right :: any)[axis]) * half.X
			+ math.abs((up :: any)[axis]) * half.Y
			+ math.abs((back :: any)[axis]) * half.Z
	end
	local y = frame.Position.Y
	-- upright parts keep their own footprint, tipped ones are taken as their box in the world
	if math.abs(up.Y) > 0.99 then
		local at = frame:PointToObjectSpace(roblox.Vector3.new(x, y, z))
		if math.abs(at.X) > half.X + wide or math.abs(at.Z) > half.Z + wide then
			return nil
		end
	elseif math.abs(x - frame.Position.X) > reach("X") + wide or math.abs(z - frame.Position.Z) > reach("Z") + wide then
		return nil
	end
	return y - reach("Y"), y + reach("Y")
end

local function terrain(x: number, z: number): number
	return Site.ground(x, z, WorldMap.height(x, z))
end

local STEP, BODY, TALL = 2.1, 1.8, 7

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
			if seen[key(ni, nk)] or x < -4935 or x > -4770 or z < 775 or z > 1030 then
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

return {
	["it stays within budget, gives way only when it stands and clears the near trees"] = function()
		local parts, meshes = 0, 0
		for _, d in folder:GetDescendants() do
			if d:IsA("BasePart") then
				parts += 1
				meshes += if d:IsA("MeshPart") then 1 else 0
			end
		end
		print(`  boar wallow: {parts} parts, {meshes} of them meshes`)
		assert(parts <= 400, `{parts}`)
		assert(home.den ~= nil and arenaData.middles.boar == Site.middle)
		assert(life.homes.bristle_boar == Site.life)
		local hidden = storage:FindFirstChild("BoarHidden")
		assert(hidden:FindFirstChild("ETreeA") and not hidden:FindFirstChild("ETreeB"))
	end,
	["nobody appears inside something"] = function()
		for _, kind in { "boar", "spitter" } do
			for _, point in Spawns[kind] do
				local x, z = point[1], point[3]
				local y = terrain(x, z)
				for _, solid in solids do
					local bottom, top = over(solid, x, z, 2.5)
					assert(not (bottom and top > y + 1.5 and bottom < y + 7), `{kind} {x},{z} in a part`)
				end
			end
		end
	end,
	["the places of their home life are free"] = function()
		local spots = {}
		for _, rest in Site.life.rest do
			table.insert(spots, rest)
		end
		for _, slot in Site.life.slots do
			table.insert(spots, { slot.x, slot.z })
			for _, way in slot.way do
				table.insert(spots, way)
			end
		end
		for _, spot in spots do
			local x, z = Site.middle[1] + spot[1], Site.middle[3] + spot[2]
			local y = terrain(x, z)
			for _, solid in solids do
				local bottom, top = over(solid, x, z, 0.2)
				assert(not (bottom and top > y + 2 and bottom < y + 7), `{spot[1]},{spot[2]} is inside something`)
			end
		end
	end,
	["the wallow is sunk one or two studs and nothing stands in it"] = function()
		local x0, z0, clear = Site.middle[1], Site.middle[3], Site.bowl.clear
		local deep = Site.HEIGHT - terrain(x0, z0)
		assert(deep >= 1 and deep <= 2, `{deep}`)
		for x = x0 - clear, x0 + clear, 2 do
			for z = z0 - clear, z0 + clear, 2 do
				if (x - x0) ^ 2 + (z - z0) ^ 2 > clear ^ 2 then
					continue
				end
				assert(terrain(x, z) <= Site.HEIGHT + 0.01, `ground at {x},{z}`)
				for _, solid in solids do
					local bottom, top = over(solid, x, z, 0)
					assert(
						not (bottom and top > terrain(x, z) + 0.1 and bottom < terrain(x, z) + 7),
						`stands at {x},{z}`
					)
				end
			end
		end
	end,
	["one walks in from the woods to the wallow and every spawn near it"] = function()
		local goals = { { Site.middle[1], Site.middle[3] } }
		local field = MapLayout.areas.woods
		for _, kind in { "boar", "spitter" } do
			for _, point in Spawns[kind] do
				if (point[1] - field.x) ^ 2 + (point[3] - field.z) ^ 2 < 70 ^ 2 then
					table.insert(goals, { point[1], point[3] })
				end
			end
		end
		for _, from in { { -4860, 790 }, { -4796, 964 }, { -4853, 936 } } do
			local missed = reach(from, goals)
			assert(#missed == 0, `from {from[1]},{from[2]} no way to {table.concat(missed, " ")}`)
		end
	end,
}
