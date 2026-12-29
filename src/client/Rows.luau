--!strict
-- a list of entries like the lines of a ledger: a stone or a picture, a name, what there is to say, and one thing to do
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local ItemPicture = require(script.Parent:WaitForChild("ItemPicture"))

local make = Theme.make

export type Row = {
	title: string,
	about: string?,
	-- a second line in its own colour: costs, warnings, progress in words
	note: string?,
	noteColour: Color3?,
	glyph: string?,
	item: string?,
	-- 0 to 1, drawn as a blade under the words
	progress: number?,
	button: string?,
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

function Rows.add(list: ScrollingFrame, order: number, row: Row): Frame
	local open = row.open == true
	local wide = (list:GetAttribute("Wide") or 620) :: number
	-- an open row shows its picture large, on a phone a little less so
	local well = if open and row.item then (if Theme.small() then 104 else 150) else 54
	local left = if row.item then well + 12 elseif row.glyph then 58 else 14
	local right = if row.button then 132 else 10
	local room = wide - left - right
	-- what it costs must always be readable, the story behind it only once somebody asks
	local about = if row.about and open then lines(row.about, 14, 0.54, room) else 1
	local note = if row.note then lines(row.note, 15, 0.45, room) else 1
	local total = 20
		+ (if row.about then about * 18 + 1 else 0)
		+ (if row.note then note * 18 + 1 else 0)
		+ (if row.progress then 10 else 0)
	local high = math.max(if row.button then 54 else 44, total + 8, if open and row.item then well + 6 else 0)
	local box = make("Frame", {
		Name = row.title,
		BackgroundColor3 = if row.faded then Theme.panel else Theme.light,
		BorderSizePixel = 0,
		LayoutOrder = order,
		Size = UDim2.new(1, 0, 0, high),
	}, list)
	Theme.border(box, if open then Theme.accent else Theme.line, if open then 2 else 1)
	if row.item then
		local stage = make("Frame", {
			BackgroundColor3 = Theme.well,
			BorderSizePixel = 0,
			Position = UDim2.fromOffset(0, 0),
			Size = UDim2.new(0, well, 1, 0),
		}, box)
		ItemPicture(stage, row.item, { Size = UDim2.fromScale(1, 1) }, open)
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
	Theme.text(box, {
		Name = "Title",
		Position = UDim2.fromOffset(left, y),
		Size = UDim2.new(1, -left - right, 0, 20),
		Text = row.title,
		TextColor3 = if row.faded then Theme.soft else Theme.ink,
		TextSize = 17,
		TextTruncate = Enum.TextTruncate.AtEnd,
	})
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
				TextTruncate = if i == 1 and not open then Enum.TextTruncate.AtEnd else Enum.TextTruncate.None,
				TextWrapped = count > 1,
				TextYAlignment = if count > 1 then Enum.TextYAlignment.Top else Enum.TextYAlignment.Center,
			})
			y += count * 18 + 1
		end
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
		local b = Theme.button(box, "go", {
			Name = row.button,
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, -24, 0.5, 0),
			Size = UDim2.fromOffset(96, 44),
			Text = row.button,
			TextSize = 16,
		})
		Theme.enable(b, row.act ~= nil)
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
