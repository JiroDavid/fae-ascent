-- the wolves' hollow (Data/WolfSite, Rules/WolfGround, Map/WolfHome) outside Studio: the ground is the map's own,
-- carved by the rule; the parts are built on lune's instances
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Site = require("../src/shared/Data/WolfSite")
local Ground = require("../src/shared/Rules/WolfGround")
local Spawns = require("../src/shared/Data/Spawns")
local MapLayout = require("../src/shared/Data/MapLayout")
local WorldMap = require("../src/shared/Data/WorldMap")

local function height(x: number, z: number): number
	return (Ground.height(x, z, WorldMap.height(x, z)))
end

local function blocked(x: number, z: number, wide: number): boolean
	for _, b in Site.boulders do
		local r = math.sqrt(math.max(b[4] ^ 2 - b[3] ^ 2, 0))
		if (x - b[1]) ^ 2 + (z - b[2]) ^ 2 < (r + wide) ^ 2 then
			return true
		end
	end
	for _, s in Site.stones do
		if (x - s[1]) ^ 2 + (z - s[2]) ^ 2 < (2.4 + wide) ^ 2 then
			return true
		end
	end
	return false
end

-- the highest rise between two steps of a straight walk
local function walk(ax: number, az: number, bx: number, bz: number): number
	local steps = math.ceil(math.sqrt((bx - ax) ^ 2 + (bz - az) ^ 2) / 2)
	local worst, last = 0, height(ax, az)
	for i = 1, steps do
		local t = i / steps
		local y = height(ax + (bx - ax) * t, az + (bz - az) * t)
		worst, last = math.max(worst, math.abs(y - last)), y
	end
	return worst
end

local function build()
	local root = roblox.Instance.new("Folder")
	local modules = {
		WolfSite = Site,
		WolfGround = Ground,
		CloisterGround = require("../src/shared/Rules/CloisterGround"),
		HomeLife = { homes = {} },
		ArenaData = { middles = {} },
	}
	local function named()
		return setmetatable({}, {
			__index = function(_, name)
				return if modules[name] then name else named()
			end,
		})
	end
	local store = { FindFirstChild = function() end }
	local services =
		{ ReplicatedStorage = { Shared = named(), FindFirstChild = store.FindFirstChild }, ServerStorage = store }
	local environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = { ArenaData = "ArenaData" } },
		require = function(name)
			return modules[name]
		end,
		workspace = {
			Terrain = {
				ReadVoxels = function()
					return {}, {}
				end,
				WriteVoxels = function() end,
				FillBall = function() end,
			},
			FindFirstChild = function() end,
			Raycast = function(_, from)
				return { Position = roblox.Vector3.new(from.X, height(from.X, from.Z), from.Z) }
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
		Random = {
			new = function()
				return {
					NextNumber = function(_, a, b)
						return a + math.random() * (b - a)
					end,
				}
			end,
		},
		ROOT = root,
		math = math,
		Instance = roblox.Instance,
		CFrame = roblox.CFrame,
		Vector3 = roblox.Vector3,
		Color3 = roblox.Color3,
		Enum = roblox.Enum,
		warn = function() end,
	}
	local source = fs.readFile("src/server/Map/WolfHome.luau")
	source = source:gsub("folder%.Parent = workspace\n", "folder.Parent = ROOT\n")
	source = source:gsub('or not workspace:FindFirstChild%("ElderVibe"%)', "")
	local WolfHome = luau.load(source, { debugName = "WolfHome", environment = environment })()
	assert(WolfHome.build(), "not built")
	return root:FindFirstChild("WolfHome"), modules
end

return {
	["it builds for few parts and moves the den and the pack's life"] = function()
		local folder, modules = build()
		local parts = 0
		for _, d in folder:GetDescendants() do
			parts += if d:IsA("BasePart") then 1 else 0
		end
		print(`  wolf hollow: {parts} parts, and {#Site.pines} pines copied from the map`)
		assert(parts <= 200, `{parts}`)
		assert(modules.ArenaData.middles.wolf == Site.middle and modules.HomeLife.homes.ridge_wolf == Site.home)
	end,
	["the fight's ground is flat and clear"] = function()
		for x = Site.x - Site.clear, Site.x + Site.clear, 2 do
			for z = Site.z - Site.clear, Site.z + Site.clear, 2 do
				if (x - Site.x) ^ 2 + (z - Site.z) ^ 2 <= Site.clear ^ 2 then
					assert(math.abs(height(x, z) - Site.floor) < 0.1 and not blocked(x, z, 0), `{x},{z}`)
				end
			end
		end
	end,
	["every wolf of the field still has its ground"] = function()
		for _, point in Spawns.wolf do
			local x, z = point[1], point[3]
			local field = MapLayout.areas.ridge
			assert((x - field.x) ^ 2 + (z - field.z) ^ 2 <= field.r ^ 2, `{x},{z} off its field`)
			assert(not blocked(x, z, 2.5), `{x},{z} in a rock`)
			local y = height(x, z)
			for i = 0, 7 do
				local a = i * math.pi / 4
				assert(math.abs(height(x + math.cos(a) * 3, z + math.sin(a) * 3) - y) < 2.4, `{x},{z} steep`)
			end
		end
	end,
	["one walks in from the south, through the gap only"] = function()
		assert(walk(Site.x, Site.z + 70, Site.x, Site.z) < 1.2, "the way in is not level")
		for z = Site.z + Site.r, Site.z + Site.r + 16, 2 do
			assert(not blocked(Site.x, z, 4), `the way is shut at {z}`)
		end
		for angle = 0, 350, 10 do
			local off = math.abs((angle - Site.door.at + 180) % 360 - 180)
			-- the north is the hill itself, behind the den
			if off > 40 and math.abs(angle - 270) > 40 then
				local x, z = Site.at(angle, Site.r + Site.wall.crest)
				assert(height(x, z) >= Site.floor + 18, `no wall at {angle}`)
			end
		end
		assert(height(Site.den.x, Site.den.z - Site.den.r - 16) >= Site.den.height + 18, "nothing behind the den")
		for _, road in MapLayout.roads do
			for i = 1, #road - 1 do
				for t = 0, 1, 0.02 do
					local x = road[i][1] + (road[i + 1][1] - road[i][1]) * t
					local z = road[i][2] + (road[i + 1][2] - road[i][2]) * t
					if Ground.outside(x, z) > 0 and Ground.outside(x, z) < Site.wall.out then
						assert(math.abs(height(x, z) - WorldMap.height(x, z)) < 0.1, `the road is moved at {x},{z}`)
						assert(not blocked(x, z, 3), `something on the road at {x},{z}`)
					end
				end
			end
		end
	end,
	["both ledges stand high and are walked up"] = function()
		local middle = Site.middle
		for i, ledge in Site.ledges do
			local slot = Site.home.slots[i]
			local at = { middle[1] + slot.x, middle[3] + slot.z }
			assert(
				math.abs(height(at[1], at[2]) - Site.floor - ledge.high) < 0.5,
				`ledge {i} at {height(at[1], at[2])}`
			)
			local last = { middle[1], middle[3] + 15 }
			local route = table.clone(slot.way)
			table.insert(route, { slot.x, slot.z })
			for _, p in route do
				local to = { middle[1] + p[1], middle[3] + p[2] }
				local worst = walk(last[1], last[2], to[1], to[2])
				assert(worst <= 2.1, `ledge {i}: a step of {worst} before {to[1]},{to[2]}`)
				assert(not blocked(to[1], to[2], 1), `ledge {i}: a rock at {to[1]},{to[2]}`)
				last = to
			end
		end
	end,
	["the rest of their places are on the floor"] = function()
		local middle = Site.middle
		for i, slot in Site.home.slots do
			if i > #Site.ledges then
				local x, z = middle[1] + slot.x, middle[3] + slot.z
				assert(Ground.outside(x, z) <= 0 and not blocked(x, z, 1), `{slot.act} at {x},{z}`)
			end
		end
		for _, rest in Site.home.rest do
			assert(Ground.outside(middle[1] + rest[1], middle[3] + rest[2]) <= 0)
		end
	end,
}
