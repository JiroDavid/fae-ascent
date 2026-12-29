local Sprint = require("../src/shared/Rules/Sprint")

local FRAME = 1 / 60

return {
	["the stick all the way for 0.35 seconds is a sprint, and stays one until it is let back"] = function()
		local held, on, t = 0, false, 0
		while not on do
			held, on = Sprint.push(held, 1, FRAME)
			t += FRAME
			assert(t < 1)
		end
		assert(math.abs(t - 0.35) < 0.03, tostring(t))
		held, on = Sprint.push(held, 0.85, FRAME)
		assert(on, "a thumb is never quite still")
		held, on = Sprint.push(held, 0.5, FRAME)
		assert(not on and held == 0)
	end,
	["a short push and a stick that is not all the way are a walk"] = function()
		local held, on = 0, false
		for i = 1, 600 do
			held, on = Sprint.push(held, if i % 15 == 0 then 0.6 else 1, FRAME)
			assert(not on)
		end
		held = 0
		for _ = 1, 600 do
			held, on = Sprint.push(held, 0.9, FRAME)
			assert(not on)
		end
	end,
}
