local fs = require("@lune/fs")
local Map = require("../src/shared/Data/MapLayout")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")
local Quest = require("../src/shared/Rules/Quest")
local Quests = require("../src/shared/Data/Quests") :: any
local Spawns = require("../src/shared/Data/Spawns")
local SpawnCheck = require("../src/shared/Rules/SpawnCheck")

local BODY = { radius = 2, height = 5 }

-- a flat meadow at height 10, with whatever the test puts into it
local function world(change)
	local out = {
		ground = function()
			return 10, 1, true
		end,
		top = function()
			return 10
		end,
		water = function()
			return nil
		end,
		solid = function()
			return false
		end,
	}
	for key, value in change or {} do
		out[key] = value
	end
	return out
end

local function inside(x, z, half)
	return math.abs(x) < half and math.abs(z) < half
end

local function judge(change, x, z, field)
	return (SpawnCheck.judge(world(change), x or 0, z or 0, BODY, field))
end

local function gap(a, b)
	return math.sqrt((a[1] - b[1]) ^ 2 + (a[3] - b[3]) ^ 2)
end

return {
	["open ground is fine"] = function()
		assert(judge() == nil)
		assert(select(2, SpawnCheck.judge(world(), 0, 0, BODY)) == 10)
	end,
	["an enemy inside a wall is caught"] = function()
		local wall = {
			solid = function(x, _, z, radius)
				return x + radius > 5 and x - radius < 6 and math.abs(z) < 20
			end,
		}
		assert(judge(wall, 5.5) == "in a wall")
		assert(judge(wall, 4) == "in a wall", "half in the wall")
		assert(judge(wall, 0) == nil)
	end,
	["an enemy deep inside solid rock is caught, though no cast sees it from within"] = function()
		local rock = {
			top = function(x, z)
				return if inside(x, z, 20) then 40 else 10
			end,
		}
		assert(judge(rock) == "under a roof")
		assert(judge(rock, 40) == nil)
	end,
	["an enemy on a roof or on top of the city wall is caught"] = function()
		local house = {
			ground = function(x, z)
				if inside(x, z, 10) then
					return 30, 1, false
				end
				return 10, 1, true
			end,
			top = function(x, z)
				return if inside(x, z, 10) then 30 else 10
			end,
		}
		assert(judge(house) == "on a roof")
		assert(judge(house, 30) == nil)
	end,
	["an enemy in a room, or with a shoulder under the eaves, is caught"] = function()
		local eaves = {
			top = function(x)
				return if x > 2.5 then 24 else 10
			end,
		}
		assert(judge(eaves, 10) == "under a roof")
		assert(judge(eaves, 0) == "under a roof", "the eaves reach over its shoulder")
		assert(judge(eaves, -4) == nil)
	end,
	["an enemy in water is caught, at the bank too, a puddle is not"] = function()
		local lake = {
			ground = function(x)
				return if x > 0 then 4 else 10, 1, true
			end,
			top = function(x)
				return if x > 0 then 4 else 10
			end,
			water = function(x)
				return if x > 0 then 4 else nil
			end,
		}
		assert(judge(lake, 20) == "in water")
		assert(judge(lake, -1) == "in water", "its edge hangs over the water")
		assert(judge(lake, -10) == nil)
		assert(judge({
			water = function()
				return 0.2
			end,
		}) == nil)
	end,
	["an enemy put on the surface of the sea is caught"] = function()
		-- the ground cast of MobService stops at the water, so the height alone looks like a floor
		assert(judge({
			water = function()
				return 40
			end,
		}) == "in water")
	end,
	["a slope, a cliff edge, a hole and a point outside its field are caught"] = function()
		assert(judge({
			ground = function()
				return 10, 0.7, true
			end,
		}) == "steep")
		local cliff = {
			ground = function(x)
				return if x > 2 then -30 else 10, 1, true
			end,
			top = function(x)
				return if x > 2 then -30 else 10
			end,
		}
		assert(judge(cliff) == "steep")
		assert(judge(cliff, -5) == nil)
		assert(judge({
			ground = function()
				return nil, 0, false
			end,
		}) == "no ground")
		assert(judge(nil, 50, 0, { x = 0, z = 0, r = 40 }) == "off its field")
		assert(judge(nil, 30, 0, { x = 0, z = 0, r = 40 }) == nil)
	end,
	["every kind that is hunted has its points, and nobody else"] = function()
		for kind in Map.hunts do
			assert(Spawns[kind] and #Spawns[kind] > 0, `{kind} lives nowhere`)
		end
		for kind in Spawns do
			assert(Map.hunts[kind] and Mobs[kind] and MobRigIndex[kind], kind)
		end
	end,
	["the points lie in their field, dry, off the roofs and at the height of the map"] = function()
		for kind, points in Spawns do
			local area = Map.areas[Map.hunts[kind]]
			for _, p in points do
				local where = `{kind} at {p[1]}, {p[3]}`
				assert(gap(p, { area.x, 0, area.z }) + Mobs[kind].radius < area.r, `{where} is outside {area.name}`)
				local ground = Map.kind(p[1], p[3])
				assert(ground ~= "sea" and ground ~= "water" and ground ~= "roof", `{where} is on {ground}`)
				assert(math.abs(Map.height(p[1], p[3]) - p[2]) < 8, `{where}: the map says {Map.height(p[1], p[3])}`)
				assert(not Map.inCity(p[1], p[3]), where)
			end
		end
	end,
	["nobody appears inside somebody else"] = function()
		local all = {}
		for kind, points in Spawns do
			for _, p in points do
				table.insert(all, { kind = kind, p = p })
			end
		end
		for i, a in all do
			for j = 1, i - 1 do
				local b = all[j]
				local need = Mobs[a.kind].radius + Mobs[b.kind].radius + 2
				assert(gap(a.p, b.p) > need, `{a.kind} and {b.kind} at {a.p[1]}, {a.p[3]}`)
			end
		end
	end,
	["a boss is alone in the middle of its arena"] = function()
		for kind, points in Spawns do
			if Mobs[kind].boss then
				local area = Map.areas[Map.hunts[kind]]
				assert(#points == 1 and points[1][1] == area.x and points[1][3] == area.z, kind)
				assert(area.boss, kind)
			end
		end
	end,
	["a field holds enough for the quest that hunts there, and wolves come in threes"] = function()
		local asked = 0
		-- Quests also carries the ORDER list
		for id, quest in Quests do
			-- those of the opening are placed by server/Map/SpawnMarks beside the meadow
			if type(quest) == "table" and quest.kind == "kill" and not quest.opening and Quest.possible(quest) then
				local living = 0
				for kind in quest.targets do
					assert(Spawns[kind], `{id} hunts {kind}, which lives nowhere`)
					living += #Spawns[kind]
				end
				asked += 1
				assert(living >= quest.count, `{id}: {quest.count} asked, {living} live there`)
			end
		end
		assert(asked >= 6, asked)
		for i = 1, #Spawns.wolf, 3 do
			local a, b, c = Spawns.wolf[i], Spawns.wolf[i + 1], Spawns.wolf[i + 2]
			assert(gap(a, b) < 16 and gap(b, c) < 16 and gap(a, c) < 16, `pack {i}`)
		end
	end,
	["the markers are made before the enemies, and never in the lab"] = function()
		local init = fs.readFile("src/server/init.server.luau")
		local block = string.match(init, "if Features%.Combat then\n(.-)\nend\n") :: string
		local marks =
			string.find(block, "if not Features.Lab then\n\t\trequire(script.Map.SpawnMarks).build()", 1, true)
		local mobs = string.find(block, "Services.MobService).start()", 1, true)
		local meshes = string.find(block, "CombatAssets).ensure()", 1, true)
		assert(marks and mobs and meshes and meshes < marks and marks < mobs)
	end,
}
