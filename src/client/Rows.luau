--!strict
-- a list of entries like the lines of a ledger: a stone or a picture, a name, what there is to say, and one thing to do
local Counter = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Rules.Counter)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))

local make = Theme.make

export type Row = {
	title: string,
	about: string?,
	-- all of `about` can be read without opening the row
	whole: boolean?,
	-- a second line in its own colour: costs, warnings, progress in words
	note: string?,
	noteColour: Color3?,
	-- what it takes, one by one: a tick and ink for what is there, a cross and red for what is missing
	costs: { Counter.Cost }?,
	-- how many he has already, beside the name
	own: number?,
	-- the word the button says for this many seconds, `fresh` when it was not said yet: then the picture jumps
	answer: { word: string, left: number, fresh: boolean }?,
	glyph: string?,
	item: string?,
	-- draws its own picture where an item's would be
	picture: ((Frame) -> ())?,
	-- 0 to 1, drawn as a blade under the words
	progress: number?,
	button: string?,
	-- an outline in the page's ink instead of the filled red
	quiet: boolean?,
	-- no action means the button is flat and says why
	act: (() -> ())?,
	faded: boolean?,
	-- a press beside the button opens the row: a large picture that turns, and every word of the text
	open: boolean?,
	pick: (() -> ())?,
}

local Rows = {}

-- wide: how much room a row has, for lists whose text may take more than one line
function Rows.list(parent: Instance, position: UDim2, size: UDim2, wide: number?): ScrollingFrame
	local list = make("ScrollingFrame", {
		Name = "List",
		Active = true,
		AutomaticCanvasSize = Enum.AutomaticSize.Y,
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		CanvasSize = UDim2.new(),
		ElasticBehavior = Enum.ElasticBehavior.WhenScrollable,
		Position = position,
		ScrollBarImageColor3 = Theme.soft,
		ScrollBarThickness = 5,
		ScrollingDirection = Enum.ScrollingDirection.Y,
		Size = size,
	}, parent)
	list:SetAttribute("Wide", wide)
	Theme.scroll(list)
	make("UIListLayout", { Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, list)
	make("UIPadding", {
		PaddingLeft = UDim.new(0, 2),
		PaddingRight = UDim.new(0, 12),
		PaddingTop = UDim.new(0, 2),
		PaddingBottom = UDim.new(0, 4),
	}, list)
	return list
end

function Rows.clear(list: ScrollingFrame)
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

function Rows.heading(list: ScrollingFrame, order: number, text: string)
	local h = Theme.text(list, {
		LayoutOrder = order,
		Size = UDim2.new(1, 0, 0, 24),
		Text = string.upper(text),
		TextColor3 = Theme.soft,
		TextSize = 14,
	})
	return h
end

-- letters of a line that is this wide. Measured too narrow on purpose: an empty end is better than a word cut off
local function lines(text: string, size: number, letter: number, wide: number): number
	return math.max(1, math.ceil(#text / math.max(8, wide / (size * letter) - 3)))
end

-- where each part of the price stands: left edge, line, width
local SIGN, APART = 16, 14
local function flow(costs: { Counter.Cost }, room: number): ({ { number } }, number)
	local out, x, line = {}, 0, 0
	for _, cost in costs do
		local wide = math.min(room, SIGN + #cost.words * 15 * 0.38)
		if x > 0 and x + wide > room then
			x, line = 0, line + 1
		end
		table.insert(out, { x, line, wide })
		x += wide + APART
	end
	return out, line + 1
end

local JUMP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

function Rows.add(list: ScrollingFrame, order: number, row: Row): Frame
	local open, answer = row.open == true, row.answer
	local wide = (list:GetAttribute("Wide") or 620) :: number
	-- an open row shows its picture large, on a phone a little less so
	local well = if open and row.item then (if Theme.small() then 104 else 150) else 54
	local left = if row.item or row.picture then well + 12 elseif row.glyph then 58 else 14
	local right = if row.button then 132 else 10
	local room = wide - left - right
	-- what it costs must always be readable, the story behind it only once somebody asks
	local about = if row.about and (open or row.whole)
		then lines(row.about, 14, if row.whole then 0.46 else 0.54, room)
		else 1
	local note = if row.note then lines(row.note, 15, 0.45, room) else 1
	local costs = row.costs or {}
	local spots, costLines = flow(costs, room)
	local total = 20
		+ (if row.about then about * 18 + 1 else 0)
		+ (if row.note then note * 18 + 1 else 0)
		+ (if #costs > 0 then costLines * 18 + 1 else 0)
		+ (if row.progress then 10 else 0)
	local high = math.max(if row.button then 54 else 44, total + 8, if open and row.item then well + 6 else 0)
	local box = make("Frame", {
		Name = row.title,
		BackgroundColor3 = if row.faded then Theme.panel else Theme.light,
		BorderSizePixel = 0,
		LayoutOrder = order,
		Size = UDim2.new(1, 0, 0, high),
	}, list)
	Theme.round(box, Theme.CARD)
	Theme.border(box, if open then Theme.accent else Theme.line, if open then 2 else 1)
	if row.item or row.picture then
		local stage = make("Frame", {
			BackgroundColor3 = Theme.well,
			BorderSizePixel = 0,
			ClipsDescendants = true,
			Position = UDim2.fromOffset(5, 5),
			Size = UDim2.new(0, well - 4, 1, -10),
		}, box)
		Theme.round(stage, Theme.PICTURE)
		local picture: GuiObject? = nil
		if row.item then
			picture = ItemPicture(stage, row.item, { Size = UDim2.fromScale(1, 1) }, open)
		elseif row.picture then
			row.picture(stage)
		end
		if picture and answer and answer.fresh and not Theme.calm() then
			picture.Position = UDim2.fromOffset(0, 12)
			Theme.tween(picture, JUMP, { Position = UDim2.new() })
		end
	elseif row.glyph then
		local at = make("Frame", {
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(2, 0),
			Size = UDim2.new(0, 50, 1, 0),
		}, box)
		Theme.diamond(at, UDim2.fromScale(0.5, 0.5), 38, if row.faded then Theme.line else Theme.ink)
		Glyph.draw(at, row.glyph, 17, Theme.light, if row.faded then Theme.line else Theme.ink)
	end
	local y = (high - total) / 2
	local own = row.own or 0
	Theme.text(box, {
		Name = "Title",
		Position = UDim2.fromOffset(left, y),
		Size = UDim2.new(1, -left - right - (if own > 0 then 96 else 0), 0, 20),
		Text = row.title,
		TextColor3 = if row.faded then Theme.soft else Theme.ink,
		TextSize = 17,
		TextTruncate = Enum.TextTruncate.AtEnd,
	})
	if own > 0 then
		Theme.text(box, {
			Name = "Own",
			AnchorPoint = Vector2.new(1, 0),
			FontFace = Theme.LABEL,
			Position = UDim2.new(1, -right, 0, y),
			Size = UDim2.fromOffset(90, 20),
			Text = `You have {own}`,
			TextColor3 = Theme.ink,
			TextSize = 15,
			TextXAlignment = Enum.TextXAlignment.Right,
		})
	end
	y += 20
	for i, line in { row.about or false, row.note or false } :: { any } do
		if line then
			local count = if i == 1 then about else note
			Theme.text(box, {
				Name = if i == 1 then "About" else "Note",
				FontFace = if i == 1 then Theme.BODY else Theme.LABEL,
				Position = UDim2.fromOffset(left, y),
				Size = UDim2.new(1, -left - right, 0, count * 18),
				Text = line,
				TextColor3 = if i == 2 and row.noteColour then row.noteColour else Theme.soft,
				TextSize = if i == 1 then 14 else 15,
				TextTruncate = if i == 1
						and not open
						and not row.whole
					then Enum.TextTruncate.AtEnd
					else Enum.TextTruncate.None,
				TextWrapped = count > 1,
				TextYAlignment = if count > 1 then Enum.TextYAlignment.Top else Enum.TextYAlignment.Center,
			})
			y += count * 18 + 1
		end
	end
	for i, cost in costs do
		local spot = spots[i]
		local ink = if cost.enough then Theme.ink else Theme.danger
		local part = make("Frame", {
			Name = "Cost",
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(left + spot[1], y + spot[2] * 18),
			Size = UDim2.fromOffset(spot[3], 18),
		}, box)
		local sign = make("Frame", { BackgroundTransparency = 1, Size = UDim2.new(0, 12, 1, 0) }, part)
		Glyph.draw(sign, if cost.enough then "check" else "close", 11, ink, Theme.light)
		Theme.text(part, {
			FontFace = if cost.enough then Theme.LABEL else Theme.DISPLAY,
			Position = UDim2.fromOffset(SIGN, 0),
			Size = UDim2.new(1, -SIGN, 1, 0),
			Text = cost.words,
			TextColor3 = ink,
			TextSize = 15,
		})
	end
	if #costs > 0 then
		y += costLines * 18 + 1
	end
	local pick = row.pick
	if pick then
		make("TextButton", {
			Name = "Pick",
			BackgroundTransparency = 1,
			Size = UDim2.new(1, if row.button then -right else 0, 1, 0),
			Text = "",
			ZIndex = 2,
		}, box).Activated:Connect(function()
			pick()
		end)
	end
	if row.progress then
		local track = Theme.strip(box, {
			BackgroundColor3 = Theme.well,
			Position = UDim2.fromOffset(left, y + 3),
			Size = UDim2.new(1, -left - right - 10, 0, 5),
		})
		local done = math.clamp(row.progress, 0, 1)
		if done > 0 then
			Theme.strip(track, {
				BackgroundColor3 = if done >= 1 then Theme.good else Theme.gold,
				Size = UDim2.fromScale(done, 1),
				ZIndex = 2,
			})
		end
	end
	if row.button then
		local b = Theme.button(box, if row.quiet then "plain" else "go", {
			Name = row.button,
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, -12, 0.5, 0),
			Size = UDim2.fromOffset(104, 44),
			Text = row.button,
			TextSize = 16,
		})
		if row.quiet then
			(b:FindFirstChildOfClass("UIStroke") :: UIStroke).Color = Theme.ink
		else
			Theme.enable(b, row.act ~= nil)
		end
		-- it says what happened, and can be pressed again all the while
		if answer then
			local colour, ink = b.BackgroundColor3, b.TextColor3
			b.Text, b.BackgroundColor3, b.TextColor3 = answer.word, Theme.good, Theme.white
			task.delay(answer.left, function()
				if b.Parent then
					b.Text, b.BackgroundColor3, b.TextColor3 = row.button :: string, colour, ink
				end
			end)
		end
		local act = row.act
		if act then
			b.Activated:Connect(function()
				act()
			end)
		end
	end
	return box
end

return Rows
