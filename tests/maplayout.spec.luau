-- MapLayout against the data the world is really built from. If a plot, an NPC or the ground moves, this fails
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Map = require("../src/shared/Data/MapLayout")
local NewMobs = require("../src/shared/Data/NewMobs")
local WorldMap = require("../src/shared/Data/WorldMap")
local Ferry = require("../src/shared/Rules/Ferry")
local Route = require("../src/shared/Rules/Route")

local function data(name)
	return luau.load(fs.readFile(`src/shared/Data/{name}.luau`), {
		debugName = name,
		environment = { Vector3 = roblox.Vector3, Vector2 = roblox.Vector2, CFrame = roblox.CFrame },
	})()
end
local NpcCast, CityPlots = data("NpcCast"), data("CityPlots")

local function gap(ax, az, bx, bz)
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2)
end
local function door(plot)
	local d = plot.size.Y / 2
	return plot.position.X - math.sin(plot.yaw) * d, plot.position.Z - math.cos(plot.yaw) * d
end
-- with the switch on, so that every field there can be is looked at
local areas, hunts = table.clone(Map.areas), table.clone(Map.hunts)
NewMobs.apply(areas, hunts)
local fields = {}
for id, area in areas do
	-- the toll road is three camps by the way and no field, tests/newmobs.spec holds them
	if id ~= "town" and id ~= "toll" then
		fields[id] = area
	end
end

return {
	["every named NPC has its dot where it stands"] = function()
		local seen = 0
		for _, who in NpcCast.named do
			local spot = Map.npcs[who.id]
			assert(spot, `{who.id} has no dot`)
			seen += 1
			local off = gap(spot[1], spot[2], who.pos.X, who.pos.Z)
			assert(off < 2, `{who.id} is {off} studs off`)
		end
		local listed = 0
		for _ in Map.npcs do
			listed += 1
		end
		assert(seen == listed, `{seen} of {listed} dots belong to someone in NpcCast`)
	end,
	["halls sit on the door of their plot"] = function()
		for _, hall in Map.halls do
			local found
			for _, plot in CityPlots.plots do
				if plot.id == hall.plot then
					found = plot
				end
			end
			assert(found, `{hall.id}: no plot {hall.plot}`)
			assert(string.find(found.name, hall.name, 1, true), `{hall.id}: plot {hall.plot} is now {found.name}`)
			local x, z = door(found)
			assert(gap(hall.x, hall.z, x, z) < 1, `{hall.id} should be at {x}, {z}`)
		end
	end,
	["the wall runs from tower to tower"] = function()
		for _, point in Map.wall do
			local best = math.huge
			for _, tower in CityPlots.foundation.towers do
				best = math.min(best, gap(point[1], point[2], tower.roblox[1], tower.roblox[3]))
			end
			-- the Main Gate is the one corner without a tower
			assert(best < 2 or (point[1] == -904 and point[2] == -272), `{point[1]}, {point[2]}`)
		end
		assert(Map.inCity(Map.spawn[1], Map.spawn[2]) and not Map.inCity(-1210, 424))
	end,
	["fields are dry land the whole way across, on an island"] = function()
		for id, area in fields do
			if id ~= "lake" then
				for angle = 0, 330, 30 do
					for _, part in { 0, 0.5, 0.9 } do
						local a = math.rad(angle)
						local x, z = area.x + math.cos(a) * area.r * part, area.z + math.sin(a) * area.r * part
						local kind = Map.kind(x, z)
						assert(kind ~= "sea" and kind ~= "water", `{id} is {kind} at {x}, {z}`)
						assert(Map.height(x, z) > 2, `{id} is at {Map.height(x, z)}`)
					end
				end
			end
		end
	end,
	["enemies stay out of the city and away from doors and people"] = function()
		for id, area in fields do
			if area.levels then
				assert(not Map.inCity(area.x, area.z), id)
				for _, point in Map.wall do
					assert(gap(area.x, area.z, point[1], point[2]) > area.r + 40, `{id} touches the wall`)
				end
				for _, plot in CityPlots.plots do
					local x, z = door(plot)
					assert(gap(area.x, area.z, x, z) > area.r + 40, `{id} is at the door of {plot.name}`)
				end
				for _, who in NpcCast.named do
					local d = gap(area.x, area.z, who.pos.X, who.pos.Z)
					assert(d > area.r + 30, `{id} reaches {who.id}`)
				end
				for other, b in fields do
					assert(other == id or gap(area.x, area.z, b.x, b.z) > area.r + b.r, `{id} overlaps {other}`)
				end
			end
		end
	end,
	["the fields of an island get harder further from the start"] = function()
		local islands, count = {}, 0
		for id, area in fields do
			-- the Red Forest lies off the road, behind a border of its own
			local low = area.levels and not area.boss and id ~= "redroot" and tonumber(string.match(area.levels, "^%d+"))
			if low then
				local island = Ferry.nearest(area.x, area.z).island
				islands[island] = islands[island] or {}
				table.insert(
					islands[island],
					{ id = id, low = low, far = gap(area.x, area.z, Map.spawn[1], Map.spawn[2]) }
				)
				count += 1
			end
		end
		assert(count == 6, count)
		for _, name in { "City of Aster", "Elderwood", "The Forge", "Moonmere" } do
			local order = islands[name]
			assert(order, `nothing to hunt on {name}`)
			table.sort(order, function(a, b)
				return a.low < b.low
			end)
			for i = 2, #order do
				assert(order[i].far > order[i - 1].far, `{order[i].id} is nearer than {order[i - 1].id}`)
			end
		end
		for kind, field in hunts do
			assert(areas[field] and areas[field].levels, `{kind} lives in {field}`)
		end
	end,
	["dummies stand on the Barracks Yard, clear of the ring"] = function()
		for _, spot in Map.dummies do
			assert(spot[1] > 745 and spot[1] < 835 and spot[2] > -205 and spot[2] < -167, `{spot[1]}, {spot[2]}`)
			assert(gap(spot[1], spot[2], 795, -186) > 11, "in the ring")
			assert(math.abs(Map.height(spot[1], spot[2]) - 225) < 4, Map.height(spot[1], spot[2]))
		end
	end,
	["ore and crops sit in their field, fish at the waterline"] = function()
		for _, node in Map.nodes do
			local near = false
			for id, area in fields do
				near = near or (not area.levels and gap(node.x, node.z, area.x, area.z) < area.r + 15)
			end
			if node.item == "river_fish" then
				assert(Map.height(node.x, node.z) < 6, `{node.item} at {node.x}, {node.z}`)
			else
				assert(near, `{node.item} is outside every gathering field`)
				assert(Map.kind(node.x, node.z) ~= "sea" and Map.height(node.x, node.z) > 6, node.item)
			end
		end
	end,
	["roads stay on land and lead to every field on their island"] = function()
		for r, road in Map.roads do
			for _, point in road do
				-- a pier is narrower than a cell of the sample
				local dock = Ferry.nearest(point[1], point[2])
				local onPier = gap(point[1], point[2], dock.x, dock.z) < 90
				assert(
					onPier or Map.kind(point[1], point[2]) ~= "sea",
					`road {r} is in the sea at {point[1]}, {point[2]}`
				)
			end
		end
		for id, area in fields do
			local dock = Ferry.nearest(area.x, area.z)
			assert(#Route.find(dock.x, dock.z, area.x, area.z) > 2, `no road to {id}`)
		end
		for _, hall in Map.halls do
			assert(#Route.find(Map.spawn[1], Map.spawn[2], hall.x, hall.z) > 2, `no road to {hall.id}`)
		end
	end,
	["the sampled heights agree with where people stand"] = function()
		local checked = 0
		for _, who in NpcCast.named do
			do
				local h = WorldMap.height(who.pos.X, who.pos.Z)
				assert(math.abs(h - who.pos.Y) < 16, `{who.id} stands at {who.pos.Y}, the map says {h}`)
				checked += 1
			end
		end
		assert(checked > 15, checked)
		assert(WorldMap.height(0, 6500) == 0 and WorldMap.kind(0, 6500) == "sea")
	end,
	["a missed ground cast never answers with a bare 0"] = function()
		local source = fs.readFile("src/server/Services/Ground.luau")
		assert(not string.find(source, "else 0", 1, true) and not string.find(source, "return 0", 1, true))
		assert(string.find(source, "return expected, false", 1, true))
		for id, area in fields do
			assert(id == "lake" or Map.height(area.x, area.z) > 2, id)
		end
	end,
}
