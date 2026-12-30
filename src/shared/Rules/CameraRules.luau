--!strict
-- what the shoulder camera decides, without the engine: what blocks it, how it sees something tall, how it follows a
-- climb
local CameraRules = {}

-- a pole, a rail or a trunk is thinner than this in two directions and fades instead of pushing the camera
local THIN = 3

-- pushes the camera in: walls, floors, houses. Everything else between it and the player fades
function CameraRules.solid(
	x: number,
	y: number,
	z: number,
	collides: boolean,
	transparency: number,
	leafy: boolean
): boolean
	if not collides or transparency >= 0.9 or leafy then
		return false
	end
	local size = { x, y, z }
	table.sort(size)
	return size[2] >= THIN
end

-- how far the side of an upright body is from the line between the camera and the player, less than 0 is in it. Points
-- are { x, y, z }; the last studs before the player do not count, or everybody he fights would be in the way
local LAST = 2.5
function CameraRules.between(eye: { number }, player: { number }, foe: { number }, radius: number, half: number): number
	local x, y, z = player[1] - eye[1], player[2] - eye[2], player[3] - eye[3]
	local far = math.sqrt(x * x + y * y + z * z)
	local share = math.max(far - LAST, 0) / math.max(far, 0.01)
	local least = math.huge
	for i = 0, 8 do
		local t = share * i / 8
		local dx, dz = eye[1] + x * t - foe[1], eye[3] + z * t - foe[3]
		local side = math.sqrt(dx * dx + dz * dz) - radius
		local over = math.abs(eye[2] + y * t - foe[2]) - half
		local gap = if side > 0 and over > 0 then math.sqrt(side * side + over * over) else math.max(side, over)
		least = math.min(least, gap)
	end
	return least
end

-- how big a body is: the boxes of its parts as { x, y, z, half x, half y, half z } from its middle. A part that has not
-- been posed yet lies far off at the origin of the world and does not count
local ASTRAY = 40
function CameraRules.size(boxes: { { number } }): (number, number, number)
	local low, high = { math.huge, math.huge, math.huge }, { -math.huge, -math.huge, -math.huge }
	for _, b in boxes do
		if b[1] * b[1] + b[2] * b[2] + b[3] * b[3] < ASTRAY * ASTRAY then
			for i = 1, 3 do
				low[i], high[i] = math.min(low[i], b[i] - b[i + 3]), math.max(high[i], b[i] + b[i + 3])
			end
		end
	end
	if low[1] == math.huge then
		return 0, 0, 0
	end
	return high[1] - low[1], high[2] - low[2], high[3] - low[3]
end

-- in the way from this close on, and out of it again only from there on, so nobody flickers at the edge
CameraRules.ENTER, CameraRules.LEAVE = 0.8, 2.4
-- seconds an enemy stays faded at least, and how far ahead of itself a fast one is looked at
CameraRules.STAY, CameraRules.AHEAD = 0.4, 0.25

-- how much further away the camera goes for something this tall, away studs from the player, and how much it wants to:
-- 0 not at all, 1 fully
function CameraRules.tall(height: number, away: number): (number, number)
	if height <= 10 then
		return 0, 0
	end
	return math.min((height - 10) * 0.6, 9), math.clamp((44 - away) / 14, 0, 1)
end

CameraRules.FURTHEST = 18

-- degrees to look further up so that the point at 0.6 of its height comes into the middle, never more than 12
-- pitch is where the camera looks now, up is more
function CameraRules.lift(flat: number, up: number, pitch: number): number
	return math.clamp(math.deg(math.atan2(up, math.max(flat, 1))) - pitch, 0, 12)
end

-- how much of the way to its goal something has come after dt when it runs time seconds behind
function CameraRules.follow(dt: number, time: number): number
	return 1 - math.exp(-dt / time)
end

-- one step of a spring that arrives without swinging over, exact for any dt. rate: 4.7 / rate seconds to 95 percent.
-- Numbers and vectors alike
function CameraRules.spring(at: any, speed: any, goal: any, rate: number, dt: number): (any, any)
	local off = at - goal
	local push = (speed + off * rate) * dt
	local fade = math.exp(-rate * dt)
	return goal + (off + push) * fade, (speed - push * rate) * fade
end

-- the same, but never further than band behind something that moves fast, and it does not swing over when that stops
function CameraRules.trail(
	at: number,
	speed: number,
	goal: number,
	rate: number,
	band: number,
	dt: number
): (number, number)
	at, speed = CameraRules.spring(at, speed, goal, rate, dt)
	local most = rate * band
	if math.abs(at - goal) > band then
		local side = math.sign(at - goal)
		return goal + side * band, -side * most
	end
	return at, math.clamp(speed, -most, most)
end

-- the short way from one angle to another, in radians
function CameraRules.turn(from: number, to: number): number
	return (to - from + math.pi) % (2 * math.pi) - math.pi
end

return CameraRules
