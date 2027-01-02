local Items = require("../src/shared/Data/Items")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Race = require("../src/shared/Rules/Race")
local Races = require("../src/shared/Data/Races")
local Skills = require("../src/shared/Data/Skills")

return {
	["nine races, each with its own free weapon"] = function()
		local count, weapons, orders = 0, {}, {}
		for id, race in Races do
			count += 1
			local item = Items[race.training]
			assert(item and item.training and item.weaponType, id)
			assert(not weapons[race.training] and not orders[race.order], id)
			weapons[race.training], orders[race.order] = true, true
		end
		assert(count == 9)
	end,
	["only the rare races have more than 40 stat points"] = function()
		for id, race in Races do
			local s = race.stats
			local expected = if id == "cindren" then 42 elseif id == "umbral" then 41 else 40
			assert(s.strength + s.vitality + s.agility + s.spirit == expected, id)
		end
	end,
	["skills belong to real races and fit their free weapon"] = function()
		for id, skill in Skills do
			local race = Races[skill.race]
			assert(race, id)
			assert(not skill.weapon or Items[race.training].weaponType == skill.weapon, id)
		end
	end,
	["picking a race gives its tree and wooden weapon"] = function()
		local p = Progression.newProfile()
		assert(Race.choose(p, "cindren", false))
		assert(p.race == "cindren" and p.weapon.id == "training_greatsword")
		assert(p.skills.unlocked.cindren_emberblood)
	end,
	["a race is picked once unless changing is allowed"] = function()
		local p = Progression.newProfile()
		assert(not Race.choose(p, "nonsense", true) and p.race == "")
		assert(Race.choose(p, "cindren", false))
		assert(not Race.choose(p, "undra", false) and p.race == "cindren")
		assert(not Race.choose(p, "cindren", true))
		assert(Race.choose(p, "undra", true) and p.weapon.id == "training_umbrella")
	end,
	["an earned weapon is never swapped away"] = function()
		local p = Progression.newProfile()
		Items.test_relic = { name = "Relic", attack = 50, weaponType = "greatsword" }
		p.weapon.id = "test_relic"
		local ok = Race.choose(p, "cindren", false)
		Items.test_relic = nil
		assert(ok and p.weapon.id == "test_relic")
	end,
	["the first quest does not take the race weapon away"] = function()
		local p = Progression.newProfile()
		Race.choose(p, "cindren", false)
		assert(Quest.accept(p, "first_blade") and p.weapon.id == "training_greatsword")
	end,
}
