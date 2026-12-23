-- writes art/combat/guards.json, the guard of every weapon as the game stands in it (src/shared/Data/Swings.luau),
-- and of every race whose kit has a stance.ready. Clips start and end where idle and walking pick up. Run from the repo
-- root when a guard or a stance changes, then export the race again:
--   lune run art/combat/guards.luau
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local Swings = require("../../src/shared/Data/Swings")

local KitIndex = require("../../src/shared/Data/KitIndex")
local Stance = require("../../src/shared/Rules/Stance")

-- a flat foot stays the four numbers it always was, only a raised heel is a fifth
local function foot(f)
	return if (f[5] or 0) == 0 then { f[1], f[2], f[3] or 0, f[4] or 0 } else f
end

local out = {}
local function put(name, key)
	out[name] = {
		hips = key.body,
		chest = key.chest,
		right = key.right,
		left = key.left,
		grip = key.grip,
		right_foot = foot(key.rightFoot),
		left_foot = foot(key.leftFoot),
	}
end
for weapon, key in Swings.guards do
	put(weapon, key)
end
-- a race with a ready stance of its own: "umbral:daggers"
for race, kit in KitIndex.kits do
	if kit.stance and kit.stance.ready then
		put(`{race}:{kit.weapon}`, Stance.guard(kit.weapon, race))
	end
end
fs.writeFile("art/combat/guards.json", serde.encode("json", out, true) .. "\n")
