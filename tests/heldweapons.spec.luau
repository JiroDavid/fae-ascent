local HeldWeapons = require("../src/shared/Data/HeldWeapons")
local WeaponTypes = require("../src/shared/Data/WeaponTypes")
local Items = require("../src/shared/Data/Items")
local Looks = require("../src/shared/Data/Looks")
local WeaponStandIns = require("../src/shared/Data/WeaponStandIns")

-- built of parts until they have a model, see docs/combat/WEAPON_TYPES.md
local PARTS = { umbrella = true, fan = true, spear = true }

local TIERS = { "wood", "iron", "fae" }

return {
	["every weapon type has a mesh set in every tier"] = function()
		for kind in WeaponTypes do
			if PARTS[kind] then
				assert(Looks.weapons[kind] and #Looks.weapons[kind].pieces > 0, `{kind} has nothing to show`)
				continue
			end
			local from = WeaponStandIns.meshes[kind] or kind
			for _, tier in TIERS do
				local set = HeldWeapons.types[from] and HeldWeapons.types[from][tier]
				assert(set and #set > 0, `{kind} {tier} has no meshes`)
			end
		end
	end,
	["every item tier has meshes"] = function()
		for id, item in Items do
			if item.weaponType and not PARTS[item.weaponType] then
				local tier = item.tier or "wood"
				assert(HeldWeapons.types[WeaponStandIns.meshes[item.weaponType] or item.weaponType][tier], `{id} has no {tier} meshes`)
			end
		end
	end,
	["sizes are real and textured pieces carry a map"] = function()
		for kind, tiers in HeldWeapons.types do
			for tier, set in tiers do
				for _, m in set do
					assert(#m.size == 3 and #m.at == 3, `{m.mesh} needs three numbers`)
					for _, v in m.size do
						assert(v > 0.01 and v < 9, `{m.mesh} size {v}`)
					end
					assert(m.glow or m.texture, `{m.mesh} has neither a map nor glow`)
					assert(string.find(m.mesh, kind == "sword_shield" and "^HW_s" or ("^HW_" .. kind)), m.mesh)
					assert(string.find(m.mesh, tier, 1, true), `{m.mesh} is filed under {tier}`)
				end
			end
		end
	end,
	["glow stays small"] = function()
		for _, tiers in HeldWeapons.types do
			for tier, set in tiers do
				for _, m in set do
					if m.glow then
						assert(tier == "fae", `{m.mesh}: only fae pieces glow`)
						-- a glow mesh may hold two tiny gems far apart (pommel and head), so check its cross-section
						local s = table.clone(m.size)
						table.sort(s)
						assert(s[1] < 0.25 and s[2] < 0.25, `{m.mesh} glow is too big`)
					end
				end
			end
		end
	end,
	["the hand holds the grip"] = function()
		-- the hand (origin) sits inside the bounds of the main mesh, so no weapon floats off the hand
		for kind, tiers in HeldWeapons.types do
			for tier, set in tiers do
				local main = set[1]
				for i = 1, 3 do
					local lo, hi = main.at[i] - main.size[i] / 2, main.at[i] + main.size[i] / 2
					assert(lo <= 0.05 and hi >= -0.05, `{kind} {tier} misses the hand on axis {i}`)
				end
			end
		end
	end,
	["meshes reach as far as the swing trail"] = function()
		for kind, tiers in HeldWeapons.types do
			local look = Looks.weapons[kind]
			local to = look and look.edge and look.edge[2]
			if to then
				for tier, set in tiers do
					local main = set[1]
					local tip = -(main.at[3] - main.size[3] / 2)
					assert(math.abs(tip - to) < 1.2, `{kind} {tier} tip {tip} vs trail {to}`)
				end
			end
		end
	end,
	["a tier never outruns the item's stats"] = function()
		-- the look is a promise: training gear stays wood, iron and fae only on items that hit harder than training
		local base = 0
		for _, item in Items do
			if item.training then
				base = math.max(base, item.attack or 0)
			end
		end
		for id, item in Items do
			if item.kind == "weapon" then
				local tier = item.tier or "wood"
				if item.training then
					assert(tier == "wood", `{id} is training gear with tier {tier}`)
				elseif tier ~= "wood" then
					assert((item.attack or 0) > base, `{id} is {tier} but hits no harder than training ({item.attack})`)
				end
			end
		end
	end,
	["the shield rides the left hand"] = function()
		for _, tier in TIERS do
			local left = false
			for _, m in HeldWeapons.types.sword_shield[tier] do
				left = left or m.left == true
			end
			assert(left, `sword_shield {tier} has no shield`)
		end
	end,
}
