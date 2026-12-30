-- writes docs/BALANCE.md: the simulated players of tools/floor_sim on Floor 1, and the measures of the kits and enemies
-- run with: lune run tools/floor_report.luau
local fs = require("@lune/fs")
local Hour = require("./first_hour")
local Balance = require("../src/shared/Rules/Balance")
local Dodge = require("../src/shared/Rules/Dodge")
local Enemy = require("../src/shared/Rules/Enemy")
local Stamina = require("../src/shared/Rules/Stamina")
local Items = require("../src/shared/Data/Items")
local KitIndex = require("../src/shared/Data/KitIndex")
local Map = require("../src/shared/Data/MapLayout")
local Mercy = require("../src/shared/Rules/Mercy")
local Mobs = require("../src/shared/Data/Mobs")
local Progression = require("../src/shared/Rules/Progression")
local Quest = require("../src/shared/Rules/Quest")
local Quests = require("../src/shared/Data/Quests")
local Shops = require("../src/shared/Data/Shops")
local Sim = require("./floor_sim")

local SEEDS = 5
local STYLES = { "careful", "average", "poor" }

-- the first hour when only Dunmar could make a fae weapon or a better blade, played by the same simulated players
local BEFORE = {
	["follows the quests"] = {
		["Longest stretch with nothing new, middle and worst"] = "3.8, 5.6 min",
		["Players with a stretch over 5 minutes"] = "1 of 27",
		["Level 3"] = "5 min",
		["Level 5"] = "15 min",
		["Level 6"] = "16 min",
		["Level 7"] = "21 min",
		["Level 8"] = "27 min",
		["Level 9"] = "37 min",
		["Level 10"] = "47 min",
		["Levels 7 and 8 at the same moment"] = "0 of 27",
		["Street Wanderer"] = "7 min",
		["A weapon of iron"] = "7 min",
		["Shadow Rogue"] = "22 min",
		["Astral Knight"] = "30 min",
		["A weapon of fae"] = "40 min",
		["Celestial Coat"] = "57 min",
		["Coins after 10, 20, 30, 40, 50, 60 min"] = "11, 228, 210, 285, 816, 562",
		["Coins earned, spent"] = "2172, 1610",
	},
	["only fights"] = {
		["Longest stretch with nothing new, middle and worst"] = "6.2, 7.1 min",
		["Players with a stretch over 5 minutes"] = "25 of 27",
		["Level 3"] = "2 min",
		["Level 5"] = "11 min",
		["Level 6"] = "15 min",
		["Level 7"] = "22 min",
		["Level 8"] = "29 min",
		["Level 9"] = "46 min",
		["Level 10"] = "never",
		["Levels 7 and 8 at the same moment"] = "0 of 27",
		["Street Wanderer"] = "never",
		["A weapon of iron"] = "3 min",
		["Shadow Rogue"] = "19 min",
		["Astral Knight"] = "48 min",
		["A weapon of fae"] = "39 min",
		["Celestial Coat"] = "never",
		["Coins after 10, 20, 30, 40, 50, 60 min"] = "171, 187, 652, 369, 278, 1011",
		["Coins earned, spent"] = "2333, 1150",
	},
	["explores"] = {
		["Longest stretch with nothing new, middle and worst"] = "3.1, 3.1 min",
		["Players with a stretch over 5 minutes"] = "0 of 27",
		["Level 3"] = "7 min",
		["Level 5"] = "14 min",
		["Level 6"] = "17 min",
		["Level 7"] = "23 min",
		["Level 8"] = "28 min",
		["Level 9"] = "30 min",
		["Level 10"] = "never",
		["Levels 7 and 8 at the same moment"] = "0 of 27",
		["Street Wanderer"] = "3 min",
		["A weapon of iron"] = "9 min",
		["Shadow Rogue"] = "26 min",
		["Astral Knight"] = "33 min",
		["A weapon of fae"] = "58 min",
		["Celestial Coat"] = "never",
		["Coins after 10, 20, 30, 40, 50, 60 min"] = "76, 315, 211, 143, 131, 147",
		["Coins earned, spent"] = "1133, 984",
	},
} :: { [string]: { [string]: string } }

local out: { string } = {}
local function say(line: string?)
	table.insert(out, line or "")
end
local function f(text: string, ...: any)
	say(string.format(text, ...))
end

local races = {}
for race in KitIndex.kits do
	table.insert(races, race)
end
table.sort(races)

local runs: { [string]: { [string]: { Sim.Result } } } = {}
-- the same people when they buy only what the fights ask for
local thrifty: { [string]: { Sim.Result } } = {}
local stuck, off, idle = {}, {}, {}
for _, style in STYLES do
	runs[style], thrifty[style] = {}, {}
	for _, race in races do
		local list = {}
		for seed = 1, SEEDS do
			local r = Sim.run(race, style, seed, 20816 + seed)
			table.insert(list, r)
			table.insert(thrifty[style], Sim.run(race, style, seed, 20816 + seed, true))
			if r.stuck then
				table.insert(stuck, `{style} {race}: {r.stuck}`)
			end
			if r.level ~= 10 then
				table.insert(off, `{style} {race}: level {r.level}`)
			end
			for level in r.idle do
				table.insert(idle, `{style} {race}: level {level}`)
			end
		end
		runs[style][race] = list
	end
end

local function mean(list: { Sim.Result }, of: (Sim.Result) -> number): number
	local sum = 0
	for _, r in list do
		sum += of(r)
	end
	return sum / #list
end
local function all(style: string): { Sim.Result }
	local list = {}
	for _, race in races do
		table.move(runs[style][race], 1, SEEDS, #list + 1, list)
	end
	return list
end

say("# Balance of Floor 1")
say()
say(
	"Written by `lune run tools/floor_report.luau`, do not edit by hand. Everything here is calculated from the rules and"
)
say("data of the game. Nothing in it was measured with a real player.")
say()
say("## The simulated player")
say()
f(
	"%d runs: nine races, three kinds of player, %d seeds each. Blows, mana, drops, orbs, quests, shops, crafting, armour,",
	#races * #STYLES * SEEDS,
	SEEDS
)
say("points, rank and bounties are the rules of the game. These are assumptions:")
say()
say("| Player | Blows that land | Tries to roll | Guard up | Perfect | Enemies at once | Salves | Extra |")
say("|---|---|---|---|---|---|---|---|")
for _, name in STYLES do
	local s = Sim.STYLES[name]
	f(
		"| %s | %d%% | %d%% | %d%% | %d%% | %d | %d | %s |",
		name,
		s.hit * 100,
		s.dodge * 100,
		s.guard * 100,
		s.perfect * 100,
		s.pull,
		s.salves,
		if s.bounties then "hunts for bounties on two days" else "hands in bounties that got done on the way"
	)
end
say()
say(
	"Slimes are hit 1.6 times as often, wolves come at least in twos. He runs 30 studs a second, talks 10 s with everybody"
)
say(
	"and sails 22 s. A roll costs stamina and only happens while there is some. Guard up is the share of the blows he did"
)
say(
	"not roll from, perfect the share of those that are thrown back. He hits one enemy at a time and uses no finishers or"
)
say(
	"stance breaks, and of the delayed blows (the Golem's hammer) he waits for 50, 35 or 20% and rolls too soon from the rest. It is a yardstick and no more."
)
say()
say("## Fair danger")
say()
say(
	"What changed on 2026-12-30. Before: the game of the day before, where rolls cost 18 and came back 32 a second after"
)
say(
	"0.6 s, only a shield could guard, a boss took 3 perfect blocks to kneel and five kinds had two attacks. Now: a roll"
)
say(
	`costs {Dodge.COST}, {Stamina.RATE} a second come back after {Stamina.REST} s, every weapon guards (Rules/Guard), a boss takes {math.ceil(
		1 / Enemy.PARRY
	)} perfect`
)
say("blocks, every kind has three attacks or more, and enemies hit harder.")
say()
say("Tries until a boss falls, over nine races and 5 seeds. Before had the old simulated player, who never guarded.")
say()
say(
	"| Player | Boss | First try, before | now | Within three, before | now | Mean, before | now | Worst, before | now |"
)
say("|---|---|---|---|---|---|---|---|---|---|")
-- measured 2026-12-30 on the commit before these changes, with the same seeds
local TRIES = {
	careful = { the_bramble_witch = { 100, 100, 1.00, 1 }, the_thorn_golem = { 100, 100, 1.00, 1 } },
	average = { the_bramble_witch = { 100, 100, 1.00, 1 }, the_thorn_golem = { 93, 100, 1.11, 3 } },
	poor = { the_bramble_witch = { 16, 40, 3.87, 6 }, the_thorn_golem = { 24, 47, 3.62, 6 } },
}
for _, style in STYLES do
	for _, id in { "the_bramble_witch", "the_thorn_golem" } do
		local n, first, three, total, worst = 0, 0, 0, 0, 0
		for _, r in all(style) do
			for _, row in r.rows do
				if row.id == id then
					local tries = row.lost + 1
					n += 1
					first += if tries == 1 then 1 else 0
					three += if tries <= 3 then 1 else 0
					total += tries
					worst = math.max(worst, tries)
				end
			end
		end
		local was = TRIES[style][id]
		f(
			"| %s | %s | %d%% | %.0f%% | %d%% | %.0f%% | %.2f | %.2f | %d | %d |",
			style,
			Quests[id].title,
			was[1],
			100 * first / n,
			was[2],
			100 * three / n,
			was[3],
			total / n,
			was[4],
			worst
		)
	end
end
say()
say("Plain blows until somebody of the level falls, without armour or vitality.")
say()
say("| Enemy | Damage, before | now | Blows to fall, before | now |")
say("|---|---|---|---|---|")
local HIT = {
	{ "slime", 7, 15 },
	{ "spitter", 12, 11 },
	{ "wolf", 13, 12 },
	{ "boar", 15, 8 },
	{ "bandit", 14, 11 },
	{ "oni", 18, 10 },
	{ "wendigo", 22, 8 },
	{ "bramble_witch", 26, 7 },
	{ "thorn_golem", 30, 7 },
}
for _, one in HIT do
	local kind, damage, blows = one[1] :: string, one[2] :: number, one[3] :: number
	local mob = Mobs[kind]
	local health = Progression.stats(Balance.TARGETS[kind].level).maxHealth
	f("| %s | %d | %d | %d | %d |", mob.name, damage, mob.damage, blows, math.ceil(health / mob.damage))
end
say()
say("## Findings")
say()
f("- Stuck: %s", if #stuck == 0 then "nobody" else table.concat(stuck, "; "))
f("- Not at level 10 at the end: %s", if #off == 0 then "nobody" else table.concat(off, "; "))
f("- A skill point with nothing to buy: %s", if #idle == 0 then "never" else table.concat(idle, "; "))
say()
say("## Every quest")
say()
say("Mean of all races. Minutes include walking and lost fights; lost is the mean, then the worst run.")
for _, style in STYLES do
	say()
	f("### %s", style)
	say()
	say("| Quest | Level | Minutes | Walking | Kills | Fights lost |")
	say("|---|---|---|---|---|---|")
	local ids = table.clone(Quest.ORDER)
	if style == "careful" then
		table.insert(ids, "bounties")
	end
	for _, id in ids do
		local n, level, seconds, travel, kills, lost, worst = 0, 0, 0, 0, 0, 0, 0
		for _, r in all(style) do
			for _, row in r.rows do
				if row.id == id then
					n += 1
					level += row.level
					seconds += row.seconds
					travel += row.travel
					kills += row.kills
					lost += row.lost
					worst = math.max(worst, row.lost)
				end
			end
		end
		f(
			"| %s | %.1f | %.1f | %.1f | %.1f | %.1f, %d |",
			if Quests[id] then Quests[id].title else "Bounties, each evening",
			level / n,
			seconds / n / 60,
			travel / n / 60,
			kills / n,
			lost / n,
			worst
		)
	end
end
say()
say("## The first hour")
say()
say(
	"Written by `tools/first_hour.luau`: 27 players of each kind (nine races, three seeds), who fight like the average player."
)
say(
	"New is whatever comes for the first time: a place, a person, an enemy, a quest taken or finished, a level, a skill, a"
)
say("rank, a weapon, an upgrade, armour, a keepsake, a thing in the bag. A fight with a boss is not a quiet stretch.")
say()
say("- Follows the quests: the whole story, then on to the fields.")
say("- Only fights: never takes a quest, hunts in the best field for his level, goes home to forge.")
say(
	"- Explores: the nearest person or place he has not seen, all four islands, quests on the way, the story after that."
)
say()
say(
	"Before is the same simulation while only Dunmar made fae weapons and better blades. Now Nimwe does it in Elderwood."
)
say(
	"What is left over 5 minutes: whoever only fights has to cross to Dunmar for the Astral Knight, and whoever follows the"
)
say("quests has done and bought everything of Floor 1 after about 54 minutes.")
for _, style in Hour.STYLES do
	say()
	f("### %s", style)
	say()
	say("| | before | now |")
	say("|---|---|---|")
	for _, line in Hour.summary(Hour.all(style, 3)) do
		f("| %s | %s | %s |", line.name, BEFORE[style][line.name], line.value)
	end
end
say()
say("## Every race")
say()
say("Minutes for the whole floor / fights lost.")
say()
say("| Race | careful | average | poor |")
say("|---|---|---|---|")
for _, race in races do
	local cells = {}
	for _, style in STYLES do
		local list = runs[style][race]
		table.insert(
			cells,
			string.format(
				"%.0f / %.1f",
				mean(list, function(r)
					return r.seconds / 60
				end),
				mean(list, function(r)
					return r.deaths
				end)
			)
		)
	end
	f("| %s | %s |", race, table.concat(cells, " | "))
end
say()
say("## Level on arrival")
say()
say("| Field | Sign | careful | average | poor |")
say("|---|---|---|---|---|")
for _, field in { "meadow", "woods", "ridge", "cloister", "hollow", "court" } do
	local cells = {}
	for _, style in STYLES do
		local low, high = math.huge, 0
		for _, r in all(style) do
			local level = r.arrival[field]
			if level then
				low, high = math.min(low, level), math.max(high, level)
			end
		end
		table.insert(cells, if low == high then tostring(low) else `{low}-{high}`)
	end
	f("| %s | %s | %s |", Map.areas[field].name, Map.areas[field].levels :: string, table.concat(cells, " | "))
end
say()
say("## Coins")
say()
say(
	"Coins in the bag on reaching a level, before and after the keepsakes. Before: he buys only what the fights ask for."
)
say("After: he also drinks before a boss and saves for the cheapest keepsake he passes.")
say()
say("| Moment | careful, before | after | average, before | after | poor, before | after |")
say("|---|---|---|---|---|---|---|")
local function coins(name: string, of: (Sim.Result, boolean) -> number?)
	local cells = {}
	for _, style in STYLES do
		for i, list in { thrifty[style], all(style) } do
			local sum, n = 0, 0
			for _, r in list do
				local value = of(r, i == 1)
				if value then
					sum, n = sum + value, n + 1
				end
			end
			table.insert(cells, if n == 0 then "-" else string.format("%.0f", sum / n))
		end
	end
	f("| %s | %s |", name, table.concat(cells, " | "))
end
for level = 2, 10 do
	coins(`Level {level}`, function(r)
		return r.purse[level]
	end)
end
coins("Last quest handed in", function(r)
	return r.final
end)
coins("After a last walk past the keepers", function(r, before)
	return if before then nil else r.coins
end)
say()
say("A dash means that nobody got there one level at a time, or that nobody went.")
say()
say("| Keepsake | Coins | Keeper | careful | average | poor |")
say("|---|---|---|---|---|---|")
local wares = {}
for shopId, shop in Shops do
	for _, ware in shop.wares do
		local kind = Items[ware.item].kind
		if kind == "outfit" or kind == "belt" or kind == "temper" then
			table.insert(wares, { item = ware.item, price = ware.price, shop = shopId })
		end
	end
end
table.sort(wares, function(a, b)
	return if a.price == b.price then a.item < b.item else a.price < b.price
end)
local total = 0
for _, ware in wares do
	total += ware.price
	local cells = {}
	for _, style in STYLES do
		local n, level = 0, 0
		for _, r in all(style) do
			for _, one in r.bought do
				if one.item == ware.item then
					n, level = n + 1, level + one.level
				end
			end
		end
		table.insert(
			cells,
			if n == 0 then "not yet" else string.format("%.0f%%, level %.1f", n / #all(style) * 100, level / n)
		)
	end
	f("| %s | %d | %s | %s |", Items[ware.item].name, ware.price, Shops[ware.shop].name, table.concat(cells, " | "))
end
say()
f(
	"All of them together cost %d coins. The keepers on the Forge and Moonmere are not on the way of the story, so the",
	total
)
say("simulated player never sees them.")
say()
say("## Left over at the end")
say()
say("| | careful | average | poor |")
say("|---|---|---|---|")
local function leftover(name: string, of: (Sim.Result) -> number)
	local cells = {}
	for _, style in STYLES do
		table.insert(cells, string.format("%.0f", mean(all(style), of)))
	end
	f("| %s | %s |", name, table.concat(cells, " | "))
end
leftover("Coins", function(r)
	return r.coins
end)
leftover("Rank", function(r)
	return r.rank
end)
local names = {}
for id, item in Items do
	if item.kind == "material" or item.kind == "food" then
		table.insert(names, id)
	end
end
table.sort(names)
for _, id in names do
	leftover(Items[id].name, function(r)
		return r.bag[id] or 0
	end)
end
say()
say("## Nobody gets stuck")
say()
f(
	"Whoever falls on a hunt of the story gets a knot from the first fall on (`Rules/Mercy`): %d%% more power and %d%% less",
	Mercy.POWER * 100,
	Mercy.GUARD * 100
)
f("hurt each, %d at most, until that hunt is done.", Mercy.MOST)
say()
say("## The kits")
say()
say("| Race | Damage | Survival | Together | Mana a second |")
say("|---|---|---|---|---|")
for _, race in races do
	local r = Balance.race(race)
	f("| %s | %.2f | %.2f | %.2f | %.1f |", race, r.damage, r.survival, r.mixed, Balance.mana(race))
end
say()
say("## How long an enemy lasts")
say()
say("One average player with what he arrives with. Blows: how many of the plain ones fell him without armour.")
say()
say("| Enemy | Level | Weapon | Goal | Health | Lasts | Damage | Blows |")
say("|---|---|---|---|---|---|---|---|")
local kinds = {}
for kind in Balance.TARGETS do
	table.insert(kinds, kind)
end
table.sort(kinds, function(a, b)
	return Balance.TARGETS[a].seconds < Balance.TARGETS[b].seconds
end)
for _, kind in kinds do
	local goal, mob = Balance.TARGETS[kind], Mobs[kind]
	f(
		"| %s | %d | %s +%d | %d s | %d | %.0f s | %d | %d |",
		mob.name,
		goal.level,
		goal.tier,
		goal.upgrade,
		goal.seconds,
		mob.health,
		mob.health / Balance.health(kind) * goal.seconds,
		mob.damage,
		math.ceil(Progression.stats(goal.level).maxHealth / mob.damage)
	)
end
fs.writeFile("docs/BALANCE.md", table.concat(out, "\n") .. "\n")
print(`docs/BALANCE.md: {#stuck} stuck, {#off} not at level 10, {#idle} idle points`)
