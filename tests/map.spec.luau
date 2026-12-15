local Map = require("../src/shared/Data/MapLayout")
local Land = require("../src/shared/Data/Land")
local Route = require("../src/shared/Rules/Route")

local function overlaps(a, b)
	return math.abs(a.x - b.x) < a.hx + b.hx and math.abs(a.z - b.z) < a.hz + b.hz
end

return {
	["the town climbs from the harbour to the crown hill"] = function()
		local function near(x, z, h)
			assert(
				math.abs(Map.height(x, z) - (Map.GROUND + h)) < 3,
				`{x},{z} is {Map.height(x, z)}, want {Map.GROUND + h}`
			)
		end
		near(800, 2450, 4)
		near(-520, 2620, 30)
		near(700, 2100, 80)
		near(-1000, 1950, 140)
		assert(Map.inCity(Map.spawn[1], Map.spawn[2]))
		assert(Map.height(Map.spawn[1], Map.spawn[2]) > Map.GROUND + 1)
	end,
	["there is water in the bay, the canal, the gorge and the lake"] = function()
		for _, spot in { { 0, 3600 }, { 350, 2700 }, { -260, 2000 }, { 200, -420 }, { -2700, 1500 } } do
			assert(Map.material(spot[1], spot[2]) == "Water", `dry at {spot[1]},{spot[2]}`)
		end
	end,
	["the tower is a long flight from the town gate, with heights on the way"] = function()
		assert(1640 - Map.areas.arena.z > 3500)
		assert(Map.height(-2300, -1500) > 320, "no mesa")
		local peak = 0
		for x = -3000, 3000, 100 do
			peak = math.max(peak, Map.height(x, -3500))
		end
		assert(peak > 120, peak)
	end,
	["every road can be walked, or bridges what it cannot"] = function()
		for r, road in Map.roads do
			for i = 1, #road - 1 do
				local ax, az, bx, bz = road[i][1], road[i][2], road[i + 1][1], road[i + 1][2]
				local length = math.sqrt((bx - ax) ^ 2 + (bz - az) ^ 2)
				local last: number? = nil
				for d = 0, length, 6 do
					local x, z = ax + (bx - ax) * d / length, az + (bz - az) * d / length
					if Land.chasm(x, z) then
						last = nil
						continue
					end
					local h = Map.height(x, z)
					assert(h > Map.GROUND - 0.5, `road {r} in water at {math.round(x)},{math.round(z)}`)
					assert(
						not last or math.abs(h - (last :: number)) < 6,
						`road {r} steep at {math.round(x)},{math.round(z)}`
					)
					last = h
				end
			end
		end
	end,
	["you spawn at one end and the tower is at the other"] = function()
		assert(Map.spawn[2] > 2000 and Map.tower[2] < -2000)
	end,
	["buildings stand on flat ground"] = function()
		for _, h in Map.halls do
			local centre = Map.height(h.x, h.z)
			for _, dx in { -h.hx, h.hx } do
				for _, dz in { -h.hz, h.hz } do
					assert(math.abs(Map.height(h.x + dx, h.z + dz) - centre) < 1, h.id)
				end
			end
			assert(centre > Map.GROUND + 1, h.id)
		end
	end,
	["the townspeople stand inside their own halls"] = function()
		for _, id in { "guide", "blacksmith", "cook" } do
			local npc, found = Map.npcs[id], false
			for _, hall in Map.halls do
				found = found or (math.abs(npc[1] - hall.x) < hall.hx and math.abs(npc[2] - hall.z) < hall.hz)
			end
			assert(found, id)
		end
	end,
	["every hall, hunting ground and gathering spot can be reached by road"] = function()
		local goals = {}
		for _, npc in Map.npcs do
			table.insert(goals, npc)
		end
		for _, id in { "meadow", "cloister", "lake", "quarry", "orchard", "woods", "ridge", "cathedral", "arena" } do
			table.insert(goals, { Map.areas[id].x, Map.areas[id].z })
		end
		for _, goal in goals do
			local path = Route.find(Map.spawn[1], Map.spawn[2], goal[1], goal[2])
			assert(#path > 2, `no road to {goal[1]},{goal[2]}`)
		end
		for _, node in Map.nodes do
			assert(Map.material(node.x, node.z) ~= "Water", node.item)
		end
	end,
	["scatter is the same every time and keeps off roads, water and the city"] = function()
		local a, b = Map.scatter(), Map.scatter()
		assert(#a == #b and #a > 900 and a[1].x == b[1].x, #a)
		for _, item in a do
			assert(not Map.inCity(item.x, item.z))
			assert(Map.roadDistance(item.x, item.z) > 8)
			assert(Map.material(item.x, item.z) ~= "Water")
		end
	end,
}
