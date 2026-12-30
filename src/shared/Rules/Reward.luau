--!strict
local Loot = require("../Data/Loot")
local Mobs = require("../Data/Mobs")
local Boon = require("./Boon")
local Bounty = require("./Bounty")
local Inventory = require("./Inventory")
local Progression = require("./Progression")
local Gear = require("./Gear")
local Quest = require("./Quest")
local SkillTree = require("./SkillTree")

-- the share of its health somebody has to take off to be paid for it. A boss is shared by more people
local SHARE, BOSS_SHARE = 0.1, 0.03

local Reward = {}

-- who is paid for a defeated enemy, from the damage of every player. One tap is not enough, half the work is not needed
function Reward.credit(damageBy: { [number]: number }, mobId: string): { number }
	local mob, loot = Mobs[mobId], Loot[mobId]
	if not mob then
		return {}
	end
	local least = mob.health * (if loot and loot.boss then BOSS_SHARE else SHARE)
	local out = {}
	for userId, damage in damageBy do
		if damage >= least then
			table.insert(out, userId)
		end
	end
	table.sort(out)
	return out
end

-- pays one player; roll gives 0 to 1. Returns how many levels were gained and what fell, item to count
function Reward.kill(p: Progression.Profile, mobId: string, roll: (() -> number)?): (number, { [string]: number })
	local mob = Mobs[mobId]
	if not mob then
		return 0, {}
	end
	local dice: () -> number = roll or function()
		return math.random()
	end
	local fallen: { [string]: number } = {}
	local loot = Loot[mobId]
	p.coins += mob.coins
	for _, drop in if loot then loot.drops else { { item = mob.drop, chance = 1, count = 1 } } do
		local falls
		if drop.pity then
			falls = Gear.live(drop.pity) and Gear.roll(p, drop.pity, dice)
		else
			falls = dice() < drop.chance
		end
		if falls and Inventory.add(p, drop.item, drop.count) then
			fallen[drop.item] = (fallen[drop.item] or 0) + drop.count
		end
	end
	if loot then
		SkillTree.addRankXp(p.skills, loot.rankXp)
	end
	local event = { kind = "kill", target = mobId }
	Quest.record(p, event)
	Bounty.record(p, event)
	Boon.kill(p, mobId)
	return Progression.addXp(p, mob.xp), fallen
end

return Reward
