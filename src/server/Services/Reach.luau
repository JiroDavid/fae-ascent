--!strict
-- who asks for something at a place has to live and stand next to it. A prompt alone says neither: a changed client can
-- press any of them from anywhere
local Near = require(game:GetService("ReplicatedStorage").Shared.Rules.Near)

local Reach = {}

function Reach.near(player: Player, at: Vector3, prompt: number): boolean
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not hum or hum.Health <= 0 then
		return false
	end
	local way = root.Position - at
	return Near.fits(way.X, way.Y, way.Z, prompt + Near.SLACK)
end

return Reach
