local Traverse = require("../src/shared/Rules/Traverse")

local function edge(change)
	local out = {
		height = 5,
		face = 0,
		top = 1,
		depth = 4,
		room = true,
		past = true,
		clear = true,
		noClimb = false,
	}
	for key, value in change do
		out[key] = value
	end
	return out
end

return {
	["thirty edges: ten good ones, twenty that must be left alone"] = function()
		local good = {
			{ { height = 0.6 }, true, "step" },
			{ { height = 1.79 }, false, "step" },
			{ { height = 1.8 }, true, "vault" },
			{ { height = 2.5, depth = 0.4 }, true, "vault" },
			{ { height = 3.5, past = false }, false, "vault" },
			{ { height = 3.6 }, true, "mantle" },
			{ { height = 7.5 }, true, "mantle" },
			{ { height = 5, face = 0.25, top = 0.85 }, true, "mantle" },
			{ { height = 3.6 }, false, "hang" },
			{ { height = 7.4, past = false }, false, "hang" },
		}
		local bad = {
			{ height = 7.6 },
			{ height = 12 },
			{ height = 0 },
			{ height = -2 },
			{ height = 5, room = false },
			{ height = 3.6, room = false },
			{ height = 2, room = false },
			{ height = 5, face = 0.5 },
			{ height = 2, face = 0.31 },
			{ height = 5, face = -0.6 },
			{ height = 5, top = 0.6 },
			{ height = 2, top = 0.79 },
			{ height = 5, depth = 0.5 },
			{ height = 7, depth = 0.9 },
			{ height = 2, depth = 0.5, past = false },
			{ height = 5, clear = false },
			{ height = 2, clear = false },
			{ height = 5, noClimb = true },
			{ height = 2, noClimb = true },
			{ height = 0.8, noClimb = true },
		}
		assert(#good == 10 and #bad == 20)
		for i, case in good do
			local kind, why = Traverse.classify(edge(case[1]), case[2])
			assert(kind == case[3], `good {i}: {kind} {why}`)
		end
		for i, case in bad do
			for _, climbing in { true, false } do
				local kind, why = Traverse.classify(edge(case), climbing)
				assert(kind == nil and why, `bad {i}: {kind}`)
			end
		end
	end,
	["a flight ends exactly on the marker, in 0.40 to 0.55 seconds"] = function()
		for _, to in { { 5, 0 }, { 12, 4 }, { 20, -10 }, { 27, 5 }, { 10, 14 }, { 6, -20 } } do
			local arc = assert(Traverse.arc(to[1], to[2], 196.2))
			assert(arc.time >= 0.4 and arc.time <= 0.55)
			local along, up = Traverse.at(arc, arc.time)
			assert(math.abs(along - to[1]) < 1e-6 and math.abs(up - to[2]) < 1e-6)
		end
		-- the worked example of the research note
		local arc = { time = 0.45, up = 196.2 * 0.45 / 2, along = 0, gravity = 196.2 }
		local _, peak = Traverse.at(arc, 0.225)
		assert(math.abs(peak - 4.97) < 0.01)
	end,
	["markers too far, too near or too high are refused, and no flight is too fast"] = function()
		assert(not Traverse.arc(28.1, 0, 196.2) and not Traverse.arc(2, 0, 196.2) and not Traverse.arc(5, 17, 196.2))
		for flat = 4, 28 do
			assert((Traverse.arc(flat, 0, 196.2) :: any).along <= 65)
		end
	end,
	["the marker in the middle of the screen wins, a glance aside is not enough"] = function()
		local ahead = Traverse.score({ look = 1, way = 1, far = 14 })
		assert(math.abs(ahead - 0.9) < 1e-6)
		assert(Traverse.score({ look = 0.99, way = 0, far = 10 }) > 0.45)
		assert(Traverse.score({ look = 0.3, way = 0.2, far = 10 }) < 0.45)
		assert(Traverse.score({ look = -1, way = -1, far = 28 }) == 0)
	end,
	["the chosen marker is kept until another is better by a tenth"] = function()
		assert(Traverse.choose({ a = 0.6, b = 0.65 }, "a") == "a")
		assert(Traverse.choose({ a = 0.6, b = 0.71 }, "a") == "b")
		assert(Traverse.choose({ a = 0.6, b = 0.65 }, nil) == "b")
		assert(Traverse.choose({ a = 0.4, b = 0.46 }, "a") == "b")
		assert(Traverse.choose({ a = 0.44 }, "a") == nil)
		assert(Traverse.choose({ b = 0.5 }, "gone") == "b")
	end,
	["the jump key: coyote off an edge, double in the air, kept for the landing"] = function()
		local function press(change)
			local air = { grounded = false, time = 0.4, jumped = true, used = false, landing = math.huge }
			for key, value in change do
				air[key] = value
			end
			return Traverse.press(air)
		end
		assert(press({ grounded = true }) == nil)
		assert(press({ time = 0.08, jumped = false }) == "coyote")
		assert(press({ time = 0.11, jumped = false }) == nil)
		assert(press({ time = 0.05 }) == nil)
		assert(press({}) == "double" and press({ jumped = false }) == "double")
		assert(press({ landing = 0.1 }) == "buffer" and press({ used = true }) == "buffer")
	end,
	["a leftover error is gone at the end of its window"] = function()
		assert(Traverse.ease(0.1, 0.1, 0.3) == 0 and Traverse.ease(0.3, 0.1, 0.3) == 1)
		assert(math.abs(Traverse.ease(0.2, 0.1, 0.3) - 0.5) < 1e-6 and Traverse.ease(5, 0, 0) == 1)
	end,
}
