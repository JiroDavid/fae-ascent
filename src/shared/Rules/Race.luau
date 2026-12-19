--!strict
local Items = require("../Data/Items")
local Races = require("../Data/Races")
local Progression = require("./Progression")
local Weapon = require("./Weapon")

local Race = {}

-- sets the race and hands over its free training weapon; earned weapons are never replaced
function Race.choose(p: Progression.Profile, id: string, allowChange: boolean): (boolean, string?)
	local race = Races[id]
	if not race then
		return false, "unknown race"
	end
	if p.race == id then
		return false, "already this race"
	end
	if p.race ~= "" and not allowChange then
		return false, "race already chosen"
	end
	Progression.setRace(p, id)
	local held = Items[p.weapon.id]
	if not held or held.training then
		p.weapon.id = race.training
		p.weapons[race.training] = nil
	else
		Weapon.give(p, race.training)
		if not Weapon.canUse(id, p.weapon.id) then
			Weapon.equip(p, race.training)
		end
	end
	return true
end

return Race
