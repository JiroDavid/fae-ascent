--!strict
-- a slim bar in the world beside the own body, there while stamina is spent or comes back. It hangs behind the body on
-- springs. In first person the edge of the sword on the HUD is enough. ShoulderCamera steps it, last of all.
local Players = game:GetService("Players")

local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local BarView = require(Shared.Rules.BarView)
local CameraRules = require(Shared.Rules.CameraRules)
local Theme = require(script.Parent:WaitForChild("Theme"))

local StaminaBar = {}

local player = Players.LocalPlayer
local WIDE, TALL = 0.17, 2.5
local RATE, BEHIND = 15, 0.55
local PLATE, RIM = 0.4, 0.45

type Bar = { spot: Attachment, board: BillboardGui, plate: Frame, fill: Frame, rim: UIStroke }
local bar: Bar? = nil

local function build(): Bar
	local spot = Instance.new("Attachment")
	spot.Name = "StaminaBar"
	spot.Parent = workspace.Terrain
	local board = Theme.make("BillboardGui", {
		Name = "StaminaBar",
		Adornee = spot,
		Size = UDim2.fromScale(WIDE, TALL),
		LightInfluence = 0,
		ResetOnSpawn = false,
		Enabled = false,
	}, player:WaitForChild("PlayerGui"))
	local plate = Theme.make("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Theme.deep,
		BorderSizePixel = 0,
	}, board)
	Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, plate)
	local rim = Theme.border(plate, Theme.steel, 1)
	local fill = Theme.make("Frame", {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.fromScale(0.5, 1),
		BorderSizePixel = 0,
	}, plate)
	Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, fill)
	return { spot = spot, board = board, plate = plate, fill = fill, rim = rim }
end

local shown, full = 0, math.huge
local level, levelSpeed = 1, 0
local at, speed = Vector3.zero, Vector3.zero

local function colour(tint: number): Color3
	return if tint < 1 then Theme.health:Lerp(Theme.stamina, tint) else Theme.stamina:Lerp(Theme.danger, tint - 1)
end

-- away: nobody should see it now
function StaminaBar.step(dt: number, root: BasePart?, camera: Camera, steady: boolean, away: boolean)
	local left = math.clamp(((player:GetAttribute("Stamina") or 100) :: number) / 100, 0, 1)
	full = if left < 0.999 then 0 else full + dt
	if away or not root then
		shown = math.max(0, shown - dt / 0.12)
	else
		shown = BarView.seen(shown, full, dt)
	end
	local one = bar
	if shown <= 0 or not root then
		if one and one.board.Enabled then
			one.board.Enabled = false
		end
		return
	end
	if not one then
		one = build()
		bar = one
	end
	local it = one :: Bar
	local lens = camera.CFrame
	local seen = lens:PointToObjectSpace(root.Position)
	local size = camera.ViewportSize
	local half = math.tan(math.rad(camera.FieldOfView / 2)) * size.X / math.max(size.Y, 1) * math.max(-seen.Z, 1)
	local goal = root.Position - lens.RightVector * BarView.side(seen.X, half) + Vector3.new(0, 0.2, 0)
	if steady or not it.board.Enabled then
		at, speed = goal, Vector3.zero
	else
		at, speed = CameraRules.spring(at, speed, goal, RATE, dt)
		local off = at - goal
		if off.Magnitude > BEHIND then
			at, speed = goal + off.Unit * BEHIND, off.Unit * -BEHIND * RATE
		end
	end
	if it.board.Enabled then
		level, levelSpeed = CameraRules.spring(level, levelSpeed, left, 18, dt)
	else
		level, levelSpeed = left, 0
	end
	it.spot.WorldPosition = at
	it.board.Enabled = true
	it.plate.BackgroundTransparency = 1 - (1 - PLATE) * shown
	it.rim.Transparency = 1 - (1 - RIM) * shown
	it.fill.BackgroundTransparency = if level < 0.01 then 1 else 1 - shown
	it.fill.BackgroundColor3 = colour(BarView.tint(level))
	-- shorter than it is wide it would not be round
	it.fill.Size = UDim2.fromScale(1, math.clamp(level, WIDE / TALL, 1))
end

return StaminaBar
