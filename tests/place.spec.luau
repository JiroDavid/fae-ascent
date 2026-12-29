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
	["a dock says its own name, and the way ashore from it is no open water"] = function()
		for _, dock in Map.docks do
			for _, spot in { { dock.x, dock.z }, dock.post, dock.berth, table.unpack(dock.pier or {}) } do
				local label = Place.label(spot[1], spot[2])
				assert(label == dock.name, `{dock.id} at {spot[1]}, {spot[2]} is called {label}`)
			end
			for far = 0, 400, 10 do
				local label = Place.label(dock.x - dock.out[1] * far, dock.z - dock.out[2] * far)
				assert(label ~= "Open water", `{dock.id}, {far} studs ashore`)
			end
		end
		assert(Place.label(-1210, 700) == "Open water", "the sea in front of the docks")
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
