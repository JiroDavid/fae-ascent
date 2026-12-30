--!strict
-- crouching and crawling: how low, how fast, and which of the two the keys ask for. client/Low does it
local Low = {}

export type Stance = "crouch" | "crawl"
-- speed: studs a second. drop: how much lower the root is. top: studs above the ground his colliders reach. cycle: studs
-- one round of the clip is drawn for (art/combat/r6/races6/move_low.py). sink: how much further down he is seen from
export type Spec = { speed: number, drop: number, top: number, cycle: number, sink: number }

Low.SPECS = {
	crouch = { speed = 10, drop = 1, top = 3.8, cycle = 7, sink = 0.2 },
	crawl = { speed = 6, drop = 1.8, top = 2.1, cycle = 4.2, sink = 0.9 },
} :: { [string]: Spec }
-- how high he reaches on his feet, and what he steps over however low he is: a stair is one stud
Low.TOP, Low.STEP = 5, 1
-- seconds until a press is no tap any more
Low.HOLD = 0.22
-- stamina comes back this much faster
Low.REFILL = 1.25
-- studs a second the root goes down and up. Slower than falling, or the feet would leave the ground
local DOWN, UP = 10, 16

-- latched: a tap turned the crouch on. was: the same before this press, since: when it began. kept: the roll key has been
-- down since a roll
export type Keys = { latched: boolean, was: boolean, since: number?, kept: boolean }

function Low.keys(): Keys
	return { latched = false, was = false, since = nil, kept = false }
end

function Low.press(keys: Keys, now: number)
	keys.was, keys.latched, keys.since = keys.latched, true, now
end

-- a tap turns the crouch on or off, after a crawl he does what he did before it
function Low.release(keys: Keys, now: number)
	local since = keys.since
	if since then
		keys.latched = if now - since >= Low.HOLD then keys.was else not keys.was
		keys.since = nil
	end
end

function Low.clear(keys: Keys)
	keys.latched, keys.was, keys.since, keys.kept = false, false, nil, false
end

function Low.wants(keys: Keys, now: number): Stance?
	local since = keys.since
	if since and now - since >= Low.HOLD then
		return "crawl"
	end
	return if keys.latched or keys.kept then "crouch" else nil
end

function Low.top(stance: Stance?): number
	return if stance then Low.SPECS[stance].top else Low.TOP
end

-- what he can do of what he wants: down always, up only as far as there is room
function Low.settle(is: Stance?, want: Stance?, fits: (number) -> boolean): Stance?
	if Low.top(want) <= Low.top(is) or fits(Low.top(want)) then
		return want
	end
	return if is == "crawl" and want == nil and fits(Low.top("crouch")) then "crouch" else is
end

-- the drop of the root one step later
function Low.drop(drop: number, stance: Stance?, dt: number): number
	local goal = if stance then Low.SPECS[stance].drop else 0
	return if drop < goal then math.min(goal, drop + DOWN * dt) else math.max(goal, drop - UP * dt)
end

-- the way he crawls: how far his body turns to the left for it, and whether he goes backwards. x and z as he sees them.
-- back: whether he did a moment ago, so nothing flickers when he goes straight to the side
function Low.heading(x: number, z: number, back: boolean): (number, boolean)
	local angle = math.atan2(-x, -z)
	local behind = math.abs(angle) > math.rad(if back then 80 else 100)
	if behind then
		angle -= (if angle < 0 then -1 else 1) * math.pi
	end
	return angle, behind
end

return Low
