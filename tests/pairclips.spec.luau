-- the drawn finishers fit their entries: both bodies as long as the beats, nobody further from his root than he may be
local Clip = require("../src/shared/Rules/Clip")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local MobClip = require("../src/shared/Rules/MobClip")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")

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

-- who has a drawn part in each size; the name has to be the Kind of the enemy, the game looks it up by that
local KINDS = {
	small = { "slime", "wolf", "boar", "spitter" },
	big = { "oni", "wendigo" },
	boss = { "bramble_witch" },
	giant = { "thorn_golem" },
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
			for kind, own in set.attackers or {} do
				assert(set.victims[kind] and math.abs(own.length - entry.beats.length) < 1e-3, `{name} {kind}`)
			end
			for kind, victim in set.victims do
				assert(math.abs(victim.length - entry.beats.length) < 1e-3, `{name} {kind}`)
				assert(MobClip.decode(victim).root, `{name} {kind}`)
			end
		end)
	end,
	["every kind of enemy has its part, made for the joints it has"] = function()
		for race, set in CLIPS do
			for class, kinds in KINDS do
				for _, kind in kinds do
					local victim = set[class].victims[kind]
					assert(victim, `{race} {class} {kind}`)
					local has = {}
					for _, joint in MobRigIndex[kind].joints do
						has[joint.name] = true
					end
					for joint in MobClip.decode(victim).joints do
						assert(has[joint], `{race} {class} {kind}: no joint {joint}`)
					end
				end
			end
		end
	end,
	["the hips stay near the root and start and end at the guard"] = function()
		each(function(_, set, name)
			local all = { set.attacker }
			for _, own in set.attackers or {} do
				table.insert(all, own)
			end
			for _, raw in all do
				local values = Clip.decode(raw).root.values
				for _, p in values do
					assert(math.abs(p[1]) <= 2.5 and math.abs(p[3]) <= 2.5 and p[2] <= 6, name)
				end
				local a, b = values[1], values[#values]
				for i = 1, 3 do
					assert(math.abs(a[i] - b[i]) < 0.02, name)
				end
			end
		end)
	end,
	["the golem keeps the body of its last phase only where the clip draws it"] = function()
		for race, set in CLIPS do
			assert(set.giant.victims.thorn_golem.marks.own == 0, race)
			assert(set.boss.victims.bramble_witch.marks.own == nil, race)
		end
	end,
}
