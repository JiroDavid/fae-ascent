-- what somebody else sees. The moves are run the way his own machine runs them, sent 20 times a second over a connection
-- of 100 to 250 ms that is never quite even, and drawn from the interpolated body by the same rules as in
-- client/OtherPlayers. How long the engine really holds a body back is not documented: 60 to 140 ms are tried
local Remote = require("../src/shared/Rules/Remote")
local Traverse = require("../src/shared/Rules/Traverse")

local clips: { [string]: any } = {}
for _, file in
	{
		require("../src/shared/Data/Clips/movement") :: any,
		require("../src/shared/Data/Clips/movement_more") :: any,
		require("../src/shared/Data/Clips/movement_wall") :: any,
	}
do
	for name, clip in file do
		clips[name] = clip
	end
end

local FRAME, SEND = 1 / 60, 1 / 20
local G = 196.2

local function wayOf(name: string): any
	local raw = clips[name]
	local feet = {}
	for _, c in raw.contacts or {} do
		if string.find(c.part, "Foot") then
			table.insert(feet, { c.from, c.to })
		end
	end
	return { length = raw.length, travel = raw.travel, feet = feet }
end

local function along(way: any, t: number): (number, number)
	local keys = way.travel
	for i = 2, #keys do
		local a, b = keys[i - 1], keys[i]
		if t <= b[1] then
			local x = (t - a[1]) / (b[1] - a[1])
			return a[4] + (b[4] - a[4]) * x, a[3] + (b[3] - a[3]) * x
		end
	end
	return keys[#keys][4], keys[#keys][3]
end

-- his body: z and y at any moment, the move begins at 0
type Path = (number) -> (number, number)

local function clipPath(name: string, before: number, after: number): Path
	local way = wayOf(name)
	local open = clips[name].marks.open or way.length
	return function(t)
		if t <= 0 then
			return -before * t, 0
		end
		local z, y = along(way, math.min(t, open))
		return z - after * math.max(0, t - open), y
	end
end

-- what arrives of it
local function line(path: Path, delay: number, hold: number, seed: number): Path
	local random = seed
	local late = {}
	local function jitter(i: number): number
		if not late[i] then
			random = (random * 16807) % 2147483647
			late[i] = random / 2147483647 * 0.02
		end
		return late[i]
	end
	-- between two packets the engine draws a straight line; an uneven one bends its times a little
	return function(t)
		local at = t - delay - hold
		local i = math.floor(at / SEND)
		local a, b = i * SEND + jitter(i) * 0.5, (i + 1) * SEND + jitter(i + 1) * 0.5
		if at < a then
			i -= 1
			a, b = i * SEND + jitter(i) * 0.5, a
		end
		local x = math.clamp((at - a) / (b - a), 0, 1)
		local az, ay = path(i * SEND)
		local bz, by = path((i + 1) * SEND)
		return az + (bz - az) * x, ay + (by - ay) * x
	end
end

local function speeds(seen: Path, t: number): any
	local az, ay = seen(t - FRAME)
	local bz, by = seen(t)
	return { flat = math.abs(bz - az) / FRAME, up = (by - ay) / FRAME }
end

type Result = { slide: number, snap: number, began: number, ended: number }

-- plays one clip on a body that is seen like that
local function watch(name: string, seen: Path, delay: number, kick: any, paced: boolean): Result
	local way = wayOf(name)
	local out = { slide = 0, snap = 0, began = -1, ended = -1 }
	local heard, before = delay, speeds(seen, delay)
	local follow: any, lag = nil, Remote.LAG
	local planted: { [number]: { number } } = {}
	local lastZ: number?, lastY = nil, 0
	for i = 0, 90 do
		local t = heard + i * FRAME
		local z, y = seen(t)
		if not follow and Remote.ready(t - heard, lag, before, speeds(seen, t), kick) then
			local z0, y0 = seen(t - FRAME)
			follow = Remote.follow(way, 0, y0, z0)
			out.began = t - heard
		end
		if follow and follow.time < way.length then
			Remote.step(follow, FRAME, 0, y, z, 0, paced)
			local cz, cy = along(way, math.min(follow.time, way.length))
			for n, foot in way.feet do
				if follow.time >= foot[1] and follow.time <= foot[2] then
					-- where a foot that stands in the clip is in the world
					local fz, fy = z + follow.aside[3] - cz, y + follow.aside[2] - cy
					local first = planted[n]
					if first then
						out.slide = math.max(out.slide, math.sqrt((fz - first[1]) ^ 2 + (fy - first[2]) ^ 2))
					else
						planted[n] = { fz, fy }
					end
				end
			end
			if follow.time >= way.length then
				out.ended = t - heard
			end
		elseif follow then
			Remote.home(follow.aside, FRAME)
		end
		-- a snap is what the drawn body does beyond what the root does
		local az = if follow then follow.aside[3] else 0
		local ay = if follow then follow.aside[2] else 0
		if lastZ then
			out.snap = math.max(out.snap, math.sqrt((az - lastZ) ^ 2 + (ay - lastY) ^ 2))
		end
		lastZ, lastY = az, ay
	end
	return out
end

local function every(run: (delay: number, hold: number, seed: number) -> ())
	for _, delay in { 0.1, 0.15, 0.2, 0.25 } do
		for _, hold in { 0.06, 0.1, 0.14 } do
			for seed = 1, 6 do
				run(delay, hold, seed * 7919)
			end
		end
	end
end

local function kickOf(name: string): any
	local z, y = along(wayOf(name), 0.05)
	return { flat = math.abs(z) / 0.05, up = y / 0.05 }
end

local WATCHED = {
	{ name = "roll_f", before = 0, after = 0, paced = true },
	{ name = "roll_f", before = 36, after = 0, paced = true },
	{ name = "roll_f", before = 36, after = 18, paced = true },
	{ name = "roll_b", before = 0, after = 0, paced = true },
	{ name = "wall_up", before = 36, after = 0, paced = true },
	{ name = "vault_l", before = 30, after = 18, paced = false },
	{ name = "mantle", before = 0, after = 0, paced = false },
	{ name = "hang_in", before = 0, after = 0, paced = false },
	{ name = "push_off", before = 0, after = 0, paced = false },
}

return {
	["a planted foot of somebody else stays within .10 and the body never snaps"] = function()
		for _, move in WATCHED do
			local slide, snap, first, last = 0, 0, 1, 0
			every(function(delay, hold, seed)
				local seen = line(clipPath(move.name, move.before, move.after), delay, hold, seed)
				local r = watch(move.name, seen, delay, if move.paced then kickOf(move.name) else nil, move.paced)
				assert(r.ended > 0, `{move.name} never ended`)
				slide, snap = math.max(slide, r.slide), math.max(snap, r.snap)
				first, last = math.min(first, r.began), math.max(last, r.ended)
			end)
			local said =
				string.format("%s from %d: slide %.2f snap %.2f began %.2f", move.name, move.before, slide, snap, first)
			assert(slide <= 0.1, said)
			assert(snap <= 1, said)
			assert(last < wayOf(move.name).length + 0.5, `{said}, ended {last}`)
		end
	end,
	["a hop is drawn while the body flies"] = function()
		local arc = assert(Traverse.arc(16, 4, G))
		local function path(t: number): (number, number)
			local flat, up = Traverse.at(arc, math.clamp(t, 0, arc.time))
			return -flat, up
		end
		local kick = { flat = arc.along, up = 4 / arc.time + G * arc.time / 2 }
		every(function(delay, hold, seed)
			local seen = line(path, delay, hold, seed)
			local waited = 0
			local before = speeds(seen, delay)
			while not Remote.ready(waited, Remote.LAG, before, speeds(seen, delay + waited), kick) do
				waited += FRAME
			end
			-- the clip and the flight are never further apart than this at either end
			assert(math.abs(waited - hold) <= 0.06, `{waited} for {hold}`)
		end)
	end,
	["the legs of an attack run along as soon as he is carried to his target"] = function()
		-- a step in, a dash and the fastest one; the slide is what the part of the legs that still stands is dragged
		for _, speed in { 12, 36, 60, 105 } do
			every(function(delay, hold, seed)
				local function path(t: number): (number, number)
					return -speed * math.clamp(t, 0, 0.2), 0
				end
				local seen = line(path, delay, hold, seed)
				local share, slid = 1, 0
				for i = 0, 40 do
					local now = speeds(seen, delay + i * FRAME).flat
					share = Remote.planted(share, now, FRAME)
					slid += share * now * FRAME
				end
				assert(slid <= 0.8, `{speed}: {slid}`)
			end)
		end
	end,
	["what lasts ends without the word stop"] = function()
		local function lasts(id: string, seen: any): number
			local wrong, t = 0, 0
			while t < 3 do
				wrong = if Remote.wrong(id, seen) then wrong + FRAME else 0
				if wrong > Remote.patience(id) then
					return t
				end
				t += FRAME
			end
			return t
		end
		assert(lasts("wall", { flat = 30, up = 0, air = true }) >= 3)
		assert(lasts("glide", { flat = 30, up = -8, air = true }) >= 3)
		assert(lasts("hang", { flat = 0, up = 0, air = true, away = 2.2 }) >= 3)
		assert(lasts("wall", { flat = 30, up = 0, air = false }) < 0.3)
		assert(lasts("wall", { flat = 0, up = -40, air = true }) < 0.3)
		assert(lasts("glide", { flat = 18, up = 0, air = false }) < 0.3)
		assert(lasts("hang", { flat = 0, up = -40, air = true, away = 9 }) < 0.3)
		assert(lasts("crouch_up", { flat = 18, up = 0, air = false }) < 0.1)
	end,
	["a finisher that is heard of late does not jump to its place"] = function()
		for _, far in { 2, 5, 8, 9.9 } do
			local drawn, most, t = 0, 0, 0
			while t < 0.5 do
				t += FRAME
				local at = far * Remote.lead(t, far)
				most = math.max(most, at - drawn)
				drawn = at
			end
			assert(most <= 1, `{far} studs: {most} in a frame`)
			assert(math.abs(drawn - far) < 1e-6)
		end
	end,
	["the delay is learned, a move that never sets off is shown all the same"] = function()
		local lag = Remote.LAG
		for _ = 1, 10 do
			lag = Remote.learn(lag, 0.18)
		end
		assert(math.abs(lag - 0.18) < 0.01)
		local still = { flat = 0, up = 0 }
		assert(not Remote.ready(0.1, 0.1, still, still, { flat = 60, up = 0 }))
		assert(Remote.ready(Remote.MOST, 0.25, still, still, { flat = 60, up = 0 }))
	end,
}
