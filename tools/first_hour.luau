--!strict
-- the first hour of somebody new, played with the rules and data of the game (tools/floor_sim does the fights and the
-- walking). It writes down everything he meets, gets or learns for the first time, so that long stretches with nothing
-- new can be found. Three kinds of player: one follows the quests, one only fights, one wants to see everything
-- lune run tools/floor_report.luau writes it down, tests/pacing.spec.luau holds the hour to its limits
local Items = require("../src/shared/Data/Items")
local Map = require("../src/shared/Data/MapLayout")
local Mobs = require("../src/shared/Data/Mobs")
local Quests = require("../src/shared/Data/Quests")
local Races = require("../src/shared/Data/Races")
local Bounty = require("../src/shared/Rules/Bounty")
local Crafting = require("../src/shared/Rules/Crafting")
local Ferry = require("../src/shared/Rules/Ferry")
local Quest = require("../src/shared/Rules/Quest")
local Sim = require("./floor_sim")

local Hour = {}
Hour.LENGTH = 3600
Hour.STYLES = { "follows the quests", "only fights", "explores" }

export type News = { at: number, kind: string, id: string, level: number }
export type Hour = {
	race: string,
	style: string,
	news: { News },
	-- coins in the bag at the end of every minute
	coins: { number },
	earned: number,
	spent: number,
	-- when each level was reached, and how much each level had in it
	levels: { [number]: number },
	-- when each piece of armour and weapon tier came into his hands
	gear: { [string]: number },
	-- materials: how many were ever had, and used up
	had: { [string]: number },
	used: { [string]: number },
	deaths: number,
	level: number,
	stuck: string?,
}

-- how long he looks round at a place, in seconds
local LOOK = 12
-- enemies he fights in a field that is new to him before he goes on
local TASTE = 4
-- how far away he notices the mark over somebody who has a job
local NOTICES = 90
local OVER = "the hour is over"

local FIELDS = {
	{ kinds = { "slime" }, from = 1 },
	{ kinds = { "boar", "spitter" }, from = 3 },
	{ kinds = { "wolf" }, from = 6 },
	{ kinds = { "oni", "wendigo" }, from = 8 },
}

-- compares the save with how it was a moment ago
local function observe(h: Sim.Hero, hour: Hour)
	local p = h.p
	local seen: { [string]: boolean } = {}
	local bag: { [string]: number } = {}
	local coins, level = p.coins, 1

	local function note(kind: string, id: string)
		local key = `{kind} {id}`
		if not seen[key] then
			seen[key] = true
			table.insert(hour.news, { at = math.min(h.time, Hour.LENGTH), kind = kind, id = id, level = p.level })
		end
	end

	h.meet = function(_, kind, id)
		note(kind, id)
	end
	h.watch = function()
		while #hour.coins < h.time // 60 and #hour.coins < Hour.LENGTH / 60 do
			table.insert(hour.coins, p.coins)
		end
		if p.coins > coins then
			hour.earned += p.coins - coins
		else
			hour.spent += coins - p.coins
		end
		coins = p.coins
		while level < p.level do
			level += 1
			hour.levels[level] = if h.time <= Hour.LENGTH then h.time else nil :: any
			note("level", tostring(level))
		end
		for id in p.skills.unlocked do
			note("skill", id)
		end
		if p.skills.rank > 1 then
			note("rank", tostring(p.skills.rank))
		end
		if p.weapon.id ~= "" then
			note("weapon", p.weapon.id)
			local tier = Items[p.weapon.id].tier :: string
			hour.gear[tier] = hour.gear[tier] or h.time
			-- a new blade starts at nothing, so its steps are new again
			if p.weapon.upgrade > 0 then
				note("upgrade", `{tier} +{p.weapon.upgrade}`)
			end
		end
		for id, n in p.inventory do
			local item = Items[id]
			if n > (bag[id] or 0) then
				hour.had[id] = (hour.had[id] or 0) + n - (bag[id] or 0)
				note(if item.kind == "armour" then "armour" elseif Crafting.single(id) then "keepsake" else "item", id)
				if item.kind == "armour" then
					hour.gear[id] = hour.gear[id] or h.time
				end
			end
		end
		for id, n in bag do
			if n > (p.inventory[id] or 0) then
				hour.used[id] = (hour.used[id] or 0) + n - (p.inventory[id] or 0)
			end
		end
		bag = table.clone(p.inventory)
		for id in p.quests.active do
			note("quest", id)
		end
		for id in p.quests.done do
			note("quest", id)
			note("quest done", id)
		end
		for id in p.bounties.done do
			note("bounty done", id)
		end
		if h.time >= Hour.LENGTH then
			error(OVER, 0)
		end
	end
end

local function sorted(t: { [string]: any }): { string }
	local ids = {}
	for id in t do
		table.insert(ids, id)
	end
	table.sort(ids)
	return ids
end

-- hunts in the best field his level allows, tells every kind apart and goes home when there is something to make
local function fightOn(h: Sim.Hero)
	local p = h.p
	-- whoever has beaten the golem does not begin again with slimes
	local turn, floor, shopped = 0, if p.quests.done.the_thorn_golem then #FIELDS else 1, 0
	while true do
		-- he walks home for something to hold or wear, or once in a level
		if p.level > shopped or (Sim.wants(h) and turn % 2 == 0) then
			shopped = p.level
			Sim.errands(h)
		end
		local field = 1
		for i, one in FIELDS do
			if p.level >= one.from then
				field = i
			end
		end
		field = math.max(math.min(field, floor), 1)
		local kinds = table.clone(FIELDS[field].kinds)
		if p.level >= 9 then
			-- the two at the end are what is left to try himself on
			table.insert(kinds, "bramble_witch")
		end
		if p.level >= 10 or (p.inventory.bramble_thorn or 0) > 0 then
			table.insert(kinds, "thorn_golem")
		end
		turn += 1
		local kind = kinds[(turn - 1) % #kinds + 1]
		local before, level = h.row.kills, p.level
		local most = if #kinds == 1 then 12 else 4
		if Map.areas[Map.hunts[kind]].boss then
			most = 1
		end
		local lost = h.row.lost
		Sim.hunt(h, kind, function()
			return h.row.kills >= before + most or p.level > level or h.row.lost >= lost + 2
		end)
		-- two falls and he goes back to what he can handle
		floor = if h.row.lost >= lost + 2 then math.max(1, field - 1) else math.min(#FIELDS, math.max(floor, field) + 1)
		h.row.lost = 0
	end
end

type Sight = { kind: string, id: string, x: number, z: number, fights: string? }

local function sights(): { Sight }
	local list: { Sight } = {}
	for _, id in sorted(Map.npcs) do
		table.insert(list, { kind = "person", id = id, x = Map.npcs[id][1], z = Map.npcs[id][2] })
	end
	for _, id in sorted(Map.areas) do
		local area = Map.areas[id]
		if id ~= "town" then
			table.insert(list, { kind = "place", id = id, x = area.x, z = area.z })
		end
	end
	for _, hall in Map.halls do
		table.insert(list, { kind = "place", id = hall.id, x = hall.x, z = hall.z })
	end
	return list
end

local function low(field: string): number
	local levels = Map.areas[field] and Map.areas[field].levels
	return if levels then tonumber(string.match(levels, "^%d+")) :: number else 1
end

local function story(h: Sim.Hero): string?
	for id in h.p.quests.active do
		if Quests[id] then
			return id
		end
	end
	return nil
end

-- somebody with a job for him stands close by, with the mark over his head
local function offered(h: Sim.Hero): boolean
	for _, id in Quest.FIRST do
		local at = Map.npcs[Quests[id].npc]
		if Quest.available(h.p, id) and (at[1] - h.x) ^ 2 + (at[2] - h.z) ^ 2 < NOTICES ^ 2 then
			return true
		end
	end
	return false
end

local function work(h: Sim.Hero, id: string): () -> boolean
	return function()
		return (h.p.quests.active[id] or math.huge) >= Quests[id].count
	end
end

-- goes from sight to sight, the nearest first and one island after the other, and takes what he is offered on the way
local function explore(h: Sim.Hero, today: number)
	local p = h.p
	local left = sights()
	local function talk(npc: string)
		if #Quest.record(p, { kind = "talk", target = npc }) > 0 then
			Sim.pass(h, 0)
		end
		for id in table.clone(p.quests.active) do
			if Quests[id] and Quest.receiver(Quests[id]) == npc and work(h, id)() then
				assert(Quest.turnIn(p, id, npc))
				Bounty.refresh(p, today)
				Sim.tend(h)
			end
		end
		for _, id in Quest.FIRST do
			if Quests[id].npc == npc and Quest.available(p, id) then
				assert(Quest.accept(p, id))
			end
		end
		Sim.pass(h, 0)
	end
	local function onward(): boolean
		local id = story(h)
		local quest = id and Quests[id]
		if not id or not quest then
			for _, one in Quest.FIRST do
				if
					Quest.available(p, one)
					and Ferry.nearest(Map.npcs[Quests[one].npc][1], Map.npcs[Quests[one].npc][2])
						== Ferry.nearest(h.x, h.z)
				then
					Sim.visit(h, Quests[one].npc)
					talk(Quests[one].npc)
					return true
				end
			end
			return false
		end
		if not work(h, id)() then
			if quest.kind == "kill" then
				local kind = next(quest.targets) :: string
				local field = Map.areas[Map.hunts[kind]]
				if p.level < low(Map.hunts[kind]) - 1 or Ferry.nearest(field.x, field.z) ~= Ferry.nearest(h.x, h.z) then
					return false
				end
				Sim.hunt(h, kind, work(h, id))
			elseif quest.kind == "gather" then
				Sim.gather(h, quest.targets, function(item)
					Quest.record(p, { kind = "gather", target = item })
				end)
			elseif quest.kind == "craft" then
				for target in quest.targets do
					if Sim.mine(h, target) then
						Sim.forge(h, target)
						break
					end
				end
			else
				local who = next(quest.targets) :: string
				Sim.visit(h, who)
				talk(who)
			end
		end
		local to = Quest.receiver(quest)
		Sim.visit(h, to)
		talk(to)
		return true
	end

	while #left > 0 do
		Sim.handIn(h)
		-- the job in hand first when it is on this island, then the nearest thing he has not seen
		local id = story(h)
		if (id or offered(h)) and onward() then
			Sim.errands(h)
			continue
		end
		local here, best, closest = Ferry.nearest(h.x, h.z), 0, math.huge
		for i, sight in left do
			local far = (sight.x - h.x) ^ 2 + (sight.z - h.z) ^ 2
			if Ferry.nearest(sight.x, sight.z) ~= here then
				far += 1e8
			end
			if sight.kind == "place" and p.level < low(sight.id) - 1 then
				far += 1e9
			end
			if far < closest then
				best, closest = i, far
			end
		end
		if closest >= 1e9 then
			break
		end
		local sight = table.remove(left, best) :: Sight
		if sight.kind == "person" then
			Sim.visit(h, sight.id)
			talk(sight.id)
			Sim.errands(h)
			continue
		end
		Sim.go(h, sight.x, sight.z)
		if h.meet then
			h.meet(h, "place", sight.id)
		end
		Sim.pass(h, LOOK)
		for _, kind in sorted(Map.hunts) do
			if Map.hunts[kind] == sight.id then
				local before, lost = h.row.kills, h.row.lost
				local most = if Map.areas[sight.id].boss then 1 else TASTE
				Sim.hunt(h, kind, function()
					return h.row.kills >= before + most or h.row.lost > lost
				end)
			end
		end
		for _, node in Map.nodes do
			if (node.x - sight.x) ^ 2 + (node.z - sight.z) ^ 2 < 100 ^ 2 then
				Sim.gather(h, { [node.item] = true }, function(item)
					Bounty.record(p, { kind = "gather", target = item })
					Quest.record(p, { kind = "gather", target = item })
				end)
				break
			end
		end
	end
	-- he has seen what he can: the story shows him the rest
	while true do
		local id = story(h)
		if not onward() then
			local quest = if id then Quests[id] else nil
			if not quest then
				for _, one in Quest.FIRST do
					if Quest.available(p, one) then
						quest = Quests[one]
						Sim.visit(h, Quests[one].npc)
						talk(Quests[one].npc)
						break
					end
				end
				if not quest then
					break
				end
			else
				local kind = next(quest.targets) :: string
				local field = Map.hunts[kind]
				if p.level < low(field) - 1 then
					local level = p.level
					Sim.hunt(h, if level < 3 then "slime" elseif level < 6 then "boar" else "wolf", function()
						return p.level > level
					end)
				else
					local area = Map.areas[field]
					Sim.go(h, area.x, area.z)
				end
			end
		end
		Sim.errands(h)
	end
	fightOn(h)
end

-- style is one of STYLES. Everybody fights like the average player of floor_sim
function Hour.play(race: string, style: string, seed: number): Hour
	local h = Sim.hero(race, "average", seed)
	local hour: Hour = {
		race = race,
		style = style,
		news = {},
		coins = {},
		earned = 0,
		spent = 0,
		levels = {},
		gear = {},
		had = {},
		used = {},
		deaths = 0,
		level = 1,
	}
	observe(h, hour)
	Sim.row(h, style)
	local today = (20816 + seed) * 86400
	local ok, problem = (xpcall :: any)(function()
		if style == "follows the quests" then
			Sim.run(race, "average", seed, 20816 + seed, false, h)
			h.free = true
			fightOn(h)
		elseif style == "only fights" then
			h.free = true
			fightOn(h)
		else
			h.free = true
			explore(h, today)
		end
	end, function(err)
		return if err == OVER then err else debug.traceback(tostring(err))
	end)
	assert(not ok and problem == OVER, `{race} {style}: {problem}`)
	hour.deaths, hour.level, hour.stuck = h.deaths, h.p.level, h.out.stuck
	return hour
end

-- the stretches with nothing new that are longer than this many seconds. A fight with a boss does not count, that is
-- as long as he needs for it
export type Gap = { from: number, to: number, after: News, before: News? }
function Hour.gaps(hour: Hour, least: number): { Gap }
	local out: { Gap } = {}
	local news = hour.news
	for i, one in news do
		local following = news[i + 1]
		local til = if following then following.at else Hour.LENGTH
		local boss = one.kind == "enemy" and Mobs[one.id].boss
		if til - one.at > least and not boss then
			table.insert(out, { from = one.at, to = til, after = one, before = following })
		end
	end
	return out
end

local function middle(list: { number }): number
	table.sort(list)
	return list[math.ceil(#list / 2)]
end

-- the middle of many players for each line of the table, "never" where fewer than half of them got there
export type Line = { name: string, value: string }
function Hour.summary(hours: { Hour }): { Line }
	local out: { Line } = {}
	local quiet, long, skipped = {}, 0, 0
	for _, hour in hours do
		local longest = 0
		for _, gap in Hour.gaps(hour, 0) do
			longest = math.max(longest, gap.to - gap.from)
		end
		table.insert(quiet, longest / 60)
		long += if longest > 300 then 1 else 0
		skipped += if hour.levels[8] and hour.levels[8] - hour.levels[7] < 1 then 1 else 0
	end
	local half = middle(quiet)
	table.insert(out, {
		name = "Longest stretch with nothing new, middle and worst",
		value = string.format("%.1f, %.1f min", half, quiet[#quiet]),
	})
	table.insert(out, { name = "Players with a stretch over 5 minutes", value = `{long} of {#hours}` })
	local function moment(name: string, of: (Hour) -> number?)
		local list = {}
		for _, hour in hours do
			table.insert(list, of(hour) or math.huge)
		end
		local at = middle(list)
		table.insert(
			out,
			{ name = name, value = if at < math.huge then string.format("%.0f min", at / 60) else "never" }
		)
	end
	for _, level in { 3, 5, 6, 7, 8, 9, 10 } do
		moment(`Level {level}`, function(hour)
			return hour.levels[level]
		end)
	end
	table.insert(out, { name = "Levels 7 and 8 at the same moment", value = `{skipped} of {#hours}` })
	for _, id in { "street_wanderer", "iron", "shadow_rogue", "astral_knight", "fae", "celestial_coat" } do
		moment(if Items[id] then Items[id].name else `A weapon of {id}`, function(hour)
			return hour.gear[id]
		end)
	end
	local coins = {}
	for minute = 10, 60, 10 do
		local list = {}
		for _, hour in hours do
			table.insert(list, hour.coins[minute])
		end
		table.insert(coins, tostring(middle(list)))
	end
	table.insert(out, { name = "Coins after 10, 20, 30, 40, 50, 60 min", value = table.concat(coins, ", ") })
	local earned, spent = {}, {}
	for _, hour in hours do
		table.insert(earned, hour.earned)
		table.insert(spent, hour.spent)
	end
	table.insert(out, { name = "Coins earned, spent", value = `{middle(earned)}, {middle(spent)}` })
	return out
end

function Hour.all(style: string, seeds: number): { Hour }
	local hours = {}
	for _, race in sorted(Races) do
		for seed = 1, seeds do
			table.insert(hours, Hour.play(race, style, seed))
		end
	end
	return hours
end

return Hour
