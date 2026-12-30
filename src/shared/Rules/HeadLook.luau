--!strict
-- where the head of the six block body looks (client/BodyLook), and what of it goes over the wire. Angles in radians as
-- seen by the root: yaw to the left and pitch up are above zero. On the wire they are whole degrees. No engine types.
-- Rules/Look is about clothes
local HeadLook = {}

HeadLook.SIDE = math.rad(70)
HeadLook.UP = math.rad(40)
HeadLook.DOWN = math.rad(-30)
-- messages a second, what the server lets through, and how many studs away somebody still gets them
HeadLook.RATE, HeadLook.LIMIT, HeadLook.SEEN = 8, 12, 95
-- a look that has not been heard of for so long is over, so a quiet one is said again before that
HeadLook.STALE = 7
local AGAIN, SURE = 3, 0.4

-- beyond this he does not look over his shoulder any more, or the head would jump from one side to the other
local BEHIND, AHEAD = math.rad(105), math.rad(160)
-- the head against the chest, whatever the clip does with both
local NECK = math.rad(80)
local CHEST_FROM, CHEST_MOST = math.rad(38), math.rad(13)

local SHARE: { [string]: number } = { ground = 1, play = 0.6 }

function HeadLook.share(kind: string, pace: number): number
	return (SHARE[kind] or 0) * (1 - 0.35 * math.clamp(pace, 0, 1))
end

-- the camera's way as seen by the root
function HeadLook.aim(x: number, y: number, z: number): (number, number)
	local yaw, pitch = math.atan2(-x, -z), math.asin(math.clamp(y, -1, 1))
	local left = 1 - math.clamp((math.abs(yaw) - BEHIND) / (AHEAD - BEHIND), 0, 1)
	left = left * left * (3 - 2 * left)
	return math.clamp(yaw, -HeadLook.SIDE, HeadLook.SIDE) * left, math.clamp(pitch, HeadLook.DOWN, HeadLook.UP) * left
end

-- the part of a turn the neck has room for when the clip already turns the head and the torso
function HeadLook.within(yaw: number, head: number, torso: number): number
	local rel = (head - torso + math.pi) % (2 * math.pi) - math.pi
	return math.clamp(yaw, math.min(0, -NECK - rel), math.max(0, NECK - rel))
end

-- the chest comes along when the head goes far
function HeadLook.chest(yaw: number): number
	local x = math.clamp((math.abs(yaw) - CHEST_FROM) / (HeadLook.SIDE - CHEST_FROM), 0, 1)
	return math.sign(yaw) * CHEST_MOST * x * x * (3 - 2 * x)
end

-- a spring that does not swing over, right for any length of a frame: place and speed
function HeadLook.spring(x: number, v: number, goal: number, stiff: number, dt: number): (number, number)
	local off, fade = x - goal, math.exp(-stiff * dt)
	local push = v + stiff * off
	return goal + (off + push * dt) * fade, (v - stiff * push * dt) * fade
end

export type Said = { yaw: number, pitch: number, at: number, sure: boolean }
function HeadLook.quiet(): Said
	return { yaw = 0, pitch = 0, at = -math.huge, sure = true }
end

local function degrees(angle: number): number
	return math.round(math.deg(angle))
end

-- the two numbers to send now, nothing when the others know. A message may be lost, so the last one is sent twice
function HeadLook.tell(said: Said, yaw: number, pitch: number, now: number): (number?, number?)
	local y, p, since = degrees(yaw), degrees(pitch), now - said.at
	local moved = math.max(math.abs(y - said.yaw), math.abs(p - said.pitch)) >= 2
	if moved and since >= 1 / HeadLook.RATE then
		said.sure = false
	elseif not moved and not said.sure and since >= SURE then
		said.sure = true
	elseif not (said.sure and since >= AGAIN and (said.yaw ~= 0 or said.pitch ~= 0)) then
		return nil, nil
	end
	said.yaw, said.pitch, said.at = y, p, now
	return y, p
end

-- both come from a remote. A number that is none fails every comparison
function HeadLook.check(yaw: unknown, pitch: unknown): boolean
	if type(yaw) ~= "number" or type(pitch) ~= "number" then
		return false
	end
	return math.abs(yaw) <= math.deg(HeadLook.SIDE) + 0.5
		and pitch <= math.deg(HeadLook.UP) + 0.5
		and pitch >= math.deg(HeadLook.DOWN) - 0.5
end

return HeadLook
