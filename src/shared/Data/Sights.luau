--!strict
-- places worth a walk. Whoever stands within r of the middle, and not on another floor, has seen one
-- (server/Services/SightService). Heights and the way on foot from the dock were measured in the built place on
-- 2027-01-02, all but the lighthouse, the caldera and the east knoll of Moonmere, which nobody can walk to
-- dock: where to go ashore for it, when another dock is nearer across the water
export type Sight = { name: string, island: string, x: number, y: number, z: number, r: number, dock: string? }

local function at(island: string, name: string, x: number, y: number, z: number, r: number, dock: string?): Sight
	return { name = name, island = island, x = x, y = y, z = z, r = r, dock = dock }
end

return {
	fountain = at("City of Aster", "Star Fountain", 300, 173, 10, 28),
	cathedral = at("City of Aster", "Cathedral of the Star", -178, 141, -240, 32),
	castle = at("City of Aster", "Aster Castle", 780, 236, -28, 36),
	star_tower = at("City of Aster", "Star Tower", 974, 234, 133, 32),
	tower_gate = at("City of Aster", "Tower Gate", 311, 143, -305, 26),
	great_tree = at("Elderwood", "Roots of Sylvareth", -5600, 157, -38, 40),
	leaf_shrine = at("Elderwood", "Leaf Shrine", -5452, 136, -160, 30),
	elder_stage = at("Elderwood", "Melodin Stage", -5048, 42, 326, 32),
	mossvale = at("Elderwood", "Mossvale", -5370, 137, -816, 40),
	northfield = at("Elderwood", "Northfield", -5088, 52, -372, 40),
	cloister_bell = at("Elderwood", "Cloister Bell", -6766, 82, 146, 45),
	forge_market = at("The Forge", "Ember Market", 1997, 57, -3773, 34),
	bell_square = at("The Forge", "Bell Square", 1557, 45, -3807, 32),
	foundry = at("The Forge", "Foundry Square", 2355, 65, -3473, 36),
	ember_shrine = at("The Forge", "Ember Shrine", 1444, 49, -3955, 34),
	lantern_hill = at("Moonmere", "Lantern Hill", 2345, 10, 5320, 36),
	moon_shrine = at("Moonmere", "Moon Shrine", 2300, 52, 5466, 30),
	moon_temple = at("Moonmere", "Moon Temple", 2640, 55, 5440, 36),
	sea_stacks = at("Moonmere", "Eastern Shore", 2940, 10, 5260, 45),
	causeway = at("Moonmere", "Causeway Gate", 1976, 9, 3694, 40),
	willow_canal = at("Moonmere", "Willow Canal", 1545, 10, 4468, 40, "lake"),
	academy_isle = at("Moonmere", "Academy Isle", 2355, 12, 4370, 40),
} :: { [string]: Sight }
