--!strict
local Progression = require("./Progression")

local Tips = {}

-- one line of help, shown only while the player needs it
function Tips.current(p: Progression.Profile): string?
	local active, done = p.quests.active, p.quests.done
	if p.weapon.id == "" then
		return "Walk up to Pip the Guide and press T (or tap) to talk"
	elseif active.first_blade and active.first_blade < 3 then
		return "Click or tap Combo to attack. Slimes are in the meadow to the east, see your map"
	elseif active.earn_supper == 0 then
		return "Hold T (or hold the button) on a carrot, copper rock or fishing spot"
	elseif done.sharper_edge and not done.earn_supper and not active.earn_supper then
		return "Press Q, E or R (or tap them) to use your skills"
	end
	return nil
end

return Tips
