local fs = require("@lune/fs")
local Perches = require("../src/shared/Data/Perches")
local Traverse = require("../src/shared/Rules/Traverse")
local WorldMap = require("../src/shared/Data/WorldMap")

local GRAVITY = 196.2

local function hop(a, b)
	local flat = math.sqrt((a[1] - b[1]) ^ 2 + (a[3] - b[3]) ^ 2)
	return Traverse.arc(flat, b[2] - a[2], GRAVITY)
end

return {
	["there are 25 to 40 markers, on every island"] = function()
		local count, islands = 0, {}
		for _, route in Perches.routes do
			count += #route.points
			islands[route.island] = true
			for _, point in route.points do
				assert(WorldMap.island(point.at[1], point.at[3]) == route.island, `{route.id} is not on {route.island}`)
			end
		end
		assert(count >= 25 and count <= 40, count)
		for _, name in { "City of Aster", "Elderwood", "The Forge", "Moonmere" } do
			assert(islands[name], name)
		end
	end,
	["every hop is in reach, and back again where the route says so"] = function()
		for _, route in Perches.routes do
			local from = route.start
			for i, point in route.points do
				assert(hop(from, point.at), `{route.id} {i} is out of reach`)
				assert(point.back == false or hop(point.at, from), `{route.id} {i} has no way back`)
				from = point.at
			end
		end
	end,
	["a route starts on the ground or on a marker of another one"] = function()
		for _, route in Perches.routes do
			local s = route.start
			local kind = WorldMap.kind(s[1], s[3])
			local branch = false
			for _, other in Perches.routes do
				for _, point in other.points do
					local p = point.at
					branch = branch or (other ~= route and p[1] == s[1] and p[2] == s[2] and p[3] == s[3])
				end
			end
			assert(branch or (kind ~= "sea" and kind ~= "water" and s[2] > 1), `{route.id} starts in {kind}`)
		end
	end,
	["no two markers are so close that the server or the player mixes them up"] = function()
		local all = {}
		for _, route in Perches.routes do
			for _, point in route.points do
				for _, other in all do
					local d = math.sqrt(
						(point.at[1] - other[1]) ^ 2 + (point.at[2] - other[2]) ^ 2 + (point.at[3] - other[3]) ^ 2
					)
					assert(d >= 7, `{route.id}: {d} studs`)
				end
				table.insert(all, point.at)
			end
		end
	end,
	["no marker lies on something that must not be climbed"] = function()
		assert(#Perches.noClimb > 10)
		for _, path in Perches.noClimb do
			for _, route in Perches.routes do
				for _, point in route.points do
					assert(path ~= point.on, `{route.id} is on {path}`)
				end
			end
		end
	end,
	["they are built only with RoutesMode on"] = function()
		local init = fs.readFile("src/server/init.server.luau")
		local block = string.match(init, "if Features%.Routes then\n(.-)\nend")
		assert(block and string.find(block, "Map.PerchRoutes).build()", 1, true))
		assert(select(2, string.gsub(init, "PerchRoutes", "")) == 1)
	end,
}
