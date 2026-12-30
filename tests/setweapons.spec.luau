--!strict
-- a set's weapons must stand in for the iron ones without moving a hit box: same reach and grip
local HeldWeapons = require("../src/shared/Data/HeldWeapons")
local SetWeapons = require("../src/shared/Data/SetWeapons")

local TYPES = { "greatsword", "sword_shield", "daggers", "rapier", "claws", "staff", "scythe", "lute", "hammer" }

local tests = {}

tests["every weapon type has a warden model beside its iron one"] = function()
	for _, kind in TYPES do
		local rows = SetWeapons.types[kind] and SetWeapons.types[kind].warden
		assert(rows, kind)
		assert(#rows == #HeldWeapons.types[kind].iron, `{kind} mesh count`)
		for i, row in rows do
			local iron = HeldWeapons.types[kind].iron[i]
			assert((row.left == true) == (iron.left == true), `{kind} hand`)
			assert(row.mesh ~= iron.mesh, `{kind} name`)
		end
	end
end

tests["every warden mesh is on one of the two sheets, which have all their maps"] = function()
	for _, kind in TYPES do
		for _, row in SetWeapons.types[kind].warden do
			local key = (SetWeapons.atlas :: any)[row.mesh]
			local maps = key and (SetWeapons.maps :: any)[key]
			assert(maps, row.mesh)
			for _, map in { "color", "normal", "roughness", "metalness" } do
				assert(type(maps[map]) == "number", `{row.mesh} {map}`)
			end
		end
	end
end

tests["warden reach and width stay with the iron ones"] = function()
	for _, kind in TYPES do
		for i, row in SetWeapons.types[kind].warden do
			local iron = HeldWeapons.types[kind].iron[i]
			-- y is the width across the edge, z the length; thickness is free, root grows round it
			for _, axis in { 2, 3 } do
				local ratio = row.size[axis] / iron.size[axis]
				assert(ratio > 0.88 and ratio < 1.12, `{kind} size {axis}: {ratio}`)
			end
			local far = row.at[3] - row.size[3] / 2
			local ironFar = iron.at[3] - iron.size[3] / 2
			assert(math.abs(far - ironFar) < 0.2, `{kind} reach {far} against {ironFar}`)
		end
	end
end

return tests
