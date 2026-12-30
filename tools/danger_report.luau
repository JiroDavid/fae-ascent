-- how often the simulated players of tools/floor_sim fall before they win, boss by boss and on the hunts
-- run with: lune run tools/danger_report.luau [seeds]
local process = require("@lune/process")
local Races = require("../src/shared/Data/Races")
local Sim = require("./floor_sim")
local Mobs = require("../src/shared/Data/Mobs")

local SEEDS = tonumber(process.args[1]) or 8
-- kind=times, to try a damage before it goes into Data/Mobs
for pair in string.gmatch(process.args[2] or "", "[^,]+") do
	local kind, times = string.match(pair, "(.-)=(.*)")
	Mobs[kind :: string].damage *= tonumber(times) :: number
end

local STYLES = { "careful", "average", "poor" }
local BOSSES = { "the_bramble_witch", "the_thorn_golem" }

local races = {}
for name in Races do
	table.insert(races, name)
end
table.sort(races)

for _, style in STYLES do
	local boss: { [string]: { number } } = {}
	local hunts: { [string]: number } = {}
	local runs, stuck = 0, 0
	for at, race in races do
		for seed = 1, SEEDS do
			local r = Sim.run(race, style, at * 100 + seed, 20816 + seed)
			runs += 1
			stuck += if r.stuck then 1 else 0
			for _, row in r.rows do
				if table.find(BOSSES, row.id) then
					boss[row.id] = boss[row.id] or {}
					table.insert(boss[row.id], row.lost + 1)
				else
					hunts[row.id] = (hunts[row.id] or 0) + row.lost
				end
			end
		end
	end
	print(`\n{style}: {runs} runs, {stuck} stuck`)
	for _, id in BOSSES do
		local tries = boss[id] or {}
		table.sort(tries)
		local first, three, total = 0, 0, 0
		for _, n in tries do
			first += if n == 1 then 1 else 0
			three += if n <= 3 then 1 else 0
			total += n
		end
		print(
			string.format(
				"%s: first try %.0f%%, within three %.0f%%, mean tries %.2f, worst %d",
				id,
				100 * first / #tries,
				100 * three / #tries,
				total / #tries,
				tries[#tries]
			)
		)
	end
	local ids = {}
	for id in hunts do
		table.insert(ids, id)
	end
	table.sort(ids)
	local out = {}
	for _, id in ids do
		if hunts[id] > 0 then
			table.insert(out, string.format("%s %.2f", id, hunts[id] / runs))
		end
	end
	print("falls per run on other quests: " .. table.concat(out, ", "))
end
