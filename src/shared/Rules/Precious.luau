--!strict
-- what hurts to lose when a server crashes: a level, a race, a finished quest or bounty, what a boss leaves, a weapon,
-- armour or keepsake. PlayerDataService writes the save soon after one of them changes, everything else waits
local Items = require("../Data/Items")
local Loot = require("../Data/Loot")
local Crafting = require("./Crafting")
local Progression = require("./Progression")

local Precious = {}

-- what nobody but a boss leaves
local TROPHIES: { string } = {}
do
	local common: { [string]: boolean } = {}
	for _, loot in Loot do
		for _, drop in loot.drops do
			common[drop.item] = common[drop.item] or not loot.boss
		end
	end
	for item, everywhere in common do
		if not everywhere then
			table.insert(TROPHIES, item)
		end
	end
	table.sort(TROPHIES)
end

local function count(t: { [string]: any }): number
	local n = 0
	for _ in t do
		n += 1
	end
	return n
end

-- another text whenever one of these things has changed
function Precious.mark(account: Progression.Account): string
	local p = account.slots[account.active]
	local parts: { string | number } = {
		account.active,
		account.spins,
		account.gems,
		p.race,
		p.level,
		count(p.quests.done),
		count(p.bounties.done),
		p.weapon.id,
		p.weapon.upgrade,
		count(p.weapons),
	}
	local single = 0
	for id, n in p.inventory do
		if n > 0 and Items[id] and Crafting.single(id) then
			single += 1
		end
	end
	table.insert(parts, single)
	for _, item in TROPHIES do
		table.insert(parts, p.inventory[item] or 0)
	end
	return table.concat(parts, " ")
end

return Precious
