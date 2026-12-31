--!strict
-- the tables of docs/combat/BALANCE.md. With "quick" it leaves the simulated fights out
local process = require("@lune/process")
local BossFights = require("../src/shared/Data/BossFights")
local Difficulty = require("./difficulty")
local Sim = require("./boss_sim")

local quick = process.args[1] == "quick"
print(
	"| Boss | Level | Players | Health | Damage | His life | Ordinary blows survived | Heaviest | Worst attack | Seconds | Safe time | Salves, share of his health | First try | Tries | Left click only wins |"
)
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for _, kind in Difficulty.kinds(true) do
	local row, party = Difficulty.of(kind), Difficulty.party(kind)
	for _, count in if party > 1 then { 1, 2, 4 } else { 1 } do
		local score = if BossFights[kind] and not quick then Sim.score(kind, "first", count, 400) else nil
		local healed, spam = "-", "-"
		if score and score.time > 0 then
			local salves = score.salves * Sim.SALVE
			healed = string.format("%.1f, %d%%", score.salves, salves / (1 + salves + Sim.MEND * score.time) * 100)
			spam = string.format("%d%%", Sim.wins(kind, "spam", count, 400) * 100)
		end
		print(
			`| {kind} | {row.level} | {count}{if count == party and party > 1 then " (made for)" else ""} | {row.health} | {row.damage}`
				.. string.format(
					" | %d | %d (%.1f) | %d (%.1f) | %d%% | %d | %d%% | %s |",
					row.life,
					Difficulty.survives(row.ordinary),
					row.ordinary,
					Difficulty.survives(row.heavy),
					row.heavy,
					row.worst * 100,
					row.seconds(count),
					(if score and score.time > 0 then score.safe else row.safe) * 100,
					if score
						then string.format("%s | %d%% | %.1f | %s", healed, score.first * 100, score.tries, spam)
						else "- | - | - | -"
				)
		)
	end
end
print("\n| Enemy | Level | Health | Damage | Seconds | Ordinary blows that fell him | Heaviest |")
print("|---|---|---|---|---|---|---|")
for _, kind in Difficulty.kinds(false) do
	local row = Difficulty.of(kind)
	print(
		`| {kind}{if Difficulty.HARD[kind] then " (tough)" else ""} | {row.level} | {row.health} | {row.damage}`
			.. string.format(" | %.1f | %d | %d |", row.seconds(1), math.ceil(row.ordinary), math.ceil(row.heavy))
	)
end
