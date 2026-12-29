--!strict
-- what a good drink does until the hunt is over. Small on purpose: tools/floor_sim drinks them too
export type Boon = {
	-- shares: 0.1 power is 10% more, 0.06 guard is 6% less damage taken
	power: number,
	guard: number,
	-- enemies it lasts for. A boss is a hunt of its own and ends it
	kills: number,
	words: string,
}

local Boons: { [string]: Boon } = {
	stirrup = { power = 0.1, guard = 0, kills = 12, words = "10% more damage" },
	calm = { power = 0, guard = 0.06, kills = 12, words = "6% less damage taken" },
	round = { power = 0.05, guard = 0.03, kills = 8, words = "5% more damage dealt, 3% less damage taken" },
}

return Boons
