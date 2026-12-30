local roblox = require("@lune/roblox")
local fs = require("@lune/fs")
local luau = require("@lune/luau")

local Vector3 = roblox.Vector3
local NightPools = luau.load(fs.readFile("src/shared/Rules/NightPools.luau"), { environment = { Vector3 = Vector3 } })()

local function at(x)
	return { at = Vector3.new(x, 0, 0) }
end

return {
	["the nearest sources get the lights, no two pools running together"] = function()
		local picked = NightPools.pick({ at(60), at(10), at(14), at(30), at(500) }, {}, Vector3.zero, 3, 120, 9)
		assert(#picked == 3 and picked[1] == 2 and picked[2] == 4 and picked[3] == 1)
	end,
	["none beside a lamp that is already lit, and never more than asked"] = function()
		local lit = { Vector3.new(12, 0, 0) }
		local picked = NightPools.pick({ at(10), at(40), at(60) }, lit, Vector3.zero, 1, 120, 9)
		assert(#picked == 1 and picked[1] == 2)
	end,
}
