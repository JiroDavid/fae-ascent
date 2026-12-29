--!strict
-- clips of enemies: the format of Rules/Clip with joints of any name and an optional squash, and which clip fits a
-- moment. No engine types, so the tests can load it. The names: docs/combat/ENEMIES.md
local Clip = require("./Clip")

export type Raw = {
	length: number,
	fps: number,
	marks: { [string]: number },
	joints: { [string]: { number } | string },
	root: ({ number } | string)?,
	scale: { number }?,
}
export type Clip = {
	length: number,
	marks: { [string]: number },
	joints: { [string]: Clip.Track },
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
	local root = raw.root
	return {
		length = raw.length,
		marks = raw.marks,
		joints = joints,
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
}

-- the clips that would fit a moment, the best one first; the first one that exists is played
function MobClip.names(m: Moment): { string }
	local state = m.state
	if state == "telegraph" or state == "strike" or state == "recover" then
		return if m.attack then { `attack_{m.attack}` } else {}
	elseif state == "stagger" then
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
			return { "wake", "roar" }
		end
		return if m.phase and m.phase > 1 then { `roar{m.phase}`, "roar" } else { "roar" }
	elseif state == "dead" then
		return { "death_full", "death", "launched" }
	elseif state == "idle" and m.sleeps then
		return { "sleep", "idle" }
	end
	local speed = m.speed or 0
	return if speed > 6.5
		then { "run", "walk", "idle" }
		elseif speed > 0.4 then { "walk", "run", "idle" }
		else { "idle" }
end

local LOOPS =
	{ idle = true, walk = true, run = true, downed = true, pinned = true, sleep = true, phase2 = true, phase3 = true }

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

-- where in the clip a moment is: loops start over, everything else holds its last frame
function MobClip.at(name: string, length: number, t: number): number
	if length <= 0 then
		return 0
	end
	return if (LOOPS :: any)[name] then math.max(t, 0) % length else math.clamp(t, 0, length)
end

return MobClip
