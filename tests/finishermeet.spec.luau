-- at both blows the drawn weapon is in the drawn body: the clips of the six block attackers against those of the enemies,
-- each on the way the game sends him
local Finisher = require("../src/shared/Rules/Finisher")
local FinisherMeet = require("../src/shared/Rules/FinisherMeet")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local FinisherShot = require("../src/shared/Rules/FinisherShot")
local MobClip = require("../src/shared/Rules/MobClip")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")

-- studs between the skin and the weapon. 0.4 of it is the penalty for a blow that only meets a limb
local MOST = 0.6

local RACES = { "cindren", "undra", "forgekin", "umbral", "zephyrin", "felyn", "noxling", "melodin", "terran" }

return {
	["the weapon of every race is in the body at both blows"] = function()
		local off, count = {}, 0
		for _, race in RACES do
			local file = string.upper(string.sub(race, 1, 1)) .. string.sub(race, 2)
			local six = (require :: any)(`../src/shared/Data/Clips6{file}Finish`)
			local victims = (require :: any)(`../src/shared/Data/FinisherClips/{race}`)
			local before = if race == "cindren" then "" else race .. "_"
			for class, entry in FinisherMoves.races[race] do
				for kind, data in Mobs do
					local rig, all = MobRigIndex[kind], victims[class].victims
					local raw = all[kind] or (data.duel and all.bandit)
					if Finisher.class(data.height, data.boss) ~= class or not raw or not rig then
						continue
					end
					local clip = six[`{before}finish_{class}_{kind}`]
						or (data.duel and six[`{before}finish_{class}_bandit`])
						or six[`{before}finish_{class}`]
					assert(clip, `{race} {class} {kind}: no clip`)
					local enemy = {
						stand = data.stand,
						radius = data.radius,
						height = data.height,
						throw = 12,
						rig = rig,
						clip = MobClip.decode(raw),
						keys = entry.victim,
					}
					for i, t in { FinisherMeet.when(race, class, entry.beats.contact, entry.beats.cut) } do
						local p = FinisherShot.mark(entry, data, Mobs[entry.made], t)
						local far, _, part = FinisherShot.meet(race, clip, t, { p[1], p[2] + 3, p[3] }, enemy)
						count += 1
						if far > MOST then
							table.insert(
								off,
								string.format("%s %s %s blow %d: %.2f (%s)", race, class, kind, i, far, part)
							)
						end
					end
				end
			end
		end
		assert(count >= 9 * 2 * 8, count)
		assert(#off == 0, "\n" .. table.concat(off, "\n"))
	end,
	["the moved blows stay between the beats round them"] = function()
		for race, classes in FinisherMeet.BESIDE do
			for class in classes do
				local b = FinisherMoves.races[race][class].beats
				local first, last = FinisherMeet.when(race, class, b.contact, b.cut)
				assert(first > b.meet and first < b.hold and last >= b.hold and last < b.free, `{race} {class}`)
			end
		end
	end,
	["a stroke and a box: beside it, through it and where it goes in"] = function()
		local half = { 1, 1, 1 }
		local far = FinisherMeet.box({ -3, 2.5, 0 }, { 3, 2.5, 0 }, half)
		assert(math.abs(far - 1.5) < 1e-6, far)
		local through, spot = FinisherMeet.box({ -3, 0, 0 }, { 3, 0, 0 }, half)
		assert(through == 0 and spot[1] <= -0.7, spot[1])
	end,
}
