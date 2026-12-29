--!strict
-- the counter menu and the small toast after a drink. The server decides everything (DrinkService); this only shows
-- the offers it sent and asks for one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Net = require(ReplicatedStorage.Shared.Net)
local Theme = require(script.Parent.Theme)

local player = Players.LocalPlayer
local menuEvent = Net.event("DrinkMenu")
local buyEvent = Net.event("DrinkBuy")
local resultEvent = Net.event("DrinkResult")

local CLOSE_AT = 14

local gui = Theme.make(
	"ScreenGui",
	{ Name = "Drinks", ResetOnSpawn = false, DisplayOrder = 6, Enabled = true },
	player:WaitForChild("PlayerGui")
)
Theme.fit(gui)

local box = Theme.panelFrame(gui, {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -200),
	Size = UDim2.fromOffset(360, 60),
	Visible = false,
})
Theme.text(box, {
	Position = UDim2.fromOffset(14, 8),
	Size = UDim2.new(1, -60, 0, 20),
	TextSize = 17,
	TextColor3 = Theme.accent,
	Text = "What will it be?",
})
local closeButton = Theme.make("TextButton", {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -8, 0, 6),
	Size = UDim2.fromOffset(26, 24),
	BackgroundTransparency = 1,
	Font = Enum.Font.GothamBold,
	TextSize = 16,
	TextColor3 = Theme.soft,
	Text = "X",
}, box)
local list = Theme.make("Frame", {
	Position = UDim2.fromOffset(10, 34),
	Size = UDim2.new(1, -20, 1, -42),
	BackgroundTransparency = 1,
}, box)
Theme.make("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, list)

local toast = Theme.panelFrame(gui, {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 90),
	Size = UDim2.fromOffset(380, 58),
	Visible = false,
})
local toastTitle = Theme.text(toast, {
	Position = UDim2.fromOffset(14, 7),
	Size = UDim2.new(1, -28, 0, 20),
	TextSize = 15,
	TextColor3 = Theme.accent,
})
local toastLine = Theme.text(toast, {
	Position = UDim2.fromOffset(14, 29),
	Size = UDim2.new(1, -28, 0, 20),
	Font = Enum.Font.Gotham,
	TextSize = 13,
	TextWrapped = true,
	TextTruncate = Enum.TextTruncate.AtEnd,
})

local counter: BasePart? = nil
local toastToken = 0

local function close()
	counter = nil
	box.Visible = false
	if player:GetAttribute("UIOpen") == "drink" then
		player:SetAttribute("UIOpen", nil)
	end
end

closeButton.Activated:Connect(close)

local function showToast(title: string, line: string, good: boolean)
	toastToken += 1
	local token = toastToken
	toastTitle.Text = title
	toastTitle.TextColor3 = if good then Theme.accent else Theme.danger
	toastLine.Text = line
	toast.Visible = true
	task.delay(3, function()
		if token == toastToken then
			toast.Visible = false
		end
	end)
	toast.Position = UDim2.new(0.5, 0, 0, 82)
	TweenService:Create(toast, TweenInfo.new(0.15), { Position = UDim2.new(0.5, 0, 0, 90) }):Play()
end

menuEvent.OnClientEvent:Connect(function(at: unknown, rows: unknown)
	if typeof(at) ~= "Instance" or not at:IsA("BasePart") or typeof(rows) ~= "table" then
		return
	end
	local open = player:GetAttribute("UIOpen")
	if open and open ~= "drink" then
		return
	end
	for _, ch in list:GetChildren() do
		if ch:IsA("GuiButton") then
			ch:Destroy()
		end
	end
	local n = 0
	for i, row in rows :: { any } do
		if typeof(row) ~= "table" or typeof(row.id) ~= "string" then
			continue
		end
		n += 1
		local button = Theme.make("TextButton", {
			LayoutOrder = i,
			Size = UDim2.new(1, 0, 0, 30),
			BackgroundColor3 = Color3.new(1, 1, 1),
			BackgroundTransparency = 0.2,
			AutoButtonColor = true,
			Font = Enum.Font.GothamBold,
			TextSize = 14,
			TextColor3 = Theme.ink,
			TextXAlignment = Enum.TextXAlignment.Left,
			Text = "   " .. tostring(row.name) .. "   -   " .. tostring(row.price) .. " coins",
		}, list)
		Theme.make("UICorner", { CornerRadius = UDim.new(0, 4) }, button)
		local id = row.id :: string
		button.Activated:Connect(function()
			if counter then
				buyEvent:FireServer(counter, id)
			end
		end)
	end
	if n == 0 then
		return
	end
	box.Size = UDim2.fromOffset(360, 42 + n * 36)
	counter = at
	box.Visible = true
	player:SetAttribute("UIOpen", "drink")
end)

resultEvent.OnClientEvent:Connect(function(res: unknown)
	if typeof(res) ~= "table" then
		return
	end
	local r = res :: any
	if r.ok then
		showToast(tostring(r.name) .. (if r.price then ` ({r.price} coins)` else ""), tostring(r.text), true)
		-- somebody else paid, the menu stays where it is
		if r.price then
			close()
		end
	else
		showToast("Not served", tostring(r.text), false)
	end
end)

RunService.Heartbeat:Connect(function()
	local at = counter
	if not at then
		return
	end
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") or not at.Parent or (root.Position - at.Position).Magnitude > CLOSE_AT then
		close()
	end
end)
