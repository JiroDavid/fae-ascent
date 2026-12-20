--!strict
-- what can be seen while the attack button is held: light running into the weapon, and a bar with both stages
local Players = game:GetService("Players")

local Fx = require(script.Parent:WaitForChild("SkillFx"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local WIDTH = 150
local FULL = Color3.fromRGB(255, 214, 92)

local gui = Theme.make("ScreenGui", { Name = "Charge", ResetOnSpawn = false, DisplayOrder = 4, Enabled = false })
local bar = Theme.make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	BackgroundColor3 = Color3.fromRGB(16, 16, 24),
	BackgroundTransparency = 0.35,
	BorderSizePixel = 0,
	Position = UDim2.new(0.5, 0, 0.5, 64),
	Size = UDim2.fromOffset(WIDTH, 8),
}, gui)
Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, bar)
local rim = Theme.make("UIStroke", { Color = Color3.new(1, 1, 1), Thickness = 1.5, Transparency = 0.3 }, bar)
local fill = Theme.make("Frame", { BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) }, bar)
Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, fill)
local notch = Theme.make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	BackgroundColor3 = Color3.new(1, 1, 1),
	BorderSizePixel = 0,
	Size = UDim2.new(0, 2, 1, 6),
	ZIndex = 2,
}, bar)
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

local ChargeFx = {}
local orb: Part? = nil
local due = 0

function ChargeFx.meter(time: number, stages: { number }, stage: number, colour: Color3)
	gui.Enabled = true
	fill.Size = UDim2.fromScale(math.clamp(time / stages[2], 0, 1), 1)
	fill.BackgroundColor3 = if stage >= 2
		then FULL
		else colour:Lerp(Color3.new(1, 1, 1), if stage == 1 then 0.35 else 0)
	rim.Color = if stage >= 2 then FULL else Color3.new(1, 1, 1)
	notch.Position = UDim2.fromScale(stages[1] / stages[2], 0.5)
	notch.Visible = stage < 1
end

-- magic weapons also hold a growing ball of it, share is how full the charge is
function ChargeFx.gather(at: Vector3, colour: Color3, stage: number, share: number, magic: boolean)
	if magic then
		local ball = orb
		if not ball then
			ball = Fx.neon(Vector3.one * 0.2, CFrame.new(at), colour, Enum.PartType.Ball)
			orb = ball
		end
		local pulse = 1 + math.sin(os.clock() * 24) * 0.06
		ball.Size = Vector3.one * (0.4 + math.min(1, share) * 2.2) * pulse
		ball.CFrame = CFrame.new(at)
		ball.Transparency = 0.2
	end
	local now = os.clock()
	if now < due then
		return
	end
	due = now + 0.07 - stage * 0.02
	for _ = 1, 1 + stage do
		local from = CFrame.new(at) * CFrame.Angles(math.random() * 6.3, math.random() * 6.3, 0)
		local far = 2.4 + math.random() * 2 + stage * 0.6
		local mote = Fx.neon(
			Vector3.new(0.12, 0.12, 0.9 + stage * 0.3),
			from * CFrame.new(0, 0, -far),
			if math.random() < 0.3 then Fx.PALE else colour
		)
		Fx.fade(mote, 0.32, { CFrame = from * CFrame.new(0, 0, -0.2), Size = Vector3.new(0.03, 0.03, 0.2) })
	end
end

-- a stage is full
function ChargeFx.reached(at: Vector3, floor: Vector3, colour: Color3, stage: number)
	Fx.ring(floor, 3 + stage * 3, if stage == 2 then FULL else colour, 0.35)
	Fx.sparks(at, colour, 14 * stage, 12 + stage * 6)
	local pop = Fx.neon(Vector3.one, CFrame.new(at), Fx.PALE, Enum.PartType.Ball)
	pop.Transparency = 0.3
	Fx.fade(pop, 0.22, { Size = Vector3.one * (1.6 + stage * 1.6) })
end

-- a full charge lets go with more than the weapon alone
function ChargeFx.release(cf: CFrame, colour: Color3)
	local floor = (cf * CFrame.new(0, -2.8, 0)).Position
	Fx.ring(floor, 13, FULL, 0.45)
	task.delay(0.06, Fx.ring, floor, 9, colour, 0.4)
	Fx.sparks((cf * CFrame.new(0, 0, -3)).Position, colour, 60, 44)
end

function ChargeFx.stop()
	gui.Enabled = false
	if orb then
		orb:Destroy()
		orb = nil
	end
end

return ChargeFx
