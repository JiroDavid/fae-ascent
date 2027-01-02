local fs = require("@lune/fs")

local Clips6 = {}
for _, file in fs.readDir("src/shared/Data") do
	local part = string.match(file, "^(Clips6%a*)%.luau$")
	for name, clip in if part then (require :: any)(`../src/shared/Data/{part}`) else {} do
		assert(not Clips6[name], name)
		Clips6[name] = clip
	end
end
local RACES = { "forgekin", "noxling", "undra", "terran", "umbral", "zephyrin", "felyn", "melodin" }

local COMBO = { m1_1 = 32, m1_2 = 29, m1_3 = 36, m1_4 = 42, m1_5 = 46 }

return {
	["every track has whole keys in order, and turns of length one"] = function()
		for name, clip in Clips6 do
			for track, flat in clip.tracks do
				local where = `{name} {track}`
				assert(#flat > 0 and #flat % 8 == 0, where)
				local before = -1
				for i = 1, #flat, 8 do
					assert(flat[i] > before and flat[i] <= clip.length * 60 + 0.01, where)
					before = flat[i]
					local sum = 0
					for k = 4, 7 do
						sum += (flat[i + k] / 10000) ^ 2
					end
					assert(math.abs(sum - 1) < 0.01, where)
				end
			end
		end
	end,
	["a weapon is always in the right hand, the left hand or in nobody's"] = function()
		for name, clip in Clips6 do
			for track, runs in clip.hold do
				assert(clip.tracks[track] and runs[1][1] == 0, `{name} {track}`)
				for _, run in runs do
					assert(run[2] == "R" or run[2] == "L" or run[2] == "N", `{name} {track}`)
				end
			end
		end
	end,
	["the greatsword combo is as long as the kit's and its idle and run are loops"] = function()
		local kit = require("../src/shared/Data/Kits/cindren")
		for name in COMBO do
			local move = kit.moves[`cindren_{name}`] or kit.moves[name]
			-- the anim-kit draws the left click now and keeps its own time, see kitswing.spec
			if move and not move.drawn then
				assert(math.abs(move.duration - Clips6[name].length) < 0.02, name)
			end
			assert(not Clips6[name].loop, name)
		end
		assert(Clips6.idle.loop and Clips6.run.loop and Clips6.dagger_idle.loop)
	end,
	["the greatsword's abilities are as long as the kit's, and hit when it does"] = function()
		local kit = require("../src/shared/Data/Kits/cindren")
		for _, name in { "q", "e", "r", "c", "x" } do
			local move, clip = kit.moves[`cindren_{name}`], Clips6[name]
			assert(math.abs(move.duration - clip.length) < 0.02, name)
			assert(math.abs(move.hit - clip.marks.hit1) < 0.02, name)
		end
	end,
	["the clips of a race are as long as the moves of its kit, and hit when they do"] = function()
		for _, race in RACES do
			local kit = require(`../src/shared/Data/Kits/{race}`)
			for id, move in kit.moves do
				local clip = Clips6[`{race}_{move.clip}`]
				if clip and not move.drawn then
					assert(not clip.loop and math.abs(move.duration - clip.length) < 0.02, id)
					assert(not move.hit or math.abs(move.hit - clip.marks.hit1) < 0.02, id)
				end
			end
			for _, loop in { "idle", "walk" } do
				local clip = Clips6[`{race}_{loop}`]
				assert(not clip or clip.loop, `{race} {loop}`)
			end
		end
	end,
}
