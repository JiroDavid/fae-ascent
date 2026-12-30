--!strict
-- clips of enemies: the format of Rules/Clip with joints of any name and an optional squash, and which clip fits a
-- moment. No engine types, so the tests can load it. The names: docs/combat/ENEMIES.md
local Clip = require("./Clip")

export type Raw = {
	length: number,
	fps: number,
	marks: { [string]: number },
	joints: { [string]: { number } | string },
	-- a joint that moves as well: studs, at the same frames as its turns
	at: { [string]: { number } | string }?,
	root: ({ number } | string)?,
	scale: { number }?,
}
export type Clip = {
	length: number,
	marks: { [string]: number },
	joints: { [string]: Clip.Track },
	at: { [string]: Clip.Track },
	root: Clip.Track,
	scale: Clip.Track?,
}

local MobClip = {}

local QUAT, STUDS = 10000, 1000

local function track(flat: { number }, width: number, fps: number, scale: number): Clip.Track
	local times, values = {}, {}
	for i = 1, #flat, width + 1 do
		local value = {}
		for j = 1, width do
			value[j] = flat[i + j] / scale
		end
		table.insert(times, flat[i] / fps)
		table.insert(values, value)
	end
	return { times = times, values = values }
end

function MobClip.decode(raw: Raw): Clip
	local joints = {}
	for name, keys in raw.joints do
		local out = track(Clip.numbers(keys, 4), 4, raw.fps, QUAT)
		for _, q in out.values do
			local size = math.sqrt(q[1] ^ 2 + q[2] ^ 2 + q[3] ^ 2 + q[4] ^ 2)
			for i = 1, 4 do
				q[i] /= size
			end
		end
		joints[name] = out
	end
	local at = {}
	for name, keys in raw.at or {} do
		at[name] = track(Clip.numbers(keys, 3), 3, raw.fps, STUDS)
	end
	local root = raw.root
	return {
		length = raw.length,
		marks = raw.marks,
		joints = joints,
		at = at,
		root = track(if root and #root > 0 then Clip.numbers(root, 3) else { 0, 0, 0, 0 }, 3, raw.fps, STUDS),
		scale = if raw.scale then track(raw.scale, 3, raw.fps, STUDS) else nil,
	}
end

export type Moment = {
	state: string,
	attack: string?,
	react: string?,
	side: string?,
	speed: number?,
	-- a boss lies there until its fight begins
	sleeps: boolean?,
	-- the phase a boss is in, or goes into with its roar
	phase: number?,
	-- somebody who fights like a person (Mobs.Duel), and which way he goes, seen from himself
	duel: boolean?,
	way: ("front" | "back" | "left" | "right")?,
}

-- the clips that would fit a moment, the best one first; the first one that exists is played
function MobClip.names(m: Moment): { string }
	local state = m.state
	-- in a later phase a body has these of its own (a boss that has stood up), the plain ones stand in
	local phase = m.phase
	if phase and phase > 1 then
		if state == "kneel" or state == "rise" then
			return { state .. phase, state }
		elseif state == "pinned" then
			return { `pinned{phase}`, "pinned", "kneel", "stagger" }
		elseif state == "downed" then
			return { "downed", `kneel{phase}`, "kneel" }
		elseif state == "dead" then
			return { `death_full{phase}`, "death_full", `death{phase}`, "death", "launched" }
		end
	end
	if state == "telegraph" or state == "strike" or state == "recover" then
		return if m.attack then { `attack_{m.attack}` } else {}
	elseif state == "stagger" then
		-- the man they followed is down (Rules/Band)
		if m.react == "falter" then
			return { "falter", "stagger" }
		end
		local react = if m.react == "light" then "light" else "heavy"
		return if m.react and m.side
			then { `hit_{react}_{m.side}`, `hit_{react}_front`, "stagger" }
			else { "stagger", "hit_heavy_front" }
	elseif state == "launched" then
		return if m.react == "slam" then { "slammed", "launched" } else { "launched" }
	elseif state == "pinned" then
		return { "pinned", "kneel", "stagger" }
	elseif state == "downed" then
		-- a boss never lies on its back, after a finisher it gets up from its knee
		return { "downed", "kneel" }
	elseif state == "kneel" or state == "rise" then
		return { state }
	elseif state == "roar" then
		if m.react == "wake" then
			return { "wake", "up", "roar" }
		end
		return if m.phase and m.phase > 1 then { `roar{m.phase}`, "roar" } else { "roar" }
	elseif state == "busy" then
		return { `home_{m.react}`, "idle" }
	elseif state == "alert" then
		return { `up_{m.react}`, "up", "idle" }
	elseif state == "leap" then
		return { "leap", "run", "idle" }
	elseif state == "dead" then
		return { "death_full", "death", "launched" }
	elseif state == "idle" and m.sleeps then
		return { "sleep", "idle" }
	elseif state == "wary" then
		return { "alert", "idle" }
	elseif state == "guard" or state == "parry" then
		return { state, "guard", "idle" }
	end
	local speed = m.speed or 0
	if m.duel then
		if state == "idle" then
			return if speed > 0.4 then { "stroll", "walk", "idle" } else { "idle" }
		elseif speed <= 0.4 then
			return { "ready", "idle" }
		elseif m.way and m.way ~= "front" and speed <= 9 then
			return { `walk_{m.way}`, "walk", "idle" }
		end
	end
	return if speed > 6.5
		then { "run", "walk", "idle" }
		elseif speed > 0.4 then { "walk", "run", "idle" }
		else { "idle" }
end

local LOOPS = {
	idle = true,
	walk = true,
	run = true,
	downed = true,
	pinned = true,
	pinned2 = true,
	pinned3 = true,
	sleep = true,
	overheated = true,
	phase2 = true,
	phase3 = true,
	ready = true,
	stroll = true,
	guard = true,
	walk_back = true,
	walk_left = true,
	walk_right = true,
}

-- what an enemy does at home goes on until somebody comes
local function loops(name: string): boolean
	return (LOOPS :: any)[name] == true or string.sub(name, 1, 5) == "home_"
end

-- the clip whose joints are laid over every other one in this phase, the latest there is. Clips with the mark own hold
-- those joints themselves
function MobClip.dress(phase: number, has: (string) -> boolean): string?
	for i = math.min(phase, 9), 2, -1 do
		if has(`phase{i}`) then
			return `phase{i}`
		end
	end
	return nil
end

-- the marks with a number (step1, stroke2, hit1) that lie between two moments of a clip, in their order. Moments run on
-- where a loop starts over. After a long gap there are none: what nobody saw is not made up for
function MobClip.beats(marks: { [string]: number }, name: string, length: number, from: number, to: number): { string }
	local out: { { name: string, at: number } } = {}
	if to <= from or to - from > 0.5 then
		return {}
	end
	local loop = loops(name) and length > 0
	for mark, at in marks do
		if not string.find(mark, "%d$") then
			continue
		end
		if loop then
			at += math.ceil((from - at) / length) * length
			if at <= from then
				at += length
			end
		end
		if at > from and at <= to then
			table.insert(out, { name = mark, at = at })
		end
	end
	table.sort(out, function(a: { at: number }, b: { at: number }): boolean
		return a.at < b.at
	end)
	local names = {}
	for i, one in out do
		names[i] = one.name
	end
	return names
end

-- the bell of the clock in the gate: how fast its take runs for this stroke, a whole tone up every time
function MobClip.toll(stroke: number): number
	return 0.15 * 2 ^ ((stroke - 1) / 6)
end

-- how brightly the heart shines at a moment, 0 to 1: it leaps up with every stroke and sinks a little until the next, each
-- time from higher up. After the blow, or after the only stroke, it goes out
function MobClip.beating(marks: { [string]: number }, t: number): number
	local count, last, at = 0, 0, 0
	while marks[`stroke{count + 1}`] do
		count += 1
		if marks[`stroke{count}`] <= t then
			last, at = count, marks[`stroke{count}`]
		end
	end
	if last == 0 then
		return 0
	end
	local level = (0.25 + 0.75 * last / count) * (0.6 + 0.4 * math.exp(-(t - at) * 4))
	local over = marks.hit1 or marks[`stroke{count}`]
	return if t > over then level * math.exp(-(t - over) * 3) else level
end

-- the moment of a borrowed clip that belongs to a moment of an attack (Mobs.Attack.clip), straight between the knots
function MobClip.warp(knots: { { number } }, t: number): number
	for i = 2, #knots do
		local a, b = knots[i - 1], knots[i]
		if t < b[1] then
			return a[2] + (b[2] - a[2]) * math.max(t - a[1], 0) / (b[1] - a[1])
		end
	end
	return knots[#knots][2]
end

-- where in the clip a moment is: loops start over, everything else holds its last frame
function MobClip.at(name: string, length: number, t: number): number
	if length <= 0 then
		return 0
	end
	return if loops(name) then math.max(t, 0) % length else math.clamp(t, 0, length)
end

return MobClip
