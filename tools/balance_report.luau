-- prints how strong the kit of every race is alone and how long every enemy lasts
-- run with: lune run tools/balance_report.luau, "detail" after it adds a line for every skill
local Balance = require("../src/shared/Rules/Balance")
local KitIndex = require("../src/shared/Data/KitIndex")
local Mobs = require("../src/shared/Data/Mobs")
local Moves = require("../src/shared/Data/Moves")
local Progression = require("../src/shared/Rules/Progression")

local races = {}
for race in KitIndex.kits do
	table.insert(races, race)
end
table.sort(races)
for _, race in races do
	local r = Balance.race(race)
	print(
		string.format(
			"%-9s damage %5.2f  survival %5.2f  mixed %5.2f  mana %4.1f/s  combo %4.2f/s",
			race,
			r.damage,
			r.survival,
			r.mixed,
			Balance.mana(race),
			Balance.combo(race)
		)
	)
end
print()
for kind, goal in Balance.TARGETS do
	local need, mob = Balance.health(kind), Mobs[kind]
	local now = if mob
		then string.format(
			"has %d, lasts %.1f s, damage %d fells a player without armour in %d blows",
			mob.health,
			mob.health / need * goal.seconds,
			mob.damage,
			math.ceil(Progression.stats(goal.level).maxHealth / mob.damage)
		)
		else "not in Mobs"
	print(
		string.format(
			"%-14s level %2d %-4s +%d  target %3d s  needs %5d health  %s",
			kind,
			goal.level,
			goal.tier,
			goal.upgrade,
			goal.seconds,
			math.round(need),
			now
		)
	)
end
if require("@lune/process").args[1] == "detail" then
	for _, race in races do
		for _, id in Balance.moves(race) do
			local p = Balance.attack(id)
			print(
				string.format(
					"  %-14s hits %.2f boost %.2f haste %.2f life %.3f guard %.2f cd %d",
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
