local BossEnd = require("../src/shared/Rules/BossEnd")
local BossFight = require("../src/shared/Rules/BossFight")
local BossScene = require("../src/shared/Rules/BossScene")
local Finisher = require("../src/shared/Rules/Finisher")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local Mobs = require("../src/shared/Data/Mobs") :: any
local MobPose = require("../src/shared/Rules/MobPose")
local BossFights = require("../src/shared/Data/BossFights")
local MobClipIndex = require("../src/shared/Data/MobClipIndex")

local tests = {}
local RACES = { "melodin", "forgekin", "zephyrin", "terran", "umbral", "noxling", "felyn", "cindren", "undra" }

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

tests["a boss dies once: a finisher holds its death back and nothing of it runs twice"] = function()
	assert(BossScene.dying(1, nil) == BossScene.slow(1), "without one it dies at once")
	local last, broke = -1, 0
	local was = false
	for i = 0, 700 do
		local t = i / 100
		-- the last blow at 0, let go at 0.5
		local x = BossScene.dying(t, if t < 0.5 then true else t - 0.5)
		assert(x >= last, "never back")
		assert(t >= 0.5 or x == 0)
		last = x
		local breaks = x >= BossEnd.begins("bramble_witch_new")
		broke += if breaks and not was then 1 else 0
		was = breaks
	end
	assert(broke == 1)
	assert(Finisher.leaves(0) == 1 and Finisher.leaves(Finisher.HANDS) == 0)
	assert(Finisher.leaves(0.1) > Finisher.leaves(0.2))
end

tests["after any finisher there is time for the whole fall before the server takes the body"] = function()
	for kind in BossEnd.ROWS do
		for _, race in RACES do
			local entry = FinisherMoves.get(race, Mobs[kind].height, true)
			if entry then
				local b = entry.beats
				local late = b.free - b.blows[#b.blows].at
				assert(late > 0.2 and late <= 0.75, `{race} {late}`)
				assert(BossEnd.remains(kind) >= late + BossEnd.begins(kind) + BossEnd.BREAKS + 0.3, `{kind} {race}`)
				-- it does not stand in the finisher's pose for longer than a breath
				assert(late + Finisher.HANDS < 1.1, race)
			end
		end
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
