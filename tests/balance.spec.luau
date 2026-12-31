local Balance = require("../src/shared/Rules/Balance")
local KitIndex = require("../src/shared/Data/KitIndex")
local Mobs = require("../src/shared/Data/Mobs")
local Loot = require("../src/shared/Data/Loot")
local Moves = require("../src/shared/Data/Moves")

local function races()
	local out = {}
	for race in KitIndex.kits do
		table.insert(out, race)
	end
	return out
end

local function helps(move)
	local linger = move.linger
	return move.heal ~= nil
		or move.shield ~= nil
		or move.guard ~= nil
		or move.stun ~= nil
		or move.drain ~= nil
		or (move.pull or 0) > 0
		-- gets you out of trouble
		or move.dash ~= nil
		or move.buffs ~= nil
		or move.curses ~= nil
		or (linger ~= nil and (linger.heal ~= nil or linger.buffs ~= nil or linger.curses ~= nil))
end

return {
	["no race is far stronger than another once damage and survival are weighed together"] = function()
		local scores, total = {}, 0
		for _, race in races() do
			scores[race] = Balance.race(race)
			total += scores[race].mixed
		end
		local mean = total / #races()
		for race, s in scores do
			assert(math.abs(s.mixed / mean - 1) < 0.06, `{race} is {math.round((s.mixed / mean - 1) * 100)}% off`)
		end
	end,
	["every race can kill and can last on its own"] = function()
		local top = 0
		for _, race in races() do
			top = math.max(top, Balance.race(race).damage)
		end
		for _, race in races() do
			local s = Balance.race(race)
			assert(s.damage >= top * 0.75, `{race} hits too softly: {s.damage} of {top}`)
			assert(s.survival >= 1.4, `{race} cannot last: {s.survival}`)
		end
	end,
	["every kit has skills that hurt and skills that help, and is not all about the team"] = function()
		for _, race in races() do
			local damage, useful, team = 0, 0, 0
			for _, id in Balance.moves(race) do
				local move = Moves[id]
				if not move.ultimate and Balance.attack(id).hits >= 0.3 then
					damage += 1
				end
				if helps(move) then
					useful += 1
				end
				if move.team then
					team += 1
				end
			end
			assert(damage >= 1, `{race} has {damage} damage skills`)
			assert(useful >= 2, `{race} has {useful} helpful skills`)
			assert(team <= 3, `{race} is all about the team`)
		end
	end,
	["the swings of every kit are worth the same"] = function()
		local total = 0
		for _, race in races() do
			total += Balance.combo(race)
		end
		for _, race in races() do
			local off = Balance.combo(race) / (total / #races()) - 1
			assert(math.abs(off) < 0.05, `{race} is {off * 100}% off`)
		end
	end,
	["every kit asks for about the same mana"] = function()
		local total = 0
		for _, race in races() do
			total += Balance.mana(race)
		end
		for _, race in races() do
			local off = Balance.mana(race) / (total / #races()) - 1
			assert(math.abs(off) < 0.1, `{race} is {off * 100}% off`)
		end
	end,
	["the time an enemy should last is written down for every kind, and bosses last longest"] = function()
		for kind in Mobs do
			assert(Balance.TARGETS[kind], kind)
		end
		for kind, goal in Balance.TARGETS do
			local boss = Loot[kind].boss == true
			assert(goal.seconds >= (if boss then 40 else 2) and (boss or goal.seconds <= 20), kind)
			assert(Balance.health(kind) > 0, kind)
		end
	end,
}
