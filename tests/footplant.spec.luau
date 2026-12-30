local FootPlant = require("../src/shared/Rules/FootPlant")

local function near(a, b, by)
	return math.abs(a - b) < (by or 1e-6)
end

return {
	["on flat ground nothing changes"] = function()
		assert(FootPlant.under(0, 0) == 0 and FootPlant.under(0, 1) == 0)
		assert(FootPlant.sink(0, 0, 1, 1) == 0 and FootPlant.sink(0.2, -0.75, 1, 1) == 0)
		local x, rise, z = FootPlant.tilt(0, 1, 0)
		assert(x == 0 and rise == 0 and z == 0)
	end,
	["who takes part"] = function()
		assert(FootPlant.share("ground", "ground", 0) == 1 and FootPlant.share("ground", "ground", 1) == 0.5)
		assert(FootPlant.share("cast", "m1_1", 0) > 0 and FootPlant.share("cast", "m1_1", 0) < 1)
		assert(
			FootPlant.share("play", "move_land_heavy", 0) == 1 and FootPlant.share("play", "move_crouch_walk", 0) == 1
		)
		for _, clip in { "move_climb", "move_swim", "move_jump_l", "move_crawl", "move_mantle" } do
			assert(FootPlant.share("play", clip, 0) == 0, clip)
		end
		assert(FootPlant.share("roll", "roll", 0) == 0 and FootPlant.share("other", nil, 0) == 0)
	end,
	["a foot that stands is on the step, one that swings is over it"] = function()
		assert(FootPlant.under(0.6, 0) == 0.6 and FootPlant.under(-0.6, 0) == -0.6)
		assert(FootPlant.under(-0.6, 1) == 0)
		for lift = 0, 1.5, 0.05 do
			assert(lift + FootPlant.under(0.8, lift) >= 0.8 - 1e-9, lift)
		end
	end,
	["a wall, a drop and nonsense are no floor"] = function()
		assert(FootPlant.under(nil, 0) == 0 and FootPlant.under(2, 0) == 0 and FootPlant.under(-3, 0) == 0)
		assert(FootPlant.under(0 / 0, 0) == 0)
	end,
	["the pelvis sinks until both legs reach, and never pushes the higher foot into the floor"] = function()
		for apart = 0, 0.95, 0.05 do
			local sink = FootPlant.sink(0, apart, 1, 1)
			assert(apart - sink <= FootPlant.OUT + 1e-9 and -sink >= FootPlant.IN - 1e-9, apart)
		end
		local sink = FootPlant.sink(0, 1.5, 1, 1)
		assert(near(-sink, FootPlant.IN))
		-- a step too high for the leg lifts him, but not while that foot is in the air
		assert(near(FootPlant.sink(0, -1, 1, 1), -0.25) and FootPlant.sink(0, -1, 1, 0) == 0)
	end,
	["on a slope the foot goes up it and lies on it"] = function()
		local a = math.rad(20)
		-- the floor rises towards -Z
		local x, rise, z = FootPlant.tilt(0, math.cos(a), math.sin(a))
		assert(x == 0 and z < 0 and near(rise, -z * math.tan(a)))
		local _, _, steep = FootPlant.tilt(0, math.cos(math.rad(50)), math.sin(math.rad(50)))
		assert(math.abs(steep) <= 2 * math.tan(math.rad(14)) + 1e-9)
		assert(select(2, FootPlant.tilt(1, 0.1, 0)) == 0)
	end,
	["a planted foot follows late, and quickly when he whirls"] = function()
		assert(not FootPlant.steps(0.3, 0.3) and FootPlant.steps(0.6, 0) and FootPlant.steps(0, -0.7))
		assert(FootPlant.time(1.2, 0) < FootPlant.time(0.6, 0))
		assert(near(FootPlant.wrap(math.pi * 2 - 0.1), -0.1) and near(FootPlant.wrap(-math.pi * 2 + 0.1), 0.1))
	end,
}
