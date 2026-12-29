--!strict
-- the sheet of a counter and the line after a drink. The server decides everything (DrinkService); this only shows
-- the offers it sent and asks for one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Data.Items)
local Net = require(ReplicatedStorage.Shared.Net)
local Counter = require(ReplicatedStorage.Shared.Rules.Counter)
local Drink = require(ReplicatedStorage.Shared.Rules.Drink)
local Purse = require(script.Parent:WaitForChild("Purse"))
local Rows = require(script.Parent:WaitForChild("Rows"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local player = Players.LocalPlayer
local menuEvent = Net.event("DrinkMenu")
local buyEvent = Net.event("DrinkBuy")
local resultEvent = Net.event("DrinkResult")

local gui = Theme.screen("Drinks", 6)
local sheet = Screens.sheet(gui, "What will it be?", Vector2.new(600, 440))
local list = Rows.list(sheet.body, UDim2.new(), UDim2.new(1, 8, 1, 0), sheet.size.X - 6)

local purse = Purse.new(sheet)
Net.event("ProfileChanged").OnClientEvent:Connect(function(snapshot: any)
	purse(snapshot.character.coins)
end)

local function full(): boolean
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.Health >= hum.MaxHealth
end
-- health comes back by itself while somebody reads the board
local notes: { [Frame]: { price: number, heal: number } } = {}
local watch: RBXScriptConnection? = nil
local function write()
	local whole = full()
	for box, row in notes do
		local label = box:FindFirstChild("Note") :: TextLabel?
		if label then
			label.Text = Drink.note(row.price, row.heal, whole)
		end
	end
end

local counter: BasePart? = nil
-- Screens closes it too: when the player walks off, is hit or falls
sheet.window:GetPropertyChangedSignal("Visible"):Connect(function()
	if not sheet.window.Visible then
		counter = nil
		if watch then
			watch:Disconnect()
			watch = nil
		end
	end
end)

menuEvent.OnClientEvent:Connect(function(at: unknown, rows: unknown)
	if typeof(at) ~= "Instance" or not at:IsA("BasePart") or typeof(rows) ~= "table" then
		return
	end
	if player:GetAttribute("UIOpen") and not sheet.window.Visible then
		return
	end
	Rows.clear(list)
	table.clear(notes)
	list.CanvasPosition = Vector2.zero
	local high = 0
	for i, row in rows :: { any } do
		if typeof(row) ~= "table" or typeof(row.id) ~= "string" then
			continue
		end
		local id = row.id :: string
		local made = Rows.add(list, i, {
			title = tostring(row.name),
			about = if row.text then tostring(row.text) else nil,
			whole = true,
			note = Drink.note(row.price, row.heal, full()),
			item = if Items[id] then id else nil,
			glyph = Counter.vessel(tostring(row.name), row.kind == "food"),
			button = "Buy",
			act = function()
				if counter then
					buyEvent:FireServer(counter, id)
				end
			end,
		})
		notes[made] = { price = row.price, heal = row.heal }
		high += made.Size.Y.Offset + 6
	end
	if high == 0 then
		return
	end
	sheet.resize(high + 6)
	counter = at
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if watch then
		watch:Disconnect()
	end
	watch = if hum then hum.HealthChanged:Connect(write) else nil
	Screens.show(sheet.window, false, at)
end)

resultEvent.OnClientEvent:Connect(function(res: unknown)
	if typeof(res) ~= "table" then
		return
	end
	local r = res :: any
	if not r.ok then
		TopLine.say(tostring(r.text), Theme.danger, 3)
		return
	end
	local name, text = tostring(r.name), tostring(r.text)
	-- a narrow screen reads them one after the other
	if (#name + #text) * 7.5 + 50 > Theme.view().X - 200 then
		TopLine.say(name, Theme.gold, 1.6)
		TopLine.say(text, Theme.white, 3)
	else
		TopLine.say(`{name}. {text}`, Theme.gold, 3)
	end
	-- somebody else paid, the sheet stays where it is
	if r.price then
		Screens.hide(sheet.window)
	end
end)
