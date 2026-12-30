--!strict
-- the card after a boss has fallen: his name, what it brought this player and who fought. It hangs from the top like the
-- lines there, a blade with two shorter ones under it, and asks for no button. The words and the choice: Rules/Victory
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
if not require(Shared:WaitForChild("Features")).Combat then
	return
end
local Net = require(Shared.Net)
local HudLayout = require(Shared.Rules.HudLayout)
local Rule = require(Shared.Rules.Victory)
local BossFall = require(script.Parent:WaitForChild("BossFall"))
local BossTitle = require(script.Parent:WaitForChild("BossTitle"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local make = Theme.make
local STAY, LEAVE = 3.8, 0.18
local OUT = TweenInfo.new(LEAVE, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local IN = TweenInfo.new(0.28, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local COLOURS: { [string]: Color3 } = { xp = Theme.white, coins = Theme.gold, rank = Theme.steel, item = Theme.white }

local player = game:GetService("Players").LocalPlayer
local gui = Theme.screen("Victory", 3, { Enabled = false })
local shown: Frame? = nil

local function wide(text: string, size: number): number
	return math.ceil(#text * size * 0.47) + 6
end

local function band(parent: Instance, y: number, w: number, h: number): Frame
	return Theme.strip(parent, {
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundColor3 = Theme.night,
		BackgroundTransparency = 0.12,
		Position = UDim2.new(0.5, 0, 0, y),
		Size = UDim2.fromOffset(w, h),
	}, true)
end

local function words(parent: Instance, text: string, size: number, colour: Color3, props: { [string]: any }): TextLabel
	local all: { [string]: any } = {
		Text = text,
		TextColor3 = colour,
		TextSize = size,
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 2,
	}
	for key, value in props do
		all[key] = value
	end
	return Theme.text(parent, all)
end

type Part = { gain: Rule.Gain, text: string, w: number }
-- the names of the items go first when the window is too narrow for them, their pictures stay
local function measure(
	gains: { Rule.Gain },
	size: number,
	picture: number,
	gap: number,
	most: number
): ({ Part }, number)
	local parts: { Part } = {}
	local total = 0
	for try = 1, 2 do
		parts, total = {}, 0
		for i, gain in gains do
			local text = gain.text
			if gain.item and try == 2 then
				text = if (gain.count or 1) > 1 then `x{gain.count}` else ""
			end
			local w = (if gain.item then picture + (if text == "" then 0 else 4) else 0)
				+ (if text == "" then 0 else wide(text, size))
			table.insert(parts, { gain = gain, text = text, w = w })
			total += w + (if i > 1 then gap else 0)
		end
		if total <= most then
			break
		end
	end
	return parts, total
end

local function build(card: Rule.Card)
	local view = Theme.view()
	local box = HudLayout.card(view.X, view.Y, Theme.phone(), Theme.touch(), Theme.hudScale())
	local short, most = box.short, box.w / box.scale - 60
	local first = card.times <= 1
	local root = make("Frame", {
		Name = "Card",
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundTransparency = 1,
		Position = UDim2.new(0.5, 0, 0, box.y),
		Size = UDim2.fromOffset(box.w / box.scale, box.h / box.scale),
	}, gui)
	make("UIScale", { Scale = box.scale }, root)

	local title, size = Rule.title(card.boss), if short then 16 else 23
	local times = Rule.times(card.times)
	local high = if short then 21 else 34
	local y = 0
	if not short then
		Theme.outline(words(root, times, 15, if first then Theme.gold else Theme.white, {
			FontFace = Theme.LABEL,
			Size = UDim2.new(1, 0, 0, 18),
		}))
		y = 20
	end
	local blade = band(root, y, wide(title, size) + high + 14, high)
	words(blade, title, size, if first then Theme.gold else Theme.white, { Size = UDim2.fromScale(1, 1) })
	y += high + (if short then 1 else 4)

	local row = if short then 22 else 36
	local letters, picture, gap = if short then 13 else 16, row - 2, if short then 16 else 24
	local parts, total = measure(Rule.gains(card), letters, picture, gap, most)
	local tray = band(root, y, total + 20, row)
	tray.Name = "Gains"
	local x = 10
	for i, part in parts do
		if i > 1 then
			Theme.diamond(tray, UDim2.new(0, x + gap / 2, 0.5, 0), if short then 5 else 6, Theme.steel, 2)
			x += gap
		end
		local item, from = part.gain.item, x
		if item then
			ItemPicture(tray, item, {
				Position = UDim2.fromOffset(from, 1),
				Size = UDim2.fromOffset(picture, picture),
				ZIndex = 2,
			})
			from += picture + 4
		end
		if part.text ~= "" then
			words(tray, part.text, letters, COLOURS[part.gain.kind], {
				Position = UDim2.fromOffset(from, 0),
				Size = UDim2.new(0, wide(part.text, letters), 1, 0),
				TextXAlignment = if item then Enum.TextXAlignment.Left else Enum.TextXAlignment.Center,
			})
		end
		x += part.w
	end
	y += row + (if short then 1 else 5)

	-- as many names as there is room for, never half of one
	local foot = if short then 12 else 15
	local before = if short then `{times}. ` else ""
	local text = ""
	for count = Rule.MOST, 1, -1 do
		text = before .. Rule.names(card.names, player.DisplayName, count)
		if wide(text, foot) <= most then
			break
		end
	end
	Theme.outline(words(root, text, foot, Theme.white, {
		Position = UDim2.fromOffset(0, y),
		Size = UDim2.new(1, 0, 0, if short then 14 else 18),
		TextTruncate = Enum.TextTruncate.AtEnd,
	}))
	return root, box
end

local function open(card: Rule.Card)
	if shown then
		shown:Destroy()
	end
	local root, box = build(card)
	shown = root
	ScreenClear.set(gui, true)
	if not Theme.calm() then
		local home = root.Position
		root.Position = home - UDim2.fromOffset(0, box.h + HudLayout.BAR)
		Theme.tween(root, IN, { Position = home })
	end
end

local function close()
	local root = shown
	shown = nil
	if not root then
		return
	end
	if not Theme.calm() and player:GetAttribute("UIOpen") ~= true then
		Theme.tween(root, OUT, { Position = root.Position - UDim2.fromOffset(0, root.AbsoluteSize.Y + HudLayout.BAR) })
		-- the next line comes to the same place, so it waits until the card is out of the way
		task.wait(LEAVE)
	end
	root:Destroy()
	ScreenClear.set(gui, false)
end

local function tell(card: Rule.Card)
	-- first his name is struck out and the place is quiet for a moment (client/BossTitle), then what it brought
	task.wait(1.2)
	while ScreenClear.busy() or BossTitle.busy() or BossFall.busy() do
		task.wait(0.1)
	end
	TopLine.moment({
		kind = "card",
		-- behind a scene and the end of his blade it may wait, but not for the next fight
		till = os.clock() + 20,
		seconds = STAY,
		began = function()
			open(card)
		end,
		ended = close,
	})
end
Net.event("Victory").OnClientEvent:Connect(tell)
