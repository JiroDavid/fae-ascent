-- prints how strong every race is alone, run with: lune run tools/balance_report.luau
local Balance = require("../src/shared/Rules/Balance")
local Attacks = require("../src/shared/Data/Attacks")
local Moves = require("../src/shared/Data/Moves")
local races = {}
for race in Attacks.rows do
	table.insert(races, race)
end
table.sort(races)
for _, race in races do
	local r = Balance.race(race)
	print(string.format("%-9s damage %5.2f  survival %5.2f  mixed %5.2f", race, r.damage, r.survival, r.mixed))
end
if require("@lune/process").args[1] == "detail" then
	for _, race in races do
		local keys, ult = Balance.moves(race)
		table.insert(keys, ult)
		for _, id in keys do
			local p = Balance.attack(id)
			print(
				string.format(
					"  %-30s hits %.2f boost %.2f haste %.2f life %.3f guard %.2f cd %d",
					id,
					p.hits,
					p.boost,
					p.haste,
					p.life,
					p.guard,
					Moves[id].cooldown
				)
			)
		end
	end
end
