--!strict
-- what a fallen boss brought one player, for the card on his screen. The server notes what he has, pays him the way it
-- always does and looks again: the card never decides about a reward
local Items = require("../Data/Items")
local Creatures = require("../Data/Creatures")
local Mobs = require("../Data/Mobs")
local Progression = require("./Progression")

export type Mark = { level: number, xp: number, coins: number, rank: number, rankXp: number }
export type Item = { id: string, count: number }
export type Card = {
	boss: string,
	-- how often he has beaten it by now, 1 is the first time
	times: number,
	names: { string },
	xp: number,
	coins: number,
	rankXp: number,
	items: { Item },
}
export type Gain = { text: string, kind: string, item: string?, count: number? }

local Victory = {}
-- studs outside of the arena at which the victory is still his to see
Victory.SLACK = 20
Victory.MOST = 5

function Victory.mark(p: Progression.Profile): Mark
	return { level = p.level, xp = p.xp, coins = p.coins, rank = p.skills.rank, rankXp = p.skills.rankXp }
end

-- nil for somebody who got nothing
function Victory.card(
	p: Progression.Profile,
	before: Mark,
	boss: string,
	fallen: { [string]: number },
	names: { string }
): Card?
	local mob = Mobs[boss]
	if not mob then
		return nil
	end
	local items: { Item } = {}
	for id, count in fallen do
		table.insert(items, { id = id, count = count })
	end
	-- the rare one first
	table.sort(items, function(a, b)
		local one, other = Items[a.id].value or 0, Items[b.id].value or 0
		return if one == other then a.id < b.id else one > other
	end)
	local card: Card = {
		boss = boss,
		times = math.max(1, p.skills.felled[boss] or 1),
		names = names,
		-- the highest level takes no more xp
		xp = if p.level ~= before.level or p.xp ~= before.xp then mob.xp else 0,
		coins = math.max(0, p.coins - before.coins),
		rankXp = if p.skills.rank == before.rank then math.max(0, p.skills.rankXp - before.rankXp) else 0,
		items = items,
	}
	return if #Victory.gains(card) > 0 then card else nil
end

function Victory.title(boss: string): string
	-- somebody with a name of his own (Data/Creatures has what he is called besides) is not a "the"
	local who = Creatures[boss]
	local name = Mobs[boss].name
	return if who and who.epithet then `{name} has fallen` else `The {name} has fallen`
end

function Victory.times(times: number): string
	return if times <= 1 then "First victory" else `Victory {times}`
end

-- in the order of the alphabet, so nobody is the best of them. Whoever reads it is always named
function Victory.names(all: { string }, me: string, most: number?): string
	local list = table.clone(all)
	table.sort(list, function(a, b)
		local one, other = string.lower(a), string.lower(b)
		return if one == other then a < b else one < other
	end)
	local room = math.max(1, most or Victory.MOST)
	local left = #list - room
	if left > 0 then
		local at = table.find(list, me)
		if at and at > room then
			list[room] = me
		end
		return `Fought by {table.concat(list, ", ", 1, room)} and {left} more`
	elseif #list < 2 then
		return `Fought by {list[1] or me}`
	end
	return `Fought by {table.concat(list, ", ", 1, #list - 1)} and {list[#list]}`
end

function Victory.gains(card: Card): { Gain }
	local out: { Gain } = {}
	if card.xp > 0 then
		table.insert(out, { text = `+{card.xp} XP`, kind = "xp" })
	end
	if card.coins > 0 then
		table.insert(out, { text = `+{card.coins} coins`, kind = "coins" })
	end
	if card.rankXp > 0 then
		table.insert(out, { text = `+{card.rankXp} rank XP`, kind = "rank" })
	end
	for _, item in card.items do
		local data = Items[item.id]
		if data and item.count > 0 then
			table.insert(out, {
				text = if item.count > 1 then `{data.name} x{item.count}` else data.name,
				kind = "item",
				item = item.id,
				count = item.count,
			})
		end
	end
	return out
end

return Victory
