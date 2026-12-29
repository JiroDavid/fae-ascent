--!strict
-- what the shoulder camera decides, without the engine: what blocks it, how it sees something tall, how it follows a
-- climb and from where a big move can be filmed
local CameraRules = {}

-- a pole, a rail or a trunk is thinner than this in two directions and fades instead of pushing the camera
local THIN = 3
-- a finisher is never filmed from closer than this
CameraRules.NEAREST = 5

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

-- the places a move could be filmed from, best first: the wish itself, the same from the other side, round to the
-- side, higher and closer. from and look are offsets from the body { x, y, z }, -z is ahead
function CameraRules.shots(from: { number }, look: { number }): { { number } }
	local out = {}
	local function add(turn: number, side: number, near: number, lift: number)
		local x, y, z = (from[1] - look[1]) * side, from[2] - look[2] + lift, from[3] - look[3]
		local c, s = math.cos(math.rad(turn)), math.sin(math.rad(turn))
		local place = { x * c + z * s, y, z * c - x * s }
		local far = math.sqrt(place[1] ^ 2 + place[2] ^ 2 + place[3] ^ 2)
		-- closer in is fine, on top of the body is not
		local scale = math.max(near, math.min(1, CameraRules.NEAREST / math.max(far, 0.1)))
		table.insert(out, { look[1] + place[1] * scale, look[2] + place[2] * scale, look[3] + place[3] * scale })
	end
	add(0, 1, 1, 0)
	add(0, -1, 1, 0)
	for _, turn in { 35, -35, 70, -70 } do
		add(turn, 1, 1, 0.5)
	end
	add(0, 1, 0.75, 2)
	add(0, -1, 0.75, 2)
	add(35, 1, 0.6, 3)
	add(-35, 1, 0.6, 3)
	return out
end

return CameraRules
