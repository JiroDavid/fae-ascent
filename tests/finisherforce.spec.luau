-- how hard the two blows of a finisher hit: sizes, times and numbers as plain figures
local fs = require("@lune/fs")

local Finisher = require("../src/shared/Rules/Finisher")
local FinisherForce = require("../src/shared/Rules/FinisherForce")
local FinisherMeet = require("../src/shared/Rules/FinisherMeet")
local FinisherMoves = require("../src/shared/Data/FinisherMoves")
local FinisherShot = require("../src/shared/Rules/FinisherShot")
local MobClip = require("../src/shared/Rules/MobClip")
local MobRigIndex = require("../src/shared/Data/MobRigIndex")
local Mobs = require("../src/shared/Data/Mobs")

return {
	["the last blow is about as tall as the enemy, the first is 40 percent of it, low Effects are smaller"] = function()
		for race in FinisherMoves.races do
			assert(FinisherForce.RACES[race], race)
			for _, height in { 4, 5.5, 9 } do
				local last = FinisherForce.across(race, height, true, false)
				assert(last >= height and last <= height * 1.7, `{race}: {last} for {height}`)
				local share = FinisherForce.across(race, height, false, false) / last
				assert(math.abs(share - 0.4) < 1e-6, `{race}: {share}`)
				assert(FinisherForce.across(race, height, true, true) < last * 0.7, race)
			end
		end
		assert(math.abs(FinisherForce.RACES.umbral.hang - 0.25) < 1e-6)
	end,
	["the lens is in and out again within 0.15 s"] = function()
		assert(FinisherForce.punch(0) == 0 and FinisherForce.punch(0.15) == 0 and FinisherForce.punch(1) == 0)
		local most = 0
		for i = 0, 150 do
			most = math.max(most, FinisherForce.punch(i / 1000))
		end
		assert(most > 0.95 and most <= 1, most)
		assert(math.abs(FinisherForce.FOV) <= 10)
	end,
	["the impact frame lasts two to three pictures, never gets brighter and does not flicker"] = function()
		assert(FinisherForce.FRAME >= 2 / 60 and FinisherForce.FRAME <= 3.1 / 60)
		assert(FinisherForce.BRIGHTNESS <= 0)
		assert(FinisherForce.APART >= 1 / 3)
	end,
	["the number is the whole blow, whatever health is left, and the last is never the smaller one"] = function()
		assert(FinisherForce.number(true, 0.6, 850, true) == 510)
		assert(FinisherForce.number(false, 0.4, 850, true) == 68)
		-- what the server takes away stays cut
		assert(Finisher.damage(true, 0.6, 18, 850, true) == 18)
		for race, sizes in FinisherMoves.races do
			for class, entry in sizes do
				local blows = entry.beats.blows
				for _, weak in { true, false } do
					for _, boss in { true, false } do
						local first = FinisherForce.number(false, blows[1].part, 1000, weak, boss)
						local last = FinisherForce.number(true, blows[#blows].part, 1000, weak, boss)
						assert(last >= first, `{race} {class}: {first}, {last}`)
					end
				end
			end
		end
	end,
	["a body lands well after the last blow, and most do"] = function()
		local count, landed = 0, 0
		for race, sizes in FinisherMoves.races do
			local clips = (require :: any)(`../src/shared/Data/FinisherClips/{race}`)
			for class, entry in sizes do
				for kind, raw in clips[class].victims do
					local data, rig = Mobs[kind], MobRigIndex[kind]
					if not data or not rig then
						continue
					end
					local enemy = {
						stand = data.stand,
						radius = data.radius,
						height = data.height,
						throw = 12,
						rig = rig,
						clip = MobClip.decode(raw),
						keys = entry.victim,
					}
					local _, cut = FinisherMeet.when(race, class, entry.beats.contact, entry.beats.cut)
					local t = FinisherForce.lands(cut, entry.beats.length, function(at)
						return FinisherShot.trunk(enemy, at)
					end)
					count += 1
					if t then
						landed += 1
						assert(t - cut >= FinisherForce.BEAT, `{race} {class} {kind}`)
					end
				end
			end
		end
		assert(landed / count > 0.75, `{landed} of {count}`)
	end,
	-- a second Fx.arc further down once replaced the first, and every shape drawn with it broke off without a picture
	["no effect of SkillFx is defined twice"] = function()
		local seen = {}
		for name in string.gmatch(fs.readFile("src/client/SkillFx.luau"), "\nfunction (Fx%.%w+)%(") do
			assert(not seen[name], name)
			seen[name] = true
		end
		assert(seen["Fx.crescent"] and seen["Fx.arc"])
	end,
}
