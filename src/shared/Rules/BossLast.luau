--!strict
-- where the lens stands while a boss dies: at the side of the line between its body and the player, a little higher, far
-- enough off that both are in the picture and neither stands before the other. client/BossScene tries the places in this
-- order until one has no wall before it. No engine types; x and z are the ground, y is up
local BossLast = {}

export type Spot = { x: number, z: number }
export type Scene = {
	body: Spot,
	-- the ground it lies on
	floor: number,
	high: number,
	wide: number,
	player: Spot,
	-- where the lens is now: of two good sides the nearer one is taken
	lens: Spot,
	fov: number,
	aspect: number,
	-- who else stands around
	others: { Spot }?,
	-- it sits before a wall: the way it looks, and how far before its middle the lens has to stay
	hall: { x: number, z: number, past: number }?,
}
export type Place = {
	x: number,
	y: number,
	z: number,
	-- what it looks at while the body still stands, and when it lies
	look: { x: number, y: number, z: number },
	low: number,
	-- degrees off the line from the body to the player, and how bad it is
	side: number,
	cost: number,
}

-- in and out, out for a hand on the mouse, and the time after which whoever walks or strikes has the view back
BossLast.EASE, BossLast.BACK, BossLast.HOLDS = 0.5, 0.25, 0.8
-- the mouse rests for this long before the view goes, and there is something left to see for this long
BossLast.RESTS, BossLast.WORTH = 0.2, 1.2
local SIDES = { 50, 65, 80, 95, 110, 125, 140 }
-- where the best distance has a wall, a nearer one shows less but shows it
local NEARER = { 1, 0.8, 0.62 }
local MAN, MAN_HIGH = 1.2, 5.5
-- the part of half a picture that is used, and the height of the lens by its distance
local FILLS, RISE = 0.84, 0.36

-- a body falls over to one side, so it is as wide as it was high, nearly
function BossLast.reach(high: number, wide: number): number
	return math.max(wide / 2, high * 0.4)
end

-- the share of the round thing `a` that `b` hides from the lens
local function hides(lens: Spot, a: Spot, ra: number, b: Spot, rb: number): number
	local ax, az, bx, bz = a.x - lens.x, a.z - lens.z, b.x - lens.x, b.z - lens.z
	local da, db = math.sqrt(ax * ax + az * az), math.sqrt(bx * bx + bz * bz)
	if db >= da or da < 0.1 or db < 0.1 then
		return 0
	end
	local off = math.abs(math.atan2(ax * bz - az * bx, ax * bx + az * bz))
	local ha, hb = math.asin(math.min(ra / da, 1)), math.asin(math.min(rb / db, 1))
	return math.clamp((math.min(ha, off + hb) - math.max(-ha, off - hb)) / (2 * ha), 0, 1)
end

-- how much of the body is behind the player or somebody else, and how much of the player behind the body
function BossLast.hidden(scene: Scene, lens: Spot): (number, number)
	local reach = BossLast.reach(scene.high, scene.wide)
	-- nobody hides more of a giant than he is high
	local tall = math.min(1, MAN_HIGH / math.max(scene.high * 0.5, 0.1))
	local body = hides(lens, scene.body, reach, scene.player, MAN)
	for _, other in scene.others or {} do
		body = math.max(body, hides(lens, scene.body, reach, other, MAN))
	end
	return body * tall, hides(lens, scene.player, MAN, scene.body, reach)
end

-- the furthest thing out of the middle of the picture, 1 is its edge. y: the height the lens looks at
function BossLast.fills(scene: Scene, place: Place, y: number): number
	local fx, fy, fz = place.look.x - place.x, y - place.y, place.look.z - place.z
	local flat = math.sqrt(fx * fx + fz * fz)
	local far = math.sqrt(flat * flat + fy * fy)
	local rx, rz = -fz / flat, fx / flat
	local up = math.tan(math.rad(scene.fov) / 2)
	local most = 0
	local function see(at: Spot, radius: number, high: number)
		for _, side in { -radius, radius } do
			for _, h in { 0, high } do
				local dx, dy, dz = at.x - place.x, scene.floor + h - place.y, at.z - place.z
				local deep = (dx * fx + dy * fy + dz * fz) / far
				if deep < 0.5 then
					most = math.huge
					return
				end
				local across = dx * rx + dz * rz + side
				local over = (dy * flat - (dx * fx + dz * fz) / flat * fy) / far
				most = math.max(most, math.abs(across) / deep / (up * scene.aspect), math.abs(over) / deep / up)
			end
		end
	end
	see(scene.body, BossLast.reach(scene.high, scene.wide), scene.high)
	see(scene.player, MAN, MAN_HIGH)
	return most
end

-- where something round is in the picture that is seen from a place looking at y: shares of its width and height, from
-- the left and from above. nil when it is behind the lens. low and high: over the ground of the world
function BossLast.box(
	place: Place,
	y: number,
	fov: number,
	aspect: number,
	at: Spot,
	radius: number,
	low: number,
	high: number
): (number?, number, number, number)
	local fx, fy, fz = place.look.x - place.x, y - place.y, place.look.z - place.z
	local flat = math.max(math.sqrt(fx * fx + fz * fz), 1e-3)
	local far = math.sqrt(flat * flat + fy * fy)
	local up = math.tan(math.rad(fov) / 2)
	local dx, dz = at.x - place.x, at.z - place.z
	local along, across = (dx * fx + dz * fz) / flat, (dz * fx - dx * fz) / flat
	local left, top, right, bottom = math.huge, math.huge, -math.huge, -math.huge
	for _, h in { low, high } do
		local dy = h - place.y
		local deep = (along * flat + dy * fy) / far
		if deep < 0.5 then
			return nil, 0, 0, 0
		end
		local over = (dy * flat - along * fy) / far / deep / up
		top, bottom = math.min(top, 0.5 - over / 2), math.max(bottom, 0.5 - over / 2)
		for _, side in { -radius, radius } do
			local x = 0.5 + (across + side) / deep / (up * aspect) / 2
			left, right = math.min(left, x), math.max(right, x)
		end
	end
	return left, top, right, bottom
end

-- all the places, the best one first
function BossLast.places(scene: Scene): { Place }
	local body, man = scene.body, scene.player
	local reach = BossLast.reach(scene.high, scene.wide)
	local ux, uz = man.x - body.x, man.z - body.z
	local away = math.sqrt(ux * ux + uz * uz)
	if away < 0.5 then
		-- he stands in it: the line is the one he is seen along
		ux, uz = scene.lens.x - body.x, scene.lens.z - body.z
	end
	local long = math.sqrt(ux * ux + uz * uz)
	if long < 0.1 then
		ux, uz, long = 0, 1, 1
	end
	ux, uz = ux / long, uz / long
	-- the middle of all there is to see along that line
	local from, to = math.min(-reach, away - MAN), math.max(reach, away + MAN)
	local middle = (from + to) / 2
	local mx, mz = body.x + ux * middle, body.z + uz * middle
	local lx, lz = scene.lens.x - mx, scene.lens.z - mz
	local present = math.deg(math.atan2(ux * lz - uz * lx, ux * lx + uz * lz))
	local tall = math.max(scene.high, MAN_HIGH)
	local out: { Place } = {}
	for _, degrees in SIDES do
		for _, sign in { 1, -1 } do
			local side = degrees * sign
			local a = math.rad(side)
			local wx, wz = ux * math.cos(a) - uz * math.sin(a), ux * math.sin(a) + uz * math.cos(a)
			local function put(far: number): Place
				return {
					x = mx + wx * far,
					y = scene.floor + math.max(far * RISE, 3.4),
					z = mz + wz * far,
					look = { x = mx, y = scene.floor + tall * 0.42, z = mz },
					low = scene.floor + tall * 0.3,
					side = side,
					cost = 0,
				}
			end
			local far = 8
			while far < 160 do
				local place = put(far)
				if
					BossLast.fills(scene, place, place.look.y) <= FILLS
					and BossLast.fills(scene, place, place.low) <= FILLS + 0.1
				then
					break
				end
				far *= 1.06
			end
			for step, share in NEARER do
				local place = put(far * share)
				local hall = scene.hall
				if hall then
					local before = (place.x - body.x) * hall.x + (place.z - body.z) * hall.z
					if before < hall.past then
						continue
					end
				end
				local covered, lost = BossLast.hidden(scene, place)
				local turn = math.abs((side - present + 180) % 360 - 180)
				place.cost = covered * 400 + lost * 80 + turn * 0.4 + (step - 1) * 60
				table.insert(out, place)
			end
		end
	end
	table.sort(out, function(a, b)
		return a.cost < b.cost
	end)
	return out
end

-- may the view go there now. rest: seconds since the hand turned the view, left: seconds until the body is gone,
-- busy: a finisher or another film has the picture, acts: he walks or strikes, tries: how often it has gone already
function BossLast.goes(rest: number, left: number, busy: boolean, acts: boolean, tries: number): boolean
	if busy or rest < BossLast.RESTS or left < BossLast.WORTH then
		return false
	end
	-- the first time also in the middle of a step, once more only for somebody who stands
	return tries == 0 or (tries == 1 and not acts)
end

-- "hand": he turned the view himself, it is his at once. "acts": he goes on fighting
function BossLast.ends(t: number, rest: number, acts: boolean): string?
	if rest < t then
		return "hand"
	elseif acts and t > BossLast.HOLDS then
		return "acts"
	end
	return nil
end

return BossLast
