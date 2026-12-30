local Scene = require("../src/shared/Rules/BossScene")
local Creatures = require("../src/shared/Data/Creatures")
local BossFx = require("../src/shared/Data/BossFx")

local tests = {}

tests["only the waking roar is an entrance"] = function()
	assert(Scene.beat("roar", "wake") == "entrance")
	assert(Scene.beat("roar", nil) == nil)
	assert(Scene.beat("kneel", nil) == "break")
	assert(Scene.beat("stagger", nil) == "break")
	assert(Scene.beat("stagger", "heavy") == nil)
	assert(Scene.beat("dead", nil) == "death")
end

tests["a taller boss is seen from further back and higher"] = function()
	local back, up = Scene.frame(7.5, 10)
	local more, higher = Scene.frame(14, 10)
	assert(more > back and higher > up and back >= 1 and more <= 10 and higher <= 2.4)
	assert((Scene.frame(7.5, 30)) > back)
end

tests["the view follows only when the look rests and never swings round"] = function()
	assert(Scene.drift(math.rad(70), 0.5, 1 / 60) == 0)
	assert(Scene.drift(math.rad(70), 2, 1 / 60) > 0)
	assert(Scene.drift(math.rad(-70), 2, 1 / 60) < 0)
	assert(Scene.drift(math.rad(20), 2, 1 / 60) == 0)
	assert(Scene.drift(math.rad(140), 2, 1 / 60) == 0)
end

tests["walking in does not skip the entrance at once"] = function()
	assert(not Scene.skip(0.3, true, true, 0, false))
	assert(Scene.skip(2.6, true, true, 0, false))
	assert(Scene.skip(0.3, true, false, 0, false), "a new step skips")
	assert(Scene.skip(0.3, true, true, 90, false), "another way skips")
	assert(Scene.skip(0.3, false, false, 0, true), "a blow skips")
	assert(not Scene.skip(2, false, false, 0, false))
end

tests["the entrance view ends before it can strike"] = function()
	for _, wake in { 1.7, 1.9, 2.8, 3.5, 6.2 } do
		local begin, hold = Scene.window(wake)
		assert(begin >= 0 and hold >= 1.2 and begin + hold < wake, tostring(wake))
	end
	local begin, hold = Scene.window(6.2)
	assert(begin + hold - 0.6 >= 5.27, "the salute is seen in full")
end

tests["its height fills the same share of the picture whatever its size"] = function()
	local near, far = Scene.distance(7.5, 4, 70), Scene.distance(15, 8, 70)
	assert(math.abs(far - near * 2) < 0.1)
	assert(Scene.distance(5, 14, 70) > Scene.distance(5, 4, 70))
	local a, da = Scene.orbit(0)
	local b, db = Scene.orbit(1)
	assert(math.deg(b - a) > 9 and math.deg(b - a) < 16 and db < da)
end

tests["only a giant moves the camera further out"] = function()
	local factor, up, tilt = Scene.giant(7.5, 5, 6)
	assert(factor == 1 and up == 0 and tilt == 0)
	local close, high, look = Scene.giant(24, 14, 8)
	assert(math.abs(close - 2.1) < 1e-6 and high == 3 and look == 8)
	local far, _, level = Scene.giant(24, 14, 80)
	assert(far < close and far > 1.3 and level == 0)
	assert(Scene.giant(8, 20, 10) > 1, "a wide one counts as well")
end

tests["the lens stands further aside the further back it is"] = function()
	assert(Scene.shoulder(6, 1.78) == 2.2)
	assert(Scene.shoulder(15, 1.78) > 4 and Scene.shoulder(40, 1.78) == 5.5)
	assert(Scene.shoulder(15, 0.6) < Scene.shoulder(15, 1.78), "a phone held upright")
end

tests["the lens is never kept inside a body"] = function()
	local function between(a: number, b: number)
		return function(x: number)
			return x > a and x < b
		end
	end
	assert(Scene.keep(1, between(2, 3)) == 1)
	local near = Scene.keep(1, between(0.8, 1.3))
	assert(near <= 0.8 and near > 0.7)
	assert(Scene.keep(1.35, between(0.8, 1.3)) >= 1.3, "it stays on its side")
	assert(Scene.keep(1, between(0, 2)) == Scene.NEAREST)
end

tests["the slow death is continuous and ends at full pace"] = function()
	assert(math.abs(Scene.slow(0.4999) - Scene.slow(0.5)) < 0.001)
	assert(math.abs((Scene.slow(2) - Scene.slow(1)) - 1) < 1e-9)
	assert(Scene.slow(0.5) < 0.2)
end

tests["an epithet is short and belongs to a boss"] = function()
	for kind, creature in Creatures do
		if creature.epithet then
			assert(#creature.epithet <= 32, kind)
			assert(BossFx[kind] == nil or BossFx[kind].boss, kind)
		end
	end
	assert(Creatures.vaelith.epithet == "the Fallen Warden")
end

return tests
