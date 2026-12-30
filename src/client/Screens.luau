--!strict
-- one big window at a time, so menus never stack and UIOpen always matches what is on screen. Nothing else sets it: the
-- movement keeps its jumps, rolls and dashes back while it is true. Walking goes on behind a window, except behind one that
-- hides the world (Screens.still): there he stands, and a blow closes it. On touch the stick is gone while any window is open
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Leave = require(ReplicatedStorage:WaitForChild("Shared").Rules.Leave)
local CoreScreen = require(script.Parent:WaitForChild("CoreScreen"))
local Glyph = require(script.Parent:WaitForChild("UiGlyph"))
local ScreenClear = require(script.Parent:WaitForChild("ScreenClear"))
local Theme = require(script.Parent:WaitForChild("Theme"))
local TopLine = require(script.Parent:WaitForChild("TopLine"))

local player = Players.LocalPlayer
local make = Theme.make
local current: GuiObject? = nil
local locked = false

local Screens = {}

-- the world steps back behind an open window; a tap beside the window closes it
local shade = Theme.screen("SheetShade", 4, { ScreenInsets = Enum.ScreenInsets.None, Enabled = false })
local veil = make("TextButton", {
	AutoButtonColor = false,
	BackgroundColor3 = Theme.deep,
	BackgroundTransparency = 0.42,
	BorderSizePixel = 0,
	Selectable = false,
	Size = UDim2.fromScale(1, 1),
	Text = "",
}, shade)

-- the cross turns into the button that closes while a gamepad is in the hand. The engine draws it white, `ink` is for paper
function Screens.closeSign(close: GuiButton, ink: Color3)
	local cross = close:FindFirstChild("Glyph") :: GuiObject
	local sign = make("ImageLabel", {
		Name = "PadSign",
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundTransparency = 1,
		ImageColor3 = ink,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(28, 28),
	}, close)
	Theme.onDevice(function()
		local pad = UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
		sign.Visible, cross.Visible = pad, not pad
		sign.Image = if pad then UserInputService:GetImageForKeyCode(Enum.KeyCode.ButtonB) else ""
	end)
end

-- a centred panel that shrinks to fit small screens; full ones also use the space beside the top bar
function Screens.window(gui: ScreenGui, size: Vector2, full: boolean?): Frame
	local frame = Theme.panelFrame(gui, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(size.X, size.Y),
		Active = true,
		Visible = false,
	})
	local scale = make("UIScale", {}, frame)
	local camera = workspace.CurrentCamera
	local function fit()
		local view = Theme.view()
		local height = if full then view.Y else view.Y - Theme.TOP_BAR
		scale.Scale =
			math.clamp(math.min(view.X / (size.X + 24), height / (size.Y + 12)), 0.4, if full then 1.6 else 1.25)
	end
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
	fit()
	return frame
end

export type Sheet = {
	window: Frame,
	-- the title line, free to the right of the title
	head: Frame,
	body: Frame,
	-- phones get their own arrangement at full size instead of a shrunken window
	compact: boolean,
	-- pixels on the screen for each pixel of the layout
	scale: UIScale,
	-- the layout size of the body
	size: Vector2,
	ink: Color3,
	titleWidth: number,
	-- makes the sheet as tall as its contents, the title stays where it is. Phones keep the whole height
	resize: (bodyHeight: number) -> (),
}

local HEAD, HEAD_COMPACT = 54, 40

-- a drawn sheet with a title, its blade underneath and a close mark. `night` turns it over to the chart side
function Screens.sheet(gui: ScreenGui, title: string, size: Vector2, night: boolean?): Sheet
	local view = Theme.view()
	local compact = Theme.small()
	if compact then
		size = Vector2.new(math.min(view.X - 16, 720), math.min(view.Y - Theme.TOP_BAR - 8, 480))
	end
	local ink = if night then Theme.panel else Theme.ink
	local holder = make("Frame", {
		Name = "Sheet",
		AnchorPoint = Vector2.new(0.5, 0),
		BackgroundTransparency = 1,
		Size = UDim2.fromOffset(size.X, size.Y),
	}, gui)
	local scale = make("UIScale", {}, holder)
	local window = make("Frame", {
		Name = "Window",
		Active = true,
		AnchorPoint = Vector2.new(0.5, 0.5),
		BackgroundColor3 = if night then Theme.night else Theme.panel,
		BorderSizePixel = 0,
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		Visible = false,
	}, holder) :: Frame
	Theme.frameLines(window, if night then Theme.deep else Theme.ink, if night then Theme.chart else Theme.line, 5)
	make("UIScale", {}, window)

	local high = if compact then HEAD_COMPACT else HEAD
	local head = make("Frame", {
		Name = "Head",
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(20, 8),
		Size = UDim2.new(1, -40, 0, high),
	}, window) :: Frame
	local titleSize = if compact then 21 else 27
	Theme.text(head, {
		Name = "Title",
		AutomaticSize = Enum.AutomaticSize.X,
		Text = string.upper(title),
		TextColor3 = ink,
		TextSize = titleSize,
		Size = UDim2.new(0, 10, 1, -8),
	})
	Theme.rule(head, UDim2.new(0, 4, 1, -4), UDim2.new(1, -8, 0, 2), if night then Theme.chart else Theme.ink)
	local close = make("TextButton", {
		Name = "Close",
		AnchorPoint = Vector2.new(1, 0),
		BackgroundTransparency = 1,
		Position = UDim2.new(1, 12, 0, -6),
		Size = UDim2.fromOffset(44, 44),
		Text = "",
	}, head) :: TextButton
	Glyph.draw(close, "close", 18, ink, window.BackgroundColor3)
	Theme.press(close, close:FindFirstChild("Glyph") :: any)
	Screens.closeSign(close, if night then Theme.white else Theme.ink)
	window:SetAttribute("Night", night == true)
	close.Activated:Connect(function()
		Screens.hide(window)
	end)
	local body = make("Frame", {
		Name = "Body",
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(20, 8 + high + 8),
		Size = UDim2.new(1, -40, 1, -high - 32),
	}, window) :: Frame

	local function fit()
		local now = Theme.view()
		local wide, tall = now.X, now.Y - Theme.TOP_BAR
		-- a narrow window gives nearly all of its width, or the words get too small
		local across = math.max(wide * 0.86, math.min(wide - 24, 760))
		scale.Scale = if compact
			then math.min(if Theme.touch() then 1 else 1.5, (wide - 8) / size.X, (tall - 4) / size.Y)
			else math.clamp(math.min(across / size.X, tall * 0.88 / size.Y), 0.5, 1.7)
		holder.Position = UDim2.new(0.5, 0, 0.5, -size.Y * scale.Scale / 2)
	end
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
	fit()
	return {
		window = window,
		head = head,
		body = body,
		compact = compact,
		scale = scale,
		size = Vector2.new(size.X - 40, size.Y - high - 32),
		ink = ink,
		-- the title is as wide as its letters, this leaves room for the widest
		titleWidth = math.ceil(#title * titleSize * 0.46) + 26,
		resize = function(bodyHeight: number)
			if not compact then
				holder.Size = UDim2.fromOffset(size.X, math.min(size.Y, bodyHeight + high + 32))
			end
		end,
	} :: Sheet
end

-- names in the title line; the chosen one has a blade under it. Returns a function that shows a choice
-- the pages of a window, for the triggers of a gamepad
local pages: { [GuiObject]: { tabs: { TextButton }, at: number, pick: (number) -> () } } = {}
function Screens.tabs(sheet: Sheet, names: { string }, pick: (number) -> ()): (number) -> ()
	local x = sheet.titleWidth
	local buttons: { TextButton } = {}
	local marks: { Frame } = {}
	local size = if sheet.compact then 15 else 18
	for i, name in names do
		local wide = math.ceil(#name * size * 0.46) + 26
		local b = make("TextButton", {
			Name = name,
			BackgroundTransparency = 1,
			FontFace = Theme.DISPLAY,
			Position = UDim2.fromOffset(x, -4),
			Size = UDim2.new(0, wide, 1, 4),
			Text = name,
			TextColor3 = Theme.soft,
			TextSize = size,
		}, sheet.head) :: TextButton
		marks[i] = Theme.strip(b, {
			AnchorPoint = Vector2.new(0, 0.5),
			BackgroundColor3 = Theme.accent,
			Position = UDim2.new(0, 10, 1, -3),
			Size = UDim2.new(1, -24, 0, 6),
			ZIndex = 3,
		}, true)
		buttons[i] = b
		b.Activated:Connect(function()
			pick(i)
		end)
		x += wide
	end
	local mine = { tabs = buttons, at = 1, pick = pick }
	pages[sheet.window] = mine
	return function(chosen: number)
		mine.at = chosen
		for i, b in buttons do
			b.TextColor3 = if i == chosen then sheet.ink else Theme.soft
			marks[i].Visible = i == chosen
		end
	end
end

-- a window can belong to somebody: a part of him, or a place. It closes when the player leaves, see Rules/Leave
export type Whose = BasePart | Vector3
local whose: Whose? = nil
-- windows that hide the world: nobody walks where he cannot see
local stills: { [GuiObject]: boolean } = {}
function Screens.still(window: GuiObject)
	stills[window] = true
end
local watch: RBXScriptConnection? = nil
local LOOK = 0.1

local function stateNow(air: number): Leave.State
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local at: Vector3? = nil
	if typeof(whose) == "Instance" then
		at = if whose:IsDescendantOf(workspace) then whose.Position else nil
	else
		at = whose :: Vector3?
	end
	return {
		far = if at and root and root:IsA("BasePart") then (root.Position - at).Magnitude else nil,
		health = if hum then hum.Health else 0,
		most = if hum then hum.MaxHealth else 0,
		air = if hum and hum.FloorMaterial == Enum.Material.Air and not hum.Sit then air else 0,
	}
end

local function belong(to: Whose?)
	if watch then
		watch:Disconnect()
		watch = nil
	end
	whose = to
	-- a locked one is the first choice of a race, that stays
	local blind = current ~= nil and not locked and stills[current] == true
	if not to and not blind then
		return
	end
	local before = stateNow(0)
	local limit = Leave.limit(before.far)
	local wait = 0
	watch = RunService.Heartbeat:Connect(function(dt: number)
		wait += dt
		if wait < LOOK then
			return
		end
		local now = stateNow(before.air + wait)
		wait = 0
		if to and Leave.why(before, now, limit) and current then
			Screens.hide(current)
		elseif not to and Leave.hit(before, now) and current then
			Screens.hide(current)
			TopLine.say("You were hit, the window closed", Theme.danger, 3)
		end
		before = now
	end)
end

-- Roblox's own control scripts have changed the way they are switched off more than once, and each time he walked on behind
-- the window. So he is told to stand right after they have told him where to go, on every frame
local STAND = "StandBehindWindow"
local held = false
local function hold(on: boolean)
	if held == on then
		return
	end
	held = on
	if not on then
		RunService:UnbindFromRenderStep(STAND)
		return
	end
	RunService:BindToRenderStep(STAND, Enum.RenderPriority.Input.Value + 1, function()
		local char = player.Character
		if char and char:FindFirstChildOfClass("Humanoid") then
			player:Move(Vector3.zero, false)
		end
	end)
end

local OPEN = TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local function settle()
	ScreenClear.set(shade, current ~= nil)
	if current then
		CoreScreen.hold("window")
	else
		CoreScreen.release("window")
	end
	hold(current ~= nil and stills[current] == true)
	-- the stick and the jump button would only steal touches meant for the window
	if Theme.touch() then
		GuiService.TouchControlsEnabled = current == nil
	end
end

-- where a gamepad stands. A list that is written anew takes the button under it away, then the nearest one is next, or
-- nobody with a gamepad would get any further
local lastFocus: Vector2? = nil
local function shownIn(o: GuiObject, window: GuiObject): boolean
	local up: Instance? = o
	while up and up ~= window do
		if up:IsA("GuiObject") and not up.Visible then
			return false
		end
		up = up.Parent
	end
	return up == window and window.Visible
end
local markFor: (GuiObject) -> ()
local function focus()
	local window = current
	if not window or UserInputService.PreferredInput ~= Enum.PreferredInput.Gamepad then
		return
	end
	markFor(window)
	local now = GuiService.SelectedObject
	if now and now.Selectable and now:IsDescendantOf(window) and shownIn(now, window) then
		return
	end
	local best: GuiObject? = nil
	local rate, from = math.huge, lastFocus
	for _, o in window:GetDescendants() do
		if o:IsA("GuiButton") and o.Selectable and shownIn(o, window) then
			local middle = o.AbsolutePosition + o.AbsoluteSize / 2
			-- without a last place the first thing to do, and the way out only when there is nothing else
			local far = if from
				then (middle - from).Magnitude
				else middle.Y + middle.X * 0.01 + (if o.Name == "Close" then 1e6 else 0)
			if far < rate then
				best, rate = o, far
			end
		end
	end
	GuiService.SelectedObject = best
end
local gone: RBXScriptConnection? = nil
GuiService:GetPropertyChangedSignal("SelectedObject"):Connect(function()
	local now = GuiService.SelectedObject
	if gone then
		gone:Disconnect()
		gone = nil
	end
	if now then
		-- the engine keeps a destroyed button selected and says nothing about it
		gone = now.Destroying:Connect(function()
			task.defer(focus)
		end)
	end
	if now and current and now:IsDescendantOf(current) then
		lastFocus = now.AbsolutePosition + now.AbsoluteSize / 2
	elseif current then
		task.defer(focus)
	end
end)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		focus()
	elseif current then
		GuiService.SelectedObject = nil
	end
end)
-- the frame around it instead of Roblox's blue one: ink on paper, gold in the dark. There it keeps a gap, a gold button would
-- swallow it
do
	local playerGui = player:WaitForChild("PlayerGui") :: PlayerGui
	local function frame(name: string, colour: Color3, gap: number): Frame
		local mark = make("Frame", {
			Name = name,
			BackgroundTransparency = 1,
			Position = UDim2.fromOffset(-gap, -gap),
			Size = UDim2.new(1, gap * 2, 1, gap * 2),
		})
		make("UIStroke", { Color = colour, Thickness = 3 }, mark)
		return mark
	end
	-- lists cut off what stands out more than 2 px on their left
	local paper, dark = frame("PadFocus", Theme.night, -1), frame("PadFocusNight", Theme.gold, 3)
	function markFor(window: GuiObject)
		playerGui.SelectionImageObject = if window:GetAttribute("Night") then dark else paper
	end
	playerGui.SelectionImageObject = dark
end

-- a locked window stays up until Screens.hide, whatever else is pressed. `to` is who or what it belongs to
local guide: () -> ()
function Screens.show(window: GuiObject, lock: boolean?, to: Whose?)
	if locked and current ~= window then
		return
	elseif not current and not lock and ScreenClear.busy() then
		-- a scene has the screen, the window would be open and nobody could see it
		return
	end
	if current and current ~= window then
		current.Visible = false
	end
	local fresh = current ~= window
	current, locked = window, lock == true
	belong(to)
	window.Visible = true
	player:SetAttribute("UIOpen", true)
	settle()
	local pop = if fresh and window.Name == "Window" then window:FindFirstChildOfClass("UIScale") else nil
	if pop then
		pop.Scale = 0.94
		Theme.tween(pop, OPEN, { Scale = 1 })
	end
	lastFocus = nil
	focus()
	guide()
end

function Screens.hide(window: GuiObject)
	if current ~= window then
		return
	end
	current, locked = nil, false
	belong(nil)
	window.Visible = false
	GuiService.SelectedObject = nil
	player:SetAttribute("UIOpen", false)
	settle()
	guide()
end

function Screens.toggle(window: GuiObject)
	-- in a window the D-pad moves the selection, so there it neither closes nor swaps it: B and the shoulders do
	if current and UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		return
	end
	if current ~= window then
		Screens.show(window)
	elseif not locked then
		Screens.hide(window)
	end
end

-- the windows the shoulder buttons step through, in the order of the runes at the top
local STOPS = { "Bag", "Attributes", "Skills", "Quests", "Tally", "Map", "Menu" }
local stops: { [string]: GuiObject } = {}
function Screens.stop(name: string, window: GuiObject)
	stops[name] = window
end

local function step(by: number)
	local row: { GuiObject } = {}
	for _, name in STOPS do
		if stops[name] then
			table.insert(row, stops[name])
		end
	end
	-- a conversation or the ferry is not in the row and stays
	local at = current and table.find(row, current)
	if at and not locked then
		Screens.show(row[(at - 1 + by) % #row + 1])
	end
end

local function turn(by: number)
	local book = current and pages[current]
	if not book or #book.tabs < 2 then
		return
	end
	local onTab = table.find(book.tabs, GuiService.SelectedObject :: any)
	book.pick((book.at - 1 + by) % #book.tabs + 1)
	if onTab then
		GuiService.SelectedObject = book.tabs[book.at]
	else
		-- what he stood on may be on the page before
		task.defer(focus)
	end
end

-- with a gamepad the way to the other windows is written in the corner. The tree needs the whole screen, there B stands on
-- the cross
local help = Theme.screen("PadHelp", 5, { Enabled = false })
local others: Frame, leaves: Frame
do
	local function hint(row: number, codes: { Enum.KeyCode }, words: string): Frame
		local line = make("Frame", {
			AnchorPoint = Vector2.new(1, 1),
			BackgroundTransparency = 1,
			Position = UDim2.new(1, -12, 1, -10 - row * 32),
			Size = UDim2.fromOffset(170, 26),
		}, help)
		for i, code in codes do
			make("ImageLabel", {
				BackgroundTransparency = 1,
				Image = UserInputService:GetImageForKeyCode(code),
				Position = UDim2.fromOffset((i - 1) * 30, 0),
				Size = UDim2.fromOffset(26, 26),
			}, line)
		end
		Theme.outline(Theme.text(line, {
			Position = UDim2.fromOffset(66, 0),
			Size = UDim2.new(1, -66, 1, 0),
			Text = words,
			TextColor3 = Theme.white,
			TextSize = 16,
		}))
		return line
	end
	others = hint(0, { Enum.KeyCode.ButtonL1, Enum.KeyCode.ButtonR1 }, "Other windows")
	leaves = hint(1, { Enum.KeyCode.ButtonL2, Enum.KeyCode.ButtonR2 }, "Pages")
end
function guide()
	local found = false
	for name, window in stops do
		found = found or (window == current and name ~= "Skills")
	end
	local book = current and pages[current]
	others.Visible = found
	leaves.Visible = book ~= nil and #book.tabs > 1
	leaves.Position = UDim2.new(1, -12, 1, if found then -42 else -10)
	ScreenClear.set(
		help,
		(found or leaves.Visible) and not locked and UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
	)
end
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(guide)

veil.Activated:Connect(function()
	if current and not locked then
		Screens.hide(current)
	end
end)
-- B on a gamepad steps out of a window, L1 and R1 go to the one before and after
UserInputService.InputBegan:Connect(function(input: InputObject)
	if input.KeyCode == Enum.KeyCode.ButtonB and current and not locked then
		Screens.hide(current)
	elseif input.KeyCode == Enum.KeyCode.ButtonL1 then
		step(-1)
	elseif input.KeyCode == Enum.KeyCode.ButtonR1 then
		step(1)
	elseif input.KeyCode == Enum.KeyCode.ButtonL2 and not locked then
		turn(-1)
	elseif input.KeyCode == Enum.KeyCode.ButtonR2 and not locked then
		turn(1)
	end
end)

return Screens
