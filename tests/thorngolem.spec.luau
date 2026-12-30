local Bosses = require("../src/shared/Data/Bosses")
local Mobs = require("../src/shared/Data/Mobs")
local NewMobs = require("../src/shared/Data/NewMobs")
local SoundMap = require("../src/shared/Data/SoundMap")
local SoundRules = require("../src/shared/Rules/SoundRules")

local function clips(kind: string): any
	local out = {}
	for _, file in { kind, kind .. "_2" } do
		local ok, part = pcall(require, "../src/shared/Data/MobClips/" .. file)
		if ok then
			for name, clip in part :: any do
				out[name] = clip
			end
		end
	end
	return out
end

return {
	["the golem built again fights the same fight"] = function()
		assert(NewMobs.replaces.thorn_golem_new == "thorn_golem")
		assert(Bosses.thorn_golem_new == Bosses.thorn_golem)
		assert(Mobs.thorn_golem_new.health == Mobs.thorn_golem.health)
		assert(Mobs.thorn_golem_new.attacks == Mobs.thorn_golem.attacks)
	end,
	["its clips keep every length and mark of the old ones"] = function()
		local old, new = clips("thorn_golem"), clips("thorn_golem_new")
		local count = 0
		for name, clip in old do
			local other = assert(new[name], name)
			-- the gait is the new body's own, played to its stride
			if name ~= "walk" and name ~= "run" then
				assert(math.abs(other.length - clip.length) < 0.001, name)
			end
			if string.sub(name, 1, 7) == "attack_" then
				count += 1
				for mark, at in clip.marks or {} do
					assert(math.abs(other.marks[mark] - at) < 0.001, `{name} {mark}`)
				end
			end
		end
		assert(count == 8, count)
	end,
	["it speaks with the old voice"] = function()
		local layers = SoundRules.layers(SoundMap.CUES.voice_attack, { kind = "thorn_golem_new" })
		assert(#layers == 1 and layers[1].sound == "thorn_golem_attack")
	end,
}
