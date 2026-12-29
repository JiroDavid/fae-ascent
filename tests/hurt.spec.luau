local Hurt = require("../src/shared/Rules/Hurt")

return {
	["no storm of blows holds a player for more than a second"] = function()
		for _, every in { 0.05, 0.2, 0.4, 0.49 } do
			local state, held, longest, til = Hurt.new(), 0, 0, 0
			for frame = 0, 60 * 30 do
				local now = frame / 60
				if now % every < 1 / 60 then
					local stagger = Hurt.take(state, "heavy", now)
					if stagger > 0 then
						til = now + stagger
					end
				end
				held = if now < til then held + 1 / 60 else 0
				longest = math.max(longest, held)
			end
			assert(longest <= Hurt.MOST + 2 / 60, `held for {longest} s`)
		end
	end,
	["a single blow staggers for its own time, and a rest gives it all back"] = function()
		local state = Hurt.new()
		assert(Hurt.take(state, "light", 0) == 0.25)
		assert(Hurt.take(state, "heavy", 10) == 0.5 and Hurt.take(state, "heavy", 10.5) == 0.5)
		assert(Hurt.take(state, "heavy", 11) == 0 and Hurt.take(state, "heavy", 12.4) == 0)
		assert(Hurt.take(state, "heavy", 12.6) == 0.5)
	end,
}
