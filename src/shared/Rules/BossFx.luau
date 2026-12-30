--!strict
-- when an effect of Data/BossFx happens and how much of it may. No engine types, so the tests can load it;
-- client/BossFx draws what comes out of here
local BossFx = require("../Data/BossFx")
local BossSounds = require("../Data/BossSounds")
local BossVoice = require("./BossVoice")
local MobClip = require("./MobClip")

local Rules = {}

export type Event = {
	-- gather, glint, release, hit, mark, step, entrance, phase, posture, death
	cue: string,
	attack: string?,
	answer: string?,
	-- which hit, from 1
	index: number?,
	mark: string?,
}

local POSTURE = { kneel = true, stagger = true }
local DEATH = { death = true, death_full = true }
-- a glint the clip does not mark comes this long before the blow starts
local LEAD = 0.4

-- the lab has it on, the game only with the switch
function Rules.on(lab: boolean, switch: boolean?): boolean
	return lab or switch == true
end

-- a boss or boar of its own, or an ordinary enemy whose missing blows are added
function Rules.creature(kind: string): BossFx.Creature?
	return BossFx.CREATURES[kind] or BossFx.ORDINARY[kind]
end

-- a held, late, doubled or second phase cut looks like the cut it is, unless it is written down itself
function Rules.attack(spec: BossFx.Creature, attack: string): (BossFx.Attack?, string)
	local name = attack
	while not spec.attacks[name] do
		local less = string.gsub(name, "_delayed$", "")
		less = string.gsub(less, "_late$", "")
		less = string.gsub(less, "_double$", "")
		less = string.gsub(less, "%d+$", "")
		if less == name then
			return nil, name
		end
		name = less
	end
	return spec.attacks[name], name
end

-- what answers an attack, the same word the sound of it says
function Rules.answer(kind: string, attack: string): string
	local sounds = BossSounds.CREATURES[kind]
	local warn = sounds and BossVoice.warn(sounds, attack)
	return if warn then warn.answer else "out"
end

function Rules.glintAt(marks: { [string]: number }): number
	local marked = marks.glint or marks.glint1 or marks.flash1
	if marked then
		return marked
	end
	local release = marks.release or marks.hit1
	return if release then math.max(release - LEAD, 0.06) else 0.06
end

local function lastHit(marks: { [string]: number }): number?
	local last: number? = nil
	for i = 1, 6 do
		local at = marks[`hit{i}`]
		if at and (not last or at > last) then
			last = at
		end
	end
	return last
end

-- whether the limb is striking at t: between trail_on and trail_off, and where a clip marks none from the release to
-- just after the last hit
function Rules.striking(marks: { [string]: number }, t: number): boolean
	if marks.trail_on then
		for i = 1, 3 do
			local n = if i == 1 then "" else tostring(i)
			local on, off = marks[`trail_on{n}`], marks[`trail_off{n}`]
			if on and off and t >= on and t <= off then
				return true
			end
		end
		return false
	end
	local last = lastHit(marks)
	local from = marks.release or (last and last - 0.2)
	local to = last or (marks.release and marks.release + 0.4)
	return from ~= nil and to ~= nil and t >= from and t <= to + 0.1
end

-- 0 to 1: the heat of a face or a seam. It rises to the blow and cools after the last one
function Rules.heat(marks: { [string]: number }, t: number, cooling: number): number
	local top = marks.release or marks.hit1 or 0.6
	local last = math.max(lastHit(marks) or top, top)
	if t <= top then
		return math.clamp(t / math.max(top, 1e-3), 0, 1) ^ 1.6
	elseif t <= last then
		return 1
	end
	return math.exp(-(t - last) / cooling)
end

function Rules.momentAt(moment: BossFx.Moment, marks: { [string]: number }, length: number): number
	local marked = moment.mark and marks[moment.mark]
	return marked or length * (moment.share or 0.5)
end

local function crossed(at: number?, from: number, to: number): boolean
	return at ~= nil and at > from and at <= to
end

-- what starts between two moments of a clip. fresh: it began in this frame, from is then ignored
function Rules.events(
	kind: string,
	clip: string,
	marks: { [string]: number },
	length: number,
	from: number,
	to: number,
	fresh: boolean
): { Event }
	local spec = Rules.creature(kind)
	local out: { Event } = {}
	if not spec then
		return out
	end
	local attack = string.match(clip, "^attack_(.+)$")
	if fresh then
		-- whoever arrives in the middle of it sees nothing of what is over
		if to > 0.35 then
			return out
		end
		from = -1
		to = math.max(to, 1e-3)
		if attack then
			local _, name = Rules.attack(spec, attack)
			table.insert(out, { cue = "gather", attack = name, answer = Rules.answer(kind, attack) })
		elseif POSTURE[clip] then
			table.insert(out, { cue = "posture" })
		elseif DEATH[clip] then
			table.insert(out, { cue = "death" })
		end
	end
	if to <= from or to - from > 1.5 then
		return out
	end
	if attack then
		local _, name = Rules.attack(spec, attack)
		if crossed(Rules.glintAt(marks), from, to) then
			table.insert(out, { cue = "glint", attack = name, answer = Rules.answer(kind, attack) })
		end
		if crossed(marks.release, from, to) or crossed(marks.release2, from, to) then
			table.insert(out, { cue = "release", attack = name })
		end
		for i = 1, 6 do
			if crossed(marks[`hit{i}`], from, to) then
				table.insert(out, { cue = "hit", attack = name, index = i })
			end
		end
	end
	for _, pair in { { "entrance", spec.entrance }, { "phase", spec.phase } } :: { any } do
		local moment: BossFx.Moment? = pair[2]
		if moment and moment.clip == clip and crossed(Rules.momentAt(moment, marks, length), from, to) then
			table.insert(out, { cue = pair[1] })
		end
	end
	local since = if fresh then -1e-3 else from
	for _, mark in MobClip.beats(marks, clip, length, since, math.min(to, since + 0.5)) do
		local what, index = string.match(mark, "^(%a+)(%d+)$")
		if what and what ~= "hit" and spec.marks[what] then
			table.insert(out, { cue = "mark", mark = what, index = tonumber(index) })
		end
	end
	-- marks without a number are passed over by MobClip.beats
	for _, mark in { "heat", "shed", "open", "fall", "shadow", "down", "out", "lift" } do
		if spec.marks[mark] and crossed(marks[mark], from, to) then
			table.insert(out, { cue = "mark", mark = mark })
		end
	end
	return out
end

-- the bits an event stands for. A warning of parry or dodge adds the glint of the answer to them in client/BossFx
function Rules.bits(spec: BossFx.Creature, event: Event): { BossFx.Bit }
	local attack = event.attack and spec.attacks[event.attack]
	local cue = event.cue
	if cue == "gather" then
		return spec.gather
	elseif cue == "release" then
		return (attack and attack.release) or spec.release or {}
	elseif cue == "hit" then
		if attack and attack.hits then
			return attack.hits[event.index or 1] or {}
		end
		return (attack and attack.hit) or spec.contact
	elseif cue == "mark" then
		return spec.marks[event.mark :: string] or {}
	elseif cue == "entrance" then
		return if spec.entrance then spec.entrance.bits else {}
	elseif cue == "phase" then
		return if spec.phase then spec.phase.bits else {}
	elseif cue == "posture" then
		return spec.posture or {}
	elseif cue == "death" then
		return spec.death or {}
	end
	return {}
end

export type Spent = { til: number, n: number }

-- how many of count particles may still fly for this creature. spent loses what has died
function Rules.admit(spent: { Spent }, count: number, life: number, now: number): number
	local used = 0
	for i = #spent, 1, -1 do
		if spent[i].til <= now then
			table.remove(spent, i)
		else
			used += spent[i].n
		end
	end
	local n = math.clamp(BossFx.PARTICLES - used, 0, count)
	if n > 0 then
		table.insert(spent, { til = now + life, n = n })
	end
	return n
end

return Rules
