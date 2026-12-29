--!strict
local Items = require("../Data/Items")
local Progression = require("./Progression")
local Stats = require("./Stats")

local Tips = {}

-- one line of help, shown only while the player needs it
function Tips.current(p: Progression.Profile): string?
	local active, done = p.quests.active, p.quests.done
	local held = Items[p.weapon.id]
	if p.weapon.id == "" then
		return "Walk up to Pip the Guide and press T (or tap) to talk"
	elseif active.first_blade and active.first_blade < 3 then
		return "Click or tap Combo to attack. The Slime Meadow is outside the Main Gate, see your map"
	elseif active.earn_supper == 0 then
		return "Hold T (or hold the button) on a carrot, copper rock or fishing spot"
	elseif done.sharper_edge and not done.earn_supper and not active.earn_supper then
		return "Press Q or E (or tap them) to use the skills of your race"
	elseif active.iron_over_wood and active.iron_over_wood > 0 and held and held.tier == "wood" then
		return "Open the bag with B and take Dunmar's iron in hand"
	elseif active.first_crossing == 0 then
		return "The ferry leaves from the Aster Docks and costs nothing. Follow the trail to the ferry post"
	elseif active.tusks_on_the_path == 0 and Stats.pointsLeft(p) == p.level - 1 then
		return "Press U to put your points into Strength, Vitality or Spirit"
	end
	return nil
end

return Tips
