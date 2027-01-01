--!strict
-- a set's weapons must stand in for the iron ones without moving a hit box: same reach and grip
local HeldWeapons = require("../src/shared/Data/HeldWeapons")
local SetWeapons = require("../src/shared/Data/SetWeapons")

local TYPES = { "greatsword", "sword_shield", "rapier", "claws", "scythe", "hammer" }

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

tests["night meshes have their own names, sheets and both shapes"] = function()
	for _, group in { SetWeapons.night, HeldWeapons.night } do
		for kind, tiers in group do
			for tier, rows in tiers do
				local shapes: { [string]: boolean } = {}
				local left = false
				for _, row in rows do
					assert(string.find(row.mesh, "_%a%d%d$"), row.mesh)
					assert(row.full, row.mesh)
					shapes[row.form or ""] = true
					left = left or row.left == true
				end
				if kind == "umbrella" or kind == "fan" then
					assert(shapes.open and shapes.closed, `{kind} {tier} lacks a shape`)
				elseif kind == "dual_blades" then
					assert(left, `{kind} {tier} has no left blade`)
				end
			end
		end
	end
	for _, tiers in SetWeapons.night do
		for _, row in tiers.warden do
			assert(SetWeapons.maps[SetWeapons.atlas[row.mesh]], row.mesh)
		end
	end
end

tests["night meshes reach as far as their swing trail"] = function()
	for kind, tiers in HeldWeapons.night do
		for tier, rows in tiers do
			local tip = rows[1].size[3] / 2 - rows[1].at[3]
			assert(math.abs(tip - HeldWeapons.edges[kind][2]) < 1.2, `{kind} {tier} tip {tip}`)
		end
	end
end

tests["every night mesh in hand can be rebuilt in the lab"] = function()
	local CombatMeshes = require("../src/shared/Data/CombatMeshes")
	local known: { [string]: boolean } = {}
	for _, entry in CombatMeshes.list do
		known[entry.name] = true
	end
	for _, tiers in HeldWeapons.night do
		for _, rows in tiers do
			for _, row in rows do
				assert(known[row.mesh], row.mesh)
			end
		end
	end
	for _, rows in HeldWeapons.sheaths do
		for _, row in rows do
			assert(known[row.mesh], row.mesh)
		end
	end
end

return tests
