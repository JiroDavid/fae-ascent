-- what somebody else sees. The moves are run the way his own machine runs them, sent 20 times a second over a connection
-- of 100 to 250 ms that is never quite even, and drawn from the interpolated body by the same rules as in
-- client/OtherPlayers. How long the engine really holds a body back is not documented: 60 to 140 ms are tried
local Items = require("../src/shared/Data/Items")
local Kits = require("../src/shared/Data/KitIndex")
local Loadout = require("../src/shared/Rules/Loadout")
local Lunge = require("../src/shared/Rules/Lunge")
local Moves = require("../src/shared/Data/Moves")
local Races = require("../src/shared/Data/Races")
local Skills = require("../src/shared/Data/Skills")
local Remote = require("../src/shared/Rules/Remote")
local Traverse = require("../src/shared/Rules/Traverse")

local clips: { [string]: any } = {}
for _, file in
	{
		require("../src/shared/Data/Clips/movement") :: any,
		require("../src/shared/Data/Clips/movement_more") :: any,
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

-- an attack that carries the body: he stands (or runs in), winds up, dashes and stays there
type Attack = {
	at: number,
	far: number,
	over: number,
	-- how fast he ran before, how far he really got, and when he broke it off
	before: number?,
	got: number?,
	-- word of the way is lost, or its author came in the middle
	lost: boolean?,
	soft: boolean?,
	cancel: number?,
	-- a step in: no word comes, everybody plans it for himself. fade: the seconds the ground really takes
	push: number?,
	fade: number?,
}
type Seen = { slide: number, snap: number, off: number, last: number }

local function attack(a: Attack, delay: number, hold: number, seed: number): Seen
	local got = a.got or a.far
	local real = a.fade or a.over
	local goes = if a.push then a.push * real / 2 else a.far
	local function share(t: number): number
		local x = if a.over > 0 then math.clamp(t / real, 0, 1) else (if t >= 0 then 1 else 0)
		return if a.soft then 1 - (1 - x) ^ 2 else x
	end
	local function path(t: number): (number, number)
		if t < 0 then
			return -(a.before or 0) * t, 0
		end
		return -math.min(if a.push then goes else got, goes * share(math.min(t, a.cancel or math.huge) - a.at)), 0
	end
	local seen = line(path, delay, hold, seed)
	-- the two messages come over the same line, each up to 20 ms late
	local uneven = (seed % 97) / 97 * 0.02
	local heard, told = delay + uneven, delay + a.at + ((seed * 31) % 89) / 89 * 0.02
	if a.at == 0 then
		-- a strike is one message, there is no other to wait for
		told = heard
	end
	local off, lunge: any = { 0, 0, 0 }, nil
	local clip, waited, dashed, over = 0, 0, false, false
	local out = { slide = 0, snap = 0, off = 0, last = 0 }
	local first: number?, before: number? = nil, nil
	local began, rootBefore = nil :: number?, nil :: number?
	for i = 0, 120 do
		local t = heard + i * FRAME
		local x = seen(t)
		local speed = math.abs(x - seen(t - FRAME)) / FRAME
		if a.cancel and t >= delay + a.cancel and not over then
			over, lunge = true, nil
		end
		if lunge then
			if not Remote.lunged(lunge, off, FRAME, 0, x, speed) then
				lunge = nil
			end
		elseif speed > 2 or not Remote.still(off) then
			Remote.home(off, FRAME)
		end
		local drawn = x + off[3]
		if not over then
			local known, run = (a.push ~= nil or not a.lost) and (a.push ~= nil or t >= told), FRAME
			if not dashed and not known then
				run, waited = Remote.hold(run, a.at - 1e-4 - clip, waited, FRAME)
			end
			clip += run
			if not dashed and clip >= a.at then
				dashed, began = true, t
				if known then
					lunge = Remote.lunge(0, drawn, 0, -a.far, a.over, a.soft)
				end
			end
		end
		-- the feet stand before the dash, for who did not run in, and from its end on
		local stands = (not dashed and not a.before) or (began ~= nil and t > began + a.over + FRAME * 1.5)
		if began and not stands then
			first = nil
		end
		if stands then
			first = first or drawn
			out.slide = math.max(out.slide, math.abs(drawn - first :: number))
		end
		if before then
			-- a frame of the dash itself, or of the root, is no snap
			local fair = math.max(math.abs(x - (rootBefore or x)), if a.over > 0 then a.far / a.over * FRAME else a.far)
			if a.soft then
				fair *= 2
			end
			if not (began and t <= began + a.over + FRAME * 1.5) then
				fair = math.abs(x - (rootBefore or x))
			end
			out.snap = math.max(out.snap, math.abs(drawn - before) - fair)
		end
		before, rootBefore = drawn, x
		out.off = math.abs(off[3])
		if math.abs(off[3]) > Remote.ASIDE then
			out.last = t - heard
		end
	end
	return out
end

-- every dash there is in the kits
local DASHES: { Attack & { name: string } } = {
	{ name = "shadow strike", at = 0, far = 28, over = 0.22, soft = true },
}
for race, kit in Kits.kits :: any do
	for id, move in kit.moves do
		for _, event in move.timeline or {} do
			if event.dash then
				table.insert(DASHES, { name = `{race} {id}`, at = 0.2, far = event.dash, over = event.over or 0 })
			end
		end
	end
end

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
	["an attack that carries the body: planted feet stay within .10, for every dash of the kits"] = function()
		assert(#DASHES > 5, `{#DASHES} dashes`)
		for _, a in DASHES do
			every(function(delay, hold, seed)
				local r = attack(a, delay, hold, seed)
				assert(r.slide <= 0.1, `{a.name}: slides {r.slide} at {delay}, {hold}`)
				assert(r.snap <= 1, `{a.name}: jumps {r.snap}`)
				assert(r.off <= 0.1, `{a.name}: ends {r.off} beside the root`)
			end)
		end
	end,
	["out of a run the feet stand from the end of the dash on"] = function()
		every(function(delay, hold, seed)
			local r = attack({ at = 0.2, far = 11, over = 0.13, before = 36 }, delay, hold, seed)
			assert(r.slide <= 0.1 and r.snap <= 1 and r.off <= 0.1, `{r.slide} {r.snap} {r.off}`)
		end)
	end,
	["a step built into a swing needs no word: the feet stand, however fast the ground takes the push"] = function()
		local pushes = {}
		for _, kit in Kits.kits :: any do
			for _, move in kit.moves do
				for _, event in move.timeline or {} do
					if event.push and not event.leap then
						pushes[math.abs(event.push)] = true
					end
				end
			end
		end
		for push in pushes do
			for _, fade in { 0.12, 0.17, 0.22 } do
				local far, over = Remote.stepped(push), Remote.FADE
				local a: Attack = { at = 0.2, far = far, over = over, soft = true, push = push, fade = fade }
				every(function(delay, hold, seed)
					local r = attack(a, delay, hold, seed)
					assert(r.slide <= 0.1 and r.snap <= 1, `{push} in {fade}: {r.slide} {r.snap}`)
					assert(r.off <= Remote.ASIDE, `{push} in {fade}: {r.off} beside the root`)
				end)
			end
		end
	end,
	["who runs into his attack runs until he stands, only then the legs belong to the move"] = function()
		for _, speed in { 12, 18, 36 } do
			every(function(delay, hold, seed)
				local function path(t: number): (number, number)
					-- he brakes within a tenth of a second of the press
					return if t < 0 then -speed * t else -speed * (math.min(t, 0.1) - math.min(t, 0.1) ^ 2 / 0.2), 0
				end
				local seen = line(path, delay, hold, seed)
				local share, slid = 0, 0
				for i = 0, 60 do
					local now = speeds(seen, delay + i * FRAME).flat
					share = Remote.stands(share, now, i * FRAME, FRAME)
					slid += share * now * FRAME
				end
				assert(share == 1 and slid <= 0.1, `{speed}: {slid}`)
			end)
		end
	end,
	["every move with a dash that can be used says so in its timeline, or nobody else sees where it goes"] = function()
		local seen = 0
		for id, move in Moves :: any do
			if move.dash and not move.timeline then
				seen += 1
				for race in Races :: any do
					for item, def in Items :: any do
						for skill, info in Skills :: any do
							if def.weaponType and info.moveId == id and info.race == race then
								-- a tree belongs to one race and starts again with the next
								local state = { unlocked = { [skill] = 1 }, equipped = { Q = skill } }
								assert(not Loadout.canUse(race, item, state :: any, id), `{id} with {item}`)
							end
						end
					end
				end
			end
		end
		assert(seen == 2, `{seen} old moves with a dash, look whether they can be used`)
	end,
	["whatever ends an attack early, the body is back with its root soon and without a jump"] = function()
		local ends: { [string]: Attack } = {
			["somebody stepped in the way"] = { at = 0.2, far = 16, over = 0.12, got = 7 },
			["a roll or a finisher in the middle"] = { at = 0.2, far = 24, over = 0.1, cancel = 0.25 },
			["a roll right after it"] = { at = 0.2, far = 24, over = 0.1, cancel = 0.31 },
			["he died before it"] = { at = 0.2, far = 11, over = 0.13, cancel = 0.15 },
			["the word is lost, or came before the player"] = { at = 0.2, far = 11, over = 0.13, lost = true },
			["a strike whose victim ran off"] = { at = 0, far = 28, over = 0.22, soft = true, got = 20 },
		}
		for name, a in ends do
			every(function(delay, hold, seed)
				local r = attack(a, delay, hold, seed)
				assert(r.snap <= 1, `{name}: jumps {r.snap}`)
				assert(r.off <= Remote.ASIDE, `{name}: stays {r.off} beside the root`)
				assert(r.last < 1.2, `{name}: takes {r.last} s`)
			end)
		end
	end,
	["the server passes on only a dash the move has, once, and no further than it goes"] = function()
		local line_ = { { at = 0 }, { at = 0.2, dash = 11, over = 0.13 }, { at = 0.5, dash = 5 } }
		local function ask(change: any?): number?
			local all: any = {
				timeline = line_,
				index = 2,
				last = 0,
				to = { 0, 3, -11 },
				from = { 0, 3, 0 },
				time = 0.2,
				length = 0.8,
			}
			for key, value in change or {} do
				all[key] = value
			end
			return Lunge.check(all)
		end
		assert(ask() == 0.13 and ask({ index = 3, last = 2, time = 0.5 }) == 0)
		assert(
			not ask({ index = 1 }) and not ask({ index = 9 }) and not ask({ index = 2.5 }) and not ask({ index = "2" })
		)
		assert(not ask({ last = 2 }), "told twice")
		assert(not ask({ to = { 0, 3, -40 } }) and not ask({ to = { 0, 40, -5 } }))
		assert(not ask({ to = { 0 / 0, 3, 0 } }) and not ask({ to = { math.huge, 3, 0 } }) and not ask({ to = {} }))
		assert(not ask({ time = 2 }) and not ask({ index = 3, time = 0.1 }))
		assert(not Lunge.check({ index = 1, last = 0, to = { 0, 0, 0 }, from = { 0, 0, 0 }, time = 0, length = 1 }))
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
