local fs = require("@lune/fs")
local ArenaData = require("../src/server/Map/ArenaData")
local Gate = require("../src/shared/Data/TowerGate")
local GateState = require("../src/shared/Rules/GateState")
local Map = require("../src/shared/Data/MapLayout")
local Quests = require("../src/shared/Data/Quests")

local kit = ArenaData.kits.TowerGate
local yaw = math.rad(Gate.yaw)

-- a point of the world in the space of the gate: right, and front (which is -z)
local function seen(x: number, z: number): (number, number)
	local dx, dz = x - Gate.at[1], z - Gate.at[3]
	return dx * math.cos(yaw) - dz * math.sin(yaw), dx * math.sin(yaw) + dz * math.cos(yaw)
end

-- how far a point is from the foot of the gate
local function away(x: number, z: number): number
	local a, b = seen(x, z)
	return math.sqrt(math.max(math.abs(a) - Gate.half[1], 0) ^ 2 + math.max(math.abs(b) - Gate.half[2], 0) ^ 2)
end

-- is a point inside of something solid, with so much room round it
local function solid(x: number, y: number, z: number, room: number): boolean
	for _, s in kit.solids do
		local d = { x - s[2], y - s[3], z - s[4] }
		local hit = true
		for k = 1, 3 do
			local along = d[1] * s[7 + k] + d[2] * s[10 + k] + d[3] * s[13 + k]
			hit = hit and math.abs(along) <= s[4 + k] / 2 + room
		end
		if hit then
			return true
		end
	end
	return false
end

local function story(active: { string }, done: { string })
	local q = { active = {}, done = {} }
	for _, id in active do
		assert(Quests[id], id)
		q.active[id] = 0
	end
	for _, id in done do
		assert(Quests[id], id)
		q.done[id] = true
	end
	return GateState.of(q)
end

return {
	["before the quest the gate is shut and dark"] = function()
		for _, state in { GateState.of(nil), story({}, {}), story({ "earn_supper" }, {}) } do
			assert(state.mist == "none" and not state.golem and state.shard)
		end
	end,
	["he stands there from the quest until he has walked home"] = function()
		local during = story({ "shadow_at_gate" }, { "earn_supper" })
		assert(during.mist == "moving" and during.golem and during.shard)
		local after = story({ "iron_over_wood" }, { "earn_supper", "shadow_at_gate" })
		assert(after.mist == "moving" and after.golem and not after.shard, "the shard has fallen")
		local gone = story({ "the_thorn_golem" }, { "shadow_at_gate", "the_bramble_witch" })
		assert(gone.mist == "still" and not gone.golem and not gone.shard, "Aeris says that the gate went quiet")
		local over = story({}, { "shadow_at_gate", "the_bramble_witch", "the_thorn_golem" })
		assert(over.mist == "still" and not over.golem and over.shard, "her shard fits the crack")
	end,
	["he comes, pushes and lets go, and the shard falls once and lies"] = function()
		assert(GateState.lean(0) == 0 and GateState.lean(GateState.LEAN) == 0 and GateState.lean(-1) == 0)
		assert(GateState.lean(1.8) == 1)
		local last = 0
		for i = 0, 340 do
			local lean = GateState.lean(i / 100)
			assert(math.abs(lean - last) < 0.03, "he jumps")
			last = lean
		end
		local high = 11.7
		local along, up, lies = GateState.fall(0, high)
		assert(along == 0 and up == high and not lies)
		local before = high
		for i = 1, 200 do
			local now
			along, now, lies = GateState.fall(i / 100, high)
			assert(now >= 0 and math.abs(now - before) < 0.8, "it jumps")
			before = now
		end
		assert(along == 1 and before == 0 and lies)
	end,
	["as cheap as a kit of the arenas"] = function()
		local parts = 0
		for _ in kit.parts do
			parts += 1
		end
		assert(kit.tris <= 18000, `{kit.tris} triangles`)
		assert(parts <= 10 and #kit.solids <= 14 and #kit.lights == 0)
		for _, name in { "LeafLeft", "LeafRight", "Bolt", "Lock", "Mist" } do
			assert(kit.parts[name], name)
		end
		assert(kit.parts.LeafLeft[1] < 0 and kit.parts.LeafRight[1] > 0)
	end,
	["it stands clear of the ways, of the people and of the spawn"] = function()
		for _, road in Map.roads do
			for i = 2, #road do
				local a, b = road[i - 1], road[i]
				for k = 0, 40 do
					local x, z = a[1] + (b[1] - a[1]) * k / 40, a[2] + (b[2] - a[2]) * k / 40
					assert(away(x, z) > 4.5, `a road passes at {x}, {z}`)
				end
			end
		end
		for id, npc in Map.npcs do
			assert(away(npc[1], npc[2]) > 4, `{id} stands in the gate`)
		end
		-- the spawn, the plinths of the banners, the bench and the lowest step of the fountain
		for _, p in { { 300, 60, 40 }, { 252, -30.5, 5 }, { 258, 1.5, 5 }, { 243, -14, 5 }, { 274, -20, 5 } } do
			assert(away(p[1], p[2]) > p[3], `too near to {p[1]}, {p[2]}: {away(p[1], p[2])}`)
		end
	end,
	["whoever talks to Olwen sees the bars, and she is not in front of them"] = function()
		local olwen = Map.npcs.tower_keeper
		local side, front = seen(olwen[1], olwen[2])
		assert(front < -5 and math.sqrt(side * side + front * front) < 25, `she stands at {side}, {front}`)
		-- the opening is 4.1 to each side
		assert(math.abs(side) > 5, `she hides the bars, {side}`)
		local cast = fs.readFile("src/shared/Data/NpcCast.luau")
		local at = string.match(cast, 'id = "tower_keeper".-pos = Vector3%.new%(([^%)]+)%)') :: string
		local x, _, z = string.match(at, "([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)")
		assert(tonumber(x) == olwen[1] and tonumber(z) == olwen[2], "NpcCast and MapLayout put her in two places")
	end,
	["nobody walks through it, and nobody floats in front of it"] = function()
		for x = -6, 6, 0.5 do
			for y = 0.5, 13, 0.5 do
				assert(solid(x, y, 0, 0), `a hole at {x}, {y}`)
				assert(not solid(x, y, -5.6, 0) and not solid(x, y, 4.5, 0), `something in the air at {x}, {y}`)
			end
		end
		assert(not solid(0, 7, -3.4, 0), "the bars are set back in the arch")
	end,
	["what moves inside stays inside"] = function()
		local mist = Gate.mist
		for axis, most in { 6.4, 13.4 } do
			local far = math.abs(mist.at[axis]) + mist.size[axis] / 2
			assert(far <= most, "the mist comes out of the stone")
		end
		-- a cloud is 2.8 studs wide at the end
		assert(mist.at[3] - mist.size[3] / 2 - 1.4 > Gate.hinge.z, "the mist comes through the bars")
		assert(17 * Gate.golem.size < 12, "his arch is in the roof")
	end,
	["without its ids the gate is simply not there"] = function()
		local build = fs.readFile("src/server/Map/ArenaBuild.luau")
		assert(string.find(build, 'load("TowerGate", kit)\n\tif not pieces then\n\t\treturn', 1, true))
		local client = fs.readFile("src/client/TowerGate.luau")
		assert(not string.find(client, 'WaitForChild("TowerGate"', 1, true), "it would wait for ever")
		assert(not string.find(client, "warn(", 1, true))
		local quests = fs.readFile("src/client/Quests.client.luau")
		assert(
			string.find(quests, "TowerGate.tell(p.quests)", 1, true) and not string.find(quests, "golemShadow", 1, true)
		)
	end,
}
