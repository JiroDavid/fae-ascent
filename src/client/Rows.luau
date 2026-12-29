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
}

local Rows = {}

function Rows.list(parent: Instance, position: UDim2, size: UDim2): ScrollingFrame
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

function Rows.add(list: ScrollingFrame, order: number, row: Row): Frame
	local lines = 0
	for _, line in { row.about, row.note } do
		if line then
			lines += 1
		end
	end
	local high = math.max(if row.button then 54 else 44, 28 + lines * 19 + (if row.progress then 10 else 0))
	local box = make("Frame", {
		Name = row.title,
		BackgroundColor3 = if row.faded then Theme.panel else Theme.light,
		BorderSizePixel = 0,
		LayoutOrder = order,
		Size = UDim2.new(1, 0, 0, high),
	}, list)
	Theme.border(box, Theme.line, 1)
	local left = 14
	if row.item then
		local well = make("Frame", {
			BackgroundColor3 = Theme.well,
			BorderSizePixel = 0,
			Position = UDim2.fromOffset(0, 0),
			Size = UDim2.new(0, 54, 1, 0),
		}, box)
		ItemPicture(well, row.item, { Size = UDim2.fromScale(1, 1) })
		left = 66
	elseif row.glyph then
		local at = make("Frame", {
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(2, 0),
			Size = UDim2.new(0, 50, 1, 0),
		}, box)
		Theme.diamond(at, UDim2.fromScale(0.5, 0.5), 38, if row.faded then Theme.line else Theme.ink)
		Glyph.draw(at, row.glyph, 17, Theme.light, if row.faded then Theme.line else Theme.ink)
		left = 58
	end
	local right = if row.button then 132 else 10
	local total = 20 + lines * 19 + (if row.progress then 10 else 0)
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
			Theme.text(box, {
				FontFace = if i == 1 then Theme.BODY else Theme.LABEL,
				Position = UDim2.fromOffset(left, y),
				Size = UDim2.new(1, -left - right, 0, 18),
				Text = line,
				TextColor3 = if i == 2 and row.noteColour then row.noteColour else Theme.soft,
				TextSize = if i == 1 then 14 else 15,
				TextTruncate = Enum.TextTruncate.AtEnd,
			})
			y += 19
		end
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
			Size = UDim2.fromOffset(96, 40),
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
