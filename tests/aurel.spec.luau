-- Aurel as his clips and his row have him: the sword arm is out when a blow lands, and the body travels in the clip as
-- far as the server carries it. art/mobs/work/aurel_clips.json is written by art/mobs/clips_aurel.py
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local BossFights = require("../src/shared/Data/BossFights")

local report: any = serde.decode("json", fs.readFile("art/mobs/work/aurel_clips.json"))
local row = BossFights.aurel

return {
	["the arm is out on every blow of the blade, and stays out"] = function()
		for id in row.attacks do
			local clip = assert(report[`attack_{id}`], `no clip for {id}`)
			assert(clip.extension and clip.extension.hit1, `{id}: not measured`)
			for mark, both in clip.extension do
				assert(both[1] >= 0.97 and both[2] >= 0.97, `{id} {mark}: arm {both[1]} then {both[2]}`)
			end
		end
	end,

	["the clip walks as far as the server carries him"] = function()
		for id, attack in row.attacks do
			local drawn, moved = 0, 0
			for _, step in report[`attack_{id}`].travel do
				drawn -= step[4]
			end
			for _, step in attack.moves or {} do
				moved += step.ahead
			end
			assert(math.abs(drawn - moved) < 0.05, `{id}: clip {drawn}, row {moved}`)
		end
	end,

	["in both phases something comes from far off"] = function()
		for n, phase in row.phases do
			local closers = 0
			for _, id in phase.attacks do
				local attack = row.attacks[id]
				local far = attack.to >= 30
				closers += if far then 1 else 0
			end
			assert(closers >= 1, `phase {n}: nothing reaches 30 studs`)
		end
	end,
}
