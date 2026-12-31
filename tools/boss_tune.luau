--!strict
-- prints, for every boss with a row, the damage that makes the middle blow fell him in HITS and the health (in steps)
-- that brings a first timer nearest to TRIES for Sim.STYLES.first. It changes nothing: lune run tools/boss_tune.luau
local BossFights = require("../src/shared/Data/BossFights")
local Difficulty = require("./difficulty")
local Sim = require("./boss_sim")

local TRIES, FIRST_TRIES = 5, 4
local RUNS = 80

local only = require("@lune/process").args
for _, kind in Difficulty.kinds(true) do
	if #only > 0 and not table.find(only, kind) then
		continue
	end
	local row = BossFights[kind]
	if not row then
		continue
	end
	local first = kind == "hesta"
	local player = Sim.player(kind)
	local life = player.health / (1 - player.guard)
	local middle, most = Difficulty.blows(kind)
	local damage = math.floor(math.min(life / ((if first then 2.9 else 2.75) * middle), life / (1.08 * most)))
	local was, health, party = row.damage, row.health, row.party
	row.damage = damage
	local seconds = Difficulty.of(kind).seconds(Difficulty.party(kind))
	local low, high = if first then 50 else 55, if first then 100 else 200
	local goal = if first then FIRST_TRIES else TRIES
	-- more health, more tries: halve the range until it is narrow
	for _ = 1, 6 do
		local want = (low + high) / 2
		row.health = math.round(health * want / seconds / 100) * 100
		if Sim.score(kind, "first", party, RUNS, 14).tries > goal then
			high = want
		else
			low = want
		end
	end
	row.health = math.round(health * (low + high) / 2 / seconds / 100) * 100
	local found = Sim.score(kind, "first", party, RUNS, 14)
	-- the shortest fight there may be and still too hard: the blows come down, but three never stop being enough
	local least = math.ceil(life / (2.99 * middle))
	while found.tries > goal + 1 and row.damage > least do
		row.damage = math.max(math.floor(row.damage * 0.95), least)
		found = Sim.score(kind, "first", party, RUNS, 14)
	end
	print(
		string.format(
			"%s damage %d -> %d, health %d -> %d, %d s (fight %d s), tries %.1f, won first %d%%, spam %d%%",
			kind,
			was,
			row.damage,
			health,
			row.health,
			Difficulty.of(kind).seconds(party) * row.health / health,
			found.time,
			found.tries,
			found.first * 100,
			Sim.wins(kind, "spam", party, RUNS) * 100
		)
	)
	row.damage, row.health = was, health
end
