--!strict
-- when the element of a race shows. An ability always has it, that is his own magic. A plain blow has only what the
-- weapon has: wood and iron cut the air and nothing else, a fae weapon or one a smith has put a light in burns, freezes
-- or rings with every swing. CharacterService writes what is in his hand on the body (attribute Make)
local Imbue = {}

export type Make = "wood" | "iron" | "element"

-- the fan is magic from the first one on (owner, 2027-01-01)
local ALWAYS: { [string]: boolean } = { fan = true }

function Imbue.make(tier: string?, tempered: boolean, weapon: string?): Make
	if tempered or tier == "fae" or ALWAYS[weapon or ""] then
		return "element"
	end
	return if tier == "iron" then "iron" else "wood"
end

type Rule = { mana: number?, ultimate: boolean? }

-- a body nobody has written on (an enemy, an old model) keeps its effects
function Imbue.plain(make: unknown, rule: Rule?): boolean
	if make ~= "wood" and make ~= "iron" then
		return false
	end
	return not (rule and (rule.mana or rule.ultimate))
end

local BLUNT: { [string]: boolean } = { hammer = true, umbrella = true }

-- the row of SoundLibrary a plain blow sounds like
function Imbue.voice(make: unknown, weapon: string?): string
	if make ~= "iron" then
		return "plain_wood"
	end
	return if BLUNT[weapon or ""] then "plain_blunt" else "plain_iron"
end

-- plain_lute is heard no more, its row stays in SoundLibrary
Imbue.VOICES = { "plain_wood", "plain_iron", "plain_blunt", "plain_lute" }

return Imbue
