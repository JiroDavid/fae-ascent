local fs = require("@lune/fs")

local Combat = require("../src/shared/Rules/Combat")
local Gait = require("../src/shared/Rules/Gait")
local Gaits = require("../src/shared/Data/Gaits")
local MoveWire = require("../src/shared/Rules/MoveWire")
local Moves = require("../src/shared/Data/Moves")
local Races = require("../src/shared/Data/Races")
local SoundBanks = require("../src/shared/Data/SoundBanks")
local SoundIds = require("../src/shared/Data/SoundIds")
local SoundLibrary = require("../src/shared/Data/SoundLibrary")
local SoundMap = require("../src/shared/Data/SoundMap")
local SoundRules = require("../src/shared/Rules/SoundRules")
local Steps = require("../src/shared/Rules/Steps")

local GROUNDS = { "stone", "wood", "grass", "dirt", "metal", "water" }

local function fill(name)
	local out = {}
	if string.find(name, "{race}") then
		for race in Races do
			table.insert(out, (string.gsub(name, "{race}", race)))
		end
	elseif string.find(name, "{kind}") then
		for _, kind in SoundMap.VOICED do
			table.insert(out, (string.gsub(name, "{kind}", kind)))
		end
	elseif string.find(name, "{ground}") then
		for _, ground in GROUNDS do
			table.insert(out, (string.gsub(name, "{ground}", ground)))
		end
	elseif name == "{contact}" then
		return { "contact_blade", "contact_blunt" }
	else
		return { name }
	end
	return out
end

local function seeded(seed)
	return function()
		seed = (seed * 16807) % 2147483647
		return seed / 2147483647
	end
end

return {
	["the library sounds stand for cues that exist, and their numbers make sense"] = function()
		for race, cues in SoundLibrary do
			assert(race == "common" or Races[race], race)
			for name, layers in cues do
				assert(SoundMap.CUES[name] and #layers > 0, name)
				for _, layer in layers do
					assert(#layer.takes > 0 and layer.volume > 0 and layer.volume <= 1.2, name)
					for _, take in layer.takes do
						assert(take.id > 1e9 and take.from >= 0 and take.to > take.from, name)
						assert(take.gain > 0 and take.gain <= 3, name)
						assert(not take.peak or take.peak < take.to - take.from, name)
					end
				end
			end
		end
	end,
	["every layer of every cue exists for every race, enemy and ground, and nothing is made for nobody"] = function()
		local used = {}
		for id, cue in SoundMap.CUES do
			assert(#cue.words > 8 and SoundMap.BUSES[cue.bus] and cue.near < cue.far, id)
			assert(not cue.stand or SoundIds.stand[cue.stand.sound], `{id} stands on nothing`)
			for _, layer in cue.layers do
				for _, name in fill(layer.sound) do
					assert(SoundBanks[name], `{id} needs {name}`)
					used[name] = true
				end
			end
		end
		for name, sound in SoundBanks do
			assert(used[name], `{name} is never played`)
			assert(SoundIds.banks[sound.bank], `{name} is in no known file`)
		end
		for race in Races do
			assert(SoundMap.RACES[race], race)
		end
	end,
	["what is heard all the time has three takes or more"] = function()
		for id, cue in SoundMap.CUES do
			if cue.bus ~= "UI" then
				for _, layer in cue.layers do
					for _, name in fill(layer.sound) do
						assert(#SoundBanks[name].takes >= 3, `{id}: {name}`)
					end
				end
			end
		end
	end,
	["the takes of a file do not touch each other"] = function()
		local files = {}
		for name, sound in SoundBanks do
			files[sound.bank] = files[sound.bank] or {}
			for i, take in sound.takes do
				table.insert(files[sound.bank], take)
				assert(not sound.peak or sound.peak[i] < take[2] - take[1], name)
			end
		end
		for bank, takes in files do
			table.sort(takes, function(a, b)
				return a[1] < b[1]
			end)
			for i = 2, #takes do
				assert(takes[i][1] - takes[i - 1][2] > 0.15, bank)
			end
			assert(takes[#takes][2] < 7 * 60, bank)
		end
	end,
	["no take twice in a row, and none is left out"] = function()
		for _, count in { 2, 3, 5 } do
			local bags, last, times = {}, nil, {}
			local random = seeded(count)
			for _ = 1, count * 200 do
				local take = SoundRules.take(bags, "x", count, random)
				assert(take ~= last and take >= 1 and take <= count)
				last, times[take] = take, (times[take] or 0) + 1
			end
			for take = 1, count do
				assert(math.abs(times[take] - 200) <= 1, `{take} of {count}: {times[take]}`)
			end
		end
		local bags = {}
		assert(SoundRules.take(bags, "x", 1, seeded(1)) == 1 and SoundRules.take(bags, "x", 1, seeded(1)) == 1)
	end,
	["a hit, a miss, a block and being hurt share no sound"] = function()
		local function names(id)
			local out = {}
			for _, layer in SoundRules.layers(SoundMap.CUES[id], { race = "terran" }) do
				out[layer.sound] = true
			end
			return out
		end
		local groups =
			{ names("hit_light"), names("swing_medium"), names("block"), names("deflect"), names("hurt_light") }
		for i, a in groups do
			assert(next(a))
			for j = i + 1, #groups do
				for name in groups[j] do
					assert(not a[name], name)
				end
			end
		end
		local heavy = names("hit_heavy")
		assert(heavy.contact_blade and heavy.body and heavy.low and heavy.terran_hit)
		assert(SoundRules.layers(SoundMap.CUES.hit_light, { race = "forgekin" })[1].sound == "contact_blunt")
	end,
	["somebody without a race still makes the plain sound"] = function()
		local layers = SoundRules.layers(SoundMap.CUES.swing_light, {})
		assert(#layers == 1 and layers[1].sound == "swing_light")
		assert(#SoundRules.layers(SoundMap.CUES.voice_attack, { kind = "dragon" }) == 0)
	end,
	["a whoosh is loudest just before the blow"] = function()
		for contact = 0.03, 0.4, 0.01 do
			for _, peak in { 0.05, 0.09, 0.13 } do
				local wait, skip = SoundRules.align(peak, contact)
				assert(wait >= 0 and skip >= 0 and (wait == 0 or skip == 0) and skip < peak)
				local loud = wait + peak - skip
				if contact - SoundMap.LEAD - peak <= 0.25 and skip < peak * 0.7 - 1e-9 then
					assert(math.abs(contact - SoundMap.LEAD - loud) < 1e-6, `{contact} {peak}`)
				end
			end
		end
	end,
	["the swings of the kits peak before their blows"] = function()
		local early, all, worst = 0, 0, 0
		for id, move in Moves do
			local hits = Combat.strikes(id)
			for _, event in move.timeline or {} do
				if event.sound ~= "whoosh" or type(event.at) ~= "string" then
					continue
				end
				local hit = tonumber(string.match(event.at, "^hit(%d+)$"))
				if hit and hits[hit] and (event.offset or 0) < 0 then
					local contact = -event.offset
					local beat = SoundRules.beat("whoosh", event.pitch or 1, 0.6, hit, move.react, nil)
					for _, peak in SoundBanks[beat.cue].peak do
						local wait, skip = SoundRules.align(peak / beat.pitch, contact)
						local after = wait + peak / beat.pitch - skip - contact
						all += 1
						early += if after < 0 then 1 else 0
						worst = math.max(worst, after)
					end
				end
			end
		end
		assert(all > 20 and early / all > 0.9 and worst < 0.02, `{early} of {all}, worst {worst}`)
	end,
	["it gets quieter with every step away, the same way the emitter does it"] = function()
		local last = 1
		for d = 0, 120 do
			local gain = SoundRules.gain(d, 16, 100)
			assert(gain <= last and gain >= 0)
			last = gain
		end
		assert(last == 0)
		for d, volume in SoundRules.curve(16, 100) do
			assert(math.abs(SoundRules.gain(d, 16, 100) - volume) < 1e-6, `{d}`)
		end
	end,
	["a crowd stays under the limit and warnings always get through"] = function()
		local voices, random = {}, seeded(7)
		local cues =
			{ "hit_heavy", "hit_light", "swing_medium", "voice_attack", "cast", "step", "roll", "block", "slam" }
		local warned, heard = 0, 0
		for frame = 1, 60 * 20 do
			local now = frame / 60
			for _ = 1, 3 do
				local id = cues[math.floor(random() * #cues) + 1]
				local cue = SoundMap.CUES[id]
				local ok = SoundRules.admit(voices, id, cue, #cue.layers, random(), now)
				if ok then
					table.insert(voices, {
						cue = id,
						rank = cue.rank,
						gain = random(),
						layers = #cue.layers,
						start = now,
						til = now + 0.6,
					})
				end
			end
			if frame % 40 == 0 then
				warned += 1
				local cue = SoundMap.CUES.warn_heavy
				if SoundRules.admit(voices, "warn_heavy", cue, 1, 0.5, now) then
					heard += 1
					table.insert(
						voices,
						{ cue = "warn_heavy", rank = cue.rank, gain = 0.5, layers = 1, start = now, til = now + 0.62 }
					)
				end
			end
			local layers, each = 0, {}
			for _, voice in voices do
				if voice.til > now then
					layers += voice.layers
					each[voice.cue] = (each[voice.cue] or 0) + 1
					assert(each[voice.cue] <= SoundMap.CUES[voice.cue].most, voice.cue)
				end
			end
			assert(layers <= SoundMap.VOICES, `{layers} at once`)
		end
		assert(heard == warned, `{heard} of {warned} warnings`)
	end,
	["one far away does not silence one that is near"] = function()
		local cue = SoundMap.CUES.hit_heavy
		local voices = {}
		for i = 1, cue.most do
			voices[i] = { cue = "hit_heavy", rank = cue.rank, gain = 1, layers = 4, start = i / 10, til = 2 }
		end
		assert(not SoundRules.admit(voices, "hit_heavy", cue, 4, 0.2, 1))
		local ok, stopped = SoundRules.admit(voices, "hit_heavy", cue, 4, 1, 1)
		assert(ok and #stopped == 1 and stopped[1].start == 0.1 and #voices == cue.most - 1)
		table.insert(voices, { cue = "hit_heavy", rank = cue.rank, gain = 1, layers = 4, start = 1, til = 2 })
		assert(not SoundRules.admit(voices, "hit_heavy", cue, 4, 1, 1.01))
	end,
	["every sound the kits ask for has an answer, and a blow is left to whoever it touches"] = function()
		for id, move in Moves do
			for _, event in move.timeline or {} do
				if type(event.sound) == "string" then
					local beat = SoundRules.beat(event.sound, event.pitch or 1, event.volume or 0.6, 0, move.react, nil)
					assert(beat and SoundMap.CUES[beat.cue] and beat.volume > 0 and beat.volume < 2, id)
				end
			end
		end
		assert(SoundRules.beat("impact", 1, 0.6, 1, "heavy", nil) == nil)
		assert(SoundRules.beat("impact", 1, 0.6, 1, "slam", nil).cue == "slam")
		assert(SoundRules.beat("impact", 1, 0.6, 1, "slam", true).cue == "burst")
		assert(SoundRules.beat("chime", 1.125, 0.35, 1, nil, nil).pitch == 1.125)
	end,
	["every move on the wire is heard, except those that go on"] = function()
		for id, kind in MoveWire.MOVES do
			-- an act is only seen
			local quiet = id == "wall" or id == "glide" or id == "stop" or kind.act ~= nil
			assert(quiet or SoundMap.CUES[SoundMap.MOVES[id] or ""], id)
		end
	end,
	["every ground of the game has steps"] = function()
		for material, ground in SoundMap.GROUND do
			assert(SoundBanks["step_" .. ground], material)
		end
		assert(SoundRules.ground("Grass") == "grass" and SoundRules.ground("Cobblestone") == "stone")
	end,
	["a foot is heard once in every stride, at every speed"] = function()
		local function count(style, stride, rate, size)
			local feet = { Steps.new(), Steps.new() }
			local heard = { 0, 0 }
			local cycles = 12
			for frame = 0, math.floor(cycles / rate * 60) do
				local key = Gait.step(stride, frame / 60 * rate, 0, -1, size)
				for i, foot in { key.rightFoot, key.leftFoot } do
					if Steps.feel(feet[i], foot[3] - key.body[2], 1 / 60) then
						heard[i] += 1
					end
				end
			end
			return heard, cycles
		end
		for name, style in Gaits.styles or Gaits do
			if type(style) ~= "table" or type(style.walk) ~= "table" then
				continue
			end
			for _, way in { "walk", "run" } do
				local stride = style[way]
				local heard, cycles = count(style, stride, stride.rate, 1)
				for _, times in heard do
					if stride.hover then
						-- who floats is never near enough to the ground, see REACH in Footsteps.client
						assert(stride.hover > 0.4, name)
					else
						assert(math.abs(times - cycles) <= 1, `{name} {way}: {times} steps in {cycles} strides`)
					end
				end
			end
		end
	end,
	["a file that is not uploaded has the id 0"] = function()
		local text = fs.readFile("src/shared/Data/SoundIds.luau")
		for bank in SoundIds.banks do
			assert(string.find(text, `{bank} = %d+`), bank)
		end
	end,
}
