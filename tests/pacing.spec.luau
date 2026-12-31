-- the first hour has something new often enough, in the simulation of tools/first_hour. The figures are in
-- docs/BALANCE.md: lune run tools/floor_report.luau
local Hour = require("../tools/first_hour")
local Gear = require("../src/shared/Data/Gear")
local Items = require("../src/shared/Data/Items")
local Recipes = require("../src/shared/Data/Recipes")

-- minutes with nothing new: what half of the players may have at most, and what nobody may go over
local QUIET = {
	["follows the quests"] = { half = 5, worst = 7 },
	-- the worst is the last stretch to level 10, which nobody who takes no quest should get for nothing
	-- 2026-12-31: bosses that kill in three blows cost the one who takes no quest more tries at the golem
	["only fights"] = { half = 5.5, worst = 14 },
	["explores"] = { half = 3.5, worst = 5 },
}
-- the first minute and the last that each of these may come to somebody who follows the quests
local WHEN = {
	street_wanderer = { 4, 12 },
	iron = { 4, 12 },
	shadow_rogue = { 15, 26 },
	astral_knight = { 25, 36 },
	fae = { 28, 44 },
	-- it waits behind the Golem, who takes about three tries, so half of the players only have it after the hour
	celestial_coat = { 45, 75 },
}

local played: { [string]: { Hour.Hour } } = {}
local function players(style: string): { Hour.Hour }
	local list = played[style] or Hour.all(style, 1)
	played[style] = list
	return list
end

local function middle(list: { number }): number
	table.sort(list)
	return list[math.ceil(#list / 2)]
end

return {
	["nobody gets stuck in the first hour, whatever he does"] = function()
		for _, style in Hour.STYLES do
			for _, hour in players(style) do
				assert(not hour.stuck, `{hour.race} {style}: {hour.stuck}`)
				assert(hour.level >= 8, `{hour.race} {style} is level {hour.level} after an hour`)
			end
		end
	end,
	["something new comes often enough"] = function()
		for style, limit in QUIET do
			local all = {}
			for _, hour in players(style) do
				local longest = 0
				for _, gap in Hour.gaps(hour, 0) do
					longest = math.max(longest, (gap.to - gap.from) / 60)
				end
				assert(longest <= limit.worst, `{hour.race} {style}: {longest} minutes with nothing new`)
				table.insert(all, longest)
			end
			assert(middle(all) <= limit.half, `{style}: {middle(all)} minutes`)
		end
	end,
	["levels come one at a time after the first ten minutes"] = function()
		for _, hour in players("follows the quests") do
			for level, at in hour.levels do
				local last = hour.levels[level - 1]
				assert(not last or at <= 600 or at - last >= 30, `{hour.race}: {level - 1} and {level} together`)
			end
		end
	end,
	["every suit of armour and every better weapon has its time in the story"] = function()
		-- played on past the hour, so a late one is seen to come at all
		local usual = Hour.LENGTH
		Hour.LENGTH = usual * 1.5
		local long = Hour.all("follows the quests", 1)
		Hour.LENGTH = usual
		for id, when in WHEN do
			local list = {}
			for _, hour in long do
				table.insert(list, (hour.gear[id] or math.huge) / 60)
			end
			local at = middle(list)
			assert(at >= when[1] and at <= when[2], `{id} comes after {at} minutes`)
		end
	end,
	["coins are spent, and nobody carries a heap with nothing to buy"] = function()
		for _, style in Hour.STYLES do
			for _, hour in players(style) do
				assert(hour.spent >= hour.earned * 0.4, `{hour.race} {style}: {hour.spent} of {hour.earned} spent`)
				for minute, coins in hour.coins do
					-- the lights Dunmar keeps sealed cost over 2000, late in the hour that is what he saves for
					assert(coins <= (if minute <= 45 then 1100 else 1800), `{hour.race} {style}: {coins} at {minute}`)
				end
			end
		end
	end,
	["a salve can be paid for by the first hunt in Elderwood"] = function()
		local list = {}
		for _, hour in players("follows the quests") do
			local first = math.huge
			for _, one in hour.news do
				if one.id == "mint_salve" then
					first = math.min(first, one.at / 60)
				end
			end
			table.insert(list, first)
		end
		assert(middle(list) <= 12, `after {middle(list)} minutes`)
	end,
	["every material that falls or grows is used for something somebody needs"] = function()
		local use = {}
		for _, recipe in Recipes do
			for item in recipe.cost do
				use[item] = true
			end
		end
		-- the material of a set that has no models yet is kept for it (Data/Gear)
		for _, set in Gear.sets do
			if not set.live then
				use[set.material] = true
			end
		end
		for id, item in Items do
			assert(item.kind ~= "material" or use[id], `{id} is for nothing`)
			assert(item.kind ~= "material" or item.value, `nobody buys {id}`)
		end
	end,
}
