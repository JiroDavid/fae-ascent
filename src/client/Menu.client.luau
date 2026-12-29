--!strict
-- G: character, settings and controls. M: one survey sheet for every island, with a key of numbered places
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Outfits = require(Shared.Data.Outfits) :: any
local Map = require(Shared.Data.MapLayout)
local Features = require(Shared.Features)
local GraphicsRules = require(Shared.Rules.Graphics)
local Controls = require(Shared.Data.Controls)
local Lessons = require(Shared.Rules.Lessons)
local Look = require(Shared.Rules.Look)
local Marks = require(Shared.Rules.Marks)
local Progression = require(Shared.Rules.Progression)
local Net = require(Shared.Net)
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))
local IslandMap = require(script.Parent:WaitForChild("IslandMap"))
local MapStamp = require(script.Parent:WaitForChild("MapStamp"))
local MenuBar = require(script.Parent:WaitForChild("MenuBar"))
local Rows = require(script.Parent:WaitForChild("Rows"))
local PadSign = require(script.Parent:WaitForChild("PadSign"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local change = ReplicatedStorage:WaitForChild("ChangeLook") :: RemoteEvent
local player = Players.LocalPlayer
local make = Theme.make
local CENTRE = Vector2.new(0.5, 0.5)

local gui = Theme.screen("Menus", 5)
local context = make("InputContext", {}, script)
local function bind(name: string, keys: { Enum.KeyCode }): InputAction
	local action = make("InputAction", { Name = name }, context)
	for _, key in keys do
		make("InputBinding", { KeyCode = key }, action)
	end
	return action
end

---------------------------------------------------------------- menu
local menu = Screens.sheet(gui, "Menu", Vector2.new(620, 434))
local pages: { GuiObject } = {}
local mark: (number) -> ()
local LINE = if menu.compact then 50 else 58
-- what each page needs, the sheet is never taller than that
local HEIGHTS = { 2 * LINE, 6 * LINE, 6 * LINE }
local turned = 1
local function turn(to: number)
	mark(to)
	turned = to
	menu.resize(HEIGHTS[to])
	for i, page in pages do
		page.Visible = i == to
	end
end
mark = Screens.tabs(menu, { "Character", "Settings", "Controls" }, turn)
for i = 1, 3 do
	pages[i] = if menu.compact and i > 1
		-- six lines of 48 do not fit a phone, nor do the keys in a low window
		then make("ScrollingFrame", {
			Active = true,
			BackgroundTransparency = 1,
			BorderSizePixel = 0,
			CanvasSize = UDim2.fromOffset(0, HEIGHTS[i]),
			ScrollBarImageColor3 = Theme.soft,
			ScrollBarThickness = 5,
			ScrollingDirection = Enum.ScrollingDirection.Y,
			Size = UDim2.new(1, 10, 1, 0),
			Visible = false,
		}, menu.body)
		else make(
			"Frame",
			{ BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Visible = false },
			menu.body
		)
end

for _, page in pages do
	if page:IsA("ScrollingFrame") then
		Theme.scroll(page)
	end
end

local function setting(page: GuiObject, row: number, words: string, about: string?): Frame
	local line = make("Frame", {
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(0, (row - 1) * LINE),
		Size = UDim2.new(1, if page:IsA("ScrollingFrame") then -16 else 0, 0, LINE - 6),
	}, page)
	Theme.text(line, {
		Position = UDim2.fromOffset(4, if about then 2 else 0),
		Size = UDim2.new(0.5, 0, if about then 0 else 1, if about then 22 else 0),
		Text = words,
		TextSize = 18,
	})
	if about then
		Theme.text(line, {
			FontFace = Theme.BODY,
			Position = UDim2.fromOffset(4, 24),
			Size = UDim2.new(0.6, 0, 0, 18),
			Text = about,
			TextColor3 = Theme.soft,
			TextSize = 14,
		})
	end
	make("Frame", {
		BackgroundColor3 = Theme.line,
		BorderSizePixel = 0,
		Position = UDim2.new(0, 0, 1, 2),
		Size = UDim2.new(1, 0, 0, 1),
	}, line)
	return line
end

-- outfits that were not bought yet are passed over, so the save is needed here
local character: Progression.Profile? = nil
Net.event("ProfileChanged").OnClientEvent:Connect(function(data: { character: Progression.Profile })
	character = data.character
end)

local function chooser(kind: string, list: any, row: number, about: string)
	local line = setting(pages[1], row, kind, about)
	local name = Theme.text(line, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -48, 0, 0),
		Size = UDim2.new(0, 170, 1, 0),
		Text = list[Theme.number(player, kind, 1)].name,
		TextSize = 18,
		TextXAlignment = Enum.TextXAlignment.Center,
	})
	for _, side in { -1, 1 } do
		local b = Theme.button(line, "plain", {
			Name = kind .. (if side < 0 then "Back" else "Next"),
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, if side < 0 then -220 else -2, 0.5, 0),
			Size = UDim2.fromOffset(44, 44),
			Text = "",
		})
		Glyph.draw(b, if side < 0 then "left" else "right", 18, Theme.ink, Theme.light)
		b.Activated:Connect(function()
			if character then
				change:FireServer(kind, Look.step(character, kind, side))
			end
		end)
	end
	player:GetAttributeChangedSignal(kind):Connect(function()
		name.Text = list[Theme.number(player, kind, 1)].name
	end)
end
chooser("Outfit", Outfits.outfits, 1, "Shown to everyone")
chooser("Hair", Outfits.hairs, 2, "My Hair is your own hair")

-- Graphics: High is the game as designed, Medium and Low trade detail for frame rate (GraphicsMode, Rules.Graphics)
do
	local line = setting(pages[2], 1, "Graphics")
	local levels: { [string]: TextButton } = {}
	local function paint()
		for name, b in levels do
			local on = name == GraphicsMode.level
			b.BackgroundColor3 = if on then Theme.accent else Theme.light
			b.TextColor3 = if on then Theme.white else Theme.ink
		end
	end
	for i, name in GraphicsRules.LEVELS do
		local b = Theme.button(line, "plain", {
			Name = name,
			AnchorPoint = Vector2.new(1, 0.5),
			Position = UDim2.new(1, -2 - (#GraphicsRules.LEVELS - i) * 92, 0.5, 0),
			Size = UDim2.fromOffset(86, 44),
			Text = name,
		})
		levels[name] = b
		b.Activated:Connect(function()
			GraphicsMode.set(name)
		end)
	end
	GraphicsMode.onChanged(paint)
	paint()
end
-- save is for the ones the server keeps, it answers through the attribute. The others live as long as the visit
local function toggle(row: number, words: string, attribute: string, about: string?, save: ((boolean) -> ())?)
	if not save then
		player:SetAttribute(attribute, true)
	end
	local line = setting(pages[2], row, words, about)
	-- the whole line can be tapped, the blade and its stone only show the state
	local b = make("TextButton", {
		Name = attribute,
		BackgroundTransparency = 1,
		Size = UDim2.fromScale(1, 1),
		Text = "",
		ZIndex = 3,
	}, line) :: TextButton
	local state = Theme.text(line, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -92, 0, 0),
		Size = UDim2.new(0, 60, 1, 0),
		TextColor3 = Theme.soft,
		TextXAlignment = Enum.TextXAlignment.Right,
		TextSize = 17,
	})
	local track = Theme.strip(line, {
		AnchorPoint = Vector2.new(1, 0.5),
		BackgroundColor3 = Theme.good,
		Position = UDim2.new(1, -18, 0.5, 0),
		Size = UDim2.fromOffset(48, 12),
	}, true)
	local stone = Theme.diamond(track, UDim2.fromScale(1, 0.5), 28, Theme.panel, 3)
	Theme.border(stone, Theme.ink, 2)
	local function paint()
		local on = player:GetAttribute(attribute) ~= false
		state.Text = if on then "On" else "Off"
		track.BackgroundColor3 = if on then Theme.good else Theme.line
		Theme.tween(stone, TweenInfo.new(0.14), { Position = UDim2.fromScale(if on then 1 else 0, 0.5) })
	end
	b.Activated:Connect(function()
		local on = player:GetAttribute(attribute) == false
		if save then
			save(on)
		else
			player:SetAttribute(attribute, on)
		end
	end)
	player:GetAttributeChangedSignal(attribute):Connect(paint)
	paint()
end
toggle(2, "Speed lines and effects", "Effects")
toggle(3, "Camera shake", "Shake")
toggle(4, "Music", "Music")
toggle(5, "Sound effects", "Sfx")
toggle(6, "Tips for new players", Lessons.SWITCH, "Short tips at the top of the screen", function(on)
	Net.event(Lessons.REMOTE):FireServer(on)
end)

-- what every key does, for the device in hand. This used to be a line of small text across the fight
local function controls()
	local page = pages[3]
	local function high(height: number)
		HEIGHTS[3] = height
		if page:IsA("ScrollingFrame") then
			page.CanvasSize = UDim2.fromOffset(0, height)
		end
		if turned == 3 then
			menu.resize(height)
		end
	end
	page:ClearAllChildren()
	if Theme.touch() then
		for i, words in
			{
				"Tap the big sword button to attack. Hold it to keep going.",
				"Hold the crosshair button to aim, then attack.",
				"The buttons above jump are your skills. A number shows the seconds until one is ready.",
				"The arrows dash. The bent arrow rolls: nothing can hurt you in a roll.",
				"The buttons at the top open your bag, skills, quests and map.",
			}
		do
			Theme.diamond(page, UDim2.fromOffset(12, i * 42 - 21), 14, Theme.accent)
			Theme.text(page, {
				FontFace = Theme.BODY,
				Position = UDim2.fromOffset(32, (i - 1) * 42),
				Size = UDim2.new(1, -36, 0, 42),
				Text = words,
				TextWrapped = true,
			})
		end
		high(5 * 42)
		return
	end
	local pad = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
	local rows = Controls.list(pad, Features.Combat, Features.Quests)
	-- the list grows with the game, the lines move together before it leaves the sheet
	local line = if menu.compact then 44 else math.min(44, menu.size.Y // math.ceil(#rows / 2))
	local at = 0
	for _, row in rows do
		local x, y = at % 2, at // 2
		at += 1
		local entry = make("Frame", {
			BackgroundTransparency = 1,
			Position = UDim2.new(x * 0.5, x * 8, 0, y * line),
			Size = UDim2.new(0.5, -8, 0, line - 4),
		}, page)
		local plate = Theme.text(entry, {
			BackgroundColor3 = Theme.ink,
			BackgroundTransparency = 0,
			Position = UDim2.fromOffset(0, 2),
			Size = UDim2.new(0, 104, 1, -4),
			Text = row.key,
			TextColor3 = Theme.light,
			TextSize = 16,
			TextXAlignment = Enum.TextXAlignment.Center,
		})
		local codes = if pad then Controls.padCodes(row.key) else {}
		if #codes > 0 then
			plate.Text = ""
			-- four in a row would touch the edges
			local across = math.min(26, 96 // #codes)
			make("UIListLayout", {
				FillDirection = Enum.FillDirection.Horizontal,
				HorizontalAlignment = Enum.HorizontalAlignment.Center,
				SortOrder = Enum.SortOrder.LayoutOrder,
				VerticalAlignment = Enum.VerticalAlignment.Center,
			}, plate)
			for i, code in codes do
				make("ImageLabel", {
					BackgroundTransparency = 1,
					Image = PadSign.image(code),
					LayoutOrder = i,
					Size = UDim2.fromOffset(across, across),
				}, plate)
			end
		end
		Theme.text(entry, {
			FontFace = Theme.BODY,
			Position = UDim2.fromOffset(116, 0),
			Size = UDim2.new(1, -116, 1, 0),
			Text = row.name,
			TextSize = 15,
		})
	end
	high(math.ceil(at / 2) * line)
end
Theme.onDevice(controls)
turn(1)
-- not I or O: Roblox's camera takes both to zoom, whatever our priority
local menuAction = bind("Menu", { Enum.KeyCode.G, Enum.KeyCode.DPadRight })
MenuBar.add("Menu", "menu", menuAction, "G")
menuAction.Pressed:Connect(function()
	Screens.toggle(menu.window)
end)
Screens.stop("Menu", menu.window)

---------------------------------------------------------------- map
type Spot = {
	kind: Marks.Kind,
	name: string,
	about: string,
	x: number,
	z: number,
	small: boolean?,
	-- signs speak for themselves, the other places are numbered
	number: number,
	colour: Color3,
	area: string?,
	r: number?,
}
local spots: { { Spot } } = {}
for i in IslandMap.VIEWS do
	spots[i] = {}
end
local numbered: { number } = {}
for _, entry in Marks.places do
	local i = IslandMap.viewAt(entry.x, entry.z)
	if entry.kind ~= "dock" and entry.kind ~= "camp" then
		numbered[i] = (numbered[i] or 0) + 1
	end
	table.insert(spots[i], {
		number = numbered[i] or 0,
		kind = entry.kind,
		name = entry.name,
		about = entry.about,
		x = entry.x,
		z = entry.z,
		small = entry.kind == "hall",
		colour = MapStamp.colour(entry.kind),
		area = entry.area,
		r = entry.r,
	})
end

local map = Screens.sheet(gui, "Map", Vector2.new(960, 640))
local side = map.size.Y
local boardFrame = make("Frame", {
	BackgroundColor3 = Color3.fromRGB(205, 211, 202),
	BorderSizePixel = 0,
	Size = UDim2.fromOffset(side, side),
}, map.body)
Theme.border(boardFrame, Theme.ink, 1.5)
local KEY_X = side + 20
local place = Theme.text(map.body, {
	Position = UDim2.fromOffset(KEY_X, 0),
	Size = UDim2.new(1, -KEY_X, 0, 26),
	TextSize = if map.compact then 18 else 23,
})
local tally = Theme.text(map.body, {
	FontFace = Theme.BODY,
	Position = UDim2.fromOffset(KEY_X, 26),
	Size = UDim2.new(1, -KEY_X, 0, 20),
	TextColor3 = Theme.soft,
	TextSize = 14,
})
local key = Rows.list(map.body, UDim2.fromOffset(KEY_X, 50), UDim2.new(1, -KEY_X + 8, 1, -50))
local boards: { [number]: Frame } = {}
local lands: { [number]: Frame } = {}
local shownView = 1
local found: { [string]: boolean } = {}
local me: Frame? = nil
local goal: Frame? = nil
local giverStones: { Frame } = {}

local function marker(parent: Instance, view: IslandMap.View, spot: Spot)
	local at = IslandMap.at(view, spot.x, spot.z)
	if spot.r then
		MapStamp.field(parent, spot.kind, at, spot.r / view.span * side, 2)
	end
	if MapStamp.sign(parent, spot.kind, at, if map.compact then 18 else 24, 3) then
		return
	end
	if map.compact and spot.small then
		-- eight numbers in one street would lie on top of each other
		Theme.border(Theme.diamond(parent, at, 9, spot.colour, 2), Theme.light, 1)
		return
	end
	local across = if map.compact or spot.small then 20 else 26
	Theme.border(Theme.diamond(parent, at, across, spot.colour, 3), Theme.light, 1.5)
	Theme.text(parent, {
		AnchorPoint = CENTRE,
		Position = at,
		Size = UDim2.fromOffset(24, 18),
		Text = tostring(spot.number),
		TextColor3 = Theme.light,
		TextSize = if across > 20 then 15 else 13,
		TextXAlignment = Enum.TextXAlignment.Center,
		ZIndex = 4,
	})
end

local function openLand(i: number, board: Frame)
	local land = make("Frame", { Name = "Land", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, board)
	lands[i] = land
	IslandMap.draw(land, IslandMap.VIEWS[i], side)
end

local function openBoard(i: number)
	if boards[i] then
		if not lands[i] then
			openLand(i, boards[i])
		end
		return
	end
	local view = IslandMap.VIEWS[i]
	local board = make("Frame", {
		Name = view.name,
		BackgroundTransparency = 1,
		ClipsDescendants = true,
		Size = UDim2.fromScale(1, 1),
	}, boardFrame)
	openLand(i, board)
	for _, spot in spots[i] do
		marker(board, view, spot)
	end
	boards[i] = board
end

-- one line of the key. The stone is filled in by the caller
local function keyLine(order: number, name: string, about: string, tone: Color3, warn: boolean): Frame
	local told = about ~= ""
	local line = make("Frame", {
		BackgroundTransparency = 1,
		LayoutOrder = order,
		Size = UDim2.new(1, 0, 0, if told then 40 else 28),
	}, key)
	Theme.text(line, {
		Position = UDim2.fromOffset(40, 0),
		Size = UDim2.new(1, -40, 0, if told then 21 else 28),
		Text = name,
		TextColor3 = tone,
		TextSize = 16,
		TextTruncate = Enum.TextTruncate.AtEnd,
	})
	if told then
		Theme.text(line, {
			FontFace = Theme.BODY,
			Position = UDim2.fromOffset(40, 20),
			Size = UDim2.new(1, -40, 0, 18),
			Text = about,
			TextColor3 = if warn then Theme.danger else Theme.soft,
			TextSize = 14,
		})
	end
	return line
end

local STONE = UDim2.new(0, 16, 0.5, 0)
local function writeKey()
	Rows.clear(key)
	for _, stone in giverStones do
		stone:Destroy()
	end
	table.clear(giverStones)
	local view = IslandMap.VIEWS[shownView]
	local p = character
	for i, giver in if Features.Quests and p then Marks.givers(p) else {} do
		if IslandMap.viewAt(giver.x, giver.z) == shownView then
			local about = if giver.ready then "Collect your reward" else "Has a quest for you"
			MapStamp.giver(keyLine(i - 100, giver.name, about, Theme.ink, false), STONE, 28, 1, giver.ready)
			local at = IslandMap.at(view, giver.x, giver.z)
			local across = if map.compact then 18 else 24
			table.insert(giverStones, MapStamp.giver(boardFrame, at, across, 6, giver.ready, giver.beside))
		end
	end
	local known, all = 0, 0
	for order, spot in spots[shownView] do
		local seen = spot.area == nil or found[spot.area] == true
		if spot.area then
			all += 1
			known += if seen then 1 else 0
		end
		local line = keyLine(
			order,
			if seen then spot.name else "Not found yet",
			spot.about,
			if seen then Theme.ink else Theme.soft,
			spot.colour == Theme.danger
		)
		if not MapStamp.sign(line, spot.kind, STONE, 28, 1) then
			local plain = map.compact and spot.small == true
			Theme.diamond(line, STONE, if plain then 11 else 28, if seen then spot.colour else Theme.soft)
			Theme.text(line, {
				AnchorPoint = CENTRE,
				Position = STONE,
				Size = UDim2.fromOffset(28, 18),
				Text = if plain then "" else tostring(spot.number),
				TextColor3 = Theme.light,
				TextXAlignment = Enum.TextXAlignment.Center,
				ZIndex = 2,
			})
		end
	end
	tally.Text = if all > 0
		then `{known} of {all} {if all == 1 then "place" else "places"} found`
		else "No enemies here"
end

local showTab: (number) -> ()
local function showIsland(i: number)
	shownView = i
	showTab(i)
	openBoard(i)
	for other, board in boards do
		board.Visible = other == i
		local land = lands[other]
		-- a land out of gradients would take them away from the next one
		if other ~= i and land and land:FindFirstChildWhichIsA("UIGradient", true) then
			land:Destroy()
			lands[other] = nil
		end
	end
	place.Text = IslandMap.VIEWS[i].name
	writeKey()
end
local names = {}
for i, view in IslandMap.VIEWS do
	names[i] = view.tab
end
showTab = Screens.tabs(map, names, showIsland)

-- you: the same small blade as on the minimap
local function buildMe(): Frame
	local holder = make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(20, 20),
		ZIndex = 8,
	}, boardFrame)
	for _, layer in { { 5, Theme.light }, { 0, Theme.accent } } :: { any } do
		Theme.diamond(holder, UDim2.fromOffset(10, 6), 13 + layer[1], layer[2])
		make("Frame", {
			AnchorPoint = Vector2.new(0.5, 0),
			BackgroundColor3 = layer[2],
			BorderSizePixel = 0,
			Position = UDim2.fromOffset(10, 6),
			Size = UDim2.fromOffset(4 + layer[1] / 2, 12 + layer[1] / 2),
		}, holder)
	end
	return holder
end

local function discover(id: string)
	found[id] = true
	if id == "town" then
		return
	end
	if map.window.Visible then
		writeKey()
	end
	TopLine.say(Map.areas[id].name, Theme.gold, 2.5)
end

local look = 0
RunService.PreRender:Connect(function(dt: number)
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local p = root.Position
	look += dt
	if look > 0.25 then
		look = 0
		for id, area in Map.areas do
			if not found[id] and (p.X - area.x) ^ 2 + (p.Z - area.z) ^ 2 < area.r ^ 2 then
				discover(id)
			end
		end
	end
	if not map.window.Visible then
		return
	end
	local view = IslandMap.VIEWS[shownView]
	local blade = me or buildMe()
	me = blade
	local at, inside = IslandMap.at(view, p.X, p.Z)
	blade.Position, blade.Visible = at, inside
	blade.Rotation = math.deg(math.atan2(root.CFrame.LookVector.X, -root.CFrame.LookVector.Z))
	local flag: Frame = goal or Theme.diamond(boardFrame, UDim2.new(), 20, Theme.gold, 7)
	if not goal then
		Theme.border(flag, Theme.ink, 2)
		goal = flag
	end
	local target = player:GetAttribute("Goal") :: Vector3?
	flag.Visible = false
	if target then
		flag.Position, flag.Visible = IslandMap.at(view, target.X, target.Z)
	end
end)

local mapAction = bind("Map", { Enum.KeyCode.M })
MenuBar.add("Map", "map", mapAction, "M")
map.window:GetPropertyChangedSignal("Visible"):Connect(function()
	if map.window.Visible then
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local at = if root then root.Position else Vector3.zero
		showIsland(IslandMap.viewAt(at.X, at.Z))
	end
end)
mapAction.Pressed:Connect(function()
	Screens.toggle(map.window)
end)
Screens.stop("Map", map.window)
