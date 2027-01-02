--!strict
-- the lines window for talkers and trainers on this client (with Features.Quests on, quest NPCs open the quest window
-- through NpcService instead; with it off they talk here from NpcLines.quest). Lines come from NpcLines (draft text
-- awaiting Jiro's approval), else NpcCast. Turning toward the player and gestures live in NpcMotion.client.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cast = require(ReplicatedStorage.Shared.Data.NpcCast)
local NpcLines = require(ReplicatedStorage.Shared.Data.NpcLines)
local Npcs = require(ReplicatedStorage.Shared.Data.Npcs)
local Features = require(ReplicatedStorage.Shared.Features)
local Callers = require(script.Parent:WaitForChild("Callers"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))

local player = Players.LocalPlayer

local gui = Theme.screen("NpcTalk", 6)
local box = Theme.panelFrame(gui, {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -200),
	Size = UDim2.fromOffset(480, 168),
	Active = true,
	Visible = false,
})
Theme.fit(gui)
local nameLabel = Theme.text(box, {
	Position = UDim2.fromOffset(20, 12),
	Size = UDim2.new(1, -40, 0, 24),
	TextColor3 = Theme.accent,
	TextSize = 20,
})
local lineLabel = Theme.text(box, {
	FontFace = Theme.QUOTE,
	Position = UDim2.fromOffset(20, 40),
	Size = UDim2.new(1, -40, 0, 68),
	TextSize = 18,
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
})
local nextButton = Theme.button(box, "go", {
	Name = "Next",
	AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -16, 1, -14),
	Size = UDim2.fromOffset(112, 44),
	Text = "Next",
})

-- the small windows of phones draw this box at 0.72, the button has to stay 44 px for a finger
Theme.onDevice(function()
	local touch = Theme.touch()
	box.Size = UDim2.fromOffset(480, if touch then 186 else 168)
	nextButton.Size = UDim2.fromOffset(112, if touch then 62 else 44)
end)

local talking: Cast.Named? = nil
local talkingName = ""
local lineIndex = 0
local lines: { string } = {}

-- Screens closes it too: when the player walks off, is hit or falls
box:GetPropertyChangedSignal("Visible"):Connect(function()
	if not box.Visible then
		talking = nil
	end
end)

local function showLine()
	local n = talking
	if not n then
		return
	end
	if lineIndex > #lines then
		Screens.hide(box)
		return
	end
	nameLabel.Text = talkingName .. "  -  " .. n.title
	lineLabel.Text = lines[lineIndex]
	nextButton.Text = if lineIndex >= #lines then "Farewell" else "Next"
end
nextButton.Activated:Connect(function()
	lineIndex += 1
	showLine()
end)

ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt, who: Player)
	if who ~= player then
		return
	end
	local id = prompt:GetAttribute("NpcId")
	local n = type(id) == "string" and Cast.byId[id] or nil
	-- whoever is in Npcs has a sheet of his own there, with work or a counter
	local quest = n ~= nil and Npcs[n.id] ~= nil
	if not n or (quest and Features.Quests and not Callers.quiet[n.id]) then
		return
	end
	local pool = NpcLines.named[n.id] or (if quest then NpcLines.quest[n.id] else nil) or n.lines
	if #pool == 0 then
		return
	end
	local model = prompt:FindFirstAncestorOfClass("Model")
	local root = model and model:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) or (player:GetAttribute("UIOpen") and not box.Visible) then
		return
	end
	talking = n
	talkingName = if quest and Npcs[n.id] then Npcs[n.id].name else n.name
	-- the first line greets; the rest come in a fresh order each talk, at most four
	local rest = table.clone(pool)
	local first = table.remove(rest, 1)
	for i = #rest, 2, -1 do
		local j = math.random(1, i)
		rest[i], rest[j] = rest[j], rest[i]
	end
	lines = { first :: string }
	for i = 1, math.min(3, #rest) do
		table.insert(lines, rest[i])
	end
	local rumour = if Callers.rumour and n.id ~= "broker" then Callers.rumour() else nil
	if rumour then
		table.insert(lines, 2, rumour)
		lines[5] = nil
	end
	lineIndex = 1
	Screens.show(box, false, root)
	showLine()
end)
