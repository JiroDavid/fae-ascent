local DayCycle = require("../src/shared/Rules/DayCycle")

local DAY, NIGHT = DayCycle.DAY_SECONDS, DayCycle.NIGHT_SECONDS

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 0.01
end

return {
	["daylight runs from 6 to 18, then the night from 18 to 6"] = function()
		assert(near(DayCycle.read(0).clock, 6))
		assert(near(DayCycle.read(DAY / 2).clock, 12))
		assert(near(DayCycle.read(DAY).clock, 18))
		assert(near(DayCycle.read(DAY + NIGHT / 2).clock, 0))
		assert(near(DayCycle.read(DAY + NIGHT).clock, 6))
	end,
	["each part of the day has its name"] = function()
		assert(DayCycle.phase(6) == "dawn" and DayCycle.phase(12) == "day")
		assert(DayCycle.phase(18) == "dusk" and DayCycle.phase(23) == "night" and DayCycle.phase(3) == "night")
	end,
	["nights are counted, so a boss can ask for every third one"] = function()
		assert(DayCycle.read(10).night == 0)
		assert(DayCycle.read(DAY + NIGHT - 1).night == 0)
		assert(DayCycle.read((DAY + NIGHT) * 3 + DAY + 5).night == 3)
	end,
	["between() handles a window that crosses midnight"] = function()
		assert(DayCycle.between(23, 22, 2) and DayCycle.between(1, 22, 2))
		assert(not DayCycle.between(3, 22, 2) and DayCycle.between(12, 9, 14))
	end,
	["night level is 0 by day, 1 at night and in between at dusk"] = function()
		assert(DayCycle.nightness(12) == 0 and DayCycle.nightness(0) == 1)
		local dusk = DayCycle.nightness(18)
		assert(dusk > 0.2 and dusk < 0.8, dusk)
	end,
}
