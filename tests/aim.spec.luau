local Aim = require("../src/shared/Rules/Aim")

return {
	["nothing goes off without aiming first"] = function()
		local state = Aim.new()
		assert(Aim.refuse(state, "shot", 10, 0, 0, -20, 0) == "not aiming")
		assert(Aim.begin(state, 10))
		assert(Aim.refuse(state, "shot", 10.1, 0, 0, -20, 0) == nil)
		assert(Aim.refuse(state, "rocket", 10.1, 0, 0, -20, 0) == "kind")
		Aim.finish(state, 10.2)
		assert(Aim.refuse(state, "shot", 10.3, 0, 0, -20, 0) == "not aiming")
	end,
	["it cannot be held for ever, nor started again at once"] = function()
		local state = Aim.new()
		Aim.begin(state, 10)
		assert(not Aim.holding(state, 13) and Aim.refuse(state, "shot", 13, 0, 0, -20, 0) == "not aiming")
		assert(Aim.finish(state, 40) == Aim.LONGEST)
		assert(not Aim.begin(state, 40.1) and Aim.begin(state, 40.5))
		assert(Aim.finish(Aim.new(), 5) == 0)
	end,
	["enemies out of reach, behind or nowhere are refused"] = function()
		local state = Aim.new()
		Aim.begin(state, 10)
		assert(Aim.refuse(state, "strike", 10, 0, 0, -40, 3) == "too far")
		assert(Aim.refuse(state, "strike", 10, 0, 0, -34, 3) == nil)
		assert(Aim.refuse(state, "shot", 10, 0, 0, 20, 0) == "behind")
		assert(Aim.refuse(state, "shot", 10, 0 / 0, 0, -20, 0) == "too far")
		assert(Aim.refuse(state, "shot", 10, math.huge, 0, -20, 0) == "too far")
	end,
	["asking all the time does not give more shots"] = function()
		local state, now, shots = Aim.new(), 0, 0
		while now < 20 do
			now += 0.01
			if not Aim.holding(state, now) then
				Aim.finish(state, now)
			end
			Aim.begin(state, now)
			if Aim.refuse(state, "shot", now, 0, 0, -20, 0) == nil then
				Aim.use(state, "shot", now)
				shots += 1
			end
		end
		assert(shots <= 20 / Aim.WAYS.shot.cooldown + 1, shots)
	end,
	["the enemy nearest to the crosshair is chosen and kept"] = function()
		local seen = { { 6, 0, -30 }, { 1, 0, -30 }, { 0, 0, 20 }, { 0.5, 0, -300 } }
		assert(Aim.pick(seen, 70) == 2)
		assert(Aim.pick({ { 0, 0, 20 } }, 70) == nil and Aim.pick({ { 30, 0, -30 } }, 70) == nil)
		-- two that stand close together do not take turns
		assert(Aim.pick({ { 1, 0, -30 }, { -1.2, 0, -30 } }, 70, 2) == 2)
	end,
	["a strike ends at arm's length"] = function()
		assert(Aim.path(20) == 16 and Aim.path(2) == 0)
		assert(Aim.damage("strike", 10, 10, 0, 1) > Aim.damage("shot", 10, 10, 0, 1))
	end,
}
