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
