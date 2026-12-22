--!strict
local Items = require("../Data/Items")
local Graphics = require("./Graphics")
local Races = require("../Data/Races")
local SkillTree = require("./SkillTree")

export type Profile = {
	version: number,
	level: number,
	xp: number,
	race: string,
	coins: number,
	inventory: { [string]: number },
	-- the weapon in hand, the others wait in weapons as id to upgrade
	weapon: { id: string, upgrade: number },
	weapons: { [string]: number },
	quests: { active: { [string]: number }, done: { [string]: boolean } },
	discovered: { [string]: boolean },
	skills: SkillTree.State,
}

export type Account = {
	version: number,
	slots: { Profile },
	active: number,
	slotLimit: number,
	spins: number,
	gems: number,
	codes: { [string]: boolean },
	-- the player's own options, shared by every character slot
	settings: { graphics: string },
}

local MAX_LEVEL = 150

local Progression = {}
Progression.MAX_LEVEL = MAX_LEVEL

function Progression.newProfile(): Profile
	return {
		version = 6,
		level = 1,
		xp = 0,
		race = "",
		coins = 0,
		inventory = {},
		weapon = { id = "", upgrade = 0 },
		weapons = {},
		quests = { active = {}, done = {} },
		discovered = {},
		skills = SkillTree.new(""),
	}
end

-- brings a saved character up to the current version
function Progression.migrate(p: Profile)
	for key, value in Progression.newProfile() :: any do
		if (p :: any)[key] == nil then
			(p :: any)[key] = value
		end
	end
	-- every earlier tree had other skills, its points are handed back to spend again
	if p.version < 4 then
		p.skills = SkillTree.new(p.race)
		p.version = 4
	end
	p.skills.rankXp = p.skills.rankXp or 0
	-- weapons that were taken out of the game leave the bag, the hand gets the race's own one back
	if p.version < 5 then
		for id in table.clone(p.weapons) do
			if not Items[id] then
				p.weapons[id] = nil
			end
		end
		if p.weapon.id ~= "" and not Items[p.weapon.id] then
			local race = Races[p.race]
			local own = if race then race.training else "starter_sword"
			p.weapon.id = own
			p.weapons[own] = nil
		end
		p.version = 5
	end
	-- the races got their own skill sets and ultimates: ranks stay, the points come back to spend again
	if p.version < 6 then
		SkillTree.respec(p.skills, p.race)
		p.version = 6
	end
	SkillTree.tidy(p.skills)
end

-- a tree belongs to one race, so changing race starts a new tree
function Progression.setRace(p: Profile, race: string)
	p.race = race
	p.skills = SkillTree.new(race)
end

function Progression.newAccount(): Account
	return {
		version = 2,
		slots = { Progression.newProfile() },
		active = 1,
		slotLimit = 2,
		spins = 10,
		gems = 0,
		codes = {},
		settings = { graphics = Graphics.DEFAULT },
	}
end

-- brings a saved account up to the current version; only fills what is missing, never resets a field
function Progression.migrateAccount(a: Account)
	local raw = a :: any
	if type(raw.settings) ~= "table" then
		raw.settings = {}
	end
	-- version 2 added settings: a save from before keeps everything and starts at the default
	raw.settings.graphics = Graphics.parse(raw.settings.graphics)
	if type(raw.version) ~= "number" or raw.version < 2 then
		raw.version = 2
	end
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
