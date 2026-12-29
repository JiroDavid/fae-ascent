local Status = require("../src/shared/Rules/Status")

return {
	["a status counts until it runs out"] = function()
		assert(Status.value(0.2, 10, 9) == 0.2)
		assert(Status.value(0.2, 10, 10) == 0)
		assert(Status.value(nil, nil, 0) == 0)
	end,
	["a weak buff never makes a strong one last longer"] = function()
		local layers = Status.add({}, "damage", 0.4, 10, 0)
		layers = Status.add(layers, "damage", 0.1, 30, 5)
		local top = Status.top(layers, 6)
		assert(top and top.amount == 0.4 and top.ends == 10)
		-- the weak one is still there once the strong one is over
		top = Status.top(layers, 11)
		assert(top and top.amount == 0.1 and top.ends == 30)
		assert(Status.top(layers, 30) == nil)
	end,
	["a weak buff spammed for ever leaves the strong one its own end"] = function()
		local layers = Status.add({}, "haste", 0.5, 8, 0)
		for t = 0.5, 20, 0.5 do
			layers = Status.add(layers, "haste", 0.1, t + 8, t)
			local top = Status.top(layers, t)
			assert(top and top.amount == (if t < 8 then 0.5 else 0.1), `at {t}`)
			assert(#layers <= 2, "old casts pile up")
		end
	end,
	["a cast that can never show is not kept, a longer or stronger one is"] = function()
		local layers = Status.add({}, "slow", 0.5, 10, 0)
		assert(#Status.add(layers, "slow", 0.3, 9, 0) == 1)
		assert(#Status.add(layers, "slow", 0.5, 10, 0) == 1)
		local stronger = Status.add(layers, "slow", 0.6, 12, 0)
		assert(#stronger == 1 and stronger[1].amount == 0.6 and stronger[1].ends == 12)
	end,
	["no buff gets past its cap"] = function()
		local top = Status.top(Status.add({}, "damage", 0.9, 20, 0), 1)
		assert(top and top.amount == 0.5)
	end,
	["a shield soaks up blows until it breaks"] = function()
		local left, rest = Status.absorb(30, 20)
		assert(left == 10 and rest == 0)
		left, rest = Status.absorb(10, 25)
		assert(left == 0 and rest == 15)
		left, rest = Status.absorb(0, 5)
		assert(left == 0 and rest == 5)
	end,
	["armour and a weakened foe soften a blow, never below a fifth"] = function()
		assert(math.abs(Status.incoming(100, 0.25, 0, 0) - 75) < 1e-6)
		assert(math.abs(Status.incoming(100, 0.5, 0.4, 0) - 30) < 1e-6)
		assert(math.abs(Status.incoming(100, 0.6, 0.6, -0.4) - 20) < 1e-6)
	end,
}
