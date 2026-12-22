--!strict
-- lab only: L opens the test panel. Hold every weapon type in every tier, put any skill of your race on a key,
-- switch race, bring the named NPCs into the yard and set the clock. Server side is lab/server/Lab.server.luau.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Items = require(Shared.Data.Items)
local Races = require(Shared.Data.Races)
local Skills = require(Shared.Data.Skills)
local Net = require(Shared.Net)
local SkillTree = require(Shared.Rules.SkillTree)
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local player = Players.LocalPlayer
local weaponEvent = Net.event("LabWeapon")
local skillEvent = Net.event("LabSkill")
local npcEvent = Net.event("LabNpcs")
local clockEvent = Net.event("LabClock")
local chooseRace = Net.event("ChooseRace")

local TIERS = { "wood", "iron", "fae" }
local KEYS = { "Q", "E", "R", "C" }
local WIDTH, HEIGHT = 760, 560

local gui = Theme.make(
	"ScreenGui",
	{ Name = "LabPanel", ResetOnSpawn = false, DisplayOrder = 8 },
	player:WaitForChild("PlayerGui")
)
local window = Screens.window(gui, Vector2.new(WIDTH, HEIGHT))
Theme.text(window, {
	Text = "LAB TEST PANEL",
	TextSize = 20,
	Position = UDim2.fromOffset(18, 10),
	Size = UDim2.fromOffset(400, 26),
})
local status = Theme.text(window, {
	Text = "",
	TextSize = 13,
	TextColor3 = Theme.soft,
	Position = UDim2.fromOffset(300, 14),
	Size = UDim2.fromOffset(WIDTH - 318, 20),
	TextXAlignment = Enum.TextXAlignment.Right,
})
local list = Theme.make("ScrollingFrame", {
	Position = UDim2.fromOffset(14, 44),
	Size = UDim2.new(1, -28, 1, -58),
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	ScrollBarThickness = 6,
	AutomaticCanvasSize = Enum.AutomaticSize.Y,
	CanvasSize = UDim2.new(),
}, window)
Theme.make("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, list)

local order = 0
local function row(height: number): Frame
	order += 1
	return Theme.make("Frame", {
		BackgroundTransparency = 1,
		LayoutOrder = order,
		Size = UDim2.new(1, -10, 0, height),
	}, list)
end

local function heading(text: string)
	Theme.text(row(26), { Text = text, TextSize = 16, Size = UDim2.fromScale(1, 1) })
end

local function button(parent: Instance, text: string, x: number, width: number, onClick: () -> ()): TextButton
	local b = Theme.make("TextButton", {
		Text = text,
		Font = Enum.Font.GothamBold,
		TextSize = 13,
		TextColor3 = Color3.new(1, 1, 1),
		BackgroundColor3 = Theme.accent,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(x, 2),
		Size = UDim2.new(0, width, 1, -4),
		AutoButtonColor = true,
	}, parent)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 6) }, b)
	b.Activated:Connect(onClick)
	return b
end

-- weapons: every weapon item in every tier
heading("Weapons (any race can hold any weapon here)")
local weapons = {}
for id, item in Items do
	if item.kind == "weapon" then
		table.insert(weapons, id)
	end
end
table.sort(weapons, function(a, b)
	return Items[a].name < Items[b].name
end)
for _, id in weapons do
	local r = row(30)
	Theme.text(r, { Text = Items[id].name, TextSize = 14, Size = UDim2.new(0, 260, 1, 0) })
	for i, tier in TIERS do
		button(r, tier, 270 + (i - 1) * 96, 88, function()
			weaponEvent:FireServer(id, tier)
			status.Text = `{Items[id].name}, {tier}`
		end)
	end
end

-- races, then the attacks of the current race on any key
heading("Race")
local raceIds = {}
for id in Races do
	table.insert(raceIds, id)
end
table.sort(raceIds, function(a, b)
	return Races[a].order < Races[b].order
end)
local perRow = 6
for start = 1, #raceIds, perRow do
	local r = row(30)
	for i = start, math.min(start + perRow - 1, #raceIds) do
		local id = raceIds[i]
		button(r, Races[id].name, (i - start) * 118, 110, function()
			chooseRace:FireServer(id)
			status.Text = `race {Races[id].name}`
		end)
	end
end

heading("World")
local w = row(30)
button(w, "Bring NPCs", 0, 130, function()
	npcEvent:FireServer()
	status.Text = "NPCs brought to the yard"
end)
button(w, "Day 13:00", 140, 110, function()
	clockEvent:FireServer(13)
end)
button(w, "Night 22:00", 260, 110, function()
	clockEvent:FireServer(22)
end)
button(w, "Clock runs", 380, 110, function()
	clockEvent:FireServer(nil)
end)

heading("Skills of your race (the first press learns the whole tree)")
local skillRows: { Frame } = {}
local shownRace: string? = nil
local function showSkills(race: string)
	if race == shownRace then
		return
	end
	shownRace = race
	for _, r in skillRows do
		r:Destroy()
	end
	table.clear(skillRows)
	local ids = {}
	for id, skill in Skills do
		if skill.race == race and skill.moveId then
			table.insert(ids, id)
		end
	end
	table.sort(ids, function(a, b)
		local x, y = Skills[a], Skills[b]
		return if x.rank == y.rank then x.name < y.name else x.rank < y.rank
	end)
	if #ids == 0 then
		local r = row(24)
		Theme.text(r, { Text = "No attacks for this race yet.", TextSize = 13, Size = UDim2.fromScale(1, 1) })
		table.insert(skillRows, r)
	end
	for _, id in ids do
		local skill = Skills[id]
		local r = row(30)
		table.insert(skillRows, r)
		local label = skill.name .. (if skill.weapon then `  ({skill.weapon})` else "")
		Theme.text(r, { Text = label, TextSize = 13, Size = UDim2.new(0, 300, 1, 0) })
		local keys = if SkillTree.isUltimate(id) then { SkillTree.ULTIMATE } else KEYS
		for i, key in keys do
			button(r, key, 310 + (i - 1) * 60, 52, function()
				skillEvent:FireServer(key, id)
				status.Text = `{skill.name} on {key}`
			end)
		end
	end
end

Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: { race: string } })
	showSkills(data.character.race)
end)

local opener = Theme.make("ScreenGui", { Name = "LabButton", ResetOnSpawn = false, DisplayOrder = 3 }, gui.Parent)
local open = Theme.make("TextButton", {
	Name = "Open",
	Text = "Lab (L)",
	Font = Enum.Font.GothamBold,
	TextSize = 15,
	TextColor3 = Color3.new(1, 1, 1),
	BackgroundColor3 = Color3.fromRGB(70, 120, 90),
	BorderSizePixel = 0,
	Position = UDim2.new(1, -620, 0, 8),
	Size = UDim2.fromOffset(86, 32),
}, opener)
Theme.make("UICorner", { CornerRadius = UDim.new(0, 8) }, open)
local context = Theme.make("InputContext", {}, script)
local action = Theme.make("InputAction", { Name = "LabPanel" }, context)
Theme.make("InputBinding", { KeyCode = Enum.KeyCode.L }, action)
Theme.make("InputBinding", { UIButton = open }, action)
action.Pressed:Connect(function()
	Screens.toggle(window)
end)
Net.event("Ready"):FireServer()
