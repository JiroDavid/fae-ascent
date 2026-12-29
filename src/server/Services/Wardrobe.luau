--!strict
local Shared = game:GetService("ReplicatedStorage").Shared
local Keepsakes = require(Shared.Data.Keepsakes)
local Outfits = require(Shared.Data.Outfits) :: any
local NpcRigService = require(script.Parent.NpcRigService)

local originals: { [Player]: HumanoidDescription } = {}
game:GetService("Players").PlayerRemoving:Connect(function(p)
	originals[p] = nil
end)

local Wardrobe = {}

local function rgb(c: { number }): Color3
	return Color3.fromRGB(c[1], c[2], c[3])
end

local function palette(from: { [string]: { number } }): { [string]: Color3 }
	local out = {}
	for name, c in from do
		out[name] = rgb(c)
	end
	return out
end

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
	local hang = belt.hang
	NpcRigService.dress(
		char,
		folder,
		belt.piece,
		palette(belt.colours),
		if hang
			then { part = hang.part, at = Vector3.new(hang.at[1], hang.at[2], hang.at[3]), scale = hang.scale }
			else nil
	)
	local flame = if belt.light then folder:FindFirstChild(belt.piece .. "_Glow") else nil
	if flame then
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness, light.Shadows = rgb(belt.colours.Glow), 8, 0.5, false
		light.Parent = flame
	end
end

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
	local kit = if outfit.item then Keepsakes.outfits[outfit.item] else nil
	if kit then
		desc.TorsoColor, desc.LeftArmColor, desc.RightArmColor = rgb(kit.shirt), rgb(kit.shirt), rgb(kit.shirt)
		desc.LeftLegColor, desc.RightLegColor = rgb(kit.pants), rgb(kit.pants)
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
	local folder = rack(char, "Kit")
	if kit then
		for _, side in { "LeftHand", "RightHand" } do
			local hand = char:FindFirstChild(side)
			if hand and hand:IsA("BasePart") then
				hand.Color = original.HeadColor
			end
		end
		for _, piece in kit.wear do
			NpcRigService.dress(char, folder, piece, palette(kit.colours))
		end
	end
	return ok
end

return Wardrobe
