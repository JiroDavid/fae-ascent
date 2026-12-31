--!strict
-- reads the generated clips of src/shared/Data/Clips (how they are made: docs/combat/AUTHORING.md): decode, find the
-- keys around a moment, look up marks. No engine types, so the tests can load it; ClipPlayer turns it into CFrames.

-- joints: flat { frame, qx, qy, qz, qw, ... } with the quaternion x 10000
-- root: flat { frame, x, y, z, ... } in studs x 1000, how far the hips are from standing
-- either may be written as text instead, which takes a third of the room, see Clip.numbers
export type Raw = {
	length: number,
	fps: number,
	marks: { [string]: number },
	joints: { [string]: { number } | string },
	root: { number } | string,
}
export type Track = { times: { number }, values: { { number } } }
export type Clip = {
	length: number,
	marks: { [string]: number },
	joints: { [string]: Track },
	root: Track,
}

local Clip = {}

Clip.JOINTS = {
	"Root",
	"Waist",
	"Neck",
	"RightShoulder",
	"RightElbow",
	"RightWrist",
	"LeftShoulder",
	"LeftElbow",
	"LeftWrist",
	"RightHip",
	"RightKnee",
	"RightAnkle",
	"LeftHip",
	"LeftKnee",
	"LeftAnkle",
}
local QUAT, STUDS = 10000, 1000

-- digits are the printable characters from # on without the backslash, 90 of them
local BASE, HALF = 90, 0.7072
local function digits(text: string, at: number, count: number): number
	local n = 0
	for i = at, at + count - 1 do
		local d = string.byte(text, i)
		n = n * BASE + (if d > 92 then d - 36 else d - 35)
	end
	return n
end

-- a track back as flat numbers. art/combat/clip.py text() writes it: a joint key is frame x 4 + which part of the
-- quaternion is the largest, then the other three parts; a root key is the frame, x, y and z
function Clip.numbers(raw: { number } | string, width: number): { number }
	if type(raw) ~= "string" then
		return raw
	end
	local out = {}
	if width == 3 then
		for i = 1, #raw, 11 do
			table.insert(out, digits(raw, i, 2))
			for j = 0, 2 do
				table.insert(out, (digits(raw, i + 2 + j * 3, 3) - 364500) / 10)
			end
		end
		return out
	end
	for i = 1, #raw, 8 do
		local head = digits(raw, i, 2)
		local big, at, rest = head % 4, i + 2, 1
		table.insert(out, head // 4)
		local first = #out
		for j = 0, 3 do
			if j == big then
				table.insert(out, 0)
			else
				local part = (digits(raw, at, 2) / (BASE * BASE - 1) * 2 - 1) * HALF
				at += 2
				rest -= part * part
				table.insert(out, part * QUAT)
			end
		end
		out[first + 1 + big] = math.sqrt(math.max(rest, 0)) * QUAT
	end
	return out
end

local function track(flat: { number }, width: number, fps: number, scale: number): Track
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

function Clip.decode(raw: Raw): Clip
	local joints = {}
	for _, name in Clip.JOINTS do
		local out = track(Clip.numbers(raw.joints[name] or { 0, 0, 0, 0, QUAT }, 4), 4, raw.fps, QUAT)
		for _, q in out.values do
			local size = math.sqrt(q[1] ^ 2 + q[2] ^ 2 + q[3] ^ 2 + q[4] ^ 2)
			for i = 1, 4 do
				q[i] /= size
			end
		end
		joints[name] = out
	end
	return {
		length = raw.length,
		marks = raw.marks,
		joints = joints,
		root = track(if #raw.root > 0 then Clip.numbers(raw.root, 3) else { 0, 0, 0, 0 }, 3, raw.fps, STUDS),
	}
end

-- the key at or before a moment, the one after it, and how far between them it is
function Clip.span(times: { number }, t: number): (number, number, number)
	local low, high = 1, #times
	if t <= times[1] then
		return 1, 1, 0
	elseif t >= times[high] then
		return high, high, 0
	end
	while high - low > 1 do
		local middle = (low + high) // 2
		if times[middle] <= t then
			low = middle
		else
			high = middle
		end
	end
	return low, high, (t - times[low]) / (times[high] - times[low])
end

-- ------------------------------------------------------------ the block body in play (docs/combat/NIGHT_CLIENT.md)
-- seconds a blow takes to come in from the pose on screen: from another blow or standing, and out of a walk or sprint.
-- More eats the wind-up of a light hit
Clip.ENTRY, Clip.ENTRY_WALK = 0.05, 0.13
function Clip.entry(walking: boolean): number
	return if walking then Clip.ENTRY_WALK else Clip.ENTRY
end

-- seconds after a swing is over in which a click still goes on with the combo. Later it starts again from the guard,
-- so the next wind-up is not spent getting back to where the last blow ended
Clip.CHAIN = 0.3

-- how much the legs belong to a move that may be walked through. planted: 1 standing, 0 walking. From 8 frames before a
-- blow to 10 after it they are the clip's, whatever he walks
local LEGS_BEFORE, LEGS_AFTER, LEGS_IN, LEGS_OUT = 8 / 60, 10 / 60, 6 / 60, 8 / 60
function Clip.legs(planted: number, t: number, hits: { number }): number
	local share = planted
	for _, hit in hits do
		local from, to = hit - LEGS_BEFORE, hit + LEGS_AFTER
		local x = if t < from then 1 - (from - t) / LEGS_IN elseif t > to then 1 - (t - to) / LEGS_OUT else 1
		x = math.clamp(x, 0, 1)
		share = math.max(share, x * x * (3 - 2 * x))
	end
	return share
end

-- root travel of a block clip: flat { frame, x, z, ... }, 60 frames a second, studs x 1000, how far the root is from where
-- the move began, -z ahead. The studs at t seconds
function Clip.travel(flat: { number }, t: number): (number, number)
	local f = t * 60
	local n = #flat // 3
	if n == 0 then
		return 0, 0
	end
	local i = 1
	while i < n and flat[i * 3 + 1] <= f do
		i += 1
	end
	local a = (i - 1) * 3
	local b = if i < n then a + 3 else a
	local x = if b > a then math.clamp((f - flat[a + 1]) / (flat[b + 1] - flat[a + 1]), 0, 1) else 0
	return (flat[a + 2] + (flat[b + 2] - flat[a + 2]) * x) / 1000,
		(flat[a + 3] + (flat[b + 3] - flat[a + 3]) * x) / 1000
end

-- which of its two shapes an umbrella or a fan has at t: that of the last mark spread or shut (spread2, shut2, ...) that
-- has passed, rest when none has
function Clip.shape(marks: { [string]: number }, t: number, rest: string): string
	local shape, latest = rest, -1
	for name, at in marks do
		local is = if string.match(name, "^spread%d*$")
			then "open"
			elseif string.match(name, "^shut%d*$") then "closed"
			else nil
		if is and at <= t + 1e-6 and at > latest then
			shape, latest = is, at
		end
	end
	return shape
end

-- the dead stop between two hits: for a moment the next one still goes the way the last blow went. How much of that at
-- t seconds into the new clip: all of it at 4 frames, none at 10
function Clip.drift(t: number): number
	local peak, over = 4 / 60, 10 / 60
	if t <= 0 or t >= over then
		return 0
	elseif t <= peak then
		return math.sin(math.pi / 2 * t / peak)
	end
	local x = (over - t) / (over - peak)
	return x * x * (3 - 2 * x)
end

-- a square arm looks the same after a quarter turn round itself. Which quarter turn (0 to 3, about its own Y) brings it
-- closest to how it was last seen. xx: the last X axis dot the new X axis, xz: last X dot new Z, and so on
function Clip.quarter(xx: number, xz: number, zx: number, zz: number): number
	local best, most = 0, xx + zz
	for i, score in { zx - xz, -xx - zz, xz - zx } do
		if score > most + 1e-4 then
			best, most = i, score
		end
	end
	return best
end

-- when something on the timeline of a kit happens, in seconds. hits are the times the server deals damage at, so an
-- effect on "hit2" can never drift away from the damage; other names come from the clip's marks
-- returns nothing when the name is unknown (a kit without a clip has no marks of its own)
function Clip.moment(at: number | string, hits: { number }, marks: { [string]: number }?, move: any): number?
	if type(at) == "number" then
		return at
	end
	local hit = string.match(at, "^hit(%d+)$")
	if hit then
		return hits[tonumber(hit) :: number]
	end
	local mark = marks and marks[at]
	if mark then
		return mark
	elseif at == "start" then
		return 0
	elseif at == "open" then
		return move.open or move.duration * 0.6
	elseif at == "end" then
		return move.duration
	end
	-- enough for a kit whose clip is not drawn yet
	if not marks then
		if at == "windup" then
			return hits[1] * 0.4
		elseif at == "recover" then
			return hits[#hits] + 0.1
		end
	end
	return nil
end

return Clip
