-- for finish6.py --film: the game's own placing of a boss under a kit finisher, frame by frame, as JSON
--   lune run art/combat/r6/finish_kits/dump <kit> <break|kill> <person|big|giant> <boss>
local process = require("@lune/process")
local serde = require("@lune/serde")

local Data = "../../../../src/shared/Data"
local FinisherShot = require("../../../../src/shared/Rules/FinisherShot")
local Mobs = require("../../../../src/shared/Data/Mobs")
local MobClipIndex = require("../../../../src/shared/Data/MobClipIndex")
local MobRigIndex = require("../../../../src/shared/Data/MobRigIndex")

local kit, version, size, boss = table.unpack(process.args)
local entry = (require :: any)(`{Data}/FinisherKits/{kit}`)[version][size]
local data, rig = Mobs[boss], MobRigIndex[boss]
local clip = MobClipIndex.get(boss, "pinned") or MobClipIndex.get(boss, "kneel")
assert(clip, `{boss} has no kneel`)

-- its parts from its foot, as it kneels
local function kneeling(): { [string]: { cf: { number }, size: { number } } }
	local placed = FinisherShot.enemy(
		{ stand = data.stand, radius = data.radius, height = data.height, throw = 99, rig = rig, clip = clip, keys = {} },
		math.min(0.5, clip.length)
	)
	local out = {}
	local scale = rig.scale or 1
	for _, part in rig.parts do
		local cf = placed[part.name]
		if cf then
			out[part.name] =
				{ cf = cf, size = { part.size[1] * scale, part.size[2] * scale, part.size[3] * scale } }
		end
	end
	return out
end

local parts = kneeling()
local name, point, plan = FinisherShot.wound(entry, parts, data.height)
assert(name and point and plan, `{boss}: no wound`)
local beats = entry.beats
local frames = {}
local wide = FinisherShot.wide(data.height)
for f = 0, math.floor(beats.length * 60 + 0.5) do
	local t = f / 60
	local foot = FinisherShot.struck(entry, plan, beats, point, t)
	local boxes = {}
	for _, part in parts do
		local cf = FinisherShot.mul(foot, part.cf)
		table.insert(boxes, {
			cf[1], cf[2], cf[3], cf[4], cf[5], cf[6], cf[7], part.size[1], part.size[2], part.size[3],
		})
	end
	local shot = FinisherShot.lens(entry, plan, t, 1, wide)
	table.insert(frames, { boxes = boxes, eye = shot.from, look = shot.look })
end
print(serde.encode("json", {
	mark = { plan.mark[1], plan.mark[3] },
	report = `wound on {name}, {string.format("%.1f", point[2])} high as it kneels, leaned {plan.lean}, raised {string.format(
		"%.1f",
		plan.rise
	)}, wanted {string.format("%.1f", entry.wound[2] + 3)}`,
	frames = frames,
}))
