--!strict
-- the nine races: a stone for each, and beside them what the chosen one is made of. Free until the spin screen exists
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local KitIndex = require(Shared.Data.KitIndex)
local Items = require(Shared.Data.Items)
local Races = require(Shared.Data.Races)
local Progression = require(Shared.Rules.Progression)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local SkillBar = require(script.Parent:WaitForChild("SkillBar"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local Screens = require(script.Parent:WaitForChild("Screens"))

local player = Players.LocalPlayer
local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)
local STATS = {
	{ key = "strength", label = "Strength", colour = Theme.danger },
	{ key = "vitality", label = "Vitality", colour = Theme.good },
	{ key = "agility", label = "Agility", colour = Color3.fromRGB(186, 130, 42) },
	{ key = "spirit", label = "Spirit", colour = Color3.fromRGB(62, 118, 164) },
}
local SLOTS = { "Q", "E", "R", "C", "X" }
local MOST = 16

local ids: { string } = {}
for id in Races do
	table.insert(ids, id)
end
table.sort(ids, function(a, b)
	return Races[a].order < Races[b].order
end)
local selected = ids[1]
local owned = ""
local waiting = false

local gui = Theme.screen("RaceSelect", 7)
local sheet = Screens.sheet(gui, "Choose your race", Vector2.new(920, 560))
local window, compact = sheet.window, sheet.compact
Screens.still(window)
local close = sheet.head:FindFirstChild("Close") :: GuiButton

local function colourOf(id: string): Color3
	local c = Races[id].colour
	return Color3.fromRGB(c[1], c[2], c[3])
end

local SIDE = if compact then 262 else 350
local grid = make("Frame", {
	BackgroundTransparency = 1,
	Position = UDim2.fromOffset(2, 2),
	Size = UDim2.new(1, -SIDE - 20, 1, -4),
}, sheet.body)
make("UIGridLayout", {
	CellSize = UDim2.new(1 / 3, -6, 1 / 3, -6),
	CellPadding = UDim2.fromOffset(9, 9),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, grid)

local side = make("Frame", {
	AnchorPoint = Vector2.new(1, 0),
	BackgroundTransparency = 1,
	Position = UDim2.fromScale(1, 0),
	Size = UDim2.new(0, SIDE, 1, 0),
}, sheet.body)
local BUTTON = if compact then 44 else 52
-- a phone scrolls the words, the button stays
local words = make("ScrollingFrame", {
	Active = true,
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	ScrollBarImageColor3 = Theme.soft,
	ScrollBarThickness = if compact then 5 else 0,
	ScrollingDirection = Enum.ScrollingDirection.Y,
	Size = UDim2.new(1, 0, 1, -BUTTON - 8),
}, side)
Theme.scroll(words)
local INNER = SIDE - 12
local y = 0
local function lineOf(high: number, props: { [string]: any }): TextLabel
	props.Position = UDim2.fromOffset(0, y)
	props.Size = UDim2.fromOffset(INNER, high)
	y += high
	return Theme.text(words, props)
end
local name = lineOf(if compact then 26 else 34, { TextSize = if compact then 22 else 30 })
local role = lineOf(20, { FontFace = Theme.LABEL, TextColor3 = Theme.soft, TextSize = 16 })
y += if compact then 0 else 4
local about = lineOf(if compact then 54 else 68, {
	FontFace = Theme.BODY,
	TextSize = if compact then 14 else 15,
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
})
y += if compact then 0 else 4

-- the five skills as they will stand on the screen
type Rune = { hold: TextButton, edge: UIStroke, name: string }
local runes: { Rune } = {}
local skillName: TextLabel
local kitRow = make("Frame", {
	BackgroundTransparency = 1,
	Position = UDim2.fromOffset(0, y),
	Size = UDim2.fromOffset(INNER, 50),
	Visible = Features.Combat,
}, words)
local pitch = math.min(56, INNER / #SLOTS)
for i, slot in SLOTS do
	local hold = make("TextButton", {
		Name = slot,
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset((i - 1) * pitch, 0),
		Size = UDim2.fromOffset(48, 48),
		Text = "",
	}, kitRow) :: TextButton
	local edge = Theme.border(Theme.diamond(hold, UDim2.fromScale(0.5, 0.5), 48, Theme.night), Theme.steel, 2)
	runes[i] = { hold = hold, edge = edge, name = "" }
	local function say()
		skillName.Text = runes[i].name
	end
	hold.Activated:Connect(say)
	hold.MouseEnter:Connect(say)
end
if Features.Combat then
	y += 52
	skillName = lineOf(22, { TextSize = 16 })
	y += 6
else
	skillName = lineOf(0, { Visible = false })
end

local bars: { [string]: { fill: Frame, value: TextLabel } } = {}
for _, stat in STATS do
	local row = make("Frame", {
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.fromOffset(INNER, 22),
	}, words)
	y += 24
	Theme.text(row, { FontFace = Theme.LABEL, Text = stat.label, Size = UDim2.new(0, 66, 1, 0) })
	local track = Theme.strip(row, {
		AnchorPoint = Vector2.new(0, 0.5),
		BackgroundColor3 = Theme.line,
		Position = UDim2.new(0, 72, 0.5, 0),
		Size = UDim2.new(1, -114, 0, 7),
	})
	bars[stat.key] = {
		fill = Theme.strip(track, { BackgroundColor3 = stat.colour, Size = UDim2.fromScale(0.5, 1), ZIndex = 2 }),
		value = Theme.text(row, {
			AnchorPoint = Vector2.new(1, 0),
			Position = UDim2.fromScale(1, 0),
			Size = UDim2.new(0, 26, 1, 0),
			TextXAlignment = Enum.TextXAlignment.Right,
		}),
	}
end
local gift = lineOf(24, { FontFace = Theme.LABEL, TextColor3 = Theme.soft })
words.CanvasSize = UDim2.fromOffset(0, y + 4)

local choose = Theme.button(side, "go", {
	Name = "Choose",
	AnchorPoint = Vector2.new(0, 1),
	Position = UDim2.fromScale(0, 1),
	Size = UDim2.new(1, 0, 0, BUTTON),
	TextSize = if compact then 18 else 21,
})

type Card = { edge: UIStroke, face: TextButton }
local cards: { [string]: Card } = {}
local function show()
	local race = Races[selected]
	name.Text, about.Text = race.name, race.description
	role.Text = `{race.role}, {string.lower(race.weapon)}`
	local kit = KitIndex.kits[selected]
	for i, slot in SLOTS do
		local id = kit and kit.slots[slot]
		local rune = runes[i]
		rune.hold.Visible = id ~= nil
		if id then
			rune.name = kit.moves[id].name
			rune.edge.Color = colourOf(selected):Lerp(Theme.white, 0.2)
			Glyph.draw(rune.hold, SkillBar.iconOf(id), 20, Theme.white, Theme.night, 2)
		end
	end
	skillName.Text = if kit then runes[1].name else "Its skills are still being made"
	-- no weapon is handed out while combat is in the lab
	gift.Text = if Features.Combat then `You start with a {Items[race.training].name}` else ""
	for _, stat in STATS do
		local value = (race.stats :: any)[stat.key]
		bars[stat.key].fill.Size = UDim2.fromScale(value / MOST, 1)
		bars[stat.key].value.Text = tostring(value)
	end
	local yours = owned == selected
	Theme.enable(
		choose,
		not yours and not waiting,
		if yours then "This is your race" elseif waiting then "One moment" else `Become {race.name}`
	)
	for id, card in cards do
		local on = id == selected
		card.edge.Color = if on then Theme.accent else Theme.line
		card.edge.Thickness = if on then 2.5 else 1
		card.face.BackgroundColor3 = if on then Theme.light else Theme.well
	end
end

for _, id in ids do
	local race = Races[id]
	local card = make("TextButton", {
		Name = id,
		AutoButtonColor = false,
		BackgroundColor3 = Theme.well,
		BorderSizePixel = 0,
		LayoutOrder = race.order,
		Text = "",
	}, grid) :: TextButton
	local across = if compact then 40 else 68
	local at = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Position = if compact then UDim2.new(0, 26, 0.5, 0) else UDim2.fromScale(0.5, 0.36),
		Size = UDim2.fromOffset(across, across),
	}, card)
	Theme.border(Theme.diamond(at, UDim2.fromScale(0.5, 0.5), across, colourOf(id)), Theme.ink, 1.5)
	Glyph.draw(at, Items[race.training].weaponType or "blade", across * 0.46, Theme.white, colourOf(id), 2)
	Theme.round(card, Theme.CARD)
	cards[id] = { edge = Theme.border(card, Theme.line, 1), face = card }
	local left = if compact then 50 else 0
	local align = if compact then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center
	Theme.text(card, {
		Position = if compact then UDim2.new(0, left, 0.5, -11) else UDim2.new(0, 0, 0.7, -2),
		Size = UDim2.new(1, -left, 0, 22),
		Text = race.name,
		TextSize = if compact then 16 else 20,
		TextXAlignment = align,
	})
	-- a phone has no room for it here, it stands beside the cards
	if not compact then
		Theme.text(card, {
			FontFace = Theme.LABEL,
			Position = UDim2.new(0, 0, 0.7, 20),
			Size = UDim2.new(1, 0, 0, 18),
			Text = race.role,
			TextColor3 = Theme.soft,
			TextSize = 14,
			TextTruncate = Enum.TextTruncate.AtEnd,
			TextXAlignment = align,
		})
	end
	card.Activated:Connect(function()
		selected = id
		show()
	end)
end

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
	close.Visible = owned ~= ""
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
