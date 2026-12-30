--!strict
local Players = game:GetService("Players")
local Shared = game:GetService("ReplicatedStorage").Shared
local ArmourDress = require(Shared.ArmourDress)
local Keepsakes = require(Shared.Data.Keepsakes)
local KitDress = require(Shared.KitDress)
local Outfits = require(Shared.Data.Outfits) :: any
local ArmourAssets = require(script.Parent.ArmourAssets)
local NpcRigService = require(script.Parent.NpcRigService)
local SixBody = require(script.Parent.SixBody)

local originals: { [Player]: HumanoidDescription } = {}
Players.PlayerRemoving:Connect(function(p)
	originals[p] = nil
end)

local Wardrobe = {}

local rgb = KitDress.rgb
-- how far the skirts of the armours stand off the thigh
local SKIRT = 0.18

-- an empty folder on the body for pieces of the kit, the one from before is gone
local function rack(char: Model, name: string): Folder
	for _, child in char:GetChildren() do
		if child.Name == name then
			child:Destroy()
		end
	end
	local folder = Instance.new("Folder")
	folder.Name = name
	folder.Parent = char
	return folder
end

-- what hangs on the belt, nothing for an id that is none. Waits for the kit the first time
function Wardrobe.belt(char: Model, id: string)
	local folder = rack(char, "Belt")
	local belt = Keepsakes.belts[id]
	if not belt then
		return
	end
	local seen = char:GetAttribute("Armour")
	KitDress.belt(NpcRigService.kit(), char, folder, id, if seen and seen ~= "" then SKIRT else 0)
	local flame = if belt.light then folder:FindFirstChild(belt.piece .. "_Glow") else nil
	if flame then
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness, light.Shadows = rgb(belt.colours.Glow), 8, 0.5, false
		light.Parent = flame
	end
end

-- armour: the one to be seen instead of the free clothes, see Look.armour
function Wardrobe.apply(player: Player, char: Model, armour: string?): boolean
	local hum = char:WaitForChild("Humanoid") :: Humanoid
	-- see SixBody. No clothes in layers for six blocks
	local six = hum.RigType == Enum.HumanoidRigType.R6
	if not six and not player:HasAppearanceLoaded() then
		player.CharacterAppearanceLoaded:Wait()
	end
	local original = originals[player]
	if not original then
		-- the R6 body of StarterPlayer is a blank one: his face, hair and skin come from his account
		local ok, own = pcall(function()
			return Players:GetHumanoidDescriptionFromUserIdAsync(math.max(player.UserId, 1))
		end)
		original = if ok then own else hum:GetAppliedDescription()
		if player.Parent then
			originals[player] = original
		end
	end
	local outfit = Outfits.outfits[player:GetAttribute("Outfit") or 1]
	local shirt: Color3?, pants: Color3? = nil, nil
	if armour then
		ArmourAssets.ready()
		shirt, pants = ArmourDress.under(armour)
	end
	local armoured = shirt ~= nil
	local hair = Outfits.hairs[player:GetAttribute("Hair") or 1]
	local desc = original:Clone()
	-- classic blocky body with the player's own head, face and skin
	desc.Torso, desc.LeftArm, desc.RightArm, desc.LeftLeg, desc.RightLeg = 0, 0, 0, 0, 0
	desc.BodyTypeScale, desc.ProportionScale, desc.HeightScale, desc.WidthScale, desc.DepthScale, desc.HeadScale =
		0, 0, 1, 1, 1, 1
	desc.Shirt, desc.Pants, desc.GraphicTShirt =
		if armoured then 0 else outfit.shirt, if armoured then 0 else outfit.pants, 0
	-- the six block body has a set of its own where the usual clothes are soft
	local blocky = SixBody.wanted(player) ~= nil and outfit.six ~= nil
	local kit = if armoured
		then nil
		elseif blocky then outfit.six
		elseif outfit.item then Keepsakes.outfits[outfit.item]
		else nil
	if blocky then
		desc.Shirt, desc.Pants = 0, 0
	end
	if kit then
		shirt, pants = rgb(kit.shirt), rgb(kit.pants)
	end
	if shirt and pants then
		desc.TorsoColor, desc.LeftArmColor, desc.RightArmColor = shirt, shirt, shirt
		desc.LeftLegColor, desc.RightLegColor = pants, pants
	end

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
	for i, extra in if armoured or blocky then {} else outfit.extras do
		local kind = extra[2]
		if six and extra[3] then
			continue
		end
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
	local folder = rack(char, "Kit")
	if shirt then
		for _, side in { "LeftHand", "RightHand" } do
			local hand = char:FindFirstChild(side)
			if hand and hand:IsA("BasePart") then
				hand.Color = original.HeadColor
				if six then
					hand.Transparency = 0
				end
			end
		end
	end
	if armoured and armour then
		ArmourDress.put(char, folder, armour)
	elseif kit then
		KitDress.wear(NpcRigService.kit(), char, folder, kit)
	end
	return ok
end

return Wardrobe
