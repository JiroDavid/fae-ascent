local AirLook = require("../src/shared/Rules/AirLook")

return {
	["the deeper he falls the deeper he lands"] = function()
		assert(AirLook.land(-20) == "land_soft")
		assert(AirLook.land(-53) == "land")
		assert(AirLook.land(-65) == "land_deep")
		assert(AirLook.fall(-53) == "fall")
		assert(AirLook.fall(-120) == "fall_fast")
	end,
	["a dash is shown the way it goes"] = function()
		assert(AirLook.dash(0) == "dash")
		assert(AirLook.dash(math.pi / 2) == "dash_l")
		assert(AirLook.dash(-math.pi / 2) == "dash_r")
		assert(AirLook.dash(math.pi) == "dash_b")
		assert(AirLook.dash(-math.pi) == "dash_b")
	end,
}
