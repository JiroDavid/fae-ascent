-- every finisher is seen: both bodies are projected through the whole clip from the place the camera takes
local fs = require("@lune/fs")

local Clip = require("../src/shared/Rules/Clip")
local Finisher = require("../src/shared/Rules/Finisher")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local FinisherShot = require("../src/shared/Rules/FinisherShot")
local MobClip = require("../src/shared/Rules/MobClip")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")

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
-- the races that are drawn for the six block body
local SIX: { [string]: any } = {}
for _, file in fs.readDir("src/shared/Data") do
	local race = string.match(file, "^Clips6(%a+)Finish%.luau$")
	if race then
		SIX[string.lower(race)] = (require :: any)(`../src/shared/Data/Clips6{race}Finish`)
	end
end
local function sixOf(race, class, kind)
	local before = if race == "cindren" then "" else race .. "_"
	local all = SIX[race] or {}
	return all[`{before}finish_{class}_{kind}`]
		or (Mobs[kind].duel and all[`{before}finish_{class}_bandit`])
		or all[`{before}finish_{class}`]
end
local SHAPES = { ["16:9"] = 16 / 9, ["4:3"] = 4 / 3, phone = 844 / 390 }

local function sceneOf(race, class, entry, kind, six)
	local data = Mobs[kind]
	local set = CLIPS[race][class]
	local raw = set.victims[kind] or (six and Mobs[kind].duel and set.victims.bandit)
	return FinisherShot.scene(
		entry.beats,
		six or Clip.decode(set.attackers and set.attackers[kind] or set.attacker),
		function(t)
			local p = FinisherShot.mark(entry, data, Mobs[entry.made], t)
			return { p[1], p[2] + 3, p[3] }
		end,
		{
			stand = data.stand,
			radius = data.radius,
			height = data.height,
			throw = 12,
			rig = MobRigIndex[kind],
			clip = raw and MobClip.decode(raw),
			keys = entry.victim,
		},
		six and race
	)
end

-- every race with every enemy of the size, or only with the one the clips are drawn with
local function each(all, check)
	local count = 0
	for race, sizes in FinisherMoves.races do
		for class, entry in sizes do
			for kind, data in Mobs do
				local fits = Finisher.class(data.height, data.boss) == class
				if kind == entry.made or (all and fits) then
					count += 1
					check(sceneOf(race, class, entry, kind), `{race} {class} {kind}`)
					local six = all and sixOf(race, class, kind)
					if six then
						check(sceneOf(race, class, entry, kind, six), `{race} {class} {kind} six blocks`)
					end
				end
			end
		end
	end
	return count
end

return {
	["all 36 finishers have a shot that shows both, on every screen and from either side"] = function()
		local count = each(false, function(scene, name)
			for shape, aspect in SHAPES do
				for _, side in { 1, -1 } do
					local shot = FinisherShot.list(scene, aspect, side, false)[1]
					assert(shot, `{name} {shape}: no shot`)
					local r = FinisherShot.report(scene, shot, aspect)
					assert(r.clear >= 2, `{name} {shape}: the lens is {r.clear} from a body`)
					assert(r.inside <= 0.8, `{name} {shape}: a chest is at {r.inside}`)
					assert(r.hidden <= 0.5, `{name} {shape}: {r.hidden} hidden`)
				end
			end
		end)
		assert(count == 36, count)
	end,
	["so has every other enemy that can be finished"] = function()
		each(true, function(scene, name)
			assert(FinisherShot.list(scene, 4 / 3, 1, false)[1], name)
		end)
	end,
	["nothing swings past the lens and the enemy is seen through the whole hold"] = function()
		each(true, function(scene, name)
			local shot = FinisherShot.list(scene, 16 / 9, 1, false)[1]
			local r = FinisherShot.report(scene, shot, 16 / 9)
			assert(r.clear >= 3, `{name}: the lens is {r.clear} from a body`)
			assert(r.hidden <= 0.36, `{name}: {r.hidden} hidden`)
			assert(#scene.held >= 5, name)
		end)
	end,
	["both bodies are in the picture from head to foot, and nothing stands before the wound"] = function()
		for race in SIX do
			for class, entry in FinisherMoves.races[race] do
				for _, kind in if class == "small" then { "slime", "bandit", "road_cutter" } else { entry.made } do
					local scene = sceneOf(race, class, entry, kind, sixOf(race, class, kind))
					local shot = FinisherShot.list(scene, 16 / 9, 1, false)[1]
					local r = FinisherShot.report(scene, shot, 16 / 9)
					assert(scene.gate or r.whole <= 1, `{race} {class} {kind}: a body reaches {r.whole}`)
					assert(scene.gate or r.veiled == 0, `{race} {class} {kind}: the wound is hidden`)
				end
			end
		end
	end,
	["the open gate of the golem is filmed from the front, past the attacker"] = function()
		each(false, function(scene, name)
			assert(scene.gate == (string.find(name, "giant") ~= nil), name)
			for _, crowd in if scene.gate then { true, false } else {} do
				for _, side in { 1, -1 } do
					local shot = FinisherShot.list(scene, 16 / 9, side, crowd)[1]
					local x, z = shot.from[1] - shot.look[1], shot.look[3] - shot.from[3]
					local round = math.deg(math.atan2(math.abs(x), z))
					assert(round >= 20 and round <= 45, `{name}: {round} degrees round`)
				end
			end
		end)
	end,
	["between other enemies the view comes from behind him where it can"] = function()
		local behind = 0
		local count = each(false, function(scene, name)
			local shot = FinisherShot.list(scene, 16 / 9, 1, true)[1]
			assert(shot, name)
			behind += if shot.from[3] < shot.look[3] then 1 else 0
		end)
		assert(behind >= count - 3, behind)
	end,
	["there are other places when a wall is in front of the first"] = function()
		each(false, function(scene, name)
			local shots = FinisherShot.list(scene, 16 / 9, 1, false)
			assert(#shots >= 6, `{name}: {#shots}`)
			for _, shot in shots do
				assert(FinisherShot.good(FinisherShot.report(scene, shot, 16 / 9)) and shot.from[2] >= 0.8, name)
			end
		end)
	end,
	["who jumps stays in the picture"] = function()
		for race in SIX do
			for class, entry in FinisherMoves.races[race] do
				local scene = sceneOf(race, class, entry, entry.made, sixOf(race, class, entry.made))
				local shot = FinisherShot.list(scene, 16 / 9, 1, false)[1]
				local r = FinisherShot.report(scene, shot, 16 / 9)
				assert(r.air <= 0.85, `{race} {class}: {r.air}`)
			end
		end
	end,
	["the way of the camera does not lead through the enemy"] = function()
		local scene = sceneOf("cindren", "big", FinisherMoves.races.cindren.big, "oni")
		assert(FinisherShot.crosses(scene, { 0, 4, 12 }, { 0, 4, -14 }))
		assert(not FinisherShot.crosses(scene, { 12, 4, 0 }, { 12, 4, -10 }))
	end,
	["a point ahead of the lens is in the middle and one to the right is right"] = function()
		local shot = { from = { 0, 5, -10 }, look = { 0, 5, 0 } }
		local x, y = FinisherShot.point(shot, 1, { 0, 5, 0 })
		assert(math.abs(x) < 1e-6 and math.abs(y) < 1e-6)
		-- looking along +z the right hand is at -x
		x, y = FinisherShot.point(shot, 1, { -3, 7, 0 })
		assert(x > 0 and y > 0)
		assert(math.abs((FinisherShot.point(shot, 1, { 0, 5, -20 }))) > 1, "behind the lens")
	end,
}
