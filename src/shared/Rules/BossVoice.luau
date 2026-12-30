--!strict
-- when a creature of Data/BossSounds makes which sound, and which of them have to give way. No engine types, so the
-- tests can load it; client/BossVoice plays what comes out of here
local BossSounds = require("../Data/BossSounds")
local MobClip = require("./MobClip")

local BossVoice = {}

export type Event = {
	cue: string,
	-- of a warn
	attack: string?,
	-- seconds after the start of a warn at which the sound of the answer comes: with the glint or the flash of the clip
	answerAt: number?,
	-- which stroke of the bell or of the hammer, from 1
	index: number?,
}

-- a creature may give one attack a sound of its own for a cue: ground_coil beside ground
function BossVoice.layers(spec: BossSounds.Creature, cue: string, attack: string?): { BossSounds.Layer }?
	return (if attack then spec.cues[`{cue}_{attack}`] else nil) or spec.cues[cue]
end
export type Voice = { cue: string, rank: number, layers: number, start: number, til: number }

-- layers of one creature that may sound at once
BossVoice.MOST = 8
-- a blow of the player turned away this far from a creature was one of that creature's
BossVoice.REACH = 22

local RANK = {
	warn = 10,
	death = 9,
	phase = 8,
	posture = 7,
	parried = 7,
	mark = 6,
	ground = 5,
	strike = 4,
	guard = 4,
	fizzle = 6,
	travel = 4,
	tail = 3,
	notice = 3,
	step = 2,
	idle = 1,
}
-- seconds before the same cue may sound again, and how many of it at once
local GAP = { warn = 0.3, notice = 6, posture = 2, death = 30, parried = 0.2, step = 0.1, idle = 2, phase = 3 }
local MANY = { step = 2, strike = 2, mark = 3, ground = 2 }

local START = {
	wake = "notice",
	alert = "notice",
	salute = "notice",
	roar = "notice",
	roar2 = "phase",
	roar3 = "phase",
	kneel = "posture",
	stagger = "posture",
	death = "death",
	death_full = "death",
	parry = "guard",
	parry2 = "guard",
}
local BREATHES = { idle = true, idle2 = true, ready = true, guard = true }
local WALKS = {
	walk = true,
	walk2 = true,
	walk_back = true,
	walk_left = true,
	walk_right = true,
	run = true,
	turn = true,
	turn_left = true,
	turn_right = true,
}
-- marks of a clip that have a sound of their own on a creature that names one (mark_stroke, mark_tear)
local OWN = { "stroke", "drum", "thud", "shed", "tear", "burst", "crown", "lay", "fall" }

-- the lab has it on, the game only with the switch
function BossVoice.on(lab: boolean, switch: boolean?): boolean
	return lab or switch == true
end

function BossVoice.breathes(clip: string): boolean
	return BREATHES[clip] == true
end

-- the warning of an attack. A held, late, doubled or second phase cut sounds like the cut it is
function BossVoice.warn(spec: BossSounds.Creature, attack: string): (BossSounds.Warn?, string)
	local name = attack
	while not spec.warns[name] do
		local less = string.gsub(name, "_delayed$", "")
		less = string.gsub(less, "_late$", "")
		less = string.gsub(less, "_double$", "")
		less = string.gsub(less, "%d+$", "")
		if less == name then
			return nil, name
		end
		name = less
	end
	return spec.warns[name], name
end

local function crossed(at: number?, from: number, to: number): boolean
	return at ~= nil and at > from and at <= to
end

-- what starts between two moments of a clip. fresh: it began in this frame, from is then ignored
function BossVoice.events(
	spec: BossSounds.Creature,
	clip: string,
	marks: { [string]: number },
	length: number,
	from: number,
	to: number,
	fresh: boolean
): { Event }
	local out: { Event } = {}
	local attack = string.match(clip, "^attack_(.+)$")
	if fresh then
		-- whoever arrives in the middle of it hears nothing of what is over
		if to > 0.35 then
			return out
		end
		from = -1
		if attack then
			local _, name = BossVoice.warn(spec, attack)
			table.insert(out, { cue = "warn", attack = name, answerAt = marks.glint or marks.glint1 or marks.flash1 })
		elseif START[clip] then
			table.insert(out, { cue = START[clip] })
		end
		to = math.max(to, 1e-3)
	end
	if to <= from or to - from > 1.5 then
		return out
	end
	if attack then
		local _, name = BossVoice.warn(spec, attack)
		local last = 0
		for i = 1, 6 do
			last = math.max(last, marks[`hit{i}`] or 0)
		end
		if crossed(marks.release, from, to) then
			table.insert(out, { cue = "strike", attack = name })
			if BossVoice.layers(spec, "travel", name) then
				table.insert(out, { cue = "travel", attack = name })
			end
		end
		if last > 0 and crossed(last, from, to) and BossVoice.layers(spec, "tail", name) then
			table.insert(out, { cue = "tail", attack = name })
		end
		if crossed(marks.release2, from, to) then
			table.insert(out, { cue = "strike", attack = name })
		end
		for i = 1, 6 do
			if crossed(marks[`hit{i}`], from, to) then
				if i > 1 and not marks[`release{i}`] then
					table.insert(out, { cue = "strike", attack = name })
				end
				if spec.ground[name] then
					table.insert(out, { cue = "ground", attack = name })
				end
			end
		end
	end
	local since = if fresh then -1e-3 else from
	for _, mark in MobClip.beats(marks, clip, length, since, math.min(to, since + 0.5)) do
		local what, index = string.match(mark, "^(%a+)(%d+)$")
		if what == "step" then
			table.insert(out, { cue = "step" })
		elseif what and table.find(OWN, what) and spec.cues[`mark_{what}`] then
			table.insert(out, { cue = `mark_{what}`, index = tonumber(index) })
		end
	end
	-- a walk without step marks: the feet come down evenly spread over the cycle
	if WALKS[clip] and not marks.step1 and spec.steps > 0 and length > 0 and not fresh then
		local share = length / spec.steps
		if math.floor(to / share - 0.5) > math.floor(from / share - 0.5) then
			table.insert(out, { cue = "step" })
		end
	end
	return out
end

local function family(cue: string): string
	if string.sub(cue, 1, 5) == "mark_" then
		return "mark"
	elseif string.sub(cue, 1, 5) == "warn_" then
		return "warn"
	end
	return cue
end

function BossVoice.rank(cue: string): number
	return (RANK :: any)[family(cue)] or 1
end

-- whether one more may sound on one creature, and which of its voices stop for it. voices loses those that are over.
-- A warning is never refused
function BossVoice.admit(voices: { Voice }, cue: string, layers: number, now: number): (boolean, { Voice })
	local kind = family(cue)
	local rank = BossVoice.rank(cue)
	local used, same = 0, {}
	for i = #voices, 1, -1 do
		local voice = voices[i]
		if voice.til <= now then
			table.remove(voices, i)
		else
			used += voice.layers
			if voice.cue == cue then
				if now - voice.start < ((GAP :: any)[kind] or 0.08) then
					return false, {}
				end
				table.insert(same, voice)
			end
		end
	end
	local out: { Voice } = {}
	local function drop(voice: Voice)
		table.insert(out, voice)
		used -= voice.layers
		table.remove(voices, table.find(voices, voice) :: number)
	end
	table.sort(same, function(a: Voice, b: Voice): boolean
		return a.start < b.start
	end)
	if #same >= ((MANY :: any)[kind] or 1) then
		drop(same[1])
	end
	while used + layers > BossVoice.MOST do
		local weakest: Voice? = nil
		for _, voice in voices do
			local w = weakest
			if not w or voice.rank < w.rank or (voice.rank == w.rank and voice.start < w.start) then
				weakest = voice
			end
		end
		local found = weakest
		if not found or (found.rank > rank and kind ~= "warn") then
			return false, out
		end
		drop(found)
	end
	return true, out
end

-- every stroke a whole tone above the one before
function BossVoice.ladder(index: number?): number
	return 2 ^ (((index or 1) - 1) / 6)
end

-- the place that is heard: the one somebody stands deepest in, and how loud it is there
function BossVoice.place(near: { { place: string, distance: number, radius: number } }): (string?, number)
	local best: string?, most = nil, 0
	for _, one in near do
		local share = math.clamp((one.radius - one.distance) / (one.radius * 0.35), 0, 1)
		if share > most then
			best, most = one.place, share
		end
	end
	return best, most
end

return BossVoice
