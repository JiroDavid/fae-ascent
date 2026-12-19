local Balance = require("../src/shared/Rules/Balance")
local Attacks = require("../src/shared/Data/Attacks")
local Moves = require("../src/shared/Data/Moves")

local function races()
	local out = {}
	for race in Attacks.rows do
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
	["every race has damage attacks and helpful ones to choose between"] = function()
		for _, race in races() do
			local keys = Balance.moves(race)
			local damage, useful, team = 0, 0, 0
			for _, id in keys do
				local move = Moves[id]
				if Balance.attack(id).hits >= 0.4 then
					damage += 1
				end
				if helps(move) then
					useful += 1
				end
				if move.team then
					team += 1
				end
			end
			assert(damage >= 4, `{race} has {damage} damage attacks`)
			assert(useful >= 3, `{race} has {useful} helpful attacks`)
			assert(team <= 5, `{race} is all about the team`)
		end
	end,
	["a burn is part of the damage of its attack, not more on top"] = function()
		local move = Moves.noxling_ill_omen
		local plain = Moves.noxling_widows_crescent
		local cooldownRatio = move.cooldown / plain.cooldown
		local a = move.multiplier + move.burn.multiplier
		local b = plain.multiplier + plain.burn.multiplier
		assert(math.abs(a / b - cooldownRatio) < 0.01, `{a} {b}`)
	end,
}
