--!strict
-- Dwarven building archetypes for the Forge, built from plain parts (no uploads). Every builder works in a local
-- frame: origin at the footprint centre on the floor, +Z towards the street, the front wall plane at z = d/2.
-- Rooms behind a door are hollow: 8 x 11 doorway, ceiling 14 or more, so any avatar size can walk in.
local DwarfKit = {}

local UP = Vector3.yAxis

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

-- dark volcanic stone, blackened and aged metal; bright metal and amber glow stay small
local C = {
	stone = rgb(104, 94, 86),
	stoneCool = rgb(84, 80, 78),
	stoneLight = rgb(130, 120, 108),
	basalt = rgb(44, 41, 43),
	basaltMid = rgb(60, 56, 56),
	iron = rgb(38, 36, 38),
	bronze = rgb(104, 76, 46),
	copper = rgb(102, 58, 38),
	gold = rgb(176, 132, 62),
	glow = rgb(255, 138, 48),
	ember = rgb(255, 92, 34),
	coal = rgb(96, 34, 18),
	cloth = rgb(96, 30, 26),
	hornBone = rgb(112, 98, 82),
	dragon = rgb(68, 34, 28),
}
DwarfKit.C = C

-- charcoal slate, blackened iron, dark bronze, deep red tile, ember rust tile; the warm three keep the town
-- from reading as grey boxes from the air
local ROOFS = {
	{ rgb(50, 48, 50), Enum.Material.Slate },
	{ rgb(58, 56, 58), Enum.Material.DiamondPlate },
	{ rgb(86, 64, 42), Enum.Material.Metal },
	{ rgb(92, 44, 34), Enum.Material.Slate },
	{ rgb(98, 58, 38), Enum.Material.Slate },
}
DwarfKit.ROOFS = ROOFS

local STONE = Enum.Material.Slate
local ROCK = Enum.Material.Basalt
local METAL = Enum.Material.Metal
local NEON = Enum.Material.Neon

local T = 2 -- wall thickness
local S = 1.2 -- batter skirt
local DOOR_W = 12
local DOOR_H = 12

export type Ctx = {
	cf: CFrame,
	parent: Instance,
	rng: Random,
	n: number,
	roof: { any },
	stacks: { Vector3 },
	fires: { Vector3 },
	inside: Vector3?,
	lantern: Vector3?,
	room: { number }?,
	doorTop: number?,
	deck: { number }?,
}

local function mk(
	c: Ctx,
	class: string,
	name: string,
	cf: CFrame,
	size: Vector3,
	colour: Color3,
	mat: Enum.Material,
	solid: boolean
): BasePart
	local p = Instance.new(class) :: BasePart
	p.Name = name
	p.Anchored = true
	p.CanTouch = false
	p.CanCollide = solid
	p.CanQuery = solid
	p.Material = mat
	p.Color = colour
	p.Size = size
	p.CFrame = c.cf * cf
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if not solid and size.Magnitude < 6 then
		p.CastShadow = false
	end
	p.Parent = c.parent
	c.n += 1
	return p
end

local function box(
	c: Ctx,
	name: string,
	pos: Vector3,
	size: Vector3,
	colour: Color3,
	mat: Enum.Material,
	solid: boolean,
	rot: CFrame?
): BasePart
	return mk(c, "Part", name, CFrame.new(pos) * (rot or CFrame.identity), size, colour, mat, solid)
end

-- a wedge whose low edge points along `out` (horizontal unit vector in the local frame)
local function wedge(
	c: Ctx,
	name: string,
	pos: Vector3,
	out: Vector3,
	size: Vector3,
	colour: Color3,
	mat: Enum.Material,
	solid: boolean
): BasePart
	return mk(c, "WedgePart", name, CFrame.lookAt(pos, pos + out), size, colour, mat, solid)
end

-- corner wedge with its apex towards (ax, az) signs
local function corner(
	c: Ctx,
	name: string,
	pos: Vector3,
	ax: number,
	az: number,
	size: Vector3,
	colour: Color3,
	mat: Enum.Material,
	solid: boolean
): BasePart
	local yaw = 0
	for k = 0, 3 do
		local v = CFrame.Angles(0, k * math.pi / 2, 0):VectorToWorldSpace(Vector3.new(1, 0, -1))
		if math.sign(v.X) == ax and math.sign(v.Z) == az then
			yaw = k * math.pi / 2
			break
		end
	end
	return mk(c, "CornerWedgePart", name, CFrame.new(pos) * CFrame.Angles(0, yaw, 0), size, colour, mat, solid)
end

local function cyl(
	c: Ctx,
	name: string,
	pos: Vector3,
	dia: number,
	h: number,
	colour: Color3,
	mat: Enum.Material,
	solid: boolean
): BasePart
	local p = mk(
		c,
		"Part",
		name,
		CFrame.new(pos) * CFrame.Angles(0, 0, math.pi / 2),
		Vector3.new(h, dia, dia),
		colour,
		mat,
		solid
	);
	(p :: Part).Shape = Enum.PartType.Cylinder
	return p
end

local function ball(
	c: Ctx,
	name: string,
	pos: Vector3,
	dia: number,
	colour: Color3,
	mat: Enum.Material,
	solid: boolean
): BasePart
	local p = mk(c, "Part", name, CFrame.new(pos), Vector3.one * dia, colour, mat, solid);
	(p :: Part).Shape = Enum.PartType.Ball
	return p
end

-- a bar from a to b, square or round
local function bar(
	c: Ctx,
	name: string,
	a: Vector3,
	b: Vector3,
	th: number,
	colour: Color3,
	mat: Enum.Material,
	round: boolean?
): BasePart
	local mid = (a + b) / 2
	local len = (b - a).Magnitude
	local cf = CFrame.lookAt(mid, b, if math.abs((b - a).Unit.Y) > 0.99 then Vector3.xAxis else UP)
		* CFrame.Angles(0, math.pi / 2, 0)
	local p = mk(c, "Part", name, cf, Vector3.new(len, th, th), colour, mat, false)
	if round then
		(p :: Part).Shape = Enum.PartType.Cylinder
	end
	return p
end

-- the plinth: solid from the lowest ground up to the floor, a little proud of the walls
local function plinth(c: Ctx, x0: number, z0: number, w: number, d: number, gy: number)
	local hgt = math.max(1, -gy)
	box(c, "Floor", Vector3.new(x0, -hgt / 2, z0), Vector3.new(w, hgt, d), C.basalt, ROCK, true)
end

-- sloping skirt against the outside of a wall run from a to b (local XZ), `out` the outward normal
local function batter(
	c: Ctx,
	ax: number,
	az: number,
	bx: number,
	bz: number,
	out: Vector3,
	hb: number,
	deep: number,
	colour: Color3?
)
	local len = math.abs(bx - ax) + math.abs(bz - az)
	if len < 0.5 then
		return
	end
	local mid = Vector3.new((ax + bx) / 2, hb / 2, (az + bz) / 2) + out * (deep / 2)
	wedge(c, "Batter", mid, out, Vector3.new(len, hb, deep), colour or C.basaltMid, STONE, true)
end

-- string course round a rectangle at height y; with doorX, a course below the door head stops at the
-- door surround instead of crossing the opening
local function band(
	c: Ctx,
	x0: number,
	z0: number,
	w: number,
	d: number,
	y: number,
	hgt: number,
	proud: number,
	colour: Color3,
	mat: Enum.Material,
	noBack: boolean?,
	doorX: number?
)
	local W = w + 2 * proud
	local zf = z0 + d / 2 + proud / 2
	if doorX and y - hgt / 2 < DOOR_H + 1.2 then
		local xl, xr = x0 - W / 2, x0 + W / 2
		local a, b = doorX - DOOR_W / 2 - 1.8, doorX + DOOR_W / 2 + 1.8
		if a - xl > 0.5 then
			box(c, "Band", Vector3.new((xl + a) / 2, y, zf), Vector3.new(a - xl, hgt, proud), colour, mat, false)
		end
		if xr - b > 0.5 then
			box(c, "Band", Vector3.new((b + xr) / 2, y, zf), Vector3.new(xr - b, hgt, proud), colour, mat, false)
		end
	else
		box(c, "Band", Vector3.new(x0, y, zf), Vector3.new(W, hgt, proud), colour, mat, false)
	end
	if not noBack then
		box(c, "Band", Vector3.new(x0, y, z0 - d / 2 - proud / 2), Vector3.new(W, hgt, proud), colour, mat, false)
	end
	box(c, "Band", Vector3.new(x0 - w / 2 - proud / 2, y, z0), Vector3.new(proud, hgt, d), colour, mat, false)
	box(c, "Band", Vector3.new(x0 + w / 2 + proud / 2, y, z0), Vector3.new(proud, hgt, d), colour, mat, false)
end

-- ashlar coursing: thin dark joints every 3.4 studs so the walls read as big laid blocks; house backs face the
-- rock or the next house, so they go without unless the block stands free (towers)
local function courses(
	c: Ctx,
	x0: number,
	z0: number,
	w: number,
	d: number,
	y0: number,
	y1: number,
	doorX: number?,
	allRound: boolean?
)
	local y = y0 + 3.4
	while y < y1 - 1 do
		band(c, x0, z0, w, d, y, 0.3, 0.08, C.basalt, ROCK, not allRound, doorX)
		y += 3.4
	end
end

-- a sword in relief: blade running up into the grip, a crossguard and a glowing rune pommel.
-- `at` is the sword's centre with +Y along the blade towards the hilt and +Z out of the wall
local function swordRelief(c: Ctx, at: CFrame, len: number, colour: Color3?)
	local col = colour or C.gold
	local bw = math.max(0.3, len * 0.07)
	mk(c, "Part", "Sword", at * CFrame.new(0, -0.06 * len, 0), Vector3.new(bw, len * 0.86, 0.2), col, METAL, false)
	mk(
		c,
		"Part",
		"SwordGuard",
		at * CFrame.new(0, 0.2 * len, 0.04),
		Vector3.new(len * 0.34, math.max(0.3, len * 0.08), 0.28),
		col,
		METAL,
		false
	)
	mk(
		c,
		"Part",
		"Rune",
		at * CFrame.new(0, 0.42 * len, 0.06) * CFrame.Angles(0, 0, math.rad(45)),
		Vector3.new(len * 0.11, len * 0.11, 0.2),
		C.glow,
		NEON,
		false
	)
end

-- a horn in two tapering wedges: a thick root swept out along `out`, then a tip curling up
local function horn(c: Ctx, a: Vector3, out: Vector3, k: number)
	local F = CFrame.lookAt(a, a + out)
	local l1, l2 = 2.4 * k, 1.8 * k
	local seg1 = F * CFrame.Angles(math.rad(24), 0, 0)
	mk(
		c,
		"WedgePart",
		"Horn",
		seg1 * CFrame.new(0, 0, -l1 / 2),
		Vector3.new(0.9 * k, 1 * k, l1),
		C.hornBone,
		STONE,
		false
	)
	local tip = seg1 * CFrame.new(0, -0.2 * k, -l1 + 0.3 * k)
	mk(
		c,
		"WedgePart",
		"Horn",
		CFrame.new(tip.Position) * F.Rotation * CFrame.Angles(math.rad(66), 0, 0) * CFrame.new(0, 0, -l2 / 2),
		Vector3.new(0.6 * k, 0.65 * k, l2),
		C.hornBone,
		STONE,
		false
	)
end

-- a horned finial: a basalt block with a horn sweeping out to each side
local function finial(c: Ctx, pos: Vector3, k: number, along: Vector3?)
	local ax = along or Vector3.xAxis
	box(c, "GableFinial", pos, Vector3.new(1.6, 1.6, 1.6) * k, C.basalt, ROCK, false)
	for _, s in { -1, 1 } do
		horn(c, pos + ax * s * 0.6 * k + Vector3.new(0, 0.3 * k, 0), ax * s, 0.75 * k)
	end
end

export type Room = { x0: number, z0: number, w: number, d: number, h: number, doorX: number? }

-- hollow walls with a doorway in the front wall (z0 + d/2), and a ceiling slab; returns the top of the slab
local function shell(c: Ctx, r: Room, colour: Color3, battered: number?): number
	local x0, z0, w, d, h = r.x0, r.z0, r.w, r.d, r.h
	local zf, zb = z0 + d / 2, z0 - d / 2
	local xl, xr = x0 - w / 2, x0 + w / 2
	box(c, "Wall", Vector3.new(x0, h / 2, zb + T / 2), Vector3.new(w, h, T), colour, STONE, true)
	box(c, "Wall", Vector3.new(xl + T / 2, h / 2, z0), Vector3.new(T, h, d - 2 * T), colour, STONE, true)
	box(c, "Wall", Vector3.new(xr - T / 2, h / 2, z0), Vector3.new(T, h, d - 2 * T), colour, STONE, true)
	local dx = r.doorX
	if dx then
		local a, b = dx - DOOR_W / 2, dx + DOOR_W / 2
		if a - xl > 0.2 then
			box(c, "Wall", Vector3.new((xl + a) / 2, h / 2, zf - T / 2), Vector3.new(a - xl, h, T), colour, STONE, true)
		end
		if xr - b > 0.2 then
			box(c, "Wall", Vector3.new((b + xr) / 2, h / 2, zf - T / 2), Vector3.new(xr - b, h, T), colour, STONE, true)
		end
		box(
			c,
			"Wall",
			Vector3.new(dx, (DOOR_H + h) / 2, zf - T / 2),
			Vector3.new(DOOR_W, h - DOOR_H, T),
			colour,
			STONE,
			true
		)
	else
		box(c, "Wall", Vector3.new(x0, h / 2, zf - T / 2), Vector3.new(w, h, T), colour, STONE, true)
	end
	box(c, "Ceiling", Vector3.new(x0, h + 0.75, z0), Vector3.new(w, 1.5, d), C.basaltMid, STONE, true)
	if battered and battered > 0 then
		local hb = battered
		batter(c, xl, zb, xr, zb, Vector3.new(0, 0, -1), hb, S)
		batter(c, xl, zb, xl, zf, Vector3.new(-1, 0, 0), hb, S)
		batter(c, xr, zb, xr, zf, Vector3.new(1, 0, 0), hb, S)
		if dx then
			batter(c, xl, zf, dx - DOOR_W / 2 - 1.6, zf, Vector3.new(0, 0, 1), hb, S)
			batter(c, dx + DOOR_W / 2 + 1.6, zf, xr, zf, Vector3.new(0, 0, 1), hb, S)
		else
			batter(c, xl, zf, xr, zf, Vector3.new(0, 0, 1), hb, S)
		end
	end
	courses(c, x0, z0, w, d, (battered or 0) + 0.6, h - 1, dx)
	local iw = w - 2 * T
	if iw >= 12 then
		local len = math.min(12, iw - 4)
		local bz = zb + T + 1.1
		box(c, "Bench", Vector3.new(x0, 0.9, bz), Vector3.new(len, 0.5, 1.8), C.basaltMid, STONE, false)
		box(c, "Bench", Vector3.new(x0, 0.35, bz), Vector3.new(len - 1, 0.7, 1.2), C.basalt, ROCK, false)
		for k = 1, math.floor(len / 3) do
			local seat = Instance.new("Seat")
			seat.Name = "Seat"
			seat.Anchored = true
			seat.CanCollide = false
			seat.Transparency = 1
			seat.Size = Vector3.new(2, 0.4, 2)
			seat.CFrame = c.cf
				* CFrame.new(x0 - len / 2 + (k - 0.5) * len / math.floor(len / 3), 1.15, bz)
				* CFrame.Angles(0, math.pi, 0)
			seat.Parent = c.parent
			c.n += 1
		end
	end
	c.inside = Vector3.new(x0, 3, z0)
	c.room = { x0, z0, w - 2 * T, d - 2 * T, h }
	return h + 1.5
end

-- square corner pier with a basalt foot and a cap
local function pier(c: Ctx, x: number, z: number, s: number, h: number, colour: Color3)
	box(c, "Pier", Vector3.new(x, h / 2, z), Vector3.new(s, h, s), colour, STONE, true)
	box(c, "Pier", Vector3.new(x, 1.5, z), Vector3.new(s + 0.8, 3, s + 0.8), C.basalt, ROCK, true)
	box(c, "Trim", Vector3.new(x, h + 0.5, z), Vector3.new(s + 0.8, 1, s + 0.8), C.stoneLight, STONE, false)
end

local function piers(c: Ctx, r: Room, s: number, h: number, colour: Color3)
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			pier(c, r.x0 + sx * (r.w / 2 - s / 2 + 1.6), r.z0 + sz * (r.d / 2 - s / 2 + 1.6), s, h, colour)
		end
	end
end

-- a glowing window set in a dark stone surround on a wall face; nx, nz the outward normal
local function window(
	c: Ctx,
	x: number,
	y: number,
	z: number,
	nx: number,
	nz: number,
	ww: number,
	wh: number,
	plain: boolean?
)
	local out = Vector3.new(nx, 0, nz)
	local p = Vector3.new(x, y, z)
	local cf = CFrame.lookAt(p, p + out)
	mk(
		c,
		"Part",
		"WindowFrame",
		cf * CFrame.new(0, 0, -0.25),
		Vector3.new(ww + 1.2, wh + 1.2, 0.5),
		C.basalt,
		ROCK,
		false
	)
	mk(c, "Part", "Window", cf * CFrame.new(0, 0, -0.45), Vector3.new(ww, wh, 0.2), C.glow, NEON, false)
	if not plain then
		mk(c, "Part", "WindowBar", cf * CFrame.new(0, 0, -0.6), Vector3.new(0.3, wh, 0.2), C.iron, METAL, false)
	end
end

-- door surround: stone jambs, iron leaves standing open inside with a rune strip, and one of four heads:
-- carved (lintel, chevron pediment, sword relief), squared (deep lintel with a rune line and bronze bosses),
-- arched (relieving arch of voussoirs over the lintel, glowing keystone) or runic (lintel with a row of runes)
local function doorway(c: Ctx, dx: number, zf: number, big: boolean?, style: string?)
	local hw = DOOR_W / 2
	local jh = DOOR_H + 1
	local st = style or "carved"
	for _, s in { -1, 1 } do
		box(
			c,
			"DoorFrame",
			Vector3.new(dx + s * (hw + 0.9), jh / 2, zf + 0.5),
			Vector3.new(1.8, jh, 1.4),
			C.stoneLight,
			STONE,
			true
		)
		box(
			c,
			"DoorFrame",
			Vector3.new(dx + s * (hw + 1.2), 0.75, zf + 0.5),
			Vector3.new(2.4, 1.5, 1.4),
			C.basalt,
			ROCK,
			true
		)
		local lx = dx + s * (hw - 0.3)
		box(
			c,
			"DoorLeaf",
			Vector3.new(lx, DOOR_H / 2 - 0.2, zf - T - 2),
			Vector3.new(0.4, DOOR_H - 0.6, 3.8),
			C.iron,
			METAL,
			false
		)
		box(
			c,
			"DoorRune",
			Vector3.new(lx - s * 0.22, DOOR_H / 2 + 0.4, zf - T - 2),
			Vector3.new(0.12, DOOR_H - 4.5, 0.5),
			C.glow,
			NEON,
			false
		)
	end
	local top = jh + 1.6
	if st == "squared" then
		box(
			c,
			"DoorFrame",
			Vector3.new(dx, jh + 1.4, zf + 0.7),
			Vector3.new(DOOR_W + 6, 2.8, 1.8),
			C.stone,
			STONE,
			true
		)
		box(
			c,
			"DoorFrame",
			Vector3.new(dx, jh + 3.1, zf + 0.8),
			Vector3.new(DOOR_W + 7, 0.7, 2.2),
			C.basalt,
			ROCK,
			false
		)
		box(c, "Rune", Vector3.new(dx, jh + 1.4, zf + 1.65), Vector3.new(DOOR_W - 2, 0.3, 0.12), C.glow, NEON, false)
		for _, s in { -1, 1 } do
			ball(c, "Boss", Vector3.new(dx + s * (hw + 1.5), jh + 1.4, zf + 1.6), 1.2, C.bronze, METAL, false)
		end
		top = jh + 3.4
	elseif st == "arched" then
		box(
			c,
			"DoorFrame",
			Vector3.new(dx, jh + 0.6, zf + 0.6),
			Vector3.new(DOOR_W + 4, 1.2, 1.5),
			C.stoneLight,
			STONE,
			true
		)
		local rise = 3.4
		box(
			c,
			"Tympanum",
			Vector3.new(dx, jh + 1.2 + rise / 2, zf + 0.35),
			Vector3.new(DOOR_W - 1, rise, 0.6),
			C.basalt,
			ROCK,
			false
		)
		for _, s in { -1, 1 } do
			local a = Vector3.new(dx + s * (hw + 1.2), jh + 1.4, zf + 0.6)
			local b = Vector3.new(dx + s * 1.4, jh + 1.2 + rise + 0.8, zf + 0.6)
			local mid = (a + b) / 2
			mk(
				c,
				"Part",
				"Voussoir",
				CFrame.lookAt(mid, b) * CFrame.Angles(0, math.pi / 2, 0),
				Vector3.new((b - a).Magnitude + 0.6, 1.6, 1.3),
				C.stoneLight,
				STONE,
				false
			)
		end
		local k = Vector3.new(dx, jh + 1.4 + rise, zf + 0.7)
		box(c, "Keystone", k, Vector3.new(2.6, 2.6, 1.5), C.stone, STONE, false)
		mk(
			c,
			"Part",
			"Rune",
			CFrame.new(k + Vector3.new(0, 0, 0.8)) * CFrame.Angles(0, 0, math.rad(45)),
			Vector3.new(1, 1, 0.15),
			C.glow,
			NEON,
			false
		)
		top = jh + 2.8 + rise
	elseif st == "runic" then
		box(
			c,
			"DoorFrame",
			Vector3.new(dx, jh + 1, zf + 0.6),
			Vector3.new(DOOR_W + 5, 2, 1.6),
			C.stoneLight,
			STONE,
			true
		)
		box(
			c,
			"DoorFrame",
			Vector3.new(dx, jh + 1, zf + 1.45),
			Vector3.new(DOOR_W + 1, 1.3, 0.2),
			C.basalt,
			ROCK,
			false
		)
		for i = -1, 1 do
			mk(
				c,
				"Part",
				"Rune",
				CFrame.new(dx + i * 3.6, jh + 1, zf + 1.6) * CFrame.Angles(0, 0, math.rad(45)),
				Vector3.new(0.7, 0.7, 0.12),
				C.glow,
				NEON,
				false
			)
		end
		top = jh + 2
	else
		box(
			c,
			"DoorFrame",
			Vector3.new(dx, jh + 0.8, zf + 0.6),
			Vector3.new(DOOR_W + 5, 1.6, 1.6),
			C.stoneLight,
			STONE,
			true
		)
		box(
			c,
			"DoorFrame",
			Vector3.new(dx, jh + 2.1, zf + 0.4),
			Vector3.new(DOOR_W + 3.4, 1, 1.2),
			C.basalt,
			ROCK,
			false
		)
		local ph = if big then 4.2 else 3
		local half = (DOOR_W + 3.4) / 2
		local py = jh + 2.6 + ph / 2
		for _, s in { -1, 1 } do
			local pos = Vector3.new(dx + s * half / 2, py, zf + 0.4)
			mk(
				c,
				"WedgePart",
				"Pediment",
				CFrame.new(pos) * CFrame.Angles(0, -s * math.pi / 2, 0),
				Vector3.new(1, ph, half),
				C.stone,
				STONE,
				false
			)
		end
		swordRelief(c, CFrame.new(dx, py - 0.1, zf + 1), ph + 1.4)
		top = py + ph / 2
	end
	c.doorTop = top
	c.lantern = Vector3.new(dx + hw + 2.6, 9, zf + 0.9)
	box(c, "Lantern", c.lantern :: Vector3, Vector3.new(1, 1.4, 1), C.glow, NEON, false)
	box(
		c,
		"Lantern",
		(c.lantern :: Vector3) + Vector3.new(0, 0.95, 0),
		Vector3.new(1.4, 0.5, 1.4),
		C.bronze,
		METAL,
		false
	)
end

-- square chimney stack with a zigzag band on its street face, iron rings and a corbelled cap
local function stack(c: Ctx, x: number, z: number, s: number, y0: number, top: number, zig: boolean?)
	local h = top - y0
	box(c, "Stack", Vector3.new(x, y0 + h / 2, z), Vector3.new(s, h, s), C.stoneCool, STONE, true)
	box(c, "Stack", Vector3.new(x, y0 + 1.2, z), Vector3.new(s + 1, 2.4, s + 1), C.basalt, ROCK, true)
	for _, f in { 0.32, 0.78 } do
		box(c, "StackRing", Vector3.new(x, y0 + h * f, z), Vector3.new(s + 0.5, 0.9, s + 0.5), C.bronze, METAL, false)
	end
	box(c, "StackCap", Vector3.new(x, top + 0.6, z), Vector3.new(s + 1.6, 1.2, s + 1.6), C.basalt, ROCK, false)
	box(c, "StackRim", Vector3.new(x, top + 1.6, z), Vector3.new(s + 0.6, 0.8, s + 0.6), C.stone, STONE, false)
	cyl(c, "StackPot", Vector3.new(x, top + 2.8, z), math.max(1.2, s * 0.5), 1.6, C.iron, METAL, false)
	if zig then
		local z1 = z + s / 2 + 0.12
		local lo, hi = y0 + h * 0.4, y0 + h * 0.7
		local steps = 4
		local seg = (hi - lo) / steps
		for i = 0, steps - 1 do
			local xa = x + (if i % 2 == 0 then -1 else 1) * (s / 2 - 0.7)
			local xb = x + (if i % 2 == 0 then 1 else -1) * (s / 2 - 0.7)
			bar(
				c,
				"Zigzag",
				Vector3.new(xa, lo + i * seg, z1),
				Vector3.new(xb, lo + (i + 1) * seg, z1),
				0.5,
				C.bronze,
				METAL
			)
		end
	end
	table.insert(c.stacks, Vector3.new(x, top + 3.7, z))
end

local function roundStack(c: Ctx, x: number, z: number, dia: number, y0: number, top: number)
	local h = top - y0
	cyl(c, "Stack", Vector3.new(x, y0 + h / 2, z), dia, h, C.stoneCool, STONE, true)
	for _, f in { 0.25, 0.55, 0.85 } do
		cyl(c, "StackRing", Vector3.new(x, y0 + h * f, z), dia + 0.6, 0.9, C.iron, METAL, false)
	end
	cyl(c, "StackCap", Vector3.new(x, top + 0.6, z), dia + 1.4, 1.2, C.basalt, ROCK, false)
	cyl(c, "StackRim", Vector3.new(x, top + 1.7, z), dia + 0.4, 1, C.iron, METAL, false)
	table.insert(c.stacks, Vector3.new(x, top + 2.3, z))
end

-- riveted boiler with a glowing furnace mouth facing +Z and a domed top
local function boiler(c: Ctx, x: number, z: number, dia: number, h: number)
	box(c, "Boiler", Vector3.new(x, 0.9, z), Vector3.new(dia + 1, 1.8, dia + 1), C.basalt, ROCK, true)
	cyl(c, "Boiler", Vector3.new(x, 1.8 + h / 2, z), dia, h, C.copper, METAL, true)
	for _, f in { 0.12, 0.62, 0.95 } do
		cyl(c, "BoilerRing", Vector3.new(x, 1.8 + h * f, z), dia + 0.5, 0.7, C.bronze, METAL, false)
	end
	ball(c, "BoilerDome", Vector3.new(x, 1.8 + h, z), dia * 0.92, C.copper, METAL, false)
	cyl(c, "BoilerVent", Vector3.new(x, 1.8 + h + dia * 0.46 + 1, z), 1.4, 2, C.iron, METAL, false)
	local mz = z + dia / 2
	box(c, "FurnaceFrame", Vector3.new(x, 4.2, mz - 0.1), Vector3.new(3.8, 4.4, 1.2), C.basalt, ROCK, false)
	box(c, "FurnaceMouth", Vector3.new(x, 4, mz + 0.45), Vector3.new(2.6, 3.2, 0.2), C.ember, NEON, false)
	for i = -1, 1 do
		box(c, "FurnaceGrate", Vector3.new(x + i * 0.8, 4, mz + 0.6), Vector3.new(0.22, 3.2, 0.2), C.iron, METAL, false)
	end
	box(c, "Eyes", Vector3.new(x - 0.9, 7.6, mz + 0.05), Vector3.new(0.7, 0.35, 0.2), C.glow, NEON, false)
	box(c, "Eyes", Vector3.new(x + 0.9, 7.6, mz + 0.05), Vector3.new(0.7, 0.35, 0.2), C.glow, NEON, false)
	table.insert(c.fires, Vector3.new(x, 4, mz + 0.4))
	table.insert(c.stacks, Vector3.new(x, 1.8 + h + dia * 0.46 + 2.2, z))
end

local function pipe(c: Ctx, pts: { Vector3 }, dia: number)
	for i = 1, #pts - 1 do
		bar(c, "Pipe", pts[i], pts[i + 1], dia, C.copper, METAL, true)
	end
	for i = 2, #pts - 1 do
		ball(c, "PipeJoint", pts[i], dia + 0.4, C.bronze, METAL, false)
	end
end

-- hemispherical dome on a drum tall enough to hide the lower half of the ball
local function dome(c: Ctx, x: number, z: number, y: number, dia: number)
	local r = dia / 2
	cyl(c, "DomeDrum", Vector3.new(x, y + r / 2 + 0.5, z), dia + 0.6, r + 1, C.stoneCool, STONE, true)
	cyl(c, "DomeRing", Vector3.new(x, y + r + 1, z), dia + 1, 0.7, C.bronze, METAL, false)
	ball(c, "Dome", Vector3.new(x, y + r + 1, z), dia, C.copper, METAL, true)
	for _, s in { -1, 1 } do
		local rib = mk(
			c,
			"Part",
			"DomeRib",
			CFrame.new(x, y + r + 1, z) * CFrame.Angles(0, if s > 0 then 0 else math.pi / 2, 0),
			Vector3.new(0.5, dia + 0.15, dia + 0.15),
			C.bronze,
			METAL,
			false
		);
		(rib :: Part).Shape = Enum.PartType.Cylinder
	end
	cyl(c, "DomeFinial", Vector3.new(x, y + dia + 1.6, z), 1, 1.6, C.bronze, METAL, false)
	ball(c, "DomeFinial", Vector3.new(x, y + dia + 2.6, z), 1.2, C.gold, METAL, false)
end

local function roofLook(c: Ctx): (Color3, Enum.Material)
	return c.roof[1] :: Color3, c.roof[2] :: Enum.Material
end

-- low hipped roof (a pyramid when w == d) with a dark fascia and a bronze ridge
local function hipRoof(c: Ctx, x0: number, z0: number, w: number, d: number, y: number, rh: number)
	local col, mat = roofLook(c)
	box(c, "Fascia", Vector3.new(x0, y + 0.5, z0), Vector3.new(w + 0.4, 1, d + 0.4), C.basalt, ROCK, true)
	local y1 = y + 1
	local alongX = w >= d
	local s = (if alongX then d else w) / 2
	local L = math.abs(w - d)
	if L > 0.2 then
		if alongX then
			wedge(
				c,
				"Roof",
				Vector3.new(x0, y1 + rh / 2, z0 + s / 2),
				Vector3.zAxis,
				Vector3.new(L, rh, s),
				col,
				mat,
				true
			)
			wedge(
				c,
				"Roof",
				Vector3.new(x0, y1 + rh / 2, z0 - s / 2),
				-Vector3.zAxis,
				Vector3.new(L, rh, s),
				col,
				mat,
				true
			)
			box(c, "Ridge", Vector3.new(x0, y1 + rh + 0.1, z0), Vector3.new(L + 0.6, 0.6, 0.9), C.bronze, METAL, false)
		else
			wedge(
				c,
				"Roof",
				Vector3.new(x0 + s / 2, y1 + rh / 2, z0),
				Vector3.xAxis,
				Vector3.new(L, rh, s),
				col,
				mat,
				true
			)
			wedge(
				c,
				"Roof",
				Vector3.new(x0 - s / 2, y1 + rh / 2, z0),
				-Vector3.xAxis,
				Vector3.new(L, rh, s),
				col,
				mat,
				true
			)
			box(c, "Ridge", Vector3.new(x0, y1 + rh + 0.1, z0), Vector3.new(0.9, 0.6, L + 0.6), C.bronze, METAL, false)
		end
	end
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			local cx = x0 + sx * ((if alongX then L / 2 else 0) + s / 2)
			local cz = z0 + sz * ((if alongX then 0 else L / 2) + s / 2)
			corner(c, "Roof", Vector3.new(cx, y1 + rh / 2, cz), -sx, -sz, Vector3.new(s, rh, s), col, mat, true)
			local ex = x0 + sx * (if alongX then L / 2 else 0)
			local ez = z0 + sz * (if alongX then 0 else L / 2)
			bar(
				c,
				"HipRib",
				Vector3.new(x0 + sx * w / 2, y1 + 0.3, z0 + sz * d / 2),
				Vector3.new(ex, y1 + rh + 0.3, ez),
				0.7,
				C.bronze,
				METAL
			)
		end
	end
	return y1 + rh
end

-- low gable with the ridge along local X, stone parapet gable ends standing proud of the roof
local function gableRoof(c: Ctx, x0: number, z0: number, w: number, d: number, y: number, rh: number, ends: boolean?)
	local col, mat = roofLook(c)
	box(c, "Fascia", Vector3.new(x0, y + 0.5, z0), Vector3.new(w + 0.4, 1, d + 0.4), C.basalt, ROCK, true)
	local y1 = y + 1
	for _, sz in { -1, 1 } do
		wedge(
			c,
			"Roof",
			Vector3.new(x0, y1 + rh / 2, z0 + sz * d / 4),
			Vector3.new(0, 0, sz),
			Vector3.new(w, rh, d / 2),
			col,
			mat,
			true
		)
	end
	box(c, "Ridge", Vector3.new(x0, y1 + rh + 0.1, z0), Vector3.new(w + 0.4, 0.6, 1), C.bronze, METAL, false)
	local straps = math.floor(w / 10)
	for k = 1, straps do
		local x = x0 - w / 2 + k * w / (straps + 1)
		for _, sz in { -1, 1 } do
			bar(
				c,
				"RoofStrap",
				Vector3.new(x, y1 + 0.35, z0 + sz * d / 2),
				Vector3.new(x, y1 + rh + 0.35, z0),
				0.6,
				C.bronze,
				METAL
			)
		end
	end
	if ends then
		for _, sx in { -1, 1 } do
			for _, sz in { -1, 1 } do
				wedge(
					c,
					"Gable",
					Vector3.new(x0 + sx * (w / 2 - 0.8), y1 + (rh + 1.2) / 2 - 0.3, z0 + sz * (d / 4 + 0.15)),
					Vector3.new(0, 0, sz),
					Vector3.new(1.8, rh + 1.2, d / 2 + 0.3),
					C.stoneLight,
					STONE,
					true
				)
			end
			box(
				c,
				"GableFoot",
				Vector3.new(x0 + sx * (w / 2 - 0.8), y1 + 0.6, z0 + d / 2 + 0.2),
				Vector3.new(2.4, 2.4, 2.4),
				C.stone,
				STONE,
				false
			)
			box(
				c,
				"GableFoot",
				Vector3.new(x0 + sx * (w / 2 - 0.8), y1 + 0.6, z0 - d / 2 - 0.2),
				Vector3.new(2.4, 2.4, 2.4),
				C.stone,
				STONE,
				false
			)
		end
	end
	return y1 + rh
end

-- flat armoured roof: iron plate, stone parapet and merlons at the corners (or along the edge)
local function flatRoof(c: Ctx, x0: number, z0: number, w: number, d: number, y: number, ph: number, merlons: number?)
	local col, mat = roofLook(c)
	box(c, "Roof", Vector3.new(x0, y + 0.4, z0), Vector3.new(w - 1, 0.8, d - 1), col, mat, true)
	box(c, "Parapet", Vector3.new(x0, y + ph / 2, z0 + d / 2 - 0.6), Vector3.new(w, ph, 1.2), C.stone, STONE, true)
	box(c, "Parapet", Vector3.new(x0, y + ph / 2, z0 - d / 2 + 0.6), Vector3.new(w, ph, 1.2), C.stone, STONE, true)
	box(
		c,
		"Parapet",
		Vector3.new(x0 - w / 2 + 0.6, y + ph / 2, z0),
		Vector3.new(1.2, ph, d - 2.4),
		C.stone,
		STONE,
		true
	)
	box(
		c,
		"Parapet",
		Vector3.new(x0 + w / 2 - 0.6, y + ph / 2, z0),
		Vector3.new(1.2, ph, d - 2.4),
		C.stone,
		STONE,
		true
	)
	box(
		c,
		"Coping",
		Vector3.new(x0, y + ph + 0.2, z0 + d / 2 - 0.6),
		Vector3.new(w + 0.6, 0.4, 1.8),
		C.basalt,
		ROCK,
		false
	)
	box(
		c,
		"Coping",
		Vector3.new(x0, y + ph + 0.2, z0 - d / 2 + 0.6),
		Vector3.new(w + 0.6, 0.4, 1.8),
		C.basalt,
		ROCK,
		false
	)
	if w > 12 and d > 12 then
		box(
			c,
			"RoofHatch",
			Vector3.new(x0 - w * 0.2, y + 1.2, z0 - d * 0.15),
			Vector3.new(3.4, 1.2, 3.4),
			C.basaltMid,
			STONE,
			false
		)
		box(
			c,
			"RoofHatch",
			Vector3.new(x0 - w * 0.2, y + 1.9, z0 - d * 0.15),
			Vector3.new(3.8, 0.3, 3.8),
			C.bronze,
			METAL,
			false
		)
		cyl(c, "RoofVent", Vector3.new(x0 + w * 0.22, y + 1.6, z0 + d * 0.1), 1.6, 2.4, C.iron, METAL, false)
		cyl(c, "RoofVent", Vector3.new(x0 + w * 0.22, y + 2.9, z0 + d * 0.1), 2.4, 0.4, C.bronze, METAL, false)
	end
	local m = merlons or 0
	if m > 0 then
		local n = math.max(2, math.floor(w / m))
		for i = 0, n - 1 do
			local x = x0 - w / 2 + 1 + (w - 2) * (i + 0.5) / n
			box(
				c,
				"Merlon",
				Vector3.new(x, y + ph + 1.3, z0 + d / 2 - 0.6),
				Vector3.new(1.8, 2.2, 1.4),
				C.stone,
				STONE,
				false
			)
		end
	else
		for _, sx in { -1, 1 } do
			for _, sz in { -1, 1 } do
				box(
					c,
					"Merlon",
					Vector3.new(x0 + sx * (w / 2 - 1), y + ph + 1.3, z0 + sz * (d / 2 - 1)),
					Vector3.new(2, 2.2, 2),
					C.stone,
					STONE,
					false
				)
			end
		end
	end
	return y + ph
end

-- horned beast head on a stepped neck (reference: copper forge)
local function beast(c: Ctx, x: number, y: number, z: number, k: number)
	box(c, "Finial", Vector3.new(x, y + 1 * k, z), Vector3.new(3 * k, 2 * k, 3 * k), C.bronze, METAL, false)
	box(c, "Finial", Vector3.new(x, y + 2.8 * k, z), Vector3.new(2 * k, 1.6 * k, 2 * k), C.basalt, ROCK, false)
	local h = Vector3.new(x, y + 4.4 * k, z + 0.3 * k)
	box(c, "BeastHead", h, Vector3.new(2.4 * k, 2 * k, 2.6 * k), C.bronze, METAL, false)
	wedge(
		c,
		"BeastSnout",
		h + Vector3.new(0, -0.3 * k, 1.9 * k),
		Vector3.zAxis,
		Vector3.new(1.8 * k, 1.4 * k, 1.4 * k),
		C.bronze,
		METAL,
		false
	)
	box(
		c,
		"BeastBrow",
		h + Vector3.new(0, 0.9 * k, 0.9 * k),
		Vector3.new(2.6 * k, 0.5 * k, 1 * k),
		C.copper,
		METAL,
		false
	)
	for _, s in { -1, 1 } do
		horn(c, h + Vector3.new(s * 1.1 * k, 0.4 * k, 0), Vector3.new(s, 0, 0), 1.2 * k)
		box(
			c,
			"Eyes",
			h + Vector3.new(s * 0.6 * k, 0.3 * k, 1.32 * k),
			Vector3.new(0.4 * k, 0.25 * k, 0.1),
			C.glow,
			NEON,
			false
		)
	end
end

-- dragon head finial projecting from a gable apex towards +Z (reference: the Red Dragon)
local function dragon(c: Ctx, x: number, y: number, z: number, k: number)
	local h = Vector3.new(x, y, z)
	box(c, "DragonHead", h, Vector3.new(3 * k, 2.6 * k, 3.2 * k), C.dragon, Enum.Material.Slate, false)
	box(
		c,
		"DragonHead",
		h + Vector3.new(0, -0.6 * k, 2.4 * k),
		Vector3.new(2.2 * k, 1.4 * k, 2 * k),
		C.dragon,
		Enum.Material.Slate,
		false
	)
	wedge(
		c,
		"DragonHead",
		h + Vector3.new(0, 0.6 * k, 2.1 * k),
		Vector3.zAxis,
		Vector3.new(2.2 * k, 1 * k, 1.6 * k),
		C.dragon,
		Enum.Material.Slate,
		false
	)
	box(
		c,
		"DragonJaw",
		h + Vector3.new(0, -1.6 * k, 2 * k),
		Vector3.new(2 * k, 0.6 * k, 2.2 * k),
		C.dragon,
		Enum.Material.Slate,
		false
	)
	box(
		c,
		"DragonMouth",
		h + Vector3.new(0, -1.15 * k, 2.4 * k),
		Vector3.new(1.6 * k, 0.3 * k, 1.6 * k),
		C.ember,
		NEON,
		false
	)
	box(c, "DragonTrim", h + Vector3.new(0, 0, -1.2 * k), Vector3.new(3.3 * k, 2.9 * k, 0.5 * k), C.gold, METAL, false)
	for i = -1, 1 do
		wedge(
			c,
			"DragonSpike",
			h + Vector3.new(0, 1.8 * k, i * 1 * k),
			-Vector3.zAxis,
			Vector3.new(0.5 * k, 1.4 * k, 1 * k),
			C.gold,
			METAL,
			false
		)
	end
	for _, s in { -1, 1 } do
		box(
			c,
			"Eyes",
			h + Vector3.new(s * 0.8 * k, 0.5 * k, 1.62 * k),
			Vector3.new(0.5 * k, 0.3 * k, 0.1),
			C.glow,
			NEON,
			false
		)
		bar(
			c,
			"Horn",
			h + Vector3.new(s * 1.1 * k, 1 * k, -0.6 * k),
			h + Vector3.new(s * 1.8 * k, 2.6 * k, -2 * k),
			0.5 * k,
			C.hornBone,
			STONE,
			true
		)
	end
end

-- carved basalt panel on a wall with a glowing rune lozenge and a gold blade
local function panel(c: Ctx, x: number, y: number, z: number, nx: number, nz: number, s: number)
	local p = Vector3.new(x, y, z)
	local cf = CFrame.lookAt(p, p + Vector3.new(nx, 0, nz))
	mk(c, "Part", "Panel", cf * CFrame.new(0, 0, -0.3), Vector3.new(s, s * 1.3, 0.6), C.basalt, ROCK, false)
	mk(
		c,
		"Part",
		"Panel",
		cf * CFrame.new(0, 0, -0.55),
		Vector3.new(s - 0.8, s * 1.3 - 0.8, 0.2),
		C.stoneCool,
		STONE,
		false
	)
	swordRelief(c, cf * CFrame.new(0, 0, -0.75) * CFrame.Angles(0, math.pi, 0), s * 1.1)
end

-- banner hung on a wall face, ember red with a gold blade
local function banner(c: Ctx, x: number, y: number, z: number, nz: number, h: number)
	box(c, "BannerRod", Vector3.new(x, y, z + nz * 0.9), Vector3.new(3.6, 0.35, 0.35), C.iron, METAL, false)
	box(
		c,
		"Banner",
		Vector3.new(x, y - h / 2, z + nz * 0.75),
		Vector3.new(3, h, 0.15),
		C.cloth,
		Enum.Material.Fabric,
		false
	)
	box(
		c,
		"BannerSword",
		Vector3.new(x, y - h * 0.45, z + nz * 0.85),
		Vector3.new(0.3, h * 0.6, 0.1),
		C.gold,
		METAL,
		false
	)
	wedge(
		c,
		"Banner",
		Vector3.new(x, y - h - 0.6, z + nz * 0.75),
		-UP,
		Vector3.new(3, 0.15, 1.2),
		C.cloth,
		Enum.Material.Fabric,
		false
	)
end

local function hearth(c: Ctx, x: number, z: number, nz: number)
	box(c, "Hearth", Vector3.new(x, 2.5, z), Vector3.new(6, 5, 1.6), C.basalt, ROCK, true)
	box(c, "HearthMouth", Vector3.new(x, 2, z + nz * 0.82), Vector3.new(3.6, 2.6, 0.1), C.ember, NEON, false)
	table.insert(c.fires, Vector3.new(x, 1.5, z + nz * 0.6))
end

export type Spec = { w: number, d: number, doorX: number?, gy: number, tall: number, seed: number }

-- room rectangle inside the footprint, leaving `side` studs on the side away from the door for a stack column
local function roomFor(s: Spec, h: number, side: number?): (Room, number)
	local w, d = s.w - 2 * S, s.d - S
	local x0, z0 = 0, -S / 2
	local sideX = 0
	local sw = side or 0
	if sw > 0 and w - sw >= 18 then
		local dir = if (s.doorX or 0) >= 0 then -1 else 1
		w -= sw
		x0 = -dir * sw / 2
		sideX = dir * (s.w / 2 - S - sw / 2)
	else
		sw = 0
	end
	local r: Room = { x0 = x0, z0 = z0, w = w, d = d, h = h, doorX = s.doorX }
	if r.doorX then
		local lim = x0 + w / 2 - DOOR_W / 2 - T - 0.5
		local low = x0 - w / 2 + DOOR_W / 2 + T + 0.5
		r.doorX = if lim >= low then math.clamp(r.doorX :: number, low, lim) else x0
	end
	return r, if sw > 0 then sideX else 0
end

local A = {}

-- squat forge-house: hall with a hipped iron roof, carved front gable, big zigzag stack and a boiler (ref 1)
function A.forgehouse(c: Ctx, s: Spec)
	local r, sx = roomFor(s, 15, 8)
	local top = shell(c, r, C.stone, 4.5)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	piers(c, r, 3, 15, C.stoneCool)
	band(c, r.x0, r.z0, r.w, r.d, 13.6, 0.9, 0.3, C.bronze, METAL)
	if r.doorX then
		doorway(c, r.doorX :: number, r.z0 + r.d / 2, true)
	end
	local ry = hipRoof(c, r.x0, r.z0, r.w + 3, r.d + 3, top, math.min(r.w, r.d) * 0.2)
	local fz = r.z0 + r.d / 2 + 1.2
	local gw = math.min(r.w * 0.62, 20)
	local gh = gw * 0.42
	for _, sg in { -1, 1 } do
		mk(
			c,
			"WedgePart",
			"FrontGable",
			CFrame.new(r.x0 + sg * gw / 4, top + gh / 2, fz) * CFrame.Angles(0, -sg * math.pi / 2, 0),
			Vector3.new(1.6, gh, gw / 2),
			C.stoneLight,
			STONE,
			true
		)
		bar(
			c,
			"GableTrim",
			Vector3.new(r.x0 + sg * (gw / 2 + 0.4), top + 0.2, fz + 0.9),
			Vector3.new(r.x0, top + gh + 0.5, fz + 0.9),
			0.8,
			C.bronze,
			METAL
		)
	end
	local by = top + gh * 0.38
	mk(
		c,
		"Part",
		"GableBoss",
		CFrame.new(r.x0, by, fz + 0.9) * CFrame.Angles(0, 0, math.rad(45)),
		Vector3.new(3.2, 3.2, 0.6),
		C.gold,
		METAL,
		false
	)
	mk(
		c,
		"Part",
		"GableBoss",
		CFrame.new(r.x0, by, fz + 1.15) * CFrame.Angles(0, 0, math.rad(45)),
		Vector3.new(2.2, 2.2, 0.3),
		C.basalt,
		ROCK,
		false
	)
	mk(
		c,
		"Part",
		"Rune",
		CFrame.new(r.x0, by, fz + 1.35) * CFrame.Angles(0, 0, math.rad(45)),
		Vector3.new(1.1, 1.1, 0.2),
		C.glow,
		NEON,
		false
	)
	finial(c, Vector3.new(r.x0, top + gh + 0.9, fz + 0.4), 1.2)
	if sx ~= 0 then
		local backZ = -s.d / 2 + S + 4
		stack(c, sx, backZ, 7, 0, ry + 12, true)
		boiler(c, sx, s.d / 2 - 4.2, 6.2, 7.5)
		pipe(c, { Vector3.new(sx, 12.5, s.d / 2 - 4.2), Vector3.new(sx, 13.5, backZ + 3.5) }, 1.1)
	else
		stack(c, r.x0 - r.w / 2 + 4, r.z0 - r.d / 2 + 4, 6, top, ry + 10, true)
		hearth(c, r.x0, r.z0 - r.d / 2 + T + 0.8, 1)
	end
	for _, sg in { -1, 1 } do
		window(c, r.x0 + sg * (r.w / 2 + 0.05), 8, r.z0, sg, 0, 2.2, 4)
	end
end

-- block with corner piers, heavy entablature, a low pyramid roof on a raised stage and a horned beast (ref 2)
function A.beasthall(c: Ctx, s: Spec)
	local r, sx = roomFor(s, 14, 7)
	local top = shell(c, r, C.stoneLight, 3.5)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	piers(c, r, 3.4, 14, C.stoneCool)
	box(c, "Entablature", Vector3.new(r.x0, top + 1, r.z0), Vector3.new(r.w + 2, 2, r.d + 2), C.stoneCool, STONE, true)
	band(c, r.x0, r.z0, r.w + 2, r.d + 2, top - 0.2, 0.8, 0.25, C.copper, METAL)
	if r.doorX then
		doorway(c, r.doorX :: number, r.z0 + r.d / 2)
		local dx = r.doorX :: number
		for _, sg in { -1, 1 } do
			local px = dx + sg * 10
			if math.abs(px - r.x0) < r.w / 2 - 3.5 then
				panel(c, px, 7, r.z0 + r.d / 2 + 0.05, 0, 1, 3.6)
			end
		end
	end
	local ry = hipRoof(c, r.x0, r.z0, r.w + 3, r.d + 3, top + 2, math.min(r.w, r.d) * 0.24)
	local m = math.min(r.w, r.d)
	local st = m * 0.32
	box(c, "Stage", Vector3.new(r.x0, ry - 1, r.z0), Vector3.new(st, 4, st), C.stone, STONE, true)
	local ry2 = hipRoof(c, r.x0, r.z0, st + 2, st + 2, ry + 1, st * 0.3)
	beast(c, r.x0, ry2 - 0.3, r.z0, math.clamp(m / 18, 0.9, 1.6))
	if sx ~= 0 then
		local tz = -s.d / 2 + S + 3.5
		box(c, "Tower", Vector3.new(sx, (top + 10) / 2, tz), Vector3.new(6.5, top + 10, 6.5), C.stoneCool, STONE, true)
		mk(
			c,
			"Part",
			"Tower",
			CFrame.new(sx, top + 12, tz) * CFrame.Angles(0, math.rad(45), 0),
			Vector3.new(5, 4, 5),
			C.stone,
			STONE,
			true
		)
		stack(c, sx, tz, 3, top + 14, top + 19, false)
		box(c, "TowerBand", Vector3.new(sx, top + 9.8, tz), Vector3.new(7.2, 1, 7.2), C.copper, METAL, false)
		window(c, sx, top + 4, tz + 3.3, 0, 1, 1.6, 3)
	end
end

-- long stone hall with a front parapet gable, dragon head, riveted dome and pipework (ref 3)
function A.longhall(c: Ctx, s: Spec)
	local r = roomFor(s, 14)
	local top = shell(c, r, C.stone, 3.5)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	piers(c, r, 3, 14, C.stoneLight)
	band(c, r.x0, r.z0, r.w, r.d, 9.5, 0.6, 0.25, C.copper, METAL, false, r.doorX)
	if r.doorX then
		doorway(c, r.doorX :: number, r.z0 + r.d / 2)
	end
	local rh = math.min(r.w, r.d) * 0.26
	local ry
	local cf0 = c.cf
	c.cf = cf0 * CFrame.new(r.x0, 0, r.z0) * CFrame.Angles(0, math.pi / 2, 0)
	ry = gableRoof(c, 0, 0, r.d + 2.4, r.w + 2.4, top, rh, true)
	c.cf = cf0
	dragon(c, r.x0, ry + 0.2, r.z0 + r.d / 2 + 1.8, math.clamp(r.w / 22, 0.9, 1.4))
	local dz = r.z0 - r.d * 0.1
	local dd = math.clamp(r.w * 0.4, 7, 13)
	dome(c, r.x0, dz, top, dd)
	local cx = r.x0 + (if (r.doorX or 0) > r.x0 then -1 else 1) * (r.w / 2 - 4)
	local cz = r.z0 - r.d / 2 + 5
	stack(c, cx, cz, 4.5, top, ry + 4, false)
	cyl(c, "PipeStack", Vector3.new(cx - 1, ry + 6.5, cz), 1, 3, C.copper, METAL, false)
	cyl(c, "PipeStack", Vector3.new(cx + 1.2, ry + 6, cz + 0.6), 0.8, 2, C.copper, METAL, false)
	local domeSide = Vector3.new(r.x0 + (cx - r.x0) * 0.25, top + dd * 0.35 + 1, dz)
	pipe(c, { domeSide, Vector3.new(cx, top + dd * 0.35 + 1, dz), Vector3.new(cx, top + dd * 0.35 + 1, cz + 2.3) }, 1)
	for _, sg in { -1, 1 } do
		panel(c, r.x0 + sg * (r.w / 2 + 0.05), 6.5, r.z0 - r.d * 0.15, sg, 0, 3.4)
	end
end

-- ember stone tones that tenements draw from, so a row of them never reads as one colour
local TONES = {
	C.stoneCool,
	C.stone,
	C.stoneLight,
	rgb(96, 84, 78),
	rgb(108, 84, 72),
	rgb(72, 66, 66),
}
local DOOR_STYLES = { "carved", "squared", "arched", "runic" }

-- a chimney cluster: one stack body carrying 1 to 3 iron pots on a corbelled cap
local function cluster(c: Ctx, x: number, z: number, n: number, y0: number, top: number)
	local bw, bd = 2.6 + 1.7 * n, 3.6
	box(c, "Stack", Vector3.new(x, (y0 + top) / 2, z), Vector3.new(bw, top - y0, bd), C.stoneCool, STONE, true)
	box(c, "StackRing", Vector3.new(x, top - 2.2, z), Vector3.new(bw + 0.5, 0.8, bd + 0.5), C.bronze, METAL, false)
	box(c, "StackCap", Vector3.new(x, top + 0.5, z), Vector3.new(bw + 1.2, 1, bd + 1.2), C.basalt, ROCK, false)
	for i = 1, n do
		local px = x - bw / 2 + bw * (i - 0.5) / n
		local ph = 1.6 + (i % 2) * 0.9
		cyl(c, "StackPot", Vector3.new(px, top + 1 + ph / 2, z), 1.3, ph, C.iron, METAL, false)
		table.insert(c.stacks, Vector3.new(px, top + 1.2 + ph, z))
	end
	return bw
end

-- lean-to forge roof: one slope falling to the back behind a raised street parapet, with an iron vent
local function leanTo(c: Ctx, x0: number, z0: number, w: number, d: number, y: number): number
	local col, mat = roofLook(c)
	local rh = math.clamp(d * 0.3, 3, 6.5)
	box(c, "Fascia", Vector3.new(x0, y + 0.5, z0), Vector3.new(w + 0.4, 1, d + 0.4), C.basalt, ROCK, true)
	wedge(
		c,
		"Roof",
		Vector3.new(x0, y + 1 + rh / 2, z0 - 0.6),
		-Vector3.zAxis,
		Vector3.new(w, rh, d - 1.2),
		col,
		mat,
		true
	)
	box(
		c,
		"Parapet",
		Vector3.new(x0, y + 1 + (rh + 1.4) / 2, z0 + d / 2 - 0.6),
		Vector3.new(w + 0.6, rh + 1.4, 1.2),
		C.stone,
		STONE,
		true
	)
	box(
		c,
		"Coping",
		Vector3.new(x0, y + rh + 2.6, z0 + d / 2 - 0.6),
		Vector3.new(w + 1.2, 0.5, 1.8),
		C.basalt,
		ROCK,
		false
	)
	box(
		c,
		"RoofVent",
		Vector3.new(x0 + w * 0.2, y + 1 + rh * 0.45 + 0.8, z0 - d * 0.05),
		Vector3.new(3, 1.8, 2.4),
		C.iron,
		METAL,
		false
	)
	return y + rh + 2.4
end

local function shutter(c: Ctx, x: number, y: number, z: number, nx: number, ww: number, wh: number)
	local cf = CFrame.lookAt(Vector3.new(x, y, z), Vector3.new(x + nx, y, z))
	mk(
		c,
		"Part",
		"WindowFrame",
		cf * CFrame.new(0, 0, -0.25),
		Vector3.new(ww + 1.2, wh + 1.2, 0.5),
		C.basalt,
		ROCK,
		false
	)
	mk(c, "Part", "Shutter", cf * CFrame.new(0, 0, -0.55), Vector3.new(ww, wh, 0.2), C.iron, METAL, false)
end

-- a row of windows along one side wall, some shuttered, over a shared stone sill
local function sideWindows(c: Ctx, rng: Random, x: number, y: number, z0: number, d: number, sg: number, pitch: number)
	local n = math.clamp(math.floor(d / pitch), 1, 3)
	for k = 1, n do
		local z = z0 - d / 2 + d * (k - 0.5) / n
		if n > 1 and rng:NextNumber() < 0.3 then
			shutter(c, x, y, z, sg, 2, 3.2)
		else
			window(c, x, y, z, sg, 0, 2, 3.2, true)
		end
	end
	if n > 1 and rng:NextNumber() < 0.35 then
		box(
			c,
			"Sill",
			Vector3.new(x + sg * 0.35, y - 2.5, z0),
			Vector3.new(0.8, 0.5, d * 0.82),
			C.basaltMid,
			STONE,
			false
		)
	end
end

-- tenement: hollow ground hall, then 1 to 4 solid tiers with seeded setbacks, tones, galleries or a balcony,
-- one of four roofs (flat with hatch, low hip, stepped gable, lean-to) and chimney clusters
function A.tenement(c: Ctx, s: Spec)
	local rng = c.rng
	local base = TONES[rng:NextInteger(1, #TONES)]
	local accent = TONES[rng:NextInteger(1, #TONES)]
	local r = roomFor(s, 14)
	local top = shell(c, r, base, rng:NextNumber(2.5, 5))
	plinth(c, 0, 0, s.w, s.d, s.gy)
	piers(c, r, 2.6, 14, accent)
	local zf = r.z0 + r.d / 2
	if r.doorX then
		doorway(c, r.doorX :: number, zf, false, DOOR_STYLES[rng:NextInteger(1, #DOOR_STYLES)])
	end
	c.deck = { top, r.x0 - r.w / 2, r.x0 + r.w / 2 }
	local want = if s.tall > 52 then 4 elseif s.tall > 46 then 3 elseif s.tall > 41 then 2 else 1
	local tiers = math.clamp(want + rng:NextInteger(-1, 1), 1, 4)
	local wrng = Random.new(s.seed * 7 + 1)
	for _, sg in { -1, 1 } do
		sideWindows(c, wrng, r.x0 + sg * (r.w / 2 + 0.05), 8, r.z0, r.d, sg, 9)
	end
	local y = top
	local w, d, x0, z0 = r.w, r.d, r.x0, r.z0
	local gallery = false
	for i = 1, tiers do
		local th = if i == 1 then rng:NextInteger(9, 10) else rng:NextInteger(7, 9)
		if i > 1 then
			local il, ir = rng:NextInteger(0, 7) / 2, rng:NextInteger(0, 7) / 2
			local front = if rng:NextNumber() < 0.55 then rng:NextInteger(3, 8) / 2 else 0
			local back = rng:NextInteger(0, 5) / 2
			if w - il - ir < 12 then
				il, ir = 0, 0
			end
			if d - front - back < 10 then
				front, back = 0, 0
			end
			local pw, px, pz = w, x0, z0 + d / 2
			x0 += (il - ir) / 2
			w -= il + ir
			z0 += (back - front) / 2
			d -= front + back
			if front >= 1.5 and not gallery then
				gallery = true
				box(
					c,
					"Rail",
					Vector3.new(px, y + 2.1, pz - 0.35),
					Vector3.new(pw - 0.6, 0.3, 0.3),
					C.iron,
					METAL,
					false
				)
				for _, f in { -0.5, 0, 0.5 } do
					box(
						c,
						"RailPost",
						Vector3.new(px + f * (pw - 1), y + 1.1, pz - 0.35),
						Vector3.new(0.4, 2.2, 0.4),
						C.iron,
						METAL,
						false
					)
				end
			end
		end
		box(
			c,
			"Tier",
			Vector3.new(x0, y + th / 2, z0),
			Vector3.new(w, th, d),
			if i % 2 == 0 then accent else base,
			STONE,
			true
		)
		if i == 1 or rng:NextNumber() < 0.5 then
			box(c, "TierBand", Vector3.new(x0, y + 0.4, z0), Vector3.new(w + 1.4, 0.8, d + 1.4), C.bronze, METAL, false)
		end
		local nwin = math.max(1, math.floor(w / 10))
		local wy = y + th / 2 + 0.3
		for k = 1, nwin do
			window(c, x0 - w / 2 + w * (k - 0.5) / nwin, wy, z0 + d / 2 + 0.05, 0, 1, 2, 3.2)
		end
		for _, sg in { -1, 1 } do
			sideWindows(c, wrng, x0 + sg * (w / 2 + 0.05), wy, z0, d, sg, 7)
		end
		if i == 1 then
			window(c, x0, wy, z0 - d / 2 - 0.05, 0, -1, 2, 3.2, true)
		end
		y += th
		if i < tiers then
			box(c, "Ledge", Vector3.new(x0, y + 0.4, z0), Vector3.new(w + 1.2, 0.8, d + 1.2), C.basalt, ROCK, true)
			y += 0.8
		end
	end
	if not gallery and rng:NextNumber() < 0.5 then
		-- a stone balcony off the first tier, kept clear of the door head
		local side = if (r.doorX or r.x0) >= r.x0 then -1 else 1
		local bw = 7
		local bx = r.x0 + side * (r.w / 2 - bw / 2 - 1.5)
		if not r.doorX or math.abs(bx - (r.doorX :: number)) > bw / 2 + DOOR_W / 2 + 2.5 then
			box(c, "Balcony", Vector3.new(bx, top + 0.3, zf + 1.5), Vector3.new(bw, 0.6, 3), C.basaltMid, STONE, false)
			for _, sg in { -1, 1 } do
				wedge(
					c,
					"Bracket",
					Vector3.new(bx + sg * (bw / 2 - 0.8), top - 1.2, zf + 1),
					Vector3.zAxis,
					Vector3.new(0.8, 2.4, 2),
					C.stone,
					STONE,
					false
				)
				box(
					c,
					"RailPost",
					Vector3.new(bx + sg * (bw / 2 - 0.3), top + 1.6, zf + 2.75),
					Vector3.new(0.4, 2, 0.4),
					C.iron,
					METAL,
					false
				)
			end
			box(c, "Rail", Vector3.new(bx, top + 2.6, zf + 2.75), Vector3.new(bw, 0.3, 0.3), C.iron, METAL, false)
		end
	end
	local pick = rng:NextNumber()
	local roofTop
	if pick < 0.28 then
		roofTop = flatRoof(c, x0, z0, w + 1, d + 1, y, 1.6)
	elseif pick < 0.52 then
		-- stepped stone gable to the street with a low roof behind it
		local rh = math.min(w * 0.3, 7)
		local cf0 = c.cf
		c.cf = cf0 * CFrame.new(x0, 0, z0) * CFrame.Angles(0, math.pi / 2, 0)
		roofTop = gableRoof(c, 0, 0, d + 1.2, w + 1.2, y, rh, false)
		c.cf = cf0
		local steps = 3
		for k = 0, steps - 1 do
			local sw = (w + 1.4) * (1 - k / steps)
			local sh = (rh + 1) / steps
			for _, sz in { -1, 1 } do
				box(
					c,
					"CrowStep",
					Vector3.new(x0, y + 1 + sh * (k + 0.5), z0 + sz * (d / 2 + 0.2)),
					Vector3.new(sw, sh, 1.6),
					C.stoneLight,
					STONE,
					true
				)
			end
		end
		finial(c, Vector3.new(x0, y + rh + 2.8, z0 + d / 2 + 0.2), 1)
		panel(c, x0, y + 1 + rh * 0.35, z0 + d / 2 + 1.05, 0, 1, 2.6)
	elseif pick < 0.76 then
		roofTop = hipRoof(c, x0, z0, w + 2, d + 2, y, math.min(w, d) * rng:NextNumber(0.14, 0.22))
	else
		roofTop = leanTo(c, x0, z0, w + 1, d + 1, y)
	end
	local sxs = if rng:NextNumber() < 0.5 then -1 else 1
	local n = rng:NextInteger(1, 3)
	local bw = 2.6 + 1.7 * n
	cluster(c, r.x0 + sxs * (r.w / 2 - bw / 2 - 0.4), r.z0 - r.d / 2 + 2.2, n, top, roofTop + rng:NextNumber(3, 7))
	if tiers >= 2 and rng:NextNumber() < 0.25 then
		local tx, tz = r.x0 - sxs * (r.w / 2 - 3.5), r.z0 - r.d / 2 + 3.5
		box(c, "Tower", Vector3.new(tx, (top + y + 8) / 2, tz), Vector3.new(7, y + 8 - top, 7), accent, STONE, true)
		box(c, "TowerBand", Vector3.new(tx, y + 7.6, tz), Vector3.new(7.8, 0.8, 7.8), C.bronze, METAL, false)
		window(c, tx, y + 4, tz + 3.55, 0, 1, 1.6, 3)
		hipRoof(c, tx, tz, 8.4, 8.4, y + 8, 3.4)
	elseif r.w > 27 and rng:NextNumber() < 0.6 then
		local n2 = rng:NextInteger(1, 2)
		local bw2 = 2.6 + 1.7 * n2
		cluster(
			c,
			r.x0 - sxs * (r.w / 2 - bw2 / 2 - 0.4),
			r.z0 - r.d / 2 + 2.2,
			n2,
			top,
			roofTop + rng:NextNumber(1, 4)
		)
	end
end

-- bastion house: low battered block with a heavy overhanging armoured roof and horn finials
function A.bastion(c: Ctx, s: Spec)
	local r = roomFor(s, 13)
	local top = shell(c, r, C.stone, 6)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	if r.doorX then
		doorway(c, r.doorX :: number, r.z0 + r.d / 2, false, DOOR_STYLES[c.rng:NextInteger(1, #DOOR_STYLES)])
	end
	band(c, r.x0, r.z0, r.w, r.d, 6.4, 0.8, 0.4, C.basalt, ROCK, false, r.doorX)
	local upper = s.tall > 30
	local y = top
	if upper then
		box(c, "Tier", Vector3.new(r.x0, y + 4, r.z0), Vector3.new(r.w - 1, 8, r.d - 1), C.stoneCool, STONE, true)
		for _, sg in { -1, 1 } do
			window(c, r.x0 + sg * r.w * 0.22, y + 4, r.z0 + (r.d - 1) / 2 + 0.05, 0, 1, 2.4, 3.4)
		end
		y += 8
	end
	box(
		c,
		"Eave",
		Vector3.new(r.x0, y + 0.75, r.z0),
		Vector3.new(r.w + 4, 1.5, r.d + 4),
		C.iron,
		Enum.Material.DiamondPlate,
		true
	)
	box(c, "EaveTrim", Vector3.new(r.x0, y + 0.1, r.z0), Vector3.new(r.w + 4.3, 0.5, r.d + 4.3), C.bronze, METAL, false)
	local ry = if c.rng:NextNumber() < 0.7
		then hipRoof(c, r.x0, r.z0, r.w + 2, r.d + 2, y + 1.5, math.min(r.w, r.d) * 0.16)
		else flatRoof(c, r.x0, r.z0, r.w + 2, r.d + 2, y + 1.5, 1.4)
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			local a = Vector3.new(r.x0 + sx * (r.w / 2 + 1.6), y + 1.8, r.z0 + sz * (r.d / 2 + 1.6))
			horn(c, a, Vector3.new(sx, 0, sz).Unit, 1)
		end
	end
	local sx = if (r.doorX or 0) >= r.x0 then -1 else 1
	stack(c, r.x0 + sx * (r.w / 2 - 2.5), r.z0 - r.d / 2 + 3, 4.5, top, ry + 5, true)
	window(c, r.x0 - sx * (r.w / 2 + 0.05), 7.5, r.z0, -sx, 0, 2, 3.4)
end

-- foundry: tall hall, flat parapet roof, two boiler domes, a round stack and pipework, furnace glow slot
function A.foundry(c: Ctx, s: Spec)
	local r = roomFor(s, 16)
	local top = shell(c, r, C.stoneCool, 4.5)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	piers(c, r, 3.4, 16, C.stone)
	if r.doorX then
		doorway(c, r.doorX :: number, r.z0 + r.d / 2, true)
	end
	local y = flatRoof(c, r.x0, r.z0, r.w + 1, r.d + 1, top, 1.8, 5)
	local dd = math.clamp(math.min(r.w, r.d) * 0.3, 7, 12)
	local d1 = Vector3.new(r.x0 - r.w * 0.22, 0, r.z0 + r.d * 0.05)
	local d2 = Vector3.new(r.x0 + r.w * 0.18, 0, r.z0 - r.d * 0.12)
	dome(c, d1.X, d1.Z, top + 0.8, dd)
	dome(c, d2.X, d2.Z, top + 0.8, dd * 0.8)
	local sx = r.x0 + (r.w / 2 - 4)
	local sz = r.z0 - r.d / 2 + 4
	roundStack(c, sx, sz, 6, top, y + 24)
	local py = top + dd * 0.3 + 1.5
	pipe(c, { Vector3.new(d1.X, py, d1.Z), Vector3.new(d2.X, py, d1.Z), Vector3.new(d2.X, py, d2.Z) }, 1.2)
	pipe(c, { Vector3.new(d2.X, py + 1, d2.Z), Vector3.new(sx, py + 1, d2.Z), Vector3.new(sx, py + 1, sz + 3) }, 1.2)
	local zf = r.z0 + r.d / 2
	for _, sg in { -1, 1 } do
		local px = (r.doorX or r.x0) + sg * 11.5
		if math.abs(px - r.x0) < r.w / 2 - 5 then
			box(c, "FurnaceSlot", Vector3.new(px, 9, zf + 0.15), Vector3.new(5, 1.6, 0.3), C.ember, NEON, false)
			box(c, "FurnaceSlot", Vector3.new(px, 9, zf + 0.35), Vector3.new(6, 2.6, 0.3), C.basalt, ROCK, false)
		end
	end
	hearth(c, r.x0, r.z0 - r.d / 2 + T + 0.8, 1)
end

-- guild hall: symmetrical, tall stepped parapet gable front with a great emblem, buttress piers and banners
function A.guildhall(c: Ctx, s: Spec)
	local huge = math.min(s.w, s.d) > 50
	local r = roomFor(s, if huge then 26 else 18)
	local top = shell(c, r, C.stoneLight, 4)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	local zf = r.z0 + r.d / 2
	local dx = r.doorX or r.x0
	for _, x in { r.x0 - r.w / 2 + 1.5, r.x0 + r.w / 2 - 1.5, dx - 9.5, dx + 9.5 } do
		box(c, "Buttress", Vector3.new(x, 10, zf + 1), Vector3.new(2.6, 20, 2), C.stone, STONE, true)
		wedge(
			c,
			"Buttress",
			Vector3.new(x, 3, zf + 2.6),
			Vector3.zAxis,
			Vector3.new(2.6, 6, 1.2),
			C.basaltMid,
			STONE,
			true
		)
		box(c, "Trim", Vector3.new(x, 20.4, zf + 1), Vector3.new(3.2, 0.8, 2.6), C.basalt, ROCK, false)
	end
	if r.doorX then
		doorway(c, dx, zf, true)
		for _, sg in { -1, 1 } do
			banner(c, dx + sg * 9.5, 17, zf + 2, 1, 7)
		end
	end
	local rh = math.min(r.w, r.d) * 0.3
	local cf0 = c.cf
	c.cf = cf0 * CFrame.new(r.x0, 0, r.z0) * CFrame.Angles(0, math.pi / 2, 0)
	local ry = gableRoof(c, 0, 0, r.d + 2, r.w + 2, top, rh, true)
	c.cf = cf0
	local ew = if huge then r.w * 0.18 else math.min(r.w * 0.34, 7)
	if huge then
		local n = math.floor(r.d / 13)
		for k = 1, n do
			local z = r.z0 - r.d / 2 + k * r.d / (n + 1)
			for _, sg in { -1, 1 } do
				local x = r.x0 + sg * (r.w / 2 + 1)
				box(c, "Buttress", Vector3.new(x, top / 2, z), Vector3.new(2, top, 3), C.stone, STONE, true)
				wedge(
					c,
					"Buttress",
					Vector3.new(x + sg * 1.6, 3.5, z),
					Vector3.new(sg, 0, 0),
					Vector3.new(3, 7, 1.2),
					C.basaltMid,
					STONE,
					true
				)
				window(c, r.x0 + sg * (r.w / 2 + 0.05), top * 0.55, z + r.d / (n + 1) / 2, sg, 0, 2.4, 6)
			end
		end
	end
	mk(
		c,
		"Part",
		"Emblem",
		CFrame.new(r.x0, top + rh * 0.45, zf + 1.4) * CFrame.Angles(0, 0, math.rad(45)),
		Vector3.new(ew, ew, 0.8),
		C.basalt,
		ROCK,
		false
	)
	mk(
		c,
		"Part",
		"Emblem",
		CFrame.new(r.x0, top + rh * 0.45, zf + 1.85) * CFrame.Angles(0, 0, math.rad(45)),
		Vector3.new(ew * 0.55, ew * 0.55, 0.2),
		C.glow,
		NEON,
		false
	)
	for _, sg in { -1, 1 } do
		swordRelief(
			c,
			CFrame.new(r.x0, top + rh * 0.45, zf + 2.05 + (sg + 1) * 0.15) * CFrame.Angles(0, 0, sg * math.rad(40)),
			ew * 1.5
		)
	end
	box(c, "Chevron", Vector3.new(r.x0, top - 0.6, zf + 0.25), Vector3.new(r.w, 1.2, 0.5), C.bronze, METAL, false)
	for _, sg in { -1, 1 } do
		box(
			c,
			"GableFinial",
			Vector3.new(r.x0 + sg * (r.w / 2), ry - rh + 2.4, zf + 1),
			Vector3.new(2.2, 2.6, 2.2),
			C.stoneLight,
			STONE,
			false
		)
		ball(c, "GableFinial", Vector3.new(r.x0 + sg * (r.w / 2), ry - rh + 4.2, zf + 1), 1.6, C.bronze, METAL, false)
	end
	box(c, "GableFinial", Vector3.new(r.x0, ry + 1.4, zf + 1), Vector3.new(2.6, 2.8, 2.6), C.stoneLight, STONE, false)
	beast(c, r.x0, ry + 2.6, zf + 1, 0.8)
	if math.min(r.w, r.d) > 50 then
		local th = math.max(ry + 14, s.tall * 0.72)
		for _, sg in { -1, 1 } do
			local tx, tz = r.x0 + sg * (r.w / 2 - 6), r.z0 - r.d / 2 + 6
			box(c, "Tower", Vector3.new(tx, th / 2, tz), Vector3.new(12, th, 12), C.stone, STONE, true)
			courses(c, tx, tz, 12, 12, top, th - 2, nil, true)
			window(c, tx, th - 10, tz + 6.05, 0, 1, 2, 5)
			box(c, "Corbel", Vector3.new(tx, th + 0.8, tz), Vector3.new(14, 1.6, 14), C.basalt, ROCK, true)
			local ty = flatRoof(c, tx, tz, 14.4, 14.4, th + 1.6, 1.6, 3.6)
			hipRoof(c, tx, tz, 9, 9, ty + 1, 5)
			stack(c, tx, tz, 2.4, ty + 6, ty + 9, false)
		end
	end
end

-- market hall: open arcade of stone piers carrying a heavy upper hall and a broad hipped roof
function A.market(c: Ctx, s: Spec)
	local w, d = s.w - 2, s.d - 2
	local x0, z0 = 0, -1
	plinth(c, 0, 0, s.w, s.d, s.gy)
	local ph = 13
	local dx = s.doorX or 0
	local n = math.max(2, math.floor(w / 10))
	for i = 0, n do
		local x = x0 - w / 2 + 1.5 + (w - 3) * i / n
		for _, sz in { -1, 1 } do
			if not (sz > 0 and math.abs(x - dx) < 6) then
				box(
					c,
					"Pier",
					Vector3.new(x, ph / 2, z0 + sz * (d / 2 - 1.5)),
					Vector3.new(3, ph, 3),
					C.stone,
					STONE,
					true
				)
				box(
					c,
					"Pier",
					Vector3.new(x, 1.2, z0 + sz * (d / 2 - 1.5)),
					Vector3.new(3.8, 2.4, 3.8),
					C.basalt,
					ROCK,
					true
				)
			end
		end
	end
	local m = math.max(1, math.floor(d / 10))
	for j = 1, m - 1 do
		local z = z0 - d / 2 + 1.5 + (d - 3) * j / m
		for _, sx in { -1, 1 } do
			box(c, "Pier", Vector3.new(x0 + sx * (w / 2 - 1.5), ph / 2, z), Vector3.new(3, ph, 3), C.stone, STONE, true)
		end
	end
	box(c, "Beam", Vector3.new(x0, ph + 1, z0), Vector3.new(w, 2, d), C.basalt, ROCK, true)
	box(c, "Upper", Vector3.new(x0, ph + 6, z0), Vector3.new(w - 2, 8, d - 2), C.stoneCool, STONE, true)
	band(c, x0, z0, w - 2, d - 2, ph + 9.6, 0.8, 0.3, C.copper, METAL)
	local nwin = math.max(2, math.floor(w / 8))
	for k = 1, nwin do
		window(c, x0 - (w - 2) / 2 + (w - 2) * (k - 0.5) / nwin, ph + 6, z0 + (d - 2) / 2 + 0.05, 0, 1, 2, 3)
	end
	local ry = hipRoof(c, x0, z0, w + 2, d + 2, ph + 10, math.min(w, d) * 0.2)
	beast(c, x0, ry - 0.2, z0, math.clamp(w / 22, 1, 1.6))
	c.inside = Vector3.new(x0, 3, z0)
	c.room = { x0, z0, w - 8, d - 14, ph }
	c.lantern = Vector3.new(dx + 5, 10, z0 + d / 2 - 0.2)
	box(c, "Lantern", c.lantern :: Vector3, Vector3.new(1, 1.4, 1), C.glow, NEON, false)
	box(
		c,
		"Counter_Stall",
		Vector3.new(x0, 2, z0 - d / 2 + 4.5),
		Vector3.new(math.min(10, w * 0.3), 4, 3),
		C.basaltMid,
		STONE,
		true
	)
	table.insert(c.fires, Vector3.new(x0, 4.5, z0 - d / 2 + 4.5))
end

-- garrison: heavily battered walls, crenellated parapet, squat corner turrets, arrow slits, raised grille
function A.garrison(c: Ctx, s: Spec)
	local r = roomFor(s, 16)
	local top = shell(c, r, C.stoneCool, 7)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	if r.doorX then
		doorway(c, r.doorX :: number, r.z0 + r.d / 2, true)
		local dx = r.doorX :: number
		for i = -1, 1 do
			box(
				c,
				"Grille",
				Vector3.new(dx + i * 3.6, 13.4, r.z0 + r.d / 2 + 0.2),
				Vector3.new(0.4, 2.4, 0.4),
				C.iron,
				METAL,
				false
			)
		end
		box(c, "Grille", Vector3.new(dx, 12.4, r.z0 + r.d / 2 + 0.2), Vector3.new(11.6, 0.4, 0.4), C.iron, METAL, false)
	end
	local y = flatRoof(c, r.x0, r.z0, r.w + 1, r.d + 1, top, 2, 4)
	for _, sx in { -1, 1 } do
		local tx, tz = r.x0 + sx * (r.w / 2 - 1.5), r.z0 + r.d / 2 - 1
		if r.doorX and math.abs(tx - (r.doorX :: number)) < 9.5 then
			continue
		end
		box(c, "Turret", Vector3.new(tx, (y + 6) / 2, tz), Vector3.new(6.5, y + 6, 6.5), C.stone, STONE, true)
		wedge(
			c,
			"Batter",
			Vector3.new(tx, 3.5, tz + 3.25 + 1),
			Vector3.zAxis,
			Vector3.new(6.5, 7, 2),
			C.basaltMid,
			STONE,
			true
		)
		box(c, "TurretTop", Vector3.new(tx, y + 6.5, tz), Vector3.new(7.6, 1, 7.6), C.basalt, ROCK, false)
		for _, m in { { -1, -1 }, { -1, 1 }, { 1, -1 }, { 1, 1 } } do
			box(
				c,
				"Merlon",
				Vector3.new(tx + m[1] * 3, y + 8, tz + m[2] * 3),
				Vector3.new(1.6, 2.2, 1.6),
				C.stone,
				STONE,
				false
			)
		end
		for _, hy in { 9, 17 } do
			box(c, "Slit", Vector3.new(tx, hy, tz + 3.3), Vector3.new(0.6, 3, 0.2), C.basalt, ROCK, false)
		end
	end
	for _, sg in { -1, 1 } do
		banner(c, r.x0 + sg * (r.w / 2 - 6), top - 1, r.z0 + r.d / 2, 1, 6)
	end
end

-- watch tower: battered square shaft, corbelled top with merlons, low iron pyramid and a fire
function A.tower(c: Ctx, s: Spec)
	local r = roomFor(s, 14)
	r.w, r.d, r.z0 = math.max(s.w - 0.4, 18.4), math.max(s.d - 0.4, 18.4), 0
	if r.doorX then
		r.doorX = math.clamp(s.doorX :: number, -r.w / 2 + DOOR_W / 2 + T, r.w / 2 - DOOR_W / 2 - T)
	end
	local hasDoor = r.doorX ~= nil
	local top
	if hasDoor then
		top = shell(c, r, C.stoneCool)
		doorway(c, r.doorX :: number, r.z0 + r.d / 2)
	else
		box(c, "Wall", Vector3.new(r.x0, 7, r.z0), Vector3.new(r.w, 14, r.d), C.stoneCool, STONE, true)
		top = 14
	end
	plinth(c, 0, 0, s.w, s.d, s.gy)
	local shaftTop = math.max(top + 12, s.tall - 10)
	local sw, sd = r.w - 2, r.d - 2
	box(
		c,
		"Shaft",
		Vector3.new(r.x0, (top + shaftTop) / 2, r.z0),
		Vector3.new(sw, shaftTop - top, sd),
		C.stone,
		STONE,
		true
	)
	for _, f in { 0.45, 0.8 } do
		local yy = top + (shaftTop - top) * f
		window(c, r.x0, yy, r.z0 + sd / 2 + 0.05, 0, 1, 1.6, 3.6)
		window(c, r.x0 + sw / 2 + 0.05, yy - 4, r.z0, 1, 0, 1.2, 3)
		window(c, r.x0 - sw / 2 - 0.05, yy - 4, r.z0, -1, 0, 1.2, 3)
	end
	courses(c, r.x0, r.z0, sw, sd, top, shaftTop, nil, true)
	for _, f in { 0.3, 0.62 } do
		band(c, r.x0, r.z0, sw, sd, top + (shaftTop - top) * f, 1, 0.35, C.bronze, METAL)
	end
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			box(
				c,
				"Quoin",
				Vector3.new(r.x0 + sx * sw / 2, (top + shaftTop) / 2, r.z0 + sz * sd / 2),
				Vector3.new(1.6, shaftTop - top, 1.6),
				C.stoneLight,
				STONE,
				false
			)
		end
	end
	box(
		c,
		"Corbel",
		Vector3.new(r.x0, shaftTop + 0.8, r.z0),
		Vector3.new(sw + 2.4, 1.6, sd + 2.4),
		C.basalt,
		ROCK,
		true
	)
	local y = flatRoof(c, r.x0, r.z0, sw + 3, sd + 3, shaftTop + 1.6, 1.6, 3.5)
	local ry = hipRoof(c, r.x0, r.z0, sw - 4, sd - 4, y + 2.5, math.min(sw, sd) * 0.3)
	for _, sx in { -1, 1 } do
		for _, sz in { -1, 1 } do
			box(
				c,
				"RoofPost",
				Vector3.new(r.x0 + sx * (sw / 2 - 2.5), y + 1.25, r.z0 + sz * (sd / 2 - 2.5)),
				Vector3.new(1.2, 2.5, 1.2),
				C.iron,
				METAL,
				false
			)
		end
	end
	box(c, "Brazier", Vector3.new(r.x0, y + 0.8, r.z0), Vector3.new(3, 1.6, 3), C.bronze, METAL, false)
	ball(c, "BrazierGlow", Vector3.new(r.x0, y + 1.4, r.z0), 2.4, C.ember, NEON, false)
	table.insert(c.stacks, Vector3.new(r.x0, ry + 1, r.z0))
end

-- free-standing works chimney: battered basalt foot with a furnace mouth, square zigzag stack
function A.chimney(c: Ctx, s: Spec)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	local bw, bd = s.w - 1, s.d - 1
	box(c, "Wall", Vector3.new(0, 4, 0), Vector3.new(bw, 8, bd), C.basaltMid, STONE, true)
	for _, o in { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis } do
		local len = if o.X ~= 0 then bd else bw
		local off = if o.X ~= 0 then bw / 2 else bd / 2
		wedge(c, "Batter", o * (off + 0.6) + Vector3.new(0, 2.5, 0), o, Vector3.new(len, 5, 1.2), C.basalt, ROCK, true)
	end
	box(c, "Trim", Vector3.new(0, 8.4, 0), Vector3.new(bw + 0.8, 0.8, bd + 0.8), C.stoneLight, STONE, false)
	box(c, "FurnaceFrame", Vector3.new(0, 3, bd / 2 + 0.3), Vector3.new(4.4, 4.4, 0.6), C.basalt, ROCK, false)
	box(c, "FurnaceMouth", Vector3.new(0, 2.8, bd / 2 + 0.65), Vector3.new(3, 3, 0.15), C.ember, NEON, false)
	table.insert(c.fires, Vector3.new(0, 2.8, bd / 2 + 0.8))
	local sw = math.max(4, math.min(bw, bd) * 0.62)
	stack(c, 0, 0, sw, 8.8, math.max(24, s.tall - 3), true)
end

-- boiler works: a big riveted boiler on a stone base with a flue
function A.boilerhouse(c: Ctx, s: Spec)
	plinth(c, 0, 0, s.w, s.d, s.gy)
	local dia = math.min(s.w, s.d) * 0.7
	boiler(c, 0, 0, dia, math.max(6, s.tall - dia * 0.5 - 4))
end

DwarfKit.archetypes = A
DwarfKit.NAMES = {
	"forgehouse",
	"beasthall",
	"longhall",
	"tenement",
	"bastion",
	"foundry",
	"guildhall",
	"market",
	"garrison",
	"tower",
}

-- builds archetype `kind` into a new Folder named "Dwarf"; cf is the footprint frame (floor centre, +Z to street)
function DwarfKit.build(kind: string, cf: CFrame, spec: Spec, roof: number?): (Folder, Ctx)
	local folder = Instance.new("Folder")
	folder.Name = "Dwarf"
	local rng = Random.new(spec.seed)
	local c: Ctx = {
		cf = cf,
		parent = folder,
		rng = rng,
		n = 0,
		roof = ROOFS[roof or rng:NextInteger(1, #ROOFS)],
		stacks = {},
		fires = {},
	}
	local fn = (A :: any)[kind]
	fn(c, spec)
	return folder, c
end

return DwarfKit
