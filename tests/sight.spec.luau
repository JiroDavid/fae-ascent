local fs = require("@lune/fs")
local Sight = require("../src/shared/Rules/Sight")

-- a wall across the way at z = -5, from the floor up to this height
local function wall(top: number)
	return function(from: { number }, to: { number }): boolean
		if (from[3] + 5) * (to[3] + 5) >= 0 then
			return false
		end
		local x = (-5 - from[3]) / (to[3] - from[3])
		return from[2] + (to[2] - from[2]) * x < top
	end
end

return {
	["a wall between two bodies stops a blow"] = function()
		assert(not Sight.clear(wall(12), { 0, 3, 0 }, { 0, 3, -9 }))
		assert(Sight.clear(wall(12), { 0, 3, 0 }, { 0, 3, -4 }))
	end,
	["a kerb or a low fence does not"] = function()
		assert(Sight.clear(wall(3.8), { 0, 3, 0 }, { 0, 3, -9 }))
	end,
	["a floor between two storeys stops a blow"] = function()
		local floor = function(from: { number }, to: { number }): boolean
			return (from[2] - 10) * (to[2] - 10) < 0
		end
		assert(not Sight.clear(floor, { 0, 13, 0 }, { 0, 3, -2 }))
	end,
	["a field on the ground is measured from a little above it"] = function()
		assert(not Sight.clear(wall(1), { 0, 0, 0 }, { 0, 0.5, -9 }) == false)
		assert(Sight.clear(wall(2.5), { 0, 0, 0 }, { 0, 3, -9 }, 3))
	end,
	["blows of players and of enemies both look for walls"] = function()
		for _, file in { "CombatService", "MobService" } do
			local source = fs.readFile(`src/server/Services/{file}.luau`)
			assert(string.find(source, "Walls.clear(", 1, true), `{file} hits through walls`)
		end
	end,
}
