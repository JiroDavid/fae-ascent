--!strict
-- a cloud of fireflies that travels with the player, so the whole floor has them for the price of one emitter
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer

local volume = Instance.new("Part")
volume.Name = "Fireflies"
volume.Anchored, volume.CanCollide, volume.CanQuery, volume.CanTouch = true, false, false, false
volume.Transparency = 1
volume.Size = Vector3.new(120, 12, 120)

local glow = Instance.new("ParticleEmitter")
glow.Shape = Enum.ParticleEmitterShape.Box
glow.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
glow.Color = ColorSequence.new(Color3.fromRGB(214, 255, 130), Color3.fromRGB(255, 214, 110))
glow.LightEmission, glow.LightInfluence, glow.Brightness = 1, 0, 4
glow.Size = NumberSequence.new(0.28)
-- each one blinks a few times over its life
glow.Transparency = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.15, 0),
	NumberSequenceKeypoint.new(0.35, 0.8),
	NumberSequenceKeypoint.new(0.55, 0),
	NumberSequenceKeypoint.new(0.75, 0.8),
	NumberSequenceKeypoint.new(0.88, 0),
	NumberSequenceKeypoint.new(1, 1),
})
glow.Lifetime = NumberRange.new(5, 9)
glow.Rate = 45
glow.Speed = NumberRange.new(0.4, 1.6)
glow.SpreadAngle = Vector2.new(180, 180)
glow.Drag = 0.3
glow.Acceleration = Vector3.new(0, 0.15, 0)
glow.Parent = volume
volume.Parent = workspace

RunService.PreRender:Connect(function()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root then
		volume.CFrame = CFrame.new(root.Position + Vector3.new(0, 3, 0))
	end
end)
