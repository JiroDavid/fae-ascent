--!strict
local Outfits = require(game:GetService("ReplicatedStorage").Shared.Data.Outfits) :: any

local originals: { [Player]: HumanoidDescription } = {}
game:GetService("Players").PlayerRemoving:Connect(function(p)
	originals[p] = nil
end)

local Wardrobe = {}

function Wardrobe.apply(player: Player, char: Model): boolean
	local hum = char:WaitForChild("Humanoid") :: Humanoid
	if not player:HasAppearanceLoaded() then
		player.CharacterAppearanceLoaded:Wait()
	end
	local original = originals[player]
	if not original then
		original = hum:GetAppliedDescription()
		originals[player] = original
	end
	local outfit = Outfits.outfits[player:GetAttribute("Outfit") or 1]
	local hair = Outfits.hairs[player:GetAttribute("Hair") or 1]
	local desc = original:Clone()
	-- classic blocky body with the player's own head, face and skin
	desc.Torso, desc.LeftArm, desc.RightArm, desc.LeftLeg, desc.RightLeg = 0, 0, 0, 0, 0
	desc.BodyTypeScale, desc.ProportionScale, desc.HeightScale, desc.WidthScale, desc.DepthScale, desc.HeadScale =
		0, 0, 1, 1, 1, 1
	desc.Shirt, desc.Pants, desc.GraphicTShirt = outfit.shirt, outfit.pants, 0

	local list = {}
	for _, a in original:GetAccessories(true) do
		local t = a.AccessoryType
		if
			(t == Enum.AccessoryType.Hair and hair.id == 0)
			or t == Enum.AccessoryType.Face
			or t == Enum.AccessoryType.Eyelash
			or t == Enum.AccessoryType.Eyebrow
		then
			table.insert(list, a)
		end
	end
	if hair.id ~= 0 then
		table.insert(list, { AssetId = hair.id, AccessoryType = Enum.AccessoryType.Hair, IsLayered = false })
	end
	local types = Enum.AccessoryType :: any
	for i, extra in outfit.extras do
		local kind = extra[2]
		local entry: any = { AssetId = extra[1], AccessoryType = types[kind], IsLayered = extra[3] }
		if extra[3] then
			entry.Order, entry.Puffiness = i, 1
		end
		table.insert(list, entry)
	end
	desc:SetAccessories(list, true)
	local ok, err = pcall(function()
		hum:ApplyDescriptionAsync(desc)
	end)
	if not ok then
		warn("Wardrobe: " .. tostring(err))
	end
	return ok
end

return Wardrobe
