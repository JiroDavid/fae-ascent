--!strict
-- the lines window for talkers and trainers on this client (with Features.Quests on, quest NPCs open the quest window
-- through NpcService instead; with it off they talk here from NpcLines.quest). Lines come from NpcLines (draft text
-- awaiting Jiro's approval), else NpcCast. Turning toward the player and gestures live in NpcMotion.client.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Cast = require(ReplicatedStorage.Shared.Data.NpcCast)
local NpcLines = require(ReplicatedStorage.Shared.Data.NpcLines)
local Npcs = require(ReplicatedStorage.Shared.Data.Npcs)
local Features = require(ReplicatedStorage.Shared.Features)
local Theme = require(script.Parent.Theme)

local player = Players.LocalPlayer

local gui = Theme.make(
	"ScreenGui",
	{ Name = "NpcTalk", ResetOnSpawn = false, DisplayOrder = 6, Enabled = false },
	player:WaitForChild("PlayerGui")
)
local box = Theme.panelFrame(gui, {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -200),
	Size = UDim2.fromOffset(480, 140),
})
Theme.fit(gui)
local nameLabel = Theme.text(
	box,
	{ Position = UDim2.fromOffset(16, 10), Size = UDim2.new(1, -32, 0, 20), TextSize = 17, TextColor3 = Theme.accent }
)
local lineLabel = Theme.text(box, {
	Position = UDim2.fromOffset(16, 36),
	Size = UDim2.new(1, -32, 0, 64),
	TextWrapped = true,
	TextYAlignment = Enum.TextYAlignment.Top,
	Font = Enum.Font.Gotham,
	TextSize = 15,
})
local nextButton = Theme.make("TextButton", {
	AnchorPoint = Vector2.new(1, 1),
	Position = UDim2.new(1, -12, 1, -10),
	Size = UDim2.fromOffset(96, 26),
	BackgroundColor3 = Theme.accent,
	Font = Enum.Font.GothamBold,
	TextSize = 14,
	TextColor3 = Color3.new(1, 1, 1),
	Text = "Next",
	AutoButtonColor = true,
}, box)
Theme.make("UICorner", { CornerRadius = UDim.new(0, 4) }, nextButton)

local talking: Cast.Named? = nil
local talkingName = ""
local talkingModel: Model? = nil
local lineIndex = 0
local lines: { string } = {}

local function closeTalk()
	talking, talkingModel = nil, nil
	gui.Enabled = false
	if player:GetAttribute("UIOpen") == "npc" then
		player:SetAttribute("UIOpen", nil)
	end
end

local function showLine()
	local n = talking
	if not n then
		return
	end
	if lineIndex > #lines then
		closeTalk()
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
	if not n or (quest and Features.Quests) then
		return
	end
	local pool = NpcLines.named[n.id] or (if quest then NpcLines.quest[n.id] else nil) or n.lines
	if #pool == 0 then
		return
	end
	local open = player:GetAttribute("UIOpen")
	if open and open ~= "npc" then
		return
	end
	talking = n
	talkingName = if quest and Npcs[n.id] then Npcs[n.id].name else n.name
	talkingModel = prompt:FindFirstAncestorOfClass("Model")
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
	lineIndex = 1
	player:SetAttribute("UIOpen", "npc")
	gui.Enabled = true
	showLine()
end)

local folder = workspace:WaitForChild("Npcs")
RunService.Heartbeat:Connect(function()
	local model = talkingModel
	if not talking or not model then
		return
	end
	local char = player.Character
	local me = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local r = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not me or not r or (r.Position - me.Position).Magnitude > 18 or not model:IsDescendantOf(folder) then
		closeTalk()
	end
end)
