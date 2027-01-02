local Features = require("../src/shared/Features")
local Quests = require("../src/shared/Data/Quests")
local Balance = require("../src/shared/Rules/Balance")
local Lessons = require("../src/shared/Rules/Lessons")
local Opening = require("../src/shared/Rules/Opening")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")

local function fresh(): any
	local p = Progression.newProfile() :: any
	p.race = "terran"
	return p
end

local function flag(name: string): any
	return {
		FindFirstChild = function(_, wanted)
			return (wanted == name or wanted == "CombatMode" or wanted == "QuestsMode")
					and {
						Value = true,
						IsA = function()
							return true
						end,
					}
				or nil
		end,
	}
end

return {
	["the switch is off unless somebody sets it"] = function()
		assert(not Features.read(nil).OpeningMode and not Features.read(flag("x")).OpeningMode)
		assert(Features.read(flag("OpeningMode")).OpeningMode and Features.read(flag("LabMode")).OpeningMode)
	end,
	["a new player is shown it once, an old save never"] = function()
		assert(Opening.due(fresh()))
		local p = fresh()
		p.race = ""
		assert(not Opening.due(p), "before the race")
		for _, change in
			{
				function(q)
					q.quests.active.first_blade = 0
				end,
				function(q)
					q.quests.done.first_blade = true
				end,
				function(q)
					q.level = 2
				end,
				function(q)
					q.quests.opening = true
				end,
			}
		do
			local old = fresh()
			change(old)
			assert(not Opening.due(old))
		end
	end,
	["the new order: a second enemy before any errand, errands beside the line"] = function()
		local order = Quest.chain(true)
		assert(order[1] == "first_blade" and order[2] == "road_trouble" and order[3] == "sharper_edge")
		assert(order[4] == "iron_over_wood" and order[5] == "first_crossing")
		assert(order[#order] == "shadow_at_gate" and order[#order - 1] == "earn_supper")
		local count = 0
		for _, quest in Quests do
			count += if quest.line then 0 else 1
		end
		assert(#order == count, "a quest is lost")
		assert(not table.find(Quest.chain(false), "road_trouble") and #Quest.chain(false) == count - 1)
	end,
	["whoever was further already loses nothing and is not sent back"] = function()
		local p = fresh()
		p.quests.done = { first_blade = true, sharper_edge = true }
		assert(not Quest.available(p, "road_trouble", true))
		assert(Quest.available(p, "earn_supper", true) and Quest.available(p, "iron_over_wood", true))
		assert(Quest.available(p, "shadow_at_gate", true))
		p.quests.done = { first_blade = true }
		assert(Quest.available(p, "road_trouble", true) and not Quest.available(p, "road_trouble", false))
		assert(Quest.available(p, "sharper_edge", false) and not Quest.available(p, "sharper_edge", true))
	end,
	["the runner cannot take him below the floor"] = function()
		local took, met = Opening.spare(100, 100, 10)
		assert(took == 10 and not met)
		took, met = Opening.spare(20, 100, 30)
		assert(took == 5 and met)
		took, met = Opening.spare(10, 100, 30)
		assert(took == 0 and met)
	end,
	["the duel ends kindly after a minute, never under a fight"] = function()
		assert(not Opening.over(30, 30, 90))
		assert(Opening.over(61, 25, 5) and Opening.over(61, 1, 60))
		assert(not Opening.over(90, 3, 6) and Opening.over(151, 0, 2))
	end,
	["a beginner's fight is about forty seconds"] = function()
		local seconds = Opening.SECONDS
		local health = Balance.output(1, 10, Opening.CONTACT) * seconds
		assert(health > 200 and health < 2500, tostring(health))
	end,
	["the guard is the last lesson and comes after the first swing"] = function()
		assert(Lessons.ORDER[#Lessons.ORDER] == "parry")
		assert(Lessons.pick({ move = true }, { parry = true }, nil, 0) == nil)
		assert(Lessons.pick({ move = true, attack = true }, { parry = true, roll = true }, nil, 0) == "roll")
		assert(Lessons.pick({ move = true, attack = true, roll = true }, { parry = true }, nil, 0) == "parry")
	end,
}
