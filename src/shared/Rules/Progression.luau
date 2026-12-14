--!strict
export type Profile = {
	version: number,
	level: number,
	xp: number,
	race: string,
	coins: number,
	inventory: { [string]: number },
	weapon: { id: string, upgrade: number },
	quests: { active: { [string]: number }, done: { [string]: boolean } },
	discovered: { [string]: boolean },
}

export type Account = {
	version: number,
	slots: { Profile },
	active: number,
	slotLimit: number,
	spins: number,
	gems: number,
	codes: { [string]: boolean },
}

local MAX_LEVEL = 150

local Progression = {}

function Progression.newProfile(): Profile
	return {
		version = 1,
		level = 1,
		xp = 0,
		race = "",
		coins = 0,
		inventory = {},
		weapon = { id = "", upgrade = 0 },
		quests = { active = {}, done = {} },
		discovered = {},
	}
end

function Progression.newAccount(): Account
	return {
		version = 1,
		slots = { Progression.newProfile() },
		active = 1,
		slotLimit = 2,
		spins = 10,
		gems = 0,
		codes = {},
	}
end

function Progression.xpToNext(level: number): number
	return math.floor(60 * level ^ 1.5)
end

-- returns how many levels were gained
function Progression.addXp(p: Profile, amount: number): number
	if not (amount > 0) or p.level >= MAX_LEVEL then
		return 0
	end
	local gained = 0
	p.xp += math.floor(amount)
	while p.level < MAX_LEVEL and p.xp >= Progression.xpToNext(p.level) do
		p.xp -= Progression.xpToNext(p.level)
		p.level += 1
		gained += 1
	end
	if p.level >= MAX_LEVEL then
		p.xp = 0
	end
	return gained
end

function Progression.stats(level: number): { maxHealth: number, power: number }
	return { maxHealth = 100 + 10 * (level - 1), power = 10 + 2 * (level - 1) }
end

return Progression
