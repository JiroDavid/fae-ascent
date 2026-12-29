--!strict
-- U: strength, vitality and spirit. Also the lines at the top when a key of the kit opens or somebody wakes up at a camp
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local KitIndex = require(Shared.Data.KitIndex)
local Features = require(Shared.Features)
local Net = require(Shared.Net)
local Loadout = require(Shared.Rules.Loadout)
local Progression = require(Shared.Rules.Progression)
local Stats = require(Shared.Rules.Stats)
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local STAY = 5

local player = Players.LocalPlayer
local gui = Theme.make("ScreenGui", {
	Name = "Hero",
	ResetOnSpawn = false,
	DisplayOrder = 6,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
}, player:WaitForChild("PlayerGui"))

---------------------------------------------------------------- lines at the top

local strip = Theme.panelFrame(gui, {
	Name = "Notice",
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 96),
	Size = UDim2.fromOffset(0, 40),
	AutomaticSize = Enum.AutomaticSize.X,
	Visible = false,
})
Theme.make("UIPadding", { PaddingLeft = UDim.new(0, 16), PaddingRight = UDim.new(0, 16) }, strip)
Theme.make("UISizeConstraint", { MaxSize = Vector2.new(620, 60) }, strip)
local words = Theme.text(strip, {
	AutomaticSize = Enum.AutomaticSize.X,
	Size = UDim2.new(0, 0, 1, 0),
	TextXAlignment = Enum.TextXAlignment.Center,
})
local fit = Theme.make("UIScale", {}, strip)

local waiting: { string } = {}
local showing = false
local function notice(text: string)
	table.insert(waiting, text)
	if showing then
		return
	end
	showing = true
	task.spawn(function()
		while #waiting > 0 do
			words.Text = table.remove(waiting, 1) :: string
			-- one line on a phone too
			fit.Scale = 1
			task.wait()
			fit.Scale = math.min(1, (workspace.CurrentCamera.ViewportSize.X - 24) / math.max(strip.AbsoluteSize.X, 1))
			strip.Visible = true
			strip.Position = UDim2.new(0.5, 0, 0, 84)
			TweenService:Create(strip, TweenInfo.new(0.2), { Position = UDim2.new(0.5, 0, 0, 96) }):Play()
			task.wait(STAY)
			strip.Visible = false
			task.wait(0.2)
		end
		showing = false
	end)
end

if not Features.Lab then
	Net.event("WokeAtCamp").OnClientEvent:Connect(notice)
end
if not Features.Combat then
	return
end

---------------------------------------------------------------- the window

local window = Screens.window(gui, Vector2.new(420, 300))
local title = Theme.text(window, {
	TextSize = 22,
	Position = UDim2.fromOffset(20, 12),
	Size = UDim2.fromOffset(300, 32),
})
local left = Theme.text(window, {
	TextColor3 = Theme.soft,
	Position = UDim2.fromOffset(20, 44),
	Size = UDim2.fromOffset(380, 22),
})
local function button(parent: Instance, text: string, props: { [string]: any }): TextButton
	props.Text = text
	props.Font = Enum.Font.GothamBold
	props.TextSize = 15
	props.TextColor3 = Color3.new(1, 1, 1)
	props.BackgroundColor3 = Theme.accent
	props.BorderSizePixel = 0
	local b = Theme.make("TextButton", props, parent)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 6) }, b)
	return b
end
button(window, "X", { Position = UDim2.new(1, -52, 0, 12), Size = UDim2.fromOffset(40, 40) }).Activated:Connect(
	function()
		Screens.hide(window)
	end
)

local WHAT: { [string]: string } = {
	strength = "power on every hit",
	vitality = "health",
	spirit = "mana",
}
local rows: { [string]: { text: TextLabel, add: TextButton } } = {}
for i, name in Stats.ATTRIBUTES do
	local y = 78 + (i - 1) * 50
	rows[name] = {
		text = Theme.text(window, { Position = UDim2.fromOffset(20, y), Size = UDim2.fromOffset(310, 42) }),
		add = button(window, "+1", { Position = UDim2.new(1, -72, 0, y), Size = UDim2.fromOffset(56, 42) }),
	}
	rows[name].add.Activated:Connect(function()
		Net.event("SpendPoint"):FireServer(name, 1)
	end)
end
button(window, "Take all points back (free)", {
	Position = UDim2.new(0, 20, 1, -58),
	Size = UDim2.new(1, -40, 0, 42),
}).Activated:Connect(function()
	Net.event("ResetPoints"):FireServer()
end)

local character: Progression.Profile? = nil
local function refresh()
	local p = character
	if not p or not window.Visible then
		return
	end
	local spare = Stats.pointsLeft(p)
	title.Text = `Level {p.level}`
	left.Text = if spare > 0 then `{spare} to spend` else "One more comes with every level"
	for name, row in rows do
		local points = p.attributes[name] or 0
		row.text.Text = `{Stats.NAMES[name]} {points}   +{points * Stats.PER_POINT[name]} {WHAT[name]}`
		row.add.BackgroundColor3 = if spare > 0 then Theme.accent else Theme.soft
	end
end
window:GetPropertyChangedSignal("Visible"):Connect(refresh)

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	local before, now = character, data.character
	character = now
	local kit = KitIndex.kits[now.race]
	if before and kit and before.race == now.race then
		for _, slot in Loadout.opened(before.level, now.level) do
			notice(`{slot} is ready: {kit.moves[kit.slots[slot]].name}`)
		end
	end
	refresh()
end)

local context = Theme.make("InputContext", {}, script)
local action = Theme.make("InputAction", { Name = "Hero" }, context)
Theme.make("InputBinding", { KeyCode = Enum.KeyCode.U }, action)
local open = button(gui, "Hero", {
	Name = "Open",
	AnchorPoint = Vector2.new(0, 0.5),
	Position = UDim2.new(0, 12, 0.5, 0),
	Size = UDim2.fromOffset(64, 44),
})
Theme.make("InputBinding", { UIButton = open }, action)
action.Pressed:Connect(function()
	Screens.toggle(window)
end)
Net.event("Ready"):FireServer()
