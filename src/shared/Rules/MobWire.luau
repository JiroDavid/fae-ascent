--!strict
-- where the enemies near a player are, packed small enough for an unreliable event (1000 bytes at most)
local MobWire = {}

export type Spot = { id: number, x: number, y: number, z: number, yaw: number, speed: number }

local HEAD, EACH = 8, 17
MobWire.MOST = 50
local ROUND = 2 * math.pi

-- time is the server clock, so an older packet that comes late can be thrown away
function MobWire.pack(time: number, spots: { Spot }): buffer
	assert(#spots <= MobWire.MOST, "too many enemies for one packet")
	local out = buffer.create(HEAD + #spots * EACH)
	buffer.writef64(out, 0, time)
	for i, spot in spots do
		local at = HEAD + (i - 1) * EACH
		buffer.writeu16(out, at, spot.id)
		buffer.writef32(out, at + 2, spot.x)
		buffer.writef32(out, at + 6, spot.y)
		buffer.writef32(out, at + 10, spot.z)
		buffer.writeu16(out, at + 14, math.floor(spot.yaw % ROUND / ROUND * 65536) % 65536)
		buffer.writeu8(out, at + 16, math.clamp(math.round(spot.speed * 8), 0, 255))
	end
	return out
end

function MobWire.unpack(data: buffer): (number, { Spot })
	local spots = {}
	for at = HEAD, buffer.len(data) - EACH, EACH do
		table.insert(spots, {
			id = buffer.readu16(data, at),
			x = buffer.readf32(data, at + 2),
			y = buffer.readf32(data, at + 6),
			z = buffer.readf32(data, at + 10),
			yaw = buffer.readu16(data, at + 14) / 65536 * ROUND,
			speed = buffer.readu8(data, at + 16) / 8,
		})
	end
	return buffer.readf64(data, 0), spots
end

return MobWire
