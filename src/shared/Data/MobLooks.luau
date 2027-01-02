--!strict
-- a kind that looks and moves like other files of its own: its rig, clips and meshes go by the other name
local NewMobs = require("./NewMobs")

local looks = {
	cloister_oni = "cloister_oni_v2",
	wendigo_new = "wendigo_v2",
	mire_slime = "mire_slime_v2",
	mire_slime_big = "mire_slime_big_v2",
} :: { [string]: string }

for new, old in NewMobs.like do
	looks[new] = looks[old] or old
end

return looks
