--!strict
-- I: menu (character and settings), M: map with fog of war
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Outfits = require(ReplicatedStorage:WaitForChild("Shared").Data.Outfits) :: any
local change = ReplicatedStorage:WaitForChild("ChangeLook") :: RemoteEvent
local player = Players.LocalPlayer
local Theme = require(script.Parent:WaitForChild("Theme"))
local Screens = require(script.Parent:WaitForChild("Screens"))
local MapImage = require(script.Parent:WaitForChild("MapImage"))
local Map = require(ReplicatedStorage.Shared.Data.MapLayout)
local GraphicsRules = require(ReplicatedStorage.Shared.Rules.Graphics)
local GraphicsMode = require(script.Parent:WaitForChild("GraphicsMode"))

local INK = Theme.panel
local ACCENT = Theme.accent
local PALE = Theme.soft

local gui = Instance.new("ScreenGui")
gui.Name = "Menus"
gui.ResetOnSpawn = false
gui.DisplayOrder = 5
gui.Parent = player:WaitForChild("PlayerGui")

local function make(class: string, props: { [string]: any }, parent: Instance): any
	local o = Instance.new(class :: any) :: any
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end
local function corner(o: Instance)
	make("UICorner", {}, o)
end
local function text(parent: Instance, value: string, size: UDim2, position: UDim2, textSize: number): TextLabel
	return make("TextLabel", {
		BackgroundTransparency = 1,
		Text = value,
		Size = size,
		Position = position,
		Font = Enum.Font.GothamBold,
		TextSize = textSize,
		TextColor3 = Theme.ink,
		TextStrokeTransparency = 1,
	}, parent)
end
local function button(parent: Instance, value: string, size: UDim2, position: UDim2, click: () -> ()): TextButton
	local b = make("TextButton", {
		Text = value,
		Size = size,
		Position = position,
		Font = Enum.Font.GothamBold,
		TextSize = 16,
		TextColor3 = Color3.new(1, 1, 1),
		BackgroundColor3 = ACCENT,
	}, parent)
	corner(b)
	b.Activated:Connect(click)
	return b
end
local function window(title: string, size: Vector2): Frame
	local f = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.45),
		Size = UDim2.fromOffset(size.X, size.Y),
		BackgroundColor3 = INK,
		BackgroundTransparency = 0.08,
		Visible = false,
	}, gui)
	corner(f)
	make("UIStroke", { Color = ACCENT, Thickness = 2 }, f)
	text(f, title, UDim2.new(1, 0, 0, 36), UDim2.fromOffset(0, 6), 22)
	local scale = make("UIScale", {}, f)
	local camera = workspace.CurrentCamera
	local function fit()
		scale.Scale = math.min(1, camera.ViewportSize.X / (size.X + 40), camera.ViewportSize.Y / (size.Y + 120))
	end
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(fit)
	fit()
	return f
end

-- menu
local menu = window("MENU", Vector2.new(440, 340))
local character = make(
	"Frame",
	{ BackgroundTransparency = 1, Size = UDim2.new(1, 0, 1, -100), Position = UDim2.fromOffset(0, 94) },
	menu
)
local settings = make(
	"Frame",
	{ BackgroundTransparency = 1, Size = character.Size, Position = character.Position, Visible = false },
	menu
)
button(menu, "Character", UDim2.fromOffset(190, 34), UDim2.fromOffset(24, 48), function()
	character.Visible, settings.Visible = true, false
end)
button(menu, "Settings", UDim2.fromOffset(190, 34), UDim2.fromOffset(226, 48), function()
	character.Visible, settings.Visible = false, true
end)

local function chooser(kind: string, list: any, y: number)
	text(character, kind, UDim2.new(1, 0, 0, 20), UDim2.fromOffset(0, y), 13).TextColor3 = PALE
	local name = text(character, list[1].name, UDim2.new(1, -140, 0, 40), UDim2.fromOffset(70, y + 22), 18)
	local function step(by: number)
		local index = ((player:GetAttribute(kind) or 1) - 1 + by) % #list + 1
		change:FireServer(kind, index)
	end
	button(character, "<", UDim2.fromOffset(40, 40), UDim2.fromOffset(24, y + 22), function()
		step(-1)
	end)
	button(character, ">", UDim2.fromOffset(40, 40), UDim2.new(1, -64, 0, y + 22), function()
		step(1)
	end)
	player:GetAttributeChangedSignal(kind):Connect(function()
		name.Text = list[player:GetAttribute(kind)].name
	end)
end
chooser("Outfit", Outfits.outfits, 8)
chooser("Hair", Outfits.hairs, 96)

local function toggle(label: string, attribute: string, y: number, apply: ((boolean) -> ())?)
	player:SetAttribute(attribute, true)
	text(settings, label, UDim2.fromOffset(250, 34), UDim2.fromOffset(24, y), 16).TextXAlignment =
		Enum.TextXAlignment.Left
	local b: TextButton
	b = button(settings, "ON", UDim2.fromOffset(100, 32), UDim2.new(1, -124, 0, y), function()
		local value = not player:GetAttribute(attribute)
		player:SetAttribute(attribute, value)
		b.Text = if value then "ON" else "OFF"
		b.BackgroundColor3 = if value then ACCENT else Color3.fromRGB(60, 56, 70)
		if apply then
			apply(value)
		end
	end)
end
-- Graphics: High is the game as designed, Medium and Low trade detail for frame rate (GraphicsMode, Rules.Graphics)
do
	local y = 4
	text(settings, "Graphics", UDim2.fromOffset(120, 34), UDim2.fromOffset(24, y), 16).TextXAlignment =
		Enum.TextXAlignment.Left
	local levels: { [string]: TextButton } = {}
	local function paint()
		for name, b in levels do
			local on = name == GraphicsMode.level
			b.BackgroundColor3 = if on then ACCENT else Color3.fromRGB(60, 56, 70)
			b.TextColor3 = if on then Color3.new(1, 1, 1) else PALE
		end
	end
	for i, name in GraphicsRules.LEVELS do
		levels[name] = button(
			settings,
			name,
			UDim2.fromOffset(84, 32),
			UDim2.new(1, -24 - (4 - i) * 88 + 4, 0, y),
			function()
				GraphicsMode.set(name)
			end
		)
	end
	GraphicsMode.onChanged(paint)
	paint()
end
toggle("Speed lines and effects", "Effects", 44)
toggle("Camera shake", "Shake", 84)
toggle("Music", "Music", 124)
toggle("Sound effects", "Sfx", 164)

-- full map of the floor, hidden under fog until you have been there
local BOARD = 560
local map = window("VERDANT SANCTUARY", Vector2.new(BOARD + 40, BOARD + 90))
local board = make("CanvasGroup", {
	Position = UDim2.fromOffset(20, 50),
	Size = UDim2.fromOffset(BOARD, BOARD),
	BorderSizePixel = 0,
	BackgroundColor3 = Color3.fromRGB(46, 44, 56),
}, map)
corner(board)
local count = text(map, "", UDim2.new(1, 0, 0, 24), UDim2.new(0, 0, 1, -32), 14)

-- the outer mountains are cropped off
local SPAN = 900
MapImage.full(board, SPAN)
local function toMap(x: number, z: number): UDim2
	return UDim2.fromScale((x / SPAN + 1) / 2, (z / SPAN + 1) / 2)
end

local found: { [string]: boolean } = {}
local tiles: { [string]: { fog: Frame, label: TextLabel } } = {}
local total, areas = 0, 0
for id, area in Map.areas do
	areas += 1
	local size = area.r / SPAN
	local fog = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = toMap(area.x, area.z),
		Size = UDim2.fromScale(size * 1.15, size * 1.15),
		BackgroundColor3 = Color3.fromRGB(40, 42, 52),
		BackgroundTransparency = 0.18,
		BorderSizePixel = 0,
		ZIndex = 2,
	}, board)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, fog)
	local name = text(board, "?", UDim2.fromOffset(150, 34), toMap(area.x, area.z), 24)
	name.AnchorPoint, name.ZIndex, name.TextWrapped = Vector2.new(0.5, 0.5), 3, true
	name.TextColor3, name.TextStrokeTransparency = Color3.new(1, 1, 1), 0.2
	tiles[id] = { fog = fog, label = name }
end
local me = make("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Size = UDim2.fromOffset(26, 26),
	BackgroundTransparency = 1,
	Text = "▲",
	TextColor3 = ACCENT,
	TextStrokeTransparency = 0,
	TextSize = 22,
	Font = Enum.Font.GothamBold,
	ZIndex = 5,
}, board)

local banner = text(gui, "", UDim2.new(1, 0, 0, 70), UDim2.fromScale(0, 0.14), 34)
banner.TextColor3, banner.TextTransparency, banner.TextStrokeTransparency = Color3.new(1, 1, 1), 1, 1
local function discover(id: string)
	found[id] = true
	total += 1
	local area, entry = Map.areas[id], tiles[id]
	TweenService:Create(entry.fog, TweenInfo.new(1), { BackgroundTransparency = 1 }):Play()
	entry.label.Text = if area.levels then `{area.name}\nLv {area.levels}` else area.name
	entry.label.TextSize = 13
	count.Text = `Discovered {total} / {areas}`
	banner.Text = "DISCOVERED\n" .. area.name
	banner.TextTransparency, banner.TextStrokeTransparency = 0, 0.2
	TweenService:Create(
		banner,
		TweenInfo.new(1, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 2),
		{ TextTransparency = 1, TextStrokeTransparency = 1 }
	):Play()
end
count.Text = `Discovered 0 / {areas}`

RunService.PreRender:Connect(function()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local p, look = root.Position, root.CFrame.LookVector
	me.Position = toMap(p.X, p.Z)
	me.Rotation = math.deg(math.atan2(look.X, -look.Z))
	for id, area in Map.areas do
		if not found[id] and (p.X - area.x) ^ 2 + (p.Z - area.z) ^ 2 < area.r ^ 2 then
			discover(id)
		end
	end
end)

local context = Instance.new("InputContext")
context.Parent = script
local function bind(name: string, keys: { Enum.KeyCode }, window_: Frame)
	local action = Instance.new("InputAction")
	action.Name = name
	for _, key in keys do
		local b = Instance.new("InputBinding")
		b.KeyCode = key
		b.Parent = action
	end
	action.Parent = context
	local open = button(
		gui,
		name,
		UDim2.fromOffset(70, 32),
		UDim2.new(1, if name == "Menu" then -160 else -84, 0, 8),
		function() end
	)
	local tap = Instance.new("InputBinding")
	tap.UIButton = open
	tap.Parent = action
	action.Pressed:Connect(function()
		Screens.toggle(window_)
	end)
end
bind("Menu", { Enum.KeyCode.I, Enum.KeyCode.ButtonStart }, menu)
bind("Map", { Enum.KeyCode.M, Enum.KeyCode.ButtonSelect }, map)
