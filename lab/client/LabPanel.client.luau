--!strict
-- lab only: L opens the test panel. Hold every weapon type in every tier, put any skill of your race on a key,
-- switch race, bring the named NPCs into the yard and set the clock. Server side is lab/server/Lab.server.luau.
-- The strip on the right stays on screen: races, slow motion (0.1x to 1x) and free casting for looking at animation.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Lab then
	return
end
local Items = require(Shared.Data.Items)
local ClipIndex = require(Shared.Data.ClipIndex)
local KitIndex = require(Shared.Data.KitIndex)
local Races = require(Shared.Data.Races)
local Skills = require(Shared.Data.Skills)
local Net = require(Shared.Net)
local Loadout = require(Shared.Rules.Loadout)
local SkillTree = require(Shared.Rules.SkillTree)
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

-- every key at every level, as on the server
Loadout.everything = true

local player = Players.LocalPlayer
local weaponEvent = Net.event("LabWeapon")
local skillEvent = Net.event("LabSkill")
local npcEvent = Net.event("LabNpcs")
local clockEvent = Net.event("LabClock")
local raceEvent = Net.event("LabRace")
local speedEvent = Net.event("LabSpeed")
local freeEvent = Net.event("LabFree")
local fairEvent = Net.event("LabFair")
local performEvent = Net.event("LabPerform")
local travelEvent = Net.event("LabTravel")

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
heading("Race (puts its own weapon in your hand and its kit on the keys)")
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
			raceEvent:FireServer(id)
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

heading("Kit moves of your race: Show lets the performer do it")
local kitRows: { Frame } = {}
local kitOrder = order
order += 40
local function showKit(race: string)
	for _, r in kitRows do
		r:Destroy()
	end
	table.clear(kitRows)
	local kit = KitIndex.kits[race]
	if not kit then
		return
	end
	local lines = {}
	for i, id in kit.combo do
		table.insert(lines, { `M1 {i}`, id })
	end
	for _, slot in { "Q", "E", "R", "C", "X" } do
		table.insert(lines, { slot, kit.slots[slot] })
	end
	for i, line in lines do
		local move = kit.moves[line[2]]
		local r = row(30)
		r.LayoutOrder = kitOrder + i
		table.insert(kitRows, r)
		local clip = ClipIndex.get(race, move.clip)
		local price = if move.mana then `  {move.cooldown}s  {move.mana} mana  {move.stamina} stamina` else ""
		Theme.text(r, {
			Text = `{line[1]}   {move.name}   {if clip then "clip" else "NO CLIP YET"}   hit {move.hit}s of {move.duration}s{price}`,
			TextSize = 13,
			Size = UDim2.new(0, 560, 1, 0),
		})
		button(r, "Show", 580, 90, function()
			performEvent:FireServer(line[2])
			status.Text = `performer: {move.name}`
		end)
	end
end

heading("Old skill tree attacks (only used with a weapon that is not the race's own)")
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
	showKit(data.character.race)
end)

-- always on screen, so nothing has to be opened while testing
local bar = Theme.make(
	"ScreenGui",
	{ Name = "LabBar", ResetOnSpawn = false, DisplayOrder = 200 },
	player:WaitForChild("PlayerGui")
)
local strip = Theme.make("Frame", {
	BackgroundTransparency = 1,
	AnchorPoint = Vector2.new(1, 0.5),
	Position = UDim2.new(1, -8, 0.5, 0),
	Size = UDim2.fromOffset(96, 540),
}, bar)
Theme.make("UIListLayout", { Padding = UDim.new(0, 3), SortOrder = Enum.SortOrder.LayoutOrder }, strip)
local function chip(name: string, text: string, colour: Color3, at: number, onClick: () -> (), into: Frame?): TextButton
	local b = Theme.make("TextButton", {
		Name = name,
		Text = text,
		Font = Enum.Font.GothamBold,
		TextSize = 12,
		TextColor3 = Color3.new(1, 1, 1),
		BackgroundColor3 = colour,
		BackgroundTransparency = 0.15,
		BorderSizePixel = 0,
		LayoutOrder = at,
		Size = UDim2.fromOffset(92, 24),
	}, into or strip)
	Theme.make("UICorner", { CornerRadius = UDim.new(0, 6) }, b)
	b.Activated:Connect(onClick)
	return b
end
for i, id in raceIds do
	local c = Races[id].colour
	chip(id, Races[id].name, Color3.fromRGB(c[1], c[2], c[3]):Lerp(Color3.new(), 0.25), i, function()
		raceEvent:FireServer(id)
	end)
end
local SLATE, ON = Color3.fromRGB(58, 64, 78), Color3.fromRGB(214, 140, 50)
-- one click to every boss and monster
local places = Theme.make("Frame", {
	BackgroundTransparency = 1,
	AnchorPoint = Vector2.new(1, 0.5),
	Position = UDim2.new(1, -108, 0.5, 0),
	Size = UDim2.fromOffset(96, 540),
}, bar)
Theme.make("UIListLayout", { Padding = UDim.new(0, 3), SortOrder = Enum.SortOrder.LayoutOrder }, places)
local BOSS, BEAST = Color3.fromRGB(120, 46, 46), Color3.fromRGB(52, 88, 62)
for i, entry in
	{
		{ "aurel", "Aurel", BOSS },
		{ "drowned_toll", "Drowned Toll", BOSS },
		{ "bramble_witch_new", "Witch", BOSS },
		{ "vaelith", "Vaelith", BOSS },
		{ "hesta", "Hesta", BOSS },
		{ "antler_king", "Antler King", BOSS },
		{ "slagback", "Slagback", BOSS },
		{ "silk_matron", "Silk Matron", BOSS },
		{ "dust_heir", "Dust Heir", BOSS },
		{ "red_cradle", "Red Cradle", BOSS },
		{ "thorn_golem_new", "Thorn Golem", BOSS },
		{ "ridge_wolf", "Wolves", BEAST },
		{ "cloister_oni", "Oni", BEAST },
		{ "wendigo_new", "Wendigo", BEAST },
		{ "mire_slime", "Slime", BEAST },
		{ "briar_lurker", "Spitter", BEAST },
		{ "spawn", "Back to start", SLATE },
	} :: { { any } }
do
	chip(`go_{entry[1]}`, entry[2], entry[3], i, function()
		travelEvent:FireServer(entry[1])
		-- the menu frees the mouse; it shuts again so that the fight can start
		Screens.hide(window)
	end, places)
end
local speeds: { [number]: TextButton } = {}
for i, speed in { 1, 0.5, 0.25, 0.1 } do
	speeds[speed] = chip(`speed{i}`, `{speed}x speed`, SLATE, 20 + i, function()
		speedEvent:FireServer(speed)
	end)
end
local freeChip = chip("free", "Free casting", SLATE, 30, function()
	freeEvent:FireServer(player:GetAttribute("LabFree") ~= true)
end)
local fairChip = chip("fair", "Fair fight", SLATE, 31, function()
	fairEvent:FireServer(player:GetAttribute("LabFair") ~= true)
end)
-- the weapons no race button puts in the hand
for i, entry in
	{
		{ "iron_light_greatsword", "Light GS" },
		{ "iron_dual_blades", "Dual blades" },
		{ "iron_spear", "Spear" },
	}
do
	chip(`hold_{entry[1]}`, entry[2], SLATE, 31 + i, function()
		weaponEvent:FireServer(entry[1], "iron")
	end)
end
local tries = Theme.make("TextLabel", {
	Name = "Tries",
	Text = "",
	Font = Enum.Font.GothamBold,
	TextSize = 13,
	TextColor3 = Color3.new(1, 1, 1),
	TextStrokeTransparency = 0.4,
	BackgroundTransparency = 1,
	LayoutOrder = 40,
	Size = UDim2.fromOffset(92, 20),
}, strip)
local function light()
	local now = (workspace:GetAttribute("LabSpeed") :: number?) or 1
	for speed, b in speeds do
		b.BackgroundColor3 = if math.abs(speed - now) < 1e-3 then ON else SLATE
	end
	freeChip.BackgroundColor3 = if player:GetAttribute("LabFree") == true then ON else SLATE
	fairChip.BackgroundColor3 = if player:GetAttribute("LabFair") == true then ON else SLATE
	local go = player:GetAttribute("LabTries") :: number?
	tries.Text = if go then `Try {go}` else ""
end
workspace:GetAttributeChangedSignal("LabSpeed"):Connect(light)
player:GetAttributeChangedSignal("LabFree"):Connect(light)
player:GetAttributeChangedSignal("LabFair"):Connect(light)
player:GetAttributeChangedSignal("LabTries"):Connect(light)
light()

local opener = Theme.make("ScreenGui", { Name = "LabButton", ResetOnSpawn = false, DisplayOrder = 3 }, gui.Parent)
local open = Theme.make("TextButton", {
	Name = "Open",
	Text = "Lab ( ] )",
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
Theme.make("InputBinding", { KeyCode = Enum.KeyCode.RightBracket }, action)
Theme.make("InputBinding", { UIButton = open }, action)
action.Pressed:Connect(function()
	Screens.toggle(window)
end)
Net.event("Ready"):FireServer()
