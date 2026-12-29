local MoveSet = require("../src/shared/Data/MoveSet")
local MoveWire = require("../src/shared/Rules/MoveWire")

local HERE = { 0, 3, 0 }

return {
	["moves that make sense are passed on"] = function()
		assert(MoveWire.check("roll_f", nil, HERE, 1) and MoveWire.check("roll_b", nil, HERE, nil))
		assert(MoveWire.check("stop", nil, HERE, nil))
		assert(MoveWire.check("hop", { 20, 8, 10 }, HERE, 0.5) and MoveWire.check("mantle", { 1, 8, 0 }, HERE, nil))
		assert(MoveWire.check("wall", nil, HERE, -1) and MoveWire.check("dash", nil, HERE, 0))
	end,
	["nonsense is not"] = function()
		local nan = 0 / 0
		for i, bad in
			{
				{ nil, nil, nil },
				{ 5, nil, nil },
				{ "fly", nil, nil },
				{ "roll_f", { 0, 0, 0 }, 0 },
				{ "roll_f", nil, 2 },
				{ "roll_b", nil, 1 },
				{ "hop", nil, 0.5 },
				{ "hop", { 20, 8, 10 }, nil },
				{ "hop", { 20, 8, 10 }, 3 },
				{ "hop", { 200, 8, 10 }, 0.5 },
				{ "hop", { nan, 8, 10 }, 0.5 },
				{ "hop", { math.huge, 8, 10 }, 0.5 },
				{ "hop", { "20", 8, 10 }, 0.5 },
				{ "mantle", { 0, 60, 0 }, nil },
				{ "wall", nil, nan },
				{ "dash", nil, "left" },
			}
		do
			assert(not MoveWire.check(bad[1], bad[2], HERE, bad[3]), i)
		end
	end,
	["every move with a clip of its own has one"] = function()
		for id in MoveWire.MOVES do
			local posed = id == "stop" or id == "dash" or id == "flip" or id == "wall" or id == "glide"
			assert(posed or MoveSet.moves[if id == "hang" then "hang_idle" else id], id)
		end
	end,
}
