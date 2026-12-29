local fs = require("@lune/fs")
local BladePath = require("../src/shared/Rules/BladePath")
local CameraRules = require("../src/shared/Rules/CameraRules")
local ComboCount = require("../src/shared/Rules/ComboCount")
local Flinch = require("../src/shared/Rules/Flinch")
local Impact = require("../src/shared/Rules/Impact")
local Shake = require("../src/shared/Rules/Shake")

return {
	["the shake never turns the view more than 3 degrees and does not jump"] = function()
		local state, before = Shake.new(), nil
		local worst, seen = 0, 0
		for _ = 1, 2000 do
			Shake.add(state, 5)
			local x, y, z = Shake.angles(state)
			local size = math.sqrt(x * x + y * y + z * z)
			assert(size <= Shake.MAX, size)
			seen = math.max(seen, size)
			if before then
				worst = math.max(worst, math.abs(x - before))
			end
			before = x
			Shake.step(state, 1 / 240)
		end
		assert(seen > 1.5, seen)
		-- noise that is new every frame would move by up to twice its size
		assert(worst < 0.5, worst)
	end,
	["shakes do not add up, the strongest counts"] = function()
		local state = Shake.new()
		Shake.add(state, 0.5)
		Shake.add(state, 0.3)
		Shake.add(state, 0.5)
		assert(state.trauma == 0.5)
		Shake.step(state, 1)
		assert(state.trauma == 0 and Shake.angles(state) == 0)
	end,
	["bigger kicks give a bigger shake"] = function()
		assert(Shake.trauma(0) == 0 and Shake.trauma(9) == 1)
		assert(Shake.trauma(0.25) > 0.25 and Shake.trauma(0.25) < Shake.trauma(0.5))
	end,
	["hit stop grows with strength and stays in its frames"] = function()
		local frames = { light = { 2, 4 }, heavy = { 6, 10 }, finisher = { 9, 12 } }
		for strength, range in frames do
			for _, given in { false, 0, 0.05, 0.1, 9 } do
				local stop = Impact.stop(strength, given or nil) * 60
				assert(stop >= range[1] - 1e-6 and stop <= range[2] + 1e-6, `{strength} {stop}`)
			end
		end
		assert(Impact.FEEL.light.trauma < Impact.FEEL.heavy.trauma)
		assert(Impact.FEEL.heavy.trauma < Impact.FEEL.finisher.trauma)
	end,
	["only the last blow of a move is a big one"] = function()
		assert(Impact.strength("heavy", false, 1, 3) == "light")
		assert(Impact.strength("heavy", false, 3, 3) == "heavy")
		assert(Impact.strength("slam", true, 3, 3) == "finisher")
		assert(Impact.strength("light", false, 1, 1) == "light")
		assert(Impact.strength(nil, nil, 1, 1) == "light")
	end,
	["a second never stands still for more than a quarter"] = function()
		local spent, given = {}, {}
		for i = 0, 200 do
			local now = i * 0.05
			table.insert(given, { now, Impact.allow(spent, now, 0.07) })
		end
		for _, from in given do
			local sum = 0
			for _, one in given do
				if one[1] >= from[1] and one[1] < from[1] + 0.999 then
					sum += one[2]
				end
			end
			assert(sum <= Impact.BUDGET + 1e-6, sum)
		end
	end,
	["fifty blows count to fifty, five light the weapon"] = function()
		local state, now = ComboCount.new(), 10
		for i = 1, 50 do
			now += 0.4
			assert(ComboCount.hit(state, now) == i)
			assert(ComboCount.lit(state, now) == (i >= 5), i)
		end
		assert(ComboCount.value(state, now + 2.9) == 50 and ComboCount.value(state, now + 3.1) == 0)
		assert(ComboCount.hit(state, now + 4) == 1 and state.best == 50)
		ComboCount.reset(state)
		assert(ComboCount.value(state, now + 4) == 0 and not ComboCount.lit(state, now + 4))
	end,
	["the blade is looked at 120 times a second of the clip, also on slow frames"] = function()
		for _, frame in { 1 / 240, 1 / 60, 1 / 30, 1 / 10 } do
			local before = 0.2
			local times = BladePath.times(0.2, 0.2 + frame, BladePath.STEP)
			assert(math.abs(times[#times] - 0.2 - frame) < 1e-9)
			for _, t in times do
				assert(t > before and t - before <= BladePath.STEP + 1e-6)
				before = t
			end
		end
		assert(#BladePath.times(0.3, 0.3, BladePath.STEP) == 0)
	end,
	["the ribbon stands for two frames, is never white for long and is gone in time"] = function()
		assert(BladePath.see(0, 1, 0.1) == 0.1 and BladePath.see(2 / 60, 1, 0.1) == 0.1)
		assert(BladePath.see(BladePath.LIFE, 1, 0.1) == 1 and BladePath.see(BladePath.LIFE, 0, 0.1) == 1)
		assert(BladePath.hot(0) == 1 and BladePath.hot(0.04) == 0)
		-- even when the longest hit stop holds it right at the end of the swing
		local age, t = 0, 0
		while age < BladePath.LIFE do
			t += 1 / 240
			age += (if t <= 0.2 then BladePath.HELD else 1) / 240
		end
		assert(t <= 0.3, t)
	end,
	["walls push the camera, leaves and poles do not"] = function()
		assert(CameraRules.solid(1, 20, 30, true, 0, false))
		assert(not CameraRules.solid(1, 20, 30, false, 0, false))
		assert(not CameraRules.solid(1, 20, 30, true, 0.95, false))
		assert(not CameraRules.solid(12, 9, 12, true, 0, true))
		assert(not CameraRules.solid(1.5, 20, 1.5, true, 0, false))
	end,
	["something tall is seen from further away, up to a limit"] = function()
		assert(CameraRules.tall(6, 5) == 0)
		local more, want = CameraRules.tall(20, 10)
		assert(more > 3 and want == 1)
		assert(select(2, CameraRules.tall(20, 60)) == 0)
		assert(
			CameraRules.lift(20, 10, 0) > 0 and CameraRules.lift(5, 40, 0) == 12 and CameraRules.lift(20, -5, 0) == 0
		)
	end,
	["a part left at the origin of the world does not make an enemy fill the picture"] = function()
		local x, y, z =
			CameraRules.size({ { 0, 0, 0, 2, 4, 1 }, { 1, 3, 0, 2, 2, 2 }, { 6795, -96, -216, 0.1, 0.1, 0.1 } })
		assert(x == 5 and y == 9 and z == 4, `{x} {y} {z}`)
		assert(CameraRules.size({ { 5000, 0, 0, 1, 1, 1 } }) == 0)
		-- the eyes are the parts that were left there, they are only in the body while they glow
		local body = fs.readFile("src/client/MobBody.luau")
		assert(string.find(body, "Parent = if share > 0 then body.folder else nil", 1, true))
	end,
	["who stands between camera and player is in the way, who fights him is not"] = function()
		local eye, body = { 0, 4, 11 }, { 0, 1.6, 0 }
		assert(CameraRules.between(eye, body, { 0, 4, 5 }, 2, 4) < 0)
		assert(CameraRules.between(eye, body, { 0, 4, 11 }, 2, 4) < 0)
		assert(CameraRules.between(eye, body, { 0, 4, -5 }, 2, 4) > CameraRules.LEAVE)
		assert(CameraRules.between(eye, body, { 7, 4, 5 }, 2, 4) > CameraRules.LEAVE)
		-- one that charges past at 40 studs a second is seen before it is there
		local ahead = 40 * CameraRules.AHEAD
		assert(CameraRules.between(eye, body, { 0, 4, -4 + ahead }, 2, 4) < CameraRules.ENTER)
		assert(CameraRules.LEAVE > CameraRules.ENTER * 2)
	end,
	["a blow is drawn on the skin of a body, on the side that is seen"] = function()
		-- a slime: the attacker and the camera stand at +z
		local x, y, z = Impact.touch({ 0, 1.5, 0 }, 1.7, 1.5, { 0, 3, 4 }, { 1, 5, 15 })
		assert(math.abs(math.sqrt(x * x + z * z) - 1.7) < 1e-6 and z > 1.6)
		assert(y <= 1.5 + 1.5 * 0.6)
		-- something tall is hit where the blade is, not at its middle
		local _, high = Impact.touch({ 0, 8, 0 }, 3, 8, { 0, 3, 6 }, { 0, 5, 16 })
		assert(high >= 4 and high < 8)
		-- standing in the same place gives a place, not a broken number
		local a, b, c = Impact.touch({ 0, 0, 0 }, 1, 2, { 0, 0, 0 }, { 0, 0, 0 })
		assert(a == a and b == b and c == c)
	end,
	["a blow is felt from the side it came from"] = function()
		assert(Flinch.side(0, -5) == "front" and Flinch.side(0, 5) == "back")
		assert(Flinch.side(5, 1) == "right" and Flinch.side(-5, 1) == "left")
	end,
	["the marks of being hurt come fast and leave on time"] = function()
		assert(Flinch.wash(0) == 0 and Flinch.wash(0.05) == 1 and Flinch.wash(0.5) == 0)
		assert(Flinch.chunk(0) == 1 and Flinch.chunk(0.8) == 0)
		assert(Flinch.lean(0.035) == 1 and Flinch.lean(0.25) == 0 and Flinch.LENGTH < Flinch.FREE)
	end,
}
