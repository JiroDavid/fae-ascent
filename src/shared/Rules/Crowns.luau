--!strict
-- which parts of a tree or bush hide the view, and how much of one has to go for a point of view that is in it or
-- looks through it. Crowns are single meshes of up to 110 studs that no ray can find (CanQuery is off), so
-- client/CrownFade measures them with this instead
local Crowns = {}

-- a folder with this tag has leaves or big wood in it, at any depth and whenever it appears: whoever builds a zone tags
-- it. PLACES are whole folders of the workspace that are known by name as well
Crowns.TAG = "Leaves"
local PLACES = { "InfectedForest", "Redroot", "Warden", "BandCamps" }
function Crowns.whole(name: string): boolean
	return table.find(PLACES, name) ~= nil
end

-- cloth of the camps, by the names of the toll kit
local CLOTH = { ttent = true, tbanner = true }
-- what hangs thin in a piece of the forest kits
local HANGING = { "web", "strand", "drip" }
local FLESH = { bark = true, growth = true, flesh = true, crust = true }

-- a mesh of the Redroot or Warden kit is called <piece>_<set>_<what>: tent cloth and hanging roots go like leaves,
-- roots, trunks and planks are "thick"
local function kit(name: string): string?
	local set, what = string.match(name, "^[%a%d]+_(%a+)_([%w_]+)$")
	if set == "props" then
		return if what == "cloth" or what == "frays" then "leaf" elseif what == "wood" then "thick" else nil
	elseif not set or not FLESH[set] then
		return nil
	end
	for _, word in HANGING do
		if string.sub(what :: string, 1, #word) == word then
			return "leaf"
		end
	end
	return "thick"
end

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

-- "leaf", "vine" (hangs far below the crown), "wood" (the mesh with trunk and branches), "thick" (big wood that blocks by
-- itself, see CrownFade) or nil, by the names of the
-- model and of the part
function Crowns.kind(model: string, part: string): string?
	local owner, name = string.lower(model), string.lower(part)
	if has(owner, WHOLE) then
		return nil
	elseif name == "vine" then
		return "vine"
	elseif has(name, LEAVES) or name == "ember" or CLOTH[name] then
		return "leaf"
	elseif string.sub(name, 1, 4) == "bark" then
		return "wood"
	end
	return kit(name)
end

-- how much of big wood goes when it stands between the eye and somebody
Crowns.BIG = 0.8

-- big wood beside the lens goes further, there is nothing to see of it from there
Crowns.NEAR = 0.95
-- studs round the eye in which big wood is in the way
Crowns.PROBE = 3
-- the mesh box of a plank or root with no shape of its own is mostly air: only this share of it blocks
Crowns.CORE = 0.6
-- places ahead of the eye, to its sides and above: what hangs there fills the picture though nobody is behind it
Crowns.AHEAD, Crowns.ASIDE, Crowns.ABOVE = 8, 4, 2.5

-- studs between two straight pieces, a to b and c to d, each point {x, y, z}. A trunk is such a piece with a girth
function Crowns.gap(a: { number }, b: { number }, c: { number }, d: { number }): number
	local function dot(u: { number }, v: { number }): number
		return u[1] * v[1] + u[2] * v[2] + u[3] * v[3]
	end
	local u = { b[1] - a[1], b[2] - a[2], b[3] - a[3] }
	local v = { d[1] - c[1], d[2] - c[2], d[3] - c[3] }
	local w = { a[1] - c[1], a[2] - c[2], a[3] - c[3] }
	local uu, uv, vv, uw, vw = dot(u, u), dot(u, v), dot(v, v), dot(u, w), dot(v, w)
	local s, t = 0, 0
	local cross = uu * vv - uv * uv
	if cross > 1e-6 then
		s = math.clamp((uv * vw - vv * uw) / cross, 0, 1)
	end
	if vv > 1e-6 then
		t = math.clamp((uv * s + vw) / vv, 0, 1)
	end
	if uu > 1e-6 then
		s = math.clamp((uv * t - uw) / uu, 0, 1)
	end
	local x, y, z = w[1] + u[1] * s - v[1] * t, w[2] + u[2] * s - v[2] * t, w[3] + u[3] * s - v[3] * t
	return math.sqrt(x * x + y * y + z * z)
end

-- whether a point, seen from the middle of a box of these half sizes, is in it or within more of it
function Crowns.inBox(x: number, y: number, z: number, hx: number, hy: number, hz: number, more: number): boolean
	return math.abs(x) <= hx + more and math.abs(y) <= hy + more and math.abs(z) <= hz + more
end

-- bushes are knee to chest high and still fill the lens when it is right at them: the longest side, the middle one and
-- the height from which one counts
local BUSH_LONG, BUSH_WIDE, BUSH_LOW = 3.5, 2.5, 2
function Crowns.bush(model: string): boolean
	return string.find(string.lower(model), "bush", 1, true) ~= nil
end

-- big enough to smother a picture. What collides is a real trunk and pushes the camera instead
function Crowns.counts(x: number, y: number, z: number, collides: boolean, bush: boolean?): boolean
	if collides then
		return false
	end
	local size = { x, y, z }
	table.sort(size)
	local long, wide, low = LONG, WIDE, LOW
	if bush then
		long, wide, low = BUSH_LONG, BUSH_WIDE, BUSH_LOW
	end
	return size[3] >= long and size[2] >= wide and y >= low and size[3] <= TALLEST
end

-- how deep a point is in a crown: 0 in the middle, 1 at the skin. x, y, z from its middle, half its half size. A box
-- with round corners, which fits a fir as well as an oak
function Crowns.depth(x: number, y: number, z: number, hx: number, hy: number, hz: number): number
	local a, b, c = (x / hx) ^ 2, (y / hy) ^ 2, (z / hz) ^ 2
	return math.sqrt(math.sqrt(a * a + b * b + c * c))
end

-- studs a crown counts as bigger, for the eye itself and for what it looks through
Crowns.EYE, Crowns.SIGHT = 3, 1.2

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
