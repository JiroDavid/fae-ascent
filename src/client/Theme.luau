--!strict
-- the look of every screen, described in docs/UI_STYLE.md: limestone sheets drawn in bark ink, night charts for magic,
-- and one shape for anything that acts, a strip that ends in a sword point
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

-- a television hides or bends its edge, Roblox asks for 5% on every side
local TELEVISION = GuiService:IsTenFootInterface()

local HudLayout = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Rules.HudLayout)

local rgb = Color3.fromRGB
local Theme = {
	-- paper and ink
	panel = rgb(234, 226, 209),
	light = rgb(246, 240, 227),
	well = rgb(219, 208, 186),
	line = rgb(176, 160, 134),
	ink = rgb(52, 37, 28),
	soft = rgb(104, 86, 70),
	-- the back of the sheet: magic, and everything drawn over the world
	night = rgb(27, 38, 54),
	deep = rgb(17, 24, 35),
	chart = rgb(94, 118, 146),
	steel = rgb(208, 214, 218),
	white = rgb(255, 251, 242),
	-- wax red is for what you press, gold only for what is earned
	accent = rgb(172, 72, 44),
	gold = rgb(216, 166, 73),
	good = rgb(47, 107, 69),
	-- the seal of the Tally's slips
	wax = rgb(38, 116, 112),
	health = rgb(134, 182, 74),
	mana = rgb(108, 178, 226),
	stamina = rgb(222, 172, 78),
	danger = rgb(196, 48, 44),

	DISPLAY = Font.new("rbxasset://fonts/families/Oswald.json", Enum.FontWeight.Bold),
	LABEL = Font.new("rbxasset://fonts/families/Oswald.json", Enum.FontWeight.Regular),
	BODY = Font.new("rbxasset://fonts/families/Merriweather.json", Enum.FontWeight.Regular),
	QUOTE = Font.new("rbxasset://fonts/families/Merriweather.json", Enum.FontWeight.Regular, Enum.FontStyle.Italic),
	TOP_BAR = 58,
}

-- older scripts still ask for Gotham by name, they get the two faces of the game
local FACES: { [Enum.Font]: Font } = {
	[Enum.Font.GothamBold] = Theme.DISPLAY,
	[Enum.Font.GothamBlack] = Theme.DISPLAY,
	[Enum.Font.GothamMedium] = Theme.BODY,
	[Enum.Font.Gotham] = Theme.BODY,
}

function Theme.make(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class :: any) :: any
	for key, value in props do
		if key == "Font" and FACES[value] then
			o.FontFace = FACES[value]
		else
			o[key] = value
		end
	end
	o.Parent = parent
	return o
end
local make = Theme.make

-- on a television: how far everything stays away from the sides and from below, and how far it all moves down. The bar at
-- the top moves with it, so the window is only smaller and nothing has to know why
local function edges(): (number, number, number)
	if not TELEVISION then
		return 0, 0, 0
	end
	local full = workspace.CurrentCamera.ViewportSize
	return math.ceil(full.X * 0.05), math.ceil(full.Y * 0.05), math.ceil(full.Y * 0.05) - 4
end

function Theme.inset(gui: ScreenGui)
	local pad = make("UIPadding", {}, gui)
	local inBar = gui.ScreenInsets == Enum.ScreenInsets.TopbarSafeInsets
	local function fit()
		local side, below, down = edges()
		-- Roblox's own buttons may already keep the bar away from the left side
		pad.PaddingLeft = UDim.new(0, if inBar then math.max(0, side - gui.AbsolutePosition.X) else side)
		pad.PaddingRight = UDim.new(0, side)
		pad.PaddingTop = UDim.new(0, down)
		pad.PaddingBottom = UDim.new(0, if inBar then -down else below)
	end
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
	gui:GetPropertyChangedSignal("AbsolutePosition"):Connect(fit)
	fit()
end

-- a gui of the game: siblings stack by their own ZIndex and nothing starts over on respawn
function Theme.screen(name: string, order: number, props: { [string]: any }?): ScreenGui
	local gui = make("ScreenGui", {
		Name = name,
		DisplayOrder = order,
		ResetOnSpawn = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	})
	for key, value in props or {} do
		gui[key] = value
	end
	gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	if TELEVISION and gui.ScreenInsets ~= Enum.ScreenInsets.None then
		Theme.inset(gui)
	end
	return gui
end

function Theme.text(parent: Instance, props: { [string]: any }): TextLabel
	local all: { [string]: any } = {
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		TextSize = 15,
		TextColor3 = Theme.ink,
		TextXAlignment = Enum.TextXAlignment.Left,
		Text = "",
	}
	for key, value in props do
		all[key] = value
	end
	if not all.Font and not all.FontFace then
		all.FontFace = Theme.DISPLAY
	end
	return make("TextLabel", all, parent)
end

-- text over the world gets a dark edge, or it is lost against the sky
function Theme.outline(label: Instance, thickness: number?)
	make("UIStroke", { Color = Theme.deep, Thickness = thickness or 1.5, Transparency = 0.15 }, label)
end

function Theme.border(parent: Instance, colour: Color3, thickness: number): UIStroke
	return make("UIStroke", {
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
		Color = colour,
		Thickness = thickness,
	}, parent)
end

local CENTRE = Vector2.new(0.5, 0.5)

-- a square on its corner, `across` from tip to tip
function Theme.diamond(parent: Instance, at: UDim2, across: number, colour: Color3, layer: number?): Frame
	local side = across * 0.7071
	return make("Frame", {
		AnchorPoint = CENTRE,
		BackgroundColor3 = colour,
		BorderSizePixel = 0,
		Position = at,
		Rotation = 45,
		Size = UDim2.fromOffset(side, side),
		ZIndex = layer or 1,
	}, parent)
end

-- the sword shape: puts a point on the right end of a frame, or on both. It keeps the colour of the frame
function Theme.point(frame: GuiObject, both: boolean?)
	for side = if both then 0 else 1, 1 do
		local tip = make("Frame", {
			Name = "Tip",
			AnchorPoint = CENTRE,
			BackgroundColor3 = frame.BackgroundColor3,
			BackgroundTransparency = frame.BackgroundTransparency,
			BorderSizePixel = 0,
			Position = UDim2.fromScale(side, 0.5),
			Rotation = 45,
			Size = UDim2.fromScale(0.7071, 0.7071),
			SizeConstraint = Enum.SizeConstraint.RelativeYY,
			ZIndex = 0,
		}, frame)
		frame:GetPropertyChangedSignal("BackgroundColor3"):Connect(function()
			tip.BackgroundColor3 = frame.BackgroundColor3
		end)
		frame:GetPropertyChangedSignal("BackgroundTransparency"):Connect(function()
			tip.BackgroundTransparency = frame.BackgroundTransparency
		end)
	end
end

function Theme.strip(parent: Instance, props: { [string]: any }, both: boolean?): Frame
	props.BorderSizePixel = 0
	local frame = make("Frame", props, parent)
	Theme.point(frame, both)
	return frame
end

-- the line under a title: a pommel, then a thin blade
function Theme.rule(parent: Instance, position: UDim2, size: UDim2, colour: Color3): Frame
	local blade = Theme.strip(parent, { BackgroundColor3 = colour, Position = position, Size = size })
	Theme.diamond(blade, UDim2.fromScale(0, 0.5), 9, colour, 2)
	return blade
end

-- how round things are, in px: a window, what lies in it (cards, rows, buttons), a picture inside a card, a small tag
Theme.WINDOW, Theme.CARD, Theme.PICTURE, Theme.TAG = 18, 12, 8, 8

function Theme.round(o: GuiObject, radius: number)
	make("UICorner", { CornerRadius = UDim.new(0, radius) }, o)
end

-- the double line round a window. The inner one runs beside the outer one through the corners as well
function Theme.frameLines(frame: GuiObject, edge: Color3, line: Color3, inset: number)
	Theme.round(frame, Theme.WINDOW)
	Theme.border(frame, edge, 1.5)
	local inner = make("Frame", {
		Name = "Lines",
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		Position = UDim2.fromOffset(inset, inset),
		Size = UDim2.new(1, -inset * 2, 1, -inset * 2),
		ZIndex = 0,
	}, frame)
	Theme.round(inner, Theme.WINDOW - inset)
	Theme.border(inner, line, 1)
end

function Theme.panelFrame(parent: Instance, props: { [string]: any }): Frame
	props.BackgroundColor3 = props.BackgroundColor3 or Theme.panel
	props.BackgroundTransparency = props.BackgroundTransparency or 0
	props.BorderSizePixel = 0
	local frame = make("Frame", props, parent)
	Theme.frameLines(frame, Theme.ink, Theme.line, 4)
	return frame
end

local PRESS = TweenInfo.new(0.07)
local BACK = TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
-- no movement that is only there to look nice: Roblox's own setting or the one in the menu
function Theme.calm(): boolean
	return GuiService.ReducedMotionEnabled or game:GetService("Players").LocalPlayer:GetAttribute("Effects") == false
end

function Theme.tween(o: Instance, info: TweenInfo, goal: { [string]: any })
	if GuiService.ReducedMotionEnabled then
		for key, value in goal do
			(o :: any)[key] = value
		end
	else
		TweenService:Create(o, info, goal):Play()
	end
end

-- anything that is pressed gives a little and comes back
function Theme.press(button: GuiButton, body: GuiObject?)
	local scale = make("UIScale", {}, body or button)
	button.Activated:Connect(function()
		Theme.tween(scale, PRESS, { Scale = 0.93 })
		task.delay(0.07, Theme.tween, scale, BACK, { Scale = 1 })
	end)
end

-- "go" is filled and is the one thing to do, "plain" is a drawn box, both are 44 high for a thumb
export type Kind = "go" | "plain"
function Theme.button(parent: Instance, kind: Kind, props: { [string]: any }): TextButton
	local all: { [string]: any } = {
		AutoButtonColor = false,
		BackgroundColor3 = if kind == "go" then Theme.accent else Theme.light,
		BorderSizePixel = 0,
		FontFace = Theme.DISPLAY,
		TextColor3 = if kind == "go" then Theme.white else Theme.ink,
		TextSize = 17,
	}
	for key, value in props do
		all[key] = value
	end
	local b = make("TextButton", all, parent) :: TextButton
	Theme.round(b, Theme.CARD)
	if kind == "plain" then
		Theme.border(b, Theme.line, 1)
	end
	-- a mouse lifts it, a finger does not
	local veil = make("Frame", {
		Name = "Hover",
		BackgroundColor3 = if kind == "go" then Theme.white else Theme.ink,
		BackgroundTransparency = 1,
		BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1),
	}, b)
	Theme.round(veil, Theme.CARD)
	b.MouseEnter:Connect(function()
		if UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse and b.Active then
			veil.BackgroundTransparency = 0.88
		end
	end)
	b.MouseLeave:Connect(function()
		veil.BackgroundTransparency = 1
	end)
	Theme.press(b)
	return b
end

-- a button that cannot be used now is flat paper, and says why in its own text
function Theme.enable(button: TextButton, on: boolean, text: string?)
	button.Active = on
	button.BackgroundColor3 = if on then Theme.accent else Theme.well
	button.TextColor3 = if on then Theme.white else Theme.soft
	if text then
		button.Text = text
	end
end

-- an attribute as a number, whatever is really in there
function Theme.number(holder: Instance, name: string, other: number): number
	local value = holder:GetAttribute(name)
	return if type(value) == "number" then value else other
end

-- the size of the window once the engine knows it, the first frames report a placeholder. On a television without its edge
function Theme.view(): Vector2
	local camera = workspace.CurrentCamera
	while camera.ViewportSize.X < 100 do
		task.wait()
	end
	local side, below, down = edges()
	return camera.ViewportSize - Vector2.new(side * 2, below + down)
end

-- a gamepad stands on the things in a list, not on the list. Only one with nothing but words to scroll is a stop itself
function Theme.scroll(list: ScrollingFrame)
	list.Selectable = false
	local waiting = false
	local function fit()
		waiting = false
		local stop = list.AbsoluteCanvasSize.Y > list.AbsoluteSize.Y + 1
		if stop then
			for _, o in list:GetDescendants() do
				if o:IsA("GuiButton") and o.Selectable then
					stop = false
					break
				end
			end
		end
		list.Selectable = stop
		if not stop and GuiService.SelectedObject == list then
			GuiService.SelectedObject = nil
		end
	end
	local function soon()
		if not waiting then
			waiting = true
			task.defer(fit)
		end
	end
	list:GetPropertyChangedSignal("AbsoluteCanvasSize"):Connect(soon)
	list:GetPropertyChangedSignal("AbsoluteSize"):Connect(soon)
	list.DescendantAdded:Connect(soon)
	list.DescendantRemoving:Connect(soon)
	soon()
end

function Theme.touch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

-- a phone: less than 440 px between the top bar and the bottom
function Theme.compact(): boolean
	return Theme.view().Y - Theme.TOP_BAR < 440
end

-- windows take the arrangement of a phone in a narrow window as well, the wide one would shrink its words under 12 px,
-- and on a small tablet its buttons under 44
function Theme.small(): boolean
	return Theme.compact() or Theme.view().X < 760 or (Theme.touch() and Theme.view().Y < 720)
end

-- the hud of a phone: a low window with a mouse keeps the desktop one, Rules/HudLayout makes it fit
function Theme.phone(): boolean
	return Theme.touch() and Theme.compact()
end

-- how much larger than on a phone things over the world are drawn. Roblox grows its own touch controls the same way
function Theme.hudScale(): number
	local view = Theme.view()
	if not Theme.touch() then
		return HudLayout.scale(view.X, view.Y)
	elseif Theme.compact() then
		return 1
	end
	return if view.Y < 700 then 1.15 else 1.5
end

-- calls back now and whenever the window or the kind of input changes
function Theme.onDevice(callback: () -> ())
	Theme.view()
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(callback)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(callback)
	callback()
end

-- shrinks a screen's contents on small displays
function Theme.fit(gui: ScreenGui)
	local scale = make("UIScale", {}, gui)
	local camera = workspace.CurrentCamera
	local function apply()
		local view = Theme.view()
		scale.Scale = math.clamp(math.min(view.Y / 760, view.X / 1150), 0.72, 1.25)
	end
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(apply)
	apply()
end

return Theme
