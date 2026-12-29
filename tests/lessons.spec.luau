local Lessons = require("../src/shared/Rules/Lessons")
local Progression = require("../src/shared/Rules/Progression")

return {
	["what is learned survives the way through the attribute"] = function()
		assert(Lessons.pack({}) == 0 and next(Lessons.unpack(0)) == nil and next(Lessons.unpack("x")) == nil)
		local back = Lessons.unpack(Lessons.pack({ move = true, finisher = true }))
		assert(back.move and back.finisher and not back.attack)
		assert(#Lessons.ORDER == #Lessons.FIRST)
		for _, id in Lessons.ORDER do
			assert(table.find(Lessons.FIRST, id) and Lessons.unpack(Lessons.pack(Lessons.all()))[id], id)
		end
	end,
	["one thing at a time, and nothing before what it builds on"] = function()
		local all = Lessons.all()
		assert(Lessons.pick({}, all, nil, 0) == "move")
		assert(Lessons.pick({ move = true }, all, nil, 0) == "attack")
		assert(Lessons.pick({ move = true, attack = true }, all, nil, 0) == "roll")
		assert(Lessons.pick({ move = true }, { aim = true, finisher = true }, nil, 0) == nil)
		assert(Lessons.pick(all, all, nil, 0) == nil)
	end,
	["a line stays for a while after its moment, not for ever"] = function()
		local known = { move = true, attack = true }
		assert(Lessons.pick(known, {}, "roll", 2) == "roll")
		assert(Lessons.pick(known, {}, "roll", Lessons.STAY + 1) == nil)
		assert(Lessons.pick(known, { roll = true }, "sprint", 1) == "roll")
		known.roll = true
		assert(Lessons.pick(known, {}, "roll", 0) == nil)
	end,
	["the server only takes names it knows and a switch"] = function()
		local s = { lessons = true, learned = {} }
		for _, junk in { "coins", 5, {}, "" } :: { any } do
			assert(not Lessons.request(s, {}, 0, junk))
		end
		assert(not Lessons.request(s, {}, 0, nil))
		assert(Lessons.request(s, {}, 0, "move") and s.learned.move)
		assert(not Lessons.request(s, {}, 0, "move"))
		assert(Lessons.request(s, {}, 0, false) and s.lessons == false)
		assert(Lessons.request(s, {}, 0, true) and s.learned.move, "switching it off and on forgets nothing")
	end,
	["switched on again when all is learned it starts over"] = function()
		local s = { lessons = false, learned = Lessons.all() }
		assert(Lessons.request(s, {}, 0, true) and next(s.learned) == nil)
	end,
	["a flood changes nothing"] = function()
		local s, times, taken = { lessons = true, learned = {} }, {}, 0
		for i = 1, 100 do
			if Lessons.request(s, times, 0, i % 2 == 0) then
				taken += 1
			end
		end
		assert(taken <= 8)
	end,
	["new accounts are taught, whoever has played before is not"] = function()
		local new = Progression.newAccount() :: any
		Progression.migrateAccount(new)
		assert(new.settings.lessons == true and next(new.settings.learned) == nil)

		local old = Progression.newAccount() :: any
		old.version, old.settings, old.gems = 3, { graphics = "Low" }, 12
		old.slots[1].level = 7
		-- the store fills missing fields from a new account before the migration runs
		old.settings.lessons, old.settings.learned = true, {}
		Progression.migrateAccount(old)
		assert(old.version == 4 and old.gems == 12 and old.settings.graphics == "Low")
		assert(old.settings.learned.finisher and old.settings.lessons)

		local fresh = Progression.newAccount() :: any
		fresh.version, fresh.settings = 3, { graphics = "High" }
		Progression.migrateAccount(fresh)
		assert(next(fresh.settings.learned) == nil, "an account that never played gets the lessons")
	end,
	["a second load keeps what was learned"] = function()
		local a = Progression.newAccount() :: any
		a.settings.learned.move, a.settings.learned.nonsense, a.settings.lessons = true, true, false
		Progression.migrateAccount(a)
		assert(a.settings.learned.move and not a.settings.learned.nonsense and a.settings.lessons == false)
		a.settings.learned = "junk"
		Progression.migrateAccount(a)
		assert(next(a.settings.learned) == nil)
	end,
}
