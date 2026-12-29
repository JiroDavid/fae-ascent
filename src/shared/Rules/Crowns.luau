--!strict
-- which parts of a tree or bush hide the view, and how much of one has to go for a point of view that is in it or
-- looks through it. Crowns are single meshes of up to 110 studs that no ray can find (CanQuery is off), so
-- client/CrownFade measures them with this instead
local Crowns = {}

-- models that carry leaves and still have to stay whole: rocks with moss, vines on a wall, flowers at foot height. The
-- giants are hollow, people walk about on decks inside of their crowns
local WHOLE = {
	"rock",
	"vines",
	"cladding",
	"flora",
	"shroom",
	"giant",
	"pod",
	"lantern",
	"lilies",
	"stump",
	"log",
	"bridge",
	"column",
	"stone",
}
local LEAVES = { "leaf", "leaves", "vine", "pine", "needle", "fern", "fruit", "petal", "blossom" }
-- what lies flat on the ground (LOW) is never in the way
local TALLEST, LONG, WIDE, LOW = 125, 6, 3, 2.5

local function has(text: string, words: { string }): boolean
	for _, word in words do
		if string.find(text, word, 1, true) then
			return true
		end
	end
	return false
end

-- "leaf", "vine" (hangs far below the crown), "wood" (the mesh with trunk and branches) or nil, by the names of the
-- model and of the part
function Crowns.kind(model: string, part: string): string?
	local owner, name = string.lower(model), string.lower(part)
	if has(owner, WHOLE) then
		return nil
	elseif name == "vine" then
		return "vine"
	elseif has(name, LEAVES) or name == "ember" then
		return "leaf"
	elseif string.sub(name, 1, 4) == "bark" then
		return "wood"
	end
	return nil
end

-- big enough to smother a picture. What collides is a real trunk and pushes the camera instead
function Crowns.counts(x: number, y: number, z: number, collides: boolean): boolean
	if collides then
		return false
	end
	local size = { x, y, z }
	table.sort(size)
	return size[3] >= LONG and size[2] >= WIDE and y >= LOW and size[3] <= TALLEST
end

-- how deep a point is in a crown: 0 in the middle, 1 at the skin. x, y, z from its middle, half its half size. A box
-- with round corners, which fits a fir as well as an oak
function Crowns.depth(x: number, y: number, z: number, hx: number, hy: number, hz: number): number
	local a, b, c = (x / hx) ^ 2, (y / hy) ^ 2, (z / hz) ^ 2
	return math.sqrt(math.sqrt(a * a + b * b + c * c))
end

-- studs a crown counts as bigger, for the eye itself and for what it looks through
Crowns.EYE, Crowns.SIGHT = 3, 0.5

local function between(depth: number, full: number, none: number): number
	local t = math.clamp((none - depth) / (none - full), 0, 1)
	return t * t * (3 - 2 * t)
end

-- how much of it goes, 0 to 1. Nothing here jumps: it grows with the depth. For wood it is the depth in the leaves of
-- its tree: the branches are up there, and somebody who stands beside a trunk under the crown sees it whole. In the
-- crown the trunk stays as a shadow of itself, or what is left would look like a dead tree
Crowns.WOOD = 0.72
function Crowns.goal(kind: string, depth: number, eye: boolean): number
	if kind == "wood" then
		return Crowns.WOOD * between(depth, 0.7, 0.95)
	end
	-- four layers lie over each other, what is left of each adds up
	return (if eye then 1 else 0.88) * between(depth, 0.92, 1.12)
end

-- seconds from whole to gone, back again, and how long it waits before it comes back
Crowns.AWAY, Crowns.BACK, Crowns.WAIT = 0.18, 0.6, 0.3

-- the next step of a fade, 0 to 1
function Crowns.step(now: number, goal: number, dt: number): number
	return if goal > now then math.min(goal, now + dt / Crowns.AWAY) else math.max(goal, now - dt / Crowns.BACK)
end

-- the step as it is drawn, so both ends of a fade are soft
function Crowns.shown(now: number): number
	return now * now * (3 - 2 * now)
end

-- places along the way from the eye to something it has to see. The last studs do not count: whoever stands in a bush
-- stands in a bush
local LAST, STEP, MOST = 2.5, 2.5, 8
function Crowns.shares(far: number): { number }
	local out = {}
	local way = far - LAST
	if way <= 0 then
		return out
	end
	local count = math.clamp(math.ceil(way / STEP), 1, MOST)
	for i = 1, count do
		out[i] = way * i / count / far
	end
	return out
end

return Crowns
