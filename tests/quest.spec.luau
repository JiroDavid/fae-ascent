local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")

local function kill(p, times)
	for _ = 1, times do
		Quest.record(p, { kind = "kill", target = "slime" })
	end
end

local function finishFirst(p)
	Quest.accept(p, "first_blade")
	kill(p, 3)
	Quest.turnIn(p, "first_blade", "guide")
end

return {
	["accepting the first quest gives the sword"] = function()
		local p = Progression.newProfile()
		assert(Quest.accept(p, "first_blade") and p.weapon.id == "starter_sword")
		assert(not Quest.accept(p, "first_blade"))
	end,
	["turn in pays once"] = function()
		local p = Progression.newProfile()
		assert(Quest.accept(p, "first_blade"))
		kill(p, 3)
		assert(Quest.turnIn(p, "first_blade", "guide"))
		assert(not Quest.turnIn(p, "first_blade", "guide") and p.coins == 20)
		assert(not Quest.accept(p, "first_blade"))
	end,
	["unfinished quest cannot be turned in"] = function()
		local p = Progression.newProfile()
		Quest.accept(p, "first_blade")
		kill(p, 2)
		assert(not Quest.turnIn(p, "first_blade", "guide") and p.coins == 0)
	end,
	["locked quest and wrong npc refused"] = function()
		local p = Progression.newProfile()
		assert(not Quest.accept(p, "sharper_edge"))
		assert(not Quest.accept(p, "nonsense"))
		Quest.accept(p, "first_blade")
		kill(p, 3)
		assert(not Quest.turnIn(p, "first_blade", "cook"))
	end,
	["any one gathered food or ore counts"] = function()
		local p = Progression.newProfile()
		finishFirst(p)
		p.quests.done.sharper_edge = true
		assert(Quest.accept(p, "earn_supper"))
		local changed = Quest.record(p, { kind = "gather", target = "copper_ore" })
		assert(changed[1] == "earn_supper" and Quest.turnIn(p, "earn_supper", "cook"))
	end,
	["upgrading before taking the quest still counts"] = function()
		local p = Progression.newProfile()
		finishFirst(p)
		p.weapon.upgrade = 1
		assert(Quest.accept(p, "sharper_edge") and Quest.turnIn(p, "sharper_edge", "blacksmith"))
	end,
	["a talk quest aimed at its own giver can be handed in straight away"] = function()
		local p = Progression.newProfile()
		p.quests.done.earn_supper = true
		assert(Quest.accept(p, "shadow_at_gate"))
		assert(p.quests.active.shadow_at_gate == 1)
		assert(Quest.turnIn(p, "shadow_at_gate", "tower_keeper"))
	end,
}
