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
	assert(Scene.skip(1.3, true, true, 0, false))
	assert(Scene.skip(0.3, true, false, 0, false), "a new step skips")
	assert(Scene.skip(0.3, true, true, 90, false), "another way skips")
	assert(Scene.skip(0.3, false, false, 0, true), "a blow skips")
	assert(not Scene.skip(2, false, false, 0, false))
end

tests["the slow death is continuous and ends at full pace"] = function()
	assert(math.abs(Scene.slow(0.4999) - Scene.slow(0.5)) < 0.001)
	assert(math.abs((Scene.slow(2) - Scene.slow(1)) - 1) < 1e-9)
	assert(Scene.slow(0.5) < 0.2)
end

tests["an epithet is short and belongs to a boss"] = function()
	for kind, creature in Creatures do
		if creature.epithet then
			assert(#creature.epithet <= 24, kind)
			assert(BossFx[kind] == nil or BossFx[kind].boss, kind)
		end
	end
	assert(Creatures.vaelith.epithet == "the Fallen Warden")
end

return tests
