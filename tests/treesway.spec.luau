local Graphics = require("../src/shared/Rules/Graphics")
local Sway = require("../src/shared/Rules/TreeSway")

return {
	["sway is never on below High, and off at High until it fits the GPU budget"] = function()
		assert(Graphics.PRESETS.High.sway == false)
		assert(Graphics.PRESETS.Medium.sway == false and Graphics.PRESETS.Low.sway == false)
	end,
	["the override turns it off with 0 and on with any other number, anything else keeps the preset"] = function()
		assert(Sway.enabled(true, 0) == false and Sway.enabled(false, 1) == true)
		assert(Sway.enabled(true, nil) == true and Sway.enabled(false, "x") == false)
	end,
	["full inside the inner ring, none past the outer, a ramp between"] = function()
		assert(Sway.target(0) == 1 and Sway.target(Sway.INNER) == 1)
		assert(Sway.target(Sway.OUTER) == 0 and Sway.target(1e4) == 0)
		local mid = Sway.target((Sway.INNER + Sway.OUTER) / 2)
		assert(math.abs(mid - 0.5) < 1e-9)
	end,
	["the amplitude eases toward its goal and never overshoots"] = function()
		local amp = 0
		for _ = 1, 600 do
			amp = Sway.ease(amp, 1, 1 / 60)
			assert(amp <= 1)
		end
		assert(amp == 1)
		for _ = 1, 600 do
			amp = Sway.ease(amp, 0, 1 / 60)
			assert(amp >= 0)
		end
		assert(amp == 0)
	end,
	["a tree crossing the outer ring at any speed never jumps: it eases on to rest past the ring"] = function()
		for _, speed in { 16, 32, 80, 400 } do
			local d, amp = Sway.INNER - 1, 1
			local dt = 1 / 60
			while amp > 0 do
				local was = amp
				amp = Sway.ease(amp, Sway.target(d), dt)
				assert(was - amp <= Sway.EASE * dt + 1e-9)
				d += speed * dt
			end
			assert(d < Sway.OUTER + speed * (1 / Sway.EASE) + 1)
		end
	end,
	["at rest the angles are exactly zero"] = function()
		local a, b = Sway.angles(12.3, 0.4, math.rad(1), 0, 1)
		assert(a == 0 and b == 0)
	end,
	["the lean stays inside its limits and the swing stays inside the lean"] = function()
		assert(math.abs(Sway.lean(0.1) - math.rad(Sway.MAX_DEG)) < 1e-9)
		assert(math.abs(Sway.lean(1e5) - math.rad(Sway.MIN_DEG)) < 1e-9)
		for _, seed in { 0, 0.21, 0.5, 0.99 } do
			local lean = Sway.lean(40)
			for t = 0, 60, 0.37 do
				local a, b = Sway.angles(t, seed, lean, 1, 1)
				assert(math.abs(a) <= lean + 1e-9 and math.abs(b) <= lean * Sway.CROSS + 1e-9)
			end
		end
	end,
	["each tree keeps its own steady phase and a slow swing"] = function()
		local h = Sway.hash(-4423.5, -130.7)
		assert(h >= 0 and h < 1 and h == Sway.hash(-4423.5, -130.7))
		assert(Sway.hash(-4423.5, -130.7) ~= Sway.hash(-4970.3, -89.6))
		assert(Sway.hz(0) == Sway.MIN_HZ and Sway.hz(1) == Sway.MAX_HZ)
	end,
	["the swing averages out at the tree's own place"] = function()
		local lean = Sway.lean(30)
		local sum, n = 0, 0
		for t = 0, 600, 1 / 30 do
			local a = Sway.angles(t, 0.37, lean, 1, 1)
			sum += a
			n += 1
		end
		assert(math.abs(sum / n) < lean * 0.02)
	end,
	["the gust level stays between 0 and 1"] = function()
		for t = 0, 120, 0.7 do
			for _, speed in { 0, 10, 50 } do
				local g = Sway.gust(t, speed)
				assert(g >= 0 and g <= 1)
			end
		end
	end,
	["cells are 64 studs and keyed apart"] = function()
		assert(Sway.key(0, 0) == Sway.key(63.9, 63.9))
		assert(Sway.key(0, 0) ~= Sway.key(64, 0) and Sway.key(0, 0) ~= Sway.key(0, 64))
	end,
}
