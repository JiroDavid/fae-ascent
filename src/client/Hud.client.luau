--!strict
-- minimap, health/mana/stamina, dot cursor, guide trail and screen effects
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared.Net)
local Features = require(Shared.Features)
local Map = require(Shared.Data.MapLayout)
local Guide = require(Shared.Rules.Guide)
local Route = require(Shared.Rules.Route)
local Progression = require(Shared.Rules.Progression)
local Theme = require(script.Parent:WaitForChild("Theme"))
local MapImage = require(script.Parent:WaitForChild("MapImage"))
local UiArt = require(script.Parent:WaitForChild("UiArt"))

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local make = Theme.make

local function screen(name: string, order: number, fit: boolean): ScreenGui
	local gui = make("ScreenGui", { Name = name, ResetOnSpawn = false, DisplayOrder = order }, playerGui)
	if fit then
		Theme.fit(gui)
	end
	return gui
end

local gui = screen("Hud", 3, true)

-- minimap
local SIZE, VIEW = 184, 130 -- pixels across, studs from centre to edge
local SCALE = SIZE / (VIEW * 2)
local ring = make(
	"Frame",
	{ Position = UDim2.fromOffset(14, 8), Size = UDim2.fromOffset(SIZE, SIZE), BackgroundTransparency = 1 },
	gui
)
local clip = make("Frame", {
	Size = UDim2.fromScale(1, 1),
	BackgroundColor3 = Color3.fromRGB(60, 80, 60),
	BorderSizePixel = 0,
	ClipsDescendants = true,
}, ring)
local rim = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 3 }, ring)
make("UIStroke", { Color = Theme.panel, Thickness = 2, Transparency = 0.2 }, rim)
local scroll = MapImage.minimap(clip, SCALE, SIZE)
make("TextLabel", {
	BackgroundTransparency = 1,
	Text = "N",
	Font = Enum.Font.GothamBlack,
	TextSize = 13,
	TextColor3 = Color3.new(1, 1, 1),
	TextStrokeTransparency = 0.2,
	Size = UDim2.new(1, 0, 0, 16),
	Position = UDim2.fromOffset(0, 3),
	ZIndex = 4,
}, ring)
local place = Theme.text(ring, {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 1, 4),
	Size = UDim2.fromOffset(SIZE, 18),
	TextColor3 = Color3.new(1, 1, 1),
	TextStrokeTransparency = 0.2,
	TextSize = 14,
	TextXAlignment = Enum.TextXAlignment.Center,
})

local function dot(colour: Color3, size: number, z: number): Frame
	local d = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Size = UDim2.fromOffset(size, size),
		BackgroundColor3 = colour,
		BorderSizePixel = 0,
		ZIndex = z,
		Visible = false,
	}, ring)
	make("UICorner", { CornerRadius = UDim.new(1, 0) }, d)
	make("UIStroke", { Color = Color3.fromRGB(20, 20, 24), Thickness = 1 }, d)
	return d
end
local pools: { [string]: { Frame } } = { mob = {}, npc = {}, player = {} }
local STYLE = {
	mob = { Theme.danger, 6 },
	npc = { Color3.fromRGB(255, 226, 90), 8 },
	player = { Color3.fromRGB(90, 220, 255), 8 },
}
local me = make("TextLabel", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(22, 22),
	BackgroundTransparency = 1,
	Text = "▲",
	TextColor3 = Color3.new(1, 1, 1),
	TextStrokeTransparency = 0,
	TextSize = 18,
	Font = Enum.Font.GothamBold,
	ZIndex = 5,
}, ring)
local goalDot = dot(Theme.accent, 11, 4)
goalDot.Rotation = 45
(goalDot:FindFirstChildOfClass("UICorner") :: UICorner).CornerRadius = UDim.new(0, 2)

-- status panel beside the minimap: level badge, name, and slant-cut HP and MP bars
local DARK = Color3.fromRGB(24, 27, 33)
local EDGE = Color3.fromRGB(196, 204, 214)
local LEFT, TOP = 14 + SIZE + 10, 14
local WHITE = Color3.new(1, 1, 1)

local function label(parent: Instance, props: { [string]: any }): TextLabel
	props.BackgroundTransparency = 1
	props.Font = props.Font or Enum.Font.Oswald
	props.TextColor3 = props.TextColor3 or WHITE
	props.TextStrokeTransparency = props.TextStrokeTransparency or 0.55
	props.ZIndex = props.ZIndex or 5
	return make("TextLabel", props, parent) :: any
end

-- Roblox has no slanted frames, so each shape is a stack of rows, every row a little shorter
local function rows(parent: Instance, x: number, y: number, widths: { number }, colour: Color3, z: number): { Frame }
	local out = {}
	for i, width in widths do
		out[i] = make("Frame", {
			Position = UDim2.fromOffset(x, y + i - 1),
			Size = UDim2.fromOffset(width, if i == #widths then 1 else 2),
			BackgroundColor3 = colour,
			BorderSizePixel = 0,
			ZIndex = z,
		}, parent)
	end
	return out
end

local function slant(width: number, height: number): { number }
	local widths = {}
	for i = 1, height do
		widths[i] = width - (i - 1)
	end
	return widths
end

local badge = make("Frame", {
	Position = UDim2.fromOffset(LEFT, TOP + 6),
	Size = UDim2.fromOffset(52, 66),
	BackgroundColor3 = DARK,
	BackgroundTransparency = 0.25,
	BorderSizePixel = 0,
}, gui)
make("UIStroke", { Color = EDGE, Transparency = 0.55, Thickness = 1 }, badge)
local emblem = make("Frame", {
	Position = UDim2.fromOffset(9, 7),
	Size = UDim2.fromOffset(34, 34),
	BackgroundColor3 = Color3.fromRGB(92, 98, 108),
	BorderSizePixel = 0,
}, badge)
for _, size in { UDim2.fromOffset(20, 6), UDim2.fromOffset(6, 20) } do
	make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = size,
		BackgroundColor3 = WHITE,
		BorderSizePixel = 0,
	}, emblem)
end
local levelText =
	label(badge, { Position = UDim2.fromOffset(0, 43), Size = UDim2.new(1, 0, 0, 20), Text = "LV: 1", TextSize = 15 })

local backing = make("CanvasGroup", {
	Position = UDim2.fromOffset(LEFT + 58, TOP),
	Size = UDim2.fromOffset(434, 78),
	BackgroundTransparency = 1,
	GroupTransparency = 0.28,
}, gui)
rows(backing, 0, 0, slant(434, 72), DARK, 1)
for _, line in { { 0, 0, 434 }, { 0, 72, 362 } } do
	make("Frame", {
		Position = UDim2.fromOffset(line[1], line[2]),
		Size = UDim2.fromOffset(line[3], 1),
		BackgroundColor3 = EDGE,
		BorderSizePixel = 0,
		ZIndex = 2,
	}, backing)
end
local panel = make("Frame", { Position = backing.Position, Size = backing.Size, BackgroundTransparency = 1 }, gui)
label(panel, {
	Position = UDim2.fromOffset(10, 4),
	Size = UDim2.fromOffset(96, 46),
	Text = player.DisplayName,
	TextScaled = true,
	TextXAlignment = Enum.TextXAlignment.Left,
})

local BAR_X = 112
local function bar(widths: { number }, y: number, colour: Color3, tag: string, numbersY: number, numbersRight: number)
	local height, full = #widths, widths[1]
	local outline = {}
	for i, width in widths do
		outline[i] = width + 3
	end
	table.insert(outline, 1, full + 3)
	table.insert(outline, widths[height] + 3)
	rows(panel, BAR_X - 2, y - 2, outline, colour, 2)
	rows(panel, BAR_X, y, widths, Color3.fromRGB(16, 22, 26), 3)
	-- the pale trail shows what was just lost
	local lag = rows(panel, BAR_X, y, widths, Color3.fromRGB(235, 240, 245), 3)
	local fill = rows(panel, BAR_X, y, widths, colour, 4)
	for i, row in fill do
		local t = (i - 1) / math.max(height - 1, 1)
		row.BackgroundColor3 = if t < 0.35
			then colour:Lerp(WHITE, 0.45 - t)
			else colour:Lerp(Color3.new(0, 0, 0), (t - 0.35) * 0.3)
	end
	local tagText = label(panel, {
		Position = UDim2.fromOffset(numbersRight - 150, numbersY),
		Size = UDim2.fromOffset(150, 18),
		TextSize = 16,
		RichText = true,
		TextXAlignment = Enum.TextXAlignment.Right,
	})
	local tagColour = colour:Lerp(WHITE, 0.25):ToHex()
	local shown, drawn, lagged = 1, -1, -1
	local function size(strip: { Frame }, ratio: number)
		for i, row in strip do
			row.Size = UDim2.fromOffset(math.clamp(ratio * full - (i - 1), 0, widths[i]), row.Size.Y.Offset)
		end
	end
	return function(now: number, max: number, dt: number)
		local ratio = math.clamp(now / math.max(max, 1), 0, 1)
		shown = if ratio > shown then ratio else math.max(ratio, shown - dt * 0.5)
		if ratio ~= drawn then
			drawn = ratio
			size(fill, ratio)
		end
		if shown ~= lagged then
			lagged = shown
			size(lag, shown)
		end
		tagText.Text = `<font color="#{tagColour}">{tag}</font>  {math.ceil(now)} / {math.floor(max)}`
	end
end

-- the health bar steps down to a thinner tail, leaving room for its numbers underneath
local healthWidths = slant(300, 24)
for i = 14, #healthWidths do
	healthWidths[i] = 176 - (i - 14)
end
local healthBar = bar(healthWidths, 9, Theme.health, "HP", 21, 394)
-- mana only pays for skills, which are in the lab while the main game has no combat
local manaBar = if Features.Combat then bar(slant(278, 11), 42, Theme.mana, "MP", 54, 372) else nil
rows(panel, 418, 9, slant(16, 14), Theme.accent, 3)

local xpBack = make("Frame", {
	Position = UDim2.fromOffset(LEFT + 58, TOP + 77),
	Size = UDim2.fromOffset(362, 2),
	BackgroundColor3 = DARK,
	BackgroundTransparency = 0.4,
	BorderSizePixel = 0,
}, gui)
local xpFill =
	make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = Theme.accent, BorderSizePixel = 0 }, xpBack)

-- stamina: a thin white line under the character that drains in from both ends
local staminaGui = screen("Stamina", 3, true)
local LINE = 360
local holder = make("CanvasGroup", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.72),
	Size = UDim2.fromOffset(LINE, 9),
	BackgroundTransparency = 1,
	GroupTransparency = 1,
}, staminaGui)
local function line(height: number, colour: Color3, transparency: number, z: number): Frame
	local f = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(1, 0, 0, height),
		BackgroundColor3 = colour,
		BackgroundTransparency = transparency,
		BorderSizePixel = 0,
		ZIndex = z,
	}, holder)
	-- needle tips
	make("UIGradient", {
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.07, 0),
			NumberSequenceKeypoint.new(0.93, 0),
			NumberSequenceKeypoint.new(1, 1),
		}),
	}, f)
	return f
end
line(1, Color3.new(1, 1, 1), 0.7, 1) -- the spent part stays as a faint hairline
local shadow = line(5, Color3.new(0, 0, 0), 0.65, 2)
local fill = line(3, Color3.new(1, 1, 1), 0, 3)
local fullSince = 0
local function stamina(value: number, dt: number)
	local ratio = math.clamp(value / 100, 0, 1)
	fill.Size = UDim2.new(ratio, 0, 0, 3)
	shadow.Size = UDim2.new(ratio, 0, 0, 5)
	fill.BackgroundColor3 = if ratio < 0.25 then Color3.fromRGB(255, 120, 100) else Color3.new(1, 1, 1)
	-- out of the way once it has been full for a moment
	fullSince = if ratio >= 0.995 then fullSince + dt else 0
	local want = if fullSince > 0.8 then 1 else 0
	holder.GroupTransparency += (want - holder.GroupTransparency) * math.min(1, dt * 10)
end

-- screen edge tint for damage, healing and level ups
local fx = screen("ScreenEffects", 1, false)
fx.IgnoreGuiInset = true
local edges: { Frame } = {}
for _, side in { { 0, 0, 1, 0.22, 90 }, { 0, 0.78, 1, 0.22, 270 }, { 0, 0, 0.18, 1, 0 }, { 0.82, 0, 0.18, 1, 180 } } do
	local edge = make("Frame", {
		Position = UDim2.fromScale(side[1], side[2]),
		Size = UDim2.fromScale(side[3], side[4]),
		BorderSizePixel = 0,
		BackgroundColor3 = Theme.danger,
		BackgroundTransparency = 1,
		Active = false,
	}, fx)
	make("UIGradient", {
		Rotation = side[5],
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
	}, edge)
	table.insert(edges, edge)
end
local tint, tintColour = 0, Theme.danger
local function flash(colour: Color3, strength: number)
	tint, tintColour = math.max(tint, strength), colour
end

-- dot cursor, and the locked crosshair: dot, four chevrons and a slowly turning ring
local cursorGui = screen("Cursor", 20, false)
cursorGui.IgnoreGuiInset = true
local cursor = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Size = UDim2.fromOffset(7, 7),
	BackgroundColor3 = Color3.new(1, 1, 1),
	BorderSizePixel = 0,
}, cursorGui)
make("UICorner", { CornerRadius = UDim.new(1, 0) }, cursor)
make("UIStroke", { Color = Color3.fromRGB(20, 20, 26), Thickness = 1.5, Transparency = 0.25 }, cursor)

local USE_CROSSHAIR = false -- the dynamic crosshair is parked; the plain dot is back
local CROSS = 104
local function pic(id: number): string
	return if id > 0 then `rbxassetid://{id}` else ""
end
local crosshair = make("Frame", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Size = UDim2.fromOffset(CROSS, CROSS),
	BackgroundTransparency = 1,
	Visible = false,
}, cursorGui)
local function layer(id: number): ImageLabel
	return make("ImageLabel", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Image = pic(id),
	}, crosshair)
end
local turning = layer(UiArt.crosshairDiamond)
layer(UiArt.crosshairCore)
local arrows: { ImageLabel } = {}
for k = 0, 3 do
	local arm = make("Frame", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1),
		BackgroundTransparency = 1,
		Rotation = k * 90,
	}, crosshair)
	table.insert(
		arrows,
		make("ImageLabel", {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(1, 1),
			BackgroundTransparency = 1,
			Image = pic(UiArt.crosshairChevron),
		}, arm)
	)
end
local ringAngle = 0
-- springs give the crosshair a bounce: it overshoots and settles instead of easing out
local spread, spreadSpeed = 0, 0
local lastState = Enum.HumanoidStateType.None

-- guide: chevrons along the road and a marker over the destination
local trail = make("Folder", { Name = "GuideTrail" }, workspace)
local function chevron(): { BasePart }
	local arms = {}
	for _ = 1, 2 do
		table.insert(
			arms,
			make("Part", {
				Anchored = true,
				CanCollide = false,
				CanQuery = false,
				CanTouch = false,
				CastShadow = false,
				Material = Enum.Material.Neon,
				Color = Theme.accent,
				Size = Vector3.new(0.35, 0.12, 2),
				Transparency = 1,
			}, trail)
		)
	end
	return arms
end
local chevrons = {}
for i = 1, 12 do
	chevrons[i] = chevron()
end
local beacon = make(
	"Part",
	{ Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one },
	trail
)
local board = make(
	"BillboardGui",
	{ Size = UDim2.fromOffset(180, 46), AlwaysOnTop = true, StudsOffsetWorldSpace = Vector3.new(0, 9, 0) },
	beacon
)
local boardText = make("TextLabel", {
	BackgroundTransparency = 1,
	Size = UDim2.fromScale(1, 1),
	Font = Enum.Font.GothamBold,
	TextSize = 15,
	TextColor3 = Color3.new(1, 1, 1),
	TextStrokeTransparency = 0.1,
}, board)

local character: Progression.Profile? = nil
local goal: Guide.Target? = nil
local path: { { number } } = {}

local function floorAt(x: number, z: number): number
	return math.max(Map.height(x, z), Map.GROUND)
end

local function replan()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not (character and root) then
		return
	end
	-- the guide only leads through the quest chain
	goal = if Features.Quests then Guide.target(character, root.Position.X, root.Position.Z) else nil
	path = if goal then Route.find(root.Position.X, root.Position.Z, goal.x, goal.z) else {}
	-- the place markers leave the quest destination to the quest beacon
	player:SetAttribute("Goal", if goal then Vector3.new(goal.x, 0, goal.z) else nil)
end

local lastLevel: number? = nil
Net.event("ProfileChanged").OnClientEvent:Connect(function(snapshot)
	character = snapshot.character
	local p = snapshot.character :: Progression.Profile
	levelText.Text = `LV: {p.level}`
	xpFill.Size = UDim2.fromScale(math.clamp(p.xp / Progression.xpToNext(p.level), 0, 1), 1)
	if lastLevel and p.level > lastLevel then
		flash(Theme.accent, 0.9)
		place.Text = "LEVEL UP!"
	end
	lastLevel = p.level
	replan()
end)
task.spawn(function()
	local ready = Net.event("Ready")
	while not character do
		ready:FireServer()
		task.wait(2)
	end
end)

local lastHealth, lastMana = 100, 100
local slow = 0
local function place3(name: string, list: { Vector3 }, from: Vector3)
	local pool = pools[name]
	local used = 0
	for _, position in list do
		local dx, dz = (position.X - from.X) * SCALE, (position.Z - from.Z) * SCALE
		if dx * dx + dz * dz < (SIZE / 2 - 5) ^ 2 then
			used += 1
			local d = pool[used]
			if not d then
				d = dot(STYLE[name][1] :: Color3, STYLE[name][2] :: number, 3)
				pool[used] = d
			end
			d.Position = UDim2.fromOffset(SIZE / 2 + dx, SIZE / 2 + dz)
			d.Visible = true
		end
	end
	for i = used + 1, #pool do
		pool[i].Visible = false
	end
end

local function areaName(position: Vector3): string
	for _, area in Map.homelands do
		if (position.X - area.x) ^ 2 + (position.Z - area.z) ^ 2 < area.r ^ 2 then
			return area.name
		end
	end
	for _, area in Map.areas do
		if (position.X - area.x) ^ 2 + (position.Z - area.z) ^ 2 < area.r ^ 2 then
			return if area.levels then `{area.name}  Lv {area.levels}` else area.name
		end
	end
	return "Verdant Sanctuary"
end

UserInputService.InputBegan:Connect(function(input: InputObject, processed: boolean)
	if not processed and input.UserInputType == Enum.UserInputType.MouseButton1 then
		spreadSpeed += 5
	end
end)

-- the arms all start hidden; the walk below is skipped while there is no goal and they are still hidden
local chevronsHidden = true

-- properties below are only written when the value differs, so an unchanged HUD costs no writes
RunService.PreRender:Connect(function(dt: number)
	local mouse = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	local held = UserInputService.MouseBehavior == Enum.MouseBehavior.LockCenter
	local cursorShown = mouse and not (held and USE_CROSSHAIR)
	if cursor.Visible ~= cursorShown then
		cursor.Visible = cursorShown
	end
	local crosshairShown = mouse and held and USE_CROSSHAIR
	if crosshair.Visible ~= crosshairShown then
		crosshair.Visible = crosshairShown
	end
	if UserInputService.MouseIconEnabled ~= not mouse then
		UserInputService.MouseIconEnabled = not mouse
	end
	if mouse then
		local at = if held then workspace.CurrentCamera.ViewportSize / 2 else UserInputService:GetMouseLocation()
		cursor.Position = UDim2.fromOffset(at.X, at.Y)
		crosshair.Position = UDim2.fromOffset(at.X, at.Y)
	end
	if crosshair.Visible then
		local rush = (player:GetAttribute("Rush") or 0) :: number
		local step = math.min(dt, 1 / 30)
		spreadSpeed += (230 * (rush * 1.4 - spread) - 9 * spreadSpeed) * step
		spread += spreadSpeed * step
		ringAngle = (ringAngle + dt * (16 + math.abs(spreadSpeed) * 22 + rush * 60)) % 360
		turning.Rotation = ringAngle
		local grow = 1 + math.max(-0.2, spread) * 0.16
		turning.Size = UDim2.fromScale(grow, grow)
		for _, tip in arrows do
			tip.Position = UDim2.new(0.5, 0, 0.5, -spread * 9)
		end
	end

	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (root and hum) then
		return
	end
	local state = hum:GetState()
	if state ~= lastState then
		if state == Enum.HumanoidStateType.Jumping or state == Enum.HumanoidStateType.Landed then
			spreadSpeed += if state == Enum.HumanoidStateType.Landed then 7 else 4
		end
		lastState = state
	end
	local position, look = root.Position, root.CFrame.LookVector
	scroll(position.X, position.Z)
	me.Rotation = math.deg(math.atan2(look.X, -look.Z))

	local mana = player:GetAttribute("Mana") or 100
	healthBar(hum.Health, hum.MaxHealth, dt)
	if manaBar then
		manaBar(mana, player:GetAttribute("MaxMana") or 100, dt)
	end
	stamina(player:GetAttribute("Stamina") or 100, dt)

	if player:GetAttribute("Effects") ~= false then
		if hum.Health < lastHealth - 0.5 then
			flash(Theme.danger, math.clamp((lastHealth - hum.Health) / hum.MaxHealth * 4, 0.35, 0.9))
		end
		if mana < lastMana - 5 then
			flash(Theme.mana, 0.3)
		end
	end
	lastHealth, lastMana = hum.Health, mana
	tint = math.max(0, tint - dt * 1.4)
	local low = hum.Health > 0 and hum.Health < hum.MaxHealth * 0.3
	local strength = if low then math.max(tint, 0.35 + math.sin(os.clock() * 5) * 0.12) else tint
	local edgeColour = if low and tint < 0.05 then Theme.danger else tintColour
	local edgeClear = 1 - strength * 0.75
	for _, edge in edges do
		if edge.BackgroundColor3 ~= edgeColour then
			edge.BackgroundColor3 = edgeColour
		end
		if edge.BackgroundTransparency ~= edgeClear then
			edge.BackgroundTransparency = edgeClear
		end
	end

	slow += dt
	if slow > 0.2 then
		slow = 0
		replan()
		place.Text = areaName(position)
		local mobs, npcs, others = {}, {}, {}
		local folder = workspace:FindFirstChild("Mobs")
		for _, model in if folder then folder:GetChildren() else {} do
			local body = model:FindFirstChild("HumanoidRootPart") :: BasePart?
			-- only what is close enough to matter
			if body and (body.Position - position).Magnitude < 90 then
				table.insert(mobs, body.Position)
			end
		end
		for _, spot in Map.npcs do
			table.insert(npcs, Vector3.new(spot[1], 0, spot[2]))
		end
		for _, other in Players:GetPlayers() do
			local body = other ~= player
				and other.Character
				and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if body then
				table.insert(others, body.Position)
			end
		end
		place3("mob", mobs, position)
		place3("npc", npcs, position)
		place3("player", others, position)
	end

	if goal then
		local offset = Vector2.new(goal.x - position.X, goal.z - position.Z)
		local distance = offset.Magnitude
		local reach = SIZE / 2 - 6
		local shown = offset * SCALE
		if shown.Magnitude > reach then
			shown = shown.Unit * reach
		end
		goalDot.Position = UDim2.fromOffset(SIZE / 2 + shown.X, SIZE / 2 + shown.Y)
		goalDot.Visible = true
		beacon.Position = Vector3.new(goal.x, floorAt(goal.x, goal.z), goal.z)
		boardText.Text = `◆ {goal.label}\n{math.floor(distance * 0.28)}m`
		board.Enabled = distance > 14
	else
		goalDot.Visible, board.Enabled = false, false
	end

	-- walk the path, dropping a chevron every few studs ahead of the player
	local spacing, phase = 7, (os.clock() * 9) % 7
	local index, travelled, wanted = 1, 0, 6 + phase
	if path[1] then
		path[1] = { position.X, position.Z }
	end
	if not goal and chevronsHidden then
		return
	end
	chevronsHidden = not goal
	for _, arms in chevrons do
		local shownAt: CFrame? = nil
		while goal and index < #path do
			local a, b = path[index], path[index + 1]
			local seg = Vector2.new(b[1] - a[1], b[2] - a[2])
			local length = seg.Magnitude
			if wanted <= travelled + length and length > 0 then
				local p = Vector2.new(a[1], a[2]) + seg.Unit * (wanted - travelled)
				local here = Vector3.new(p.X, floorAt(p.X, p.Y) + 0.45, p.Y)
				if (p - Vector2.new(goal.x, goal.z)).Magnitude > 7 then
					shownAt = CFrame.lookAt(here, here + Vector3.new(seg.X, 0, seg.Y))
				end
				break
			end
			travelled += length
			index += 1
		end
		for i, arm in arms do
			local side = if i == 1 then -1 else 1
			local clear = if shownAt then 0.25 else 1
			if arm.Transparency ~= clear then
				arm.Transparency = clear
			end
			if shownAt then
				arm.CFrame = shownAt * CFrame.new(side * 0.62, 0, 0) * CFrame.Angles(0, side * math.rad(42), 0)
			end
		end
		wanted += spacing
	end
end)
