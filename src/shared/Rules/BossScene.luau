--!strict
-- what a boss fight does to the player's picture, without the engine: how the camera frames it, when the entrance is
-- skipped, how hard a blow stops and how slowly it dies. client/BossScene.client.luau draws it
local BossScene = {}

export type Beat = "entrance" | "break" | "death"

-- what a state of the boss means for the picture. react is "wake" on the roar that wakes it
function BossScene.beat(state: string, react: string?): Beat?
	if state == "roar" and react == "wake" then
		return "entrance"
	elseif state == "kneel" or (state == "stagger" and react == nil) then
		return "break"
	elseif state == "dead" then
		return "death"
	end
	return nil
end

-- studs further back and higher than the chosen zoom, by how tall it is and how far away it stands
function BossScene.frame(height: number, away: number): (number, number)
	local back = math.clamp((height - 5) * 0.8 + 1, 1, 8) + math.clamp((away - 14) * 0.08, 0, 2)
	local up = math.clamp((height - 5) * 0.2 + 1, 1, 2.4)
	return back, up
end

-- studs the lens stands beside his back in a boss fight. The further back, the more it takes until the boss stands beside
-- him in the picture and not behind him. aspect: width of the screen by its height, a narrow one has less room
function BossScene.shoulder(distance: number, aspect: number): number
	local room = math.clamp(aspect / 1.6, 0.5, 1)
	return math.max(math.clamp(distance * 0.3, 2.2, 5.5) * room, 2.2)
end

-- the share of the way from his head to the lens at which nothing of the boss is around the lens. was: the one of the
-- last frame, so that it stays on its side of a body and does not jump through it. blocked says whether a share is not free
BossScene.NEAREST, BossScene.FARTHEST = 0.35, 1.4
function BossScene.keep(was: number, blocked: (number) -> boolean): number
	if not blocked(1) then
		return 1
	end
	local from = math.clamp(was, BossScene.NEAREST, BossScene.FARTHEST)
	for i = 0, 21 do
		local step = i * 0.05
		for _, share in { from - step, from + step } do
			if share >= BossScene.NEAREST and share <= BossScene.FARTHEST and not blocked(share) then
				return share
			end
		end
	end
	return BossScene.NEAREST
end

-- a body larger than this, in studs as it is posed, is a giant: its hit flash is local and the camera makes room
BossScene.GIANT = 9
local HUGE = 22
-- for a giant: times the chosen camera distance, studs higher and degrees looked further up. All of it by how large it
-- is, and the last two by how close you stand
function BossScene.giant(height: number, width: number, away: number): (number, number, number)
	local size = math.max(height, width * 0.8)
	local much = math.clamp((size - BossScene.GIANT) / (HUGE - BossScene.GIANT), 0, 1)
	local near = math.clamp(1 - (away - size) / (2 * size), 0, 1)
	return 1 + 1.1 * much * (0.6 + 0.4 * near), 3 * much, 8 * much * near
end

-- a giant that sits against a wall is always seen from the hall: this far back at least, and this much higher, so the
-- marks on the floor lie under the lens and not along it
BossScene.HALL = { back = 21, up = 4.5 }
-- and never from steeper above than this: from right over the player's head one sees no giant. along and high: how far
-- the lens is behind his head and over it. Returns the same distance, no steeper
local STEEP = math.rad(38)
function BossScene.lower(along: number, high: number): (number, number)
	local far = math.sqrt(along * along + high * high)
	if high <= far * math.sin(STEEP) then
		return along, high
	end
	return far * math.cos(STEEP), far * math.sin(STEEP)
end

-- degrees left at the upper and lower edge of the picture
local EDGES = 5
-- how far the picture is turned up (more than 0) or down so that both the head of the giant and the player are in it.
-- above and below: degrees over the horizon at which the lens has them, pitch: where it looks, half: half its field.
-- Turning about the lens leaves its place and the aim alone
function BossScene.both(above: number, below: number, pitch: number, half: number): number
	local room = half - EDGES
	local least, most = above - room, below + room
	if least > most then
		return (least + most) / 2 - pitch
	end
	return math.clamp(pitch, least, most) - pitch
end

-- while a blow of it is coming and the mouse rests, the view comes round to it at once. It never pulls against a mouse
-- that moves
local WAITS, NEAR, QUICK = 0.2, math.rad(30), 7
function BossScene.face(off: number, rest: number, dt: number): number
	local far = math.abs(off)
	if rest < WAITS or far <= NEAR then
		return 0
	end
	return math.sign(off) * (far - NEAR + 0.02) * (1 - math.exp(-dt * QUICK))
end

-- with the look at rest the view follows it, slowly and only while it is at the side. Somebody who turned away from it
-- meant to, so the view never swings round behind him
local REST, EDGE, BEHIND, TURN = 1.5, math.rad(38), math.rad(100), math.rad(22)
function BossScene.drift(off: number, rest: number, dt: number): number
	local far = math.abs(off)
	if rest < REST or far <= EDGE or far > BEHIND then
		return 0
	end
	return math.sign(off) * math.min(far - EDGE, TURN * dt)
end

-- the entrance: when in its waking the view goes to it and for how long. It is over before it can strike, and the end
-- of the waking is the strongest part (the salute, the drawn blade)
function BossScene.window(wake: number): (number, number)
	local last = math.max(wake - 0.15, 1.2)
	local hold = math.clamp(wake - 0.5, 1.2, 4.8)
	return math.max(last - hold, 0), math.min(hold, last)
end

-- studs from it at which its height fills this share of the picture. A wide one is measured by its width
local FILLS = 0.6
function BossScene.distance(height: number, width: number, fov: number): number
	local span = math.max(height, width * 0.6)
	return math.max(span / (2 * math.tan(math.rad(fov) / 2) * FILLS), width / 2 + 4)
end

-- the slow way round it, x from 0 to 1: radians off its front and the share of the distance, a push in
local ARC = math.rad(12)
function BossScene.orbit(x: number): (number, number)
	x = math.clamp(x, 0, 1)
	local e = x * x * (3 - 2 * x)
	return ARC * (e - 0.5), 1.1 - 0.15 * e
end

-- walking in wakes it, so walking on is no wish to skip until this long into the view
local GRACE = 2.5
-- t: seconds since it began. walked: he has been moving without a pause since then. turned: degrees he changed his way
function BossScene.skip(t: number, moving: boolean, walked: boolean, turned: number, acting: boolean): boolean
	if acting then
		return true
	elseif not moving then
		return false
	end
	return not walked or turned > 45 or t > GRACE
end

-- seconds a blow of a boss holds both bodies still
function BossScene.stop(heavy: boolean): number
	return if heavy then 8 / 60 else 4 / 60
end

-- its death starts with half a second at a third of the pace
local SLOW, RATE = 0.5, 0.35
function BossScene.slow(since: number): number
	if since <= 0 then
		return since
	elseif since < SLOW then
		return since * RATE
	end
	return since - SLOW * (1 - RATE)
end

-- how far it is into its death, which runs once. since: seconds since it died. held: nil when no finisher ended it, true
-- while one holds its body, and then the seconds since that let go
function BossScene.dying(since: number, held: (boolean | number)?): number
	if type(held) == "number" then
		return math.max(held, 0)
	end
	return if held then 0 else BossScene.slow(since)
end

return BossScene
