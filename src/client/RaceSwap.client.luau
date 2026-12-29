--!strict
-- N: swaps race on the spot, P: learns the whole tree and takes the highest rank, only there while testing in Studio
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

if not RunService:IsStudio() then
	return
end

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Races = require(Shared.Data.Races)
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local HudLayout = require(Shared.Rules.HudLayout)
local Art = require(script.Parent:WaitForChild("SkillArt"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local choose = Net.event("ChooseRace")
local folder = Players.LocalPlayer:WaitForChild("PlayerGui")
local gui = Theme.make("ScreenGui", {
	Name = "RaceSwap",
	ResetOnSpawn = false,
	DisplayOrder = 6,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, folder)
local layer = Theme.make("ScreenGui", { Name = "RaceSwapButton", ResetOnSpawn = false, DisplayOrder = 3 }, folder)
local window = Screens.window(gui, Vector2.new(470, 268))
window.BackgroundColor3 = Art.PANEL
Theme.text(window, {
	Text = "Swap race (testing)",
	TextColor3 = Art.TEXT,
	TextSize = 20,
	Position = UDim2.fromOffset(20, 12),
	Size = UDim2.fromOffset(300, 30),
})

local ids = {}
for id in Races do
	table.insert(ids, id)
end
table.sort(ids, function(a, b)
	return Races[a].order < Races[b].order
end)
local rims: { [string]: UIStroke } = {}
for i, id in ids do
	local race = Races[id]
	local glow = race.glow or race.colour
	local b = Theme.make("TextButton", {
		Name = id,
		Text = race.name,
		Font = Enum.Font.GothamBold,
		TextSize = 16,
		TextColor3 = Color3.fromRGB(glow[1], glow[2], glow[3]):Lerp(Color3.new(1, 1, 1), 0.45),
		BackgroundColor3 = Color3.fromRGB(34, 36, 50),
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(20 + (i - 1) % 3 * 146, 56 + (i - 1) // 3 * 66),
		Size = UDim2.fromOffset(138, 58),
	}, window)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 8) }, b)
	rims[id] = Theme.make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Color = Color3.fromRGB(glow[1], glow[2], glow[3]),
		Thickness = 1,
	}, b)
	b.Activated:Connect(function()
		choose:FireServer(id)
		Screens.hide(window)
	end)
end

-- both test buttons live behind one small stone that starts folded, so a picture of the game shows the game
local corner = Theme.make("Frame", {
	Name = "Testing",
	BackgroundTransparency = 1,
	Size = UDim2.fromOffset(124, 104),
}, layer)
local function testButton(name: string, words: string, x: number, y: number, wide: number): TextButton
	return Theme.make("TextButton", {
		Name = name,
		BackgroundColor3 = Theme.night,
		BackgroundTransparency = 0.25,
		BorderSizePixel = 0,
		FontFace = Theme.LABEL,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(wide, 22),
		Text = words,
		TextColor3 = Theme.steel,
		TextSize = 14,
	}, corner) :: TextButton
end
local PLACE = HudLayout.TESTING
local fold = testButton("Fold", "Test", 0, 0, 44)
local open = testButton("Open", "Race (N)", 0, 26, 78)
open.Visible = false
local tests: { TextButton } = { open }
fold.Activated:Connect(function()
	local out = not open.Visible
	fold.Text = if out then "Hide" else "Test"
	for _, b in tests do
		b.Visible = out
	end
end)
Theme.onDevice(function()
	-- on touch the map stands in that corner
	local touch = Theme.touch()
	layer.ScreenInsets = if touch then Enum.ScreenInsets.CoreUISafeInsets else Enum.ScreenInsets.TopbarSafeInsets
	corner.Position = if touch
		then UDim2.new(0, 8, 0.5, -36)
		else UDim2.fromOffset(PLACE.x - HudLayout.ROBLOX, PLACE.y + HudLayout.BAR)
end)
local context = Theme.make("InputContext", {}, script)
local action = Theme.make("InputAction", { Name = "RaceSwap" }, context)
Theme.make("InputBinding", { KeyCode = Enum.KeyCode.N }, action)
Theme.make("InputBinding", { UIButton = open }, action)
action.Pressed:Connect(function()
	Screens.toggle(window)
end)

-- the skill tree lives in the lab while the main game has no combat
if Features.Combat then
	local maxed = testButton("MaxTree", "Max skills (P)", 82, 26, 98)
	maxed.Visible = false
	table.insert(tests, maxed)
	local most = Theme.make("InputAction", { Name = "MaxTree" }, context)
	Theme.make("InputBinding", { KeyCode = Enum.KeyCode.P }, most)
	Theme.make("InputBinding", { UIButton = maxed }, most)
	local learnAll = Net.event("DevMaxTree")
	most.Pressed:Connect(function()
		learnAll:FireServer()
	end)
end

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: { race: string } })
	for id, rim in rims do
		rim.Thickness = if id == data.character.race then 4 else 1
	end
end)
