--!strict
-- reads the generated clips of src/shared/Data/Clips (art/combat/README is docs/combat/AUTHORING.md): decode, find the
-- keys around a moment, look up marks. No engine types, so the tests can load it; ClipPlayer turns it into CFrames.

-- joints: flat { frame, qx, qy, qz, qw, ... } with the quaternion x 10000
-- root: flat { frame, x, y, z, ... } in studs x 1000, how far the hips are from standing
export type Raw = {
	length: number,
	fps: number,
	marks: { [string]: number },
	joints: { [string]: { number } },
	root: { number },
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
		local out = track(raw.joints[name] or { 0, 0, 0, 0, QUAT }, 4, raw.fps, QUAT)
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
		root = track(if #raw.root > 0 then raw.root else { 0, 0, 0, 0 }, 3, raw.fps, STUDS),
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
