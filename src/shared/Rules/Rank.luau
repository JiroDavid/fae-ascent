--!strict
-- race rank xp from fighting: a skill of the race that lands on an enemy counts once for every cast. The combo does not,
-- so the way up is to use what the race can do. Enemies pay through Rules/Reward, quests through Rules/Quest
local Moves = require("../Data/Moves")
local Progression = require("./Progression")
local SkillTree = require("./SkillTree")

local Rank = {}

Rank.SKILL, Rank.ULTIMATE = 1, 4

function Rank.worth(race: string, moveId: string): number
	local move = Moves[moveId]
	if not move or move.kit ~= race or not move.mana then
		return 0
	end
	return if move.ultimate then Rank.ULTIMATE else Rank.SKILL
end

-- call it once for a cast, with the first enemy it hits. Training dummies must not count
function Rank.use(p: Progression.Profile, moveId: string): number
	local worth = Rank.worth(p.race, moveId)
	SkillTree.addRankXp(p.skills, worth)
	return worth
end

return Rank
