local BossEnd = require("../src/shared/Rules/BossEnd")
local BossFight = require("../src/shared/Rules/BossFight")
local BossScene = require("../src/shared/Rules/BossScene")
local MobPose = require("../src/shared/Rules/MobPose")
local BossFights = require("../src/shared/Data/BossFights")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")

local tests = {}

tests["every boss lies still before it breaks up, and has a way of its own to do it"] = function()
	for kind, row in BossEnd.ROWS do
		assert(row.begins - row.down >= BossEnd.STILL - 1e-6, kind)
		assert(BossEnd.STYLES[row.style], kind)
	end
	for kind in BossFights do
		assert(BossEnd.ROWS[kind], `{kind} has no end of its own`)
	end
	for name, style in BossEnd.STYLES do
		for _, layer in style.layers do
			assert(layer.n > 0 and layer.life <= 2 and #layer.colours > 0, name)
		end
	end
end

tests["the server keeps the body until all of it is gone"] = function()
	for kind, row in BossFights do
		local plan = BossEnd.ROWS[kind]
		local swap = (row.phases[#row.phases].swap or {}) :: any
		local name = swap.death_full or if MobClipIndex.has(kind, "death_full") then "death_full" else "death"
		local clip = MobClipIndex.get(kind, name)
		assert(clip and plan.down <= clip.length + 0.01, kind)
		assert(BossScene.slow(BossEnd.remains(kind)) >= plan.begins + BossEnd.BREAKS, kind)
	end
end

tests["the pieces go one after the other and all are gone at the end"] = function()
	assert(BossEnd.gone(0, 0) == 0 and BossEnd.gone(1, 1) == 0)
	assert(BossEnd.gone(0, 0.7) == 1)
	for i = 0, 10 do
		assert(math.abs(BossEnd.gone(i / 10, BossEnd.BREAKS) - 1) < 1e-9)
	end
end

tests["a boss bends to a blow for long enough to be seen, more to a heavy one"] = function()
	local function top(react: string): (number, number)
		local most, seen = 0, 0
		for i = 0, 60 do
			local e = math.deg(MobPose.recoil(react, i / 60))
			most = math.max(most, e)
			seen += if e > 1.5 then 1 / 60 else 0
		end
		return most, seen
	end
	local light, stands = top("light")
	local heavy = top("heavy")
	assert(light >= 3 and light <= 5 and heavy > light, `{light} {heavy}`)
	assert(stands > 0.15, tostring(stands))
	assert(MobPose.recoil("light", MobPose.FLINCH + 0.01) == 0)
end

tests["who blinks is seen 0.45 s before the blow"] = function()
	local found = 0
	for kind in BossFights do
		local clip = MobClipIndex.has(kind, "attack_blink") and MobClipIndex.get(kind, "attack_blink")
		local marks: any = clip and clip.marks
		if marks and marks.vanish1 and marks.appear1 and marks.hit1 then
			found += 1
			for _, moved in { true, false } do
				local seen = BossFight.unseen(marks.vanish1, marks.appear1, marks.hit1, moved)
				assert(marks.hit1 - seen >= BossFight.SEEN, kind)
			end
		end
	end
	assert(found > 0)
end

return tests
