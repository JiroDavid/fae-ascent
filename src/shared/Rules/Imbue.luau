--!strict
-- every weapon belongs to a race, and every blow shows it, whatever the weapon is made of (owner, 2027-01-02: steel left
-- white cuts, which he does not want). CharacterService writes what is in his hand on the body (attribute Make)
local Imbue = {}

export type Make = "wood" | "iron" | "element"

function Imbue.make(_tier: string?, _tempered: boolean, _weapon: string?): Make
	return "element"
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
