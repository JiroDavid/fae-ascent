-- the four armours as everybody sees them: stiff pieces, each on one body part (art/armour)
local ArmourMeshes = require("../src/shared/Data/ArmourMeshes")
local Items = require("../src/shared/Data/Items")
local KitData = require("../src/shared/Data/NpcKitData")
local Look = require("../src/shared/Rules/Look")
local Progression = require("../src/shared/Rules/Progression")

-- a skirt may hang lower than the thigh, a collar and a cuff may stand past their limb, but never by more than this
local OVER = 0.45
-- the ears of the player, in studs from the ground
local EARS = 4.87

local function owner()
	local p = Progression.newProfile()
	p.inventory.astral_knight = 1
	p.armour = "astral_knight"
	return p
end

return {
	["every armour has a look, and no look is left without its armour"] = function()
		for id, item in Items do
			if item.kind == "armour" then
				assert(ArmourMeshes.suits[id], id)
			end
		end
		for id in ArmourMeshes.suits do
			assert(Items[id] and Items[id].kind == "armour", id)
		end
	end,
	["every piece sits on its own limb and does not reach over a joint"] = function()
		for id, suit in ArmourMeshes.suits do
			local seen = {}
			for _, piece in suit.pieces do
				local rest = KitData.rest[piece.part]
				assert(rest, `{id}: {piece.part}`)
				assert(not seen[piece.part], `{id} has two pieces on {piece.part}`)
				seen[piece.part] = true
				local low, high = piece.at[2] - piece.size[2] / 2, piece.at[2] + piece.size[2] / 2
				assert(low > rest[2] - rest[5] / 2 - OVER, `{id}: {piece.part} hangs over the joint below`)
				assert(high < rest[2] + rest[5] / 2 + OVER, `{id}: {piece.part} stands over the joint above`)
				assert(high < EARS, `{id}: {piece.part} reaches the ears`)
			end
			assert(seen.UpperTorso and seen.LeftUpperArm and seen.RightUpperLeg and seen.LeftFoot, id)
			assert(not seen.Head, `{id} covers the hair a player chose`)
		end
	end,
	["both assets are uploaded or neither"] = function()
		assert((ArmourMeshes.MODEL == 0) == (ArmourMeshes.TEXTURE == 0), "meshes without their colours are white")
	end,
	["armour is seen over the free clothes, an outfit that was bought covers it"] = function()
		local p = owner()
		assert(Look.armour(p) == "astral_knight")
		assert(Look.choose(p, "Outfit", 2) and Look.armour(p) == "astral_knight", "free clothes cover it")
		p.inventory.outfit_mirror = 1
		assert(Look.wear(p, "outfit_mirror") and Look.armour(p) == nil)
		assert(Look.wear(p, "outfit_mirror") and Look.armour(p) == "astral_knight", "took it off again")
	end,
	["what is not in the bag or is no armour is not seen"] = function()
		local p = owner()
		p.inventory.astral_knight = nil
		assert(Look.armour(p) == nil)
		p = owner()
		p.armour = ""
		assert(Look.armour(p) == nil)
	end,
}
