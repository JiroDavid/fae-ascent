-- writes art/combat/guards.json, the guard of every weapon as the game stands in it (src/shared/Data/Swings.luau),
-- so clips start and end where idle and walking pick up. Run from the repo root when a guard changes:
--   lune run art/combat/guards.luau
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local Swings = require("../../src/shared/Data/Swings")

local out = {}
for weapon, key in Swings.guards do
	out[weapon] = {
		hips = key.body,
		chest = key.chest,
		right = key.right,
		left = key.left,
		grip = key.grip,
		right_foot = key.rightFoot,
		left_foot = key.leftFoot,
	}
end
fs.writeFile("art/combat/guards.json", serde.encode("json", out, true) .. "\n")
