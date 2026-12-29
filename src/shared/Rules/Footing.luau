--!strict
-- where a body on foot stops: it steps down four studs and up two, more than that is an edge like the shore. Measured over
-- a short way and not from frame to frame, or a steep cliff would be many small steps. No engine types
local Footing = {}

Footing.DOWN, Footing.UP = 4, 2
-- studs between two looks at the floor. Up is measured over one of them and down over two, so both ways the steepest
-- slope is about 58 degrees, and stairs are never one
Footing.SPAN = 1.25
-- a gap between two planks is no cliff: behind the drop it has to be deep as well
Footing.GAP = 0.6

-- how high a body this tall at the hips steps: a giant does not stop at a stone
function Footing.up(stand: number): number
	return math.max(Footing.UP, stand * 0.5)
end

-- height: of the floor so many studs ahead, 0 is where it stands
function Footing.edge(height: (number) -> number, up: number): boolean
	local span, here = Footing.SPAN, height(0)
	-- asked this way round, a height that is no number is an edge too
	if not (height(span) - here <= up) then
		return true
	end
	return not (here - height(2 * span) <= Footing.DOWN) and not (here - height(2 * span + Footing.GAP) <= Footing.DOWN)
end

-- how far it gets before an edge or water, at most distance, so that it could also have walked there.
-- look: floor and whether it is under water so many studs ahead, last is the floor of the look before
function Footing.clear(
	look: (at: number, last: number) -> (number, boolean),
	start: number,
	distance: number,
	up: number
): number
	local span = Footing.SPAN
	local before, last = start, start
	local at, count = 0, 0
	while at < distance do
		count += 1
		local far = math.min(count * span, distance)
		local y, wet = look(far, last)
		if wet then
			return at
		elseif not (y - last <= up) then
			return math.max(0, (count - 2) * span)
		elseif not (last - y <= Footing.DOWN and before - y <= Footing.DOWN) then
			local beyond = look(far + Footing.GAP, last)
			if not (last - beyond <= Footing.DOWN and before - beyond <= Footing.DOWN) then
				return math.max(0, (count - 3) * span)
			end
			y = last
		end
		at, before, last = far, last, y
	end
	return distance
end

return Footing
