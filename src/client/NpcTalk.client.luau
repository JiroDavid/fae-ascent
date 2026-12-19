--!strict
-- the interactable NPCs on this client: the lines window for talkers and trainers (quest NPCs open the quest
-- window through NpcService instead), and a turn toward the player while they stand close. The NPCs themselves
-- are built by the server (NpcRigService) and their idle loop plays from there.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Cast = require(ReplicatedStorage.Shared.Data.NpcCast)
local Theme = require(script.Parent.Theme)

local player = Players.LocalPlayer
local NEAR, TURN_SPEED = 13, 4

local gui = Theme.make("ScreenGui", { Name = "NpcTalk", ResetOnSpawn = false, DisplayOrder = 6, Enabled = false }, player:WaitForChild("PlayerGui"))
local box = Theme.panelFrame(gui, {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -110),
	Size = UDim2.fromOffset(480, 140),
})
Theme.fit(gui)
local nameLabel = Theme.text(box, { Position = UDim2.fromOffset(16, 10), Size = UDim2.new(1, -32, 0, 20), TextSize = 17, TextColor3 = Theme.accent })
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
local talkingModel: Model? = nil
local lineIndex = 0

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
	if lineIndex > #n.lines then
		closeTalk()
		return
	end
	nameLabel.Text = n.name .. "  -  " .. n.title
	lineLabel.Text = n.lines[lineIndex]
	nextButton.Text = if lineIndex >= #n.lines then "Farewell" else "Next"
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
	if not n or n.role == "quest" or #n.lines == 0 then
		return
	end
	local open = player:GetAttribute("UIOpen")
	if open and open ~= "npc" then
		return
	end
	talking = n
	talkingModel = prompt:FindFirstAncestorOfClass("Model")
	lineIndex = 1
	player:SetAttribute("UIOpen", "npc")
	gui.Enabled = true
	showLine()
end)

-- turn toward the player while they are close, back to the post afterwards (local only; the server rig stays put)
local folder = workspace:WaitForChild("Npcs")
local turning: { [Model]: number } = {}
local function focus(): Vector3?
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	return root and root.Position
end

RunService.RenderStepped:Connect(function(dt: number)
	local f = focus()
	if talking and talkingModel and f then
		local r = talkingModel:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not r or (r.Position - f).Magnitude > 18 then
			closeTalk()
		end
	end
	if not f then
		return
	end
	for _, m in folder:GetChildren() do
		if not m:IsA("Model") then
			continue
		end
		local root = m:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root then
			continue
		end
		local home = m:GetAttribute("Yaw")
		if type(home) ~= "number" then
			continue
		end
		local d = f - root.Position
		local flat = Vector3.new(d.X, 0, d.Z)
		local near = flat.Magnitude < NEAR
		local cur = turning[m]
		if not near and cur == nil then
			continue
		end
		cur = cur or home
		local target = if near then math.atan2(-flat.X, -flat.Z) else home
		local diff = (target - cur + math.pi) % (2 * math.pi) - math.pi
		local step = diff * math.min(1, dt * TURN_SPEED)
		cur += step
		if not near and math.abs(diff) < 0.01 then
			cur = home
			turning[m] = nil
		else
			turning[m] = cur
		end
		root.CFrame = CFrame.new(root.Position) * CFrame.Angles(0, cur, 0)
	end
end)
folder.ChildRemoved:Connect(function(m)
	turning[m :: Model] = nil
end)
