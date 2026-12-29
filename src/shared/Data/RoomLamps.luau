--!strict
-- light for the rooms that had too little of it: client/RoomLamps hangs it up while the player is in the room. Where the
-- lamps are is in RoomLampData, found by a scan of the place (docs/ROOM_LAMPS.md). Each one sits at a hearth, a lantern,
-- a chandelier or a window that is there already; a room without any of these gets a small lantern of its own
local RoomLampData = require("./RoomLampData")

local RoomLamps = {}

-- false takes all of it away again
RoomLamps.on = true

export type Lamp = { x: number, y: number, z: number, range: number, bright: number, rod: number }
export type Room = {
	name: string,
	island: string,
	x: number,
	y: number,
	z: number,
	turn: number,
	w: number,
	h: number,
	d: number,
	lamps: { Lamp },
	-- lamps of the place itself, which reach further while somebody is in the room
	wide: { { number } },
}

-- a room lamp of the place reaches this much further, no further than FAR, and burns at least so bright
RoomLamps.WIDER, RoomLamps.FAR, RoomLamps.LEAST = 1.5, 34, 0.8
-- how far outside the last floor cell one still counts as in the room, sideways and up
RoomLamps.EDGE, RoomLamps.OVER = 0.5, 1.5
-- the lanterns hang from further off already, or one would see them appear
RoomLamps.HANG, RoomLamps.DROP = 90, 130

-- the light each island has in its rooms, and the metal of its lanterns
RoomLamps.look = {
	Aster = { light = { 255, 200, 140 }, metal = { 58, 54, 52 } },
	Elderwood = { light = { 255, 184, 104 }, metal = { 92, 62, 38 } },
	Forge = { light = { 255, 160, 90 }, metal = { 44, 41, 43 } },
	Moonmere = { light = { 255, 196, 140 }, metal = { 46, 40, 58 } },
} :: { [string]: { light: { number }, metal: { number } } }

function RoomLamps.read(data: { [string]: { { any } } }): { Room }
	local out: { Room } = {}
	for island, rows in data do
		for _, r in rows do
			local lamps: { Lamp } = {}
			for _, l in r[9] do
				table.insert(lamps, { x = l[1], y = l[2], z = l[3], range = l[4], bright = l[5], rod = l[6] })
			end
			table.insert(out, {
				name = r[1],
				island = island,
				x = r[2],
				y = r[3],
				z = r[4],
				turn = math.rad(r[5]),
				w = r[6],
				h = r[7],
				d = r[8],
				lamps = lamps,
				wide = r[10],
			})
		end
	end
	return out
end

RoomLamps.rooms = RoomLamps.read(RoomLampData)

function RoomLamps.inside(room: Room, x: number, y: number, z: number): boolean
	local dx, dz = x - room.x, z - room.z
	if y < room.y - RoomLamps.OVER or y > room.y + room.h + RoomLamps.OVER then
		return false
	end
	local c, s = math.cos(room.turn), math.sin(room.turn)
	return math.abs(dx * c + dz * s) <= room.w / 2 + RoomLamps.EDGE
		and math.abs(dz * c - dx * s) <= room.d / 2 + RoomLamps.EDGE
end

return RoomLamps
