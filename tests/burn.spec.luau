local Burn = require("../src/shared/Rules/Burn")

return {
	["fast hits do not starve a burn"] = function()
		local fires, total, blows = {}, 0, 0
		for step = 0, 100 do
			local now = step * 0.1
			for _, damage in Burn.step(fires, now) do
				total += damage
			end
			if step % 3 == 0 then
				Burn.add(fires, { 10, 10, 10 }, now)
				blows += 1
			end
		end
		assert(blows > 30 and total == 100, `burned for {total} in ten seconds`)
	end,
	["a new blow adds time and heat, never extra ticks at once"] = function()
		local fires = {}
		Burn.add(fires, { 5, 5, 5 }, 0)
		assert(#Burn.step(fires, 0.9) == 0)
		Burn.add(fires, { 8, 8 }, 0.9)
		local first = Burn.step(fires, 1)
		assert(#first == 1 and first[1] == 8)
		assert(Burn.step(fires, 2)[1] == 8 and Burn.step(fires, 3)[1] == 5)
		assert(#fires == 0 and #Burn.step(fires, 9) == 0)
	end,
	["a weak blow does not cool a strong fire"] = function()
		local fires = {}
		Burn.add(fires, { 20, 20 }, 0)
		Burn.add(fires, { 1, 1, 1 }, 0.5)
		assert(Burn.step(fires, 1)[1] == 20 and Burn.step(fires, 2)[1] == 20 and Burn.step(fires, 3)[1] == 1)
	end,
	["a move that stacks lights that many fires and no more"] = function()
		local fires = {}
		for i = 0, 5 do
			Burn.add(fires, { 4, 4 }, i * 0.1, 3)
		end
		assert(#fires == 3)
	end,
}
