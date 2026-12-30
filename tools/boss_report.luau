--!strict
local BossFights = require("../src/shared/Data/BossFights")
local Sim = require("./boss_sim")

print("boss            players  style     first try  tries  seconds of a win")
for _, kind in { "hesta", "drowned_toll", "antler_king", "red_cradle", "vaelith", "dust_heir" } do
	local party = BossFights[kind].party
	for _, count in if party > 1 then { 1, party } else { 1 } do
		for _, style in { "expert", "careful", "average", "careless" } do
			local score = Sim.score(kind, style, count, 600)
			print(
				string.format(
					"%-15s %7d  %-9s %8.0f%% %6.1f %8.0f",
					kind,
					count,
					style,
					score.first * 100,
					score.tries,
					score.time
				)
			)
		end
	end
end
