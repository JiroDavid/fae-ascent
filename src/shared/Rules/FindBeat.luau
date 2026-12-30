--!strict
-- the moment a rare weapon is found (client/FindReveal): every time and size of it, and when the weapon leaves the body
-- for its finder. Seconds from the kill, studs
export type Beat = {
	-- nothing moves yet
	hold: number,
	-- the ring on the ground
	ring: number,
	rise: number,
	-- floating at least this long before anything may take it away
	settle: number,
	-- when the card is asked for
	card: number,
	-- it comes by itself, unless a fight holds the card back
	auto: number,
	most: number,
	fly: number,
	glint: number,
	height: number,
	column: number,
	wide: number,
	dust: number,
}

local FindBeat = {}

FindBeat.NEAR = 8
-- it rises at least this far from its finder and this much aside, so that he never stands in front of it
FindBeat.CLEAR, FindBeat.SIDE = 4.5, 2.5
-- uploads of art/fx_textures_find.py (column: fx_find_column_beam.png). 0: the old smoke picture stands in
FindBeat.TEXTURES = { column = 75915738954268, ring = 96118598251414 }

FindBeat.FULL = {
	hold = 0.25,
	ring = 0.6,
	rise = 1.3,
	settle = 1.2,
	card = 2.2,
	auto = 6,
	most = 20,
	fly = 0.45,
	glint = 0.4,
	height = 4.6,
	column = 12,
	wide = 3,
	dust = 18,
} :: Beat

-- a rank up and a boss's trophy
FindBeat.SMALL = {
	hold = 0.15,
	ring = 0.4,
	rise = 0.8,
	settle = 0.6,
	card = 1.2,
	auto = 3.5,
	most = 20,
	fly = 0.35,
	glint = 0.3,
	height = 4,
	column = 8,
	wide = 2,
	dust = 8,
} :: Beat

-- how far up it is, 0 to 1, quick at first and slow at the top
function FindBeat.rise(beat: Beat, age: number): number
	local t = math.clamp((age - beat.hold) / beat.rise, 0, 1)
	return 1 - (1 - t) ^ 3
end

function FindBeat.ready(beat: Beat, age: number): boolean
	return age >= beat.hold + beat.rise + beat.settle
end

-- came: the finder walked up to it. card: its card is on the screen. held: a fight keeps the card back
function FindBeat.flies(beat: Beat, age: number, came: boolean, card: boolean, held: boolean): boolean
	if age >= beat.most then
		return true
	end
	return FindBeat.ready(beat, age) and (came or card or (age >= beat.auto and not held))
end

-- the flight: the share of the way, faster all the time, and the share of the arc's height above the straight line
function FindBeat.arc(t: number): (number, number)
	t = math.clamp(t, 0, 1)
	return t ^ 2.4, 4 * t * (1 - t)
end

-- where it goes up, on the ground plane. From the body (bx, bz) out to at least CLEAR from the finder (px, pz), along
-- the line from him to it, then aside to the half of the view he is not in. right: the camera's, flat and of length 1
function FindBeat.spot(px: number, pz: number, bx: number, bz: number, rx: number, rz: number): (number, number)
	local dx, dz = bx - px, bz - pz
	local far = math.sqrt(dx * dx + dz * dz)
	local out = math.max(far, FindBeat.CLEAR)
	if far < 0.1 then
		-- on top of it: ahead in the view
		dx, dz, far = rz, -rx, 1
	end
	local x, z = px + dx / far * out, pz + dz / far * out
	local side = if (x - px) * rx + (z - pz) * rz >= 0 then FindBeat.SIDE else -FindBeat.SIDE
	return x + rx * side, z + rz * side
end

return FindBeat
