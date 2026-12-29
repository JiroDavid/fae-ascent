-- the drawn finishers fit their entries: both bodies as long as the beats, nobody further from his root than he may be
local Clip = require("../src/shared/Rules/Clip")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local MobClip = require("../src/shared/Rules/MobClip")

local CLIPS: { [string]: any } = {
	terran = require("../src/shared/Data/FinisherClips/terran"),
	melodin = require("../src/shared/Data/FinisherClips/melodin"),
	noxling = require("../src/shared/Data/FinisherClips/noxling"),
	undra = require("../src/shared/Data/FinisherClips/undra"),
	felyn = require("../src/shared/Data/FinisherClips/felyn"),
	zephyrin = require("../src/shared/Data/FinisherClips/zephyrin"),
	cindren = require("../src/shared/Data/FinisherClips/cindren"),
	forgekin = require("../src/shared/Data/FinisherClips/forgekin"),
	umbral = require("../src/shared/Data/FinisherClips/umbral"),
}

local function each(check)
	for race, sizes in FinisherMoves.races do
		for class, entry in sizes do
			local set = CLIPS[race] and CLIPS[race][class]
			assert(set, `{race} {class} has no clips`)
			check(entry, set, `{race} {class}`)
		end
	end
end

return {
	["attacker and victim are as long as the beats say"] = function()
		each(function(entry, set, name)
			assert(math.abs(set.attacker.length - entry.beats.length) < 1e-3, name)
			local count = 0
			for kind, victim in set.victims do
				count += 1
				assert(math.abs(victim.length - entry.beats.length) < 1e-3, `{name} {kind}`)
				assert(MobClip.decode(victim).root, `{name} {kind}`)
			end
			-- there is no boss with bones yet
			assert(count > 0 or string.find(name, "boss"), name)
		end)
	end,
	["the hips stay near the root and start and end at the guard"] = function()
		each(function(_, set, name)
			local clip = Clip.decode(set.attacker)
			local values = clip.root.values
			for _, p in values do
				assert(math.abs(p[1]) <= 2.5 and math.abs(p[3]) <= 2.5 and p[2] <= 6, name)
			end
			local a, b = values[1], values[#values]
			for i = 1, 3 do
				assert(math.abs(a[i] - b[i]) < 0.02, name)
			end
		end)
	end,
}
