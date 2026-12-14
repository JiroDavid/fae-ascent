--!strict
-- I: menu (character and settings), M: map with fog of war
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Lighting = game:GetService("Lighting")
local Outfits = require(ReplicatedStorage:WaitForChild("Shared").Data.Outfits) :: any
local change = ReplicatedStorage:WaitForChild("ChangeLook") :: RemoteEvent
local player = Players.LocalPlayer

local INK = Color3.fromRGB(24, 16, 40)
local ACCENT = Color3.fromRGB(88, 50, 150)
local PALE = Color3.fromRGB(230, 215, 255)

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
		TextColor3 = Color3.new(1, 1, 1),
		TextStrokeTransparency = 0.4,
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
toggle("High quality graphics", "Quality", 4, function(on: boolean)
	for _, o in Lighting:GetChildren() do
		if o:IsA("PostEffect") then
			o.Enabled = on
		end
	end
	Lighting.GlobalShadows = on
	for _, o in workspace:GetDescendants() do
		if o:IsA("ParticleEmitter") then
			o.Enabled = on
		end
	end
end)
toggle("Speed lines and effects", "Effects", 44)
toggle("Camera shake", "Shake", 84)
toggle("Music", "Music", 124)
toggle("Sound effects", "Sfx", 164)

-- map: world x -125..75, z -90..60
local MIN, SPAN = Vector2.new(-125, -107), Vector2.new(245, 184)
local map = window("WORLD MAP", Vector2.new(640, 540))
local board = make("Frame", {
	Position = UDim2.fromOffset(20, 50),
	Size = UDim2.fromOffset(600, 450),
	BackgroundColor3 = Color3.fromRGB(46, 44, 56),
	ClipsDescendants = true,
}, map)
corner(board)
local count = text(map, "", UDim2.new(1, 0, 0, 24), UDim2.new(0, 0, 1, -32), 14)

local function toMap(x: number, z: number): UDim2
	return UDim2.fromScale((x - MIN.X) / SPAN.X, (z - MIN.Y) / SPAN.Y)
end

local regions = {
	{ name = "Sakura Temple", x = 0, z = -56, w = 62, h = 34, round = 0.15, color = Color3.fromRGB(196, 74, 78) },
	{ name = "Training Courtyard", x = 0, z = -16, w = 44, h = 44, round = 0.1, color = Color3.fromRGB(186, 164, 140) },
	{ name = "Torii Path", x = 0, z = 33, w = 34, h = 50, round = 0.3, color = Color3.fromRGB(232, 140, 172) },
	{ name = "Frog Pond", x = 35, z = 5, w = 26, h = 26, round = 0.5, color = Color3.fromRGB(70, 166, 190) },
	{ name = "Shiba Shrine", x = -24, z = 20, w = 14, h = 18, round = 0.3, color = Color3.fromRGB(226, 160, 80) },
	{ name = "Slime Meadow", x = 85, z = -16, w = 58, h = 58, round = 0.5, color = Color3.fromRGB(110, 190, 90) },
	{ name = "Oni Grounds", x = -85, z = -16, w = 64, h = 64, round = 0.5, color = Color3.fromRGB(120, 38, 48) },
}
local found: { [string]: boolean } = {}
local tiles = {}
for _, r in regions do
	local centre = toMap(r.x, r.z)
	local tile = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = centre,
		Size = UDim2.fromScale(r.w / SPAN.X, r.h / SPAN.Y),
		BackgroundColor3 = Color3.fromRGB(92, 90, 102),
	}, board)
	make("UICorner", { CornerRadius = UDim.new(r.round, 0) }, tile)
	make("UIStroke", { Color = Color3.fromRGB(20, 18, 28), Thickness = 2 }, tile)
	local name = text(tile, "?", UDim2.fromScale(1, 1), UDim2.new(), 30)
	name.TextWrapped = true
	tiles[r.name] = { tile = tile, label = name }
end
local me = make("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Size = UDim2.fromOffset(26, 26),
	BackgroundTransparency = 1,
	Text = "▲",
	TextColor3 = Color3.new(1, 1, 1),
	TextStrokeTransparency = 0,
	TextSize = 22,
	Font = Enum.Font.GothamBold,
	ZIndex = 5,
}, board)

local banner = text(gui, "", UDim2.new(1, 0, 0, 70), UDim2.fromScale(0, 0.14), 34)
banner.TextTransparency, banner.TextStrokeTransparency = 1, 1
local total = 0
local function discover(r: any)
	found[r.name] = true
	total += 1
	local entry = tiles[r.name]
	TweenService:Create(entry.tile, TweenInfo.new(1), { BackgroundColor3 = r.color }):Play()
	entry.label.Text, entry.label.TextSize = r.name, 14
	count.Text = `Discovered {total} / {#regions}`
	banner.Text = "DISCOVERED\n" .. r.name
	banner.TextTransparency, banner.TextStrokeTransparency = 0, 0.2
	TweenService:Create(
		banner,
		TweenInfo.new(1, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 2),
		{ TextTransparency = 1, TextStrokeTransparency = 1 }
	):Play()
end
count.Text = `Discovered 0 / {#regions}`

local stamina = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, -192),
	Size = UDim2.fromOffset(240, 8),
	BackgroundColor3 = INK,
}, gui)
corner(stamina)
local fill = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(120, 230, 150) }, stamina)
corner(fill)

RunService.PreRender:Connect(function()
	local value = (player:GetAttribute("Stamina") or 100) / 100
	fill.Size = UDim2.fromScale(value, 1)
	fill.BackgroundColor3 = if value < 0.3 then Color3.fromRGB(240, 110, 90) else Color3.fromRGB(120, 230, 150)
	stamina.Visible = value < 0.995
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local p, look = root.Position, root.CFrame.LookVector
	me.Position = toMap(p.X, p.Z)
	me.Rotation = math.deg(math.atan2(look.X, -look.Z))
	for _, r in regions do
		if not found[r.name] and math.abs(p.X - r.x) < r.w / 2 and math.abs(p.Z - r.z) < r.h / 2 then
			discover(r)
		end
	end
end)

local context = Instance.new("InputContext")
context.Parent = script
local function bind(name: string, keys: { Enum.KeyCode }, window_: Frame, other: Frame)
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
		window_.Visible = not window_.Visible
		other.Visible = false
		player:SetAttribute("UIOpen", menu.Visible or map.Visible)
	end)
end
bind("Menu", { Enum.KeyCode.I, Enum.KeyCode.ButtonStart }, menu, map)
bind("Map", { Enum.KeyCode.M, Enum.KeyCode.ButtonSelect }, map, menu)
