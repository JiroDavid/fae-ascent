local Status = require("../src/shared/Rules/Status")

return {
	["a status counts until it runs out"] = function()
		assert(Status.value(0.2, 10, 9) == 0.2)
		assert(Status.value(0.2, 10, 10) == 0)
		assert(Status.value(nil, nil, 0) == 0)
	end,
	["a weaker cast keeps the stronger amount and the later end"] = function()
		local amount, ends = Status.merge("damage", 0.25, 20, 0.15, 12, 5)
		assert(amount == 0.25 and ends == 20)
		amount, ends = Status.merge("damage", 0.15, 8, 0.25, 12, 5)
		assert(amount == 0.25 and ends == 12)
		amount, ends = Status.merge("damage", 0.4, 4, 0.1, 30, 5)
		assert(amount == 0.1 and ends == 30)
	end,
	["buffs from many players stop at a cap"] = function()
		local amount = Status.merge("damage", 0.45, 20, 0.9, 20, 0)
		assert(amount == 0.5)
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
	["an ultimate fills in its own time, faster when blows land, and stops at full"] = function()
		assert(math.abs(Status.charge(0, Status.ULT_TIME / 2, 0) - 50) < 1e-6)
		assert(Status.charge(50, 0, 5) > 50)
		assert(Status.charge(99, 10, 10) == 100)
		assert(Status.ready(100) and not Status.ready(99.9) and not Status.ready(nil))
	end,
}
