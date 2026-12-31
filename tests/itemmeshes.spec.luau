-- everything in a bag has a picture of a real model: weapons by type, keepsakes and armour on the body, the rest out of art/items
local ArmourMeshes = require("../src/shared/Data/ArmourMeshes")
local HeldWeapons = require("../src/shared/Data/HeldWeapons")
local ItemMeshes = require("../src/shared/Data/ItemMeshes")
local Items = require("../src/shared/Data/Items")
local Keepsakes = require("../src/shared/Data/Keepsakes")
local Loot = require("../src/shared/Data/Loot")
local Looks = require("../src/shared/Data/Looks")
local WeaponStandIns = require("../src/shared/Data/WeaponStandIns")

return {
	["every item has a model"] = function()
		for id, item in Items do
			if item.kind == "weapon" then
				local from = WeaponStandIns.meshes[item.weaponType] or item.weaponType
				assert(HeldWeapons.types[from] and HeldWeapons.types[from][item.tier] or Looks.weapons[item.weaponType], id)
			elseif item.kind == "outfit" or item.kind == "belt" or item.kind == "temper" then
				assert(Keepsakes.outfits[id] or Keepsakes.belts[id] or Keepsakes.tempers[id], id)
			elseif item.kind == "armour" then
				assert(ArmourMeshes.suits[id], id)
			else
				assert(ItemMeshes.size[item.look or id], `{id} has no model in art/items`)
			end
		end
	end,
	["no mesh is left without its item, and none is a sliver or a giant"] = function()
		for id, size in ItemMeshes.size do
			assert(Items[id], id)
			local long = math.max(size[1], size[2], size[3])
			assert(#size == 3 and math.min(size[1], size[2], size[3]) > 0.2, id)
			assert(math.abs(long - 2.2) < 0.01, `{id} is {long} studs long`)
		end
	end,
	["what enemies leave can lie on the ground"] = function()
		for kind, loot in Loot do
			for _, drop in loot.drops do
				assert(ItemMeshes.size[Items[drop.item].look or drop.item], `{kind} leaves {drop.item}`)
			end
		end
	end,
	["both assets are uploaded or neither"] = function()
		assert((ItemMeshes.MODEL == 0) == (ItemMeshes.TEXTURE == 0), "meshes without their colours are white")
	end,
}
