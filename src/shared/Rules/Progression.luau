--!strict
local Funnel = require("../Data/Funnel")
local Items = require("../Data/Items")
local Graphics = require("./Graphics")
local Lessons = require("./Lessons")
local Races = require("../Data/Races")
local SkillTree = require("./SkillTree")
local WeaponTypes = require("../Data/WeaponTypes")

export type Bounties = {
	-- the day and the week the lists were made for
	day: number,
	week: number,
	active: { [string]: number },
	done: { [string]: boolean },
}

-- the Tally, see Rules/Book
export type Book = {
	felled: { [string]: number },
	found: { [string]: boolean },
	-- defeats of a kind since its rare prize last came
	misses: { [string]: number },
	-- the thing that is hunted, empty for none
	pin: string,
	relics: { [string]: number },
	worn: string,
}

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
	-- falls: how often somebody fell on a hunt of the story, see Rules/Mercy
	-- follow: the job the arrow leads to before any other
	quests: {
		active: { [string]: number },
		done: { [string]: boolean },
		falls: { [string]: number }?,
		follow: string?,
		-- what has been seen of a job that wants several places or people, each of them once
		seen: { [string]: { [string]: boolean } }?,
	},
	discovered: { [string]: boolean },
	skills: SkillTree.State,
	-- the armour that is worn, it stays in the inventory
	armour: string,
	-- points put into strength, vitality and spirit, see Rules/Stats
	attributes: { [string]: number },
	-- the jobs of today and of this week with their progress, see Rules/Bounty
	bounties: Bounties,
	-- names in Data/Outfits, empty for the first one. belt and temper are items, see Rules/Look
	look: { outfit: string, hair: string, belt: string, temper: string },
	-- the drink that still works and for how many enemies, see Rules/Boon
	boon: { id: string, left: number }?,
	book: Book,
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
	settings: { graphics: string, lessons: boolean, learned: { [string]: boolean } },
	-- what only ever counts once for the statistics, see Rules/Tally
	seen: { [string]: boolean },
}

-- of the first release, about 15 to 20 floors (Jiro, 2026-12-30)
local MAX_LEVEL = 60

local Progression = {}
Progression.MAX_LEVEL = MAX_LEVEL

function Progression.newProfile(): Profile
	return {
		version = 10,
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
		armour = "",
		attributes = { strength = 0, vitality = 0, spirit = 0 },
		bounties = { day = 0, week = 0, active = {}, done = {} },
		look = { outfit = "", hair = "", belt = "", temper = "" },
		book = { felled = {}, found = {}, misses = {}, pin = "", relics = {}, worn = "" },
	}
end

-- puts in what is missing, at any depth. A value of another kind than expected is not repaired by throwing it away: the
-- error leaves the whole save as it was, see Progression.prepare
local function complete(saved: any, model: any, place: string)
	for key, value in model do
		if saved[key] == nil then
			saved[key] = value
		else
			assert(type(saved[key]) == type(value), `{place}{key} is a {type(saved[key])}`)
			if type(value) == "table" then
				complete(saved[key], value, `{place}{key}.`)
			end
		end
	end
end

-- the daggers, the staff and the lute gave way to the katana, the umbrella and the fan
local BLADES: { [string]: string } = { starter_sword = "training", iron_blade = "iron", fae_blade = "fae" }
local RENAMED = { daggers = "katana", staff = "umbrella", lute = "fan" }

local function rename(id: string): string
	local front, kind = string.match(id, "^(%a+)_(%a+)$")
	local new = RENAMED[kind or ""]
	return if new then `{front}_{new}` else id
end

-- brings a saved character up to the current version
function Progression.migrate(p: Profile)
	-- without a number nobody knows how old it is, and every step may be walked again without losing anything
	p.version = (p.version :: number?) or 1
	complete(p, Progression.newProfile(), "")
	assert(p.level >= 1 and p.level < math.huge, `level is {p.level}`)
	-- first of all, or the step to version 5 below would take a retired weapon for one that is not in the game
	if p.version < 9 then
		for id, upgrade in table.clone(p.weapons) do
			local new = rename(id)
			if new ~= id then
				p.weapons[id] = nil
				p.weapons[new] = math.max(upgrade, p.weapons[new] or 0)
			end
		end
		local held = rename(p.weapon.id)
		if held ~= p.weapon.id then
			p.weapon.upgrade = math.max(p.weapon.upgrade, p.weapons[held] or 0)
			p.weapons[held] = nil
			p.weapon.id = held
		end
		-- what he hunts and what the Tally knows him to have go along
		p.book.pin = rename(p.book.pin)
		for id in table.clone(p.book.found) do
			local new = rename(id)
			if new ~= id then
				p.book.found[id], p.book.found[new] = nil, true
			end
		end
	end
	-- every earlier tree had other skills, its points are handed back to spend again
	if p.version < 4 then
		local old = p.skills
		p.skills = SkillTree.new(p.race)
		p.skills.rank, p.skills.rankXp, p.skills.felled = old.rank, old.rankXp, old.felled
		p.version = 4
	end
	-- weapons that are not in the game leave the bag, the hand gets the race's own one back. The best upgrade among them
	-- goes over to it
	if p.version < 5 then
		local best = 0
		for id, upgrade in table.clone(p.weapons) do
			if not Items[id] then
				best = math.max(best, upgrade)
				p.weapons[id] = nil
			end
		end
		if p.weapon.id ~= "" and not Items[p.weapon.id] then
			local race = Races[p.race]
			local own = if race then race.training else ""
			p.weapon.id = own
			p.weapon.upgrade = math.max(p.weapon.upgrade, best, p.weapons[own] or 0)
			p.weapons[own] = nil
		elseif p.weapon.id ~= "" and Items[p.weapon.id].training then
			p.weapon.upgrade = math.max(p.weapon.upgrade, best)
		end
		p.version = 5
	end
	-- the races got their own skill sets and ultimates: ranks stay, the points come back to spend again
	if p.version < 6 then
		SkillTree.respec(p.skills, p.race)
		p.version = 6
	end
	-- armour, attributes, bounties and the saved look came in, filled in above. Skills now also work on the kit of the
	-- race and nothing that was learned changes. The attribute points of earlier levels are there to spend
	if p.version < 7 then
		p.version = 7
	end
	-- the last level came down from 150
	if p.version < 8 then
		if p.level > MAX_LEVEL then
			p.level, p.xp = MAX_LEVEL, 0
		end
		p.version = 8
	end
	if p.version < 9 then
		p.version = 9
	end
	-- the plain blade is gone, and every weapon belongs to one race. A blade becomes the weapon of his race in the same
	-- tier with its upgrades, and a weapon of somebody else goes from the hand into the bag
	if p.version < 10 then
		local race = Races[p.race]
		local own = if race then race.training else ""
		local function swapped(id: string): string
			local tier = BLADES[id]
			return if tier then (if own == "" then "" else (string.gsub(own, "^training", tier))) else id
		end
		for id, upgrade in table.clone(p.weapons) do
			local new = swapped(id)
			if new ~= id then
				p.weapons[id] = nil
				if new == p.weapon.id then
					p.weapon.upgrade = math.max(p.weapon.upgrade, upgrade)
				elseif new ~= "" then
					p.weapons[new] = math.max(upgrade, p.weapons[new] or 0)
				end
			end
		end
		local held = swapped(p.weapon.id)
		if held ~= p.weapon.id then
			p.weapon.upgrade = math.max(p.weapon.upgrade, p.weapons[held] or 0)
			p.weapons[held] = nil
			p.weapon.id = held
		end
		local item = Items[held]
		local kind = item and WeaponTypes[item.weaponType or ""]
		if race and kind and kind.race ~= p.race then
			p.weapons[held] = p.weapon.upgrade
			p.weapon.id, p.weapon.upgrade = own, p.weapons[own] or 0
			p.weapons[own] = nil
		end
		for id in BLADES do
			p.book.found[id] = nil
			if p.book.pin == id then
				p.book.pin = ""
			end
		end
		p.version = 10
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
		version = 4,
		slots = { Progression.newProfile() },
		active = 1,
		slotLimit = 2,
		spins = 10,
		gems = 0,
		codes = {},
		settings = { graphics = Graphics.DEFAULT, lessons = true, learned = Lessons.new() },
		seen = {},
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
	-- version 3 remembers which first steps were counted. Whoever has played before took them already
	if raw.version < 3 then
		raw.seen = raw.seen or {}
		for _, slot in raw.slots or {} do
			if slot.race ~= "" or slot.level > 1 or next(slot.quests and slot.quests.done or {}) ~= nil then
				for _, step in Funnel do
					raw.seen["step " .. step] = true
				end
			end
		end
		raw.version = 3
	end
	raw.seen = raw.seen or {}
	-- version 4 teaches the first steps. Whoever has a level or a finished quest needs no lesson in walking
	if raw.version < 4 then
		for _, slot in raw.slots or {} do
			if slot.level > 1 or next(slot.quests and slot.quests.done or {}) ~= nil then
				raw.settings.learned = Lessons.all()
			end
		end
		raw.version = 4
	end
	Lessons.tidy(raw.settings)
end

local function copy(value: any): any
	if type(value) ~= "table" then
		return value
	end
	local out = {}
	for key, one in value do
		out[key] = copy(one)
	end
	return out
end

-- opens a save: fill puts in what is new, then everything is brought up to date. When that fails the save is again
-- exactly as it was, because whoever ends the session writes it back. Says whether it worked, and why not
function Progression.prepare(a: Account, fill: () -> ()): (boolean, string?)
	local before = copy(a)
	local ok, problem = pcall(function()
		local raw = a :: any
		-- before the filling, which would call a save without a number a new one
		raw.version = raw.version or 1
		for _, character in raw.slots or {} do
			character.version = character.version or 1
		end
		fill()
		Progression.migrateAccount(a)
		-- filling does not reach inside the slot list, so new fields come in per character
		for _, character in a.slots do
			Progression.migrate(character)
		end
		assert(type(a.slots[a.active]) == "table", "there is no character to play")
	end)
	if ok then
		return true, nil
	end
	local raw = a :: any
	table.clear(raw)
	for key, value in before do
		raw[key] = value
	end
	return false, tostring(problem)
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
