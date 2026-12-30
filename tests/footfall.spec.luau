local roblox = require("@lune/roblox")

local Footfall = require("../src/shared/Rules/Footfall")
local Gait = require("../src/shared/Rules/Gait")
local Gaits = require("../src/shared/Data/Gaits")
local SoundMap = require("../src/shared/Data/SoundMap")

local CF, V3 = roblox.CFrame, roblox.Vector3

local WALKS = {
	Clips6 = { "walk", "run" },
	Clips6Felyn = { "felyn_walk" },
	Clips6Forgekin = { "forgekin_walk" },
	Clips6Melodin = { "melodin_walk" },
	Clips6Noxling = { "noxling_walk" },
	Clips6Terran = { "terran_walk" },
	Clips6Umbral = { "umbral_walk" },
	Clips6Undra = { "undra_walk" },
	Clips6Zephyrin = { "zephyrin_walk" },
}

local function key(track, f)
	local function at(i)
		return CF.new(
			track[i + 1] / 1000,
			track[i + 2] / 1000,
			track[i + 3] / 1000,
			track[i + 4] / 1e4,
			track[i + 5] / 1e4,
			track[i + 6] / 1e4,
			track[i + 7] / 1e4
		)
	end
	local i = 1
	while track[i + 8] and track[i + 8] <= f do
		i += 8
	end
	if not track[i + 8] or track[i] > f then
		return at(i)
	end
	return at(i):Lerp(at(i + 8), (f - track[i]) / (track[i + 8] - track[i]))
end

-- the sole of a leg of the block body over the ground
local function sole(clip, limb, f)
	local cf = key(clip.tracks.Torso, f) * key(clip.tracks[limb], f)
	local foot = cf * V3.new(0, -0.8, 0)
	return 3 + Footfall.sole(foot.Y, 0.5, 0.2, 0.5, cf.XVector.Y, cf.YVector.Y, cf.ZVector.Y)
end

return {
	["the block body is heard once with each foot in every walk and in the sprint, when the sole is there"] = function()
		for file, names in WALKS do
			local clips = require("../src/shared/Data/" .. file)
			for _, name in names do
				local clip = clips[name]
				for _, rate in { 30, 60, 144 } do
					for _, limb in { "RL", "LL" } do
						local foot, heard, cycles = Footfall.foot(), 0, 12
						for frame = 0, math.floor(cycles * clip.length * rate) do
							local f = frame / rate % clip.length * 60
							local high = sole(clip, limb, f)
							if Footfall.feel(foot, high, 1 / rate) == "down" then
								heard += 1
								assert(high < 0.15, `{name} {limb} at {rate}: {high} above the ground`)
							end
						end
						assert(math.abs(heard - cycles) <= 1, `{name} {limb} at {rate}: {heard} in {cycles}`)
					end
				end
			end
		end
	end,
	["the old steps are heard once in every stride too"] = function()
		for name, style in Gaits.styles or Gaits do
			if type(style) ~= "table" or type(style.walk) ~= "table" then
				continue
			end
			for _, way in { "walk", "run" } do
				local stride = style[way]
				local feet, heard, cycles = { Footfall.foot(), Footfall.foot() }, { 0, 0 }, 12
				for _, foot in feet do
					-- these are ankles, which are never at 0
					foot.low = math.huge
				end
				for frame = 0, math.floor(cycles / stride.rate * 60) do
					local pose = Gait.step(stride, frame / 60 * stride.rate, 0, -1, 1)
					for i, foot in { pose.rightFoot, pose.leftFoot } do
						if Footfall.feel(feet[i], foot[3] - pose.body[2], 1 / 60) == "down" then
							heard[i] += 1
						end
					end
				end
				for _, times in heard do
					assert(stride.hover or math.abs(times - cycles) <= 1, `{name} {way}: {times} in {cycles}`)
				end
			end
		end
	end,
	["a foot that stops on a stair asks, and is heard once"] = function()
		local foot = Footfall.foot()
		local said = {}
		for _, height in { 0, 0, 0.5, 1.2, 1.4, 1.2, 1, 1, 0.8, 0.5, 0.2, 0 } do
			local what = Footfall.feel(foot, height, 1 / 60)
			if what then
				table.insert(said, what)
			end
			if what == "stair" then
				Footfall.set(foot)
			end
		end
		assert(#said == 1 and said[1] == "stair", table.concat(said, " "))
	end,
	["the lowest corner of a tilted box"] = function()
		assert(Footfall.sole(0, 1, 0.5, 1, 0, 1, 0) == -0.5)
		assert(math.abs(Footfall.sole(0, 1, 0.5, 1, 0, 0.6, 0.8) + 1.1) < 1e-6)
	end,
	["clean floors stay clean, soft ones do not, and careful feet leave no trace"] = function()
		for ground in Footfall.LOOKS do
			assert(not Footfall.kick(ground, 36, true) and not Footfall.kick(ground, 2, false), ground)
			assert(Footfall.kick(ground, 36, false), ground)
		end
		assert(not Footfall.kick("stone", 18, false) and not Footfall.kick("wood", 18, false))
		for _, ground in { "dirt", "sand", "snow", "grass", "leaves", "water" } do
			local walk, run = Footfall.kick(ground, 18, false), Footfall.kick(ground, 36, false)
			assert(walk and run and run.size > walk.size and run.bits >= walk.bits, ground)
		end
		assert(Footfall.kick("sand", 36, false).thick > 2 * Footfall.kick("stone", 36, false).thick)
		for _, ground in SoundMap.GROUND do
			assert(Footfall.LOOKS[ground], ground)
		end
	end,
	["faster is louder, a crouch is softer, standing is silent"] = function()
		local last = 0
		for speed = 3, 40 do
			local volume = Footfall.volume(speed, false)
			assert(volume >= last and volume <= 1 and Footfall.volume(speed, true) < volume * 0.5)
			last = volume
		end
		assert(Footfall.volume(2, false) == 0 and last == 1)
	end,
	["a deeper fall lands harder, only a hard one shakes"] = function()
		for ground in Footfall.LOOKS do
			local last
			for down = 0, 180, 5 do
				local one = Footfall.land(ground, down, true)
				assert(one.hard == (down > Footfall.HARD) and (one.trauma > 0) == one.hard, ground)
				assert(one.trauma < 0.5 and one.volume < 1.21 and one.thick < 1 and one.bits <= 40, ground)
				assert(not last or (one.size >= last.size and one.volume >= last.volume), ground)
				last = one
			end
			assert(not Footfall.land(ground, 100, false).hard)
			assert(last.puffs > 0 and last.thick > 0.2, ground)
		end
		assert(Footfall.land("stone", 30, true).puffs == 0 and Footfall.land("sand", 30, true).puffs > 0)
	end,
}
