--!strict
-- decides what of the sound map is played: which take, how loud, how early, and who has to be quiet when a crowd fights.
-- No engine types, so the tests can load it; client/Sfx turns it into players and wires
local SoundBanks = require("../Data/SoundBanks")
local SoundMap = require("../Data/SoundMap")

local SoundRules = {}

---------------------------------------------------------------- takes

export type Bag = { left: { number }, last: number? }
export type Bags = { [string]: Bag }

-- every take once in a random order, then again, and never the same one twice in a row
function SoundRules.take(bags: Bags, name: string, count: number, random: () -> number): number
	local bag: Bag = bags[name] or { left = {}, last = nil }
	bags[name] = bag
	if #bag.left == 0 then
		for i = 1, count do
			bag.left[i] = i
		end
	end
	local choices: { number } = {}
	for i, take in bag.left do
		if take ~= bag.last or count == 1 then
			table.insert(choices, i)
		end
	end
	local at = choices[math.clamp(math.floor(random() * #choices) + 1, 1, #choices)]
	local take = table.remove(bag.left, at) :: number
	bag.last = take
	return take
end

---------------------------------------------------------------- layers

export type Who = { race: string?, kind: string?, ground: string?, blunt: boolean? }

-- the layers of a cue with the names filled in, without those that do not exist
function SoundRules.layers(cue: SoundMap.Cue, who: Who): { SoundMap.Layer }
	local names: { [string]: string } = {
		race = who.race or "none",
		kind = SoundMap.SAME_VOICE[who.kind or ""] or who.kind or "none",
		ground = SoundMap.NEAREST[who.ground or ""] or who.ground or "stone",
		contact = if who.blunt or SoundMap.BLUNT[who.race or ""] then "contact_blunt" else "contact_blade",
	}
	local out = {}
	for _, one in cue.layers do
		local name = string.gsub(one.sound, "{(%w+)}", names)
		if SoundBanks[name] then
			table.insert(out, { sound = name, volume = one.volume })
		end
	end
	return out
end

function SoundRules.ground(material: string): string
	return SoundMap.GROUND[material] or "stone"
end

---------------------------------------------------------------- distance

-- half way out it is already down to a third, like a sound outdoors
function SoundRules.curve(near: number, far: number): { [number]: number }
	return { [0] = 1, [near] = 1, [near + (far - near) * 0.25] = 0.6, [near + (far - near) * 0.5] = 0.3, [far] = 0 }
end

function SoundRules.gain(distance: number, near: number, far: number): number
	if distance <= near then
		return 1
	end
	local x = (distance - near) / (far - near)
	if x < 0.25 then
		return 1 - x / 0.25 * 0.4
	elseif x < 0.5 then
		return 0.6 - (x - 0.25) / 0.25 * 0.3
	end
	return math.max(0, 0.3 * (1 - (x - 0.5) / 0.5))
end

---------------------------------------------------------------- time

-- a whoosh is meant to be loudest just before the blow. peak is where its loudest moment lies, contact how many seconds
-- are left; both in real seconds. Returns how long to wait and how much of its start to leave out
function SoundRules.align(peak: number, contact: number): (number, number)
	local early = contact - SoundMap.LEAD - peak
	if early > 0.25 then
		-- it belongs to the wind up and not to the blow
		return 0, 0
	elseif early >= 0 then
		return early, 0
	end
	-- without its rise it would click, so some of it stays
	return 0, math.min(-early, peak * 0.7)
end

---------------------------------------------------------------- crowds

export type Voice = { cue: string, rank: number, gain: number, layers: number, start: number, til: number }

-- whether one more may sound, and which of the ones that do have to stop for it. voices loses those that are over
function SoundRules.admit(
	voices: { Voice },
	name: string,
	cue: SoundMap.Cue,
	layers: number,
	gain: number,
	now: number
): (boolean, { Voice })
	local same: { Voice } = {}
	local used = 0
	for i = #voices, 1, -1 do
		local voice = voices[i]
		if voice.til <= now then
			table.remove(voices, i)
		else
			used += voice.layers
			if voice.cue == name then
				if now - voice.start < cue.gap then
					return false, {}
				end
				table.insert(same, voice)
			end
		end
	end
	local out: { Voice } = {}
	local function weaker(a: Voice, b: Voice): boolean
		if a.rank ~= b.rank then
			return a.rank < b.rank
		elseif math.abs(a.gain - b.gain) > 0.05 then
			return a.gain < b.gain
		end
		return a.start < b.start
	end
	if #same >= cue.most then
		table.sort(same, weaker)
		if gain < same[1].gain * 0.8 then
			return false, {}
		end
		table.insert(out, same[1])
		used -= same[1].layers
	end
	if used + layers > SoundMap.VOICES then
		local others = {}
		for _, voice in voices do
			-- nothing far away silences something near of the same rank
			local less = voice.rank < cue.rank or (voice.rank == cue.rank and voice.gain <= gain)
			if voice ~= out[1] and less then
				table.insert(others, voice)
			end
		end
		table.sort(others, weaker)
		for _, voice in others do
			if used + layers <= SoundMap.VOICES then
				break
			end
			table.insert(out, voice)
			used -= voice.layers
		end
		if used + layers > SoundMap.VOICES then
			return false, {}
		end
	end
	for _, voice in out do
		local at = table.find(voices, voice)
		if at then
			table.remove(voices, at)
		end
	end
	return true, out
end

---------------------------------------------------------------- the timelines of the kits

export type Beat = { cue: string, volume: number, pitch: number }

-- the kits say whoosh, impact and chime with a pitch, from when there were three sounds. hit is which blow the event
-- belongs to, 0 for none; the sound of a blow is played by whoever it touches, not by the timeline
function SoundRules.beat(
	sound: string,
	pitch: number,
	volume: number,
	hit: number,
	react: string?,
	ultimate: boolean?
): Beat?
	if sound == "whoosh" then
		if pitch < 0.76 then
			return { cue = "swing_heavy", volume = volume / 0.6, pitch = math.clamp(pitch / 0.65, 0.88, 1.12) }
		elseif pitch < 1.12 then
			return { cue = "swing_medium", volume = volume / 0.6, pitch = math.clamp(pitch / 0.95, 0.88, 1.12) }
		end
		return { cue = "swing_light", volume = volume / 0.5, pitch = math.clamp(pitch / 1.4, 0.88, 1.15) }
	elseif sound == "impact" then
		if hit > 0 then
			if ultimate then
				return { cue = "burst", volume = 1, pitch = 1 }
			end
			-- it goes into the ground, whether somebody stood there or not
			return if react == "slam" then { cue = "slam", volume = 0.9, pitch = 1 } else nil
		end
		return { cue = "slam", volume = math.min(volume, 0.6), pitch = math.clamp(pitch, 0.7, 1.5) }
	elseif sound == "chime" then
		return { cue = "cast", volume = volume / 0.5, pitch = pitch }
	end
	return nil
end

return SoundRules
