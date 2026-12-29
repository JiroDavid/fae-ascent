-- writes art/combat/gaits.json: the walk and run of the weapons the movement clips start from and hand over to, sampled
-- over one cycle straight ahead, in the terms of clip.py. Run from the repo root when Data/Gaits.luau changes:
--   lune run art/combat/gaits.luau
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local Gaits = require("../../src/shared/Data/Gaits")
local Gait = require("../../src/shared/Rules/Gait")

local STEPS = 40
local function short(v)
	if type(v) == "number" then
		return math.round(v * 1000) / 1000
	end
	local out = {}
	for i, x in v do
		out[i] = short(x)
	end
	return out
end
local out = {}
for _, weapon in { "blade", "daggers", "staff", "greatsword" } do
	local style = Gaits.of(weapon)
	for _, pace in { "walk", "run" } do
		local s = if pace == "walk" then style.walk else style.run
		local poses = {}
		for i = 0, STEPS - 1 do
			local key = Gait.step(s, i / STEPS, 0, -1, 1)
			table.insert(poses, short({
				hips = key.body,
				chest = key.chest,
				right = key.right,
				left = key.left,
				grip = key.grip,
				right_foot = key.rightFoot,
				left_foot = key.leftFoot,
			}))
		end
		out[`{weapon}:{pace}`] = { rate = s.rate, stride = s.stride, duty = s.duty, poses = poses }
	end
end
fs.writeFile("art/combat/gaits.json", serde.encode("json", out, false) .. "\n")
