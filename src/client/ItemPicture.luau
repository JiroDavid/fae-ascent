--!strict
-- a small picture of the real model of an item, seen from the side with the tip up
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Items = require(Shared.Data.Items)
local ItemModel = require(Shared.ItemModel)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local GLYPHS: { [string]: string } = {
	armour = "coat",
	quest = "scroll",
	food = "health",
	material = "star",
	outfit = "coat",
	belt = "bag",
	temper = "phoenix",
}

return function(parent: Instance, id: string, props: { [string]: any }): ViewportFrame
	props.BackgroundTransparency = 1
	props.Ambient = Color3.fromRGB(170, 170, 185)
	props.LightColor = Color3.fromRGB(255, 246, 230)
	props.LightDirection = Vector3.new(-1, -0.6, 0.4)
	local view = Theme.make("ViewportFrame", props, parent)
	local item = Items[id]
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, piece in ItemModel.build(id) do
		-- the off hand sits beside the main one so both can be seen
		local shift = if not piece.left
			then CFrame.identity -- turned half round: in the hand the shield's face looks away from the arm, so the camera saw its back

			elseif item.weaponType == "sword_shield" then CFrame.new(0, -1.6, -1) * CFrame.Angles(0, math.pi, 0)
			else CFrame.new(0, -1.5, 0.3)
		piece.part.CFrame = shift * piece.offset
		piece.part.Anchored = true
		piece.part.Parent = view
		local reach = piece.part.Size.Magnitude / 2 * 0.8
		low = low:Min(piece.part.CFrame.Position - Vector3.one * reach)
		high = high:Max(piece.part.CFrame.Position + Vector3.one * reach)
	end
	if low.X == math.huge then
		-- no model of its own, so the kind is drawn instead of an empty box
		Glyph.draw(view, GLYPHS[item.kind] or item.weaponType or "star", 34, Theme.soft, Theme.light)
		return view
	end
	local middle, size = (low + high) / 2, high - low
	local camera = Instance.new("Camera")
	camera.FieldOfView = 20
	local across = math.max(size.Y, size.Z) * 0.5
	local distance = across / math.tan(math.rad(10))
	camera.CFrame = CFrame.lookAt(middle + Vector3.new(distance, distance * 0.12, 0), middle, Vector3.new(0, 1, -1))
	camera.Parent = view
	view.CurrentCamera = camera
	return view
end
