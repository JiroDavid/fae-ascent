--!strict
-- the wallow of the boars in Boar Woods and, north of it, the overgrown stretch of the spitters. World studs, x east,
-- z south. Built from pieces already in the place (server/Map/BoarHome), checked in tests/boarhome.spec
local HomeLife = require("./HomeLife")

local BoarSite = {}

local CX, CZ, H, SUNK = -4853, 964, 49, 1.6

BoarSite.middle = { CX, H - SUNK, CZ }
BoarSite.HEIGHT, BoarSite.SUNK = H, SUNK

-- the bowl: flat to floor, up to the dry ring at lip. Mud to mud. Nothing stands within clear
BoarSite.bowl = { floor = 12, lip = 16.5, mud = 16, clear = 18 }
-- flat to r, running out into the old ground over feather
BoarSite.level = { r = 36, feather = 16 }
-- trees and rocks of the old wood give way this near: the sky is open over the fight
BoarSite.open = { tree = 44, giant = 66, small = 35 }
-- and this near a piece of cover in the spitters' stretch
BoarSite.path = 11

local function smooth(t: number): number
	return t * t * (3 - 2 * t)
end

-- the height the ground goes to and how far it goes there
function BoarSite.target(x: number, z: number): (number, number)
	local d = math.sqrt((x - CX) ^ 2 + (z - CZ) ^ 2)
	local weight = math.clamp((BoarSite.level.r + BoarSite.level.feather - d) / BoarSite.level.feather, 0, 1)
	local bowl = BoarSite.bowl
	local up = math.clamp((d - bowl.floor) / (bowl.lip - bowl.floor), 0, 1)
	return H - SUNK * (1 - smooth(up)), weight
end

function BoarSite.ground(x: number, z: number, was: number): number
	local target, weight = BoarSite.target(x, z)
	return was + (target - was) * weight
end

-- the home life of the boar here (Data/HomeLife), from the middle: wallowing, rubbing on the snag, rooting
BoarSite.life = {
	rest = { { -3, 16 }, { -12, 13 }, { 8, 17 } },
	slots = {
		{ act = "roll", x = -2, z = 0, face = 80, way = { { -2, 13 } }, secs = { 22, 36 }, sight = 0.5, up = 0.9 },
		{
			act = "rub",
			touch = true,
			x = -20,
			z = 0,
			face = 180,
			way = { { -13, 7 } },
			secs = { 20, 34 },
			sight = 0.7,
			up = 0.5,
		},
		{ act = "dig", x = 13, z = 10, face = 216, way = {}, secs = { 24, 40 }, sight = 0.6, up = 0.5 },
		{ act = "dig", x = -10, z = 9, face = 226, way = {}, secs = { 24, 40 }, sight = 0.6, up = 0.5 },
	},
} :: HomeLife.Home

local function ring(degrees: number, radius: number): (number, number)
	local a = math.rad(degrees)
	return CX + math.cos(a) * radius, CZ + math.sin(a) * radius
end

export type Piece = { name: string, x: number, z: number, yaw: number, k: number, lift: number }

local function piece(name: string, x: number, z: number, yaw: number, k: number, lift: number?): Piece
	return { name = name, x = x, z = z, yaw = yaw, k = k, lift = lift or 0 }
end

-- pieces of Elderwood's own kit (ElderVibe in the place): trunks, stumps and torn up boulders
local elder: { Piece } = {}
-- the low wall round the wallow, open to the north (the stretch) and to the east
for i, degrees in { 34, 63, 158, 187, 216, 238, 302, 328 } do
	local x, z = ring(degrees, 30 + i % 2)
	local a = math.rad(degrees)
	local yaw = math.atan2(-math.cos(a), -math.sin(a))
	table.insert(elder, piece("ELog", x, z, yaw + (i % 3 - 1) * 0.12, 0.85 + (i % 3) * 0.1, -0.3))
end
for _, row in { { 20, 31, 1.2 }, { 252, 31, 1.4 }, { 289, 32, 1.1 }, { 198, 34, 0.9 }, { 47, 33, 0.8 } } do
	local x, z = ring(row[1], row[2])
	table.insert(elder, piece(if row[3] > 1 then "EMossRockB" else "EMossRockA", x, z, row[1], row[3], -1.2))
end
for _, row in { { 345, 24 }, { 140, 24 }, { 222, 23 } } do
	local x, z = ring(row[1], row[2])
	table.insert(elder, piece("EStump", x, z, row[1], 0.9, -0.2))
end
-- the nest under the root plate: trunks and boughs dragged into a round
local NX, NZ = CX - 8, CZ + 23
for i = 0, 5 do
	local a = i / 6 * math.pi * 2
	table.insert(
		elder,
		piece(
			"ELog",
			NX + math.cos(a) * 4.4,
			NZ + math.sin(a) * 4.4,
			math.pi / 2 - a + (i % 2) * 0.25,
			0.36 + (i % 3) * 0.05,
			-0.35
		)
	)
end
BoarSite.nest = { NX, NZ }

-- cover in the spitters' stretch: a fallen trunk across the line of shots and a boulder at one end
BoarSite.covers = { { -4842, 924 }, { -4872, 892 }, { -4843, 855 }, { -4884, 848 }, { -4864, 812 } }
for i, at in BoarSite.covers do
	local side = if i % 2 == 0 then 1 else -1
	table.insert(elder, piece("ELog", at[1], at[2], side * 0.3, 1.15 + (i % 3) * 0.1, -0.4))
	table.insert(elder, piece("EMossRockB", at[1] + side * 12, at[2] - 3, i * 1.7, 1.15, -1))
end
BoarSite.elder = elder

-- pieces cut from the old homes' own kits (Data/Arenas), bigger: kit, part, x, z, yaw, scale, lift, and the point of
-- the kit that lands on x, z
export type Cut = {
	kit: string,
	part: string,
	x: number,
	z: number,
	yaw: number,
	k: number,
	lift: number,
	pivot: { number },
}

local function cut(
	kit: string,
	part: string,
	x: number,
	z: number,
	yaw: number,
	k: number,
	lift: number,
	pivot: { number }
): Cut
	return { kit = kit, part = part, x = x, z = z, yaw = yaw, k = k, lift = lift, pivot = pivot }
end

-- the landmark: the tree it undermined, its root plate on end over the nest, seen from the edge of the woods
local PX, PZ = CX - 12, CZ + 31
local PLATE = math.rad(24.8) - math.atan2(CZ - PZ, CX - PX)
local FOOT = { -3.6, 0, -8.5 }
BoarSite.plate = { PX, PZ }

local cuts: { Cut } = {
	cut("HomeBoar", "Roots", PX, PZ, PLATE, 2.8, -0.5, FOOT),
	cut("HomeBoar", "Fallen", PX, PZ, PLATE, 2.8, -0.5, FOOT),
	-- the torn up earth round the wallow
	cut("HomeBoar", "Earth", CX, CZ, 0.4, 1.9, -0.2, { 0, 0, -1 }),
}
-- snags rubbed bare
for _, row in
	{ { "SnagA", 180, 23.5, 1.3, 9.6, -8.6 }, { "SnagB", 40, 25, 1.5, -10.8, -1.5 }, { "SnagC", 232, 26, 1.7, 4.5, 9 } }
do
	local x, z = ring(row[2] :: number, row[3] :: number)
	table.insert(
		cuts,
		cut("HomeBoar", row[1] :: string, x, z, 0, row[4] :: number, -0.3, { row[5] :: number, 0, row[6] :: number })
	)
end
-- briar over the trunks of the stretch
for i, at in BoarSite.covers do
	if i % 2 == 1 then
		table.insert(cuts, cut("HomeSpitter", "Briars", at[1], at[2] - 5, i * 2.1, 0.75, -0.5, { 2.4, 0, 1.1 }))
	end
end
BoarSite.cuts = cuts

-- the thickets of the Warden's kit: name, x, z, yaw, scale. They stop nobody, they close the view
local thickets: { { number } } = {}
for i, at in BoarSite.covers do
	table.insert(thickets, { at[1] - (if i % 2 == 0 then 7 else -7), at[2] - 6, i * 1.3, 0.36 + (i % 3) * 0.05 })
end
for _, degrees in { 140, 172, 202, 232, 322, 52 } do
	local x, z = ring(degrees, 39)
	table.insert(thickets, { x, z, degrees, 0.42 })
end
BoarSite.thickets = thickets

return BoarSite
