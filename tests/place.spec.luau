local fs = require("@lune/fs")

local Map = require("../src/shared/Data/MapLayout")
local Place = require("../src/shared/Rules/Place")

return {
	["a hunting ground is named before the island it lies on"] = function()
		for id, area in Map.areas do
			local at = Place.at(area.x, area.z)
			assert(at and at.r <= area.r, `{id} is hidden by a bigger place`)
		end
	end,
	["the label tells the level of the enemies, and nothing where there are none"] = function()
		for _, area in Map.areas do
			local at = Place.at(area.x, area.z) :: Map.Area
			local label = Place.label(area.x, area.z)
			assert(label == if at.levels then `{at.name}, level {at.levels}` else at.name, label)
		end
		assert(Place.label(-3000, 3000) == "Open water")
	end,
	["every island has a sheet of the map that shows all of its places"] = function()
		-- IslandMap draws, so its numbers are read out of the file
		local views = {}
		for x, z, span in
			string.gmatch(fs.readFile("src/client/IslandMap.luau"), "x = (%-?%d+), z = (%-?%d+), span = (%d+)")
		do
			table.insert(views, { x = tonumber(x), z = tonumber(z), span = tonumber(span) })
		end
		assert(#views == 4)
		for _, list in { Map.areas, Map.docks, Map.halls } :: { any } do
			for _, spot in list do
				local shown = false
				for _, view in views do
					shown = shown or (math.abs(spot.x - view.x) < view.span and math.abs(spot.z - view.z) < view.span)
				end
				assert(shown, `{spot.name} is on no sheet`)
			end
		end
	end,
}
