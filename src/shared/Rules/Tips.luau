--!strict
local Controls = require("../Data/Controls")
local Items = require("../Data/Items")
local Progression = require("./Progression")
local Stats = require("./Stats")

local Tips = {}

export type Device = "keys" | "pad" | "touch"

-- the key or button of an action the way the KEYS tab writes it, or one of several
local function key(name: string, device: Device, index: number?): string
	for _, row in Controls.rows do
		if row.name == name and row.shown then
			local shown = (if device == "pad" then row.shown.pad else row.shown.key) or ""
			return if index then string.split(shown, " ")[index] or shown else shown
		end
	end
	return ""
end

-- one line of help, shown only while the player needs it, with the controls of the device in hand
function Tips.current(p: Progression.Profile, device: Device?): string?
	local on: Device = device or "keys"
	local touch, pad = on == "touch", on == "pad"
	local active, done = p.quests.active, p.quests.done
	local held = Items[p.weapon.id]
	if p.weapon.id == "" then
		local how = if touch then "tap the sign over him" else `press {key("Talk, gather, ferry", on)}`
		return `Walk up to Pip the Guide and {how} to talk`
	elseif active.first_blade and active.first_blade < 3 then
		local how = if touch
			then "Tap the sword button"
			elseif pad then `Press {key("Attack", on)}`
			else key("Attack", on)
		return `{how} to attack. The Slime Meadow is outside the Main Gate, see your map`
	elseif active.earn_supper == 0 then
		local how = if touch then "Hold your finger on the sign over" else `Hold {key("Talk, gather, ferry", on)} at`
		return `{how} a carrot, copper rock or fishing spot`
	elseif done.sharper_edge and not done.earn_supper and not active.earn_supper then
		local how = if touch
			then "Tap a round button beside the sword"
			else `Press {key("Four skills", on, 1)} or {key("Four skills", on, 2)}`
		return `{how} to use the skills of your race`
	elseif active.iron_over_wood and active.iron_over_wood > 0 and held and held.tier == "wood" then
		local how = if touch then "Tap the bag at the edge of the screen" else `Open the bag with {key("Bag", on)}`
		return `{how} and take Dunmar's iron in hand`
	elseif active.first_crossing == 0 then
		return "The ferry leaves from the Aster Docks and costs nothing. Follow the trail to the ferry post"
	elseif active.tusks_on_the_path == 0 and Stats.pointsLeft(p) == p.level - 1 then
		local how = if touch
			then "Open the attributes from the menu"
			elseif pad then `Open the menu with {key("Menu", on)}, go to the attributes with R1`
			else `Press {key("Attributes", on)}`
		return `{how} to put your points into Strength, Vitality or Spirit`
	end
	return nil
end

return Tips
