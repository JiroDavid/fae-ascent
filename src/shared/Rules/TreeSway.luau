--!strict
-- tree sway (src/client/TreeSway.client.luau): the leaf layers of nearby Elderwood trees lean a fraction of a degree in
-- the wind about a point on the trunk at the bottom of the crown. Every layer of one tree takes the same turn, so the
-- crown moves as one piece; trunks, colliders and far trees never move. Pure numbers here so Lune can test them.
local TreeSway = {}

-- full sway inside INNER studs of the camera, none past OUTER; the amplitude eases between, so a tree that leaves the
-- ring has already come to rest
TreeSway.INNER = 120
TreeSway.OUTER = 150
-- most trees moved at once, nearest first
TreeSway.BUDGET = 80
-- the amplitude follows its distance target at this many units a second (full to rest in about 1.5 s)
TreeSway.EASE = 0.7
-- how far the top of a crown travels at full sway, in studs, and the lean that allows, clamped to these degrees
TreeSway.REACH = 0.45
TreeSway.MIN_DEG = 0.4
TreeSway.MAX_DEG = 1.2
-- the slow swing (Hz range across trees) and the share of the side-to-side swing
TreeSway.MIN_HZ = 0.15
TreeSway.MAX_HZ = 0.35
TreeSway.CROSS = 0.3

-- ground cell size in studs for finding the trees near the camera; a tree goes in by its model pivot
TreeSway.CELL = 64

function TreeSway.key(x: number, z: number): number
	local cx, cz = math.floor(x / TreeSway.CELL), math.floor(z / TreeSway.CELL)
	return (cx + 32768) * 65536 + (cz + 32768)
end

-- a stable 0-1 number from a tree's ground position, so every tree keeps its own phase and speed
function TreeSway.hash(x: number, z: number): number
	local h = math.sin(math.floor(x) * 12.9898 + math.floor(z) * 78.233) * 43758.5453
	return h - math.floor(h)
end

-- the amplitude a tree at distance d heads for: 1 inside INNER, 0 past OUTER, a straight ramp between
function TreeSway.target(d: number): number
	if d <= TreeSway.INNER then
		return 1
	elseif d >= TreeSway.OUTER then
		return 0
	end
	return (TreeSway.OUTER - d) / (TreeSway.OUTER - TreeSway.INNER)
end

-- one frame of easing toward the target, never past it
function TreeSway.ease(amp: number, goal: number, dt: number): number
	local step = TreeSway.EASE * dt
	if amp < goal then
		return math.min(goal, amp + step)
	end
	return math.max(goal, amp - step)
end

-- the full lean in radians for a crown of this height above its turning point
function TreeSway.lean(height: number): number
	local deg = math.deg(TreeSway.REACH / math.max(height, 1))
	return math.rad(math.clamp(deg, TreeSway.MIN_DEG, TreeSway.MAX_DEG))
end

-- the swing frequency (Hz) for a tree's hash
function TreeSway.hz(seed: number): number
	return TreeSway.MIN_HZ + (TreeSway.MAX_HZ - TreeSway.MIN_HZ) * seed
end

-- the two lean angles (radians) at time t: along the wind (about the axis across it) and across the wind. gust 0-1
-- scales the swing between 60 and 100 percent. Both swing round zero, so the crown's average place is its own.
function TreeSway.angles(t: number, seed: number, lean: number, amp: number, gust: number): (number, number)
	if amp <= 0 then
		return 0, 0
	end
	local w = 2 * math.pi * TreeSway.hz(seed)
	local phase = seed * 2 * math.pi
	local size = lean * amp * (0.6 + 0.4 * math.clamp(gust, 0, 1))
	local along = (0.8 * math.sin(w * t + phase) + 0.2 * math.sin(2.3 * w * t + phase * 1.7)) * size
	local across = math.sin(0.7 * w * t + phase * 2.3) * size * TreeSway.CROSS
	return along, across
end

-- the gust level 0-1 from the wind speed (studs a second, workspace.GlobalWind) and a slow wave, so calm air still
-- moves the trees a little and a strong wind the most
function TreeSway.gust(t: number, speed: number): number
	local wave = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 23) * math.sin(t * 2 * math.pi / 9.7)
	local wind = math.clamp(speed / 30, 0, 1)
	return math.clamp(0.35 * wave + 0.65 * wind + 0.25, 0, 1)
end

-- the Studio override (workspace attribute TreeSwayOverride) against the preset: a number 0 is off, any other number
-- on; anything else leaves the preset
function TreeSway.enabled(preset: boolean, override: unknown): boolean
	if type(override) == "number" then
		return override ~= 0
	end
	return preset
end

return TreeSway
