-- every enemy against the player it is made for: his level, his weapon and his armour (tools/difficulty.luau). The
-- numbers and the reasons are in docs/combat/BALANCE.md
local BossFights = require("../src/shared/Data/BossFights")
local Mobs = require("../src/shared/Data/Mobs")
local Balance = require("../src/shared/Rules/Balance")
local BossFight = require("../src/shared/Rules/BossFight")
local Difficulty = require("../tools/difficulty")

local function inside(value: number, band: { number }): boolean
	return value >= band[1] and value <= band[2]
end

return {
	["a boss fells him in a few blows and never in one"] = function()
		local wrong = {}
		for _, kind in Difficulty.kinds(true) do
			local row = Difficulty.of(kind)
			local ordinary, heavy = Difficulty.survives(row.ordinary), Difficulty.survives(row.heavy)
			if not inside(ordinary, Difficulty.BOSS.ordinary) then
				table.insert(wrong, `{kind}: he survives {ordinary} ordinary blows`)
			end
			if not inside(heavy, Difficulty.BOSS.heavy) then
				table.insert(wrong, `{kind}: he survives {heavy} of its heaviest`)
			end
			-- every blow is answerable, but a whole chain nobody answers may kill (2026-12-31)
			if row.worst > 1.9 then
				table.insert(wrong, `{kind}: one whole attack takes {row.worst} of his health`)
			end
		end
		assert(#wrong == 0, table.concat(wrong, "\n"))
	end,
	["a boss lasts its health in well over half a minute of nothing but striking"] = function()
		local wrong = {}
		for i, kind in Difficulty.kinds(true) do
			local seconds = Difficulty.of(kind).seconds(Difficulty.party(kind))
			local band = if i == 1 then Difficulty.BOSS.first else Difficulty.BOSS.seconds
			if not inside(seconds, band) then
				table.insert(wrong, `{kind}: {seconds} seconds`)
			end
		end
		assert(#wrong == 0, table.concat(wrong, "\n"))
	end,
	["more players never make a boss of that size drag or melt"] = function()
		for _, kind in Difficulty.kinds(true) do
			local row = Difficulty.of(kind)
			for _, count in { 2, 4 } do
				local share = row.seconds(count) / row.seconds(1)
				assert(share > 0.7 and share <= 1, `{kind}: {count} players need {share} of the time of one`)
			end
		end
	end,
	["a quarter of a boss fight at least is time to strike"] = function()
		for _, kind in Difficulty.kinds(true) do
			local safe = Difficulty.of(kind).safe
			assert(safe > 0.25 and safe < 0.8, `{kind}: {safe}`)
		end
	end,
	["common enemies fall quickly, tough ones take a moment, both hurt"] = function()
		local wrong = {}
		for _, kind in Difficulty.kinds(false) do
			local row = Difficulty.of(kind)
			local bands = if Difficulty.HARD[kind] then Difficulty.TOUGH else Difficulty.COMMON
			-- health is a round number, so the last tenth of a second is let go
			if not inside(math.round(row.seconds(1) * 5) / 5, bands.seconds) then
				table.insert(wrong, `{kind}: {row.seconds(1)} seconds`)
			end
			if not inside(math.ceil(row.ordinary), bands.falls) then
				table.insert(wrong, `{kind}: {math.ceil(row.ordinary)} blows fell him`)
			end
			if row.heavy <= 2 then
				table.insert(wrong, `{kind}: its heaviest fells him in two`)
			end
		end
		assert(#wrong == 0, table.concat(wrong, "\n"))
	end,
	["the bosses come one after another, and the tables agree on when"] = function()
		local last = 0
		for _, kind in Difficulty.kinds(true) do
			local goal, row = Balance.TARGETS[kind], BossFights[kind]
			if kind ~= "thorn_golem_new" and kind ~= "bramble_witch_new" then
				assert(goal.level > last, `{kind} shares its level with another`)
			end
			last = goal.level
			if row then
				assert(row.level == goal.level and row.seconds == goal.seconds, kind)
				assert(Mobs[kind].health == row.health and Mobs[kind].damage == row.damage, kind)
			end
		end
	end,
	["a few bosses are made for a party, and their name says so"] = function()
		local many = 0
		for kind, row in BossFights do
			local line = BossFight.billing(row, "the First")
			if row.party > 1 then
				many += 1
				assert(line ~= "the First" and BossFight.billing(row), kind)
			else
				assert(line == "the First", kind)
			end
		end
		assert(many >= 2 and many <= 3, `{many} party bosses`)
		assert(BossFight.billing(nil, nil) == nil)
	end,
}
