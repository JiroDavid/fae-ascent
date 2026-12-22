--!strict
-- free race pick, standing in until the spin screen exists
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local Items = require(Shared.Data.Items)
local Races = require(Shared.Data.Races)
local Skills = require(Shared.Data.Skills)
local Progression = require(Shared.Rules.Progression)
local Theme = require(script.Parent:WaitForChild("Theme"))
local Screens = require(script.Parent:WaitForChild("Screens"))

local player = Players.LocalPlayer
local WHITE = Color3.new(1, 1, 1)
local STATS = {
	{ key = "strength", label = "Strength", colour = Theme.danger },
	{ key = "vitality", label = "Vitality", colour = Theme.health },
	{ key = "agility", label = "Agility", colour = Theme.stamina },
	{ key = "spirit", label = "Spirit", colour = Theme.mana },
}
local MOST = 16

local ids: { string } = {}
for id in Races do
	table.insert(ids, id)
end
table.sort(ids, function(a, b)
	return Races[a].order < Races[b].order
end)
local hasTree: { [string]: boolean } = {}
for _, skill in Skills do
	hasTree[skill.race] = true
end

local selected = ids[1]
local owned = ""
local waiting = false

local gui = Theme.make(
	"ScreenGui",
	{ Name = "RaceSelect", ResetOnSpawn = false, DisplayOrder = 7 },
	player:WaitForChild("PlayerGui")
) :: ScreenGui
local window = Screens.window(gui, Vector2.new(760, 440))
Theme.text(window, {
	Text = "CHOOSE YOUR RACE",
	TextSize = 22,
	Position = UDim2.fromOffset(20, 12),
	Size = UDim2.fromOffset(360, 28),
})
Theme.text(window, {
	Text = "Your race decides your weapon and your skill tree.",
	TextSize = 13,
	TextColor3 = Theme.soft,
	Position = UDim2.fromOffset(20, 40),
	Size = UDim2.fromOffset(370, 18),
})

local function colourOf(id: string): Color3
	local c = Races[id].colour
	return Color3.fromRGB(c[1], c[2], c[3])
end

local grid = Theme.make("Frame", {
	BackgroundTransparency = 1,
	Position = UDim2.fromOffset(20, 72),
	Size = UDim2.fromOffset(456, 348),
}, window)
Theme.make("UIGridLayout", {
	CellSize = UDim2.fromOffset(144, 108),
	CellPadding = UDim2.fromOffset(12, 12),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, grid)

local side = Theme.panelFrame(window, {
	BackgroundColor3 = WHITE,
	Position = UDim2.fromOffset(492, 16),
	Size = UDim2.fromOffset(250, 404),
})
local crest = Theme.make("Frame", { BorderSizePixel = 0, Size = UDim2.new(1, 0, 0, 6) }, side)
local name = Theme.text(side, { TextSize = 24, Position = UDim2.fromOffset(14, 16), Size = UDim2.new(1, -28, 0, 28) })
local role = Theme.text(side, {
	TextSize = 14,
	TextColor3 = Theme.soft,
	Position = UDim2.fromOffset(14, 44),
	Size = UDim2.new(1, -28, 0, 18),
})
local about = Theme.text(side, {
	TextSize = 14,
	Font = Enum.Font.GothamMedium,
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
	Position = UDim2.fromOffset(14, 70),
	Size = UDim2.new(1, -28, 0, 72),
})
local gift = Theme.text(side, {
	TextSize = 13,
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
	Position = UDim2.fromOffset(14, 144),
	Size = UDim2.new(1, -28, 0, 48),
})
local bars: { [string]: { fill: Frame, value: TextLabel } } = {}
for i, stat in STATS do
	local y = 196 + (i - 1) * 25
	Theme.text(side, {
		Text = stat.label,
		TextSize = 13,
		Position = UDim2.fromOffset(14, y),
		Size = UDim2.fromOffset(70, 18),
	})
	local track = Theme.make("Frame", {
		BackgroundColor3 = Color3.fromRGB(222, 222, 218),
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(86, y + 5),
		Size = UDim2.fromOffset(116, 8),
	}, side)
	Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, track)
	local fill = Theme.make("Frame", { BackgroundColor3 = stat.colour, BorderSizePixel = 0 }, track)
	Theme.make("UICorner", { CornerRadius = UDim.new(1, 0) }, fill)
	local value = Theme.text(side, {
		TextSize = 13,
		TextXAlignment = Enum.TextXAlignment.Right,
		Position = UDim2.fromOffset(206, y),
		Size = UDim2.fromOffset(30, 18),
	})
	bars[stat.key] = { fill = fill, value = value }
end
local note = Theme.text(side, {
	TextSize = 12,
	TextColor3 = Theme.soft,
	TextWrapped = true,
	Position = UDim2.fromOffset(14, 302),
	Size = UDim2.new(1, -28, 0, 32),
})
local choose = Theme.make("TextButton", {
	BackgroundColor3 = Theme.accent,
	BorderSizePixel = 0,
	Font = Enum.Font.GothamBold,
	TextColor3 = WHITE,
	TextSize = 17,
	Position = UDim2.new(0, 14, 1, -60),
	Size = UDim2.new(1, -28, 0, 46),
}, side)
Theme.make("UICorner", {}, choose)

local cards: { [string]: UIStroke } = {}
local function show()
	local race = Races[selected]
	crest.BackgroundColor3 = colourOf(selected)
	name.Text, role.Text, about.Text = race.name, race.role, race.description
	-- no weapon is handed out and no skill tree is open while combat is in the lab
	gift.Text = if Features.Combat
		then `Weapon: {race.weapon}\nFree: {Items[race.training].name}`
		else `Weapon: {race.weapon}`
	for _, stat in STATS do
		local points = (race.stats :: any)[stat.key]
		bars[stat.key].fill.Size = UDim2.fromScale(points / MOST, 1)
		bars[stat.key].value.Text = tostring(points)
	end
	note.Text = if not Features.Combat
		then ""
		elseif hasTree[selected] then "Skill tree ready."
		else "This race's skill tree is still being made."
	local yours = owned == selected
	choose.Text = if yours then "This is your race" elseif waiting then "..." else `Choose {race.name}`
	choose.BackgroundColor3 = if yours then Color3.fromRGB(150, 150, 154) else Theme.accent
	for id, stroke in cards do
		stroke.Color = if id == selected then Theme.accent else Color3.fromRGB(222, 222, 218)
		stroke.Thickness = if id == selected then 3 else 1.5
	end
end

for _, id in ids do
	local race = Races[id]
	local card = Theme.make("TextButton", {
		Name = id,
		Text = "",
		BackgroundColor3 = WHITE,
		BorderSizePixel = 0,
		LayoutOrder = race.order,
	}, grid)
	Theme.make("UICorner", {}, card)
	cards[id] = Theme.make("UIStroke", { ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, card)
	local gem = Theme.make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = colourOf(id),
		BorderSizePixel = 0,
		Position = UDim2.new(0.5, 0, 0, 34),
		Rotation = 45,
		Size = UDim2.fromOffset(28, 28),
	}, card)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 5) }, gem)
	Theme.text(card, {
		Text = race.name,
		TextSize = 16,
		TextXAlignment = Enum.TextXAlignment.Center,
		Position = UDim2.fromOffset(0, 62),
		Size = UDim2.new(1, 0, 0, 20),
	})
	Theme.text(card, {
		Text = race.role,
		TextSize = 12,
		TextColor3 = Theme.soft,
		TextXAlignment = Enum.TextXAlignment.Center,
		Position = UDim2.fromOffset(0, 82),
		Size = UDim2.new(1, 0, 0, 16),
	})
	card.Activated:Connect(function()
		selected = id
		show()
	end)
end

local back = Theme.make("TextButton", {
	Text = "Back",
	BackgroundColor3 = Theme.soft,
	BorderSizePixel = 0,
	Font = Enum.Font.GothamBold,
	TextColor3 = WHITE,
	TextSize = 14,
	Position = UDim2.fromOffset(396, 18),
	Size = UDim2.fromOffset(80, 36),
	Visible = false,
}, window)
Theme.make("UICorner", {}, back)
back.Activated:Connect(function()
	Screens.hide(window)
end)

choose.Activated:Connect(function()
	if waiting or owned == selected then
		return
	end
	waiting = true
	show()
	Net.event("ChooseRace"):FireServer(selected)
	task.delay(2, function()
		waiting = false
		show()
	end)
end)

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	local before = owned
	owned = data.character.race
	back.Visible = owned ~= ""
	if owned == "" then
		Screens.show(window, true)
	elseif owned ~= before then
		waiting = false
		Screens.hide(window)
	end
	show()
end)

-- the skill screen fires this while testing in Studio
local open = Theme.make("BindableEvent", { Name = "OpenRaceSelect" }, player) :: BindableEvent
open.Event:Connect(function()
	if owned ~= "" then
		selected = owned
	end
	show()
	Screens.show(window)
end)
show()
Net.event("Ready"):FireServer()
