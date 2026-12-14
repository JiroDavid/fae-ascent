--!strict
-- minimap, health/mana/stamina, dot cursor, guide trail and screen effects
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared.Net)
local Map = require(Shared.Data.MapLayout)
local Guide = require(Shared.Rules.Guide)
local Route = require(Shared.Rules.Route)
local Progression = require(Shared.Rules.Progression)
local Theme = require(script.Parent:WaitForChild("Theme"))
local MapImage = require(script.Parent:WaitForChild("MapImage"))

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
local clip = make(
	"CanvasGroup",
	{ Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(60, 80, 60), BorderSizePixel = 0 },
	ring
)
make("UICorner", { CornerRadius = UDim.new(1, 0) }, clip)
local rim = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, ring)
make("UICorner", { CornerRadius = UDim.new(1, 0) }, rim)
make("UIStroke", { Color = Theme.panel, Thickness = 3 }, rim)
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

-- status plate beside the minimap
local plate =
	Theme.panelFrame(gui, { Position = UDim2.fromOffset(14 + SIZE + 12, 12), Size = UDim2.fromOffset(268, 92) })
Theme.text(plate, {
	Position = UDim2.fromOffset(12, 6),
	Size = UDim2.fromOffset(180, 20),
	Text = player.DisplayName,
	TextSize = 16,
	TextTruncate = Enum.TextTruncate.AtEnd,
})
local levelText = Theme.text(plate, {
	Position = UDim2.new(1, -82, 0, 6),
	Size = UDim2.fromOffset(70, 20),
	TextXAlignment = Enum.TextXAlignment.Right,
	TextColor3 = Theme.accent,
	TextSize = 17,
	Text = "Lv 1",
})
make("Frame", {
	Position = UDim2.fromOffset(10, 29),
	Size = UDim2.new(1, -20, 0, 1),
	BackgroundColor3 = Theme.soft,
	BorderSizePixel = 0,
	BackgroundTransparency = 0.5,
}, plate)

local function bar(label: string, y: number, colour: Color3, height: number)
	Theme.text(
		plate,
		{ Position = UDim2.fromOffset(12, y), Size = UDim2.fromOffset(28, height), Text = label, TextSize = 13 }
	)
	local back = make("Frame", {
		Position = UDim2.fromOffset(42, y),
		Size = UDim2.new(1, -54, 0, height),
		BackgroundColor3 = Color3.fromRGB(70, 72, 78),
		BorderSizePixel = 0,
	}, plate)
	make("UICorner", { CornerRadius = UDim.new(0, 3) }, back)
	-- the pale trail shows what was just lost
	local lag = make("Frame", {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(250, 250, 250),
		BackgroundTransparency = 0.2,
		BorderSizePixel = 0,
	}, back)
	local fill = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = colour, BorderSizePixel = 0 }, back)
	make("UICorner", { CornerRadius = UDim.new(0, 3) }, fill)
	make("UICorner", { CornerRadius = UDim.new(0, 3) }, lag)
	make(
		"UIGradient",
		{ Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(190, 190, 190)) },
		fill
	)
	local value = make("TextLabel", {
		BackgroundTransparency = 1,
		Size = UDim2.new(1, -6, 1, 0),
		Font = Enum.Font.GothamBold,
		TextSize = 12,
		TextColor3 = Color3.new(1, 1, 1),
		TextStrokeTransparency = 0.2,
		TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 3,
	}, back)
	local shown = 1
	return function(now: number, max: number, dt: number)
		local ratio = math.clamp(now / math.max(max, 1), 0, 1)
		shown = if ratio > shown then ratio else math.max(ratio, shown - dt * 0.5)
		fill.Size = UDim2.fromScale(ratio, 1)
		lag.Size = UDim2.fromScale(shown, 1)
		value.Text = `{math.ceil(now)} / {math.floor(max)}`
	end
end
local healthBar = bar("HP", 37, Theme.health, 17)
local manaBar = bar("MP", 60, Theme.mana, 14)
local xpBack = make("Frame", {
	Position = UDim2.new(0, 10, 1, -8),
	Size = UDim2.new(1, -20, 0, 3),
	BackgroundColor3 = Color3.fromRGB(150, 150, 150),
	BorderSizePixel = 0,
}, plate)
local xpFill =
	make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = Theme.accent, BorderSizePixel = 0 }, xpBack)

-- stamina: a thin white line under the character that drains in from both ends
local staminaGui = screen("Stamina", 3, true)
local LINE = 360
local holder = make(
	"CanvasGroup",
	{
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.66),
		Size = UDim2.fromOffset(LINE, 9),
		BackgroundTransparency = 1,
		GroupTransparency = 1,
	},
	staminaGui
)
local function line(height: number, colour: Color3, transparency: number, z: number): Frame
	local f = make(
		"Frame",
		{
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.new(1, 0, 0, height),
			BackgroundColor3 = colour,
			BackgroundTransparency = transparency,
			BorderSizePixel = 0,
			ZIndex = z,
		},
		holder
	)
	-- needle tips
	make(
		"UIGradient",
		{
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.07, 0),
				NumberSequenceKeypoint.new(0.93, 0),
				NumberSequenceKeypoint.new(1, 1),
			}),
		},
		f
	)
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

-- dot cursor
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
	goal = Guide.target(character, root.Position.X, root.Position.Z)
	path = if goal then Route.find(root.Position.X, root.Position.Z, goal.x, goal.z) else {}
end

local lastLevel: number? = nil
Net.event("ProfileChanged").OnClientEvent:Connect(function(snapshot)
	character = snapshot.character
	local p = snapshot.character :: Progression.Profile
	levelText.Text = `Lv {p.level}`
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
	for _, area in Map.areas do
		if (position.X - area.x) ^ 2 + (position.Z - area.z) ^ 2 < area.r ^ 2 then
			return if area.levels then `{area.name}  Lv {area.levels}` else area.name
		end
	end
	return "Verdant Sanctuary"
end

RunService.PreRender:Connect(function(dt: number)
	local mouse = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	cursor.Visible = mouse
	UserInputService.MouseIconEnabled = not mouse
	if mouse then
		local at = if UserInputService.MouseBehavior == Enum.MouseBehavior.LockCenter
			then workspace.CurrentCamera.ViewportSize / 2
			else UserInputService:GetMouseLocation()
		cursor.Position = UDim2.fromOffset(at.X, at.Y)
	end

	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (root and hum) then
		return
	end
	local position, look = root.Position, root.CFrame.LookVector
	scroll(position.X, position.Z)
	me.Rotation = math.deg(math.atan2(look.X, -look.Z))

	local mana = player:GetAttribute("Mana") or 100
	healthBar(hum.Health, hum.MaxHealth, dt)
	manaBar(mana, player:GetAttribute("MaxMana") or 100, dt)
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
	for _, edge in edges do
		edge.BackgroundColor3 = if low and tint < 0.05 then Theme.danger else tintColour
		edge.BackgroundTransparency = 1 - strength * 0.75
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
			arm.Transparency = if shownAt then 0.25 else 1
			if shownAt then
				arm.CFrame = shownAt * CFrame.new(side * 0.62, 0, 0) * CFrame.Angles(0, side * math.rad(42), 0)
			end
		end
		wanted += spacing
	end
end)
