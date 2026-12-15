local Weather = require("../src/shared/Rules/Weather")

local SLOT = Weather.SLOT_SECONDS

return {
	["every slot is sunny, rainy or spring, and all three turn up"] = function()
		local seen = {}
		for slot = 0, 200 do
			seen[Weather.kindOf(slot)] = true
		end
		assert(seen.sunny and seen.rain and seen.spring)
	end,
	["it never rains twice in a row"] = function()
		for slot = 1, 500 do
			assert(not (Weather.kindOf(slot) == "rain" and Weather.kindOf(slot - 1) == "rain"), slot)
		end
	end,
	["weather fades in and out at the slot edges"] = function()
		for slot = 0, 60 do
			if Weather.kindOf(slot) == "rain" then
				assert(Weather.read(slot * SLOT).rain < 0.01)
				assert(Weather.read(slot * SLOT + SLOT / 2).rain > 0.99)
				assert(Weather.read(slot * SLOT + SLOT - 1).rain < 0.05)
				assert(Weather.read(slot * SLOT + SLOT / 2).spring == 0)
				return
			end
		end
		error("no rain in 60 slots")
	end,
	["thunder only flashes in heavy rain, and flashes do happen"] = function()
		assert(Weather.flash(1234, 0) == 0 and Weather.flash(1234, 0.5) == 0)
		local flashes = 0
		for t = 0, 600, 0.05 do
			local f = Weather.flash(t, 1)
			assert(f >= 0 and f <= 1)
			if f > 0.9 then
				flashes += 1
			end
		end
		assert(flashes > 3, flashes)
	end,
	["the same second gives the same sky"] = function()
		assert(Weather.read(9999.5).rain == Weather.read(9999.5).rain)
		assert(Weather.flash(500.2, 1) == Weather.flash(500.2, 1))
	end,
}
