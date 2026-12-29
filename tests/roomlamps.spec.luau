local RoomLamps = require("../src/shared/Data/RoomLamps")

local function named(name: string, island: string)
	for _, room in RoomLamps.rooms do
		if room.name == name and room.island == island then
			return room
		end
	end
	error(`no room {name}`)
end

return {
	["every island has rooms that get light"] = function()
		local count: { [string]: number } = {}
		for _, room in RoomLamps.rooms do
			count[room.island] = (count[room.island] or 0) + 1
			assert(RoomLamps.look[room.island], room.island)
		end
		for island in RoomLamps.look do
			assert((count[island] or 0) > 0, island)
		end
	end,
	["a room gets at most three lamps, or its own reach further, never both"] = function()
		for _, room in RoomLamps.rooms do
			local what = `{room.name} at {room.x}, {room.z}`
			assert(#room.lamps <= 3, `{what}: {#room.lamps} lamps`)
			assert((#room.lamps > 0) ~= (#room.wide > 0), `{what}: lamps {#room.lamps}, widened {#room.wide}`)
		end
	end,
	["lamps are dim and short, and stay in their room"] = function()
		for _, room in RoomLamps.rooms do
			-- an aisle gets the light of the window beyond its arches
			local around = table.clone(room)
			around.w += 4
			around.d += 4
			for i, lamp in room.lamps do
				local what = `{room.name} at {room.x}, {room.z}, lamp {i}`
				assert(lamp.bright > 0 and lamp.bright <= 1, `{what}: brightness {lamp.bright}`)
				assert(lamp.range >= 14 and lamp.range <= 32, `{what}: range {lamp.range}`)
				assert(RoomLamps.inside(around, lamp.x, lamp.y, lamp.z), `{what} is outside`)
				assert(lamp.rod == 0 or lamp.y - room.y > 5, `{what}: one bumps the head on the lantern`)
				for j = i + 1, #room.lamps do
					local other = room.lamps[j]
					local far = math.sqrt((lamp.x - other.x) ^ 2 + (lamp.z - other.z) ^ 2 + (lamp.y - other.y) ^ 2)
					assert(far > 3, `{what} hangs on lamp {j}`)
				end
			end
		end
	end,
	["a turned room knows who is in it"] = function()
		local room = named("Smithy", "Forge")
		assert(RoomLamps.inside(room, 2414.4, 262, -4723.6), "the seat at the trough")
		assert(not RoomLamps.inside(room, 2434, 262, -4728), "the step before the door")
		assert(not RoomLamps.inside(room, 2414.4, 290, -4723.6), "the roof")
	end,
	["rooms widen lamps of their own"] = function()
		for _, room in RoomLamps.rooms do
			for _, l in room.wide do
				local far = math.sqrt((l[1] - room.x) ^ 2 + (l[3] - room.z) ^ 2)
				assert(far < math.max(room.w, room.d), `{room.name}: a lamp {math.round(far)} studs away`)
			end
		end
	end,
}
